"""Consolidate the long service road without omitting walkable cells.

Packing from one corner repeatedly slices a diagonal path at the shoulder.
Find the wider part of the connected pavement first, reserve maximal legal
rectangles along it and use the normal packing on both sides. The result
still uses the 16-HU raster, the normal 320-HU maximum and the true ports.
The ordering matters on this chapter: the engine transmits a main path.
"""
import numpy as np
from navmesh import CELL, MAX_SIDE, _cover

def spine(mask,start,end,weight):
    from scipy.ndimage import label,distance_transform_cdt
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import dijkstra
    a,n=label(mask)
    k=a[start]
    assert k and k==a[end],(start,end,k,a[end])
    active=a==k
    y,x=np.nonzero(active)
    ids=np.full(mask.shape,-1,'int32');ids[y,x]=np.arange(len(y))
    left,right=[],[]
    for di,dj in ((1,0),(0,1)):
        h,w=active.shape
        i=ids[:h-di,:w-dj];j=ids[di:,dj:]
        hit=(i!=-1)&(j!=-1)
        left.append(i[hit]);right.append(j[hit])
    u=np.concatenate(left);v=np.concatenate(right)
    clearance=distance_transform_cdt(active,metric='taxicab')[y,x].astype(float)
    cost=1+weight/(clearance**2)
    graph=csr_matrix(((cost[u]+cost[v]),(u,v)),(len(y),len(y)))
    d,pred=dijkstra(graph,directed=False,indices=ids[start],return_predecessors=True)
    path=[];cur=ids[end]
    while cur>=0:
        path.append((int(x[cur]),int(y[cur])))
        cur=pred[cur]
    return path[::-1]

def cover_spine(mask,path,limit=20):
    # Partition on whole grid cells. A run consists of an unbroken strip
    # of fully navigable floor. Its last grid cell touches the next one.
    h,w=mask.shape
    rects=[]
    at=0
    while at<len(path):
        x,y=path[at];at+=1
        if not mask[y,x]:continue
        l=x;b=y;r=x+1;t=y+1
        while at<len(path):
            x,y=path[at]
            L=min(l,x);R=max(r,x+1);B=min(b,y);T=max(t,y+1)
            if R-L>limit or T-B>limit or not mask[B:T,L:R].all():break
            at+=1
            l,b,r,t=L,B,R,T
        rects.append([l,b,r,t]);mask[b:t,l:r]=False
    return rects

def widen(rects,mask,limit):
    h,w=mask.shape
    for _ in range(limit):
        cnt=0
        for row in rects:
            l,b,r,t=row
            if r-l<limit and l and mask[b:t,l-1].all():
                l-=1;mask[b:t,l]=False;cnt+=1
            if r-l<limit and r<w and mask[b:t,r].all():
                mask[b:t,r]=False;r+=1;cnt+=1
            if t-b<limit and b and mask[b-1,l:r].all():
                b-=1;mask[b,l:r]=False;cnt+=1
            if t-b<limit and t<h and mask[t,l:r].all():
                mask[t,l:r]=False;t+=1;cnt+=1
            row[:]=l,b,r,t
        if not cnt:break
    return rects

def rectangles(ground,start,end):
    # This chapter has no stairs, underpasses or moving platforms. At most
    # seven units separate two adjoining patches of asphalt or pavement.
    mask=ground.free.copy()
    assert ground.ht.max()<=7 and ground.ht.min()>=0
    limit=MAX_SIDE//CELL
    path=spine(mask,ground.coord(*start[:2]),ground.coord(*end[:2]),15)
    rows=widen(cover_spine(mask,path,limit),mask,limit)
    assert len(rows)<420, ('Walkway segmentation',len(rows))
    for l,b,r,t in rows:
        yield (ground.x+l*CELL,ground.y+b*CELL,ground.x+r*CELL,ground.y+t*CELL)
    # Prove the reserved rectangles are disjoint and contain no blocked cell.
    covered=mask.copy()
    for l,b,r,t in rows:
        cell=covered[b:t,l:r]
        assert not np.any(cell) and cell.size
        cell[:]=True
    assert np.array_equal(covered,ground.free)
    use=np.packbits(mask,axis=1,bitorder='little')
    yield from _cover([int.from_bytes(a,'little')for a in use],ground.x,ground.y)

