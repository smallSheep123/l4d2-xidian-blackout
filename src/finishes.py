"""Original indoor finishes, lamp diffusers, painted surfaces and linens."""
import math
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


# Floor heights in HU. Vertical brush UVs are -Z/256, even above ground level.
FLOORS = (6, 206, 414, 622, 830, 1038)


def _rgb(a):
    return Image.fromarray(np.clip(np.rint(a),0,255).astype("uint8"))


def _fractal(rng,w,h,x,y):
    # A one-cell periodic extension avoids dark seams at tile edges.
    n=rng.random((y,x),dtype=np.float32)-.5
    n=np.pad(n,2,mode="wrap")
    hi=Image.fromarray(n).resize((round((x+4)*w/x),round((y+4)*h/y)),Image.Resampling.BICUBIC)
    l,t=round(w*2/x),round(h*2/y)
    return np.array(hi.crop((l,t,l+w,t+h)))


def _patina(rng,w=512,h=512):
    return (_fractal(rng,w,h,5,7)*19 + _fractal(rng,w,h,10,13)*11
            +_fractal(rng,w,h,45,49)*8 + _fractal(rng,w,h,117,122)*5
            +rng.normal(0,3.3,(h,w)))


def _wall(rng):
    """Two coats of limewash with a scuffed lower band and a tiled skirting."""
    h=w=512
    y,x=np.ogrid[:h,:w]
    # Rows increase downwards. Row zero represents the floor (modulo 256 HU).
    above=(h-y)*.5
    patina=_patina(rng)
    paint=np.where((above>76)[...,None],(200,197,178),(130,151,143)).astype('float32')
    pixels=paint+patina[...,None]
    raw=(np.array([148,139,121])+patina[...,None]*1.9)
    chips=(_fractal(rng,w,h,17,17)*.67+_fractal(rng,w,h,55,48)*.37+
           _fractal(rng,w,h,150,150)*.19+rng.normal(0,.06,(h,w)))
    chips+=np.exp(-above/28)*.22+np.exp(-abs(above-76)/4)*.075
    damage=np.clip((chips-.445)*14,0,1)
    pixels+=((raw-pixels)*damage[...,None])
    pixels+=((np.roll(damage,2,axis=0)-damage)*27)[...,None]
    stain=_fractal(rng,w,h,55,4)+_fractal(rng,w,h,136,17)*.35
    basin=(.35+stain)*np.exp(-above/17)*39
    pixels-=basin[...,None]*[.72,.94,1.26]
    pixels-=np.exp(-np.abs(above-76)/3)[...,None]*(16,19,15)
    pixels-=np.exp(-np.abs(above-8)/6)[...,None]*(19,21,22)
    pixels[-16:,:,:]=np.array([75,80,77])+patina[-16:,:,None]
    pixels[-16:-14,:,:]+=47
    pixels[-3:,:,:]-=19
    im=_rgb(pixels)
    d=ImageDraw.Draw(im,'RGBA')
    for col in range(0,w,64):
        d.line((col,h-16,col,h),fill=(36,35,29,151),width=2)
    # A few bracket holes, scrapes from desks, diagonal hairline cracks and
    # the pale residue left when notices have been removed.
    r=random.Random(191)
    for _ in range(22):
        u,v=r.randrange(40,467),r.randrange(186,482)
        length=r.randint(3,34)
        d.line((u,v,u+length,v+r.randint(-4,3)),(53,45,32,r.randint(20,76)),r.randint(1,3))
    for u,v in ((65,204),(343,289)):
        for _ in range(2):
            d.ellipse((u-2,v-2,u+3,v+3),(230,219,192,132))
            d.ellipse((u,v,u+2,v+2),(34,32,28,177))
            u+=41
    x,y=365,158
    for _ in range(22):
        a,b=x+r.randrange(-3,6),y+r.randrange(2,7)
        d.line((x,y,a,b),(71,64,52,r.randrange(56,112)))
        d.line((x-1,y,a-1,b),(244,235,194,73))
        x,y=a,b
    for u,v in ((81,231),(128,229),(117,281)):
        d.rectangle((u,v,u+19,v+6), (243,224,176,49))
    return np.asarray(im)


