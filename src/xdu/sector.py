"""Select and translate a continuous piece of the surveyed campus for Source.

This builds locally centred, bounded sectors. No hallway, gate, grass edge or
upper deck is moved to make a route fit. Only the transfer rooms, quarantine
barriers and director/transition entities belong to a specific chapter.
"""
import math
from collections import Counter
from itertools import chain
from shapely import box,Point,LineString,Polygon
import shapely as geo
import numpy as np
import curves
from source import HIDE,SKY,decoration,prop_stream,collision_brush,quad_slices
from .world import Atlas,CORES,xy,offset
from .legacy import shifted,shifted_poly,shifted_prop,shifted_floor,shifted_ent
from .chapters import ROOMS,chapter
from . import alarms,shelter
from .planar import shaped,beam,parts

# A played building is brought in as a single unit with its scripts, contents
# and all floors. A neighbouring non-interactive core gets its closed exterior.
SHELLS={'a':'campus','b':'windows','c':'campus','d':'windows','e':'campus',
        'f':'windows','g':'windows','lib':'faculty','admin':'campus','xy1':'faculty','xy2':'campus'}
RADIUS={1:.68,4:.60,5:.65,9:.57,11:.65,14:.61,15:1.07}
SPORT={'sport','swim','mus'}
CAMPUS={'d','e','f'}
BROAD={'fence_line','garden_edge','streets','roadpaint','grove','berm','public_furniture'}

class Index:
    """Record bounding geometries once, keep the original authoring order."""
    def __init__(self,a):
        self.a=a
        def limits(q):
            x,y,z=zip(*q)
            return min(x),min(y),max(x),max(y)
        self.ub=np.asarray([(x,y,X,Y) for o in a.boxes for x,y,z,X,Y,Z in [o.b]])
        self.uf=np.asarray([limits(q) for g,t,q,k in a.surfaces])
        self.boxes=geo.STRtree(geo.box(*self.ub.T))
        self.facets=geo.STRtree(geo.box(*self.uf.T))
        self.props=geo.STRtree(geo.points([p['origin'][:2] for p in a.props]))
        self.pools=geo.STRtree(geo.points([p[:2] for p in a.pools]))
    def near(self,tree,regions):
        mask=np.full(len(tree.geometries),len(regions),dtype='uint8')
        for i in reversed(range(len(regions))):
            mask[tree.query(regions[i],predicate='intersects')]=i
        return mask

# Keep the brush, ladder, and sign coordinate frames fixed when shifting
# a checkpoint. Extents still grow if the route needs additional ground.
# The fourth frame extends 40 cells farther west to include all of A1
# and A6. Its local street equipment and alarm use this same frame.
SITE_ORIGINS = {1:(41568,26672),2:(41776,16368),3:(37712,14192),
                4:(24432,1456),5:(10144,12032),6:(7936,26288),7:(14560,31136),8:(20512,24160),
                9:(29696,30736),10:(39616,34336),11:(44592,40656),12:(35232,41664),
                13:(24912,41152),14:(13504,42688),15:(3248,40960)}

def site(s,index,x=0,y=0,*rest):
    """Convert a point authored in a sector to the current chapter frame."""
    ax,ay=SITE_ORIGINS[index]
    ox,oy=s.campus_origin
    return x+ax-ox,y+ay-oy,*rest


# Staging coordinates are fixed to the authored set piece. Re-centre the
# combined neighbourhoods once at export, preserving the 16-HU NAV phase.
FRAMES={
    1:(41568,21328,12356,14500),
    4:(29264,13824,16260,14020),
    5:(10144,21536,12036,15620),
    9:(22016,28992,16148,13828),
    11:(38880,40656,14020,14932),
    14:(17856,42688,15876,10804),
}
def delta(s,site):
    """Offset of a prop authored in another district's local coordinates."""
    x,y=SITE_ORIGINS[site]
    u,v=s.campus_origin
    return x-u,y-v

