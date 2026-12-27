"""Two ways through the fourth chapter's residential streets.

The school, its forecourt and the bend in the forest walk are campus
geometry. The rain shelters and street furniture are game scenery.
Cut both the visible fence and its prism before barrier_details and NAV.
Coordinates in this file are local to the chapter.
"""
from math import atan2, cos, degrees, sin, tau, dist

import shapely as geo
from shapely.affinity import scale

from source import HIDE
from .lakeside import _Frame
from .planar import beam, band, wall, floors, shaped


def _cut(s):
    """Use measured endpoints, not a garden index assigned by GIS sorting."""
    from .barrier_details import _axis
    corners = {
        'fan': [(3825,7813),(3602,7004),(3167,6324),(2965,5764)],
        'school': [(-3057,3984),(-3694,3653),(-4535,3462)],
    }
    hulls = [o for o in s.boxes if o.group=='garden_edge' and hasattr(o,'park')]
    ends = {id(o):_axis(o,4) for o in hulls}
    parks = {}
    remove = {}
    for key, chain in corners.items():
        for a,b in zip(chain,chain[1:]):
            match = [o for o in hulls if all(min(dist(p,q) for p in ends[id(o)])<1
                                           for q in (a,b))]
            if len(match)!=1:
                raise ValueError(('changed garden edge',key,a,b))
            if parks.setdefault(key,match[0].park)!=match[0].park:
                raise ValueError(('split garden',key,a,b))
            remove[id(match[0])] = key
    # Surface windings follow the original garden ring, even at the final
    # seam. Keep the exact unsnapped XY ends for cutting the visual model.
    by_group = {k:[] for k in parks}
    pending = remove.copy()
    kept = []
    for row in s.surfaces:
        g,t,p,m = row
        if g=='garden_edge' and m in ('scare_rd_wire','scare_rd_park'):
            a,b = p[0][:2],p[2][:2]
            i = next((i for i in pending if all(min(dist(q,v) for v in ends[i])<1
                                                 for q in (a,b))),None)
            if i is not None:
                by_group[pending.pop(i)].append((a,b))
                continue
        kept.append(row)
    if pending:
        raise ValueError(('unmatched garden solids',pending))
    s.surfaces[:] = kept
    obsolete = [p for chain in corners.values() for p in chain[1:-1]]
    def keep(o):
        if id(o) in remove:
            return False
        if o.group=='garden_edge' and 'xdu/rd_post' in o.mats:
            x,y,z,X,Y,H=o.b
            return min(dist(((x+X)/2,(y+Y)/2),a) for a in obsolete)>1
        return True
    s.boxes[:] = [o for o in s.boxes if keep(o)]
    return by_group, parks


def _pave(s, area, material='rd_tile'):
    # Existing street paths are at 2.18; the green is at zero. Keep the
    # joining flags just below the path and do not create a separate step.
    floors(s,scale(area,xfact=1/48,yfact=1/48,origin=(0,0)),1.6,material,tol=0)


def _landing(s,a,b,at,width):
    """Join the former fence line to the footpath across the grass verge."""
    size=dist(a,b)
    dx,dy=(b[0]-a[0])/size,(b[1]-a[1])/size
    def pt(u):
        return a[0]+u*dx,a[1]+u*dy
    band(s,pt(at),pt(at+width),64,1.6,'rd_slab',offset=32)
    for u in (at-4,at+width+4):
        band(s,pt(u-4),pt(u+4),64,1.6,'rd_nose',offset=32)


def _trim_bank(s, mask):
    """Cut back only the affected terrain triangles. Interpolate the old
    heights at the new retaining wall, not across the playable frontage.
    """
    keep=[]
    for row in s.surfaces:
        g,t,p,m=row
        if g!='berm' or m!='rd_moss' or not mask.intersects(geo.Polygon(p)):
            keep.append(row)
            continue
        (x,y,z),(u,v,h),(a,b,H)=p
        det=(u-x)*(b-y)-(v-y)*(a-x)
        dx=((h-z)*(b-y)-(H-z)*(v-y))/det
        dy=((H-z)*(u-x)-(h-z)*(a-x))/det
        rest=geo.Polygon([q[:2] for q in p]).difference(mask)
        for part in geo.constrained_delaunay_triangles(rest).geoms:
            if part.area<.1:
                continue
            q=[(X,Y,z+dx*(X-x)+dy*(Y-y)) for X,Y in list(part.exterior.coords)[:-1]]
            keep.append((g,t,tuple(q[::-1] if part.exterior.is_ccw else q),m))
    s.surfaces[:]=keep


