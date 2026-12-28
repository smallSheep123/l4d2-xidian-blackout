"""Seat individual spills next to the chapter boundaries.

Coordinates here are in the local sector, after model_seams and before
navigation and resupply. No installed game files are needed at build time.
The small corrections are to placements, not to the stock model geometry.
"""
from collections import Counter

from .model_seams import _move, _shift


# Local sidewalk adjustments (x, y) -> (dx, dy, yaw delta). Offsets follow
# the actual post feet and curb, not an axis-aligned box around each fence.
# Debris is intentionally partly embedded in the street as in micro.py.
_PAPER = {
    4: {(-361, 5780): (10, -22, 0), (5413, -4302): (-6, 32, 0), (-2779, -531): (6, 2, 0)},
    5: {(6945, 1705): (11, -8, 12), (-3327, -1212): (-36, 12, 0),
        (-3362, -1615): (-14, 0, 0)},
    6: {(-3529, 2478): (8, 14, 0), (-6631, 1395): (18, 34, 0), (-481, 7296): (-6, 2, 0),
        (-1265, -2083): (-6, 16, 0)},
    7: {(1634, -3160): (8, 0, 0), (-1366, 179): (0, -26, 0),
        (-1369, 234): (5, 11, 48), (-8061, 1880): (-10, -24, 0), (1591, 736): (14, -34, 0)},
    # At the north edge of the joined teaching sector, keep the two
    # newspapers on the visible pavement south of the fence feet.
    8: {(-4323, -2213): (0, -28, 0), (1339, -2640): (10, 8, 0),
        (-4185, 7561): (-38, -36, 0), (-3373, 7712): (0, -24, 0)},
    9: {(8069, 1926): (36, 0, 0), (1342, -897): (0, -28, 0),
        (1306, -899): (-6, -10, 0)},
    10: {(-2706, -4431): (24, 2, 0)},
    11: {(-3256, 2614): (16, 0, 0)},
    13: {(4083, 5447): (10, 10, 0), (-422, 5405): (-16, 28, 0), (-2806, -7150): (6, 2, 0)},
    15: {(1090, -7465): (-4, 12, 0),
         (-3443, 5763): (8, 0, 32), (-3443, 5799): (4, 0, 0),
         (-18, 6763): (0, 12, 30)},
}

_STONE = {
    4: {(-2201, 3354): (0, 14, 0)},
    3: {(-8348, 3066): (-6, 8, 0), (-9356, -8029): (-30, -22, 0)},
    7: {(-7891, 2371): (-6, 0, 0)},
    8: {(3885, -2116): (0, -6, 0), (3909, -2106): (0, 20, 0)},
    # These four fragments originally shared a 9 x 7 HU pocket in the mesh.
    9: {(1472, -467): (38, -2, 0), (1466, -463): (-44, -16, 0),
        (1463, -470): (44, -26, 0), (1465, -465): (-6, 16, 0)},
    11: {(-1383, 4774): (12, 10, 0), (-1407, 4778): (-12, -2, 0)},
    14: {(-1520, -4751): (16, 0, 0), (-1520, -4786): (-8, -12, 0)},
}

# An intact assembly contains a bag cluster, its loose paper, an angled
# collision hull and the stain below the bags. Move all four by one delta.
# chapter -> (bag centre, companion centre, delta)
_BAGS = {
    4: ((11845, -6457), (11825, -6427), (4, -4)),
    5: ((-377, 4385), (-378, 4421), (-6, -6)),
    11: ((-2497, 675), (-2496, 639), (10, 6)),
    15: ((-3742, 2568), (-3742, 2604), (-2, 8)),
}


def assemblies(chapter):
    # Resurveyed verge feet. Move the stain and both props together even
    # where the shoulder was widened by only a couple of paving stones.
    if chapter == 1:
        yield (2801, -3192), (2816, -3159), (-10, -2), (0, 0), 6
        yield (-5876, -2447), (-5875, -2483), (0, -8), (0, 0), 6
        yield (2525, -4265), (2496, -4287), (38, 18), (0, 0), 0
    if chapter == 5:
        # Stay on the same concrete strip and clear the new planted corner.
        yield (69, -3187), (33, -3188), (-96, -1), (0, 0), 7
    if chapter == 6:
        yield (-1485, 992), (-1485, 956), (8, -8), (0, 0), 6
    if chapter == 8:
        yield (1340, -2612), (1340, -2648), (7, 10), (0, 0), 7
    if chapter in _BAGS:
        yield (*_BAGS[chapter], (0, 0), {5: 2, 11: 11}.get(chapter, 0))
    if chapter == 4:
        # Keep the straight strip between the delivery truck and the alarm car.
        # Move the stack up the slab. Tuck the loose paper under it and
        # narrow the tar spot so neither extends beyond the visible kerb.
        yield (4901, -970), (4894, -1005), (72, 163), (-6, 0), 11


