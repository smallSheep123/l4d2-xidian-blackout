"""Fit ordinary props to their surviving supports in the local map.

Call install() before the first course is calculated and supplies() just
after resupply. No game files are needed to build a map. All measurements
below are HU in the stock model's local coordinates at scale 1.
"""
from collections import Counter, defaultdict
from math import hypot

import shapely as geo

from source import HIDE


def _move(o, dx, dy, dz=0):
    a, b, z, c, d, h = o.b
    o.b = a+dx, b+dy, z+dz, c+dx, d+dy, h+dz
    if hasattr(o, 'quad'):
        o.quad = tuple((x+dx, y+dy) for x, y in o.quad)


def _shift(p, dx=0, dy=0, dz=0):
    x, y, z = p['origin']
    p['origin'] = [x+dx, y+dy, round(float(z+dz), 2)]


def _centered(boxes, p, tol=1):
    """Only pair a movable, untextured prop hull with its original pivot."""
    x, y, z = p['origin']
    for o in boxes[p['_group']]:
        l, b, w, r, t, h = o.b
        if (not o.owner and abs((l+r)/2-x) <= tol and abs((b+t)/2-y) <= tol
                and w-2 <= z <= h and not getattr(o, 'pave', False)
                and all(m == HIDE for m in o.mats)):
            yield o


def _seating(s, boxes, counts):
    # The cafe picnic set (bench002) is 128 x 76 including both stool rows.
    # A single backed bench (bench001) is 76 x 31.1. Its back is local -Y.
    halls = {'a', 'b', 'c', 'd', 'e', 'f', 'g', 'admin', 'eng_train', 'xy2'}
    for p in s.props:
        g = p['_group']
        if p['kind'] != 'bench':
            continue
        x, y, z = p['origin']
        if g == 'mus' and z == 6 and p['yaw'] == -90:
            # Two benches per original 302 HU solid. Leave the actual space
            # between them open instead of keeping a wall at knee height.
            p['yaw'] = 180
            counts['gallery_bench'] += 1
            continue
        if not p['model'].endswith('/bench002.mdl'):
            continue
        yaw = p['yaw']
        X, Y = s.campus_origin
        dx = dy = 0
        if g in halls and z == 6:
            yaw = 0 if g == 'd' else (yaw+180) % 360
        elif g == 'ceremony':
            # Leave the back clear of the projecting stone edging.
            yaw = (yaw+180) % 360
            dx = -5 if yaw == 90 else 5
            z = 0
        elif g == 'shared_lawns' and (x+X, y+Y) == (39744, 34882):
            yaw, z = 0, 0
        elif g == 'sport' and z == 196:
            yaw = 180
        else:
            continue
        for o in _centered(boxes, p):
            if hasattr(o, 'quad') or o.b[5]-o.b[2] not in (30, 32):
                continue
            a, b = (37, 14) if yaw % 180 == 0 else (14, 37)
            o.b = x+dx-a, y+dy-b, z, x+dx+a, y+dy+b, z+39
        p.update(model='models/props_urban/bench001.mdl',
                 yaw=yaw, origin=[x+dx, y+dy, z])
        counts['backed_bench'] += 1
    for o in boxes['mus']:
        l, b, z, r, t, h = o.b
        if ((r-l, t-b, z, h) != (302, 34, 6, 42) or o.owner or
                any(m != HIDE for m in o.mats)):
            continue
        row = sorted((p['origin'] for p in s.props if p['_group'] == 'mus'
                      and p['kind'] == 'bench' and l < p['origin'][0] < r
                      and b < p['origin'][1] < t))
        if len(row) == 2:
            from copy import copy
            other = copy(o)
            s.boxes.append(other)
            for q, (x, y, _) in zip((o, other), row):
                q.b = x-37, y-14, 6, x+37, y+14, 43
    # The folding chair reaches -13.66 .. +9.79 along its front axis. The
    # former slot between the red rail and the gallery balustrade was 19 HU.
    # Pull the red backstop and chair row toward the stairs as one assembly.
    for o in boxes['swim']:
        l, b, z, r, t, h = o.b
        if (r-l, t-b, z, h) != (200, 10, 206, 240) or 'xdu/red' not in o.mats:
            continue
        seats = [p for p in s.props if p['_group'] == 'swim' and
                 p['model'].endswith('/foldingchair.mdl') and p['yaw'] == 90
                 and l < p['origin'][0] < r and p['origin'][1:] == [t+5, z]]
        if len(seats) == 7:
            _move(o, 0, -15)
            for p in seats:
                _shift(p, dy=-5)
            counts['pool_chair'] += len(seats)


