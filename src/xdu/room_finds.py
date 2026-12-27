"""One optional native pickup in each selected room or spectator bay."""
from math import dist

from source import collision_brush
from .resupply import _Frame
from .shelter import MELEE, REST


# Relative to the playable core. Z is the physical support height.
# Leave the smaller render-only student desktops alone.
# (building, X offset, Y offset, top, half-width, half-depth, item, yaw).
# Tool yaw is handled by the same table-aligned helper as the outdoor kits.
_DESKS = {
    # Exhibition reception and the second-floor office with file boxes.
    1: (('history', 9, -16, 38, 7, 6, 'pain_pills', 55),
        ('admin', -852, -250, 186, 11, 10, 'pistol', 180)),
    # The optional south stand by the water cooler, then the dry end of
    # the pool's west office counter. Neither is in the central aisle.
    2: (('sport', -105, -672, 160, 17, 9, 'tonfa', 270),
        ('swim', -1365, 364, 46, 10, 10, 'adrenaline', 137)),
    # South lounge, at the unoccupied end of the long meeting table.
    3: (('hall', 799, -467, 34, 19, 6, 'crowbar', None),),
    # The corner of the visitors' table nearest the door, clear of the phone.
    4: (('community', 462, 311, 34, 11, 10, 'adrenaline', 22),),
    # Theatre control desk between the first two terminals.
    6: (('act', 729, 536, 44, 14, 10, 'vomitjar', 92),),
    # A's northwest lectern and C's printer bench, both off the cross halls.
    7: (('a', -268, 429, 55, 7, 7, 'pain_pills', 188),
        ('c', -269, 427, 43, 15, 11, 'pipe_bomb', 278)),
    # D's second-floor side table, accessible before the timed run.
    9: (('d', -92, -381, 237, 13, 10, 'pain_pills', 308),),
    # Xinyuan 111, north end of the lectern away from the microphone.
    10: (('xy1', -201, -443, 58, 12, 10, 'vomitjar', 93),),
    # Zhuyuan's ground-floor common room, the upstairs deli in the old
    # complex, and the south pair of folding tables in Haitang's gallery.
    12: (('zy', -493, 323, 34, 13, 10, 'adrenaline', 44),),
    13: (('dc', -487, 678, 251, 11, 8, 'frying_pan', None),),
    14: (('hc', 8, 30, 236, 8, 12, 'molotov', 182),),
}

# For these two stations the BSP collision alone is invisible. Anchor to
# the specific static prop as well, so a missing model or a mirrored room
# won't leave a floating pickup. The surveyed coordinates are world HU.
_TABLES = {
    'history': ('models/props_office/desk_01.mdl', 40765, 29504, 6),
    'hc': ('models/props_interiors/table_folding.mdl', 14021, 45452, 206),
}


def _anchor(s, key):
    if key not in _TABLES:
        return s.cores[key][:2] if key in s.cores else None
    model, X, Y, z = _TABLES[key]
    x, y = X-s.campus_origin[0], Y-s.campus_origin[1]
    if any(p['model'] == model and tuple(p['origin']) == (x, y, z)
           and p['yaw'] == 0 and p.get('scale', 1) == 1 for p in s.props):
        return x, y


def _fits(s, x, y, z, a, b):
    """Do not strand a pickup if a later cut omits or replaces the table."""
    supported = False
    for o in s.boxes:
        l, d, low, r, t, high = o.b
        if r <= x-a or l >= x+a or t <= y-b or d >= y+b:
            continue
        if low < z+16 and high > z:
            return False
        if (high == z and l <= x-a and x+a <= r and d <= y-b and y+b <= t
                and not o.owner and not hasattr(o, 'quad') and collision_brush(o)):
            supported = True
    if not supported:
        return False
    for e in s.entities:
        if e['classname'].startswith('weapon_') and dist(
                (x, y, z), tuple(map(float, e['origin'].split()))) < 160:
            return False
    return True


def _place(f, item, angle):
    # One pistol, not the four uses of a safe-room rack. Compensate for
    # the offset grips to keep both native models within the tested area.
    if item == 'pistol':
        f.s.ent('weapon_pistol_spawn', *f.pt(5, 0, REST[item]),
                spawnflags=2, solid=6, count=1, angles=f'0 {angle} 90')
        f.items.append(item)
    elif item == 'tonfa':
        f.s.ent('weapon_melee_spawn', *f.pt(9, 0, MELEE[item]),
                melee_weapon=item, spawnflags=2, solid=6, count=1,
                angles=f'0 {angle} 90')
        f.items.append(item)
    elif angle is None:
        f.tool(item, 0, 0, 0)
    else:
        f.item(item, 0, 0, 0, angle)


def install(s):
    """Call after doors and furnishings. No scripted reward or extra markers."""
    if s.chapter not in _DESKS or not hasattr(s, 'stores') or hasattr(s, 'room_finds'):
        return
    old = s.group, s.tier
    try:
        s.group, s.tier = 'room_finds', 0
        s.room_finds = {}
        along = [0]
        for a, b in zip(s.course, s.course[1:]):
            along.append(along[-1] + dist(a, b))
        for key, dx, dy, z, w, d, item, angle in _DESKS[s.chapter]:
            anchor = _anchor(s, key)
            if anchor is None:
                continue
            X, Y = anchor
            x, y = X+dx, Y+dy
            if not _fits(s, x, y, z, w, d):
                continue
            f = _Frame(s, x, y, z, 0)
            _place(f, item, angle)
            i = min(range(len(along)), key=lambda j: dist(s.course[j], (x, y, z)))
            f.store('interior', along[i])
            s.stores[-1]['discovery'] = True
            s.room_finds[key] = s.stores[-1]
        s.stores.sort(key=lambda q: q['along'])
    finally:
        s.group, s.tier = old
