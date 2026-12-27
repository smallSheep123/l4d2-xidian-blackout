"""Parked vehicles in the campus survey frame. No live entities in the atlas.

The source models remain mounted by the game. Units, yaw and the origins of
the glass and body are preserved when moving a car between map sectors.
"""
from collections import Counter
from dataclasses import dataclass
from math import atan2,cos,degrees,hypot,radians,sin
from random import Random

import shapely as geo
from shapely import LineString,Point,Polygon,box

from .planar import shaped
from .routes_public import TRIPS
from .streets import patch
from .world import xy


def courts(p):
    """Reserve the hardstands before the planting pass. Only a subset of
    each OSM polygon is paved. Keep green margins and a short entrance.
    No highway, pedestrian route or forecourt centreline is changed.
    """
    for name,area in (
        ('G 楼东北车位',[(901,709),(901,687),(907,687),(907,680),(913,680),
                     (913,687),(915.5,687),(915.5,709)]),
        ('网安楼东南车位',[(756,429),(789,429),(789,443),(783,443),(783,448),
                        (776,448),(776,443),(756,443)]),
        ('新综北侧车位',(490,985.5,512,999)),
        ('老综北侧车位',(549,983,571,997)),
        ('A 楼北停车带',(145,669,197,677.4)),
        ('求真路中段停车带',(299,671.5,340,682.8)),
        ('教师公寓西侧车位',(135,124,176.5,148)),
        ('南社区北侧车位',(191,191,227,213.5)),
        ('丁香南侧车位',(320,205.5,349,223)),
        ('南社区东侧车位',(407,194,441,210)),
    ):
        p.square(name,area,'rd_court')


@dataclass(frozen=True)
class Body:
    name: str
    # Local coordinates with +X always pointing out of the windscreen.
    # Keep the empty space above the bonnet clear to shots and sight lines.
    extent: tuple             # nose/tail envelope, left/right, highest point
    pieces: tuple             # (back,front,half-width,top)
    axis: int=0               # model-specific rotation of the forward vector
    glass: bool=True

CARS={
    'saloon':Body('cara_95sedan',(-114,110,-48,47,66),
                  ((-109,-65,40,41),(-65,48,41,61),(48,105,40,37))),
    'small':Body('cara_82hatchback',(-85,87,-40,40,61),
                 ((-80,31,35,57),(31,84,34,35))),
    'eighty':Body('cara_84sedan',(-117,119,-48,48,65),
                  ((-111,-66,39,39),(-66,52,41,60),(52,114,40,37))),
    'suv':Body('suv_2001',(-121,111,-55,55,82),
               ((-116,40,46,76),(40,108,45,51))),
    'box':Body('deliveryvan',(-158,133,-58,58,116),
               ((-153,79,52,112),(79,127,50,57))),
    'pickup':Body('pickup_truck_2004',(-169,130,-57,57,91),
                  ((-164,-45,48,51),(-45,52,48,87),(52,123,48,59))),
    'van':Body('van',(-118,117,-49,49,90),
               ((-114,73,44,86),(73,111,43,54)),90),
    'taxi':Body('taxi_city',(-113,121,-45,45,79),
                ((-108,-65,39,41),(-65,47,40,62),(47,114,39,37)),90),
    'rescue':Body('ambulance',(-178,116,-91,61,110),
                  ((-172,-132,44,36),(-132,62,53,105),(62,113,49,62)),90,False),
    'bus':Body('bus01',(-242,243,-58,62,141),((-238,239,53,130),),0,False),
    'dented':Body('cara_95sedan_wrecked',(-112,111,-46,49,66),
                  ((-105,-57,39,39),(-57,40,40,59),(40,102,38,34))),
    'wreck':Body('cara_82hatchback_wrecked',(-89,88,-44,41,62),
                 ((-78,28,35,56),(28,80,34,36)))
}
# Subtle multipliers on stock paint. Glass, markings and emergency vehicles
# do not get a second coating. Avoid a uniform white highlight on every car.
PAINTS=((194,197,199),(134,144,154),(150,161,158),(117,131,149),(185,179,165),
        (204,198,183),(170,169,163),(143,126,123),(131,139,131),(172,177,186),
        (156,166,177),(154,144,134),(186,184,182),(136,148,160))
VEHICLE='models/props_vehicles/'
CONE='models/props_fortifications/orange_cone001_reference.mdl'


def frame(x,y,yaw,l,r,b,t):
    a=radians(yaw);c=cos(a);d=sin(a)
    return [(x+c*u-d*v,y+d*u+c*v) for u,v in ((l,b),(r,b),(r,t),(l,t))]


