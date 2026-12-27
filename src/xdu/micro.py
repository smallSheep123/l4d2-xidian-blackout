"""Street-level evidence of use. Coordinates follow road tangents, not a square grid."""
from math import sin,cos,pi,hypot,floor,ceil,atan2,degrees,radians
from random import Random
from collections import defaultdict
from shapely import Point,LineString,Polygon,box,STRtree
from shapely import prepare
from .world import SCALE,xy,uv
from .plan import obstacles,groundshape,PRIMARY,SECOND
from .planar import beam,band,wall,walk,join
from .fixtures import hull,prop,rod
from .streets import patch
from .routes_public import TRIPS
from source import HIDE

def where(a,b):
    return Point(a/48,b/48)

class Placement:
    def __init__(self,s,p):
        # Preserve the corridor between route and threshold. The park rail
        # counts as an obstacle even at the end of a slightly oblique road.
        keep=[g for g,o in obstacles(s,0,144)]
        keep.extend(Point(*uv(e.x,e.y)).buffer(2.0) for e in s.entrances)
        keep.extend(line.buffer(1.55) for e,line in p.portals)
        keep.extend(Point(*uv(x,y)).buffer(1.6) for name,x,y,yaw,*z in s.points if not z or z[0]<25)
        keep.extend(LineString(pts).buffer(1.22,quad_segs=1) for name,d,pts in TRIPS.values())
        keep.extend(Point(*uv(*p['origin'][:2])).buffer(.97) for p in s.props
                    if p['kind'] in ('bench','cone','bin','lamp','turnstile','tree','cherry') and p['origin'][2]<54)
        keep.extend([p.pit,p.green,p.water,p.sites,p.bridgebed,p.pathbeds])
        self.fixed=STRtree(keep)
        self.added=defaultdict(list)
        self.p=p
    def free(self,x,y,radius,space=0):
        if self.fixed.query(Point(x,y),predicate='dwithin',distance=radius).size:return False
        if self.p.center.distance(Point(x,y))<radius+1.13:return False
        i,j=floor(x/21),floor(y/21)
        for a in range(i-1,i+2):
            for b in range(j-1,j+2):
                for u,v,r in self.added.get((a,b),()):
                    if hypot(x-u,y-v)<radius+r+space:return False
        return True
    def occupy(self,x,y,r):
        self.added[floor(x/21),floor(y/21)].append((x,y,r))

def verge(s,p,site):
    # A stop is a modest steel canopy between the flow of people and the
    # street. Shattered acrylic panels are original art; no new route labels.
    spots=[]
    for a,b,u,v,d in p.kerbs:
        if d<8.7:continue
        q=Point((a[0]+b[0])/96-v*1.06,(a[1]+b[1])/96+u*1.06)
        if not p.paving.covers(q) or p.lanes.distance(q)<.96:continue
        if p.foot.distance(q)<2.3 or p.sites.distance(q)<5:continue
        spots.append((q.x,q.y,u,v))
    keep=[]
    # Neighbourhoods follow the published campus shuttle destinations.
    # This is scenery, not a current stop map.
    for U,V in [(945,581),(126,703),(477,835),(308,898),(646,832),(283,389),
                (844,678),(250,667),(117,443),(133,879),(408,583),(946,453)]:
        for x,y,u,v in sorted(spots,key=lambda a:hypot(U-a[0],V-a[1])):
            if hypot(U-x,V-y)>28:break
            if any(hypot(X-x,Y-y)<94 for X,Y in keep):continue
            if not all(site.free(x+u*k,y+v*k,.99) for k in (-2.15,-1,0,1,2.15)):continue
            x0,y0=xy(x,y)
            alpha=degrees(atan2(v,u))
            prop(s,'shuttle','street/bus_stop',x0,y0,5,alpha)
            for side in (-1,1):
                a=x0+u*102*side;b=y0+v*102*side
                beam(s,(a+22*v,b-22*u),(a-30*v,b+30*u),7,4,113)
            a=(x0-u*103-v*31,y0-v*103+u*31);b=(x0+u*103-v*31,y0+v*103+u*31)
            beam(s,a,b,6,5,108)
            wall(s,(a[0]+v*5,a[1]-u*5),(b[0]+v*5,b[1]-u*5),14,82,'scare_rd_panes')
            p0=(x0-96*u-6*v,y0-96*v+6*u);p1=(x0+40*u-6*v,y0+40*v+6*u)
            beam(s,p0,p1,25,5,26)
            prop(s,'opencase','waterfront/suitcase_open',x0+u*65+v*4,y0+v*65-u*4,6,alpha+36)
            prop(s,'papers','junk/garbage_newspaper001a',x0+u*19+v*23,y0+v*19-u*23,7,alpha+12)
            if len(keep)%3!=1:s.pools.append((x0,y0,87,(74,69,47),212))
            site.occupy(x,y,3)
            keep.append((x,y))
            break
    s.stops=keep

