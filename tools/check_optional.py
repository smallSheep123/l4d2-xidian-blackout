"""Walk both sides of the optional stair circuits and enter all new rooms.

Inputs are generated locally by src/rebuild.py. Test the collision that made
it through the BSP writer, and the graph used to create the bot navigation.
"""
import argparse
from collections import Counter
import math
from pathlib import Path
import pickle
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from xdu import transition_check as tc,scenario


def office_walk(s,sign=1):
    x,y,*_=s.cores['admin']
    p=[(0,0,6),(211,0,6),(211,124,6)]
    for k,z in enumerate((154,310,466,622,778,934)):
        if k%2==0:
            p.extend([(211,140,z-(140 if k==0 else 144)),(211,404,z),
                      (211,477,z),(323,477,z)])
        else:
            p.extend([(323,400,z-144),(323,140,z),(323,51,z)])
            if k<5:p.append((211,51,z))
    p.extend([(323,0,934),(0,0,934)])
    return [(x+a*sign,y+b,z) for a,b,z in p]


def alumni_walk(s):
    x,y,*_=s.cores['admin']
    return [(x+a,y+b,z) for a,b,z in (
        (0,1490,5),(-237,1490,6),(-237,1640,6),(-192,1640,6),(-192,1870,6),(-192,1882,12),(-192,2152,180),
        (-192,2193,180),(-68,2193,180),(-68,2136,193),(-68,1916,310),(-68,1765,310),
        (-68,940,310),(0,940,310),(0,0,310))]


def clinic_walk(s,sign=1):
    x,y,*_=s.cores['hospital']
    # East starts outside the side entrance. A real shutter now separates
    # the landing from the ground-floor treatment corridor. The west
    # flight can still be entered directly from the corridor.
    return [(x+a*sign,y+b,z) for a,b,z in (
    (1319 if sign==1 else 756,0,5 if sign==1 else 6),(946,0,6),(946,140,0),(946,165,14),(946,429,154),
    (946,510,154),(1090,510,154),(1090,428,166),(1090,168,310),
    (1090,70,310),(946,70,310),(946,168,322),(946,428,466),
    (946,520,466),(750,520,466),(750,324,466))]


def lab_walk(s,sign=1):
    def p(x,y,z):
        return (x if sign>0 else 1600-x,y if sign>0 else -5888-y,z)
    a=[p(800,-2944,310),p(758,-3160,310),p(765,-3237,310)]
    for z in (310,466,622,778):
        a.extend([p(1030,-3237,z),p(1030,-3388,z),p(956,-3388,z+12),p(644,-3388,z+156),p(568,-3388,z+156),p(568,-3244,z+156)])
    if sign>0:a.extend([(757,-3237,934),(1018,-3237,934),(1018,-3378,934)])
    else:a.extend([(811,-2653,934),(782,-2944,934),(758,-3205,934),(762,-3237,934),(1050,-3237,934),(1050,-3378,934)])
    return [*a,s.reserve_box['stand']]


def rooms(s):
    x,y,*_=s.cores['hospital']
    for z in (154,310,466):
        for d in (1,-1):
            for u in (range(-560,561,280) if z==154 else range(-580,581,232)):
                a=u+(20 if z==154 else 0)
                v=(84 if z==154 else 324)
                q=((-109 if d==1 else 269) if z==154 else (172 if d==1 else 476))
                yield [(x+a,y+v,z),(x+a,y+q,z)]


def compiled(s,bsp):
    names={e['targetname']:e for items in bsp.entities.values()
           for e in items if e.get('targetname','').startswith('xd_reserve_')}
    t=names['xd_reserve_kit']
    assert t['classname']=='point_template' and int(t['spawnflags'])==2
    for j,name in enumerate(s.reserve_box['items']):
        k=t['Template%02d'%(j+1)]
        assert names[k]['classname']=='weapon_'+name+'_spawn'
        assert int(names[k]['count'])==1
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
    for n in (1,10,11):
        file=folder/('xd_signal%d.pkl'%n)
        s=pickle.loads(file.read_bytes())
        bsp=tc.BSP(file.with_suffix('.bsp'))
        if n!=1:compiled(s,bsp)
        graph=scenario.Graph(scenario.nav(s))
        def audit(path,kind):
            start,end=path[0],path[-1]
            i,e,_=graph.snap(start)
            j,d,_=graph.snap(end)
            assert max(d,e)<6,(n,start,end,d,e)
            legs=graph.join([i,j,i])
            assert all(legs)
            for leg in (path,path[::-1]):
                r=tc.check_course(s,leg,bsp=bsp,step=1)
                assert not r['segments'],(n,kind,r)
                totals['hull_points']+=r['samples']
                totals[kind]+=1
        if n==1:
            from xdu.floor_tools import Frame
            f=Frame(s,'admin')
            for side in (-1,1):audit(office_walk(s,side),'office_stairs')
            assert len(s.admin_rooms)==38
            for name,u,d,z in s.admin_rooms:
                audit([f.at(u,0,z),f.at(u,-165*d,z)],'office_doors')
            p=alumni_walk(s)
            audit(p,'alumni_gallery')
            audit(p[:9]+[f.at(69,2193,180),f.at(69,1541,180),f.at(-72,1541,180),
                         f.at(-72,955,180)],'alumni_salon')
            continue
        for side in (-1,1):
            path=(clinic_walk if n==11 else lab_walk)(s,side)
            if n==11:
                path.extend([(24,5724,466),s.reserve_box['stand']])
            audit(path,'stair_routes')
        if n==11:
            beds=[p for p in s.props if p['_group']=='hospital' and p['kind']=='bed' and p['origin'][2]>=310]
            assert len(beds)==64 and set(p['origin'][2] for p in beds)=={310,466}
            for path in rooms(s):audit(path,'doors')
            assert len(list(rooms(s)))==34
            x,y,*_=s.cores['hospital']
            for o in s.boxes:
                if o.group!='hospital' or 'xdu/lv_stair' not in o.mats:continue
                l,b,z,r,t,h=o.b
                if t-y<=520 and b-y>=130 and z>=310:
                    assert min(abs(l-x),abs(r-x))>=1185,o.b
            totals['beds']+=len(beds)
        totals['cabinets']+=1
    return dict(totals)


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('folder',type=Path,nargs='?',default=ROOT/'build/trial94')
    print(check(ap.parse_args().folder))