def _trees(s, parks):
    """Keep all the trees, clear the paving and make the trunks physical."""
    moves={(2938,6336):(2995,6315), (3286,6823):(3410,6823), (3332,7315):(3412,7320),
           (-4150,3670):(-4220,3612), (-4278,4021):(-4520,3590), (-3608,4004):(-3485,4030)}
    still={(3530,7120),(3627,7512),(-3840,4112),(-3408,4112)}
    removed = []
    for p in s.props:
        tag=p.get('_garden')
        x,y,z=p['origin']
        if p['kind']=='understory':
            if tag==parks['school'] or (tag==parks['fan'] and x>2890 and 5740<y<7540):
                removed.append(id(p))
            continue
        if p['kind']!='tree' or ((x,y) not in moves and (x,y) not in still):
            continue
        x,y=moves.get((x,y),(x,y))
        p['origin']=[x,y,1]
        r=10 if 'small' in p['model'] or 'dry' in p['model'] else 13
        s.box(x-r,y-r,0,x+r,y+r,140,HIDE,structural=True)
        # A dark octagonal well around each tree, with a narrow cast rim.
        f=_Frame(s,x,y,0)
        f.lathe(0,0,0,[(1,30,'rd_cast'),(6,30,'rd_cast'),(6,25,'wr_zinc'),
                       (3,25,'rd_nose')],8,vertical=True,ends=False)
        s.facet([(x+25*cos(tau*i/8),y-25*sin(tau*i/8),3) for i in range(8)],'rd_bed')
    if removed:
        ids=set(removed)
        s.props[:]=[p for p in s.props if id(p) not in ids]


def _porch(s):
    """A six-post rain pavilion on the broad shoulder of the bend."""
    x,y=3176,6752
    f=_Frame(s,x,y,0)
    def ring(r,z):
        return [f.pt(r*cos(tau*i/6),r*sin(tau*i/6),z) for i in range(6)]
    def wrap(a,b,key):
        for i in range(6):
            s.facet([a[i-1],b[i-1],b[i],a[i]],key)
    base,seat=ring(117,0),ring(117,7)
    wrap(base,seat,'rd_nose')
    s.facet(seat[::-1],'rd_granite')
    for half in (base[:4],base[3:]+base[:1]):
        shaped(s,[q[:2] for q in half],0,7,ground=True)
    low,lip,slope,ridge=ring(121,131),ring(121,137),ring(71,153),ring(12,178)
    s.facet(low,'wr_oak')
    wrap(low,lip,'so_rib')
    wrap(lip,slope,'roof')
    wrap(slope,ridge,'roof')
    s.facet(ridge[::-1],'silver')
    f.lathe(0,0,178,[(0,8,'iron'),(5,8,'iron'),(12,3,'wr_zinc')],6,vertical=True)
    for u,v,_ in ring(100,7):
        q=_Frame(s,round(u),round(v),0)
        q.box(-8,-8,7,8,8,20,'rd_nose','rd_granite')
        q.box(-5,-5,20,5,5,121,'wr_oak')
        q.box(-9,-9,121,9,9,131,'so_redwall')
        s.box(q.x-7,q.y-7,0,q.x+7,q.y+7,131,HIDE,structural=True)
    # One dry bench and two open bays to either side of it.
    for dy in (-50,50):
        f.box(-74,dy-5,7,-54,dy+5,22,'rd_cast')
    for x0 in (-74,-67,-60):
        f.box(x0,-61,22,x0+6,61,26,'wr_oak')
    s.box(x-74,y-61,0,x-54,y+61,26,HIDE,structural=True)
    f.box(-25,-7,127,25,7,131,'iron')
    f.box(-22,-5,125,22,5,127,'tube')
    s.pools.append((x,y,108,(132,109,77),305))


