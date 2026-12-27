"""Small worn fittings for the repurposed campus rooms.

Generated on the same grids as their physical backplates and racks. Lettering
is on the fixture itself, never projected onto the clean route or the HUD.
"""
from math import sin, cos, radians
from random import Random
from materials import canvas,label
from .road_art import patina


def bolts(draw,w,h,c=12):
    for x in (c,w-c):
        for y in (c,h-c):
            draw.ellipse((x-5,y-4,x+5,y+6),'#363734')
            draw.ellipse((x-4,y-5,x+4,y+3),'#aaa394')
            draw.line((x-2,y+1,x+3,y-2),'#494644',2)


def _register():
    # Cabinet hook marks are at x=16,32,48,64,80 in a 96 HU wide bay.
    im,d=canvas('#736957',768,512)
    rng=Random(170)
    for _ in range(115):
        x,y=rng.randrange(16,745),rng.randrange(38,492)
        d.line((x,y,x+rng.randrange(-17,22),y+1),rng.choice(('#685d4d','#978975')))
    d.rectangle((0,0,767,79),'#393f3b')
    label(d,(375,37),'场 馆 钥 匙',457,47,'#d1cbb7')
    for j,y in enumerate((112,304)):
        for i in range(5):
            x=128*(i+1)
            d.rectangle((x-39,y-18,x+40,y+18),'#373a37')
            d.rectangle((x-36,y-15,x+37,y+13),'#c6b996')
            label(d,(x,y-1),f'{j*5+i+1:02}',62,25,'#3b3934')
            d.ellipse((x-8,y+30,x+8,y+46),'#494538')
            d.arc((x-40,y+58,x+35,y+133),20,160,'#564f41',2)
    bolts(d,768,512,19)
    return patina(im,221,6,.91)


def _pump():
    im,d=canvas('#abaaa0',1024,512)
    rng=Random(46)
    ink='#3d4c4e'
    d.rectangle((28,24,996,484),outline=ink,width=3)
    label(d,(281,82),'生活给水泵组',404,53,ink)
    d.line((57,125,951,125),ink,4)
    for j,y in enumerate((211,358)):
        d.line((97,y,768,y),'#415864',11)
        d.ellipse((299,y-47,393,y+47),fill='#adafa5',outline=ink,width=6)
        d.polygon([(310,y-29),(382,y),(310,y+29)],ink)
        for x in (175,513,693):
            d.polygon([(x-25,y-22),(x+25,y+22),(x+25,y-22),(x-25,y+22)],ink)
        label(d,(352,y+66),('一号泵','二号泵')[j],134,29,ink)
    d.line((100,209,100,361),ink,11)
    d.line((768,209,768,361),ink,11)
    d.line((768,285,911,285),'#7f4639',11)
    d.polygon([(896,266),(946,285),(896,304)],'#79483c')
    d.ellipse((842,137,941,236),outline=ink,width=4)
    d.line((896,186,866,163),ink,4)
    for _ in range(130):
        x,y=rng.randrange(1024),rng.randrange(512)
        d.line((x,y,x+rng.randrange(3,61),y-3),'#8a8576',rng.choice((1,1,2)))
    bolts(d,1024,512,17)
    return patina(im,87,9,1.3)


def _strategy():
    im,d=canvas('#3e5950',768,512)
    line='#b6b69d'
    d.rectangle((28,29,740,483),outline=line,width=6)
    d.line((384,29,384,483),line,6)
    d.ellipse((309,181,459,331),outline=line,width=5)
    d.arc((-66,73,291,439),-90,90,line,width=5)
    d.arc((477,73,834,439),90,270,line,width=5)
    for x,k in ((28,1),(740,-1)):
        side=sorted((x,x+k*146))
        d.rectangle((side[0],188,side[1],324),outline=line,width=5)
        d.ellipse((x+45*k-14,242,x+45*k+14,270),outline=line,width=5)
        d.arc((x+146*k-67,190,x+146*k+67,322),-90 if k==1 else 90,90 if k==1 else 270,line,width=4)
    for i,(x,y) in enumerate(((181,324),(303,273),(187,219),(205,86),(61,417))):
        d.ellipse((x-18,y-18,x+18,y+18),'#7e4136',outline='#d9c4a6',width=2)
        label(d,(x,y),str((7,11,2,6,4)[i]),29,21,'#e4dcc7')
    d.line([(316,257),(273,203),(238,155),(216,109)],'#d7cca6',6)
    d.line([(211,137),(214,102),(244,119)],'#d7cca6',6)
    for x,y in ((243,278),(136,304),(224,220),(156,104),(65,369)):
        d.line((x-11,y-12,x+14,y+13),'#dfd7bb',6)
        d.line((x-12,y+11,x+13,y-14),'#dfd7bb',6)
    return patina(im,662,7,1.4)


