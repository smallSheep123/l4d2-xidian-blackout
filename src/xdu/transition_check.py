"""Read-only audit of all playable xd_signal BSP/NAV pairs.

By default only binary maps and NAV files are read. --course additionally
uses trusted, locally built scene caches in that trials directory. Targets
the project's L4D2 21 BSPs and 16.14 NAVs. No outputs are written.
"""
from collections import Counter, defaultdict
from math import ceil, dist, floor, hypot
from pathlib import Path
from struct import Struct, unpack_from
import re
import sys

if not __package__:sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from xdu import chapters

START, CHECK, FINAL, VEHICLE, CLOSET = 128,2048,64,32768,65536
DIRS=((1,0),(0,1),(-1,0),(0,-1))


def require(test,*why):
    if not test:
        raise ValueError(why)


def xyz(e,field='origin'):
    return tuple(map(float,e[field].split()))


def one(rows,key):
    require(len(rows)==1,key,len(rows))
    return rows[0]


class BSP:
    """Extract brush geometry through compiled model headnodes, not assumed
    entity order. The first six sides are the usual axial hull bounds."""
    def __init__(self,path):
        with path.open('rb') as f:
            header=f.read(1036)
            require(header[:8]==b'VBSP\x15\0\0\0',path,'version')
            def lump(n):
                offset,size=unpack_from('<2I',header,12+n*16)
                f.seek(offset)
                return f.read(size)
            def rows(n,fmt):
                return list(Struct('<'+fmt).iter_unpack(lump(n)))
            self.entities=defaultdict(list)
            for raw in re.findall(r'\{([^{}]*)\}',lump(0).decode('utf-8')):
                e=dict(re.findall(r'"([^"]+)"\s*"([^"]*)"',raw))
                self.entities[e['classname']].append(e)
            self.models=rows(14,'9f3i')
            nodes=rows(5,'4x2i20x')
            leaves=rows(10,'24x2H4x')
            refs=rows(17,'H')
            brushes=rows(18,'3i')
            sides=rows(19,'H6x')
            planes=rows(1,'4f4x')
            self.frames=self._frames(lump(35))
        self.hulls=[]
        for model in self.models:
            pending=[model[9]]
            seen=set()
            ids=set()
            while pending:
                i=pending.pop()
                if i in seen:continue
                seen.add(i)
                if i>=0:
                    pending.extend(nodes[i])
                else:
                    a,n=leaves[-i-1]
                    ids.update(v for v, in refs[a:a+n])
            hull=[]
            for i in ids:
                start,n,contents=brushes[i]
                if not contents&1:continue
                p=[planes[j] for j, in sides[start:start+n]]
                hull.append(((-p[0][3],-p[2][3],-p[4][3],p[1][3],p[3][3],p[5][3]),p[6:]))
            self.hulls.append(hull)

    @staticmethod
    def _frames(raw):
        count,tag,flags,version,base,size=unpack_from('<I4sHHII',raw)
        require(count in (1,2) and (tag,flags,version)==(b'prps',0,9),'sprp version')
        start=4+count*16
        if count==2:
            require(unpack_from('<4sHHII',raw,20)==(b'prpd',0,4,base+size,12),'dprp header')
            require(raw[start+size:]==bytes(12),'detail props must be empty')
        raw=raw[start:start+size]
        n,=unpack_from('<I',raw)
        offset=4+128*n
        names=[raw[k:k+128].split(b'\0')[0].decode('ascii') for k in range(4,offset,128)]
        offset+=4+2*unpack_from('<I',raw,offset)[0]
        frame={}
        for x,y,z,p,yaw,r,j in Struct('<6fH46x').iter_unpack(raw[offset+4:]):
            if '/checkpoint_doorframe_' in names[j]:
                frame[names[j]]=(x,y,z,yaw)
        return frame

    def model(self,e):
        i=int(e['model'][1:])
        b=self.models[i][:6]
        c,slants=one(self.hulls[i],e['model'])
        require(not slants and b==c,'submodel collision',e['model'],b,c)
        return tuple(q+d for q,d in zip(b,xyz(e)*2))

    def hits(self,x,y,z,hulls=None):
        # Stationary 32 x 72 HU player, allowing an 18 HU walking step.
        for (l,b,h,r,t,H),slants in self.hulls[0] if hulls is None else hulls:
            if l<x+16 and r>x-16 and b<y+16 and t>y-16 and h<z+72 and H>z+18:
                if all(a*x+c*y<=d+16*(abs(a)+abs(c)) for a,c,_,d in slants):
                    return True
        return False

    def suspect(self,nav):
        """Check area centres on level floors only. Slope interpolation,
        moving leaves, model physics and live bot steering are not modelled."""
        bins=defaultdict(list)
        for item in self.hulls[0]:
            l,b,_,r,t,_=item[0]
            for x in range(floor((l-16)/256),floor((r+16)/256)+1):
                for y in range(floor((b-16)/256),floor((t+16)/256)+1):
                    bins[x,y].append(item)
        for k,((l,b,z,r,t,Z,ne,sw),_,_) in nav.items():
            if max(Z,ne,sw,z)-min(Z,ne,sw,z)>.2:continue
            x,y=(l+r)/2,(b+t)/2
            if self.hits(x,y,z,bins[floor(x/256),floor(y/256)]):
                yield k


