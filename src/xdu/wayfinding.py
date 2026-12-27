"""Human-scale shorthand on walls and paving. Don't draw a line through a
wall or lead people both ways on the same stretch of road.
"""
from math import dist,hypot,floor,ceil
from random import Random
import numpy as np
from scipy.spatial import cKDTree
from source import collision_brush,decoration,HIDE
from .campaign_art import WHISPERS

def norm(p,q):
    a=q[0]-p[0];b=q[1]-p[1]
    d=max(hypot(a,b),.1)
    return a/d,b/d

def between(p,q,f):
    return tuple(round(a+(b-a)*f,2) for a,b in zip(p,q))

def route(s):
    # Never smooth a stair across a slab. Cut elongated NAV rectangles into
    # short steps so the hint system can test visibility at the next turn.
    result=[]
    for start,end in zip(s.anchors,s.anchors[1:]):
        prev=s.course[start]
        leg=[prev]
        for i in range(start+1,end+1):
            pt=s.course[i]
            d=dist(prev,pt)
            if d<30 and abs(pt[2]-prev[2])<10 and i!=end:continue
            n=ceil(d/225)
            for j in range(1,n+1):leg.append(between(prev,pt,j/n))
            prev=pt
        result.append(leg)
    return result

def graffiti(s):
    rng=Random(s.chapter*3773)
    anchors=s.course[::2]
    area=np.asarray(anchors)
    tree=cKDTree(area)
    candidates=[]
    from .mural import walls,free_probe
    visible=free_probe(s)
    solids=[o.b for o in s.boxes if not getattr(o,'base',False) and collision_brush(o) and not hasattr(o,'quad')]
    for face,sign,a,lo,hi,z,h,m,group in walls(s):
        if hi-lo<146 or h-z<59 or m in ('wr_zinc','wr_pool','iron','shutters','tile'):continue
        cx,cy=(a,(lo+hi)*.5) if face<2 else ((lo+hi)*.5,a)
        for i in tree.query_ball_point((cx,cy,z+10),max(370,(hi-lo)*.6)):
            x,y,H=anchors[i]
            u,d=(y,x) if face<2 else (x,y)
            if H+28<z or H+91>h or d*sign<sign*a+64 or d*sign>sign*a+290:continue
            p=max(lo+72,min(hi-72,u))
            if abs(u-p)>100:continue
            X,Y=(a,p) if face<2 else (p,a)
            candidates.append((abs(abs(a-d)-142)+rng.uniform(0,125),face,sign,int(H),round(X),round(Y),x,y,m))
            break
    used=[]
    corners=np.asarray(solids)
    for _,f,sign,z,x,y,u,v,m in sorted(candidates):
        if getattr(s,'mural',None) and hypot(s.mural['wall'][0]-x,s.mural['wall'][1]-y)<1100:continue
        if any(hypot(x-X,y-Y)<4200 for X,Y in used):continue
        if any(hypot(x-r['at'][0],y-r['at'][1])<242 for r in s.trail):continue
        if any(hypot(x-a['pos'][0],y-a['pos'][1])<260 for a in s.tasks):continue
        W=rng.randrange(107,142)//2;H=rng.randint(18,25);a,b=(sign,0) if f<2 else (0,sign)
        if not visible(x,y,W,f,z+60,36,45):continue
        L,T=x+a*12,y+b*12
        X,Y=x+a*44,y+b*44
        R,S=(38,W) if a else (W,38)
        l,q,g,r,t,h=corners.T
        if np.any((l<X+R)&(r>X-R)&(q<Y+S)&(t>Y-S)&(g<z+94)&(h>z+26)):continue
        if any(np.any((l<px)&(r>px)&(q<py)&(t>py)&(g<z+63)&(h>z+52)) for px,py in
               (between((L,T),(u,v),d) for d in (.15,.3,.5,.7,.85))):continue
        word=s.chapter-1 if not used else 15+(s.chapter+len(used)*5)%(len(WHISPERS)-15)
        # Keep the note on bare masonry, a single face only.
        w,v=(0,W) if a else (W,0)
        c=z+rng.randint(52,69)
        s.skin(x-w+min(0,a),y-v+min(0,b),c-H,x+w+max(0,a),y+v+max(0,b),c+H,
               'scare_cp_whisper'+str(word),(f,),'fit')
        if len(used)==0 and visible(x,y,2*W-15,f,z+26,25,15):
            side=W-15
            s.skin(x-w+min(0,a)+b*side,y-v+min(0,b)-a*side,z+2,
                   x+w+max(0,a)+b*side,y+v+max(0,b)-a*side,max(z+25,c-H-1),
                   'scare_drip',(f,),'fit')
        used.append((x,y))
        if len(used)>=3:break
    return used

def lanes(s,g):
    # Sample valid NAV centres once. Script side uses only centres which
    # are occluded from every living player at spawn time.
    cells={}
    # Even when the walking grid permits catching a corner, leave room
    # for an idle common beyond the static body or moving alarm chassis.
    vehicles=[o.b for o in s.boxes if o.group=='traffic' and collision_brush(o)]
    vehicles.extend(getattr(s,'car_hulls',()))
    route=cKDTree(np.asarray(s.course))
    ds=route.query(g.center)[0]
    lengths=g.a[:,2:]-g.a[:,:2]
    eligible=np.flatnonzero((ds<1680)&(lengths.min(1)>=48)&(np.ptp(g.z,axis=1)<16))
    protected=[s.start,s.end,*[(r['entry'][0],r['entry'][1]) for r in getattr(s,'rescues',[])]]
    for i in eligible[np.argsort(-lengths[eligible].min(1),kind="stable")]:
        x,y,z=g.center[i]
        key=(floor(x/312),floor(y/312),round(z/140))
        if key in cells or any(hypot(x-u,y-v)<528 for u,v in protected):continue
        if any(l-36<x<r+36 and b-36<y<t+36 and base-72<z<top for l,b,base,r,t,top in vehicles):continue
        if s.chapter==14 and hasattr(s,'roo'):
            a,b,h=s.roo
            if abs(z-h)<100 and b-290<y<b+180 and a-783<x<a+110:continue
        cells[key]=tuple(round(float(n)) for n in (x,y,z+9))
    return list(cells.values())

def design(s,g):
    old=s.group,s.tier
    s.group='wayfinding';s.tier=0
    from . import mural
    s.mural=mural.story(s)
    from . import trail
    s.painted=trail.install(s,g)
    s.notes=graffiti(s)
    s.legs=route(s)
    s.lanes=lanes(s,g)
    # Even inactive common emitters live out in the sector. The runtime
    # moves each one onto a hidden lane before sending the SpawnZombie I/O.
    holding=[p for p in s.lanes if min(dist(p[:2],q) for q in (s.start,s.end))>1550 and -30<p[2]<80]
    if len(holding)<4:raise ValueError(('no parking for population',s.chapter))
    for j in range(4):
        s.ent('info_zombie_spawn',*holding[j*len(holding)//4],targetname='xd_spawn'+str(j),
              population='default',AttackOnSpawn=1,angles='0 0 0')
    s.group,s.tier=old

