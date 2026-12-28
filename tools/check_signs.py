"""Compare the visible arrows in the BSP with the intended route, including stair landings."""
import argparse
from collections import Counter
from functools import lru_cache
from pathlib import Path
import math
import pickle
import struct
import sys

import numpy as np
from PIL import Image
from shapely import STRtree, Polygon, box, intersects_xy
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from xdu import chapters
from xdu.action_check import lump
from compiled_props import trim
from xdu.trail import junctions, paint_all, path_samples


@lru_cache(maxsize=96)
def mask(name, artwork):
    # The campaign's alpha-tested chalk uses the same alpha channel in
    # the build's WebP cache as in its exported VTF. Stock surfaces are
    # conservatively opaque. This only traces world geometry, not props.
    if not name.startswith('xdu/scare_'):
        return None
    image = (artwork / name).with_suffix('.webp')
    if image.exists():
        with Image.open(image) as im:
            if 'A' not in im.getbands():
                return None
            return np.asarray(im.getchannel('A'))
    if name.startswith('xdu/scare_trail_'):
        return np.asarray(dict(paint_all())[name[4:]].getchannel('A'))
    return None


class World:
    """World geometry plus opaque trim from its embedded static props."""
    def __init__(self, blob, artwork):
        self.artwork = artwork
        names = lump(blob, 43)
        table = [names[o:].split(b'\0', 1)[0].decode('ascii')
                 for (o,) in struct.iter_unpack('<i', lump(blob, 44))]
        materials = [(table[i], (w, h)) for _, _, _, i, w, h, *_ in
                     struct.iter_unpack('<3f5i', lump(blob, 2))]
        self.tex = []
        for spec in struct.iter_unpack('<16fii', lump(blob, 6)):
            name, size = materials[spec[-1]]
            self.tex.append((name, np.array((spec[:4], spec[4:8])).T / size))
        verts = np.frombuffer(lump(blob, 3), '<f4').reshape(-1, 3).astype(float)
        edge = np.frombuffer(lump(blob, 12), '<u2').reshape(-1, 2)
        ring = np.frombuffer(lump(blob, 13), '<i4')
        first, count = struct.unpack_from('<40xii', lump(blob, 14))
        assert first == 0
        self.faces = []
        self.labels = []
        for i, (start, n, info) in enumerate(struct.iter_unpack('<4xihh44x', lump(blob, 7))):
            if i == count:
                break
            refs = ring[start:start+n]
            polygon = verts[edge[abs(refs), (refs < 0).astype(int)]]
            self.faces.append((polygon, info))
            name, axes = self.tex[info]
            if name.startswith('xdu/scare_trail_'):
                u, v = axes[:3].T
                self.labels.append((name.split('trail_', 1)[1], polygon.mean(0), unit(u), unit(v), i))
        self.world_count = count
        self.trim_normals = []
        self.trim_uv = []
        for _, name, xyz, normals, first, _, uv in trim(blob, with_uv=True):
            # A model stores UV at each vertex. Retain the actual mapping for
            # door hardware and other tests of a specific opaque panel.
            self.trim_uv.extend(np.split(uv, first[1:]))
            info = len(self.tex)
            self.tex.append(('xdu/'+name, None))
            self.trim_normals.extend(normals[first])
            self.faces.extend((p, info) for p in np.split(xyz, first[1:]))
        self.low = np.array([p.min(0) for p, _ in self.faces])
        self.high = np.array([p.max(0) for p, _ in self.faces])
        self.tree = STRtree(box(self.low[:, 0], self.low[:, 1], self.high[:, 0], self.high[:, 1]))

    def axes(self, index):
        p, info = self.faces[index]
        if index < self.world_count:
            return self.tex[info][1]
        # Solve on the two in-plane axes about a local origin. This avoids
        # precision loss near Source's map limit, especially on narrow jambs.
        uv = self.trim_uv[index-self.world_count].astype(float)
        axes, _, rank, _ = np.linalg.lstsq(p-p[0], uv-uv[0], rcond=None)
        assert rank >= 2 and np.allclose((p-p[0])@axes, uv-uv[0], atol=.0001)
        return np.vstack([axes, uv[0]-p[0]@axes])

    def nearby(self, lower, upper):
        ids = self.tree.query(box(*lower[:2], *upper[:2]))
        return ids[(self.low[ids, 2] <= upper[2]) & (self.high[ids, 2] >= lower[2])]

    def strokes(self, face, *, full=False):
        # Invert the actual UV transform at evenly spaced opaque pixels.
        # Checking the midpoint of a curved arrow would sample bare ground.
        p, info = self.faces[face]
        name, axes = self.tex[info]
        alpha = mask(name, self.artwork)
        assert alpha is not None, name
        y, x = np.where(alpha > 128)
        assert len(y) > 171, name
        idx = slice(None) if full else np.linspace(0, len(y)-1, 171).astype(int)
        uv = (np.column_stack((x[idx], y[idx])) + .5) / alpha.shape[::-1]
        center = p.mean(0)
        origin = np.r_[center, 1] @ axes
        assert np.max(abs(origin % 1 - .5)) < .01, (name, origin)
        return center + (uv - origin % 1) @ np.linalg.pinv(axes[:3])

    def covered(self, index, points):
        _, info = self.faces[index]
        name, axes = self.tex[info]
        alpha = mask(name, self.artwork)
        if alpha is None:
            return True
        uv = points @ axes[:3] + axes[3]
        x, y = np.floor(uv % 1 * alpha.shape[::-1]).astype(int).T
        return alpha[y, x] > 127

    def supported(self, points):
        # Opaque paving behind an ornamental stencil can sit 2 HU below
        # the stencil (Invengo fountain). Allow the chalk offset as well.
        floor = points[0, 2]
        low = points.min(0) - (0, 0, 2.7)
        ok = np.zeros(len(points), bool)
        for j in self.nearby(low, points.max(0)):
            p, info = self.faces[j]
            if not .08 < floor - p[0, 2] <= 2.7 or np.ptp(p[:, 2]) > .01:
                continue
            if self.tex[info][0].startswith('tools/'):
                continue
            inside = intersects_xy(Polygon(p[:, :2]), *points[:, :2].T)
            if inside.any():
                ok |= inside & self.covered(j, points)
            if ok.all():
                break
        return ok.mean()

    def visible(self, eye, points, face):
        """Trace rays from the approach through triangle fans of world faces."""
        vectors = points - eye
        blocked = np.zeros(len(points), bool)
        lo = np.minimum(eye, points.min(0))
        hi = np.maximum(eye, points.max(0))
        for j in self.nearby(lo, hi):
            if j == face:
                continue
            p, info = self.faces[j]
            if self.tex[info][0].startswith(('tools/', 'skybox/')):
                continue
            for a, b in zip(p[:-2], p[1:-1]):
                edges = np.stack((a-p[-1], b-p[-1]), axis=1)
                normal = np.cross(*edges.T)
                plane = (p[-1]-eye) @ normal
                if abs(plane) < 1e-5:
                    continue
                frac = (vectors @ normal) / plane
                use = np.flatnonzero((frac > 1.00001) & ~blocked)
                if not len(use):
                    continue
                q = eye + vectors[use] / frac[use, None]
                u, v = np.linalg.pinv(edges) @ (q - p[-1]).T
                hit = (u >= -.00005) & (v >= -.00005) & (u+v <= 1.00005)
                if hit.any():
                    blocked[use[hit]] |= self.covered(j, q[hit])
            if blocked.all():
                break
        return 1 - blocked.mean()

    def approach(self, face, pos, mark, at):
        points = self.strokes(face)
        if mark['face'] == 5:
            fraction = self.supported(points)
            assert fraction >= .99, ('Unsupported paint', pos, fraction)
        # Resolve rounded stations and authored offsets locally. A global
        # nearest-point search can select a different visit to the same room.
        t = mark.get('placed', mark['distance'])
        window = np.arange(max(0, t-400), t+400, 4)
        station = window[np.argmin(np.linalg.norm(at(window).T - pos, axis=1))]
        views = []
        for offset in (376, 288, 212, 168, 128, 90):
            foot = at(station-offset)
            eye = foot + (0, 0, 64)
            ahead = (at(station-offset+140) - foot)[:2]
            delta = pos - eye
            pitch = math.degrees(math.atan2(-delta[2], np.linalg.norm(delta[:2])))
            if not -26 < pitch < 43 or np.linalg.norm(ahead) < 1:
                continue
            if unit(delta[:2]) @ unit(ahead) < math.cos(math.radians(49)):
                continue
            views.append(round(float(self.visible(eye, points, face)), 3))
        return views


