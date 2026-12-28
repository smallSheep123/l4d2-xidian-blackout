"""Restrained, world-space marks at decisions.

Select from actual bends on the stitched, walkable path. Every ground mark
faces along a short run of clear NAV polygons, wall marks can only point
along that wall. Never paint two ways on a shared stair or a return leg.
"""
import numpy as np
from functools import lru_cache
from math import sin,cos,pi,hypot,dist
from scipy.spatial import cKDTree
from shapely import Polygon,box,STRtree,union_all
from PIL import Image,ImageOps
from .mural import walls,free_probe,attach,Pen
from source import collision_brush,normal,decoration,HIDE,sheet_axis,shade_lip

def stroke(kind):
    w,h=416,218
    # Faded plaster residue around iron red on pale surfaces. A dull
    # grey-beige survives the dark asphalt elsewhere. No emissive overlay.
    p=Pen(6251+kind,w,h)
    rng=p.r
    bend=kind==2
    colors=('#682c23','#823e30','#763528') if kind==0 else ('#c5b49a','#bbae97','#cdc0a8')
    for i in range(14):
        c=rng.choice(colors)
        t=rng.uniform(-10,9)
        p.move(rng.uniform(-4,4),t*(1.23 if kind==2 else 1.11),1,c)
        if kind==3:
            p.pen(rng.randint(40,100),165,277,168,326,155,355,125,354,87,324,58,273,47,111,49,width=5)
            p.pen(187,16,104,44,109,53,184,94,width=5)
        elif bend:
            p.pen(rng.randint(36,95),162,147,157,260,154,316,149,318,98,314,52,width=5)
            p.pen(246,97,311,39,324,43,368,101,width=5)
        else:
            p.pen(rng.randint(19,111),124,181,114,279,112,369,100,width=5)
            p.pen(269+rng.randrange(-16,24),38,367,96,367,106,277+rng.randrange(-16,23),173,width=5)
    p.move(0,0,1,colors[0])
    for i in range(28):
        x,y=rng.randrange(53,307),rng.randrange(141,180) if bend else rng.randrange(90,134)
        if rng.random()<.34:p.oval(x,y,1,1,width=1)
        else:p.pen(x,y,x+rng.randint(4,39),y+rng.randint(-3,3),width=1)
    paint=p.age(256,128,128 if kind==0 else 0)
    if kind==0:return paint
    return primer(paint,kind)


def primer(paint,kind):
    """Leave a broken charcoal stroke under the chalk on pale flags and zebra stripes.

    Do not change the chalk colour or make it glow. Only a few pixels of
    old dark paint show at the sides. Keep chips through both layers.
    """
    from scipy.ndimage import gaussian_filter,distance_transform_edt
    a=np.array(paint)
    rim=a[:,:,3].astype('f')/255
    dense=gaussian_filter(rim,1.6)>.38
    gap=distance_transform_edt(~dense)
    rng=np.random.default_rng(431+kind)
    speck=rng.normal(size=gap.shape)
    flow=gaussian_filter(speck,(1.6,4.0))*7
    margin=4.2+.78*flow+.5*speck
    show=(rim<.25)&(gap>1.0)&(gap<margin)&(speck>-.95)
    base=46+flow*6+speck*9
    a[show,:3]=np.clip(base[show,None]+[5,2,0],18,88)
    a[show,3]=np.clip(188+(margin[show]-gap[show])*13,145,235)
    return Image.fromarray(a)

def pavement(paint):
    # Tone down chalk on paving only. Leave the chips, alpha-tested edges
    # and charcoal rim intact; pale masonry still needs stronger contrast.
    a=np.array(paint)
    rgb=a[:,:,:3].astype(float)
    grey=rgb@np.array([.213,.715,.072])
    tone=.58*rgb+.42*grey[:,:,None]
    strength=np.clip((grey-60)/96,0,1)
    a[:,:,:3]=np.rint(tone*(1-.195*strength[:,:,None])).astype(np.uint8)
    return Image.fromarray(a)


