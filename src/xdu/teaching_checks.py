"""In-memory teaching district checks. Run in src with python -m xdu.teaching_checks.

Checks only this district and imported interiors. Road tests use static collision
boxes and leave out dynamic doors, the shared terrain and encounter objects.
No packages, save files or installed game directories are touched.
"""
import json
import math
from pathlib import Path
from unittest.mock import patch

import numpy as np
import navmesh
from source import collisions,decoration
from .world import campus,Atlas,xy
from .teaching_center import _fan


def fan():
    """Nesting of collision treads over every bearing to 1/16 degree."""
    mock=Atlas()
    _fan(mock,0,0,-1512,1512,-624)
    walls=collisions(mock)
    angles=np.linspace(1e-8,math.pi/2,1441)
    radii=[]
    for h in range(204,0,-12):
        r=np.maximum.reduce([np.minimum(q[3]/np.cos(angles),q[4]/np.sin(angles))
                             for q in walls if q[5]==h])
        radii.append(r)
    delta=np.diff(radii,axis=0)
    assert delta.min()>=24,'A doubled or inaccessible riser on the fan'
    gap=np.abs(np.array(radii)-np.arange(628,1493,54)[:,None])
    assert gap.max()<36,'A tread hull extends too far from its arc'
    print('D steps',len(walls),'minimum radial run',round(delta.min(),1),
          'max hull-to-radius offset',round(gap.max(),1))


def geometry(s):
    for key,tier,poly,material in s.surfaces:
        q=np.array(poly,dtype=float)
        n=np.cross(q[2]-q[0],q[1]-q[0])
        assert 3<=len(q)<=8 and np.linalg.norm(n)>1,(key,material,poly)
        n/=np.linalg.norm(n)
        assert np.max(abs((q-q[0])@n))<.002,(key,'warped',material)
        for i in range(len(q)):
            assert np.cross(q[i]-q[i-2],q[i-1]-q[i-2])@n>0,(key,'concave',material)
    solids=[o for o in s.boxes if not decoration(o) and o.tier!=-1]
    # No old ceiling, hidden brush, or restored light fitting in the eye
    # of the rotunda. The glass and its two-way grill start at Z852.
    x,y=xy(440,550)
    for o in s.boxes:
        if o.group!='lib':continue
        l,b,z,r,t,h=o.b
        if h<=135 or z>=852:continue
        d=math.hypot(max(l-x,x-r,0),max(b-y,y-t,0))
        assert d>=320,('library skylight obstruction',o.b)
    for group,tier,poly,material in s.surfaces:
        if group!='lib':continue
        if max(z for _,_,z in poly)<=135 or min(z for _,_,z in poly)>=852:continue
        assert min(math.hypot(u-x,v-y) for u,v,z in poly)>=320,('library skylight panel',poly)
    A=np.array([o.b for o in solids])
    for i,o in enumerate(solids):
        if getattr(o,'legacy',False):continue
        l,b,z,r,t,h=o.b
        if h<=8:continue
        ids=np.where((A[:,0]<r)&(A[:,1]<t)&(A[:,2]<h)&
                     (A[:,3]>l)&(A[:,4]>b)&(A[:,5]>max(z,8)))[0]
        assert len(ids)==1,(o.group,o.b,[solids[j].b for j in ids if i!=j])


