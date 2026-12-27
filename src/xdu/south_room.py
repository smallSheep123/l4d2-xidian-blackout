"""A right-angled service room under the oblique western end of C24.

The two small covered approaches occupy the wedges between the vertical
room faces and the surveyed diagonal. The upstairs footprint is untouched.
"""
from math import atan2, degrees, dist
from .lakeside import _Frame
from .planar import shaped, wall


HOST = 'south_1434612417'


def _returns(s, nw, sw, ne, west, h):
    """The two chapters share the exact sill, masonry fins and toe line."""
    def axis(p, q):
        return _Frame(s,*p,degrees(atan2(q[1]-p[1],q[0]-p[0])))
    end = axis(sw,nw)
    # Stop the plinth at the surviving piece of wall behind the arcade.
    # Above the clear opening the first band is continuous again.
    end.box(66,0,11,dist(sw,west)-7,10,17,'es_wheat')
    end.box(66,0,h,dist(sw,nw)-2,10,h+6,'es_wheat')
    north = axis(nw,ne)
    w = dist(nw,ne)
    pitch = 1024/7
    for k in (9,12):
        u = w-k*pitch
        north.box(u-6,0,h,u+6,27,1371,'es_oat')
    for k in range(8,13):
        u = w-(k+.5)*pitch
        north.box(u-52,0,170,u+52,16,176,'wc_sill')


def install(s, r):
    x, y = r['center']
    l, b, right, top = r['bounds']
    h = r['clearance'] + 18
    old = s.group, s.tier
    shell, = [o for o in s.boxes if o.group == HOST and hasattr(o, 'quad')
              and o.b[2] == 0 and o.b[5] > h]
    # Survey order is NW, SW, SE, NE. Split the *prism*, never its much
    # larger bounding box. Snap the three intersections as planar.shaped
    # does so the wall surfaces and their collision joins agree exactly.
    nw, sw, se, ne = shell.quad

    def cross(a, c, i, v):
        ratio = (v-a[i]) / (c[i]-a[i])
        return tuple(round((u+ratio*(w-u))*16)/16 for u,w in zip(a,c))

    west = cross(nw, sw, 1, b)
    low = cross(sw, se, 0, right)
    high = cross(nw, ne, 0, right)
    turn = cross(nw, ne, 1, top)
    assert west[0] < l and low[1] < b and turn[0] < l and high[1] > top
    shell.b = (*shell.b[:2], h, *shell.b[3:])
    s.group, s.tier = HOST, 0
    shaped(s, [west, sw, low, (right,b)], 0, h)
    shaped(s, [low, se, ne, high], 0, h)
    # The first lobby and its former rain hood belonged to the closed
    # elevation. The second entrance farther east keeps its own lighting.
    updated = []
    for g,t,q,m in s.surfaces:
        if g == HOST and min(a[2] for a in q) < h:
            if m in ('so_diag_north','so_diag_bookend') and q[1][:2] in (nw,sw):
                q = tuple((u,v,max(z,h)) for u,v,z in q)
            elif max(u for u,v,z in q) < right and min(v for u,v,z in q) > top:
                continue
        updated.append((g,t,q,m))
    s.surfaces[:] = updated
    wall(s, ne, high, 0, h, 'so_diag_north')
    wall(s, west, sw, 0, h, 'so_pier')
    wall(s, high, (right,top), 0, h, 'so_pier')
    wall(s, (l,b), west, 0, h, 'so_pier')
    s.group = 'xd_porch_3'
    # Two soffit faces, with the exact outline of the floor above.
    for ring in ((nw,west,(l,b),(l,top),turn),(turn,(right,top),high)):
        s.facet([(*p,h) for p in ring], 'ceiling')
    # A mitred lintel has an underside as well as a return into the porch.
    back = (nw[0]+17,nw[1]-5)
    for start,end,a,c in ((high,nw,(right,high[1]-14),back),
                           (nw,west,back,(west[0]+14,b))):
        wall(s,start,end,h-10,h,'so_stack')
        wall(s,start,end,h-13,h-10,'wc_sill')
        wall(s,c,a,h-13,h,'so_pier')
        s.facet([(*p,h-13) for p in (start,end,c,a)], 'ceiling')

    def pt(u,v):
        return x+u,y+v

    # The lobby apron is one step above the street. Both door sills are
    # at 6 HU and remain the highest, continuous walking surface here.
    for ring in (((-386,88),(-255,-160),(-200,-160),(-200,194)),
                 ((-200,160),(200,160),(200,407),(-200,194))):
        corners = [pt(*p) for p in ring]
        shaped(s, corners, 0, 5, ground=True)
        s.facet([(*q,5) for q in reversed(corners)], 'so_walk')
        for a,c in zip(corners,corners[1:]+corners[:1]):
            if a[0]==c[0]==l or a[1]==c[1]==b or a[1]==c[1]==top:
                continue
            wall(s,a,c,0,5,'stone')

    def detail(u,v,z,U,V,Z,key,face=None,side=0):
        o = s.box(x+u,y+v,z,x+U,y+V,Z,key,sides={side:face} if face else None,
                  mode='fit' if face else 'tile')
        o.visual_only = True

    for u,v in ((-321,80),(166,320)):
        s.box(x+u-14,y+v-14,5,x+u+14,y+v+14,h,'so_pier',structural=True)
        detail(u-16,v-16,5,u+16,v+16,28,'stone')
        detail(u-16,v-16,h-15,u+16,v+16,h-6,'so_stack')
    # Recessed letter boxes, the residents' notice board and a vented
    # service cupboard are separate from the actual checkpoint hardware.
    detail(188,195,40,200,295,105,'iron','lv_boxes')
    detail(183,192,35,200,298,40,'stone')
    detail(184,192,105,200,298,110,'wc_metal')
    for v in (192,295):
        detail(184,v,40,188,v+3,105,'wc_metal')
    detail(92,160,53,180,166,97,'wr_oak','lv_notice',3)
    detail(89,160,97,183,171,101,'wr_zinc')
    detail(-212,29,47,-200,75,103,'iron','ed_louvre')
    detail(-206,49,103,-202,54,h,'silver')
    detail(52,214,h-6,121,232,h,'iron')
    detail(56,217,h-8,117,229,h-6,'tube')
    s.pools.append((x+86,y+223,h-16,(72,71,60),187))
    _returns(s,nw,sw,ne,west,h)
    r.update(host=HOST, arcade=(l,b,-1,right,top,h))
    s.group,s.tier = old