def _street(s, boxes, counts):
    # Some distant sectors retain a tree but omit its sloping lawn. Preserve
    # roots on all retained triangles; seat the others back on flat terrain.
    slopes = geo.STRtree([geo.Polygon(q) for g, _, q, m in s.surfaces if g == 'berm'])
    X, Y = s.campus_origin
    for p in s.props:
        k, g = p['kind'], p['_group']
        x, y, z = p['origin']
        pt = x+X, y+Y
        if g == 'grove':
            if '_garden' in p and z > 0 and not len(slopes.query(
                    geo.Point(x, y), predicate='intersects')):
                _shift(p, dz=-z)
                counts['flat_root'] += 1
            # B, F and G have upper floors spanning planted courtyards.
            # Keep each trunk on its planting site. A 290-HU crown clears
            # the 324, 327 and 333-HU undersides even at the highest twig.
            if k == 'tree' and pt in {(41708, 31594), (15934, 30104), (33103, 31662)}:
                p['model'] = 'models/props_foliage/urban_tree01.mdl'
                counts['courtyard_tree'] += 1
        elif g == 'public_furniture' and k == 'lamp' and pt == (38416, 28677):
            # E's elevated wing crosses above the footpath at z=256.
            for o in _centered(boxes, p):
                if o.b[5] == 406:
                    o.b = (*o.b[:5], 164)
            p.update(model='models/props_waterfront/street_lamp01_on.mdl', kind='shortlamp')
            s.high_lamps[:] = [q for q in s.high_lamps if not
                               (q[:2] == (x, y-99) and q[2] == 436)]
            for i, q in enumerate(s.pools):
                if q[:3] == (x, y-99, 131):
                    s.pools[i] = (x, y, 153, q[3], 287)
            counts['underpass_lamp'] += 1
        elif (g == 'shared_lawns' and k == 'lamp' and pt == (26592, 41040)
              and any(getattr(o, 'pave', False) and o.b[0] < x < o.b[3] and
                      o.b[1] < y < o.b[4] for o in boxes['streets'])):
            for o in _centered(boxes, p):
                _move(o, 0, 0, 5)
            _shift(p, dz=5)
            counts['lamp_base'] += 1
        elif (g == 'shared_lawns' and k == 'lamp' and x+X == 24432
              and y+Y in (42816, 44640, 46032)):
            for o in _centered(boxes, p):
                _move(o, 20, 0)
            _shift(p, 20)
            for i, q in enumerate(s.pools):
                if q[:3] == (x, y-97, 162):
                    s.pools[i] = (x+20, *q[1:])
            counts['lamp_clearance'] += 1
        elif g == 'lv_clinic_parking' and k in ('car', 'glass') and z == 9:
            # A diagonal iron fence cuts the easternmost marked bay. Move
            # this non-alarm hatchback, its windows and hull two spaces west.
            dx = -248 if pt == (45654, 44477) else 0
            if k == 'car':
                for o in _centered(boxes, p):
                    if o.b[2] == 7:
                        _move(o, dx, 0)
                counts['clinic_bay'] += bool(dx)
                counts['clinic_tires'] += 1
            _shift(p, dx, 0, -1.8)
        elif g == 'lv_20' and k == 'chair' and pt == (20037, 40806):
            _shift(p, dy=6)
            counts['foyer_chair'] += 1
        elif g == 'hospital' and k == 'bag' and pt == (44229, 45336):
            _shift(p, 30)
            counts['clinic_planter'] += 1
        elif g == 'south_plant' and k == 'litter' and pt in ((4368, 5453), (5664, 6941)):
            _shift(p, 104, dz=5.15 if pt == (5664, 6941) else 0)
            counts['plant_litter'] += 1


