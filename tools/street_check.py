"""Measure street crossings on the campaign VPK. Reports changes, never requires a detour."""
import argparse
import hashlib
import heapq
import json
import math
from pathlib import Path

import routecheck as rc

BASELINE = rc.ROOT / "docs/street-baseline.json"
DEFAULT_REPORT = rc.ROOT / "dist/streets.json"
# Explicit review set: links on foot in the open, road approaches from/to a ground-floor
# room, plus the two halves of the southern underpass. Exclude indoor and stair runs.
STREETS = {
    1: [1, 5, 16, 17, 18, 19],
    2: [6, 7, 8, 9, 13, 14, 15, 16, 17, 18, 19],
    3: [1, 2, 3, 4, 5, 6, 8, 11, 14, 17, 18, 19],
    4: [4, 7, 8, 9, 12, 13, 14, 15, 16, 17, 18, 19, 20],
}
LONG = 2048
NEAR = 128


def clamp(point, rect):
    x, y, u, v = rect
    return (min(max(point[0], x), u), min(max(point[1], y), v))


def portal(rects, i, j):
    x, y, u, v = rects[i]
    a, b, c, d = rects[j]
    p, q = (max(x, a), max(y, b)), (min(u, c), min(v, d))
    if p[0] > q[0] or p[1] > q[1] or (p[0] != q[0] and p[1] != q[1]):
        raise ValueError(f"NAV areas {i+1} and {j+1} do not share a portal")
    return p, q


def interval(a, b, p, q):
    """Parameter interval where a+t(b-a) touches the closed axis-aligned portal p..q."""
    lo, hi = 0.0, 1.0
    for origin, end, low, high in zip(a, b, p, q):
        delta = end-origin
        if not delta:
            if not low <= origin <= high:
                return None
            continue
        s, t = (low-origin)/delta, (high-origin)/delta
        lo, hi = max(lo, min(s, t)), min(hi, max(s, t))
        if lo > hi + 1e-10:
            return None
    return lo, hi


def crossing(rects, links, blocked, start, end):
    """Use actual shared NAV edges, not line of sight or a ratio of graph lengths.

    First trace a monotonic 2-D segment over connected walkable polygons. Then
    minimize the maximum lateral deviation necessary to reach the end, allowing
    backtracking. Rectangles and the swept capsule are convex, so any pair of
    reachable portals in the capsule can be joined inside the current area.
    """
    first, last = start["area"]-1, end["area"]-1
    a = clamp(start["position"], rects[first])
    b = clamp(end["position"], rects[last])
    todo = [(0., first)]
    best = {first: 0.}
    while todo:
        t, i = heapq.heappop(todo)
        if t > best[i]:
            continue
        if i == last:
            return True, 0.0
        for j in links[i]:
            if j in blocked or best.get(j, math.inf) <= t:
                continue
            bounds = interval(a, b, *portal(rects, i, j))
            if bounds and bounds[1] >= t-1e-10:
                at = max(t, bounds[0])
                if at < best.get(j, math.inf):
                    best[j] = at
                    heapq.heappush(todo, (at, j))

    todo = [(0., first)]
    best = {first: 0.}
    while todo:
        cost, i = heapq.heappop(todo)
        if cost > best[i]:
            continue
        if i == last:
            return False, round(cost, 1)
        for j in links[i]:
            if j in blocked or best.get(j, math.inf) <= cost:
                continue
            p, q = portal(rects, i, j)
            # Distance between disjoint segments is attained at an endpoint.
            width = 0 if interval(a, b, p, q) else min(
                rc.lateral(p, a, b), rc.lateral(q, a, b),
                rc.lateral(a, p, q), rc.lateral(b, p, q))
            candidate = max(cost, width)
            if candidate < best.get(j, math.inf):
                best[j] = candidate
                heapq.heappush(todo, (candidate, j))
    raise ValueError(f"Disconnected NAV: {start['label']} -> {end['label']}")


def locked_areas(scene, rects, heights, flags):
    if "end" not in scene.navconfig:
        return {i for i, bits in enumerate(flags) if bits & rc.nm.RESCUE_VEHICLE}
    shutter, = [box.b for box in scene.boxes if (box.owner or {}).get("targetname") == "xd_seal"]
    x, y, z, xx, yy, zz = shutter
    return {i for i, (a, b, c, d) in enumerate(rects)
            if a < xx and c > x and b < yy and d > y and z <= sum(heights[i])/4 <= zz}


