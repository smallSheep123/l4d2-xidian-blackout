"""Give outdoor railings their section, including exposed ends and corner posts.

All geometry is in the local cut. Install once after assembling the chapter.
The panels use the original metal/stone materials. No new texture registration
is needed. A wire screen is permeable to light and retains the two-sided
alpha-tested weave. Its foot, crown and posts are actual closed sections.
"""
from collections import Counter, defaultdict
from math import dist, hypot

import shapely as geo
from shapely import LineString, Point

from source import HIDE, collision_brush
from .planar import beam
from .street_seams import _shape


_MESH=('scare_rd_wire','scare_rd_park','scare_rd_guard')
_CUTS=('closures','detour','finale')
_MAX_NEW=1420


def _v(p):
    return tuple(round(v,4) for v in p)


def _edges(q):
    return zip(q,q[1:]+q[:1])


def _ends(p):
    a=p[0][:2]
    return a,max((v[:2] for v in p),key=lambda q:dist(q,a))


def _outline(o):
    if hasattr(o,'quad'):return list(o.quad)
    x,y,_,X,Y,_=o.b
    return [(x,y),(X,y),(X,Y),(x,Y)]


def _axis(o,end=0):
    """Actual long axis of an extruded collision polygon, including bevels."""
    v=_outline(o)
    if dist(v[0],v[1])<dist(v[1],v[2]):v=v[1:]+v[:1]
    a,b,c,d=v
    p=((a[0]+d[0])*.5,(a[1]+d[1])*.5)
    q=((b[0]+c[0])*.5,(b[1]+c[1])*.5)
    k=min(.25,end/max(1,dist(p,q)))
    return ((p[0]*(1-k)+q[0]*k,p[1]*(1-k)+q[1]*k),
            (q[0]*(1-k)+p[0]*k,q[1]*(1-k)+p[1]*k))


def _section(a,b,width,extra=0):
    """Positive XY order. BSP front faces wind clockwise from the observer."""
    dx,dy=b[0]-a[0],b[1]-a[1]
    d=hypot(dx,dy)
    u,v=dx/d,dy/d
    return [_v((p[0]+extra*i*u-width*.5*j*v,p[1]+extra*i*v+width*.5*j*u))
            for p,i,j in ((a,-1,-1),(b,1,-1),(b,1,1),(a,-1,1))]


def _sides(q,lo,hi,skin,end=None):
    along=0 if dist(q[0],q[1])>=dist(q[1],q[2]) else 1
    for i,(a,b) in enumerate(_edges(q)):
        m=skin if end is None or i%2==along else end
        yield (((*a,lo),(*a,hi),(*b,hi),(*b,lo)),m)


def _cap(q,z,metal):
    return tuple((*p,z) for p in reversed(q)),metal


def _box(q,lo,hi,side,top,base=False):
    yield from _sides(q,lo,hi,side)
    yield _cap(q,hi,top)
    if base:yield tuple((*p,lo) for p in q),'iron'


def _fold(a,b,h):
    # A peaked steel channel in the two districts with long, tightly
    # segmented garden arcs. Its ridge reuses the top edge of the weave.
    # Four new vertices still give both sloped faces, returns and soffit.
    p,q=(*a,h),(*b,h)
    u,v,w,x=[(*point,round(h-7.5,3)) for point in _section(a,b,8.25)]
    return [((u,p,q,v),'silver'),((w,q,p,x),'silver'),
            ((x,p,u),'iron'),((v,q,w),'iron'),((u,v,w,x),'iron')]


def _sheet(o):
    # Original face normals pointed IN, so a glancing view showed the sheet
    # from the far side of the fence and no material across the two ends.
    # The skin, kick plate and head return share exactly the same vertices.
    v=_outline(o)
    lo,hi=o.b[2],o.b[5]
    yield from _sides(v,lo,lo+9,'iron')
    yield from _sides(v,lo+9,hi-10,'cp_sheet','iron')
    yield from _sides(v,hi-10,hi,'silver','iron')
    yield _cap(v,hi,'silver')
    if lo>0:yield tuple((*p,lo) for p in v),'iron'


