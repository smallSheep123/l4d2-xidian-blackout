"""Geometry checks on the uncut campus. No path-blocking events are active.

PYTHONPATH=src python -m xdu.audit build/campus-audit.json
"""
from pathlib import Path
import math,json,sys
from collections import Counter
import numpy as np
import shapely as geo
from shapely import LineString,Point,box
from source import collision_brush,quad_slices
import navmesh
from .plan import SCALE,METERS,conflicts,groundshape,obstacles
from .world import xy,uv
from .routes_public import TRIPS

def surface_map(s):
    # The deck raster uses the original convex collision primitives directly.
    # Upper floors only need raised geometry or faces which reach their feet.
    high=[v for o in s.boxes if o.tier!=-1 and collision_brush(o) and o.b[5]>98
          for v in quad_slices(o)]
    def take(d):
        return {k:d[k] for k in ('rects','elevations','retained_ground','grade','joints','ends','floors','ids','all_links','ground','reachable','links','root')}
    return navmesh.generate(None,0,(-900,-12308,49230,49116),high,xy(969,611),[],
        upper=s.upper,terrain=s,inspect=take)

class Access:
    def __init__(self,q):
        self.q=q
        grid=q['grade']
        self.grid=grid
        self.ar=np.array(q['rects'])
        self.z=np.array(q['elevations'])
        self.ground=q['retained_ground']
        self.ids=q['ids']
        self.zmin=self.z.min(1);self.zmax=self.z.max(1)
        self.groundmask=np.zeros_like(grid.free)
        for rect in q['rects'][:self.ground]:
            self.groundmask[grid.rect(*rect)]=True
        self.deckmask=np.zeros_like(grid.free)
        for rect,val in zip(q['rects'][self.ground:],q['elevations'][self.ground:]):
            if 132<=min(val)<=206:self.deckmask[grid.rect(*rect)]=True

    def find(self,x,y,z=None):
        b=self.ar if z is not None else self.ar[:self.ground]
        ds=(np.maximum(b[:,0]-x,0)**2+np.maximum(x-b[:,2],0)**2+
            np.maximum(b[:,1]-y,0)**2+np.maximum(y-b[:,3],0)**2)
        if z is not None:
            ds=ds+np.maximum(self.zmin-z,0)**2+np.maximum(z-self.zmax,0)**2
        i=ds.argmin()
        return int(i),round(math.sqrt(ds[i]),2)

    def trace(self,pts,allowed=0,deck=False):
        lost=[]
        grid=self.grid
        step=8/48
        for (x,y),(u,v) in zip(pts,pts[1:]):
            n=max(1,math.ceil(math.hypot(x-u,y-v)/step))
            for i in range(n+1):
                a=x+(u-x)*i/n;b=y+(v-y)*i/n
                j,k=grid.coord(a*48,b*48)
                here=np.s_[max(0,j-allowed):j+allowed+1,max(0,k-allowed):k+allowed+1]
                if not self.groundmask[here].any() and not (deck and self.deckmask[here].any()):lost.append((round(a,2),round(b,2)))
        return lost

def public(s,q):
    walk=Access(q)
    p=s.plan
    # These lanes must remain physically traversable, not just joined by
    # a long detour. Include the southern and northern approaches to E.
    lines={
        'E_DF':[(599.5,517),(599.5,672)],
        'E_axis':[(535.5,547),(535.5,669)],
        'B_west':[(253.5,617),(253.5,598)],
        'new_market':[(466.85,900),(505.15,900)],
        'old_market':[(554.85,902.5),(593.15,902.5)],
        'east_ramp':[(941.5,439),(941.5,421),(947.5,421),(947.5,349.5),(911,349.5),(911,380)],
        'sunken_N':[(535,553),(535,514),(535,467)],
        'sunken_E':[(499,514),(535,514),(572,514)]}
    clearances={}
    for key,pts in lines.items():
        bad=walk.trace(pts,0,key=='east_ramp')
        clearances[key]=dict(length_hu=round(LineString(pts).length*48),missed=len(bad),at=bad[:2])
    itineraries={}
    for code,(title,reference,pts) in TRIPS.items():
        line=LineString(pts)
        distance=line.length*METERS
        mismatch=walk.trace(pts,1,code in ('Wgym','LG'))
        itineraries[code]=dict(name=title,control=pts,reference_m=reference,
            projected_m=round(distance,2),hu=round(line.length*SCALE),relative_percent=round(100*(distance/reference-1),2),
            off_path_m=round(line.difference(p.walkable).length*METERS,2),missed=len(mismatch),first=mismatch[:2])
    errors=[]
    report={k:{} for k in ['entrances','observations','rooms','levels','stairs']}
    for e in s.entrances:
        i,d=walk.find(e.x,e.y)
        report['entrances'][(e.name,e.x,e.y)]=d
        if d>16:errors.append((e.name,e.x,e.y,d))
    moving=[]
    for title,x,y,yaw,*z in s.points:
        i,d=walk.find(x,y,*z[:1])
        if '轿厢' in title:moving.append(title);continue
        report['observations'][(title,x,y)]=d
        if d>22:errors.append((title,x,y,d))
    for code,(key,g) in s.original_goals.items():
        i,d=walk.find(*g['pos'])
        report['rooms'][code]=d
        if d>16:errors.append((code,*g['pos'],d))
    for i,r in enumerate(q['floors']):
        count=sum(j in walk.ids for j in r)
        f=s.upper[i]
        report['levels'][i]=count
        if count==0:errors.append((f['_group'],f['z'],i,0))
    for a,b,f in q['ends']:
        ok=a in walk.ids and b in walk.ids
        report['stairs'][a]=ok
        if not ok:errors.append(('stairs',a,b,f))
    conflicts_found=conflicts(s,p,1.04)
    return dict(routes=itineraries,lines=clearances,roads=len(p.ways),road_obstructions=conflicts_found,
        loops=len(p.belts),trees=sum(row['kind'] in ('tree','cherry','pine') for row in s.props),
        errors=errors,moving=moving,upper_joins=q['joints'],reached_nav=len(q['rects']),
        tests={k:len(rows) for k,rows in report.items()},
        largest_offset={k:max(rows.values()) for k,rows in report.items() if k in ('rooms','entrances','observations')})

if __name__=='__main__':
    from .outdoors import atlas
    scene=atlas()
    results=public(scene,surface_map(scene))
    Path(sys.argv[1] if len(sys.argv)>1 else 'build/campus-audit.json').write_text(json.dumps(results,ensure_ascii=False,indent=1),'utf8')
    for trip in results.pop('routes').values():
        print(trip['name'],trip['projected_m'],trip['relative_percent'],trip['missed'],trip['first'])
    print(results)
    if results['road_obstructions'] or results['errors'] or any(c['missed'] for c in results['lines'].values()):sys.exit(1)

