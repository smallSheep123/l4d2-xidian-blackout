"""Place an uninterrupted cut in its final Source frame.

Furnishings and scripted set pieces are authored relative to a particular
building. Once assembled, move the whole cut by a multiple of the NAV cell.
All consumers (including the chart, VScript and the offline gallery) then
use the same coordinates. The uncut survey and trace remain geographic.
"""
from shapely.affinity import translate
from source import vec
from .legacy import shifted_floor, shifted_poly
from .sector import FRAMES, clip
from .world import offset


def centre(s):
    if s.chapter not in FRAMES or not s.wide:return
    x,y,_,_=FRAMES[s.chapter]
    ox,oy=s.campus_origin
    dx,dy=s.site_offset=ox-x,oy-y
    assert dx%16==dy%16==0
    s.campus_origin=x,y
    s.wide=False

    def point(p):
        return (p[0]+dx,p[1]+dy,*p[2:])

    def rect(b):
        return offset(b,dx,dy)

    def volume(b):
        return point(b[:3])+point(b[3:])

    def move(row,keys,convert=point):
        for k in keys.split():
            if row.get(k) is not None:row[k]=convert(row[k])

    def position(value):
        return vec(point(tuple(map(float,value.split()))))

    for o in s.boxes:
        o.b=volume(o.b)
        if hasattr(o,'quad'):o.quad=tuple(map(point,o.quad))
        if hasattr(o,'fitted_bounds'):o.fitted_bounds=volume(o.fitted_bounds)
        assert max(map(abs,o.b))<16384,(s.chapter,o.group,o.b)
    for e in s.entities+s.spares:
        # 'axis' is a pair of world points. 'angles', 'movedir' and
        # attachment offsets are directions and must never be translated.
        move(e,'origin bottom top rescueEyePos',position)
        if 'axis' in e:e['axis']=', '.join(map(position,e['axis'].split(',')))
    seen=set()
    for name in ('props','alarm_props','bay_props','fitting_props'):
        for item in getattr(s,name,()):
            if id(item) in seen:continue
            seen.add(id(item))
            item['origin']=point(item['origin'])
    # Clip the overhanging leaves of planted banks at the sky wall.
    surfaces=[]
    for g,t,p,m in s.surfaces:
        if g in ('closures','park_back'):
            p=clip(p,s.sky_frame)
            if len(p)<3:continue
        surfaces.append((g,t,shifted_poly(p,dx,dy),m))
    s.surfaces=surfaces
    s.bounds=rect(s.bounds)
    s.sky_frame=rect(s.sky_frame)
    s.bounds3d=volume(s.bounds3d)
    s.depressions=[(*rect(b),z) for *b,z in s.depressions]
    s.car_hulls=list(map(volume,s.car_hulls))
    s.upper=[shifted_floor(f,dx,dy) for f in s.upper]
    s.underpasses=[shifted_floor(f,dx,dy) for f in s.underpasses]
    s.stair_gates={point(stair):volume(b) for stair,b in s.stair_gates.items()}
    move(vars(s),'stand_gate',volume)
    for name in ('cores','alarm_slots','south_707','aidbox','reading_risk','tower_view','reprint'):
        if hasattr(s,name):
            row=getattr(s,name)
            for k,p in row.items():
                if isinstance(p,(list,tuple)):row[k]=point(p)
    if hasattr(s,'south_court'):
        move(s.south_court,'centroid')
        for key in ('cars','edge'):
            s.south_court[key]=list(map(point,s.south_court[key]))
    if hasattr(s,'wc707'):
        s.wc707=[(name,point(hinge),yaw) for name,hinge,yaw in s.wc707]
    if hasattr(s,'legs'):s.legs=[list(map(point,leg)) for leg in s.legs]
    for name in ('guide','cordon_zone'):
        if hasattr(s,name):setattr(s,name,translate(getattr(s,name),dx,dy))
    s.bands=[translate(b,dx,dy) for b in s.bands]
    move(vars(s),'start end target receipt paper mail roo')
    for name in ('pools','high_lamps','street_emitters','walk','controls','events',
                 'course','spawn','lanes','focus_points','focus_walk','painted','notes','swim_ladders'):
        if hasattr(s,name):setattr(s,name,list(map(point,getattr(s,name))))
    for name in ('points','labels','waypoints'):
        setattr(s,name,[(k,*point(p)) for k,*p in getattr(s,name)])
    # Door leaves have world-space pivots. Their opening profile is
    # measured relative to the portal and remains in that local frame.
    for name in ('campus_doors','door_approaches','interior_doors','porch_posts'):
        if hasattr(s,name):
            setattr(s,name,[(g,*point(p)) for g,*p in getattr(s,name)])
    if hasattr(s,'portal_results'):
        s.portal_results=[(key,(g,*point(p)),*rest)
                          for key,(g,*p),*rest in s.portal_results]
    for r in s.rooms.values():
        move(r,'center approach departure hinge')
        move(r,'bounds inside vestibule',rect)
        move(r,'arcade',volume)
        r['ports']=tuple(map(point,r['ports']))
        r['spawns']=list(map(point,r['spawns']))
    for t in s.tasks:move(t,'pos panel')
    for store in getattr(s,'stores',()):move(store,'pos')
    # Discovery records alias stores, including their already moved positions.
    for key in ('vehicle_finds','_vehicle_requests'):
        if hasattr(s,key):setattr(s,key,{point(k):v for k,v in getattr(s,key).items()})
    s.cordon=[(point(a),point(b),kind) for a,b,kind in s.cordon]
    s.shuts=[(point(a),point(b),z) for a,b,z in s.shuts]
    s.snaps=[(i,d,point(p)) for i,d,p in s.snaps]
    for rescue in getattr(s,'rescues',()):
        move(rescue,'entry approach')
        move(rescue,'rect',rect)
        rescue['points']=list(map(point,rescue['points']))
    for gate in ('first_gate','access'):
        if not hasattr(s,gate):continue
        row=getattr(s,gate)
        move(row,'pos stand lane')
        move(row,'leaf',volume)
    for item in getattr(s,'trail',()):move(item,'at view site')
    if hasattr(s,'street_alarm'):
        move(s.street_alarm,'pos stand')
        move(s.street_alarm,'entry bend out',rect)
    if hasattr(s,'reserve_box'):move(s.reserve_box,'switch stand note center')
    if getattr(s,'mural',None):move(s.mural,'wall view')
    if hasattr(s,'side_visits'):
        s.side_visits=[(point(p),r,point(q),key) for p,r,q,key in s.side_visits]