def _bags(s, street, report, assembly):
    (x, y), other, (dx, dy), (px, py), margin = assembly
    bag = next((p for p in street if p['kind'] == 'trash'
                and tuple(p['origin']) == (x, y, 9)), None)
    if bag is None:
        return
    paper = next((p for p in street if p['kind'] == 'papers'
                  and tuple(p['origin']) == (*other, 5.28)), None)
    hulls = [o for o in s.boxes if not o.owner and o.group == 'public_furniture'
             and o.b[2] == 3 and o.b[5] == 36
             and o.b[0]+o.b[3] == 2*x and o.b[1]+o.b[4] == 2*y]
    stains = [(i, row) for i, row in enumerate(s.surfaces)
              if row[0] == 'public_furniture' and row[3] == 'scare_rd_tar'
              and len(row[2]) == 4
              and abs(sum(a[0] for a in row[2])-4*x) < .1
              and abs(sum(a[1] for a in row[2])-4*y) < .1]
    if len(hulls) != 1 or len(stains) != 1 or paper is None:
        # A future sector trim may discard the whole edge or its overhang.
        # Never pull the prop out from under a retained collision brush.
        report['incomplete'] += 1
        return
    _move(hulls[0], dx, dy)
    _shift(bag, dx, dy)
    _shift(paper, dx + px, dy + py)
    i, (group, tier, old, key) = stains[0]
    # The 54-HU stain is wider than the bag base. Tuck two exposed edges
    # back from a curb (5) and the corner post of a diagonal screen (11).
    # Preserve its long axis and centre. Points 0/3 and 1/2 form pairs.
    inset = margin / 54
    patch = tuple((a+dx+inset*(old[3-i][0]-a),
                   b+dy+inset*(old[3-i][1]-b), z)
                  for i, (a, b, z) in enumerate(old))
    s.surfaces[i] = (group, tier, patch, key)
    if i < len(getattr(s, 'geometry', ())) and s.geometry[i] == (old, key):
        s.geometry[i] = (patch, key)
    report.update(bags=1, companion=1, hulls=1, stains=1)


def install(s):
    """Fit the stock road clutter without touching interiors or walk height."""
    # Each rule is keyed to its original, unshifted pivot. Rechecking a
    # fitted sector can pick up a new spill without shifting old ones twice.
    report = Counter(getattr(s, 'litter_report', {}))
    street = [p for p in s.props if p['_group'] == 'public_furniture']
    places = {'papers': _PAPER.get(s.chapter, {}), 'rubble': _STONE.get(s.chapter, {})}
    for p in street:
        point = tuple(p['origin'][:2])
        change = places.get(p['kind'], {}).get(point)
        if change is None:
            continue
        dx, dy, turn = change
        if s.chapter == 15 and point == (-18, 6763):
            # Narrow shoulder caught between a concrete foot and a curb.
            # The smaller spread still fits on this side of the barrier.
            p['model'] = 'models/props_fairgrounds/garbage_pile01.mdl'
            report['narrower'] += 1
        _shift(p, dx, dy)
        p['yaw'] += turn
        report[p['kind']] += 1
    for assembly in assemblies(s.chapter):
        _bags(s, street, report, assembly)
    if s.chapter == 4:
        # The post sat on the narrow concrete lip. Its original oil stain
        # stays on the lip. Move the light together with its mounting pad.
        lamp = next((p for p in street if p['kind'] == 'lamp'
                     and tuple(p['origin']) == (5039, -190, 5)), None)
        shaft = next((o for o in s.boxes if o.group == 'public_furniture'
                      and o.b == (5030, -199, 3, 5048, -181, 406)), None)
        if lamp and shaft:
            from math import cos, sin, radians, hypot
            a=radians(lamp['yaw'])
            u,v=5039-99*sin(a),-190+99*cos(a)
            for rows in (s.pools,s.high_lamps):
                for i,row in enumerate(rows):
                    x,y,z=row[:3]
                    if z in (126,131,436) and hypot(x-u,y-v)<2:
                        rows[i]=(x+50,y-9,*row[2:])
            _shift(lamp, 50, -9)
            _move(shaft, 50, -9)
            old = s.group, s.tier
            s.group, s.tier = 'public_furniture', 0
            s.pave(5074, -214, 0, 5104, -184, 5, 'rd_curb')
            s.group, s.tier = old
            report['verge_post'] += 1
    s.litter_report = dict(report)
    return s.litter_report
