"""Check native pickups and survivor clearance on both halves of each checkpoint.

Only read trusted local scene caches and their matching BSP/NAV. With
--game-root read the mounted world model bounds in memory. Otherwise use
the same audited envelopes rounded to .01 HU. This is a static audit, not a
simulation of Director substitutions, moving players or runtime physics.
"""
import argparse
from collections import Counter, deque
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations, product
from math import cos, sin, radians
from pathlib import Path
import pickle
import sys

import numpy as np
from shapely import LineString, MultiPoint, Point, Polygon, box, union_all

TOOLS = Path(__file__).resolve().parent
sys.path[:0] = [str(TOOLS), str(TOOLS.parent / 'src')]
from xdu import chapters
from xdu import transition_check as tc
from check_signs import World
from source import HIDE


# World models selected by scripts/weapon_* and scripts/melee/*. Use the
# studio hull, not the VVD bind pose: several guns change axes at rest.
WEAPONS = {
    'autoshotgun': ('autoshot_m4super', -9.6, -1, -2.45, 30.62, 0.8, 5.28),
    'cricket_bat': ('cricket_bat', -2.15, -1.73, -9.12, 2.46, 0.85, 23.04),
    'crowbar': ('crowbar', -1.35, -1.78, -0.62, 4.81, 1.85, 25.53),
    'fireaxe': ('fireaxe', -7.66, -1.1, -12.12, 9.36, 1.27, 29.67),
    'first_aid_kit': ('eq_medkit', -2.89, -6.14, -0.18, 2.89, 6.04, 8.11),
    'frying_pan': ('frying_pan', -6.54, -0.39, -2.56, 6.54, 2.02, 16.16),
    'golfclub': ('golfclub', -4.84, -3.09, -5.45, 0.76, 1.25, 31.34),
    'hunting_rifle': ('sniper_mini14', -8.15, -1.71, -1.99, 30.36, 0.98, 7.35),
    'katana': ('katana', -2.35, -1.66, -9.04, 2.06, 1.66, 29.61),
    'machete': ('machete', -1.62, -0.65, -2.18, 1.16, 0.65, 24.03),
    'pistol': ('pistol_a', 0.56, -0.87, -2.58, 12.37, 0.87, 4.08),
    'pistol_magnum': ('desert_eagle', -1.71, -0.96, -0.58, 10.78, 0.93, 6.25),
    'pumpshotgun': ('shotgun', -11.34, -1.45, -3, 30.56, 1.55, 5.18),
    'rifle': ('rifle_m16a2', -9.18, -2.02, -4.08, 30.9, 1.56, 6.81),
    'rifle_ak47': ('rifle_ak47', -10.25, -1.96, -5.72, 30.02, 1.67, 5.8),
    'rifle_desert': ('desert_rifle', -7.43, -1.56, -5.39, 24.73, 1.66, 7.65),
    'rifle_sg552': ('rifle_sg552', -9.21, -1.13, -3.89, 24.64, 2.04, 7.01),
    'shotgun_chrome': ('pumpshotgun_a', -11.32, -1.45, -3.04, 33.54, 2.74, 5.8),
    'shotgun_spas': ('shotgun_spas', 0.29, -4.56, -2.22, 30.75, 1.06, 6.71),
    'smg': ('smg_uzi', -4.22, -1.97, -5.82, 14.99, 1.02, 5.01),
    'smg_silenced': ('smg_a', -3.59, -1.96, -6.33, 17.43, 2, 4.04),
    'sniper_awp': ('sniper_awp', -9.44, -1.02, -3.37, 37.76, 2, 6.65),
    'sniper_military': ('sniper_military', -10.81, -1.73, -1.5, 33.32, 1.64, 9.51),
    'sniper_scout': ('sniper_scout', -8.05, -1.61, -3.06, 32.46, 1.57, 5.45),
    'tonfa': ('tonfa', -6.2, -1.03, -5.05, 1.01, 1.03, 22.19),
}

