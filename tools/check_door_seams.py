"""Read local campaign scenes only. Optional in-memory door seam and NAV checks.

Uses measured local-space support envelopes, not asset data. No writes to any
scene, VPK or game directory. Only pass pickles from the trusted local compiler.
"""
import argparse
from collections import Counter
from functools import lru_cache
from math import cos, dist, hypot, pi, sin
from pathlib import Path
import json
import pickle
import struct
import sys

from shapely import LineString, MultiPoint, Point, Polygon, box, union_all

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from xdu import chapters
from source import HIDE, collision_brush
from xdu import door_seams, scenario, stair_gates


class Models:
    def __init__(self,folder,path):
        self.models=json.loads(path.read_text('utf8')) if path and path.is_file() else {}
        self.mounts=[]
        if folder:
            from srctools.vpk import VPK
            for name in ('update','left4dead2_dlc3','left4dead2_dlc2','left4dead2_dlc1','left4dead2'):
                table=folder/name/'pak01_dir.vpk'
                if table.exists():self.mounts.append(VPK(str(table)))
            if not self.mounts:raise FileNotFoundError(folder)
        if not self.models and not self.mounts:
            raise SystemExit('Use --game-root or --models for surrounding model bounds.')
        self.unknown=set()

    @lru_cache(None)
    def bounds(self,name):
        # This branch returns only the six studio hull dimensions.
        for pak in self.mounts:
            if name in pak:
                return struct.unpack_from('<6f',pak[name].read(),104)
        k=name.removeprefix('models/props_').removeprefix('models/props/').removesuffix('.mdl')
        if k=='cs_office/coffee_mug':return (-3,-3.47,-1,3,4.91,6.18)
        if k=='de_train/lockerbench':return (-7.22,-61.57,-1.29,7.22,60.81,25.02)
        if k in self.models:return self.models[k][1:]
        return None


def origin(e):
    return tuple(map(float,e['origin'].split()))


def quarter(e):
    yaw=float(e['angles'].split()[1])
    assert yaw%90==0
    return ((1,0),(0,1),(-1,0),(0,-1))[round(yaw/90)%4]


def frame(e):
    x,y,z=origin(e)
    a,b=quarter(e)
    def local(X,Y,Z=0):
        return (round(a*(X-x)+b*(Y-y),5),round(a*(Y-y)-b*(X-x),5),round(Z-z,5))
    return local


def rotate(q,t):
    a,b=cos(t),sin(t)
    return [(a*x-b*y,a*y+b*x) for x,y in q]


@lru_cache(None)
def sweep(l,r,b,t):
    q=((l,b),(l,t),(r,t),(r,b))
    poses=[rotate(q,k*pi/180) for k in range(-90,91)]
    # Within a 1 degree interval a point at radius 62 deviates from its
    # chord by less than .00237 HU. Enclose the entire interval.
    swept=union_all([MultiPoint(a+c).convex_hull for a,c in zip(poses,poses[1:])]).buffer(.0025)
    return swept,Polygon(poses[0]),Polygon(poses[90]),Polygon(poses[-1])


def wash_door(e):
    return e.get('targetname') in ('xd_wc_left','xd_wc_right')


def zones(e):
    # Independent extents above/below the MDL pivot. The handle is much
    # narrower than the complete leaf and does not run into the hinge.
    if 'checkpoint' in e['classname']:
        yield 'panel',-51.867,51.634,sweep(-1.5,1.501,-1.44,54.561)
        yield 'skin',-52.367,52.634,sweep(-1.88,1.88,-1.44,54.75)
        yield 'handle',-25,27,sweep(-4.3,4.3,45,54.75)
        if e['targetname']=='checkpoint_exit':
            yield 'hardware',-28,34,sweep(-6.714,3.064,4.7,48)
            # The crossbar is a second body group, not in the moving
            # physics slabs. Only its closed position is unconditional.
            yield 'lock',-21.98,-3.48,sweep(-5.64,-2.728,-7.826,60.548)
    elif wash_door(e):
        # Take the interior model's full vertical extents. Test both swing
        # envelopes even though only the inward motion is enabled in game.
        yield 'panel',-.01,111.622,sweep(-1.08,1.08,.52,55.52)
        yield 'handle',39,53,sweep(-4.30,4.30,44,51)
    else:
        yield 'panel',.24,111.371,sweep(-1.0032,1.0032,.7714,55.2651)
        yield 'handle',41.93,49,sweep(-4.164,4.164,45.11,50.37)