def _fan(s, edges):
    edges=sorted(edges,key=lambda r:-r[0][1])
    old=[edges[0][0],*[b for a,b in edges]]
    inset=[(3440,7510),(3090,6920),(2900,6230)]
    plaza=geo.Polygon(old+inset[::-1])
    _trim_bank(s,plaza)
    _pave(s,plaza,'rd_path')
    _landing(s,*edges[0],68,228)
    _landing(s,*edges[-1],38,290)
    rear=[old[0],*inset,old[-1]]
    for a,b in zip(rear,rear[1:]):
        beam(s,a,b,14,0,124,extra=4)
        wall(s,a,b,27,125,'scare_rd_park')
        # Low masonry retains the existing planted slope under the rail.
        dx,dy=b[0]-a[0],b[1]-a[1]
        t=7/dist(a,b)
        p=(a[0]-t*dy,a[1]+t*dx)
        q=(b[0]-t*dy,b[1]+t*dx)
        wall(s,q,p,0,27,'rd_cast')
        wall(s,(a[0]+t*dy,a[1]-t*dx),(b[0]+t*dy,b[1]-t*dx),0,27,'rd_cast')
        band(s,a,b,15,27,'rd_nose')
    for x,y in inset:
        _Frame(s,x,y,0).box(-10,-10,0,10,10,27.5,'rd_cast','rd_nose')
    _porch(s)


def _chess(s,x,y):
    f=_Frame(s,x,y,0)
    f.box(-20,-20,1,20,20,8,'rd_nose')
    f.box(-12,-12,8,12,12,31,'rd_cast')
    f.box(-32,-32,31,32,32,37,'rd_cast','rd_granite')
    s.box(x-32,y-32,0,x+32,y+32,37,HIDE,structural=True)
    # Engraved Chinese chess board. Interrupt the interior files at the river.
    def mark(a,b,z):
        band(s,f.pt(*a)[:2],f.pt(*b)[:2],0.58,z,'black')
    for j in range(10):
        y=j*5-22.5
        mark((-20,y),(20,y),37.21)
    for x in range(-20,21,5):
        if abs(x)==20:
            mark((x,-22.5),(x,22.5),37.24)
        else:
            for j in (-1,1):
                mark((x,2.5*j),(x,22.5*j),37.24)
    for j in (-1,1):
        for i in (-1,1):
            mark((i*5,j*12.5),(-i*5,j*22.5),37.27+i*.01)
    for a,b in ((-15,7.5),(10,17.5),(0,-12.5),(5,-2.5),(-5,-22.5),(-26,3)):
        k='ws_actred' if b>0 else 'iron'
        f.lathe(a,b,37,[(0,2.25,k),(1.7,2.25,k)],8,vertical=True,ends=False)
        s.facet([f.pt(a+2.25*cos(tau*i/8),b-2.25*sin(tau*i/8),38.7)
                 for i in range(8)],k)
    for x,y in ((0,61),(0,-61),(61,0),(-61,0)):
        f.box(x-9,y-9,1,x+9,y+9,18,'rd_cast')
        f.box(x-13,y-13,18,x+13,y+13,23,'rd_nose','rd_granite')
        s.box(f.x+x-13,f.y+y-13,0,f.x+x+13,f.y+y+13,23,HIDE,structural=True)


