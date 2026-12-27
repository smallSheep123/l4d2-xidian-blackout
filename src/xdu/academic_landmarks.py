"""Street faces of the four teaching chapters. No arrows or route blockers.

Refer to the university's GIS views, the library panorama and the campus
photo set (B, D, E, Xinyuan, library). Profiles and fittings are inferred
from the photographs. The clock itself belongs to dial_depth, and the
library stair and its suspended canopy to academic_way.
"""
from functools import lru_cache
from math import cos, sin, tau

from .fixtures import rod


@lru_cache(None)
def _letter(c):
    """Outline the type at build time. Cut out the counters and extrude the
    actual strokes, including the returns visible under a projecting sign.
    No lettering sprite and no run-time font are required.
    """
    from PIL import Image,ImageDraw,ImageFont
    import numpy as np
    import shapely as geo
    font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',100)
    im=Image.new('L',(140,148))
    ImageDraw.Draw(im).text((8,0),c,font=font,fill=255)
    runs=[]
    for i,row in enumerate(np.array(im)>125):
        for u,v in np.flatnonzero(np.diff(np.r_[False,row,False])).reshape(-1,2):
            runs.append(geo.box(int(u),-i-1,int(v),-i))
    outline=geo.simplify(geo.unary_union(runs),1.05,preserve_topology=True)
    x,z,X,H=outline.bounds
    def point(p):
        return (p[0]-(x+X)/2)/(H-z),(p[1]-z)/(H-z)
    triangles=[]
    for poly in geo.constrained_delaunay_triangles(outline).geoms:
        p=list(map(point,poly.exterior.coords[:-1]))
        triangles.append(p[::-1] if poly.exterior.is_ccw else p)
    edges=[]
    for poly in geo.get_parts(outline):
        for i,ring in enumerate((poly.exterior,*poly.interiors)):
            p=list(map(point,ring.coords))
            if ring.is_ccw != (i==0):p.reverse()
            edges.extend(zip(p,p[1:]))
    return triangles,edges


class _Wall:
    """Local coordinates run to the viewer's right, out from the wall, up."""
    def __init__(self,s,x,y,face):
        self.s,self.x,self.y=s,x,y
        self.a,self.b=((-1,0),(1,0),(0,-1),(0,1))[face]

    def p(self,u,d,h):
        return (round(self.x-self.b*u+self.a*d,4),
                round(self.y+self.a*u+self.b*d,4),h)

    def slab(self,l,b,z,r,t,h,m):
        a,q,_=self.p(l,b,z)
        A,Q,_=self.p(r,t,h)
        o=self.s.box(min(a,A),min(q,Q),z,max(a,A),max(q,Q),h,m)
        o.full=o.visual_only=True

    def pipe(self,a,b,r,m='wr_zinc'):
        rod(self.s,self.p(*a),self.p(*b),r,m,4)

    def relief(self,text,d,z,h,pitch,depth,key='iron',edge='nic_bronze'):
        for j,c in enumerate(text):
            cx=(j-(len(text)-1)/2)*pitch
            def pt(q,v):
                return self.p(cx+q[0]*h,d+v,round(z+q[1]*h,4))
            triangles,edges=_letter(c)
            for tri in triangles:
                self.s.facet([pt(q,depth) for q in tri],key)
            for a,b in edges:
                self.s.facet((pt(a,0),pt(a,depth),pt(b,depth),pt(b,0)),edge)

    def light(self,u,d,z,hue,radius):
        self.s.pools.append((*self.p(u,d,z),hue,radius))


def _b(s):
    """Protruding two-storey studio windows over the B passages."""
    s.group='b'
    # The western cream return is blank between the corner and stair glass.
    # Keep the letter off the glass and well above the working colonnade.
    w=_Wall(s,-2128,-994,0)
    w.slab(-91,0,201,91,7,762,'lv_limestone')
    w.slab(-91,7,208,91,11,218,'wr_zinc')
    w.relief('B',7,254,108,0,10,'nic_bronze','iron')
    w.slab(-41,7,372,41,16,376,'iron')
    w.slab(-36,9,370,36,14,372,'silver')
    w.light(0,39,354,(72,68,54),179)
    for i in (0,1):
        # The side studio bays have different spans in plan.
        x,y,W=((-1768,-867,284),(2072,-771,322))[i]
        w=_Wall(s,x,y,3)
        for z,Z in ((217,469),(493,749)):
            for j in range(1,8):
                q=round((j-4)*W/4)
                w.slab(q-3,0,z,q+3,11,Z,'wc_metal' if j%2 else 'silver')
            for h in (z+65,z+170):
                w.slab(-W,11,h,W,14,h+4,'iron')
            # Short intermediate panes on the opening lights, rather than
            # a second glazed wall drawn over the existing patterned glass.
            for j in (-3,-1,2):
                q=round((j+.5)*W/4)
                w.slab(q-2,1,z+69,q+2,11,z+170,'iron')
        w.slab(-W+8,0,469,W-8,11,493,'lv_limestone')
        w.slab(-W-9,11,469,W+9,29,493,'lv_limestone')
        w.slab(-W-9,23,466,W+9,29,469,'wr_zinc')
    # The overhead link is the roof of the real western entry stair. Expose
    # its cross framing and a recess without narrowing the landing.
    w=_Wall(s,-872,-1246,0)
    for u in (-80,-27,27,80):
        w.slab(u-3,0,322,u+3,504,333,'wc_metal')
    for a in (50,228,404):
        w.slab(-103,a,313,103,a+6,322,'wr_zinc')
        w.slab(-31,a-2,309,31,a+4,313,'iron')
        w.slab(-28,a-1,307,28,a+3,309,'tube' if a!=228 else 'silver')
    w.light(0,400,291,(61,70,69),197)


