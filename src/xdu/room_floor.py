"""One continuous floor finish per occupied bay.

The threshold, furniture feet and utility corners are drawn from the room
itself in campus axes. A jamb never acquires a second set of bootprints at
changelevel. No additional transparent or coplanar ground faces are needed.
"""
from math import cos, sin, radians, tau
from random import Random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from .road_art import field, fracture


# Base colour, physical joint spacing in HU, material.
FINISHES = {
    1: ((126,129,125),32,'terrazzo'),
    2: ((118,143,145),14,'wet'),
    3: ((123,115,103),131,'concrete'),
    4: ((162,148,129),47,'terrazzo'),
    5: ((127,135,135),21,'wet'),
    6: ((114,110,102),142,'concrete'),
    7: ((144,140,126),32,'terrazzo'),
    8: ((149,133,113),41,'stone'),
    9: ((153,150,143),35,'stone'),
    10: ((110,116,111),121,'paint'),
    11: ((134,145,144),50,'vinyl'),
    12: ((146,127,111),21,'wet'),
    13: ((119,114,102),96,'paint'),
    14: ((104,117,119),77,'rubber'),
}


def finish(room):
    # +Z brush projection is east/right, north/up. Keep the actual
    # structural slab and its edges. Only the walking face changes.
    slab, = (o for o in room.s.boxes if o.group==room.spec['name']
             and getattr(o,'pave',False) and o.b[0:2]+o.b[3:5]==room.spec['bounds'])
    slab.mode='fit'
    slab.full=True
    slab.mats[5]=f'xdu/shift_deck{room.index:02}'


def shade(scene,room,w,h,pt):
    mask=Image.new('L',(w,h),0)
    broad=Image.new('L',(w,h),0)
    soft=ImageDraw.Draw(broad)
    edge=ImageDraw.Draw(mask)
    for o in scene.boxes:
        if o.owner:continue
        x,y,z,X,Y,Z=o.b
        if Z<=6 or z>46:continue
        bb=(*pt(x,Y),*pt(X,y))
        if z<=8 and Z>12:
            edge.rectangle(bb,169)
            soft.rectangle(bb,152)
        elif z<46 and X-x>22 and Y-y>22:
            soft.rectangle(bb,77)
    # Low cupboards, machinery and the furniture legs sit on the slab.
    # Rails and overhead cupboards shouldn't leave dark horizontal bands.
    a=np.asarray(mask.filter(ImageFilter.GaussianBlur(7)),np.float32)
    b=np.asarray(broad.filter(ImageFilter.GaussianBlur(30)),np.float32)
    return 1-a*.0024-b*.0023


