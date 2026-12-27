"""Surfaces for the old laboratory and canteen benches in the shelters.

All wear and tool marks are drawn here. No contact shadows baked under
weapons or medkits; the shelves must still read after a pickup.
"""
from math import sin, cos, pi
from random import Random
import numpy as np
from PIL import Image, ImageDraw


def noise(rng, w, h, shape):
    src=rng.normal(size=(h,w)).astype('f')
    image=Image.fromarray(src)
    return np.asarray(image.resize((shape[1],shape[0]),Image.Resampling.BICUBIC))


def surfaces(kind):
    rng=np.random.default_rng(3240+kind)
    wood=kind in (0,2)
    metal=kind in (1,4)
    shape=(512,1024)
    v,u=np.mgrid[:shape[0],:shape[1]].astype('f')
    x=u*(246 if kind==4 else 182)/1024
    y=v/8
    G=lambda w,h:noise(rng,w,h,shape)
    pitting=G(200,116)
    grain=G(1024,512)
    wear=G(14,7)+.22*G(88,44)
    edge=np.minimum.reduce([x,x[:,-1:]-x,y,64-y])
    base=np.array([[134,108,84],[118,124,125],[161,136,104],
                   [98,111,109],[152,159,149]][kind],dtype='f')
    ribs=0
    if wood:
        # Bent rays pass around knots. Every board has its own growth rings.
        strip=np.floor(y/16).astype(int)
        q=y+1.3*G(3,9)+.19*G(18,7)+.039*G(62,24)
        knots=np.zeros(shape,'f')
        for cx,cy,rx,ry in ((20,9,3.2,1.37),(67,28,1.65,.84),(148,50,4.2,1.8),(85,40,2,.9),(124,21,2.4,1.3)):
            d=((x-cx)/rx)**2+((y-cy)/ry)**2
            q-=1.16*(y-cy)*np.exp(-.19*d)
            knots-=np.exp(-1.7*d)*56+np.exp(-.38*d)*(12+12*np.cos(14*np.sqrt(d)))
        wave=2*pi*q+np.take([2.,7.,-6.,5.],strip)+G(7,16)
        rings=np.maximum(.0,np.cos(wave))**5
        surface=knots-14*rings+4.2*np.sin(wave*.48)+5.2*G(21,512)+4.7*G(37,336)+6.6*G(6,55)
        seam=(y+.07*G(17,5)+.035*grain)%16
        surface-=47*np.exp(-np.minimum(seam,16-seam)*5.5)
        surface+=13*np.exp(-((seam-.28)/.15)**2)
        surface+=np.take([-4,10,1,7],strip)
        if kind==2:surface*=.70
    elif metal:
        # Dulled brushed finish with cleaning streaks, not a mirror.
        surface=G(18,9)*4.0+G(44,22)*2.8+G(26,512)*3.6+G(10,160)*2.5
        if kind==1:
            ribs=np.clip((1.4-np.minimum(abs(y-3),abs(y-61)))*5,-3,3)*3
    else:
        # Diamond check rubber over a metal tray.
        dx=((x+.045*pitting)%1.84)/1.84
        dy=((y+.045*pitting)%1.84)/1.84
        edge_rib=np.abs(dx-.5)+np.abs(dy-.5)
        ribs=10*np.exp(-((edge_rib-.4)/.075)**2)*(1-2*(dy>.5).astype(int))
        surface=4.2*G(42,28)+3.3*G(180,120)-np.where(edge_rib>.57,10,0)
    surface+=ribs+wear*4.3+grain*5.5+pitting*3
    rgb=base+surface[...,None]
    if wood and kind==0:
        # Old blue enamel sticking to the growth lines of the outer leaves.
        cover=wear+.37*pitting-.08*edge+.2*np.cos(wave)
        blue=np.clip((cover-1.2)*3.,0.,1.)*.73
        rgb+=blue[...,None]*[-56,-18,5]
    # Rust and missing enamel concentrate around an edge, never flat all over.
    rust=np.clip(1.1+wear*.67+.39*pitting+.16*grain-edge*.63,0,1)
    if metal:rgb+=rust[...,None]*[2,-42,-74]
    else:rgb-=rust[...,None]*[31,26,25]
    if kind==4:
        # A fine join and two old storage rings on the medical return.
        rgb-=np.exp(-abs(x-169.4)*6)[...,None]*[39,43,37]
    rings=(((31,51,5.1),(35,50,5.3),(146,19,4.2)),((144,18,5.6),(147,19,5.65)),
           ((54,27,6.6),(58,26,6.6),(155,53,5.1)),((13,14,3.8),),((156,45,5.2),(158,46,5.25)))
    for px,cy,r in rings[kind]:
        d=np.hypot(x-px,y-cy)+grain*.06
        staining=np.exp(-((d-r)/.19)**2)*.62+.12*(d<r)
        staining*=np.clip(G(7,12)+pitting*.32+.9,0,1)
        rgb-=staining[...,None]*[45,51,49]
    rgb+=((edge<1.04)*(-27)+(abs(edge-.93)<.15)*43)[...,None]
    # Small rough patches and isolated scratches catch a passing torch.
    pic=Image.fromarray(np.clip(rgb,9,232).astype('uint8'))
    d=ImageDraw.Draw(pic,'RGBA')
    r=Random(545+kind)
    for _ in range(1150):
        X,Y=r.randrange(1024),r.randrange(512)
        angle=r.uniform(-.12,.12) if wood else r.uniform(-1.3,1.3)
        size=min(88,r.expovariate(.096))
        color=r.choice(((22,19,17,r.randint(6,53)),(249,237,209,r.randint(8,50))))
        d.line((X,Y,X+size*cos(angle),Y+size*sin(angle)),color,r.choice((1,1,1,2)))
    # Flush, slotted screws around the circumference and old nail dimples.
    anchors=[3,179] if kind!=4 else [3,243]
    for X in anchors:
        for Y in ((4,13,19,29,35,45,51,60) if wood else (4,60)):
            cx=round(X*(1024/(246 if kind==4 else 182)));cy=Y*8+r.randint(-2,2)
            for radius,color in ((1.48,(58,33,19,48)),(1.09,(32,28,24,100)),(.77,(44,40,36,220)),(.63,(148,142,124,215))):
                w=radius*(4.16 if kind==4 else 5.62);h=radius*8
                d.ellipse((cx-w,cy-h,cx+w,cy+h),fill=color)
            a=r.random()*pi
            dx=3*cos(a);dy=4*sin(a)
            d.line((cx-dx,cy-dy,cx+dx,cy+dy),(27,26,25,225),2)
    return pic


def trim():
    rng=np.random.default_rng(4114)
    v,u=np.mgrid[:32,:1024]
    shade=rng.normal(0,8,u.shape)+noise(rng,103,9,u.shape)*6
    shade+=26*np.exp(-((v-3)/1.8)**2)-26*np.exp(-((v-25)/2.)**2)
    rgb=np.array([98,107,105])+shade[...,None]
    chip=np.clip(noise(rng,153,8,u.shape)+.30*noise(rng,643,24,u.shape)-(v/28+.85),0,1)
    rgb-=chip[...,None]*[-7,37,55]
    pic=Image.fromarray(np.clip(rgb,9,214).astype('uint8'))
    d=ImageDraw.Draw(pic)
    for x in (16,270,512,752,1008):
        d.ellipse((x-4,10,x+4,20),'#39302a')
        d.ellipse((x-3,10,x+3,18),'#b3ad9e')
        d.line((x-2,12,x+2,16),'#474543',2)
    return pic


def paints():
    for k in range(5):
        yield 'wk_surface'+str(k),surfaces(k)
    yield 'wk_nosing',trim()