def _library(s):
    s.group='lib'
    # Upper east corner of the stone wing. Both street returns are visible
    # in the university photograph. Stay between the strip window and coping.
    for x,y,side in ((1424,3130,1),(1256,2960,2)):
        w=_Wall(s,x,y,side)
        w.slab(-152,7 if side==1 else 2,791,152,14,894,'lv_limestone')
        w.slab(-152,14,793,152,16,797,'wr_zinc')
        w.relief('图书馆',14,810,70,86,8)
        w.light(0,102,840,(65,61,49),268)
    # The west B entrance already has a sloping canopy and its own ties.
    # Suspend a low fascia from its leading edge. This can be read from the
    # north approach, before reaching the upper flight beneath the canopy.
    w=_Wall(s,-2856,2514,0)
    w.slab(-127,-6,216,127,6,221,'wr_zinc')
    w.slab(-125,-4,221,125,4,282,'wc_metal')
    w.slab(-126,-5,282,126,6,285,'silver')
    w.relief('图书馆',4,228,46,66,6,'birch','nic_bronze')
    w.light(0,58,255,(75,72,59),189)
    # The route passes *under* the drum. Add proper curved steel returns
    # and radial rails beneath its canopy, not more surface art overhead.
    x,y=608,2240
    def polar(i,r,h):
        a=i*tau/32
        return (x+r*cos(a),y+r*sin(a),h)
    for i in range(-4,5):
        if i<4:
            for r in (640,816):
                rod(s,polar(i,r,142),polar(i+1,r,142),7.08,'wr_zinc',4)
        if i:
            rod(s,polar(i,581,136),polar(i,833,136),6,'silver',4)
    for y in (2051,2429):
        for d in (-1,1):
            rod(s,(1297,y+9*d,101),(1297,y+56*d,141),4,'wr_zinc',4)
        w=_Wall(s,1297,y,1)
        for d in (-1,1):
            w.slab(-20,13*d-3,129,20,13*d+3,139,'silver')
            w.slab(16*d-3,-10,129,16*d+3,10,139,'silver')
    # Deep white fins on the outer glass chords. These stay above the
    # awning and follow the same radii as the existing flush white bands.
    for i in range(-5,6):
        rod(s,polar(i,665,190),polar(i,665,908),13,'stone',4)
        for z in (192,547,905):
            rod(s,polar(i,643,z),polar(i,666,z),8,'silver',4)


