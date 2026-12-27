"""Local joins for occupied living-area cores, before route generation.

All dimensions are in the translated chapter frame. In particular the open
galleries have already replaced their old window masks at this point. Work
from the surviving masks and the actual edges of the projecting slabs.
"""
from source import HIDE
from .firstinterior import _joints, _wall, _solid, _casement


_CHAPTERS = (4, 5, 11, 12, 13, 14)
_DORMS = ('dx','ht','zy')


def _heads(o):
    l,b,z,r,t,h = o.b
    if (h in (138,184) and z >= 110 and
            min(r-l,t-b) >= 10 and max(r-l,t-b) >= 78 and
            set(o.mats) == {'xdu/iron'}):
        _solid(o)


def _shops(o, x, y):
    l,b,z,r,t,h = o.b
    # End the three kitchen partitions at the old load-bearing piers.
    # The fourth room in each mall has no such divider.
    if (z,h,r-l,t-b)==(6,176,334,16) and 'xdu/backkitchen' in o.mats:
        if r==x-157:
            o.b = l,b,z,x-152,t,h
        if l==x+157:
            o.b = x+152,b,z,r,t,h
    # The long side walls were one HU shorter than the floor at both ends.
    # Preserve the deliberately wider bypass on the parcel side.
    if (r-l,t-b,z,h)==(16,872,6,184) and 'xdu/inside' in o.mats:
        if b==y-1458:
            o.b = l,b-1,z,r,t,h
        if t==y+1458:
            o.b = l,b,z,r,t+1,h


def _canteen(s, o, x, y):
    l,b,z,r,t,h = o.b
    if (z,h)==(6,178) and 'xdu/backkitchen' in o.mats:
        # Join each serving run to the wall behind its splashback.
        if o.group=='dxc' and b==y-1200:
            o.b = l,b-28,z,r,t,h
        elif o.group=='hc' and b==y-1713:
            o.b = l,b-19,z,r,t,h
        elif o.group=='zcant' and t==y+901:
            o.b = l,b,z,r,t+15,h
    if (z,h)==(206,372) and 'xdu/backkitchen' in o.mats:
        # Sheet cladding and its backing run to the rear masonry. The old
        # 6 HU visual sheet left up to 38 HU of walkable space behind it.
        if o.group=='hc' and l==x-441:
            o.b = x-453,b,z,r,t,h
            if t==y-14:
                _wall(s,'hc',(x-453,y-14,z,r,y+14,h),'silver')
        elif o.group=='dxc' and t==y+468:
            o.b = l,b,z,r,y+480,h
        elif o.group=='zcant' and t==y+471:
            o.b = l,b,z,r,y+509,h
        _solid(o)
    # At the east end of Haitang's cafeteria the stone blade extends 51 HU
    # south of its old support. Make the cladding solid and retire that hull.
    if o.group=='hc' and (l-x,b-y,z,r-l,t-b,h)==(1032,-1212,0,106,590,465):
        _solid(o)
    if o.group=='hc' and (l-x,b-y,z,r-l,t-b,h)==(1032,-1161,0,99,527,142) and set(o.mats)=={HIDE}:
        o.structural=False
        o.visual_only=True


def _projecting(s, group, x, y, z):
    """Three sides of one projecting balcony. Leave the room side open."""
    # The front rail is already structural up to 54 HU. These are narrower
    # than the parapet, clear of the mug/bottle and behind the hanging fabric.
    _wall(s,group,(x-5,y-104,z+81,x-1,y+104,z+86),'silver')
    for side in (-1,1):
        v = y+108*side
        for a in (x-126,x-7):
            _wall(s,group,(a,v-3,z+54,a+5,v+3,z+119),'iron')
        for low in (81,114):
            _wall(s,group,(x-126,v-3,z+low,x-2,v+3,z+low+5),'silver')
        # Join the outer corners of the two new returns to the existing rail.
        v = y+104*side
        _wall(s,group,(x-7,v-2,z+54,x-2,v+2,z+119),'iron')


