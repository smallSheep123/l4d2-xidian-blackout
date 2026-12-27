"""Ground-level street seams, in the chapter's own HU frame.

Re-cut the temporary panels themselves. A replacement passes through
cordon.mark, the exact same function that emits its visible steel or chain link,
stock models and collision prism. Do not insert remote clip boxes.
"""
from math import dist
from random import Random

import shapely as geo
from shapely import LineString, MultiPoint, Point, Polygon, box
from shapely.ops import substring

from source import HIDE, collision_brush
from . import cordon, closures
from .planar import parts, wall


def _shape(o,pad=0):
    x,y,_,X,Y,_=o.b
    verts=getattr(o,'quad',())
    if not verts:return box(x-pad,y-pad,X+pad,Y+pad)
    if not pad:return Polygon(verts)
    # Survivors have axis-aligned square hulls, even at oblique curb returns.
    return MultiPoint([(u+a,v+b) for u,v in verts for a in (-pad,pad)
                       for b in (-pad,pad)]).convex_hull


def _buildings(s):
    """Only full-height, opaque masses. Never trim to a cabinet or vehicle."""
    blocks=[]
    for o in s.boxes:
        x,y,z,X,Y,h=o.b
        if z>12 or h<121 or min(X-x,Y-y)<36:continue
        if o.group in ('site','closures','detour','streets','garden_edge',
                       'fence_line','water','traffic','shared_lawns','public_furniture'):continue
        if o.owner or getattr(o,'base',False) or getattr(o,'pave',False):continue
        if all(m==HIDE for m in o.mats) or not collision_brush(o):continue
        blocks.append(_shape(o))
    return geo.union_all(blocks)


def _original(s):
    # Retain the same random stream for each original panel, independently
    # of how many neighbours have been shortened/replaced.
    rng=Random(s.chapter*9227)
    fences=[]
    for a,b,k in s.cordon:
        if dist(a,b)>=220:rng.randrange(7)
        fences.append((a,b,k,rng.randrange(40000),None))
    div=[(a,b,closures.DIVERT[s.chapter][i][0],i*991+s.chapter,i)
         for a,b,i in s.shuts]
    return fences,div


def _layout(s,fences,div):
    # Local road right-of-way. Keep a full vehicular lane beyond the campus
    # frontage. Match BOTH ends before changing a run in future layouts.
    loc=lambda p:tuple(map(round,p))
    key={loc(a):loc(b) for a,b,*_ in fences}
    changes={}
    if s.chapter==2 and tuple(s.campus_origin)==(41776,16368):
        # Southern service road, between two splayed 124 HU garden fences.
        # The two anchors are on the respective steel rails at X=3276.
        fences.append(((3276,-6915),(3276,-6434),'wire',12165,None))
    if s.chapter==15 and tuple(s.campus_origin)==(3248,40960):
        # The previous fence ended inside two cars. Neither the car roof
        # nor a physics body moved by a Tank is a reliable fence. Use the
        # clear stripe between the two parking rows, away from all fuel cans.
        detour=[(2876,6704),(2876,5345),(2876,5225),(2876,-252),(2877,-372),(2972,-1772)]
        if all(key.get(detour[i])==detour[i+1] for i in (0,2,4)):
            changes[detour[0]]=(detour[0],(2972,5520))
            changes[detour[2]]=((2972,5520),(2972,-596))
            changes[detour[4]]=((2972,-596),detour[5])
    return [(*changes.get(loc(a),(a,b)),*meta) for a,b,*meta in fences],div


def _cut(rows,mask,lap=2):
    """Trim at facade faces with a two-HU socket for numerical rounding."""
    for row in rows:
        a,b,*meta=row
        path=LineString([a,b])
        if not mask.intersects(path):
            yield row
            continue
        for run in parts(path.difference(mask),LineString):
            if run.length<1:continue
            lo=path.project(Point(run.coords[0]))
            hi=path.project(Point(run.coords[-1]))
            start=path.interpolate(max(0,min(lo,hi)-lap))
            end=path.interpolate(min(path.length,max(lo,hi)+lap))
            yield start.coords[0],end.coords[0],*meta


def _objects(s):
    """Full vehicle clusters include all three body hulls and both bumpers."""
    groups={'traffic','public_furniture','shared_lawns','grove'}
    for o in s.boxes:
        if o.group in groups and o.b[2]<125 and o.b[5]>20 and collision_brush(o):
            yield _shape(o)
    for l,b,z,r,t,h in s.car_hulls:
        yield box(l,b,r,t)


