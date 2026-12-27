"""Small works along the original verges, in chapter-local HU.

These are inferred service fittings, not surveyed equipment locations. Keep
the flagstones, grass and original routes. Only the rack, adjacent plant and
downpipe have player collision. Drain covers sit flush with the walk surface.
"""
from math import cos, sin, radians, pi, tau

from source import face
from .planar import shaped
from .streets import patch


def paints():
    """Original patina, runoff and inserts. No baked lettering or arrows."""
    import numpy as np
    from PIL import Image, ImageDraw
    from .road_art import field

    rng = np.random.default_rng(41751)
    shape = (512,512)
    def f(n):
        return field(shape,n,rng)
    def image(pixels):
        return Image.fromarray(np.uint8(np.clip(pixels,0,255)))
    for name,base,cut in (('zinc',(128,144,143),1.7),
                          ('case',(161,169,158),2.25),
                          ('oxide',(119,114,99),.65)):
        # Pitted flaking under a chalky coating. Fine streaks are vertical
        # on the pipe and electrical cabinets, with sparser rust on enamel.
        grain = rng.standard_normal(shape)
        streak = f((152,8))
        blot = f(36)+.46*streak+.28*f(130)+.27*grain
        rust = np.clip((blot-cut)*3,0,1)
        undercut = np.roll(rust,2,axis=0)-rust
        level = 6*f(22)+5*f(120)+3.4*streak+5*grain-8*undercut
        metal = np.array(base)+level[...,None]
        exposed = np.array((107,72,49))+(15*grain+14*f(60))[...,None]
        yield 'pv_'+name,image(metal+(exposed-metal)*rust[...,None])

    # Dirty splash at the drain lip, with lighter dried-out tide lines and
    # a broken edge. Fitted on the existing walk plane, never a raised disc.
    y,x = np.mgrid[-1:1:512j,-1:1:512j]
    sand = rng.standard_normal(shape)
    d = x*x+y*y+.085*f(6)+.05*f(22)+.022*f(83)
    edge = np.exp(-((d-.65)*22)**2)
    level = 6*f(50)+4*f(12)+7*sand+16*edge
    ground = np.array((53,56,47))+level[...,None]
    ground += np.clip(d*1.3,0,1)[...,None]*[29,16,10]
    alpha = (d+.065*sand<.72)&(abs(x)<.985)&(abs(y)<.985)
    stain = image(ground)
    stain.putalpha(Image.fromarray(np.uint8(alpha)*255))
    yield 'scare_worn_pv_silt',stain

    # Concentric wire grille. The blades, motor and deep shroud are solid
    # geometry behind these fine, cut-out wires.
    guard = Image.new('RGBA',(256,256),(73,83,81,0))
    g = ImageDraw.Draw(guard)
    for j in range(12):
        a = tau*j/12
        g.line((128,128,128+117*cos(a),128+117*sin(a)),(97,105,103),4)
    for r in (*range(24,108,10),112,116):
        g.ellipse((128-r,128-r,128+r,128+r),outline=(95,104,101),width=4)
        g.arc((128-r,128-r,128+r,128+r),193,340,fill=(167,172,159),width=2)
    g.ellipse((109,109,147,147),(113,121,118),(171,174,157),3)
    yield 'scare_pv_guard',guard

    coil = Image.new('RGB',(256,256),(47,54,55))
    g = ImageDraw.Draw(coil)
    for j in range(9,250,5):
        g.line((8,j,248,j),(86,101,104),2)
    for j in range(12,251,29):
        g.line((j,6,j,249),(75,88,88),4)
        g.line((j,6,j,249),(148,151,139))
    yield 'pv_coil',image(np.asarray(coil)+rng.normal(0,5,(256,256,1)))

    # Meter glass, a moving-coil scale and a small mechanical totaliser.
    meter = Image.new('RGB',(256,128),(36,49,51))
    g = ImageDraw.Draw(meter)
    g.rounded_rectangle((10,9,245,117),9,(133,139,124),(76,85,84),4)
    g.rounded_rectangle((22,17,233,84),12,(185,185,155),(48,59,58),4)
    for j in range(41):
        a = radians(-126+j*1.8)
        r = 123 if j%5==0 else 132
        tone = (73,74,60) if j<33 else (140,70,49)
        g.line((128+r*cos(a),169+r*sin(a),
                128+141*cos(a),169+141*sin(a)),tone,3 if j%5==0 else 2)
    g.line((128,79,75,40),(121,47,33),4)
    g.rectangle((108,69,148,81),(66,70,64))
    g.rectangle((79,89,177,111),(48,50,44))
    for j,k in enumerate('08173'):
        g.text((86+j*18,94),k,fill=(206,204,176) if j<4 else (188,95,66))
    for x in (25,230):
        g.ellipse((x-4,96,x+4,104),(79,88,81))
        g.line((x-2,98,x+2,102),(37,49,48))
    yield 'pv_meter',image(np.asarray(meter)+rng.normal(0,4,(128,256,1)))


