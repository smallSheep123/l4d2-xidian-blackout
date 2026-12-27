"""Late, local alterations to the two dining halls and the shopping arcades.

These cross-aisles are a playable interpretation of the existing shell and
stairs, not claims about individual tenants or the university's floor plans.
"""
from copy import copy

from source import mat


def _split(s, group, bounds, axis, low, high, sill, head, reveal='wc_flat'):
    """Cut just the donor wall. Preserve its original painted faces and UVs."""
    donor = next(o for o in s.boxes if o.group == group and o.b == bounds)
    s.boxes[:] = [o for o in s.boxes if o is not donor]

    def part(a, b, z, h):
        if a >= b or z >= h:
            return
        obj = copy(donor)
        v = list(bounds)
        v[axis], v[axis+3], v[2], v[5] = a, b, z, h
        obj.b = tuple(v)
        if obj.mode == 'fit':
            obj.fitted_bounds = getattr(donor, 'fitted_bounds', bounds)
        obj.mats = list(donor.mats)
        if a == high:
            obj.mats[axis * 2] = mat(reveal)
        if b == low:
            obj.mats[axis * 2 + 1] = mat(reveal)
        if z == head:
            obj.mats[4] = mat('ceiling')
        if h == sill:
            obj.mats[5] = mat('tile')
        s.boxes.append(obj)
    part(bounds[axis], low, bounds[2], bounds[5])
    part(high, bounds[axis+3], bounds[2], bounds[5])
    part(low, high, bounds[2], sill)
    part(low, high, head, bounds[5])


def _solid(s, bounds, paint, **kw):
    obj = s.box(*bounds, paint, structural=True, **kw)
    obj.full = True
    return obj


def _finish(s, bounds, paint):
    obj = s.box(*bounds, paint)
    obj.visual_only = obj.full = True


def _gallery(s, floor, *rects):
    # Explicitly link both tiled upper floors across their inset margins.
    room = next(f for f in s.upper if f['z'] == 206 and f['bounds'] == floor)
    room.setdefault('gallery', []).extend((rect, (206,)*4) for rect in rects)


def _guard(s, bamboo):
    # The original rising cheeks stop 78 HU into the top landing. Continue
    # around both sides of the void, leaving the actual stair exit open.
    x, y, paint = (-264, -5596, 'birch') if bamboo else (1304, 5968, 'sage')

    def span(first, left, z, last, right, h):
        a, b, c, d = x+first, y+left, x+last, y+right
        return (b, a, z, d, c, h) if bamboo else (a, b, z, c, d, h)
    for side in (0, 164):
        _solid(s, span(78, side, 414, 312, side+8, 458), paint)
        _finish(s, span(0, side-1, 458, 312, side+9, 462), 'wr_oak')
    _solid(s, span(312, 0, 414, 320, 172, 458), paint)
    _finish(s, span(312, -1, 458, 321, 173, 462), 'wr_oak')


def _dingxiang(s):
    # Through the existing thick back wall, between service and tray return.
    lo, hi = 2092, 2172
    for b in ((778, 5536, 206, 2598, 5556, 394),
              (416, 5573, 184, 2960, 5718, 614),
              (416, 5718, 206, 2462, 5736, 591)):
        _split(s, 'dxc', b, 0, lo, hi, 206, 334)
    _solid(s, (lo, 5571, 184, hi, 5573, 206), 'tile', sides={4: 'ceiling'})
    for x in (lo-16, hi):
        _solid(s, (x, 5556, 206, x+16, 5573, 334), 'wc_flat')
    _solid(s, (lo-16, 5556, 334, hi+16, 5573, 394), 'ceiling')
    for y in (5536, 5731):
        for x in (lo, hi-3):
            _solid(s, (x, y, 206, x+3, y+5, 328), 'wr_zinc')
        _solid(s, (lo, y, 328, hi, y+5, 334), 'wc_metal')
    for x in (lo, hi-2):
        _finish(s, (x, 5541, 206, x+2, 5731, 216), 'wc_plinth')
    _finish(s, (2124, 5605, 331, 2140, 5667, 334), 'tube')
    s.pools.append((2132, 5636, 318, (149, 165, 154), 185))
    _gallery(s, (798, 4982, 2578, 5536), (2112, 5512, 2144, 5754))
    _guard(s, False)


