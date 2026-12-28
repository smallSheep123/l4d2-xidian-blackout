"""Check closed stair entrances and the 707 delivery in compiled campaign cuts.

Read the staged BSP and NAV as well as the corresponding local scene caches.
"""
import argparse
from collections import Counter
import math
from pathlib import Path
import pickle
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from xdu import chapters, stair_gates, transition_check as tc


# Count each ground-floor flight once. The south arena bridge has its own gate.
FLIGHTS={1:11,4:2,5:7,9:8,11:9,14:2,15:0}


def screen(bsp,bounds):
    assert (bounds,[]) in bsp.hulls[0],('missing solid gate',bounds)
    l,b,z,r,t,h=bounds
    assert h-z>=96 and max(r-l,t-b)>=80,bounds
    # Check both jambs and the middle, including at jumping height.
    for f in (0,.5,1):
        x=l+(r-l)*f if r-l>t-b else (l+r)/2
        y=b+(t-b)*f if t-b>r-l else (b+t)/2
        for height in (z,z+48):
            assert bsp.hits(x,y,height),('passable gate',bounds,x,y,height)


def gates(s,bsp,nav):
    assert len(s.stair_gates)==FLIGHTS[s.chapter],s.chapter
    screens=len(s.stair_gates)+int(s.chapter==1)
    assert sum('xdu/stair_closed' in o.mats for o in s.boxes)==screens,s.chapter
    for stair,body in s.stair_gates.items():
        screen(bsp,body)
        x,y,dx,dy,width,count,run,rise=stair
        l,b,z,r,t,h=body
        assert abs(max(r-l,t-b)-width)<=6,stair
        assert math.dist(((l+r)/2,(b+t)/2),(x+dx*8.5,y+dy*8.5))<1,stair
        # A nav_skip stair can otherwise retain a ground-level bot route
        # under the treads, even with the upper floor removed.
        u,v=x+dx*run*count/2,y+dy*run*count/2
        for (l,b,z,r,t,Z,ne,sw),_,_ in nav.values():
            assert not (l<=u<=r and b<=v<=t and 0<=z<=count*rise),stair
    if s.chapter==1:
        screen(bsp,s.stand_gate)
    # Never send the Director or a bot into a sealed room, or leave a
    # pickup there. Upper architecture remains in the visual survey.
    spawns=[tc.xyz(e) for kind,rows in bsp.entities.items()
            if kind.startswith(('info_zombie_spawn','weapon_','upgrade_')) for e in rows]
    for floor in s.upper:
        if stair_gates.accessible(floor):continue
        l,b,r,t=floor['bounds']
        def above(x,y):
            return l<x<r and b<y<t
        z=floor['z']
        for (a,d,h,A,D,*_),_,_ in nav.values():
            assert abs(z-h)>1 or not above((a+A)/2,(d+D)/2),(s.chapter,floor['_group'],z)
        for x,y,h in spawns:
            assert not (z<=h<z+130 and above(x,y)),(s.chapter,'stranded spawn',x,y,h)
    return screens


def compiled(s,bsp):
    names={e['targetname']:e for items in bsp.entities.values()
           for e in items if e.get('targetname','').startswith('xd_reserve_')}
    t=names['xd_reserve_kit']
    assert t['classname']=='point_template' and int(t['spawnflags'])==2
    for j,name in enumerate(s.reserve_box['items']):
        k=t['Template%02d'%(j+1)]
        assert names[k]['classname']=='weapon_'+name+'_spawn'
        assert int(names[k]['count'])==1
        # The browser projects these items around the same shelf centre.
        # The three spawn points are one 26-HU slot apart.
        distance=math.dist(tc.xyz(names[k])[:2],s.reserve_box['center'][:2])
        assert abs(distance-26*abs(j-1))<.01,(s.chapter,k,distance)
    button=names['xd_reserve_use']
    assert button['classname']=='func_button' and int(button['spawnflags'])&1024
    assert 'TryReserve()' in button.get('OnPressed','')
    shutter=names['xd_reserve_door']
    assert 'ForceSpawn' in shutter.get('OnFullyOpen','')
    assert shutter['classname']=='func_movelinear' and int(shutter['movedistance'])==35
    assert int(shutter['blockdamage'])==0
    x,y,z=s.reserve_box['stand']
    assert math.dist((x,y,z+64),s.reserve_box['switch'])<65
    assert not any(t.get('button')=='xd_reserve_use' for t in s.tasks)


def check(folder):
    totals=Counter()
    for n in chapters.IDS:
        file=folder/('xd_signal%d.pkl'%n)
        s=pickle.loads(file.read_bytes())
        bsp=tc.BSP(file.with_suffix('.bsp'))
        nav=tc.navigation(file.with_suffix('.nav'),file.with_suffix('.bsp').stat().st_size)
        totals['screens']+=gates(s,bsp,nav)

        start,=bsp.entities['info_player_start']
        reachable=tc.walk(nav,tc.on_nav(nav,*tc.xyz(start)),set(nav))
        def visit(p):
            assert reachable & tc.on_nav(nav,*p),(n,'unreachable',p)
            assert not bsp.hits(*p),(n,'blocked',p)
        if 8 in s.ch.sectors:
            from xdu.sector import site
            p=site(s,8,-1788,2493,6)
            visit(p)
            reader,=(e for e in bsp.entities['func_button'] if e.get('targetname')=='egg_reader')
            assert math.dist((*p[:2],p[2]+64),tc.xyz(reader))<65
            totals['readers']+=1
        if n==11:
            compiled(s,bsp)
            visit(s.reserve_box['stand'])
            totals['cabinets']+=1
        for act,z in [('parcel',206),('room',934)] if n==14 else ():
            task,=(t for t in s.tasks if t['act']==act)
            assert task['pos'][2]==z
            visit(task['pos'])
            totals['707']+=1
    return dict(totals)


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('folder',type=Path,nargs='?',default=ROOT/'build/trial94')
    print(check(ap.parse_args().folder))

