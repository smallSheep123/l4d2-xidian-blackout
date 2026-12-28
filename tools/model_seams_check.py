"""Read local model coordinates in memory, check cached scene placements.

  python -B tools/model_seams_check.py <L4D2 root> [build/trial94] [--details]

No scene, geometry, texture or game files are created or updated. Only run
against trusted local map build caches. Re-running on patched caches is safe.
"""
import argparse
from collections import Counter
from functools import lru_cache
from math import sin, cos, radians
from pathlib import Path
import pickle
import struct
import sys

import numpy as np
import shapely as geo
from srctools.vpk import VPK

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from xdu import chapters
from source import HIDE, SKY, collision_brush
from xdu import model_seams
from xdu.transition_check import check_course


def reader(root):
    packs = [VPK(str(p)) for p in sorted(root.glob('*/pak01_dir.vpk'), reverse=True)]
    if not packs:
        raise FileNotFoundError('Supply the folder containing left4dead2/pak01_dir.vpk')

    @lru_cache(None)
    def vertices(model):
        # Full-resolution position stream, no textures or topology. Using
        # the VPK reader directly keeps the original archive untouched.
        name = model.lower()[:-4]+'.vvd'
        data = next((p[name].read() for p in packs if name in p), None)
        if data is None:
            raise FileNotFoundError(name)
        tag, version, crc, lods, count = struct.unpack_from('<4s4I', data)
        start, = struct.unpack_from('<I', data, 56)
        if tag != b'IDSV' or version != 4 or not lods or start+48*count > len(data):
            raise ValueError('Unexpected vertex layout in '+name)
        return np.ndarray((count, 3), dtype='<f4', buffer=data, offset=start+16,
                          strides=(48, 4)).astype(float)

    def world(p):
        a = radians(p['yaw'])
        c, d = cos(a), sin(a)
        return vertices(p['model']) @ [[c, d, 0], [-d, c, 0], [0, 0, 1]] + p['origin']
    return world


# Include the physical forms of supplies, not rescue doors or scripted objects.
def ordinary(p):
    # Also inspect the two copies of each checkpoint, the finale and
    # mission furniture. Door frames and mounted panels have their own
    # narrow-phase tests in the door and action suites.
    return p['kind'] not in {'checkpoint', 'service_frame', 'hose', 'board', 'glass'}


def footprint(o):
    l, b, _, r, t, _ = o.b
    return geo.Polygon(o.quad) if hasattr(o, 'quad') else geo.box(l, b, r, t)


def visible(o):
    return (getattr(o, 'pave', False) or getattr(o, 'building', False)
            or getattr(o, 'base', False) or any(m != HIDE for m in o.mats))


def depth(o, area, points):
    l, b, z, r, t, h = o.b
    x, y, w = points.T
    mask = ((w > z+1.15) & (w < h-1.15) & (x > l+1.15) & (x < r-1.15)
            & (y > b+1.15) & (y < t-1.15))
    if not mask.any():
        return 0, 0
    x, y, w = points[mask].T
    d = np.minimum.reduce((x-l, r-x, y-b, t-y, w-z, h-w))
    if hasattr(o, 'quad'):
        inside = geo.contains_xy(area, x, y)
        if not inside.any():
            return 0, 0
        d = np.minimum(d[inside], geo.distance(geo.points(x[inside], y[inside]), area.boundary))
    return int(np.count_nonzero(d > 1.15)), float(d.max())


# Attachment models and assets with intentionally buried roots, base plates,
# or irregular ground clutter don't have a flat-foot support test.
MOUNTED = set('breaker extinguisher intercom vent wire256 screen256 barrier trackwire512 '
              'trackwire64 poolladder ladder truss320 truss256 truss128 speaker flood buoy '
              'fanmotor fanblade soap rail towel board stands fountain drinking'.split())
PLANTS = set('tree cherry understory grass bush woodline'.split())
TOPS = set('workdesk table coffee folding sidetable case filegroup kitchen crate shelf '
           'drawers bed lobby desk sofa cooler box medcart'.split())
DECOR = {'papers', 'rubble', 'trash', 'litter'}


def supports(s, props):
    shapes, heights = [], []

    def add(area, height):
        shapes.append(area)
        heights.append(height)

    for o in s.boxes:
        if not o.owner and SKY not in o.mats and visible(o):
            add(footprint(o), o.b[5])
    for g, tier, poly, material in s.surfaces:
        h = poly[0][2]
        if max(abs(p[2]-h) for p in poly) < .2:
            add(geo.Polygon(poly), h)
    for p, vertices in props:
        # The tied bundles in the stacks and print shop have a flat top.
        # Loose paper litter and crumpled pages are never supports.
        if p['kind'] not in TOPS and not p['model'].endswith('/newspaperstack01.mdl'):
            continue
        top = max(vertices[:, 2])
        area = geo.MultiPoint(vertices[vertices[:, 2] > top-4, :2]).convex_hull
        add(area, top)
        if p['model'].endswith('/shelvinggrocery01.mdl'):
            # The back posts sit above the highest usable deck. Only
            # count actual horizontal support at the shelf's height.
            for z in (3.50,16.38,30.33,43.75,56.36,69.44,83.62):
                h=p['origin'][2]+z
                contact=vertices[np.abs(vertices[:,2]-h)<.23,:2]
                if len(contact)>=3:
                    add(geo.MultiPoint(contact).convex_hull,h)
        if p['model'].endswith('/bookcase_64_96.mdl'):
            for level in (6.7, 23.8, 40.5, 57.1, 73.7):
                add(area, p['origin'][2]+level)
    index = geo.STRtree(shapes)

    def gap(points, bottom):
        contact = points[points[:, 2] < bottom+1.3, :2]
        foot = geo.box(*contact.min(axis=0)-.01, *contact.max(axis=0)+.01)
        near = index.query(foot, predicate='intersects')
        # A damaged bumper or bent pipe can protrude below the tire line.
        support = max((heights[i] for i in near if heights[i] < bottom+6), default=None)
        return bottom-support if support is not None else float('inf')
    return gap