# Working lanterns at exposed corners along the east road, southern labs
# and residential crosswalks. Keep the post position and all random choices
# stable, including on maps that share only the far side of a junction.
RESTORED_LAMPS={
    (35624,28251),(39244,28251),(45009,29506),
    (28956,15124),(37016,12561),(37492,11444),
    (44751,24274),(12176,10519),(6961,34047),(9533,18951),(6447,25479),
    (7758,33623),(31706,29877),(35622,34946),(45446,35704),
    (35199,37954),(26465,46315),(22122,39124),(35622,32853),
    (12781,39288),
}


def lamps(s,p,site):
    posts=[]
    nums={'lit':0,'out':0,'low':0}
    rng=Random(441577)
    for w in p.ways:
        if w.kind not in ('avenue','road') or w.path.length<16.8:continue
        dist=14+rng.random()*7
        i=rng.randrange(2)
        while dist<w.path.length-3:
            q=w.path.interpolate(dist)
            before=w.path.interpolate(dist-.72)
            after=w.path.interpolate(dist+.72)
            a=atan2(after.y-before.y,after.x-before.x)
            for side in ((-1,1) if i%2==0 else (1,-1)):
                tx,ty=side*cos(a),side*sin(a)
                x=q.x-ty*(w.width/2+.82)
                y=q.y+tx*(w.width/2+.82)
                center=Point(x,y)
                if p.lanes.distance(center)<.55 or not p.paving.covers(center):continue
                if p.foot.distance(center)<1.95 or p.sites.distance(center)<3.4:continue
                if any(hypot(x-X,y-Y)<11.0 for X,Y in posts):continue
                if not site.free(x,y,.63,1.9):continue
                # The native model's arm is along local +Y.
                X,Y=xy(x,y)
                night=rng.random()<.61
                restored=(X,Y) in RESTORED_LAMPS and not night
                name='c17/lamppost03a_'+('on' if night or restored else 'off')
                angle=degrees(atan2(-ty,-tx))
                prop(s,'lamp',name,X,Y,5,angle)
                hull(s,X-9,Y-9,3,X+9,Y+9,406)
                samp=(int(X+ty*99),int(Y-tx*99))
                if night:
                    # Project the direct patch of a high street light into
                    # the lower lighting layer and keep the fixture above it.
                    tint=rng.choice(((92,71,43),(116,77,43),(69,98,112),(92,98,87)))
                    s.pools.append((*samp,131,tint,rng.randrange(515,697)+49))
                    s.high_lamps.append((*samp,436,tint))
                elif restored:
                    tint=(108,83,58) if (X+Y)%3 else (68,90,106)
                    s.pools.append((*samp,126,tint,633))
                    s.high_lamps.append((*samp,436,tint))
                nums['lit' if night or restored else 'out']+=1
                posts.append((x,y));site.occupy(x,y,1.31)
                if rng.random()<.2:
                    s.tier=1
                    patch(s,(X+tx*9,Y+ty*9),99,51,angle,5.38,'scare_rd_tar')
                    s.tier=0
                break
            i+=1
            dist+=rng.uniform(15.9,20.4) if w.kind=='avenue' else rng.uniform(19,25)
    # Low post lamps along the lakeside and the more sinuous paths.
    for w in p.ways:
        if w.kind!='path' or w.path.length<24:continue
        if w.path.distance(p.water)>13 or w.path.intersects(p.pit):continue
        d=rng.uniform(7,13)
        while d<w.path.length-2:
            a=w.path.interpolate(d);b=w.path.interpolate(d+1)
            theta=atan2(b.y-a.y,b.x-a.x)
            shift=.5*w.width+.56
            for side in (1,-1):
                x=a.x-side*shift*sin(theta);y=a.y+side*shift*cos(theta)
                if not site.free(x,y,.37,3) or p.water.distance(Point(x,y))<1:continue
                X,Y=xy(x,y)
                prop(s,'shortlamp','waterfront/street_lamp01_on',X,Y,0,degrees(theta))
                hull(s,X-6,Y-6,0,X+6,Y+6,156)
                s.pools.append((X,Y,113,(81,56,34),277))
                nums['low']+=1
                site.occupy(x,y,2)
                break
            d+=rng.uniform(9,15)
    s.post_counts=nums