def _shop(s, boxes, counts):
    # In the south shop the aisle is rotated 29 degrees. The quarantine
    # screen stays put. Slide two paired shelves, the bottles on them and
    # their diagonal solids inwards along the same aisle.
    if s.chapter != 4:
        return
    X, Y = s.campus_origin
    for p in s.props:
        if p['_group'] != 'south_rim':
            continue
        k = p['kind']
        x, y, z = p['origin']
        if k == 'fridge':
            shift = (-17, 31)
        elif k in ('shelf', 'bottles') and p['yaw'] in (29, 209):
            shift = (-9, 16)
        elif k == 'cooler' and p['model'].endswith('/grocerystorechiller01.mdl'):
            shift = (-10, 18)
        else:
            shift = None
        if shift:
            _shift(p, *shift)
            counts['shop_clearance'] += 1
        if k == 'crate' and p['model'].endswith('/plasticcrate01a.mdl'):
            if z == 67:
                _shift(p, dz=-4.25)
            elif z in (17, 40):
                _shift(p, dz=(9.25 if z == 17 else 24.3)-z)
            counts['shop_support'] += 1
        elif (k in ('cart', 'trolley', 'bin', 'crate') and
              x+X < 32000 and y+Y < -8800 and 4 <= z <= 6):
            _shift(p, dz=1.78-z)
            counts['shop_support'] += 1
        elif k == 'stool' and z == 5:
            _shift(p, dz=-2.15)
            counts['shop_support'] += 1
    for o in boxes['south_rim']:
        if not hasattr(o, 'quad') or o.b[2] != 5:
            continue
        x, y = (o.b[0]+o.b[3])/2+X, (o.b[1]+o.b[4])/2+Y
        if o.b[5] == 116 and hypot(x-35402, y+8196) < 2:
            _move(o, -17, 31)
        elif o.b[5] == 98 and hypot(x-35932, y+7849) < 2:
            _move(o, -10, 18)
        elif o.b[5] == 55 and 35738 < x < 35781 and -7980 < y < -7900:
            _move(o, -9, 16)


def _pivots(s, boxes, counts):
    X, Y = s.campus_origin
    for p in s.props:
        g, k = p['_group'], p['kind']
        if g.startswith('xd_shelter') or g in ('scenario', 'finale', 'resupply'):
            continue
        x, y, z = p['origin']
        name = p['model'].rsplit('/', 1)[1]
        if name == 'luggage1.mdl':
            # Unlike luggage2/3/4, the bottom is +6.017 from the pivot.
            # Pavement is at z=5 outside and carpet at z=7 in the club.
            d = -7 if g == 'public_furniture' else -5 if g == 'act' else -6
            _shift(p, dz=d)
            for o in _centered(boxes, dict(p, origin=(x, y, z))):
                if o.b[5]-o.b[2] in (36, 39):
                    o.b = (*o.b[:5], round(z+d+39.68))
            counts['luggage'] += 1
        elif name == 'backpack.mdl' and g in ('hc', 'dxc', 'dc', 'zc'):
            # The model's bottom is at -11.6. Centre the flat side on the
            # bench and desk rather than letting the straps clip the edge.
            _shift(p, dy=-7 if z in (25, 37) else 0, dz=11.65)
            counts['backpack'] += 1
        elif k == 'shoe' and g == 'ht':
            _shift(p, dz=-2.96)
            counts['shoe'] += 1
        elif k == 'box' and g == 'zcant' and name == 'cardboard_box07.mdl' and z == 40:
            _shift(p, dz=-2.76)
            counts['carton'] += 1
        elif k == 'mop' and g == 'dc' and 55 <= p['yaw'] <= 99:
            if any('xdu/vending' in q.mats and q.b[1]-y == 16 and
                   q.b[0] < x < q.b[3] for q in boxes[g]):
                _shift(p, dy=-7)
                counts['mop'] += 1
        elif g == 'g' and hypot(x+X-40765, y+Y-29504) < 45:
            # Keep the desktop set together on the history gallery floor.
            top = {'workdesk': 6, 'desklamp': 37.17, 'clipboard': 37.96, 'books': 37.96}
            if k in top:
                if k == 'workdesk':
                    for o in _centered(boxes, p):
                        if o.b[5] == 40:
                            o.b = (*o.b[:5], 38)
                _shift(p, dz=top[k]-z)
                counts['gallery_desk'] += 1
        elif g == 'west_sports' and k == 'bench' and z == 4:
            for o in _centered(boxes, p):
                _move(o, 0, 0, -4)
            _shift(p, dz=-4)
            counts['sports_bench'] += 1


