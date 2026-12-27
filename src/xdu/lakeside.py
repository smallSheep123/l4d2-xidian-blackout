"""West-side footways, field equipment and lake fittings for chapter six.

Install in sector coordinates after close_scenery, before plan_course.
Paths are short, hand-placed connections between existing surfaces. Nothing
depends on a calculated rescue route or a game installation at build time.
"""
from collections import Counter
from math import atan2, cos, hypot, radians, sin, tau
from random import Random

import shapely as geo

from source import collision_brush
from .fixtures import rod
from .planar import shaped


def _prism(s, loop, z, top, key, edge, bottom=False):
    """Positive planar loop, cap and visible returns. Small trim is nonsolid."""
    a = [(x,y,z) for x,y in loop]
    b = [(x,y,top) for x,y in loop]
    s.facet(b[::-1], key)
    if bottom:
        s.facet(a, edge)
    for i in range(len(loop)):
        s.facet([a[i-1], b[i-1], b[i], a[i]], edge)


class _Frame:
    """Local U runs along the face, V points towards the observer or path."""
    def __init__(self, s, x, y, theta, z=0):
        self.s, self.x, self.y, self.z = s, x, y, z
        self.u, self.v = cos(radians(theta)), sin(radians(theta))

    def pt(self, u, v, z=0):
        return (round(self.x+u*self.u-v*self.v, 4),
                round(self.y+u*self.v+v*self.u, 4), z+self.z)

    def box(self, l, b, z, r, t, h, key, top=None, *, solid=False):
        q = [self.pt(a,c)[:2] for a,c in ((l,b),(r,b),(r,t),(l,t))]
        _prism(self.s,q,z+self.z,h+self.z,top or key,key,z>0)
        if solid:
            shaped(self.s,q,z+self.z,h+self.z)

    def bar(self, a, b, width, key='iron', n=4):
        rod(self.s,self.pt(*a),self.pt(*b),width,key,n)

    def lathe(self, u, v, z, steps, n=12, *, vertical=False, ends=True):
        """Axle, spool, tread or cone. Adjacent sections share vertices."""
        prev = None
        for a, radius, key in steps:
            if vertical:
                loop = [self.pt(u+radius*cos(tau*i/n),v+radius*sin(tau*i/n),z+a)
                        for i in range(n)]
            else:
                loop = [self.pt(u+radius*cos(tau*i/n),v+a,z-radius*sin(tau*i/n))
                        for i in range(n)]
            if prev is not None:
                for i in range(n):
                    self.s.facet([prev[i-1],loop[i-1],loop[i],prev[i]],key)
            elif ends:
                self.s.facet(loop,key)
            prev = loop
        if ends:
            self.s.facet(prev[::-1],key)


# The existing paths, bridges, shoreline coping and physical buildings take
# precedence. At ground markings, settle the top flush under the chalk.
_LANDINGS = ((1662,-4417),(3636,-6156),(5281,-5052),(2256,-923),
             (-2414,2074),(-2306,3516),(-2769,4942),(-4798,5584),
             (-4126,5350),(-3466,-46),(1371,-4294),(-2280,3487))


def _occupied(s):
    footprints = []
    for g, _, poly, k in s.surfaces:
        if g not in ('water','streets','street_cap','berm','solar','radio'):
            continue
        if min(q[2] for q in poly)>16:
            continue
        area = geo.Polygon(poly)
        if area.is_valid and area.area>2:
            footprints.append(area)
    for o in s.boxes:
        x,y,z,X,Y,h = o.b
        if z<48 and h>0 and not o.owner and collision_brush(o):
            footprints.append(geo.Polygon(o.quad) if hasattr(o,'quad') else geo.box(x,y,X,Y))
    return geo.STRtree(footprints)


