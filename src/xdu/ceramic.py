"""Original tile, lane-separator and deck-side finishes for the campus pools."""
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter


def ceramic(col,seed,wall=False,*,level=None,dry=False):
    """A continuous 256 HU repeat divided into 32 courses of eight-unit tile."""
    r=np.random.default_rng(seed)
    y,x=np.mgrid[:512,:512]
    # Mortar and a narrow enamel bevel continue through the lane T.
    u=x%16
    v=y%16
    cloud=r.normal(0,1.,x.shape)
    def soft(h,w):
        a=gaussian_filter(cloud,(h,w),mode='wrap')
        return a/a.std()
    grit=2.7*cloud+3.2*soft(5,5)+3*soft(36,36)
    joints=(u==0)|(v==0)
    sh=(u==15)|(v==15)
    light=((u==1)|(v==1))&~joints
    tint=r.normal(0,5.3,(32,32))[y//16,x//16]
    chip=(soft(.9,1.2)>2.17)&((u<3)|(u>13)|(v<3)|(v>13))
    scale=1. if min(col)>72 else .58
    a=(np.array(col)+scale*(grit+tint+light*12-sh*11-joints*48-chip*36)[:,:,None])
    # Surface wear concentrates at worn grout and the lower edge of the wall.
    moss=np.clip(soft(7,24)+soft(28,6)*.44-1.45,0,2.8)
    a-=moss[:,:,None]*[15,9,17]*scale
    if wall:
        a-=np.clip(soft(38,2)-.64,0,2)[:,:,None]*[6,8,13]
    if level is not None:
        # Brush coordinates on a vertical tile face are (u, -2*world_z).
        # The shallow residue left after pumping has a new surface level,
        # but the mineral ring and damp grout stay on the original course.
        wet=(y+2*level+soft(1,14)*.53+soft(2,3)*.34+256)%512-256
        residue=np.clip(.78+soft(3,15)*.36+cloud*.09,.05,1.4)
        edge=np.exp(-((wet+1.4)/2.0)**2)*residue
        a+=edge[:,:,None]*([34,32,26] if dry else [36,34,31])
        a-=(np.exp(-((wet-2.4)/2.7)**2)*residue)[:,:,None]*[33,30,24]
        soak=np.clip(wet/6,0,1)
        stains=np.clip((soft(13,2)-.25)*.56,0,1.2)
        a-=(soak*(.54+stains*.38+.32*joints))[:,:,None]*(
            [26,22,16] if not dry else [14,18,22])
        if dry:
            # The obsolete outdoor basins have a band of limescale and
            # sparse, taller streaks where the grout stayed damp longest.
            a-=(np.clip(soft(34,3)-1.1,0,2.4)*soak)[:,:,None]*[20,16,19]
    # Hairline cracks cross individual squares. Keep all edges periodic.
    out=Image.fromarray(np.clip(a,9,248).astype('uint8'))
    d=ImageDraw.Draw(out)
    for _ in range(14):
        x0,y0=r.integers(2,29,2)*16
        x1,y1=x0+r.integers(5,14),y0+r.integers(5,11)
        color=tuple(int(v*.58) for v in col)
        d.line([(x0,y0),(x0+3,y0+7),(x1,y1),(x1+1,y1+4),(x0+16,y0+16)],color)
    return out


def sockets():
    """Four small dark rail bores on transparent enamel. Actual-size fit."""
    im=Image.new('RGBA',(256,64),(50,61,61,0))
    d=ImageDraw.Draw(im)
    for x in range(32,256,64):
        d.ellipse((x-14,18,x+14,47),'#abafa4')
        d.ellipse((x-13,17,x+13,44),'#545959')
        d.ellipse((x-11,21,x+11,43),'#192123')
        d.arc((x-10,21,x+10,42),42,147,'#414a49',width=3)
    return im


def grate():
    # 16 replaceable slats per 48 HU module. The two connecting rods
    # are visible through the slots, rather than printed over each rib.
    im=Image.new("RGB",(512,128),'#1c2627')
    d=ImageDraw.Draw(im)
    for y in (20,91):
        d.rectangle((0,y,511,y+12),'#555954')
        d.line((0,y+2,511,y+2),'#7c7b6d',3)
    r=np.random.default_rng(818)
    for i in range(16):
        x=32*i
        d.rounded_rectangle((x+3,1,x+27,126),5,'#565e5b')
        d.rounded_rectangle((x+4,2,x+23,122),4,'#b2b4a9')
        d.line((x+6,5,x+6,119),'#d2d2bf',2)
        for y in range(10,121,10):
            d.line((x+9,y,x+20,y),'#898f84',3)
            d.line((x+9,y-2,x+20,y-2),'#c4c4b6')
    a=np.array(im).astype('f')
    n=r.normal(size=a.shape[:2])
    p=gaussian_filter(n,(9,13),mode='wrap')*39
    a+=n[:,:,None]*5-np.maximum(.5-p,0)[:,:,None]*[11,14,16]
    return Image.fromarray(np.clip(a,0,255).astype('uint8'))


def roller(col,key):
    # The flexible disk pack sits between two tapered collars in the mesh.
    x,y=np.meshgrid(np.arange(256),np.arange(64))
    r=np.random.default_rng(77+key)
    p=x%32
    f=np.interp(p,[0,4,7,9,12,19,21,25,29,31],[.46,.42,.57,1.19,1.08,1,.83,.66,.48,.45])
    f*=np.interp(y%32,[0,3,5,12,22,29,31],[.8,.76,.98,1.,1.12,.98,.8])
    f+=r.normal(0,.035,x.shape)
    a=f[:,:,None]*col
    hole=((p-15)/3.9)**2+((y%32-16)/9.7)**2<1
    a[hole]*=.42
    return Image.fromarray(np.clip(a,9,230).astype('uint8'))


def rubber():
    y,x=np.mgrid[:256,:256]
    r=np.random.default_rng(12821)
    grain=r.normal(size=x.shape)
    u=np.abs((x+y)%16-8)
    v=np.abs((x-y)%16-8)
    m=np.maximum(u,v)
    k=np.where(m<5,(5-y%8)*2,0)+np.where(m==5,-17,0)
    k=k+grain*6+gaussian_filter(grain,9,mode='wrap')*156
    return Image.fromarray(np.clip(k[:,:,None]+[53,78,101],14,190).astype('uint8'))

