"""Two small outdoor structures from GIS views HousingA, C24, HousingC and South.

Run once in outdoors.landscape after finishes.install on the uncut atlas.  Both
fit inside existing plots. Keep the plot numbers and edges for chapter cordons.
"""
from math import hypot
from shapely.geometry import Polygon, Point
from .planar import shaped, floors, wall
from .world import SCALE


def _frame(x, y, dx, dy):
    d = hypot(dx, dy)
    u, v = dx / d, dy / d

    def point(a, b):
        return round((x + a*u - b*v)*SCALE), round((y + a*v + b*u)*SCALE)
    return point


def _clear_plants(s, boundary, clearance):
    body = Polygon(boundary)
    area = body.buffer(clearance, quad_segs=3)
    shrubs = body.buffer(130, quad_segs=3)
    l, b, r, t = shrubs.bounds

    def needed(item):
        if '_garden' not in item:
            return True
        x, y = item['origin'][:2]
        if not (l <= x <= r and b <= y <= t):
            return True
        keep_out = shrubs if item['kind'] == 'understory' else area
        return not keep_out.covers(Point(x, y))
    s.props[:] = [q for q in s.props if needed(q)]


def _red_wing(s):
    # The two curved brick wings by C32 and E55 already exist. This one sits
    # beside C29, between the oblique walk and the road to the research labs.
    # The map supplies no separate name or public door for the small building.
    s.group, s.tier = 'south_red_2', 0
    point = _frame(785.5, 183.7, -0.465, 0.885)
    count = 8

    def course(i, side):
        u = 2*i/count - 1
        return point(7.65*u, side*1.395 + .39*u*u - .115)

    rim = [course(i, -1) for i in range(count + 1)]
    rim += [course(i, 1) for i in range(count, -1, -1)]
    _clear_plants(s, rim, 80)

    for i in range(count):
        a, b = course(i, -1), course(i + 1, -1)
        c, d = course(i + 1, 1), course(i, 1)
        points = (a, b, c, d)
        shaped(s, points, 0, 219)
        x, y = zip(*points)
        s.site('C区29号楼东侧附房', min(x)/SCALE, min(y)/SCALE,
               max(x)/SCALE, max(y)/SCALE, 219)
        s.facet([(*p, 219) for p in points[::-1]], 'so_pier')
        for j, k in [(a,b), (c,d)] + ([(d,a)] if i == 0 else [(b,c)] if i == count-1 else []):
            wall(s, j, k, 0, 14, 'rd_cast')
            wall(s, j, k, 14, 111, 'lv_clay')
            wall(s, j, k, 111, 120, 'so_pier')
            wall(s, j, k, 120, 177, 'so_foyer')
            wall(s, j, k, 177, 211, 'lv_clay')
            wall(s, j, k, 211, 219, 'so_pier')

        # Raised sill on the outward arc with a glazed band behind it.
        A, B = course(i, -1.08), course(i + 1, -1.08)
        wall(s, A, B, 111, 120, 'so_pier')
        s.facet(((*A,120), (*a,120), (*b,120), (*B,120)), 'rd_granite')
        s.facet(((*B,111), (*b,111), (*a,111), (*A,111)), 'rd_cast')
        if i == 0:
            wall(s, a, A, 111, 120, 'so_pier')
        if i == count-1:
            wall(s, B, b, 111, 120, 'so_pier')


def _pond(s, *, distant=False):
    # Narrow-waisted pool east of the kindergarten. The low stepped lip is
    # physically walkable. Only a film of rainwater remains on the bed.
    s.group, s.tier = 'south_orchard_pool', 0
    point = _frame(478.9, 136.3, .874, .486)
    knots = [(-12.25, .1), (-11.5, -1.23), (-9, -1.72), (-2.5, -2.03),
             (7.5, -3.84), (11.25, -3.22), (12.9, -.52), (11.8, 1.41),
             (8.5, 2.41), (2.4, 1.31), (-2.9, .73), (-8.4, 1.82),
             (-11.58, 1.20)]
    rim = []
    for i in range(len(knots)):
        span = [knots[j % len(knots)] for j in range(i-1, i+3)]
        # Across the district only the original thirteen knots are needed.
        # At the walkable edge use all three subdivisions on each span.
        for t in ((0,) if distant else (0, 1/3, 2/3)):
            rim.append(point(*(.5*(2*b + (c-a)*t + (2*a-5*b+4*c-d)*t*t +
                                    (-a+3*b-3*c+d)*t**3)
                               for a,b,c,d in zip(*span))))
    if distant:
        ox,oy=s.campus_origin
        rim=[(x-ox,y-oy) for x,y in rim]
    _clear_plants(s, rim, 38)

    # Offset each coping stone towards the water, following both concavities.
    def inset(width):
        points = []
        for i, b in enumerate(rim):
            a, c = rim[i-1], rim[(i+1) % len(rim)]
            ux, uy = b[0]-a[0], b[1]-a[1]
            vx, vy = c[0]-b[0], c[1]-b[1]
            u, v = hypot(ux,uy), hypot(vx,vy)
            m = width / (1 + (ux*vx + uy*vy)/(u*v))
            points.append((round(b[0]-m*(uy/u+vy/v)), round(b[1]+m*(ux/u+vx/v))))
        return points

    # The chapter-4 diagonal NAV treats changes up to 7 HU as a single grade.
    # Both ledges use their exact physical height, including on oblique runs.
    step, bed = inset(14), inset(36)
    for i in range(len(rim)):
        a, b = rim[i-1], rim[i]
        c, d = step[i-1], step[i]
        e, f = bed[i-1], bed[i]
        shaped(s, (a,b,d,c), 0, 3, ground=True)
        shaped(s, (c,d,f,e), 0, 7, ground=True)
        wall(s, a, b, 0, 3, 'rd_cast')
        s.facet(((*a,3), (*c,3), (*d,3), (*b,3)), 'rd_grey')
        wall(s, c, d, 3, 7, 'rd_cast')
        s.facet(((*c,7), (*e,7), (*f,7), (*d,7)), 'rd_granite')
        wall(s, f, e, 0, 3, 'rd_shadow')
        wall(s, f, e, 3, 7, 'rd_cast')
    floors(s, Polygon([(x/SCALE,y/SCALE) for x,y in bed]), 1.1, 'rd_pond', tol=0)


def install(s):
    if any(o.group == 'south_red_2' for o in s.boxes):
        return
    old = s.group, s.tier
    try:
        _red_wing(s)
        _pond(s)
    finally:
        s.group, s.tier = old
