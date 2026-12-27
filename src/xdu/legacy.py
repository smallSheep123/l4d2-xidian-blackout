"""Import only the authored building interiors into the campus atlas.

Everything is translated as a set, including lifts, buttons, through stairs,
sloping galleries, light samples and the views that follow these landmarks.
The old roads, checkpoint triggers, scripted goals and displaced neighbours
never enter the atlas.
"""
from functools import lru_cache
from copy import copy,deepcopy
from source import HIDE,vec,decoration,shade_lip
from .world import CORES,xy,uv,offset,Entry

def shifted_floor(f,dx,dy):
    out={**f,'bounds':offset(f['bounds'],dx,dy),
         'stairs':[(x+dx,y+dy,*rest) for x,y,*rest in f.get('stairs',[])]}
    if 'holes' in f:out['holes']=[offset(p,dx,dy) for p in f['holes']]
    if 'voids' in f:out['voids']=[offset(p,dx,dy) for p in f['voids']]
    if 'gallery' in f:out['gallery']=[(offset(p,dx,dy),h) for p,h in f['gallery']]
    return out

def shifted_ent(e,dx,dy):
    q=dict(e)
    for name in ('origin','bottom','top'):
        if name in e and isinstance(e[name],str) and len(e[name].split())==3:
            x,y,z=map(float,e[name].split())
            q[name]=vec((x+dx,y+dy,z))
    return q

def shifted_prop(p,dx,dy):
    x,y,z=p['origin']
    return {**p,'origin':[x+dx,y+dy,z]}

def shifted(o,dx,dy):
    q=copy(o)
    q.mats=list(o.mats)
    l,b,z,r,t,h=o.b
    q.b=l+dx,b+dy,z,r+dx,t+dy,h
    if hasattr(o,"quad"):q.quad=tuple((x+dx,y+dy) for x,y in o.quad)
    return q

def shifted_poly(p,dx,dy):
    return tuple((u+dx,v+dy,z) for u,v,z in p)

@lru_cache(1)
def library():
    import campus
    s=campus.make(library=True)
    assert all(CORES[k][:4]==(x,y,w,d) for k,x,y,w,d in s.buildings)
    return s

def owner(x,y,margin=135):
    # The two main wings and the west return count as one building.
    if -5334<=x<=-2656 and 8747<=y<=10541:return 'ht'
    def distance(k):
        a,b,w,d,*_=CORES[k]
        return max(abs(a-x)-w/2,abs(y-b)-d/2)
    key=min(CORES,key=distance)
    return key if distance(key)<=margin else None

RELATE={'@stands':'sport','@haitang':'ht','@north_shop':'dc'}
NEAR={'@frames','@facades','@ghosts','@dining','@reading','@balconies','@remnants',
      '@habitation','@interior_models','@atmosphere'}
def key_at(tag,x,y,z):
    if tag in CORES:return tag
    if tag in RELATE:return RELATE[tag]
    if tag=='@links':
        return 'b' if y<6450 else ('dc' if x>840 else 'zc')
    if tag in NEAR:return owner(x,y,280 if tag=='@atmosphere' else 181)
    return None

def key_for_label(t,x,y):
    if t.startswith(('海棠18','海棠公寓')):return 'ht' if y>8700 else None
    if '外梯' in t:
        for k,(u,v,w,h,H,n) in CORES.items():
            if t[:2]==n[:2] and abs(y-v)<430:return k
    if t.startswith('B 南楼斜廊'):return 'b'
    if t.startswith('B 楼南翼'):return 'b'
    if t.startswith('观光塔'):return None
    if t.startswith(('配电箱','启动广播','西北门','北门','东门','南区货场','远望谷 · 副馆东梯','远望谷 · 东平台','终南游泳馆 · 西侧入口')):return None
    return owner(x,y,142)

