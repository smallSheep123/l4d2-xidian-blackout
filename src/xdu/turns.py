"""Put turn marks at traversable corners.

The route finder works with a point moving along the centreline of free
space. A survivor following the elbow of an arrow turns *at the paint*.
Sweep that motion with the same 32 by 72 hull used by the BSP checks.
The return of a door, a fence or a second flight of stairs can invalidate
an otherwise plausible bearing even when the whole surface is visible.
"""
from math import atan2,cos,sin,dist,hypot,radians
import numpy as np
from . import transition_check as tc


def sweep(world,p,u,cap,step=7):
    """Clear length on continuous walkable support, without jumping."""
    x,y,z=p
    a,b=u
    prev=None
    for i in range(0,cap+step,step):
        walk=min(i,cap)
        prev,_,_=world.foot(x+walk*a,y+walk*b,z if prev is None else prev,prev)
        if prev is None:return max(0,walk-step)
    return cap


def distances(world,p,axis,sign,limit=420,step=7):
    a,b=axis
    out=-sign*b,sign*a
    x,y,z=p
    # Centre of the brush and bend at ~53% of the forward half-extent.
    return tuple(sweep(world,(x+q*a,y+q*b,z),out,limit,step) for q in (0,26,-16))


def traffic(s):
    # Keep the motor-vehicle direction paint away from the campaign
    # marks on foot. Otherwise even a spot-on course can read backwards.
    from .trail import path_samples
    arc,pt=path_samples(s.course)
    stations=np.arange(0,arc[-1],16.)
    path=pt(stations).T
    # A motor lane sometimes runs straight back through a checkpoint
    # approach (e.g. outside F). Omit that arrow only where the player
    # shares the lane. Keep parallel traffic, crossings and other levels.
    travel=_unit((pt(stations+110)-pt(stations-110))[:2].T)
    def keep(g,t,p,k):
        if g!='roadpaint' or k!='scare_rd_arrow':return True
        x,y,z=(sum(a)/len(p) for a in zip(*p))
        near=(abs(path[:,2]-z)<12)&(np.hypot(path[:,0]-x,path[:,1]-y)<128)
        if near.any():
            # The first edge is the positive U axis of the road stencil.
            arrow=_unit(np.subtract(p[1][:2],p[0][:2]))
            if np.any(travel[near]@arrow < -.75):return False
        return not any(abs(z-r['at'][2])<12 and
                       hypot(x-r['at'][0],y-r['at'][1])<252 for r in s.trail)
    s.surfaces[:]=[o for o in s.surfaces if keep(*o)]


def _unit(v):
    return v/np.maximum(.1,np.linalg.norm(v,axis=-1,keepdims=True))


def _options(pt,m,sign):
    d=m['distance']
    p0=pt(d)
    first=np.asarray(m['direction'])
    out=np.asarray(m['exit'])
    # Use both the close way out and the next strip of road. A nav route
    # can waver across a doorway, unlike a person aiming through its centre.
    delta=np.arange(-275,262,22.)
    mid=pt(d+delta).T
    aft=pt(d+delta-208).T[:,:2]
    target=pt(d+delta+274).T[:,:2]
    far=pt(d+delta+428).T[:,:2]
    ahead=pt(d+delta+146).T[:,:2]
    stem=_unit(mid[:,:2]-aft)
    side=np.column_stack((-stem[:,1],stem[:,0]))
    # Translate along the two normals, keeping much of the bend visible
    # along the incoming strip as well as from inside the turning pocket.
    offsets=np.array([0,-23,23,-46,46,-70,70,-94,94])
    xy=mid[:,None,:2]+side[:,None,:]*offsets[None,:,None]
    origin=xy.reshape(-1,2)
    src=np.arange(len(origin))//len(offsets)
    toward=_unit(target[src]-origin)
    entry=_unit(origin-aft[src])
    angles=np.arctan2(toward[:,1],toward[:,0])
    phis=angles[:,None]+np.radians(np.array([0,4,-4,9,-9,18,-18,28,-28]))
    # Retain the nominal tangent and axis-aligned alternatives as well.
    old=np.broadcast_to(atan2(out[1],out[0]),angles.shape)
    phis=np.column_stack((phis,old,np.rint(angles/(np.pi*.5))*(np.pi*.5)))
    u=np.stack((np.cos(phis),np.sin(phis)),axis=-1).reshape(-1,2)
    v=np.column_stack((sign*u[:,1],-sign*u[:,0]))
    jj=np.arange(len(v))//phis.shape[1]
    i=src[jj]
    pos=origin[jj]
    def dot(a,b):return np.sum(a*b,axis=1)
    def err(a,k):return np.linalg.norm(pos+u*k-a[i],axis=1)
    score=(.095*err(target,274)+.052*err(far,428)+.14*err(ahead,146)
          +32*(1-dot(entry[jj],v))+34*(1-dot(u,out))+.042*abs(delta[i])
          +.084*abs(offsets[jj%len(offsets)]))
    good=((dot(entry[jj],v)>.62)&(dot(v,first)>.49)&(dot(u,out)>.63)
          &(dot(u,toward[jj])>.78)&(abs(mid[i,2]-p0[2])<8))
    keep=np.flatnonzero(good)
    keep=keep[np.argsort(score[keep],kind='stable')]
    chosen=set()
    for k in keep:
        x,y=pos[k]
        a,b=v[k]
        key=round(x/12),round(y/12),round(atan2(b,a)*12)
        if key in chosen:continue
        chosen.add(key)
        yield float(score[k]),(float(x),float(y),float(mid[i[k],2])),(float(a),float(b)),float(d+delta[i[k]])