def crop(path,chapter=None):
    l,b,r,t=path.bounds
    if chapter in FRAMES:
        x,y,u,v=FRAMES[chapter]
        assert max(u,v)<16300 and min(u-max(x-l,r-x),v-max(y-b,t-y))>=550
        return SITE_ORIGINS[chapter],(x-u,y-v,x+u,y+v)
    ox,oy=SITE_ORIGINS.get(chapter,(round((l+r)/32)*16,round((b+t)/32)*16))
    u=min(15868,math.ceil(max(ox-l,r-ox)/16)*16+5628)
    v=min(15868,math.ceil(max(oy-b,t-oy)/16)*16+5628)
    # Keep the signed stair and lobby grid on its authored phase when
    # a shortened approach would have shrunk a small aggregate of cells.
    if chapter==1:
        # Include the complete southern arc of the gym. Retain the same
        # grid phase so the East Gate route still meets the shelters.
        v=max(10732,v)
    if chapter==6:
        # Retain the south bridge's crossing lattice. The room moved
        # into the residential wing, still over 5000 units from the rim.
        v=13692
    if chapter==7:
        v=max(10172,v)
    assert u-max(ox-l,r-ox)>1050 and v-max(oy-b,t-oy)>1050
    # The free grid's coordinate phase is shared with the continuous atlas.
    return (ox,oy),(ox-u-8,oy-v-8,ox+u+8,oy+v+8)

def surround(s):
    # Expand the world hull on the far side only. Retain the same playable
    # NAV lattice: its greedy rectangle decomposition is origin-sensitive.
    l,b,r,t=s.bounds
    ox,oy=s.campus_origin
    if s.chapter==2:b,t=min(b,52*48-oy),max(t,630*48-oy)
    if s.chapter==3:b=min(b,-20*48-oy)
    if s.chapter==7:l=min(l,-ox)
    if s.chapter==12:r=max(r,1001*48-ox)
    if s.chapter==14:b=min(b,596*48-oy)
    s.sky_frame=(l,b,r,t)
    low=min([0]+[v[-1] for v in s.depressions])
    def base(*dims):
        v=s.box(*dims,structural=True)
        v.base=True
    base(l,b,low-224,r,t,low,HIDE)
    top=3968
    base(l-40,b-40,low-224,l,t+40,top,SKY)
    base(r,b-40,low-224,r+40,t+40,top,SKY)
    base(l,b-40,low-224,r,b,top,SKY)
    base(l,t,low-224,r,t+40,top,SKY)
    base(l,b,top,r,t,top+40,SKY)
    plates=[(l,b,r,t)]
    for L,B,R,T,z in s.depressions:
        assert l<L<R<r and b<B<T<t,(s.bounds,s.depressions)
        new=[]
        for x,y,X,Y in plates:
            if x>=R or X<=L or y>=T or Y<=B:new.append((x,y,X,Y));continue
            left,right=max(x,L),min(X,R)
            new.extend([(x,y,left,Y),(right,y,X,Y),(left,y,right,max(y,B)),(left,min(Y,T),right,Y)])
        plates=new
        if z!=low:base(L,B,low,R,T,z,HIDE)
    for x,y,X,Y in plates:
        if x>=X or y>=Y:continue
        if low<0:base(x,y,low,X,Y,0,HIDE)
        # The ground texture and light map stay aligned across sectors. The
        # big sheet beneath the whole map would not resolve tree shadows.
        for left in range(x,X,1440):
            right=min(left+1440,X)
            for bottom in range(y,Y,1440):
                end=min(bottom+1440,Y)
                s.facet(((left,bottom,0),(left,end,0),(right,end,0),(right,bottom,0)),'grass')
    s.bounds3d=(l,b,low-224,r,t,top)

def clip(poly,limits):
    """Clip arbitrary visual polygons, interpolating height at each cut."""
    for k in (0,1,2,3):
        i=k%2
        val=limits[k]
        ok=[p[i]>=val if k<2 else p[i]<=val for p in poly]
        if not any(ok):return ()
        if all(ok):continue
        new=[]
        for n,p in enumerate(poly):
            q=poly[n-1]
            if ok[n-1]!=ok[n]:
                t=(val-q[i])/(p[i]-q[i])
                new.append(tuple(a+(b-a)*t for a,b in zip(q,p)))
            if ok[n]:new.append(p)
        poly=new
    return tuple(poly)

