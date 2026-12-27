"""Chapter 8. Reading room, registration desk and the end of an outdoor show.

The library describes its third-floor archive, manuscripts and notes here
https://news.xidian.edu.cn/info/2106/315076.htm
Wood reception counter, computer and loose registration sheets
https://news.xidian.edu.cn/info/1405/94488.htm
https://news.xidian.edu.cn/_mediafile/xww/2016/09/09/28feo5ke45.jpg
Sunken plaza in use, blue open-sided stools and sound equipment
https://news.xidian.edu.cn/info/2106/199826.htm
https://news.xidian.edu.cn/__local/5/44/F6/BC96CBE4A9756481780BB682214_75C59580_59DA2.jpg

The furniture positions, individual counter functions and abandoned show
are inferred for this campaign, not a current floor plan. All coordinates
are chapter-local HU. No change to the return slot or its three indicators.
"""
from collections import Counter

from source import HIDE
from .classroom_depth import _Frame, _open, _pack
from .indoor_depth import _Bay
from .planar import shaped
from .rigging import patch_lead


def _stock(s, kind, asset, x, y, z, angle, size=None):
    s.prop(kind, 'models/props_'+asset+'.mdl', x, y, z, angle)
    if size:
        a, b, h = size
        f = _Frame(s, x, y, angle)
        shaped(s, [f.pt(u, v)[:2] for u, v in
                   ((-a, -b), (a, -b), (a, b), (-a, b))], z, z+h)


def _drawers(bay, n, counts):
    # Match indoor_depth._stack's 3 HU dividers and 1.15 HU shelves.
    # Retain the top row and a few empty bays to expose the card catalogue.
    for j in range(4):
        x = 3+j*36.75
        for row, z in enumerate((1.15, 43*.249+.575, 43*.452+.575)):
            i = 13*n+5*j+row
            if i % 4 == 1:
                continue
            if i % 5 == 0:
                # Cloth covers wrap the page block on the aisle side.
                for k, key in enumerate(('sage', 'wood', 'seat')[:2+i%2]):
                    a = x+4.2+(k*3+i)%6
                    front = 1.1+(i+k)%3
                    bay.slab(a, front, z, a+19, 11, z+1.82,
                             'birch', top=key, omit=(3, 4))
                    bay.slab(a, front-.42, z, a+19, front, z+1.82,
                             key, omit=(3, 4))
                    z += 1.82
                counts['journals'] += 1
                continue
            # Small rolled-metal pulls, separate name holders and recessed
            # drawer fronts. Stay within the original hull at v >= 0.
            d = 1.65+(i % 5)*.78
            bay.slab(x+.56, d, z, x+33.2, 11, z+6.84,
                     'wr_oak' if i % 3 else 'wood', omit=(3, 4))
            bay.slab(x+2, d-.35, z+2.1, x+12, d, z+5.2,
                     'birch' if i % 3 else 'paper', omit=(3,))
            bay.slab(x+19, d-1.26, z+3.2, x+29, d, z+4.5,
                     'iron', top='silver', omit=(3,))
            counts['drawers'] += 1


def _desk_light(f, lit):
    # Two folded uprights and a shaded task light along the *rear* edge,
    # clear of the existing laptops, slipped mug and book models.
    for x in (-37, 37):
        f.box(x-2, 13, 0, x+2, 17, 1.2, 'iron')
        f.box(x-.86, 14, 1.2, x+.86, 16, 20.5, 'silver')
        f.box(x-1, 8, 20.5, x+1, 16, 22, 'iron')
    f.box(-39, 7, 22, 39, 13, 24.1, 'wc_metal')
    f.box(-35, 8.5, 21.4, 35, 11.5, 22, 'tube' if lit else 'silver')
    if lit:
        f.s.pools.append((*f.pt(0, 7, 19), (56, 63, 57), 103))


def _registration(s):
    # The existing counter ends at 205 HU. The former sheaf has its base
    # at 206. Seat it on a one-HU birch cap, with a lip over the frontage.
    f = _Frame(s, -1600, 2764, 0, 205)
    f.box(-166, -2, 0, 166, 69, 1, 'birch')
    f.box(-166, -2, -3, 166, 0, 0, 'wr_oak')
    f.box(-165, -1, -6.5, 165, 0, -5, 'wood')
    for x in range(-165, 165, 55):
        f.box(x+.7, -1, -45, x+54.3, 0, -8, 'wr_oak')
    _stock(s, 'monitor', 'interiors/computer_monitor', -1706, 2795, 206, -87)
    _stock(s, 'keypad', 'c17/computer01_keyboard', -1703, 2779, 206, -94)
    _stock(s, 'shelfbooks', 'interiors/books02', -1480, 2807, 206, -11)
    _stock(s, 'file', 'interiors/clipboard01', -1485, 2777, 205.98, 12)
    _open(_Frame(s, -1647, 2777, 5, 206), 'sage')
    # Thin frame and cork rail surround the existing bulletin art.
    f.box(-149, 68, 4, 149, 71, 7, 'wood')
    f.box(-149, 68, 77, 149, 71, 80, 'wood')
    for x in (-149, 146):
        f.box(x, 68, 7, x+3, 71, 77, 'wood')


