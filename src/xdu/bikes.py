"""Two-wheel parking. Called after campus_plan and before gardens.reserve.

Run python -B -m xdu.bikes with src on PYTHONPATH to check all the sites.
The rows use the campus grid, while a single vehicle is dimensioned in HU.
"""
from random import Random
from shapely import box
from source import HIDE
from .living import Front,xy
from .planar import join


# key, label, centre in grid, direction faced by the vehicles (W E S N),
# number of 5-space bays, short gaps, canopy ('-' open), outlet rail.
# Decorative vehicles are intentionally clustered rather than a full rack
# of identical machines. One compact, solid brush covers each occupied run.
ROWS=(
    ('h18w','海棠 18 西侧长棚',314.5,839.5,1,12,
        '033302103210','grey',False),
    ('h18n','海棠 18 西侧转角',317.875,863,2,3,'230','grey',False),
    ('h18c','海棠 18 院内',357.8,866.48,2,2,'23','blue',False),
    ('h20','海棠 20 南侧',409,837.2,2,4,'2314','-',True),
    ('h21','海棠 21 北侧',165,777,3,5,'02143','-',True),
    ('h22','海棠 21、22 前庭',211.4,743.7,2,6,'031302','blue',False),
    ('wc','新综西南侧',457.1,877.6,0,4,'3023','blue',False),
    ('ec','老综北段取件区外沿',554.8,944.2,0,3,'230','-',False),
    ('clinic','校医院西南侧',890.8,925.4,2,5,'32302','grey',True),
    ('hc','海棠餐厅广场西南角',274.4,909.6,3,3,'130','-',True),
    ('dxc','丁香餐厅南侧',238.8,328.2,2,1,'3','-',True),
    ('a','A 楼北侧',163.4,659.6,3,5,'30412','-',False),
    ('b','B 楼南门西侧',296.4,596.7,2,4,'2203','-',False),
    ('c','C 楼北停车带',427.5,678.8,2,6,'031230','-',False),
    ('g','巨构 G 栋路北',800,683.7,2,5,'02341','-',True),
)


def vehicle(s,x,y,z,side,index):
    """Longitudinal u points at the front wheel. v is the handlebar axis.

    Two independent end profiles, a longitudinal frame and real tread,
    saddle, grips, basket or fairing. The thin spoke faces use double-sided
    alpha test. The geometry is visible head-on and from the floors above.
    """
    f=Front(s,x,y,side)
    motor=index>=4
    count=0
    def face(points,mat):
        nonlocal count
        s.facet(tuple((*f.pt(u,v),z+h) for u,v,h in points),mat)
        count+=1
    def top(l,b,r,t,h,mat):
        face(((l,t,h),(r,t,h),(r,b,h),(l,b,h)),mat)
    # A single rendered face for each of the perforated metal assemblies.
    f.skin(-32,0,z,32,z+40,'scare_bike_side'+str(index))
    front=(2,3,1,0)[side]
    for u,k,h,m in ((18,front,0,'front'+str(2 if index==2 else int(motor))),
                    (9,front,20,'handle'+str(int(motor))),
                    (-18,front^1,0,'rear'+str(int(motor)))):
        s.skin(*f.bounds(u-1,-12,z+h,u+1,12,z+40),'scare_bike_'+m,(k,),'fit')
    top(-32,-9,32,9,.05,'scare_bike_shade')
    # Leave only the exposed tread. The rear mudguard and pressed body
    # already cover the back wheel of the scooter.
    r=9 if motor else 12
    half=1.65 if motor else .83
    for u in (-19,19):
        for a,b,c,d in ((u-r,r,u,2*r),(u,2*r,u+r,r)):
            if u<0 and (motor or a==u):continue
            if motor and a!=u:continue
            face(((a,half,b),(c,half,d),(c,-half,d),(a,-half,b)),'bike_rubber')
    if motor:
        # Wrap-around saddle with sloping enamel side panels and flat deck.
        face(((-25,4,26),(-20,6,26),(-4,6,26),(0,4,26),(0,-4,26),
              (-4,-6,26),(-20,-6,26),(-25,-4,26)),'bike_rubber')
        for j in (-1,1):
            poly=((-23,5*j,24),(-2,5*j,24),(-5,5*j,13),(-19,5*j,16))
            face(poly if j<0 else poly[::-1],'bike_fairing'+str(index))
        top(-6,-5,12,5,11,'bike_rubber')
        face(((12,5,12),(16,4,30),(16,-4,30),(12,-5,12)),'bike_fairing'+str(index))
    else:
        face(((-15,2,33),(-12,4,33),(-5,1,33),(-5,-1,33),(-12,-4,33),(-15,-2,33)),
             'bike_rubber')
        top(-4,-6,0,6,7,'iron')
        if index!=2:
            top(14,-6,24,6,25,'iron')
            for j in (-1,1):top(13,7*j-.5,26,7*j+.5,33,'iron')
    return count+4


