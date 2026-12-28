"""Two encounters that never own a chapter gate or a progression index.

All positions are local to the compiled cuts. The road heads west from the
wooded fork and turns north into the block. The reward in the library sits behind
the eastern stacks, south of the first-floor through corridor.
"""
from source import HIDE,output
from . import switchgear

# The alarm wakes on the approach. The switch, directly before the exit,
# is usable even when reached before the alarm has actually sounded.
# The audible unit at the fork is separate from the working reset at the
# residential entrance. No detour to the distant shops on the campus rim.
ENTRY=(-4380,2550,-390,5800)
APPROACH=(-828,4710)
LIMIT=52
BEND=(-10880,2050,-6738,6000)
OUT=(-12280,4280,-6970,8700)
RESET=(-6448,3142,54)
SWITCH='xd_street_reset'
READER=(-1160,1834,11)
CACHE=(-785,1834,51)


def paints():
    from furniture import Face
    f=Face(480,160,'#343f3c')
    f.panel((5,4,474,155),'#b8b39e',4)
    f.box((10,9,143,151),'#703730')
    f.label(76,76,'警',85,'#c9beaa')
    f.label(306,50,'社区联防',48,'#2b3937')
    f.line((152,84,468,84),'#625b48',3)
    f.label(306,116,'声光报警',37,'#45433c')
    yield 'enc_alarm',f.result((512,128),5)
    f=Face(560,184,'#b3af99')
    f.line((0,19,559,19),'#90463b',3)
    for y in (88,162):f.line((14,y,546,y),'#647571',2)
    f.line((384,1,380,180),'#8b8271',3)
    f.line((386,1,382,181),'#c8c4af',2)
    f.label(264,55,'东窗隔墙后有瞄具',49,'#373934','chalk')
    f.label(287,124,'关灯走  她还在哭',51,'#592e27','chalk')
    yield 'enc_quiet',f.result((512,128),6)
    f=Face(440,140,'#374642')
    f.panel((5,5,435,135),'#b6b5a9',4)
    f.label(222,69,'请 保 持 安 静',47,'#324240')
    yield 'enc_hush',f.result((512,128),4)


def piece(s,b,m,front=None,side=3,solid=False):
    o=s.box(*b,m,structural=solid,sides={side:front} if front else None,
            mode='fit' if front else 'tile')
    o.scale_lip=False
    o.full=True
    if not solid:o.visual_only=True
    return o


def _station(s,x,y,reset):
    # Galvanised foot, cable channel, separate recessed steel cabinet and
    # rain hood, oriented towards +Y on the inland edge of the pavement.
    def part(l,b,z,r,t,h,m,face=None,solid=False):
        return piece(s,(x+l,y+b,z,x+r,y+t,h),m,face,3,solid)
    part(-24,-29,0,24,0,6,'wc_sill',solid=True)
    part(-19,-24,6,19,-5,9,'iron')
    part(-15,-21,6,15,-8,35,'wr_zinc',solid=True)
    for a in (-18,14):
        part(a,-22,9,a+4,-7,36,'rb_housing')
    part(-13,-8,11,13,-7,32,'rb_housing')
    for h in range(15,30,4):part(-10,-7,h,10,-6,h+1,'iron')
    part(-20,-26,35,20,-4,73,'iron',solid=True)
    part(-21,-27,72,21,4,75,'wr_zinc')
    part(-21,2,70,21,4,72,'rb_lip')
    for a in (-19,17):part(a,-4,37,a+2,-2,70,'iron')
    if not reset:
        part(-16,-4,40,16,0,69,'rb_gasket')
        part(-15,0,54,15,2,65,'iron','enc_alarm')
        for u in range(-12,13,4):part(u,0,44,u+2,1,51,'rb_rim')
    else:
        s.control('func_button',(x-14,y+2,40,x+14,y+8,68),SWITCH,HIDE,
            [output('OnPressed','xd_story','RunScriptCode','QuietStreet()',0,1),
             output('OnPressed','xd_gates_open','Trigger','',0,1)],
            wait=.55,sounds=0,locked_sound=0,spawnflags=1024)
        button=s.boxes[-1]
        pos=switchgear.mount(s,button,3,7,(x,y,54))
        button.nav_skip=True
        s.street_alarm=dict(pos=pos,stand=(x,y+54,0),button=SWITCH,
                            entry=ENTRY,bend=BEND,out=OUT)
    # Alarm bell and perforated speaker above the case. No detached lamp.
    part(-11,-23,75,11,-5,79,'iron')
    part(-10,-22,79,10,-6,94,'rb_housing')
    for h in (80,83,86):part(-8,-6,h,8,-5,h+1,'rb_gasket')
    pt=switchgear.transform((x,y-6,90),3)
    for face,m in switchgear.rotate(pt,3,0,0,[(0,4.4,''),(.7,4.4,'iron'),
           (1.4,3.6,'rb_rim'),(2.4,3.4,'rb_mushroom'),(3.3,2.7,'rb_red')],14):
        s.facet(face,m)
    s.ent('env_sprite',x,y-1,90,targetname='xd_street_flash',model='sprites/glow01.vmt',
          spawnflags=0,rendermode=9,rendercolor='237 86 34',renderamt=208,scale=.31)
    s.ent('ambient_generic',x,y-1,88,targetname='xd_street_loop',
          message='Objects.emergency_alarm_loop',spawnflags=16,health=7,radius=2650,
          pitch=100,pitchstart=100)
    s.pools.append((x,y+31,89,(102,86,61),139))


