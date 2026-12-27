"""Room returns and vertically aligned bays in the three playable dorms.

The published Zhuyuan and Dingxiang examples support the four-bed groups,
not a particular room number or a survey of each landing. Keep the lobby,
upper galleries, laundry and the existing stair and lift geometry. Only the
resident-confirmed seventh-floor suite uses the photo and sketch layout.
"""
from bisect import bisect_left
from source import HIDE, collision_brush, prop_stream
from .living import Front
from .living_interiors import station


def _bedroom_ends(s, x, y, key, floors):
    """Return the 294-wide missing backs to the gallery, retaining through access."""
    for o in s.boxes:
        if o.group != key or o.owner or o.b[2] not in floors:
            continue
        l,b,z,r,t,h=o.b
        if (b-y,t-y) not in ((-159,-147),(147,159)) or h-z!=140:
            continue
        if (l-x,r-x) == (-572,-154):
            o.b=(x-598,b,z,r,t,h)
        elif (l-x,r-x) == (154,572):
            o.b=(l,b,z,x+598,t,h)
    for z in floors:
        m=('ei_home_' if key=='ht' else 'ei_dorm_')+str(z)
        for direction in (-1,1):
            # Keep the east balcony and the west loop usable. The two
            # suitcases sit just inside the wall, out to +/-585.
            f=Front(s,x,y,2 if direction>0 else 3)
            for v,V in ((-159,-59),(59,159)):
                f.box(598,v,z,610,V,z+140,m)
            f.box(598,-59,z+108,610,59,z+140,m)
            if key!='ht':
                # Sliding partition gathered at the rear pier, not a
                # second interactive bedroom door.
                f.box(594,-113,z,598,-59,z+106,'wr_oak','dw_privacy',side=0 if direction>0 else 1)
                f.box(593,-119,z+106,598,62,z+110,'wc_metal')
                for v in (-59,56):
                    f.box(595,v,z,612,v+3,z+106,'wr_oak')


def _haitang(s,x,y):
    # On the two earlier model suites the partition centre and the sight
    # line to the vanities were 41 HU off the seventh-floor bedroom axis.
    # Retain the wider accessible opening and leave all of 707 untouched.
    for o in s.boxes:
        if o.group!='ht' or o.owner:continue
        l,b,z,r,t,h=o.b
        if l-x not in (-456,2) or r-l!=13 or h not in (452,608):continue
        if (b-y,t-y)==(988,1028):o.b=l,b,z,r,y+1069,h
        if (b-y,t-y)==(1146,1396):o.b=l,y+1187,z,r,t,h
        if (b-y,t-y)==(1028,1146):o.b=l,y+1069,z,r,y+1187,h
    f=Front(s,x,y)
    for z in (310,466):
        for c in (-794,343):
            for side in (-1,1):
                # Wall cupboards and cases occupy a separate dressing
                # recess. Both study nooks still open off the shared axis.
                u=c+side*183
                for a,b,h in ((988,1069,0),(1187,1289,0),(1069,1187,114)):
                    f.box(u-5,a,z+h,u+5,b,z+142,'ei_home_'+str(z))

    # Two stacked service alcoves facing the courtyard. Cross walls run
    # between the same axes on all floors, terminating before the lift
    # lobbies. The west entrance and its exit splay stay open (y304..538).
    for a,b,c,d in ((-1658,39,-1482,55),(-1658,288,-1482,304),
                    (-1498,55,-1482,119),(-1498,257,-1482,288),
                    (-1658,538,-1482,554),(-1658,1019,-1482,1035),
                    (-1498,554,-1482,669),(-1498,821,-1482,1019)):
        f.box(a,b,6,c,d,1074,'wc_flat')


def _dingxiang(s,x,y):
    # The three basins used to stand in the open circulation area. Keep
    # access from either side of the stair landing and a broad main entry.
    f=Front(s,x,y)
    # Retain the three flight cases with their original low hulls, outside
    # the wet area where they would otherwise overlap a cubicle partition.
    for o in s.boxes:
        l,b,z,r,t,h=o.b
        if (o.group=='dx' and z in (310,466,622) and o.mats[0]==HIDE
                and (l-x,b-y,r-x,t-y,h-z)==(71,-219,101,-189,31)):
            o.b=l-312,b,z,r-312,t,h
    for p in s.props:
        a,b,z=p['origin']
        if p['kind']=='case' and (a-x,b-y)==(86,-204) and z in (310,466,622):
            p['origin']=[a-312,b,z]
    for z in (310,466,622):
        for u in (-152,140):
            f.box(u,-321,z,u+12,-143,z+140,'wr_wet')
        f.box(-140,-155,z,-90,-143,z+106,'wr_wet')
        f.box(90,-155,z,140,-143,z+106,'wr_wet')
        f.box(-140,-155,z+106,140,-143,z+140,'ei_dorm_'+str(z))
        # Separate the WC from the bank of three existing basins.
        f.box(-140,-321,z,140,-311,z+140,'tile')
        f.box(2,-311,z,12,-233,z+113,'tile')
        f.box(108,-240,z,140,-233,z+113,'sage')
        _wc(f,79,-309,z)
        f.box(-137,-163,z+113,135,-155,z+119,'wc_metal',decor=True)