def _replace(s,world,pt,m,sign,fixed=None):
    from .sector import site
    from .trail import ground_projection,ray
    if not fixed:
        before=distances(world,m['at'],m['direction'],sign)
        if min(before)>=375:return
    tip='scare_trail_'+m['kind']
    idx=next(i for i,(_,_,p,k) in enumerate(s.surfaces) if k==tip and
             dist(tuple(sum(col)/len(p) for col in zip(*p)),m['at'])<1.)
    record=None
    key=m['kind']
    if fixed:
        x,y,z,angle,key=fixed
        d=m['distance']
        ticks=np.arange(max(0,d-480),d+480,2)
        k=np.argmin(np.linalg.norm(pt(ticks).T-(x,y,z),axis=1))
        opts=[(0.,(x,y,z),(cos(radians(angle)),sin(radians(angle))),float(ticks[k]))]
    else:
        opts=_options(pt,m,sign)
    best=-min(before[:2])*.195-min(before)*.09 if not fixed else 1e6
    for j,(err,(x,y,z),(a,b),t) in enumerate(opts):
        if j>=153 or err-119.7>=best:break
        if any(m is not r and dist((x,y,z),r['at'])<365 for r in s.trail):continue
        if abs(pt(t-76)[2]-z)>(16 if fixed else 11):continue
        if not fixed:
            legs=distances(world,(x,y,z),(a,b),sign)
            if min(legs[:2])<min(125,min(before[:2])+24) or min(legs)<91:continue
            val=err-.195*min(legs[:2])-.09*min(legs)
            if val>=best:continue
            if sweep(world,(x,y,z),(-a,-b),65)<62:continue
        else:val=-1000
        look=pt(t-196)
        if fixed and not ray(s,look,(x,y,z+2)):look=pt(t-150)
        dx,dy=x-look[0],y-look[1]
        if abs(z-look[2])>45 or hypot(dx,dy)<111 or dx*a+dy*b<92:continue
        if not ray(s,look,(x,y,z+2)):continue
        sizes=((55,22),(42,18)) if key=='road' else ((51,32),(42,25))
        if 6 in s.ch.sectors and m['site'][:2]==site(s,6,-2383,2006):
            # Narrow bridge paving ends before the low kerb.
            sizes=((37,22),(32,19))
        for w,h in sizes:
            pts=[(x+q*a-r*b,y+q*b+r*a,z) for q,r in ((-w,h),(w,h),(w,-h),(-w,-h))]
            top=ground_projection(s,[(x,y,z),*pts])
            if top is not None and abs(top-z)<=7:break
        else:continue
        best=val
        record=((x,y,top),tuple(map(float,look)),(a,b),round(t),tuple((u,v,top+.57) for u,v,_ in pts))
    if record is None:
        if fixed:raise ValueError(('mark no longer fits',s.chapter,fixed))
        return
    at,view,axis,t,poly=record
    group,tier,_,_=s.surfaces[idx]
    s.surfaces[idx]=group,tier,poly,'scare_trail_'+key
    m.update(at=at,view=view,direction=axis,placed=t,kind=key)


