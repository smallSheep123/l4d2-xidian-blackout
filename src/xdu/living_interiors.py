"""Human-scale loft stations for the three playable residences.

This pass operates after legacy installation, while the furniture groups and
floor heights are known. It never transforms the room, lift, or route anchors.
"""
from collections import Counter
from source import HIDE
from .living import Front


def install(s):
    for key in ('ht','zy','dx'):s.adjust(key,fit)


def bed(o):
    """Find the face originally turned towards the aisle and its floor."""
    face=next((i for i,m in enumerate(o.mats[:4]) if m.startswith('xdu/duvet')),None)
    if face is None:return
    l,b,z,r,t,h=o.b
    assert sorted((r-l,t-b)) in ([58,156],[56,94]),o.b
    return ((l+r)//2,(b+t)//2,6 if z==85 else z-81,face,int(o.mats[face][-1]))


def old_component(o,bays):
    if getattr(o,'part','') not in ('ht','dx','zy','@haitang') or o.owner:return False
    l,b,z,r,t,h=o.b
    small,large=sorted((r-l,t-b))
    if not ((small,large) in ((44,108),(36,186),(4,126),(4,62),(4,60),(6,60),
                (4,56),(54,56),(58,156),(56,94),(36,58),(38,58),(18,54))):return False
    if not (o.mats[0] in (HIDE,'xdu/birch','xdu/silver','xdu/iron','xdu/blue','xdu/sage',
                        'xdu/studylocker','xdu/bedrail','xdu/quilt','xdu/quilt__2') or bed(o)):return False
    return any(floor<=z<h<floor+110 and X-8<=(l+r)/2<=U+8 and Y-8<=(b+t)/2<=W+8
               for (X,Y,_,U,W,_),floor in bays)


def station(f,z,seed,duvet,compact):
    """The entire unit fits a 2.16 by 1.03 metre bay including its side frame."""
    s=f.s
    head=1 if seed%2 else -1
    def part(u,v,b,U,V,h,m,face=None,top=None):
        l,r=sorted((u*head,U*head))
        return f.box(l,v,z+b,r,V,z+h,m,face,decor=True,top=top)
    # A single solid volume protects both the overhead bed and the low desk.
    # Ladder and desk can no longer stick out beyond the visible station.
    body=f.box(-40,-21,z,40,19,z+78,HIDE)
    body.living_bed=True
    # Desk, rear pinboard and full-height storage unit. The locker supports
    # the head end, while the steel uprights at the foot face the ladder.
    part(18,-18,0,40,19,68,'wood','lv_wardrobe')
    part(-40,-18,0,-37,19,68,'iron')
    part(-37,-16,27,18,17,30,'birch')
    part(-37,15,30,18,18,68,'wood','lv_cubby'+str(seed%3))
    part(-40,-19,68,40,19,76,'iron','duvet'+str(duvet),'lv_cover'+str(duvet))
    part(-17,-20,76,39,-17,86,'silver','bedrail')
    part(20,-13,76,36,14,80,'paper',top='lv_tick')
    for u in (-38,-21):
        part(u,-22,0,u+2,-18,75,'iron')
    # An alpha-tested face carries only the narrow rungs. The adjacent stiles,
    # side return, worktop, bed, folded blanket and rail have actual depth.
    l,r=sorted((-37*head,-20*head))
    f.skin(l,-22,z+4,r,z+70,'scare_lv_rungs')
    if seed%3:part(-36,-17,76,-13,17,81,'sage',top='lv_cover'+str((duvet+1)%3))
    else:part(-37,-17,0,-16,14,21,'birch','lv_drawers')
    if seed%5==1:part(-30,0,54,15,15,56,'birch')
    # Retain stock chair/objects at natural scale. The original stock desk,
    # ladder and pillow were 108, 118 and 57 HU long respectively.
    f.prop(-head*2,-33,z,'chair',2 if compact or seed%3 else 1,(seed*11)%23-11)
    if seed%3==0:
        f.prop(-head*12,5,z+30,'monitor',turn=180)
        f.prop(-head*12,-10,z+30,'keyboard',turn=181)
    else:
        f.prop(-head*19,3,z+32,'books',seed%2,178+seed%7)
        if seed%4==1:
            s.prop('clipboard','models/props_interiors/clipboard01.mdl',*f.pt(3*head,-3),z+31,f.yaw+13)
    if seed%2:
        f.prop(10*head,3,z+30,'mug')
    elif seed%7==2:
        s.prop('can','models/props_junk/garbage_sodacan01a.mdl',*f.pt(11*head,-10),z+34,33)


def fit(s,x,y,w,d):
    key=s.group
    s.tier=2
    stations=[(o,q) for o in s.boxes if o.group==key and getattr(o,'legacy',False) and (q:=bed(o))]
    bays=[(o.b,q[2]) for o,q in stations]
    assert stations,(key,'legacy loft array missing')
    reject={'ladder','workdesk','pillow','chair','monitor','keyboard','books','mug',
            'clipboard','desklamp','can','mealbox'}
    def replace(p):
        if p.get('_group')!=key or not p.get('_legacy') or p['kind'] not in reject:return False
        a,b,z=p['origin']
        return any(level<=z<level+107 and l-21<=a<=r+21 and t-21<=b<=T+21
                   for (l,t,_,r,T,_),level in bays)
    s.props[:]=[p for p in s.props if not replace(p)]
    s.boxes[:]=[o for o in s.boxes if o.group!=key or not old_component(o,bays)]
    counts=Counter()
    for i,(o,(cx,cy,z,side,kind)) in enumerate(stations):
        compact=max(o.b[3]-o.b[0],o.b[4]-o.b[1])==94
        ox,oy=Front(s,cx,cy,side).pt(0,7 if compact else 9)
        if key=='ht' and cy-y>970:
            # Four stations per bedroom. Leave the axis of the balcony and
            # the room-to-room passage clear on every occupied suite floor.
            left=cx<x
            mid=x-794 if left else x+343
            ox+=24 if cx<mid else -24
            counts[z,left]+=1
        station(Front(s,ox,oy,side),z,i+kind+z//10,kind,compact)
    if key=='ht':
        assert counts[934,True]==counts[934,False]==4,counts
        graduate_suites(s,x,y)
    residence_lobby(s,x,y,key)
    s.tier=0


def residence_lobby(s,x,y,key):
    """The second-floor information desk faces the main hall in each block.

    Keep the standing area and the stair flare clear. Reuse the desk in ZY
    and DX, where the original lost-property printer and keys are still in use.
    """
    z=154
    f=Front(s,x,y)
    if key=='dx':
        cx,cy,top=-187,138,195
        f.prop(cx-7,cy+10,top,'monitor',turn=176)
        f.prop(cx+7,cy+38,top,'keyboard',turn=173)
        f.box(cx-66,cy-2,top-2,cx+66,cy+54,top,'wood',decor=True)
        f.box(cx-56,cy+1,z+104,cx+56,cy+6,z+127,'iron','lv_service',decor=True)
        for a in (-48,48):f.box(cx+a,cy+1,z+127,cx+a+2,cy+3,z+140,'silver',decor=True)
    else:
        face=Front(s,x,y,3)
        rear=306 if key=='ht' else 316
        if key=='ht':
            face.box(-99,192,z,99,229,z+36,'birch','locker__drawers')
            face.box(-102,189,z+36,102,232,z+39,'stone',decor=True)
            face.prop(-11,264,z,'chair',1,180)
            top=z+39
        else:
            face.box(-105,229,z+32,105,301,z+35,'wood',decor=True)
            top=z+35
        v=204 if key=='ht' else 246
        face.prop(-24,v,top,'monitor',turn=180)
        face.prop(-24,v+17,top,'keyboard',turn=180)
        face.prop(35,v+4,top+2,'books',1)
        face.prop(72,v+6,top,'mug')
        face.box(-81,rear-9,z+97,81,rear-3,z+124,'iron','lv_service',decor=True)
        face.box(28,rear-10,z+49,110,rear-4,z+89,'silver','lv_keypanel',decor=True)
        face.box(-112,rear-10,z+52,-56,rear-4,z+88,'silver','lv_notice',decor=True)
        face.light(0,v,294)
    # The public laundry is listed in the accommodation guide without
    # a surveyed floor. Place its machines in a tiled recess by the lobby.
    mid=8 if key=='dx' else -45
    rear=306 if key=='ht' else 321 if key=='dx' else 316
    f.box(mid-69,rear-10,z,mid+69,rear-3,z+104,'tile')
    f.box(mid-69,rear-49,z,mid+69,rear-10,z+53,HIDE)
    f.box(mid-69,rear-51,z+53,mid+69,rear-10,z+56,'silver',decor=True)
    f.box(mid-60,rear-15,z+67,mid+60,rear-10,z+89,'sage','lv_wash',decor=True)
    for i in (-1,0,1):
        s.prop('washer','models/props_interiors/washer.mdl',x+mid+41*i,y+rear-30,z,-90)
    f.box(mid-40,rear-36,z+56,mid-32,rear-28,z+67,'blue',decor=True)
    f.box(mid-38,rear-34,z+67,mid-33,rear-29,z+69,'paper',decor=True)
    if key!='zy':
        a=88 if key=='dx' else 57
        f.box(a,rear-58,z,a+56,rear-6,z+91,'iron','vending')
    f.light(mid,rear-71,z+138,key!='dx')


def graduate_suites(s,x,y):
    """Even the compact sanitary bays in the north wing have usable doors."""
    def old_panel(o):
        if getattr(o,'part','')!='@haitang' or o.group!='ht':return False
        l,b,z,r,t,h=o.b
        return (z in (310,466,934) and (l-x,b-y,r-x,t-y)==(-291,1228,-174,1241)
                or (l-x,b-y,z)==(-1040,1282,942) and 'xdu/hallpapers2' in o.mats)
    s.boxes[:]=[o for o in s.boxes if not old_panel(o)]
    def prop(kind,path,u,v,z,yaw=0):
        s.prop(kind,'models/props_'+path+'.mdl',x+u,y+v,z,yaw)
    for level,z in ((3,310),(4,466),(7,934)):
        f=Front(s,x,y,2)
        # The former fixed partition concealed a navigable patch behind a
        # solid wall. A folded leaf now leaves a 100 HU opening on the suite.
        f.box(-291,1229,z,-279,1310,z+103,'sage')
        f.box(-291,1228,z+110,-171,1241,z+127,'silver',decor=True)
        f.box(-242,1352,z,-210,1394,z+37,HIDE)
        prop('toilet','interiors/toilet',-226,1394,z+1,-90)
        prop('roll','interiors/toiletpaperroll',-179,1337,z+37)
        f.box(-186,1327,z+30,-171,1347,z+33,'silver',decor=True)
        f.skin(-270,1395,z+63,-194,z+102,'lv_vent')
        # Finish the vanity back, including the formerly isolated narrow gap.
        f.box(-443,1327,z,-303,1396,z+118,'tile')
        prop('soap','interiors/soap_dispenser_static',-363,1303,z+36)
        prop('towel','interiors/towel_rack',-441,1225,z+39,0)
        f.box(-291,1244,z,-171,1396,z+2,'tile',decor=True)
        f.box(-158,1244,z,1,1394,z+2,'tile',decor=True)
        for a in (-249,-60):
            s.skin(x+a-8,y+1281,z+2,x+a+8,y+1297,z+3,'lv_vent',(5,),'fit')
        f.light(-222,1273,z+136,level!=4)
        f.box(-133,989,z,-44,1017,z+42,'birch','lv_boxes',side=3)
        prop('shoe','junk/shoe001a',-68,1003,z+47,70)
        prop('shoe','junk/shoe001a',-89,1001,z+47,88)
        f.box(-141,989,z+69,-27,994,z+118,'wood','hallpapers'+str(level%3),side=3,decor=True)
        # Upper wall cupboards flank each bed pair. Keep both bedroom doors,
        # the two balcony openings and the sight-line to the left room clear.
        for j,u in enumerate((-794,343)):
            for k in (-1,1):
                a=u+243*k
                f.box(a-46,990,z,a+46,1026,z+78,'birch','lv_twincup',side=3)
                f.box(a-48,988,z+78,a+48,1027,z+82,'wood',decor=True)
                f.box(a-42,1256,z,a+42,1288,z+28,'wood','lv_drawers')
                if (level+k+j)%2==0:
                    prop('luggage','unique/airport/luggage2',a,1008,z+84,90+k*4)
                else:
                    prop('luggage','unique/airport/luggage4',a,1271,z+29,-90+k*9)
                # The former bedroom openings were 250 HU holes from the
                # parapet to the lintel. Sliding frame and gathered curtain
                # sit inside the reveal. The middle 152 HU remain passable.
                a=u+202*k
                f.skin(a-125,1294,z+53,a+125,z+124,'scare_lv_sash'+str(int(k>0)))
                f.box(a-125,1285,z+52,a+125,1303,z+55,'silver',decor=True)
                f.box(u+77*k-2,1287,z,u+77*k+2,1303,z+117,'iron',decor=True)
            f.box(u-77,1290,z,u+77,1301,z+2,'silver',decor=True)
            # Low shared unit between the two study bays, with a pinboard,
            # well-used storage cubbies and a bottle beside the books.
            f.box(u-58,989,z,u+58,1014,z+37,'wood','lv_books',side=3)
            f.box(u-59,988,z+37,u+59,1016,z+40,'birch',decor=True)
            f.box(u-54,989,z+53,u+54,993,z+97,'wood','hallpapers'+str((level+j)%3),side=3,decor=True)
            f.prop(u-31,1003,z+42,'books',j,94)
            prop('flask','junk/garbage_glassbottle003a_static',u+29,1003,z+47)
            f.prop(u+12,1006,z+40,'mug')
            side=-1 if j==0 else 1
            a=u+side*308
            f.box(a-16,1051,z,a+16,1202,z+55,'birch','lv_books',side=1 if j==0 else 0)
            f.box(a-17,1050,z+55,a+17,1204,z+58,'wood',decor=True)
            f.prop(a,1111,z+60,'books',j,side*81)
            f.prop(a,1174,z+58,'mug')
            prop('flask','junk/garbage_plasticbottle001a_static',a,1154,z+68)
            # Narrow wiring trunk and switches, following the clear wall.
            f.box(u-293,988,z+103,u+290,991,z+106,'silver',decor=True)
            f.box(u-266,991,z+80,u-262,994,z+106,'silver',decor=True)
            f.box(u-271,990,z+69,u-257,994,z+81,'paper',decor=True)
