"""Walk-out drying balconies at the east end of occupied dormitory suites.

The projecting slab and the specific floors are gameplay approximations.
Keep each residential stairwell on its own original NAV rectangle.
"""
from navmesh import CELL, MARGIN
from source import mat


_SUITES = {
    'zy': ('竹园2号楼', (3,)),
    'ht': ('海棠18号楼', (4, 5)),
    'dx': ('丁香14号楼', (3, 4, 5)),
}


def _landing(s, floor, y):
    # Match the last occupied grid line in navmesh._tile exactly. A second
    # rectangle at this elevation then shares an edge with the bedroom, with
    # neither a margin-width gap nor walkable air outside the neighbouring bays.
    l, _, x, _ = floor['bounds']
    z = floor['z']
    seam = l + MARGIN + ((x-l-2*MARGIN)//CELL)*CELL
    s.upper.append(dict(bounds=(seam-MARGIN, y-120, x+128, y+120), z=z, stairs=[]))


def _deck(s, floor, y, level):
    x, z = floor['bounds'][2], floor['z']
    bay = {o.b: o for o in s.boxes
           if x-76 <= o.b[0] <= x and y-125 <= o.b[1] <= y+100
           and z < o.b[5] <= z+160}
    sill = next(o for o in bay.values() if o.b[0:2] == (x, y-120)
                and o.b[3:] == (x+16, y+120, z+46))
    sash = bay[x, y-120, z+46, x+1, y+120, z+142]
    assert any(m.startswith('xdu/scare_casement_') for m in sash.mats)
    radiator = next(o for o in bay.values() if mat('radiator') in o.mats)
    pole = next(o for o in bay.values() if o.b[1:3] == (y-88, z+149))
    cloth = next(o for o in bay.values() if o.b[1:3] == (y+80, z+90))
    sheet = next(o for o in bay.values() if o.b[1:3] == (y+24, z+107))

    # On upper bays the sill is also the lintel for the level below.
    if sill.b[2] < z:
        sill.b = (*sill.b[:5], z-14)
    else:
        s.boxes.remove(sill)
    s.open_windows -= 1
    s.box(x, y-120, z-14, x+128, y+120, z, 'stone', sides={5:'tile'})
    for side in (-1, 1):
        v = y+side*112
        s.box(x, v-8, z, x+128, v+8, z+54, 'brick', sides={5:'stone'})
    s.box(x+116, y-104, z, x+128, y+104, z+29, 'stone')
    # The high handrail itself must collide, even though thin trim normally
    # gets stripped from the Source collision hull.
    s.box(x+118, y-104, z+49, x+126, y+104, z+54, 'iron', structural=True)
    s.box(x+120, y-2, z+29, x+124, y+2, z+49, 'iron')
    for post, side in ((sash, -1), (radiator, 1)):
        v = y+side*101
        post.b = (x+119, v-3, z+54, x+125, v+3, z+125)
        post.mode, post.mats = 'tile', [mat('iron')]*6
        post.structural = False
    # Rehang the original bedroom laundry on a rail supported at both ends.
    pole.b = (x+119, y-104, z+125, x+125, y+104, z+130)
    sign = -1 if level%2 else 1
    for fabric, offset, half, hem in ((cloth, 68, 24, 68), (sheet, 11, 20, 84)):
        v = y + sign*offset
        fabric.b = (x+116, v-half, z+hem, x+122, v+half, z+126)
    s.prop('mug', 'models/props/cs_office/coffee_mug.mdl', x+51, y-sign*112, z+54, 21*level)
    s.prop('flask', 'models/props_interiors/waterbottle.mdl', x+77, y-sign*112, z+54, -17*level)
    _landing(s, floor, y)


def fit(s):
    """Run after contours and interior dressing, before exporting the scene."""
    if hasattr(s, 'drying_decks'):
        return
    s.drying_decks = []
    for key, cx, y, w, _ in s.buildings:
        if key not in _SUITES:
            continue
        label, levels = _SUITES[key]
        x = cx+w//2-16
        for level in levels:
            z = 206+(level-2)*208
            floor = next(f for f in s.upper if f['z']==z and f['bounds'][2]==x
                         and f['bounds'][1] < y < f['bounds'][3])
            _deck(s, floor, y, level)
            title = f'{label} {level}F · 晾晒阳台'
            s.drying_decks.append((title, x+62, y, z))
            s.waypoints.append(s.drying_decks[-1])
            if level == levels[0]:
                s.points.append((title, x-154, y-35, 8, z))
