"""L4D2 campaign and survival NAV 16.14 generator. See docs/nav.md for scope."""

import argparse
from collections import defaultdict
import heapq
import json
import math
from pathlib import Path
import struct

MAGIC = 0xFEEDFACE
FLAT = 1 << 29
STAIRS = 1 << 12
BATTLESTATION, FINALE, PLAYER_START, BATTLEFIELD, NOT_CLEARABLE, CHECKPOINT = 32, 64, 128, 256, 1024, 2048
EMPTY, NO_MOBS, RESCUE_VEHICLE = 2, 8192, 32768
# L4D2 spawn attributes (the field before fog and visibility), *not* the
# base movement flags. See the HammerAddons L4D2 func_nav_attribute_region
# definition. Stock c6m1_riverbank uses NO_THREAT over its player starts.
RESCUE_CLOSET, NO_THREAT = 1 << 16, 1 << 19
CELL, MAX_SIDE, MARGIN = 16, 320, 18
EYE, VIEW = 54, 1500
Z = 1 / 32


def _tile(bounds, boxes):
    """Partition free 16-HU cells by floor height before merging into areas."""
    x0, y0, x1, y1 = bounds
    x0, y0 = math.ceil(x0 + MARGIN), math.ceil(y0 + MARGIN)
    width = math.floor((x1 - MARGIN - x0) / CELL)
    height = math.floor((y1 - MARGIN - y0) / CELL)
    if width <= 0 or height <= 0:
        raise ValueError("Empty playable bounds")
    rows = [(1 << width) - 1] * height
    levels = defaultdict(lambda: [0] * height)
    for x, y, z, xx, yy, zz in boxes:
        if zz <= 0 or z >= 90:
            continue
        high = zz >= 18
        if not high and min(xx - x, yy - y) < 2 * CELL:
            # Thin road paint is handled by the conservative height pass.
            continue
        margin = MARGIN if high else 0
        left = max(0, math.floor((x - x0 - margin) / CELL))
        right = min(width, math.ceil((xx - x0 + margin) / CELL))
        if left >= right:
            continue
        top = max(0, math.floor((y - y0 - margin) / CELL))
        bottom = min(height, math.ceil((yy - y0 + margin) / CELL))
        covered = ((1 << (right - left)) - 1) << left
        for j in range(top, bottom):
            if high:
                rows[j] &= ~covered
            else:
                levels[zz][j] |= covered

    # Highest surface wins at road junctions, entrances and plaza overlays.
    for z in sorted(levels, reverse=True):
        mask = levels[z]
        for j in range(height):
            mask[j] &= rows[j]
            rows[j] &= ~mask[j]
        yield from _cover(mask, x0, y0)
    yield from _cover(rows, x0, y0)