# These props, including the ammo pile, are static. Studio hulls pad their
# bottoms, so compare against their visible extents instead.
PROPS = {
    'books01': (-8, -11.11, 0, 10.46, 0, 13.54),
    'coffee_mug': (-2.15, -2.16, 0, 2.17, 3.68, 5.27),
    'foldingchair': (-13.66, -10.95, -0.08, 9.79, 10.99, 37.22),
    'coffeeammo': (-19.98, -18.27, -0.05, 14.42, 4.52, 10.83),
    'luggage1': (-10.2, -10.34, 6.02, 7.99, 10.5, 39.68),
    'anvil_case_casters_32': (-16, -16, 0, 16, 16, 35),
    'lantern': (-5.02, -5.23, 0.02, 5.02, 5.29, 20.72),
    'shelvinggrocery01': (-9.24, -36.12, 0.02, 13.36, 36.12, 92.21),
    'hospital_bed': (-23.72, -48.55, 0, 23.6, 48.55, 26.6),
    'hospital_cart01': (-11.99, -8.12, -17, 12.19, 8, 17.13),
    'luggage2': (-4.76, -16.95, 0, 4.76, 17.02, 24.53),
    'garbage_pile01': (-26.64, -20.63, -0.07, 25.96, 13.59, 3.00),
    # Visible furniture and loose objects near the checkpoint tables.
    'anvil_case_32': (-16, -16, 0, 16, 16, 32),
    'anvil_case_casters_64': (-16, -32, 0, 16, 32, 35),
    'books02': (-11.72, -9.43, 0, 12, 1.1, 13.52),
    'cardboard_box01': (-12.63, -11.72, 0.02, 12.33, 11.75, 19.32),
    'cardboard_box04': (-19.7, -22.58, -13.14, 19.7, 22.58, 13.14),
    'cardboard_box07': (-5.92, -5.36, -4.04, 5.92, 5.36, 4.04),
    'cashregister01': (-8.5, -7, 0, 8.68, 7, 14.15),
    'chair_cafeteria_atrium': (-13.38, -12.15, 0, 13.43, 12.14, 38.2),
    'chair_office2': (-13.42, -12.72, 0, 13.2, 12.73, 41.3),
    'clipboard01': (-7.56, -4.88, 0.03, 6.39, 4.88, 1.18),
    'coffee_maker': (-9.6, -5.79, 0.02, 7.03, 5.21, 18.33),
    'computer_monitor': (-5.47, -11.23, 0, 5.47, 11.23, 25.48),
    'file_box': (-13.09, -6.88, 0, 13.09, 6.88, 16.39),
    'file_cabinet1': (-13.69, -10.5, 0, 13.69, 10.5, 63),
    'file_cabinet1_group': (-13.69, -31.97, 0, 13.78, 32.05, 63),
    'filecabinet01group': (-13.69, -31.97, 0, 13.82, 32.05, 63),
    'fire_extinguisher': (0, -5.51, 0, 8.39, 4.76, 24.19),
    'garbage_fastfoodcontainer01a': (-2.77, -4.84, -1, 2.77, 4.84, 1.01),
    'garbage_glassbottle003a': (-1.78, -1.88, -6.38, 1.78, 1.88, 6.38),
    'garbage_newspaper001a': (-13.7, -13.4, -1.69, 13.63, 13.4, 1.9),
    'garbage_paper_plate': (-4.18, -4.27, 0.02, 4.15, 4.19, 0.45),
    'iv_pole': (-12.39, -12.09, 0, 10.97, 11.88, 61.85),
    'lamp_table01': (-7.21, -7.21, 0.81, 7.21, 7.21, 26),
    'luggage4': (-6.24, -15.76, -0.01, 6.22, 15.92, 21.11),
    'metal_cart': (-15, -61.25, 0, 15, 55, 76.21),
    'metalpot001a': (-9.59, -7.47, -6.78, 10.02, 7.54, 6.78),
    'mopbucket01': (-11.19, -12.54, 0.03, 18.78, 11.36, 53.66),
    'newspaperstack01': (-13.79, -11.97, -0.01, 12.01, 13.59, 24.63),
    'orange_cone001_reference': (-10.78, -10.78, 0, 10.78, 10.78, 27.72),
    'pallet_barrels_water01_single': (-14.31, -14.31, 0.03, 14.31, 14.31, 45.03),
    'phone': (-5.31, -3.82, 0, 5.31, 3.82, 3.76),
    'plasticcrate01a': (-9.12, -13, -7.47, 9.12, 13, 7.47),
    'printer': (-14.16, -13.66, -0.01, 14.33, 13.6, 16.22),
    'shoe001a': (-2.67, -6.02, -2.04, 2.67, 6.52, 2.04),
    'towel_rack': (0, -15.48, 0.85, 4.59, 15.47, 33.59),
    'trashcan01': (-12.37, -12.37, 0, 12.37, 12.37, 54.35),
    'trashcankitchen01': (-10.36, -10.36, 0.02, 10.36, 10.41, 39.28),
    'washer': (-16.17, -16.09, 0.1, 16.69, 16.16, 53.09),
    'water_cooler': (-9.01, -7.43, 0, 9.11, 7.43, 65.86),
}


