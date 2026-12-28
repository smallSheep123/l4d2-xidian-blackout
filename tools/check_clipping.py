"""Walk the BSP at previously exposed walls. See wall_paths.json for the eye-level traces.

The folded doors, library boards, piers and curved returns should stop
movement before the visible face. The other walks must stay clear.
"""
from collections import Counter
from math import pi,ceil,dist,sin,cos,hypot
from pathlib import Path
import argparse,json,pickle,sys

import numpy as np
from shapely import Polygon,Point

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from xdu import chapters, transition_check as tc
from xdu.sector import SITE_ORIGINS
import check_signs


def walk(scene,a,b):
    x,y,z=a
    last=None
    eyes=[]
    for u,v in np.linspace(a[:2],b[:2],ceil(dist(a[:2],b[:2]))+1):
        last,reason,solid=scene.foot(u,v,z,last)
        if last is None:
            return eyes,(u,v,reason,solid)
        eyes.append((u,v,last+64))
    return eyes,None


def crossing(world,path,name):
    # Intersect the actual printed part of each wall rather than the box
    # surrounding the face. Brushing the edge is not a crossing.
    lo,hi=path.min(axis=0)-.01,path.max(axis=0)+.01
    for j in np.flatnonzero(((world.low<=hi)&(world.high>=lo)).all(axis=1)):
        p,m=world.faces[j]
        if world.tex[m][0]!='xdu/'+name:continue
        axis=np.argmin(world.high[j]-world.low[j])
        if axis==2 or world.high[j,axis]-world.low[j,axis]>.01:continue
        d=path[:,axis]-p[0,axis]
        if d.min()>-.01 or d.max()<.01:continue
        k=np.flatnonzero((d[1:]*d[:-1]<=0)&(abs(d[1:]-d[:-1])>1e-5))
        if not len(k):continue
        i=k[0]
        v=path[i]+(path[i+1]-path[i])*d[i]/(d[i]-d[i+1])
        uv=[1-axis,2]
        if not Polygon(p[:,uv]).covers(Point(*v[uv])):continue
        if world.covered(j,v.reshape(1,3)).all():return True
    return False


def guards(n):
    if n==1:
        for y in (-1546,-416):
            yield 'admin',(2620,y-62,5),(2620,y+63),46
    if n==8:
        for y in (1890,2590):
            yield 'rotunda',(794,2240,5),(794,y),334
    if n==10:
        for y in (-3522,-2440):
            yield 'east_return',(4330,y-62,5),(4330,y+63),46
        yield 'door-S',(1372,-4157,6),(1372,-4340),None
        yield 'door-N',(1372,-4157,6),(1372,-3970),None
    if n==14:
        yield 'cafeteria-E',(1878,1733,0),(1790,1733),59
        yield 'cafeteria-W',(-579,1733,0),(-490,1733),59
        for x,j,r in ((1566,1,237),(-302,-1,202)):
            for k in range(8):
                angle=(k+.5)*pi/16
                dx,dy=j*cos(angle),-sin(angle)
                def pt(rad):return (x+rad*dx,1618+rad*dy)
                yield 'glazing',( *pt(r+43),0),pt(r-5),43+r*(1-cos(pi/32))-16*(abs(dx)+abs(dy))


def verify(folder):
    data=json.loads(Path(__file__).with_name('wall_paths.json').read_text('utf8'))
    assert len(data)==177
    counts=Counter()
    # Retain every original survey ray. A merged cut translates both
    # endpoints by the same vector, without changing the expected clearance.
    def local(sector,point):
        dx,dy=(v-u for v,u in zip(SITE_ORIGINS[sector],s.campus_origin))
        return (point[0]+dx,point[1]+dy,*point[2:])
    sectors={r[0] for r in data}|{1,8,10,14}
    for ch in chapters.CHAPTERS:
        if sectors.isdisjoint(ch.sectors):continue
        n=ch.index
        p=folder/'trial94'/f'xd_signal{n}.bsp'
        s=pickle.loads(p.with_suffix('.pkl').read_bytes())
        w=tc._Walking(s,tc.BSP(p),[])
        art=folder/'artwork'
        visual=check_signs.World(p.read_bytes(),art if art.exists() else ROOT/'build/artwork')
        for i,key,mat,a,b in data:
            if i not in ch.sectors:continue
            eyes,hit=walk(w,local(i,a),local(i,b))
            assert hit is None,(i,key,a,b,hit)
            assert not crossing(visual,np.asarray(eyes),mat),(i,key,mat,a,b)
            counts['clear']+=1
            counts['eyes']+=len(eyes)
        for i,name,a,b,target in ((i,*row) for i in ch.sectors for row in guards(i)):
            a,b=local(i,a),local(i,b)
            eyes,hit=walk(w,a,b)
            good=len(eyes)>1 and hit and hit[3] is not None
            if good and target is not None:good=abs(dist(a[:2],hit[:2])-target)<3
            if not good:
                print(n,name,a,b,'distance',len(eyes),'expected',target,'hit',hit)
                counts['failure']+=1
            else:counts['blocked']+=1
    print('Surface and wall checks',dict(counts))
    assert counts['clear']==len(data) and counts['blocked']==26 and not counts['failure']


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--build',type=Path,default=ROOT/'build')
    build=ap.parse_args().build
    verify(build)
    import check_walk_surfaces
    check_walk_surfaces.verify(build)
