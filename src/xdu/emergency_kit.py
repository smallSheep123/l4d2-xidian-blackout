"""Optional noisy resupply in G building and the inpatient block.

One-use template delivers real pickup entities after the shutter opens.
No chapter state, route pin, kill quota or lock on a nearby exit.
"""
from source import mat,HIDE,output,vec
from .fixtures import rod
from .resupply import ITEMS


def paints():
    from furniture import Face
    f=Face(504,160,'#424944')
    f.panel((5,4,498,155),'#c2c2b1',4)
    f.box((8,8,105,152),'#67423a')
    f.box((44,42,70,117),'#d2cbbc')
    f.box((19,66,94,92),'#d2cbbc')
    f.label(301,46,'应 急 补 给',47,'#2f4140')
    f.line((127,82,476,82),'#7a8279',3)
    f.label(301,113,'开柜可能引来感染者',35,'#652f27')
    yield 'hp_emergency',f.result((512,128),5)
    f=Face(560,208,'#3f4c4c')
    for j in range(9):
        y=j*23
        f.panel((0,y,559,y+22),'#6c7572',4)
        f.line((8,y+14,550,y+14),'#565953',2)
    for j in range(28):
        x,y=f.rng.randint(30,532),f.rng.randint(0,183)
        f.line((x,y,x+3,y+f.rng.randint(11,21)),(57,34,17,65),3)
    f.box((201,61,361,141),'#263332')
    f.box((204,65,358,138),'#939687')
    f.label(281,99,'下拉开关',34,'#2c3836')
    yield 'hp_roll',f.result((512,128),5)
    for id,text,note in ((10,'七楼柜里有药和土制炸弹','拉闸声大  等人齐了再开'),
                         (11,'四楼东梯旁还有药','除颤器也在柜里')):
        f=Face(546,196,'#bdb5a0')
        f.line((0,22,542,22),'#995e4f',3)
        for y in range(90,195,51):f.line((12,y,536,y),'#81938c',1)
        # An old folded notebook sheet, with the warning in a second hand.
        f.line((295,0,300,195),'#9f967f',3)
        f.line((298,0,303,195),'#cec5ae',2)
        f.label(274,61,text,45 if id==10 else 51,'#383b38','chalk')
        f.label(264,137,note,41,'#5a312c','chalk')
        yield 'hp_aid_note'+str(id),f.result((512,128),5)


def install(s):
    if s.chapter not in (10,11) or hasattr(s,'reserve_box'):return
    group,tier=s.group,s.tier
    s.group,s.tier='reserve_box',0
    try:
        _build(s)
    finally:
        s.group,s.tier=group,tier


