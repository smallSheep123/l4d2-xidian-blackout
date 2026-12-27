"""Check the ordered combat route against the four compiled cooperative NAVs."""

import argparse
from dataclasses import dataclass
import heapq
import json
import math
from pathlib import Path
import struct
import sys
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
import campaign
import campus
import navmesh as nm


@dataclass
class ChapterNav:
    stem: str
    data: bytes
    bsp_size: int | None


def chapter_nav(path):
    if isinstance(path, ChapterNav):
        return path
    bsp = path.with_suffix('.bsp')
    return ChapterNav(path.stem, path.read_bytes(), bsp.stat().st_size if bsp.exists() else None)


def open_map(source, name):
    """Read a loose map or this project's single-file VPK v1 without extracting files."""
    if source.suffix.lower() != '.vpk':
        return chapter_nav(source/(name+'.nav'))
    with source.open('rb') as file:
        magic, version, length = struct.unpack('<III', file.read(12))
        if (magic, version) != (0x55AA1234, 1):
            raise ValueError(f'{source} is not a VPK v1')
        tree = file.read(length)
        pos = 0

        def key():
            nonlocal pos
            end = tree.index(0, pos)
            pos, old = end+1, pos
            return tree[old:end]

        sizes = {}
        while ext := key():
            while folder := key():
                while stem := key():
                    crc, preload, part, offset, size, end = struct.unpack_from('<IHHIIH', tree, pos)
                    pos += 18
                    prefix = tree[pos:pos+preload]
                    pos += preload
                    if (folder, stem) != (b'maps', name.encode()) or ext not in (b'nav', b'bsp'):
                        continue
                    if ext in sizes or (part, end) != (0x7FFF, 0xFFFF):
                        raise ValueError(f'Unexpected VPK entry for {name}')
                    file.seek(12+length+offset)
                    data = prefix + file.read(size)
                    if len(data) != preload+size or zlib.crc32(data) != crc:
                        raise ValueError(f'Bad VPK length or CRC for {name}.{ext.decode()}')
                    sizes[ext] = len(data)
                    if ext == b'nav':
                        nav = data
        if sizes.keys() != {b'nav', b'bsp'}:
            raise ValueError(f'{source} does not contain a matched NAV and BSP for {name}')
        return ChapterNav(name, nav, sizes[b'bsp'])


def source_arguments(cli):
    group = cli.add_mutually_exclusive_group()
    group.add_argument('--maps', dest='source', type=Path, help='Directory with loose NAV and BSP files')
    group.add_argument('--vpk', dest='source', type=Path, help='Single-file campaign VPK v1')
    package = ROOT/'dist/xd_signal.vpk'
    cli.set_defaults(source=package if package.is_file() else ROOT/'build/addon/maps')


def read_nav(path):
    """Read this project's 16.14 profile. Never regenerate map visibility."""
    source = chapter_nav(path)
    data = source.data
    report = nm.verify(data, source.bsp_size)
    if report['mode'] != 'coop':
        raise ValueError(f'{source.stem} is not a campaign NAV')
    rects, heights, links, flags = [], [], [], []
    pos = 34
    for _ in range(report['areas']):
        x, y, z, xx, yy, zz, ne, sw = struct.unpack_from('<8f', data, pos+8)
        rects.append((x, y, xx, yy))
        heights.append((z, zz, ne, sw))
        pos += 40
        neighbors = []
        for _ in range(4):
            count, = struct.unpack_from('<I', data, pos)
            neighbors.extend(j-1 for j in struct.unpack_from(f'<{count}I', data, pos+4))
            pos += 4 + count*4
        links.append(neighbors)
        pos += 39  # Empty hiding spots, encounters, place and ladders, then timing and light.
        bits, _, visible = struct.unpack_from('<IHI', data, pos)
        flags.append(bits)
        pos += 14 + visible*5
    if pos + 8 != len(data):
        raise ValueError(f'{source.stem} has an unsupported layout')
    return rects, heights, links, flags