def service(s,p,site):
    # Separate waste collection, hydrants and abandoned bags. The burnt-out
    # stretch behind one block need not echo on the next.
    rng=Random(10501)
    counts=defaultdict(int)
    for a,b,u,v,d in p.kerbs:
        if d<6.0:continue
        n=max(1,round(d/21))
        for k in range(n):
            if rng.random()<.36:continue
            pos=(k+rng.uniform(.32,.68))/n
            x=(a[0]*(1-pos)+b[0]*pos)/48-v*.89
            y=(a[1]*(1-pos)+b[1]*pos)/48+u*.89
            m=Point(x,y)
            if not p.paving.covers(m) or p.lanes.distance(m)<.66:continue
            if p.foot.distance(m)<2.0 or p.sites.distance(m)<2.4:continue
            alpha=degrees(atan2(v,u))
            cr=abs(x-529)<85 and y>630
            style=rng.choice(['hydrant','bin','bin','traveller','papers','papers',
                              'papers' if cr else 'spill','rubble','papers' if cr else 'dump'])
            radius={'hydrant':.47,'traveller':.61,'bin':.63,'dump':1.29,'papers':.86,'spill':1.31,'rubble':.81}[style]
            if not site.free(x,y,radius,1.):continue
            X,Y=xy(x,y)
            biasX,biasY=round(36*u),round(36*v)
            if style=='hydrant':
                prop(s,'hydrant',rng.choice(['street/firehydrant','urban/fire_hydrant001']),X,Y,5,alpha-90)
                hull(s,X-10,Y-11,4,X+10,Y+11,46)
            elif style=='bin':
                prop(s,'bin','street/trashbin01',X,Y,6,alpha-90)
                hull(s,X-16,Y-16,4,X+16,Y+16,54)
            elif style=='dump':
                prop(s,'skipbin',rng.choice(['junk/dumpster','junk/dumpster_2']),X,Y,5,alpha-90)
                beam(s,(X-u*37,Y-v*37),(X+u*37,Y+v*37),51,4,58)
            elif style=='traveller':
                case=rng.randrange(4)
                if case==0:
                    prop(s,'opencase','waterfront/suitcase_open',X,Y,5,rng.randint(0,359))
                    prop(s,'papers','junk/garbage_newspaper001a',X-biasX,Y-biasY,7,alpha+16)
                else:
                    prop(s,'luggage','unique/airport/luggage'+str(case),X,Y,6,alpha+rng.uniform(-90,90))
                    beam(s,(X-u*13,Y-v*13),(X+u*13,Y+v*13),19,4,(0,43,28,31)[case])
            elif style=='spill':
                prop(s,'trash',rng.choice(['junk/trashcluster01a','junk/trashcluster01b']),X,Y,9,alpha-90)
                beam(s,(X-u*38,Y-v*38),(X+u*38,Y+v*38),31,3,36)
            elif style=='rubble':
                for i in range(rng.randint(3,6)):
                    x0=X+rng.randint(-33,35);y0=Y+rng.randint(-35,35)
                    kind,z=rng.choice([('02a',5),('09a',4),('03a',4)])
                    prop(s,'rubble','debris/concrete_chunk'+kind,x0,y0,z+2,rng.randrange(360))
                    s.props[-1]['_tier']=1
                patch(s,(X,Y),85,44,alpha,5.31,'scare_rd_patch')
            else:
                path=rng.choice(['fairgrounds/garbage_pile03','fairgrounds/garbage_pile02','fairgrounds/garbage_pile01'])
                prop(s,'papers',path,X,Y,5.5,rng.randint(0,359))
                if rng.random()<.4:
                    prop(s,'papers','junk/garbage_newspaper001a',X+biasX,Y+biasY,7,alpha+rng.randint(-90,90))
                s.props[-1]['_tier']=1
            if style in ('dump','spill','bin'):
                s.tier=1
                prop(s,'papers','fairgrounds/garbage_pile01',X+biasX,Y+biasY,5.28,rng.randrange(360))
                patch(s,(X,Y),88,54,alpha,5.31,'scare_rd_tar')
                s.tier=0
            site.occupy(x,y,radius)
            counts[style]+=1
    s.waste_counts=dict(counts)