def _far_props(s, boxes, counts):
    """The last sector ring may drop a 6-HU foyer slab or a counter.

    Lower retained complete furniture sets together. Omit isolated desktop
    accessories in the far ring only if the corresponding counter is absent.
    """
    if len(getattr(s, 'bands', ())) < 3:
        return
    inside = s.bands[2]
    items = {'filebox', 'deskpc', 'monitor', 'books', 'mug', 'keyboard', 'desklamp', 'clipboard'}
    furniture = {'workdesk', 'filegroup', 'chair', 'cart', 'cooler', 'bin', 'bench',
                 'luggage', 'litter', 'papers'}
    eligible = {'a', 'b', 'c', 'd', 'e', 'f', 'g', 'admin', 'sport', 'hall',
                'eng_train', 'xy2', 'dx', 'future', 'admin_annex', 'shared_lawns', 'zy', 'dc', 'zc', 'semi', 'east_gate'}
    def tops(g, x, y, z):
        for o in boxes[g]:
            l, b, w, r, t, h = o.b
            if (not o.owner and l <= x <= r and b <= y <= t and h <= z+2 and
                    (getattr(o, 'pave', False) or o.mats[5] != HIDE)):
                yield h
    desks = [p for p in s.props if p['model'].endswith(('/desk_01.mdl', '/table_folding.mdl'))]
    pending = []
    for p in s.props:
        g, k = p['_group'], p['kind']
        if p['_tier'] != 0 or (g not in eligible and not g.startswith('lv_')):
            continue
        x, y, z = p['origin']
        if z > 74 or inside.intersects(geo.Point(x, y)):
            continue
        if k=='filebox' and any(q['_group']==g and q['kind']=='filegroup'
                and hypot(q['origin'][0]-x,q['origin'][1]-y)<16 for q in s.props):
            continue
        if k in items and z >= 30:
            pending.append(p)
        elif (g == 'east_gate' and k in ('chair', 'papers') and z in (17, 18)
              and not any(abs(h-z) < 2 for h in tops(g, x, y, z))):
            _shift(p, dz=3.65-z)
            counts['far_floor'] += 1
        elif k in furniture and 3 <= z <= 7 and not any(tops(g, x, y, z)):
            if not any(_centered(boxes, p)):
                if k == 'filegroup':
                    for q in s.props:
                        a, b, h = q['origin']
                        if (q['kind'] == 'filebox' and q['_group'] == g
                                and h == z+63 and hypot(a-x, b-y) < 12):
                            _shift(q, dz=-z)
                            counts['far_floor'] += 1
                _shift(p, dz=-z)
                counts['far_floor'] += 1

    orphan = set()
    for p in pending:
        x, y, z = p['origin']
        g = p['_group']
        if any(abs(h-z) < 2 for h in tops(g, x, y, z)):
            continue
        for desk in desks:
            X, Y, Z = desk['origin']
            if desk['_group'] == g and hypot(x-X, y-Y) < 56 and abs(z-Z-32) < 9:
                if Z == 0:
                    _shift(p, dz=-6)
                    counts['far_floor'] += 1
                break
        else:
            # Do not leave a keyboard and screen on their own at eye level.
            orphan.add(id(p))
    if orphan:
        s.props[:] = [p for p in s.props if id(p) not in orphan]
        counts['distant_orphans'] += len(orphan)


def _light(s, lamp, delta):
    for lights in (s.high_lamps, s.pools):
        for i, q in enumerate(lights):
            if tuple(q[:2]) == lamp:
                lights[i] = tuple(a+b for a, b in zip(q, delta)) + tuple(q[3:])