def _steel(rng, pale):
    # Cloudy baked enamel and brushed aluminium. There is no baked black
    # stripe, since even a tiny section of a railing can sample any texel.
    w=h=512
    patina=_patina(rng)
    wash=_fractal(rng,w,h,80,7)*8+_fractal(rng,w,h,13,4)*10
    ticks=rng.normal(0,2,(1,w)) if pale else rng.normal(0,1.2,(h,1))
    base=(174,176,168) if pale else (102,115,119)
    pix=np.array(base)+(patina*.74+ticks+wash)[...,None]
    oxide=_fractal(rng,w,h,18,22)*.51+_fractal(rng,w,h,68,66)*.36
    oxide+=rng.normal(0,.043,(h,w))
    pix+=(np.clip(oxide-.29,0,.16)*6.25)[...,None]*(7,-26,-44)
    im=_rgb(pix)
    d=ImageDraw.Draw(im,'RGBA')
    r=random.Random(1801+pale)
    for _ in range(280):
        x,y=r.randrange(w),r.randrange(h)
        a=x+r.randrange(-8,17)
        b=y+r.randrange(0,6)
        d.line((x,y,a,b),(28,25,18,r.randrange(18,85)))
        d.line((x,y+1,a,b+1),(226,225,216,r.randrange(41,107)))
    return im


