"""Short sight breaks at the service roads.

Place a single cabinet, covered cart or maintenance rack beside each
measured long exposure. A single matching solid keeps the player and AI
on the same side. Bolts, locks, rain cowls and cables are visual trim.
"""
from math import sin, cos
from source import HIDE
from .lakeside import _Frame

# Chapter-local x/y, world width/depth, top, face bearing, type.
SITES={
    3: ((29,752,88,142,98,90,'power'),(-2094,4080,72,126,112,-90,'supply')),
    4: ((4208,8298,56,84,101,90,'lines'),(788,840,86,76,107,0,'repair')),
    6: ((4596,-6472,132,64,97,0,'plant'),)
}


def _door(f,l,r,v,top,skin,hinge):
    B=f.box
    B(l,v-4,11,r,v-2,top,skin)
    for z in (19,top-12):
        x=l if hinge<0 else r
        f.bar((x,v-1,z),(x,v-1,z+7),1.37,'wr_zinc',6)
    # Rolled steel louvers above the kick plate.
    B(l+4,v-2,14,r-4,v-1,30,'rb_gasket')
    for h in range(15,31,3):
        B(l+5,v-1,h,r-5,v,h+1,'wr_zinc')
    x=l+6 if hinge>0 else r-6
    for z in (46,56):
        f.bar((x,v-2,z),(x,v+1,z),.95,'iron')
    f.bar((x,v+1,46),(x,v+1,56),1.27,'silver',6)
    # Faded, screw-mounted inventory plate without fictional room names.
    a=(l+r)/2
    B(a-9,v-2,top-15,a+9,v-1,top-9,'wr_skirt')
    for i in (-7,7):
        f.lathe(a+i,v-1,top-12,[(0,.7,'silver'),(.7,.7,'silver')],6)


def _meter(f,u,v,h,sweep):
    # A recessed bakelite instrument with a needle pinned below the stop.
    f.lathe(u,v,h,[(0,8,'iron'),(1,8,'wr_zinc'),(2,7,'rb_gasket'),
                   (2.6,6,'rb_lip')],14)
    for i in range(9):
        a=.36+i*.31
        f.bar((u+3.7*cos(a),v+2.72,h-1+3.7*sin(a)),
              (u+5.1*cos(a),v+2.72,h-1+5.1*sin(a)),.29,'iron')
    f.bar((u,v+2.95,h-2),(u+4*cos(sweep),v+2.95,h-2+4*sin(sweep)),.45,'nt_rust',5)
    f.lathe(u,v+2.6,h-2,[(0,.93,'rb_gasket'),(.75,.93,'iron')],7)


def _danger(f,u,v,h):
    # Recessed riveted high-voltage warning, no extra location text.
    # Face +V. The winding of _Frame's local U/Z plane is preserved.
    f.box(u-11,v,h-10,u+11,v+.75,h+11,'wr_zinc')
    for z in (-8,9):
        for x in (-9,9):
            f.lathe(u+x,v+.75,h+z,[(0,.46,'iron'),(.49,.46,'iron')],5)
    for a,k,key in ((.91,1,'rb_gasket'),(1,.81,'nt_flag')):
        f.s.facet([f.pt(u+x*k,v+a,h+z*k) for x,z in ((-10,-8),(10,-8),(0,10))],key)
    for poly in (((-2,0),(0,5),(2,5)),((-2,0),(1,-1),(2,1)),((1,-1),(2,1),(-1,-5))):
        pts=[f.pt(u+x,v+1.13,h+z) for x,z in poly]
        f.s.facet(pts,'iron');f.s.facet(pts[::-1],'iron')


def _exposed(f,u,v):
    # One telephone junction door has lost its cover. Short coloured pairs
    # hang from the terminal rail. Nothing protrudes into the walking line.
    f.box(u-13,v,36,u+13,v+1,65,'rb_gasket')
    for x in (-13,12):
        f.box(u+x,v,36,u+x+1,v+3,65,'wr_zinc')
    for z in (36,64):f.box(u-13,v,z,u+13,v+3,z+1,'wr_zinc')
    for j in range(5):
        x=u+(j-2)*4
        f.box(x-1.7,v+1,55,x+1.7,v+2,60,'rb_lip')
        f.lathe(x,v+2,58,[(0,.8,'iron'),(.5,.8,'iron')],6)
        pts=[(x,v+1.8,55),(x+sin(j)*2,v+3,51),(x-2,v+4,47),(x-1+j*.6,v+2,40-j)]
        for a,b in zip(pts,pts[1:]):f.bar(a,b,.56,('nt_rust','wr_zinc','rb_rim')[j%3],6)