def localbounds(f,q):
    x,y,z=f(*q[:3]);u,v,h=f(*q[3:])
    return min(x,u),min(y,v),z,max(x,u),max(y,v),h


def near(s,e,models,d=134):
    f=frame(e)
    x,y,z=origin(e)
    for i,o in enumerate(s.boxes):
        l,b,a,r,t,h=o.b
        if l>x+d or b>y+d or r<x-d or t<y-d or a>=z+144 or h<=z-80:continue
        if 'tools/toolstrigger' in o.mats:continue
        solid=collision_brush(o)
        if not solid and all(m==HIDE for m in o.mats):continue
        l,b,a,r,t,h=localbounds(f,o.b)
        v=Polygon([f(*pt)[:2] for pt in o.quad]) if hasattr(o,'quad') else box(l,b,r,t)
        if o.mats[5]=='xdu/scare_so_radial':
            # Only the central disc has non-transparent artwork. The
            # outermost spoke reaches 498 px on a 1024 px square.
            v=Point((l+r)/2,(b+t)/2).buffer((r-l)*501/1024,quad_segs=64)
            a=h
        yield ('wall' if solid else 'trim',o.group,i),a,h,v
    for i,q in enumerate(s.car_hulls):
        l,b,a,r,t,h=localbounds(f,q)
        if l>d or b>d or r<-d or t<-d or a>144 or h<-80:continue
        yield ('wall','car_hulls',i),a,h,box(l,b,r,t)
    for i,p in enumerate(s.props):
        if p['kind'] in ('checkpoint','service_frame'):continue
        model=p['model']
        a,b0,c=f(*p['origin'])
        dims=models.bounds(model)
        if dims is None:
            if hypot(a,b0)<400:models.unknown.add(model)
            continue
        l,b,z0,r,t,h=dims
        if abs(a)>d+max(abs(l),abs(r))+max(abs(b),abs(t)):continue
        if abs(b0)>d+max(abs(l),abs(r))+max(abs(b),abs(t)):continue
        if c+z0>144 or c+h<-80:continue
        if model.endswith('/lamppost03a_on.mdl') and c+380>144:
            # The light projects 106 units over the road at z=390+. The
            # lower shaft and mounting foot fit within +/-10 at door height.
            l,b,r,t=-10,-10,10,10
        turn=(p['yaw']-float(e['angles'].split()[1]))*pi/180
        poly=Polygon([(a+u,b0+v) for u,v in rotate(((l,b),(l,t),(r,t),(r,b)),turn)])
        yield ('model',model,i),z0+c,h+c,poly
    for i,(tag,t,q,m) in enumerate(s.surfaces):
        if all(pt[0]>x+d for pt in q) or all(pt[0]<x-d for pt in q):continue
        if all(pt[1]>y+d for pt in q) or all(pt[1]<y-d for pt in q):continue
        vv=[f(*v) for v in q]
        poly=MultiPoint([(u,v) for u,v,_ in vv]).convex_hull
        yield ('facet',m,i),min(v[2] for v in vv),max(v[2] for v in vv),poly