class Bounds:
    def __init__(self, game):
        self.models = self.visible = None
        if game:
            from check_door_seams import Models
            from model_seams_check import reader
            self.models = Models(game, None)
            self.visible = reader(game)

    @lru_cache(None)
    def item(self, kind, melee):
        stem, *bounds = WEAPONS[kind]
        if not self.models:
            return bounds
        folder = 'weapons/melee' if melee else 'w_models/weapons'
        path = f'models/{folder}/w_{stem}.mdl'
        result = self.models.bounds(path)
        if result is None:
            raise ValueError(f'no mounted world model: {path}')
        return result

    @lru_cache(None)
    def prop(self, model):
        if not self.visible:
            stem = Path(model).stem
            if stem not in PROPS:
                raise ValueError(f'no cached extents for {model}; supply --game-root')
            return PROPS[stem]
        xyz = self.visible(dict(model=model, origin=(0, 0, 0), yaw=0))
        return (*xyz.min(0), *xyz.max(0))


@dataclass
class Volume:
    name: str
    shape: Polygon
    bottom: float
    top: float

    def __post_init__(self):
        self.xy = self.shape.bounds

    def overlap(self, other):
        depth = min(self.top, other.top) - max(self.bottom, other.bottom)
        if depth <= .25:
            return 0
        return self.shape.intersection(other.shape).area

    def cuts(self, eye, target):
        # Clip the sightline to the height interval before testing the
        # rotated XY footprint. Both eyes and targets are in world units.
        x,y,z = eye
        X,Y,Z = target
        l,b,r,t = self.xy
        if (max(x,X) <= l or min(x,X) >= r or max(y,Y) <= b or min(y,Y) >= t
                or min(z,Z) >= self.top or max(z,Z) <= self.bottom):
            return False
        a,d = (sorted(((self.bottom-z)/(Z-z), (self.top-z)/(Z-z))) if Z != z else (0,1))
        ray = LineString([(x+(X-x)*j,y+(Y-y)*j) for j in (max(0,a),min(1,d))])
        return ray.intersects(self.shape)


def pose(name, bounds, pos, angles):
    pitch, yaw, roll = angles
    if pitch != 0 or roll not in (0,90):
        raise ValueError((name,'unexpected pose',angles))
    points = np.array(list(product(*zip(bounds[:3],bounds[3:]))), float)
    if roll:
        points = points[:, [0,2,1]] * (1,-1,1)
    a = radians(yaw)
    c,d = cos(a),sin(a)
    pts = points @ ((c,d,0),(-d,c,0),(0,0,1)) + pos
    return Volume(name, MultiPoint(pts[:,:2]).convex_hull, pts[:,2].min(), pts[:,2].max())


