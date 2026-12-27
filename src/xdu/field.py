"""North and south athletic grounds in their own surveyed enclosures."""
from math import sin,pi
from .fixtures import prop,hull,rod,gapline,gate_frame,bench
from source import HIDE

def canopy(s):
    # Six tensile bays, gathering above the aisle on steel trusses.
    # Each stretched surface is split into diagonal gores to follow the peak.
    xc=107
    yc=919*48
    for k in range(6):
        cy=yc+(k-2.5)*304
        def edge(j):
            t=j/4
            if j<=4:return (-99+441*t,cy-152,356+30*t)
            if j<=8:return (342,cy-152+(j-4)*76,386)
            if j<=12:return (342-441*(j-8)/4,cy+152,386-30*(j-8)/4)
            return (-99,cy+152-(j-12)*76,356)
        def pt(j,b):
            u,v,h=edge(j);f=b/3
            return tuple(round(t,3) for t in (u*(1-f)+xc*f,v*(1-f)+cy*f,h*(1-f)+522*f-30*sin(pi*f)))
        for j in range(16):
            for b in (0,1,2):
                a,c=pt(j,b),pt(j+1,b)
                d,e=pt(j+1,b+1),pt(j,b+1)
                for p in ((c,a,d),(a,e,d)):
                    if len(set(p))<3:continue
                    s.facet(p,'ws_fabric')
                    s.facet(p[::-1],'ws_shade')
            if j%4==0:
                for b in (0,1,2):rod(s,pt(j,b),pt(j,b+1),2.2,'silver',3)
        s.box(xc-5,cy-5,480,xc+5,cy+5,535,'silver').visual_only=True
        rod(s,(338,cy-152,381),(338,cy+152,381),7,'silver')
        if k in (0,3,5):
            prop(s,'flood','urban/flood_light001_02',343,cy,364,180)
            s.pools.append((333,cy,278,(40,51,57),455))
            s.pools.append((562,cy,142,(52,70,83),471))
    for k in range(7):
        y=yc-912+304*k
        s.box(-90,y-10,0,-70,y+10,538,'iron',structural=True)
        rod(s,(-80,y,520),(324,y,380),4.1,'silver')
        rod(s,(-80,y,287),(104,y,354),5,'silver')
        prop(s,'truss320','c17/truss02d',175,y,348,90)
        prop(s,'truss128','c17/truss02g',-43,y,348,90)
        for j in (-1,1):
            if k==0 and j<0 or k==6 and j>0:continue
            rod(s,(-80,y,536),(xc,y+j*152,520),3.5,'silver',3)