# A step marker must show where to start turning. A short approach to a
# landing can already see the stairs but still have a rail across its side.
# Address the decision (chapter, bend X, bend Y), not the fitted ink.
# Values give the safe printed centre, support height, stem yaw and glyph.
ADJUST={
    (4,-5199,3406):(-5123,3379,5,-70,'right'),
    (6,-2383,2006):(-2362,1988,5,0,'left'),
    (6,-2946,-787):(-2961,-665,10,55,'left'),
    (1,-792,-755):(-884,-754,310,180,'right'),
    # Turn into the middle of the east stadium entrance. Leave room for
    # players who follow the back or the tip of the chalk rather than its centre.
    (2,3964,2466):(4055,2460,2.18,-90,'right'),
    (2,3442,-2557):(3424,-2487,5,90,'left'),
    (2,2986,-4721):(3115,-4682,-175,-165.5,'road'),
    (2,2114,-4059):(2061,-4136,17,-90,'right'),
    (3,-2442,6112):(-2448,6315,0,90,'left'),
    (3,-6105,6882):(-6105,6893,18,90,'right'),
    # Turn along the shopfront at the crossing, not on the carriageway
    # before it. The perpendicular run there ends at a residential wing.
    (4,11609,-8525):(11598,-8557,5,-73,'right'),
    (4,-9650,3364):(-9664,3468,6,107,'right'),
    # The west stair rises due east from the landing. A diagonal U-turn
    # off the approach lane sends the player back into the side rail.
    (5,3859,840):(3850,887,1.68,90,'right'),
    (5,4919,764):(4919,708,466,-90,'left'),
    # Clear the door return before turning west in the Dingxiang arcade.
    (5,5050,3158):(5126,3229,6,102,'left'),
    (7,-1376,-1119):(-1530,-1067,0,-28.8,'road'),
    # The lane north of the library stairs also passes the flat sweep.
    # Turn onto the flight itself, between the rails at Y=2432 and 2596.
    # Wait until clear of the granitoid pier at the library colonnade.
    # At the previous chalk centre a right turn ran into the pier.
    (8,1044,2574):(1044,2540,5,87,'right'),
    (8,-1837,1633):(-1970,1667,310,-12.1,'road'),
    # Finish the paper hand-off before heading through the trees. An
    # earlier left points at the outside wall of the rescue room.
    (9,-925,-5102):(-967,-5105,0,0,'left'),
    (10,-657,-2597):(-650,-2703,1.24,-90,'left'),
    (11,1065,5469):(988,5471,6,180,'right'),
    # Outpatient hall. At Y=5496 the 76 HU opening leaves only 44 HU
    # for a standing hull's centre. Centre the three turn lines as a set.
    (11,-482,5383):(-474,5385,6,0,'left'),
    (12,3022,4169):(3023,4106,1.68,-90,'right'),
    (12,2083,4650):(2032,4727,622,87,'left'),
    (12,-2367,-23):(-2247,43,6,-159.5,'road'),
    (12,-4764,129):(-4662,56,6,-3,'left'),
    # Carry the painted turn past the end of the covered market street.
    (13,-2304,-292):(-2362,-261,1.68,167,'left'),
    (14,-6783,-250):(-6810,-227,1.24,165,'left'),
    (15,-595,-512):(-740,-547,2,180,'right'),
}


def fit(s,pt):
    from .sector import site
    world=tc._Walking(s,None,[])
    positions={site(s,k,x,y):site(s,k,*value) for (k,x,y),value in ADJUST.items()
               if k in s.ch.sectors}
    for m in s.trail:
        x,y,_,_=m['site']
        fixed=positions.get((x,y))
        if not fixed and (m['decision']!='turn' or m['kind'] not in ('left','right')):continue
        _replace(s,world,pt,m,1 if m['kind']=='left' else -1,fixed)
        if (s.chapter,x,y)==(4,-9650,3364):
            # Two consecutive right turns at the community entrance, 144 HU
            # apart. The chalk is on the inner landing. Measure the corridor
            # AFTER that turn, not the short northbound approach outside.
            t=m['placed']
            run=pt(t+185)[:2]-pt(t+34)[:2]
            if run[0]<98 or abs(run[1])>74:
                raise ValueError(('Community east aisle moved',run))
            m.update(distance=t,exit=tuple(run/np.linalg.norm(run)))
    traffic(s)
