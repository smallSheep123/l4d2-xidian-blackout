"""Small original cutouts and surfaces for the two northern routes.

No place names, staff names, medical claims or business logos are invented.
"""
from math import cos, sin, pi
from random import Random

from PIL import Image, ImageDraw

from materials import age, canvas


def tone(color, v):
    return tuple(max(0, min(255, round(i+v))) for i in color)


def fabric(size, color, seed, folds, stripe=False):
    w, h = size
    rng = Random(seed)
    img, d = canvas(color, w, h)
    phase = rng.uniform(0, 6)
    for x in range(w):
        t = x*folds*2*pi/w
        t += .44*sin(t*.34) + .2*cos(t*.77)
        v = 21*sin(t)+10*sin(2*t+.7)+7*sin(.56*t+phase)+rng.uniform(-2, 2)
        d.line((x,0,x,h), tone(color, v))
        if stripe:
            for b in (h-8,h-15,h-21):
                d.line((x,b,x,b+3),tone(color,v+42))
    return img


def curtain():
    img = fabric((256,512),(74,113,111),201,7)
    d = ImageDraw.Draw(img, 'RGBA')
    d.rectangle((0,0,255,95),(206,209,190,107))
    for y in (91,100,466,475):
        d.line((0,y,255,y),(30,58,60,132),3)
    for x in range(15,256,32):
        d.ellipse((x-5,11,x+5,21),'#242e31','#b4aea0',2)
    for y in range(30,90,5):
        d.line((0,y,255,y),(46,53,49,62))
    return age(img,.48)


def laundry(index):
    """Draw the hook, open hanger, shaped cuffs and wrinkled hanging garment."""
    w,h=384,512
    im=Image.new('RGBA',(w,h))
    d=ImageDraw.Draw(im)
    wire='#969989' if index else '#645641'
    d.arc((174,2,208,36),136,437,wire,5)
    d.line([(194,34),(191,64),(72,113),(76,122),(308,122),(310,113),(191,64)],wire,5)
    color=[(100,107,102),(77,82,96),(110,78,65)][index]
    cloth=fabric((w,h),color,123+index,5+index)
    c=ImageDraw.Draw(cloth,'RGBA')
    rng=Random(index+19)
    long = index!=0
    cuff = 372 if long else 189
    hem = 463 if index==1 else 409
    path=[(147,83),(83,100),(55,131),(13,cuff-9),(63,cuff+8),(92,200),
          (101,260),(84,hem-14),(121,hem-2),(146,hem-6),(242,hem+13),
          (278,hem+7),(290,hem-10),(283,208),(322,cuff+11),(368,cuff-3),
          (334,137),(310,107),(238,82),(216,96),(178,99)]
    mask=Image.new('L',(w,h))
    ImageDraw.Draw(mask).polygon(path,255)
    c.line(path+[path[0]],(43,49,48,155),5)
    for s in (-1,1):
        q=192+100*s
        c.line((q+4*s,116,q-10*s,173,q-6*s,211),(22,24,26,115),4)
        c.line((q-6*s,211,q-17*s,hem-12),(204,193,168,58),3)
        c.line((192+130*s,cuff-8,192+171*s,cuff-18),(203,194,175,84),4)
    for z in range(142,hem-31,18):
        u=rng.choice((92,243))
        c.line((u,z,u+rng.randint(10,47),z+rng.randint(-21,14)),(26,30,38,44),rng.randint(2,5))
    c.arc((148,46,236,119),0,178,(60,62,67,198),11)
    if index==1:
        c.line((190,109,192,hem),(48,49,49,182),8)
        for z in range(120,hem,39):
            c.ellipse((188,z,194,z+6),'#c6bda9')
        c.line((216,144,217,198,239,211,268,197,268,143,216,144),(187,195,187,105),3)
    elif index==2:
        for z in range(145,hem-14,26):
            c.line((95,z,276,z+6),(213,188,161,126),6)
    c.line([(99,hem-18),(158,hem-15),(234,hem+1),(280,hem-4)],(195,185,151,94),3)
    im.paste(age(cloth,.68),(0,0),mask)
    return im.resize((512,512),Image.Resampling.LANCZOS)


