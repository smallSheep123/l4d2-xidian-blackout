"""Road access independent of the checkpoint entrance.

One visible grated gate at a street or passage, never a second door in front
of a checkpoint. The only release comes from the actual task, never a shortcut control.
Valve's bots see a blocker while the grille is present. Neither the stock
checkpoint nor scripted map completion ever needs to be unlocked.
"""
from math import ceil,dist
from materials import label,age,canvas
from source import HIDE,output

# axis = 0 fixed x, 1 fixed y. Side is the direction towards arriving players.
# z ground, top bottom of rail, c centre of pedestrian opening, width/2.
# With a median between two raised sidewalks the frame goes to the road slab.
# Each shutter has exactly one way to open. A mission script and its native
# entity outputs can act on the same single-fire relay without a second gate.

FRAMES={
 1:(1,-2555,2973,3805,1,0,122,3150,116),
 2:(0,1252,-5252,-4896,-1,0,122,-5110,100),
 4:(0,-6564,2331,3768,1,0,122,3494,120),
 5:(1,2664,4922,5270,-1,6,109,5096,106),
 9:(0,3844,1184,1994,-1,0,122,1329,112),
 11:(0,-1885,7728,8042,1,0,122,7880,108),
 13:(1,-27,-2520,-650,1,0,114,-1584,105),
 14:(0,-5050,-127,300,1,0,122,65,111)
}