def _repair_cut(s,report):
    """Restore paired visuals/hulls when the two sector filters disagree.

    Gardens have lower-detail corner trims with their own small bounds.
    Filter those out: they must never act as a railing or create a new one.
    """
    for group in ('garden_edge','water'):
        hulls=[o for o in s.boxes if o.group==group and o.b[5] in (72,76,82,94,124)
               and set(o.mats)=={HIDE} and collision_brush(o)]
        tree=geo.STRtree([_shape(o) for o in hulls])
        linked=set()
        for g,_,p,m in list(s.surfaces):
            if g!=group or m not in _MESH:continue
            a,b=_ends(p)
            if dist(a,b)<1:continue
            lo,hi=min(q[2] for q in p),max(q[2] for q in p)
            line=LineString([a,b])
            hits=tree.query(line.centroid,predicate='dwithin',distance=2)
            linked.update(hits)
            if len(hits) or group!='water':continue
            # Restore only the original visible rail, well beyond the playable
            # cut. No part of a bridge opening or public way is extended.
            if line.distance(s.cordon_zone)<256 or report['distant_hulls']>=40:continue
            typ=(16,0,76) if lo>=14 else ((9,5,82) if hi>75 else (13,0,72))
            rail=beam(s,a,b,*typ)
            if rail:
                rail.group='water'
                report['distant_hulls']+=1
        if group!='garden_edge':continue
        for i,o in enumerate(hulls):
            if i in linked:continue
            a,b=_axis(o,4)
            z=o.b[2];h=o.b[5]+1
            material='scare_rd_wire' if h>100 else 'scare_rd_park'
            s.surfaces.append((group,0,((*a,z),(*a,h),(*b,h),(*b,z)),material))
            report['restored_weave']+=1


def _sections(s,report):
    sheets=defaultdict(list)
    feet=defaultdict(list)
    for o in s.boxes:
        if o.group in _CUTS and getattr(o,'transparent',None) is False:
            sheets[o.group].append(o)
        if ((o.group=='water' and o.b[5]==76) or
                (o.group=='fence_line' and o.b[5]==132)) and set(o.mats)=={HIDE}:
            feet[o.group].append(o)
    lookup={k:geo.STRtree([_shape(o) for o in rows]) for k,rows in feet.items()}
    # Remove only the paired centreline and its old floating lid. Keep
    # unrelated rd_nose strips, e.g. at the top of the bridge handrails.
    drop=set();add={}
    for idx,(g,t,p,m) in enumerate(s.surfaces):
        if idx in drop:continue
        if m=='cp_sheet' and g in _CUTS:
            seq=s.surfaces[idx:idx+6]
            if [q[3] for q in seq]!=['cp_sheet']*2+['silver']*4:continue
            a,b=_ends(p)
            mid=LineString([a,b]).centroid
            o=min(sheets[g],key=lambda o:_shape(o).distance(mid),default=None)
            if o is None or _shape(o).distance(mid)>1:continue
            sheets[g].remove(o)
            drop.update(range(idx,idx+6))
            add[idx]=[(g,t,q,k) for q,k in _sheet(o)]
            report['clad_panels']+=1
        if m=='rd_cast' and g in lookup:
            if idx+1>=len(s.surfaces) or s.surfaces[idx+1][3]!='rd_cast':continue
            lid=idx-1 if g=='water' else idx+2
            if lid<0 or lid>=len(s.surfaces) or s.surfaces[lid][3]!='rd_nose':continue
            a,b=_ends(p)
            mid=LineString([a,b]).centroid
            i=lookup[g].nearest(mid)
            if i is None or lookup[g].geometries[i].distance(mid)>2:continue
            body=feet[g][i]
            if not _shape(body).buffer(18).covers(LineString([a,b])):continue
            drop.update((lid,idx,idx+1))
            skin=_box(_outline(body),0,16 if g=='water' else 28,'rd_cast','rd_nose')
            add[idx]=[(g,t,q,k) for q,k in skin]
            report['cast_bases']+=1
    rows=[]
    for i,row in enumerate(s.surfaces):
        if i in add:rows.extend(add[i])
        if i not in drop:rows.append(row)
    s.surfaces[:]=rows


def _vertices(s):
    return {_v(v) for g,t,q,m in s.surfaces for v in q}