class _Rig:
    """Local XY frame. Use the same rotation for solids, saddles and pipes."""
    def __init__(self, s, x, y, yaw=0):
        self.s, self.x, self.y = s, x, y
        self.c, self.d = cos(radians(yaw)), sin(radians(yaw))

    def at(self, u, v, z):
        return self.x+self.c*u-self.d*v, self.y+self.d*u+self.c*v, z

    def solid(self, l, b, z, r, t, h):
        corners = (l,b), (r,b), (r,t), (l,t)
        shaped(self.s, [self.at(u,v,0)[:2] for u,v in corners], z,h)

    def slab(self, l,b,z,r,t,h, mat, sides=range(6)):
        for k in sides:
            poly = face((l,b,z,r,t,h),k)
            self.s.facet(tuple(self.at(*p) for p in poly), mat)

    def rings(self, profiles, cap=True):
        prev = None
        for ring, mat in profiles:
            if prev is None:
                if cap:self.s.facet(ring,mat)
            else:
                for i in range(len(ring)):
                    self.s.facet((prev[i-1],ring[i-1],ring[i],prev[i]),mat)
            prev = ring
        if cap:self.s.facet(prev[::-1],mat)

    def lathe(self, axis, a,b, steps, n=8, cap=True):
        # Axis followed by the other two coordinates in cyclic order.
        # An inward return inside the bore creates a real hollow flange lip.
        unit = [(cos(tau*(i+.5)/n),sin(tau*(i+.5)/n)) for i in range(n)]
        def ring(k,r):
            points = []
            for u,v in unit:
                xyz = (k,a+r*u,b+r*v)
                points.append(self.at(*(xyz[-axis:]+xyz[:-axis])))
            return tuple(points)
        self.rings(((ring(k,r),m) for k,r,m in steps),cap)

    def elbow(self, x, y, z, radius, steps, n=10, down=False):
        # Tangent runs from -Y to +Z. Extend either end along its tangent.
        # Nominal bend centre = (x,y,z+radius). Both sockets share the bore.
        def section(angle,extension,r):
            a = radians(angle)
            p,q = sin(a),cos(a)
            d = -1 if down else 1
            return tuple(self.at(x+d*r*cos(t), y-extension*q-(radius-r*sin(t))*p,
                                 z+d*(radius+extension*p-(radius-r*sin(t))*q))
                         for t in (tau*(i+.5)/n for i in range(n)))
        self.rings(((section(a,k,r),m) for a,k,r,m in steps))