def paints():
    from . import padlock, stair_gates
    yield 'stair_closed', stair_gates.sign()
    yield from padlock.paints()
    from .wire_art import wing
    yield 'scare_access_wing',wing()
    # A narrow header above the shop exit and small enamel plates at the
    # kerb have different physical aspects. Typeset at the real aspect first,
    # then precompensate for the 512x256 power-of-two Source texture.
    from PIL import Image
    from random import Random
    plaques={
        1:('道闸电源','行政楼南厅','#293d40'),
        2:('排水泵房','设备通道','#31464f'),
        4:('联防报警','消防通道','#5a3531'),
        9:('疏散通道','严禁堆放','#36483f'),
        11:('急救通道','禁止停车','#354742'),
        13:('新综合楼','南出口','#253c39'),
        14:('海棠公寓','西门','#39434a'),
    }
    for n,(text,note,color) in plaques.items():
        wide=n==13
        w,h=(1460,200) if wide else (630,420)
        rng=Random(61240+n)
        im,d=canvas('#303534',w,h)
        d.rounded_rectangle((6,6,w-7,h-7),10,color,'#8f9080',4)
        d.rounded_rectangle((19,19,w-20,h-20),6,None,'#b4b2a0',2)
        ink='#dcdac4'
        if wide:
            label(d,(457,95),' '.join(text),615,101,ink)
            d.line((821,51,821,148),'#aea993',3)
            label(d,(1105,95),' '.join(note),405,99,ink)
        else:
            label(d,(w//2,138),text,510,111,ink)
            d.line((90,232,540,232),'#abac9e',3)
            label(d,(w//2,301),' '.join(note),480,66,ink)
        # Rolled edges, oxidised fasteners and hairline chips. Distress the
        # lower rim rather than obscuring the building name in low light.
        for x in (41,w-42):
            for y in (41,h-42):
                d.polygon([(x-8,y),(x-1,y+35),(x+7,y+12),(x+7,y)],'#513c30')
                d.ellipse((x-10,y-10,x+10,y+10),'#222823')
                d.ellipse((x-9,y-9,x+6,y+6),'#807361')
                d.line((x-5,y+1,x+3,y-4),'#403931',3)
        for _ in range(w//3):
            x=rng.randrange(4,w-8)
            y=h-1-rng.randrange(2,29) if rng.random()<.73 else rng.randrange(6,h-9)
            d.line((x,y,x+rng.randrange(1,13),y+rng.randrange(-2,3)),rng.choice(('#633f32','#727467','#252d2c')),rng.randrange(1,4))
        yield 'access_hold'+str(n),age(im,.91).resize((512,256),Image.Resampling.LANCZOS)


def install(s):
    sites=[key for key in s.ch.sectors if key in FRAMES]
    for key in sites:
        early=key!=sites[-1]
        _gate(s,key,early)
        if early:s.first_gate=s.access

def _gate(s,k,early):
    from .sector import delta
    dx,dy=delta(s,k)
    prefix='xd_first_' if early else 'xd_lane_'
    old=s.group,s.tier
    s.group='scenario';s.tier=0
    axis,v,lo,hi,side,z,top,c,w=FRAMES[k]
    a,b=c-w,c+w
    f=axis*2+int(side>0)
    def pt(x,u,h):
        return (v+x*side+dx,u+dy,h) if axis==0 else (u+dx,v+x*side+dy,h)
    def volume(x,y,l,r,bottom,height):
        a=pt(x,l,bottom);b=pt(y,r,height)
        return tuple(min(i,j) for i,j in zip(a,b))+tuple(max(i,j) for i,j in zip(a,b))
    def box(x,y,l,r,bottom,height,m,solid=True,**kw):
        o=s.box(*volume(x,y,l,r,bottom,height),m,structural=solid,**kw)
        if not solid:o.visual_only=True
        return o
    wings={f:'scare_access_wing',f^1:'scare_access_wing'}
    # Bolted steel standards and mesh return panels. Leave the drawn opening
    # clear of both side cabinets and the room for a standing survivor.
    if k==11:
        # The two brick ranges of the substation leave an open canopy
        # between them. A recessed bank of louvred power cabinets on the
        # west face blocks the side passage without closing the north walk.
        box(13,42,6696,7008,0,9,'stone')
        for p,q in ((6696,6800),(6800,6904),(6904,7008)):
            box(15,41,p,q,9,133,'wr_zinc',sides={0:'ed_louvre',1:'ed_louvre'},mode='fit')
            box(12,15,p,p+4,9,133,'iron',False)
            box(11,15,p+74,p+79,69,86,'silver',False)
        box(11,45,6696,7008,133,138,'iron')
    if k==13:
        # The two existing solid shop fronts close everything but the 210 HU
        # centre aisle. Shutter only that aisle, with louvred service cupboards
        # in the two open loading alleys instead of a fence across the shops.
        for l,r in ((lo,-2279),(-889,hi)):
            box(-3,72,l,r,0,128,'wr_zinc',sides={2:'ed_louvre',3:'ed_louvre'},mode='fit')
            box(-5,74,l,r,128,133,'iron')
            box(-6,75,l,r,0,13,'stone')
            for i in (l+5,r-5):box(-5,73,i-4,i+4,13,128,'iron')
        for i in (a-5,b+5):box(-6,6,i-5,i+5,0,130,'iron')
    for l,r in (() if k==13 else ((lo,a),(b,hi))):
        if k==4 and r-l>300:
            # A walled residential entrance with a stepped coping at the
            # post, a raised plinth, and short steel palisades between piers.
            n=ceil((r-l)/164)
            for i in range(n):
                x0=round(l+(r-l)*i/n);x1=round(l+(r-l)*(i+1)/n)
                box(-9,9,x0,x1,0,62,'brick')
                box(-10,10,x0,x1,1,13,'stone',False)
                box(-11,11,x0,x1,62,67,'wc_sill')
                box(-2,2,x0+8,x1-8,67,115,HIDE,sides=wings,mode='fit')
                box(-3,3,x0+8,x1-8,114,118,'iron')
                for u in ([x0+8,x1-10] if i==n-1 else [x0+8]):
                    box(-12,12,u-8,u+8,0,126,'so_pier')
                    box(-14,14,u-10,u+10,126,131,'wc_sill')
            continue
        count=max(1,ceil((r-l)/228))
        values=[round(l+(r-l)*i/count) for i in range(count+1)]
        for i,j in zip(values,values[1:]):
            box(-2,2,i+4,j-4,z+9,z+top-10,HIDE,sides=wings,mode='fit')
            for h in (z+5,z+top-10):box(-3,3,i,j,h,h+5,'iron')
        for i in values:
            i=min(r-5,max(l+5,i))
            box(-6,6,i-5,i+5,z,z+top+9,'iron')
            box(-9,9,i-8,i+8,z,z+14,'silver',False)
            box(-7,7,i-6,i+6,z+top+9,z+top+12,'silver',False)
    box(-10,10,a-16,b+16,z+top,z+top+15,'iron')
    box(-11,11,a-16,b+16,z+top+15,z+top+18,'silver',False)
    box(10,11,c-34,c+34,z+top+4,z+top+10,'tube',False)
    name=prefix+'gate'
    leaf=volume(-3,3,a,b,z,z+top)
    if k in (5,13):
        # Leave a real slot in the dorm facade / shop canopy. This also
        # clears the mullion above the projecting storefront.
        from copy import copy
        from .porches import _cut
        pocket=volume(-6,6,a-3,b+3,z+top,z+2*top+10)
        parts=[]
        for o in s.boxes:
            if o.group!=('dx' if k==5 else 'zc') or (k==5 and not o.structural) or o.b[2]<z+top:
                parts.append(o)
                continue
            for block in _cut(o.b,pocket):
                part=copy(o)
                part.b=block
                parts.append(part)
        s.boxes[:]=parts
    s.control('func_door',leaf,name,HIDE,[],movedir='-90 0 0',speed=145,wait=-1,lip=-4,
        spawnflags=0,forceclosed=0,dmg=0,_detail='grille',_station=k)
    grate=s.boxes[-1]
    grate.nav_skip=True
    # Same footprint, never solid. All outputs are idempotent, including the
    # fall-back I/O path in the event that script ticks stop during a horde.
    s.control('func_nav_blocker',volume(-8,8,a,b,z,z+88),prefix+'nav',
            'tools/toolstrigger',[],teamToBlock=-1,affectsFlow=0)
    s.boxes[-1].nav_skip=True
    # A shut grate blocks both teams physically. Match that mask in NAV,
    # including areas the engine marks again under a closed func_door.
    # At 145 HU/s the lower edge clears 104 HU before routing AI through.
    # Keep the automatic teardown in case the gate is ever obstructed.
    common=[
        output('OnTrigger',prefix+'nav','UnblockNav','',.72),
        output('OnTrigger',name,'Open'),
        output('OnTrigger',name,'Kill','',1.12),
        output('OnTrigger',prefix+'nav','Kill','',1.26),
        output('OnTrigger',prefix+'lamp','HideSprite'),
        output('OnTrigger',prefix+'sound','PlaySound')]
    if k==2:
        common.extend([output('OnTrigger','xd_pool_main','Open'),
                       output('OnTrigger','xd_pool_practice','Open'),
                       output('OnTrigger','xd_drain_motor','PlaySound'),
                       output('OnTrigger','xd_drain_motor','StopSound','',10.8)])
    relay='xd_first_open' if early else 'xd_gates_open'
    s.ent('logic_relay',*pt(0,c,z+78),targetname=relay,out=common,spawnflags=1)
    s.ent('logic_auto',*pt(0,c,z+82),out=[output('OnMapSpawn',prefix+'nav','BlockNav')])
    s.ent('ambient_generic',*pt(0,c,z+top),targetname=prefix+'sound',health=8,radius=1040,
            message='buttons/arena_switch_press_01.wav',spawnflags=48)
    # Place the control on the wider apron, at hand height. In #9 and #14
    # use a fixed location plate, never a fake push button.
    u=a-25 if a-lo>=hi-b else b+25
    if k==13:u=a-9
    if k==5:u=a+16
    # Use the existing shop transom rather than hiding half a cabinet inside
    # the south facade. Other gates use a passive placard with no controls.
    pin=pt(44 if k==13 else 22,u,z+77)
    s.ent('env_sprite',*pin,targetname=prefix+'lamp',model='sprites/glow01.vmt',
          rendermode=9,scale=.138,rendercolor='233 141 70',renderamt=210,spawnflags=1)
    if k==13:
        box(29,36,u-6,u+6,z+70,z+85,'iron')
        box(36,41,u-5,u+5,z+73,z+81,'rb_red')
        box(29,31,c-73,c+73,z+top+24,z+top+44,'iron',False,mode='fit',sides={f:'access_hold13'})
    elif k!=5:
        box(2,14,u-22,u+22,z+25,z+74,'iron')
        box(4,18,u-24,u+24,z+74,z+76,'silver',False)
        box(14,17,u-4,u+4,z+70,z+74,'signal',False)
        box(14,16,u-21,u+21,z+36,z+64,HIDE,False,mode='fit',sides={f:'access_hold'+str(k)})
    if early:
        key='xd_express' if k==13 else next(t['button'] for t in s.tasks if t['sector']==k and t['act']=='switch')
        obj=next(t for t in s.entities if t.get('targetname')==key)
        obj['_io'].append(output('OnPressed',relay,'Trigger','',0,1))
    if k==5:
        from . import padlock
        padlock.install(s)
    s.pools.extend([(*pt(75,u,z+89),(110,86,55),241),(*pt(74,c,z+105),(62,91,95),285)])
    # The sign is read from the raised sidewalk.
    stand=pt(61,u-16 if k==11 else u,z+(5 if k in (2,9,14) else 0))
    s.access=dict(key=name,pos=pt(21,u,z+51),stand=stand,
                  lane=pt(0,c,z),leaf=leaf,axis=axis,side=side)
    if k==5:
        s.access.update(pos=padlock.AT,stand=padlock.STAND)
    # Allow the gallery inside the pump house. Keep over 300 HU clear of the actual door.
    assert dist(s.outgoing["ports"][0][:2],pt(0,c,z)[:2])>300
    s.group,s.tier=old