def _paving(s, report):
    busy = _occupied(s)
    flush = geo.STRtree([geo.Point(x,y) for x,y in _LANDINGS])
    rng = Random(66431)
    def run(style, points):
        # Round off the corners before spacing each pair of joints. The
        # cross-section is computed only once for both sides of a bend.
        for _ in range(2):
            out = [points[0]]
            for (x,y),(X,Y) in zip(points,points[1:]):
                out.extend([(.75*x+.25*X,.75*y+.25*Y),(.25*x+.75*X,.25*y+.75*Y)])
            points = out+[points[-1]]
        path = geo.LineString(points)
        def section(d,half):
            a = path.interpolate(max(0,d-22))
            b = path.interpolate(min(path.length,d+22))
            c = path.interpolate(d)
            ang = atan2(b.y-a.y,b.x-a.x)
            def edge(t):
                return (round(c.x-sin(ang)*t,3),round(c.y+cos(ang)*t,3))
            return edge(-half),edge(-9),edge(9),edge(half)
        pos = 0
        while pos < path.length-26:
            service = style == 'service'
            d = rng.uniform(66,96) if service else rng.uniform(39,61)
            end = min(pos+d,path.length)
            a = section(pos,rng.uniform(32,39) if service else rng.uniform(28,35))
            b = section(end,rng.uniform(32,39) if service else rng.uniform(28,35))
            for j,k in (((0,1),(2,3)) if service else ((0,3),)):
                q = [a[j], b[j], b[k], a[k]]
                area = geo.Polygon(q)
                if (not area.is_valid or not area.exterior.is_ccw or
                        area.area < .999*area.convex_hull.area or
                        min(hypot(v[0]-u[0],v[1]-u[1]) for u,v in zip(q,q[1:]+q[:1]))<6 or
                        busy.query(area,predicate='intersects').size):
                    continue
                if service:
                    key = rng.choice(('rd_rough','rd_rough','rd_rough','rd_curb'))
                else:
                    # Vary a single chipped corner, leaving rough seams and
                    # visible grass. No second grass overlay or opacity mask.
                    i = rng.randrange(4)
                    q = q[i:]+q[:i]
                    x,y = q[0]
                    q = [(x+(q[m][0]-x)*f,y+(q[m][1]-y)*f)
                         for m,f in ((-1,.11),(1,.13))]+q[1:]
                    key = rng.choice(('rd_rough','rd_rough','rd_curb','rd_slab'))
                h = round(rng.uniform(1.25,2.5),3)
                if flush.query(area,predicate='dwithin',distance=77).size:
                    h = .28
                _prism(s,q,0,h,key,'rd_cast')
                report[style] += 1
            pos = end + (rng.uniform(1.4,4.8) if service else rng.uniform(3.6,9))

    # The narrow double run at the laboratories reads as the old service
    # vehicle track. Do not make another asphalt road or fill the lawn.
    run('service',[(460,-3300),(775,-3520),(1080,-4140),(1570,-4420),(1856,-4468)])
    run('service',[(3000,-5530),(3360,-5616),(3544,-5740),(3560,-6070),(3750,-6348),
                   (4210,-6346),(4750,-6320)])
    run('service',[(6420,-5390),(6180,-5284),(5630,-5260),(5460,-5232),(5430,-5108),
                   (5140,-5030),(5142,-4500),(5010,-4070)])
    # The outer edge of each footway still exposes the original green bank.
    run('stone',[(3330,-782),(3170,-880),(3026,-955),(2720,-1032),
                 (2450,-1000),(2360,-910),(2020,-884),(1750,-728),(1350,-650)])
    run('stone',[(-3466,-325),(-3453,-100),(-3456,18),(-3590,142)])
    run('stone',[(-2500,2000),(-2300,2070),(-2276,2360),
                 (-2210,2740),(-2230,3060),(-2290,3570)])
    run('stone',[(-2716,4945),(-2790,5160),(-3120,5190),(-3440,5352),
                 (-3970,5350),(-4330,5344),(-4568,5550)])
    run('stone',[(-4568,5550),(-4876,5590),(-5060,5860),(-5190,6070),(-5300,6300)])


