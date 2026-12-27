"""Chapter two, from the east concourse to the training hall.

The three bays are specified in chapter-local coordinates. None of the
equipment projects into the openings. Keep the visitor route and its floor
paint clear even at the diagonal turn in the annex.
"""
from math import cos, sin, pi

from source import HIDE
from .indoor_depth import _Bay


class _Hall(_Bay):
    def __init__(self, s, x=0, y=0, z=0):
        self.s = s
        self.origin = x, y, z

    def point(self, u, v, z):
        x, y, h = self.origin
        return x + u, y + v, h + z

    def solid(self, x, y, z, X, Y, Z):
        self.s.box(*self.point(x,y,z), *self.point(X,Y,Z), HIDE, structural=True)

    def wheel(self, x, y, r):
        # Rubber castor with a pressed steel boss. Axle runs along Y.
        for radius, w, tread, end in ((r, 1.25, 'bike_rubber', 'black'),
                                      (.48*r, 1.6, 'iron', 'silver')):
            a = [(x+radius*cos(i*pi/4), y-w, r+radius*sin(i*pi/4)) for i in range(8)]
            b = [(u, y+w, v) for u, _, v in a]
            self.face(a, end, (0,-1,0))
            self.face(b, end, (0,1,0))
            if radius == r:
                for i in range(8):
                    self.face((a[i-1], b[i-1], b[i], a[i]), tread,
                              (cos((i-.5)*pi/4), 0, sin((i-.5)*pi/4)))

    def strut(self, a, b, width, depth, material):
        # Folded support in a plane parallel to XZ.
        x, y, z = a
        X, Y, Z = b
        assert y == Y and z < Z
        p = [(x-width,y-depth,z), (x+width,y-depth,z),
             (X+width,y-depth,Z), (X-width,y-depth,Z)]
        q = [(u,y+depth,w) for u,_,w in p]
        self.face(p, material, (0,-1,0))
        self.face(q, material, (0,1,0))
        for i, sign in ((1,1), (3,-1)):
            self.face((p[i], p[(i+1)%4], q[(i+1)%4], q[i]),
                      material, (sign,0,0))


def _lamp(s, x, y, z, length, width, colour, radius, *, flush=True):
    # The optical grille needs its own fitted projection. The side returns
    # stay opaque on both live and dead fittings.
    l, b, r, t = x-length//2, y-width//2, x+length//2, y+width//2
    _Hall(s).slab(l-2,b-2,z-5,r+2,t+2,z,'iron',omit=(5,) if flush else ())
    if colour:
        s.skin(l,b,z-6,r,t,z-5,'tube',(4,),'fit')
        s.pools.append((x,y,z-24,colour,radius))
    else:
        s.skin(l,b,z-6,r,t,z-5,'lv_vent',(4,),'fit')


def _desk(s):
    # Photograph of the temporary check desk: a dark skirt, log and pump.
    # Set the writing surface well back on the bench side, away from the
    # existing supply desk in the opposite bay.
    f = _Hall(s, 3060, 2276, 4)
    f.solid(-20,-49,0,20,49,36)
    f.slab(-22,-52,33,22,52,36,'iron',top='wood')
    for x in (-17,17):
        for y in (-46,46):
            f.slab(x-1.4,y-1.4,0,x+1.4,y+1.4,33,'iron',omit=(4,5))
    for y in (-47,47):
        f.slab(-17,y-1,6,17,y+1,8,'iron',omit=(0,1))
    # Folded fabric, with a loose lower corner.
    for j in range(10):
        y = -50 + j*10
        a, b = (20.1,21.9) if j%2 else (21.9,20.1)
        q = ((a,y,8+max(0,j-7)*3),(b,y+10,8+max(0,j-6)*3),
             (b,y+10,33),(a,y,33))
        for n in (-1,1):
            f.face(q, 'seat' if j%2 else 'uc_steel', (n,0,0))
    s.prop('clipboard','models/props_interiors/clipboard01.mdl',3061,2293,40,-14)
    s.prop('foldingChair','models/props_interiors/foldingchair.mdl',3016,2294,4,-13)
    s.prop('mug','models/props/cs_office/coffee_mug.mdl',3046,2245,40,26)
    s.prop('papers','models/props_junk/garbage_newspaper001a.mdl',3027,2346,5.7,-29)
    # Flattened dispenser with a tapered neck, nozzle and contrasting label.
    f.slab(6,-39,36,13,-33,45,'paper',omit=(4,))
    f.slab(7,-38,45,12,-34,46,'deskwhite',omit=(4,))
    f.slab(8,-37.5,46,11,-34.5,48,'uc_steel',omit=(4,5))
    f.slab(8,-37,48,15,-35,49,'blue')
    f.slab(13,-38.6,38,13.2,-33.4,42,'sage',omit=(0,2,3,4,5))
    f.slab(-5,-25,36,6,-18,40,'sage',top='deskwhite',omit=(4,))
    f.slab(-3,-23,40,4,-20,40.3,'iron',omit=(4,))


