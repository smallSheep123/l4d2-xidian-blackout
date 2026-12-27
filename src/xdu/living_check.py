"""Check living districts, on the campus lattice, without building a VPK.

With src on PYTHONPATH run python -B -m xdu.living_check. This is a geometry
test, not a substitute for chapter NAV connectivity or live Director testing.
"""
from collections import Counter
import navmesh as nav
from source import decoration
from .world import campus,xy


def connected(rects,points):
    links=nav._edges(rects,[(0,)*4 for _ in rects])
    def area(q):
        name,x,y=q
        hit=next((i for i,(l,b,r,t) in enumerate(rects) if l<=x<=r and b<=y<=t),None)
        assert hit is not None,('blocked',name,x,y)
        return hit
    reachable=nav._connected(links,range(len(rects)),area(points[0]))
    for q in points:
        assert area(q) in reachable,('disconnected',q)
    return len(reachable)


def corridors(s,boxes):
    """Sweep a 102 HU strip along the doors, including turns around stairwells."""
    paths=[
        ('zc',[(-1008,0),(1152,0)]),('zc',[(0,-2440),(0,3910)]),
        ('dc',[(-1200,0),(1200,0)]),
        ('dc',[(0,-2510),(0,195),(134,195),(134,1405),(0,1405),(0,3880)]),
        ('ht',[(1416,644),(-1304,644),(-1304,1150)]),
        ('ht',[(0,-718),(0,644)]),('ht',[(1156,0),(-1310,0)]),
        ('zy',[(-1400,0),(1400,0)]),('zy',[(0,-2322),(0,2336)]),
        ('dx',[(-1400,0),(1400,0)]),('dx',[(0,-2280),(0,2280)]),
        ('lv_23',[xy(u,v) for u,v in ((919,841),(919,875),(927,875),(927,911))]),
        ('hc',[(-1400,0),(1370,0)]),('hc',[(0,-2250),(0,2110)]),
        ('zcant',[(-2270,0),(2440,0)]),('zcant',[(0,-1340),(0,1380)]),
        ('dxc',[(-1560,0),(1540,0)]),('dxc',[(0,-1560),(0,1550)]),
        ('hospital',[(-1460,0),(1490,0)]),('hospital',[(0,-1020),(0,780)])]
    for key,path in paths:
        x,y,*_=s.cores.get(key,(0,0))
        for (a,b),(c,d) in zip(path,path[1:]):
            assert a==c or b==d
            left,right=x+min(a,c)-51,x+max(a,c)+51
            low,high=y+min(b,d)-51,y+max(b,d)+51
            assert not any(l<right and left<r and t>low and h<high and z<79 and Z>17
                           for l,h,z,r,t,Z in boxes),('obstacle',key,(a,b),(c,d))
    return len(paths)


def furniture(s):
    counts=Counter()
    rooms=Counter()
    x,y,*_=s.cores['ht']
    for o in s.boxes:
        if not getattr(o,'living_bed',False):continue
        l,b,z,r,t,h=o.b
        assert sorted((r-l,t-b,h-z))==[40,78,80],o.b
        counts[o.group]+=1
        if o.group=='ht' and b>y+970:rooms[z,l<x]+=1
    assert counts=={'ht':52,'zy':20,'dx':48},counts
    for z in (310,466,934):
        assert rooms[z,True]==rooms[z,False]==4,rooms
    return sum(counts.values())


def check_step(f,st,boxes):
    """Trace a 32 by 72 hull on the centre and both sides of a stair run."""
    x,y,dx,dy,_,n,run,_=st
    length=n*run
    base=f.get('from_z',0)
    nearby=[q for q in boxes if q[0]<max(x,x+dx*length)+86 and q[3]>min(x,x+dx*length)-86
            and q[1]<max(y,y+dy*length)+86 and q[4]>min(y,y+dy*length)-86]
    for track in (-36,0,36):
        foot=base
        for offset in range(-58,length+60,4):
            u=x+offset*dx-track*dy
            v=y+offset*dy+track*dx
            hits=[q for q in nearby if q[0]-16<u<q[3]+16 and q[1]-16<v<q[4]+16]
            floor=max([0]+[q[5] for q in hits if q[5]<=foot+18])
            assert floor>=foot-18 and not any(q[5]>floor and q[2]<floor+72 for q in hits),(
                'blocked steps',f['_group'],track,offset,u,v,foot)
            foot=floor
        assert abs(foot-f['z'])<=8,('no landing',st,track,foot)


def wings(s):
    """The old dining hall and new upper canteen use separate stairs."""
    for k in ('ht','zy','dx','dc','hc','dxc','zcant'):
        all_floors=[f for f in s.upper if f['_group']==k]
        parts=[None] if k not in ('dxc','zcant') else sorted({f['bounds'] for f in all_floors})
        for pair in parts:
            yield k,pair,[f for f in all_floors if pair is None or f['bounds']==pair]