def _recesses(s,rows):
    """Detour around parked cars and fixed street furniture without moving it.

    A previous clearance pass may have made two panel ends *inside* the same
    car. Operate on the pair together. Only replace an unambiguous pair of
    crossings on one barrier, never close an arbitrary hole at a junction.
    """
    if not rows:return rows
    lines=geo.STRtree([LineString([a,b]) for a,b,*_ in rows])
    footprints=geo.union_all([p.buffer(23,join_style='mitre') for p in _objects(s)])
    guide=LineString([q[:2] for q in s.walk])
    for f in parts(footprints):
        if not len(lines.query(f.buffer(-17),predicate='intersects')):continue
        rect=f.minimum_rotated_rectangle
        if not isinstance(rect,Polygon) or rect.length>1750:continue
        rim=LineString(rect.exterior.coords)
        cross=[]
        index=None
        for a,b,kind,seed,k in rows:
            path=LineString([a,b])
            if not path.intersects(rect):continue
            cross.extend(rim.project(v) for v in parts(path.intersection(rim),Point))
            index=k
        if len(cross)!=2:continue
        a,b=sorted(cross)
        arcs=[list(substring(rim,a,b).coords),
              list(substring(rim,b,rim.length).coords)+list(substring(rim,0,a).coords)[1:]]
        possible=[q for q in arcs if len(q)>=2 and LineString(q).distance(guide)>44]
        if not possible:continue
        chosen=min(possible,key=lambda path:LineString(path).length)
        if LineString(chosen).length<1:continue
        rows=list(_cut(rows,rect,0))
        for p,q in zip(chosen,chosen[1:]):
            if dist(p,q)>=1:rows.append((p,q,'mesh',0,index))
    return rows


def _slabs(s):
    """Cap only exposed kerb shoulders and the short returns at bridge joints.

    At a sector cut a long curb sometimes survives a neighbouring pavement
    triangle. Its invisible 39 HU threshold still exists. Give the same
    prism a visible stone top below the original surfacing, without adding a
    second collision floor. Short bridge chords overlap by 4 HU per end.
    """
    walks=[]
    for g,_,p,m in s.surfaces:
        if g=='streets' and m in ('rd_walk','rd_nose'):
            q=Polygon([v[:2] for v in p])
            if q.area>1:walks.append(q if q.is_valid else q.buffer(0))
    index=geo.STRtree(walks)
    nearby=s.cordon_zone.buffer(164)
    geo.prepare(nearby)
    count=0
    old=s.group,s.tier
    s.group,s.tier='street_cap',0
    try:
        for o in s.boxes:
            if not getattr(o,'pave',False) or set(o.mats)!={HIDE}:continue
            is_bridge=o.group=='water' and o.b[5]==11
            if not is_bridge and (o.group!='streets' or o.b[5]!=5):continue
            a=_shape(o)
            if not nearby.intersects(a):continue
            if not is_bridge:
                covers=geo.union_all(index.geometries[index.query(a)])
                gap=a.difference(covers).intersection(nearby).buffer(-1.5)
                if gap.area<145:continue
            h=o.b[5]-.53
            outline=list(geo.orient_polygons(a).exterior.coords)
            s.facet(tuple((*v,h) for v in reversed(outline[:-1])),
                    'rd_slab' if is_bridge else 'rd_walk')
            for p,q in zip(outline,outline[1:]):
                # The original continuous curb has its own outer riser.
                if not is_bridge and dist(p,q)>48:continue
                wall(s,p,q,.2,h,'rd_curb')
            count+=1
    finally:
        s.group,s.tier=old
    return count


def _emit(s,fences,div):
    old=s.group,s.tier
    pick={'closures','detour'}
    s.boxes[:]=[o for o in s.boxes if o.group not in pick]
    s.surfaces[:]=[o for o in s.surfaces if o[0] not in pick]
    s.props[:]=[p for p in s.props if p.get('_group') not in pick]
    s.cordon=[];s.shuts=[]
    from .green_returns import Landscape
    landscape=Landscape(s)
    try:
        for group,rows in (('closures',fences),('detour',div)):
            s.group,s.tier=group,0
            for a,b,k,seed,index in rows:
                if (s.chapter==14 and index is None and 6711<a[0]<6718
                    and 7075<b[0]<7080 and -613<a[1]<-588):
                    # The boundary crosses the middle of the desk in the
                    # duty lobby of #19. Use the existing jambs to close the
                    # inner passage behind it, without outdoor wire inside.
                    a,b=(6716,-256),(7076,-256)
                    s.box(6716,-262,6,7076,-250,130,'iron',structural=True,
                          sides={2:'shutters',3:'shutters'},mode='fit')
                    s.box(6716,-267,130,7076,-245,138,'wc_metal',structural=True)
                    s.box(6893,-265,6,6899,-262,130,'iron').visual_only=True
                    k='solid'
                elif index is None and landscape.run(a,b,k,seed):k='planted'
                else:cordon.mark(s,a,b,k,seed,H=128 if k=='mesh' else 145)
                if index is None:s.cordon.append((a,b,k))
                else:s.shuts.append((a,b,index))
    finally:
        s.group,s.tier=old