def _fire_cupboard(s, x, y, z):
    """Red twin equipment doors with lock strip and inset viewing panels."""
    f = _Hall(s,x,y,z)
    f.slab(0,-48,0,5,48,102,'iron',omit=(0,4))
    f.slab(5,-44,3,6,44,99,'black',omit=(0,))
    for sign in (-1,1):
        c = sign*22
        f.slab(6,c-21,4,8,c+21,98,'rb_red',omit=(0,))
        f.slab(8,c-12,51,9,c+12,86,'iron',omit=(0,))
        f.slab(9,c-10,53,9.3,c+10,84,'wc_smoke',omit=(0,2,3,4,5))
        for h in (10,14,18):
            f.slab(8,c-13,h,9,c+13,h+1.5,'black',omit=(0,))
        f.slab(8,sign*6-1.5,40,10,sign*6+1.5,49,'silver',omit=(0,))
        f.slab(10,sign*6-1,43,12,sign*6+1,50,'iron',omit=(0,))
    f.solid(0,-48,0,8,48,102)


def _entrance(s):
    f = _Hall(s)
    for y, Y in ((2020,2210), (2224,2350), (2546,2672), (2686,2876)):
        f.slab(2920,y,29,2923,Y,110,'so_pier',omit=(0,4))
        f.slab(2920,y,110,2925,Y,113,'silver',omit=(0,4))
        f.slab(2923,y,29,2924,Y,35,'iron',omit=(0,4))
    # Stay in the return between two mullions. Existing benches are 76 HU
    # long, so keep the doors entirely outside their transverse outlines.
    _fire_cupboard(s,2923,2090,4)
    _desk(s)
    # Two wall-mounted wash lights below it, outside the door reveal.
    for y, colour in ((2286,(159,138,103)),(2610,(102,115,122))):
        _lamp(s,2931,y,126,18,88,colour,243,flush=False)


def _net_standard(s, x, y):
    # Mobile badminton standard. A low counterweight, exposed axle and
    # diagonal gussets distinguish the stored pair from bollards.
    f = _Hall(s,x,y,5)
    f.solid(-18,-10,0,17,10,15)
    f.solid(11,-3,15,16,3,72)
    f.slab(-19,-10,4,18,10,13,'ws_gold')
    f.slab(-18,-8,13,-1,8,15,'iron',top='ws_gold',omit=(4,))
    for v in (-8,8):
        f.wheel(-16,v*1.43,3)
        f.slab(-17,min(v,v*1.35),2,-15,max(v,v*1.35),6,'iron')
        f.slab(12,v-2,0,17,v+2,4,'bike_rubber',omit=(4,5))
        f.strut((-4,v,13),(12,v,30),1,.85,'ws_gold')
    f.slab(11,-2,13,15,2,74,'ws_gold',omit=(4,))
    f.slab(10,-3,13,16,3,32,'ws_gold',omit=(4,))
    f.slab(10,-3,70,16,3,73,'black')
    f.slab(15,-1,64,18,1,66,'silver',omit=(0,))


def _screen(s, x, y):
    # Freestanding blue court divider, fabric stretched on a folding frame.
    f = _Hall(s,x,y,5)
    f.solid(-66,-3,0,66,3,37)
    for u in (-65,65):
        f.slab(u-1,-12,0,u+1,12,2,'iron',omit=(4,))
        f.slab(u-1,-1,2,u+1,1,37,'silver',omit=(4,5))
    f.slab(-66,-1,37,66,1,39,'silver')
    for j in range(8):
        u = -64+16*j
        a = .85 if j%2 else -.85
        q = ((u,a,4),(u+16,-a,4),(u+16,-a,37),(u,a,37))
        for n in (-1,1):
            f.face(q,'blue' if j in (2,6) else 'uc_steel',(0,n,0))
    f.slab(-64,-1,3,64,1,5,'seat',omit=(0,1))


def _under_stands(s):
    _net_standard(s,2143,1171)
    _net_standard(s,2136,1206)
    _screen(s,2226,1147)
    _screen(s,1680,1174)
    for x in (1842,2062):
        _lamp(s,x,1420,133,16,88,(90,102,115) if x==2062 else None,264)
        _lamp(s,x,1274,137,16,80,(125,119,97),253)
    # Shoulder-high stone and rail on the sheltered link. No overlay on
    # either threshold or the crossing itself.
    f = _Hall(s)
    for l,r in ((1664,1668),(2236,2240)):
        for z,h,m in ((1,13,'iron'),(13,60,'so_pier'),(60,63,'silver')):
            f.slab(l,301,z,r,810,h,m,omit=(0 if l<1900 else 1,4))
        f.slab(l-1,301,105,r+1,810,108,'silver',omit=(4,))
    for y in (448,703):
        s.skin(2234,y,115,2240,y+78,140,'lv_vent',(0,),'fit')
    s.prop('water','models/props_interiors/water_cooler.mdl',2221,634,1.7,180)
    f.solid(2213,627,0,2229,641,63)


