"""Ground-level architectural panels along the south service street.

All panels are new local drawings. No business names, adverts, building
numbers or room assignments are inferred from the campus massing model.
"""
from random import Random
from PIL import Image, ImageDraw
from materials import canvas, age

# Fitted by xdu.uv.project using the edge tangent, also on oblique walls.
PANELS={'rs_slats':175,'rs_slats_old':175,'rs_display':171,'rs_lobby':123,
        'rs_hall':333,'rs_glass':115,'rs_kitchen':176,'scare_rs_window':171}


def _metal():
    rng=Random(3219)
    for i,name in enumerate(('rs_slats','rs_slats_old')):
        im,d=canvas('#756b5d' if i else '#777e7a',512,256)
        base=(125,116,105) if i else (121,131,129)
        for y in range(0,245,8):
            k=rng.randrange(-6,6)-max(0,19-y)-max(0,y-212)//2
            for j,delta in enumerate((-43,-22,13,8,6,2,-4,-13)):
                d.line((0,y+j,511,y+j),tuple(v+delta+k for v in base))
        # Worn galvanised guides, two pulls, and a folded toe rail.
        d.rectangle((0,239,511,255),'#434847')
        d.rectangle((0,240,511,249),'#81837b')
        d.line((0,240,511,240),'#bdc0af')
        for x in (0,494):
            d.rectangle((x,0,x+17,255),'#323332')
            d.rectangle((x+3,0,x+13,255),'#827e74')
            d.line((x+3,0,x+3,255),'#b0acab',2)
            for y in range(9,250,46):
                d.ellipse((x+6,y,x+9,y+3),'#353734')
        for x in (89,385):
            d.rounded_rectangle((x,188,x+39,201),4,'#303331','#a7a494',2)
            d.line((x+4,195,x+35,195),'#85867e',4)
            d.line((x+6,193,x+33,193),'#cac3ae')
        for _ in range(130 if i else 56):
            x=rng.randrange(20,490)
            y=int(231*(1-rng.random()**3))
            c=rng.choice(('#6a5644','#674d3c','#534640','#97866e'))
            d.line((x,y,min(491,x+rng.randint(1,10)),y),c,rng.randint(1,3))
            if rng.random()<.35:
                d.line((x+1,y,x+2,min(y+rng.randrange(4,20),249)),'#766353')
        yield name,age(im,.83)


def _frame(d,r,pale=False):
    l,t,u,b=r
    d.rectangle(r,None,'#1c2728',9)
    d.rectangle((l+2,t+2,u-2,b-2),None,'#b3aea2' if pale else '#777068',5)
    d.line((l+3,b-3,l+3,t+3,u-3,t+3),'#ded9c8' if pale else '#a79a86',2)
    d.line((l+5,b-5,u-5,b-5,u-5,t+4),'#5b5954',2)


def _windows():
    rng=Random(184)
    for key in ('rs_display','rs_lobby','rs_hall','scare_rs_window'):
        cut=key.startswith('scare_')
        home=key=='rs_lobby'
        hall=key=='rs_hall'
        W=1024 if hall else 512
        H=512 if hall or home else 256
        im=Image.new('RGBA' if cut else 'RGB',(W,H),(0,0,0,0) if cut else '#18232a')
        d=ImageDraw.Draw(im)
        n=6 if hall else 2 if home else 4
        for j in range(n):
            l=j*W//n
            r=(j+1)*W//n-1
            h=87 if hall or home else 47
            for a,b in ((0,h),(h+1,H-1)):
                if not cut:
                    warm=not hall and rng.random()<.18
                    k=rng.randrange(-10,12)
                    c=(78,75,59) if warm else (38,53,60)
                    for y in range(a,b+1):
                        light=round(14*(1-(y-a)/(b-a)))
                        d.line((l,y,r,y),tuple(u+k+light for u in c))
                    # Oblique reflections break behind the metal mullions.
                    d.polygon([(l+6,a+10),(l+21,a+8),(r-6,a+(b-a)*.56),
                               (r-6,a+(b-a)*.72)],tuple(x+k+18 for x in c))
                    if hall:
                        for p in range(l+24,r,25):
                            d.line((p,a+8,p+8,b-8),tuple(x+k+8 for x in c),2)
                    elif not home and a:
                        for y in range(113,230,43):
                            for x in range(l+11,r-19,21):
                                tone=rng.choice(('#414442','#4d4743','#393e3b','#334045'))
                                d.rectangle((x,y-rng.randrange(7,31),x+14,y),tone)
                            d.line((l+8,y+1,r-8,y+1),'#282e31',5)
                _frame(d,(l,a,r,b),not home)
        base=H-(52 if home else 28)
        d.rectangle((0,base,W-1,H-1),'#534e46' if home else '#767976')
        for dy,c in ((0,'#282b29'),(3,'#b1ac9a'),(H-base-5,'#454846')):
            d.line((0,base+dy,W-1,base+dy),c,3)
        y=H*(53 if hall else 58)//100
        d.rectangle((0,y,W-1,y+9),'#b7bdb6' if not hall else '#8c8b77')
        d.line((0,y+14,W-1,y+14),'#b2a98d',2)
        if not hall and not cut:
            for j in (-1,1):
                x=W//2+j*(33 if home else 19)
                d.rounded_rectangle((x-5,y-51,x+6,y+47),4,'#b1aa99','#343636',3)
                d.line((x-1,y-46,x-1,y+40),'#ece4d0',2)
        if home:
            # Wall-mounted intercom/keypad, kick plates and a closer.
            d.rectangle((16,128,56,228),'#292a29','#ada797',4)
            d.ellipse((25,137,47,156),'#13191c','#b29574',2)
            for j in range(3):
                for k in range(4):d.rectangle((23+j*10,174+k*11,29+j*10,180+k*11),'#898c83')
            for x in (40,359):
                d.rectangle((x,106,x+110,122),'#25292b','#837868',3)
                d.line((x+18,120,x+44,144,x+88,125),'#393b3e',6)
        final=im if cut else age(im,.41)
        if hall:
            # Each conference court chord spans two panes, not six.
            yield 'rs_glass',final.crop((0,0,W//3,H)).resize((256,512),Image.Resampling.LANCZOS)
        yield key,final


def _kitchen():
    im,d=canvas('#985849',256,256)
    rng=Random(482)
    for y in range(0,256,8):
        for x in range(-(y//8%2)*16,256,32):
            k=rng.randrange(-12,10)
            d.rectangle((x,y,x+31,y+7),(155+k,83+k,67+k),'#7b4c43')
    d.rectangle((50,53,207,211),'#663d32')
    for i in range(3):
        for j in range(2):
            x=56+i*48
            a,b=(64,112) if not j else (112,196)
            d.rectangle((x,a,x+47,b),rng.choice(('#3a4647','#3b4241','#313d42')),'#a5a292',3)
            d.line((x+4,b-5,x+4,a+4,x+43,a+4),'#171e21',3)
            if not j and (i!=1):
                d.line((x+8,a+6,x+41,a+24),'#606a62',4)
    d.rectangle((43,198,212,206),'#9e9180')
    d.line((43,198,212,198),'#c5b59e',2)
    return age(im,.73)


def paints():
    yield from _metal()
    yield from _windows()
    yield 'rs_kitchen',_kitchen()
