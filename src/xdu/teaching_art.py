"""Original exterior finishes for the teaching district.

Photographs linked in docs/复核教学区.md inform the profiles and colours.
The panels are built in window bays, not sampled from any source picture.
"""
import math
import random
from PIL import Image, ImageDraw
import numpy as np


def _tint(col, n):
    return tuple(max(0, min(255, int(c+n))) for c in col)


def _age(im, seed, weight=1):
    """Rain tracks, short streaks below mortar joints, chips and fine aggregate."""
    rng = np.random.default_rng(seed)
    w,h = im.size
    y,x = np.ogrid[:h,:w]
    d = rng.normal(0,3.5,(h,w))
    for a,b,std in [(32,24,2.6), (98,12,2.0), (w,8,2.2), (196,208,2.4)]:
        plane=Image.fromarray(rng.normal(0,std,(b,a)).astype('float32'))
        d+=np.asarray(plane.resize((w,h),Image.Resampling.BICUBIC))
    d-= 13*np.exp(-(h-y)/39.)
    return Image.fromarray(np.clip(np.asarray(im)+(d*weight)[:,:,None],0,255).astype('uint8'))


def _pane(d,r,x,y,X,Y,cols=3,*,office=False,blue=False,lit=False):
    """Deep window reveal and a shadowed transom with curtains behind the glass."""
    if X-x<13 or Y-y<22:return
    glass=r.choice([(46,60,69),(49,66,76),(39,55,63),(44,62,66),(35,48,53)])
    if blue:glass=_tint((46,76,88),r.randrange(-9,10))
    if lit:glass=(137,118,83)
    d.rectangle((x-3,y-4,X+3,Y+3),'#514842')
    d.polygon([(x-3,y-4),(x+7,y+5),(x+7,Y-5),(x-3,Y+3)],'#67594e')
    d.polygon([(x-3,Y+2),(x+6,Y-5),(X-6,Y-5),(X+3,Y+2)],'#b1a69b')
    d.rectangle((x+3,y+2,X-3,Y-4),'#222b2e')
    x+=6;y+=5;X-=6;Y-=7
    h=Y-y
    split=round(y+h*.27)
    for j in range(cols):
        a=x+round((X-x)*j/cols)
        b=x+round((X-x)*(j+1)/cols)-2
        tone=r.randrange(-11,13)
        for v in range(y,Y):
            m=14-(v-y)*30/h
            if v<y+7:m-=22
            if split+2<=v<=split+7:m-=9
            d.line((a,v,b,v),_tint(glass,tone+m))
        if lit:
            d.line((a+2,split-4,b-3,split-5),'#d4cea4',2)
        if r.random() < (.54 if office else .3) and b-a>7:
            colour=r.choice([(89,100,102),(72,88,93),(98,94,80),(81,92,96)])
            if lit:colour=(163,145,111)
            if r.random()<.4:
                L=r.randint(split+3,Y-1)
                d.rectangle((a,y+2,b,L),colour)
                for v in range(y+4,L,4):
                    d.line((a,v,b,v),_tint(colour,-17))
            else:
                stop=r.randint(a+5,b-1)
                for u in range(a,stop):
                    d.line((u,split+3,u,Y),_tint(colour,11*math.cos(u*1.06)))
        if r.random()<.10 and b-a>10:
            d.polygon([(a,split+3),(b-4,split+3),(b-6,Y-5),(a,Y-1)],'#1b2428')
            d.line((b-4,split+3,b-6,Y-5,a,Y-1),'#818683',2)
        d.line((a-1,y,a-1,Y),'#717674' if office else '#3e494b')
    d.rectangle((x-2,split,X+2,split+2),'#182329')
    d.line((x-1,split-1,X+1,split-1),'#626d6c')
    d.line((x-8,Y+10,X+8,Y+10),'#bbaea2',2)


