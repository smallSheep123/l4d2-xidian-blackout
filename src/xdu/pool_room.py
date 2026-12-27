"""Zhongnan's south changing bay, shared by chapters 2 and 3.

Use the south wall as the datum. The survey gives a broad changing aisle,
not an individual room plan. The service room, fixtures and hatches are a
campaign interpretation. Both doors open on the apron before the bridge.
"""
from copy import copy

from source import mat


def install(s, r):
    """Replace one bay in the playable hall and the same bay in its shell."""
    from .porches import _cut

    x, _ = r['center']
    l, b, u, t = r['bounds']
    assert r['yaw'] == 0 and (u-l, t-b) == (448, 328)
    assert (x+s.campus_origin[0], b+s.campus_origin[1]) == (43800, 11472)
    slot = (l, b-4, -1, u, t, 160)
    r.update(host='swim', arcade=slot)

    # Local coordinates use X = middle of the bay and Y = south wall.
    def local(a, d, z, A, D, h):
        return a-x, d-b, z, A-x, D-b, h

    # Re-use the real locker bank, both benches, their common collision
    # hull and the ceiling strip. The benches stand a little closer to the
    # lockers now so the cross-aisle remains clear to the pool exit.
    move = {
        (-126, 26, 5, 176, 64, 98): 302,
        (-93, 136, 5, 163, 150, 26): 272,
        (-5, 244, 186, 55, 262, 190): 182,
        (-2, 247, 184, 52, 259, 186): 182,
    }
    obsolete = {
        (-126, 380, 4, 176, 394, 187),  # former aisle screen
        (209, 32, 5, 223, 201, 179),    # eastern partition and header
        (208, 25, 179, 224, 213, 190),
    }
    # Keep the plinth only where it is exposed. The shell in chapter 3
    # is solid on all three inner sides, and the pumped courtyard in 2
    # ends on the middle pier of the south wall.
    active = s.chapter == 2
    skirting = {
        (-226, 16, -224, 312): [(-226, 24, -224, 312)] if active else [],
        (224, 16, 226, 312): [(224, 24, 226, 312)] if active else [],
        (-224, 328, 224, 330): [(-224, 328, -188, 330), (-164, 328, -126, 330),
                               (176, 328, 224, 330)] if active else [],
    }
    if active:
        skirting[-55, -2, 55, 0] = [(-55, -2, -12, 0), (12, -2, 55, 0)]
    kept = []
    for o in s.boxes:
        if o.group == r['name'] and not o.structural and o.b[2::3] == (6, 24):
            a, d, _, A, D, _ = local(*o.b)
            spans = skirting.get((a, d, A, D))
            if spans is not None:
                for m, n, M, N in spans:
                    block = copy(o)
                    block.b = (x+m, b+n, 6, x+M, b+N, 24)
                    kept.append(block)
                continue
        if o.group != 'swim' or o.owner:
            kept.append(o)
            continue
        q = local(*o.b)
        if q in obsolete:
            continue
        if q in move:
            shift = move[q]
            a, d, z, A, D, h = o.b
            o.b = (a, d+shift, z, A, D+shift, h)
            kept.append(o)
            continue
        if q == (-188, 206, 5, -164, 412, 191):
            o.b = (x-188, t, 5, x-164, b+412, 191)
            kept.append(o)
            continue
        # Leave the lintel, swimming gallery and both lowered basins intact.
        # Only rectilinear ground-floor masonry, sill and tile are cut. The
        # inactive map also contains one monolithic facade behind this wall.
        parts = list(_cut(o.b, slot))
        if parts == [o.b]:
            kept.append(o)
            continue
        assert not hasattr(o, 'quad'), ('unexpected pool bay', q)
        for bounds in parts:
            block = copy(o)
            block.b = bounds
            block.mats = list(o.mats)
            for j, face in enumerate((0, 2, 4, 1, 3, 5)):
                if bounds[j] != o.b[j]:
                    block.mats[face] = mat('ceiling' if j == 2 else 'wr_zinc')
            kept.append(block)
    s.boxes[:] = kept
    for obj in s.props:
        if obj.get('_group') != 'swim':
            continue
        a, d, z = obj['origin']
        if obj['kind'] == 'bench' and a-x in (-31, 101) and d-b == 143:
            obj['origin'] = [a, d+272, z]
        if obj['kind'] == 'litter' and (a-x, d-b) == (63, 341):
            obj['origin'] = [x+201, b+362, z]
    for j, (a, d, z, colour, radius) in enumerate(s.pools):
        if (a-x, d-b, z) == (25, 253, 167):
            s.pools[j] = (a, d+182, z, colour, radius)

    # The active hall has 190-HU headroom. Make the stepped concrete beam
    # over the new enclosure meet the underside of the gallery. On the
    # reverse map, its old solid block already starts at depth 29.
    old = s.group, s.tier
    try:
        s.group, s.tier = 'xd_porch_2', 0
        s.box(l, b+24, 160, u, b+25, 178, 'so_pier', structural=True)
        s.box(l, b+25, 160, u, t if s.chapter == 2 else b+29, 190,
              'wr_zinc', structural=True)
    finally:
        s.group, s.tier = old