def check_frame(e,scene,objects,errors):
    model=e['model'].replace('door_0','doorframe_0') if 'checkpoint' in e['classname'] else e['model'].replace('.mdl','_frame.mdl')
    if wash_door(e):
        model='models/props_downtown/metal_door_112_frame.mdl'
        if not (e['model'].endswith('door_interior_112_01.mdl') and int(e['opendir']) in (1,2)
                and e['spawnpos']==0 and e['forceclosed']==0 and not e['dmg']):
            errors.append('invalid-cubicle-door')
    frames=[p for p in scene.props if p['model']==model and dist(p['origin'],origin(e))<.01]
    if len(frames)!=1 or frames[0]['yaw']!=float(e['angles'].split()[1]):
        errors.append('frame-pivot')
    if not ((int(e['opendir'])==0 or wash_door(e)) and int(e['distance'])==90):
        errors.append('unexpected-sweep')
    # One horizontal and one vertical section through the frame exterior.
    # Intersect with the opaque bearing and trim, not the empty door centre.
    red='checkpoint' in e['classname']
    posts=(-6.16,60.29) if red else (-4.85,60.8)
    mid=26.56 if red else 28
    a,b=(-8.44,61.56) if red else (-5.09,61.09)
    bottom,top=(-53.37,58.63) if red else (-.25,117.14)
    lower,upper=(-52.366,57.38) if red else (0,116.96)
    for name,u,v,z in (('hinge',a,posts[0],10),('latch',posts[1],b,10)):
        span=LineString([(0,u),(0,v)])
        cover=union_all([p for k,l,h,p in objects if k[0] in ('wall','trim') and l<z<h])
        if span.difference(cover).length>.04:errors.append('frame-'+name)
    # An intentional quarter-unit floor clearance under the metal rescue
    # frame is not an exposed wall joint.
    for name,lo,hi in (('head',upper,top),('foot',bottom,lower)):
        if not red:continue
        gaps=LineString([(0,lo),(0,hi)])
        probe=mid if name=='head' else -4.5
        for k,l,h,p in objects:
            if k[0] in ('wall','trim') and p.covers(Point(0,probe)):
                gaps=gaps.difference(LineString([(0,l),(0,h)]))
        if gaps.length>.04:errors.append('frame-'+name)

def on_nav(q,x,y,z):
    return any(l<=x<=r and b<=y<=t and abs(z-h[0])<=18 for (l,b,r,t),h in q)


def sample(e,nearby,regions,nav,errors):
    red='checkpoint' in e['classname']
    x,y,z=origin(e)
    a,b=quarter(e)
    c=26.56 if red else 28
    floor=-53.37 if red else -.25
    doors=[(kind,p) for kind,_,_,p in regions if kind!='lock']
    for offset in (-3,0,3):
        previous=None
        v=c+offset
        # 88 HU past this residential leaf would be inside the toilet or
        # through the opposite leaf. Test an actual 32 HU player crossing.
        run=38 if wash_door(e) else 88
        for u in range(-run,run+1,2):
            body=box(u-15.99,v-15.99,u+15.99,v+15.99)
            overlaps=[(k,l,h) for k,l,h,p in nearby if k[0]=='wall' and p.intersects(body)]
            footing=max((h for _,l,h in overlaps if h<=floor+18),default=None)
            if footing is None or abs(footing-floor)>18:
                errors.append('unsupported:'+str(u))
                break
            if previous is not None and abs(previous-footing)>18:
                errors.append('rise:'+str(u))
                break
            previous=footing
            if any(h>footing+.01 and l<footing+72 for k,l,h in overlaps):
                errors.append('blocked:'+str(u))
                break
            if any(p[1].intersects(body) or p[3].intersects(body) for _,p in doors):
                errors.append('open:'+str(u))
                break
            if offset==0 and nav is not None and not on_nav(nav,x+a*u-b*v,y+b*u+a*v,z+footing):
                errors.append('nav:'+str(u))
                break


@lru_cache(None)
def arc(near,far,span,sign):
    # The hinge axis is at the origin. The Source forward swing is clockwise.
    rect=[(-span,near),(-span,far),(span,far),(span,near)]
    frames=[rotate(rect,(-1 if sign==1 else 1)*k*pi/180) for k in range(91)]
    return union_all([MultiPoint(a+b).convex_hull for a,b in zip(frames,frames[1:])]).buffer(.0025),Polygon(frames[-1])


