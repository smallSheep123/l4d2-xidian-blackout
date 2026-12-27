"""Open planted streets and keep the limit at the back of the landscape.

The survey uses unbroken rings to reserve land when laying out streets. They
are NOT physical railings around every lawn. In a playable sector keep the
court nets, waterside guards, independent yard fronts and gatehouses. Give
others a walkable foreground running between the actual trees. Only continue
the exterior chapter boundary where it was formerly hidden in a closed plot.
"""
from collections import Counter,defaultdict
from math import cos,sin,hypot,floor,ceil,dist,atan2,degrees
from random import Random

import shapely as geo
from shapely import box, Polygon, LineString, Point
from shapely.affinity import affine_transform
from source import HIDE,collision_brush
from .planar import beam,band,wall,parts,join,walk
from .barrier_details import _axis,_outline

MESH=('scare_rd_wire','scare_rd_park')
PATH_LAMPS={(6612,23311):489,(8052,22902):270,(13177,19460):998}


def _pair(s):
    """Pair individual meshes with their actual brush, including clipped
    sector copies. Leave masonry yards and school porches in their slots.
    """
    ox,oy=s.campus_origin
    records=[(o,_axis(o,4)) for o in s.boxes if o.group=='garden_edge' and hasattr(o,'park')]
    search=geo.STRtree([LineString(p) for o,p in records])
    drop=set()
    keep=[]
    lamps=[]
    pins=set()
    stats=Counter()
    parks=set()
    for row in s.surfaces:
        g,t,p,m=row
        if g!='garden_edge' or m not in MESH:
            keep.append(row)
            continue
        a=p[0][:2]
        b=max((v[:2] for v in p),key=lambda v:dist(v,a))
        k=round(a[0]+ox),round(a[1]+oy)
        key=None
        for i in search.query(Point(*a),predicate='dwithin',distance=2):
            o,(c,d)=records[i]
            if max(min(dist(u,a),dist(u,b)) for u in (c,d))>1.35:continue
            if min(dist(a,c)+dist(b,d),dist(a,d)+dist(b,c))>2.7:continue
            key=i
            break
        if key is None:
            keep.append(row)
            continue
        o,_=records[key]
        if s.chapter==6 and k in PATH_LAMPS:lamps.append((a,b,PATH_LAMPS[k],k))
        parks.add(o.park)
        drop.add(id(o))
        stats['panels']+=1
        stats['length']+=dist(a,b)
        pins.update((a,b))
    verts=geo.STRtree([Point(p) for p in pins])
    def retain(o):
        if id(o) in drop:return False
        if o.group=='garden_edge' and 'xdu/rd_post' in o.mats:
            l,b,_,r,t,_=o.b
            if len(verts.query(Point((l+r)/2,(b+t)/2),predicate='dwithin',distance=1.55)):return False
        return True
    s.boxes[:]=[o for o in s.boxes if retain(o)]
    s.surfaces[:]=keep
    s.wood_lamps=lamps
    return parks,stats


def _ridges(s,plots,stats):
    # Orient the survey perimeter so the playable land is to the left of
    # each segment including rings around completely separate islands.
    zone=geo.orient_polygons(s.cordon_zone)
    inc=zone.buffer(18,quad_segs=1)
    lim=box(*s.bounds).buffer(-110)
    outer=join([p for k,p in plots.items() if p.intersects(inc)])
    old=join([LineString((a,b)) for a,b,kind in s.cordon]).buffer(5,quad_segs=1)
    cover=outer.buffer(49,quad_segs=1).intersection(lim).difference(old)
    routes=[]
    for loop in (zone.exterior,*zone.interiors):
        line=LineString(loop.coords)
        for row in parts(line.intersection(cover),LineString):
            if row.length<.6:continue
            routes.append(row)
    return routes


