"""Read-only roadside fence exposure from trusted assembled xd_signal*.pkl files.

  .venv/Scripts/python -B tools/check_verges.py build/arena96/reliability NEW
  .venv/Scripts/python -B tools/check_verges.py NEW --chapters 5 8 12 --scope open

Measures distances along s.course, not total asset lengths. The five rays per
side approximate what one notices looking ahead and glancing sideways. Static
opaque wall faces and substantial visible brushwork mask distant fences. We
do not simulate foliage, dynamic entities, fog, or the detailed MDL silhouette.
"""
from __future__ import annotations

import argparse
import json
import math
import pickle
from pathlib import Path
import sys

if __name__ == '__main__':
    sys.dont_write_bytecode = True

import numpy as np
import shapely as geo

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'build/arena96/reliability'
EYE = 62
HIGH = 86                         # 94 HU park fence above 5 HU pavement
ANGLES = (35, 50, 65, 80, 90)
LONG = 512
FIELD = {'north_field', 'south_field'}
SPORT = {'west_sports', 'south_courts', 'invengo_park', 'twin_pools'}
MESH = {'scare_rd_wire', 'scare_rd_park', 'scare_net', 'scare_so_mesh'}
# XY offset to panel centre, length, height. See incident.MODELS and fixtures.fence.
PANELS = {'wire256': (0, -2, 255, 127), 'screen256': (-3, 0, 255, 127),
          'trackwire512': (0, 0, 512, 128), 'trackwire64': (0, 0, 64, 128)}
ROAD = {'rd_asphalt', 'rd_path', 'rd_walk', 'rd_rough', 'rd_slab',
        'rd_red', 'rd_tile', 'rd_court', 'rd_lane', 'rd_granite', 'rd_grey'}


def _category(g):
    if g in FIELD:
        return 'field'
    if g in SPORT:
        return 'sport'
    if g in ('garden_edge', 'garden_front', 'diagonal_street', 'sideyards'):
        return 'garden'
    return g


def _geometry(s):
    """Collect actual visible centre lines. A collision clip alone is never a mesh."""
    roads, roofs, walls = [], [], []

    def edge(a, b, lo, hi, group='', solid=False):
        if lo > EYE + 24 or hi < EYE - 4 or math.dist(a, b) < (4 if group else 20):
            return
        walls.append((a, b, lo, hi, group, solid))

    for g, _, q, material in s.surfaces:
        xy = [v[:2] for v in q]
        lo, hi = min(v[2] for v in q), max(v[2] for v in q)
        m = material.removeprefix('xdu/')
        if hi < EYE - 4:
            if m in ROAD and hi <= 28 and hi-lo <= 1:
                roads.append(geo.Polygon(xy))
            continue
        if lo > EYE + 24:
            continue
        # Only vertical panels. Do not mistake a shadow, sign or projected
        # sloping terrain triangle for a wall at eye level.
        mesh = m in MESH or m == 'cp_sheet'
        if not mesh and (hi-lo < 38 or m.startswith(('scare_', 'glass', 'tools/'))):
            continue
        a, b = min(xy), max(xy)
        if any(abs((x-a[0])*(b[1]-a[1]) - (y-a[1])*(b[0]-a[0])) > 2 for x, y in xy):
            continue
        edge(a, b, lo, hi, g if mesh else '', m == 'cp_sheet')

    for o in s.boxes:
        l, b, lo, r, t, hi = o.b
        if o.owner:
            continue
        poly = getattr(o, 'quad', None) or ((l, b), (r, b), (r, t), (l, t))
        # Upper slabs, ceilings, thick overhanging wings, and safe rooms.
        if 86 <= lo <= 335 and min(r-l, t-b) >= 70:
            roofs.append(geo.Polygon(poly))
        if hi < EYE - 4 or lo > EYE + 24 or max(r-l, t-b) < 20:
            continue
        mats = [m.removeprefix('xdu/') for m in o.mats[:4]]
        if MESH.intersection(mats):
            if r-l > t-b:
                a, c = (l, (t+b)/2), (r, (t+b)/2)
            else:
                a, c = ((l+r)/2, b), ((l+r)/2, t)
            edge(a, c, lo, hi, o.group)
            continue
        if getattr(o, 'transparent', False):
            continue
        # A car's solid proxy blocks a view. Hidden fences, narrow top rails,
        # glass and nodraw shells must not block their own rendered surfaces.
        if o.group != 'traffic' and (hi-lo < 32 or all(
                m.startswith(('tools/', 'scare_', 'glass')) for m in mats)):
            continue
        for i, a in enumerate(poly):
            edge(a, poly[i-1], lo, hi)

    for p in s.props:
        k = p.get('kind')
        if k not in PANELS:
            continue
        x, y, z = p['origin']
        yaw = math.radians(p['yaw'])
        c, t = math.cos(yaw), math.sin(yaw)
        u, v, w, h = (n * p.get('scale', 1) for n in PANELS[k])
        x, y = x + c*u - t*v, y + t*u + c*v
        edge((x-t*w/2, y+c*w/2), (x+t*w/2, y-c*w/2), z, z+h,
             p.get('_group', 'stock'), k == 'screen256')
    return roads, roofs, walls