def campus_leaf(s,e,models,rows):
    from xdu.door_joinery import TYPES
    issues=[]
    x,y,z=origin(e)
    name=e['targetname']
    leaf=TYPES.get(e['model'])
    q=rows.get(name)
    if not leaf or not q:return ['unknown-building-leaf']
    _,X,Y,Z,yaw,sign,width,height,style,opened=q
    if (dist((x,y,z),(X,Y,Z+leaf.pivot))>.01 or width!=leaf.width or height!=leaf.height
        or style!=leaf.style or int(e['angles'].split()[1])!=yaw or e['opendir']!=sign or
        e['spawnpos']!=(sign if opened else 0) or e['dmg'] or e['forceclosed'] or
        e['distance']!=90 or e['returndelay']!=-1 or e['spawnflags']!=8192):
        issues.append('hinge-control')
    bounds=models.bounds(e['model'])
    if not bounds:return ['missing-building-door']
    u,v,l,U,V,h=bounds
    if abs(V-width)>2.2 or abs(v)>2.2 or l+leaf.pivot<-.05 or h+leaf.pivot>height+.05:
        issues.append('model-origin')
    objects=list(near(s,e,models,d=76))
    for kind,lo,hi,limits in [('slab',l,h,(.1,width-.1,1.45)),
                               ('latch',Z-z+32,Z-z+66,(width-14,width-3,max(-u,U)))]:
        sweep,park=arc(*limits,sign)
        for k,a,b,geom in objects:
            if a>=hi-.006 or b<=lo+.006:continue
            if sweep.intersects(geom) and (geom.geom_type!='Polygon' or geom.intersection(sweep).area>.005):
                issues.append(f'{kind}:{k[0]}/{k[1]}#{k[2]}')
    return issues


def compiled_hinges(s,path,models):
    from xdu import transition_check as tc
    import source
    data=tc.BSP(path)
    target=lambda e:e.get('targetname','').startswith('xd_hinge_')
    real=[q for q in data.entities['prop_door_rotating'] if target(q)]
    by_name={e['targetname']:e for e in real}
    if len(by_name)!=len(s.campus_doors) or len(real)!=len(by_name):
        yield 'building','compiled-count'
    for e in s.entities:
        if not target(e):continue
        row=by_name.get(e['targetname'],{})
        for k,v in e.items():
            if not k.startswith('_') and row.get(k)!=source.fmt(v):
                yield e['targetname'],'compiled-'+k
    for k in set(e['model'] for e in real):
        if not models.mounts:continue
        for suf in ('mdl','phy','vvd','dx90.vtx'):
            if not any(k[:-3]+suf in pack for pack in models.mounts):
                yield k,'missing-model-'+suf
        if any(k in pack for pack in models.mounts):
            raw=next(pack[k].read() for pack in models.mounts if k in pack)
            skins=struct.unpack_from('<i',raw,224)[0]
            if any(int(e['skin'])>=skins for e in real if e['model']==k):
                yield k,'skin-overflow'
    # Repeat at the compiled collision lump. The sweep check above includes
    # visual returns and furniture as well as physical walls.
    for name,(_,x,y,_),role,kind,walk,vertical,cut in s.portal_results:
        if kind=='shutter':continue
        a,b,m,z,h,l,r,H=cut
        nearby=[(q,slants) for q,slants in data.hulls[0] if q[0]<x+180 and q[1]<y+180 and q[3]>x-180 and q[4]>y-180]
        def clear(u):
            for v in range(-22,23):
                X,Y=(x+m+v,y+u) if vertical else (x+u,y+m+v)
                if data.hits(X,Y,z,nearby):return False
            return True
        margin=23 if kind=='swing' else 17
        if not clear((l+r)/2) and not any(clear(l+margin+i) for i in range(int(r-l)-2*margin+1)):
            yield name,'compiled-blocked'


def gated_upper(s,group,x,y,base):
    # Public doors may be on the outside face of the 8 HU landing lip.
    # Follow this exact wing down to the screened flight. Never infer a
    # closure from the height alone (notably the 707 rooms and approaches).
    floors=[f for f in s.upper if f['_group']==group and f['z']==base and
            f['bounds'][0]-8<=x<=f['bounds'][2]+8 and f['bounds'][1]-8<=y<=f['bounds'][3]+8]
    while len(floors)==1:
        floor=floors[0]
        if stair_gates.accessible(floor):return False
        below=floor.get('from_z',0)
        if not below:
            return bool(floor['stairs']) and all(k in s.stair_gates for k in floor['stairs'])
        floors=[f for f in s.upper if f['_group']==group and f['bounds']==floor['bounds']
                and f['z']==below<floor['z']]
    return False