def _rack(s):
    # A salvaged flanged run and two lengths of severed pre-insulated line.
    # Keep their ends darker than the exposed foam and the clamping band.
    f = _Rig(s,1215,-3830,36)
    patch(s,(1215,-3830),147,66,36,.31,'scare_worn_pv_silt')
    for u in (-43,43):
        f.slab(u-8,-23,0,u+8,23,6,'stone',(0,1,2,3,5))
        f.slab(u-6,-21,6,u+6,21,8,'wc_metal')
        f.slab(u-2,-20,8,u+2,20,16,'pv_oxide')
        f.slab(u-6,-21,16,u+6,21,18,'wr_zinc')
        for v in (-10,10):
            f.slab(u-5,v-6,18,u+5,v+6,21,'rb_gasket')
            for k in (-1,1):
                f.slab(u-2,v+k*6-1,21,u+2,v+k*6+1,25,'wr_zinc')
        f.solid(u-8,-22,0,u+8,22,18)
    f.solid(-63,3,18,58,17,34)
    f.solid(-59,-17,18,-10,-3,34)
    f.solid(10,-17,18,59,-3,34)
    f.lathe(0,10,27,[
        (-49,4.6,'black'),(-63,4.6,'rb_gasket'),(-63,9.7,'pv_oxide'),
        (-62,10,'iron'),(-59,10,'pv_zinc'),(-59,7,'wc_metal'),
        (-52,6.6,'pv_oxide'),(-49,6.65,'iron'),(46,6.65,'pv_zinc'),
        (47,6.9,'wr_zinc'),(53,6.6,'pv_oxide'),(58,7.5,'pv_zinc'),
        (58,5,'ws_metal'),(48,5,'rb_gasket')],12)
    # Captive nuts at the approach end, with the two lower studs missing.
    for j in (0,1,2,3,4,7):
        a = tau*j/8
        f.lathe(0,10+7.6*cos(a),27+7.6*sin(a),
                [(-64.5,1.15,'iron'),(-63,1.15,'wc_metal')],6)
    for e in (-1,1):
        path = [(20,3.7,'black'),(10,3.7,'rb_gasket'),(10,4.6,'iron'),
                (13,4.6,'nic_bronze'),(13,6.6,'wc_sill'),(15,7.4,'wr_zinc'),
                (17,7.4,'pv_oxide'),(17,7,'wc_metal'),(59,7,'bike_rubber'),
                (59,4.4,'wc_sill'),(59,3.7,'pv_oxide'),(48,3.7,'rb_gasket')]
        if e<0:
            # Reverse materials as well as points: the finish belongs to
            # the band leading *into* a station, not the next one.
            path = [(-k,r,path[min(i+1,len(path)-1)][2])
                    for i,(k,r,_) in reversed(list(enumerate(path)))]
        f.lathe(0,-10,27,path,10)
        for v,r in ((-10,7.05),(10,6.7)):
            u = e*43
            f.lathe(0,v,27,[(u-2,r,'iron'),(u-2,r+.8,'iron'),
                            (u+2,r+.8,'ws_metal'),(u+2,r,'iron')],10,False)


def _gully(f,x,y,z,length,width):
    # Open cast U channel. The short ribbed end drains beneath the grate.
    a,b = x-width/2,x+width/2
    h = z+3
    f.slab(a,y,z,b,y+length,z+1,'wc_metal',(0,1,2,3,5))
    f.slab(a+1,y+1,z,b-1,y+length-1,z+1.25,'glazing',(5,))
    for l in (a,b-1.5):
        f.slab(l,y,z+1,l+1.5,y+length,h,'wr_zinc')
    for v in (y,y+length-1.5):
        f.slab(a+1.5,v,z+1,b-1.5,v+1.5,h,'pv_oxide')
    for j in range(5):
        v = y+2+j*2.6
        f.slab(a+1.5,v,z+1.5,b-1.5,v+1.35,h,'iron')


