"""Read back the compiled world hulls at the roof, notices and stacked boxes.

Only run against trusted campaign caches. Check both sides of every transition,
including supports on top of tables, not just whether the path is passable.
"""
from collections import Counter
from pathlib import Path
from math import dist
import argparse,pickle,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import source
from xdu.transition_check import BSP


def check(path):
    seen={}
    totals=Counter()
    for i in range(1,16):
        stem=path/f'xd_signal{i}'
        with stem.with_suffix('.pkl').open('rb') as fp:s=pickle.load(fp)
        data=BSP(stem.with_suffix('.bsp'))
        world={tuple(bb) for bb,slopes in data.hulls[0] if not slopes}
        for n,r in s.rooms.items():
            x,y=r['center']
            local=[]
            group=[o for o in s.boxes if o.group==r['name'] and not o.owner]
            H=r.get('clearance',162)
            slabs=[o for o in group if o.b[2]==H and o.mats[4]=='xdu/ceiling']
            assert len(slabs)==1 and tuple(slabs[0].b) in world,(i,n,'slab')
            l,b,_,u,v,_=slabs[0].b
            L,B,U,V=r['inside']
            assert l<=L<U<=u and b<=B<V<=v,(i,n,'coverage')
            totals['rooms']+=1
            for o in group:
                a,c,z,A,C,h=o.b
                span=sorted((A-a,C-c))
                if (n in (5,11) and span[1]==448 and z in (142,144)):
                    raise AssertionError((n,'old soffit',o.b))
                plaquette=any(m.startswith(('xdu/shift_', 'xdu/sh_notes_')) for m in o.mats[:4])
                if plaquette:assert source.collision_brush(o),(i,n,'missing sign',o.b)
                kind=getattr(o,'contact_kind',None)
                if kind or (source.collision_brush(o) and z>=88 and h<=H):
                    assert tuple(o.b) in world,(i,n,'compiled brush missing',o.b)
                    totals[kind or 'header']+=1
                    local.append((kind or 'header',a-x,c-y,z,A-x,C-y,h))
            if n==12:
                sign=[o for o in group if 'xdu/shift_food' in o.mats]
                assert len(sign)==1 and tuple(sign[0].b) in world
                assert sum(k=='jamb' for k,*_ in local)==2
            if n==13:
                assert sum(k=='parcel' for k,*_ in local)==4
                assert sum(k=='shelf' for k,*_ in local)==4
                assert sum(k=='load' for k,*_ in local)>=6
            if n in seen:
                assert seen[n]==sorted(local),(n,'different adjacent hulls')
                totals['pairs']+=1
            else:seen[n]=sorted(local)
        for group,count in s.cycle_roofs.items():
            hulls=[o.b for o in s.boxes if o.group==group and getattr(o,'cycle_skin',False)]
            assert all(tuple(b) in world and b[2]>=109 for b in hulls)
            for g,t,q,m in s.surfaces:
                if group!=g or t<0 or m not in ('roof','bike_roof'):continue
                # Probe three full eave-to-ridge lines. The carport must not
                # have a solid curtain between the pavement and the roof.
                lo=[v for v in q if v[2]==115]
                hi=[v for v in q if v[2]==132]
                if len(lo)!=2 or len(hi)!=2:continue
                if dist(lo[0],hi[1])<dist(lo[0],hi[0]):hi.reverse()
                totals['roof panels']+=1
                for k in (.1,.5,.9):
                    for t0 in range(41):
                        t=t0/40
                        x,y,z=tuple((1-t)*(a*(1-k)+b*k)+t*(c*(1-k)+d*k)
                                    for a,b,c,d in zip(*lo,*hi))
                        assert any(l<=x+.01 and x<=u+.01 and b<=y+.01 and y<=v+.01 and
                                   h-.1<=z<=H+.1 for l,b,h,u,v,H in hulls),(i,group,x,y,z)
                        totals['roof samples']+=1
    assert len(seen)==14 and totals['pairs']==14 and totals['rooms']==28
    assert totals['roof panels'] and totals['roof samples']==123*totals['roof panels']
    print('compiled contacts',dict(totals))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('directory',type=Path,nargs='?',default=Path('build/trial94'))
    check(ap.parse_args().directory)