def _install(s,layout):
    before=_original(s)
    mask=_buildings(s)
    geo.prepare(mask)
    def overlap(rows):
        return round(sum(mask.intersection(LineString([a,b])).length
                         for group in rows for a,b,*_ in group),1)
    previous=overlap(before)
    fences,div=layout(s,*before)
    corrected=list(_cut(_recesses(s,fences),mask)),list(_cut(_recesses(s,div),mask))
    _emit(s,*corrected)
    s.street_report=dict(wall_before=previous,wall_after=overlap(corrected),slabs=_slabs(s))


def install(s):
    """Called after scenario.residents and before scenario.plan_course."""
    if hasattr(s,'street_report'):return
    # These props predate the sector boundary. Move the case with its
    # papers and the parked hatchback with its glass and both hulls.
    if s.chapter==3:
        for p in s.props:
            x,y,z=p['origin']
            if (p['kind'],x,y) in (('opencase',2944,-2524),('papers',2944,-2560)):
                p['origin']=[x,y+53,z]
    if s.chapter==12:
        for p in s.props:
            if p['kind'] in ('car','glass') and tuple(p['origin'][:2])==(6531,6084):
                p['origin']=[6549,6084,p['origin'][2]]
        for o in s.boxes:
            l,b,z,r,t,h=o.b
            if o.group=='traffic' and (l,b) in ((6495,6052),(6497,5999)):
                o.b=(l+18,b,z,r+18,t,h)
                o.quad=tuple((x+18,y) for x,y in o.quad)
    if s.chapter==1:
        from . import firststreet
        firststreet.install(s)
    else:
        _install(s,_layout)


def audit(s,*,threshold=64):
    """Read-only checks after pathfinding. Coordinates are local HU.

    A planar escape is a red flag for inspection, not a simulation of jumps:
    ignore objects up to threshold HU high, including parked cars, and compare
    the route side of each cordon with the component at the edge of the cut.
    A closed courtyard wholly inside the cut is not an escape. Only inspect
    static exterior rails, not dynamic changes caused by the Director.
    """
    from .transition_check import check_course

    walls=geo.union_all([_shape(o,16) for o in s.boxes
                         if o.b[2]<69 and o.b[5]>threshold
                         and not getattr(o,'base',False) and collision_brush(o)])
    rim=box(*s.bounds)
    path=LineString([p[:2] for p in s.course])
    geo.prepare(path)
    inside=geo.union_all([p for p in parts(s.cordon_zone.difference(walls))
                          if path.intersects(p)])
    outside=geo.union_all([p for p in parts(rim.difference(s.cordon_zone).difference(walls))
                           if p.distance(rim.boundary)<.01])
    openings=[]
    if not inside.is_empty and not outside.is_empty:
        seam=outside.boundary.intersection(s.cordon_zone.boundary.buffer(.01))
        cut=geo.line_merge(inside.boundary.buffer(.01).intersection(seam))
        openings=[(round(l.length,2),tuple(round(q) for q in l.bounds))
                  for l in parts(cut,LineString) if l.length>1]

    fixed=geo.STRtree(list(_objects(s)))
    crossing=[]
    for a,b,_ in s.cordon+s.shuts:
        line=LineString([a,b])
        for i in fixed.query(line,predicate='intersects'):
            if line.intersection(fixed.geometries[i]).length>2:
                crossing.append(tuple(round(q) for q in fixed.geometries[i].bounds))
    route=check_course(s,step=4)
    flights=0
    samples=0
    failed=[]
    for f in s.upper:
        if not f.get('outdoor') and f.get('_group') not in ('sport','hall'):continue
        for x,y,dx,dy,w,n,run,rise in f.get('stairs',()):
            flights+=1
            for side in (-.22,0,.22):
                # Height reference changes when the leading face of the
                # 32-HU player hull first touches each tread.
                pts=[(x+dx*(i*run-16)-dy*side*w, y+dy*(i*run-16)+dx*side*w,
                      f['z']+(i-n)*rise) for i in range(n+1)]
                result=check_course(s,pts,step=4)
                samples+=result['samples']
                if result['segments']:failed.append((x,y,side,result['segments']))
    return dict(chapter=s.chapter,openings=openings,crossing=crossing,
                samples=route['samples'],obstructions=route['segments'],flights=flights,
                stair_samples=samples,stair_checks=failed)
