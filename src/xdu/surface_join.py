"""Partition flush, opaque Source brush faces before baking the lightmaps.

Keep the plane, texture frame and collision hull. Independently drawn trims,
sills and plaster sometimes end on the exact same plane. A shared edge is
fine, a shared area gives two different lightmaps the same depth.
"""
from collections import defaultdict
from math import floor
from source import face


def opaque(material):
    return not material.startswith(('tools/','xdu/scare_','xdu/nt_ripple'))


def bounds(q,i):
    k=i//2
    a,b=(k+1)%3,(k+2)%3
    return (min(q[0][a],q[2][a]),min(q[0][b],q[2][b]),
            max(q[0][a],q[2][a]),max(q[0][b],q[2][b]))


def quad(i,d,rect):
    k=i//2
    a,b=(k+1)%3,(k+2)%3
    box=[d]*6
    box[a],box[b],box[a+3],box[b+3]=rect
    return face(box,i)


def coalesce(rows):
    """Share full edges when both the texture and the luxel frame agree.

    Merging before cutting saves vertices for trim intersections on crowded
    maps. No merged face may exceed the compiler's lightmap extent.
    """
    groups=defaultdict(list)
    for j,(q,i,m,p,tex,uv) in enumerate(rows):
        if opaque(m):groups[i,q[0][i//2],tex].append((j,bounds(q,i)))
    changed={}
    for (i,d,tex),group in groups.items():
        if len(group)<2:continue
        for axis in (0,1,0):
            result=[]
            other=1-axis
            for j,r in sorted(group,key=lambda t:(t[1][other::2],t[1][axis])):
                if result:
                    prev,old=result[-1]
                    if old[other::2]==r[other::2] and old[axis+2]>=r[axis]:
                        union=list(old)
                        union[axis+2]=max(union[axis+2],r[axis+2])
                        q=quad(i,d,union)
                        if all(abs(sum((q[0][k]-q[2][k])*u[k] for k in range(3)))<31 for u in rows[j][5]):
                            result[-1]=(prev,tuple(union))
                            changed[prev]=q
                            changed[j]=None
                            continue
                result.append((j,r))
            group=result
    return [row if j not in changed else (changed[j],*row[1:])
            for j,row in enumerate(rows) if changed.get(j,True) is not None]


def subtract(a,b):
    """Disjoint rectangles covering a minus b. No tolerance or UV shift."""
    x,y,X,Y=a
    l,t,r,u=b
    if l>=X or r<=x or t>=Y or u<=y:
        yield a
        return
    if x<l:yield x,y,l,Y
    if r<X:yield r,y,X,Y
    x,X=max(l,x),min(X,r)
    if y<t:yield x,y,X,t
    if u<Y:yield x,u,X,Y


def partitions(rows):
    """rows are the final visible quads, with their signed face and material.

    Nearest-pixel ties have no meaningful draw order. Protect fitted signs,
    fittings and inset panels first. Allow thin strips to meet full sheets
    along their edge. Grates, decals, water and moving submodels stay separate.
    """
    planes=defaultdict(list)
    for j,(q,i,m,*_) in enumerate(rows):
        if not opaque(m):continue
        x,y,X,Y=bounds(q,i)
        fitted=m.startswith(('xdu/name_','xdu/room_','xdu/side_','xdu/cp_panel','xdu/sign_','xdu/level'))
        planes[i,q[0][i//2]].append((not fitted,(X-x)*(Y-y),j,(x,y,X,Y)))
    cuts={}
    for (i,d),group in planes.items():
        if len(group)<2:continue
        grid=defaultdict(list)
        for _,_,j,rect in sorted(group):
            x,y,X,Y=rect
            region=[grid[u,v] for u in range(floor(x/256),floor(X/256)+1)
                    for v in range(floor(y/256),floor(Y/256)+1)]
            parts=[rect]
            for other in dict.fromkeys(r for cell in region for r in cell):
                if x>=other[2] or X<=other[0] or y>=other[3] or Y<=other[1]:continue
                parts=[p for q in parts for p in subtract(q,other)]
                if not parts:break
            if parts!=[rect]:
                cuts[j]=[quad(i,d,p) for p in parts]
            # The union of the preceding pieces and this one covers rect.
            if parts:
                for cell in region:cell.append(rect)
    return cuts

# The campuses also have convex, often angled world faces (arches, rails,
# stadium roofs). Clipping only the brush rectangles leaves the ends of
# these flush with the brushwork. Keep the original UV and lightmap basis
# on *all* the resulting pieces. Moving entities and decals are independent.
def _cut(poly,clip,a,b,orient):
    """Convex A minus convex B, winding preserved. No new covering faces."""
    pieces=[]
    inside=poly
    for end,start in zip(clip,clip[-1:]+clip[:-1]):
        dx=(end[a]-start[a])*orient
        dy=(end[b]-start[b])*orient
        f=[dx*(v[b]-start[b])-dy*(v[a]-start[a]) for v in inside]
        eps=1e-6*max(abs(dx),abs(dy),1.)
        if max(f)<=eps:
            # Empty intersection, keep the unfragmented input.
            return [poly]
        if min(f)>=-eps:continue
        low=[];high=[]
        last=inside[-1];p=f[-1]
        for q,v in zip(f,inside):
            if (p>eps and q< -eps) or (p< -eps and q>eps):
                amount=p/(p-q)
                hit=tuple(round(l+amount*(r-l),6) for l,r in zip(last,v))
                low.append(hit);high.append(hit)
            if q<=eps:low.append(v)
            if q>=-eps:high.append(v)
            last=v;p=q
        if len(low)>2:pieces.append(tuple(low))
        if len(high)<3:return [poly]
        inside=tuple(high)
    return pieces


def mesh_pieces(facets,panels):
    from . import uv
    from source import normal
    from math import floor
    planes=defaultdict(list)
    shapes=[]
    indexed={}
    for poly,key in facets:
        for q,n,d,A in uv.pieces(uv.clean(poly)):
            j=len(shapes)
            shapes.append((q,n,d,A,key))
            if not opaque('xdu/'+key):continue
            # Use signed planes. Back faces and thin two-sided panels survive.
            # Vertices on two independently cut rail sections have already
            # been rounded to 0.0001 HU. Use coarse buckets for lookup, then
            # verify each vertex against the actual plane below.
            # Two abutting angled sections may straddle *any* rounding
            # boundary in d after the translation into local coordinates.
            # Bound angled candidates by XY in the projected grid instead.
            h=(tuple(round(v,4) for v in n),round(d,2) if max(map(abs,n))==1 else None)
            planes[h].append(j)
    for q,i,m,*_ in panels:
        if not opaque(m):continue
        n=normal(i)
        h=(n,round(q[0][i//2]*n[i//2],2))
        if h in planes:indexed.setdefault(h,[]).append(q)
    cuts={}
    for h,group in planes.items():
        if len(group)<2 and h not in indexed:continue
        signed,dist=h
        k=max(range(3),key=lambda u:abs(signed[u]))
        a=(k+1)%3
        b=(k+2)%3
        orient=-1 if signed[k]>0 else 1
        grid=defaultdict(list)
        boxes=[]
        def cells(q):
            x=[v[a] for v in q];y=[v[b] for v in q]
            l,t,r,u=min(x),min(y),max(x),max(y)
            local=[grid[c,e] for c in range(floor(l/256),floor(r/256)+1)
                    for e in range(floor(t/256),floor(u/256)+1)]
            return (l,t,r,u,q),local
        for q in indexed.get(h,()):
            B,tiles=cells(q)
            for tile in tiles:tile.append(len(boxes))
            boxes.append(B)
        # A small inlay takes priority over the broad top of its plinth.
        for j in sorted(group,key=lambda j:shapes[j][3]):
            q,n,d,A,key=shapes[j]
            if any(abs(uv.dot(v,n)-d)>.001 for v in q):continue
            B,tiles=cells(q)
            l,t,r,u,_=B
            pieces=[q]
            for i in dict.fromkeys(i for tile in tiles for i in tile):
                x,y,X,Y,p=boxes[i]
                if r<=x+.0001 or u<=y+.0001 or X<=l+.0001 or Y<=t+.0001:continue
                if any(abs(uv.dot(v,n)-d)>.001 for v in p):continue
                pieces=[v for part in pieces for v in _cut(part,p,a,b,orient)]
                if not pieces:break
            if pieces!=[q]:
                cuts[j]=[(p,frame[2]) for p in pieces if (frame:=uv.frame(p))]
            if pieces:
                for tile in tiles:tile.append(len(boxes))
                boxes.append(B)
    for j,(q,n,d,A,key) in enumerate(shapes):
        for part,area in cuts.get(j,((q,A),)):
            yield part,n,d,area,q,key
