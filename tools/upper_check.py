"""Trace two stair routes for each upper floor in the exported L4D2 NAV."""
import argparse
from collections import Counter, deque
import hashlib
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'src'), str(ROOT/'tools')]
import campus
import campaign
import navmesh as nm
from routecheck import chapter_nav, open_map, read_nav, source_arguments


def require(condition, message):
    if not condition:
        raise ValueError(message)


def search(links, start, allowed):
    parent = {start: None}
    queue = deque([start])
    while queue:
        i = queue.popleft()
        for j in links[i]:
            if j in allowed and j not in parent:
                queue.append(j)
                parent[j] = i
    return parent


def flight_ids(stair, low, high, rects, heights, links, first_tread=None):
    """Match actual stair strips by their footprint and rise, including the top lip."""
    x, y, dx, dy, width, n, run, rise = stair
    half = width/2 - nm.MARGIN
    length = n*run
    spans = []
    for i, (a, b, c, d) in enumerate(rects):
        if dx:
            if (b, d) != (y-half, y+half):
                continue
            near, far = sorted(((a-x)*dx, (c-x)*dx))
        else:
            if (a, c) != (x-half, x+half):
                continue
            near, far = sorted(((b-y)*dy, (d-y)*dy))
        if near < length and (far > 0 or (first_tread and far==0 and abs(max(heights[i])-first_tread)<1)) and low <= min(heights[i]) and low+1 < max(heights[i]) < high+1:
            spans.append((near, far, i))
    spans.sort()
    ids = [i for _, _, i in spans]
    require(len(ids) > 1 and spans[0][0] <= 0 and spans[-1][1] >= length,
            f'Missing stair strip at {stair} from {low} to {high}')
    for (_, edge, i), (other, _, j) in zip(spans, spans[1:]):
        require(edge == other and j in links[i] and i in links[j], f'Gap on {stair} at {edge}')
    for tread in range(n):
        s = (tread+.5)*run
        a, b, i = next(span for span in spans if span[0] <= s <= span[1])
        z, zz = heights[i][:2]
        if dx+dy < 0:
            z, zz = zz, z
        actual = z+(zz-z)*(s-a)/(b-a)
        require(abs(actual-low-(tread+1)*rise) <= 18, f'Wrong tread elevation on {stair} at {s}')
    return ids