def outline(x,y,yaw,key):
    return Polygon(frame(x,y,yaw,*CARS[key].extent[:4]))


@dataclass
class Parked:
    key:str
    site:str
    x:int
    y:int
    z:int
    heading:float
    shape:Polygon
    curb:bool
    props:list
    solids:list
    alarm:int=0


class Clearance:
    """Distinguish a road surface from the verge, road graph and access routes.
    All local checks use HU, with stock model extents including the mirrors.
    """
    def __init__(self,s,p):
        self.s=s;self.p=p
        self.units=[]
        self.rng=Random(2104708)
        def rect(x,y,r):return x-r,y-r,x+r,y+r
        low=[];custom=[]
        for o in s.boxes:
            l,b,z,r,t,h=o.b
            if o.tier==-1 or z>=155 or h<=5:continue
            if getattr(o,'quad',None):custom.append(Polygon(o.quad))
            else:low.append((l,b,r,t))
        for prop in s.props:
            x,y,z=prop['origin']
            if z>162 or z< -55:continue
            k=prop['kind']
            rad={'tree':86,'cherry':106,'pine':94,'bush':67,'understory':42,
                 'car':131,'bench':65,'bike':45,'bin':37,'lamp':46}.get(k,21)
            low.append(rect(x,y,rad))
        for _,x,y,*_ in s.waypoints:low.append(rect(x,y,179))
        for _,g in s.original_goals.values():low.append(rect(*g['pos'][:2],185))
        for _,x,y,yaw,*z in s.points:
            if z and z[0]>224:continue
            a=radians(yaw)
            custom.append(LineString([(x,y),(x+334*cos(a),y+334*sin(a))]).buffer(137,quad_segs=2))
        for e,line in p.portals:
            custom.append(LineString([xy(*v) for v in line.coords]).buffer(164,quad_segs=2))
        self.objects=geo.STRtree([*geo.box(*zip(*low)),*custom])
        self.ways=geo.STRtree([LineString([xy(*v) for v in w.line()]) for w in p.ways])
        self.cross=geo.STRtree([Point(*xy(q.x,q.y)) for q in p.crossings])
        public=[row[-1] for row in TRIPS.values()]
        public.extend([[(599.5,517),(599.5,672)],[(535.5,547),(535.5,669)],
                       [(253.5,617),(253.5,598)],[(466.85,900),(505.15,900)],
                       [(554.85,902.5),(593.15,902.5)],[(535,553),(535,467)],
                       [(499,514),(572,514)],[(941.5,439),(941.5,421),(947.5,421),
                       (947.5,349.5),(911,349.5),(911,380)]])
        self.public=geo.STRtree([LineString([xy(*q) for q in path]) for path in public])
        geo.prepare(p.foot)
        geo.prepare(p.lanes)
        self.junctions=geo.STRtree([Point(*xy(*end)) for w in p.ways if w.motor
                                    for end in (w.line()[0],w.line()[-1])])

    def fit(self,g,curb=False):
        # The road centre has at least the same 1.04-cell offset tested in
        # xdu.plan.conflicts, even on a bend and before clipping the collision.
        if self.ways.query(g,predicate='dwithin',distance=51).size:return False
        if self.public.query(g,predicate='dwithin',distance=60).size:return False
        if self.cross.query(g,predicate='dwithin',distance=164).size:return False
        if self.objects.query(g,predicate='dwithin',distance=16).size:return False
        if curb and self.junctions.query(g,predicate='dwithin',distance=231).size:return False
        m=g.centroid;x=m.x;y=m.y
        for old in self.units:
            if abs(x-old.x)>695 or abs(y-old.y)>695:continue
            if old.shape.distance(g)<(92 if curb or old.curb else 34):return False
        land=Polygon([(a/48,b/48) for a,b in g.exterior.coords])
        p=self.p
        if curb:
            if not p.lanes.covers(land):return False
        elif not p.foot.covers(land) or p.lanes.intersects(land):return False
        return not (p.green.intersects(land) or p.water.intersects(land) or p.pit.intersects(land))

    def place(self,key,site,cx,cy,heading,*,curb=False):
        body=CARS[key]
        # CAD centres differ from Valve pivots, in particular for the box
        # truck and offset ambulance. Keep the bay aligned to the body centre.
        yaw=round(heading%360,2);a=radians(yaw)
        l,r,b,t,h=body.extent
        x=round(cx-.5*(l+r)*cos(a)+.5*(b+t)*sin(a))
        y=round(cy-.5*(l+r)*sin(a)-.5*(b+t)*cos(a))
        g=outline(x,y,yaw,key)
        if not self.fit(g,curb):return
        s=self.s;z=1 if curb else 2
        tags=[]
        for i in range(2 if body.glass else 1):
            name=VEHICLE+body.name+('_glass' if i else '')+'.mdl'
            s.prop('glass' if i else 'car',name,x,y,z,round((yaw-body.axis)%360,2))
            prop=s.props[-1];tags.append(prop)
            if not i and key not in ('rescue','taxi','bus'):
                prop['tint']=self.rng.choice(PAINTS)
        hulls=[shaped(s,frame(x,y,yaw,u,v,-w,w),z,z+top) for u,v,w,top in body.pieces]
        record=Parked(key,site,x,y,z,yaw,g,curb,tags,hulls)
        self.units.append(record)
        return record