def _cabinet(f,w,d,h,tag):
    B=f.box
    B(-w+3,-d+3,0,w-3,d-3,9,'wc_plinth')
    B(-w+2,-d+2,9,w-2,d-4,h-6,'wr_skirt')
    B(-w+1,-d+1,h-6,w-1,d-1,h-4,'iron')
    B(-w,-d,h-4,w,d,h-1,'wr_zinc')
    for i in (-1,1):
        B(i*w-1,-d+2,h-4,i*w+1,d-2,h,'iron')
    doors=3 if w>60 else 2
    for i in range(doors):
        a=-w+3+(2*w-6)*i/doors
        b=-w+3+(2*w-6)*(i+1)/doors
        _door(f,a,b-1,d,h-9,'wc_metal' if tag=='lines' else 'rb_housing',1 if i%2 else -1)
    # Cable entry at the side, rubber gland and zinc conduit.
    for side in (-1,1):
        x=(w-1)*side
        for offset in (-.27,.27):
            y=offset*d
            f.bar((x,y,8),(x,y,h*.68),1.8,'iron',6)
            for z in (13,38,h*.68):
                f.bar((x,y,z-1),(x,y,z+1),2.3,'wr_zinc',7)
        B(x-1,-d*.51,h*.68,x+1,d*.51,h*.86,'wr_zinc')
    if tag=='power':
        _danger(f,0,d-2,50)
        _meter(f,-45,d-2,59,2.57)
    if tag=='lines':_exposed(f,-20,d-2)
    if tag!='plant':return
    for i in (-1,1):_meter(f,41*i,d-2,58,1.23+i)
    f.box(-12,d-2,36,9,d,63,'wr_skirt')
    for i in range(5):f.box(-10,d,40+i*4,7,d+1,41+i*4,'wc_metal')
    # Folded shade fins over the instrument bank at the research site.
    for i in range(8):
        B(-45,-d,28+i*6,45,-d+2,30+i*6,'wr_zinc')


def _freight(f,w,d,h):
    B=f.box
    B(-w+1,-d+1,0,w-1,d-1,10,'wr_skirt')
    B(-w+3,-d+4,10,w-3,d-12,h-5,'wr_oak')
    for i in (-1,1):
        for j in (-1,1):
            x,y=(w-3)*i,(d-4)*j
            B(x-2,y-2,8,x+2,y+2,h-2,'wc_metal')
    for k in range(3):
        z=10+k*31
        B(-w+2,-d+2,z,w-2,d-1,z+3,'iron')
        for j in range(3):
            a=-56+j*38
            b=a+35
            height=(21,27,23)[(j+2*k)%3]
            B(a,d-12,z+3,b,d-2,z+height,'wr_oak' if j!=1 else 'wood')
            B(a+1,d-2,z+height-4,b-1,d-1,z+height-2,'wr_skirt')
            B(a+13,d-1,z+height-8,b-13,d,z+height-6,'iron')
    B(-w+1,-d+2,h-6,w-1,d-2,h-3,'wood')
    # Potbelly in the torn canvas. Its hem curls upwards near one corner.
    def p(i,j):
        u=-w+2+(w*2-4)*i/12
        sag=5*sin(.78*i)+2*cos(1.8*i)
        return f.pt(u,(-d+1,d-1,d+1+1.4*sin(i),d+1.8*cos(i))[j],
                    (h,h,h-11,h-31+sag+1.4*(i-5))[j])
    for i in range(12):
        for j in range(3):
            if j==2 and i in (1,2):continue
            pts=(p(i,j),p(i,j+1),p(i+1,j+1),p(i+1,j))
            f.s.facet(pts,'scare_cp_tarp')
            if j:f.s.facet(pts[::-1],'wr_skirt')
    for u in (-42,40):
        f.bar((u,d+3,8),(u,d+3,105),1.5,'rb_rim',4)
        f.bar((u,d+3,105),(u,d-1,h+1),1.55,'rb_rim',4)
        f.bar((u,d-1,h+1),(u,-d+2,h+1),1.6,'rb_rim',4)
        B(u-2,d+1,36,u+2,d+4,41,'silver')


def _repair(f,w,d,h):
    B=f.box
    B(-w+1,-d+1,0,w-1,d-1,7,'wc_plinth')
    B(-w+4,-d+5,7,w-4,d-5,h-7,'wr_skirt')
    for u in range(-35,36,7):
        B(u-1.5,-d+3,7,u+1.5,-d+5,h-7,'wc_metal')
    for i in (-1,1):
        x=i*(w-3)
        B(x-2,-d+1,7,x+2,d-1,h,'wc_metal')
        for v in (-d+2,d-2):
            f.bar((-w+3,v,h-2),(w-3,v,h-2),2.4,'wr_zinc',5)
        for position in (i*10,i*28):
            B(position-7,d-5,9,position+7,d-3,h-9,'wr_oak')
        B(-w+2,d-3,49+i*32,w-2,d,54+i*32,'wc_metal')
    # Timber bracing and steel strap ends on the service side.
    f.bar((-37,d,20),(37,d,81),3.1,'wood',4)
    f.bar((37,d,20),(-37,d,81),2.2,'iron',4)
    for x in (-35,35):
        for z in (20,82):f.lathe(x,d,z,[(0,1.6,'wr_zinc'),(3.1,1.6,'wr_zinc')],6)
    B(-w+1,-d+2,h-7,w-1,d-2,h-3,'iron')
    B(-w+2,-d+3,h-3,w-2,d-3,h,'wr_zinc')


def install(s):
    if s.chapter not in SITES or any(o.group=='verge' for o in s.boxes):return
    old=s.group,s.tier
    try:
        s.group,s.tier='verge',0
        for x,y,W,D,h,turn,tag in SITES[s.chapter]:
            a,b=W//2,D//2
            s.box(x-a,y-b,0,x+a,y+b,h,HIDE,structural=True)
            w,d=(b,a) if turn else (a,b)
            f=_Frame(s,x,y,turn)
            if tag=='supply':_freight(f,w,d,h)
            elif tag=='repair':_repair(f,w,d,h)
            else:_cabinet(f,w,d,h,tag)
    finally:
        s.group,s.tier=old

