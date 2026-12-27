"""Single native pickups in open, stationary cargo beds. No map markers."""
from math import cos, dist, radians, sin

from shapely import Polygon, box

from source import HIDE, collision_brush, vec
from .planar import shaped
from .resupply import _Frame
from .traffic import CARS, VEHICLE, frame


# Campus HU, not cut coordinates. Only these particular cars have a checked
# approach from the road. Do not place anything in the sealed delivery vans.
_PARKED = {
    4: ((22352, 5549, 'pickup', 'pistol', 1),
        (19122, 4476, 'rescue', 'pain_pills', 1)),
    9: ((32757, 32216, 'pickup', 'pipe_bomb', -1),),
    11: ((44081, 44755, 'rescue', 'adrenaline', -1),),
}
_BODIES = {VEHICLE+CARS[k].name+'.mdl': k for k in ('pickup', 'rescue')}
# Resting pivots above the supporting surface, roll and local yaw.
# Use the mounted world model's studio hull, not the pistol bind pose.
_REST = {'pistol': (.94, 90, 90), 'pipe_bomb': (1.82, 90, 0),
         'pain_pills': (.32, 0, 0), 'adrenaline': (.51, 0, 0)}


def register(s, prop, item, side=1):
    """Queue a car body dict in cut coordinates before install(s).

    The car must have traffic.body geometry and room to stand behind the
    open tail. Side +1 is the driver's left looking through the windscreen.
    """
    if prop['model'] not in _BODIES or item not in _REST or side not in (-1, 1):
        raise ValueError((prop['model'], item, side))
    if hasattr(s, 'vehicle_finds'):
        raise ValueError('register vehicles before vehicle_finds.install')
    if not hasattr(s, '_vehicle_requests'):
        s._vehicle_requests = {}
    s._vehicle_requests[tuple(prop['origin'])] = (prop['model'], item, side)


def _footprint(o):
    if hasattr(o, 'quad'):
        return Polygon(o.quad)
    l, b, _, r, t, _ = o.b
    return box(l, b, r, t)


def _rear(s, car, kind, heading, u, v):
    """Verify the original rear prism and keep the reach from behind clear."""
    x, y, z = car['origin']
    a, b, w, top = CARS[kind].pieces[0]
    wanted = Polygon(frame(x, y, heading, a, b, -w, w))
    reach = Polygon(frame(x, y, heading, -195, u+6, v-14, v+14))
    X, Y = frame(x, y, heading, -195, 0, v, v+1)[0]
    stand = box(X-16, Y-16, X+16, Y+16)
    rear = None
    for o in s.boxes:
        l, d, h, r, t, H = o.b
        if (H <= z+9 or h >= z+80 or r < x-225 or l > x+225 or
                t < y-225 or d > y+225 or not collision_brush(o)):
            continue
        shape = _footprint(o)
        if (h == z and H == z+top and not o.owner and set(o.mats) == {HIDE}
                and shape.hausdorff_distance(wanted) < .15):
            if rear is not None:
                return None
            rear = o
        elif shape.intersects(stand) or (H > z+36 and shape.intersects(reach)):
            return None
    return rear


def _place(s, car, item, side):
    kind = _BODIES[car['model']]
    if car.get('scale', 1) != 1 or car.get('_alarm_slot'):
        return
    x, y, z = car['origin']
    heading = (car['yaw']+CARS[kind].axis) % 360
    # The pickup's lowered tailgate ends at a hinge near -141. Place the
    # find on the raised floor ribs inside it. The ambulance has a step at
    # -166 and an open cabin floor from -147, not a shelf on the bumper.
    u, height = (-132, 40.875) if kind == 'pickup' else (-140, 37.5)
    v = 10*side
    c, d = cos(radians(heading)), sin(radians(heading))
    pos = (x+c*u-d*v, y+d*u+c*v, z+height)
    if any(e['classname'].startswith('weapon_') and
           dist(pos, tuple(map(float, e['origin'].split()))) < 160 for e in s.entities):
        return
    rear = _rear(s, car, kind, heading, u, v)
    if rear is None:
        return

    if kind == 'pickup':
        # Open only the centre of the aft part. Keep the existing plan
        # footprint and the original cover over the sides and forward bed.
        # These invisible strips are pieces of the vehicle collision hull.
        # Preserve its owner so they are handled with the matching body.
        rear.b = (*rear.b[:5], z+height)
        for bounds in ((-164, -45, -48, -32), (-164, -45, 32, 48),
                       (-112, -45, -32, 32)):
            ledge = shaped(s, frame(x, y, heading, *bounds), z+40, z+51)
            ledge.group = rear.group
    else:
        # Only the inside lip needs raising, never the step or the panels.
        lip = shaped(s, frame(x, y, heading, -146, -132, -32, 32), z+35, z+38)
        lip.group = rear.group
        lip.b = (*lip.b[:5], z+height)

    dz, roll, angle = _REST[item]
    s.ent('weapon_'+item+'_spawn', pos[0], pos[1], pos[2]+dz,
          spawnflags=2, solid=6, count=1, angles=vec((0, (heading+angle)%360, roll)))
    f = _Frame(s, *pos, 0)
    f.items.append(item)
    f.yaw = heading
    j = min(range(len(s.course)), key=lambda n: dist(pos, s.course[n]))
    f.store('vehicle', sum(dist(a, b) for a, b in zip(s.course[:j], s.course[1:j+1])))
    s.stores[-1]['discovery'] = True
    s.vehicle_finds[tuple(car['origin'])] = s.stores[-1]


def install(s):
    """After doors and room pickups. Missing or reblocked cars are skipped."""
    if not hasattr(s, 'stores') or hasattr(s, 'vehicle_finds'):
        return
    s.vehicle_finds = {}
    requests = getattr(s, '_vehicle_requests', {})
    old = s.group, s.tier
    try:
        s.group, s.tier = 'vehicle_finds', 0
        for car in s.props:
            kind = _BODIES.get(car['model'])
            if not kind or car['kind'] != 'car':
                continue
            origin = tuple(car['origin'])
            if origin in requests:
                model, item, side = requests[origin]
                if model == car['model']:
                    _place(s, car, item, side)
                continue
            for X, Y, body, item, side in _PARKED.get(s.chapter, ()):
                if (kind == body and origin[0]+s.campus_origin[0] == X
                        and origin[1]+s.campus_origin[1] == Y):
                    _place(s, car, item, side)
        if s.vehicle_finds:
            s.stores.sort(key=lambda q: q['along'])
    finally:
        s.group, s.tier = old