# Physical bay centres are projected onto a surveyed row, at 3.75 m spacing.
# A dot leaves a deliberately unoccupied marked space and lowercase means
# that the driver reversed in. Decouple this from the order of the missions.
TYPES={'h':'small','s':'saloon','e':'eighty','u':'suv','v':'van'}
BAYS=(
    ('G 楼东北',904.6,689.0,0,'h..Us.e'),
    ('G 楼东北',912.0,689.0,180,'S.u..H.'),
    ('网安东南',757.9,432.6,90,'s..h.Ev..uS'),
    ('网安东南',757.9,439.8,270,'.U.sH...'),
    ('新综北侧',491.8,995.0,270,'U.s..eh'),
    ('老综北侧',551.8,987.0,90,'.hE..sU'),
    ('A 楼北侧',146.7,674.1,270,'hS...uH..s..E...h'),
    ('求真路中段',300.8,679.4,270,'u...hE..sh..S'),
    ('C 楼北侧',401.2,678.5,270,'s..HU..e..S'),
    ('教师公寓西侧',139.5,127.7,90,'.Vh.s..S..uh'),
    ('教师公寓西侧',139.5,144.3,270,'h..U...eS.V.'),
    ('南社区西侧',194,199.7,90,'S..h.V.uE..'),
    ('丁香南侧',322,209.3,90,'.hSU...e.H'),
    ('南社区东侧',409,206.1,270,'E..sH.v...U'),
)

def bays(f):
    s=f.s
    for name,u,v,direction,sequence in BAYS:
        for i,sym in enumerate(sequence):
            dx=0 if direction%180==0 else i*137
            dy=i*137 if direction%180==0 else 0
            x,y=xy(u,v);x+=dx;y+=dy
            if not f.fit(Polygon(frame(x,y,direction,-127,127,-64,64))):continue
            if sym!='.':
                yaw=direction+(180 if sym.islower() else 0)+f.rng.uniform(-2.2,2.2)
                car=f.place(TYPES[sym.lower()],name,x+f.rng.randint(-3,3),y+f.rng.randint(-3,3),yaw)
                if not car:continue
            patch(s,(x,y),254,128,direction,2.16,'scare_rd_parking')


def cone(f,x,y,z):
    shape=box(x-12,y-12,x+12,y+12)
    if (f.objects.query(shape,predicate='dwithin',distance=16).size or
        f.ways.query(shape,predicate='dwithin',distance=64).size or
        any(u.shape.distance(shape)<16 for u in f.units)):return
    f.s.prop('cone',CONE,x,y,z,f.rng.randrange(360))


def hospital(f):
    # The four cars and raised bays at y=924..930 belong to living_clinic.
    # Stand the ambulance in the free strip, rear step towards the entrance.
    for u,v,d in ((919,932.7,180),(919.8,932.6,180),(924,930.4,90),(919,932.7,0)):
        unit=f.place('rescue','校医院南侧',*xy(u,v),d)
        if unit:
            for a,b in ((202,-14),(242,-48)):
                theta=radians(unit.heading)
                cone(f,unit.x-a*cos(theta)-b*sin(theta),unit.y-a*sin(theta)+b*cos(theta),2)
            return


