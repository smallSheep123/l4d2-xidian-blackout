"""Check only the four DECOR kinds against trusted local map caches, read-only.

    python -B tools/check_litter.py <game-root> [build/trial94] [--details]

The installed VVD position streams are read in memory by model_seams_check.
No assets, scene caches or generated map files are written.
"""
import argparse
from collections import Counter
from math import dist, inf
from pathlib import Path
import pickle

import numpy as np
import shapely as geo

from model_seams_check import (ROOT, DECOR, SKY, collision_brush, depth,
                               footprint, model_seams, ordinary, reader, visible)
from xdu import chapters, ground_litter, scenario


def decor(s):
    return [p for p in s.props if ordinary(p) and p['kind'] in DECOR]


def walls(s):
    return [o for o in s.boxes if not o.owner and SKY not in o.mats
            and (visible(o) or collision_brush(o))]


def contacts(s, read, details=False):
    """Count unique props, even at a joint between two angled boundary strips."""
    boxes = walls(s)
    areas = [footprint(o) for o in boxes]
    tree = geo.STRtree(areas)
    counts = Counter()
    for p in decor(s):
        counts['checked'] += 1
        if p.get('scale', 1) != 1:
            raise ValueError('Vertex reader assumes unit scale', p)
        points = read(p)
        l, b, bottom = points.min(0)
        r, t, top = points.max(0)
        street = wall = graze = False
        for i in tree.query(geo.box(l, b, r, t)):
            o = boxes[i]
            if o.b[5] <= bottom or o.b[2] >= top:
                continue
            if not visible(o) and o.group == p['_group']:
                continue
            pavement = (o.group == 'streets' and getattr(o, 'pave', False)
                        and o.b[5] <= p['origin'][2])
            if not pavement and o.group in ('closures', 'detour'):
                q = points[(points[:, 2] < o.b[5]) & (points[:, 2] > o.b[2])]
                graze |= bool(geo.contains_xy(areas[i], q[:, 0], q[:, 1]).any())
            count, d = depth(o, areas[i], points)
            if not count:
                continue
            if pavement:
                street = True
            else:
                wall = True
                if details:
                    print('penetration', s.chapter, p['kind'], p['origin'],
                          o.group, count, round(d, 2))
        if street or wall:
            counts['contacts'] += 1
            counts['both' if street and wall else 'pavement' if street else 'obstacle'] += 1
        if street:
            counts['pavement_'+p['kind']] += 1
        if wall:
            counts['obstacle_'+p['kind']] += 1
        elif graze:
            counts['light_touch'] += 1
    return counts


def cut_shapes(s, read):
    # Include the low part of the actual prop. A concrete foot can be much
    # wider than the corresponding thin wire-mesh collision extrusion.
    shapes = [footprint(o) for o in walls(s) if o.group in ('closures', 'detour')
              and o.b[2] < 55 and o.b[5] > 0]
    for p in s.props:
        if p['_group'] not in ('closures', 'detour'):
            continue
        v = read(p)
        low = v[v[:, 2] <= 19, :2]
        if len(low):
            shapes.append(geo.MultiPoint(low).convex_hull)
    return shapes