def _street(s):
    _station(s,*APPROACH,False)
    _station(s,*RESET[:2],True)
    # A dedicated native population node, used only while the alarm rings.
    # Ambient spawners retain their normal behaviour in all chapters.
    # Validate its initial hull on the playable approach. RESET is inside
    # the switch body. The alarm moves this node to a hidden lane at use.
    x,y,z=s.street_alarm['stand']
    s.ent('info_zombie_spawn',x,y,z+8,targetname='xd_street_chaser',
          population='default',angles='0 0 0',AttackOnSpawn=1)
    s.ent('logic_timer',*RESET,targetname='xd_street_clock',StartDisabled=1,
          RefireTime=.86,UseRandomTime=0,out=[
          output('OnTimer','xd_street_flash','ShowSprite'),
          output('OnTimer','xd_street_flash','HideSprite','',.36)])
    s.ent('ambient_generic',*RESET,targetname='xd_street_click',spawnflags=48,
          message='buttons/button14.wav',health=5,radius=400)


def _stacks(s):
    # The east shelf ends at X=-821. Mount the pickup on its narrow
    # outer end, leaving both approaches down the aisle clear.
    from .sector import site
    x,y,z=site(s,8,*CACHE)
    dx,dy=site(s,8)
    def a(l,b,h,r,t,H,m,face=None,solid=False):
        piece(s,(x+l,y+b,6+h,x+r,y+t,6+H),m,face,1,solid)
    a(-36,-57,0,-30,57,41,'wc_metal',solid=True)
    for b in (-57,51):
        a(-30,b,0,23,b+6,40,'wood',solid=True)
        a(-30,b,0,24,b+6,4,'iron')
    a(-36,-60,38,24,60,41,'iron',solid=True)
    a(-36,-61,41,25,61,43,'in_laminate',solid=True)
    a(-36,-54,43,-32,54,47,'wc_sill')
    a(-33,-48,18,-26,48,31,'wr_zinc')
    for k in (-43,33):a(-24,k,33,21,k+10,37,'wc_smoke')
    a(-36,-44,47,-32,44,98,'wc_metal')
    a(-32,-38,72,-30,38,96,'iron','enc_hush')
    a(-36,-44,98,-16,44,102,'wr_zinc')
    a(-29,-41,95,-17,41,98,'tube')
    s.pools.append((x+9,y+3,99,(113,121,105),182))
    s.ent('upgrade_laser_sight',x,y,z,targetname='xd_reading_optics',
          angles='0 0 0',spawnflags=2)
    s.ent('info_zombie_spawn',*site(s,8,*READER),targetname='xd_reading_guest',
          population='witch',angles='0 185 0')
    # A handwritten tip on the west wall of the same reading room.
    piece(s,(dx-1454,dy+1772,48,dx-1452,dy+1870,80),'paper','enc_quiet',1)
    for a0,h in ((1775,78),(1854,77)):
        piece(s,(dx-1452,dy+a0,h,dx-1451,dy+a0+13,h+5),'wc_sill')
    s.pools.append((dx-1415,dy+1821,74,(78,83,74),106))
    s.reading_risk=dict(guest=site(s,8,*READER),cache=(x,y,z),note=(dx-1452,dy+1821,64))