def build(s,p):
    s.tier=0;s.group='public_furniture'
    s.high_lamps=[]
    site=Placement(s,p)
    verge(s,p,site)
    lamps(s,p,site)
    service(s,p,site)
    s.tier=0;s.group='site'

def banks(s,p):
    """Graded soil within the closed planting beds. Raise shrubs and roots
    by the true triangle height. A path or gate is never on a visual slope."""
    import numpy as np
    from scipy.spatial import Delaunay
    import shapely as geo
    rows=defaultdict(list)
    for row in s.props:
        if '_garden' in row:rows[row['_garden']].append(row)
    s.group='berm';s.tier=0
    sites=0;peaks=[]
    for i,g in enumerate(p.parks):
        if g.area<424 or not rows[i]:continue
        rng=Random(7102+i)
        lo,b,r,t=g.bounds
        if min(r-lo,t-b)<10:continue
        coast=g.boundary
        q=g.buffer(-2.4,quad_segs=1)
        if q.is_empty:continue
        keys=[*g.exterior.coords[:-1]]
        for hole in g.interiors:keys.extend(hole.coords[:-1])
        z=[.01]*len(keys)
        size=16 if g.area<1300 else 19
        v=b+rng.uniform(2.5,8.0)
        field=[]
        while v<t:
            x=lo+rng.uniform(4,12)
            while x<r:
                X,Y=x+rng.uniform(-2.0,2.0),v+rng.uniform(-2.0,2.0)
                if geo.contains_xy(q,X,Y):field.append((X,Y))
                x+=size
            v+=size*.91
        if not field:
            pt=q.representative_point()
            field=[(pt.x,pt.y)]
        for x,y in field:
            d=coast.distance(Point(x,y))
            z.append(round(min(88,d*6.1)*(.65+.25*sin(x*.189+y*.065)+rng.uniform(-.12,.1)),3))
            keys.append((x,y))
        points=np.array(keys);z=np.asarray(z)
        tri=Delaunay(points)
        geoms=geo.polygons(points[tri.simplices])
        valid=geo.covers(g.buffer(.007,quad_segs=1),geoms)&(z[tri.simplices].max(axis=1)>1.5)
        if not any(valid):continue
        key=('rd_verge' if g.area<960 else rng.choice(('rd_shadow','rd_moss','rd_verge')))
        sites+=1;peaks.append(max(z))
        verts=[(round(x*48,4),round(y*48,4),float(h)) for (x,y),h in zip(keys,z)]
        for a,b,c in tri.simplices[valid]:
            s.facet([verts[c],verts[b],verts[a]],key)
        # Locate the same triangle a plant was sited on, using barycentrics.
        for obj in rows[i]:
            x,y=uv(*obj['origin'][:2]);ind=tri.find_simplex((x,y)).item()
            if ind<0 or not valid[ind]:continue
            basis=tri.transform[ind]
            u,v=basis[:2]@([x,y]-basis[2])
            a,b,c=z[tri.simplices[ind]]
            root=u*a+v*b+(1-u-v)*c
            obj['origin'][2]=round(max(0.,root-(3 if obj['kind']=='tree' else 5)),2)
    s.berms=(sites,round(max(peaks,default=0),1))
    s.group='site'