def unit(a):
    length = np.linalg.norm(a)
    assert length > 1e-6, 'Undefined orientation'
    return np.asarray(a) / length


def check_courses(s, world, counts):
    """Read the finished UV frame and lip from the same BSP as the route marks."""
    # A single cut may show several kinds of stairs. Identify the actual
    # separating plane using both ends of the exposed edge and its height.
    expected = {}
    def riser_key(low, high):
        return tuple(round(float(v), 2) for v in (*low, *high))
    for o in s.boxes:
        if 'xdu/arena_riser' not in o.mats: continue
        side = o.mats.index('xdu/arena_riser')
        lo, hi = list(o.b[:3]), list(o.b[3:])
        axis = side//2
        lo[axis] = hi[axis] = (lo, hi)[side % 2][axis]
        key = riser_key(lo, hi)
        assert key not in expected, (s.chapter, 'duplicate stair front', key)
        expected[key] = 12 if o.group=='hall' else 16
    actual = 0
    for pts, info in world.faces:
        name, axes = world.tex[info]
        if name not in ('xdu/arena_tread','xdu/arena_riser'):continue
        xyz = np.ptp(pts,axis=0)
        uv = pts @ axes[:3] + axes[3]
        a,b = np.ptp(uv,axis=0)
        if name == 'xdu/arena_tread':
            assert xyz[2]<.02 and abs(a-1)<.004 and abs(b-round(b))<.004, (s.chapter,xyz,a,b)
            assert abs(axes[int(np.argmin(xyz[:2])),1])<1e-5, (s.chapter,'grooves run across stair')
            counts['treads'] += 1
            continue
        top = pts[:,2].max()
        course = expected.pop(riser_key(pts.min(0), pts.max(0)))
        assert abs(a-1)<.004 and abs(axes[2,1]*min(course,xyz[2])+1)<.003,(s.chapter,'stretched riser',pts)
        v0 = uv[pts[:,2]>top-.01,1]
        assert max(abs(v0-np.round(v0)))<.003,(s.chapter,'edging displaced',pts)
        p = pts.mean(0)
        p[2] = top
        nearby = world.nearby(p-.82,p+.82)
        lip = [i for i in nearby if world.tex[world.faces[i][1]][0]=='xdu/silver'
               and abs(world.high[i,2]-top-.32)<.02 and abs(world.low[i,2]-top+.13)<.02]
        assert len(lip)==1,(s.chapter,'nose',p,len(lip))
        actual += 1
    assert not expected, (s.chapter, 'missing stair front', list(expected)[:3])
    assert actual == s.stair_noses,(s.chapter,actual,s.stair_noses)
    counts['risers'] += actual