def install(s):
    if s.chapter!=4 and 8 not in s.ch.sectors:return
    old=s.group,s.tier
    s.group,s.tier='scenario',0
    try:
        (_street if s.chapter==4 else _stacks)(s)
    finally:
        s.group,s.tier=old


def lines(s,q,v):
    from pathlib import Path
    if s.chapter==4:
        d=s.street_alarm
        return ['streetPanel <- '+v(d['pos']),'streetEntry <- '+q(ENTRY),
                'streetDuration <- '+str(LIMIT)+'.0',
                'streetBend <- '+q(BEND),'streetOut <- '+q(OUT),
                Path(__file__).with_name('street.nut').read_text('utf8')]
    if hasattr(s,'reading_risk'):
        return ['readingGuest <- '+v(s.reading_risk['guest']),
                Path(__file__).with_name('stacks.nut').read_text('utf8')]
    return []

def optics_preview(s):
    """Original field-tool case marker for the survey. The game has an
    upgrade entity here, so none of this is shipped in the BSP."""
    from .handgoods import block
    x,y,z=s.reading_risk['cache']
    z-=2
    def case(l,b,h,r,t,H,m):
        yield from block(x+l,y+b,z+h,x+r,y+t,z+H,m)
    # The preview has no engine models. A moulded insert holds four
    # individual sights, each with a barrel, lock rings and a rail mount.
    from math import cos,sin,tau
    def barrel(b,h,rows):
        last=None
        for u,r,m in rows:
            ring=[(x+u,y+b+r*cos(tau*i/12),z+h+r*sin(tau*i/12))
                  for i in range(12)]
            if last is not None:
                for i in range(12):
                    yield (last[i-1],last[i],ring[i],ring[i-1]),m
            last=ring
        yield tuple(reversed(last)),'rb_red'
    yield from case(-11,-16,0,10,16,4.5,'wc_smoke')
    yield from case(-11.5,-16.5,4.5,10.5,16.5,5.2,'wr_zinc')
    yield from case(-11,-16,5.2,10,16,6,'rb_gasket')
    yield from case(-11,-16,6,-9,16,20,'rb_housing')
    yield from case(-9,-14.8,7,-8.2,14.8,19,'wc_smoke')
    yield from case(-8.2,-6,10,-8,6,16,'paper')
    yield from case(-8,-4,12.3,-7.8,4,13.5,'rb_red')
    for k in (-14,7):
        yield from case(-11,k,6,-7.8,k+7,7.5,'iron')
        yield from case(10.5,k,2.2,12,k+6,6.1,'silver')
        yield from case(11.8,k+1,2.7,12.3,k+5,4,'iron')
    for d in (-16,15):
        yield from case(-9,d,6,10.3,d+1,6.8,'iron')
    for k in (-10.5,-3.5,3.5,10.5):
        yield from case(-6,k-2.6,6,6,k+2.6,6.7,'iron')
        yield from case(-2.2,k-2.15,6.7,2.8,k+2.15,8,'silver')
        yield from barrel(k,8.5,((-6,1.1,''),(-5.5,1.5,'iron'),(-4.2,1.5,'wc_metal'),
             (-4,1.32,'iron'),(1.8,1.32,'wc_smoke'),(2,1.65,'silver'),
             (3,1.65,'silver'),(3.2,1.47,'iron'),(5.4,1.47,'wc_metal'),
             (5.65,1.08,'rb_rim'),(5.67,.65,'rb_gasket')))
    for k in (-5,4):yield from case(10,k,2.5,14,k+1,4.1,'wc_smoke')
    yield from case(13,-5,2.2,14.5,5,4.4,'rb_gasket')