def apron(s):
    """Complete the pump court on the approach side of the live shutter.

    A return to the pier between the two south doors keeps the outer road
    from bypassing the closed grate. Both doors have their full apron.
    """
    if s.chapter not in (2,3):
        return
    room = s.rooms[2]
    x, y = room['center'][0], room['bounds'][1]
    old = s.group, s.tier
    s.group, s.tier = 'gate_post', 0

    def mass(l, b, z, r, t, h, key, solid=False, face=None):
        q = s.box(x+l, y+b, z, x+r, y+t, h, key, structural=solid,
                  sides=face, mode='fit' if face else 'tile')
        if not solid:
            q.full = q.visual_only = True
            q.scale_lip = False

    try:
        if s.chapter==3:
            # The same wall separates the two door aprons after loading.
            # Its outer side leads down to the westbound public pavement.
            # The cabinet and grating on the inward face are still in map 2.
            mass(-778,-400,0,14,-349,158,'lv_limestone',True)
            mass(-783,-404,158,19,-324,169,'wr_zinc')
            mass(-778,-406,2,14,-400,24,'stone')
            mass(-12,-349,0,12,0,57,'lv_limestone',True)
            mass(-10,-349,57,10,0,153,'so_pier',True,{1:'sh_privacy'})
            mass(-15,-349,153,15,0,158,'wr_zinc')
            for b in (-327,-249,-175,-101,-29):
                mass(10,b,57,13,b+5,153,'iron')
            mass(23,-596,0,176,-6,4,'so_walk',True)
            s.boxes[-1].pave=True
            s.props[:]=[p for p in s.props if not (p.get('_group')=='grove'
                and p['kind']=='understory' and x-810<p['origin'][0]<x+183
                and y-609<p['origin'][1]<y)]
            return
        # The blind equipment cabinet starts at the original grate. Carry
        # the same sill and rain flashing round the bend, under the eaves.
        mass(-344, -400, 0, 14, -349, 158, 'lv_limestone', True)
        mass(-344, -404, 158, 19, -324, 169, 'wr_zinc')
        mass(-344, -349, 0, -12, -342, 24, 'stone')
        for a in (-301, -171):
            mass(a, -349, 41, a+98, -344, 125, 'iron', face={3:'ed_louvre'})
            mass(a-4, -344, 36, a+102, -338, 41, 'silver')
            for u in (a+2, a+94):
                mass(u, -344, 41, u+3, -341, 124, 'wc_metal')

        # A low masonry upstand, four recessed privacy panels, solid end
        # jambs. The north end lands on the wall between the thresholds.
        mass(-12, -349, 0, 12, 0, 51, 'lv_limestone', True)
        mass(-15, -349, 51, 15, 0, 57, 'stone', True)
        mass(-12, -349, 57, 12, -322, 153, 'so_pier', True)
        mass(-12, -29, 57, 12, 0, 153, 'so_pier', True)
        mass(-12, -322, 138, 12, -29, 153, 'so_pier', True)
        mass(-15, -349, 153, 15, 0, 158, 'wr_zinc')
        for a in (-322, -248, -174, -100):
            mass(-10, a, 57, 10, a+6, 138, 'wc_metal', True)
            mass(-3, a+6, 57, 3, min(a+74,-29), 138, 'iron', True,
                 {0:'sh_privacy', 1:'sh_privacy'})
    finally:
        s.group, s.tier = old