def levels(s,boxes):
    """Test each distinct floor, including both branches of the dining wings."""
    tested=0
    for k,pair,floors in wings(s):
        for h in sorted({f['z'] for f in floors}):
            local=[(x,y,z-h,X,Y,Z-h) for x,y,z,X,Y,Z in boxes if Z>h and z<h+90]
            rects=[]
            checks=[]
            for f in floors:
                if 'from_z' in f and h in (f['z'],f['from_z']):
                    for st in f['stairs']:
                        local.append(nav._ramp(f['bounds'],st,f)[0])
                if f['z']==h or f.get('from_z')==h:
                    for x,y,dx,dy,_,n,run,_ in f['stairs']:
                        dist=n*run+48 if f['z']==h else -48
                        checks.append((k+str(h),x+dist*dx,y+dist*dy))
            for f in floors:
                if f['z']!=h:continue
                holes=[(a,b,0,c,d,120) for a,b,c,d in f.get('voids',())]
                rects.extend(nav._tile(f['bounds'],local+holes))
            def inside(a,b):
                return any(q['z']==h and l<=a<=r and B<=b<=t
                           for q in floors for l,B,r,t in (q['bounds'],))
            x,y,_,_=s.cores[k]
            if k=='dx' and h in (310,466,622):
                checks.extend([('central',x,y),('north',x+547,y+1190),('south',x+547,y-1190)])
            if k=='ht' and h==934:
                for a,b in ((-1050,1126),(-790,1126),(-529,1108),(83,1115),(355,1150),
                             (600,1108),(-1210,-161),(-1210,1150),(535,318),(566,905)):
                    checks.append(('suite or lift approach',x+a,y+b))
            for q in s.waypoints:
                if len(q)==4 and q[3]==h and inside(*q[1:3]):checks.append(q[:3])
            for key,g in s.original_goals.values():
                for pos in ('pos','second'):
                    a,b,z=g[pos]
                    if key==k and z==h and inside(a,b):checks.append((g['code'],a,b))
            for q in s.points:
                if len(q)>4 and q[4]==h and inside(*q[1:3]):checks.append(q[:3])
            assert connected(rects,checks)==len(rects),('isolated nav',k,h,pair)
            tested+=1
    return tested


def run():
    s=campus(('living',),True)
    boxes=[o.b for o in s.boxes if o.tier>=0 and not decoration(o) and not o.owner]
    checks=[(e.name,e.x,e.y) for e in s.entrances]
    for e in s.entrances:
        if not e.name.endswith('临街门'):continue
        cx=next(q.x for q in s.entrances if q.key==e.key and q.name.endswith('入口'))
        lo,hi=sorted((e.x,cx))
        assert not any(l<hi+20 and r>lo-20 and b<e.y+52 and t>e.y-52 and Z>17 and h<79
                       for l,b,h,r,t,Z in boxes),('street lobby',e.name)
    for key,(x,y,w,d) in s.cores.items():
        for side in (-1,1):
            checks.extend([(key,x+side*(w//2+65),y),(key,x,y+side*(d//2+65))])
    for key,goal in s.original_goals.values():
        if goal['pos'][2]<18:checks.append((key+' goal',*goal['pos'][:2]))
    for f in s.upper:
        for st in f['stairs']:
            x,y,dx,dy=st[:4]
            if 'from_z' not in f:
                checks.append((f['_group']+' foot',x-56*dx,y-56*dy))
            nav._ramp(f['bounds'],st,f)
            assert nav._stair_clear(st,boxes,f.get('from_z',0)),(f['_group'],st)
            check_step(f,st,boxes)
    n=0
    for district in ((110,695,988,1032),(110,202,454,408)):
        a,b,c,d=bounds=tuple(v*48 for v in district)
        points=[q for q in checks if a<q[1]<c and b<q[2]<d]
        rects=list(nav._tile(bounds,boxes))
        connected(rects,[('outside',a+96,b+96),*points])
        n+=len(points)
    assert n==len(checks)
    print('Upper floor groups',levels(s,boxes),'corridors',corridors(s,boxes),'beds',furniture(s))
    for title,x,y,*tail in s.points:
        z=tail[1] if len(tail)>1 else 6
        assert not any(l-16<x<r+16 and b-16<y<t+16 and Z>z+18 and h<z+72
                       for l,b,h,r,t,Z in boxes),('camera',title,x,y,z)
    print('Ground targets',n,'approaches',len(s.entrances),'cameras',len(s.points),
          'stairs',sum(len(f['stairs']) for f in s.upper))
    print('All floor records',dict(Counter(f['_group'] for f in s.upper)))


if __name__=='__main__':
    run()