def contained(b,limits):
    return b[0]>=limits[0] and b[1]>=limits[1] and b[2]<=limits[2] and b[3]<=limits[3]

def include(s,o,dx,dy,inside,entities):
    q=shifted(o,dx,dy)
    if o.owner:
        q.owner=entities[id(o.owner)]
    if not inside:
        assert not o.owner
        if hasattr(q,'quad'):
            # The only cross-sector prisms are straight fence and kerb
            # segments. Shorten the centreline rather than cutting a bevel.
            area=Polygon(q.quad)
            coords=list(q.quad)
            if math.dist(coords[0],coords[1])<math.dist(coords[1],coords[2]):coords=coords[1:]+coords[:1]
            a,b,c,d=coords
            x,y=map(lambda p:sum(p)/2,zip(a,d))
            X,Y=map(lambda p:sum(p)/2,zip(b,c))
            w=math.dist(a,d)
            line=LineString([(x,y),(X,Y)]).intersection(box(*s.bounds).buffer(-w*.55))
            if line.geom_type!='LineString' or line.length<2:return
            s.group=q.group;s.tier=q.tier
            beam(s,line.coords[0],line.coords[-1],w,q.b[2],q.b[5],ground=bool(getattr(o,'pave',False)))
            return
        x,y,z,X,Y,Z=q.b
        l,b,r,t=s.bounds
        x=max(x,l);y=max(y,b);X=min(X,r);Y=min(Y,t)
        if x>=X or y>=Y:return
        q.b=x,y,z,X,Y,Z
    if q.tier<0:q.tier=0
    s.boxes.append(q)

def alarm_sites(a,line,rooms,safe=2480):
    options=[]
    for slot,(x,y,z,yaw) in a.alarm_slots.items():
        loc=Point(x,y)
        if any(loc.distance(center)<1170 for center in rooms):continue
        d=line.distance(loc)
        if d<720:options.append((d,line.project(loc),slot))
    keep=[]
    for d,mile,k in sorted(options):
        if any(abs(mile-n)<6200 for n,j in keep):continue
        if not min(mile,line.length-mile)>safe:continue
        keep.append((mile,k))
        if len(keep)==3:break
    return [i for mile,i in keep]

def retain_supports(index,distance,limits,active,path):
    """Keep the supports under distant wings when the sightline cuts a roof.

    A long eave or spanning slab often touches a nearer detail band than
    its end piers do. Only retain matching authored static pieces. Never
    fill an arcade, doorway or underpass with an invented ground-floor slab.
    """
    groups={f.key for f in index.a.footprints if f.h>=120}-active
    roofs={}
    for i in np.flatnonzero(distance<=3):
        o=index.a.boxes[i]
        if o.group not in groups or o.tier!=0 or o.owner:continue
        x,y,z,r,t,h=o.b
        if z<125 or min(r-x,t-y)<74 or max(r-x,t-y)<146:continue
        # Include the setback between a raised parapet and its storefront.
        pad=100 if o.group in ('zc','dc') else 25
        roofs.setdefault(o.group,[]).append((x-pad,y-pad,r+pad,t+pad))
    sight=path.buffer(5550,quad_segs=4)
    geo.prepare(sight)
    for i,o in enumerate(index.a.boxes):
        if o.group not in roofs or o.owner or not o.structural or o.tier not in (-1,0):continue
        x,y,z,r,t,h=o.b
        if distance[i]<3 or (distance[i]==3 and h>=128):continue
        if z>526 or (12<h<91 and z>0):continue
        if o.group=='zc' and 'ht' in active:
            # Complete the front leaf of the north shopping wing and both
            # links across the open ground-floor walk, including the west
            # piers. The lit shop interiors are present in chapter 13.
            if x<22800 and y>=44670 and not any(m=='xdu/vending' for m in o.mats):
                if contained(index.ub[i],limits):distance[i]=2
            continue
        if not contained(index.ub[i],limits):continue
        if not any(x<C and r>A and y<D and t>B for A,B,C,D in roofs[o.group]):continue
        if not sight.intersects(box(x,y,r,t)):continue
        distance[i]=2

