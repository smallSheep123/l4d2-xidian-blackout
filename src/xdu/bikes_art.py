"""Original two-wheeler parts. The common axis is in HU, +u to the front.

The thin, perforated portions are alpha-tested, including the spokes, brake
cables and basket. No photograph, downloaded decal or third-party model.
"""
import math
import random
from PIL import Image,ImageDraw
import numpy as np
from materials import age,canvas

BLACK='#171b1b'
METAL='#9a9c8f'
RUST='#764c38'
COLORS=('#7f988a','#b5893c','#496779','#605549','#8a453b','#5c746f','#9b917f')


def patina(im,seed):
    """Dust, spoke highlights and tyre scuffs without expanding the mask."""
    a=np.asarray(im).copy()
    h,w=a.shape[:2]
    rng=np.random.default_rng(3851+seed)
    grain=rng.normal(0,7,(h,w,1))
    light=np.linspace(7,-12,h)[:,None,None]
    a[:,:,:3]=np.clip(a[:,:,:3]+grain+light,0,255)
    return Image.fromarray(a)


class Drawing:
    def __init__(self,w,h,px=512,py=256):
        self.im=Image.new('RGBA',(px,py),(37,38,35,0))
        self.d=ImageDraw.Draw(self.im)
        self.sx,self.sy=px/w,py/h
        self.mid,self.top=px/2,py

    def p(self,a,b):
        return round(self.mid+a*self.sx),round(self.top-b*self.sy)

    def line(self,col,size,*points):
        self.d.line([self.p(a,b) for a,b in points],col,max(1,round(size*self.sy)),joint='curve')

    def shape(self,col,*points):
        self.d.polygon([self.p(a,b) for a,b in points],col)

    def ring(self,x,z,r,col,width=0):
        obj=(self.p(x-r,z+r),self.p(x+r,z-r))
        if width:self.d.ellipse(obj,outline=col,width=max(1,round(width*self.sy)))
        else:self.d.ellipse(obj,fill=col)

    def pipe(self,col,size,*pts):
        self.line(BLACK,size+.43,*pts)
        self.line(col,size,*pts)
        self.line('#c4b7a0',.15,*[(u,z+.32*size) for u,z in pts])


def wheel(a,x,motor,broken):
    r=9 if motor else 12
    if broken:
        a.ring(x,r,1.5,RUST)
        return
    for i in range(7 if motor else 24):
        t=2*math.pi*i/(7 if motor else 24)
        p=math.cos(t)*(r-1),math.sin(t)*(r-1)
        a.line('#878c86' if i%3 else '#505759',.95 if motor else .19,
               (x+.88*math.sin(t),r-.88*math.cos(t)),(x+p[0],r+p[1]))
    a.ring(x,r,r,BLACK,2.35 if motor else 1.24)
    a.ring(x,r,r-.21,'#58544d',.21)
    a.ring(x,r,r-(2.3 if motor else 1.2),METAL,.43)
    a.ring(x,r,r-(2.8 if motor else 1.7),'#474841',.26)
    a.ring(x,r,3.4 if motor else 1.8,'#464846')
    a.ring(x,r,1.25,METAL)
    a.ring(x,r,.56,BLACK)
    for j in (-1,1):
        a.line('#b48a47',.66,(x+j*r*.53,r+1.8),(x+j*r*.61,r-.52))


