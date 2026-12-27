"""Two optional, one-use, map-local interactions. No script or Director hooks."""
from math import cos, sin, tau
from source import HIDE, output


def paints():
    """Original labels. +X reads along +Y and -Y reads along +X."""
    from PIL import Image, ImageDraw
    from materials import age, label
    from random import Random

    # Ordinary campus signage. Binding names only belong in the
    # proximity prompts. The player is looking at a slot or an actual bell.
    dark, ivory = (32, 45, 46), (223, 217, 197)
    im = Image.new('RGB', (512, 92), (43, 61, 60))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6,5,505,85),4,outline=(123,137,123),width=2)
    label(d,(196,41),'自助还书口',286,50,ivory)
    d.line((371,13,371,78),ivory,2)
    label(d,(429,42),'03',77,52,(171,178,156))
    yield 'egg_return',age(im,1.1)
    im = Image.new('RGB', (256, 256), (44, 68, 72))
    d=ImageDraw.Draw(im)
    d.rectangle((3,5,250,250),outline=(117,108,71),width=5)
    d.rectangle((31,35,227,132),outline=(152,137,86),width=2)
    label(d,(129,80),'闭馆以后',172,40,(188,177,134))
    d.rectangle((168,169,229,245),fill=(187,181,154))
    for x in range(177,222,4):d.line((x,179,x,226),dark,2)
    yield 'egg_cover',age(im,1.3)
    im = Image.new('RGB', (256, 64), (94,57,44))
    d=ImageDraw.Draw(im)
    d.rectangle((4,4,251,59),outline=(159,136,95),width=2)
    label(d,(128,30),'取餐铃',142,38,ivory)
    for x in (14,241):d.ellipse((x-3,29,x+3,35),fill=dark)
    yield 'egg_hatch',age(im,1.4)

    # Frayed accession slip, paper fibres, pin head and a misaligned red stamp.
    im = Image.new('RGB', (512, 512), (215, 204, 170))
    d = ImageDraw.Draw(im)
    grey, red = (66, 77, 68), (130, 30, 29)
    label(d, (257, 76), '图 书 借 阅 卡', 378, 52, dark)
    d.line((38, 118, 472, 118), grey, 5)
    for y in (124, 202, 282, 362, 442):
        d.line((38, y, 472, y), grey, 2)
    for x in (38, 170, 472):
        d.line((x, 124, x, 442), grey, 2)
    for i, (field, value) in enumerate([('书名', '闭馆以后'), ('借阅人', '你'),
                                        ('归还人', '你身后的人'), ('归还时间', '03:13')]):
        y = 158 + 80*i
        label(d, (104, y), field, 108, 34, grey)
        label(d, (320, y), value, 276, 48, red if i == 2 else dark)
    stamp = Image.new('RGBA', (125, 60))
    sd = ImageDraw.Draw(stamp)
    sd.rectangle((3, 3, 121, 56), outline=red, width=4)
    label(sd, (62, 25), '已 还', 105, 36, red)
    stamp = stamp.rotate(12, expand=True, resample=Image.Resampling.BICUBIC)
    im.paste(stamp, (336, 395), stamp)
    d.ellipse((251, 15, 271, 35), fill=dark)
    d.ellipse((247, 10, 267, 30), fill=red)
    d.ellipse((252, 13, 257, 18), fill=ivory)
    alpha = Image.new('L', im.size, 255)
    cut = ImageDraw.Draw(alpha)
    rng = Random(313)
    for x in range(0, 512, 5):
        cut.line((x, 511, x, 511-rng.randrange(3, 19)), 0, 6)
    cut.polygon([(0, 481), (30, 512), (0, 512)], 0)
    im = age(im, 1.7)
    im.putalpha(alpha)
    yield 'scare_egg_card', im


def _fire(who, what, delay=0):
    return output('OnTrigger', who, what, '', delay, 1)


def _glow(s, name, pos, rgb, size, on=False):
    s.ent('env_sprite', *pos, targetname=name, model='sprites/glow01.vmt',
          rendermode=9, rendercolor=rgb, renderamt=206, scale=size,
          spawnflags=int(on))