def fallen(f,u,v,z):
    """Front wheel stripped, lying flat in a disused space. No trip wall."""
    x,y=f.pt(u,v)
    f.s.skin(x-32,y-20,z,x+32,y+20,z+1,'scare_bike_side3',(5,),'fit')
    # A gouged crank and the handlebars project above the abandoned frame.
    f.s.skin(x-4,y-15,z+1,x+1,y-14,z+7,'bike_rubber',(2,),'fit')
    f.s.skin(x+7,y+15,z+1,x+9,y+16,z+12,'iron',(2,),'fit')


def canopy(f,span,style,edge):
    """Low twin-pitch roof, open underneath. Each eave has a steel return."""
    s=f.s
    top='bike_roof' if style=='blue' else 'roof'
    seg=max(1,round(2*span/342))
    for j in (-1,1):
        for i in range(seg):
            l,r=-span+round(2*span*i/seg),-span+round(2*span*(i+1)/seg)
            a=tuple((*f.pt(u,v),z) for u,v,z in
                ((l,0,132),(r,0,132),(r,-j*edge,115),(l,-j*edge,115)))
            if j<0:a=a[::-1]
            s.facet(a,top)
            s.facet(a[::-1],'iron')
        f.skin(-span,-j*edge,109,span,115,'silver',j<0)
    # The columns are small real solids. Use a hand-selected central
    # support line so players can walk up to either edge of the canopy.
    for i in range(seg+1):
        u=-span+11+round((2*span-22)*i/seg)
        p=64 if edge>64 else edge-9
        s.tier=0
        f.box(u-3,p-3,6,u+3,p+4,119,'iron')
        s.tier=1
        f.skin(u-7,p-7,6,u+7,17,'stone')
        for j in (-1,1):
            a=tuple((*f.pt(u,v),z) for v,z in ((0,121),(j*edge,109),(j*edge,115),(0,132)))
            s.facet(a,'silver')
            s.facet(a[::-1],'silver')
        if i<seg and not i%2:
            a=u+104
            f.s.skin(*f.bounds(a-28,-37,116,a+28,-29,117),'tube',(4,),'fit')


def row(s,key,name,u,v,side,bays,filled,roof,power):
    assert bays==len(filled)
    s.group='bike_'+key
    f=Front(s,*xy(u,v),side)
    half=86*bays
    depth=49 if key=='h18c' else 96 if roof!='-' else 64
    l,b,_,r,t,h=f.bounds(-half,-depth,0,half,depth,132 if roof!='-' else 50)
    site=s.site(name,*s.uv(l,b),*s.uv(r,t),h)
    # The repeated slab remains visible where a road or lawn is clipped.
    s.tier=0
    level=8 if key=='h18c' else 6
    f.pavement(-half,-depth,half,depth,'rd_slab',level)
    if roof!='-':canopy(f,half,roof,depth)
    if power:
        # Leave an end return on the apron at Haitang 20. The corner
        # between this rack and the brick pier is the approach to HT18.
        # The parked vehicles and rail stop just short of this turn.
        s.tier=1
        end=half-36 if key=='h20' else half
        f.box(-half,44,35,end,48,39,'iron',decor=key!='h20')
        if key=='h20':
            # Provide steel feet at the four bay joints and the end of
            # the shortened charging strip. Only the metal itself is solid.
            for foot in [-half+6+i*172 for i in range(bays)]+[end-6]:
                f.box(foot-5,41,6,foot+5,51,8,'iron',decor=True)
                f.box(foot-2,44,8,foot+2,48,35,'silver')
                f.box(foot-3,43,27,foot+3,49,30,'iron',decor=True)
    rng=Random(2087+sum(map(ord,key)))
    crack=False
    wheels=faces=0
    for i,count in enumerate(map(int,filled)):
        mid=-half+86+i*172
        s.tier=1
        s.facet(tuple((*f.pt(mid+a,b),level+.65) for a,b in
                ((-86,36),(86,36),(86,-49),(-86,-49))),'scare_bike_bays')
        if power:
            f.skin(mid-86,43,32,min(mid+86,end),42,'bike_outlets')
            if key!='h20':
                f.skin(mid-86,44,6,mid-74,35,'scare_bike_post')
                if i==bays-1:f.skin(mid+74,44,6,mid+86,35,'scare_bike_post')
        if not count:
            if not crack and key in ('c','wc','h18w','b','h22'):
                fallen(f,mid,-5,7)
                crack=True
            continue
        start=mid-69+34*rng.randint(0,5-count)
        o=f.box(start-10,-32,level,start+34*(count-1)+10,26,level+31,HIDE)
        o.bike_row=True
        for j in range(count):
            style=rng.choice((4,5,6,4,1) if power else (0,1,2,0,4,5,6))
            x,y=f.pt(start+34*j,-6+rng.randint(-4,4))
            orient=(3,2,0,1)[side]
            if not power and rng.random()<.2:orient^=1
            faces+=vehicle(s,x,y,level+1,orient,style)
            wheels+=1
    assert faces<=13*wheels
    return site,wheels,faces,int(crack)