def _barrier(s, o, x, y):
    """Reinforce the real east balcony edges, never the sleeping-room doors."""
    l,b,z,r,t,h = o.b
    if getattr(o,'part',None)=='@balconies' and (r-l,t-b,b-y,h-z)==(128,240,-120,11):
        _projecting(s,o.group,r,y,h)
    # The drying poles used to be visual only, including the top channel.
    if t-b==208 and b==y-104 and r-l==6 and h-z==2 and 'xdu/iron' in o.mats:
        if l==x+s.cores[o.group][2]//2+103:
            _solid(o)
    if o.group!='ht':
        return
    # Original glazed returns, on either side of the open balcony doorway.
    # The four-light frames are fitted from the balcony side. This leaves
    # the low drawers in the left room of 707 free, including their tops.
    if any(m.startswith('xdu/scare_lv_sash') for m in o.mats):
        for off in (63,125,187):
            _wall(s,'ht',(l+off-2,t,z,l+off+2,t+5,h),'iron')
        _wall(s,'ht',(l,t,h-19,r,t+5,h-15),'iron')
        _wall(s,'ht',(l,t,z+25,r,t+7,z+29),'silver')
    if getattr(o,'part',None)!='@haitang':
        return
    # The two masonry returns beside each pair of windows fell 1 or 11
    # HU short of the partition. Fit a jamb from floor to ceiling.
    if (b-y,t-y,h-z)==(1289,1301,53) and z in (310,466,934):
        for a,A in ((-467,-456),(15,16),(670,681)):
            if r-x==a or l-x==A:
                _wall(s,'ht',(x+a,b,z,x+A,t,z+140),'inside')
    if (r-l,b-y,t-y,h-z)==(667,1382,1397,43) and z in (310,466,934):
        # Tie the existing knee wall and head together. Leave the laundry
        # poles and clothes on the room side. A crouched hull cannot squeeze
        # through either gap between the horizontal rails.
        a,A = (x-1129,x-456) if l<x else (x+2,x+681)
        # Bring both horizontal components up to the side walls as well.
        o.b = a,b,z,A,t,h
        _wall(s,'ht',(a,b+6,z+88,A,t-2,z+96),'silver')
        for a in (l+2,l+164,l+328,l+492,r-9):
            _wall(s,'ht',(a,b+5,z+55,a+6,t-2,z+129),'iron')
    if (r-l,b-y,t-y,h-z)==(667,1382,1397,6) and z in (359,515,983):
        a,A = (x-1129,x-456) if l<x else (x+2,x+681)
        o.b = a,b,z,A,t,h
    if (l-x,r-x,t-y,b-y)==(714,730,479,401):
        # Close the existing 9 HU slit at the northeast corner of the
        # south wing. The lift portal, shaft, doors and buttons are south
        # of this joint. Keep every one of their bounds untouched.
        o.b = l,b,z,r,t+9,h


def _dorm(s,o,x,y,d):
    l,b,z,r,t,h = o.b
    if o.group=='dx' and (r-l,t-y,b-y)==(12,315,151) and z in (310,466,622):
        o.b = l,b,z,r,t+6,h
    if o.group=='zy' and 'xdu/sage' in o.mats:
        if (l-x,b-y,z,r-x,t-y)==(68,200,310,148,208):
            _solid(o)
        if (l-x,b-y,z,r-x,t-y)==(15,202,310,25,312):
            o.b = l,b,z,r,t+4,h
    # Narrow backsplash behind each lobby washer. No free-standing tile.
    if (r-l,t-b,z,h)==(138,7,154,258) and 'xdu/tile' in o.mats and t==y+d//2-192:
        o.b = l,b,z,r,t+3,h
    _barrier(s,o,x,y)


def _stair_returns(s, key):
    """A short pocket between the exterior stair cheek and a room wall."""
    x,y,w,d = s.cores[key]
    for o in tuple(s.boxes):
        l,b,z,r,t,h = o.b
        if (o.group!=key or getattr(o,'part',None)!=key or o.owner
                or (r-l,t-b,z)!=(108,14,0) or 'xdu/iron' not in o.mats):
            continue
        if not (b==y+130 or t==y-130):
            continue
        a,A = (y+110,b) if b>y else (t,y-110)
        for q in s.boxes:
            if q.group!=key or q.owner or 'xdu/inside' not in q.mats:
                continue
            L,B,Z,R,T,H = q.b
            if T-B!=14 or Z!=6 or not (T==a or B==A):
                continue
            left,right=max(l,L),min(r,R)
            if 0 < right-left <= 32:
                _wall(s,key,(left,a,Z,right,A,min(h,H)),'inside')
                break


def install(s):
    if s.chapter not in _CHAPTERS or getattr(s,'home_seams_fixed',False):
        return
    for key in s.cores:
        if key in (*_DORMS,'community','hospital','zcant'):
            _joints(s,key)
        if key in (*_DORMS,'zcant'):
            _stair_returns(s,key)
    for o in list(s.boxes):
        if o.owner or o.group not in s.cores:
            continue
        key = o.group
        x,y,w,d = s.cores[key]
        if getattr(o,'part',None)==key:
            _heads(o)
        if any(m.startswith('xdu/scare_casement_') for m in o.mats):
            _casement(s,o)
        if key in _DORMS:
            _dorm(s,o,x,y,d)
        elif key in ('zc','dc') and getattr(o,'part',None)==key:
            _shops(o,x,y)
        elif key in ('dxc','hc','zcant'):
            _canteen(s,o,x,y)
    s.home_seams_fixed=True
