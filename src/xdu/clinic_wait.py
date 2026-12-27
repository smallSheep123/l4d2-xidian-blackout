"""Hospital south block, ground floor. Fittings inferred for atmosphere.

Coordinate frame is anchored to the existing 192 HU corridor. No collision,
messages, new textures, operational equipment or changes of room use.
Install immediately after clinic_floors.install(s) in scenario.assemble().
"""
from math import cos, sin, pi
from . import uv


class _Run:
    """Coordinates along the wall, inward from its finished face, floor Z."""
    def __init__(self,s,wall,across=False):
        self.s=s
        self.x,self.y=s.cores['hospital'][:2]
        self.wall=wall
        self.across=across
        self.flip=(wall>0)!=across

    def xyz(self,u,d,h):
        v=self.wall-d if self.wall>0 else self.wall+d
        if self.across:u,v=v,u
        return self.x+u,self.y+v,h

    def panel(self,points,key):
        q=tuple(self.xyz(*p) for p in points)
        self.s.facet(q[::-1] if self.flip else q,key)

    def section(self,a,b,key,front=None):
        """Closed extrusion. In the profile's frame, a is the rear cap."""
        self.panel(a,key)
        self.panel(b[::-1],front or key)
        for i in range(len(a)):
            self.panel([a[i-1],b[i-1],b[i],a[i]],key)

    def along(self,l,r,profile,key):
        self.section([(l,*p) for p in profile],[(r,*p) for p in profile],key)

    def box(self,l,b,z,r,t,h,key):
        self.along(l,r,((b,z),(t,z),(t,h),(b,h)),key)

    def cap(self,l,b,z,r,t,h,clip,key,front=None):
        # A pressed piece seen face on. Clip only the four outer corners.
        ring=[(l,z+clip),(l,h-clip),(l+clip,h),(r-clip,h),
              (r,h-clip),(r,z+clip),(r-clip,z),(l+clip,z)]
        self.section([(u,b,v) for u,v in ring],[(u,t,v) for u,v in ring],key,front)

    def pipe(self,path,r,key,n=6):
        """Continuous horizontal handrail including its bent wall returns."""
        rows=[]
        for i,p in enumerate(path):
            a=path[max(0,i-1)]
            b=path[min(i+1,len(path)-1)]
            du,dd,_=uv.unit(uv.sub(b,a))
            rows.append([(p[0]-r*dd*cos(2*pi*k/n),p[1]+r*du*cos(2*pi*k/n),
                          p[2]+r*sin(2*pi*k/n)) for k in range(n)])
        # Both ends terminate inside the solid wall backing.
        for a,b in zip(rows,rows[1:]):
            for i in range(n):
                self.panel([a[i-1],b[i-1],b[i],a[i]],key)

    def stud(self,x,d,z,key='wr_zinc',r=.48):
        self.panel([(x+r*cos(i*pi/3),d,z+r*sin(i*pi/3)) for i in range(6)],key)

    def scuff(self,x,d,z,w,key='wc_metal'):
        self.panel([(x,d,z),(x+w*.74,d,z+.5),(x+w,d,z+1),
                    (x+.22*w,d,z+.9)],key)


def _handrail(f,l,r,torn=False):
    # Wall plate, rubber trolley strip with a chamfered nose, wooden grip.
    # Anchor spacing is about 1.5 metres. End bends actually return to the
    # wall: the open cut end of a rod would be in view down this corridor.
    f.box(l+1,0,31,r-1,1.15,38,'wc_metal')
    shape=((1,31.65),(2.25,31.65),(2.85,32.6),(2.85,36.35),(2.2,37.3),(1,37.3))
    if torn:
        # Short peeled section. The two bolt holes sit on the exposed
        # backing and the handrail above is still supported by its posts.
        x=r-55
        f.along(l+2,x,shape,'sage')
        f.along(x+32,r-2,shape,'sage')
        f.section([(x-1,*p) for p in shape],
                  [(x+19+.4*(z-34),d+2.4,z-1.9) for d,z in shape],'sage','wr_zinc')
        for u in (x+21,x+29):
            f.stud(u,1.35,35,'iron',.58)
        f.scuff(x+6,1.31,36.2,11,'wc_sill')
    else:
        f.along(l+2,r-2,shape,'sage')
    for a in (l,r-3):
        f.box(a,.1,31.4,a+3,3.15,37.6,'wr_zinc')
        f.stud(a+1.5,3.3,34.6,'wc_metal')
    steps=max(1,round((r-l-20)/58))
    for j in range(steps+1):
        u=l+10+j*(r-l-20)/steps
        f.along(u-.86,u+.86,((0,38),(1.2,38),(4.9,40.7),
                              (4.9,42.5),(3.4,42.5),(0,39.4)),'wr_zinc')
    f.pipe([(u,d,42.7) for u,d in ((l+1.4,0),(l+1.4,1.9),
            (l+2.25,3.35),(l+4,4.1),(r-4,4.1),
            (r-2.25,3.35),(r-1.4,1.9),(r-1.4,0))],
           1.16,'wr_oak',8)
    if r-l>144:
        f.scuff(l+17,2.97,33,23,'wr_zinc')