def outlets():
    im,d=canvas('#a9ac9e',512,96)
    for a,b,c in ((0,6,'#4b5655'),(11,21,'#5b7979'),(72,79,'#4c6766'),(85,96,'#687472')):
        d.rectangle((0,a,512,b),c)
    for x in (41,92,143):
        d.rounded_rectangle((x-18,28,x+18,64),4,'#d0cbba','#6a706e',2)
        d.line((x,33,x,42),'#424342',3)
        for side in (-1,1):
            d.line((x+side*11,50,x+side*7,57),'#484546',4)
    for x,col in ((218,'#527b66'),(287,'#ac884e'),(358,'#6c8693')):
        for r,c in ((23,'#454847'),(20,'#b4b2a0'),(18,col),(13,'#3c4040'),(10,'#beb6a3'),(7,'#1e2927')):
            d.ellipse((x-r,48-r,x+r,48+r),c)
    d.rectangle((411,28,474,64),'#7a817a')
    d.rectangle((418,33,467,58),'#22352e')
    for i in (425,439,454):
        d.ellipse((i,40,i+6,46),'#908853')
    return age(im,.47).resize((512,128),Image.Resampling.LANCZOS)


def lockers():
    im,d=canvas('#43494a',512,256)
    rng=Random(97)
    for i in range(6):
        for j in range(6):
            x,y=i*84+4,j*41+3
            col=tone((89,102,96),rng.randint(-14,13))
            if (i,j) in ((4,3),(1,2)):
                d.rectangle((x,y,x+81,y+38),'#202a26')
                d.polygon(((x,y),(x+13,y+9),(x+13,y+36),(x,y+38)),'#33403c')
                d.rectangle((x+21,y+23,x+63,y+35),'#7b6854')
                continue
            d.rectangle((x,y,x+81,y+38),col)
            d.line((x,y,x+81,y),tone(col,35),2)
            d.rectangle((x+5,y+5,x+39,y+18),'#424945')
            if rng.random()>.2:
                d.rectangle((x+7,y+6,x+37,y+16),'#b5b19c')
                for k in (9,13):
                    d.line((x+9,y+k,x+rng.randrange(18,35),y+k),'#7b786a',1)
            d.ellipse((x+62,y+11,x+73,y+22),'#888d88','#464d4c')
            d.line((x+67,y+14,x+67,y+20),'#272d2e',3)
            for k in (24,29):
                d.rectangle((x+8,y+k,x+49,y+k+1),tone(col,-24))
    return age(im,.94)


def welcome():
    im,d=canvas('#333936',512,256)
    for y in range(9,246,8):
        d.line((10,y,501,y),'#151d1c',4)
        d.line((10,y-3,501,y-3),'#545953',2)
    rng=Random(454)
    for _ in range(1300):
        x,y=rng.randrange(32,485),rng.randrange(11,242)
        d.line((x,y,x+rng.randrange(2,10),y+1),rng.choice(('#55554b','#45423a','#262522')))
    return age(im,1.1)


def trays():
    im,d=canvas('#6e7471',512,128)
    rng=Random(104)
    for x in range(6,505,100):
        def well(c,p):
            d.rounded_rectangle((x+p,p+6,x+98-p,120-p),radius=9,fill=c)
        for p,c in enumerate(('#4c5050','#acb1aa','#646967','#91968e','#464e4d','#838681')):
            well(c,2*p)
        for _ in range(85):
            a,b=x+rng.randint(16,72),rng.randint(22,99)
            d.line((a,b,a+rng.randrange(4,16),b+1),rng.choice(('#8a8d82','#767970','#988a70')))
        for _ in range(rng.randrange(5,27)):
            a,b=x+rng.randint(21,75),rng.randint(24,97)
            d.ellipse((a,b,a+rng.randint(1,5),b+2),rng.choice(('#735342','#766735','#ab9b68')))
        if x in (6,306):
            d.ellipse((x+38,56,x+69,95),'#4d534f','#a8b0a7',4)
            d.line((x+54,60,x+43,8),'#c2c2b6',5)
    return age(im,.55)


def art():
    return {'nr_curtain':curtain(),'nr_oxygen':outlets(),'nr_boxwall':lockers(),
            'nr_rug':welcome(),'nr_steam':trays(),
            'nr_fold0':age(fabric((256,256),(58,74,87),18,8,True),.51),
            'nr_fold1':age(fabric((256,256),(93,95,79),53,7,True),.61),
            **{'scare_nr_dry'+str(i):laundry(i) for i in range(3)}}


def paints():
    return art().items()
