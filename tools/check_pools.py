"""Check pool shells, ladders, exit stairs and moving ropes in the compiled maps."""
import argparse
from collections import Counter
from pathlib import Path
import struct
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from xdu import chapters
from xdu import action_check as ac,transition_check as tc


def check_shell(c,rect):
    l,b,r,t,floor=rect
    x,y=(l+r)/2,(b+t)/2
    deck=[v for v in c.world if v[5]==floor and v[0]<=x<=v[3] and v[1]<=y<=v[4]]
    assert any(v[0]<=l and v[1]<=b and v[3]>=r and v[4]>=t for v in deck),(rect,deck)
    # Sample the solid returns half a unit behind each visible tile face.
    top=-18 if c.n==1 and floor==-40 else 0
    for along in (0,1):
        for edge in (rect[along],rect[along+2]):
            side=-1 if edge==rect[along] else 1
            for z in range(int(floor)+1,top):
                u=edge+side*.5
                spans=[(v[1-along],v[4-along]) for v in c.world
                       if v[along]<u<v[along+3] and v[2]<=z<v[5]]
                start=rect[1-along]
                for a,A in sorted(spans):
                    if a>start:break
                    start=max(start,A)
                assert start>=rect[3-along],('open soffit',c.n,edge,z,start)
    return (x,y)


def check_ladders(c):
    lifts=[e for e in c.ents if e['classname']=='func_simpleladder']
    for e in lifts:
        x,y,z=e['p']
        u,v=float(e['normal.x']),float(e['normal.y'])
        low,high=e['bb'][2::3]
        for d,h in [(24,low),(24,(low+high)/2),(24,high),(-21,high)]:
            p=(x+d*u,y+d*v,h)
            assert not c.blocked(p),(c.n,e['targetname'],'ladder clearance',p)
        for at in [(x+27*u,y+27*v,low),(x-21*u,y-21*v,high)]:
            a,b,h=at
            assert any(m[0]<=a<=m[3] and m[1]<=b<=m[4] and abs(m[5]-h)<.1
                       for m in c.world),(e['targetname'],'support',at)
    return len(lifts)


def check_walk(c,folder):
    """Check the BSP standing hull AND connected NAV at the actual approaches."""
    path=folder/f'xd_signal{c.n}.bsp'
    nav=tc.navigation(path.with_suffix('.nav'),path.stat().st_size)
    if c.n==1:
        points=[(1038,-2924,5),(1088,-3590,-63),(2912,-3648,-40),(2912,-3030,5)]
        points.extend((x+d,y,5) for x,y in [(584,-4546),(1520,-4546),(560,-2702),(1496,-2702)]
                      for d in (-50,0,50))
        from xdu.sector import SITE_ORIGINS,FRAMES
        ox,oy=SITE_ORIGINS[2]
        x0,y0,*_=FRAMES[1]
        points=[(x+ox-x0,y+oy-y0,z) for x,y,z in points]
    else:
        dx,dy=(0,0) if c.n==6 else (4688,-14672)
        points=[(x+dx,y+dy,z) for x,y,z in (
            (-5920,8104,5),(-5920,8320,2),(-6026,8344,2),(-5920,8654,2),
            (-6736,9760,-29),(-5152,9158,-29),(-4144,8464,2),(-5920,10880,2))]
        gate=(-5920+dx,10960+dy,2)
        assert c.blocked(gate)==(c.n==6),(c.n,'north mesh',gate)
        if c.n==15:points.append(gate)
    reachable=tc.walk(nav,tc.on_nav(nav,*points[0]),set(nav))
    for p in points:
        assert not c.blocked(p) and reachable & tc.on_nav(nav,*p),(c.n,'pool access',p)


def stair(c,start,axis,dir,span):
    l,b,z=start
    pieces=[]
    for w in c.world:
        if w[1-axis]<(l,b)[1-axis]<w[4-axis] and z<=w[5]<50:
            lo,hi=sorted((dir*(w[j]-(l,b)[axis]) for j in (axis,axis+3)))
            if lo<span and hi>0:pieces.append((lo,hi,w[5]))
    prev=None
    for i in range(span):
        h=max((a for u,v,a in pieces if u<=i+.5<=v),default=None)
        assert h is not None and (prev is None or abs(prev-h)<=18),(c.n,start,i,h,prev)
        prev=h
    assert prev==z,(start,prev,z)