def _verges(s, boxes, counts):
    """Move the whole prop assembly when a new garden return crosses a pivot."""
    X, Y = s.campus_origin
    keep = []
    for p in s.props:
        x, y, z = p['origin']
        g, k = p.get('_group'), p['kind']
        loc = g, k, x + X, y + Y
        delta = lamp = None
        if loc == ('e', 'luggage', 36232, 29261):
            delta = (89, -3, 0)
        elif g == 'traffic' and k in ('car', 'glass') and loc[2:] == (36377, 20761):
            # One parked saloon is two model references over three hulls.
            _shift(p, dx=-44)
            if k == 'car':
                parts = [o for o in boxes[g] if not o.owner and o.b[2] == z
                         and abs((o.b[0]+o.b[3])/2-x) < 9
                         and abs((o.b[1]+o.b[4])/2-y) < 112
                         and all(m == HIDE for m in o.mats)]
                for o in parts:
                    _move(o, -44, 0)
            counts['parking'] += 1
        elif loc == ('public_furniture', 'luggage', 37772, 14914):
            delta = (-21, -94, 0)
        elif loc == ('public_furniture', 'opencase', 12763, 28345):
            delta = (-26, 0, 0)
        elif s.chapter==4 and loc==('south_1434612408','bin',14546,7074):
            # Clear the planting-bed return on the A2 frontage.
            delta=(52,0,0)
        elif loc == ('ceremony', 'lamp', 26544, 28584):
            delta, lamp = (0, 30, 0), (x-97, y)
        elif loc == ('public_furniture', 'lamp', 40964, 48521):
            delta, lamp = (-32, 0, 0), (x+1, y-99)
        elif loc == ('shared_lawns', 'lamp', 24452, 46032) and z == 0:
            delta, lamp = (0, 0, 5), (x, y-97)
        elif s.chapter == 9 and loc in (('e', 'chair', 24956, 29013),
                                      ('dc', 'mop', 26929, 41166)):
            # The service partition leaves no room for this loose chair;
            # the opposite chapter cut omits the mop's raised shop floor.
            counts['cropped_furniture'] += 1
            continue
        if delta:
            for o in _centered(boxes, p):
                _move(o, *delta)
            if lamp:
                _light(s, lamp, delta)
            _shift(p, *delta)
            counts['verge_refit'] += 1
        keep.append(p)
    s.props[:] = keep


def _arena_stop(s, boxes, counts):
    """The stop straddled a raised plaza edge. Use one level stretch of
    sidewalk for both chapters, including the bench, pane and canopy feet.
    """
    if s.chapter not in (1, 2):
        return
    X, Y = s.campus_origin
    x, y = 44239-X, 21689-Y
    group = 'public_furniture'
    props = [p for p in s.props if p['_group'] == group
             and p['kind'] in ('shuttle', 'opencase', 'papers')
             and hypot(p['origin'][0]-x, p['origin'][1]-y) < 112]
    if not any(p['kind'] == 'shuttle' and tuple(p['origin']) == (x,y,5) for p in props):
        return
    hulls = [o for o in boxes[group] if not o.owner and hasattr(o, 'quad')
             and o.b[5] in (26, 108, 113) and all(m == HIDE for m in o.mats)
             and hypot((o.b[0]+o.b[3])/2-x, (o.b[1]+o.b[4])/2-y) < 112]
    panes = [i for i,(g,_,q,m) in enumerate(s.surfaces) if g == group
             and m == 'scare_rd_panes' and hypot(q[0][0]-x,q[0][1]-y) < 112]
    if len(hulls) != 4 or len(panes) != 1:
        return
    delta = (-102, -99, 0)
    for p in props:
        _shift(p, *delta)
    for o in hulls:
        _move(o, *delta)
    _light(s, (x,y), delta)
    i = panes[0]
    g,t,q,m = s.surfaces[i]
    pane = tuple((a+delta[0], b+delta[1], z) for a,b,z in q)
    s.surfaces[i] = g,t,pane,m
    if i < len(getattr(s, 'geometry', ())) and s.geometry[i] == (q,m):
        s.geometry[i] = pane,m
    counts['arena_stop'] += 1