def _cover(rows, x0, y0):
    height = len(rows)
    limit = MAX_SIDE // CELL
    for j in range(height):
        # A thin strip split off by a tree or post must not propagate through
        # the rest of the campus. Reset the packing at horizontal bands.
        band_end = min((j // limit + 1) * limit, height)
        while rows[j]:
            i = (rows[j] & -rows[j]).bit_length() - 1
            w, best = limit, 0
            for r in range(j, band_end):
                # Count low one-bits by adding one and counting trailing zeros.
                run = (rows[r] >> i) + 1
                w = min(w, (run & -run).bit_length() - 1)
                if not w:
                    break
                if w * (r - j + 1) > best:
                    best_w, best_h = w, r - j + 1
                    best = w * best_h
            keep = ~(((1 << best_w) - 1) << i)
            for r in range(j, j + best_h):
                rows[r] &= keep
            x, y = x0 + i * CELL, y0 + j * CELL
            yield x, y, x + best_w * CELL, y + best_h * CELL


def _floor_elevations(rects, elevations, boxes):
    """Raise flat areas to their highest surface and slopes to their landing."""
    floors = [(a, b, c, d, h) for a, b, _, c, d, h in boxes if 0 < h < 18]
    for i, (x, y, xx, yy) in enumerate(rects):
        # A 12- or 16-HU first tread is already represented by the slope.
        # Sample only the lowest edge, where the slope meets the approach.
        nw, se, ne, sw = elevations[i]
        if min(nw,se)<0:continue
        if nw != se:
            if min(nw, se) >= 18:
                continue
            if nw == sw:
                x, xx = (x, x+Z) if nw < se else (xx-Z, xx)
            else:
                y, yy = (y, y+Z) if nw < se else (yy-Z, yy)
        level = max((h for a, b, c, d, h in floors
                     if a < xx and c > x and b < yy and d > y), default=0)
        if level:
            elevations[i] = tuple(max(v, level) for v in elevations[i])


def _ramp(bounds, ramp, upper=None, ground_bounds=None):
    """Straight stairs to a floor, or a 360-HU deck and symmetric descent.

    First exclude the whole footprint from the floor. Connect the new strip
    at the exact raster boundaries to avoid gaps or links through side walls.
    Heights are stored in on-disk order NW, SE, NE, SW.
    """
    x, y, dx, dy, width, n, run, rise = ramp
    _check((dx, dy) in ((-1, 0), (1, 0), (0, -1), (0, 1)), 'Stair direction')
    _check(width > MARGIN * 2 and n > 0 and run > 0 and 0 < abs(rise) <= 18, 'Stair dimensions')
    axis = 0 if dx else 1
    direction = dx + dy
    start, cross = (x, y) if dx else (y, x)
    travel = n * run
    length = travel if upper else 2 * travel + (1344 if rise<0 else 360)
    end = start + direction * length
    low, high = sorted((start, end))
    half = width / 2
    if dx:
        block = (low, cross - half, 0, high, cross + half, 90)
    else:
        block = (cross - half, low, 0, cross + half, high, 90)
    origin = math.ceil(bounds[axis] + MARGIN)
    near = origin + CELL * math.floor((low - MARGIN - origin) / CELL)
    far = origin + CELL * math.ceil((high + MARGIN - origin) / CELL)
    # A ground-floor stair inside a stairwell joins two different grids.
    # Align only its foot to the outdoor tile grid. The head stays on the
    # upper-floor raster, which has an independent origin.
    if upper and upper.get('from_z')==0 and ground_bounds is not None:
        bottom=math.ceil(ground_bounds[axis]+MARGIN)
        if direction>0:near=bottom+CELL*math.floor((low-MARGIN-bottom)/CELL)
        else:far=bottom+CELL*math.ceil((high+MARGIN-bottom)/CELL)
    before, after = (low - near, far - high) if direction > 0 else (far - high, low - near)
    side = half - MARGIN
    deck = n * rise
    # The first tread is already one rise high at its near edge. Reach each
    # successive top at that edge, then descend directly from the far lip.
    deck_start = travel - run
    knots = [(-before, 0)]
    # Raised approaches (pool deck) almost meet tread one. Pin its lip to
    # the built height so interpolating from the deck does not overshoot it.
    if upper and 'first_tread' in upper:
        _check(n>=4 and 'from_z' not in upper and rise>0, 'Invalid raised approach')
        knots.append((0,upper['first_tread']))
    knots.extend(((i - 1) * run, i * rise) for i in range(4, n, 4))
    if rise<0:
        knots=[(-before,0),(0,0)]
        knots.extend((i*run,i*rise) for i in range(4,n,4))
        knots.extend((travel+i,deck) for i in (0,448,896,1344))
        knots.extend((length-i*run,i*rise) for i in reversed(range(4,n,4)))
        knots.extend(((length,0),(length+after,0)))
    elif upper and 'from_z' in upper:
        _check(deck==upper['z']-upper['from_z'], 'Flight height mismatch')
        knots.extend(((deck_start, deck), (travel + after, deck)))
        knots=[(a,z+upper['from_z']) for a,z in knots]
    elif upper:
        wall = upper['bounds']
        height = upper['z']
        _check(abs(deck - height) <= 18, 'Top tread must meet the upper floor')
        _check(end == wall[axis if direction > 0 else axis + 2], 'Stair end must meet floor edge')
        _check(wall[1-axis] <= cross - side and cross + side <= wall[3-axis],
               'Stair exit outside upper floor')
        # Continue through the doorway to the first row of floor cells.
        edge = math.ceil(wall[axis] + MARGIN)
        if direction < 0:
            edge += CELL * math.floor((wall[axis+2] - MARGIN - edge) / CELL)
        knots.extend(((deck_start, height), (travel + abs(end - edge), height)))
    else:
        knots.extend(((deck_start, deck), (travel + 180 - run / 2, deck), (travel + 360, deck)))
        knots.extend((length - i * run, i * rise) for i in reversed(range(4, n, 4)))
        knots.extend(((length, 0), (length + after, 0)))
    areas = []
    for (a, za), (b, zb) in zip(knots, knots[1:]):
        lo, hi = sorted((start + a * direction, start + b * direction))
        first, last = (za, zb) if direction > 0 else (zb, za)
        if dx:
            rect = (lo, cross - side, hi, cross + side)
            z = (first, last, last, first)
        else:
            rect = (cross - side, lo, cross + side, hi)
            z = (first, last, first, last)
        areas.append((rect, z))
    return block, areas


def _edges(rects, elevations):
    """Join T-junctions on walkable edges, never the sloping sides of stairs."""
    links = [[[], [], [], []] for _ in rects]
    starts = defaultdict(list)
    for i, (x, y, xx, yy) in enumerate(rects):
        nw, se, ne, sw = elevations[i]
        if nw == ne:
            starts[0, y].append((x, xx, i, nw))
        if nw == sw:
            starts[3, x].append((y, yy, i, nw))
    for i, (x, y, xx, yy) in enumerate(rects):
        # In Source's NAV convention north means decreasing world Y.
        nw, se, ne, sw = elevations[i]
        for direction, edge, lo, hi, far in ((0, yy, x, xx, sw), (3, xx, y, yy, ne)):
            if se != far:
                continue
            for a, b, j, z in starts[direction, edge]:
                if a < hi and b > lo and abs(z - se) <= 18:
                    links[i][direction ^ 2].append(j)
                    links[j][direction].append(i)
    return links


def _center(r):
    x, y, xx, yy = r
    return (x + xx) * 0.5, (y + yy) * 0.5


def _offset(r, point, elevations=None):
    x, y, xx, yy = r
    u, v = point[:2]
    a, b = min(max(u, x), xx), min(max(v, y), yy)
    dz = 0
    if len(point) == 3:
        nw, se, ne, sw = elevations
        height = nw + (ne - nw) * (a - x) / (xx - x) + (sw - nw) * (b - y) / (yy - y)
        dz = point[2] - height
    return math.hypot(a - u, b - v, dz)


def _nearest(rects, elevations, point, ground_count):
    limit = len(rects) if len(point) == 3 else ground_count
    return min(range(limit), key=lambda i: _offset(rects[i], point, elevations[i]))


def _distances(rects, links, root, elevations):
    centers = [(*_center(r), (z[0]+z[1])/2) for r, z in zip(rects, elevations)]
    distances = {root: 0.0}
    queue = [(0.0, root)]
    while queue:
        cost, i = heapq.heappop(queue)
        if cost > distances[i]:
            continue
        for neighbors in links[i]:
            for j in neighbors:
                total = cost + math.dist(centers[i], centers[j])
                if total < distances.get(j, math.inf):
                    distances[j] = total
                    heapq.heappush(queue, (total, j))
    return distances


def _screened(left, right, near, far, low, high):
    """Does a slice of one obstacle intercept all rays between two areas?"""
    # Intersect it with the gap, then project both facing intervals to its
    # midpoint. Include extrema for near and far corners on both sides.
    p = max(near, left[2])
    q = min(far, right[0])
    if p >= q:
        return False
    mid = (p + q) * 0.5
    f0 = (mid - left[2]) / (right[2] - left[2])
    f1 = (mid - left[0]) / (right[0] - left[0])
    d0 = right[1] - left[1]
    d1 = right[3] - left[3]
    return (low <= left[1] + d0 * (f0 if d0 >= 0 else f1)
            and high >= left[3] + d1 * (f1 if d1 >= 0 else f0))


def _slabs(upper):
    """Rectangular parts of each slab that do not span an interior stairwell."""
    for floor in upper:
        pieces = [floor['bounds']]
        if 'from_z' in floor:
            for x, y, dx, dy, w, n, run, _ in floor['stairs']:
                x2, y2 = x+dx*n*run, y+dy*n*run
                a, c = sorted((x, x2)) if dx else (x-w/2, x+w/2)
                b, d = sorted((y, y2)) if dy else (y-w/2, y+w/2)
                keep = []
                for u, v, uu, vv in pieces:
                    if a >= uu or c <= u or b >= vv or d <= v:
                        keep.append((u, v, uu, vv))
                        continue
                    # Allow overlap so two rectangles on the same side of a
                    # well still have a single solid slab between them.
                    if u < a: keep.append((u, v, a, vv))
                    if c < uu: keep.append((c, v, uu, vv))
                    if v < b: keep.append((u, v, uu, b))
                    if d < vv: keep.append((u, d, uu, vv))
                pieces = keep
        for piece in pieces:
            yield floor['z'], piece


def _visibility(rects, boxes, elevations, upper):
    """Conservative, symmetric eye-level visibility within Source's local radius.

    A box must screen the full pair to remove it. Ambiguous cases count as
    potentially visible so that enemies are less likely to spawn in plain view.
    """
    centers = list(map(_center, rects))
    swapped = [(y, x, yy, xx) for x, y, xx, yy in rects]
    eyes = [EYE + max(z) for z in elevations]
    # A floor slab fully covering both rectangles blocks inter-storey sight.
    # Partial overlaps and stair openings stay conservatively visible.
    above, below = [0] * len(rects), [0] * len(rects)
    for k, (height, (u, v, uu, vv)) in enumerate(_slabs(upper)):
        for i, (x, y, xx, yy) in enumerate(rects):
            if u <= x and xx <= uu and v <= y and yy <= vv:
                if eyes[i] < height:
                    below[i] |= 1 << k
                elif min(elevations[i]) >= height:
                    above[i] |= 1 << k
    walls = sorted({(x, y, xx, yy, z, zz) for x, y, z, xx, yy, zz in boxes
                    if zz >= EYE and (z <= EYE or any(z <= f['z']+EYE <= zz for f in upper))})
    bins = defaultdict(list)
    for i, (cx, cy) in enumerate(centers):
        bins[int(cx // VIEW), int(cy // VIEW)].append(i)
    # L4D2 16.14 stores explicit visibility by zero-based file order. Ordinary
    # connections and the optional visibility parent still use area IDs.
    visible = [bytearray(struct.pack('<IB', i, 2)) for i in range(len(rects))]
    pack = struct.Struct('<IB').pack
    for (bx, by), indices in bins.items():
        ids = [i for u in range(bx - 1, bx + 2)
               for v in range(by - 1, by + 2) for i in bins.get((u, v), ())]
        local = [(x, y, xx, yy, z, zz) for x, y, xx, yy, z, zz in walls
                 if x < (bx + 2) * VIEW + MAX_SIDE and xx > (bx - 1) * VIEW - MAX_SIDE
                 and y < (by + 2) * VIEW + MAX_SIDE and yy > (by - 1) * VIEW - MAX_SIDE]
        low = [wall for wall in local if wall[4] <= EYE]
        for i in indices:
            a = rects[i]
            x, y = centers[i]
            for j in ids:
                if j <= i:
                    continue
                u, v = centers[j]
                dx, dy = u - x, v - y
                if dx * dx + dy * dy > VIEW * VIEW:
                    continue
                if (above[i] & below[j]) or (below[i] & above[j]):
                    continue
                b = rects[j]
                left, right = (a, b) if dx >= 0 else (b, a)
                top, bottom = (swapped[i], swapped[j]) if dy >= 0 else (swapped[j], swapped[i])
                lo_x, lo_y = min(a[0], b[0]), min(a[1], b[1])
                hi_x, hi_y = max(a[2], b[2]), max(a[3], b[3])
                flag = 2  # Completely visible.
                for x1, y1, x2, y2, base, height in (local if above[i] or above[j] else low):
                    if x1 >= hi_x or x2 <= lo_x or y1 >= hi_y or y2 <= lo_y:
                        continue
                    if base > eyes[i] or base > eyes[j]:
                        continue
                    if height < eyes[i] or height < eyes[j]:
                        flag = 1
                        continue
                    if (_screened(left, right, x1, x2, y1, y2)
                            or _screened(top, bottom, y1, y2, x1, x2)):
                        break
                    flag = 1  # Potentially visible.
                else:
                    visible[i] += pack(j, flag)
                    visible[j] += pack(i, flag)
    return visible


def _stair_clear(stair, boxes, base=0):
    """Sample a standing survivor at each tread centre, allowing a step up."""
    x, y, dx, dy, _, n, run, rise = stair
    for i in range(n):
        u = x + dx * (i + .5) * run
        v = y + dy * (i + .5) * run
        h = base + rise * (i+1)
        for a, b, z, aa, bb, zz in boxes:
            if aa > u-16 and a < u+16 and bb > v-16 and b < v+16 and z < h+72 and zz > h+18:
                return False
    return True


def _encode(bsp_size, rects, links, flags, vis, elevations):
    pack = struct.pack
    # Analyzed mesh, empty places, unnamed areas, default population, no fog places.
    data = bytearray(pack('<4IBHB8sHI', MAGIC, 16, 14, bsp_size, 1, 0, 1,
                          b'default\0', 0, len(rects)))
    for i, (x, y, xx, yy) in enumerate(rects):
        nw, se, ne, sw = elevations[i]
        base = FLAT if nw == se else STAIRS
        data += pack('<II8f', i + 1, base, x, y, nw + Z, xx, yy, se + Z, ne + Z, sw + Z)
        for group in links[i]:
            data += pack('<I', len(group))
            for j in group:
                data += pack('<I', j + 1)
        # Hiding spots, encounters, place and ladder refs are all empty.
        data += pack('<BIHII6f', 0, 0, 0, 0, 0, 120, 120, 1, 1, 1, 1)
        # L4D2 places spawn attributes and fog index *before* the visibility list.
        data += pack('<IHI', flags[i], 0, len(vis[i]) // 5)
        data += vis[i]
        data += pack('<I', 0)  # Explicit visibility, no parent area.
    data += pack('<If', 0, 0.0)  # No ladders, default nav_max_view_distance.
    return data


def _check(ok, reason):
    if not ok:
        raise ValueError(reason)


def _cut_zone(rects, bounds, point, window):
    """Separate a safe room or rescue zone from adjoining outdoor areas."""
    x, y = point
    origin = [math.ceil(v + MARGIN) for v in bounds[:2]]
    edge = tuple(o + CELL * rounding((v - o) / CELL)
                 for v, o, rounding in zip(window, origin * 2,
                                           (math.ceil, math.ceil, math.floor, math.floor)))
    u, v, uu, vv = edge
    _check(u < x < uu and v < y < vv, 'Anchor outside navigation zone')
    result = []
    for a, b, c, d in rects:
        if a >= uu or c <= u or b >= vv or d <= v:
            result.append((a, b, c, d))
            continue
        xs = [a] + [t for t in (u, uu) if a < t < c] + [c]
        ys = [b] + [t for t in (v, vv) if b < t < d] + [d]
        result.extend((x1, y1, x2, y2) for x1, x2 in zip(xs, xs[1:])
                      for y1, y2 in zip(ys, ys[1:]))
    return result, edge


def _connected(links, allowed, root):
    """Return the component of root within a subset of the navigation mesh."""
    found = set()
    todo = [root]
    while todo:
        i = todo.pop()
        if i in allowed and i not in found:
            found.add(i)
            todo.extend(j for group in links[i] for j in group)
    return found


def _zone(rects, links, ground_count, window, root):
    u, v, uu, vv = window
    allowed = {i for i, (a, b, c, d) in enumerate(rects)
               if i < ground_count and u <= a < c <= uu and v <= b < d <= vv}
    result = _connected(links, allowed, root)
    _check(root in result, 'Unreachable navigation zone')
    return result


def _campaign_flags(rects, elevations, links, flags, ground_count, campaign, windows, costs):
    """Transition chapters end in a second checkpoint. Only the last has rescue."""
    def anchor(key, limit):
        point = campaign[key]
        i = _nearest(rects, elevations, point, ground_count)
        _check(_offset(rects[i], point, elevations[i]) <= limit, f'{key} is off navigable floor')
        return i

    starts = {i for i, f in enumerate(flags) if f & CHECKPOINT}
    if 'end' in windows:
        end = anchor('end', CELL)
        room = _zone(rects, links, ground_count, windows['end'], end)
        _check(not starts & room, 'Start overlaps end room')
        approach = anchor('approach', CELL)
        clear = _connected(links, set(range(len(rects))) - room, next(iter(starts)))
        _check(approach in clear, 'Entrance inaccessible before opening the checkpoint')
        for i in room:
            flags[i] |= CHECKPOINT | EMPTY | NO_MOBS
        return dict(checkpoint_area=end+1, checkpoint_path_hu=round(costs[end]),
                    end_room_areas=len(room), approach_area=approach+1,
                    approach_path_hu=round(costs[approach]))

    finale = anchor('finale', 128)
    escape = anchor('escape', CELL)
    window = windows['escape']
    rescue = _zone(rects, links, ground_count, window, escape)
    if 'escape_entry' in windows:
        # Both zones share the same anchor. A bounding rectangle would
        # mark the far side of the track fence as part of the vehicle.
        rescue |= _zone(rects, links, ground_count, windows['escape_entry'], escape)
    _check(finale not in rescue, 'Keep the finale control outside the rescue zone')
    # The vehicle is initially locked. Check the radio can already be reached.
    clear = _connected(links, set(range(len(rects))) - rescue, next(iter(starts)))
    _check(finale in clear, 'Cannot reach the finale before rescue arrives')
    dist = _distances(rects, links, finale, elevations)
    radius = max(min(2304, costs[finale] * .45), dist[escape] + 320, campaign.get('finale_radius',0))
    for i, distance in dist.items():
        if distance > radius or flags[i] & CHECKPOINT:
            continue
        flags[i] |= FINALE
        if i in rescue:
            flags[i] |= RESCUE_VEHICLE | EMPTY | NO_MOBS
        elif 1100 <= distance <= 2100:
            flags[i] |= NOT_CLEARABLE
        elif 240 <= distance <= 720 and i < ground_count:
            a, b, c, d = rects[i]
            if min(c - a, d - b) >= 108:
                flags[i] |= BATTLESTATION
    return dict(finale_area=finale + 1, escape_area=escape + 1, escape_bounds=window,
                finale_path_hu=round(costs[finale]), escape_path_hu=round(costs[escape]),
                finale_to_escape_hu=round(dist[escape]), finale_radius_hu=round(radius))


def _sanctuaries(scene, rects, elevations, flags, costs, root):
    """Protect actual thresholds without moving or enlarging CHECKPOINT.

    Use the near edge of each NAV area: an area can be up to 320 HU across,
    and a spawn need not be at its centre. Ordinary spawns stay enabled on
    the rest of the approach. The larger buffer only affects natural boss
    selection. No barriers, kill volumes, timers or changes to live infected.
    """
    start = (*scene.start[:2], min(elevations[root]))
    # (position, NO_THREAT radius, EMPTY | NO_MOBS radius). Include both
    # the start itself and the actual exit, which may face a different way
    # from the previous chapter's door. The open first chapter has no exit.
    zones = [(start, 1100, 0 if scene.incoming else 160)]
    for room, port, radius in ((scene.incoming, 1, 1100), (scene.outgoing, 0, 832)):
        if room:
            x, y, _ = room['ports'][port]
            zones.append(((x, y, room['z']), radius, 104))
    for room in getattr(scene, 'rescues', ()):
        zones.append((room['entry'], 224, 64))

    for i, (rect, levels) in enumerate(zip(rects, elevations)):
        if flags[i] & (CHECKPOINT | RESCUE_CLOSET):
            flags[i] |= NO_THREAT | EMPTY | NO_MOBS
            continue
        # Follow a short initial path through bends as well as protecting
        # the side rooms and open ground in earshot of the door.
        if costs[i] <= 1728:
            flags[i] |= NO_THREAT
        l, b, r, t = rect
        for p, outer, inner in zones:
            x, y, z = p
            if x < l-outer or x > r+outer or y < b-outer or y > t+outer:
                continue
            distance = _offset(rect, p, levels)
            if distance <= outer:
                flags[i] |= NO_THREAT
                if inner and distance <= inner and min(levels)-20 <= z <= max(levels)+20:
                    flags[i] |= EMPTY | NO_MOBS
                    break


def verify(path, bsp_size=None):
    """Reparse a NAV path or in-memory VPK entry, including every edge and visibility ID."""
    data = path if isinstance(path, bytes) else Path(path).read_bytes()
    magic, version, sub, size, analyzed, places, unnamed = struct.unpack_from('<4IBHB', data)
    _check((magic, version, sub) == (MAGIC, 16, 14), 'Wrong NAV version')
    _check(bsp_size is None or bsp_size == size, 'BSP size mismatch')
    _check((analyzed, places, unnamed) == (1, 0, 1), 'Unexpected NAV header')
    _check(data[20:30] == b'default\x00\x00\x00', 'Population or fog directory')
    count, = struct.unpack_from('<I', data, 30)
    _check(1 < count <= len(data) // 109, 'Bad area count')
    pos = 34
    rects, links, spawns, ends, flags = [], [], [], [], []
    refs = stairs = 0
    elevations = []
    for i in range(count):
        index, base, x, y, z, xx, yy, zz, ne, sw = struct.unpack_from('<II8f', data, pos)
        pos += 40
        _check(index == i + 1 and base == (FLAT if z == zz else STAIRS), 'Area ID or flags')
        _check(x < xx and y < yy and min(z, zz, ne, sw) >= -192 + Z, 'Area extent')
        _check((z, zz) in ((ne, sw), (sw, ne)), 'Nonplanar stair')
        elevations.append((z, zz, ne, sw))
        stairs += int(base == STAIRS)
        rects.append((x, y, xx, yy))
        groups = []
        for _ in range(4):
            n, = struct.unpack_from('<I', data, pos)
            pos += 4
            _check(n < count, 'Connection count')
            groups.append([j - 1 for j in struct.unpack_from(f'<{n}I', data, pos)])
            pos += 4 * n
        links.append(groups)
        _check(data[pos:pos + 15] == bytes(15), 'Unexpected profile fields')
        pos += 39
        spawn, fog, n = struct.unpack_from('<IHI', data, pos)
        pos += 10
        _check(not fog, 'Unexpected fog place')
        flags.append(spawn)
        if spawn & PLAYER_START:
            spawns.append(i)
        elif spawn & CHECKPOINT:
            ends.append(i)
        _check(0 < n <= count, 'Visibility count')
        stop = pos + 5 * n
        seen = set()
        for j, attr in struct.iter_unpack('<IB', data[pos:stop]):
            _check(0 <= j < count and attr in (1, 2), 'Bad visibility reference')
            seen.add(j)
        _check(len(seen) == n and i in seen, 'Duplicate or missing self visibility')
        refs += n
        _check(data[stop:stop + 4] == bytes(4), 'Unexpected visibility parent')
        pos = stop + 4
    _check(data[pos:] == bytes(8), 'Missing trailer or extra bytes')
    _check(_edges(rects, elevations) == links, 'Connection, height or shared edge mismatch')
    checkpoints = set(spawns + ends)
    _check(checkpoints and all(flags[i] & CHECKPOINT for i in spawns), 'Missing start checkpoint')
    rescue = {i for i, f in enumerate(flags) if f & RESCUE_VEHICLE}
    survival = all(f & BATTLEFIELD and f & NOT_CLEARABLE for f in flags)
    seed = spawns[0] if spawns else ends[0]
    first = _connected(links, checkpoints, seed)
    other = checkpoints - first
    if survival:
        _check(spawns and len(ends) == 1 and not rescue, 'Invalid survival checkpoints')
    else:
        _check(set(spawns) <= first, 'Player starts in separate checkpoints')
        _check(not any(flags[i] & FINALE for i in checkpoints), 'Checkpoint inside finale')
        _check(any(not f & (BATTLEFIELD | NOT_CLEARABLE | FINALE | CHECKPOINT) for f in flags),
               'Missing campaign approach areas')
        if rescue:
            _check(not other and all(flags[i] & FINALE for i in rescue), 'Invalid campaign finale')
            _check(_connected(links, rescue, next(iter(rescue))) == rescue, 'Split rescue area')
        else:
            _check(other and _connected(links, other, next(iter(other))) == other,
                   'Expected two distinct checkpoint rooms')
            _check(not any(f & FINALE for f in flags), 'Finale without rescue vehicle')
    for i, groups in enumerate(links):
        nw, se, ne, sw = elevations[i]
        for direction, edge in enumerate(((nw, ne), (ne, se), (sw, se), (nw, sw))):
            for j in groups[direction]:
                a, b, c, d = elevations[j]
                opposite = ((d, b), (a, d), (a, c), (c, b))
                _check(all(abs(p-q) <= 18 for p, q in zip(edge, opposite[direction])),
                       'Unwalkable height difference at portal')
    costs = _distances(rects, links, seed, elevations)
    _check(len(costs) == count, 'Disconnected area')
    return dict(areas=count, connected=len(costs),
                links=sum(len(g) for groups in links for g in groups) // 2,
                visibility_entries=refs, player_start_areas=len(spawns), stair_areas=stairs,
                raised_floor_areas=sum(Z < min(z) < 18 + Z for z in elevations),
                mode='survival' if survival else 'coop', rescue_vehicle_areas=len(rescue),
                checkpoint_groups=1+int(bool(other)), checkpoint_areas=len(checkpoints),
                no_threat_areas=sum(bool(f & NO_THREAT) for f in flags),
                finale_areas=sum(bool(f & FINALE) for f in flags),
                battlestation_areas=sum(bool(f & BATTLESTATION) for f in flags),
                checkpoint_area=ends[0] + 1 if survival else None, nav_bytes=len(data), bsp_bytes=size)


def generate(path, bsp_size, bounds, boxes, start, goals, ramps=(), upper=(), campaign=None, *, terrain=None, inspect=None):
    """Generate a survival or cooperative chapter mesh and return a JSON report.

    bounds: xmin, ymin, xmax, ymax. boxes: six-tuples of minimum and maximum XYZ.
    XY positions target the ground or bridge decks. XYZ positions can also
    target upstairs rooms. Give standing positions for interaction goals.
    """
    boxes = [tuple(b) for b in boxes]
    upper = list(upper)
    profiles = [_ramp(bounds, ramp) for ramp in ramps]
    flights = [(_ramp(floor['bounds'] if 'from_z' in floor else bounds, stair, floor,bounds), i) for i, floor in enumerate(upper)
               for stair in floor['stairs']]
    blocked = [block for block, _ in profiles] + [shape[0] for shape, i in flights if not upper[i].get('from_z')]
    wells = defaultdict(list)
    for shape,i in flights:
        f = upper[i]
        if 'from_z' in f:
            for h in (f['from_z'],f['z']):wells[(tuple(f['bounds']),h)].append(shape[0])
    grade = None
    if terrain is not None:
        from xdu.grade import Ground,abutments,basements
        grade=Ground(terrain,bounds,blocked)
    if (grade and campaign and getattr(terrain,'chapter',None)==4 and 'end' in campaign
            and grade.ht.min()>=0 and grade.ht.max()<=7):
        from xdu.diagonal import rectangles
        all_rects = list(rectangles(grade,start,campaign['end']))
    else:
        all_rects = list(grade.rects() if grade else _tile(bounds, boxes + blocked))
    windows = {}
    if campaign is not None:
        _check(('end' in campaign) != ('escape' in campaign), 'Expected a transition or a rescue')
        if 'start_bounds' in campaign:
            all_rects, windows['start'] = _cut_zone(all_rects, bounds, start, campaign['start_bounds'])
        if 'end' in campaign:
            all_rects, windows['end'] = _cut_zone(all_rects, bounds, campaign['end'], campaign['end_bounds'])
        else:
            x, y = campaign['escape']
            window = campaign.get('escape_bounds', (x - 112, y - 96, x + 112, y + 96))
            all_rects, windows['escape'] = _cut_zone(all_rects, bounds, (x, y), window)
            if 'escape_entry' in campaign:
                all_rects, windows['escape_entry'] = _cut_zone(
                    all_rects, bounds, (x, y), campaign['escape_entry'])
    if grade and getattr(terrain,'chapter',0)==5 and hasattr(terrain,'access'):
        # Align an area boundary on either side of the Dingxiang shutter.
        # Otherwise blocking a single 304-unit area across its sill also
        # isolates the manual release from the incoming dorm corridor.
        a=terrain.access
        x,y,_=a['lane']
        l,b,z,r,t,h=a['leaf']
        all_rects,_=_cut_zone(all_rects,bounds,(x,y),(l-96,b-34,r+96,t+34))
    all_z = grade.elevations(all_rects) if grade else [(0, 0, 0, 0)] * len(all_rects)
    ground = range(len(all_rects))
    entrances = []
    for _, areas in profiles:
        entrances.extend((len(all_rects), len(all_rects) + len(areas) - 1))
        for rect, z in areas:
            all_rects.append(rect)
            all_z.append(z)
    ground_count = len(all_rects)
    ends = []
    for (_, areas), floor_id in flights:
        first = len(all_rects)
        all_rects.extend(rect for rect, _ in areas)
        all_z.extend(z for _, z in areas)
        ends.append((first, len(all_rects)-1, floor_id))
    if grade is None:_floor_elevations(all_rects, all_z, boxes)
    floors = []
    for floor in upper:
        height = floor['z']
        local = [(x, y, z-height, xx, yy, zz-height) for x,y,z,xx,yy,zz in boxes
                 if zz > height and z < height + 90]
        local += wells[tuple(floor['bounds']),height]
        local += [(a,b,0,c,d,120) for a,b,c,d in floor.get('voids',())]
        rooms = list(_tile(floor['bounds'], local))
        surface = [(0, 0, 0, 0)] * len(rooms)
        _floor_elevations(rooms, surface, local)
        floors.append(range(len(all_rects), len(all_rects) + len(rooms)))
        all_rects.extend(rooms)
        all_z.extend(tuple(v + height for v in z) for z in surface)
    for floor in upper:
        for rectangle, heights in floor.get('gallery', ()):
            all_rects.append(rectangle)
            all_z.append(heights)
    joints=abutments(all_rects,all_z,upper,floors,ground_count) if grade else []
    if grade:joints.extend(basements(terrain,all_rects,all_z,ground_count))
    _check(ground_count, 'No walkable floor')
    root = _nearest(all_rects, all_z, start, ground_count)
    _check(_offset(all_rects[root], start, all_z[root]) <= CELL, 'Start is off walkable floor')
    all_links = _edges(all_rects, all_z)
    reachable = _distances(all_rects, all_links, root, all_z)
    ids = {old: new for new, old in enumerate(sorted(reachable))}
    rects = [all_rects[old] for old in ids]
    elevations = [all_z[old] for old in ids]
    root = ids[root]
    links = _edges(rects, elevations)
    costs = _distances(rects, links, root, elevations)
    flags = [0 if campaign is not None else BATTLEFIELD | FINALE | NOT_CLEARABLE] * len(rects)
    retained_ground = sum(i in ids for i in ground)
    if 'start' in windows:
        # In stock campaigns PLAYER_START belongs to the initial map. On
        # later maps the incoming room is selected by its info_changelevel.
        starts = _zone(rects, links, retained_ground, windows['start'], root)
        for i in starts:
            flags[i] |= CHECKPOINT | EMPTY | NO_MOBS
    else:
        starts = set()
        for old, i in ids.items():
            if len(start) == 2 and old >= ground_count:
                continue
            if _offset(rects[i], start, elevations[i]) <= 72 and costs[i] <= 640:
                flags[i] |= PLAYER_START | CHECKPOINT
                starts.add(i)
            elif campaign is None and 280 < costs[i] < 600 and min(rects[i][2]-rects[i][0], rects[i][3]-rects[i][1]) >= 108:
                flags[i] |= BATTLESTATION
    if campaign is None:
        candidates = [i for i, f in enumerate(flags) if not f & PLAYER_START]
        _check(candidates, 'Provide more room beyond player start')
        roomy = [i for i in candidates if min(rects[i][2] - rects[i][0],
                                             rects[i][3] - rects[i][1]) >= 96]
        end = max(roomy or candidates, key=costs.get)
        flags[end] |= CHECKPOINT
        flow = dict(checkpoint_path_hu=round(costs[end]))
    else:
        flow = _campaign_flags(rects, elevations, links, flags, retained_ground,
                               campaign, windows, costs)
    if getattr(terrain, "rescues", None):
        from xdu import resupply
        resupply.mark(terrain, rects, elevations, flags)
    if campaign is not None and terrain is not None and hasattr(terrain, 'incoming'):
        _sanctuaries(terrain, rects, elevations, flags, costs, root)
    targets = []
    for point in goals:
        old = _nearest(all_rects, all_z, point, ground_count)
        area = ids.get(old)
        offset = _offset(all_rects[old], point, all_z[old])
        targets.append(dict(xy=list(point[:2]), area=area + 1 if area is not None else None,
                            offset=round(offset, 1), reachable=area is not None and offset <= CELL,
                            in_start=area in starts,
                            path_hu=round(costs[area]) if area is not None else None))
        if len(point) == 3:
            targets[-1]['z'] = point[2]
    if inspect is not None:
        state=inspect(locals())
        if path is None:return state
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if terrain is None:vis = _visibility(rects, boxes, elevations, upper)
    else:
        from xdu.sight import visibility
        vis=visibility(terrain,rects,elevations,upper)
    path.write_bytes(_encode(bsp_size, rects, links, flags, vis, elevations))
    report = verify(path, bsp_size)
    joined = [old in ids and sum(map(len, links[ids[old]])) > 1 for old in entrances]
    def lower_floor(f):
        obj=upper[f]
        if not obj.get('from_z'):return ground
        return next(floors[k] for k,v in enumerate(upper) if v['z']==obj['from_z'] and v['bounds']==obj['bounds'])
    flights_joined = [i in ids and any(j in expected for group in all_links[i] for j in group)
                      for low, high, f in ends for i, expected in ((low, lower_floor(f)), (high, floors[f]))]
    report.update(deck_joints=joints, start_area=root + 1, start_room_areas=len(starts),
                  dropped_areas=len(all_rects) - len(rects),
                  **flow, goals=targets,
                  ramps=len(profiles), ramp_ends_connected=joined,
                  upper_floors=len(floors), upper_areas=[sum(i in ids for i in f) for f in floors],
                  upper_stair_ends_connected=flights_joined,
                  upper_stair_clearance=[_stair_clear(stair, boxes, f.get('from_z',0)) for f in upper for stair in f['stairs']],
                  all_goals_reachable=all(t['reachable'] for t in targets))
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Check a NAV written by this generator')
    parser.add_argument('nav', type=Path)
    parser.add_argument('--bsp', type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.nav, args.bsp.stat().st_size if args.bsp else None), indent=2))