def _ping(s):
    # One blue table in storage position: two upright halves on the same
    # wheeled chassis. Folded far edge, white centre line, linkage and brace.
    f = _Hall(s,1902,-327,5)
    f.solid(-26,-38,0,26,38,23)
    f.solid(-6,-37,23,6,37,87)
    for v in (-31,31):
        f.slab(-29,v-1.6,6,29,v+1.6,10,'iron')
        for sign in (-1,1):
            u = sign*25
            f.wheel(u,v,3.3)
            f.strut((u,v,10),(4*sign,v,18),1.3,1.3,'iron')
            f.slab(u-1.5,v-1,3,u+1.5,v+1,6,'silver',omit=(5,))
        f.slab(-2,v-2,10,2,v+2,72,'iron',omit=(4,))
    f.slab(-2,-30,12,2,30,15,'silver',omit=(2,3))
    for sign in (-1,1):
        lo,hi = sorted((sign*6,sign*8))
        f.slab(lo,-38,19,hi,38,87,'uc_steel',top='paper')
        x = sign*8
        for y,Y in ((-38,-36.9),(-.4,.4),(36.9,38)):
            f.face(((x*1.025,y,19),(x*1.025,Y,19),(x*1.025,Y,87),
                    (x*1.025,y,87)),'paper',(sign,0,0))
        for z in (19,86):
            f.face(((x*1.025,-36.9,z),(x*1.025,36.9,z),
                    (x*1.025,36.9,z+1),(x*1.025,-36.9,z+1)),'paper',(sign,0,0))
        f.slab(lo,-39,18,hi,39,19,'black')
        for v in (-33,30):
            a,b = sorted((sign*3,sign*6))
            f.slab(a,v,29,b,v+3,79,'silver',omit=(0 if sign<0 else 1,))


def _pad(s, x, y):
    # Chamfered compression pad around the original 36 HU post. Its inner
    # edge meets the column, the outer edge stays inside the existing foot.
    f = _Hall(s,x,y,0)
    ring = ((-17,-20),(17,-20),(20,-17),(20,17),
            (17,20),(-17,20),(-20,17),(-20,-17))
    for z,h,m in ((35,67,'uc_steel'),(67,69,'deskwhite'),
                  (69,78,'seat'),(78,79,'bike_rubber')):
        for i,(u,v) in enumerate(ring):
            a,b = ring[i-1]
            f.face(((a,b,z),(u,v,z),(u,v,h),(a,b,h)),m,(a+u,b+v,0))
    f.face([(u,v,79) for u,v in ring],'bike_rubber',(0,0,1))
    # One stitched seam and two short fastening straps at the back.
    f.slab(20,7,35,20.55,9,78,'seat',omit=(0,4))
    for h in (41,73):
        f.slab(20.55,2,h,21,14,h+2,'bike_rubber',omit=(0,))
        f.slab(21,3,h-.3,21.4,4.5,h+2.3,'iron',omit=(0,))


def _annex(s):
    f = _Hall(s)
    # Keep the bench backs and the painted corner beyond Y=-546 free.
    for y in (-507,-351,-195,-39,117):
        Y = min(262,y+154)
        f.slab(1446,y,53,1450,Y,129,'so_pier',omit=(0,))
        f.slab(1446,y,129,1453,Y,134,'iron',omit=(0,4))
        f.slab(1446,y,48,1451,Y,53,'silver',omit=(0,5))
    f.slab(1446,84,5,1450,180,48,'iron',omit=(0,1,4,5))
    _fire_cupboard(s,1450,132,5)
    # Returned slats and a recessed strip of warm light above the benches.
    f.slab(1446,-509,182,1560,258,199,'black',omit=(0,5))
    for x in range(1450,1552,12):
        f.slab(x,-509,171,x+4,258,182,'wr_zinc',omit=(5,))
    f.slab(1558,-509,170,1565,258,199,'so_pier',omit=(0,5))
    for y in (-398,-198,2,182):
        _lamp(s,1508,y,171,18,74,(157,132,95) if y!=2 else None,269,flush=False)
    # Soft impact wraps around the plinths. The blue fabric turns the
    # corner with the player at the first column.
    for x,y in ((1731,87),(2173,87),(1731,-468)):
        _pad(s,x,y)
    _ping(s)
    _lamp(s,1896,-283,199,88,18,(86,107,126),277)


def install(s):
    """After local placement, before route planning or the final export."""
    if s.chapter != 2:
        return {}
    if hasattr(s,'concourse'):
        return s.concourse
    assert s.cores['sport'][:2] == (1952,2448) and s.cores['mus'][:2] == (1568,-1344)
    first = len(s.surfaces)
    nb, np, nl = len(s.boxes), len(s.props), len(s.pools)
    old = s.group, s.tier
    try:
        s.group, s.tier = 'sport', 0
        _entrance(s)
        _under_stands(s)
        s.group = 'mus'
        _annex(s)
    finally:
        s.group, s.tier = old
    new = s.surfaces[first:]
    if hasattr(s,'geometry'):
        s.geometry.extend((q,m) for _,_,q,m in new)
    s.concourse = dict(facets=len(new), boxes=len(s.boxes)-nb,
                       props=len(s.props)-np, lights=len(s.pools)-nl)
    return s.concourse
