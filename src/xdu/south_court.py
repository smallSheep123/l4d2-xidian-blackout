"""The two parking aisles in the resident's south balcony reference.

Work in an orthonormal frame parallel to the existing campus lane.  The
hardstand is on its far verge.  The edge path still crosses the planting
through a gap in the head stops. No part of the mission goes through a car.
"""
from math import radians,cos,sin
from random import Random
from source import HIDE
from .traffic import CARS,frame,PAINTS,VEHICLE
from .planar import shaped
from .streets import patch

TURN=21
C,S=cos(radians(TURN)),sin(radians(TURN))

def install(s,survey=False):
    if hasattr(s,'south_court') or (not survey and s.chapter!=14):return
    last=s.group,s.tier
    try:
        _grade(s,survey)
    finally:
        s.group,s.tier=last

def _grade(s,survey):
    rng=Random(180707)
    s.group,s.tier='haitang_court',1
    ox,oy=s.cores['ht'][:2]
    X,Y=ox+984,oy-2880
    def at(u,v):
        return round(X+C*u-S*v,3),round(Y+S*u+C*v,3)
    def project(p):
        a,b=p[:2]
        a-=X;b-=Y
        return C*a+S*b,C*b-S*a
    def clear(p,margin=0):
        u,v=project(p)
        if -1380-margin<u<-980+margin and -820-margin<v<-297+margin:return True
        return -1072-margin<u<1180+margin and -749-margin<v<min(683,829+u*.43)+margin

    # Fold the small planted berm down at its actual nodes. The crossing
    # path is 2.2 above grade, never level with the new parking surface.
    def taper(p):
        u,v=project(p)
        d=max(-1072-u,u-1180,-749-v,v-min(683,829+u*.43))
        return max(0,min(1,(d-180)/690))
    rows=[]
    for g,t,q,m in s.surfaces:
        if g=='berm' and any(taper(p)<1 for p in q):
            q=tuple((a,b,round((z-(.08 if m=='rd_shadow' else 0))*taper((a,b)),4)+(.08 if m=='rd_shadow' else 0)) for a,b,z in q)
            if max(p[2] for p in q)<.1:continue
        rows.append((g,t,q,m))
    s.surfaces[:]=rows
    keep=[]
    for p in s.props:
        if p['_group']=='grove':
            if clear(p['origin'],17):continue
            if taper(p['origin'])<1 and p['origin'][2]>0:
                p['origin'][2]=round(taper(p['origin'])*p['origin'][2],2)
        keep.append(p)
    s.props[:]=keep
    # Matching tree blockers are retired with their trunks. Preserve
    # facade mounting references when re-indexing the world brushes.
    from bisect import bisect_left
    cuts=[i for i,o in enumerate(s.boxes) if o.group=='park_tree' and
          clear(((o.b[0]+o.b[3])/2,(o.b[1]+o.b[4])/2),17)]
    if cuts:
        dead=set(cuts)
        for name in ('bay_props','fitting_props'):
            for panel in getattr(s,name,()):
                assert panel['wall'] not in dead
                panel['wall']-=bisect_left(cuts,panel['wall'])
        s.boxes[:]=[o for i,o in enumerate(s.boxes) if i not in dead]

    def floor(uv,z,k):
        s.facet([(*at(a,b),z) for a,b in uv],k)
    # Cut the corners back from the stone-lined park path; leave both
    # drive aisles and a pavement access opposite the delivery entrance.
    corners=[(-1044,-646),(-1044,308),(-955,380),(-324,629),
             (987,629),(1136,504),(1136,-643),(1055,-717),(-971,-717)]
    floor(corners,5,'rd_slab')
    for p,q in zip(corners,corners[1:]+corners[:1]):
        a,b=at(*p);k,l=at(*q)
        s.facet(((a,b,0),(k,l,0),(k,l,5),(a,b,5)),'rd_cast')
    floor([(754,616),(754,1004),(1005,1004),(1005,616)],4.75,'rd_court')
    # Keep the walk legible at the south end, including the existing path
    # continuing into the trees. No car or concrete stop blocks that gap.
    floor([(-62,-719),(-62,-538),(64,-538),(64,-719)],5.55,'rd_walk')
    # Small maintenance booth in the right rear of the photograph. Model
    # the shutter slightly behind the returns, including its separate lip.
    def shed(l,b,r,t,z,h,key,roof=None,solid=False):
        q=[at(l,b),at(r,b),at(r,t),at(l,t)]
        for (a,y),(x,d) in zip(q,q[1:]+q[:1]):
            s.facet(((a,y,h),(x,d,h),(x,d,z),(a,y,z)),key)
        floor([(l,b),(l,t),(r,t),(r,b)],h,roof or key)
        if solid:shaped(s,q,z,h)
    floor([(-1298,-685),(-1298,-442),(-1044,-419),(-1044,-643)],5,'rd_court')
    shed(-1261,-670,-1081,-508,5,132,'wc_sill',solid=True)
    shed(-1274,-680,-1068,-494,132,146,'wr_zinc','wc_metal')
    shed(-1236,-508,-1106,-505,5,111,'shutters')
    for u in (-1245,-1106):shed(u,-508,u+9,-499,5,119,'wc_flat')
    shed(-1245,-508,-1097,-496,111,119,'wc_metal')
    def island(left,right,b,t):
        contour=[(left+18,b),(left,b+18),(left,t-18),(left+18,t),
                 (right-18,t),(right,t-18),(right,b+18),(right-18,b)]
        floor(contour,16,'rd_moss')
        for p,q in zip(contour,contour[1:]+contour[:1]):
            a,y=at(*p);x,d=at(*q)
            s.facet(((a,y,5),(x,d,5),(x,d,16),(a,y,16)),'rd_nose')
        for n in range(left+68,right-40,125):
            x,y=at(n,(b+t)*.5)
            s.prop('hedge128','models/props_foliage/hedge_128.mdl',x,y,14,TURN)
    island(-648,666,45,127)
    island(-577,705,489,565)
    # Retain the original vehicle models and their own matching glass,
    # colliding with each hood, body and boot, without a simple billboard.
    actual=[]
    def bay(u,v,heading,key):
        patch(s,at(u,v),250,131,heading+TURN,5.75,'scare_rd_parking')
        if not key:return
        model=CARS[key]
        l,r,b,t,h=model.extent
        a=heading+TURN+rng.uniform(-1.6,1.6)
        co,si=cos(radians(a)),sin(radians(a))
        cx,cy=at(u+rng.randint(-3,3),v+rng.randint(-5,5))
        x,y=round(cx-(l+r)*.5*co+(b+t)*.5*si),round(cy-(l+r)*.5*si-(b+t)*.5*co)
        for kind,ext in (('car',''),('glass','_glass')):
            s.prop(kind,VEHICLE+model.name+ext+'.mdl',x,y,5,(a-model.axis)%360)
            if not ext:s.props[-1]['tint']=rng.choice(PAINTS+((227,226,212),(211,223,224)))
        for a0,a1,w,H in model.pieces:
            shaped(s,frame(x,y,a,a0,a1,-w,w),5,5+H)
        actual.append((x,y,key,a))
    for i,key in enumerate(('saloon','small',None,'van','eighty','suv',None,'small','saloon','suv')):
        bay(-594+i*132,301,90 if i in (0,2,5,8) else 270,key)
    for i,key in enumerate(('suv',None,'saloon','eighty',None,'small','saloon','van','small','eighty')):
        bay(-594+i*132,-100,270 if i in (0,2,3,6,8) else 90,key)
    for i in range(-6,7):
        if not i:continue
        bay(132*i,-572,90,{-5:'small',-1:'saloon',5:'suv'}.get(i))
    for i,key in enumerate(('saloon','small',None)):
        bay(-893,-222+i*132,0,key)
    # A broken line of leafless trees on the near side of the court lets
    # the viewer see the parked cars. Pines and mature broadleaf groups
    # behind them mask the ground below the distant teaching buildings.
    def tree(u,v,name):
        x,y=at(u,v)
        s.prop('tree','models/props_foliage/tree_'+name+'.mdl',x,y,0,rng.randrange(360))
        s.box(x-9,y-9,0,x+9,y+9,156,HIDE,structural=True)
    for u,v in ((-338,749),(107,777),(496,809),(-1282,278)):
        tree(u,v,'dry02')
    for i in range(23):
        u=-3140+i*280+rng.randint(-63,61)
        v=rng.randint(-1540,-917)
        if abs(u)<180:continue
        tree(u,v,rng.choice(('pine04_tall','deciduous_01a','pine04_efficient','city01')))
    # Two off-centre pools across the lot, plus the existing campus lights.
    # Use the lamp origin and its rotated arm, avoiding an unparented flare.
    s.street_emitters=[]
    for u,v,angle,tint in [(-773,-698,0,(191,202,197)),(736,-704,0,(185,190,162)),
                           (1096,165,90,(155,174,175)),(-1036,280,270,(97,131,138))]:
        x,y=at(u,v);a=angle+TURN
        s.prop('lamp','models/props_c17/lamppost03a_on.mdl',x,y,5,a)
        s.box(x-8,y-8,5,x+8,y+8,397,HIDE,structural=True)
        # The underside of the curved lamppost sits at local +Y 91 / Z 441.
        # World-scale sprites are additive with a small white core and an
        # occluded, dimmer skirt. No screen-size or through-wall marker.
        px,py=round(x-91*sin(radians(a))),round(y+91*cos(radians(a)))
        s.pools.append((px,py,114,tuple(int(1.85*k) for k in tint),845))
        if not survey:
            s.street_emitters.append((px,py,444,tint))
            for span,amt in ((.60,240),(3.0,112)):
                s.ent('env_sprite',px,py,444,model='sprites/glow01.vmt',rendermode=5,
                      scale=span,renderamt=amt,rendercolor='230 241 237',spawnflags=1)
    for u,v,col in ((-280,292,(98,111,115)),(490,328,(154,151,121)),(0,-403,(107,112,119))):
        x,y=at(u,v)
        s.pools.append((round(x),round(y),113,col,692))
    for u,v in ((-686,-309),(-222,-314),(197,-331),(540,-346),(863,-319),(-840,142),(900,340)):
        x,y=at(u,v)
        s.pools.append((round(x),round(y),117,(187,192,186),530))
    # A second and third row behind the first trees in the park. Leave
    # the narrow strip of footpath in the middle unplanted. The wide
    # clusters extend a little above eye level from the lower floors.
    if not survey:
        for row in range(3):
            for i in range(27):
                u=-5330+i*397+rng.randrange(-124,124)
                v=-2020-row*921+rng.randrange(-280,260)
                if abs(u)<430:continue
                x,y=at(u,v)
                name=rng.choice(('trees_cluster01','trees_cluster01','tree_pine04_tall',
                                 'tree_deciduous_01a','tree_pine04_efficient'))
                s.prop('tree','models/props_foliage/'+name+'.mdl',x,y,0,rng.randrange(360))
                s.props[-1]['_group']='ht_trees_far'
    s.south_court=dict(cars=actual,centroid=(X,Y),edge=[at(*p) for p in corners])