def campus_openings(s,nav):
    # Use true 32x72 player hulls and exported doorway positions. A clear
    # sweep alone doesn't tell us whether a wall at the far end blocks entry.
    import numpy as np
    from source import collisions
    rows=getattr(s,'portal_results',())
    if not rows:return [('campus','missing-joinery')]
    leaves={v[0]:v for v in s.campus_doors}
    ents={e['targetname']:e for e in s.entities if e.get('targetname','').startswith('xd_hinge_')}
    issues=[]
    if leaves.keys()!=ents.keys():issues.append(('campus','missing-leaf'))
    edges=np.array(list(collisions(s)),dtype=float)
    if nav is not None:
        cells=np.asarray([(*r,h[0]) for r,h in nav])
    path=np.asarray(s.course)
    ticks=np.r_[0,np.cumsum(np.maximum(1,np.ceil(abs(np.diff(path,axis=0)).max(axis=1))).astype(int))]
    path=np.column_stack([np.interp(np.arange(ticks[-1]+1),ticks,v) for v in path.T])
    sealed=0
    for key,(group,x,y,base),role,kind,walk,vertical,cut in rows:
        if kind=='shutter':
            if walk:issues.append((key,'closed-shutter-on-route'))
            continue
        a,b,m,z,h,l,r,H=cut
        upstairs=abs(z-base)<=1 and gated_upper(s,group,x,y,base)
        if upstairs:
            sealed+=1
            if walk:issues.append((key,'gated-on-route'))
        sub=[leaves[key+k] for k in ('a','b') if key+k in leaves]
        if kind=='swing':
            if not len(sub) or sum(q[6] for q in sub)!=r-l-6:issues.append((key,'hinge-spacing'))
            for name,X,Y,Z,yaw,direction,w,_,style,opened in sub:
                if walk and not opened:issues.append((name,'closed-on-route'))
                L=round((X-x)*cos(yaw*pi/180)+(Y-y)*sin(yaw*pi/180),3)
                if abs(abs(L)-abs(m))>.02:issues.append((name,'centre-registration'))
                u=(Y-y) if vertical else (X-x)
                want=l+3 if name.endswith('a') else r-3
                if abs(u-want)>.02:issues.append((name,'jamb-registration'))
                if yaw!=((0 if vertical else 270) if name.endswith('a') else (180 if vertical else 90)):
                    issues.append((name,'hinge-hand'))
                theta=(yaw+(-90 if direction==1 else 90))*pi/180
                t=(X-w*sin(theta),Y+w*cos(theta))
                route=path[(path[:,2]<z+H)&(path[:,2]+72>z)]
                if np.any((route[:,0]>min(X,t[0])-17.5)&(route[:,0]<max(X,t[0])+17.5)&
                          (route[:,1]>min(Y,t[1])-17.5)&(route[:,1]<max(Y,t[1])+17.5)):
                    issues.append((name,'open-leaf-on-route'))
        elif kind!='slide' or sub:issues.append((key,'opening-type'))
        if min(H,r-l)<48:issues.append((key,'small-opening'))
        local=edges[(edges[:,2]<z+90)&(edges[:,5]>=z-18)&(edges[:,0]<x+180)&(edges[:,3]>x-180)
                    &(edges[:,1]<y+180)&(edges[:,4]>y-180)]
        if nav is not None:nearby=cells[(np.abs(cells[:,4]-z)<=18)&(cells[:,0]<x+180)&(cells[:,2]>x-180)
                                      &(cells[:,1]<y+180)&(cells[:,3]>y-180)]
        if upstairs and nav is not None and len(nearby):issues.append((key,'nav-on-gated-floor'))
        # Find a complete crossing through the frame and clear of the parked
        # slabs. A patient may turn directly past a desk on the other side.
        clear=23 if sub else 17
        candidates=sorted(set([(l+r)/2]+list(np.arange(l+clear,r-clear+.1,3))),
                          key=lambda j:abs(j-(l+r)/2))
        through=False
        connected=False
        for c in candidates:
            cross=[]
            for v in range(-22,23,2):
                X,Y=(x+m+v,y+c) if vertical else (x+c,y+m+v)
                mask=(local[:,0]<X+15.99)&(local[:,3]>X-15.99)&(local[:,1]<Y+15.99)&(local[:,4]>Y-15.99)
                foot=max(local[mask&(local[:,5]<=z+18),5],default=z-50)
                if abs(foot-z)>18 or np.any(mask&(local[:,2]<foot+71.99)&(local[:,5]>foot+.01)):break
                cross.append((X,Y,foot))
            if len(cross)<23:continue
            through=True
            if nav is None or all(np.any((nearby[:,0]<=X)&(nearby[:,1]<=Y)&(nearby[:,2]>=X)&(nearby[:,3]>=Y)&
                                         (np.abs(nearby[:,4]-foot)<=18)) for X,Y,foot in cross):
                connected=True
                break
        if not through:issues.append((key,'no-crossing'))
        elif not upstairs and not connected:issues.append((key,'no-nav-crossing'))
    expected={1:4,5:5,9:12,11:9}
    if sealed!=expected.get(s.chapter,0):issues.append(('campus','gated-opening-count'))
    return issues