def _track(s):
    # Box-section trolley with nested school hurdles. Keep both east-gate
    # throats open. Wheels and rails stay inside its low chassis footprint.
    f = _Frame(s,-3172,-5560,90,3)
    f.box(-32,-15,8,32,15,12,'iron','silver')
    for u in (-24,24):
        for v in (-12,12):
            f.lathe(u,v,4,((-2.3,4,'iron'),(2.3,4,'iron')),8)
            f.bar((u,v,4),(u,v,9),2,'silver')
    for v in (-11,11):
        f.bar((-30,v,10),(-36,v,42),1.9,'silver',5)
        f.bar((-36,v,42),(-41,v,42),1.9,'silver',5)
    f.bar((-41,-12,42),(-41,12,42),2,'iron',6)
    for i in range(4):
        v = -10.5+i*7
        height = 42+3*i
        for u in (-22,22):
            f.bar((u,v,12),(u,v,25),1.95,'ws_metal')
            f.bar((u,v,21),(u,v,height-2),1.2,'silver')
            f.bar((u-4,v,13),(u+4,v,13),1.4,'silver')
        xs = (-25,-17,-10,10,17,25)
        for j,(a,b) in enumerate(zip(xs,xs[1:])):
            f.box(a,v-1.35,height-3,b,v+1.35,height,
                  'blue' if j%2 else 'nt_rim')
    shaped(s,[f.pt(u,v)[:2] for u,v in ((-32,-15),(32,-15),(32,15),(-32,15))],3,47)
    for x,y in ((-3175,-5654),(-3165,-4934),(-3197,-4978)):
        a = _Frame(s,x,y,0,3)
        a.box(-8,-8,0,8,8,1.5,'iron')
        a.lathe(0,0,0,((1.5,7,'nt_rust'),(9,5.3,'nt_rust'),(14,4,'nt_rim'),
                        (21,2.3,'nt_rust')),8,vertical=True)
    # Two removable gratings by the outer track kerb, with actual ribs.
    for y in (-5760,-5124):
        f = _Frame(s,-3364,y,90,3)
        f.box(-60,-7,0,60,7,.55,'iron')
        for v in (-6,6):
            f.box(-60,v-1,.55,60,v+1,1.56,'silver')
        for i in range(-8,9):
            f.box(i*7-1,-5,.55,i*7+1,5,1.44,'silver')


def _reel(f):
    # A cable drum on timber chocks. Each flange has its own steel plate
    # and through bolts. Its axle is horizontal in the observer's view.
    for side in (-1,1):
        f.box(side*18-9,-24,0,side*18+9,24,7,'wood')
    f.lathe(0,0,31,((-18,25,'iron'),(18,25,'iron')),16)
    for v in (-10,-2,6,14):
        f.lathe(0,v,31,((-1.7,25.8,'rb_gasket'),(1.7,25.8,'rb_gasket')),16,ends=False)
    for side in (-1,1):
        v = side*20
        f.lathe(0,v,31,((-2,30,'wood'),(2,30,'wood')),16)
        f.lathe(0,v+3*side,31,((-1.2,10,'silver'),(1.2,10,'silver')),10)
        f.lathe(0,v+5*side,31,((-1.1,4,'iron'),(1.1,4,'iron')),8)
        for j in range(5):
            a = tau*j/5
            f.lathe(17*cos(a),v+2.4*side,31+17*sin(a),
                    ((-.53,1.65,'iron'),(.53,1.65,'iron')),5)
    cable = [(23,8,39),(29,8,28),(34,8,13),(41,7,4),(49,6,1.7),
             (63,6,1.7),(77,1,1.7),(86,-8,1.7),(88,-15,1.7),(88,-23,1.7)]
    for a,b in zip(cable,cable[1:]):
        f.bar(a,b,1.55,'rb_gasket',6)
    f.lathe(88,-26,2,((-4,2.5,'nt_rust'),(1,2.5,'nt_rust'),(4,2.2,'iron')),6)
    shaped(f.s,[f.pt(u,v)[:2] for u,v in ((-27,-21),(27,-21),(27,21),(-27,21))],
           f.z,f.z+56)