def _build(s):
    east=s.chapter==11
    x,y,z=(892,5724,466) if east else (1220,-3470,934)
    face=0 if east else 3
    def pt(a,b,h):return (x-b,y+a,z+h) if east else (x+a,y+b,z+h)
    def bb(a,b,h,c,d,H):
        p=pt(a,b,h)
        q=pt(c,d,H)
        return tuple(map(min,p,q))+tuple(map(max,p,q))
    def box(a,b,h,c,d,H,col,label=None,solid=False):
        o=s.box(*bb(a,b,h,c,d,H),col,sides={face:label} if label else None,
                mode='fit' if label else 'tile',structural=solid)
        o.scale_lip=False
        o.full=True
        if not solid:o.visual_only=True
        return o
    # Recessed plinth. A shallow service bay under the tray and two
    # folded side plates protect the hatch and the items on its shelf.
    box(-43,2,0,43,31,5,'iron',solid=True)
    box(-46,0,5,46,33,38,'wc_metal',solid=True)
    box(-42,33,8,42,34,35,'wc_smoke')
    for j in (-39,3):
        box(j,34,10,j+36,35,33,'wr_zinc')
        for k in range(4):box(j+6,35,15+k*4,j+30,36,16+k*4,'iron')
    box(-47,0,38,47,37,41,'wc_sill',solid=True)
    box(-46,0,41,46,4,76,'wc_metal',solid=True)
    for k in (-46,41):
        box(k,4,41,k+5,34,76,'wr_zinc',solid=True)
        box(k,34,41,k+5,36,76,'iron')
    box(-46,0,76,46,37,110,'wr_zinc',solid=True)
    box(-44,37,78,44,39,108,'iron','hp_emergency')
    box(-47,0,110,47,39,113,'wc_metal')
    box(-42,33,73,42,35,76,'iron')
    box(-35,19,73,35,26,76,'tube')
    s.pools.append((*pt(0,66,83),(89,92,75),148))
    # One push opens the cabinet. No use radius extends through its back.
    box(-14,34,9,14,38,33,'iron')
    box(-11,38,12,11,40,31,'wc_sill')
    for a in (-13,10):
        box(a,38,13,a+3,43,31,'wr_zinc')
    for u in (-7,7):
        rod(s,pt(u,39,28),pt(u,46,21),1.45,'iron',6)
    rod(s,pt(-9,46,21),pt(9,46,21),2.8,'red',8)
    box(-8,40,15,8,41,24,'wc_smoke')
    box(-5,40,27,5,41,29,'sage')
    # This invisible button is a trace target. All visible pieces, the
    # guard, lever and split housing are separate real geometry.
    s.control('func_button',bb(-40,36,11,40,49,76),'xd_reserve_use',HIDE,[
              output('OnPressed','xd_story','RunScriptCode','TryReserve()',0,1)],
              spawnflags=1025,wait=-1,sounds=0,rendermode=10,renderamt=0)
    s.boxes[-1].nav_skip=True
    s.control('func_movelinear',bb(-41,30,41,41,33,76),'xd_reserve_door','wr_zinc',
              [output('OnFullyOpen','xd_reserve_kit','ForceSpawn','',.01,1)],
              spawnflags=8,movedir='-90 0 0',movedistance=35,startposition=0,
              speed=10,blockdamage=0)
    s.boxes[-1].mats[face]=mat('hp_roll')
    s.boxes[-1].nav_skip=True
    # Keep item centres in reach. The native use trace will hit the items
    # only once the separate button is disabled and the leaf is above them.
    contents=('first_aid_kit','defibrillator','first_aid_kit') if east else (
        'first_aid_kit','pipe_bomb','pain_pills')
    kw={}
    for i,key in enumerate(contents):
        a=(i-1)*26
        dh,roll,_=ITEMS[key]
        pos=pt(a,19,41+dh)
        name='xd_reserve_item'+str(i)
        kw[f'Template{i+1:02d}']=name
        s.ent('weapon_'+key+'_spawn',*pos,spawnflags=2,solid=6,count=1,
              angles=vec((0,(90 if east else 0)+(-4,3,6)[i],roll)),targetname=name)
    s.ent('point_template',*pt(0,16,54),targetname='xd_reserve_kit',spawnflags=2,**kw)
    # A torn notebook page fixed at eye height, no always-on HUD instruction.
    # The notes face players coming out of the main stair. The hospital
    # page is on the third-floor landing, one flight below the cabinet.
    if east:
        l,b,h,r,t,H=(726,5471,353,728,5557,383)
        side=1
    else:
        l,b,h,r,t,H=(657,-3297,352,743,-3295,380)
        side=3
    o=s.box(l,b,h,r,t,H,'paper',sides={side:'hp_aid_note'+str(s.chapter)},mode='fit')
    o.visual_only=o.full=True
    for i in ((b+5,t-17) if east else (l+5,r-17)):
        bounds=(l,i,H-3,r+1,i+12,H+4) if east else (i,b,H-3,i+12,t+1,H+4)
        o=s.box(*bounds,'wc_sill')
        o.visual_only=o.full=True
    s.reserve_box=dict(stand=pt(0,92,0),switch=pt(0,47,46),items=contents,
                       center=pt(0,19,47),note=((r,(b+t)//2,(H+h)//2) if east else ((l+r)//2,t,(H+h)//2)))


def display_items(s):
    """Original low-poly silhouettes for the browser. The game spawns real items."""
    from .handgoods import block
    from math import cos,sin,pi
    def round_part(a,b,z,h,r,key):
        ring=[(a+cos(i*pi/6)*r,b+sin(i*pi/6)*r) for i in range(12)]
        for (x,y),(X,Y) in zip(ring,ring[1:]+ring[:1]):
            yield ((x,y,h),(X,Y,h),(X,Y,z),(x,y,z)),key
        yield tuple((x,y,h) for x,y in reversed(ring)),key

    def pack():
        # Taper the gussets, leave the carrying loop clear of the padded case.
        for a,z,b,h in ((8,0,4,1),(9,1,5,2),(10,2,5.5,12),(9,12,5,13),(8,13,4,14)):
            yield from block(-a,-b,z,a,b,h,'red')
        for a in (-7,6):
            yield from block(a,-5.72,2,a+1.2,5.72,12,'wc_smoke')
        yield from block(-9,-5.1,12,9,5.1,12.5,'black')
        for a in (-5,4):
            yield from block(a,-1,14,a+1.4,1,16.5,'black')
        yield from block(-5.2,-1.1,16.2,5.5,1,17.5,'iron')
        yield from block(-4,5.51,5.5,4,5.77,8,'paper')
        yield from block(-1.3,5.51,2.8,1.3,5.77,5.5,'paper')
        yield from block(-1.3,5.51,8,1.3,5.77,10.7,'paper')

    def contents(key):
        if key=='first_aid_kit':
            yield from pack()
        elif key=='defibrillator':
            yield from block(-9,-6,0,9,6,9,'wc_smoke')
            yield from block(-8,-5,9,8,5,12,'sage')
            yield from block(-7,6,3,1,6.45,8,'black')
            for x in (3,5):
                yield from block(x,6,4,x+1.5,6.53,6,'lv_scale' if x==3 else 'red')
            for x in (-5,2):
                yield from block(x,-3,12,x+3,4,13,'wc_sill')
        elif key=='pain_pills':
            yield from round_part(0,1,0,8,2.9,'paper')
            yield from round_part(0,1,2,6,2.94,'sage')
            yield from round_part(0,1,8,8.6,2.2,'wr_zinc')
            yield from round_part(0,1,8.6,10,3,'wc_sill')
        else:
            # Short dropped metal cylinder with dark bands.
            for z,h,r,m in ((0,1.8,2.65,'wc_smoke'),(1.8,10,2.2,'silver'),
                             (10,11.8,2.65,'wc_smoke'),(11.8,13,1.8,'wr_zinc')):
                yield from round_part(0,0,z,h,r,m)
            yield from block(1.8,-1.2,3,4.4,1.2,9,'black')
            yield from block(2,1.2,4,4.1,1.4,8,'red')

    cx,cy,cz=s.reserve_box['center']
    for j,key in enumerate(s.reserve_box['items']):
        def project(a,b,h):
            u=(j-1)*26+a
            return ((cx-b,cy+u,cz-6+h) if s.chapter==11 else (cx+u,cy+b,cz-6+h))
        for q,m in contents(key):
            yield [project(*p) for p in q],m