def _rise(s,row,index,stats,*,two_sided=False):
    """Two stepped solids fitted into a steep planted bank. The slope on
    the playable side is too steep to jump. Tree crowns break up the crest.
    At a normal map edge the back falls into a closed plot. Returns at
    openable gates are accessible from BOTH sides and need the reverse
    slope, its toe and its exposed cross-section to stop a survivor too.
    """
    rng=Random(index+61587)
    report=0
    front='rd_bed' if index%5 in (2,4) else 'rd_moss'
    top='rd_shadow' if index%3 else 'rd_verge'
    for x,y,X,Y,W,u,v in walk(list(row.coords)):
        if W<.6:continue
        def at(d,q=0):return x+d*u-q*v,y+d*v+q*u
        def crest(x,y):return 102+9*sin(.0061*x+.011*y)+6*sin(.0177*x-.004*y)
        # A narrow stone foot keeps feet and thrown items clear of the soil
        # mesh. The two physical steps follow the steep rise of the bank.
        edge=beam(s,at(0),at(W),21,0,93,extra=5)
        foot=beam(s,at(0,13),at(W,13),20,0,39,extra=3)
        if edge:edge.bank=True
        if foot:foot.bank=True
        if two_sided:
            # Negative offsets are behind the crown. Short overlapping,
            # oblique prisms follow the planting, even at the cut ends.
            # The rear stone edging projects exactly as far as its solid.
            # Extending the front wall in an AABB would block the gate.
            for lo,hi,height in ((-63,-9,95),(-87,-61,64),(-109,-85,26)):
                mid=(lo+hi)/2
                back=beam(s,at(0,mid),at(W,mid),hi-lo,0,height,extra=.5)
                back.bank=True
                back.bank_reverse=True
        cuts=max(1,ceil(W/276))
        def section(d):
            a,b=at(d)
            h=crest(a,b)
            profile=((23,-1),(21,22),(6,h-19),(-12,h),(-62,h-6))
            if two_sided:
                profile+=((-99,26),(-109,26),(-109,-1))
            else:
                profile+=((-112,0),)
            return tuple((*at(d,width),z) for width,z in profile)
        finishes=('rd_cast',front,'rd_moss',top,'rd_shadow')
        if two_sided:finishes+=('rd_nose','rd_cast')
        a=section(0)
        for j in range(1,cuts+1):
            b=section(W*j/cuts)
            for k,m in enumerate(finishes):
                f=(a[k],b[k],b[k+1],a[k+1])
                if k in (1,4):
                    s.facet(f[:3],m)
                    s.facet((f[0],f[2],f[3]),m)
                else:s.facet(f,m)
            a=b
        for d in (0,W):
            end=section(d)
            if two_sided:
                # The lower return is concave. Close the cap as two
                # convex faces so the edge of the coping cannot be seen through.
                for cap,mat in ((end[:6]+(end[7],),'rd_bed'),(end[5:],'rd_cast')):
                    s.facet(cap[::-1] if d else cap,mat)
            else:s.facet(end[::-1] if d else end,'rd_bed')
        # Leaf masses interrupt long views, not the approach. Branches
        # are soft. The physical stone and earth are the obstruction.
        d=rng.uniform(61,236)
        while d<W-44:
            a,b=at(d,rng.uniform(-37,6))
            model=rng.choice(('shrub_small','tree_base_bushes01','tree_base_bushes02'))
            s.prop('understory','models/props_foliage/'+model+'.mdl',
                   round(a),round(b),round(crest(a,b)-13),rng.randrange(360))
            d+=rng.uniform(137,318)
        report+=W
    stats['back']+=round(report)


def _planting(s,plots,stats):
    zone=s.cordon_zone.buffer(80,quad_segs=1)
    lawn=join([p for p in plots.values() if p.intersects(zone)]).intersection(zone)
    if lawn.is_empty:return
    # Berm triangles from the backdrop used to sit over a closed volume.
    # Anything that can be walked on needs a real, matching floor instead.
    mask=lawn.buffer(40,quad_segs=1)
    geo.prepare(mask)
    keep=[]
    trimmed=[]
    for row in s.surfaces:
        g,t,p,m=row
        if g=='berm' and mask.intersects(Polygon(p)):
            trimmed.append(Polygon(p))
            continue
        keep.append(row)
    s.surfaces[:]=keep
    stats['regraded']=len(trimmed)
    moved=geo.STRtree(trimmed)
    active=geo.STRtree([Polygon(_outline(o)) for o in s.boxes if collision_brush(o)
                 and o.b[2]<76 and o.b[5]>19 and not getattr(o,'base',False)])
    trees=[]
    geo.prepare(lawn)
    for p in s.props:
        if '_garden' not in p:continue
        x,y,z=p['origin']
        if z>0 and len(moved.query(Point(x,y),predicate='intersects')):p['origin']=[x,y,0]
        if not geo.covers(lawn,Point(x,y)) or p['kind'] not in ('woodline','tree','pine','cherry'):continue
        if p['kind']=='woodline':
            p.update(kind='tree',model='models/props_foliage/tree_deciduous_01a.mdl')
        p['origin']=[x,y,0]
        if len(active.query(Point(x,y),predicate='dwithin',distance=13)):continue
        r=9 if 'small' in p['model'] or 'dry' in p['model'] else 12
        q=s.box(x-r,y-r,0,x+r,y+r,152,HIDE,structural=True)
        q.trunk=True
        trees.append((x,y))
    stats['trunks']=len(trees)