# Keep these independently of the authored site table. A build must not
# accidentally start emitting one straight arrow every few thousand HU.
GROUND_CAP = (4, 5, 5, 5, 5, 5, 2, 3, 4, 2, 3, 4, 3, 4, 1)
WALL_CAP = {7: 1, 10: 1, 12: 2}


def density(s, at, counts):
    n = s.chapter
    ground = sum(m['face'] == 5 for m in s.trail)
    wall = len(s.trail) - ground
    sectors = chapters.chapter(n).sectors
    assert 0 < ground <= sum(GROUND_CAP[k-1] for k in sectors) and wall <= sum(WALL_CAP.get(k, 0) for k in sectors), (
        'Route mark budget', n, ground, wall)
    assert Counter(m['site'] for m in s.trail) == Counter(junctions(s)), (
        'Missing or duplicate junction', n)
    previous = -1e9
    for i, mark in enumerate(s.trail):
        x, y, z, use = mark['site']
        d = mark['distance']
        t = mark.get('placed', d)
        hint = (n, i, mark['site'], mark['at'])
        assert mark['decision'] == ('step' if use == 'step' else 'turn'), hint
        assert (mark['face'] != 5) == (use == 'wall'), hint
        assert math.dist(at(d), (x,y,z)) < 156, ('Site no longer on route', hint)
        assert math.dist(at(t), mark['at']) < (366 if use == 'wall' else 160), hint
        assert t - previous >= 1240, ('Consecutive marks', hint, previous, t)
        previous = t
        for other in s.trail[:i]:
            q = other['at']
            assert abs(q[2] - mark['at'][2]) > 90 or math.dist(q[:2], mark['at'][:2]) >= 530, hint
    counts['sparse_maps'] += 1


