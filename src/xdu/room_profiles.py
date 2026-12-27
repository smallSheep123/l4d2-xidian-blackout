"""Different circulation, door lines and storage at former campus facilities.

All dimensions describe the clear interior inside the masonry. The two
door records refer to the *same* world space on both sides of a loading
boundary. The 35-unit rebates are dimensioned from the two native door
frames. Do not offset the actual hinge to fit a piece of scenery.
"""
from typing import NamedTuple
from source import HIDE
from .fixtures import rod

class Use(NamedTuple):
    label:str
    # clear half-extents, clear ceiling above the grade
    X:int
    Y:int
    H:int
    # west,east,south,north and the distance along that face
    entry:tuple
    leave:tuple
    # centre, local yaw towards aisle, and top of surface
    guns:tuple
    kits:tuple
    ammo:tuple
    outer:str
    floor:str

USES={
 1:Use('远望谷值班室',210,160,152,(0,43),(1,-37),
       (-47,126,180,49),(-131,-125,0,32),(125,125,180,49),'ws_brick','in_clinic'),
 2:Use('泳馆更衣间',208,148,142,(2,-90),(2,90),
       (172,0,90,30),(-113,113,180,42),(-172,-32,270,30),'lv_limestone','tile'),
 3:Use('社区器材间',144,184,142,(0,-44),(2,87),
       (-47,-149,0,52),(86,148,180,33),(-102,148,180,40),'so_pier','deck'),
 4:Use('社区值班窗',224,192,162,(2,-110),(1,-43),
       (85,-157,0,43),(-42,157,180,48),(121,157,180,48),'so_pier','in_clinic'),
 6:Use('水泵检修房',180,189,170,(0,-28),(2,86),
       (-64,-154,0,34),(-85,154,180,47),(-145,53,270,47),'ws_brick','in_stacks'),
 # Enter from B's gallery and leave through the south elevation.
 7:Use('习题讨论室',223,171,144,(0,29),(2,0),
       (69,136,180,42),(-139,-136,0,42),(105,-136,0,35),'plaster','in_lecture'),
 8:Use('西端资料室',272,176,158,(0,34),(1,-26),
       (73,141,180,47),(-118,-141,0,42),(12,-141,0,27),'lv_limestone','in_stacks'),
 9:Use('文印室',190,154,144,(0,-34),(1,41),
       (-34,119,180,40),(-93,-119,0,51),(91,-119,0,51),'plaster','in_lecture'),
 10:Use('实训工具房',198,170,136,(0,0),(1,43),
       (90,-135,0,51),(-129,135,180,27),(-105,-134,0,40),'so_rib','in_stacks'),
 12:Use('工训侧窗',200,177,146,(2,-108),(2,108),
       (110,142,180,46),(-46,142,180,46),(-158,142,180,46),'lv_limestone','tile'),
 13:Use('包裹分拣间',223,163,142,(0,40),(2,105),
       (-77,-128,0,28),(134,128,180,33),(-153,128,180,40),'brick','in_dorm'),
 14:Use('校队候场间',224,192,162,(2,-112),(1,16),
       (103,157,180,36),(-61,157,180,36),(-169,157,180,36),'lv_clay','in_stacks')
}

def portal(use,record,out):
    face,n=record
    x,y=((-use.X-8,n),(use.X+8,n),(n,-use.Y-8),(n,use.Y+8))[face]
    return x,y,((180,0,270,90)[face]+(0 if out else 180))%360

def endpoints(index):
    if index not in USES:return (-232,0,0),(232,0,0)
    u=USES[index]
    return portal(u,u.entry,False),portal(u,u.leave,True)

