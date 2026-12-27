"""The two circular pavements and standing seams at the Invengo arena.

A single opaque stone surface carries the joints. It remains registered
when a chapter cuts through a fan or switches to another local origin.
"""
from math import cos, sin, tau
from random import Random

# Uncut survey coordinates. Do not infer a survey landmark from a decal.
PLAZAS = ((944,458,True),(850,347,False))
STONE = 'so_concentric'

def axes(q, dims, shift):
    from .world import xy
    dx,dy=shift
    x,y=q[0][0]+dx,q[0][1]+dy
    cx,cy=min((xy(u,v) for u,v,_ in PLAZAS),
              key=lambda c:(c[0]-x)**2+(c[1]-y)**2)
    w,h=dims
    return [(w/2144,0.,0.,(0.5+(dx-cx)/2144)*w),
            (0.,-h/2144,0.,(0.5+(cy-dy)/2144)*h)]


def stone():
    from materials import canvas, age
    rng=Random(944458)
    img,d=canvas('#9e9a91',1024,1024)
    # Large cut granite pavers have slight tonal differences between slabs.
    # Bronze inserts line up at every other radial joint, through all rings.
    radii=(0,103,151,207,268,323,377,432,498)
    def at(a,r):
        return round(512+r*cos(a)),round(512+r*sin(a))
    for j,(r,t) in enumerate(zip(radii,radii[1:])):
        for k in range(48):
            a=k*tau/48
            outer=[at(a+i*tau/384,t) for i in range(9)]
            inner=[at(a+i*tau/384,r) for i in range(9)]
            tone=rng.randrange(-11,12)+(-6 if j in (2,5) else 0)
            colour=tuple(n+tone for n in (171,170,162))
            d.polygon(outer+inner[::-1],fill=colour)
            m=(r+t)*.5
            d.line([at(a+i*tau/384,m) for i in range(9)],fill='#87857d',width=1)
            if r>180:
                d.line((at(a+tau/96,r),at(a+tau/96,t)),fill='#807f78')
    for k in range(48):
        a=k*tau/48
        d.line((at(a,89),at(a,498)),fill='#61574a',width=4)
        d.line((at(a,89),at(a,498)),fill='#b49a76',width=2)
    for j,r in enumerate(radii[1:]):
        for offset,width,colour in ((0,8,'#706453'),(-1,5,'#977e5e'),(-2,1,'#ddc7a3')):
            u=r+offset
            d.ellipse((512-u,512-u,512+u,512+u),outline=colour,width=width)
        if j in (1,5,6):
            for k in range(48):
                x,y=at(k*tau/48,r-3)
                d.ellipse((x-3,y-3,x+3,y+3),'#6e5b41','#b9a380')
    return age(img,.75)


def bronze():
    from materials import canvas, age
    rng=Random(7549)
    img,d=canvas('#b58c5a',256,512)
    # One trapezoidal bay. Seams continue horizontally to the neighbouring
    # face. Short standing seams are separate folded geometry at each joint.
    for i in range(8):
        t=i*64
        k=rng.randrange(-7,7)
        d.rectangle((0,t,255,t+63),fill=(184+k,141+k,90+k))
        for v in range(t+9,t+57,8):
            d.line((2,v,253,v),fill='#a37d50',width=2)
            d.line((3,v+2,252,v+2),fill='#d1ac76')
        d.line((0,t+1,255,t+1),fill='#745231',width=3)
        d.line((0,t+3,255,t+3),fill='#d8b078',width=2)
        for x in (12,243):
            d.ellipse((x-2,t+5,x+2,t+9),fill='#876134',outline='#e0b276')
    for i in range(28):
        x,y=rng.randrange(256),rng.randrange(8)*64+1
        d.line((x,y,x,y+rng.randrange(5,42)),fill='#927452',width=rng.choice((1,1,2)))
    d.rectangle((0,0,255,5),fill='#d6ba91')
    d.rectangle((0,500,255,511),fill='#65472f')
    return age(img,.58)


def seams(s,p,i,base):
    # Two folds, one catching the sky and one below. Edge lines lie on
    # their own adjacent planes. Leave the east lettering clear.
    if i in (47,0,1):
        return
    def fold(r,z):
        x,y,_=p(i,r,z)
        peak=p(i,r+6,z)
        def side(j):
            u,v,_=p(j,r,z)
            return x+(u-x)*.017,y+(v-y)*.017,z
        return side(i-1),peak,side(i+1)
    top=fold(1992,825)
    foot=fold(1538,base)
    for a,key in enumerate(('nic_bronze','so_fold')):
        # The tapered bend is triangulated by the same geometry pipeline.
        s.facet((top[a],top[a+1],foot[a+1],foot[a]),key)
    s.facet(top,'silver')
    s.facet(foot[::-1],'iron')

