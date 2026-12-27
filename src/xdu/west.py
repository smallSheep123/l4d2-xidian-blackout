"""West side of campus, including the two separate research installations."""
from math import cos,sin,tau
from . import activity,courts,field
from .fixtures import rod,gapline
from .planar import shaped,beam,band
from source import HIDE

def hardpath(s,a,b,w=94,h=5,m='ws_pad'):
    """Within a research site only, aligned to the vehicle paths outside."""
    beam(s,a,b,w,0,h,ground=True)
    band(s,a,b,w,h,m)

def shed(s,l,b,r,t,front):
    # Silver roof, ventilated gable ends and a blue sliding door with personnel leaf.
    # In local space u is across the end, v is distance behind the door.
    a,c=s.xy(l,b);A,C=s.xy(r,t)
    s.block('逐日工程实验房',l,b,r,t,193,'ws_shed',roof='iron')
    east=front==1
    x,y=(A,(c+C)//2) if east else ((a+A)//2,c)
    w,d=((C-c)//2,A-a) if east else ((A-a)//2,C-c)
    def p(u,v,h):
        return (x-v,y+u,h) if east else (x+u,y+v,h)
    def bay(u,v,z,U,V,h,m,side=None):
        g,j,_=p(u,v,z);G,J,_=p(U,V,z)
        return s.box(min(g,G),min(j,J),z,max(g,G),max(j,J),h,m,
                     sides={front:side} if side else {},mode='fit' if side else 'tile')
    for f in (0,d):
        tri=(p(-w,f,193),p(0,f,265),p(w,f,193))
        s.facet(tri if f==0 else tri[::-1],'ws_shed')
    for k in (-1,1):
        a=p(0,-19,265);a1=p(k*(w+20),-19,190)
        b=p(0,d+19,265);b1=p(k*(w+20),d+19,190)
        poly=(a,a1,b1,b)
        s.facet(poly if k<0 else poly[::-1],'ws_metal')
        s.facet(poly[::-1] if k<0 else poly,'iron')
        rod(s,a,a1,6,'silver')
        rod(s,b,b1,6,'silver')
        rod(s,a1,b1,8,'blue')
        u=k*(w-18)
        bay(u-8,-12,0,u+8,d+9,194,'blue').visual_only=True
    bay(-w+49,-9,4,w-49,1,176,'blue','ws_hangar')
    bay(-w+26,-28,173,w-26,4,183,'silver')
    bay(-w+67,-29,158,-w+133,-6,166,'tube')
    bay(-93,-5,205,93,3,237,'silver','radiator')
    s.pools.append((*p(-w+105,-47,149)[:2],149,(47,58,68),286))

def solar(s):
    # BV1eJ2NYtE5k 09:27. The upper ring is a rounded triangle. The lower
    # ring is circular. The three tower feet point east, NW, and SW.
    s.group='solar';s.tier=0
    x,y=s.xy(217,432)
    height=2718
    s.labels.append(('逐日工程',x,y))
    def pt(i,r,z):
        a=tau*i/24
        if z>2200:r*=.905+.083*cos(a*3)+.012*cos(a*6)
        return (round(x+r*cos(a),3),round(y+r*sin(a),3),z)
    shed(s,186,431,202,451,1)
    shed(s,205,448,226,462,2)
    s.pave(x-610,y-514,0,x+588,y+516,8,'ws_pad')
    s.skin(x-283,y-277,8,x+271,y+277,9,'ws_target',faces=(5,),mode='fit')
    s.pave(202*48,y-107,0,x-610,y+516,7,'ws_pad')
    s.pave(205*48,y+516,0,226*48,448*48,7,'ws_pad')
    hardpath(s,s.xy(231,438),s.xy(227,438),156)
    hardpath(s,s.xy(213,419),s.xy(213,422),119)
    for i in range(3):
        X,Y,z=pt(i*8,407,0)
        X,Y=round(X),round(Y)
        s.site('逐日工程支架',(X-81)/48,(Y-81)/48,(X+81)/48,(Y+81)/48,height)
        s.box(X-81,Y-81,8,X+81,Y+81,38,'stone',structural=True)
        s.box(X-64,Y-64,38,X+64,Y+64,height,'scare_tower',structural=True,sides={4:HIDE,5:'silver'})
        for k in (-1,1):
            for j in (-1,1):
                u=X+63*k;v=Y+63*j
                s.box(u-4,v-4,30,u+4,v+4,height+15,'silver').visual_only=True
                s.box(u-9,v-9,38,u+9,v+9,51,'iron').visual_only=True
        for z0 in (45,442,1092,1692,2314):
            s.box(X-69,Y-69,z0,X+69,Y+69,z0+7,'silver').visual_only=True
        s.box(X-18,Y-18,height,X+18,Y+18,height+26,'signal').visual_only=True
        s.pools.append((X,Y,174,(44,51,59),302))
    for radius,h in ((397,1448),(408,2604)):
        for j in range(24):
            r=radius+24
            f=(pt(j,r,h),pt(j,r,h+119),pt(j+1,r,h+119),pt(j+1,r,h))
            s.facet(f,'scare_tower')
            u=pt(j,r-36,h);v=pt(j+1,r-36,h+116)
            rod(s,u,v,4,'silver',3)
            for z in (h,h+113):
                f=(pt(j,r+2,z),pt(j,r+2,z+8),pt(j+1,r+2,z+8),pt(j+1,r+2,z))
                s.facet(f,'silver');s.facet(f[::-1],'silver')
                g=(pt(j,r,z),pt(j+1,r,z),pt(j+1,r-37,z),pt(j,r-37,z))
                s.facet(g,'silver');s.facet(g[::-1],'silver')
    s.look('逐日工程 · 塔下',231,438,208,5)
    s.look('逐日工程 · 场坪与蓝门',222,441,205,8)
    s.entrance('逐日工程场坪东侧',231,438,180)
    s.tier=0

def radio(s):
    x,y=s.xy(298,467)
    s.group='radio';s.tier=0
    s.labels.append(('射电望远镜缩比装置',x,y))
    # Six pad centres and a regular service hexagon, not a reflecting dish.
    # GIS has a cabin across the western axis so split the walk around it.
    gapline(s,274,444,274,490,[(467,6)])
    gapline(s,274,490,327,490,[(300,5)])
    gapline(s,327,444,327,490,[(449,6)])
    gapline(s,274,444,327,444,[(309,6)])
    s.pave(*s.xy(274,462),0,*s.xy(287,472),4,'ws_pad')
    s.pave(*s.xy(306,444),0,*s.xy(327,456),4,'ws_pad')
    s.pave(*s.xy(319,456),0,*s.xy(326,485),4,'ws_pad')
    for u,v in ((282,467),(306.25,451),(307,483)):
        U,V=s.xy(u,v)
        s.block('射电试验小屋',u-2,v-2,u+2,v+2,112,'ws_shed',sides={1:'ws_cabin',0:'ws_cabin'},mode='fit')
        s.box(U-110,V-110,111,U+110,V+110,119,'blue').visual_only=True
        for k in (-1,1):
            q=[(U-110,V+110*k,119),(U+110,V+110*k,119),(U+60,V+58*k,147),(U-60,V+58*k,147)]
            f=[(U+110*k,V-110,119),(U+110*k,V+110,119),(U+60*k,V+58,147),(U+60*k,V-58,147)]
            s.facet(q if k>0 else q[::-1],'blue')
            s.facet(f if k<0 else f[::-1],'blue')
        s.box(U-60,V-58,145,U+60,V+58,150,'blue').visual_only=True
        hardpath(s,(U,V),(x,y),111)
    s.block('射电站附房',320,457,326,483,115,'ws_shed',sides={0:'ws_bath',1:'ws_bath'},mode='fit')
    s.box(*s.xy(319.75,456.75),114,*s.xy(326.25,483.25),124,'ws_metal').visual_only=True
    s.block('射电站设备间',295,441,302,444,106,'ws_shed',sides={1:'ws_cabin'},mode='fit')
    ring=[(x+round(294*cos(tau*i/6)),y+round(294*sin(tau*i/6))) for i in range(6)]
    for j in (0,3):
        pts=[ring[(i+j)%6] for i in range(4)]
        shaped(s,pts,0,8,ground=True)
        s.facet([(*a,8) for a in pts[::-1]],'ws_pad')
    for i in range(6):
        a=tau*i/6+tau/4
        u,v=round(x+893*cos(a)),round(y+893*sin(a))
        hardpath(s,(u,v),(x,y),67,3)
        s.pave(u-97,v-97,0,u+97,v+97,7,'ws_pad')
        s.site('射电站塔脚',(u-51)/48,(v-51)/48,(u+51)/48,(v+51)/48,741)
        s.box(u-51,v-51,7,u+51,v+51,36,'stone',structural=True)
        s.box(u-15,v-15,36,u+15,v+15,711,'silver',structural=True)
        s.box(u-26,v-26,707,u+26,v+26,725,'iron')
        s.box(u-13,v-13,725,u+13,v+13,741,'signal')
        for t in (-1,1):
            q=(u-67*t*sin(a),v+67*t*cos(a),14)
            s.box(q[0]-9,q[1]-9,7,q[0]+9,q[1]+9,21,'stone').visual_only=True
            rod(s,q,(u,v,578),5,'silver')
            # Bolted crown around the cable winch.
            rod(s,(u-44*t,v,697),(u-44*t,v,726),14,'silver')
        def cable(n):
            f=n/8
            return (round(u+(x-u)*f,3),round(v+(y-v)*f,3),round(711-360*f-39*sin(f*tau*.5),3))
        for j in range(8):rod(s,cable(j),cable(j+1),2.1,'iron',3)
    s.box(x-51,y-51,282,x+51,y+51,368,'silver',sides={4:'iron'})
    s.box(x-79,y-79,316,x+79,y+79,342,'iron')
    s.pools.append((x,y,266,(49,56,67),471))
    s.look('图书馆南 · 六塔悬索',286,449,53)
    s.look('射电站 · 西侧试验间',276,470,-8,4)
    s.entrance('六塔装置西侧',274,467,0)
    s.entrance('六塔装置南侧',309,444,90)

def film(s):
    # The survey does not name this building. It is labelled on GIS west of
    # the north/south drive. Keep the short recessed lobby, leave the lab shut.
    s.group='film_lab';s.tier=0
    x,y=s.xy(320.5,423)
    s.labels.append(('薄膜实验室',*s.xy(313,427)))
    s.site('薄膜实验室',305.5,420,320.5,434,313)
    def B(l,b,z,r,t,h,m,**kw):
        return s.box(x+l,y+b,z,x+r,y+t,h,m,**kw)
    B(-720,-144,0,-206,528,151,'ws_actwall')
    B(-206,-144,0,0,-88,151,'ws_actwall')
    B(-206,88,0,0,528,151,'ws_actwall')
    B(-720,-144,151,0,528,290,'ws_actwall',sides={5:'blue'})
    for u in (-720,-16):B(u,-144,290,u+16,528,313,'stone')
    for v in (-144,512):B(-704,v,290,-16,v+16,313,'stone')
    for z in (5,148,282):
        B(-726,-149,z,6,-88 if z<148 else 533,z+10,'stone').visual_only=True
        if z<148:B(-726,88,z,6,533,z+10,'stone').visual_only=True
    for i in range(2):
        z=37+140*i
        for v in (134,330):
            s.skin(x,y+v,z,x+4,y+v+131,z+71,'ws_eastglass',faces=(1,),mode='fit')
            B(0,v-5,z-7,9,v+136,z,'stone').visual_only=True
        for u in (-585,-359,-163):
            s.skin(x+u,y-148,z,x+u+103,y-144,z+70,'ws_eastglass',faces=(2,),mode='fit')
            s.skin(x+u,y+528,z,x+u+103,y+532,z+70,'ws_eastglass',faces=(3,),mode='fit')
    B(-206,-88,0,1,88,6,'tile',structural=True).pave=True
    s.pave(x+1,y-114,0,x+172,y+114,4,'ws_pad')
    B(-206,-77,6,-198,77,125,HIDE,sides={1:'ws_recess'},mode='fit')
    for v in (-98,86):B(0,v,0,16,v+12,188,'ws_actred')
    B(0,-101,149,16,101,188,'ws_actred')
    B(13,-115,149,63,115,158,'silver')
    B(-72,-64,144,-57,64,151,'tube')
    s.pools.append((x-67,y,122,(52,73,69),276))
    s.look('薄膜实验室 · 西侧试验场',329,429,195)
    s.entrance('薄膜实验室东门',324,423,180)

def build(s):
    for m in (activity,courts):m.build(s)
    for n in (False,True):field.track(s,n)
    solar(s);radio(s);film(s)
    s.tier=0