def _wc(f,u,v,z):
    """The stock WC pivots just behind its cistern and faces local +X."""
    x,y=f.pt(u,v)
    f.s.prop('toilet','models/props_interiors/toilet.mdl',x,y,z+1,f.yaw)
    f.box(u-15,v,z,u+15,v+41,z+36,HIDE)


def _zhuyuan(s,x,y):
    # The existing third-floor cubicle was empty and its opening just 43
    # units wide. Keep the vanity and its paired bowls in their original bay.
    for o in s.boxes:
        if o.group=='zy' and o.b==(x+68,y+200,310,x+148,y+208,429):
            o.b=(x+95,*o.b[1:])
    _wc(Front(s,x,y,3),-101,-314,310)
    f=Front(s,x,y)
    for z in (466,622,778):
        # The upper pairs share a wet core beside the southern landing.
        # Keep the northern study bench, laundry and boiler in service.
        # The western edge of the pod must leave a 76-unit route past
        # the existing sink table (x=-144) from the stair to the common hall.
        f.box(-68,-316,z,137,-306,z+140,'tile')
        for l in (-68,127):
            f.box(l,-306,z,l+10,-121,z+140,'wr_wet')
        f.box(-58,-131,z,-43,-121,z+106,'wr_wet')
        f.box(87,-131,z,127,-121,z+106,'wr_wet')
        f.box(-58,-131,z+106,127,-121,z+140,'ei_dorm_'+str(z))
        f.box(19,-306,z,28,-218,z+116,'tile')
        f.box(109,-225,z,127,-218,z+116,'sage')
        f.box(28,-224,z+112,109,-220,z+116,'wr_zinc')
        _wc(f,79,-304,z)
        f.box(-38,-305,z,-2,-268,z+34,HIDE)
        s.prop('basin','models/props_interiors/pedestal_sink.mdl',x-20,y-292,z+1,90)
        f.box(-42,-306,z+53,2,-302,z+106,'wc_metal','glazing',side=3)
        f.box(-43,-306,z+48,3,-296,z+51,'silver')
        f.light(29,-168,z+140,on=z!=778)