def _island(s):
    # Two reference tables. The existing return button is ~200 HU west of
    # the nearest seat. Leave the north-to-south approaches to it intact.
    x = -1570
    for y in (2244, 2332):
        _stock(s, 'folding', 'interiors/table_folding', x, y, 310, 0)
        for d in (-1, 1):
            for j in (-1, 1):
                if (y, d, j) == (2244, -1, 1):
                    continue
                pull = 45 if (y, d, j) == (2332, 1, -1) else 36
                yaw = (180 if d > 0 else 0)+j*(17 if pull == 45 else 5)
                _stock(s, 'chair', 'interiors/chair_cafeteria_atrium',
                       x+pull*d, y+21*j, 310, yaw, (11, 11, 33))
        f = _Frame(s, x, y, 90, 339.94)
        for u in (-39, 39):
            f.box(u-1.3, -3, 0, u+1.3, 3, 1.3, 'iron')
            f.box(u-1, -1, 1.3, u+1, 1, 21, 'silver')
        f.box(-38, -.8, 1.3, 38, .8, 14, 'sage')
        f.box(-41, -3, 21, 41, 3, 23.4, 'iron')
        for v in (-2.5, 1.2):
            f.box(-37, v, 20.38, 37, v+1.3, 21,
                  'tube' if y == 2332 else 'silver')
    s.box(x-18, 2201, 310, x+18, 2375, 340, HIDE, structural=True)
    s.pools.append((x, 2332, 359, (65, 71, 64), 121))
    _open(_Frame(s, x-9.5, 2352, -89, 339.94), 'wood', True)
    _open(_Frame(s, x+9.5, 2223, 93, 339.94), 'seat')
    _stock(s, 'shelfbooks', 'interiors/books02', x+4, 2350, 339.94, 90)
    _stock(s, 'shelfbooks', 'interiors/books01', x-4, 2225, 339.94, -90)
    _stock(s, 'file', 'interiors/clipboard01', x-9, 2312, 339.92, 88)


def _study(s):
    # The second-floor pairs have staggered chairs on opposite sides, not
    # two identical rows. Bracket each screen across the narrow *join*
    # between two worktops. Nothing cuts across either occupied place.
    for x, y in ((-2107, 1940), (-2431, 2024), (-1093, 1940), (-769, 2024)):
        f = _Frame(s, x, y, 0, 183.94)
        for v in (-12, 12):
            f.box(-4, v-1.5, 0, 4, v+1.5, 1.5, 'iron')
            f.box(-1, v-1, 1.5, 1, v+1, 16.5, 'silver')
        f.box(-.8, -11, 1.5, .8, 11, 15.5, 'sage')
        f.box(-1.4, -13, 16.5, 1.4, 13, 17.6, 'iron')
    # The first row by the east stairs and the upper western alcove. Use
    # the actual 17.5-HU seat pan, not the 30-HU table-and-chair hull.
    _pack(_Frame(s, -745, 1989, 181, 171.5), 'ws_fabric')
    _pack(_Frame(s, -2132, 1975, 361, 171.5), 'sage')
    _open(_Frame(s, -1950, 2152, -5, 183.94), 'seat')
    _open(_Frame(s, -1207, 2152, 8, 183.94), 'wood', True)


def _rail(s, o):
    # The paired notices face each other. Keep text and the surround of
    # the artwork exposed. A narrow writing ledge projects below the frame.
    east = o.mats[1] == 'xdu/notice__2'
    bay = _Bay(s, o.b, 1 if east else 0)
    bay.slab(-1, -1.7, 59, 145, 0, 62, 'wood', omit=(3,))
    bay.slab(-1, -4.6, -1, 145, 0, 2, 'wood', top='wr_oak', omit=(3,))
    for u in (-1, 142):
        bay.slab(u, -1.7, 2, u+3, 0, 59, 'wood', omit=(3, 4, 5))
    for u in (14, 125):
        bay.slab(u, -3, -4, u+2, 0, -1, 'iron', omit=(3, 5))