def _switch(s, name, bounds, side, material, indicator, sound, effects):
    # One output and one relay for the whole team, even on simultaneous use.
    s.control('func_button', bounds, name, HIDE,
              [output('OnPressed', name+'_once', 'Trigger', '', 0, 1)],
              spawnflags=1025, wait=-1, sounds=0, locked_sound=0)
    if material:s.boxes[-1].mats[side]='xdu/'+material
    _glow(s, name+'_ready', indicator, '192 157 100', .055, on=True)
    s.ent('ambient_generic', *indicator, targetname=name+'_sound',
          message=sound, health=6, radius=595, spawnflags=48)
    s.ent('logic_relay', *indicator, targetname=name+'_once', spawnflags=1,
          out=[_fire(name+'_ready', 'HideSprite'), _fire(name+'_sound', 'PlaySound'),
               *effects])


def _library(s):
    # East edge of the low folio cabinet. Paper stack ends at X=-1859.
    def casing(bounds,m,face=None):
        a=s.box(*bounds,m,sides={1:face} if face else None,mode='fit' if face else 'tile')
        a.full=True;a.visual_only=True
    # The return cabinet has a separate toe kick, service latch, return
    # chute and steel lip. Keep the support clear of the usable slot.
    case=next(o for o in s.boxes if tuple(o.b)==(-1989,2460,310,-1839,2518,353))
    case.mats=list(case.mats)
    case.mats[1]='xdu/rb_gasket'
    case.mats[3]='xdu/in_laminate'
    casing((-1839,2462,314,-1837,2516,352),'rb_housing')
    for v in (2463,2490):
        casing((-1837,v,315,-1836,v+25,351),'in_laminate')
    casing((-1836,2493,330,-1834,2495,342),'wc_metal')
    casing((-1836,2483,330,-1834,2485,342),'wc_metal')
    for y in range(2466,2514,4):
        casing((-1836,y,318,-1835,y+2,319),'iron')
    casing((-1839,2462,352,-1837,2516,354),'iron')
    # Recessed reader with steel guides, inset book and a return tray.
    casing((-1857,2472,357,-1844,2514,382),'rb_housing')
    casing((-1844,2472,357,-1841,2514,362),'rb_lip')
    casing((-1844,2472,370,-1840,2514,382),'rb_rim')
    casing((-1844,2476,362,-1843,2510,370),'black')
    casing((-1844,2472,362,-1841,2477,370),'rb_housing')
    casing((-1844,2509,362,-1841,2514,370),'rb_housing')
    casing((-1843,2477,369,-1838,2509,371),'rb_gasket')
    casing((-1840,2476,373,-1839,2510,380),'iron','egg_return')
    casing((-1843,2477,361,-1826,2509,363),'rb_lip')
    for y in (2477,2507):
        casing((-1842,y,362,-1826,y+2,365),'rb_rim')
        casing((-1854,y,382,-1846,y+2,383),'rb_gasket')
    for j in range(7):casing((-1853,2483+j*3,382,-1847,2484+j*3,383),'black')
    s.pools.append((-1806, 2494, 394, (64, 71, 56), 110))
    effects, init = [], []
    # Each tube has a visible sprite as well as a short-lived dynamic light.
    # Low settings can suppress dynamic light, but the slip itself stays.
    for i, (x, y, delay) in enumerate([(-1810, 2560, .10), (-1750, 2690, .56),
                                       (-1710, 2812, 1.09)]):
        s.box(x-37, y-6, 445, x+37, y+6, 450, 'iron', sides={4:'silver'}).visual_only = True
        name = 'egg_stacks_'+str(i)
        _glow(s, name+'_tube', (x, y, 442), '190 224 211', .38)
        # rendercolor covers exporters that discard underscore-prefixed keys.
        s.ent('light_dynamic', x, y, 416, targetname=name, _light='164 206 198 150',
              rendercolor='164 206 198',
              brightness=2, distance=178, style=0, spawnflags=2, angles='0 0 0',
              _inner_cone=0, _cone=0)
        init.append(output('OnMapSpawn', name, 'TurnOff'))
        effects.extend([_fire(name, 'TurnOn', delay), _fire(name+'_tube', 'ShowSprite', delay),
                        _fire(name, 'TurnOff', 12+delay), _fire(name+'_tube', 'HideSprite', 12+delay)])
    s.ent('logic_auto', -1810, 2560, 415, out=init)
    # South face of the stair enclosure. The floor sign starts at X=-1662.
    s.control('func_brush', (-1743, 2865, 346, -1681, 2866, 408),
              'egg_slip', HIDE, [], StartDisabled=1, Solidity=1)
    s.boxes[-1].mats[2] = 'xdu/scare_egg_card'
    s.boxes[-1].nav_skip = True
    s.ent('ambient_generic', -1712, 2850, 377, targetname='egg_knock',
          message='physics/metal/metal_box_impact_hard1.wav', health=4,
          radius=535, spawnflags=48)
    effects.extend([_fire('egg_slip', 'Enable', 1.08), _fire('egg_knock', 'PlaySound', 1.12)])
    _switch(s,'egg_reader',(-1842,2482,361,-1828,2504,371),1,
            None,(-1838,2511,377),'buttons/button14.wav',effects)
    from .handgoods import detail
    book=s.boxes[-1]
    detail(book)
    book.owner.update(spawnflags=1024,movedir='0 180 0',speed=26,lip=1)
    book.nav_skip=True


