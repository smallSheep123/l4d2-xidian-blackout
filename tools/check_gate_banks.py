"""Check the hand-built earth returns at the road gates, after opening.

    python -B tools/check_gate_banks.py [build/trial94]

Only reads matching BSP/NAV pairs for chapters 1 and 9. Works on a folder
with just one of the two. No scene cache, installed assets or game needed.
"""
import argparse
from math import ceil, dist
from pathlib import Path
import sys

import numpy as np
import shapely as geo

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'tools'), str(ROOT/'src')]
from check_signs import World
from xdu.sector import SITE_ORIGINS, FRAMES
from xdu import action_check as ac, transition_check as tc


# Survey axes in local map coordinates. Only used to select the test area.
# Both the actual slope height and solid planes come from the compiled BSP.
RETURNS = {
    1: (((2254, -2764), (2610, -2714), (2832, -2672), (2974, -2555)),
        ((3804, -2555), (3945, -2417), (4181, -2428), (4330, -2424))),
    9: (((3844, 1992), (3890, 2126), (3961, 2227), (3978, 2389)),),
}
PATHS = {
    1: (((3150, -2440), (3150, -2620), (2952, -2620)),
        ((3150, -2440), (3150, -2660), (3890, -2660), (3890, -2518))),
    9: (((3790, 1329), (3958, 1329), (3958, 1955), (3891, 1978)),),
}
SHOULDER = 54
SOIL = {'xdu/rd_shadow', 'xdu/rd_moss', 'xdu/rd_verge', 'xdu/rd_bed'}


def point(q):
    return tuple(round(float(v), 1) for v in q)


def heights(world, xy):
    """Highest visible bank triangle above each XY. Ignore vertical ends."""
    height = np.full(len(xy), -np.inf)
    ids = world.nearby((*xy.min(0), 0), (*xy.max(0), 145))
    for j in ids:
        poly, info = world.faces[j]
        if world.tex[info][0] not in SOIL or world.high[j, 2] < SHOULDER:
            continue
        for a, b in zip(poly[1:-1], poly[2:]):
            u, v = a-poly[0], b-poly[0]
            matrix = np.stack((u[:2], v[:2]))
            if abs(np.linalg.det(matrix)) < .01:
                continue
            f, g = ((xy-poly[0, :2]) @ np.linalg.inv(matrix)).T
            hit = (f >= -1e-5) & (g >= -1e-5) & (f+g <= 1.00001)
            z = poly[0, 2] + f[hit]*u[2] + g[hit]*v[2]
            height[hit] = np.maximum(height[hit], z)
    return height


def steps(a, b):
    return np.linspace(a, b, ceil(dist(a, b))+1)


class Approach:
    """Use only floor NAV areas reachable from the gate by directed links."""
    def __init__(self, path, bsp):
        self.walk = tc._Walking(None, bsp, [])
        nav = ac.Cut.__new__(ac.Cut)
        nav.n = path.stem
        nav.nav(path.with_suffix('.nav').read_bytes(), path.stat().st_size)
        leaf, = (e for e in bsp.entities['func_door'] if e.get('targetname') == 'xd_lane_gate')
        x, y, _ = tc.xyz(leaf)
        seed, gap, _ = nav.snap((x, y, 5))
        if gap > 20:
            raise ValueError(path.name, 'no NAV at gate', gap)
        nav.length(tc.xyz(bsp.entities['info_player_start'][0]), (x, y, 5))
        live = {seed}
        todo = [seed]
        while todo:
            for neighbor in nav.edges[todo.pop()]:
                if neighbor not in live:
                    live.add(neighbor)
                    todo.append(neighbor)
        self.ids = np.array(sorted(i for i in live if -12 <= nav.rects[i][2] < 20))
        self.rects = np.asarray(nav.rects)[self.ids]
        self.tree = geo.STRtree(geo.box(*self.rects[:, (0, 1, 3, 4)].T))

    def approach(self, pos):
        # NAV need not cover the last step. Confirm the whole walk from the
        # nearest linked area, including angled side planes, at <=1 HU steps.
        candidates = self.tree.query(geo.Point(pos), predicate='dwithin', distance=128)
        rects = self.rects[candidates]
        near = np.clip(pos, rects[:, :2], rects[:, 3:5])
        for j in np.argsort(np.linalg.norm(near-pos, axis=1)):
            previous = rects[j, 2]
            for x, y in steps(near[j], pos):
                previous = self.walk.foot(x, y, 5, previous)[0]
                if previous is None:
                    break
            if previous is not None:
                return int(self.ids[candidates[j]])+1, point(near[j])
        return None