def _cond(d,r,x,y):
    d.rectangle((x+3,y+6,x+39,y+31),'#414340')
    d.rectangle((x,y,x+36,y+24),r.choice(['#97958b','#b7b2a4','#a0a098']))
    d.ellipse((x+3,y+2,x+23,y+22),'#535956',outline='#c1c2b8')
    for i in (4,7,10):
        d.ellipse((x+13-i,y+12-i,x+13+i,y+12+i),outline='#888981')
    d.rectangle((x+26,y+4,x+32,y+8),'#4a595e')
    d.line((x+36,y+7,x+41,y+8,x+41,y+33,x+48,y+36),'#5a544a',2)


def _wall(profile,seed,upper=False):
    # Each fit panel represents roughly twenty metres. Slightly different bays
    # and levels break up repeats without desynchronising floor heights.
    r=random.Random(seed)
    col,n,cols={
        'ochre':((172,126,94),5,5),
        'sand':((180,149,116),5,5),
        'studio':((179,173,158),5,3),
        'labs':((175,143,109),5,5),
        'research':((164,133,105),7,5),
        'office':((165,134,102),7,6),
        'annex':((177,157,130),3,3),
        'archive':((176,168,150),4,4),
        'xy':((157,107,79),5,5),
        'workshop':((162,116,99),4,6),
    }[profile]
    if upper:n-=1
    w=h=1024
    im=Image.new('RGB',(w,h),col)
    d=ImageDraw.Draw(im)
    brick=profile in ('ochre','sand','labs','research','xy','workshop')
    for j in range(0,h,6 if brick else 32):
        step=20 if brick else 63
        for i in range(-step*(j//6%2)//2,w,step):
            d.rectangle((i,j,i+step-1,j+(5 if brick else 31)),_tint(col,r.uniform(-5,5)))
            d.line((i,j,i+step,j),_tint(col,-12 if brick else -24))
            if not brick:d.line((i,j,i,j+32),_tint(col,-17))
    for k in range(n):
        top=round(k*h/n)
        bottom=round((k+1)*h/n)
        sh=bottom-top
        y=top+round(sh*.163)
        Y=top+round(sh*.711)
        if k==0:
            d.rectangle((0,0,w,12),'#8a877d')
        if k==n-1 and not upper:
            d.rectangle((0,bottom-24,w,h),'#595d59')
            d.rectangle((0,bottom-28,w,bottom-24),'#918e82')
        for j in range(cols):
            left=round(j*w/cols)
            right=round((j+1)*w/cols)
            a,b=left+29,right-29
            lit=r.random()<.044
            if profile=='annex':
                _pane(d,r,left+14,top+48,right-16,bottom-73,5,blue=True,lit=lit)
                d.rectangle((left+16,bottom-69,right-17,bottom-62),'#695b4c')
                d.rectangle((left+16,bottom-61,right-17,bottom-50),'#bdaf92')
                d.line((left+2,top,left+2,bottom),'#655f55',3)
            elif profile=='archive':
                d.rectangle((left,y+17,right,Y-11),'#323d40')
                _pane(d,r,left+3,y+21,right-3,Y-14,6,blue=True,lit=lit)
                d.rectangle((left,Y-10,right,Y-4),'#999b92')
                for q in (left+46,left+189):d.line((q,Y-2,q,bottom),_tint(col,-18))
            elif profile in ('office','research'):
                _pane(d,r,left+12,top+9,right-12,bottom-21,4,office=True,blue=True,lit=lit)
                d.rectangle((left,bottom-12,right,bottom-3),'#775e4f')
                d.rectangle((left,bottom-3,right,bottom),'#433b35')
                if profile=='office':
                    d.rectangle((left,top,left+10,bottom),'#c7ac80')
                    d.rectangle((left+11,top,left+16,bottom),'#665848')
            elif profile=='studio':
                _pane(d,r,left+15,top+24,right-15,bottom-37,6,office=True,lit=lit)
                d.rectangle((left,top+6,right,top+13),'#a7a397')
                d.rectangle((left,top+14,right,top+19),'#655f57')
                if j in (0,2):d.rectangle((left+2,top,left+9,bottom),'#c9c3af')
            elif profile=='workshop':
                d.rectangle((left+34,top+16,right-34,bottom-37),'#554541')
                _pane(d,r,left+45,top+32,right-45,bottom-46,2,blue=True)
                d.rectangle((left,top,left+9,bottom),'#ac8976')
            else:
                if profile=='xy' and j in (1,3):
                    _pane(d,r,left+21,top+10,right-21,bottom-13,4,blue=True,lit=lit)
                else:
                    gap=4 if profile=='labs' else 7
                    for x,X in ((a,(a+b)//2-gap),((a+b)//2+gap,b)):
                        _pane(d,r,x,y,X,Y,2,office=k==n-1,lit=lit)
                    if profile in ('labs','ochre'):
                        d.rectangle((a-9,y-12,b+8,y-6),'#7d5e4d')
                        d.rectangle((a-8,y-6,b+8,y-4),'#4d4236')
                        d.rectangle((b+6,y-6,b+12,Y+1),'#755044')
                    if r.random()<.18 and k<n-1:
                        _cond(d,r,a+12,Y+10)
                for u in [a+2,b-6]:
                    for _ in range(5):
                        q=r.randrange(u-4,u+8)
                        d.line((q,Y+4,q,Y+r.randint(12,39)),_tint(col,-r.randint(7,23)))
        if k<n-1 and profile not in ('research','office'):
            d.line((0,bottom-3,w,bottom-3),_tint(col,14),2)
            d.line((0,bottom,w,bottom),_tint(col,-27),2)
    return _age(im,seed)


def _glass(seed,clock=False):
    r=random.Random(seed)
    im=Image.new('RGB',(512,1024),'#334b50')
    d=ImageDraw.Draw(im)
    for j in range(4):
        top=j*256
        for i in range(4):
            x=i*128
            col=_tint((111,132,122) if clock else (54,80,89),r.randint(-8,12))
            for u in range(128):
                d.line((x+u,top,x+u,top+255),_tint(col,12*math.cos(u*.014)))
            d.rectangle((x,top,x+5,top+255),'#1e2d36')
            d.line((x+6,top,x+6,top+255),'#878c87',2)
            d.rectangle((x,top,x+128,top+6),'#202a2d')
            d.line((x+5,top+249,x+128,top+249),'#7f8b87',3)
            if not clock or i>=2:
                d.rectangle((x,top+167,x+128,top+172),'#243237')
            if clock and i==3:
                d.rectangle((x+13,top+6,x+100,top+243),'#596c70')
                for k in range(12,236,12):
                    d.line((x+14,top+k,x+100,top+k),'#34464a',3)
            elif clock and i==2:
                d.rectangle((x+31,top+6,x+46,top+239),'#536568')
    return _age(im,seed,.74)


def _louvre(seed,warm=False):
    im=Image.new('RGB',(512,512),'#313d42')
    d=ImageDraw.Draw(im)
    for j in range(0,512,18):
        for k,col in enumerate(('#acb0aa','#989c99','#939995','#868986','#646e72','#58646a')):
            d.line((0,j+2*k,512,j+2*k),col,2)
        d.line((0,j+12,512,j+12),'#242b2c',2)
    for i in range(0,512,128):
        d.rectangle((i,0,i+5,511),'#777b76')
        d.line((i,0,i,511),'#c0bfb7',2)
    if warm:
        rgb=np.asarray(im).astype('float32')*[.99,.70,.53]
        im=Image.fromarray(rgb.astype('uint8'))
    return _age(im,seed)


def _screen():
    """Perforated aluminium cassettes over D's lecture halls."""
    im=Image.new('RGB',(512,512),'#abaeaa')
    d=ImageDraw.Draw(im)
    for j in range(4):
        x=128*j
        for k in range(2):
            a,b=x+1,k*256+1
            colour=_tint((161,165,162),[2,-5,4,-4][(j+k)%4])
            d.rectangle((a,b,a+125,b+253),colour)
            for y in range(b+5,b+251,5):
                for u in range(a+5,a+124,6):
                    d.rectangle((u,y,u+1,y+1),'#7d8786')
            d.line((a,b,a+125,b),'#5b6769',2)
            d.line((a,b,a,b+253),'#6c7677',2)
            d.line((a+2,b+2,a+2,b+253),'#c5cac8')
    return _age(im,1122,.81)


def _clock():
    im=Image.new('RGB',(512,512),'#11171e')
    d=ImageDraw.Draw(im)
    def p(hr,L):
        a=hr*math.tau/12
        return 256+L*math.sin(a),256-L*math.cos(a)
    for hr in range(12):
        d.line((*p(hr,158),*p(hr,222)),'#dfdfcf',12)
    d.line((*p(7,106),*p(1,145)),'#e5e3d9',12)
    d.ellipse((246,246,266,266),'#abaea6')
    return _age(im,1804,.45)


def _front(seed,warm=2):
    r=random.Random(seed)
    im=Image.new('RGB',(1024,256),'#958e7b')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,1024,30),'#3c4849')
    d.rectangle((0,225,1024,256),'#636660')
    for j in range(4):
        x=256*j
        _pane(d,r,x+8,30,x+246,216,4,office=True,lit=j==warm)
        d.line((x+1,0,x+1,252),'#b4ad9a',9)
        d.line((x+7,0,x+7,252),'#585c55',4)
    return _age(im,seed)


def _utility(radiator):
    """Painted radiator fins or the suspended ceiling at the west E entrance."""
    if radiator:
        im=Image.new('RGB',(512,128),'#525453')
        d=ImageDraw.Draw(im)
        for x in range(0,512,16):
            d.rounded_rectangle((x,2,x+14,126),6,'#8c8c85')
            d.rounded_rectangle((x+1,3,x+11,124),4,'#adafa6')
            d.rounded_rectangle((x+3,5,x+8,119),2,'#c6c5ba')
            d.line((x+11,19,x+11,103),'#898d85',2)
            for y in (12,113):d.line((x+2,y,x+10,y),'#9fa198',2)
        return _age(im,1971,.69)
    im=Image.new('RGB',(512,512),'#525451')
    d=ImageDraw.Draw(im)
    r=random.Random(2017)
    for j in range(0,512,64):
        for i in range(0,512,64):
            ink=_tint((153,153,143),r.uniform(-7,4))
            d.rectangle((i+1,j+1,i+63,j+63),ink)
            d.line((i+1,j+63,i+63,j+63,i+63,j+1),'#c0bdb4')
            if (i,j)==(384,192):
                d.rectangle((i+5,j+5,i+59,j+59),'#555752')
                for dy in range(8,59,4):d.line((i+7,j+dy,i+58,j+dy),'#9a9d96',2)
    return _age(im,942,.52)


def paints():
    for i,kind in enumerate(('ochre','sand','studio','labs','research','office','archive','xy','workshop')):
        if kind in ('archive','xy','labs','workshop'):
            yield 'ed_'+kind,_wall(kind,3167+i*41)
        yield 'ed_'+kind+'_upper',_wall(kind,8671+i*31,True)
    yield 'ed_louvre',_louvre(231)
    yield 'ed_annex_upper',_wall('annex',8152,True)
    yield 'ed_slat',_louvre(374,warm=True)
    yield 'ed_front',_front(231)
    yield 'ed_cold',_front(459,-1)
    yield 'ed_day',_front(161,0)
    yield 'ed_glass',_glass(429)
    yield 'ed_tower',_glass(536,True)
    yield 'ed_clock',_clock()
    yield 'ed_mesh',_screen()
    yield 'ed_rad',_utility(True)
    yield 'ed_tile',_utility(False)