def inspect(s,e,models,nav):
    objects=list(near(s,e,models))
    regions=list(zones(e))
    issues=[]
    check_frame(e,s,objects,issues)
    sample(e,objects,regions,nav,issues)
    red='checkpoint' in e['classname']
    mid=26.56 if red else 28
    z0=-53.37 if red else -.25
    # Chest to eye level across the central 32 HU stripe. A nonsolid
    # placard or stock prop can conceal the handle even if it cannot jam it.
    near_handle=40 if wash_door(e) else 84
    view=box(-near_handle,mid-16,near_handle,mid+16)
    for name,z,H,v in objects:
        if z>=z0+66 or H<=z0+40:continue
        if v.intersects(view):issues.append('concealed:'+str(name))
    for kind,l,h,geom in regions:
        space=geom[2] if kind=='lock' else geom[0]
        for name,z,H,v in objects:
            if H<=l+.0001 or z>=h-.0001:continue
            if not v.intersects(space):continue
            if v.geom_type=='Polygon' and v.intersection(space).area<.0001:continue
            where=''.join(pos for pos,p in zip('LCR',geom[1:]) if v.intersects(p))
            issues.append(f'{kind}:{name[0]}/{name[1]}#{name[2]}@{where or "sweep"}')
    if e['classname']=='prop_door_rotating' and not wash_door(e):
        r=next(t for t in s.rescues if t['door']==e['targetname'])
        f=frame(e)
        for x,y,z in r['points']:
            a,b,c=f(x,y,z)
            body=box(a-16,b-16,a+16,b+16)
            if any(p[0].intersects(body) for k,l,h,p in regions if l<c+72 and h>c):
                issues.append('rescue-sweep')
            real=[v for v in s.entities if v['classname']=='info_survivor_rescue' and dist(origin(v),(x,y,z))<.01]
            if len(real)!=1 or real[0]['origin']!=real[0]['rescueEyePos']:issues.append('rescue-marker')
            if nav is not None and not on_nav(nav,x,y,z):issues.append('rescue-nav')
    return issues