@lru_cache(None)
def paint_all():
    brick,pale,bend,hook=map(stroke,range(4))
    road,bend,hook=map(pavement,(pale,bend,hook))
    return [('scare_trail_'+tag,im) for tag,im in (
        ('stone_r',brick),('stone_l',ImageOps.mirror(brick)),
        ('road',road),('pale_l',ImageOps.mirror(pale)),('pale_r',pale),
        ('left',bend),('right',ImageOps.flip(bend)),
        ('hook',hook),('hook_r',ImageOps.flip(hook)))]

def paints():yield from paint_all()


def path_samples(path):
    path=np.asarray(path,dtype=float)
    lengths=np.linalg.norm(np.diff(path,axis=0),axis=1)
    arc=np.r_[0.,lengths.cumsum()]
    def one(d):
        return np.array([np.interp(d,arc,column) for column in path.T])
    return arc,one

def direction(p,q):
    delta=q[:2]-p[:2]
    return delta/max(1.,hypot(*delta))

# Only named junctions can receive paint. These are points on the route in
# local HU, BEFORE moving the ink to solid paving or the face of a wall.
# They are deliberately independent of chapter length and task numbering.
# No arrow in the shared inbound/outbound lanes at the clock or room 707.
JUNCTIONS={
    1: (
        (-650, 3502, 6, 'turn'),  # 校史馆内转往南口
        (-540, -1496, 6, 'turn'),  # 行政楼南厅出门向东
        (2901, -1946, 5, 'turn'),  # 路栅前转向出口
    ),
    2: (
        (3442, -2557, 5, 'step'),  # 副馆外折入北检修梯
        (2986, -4721, -175, 'step'),  # 排水后从设备层南口上楼
        (1979, 2456, 8, 'turn'),  # 主馆转向副馆
    ),
    3: (
        (-309, -3017, 5, 'turn'),  # 泳馆外北折往会议中心
        (-2528, 6349, 5, 'turn'),  # 东侧入网安大楼
        (-5354, 6571, 6, 'turn'),  # 从东侧后门进103报告厅
        (-8277, 2196, 5, 'turn'),  # 从报告厅后侧转向南廊
    ),
    4: (
        (3247, 5192, 4, 'turn'),  # C 区西端出门沿弯路往西
        # The open line along the school frontage no longer needs a turn.
        (-8777, 5158, 0, 'turn'),  # 北巷拐向宿舍
    ),
    5: (
        (5023, -1053, 5, 'turn'),  # 向北进丁香
        (5050, 3158, 6, 'turn'),  # 出北门往餐厅
        (2206, 5298, 6, 'turn'),  # 打饭厅一层
    ),
    6: (
        (-3600, -6906, 5, 'turn'),  # 南操场东侧直道
        (-2946, -787, 0, 'turn'),  # 过南桥进大活
        (-2383, 2006, 5, 'turn'),  # 东桥向北
    ),
    7: (
        (-5055, -64, 6, 'turn'),  # A 楼门厅转东廊
        (1530, -1546, 0, 'turn'),  # B楼出门转南
    ),
    8: (
        (-11004, 6942, 6, 'turn'),  # A 楼折向东廊
        (-5833, 5504, 6, 'turn'),  # B 楼南下去图书馆
        (-3746, 2631, 0, 'turn'),  # 图书馆西侧进一层
    ),
    9: (
        (-5733, 5929, 0, 'turn'),  # 礼仪广场西侧进展台
        (-925, -5102, 0, 'turn'),  # 交稿后转北
        (4051, 1391, 4, 'turn'),  # F 楼出来转向出口
    ),
    10: (
        (-1541, 1792, 3, 'turn'),  # 信远一区穿堂
    ),
    11: (
        (-7083, -4490, 6, 'turn'),  # 信远南厅转向内院
        (-4754, -2258, 6, 'turn'),  # 二区东侧转向竹园
        (-2162, 830, 1, 'turn'),  # 从信远东侧往北，在竹园西南口右转
        (462, 7500, 0, 'turn'),  # 出医院后往西
        # The exit is already in view. Turning at the verge instead of
        # following the red door would put a street cabinet in the way.
    ),
    12: (
        (2718, 4457, 0, 'turn'),  # 从东门进竹园首层
        (628, 4298, 0, 'turn'),  # 出楼向南
        (-3715, 107, 6, 'turn'),  # 竹园餐厅一楼转南门
    ),
    13: (
        (2279, 1797, 6, 'turn'),  # 老综穿街轴线分流
        # Leave the stair landing and return leg clear of a shared turn mark.
    ),
    14: (
        # The visible call panel sits just inside the south wing doors.
        (-6783, -250, 0, 'turn'),  # 居住区末段转向出口
    ),
    15: (
        (-595, -512, 0, 'turn'),  # 球场边转向西看台电台
    ),
}


