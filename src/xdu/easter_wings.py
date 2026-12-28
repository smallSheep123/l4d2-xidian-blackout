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
    # Keep the return reader in reach on the ground floor. The cabinet
    # stands in the northeast corner of the west stacks, clear of the
    # main gallery, with a 93 HU aisle between its front and the partition.
    def casing(bounds,m,face=None):
        a=s.box(*bounds,m,sides={1:face} if face else None,mode='fit' if face else 'tile')
        a.full=True;a.visual_only=True
    s.box(-1989,2460,6,-1839,2518,49,'in_laminate',sides={1:'rb_gasket'},structural=True)
    casing((-1839,2462,10,-1837,2516,48),'rb_housing')
    for v in (2463,2490):
        casing((-1837,v,11,-1836,v+25,47),'in_laminate')
    casing((-1836,2493,26,-1834,2495,38),'wc_metal')
    casing((-1836,2483,26,-1834,2485,38),'wc_metal')
    for y in range(2466,2514,4):
        casing((-1836,y,14,-1835,y+2,15),'iron')
    casing((-1839,2462,48,-1837,2516,50),'iron')
    casing((-1858,2471,49,-1840,2515,53),'wc_metal')
    # Recessed reader with steel guides, inset book and a return tray.
    casing((-1857,2472,53,-1844,2514,78),'rb_housing')
    casing((-1844,2472,53,-1841,2514,58),'rb_lip')
    casing((-1844,2472,66,-1840,2514,78),'rb_rim')
    casing((-1844,2476,58,-1843,2510,66),'black')
    casing((-1844,2472,58,-1841,2477,66),'rb_housing')
    casing((-1844,2509,58,-1841,2514,66),'rb_housing')
    casing((-1843,2477,65,-1838,2509,67),'rb_gasket')
    casing((-1840,2476,69,-1839,2510,76),'iron','egg_return')
    casing((-1843,2477,57,-1826,2509,59),'rb_lip')
    for y in (2477,2507):
        casing((-1842,y,58,-1826,y+2,61),'rb_rim')
        casing((-1854,y,78,-1846,y+2,79),'rb_gasket')
    for j in range(7):casing((-1853,2483+j*3,78,-1847,2484+j*3,79),'black')
    s.pools.append((-1806, 2494, 90, (64, 71, 56), 110))
    effects, init = [], []
    # Each tube has a visible sprite as well as a short-lived dynamic light.
    # Low settings can suppress dynamic light, but the slip itself stays.
    for i, (x, y, delay) in enumerate([(-1810, 2560, .10), (-1800, 2690, .56),
                                       (-1805, 2812, 1.09)]):
        s.box(x-37, y-6, 133, x+37, y+6, 138, 'iron', sides={4:'silver'}).visual_only = True
        name = 'egg_stacks_'+str(i)
        _glow(s, name+'_tube', (x, y, 130), '190 224 211', .38)
        # rendercolor covers exporters that discard underscore-prefixed keys.
        s.ent('light_dynamic', x, y, 112, targetname=name, _light='164 206 198 150',
              rendercolor='164 206 198',
              brightness=2, distance=178, style=0, spawnflags=2, angles='0 0 0',
              _inner_cone=0, _cone=0)
        init.append(output('OnMapSpawn', name, 'TurnOff'))
        effects.extend([_fire(name, 'TurnOn', delay), _fire(name+'_tube', 'ShowSprite', delay),
                        _fire(name, 'TurnOff', 12+delay), _fire(name+'_tube', 'HideSprite', 12+delay)])
    s.ent('logic_auto', -1810, 2560, 111, out=init)
    # Face the return machine across the narrow side aisle.
    s.control('func_brush', (-1747, 2780, 42, -1746, 2842, 104),
              'egg_slip', HIDE, [], StartDisabled=1, Solidity=1)
    s.boxes[-1].mats[0] = 'xdu/scare_egg_card'
    s.boxes[-1].nav_skip = True
    s.ent('ambient_generic', -1770, 2811, 73, targetname='egg_knock',
          message='physics/metal/metal_box_impact_hard1.wav', health=4,
          radius=535, spawnflags=48)
    effects.extend([_fire('egg_slip', 'Enable', 1.08), _fire('egg_knock', 'PlaySound', 1.12)])
    _switch(s,'egg_reader',(-1842,2482,57,-1828,2504,67),1,
            None,(-1838,2511,73),'buttons/button14.wav',effects)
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
    # These two self-contained props still use their original indoor
    # frames. Move their buttons, glows and collision together.
    from .sector import site
    from .legacy import shifted_ent, shifted_poly
    for key,make in ((8,_library),(12,_canteen)):
        if key not in s.ch.sectors:continue
        old=s.group,s.tier
        s.group,s.tier='scenario',0
        nb,ne,np,nf=map(len,(s.boxes,s.entities,s.pools,s.surfaces))
        try:
            make(s)
            dx,dy=site(s,key)
            for o in s.boxes[nb:]:
                x,y,z,X,Y,Z=o.b
                o.b=x+dx,y+dy,z,X+dx,Y+dy,Z
            for ent in s.entities[ne:]:
                ent.update(shifted_ent(ent,dx,dy))
            s.pools[np:]=[site(s,key,*p) for p in s.pools[np:]]
            s.surfaces[nf:]=[(g,t,shifted_poly(q,dx,dy),m) for g,t,q,m in s.surfaces[nf:]]
        finally:
            s.group,s.tier=old
