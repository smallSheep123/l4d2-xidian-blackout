"""Walkable breaks in the long planted screens of the campus.

Fence edits operate on paired panels and collision prisms before cordon
clipping. Everything that rises above the grass is built into the terrain
used by both the player hull and the navigation generator.
"""
import math
import shapely as geo
from source import HIDE
from .planar import beam,wall,band,shaped
from .lakeside import _Frame
from .diagonal_street import _trim_bank


def _unpick(s,pick):
    """Return measured mesh ends, preserving coverage outside this edit."""
    from .barrier_details import _axis
    pending={}
    for o in s.boxes:
        if o.group!='garden_edge' or not hasattr(o,'park'):continue
        a,b=_axis(o,4)
        if pick(o.park,a,b):pending[id(o)]=(a,b,o.park,o.b[5])
    remove=set(pending)
    kept=[];edges=[]
    for row in s.surfaces:
        g,t,p,m=row
        if pending and g=='garden_edge' and m in ('scare_rd_wire','scare_rd_park'):
            a,b=p[0][:2],p[2][:2]
            key=next((k for k,(x,y,tag,H) in pending.items() if
                      min(math.dist(x,a),math.dist(y,a))<1.45 and min(math.dist(x,b),math.dist(y,b))<1.45),None)
            if key:
                edges.append((a,b,*pending.pop(key)[2:]))
                continue
        kept.append(row)
    assert not pending,('lost mesh',s.chapter,list(pending.values())[:2])
    s.surfaces[:]=kept
    ends=[p for a,b,k,h in edges for p in (a,b)]
    def obsolete(o):
        if id(o) in remove:return True
        if o.group!='garden_edge' or 'xdu/rd_post' not in o.mats:return False
        x,y,_,X,Y,_=o.b
        return any(math.dist(((x+X)/2,(y+Y)/2),p)<1.1 for p in ends)
    s.boxes[:]=[o for o in s.boxes if not obsolete(o)]
    return edges


def _mesh(s,path,k,h=124):
    prev=s.group;s.group='garden_edge'
    for a,b in zip(path,path[1:]):
        beam(s,a,b,9,0,h,extra=4).park=k
        wall(s,a,b,0,h+1,'scare_rd_wire' if h>100 else 'scare_rd_park')
    s.group=prev


