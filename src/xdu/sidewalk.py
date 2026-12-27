"""Put load-bearing concrete underneath the cut campus sidewalks.

The apron, gutters, access ramps and lawns have separate elevations. Reuse
the final paving outlines after the rescue-door cutouts. A single broad box
under a corner would create invisible steps in the grass and across drives.
"""
from math import dist
import shapely as geo
from .planar import parts,shaped


def paving(s):
    tiles=[geo.Polygon([v[:2] for v in p]) for g,t,p,k in s.surfaces
           if g=='streets' and k=='rd_walk' and 4.8<p[0][2]<4.9]
    # Replacement triangles are part of the walk, even at the bottom
    # of a settlement. Include the actual projected surfaces, never the
    # old unbroken polygon, so missing shards remain detectable.
    tiles.extend(geo.Polygon([v[:2] for v in p]) for g,t,p,k in s.surfaces
                 if g=='weathering_walk' and k in ('rift_lip','rift_edge','rift_bed'))
    # The playable boundary also includes side streets and return routes.
    # Keep a full apron beyond its fence line. Never cap a sunken access.
    live=s.cordon_zone.buffer(96,quad_segs=2).intersection(geo.box(*s.bounds))
    holes=[geo.box(a,b,c,d) for a,b,c,d,z in s.depressions]
    holes.extend(geo.box(*r['bounds']) for r in s.rooms.values())
    if getattr(s,'access',None):
        # A narrow slot behind the two metal guides lets the shutter meet
        # the original lane. The survivor hull spans this 8 HU joint.
        l,b,z,r,t,h=s.access['leaf']
        if z<5:holes.append(geo.box(l-1,b-1,r+1,t+1))
    if holes:live=live.difference(geo.union_all(holes))
    return geo.union_all(tiles).intersection(live).simplify(.38)


def pieces(shape):
    """Pair adjacent triangles only if their union is convex."""
    pts=[t for t in geo.constrained_delaunay_triangles(shape).geoms if t.area>.125]
    lookup={}
    pairs=[]
    for i,t in enumerate(pts):
        q=list(t.exterior.coords)
        for a,b in zip(q,q[1:]):
            j=lookup.get((b,a))
            if j is None:
                lookup[a,b]=i
                continue
            join=t.union(pts[j])
            if len(join.exterior.coords)==5 and join.equals(join.convex_hull):
                pairs.append((-dist(a,b),j,i,join))
    taken=set()
    for _,i,j,face in sorted(pairs,key=lambda e:e[:3]):
        if i in taken or j in taken:continue
        taken.update((i,j))
        yield face
    for i,t in enumerate(pts):
        if i not in taken:yield t


def ring(face):
    """The physics mesh uses four corners, including on a tapered return.

    Bevel one tip by one unit. Pick the angle nearest a right angle
    so the extra face remains convex after 1/16 HU snapping.
    """
    q=list(geo.orient_polygons(face).exterior.coords)[:-1]
    if len(q)==4:return q
    a,b,c=q
    order=[(a,b,c),(b,c,a),(c,a,b)]
    def corner(x):
        a,b,c=x
        return dist(a,b)*dist(a,c)
    a,b,c=min(order,key=corner)
    def trim(p):
        f=min(.25,1./dist(a,p))
        return tuple(x+(y-x)*f for x,y in zip(a,p))
    return [trim(b),b,c,trim(c)]


def _tactile(s,shape):
    """End each narrow tactile strip as the sidewalk meets a driveway.

    The render strip is 15.5 HU wide. Trimming the centreline against
    an inset avoids projecting either side over a kerb or a dropped ramp.
    """
    inset=shape.buffer(-8,quad_segs=2)
    rows=[]
    for g,t,p,k in s.surfaces:
        if k!='scare_rd_paving':
            rows.append((g,t,p,k))
            continue
        a,b,c,d=p
        mid=lambda u,v:tuple((x+y)*.5 for x,y in zip(u[:2],v[:2]))
        centre=geo.LineString([mid(a,d),mid(b,c)])
        for run in parts(centre.intersection(inset),geo.LineString):
            if run.length<32:continue
            lo,hi=sorted(centre.project(geo.Point(q),normalized=True)
                         for q in (run.coords[0],run.coords[-1]))
            def at(u,v,n):return tuple(x+(y-x)*n for x,y in zip(u,v))
            q=(at(a,b,lo),at(a,b,hi),at(d,c,hi),at(d,c,lo))
            rows.append((g,t,q,k))
    s.surfaces=rows


def _reseat(s,shape):
    """Re-seat the bins at Dingxiang and the lamps on the raised walks."""
    from .model_seams import _shift,_move,_centered
    from collections import defaultdict
    boxes=defaultdict(list)
    for obj in s.boxes:boxes[obj.group].append(obj)
    for p in s.props:
        x,y,z=p['origin']
        if z!=0 or p['kind'] not in ('lamp','bin'):continue
        if not geo.contains_xy(shape,x,y):continue
        for obj in _centered(boxes,p):_move(obj,0,0,5)
        _shift(p,dz=5)
        if p['kind']=='lamp':
            for i,q in enumerate(s.pools):
                if q[:3]==(x,y+97,162):s.pools[i]=(*q[:2],167,*q[3:])


def install(s):
    if hasattr(s,'sidewalk'):return
    group,tier=s.group,s.tier
    s.group,s.tier='streets',0
    shape=paving(s)
    _tactile(s,shape)
    _reseat(s,shape)
    begin=len(s.boxes)
    try:
        for poly in parts(shape):
            if poly.area<2:continue
            for face in pieces(poly):
                if face.area<2:continue
                q=ring(face)
                try:shaped(s,q,0,5,ground=True)
                except ValueError:
                    # Snapping may collapse a short clipped edge. Retriangulate
                    # its hull instead of emitting a degenerate solid.
                    for tri in geo.constrained_delaunay_triangles(face).geoms:
                        if tri.area<2:continue
                        try:shaped(s,ring(tri),0,5,ground=True)
                        except ValueError:
                            if tri.minimum_clearance<=.75:continue
                            a,b,c=list(geo.orient_polygons(tri).exterior.coords)[:-1]
                            m=tuple(tri.centroid.coords[0])
                            def mid(a,b):return tuple((x+y)/2 for x,y in zip(a,b))
                            for u,v,w in ((a,b,c),(b,c,a),(c,a,b)):
                                shaped(s,[u,mid(u,v),m,mid(u,w)],0,5,ground=True)
        for o in s.boxes[begin:]:o.sidewalk_bed=True
        s.sidewalk=(len(s.boxes)-begin,round(shape.area))
    finally:
        s.group,s.tier=group,tier
