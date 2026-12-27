"""Check the Director masks in compiled campaign BSP + NAV pairs (read only).

    python -B tools/check_sanctuary.py --build build/trial94

Run after the final NAV write. Derive the rooms from changelevel volumes,
native door hinges, player starts and rescue entities, not the scene cache.
These are initial spawn exclusions, not restrictions on survivor movement,
manual test spawns or an infected that has already entered the world.
"""
import argparse
from collections import Counter
import heapq
from math import dist, hypot
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from xdu import chapters
from xdu import transition_check as tc

# Deliberately independent from the generator's constants and selection code.
# L4D2 16.14 SpawnAttributes, not the first attribute word of an area.
EMPTY, START, CHECK, NO_MOBS = 2, 128, 2048, 8192
VEHICLE, CLOSET, NO_THREAT = 32768, 65536, 524288
QUIET = EMPTY | NO_MOBS
SAFE = QUIET | NO_THREAT
require = tc.require


def _threshold(door, checkpoint):
    """Offset the model's hinge to the centre of its opening at floor height."""
    x, y, z = tc.xyz(door)
    yaw = round(tc.xyz(door, 'angles')[1]) % 360
    require(yaw % 90 == 0, door['targetname'], 'non-cardinal door')
    a, b = tc.DIRS[yaw//90]
    offset, height = (26.56, 53.37) if checkpoint else (28, .25)
    return round(x-b*offset, 3), round(y+a*offset, 3), round(z-height, 3)


def _near(area, point):
    """Nearest point of a rectangular NAV footprint, including slope height."""
    l, b, z, r, t, _, ne, sw = area
    x, y, h = point
    u, v = min(max(x, l), r), min(max(y, b), t)
    dz = z+(ne-z)*(u-l)/(r-l)+(sw-z)*(v-b)/(t-b)-h
    return hypot(u-x, v-y, dz), abs(dz)


def _opening(nav, root):
    """Walk the first bends by portal links, independently of world radius."""
    def centre(k):
        a = nav[k][0]
        return tuple((a[j]+a[j+3])*.5 for j in range(3))
    queue, seen = [(0, root)], set()
    while queue:
        cost, k = heapq.heappop(queue)
        if k in seen:
            continue
        seen.add(k)
        require(nav[k][1] & NO_THREAT, 'boss on opening route', k, round(cost))
        p = centre(k)
        for j in nav[k][2]:
            if j not in seen:
                d = cost + dist(p, centre(j))
                if d <= 1727:
                    heapq.heappush(queue, (d, j))


def chapter(base, i, nav_dir=None):
    name = f'xd_signal{i}'
    bsp = base/(name+'.bsp')
    data = tc.BSP(bsp)
    entities = data.entities
    nav = tc.navigation((nav_dir or base)/(name+'.nav'), bsp.stat().st_size)
    rooms = {k for k, (_, f, _) in nav.items() if f & CHECK}
    closets = {k for k, (_, f, _) in nav.items() if f & CLOSET}
    player = tc.xyz(tc.one(entities['info_player_start'], name))
    root = tc.on_nav(nav, *player) & rooms
    require(root, name, 'unmarked player start')
    _opening(nav, min(root))
    starts = tc.walk(nav, root, rooms)
    require(tc.walk(nav, root, set(nav)) == set(nav), name, 'disconnected NAV')
    require(not rooms & closets, name, 'rescue in checkpoint')
    require({k for k, (_, f, _) in nav.items() if f & START} == (starts if i == 1 else set()),
            name, 'PLAYER_START and incoming checkpoint disagree')
    for e in entities['info_survivor_position']:
        require(tc.on_nav(nav, *tc.xyz(e)) & starts, name, 'survivor start', tc.xyz(e))

    z = min(nav[k][0][2] for k in root)
    spawn = (*player[:2], z)
    # Minimum tested clearance, with room for fractional NAV elevations.
    # In particular the boss gap may grow without suppressing ordinary mobs.
    zones = [('start', spawn, 1024, 150 if i == 1 else 0)]
    ch = chapters.chapter(i)
    pairs = {}
    for change in entities['info_changelevel']:
        end = change['spawnflags'] == '0'
        dest = ch.following if end else ch.previous
        require(change['map'] == f'xd_signal{dest}', name, 'wrong transition', dest)
        landmark = change['landmark']
        marker = tc.one([e for e in entities['info_landmark'] if e['targetname'] == landmark], landmark)
        anchor = tc.xyz(marker)
        zone = rooms-starts if end else starts
        # Collision planes preserve the half-unit centre of an odd-height
        # volume. The model header rounds its extent outwards to whole HU.
        model = int(change['model'][1:])
        hull, slants = tc.one(data.hulls[model], landmark)
        require(not slants and max(abs(a-b) for a, b in zip(hull, data.models[model])) <= .51,
                name, landmark, 'invalid changelevel brush')
        bounds = tuple(a+b for a, b in zip(hull, tc.xyz(change)*2))
        require(zone and tc.walk(nav, {min(zone)}, zone) == zone, name, landmark, 'split area')
        for k in zone:
            a, b, lo, c, d, hi, *_ = nav[k][0]
            require(tc.inside(bounds, a, b, lo) and tc.inside(bounds, c, d, hi+72),
                    name, landmark, 'checkpoint outside changelevel', k)
        # Room positions translate with the map. Compare the trigger relative
        # to its own landmark, allowing different area subdivisions on each side.
        pairs[dest] = landmark, tuple(b-v for b, v in zip(bounds, anchor*2))
        door = 'checkpoint_entrance' if end else 'checkpoint_exit'
        prop = tc.one([e for e in entities['prop_door_rotating_checkpoint']
                       if e['targetname'] == door], door)
        at = _threshold(prop, True)
        zones.append((door, at, 800 if end else 1024, 100))
    require(set(pairs) == {j for j in (ch.previous, ch.following) if j in chapters.IDS}, name, 'missing transition')
    require(bool(rooms-starts) == (i != 15), name, 'unexpected end checkpoint')

    markers = entities['info_survivor_rescue']
    for e in markers:
        require(tc.on_nav(nav, *tc.xyz(e)) & closets, name, 'unmarked rescue', tc.xyz(e))
    for e in entities['prop_door_rotating']:
        key = e.get('targetname', '')
        if key.startswith('xd_store_door_'):
            zones.append((key, _threshold(e, False), 208, 60))
    require(3*sum(label.startswith('xd_store_door_') for label, *_ in zones) == len(markers),
            name, 'rescue doors/points disagree')

    counts = Counter(maps=1, areas=len(nav), checkpoints=len(rooms), rescue_points=len(markers))
    tested = set()
    for k, (area, mask, _) in nav.items():
        l, b, h, r, t, *_ = area
        size = (r-l)*(t-b)
        counts['area_hu2'] += size
        if mask & NO_THREAT:
            counts['no_threat'] += 1
        if k in rooms or k in closets:
            require(mask & SAFE == SAFE, name, 'room exposed', k, mask)
        extra = bool(mask & QUIET and not mask & (CHECK | CLOSET | VEHICLE))
        if extra:
            counts['apron_hu2'] += size
        near = False
        local = False
        for label, at, boss, ordinary in zones:
            gap, height = _near(area, at)
            if gap <= (2112 if label == 'start' else boss+96):
                local = True
            if gap <= boss:
                require(mask & NO_THREAT, name, label, 'boss gap', k, round(gap, 1), at)
            if ordinary and height < 19 and gap <= ordinary:
                require(mask & QUIET == QUIET, name, label, 'exposed threshold', k, at)
                tested.add(label)
            # The entire area gets the flags if its near edge falls under
            # the door. No extra EMPTY / NO_MOBS elsewhere on the route.
            if ordinary and gap <= ordinary+14 and min(area[2], area[5])-21 <= at[2] <= max(area[2], area[5])+21:
                near = True
        require(not extra or near, name, 'quiet flag away from doors', k, area)
        require(not mask & NO_THREAT or local, name, 'boss mask away from rooms', k, area)
    require(tested == {key for key, _, _, ordinary in zones if ordinary},
            name, 'no walkable sill', tested)
    require(0 < counts['no_threat'] < len(nav), name, 'map-wide or missing boss mask')
    return counts, pairs


def check(base, nav_dir=None):
    total, pending = Counter(), {}
    for i in chapters.IDS:
        counts, pairs = chapter(base, i, nav_dir)
        if i > 1:
            landmark, bounds = pending[i]
            other, previous = pairs[chapters.chapter(i).previous]
            require(landmark == other and max(abs(a-b) for a, b in zip(bounds, previous)) < 1.1,
                    i, 'mismatched transition', landmark, other, bounds, previous)
            total['transitions'] += 1
        total.update(counts)
        pending = pairs
        print(f"{i:02} NO_THREAT {counts['no_threat']}/{counts['areas']}, "
              f"checkpoint areas {counts['checkpoints']}, rescue points {counts['rescue_points']}, "
              f"quiet outside rooms {100*counts['apron_hu2']/counts['area_hu2']:.2f}%")
    print('All sanctuary checks passed', dict(total))
    return total


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build', type=Path, default=ROOT/'build'/'trial94',
                        help='BSP and NAV directory or its parent')
    parser.add_argument('--nav-dir', type=Path, help='Separate NAV directory, if re-testing unchanged BSPs')
    args = parser.parse_args()
    directory = args.build/'trial94' if (args.build/'trial94').is_dir() else args.build
    check(directory, args.nav_dir)
