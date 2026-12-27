"""Walkable inclined southern gallery of teaching block B and the two arcades.
The survey establishes grade changes, not the gradient or number of runs.
"""
from source import HIDE
from navmesh import MARGIN

X,Y=-4800,2869
def ramps():
    # A continuous worn slab, fascia and lower handrail. Geometry shared by
    # the offline viewer and Source. Only this mesh is emitted after the
    # storey conversion. south() and its NAV gallery are converted with s.
    # Each 1352-HU run spans 26 hidden steps of 6 HU.
    for z in (154,310,466):
        for y0,z0,y1,z1,m in [(-218,0,0,0,'stone'),(0,-18,-218,-18,'ceiling'),
                (-218,-18,-218,0,'stone'),(-214,0,-214,44,'brick'),
                (-204,44,-204,0,'brick'),(-218,44,-200,44,'silver'),
                (-215,56,-207,56,'iron'),(-207,52,-215,52,'iron'),
                (-215,52,-215,56,'iron'),(-207,56,-207,52,'iron')]:
            def p(u,v,h):return (X+u,Y+v,z+h+(156 if u>0 else 0))
            yield (p(-676,y0,z0),p(-676,y1,z1),p(676,y1,z1),p(676,y0,z0)),m

def south(s):
    def b(a,v,z,A,V,h,m,**kw):return s.box(X+a,Y+v,z,X+A,Y+V,h,m,**kw)
    keep=[]
    # Open six real doorways through the previous window bays. Preserve the
    # outer classrooms and both original staircases in the north block.
    for o in s.boxes:
        l,t,z,r,u,h=o.b
        a,v,A,V=l-X,t-Y,r-X,u-Y
        if a in (-912,672) and A==a+240 and v in (0,15) and V==16:
            side=1 if a>0 else -1
            landing=[206,414,622] if side<0 else [414,622,830]
            if v==15 and z-55 in landing:
                s.open_windows-=1
                continue
            if h-55 in landing:
                if z==h-55:continue
                o.b=(l,t,z,r,u,h-55)
        if (a,v,z,A,V,h)==(-945,17,255,-643,39,261):continue
        if abs(a+A) in (0,1000) and -72<v<0 and V<12 and z>=206 and z<820 and A-a<=267:
            o.b=(l,Y,z,r,Y+10,h)
        if a==-941 and v==-67 and z<800:continue
        keep.append(o)
    s.boxes=keep
    # Return bays with horizontal landings and a ground-level undercroft.
    for j in (-1,1):
        a,A=sorted((676*j,916*j))
        for z in ([206,414,622] if j<0 else [414,622,830]):
            b(a,-218,z-18,A,0,z,'stone',sides={4:'ceiling'})
            b(a,-218,z,A,-204,z+54,'brick',sides={5:'stone'})
            b(a+33,-152,z+154,A-33,-137,z+159,'tube')
            s.pools.append((X+j*786,Y-128,z+128,(61,83,89) if j>0 else (99,64,35),344))
        b(a,-221,784 if j<0 else 994,A,0,802 if j<0 else 1012,'stone',sides={4:'ceiling'})
        a,A=sorted((916*j,936*j))
        b(a,-218,0,A,0,802 if j<0 else 1012,'brick')
        b(j*897-20,-236,0,j*897+20,-194,1014,'brick')
    for u in (-642,-422,-208,0,208,422,642):
        b(u-9,-222,0 if abs(u)==642 else 179,u+9,-202,1006,'iron')
    b(-918,-232,993,918,0,1013,'stone',sides={4:'ceiling'})
    # Dark clerestory above the top run. The three diagonal stripes remain
    # clearly visible from the road. The inner side has flat landings.
    for i,z in enumerate((206,414,622)):
        floor=next(f for f in s.upper if f['z']==z and f['bounds'][0]==X-984)
        fly=floor.setdefault('gallery',[])
        def patch(l,r,low,high,edge=-28):
            fly.append(((X+l,Y-181,X+r,Y+edge),(low,high,high,low)))
        patch(-876,-676,z,z,16+MARGIN)
        for k in range(26):
            u=-676+52*k
            Z=z+(k+1)*8
            step=b(u,-218,Z-24,u+52,0,Z,'stone')
            step.slope=True
            if k%2==0:
                rail=b(u,-218,Z-1,u+104,-204,Z+54,'brick')
                rail.slope=True
        for k in range(0,26,2):
            u=-676+52*k
            patch(u,u+104,z+8*k,z+8*(k+2))
        patch(676,876,z+208,z+208,16+MARGIN)
        for u in (-771,771):
            s.waypoints.append((f'B 南楼斜廊 {i+2}→{i+3} '+('西端' if u<0 else '东端'),X+u,Y-101,z+208*(u>0)))
        s.waypoints.append((f'B 南楼斜廊 {i+2}→{i+3} 中段',X,Y-102,z+104))
    for i,z in enumerate((206,414,622,830)):
        # Doors at both ends lead back to level rooms and opposing stairs.
        for j in (-1,1):
            if (j==1 and i==0) or (j==-1 and i==3):continue
            s.box(X+j*853-32,Y-3,z+132,X+j*853+32,Y+1,z+157,'iron',
                  sides={2:'level'+str(2+i)},mode='fit')
    s.points.extend([('B 楼南翼 · 上行斜廊',X-814,Y-117,1,206),
                     ('B 楼南翼 · 沿街立面',X-851,Y-610,51,6)])
    # Both cross passages intersect the central north-south aisle. Keep
    # lateral entries at natural grade, with differentiated pool lighting.
    for k,x,y,w,d in s.buildings:
        if k not in ('zc','dc'):continue
        for u in (-487,-223,223,487):
            s.box(x+u-11,y-65,175,x+u+11,y+65,182,'tube')
            s.pools.append((x+u,y,142,(89,67,43) if k=='dc' else (46,72,84),286))
        for j in (-1,1):
            s.waypoints.append(('西综横通廊' if k=='zc' else '东综横通廊',x+548*j,y))
        s.points.append(('东综合楼 · 中段穿堂' if k=='dc' else '西综合楼 · 中段穿堂',x-538,y-9,2,6))