def _plant(s):
    _reel(_Frame(s,1480,-4554,21,1))
    _reel(_Frame(s,5850,-5048,154,0))
    # Portable level by the radio test site's south side, with sliding
    # legs, a sun hood, recessed objective and a latched carrying case.
    f = _Frame(s,5562,-5046,-116)
    for j in range(3):
        a = j*tau/3
        x,y = cos(a),sin(a)
        f.bar((22*x,22*y,0),(12*x,12*y,30),1.4,'silver',6)
        f.bar((15*x,15*y,23),(4*x,4*y,50),2.0,'nt_flag')
        f.bar((15*x,15*y,22),(14*x,14*y,26),2.3,'iron')
    f.lathe(0,0,0,((48,7,'iron'),(51,7,'iron'),(52,5,'silver'),
                   (54,5,'silver')),8,vertical=True)
    f.box(-5,-5,54,5,5,63,'nt_rust')
    f.lathe(0,0,59,((-9,2.2,'iron'),(-5,2.2,'iron'),(4,3.5,'nt_flag'),
                    (9,3.5,'iron'),(9.5,2.9,'rb_gasket')),10)
    shaped(s,[f.pt(u,v)[:2] for u,v in ((-11,-11),(11,-11),(11,11),(-11,11))],0,62)
    f.box(32,-14,0,64,10,16,'iron','sage',solid=True)
    f.box(31,-15,13,65,11,15,'sage')
    for u in (37,59):
        f.box(u,10,9,u+3,12,15,'silver')
    for u in (43,53):
        f.bar((u,-3,16),(u,-3,20),1,'silver')
    f.bar((43,-3,20),(53,-3,20),1.4,'rb_gasket')
    # V=0 is the existing metal shed face. Gutters feed into the small
    # covered channel at grade, with galvanized straps at two heights.
    for f,height,run in ((_Frame(s,1296,-4640,0,1),191,180),
                         (_Frame(s,1904,-4448,90,1),191,164),
                         (_Frame(s,6380,-5120,180,1),104,114)):
        f.box(-run,-1,height-9,run,10,height-2,'ws_metal','iron')
        f.bar((-run,9,height-10),(run,9,height-10),1.8,'silver',6)
        f.bar((0,6,height-7),(0,6,16),4.2,'silver',8)
        f.bar((0,6,16),(0,15,8),4.2,'silver',8)
        for z in (28,height-29):
            f.box(-6,0,z,6,11,z+3,'iron')
        f.box(-11,7,0,11,37,2,'rd_cast','iron')
        for i in range(6):
            f.box(-10,8+5*i,2,10,10+5*i,3,'silver')
        # Jamb-mounted electrical enclosure, external hinges and two
        # conduits bent back towards the service channel under the wall.
        f.box(-88,0,29,-45,14,86,'iron','wr_zinc',solid=True)
        f.box(-86,14,31,-47,16,84,'wr_zinc')
        for j in range(4):
            f.box(-82,16,64+4*j,-51,18,66+4*j,'iron')
        for z in (39,73):
            f.bar((-86,16,z),(-86,16,z+7),1.7,'silver',5)
        f.box(-54,16,46,-52,19,55,'iron')
        for u in (-78,-68):
            f.bar((u,7,30),(u,7,0),2,'iron',6)
        f.box(-90,1,0,-43,18,6,'rd_cast')


def _float(f):
    # A real open ring and four contrasting bands on the existing handrail.
    # The suspension straps hook over the rail; no additional fence line.
    loops = []
    for i in range(20):
        a = tau*i/20
        loops.append([f.pt((16+4.7*cos(tau*j/6))*cos(a),8+4.7*sin(tau*j/6),
                           46+(16+4.7*cos(tau*j/6))*sin(a)) for j in range(6)])
    for i,current in enumerate(loops):
        prev = loops[i-1]
        for j in range(6):
            f.s.facet([prev[j-1],current[j-1],current[j],prev[j]],
                      'nt_rim' if i%5==1 else 'red')
    for a in (-1,1):
        f.box(8*a-1.4,-3,72,8*a+1.4,9,76,'silver')
        f.box(8*a-1.4,7,60,8*a+1.4,9,72,'iron')
    # Lifeline around the outer edge has four short slack loops.
    for i in range(4):
        rope = []
        for j in range(6):
            a = (i*5+j+.5)*tau/20
            r = 19+5*sin(tau*j/10)
            rope.append((r*cos(a),9,46+r*sin(a)))
        for a,b in zip(rope,rope[1:]):
            f.bar(a,b,.81,'nt_rim',4)


def _rushes(f, seed):
    """Small clumps on the water side of a bank. V is positive on land."""
    rng = Random(seed)
    for u,v,r in ((-35,-34,19),(-17,-26,15),(24,-32,20),(45,-39,12)):
        # Low irregular stone, partly submerged under the pre-existing pond.
        h = rng.uniform(9,19)
        ring = [(r*rng.uniform(.8,1.1)*cos(i*tau/6),
                 r*rng.uniform(.67,.88)*sin(i*tau/6)) for i in range(6)]
        p = [f.pt(u+x,v+y,1) for x,y in ring]
        q = [f.pt(u+2+x*.73,v-2+y*.73,h) for x,y in ring]
        f.s.facet(q[::-1],'rd_grey')
        for j in range(6):
            f.s.facet([p[j-1],q[j-1],q[j],p[j]],'rd_rough')
    for j in range(3):
        x,y = -67+61*j, -rng.randint(38,55)
        for i in range(10):
            a = tau*i/10+rng.uniform(-.23,.23)
            h = rng.uniform(23,64)
            u,v = x+cos(a)*4,y+sin(a)*4
            w = (-sin(a)*1.35,cos(a)*1.35)
            low = (f.pt(u-w[0],v-w[1],2), f.pt(u+w[0],v+w[1],2))
            mid = (f.pt(u+6*cos(a)-w[0],v+6*sin(a)-w[1],h*.71),
                   f.pt(u+6*cos(a)+w[0],v+6*sin(a)+w[1],h*.71))
            top = f.pt(u+16*cos(a),v+16*sin(a),h)
            key = rng.choice(('rd_moss','rd_verge','sage'))
            for face in ((low[0],low[1],mid[1],mid[0]),(mid[0],mid[1],top)):
                f.s.facet(face,key)
                f.s.facet(face[::-1],key)
        h = rng.uniform(63,81)
        f.bar((x,y,1),(x+4,y+3,h),.7,'sage',3)
        f.bar((x+4,y+3,h-3),(x+5,y+4,h+8),1.75,'wood',5)