def _library(s):
    # Vertical downpipe seated beneath the projecting stone course at +176.
    # The landing strip stops at x=-3931.6. Keep even the shoe on its verge.
    f = _Rig(s,-3942,3090)
    f.solid(-10,-5,0,5,5,176)
    f.solid(-5,5,8,5,21,17)
    f.elbow(0,11,12,11,[
        (0,-3,3.3,'black'),(0,-11,3.3,'rb_gasket'),(0,-11,4.8,'iron'),
        (0,-8,4.8,'pv_zinc'),(0,-8,4.2,'wr_zinc'),(0,0,4.2,'pv_zinc'),
        *((a,0,4.2,'pv_zinc') for a in (18,36,54,72,90)),
        (90,3,4.2,'pv_zinc'),(90,3,5,'wc_metal'),(90,7,5,'pv_oxide'),
        (90,7,4.2,'wr_zinc'),(90,139,4.2,'pv_zinc'),(90,146,6.7,'wr_zinc'),
        (90,150,6.7,'pv_zinc'),(90,150,7.3,'iron'),(90,153,7.3,'wc_metal')])
    for z in (49,132):
        f.slab(-8,-6,z-4,-6,6,z+4,'wc_metal')
        f.slab(-6,-2,z-1.5,-3.7,2,z+1.5,'iron')
        f.lathe(2,0,0,[(z-1.5,4,'iron'),(z-1.5,5.1,'iron'),
                       (z+1.5,5.1,'ws_metal'),(z+1.5,4,'iron')],10,False)
        f.lathe(0,0,z,[(4.8,1,'iron'),(6.3,1,'wc_metal')],6)
    patch(s,(-3941,3106),19,84,0,.35,'scare_worn_pv_silt')
    _gully(f,0,-3,0,40,14)

    # Recessed iron drain in the sunken verge. No raised player obstacle.
    f = _Rig(s,4690,110)
    patch(s,(4690,110),65,80,0,-119.73,'scare_worn_pv_silt')
    f.slab(-23,-31,-119.95,23,31,-119.52,'black')
    for x in (-23,19):
        f.slab(x,-31,-119.52,x+4,31,-118.98,'pv_oxide')
        for y in (-25,25):
            f.lathe(2,x+2,y,[(-118.98,1.25,'iron'),(-118.6,1.25,'wc_metal')],6)
    for y in (-31,-2,27):
        f.slab(-19,y,-119.52,19,y+4,-118.98,'wc_metal')
    for x in range(-16,17,4):
        for a,b in ((-27,-2),(2,27)):
            f.slab(x-1,a,-119.52,x+1,b,-119.03,'iron' if x%8 else 'wr_zinc')


def _clinic(s):
    # Low outdoor compressor below the former hospital's first window sill.
    f = _Rig(s,350,7040)
    f.solid(-4,-22,0,32,40,6)
    f.solid(0,-16,6,29,34,40)
    f.slab(-4,-22,1,32,40,6,'stone',(0,1,2,3,5))
    for v in (-12,26):
        f.slab(-2,v,6,28,v+5,8,'iron')
        f.slab(1,v,8,24,v+5,9,'rb_gasket')
    f.slab(0,-16,9,25,34,39,'pv_case',(0,1,2,3,4))
    f.slab(-1,-17,39,28,35,40,'wr_zinc')
    f.slab(25,16,9,27,34,39,'pv_case')
    f.slab(27,17,11,28,33,37,'pv_zinc')
    for z in (14,16,18,20,22):
        f.slab(28,20,z,28.8,30,z+1,'wc_metal')
    f.slab(2,-17,12,22,-16,36,'iron',(0,1,4,5))
    s.skin(352,7023,12,372,7024,36,'pv_coil',(2,),'fit')
    # Real annular shroud with rotating vanes behind a wire safety grille.
    f.lathe(0,0,24,[(25,14.9,'iron'),(28.1,14.9,'pv_zinc'),
                     (28.6,14.4,'ws_metal'),(28.6,13.5,'iron'),
                     (25.1,13.5,'wc_metal')],16,False)
    f.lathe(0,0,24,[(25.15,13.6,'black'),(25.4,13.6,'rb_gasket')],16)
    for j in range(5):
        def blade(u,v):
            a = tau*j/5
            return f.at(26.4,u*cos(a)-v*sin(a),24+u*sin(a)+v*cos(a))
        s.facet(tuple(blade(u,v) for u,v in ((2,-1),(6,2.4),(12,4),(12,-2),
                                              (8,-4),(3,-3))),'iron')
    f.lathe(0,0,24,[(25.4,3.6,'iron'),(27.4,3.6,'pv_zinc'),(27.9,2.8,'wc_sill')],10)
    s.skin(378,7025,9,379,7055,39,'scare_pv_guard',(1,),'fit')
    for j in (1,5,7,11):
        a = tau*j/12
        f.lathe(0,13.5*cos(a),24+13.5*sin(a),
                [(28.45,1.1,'iron'),(29.55,1.1,'wc_metal')],6)
    # Wall-side insulated connections and the outward-facing condensate leg.
    for z,r in ((15,1.8),(23,1.3)):
        f.lathe(0,25,z,[(-14,r+.8,'wc_metal'),(-12,r+.8,'wr_zinc'),
                        (-12,r,'iron'),(-2,r,'rb_gasket'),(-2,r+.5,'pv_oxide'),
                        (0,r+.5,'wr_zinc')])
    patch(s,(361,7005),46,55,3,1.52,'scare_worn_pv_silt')
    _gully(f,9,-54,1,31,14)
    # Viewed from above: a 90-degree outlet turns from the case's south
    # cheek down to the gully, without crossing the plinth or window band.
    f.elbow(9,-26,16,5,[(0,-10,2,'iron'),(0,-8,2,'wr_zinc'),
                        (0,-8,1.3,'iron'),(0,0,1.3,'wr_zinc'),
                        *((a,0,1.3,'wr_zinc') for a in (30,60,90)),
                        (90,5,1.3,'pv_oxide')],8,down=True)