def inspect(scene, path):
    path = chapter_nav(path)
    rects, heights, links, flags = read_nav(path)
    decks = {}
    stairs = set()
    for f in scene.upper:
        bounds, z, low = tuple(f['bounds']), f['z'], f.get('from_z', 0)
        if f.get('annex'):
            matched=[(name,x,y,h) for name,x,y,*z0 in scene.waypoints if name.startswith('海棠北翼') and z0==[z] for h in z0]
            require(matched, 'Missing north wing sample')
            for name,x,y,h in matched:
                require(any(nm._offset(r,(x,y,h),heights[i])<=nm.CELL for i,r in enumerate(rects)),name)
            continue
        if not f['stairs']:
            # Outdoor drying balconies are through doorways, same deck height.
            pts=[(u,v,h) for _,u,v,h in scene.drying_decks if h==z and bounds[0]<=u<=bounds[2] and bounds[1]<=v<=bounds[3]]
            require(len(pts)==1, f'Unidentified level appendage {bounds}')
            require(any(nm._offset(r,pts[0],heights[i])<=nm.CELL for i,r in enumerate(rects)), f'Missing balcony {bounds}')
            continue
        x, y = nm._center(bounds)
        building, = [f.get('place','plaza')] if f.get('outdoor') else [key for key, u, v, w, h in scene.buildings
                     if abs(x-u)*2 < w and abs(y-v)*2 < h]
        require((bounds, z) not in decks and z > low and len(f['stairs']) == 2,
                f'Expected one deck with two stairs at {building} {bounds} z={z}')
        flights = [flight_ids(st, low, z, rects, heights, links, f.get('first_tread')) for st in f['stairs']]
        for flight in flights:
            require(not stairs.intersection(flight), f'Shared staircase at {building} z={z}')
            stairs.update(flight)
        decks[bounds, z] = dict(building=building, low=low, flights=flights)

    # Approach ground-level stairs from spawn without climbing another building
    # or using the locked terminal checkpoint or rescue vehicle.
    shutters = [o.b for o in scene.boxes if (o.owner or {}).get('targetname') == 'xd_seal']
    ground = {i for i, (x, y, xx, yy) in enumerate(rects)
              if max(heights[i]) < 18+nm.Z and i not in stairs and not flags[i] & nm.RESCUE_VEHICLE
              and not any(x < c and xx > a and y < d and yy > b for a, b, _, c, d, _ in shutters)}
    seed = min(ground, key=lambda i: nm._offset(rects[i], scene.start, heights[i]))
    require(flags[seed] & nm.CHECKPOINT and nm._offset(rects[seed], scene.start, heights[seed]) <= nm.CELL,
            f'{path.stem} missing start')
    reachable = search(links, seed, ground)
    for (bounds, z), deck in decks.items():
        a, b, c, d = bounds
        deck['flat'] = {i for i, (x, y, xx, yy) in enumerate(rects)
                        if a <= x < xx <= c and b <= y < yy <= d and i not in stairs
                        and z <= min(heights[i]) <= max(heights[i]) < z+18+nm.Z}

    rows = []
    for (bounds, z), deck in decks.items():
        a, b, c, d = bounds
        where = f"{path.stem} {deck['building']} z={z} bounds={bounds}"
        points = [(name, (x, y, z)) for name, x, y, *h in scene.waypoints
                  if h == [z] and a <= x <= c and b <= y <= d]
        require(points and deck['flat'], f'No standing point or floor at {where}')
        points.sort(key=lambda p: math.dist(p[1][:2], nm._center(bounds)))
        anchor = None
        for label, point in points:
            i = min(deck['flat'], key=lambda k: nm._offset(rects[k], point, heights[k]))
            require(nm._offset(rects[i], point, heights[i]) <= nm.CELL, f'{where}: {label} off deck')
            if anchor is None:
                anchor = i
                local = search(links, anchor, deck['flat'])
            require(i in local, f'{where}: {label} requires leaving the floor')

        # Truncate the graph to this stack and *one* staircase at every level.
        # Route A enters by the first stack. Route B exits by the other.
        paths = []
        for side in (0, 1):
            level, allowed, descent = z, set(), []
            while level:
                require((bounds, level) in decks, f'{where}: missing lower deck z={level}')
                lower = decks[bounds, level]
                flight = lower['flights'][side]
                allowed.update(lower['flat'])
                allowed.update(flight)
                descent.extend(reversed(flight))
                level = lower['low']
            feet = [i for i in links[descent[-1]] if i in reachable]
            require(feet, f'{where}: stair {side+1} has no ground approach')
            parent = search(links, anchor, allowed.union(feet))
            foot = next((i for i in feet if i in parent), None)
            require(foot is not None, f'{where}: stair {side+1} cannot reach ground alone')
            path_ids = []
            while foot is not None:
                path_ids.append(foot)
                foot = parent[foot]
            require([i for i in reversed(path_ids) if i in stairs] == descent,
                    f'{where}: wrong order or skipped stair strip')
            require(all(j in links[i] and i in links[j] for i, j in zip(path_ids, path_ids[1:])),
                    f'{where}: one-way stair route')
            paths.append([i+1 for i in path_ids])
        rows.append(dict(building=deck['building'], bounds=bounds, z=z, from_z=deck['low'],
                         anchor=points[0][0], anchor_xyz=points[0][1], waypoint_count=len(points),
                         entrance_area_ids=paths[0], exit_area_ids=paths[1][::-1]))
    return dict(map=path.stem, nav_sha256=hashlib.sha256(path.data).hexdigest(),
                bsp_size_checked=path.bsp_size is not None,
                decks=rows, upper_floors=len(rows), routes=2*len(rows),
                stadium_decks=sum(r['building'] == 'sport' for r in rows))


def main():
    from upstairs import PROGRAMS
    from wings import LEVELS
    cli = argparse.ArgumentParser(description=__doc__)
    source_arguments(cli)
    cli.add_argument('--chapter', type=int, choices=range(1, 5), help='One chapter only (1–4)')
    cli.add_argument('--json', type=Path, help='Write ordered NAV IDs for both routes per floor')
    args = cli.parse_args()
    reports = []
    expected = Counter({key: LEVELS.get(key, 2)-1 for key in PROGRAMS})
    expected['plaza'] = 1
    expected['annex_terrace'] = 1
    expected['sport'] = 2
    expected['mus'] = 1
    expected['swim'] = 2
    expected['dc'] = 1
    expected.update({'hc':1,'dxc':1})
    for chapter, name in enumerate(campaign.MAPS, 1):
        if args.chapter is not None and chapter != args.chapter:
            continue
        report = inspect(campus.make(chapter-1), open_map(args.source, name))
        actual = Counter(row['building'] for row in report['decks'])
        require(actual == expected, f'{name}: missing {expected-actual}, unexpected {actual-expected}')
        reports.append(report)
        print(f"{name}: {report['upper_floors']} decks, {report['stadium_decks']} stadium galleries, "
              f"{report['routes']} stair routes")
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps({'maps': reports}, ensure_ascii=False, indent=2)+'\n',
                             encoding='utf-8')


if __name__ == '__main__':
    main()