def _reading(s, counts):
    s.group, s.tier = 'lib', 2
    for o in list(s.boxes):
        if o.group != 'lib':
            continue
        l, b, z, r, t, h = o.b
        if (z, h, r-l, t-b) == (310, 353, 150, 58):
            _drawers(_Bay(s, o.b, 3 if b == 2058 else 2),
                     int(l > -1600)*2+int(b > 2200), counts)
        if z == 373 and 'xdu/notice__2' in o.mats[:2]:
            _rail(s, o)
        if ((z, h, r-l, t-b) in ((353, 357, 152, 60), (203, 209, 302, 22))
                or o.b == (-1599, 2782, 206, -1535, 2820, 209)):
            o.full, o.scale_lip = True, False
            counts['solid_edges'] += 1
    for x in (-2175, -1025):
        for y, yaw in ((2141, 180), (2435, 0)):
            _desk_light(_Frame(s, x, y, yaw, 339.94), (x == -2175) == (y == 2141))
    _open(_Frame(s, -1027, 2146, 179, 339.94), 'red')
    _open(_Frame(s, -1007, 2432, 6, 339.94), 'wood', True)
    _registration(s)
    _study(s)
    _island(s)


def _stool(f):
    # A rounded rim and four splayed feet, open below the seat. The solid
    # is 16 HU high, below the engine's step limit.
    def ring(a, b, z):
        return [f.pt(x, y, z) for x, y in
                ((-a, -b), (-b, -a), (b, -a), (a, -b),
                 (a, b), (b, a), (-b, a), (-a, b))]

    lower = ring(6.6, 5.6, 13.2)
    edge = ring(6.6, 5.6, 15.36)
    top = ring(6, 5, 16)
    f.s.facet(lower, 'blue')
    f.s.facet(top[::-1], 'blue')
    for a, b in ((lower, edge), (edge, top)):
        for i in range(8):
            f.s.facet((a[i-1], b[i-1], b[i], a[i]), 'blue')
    for d in (-1, 1):
        for j in (-1, 1):
            a, b = [[f.pt(d*c+u, j*c+v, z)
                     for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                    for c, z in ((6.54, 0), (5, 13.2))]
            for i in range(4):
                f.s.facet((a[i-1], b[i-1], b[i], a[i]), 'blue')
        f.box(-5.36, d*6-.78, 3, 5.36, d*6+.78, 5.22, 'blue')
        f.box(d*6-.78, -5.36, 3, d*6+.78, 5.36, 5.22, 'blue')
    shaped(f.s, [f.pt(x, y)[:2] for x, y in
                 ((-6, -6), (6, -6), (6, 6), (-6, 6))],
           -120, -104, ground=True)


def _square(s, counts):
    # Keep the western descent, centre cross and northern ascent empty.
    # No wall or event backdrop across the sightline towards the tower.
    s.group, s.tier = 'arena_garden', 1
    for x, y, angle in (
        (4894, 381, 4), (4934, 385, 2), (4976, 381, -6), (5018, 382, 3),
        (4901, 326, 6), (4938, 332, -4), (5025, 319, -25), (4948, 264, 7),
        (5295, 391, -7), (5339, 385, 1), (5382, 391, 4), (5425, 388, -3),
        (5291, 333, 11), (5377, 335, 4), (5417, 329, -2), (5448, 270, 26),
    ):
        _stool(_Frame(s, x, y, angle, -120))
        counts['stools'] += 1
    _stock(s, 'speaker', 'fairgrounds/front_speaker', 5380, 791, -120, -98, (17, 15, 100))
    _stock(s, 'case', 'fairgrounds/anvil_case_casters_64', 5458, 766, -120, 68, (14, 30, 35))
    _stock(s, 'mic', 'fairgrounds/mic_stand', 5316, 740, -120, -116)
    patch_lead(s, 5357, 726, -120, (5378, 773))


def install(s):
    """After west_detail, before plan_course, prior to sector.finish."""
    if s.chapter != 8:
        return {}
    if hasattr(s, 'reading_detail'):
        return s.reading_detail
    state = s.group, s.tier
    start = len(s.boxes), len(s.props), len(s.surfaces)
    counts = Counter()
    try:
        _reading(s, counts)
        _square(s, counts)
    finally:
        s.group, s.tier = state
    counts.update(boxes=len(s.boxes)-start[0], props=len(s.props)-start[1],
                  facets=len(s.surfaces)-start[2])
    s.reading_detail = dict(counts)
    return s.reading_detail