def routes(s,walls):
    A=np.array(walls).T
    def clear(x,y,z,margin,name):
        l,b,Z,r,t,h=A
        bad=(l<x+margin)&(b<y+margin)&(Z<z+78)&(r>x-margin)&(t>y-margin)&(h>z+17)
        assert not bad.any(),(name,x/48,y/48,z,A[:,bad].T[:3])
    for e in s.entrances:
        clear(e.x,e.y,0,49,e.name)
        a=math.radians(e.yaw)
        z=0
        for d in range(0,241,8):
            x=e.x+d*math.cos(a)
            y=e.y+d*math.sin(a)
            if e.key in ('d','de_walk','ef_walk'):
                l,b,Z,r,t,h=A
                mask=(l<x+16)&(b<y+16)&(Z<=z+16)&(r>x-16)&(t>y-16)&(h<=z+16)
                new_z=np.max(h[mask],initial=0)
                assert abs(new_z-z)<=16,(e.name,d)
                z=new_z
            clear(x,y,z,17,e.name)
    for k,g in s.original_goals.values():
        for f in ('pos','second'):clear(*g[f],17,g['code'])
    for name,x,y,_,*z in s.points:clear(x,y,z[0] if z else 0,18,name)
    # A continuous centreline with 53 HU clearance on both sides.
    def segment(name,u,v,U,V):
        n=math.ceil(math.hypot(u-U,v-V)*48/12)+1
        for i in range(n+1):
            clear(*xy(u+(U-u)*i/n,v+(V-v)*i/n),0,53,name)
    archive=Path(__file__).resolve().parents[1]/'survey.json'
    ways=[q for q in json.loads(archive.read_text('utf8'))['objects']
          if q['tags'].get('highway') and any(129<=u<=929 and 512<=v<=820 for u,v in q['poly'])]
    for q in ways:
        for p,Q in zip(q['poly'],q['poly'][1:]):segment(q['id'],*p,*Q)
    for path in ((253.5,669,253.5,587),(348,587,348,551),(348,551,394,551),
                 (394,551,426,551),(426,551,460,550),(615.9,670,615.9,592),(738,675,738,816),
                 (536.5,620,536.5,674),(842,676,842,593),
                 (140,647,252,647),(198,620,198,670),(232,586,232,647),
                 (184,607,275,607),(337,608,417,608),(306,585,306,670),(386,586,386,650),
                 (348,649,464,649),(405,626,405,672),(501.5,624,501.5,673),
                 (534,642.5,596,642.5),(665,591,665,678),(610,652,713,652),
                 (749,654,915,654),(806,538,920,538),(854,519,854,592),
                 (852,729,852,766),(862,753,836,753),(840,734,840,820),
                 (759,805,820,805),(760,773,786,773),(857.5,607,857.5,641),
                 (758,744,799,744),(769.3,744,769.3,773),(796.45,744,796.45,770),
                 (776.4375,728,776.4375,744),(799.04,728,799.04,744),(821.9,800,860,800),
                 (427,572,458,572),(394,517,394,588),(721,772,626,772)):
        segment(path,*path)
    # These turns follow the actual E passage centres. The existing door at
    # either end of the E core has only 140 HU of clear width.
    halls=[(466.5,607.75),(505,607.75),(508,608.5),(562,608.5),(572,609.25),
           (588,609.25),(592,609.75),(614.5,609.75),(626,611),(701,611),(815,612.5)]
    for p,q in zip(halls,halls[1:]):segment('E through hall',*p,*q)
    # Check the entire uninterrupted prism, including nonphysical trim and
    # signs, not just a centre ray. The portal lights are above this test.
    for title,l,b,r,t in [('E / D–F',596.25,515,602.75,674),('E / D',532.75,545,537.75,672)]:
        for o in s.boxes:
            a,q,z,A,Q,h=o.b
            if o.tier==-1 or z>=170 or h<=10:continue
            assert a>=r*48 or A<=l*48 or q>=t*48 or Q<=b*48,(title,o.group,o.b,o.mats)
        for p in s.props:
            x,y,z=p['origin']
            assert not (l*48<x<r*48 and b*48<y<t*48 and z<170),(title,p)
        print(title,'clear rectangle',round((r-l)*48),'HU wide, 170 HU above grade')
    print('road ways',len(ways),'entrances',len(s.entrances),'views',len(s.points),
          'imported goals',len(s.original_goals))


def nav(s,walls):
    scenarios=[
        (453,577,820,730,(535,672),('d','de_walk','ef_walk','f','e')),
        (121,580,468,690,(232,621),('a','b','c','teaching_west_walks')),
        (310,512,470,590,(438,550),('lib',)),
        (730,505,948,697,(842,605),('admin','g')),
        (602,703,888,836,(738,752),('xy1','xy2','eng_train'))]
    data={}
    for u,v,U,V,start,groups in scenarios:
        l,b,r,t=(*xy(u,v),*xy(U,V))
        positions={e.name:(e.x,e.y) for e in s.entrances if e.key in groups}
        positions.update({p[0]:(*p[1:3],p[4] if len(p)>4 else 0) for p in s.points
                          if l<p[1]<r and b<p[2]<t})
        upper=[f for f in s.upper if f['_group'] in groups]
        boxes=[p for p in walls if p[0]<r and p[3]>l and p[1]<t and p[4]>b]
        with patch.object(Path,'write_bytes',lambda path,q:data.update({path:q})), \
             patch.object(Path,'read_bytes',lambda path:data[path]):
            report=navmesh.generate('memory.nav',100,(l,b,r,t),boxes,xy(*start),
                                    list(positions.values()),upper=upper)
        assert report['all_goals_reachable'],[n for n,g in zip(positions,report['goals'])
                                              if not g['reachable']]
        assert all(report['upper_stair_ends_connected']),groups
        assert all(report['upper_stair_clearance']),groups
        print('NAV',groups,len(positions),'targets',report['areas'],'areas')


if __name__=='__main__':
    scene=campus(('teaching',))
    walls=collisions(scene)
    fan()
    geometry(scene)
    routes(scene,walls)
    nav(scene,walls)