def navigation(path,size):
    """Parse once. Skip potentially large visibility lists without unpacking."""
    with path.open('rb') as f:
        header=f.read(34)
        require(unpack_from('<4IBHB',header)==(0xFEEDFACE,16,14,size,1,0,1)
                and header[20:30]==b'default\0\0\0',path,'NAV header / BSP size mismatch')
        count,=unpack_from('<I',header,30)
        area=Struct('<II8f')
        out={}
        for index in range(1,count+1):
            k,base,*bounds=area.unpack(f.read(area.size))
            require(k==index and bounds[0]<bounds[3] and bounds[1]<bounds[4],path,k)
            links=[]
            for _ in range(4):
                n,=unpack_from('<I',f.read(4))
                links.extend(unpack_from('<%dI'%n,f.read(4*n)))
            require(f.read(15)==bytes(15),path,k,'unexpected hiding/encounter/ladder data')
            f.seek(24,1)
            flags,fog,n=unpack_from('<IHI',f.read(10))
            require(0<n<count,path,k,'empty or map-wide visibility')
            f.seek(5*n+4,1)
            out[k]=(bounds,flags,links)
        require(f.read()==bytes(8),path,'navigation tail')
    return out


def inside(b,x,y,z):
    return all(a<=u<=v for a,u,v in zip(b,(x,y,z),b[3:]))


def on_nav(nav,x,y,z):
    return {k for k,((l,b,h,r,t,H,ne,sw),flags,adj) in nav.items()
            if l<=x<=r and b<=y<=t and -1<=z-h<=20}


def walk(nav,seeds,allowed):
    reached=set(seeds)&allowed
    pending=list(reached)
    while pending:
        for j in nav[pending.pop()][2]:
            if j in allowed and j not in reached:
                reached.add(j)
                pending.append(j)
    return reached