def curb(f,w,distance,key,reverse=False,skew=0):
    if distance<5.6 or distance>w.path.length-5.6:return
    # Calculate the tangent over the wheelbase, including at a survey corner.
    a=w.path.interpolate(distance-2.4);b=w.path.interpolate(distance+2.4)
    theta=degrees(atan2(b.y-a.y,b.x-a.x))+(180 if reverse else 0)
    m=w.path.interpolate(distance)
    if not skew:skew=f.rng.uniform(-1.25,1.25) if w.width>=8 else f.rng.uniform(-.24,.24)
    l,r,B,T,h=CARS[key].extent
    # Right-hand traffic. Inset from the white edge stripe, also leaving the
    # drain and the pavement outside it clear for lamps and tree wells.
    edge=w.width*24-25
    span=.5*((r-l)*abs(sin(radians(skew)))+(T-B)*abs(cos(radians(skew))))
    if edge-2*span<51.5:return
    t=radians(theta)
    cx=m.x*48+(edge-span)*sin(t)
    cy=m.y*48-(edge-span)*cos(t)
    # Include the overhang when checking a bend, not only the four tyres.
    c=cos(radians(theta+skew));d=sin(radians(theta+skew))
    if any(w.path.distance(Point((cx+u*c-v*d)/48,(cy+u*d+v*c)/48))>w.width/2-.41
            for u in ((l-r)*.5,(r-l)*.5) for v in ((B-T)*.5,(T-B)*.5)):return
    return f.place(key,w.name or '支路 '+str(w.code),cx,cy,theta+skew,curb=True)


# Only the larger streets have enough room for delivery, bus and taxi stops.
# A preferred point is a reference along a way, never a forced world position.
STOPS=(
    (159457649,941,754,'bus'),
    (155287601,130,628,'bus'),
    (155287602,695,834,'bus'),
    (159457644,862,676,'taxi'),
    (155287602,609,834,'taxi'),
    (155287601,130,837,'taxi'),
    (155287602,455,831,'box'),
    (155287602,570,832,'box'),
    (155287601,130,153,'pickup'),
    (159457653,319,379,'van'),
    (159457653,646,265,'box'),
    (155287600,720,518,'pickup'),
    (155287601,129,291,'box'),
    (159457644,682,674,'pickup'),
    (155287600,387,512,'van'),
    (155287602,840,837,'van'),
    (159457649,946,545,'van'),
)
INCIDENTS=(
    (155287602,241,732,'dented',-10),
    (155287601,129,527,'wreck',13),
    (159457653,809,384,'wreck',-9),
)
def special(f):
    for code,u,v,key,*tilt in (*INCIDENTS,*STOPS):
        w=f.p.by_id[code][0]
        centre=w.path.project(Point(u,v))
        car=None
        for delta in (0,6,-6,11,-11,16,-16,22,-22,29,-29):
            for reverse in (False,True):
                car=curb(f,w,centre+delta,key,reverse,*tilt)
                if car:break
            if car:break
        if not car or not tilt:continue
        # A short skid, faded radiator stain, stopped vehicle and safety cone
        # constitute an incident. They never close an intersection.
        t=car.heading-tilt[0]
        c=cos(radians(t));d=sin(radians(t))
        def at(dist,side=0):return car.x+dist*c-side*d,car.y+dist*d+side*c
        patch(f.s,at(-128),258,63,t,1.87,'scare_rd_brake')
        patch(f.s,at(85),87,49,car.heading+11,1.92,'scare_rd_tar')
        cone(f,*at(-174,-27),1)


# Keep open stretches between small clusters. Nothing lines the public
# plaza or the D/E arcade.
RUNS=(
    (155287601,19),(155287602,17),(155287600,14),(159457644,14),
    (159457649,7),(159457653,15),(159349084,7),
    (159349043,3),(159349118,2),(159457648,2),(243103693,4),
    (243103759,2),(243103868,3),(290834079,1),(290847634,2),
    (291113504,3),(291114298,2),(291114299,2),(291870032,4),
)
def streets(f):
    for code,quota in RUNS:
        w=f.p.by_id[code][0]
        n=0
        # Start away from cut ends. Use irregular clusters on alternating kerbs.
        starts=list(range(11,int(w.path.length)-7,13))
        f.rng.shuffle(starts)
        occupied=[]
        for offset in starts:
            if n>=quota:break
            d=offset+f.rng.uniform(-2.5,2.5)
            if any(abs(d-a)<25 for a in occupied):continue
            if code==159349084 and 420<w.path.interpolate(d).x<748:continue
            rev=f.rng.choice([False,True])
            count=1 if w.width<7 else f.rng.choice((1,1,2,2,3))
            last=''
            for j in range(min(count,quota-n)):
                choices=('saloon','saloon','suv','small','eighty','van')
                if w.width<8:choices=('small','saloon','eighty')
                if w.width<7:choices=('small',)
                key=f.rng.choice([k for k in choices if k!=last] or choices)
                stop=d+j*f.rng.uniform(7.6,9.2)
                unit=curb(f,w,stop,key,rev)
                if not unit and j==0:unit=curb(f,w,stop,key,not rev)
                if unit:
                    occupied.append(stop)
                    n+=1
                    last=key
                else:break


