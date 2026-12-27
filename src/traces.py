"""Deterministic cutout transfers for concrete, plaster and floor tiles."""
import numpy as np
from PIL import Image


SIZE = 512


def _noise(rng, rows, cols):
    coarse = rng.standard_normal((rows, cols), dtype=np.float32)
    return np.asarray(Image.fromarray(coarse).resize((SIZE, SIZE), Image.Resampling.BICUBIC))


def _spot(a, x, y, cx, cy, rx, ry, strength=1., angle=0., *, local=False, bend=0):
    # Pressure falls off towards the rim. Overlapping drops join into a pool.
    c, s = np.cos(angle), np.sin(angle)
    if not local:
        # Restrict the work to the projected ellipse plus edge displacement.
        w=abs(rx*c)+abs(ry*s)+13
        h=abs(rx*s)+abs(ry*c)+13+bend
        cut=np.s_[max(0,int(cy-h)):int(cy+h)+1,max(0,int(cx-w)):int(cx+w)+1]
        a,x,y=a[cut],x[cut],y[cut]
    u, v = x-cx, y-cy
    q = ((u*c+v*s)/rx)**2 + ((v*c-u*s)/ry)**2
    np.maximum(a, strength*np.maximum(0., 1-q)**.44, out=a)


def _wall(a, x, y, rng):
    # An oblique right hand. Fingertips, middle phalanges and palm pads
    # transfer independently so that the creases retain flecks of plaster.
    for cx,cy,rx,ry,angle in [(206,174,22,38,-.42),(259,187,22,39,.31),
                              (240,208,29,15,.09),(239,139,52,15,.16)]:
        _spot(a,x,y,cx,cy,rx,ry,.99,angle)
    for sx,sy,tx,ty in [(190,168,146,121),(205,127,191,51),(228,121,230,32),
                         (254,127,273,53),(278,141,314,89)]:
        tilt=-np.arctan2(tx-sx,sy-ty)
        for f,force in [(1.,1.24),(.64,.81),(.27,.73)]:
            _spot(a,x,y,sx+f*(tx-sx),sy+f*(ty-sy),10 if f==1. else 8,
                  15 if f==1. else 17,force,tilt)
        _spot(a,x,y,(sx+tx)*.5,(sy+ty)*.5,5,np.hypot(tx-sx,ty-sy)*.57,.57,tilt)
    # Abrasion on sliding away, followed by thinner vertical rivulets.
    a[:] = np.maximum(a,np.roll(a,(23,4),axis=(0,1))*.66)
    for _ in range(49):
        u=rng.uniform(188,278)
        _spot(a,x,y,u,234+rng.uniform(-24,21),rng.uniform(1,4),
              rng.uniform(27,104),rng.uniform(.49,.9),-.095)
    for u,t,b,w in [(194,174,301,2),(219,208,447,3.1),(251,203,364,2.4),
                    (266,211,290,1.6),(285,147,215,1.8),(165,156,245,1.3)]:
        bend=2*np.sin((y-t)*.048)+1.4*np.sin((y-t)*.12)
        path=(np.abs(x-u-bend)<w*(.95+.16*np.sin(y*.14))) & (y>t) & (y<b)
        a[path]=1.24
        _spot(a,x,y,u+2*np.sin((b-t)*.048)+1.4*np.sin((b-t)*.12),b,w+2,w+5,1.35)


def _drag(a,x,y,rng):
    # A pooled left edge, with irregular splits as the load moved to the right.
    for _ in range(30):
        _spot(a,x,y,rng.normal(116,21),rng.normal(265,29),
              rng.uniform(16,65),rng.uniform(10,36),1.32,rng.uniform(-.4,.6))
    v=y+19*np.sin((x-135)*.012)+.11*(x-145)
    for _ in range(73):
        length=rng.uniform(130,337)
        _spot(a,x,v,112+length*.46,rng.normal(266,33),length*.54,
              rng.uniform(1.1,9),rng.uniform(.6,1.03),rng.uniform(-.045,.045),bend=60)
    a *= np.clip(1.4-.0024*x+.15*_noise(rng,220,7),.25,1.2)
    for u,v,r in [(333,313,9),(385,289,6),(435,286,12),(452,264,4),
                  (213,340,7),(145,371,5),(301,141,4),(236,173,7)]:
        _spot(a,x,y,u,v,r*1.2,r,1.34,-.3)


def _shoe(a,x,y,rng):
    # Partial rubber outsole with alternating tread, worn ball and split heel.
    u=(x-256)*.945+(y-256)*.327
    v=(y-256)*.945-(x-256)*.327
    toe=((u+4)/84)**2+((v+88)/122)**2
    heel=((u-4)/66)**2+((v-131)/78)**2
    bridge=((u-40)/28)**2+((v-35)/82)**2
    body=np.minimum(np.minimum(toe,heel),bridge)
    ridges=(v-.44*np.abs(u)+.08*u)%28
    grooves=(ridges>7) & (np.abs(u+5)>5) & (np.abs(np.abs(u)-43)>4)
    edge=(body>.78) & (ridges>3)
    a[(body<1)&(grooves|edge)]=.88
    _spot(a,u,v,-18,-105,48,49,.95,local=True)
    _spot(a,u,v,23,162,29,30,1.08,local=True)
    a *= np.clip(.83+.26*_noise(rng,8,7)+.12*_noise(rng,33,27),.05,1.18)
    a[:] = np.maximum(a,np.roll(a,(8,-13),axis=(0,1))*.64)
    for _ in range(17):
        _spot(a,u,v,rng.normal(-48,16),rng.uniform(-130,-63),rng.uniform(18,59),
              rng.uniform(1,3),rng.uniform(.45,.83),-.73,local=True)


def _print(mark,seed):
    rng=np.random.default_rng(seed)
    y,x=np.indices((SIZE,SIZE),dtype=np.float32)
    wet=np.zeros_like(x)
    warp=1.4 if mark==_drag else .72
    for dim in (x,y):
        dim += warp*(2*_noise(rng,22,22)+.8*_noise(rng,98,98))
    mark(wet,x,y,rng)
    for _ in range(125 if mark!=_shoe else 49):
        u,v=rng.normal((212,234),(95,83))
        if not (15<u<SIZE-15 and 15<v<SIZE-15):continue
        r=rng.uniform(.85,2.25) if rng.random()<.84 else rng.uniform(2,4)
        _spot(wet,x,y,u,v,r,r*rng.uniform(1.,1.63),1.23,rng.uniform(-1.,1.))
    grain=_noise(rng,512,512)
    grit=_noise(rng,127,127)
    texture=_noise(rng,17,17)
    mask=(wet>.13) & (wet>.46+.105*grain+.115*grit+.069*texture)
    mask[:7]=mask[-7:]=False
    mask[:,:7]=mask[:,-7:]=False
    # Colour the transparent texels too, so filtered DXT5 edges stay burgundy.
    shade=np.clip(1.06-.43*wet+.09*texture+.08*grain+.085*grit,.21,1.)
    rgba=np.empty((SIZE,SIZE,4),dtype=np.uint8)
    rgba[:,:,:3]=[59,9,14]+shade[...,None]*[113,35,27]
    rgba[:,:,3]=mask.astype(np.uint8)*255
    return Image.fromarray(rgba)


def materials():
    return {name:_print(mark,seed) for name,mark,seed in (
        ('scare_drip',_wall,396),('scare_drag',_drag,123),('scare_shoe',_shoe,181))}
