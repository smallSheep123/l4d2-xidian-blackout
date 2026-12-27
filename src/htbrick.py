"""Haitang graduate residence. Original elevation studies after the handover
photo. Each face is a single eight-storey image, fitted once to its wall."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw


def _face(end):
    w,h=(380 if end else 1088),1024
    rng=random.Random(1807 if end else 1809)
    im=Image.new('RGB',(2*w,2*h))
    d=ImageDraw.Draw(im)
    def rect(l,t,r,b,c):
        d.rectangle((round(l*2),round(t*2),round(r*2)-1,round(b*2)-1),c)
    def stroke(l,t,r,b,c,size=1):
        d.line((2*l,2*t,2*r,2*b),c,max(1,round(size*2)))
    def tone(rgb,k):
        return tuple(max(0,min(255,round(channel*k))) for channel in rgb)
    def fade(l,t,r,b,rgb,lo,hi,across=False):
        n=int((r-l) if across else (b-t))
        for i in range(n):
            color=tone(rgb,lo+(hi-lo)*i/n)
            if across:rect(l+i,t,l+i+1,b,color)
            else:rect(l,t+i,r,t+i+1,color)

    # Small variegated facing bricks laid in running bond. The lower wall
    # repeats the paler, denser bands of the masonry at pavement level.
    rect(0,0,w,h,'#8b7260')
    for y in range(0,h,5):
        for x in range(-7 if y%10 else 0,w,14):
            base=(139,103,80) if y<895 else (154,117,90)
            c=tone(base,rng.uniform(.89,1.09))
            rect(x,y,x+13.5,y+4.5,c)
            stroke(x,y,x+12.5,y,tone(c,1.09),.5)
    rect(0,0,w,3,'#b5afa1')
    rect(0,3,w,5,'#624634')
    for y in range(128,900,128):
        rect(0,y-4,w,y,'#cdc6ad')
        rect(0,y-4,w,y-3,'#d9d5c1')
        rect(0,y,w,y+1,'#6c5440')
    fade(0,1003,w,1024,(104,90,74),1,.55)
    for i in range(0,w,51):stroke(i,1004,i,1023,'#4e4640')

    def panes(l,t,r,b,n,alcove):
        rect(l-2,t-2,r+2,b+2,'#151a1b')
        for j in range(n):
            x=l+round((r-l)*j/n)
            X=l+round((r-l)*(j+1)/n)
            c=rng.choice([(38,47,48),(43,52,56),(39,46,44),(50,56,55)])
            if not alcove:c=tone(c,1.24)
            if rng.random()<.065:c=(125,102,69)
            fade(x,t,X,b,c,1.06,.54)
            if rng.random()<.45:
                side=rng.randrange(1,5)
                for u in range(x+1,X-side):
                    rect(u,t+4,u+1,b-1,tone(c,1.37+.19*math.cos(u*1.5)))
            if j!=0:rect(x-1,t,x+1,b,'#171d1d')
            stroke(x+1,t,x+1,b,'#727775',.5)
        rect(l,t+17,r,t+19,'#151a19')
        stroke(l,t+19,r,t+19,'#7e7e74',.5)
        stroke(l,b,r,b,'#646458',1)

    def stair(l,r):
        rect(l-5,55,r+4,1004,'#694d3b')
        rect(r,55,r+4,1004,'#a57c62')
        rect(l,55,r,1004,'#212526')
        for i in range(8):
            y=i*128
            t=max(y+6,61)
            panes(l+3,t,r-3,y+99,3 if end else 2,False)
            if i!=7:
                fade(l-1,y+101,r+2,y+131,(190,185,168),1.06,.87)
                stroke(l-1,y+101,r+2,y+101,'#dfdbcd',1)
                stroke(l-1,y+131,r+2,y+131,'#49463e',2)
        stroke(l-3,54,r+3,54,'#53392b',4)

    def cloth(x,t):
        a=rng.randrange(7,13)
        b=rng.randrange(15,32)
        cloth=rng.choice([(119,117,98),(86,103,104),(103,70,67),
                          (135,136,127),(42,48,60),(73,72,52)])
        stroke(x,t-6,x-a,t,'#99968a',.6)
        stroke(x,t-6,x+a,t,'#99968a',.6)
        rect(x-a,t,x+a,t+8,tone(cloth,.81))
        for i in range(-a+3,a-2):
            k=.82+.14*math.cos(i*.98)+.09*math.cos(i*.38)
            rect(x+i,t,x+i+1,t+b+(i%3)*.5,tone(cloth,k))
        stroke(x-a+4,t+b-2,x+a-4,t+b-2,tone(cloth,.62),.5)

    def gallery(l,r,i):
        t=i*128
        if i==0:t=25
        b=(i+1)*128
        # Recessed back wall and perspective returns behind the rail.
        fade(l,t,r,b,(82,63,49),.37,1.09)
        d.polygon([(2*l,2*t),(2*l+21,2*t+24),(2*l+21,2*b-22),(2*l,2*b)],'#675043')
        d.polygon([(2*r-2,2*t),(2*r-23,2*t+24),(2*r-23,2*b-22),(2*r-2,2*b)],'#433329')
        fade(l,t,r,t+12,(56,48,43),.52,1.16)
        mid=(l+r)//2
        for side in (-1,1):
            x,X=(l+14,mid-5) if side<0 else (mid+5,r-14)
            panes(x,t+14,X,b-13,3,True)
            if rng.random()<.47:
                u=x+4 if side<0 else X-30
                rect(u-2,b-50,u+26,b-29,'#262622')
                rect(u,b-50,u+26,b-32,'#9a9c90')
                d.ellipse((2*u+2,2*b-97,2*u+31,2*b-68),'#454d4c','#787d76')
                for m in range(5):stroke(u+16,b-47+m*3,u+24,b-47+m*3,'#595b56')
                stroke(u+1,b-31,u+26,b-31,'#5a5042',2)
        if i<7:
            stroke(l+8,t+25,r-8,t+24,'#a09886',.5)
            for j in range(rng.randrange(0,5)):
                cloth(rng.randrange(l+20,r-20),t+31)
            rect(l,b-53,r,b-50,'#222423')
            stroke(l,b-54,r,b-54,'#bbb6a6',1)
            for u in range(l+2,r,6):
                stroke(u+1,b-51,u+1,b-22,'#161b1b',1.6)
                stroke(u,b-51,u,b-22,'#959687',1)
            for u in (l+3,mid,r-4):rect(u,b-53,u+2,b-21,'#706f65')
            if rng.random()<.19:
                # A damp blanket draped over the front rail.
                u=rng.randrange(l+10,r-60)
                c=rng.choice([(111,100,92),(112,127,123),(81,96,116)])
                for dx in range(47):
                    k=.81+.16*math.cos(dx*.44)+.08*math.cos(dx*.12)
                    if dx in (2,5,41,44):k*=.58
                    rect(u+dx,b-55,u+dx+1,b-16+math.sin(dx*.3),tone(c,k))
                stroke(u,b-55,u+46,b-55,tone(c,1.36),1)
            fade(l-2,b-22,r+2,b,(194,190,168),1.02,.84)
            stroke(l-1,b-22,r+1,b-22,'#d5ceba',2)
            for j in range(8):
                u=rng.randrange(l+1,r-1)
                stroke(u,b-20,u,b-rng.randint(4,16),'#928771',.5)
        else:
            for u in range(l+4,r,6):
                stroke(u,t+11,u,b-3,'#202221',1.8)
                stroke(u-1,t+11,u-1,b-3,'#656255',.5)
            for v in (t+24,t+71,t+102):stroke(l,v,r,v,'#161a18',2)

    if end:
        stair(243,302)
        rect(238,923,307,1004,'#322c29')
        panes(242,925,304,1002,2,False)
        rect(261,965,263,978,'#a4a397')
        rect(282,965,284,978,'#a4a397')
        rect(215,913,330,924,'#a5a08f')
        rect(215,922,330,925,'#3d3f3b')
    else:
        for l,r in ((74,225),(276,433),(489,646),(699,850),(893,1009)):
            for i in range(8):gallery(l,r,i)
        for x in (20,452,1031):stair(x,x+32)
    # Broad uneven dampness, lime marks under the ledges and fine grain.
    a=np.array(im.resize((w,h),Image.Resampling.LANCZOS),np.float32)
    noise=np.random.default_rng(8821+w)
    y=np.arange(h,dtype=np.float32)[:,None]
    field=lambda u,v:np.asarray(Image.fromarray(noise.standard_normal((v,u),dtype=np.float32)).resize((w,h),Image.Resampling.BICUBIC))
    shade=.94+field(w//45,18)*.038+field(w//3,8)*.02
    shade-=np.maximum(field(w//4,16),0)*.16*np.exp(-(y%128)/24)
    shade-=.31*np.exp((y-h)/42)
    a*=shade[:,:,None]
    a+=(field(w,h)*3.1)[:,:,None]
    return Image.fromarray(a.clip(0,255).astype('uint8')).resize((512 if end else 1024,1024),Image.Resampling.LANCZOS)


def art():
    return {'ht_end':_face(True),'ht_rows':_face(False)}
