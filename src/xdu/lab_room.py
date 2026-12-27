"""Transfer 10 uses the last bay of the ground-floor Xinyuan II corridor.

The west door is axial. The two adjacent teaching rooms keep their existing
doors and open towards that same corridor. On the following map the school
is a closed distant shell, so cut the same pocket out of its proxy wall.
"""
from copy import copy


def _teaching_bays(s, x, y):
    # Shift both classroom doors 234 HU along the same corridor. Each
    # still has a nominal 76-HU opening. The archive and seminar room
    # both retain all four bays, with clear standing space at the door.
    keep = []
    for o in s.boxes:
        if o.group == 'xy2':
            l, b, z, r, t, h = o.b
            u, v, U, V = l-x, b-y, r-x, t-y
            if v in (-110,96) and (z,h,t-b) == (6,138,14):
                if (u,U)==(-639,-368): r-=234
                if (u,U)==(-292,-21): l-=234
            elif ((u,U,z,h)==(-370,-290,112,138) and v in (-110,96) or
                  (u,U,z,h)==(-359,-301,114,122) and v in (-96,94)):
                l-=234
                r-=234
            elif (u,v,z,h) in ((-536,-219,6,110),(-321,-219,6,110)):
                # Move the solid cases before indoor_depth places books.
                l+=76
                r+=76
                b-=29
                t-=29
            elif u in (-488,-260) and v in (152,253) and (z,h)==(6,36):
                b+=84
                t+=84
            elif (u,U,z,h) == (10,16,118,133) and (v,V)==(-42,42):
                continue  # Old outside plaque would overlap the new hinge.
            if (l,b,z,r,t,h)!=o.b:
                o=copy(o)
                o.b=l,b,z,r,t,h
        keep.append(o)
    s.boxes[:] = keep
    props=[]
    for p in s.props:
        if p['_group']=='xy2':
            u,v,z=p['origin']
            if -490<u-x<-158 and 138<v-y<320 and z<=36 and p['kind'] in ('chair','folding','mug','books'):
                p=dict(p,origin=[u,v+84,z])
            elif (u-x,v-y,p['kind'])==(-164,68,'can'):
                continue
        props.append(p)
    s.props[:]=props


def _recess(s, r, x, y):
    from .porches import _cut
    l, b, a, t = r['bounds']
    slot = (l, b, -1, a, t, 154)
    # Keep the full slab above the corridor. Cut a rebate for the granite
    # doorstep and lamp in the closed proxy, too, so the two match.
    sill=(l-51,y-54,-1,l,y+54,136)
    keep = []
    for o in s.boxes:
        if o.group==r['name'] and 'xdu/scare_sh_refuge' in o.mats:
            # Fit the stencil between the hinge and the classroom return.
            o.b=(o.b[0],y+48,54,o.b[3],y+90,96)
        if o.group != 'xy2':
            keep.append(o)
            continue
        if o.b[2] >= 154:
            keep.append(o)
            continue
        if o.b == (x+48,y-113,0,x+206,y+113,4):
            # The original east landing and the new granite sill share
            # one edge, including in the exterior-only cut.
            q=copy(o)
            q.b=(x+61,*o.b[1:])
            keep.append(q)
            continue
        parts = [p for q in _cut(o.b,slot) for p in _cut(q,sill)]
        if parts == [o.b]:
            keep.append(o)
            continue
        assert not o.owner and not hasattr(o, 'quad'), ('lab bay', o.b)
        for part in parts:
            q = copy(o)
            q.b = part
            if o.structural:
                q.mats = list(o.mats)
                for j, face in enumerate((0, 2, 4, 1, 3, 5)):
                    if part[j] != o.b[j]:
                        q.mats[face] = 'xdu/' + ('ceiling' if j == 2 else 'inside')
            keep.append(q)
    s.boxes[:] = keep
    # Remove the old light, otherwise it shines through the new west lintel.
    s.pools[:] = [p for p in s.pools if tuple(p[:3]) != (x-265, y, 105)]
    r['host'], r['arcade'] = 'xy2', slot


def _portal(s, x, y):
    """East entrance beneath the existing slab, with a shallow metal hood."""
    def part(a,b,z,A,B,h,mat,solid=False,sides=None):
        o = s.box(x+a,y+b,z,x+A,y+B,h,mat,structural=solid,sides=sides)
        if not solid:
            o.visual_only = o.full = True
        return o

    # The upper floor comes down to 154. The existing glazing stays above
    # the head of the recess. Two piers and a hood wrap the old panel joints.
    front=10 if s.chapter==10 else 0
    for d in (-1,1):
        lo,hi=sorted((186*d,210*d))
        part(front,lo,0,38,hi,138,'lv_limestone',True)
        for z in (12,108):
            part(38,lo,z,41,hi,z+5,'wr_zinc')
        lo,hi=sorted((144*d,166*d))
        part(10,lo,0,27,hi,138,'stone',True)
        part(27,lo,123,101,hi,138,'iron')
    for lo,hi in ((-113,-11),(97,113)):
        part(10,lo,0,61,hi,4,'deck',True).pave=True
    if s.chapter==11:
        # This narrow strip of the existing floor projects 18 HU beyond
        # the facade on map 10. Only the proxy on map 11 lacks it.
        part(0,-216,138,10,-186,154,'stone',True)
        part(0,186,138,10,216,154,'stone',True)
        part(10,-216,138,18,216,154,'stone',True)
    part(18,-216,138,122,216,154,'stone',True,{4:'ceiling',5:'roof'})
    part(122,-217,136,126,217,156,'wr_zinc')
    part(126,-214,141,128,214,151,'iron')
    part(106,-110,133,115,110,138,'iron')
    part(108,-106,132,113,106,133,'tube')
    s.pools.append((x+97,y+43,119,(65,74,79),220))


def install(s, r):
    if r.get('index') != 10 or r.get('host') == 'xy2':
        return
    x, y = 41105-s.campus_origin[0], 38400-s.campus_origin[1]
    assert r['bounds'] == (x-418, y-186, x+10, y+186), r['bounds']
    assert r['clearance'] == 136 and r['yaw'] == 0
    old = s.group, s.tier
    try:
        s.group, s.tier = 'xd_porch_10', 0
        if s.chapter == 10:
            _teaching_bays(s,x,y)
        _recess(s,r,x,y)
        _portal(s,x,y)
    finally:
        s.group,s.tier = old