def _zhuyuan(s):
    # A covered cross-aisle parallel to the west stair, above the ground
    # dining room. Low guards and open bays keep both floors in sight.
    for b in ((-5214, -816, 206, -5196, 558, 591),
              (-4726, 428, 206, -4710, 645, 393)):
        _split(s, 'zcant', b, 1, 450, 544, 206, 350)
    _solid(s, (-5196, 442, 184, -4744, 554, 206), 'tile',
           sides={4: 'ceiling', 2: 'wc_sill', 3: 'wc_sill'})
    for y in (442, 544):
        _solid(s, (-5196, y, 206, -4726, y+8, 249), 'birch')
        _finish(s, (-5196, y, 249, -4726, y+9, 253), 'wr_oak')
        _solid(s, (-5196, y, 350, -4726, y+8, 393), 'wc_flat')
        for x in (-5196, -5042, -4888, -4734):
            _solid(s, (x, y, 253, x+8, y+8, 350), 'wc_metal')
            if x < -4734:
                _finish(s, (x+8, y+2, 266, x+154, y+6, 270), 'wr_zinc')
    _solid(s, (-5196, 450, 379, -4726, 544, 393), 'ceiling')
    _solid(s, (-5196, 442, 393, -4738, 552, 395), 'ceiling')
    for x in (-5080, -4844):
        _finish(s, (x-30, 489, 375, x+30, 505, 379), 'tube')
        s.pools.append((x, 497, 355, (168, 164, 145), 205))
    _gallery(s, (-5740, -792, -5214, 558),
             (-5242, 474, -4970, 520), (-4970, 474, -4692, 520))
    _guard(s, True)