def install(s):
    import arena,links,dining,curves
    old=library()
    s.styles.update({k:v for k,v in old.styles.items() if k not in s.styles})
    s.spares=[];s.original_goals={};s.point_groups={};s.way_groups={}
    entities={}
    for e in old.entities:
        tag=e.get('_group')
        x,y,z=map(float,e.get('origin','0 0 0').split())
        key=key_at(tag,x,y,z)
        if key not in s.cores:continue
        kind=e['classname']
        if kind in ('func_door','func_button','ambient_generic') and tag in CORES:continue
        if kind not in ('light','infodecal','ambient_generic') and tag not in CORES and tag!='@haitang':continue
        e2=shifted_ent(e,*s.old[key])
        e2.update(_group=key,_tier=2)
        if kind.startswith(('weapon_','upgrade_')):
            s.spares.append(e2)
            continue
        entities[id(e)]=e2
        s.entities.append(e2)
    for o in old.boxes:
        l,b,z,r,t,h=o.b
        key=key_at(o.group,(l+r)/2,(b+t)/2,z)
        if key not in s.cores:continue
        if o.owner and id(o.owner) not in entities:continue
        if key=='d' and o.group=='d' and z>=816:continue
        # No upper, phantom stores from a previous site's silhouette.
        if o.group=='@facades' and key=='hall' and z>208:continue
        q=shifted(o,*s.old[key])
        q.group=key;q.tier=2;q.legacy=True;q.part=o.group
        q.scale_visual=decoration(o);q.scale_lip=shade_lip(o)
        if o.owner:q.owner=entities[id(o.owner)]
        s.boxes.append(q)
    for p in old.props:
        x,y,z=p['origin'];key=key_at(p.get('_group'),x,y,z)
        if key not in s.cores:continue
        p2=shifted_prop(p,*s.old[key])
        p2.update(_group=key,_tier=2,_legacy=True)
        # 'interiors/waterbottle' is a dispenser jug, appropriate on a
        # utility-room floor but much too large for a study shelf or desk.
        if p2['kind']=='flask' and z not in (206,):
            glass=(x*3+y)%7<5
            p2['model']='models/props_junk/garbage_'+('glassbottle003a_static' if glass else 'plasticbottle001a_static')+'.mdl'
            p2['origin'][2]+=7 if glass else 10
        s.props.append(p2)
    for f in old.upper:
        if f.get('outdoor'):continue
        l,b,r,t=f['bounds']
        key='ht' if f.get('annex') else owner((l+r)/2,(b+t)/2)
        assert key,f
        if key not in s.cores:continue
        q=shifted_floor(f,*s.old[key]);q['_group']=key;q['_tier']=2
        s.upper.append(q)
    for x,y,z,c,r in old.pools:
        key=owner(x,y,144)
        if key in s.cores:s.pools.append((*s.imported(key,x,y),z,c,r))
    for l,b,r,t in old.human_zones:
        key=owner((l+r)/2,(b+t)/2)
        if key in s.cores:s.human_zones.append(offset((l,b,r,t),*s.old[key]))
    for source,target,groups in ((old.points,s.points,s.point_groups),(old.waypoints,s.waypoints,s.way_groups),
                                 (old.drying_decks,s.drying_decks,{})):
        for name,x,y,*rest in source:
            key=key_for_label(name,x,y)
            if key not in s.cores:continue
            from .names import display
            q=(display(name),*s.imported(key,x,y),*rest)
            target.append(q);groups[q]=key
    for st in old.route:
        for goal in st['goals']:
            x,y,z=goal['pos']
            key=owner(x,y,90)
            if key not in s.cores:continue
            ng=deepcopy(goal)
            for attr in ('pos','second'):
                u,v,h=ng[attr]
                ng[attr]=[*s.imported(key,u,v),h]
            s.original_goals[ng['code']]=(key,ng)
    # Preserve each gallery's visible surface separately from its tread hulls.
    for key,fn in [('sport',arena.facets),('b',links.ramps)]:
        if key in s.cores:
            s.group=key;s.tier=2
            for p,m in fn():s.facet(shifted_poly(p,*s.old[key]),m)
    for p,m in dining.facets():
        key=owner(*[sum(q[i] for q in p)/len(p) for i in range(2)],200)
        if key not in s.cores:continue
        s.group=key;s.tier=2
        s.facet(shifted_poly(p,*s.old[key]),m)
    # New exterior pieces can replace old filler on the marked boundaries.
    for key,func in s.changes:
        s.group=key;s.tier=0
        func(s,*s.cores[key])
    s.group='site';s.tier=0
    _seat_items(s)
    return s


