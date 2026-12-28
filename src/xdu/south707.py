"""Fit the resident's suite on the teaching-side elevation of Haitang 18.

Work in the existing building frame. Rotate the entire fit-out, including
hinges, pickups and lighting. No reflection of the two bedrooms. The south
wing is inferred from the view, not a survey of the real apartment number.
"""
from source import vec,HIDE
from math import sin,cos,pi

# Local positions are measured from the south wing datum, at seventh-floor
# finish height. The workbench room is authored looking north (towards +Y).
# This half-turn is also its own inverse.
TX,TY=-436,917
BASE=(4136,-1840)
def turn(p,origin=BASE):
    return (origin[0]*2+TX-p[0],origin[1]*2+TY-p[1],*p[2:])

def bounds(b,origin=BASE):
    a,c,z,d,e,h=b
    return (*turn((d,e,z),origin),*turn((a,c,h),origin))

def _rotate(o,org):
    o.b=bounds(o.b,org)
    o.mats=[o.mats[i] for i in (1,0,3,2,4,5)]
    if hasattr(o,'quad'):o.quad=tuple(turn(p,org) for p in o.quad)
    if hasattr(o,'fitted_bounds'):o.fitted_bounds=bounds(o.fitted_bounds,org)

def _apply(s,org,survey):
    X,Y=org
    def pt(a,b,h):return X+a,Y+b,h
    def measure(p):return (p[0]-X,p[1]-Y,*p[2:])
    def local(o):return (*measure(o.b[:3]),*measure(o.b[3:]))
    def box(a,b,z,c,d,h,m,faces=None,solid=True):
        o=s.box(*pt(a,b,z),*pt(c,d,h),m,sides=faces,structural=solid)
        if not solid:o.full=o.visual_only=True
        return o
    def region(a,b,z):
        return -610<=a<=158 and 925<=b<=1415 and 928<=z<1075
    def south(a,b,z):
        return -713<=a<=713 and -478<=b<260 and 932<=z<1075
    def slide(o,n):
        a,b,z,c,d,h=o.b
        o.b=(a+n,b,z,c+n,d,h)

    # Shift only the last run to the next bay, above the unobstructed 6F
    # landing. Maintain the lower stairs, the second flight, both handrails,
    # 13 risers, a continuous slab and the correct NAV stair definition.
    shift=440
    carry=[]; count=0; risers=0
    for o in s.boxes:
        if o.group not in ('ht','scenario','living_interior'):
            carry.append(o)
            continue
        a,b,z,c,d,h=local(o)
        if o.owner:
            if o.owner.get('_detail')=='plush' or o.owner.get('targetname') in ('xd_rescue_roo','xd_mascot_straps'):
                _rotate(o,org)
                if survey:
                    e=o.owner
                    e['origin']=vec(turn(tuple(map(float,e['origin'].split())),org))
                    e['_east']=-1
            carry.append(o)
            continue
        keep=True
        if o.group=='ht' and a>=395 and c<=649 and b>=480 and d<=510 and z<128:
            # Former window and its mullions at the new court entrance.
            keep=False
        elif (a,b,z,c,d,h)==(115,506,6,671,507,42):
            o.b=(*pt(a,b,z),*pt(402,d,h))
        elif o.group=='ht' and a>=480 and c<=630 and b>=169 and d<=445 and z<102:
            # The lift lobby on 1F used to have two loft beds in the queue.
            keep=False
        elif -461<=a and c<=9 and b in (1396,1413) and d in (1412,1414) and z>=934 and z<1074:
            # Keep the window jambs on the original facade. The actual
            # glazing and inner sill move to the south opening below.
            pass
        elif -610<=a and c<=158 and 925<=b and d<=1415 and 928<=z<1075:
            _rotate(o,org)
            count+=1
        elif (a,b,z,c,d,h)==(-714,-479,918,-156,-315,934):
            o.b=(*pt(a,b,z),*pt(c+shift,d,h))
        elif (a,b,z,c,d,h)==(156,-479,918,714,-315,934):
            o.b=(*pt(a+shift,b,z),*pt(c,d,h))
        elif (b,d)==(-479,-315) and c-a==24 and -156<=a<156 and 778<=z<h<=934:
            slide(o,shift)
            risers+=1
        elif (a,b,z,c,d,h) in ((-157,-326,778,157,-306,934),
                                (-157,-326,934,157,-306,986),(144,-473,934,156,-321,986)):
            slide(o,shift)
        elif (a,b,z,c,d,h)==(-133,-524,154,133,-486,1084):
            o.b=(*pt(a,b,z),*pt(c,d,934))
        elif (b,d)==(-538,-507) and a in (-392,338) and h==1084:
            o.b=(*pt(a,b,z),*pt(c,d,934))
        elif (a,b,z,c,d,h)==(-660,-577,975,660,-538,993):
            # The balustrade on this level is open between the brick piers.
            keep=False
        elif b==-495 and d==-479 and -642<=a<402 and h>934 and z<1074:
            if z>=934:keep=False
            else:o.b=(*pt(a,b,z),*pt(c,d,934))
        elif -642<=a and c<=-402 and -495<=b and d<=-479 and z>=934 and h<=1074:
            keep=False
        elif a==-333 and b==-479 and z==1007:
            # The old floor marker would hang across the balcony opening.
            # The stair has its own number on the inner return.
            keep=False
        elif (a,b,z) in ((40,-475,977),(-468,-475,977)):
            keep=False
        elif (a,b,z)==(-312,-402,1071):slide(o,shift)
        elif -714<=a and c<=714 and -478<=b and d<=260 and 934<=z<h<=1074:
            # Keep the floor lamp above each end of the new corridor.
            if (a,b) in ((-342,-50),(206,-50)) and z==1071:
                o.b=(*pt(a,35,z),*pt(c,55,h))
            else:keep=False
        if keep:carry.append(o)
    s.boxes[:]=carry
    assert risers==13 and count>=330,(risers,count)
    for level in s.upper:
        if level['z']!=934 or level.get('_group')!='ht':continue
        level['stairs']=[(x+shift if x==X+156 and y==Y-397 else x,y,*end)
                         for x,y,*end in level.get('stairs',())]
    if not survey:
        # The 54 HU showers need an offset sampling grid. Keep the main
        # bank of 16 HU cells anchored to exactly the same stairwell as
        # floors 1-6. Only add a strip in the two empty/navless stalls.
        s.upper.append(dict(z=934,bounds=(X-362,Y-369,X-230,Y-253),
                            stairs=[],_group='ht',_tier=2))
    # Walk directly in from the courtyard. The skirting, transom, floor
    # and side returns all terminate at the new door leaves.
    for a,c in ((402,447),(597,642)):
        box(a,485,6,c,505,128,'wc_flat',{3:'lv_clay'})
    box(447,485,124,597,505,128,'wc_metal')
    box(402,485,0,642,505,6,'stone',{5:'lv_terrazzo'})
    box(-252,1396,975,-200,1412,1052,'glazing')
    # Restore the donor bay to a closed suite. It has an actual jamb,
    # inset door panel and two glazed openings facing the canteen.
    box(-289,974,934,-162,988,1048,'wc_flat')
    box(-284,971,934,-167,974,1044,'wr_oak')
    for a in (-280,-223):
        box(a,969,939,a+53,971,1039,'wc_metal',solid=False)
        box(a+6,967,995,a+46,969,1032,'glazing',solid=False)
    box(-228,965,974,-222,969,983,'wr_zinc',solid=False)
    box(-610,988,934,158,1289,1074,'inside')
    box(-610,1289,934,158,1301,975,'lv_clay')
    box(-610,1292,975,158,1298,1051,'glazing',{3:'nr_curtain'})
    box(-610,1289,1051,158,1301,1074,'wc_flat')
    box(-456,1382,934,2,1397,977,'stone')
    box(-456,1382,983,2,1397,989,'iron')
    for a in (-429,-299,-162,-7):box(a,1386,977,a+4,1392,983,'silver',solid=False)

    # Real 707 entry on the south corridor. Leave a clear transom and
    # place the two door jambs flush with the lintel already rotated above.
    for a,c in ((-594,-274),(-147,174)):
        box(a,-71,934,c,-57,1074,'wc_lime934')
        box(a,-57,934,c,-55,942,'wc_sill',solid=False)
    # Cased returns and the end bay at the stairs. Fill the forehead of
    # the old rail to the roof. The clear view ends at the actual lintel.
    box(-642,-495,934,-594,-479,1074,'lv_clay')
    box(174,-495,934,402,-479,1074,'lv_clay')
    box(-594,-495,1063,174,-479,1074,'lv_clay')
    box(-714,-479,934,-594,-57,1074,'wc_flat')
    box(-594,-479,934,-582,-465,1074,'lv_clay')
    box(162,-479,934,174,-465,1074,'lv_clay')
    for a,c in ((-582,-382),( -38,162)):
        # Open railing from the resident's night photograph. The narrow
        # curb follows the slab, with two steel tubes and a round top rail.
        # The hull ends at the outer rail so a common can't push a teammate
        # onto the glass rain hood one level down.
        box(a,-480,934,c,-469,942,'wc_sill')
        box(a,-479,942,c,-476,1063,HIDE)
        for u in (a+9,a+69,c-72,c-12):
            box(u,-476,942,u+3,-473,974,'wr_zinc',solid=False)
        for h in (951,963):
            box(a,-473,h,c,-471,h+2,'iron',solid=False)
        ring=[(-474+2.25*cos(i*pi/4),976+2.25*sin(i*pi/4)) for i in range(8)]
        for i,((v,h),(w,k)) in enumerate(zip(ring,ring[1:]+ring[:1])):
            q=[pt(a,v,h),pt(a,w,k),pt(c,w,k),pt(c,v,h)]
            s.surfaces.append(('south_rail',0,tuple(reversed(q)),'silver' if i in (0,1,3) else 'wr_zinc' if i<5 else 'iron'))
    # Wrap the exterior reveal around the real bathroom window.
    for a,c in ((-382,-236),(-184,-38)):
        box(a,-495,934,c,-479,1063,'lv_clay')
    box(-236,-495,934,-184,-479,975,'lv_clay')
    box(-236,-495,975,-184,-479,977,'wc_sill')
    box(-236,-495,1052,-184,-479,1063,'lv_clay')
    # Recessed lintel above both sightlines and matching side panels.
    for a in (-600,174):
        box(a,-520,934,a+12,-495,1074,'lv_clay')
    box(-600,-521,1058,186,-495,1071,'stone')

    surfaces=[]
    for g,t,q,m in s.surfaces:
        if g in ('ht','living_interior'):
            if all(region(*measure(p)) for p in q):q=tuple(turn(p,org) for p in q)
            elif g=='living_interior' and all(south(*measure(p)) for p in q):continue
        surfaces.append((g,t,q,m))
    s.surfaces[:]=surfaces
    props=[]
    for p in s.props:
        a,b,z=measure(p['origin'])
        if p.get('_group') in ('ht','living_interior'):
            if region(a,b,z):
                p['origin']=list(turn(p['origin'],org))
                p['yaw']=(p.get('yaw',0)+180)%360
            elif south(a,b,z) or 401<=a<=635 and 171<=b<=473 and z<110:continue
        props.append(p)
    s.props[:]=props
    for i,(x,y,z,col,reach) in enumerate(s.pools):
        a,b=x-X,y-Y
        if region(a,b,z):s.pools[i]=(*turn((x,y,z),org),col,reach)
        elif a==-225 and b==-392 and z==1055:s.pools[i]=(x+shift,y,z,col,reach)
        elif -600<a<600 and -312<b<54 and 934<z<=1070:
            s.pools[i]=(x,Y+45,z,col,reach)
    s.wc707=[(name,turn(p,org),(yaw+180)%360) for name,p,yaw in s.wc707]
    if survey:
        goal=s.original_goals['ht707'][1]
        goal['pos']=turn(goal['pos'],org)
        for i,data in enumerate(s.points):
            if len(data)!=5 or '707' not in data[0]:continue
            label,x,y,yaw,z=data
            x,y,z=turn((x,y,z),org)
            if '阳台' in label:x,y,yaw=X+62,Y-450,-72
            else:yaw=(yaw+180)%360
            s.points[i]=(label,x,y,yaw,z)
    else:
        # Adjust each owner once, including linked parented submeshes.
        for e in s.entities:
            name=e.get('targetname','')
            if 'origin' not in e:continue
            p=tuple(map(float,e['origin'].split()))
            if len(p)!=3 or not region(*measure(p)):continue
            e['origin']=vec(turn(p,org))
            if 'axis' in e:e['axis']=e['origin']+', '+e['origin']
            if 'angles' in e:
                v=list(map(float,e['angles'].split()))
                v[1]=(v[1]+180)%360
                e['angles']=vec(v)
            if e.get('_detail')=='plush':e['_east']=-1
        s.roo=turn(s.roo,org)
        slot=next(i for i,t in enumerate(s.tasks) if t['act']=='room')
        pos=turn(s.tasks[slot]['pos'],org)
        s.tasks[slot]['pos']=pos
        s.waypoints[slot]=(s.waypoints[slot][0],*pos)
        s.events[1]=pos
        start=s.ch.lead+5
        s.controls[start:start+2]=[(X-210,Y+55,934),pos]
    s.south_707=dict(left=pt(62,-211,934),right=pt(-482,-211,934),rail=pt(62,-450,934),rotated=count)

def install(s,survey=False):
    if hasattr(s,'south_707') or not survey and s.chapter!=14:return
    save=s.group,s.tier
    try:
        s.group,s.tier='ht',0
        _apply(s,s.cores['ht'][:2],survey)
    finally:
        s.group,s.tier=save