def gate(s,e,nav,models):
    """Retract into the head rail, and under the ceiling on chapter five."""
    issues=[]
    access=s.first_gate if e['targetname']=='xd_first_gate' else s.access
    leaf=access['leaf']
    l,b,z,r,t,h=leaf
    if not (e['movedir']=='-90 0 0' and float(e['lip'])==-4):issues.append('travel')
    footprint=box(l,b,r,t)
    high=h+h-z-float(e['lip'])
    for o in s.boxes:
        L,B,Z,R,T,K=o.b
        if o.owner or L>=r or B>=t or Z>=high or R<=l or T<=b or K<=z:continue
        area=Polygon(o.quad) if hasattr(o,'quad') else box(L,B,R,T)
        if area.intersection(footprint).area<.01:continue
        if o.group=='scenario' and (K<=z+14 or Z>=h):continue
        if o.group=='streets' and K-z<=5:continue
        issues.append('shaft:'+o.group)
    x,y,f=access['lane']
    axis=access['axis']
    centre=dict(origin=f'{x} {y} {f}',angles=f'0 {90*axis} 0')
    radius=((r-l) if axis else (t-b))/2
    opening=box(-10,-radius,10,radius)
    for name,Z,H,p in near(s,centre,models):
        if name[0] not in ('model','facet') or Z>h-z or H<=7:continue
        if opening.intersects(p):issues.append('grille-projection:'+str(name))
    for u in range(-72,73,4):
        a=x+u*(access['axis']==0)
        b=y+u*(access['axis']==1)
        body=box(a-15.99,b-15.99,a+15.99,b+15.99)
        if nav is not None and not on_nav(nav,a,b,f):
            issues.append('gate-nav')
            break
        for o in s.boxes:
            l,v,z,r,t,h=o.b
            if o.owner or l>=a+16 or v>=b+16 or r<=a-16 or t<=b-16 or z>=f+72 or h<=f+18:continue
            if not collision_brush(o):continue
            q=Polygon(o.quad) if hasattr(o,'quad') else box(l,v,r,t)
            if q.intersects(body):
                issues.append('gate-blocked:'+o.group)
                return issues
    return issues


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--base',type=Path,default=ROOT/'build/trial94')
    ap.add_argument('--models',type=Path,default=ROOT/'build/check_campus/models.json')
    ap.add_argument('--game-root',type=Path,help='Read mounted studio hull dimensions instead of rounded project metadata.')
    ap.add_argument('--repair',action='store_true',help='Apply xdu.door_seams.install in memory if absent.')
    ap.add_argument('--nav',action='store_true',help='Recalculate ground navigation on each test scene.')
    ap.add_argument('--chapters',type=int,nargs='+',default=list(chapters.IDS))
    args=ap.parse_args()
    models=Models(args.game_root,args.models)
    totals=Counter()
    failures=Counter()
    for n in args.chapters:
        with (args.base/f'xd_signal{n}.pkl').open('rb') as f:s=pickle.load(f)
        if args.repair:door_seams.install(s)
        nav=None
        if args.nav:
            q=scenario.nav(s)
            nav=list(zip(q['rects'],q['elevations']))  # include upper-storey doorways
        rows={q[0]:q for q in getattr(s,'campus_doors',())}
        for key,issue in campus_openings(s,nav):
            print(n,key,issue)
            failures[issue]+=1
        bsp=args.base/f'xd_signal{n}.bsp'
        if bsp.is_file():
            for key,issue in compiled_hinges(s,bsp,models):
                print(n,key,issue)
                failures[issue]+=1
            totals['compiled_maps']+=1
        totals['operable_campus_leaves']+=len(rows)
        totals['fixed_sliding_entries']+=sum(r[3]=='slide' for r in s.portal_results)
        for e in s.entities:
            kind=e['classname']
            if 'door' not in kind:continue
            totals[kind]+=1
            if e.get('targetname','').startswith('xd_hinge_'):
                issues=campus_leaf(s,e,models,rows)
            elif kind.startswith('prop_door_rotating'):
                issues=inspect(s,e,models,nav)
            elif kind=='func_door' and e['targetname'] in ('xd_lane_gate','xd_first_gate'):
                issues=gate(s,e,nav,models)
            else:issues=['unknown-door-kind']
            if issues:
                print(n,e['targetname'],*sorted(set(issues)))
                failures.update({k.split(':')[0] for k in issues})
    print('doors',dict(totals),'issue-counts',dict(failures),'unmeasured',sorted(models.unknown))
    return int(bool(failures or models.unknown))


if __name__=='__main__':
    raise SystemExit(main())