def side(i):
    a=Drawing(64,40)
    c=COLORS[i]
    motor=i>=4
    r=9 if motor else 12
    for u in (-19,19):wheel(a,u,motor,i==3 and u==19)
    if motor:
        # Pressed running board, inset pack, head tube and rear fairing.
        a.pipe('#565650',2.6,(-19,9),(-5,8),(10,8),(15,13),(13,29))
        a.shape('#272e2f',(-28,16),(-19,20),(-6,24),(1,19),(3,11),(9,11),(11,22),
                (8,31),(17,31),(20,22),(14,17),(11,6),(-6,6),(-10,14))
        a.shape(c,(-28,19),(-20,24),(-5,23),(1,18),(-2,12),(-9,11),(-12,17),(-25,17))
        a.shape(c,(12,13),(10,30),(15,32),(19,23))
        a.line(METAL,.35,(-22,20),(-10,21),(-5,18))
        a.line('#a49c87',.45,(9,10),(-2,10),(-2,17))
        a.line('#a23426',1.5,(-26,20),(-29,20))
        a.line('#565951',1,(-17,9),(-22,18))
        a.pipe('#696c70',1.4,(19,9),(14,21))
        a.pipe(c,1.6,(10,15),(17,19),(23,18),(26,16))
        a.pipe(BLACK,3.7,(-24,24),(-17,25),(-3,25),(0,23))
        a.line('#837768',.31,(-23,25),(-15,26),(-2,25))
        a.pipe('#696b66',1,(13,29),(12,34),(8,35))
        a.line('#a2a393',1.09,(17,29),(18,32))
        for j in range(6):
            a.line('#2b3434',.29,(-9+j,17),(-8+j,18.5))
        a.line('#757b73',.44,(-5,11),(7,11))
        a.line('#946c45',.47,(-24,18),(-17,19))
        a.line(METAL,.68,(-29,18),(-29,15),(-27,14))
        a.ring(-5,9,1.17,'#aca391')
        a.ring(-5,9,.77,BLACK)
    else:
        # Chain stays, crank, step-through or diamond frame, separate fork.
        a.pipe(c,1,(-19,12),(-5,11),(-10,30),(-19,12))
        a.pipe(c,1.45,(-5,11),(12,27))
        a.pipe(c,.94,(-9,26),(-3,16 if i in (0,1) else 27),(12,28))
        a.pipe('#696965',1.18,(-8,25),(-10,30))
        a.pipe(c,1.3,(19,12),(16,17),(11,31))
        a.pipe(METAL,.89,(12,29),(10,35),(7,36))
        a.pipe(BLACK,1.5,(6,36),(11,36))
        a.line('#262825',.29,(9,36),(14,34),(16,30),(13,28),(-1,25),(-13,21))
        a.shape('#212527',(-15,31),(-14,33),(-10,33),(-5,32),(-5,31),(-12,30))
        a.line('#92877a',.3,(-14,32.8),(-6,32))
        a.ring(-5,11,3.6,'#3a3c3a',.96)
        a.ring(-5,11,2.65,METAL,.44)
        a.line('#413736',.6,(-5,14.2),(-19,13.6),(-20,11),(-5,7.5))
        a.pipe(METAL,1,(-5,11),(-2,7))
        a.line(BLACK,.9,(-4,6.5),(0,6.5))
        a.line('#bc8137',.45,(-3,6.5),(-1,6.5))
        if i!=2:
            a.pipe('#555c54',.57,(-20,12),(-27,26),(-12,26),(-19,12))
            a.line('#983c31',1.11,(-28,25),(-26,25))
            a.line('#3d4140',.5,(-30,19),(-26,23),(-21,25),(-15,24),(-11,21))
            if i!=3:
                for h in range(25,34,2):a.line('#616560',.31,(13,h),(25,h))
                for q in range(14,26,2):a.line('#59615c',.34,(q,24),(q+1,33))
                a.pipe('#38403e',.7,(13,33),(26,33),(24,25),(14,25))
    a.line('#383e39',.59,(-6,r),(-10,1),(-11,1))
    return patina(a.im,i)


def cross(motor,front,sport=False):
    # Orthogonal profile catches the light when the spoke plane is edge-on.
    a=Drawing(24,40,128,256)
    r=9 if motor else 12
    w=1.87 if motor else .88
    a.line(BLACK,w*2,(0,1),(0,2*r-1))
    for i in range(1,2*r):
        a.line('#484941',.3,(-w,i),(0,i+.7),(w,i))
    for k in (-1,1):a.pipe('#696e6a',.68,(k*(w+.4),r),(k*(w+.8),r*2),(0,r*2+3))
    if front:
        if motor:
            a.shape('#3a4445',(-5,20),(-4,31),(4,31),(5,20),(0,16))
            a.ring(0,31,3.1,'#202529')
            a.ring(0,31,2.4,'#ccbf98')
        elif not sport:
            for u in range(-8,9,2):a.line('#686c65',.35,(u*.82,25),(u,33))
            for z in range(25,34,2):a.line('#4d5250',.44,(-7,z),(7,z))
            a.pipe('#3b4341',.62,(-8,33),(8,33),(7,25),(-7,25),(-8,33))
            a.ring(0,27,1.27,'#c8bba3')
    elif motor:
        a.shape('#454746',(-6,23),(6,23),(4,14),(-4,14))
        a.line('#873427',3.27,(-4,20),(4,20))
        a.line('#c86f48',.64,(-2,21),(4,21))
        a.line('#b4b498',4,(-4,15),(4,15))
    else:
        a.line('#5b5b57',.8,(-3,26),(3,26))
        a.line('#822b22',1.48,(-1.7,25),(1.7,25))
    return patina(a.im,100+int(front))