def _corner(s,x,y,key,z,sign):
    """Four occupied stations in a real window bay, beside the shared hall."""
    f=Front(s,x,y,2 if sign>0 else 3)
    wall='ei_dorm_'+str(z)
    end=489 if key=='zy' else 494
    # The side of the old locker recess continues as the room's jamb.
    for a,b,h in ((250,311,0),(427,end,0),(311,427,108)):
        f.box(359,a,z+h,371,b,z+140,wall)
    if key=='zy':
        # Wrap the working radiator return rather than cutting the heater
        # or concealing it behind a fake wall. Existing tables are outside.
        f.box(371,250,z,660,262,z+140,wall)
        f.box(648,262,z,660,337,z+140,wall)
        f.box(660,327,z,724,337,z+140,wall)
    else:
        f.box(371,250,z,739,262,z+140,wall)
    for v in (311,423):
        f.box(357,v,z,373,v+4,z+108,'wr_oak')
    f.box(357,315,z+105,373,423,z+108,'wr_oak')
    # A parked sliding panel, recessed on the inner side away from the
    # open aisle, and a strip light supported from the real ceiling.
    f.box(371,263,z,375,311,z+103,'wr_oak','dw_timber',side=1 if sign>0 else 0)
    f.box(373,263,z+103,377,427,z+105,'wc_metal')
    f.light(532,374,z+140,on=(z!=622 or sign<0))
    for j,v in enumerate((285,end-24)):
        for k,u in enumerate((446,581)):
            a,b=f.pt(u,v)
            seed=2*(z//156)+j*2+k+int(sign<0)
            side=(3-j) if sign>0 else (2+j)
            start=len(s.boxes)
            station(Front(s,a,b,side),z,seed,(seed+j)%3,True)
            # Stations are playable at arm's length here. Keep the backs
            # and reveals and replace the alpha-tested ladder with rungs.
            for o in s.boxes[start:]:
                o.full=True
                if 'xdu/scare_lv_rungs' not in o.mats:continue
                l,B,_,r,T,_=o.b
                y0=T-3 if side==3 else B+1
                o.b=(l+1,y0,z+10,r-1,y0+2,z+12)
                o.mats=['xdu/iron']*6
                o.mode='tile'
                for h in (22,34,46,58):
                    rung=s.box(l+1,y0,z+h,r-1,y0+2,z+h+2,'iron')
                    rung.visual_only=rung.full=True


def _equipment(s,first,first_prop):
    """Place the existing 22x68 and 21x21 hardware on the new bunk units.

    An assembled map has already fitted the other wardrobes. Reuse the
    existing model keys without baking extra assets. A prepared cache also
    has a pre-partitioned small-prop list used by the proximity script.
    """
    if hasattr(s,'fitting_props'):
        samples={p['frame'][1:4]:p for p in s.fitting_props}
        for i in range(first,len(s.boxes)):
            o=s.boxes[i]
            for side,m in enumerate(o.mats[2:4],2):
                if m not in ('xdu/lv_wardrobe','xdu/lv_drawers'):continue
                l,b,z,r,t,h=o.b
                sample=samples.get((m[4:],r-l,h-z))
                if not sample:continue
                p=dict(sample,wall=i,side=side,yaw=0 if side==2 else 180,
                       origin=((l+r)*.5,b if side==2 else t,(h+z)*.5))
                s.fitting_props.append(p)
                if hasattr(s,'fitting_report'):
                    s.fitting_report['placed']+=1
                    s.fitting_report['types'][m[4:]]+=1
    pools={rows[0]['model']:rows for _,rows in getattr(s,'small_items',()) if rows}
    for p in s.props[first_prop:]:
        # The loft drawing used the old prop pivots. Match the desk tops
        # after the normal prop-support pass, which runs earlier in assembly.
        p['origin'][2]-={'books':2,'clipboard':1,'can':.9}.get(p['kind'],0)
        if prop_stream(p)=='near' and p['model'] in pools:
            pools[p['model']].append(p)


def _reserve(s):
    """Cull only small rear trim beyond the cordon. Keep collision and windows."""
    if not hasattr(s,'cordon_zone'):return
    from shapely import box
    mounts={p['wall'] for name in ('bay_props','fitting_props') for p in getattr(s,name,())}
    cuts=[]
    for i,o in enumerate(s.boxes):
        if (o.group not in ('lv_5','lv_6','lv_8','lv_9','lv_10','lv_11','lv_12','lv_13','lv_15','lv_21','lv_22')
            or o.owner or i in mounts or collision_brush(o)):continue
        l,b,z,r,t,h=o.b
        ac='xdu/lv_ac' in o.mats and (z,h)==(99,125)
        bracket=(z,h)==(96,99) and sorted((r-l,t-b))==[28,42] and 'xdu/iron' in o.mats
        pipe=r-l==t-b==5 and (z,h)==(12,921) and 'xdu/silver' in o.mats
        if (ac or bracket or pipe) and s.cordon_zone.distance(box(l,b,r,t))>(340 if s.chapter==14 else 1250):
            cuts.append(i)
    if cuts:
        for name in ('bay_props','fitting_props'):
            for p in getattr(s,name,()):
                p['wall']-=bisect_left(cuts,p['wall'])
        exclude=set(cuts)
        s.boxes[:]=[o for i,o in enumerate(s.boxes) if i not in exclude]


def install(s):
    if hasattr(s,'floor_housing'):return s.floor_housing
    setup={14:('ht',(466,622),()),5:('dx',(310,466,622),(778,)),
           12:('zy',(310,),(466,622,778))}
    if s.chapter not in setup:return
    key,levels,corners=setup[s.chapter]
    if key not in s.cores:return
    x,y=s.cores[key][:2]
    previous=s.group,s.tier
    try:
        s.group,s.tier=key,2
        if key in ('ht','dx'):_reserve(s)
        first,first_prop=len(s.boxes),len(s.props)
        _bedroom_ends(s,x,y,key,levels)
        if key=='ht':_haitang(s,x,y)
        if key=='dx':_dingxiang(s,x,y)
        if key=='zy':_zhuyuan(s,x,y)
        for z in corners:
            for sign in (-1,1):_corner(s,x,y,key,z,sign)
        if corners:_equipment(s,first,first_prop)
        s.floor_housing=dict(group=key,returns=2*len(levels),new_beds=8*len(corners))
        return s.floor_housing
    finally:
        s.group,s.tier=previous