def verify(s, read, moved, details):
    cuts = cut_shapes(s, read)
    index = geo.STRtree(cuts)
    walks = [geo.Polygon(v) for g, _, v, k in s.surfaces
             if g == 'streets' and k == 'rd_walk']
    walk_index = geo.STRtree(walks)
    course = geo.LineString([p[:2] for p in s.course])
    doors = geo.MultiPoint([tuple(map(float, e['origin'].split()[:2]))
                            for e in s.entities if e.get('classname', '').startswith('prop_door')])
    tasks = geo.MultiPoint([t['pos'][:2] for t in s.tasks])
    clear = np.full(4, inf)
    for p in decor(s):
        if p['_group'] != 'public_furniture':
            continue
        outline = geo.MultiPoint(read(p)[:, :2]).convex_hull
        if index.query(outline, predicate='intersects').size:
            raise ValueError('Fence or footing', s.chapter, p)
        if id(p) not in moved:
            continue
        walk = geo.union_all([walks[i] for i in walk_index.query(outline)])
        if not walk.covers(outline):
            raise ValueError('Overhang off visible sidewalk', s.chapter, p)
        if p['kind'] == 'trash':
            x, y, _ = p['origin']
            bodies = [o for o in s.boxes if o.group == 'public_furniture'
                      and o.b[2] == 3 and o.b[5] == 36
                      and o.b[0]+o.b[3] == 2*x and o.b[1]+o.b[4] == 2*y]
            stains = [q for g, _, q, k in s.surfaces
                      if g == 'public_furniture' and k == 'scare_rd_tar'
                      and abs(sum(v[0] for v in q)-4*x) < .1
                      and abs(sum(v[1] for v in q)-4*y) < .1]
            if len(bodies) != 1 or len(stains) != 1:
                raise ValueError('Spill detached from its hull or stain', p)
            stain = geo.Polygon(stains[0])
            paving = geo.union_all([walks[i] for i in walk_index.query(stain)])
            if not paving.covers(stain) or index.query(stain, predicate='intersects').size:
                raise ValueError('Stain outside the shoulder', p)
            if course.distance(footprint(bodies[0])) < 48:
                raise ValueError('Hull too close to course', p)
        distances = np.array([outline.distance(area) if not area.is_empty else inf
                              for area in (course, doors, tasks, cuts[index.nearest(outline)])])
        clear = np.minimum(clear, distances)
        if details:
            print('move', s.chapter, p['kind'], moved[id(p)], 'to', p['origin'],
                  'clearances', np.round(distances, 2))
        if np.any(distances < [48, 96, 96, 3]):
            raise ValueError('Review clearances', s.chapter, p, distances)
    return clear


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('game', type=Path)
    parser.add_argument('cache', nargs='?', type=Path, default=ROOT/'build/trial94')
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    read = reader(args.game)
    before, after, counts = Counter(), Counter(), Counter()
    minima = np.full(4, inf)
    longest = 0
    for j in chapters.IDS:
        s = pickle.loads((args.cache/f'xd_signal{j}.pkl').read_bytes())
        model_seams.install(s)
        inputs = contacts(s, read, args.details)
        before.update(inputs)
        a = {id(p): tuple(p['origin']) for p in s.props}
        first_course = list(s.course)
        report = ground_litter.install(s)
        counts.update(report)
        if report.get('incomplete') or set(a) != {id(p) for p in s.props}:
            raise ValueError('Missing assembly', j)
        changed = {id(p): a[id(p)] for p in s.props if tuple(p['origin']) != a[id(p)]}
        # Finished sectors already include these hulls. Only replan when
        # install just moved them. A second plan on a finished sector also
        # picks up the door leaves added after planning, unrelated to litter.
        if report.get('hulls') and changed:
            scenario.plan_course(s)
            if s.course != first_course:
                raise ValueError('Route changed', j)
        for p in s.props:
            longest = max(longest, dist(a[id(p)], p['origin']))
        # Also identify corrected placements when reading a pre-fitted cache.
        fitted = changed.copy()
        from xdu.sector import site
        for kind, table in [('papers', ground_litter._PAPER), ('rubble', ground_litter._STONE)]:
            expected = {site(s,j,x+dx,y+dy) for (x, y), (dx, dy, _) in table.get(j, {}).items()}
            for p in decor(s):
                if p['kind'] == kind and tuple(p['origin'][:2]) in expected:
                    fitted.setdefault(id(p), 'cached')
        for bag, paper, (dx, dy), (px, py), _ in ground_litter.assemblies(j):
            paper = (paper[0] + px, paper[1] + py)
            for p in decor(s):
                for kind, (x, y) in [('trash', bag), ('papers', paper)]:
                    if p['kind'] == kind and tuple(p['origin'][:2]) == site(s,j,x+dx,y+dy):
                        fitted.setdefault(id(p), 'cached')
        minima = np.minimum(minima, verify(s, read, fitted, args.details))
        outputs = contacts(s, read, args.details)
        after.update(outputs)
        print(j, 'checked', outputs['checked'], 'original', inputs['contacts'],
              'moved', len(changed), 'verified', len(fitted),
              'road only', outputs['pavement'], 'other', outputs['obstacle']+outputs['both'])
    print('Input', before)
    print('Output', after)
    print('Fitted', counts, 'max delta', round(longest, 2))
    print('Minimum HU to path, door pivot, task and barrier', np.round(minima, 2))
    if after['obstacle'] or after['both'] or after['light_touch']:
        raise SystemExit('Check the remaining non-pavement contacts with --details')


if __name__ == '__main__':
    main()