def _gaps(s):
    from .grade import Ground
    import numpy as np
    from scipy.ndimage import binary_propagation
    grid=Ground(s,s.bounds,margin=7)
    zone=geo.orient_polygons(s.cordon_zone)
    geo.prepare(zone)
    free=grid.free&geo.contains_xy(zone,grid.xc[None,:],grid.yc[:,None])
    seed=np.zeros_like(free)
    for x,y,*rest in [s.start,s.end,*s.walk]:
        j,i=grid.coord(x,y)
        seed[j-2:j+3,i-2:i+3]=True
    live=binary_propagation(seed&free,mask=free)
    out=grid.free&~free
    touch=np.zeros_like(live)
    # Actual edges connecting a usable sector to the outer backdrop.
    for axis in (0,1):
        for step in (-1,1):
            touch|=live&np.roll(out,step,axis)
    if not np.any(touch):return []
    j,i=np.where(touch)
    mask=geo.union_all(geo.box(grid.xc[i]-19,grid.yc[j]-19,grid.xc[i]+19,grid.yc[j]+19))
    return [p for loop in (zone.exterior,*zone.interiors)
            for p in parts(LineString(loop.coords).intersection(mask),LineString) if p.length>1]


def _portals(s,stats):
    """An old park edge could close off even the far side of a road.
    Cap these newly opened back streets where they leave the sector.
    """
    for i,p in enumerate(_gaps(s)):
        # Three authored street returns in chapter 1 run beyond the rough
        # crop line and then close at the edges of the E and G facades.
        if s.chapter==1 and p.centroid.x>0:continue
        stats['service_ends']+=1
        _rise(s,p,i+400,stats)


def prefer_walks(s,g):
    """Weight only the sketched itinerary. The exported NAVs stay open
    on both sides, also for a human team taking a shortcut across grass.
    """
    if not hasattr(s,'lawns') or s.lawns.is_empty:return
    import numpy as np
    from scipy.sparse import csr_matrix
    C=g.center
    A,B=g.edges.T
    t=(C[A]+C[B])*.5
    lawn=s.lawns
    geo.prepare(lawn)
    hits=(t[:,2]<13)&geo.contains_xy(lawn,t[:,0],t[:,1])
    if not np.any(hits):return
    w=g.cost.copy()
    w[hits]*=2.65
    g.graph=csr_matrix((w,(A,B)),shape=g.graph.shape)


def install(s):
    if not hasattr(s,'land_plots') or hasattr(s,'commons'):return
    old=s.group,s.tier
    try:
        ids,stats=_pair(s)
        ox,oy=s.campus_origin
        plots={k:affine_transform(s.land_plots[k],[48,0,0,48,-ox,-oy]) for k in sorted(ids)}
        s.group,s.tier='park_back',0
        for i,p in enumerate(_ridges(s,plots,stats)):_rise(s,p,i,stats)
        s.group='park_tree'
        _planting(s,plots,stats)
        s.lawns=join(plots.values()).intersection(s.cordon_zone)
        s.group='park_back'
        _portals(s,stats)
        s.commons=dict(stats)
        s.commons['plots']=len(plots)
        s.commons['length']=round(stats['length'])
        del s.land_plots
    finally:s.group,s.tier=old

