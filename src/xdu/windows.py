"""Mount instanced glazing *on* fitted walls after chapter clipping.

Masonry still supplies collision and the weathered backing of the lights.
Use the surviving face, never the bounds of the uncut building alone.
"""
import math
from collections import Counter
import numpy as np
import shapely as geo
from source import HIDE,SKY,prop_stream
from . import window_bays as lights,window_frames as frames
from .living import Front

ANGLE=(-90,90,0,180)
SKIP={'scenario','resupply','field_rooms','detour','closures','fence_line','indoor','road','water','streets'}


def _blockers(s,free):
    obs=[]
    outlines={}
    for o in s.boxes:
        if o.b[5]<12 or (o.tier==-1 and free) or SKY in o.mats:continue
        if o.owner and o.owner.get('classname','').startswith('trigger'):continue
        if all(m.startswith('tools/') for m in o.mats):continue
        if hasattr(o,'quad'):outlines[len(obs)]=geo.Polygon(o.quad)
        obs.append(o.b)
    for g,t,q,m in s.surfaces:
        if g in ('streets','berm','roadpaint','trail') or (t==-1 and free):continue
        x,y,z=zip(*q)
        if max(z)<=12:continue
        if (max(x)-min(x)>70 and max(y)-min(y)>70):
            outlines[len(obs)]=geo.LineString([p[:2] for p in q]).convex_hull
        obs.append((min(x),min(y),min(z),max(x),max(y),max(z)))
    for r in getattr(s,'rooms',{}).values():
        l,b,h,t=r['bounds']
        obs.append((l-16,b-16,-64,h+16,t+16,260))
    for p in s.props:
        if p.get('kind') in ('tree','bush','pine','cherry','litter','grass'):continue
        x,y,z=p['origin']
        d=35 if p.get('kind') in ('lamp','box','flood','screen256') else 18
        obs.append((x-d,y-d,z-4,x+d,y+d,z+94))
    for e in getattr(s,'tasks',()):
        for pos in (e['pos'],e.get('panel')):
            if pos:
                x,y,z=pos
                obs.append((x-42,y-42,z-36,x+42,y+42,z+104))
    a=np.asarray(obs,dtype=float)
    plan=geo.box(*a[:,[0,1,3,4]].T)
    for i,q in outlines.items():plan[i]=q
    return geo.STRtree(plan),a


def _reject(guards,B):
    # Vectorised 3-D overlap of every proposed frame with the wall details,
    # or with another frame. No new z fighting on jambs / suspended sills.
    tree,a=guards
    i,j=tree.query(geo.box(*B[:,[0,1,3,4]].T),predicate='intersects')
    hit=(a[j,2]<B[i,5])&(B[i,2]<a[j,5])
    return i[hit]


def _track(s):
    q=np.asarray(s.course)
    a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    u=np.linspace(0,a[-1],max(3,round(a[-1]/148)))
    return np.asarray([np.interp(u,a,v) for v in q.T])


