"""Static, conservative NAV visibility for the Director.

A map leaf can contain a lobby, a gallery and the road on the other side
of a wire fence. Test area pairs independently from BSP visibility. Thin
wire and glass are transparent. Doors can open so are not static occluders.
"""
import numpy as np
from numba import njit
from scipy.spatial import cKDTree
from source import HIDE,SKY,collision_brush,quad_slices
from navmesh import _slabs,EYE,VIEW
import math

@njit(cache=True)
def _screen(left,right,near,far,low,high):
    p=max(near,left[2])
    q=min(far,right[0])
    if p>=q:return False
    mid=(p+q)*.5
    f0=(mid-left[2])/(right[2]-left[2])
    f1=(mid-left[0])/(right[0]-left[0])
    d0=right[1]-left[1]
    d1=right[3]-left[3]
    return (low<=left[1]+d0*(f0 if d0>=0 else f1) and
            high>=left[3]+d1*(f1 if d1>=0 else f0))

@njit(cache=True)
def _los(rects,swapped,eyes,pairs,walls,spots,offsets,above,below):
    result=np.ones(len(pairs),dtype=np.uint8)*2
    for k in range(len(pairs)):
        i=pairs[k,0];j=pairs[k,1]
        for s in range(above.shape[1]):
            if (above[i,s]&below[j,s]) or (below[i,s]&above[j,s]):
                result[k]=0;break
        if result[k]==0:continue
        a=rects[i];b=rects[j]
        x0=min(a[0],b[0]);x2=max(a[2],b[2])
        y0=min(a[1],b[1]);y2=max(a[3],b[3])
        p,q=(i,j) if a[0]<b[0] else (j,i)
        u,v=(i,j) if a[1]<b[1] else (j,i)
        lo=min(eyes[i],eyes[j]);hi=max(eyes[i],eyes[j])
        binid=spots[i]
        for m in range(offsets[binid],offsets[binid+1]):
            l,r,h,t,s,H=walls[m]
            if l>=x2 or t<=x0 or r>=y2 or s<=y0 or h>lo:continue
            if H>=hi and (_screen(rects[p],rects[q],l,t,r,s) or
                          _screen(swapped[u],swapped[v],r,s,l,t)):
                result[k]=0;break
            result[k]=1
    return result

@njit(cache=True)
def _serial(pairs,visible,n):
    counts=np.ones(n,dtype=np.int64)
    for k in range(len(pairs)):
        if visible[k]:
            counts[pairs[k,0]]+=1;counts[pairs[k,1]]+=1
    end=counts.cumsum()*5
    cursor=end-counts*5
    flat=np.empty(end[-1],dtype=np.uint8)
    for i in range(n):
        pos=cursor[i]
        for a in range(4):flat[pos+a]=(i>>(8*a))&255
        flat[pos+4]=2
        cursor[i]+=5
    for k in range(len(pairs)):
        if visible[k]:
            for side in range(2):
                i=pairs[k,side];j=pairs[k,1-side]
                pos=cursor[i]
                for a in range(4):flat[pos+a]=(j>>(8*a))&255
                flat[pos+4]=visible[k]
                cursor[i]+=5
    return flat,end

def _walls(s):
    for o in s.boxes:
        if o.owner or getattr(o,'base',False) or not collision_brush(o):continue
        if o.group in ('fence_line','garden_edge','grove','traffic','roadpaint','berm'):continue
        if getattr(o,'transparent',False) or getattr(o,'nav_skip',False):continue
        if o.b[5]<-125 or o.b[2]>1200 or o.b[5]-o.b[2]<25:continue
        if SKY in o.mats or any(k.startswith(('xdu/glazing','xdu/innerpane','xdu/scare_')) for k in o.mats):continue
        if hasattr(o,'quad'):
            # Do not approximate shallow wire as a full diagonal wall.
            if o.b[5]-o.b[2]<126:continue
            yield from quad_slices(o,32)
        else:yield o.b

def visibility(s,rects,elevations,upper):
    a=np.ascontiguousarray(rects,dtype=float)
    centers=.5*(a[:,:2]+a[:,2:])
    eyes=EYE+np.max(elevations,axis=1)
    slabs=list(_slabs(upper))
    for o in s.boxes:
        if getattr(o,'under',None)=='slab':
            l,b,z,r,t,h=o.b
            slabs.append((h,(l,b,r,t)))
    above=np.zeros((len(a),(len(slabs)+63)//64),dtype='uint64')
    below=np.zeros_like(above)
    lo=np.min(elevations,axis=1)
    for k,(z,(l,b,r,t)) in enumerate(slabs):
        inside=(l<=a[:,0])&(b<=a[:,1])&(r>=a[:,2])&(t>=a[:,3])
        bit=np.uint64(1<<(k%64))
        below[inside&(eyes<z),k//64]|=bit
        above[inside&(lo>=z),k//64]|=bit
    boxes=np.asarray(list(_walls(s)),dtype=np.float64).reshape(-1,6)
    # Store long, opaque walls first in each bin to prune obstructed pairs.
    boxes=boxes[np.argsort(-((boxes[:,3]-boxes[:,0])+(boxes[:,4]-boxes[:,1])))]
    bin_width=960
    cells,spots=np.unique(np.floor(centers/bin_width),axis=0,return_inverse=True)
    batches=[]
    offsets=[0]
    reach=VIEW+320
    for x,y in cells*bin_width:
        use=(boxes[:,0]<x+bin_width+reach)&(boxes[:,1]<y+bin_width+reach)&(boxes[:,3]>x-reach)&(boxes[:,4]>y-reach)
        batches.append(boxes[use])
        offsets.append(offsets[-1]+int(use.sum()))
    pairs=cKDTree(centers).query_pairs(VIEW,output_type='ndarray')
    flags=_los(a,np.ascontiguousarray(a[:,(1,0,3,2)]),eyes,pairs,
               np.concatenate(batches),spots.reshape(-1),np.asarray(offsets),above,below)
    raw,ends=_serial(pairs,flags,len(a))
    buf=memoryview(raw)
    return [buf[x:y] for x,y in zip(np.r_[0,ends[:-1]],ends)]