def candidates(s):
    """Nominate only intact, isolated 95s. This does NOT arm the parked cars.
    Removing every tagged solid and both props frees the full physics body.
    """
    order=[]
    for car in s.traffic_units:
        if car.key!='saloon':continue
        gap=min((car.shape.distance(other.shape) for other in s.traffic_units
                 if other is not car),default=9999)
        if gap<128:continue
        order.append((not car.curb,-gap,car.x,car.y,car))
    selected=[]
    for *_,car in sorted(order,key=lambda item:item[:4]):
        if any(hypot(a.x-car.x,a.y-car.y)<29*48 for a in selected):continue
        selected.append(car)
        if len(selected)==40:break
    s.alarm_slots={}
    for slot,car in enumerate(sorted(selected,key=lambda a:(a.y,a.x)),1):
        car.alarm=slot
        s.alarm_slots[slot]=(car.x,car.y,car.z,car.heading)
        for body in car.solids:body.alarm_slot=slot
        for prop in car.props:prop['_alarm_slot']=slot


def build(s,p):
    """Apply after frontages, before chapter-local closures or lamp placement."""
    if hasattr(s,'traffic_units'):return s.traffic_units
    group,tier=s.group,s.tier
    s.group,s.tier='traffic',0
    f=Clearance(s,p)
    hospital(f)
    bays(f)
    special(f)
    streets(f)
    s.traffic_units=f.units
    candidates(s)
    s.group,s.tier=group,tier
    return s.traffic_units


def check(s):
    """Read-only geometry and slot checks, using the uncut atlas."""
    from source import collision_brush
    from .plan import groundshape,conflicts
    from .audit import public,surface_map
    p=s.plan
    units=s.traffic_units
    assert 120<=len(units)<=220 and 20<=len(s.alarm_slots)<=50
    assert any(v.key=='rescue' for v in units)
    assert sorted(s.alarm_slots)==list(range(1,len(s.alarm_slots)+1))
    occupied=geo.STRtree([groundshape(o) for o in s.boxes if o.group!='traffic' and
                          o.tier!=-1 and o.b[2]<144 and o.b[5]>5 and collision_brush(o)])
    pavement=geo.STRtree([Polygon([v[:2] for v in poly]) for _,_,poly,mat in s.surfaces
                          if mat in ('rd_asphalt','rd_lane','rd_slab','rd_court','rd_tile','rd_granite')])
    for i,car in enumerate(units):
        shape=car.shape
        assert not occupied.query(Polygon([(x/48,y/48) for x,y in shape.exterior.coords]),
                                  predicate='intersects').size,car.site
        for point in [shape.centroid,*map(Point,shape.exterior.coords[:-1])]:
            assert pavement.query(point,predicate='intersects').size,(car.site,point)
        assert not any(o.shape.intersects(shape) for o in units[:i]),car.site
        assert len(car.props)==1+int(CARS[car.key].glass)
        assert all(prop['origin']==[car.x,car.y,car.z] for prop in car.props)
        assert all(prop['yaw']==car.props[0]['yaw'] for prop in car.props)
        if car.alarm:
            assert car.key=='saloon'
            assert s.alarm_slots[car.alarm]==(car.x,car.y,car.z,car.heading)
            assert all(o.alarm_slot==car.alarm for o in car.solids)
            assert all(a['_alarm_slot']==car.alarm for a in car.props)
        assert all(collision_brush(o) for o in car.solids)
    assert not conflicts(s,p,1.04)
    report=public(s,surface_map(s))
    assert not report['errors'],report['errors'][:5]
    for key in ('routes','lines'):
        assert not any(d['missed'] for d in report[key].values()),report[key]
    return report


if __name__=='__main__':
    from .outdoors import atlas
    scene=atlas()
    cars=scene.traffic_units
    print('New vehicles',len(cars),'candidate slots',len(scene.alarm_slots))
    print(Counter(v.site for v in cars))
    print(Counter(v.key for v in cars))
    report=check(scene)
    print('Checked',report['roads'],'roads,',len(report['routes']),'public routes and',
          len(report['lines']),'direct crossings.',report['tests'])