def fixtures(scene, bsp, room, bounds, world):
    l,b,r,t = room['inside']
    floor = room['z']
    def near(rect):
        x,y,z,X,Y,Z = rect
        return l <= X and x <= r and b <= Y and y <= t and floor < Z and z < floor+90
    objects, tops = [], []
    # Check each authored table against the exported collision. Include
    # occluding trim and thin visual-only backs even if they don't clip.
    physical = {rect for rect,_ in bsp.hulls[0] if near(rect)}
    cached = set()
    for o in scene.boxes:
        if o.owner or not near(o.b):
            continue
        x,y,z,X,Y,Z = o.b
        # The alpha-tested plaza compass is a pavement decal, not a
        # 2160 x 2160 obstruction under the standing player.
        if o.b not in physical and (Z<=floor+4 or all(m == HIDE for m in o.mats)):
            continue
        footprint = Polygon(o.quad) if hasattr(o,'quad') else box(x,y,X,Y)
        obj = Volume(f'{o.group} {o.b}', footprint, z, Z)
        if o.mode == 'bench' and o.group == room['name']:
            if o.b not in physical or o.mats[5] == HIDE:
                raise ValueError(f'missing solid or visible worktop {o.b}')
            # A clipped (or mistakenly culled) tabletop may retain its
            # collision hull. Check the actual visible BSP polygons as well.
            visible = []
            for j in world.nearby((x,y,Z),(X,Y,Z)):
                face,info = world.faces[j]
                if world.tex[info][0] == o.mats[5] and np.all(abs(face[:,2]-Z)<.01):
                    visible.append(Polygon(face[:,:2]))
            if footprint.difference(union_all(visible)).area > .1:
                raise ValueError(f'worktop render gap {room["name"]} {o.b} {o.mats[5]}')
            tops.append(obj)
        objects.append(obj)
        cached.add(o.b)
    for rect in physical - cached:
        x,y,z,X,Y,Z = rect
        objects.append(Volume(f'BSP {rect}',box(x,y,X,Y),z,Z))
    for prop in scene.props:
        x,y,z = prop['origin']
        if prop['kind']=='checkpoint' or not (l-48<x<r+48 and b-48<y<t+48 and -30<z<floor+120):
            continue
        model = prop['model']
        objects.append(pose(f'{model} {prop["origin"]}',bounds.prop(model),
                            (x,y,z),(0,prop['yaw'],0)))
    return objects,tops


def standing(room, nav, walking, objects, report):
    """Connected standing probes. An edge stance can have a foot on the
    NAV while the centre has stepped just beyond the rasterized margin."""
    l,b,r,t = room['inside']
    floor = room['z']
    zone = {k:rec for k,rec in nav.items() if rec[1]&tc.CHECK and
            rec[0][0] >= l and rec[0][1] >= b and rec[0][3] <= r and rec[0][4] <= t}
    nav_rects=[q[0] for q in zone.values() if abs(q[0][2]-floor)<.2]
    def feet(x,y):
        return (walking.foot(x,y,floor)[0] == floor and
                any(a-15<=x<=d+15 and c-15<=y<=e+15 for a,c,_,d,e,*_ in nav_rects))
    def body(x,y,z):
        return Volume('survivor',box(x-16,y-16,x+16,y+16),floor,z+72)

    starts = room['spawns']
    for x,y,z in starts:
        hit = [o.name for o in objects if body(x,y,z).overlap(o) > .1]
        if not feet(x,y) or not tc.on_nav(zone,x,y,floor) or hit:
            report('spawn', (x,y,z), hit)
    if len(starts)!=4 or any(abs(x-X)<32 and abs(y-Y)<32
                             for (x,y,_),(X,Y,_) in combinations(starts,2)):
        report('spawn spacing',starts)

    free = set()
    cx,cy = room['center']
    for x in range(l+16+(cx-l)%4,r-15,4):
        for y in range(b+16+(cy-b)%4,t-15,4):
            if feet(x,y):
                free.add((x,y))
    # Keep the solver off nonsolid but visible obstacles, e.g. a chair.
    for o in objects:
        if o.top <= floor or o.bottom >= floor+72:
            continue
        x,y,X,Y = o.xy
        if x>=r or y>=t or X<=l or Y<=b:
            continue
        rect = abs(o.shape.area-(X-x)*(Y-y))<.001
        free = {(a,d) for a,d in free if not (x-16<a<X+16 and y-16<d<Y+16
                and (rect or body(a,d,floor).overlap(o)>.1))}
    queue = deque([room['center']])
    reached = set()
    while queue:
        x,y = queue.popleft()
        if (x,y) not in free:
            continue
        reached.add((x,y))
        free.remove((x,y))
        queue.extend(((x-4,y),(x+4,y),(x,y-4),(x,y+4)))
    for x,y,z in starts:
        if not any(abs(a-x)<=2 and abs(d-y)<=2 for a,d in reached):
            report('disconnected spawn', (x,y,z))
    return np.asarray([(x,y,floor+64) for x,y in sorted(reached)]).reshape(-1,3)