def junctions(s):
    from .sector import delta
    # Move the original street decisions into the set piece's frame.
    # Bypass the library's old west approach and the Zhuyuan entry that
    # faced the removed checkpoint. Neither turn lies on the new walk.
    for k in s.ch.sectors:
        if k in (7,10):continue
        dx,dy=delta(s,k)
        for i,(x,y,z,kind) in enumerate(JUNCTIONS[k]):
            if (k,i) not in ((8,2),(12,0)):
                yield x+dx,y+dy,z,kind

def choices(s,pt,stop):
    # Smooth only for measuring curvature. Nothing here changes the
    # stitched route or the direction of travel at a physical threshold.
    ticks=np.arange(0,stop+1,59.)
    xyz=pt(ticks).T
    tree=cKDTree(xyz)
    skip=[t['pos'] for t in s.tasks if t.get('panel')]
    def near_return(idx):
        return any(abs(ticks[a]-ticks[idx])>575 and abs(xyz[a,2]-xyz[idx,2])<65
                   for a in tree.query_ball_point(xyz[idx],206))
    out=[]
    sites=list(junctions(s))
    allowed=set()
    for x,y,z,_ in sites:
        allowed.update(tree.query_ball_point((x,y,z),155))
    for idx in sorted(allowed):
        if not 5<=idx<len(xyz)-5:continue
        d=ticks[idx];p=xyz[idx];a=xyz[idx-3];b=xyz[idx+3]
        if any(dist(p,q)<153 for q in skip):continue
        if near_return(idx):continue
        first=direction(a,p);last=direction(p,b)
        dp=first@last
        if dp<-.76:continue
        dz=xyz[idx+4,2]-a[2]
        dz0=xyz[idx-1,2]-a[2]
        vis=hypot(*(p-a)[:2])
        if vis<113:continue
        if abs(dz)>37 and abs(dz0)<4:
            out.append((d,3.8,'step',p,first,last))
            continue
        if abs(b[2]-a[2])>15 or dp>.76:continue
        if dp<.49:
            out.append((d,1.-dp,'turn',p,first,last))
    # Crossings with rounded corners often consist of three small changes
    # in angle. Read the whole crossing before choosing a direction. Never
    # infer a bend across a landing or a substantial change of height.
    for idx in sorted(allowed):
        if not 8<=idx<len(xyz)-8:continue
        d=ticks[idx];p=xyz[idx]
        if near_return(idx) or np.ptp(xyz[idx-7:idx+8,2])>20:continue
        if any(dist(p,q)<170 for q in skip):continue
        a=xyz[idx-7];b=xyz[idx+7]
        if min(hypot(*(p-a)[:2]),hypot(*(b-p)[:2]))<314:continue
        first=direction(a,p);last=direction(p,b)
        dp=first@last
        if not -.71<dp<.70:continue
        # Compare with the entry and exit headings. A short excursion to
        # a vending machine, followed by continuing straight, is not a fork.
        outer=direction(a,xyz[idx-4])@direction(xyz[idx+4],b)
        if outer>.62 or outer<-.94 or (dp>.53 and outer>.37):continue
        if dp>.41:
            first=direction(a,xyz[idx-4]);last=direction(xyz[idx+4],b)
        out.append((d,2.6-1.45*dp-.22*outer,'turn',p,first,last))
    return out,tree,ticks

