"""Compare the compiled visual faces to the survivor's physical floor.

Trace the actual route in 4-HU increments at knee, chest and eye height.
The clear floor test includes opaque horizontal faces at least 27 HU wide.
Thin paint, floor tiles and offsets for alpha overlays have a 3-HU budget.
A separate check covers sidewalks away from the planned route.
"""
from pathlib import Path
import sys,pickle,math
import numpy as np
import shapely as sh
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'src'),str(root/'tools')]
from xdu import chapters
from xdu import transition_check as tc
from check_signs import World

def samples(s,bsp,path=None,step=4):
    r=s.course if path is None else path
    rides={i:(a,b)for i,(a,b)in enumerate(zip(r,r[1:]))if math.dist(a[:2],b[:2])<=1 and abs(a[2]-b[2])>800}
    w=tc._Walking(s,bsp,[p for pair in rides.values() for p in pair])
    out=[];last=None
    for i,(a,b)in enumerate(zip(r,r[1:])):
        count=1 if i in rides else max(1,math.ceil(math.dist(a,b)/step))
        for k in range(1,count+1):
            if i in rides:last=None
            x,y,z=(v+(u-v)*k/count for v,u in zip(a,b))
            last,reason,_=w.foot(x,y,z,last)
            assert last is not None,(i,x,y,z,reason)
            out.append((x,y,last))
    return np.asarray(out)

def inspect(f,points):
    lo,hi=f.low,f.high
    size=hi-lo
    hits={}
    def mark(k,tag,j,p):
        mat=f.tex[f.faces[j][1]][0]
        if mat.startswith(('tools/','skybox/')):return
        if not np.any(f.covered(j,p)):return
        hits[tag,int(j)]=(int(k),mat)
    a,b=f.tree.query(sh.points(points[:,:2]))
    rise=lo[b,2]-points[a,2]
    ok=(size[b,2]<.005)&(size[b,0]>=27)&(size[b,1]>=27)&(rise>3.01)&(rise<72.)
    a,b=a[ok],b[ok]
    for j in np.unique(b):
        v=f.faces[j][0]
        ids=a[b==j]
        z=points[ids].copy()
        idx=sh.contains_xy(sh.Polygon(v[:,:2]),*z[:,:2].T)
        if idx.any():
            z=z[idx];z[:,2]=v[0,2]
            mark(ids[idx][0],'floor',j,z)
    q0,q1=points[:-1],points[1:]
    r0=np.minimum(q0,q1);r1=np.maximum(q0,q1)
    a,b=f.tree.query(sh.box(*r0[:,:2].T,*r1[:,:2].T))
    ok=(size[b,2]>4)&(hi[b,2]>r0[a,2]+24)&(lo[b,2]<r1[a,2]+68)&(r1[a,2]-r0[a,2]<18)
    a,b=a[ok],b[ok]
    for j in np.unique(b):
        v=f.faces[j][0]
        norm=np.cross(v[1]-v[0],v[2]-v[0])
        length=np.linalg.norm(norm)
        if length<.001:continue
        norm=norm/length
        if abs(norm[2])>.98:continue
        axes=[k for k in range(3) if k!=abs(norm).argmax()]
        poly=sh.Polygon(v[:,axes])
        ids=a[b==j]
        for h in (26,44,63):
            start=q0[ids]+(0,0,h)
            end=q1[ids]+(0,0,h)
            u=(start-v[0])@norm
            d=(start-end)@norm
            t=u/np.where(abs(d)<1e-5,1,d)
            mask=(t>=0)&(t<=1)&(abs(d)>.0001)
            if not mask.any():continue
            z=start[mask]+(end-start)[mask]*t[mask,None]
            idx=sh.contains_xy(poly,*z[:,axes].T)
            if idx.any():
                mark(ids[mask][idx][0],f'body{h}',j,z[idx])
    return hits


def support(s,bsp):
    from xdu.sidewalk import paving
    visible=paving(s)
    beds=[p for p in s.boxes if getattr(p,'sidewalk_bed',False)]
    # Match the emitted world-brush bounds and oblique faces rather than
    # assuming the generator kept every low prism.
    hulls={rect for rect,planes in bsp.hulls[0] if rect[2]==0 and rect[5]==5}
    assert beds and all(p.b in hulls for p in beds)
    pads=[sh.Polygon(p.quad) if hasattr(p,'quad') else sh.box(p.b[0],p.b[1],p.b[3],p.b[4]) for p in beds]
    pad=sh.union_all(pads)
    assert visible.difference(pad.buffer(4,quad_segs=2)).area<1
    assert pad.difference(visible.buffer(4,quad_segs=2)).area<1
    return len(beds)


def check_housings(s):
    """The control box must actually meet the backing plate on all sides."""
    housings=0
    for o in s.boxes:
        x,y,z,X,Y,Z=o.b
        if 'xdu/rb_housing' not in o.mats or Z-z!=32 or max(X-x,Y-y)!=32:continue
        axis=int(Y-y<X-x)
        backing=[]
        for p in s.boxes:
            if p.owner or 'xdu/iron' not in p.mats:continue
            l,b,w,r,t,h=p.b
            if w>z or h<Z:continue
            dx,dy=min(X,r)-max(x,l),min(Y,t)-max(y,b)
            if (dx,dy)[1-axis]<32:continue
            if 0<=(dx,dy)[axis]<=1:backing.append(p)
        assert backing,('unmounted switch',s.chapter,o.b)
        housings+=1
    assert housings=={1:1,2:1,4:1,9:1}.get(s.chapter,0),s.chapter
    return housings


def run(n,build,verbose=False):
    trial=build/'trial94'/f'xd_signal{n}'
    s=pickle.loads(trial.with_suffix('.pkl').read_bytes())
    bsp=tc.BSP(trial.with_suffix('.bsp'))
    count=support(s,bsp)
    switches=check_housings(s)
    f=World(trial.with_suffix('.bsp').read_bytes(),build/'artwork')
    pts=samples(s,bsp)
    hits=inspect(f,pts)
    if verbose or hits:
        print(n,len(pts),count,len(hits),flush=True)
        for (tag,j),(k,mat) in hits.items():
            print(' ',tag,j,mat,','.join(map(str,map(round,pts[k]))),
                  ','.join(map(str,map(round,list(f.low[j])+list(f.high[j])))),flush=True)
    return len(pts),count,len(hits),switches


def verify(build,levels=chapters.IDS,verbose=False):
    totals=np.sum([run(n,build,verbose) for n in levels],axis=0)
    print('Main route samples %d, sidewalk supports %d, visual intrusions %d, mounted switches %d'%tuple(totals))
    assert totals[2]==0


if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--build',type=Path,default=root/'build')
    ap.add_argument('maps',nargs='*',type=int)
    opts=ap.parse_args()
    verify(opts.build,opts.maps or chapters.IDS,True)