def _members(s,report,original):
    """Give the nearest wire faces a section that reads from a glancing angle.

    The open metal weave remains one two-sided material. Building a second
    offset transparent screen would add moire at precisely those angles.
    Only opaque folded edges and posts get a volume. The square post fits
    in the existing extrusion, including at the open ends of gates.
    """
    route=LineString([p[:2] for p in getattr(s,'course',s.walk)])
    approaches=[route]+[Point(b['at'][:2]) for b in getattr(s,'boards',())]
    approaches.extend(Point(t['pos'][:2]) for t in s.tasks)
    near=geo.STRtree(approaches)
    def proximity(geom):
        return geom.distance(approaches[near.nearest(geom)])

    posts=defaultdict(list)
    proposals=[]
    existing=geo.STRtree([_shape(o) for o in s.boxes
                          if o.group in ('garden_edge','fence_line')
                          and o.b[5]>=94 and HIDE not in o.mats])
    def post(x,y,base,high,ux,uy,bias):
        p=Point(x,y)
        if len(existing.query(p,predicate='dwithin',distance=3)):return
        priority=proximity(p)+bias
        if priority>1780:return
        # Match the 1/16 HU positions of seams read from two different
        # polygon sources. Enrol just one upright at shared corners.
        key=(round(x/4),round(y/4),round(base/20))
        posts[key].append((priority,(x,y),base,high,ux,uy))

    def offer(cost,kind,v,z,h,skin,top,bottom=False):
        if min(dist(a,b) for a,b in _edges(v))<1:return
        l,b,r,t=s.bounds
        if any(not (l<=x<=r and b<=y<=t) for x,y in v):return
        proposals.append((cost,kind,list(_box(v,round(z,3),round(h,3),skin,top,bottom))))

    for group,tier,q,m in s.surfaces:
        if m not in _MESH:continue
        a,b=_ends(q)
        span=dist(a,b)
        if span<1:continue
        u,v=(b[0]-a[0])/span,(b[1]-a[1])/span
        z,h=min(p[2] for p in q),max(p[2] for p in q)
        railing=m=='scare_rd_guard'
        garden=m=='scare_rd_park'
        # For closures made of stock 256 HU panels, the weave face is
        # precisely the uncovered tail, never the full length of the prop.
        nearby=proximity(LineString([a,b]))
        if nearby>1950:continue
        weight=(-126 if group in _CUTS else -45 if railing else 0)
        if span<100:weight+=80
        post(*a,z,h,u,v,weight-39)
        post(*b,z,h,u,v,weight-39)
        if span<15:continue
        # Match the actual rail course painted into each base material.
        high=h-(h-z)*(.075 if garden or railing else .040)
        low=z+(h-z)*(.15 if garden else .071)
        score=nearby+weight-min(85,span/9)
        if s.chapter in (4,6) and nearby<225 and not (railing and z==11):
            budget_bias=-414 if nearby<=180 else -96
            proposals.append((nearby+budget_bias,'rails',_fold(a,b,h)))
        elif not (railing and z==11):
            offer(score,'rails',_section(a,b,7.5,1),high-3,high+2.75,
                  'iron','silver',True)
        else:
            # Existing 82.5 HU cap on a footbridge. Back its underside
            # instead of adding a second bright strip at the same height.
            offer(score,'rails',_section(a,b,8,1),77,82.25,'iron','iron',True)
        if not railing:
            offer(score+(-36 if garden else 58),'sills',_section(a,b,8.7,1),
                  z-.1,low,'rd_cast' if garden else 'iron','rd_nose' if garden else 'silver')
        # Space intermediate uprights at the same rhythm as the tiled
        # material. Do not fill transparent holes with additional planes.
        n=max(1,round(span/(174 if garden else 137 if railing else 192)))
        for i in range(1,n):
            x=a[0]+(b[0]-a[0])*i/n
            y=a[1]+(b[1]-a[1])*i/n
            post(x,y,z,h,u,v,weight+90)
    for group in ('closures','detour','finale'):
        # Cover corners where a complete stock panel consumes the entire
        # run. Its origin lies at midspan rather than the clipped endpoint.
        for o in s.boxes:
            if o.group!=group or not getattr(o,'transparent',False):continue
            a,b=_axis(o,6);d=dist(a,b)
            if d<3:continue
            u,v=(b[0]-a[0])/d,(b[1]-a[1])/d
            for p in (a,b):post(*p,o.b[2],o.b[5],u,v,-161)
    for options in posts.values():
        cost,(x,y),z,h,u,v=min(options)
        shared=len(options)>1
        pts=_section((x-3.42*u,y-3.42*v),(x+3.42*u,y+3.42*v),7.25)
        offer(cost-(52 if shared else 0),'uprights',pts,z-.45,
              max(w[3] for w in options)+1.6,'iron','silver')

    # BSP vertex indices are global. Reused endpoints and the removed
    # inward-facing trim cost nothing. Reserve headroom for BSP rounding.
    vertices=_vertices(s)
    for _,kind,faces in sorted(proposals,key=lambda q:q[0]):
        new={_v(p) for q,m in faces for p in q}-vertices
        # Reserve distant trim capacity for the sightline to the clock.
        # Keep every rail, panel, gate and collision. Only the farthest
        # supplementary trim proposals lose priority.
        if len(vertices)+len(new)>original+(_MAX_NEW-1014 if s.chapter==14 else _MAX_NEW):continue
        vertices.update(new)
        s.surfaces.extend(('barrier_profile',0,q,m) for q,m in faces)
        report[kind]+=1
    report['vertices']=len(vertices)-original


def install(s):
    """Post-assembly pass. Also supports the cached, already-finished atlas."""
    if hasattr(s,'barrier_report'):return s.barrier_report
    old=len(s.surfaces)
    from . import diagonal_street,street_corners
    diagonal_street.install(s)
    street_corners.install(s)
    original=len(_vertices(s))
    report=Counter()
    _repair_cut(s,report)
    _sections(s,report)
    from . import estate,sideyards
    modified=estate.install(s)
    if sideyards.install(s) or modified:
        original=len(_vertices(s))
    from . import commons
    commons.install(s)
    original=len(_vertices(s))
    _members(s,report,original)
    report['facets']=len(s.surfaces)-old
    if hasattr(s,'geometry'):
        # sector.finish appended stair soffits after the normal atlas faces.
        s.geometry[:old]=[(q,k) for g,t,q,k in s.surfaces]
    s.barrier_report=dict(report)
    return s.barrier_report
