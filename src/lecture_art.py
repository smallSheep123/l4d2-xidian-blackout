"""Cutout materials for the Xidian lecture halls.

One seat occupies 22 by 40 Hammer units and a two-place front panel 46 by 30.
All shapes are drawn at twelve samples per HU before packing into square VTFs.
Only the final silhouettes carry alpha. The wood tabletop is a separate solid.
"""
from math import hypot
import random
import numpy as np
from PIL import Image, ImageDraw

PALETTES = {
    "ivory": (189, 176, 148),
    "blue": (62, 86, 144),
    "green": (52, 100, 96),
    "red": (138, 66, 58),
}


def rgb(v):
    return tuple(int(max(0, min(255, a))) for a in v)


def shift(color, light):
    return rgb(v+light for v in color)


class Panel:
    def __init__(self, w, h, seed):
        self.w, self.h = w, h
        self.im = Image.new("RGBA", (w, h))
        self.d = ImageDraw.Draw(self.im)
        self.rng = random.Random(seed)
        self.gen = np.random.default_rng(seed)
        self.y, self.x = np.indices((h, w), dtype=np.float32)

    def noise(self, nx, ny):
        raw = self.gen.normal(size=(ny, nx)).astype("float32")
        return np.asarray(Image.fromarray(raw).resize((self.w, self.h), Image.Resampling.BICUBIC))

    def fill(self, field, mask):
        tile = Image.fromarray(np.clip(field, 0, 255).astype("uint8"))
        self.im.paste(tile, mask=Image.fromarray(mask))

    def bolt(self, x, y, r=5):
        d = self.d
        for size, offset, tone in [(r+2,1,44),(r,0,123),(r-1,-1,197),(r-2,0,106)]:
            d.ellipse((x-size, y+offset-size, x+size, y+offset+size), (tone,tone+2,tone-4))
        d.line((x-r//2,y+1,x+r//2,y-1), (46,45,39), 2)

    def tube(self, a, b, size, tone):
        """Folded steel with a seam, reflected light and chipped phosphate finish."""
        x, y = a
        dx, dy = b[0]-x, b[1]-y
        length = hypot(dx,dy)
        u, v = dy/length, -dx/length
        d = self.d
        for o1, o2, light in [(-.5,.5,-59),(-.43,.4,3),(-.36,-.2,44),
                               (.17,.42,-23),(.33,.4,-10)]:
            l, r = size*o1, size*o2
            d.polygon([(x+u*l,y+v*l),(x+dx+u*l,y+dy+v*l),
                       (x+dx+u*r,y+dy+v*r),(x+u*r,y+v*r)], shift(tone,light))
        rng = self.rng
        for _ in range(int(length*.16)):
            k = rng.random()
            o = size*rng.uniform(-.41,.39)
            p, q = x+dx*k+u*o, y+dy*k+v*o
            f = rng.uniform(.6,8)/length
            d.line((p,q,p+dx*f,q+dy*f), rng.choice([(98,67,40),(76,74,65),(190,182,157)]),
                   rng.choice([1,1,2,3]))

    def foot(self, x, tone):
        d, h = self.d, self.h-1
        d.rounded_rectangle((x-29,h-12,x+29,h),radius=4,fill=(46,46,41))
        d.polygon([(x-27,h-6),(x-19,h-17),(x+18,h-17),(x+27,h-6)],shift(tone,-27))
        d.line((x-27,h-6,x+27,h-6),shift(tone,24),2)
        for k in (-1,1):
            self.bolt(x+18*k, h-9, 3)

    def finish(self):
        # Grain, water streaks, oxidised speckling and a broad falloff towards the floor.
        y = self.y/self.h
        field = np.asarray(self.im, dtype=np.float32)
        grain = self.noise(self.w,self.h)*4 + self.noise(83,61)*3.6
        value = grain + self.noise(11,10)*3 - y**4*19
        dirt = np.clip(self.noise(39,14)+self.noise(163,21)*.46+grain/17-.96, 0, 2)
        dirt *= (.15+y**3*.85)
        field[:,:,0:3] += value[:,:,None] - dirt[:,:,None]*[23,30,33]
        im = Image.fromarray(np.uint8(np.clip(field,0,255))).resize((512,512),Image.Resampling.LANCZOS)
        im.putalpha(im.getchannel("A").point(lambda a: 255 if a >= 128 else 0))
        return im


def upholstery(p, tone, high, bottom=False):
    """Padded crown, rolled edge, pressed-in seam, woven cloth and uneven fading."""
    x, y = p.x-132, p.y
    if bottom:
        # The top of the seat is foreshortened by the front elevation.
        top = 240 + 7*(x/114)**2
        low = 292 - 3*(x/114)**2
        width = 110 + np.clip((y-248)*.14,-2,4)
        radius = 13
    elif high:
        top = 8 + 5*(x/114)**2
        low = 237 - 5*(x/114)**2
        width = 113 - 7*(y/230)**2
        radius = 18
    else:
        top = 54 + 64*(1-np.sqrt(np.maximum(0,1-(x/113)**2)))
        low = 228 - 15*(x/108)**2
        width = 112-12*(y/228)**3
        radius = 23
    a, b = np.abs(x)-width+radius, np.maximum(top-y,y-low)+radius
    edge = radius - np.hypot(np.maximum(a,0),np.maximum(b,0))-np.minimum(0,np.maximum(a,b))
    bevel = np.clip(edge/(14 if bottom else 21),0,1)
    dy, dx = np.gradient(bevel)
    light = 14 + (dy*.84+dx*.46)*500 - 39*(1-bevel)**2
    light -= 14*(x/114)**2 + 12*(np.maximum(0,y-148)/95)**2
    if bottom:
        light += np.clip((282-y)*1.3,-18,40)-10
        light -= 21*np.exp(-((y-top-4)/6)**2)
        light += 15*np.exp(-((y-top-20)/4)**2)
    else:
        light += np.sin(x/80+y/120)*5 - 20*np.exp(-((y-low)/12)**2)
        if high:
            light -= 15*np.exp(-((np.abs(x)-88)/5)**2)
            light -= 8*np.exp(-((y-192)/25)**2)
    # Piping and broken stitches remain visible at normal mip levels.
    seam = 7 if bottom else 10
    light -= 25*np.exp(-((edge-seam)/1.65)**2)
    light += 15*np.exp(-((edge-seam-2.8)/1.35)**2)
    light += ((np.abs(edge-seam)<.9) & ((x+y*1.07)%7<3))*25
    light += (np.sin(x*2.45+y*.28)+np.cos(y*2.16-x*.27))*5.5
    light += p.noise(124,175)*4 + p.noise(7,11)*6
    wear = np.clip(p.noise(17,26)*.86 + p.noise(84,111)*.52 + .7*(y/290)-1.4,0,2)
    scuff = np.clip(1-edge/20,0,1)*np.maximum(0,p.noise(79,92))
    color = np.array(tone) + light[:,:,None] - wear[:,:,None]*[22,26,25]
    color += scuff[:,:,None]*[34,30,21]
    p.fill(color, edge>=0)


def seat(kind, seed):
    p = Panel(264,480,seed)
    d, rng = p.d,p.rng
    high = kind == "ivory"
    tone = PALETTES[kind]
    metal = (156,161,157) if high else (125,137,132)
    # Chair sides, inclined lower frame and the floor anchors.
    for side in (-1,1):
        x = 132+side*104
        v = 132+side*88
        p.foot(v, metal)
        p.tube((x,184),(x,314),20,metal)
        p.tube((x,305),(v,355),22,metal)
        p.tube((v,353),(v,464),21,metal)
        p.tube((v,347),(v,358),22,shift(metal,-20))
        p.bolt(x,319)
        p.tube((v,445),(v,467),23,shift(metal,-33))
    p.tube((26,304),(238,304),19,shift(metal,-36))
    p.tube((26,286),(238,286),15,metal)
    p.tube((28,214),(236,214),17,shift(metal,-31))
    upholstery(p,tone,high)
    upholstery(p,tone,high,True)
    for side in (-1,1):
        x = 132+side*117
        p.tube((x,221),(x,294),13,metal)
        d.rounded_rectangle((x-10,213,x+10,233),5,shift(metal,-20),outline=shift(metal,-65),width=2)
        d.line((x-6,216,x+6,216),shift(metal,51),2)
        d.ellipse((x-11,275,x+11,297),shift(metal,-24),outline=shift(metal,-69),width=2)
        p.bolt(x,286,6)
    # Local cloth damage follows the exposed edges, without uniform black scars.
    for _ in range(13):
        x = rng.choice((rng.randint(35,57),rng.randint(196,223)))
        y = rng.randint(106,197)
        length = rng.randint(2,14)
        d.line((x,y,x+4,y+length),shift(tone,-43),2)
        d.line((x-1,y,x+2,y+length),shift(tone,36),1)
    for _ in range(65):
        x,y = rng.randint(34,229),rng.randint(267,282)
        d.line((x,y,x+rng.randint(1,7),y-1),shift(tone,rng.randint(-32,32)),1)
    return p.finish()


def desk(ivory):
    p = Panel(552,360,839 if ivory else 673)
    d, rng = p.d,p.rng
    tone = (197,196,177) if ivory else (171,135,89)
    metal = (159,167,165) if ivory else (129,136,134)
    for s in (-1,1):
        x = 276+s*242
        f = x-(10*s if ivory else 0)
        p.foot(f,metal)
        p.tube((x,3),(f,348),26,metal)
        p.tube((f,320),(f,346),28,shift(metal,-27))
        p.tube((x,188),(x-s*40,121),12,shift(metal,-20))
        p.tube((x-29,10),(x+29,10),17,metal)
    p.tube((35,128),(517,128),14,shift(metal,-37))
    p.tube((9,15),(543,15),20,shift(metal,-27))
    # Pressed pale metal panel versus a veneered skirt with exposed grain.
    x,y = p.x,p.y
    left = 39 if ivory else 45
    bottom = 186 if ivory else 144
    inset = np.maximum(y-30,0)*.042 if ivory else 0
    mask = (x>=left+inset)&(x<=551-left-inset)&(y>=14)&(y<=bottom)
    base = p.noise(6,7)*4 + 13*np.sin(x/151+1.2) - 14*y/bottom
    base -= 49*np.exp(-np.maximum(y-16,0)/18)
    if not ivory:
        wave = np.sin(x/105+y/71)*4+np.cos(x/49)*.55
        base += p.noise(10,172)*6 + np.sin(y*1.48+wave)*4 + np.sin(y*.52+wave)*3
    else:
        base -= np.exp(-((x-275)/6)**2)*18
    dirt = np.maximum(0,p.noise(24,16)+p.noise(82,110)*.4-1.37)
    field = np.array(tone)+base[:,:,None]-dirt[:,:,None]*[13,19,21]
    p.fill(field,mask)
    if ivory:
        p.tube((275,17),(275,bottom),11,metal)
    for f in (left,551-left):
        s = 1 if f < 276 else -1
        p.tube((f,10),(f+(7*s if ivory else 0),bottom+2),13,metal)
        for y in (32,bottom-17):
            p.bolt(f+s*15,y,5)
    p.tube((left,bottom),(551-left,bottom),10,metal if ivory else (104,77,54))
    p.tube((2,8),(549,8),16,shift(metal,-16) if ivory else (124,90,53))
    for i in range(96):
        x,y = rng.randint(56,477),rng.randint(bottom-33,bottom-6)
        d.line((x,y,x+rng.randint(2,14),y+rng.uniform(-3,1)),shift(tone,rng.randint(-72,14)),rng.choice((1,1,2)))
    for i in range(9):
        x,y = rng.randint(63,450),rng.randint(43,bottom-38)
        depth = rng.randrange(6,34)
        d.line((x,y,x+depth,y+2),shift(tone,-52),1)
        d.line((x,y+1,x+depth,y+3),shift(tone,21),1)
    return p.finish()


def materials():
    result = {"scare_seat_"+k: seat(k,531+i*42) for i,k in enumerate(PALETTES)}
    result.update(scare_desk_ivory=desk(True),scare_desk_oak=desk(False))
    return result