def set_layout(spec,f):
    i=spec['index']
    def end(p):
        a,b,z=p
        return (*f.xy(a,b),(f.yaw+z)%360)
    spec['ports']=entry,leave=tuple(end(r) for r in endpoints(i))
    def approach(p,k):
        x,y,yaw=p
        c,d=((1,0),(0,1),(-1,0),(0,-1))[yaw//90]
        return x+c*k,y+d*k
    spec['approach']=approach(entry,-118)
    spec['departure']=approach(leave,118)
    if i in USES:
        u=USES[i]
        spec.update(use=u.label,bounds=f.rect(-u.X-16,-u.Y-16,u.X+16,u.Y+16),
                    inside=f.rect(-u.X,-u.Y,u.X,u.Y),clearance=u.H,
                    spawns=[f.point(a,b,10) for a in (-44,44) for b in (-35,35)])
        x,y,z=entry
        spec['vestibule']=type(f)(x,y,z,0).rect(-104,-58,-8,58)
    return spec

# In each room frame, suppress windows looking directly into the
# neighbouring wall, the back of a stair, or an adjacent services bay.
BLIND={1:(2,),2:(0,1,3),3:(1,3),4:(3,),6:(1,3),7:(1,3),9:(2,),
       10:(2,3),12:(0,),13:(1,3),14:(3,)}

def _shell(r,u):
    from .shelter import _Frame
    X,Y,H=u.X,u.Y,u.H
    b=r.box
    b(-X-16,-Y-16,0,X+16,Y+16,6,'stone',sides={5:u.floor}).pave=True
    b(-X-16,-Y-16,H,X+16,Y+16,H+18,u.outer,sides={4:'ceiling',5:'roof'})
    warm=r.index in (1,3,7,8,12)
    trim='wr_oak' if warm else 'wc_metal'
    # Each facade is built in a local frame with +Y looking outside.
    # Door recesses and sleeping bays have distinct perimeters.
    for k in range(4):
        yaw=(r.yaw+(90,270,180,0)[k])%360
        a,d=(Y,X) if k<2 else (X+16,Y)
        f=_Frame(r.x,r.y,yaw,0)
        def wall(l,y,z,h,b,t,key,face=None,solid=True):
            o=r.s.box(*f.volume(l,y,z,h,b,t),key,structural=solid,
                      sides={f.face[j]:v for j,v in (face or {}).items()})
            if not solid:o.visual_only=o.full=True
            return o
        def panel(l,b,r0,t):
            if l>=r0:return
            wall(l,d,b,r0,d+16,t,u.outer,{2:'wc_lime_sh'+str(r.variant)})
            if b==6:
                wall(l,d-2,6,r0,d,16,'wc_plinth',solid=False)
                wall(l,d+16,6,r0,d+18,24,'stone',solid=False)
        ends=[(n if k in (0,3) else -n,j) for j,(side,n) in enumerate((u.entry,u.leave)) if side==k]
        if ends:
            start=-a
            for n,j in sorted(ends):
                panel(start,6,n-35,H)
                panel(n-35,118,n+35,H)
                if j==int(r.entering):
                    # The unused threshold is already boarded in the next
                    # section. It has no door entity or floating handle.
                    wall(n-35,d+5,6,n+35,d+11,118,'iron',{2:'sh_roller',3:'sh_roller'}).mode='fit'
                    for dx in (-34,30):
                        wall(n+dx,d+2,6,n+dx+4,d+5,118,'iron',solid=False)
                    for h in (28,86):wall(n-34,d+2,h,n+34,d+5,h+5,trim,solid=False)
                wall(n-43,d-4,118,n+43,d,126,trim,solid=False)
                wall(n-31,d-5,122,n+31,d-4,125,'tube',solid=False)
                start=n+35
            panel(start,6,a,H)
        else:
            # The depth of the glass and sill is visible both inside and
            # outside. In the back of an embedded room leave a solid wall.
            # Don't put a fictitious window against the host masonry.
            if k in BLIND.get(r.index,()):
                panel(-a,6,a,H)
                continue
            half=min(a-37,(97,139,65,108)[(r.index+k)%4])
            center=(-1 if r.index%2 else 1)*min(22,a-half-27)
            L,R=center-half,center+half
            hi=H-15
            sill=89 if k==3 else 103
            panel(-a,6,L,H);panel(R,6,a,H)
            panel(L,6,R,sill);panel(L,hi,R,H)
            wall(L,d+6,sill,R,d+10,hi,'iron',{2:'sh_privacy',3:'sh_privacy'}).mode='fit'
            wall(L-3,d-5,sill-3,R+3,d+17,sill,'wc_sill',solid=False)
            cols=3 if half>105 else 2
            for j in range(cols+1):
                x=round(L+j*(R-L)/cols)
                wall(x-2,d-1,sill,x+2,d+13,hi,trim,solid=False)
            if r.index in (1,3,10,13):
                for h in (sill+10,hi-8):wall(L,d-3,h,R,d-1,h+3,'iron',solid=False)
    for j,(x,y,ang) in enumerate(r.spec['ports']):
        # Use one reversible coordinate system for the hardware, lamp and
        # approach. All of these move with the actual threshold.
        f=_Frame(x,y,ang,0)
        side=-1 if j==0 else 1
        def front(l,t,v,V,z,h,m,detail=None,solid=False):
            L,R=sorted((side*l,side*t))
            o=r.s.box(*f.volume(L,v,z,R,V,h),m,structural=solid,
                      sides={f.face[int(side>0)]:detail} if detail else None,
                      mode='fit' if detail else 'tile')
            if not solid:o.full=o.visual_only=True
            return o
        front(8,59,-54,54,0,6,'rd_granite',solid=True).pave=True
        front(8,14,-42,-35,6,126,trim)
        front(8,14,35,42,6,126,trim)
        front(8,17,-45,45,118,126,trim)
        if r.index not in (4,14):
            # Recessed light directly over the door, under the host beam.
            z=min(H-1,141)
            front(8,28,-41,41,z-6,z,trim)
            front(10,27,-29,29,z-8,z-6,'iron')
            front(12,24,-24,24,z-10,z-8,'tube')
        if not j and r.entering and r.index not in (1,7,13):
            # Put the house on the approach side of the masonry, where
            # light catches it. Avoid painting over a moving checkpoint.
            sign=-1 if u.entry[1]>0 and u.entry[0] in (0,3) else 1
            if r.index==12:sign=-1
            lo,hi=sorted((48*sign,113*sign))
            if r.index==12:front(9,11,-94,-47,52,99,HIDE,'scare_sh_refuge')
            else:front(9,11,lo,hi,42,107,HIDE,'scare_sh_refuge')
        if j!=int(r.entering):
            r.s.pools.append((*f.point(46*side,0,116),(87,81,66) if j==0 else (62,75,81),204))
    # Light and weather lines are tied to the structure. A pitched canopy
    # or an exposed conduit reads differently looking up from below.
    for y in ((0,) if r.index in (2,9,12) else (-65,65)):
        c=48 if y<0 else -48
        b(c-58,y-8,H-6,c+58,y+8,H,'iron',solid=False)
        b(c-52,y-5,H-8,c+52,y+5,H-6,'tube',solid=False)
    r.light(0,0,H-15,(85,81,70) if warm else (67,78,81),330)
    if r.index in (6,10):
        for x in (109,128):
            rod(r.s,r.point(x,-Y,H-12),r.point(x,Y-(6 if r.index==10 else 0),H-12),5,'wr_zinc',8)

def build(r,locked):
    u=USES[r.index]
    _shell(r,u)
    r.gate(locked)
    _stock(r,u)
    _character(r,u)

def _stock(r,u):
    """Stock three different pieces of furniture. The long side of a
    world model is not always its local X. Keep native rest angles."""
    from .shelter import _Frame,ARSENAL,equip
    s=r.s
    gear=[]
    for slot,(a,b,angle,z) in enumerate((u.guns,u.kits,u.ammo)):
        f=_Frame(*r.xy(a,b),(angle+r.yaw)%360,0)
        half=(92,55,39)[slot]
        def box(l,y,Z,h,Y,t,key,top=None,solid=True):
            q=s.box(*f.volume(l,y,Z,h,Y,t),key,structural=solid,sides={5:top} if top else None)
            if not solid:q.visual_only=q.full=True
            return q
        iron='wc_metal'
        face='wr_oak' if r.index in (1,3,7,8,12,13) else 'iron'
        if slot==0:
            style={1:'hatch',2:'seat',3:'flight',4:'hatch',6:'flight',7:'desk',
                   8:'hatch',9:'desk',10:'rack',12:'hatch',13:'crate',14:'seat'}[r.index]
        elif slot==1:
            style='seat' if r.index==14 else 'desk' if r.index in (7,12) else 'medical' if z>37 else 'flight'
        else:style='hatch' if r.index in (1,4,12,14) else 'crate'
        top='wk_surface'+str(4 if slot==1 else r.variant)
        case=style in ('flight','crate','medical')
        panel='wr_zinc' if style=='flight' else 'wood' if style=='crate' else 'wc_flat'
        box(-half,-33,z-4,half,33,z,face,top).mode='bench'
        if case:
            box(-half+2,-31,6,half-2,31,z-4,panel)
            box(-half+1,-32,7,half-1,32,10,iron,solid=False)
            for x in (-half+12,half-12):
                box(x-4,31,z-10,x+4,33,z-3,'iron',solid=False)
            if style=='medical':
                for h in range(17,z-7,12):
                    box(-half+5,31,h,half-5,32,h+1,'wc_metal',solid=False)
                    box(-10,32,h+3,10,35,h+5,'wr_zinc',solid=False)
        elif style=='hatch':
            box(-half+2,-32,6,half-2,25,z-4,'lv_limestone')
            box(-half,25,6,half,28,14,iron,solid=False)
            if slot==0:
                for x in (-half+4,half-4):
                    box(x-3,-31,z,x+3,-26,u.H,iron,solid=False)
                box(-half,-32,u.H-32,half,-26,u.H,'wr_oak',solid=False)
                box(-half,-35,u.H-34,half,-23,u.H-30,'iron',solid=False)
        else:
            for x in (-half+9,half-9):
                box(x-3,-28,6,x+3,28,z-4,iron)
            box(-half+10,-28,12,half-10,-24,18,iron,solid=False)
            if style=='seat':
                box(-half,-33,z,half,-30,z+23,'wood')
                box(-half,-30,z+17,half,-28,z+20,'iron',solid=False)
            elif style=='rack':
                box(-half+1,-30,27,half-1,20,31,iron)
                box(-half+1,-33,z,half-1,-30,z+25,'wr_zinc',solid=False)
            elif slot==0:
                box(-half+12,-26,7,-half+54,27,z-4,'wood')
                for h in (18,31):
                    box(-half+19,27,h,-half+7+40,29,h+2,'iron',solid=False)
        if slot==0:
            gear.extend(equip(s,r.index,lambda x,y,h:f.point(x,y+146,h+z-43),f.yaw,1))
        elif slot==1:
            if r.index in (1,4,8,13):
                pos=((-34,-14),(-8,-14),(20,-14),(-24,14))
            elif r.index in (6,9,10,14):
                pos=((-40,9),(-14,9),(12,9),(38,9))
            else:pos=((-18,-14),(18,-14),(-18,14),(18,14))
            for (x,y),turn in zip(pos,(87,93,79,96)):
                gear.append(s.ent('weapon_first_aid_kit_spawn',*f.point(x,y,z+6.5),spawnflags=2,solid=6,
                                  count=1,angles=f'0 {(f.yaw+turn)%360} 90'))
        else:
            gear.append(s.ent('weapon_ammo_spawn',*f.point(0,0,z+.1),spawnflags=2,solid=6,count=5,
                model='models/props_unique/spawn_apartment/coffeeammo.mdl',angles=f'0 {f.yaw} 0'))
        if slot!=2:r.light(a,b,z+58,(75,85,70) if slot else (101,84,58),192)
    r.spec.update(guns=ARSENAL[r.index-1],pickups=[o['classname'] for o in gear])

def _character(r,u):
    """Props relate to the former use and leave the two door arcs open."""
    s,i=r.s,r.index
    X,Y,H=u.X,u.Y,u.H
    def b(*args,**kw):return r.box(*args,solid=False,**kw)
    # Each entry retains its own legible survivor note on a real wall.
    # Choose an uninterrupted bay and centre it below its opening light.
    free=next(k for k in (2,3,1,0) if k not in (u.entry[0],u.leave[0]))
    if i==2:
        r.skin(-X,-77,52,-X+1,74,91,1,'scare_story02')
    elif free in (2,3):
        z=-Y if free==2 else Y-1
        # The pool bench has a back rail to 53 HU just under the pane.
        lower=58 if i==2 else 50
        r.skin(-76,z,lower,76,z+1,lower+37,free^1,f'scare_story{i:02d}')
    else:
        x=-X if free==0 else X-1
        r.skin(x,-79,49,x+1,79,89,free^1,f'scare_story{i:02d}')
    def bay(x,y,top,key='iron',wide=57):
        r.box(x-wide//2,y-24,6,x+wide//2,y+24,top,key)
        b(x-wide//2-1,y-25,top,x+wide//2+1,y+25,top+3,'wr_zinc')
    if i==1:
        # Side office with a returns window, log book and gate key hooks.
        r.box(61,77,6,67,Y-3,58,'lv_limestone')
        b(58,74,58,70,Y-2,63,'wood')
        for y in (76,149):b(61,y,63,67,y+5,H,'wood')
        r.box(62,81,63,66,149,117,'iron',sides={0:'sh_privacy',1:'sh_privacy'},fit=True)
        r.box(61,76,117,67,Y-3,H,'wood')
        bay(52,-129,39,'wood',92)
        r.prop('books','_interiors/books01',29,-124,42,12)
        r.prop('mug','/cs_office/coffee_mug',70,-130,42,5)
        r.prop('chair','_interiors/foldingchair',124,-118,6,129)
    elif i==2:
        r.box(-34,102,6,172,145,128,'iron')
        for x in range(-32,146,34):
            b(x,99,10,x+32,102,125,'wc_metal')
            b(x+3,98,92,x+29,99,113,HIDE,sides={2:'ed_louvre'},fit=True)
            b(x+4,96,56,x+7,99,66,'wr_zinc')
    elif i in (3,10,13):
        # Stacked flight cases, machine shop drawers, dispatch shelving.
        x,y={3:(-16,151),10:(118,126),13:(-33,128)}[i]
        bay(x,y,52,'wood' if i==13 else 'iron',85)
        if i==3:
            r.prop('luggage','_unique/airport/luggage1',-16,147,49,5)
            for a in (-115,115):
                rod(s,r.point(a,-Y,H-12),r.point(a,Y,H-12),4,'iron',5)
        elif i==10:
            for h in (18,30,42):b(x-34,y-26,h,x+34,y-24,h+3,'wc_metal')
            r.prop('mug','/cs_office/coffee_mug',98,126,55)
            r.prop('books','_interiors/books01',134,117,55,28)
        else:
            for x in (-65,1):
                b(x,105,55,x+4,152,135,'iron')
            b(-65,105,89,5,152,92,'wood')
            b(-65,105,130,5,152,133,'wood')
            for x,y,z,w,h in [(-54,107,55,23,23),(-26,111,55,26,15),(-29,112,70,23,12),(-45,119,92,40,26)]:
                b(x,y,z,x+w,y+30,z+h,'ms_carton',sides={2:'svc_label'},fit=True)
                b(x+w//2-2,y-1,z,x+w//2+2,y+29,z+h+1,'svc_tape')
    elif i==4:
        # Public counter has a deep return and a separate writing ledge.
        r.box(-187,87,6,-117,188,45,'wc_flat')
        b(-190,84,45,-112,189,49,'wr_oak')
        r.prop('books','_interiors/books01',-143,119,49,23)
        r.prop('mug','/cs_office/coffee_mug',-162,164,49)
        for x in (-186,-115,27,170):
            b(x,89,49,x+4,94,147,'wood')
        b(-186,90,121,174,95,H,'wc_flat')
        b(-180,86,119,164,99,121,'wr_oak')
    elif i==6:
        # Two pressure vessels, band clamps and overhead supply loops.
        from .lakeside import _Frame
        for y in (66,-17):
            a,c=r.xy(146,y)
            f=_Frame(s,a,c,r.yaw)
            f.lathe(0,0,0,[(6,23,'iron'),(14,30,'iron'),(98,30,'wr_zinc'),(109,22,'iron'),(113,8,'iron')],12,vertical=True)
            r.box(122,y-24,6,170,y+24,109,HIDE)
            rod(s,r.point(146,y,113),r.point(146,y,146),4,'wc_metal',6)
        rod(s,r.point(146,-17,146),r.point(146,Y,146),4,'wc_metal',6)
    elif i==9:
        bay(134,122,42,'wc_flat',73)
        r.prop('books','_interiors/books01',111,121,45,17)
    elif i==12:
        # Shared takeaway window with a separate inner pass and a raised
        # shutter. Break the bar at the point where the gun rack starts.
        for x in (-106,12):
            b(x,115,46,x+4,121,H,'wc_metal')
        b(-106,116,91,16,121,H,'wr_zinc')
        for z in range(94,H,7):b(-105,113,z,15,116,z+2,'iron')
        bay(0,-146,37,'iron',78)
        r.prop('mug','/cs_office/coffee_mug',-16,-142,40,31)
    elif i==14:
        # Changing bench and kit bag inside the return of the incoming door.
        r.box(-18,-176,6,181,-130,25,'wood')
        b(-17,-176,25,182,-129,28,'wr_oak')
        r.prop('luggage','_unique/airport/luggage2',121,-150,28)