def _east_portals(s):
    s.group='e'
    for x,y,W in ((-4031,-1888,140),(-872,-1816,303)):
        # Below the glazing a steel portal already carries the ceiling. Set
        # a deep finned reveal on top of it, not across either open passage.
        w=_Wall(s,x,y,2)
        w.slab(-W,2,235,W,8,758,'ed_cold')
        for v in (-W,-W//2,0,W//2,W):
            w.slab(v-4,8,235,v+4,26,758,'silver')
        for z in (237,367,497,627,750):
            w.slab(-W-5,26,z,W+5,31,z+7,'wr_zinc')
        for v in (-W-15,W+15):
            w.slab(v-7,2,235,v+7,56,758,'brick')
        for u in range(-W+20,W,45):
            w.slab(u-3,22,234,u+3,86,243,'wr_zinc')
        for a in (39,60,81):
            w.slab(-W-19,a,243,W+19,a+5,253,'ws_brick')
        # Paired slats are fixed *between* the two ceiling beams.
        for d in (-80,-89,-98,-107,-116):
            u,v=(-93,164) if x==-4031 else (-238,246)
            w.slab(u,d,194,v,d+4,210,'wr_oak')
    w=_Wall(s,-4390,-1888,2)
    w.slab(-64,2,234,64,15,375,'ws_brick')
    w.relief('E',15,257,88,0,9,'lv_limestone','wr_zinc')
    w.light(0,64,282,(68,59,43),183)


def _tower_entry(s):
    s.group='d'
    # The projecting black clock already has hands, four dial faces and a
    # metal underside. Continue the corner caps down the tower, including
    # the east face that a player actually sees on the stair from E.
    for b in (-1,1):
        w=_Wall(s,-4539,-520+b*129,1)
        w.slab(-4,-4,178,4,4,1569,'wr_zinc')
        for h in range(254,1569,180):
            w.pipe((0,0,h),(-b*14,-23,h),3,'silver')
    # A steel hood above the *actual* upper door on the east landing. The
    # enamel over the lintel, path on the balcony and exterior flight remain.
    w=_Wall(s,-4389,142,1)
    w.slab(-119,0,392,119,193,399,'glazing')
    w.slab(-124,193,384,124,201,401,'wr_zinc')
    for u in (-115,-39,39,115):
        w.slab(u-3,0,383,u+3,193,392,'silver')
    for u in (-112,112):
        w.slab(u-4,0,434,u+4,11,458,'iron')
        w.pipe((u,9,449),(u,172,399),2.4,'wc_metal')
    w.slab(-37,134,378,37,150,392,'wc_metal')
    w.slab(-32,137,376,32,147,378,'tube')
    w.light(0,144,364,(46,59,65),176)
    # Cast D on the south return visible from the flight itself.
    w=_Wall(s,-4272,23,2)
    w.slab(-66,0,382,66,8,474,'ed_mesh')
    w.slab(-66,8,450,66,10,455,'silver')
    w.relief('D',8,395,48,0,6,'iron','silver')


def _xinyuan(s):
    s.group='xy1'
    # The corner stair glazing wraps the southwest turn of the entrance.
    # The wall below has the working west doorway and the room diagram.
    for x,y,side,W in ((-2964,1087,0,140),(-2824,947,2,140)):
        w=_Wall(s,x,y,side)
        w.slab(-W,4,210,W,34,1008,'ed_glass')
        for u in (-W,-70,0,70,W):
            runs=((210,396),(412,604),(620,812),(828,1008)) if side==2 else ((210,1008),)
            for z,h in runs:
                w.slab(u-3,34,z,u+3,46,h,'silver')
        for z in (210,412,620,828,998):
            w.slab(-W-2,46,z,W+2,58,z+9,'wr_zinc')
        for z in (307,490,694,903):
            w.slab(-W,34,z,W,40,z+5,'silver')
        w.slab(-W,4,1008,W,65,1023,'stone')
        w.slab(-W,4,194,W,45,210,'wc_metal')
    w=_Wall(s,-2964,947,0)
    w.slab(0,0,194,46,46,1008,'wc_metal')
    w.slab(0,0,1008,65,65,1023,'stone')
    # A deep reveal over the central opening, not across the map to its side.
    w=_Wall(s,-2964,1379,0)
    w.slab(-128,2,173,128,84,182,'wr_zinc')
    w.slab(-128,76,182,128,84,246,'lv_limestone')
    w.slab(-130,73,246,130,87,250,'wc_metal')
    w.relief('信远楼',84,191,46,65,6,'nic_bronze','iron')
    for u in (-114,114):
        w.pipe((u,5,282),(u,79,242),2.3)
        w.slab(u-5,4,268,u+5,8,295,'silver')
    w.light(0,119,223,(68,62,50),185)
    s.group='xy2'
    # The bridge to the second wing spans the open west mouth. Attach
    # vertical stone ribs to its high north bar and shade the inside walk.
    w=_Wall(s,-710,4016,2)
    for u in (-366,-200,-34,132,298):
        w.slab(u-12,2,177,u+12,36,1004,'lv_limestone')
        w.slab(u-8,36,177,u+8,38,1004,'wc_return')
    for z in (210,612,994):
        w.slab(-425,38,z,444,64,z+8,'stone')
    w=_Wall(s,-178,4016,2)
    for u in (-61,-30,0,30,61):
        w.slab(u-3,-154,181,u+3,0,193,'silver')


def install(s):
    if s.chapter not in (7,8,9,10) or getattr(s,'academic_landmarks',False):
        return
    state=s.group,s.tier
    start=len(s.boxes),len(s.surfaces)
    try:
        s.tier=1
        if s.chapter==7:_b(s)
        if s.chapter==8:_library(s)
        if s.chapter==9:
            _east_portals(s)
            _tower_entry(s)
        if s.chapter==10:_xinyuan(s)
        s.academic_landmarks=(len(s.boxes)-start[0],len(s.surfaces)-start[1])
    finally:
        s.group,s.tier=state