def check_return(world, face, mark, at, arc, what, counts):
    # Check another visit to the same corner, not just the intended view.
    # This catches a legible arrow pointing back into 707 after collecting
    # the key item and an opposing arrow on the adjacent clock stairs.
    t = mark.get('placed', mark['distance'])
    pos = np.asarray(mark['at'])
    ticks = np.arange(0., arc[-1], 16.)
    delta = pos - at(ticks).T - (0, 0, 64)
    use = np.flatnonzero((np.abs(ticks-t) > 600) & (np.linalg.norm(delta, axis=1) < 440))
    if not len(use):
        return
    points = world.strokes(face)
    a, b = mark['direction']
    toward = {'left': (-b,a), 'right': (b,-a), 'hook': (-a,-b),
              'hook_r': (-a,-b)}.get(mark['kind'], (a,b))
    for i in use:
        q = ticks[i]
        fwd = (at(q+90) - at(q))[:2]
        if np.linalg.norm(fwd) < 1 or np.linalg.norm(delta[i,:2]) < 1:
            continue
        pitch = math.degrees(math.atan2(-delta[i,2], np.linalg.norm(delta[i,:2])))
        if not -26 < pitch < 43 or unit(fwd) @ unit(delta[i,:2]) < math.cos(math.radians(49)):
            continue
        if unit(fwd) @ toward >= -.35:
            continue
        counts['return_views'] += 1
        visible = world.visible(at(q) + (0,0,64), points, face)
        assert visible < .72, ('Opposing mark on another visit', what, q, visible)


def check_edges(world, face, what):
    # A few opaque points can miss the end of a stripe or a vertical kerb.
    # Sample the entire boundary of the fitted quad, just inside each edge.
    p, _ = world.faces[face]
    corners = p + (p.mean(0)-p)*.006
    border = np.concatenate([np.linspace(a,b,39) for a,b in zip(corners,np.roll(corners,1,axis=0))])
    ratio = world.supported(border)
    assert ratio >= .99, ('Unsupported rim', what, ratio)
    # The transparent margin may touch the road edge. The actual stroke
    # must stay on the pavement. Inspect *all* visible texels near a kerb.
    ink = None
    for j in world.nearby(p.min(0)-(0,0,3), p.max(0)+(0,0,3)):
        q, info = world.faces[j]
        if world.tex[info][0] not in ('xdu/rd_nose', 'xdu/rd_curb', 'xdu/rd_gutter'):
            continue
        if ink is None:
            ink = world.strokes(face, full=True)[:, :2]
        edge = Polygon(q[:, :2]).convex_hull.buffer(.16)
        assert not intersects_xy(edge, *ink.T).any(), ('Chalk on kerb', what, j)