def inspect(scene, bsp, nav, walking, room, bounds, counts, world):
    prefix = f'chapter={scene.chapter} room={room["index"]}'
    def report(*args):
        print('FAIL',prefix,*args)
        counts['errors'] += 1

    x,y,X,Y = room['inside']
    z = room['z']
    volume = (x,y,z,X,Y,z+room.get('clearance',162)-6)
    items = []
    for cls, records in bsp.entities.items():
        if not cls.startswith('weapon_'):
            continue
        for e in records:
            pos = tc.xyz(e)
            if not tc.inside(volume,*pos):
                continue
            key = cls.removeprefix('weapon_').removesuffix('_spawn')
            melee = key == 'melee'
            if key == 'ammo':
                size = bounds.prop(e['model'])
            else:
                if melee:
                    key = e['melee_weapon']
                    if key != room['guns'][-1]:
                        report('wrong melee selection',key,pos)
                size = bounds.item(key,melee)
            items.append((pose(f'{key} {pos}',size,pos,tc.xyz(e,'angles')),pos,cls))
    if Counter(cls for _,_,cls in items)!=Counter(room['pickups']):
        report('pickup list differs from scene')
    if not room['entering']:
        actual = sorted(tc.xyz(e) for e in bsp.entities['info_survivor_position'])
        if actual != sorted(room['spawns']):
            report('actual spawn points',actual)
    counts.update(rooms=1,items=len(items),spawns=len(room['spawns']))
    objects,tops = fixtures(scene,bsp,room,bounds,world)
    counts['worktops'] += len(tops)
    eyes = standing(room,nav,walking,objects,report)
    for (a,_,_),(b,_,_) in combinations(items,2):
        if a.overlap(b)>.1:
            report('pickup overlap',a.name,b.name)
    for obj,pos,cls in items:
        near = [top for top in tops if top.shape.covers(Point(*pos[:2]))]
        if not near:
            report('unsupported pivot',obj.name)
            continue
        h = max(top.top for top in near)
        gap = obj.bottom-h
        cover = union_all([top.shape for top in tops if top.top==h])
        lost = obj.shape.difference(cover).area/obj.shape.area
        if not -.25 <= gap <= .8 or lost>.005:
            report(obj.name,f'top={h} gap={gap:.3f} HU overhang={100*lost:.2f}%')
        else:
            counts['supported'] += 1
        for other in objects:
            if other.top!=h and obj.overlap(other)>.1:
                report('pickup crosses',obj.name,other.name)
        target = np.asarray(pos)
        distances = np.linalg.norm(eyes-target,axis=1)
        blocks = objects+[b for b,_,_ in items if b is not obj]
        order = np.argsort(distances)
        for k in order[distances[order]<=80]:
            if not any(o.cuts(eyes[k],target) for o in blocks):
                counts['usable'] += 1
                counts['farthest'] = max(counts['farthest'],float(distances[k]))
                break
        else:
            report('no clear 80 HU use ray from checkpoint NAV',obj.name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('maps',type=Path,help='trusted xd_signal*.pkl, .bsp and .nav directory')
    parser.add_argument('--game-root',type=Path,help='mounted Left 4 Dead 2 root, read only')
    args = parser.parse_args()
    models = Bounds(args.game_root)
    counts = Counter()
    for n in chapters.IDS:
        path = args.maps/f'xd_signal{n}.bsp'
        scene = pickle.loads(path.with_suffix('.pkl').read_bytes())
        bsp = tc.BSP(path)
        world = World(path.read_bytes(),None)
        nav = tc.navigation(path.with_suffix('.nav'),path.stat().st_size)
        walking = tc._Walking(scene,bsp,[])
        for room in scene.rooms.values():
            inspect(scene,bsp,nav,walking,room,models,counts,world)
    counts['farthest']=round(counts['farthest'],2)
    print('checkpoint geometry',dict(counts))
    sides=2*(len(chapters.IDS)-1)
    return int(bool(counts['errors']) or counts['rooms']!=sides or counts['items']!=10*sides)


if __name__=='__main__':
    raise SystemExit(main())