def _shop(s, group, wall, y, Y, frame):
    # An open return through the existing shelf gap. Neither of the hinged
    # leaves at the main storefront is removed or given a different swing.
    x, _, _, X, _, _ = wall
    _split(s, group, wall, 1, y, Y, 6, 134, frame)
    for b in (y, Y-4):
        _solid(s, (x, b, 6, X, b+4, 128), frame)
    _solid(s, (x, y, 128, X, Y, 134), frame)
    _finish(s, (x+3, y+10, 126, X-3, Y-10, 128), 'tube')
    s.pools.append(((x+X)//2, (y+Y)//2, 115, (143, 148, 137), 130))


def _stairs(s):
    # Side lights above the stepped stringer, looking across the arcade
    # instead of onto a solid unbroken wall. Nothing inside the stair width.
    for x in (2560, 2712):
        for y, sign in ((2448, 1), (3520, -1)):
            low, high = sorted((y+sign*18, y+sign*160))
            wall = (x, min(y, y+sign*312), 6, x+8, max(y, y+sign*312), 210)
            _split(s, 'dc', wall, 1, low, high, 75, 175, 'wc_metal')
            for a, b, h in ((18, 48, 75), (48, 96, 108), (96, 144, 140), (144, 160, 156)):
                l, r = sorted((y+sign*a, y+sign*b))
                if h > 75:
                    _solid(s, (x, l, 75, x+8, r, h), 'tile')
                _solid(s, (x, l, h, x+8, r, h+4), 'wr_oak')
                if a != 18:
                    edge = y+sign*a
                    _solid(s, (x+2, min(edge, edge+4*sign), h+4, x+6,
                               max(edge, edge+4*sign), 175), 'wc_metal')


def _seating(s):
    from .living_interior import _Room
    # Open the two-sided restaurant divider behind the parcel desk. The
    # uninterrupted strip on the east stays clear for the objective queue.
    old = {(2114, 3043, 206, 2426, 3051, 253), (2478, 2977, 206, 2486, 3201, 256)}
    s.boxes[:] = [o for o in s.boxes if not (o.group == 'living_interior' and o.b in old)]
    # The original skirting, caps and slats were facets independent of
    # their collision brushes. Rebuild all of them with the shortened rails.
    def original_screen(g, i, poly, m):
        if g != 'living_interior' or m not in ('wc_plinth', 'wr_oak'):
            return False
        return any(all(l-2 <= x <= r+2 and b-2 <= y <= t+2 and z <= w <= h+39
                       for x, y, w in poly) for l, b, z, r, t, h in old)
    s.surfaces[:] = [v for v in s.surfaces if not original_screen(*v)]
    _Room(s, 2482, 3046, 90, 206).screen(138, 50, True, 4)
    _Room(s, 2172, 3047, 0, 206).screen(116, 47, True)
    _Room(s, 2388, 3047, 0, 206).screen(76, 47, True)
    # Pull in both north table sets, including meal trays, chopsticks and
    # collision, to leave a continuous navigable aisle behind the chairs.
    for obj in s.boxes:
        if obj.group == 'dc' and obj.b in ((2119, 3074, 206, 2211, 3152, 236),
                                          (2372, 3074, 206, 2464, 3152, 236)):
            l, b, z, r, t, h = obj.b
            obj.b = (l, b-12, z, r, t-12, h)
    for prop in s.props:
        x, y, z = prop['origin']
        if 2119 <= x <= 2464 and 3074 <= y <= 3152 and 206 <= z < 242:
            prop['origin'] = [x, y-12, z]
    for i, (group, tier, poly, paint) in enumerate(s.surfaces):
        if group == 'shop_depth' and paint == 'birch' and all(
                2372 <= x <= 2464 and 3074 <= y <= 3152 and 236 <= z < 238
                for x, y, z in poly):
            s.surfaces[i] = group, tier, tuple((x, y-12, z) for x, y, z in poly), paint


def _west_upper(s):
    """The 2017 university event handbook lists dining on West Centre 2F.

    The exact doors and tenancy are not documented. Fit a short dining
    gallery in the existing north mass, above the shops. The straight run
    along the ground-floor arcade stays clear on the east of both flights.
    """
    from .resupply import _Frame
    from .stair_trim import _edge
    shell = (-2234, 578, 184, -934, 3518, 414)
    donor = next(o for o in s.boxes if o.group == 'zc' and o.b == shell)
    s.boxes[:] = [o for o in s.boxes if o is not donor]

    def wall(l, b, z, r, t, h, inside='wc_flat'):
        paints = {i: 'lv_limestone' for i, (p, q) in enumerate(
            ((l, -2234), (r, -934), (b, 578), (t, 3518))) if p == q}
        if z == 184:
            paints[4] = 'ceiling'
        if h == 414:
            paints[5] = 'lv_limestone'
        _solid(s, (l, b, z, r, t, h), inside, sides=paints)

    wall(-2234, 578, 184, -934, 2136, 414)
    wall(-2234, 3392, 184, -934, 3518, 414)
    for low, high in ((2136, 2448), (3080, 3392)):
        wall(-2234, low, 184, -1708, high, 414)
        wall(-1628, low, 184, -934, high, 414)
        wall(-1708, low, 394, -1628, high, 414, 'ceiling')
    wall(-2234, 2448, 184, -2216, 3080, 414)
    wall(-1220, 2448, 184, -934, 3080, 414)
    wall(-2216, 2448, 184, -1220, 3080, 206, 'tile')
    wall(-2216, 2448, 394, -1220, 3080, 414, 'ceiling')
    stairs = []
    for y, sign in ((2136, 1), (3392, -1)):
        def interval(a, b):
            return sorted((y+sign*a, y+sign*b))
        stairs.append((-1668, y, 0, sign, 80, 13, 24, 16))
        for j in range(13):
            l, r = interval(j*24, (j+1)*24)
            side = 2 if sign == 1 else 3
            step = _solid(s, (-1708, l, 6, -1628, r, min(206, 16*(j+1))), 'stone',
                          sides={5: 'arena_tread', side: 'arena_riser'})
            if getattr(s, 'stair_noses', None) is not None:
                _edge(s, step.b, side)
                s.stair_noses += 1
        l, r = interval(0, 312)
        _solid(s, (-1712, l, 6, -1708, r, 184), 'wc_flat')
        for a, b, z in ((0, 72, 94), (72, 144, 142), (144, 312, 184)):
            l, r = interval(a, b)
            _solid(s, (-1628, l, 6, -1620, r, z), 'wc_flat', sides={5: 'wr_oak'})
        l, r = interval(158, 220)
        _finish(s, (-1675, l, 390, -1661, r, 394), 'tube')
        s.pools.append((-1668, y+sign*181, 277, (152, 145, 121), 260))
    s.upper.append(dict(bounds=(-2216, 2448, -1220, 3080), z=206, stairs=stairs,
                        _group='zc', _tier=2))
    # Six four-tops arranged in bays with open walkways on three sides.
    for i, y in enumerate((2564, 2764, 2964)):
        _finish(s, (-2216, y-73, 254, -2213, y+73, 357), 'refectory_strip')
        _finish(s, (-2216, y-76, 249, -2206, y+76, 254), 'wc_sill')
        for j, x in enumerate((-2112, -1888)):
            _solid(s, (x-45, y-47, 206, x+45, y+47, 236), 'tools/toolsnodraw')
            s.prop('folding', 'models/props_interiors/table_folding.mdl', x, y, 206, 90)
            for dx in (-20, 20):
                for sign in (-1, 1):
                    if i+j == 1 and dx == 20 and sign == 1:
                        continue
                    s.prop('chair', 'models/props_interiors/chair_cafeteria_atrium.mdl',
                           x+dx, y+sign*34, 206, -90*sign)
            if i == j or i == 2:
                s.prop('plate', 'models/props_fairgrounds/garbage_paper_plate.mdl',
                       x+16, y+4, 235.94, 17+i*19)
            if i != j:
                s.prop('mealbox', 'models/props_junk/garbage_fastfoodcontainer01a.mdl',
                       x-18, y-5, 236.94, 72*j+23*i)
        _finish(s, (-2080, y-6, 388, -1940, y+6, 394), 'tube')
        s.pools.append((-2000, y, 353, (176, 153, 119), 313))
    # Service lane to the east, separated from the circulation strip.
    _solid(s, (-1432, 2580, 206, -1390, 2950, 242), 'wood')
    _solid(s, (-1435, 2578, 242, -1387, 2952, 246), 'birch')
    _solid(s, (-1264, 2448, 206, -1220, 3080, 250), 'wc_metal', sides={0: 'hatch'})
    _solid(s, (-1269, 2448, 250, -1220, 3080, 254), 'silver')
    _solid(s, (-1308, 2488, 340, -1220, 3040, 394), 'wc_metal')
    for y in (2586, 2918):
        _finish(s, (-1302, y-56, 336, -1290, y+56, 340), 'tube')
        s.pools.append((-1360, y, 312, (154, 153, 135), 241))
        s.prop('pot', 'models/props_misc/pot-1.mdl', -1247, y, 255, 60)
    s.prop('register', 'models/props_interiors/cashregister01.mdl', -1412, 2606, 246, 90)
    if hasattr(s, 'stores'):
        _Frame(s, -1411, 2759, 246, 0).item('pain_pills', 0, 0, 0, 65)


def _arcades(s):
    _shop(s, 'zc', (-1448, 2634, 6, -1432, 3507, 184), 3022, 3118, 'wr_zinc')
    _shop(s, 'dc', (2828, 2754, 6, 2844, 3627, 184), 3152, 3270, 'wr_oak')
    _split(s, 'dc', (2825, 2759, 6, 2828, 3622, 16), 1, 3152, 3270, 6, 16)
    _stairs(s)
    _seating(s)
    _west_upper(s)


def install(s):
    if getattr(s, '_dining_cross_aisles', False):
        return
    work = {5: _dingxiang, 12: _zhuyuan, 13: _arcades}.get(s.chapter)
    if work is None:
        return
    previous = s.group, s.tier
    s.group, s.tier = 'floor_dining', 0
    try:
        # Aisles split or retire earlier room dividers. Re-index hardware
        # and window surrounds against their original physical wall.
        mounted = [(p, s.boxes[p['wall']]) for name in ('bay_props', 'fitting_props')
                   for p in getattr(s, name, ()) if p['wall'] >= 0]
        work(s)
        by_wall = {id(o): i for i, o in enumerate(s.boxes)}
        for p, wall in mounted:
            assert id(wall) in by_wall, ('removed backing', p, wall.b)
            p['wall'] = by_wall[id(wall)]
        # An already assembled chapter may have its facet list frozen by
        # sector.finish. Keep that offline path identical to a fresh build.
        if hasattr(s, 'geometry'):
            from .sector import finish
            finish(s)
        s._dining_cross_aisles = True
    finally:
        s.group, s.tier = previous