def measure(source):
    fingerprint = hashlib.sha256()
    rows = []
    previous = None
    for chapter, name in enumerate(rc.campaign.MAPS, 1):
        scene = rc.campus.make(chapter-1)
        mesh = rc.open_map(source, name)
        fingerprint.update(mesh.data)
        report = rc.route(scene, mesh)
        stops = report["stops"]
        if previous and previous[:2] != stops[0]["position"][:2]:
            raise ValueError("Chapter checkpoint mismatch")
        previous = stops[-1]["position"]
        rects, heights, links, flags = rc.read_nav(mesh)
        locked = locked_areas(scene, rects, heights, flags)
        for leg, start, end in zip(report["legs"], stops, stops[1:]):
            a, b = start["position"], end["position"]
            straight = math.dist(a[:2], b[:2])
            length = leg["distance_hu"]
            index = leg["number"]
            direct, lateral = crossing(rects, links, locked if leg["locked"] else (), start, end)
            street = index in STREETS[chapter]
            rows.append(dict(id=f"{chapter}.{index:02}", map=name, start=leg["start"],
                             finish=leg["finish"], start_hu=list(a), finish_hu=list(b),
                             street=street, long_street=street and straight >= LONG,
                             chord_xy_hu=round(straight, 1), nav_hu=length,
                             ratio=round(length/straight, 3) if straight else None,
                             direct_xy=direct, min_lateral_hu=lateral,
                             narrow_corridor=lateral <= NEAR))
    if len(rows) != 80:
        raise ValueError(f"Expected 80 legs, found {len(rows)}")
    return dict(nav_sha256=fingerprint.hexdigest(),
                method=dict(chord_xy_hu="起终点水平距离，未计高差。",
                            nav_hu="routecheck 在任务范围内沿 NAV 中心、共享边中点计算的三维图最短距离，包含坡道和网格折线。",
                            direct_xy="起终点投影到对应 NAV 区域后，能否沿水平直线依次通过相连的可走边。计入关门与救援限制，允许沿坡升降和贴边，不代表实机无遮挡。",
                            min_lateral_hu="任取可行路径相对投影直线段所需的最小最大横向偏移。允许折返，不以绕路为验收条件。",
                            narrow_corridor="路径可留在直线两侧各 128 HU 内，可能仍需小幅转向。",
                            long_street="手选街面、首层出入口、桥隧衔接路段中水平距离至少 2048 HU 的路段。"),
                counts=counts(rows), legs=rows)


def counts(rows):
    long = [r for r in rows if r["long_street"]]
    return dict(legs=len(rows), direct_xy=sum(r["direct_xy"] for r in rows),
                long_streets=len(long), long_direct_xy=sum(r["direct_xy"] for r in long),
                long_narrow=sum(r["narrow_corridor"] for r in long),
                long_nav_hu=round(sum(r["nav_hu"] for r in long), 1))


def compare(result, baseline):
    old = {r["id"]: r for r in baseline["legs"]}
    changes = dict(no_longer_direct=[], now_direct=[], left_narrow_corridor=[],
                   entered_narrow_corridor=[], changed_endpoints=[])
    for row in result["legs"]:
        key = row["id"]
        before = old[key]
        if any(before[k] != row[k] for k in ("start_hu", "finish_hu", "map")):
            changes["changed_endpoints"].append(key)
            row["comparable"] = False
            continue
        row.update(comparable=True, previous_nav_hu=before["nav_hu"],
                   previous_direct_xy=before["direct_xy"],
                   previous_min_lateral_hu=before["min_lateral_hu"],
                   delta_nav_hu=round(row["nav_hu"]-before["nav_hu"], 1),
                   delta_lateral_hu=round(row["min_lateral_hu"]-before["min_lateral_hu"], 1))
        for flag, positive, negative in (("direct_xy", "now_direct", "no_longer_direct"),
                                         ("narrow_corridor", "entered_narrow_corridor", "left_narrow_corridor")):
            if row[flag] != before[flag]:
                changes[positive if row[flag] else negative].append(key)
    long_ids = {key for key, row in old.items() if row["long_street"]}
    result.update(baseline_version=baseline["version"], baseline_nav_sha256=baseline["nav_sha256"],
                  baseline_counts=baseline["counts"], changes=changes,
                  long_street_changes={k: [key for key in ids if key in long_ids]
                                       for k, ids in changes.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    rc.source_arguments(parser)
    parser.add_argument("--json", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--baseline", type=Path, default=BASELINE)
    parser.add_argument("--capture", metavar="VERSION", help="Write baseline only, refusing to overwrite")
    args = parser.parse_args()
    result = measure(args.source)
    if args.capture:
        result["version"] = args.capture
        target = args.baseline
    else:
        compare(result, json.loads(args.baseline.read_text(encoding="utf-8")))
        target = args.json
        if target.resolve() == args.baseline.resolve():
            parser.error("Choose an output path different from the baseline.")
    target.parent.mkdir(exist_ok=True, parents=True)
    with target.open("x" if args.capture else "w", encoding="utf-8") as handle:
        json.dump(result, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    if "changes" in result:
        print("Baseline", result["baseline_version"], result["baseline_counts"])
        print("All changes", result["changes"])
        print("Long street changes", result["long_street_changes"])
    print("Current", result["counts"])
    for row in result["legs"]:
        if not (row["long_street"] or row["direct_xy"] or row.get("previous_direct_xy")
                or row.get("comparable") is False):
            continue
        before = ""
        delta = ""
        if row.get("comparable"):
            before = f"{row['previous_direct_xy']} -> "
            delta = (f"  delta NAV {row['delta_nav_hu']:+.0f}"
                     f"  lateral {row['delta_lateral_hu']:+.0f}")
        elif row.get("comparable") is False:
            delta = "  endpoints changed"
        print(f"{row['id']} {row['start']} -> {row['finish']}  "
              f"XY {row['chord_xy_hu']:.0f}  NAV {row['nav_hu']:.0f}  "
              f"direct {before}{row['direct_xy']}  lateral {row['min_lateral_hu']:.0f}{delta}")


if __name__ == "__main__":
    main()