def chapter(base,i):
    from xdu.shelter import layout
    ch=chapters.chapter(i)
    name='xd_signal'+str(i)
    bsp=base/(name+'.bsp')
    data=BSP(bsp)
    e=data.entities
    nav=navigation(bsp.with_suffix('.nav'),bsp.stat().st_size)
    require(all(k in nav[j][2] for k,(_,_,edges) in nav.items() for j in edges),
            name,'one-way NAV edge')
    flag=lambda mask:{k for k,(_,flags,_) in nav.items() if flags&mask}
    safe=flag(CHECK)
    allids=set(nav)
    sp=xyz(one(e['info_player_start'],'player start'))
    root=on_nav(nav,*sp)
    require(root and root<=safe and walk(nav,root,allids)==allids,name,'unreachable NAV')
    suspect=set(data.suspect(nav))
    clear=allids-suspect
    if suspect:
        print('  static hull review',name,sorted(suspect))
        require(not suspect&flag(CHECK|CLOSET|VEHICLE) and walk(nav,root,clear)==clear,
                name,'review areas affect progression')
    starts=walk(nav,root,safe)
    require((flag(START)==starts if i==1 else not flag(START)),name,'PLAYER_START')
    require({p['SurvivorName'] for p in e['info_survivor_position']}==
            {'Nick','Rochelle','Coach','Ellis'} and len(e['info_survivor_position'])==4,name,'team')
    for p in e['info_survivor_position']:
        x,y,z=xyz(p)
        require(on_nav(nav,x,y,z)&starts and not data.hits(x,y,z-4),name,'spawn',p)
    require(len(e['info_director'])==1 and any(o.get('vscripts')=='relay_'+name+'.nut'
            and o.get('targetname')=='xd_story' for o in e['logic_script']),
            name,'Director / external chapter script reference')
    require(any(o.get('targetname')=='xd_clock' and o.get('StartDisabled')=='0'
                and o.get('OnTimer','').startswith('xd_story\x1bRunScriptCode\x1bStep()')
                for o in e['logic_timer']),name,'script timer')
    for r in e['info_survivor_rescue']:
        require(on_nav(nav,*xyz(r))&flag(CLOSET),name,'unmarked rescue',r)
    require(not flag(CLOSET)&(safe|flag(FINAL)),name,'mixed rescue flags')
    rooms={}
    n=(i>1)+(i<15)
    for key in ('info_landmark','info_changelevel','prop_door_rotating_checkpoint'):
        require(len(e[key])==n,name,key)
    for j in (ch.inlet,ch.outlet):
        if j not in chapters.ROOMS:continue
        end=j==ch.outlet
        lm='xd_landmark_'+str(j)
        anchor=xyz(one([r for r in e['info_landmark'] if r['targetname']==lm],lm))
        x,y,z=anchor
        change=one([r for r in e['info_changelevel'] if r['landmark']==lm],lm)
        require(change['map']=='xd_signal'+str(ch.following if end else ch.previous)
                and change['spawnflags']==('0' if end else '2'),name,'changelevel',lm)
        volume=data.model(change)
        zone=safe-starts if end else starts
        require(on_nav(nav,x,y,z-60)&zone and zone==walk(nav,{min(zone)},zone),name,lm,'zone')
        for q in zone:
            a,b,h,c,d,H,*_=nav[q][0]
            require(inside(volume,a,b,h) and inside(volume,c,d,H+72),name,lm,'trigger coverage',q)
            require(nav[q][1]&0x2002==0x2002,name,lm,'unsafe spawn flags')
        if not end:
            require(all(inside(volume,*xyz(p)) for p in e['info_survivor_position']),name,'spawns outside')
        kind='entrance' if end else 'exit'
        door=one([r for r in e['prop_door_rotating_checkpoint']
                  if r['targetname']=='checkpoint_'+kind],kind)
        yaw=int(float(door['angles'].split()[1]))
        dx,dy=DIRS[yaw//90]
        side=-1 if end else 1
        spec=layout(j,x,y,chapters.ROOMS[j][2])
        u,v,facing=spec['ports'][int(not end)]
        require(facing==yaw,name,lm,'door orientation',facing,yaw)
        l,b,r,t=spec['inside']
        want=(l,b,z-64,r,t,z-70+spec.get('clearance',162))
        require(max(abs(a-b) for a,b in zip(want,volume))<1.1,name,lm,'landmark volume',volume,want)
        hinge=xyz(door)
        require(dist(hinge,(u+26.56*dy,v-26.56*dx,z-10.63))<.02,name,lm,'hinge')
        model='models/props_doors/checkpoint_door_'+('02' if end else '01')+'.mdl'
        require(door['model']==model and door['spawnpos']==('1' if end else '0')
                and int(door['spawnflags'])==8192,name,lm,'door settings')
        require(dist(data.frames[model.replace('door_0','doorframe_0')],(*hinge,yaw))<.02,
                name,lm,'misaligned frame')
        if end:
            require(not any(r.get('targetname','').startswith('xd_shutter_') for r in e['func_door']),name,'free travel')
        # All samples come from the compiled BSP and NAV. Test the open
        # state of the moving native checkpoint door, including the approach.
        near={k:rec for k,rec in nav.items() if rec[0][0]<=u+250 and rec[0][3]>=u-250
              and rec[0][1]<=v+250 and rec[0][4]>=v-250}
        for step in range(-200,173,4):
            a,b=u+step*dx*side,v+step*dy*side
            require(on_nav(near,a,b,z-59) and not data.hits(a,b,z-64),name,lm,'doorway',step)
        props=sorted((r['classname'],tuple(round(a-b,3)for a,b in zip(xyz(r),anchor)),r['angles'])
                     for k,items in e.items() if k.startswith('weapon_')
                     for r in items if inside(volume,*xyz(r)))
        require(len(props)==10,name,lm,'checkpoint inventory')
        require(sum(tag=='weapon_first_aid_kit_spawn' for tag,_,_ in props)==4 and
                sum(tag=='weapon_ammo_spawn' for tag,_,_ in props)==1 and
                sum(tag=='weapon_melee_spawn' for tag,_,_ in props)==1 and
                len({tag for tag,_,_ in props})==7,name,lm,'checkpoint variety')
        # Adjacent walls have different door headings. Verify each leaf
        # against its own opening above, then compare the shared floor plan.
        mapped=tuple((a-x,b-y,c) for a,b,c in spec['ports'])
        rooms[j]=(lm,mapped,tuple(a-b for a,b in zip(volume,anchor*2)),props)
    if i<15:
        require(not flag(FINAL|VEHICLE) and safe-starts,name,'premature finale')
    else:
        require(safe==starts and flag(VEHICLE) and flag(VEHICLE)<=flag(FINAL),name,'bad rescue')
        one(e['trigger_finale'],'finale')
        exitvols=[data.model(one([r for r in e['trigger_multiple']
                         if r.get('targetname')==tag],tag)) for tag in ('xd_rescue','xd_rescue_entry')]
        for k in flag(VEHICLE):
            a,b,h,c,d,H,*_=nav[k][0]
            require(any(inside(v,a,b,h) and inside(v,c,d,H) for v in exitvols),name,'evacuation coverage')
    return rooms,(len(nav),len(starts),len(safe-starts),len(e['info_survivor_rescue']),
                  len(flag(FINAL)),len(flag(VEHICLE)),len(suspect))


class _Walking:
    """Spatial index for upright BSP solids and a 32 × 72 HU walking hull.

    A prism overlaps in XY iff all expanded axial and oblique planes allow
    entry. The six principal bounds in the compiled BSP include bevels.
    For this map vertical movement uses stair treads below the visual ramps.
    """
    def __init__(self,s,bsp,rides):
        self.bins=defaultdict(list)
        self.wide=[]
        self.origin={}
        for o in getattr(s,'boxes',()):
            if o.owner:continue
            self.origin.setdefault(tuple(o.b),(getattr(o,'group',None) or 'world',getattr(o,'park',None)))
        if bsp is not None:
            data=bsp if isinstance(bsp,BSP) else BSP(Path(bsp))
            for rect,planes in data.hulls[0]:
                self.add(rect,planes,self.origin.get(rect,('world',None))[0])
        else:
            from source import decoration
            for o in s.boxes:
                if o.owner or decoration(o):continue
                p=getattr(o,'quad',())
                planes=[]
                for (x,y),(u,v) in zip(p,p[1:]+p[:1]):
                    a,b=v-y,x-u
                    planes.append((a,b,0,a*x+b*y))
                self.add(o.b,planes,getattr(o,'group',None) or 'world')
        # Runtime alarm bodies have no BSP world brush. Include the matching
        # route-planner hulls for stationary cars, not a Tank's displacement.
        for rect in getattr(s,'car_hulls',()):self.add(rect,(),'alarm_car')
        for o in getattr(s,'boxes',()):
            owner=o.owner or {}
            if owner.get('classname')!='func_elevator':continue
            l,b,h,r,t,H=o.b
            for x,y,z in rides:
                if l<=x<=r and b<=y<=t:
                    # Sills are 8 HU higher than the hall landing. Only add
                    # the cab at levels where the provided route boards it.
                    bottom=xyz(owner,'bottom')[2]
                    top=xyz(owner,'top')[2]
                    deck=H+min((bottom,top),key=lambda a:abs(a-z))-xyz(owner)[2]
                    self.add((l,b,deck-(H-h),r,t,deck),(),'cab_at_landing')

    def add(self,rect,planes,kind):
        l,b,z,r,t,h=rect
        planes=tuple((a,c,d+16*(abs(a)+abs(c))) for a,c,_,d in planes)
        obj=(l-16,b-16,z,r+16,t+16,h,planes,rect,kind)
        ix=range(floor((l-16)/128),floor((r+16)/128)+1)
        iy=range(floor((b-16)/128),floor((t+16)/128)+1)
        if len(ix)*len(iy)>1024:
            self.wide.append(obj)
            return
        for x in ix:
            for y in iy:self.bins[x,y].append(obj)

    def foot(self,x,y,z,previous=None):
        # z is a smooth NAV reference. A real tread contacts the leading
        # edge of the player while the centre is still above the last one.
        # Never permit a >18 HU rise from an already validated sample.
        high=z+29 if previous is None else min(z+29,previous+18.05)
        low=z-26 if previous is None else max(z-26,previous-32.05)
        touched=[]
        foot=None
        for group in (self.wide,self.bins.get((floor(x/128),floor(y/128)),())):
            for obj in group:
                l,b,h,r,t,H,planes,_,_=obj
                if not (l<x<r and b<y<t and h<high+72 and H>=low):continue
                if planes and any(a*x+c*y>=d-.00001 for a,c,d in planes):continue
                touched.append(obj)
                if H<=high and (foot is None or H>foot):foot=H
        if foot is None:
            block=next((o for o in touched if o[2]<=z and o[5]>high),None)
            return None,'solid' if block else 'unsupported',block
        for o in touched:
            if o[2]<foot+72-.001 and o[5]>foot+.001:
                reason='overhead' if o[2]>foot+18 else 'rise' if o[5]<=foot+48 else 'solid'
                return None,reason,o
        return foot,None,None

    def bypass(self,a,b,width=112):
        """Try a local detour on continuous footholds, without jumping.
        Search a 4 HU cardinal grid between two known-clear route points.
        Bounded failure is local evidence only, not proof of a map softlock.
        """
        import heapq
        x,y,z=a
        X,Y,Z=b
        low=min(z,Z)-18.05
        high=max(z,Z)+18.05
        straight=hypot(X-x,Y-y)
        if straight>900:return None,False
        def offset(u,v):
            scale=((u-x)*(X-x)+(v-y)*(Y-y))/max(.001,straight**2)
            k=max(0,min(1,scale))
            return hypot(u-x-k*(X-x),v-y-k*(Y-y))
        todo=[(0,0,0,0,z,0)]
        visited=set()
        while todo and len(visited)<6500:
            _,cost,i,j,h,m=heapq.heappop(todo)
            k=(i,j,h)
            if k in visited:continue
            visited.add(k)
            u=x+4*i
            v=y+4*j
            left=hypot(u-X,v-Y)
            if left<4.01 and abs(h-Z)<=18.05:
                step=self.foot((u+X)/2,(v+Y)/2,h,h)[0]
                if step is not None and abs(step-Z)<=18.05:
                    return round(m,1),True
            for dx,dy in DIRS:
                U=u+4*dx
                V=v+4*dy
                side=offset(U,V)
                if side>width:continue
                H=self.foot(U,V,h,h)[0]
                if H is None or not low<=H<=high or (i+dx,j+dy,H) in visited:continue
                check=self.foot(u+2*dx,v+2*dy,h,h)[0]
                if check is None or abs(check-H)>18.05:continue
                new=cost+4+.12*side
                heapq.heappush(todo,(new+hypot(U-X,V-Y),new,i+dx,j+dy,H,max(m,side)))
        return None,not todo


def check_course(s,course=None,*,bsp=None,step=4):
    """Return connected suspect stretches on one local-HU walking polyline.

    The default uses static scene brushes. Supply bsp=Path(...) to check the
    actual exported collision planes. 'graze' has a checked close bypass,
    'detour' a wider bypass, 'blocked' no walking bypass in the local scan.
    'review' means a route endpoint or missing support needs manual review.
    Each distance is in HU and each edge index is zero-based in the input.
    """
    require(0<step<=8,'use a sampling step of 8 HU or less')
    route=[tuple(map(float,p)) for p in (s.course if course is None else course)]
    require(len(route)>=2,'empty walking course')
    chapter=getattr(s,'chapter',None)
    lifts={i:(a,b) for i,(a,b) in enumerate(zip(route,route[1:]))
           if chapter==14 and hypot(a[0]-b[0],a[1]-b[1])<=1 and abs(a[2]-b[2])>800}
    world=_Walking(s,bsp,[p for pair in lifts.values() for p in pair])
    samples=[]
    length=0
    actual=None
    for i,(a,b) in enumerate(zip(route,route[1:])):
        leg=dist(a,b)
        n=max(1,ceil(leg/step))
        if i in lifts:n=1
        for j in range(0 if i==0 else 1,n+1):
            if i in lifts and j==1:actual=None
            p=tuple(v+(w-v)*j/n for v,w in zip(a,b))
            actual,reason,brush=world.foot(*p,actual)
            samples.append((length+leg*j/n,p,i,actual,reason,brush))
        length+=leg
    result=[]
    i=0
    while i<len(samples):
        if samples[i][3] is not None:
            i+=1
            continue
        j=i
        while j+1<len(samples) and samples[j+1][3] is None and samples[j+1][2] not in lifts:
            j+=1
        left=i
        right=j
        # Add room to turn just before the collision and rejoin after it.
        for _ in range(ceil(22/step)):
            if left and samples[left-1][3] is not None and samples[left][2] not in lifts:left-=1
            if (right+1<len(samples) and samples[right+1][3] is not None
                    and samples[right+1][2] not in lifts):right+=1
        a=samples[left]
        b=samples[right]
        bypass=None
        complete=False
        if left<i and right>j:
            bypass,complete=world.bypass((*a[1][:2],a[3]),(*b[1][:2],b[3]))
        reason=Counter(row[4] for row in samples[i:j+1]).most_common(1)[0][0]
        rep=next(row for row in samples[i:j+1] if row[4]==reason)
        item=rep[5]
        if bypass is None:
            severity='blocked' if complete else 'review'
        else:
            severity='graze' if bypass<=18 else 'detour'
        def rounded(p):return tuple(round(t,2) for t in p)
        result.append(dict(severity=severity,reason=reason,start=rounded(samples[i][1]),
                           end=rounded(samples[j][1]),from_hu=round(samples[i][0],1),
                           to_hu=round(samples[j][0],1),edges=(samples[i][2],samples[j][2]),
                           brush=rounded(item[7]) if item else None,
                           source=item[8] if item else None,detour=bypass,
                           park=world.origin.get(tuple(item[7]),(None,None))[1] if item else None))
        i=j+1
    return dict(chapter=chapter,samples=len(samples),length=round(length,1),
                elevators=[dict(edge=i,start=a,end=b) for i,(a,b) in lifts.items()],
                segments=result)


def main(directory='build/trial94',*,course=False):
    prev=None
    total=Counter()
    print('chapter   areas   start   end   rescue_spots   finale   vehicle   review')
    for i in chapters.IDS:
        rooms,stats=chapter(Path(directory),i)
        if i>1:
            require(prev==rooms[chapters.chapter(i).inlet],i,'changed relative landmark, yaw, volume or inventory')
        prev=rooms.get(chapters.chapter(i).outlet)
        total.update(dict(zip(('areas','start','end','rescue','finale','vehicle','review'),stats)))
        print(i,*stats)
        if course:
            import pickle
            path=Path(directory)/f'xd_signal{i}.pkl'
            with path.open('rb') as f:s=pickle.load(f)
            report=check_course(s,bsp=path.with_suffix('.bsp'))
            print('  samples',report['samples'],'lift edges',len(report['elevators']))
            for row in report['segments']:print(' ',row)
            total.update(row['severity'] for row in report['segments'])
    print(len(chapters.IDS)-1,'matched transitions',dict(total))
    require(not any(total[k] for k in ('blocked', 'review', 'detour')), 'route review required', dict(total))


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',nargs='?')
    parser.add_argument('--trials')
    parser.add_argument('--course',action='store_true',help='also check routes from local build caches')
    args=parser.parse_args()
    main(args.trials or args.directory or 'build/trial94',course=args.course)
