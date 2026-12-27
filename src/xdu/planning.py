"""Compute routes from full campus or per-sector NAV, never Euclidean hops."""
from .chapters import chapter,CHAPTERS
from .world import xy,uv
from collections import Counter
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
from shapely import LineString
import numpy as np
from math import dist,hypot,ceil
from navmesh import _offset

def full(s):
    import navmesh
    from source import quad_slices,collision_brush
    boxes=[b for o in s.boxes if o.tier!=-1 and o.b[5]>98 and collision_brush(o) for b in quad_slices(o)]
    return navmesh.generate(None,0,(-900,-12308,49230,49116),boxes,xy(969,611),[],
        upper=s.upper,terrain=s,inspect=keep)

def keep(d):
    return {key:d[key] for key in 'rects elevations links root retained_ground'.split()}

class Graph:
    def __init__(self,q):
        self.q=q
        a=self.a=np.asarray(q['rects'],dtype=float)
        z=self.z=np.asarray(q['elevations'],dtype=float)
        self.ground=g=q['retained_ground']
        self.center=C=np.column_stack((.5*(a[:,:2]+a[:,2:]),z.mean(1)))
        self.trees=(cKDTree(C[:g,:2]),cKDTree(C))
        edges=np.array([(i,j) for i,groups in enumerate(q['links']) for group in groups for j in group],dtype='int32')
        w=np.linalg.norm(C[edges[:,0]]-C[edges[:,1]],axis=1)
        self.edges=edges
        self.cost=w
        self.graph=csr_matrix((w,(edges[:,0],edges[:,1])),shape=(len(C),len(C)))
    def snap(self,pt):
        tree=self.trees[len(pt)-2]
        near,idx=tree.query(pt)
        row=tree.query_ball_point(pt,near+289)
        a=self.a[row];z=self.z[row]
        U=np.clip(pt[:2],a[:,:2],a[:,2:])
        u,v=((U-a[:,:2])/(a[:,2:]-a[:,:2])).T
        h=z[:,0]+u*(z[:,2]-z[:,0])+v*(z[:,3]-z[:,0])
        ds=((U-pt[:2])**2).sum(1)
        if len(pt)==3:ds+=(h-pt[2])**2
        i=np.argmin(ds)
        return row[i],float(ds[i]**.5),tuple(round(float(k),2) for k in (*U[i],h[i]))
    def join(self,ids,graph=None):
        graph=self.graph if graph is None else graph
        legs=[]
        for i,j in zip(ids,ids[1:]):
            D,P=dijkstra(graph,directed=True,indices=i,return_predecessors=True)
            if D[j]==float('inf'):raise ValueError(('No path',i,j))
            path=[j];idx=j
            while idx!=i:
                idx=int(P[idx]);path.append(idx)
            legs.append(path[::-1])
        return legs
    def portal(self,i,j):
        a=self.a[i];b=self.a[j]
        l,v=np.maximum(a[:2],b[:2]);r,t=np.minimum(a[2:],b[2:])
        assert l<=r and v<=t
        x=.5*(l+r);y=.5*(v+t)
        z=self.z[i]
        h=z[0]+(z[2]-z[0])*(x-a[0])/(a[2]-a[0])+(z[3]-z[0])*(y-a[1])/(a[3]-a[1])
        return round(float(x),3),round(float(y),3),round(float(h),3)
    def walk(self,pts):
        snapped=list(map(self.snap,pts))
        ids=[i for i,d,p in snapped]
        legs=self.join(ids)
        out=[snapped[0][2]];anchors=[0]
        for (i,d,goal),leg in zip(snapped[1:],legs):
            out.extend(self.portal(a,b) for a,b in zip(leg,leg[1:]))
            out.append(goal)
            anchors.append(len(out)-1)
        return out,anchors,legs,snapped
    def through(self,pts):
        ids=[self.snap(p)[0] for p in pts]
        legs=self.join(ids)
        return round(sum(dist(self.center[a],self.center[b]) for leg in legs for a,b in zip(leg,leg[1:])))

def trace(s,graph,ch):
    """Locate event and design controls and keep the portals between them."""
    controls=ch.controls(s)
    out,anchors,legs,nearby=graph.walk(controls)
    attacks=[i+int(ch.index!=1) for i,pt in enumerate(ch.route) if pt in ch.events]
    assert len(attacks)==len(ch.events),(ch.index,len(attacks),len(ch.events))
    route=LineString([p[:2] for p in out])
    spans=[round(sum(dist(out[i],out[i+1]) for i in range(x,y))) for x,y in zip(anchors,anchors[1:])]
    return dict(index=ch.index,control=controls,actual=[p for i,d,p in nearby],event_indices=attacks,
                offsets=[round(d,1) for i,d,p in nearby],anchors=anchors,walk=out,spans=spans,
                guide=sum(spans),bounds=route.bounds,initial=graph.through([controls[i] for i in [0,*attacks,len(controls)-1]]),
                shortcut=graph.through([controls[0],controls[-1]]))

def routes(s,q=None):
    graph=Graph(full(s) if q is None else q)
    return {ch.index:trace(s,graph,ch) for ch in CHAPTERS}