def grips(motor):
    a=Drawing(24,40,128,256)
    a.pipe(METAL,.8,(-11,36),(-6,36),(-3,34),(3,34),(6,36),(11,36))
    for j in (-1,1):
        a.line(BLACK,1.4,(j*7,36),(j*11.5,36))
        a.line('#343733',.4,(j*6,35),(j*10,34))
        a.line('#202120',.26,(j*6,35),(j*8,31),(j*4,28),(0,29))
        if motor:
            a.line('#272d2e',.46,(6*j,34),(9*j,38))
            a.ring(9*j,38,1.55,'#485259')
    return patina(a.im.crop((0,0,128,128)),296)


def paints():
    for i in range(len(COLORS)):yield 'scare_bike_side'+str(i),side(i)
    for motor in (False,True):
        yield 'scare_bike_handle'+str(int(motor)),grips(motor)
        for front in (False,True):
            yield 'scare_bike_'+('front' if front else 'rear')+str(int(motor)),cross(motor,front)
    yield 'scare_bike_front2',cross(False,True,True)
    for i in (4,5,6):
        im,d=canvas(COLORS[i],128,64)
        for j in range(4):d.line((93+j*7,40,100+j*7,25),'#454742',3)
        d.line((2,35,74,41,119,56),'#b6ac95',2)
        d.line((8,5,121,5),'#4f5149',3)
        yield 'bike_fairing'+str(i),age(im,.62)
    im,d=canvas('#3c5056',512,256)
    for x in range(0,512,64):
        for i in range(64):
            h=int(10*math.sin(i*.39)+4*math.sin(i*.13))
            d.line((x+i,0,x+i,255),(60+h,83+h,88+h))
        d.line((x,0,x,255),'#20343b',5)
        d.line((x+3,0,x+3,255),'#8a9c95',2)
        for y in (2,125,250):d.ellipse((x-1,y,x+3,y+4),'#99998e')
    for y in (0,125,252):
        d.line((0,y,511,y),'#263338',5)
        d.line((0,y+3,511,y+3),'#7d8b83',2)
    yield 'bike_roof',age(im,.75)
    im,d=canvas('#696b65',512,64)
    d.line((0,2,511,2),'#a6a392',4)
    d.line((0,58,511,58),'#3d4140',7)
    for i in range(5):
        x=32+i*102
        d.rectangle((x,3,x+39,60),'#555a54',outline='#c1b69d',width=3)
        d.rectangle((x+6,9,x+33,18),'#182424')
        d.line((x+14,13,x+21,13),'#ac4436',4)
        d.ellipse((x+11,22,x+28,51),'#1e2323')
        for q in (16,23):d.line((x+q,33,x+q,44),'#77786e',2)
    yield 'bike_outlets',age(im,.64)
    im=Image.new('RGBA',(64,128),(0,0,0,0))
    d=ImageDraw.Draw(im)
    d.rectangle((20,0,42,123),'#464847')
    d.rectangle((20,0,28,116),'#838884')
    d.rectangle((27,47,43,57),'#b89d59')
    d.rectangle((5,115,59,127),'#666760')
    d.line((38,0,56,26,56,41,33,52),'#272b29',3)
    yield 'scare_bike_post',im
    im,d=canvas('#373737',128,64)
    for j in range(0,128,12):d.line((j,0,j,64),'#303032',3)
    yield 'bike_rubber',age(im,.36)
    im=Image.new('RGBA',(512,256),(52,52,47,0))
    d=ImageDraw.Draw(im)
    d.rectangle((4,6,506,248),outline='#bbb499',width=6)
    for i in range(1,5):d.line((i*102,6,i*102,248),'#ba9e65',4)
    rng=random.Random(2584)
    for _ in range(645):
        x,y=rng.randrange(512),rng.randrange(256)
        d.line((x,y,x+15,y-3),(39,40,37,0),rng.randrange(1,4))
    yield 'scare_bike_bays',im
    # Contact shade with a dithered perimeter. Transparent texels in the
    # alpha-test range are culled rather than becoming an opaque rectangle.
    y,x=np.mgrid[-1:1:64j,-1:1:256j]
    rear=((x+.58)/.17)**2+(y/.31)**2
    front=((x-.58)/.17)**2+(y/.31)**2
    edge=np.clip(1.1-1.3*(x**2+1.2*y**2),0,1)
    edge=np.maximum(edge*.62,np.maximum(1-rear,1-front)*2)
    rnd=np.random.default_rng(817)
    a=np.zeros((64,256,4),dtype=np.uint8)
    a[:,:,:3]=np.clip(np.array([52,48,42])+rnd.normal(0,5,(64,256,1)),0,255)
    a[:,:,3]=np.where(rnd.uniform(size=edge.shape)<edge,255,0)
    yield 'scare_bike_shade',Image.fromarray(a)