def onwall(s,wallset,clear,d,p,first,last,pt):
    test=pt(d-180)
    options=[]
    for f,a,k,low,high,paint in wallset:
        n=np.array(normal(f)[:2])
        z=round(max(low+24,min(high-24,p[2]+66)))
        angle=first@n
        if angle>.18:continue
        # On an axial wall, u=(-ny,nx) is increasing texture X.
        right=np.array((-n[1],n[0]))
        if abs(last@right)<.82:continue
        front=(p[:2]-a)@n
        if front<48 or front>308:continue
        along=(p[:2]-a)@right
        if abs(along)>k+152 or abs(z-(p[2]+66))>22:continue
        tgt=a+np.clip(along,-k,k)*right
        e=tgt-test[:2];length=np.linalg.norm(e)
        if length>500 or e@first<length*.36 or -e@n<length*.32:continue
        x,y=map(round,tgt)
        score=abs(front-132)+.6*abs(abs(along)-min(k,abs(along)))+100*angle
        options.append((score,x,y,z,f,paint))
    for _,x,y,z,f,paint in sorted(options):
        n=np.array(normal(f)[:2]);right=np.array((-n[1],n[0]))
        if not clear(x,y,42,f,z,23,30):continue
        if not clear(x,y,21,f,z,20,65):continue
        if any(hypot(x-r['at'][0],y-r['at'][1])<550 for r in s.trail):continue
        if not ray(s,test,[x+n[0]*4,y+n[1]*4,z]):continue
        side='r' if last@right>0 else 'l'
        attach(s,x,y,z,f,42,21,'scare_trail_'+paint+'_'+side)
        return dict(at=(x,y,z),face=f,kind='wall_'+side,view=tuple(map(float,test)),direction=tuple(map(float,right*(1 if side=='r' else -1))))
    return None


def ray(s,test,q):
    A,B,C,D,E,F,Q=s._guide_surfaces
    x,y,z=test
    z+=61
    for t in (.18,.35,.52,.69,.87,.98):
        u=x+t*(q[0]-x);v=y+t*(q[1]-y);h=z+t*(q[2]-z)
        for i in np.flatnonzero((A<u)&(B<v)&(C<h)&(D>u)&(E>v)&(F>h)):
            quad=Q.get(i)
            if quad and any((u-a)*(k-b)-(v-b)*(j-a)>.01 for (a,b),(j,k) in zip(quad,quad[1:]+quad[:1])):continue
            return False
    return True

def flight_glyph(pt,d,stem,point):
    # Follow the first run, not the last leg of the floor above. The
    # surface under an approach can point the opposite way to its flight.
    across=np.asarray([-stem[1],stem[0]])
    a,b=pt(d+74),pt(d+286)
    v=direction(a,b)
    if abs(b[2]-a[2])<27:return 'road'
    ahead,side=float(stem@v),float(across@v)
    hand=float(across@(pt(d+210)[:2]-point))
    # A straight approach to a flight behind a wall is a hook on the
    # side of the actual opening, even when both runs are near parallel.
    if ahead<-.66 and abs(hand)>46:
        return 'hook' if hand>0 else 'hook_r'
    if ahead<.56 and abs(hand)>44 and hand*side>0:
        return 'left' if side>0 else 'right'
    return 'road'