def _seat_items(s):
    """Rest small items on visible counters after all furniture substitutions."""
    from collections import defaultdict
    from math import cos, sin, radians

    # Two former bedside ledges disappeared from the west end of floors 4/5.
    # Their bottles and mugs remained 78 HU above the floor. Match in the old
    # building frame so the fix follows the core if its placement changes.
    if 'ht' in s.old:
        gone = {('flask', *s.imported('ht', -4331, 9231), z) for z in (551, 707)}
        gone.update(('mug', *s.imported('ht', -4314, 9222), z) for z in (544, 700))
        s.props[:] = [p for p in s.props if not (
            p.get('_legacy') and p.get('_group') == 'ht'
            and (p['kind'], *p['origin']) in gone)]

    # Distances from the contact face to the model pivot, in HU. A compiled
    # bounding box includes padding. The 30 HU folding table has a 32 HU box,
    # and the food carton has a 2 HU body inside a 6 HU box.
    pivot = {
        'books01': 0, 'books02': 0, 'clipboard01': 0, 'lamp_table01': -.8,
        'pot-1': 2.14, 'pot-2': .86, 'metalpot001a': 6.78, 'coffeepot01': 0,
        'tea_pot-1': .25, 'garbage_fastfoodcontainer01a': 1,
        'garbage_glassbottle003a': 6.38, 'garbage_glassbottle003a_static': 6.38,
        'garbage_plasticbottle001a_static': 9.34, 'garbage_sodacan01a': 3.1,
        'garbage_paper_plate': 0, 'coffee_mug': 0,
    }
    # Index only the room surfaces capable of supporting the flagged props.
    # No changes to the solid collision brushes, route, item spawns or lifts.
    visible = {'xdu/' + name for name in (
        'silver', 'trays', 'wood', 'birch', 'stone', 'paper', 'sage',
        'mealglass', 'iron', 'washbasin', 'deskoak', 'deskwhite', 'tile')}
    surfaces = defaultdict(list)
    for o in s.boxes:
        if o.owner or o.tier < 0 or o.mats[5] not in visible:
            continue
        l,b,_,r,t,h = o.b
        if r-l < 8 or t-b < 8 or max(r-l,t-b) > 2048:
            continue
        for i in range(int(l//128), int(r//128)+1):
            for j in range(int(b//128), int(t//128)+1):
                surfaces[o.group,i,j].append((l,b,r,t,h))
    tables = defaultdict(list)
    profiles = {'desk_01.mdl': (-20,19,52,31.86),
                'table_folding.mdl': (-18,18,43.5,29.94),
                'kitchen_countertop1.mdl': (0,26,36,41.5)}
    for p in s.props:
        name = p['model'].rsplit('/',1)[-1]
        desk = profiles.get(name)
        if desk:
            x,y,z = p['origin']
            u,v,w,d = desk
            a = radians(p.get('yaw',0))
            tables[p.get('_group')].append((x,y,z+d,u,v,w,cos(a),sin(a)))
    stacks = {}
    bookcases = [p for p in s.props if p['kind'] == 'shelf']
    for p in sorted(s.props, key=lambda p: p['origin'][2]):
        name = p['model'].rsplit('/',1)[-1].removesuffix('.mdl')
        if name not in pivot:
            continue
        x,y,z = p['origin']
        group = p.get('_group')
        if p['kind'] == 'shelfbooks':
            # The rotated library entry cases have the same five shelf levels
            # as the upstairs cases. Keep spines towards the open side.
            for cabinet in bookcases:
                a,b,c = cabinet['origin']
                if cabinet.get('_group') != group or abs(x-a)>21 or abs(y-b)>21:
                    continue
                shelf = min((6.7,23.8,40.5,57.1,73.7),key=lambda h:abs(c+h-z))
                if abs(c+shelf-z) <= .8:
                    p['yaw'] = (cabinet.get('yaw',0)+90)%360
                    p['origin'][2] = round(c+shelf,1)
                    break
            continue
        low = z-pivot[name]
        heights = [h for l,b,r,t,h in surfaces.get((group,x//128,y//128),())
                   if l <= x <= r and b <= y <= t]
        for a,b,h,u,v,w,c,d in tables.get(group,()):
            if u <= (x-a)*c + (y-b)*d <= v and abs((y-b)*c - (x-a)*d) <= w:
                heights.append(h)
        if not heights:
            continue
        h = min(heights, key=lambda top: abs(top-low))
        if abs(h-low) > 4.1:
            continue
        if name == 'garbage_paper_plate':
            key = group,x,y,h
            stacks[key] = stacks.get(key,0) + 1
            h += .45*(stacks[key]-1)
        if abs(h-low) > .2:
            p['origin'][2] = round(h+pivot[name],2)