def check(s, blob, counts, artwork=ROOT/'build/artwork'):
    world = World(blob, artwork)
    check_courses(s, world, counts)
    actual = list(world.labels)
    assert len(actual) == len(s.trail), (s.chapter, len(actual), len(s.trail))
    arc, at = path_samples(s.course)
    density(s, at, counts)
    for i, r in enumerate(s.trail):
        k = min(range(len(actual)), key=lambda j: math.dist(actual[j][1], r['at']))
        key, pos, u, v, face = actual.pop(k)
        what = (s.chapter, i, key, r['kind'], np.round(pos, 2).tolist())
        assert math.dist(pos, r['at']) < 3.6, (what, r['at'])
        views = world.approach(face, pos, r, at)
        assert sum(x >= .72 for x in views) >= 2, ('Obscured mark', what, views)
        counts['visible_twice'] += 1
        check_return(world, face, r, at, arc, what, counts)
        if max(views) >= .99:
            counts['clear_view'] += 1
        fwd = np.asarray(r['direction'])
        paint = r['kind']
        if paint.startswith('wall_'):
            counts['wall'] += 1
            assert key in ('stone_'+paint[-1], 'pale_'+paint[-1]), what
            if paint.endswith('l'):
                u = -u
        else:
            counts['ground'] += 1
            check_edges(world, face, what)
            assert key == paint, what
            # In this engine texture V increases towards the player's right.
            assert v[:2] @ (fwd[1], -fwd[0]) > .98, (what, v, fwd)
        assert u[:2] @ fwd > .98, (what, u, fwd)
        if r['decision'] == 'step':
            d = r['distance']
            start, end = at(d+100), at(d+330)
            run = unit((end-start)[:2])
            side = np.array([-u[1], u[0]])
            across = float(side @ (at(d+200)[:2] - pos[:2]))
            heading = float(u[:2] @ run)
            if paint in ('hook', 'hook_r'):
                counts['switchback'] += 1
                assert heading < -.5 and across * (1 if paint == 'hook' else -1) > 32, what
            elif paint in ('left', 'right'):
                counts['bend'] += 1
                sign = 1 if paint == 'left' else -1
                assert sign * (side @ run) > .60 and sign * across > 20, what
            else:
                counts['aligned'] += 1
                assert key == 'road' and heading > .49, (what, heading)
        elif r['decision'] == 'turn':
            target = np.array(r['exit'])
            if paint in ('left', 'right'):
                assert (v[:2] @ target) * (1 if paint == 'right' else -1) > .61, what
            elif paint == 'road':
                assert u[:2] @ target > .98, what
            elif paint.startswith('wall'):
                assert u[:2] @ target > .5, what
            elif paint == 'hook':
                assert u[:2] @ target < -.75, what
    assert not actual


def walk_marks(s,bsp,counts):
    """The quarter-turn must be safe to take where its ink actually turns.
    Don't rely on an unobstructed view or a far-away route tangent.
    Step elbows also have to clear the flight. A switchback or a wall
    mark requires tracing both legs on the actual stair or hall.
    """
    from xdu import transition_check as tc,turns
    data = bsp if isinstance(bsp, tc.BSP) else tc.BSP(Path(bsp))
    world = tc._Walking(s, data, [])
    arc, _ = path_samples(s.course)
    for j,m in enumerate(s.trail):
        k=m['kind']
        if m['decision']=='step' or k.startswith(('wall','hook')):
            t = m.get('placed', m['distance'])
            lo = max(0, int(np.searchsorted(arc, t-242))-1)
            hi = min(len(arc), int(np.searchsorted(arc, t+590))+1)
            trace = tc.check_course(s, s.course[lo:hi], bsp=data, step=1)
            assert not trace['segments'], (s.chapter, j, 'Landing', trace['segments'])
            counts['landing_samples'] += trace['samples']
            if k.startswith(('wall','hook')):
                continue
        p=m['at']
        for g,_,poly,name in s.surfaces:
            if g!='roadpaint' or name!='scare_rd_arrow':continue
            x,y,z=(sum(q)/len(q) for q in zip(*poly))
            assert abs(p[2]-z)>=12 or math.hypot(p[0]-x,p[1]-y)>=252,(s.chapter,j,'traffic')
        a,b=m['direction']
        if k=='road':
            # Test both straight down the axis and along the slight bias
            # of the painted head. Include fixed alarm-car bodies.
            t=math.atan2(b,a)+math.radians(3.4)
            ds=[turns.sweep(world,p,v,350,1) for v in [(a,b),(math.cos(t),math.sin(t))]]
            counts['straight_rays']+=2
        else:
            ds=turns.distances(world,p,(a,b),1 if k=='left' else -1,350,1)
            counts['turn_rays']+=3
        assert min(ds[:2])>=302 and min(ds)>=238,(s.chapter,j,k,p,ds)
        counts['open_at_head']+=1


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--build', type=Path, default=ROOT/'build')
    build = ap.parse_args().build
    base = build/'trial94'
    artwork = build/'artwork'
    if not artwork.exists():
        artwork = ROOT/'build/artwork'
    counts = Counter()
    for k in chapters.IDS:
        f = base / f'xd_signal{k}'
        with f.with_suffix('.pkl').open('rb') as src:
            s = pickle.load(src)
        check(s, f.with_suffix('.bsp').read_bytes(), counts, artwork)
        walk_marks(s,f.with_suffix('.bsp'),counts)
    print('Checked physical marks on',len(chapters.IDS),'maps',dict(counts))


if __name__ == '__main__':
    main()