def _dial():
    im,d=canvas('#4b514d',128,128)
    d.ellipse((2,2,126,126),'#343a39',outline='#8c8f8a',width=4)
    d.ellipse((11,11,117,117),'#b9b7a9')
    for i in range(25):
        a=radians(140+i*11)
        r=34 if i%4==0 else 42
        d.line((64+cos(a)*r,64+sin(a)*r,64+cos(a)*47,64+sin(a)*47),'#33362f',2)
    label(d,(64,91),'MPa',41,12,'#444840')
    d.line((64,64,37,33),'#732f26',4)
    d.ellipse((58,58,70,70),'#4a443a')
    return patina(im,521,5,.42)


def _enamel(k,text,color):
    im,d=canvas(color,512,128)
    d.line((9,118,486,115),'#222523',4)
    d.line((8,8,471,7),'#838371',2)
    if text in ('待取件','夜间值班','资料归还','临时留观'):
        from .mural import Pen
        d.polygon([(56,29),(447,14),(456,97),(433,96),(432,103),(62,110)],fill='#bbb09a')
        for x,y in ((52,31),(416,18)):
            d.polygon([(x,y),(x+44,y-7),(x+49,y+12),(x+7,y+20)],fill='#908269')
        p=Pen(849+k,512,128)
        p.row(256-35*len(text),70,text,73,'#312d26',k%2,2.0,348)
        ink=p.age()
        im.paste(ink,(0,0),ink)
    else:
        from .mural import Pen
        p=Pen(526+k,512,128)
        length=min(424,73*len(text))
        p.row(257-length/2,66,text,76,'#d1c7ae',1 if k%3 else 0,(-.72,.46,1.4)[k%3],length)
        ink=p.age()
        im.paste(ink,(0,0),ink)
    bolts(d,512,128,19)
    rng=Random(17*k)
    for _ in range(24):
        x=rng.randrange(8,508);y=rng.choice((rng.randrange(8,28),rng.randrange(99,122)))
        d.line((x,y,x+rng.randrange(4,26),y-5),'#685446',2)
    return patina(im,k+60,7,1)


def _pegboard():
    im,d=canvas('#656562',512,256)
    for y in range(8,256,16):
        for x in range(8,512,16):
            d.ellipse((x-4,y-3,x+4,y+5),'#87857b')
            d.ellipse((x-4,y-4,x+4,y+3),'#343636')
    return patina(im,735,8,1.3)


def _slotted(width,height,pitch):
    # A stainless threshold has fewer, deeper slots than the small return
    # under the changing-room benches. Rim, screws and dirt are to scale.
    im,d=canvas('#6d7069',width,height)
    rng=Random(width+height)
    d.rectangle((0,0,width-1,height-1),outline='#343837',width=3)
    d.line((4,4,width-4,4),'#adae9d',2)
    d.line((4,height-7,width-4,height-7),'#51534f',2)
    for x in range(20,width-17,pitch):
        if abs(x-width/2)<10:continue
        d.rounded_rectangle((x,12,x+pitch//2,height-10),3,'#97988d')
        d.rounded_rectangle((x,10,x+pitch//2,height-12),3,'#262c2b')
        h=rng.randrange(12,height-16)
        if rng.random()<.26:d.line((x,h,x+pitch//2,h+3),'#554639',2)
    for x in (10,width//2,width-11):
        y=height//2
        d.ellipse((x-4,y-4,x+4,y+4),'#999986',outline='#454742')
        d.line((x-2,y+1,x+2,y-1),'#454742')
    return patina(im,width+pitch,9,1.25)


def paints():
    yield 'shift_trench',_slotted(1024,48,14)
    yield 'shift_sump',_slotted(512,52,16)
    yield 'shift_tread',_slotted(512,96,22)
    yield 'shift_keys',_register()
    yield 'shift_water',_pump()
    yield 'shift_play',_strategy()
    yield 'shift_dial',_dial()
    yield 'shift_peg',_pegboard()
    for i,(key,name,col) in enumerate((
            ('duty','场馆值班','#414b46'),('service','水泵房','#494840'),
            ('change','更衣室','#304d54'),
            ('kit','器材借还','#354945'),('wash','洗衣房','#3d575d'),
            ('food','取餐口','#614137'),('copy','文印室','#413d39'),
            ('post','待取件','#3d5049'),('rest','临时留观','#3d5150'),
            ('return','资料归还','#4d443b'),('evening','夜间值班','#42515a'),
            ('ding','丁香11号楼','#4b4742'),('zhu','竹园1号楼','#384f49'),
            ('track','北操场','#3b4e4c'))):
        yield 'shift_'+key,_enamel(i,name,col)