def build(s,p):
    """Register all parking strips and update the plan's cached ground masks."""
    group,tier=s.group,s.tier
    stats=[row(s,*spec) for spec in ROWS]
    s.group,s.tier=group,tier
    beds=join(box(*(a/48 for a in site.rect)) for site,*_ in stats)
    p.sites=p.sites.union(beds)
    p.aprons=p.aprons.union(beds.buffer(.4,quad_segs=1).difference(p.lanes))
    return stats


def check():
    import numpy as np
    from shapely import Point
    from .world import campus
    from .crossings import campus_plan
    from .plan import conflicts,obstacles
    from .gardens import reserve
    from .living_check import corridors
    from .bikes_art import paints
    from source import decoration
    s=campus()
    p=campus_plan(s)
    prev=obstacles(s)
    origin=len(s.surfaces)
    marker=len(s.boxes)
    stats=build(s,p)
    reserve(s,p)
    paths=conflicts(s,p,1.04)
    print('Roads',len(p.ways),'conflicts',paths)
    for site,n,k,down in stats:
        area=box(*(a/48 for a in site.rect))
        hits={o.group for g,o in prev if g.intersection(area).area>.01}
        count=sum(key==site.key for key,*_ in s.surfaces[origin:])
        count+=sum(m!=HIDE for o in s.boxes[marker:] if o.group==site.key for m in o.mats)
        print(site.key,'upright',n,'vehicle faces',k,'stripped',down,'all faces',count)
        assert not hits,(site.key,'building',hits)
        assert p.green.intersection(area).area<.001,site
    assert not paths
    bodies=[(g,o) for g,o in obstacles(s) if o.group.startswith('bike_')]
    for i,(g,o) in enumerate(bodies):
        assert not g.intersects(p.lanes),('vehicle lane',o.group,o.b)
        assert not any(g.intersection(other).area>.01 for other,_ in bodies[i+1:]),o.b
        for e,v in p.portals:assert v.distance(g)>1.04,('door',o.group,e.name)
        for e in s.points:
            if len(e)>4 and e[4]>40:continue
            assert Point(e[1]/48,e[2]/48).distance(g)>1.04,('camera',o.group,e[0])
    needed={m.removeprefix('xdu/') for o in s.boxes[marker:] for m in o.mats}
    for key,tier,poly,material in s.surfaces[origin:]:
        needed.add(material)
        q=np.asarray(poly,dtype=float)
        n=np.cross(q[2]-q[0],q[1]-q[0])
        assert 3<=len(q)<=8 and np.linalg.norm(n)>1,(key,material,poly)
        n/=np.linalg.norm(n)
        assert np.max(abs((q-q[0])@n))<.002,(key,'warped',material)
        for i in range(len(q)):
            assert np.cross(q[i]-q[i-2],q[i-1]-q[i-2])@n>0,(key,'concave',material)
    have={m for m,im in paints()}
    assert have=={m for m in needed if m.startswith(('bike_','scare_bike'))},have-needed
    print('Materials',len(have),'hulls',len(bodies))
    print('Sites, upright, faces, stripped',len(stats),*(sum(a[i] for a in stats) for i in (1,2,3)))
    print('Open corridors',corridors(s,[o.b for o in s.boxes if o.tier>=0 and not decoration(o) and not o.owner]))
    return s,p,origin


if __name__=='__main__':
    check()