def _bell(s):
    # The bell is a separate turned dome, base, stem and top button.
    # Its worn enamel number matches the hatch and has no keyboard icon.
    def metal(bounds,m,front=None):
        a=s.box(*bounds,m,sides={2:front} if front else None,mode='fit' if front else 'tile')
        a.full=True;a.visual_only=True
    metal((-3480,522,58,-3456,534,62),'rb_housing')
    metal((-3480,522,62,-3456,534,64),'rb_rim')
    metal((-3479,521,58,-3457,522,64),'iron','egg_hatch')
    rings=[(5.7,64.01),(5.75,65),(5.15,65.5),(4.8,65.75),
           (5.21,66),(5.15,67.1),(4.86,68.1),(4.03,69.2),(3.1,69.9),
           (1.48,70.45),(.7,70.5),(.68,72.5),(1.7,72.5),(1.75,73.3),(1.35,73.72)]
    n=16
    def pt(r,z,j):
        return (-3468+r*cos(tau*j/n),528+r*sin(tau*j/n),z)
    for k,((r,z),(R,Z)) in enumerate(zip(rings,rings[1:])):
        mat='rb_gasket' if k in (0,2,10) else 'rb_lip' if k in (1,4,7,11,12) else 'silver'
        for j in range(n):s.facet((pt(r,z,j),pt(R,Z,j),pt(R,Z,j+1),pt(r,z,j+1)),mat)
    s.facet([pt(1.35,73.72,j) for j in reversed(range(n))],'silver')


def _canteen(s):
    _bell(s)
    # The long stainless lip is visual only. Support the tray on the actual
    # counter (Z=52) and keep every solid within the old counter footprint.
    s.box(-3593, 521, 52, -3567, 531, 58, HIDE, structural=True)
    s.box(-3593, 521, 58, -3567, 531, 60, 'silver', structural=True)
    s.ent('weapon_pain_pills_spawn', -3580, 526, 60.75, targetname='egg_dose',
          spawnflags=2, solid=6, count=1, angles='0 268 0')
    s.ent('point_template', -3580, 526, 60.75, targetname='egg_order',
          Template01='egg_dose', spawnflags=2)
    _glow(s, 'egg_pickup', (-3580, 539, 109), '242 214 140', .23)
    _switch(s, 'egg_bell', (-3480, 521, 58, -3456, 535, 76), 2,
            None, (-3479, 520, 63), 'level/timer_bell.wav',
            [_fire('egg_order', 'ForceSpawn', .24), _fire('egg_pickup', 'ShowSprite', .24),
             _fire('egg_pickup', 'HideSprite', 6.24)])


def install(s):
    if s.chapter not in (8, 12):
        return
    old = s.group, s.tier
    s.group, s.tier = 'scenario', 0
    try:
        (_library if s.chapter == 8 else _canteen)(s)
    finally:
        s.group, s.tier = old