def _sample(s, step):
    path = np.asarray(s.course, dtype=float)
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path[:, :2], axis=0), axis=1))]
    cuts = np.r_[np.arange(0, arc[-1], step), arc[-1]]
    mid = (cuts[1:] + cuts[:-1]) / 2

    def at(d):
        return np.stack([np.interp(d, arc, coord) for coord in path.T], axis=1)

    # Smooth the NAV's tiny alternating lateral steps over a player stride.
    delta = at(mid+64) - at(mid-64)
    yaw = np.arctan2(delta[:, 1], delta[:, 0])
    return cuts, at(mid), yaw


def _outdoors(p, roads, roofs, scope):
    # Underpasses are not sightlines along an open road. Permit a narrow
    # gap at the kerb or pavement join, but not a parallel indoor corridor.
    ok = (p[:, 2] >= -4) & (p[:, 2] <= 24)
    pts = geo.points(p[:, :2])
    ok[geo.STRtree(roofs).query(pts, predicate='intersects')[0]] = False
    if scope == 'road':
        close = np.zeros(len(pts), bool)
        close[geo.STRtree(roads).query(pts, predicate='dwithin', distance=20)[0]] = True
        ok &= close
    return ok


def _cast(p, yaw, ok, walls, reach):
    """Nearest segment per ray, including opaque occluders. 0 = no exposure."""
    result = np.zeros((len(ok), 2, len(ANGLES)), dtype=int)
    if not walls or not ok.any():
        return result
    xy = np.asarray([w[:2] for w in walls], dtype=float)
    limits = np.asarray([w[2:4] for w in walls])
    # Left is +90 in Source world axes.
    theta = yaw[ok, None, None] + np.radians(ANGLES) * np.array([[1], [-1]])
    ray = np.stack([np.cos(theta), np.sin(theta)], axis=-1).reshape(-1, 2)
    start = np.repeat(p[ok, :2], 2*len(ANGLES), axis=0)
    eye = np.repeat(p[ok, 2] + EYE, 2*len(ANGLES))
    lines = geo.linestrings(np.stack([start, start + reach*ray], axis=1))
    r, w = geo.STRtree(geo.linestrings(xy)).query(lines)
    # Exact planar segment intersections after bounding-box rejection.
    dx, dy = (xy[w, 1] - xy[w, 0]).T
    ax, ay = (xy[w, 0] - start[r]).T
    vx, vy = ray[r].T
    den = vx*dy - vy*dx
    den[np.abs(den) < 1e-8] = np.nan
    dist, u = (ax*dy - ay*dx) / den, (ax*vy - ay*vx) / den
    hit = ((dist >= 0.1) & (dist <= reach) & (u >= 0) & (u <= 1) &
           (limits[w, 0] <= eye[r]) & (limits[w, 1] >= eye[r]))
    r, w, dist = r[hit], w[hit], dist[hit]
    idx = np.lexsort((dist, r))
    _, first = np.unique(r[idx], return_index=True)
    r, w = r[idx[first]], w[idx[first]]
    # A perpendicular gate straight ahead is not a fence running beside us.
    tangent = np.stack([np.cos(yaw[ok]), np.sin(yaw[ok])], axis=1)[r//(2*len(ANGLES))]
    d = xy[w, 1] - xy[w, 0]
    longitudinal = np.abs(np.sum(tangent*d, axis=1)) >= 0.35*np.linalg.norm(d, axis=1)
    screen = np.asarray([bool(v[4]) for v in walls])
    visible = screen[w] & longitudinal & (limits[w, 1] >= eye[r]-EYE+HIGH)
    winners = np.zeros(len(ray), dtype=int)
    winners[r[visible]] = 1 + w[visible]
    result[ok] = winners.reshape(-1, 2, len(ANGLES))
    return result


def _side(hit):
    return (hit.sum(axis=2) >= 2) & hit[:, :, 2:].any(axis=2)


def _runs(active):
    # Strict runs: even one open sample breaks the streak.
    return np.flatnonzero(np.diff(np.r_[False, active, False])).reshape(-1, 2)


def measure(s, step=32, reach=480, scope='road'):
    cuts, p, yaw = _sample(s, step)
    roads, roofs, walls = _geometry(s)
    ok = _outdoors(p, roads, roofs, scope)
    seen = _cast(p, yaw, ok, walls, reach)
    group = np.asarray([''] + [w[4] for w in walls])[seen]
    kind = np.asarray([''] + [_category(w[4]) for w in walls])[seen]
    cover = np.asarray([False] + [w[5] for w in walls])[seen]
    width = np.diff(cuts)
    sides = _side(seen > 0)
    bare = _side((seen > 0) & ~cover)
    both = sides.all(axis=1)
    continuous = np.zeros(len(ok), bool)
    spans = []
    for name, active, ray_set in (('L', sides[:, 0], [0]), ('R', sides[:, 1], [1]),
                                  ('LR', both, [0, 1])):
        for a, b in _runs(active):
            length = cuts[b]-cuts[a]
            if length < LONG:
                continue
            continuous[a:b] = True
            groups = group[a:b, ray_set, :].reshape(-1)
            labels, counts = np.unique(groups[groups != ''], return_counts=True)
            origin = np.asarray(s.campus_origin)
            spans.append(dict(chapter=int(s.chapter), side=name, hu=round(length),
                start=np.rint(p[a]).astype(int).tolist(), end=np.rint(p[b-1]).astype(int).tolist(),
                yaw=round(math.degrees(yaw[a])), route_hu=round(cuts[a]),
                grid=np.round((p[a, :2]+origin)/48, 2).tolist(),
                groups=labels[np.argsort(-counts)[:3]].tolist()))

    metrics = {'route': float(cuts[-1])}
    for name, mask in [('road', ok), ('any', sides.any(axis=1)), ('left', sides[:, 0]),
                       ('right', sides[:, 1]), ('both', both), ('long', continuous),
                       ('mesh', bare.any(axis=1)), ('mesh_both', bare.all(axis=1)),
                       ('garden_edge', _side(group == 'garden_edge').any(axis=1)),
                       ('sheet', _side(cover).any(axis=1))]:
        metrics[name] = float(width[mask].sum())
    for key in ('garden', 'closures', 'detour', 'fence_line', 'field', 'sport', 'finale', 'radio'):
        metrics[key] = float(width[_side(kind == key).any(axis=1)].sum())
    return metrics, sorted(spans, key=lambda x: -x['hu'])


def scan(directory, args):
    chapters, spans = {}, []
    for chapter in args.chapters:
        file = directory / f'xd_signal{chapter}.pkl'
        with file.open('rb') as f:
            scene = pickle.load(f)
        if int(scene.chapter) != chapter:
            raise ValueError(f'Chapter mismatch in {file}')
        metrics, runs = measure(scene, args.step, args.reach, args.scope)
        chapters[chapter] = metrics
        spans.extend(runs)
        del scene
    total = {k: sum(m[k] for m in chapters.values()) for k in metrics}
    spans.sort(key=lambda x: -x['hu'])
    return dict(directory=str(directory), chapters=chapters, total=total,
                worst_both=[x for x in spans if x['side'] == 'LR'][:args.worst],
                worst_side=[x for x in spans if x['side'] != 'LR'][:args.worst])


def _pct(m, key):
    return m[key]*100/m['road'] if m['road'] else float('nan')


def report(row):
    print('\n', row['directory'])
    print('章  样本HU  有围HU  左侧%  右侧%  任侧%  双侧%  长段%  裸网%  园边%  封控%  改道%  校界%  田径%  其他场地%')
    names = ('left', 'right', 'any', 'both', 'long', 'mesh', 'garden', 'closures', 'detour',
             'fence_line', 'field', 'sport')
    for chapter, m in [*row['chapters'].items(), ('Σ', row['total'])]:
        print(f'{chapter:>2} {m["road"]:7.0f} {m["any"]:7.0f}',
              ' '.join(f'{_pct(m, k):6.1f}' for k in names))
    m = row['total']
    print('累计 HU  ' + '  '.join(f'{label} {m[k]:.0f}' for k, label in
        [('route','全路线'), ('left','左'), ('right','右'), ('both','双侧'), ('long','长段'),
         ('mesh','裸网'), ('mesh_both','双侧裸网'), ('sheet','蒙布及挡板'),
         ('garden_edge','garden_edge'), ('finale','终局围挡'), ('radio','实验场')]))
    for k, title in [('worst_both','双侧同时夹道'), ('worst_side','单边连续可见')]:
        if not row[k]:
            continue
        print(title, '位置为首尾样本脚底坐标，角度为起始前进 yaw')
        for x in row[k]:
            print(f'  #{x["chapter"]:02d} {x["side"]:2} {x["hu"]:4d} HU  '
                  f'@{x["route_hu"]:5d}  {x["start"]} → {x["end"]}  '
                  f'yaw {x["yaw"]}°  格 {x["grid"]}  {"/".join(x["groups"])}')


def compare(old, new):
    print('\n新减旧  负值为下降，比例变化按各自实际采样长度算百分点')
    print('章  样本ΔHU  任侧ΔHU  双侧ΔHU  任侧Δpp  双侧Δpp  长段Δpp')
    for ch in [*old['chapters'], 'Σ']:
        a, b = (v['total'] if ch == 'Σ' else v['chapters'][ch] for v in (old, new))
        print(f'{ch:>2}', ' '.join(f'{b[k]-a[k]:+8.0f}' for k in ('road', 'any', 'both')),
              ' '.join(f'{_pct(b,k)-_pct(a,k):+8.1f}' for k in ('any','both','long')))


def main():
    ap = argparse.ArgumentParser(description='估算真实步行线沿途近处的高网与挡板占比，仅读取可信的场景 pkl')
    ap.add_argument('old', type=Path, nargs='?', default=BASE, help='单独检测目录或旧版目录')
    ap.add_argument('new', type=Path, nargs='?', help='可选对照目录')
    ap.add_argument('--chapters', nargs='+', type=int, choices=range(1,16), default=list(range(1,16)))
    ap.add_argument('--worst', type=int, default=4, help='分别显示最长的几条单侧、双侧连续段')
    ap.add_argument('--scope', choices=['road', 'open'], default='road',
                    help='road 仅有路面、步道或广场铺地，open 也含场地、草地等露天地面')
    ap.add_argument('--step', type=int, default=32)
    ap.add_argument('--reach', type=int, default=480)
    ap.add_argument('--json', action='store_true', help='用 JSON 输出原始 HU 距离')
    args = ap.parse_args()
    if args.worst < 0 or args.step <= 0 or args.reach <= 0:
        ap.error('worst 必须非负，step 和 reach 必须为正数')
    rows = []
    for path in (args.old, args.new):
        if path is not None:
            try:
                rows.append(scan(path, args))
            except FileNotFoundError as e:
                ap.error(str(e))
    if args.json:
        print(json.dumps(dict(scope=args.scope, step=args.step, reach=args.reach, high=HIGH,
                              long_hu=LONG, runs=rows), ensure_ascii=False, indent=2))
        return
    print(f'{args.scope}  每 {args.step} HU，眼高 {EYE}，近距 ≤{args.reach}，围挡顶高 ≥{HIGH} HU。'
          f'每侧 {ANGLES}° 首个可见面至少命中 2 条且含 65° 以上。')
    print(f'任侧取左右并集，长段为同侧连续 ≥{LONG} HU 的并集。园边含斜街及前院。'
          '不同来源可同时出现或交替，分项比例不能相加。')
    for row in rows:
        report(row)
    if len(rows) == 2:
        compare(*rows)


if __name__ == '__main__':
    sys.path.insert(0, str(ROOT/'src'))
    main()
