"""Seat the two garden fences against the walls at the Xinyuan checkpoint.

Runs after barrier_details so the original park infill, added metalwork,
stone foot and player hulls stop at the same plane in both chapter cuts.
The gate, the adjacent sports enclosures and all public paths are untouched.
"""
from math import floor, ceil

from .sector import clip


def _outside(poly, room, bounds):
    """Clip an end to the wall it meets, preserving the section's winding."""
    l, b, r, t = room
    x = [p[0] for p in poly]
    y = [p[1] for p in poly]
    a, c, A, C = min(x), min(y), max(x), max(y)
    if a >= r or A <= l or c >= t or C <= b:
        return poly
    # Here each affected piece meets one wall or lies entirely inside.
    # Keep this explicit: a through segment would require two outside cuts.
    L, B, R, T = bounds
    cuts = [region for use,region in (
        (a < l,(L,B,l,T)), (A > r,(r,B,R,T)),
        (c < b,(L,B,R,b)), (C > t,(L,t,R,T))) if use]
    if not cuts:
        return ()
    if len(cuts) != 1:
        raise ValueError(('Xinyuan fence crosses multiple checkpoint walls',poly))
    return tuple(dict.fromkeys(clip(poly,cuts[0])))


def _east_portal(s):
    """Open the north reveal of Xinyuan II by 2 HU, including both trims.

    The rail checkpoint is 32 HU north of the east portal centre. A 62 HU
    half-opening left 30 HU to the north jamb. The full NAV cell crossing
    the checkpoint axis needs 14 HU plus the normal 18 HU hull allowance.
    Keep the south jamb fixed and extend the matching header to the north.
    """
    x,y,w,_ = s.cores['xy2']
    x += w//2
    north = y+62
    for o in s.boxes:
        if o.group != 'xy2':
            continue
        a,b,z,A,B,h = o.b
        if (a,A) not in ((x-10,x+10),(x-14,x-10),(x+10,x+14)):
            continue
        if b == north and z <= 6:                  # masonry and jamb returns
            o.b = a,b+2,z,A,B+2 if B == north+7 else B,h
        elif z == 115 and B in (north,north+7):    # lintel and two face strips
            o.b = a,b,z,A,B+2,h


def install(s):
    room = s.rooms.get(10)
    if not room:
        return
    if s.chapter == 10 and room.get('host') != 'xy2':
        _east_portal(s)
    # The end walls step back 3 HU above the plinth. Leave the cut ends
    # embedded by 2 HU in the upper masonry, clear of the inside lining.
    l,b,r,t = room['bounds']
    inset = (l+5,b+5,r-5,t-5)
    keep = []
    for o in s.boxes:
        if o.group == 'garden_edge':
            a,c,z,A,C,h = o.b
            q = getattr(o,'quad',((a,c),(A,c),(A,C),(a,C)))
            cut = _outside(q,inset,s.bounds)
            if not cut:
                continue
            if cut is not q:
                if len(cut) != 4:
                    raise ValueError(('Xinyuan garden section',cut))
                cut = tuple((round(x*16)/16,round(y*16)/16) for x,y in cut)
                x,y = zip(*cut)
                o.b = floor(min(x)),floor(min(y)),z,ceil(max(x)),ceil(max(y)),h
                if hasattr(o,'quad'):
                    o.quad = cut
        keep.append(o)
    s.boxes[:] = keep
    panels = []
    for row in s.surfaces:
        group,tier,pts,mat = row
        if group in ('garden_edge','barrier_profile'):
            pts = _outside(pts,inset,s.bounds)
            if len(pts) < 3:
                continue
            row = group,tier,pts,mat
        panels.append(row)
    s.surfaces[:] = panels