def itinerary(scene):
    """The secondary positions are supplies, not mandatory visits."""
    yield '出生点', scene.start
    for stage in scene.active:
        for goal in stage['goals']:
            yield goal['label'], goal['pos']
    if 'end' in scene.navconfig:
        yield '安全屋门外', scene.end
        yield '安全屋内', scene.navconfig['end']
    else:
        yield '终局控制台', scene.end
        yield '西北门撤离区', scene.escape


def lateral(position, a, b):
    """Horizontal distance to a finite leg of the combat route in HU."""
    dx, dy = b[0]-a[0], b[1]-a[1]
    u, v = position[0]-a[0], position[1]-a[1]
    t = min(1, max(0, (u*dx+v*dy)/max(dx*dx+dy*dy, 1)))
    return math.hypot(u-t*dx, v-t*dy)


def route(scene, path):
    rects, heights, links, flags = read_nav(path)
    if len(scene.active) != 3 or any(len(stage['goals']) != 6 for stage in scene.active):
        raise ValueError(f'{path.stem} needs three stages of six objectives')

    def project(i, xy):
        a, b, c, d = rects[i]
        nw, _, ne, sw = heights[i]
        x, y = min(c, max(a, xy[0])), min(d, max(b, xy[1]))
        return x, y, nw + (ne-nw)*(x-a)/(c-a) + (sw-nw)*(y-b)/(d-b)

    centers = [project(i, nm._center(r)) for i, r in enumerate(rects)]
    stops = []
    for label, point in itinerary(scene):
        i = nm._nearest(rects, heights, point, len(rects))
        error = nm._offset(rects[i], point, heights[i])
        if error > nm.CELL:
            raise ValueError(f'{path.stem} / {label} is {error:.1f} HU off the mesh')
        stops.append(dict(label=label, position=point, area=i+1, offset_hu=round(error, 2)))

    # Remove the closed shutter footprint during combat. The final chapter
    # instead keeps the vehicle unavailable until after the radio objective.
    locked = set()
    transition = 'end' in scene.navconfig
    if transition:
        shutter, = [box.b for box in scene.boxes
                    if (box.owner or {}).get('targetname') == 'xd_seal']
        x, y, z, xx, yy, zz = shutter
        for i, (a, b, c, d) in enumerate(rects):
            if a < xx and c > x and b < yy and d > y and z <= centers[i][2] <= zz:
                locked.add(i)
    else:
        locked = {i for i, bits in enumerate(flags) if bits & nm.RESCUE_VEHICLE}
    if not locked:
        raise ValueError(f'{path.stem} has no closed entrance or rescue area')

    def distance(start, finish, blocked, follow_leg=False):
        # A* via shared-edge midpoints. Direct centre-to-centre segments
        # could cross a wall at a T-junction. Include both endpoint offsets
        # within their areas, also when adjacent objectives share an area.
        first, last = start['area']-1, finish['area']-1
        if first in blocked or last in blocked:
            return math.inf
        origin = project(first, start['position'])
        dest = project(last, finish['position'])
        def in_bounds(point):
            # Constrain the offline path search only. The game never locks progress to a corridor.
            dorm=any(list(t['position'][2:])==[934] for t in (start,finish)) and -5580<=point[0]<=-2170 and 8270<=point[1]<=10760
            return not follow_leg or dorm or lateral(point, start['position'], finish['position']) < 1600
        if first == last:
            return math.dist(origin, dest)
        queue = [(0, 0, first)]
        best = {first: 0}
        while queue:
            _, cost, i = heapq.heappop(queue)
            if cost > best[i]:
                continue
            if i == last:
                return cost
            source = origin if i == first else centers[i]
            a, b, c, d = rects[i]
            for j in links[i]:
                if j in blocked:
                    continue
                x, y, xx, yy = rects[j]
                mid = ((max(a, x)+min(c, xx))/2, (max(b, y)+min(d, yy))/2)
                near, far = project(i, mid), project(j, mid)
                target = dest if j == last else centers[j]
                if not in_bounds(mid) or not in_bounds(target):
                    continue
                total = cost + math.dist(source, near) + math.dist(near, far) + math.dist(far, target)
                if total < best.get(j, math.inf):
                    best[j] = total
                    heapq.heappush(queue, (total + math.dist(target, dest), total, j))
        return math.inf

    if not flags[stops[0]['area']-1] & nm.CHECKPOINT:
        raise ValueError(f'{path.stem} does not start at a checkpoint')
    required = nm.CHECKPOINT if transition else nm.RESCUE_VEHICLE
    if not flags[stops[-1]['area']-1] & required:
        raise ValueError(f'{path.stem} has an incorrectly marked destination')
    if not transition and not flags[stops[-2]['area']-1] & nm.FINALE:
        raise ValueError(f'{path.stem} radio outside finale zone')
    if transition and math.isfinite(distance(stops[0], stops[-1], locked)):
        raise ValueError(f'{path.stem} allows bypassing the closed shutter')

    legs = []
    jobs = [g for stage in scene.active for g in stage['goals']]
    objectives = len(stops)-3
    assert len(jobs)==objectives
    for k, (a, b) in enumerate(zip(stops, stops[1:]), 1):
        closed = k <= objectives or (not transition and k == objectives+1)
        hu = distance(a, b, locked if closed else (), k <= objectives)
        if not math.isfinite(hu):
            raise ValueError(f"{path.stem} #{k} no route in allowed corridor: {a['label']} -> {b['label']}")
        if 1 < k <= objectives:
            p, q = a['position'], b['position']
            if math.dist(p[:2], q[:2]) < jobs[k-2]['radius']+jobs[k-1]['radius'] and abs(p[2]-q[2]) < 128:
                raise ValueError(f"{path.stem} #{k} overlapping triggers: {a['label']} -> {b['label']}")
        legs.append(dict(number=k, start=a['label'], finish=b['label'], locked=closed,
                         action=(k+1)//2 if k <= objectives else None,
                         reachable=True, distance_hu=round(hu, 1)))
    actions = [dict(number=k//2+1, through=jobs[k]['label'], destination=jobs[k+1]['label'],
                    passing_encounters=[q['code'] for q in jobs[k:k+2] if q['code'] in campaign.FRONTS],
                    distance_hu=round(legs[k]['distance_hu']+legs[k+1]['distance_hu'], 1))
               for k in range(0, objectives, 2)]
    return dict(map=path.stem, objectives=objectives, actions=actions, stops=stops, legs=legs,
                combat_corridor_hu=1600,
                distance_hu=round(sum(leg['distance_hu'] for leg in legs), 1))


def check(maps):
    chapters = [route(campus.make(i), open_map(maps, name)) for i, name in enumerate(campaign.MAPS)]
    for a, b in zip(chapters, chapters[1:]):
        if a['stops'][-1]['position'][:2] != b['stops'][0]['position'][:2]:
            raise ValueError(f"Safe room mismatch between {a['map']} and {b['map']}")
    return dict(chapters=chapters, objectives=sum(c['objectives'] for c in chapters),
                actions=sum(len(c['actions']) for c in chapters),
                legs=sum(len(c['legs']) for c in chapters), all_reachable=True,
                distance_hu=round(sum(c['distance_hu'] for c in chapters), 1))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    source_arguments(parser)
    parser.add_argument('--json', type=Path, help='Write the complete stop and segment report')
    args = parser.parse_args()
    result = check(args.source)
    for chapter in result['chapters']:
        print(f"{chapter['map']}: {len(chapter['legs'])} legs, {chapter['distance_hu']:,.1f} HU")
    print(f"OK: {result['actions']} actions, {result['objectives']} objectives, "
          f"{result['legs']} legs, {result['distance_hu']:,.1f} HU")
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
