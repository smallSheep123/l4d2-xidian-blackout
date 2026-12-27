"""PA patch cables and strapped scenery stacks with no external material overrides."""
from math import sin, cos, radians, tau
from source import face
from .fixtures import rod


def patch_lead(s, x, y, floor, tail=None):
    """A loose spiral on the floor, with a continuous six-sided jacket."""
    # Sections share the previous end ring instead of overlapping cut tubes.
    points=[]
    for i in range(42):
        theta=tau*(i/19-.15)
        r=5+i*.234
        points.append((x+r*cos(theta),y+r*.88*sin(theta)))
    a,b=points[-1]
    if tail is None:
        points.extend([(a+1,b+7),(a+8,b+16),(a+19,b+20),(a+39,b+21)])
    else:
        points.extend([(a+1,b+8),(a+5,b+19),tail])
    height=floor+.86
    last=None
    for i,(cx,cy) in enumerate(points):
        lo,hi=points[max(0,i-1)],points[min(len(points)-1,i+1)]
        dx,dy=hi[0]-lo[0],hi[1]-lo[1]
        d=(dx*dx+dy*dy)**.5
        ring=[]
        for j in range(6):
            f=.86*cos(tau*(j+.5)/6)/d
            ring.append((round(cx-f*dy,4),round(cy+f*dx,4),round(height+.86*sin(tau*(j+.5)/6),4)))
        if last:
            for j in range(6):
                s.facet((last[j-1],last[j],ring[j],ring[j-1]),'rb_gasket')
        else:
            s.facet(ring[::-1],'rb_gasket')
        last=ring
    s.facet(last,'rb_gasket')
    # A service sleeve and exposed plug at the unconnected end.
    x0,y0=points[0]
    rod(s,(x0,y0,floor+1.02),(x0-3.5,y0-2.4,floor+1.02),1.15,'bike_rubber',6)
    rod(s,(x0-3.5,y0-2.4,floor+1.02),(x0-6,y0-4.1,floor+1.02),.64,'silver',6)


def timber_stack(s,x,y,z,yaw,*,field=True,variant=1):
    """Build supported cargo inside a rotated walk blocker."""
    l,b,r,t,h=((-33.5,-31.5,35.5,31.5,63) if field else (-30,-28,30,27,61))
    c,d=cos(radians(yaw)),sin(radians(yaw))
    def pt(a,e,u):
        return round(x+a*c-e*d,4),round(y+a*d+e*c,4),round(z+u,4)
    def plank(x0,y0,z0,x1,y1,z1,key):
        for side in range(6):
            s.facet([pt(*q) for q in face((x0,y0,z0,x1,y1,z1),side)],key)
    thickness=6.548
    # Relief cartons, water supply, strapped chests and PA equipment have
    # different lower courses. Support each by its base, including props
    # whose studio origin is half-way up. All share the original 63 HU hull.
    if not field and variant!=1:
        raise ValueError('Only bare skids fit the small loading bay.')
    n,rise={1:(9,0),2:(3,39.86),3:(2,45.00),4:(3,40.16),5:(4,32)}[variant]
    deck=h-rise
    start=deck-n*thickness
    for q in (-20,20):
        plank(l,q-3,0,r,q+3,start,'wr_oak')
    profile=[]
    for i in range(n):
        # Stagger bare pallets, keeping a level top for each loaded one.
        off=(1.0 if field else 0.0)
        a=(2.4 if field else .75)*sin(1.6*i+x*.2)
        e=(1.5 if field else 0)*cos(2.3*i)
        rot=(i%4)*90 if field else 90+180*(i%2)
        skew=(.8 if field else .4)*sin(i*1.71)
        if variant!=1:
            a=skew=e=0
            rot=90+180*(i%2)
        depth=28.5 if rot%180==0 else 24.74
        base=start+thickness*i
        profile.extend(((e,depth,base+.32),(e,depth,base+thickness-.32)))
        s.prop('crate','models/props_industrial/pallet01.mdl',
               *pt(off+a,e,base),yaw+rot+skew)
    bands=(-16,16)
    if variant==2:
        # The mounted cardboard lid bulges in the middle. A thin board
        # across four ridges distributes the load of the second tier.
        plank(-25.3,-24.25,deck+19.31,27.3,24.25,deck+20.55,'wr_oak')
        for i in range(2):
            for a in (-13,13):
                for e in (-12,12):
                    s.prop('parcel','models/props/cs_office/cardboard_box01.mdl',
                           *pt(1+a,e,deck+20.55*i-.02),yaw+180*((a+e>0)^bool(i)))
        profile.extend(((0,23.94,deck+.4),(0,24.5,deck+19.31),
                        (0,24.5,deck+20.55),(0,23.94,h-.28)))
        bands=(-13,15)
    elif variant==3:
        for a in (-14.92,14.92):
            for e in (-14.92,14.92):
                s.prop('crate','models/props_industrial/pallet_barrels_water01_single.mdl',
                       *pt(1+a,e,deck-.03),yaw+a+e*4)
        profile.extend(((0,29.44,deck+.3),(0,29.44,h-.52)))
        bands=(-13.92,15.92)
    elif variant==4:
        s.prop('crate','models/props_junk/wood_crate002a.mdl',*pt(1,0,deck+20.08),yaw+90)
        profile.extend(((0,20.50,deck+.62),(0,20.50,h-.25)))
    elif variant==5:
        for a in (-16.1,16.1):
            s.prop('case','models/props_fairgrounds/anvil_case_32.mdl',
                   *pt(1+a,15,deck),yaw+(0 if a<0 else 180))
        for a in (-19,0,19):
            for i in range(2):
                s.prop('crate','models/props_junk/plasticcrate01a.mdl',
                       *pt(1+a,-14.5,deck+7.47+i*14.94),yaw+i*180)
        profile.extend(((1.75,29.5,deck+.5),(1.75,29.5,h-2.4)))
        bands=(-18,20)
    # Dark webbing follows the stepped profile of the cargo.
    for a in bands:
        ends=[]
        for sign in (-1,1):
            pts=[(sign*23.75,start-.07)]
            for offset,depth,base in profile:
                pts.append((sign*depth+offset,base))
            if variant==5 and sign<0:
                pts.extend(((-27.75,h-1.94),(-1,h+.17)))
            else:
                pts.append((pts[-1][0],h+.17))
            ends.append(pts[-1][0])
            for (v,m),(V,M) in zip(pts,pts[1:]):
                strip=[pt(a-1,v,m),pt(a+1,v,m),pt(a+1,V,M),pt(a-1,V,M)]
                s.facet(strip,'rb_gasket')
                s.facet(strip[::-1],'rb_gasket')
        s.facet([pt(a-1,ends[0],h+.17),pt(a+1,ends[0],h+.17),
                 pt(a+1,ends[1],h+.17),pt(a-1,ends[1],h+.17)],'rb_gasket')
        plank(a-1.55,4,h+.18,a+1.55,8.15,h+.84,'wr_zinc')

