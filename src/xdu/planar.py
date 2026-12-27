"""Dimensioned ground treatments and real oblique collision for the Xidian map.

Prisms are convex extruded quadrilaterals in positive XY order. The axis box
on each is conservative for sector culling, never the physical representation.
"""
from math import atan2,cos,sin,degrees,hypot,floor,ceil
import shapely as geo
from shapely import box,LineString,Polygon,Point
from source import HIDE
from .world import SCALE

def shaped(s,pts,z,h,*,ground=False):
    assert len(pts)==4
    # Geometry snapped to 1/16 HU. Small but significant courtyards and
    # inside mitres survive moving the origin between two linked maps.
    pts=tuple((round(x*16)/16,round(y*16)/16) for x,y in pts)
    if any((b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0])<=.01
           for a,b,c in zip(pts,pts[1:]+pts[:1],pts[2:]+pts[:2])):
        raise ValueError(('non-convex',pts))
    u,v=zip(*pts)
    l,b,r,t=floor(min(u)),floor(min(v)),ceil(max(u)),ceil(max(v))
    if r-l<1 or t-b<1:return
    obj=s.box(l,b,z,r,t,h,HIDE,structural=True)
    if len(set(u))>2 or len(set(v))>2:obj.quad=pts
    if ground:obj.pave=True
    return obj

def beam(s,a,b,width,z,h,*,extra=0,ground=False):
    x,y=a;X,Y=b
    d=hypot(X-x,Y-y)
    if d<.5:return
    u,v=(X-x)/d,(Y-y)/d
    k=width/2
    x-=extra*u;y-=extra*v;X+=extra*u;Y+=extra*v
    return shaped(s,[(x+k*v,y-k*u),(X+k*v,Y-k*u),(X-k*v,Y+k*u),(x-k*v,y+k*u)],z,h,ground=ground)

def parts(obj,kind=Polygon):
    if obj.is_empty:return
    if isinstance(obj,kind):yield obj
    elif hasattr(obj,'geoms'):
        for g in obj.geoms:yield from parts(g,kind)

def join(poly):
    return geo.union_all(list(poly))

def point(x,y):
    return Point(float(x),float(y))

def positive(path):
    x,y=zip(*path)
    return sum(a*b-b0*a0 for a,b,b0,a0 in zip(x,y[1:]+y[:1],y,x[1:]+x[:1]))>0

def walk(line):
    """Pairs of consecutive points, with the length and tangent."""
    for (x,y),(X,Y) in zip(line,line[1:]):
        size=hypot(X-x,Y-y)
        if size<.005:continue
        yield x,y,X,Y,size,(X-x)/size,(Y-y)/size

def wall(s,a,b,z,h,key):
    """Right-facing textured surface along edge a to b in HU."""
    s.facet(((*a,z),(*a,h),(*b,h),(*b,z)),key)

def band(s,a,b,w,z,key,offset=0):
    x,y=a;X,Y=b
    d=hypot(X-x,Y-y)
    if d<.1:return
    u,v=(X-x)/d,(Y-y)/d
    l,r=offset+w/2,offset-w/2
    s.facet(((x-l*v,y+l*u,z),(X-l*v,Y+l*u,z),(X-r*v,Y+r*u,z),(x-r*v,y+r*u,z)),key)

def ringparts(p,q,n=4):
    return [geo.get_exterior_ring(poly) for poly in parts(p.difference(q))]

def floors(s,polygon,z,key,*,tol=.075,maxside=59):
    """Convex, repeat-textured horizontal pavement patches in campus grid units.

    The clipper does not manufacture intersections between unrelated overlying
    surfaces. Edges honour islands and arched recesses, and never cross a hole.
    """
    if polygon.is_empty:return
    polygon=geo.simplify(polygon,tol) if tol else polygon
    for p in parts(polygon):
        l,b,r,t=p.bounds
        if (r-l)>maxside or (t-b)>maxside:
            axis=(r-l)>(t-b)
            m=round(((l+r) if axis else (t+b))*16)/32
            halves=[box(l-1,b-1,m,t+1),box(m,b-1,r+1,t+1)] if axis else [box(l-1,b-1,r+1,m),box(l-1,m,r+1,t+1)]
            for half in halves:floors(s,p.intersection(half),z,key,tol=0,maxside=maxside)
            continue
        if p.area<.005:continue
        if len(p.exterior.coords)<=9 and not p.interiors and p.convex_hull.area<p.area+1.e-9:
            ps=[p]
        else:
            ps=geo.constrained_delaunay_triangles(p).geoms
        for f in ps:
            coords=[(round(x*SCALE,4),round(y*SCALE,4)) for x,y in list(f.exterior.coords)[:-1]]
            if len(coords)<3 or f.area<.001:continue
            if positive(coords):coords.reverse()
            s.facet([(*v,z) for v in coords],key)

