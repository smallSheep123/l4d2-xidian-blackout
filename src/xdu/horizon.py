"""Retain neighbouring facades beyond the cordon in their survey positions.

The normal distance cut works from a centreline. It can omit a whole facade
when the view opens across a lawn, between dormitories, or from a landing.
Here the source of every surface is the same uncut campus. No dummy buildings
or extra encounter areas are created. Include the roof and sides together.
"""
from collections import Counter
from shapely import box, MultiPoint
from source import HIDE, SKY, decoration
from .legacy import shifted, shifted_poly

# Keep the southern neighbourhoods together: the near row can be seen
# behind the play space. Some rear rows are entirely in the mist.
def southern(*codes):
    return {'south_'+str(i) for i in codes}

B= southern(1434612394,1434612393,1434612402,1434612401)
C= southern(1434612370,1434612375,1434612374)
D= southern(1434612385,1434612382,1434612376,1434612377,1434612383,1434612379,1434612378,1434612384)
E= southern(*range(1183390326,1183390341))
STAFF=southern(1434612416,1434612415)
SOUTH_EAST=southern(1183390330,1183390337,1183390338)
WEST='twin_pools'
BANDS={
    2:{'east_gate','analysis','south_1183390329'},
    3:{'sport','analysis','south_red_1','south_1183390329'} | C | SOUTH_EAST,
    4:B | C | D | (E - SOUTH_EAST) | southern(1434612371,1434612373,1434612381,1434612400) |
      {'south_rim','other_gates','south_red_0','lv_15'},
    5:{'south_courts','south_plant','service','other_gates','south_1434612393'} | STAFF,
    6:{WEST,'lv_22','lv_9','radio','west_sports'}, 7:{WEST,'lv_9','lv_22','eng_train'},
    9:{'zc'},
    12:{'lv_ne_annex'},
    14:{WEST,'west_sports'},
}

def keep(o):
    x,y,z,r,t,h=o.b
    g=o.group
    if g in ('lv_9','lv_15','lv_22','eng_train'):
        return h>=140 and (h-z>=112 or min(r-x,t-y)>70)
    if g=='west_sports':
        return y>715*48 and (h<=8 or h-z>=78)
    if g=='other_gates':
        if 775*48<x<812*48 and -171*48<y<-128*48:return True
        return 110*48<x<158*48 and t<24*48 and h>108 and (h-z>=85 or r-x>240)
    if g in STAFF and h-z<134 and r-x<260:return False
    if g==WEST:
        # Southern changing block of the west compound. Retain both wings,
        # stone lintels and the open arch. No phantom pool on a flat slab.
        return (717*48<y and t<727*48 and
                (o.mats[0]=='xdu/ws_brick' or (z==136 and h==150)))
    if g=='analysis' and (h-z<160 and o.mats[0] in
            ('xdu/tube','xdu/iron','xdu/silver','xdu/so_foyer')):return False
    if g=='sport':
        if h-z<100 and o.mats[0] in ('xdu/iron','xdu/silver'):return False
        return h>85 and (min(r-x,t-y)>=21 or max(r-x,t-y)>540)
    if g=='zc':
        # Only the south elevation below the distant limit can be seen.
        return h>126 and (h>390 or o.mats[0] in
                ('xdu/lv_entry','xdu/refectory_strip','xdu/lv_limestone','xdu/lv_stair'))
    if g=='south_courts':
        # Basketball and tennis courts east of the cross path, with the
        # matching pavement under them and the actual end fence.
        return (r>64*48 and y<316*48 and
                (z==0 or (h<=4 and r-x>=250) or
                 (y>248*48 and h>=40) or
                 (h>=80 and o.mats[0]!='xdu/blue' and h-z>60)))
    if g=='south_plant' and (h<60 or (h-z<118 and o.mats[0] in
            ('xdu/silver','xdu/shutters','xdu/iron','xdu/tube'))):return False
    if g=='east_gate' and x<939*48 and h<120:return False
    return True

def keep_surface(g,p,m):
    if g=='sport' and m in ('silver','iron','nic_bronze','ceiling'):return False
    if g in (WEST,'other_gates','south_courts'):return False
    if g=='east_gate' and min(v[0] for v in p)<939*48:return False
    return True

def install(s,a):
    groups=set().union(*(BANDS.get(k,()) for k in s.ch.sectors))
    if not groups:return
    from .sector import clip
    # Existing components of the same group have priority. Their materials
    # can already have been dressed by the in-sector finishing pass.
    ox,oy=s.campus_origin
    inside=s.cordon_zone
    seen={(o.group,tuple(o.b))for o in s.boxes if o.group in groups}
    facets={(g,tuple(map(tuple,p)))for g,t,p,m in s.surfaces if g in groups}
    stats=Counter()
    l,b,r,t=s.sky_frame
    for o in a.boxes:
        g=o.group
        if g not in groups or o.owner or o.tier>0 or not keep(o):continue
        if not any(m not in (HIDE,SKY) for m in o.mats):continue
        q=shifted(o,-ox,-oy)
        x,y,z,X,Y,h=q.b
        q.b=max(x,l),max(y,b),z,min(r,X),min(t,Y),h
        if q.b[3]<=q.b[0] or q.b[4]<=q.b[1]:continue
        if q.b!=(x,y,z,X,Y,h) and hasattr(q,'quad'):continue
        if (g,q.b)in seen:continue
        if inside.distance(box(x,y,X,Y))<320:continue
        # These pieces are beyond the physical perimeter. No nav islands,
        # off-scene weapon spawns or moving door entities come across.
        q.structural=False
        q.visual_only=True
        assert decoration(q),(g,q.b)
        q.silhouette=True
        s.boxes.append(q)
        seen.add((g,q.b))
        stats[g]+=1
    for g,tier,p,m in a.surfaces:
        if g not in groups or tier>0 or not keep_surface(g,p,m):continue
        points=shifted_poly(p,-ox,-oy)
        if (g,points) in facets:continue
        if any(not(l<=x<=r and b<=y<=t) for x,y,h in points):
            points=tuple(clip(points,s.sky_frame))
            if len(points)<3:continue
        if (g,points) in facets:continue
        if inside.distance(MultiPoint([p[:2] for p in points]).convex_hull)<320:continue
        s.surfaces.append((g,tier,points,m))
        facets.add((g,points))
        stats[g]+=1
    s.facade_counts=dict(stats)
