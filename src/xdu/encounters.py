"""Two encounters that never own a chapter gate or a progression index.

All positions are local to the compiled cuts. The road heads west from the
wooded fork and turns north into the block. The reward in the library sits behind
the eastern screen wall in the third-floor room, away from the stair loop.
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
READER=(-1160,2288,315)
CACHE=(-804,2288,355)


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
    s.ent('info_zombie_spawn',*RESET,targetname='xd_street_chaser',
          population='default',angles='0 0 0',AttackOnSpawn=1)
    s.ent('logic_timer',*RESET,targetname='xd_street_clock',StartDisabled=1,
          RefireTime=.86,UseRandomTime=0,out=[
          output('OnTimer','xd_street_flash','ShowSprite'),
          output('OnTimer','xd_street_flash','HideSprite','',.36)])
    s.ent('ambient_generic',*RESET,targetname='xd_street_click',spawnflags=48,
          message='buttons/button14.wav',health=5,radius=400)


def _stacks(s):
    # Two approaches around the screen. No progression item on this desk.
    # Use the same native pickup for each survivor, not a one-shot reward.
    x,y,z=CACHE
    def a(l,b,h,r,t,H,m,face=None,solid=False):
        piece(s,(l,b,h,r,t,H),m,face,1,solid)
    a(-840,2231,310,-834,2345,351,'wc_metal',solid=True)
    for b in (2231,2339):
        a(-834,b,310,-781,b+6,350,'wood',solid=True)
        a(-834,b,310,-780,b+6,314,'iron')
    a(-840,2228,348,-780,2348,351,'iron',solid=True)
    a(-840,2227,351,-779,2349,353,'in_laminate',solid=True)
    a(-840,2234,353,-836,2342,357,'wc_sill')
    a(-837,2240,328,-830,2336,341,'wr_zinc')
    for k in (2245,2321):a(-828,k,343,-783,k+10,347,'wc_smoke')
    a(-841,2250,391,-839,2326,415,'iron','enc_hush')
    a(-840,2244,426,-820,2332,430,'wr_zinc')
    a(-833,2247,423,-821,2329,426,'tube')
    s.pools.append((-795,2291,403,(113,121,105),182))
    s.ent('upgrade_laser_sight',x,y,z,targetname='xd_reading_optics',
          angles='0 0 0',spawnflags=2)
    s.ent('info_zombie_spawn',*READER,targetname='xd_reading_guest',
          population='witch',angles='0 185 0')
    # One note on the stair enclosure, below the regular floor sign.
    # The loan slip and return-machine interaction on the west remain free.
    piece(s,(-1614,2864,352,-1516,2866,384),'paper','enc_quiet',2)
    for a0,h in ((-1611,382),(-1532,381)):
        piece(s,(a0,2863,h,a0+13,2864,h+5),'wc_sill')
    s.pools.append((-1552,2825,378,(78,83,74),106))
    s.reading_risk=dict(guest=READER,cache=CACHE,note=(-1565,2864,368))


def install(s):
    if s.chapter not in (4,8):return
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
    if s.chapter==8:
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