def _opening(f,c):
    # Original steel lintel, sign and door opening stay in place. One
    # narrow liner turns 12 HU into each reveal. Protect the trolley side
    # only below elbow height. Leave the 76 HU portal and floor uncut.
    for side in (-1,1):
        edge=c+side*38
        def part(u,b,z,U,t,h,key):
            a,d=sorted((edge+side*u,edge+side*U))
            f.box(a,b,z,d,t,h,key)
        part(0,0,6,5,1.6,112,'wr_zinc')
        part(5,0,17,6,1,110,'wc_metal')
        part(-.55,-13,6,0,1.4,112,'wc_return')
        part(-.4,1.32,7,4.85,2.15,35,'wc_metal')
        for z in (12,31,86):
            f.stud(edge+side*2.3,2.29 if z<=35 else 1.78,z,
                   'wr_zinc' if z<=35 else 'wc_metal')
    f.box(c-43,0,112,c+43,1.85,113.7,'wc_metal')
    f.box(c-43,0,113.7,c+43,2.24,114,'wr_zinc')
    # The fitted sign is between z114 and 122 and projects two units.
    f.box(c-30.2,0,122,c+30.2,2.5,123.2,'wc_sill')


def _seat_bank(f,first):
    """Three wall-folding seats, clipped pans and a shared steel support."""
    f.box(first-11,0,19,first+65,1,24,'wc_metal')
    f.box(first-11,0,43,first+65,1,46,'wr_zinc')
    for j in range(3):
        a=first+j*27
        f.cap(a-11.4,.85,21,a+11.4,2.1,51.2,2.3,'wr_zinc','sage')
        for z in (44.7,46.25,47.8):
            # Tapered ventilation cuts in the exposed portion of each back.
            f.panel([(a-6.3,2.26,z),(a+5.9,2.26,z),
                     (a+6.3,2.26,z+.73),(a-6,2.26,z+.73)],'wc_metal')
        for k in (-1,1):
            u=a+10.35*k
            f.along(u-.8,u+.8,((.5,17.2),(4.1,17.2),(6.6,20),(5.6,25),(.5,25)),'wc_metal')
            f.stud(u,6.73,20.7,'wr_zinc',.86)
        # The folded seat leans away from the second steel crossbar.
        def rim(shift):
            return [(a+x,5.4-(z-21)*.091+shift,z) for x,z in
                    ((-10,21),(-10,39),(-8,41.2),(8,41.2),(10,39),
                     (10,21),(8.8,19.8),(-8.8,19.8))]
        f.section(rim(-.98),rim(.58),'wr_zinc','wc_metal')
        f.cap(a-3.6,5.75,21.5,a+3.6,6.6,24,.66,'wr_zinc')
        f.box(a-2.8,6.56,22.1,a+2.8,6.84,23.23,'iron')
        for k in (-1,1):
            f.panel([(a+k*5.7+dx,5.4-(z-21)*.091+.72,z)
                     for dx,z in ((-.65,26),(.65,26),(.65,37),(-.65,37))],'wr_zinc')
    f.scuff(first-4,2.28,49,7,'wc_sill')


