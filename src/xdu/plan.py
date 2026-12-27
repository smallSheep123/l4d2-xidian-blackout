"""South campus public right-of-way and outdoor uses, before any campaign gates.

The survey is in a local north-up rectified frame. OSM way IDs remain queryable.
A pavement dimension is a full width. A walk margin is per side. Real distances
are derived from the campus perimeter, independent of player speed or difficulty.
"""
from dataclasses import dataclass
from pathlib import Path
import json, math
from collections import defaultdict
from shapely import box,Point,Polygon,LineString
import shapely as geo
from .planar import parts,join
from .world import SCALE,uv
from source import collision_brush

METERS=1.322
ROWS={r['id']:r for r in json.loads((Path(__file__).resolve().parents[1]/'survey.json').read_text('utf8'))['objects']}
RIM=Polygon(ROWS[287806713]['poly'])
RING=Point(535,514)
# The map boundary at the main gate follows the *inside* of the gatehouse.
SITE=RIM.union(box(955,551,1008,644)).union(box(513,997,547,1012)).union(box(717,1000,754,1010.8))
NAMES={155287600:'砺学路',155287601:'梧桐大道',155287602:'厚德路',
       159457644:'求真路',159457649:'银杏大道',159457653:'笃行路',
       159349084:'新长征路',159457648:'海棠二路',243103868:'海棠路'}
# Stale or extramural streets. The four monument steps are built in 3D.
OMIT={159349073,166446445,166446450,291114305,291114306,477160919,477160920,477160921,477160924,
      291113505}
PRIMARY={155287600,155287601,155287602,159457644,159457649,159457653,159349084}
SECOND={158043079,158043077,159349118,159348989,159349007,159349043,
        159457648,243103693,243103759,243103868,290834082,290834079,290847634,
        291114298,291114299,159349003,291870032,291113504}
# Corrected crossings at grade. All other survey bends are retained.
RETRACE={
    155287602:[*ROWS[155287602]['poly'][:-1],[1004,838]],
    # Permanent fence outside south pitch, rear service entrance to waste plant,
    # two doors facing each other between pool and sports annex, and covered
    # walkway on the dining hall south face. All are tighter than a two-way road.
    1434552850:[[-2,369.7],[82,369.8],[118.5,370],[129,373]],
    361243963:[[3,185],[5,90],[6,42],[10,28],[20,23],[65,23],[71.5,29],[76,42],[76,91],[71,94]],
    159349043:[[3,185],[42,186],[71,190],[86,192],[115,192],[130,188],[181,188],[457,192]],
    1434552859:[[956,459],[958,390],[960,301],[951,296.5],[938,295.5],[867,295.5],[852,298],[851,335]],
    243104053:[[390,333],[384,329],[336,326],[288,324],[272,323.3],[221,323.3],[201,325],[129,325]],
    158043079:[[262,668],[262,699],[262,742],[261,784],[263,805],[263.8,835],[263.8,851],[261,872],[260,897],[261,997]],
    243103693:[*ROWS[243103693]['poly'][:-2],[772,-121],[792,-150],[795,-170]],
    291870033:[[737,903],[737,1003.5]],
    291870032:[[599,902],[600,982],[600,997],[600,1003],[668,1004],[721,1003.35],[735,1003.35],[744,1004.1],[766,1006.7],[790,1006.7],[804,1006],[872,1007],[872,937],[872,905]],
    478038414:[[479,900],[494,900]],
    478038413:[[494,900],[504,900],[515,899]],
    243103867:[[463,1002],[394,1000],[328,999],[261,997],[197,997],[129,998],[61,997],[8,996],
               [3,996],[0,995],[-1,992],[-1.35,965],[-1.4,963],[-7.3,959],[-7.5,900],[-7.2,848],[-5,839],[-5,834],[-5,786],[-5,779],[-2,703]],
    290834084:[[530,1012],[530,1004],[530,998]],
    291114310:[[534,545],[534,555],[534,574],[535.5,590]],
    159349003:[[943,622],[956,622],[963,621],[972,617],[976,611],[978,604],[978,593],[975,585],[968,579],[961,575],[944,574]],
    159349007:[[842,628],[750,627],[689,628],[630,625],[599,622],[579,623],[525,624],[466,625],[345,634],[345,641],[345,646],[344,669]],
}
@dataclass(frozen=True)
class Way:
    code:object
    name:str
    kind:str
    path:LineString
    width:float
    walk:float
    @property
    def motor(self):
        return self.kind in ('avenue','road','lane')
    @property
    def land(self):
        return self.width/2+self.walk
    @property
    def metres(self):
        return self.path.length*METERS
    def line(self):
        return list(self.path.coords)
    def stroke(self,pad=0):
        return self.path.buffer(self.width/2+pad,quad_segs=3,cap_style=1,join_style=2,mitre_limit=1.9)