def _cut_fit(s, boxes, counts):
    """Keep each surveyed assembly together where the chapter cut crosses it.

    The same car is clear on the next map. Test the low fence footprint
    before and after the move, using the actual angled brush, not its AABB.
    """
    if s.chapter == 4:
        # Leave a shoulder between the sedan and the hedge in the longer
        # cut. Move the three collision prisms and both models together.
        ox,oy=s.campus_origin
        x,y=36333-ox,20761-oy
        for p in s.props:
            if (p['_group']=='traffic' and p['kind'] in ('car','glass')
                    and tuple(p['origin'])==(x,y,2)):
                _shift(p,48)
                counts['parking']+=1
        for o in boxes['traffic']:
            l,b,z,r,t,h=o.b
            if z==2 and l>=x-46 and r<=x+46 and b>=y-110 and t<=y+114:
                _move(o,48,0)
    if s.chapter == 11:
        # In the continuous G / Xinyuan cut the barrier ends inside the
        # cabinet. Shift the cabinet and its solid together into the room.
        for p in s.props:
            if p['_group']=='g' and p['kind']=='filegroup' and tuple(p['origin'][:2])==(-3936,-10012):
                for o in _centered(boxes,p):
                    _move(o,56,0)
                _shift(p,56)
                counts['cabinet']+=1
    if s.chapter not in (1, 8, 9):
        return
    X, Y = s.campus_origin
    props = {(p['_group'], p['kind'], p['origin'][0]+X, p['origin'][1]+Y): p
             for p in s.props if p['kind'] in ('lamp', 'car', 'glass', 'opencase', 'papers')}
    cuts = [geo.Polygon(o.quad) if hasattr(o, 'quad') else geo.box(l,b,r,t)
            for group in ('closures', 'detour') for o in boxes[group]
            for l,b,z,r,t,h in (o.b,) if z < 55 and h > 0]

    def clear_after(p, bounds, delta):
        x, y, _ = p['origin']
        l,b,r,t = bounds
        dx,dy,_ = delta
        before = geo.box(x+l, y+b, x+r, y+t)
        after = geo.box(x+l+dx, y+b+dy, x+r+dx, y+t+dy)
        return (any(before.intersects(c) for c in cuts) and
                all(after.distance(c) >= 8 for c in cuts))

    # Seat the east gate post on the raised walk. The plaza post moves
    # along its own granite edge. The lamp head is 97 HU off the pivot.
    for site, delta, head in (
            (('east_gate', 'lamp', 46272, 27360), (0, 36, 3), (0, -97)),
            (('ceremony', 'lamp', 22800, 28445), (-60, 28, 0), (-97, 0))):
        p = props.get(site)
        if p and clear_after(p, (-10, -10, 10, 10), delta):
            x, y, _ = p['origin']
            for o in _centered(boxes, p):
                _move(o, *delta)
            _light(s, (x+head[0], y+head[1]), delta)
            _shift(p, *delta)
            counts['verge_refit'] += 1

    # Open suitcase and its loose papers share one length of pavement.
    case = props.get(('public_furniture', 'opencase', 21056, 19863))
    paper = props.get(('public_furniture', 'papers', 21055, 19899))
    delta = (8, -60, 0)
    if case and paper and clear_after(case, (-28, -25, 28, 51), delta):
        _shift(case, *delta)
        _shift(paper, *delta)
        counts['verge_refit'] += 2

    car = props.get(('traffic', 'car', 36621, 32295))
    glass = props.get(('traffic', 'glass', 36621, 32295))
    delta = (-24, 76, 0)
    if car and glass and clear_after(car, (-121, -52, 111, 55), delta):
        x, y, z = car['origin']
        parts = [o for o in boxes['traffic'] if not o.owner and o.b[2] == z
                 and o.b in ((x-117,y-48,z,x+41,y+47,z+76),
                             (x+39,y-45,z,x+109,y+47,z+51))
                 and all(m == HIDE for m in o.mats)]
        if len(parts) == 2:
            for o in parts:
                _move(o, *delta)
            _shift(car, *delta)
            _shift(glass, *delta)
            counts['parking'] += 2


def install(s):
    # These absolute turns are safe on a previously fitted chapter too.
    # Keep the long outer branches clear of the north facade of G.
    X, Y = s.campus_origin
    crowns = 0
    for p in s.props:
        if p['_group'] != 'shared_lawns' or p['kind'] != 'cherry':
            continue
        x, y, _ = p['origin']
        if y+Y == 30643 and x+X in (42384, 43680):
            p['yaw'] = 76 if x+X == 42384 else 323
            crowns += 1
    boxes = defaultdict(list)
    for o in s.boxes:
        boxes[o.group].append(o)
    counts = Counter(getattr(s, 'model_report', {}))
    counts['turned_crown'] = crowns
    if not hasattr(s, 'model_report'):
        _seating(s, boxes, counts)
        _street(s, boxes, counts)
        _shop(s, boxes, counts)
        _pivots(s, boxes, counts)
        _far_props(s, boxes, counts)
        _verges(s, boxes, counts)
    _arena_stop(s, boxes, counts)
    _cut_fit(s, boxes, counts)
    s.model_report = dict(counts)
    return s.model_report


def supplies(s):
    """Only loose accents on the pad. Never move the table or spawn items."""
    if hasattr(s, 'model_supply_count'):
        return s.model_supply_count
    count = 0
    for p in s.props:
        if p['_group'] != 'resupply':
            continue
        if p['model'].endswith('/plasticcrate01a.mdl'):
            _shift(p, dz=-4.45)
        elif p['model'].endswith('/chair_stool01a.mdl'):
            _shift(p, dz=-2.15)
        else:
            continue
        count += 1
    s.model_supply_count = count
    return count