def _tiles(m,start,W,z,h):
    # Tiled wings are registered to world coordinates at 256 HU, even
    # when two adjacent blocks have different lengths or elevations.
    if m in ('so_foyer','so_blueglass'):
        for u in range(math.ceil(start/32)*32-start,W-93,128):
            w=128 if W-u>=128 else 96
            for q in range(math.ceil(z/32)*32,h-93,128):
                high=q+(128 if h-q>=128 else 96)
                yield u+2,u+w-2,q+2,high-2,'lobby'
        return
    if not m.startswith(('ea_','ed_cold')):return
    for x in range(start//256*256,start+W,256):
        for base in range(z//256*256,h,256):
            for l,r,a,b,k in lights.spans(m,256,base,base+256):
                yield l+x-start,r+x-start,a,b,k


def _candidates(s,free):
    if not free:X,Y,Z=_track(s)
    ox,oy=getattr(s,'campus_origin',(0,0))
    returns=set(getattr(s,'returns',()))
    for oi,o in enumerate(s.boxes):
        if (o.mode not in ('fit','tile') or o.owner or o.group in SKIP or hasattr(o,'quad')
                or (free and o.tier==-1) or SKY in o.mats):continue
        l,b,z,r,t,h=o.b
        if h-z<36 or max(r-l,t-b)<28:continue
        L,B,D,R,T,H=getattr(o,'fitted_bounds',o.b)
        for i,raw in enumerate(o.mats[:4]):
            if not raw.startswith(('xdu/er_','xdu/ea_','xdu/ed_','xdu/lv_','xdu/so_',
                                    'xdu/es_','xdu/nic_','xdu/refectory_strip','xdu/ws_actrow','xdu/ws_eastglass')):continue
            m=raw[4:]
            width=(T-B) if i<2 else (R-L)
            if o.mode=='tile':
                cuts=_tiles(m,(-T,B,L,-R)[i],width,D,H)
            else:cuts=lights.spans(m,width,D,H)
            first=next(cuts,None)
            if first is None:continue
            plane=(l,r,b,t)[i]
            if plane!=(L,R,B,T)[i]:continue
            span=(b if i<2 else l)
            anchor=(i,plane+(ox if i<2 else oy),span+(oy if i<2 else ox),z)
            if (o.group,anchor) in returns:continue
            a,d=((l,T),(r,B),(L,b),(R,t))[i]
            f=Front(s,a,d,i)
            off=(T-t,b-B,l-L,R-r)[i]
            end=off+(t-b if i<2 else r-l)
            if not free:
                u=(X-a)*f.ux+(Y-d)*f.uy
                v=(X-a)*f.uy-(Y-d)*f.ux
                take=(v>5)&(v<5000)&(u>off-4800)&(u<end+4800)
                if not take.any():continue
                us,vs,ls=u[take],v[take],Z[take]+62
            for lo,hi,low,high,kind in (first,*cuts):
                if lo<off-.01 or hi>end+.01 or low<z-.01 or high>h+.01 or low<1:continue
                centre=(lo+hi)/2
                # Ground-storey plinths and the projecting slab at 143 HU
                # are solids on the dorm blocks. Set the rebate just inside.
                if kind in ('dorm','highrise'):
                    if low<150:low=max(low,28.2)
                    # Slab soffits continue at the same pitch up the block.
                    # Do not throw away the whole upper balcony on contact.
                    if abs(high%156-144)<1.8:
                        high=math.floor(high/156)*156+141.7
                if kind=='curtain' and low<6:low=6.3
                mid=(low+high)/2
                if high-low<36:continue
                x,y=f.pt(centre,0)
                cost=0
                if not free:
                    du=us-centre
                    dz=ls-mid
                    cost=float(np.min(np.sqrt(du*du+vs*vs+dz*dz*.53)+np.abs(du)*.12))
                    if cost>4780:continue
                salt=(round(x+ox)*113+round(y+oy)*79+round(mid)*37)%101
                spec=frames.spec(kind,hi-lo,high-low,low,salt)
                if spec is None:continue
                x0,y0,z0,x1,y1,z1=frames.bounds(spec)
                if (centre+x0<off or centre+x1>end or mid+z0<z or mid+z1>h):continue
                limit=f.bounds(centre+x0-.16,y0-.18,mid+z0-.16,
                               centre+x1+.16,-.09,mid+z1+.16)
                # Keep complete floors together when the chapter is close
                # to the Source static-prop limit. Target side elevations too.
                yield cost+.11*mid,oi,i,spec,(x,y,mid),limit


def install(s,free=False):
    if hasattr(s,'bay_props'):return
    props=s.bay_props=[]
    rows=list(_candidates(s,free))
    if not rows:return
    rows.sort(key=lambda a:a[0])
    B=np.array([r[-1] for r in rows])
    mask=np.ones(len(rows),dtype=bool)
    mask[_reject(_blockers(s,free),B)]=False
    ids=np.flatnonzero(mask)
    boxes=B[ids]
    plan=geo.box(*boxes[:,[0,1,3,4]].T)
    p,q=geo.STRtree(plan).query(plan)
    conflict=(p<q)&(boxes[p,2]<boxes[q,5])&(boxes[q,2]<boxes[p,5])
    taken=set()
    for j,k in sorted(zip(p[conflict],q[conflict])):
        if j not in taken:taken.add(k)
    cap=len(rows) if free else 4072-sum(prop_stream(p)=='prop_static' for p in s.props)
    for j,rid in enumerate(ids):
        if j in taken:continue
        if len(props)>=cap:break
        _,oi,i,spec,origin,limit=rows[rid]
        # In the joined sectors keep the facade texture where the original
        # model kit has no matching reveal. Do not stretch a different mesh.
        if not free and frames.key(spec) not in frames.available():continue
        props.append(dict(kind='fascia',frame=spec,model=frames.DIR+frames.key(spec)+'.mdl',
                          origin=origin,yaw=ANGLE[i],wall=oi,side=i))
    s.bay_report=dict(considered=len(rows),clear=len(ids)-len(taken),built=len(props),
                      types=dict(Counter(p['frame'][0] for p in props)))


def trim_to_rendered(s,panels,cuts):
    """Respect the final face left behind a flush pilaster or window reveal.

    A sign or corner strip can win a few units of a fitted elevation during
    the opaque-face partition. Keep the new opening inside the original box
    and a single surviving rectangle. Reject slivers and unsupported panes.
    """
    from collections import defaultdict
    keys={(p['side'],s.boxes[p['wall']].mats[p['side']]) for p in s.bay_props}
    faces=defaultdict(list)
    for j,(quad,i,m,*_) in enumerate(panels):
        if (i,m) not in keys:continue
        d=i//2
        for q in cuts.get(j,(quad,)):
            u=[v[1-d] for v in q]
            z=[v[2] for v in q]
            faces[i,q[0][d],m].append((min(u),min(z),max(u),max(z)))
    fixed=lost=0
    result=[]
    for p in s.bay_props:
        i=p['side']
        d=i//2
        pos=list(p['origin'])
        u,v=pos[1-d],pos[2]
        shape=p['frame']
        a,_,b,A,_,B=frames.bounds(shape)
        x,z,X,Z=u+a,v+b,u+A,v+B
        material=s.boxes[p['wall']].mats[i]
        strips=faces[i,pos[d],material]
        if not any(l<=x and low<=z and X<=r and Z<=top for l,low,r,top in strips):
            candidates=[]
            k,w,h,deep,open_,dress=shape
            apron=-b-h/2
            for l,low,r,top in strips:
                L=max(l,x);R=min(r,X)
                lo=max(z,low)+apron;hi=min(top,Z)
                W=min(w,math.floor((R-L)/4)*4)
                H=min(h,math.floor((hi-lo)/4)*4)
                if W<max(.78*w,16) or H<max(.79*h,36):continue
                candidates.append((W*H,W,H,(L+R)/2,(lo+hi)/2))
            if not candidates:
                lost+=1
                continue
            _,w,h,pos[1-d],pos[2]=max(candidates)
            shape=(k,w,h,deep,int(open_ and w>=64 and h>=68),dress if w>=68 and h>=72 else 0)
            # A pilaster can trim the last panel to a size not included
            # in the model kit. Leave the original glazed pane visible
            # instead of adding a missing-model reference to the BSP.
            if frames.key(shape) not in frames.available():
                lost+=1
                continue
            p=dict(p,origin=tuple(pos),frame=shape,model=frames.DIR+frames.key(shape)+'.mdl')
            fixed+=1
        result.append(p)
    s.bay_props=result
    s.bay_report.update(built=len(result),edge_adjustments=fixed+lost,omitted=lost,
                        types=dict(Counter(p['frame'][0] for p in result)))