def _painted_trim(sheet,rail=False):
    """Folded steel with recessed bolts for door heads and stair parapets."""
    w,h=(768,128) if rail else (512,208)
    im=sheet.resize((w,h),Image.Resampling.BICUBIC)
    d=ImageDraw.Draw(im,"RGBA")
    r=random.Random(914+rail)
    # Raised top return and a recessed lower channel.
    for y,c in [(0,"#535d5c"),(2,"#b8beb1"),(8,"#a7aca5"),(10,"#474b47"),
                (h-22,"#8f9894"),(h-20,"#4a514e"),(h-18,"#36423f"),(h-14,"#979d93"),
                (h-11,"#858e86"),(h-8,"#626964"),(h-3,"#3c4745")]:
        d.line((0,y,w,y),c,3)
    for x in ([19,w//2,w-20] if rail else [19,w-20]):
        if rail:
            d.line((x,12,x,h-23),"#364445",2)
            d.line((x+2,12,x+2,h-23),"#939c95",2)
        for y in (25,h-37):
            for _ in range(16):
                u=x+r.randint(-4,4)
                d.line((u,y,u+2,min(h-22,y+r.randint(8,59))),(78,40,17,r.randint(10,35)),1)
            d.ellipse((x-5,y-4,x+6,y+7),"#435050")
            d.ellipse((x-4,y-4,x+4,y+4),"#c6c4b8")
            d.line((x-2,y+2,x+2,y-2),"#444d4a",2)
    for _ in range(680):
        x=r.randrange(w)
        y=r.choice([r.randint(2,13),r.randint(h-23,h-5),r.randrange(h)])
        d.line((x,y,x+r.randint(1,8),y+r.randint(-1,1)),r.choice([(65,47,28,94),(196,202,193,129)]),1)
    return im.resize((512,128 if rail else 256),Image.Resampling.LANCZOS)


def _light():
    """Recessed luminaire, fitted to the visible underside of the diffuser."""
    im=Image.new("RGB",(768,128),"#545d5c")
    d=ImageDraw.Draw(im,'RGBA')
    d.rectangle((3,4,764,123),fill="#acafa2",outline="#d8d8c8",width=2)
    d.rectangle((12,10,755,117),fill="#303c3b",outline="#6b7371",width=3)
    for i,y in enumerate([39,88]):
        for offset in range(-23,24):
            bright=math.exp(-abs(offset/15)**3)
            c=tuple(round(88+q*bright) for q in ((150,158,147) if i else (142,153,137)))
            d.line((23,y+offset,744,y+offset),c)
        for x in (22,722):
            d.rectangle((x,y-15,x+23,y+15),"#b3b4a7",outline="#797d74",width=2)
        for x in range(26,740,4):
            d.line((x,y-19,x,y+19),(93,102,91,22))
    for x in range(64,730,64):
        d.line((x-3,11,x-3,116),(242,239,225,175),3)
        d.line((x,11,x,116),(43,55,49,122),5)
    for x in [8,759]:
        for y in [8,119]:
            d.ellipse((x-2,y-2,x+2,y+2),"#42423f")
    return im.resize((512,128),Image.Resampling.LANCZOS)


def _ceiling(rng):
    im=_rgb(np.array([177,180,171])+_patina(rng)[...,None]*.78)
    r=random.Random(9190)
    d=ImageDraw.Draw(im,'RGBA')
    for j in range(4):
        for i in range(4):
            x,y=128*i,128*j
            d.rectangle((x,y,x+127,y+127),(104,90,68,r.randrange(0,33)))
            for _ in range(236):
                u,v=x+r.randrange(6,120),y+r.randrange(6,120)
                d.line((u,v,u+r.randrange(1,4),v+1),(56,65,62,r.randrange(24,65)))
            d.rectangle((x,y,x+127,y+127),outline="#858884",width=2)
            d.line((x+1,y+126,x+1,y+1,x+126,y+1),"#d3d4c6",2)
    for y in [108,113,118]:
        d.line((277,y,358,y-2),(82,72,48,94),1)
    return im


def _fabric(seed,palette,body=False):
    """Overlapping shallow folds and stitched borders on a quilt or pillow."""
    w,h=(512,192) if body else (256,256)
    rng=np.random.default_rng(seed)
    y,x=np.mgrid[:h,:w]
    u,v=x/w,y/h
    luminance=_fractal(rng,w,h,7,7)*17+_fractal(rng,w,h,26,26)*6
    luminance+=rng.normal(0,4,(h,w))
    for _ in range(23):
        x0,y0=rng.uniform(-.1,1.1,2)
        theta=rng.uniform(0,math.pi)
        dx=(u-x0)*math.cos(theta)+(v-y0)*math.sin(theta)
        dy=(v-y0)*math.cos(theta)-(u-x0)*math.sin(theta)
        r=rng.uniform(.012,.045)
        luminance+=np.sin(1.6*dy/r)*np.exp(-(dy/r)**2-(dx/.24)**2)*rng.uniform(21,47)
    border=np.minimum(np.minimum(v,1-v),np.minimum(u,1-u))
    luminance-=np.exp(-border/.063)*42
    luminance+=np.exp(-((border-.024)/.009)**2)*19
    luminance-=np.exp(-((border-.036)/.006)**2)*37
    if not body and seed%2==0:
        a=(u+_fractal(rng,w,h,4,4)*.04)*6
        b=(v+_fractal(rng,w,h,4,4)*.04)*6
        for axis in (a,b):
            luminance+=(np.mod(axis,1)<.17)*22-(np.mod(axis,1)<.07)*12
    elif not body:
        t=(v+.012*np.cos(u*6))*9
        luminance+=np.where(abs(np.mod(t,1)-.5)<.11,24,0)
    return _rgb(np.array(palette)+luminance[...,None]).resize((512,256) if body else (256,256),Image.Resampling.LANCZOS)


def make():
    rng=np.random.default_rng(478)
    tube=_light()
    steel=_steel(rng,False)
    textures={"iron":steel,"silver":_steel(rng,True),
              "iron__lintel":_painted_trim(steel),"iron__rail":_painted_trim(steel,True),
              "ceiling":_ceiling(rng),"tube":tube,"tube__v":tube.transpose(Image.Transpose.ROTATE_90),
              "sheet":_fabric(20,(188,182,159),True),"pillow":_fabric(27,(200,200,183),True),
              "quilt":_fabric(34,(74,98,115)),"quilt__2":_fabric(37,(108,128,112))}
    paint=_wall(rng)
    for i,z in enumerate(FLOORS,1):
        # The index is negative because increasing world Z moves up the image.
        data=np.roll(paint,(-2*z,73*i),axis=(0,1))
        textures["inside" if i==1 else "inside__"+str(i)]=Image.fromarray(data)
    textures["inside__full"]=_rgb(np.array([185,184,167])+_patina(rng)[...,None])
    return textures