def _seat(f):
    f.box(-47,-17,0,47,17,4,'rd_rough','rd_slab')
    for u in (-29,29):
        f.box(u-4,-11,4,u+4,11,19,'rd_cast','rd_nose')
        f.bar((u,-8,13),(u,-14,41),2.5,'iron')
        f.bar((u,-9,17),(u,10,17),2.3,'iron')
    for v in (-10,-4,2,8):
        f.box(-40,v,19,40,v+5,21.5,'wood')
    for z,v in ((26,-11),(32,-12),(38,-13)):
        f.box(-40,v,z,40,v+2.25,z+4.7,'wood')
        for u in (-29,29):
            f.bar((u,v+2,z+2.4),(u,v+2.8,z+2.4),.8,'silver',5)
    shaped(f.s,[f.pt(x,y)[:2] for x,y in ((-39,-13),(39,-13),(39,11),(-39,11))],
           0,22)
    shaped(f.s,[f.pt(x,y)[:2] for x,y in ((-39,-14),(39,-14),(39,-9),(-39,-9))],
           22,42)


def _lantern(f):
    # Low capped fittings at the landing, not a chain of beacons. A dim
    # pool on each walking surface makes the local silhouette legible.
    f.lathe(0,0,0,((0,9,'rd_cast'),(4,9,'rd_cast'),(6,6,'iron'),(30,6,'iron'),
                    (30,5,'silver'),(39,5,'rd_ice'),(39,8,'iron'),(41,8,'iron'),
                    (43,4,'iron')),8,vertical=True)
    for u in (-4,4):
        for v in (-4,4):
            f.bar((u,v,29),(u,v,40),.8,'iron')
    shaped(f.s,[f.pt(x,y)[:2] for x,y in ((-6,-6),(6,-6),(6,6),(-6,6))],0,42)
    f.s.pools.append((*f.pt(0,25,35),(36,34,26),178))


def _bank(s):
    for x,y,a in ((2358,-1136,0),(-3313,-51,69),(-2860,2080,180),(-3608,5248,0)):
        _float(_Frame(s,x,y,a))
    for i,(x,y,a) in enumerate(((2520,-1136,0),(-3350,-148,69),(-3020,2080,180),
                               (-2416,2710,-90),(-3780,5248,0))):
        _rushes(_Frame(s,x,y,a),691+i)
    for x,y,a in ((2154,-1044,0),(-2372,2670,-90),(-5168,6844,184)):
        _seat(_Frame(s,x,y,a))
    for x,y,a in ((2590,-1102,0),(-3360,38,72),(-2656,2051,180),
                  (-2368,2570,-90),(-3700,5294,0),(-5070,6877,184)):
        _lantern(_Frame(s,x,y,a))


def install(s):
    if s.chapter != 6:
        return {}
    if hasattr(s,'lake_report'):
        return s.lake_report
    state = s.group,s.tier
    start = len(s.surfaces),len(s.boxes)
    report = Counter()
    try:
        s.tier = 0
        for name, fn in (('field',_track),('experiment',_plant),('bank',_bank)):
            s.group = 'lake_'+name
            count = len(s.surfaces)
            fn(s)
            report[name] = len(s.surfaces)-count
        s.group = 'lake_footway'
        _paving(s,report)
        report['surfaces'] = len(s.surfaces)-start[0]
        report['solids'] = len(s.boxes)-start[1]
        s.lake_report = dict(report)
        return s.lake_report
    finally:
        s.group,s.tier = state