def _charts(f,x):
    # Shallow open pockets at the entrance, one with a slightly lifted
    # corner. Clip, bare rail at right and one sheet missing from the row.
    f.cap(x-33,0,53,x+33,.84,84,1.85,'wc_metal','wr_zinc')
    f.box(x-31,.8,54,x+31,1.45,55.2,'iron')
    for center in (x-21,x,x+21):
        f.box(center-9.1,.85,55,center+9.1,1.24,81.25,'wc_return')
        f.box(center-9.35,1.2,77.5,center+9.35,1.88,81.4,'wr_oak')
        if center!=x+21:
            left=center-7.5
            f.box(left,1.26,56,left+15,1.89,78.8,'paper')
            f.box(left+1,1.9,74.1,left+14,2.1,75,'sage')
            for j in range(5):
                f.panel([(a,2.02,z-j*1.4)for a,z in
                         ((left+1,71.9),(left+10+j%2*2,71.9),
                          (left+10+j%2*2,72.3),(left+1,72.3))],'wc_return')
        f.cap(center-2.96,1.81,77.1,center+2.96,2.52,80.2,.54,'wc_metal')
        f.box(center-2,2.49,77.3,center+2,2.82,78,'silver')
        f.box(center-9.6,1.1,54.8,center+9.6,3.13,56,'wc_metal')
        f.box(center-9.6,3.13,55,center+9.6,3.73,62.6,'sage')
        for dx in (-9.52,8.78):
            f.box(center+dx,.81,55.1,center+dx+.74,3.4,62.4,'wr_zinc')
        f.stud(center,3.85,60,'silver')
    for side in (-1,1):
        f.stud(x+31.1*side,1,82.1,'iron',.74)


def _wash(f,x):
    # Manual pump, dark sight strip, lever and catch tray below it.
    f.cap(x-5,0,56,x+5,3.8,72,1.45,'wc_metal')
    f.cap(x-4.6,3.6,58,x+4.6,5.62,71.65,1.2,'wc_sill')
    f.cap(x-1,5.5,61,x+1,5.85,69,.69,'wc_smoke')
    f.box(x-3.25,1.86,54,x+3.25,5.63,58,'sage')
    f.box(x-1,3.33,52.58,x+1,4.93,54,'wr_zinc')
    f.box(x-5,0,47,x+5,5.8,48,'wc_metal')
    f.box(x-5,5.8,47.4,x+5,6.38,49,'wr_zinc')


def _vent(f,x):
    f.cap(x-21,0,104,x+21,1.35,120,1.55,'wr_zinc')
    f.box(x-19,1.22,105.5,x+19,1.64,118.5,'iron')
    for z in (107.3,109.6,111.9,114.2,116.5):
        f.along(x-18,x+18,((1.6,z),(2.69,z-.82),(2.69,z-.1),(1.6,z+.68)),'wc_return')


def install(s):
    if s.chapter!=11 or any(g=='clinic_wait' for g,_,_,_ in s.surfaces):
        return
    previous=s.group,s.tier
    s.group,s.tier='clinic_wait',0
    try:
        north,south=_Run(s,96),_Run(s,-96)
        for f in (north,south):
            for c in (-493,493):
                _opening(f,c)
        # Keep the existing water dispenser and bin on the north wall.
        # The scuffed run faces the original shoe and transfer traces.
        _handrail(north,-666,-557)
        _handrail(south,-823,-557,True)
        _handrail(south,-428,-177)
        _seat_bank(north,-419)
        _handrail(north,-327,-179)
        _wash(north,-558)
        _charts(south,-618)
        _vent(north,-777)
        _vent(south,-205)
        # Waiting positions and the queue outside the east rooms stay away
        # from the central crossing. Never cover the existing notice board.
        _handrail(south,181,426)
        _handrail(north,175,429)
        _handrail(south,553,797)
        _wash(south,563)
        _vent(north,250)
        _handrail(_Run(s,-130,True),127,373)
        _handrail(_Run(s,130,True),220,373)
        _handrail(_Run(s,-130,True),-367,-246)
        # Same clipboard, origin and pose convention as the existing floor
        # clipboard beside the filing box. Only one addition to that trail.
        s.prop('clipboard','models/props_interiors/clipboard01.mdl',
               *south.xyz(-759,28,6),23)
    finally:
        s.group,s.tier=previous