def enclosed(blob,ent):
    # Every directed polygon edge must have the same number of reverse
    # edges within this moving submodel, including each break for stairs.
    model=int(ent['model'][1:])
    first,count=struct.unpack_from('<2i',ac.lump(blob,14),model*48+40)
    faces=ac.lump(blob,7);edges=ac.lump(blob,13)
    used=Counter()
    for j in range(first,first+count):
        start,n=struct.unpack_from('<ih',faces,j*56+4)
        used.update(struct.unpack_from('<'+str(n)+'i',edges,start*4))
    assert count<=768,(ent['targetname'],'divider over project budget',count)
    assert count>16 and all(used[k]==used[-k] for k in used),(ent['targetname'],'open rope ends',count)
    return count


def check_finishes(folder):
    """Verify the material projection of long narrow strips in the compiled map."""
    import numpy as np
    try:
        from check_signs import World
    except ImportError:
        from tools.check_signs import World
    sums=Counter()
    for n in (1,15):
        world=World((folder/f'xd_signal{n}.bsp').read_bytes(),folder.parent/'artwork')
        count=Counter()
        levels={'xdu/nt_matchwall':-18,'xdu/nt_classwall':-9,'xdu/nt_oldwall':23}
        for pts,index in world.faces:
            key,axes=world.tex[index]
            if key not in levels and key not in ('xdu/nt_rain','xdu/nt_drain','xdu/nt_stripe',
                'xdu/nt_grate','xdu/nt_sole','xdu/scare_nt_sockets','xdu/nt_float',
                'xdu/nt_returns','xdu/nt_loanbook','xdu/scare_nt_runner',
                'xdu/nt_raft0','xdu/nt_raft1'):continue
            xyz=np.ptp(pts,axis=0)
            texels=pts@axes[:3]+axes[3]
            u,v=np.ptp(texels,axis=0)
            length,width=sorted(xyz[:2],reverse=True)
            if key in levels:
                assert np.max(np.abs(texels[:,1]+pts[:,2]/256))<.001,(n,'tile registration',key)
                if pts[:,2].min()<levels[key]<pts[:,2].max():count[key]+=1
            elif key=='xdu/nt_grate':
                assert abs(width-10)<.1 and xyz[2]<.05 and abs(v-1)<.003,(n,key,xyz,u,v)
                assert abs(u-round(u))<.005 and 35<=length/u<=60,(n,'gutter stretched',u,length)
                assert abs(axes[int(np.argmax(xyz)),1])<1e-6,(n,'gutter sideways')
                if n==1 and abs(pts[:,2].mean()-6)<.1 and abs(length-192)<.1:
                    count['shower_channels']+=1
                count['grates']+=1
                count['channel_HU']+=round(length)
            elif key=='xdu/nt_rain':
                assert n==1 and len(pts)==12 and abs(pts[:,2].mean()-98)<.1
                assert abs(u-1)+abs(v-1)<.01 and abs(width-10)+abs(length-10)<.1
                assert np.cross(pts[2]-pts[0],pts[1]-pts[0])[2]<0,(n,'head facing upward')
                p=pts.mean(0)
                near=world.nearby(p-[5.5,5.5,.1],p+[5.5,5.5,3.95])
                shells=Counter(world.tex[world.faces[i][1]][0] for i in near)
                assert min(shells['xdu/silver'],shells['xdu/wr_zinc'])>=12,('open rain head',p)
                count['showers']+=1
            elif key=='xdu/scare_nt_sockets':
                assert abs(length-16)<.01 and abs(u-1)+abs(v-1)<.01,(n,'socket strip',xyz,u,v)
                count['socket strips']+=1
            elif key=='xdu/nt_float':
                centre=pts.mean(0)-[3120,-8031,58]
                outward=centre-centre*[1,0,1]*14/np.linalg.norm(centre[[0,2]])
                normal=np.cross(pts[2]-pts[0],pts[1]-pts[0])
                assert normal@outward>0,(n,'inverted lifesaver',pts)
                count['orange ring faces']+=1
            elif key in ('xdu/nt_raft0','xdu/nt_raft1','xdu/scare_nt_runner'):
                runner=key=='xdu/scare_nt_runner'
                height=6 if runner else 476
                assert n==1 and abs(u-1)+abs(v-1)<.01 and np.max(np.abs(pts[:,2]-height))<.01
                assert np.cross(pts[2]-pts[0],pts[1]-pts[0])[2]*(1 if runner else -1)>0,(n,key,pts)
                count['slotted mats' if runner else 'ceiling panels']+=1
            elif key in ('xdu/nt_returns','xdu/nt_loanbook'):
                assert abs(u-1)+abs(v-1)<.01,(n,key,u,v)
                count['counter fittings']+=1
            elif key=='xdu/nt_drain':
                assert len(pts)==16 and abs(length-width)<.05 and abs(length-14.8)<.1
                assert abs(u-1)+abs(v-1)<.005,(n,'oval strainer',u,v)
                centre=pts.mean(0)
                # The metal bevel and bars really are above the disk.
                edges=[i for i in world.nearby(centre-11,centre+11)
                       if world.tex[world.faces[i][1]][0]=='xdu/wr_zinc' and
                       centre[2]-.10<world.high[i,2]<centre[2]+1.65]
                assert len(edges)>=16+5*5,(n,'missing drain mesh',centre,len(edges))
                count['strainers']+=1
            elif key=='xdu/nt_sole':
                assert min(u,v)>.55 and max(u,v)<1.1 and len(pts)==8
                count['inserts']+=1
            elif length>300:
                assert np.max(np.abs(np.sort(xyz[:2])-np.sort([u,v])*256))<.05,(n,'stripe',xyz,u,v)
                count['lanes']+=1
        assert (count['lanes'],count['strainers'],count['inserts'])==((18,8,20) if n==1 else (16,8,29)),(n,count)
        assert count['showers']==(12 if n==1 else 0),(n,count)
        if n==1:
            assert count['ceiling panels']==19 and count['slotted mats']==2,(n,count)
            assert count['shower_channels']==4 and count['socket strips']==28,(n,count)
            assert count['orange ring faces']==96,(n,count)
            assert min(count['xdu/nt_matchwall'],count['xdu/nt_classwall'])>=4,(n,count)
        else:
            assert count['counter fittings']==2 and count['xdu/nt_oldwall']>=16,(n,count)
        # Adjacent runs now share vertices. Check physical coverage after
        # merging, including showers. The solid screens over the south
        # trench of the competition pool cover two 168 HU sections.
        coverage = 2*(1850+925) + 4*912 + 4*192 - 2*168 if n==1 else 4652
        assert count['channel_HU']==coverage,(n,count,coverage)
        sums.update(count)
    print('Pool projections',dict(sums))