def horizontal(s,g,pt,tree,ticks,d,target,kind,approach=None):
    # Orient the glyph in the actual walking frame. The head stays inside
    # the lane. No carpet of arrows, no floating sign above a rolling grade.
    curve=kind=='turn'
    for amount in ((148,203,95,262,314,378,74) if curve else (137,91,194,234,42,286,331)):
        t=d-amount
        p=pt(t);x,y,z=p;lo=pt(t-66);hi=pt(t+66)
        if abs(lo[2]-hi[2])>4.5:continue
        if np.linalg.norm((hi-lo)[:2])<126:continue
        if any(abs(ticks[i]-t)>505 and abs(z-pt(ticks[i])[2])<109 for i in tree.query_ball_point(p,202)):continue
        a,b=direction(lo,hi)
        if curve:
            if approach is not None and approach@(a,b)<.74:continue
            det=a*target[1]-b*target[0]
            if abs(det)<.72:continue
            key='left' if det>0 else 'right'
        else:
            key='road'
        for side in (0,25,-25,49,-49,73,-73):
            w,h=((53,32) if abs(side)<=25 else (46,26)) if curve else (58,23)
            X,Y=x-side*b,y+side*a
            du,dv=a,b
            pts=[(X+u*du-v*dv,Y+u*dv+v*du,float(z)+.3) for u,v in [(-w,h),(w,h),(w,-h),(-w,-h)]]
            # An approach along a narrow pavement can run very close to
            # the kerb. Slide the chalk onto a single piece of paving.
            if any(g.snap(q)[1]>6.4 for q in pts):continue
            Z=ground_projection(s,[(X,Y,z),*pts])
            if Z is None or abs(Z-z)>8:continue
            if Z<-12 and 2 in s.ch.sectors and Z>-95:continue
            if not ray(s,pt(t-185),(X,Y,Z+2)):continue
            if kind=='step':key=flight_glyph(pt,d,np.array([a,b]),np.array([X,Y]))
            poly=[(float(U),float(V),Z+.56) for U,V,H in pts]
            s.facet(poly,'scare_trail_'+key)
            return dict(at=(float(X),float(Y),float(Z)),face=5,kind=key,
                  view=tuple(map(float,pt(t-185))),direction=tuple(map(float,(du,dv))),placed=round(t))
    return None

def ground_projection(s,poly):
    P=np.asarray(poly)
    # NAV heights are for walking. A 5 HU NAV lane can have asphalt at
    # 0.76 and a patched surface at 1.54. Use the *drawn* layers, including
    # those entirely inside the mark (missed by centre/corner probes).
    A,B,C,D,E,F,Q=s._guide_surfaces
    low=P[:,:2].min(0);high=P[:,:2].max(0)
    z=P[0,2]
    patch=Polygon(P[1:,:2])
    ground=-1<=z<=7
    low_z=-1 if ground else z-4
    layers=[(0.,patch)] if ground else []
    pick=np.flatnonzero((A<high[0])&(B<high[1])&(D>low[0])&(E>low[1])&(F>=low_z)&(C<z+79))
    for i in pick:
        floor=Polygon(Q[i]) if i in Q else box(A[i],B[i],D[i],E[i])
        if not patch.intersects(floor):continue
        if F[i]>z+7:return None
        layers.append((F[i],floor))
    roads,levels,base=s._guide_roads
    for i in roads.query(patch,predicate='intersects'):
        if levels[i]<low_z or base[i]>z+65:continue
        if levels[i]>z+7:return None
        layers.append((levels[i],roads.geometries[i]))
    if not layers:return None
    top=max(h for h,_ in layers)
    # Reject a mark straddling a kerb, stair edge or doorway. The caller
    # tries the next position instead of lifting it into thin air.
    support=[q for h,q in layers if top-h<1.03]
    if not any(q.covers(patch) for q in support):
        if patch.difference(union_all(support)).area>.01:return None
    return float(top)