def _slabs(s,x,y,width,run,levels,key,forward=True):
    """Non-overlapping treads, terminating in full-height risers."""
    def pt(u,v):return (x+u,y+v) if forward else (x+v,y+u)
    def rect(u,v,U,V):
        a,b=pt(u,v);c,d=pt(U,V)
        return min(a,c),min(b,d),max(a,c),max(b,d)
    offset=0
    for k,(h,n) in enumerate(levels):
        end=offset+n*run
        a,b,c,d=rect(-width//2,offset,width//2,end)
        q=s.box(a,b,0,c,d,h,'stone',sides={5:key},structural=True)
        q.pave=True
        if n==1:
            v=offset if k<len(levels)//2 else end-4
            l,B,r,T=rect(-width//2,v,width//2,v+4)
            s.box(l,B,h,r,T,h+1,'rd_nose').visual_only=True
        offset=end
    return offset


def _swim(s):
    # Identify the planted strip by position. A new building anywhere west
    # of the pool can change the numbering of every patch after it.
    ox,oy=s.campus_origin
    x=923*48-ox
    mid=geo.Point(923,212.41666666666666)
    patch,=[i for i,g in enumerate(s.land_plots) if g.covers(mid)]
    l,r=x-303,x+303
    def across(k,a,b):
        return (k==patch and min(a[0],b[0])<l<r<max(a[0],b[0]) and
                -4420<(a[1]+b[1])/2<-3530)
    pairs=[]
    for a,b,k,h in _unpick(s,across):
        reverse=a[0]>b[0]
        if reverse:a,b=b,a
        def at(t):return (t,a[1]+(b[1]-a[1])*(t-a[0])/(b[0]-a[0]))
        A,B=at(l),at(r)
        _mesh(s,[A,a] if reverse else [a,A],k,h)
        _mesh(s,[b,B] if reverse else [B,b],k,h)
        pairs.append((A,B))
    assert len(pairs)==2
    for pts in zip(*pairs):_mesh(s,pts,patch)
    _trim_bank(s,geo.box(l-16,-4336,r+16,-3612))
    s.props[:]=[p for p in s.props if p.get('_garden')!=patch or
                 not(l-20<p['origin'][0]<r+20 and -4350<p['origin'][1]<-3580)]
    # The two-track crossing at the pool rises one metre. The central
    # run and the narrower gaps beside each balustrade stay distinct.
    rows=((12,1),(24,1),(36,1),(48,8),(36,1),(24,1),(12,1))
    _slabs(s,x,-4300,580,48,rows,'rd_granite')
    for side in (-1,1):
        a=x+side*182
        for y in (-4144,-3996,-3848):
            s.box(a-8,y-8,48,a+8,y+8,105,'lv_limestone',structural=True)
            s.box(a-10,y-10,100,a+10,y+10,106,'stone').visual_only=True
        s.box(a-5,-4154,48,a+5,-3838,66,'stone',structural=True)
        s.box(a-6,-4154,106,a+6,-3838,111,'wood',structural=True)
        for z in (78,92):s.box(a-2,-4145,z,a+2,-3847,z+3,'iron').visual_only=True
    # A shallow arc of standing seam panels and a deep soffit, separated
    # by ribbed uprights. Leave a strip open to the night sky.
    for side in (-1,1):
        a=x+side*267
        for y in (-4137,-3876):
            s.box(a-9,y-10,48,a+9,y+10,229,'iron',structural=True)
            s.box(a-16,y-18,48,a+16,y+18,72,'stone',structural=True)
        s.box(a-9,-4176,212,a+9,-3840,226,'iron').visual_only=True
        fr=_Frame(s,x,-4008,0)
        for v in (-132,132):
            fr.bar((side*267,v,145),(side*128,v,228),8,'wr_zinc')
        def p(j,v,dz=0):
            return x+side*(308-48*j),-4008+v,213+8*j-j*j*.56+dz
        for j in range(1,7):
            q=[p(j-1,-174),p(j-1,174),p(j,174),p(j,-174)]
            q=q if side<0 else q[::-1]
            s.facet(q,'so_blue_roof')
            q2=[(a,b,c-7) for a,b,c in q]
            s.facet(q2[::-1],'ceiling')
            for i in (0,1,2,3):
                if i%2==0 and j!=1 and j!=6:continue
                s.facet([q[(i+1)%4],q[i],q2[i],q2[(i+1)%4]],'wr_zinc')
        for v in (-132,132):
            fr.bar((side*280,v,209),(side*30,v,233),6,'iron')
    for v in (-4140,-3876):
        s.box(x-71,v-6,216,x+71,v+6,226,'iron').visual_only=True
        s.box(x-62,v-4,214,x+62,v+4,216,'tube').visual_only=True
    s.pools.append((x,-4100,194,(81,93,82),416))
    # A continuous track runs west, back under the pool windows.
    s.short_crossing=(x,-4300,-3628)


def _open(s,ids):
    edges=_unpick(s,lambda k,a,b:k in ids)
    assert {k for a,b,k,h in edges}==set(ids)
    mask=geo.union_all([geo.MultiPoint([a for a,b,k,h in edges if k==key]).convex_hull.buffer(9) for key in ids])
    _trim_bank(s,mask)
    s.props[:]=[p for p in s.props if p.get('_garden') not in ids or p['kind']!='understory']
    for p in s.props:
        if p.get('_garden') not in ids or p['kind']!='tree':continue
        x,y,z=p['origin']
        s.box(x-11,y-11,0,x+11,y+11,134,HIDE,structural=True)
        _Frame(s,x,y,0).lathe(0,0,0,[(0,31,'rd_cast'),(6,31,'rd_cast'),(6,25,'rd_nose'),(4,25,'rd_bed')],8,vertical=True)
        p['origin']=[x,y,2]


def _lake(s):
    # The student walk now stays along the west bank.
    existing={o.park for o in s.boxes if o.group=='garden_edge' and hasattr(o,'park')}
    ids=existing&{7,13,16,43,57,65,81}
    if ids:_open(s,ids)


def _signal(s):
    # Reference the three garden edges by survey position. Their sorting
    # numbers also change when paths are built on the far side of campus.
    ox,oy=s.campus_origin
    marks={(35711,35290),(37423,33887),(38600,32949)}
    ids={o.park for o in s.boxes if o.group=='garden_edge' and hasattr(o,'park')
         and (o.b[0]+ox,o.b[1]+oy) in marks}
    if len(ids)!=3:raise ValueError(('signal garden boundaries',ids))
    _open(s,ids)


def install(s):
    fn={3:_swim,6:_lake,10:_signal}.get(s.chapter)
    if not fn:return
    state=s.group,s.tier
    s.group,s.tier='promenade',0
    fn(s)
    s.group,s.tier=state