def section(world, access, a, b):
    # A 4 HU grid reaches both end caps. Enough slack to allow stepped
    # approximation of the skirt. Test the centre of a standing player,
    # never just the edge of their 32 HU wide hull or a clipped boot.
    length = dist(a, b)
    u, v = (np.subtract(b, a)/length)
    along, across = np.meshgrid(np.linspace(0, length, ceil(length/4)+1),
                                np.arange(-120, 33, 4))
    xy = a + along.reshape(-1, 1)*(u, v) + across.reshape(-1, 1)*(-v, u)
    top = heights(world, xy)
    samples = np.flatnonzero(top >= SHOULDER)
    if not len(samples):
        raise ValueError('No compiled bank geometry at', a, b)
    free, live = 0, []
    for i in samples:
        x, y = xy[i]
        z = access.walk.foot(x, y, 5, 5)[0]
        if z is None or top[i] < z+SHOULDER:
            continue
        free += 1
        source = access.approach(xy[i])
        if source:
            live.append((i, z, source))
    print(' ', a, '->', b, 'shoulder samples', len(samples),
          'standable', free, 'reachable', len(live))
    if live:
        ids = [i for i, _, _ in live]
        i, z, (area, start) = max(live, key=lambda row: top[row[0]]-row[1])
        print('   XY bounds', point(xy[ids].min(0)), point(xy[ids].max(0)),
              'example NAV', area, start, '->', point((*xy[i], z)),
              'soil above feet', round(float(top[i]-z), 1))
    return bool(live)


def replay(world, access, path):
    walked = []
    z = 5
    for leg, (a, b) in enumerate(zip(path, path[1:])):
        for x, y in steps(a, b):
            z = access.walk.foot(x, y, 5, z)[0]
            if z is None:
                if leg == 0:
                    raise ValueError('Gate centre blocked after opening', point((x, y)))
                break
            walked.append((x, y, z))
        if z is None:
            break
    samples = np.asarray(walked)
    inside = heights(world, samples[:, :2]) - samples[:, 2]
    hits = np.flatnonzero(inside >= SHOULDER)
    print('  replay', path, 'last stand', point(walked[-1]),
          'first shoulder entry', point(walked[hits[0]]) if len(hits) else 'none')
    return bool(len(hits))


def check(path, chapter):
    world = World(path.read_bytes(), path.parent)
    access = Approach(path, tc.BSP(path))
    print(path.name, 'linked ground NAV areas', len(access.ids))
    failures = 0
    shift = np.subtract(SITE_ORIGINS[chapter], FRAMES[chapter][:2])
    for route in PATHS[chapter]:
        route = np.add(route, shift)
        failures += replay(world, access, route)
    for bank in RETURNS[chapter]:
        bank = np.add(bank, shift)
        for a, b in zip(bank, bank[1:]):
            failures += section(world, access, a, b)
    return failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path, nargs='?', default=ROOT/'build/trial94')
    args = parser.parse_args()
    checked = failures = 0
    for chapter in RETURNS:
        path = args.folder/f'xd_signal{chapter}.bsp'
        if path.exists():
            failures += check(path, chapter)
            checked += 1
    if not checked:
        parser.error('expected xd_signal1.bsp or xd_signal9.bsp with matching NAV')
    if failures:
        raise SystemExit(f'{failures} reachable shoulder penetrations (sections and replays)')
    print('PASS', checked, 'maps, no reachable shoulder penetration')


if __name__ == '__main__':
    main()