def bike_rows(s):
    # The bikes are map facets with one horizontal tire shadow per upright
    # bike. Downed frames deliberately have no upright collision.
    bikes = [(g, geo.Polygon(p)) for g, t, p, m in s.surfaces
             if g.startswith('bike_') and m == 'scare_bike_shade']
    rows = [(o.group, footprint(o)) for o in s.boxes if getattr(o, 'bike_row', False)]
    for a, b in ((bikes, rows), (rows, bikes)):
        for g, area in a:
            assert any(g == h and area.intersects(q) for h, q in b), (s.chapter, g, area.bounds)
    # The standalone rack hoops have no tyre shadow. Verify each hidden
    # hull follows an actual upright tube, including both feet and crown.
    staples = [o for o in s.boxes if getattr(o, 'cycle_staple', False)]
    if s.chapter == 14:
        assert len(staples) == 3 and any(g == 'bike_court_verge' for g, _ in bikes)
    for hoop in staples:
        x0,y0,x1,y1 = footprint(hoop).bounds
        points = [(x,y,z) for g, _, poly, m in s.surfaces
                  if g == hoop.group and m in ('wc_metal','wr_zinc')
                  for x,y,z in poly if x0 <= x <= x1 and y0 <= y <= y1]
        assert all(any(abs(y-at)<3 and abs(z-h)<3 for _,y,z in points)
                   for at,h in [(y0,4),(y1,4),(y0+5,31),(y1-5,31)]), (s.chapter, hoop.b)
    return len(bikes), len(rows)


def scan(s, read, verbose=False):
    props = [(p, read(p)) for p in s.props if ordinary(p)]
    boxes = [o for o in s.boxes if not o.owner and SKY not in o.mats
             and (visible(o) or collision_brush(o))]
    areas = [footprint(o) for o in boxes]
    tree = geo.STRtree(areas)
    gap = supports(s, props)
    route = geo.LineString([p[:2] for p in s.course])
    c = Counter(checked=len(props))
    for p, vertices in props:
        k, g = p['kind'], p['_group']
        x, y, z = p['origin']
        l, b, bottom = vertices.min(axis=0)
        r, t, top = vertices.max(axis=0)
        d = route.distance(geo.Point(x, y))
        label = (s.chapter, g, k, (round(x), round(y), round(z)), round(d))
        if k not in PLANTS | MOUNTED | {'rubble'} and not p['model'].endswith('/lightsconce02.mdl'):
            c['base_checks'] += 1
            air = gap(vertices, bottom)
            if air > 2.12:
                c['air'] += 1
                if verbose:
                    print('support', label, round(air, 2))
        if k in MOUNTED:
            continue
        if k in PLANTS and k not in ('tree', 'cherry', 'woodline'):
            continue
        c['penetration_checks'] += 1
        for i in tree.query(geo.box(l, b, r, t)):
            o = boxes[i]
            if o.b[5] <= bottom+1.15 or o.b[2] >= top-1.15:
                continue
            if not visible(o) and o.group == g:
                continue  # own invisible solid, not a wall
            if k in PLANTS and (not getattr(o, 'building', False) or o.b[5] < 160):
                continue  # branches are allowed through chain-link
            if k == 'car' and o.b[5] <= 7:
                continue  # damaged bumper in asphalt
            n, deepest = depth(o, areas[i], vertices)
            if not n:
                continue
            if k in DECOR:
                c['clutter_contacts'] += 1
            else:
                c['contacts'] += 1
                c['near'] += d <= 1200
                if verbose:
                    print('inside', label, o.group, n, round(deepest, 2))
            break
    return c


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('cache', nargs='?', type=Path, default=ROOT/'build/trial94')
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    read = reader(args.game)
    before, after, counts = Counter(), Counter(), Counter()
    for j in chapters.IDS:
        s = pickle.loads((args.cache/f'xd_signal{j}.pkl').read_bytes())
        a = scan(s, read)
        before.update(a)
        counts.update(model_seams.install(s))
        counts['supply'] += model_seams.supplies(s)
        b = scan(s, read, args.details)
        after.update(b)
        audit = check_course(s)
        bikes, rows = bike_rows(s)
        counts.update(samples=audit['samples'], bikes=bikes, bike_rows=rows,
                      course_issues=len(audit['segments']))
        print(j, 'contact', a['contacts'], b['contacts'], 'air', a['air'], b['air'],
              'checked', b['checked'], 'route flags', len(audit['segments']), flush=True)
    print('Input', before)
    print('Output', after)
    print('Adjustments and route', counts)
    if counts['course_issues'] or after['air'] or after['contacts']:
        raise SystemExit('Review unresolved findings with --details')


if __name__ == '__main__':
    main()