def _meters(s):
    f = _Rig(s,-1270,-115)
    patch(s,(-1270,-111),125,64,-4,1.54,'scare_worn_pv_silt')
    for u,h in ((-24,50),(21,42)):
        f.solid(u-19,-17,0,u+19,17,7)
        f.solid(u-16,-13,7,u+16,14,h)
        f.slab(u-19,-17,1,u+19,17,7,'stone',(0,1,2,3,5))
        for x in (u-12,u+12):
            f.slab(x-2,-9,7,x+2,10,17,'wc_metal')
            f.slab(x-3,-11,7,x+3,12,9,'wr_zinc')
        # Rear conduit enters the real stone base at y=-57 below the band.
        f.elbow(u,6,11,6,[(0,-52,2.6,'wc_metal'),(0,-49,2.6,'iron'),
                           (0,-49,1.85,'wc_metal'),(0,0,1.85,'pv_oxide'),
                           (30,0,1.85,'pv_zinc'),(60,0,1.85,'pv_zinc'),
                           (90,0,1.85,'iron')],8)
        f.slab(u-2,26,1,u+2,29,10,'wc_metal')
        f.solid(u-2,17,9,u+2,58,13)
        f.slab(u-16,-12,17,u+16,14,h-1,'pv_zinc')
        f.slab(u-17,-14,h-1,u+17,15,h,'iron')
        f.slab(u-14,-13,19,u+14,-12,h-3,'pv_case')
        f.slab(u-10,-15,h-20,u+10,-13,h-5,'wc_metal',(0,1,3,4,5))
        for x in (u-10,u+9):
            f.slab(x,-16,h-20,x+1,-15,h-5,'wr_zinc')
        for z in (h-20,h-6):
            f.slab(u-9,-16,z,u+9,-15,z+1,'wr_zinc')
        s.skin(f.x+u-9,f.y-15,h-19,f.x+u+9,f.y-14,h-6,'pv_meter',(2,),'fit')
        for z in (20,h-9):
            f.lathe(2,u-14,-13,[(z,1,'iron'),(z+4,1,'wc_metal')],6)
        f.lathe(1,h-15,u+12,[(-15,1.25,'wc_metal'),(-13,1.25,'iron')],8)
        f.slab(u+11,-16,h-18,u+13,-15,h-14,'pv_oxide')


def install(s):
    if s.chapter not in (6,8,11) or getattr(s,'campus_pipes',False):return
    old = s.group,s.tier
    s.group,s.tier = 'campus_pipes',0
    try:
        if s.chapter==6:_rack(s)
        if s.chapter==8:_library(s)
        if s.chapter==11:
            _clinic(s)
            _meters(s)
        s.campus_pipes = True
    finally:
        s.group,s.tier = old