class Plan:
    def __init__(self):
        self.ways=[]
        self.zones=[]
        self.exempt=[]
        self.no_fill=[]
        self.gates=[]
        self.views=[]
        self.counter=0
    def way(self,label,kind,width,walk,pts,code=None):
        line=LineString(pts)
        if code is None:
            self.counter+=1
            code='link%03d'%self.counter
        if not line.is_ring and not SITE.covers(line):line=line.intersection(SITE)
        for seg in parts(line,LineString):
            if seg.length<.20:continue
            seg=geo.remove_repeated_points(seg,.005)
            self.ways.append(Way(code,label,kind,seg,width,walk))
    def path(self,label,width,*pts):
        self.way(label,'path',width,0,pts)
    def lane(self,label,width,*pts,side=1.55):
        self.way(label,'lane',width,side,pts)
    def square(self,label,shape,key='rd_slab'):
        if isinstance(shape,tuple) and isinstance(shape[0],(int,float)):shape=box(*shape)
        if isinstance(shape,(list,tuple)):shape=Polygon(shape)
        self.zones.append((label,shape,key))
    def clear(self,*shapes):
        for shape in shapes:
            if isinstance(shape,tuple):shape=box(*shape)
            if isinstance(shape,list):shape=Polygon(shape)
            self.exempt.append(shape)
    def trace(self):
        for code,row in ROWS.items():
            k=row['tags'].get('highway')
            if not k or code in OMIT:continue
            shape=RETRACE.get(code,row['poly'])
            name=NAMES.get(code,row['tags'].get('name',''))
            if code in (291298993,291298994):
                # At the east gate the two old service ways are now paved
                # pedestrian ribbons with recessed gardens between them.
                kind,width,walk='path',6.5,0
                name='题词石北步道' if code==291298993 else '题词石南步道'
            elif code in PRIMARY:
                kind,width,walk='avenue',8.2,2.55
                if code in (155287601,155287602,159457649):width=9.0
                if code==159349084:width,walk=7.25,3.15
            elif code in SECOND:
                kind,width,walk='road',6.6,2.1
            elif k in ('footway','steps'):
                kind,width,walk='path',2.65,0
            else:
                kind,width,walk='lane',4.75,1.65
            if code in (361243963,1434552859,1434552850):width,walk=3.65,1.08
            if code==158043079: width,walk=4.2,1.45
            if code in (291114310,477160922,477160923):width=8.75
            if code in (1434552856,1434552857):width,walk=5.75,2.25
            if code in (290834086,478038413,478038414,479192130,479192131):width,walk=4.75,1.35
            if code in (243103867,290863298,1018694735):width,walk=3.85,1.5
            self.way(name,kind,width,walk,shape,code)
        return self
    def index(self):
        self.by_id=defaultdict(list)
        for w in self.ways:self.by_id[w.code].append(w)
        self.center=join(w.path for w in self.ways)
        self.lanes=join(w.stroke() for w in self.ways if w.motor)
        self.pathbeds=join(w.stroke() for w in self.ways if not w.motor)
        self.paving=join(w.stroke(w.walk) for w in self.ways if w.motor)
        self.foot=join(shape for name,shape,key in self.zones)
        self.walkable=join([self.pathbeds,self.paving,self.foot])
        self.clearway=join([self.walkable,*self.exempt])
        return self

def extents(s,z=110):
    """Full footprints, including occupied wings and courtyards with roofs."""
    return join(box(*(c/SCALE for c in f.rect)) for f in s.footprints if f.z<z and f.h>0)

def groundshape(o):
    if hasattr(o,'quad'):return Polygon([uv(*p) for p in o.quad])
    l,b,z,r,t,h=o.b
    return box(l/SCALE,b/SCALE,r/SCALE,t/SCALE)

def obstacles(s,z=0,top=88):
    return [(groundshape(o),o) for o in s.boxes if o.tier!=-1 and collision_brush(o)
            and o.b[2]<z+top and o.b[5]>z+17 and not getattr(o,'pave',False)]

def conflicts(s,p,pad=.4,minspan=.12):
    shapes=obstacles(s)
    ix=geo.STRtree([g for g,o in shapes])
    errors=[]
    for w in p.ways:
        pairs=defaultdict(list)
        for i in ix.query(w.path,predicate='dwithin',distance=pad):
            g,o=shapes[i]
            pairs[o.group].append(g)
        for k,items in pairs.items():
            u=join(items).buffer(pad,quad_segs=2)
            g=w.path.intersection(u)
            if g.length<minspan:continue
            errors.append((w.code,w.name,w.kind,k,g.length,(g.centroid.x,g.centroid.y)))
    return sorted(errors,key=lambda e:-e[4])