def stands(s):
    # 2x6 supported rows. The yellow side stairs have a separate foothold
    # on every riser, not a decorative ramp painted on the bench models.
    y=919*48
    x=-18
    def steps(a,b,count=12):
        for j in range(count):
            u=x+32*j
            s.pave(u,a,0,u+32,b,16*(12-j),'ws_step',sides={5:'ws_nose'})
    for k in (-1,1):
        def span(a,b):return sorted((y+k*a,y+k*b))
        a,b=span(214,328)
        steps(a,b)
        # The covered grandstand does not extend along the north or south bend.
        for start,count in ((328,4),):
            l,r=span(start,start+128*count)
            for i in range(12):
                u=x+32*i
                s.pave(u,l,0,u+32,r,16*(12-i),'ws_gold',sides={5:'ws_nose' if i%3 else 'ws_gold'})
            for c in range(count):
                v=l+64+128*c
                for d in (0,192):
                    prop(s,'stands','fairgrounds/stadium_bench6',x+16+d,v,192-d//2,90)
                prop(s,'rail','mill/mill_railing_128',x-18,v,192,90)
            a,b=span(start+128*count,start+128*count+112);steps(a,b)
        a,b=span(214,952)
        s.pave(x-70,a,0,x,b,192,'stone')
        s.box(x-76,a,183,x-69,b,246,'iron',structural=True)
        for end in (956,):
            a,b=span(end,end+15)
            for i in range(4):
                t=x+i*96
                s.box(t,a,0,t+96,b,233-48*i,'ws_gold',sides={5:'silver'},structural=True)
            t=y+k*(end+7)
            # A light, raked handrail above the outer stair wall.
            for i in range(5):
                u=x+i*96-(4 if i==4 else 0);h=233-48*i
                rod(s,(u,t,h-3),(u,t,h+55),3,'silver')
            rod(s,(x,t,288),(x+380,t,96),4,'silver')
        # Speakers flank the central red rostrum. Leave a usable gap behind them.
        prop(s,'speaker','fairgrounds/front_speaker',270,y+k*181,192,0)
        hull(s,251,y+k*181-17,192,289,y+k*181+17,291)
    s.pave(x-70,y-214,0,310,y+214,192,'ws_paint',sides={5:'deck'})
    # The narrower platform for officials sits one step forward of the
    # broad red wall. The temporary event banner is absent out of season.
    s.box(310,y-211,3,350,y+211,115,'ws_paint',sides={5:'stone'},structural=True)
    s.box(350,y-141,3,385,y+141,58,'ws_paint',sides={5:'ws_gold'},structural=True)
    s.box(307,y-214,176,311,y+214,192,'ws_seagreen').visual_only=True
    s.box(-88,y-214,186,-72,y+214,308,'iron')
    s.skin(-72,y-200,205,-71,y+200,295,'ws_backdrop',faces=(1,),mode='fit')
    s.box(206,y-170,192,240,y+170,232,'wood',sides={5:'birch'})
    for k in (-1,1):
        prop(s,'chair','interiors/chair_office2',162,y+68*k,192,0)
    s.pools.append((145,y,286,(106,61,33),289))
    canopy(s)
    open_stands(s,y)

def open_stands(s,y):
    # GIS shows pale blue/green flights on BOTH sides of the shaded tribune.
    # Stop at x=150 HU, leaving 62 HU between the back rail and jogged NW mesh.
    # Each bench6 spans 128 across, six 32-deep steps, and five 16-unit drops.
    x=174
    for sign in (-1,1):
        def span(a,b):return sorted((y+sign*a,y+sign*b))
        a,b=span(980,2596)
        s.pave(158,a,3,x,b,99,'stone')
        s.box(150,a,3,158,b,149,'stone',sides={5:'silver'},structural=True)
        for k in range(4):
            u=980+500*k
            start,end=span(u,u+116)
            for i in range(6):
                q=x+32*i
                s.pave(q,start,3,q+32,end,99-16*i,'ws_step',sides={5:'ws_nose'})
            if k==3:break
            start,end=span(u+116,u+500)
            for i in range(6):
                q=x+32*i
                m='ws_riser' if k==2 else 'ws_seagreen'
                s.pave(q,start,3,q+32,end,99-16*i,m,sides={5:m if i%3 else 'ws_seat'})
            for v in range(start+64,end,128):
                prop(s,'stands','fairgrounds/stadium_bench6',x+16,v,99,90)
        # Short wing cheeks follow the tier profile. The rear lane stays open.
        for t in (980,2584):
            a,b=span(t,t+12)
            for i in range(3):
                q=x+i*64
                s.box(q,a,3,q+64,b,132-32*i,'stone',sides={5:'silver'},structural=True)
        q=y+sign*1678
        s.pools.append((x+100,q,209,(33,52,58),533))
    s.look('北操场 · 西侧跑道与长看台',14,876,110,5)
    s.look('北操场 · 露天看台北端',4,972,-51,99)

def goal(s,x,y,hand):
    # 7.32 m between uprights, 2.44 m high, catenary net returns.
    y0=y+hand*60
    for side in (-1,1):
        xx=x+side*136
        s.box(xx-3,y-3,4,xx+3,y+3,97,'ws_post',structural=True)
        rod(s,(xx,y,92),(xx,y0,50),2.5,'silver')
        rod(s,(xx,y0,50),(xx,y0,5),2.5,'silver')
        l,r=sorted((y,y0))
        s.skin(xx-1,l,4,xx,r,54,'scare_goalnet',faces=(int(side>0),))
    s.box(x-139,y-3,94,x+139,y+3,100,'ws_post',structural=True)
    rod(s,(x-136,y0,54),(x+136,y0,54),2.2,'silver')
    s.box(x-136,y0-2,4,x+136,y0+2,55,HIDE,sides={2:'scare_goalnet'},structural=True)
    f=[(x-136,y,94),(x+136,y,94),(x+136,y0,53),(x-136,y0,53)]
    s.facet(f,'scare_goalnet')

def flood(s,x,y,yaw,active):
    s.box(x-13,y-13,0,x+13,y+13,36,'stone',structural=True)
    # Narrowing mast rather than a stack of equal width concrete blocks.
    s.box(x-6,y-6,34,x+6,y+6,774,'iron',structural=True)
    for h in (701,728,755):
        s.box(x-4,y-45,h,x+4,y+45,h+6,'silver').visual_only=True
        for t in (-31,-10,10,31):
            prop(s,'flood','urban/flood_light001_02',x,y+t,h+8,yaw)
    if active:
        # The bake separates upper floors. Project the working bank onto
        # the infield in the ground layer and keep its spill on the mast.
        s.pools.append((x,y,274,(42,74,89),719))
        s.pools.append((x+249,y-166,143,(84,109,129),927))
        s.pools.append((x+818,y-643,147,(43,62,75),815))

def small_sides(s):
    # Four narrow green pitches appear between the south running straight
    # and the tree line. Keep cross-field routes at the two surveyed openings.
    for j,v in enumerate((390,423,456,489)):
        x,y=s.xy(108,v)
        s.pave(x-368,y-734,3,x+368,y+734,5,'ws_short',mode='fit')
        for k in (-1,1):
            t=y+655*k
            for i in (-1,1):
                u=x+57*i
                s.box(u-2,t-2,5,u+2,t+2,82,'ws_post',structural=True)
                rod(s,(u,t,79),(u,t+41*k,48),2.2,'silver')
                rod(s,(u,t+41*k,5),(u,t+41*k,48),2.2,'silver')
                s.skin(u-1,min(t,t+41*k),5,u,max(t,t+41*k),48,'scare_goalnet',(int(i>0),))
            s.box(x-59,t-2,78,x+59,t+2,82,'ws_post').visual_only=True
            s.box(x-57,t+41*k-2,5,x+57,t+41*k+2,49,HIDE,
                  sides={2:'scare_goalnet'},structural=True)
            s.facet([(x-57,t,79),(x+57,t,79),(x+57,t+41*k,48),(x-57,t+41*k,48)],'scare_goalnet')
        if j!=3:gapline(s,100,v+16.5,116,v+16.5,(),z=3,style='screen')
    gapline(s,100,373,100,505,[(400,9),(423,6),(455,9),(489,6)],z=3,style='screen')
    gapline(s,100,505,116,505,(),z=3,style='screen')
    s.look('南操场 · 小足球场',104,399,-75,5)

def track(s,north):
    s.group='north_field' if north else 'south_field'
    s.tier=0
    name='北操场' if north else '南操场'
    u,v=(51,917) if north else (53,441)
    x,y=s.xy(u,v)
    l,b,r,t=(-4,844,112,992) if north else (0,373,118,512)
    L,B=s.xy(l,b);R,T=s.xy(r,t)
    # Separate grain materials for the running surface and artificial turf.
    s.pave(L,B,0,R,T,3,'ws_base')
    s.pave(x-2016,y-3288,3,x+2016,y+3288,5,'ws_run',mode='fit')
    s.pave(x-1320,y-1992,5,x+1320,y+1992,6,'ws_turf',mode='fit')
    for h in (-1,1):
        goal(s,x,y+1910*h,h)
    side=[(898,10),(959,6)] if north else [(400,10),(455,8)]
    lower=[(51 if north else 53,10)]
    upper=[(6,10),(83,6)] if north else [(96,8)]
    left=[(983,9)] if north else []
    # The service lane at the NW corner jogs around the edge of the site.
    # Keep the gate on the pedestrian lane, beyond the covered stands.
    if north:
        gapline(s,l,b,l,954,(),z=3)
        gapline(s,l,954,1.75,954,(),z=3)
        gapline(s,1.75,954,1.75,t,left,z=3)
    else:gapline(s,l,b,l,t,left,z=3)
    gapline(s,r,b,r,t,side,z=3)
    gapline(s,l,b,r,b,lower,z=3)
    gapline(s,1.75 if north else l,t,r,t,upper,z=3)
    for a,w in side:
        gate_frame(s,R,a*48,w*48,z=3)
        s.entrance(name+'东侧球网入口',r+2,a,180)
    gate_frame(s,B,lower[0][0]*48,lower[0][1]*48,True,3)
    if north:
        stands(s)
        s.look('北操场 · 西看台',17,927,220,5)
        s.look('北操场 · 红台与跑道',3,921,-23,192)
        s.look('北操场 · 西北人行口',6,985,151,3)
    else:
        small_sides(s)
        for q in (385,401,405,417,454,467,481,484):
            bench(s,5*48,q*48,3,90)
        s.look('南操场 · 起跑直道',89,403,103,5)
    # The strip of hardstanding stops short of the eastern gates.
    rows=[(853,890),(906,950),(968,982)] if north else []
    for c,d in rows:
        p,q=96,109
        s.pave(p*48,c*48,3,q*48,d*48,4,'ws_hard')
        for v0 in range(c+4,d-1,6):
            pole=(p+1)*48
            for j in (0,111):
                s.box(pole+j-3,v0*48-3,4,pole+j+3,v0*48+3,103,'blue',structural=True)
            s.box(pole-3,v0*48-3,100,pole+114,v0*48+3,106,'gold').visual_only=True
    for sign in (-1,1):
        for hand in (-1,1):flood(s,x+sign*1920,y+hand*2560,0 if sign==1 else 180,hand>0 and sign<0)
    s.box(R-97,y+785,3,R-51,y+892,41,'stone',sides={5:'silver'})
    for k in (-1,1):
        prop(s,'drinking','interiors/drinking_fountain',R-100,y+837+k*24,6,180)
    s.look(name+' · 东门外',r+5,side[0][0]+1,185,6)

