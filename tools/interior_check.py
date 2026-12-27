"""Read-only scene audit: supported floors, internal obstructions and long gaps.

Units are Source HU. 'core' counts *centres* of open areas with at least a
128 HU radius, not the total area of all connected rooms, nor NAV coverage.
Sampling is intentionally conservative around glass, railings and wall art.
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import campus
from source import decoration

STEP = 16
OMIT = set('pine cherry grass bush tree hedge256 screen256 wire512 razorwire car '
           'curb128 lamp board rock truss256 truss320 fanblade fanmotor'.split())
RADII = {'chair':17, 'workdesk':40, 'bed':40, 'sofa':42, 'stands':54,
         'folding':36, 'bench':32, 'piano':40, 'cart':26, 'kitchen':30}


def clearance(mask):
    """Euclidean distance to the nearest occupied sample, including outside."""
    mask=np.pad(mask,1)
    r,c=mask.shape
    rows=np.arange(r,dtype=np.int32)[:,None]
    cols=np.arange(c,dtype=np.int32)
    prev=np.maximum.accumulate(np.where(mask,-1,rows),axis=0)
    after=np.minimum.accumulate(np.where(mask,r,rows)[::-1],axis=0)[::-1]
    vertical=np.minimum(rows-prev,after-rows)**2
    lateral=(cols[None,:]-cols[:,None])**2
    squared=(vertical[:,None,:]+lateral[None,:,:]).min(axis=2)
    return np.sqrt(squared[1:-1,1:-1])*STEP


def assess(scene, building):
    key, x, y, w, d = building
    l, b, r, t = x-w//2, y-d//2, x+w//2, y+d//2
    bounds = defaultdict(list)
    bounds[6].append((l,b,r,t))
    for level in scene.upper:
        a,c,e,f = level['bounds']
        if l < (a+e)/2 < r and b < (c+f)/2 < t and min(e-a,f-c)>180:
            bounds[level['z']].append((max(a,l),max(c,b),min(e,r),min(f,t)))
    boxes = [o for o in scene.boxes if o.b[0]<r and o.b[1]<t and o.b[3]>l and o.b[4]>b
             and 'tools/toolstrigger' not in o.mats]
    props = [(o['kind'], *o['origin']) for o in scene.props if o['kind'] not in OMIT
             and l<o['origin'][0]<r and b<o['origin'][1]<t]
    targets = [(u,v,p[0] if p else 6) for _,u,v,*p in scene.waypoints]
    targets += [p for stage in scene.route for goal in stage['goals']
                for p in (goal['pos'],goal['second'])]
    xs,ys = np.arange(l+STEP//2,r,STEP),np.arange(b+STEP//2,t,STEP)
    U,V = np.meshgrid(xs,ys)
    def rect(a,c,e,f):
        return np.s_[ys.searchsorted(c):ys.searchsorted(f),xs.searchsorted(a):xs.searchsorted(e)]
    for number,(z,spans) in enumerate(sorted(bounds.items()),1):
        extent = np.zeros(U.shape,bool)
        floor, solid, detail, keep = (extent.copy() for _ in range(4))
        for span in spans:
            extent[rect(*span)] = True
        for o in boxes:
            a,c,z0,e,f,z1 = o.b
            if z-2<=z1<=z+2 and z1>z0:
                floor[rect(a,c,e,f)] = True
            if z1<=z+12 or z0>=z+105:
                continue
            if z1>z+18 and z0<z+74 and not decoration(o):
                solid[rect(a-8,c-8,e+8,f+8)] = True
            detail[rect(a-8,c-8,e+8,f+8)] = True
        floor &= extent
        models = Counter()
        for kind,u,v,pz in props:
            if not z-2<=pz<z+145 or not any(a<=u<=e and c<=v<=f for a,c,e,f in spans):
                continue
            models[kind]+=1
            rad = RADII.get(kind,12)
            detail[rect(u-rad,v-rad,u+rad,v+rad)] = True
        for u,v,pz in targets:
            if abs(z-pz)<100:
                keep[rect(u-150,v-150,u+150,v+150)]=True
        # Do not suggest a prop in the middle of a cross hall or stair landing.
        keep |= (abs(U-x)<165) | (abs(V-y)<120)
        for level in scene.upper:
            if abs(level['z']-z)>220:
                continue
            for u,v,dx,dy,width,n,run,_ in level['stairs']:
                X,Y = u+dx*n*run,v+dy*n*run
                pad=width/2+80
                keep[rect(min(u,X)-pad,min(v,Y)-pad,max(u,X)+pad,max(v,Y)+pad)] = True
        dist = clearance(floor & ~detail)
        cells = int(floor.sum())
        if not cells:
            continue
        spots=[]
        score = np.where(keep,0,dist)
        for i in range(3):
            j,k=np.unravel_index(score.argmax(),score.shape)
            if score[j,k]<96:break
            u,v=int(xs[k]),int(ys[j])
            spots.append([u,v,int(score[j,k])])
            score[rect(u-360,v-360,u+360,v+360)] = 0
        yield dict(key=key,level=number,z=z,area_hu2=cells*STEP**2,
                   open_percent=round(100*int((floor & ~solid).sum())/cells,1),
                   core_hu2=int((dist>=128).sum())*STEP**2,
                   max_radius=int(dist.max()),props=sum(models.values()),
                   kinds=dict(models),spots=spots)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('keys',nargs='*',help='optional scene building keys')
    cli.add_argument('--json',action='store_true',help='include prop breakdown and coordinates')
    args=cli.parse_args()
    s=campus.make(0)
    rows=[row for block in s.buildings if not args.keys or block[0] in args.keys for row in assess(s,block)]
    if args.json:
        print(json.dumps(rows,ensure_ascii=False,indent=2))
    else:
        print('block      F  base  floor(kHU²) open%  core(kHU²) maxR props   spot centres (x,y,R)')
        for row in rows:
            print('{key:10} {level} {z:5} {a:9} {open_percent:7} {c:10} {max_radius:5} {props:5}  {spots}'.format(
                **row,a=row['area_hu2']//1000,c=row['core_hu2']//1000))