def sector(index,r,*,scale=None,locked=False):
    a=index.a
    s=Atlas()
    ch=s.ch=chapter(r['index'])
    s.wide=ch.index in FRAMES
    s.chapter=ch.index
    from .missions import CODE
    s.world.update(mapversion=CODE,message='Signal Lost / '+str(ch.index))
    s.styles=a.styles.copy()
    s.trace=r
    active=set(ch.active)
    x0,y0=xy(*ch.start);x1,y1=xy(*ch.end)
    line=LineString([(x0,y0),*[p[:2] for p in r['walk']],(x1,y1)])
    simple=line.simplify(72,preserve_topology=False)
    (ox,oy),limits=crop(simple,ch.index)
    dx=-ox;dy=-oy
    s.campus_origin=ox,oy
    s.bounds=offset(limits,dx,dy)
    s.start=(x0+dx,y0+dy);s.end=(x1+dx,y1+dy)
    s.land_plots=a.land_plots
    s.guide=LineString([(x+dx,y+dy) for x,y in simple.coords])
    s.walk=[(x+dx,y+dy,z) for x,y,z in r['walk']]
    s.controls=[(x+dx,y+dy,z) for x,y,z in r['actual']]
    s.events=[s.controls[k] for k in r['event_indices']]
    s.alarm_slots={i:(x+dx,y+dy,z,yaw) for i in alarm_sites(a,line,[Point(x0,y0),Point(x1,y1)])
                   for x,y,z,yaw in [a.alarm_slots[i]]}
    scale=RADIUS[ch.index] if scale is None else scale
    # Room for real routes and their flanks first. Fine detailing recedes
    # inside the fog. Each outer band retains its building silhouette.
    bands=[simple.buffer(rad*scale,quad_segs=2) for rad in (1920,2780,3670,4940)]
    s.bands=[geo.transform(b,lambda ar:ar+(dx,dy)) for b in bands]
    for g in bands:geo.prepare(g)
    s.underpasses=[shifted_floor(f,dx,dy) for f in a.underpasses if f['group'] in active]
    s.depressions=[]
    for l,b,x,y,z in a.depressions:
        use=(z in (-180,-68) and 'swim' in active or z==-120 and bands[2].intersects(box(l,b,x,y)) or
             z==-32 and ch.index==15)
        if use and contained((l,b,x,y),limits):s.depressions.append((*offset((l,b,x,y),dx,dy),z))
    sunken=any(t[-1]==-120 for t in s.depressions)
    surround(s)
    entities={}
    for e in a.entities:
        if e.get('_group') not in active:continue
        copy=shifted_ent(e,dx,dy)
        entities[id(e)]=copy
        s.entities.append(copy)
    distance=index.near(index.boxes,bands)
    tower=[i for i,o in enumerate(a.boxes) if getattr(o,'clock_tower',False)]
    if tower and min(distance[i] for i in tower)<=3:
        # A distance band used to end through the clock housing in chapter 8.
        # This must be an all-or-nothing landmark, including both fasciae.
        assert all(contained(index.ub[i],limits) for i in tower)
        distance[tower]=0
    if ch.index==14:
        # The two end courts straddle the last detail band, well inside the
        # sightline from the high windows of 18. Keep entire bearing ranges
        # and their door piers in their atlas positions, even behind the fog.
        for i,o in enumerate(a.boxes):
            if o.group not in ('lv_21','lv_5') or o.tier or not o.structural:continue
            l,b,z,r,t,h=o.b
            if h>=128 and min(r-l,t-b)>=14:
                assert contained(index.ub[i],limits)
                distance[i]=min(3,distance[i])
    if ch.index==4:
        # Tall end walls and glazing at the far end of the residential avenue.
        for i,o in enumerate(a.boxes):
            if o.group in ('south_1434612407','south_1434612409') and o.tier==0:
                if contained(index.ub[i],limits):distance[i]=min(2,distance[i])
    retain_supports(index,distance,limits,active,simple)
    whole_pools=sum(1 for v in s.depressions if v[-1]==-32)==2
    landmark=None
    # Keep the complete garden pond in sight from C24, and the square's
    # south approach from the library cut. These low pieces can cross the
    # last detail band even while the next district is still inside fog.
    gardens={8:'ceremony'}.get(ch.index)
    def needs(g,t,near):
        if ch.index==3 and g=='south_orchard_pool':return False
        if g==gardens and t==0:return True
        if g==landmark and t in (-1,0):return True
        if g=='twin_pools':return whole_pools
        if g=='solar' and ch.index==6:return True
        if t==-1:return g not in active and near<=3
        if t==2:return g in active
        if g=='arena_garden':return sunken
        if g in active and g in CORES:return True
        if t==1:return near==0
        if g in BROAD:return near<=1
        return near<=3
    for i,o in enumerate(a.boxes):
        if getattr(o,'alarm_slot',None) in s.alarm_slots:continue
        near=distance[i]
        if not needs(o.group,o.tier,near):continue
        if o.group=='swim' and 'swim' not in active and hasattr(o,'under'):continue
        if near>=3 and o.tier==0 and o.group not in (landmark,gardens) and o.group not in active and o.group!='arena_garden' and not (ch.index==6 and o.group=='solar') and not (o.group=='twin_pools' and whole_pools):
            if decoration(o) and min(o.b[3]-o.b[0],o.b[4]-o.b[1])<40:continue
            if o.b[5]<128:continue
        include(s,o,dx,dy,contained(index.ub[i],limits),entities)
    s.group='site';s.tier=0
    for k,mat in SHELLS.items():
        if k in active:continue
        x,y,w,d=a.cores[k]
        rect=(x-w//2,y-d//2,x+w//2,y+d//2)
        if not bands[3].intersects(box(*rect)) and not (ch.index==9 and k=="xy1"):continue
        l,b,r,t=offset(rect,dx,dy)
        L,B,R,T=s.bounds
        if l>=R or b>=T or r<=L or t<=B:continue
        s.group=k
        s.box(max(l,L),max(b,B),0,min(r,R),min(t,T),CORES[k][4],mat,sides={5:'roof'},structural=True)
    s.group='site'
    distance=index.near(index.facets,bands)
    for i,(g,t,p,m) in enumerate(a.surfaces):
        if not needs(g,t,distance[i]):continue
        # Low pool surfaces can only be emitted with the depression and
        # coping. Distant set dressing retains roofs, poles and perimeter.
        if g=='twin_pools' and not whole_pools and max(z for x,y,z in p)<64:continue
        if not contained(index.uf[i],limits):
            p=clip(p,limits)
            if len(p)<3:continue
        s.surfaces.append((g,t,shifted_poly(p,dx,dy),m))
    if ch.index==3:
        from . import south_gardens
        south_gardens._pond(s,distant=True)
        s.group='site';s.tier=0
    # Trunks, grass and lamps emerge with the same grading in the two maps.
    distance=index.near(index.props,bands)
    for i,p in enumerate(a.props):
        if p.get('_alarm_slot') in s.alarm_slots:continue
        g,t=p['_group'],p['_tier']
        if g=='twin_pools' and not whole_pools and p['kind'] in ('poolladder','buoy'):continue
        if g=='grove':
            if distance[i]>(2 if p['kind'] in ('tree','woodline','cherry','pine') else 0):continue
        elif g in ('traffic','public_furniture'):
            if distance[i]>int(t==0):continue
        elif not needs(g,t,distance[i]):continue
        x,y,z=p['origin']
        if not contained((x-24,y-24,x+24,y+24),limits):continue
        s.props.append(shifted_prop(p,dx,dy))
    s.pools=[(x+dx,y+dy,z,c,w) for i in sorted(index.pools.query(bands[2],predicate='intersects'))
             for x,y,z,c,w in [a.pools[i]] if contained((x,y,x,y),limits)]
    s.high_lamps=[(x+dx,y+dy,z,c) for x,y,z,c in a.high_lamps if bands[2].contains(Point(x,y))]
    s.upper=[]
    for f in a.upper:
        g=f['_group']
        allow=g in active or g in ('de_walk','ef_walk') and 'e' in active
        if not allow:continue
        assert contained(f['bounds'],limits),f
        s.upper.append(shifted_floor(f,dx,dy))
    s.points=[(name,x+dx,y+dy,yaw,*h) for name,x,y,yaw,*h in a.points
              if bands[0].intersects(Point(x,y)) and a.point_groups.get((name,x,y,yaw,*h)) in active|{None}]
    s.labels=[(k,x+dx,y+dy) for k,x,y in a.labels if bands[2].intersects(Point(x,y))]
    s.spares=[shifted_ent(e,dx,dy) for e in a.spares if e['_group'] in active]
    s.cores={k:(x+dx,y+dy,w,d) for k,(x,y,w,d) in a.cores.items() if k in active}
    from . import incidents
    incidents.vehicles(s)
    s.group='alarm';s.tier=0
    alarms.install(s)
    s.rooms={}
    s.group='shelter'
    for i in (ch.inlet,ch.outlet):
        if i not in ROOMS:continue
        u,v,yaw=ROOMS[i]
        x,y=xy(u,v)
        s.rooms[i]=shelter.build(s,ch.outlet,i,x+dx,y+dy,yaw,locked=locked and ch.outlet==i)
    from . import porches
    porches.install(s)
    for room in s.rooms.values():
        l,b,r,t=room['bounds']
        s.props[:]=[p for p in s.props for x,y,z in [p['origin']]
                    if p.get('_group') not in ('public_furniture','grove') or not (l-12<x<r+12 and b-12<y<t+12 and z<196)]
    s.incoming=s.rooms.get(ch.inlet)
    s.outgoing=s.rooms.get(ch.outlet)
    s.group='scenario'
    return s

def _closed_interiors(s):
    """Omit furnishings behind locked stairs in joined maps.

    Keep the first floor, ceilings, exterior tiers, all entity/door brushes
    and solid shells. No visible street or ground route gets simplified.
    """
    from .stair_gates import accessible
    groups={f['_group'] for f in s.upper if not accessible(f)}
    groups.difference_update(f['_group'] for f in s.upper if accessible(f))
    if not groups:return
    s.surfaces[:]=[(g,t,p,m) for g,t,p,m in s.surfaces
                   if not (g in groups and t==2 and min(v[2] for v in p)>=154)]
    # Omit the matching tier of desk contents, shelving and loose items.
    # Otherwise books and monitors hang in mid-air above the absent desks.
    s.props[:]=[p for p in s.props if not (p['_group'] in groups and
               p['_tier']==2 and p['origin'][2]>=154)]
    # Window frames and door hardware store indices into the brush list.
    mounts=[p for name in ('bay_props','fitting_props') for p in getattr(s,name,())
            if p['wall']>=0]
    walls={p['wall'] for p in mounts}
    kept=[]
    for i,o in enumerate(s.boxes):
        if (i not in walls and o.group in groups and o.tier==2 and o.b[2]>=154
                and not o.owner and decoration(o)):continue
        kept.append(i)
    new_index={old:i for i,old in enumerate(kept)}
    s.boxes[:]=[s.boxes[i] for i in kept]
    for p in mounts:p['wall']=new_index[p['wall']]

def finish(s):
    _closed_interiors(s)
    s.geometry=[(p,m) for g,t,p,m in s.surfaces]
    s.geometry.extend(curves.steps(s))

def census(s):
    brushes=sum(not decoration(o) for o in s.boxes)
    return (len(s.boxes),brushes,len(s.surfaces),len(s.props),sum(prop_stream(p)=='prop_static' for p in s.props),len(s.upper),len(s.entities))