def _floor(i):
    from . import world, shelter, chapters
    scene=world.Atlas()
    room=shelter.build(scene,i,i,0,0,yaw=chapters.ROOMS[i][2])
    x,y,X,Y=room['bounds']
    base,pitch,kind=FINISHES[i]
    w,h=1024,1024
    def pt(a,b):
        return round((a-x)*w/(X-x)),round((Y-b)*h/(Y-y))
    u=Random(62844+53*i)
    rng=np.random.default_rng(338+713*i)
    im=Image.new('RGB',(w,h),base)
    d=ImageDraw.Draw(im,'RGBA')
    dx=round(w*pitch/(X-x));dy=round(h*pitch/(Y-y))
    joint=kind not in ('paint','rubber','vinyl')
    for a in range(-dx//2,w,dx):
        for b in range(-dy//2,h,dy):
            k=u.randint(-9,10) if joint else u.randint(-4,4)
            d.rectangle((a,b,a+dx-1,b+dy-1),tuple(t+k for t in base))
            width=2 if joint else 1
            d.line((a+dx-1,b,a,b,a,b+dy-1),(33,31,24,121 if joint else 63),width)
            d.line((a+dx-1,b+width,a+width,b+width,a+width,b+dy-1),(238,218,178,69 if joint else 27))
            if joint and u.random()<.23:
                d.polygon([(a,b),(a+u.randint(4,12),b+1),(a+4,b+5),(a,b+u.randint(6,12))],(42,40,36,104))
    if kind=='terrazzo':
        # Aggregate and twin inlaid borders follow the masonry.
        for _ in range(21000):
            a,b=u.randrange(w),u.randrange(h)
            s=u.choice([1,2,2,2,3,4])
            d.polygon(((a,b+1),(a+s,b-1),(a+s+2,b+2),(a+1,b+s)),u.choice(((59,54,46,104),(238,221,190,110),(81,92,83,127))))
        for k,n in ((29,10),(36,3)):
            d.rectangle((*pt(x+k,Y-k),*pt(X-k,y+k)),outline=(63,76,72,147),width=n)
    if kind in ('concrete','wet','terrazzo','stone'):
        for j in range(3 if kind=='concrete' else 1):
            fracture(d,u,u.randrange(136,887),u.randrange(135,900),u.randint(15,24),u.random()*tau,10)
    if kind in ('paint','rubber'):
        ink=(219,191,106,165) if i!=14 else (207,208,188,114)
        if i!=14:
            d.line((*pt(x+66,Y-59),*pt(X-75,Y-59),*pt(X-75,y+69)),ink,10)
            for _ in range(1300):
                a,b=u.randrange(90,905),pt(0,Y-59)[1]+u.randrange(-7,8)
                d.line((a,b,a+u.randint(1,8),b+u.randint(0,2)),(*base,147))
        else:
            d.arc((*pt(-149,314),*pt(149,16)),17,163,ink,9)
    for _ in range(186):
        a,b=u.randrange(w),u.randrange(h)
        L=u.uniform(5,56)
        v=u.uniform(0,tau)
        d.line((a,b,a+L*cos(v),b+L*sin(v)),u.choice(((33,27,23,49),(245,236,201,75))),u.choice((1,1,1,2)))
    for k in range(41):
        a,b=u.randrange(44,930),u.randrange(44,930)
        t=u.randrange(360)
        d.arc((a,b,a+u.randrange(8,68),b+u.randrange(31,91)),t,t+u.randrange(11,92),(35,29,24,61),u.choice((1,2,3)))
    # Heel/toe marks at walking distance from a door. Interrupted edges,
    # slightly different stance on each step and a print fading into dust.
    ax,ay,angle=room['ports'][0]
    ca,sa=cos(radians(angle)),sin(radians(angle))
    def walk(t,r):
        return ax+t*ca-r*sa,ay+r*ca+t*sa
    red=i in (1,6,9,11,13)
    stain=(76,33,22) if red else (44,41,33)
    for k in range(6 if i in (1,2,6,11) else 3):
        foot=(1-2*(k%2))
        side=foot*6+u.uniform(-3,4)
        step=25+24*k+u.uniform(-3,3)
        turn=foot*u.uniform(.04,.31)
        opacity=round((143 if red else 97)*(1-k*.13))
        for j in (-5,-4,-3,0,1,2,3,4,5,6):
            if u.random()<.09:continue
            l=-2 if j>4 else -3.1
            for a,b in ((l,-.25),(.23,-l)):
                p,q=[pt(*walk(step+j-v*turn,side+v+j*turn)) for v in (a,b)]
                d.line((*p,*q),(*stain,u.randint(opacity//2,opacity)),width=2)
        for _ in range(23):
            a,b=pt(*walk(step+u.uniform(-8,7),side+u.uniform(-5,6)))
            d.point((a,b),(*stain,opacity))
    # Localised residue. No repeating graphic stains or navigation cues.
    a,b=pt(*walk(61,u.choice((-32,38))))
    if i in (1,2,5,6,9,11,12,13):
        for j in range(194):
            px,py=u.gauss(a,31),u.gauss(b,46)
            radius=u.choice((1,1,1,2,3,5,9)) if j else 22
            d.ellipse((px-radius,py-radius,px+radius,py+radius*1.21),(*stain,u.randrange(44,146)))
    detail=field(im.size,27,rng)
    mid=field(im.size,11,rng)
    large=field(im.size,5,rng)
    grain=rng.standard_normal((h,w),dtype=np.float32)
    p=np.array(im,dtype='float32')
    p+=(8*grain+5*detail+6*mid+6*large)[:,:,None]
    dirt=np.clip((mid+.43*detail+large*.55-.83)*.5,0,1)
    p-=dirt[:,:,None]*np.array([34,39,43],np.float32)
    if kind in ('wet','concrete'):
        shape=field(im.size,6,rng)+.45*detail+.26*mid+.07*grain
        p[shape>1.06]*=.79
        p[(shape>1.02)&(shape<1.10)]+=10
    p*=shade(scene,room,w,h,pt)[:,:,None]
    return Image.fromarray(np.clip(p,0,255).astype('uint8'))


def paints():
    for i in FINISHES:
        yield f'shift_deck{i:02}', _floor(i)