def verify(folder,scripts,*,others=True):
    ac.MAPS=folder;ac.SCRIPTS=scripts
    c=ac.Cut(1)
    check_walk(c,folder)
    blob=(folder/'xd_signal1.bsp').read_bytes()
    count=check_ladders(c)
    rope=facets=stairs=0
    for tag,width,span,n,depth,delta in (('main',1850,925,10,45,36),('practice',912,912,8,31,24)):
        e=c.one('xd_pool_'+tag)
        a,v,low,A,V,h=e['bb']
        l,b,r,t=a-1,v-1,A+1,V+1
        assert (r-l,t-b,h-low,float(e['movedistance']))==(width,span,depth,delta)
        assert abs(delta/float(e['speed'])-9)<.01
        x,y=check_shell(c,(l,b,r,t,low))
        for side,dir in ((b,1),(t,-1)):
            for off in ((-342,342) if n==10 else (dir*185,)):
                stair(c,(x+off,side-dir*5,low),1,dir,213)
                stairs+=1
        for i in range(1,n):
            cord=c.one('xd_lane_'+tag+str(i))
            assert cord['parentname']==e['targetname'] and cord['Solidity']=='1'
            assert abs(cord['p'][1]-(b+span*i/n))<.6 and cord['p'][2]==h+3
            facets+=enclosed(blob,cord)
            rope+=1
    for k in (15,):
        c=ac.Cut(k)
        check_walk(c,folder)
        count+=check_ladders(c)
        base=sorted([v for v in c.world if v[5]==-29 and v[3]-v[0]==872 and v[4]-v[1]==1828])
        assert len(base)==2
        for l,b,_,r,t,z in base:
            x,y=check_shell(c,(l,b,r,t,z))
            for u,d in ((l,1),(r,-1)):
                for mid in (y-604,y+604):
                    stair(c,(u-10*d,mid,z),0,d,196)
                    stairs+=1
    assert (count,stairs,rope)==(12,14,16)
    for k in (set(chapters.IDS)-{1,15} if others else ()):
        # Guards against distant sectors inheriting floor drains and
        # unsupported ladders without the corresponding excavated pool.
        data=(folder/f'xd_signal{k}.bsp').read_bytes().lower()
        for orphan in (b'xdu/nt_drain',b'pool_ladder001.mdl',b'swimming_buoy001a.mdl'):
            assert orphan not in data,('out of sector',k,orphan)
    check_finishes(folder)
    print('OK: 4 basin instances,',count,'ladder approaches,',stairs,'step runs,',rope,
          'closed moving dividers,',facets,'faces')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build',type=Path,default=ROOT/'build')
    p.add_argument('--scripts',type=Path)
    a=p.parse_args()
    verify(a.build/'trial94',a.scripts or a.build/'addon/scripts/vscripts')