def install(s,g):
    s.trail=[]
    arc,pt=path_samples(s.course)
    last=arc[s.anchors[-2] if s.chapter==15 else -1]
    # The final wave after the cans are poured is signed by the headlights
    # at rescue. Never lead players round a preset circuit collecting cans.
    stop=last-282
    cw,tree,ticks=choices(s,pt,stop)
    blocks=[o for o in s.boxes if collision_brush(o) and not getattr(o,'base',False)
            and not getattr(o,'nav_skip',False)]
    s._guide_surfaces=(*np.asarray([o.b for o in blocks],float).T,
                      {i:o.quad for i,o in enumerate(blocks) if hasattr(o,'quad')})
    roads=[];levels=[];base=[]
    for group,tier,ps,m in s.surfaces:
        # Local aprons and crossing stripes can belong to their building
        # or gate, not the street group. Include any flat ground finish.
        if len(ps)<3:continue
        z=ps[0][2]
        if abs(z)>10 or any(abs(v[2]-z)>.3 for v in ps):continue
        road=Polygon([q[:2] for q in ps])
        if road.area<8:continue
        roads.append(road);levels.append(z);base.append(z)
    for obj in s.boxes:
        if obj.mats[5]==HIDE or obj.owner or not decoration(obj):continue
        x,y,z,X,Y,Z=obj.b
        if (X-x)*(Y-y)<100:continue
        # quickbsp collapses certain decorative floor strips to their
        # mid-plane, e.g. the approach along the second-floor stands.
        if sheet_axis(obj)==2 or shade_lip(obj):Z=(Z+z)*.5
        roads.append(Polygon(obj.quad) if hasattr(obj,'quad') else box(x,y,X,Y))
        levels.append(Z);base.append(z)
    s._guide_roads=STRtree(roads),levels,base
    clear=free_probe(s)
    wset=[]
    for f,sign,a,l,r,z,h,m,group in walls(s):
        if h-z<51 or r-l<96:continue
        if m in ('wr_zinc','wr_pool','iron','shutters'):continue
        x,y=(a,(l+r)*.5) if f<2 else ((l+r)*.5,a)
        # Use the lighter residue on a dark red/brown or weathered brick.
        paint='pale' if m in ('brick','ws_brick','lv_clay','stone','so_foyer','lv_stair','ws_riser') else 'stone'
        wset.append((f,np.array([x,y]),(r-l)*.5-46,z,h,paint))
    # 01 has two oblique decisions separated from the road. A bend
    # painted on the column side of the first portal points straight into
    # the window. Mark the turn on the floor INSIDE the building instead.
    if s.chapter==1:
        # Project onto the outgoing segment. An absolute distance would
        # put this junction in the middle of the newly opened gallery.
        steps=np.arange(arc[s.anchors[2]],arc[s.anchors[3]],2)
        station_end=steps[np.argmin(np.linalg.norm(pt(steps).T-(2900,-1989,5),axis=1))]
        for station,dx,dy,angle,key in ((arc[s.anchors[1]],-645,3510,180,'left'),
                                      (station_end,2900,-1989,0,'right')):
            u=angle*pi/180;ca,sa=cos(u),sin(u)
            z=6. if angle else 5.
            poly=[(dx+q*ca-w*sa,dy+q*sa+w*ca,z) for q,w in ((-50,30),(50,30),(50,-30),(-50,-30))]
            top=ground_projection(s,[(dx,dy,z),*poly])
            if top is None or abs(top-z)>2:raise ValueError(('Threshold moved',dx,dy,z,top))
            poly=[(X,Y,top+.61) for X,Y,_ in poly]
            s.facet(poly,'scare_trail_'+key)
            look=(dx-190*ca,dy-190*sa,z)
            s.trail.append(dict(at=(dx,dy,top),face=5,kind=key,view=look,direction=(ca,sa),
                placed=round(station),distance=round(station),decision='turn',exit=(0,-1)))
    # Authored turns for landings where the tangent enters a pillar before
    # the next leg. Recompute station after a street or NAV rebuild.
    special={
        # Past F's gate the walk bears northeast, then east. A right-angle
        # left here follows the hydrant row into the garden fence instead.
        9:(4050,1360,5,36,'road',(cos(pi/5),sin(pi/5))),
        # Inside Xinyuan II only 54 HU remain between the jambs. The
        # back and tip of an elbow cannot both lead a 32 HU hull through.
        # Aim a straight stroke at the middle of this northbound opening.
        11:(-4729,-2256,6,88.3,'road',(0,1)),
    }
    authored=[special[s.chapter]] if s.chapter in special else []
    for dx,dy,z,angle,key,exit_direction in authored:
        near=int(np.argmin(np.linalg.norm(np.asarray(s.course)-(dx,dy,z),axis=1)))
        if dist(s.course[near],(dx,dy,z))>155:
            raise ValueError(('Landing revised',s.chapter,s.course[near]))
        ca,sa=cos(angle*pi/180),sin(angle*pi/180)
        w,h=(55,22) if key=='road' else (50,32)
        if s.chapter==11:
            # The opposing 48 HU leaves swing into this 206 HU corridor.
            # Center the chalk between them with a clear margin at both ends.
            w,h=45,18
        poly=[(dx+u*ca-v*sa,dy+u*sa+v*ca,z) for u,v in ((-w,h),(w,h),(w,-h),(-w,-h))]
        top=ground_projection(s,[(dx,dy,z),*poly])
        if top is None or abs(top-z)>3:raise ValueError(('Landing moved',s.chapter,dx,dy,z,top))
        poly=[(X,Y,top+.6) for X,Y,_ in poly]
        s.facet(poly,'scare_trail_'+key)
        # Long straight sections can have sparse route vertices. Retain
        # the station of the mark itself for the approach camera.
        near_d=np.arange(arc[near]-160,arc[near]+161,2)
        at=round(near_d[np.argmin(np.linalg.norm(pt(near_d).T-(dx,dy,z),axis=1))])
        s.trail.append(dict(at=(dx,dy,top),face=5,kind=key,view=tuple(map(float,pt(at-200))),
            direction=(ca,sa),placed=at,distance=at,decision='turn',exit=exit_direction))
    # One decision per site. Never backfill a missing bend with an arrival,
    # a reassuring straight or the opposite leg of a stair. A changed route
    # needs a human review of that junction. No light is emitted by chalk.
    for site in junctions(s):
        x,y,z,use=site
        def gap(p):return hypot(p[0]-x,p[1]-y)
        existing=[v for v in s.trail if dist(pt(v['distance']),site[:3])<155]
        if existing:
            if len(existing)!=1 or 'site' in existing[0]:raise ValueError(('Ambiguous route mark',s.chapter,site))
            existing[0]['site']=site
            continue
        candidates=[v for v in cw if v[2]==('turn' if use=='wall' else use)
                    and abs(v[3][2]-z)<25 and gap(v[3])<155]
        for d,score,kind,p,first,last in sorted(candidates,key=lambda v:(gap(v[3]),-v[1])):
            if d<487 or stop-d<92:continue
            if any(abs(v['distance']-d)<1240 or dist(p,v['at'])<530 for v in s.trail):continue
            if min(hypot(p[0]-u,p[1]-v) for u,v in (s.start,s.end))<380:continue
            if any(abs(ticks[i]-d)>510 and abs(p[2]-pt(ticks[i])[2])<89 for i in tree.query_ball_point(p,192)):continue
            cue=(onwall(s,wset,clear,d,p,first,last,pt) if use=='wall' else
                 horizontal(s,g,pt,tree,ticks,d,last,kind,first))
            if cue is None:continue
            cue.update(distance=round(float(d)),decision=kind,exit=tuple(map(float,last)),site=site)
            s.trail.append(cue)
            break
        else:
            raise ValueError(('Route no longer matches the signed junction',s.chapter,site))
    if len(s.trail)!=len(list(junctions(s))):
        raise ValueError(('Unassigned route mark',s.chapter,s.trail))
    s.trail.sort(key=lambda v:v['distance'])
    from . import turns
    turns.fit(s,pt)
    del s._guide_surfaces,s._guide_roads
    return [v['at'] for v in s.trail]
