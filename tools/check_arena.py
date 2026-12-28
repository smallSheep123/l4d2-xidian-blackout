"""Offline regression for the first chapter arena. Pass a folder of compiled maps."""
import argparse
from collections import defaultdict
from itertools import product
import math
from pathlib import Path
import pickle
import sys

import numpy as np
from shapely import Polygon, box, union_all

TOOLS = Path(__file__).resolve().parent
sys.path[:0] = [str(TOOLS.parent / 'src'), str(TOOLS)]
from check_signs import World, lump
from xdu.sector import site
from xdu.transition_check import BSP, _Walking


def require(ok, detail):
    if not ok:
        raise AssertionError(detail)


class Arena:
    def __init__(self, folder):
        base = Path(folder) / 'xd_signal1'
        scene = pickle.loads(base.with_suffix('.pkl').read_bytes())
        require(tuple(scene.cores['sport'][:2]) == site(scene, 2, 1952, 2448), 'arena anchors moved')
        self.dx, self.dy = site(scene, 2)
        self.brushes = [o for o in scene.boxes if o.group == 'sport']
        data = base.with_suffix('.bsp').read_bytes()
        bsp = BSP(base.with_suffix('.bsp'))
        self.walk = _Walking(scene, bsp, [])
        self.hulls = defaultdict(list)
        for rect, planes in bsp.hulls[0]:
            self.hulls[rect].append(planes)
        self.world = w = World(data, Path(folder))
        planes = np.frombuffer(lump(data, 1), dtype='4<f4,<i4')['f0']
        faces = np.frombuffer(lump(data, 7), dtype='<u2,V54')[:w.world_count]
        self.normals = np.vstack((planes[faces['f0'], :3], w.trim_normals))
        self.mat = [w.tex[info][0].removeprefix('xdu/') for _, info in w.faces]
        self.surfaces = defaultdict(list)
        for i in w.nearby(site(scene, 2, 430, 924, 320), site(scene, 2, 3474, 3972, 376)):
            self.surfaces[frozenset(map(tuple, w.faces[i][0]))].append(i)

    def prism(self, brush):
        """All four edges must have supporting planes, not just a matching AABB."""
        bounds = brush.b
        require(len(self.hulls[bounds]) == 1, f'non-unique or missing hull {bounds}')
        l, b, _, r, t, _ = bounds
        planes = np.array([*self.hulls[bounds][0], (1, 0, 0, r), (-1, 0, 0, -l),
                           (0, 1, 0, t), (0, -1, 0, -b)])
        require(not planes[:, 2].any(), f'sloped clip {bounds}')
        dist = np.asarray(brush.quad) @ planes[:, :2].T - planes[:, 3]
        # A facet touching both endpoints supports their whole segment.
        err = np.maximum(abs(dist), abs(np.roll(dist, 1, axis=0))).min(axis=1).max()
        require(max(err, dist.max()) < .001, f'clip differs from footprint {bounds}')

    def face(self, points, mat):
        ids = self.surfaces[frozenset(points)]
        require(len(ids) == 1 and self.mat[ids[0]] == mat, f'{mat} {points} faces={ids}')
        a, b, c, _ = np.asarray(points)
        normal = np.cross(c - a, b - a)  # clockwise from outside
        require(self.normals[ids[0]] @ normal > .9999 * np.linalg.norm(normal),
                f'reversed {mat} face {ids[0]}')

    def shell(self):
        def pt(i, radius=None):
            a = math.tau * i / 48
            u, v = math.cos(a), math.sin(a)
            radius = radius or min(957 / max(abs(u), .0001), 739 / max(abs(v), .0001))
            return tuple(round(c * 16) / 16 for c in (self.dx + 1952 + radius*u, self.dy + 2448 + radius*v))

        quads = [o for o in self.brushes if getattr(o, 'quad', None)]
        slabs = [o for o in quads if o.b[2::3] == (320, 376)]
        walls = [o for o in quads if o.b[2::3] == (0, 320)]
        require(len(slabs) == 48 and len(walls) == 40,
                f'{len(slabs)}/48 roof prisms, {len(walls)}/40 curtain walls')
        for o in slabs + walls:
            self.prism(o)
        by_quad = {tuple(o.quad) for o in slabs}
        for i in range(48):
            q = pt(i, 1507), pt(i+1, 1507), pt(i+1), pt(i)
            require(q in by_quad, f'bay {i} wrong or open at shared radial edge')
            self.face([(*p, 320) for p in q], 'ceiling')
            self.face([(*p, 376) for p in reversed(q)], 'so_pier')
            for (p, r), mat in ((q[:2], 'ea_trophy_2_2_0'), (q[2:], 'iron')):
                self.face([(*p, 376), (*r, 376), (*r, 320), (*p, 320)], mat)
        return '48 bays x 4 faces, z320..376 (56 HU), 48 roof + 40 wall hulls'

    def old_foot(self):
        z, why, obj = self.walk.foot(3304 + self.dx, 2744 + self.dy, 250)
        require(why == 'solid' and obj[7][2::3] == (0, 320),
                f'old jump still possible or missing curtain, foot={z} reason={why}')
        return 'old z250 jump blocked by wall, not by unsupported floor'

    def cover(self, axis, pos, side, region, expected):
        """Clip world faces to an exposed patch. Count overlaps and holes separately."""
        w = self.world
        coords = [k for k in range(3) if k != axis]
        bounds = np.insert(np.array(region.bounds).reshape(2, 2), axis, pos, axis=1)
        pieces = []
        mats = set()
        for i in w.nearby(*bounds):
            p = w.faces[i][0]
            if not np.all(p[:, axis] == pos) or (side and self.normals[i, axis] != side):
                continue
            patch = region.intersection(Polygon(p[:, coords]))
            if patch.area > .0001:
                pieces.append(patch)
                mats.add(self.mat[i])
        total = union_all(pieces).area
        missing = region.area - total if expected else 0
        overlap = sum(p.area for p in pieces) - total
        require(missing < .001 and overlap < .001 and mats == expected,
                f'axis {axis}={pos} {region.bounds}: {mats}, '
                f'missing {missing:.3f}, overlap {overlap:.3f} HU^2')

    def pillars(self):
        posts = [o.b for o in self.brushes if o.b[2] == 0 and
                 o.b[3] - o.b[0] == o.b[4] - o.b[1] == 48]
        require(len(posts) == 20 and (3296+self.dx, 2604+self.dy, 0, 3344+self.dx, 2652+self.dy, 320) in posts,
                f'{len(posts)} posts, foreground post missing or wrong height')
        for rect in posts:
            l, b, _, r, t, h = rect
            require(h == 320 and self.hulls[rect] == [[]], f'post collision {rect}')
            # No post caps or zinc strips behind the downward facing soffit.
            self.cover(2, h, 0, box(l, b, r, t), {'ceiling'})
        return '20 post heads meet soffit exactly once'

    def rails(self):
        for x, lo, hi in ((3488, 528, 3696), (3920, 288, 3984), (2912, 3696, 3984)):
            x, lo, hi = x + self.dx, lo + self.dy, hi + self.dy
            patch = box(x-9, lo, x+9, hi)
            self.cover(2, 236.5, 0, patch, set())  # Former two coincident silver sheets.
            self.cover(2, 239, 0, patch, {'silver'})
            self.cover(2, 234, -1, patch, {'silver'})
            for sign in (-1, 1):
                self.cover(0, x + sign*9, sign, box(lo, 234, hi, 239), {'silver'})
                self.cover(1, hi if sign > 0 else lo, sign, box(x-9, 234, x+9, 239), {'silver'})
        return '3 silver caps, full 5 HU returns'

    def corners(self, top):
        for x, y in product((992, 2912), (1720, 3176)):
            side = 1 if x > 1952 else -1
            x, y = x + self.dx, y + self.dy
            if top:
                self.cover(2, 224, 1, box(x-22*side, y-17, x+6*side, y+17), {'stone', 'silver'})
            else:
                lo, hi = (y-17, y+77) if y < 2448 + self.dy else (y-77, y+17)
                self.cover(0, x, side, box(lo, 0, hi, 184), {'stone', 'brick'})
        return '4 stone/silver caps' if top else '4 stone/brick joints'

    def routes(self):
        # These are two different walking surfaces at the same XY. Never
        # reset the previous foothold at a waypoint, even on the stairs.
        paths = []
        for y in (2390, 2448, 2506):
            paths.extend([(0, 6, [(4100, y), (2790, y)]),
                          (0, 6, [(115, y), (1112, y)])])
        for x in (1912, 1952, 1992):
            paths.extend([(5, 6, [(x, 50), (x, 2020)]),
                          (0, 6, [(x, 3944), (x, 3050)])])
        for x in (3370, 3400, 3440):
            for z in (4, 196):
                paths.append((z, z, [(x, 1900), (x, 2970)]))
        for x in (3528, 3552):
            paths.append((5, 6, [(x, -375), (x, 4640)]))
            # The outdoor bridge still reaches the landing. A steel screen
            # separates the upper stand from the landing, above the south door.
            paths.append((5, 160, [(x, -375), (x, 430), (1952, 430), (1952, 1640)]))
        h, why, _ = self.walk.foot(1952+self.dx, 1687+self.dy, 160, 160)
        require(h is None and why == 'solid', 'upper stand is open from the bridge')
        count = 0
        for start, end, line in paths:
            for z, target, points in ((start, end, line), (end, start, line[::-1])):
                for a, b in zip(points, points[1:]):
                    for x, y in np.linspace(a, b, math.ceil(math.dist(a, b)/3) + 1):
                        h, why, obj = self.walk.foot(x+self.dx, y+self.dy, z, z)
                        require(h is not None and abs(h-z) <= 18,
                                f'({x:.1f},{y:.1f},{z}) {why} {obj and obj[7]}')
                        if start == end:
                            require(h == start, f'wrong deck ({x:.1f},{y:.1f}) {h} != {start}')
                        z = h
                        count += 1
                require(abs(z-target) <= 6, f'end of {points}: z={z} expected {target}')
        return f'{len(paths)} two-way transects, {count} hull samples, max stride 3 HU'


def check(folder):
    arena = Arena(folder)
    failed = []
    for name, test in [('shell', arena.shell), ('jump', arena.old_foot),
                       ('posts', arena.pillars), ('rails', arena.rails),
                       ('joints', lambda: arena.corners(False)),
                       ('coping', lambda: arena.corners(True)), ('walk', arena.routes)]:
        try:
            print(f'PASS {name}: {test()}')
        except AssertionError as error:
            print(f'FAIL {name}: {error}')
            failed.append(name)
    return not failed


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path, help='directory containing xd_signal1.pkl and .bsp')
    sys.exit(0 if check(parser.parse_args().folder) else 1)