def _waiting(s):
    """A cantilever roof keeps the shared walking line free of front posts."""
    f=_Frame(s,-3840,3842,12.8)
    # Four curved strips, two real faces per strip. Run the seams and
    # oversailing end bands along exactly the same pitched sections.
    arc=[(-103,130),(-76,145),(-23,159),(34,159),(99,140)]
    def edge(u,v,z):
        return f.pt(u,v,z)
    for (v,z),(w,h) in zip(arc,arc[1:]):
        a,b,c,d=(edge(-302,v,z),edge(302,v,z),edge(302,w,h),edge(-302,w,h))
        A,B,C,D=(edge(-302,v,z+4),edge(302,v,z+4),edge(302,w,h+4),edge(-302,w,h+4))
        s.facet((a,b,c,d),'nic_siding')
        s.facet((D,C,B,A),'bike_roof')
        s.facet((d,D,A,a),'wr_zinc')
        s.facet((b,B,C,c),'wr_zinc')
        for u in range(-288,289,96):
            f.bar((u,v,z-2),(u,w,h-2),3.5,'iron',4)
    for v,z in (arc[0],arc[-1]):
        f.box(-304,v-3,z-6,304,v+3,z+5,'wr_zinc')
    # Capped concrete feet, tubular posts, haunches and a gutter.
    for u in (-288,-96,96,288):
        f.box(u-10,61,0,u+10,81,15,'rd_cast','rd_nose')
        f.box(u-7,64,15,u+7,78,147,'ws_seagreen')
        f.bar((u,71,99),(u,-44,150),4.5,'wr_zinc',4)
        f.bar((u,71,121),(u,96,138),3.5,'iron',4)
        shaped(s,[f.pt(u+a,71+b)[:2] for a,b in ((-8,-8),(8,-8),(8,8),(-8,8))],0,147)
    f.box(-301,60,144,301,75,148,'iron')
    f.box(-301,-34,148,301,-24,155,'iron')
    for u in (-192,192):
        f.box(u-54,-32,143,u+54,-25,148,'iron')
        f.box(u-51,-31,141,u+51,-26,143,'tube' if u>0 else 'silver')
    s.pools.append((*f.pt(192,-29,122),(106,119,126),302))
    # Benches set against the two outer bays. The middle one stays open.
    for u in (-192,192):
        for v in (37,44,51,58):
            f.box(u-76,v,19,u+76,v+6,23,'wr_oak')
        for a in (u-62,u+62):
            f.box(a-4,39,0,a+4,67,19,'rd_cast')
            f.box(a-2,64,12,a+2,68,47,'iron')
        for h in (27,34,41):
            f.box(u-76,60,h,u+76,64,h+6,'wr_oak')
        shaped(s,[f.pt(u+a,b)[:2] for a,b in ((-76,37),(76,37),(76,67),(-76,67))],0,23)
        shaped(s,[f.pt(u+a,b)[:2] for a,b in ((-76,59),(76,59),(76,67),(-76,67))],23,47)
    # A low two-sided island separates the covered footpath from the road.
    # Leave both short ends open and the central aisle at least 99 HU wide.
    f.box(-129,-108,0,129,-63,10,'rd_nose')
    f.box(-125,-105,10,125,-66,45,'brick')
    f.box(-130,-108,45,130,-63,50,'rd_cast','rd_granite')
    shaped(s,[f.pt(a,b)[:2] for a,b in ((-128,-107),(128,-107),(128,-64),(-128,-64))],0,50)
    for u in (-114,0,114):
        f.box(u-3,-89,50,u+3,-82,79,'iron')
    for z,m in ((55,'ws_seagreen'),(67,'wr_oak')):
        f.box(-121,-82,z,121,-78,z+10,m)
        f.box(-121,-93,z,121,-89,z+10,m)
    shaped(s,[f.pt(a,b)[:2] for a,b in ((-121,-92),(121,-92),(121,-79),(-121,-79))],50,78)


def _school(s, edges):
    """Open the full southern face of the garden by the school, retaining
    its two side returns. Close the back along the inside of the old cut.
    """
    edges=sorted(edges,key=lambda r:-r[0][0])
    front=[edges[0][0],*[b for a,b in edges]]
    a,b=(-4668.48,3766),(-3732,4218)
    apron=geo.Polygon(front+[(-4627,3483),(-4668,3569),a,b,
                             (-3104,4192),(-2999,4083)])
    _pave(s,apron)
    # The old emergency screens stop against the back of this planting
    # strip. A real wall keeps the newly accessible side inside the cordon.
    _landing(s,*edges[0],42,230)
    _landing(s,*edges[-1],500,290)
    f=_Frame(s,*a,degrees(atan2(b[1]-a[1],b[0]-a[0])))
    w=dist(a,b)
    f.box(0,-8,0,w,8,16,'rd_nose')
    f.box(0,-7,16,w,7,100,'so_redwall')
    f.box(0,-10,100,w,10,106,'rd_cast','rd_granite')
    beam(s,a,b,15,0,106,extra=2)
    for i in range(1,6):
        u=w*i/6
        f.box(u-9,-12,0,u+9,12,106,'rd_cast')
        f.box(u-12,-14,106,u+12,14,111,'rd_nose')
    _waiting(s)
    _chess(s,-4342,3654)


def install(s):
    if s.chapter!=4 or hasattr(s,'diagonal_street'):
        return
    old=s.group,s.tier
    try:
        s.group,s.tier='diagonal_street',0
        edges,parks=_cut(s)
        _fan(s,edges['fan'])
        _school(s,edges['school'])
        _trees(s,parks)
        s.diagonal_street=parks
    finally:
        s.group,s.tier=old
