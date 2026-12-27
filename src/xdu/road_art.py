"""Tileable road materials and cutouts for the playable surface.

All shapes and grit are authored here, including the torn paint. No part of
the university's reference map or of stock game textures is bundled.
"""
import math,random
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from functools import lru_cache
from materials import font

def field(shape,cells,rng):
    """Bilinear periodic noise, pixel repeat period equal to the bitmap."""
    w,h=shape
    a,b=cells if isinstance(cells,tuple) else (cells,cells)
    X=np.arange(w,dtype='float32')*(a/w);Y=np.arange(h,dtype='float32')*(b/h)
    x=X.astype('int32');y=Y.astype('int32')
    z=rng.standard_normal((b,a),dtype='float32')
    vx=(1-(X-x))*z[:,x%a]+(X-x)*z[:,(x+1)%a]
    return np.float32((1-(Y-y))[:,None]*vx[y%b,:]+(Y-y)[:,None]*vx[(y+1)%b,:])

def patina(im,seed,rms=8,stain=1,green=False,chip=0):
    rng=np.random.default_rng(seed)
    alpha=im.mode=='RGBA'
    a=np.array(im).astype(np.float32)
    w,h=im.size
    low=field((w,h),6,rng)
    mid=field((w,h),18,rng)
    high=field((w,h),47,rng)
    grain=rng.standard_normal((h,w),dtype='float32')
    a[:,:,:3]+=(stain*(low*8+mid*6+high*4)+rms*grain)[:,:,None]
    a[:,:,:3]-=np.maximum(0,(low+mid*.45)-.75)[:,:,None]*stain*np.array([11,9,4])
    if green:a[:,:,:3]+=np.minimum(0,mid+low+.35)[:,:,None]*np.array([5,-3,9])
    if alpha and chip:
        stress=grain*.62+high*.33+mid*.49+low*.1
        a[:,:,3]*=np.clip(1-(stress-1.86+chip)*2.5,0,1)
    return Image.fromarray(a.clip(0,255).astype('uint8'))

def fracture(d,r,x,y,size,angle,steps=8,shade=(32,29,27,134)):
    dim=size
    for i in range(steps):
        length=r.uniform(.6,1.18)*size
        angle+=r.uniform(-.67,.67)
        X=x+math.cos(angle)*length;Y=y+math.sin(angle)*length
        width=3 if i<3 and size>16 else 2 if i<5 and size>11 else 1
        d.line((x,y+1,X,Y+1),fill=(204,194,169,83),width=width+1)
        d.line((x,y,X,Y),fill=shade,width=width)
        if i%4==1 and size>13:
            fracture(d,r,x,y,size*.52,angle+r.choice((1.16,-1.16)),4,(23,27,27,98))
        x,y=X,Y
        size*=.953

def hardscape(name,base,step=None,seed=1,hatch=False,score=.3):
    im=Image.new('RGB',(512,512),base)
    r=random.Random(seed)
    d=ImageDraw.Draw(im,'RGBA')
    if step:
        w,h=step
        for k in range(math.ceil(512/h)):
            y=k*h
            for l in range(-1,math.ceil(512/w)+1):
                x=l*w-(w//2 if hatch and k%2 else 0)
                tone=r.randint(-13,10)
                if name=='rd_red' and k%6==0:tone+=8
                c=tuple(max(1,t+tone+r.randint(-3,3)) for t in base)
                d.rectangle((x,y,x+w-1,y+h-1),fill=c)
                d.line((x,y+h-1,x,y,x+w-1,y),fill=(25,24,23,r.randint(92,134)),width=2)
                d.line((x+2,y+h-3,x+2,y+2,x+w-3,y+2),fill=(224,210,176,70),width=1)
                if r.random()<score:
                    d.polygon([(x,y),(x+r.randint(4,12),y),(x+r.randint(3,10),y+3),(x+2,y+r.randint(5,13))],fill=(38,34,29,99))
    for _ in range(3 if not step else 2):
        fracture(d,r,r.randrange(512),r.randrange(512),r.randint(10,26),r.random()*6.28,12)
    for i in range(3400 if name in ('rd_asphalt','rd_lane','rd_rough') else 840):
        x=r.randrange(512);y=r.randrange(512)
        s=r.randint(1,3)
        d.ellipse((x,y,x+s,y+r.randint(1,2)),fill=r.choice([(8,13,13,120),(138,132,117,67),(211,190,151,43)]))
    return patina(im,seed+555,16 if not step else 10,1.04 if not step else .91,name in ('rd_moss','rd_verge','rd_marsh','rd_lab','rd_bed'))

def fence(mesh=True,guard=False):
    if mesh:
        from .wire_art import roadside
        return roadside()
    w,h=512,512
    im=Image.new('RGBA',(w,h),(70,68,58,0))
    d=ImageDraw.Draw(im);r=random.Random(22)
    ends=(0,256,512)
    colour=(48,68,54)
    rails=[(29,45),(86,99),(416,429)]
    for x in range(0,w,32):
        for k,c in ((6,'#192724'),(3,'#516053'),(1,'#a1967d')):
            d.rectangle((x-k,36,x+2,430),fill=c)
        if x%64==0:d.polygon((x-7,33,x-2,5,x+4,33),fill='#375247')
    for x in range(0,512,64):
        d.arc((x-3,42,x+60,92),0,360,fill='#6d7b69',width=4)
    d.rectangle((0,435,511,512),fill='#716e63')
    for x in range(0,512,128):
        d.line((x,434,x,511),fill='#413a32',width=3)
        d.line((x+3,434,x+3,511),fill='#aba18c',width=2)
    d.rectangle((0,432,511,444),fill='#958874')
    for y,Y in rails:
        d.rectangle((0,y,512,Y),fill=colour)
        d.line((0,y,512,y),fill='#95978a',width=3)
        d.line((0,Y,512,Y),fill='#202824',width=3)
        for i in range(46):
            x=r.randrange(512)
            d.line((x,y+8,x+r.randint(1,9),y+9),fill=r.choice(('#54473a','#876144','#3f3632')),width=r.randrange(1,4))
    for x in ends:
        for l,c in ((11,'#1c2826'),(8,'#4b5a55'),(5,'#6d756a')):
            d.rectangle((x-l,5,x+l,441),fill=c)
        d.rectangle((x-12,2,x+12,9),fill='#394537')
        d.line((x-11,4,x+11,4),fill='#a6a192',width=2)
        for y in (18,42,132,266,370,425):
            d.rectangle((x-11,y,x+11,y+4),fill='#544d43')
            d.ellipse((x-4,y-2,x+3,y+5),fill='#868677')
    return patina(im,920,7,.67)

def estate_paving():
    # The faded terracotta courses are not a repeated bright red checkerboard.
    return hardscape('rd_red',(143,99,77),(64,32),741,True,.22)

def stencil(key,seed=543):
    r=random.Random(seed+len(key))
    im=Image.new('RGBA',(512,256),(95,95,81,0));d=ImageDraw.Draw(im)
    yellow=(190,149,51,255);bone=(222,213,190,255)
    chip=.62
    if key=='cross':
        for j in range(0,256,37):
            d.rectangle((15+r.randint(0,5),j+3,481-r.randint(1,12),j+18),fill=bone)
            if j%2:d.rectangle((174,j+3,245,j+6),fill=(55,47,37,0))
    elif key=='arrow':d.polygon([(17,109),(303,109),(306,17),(492,128),(306,234),(306,147),(17,147)],fill=bone)
    elif key=='center':
        for l in (47,159):d.rectangle((0,l,511,l+49),fill=yellow)
    elif key=='dash':d.rectangle((2,84,251,169),fill=yellow)
    elif key=='side':d.rectangle((0,41,511,224),fill=bone)
    elif key=='paving':
        chip=.06
        d.rectangle((0,0,511,255),fill=(153,123,62,255))
        for x in range(0,512,64):
            d.line((x,0,x,255),fill='#4d4634',width=2)
            for y in range(18,256,47):
                d.rounded_rectangle((x+4,y,x+59,y+17),7,fill='#7d5f37')
                d.rounded_rectangle((x+4,y,x+59,y+11),7,fill='#cbb06c')
    elif key in ('parking','bike'):
        d.line((0,0,0,255,510,255,510,0,0,0),fill=bone,width=12)
        if key=='bike':
            for i in range(1,5):d.line((102*i,9,102*i,249),fill=yellow,width=5)
    elif key=='hatch':
        for i in range(-227,538,54):d.line((i,238,i+131,18),fill=yellow,width=18)
        for q in (8,248):d.line((0,q,512,q),fill=yellow,width=17)
    elif key=='crossout':
        for x in (0,256):d.line((x,50,x+218,203),fill=bone,width=17)
    elif key=='edge':
        for j in range(0,512,128):
            d.polygon((j,0,j+58,0,j+121,255,j+64,255),fill=yellow)
            d.polygon((j,0,j-70,0,j-6,255,j+64,255),fill='#2f3232')
    elif key=='brake':
        for x in range(0,492,13):
            for y in (19,210):
                d.line((x,y+r.randint(-3,3),x+20,y+r.randint(-2,5)),fill=(41,38,32,174),width=r.randrange(15,25))
        chip=.24
    elif key=='drain':
        chip=0
        for margin,c in [(0,'#302f2d'),(10,'#66645a'),(18,'#272523'),(29,'#4a4a43')]:
            d.rectangle((margin,margin,511-margin,255-margin),fill=c)
        for x in range(42,480,28):
            for y in (41,140):
                d.rounded_rectangle((x,y,x+14,y+76),6,fill='#141817')
                d.line((x+15,y,x+15,y+75),fill='#77766b',width=3)
        for x in (22,489):
            for y in (28,228):d.ellipse((x-6,y-6,x+6,y+6),fill='#282624')
    elif key=='cover':
        chip=0
        im=Image.new('RGBA',(256,256),(52,48,44,0));d=ImageDraw.Draw(im)
        for margin,c in [(1,'#302d28'),(5,'#6b6658'),(8,'#232120'),(15,'#646156'),(20,'#48433e')]:
            d.ellipse((margin,margin,255-margin,255-margin),fill=c)
        for a in range(0,360,15):
            x=math.cos(math.radians(a));y=math.sin(math.radians(a))
            for i in range(40,107,23):
                q=(128+i*x,128+i*y,128+(i+15)*x,128+(i+15)*y)
                d.line(q,fill='#736957',width=6)
        d.ellipse((98,98,158,158),outline='#685f56',width=3)
        d.text((128,126),'雨',anchor='mm',font=font(36),fill='#877c6b')
        for x in (43,213):d.ellipse((x-6,122,x+6,134),fill='#171915')
    elif key=='patch':
        chip=.15
        pts=[(15,37),(379,12),(476,15),(481,98),(503,121),(490,226),(126,243),(38,197)]
        d.polygon(pts,fill='#484947',outline='#202223',width=5)
        for q in range(90):d.line((r.randrange(450),r.randrange(32,214),r.randrange(34,492),r.randrange(55,202)),fill=(65,66,64,171))
        fracture(d,r,418,78,20,2.9)
    elif key in ('tar','scar'):
        for _ in range(4):
            fracture(d,r,258+r.randrange(-97,105),133+r.randrange(-46,48),r.randint(12,33),r.random()*6.28,12,shade=(30,31,30,227))
        chip=.03
    elif key in ('sweep','fallen','dirt','sand'):
        for x in range(500):
            u=r.gauss(270,77);v=r.gauss(130,48)
            a,b=r.uniform(-11,10),r.uniform(-9,10)
            c=r.choice(['#675640','#4f4430','#574a2d','#b38d47','#544437','#786633','#777148'])
            d.polygon(((u,v),(u+a*.4-2,v+b*.6-1),(u+a,v+b),(u+a*.7+4,v+b*.5)),fill=c)
            if x%9==0:d.line((u+a,v+b,u,v),fill='#a7996e')
    elif key=='redpaint':
        d.polygon((12,78,301,78,296,6,509,108,316,230,328,148,23,160),fill='#823327')
        for _ in range(62):
            a=r.randrange(19,486);b=r.randrange(70,160)
            d.line((a,b,a-1,b+r.randrange(7,58)),fill='#682923',width=3)
    else:raise KeyError(key)
    if key in ('cross','arrow','center','side','dash','bike','parking','hatch','redpaint'):
        for j in range(41):
            x=r.randrange(512);y=r.randrange(256)
            d.line((x,y,x+r.randrange(-6,69),y+r.randrange(-13,24)),fill=(42,41,40,11),width=r.randrange(2,7))
    return patina(im,142+len(key),11,1.42,chip=chip)


def guard():
    im=Image.new('RGBA',(512,256),(54,52,50,0));d=ImageDraw.Draw(im)
    r=random.Random(298)
    for x in (0,255,511):
        for k,c in ((8,'#313034'),(6,'#5a554c'),(2,'#847867')):
            d.rectangle((x-k,13,x+k,238),fill=c)
        d.rectangle((x-19,230,x+19,255),fill='#67675d')
        d.line((x-22,231,x+22,231),fill='#b1a793',width=5)
    for y,h in ((11,20),(97,10),(168,10)):
        d.rectangle((0,y,512,y+h),fill='#4a4e4b')
        d.line((0,y,512,y),fill='#aba591',width=2)
        d.line((0,y+4,512,y+4),fill='#828375',width=2)
        d.line((0,y+h,512,y+h),fill='#2a302e',width=3)
    for i in range(27):
        x=r.randrange(512);y=r.choice([18,99,170])
        d.line((x,y,x+7,y+2),fill='#784632',width=3)
    return patina(im,277,5,.6)

def pond():
    w,h=1024,512
    r=np.random.default_rng(47614)
    q=field((w,h),(10,9),r)*7+field((w,h),(32,33),r)*4
    q+=field((w,h),(20,112),r)*4+field((w,h),(18,175),r)*3
    g=np.dstack([59+q,77+q,75+q])
    im=Image.fromarray(g.clip(0,255).astype('uint8'))
    d=ImageDraw.Draw(im,'RGBA');rng=random.Random(9129)
    for j in range(380):
        x=rng.randrange(w);y=rng.randrange(h);size=rng.randrange(4,37)
        d.line((x,y,x+size,y+rng.choice([0,1])),fill=rng.choice([(172,205,198,42),(129,146,146,58),(36,48,51,86)]),width=1)
    for i in (15,758,412):
        for k in range(5):
            x,y=i,(i*3)%h
            d.arc((x-k*12,y-k*7,x+k*12,y+k*7),k*16,235,fill=(159,183,180,50-k*7),width=1)
    return im

def paints():
    for n,c,step in [
        ('asphalt',(92,93,92),None),('lane',(114,110,101),None),('rough',(135,130,116),None),
        ('slab',(162,156,141),(128,64)),('granite',(179,173,159),(128,64)),
        ('tile',(145,136,118),(64,64)),('walk',(166,151,133),(64,32)),('court',(152,143,128),(64,64)),
        ('path',(144,131,114),(128,64)),('lab',(157,151,143),(256,256)),('pink',(172,123,118),(64,32)),
        ('flag',(175,174,162),(64,64)),('verge',(96,113,76),None),('stage',(184,179,153),(128,128)),
        ('shadow',(75,85,51),None),('marsh',(83,86,62),None),('loam',(108,95,67),None),('earth',(111,104,81),None),
        ('moss',(83,93,57),None),('cast',(111,104,92),(128,64)),
        ('strip',(173,165,145),(256,32)),('bed',(112,102,80),(64,32)),
        ('nose',(180,175,162),(128,128)),('curb',(146,141,121),(128,128)),
        ('post',(81,92,82),None),('gutter',(82,81,73),(256,64)),
        ('seat',(129,124,111),(128,64)),('grey',(108,107,99),(128,64))]:
        yield 'rd_'+n, hardscape('rd_'+n,c,step,(sum(map(ord,n))*161)%9283,n in ('tile','walk','path','court','pink'))
    yield 'rd_red',estate_paving()
    yield 'rd_pond',pond()
    yield 'scare_rd_wire',fence()
    yield 'scare_rd_park',fence(False)
    yield 'scare_rd_guard',guard()
    for k in ('cross','arrow','center','dash','side','drain','cover','patch',
              'brake','tar','sweep','paving','parking','bike','redpaint','hatch','edge'):
        yield 'scare_rd_'+k,stencil(k)


    yield from canopy()

def canopy():
    # Glass remaining in the top channel of the two guard huts.
    im=Image.new('RGBA',(256,256),(74,85,84,0))
    d=ImageDraw.Draw(im)
    r=random.Random(247)
    d.polygon([(0,0),(256,0),(256,256),(220,205),(214,144),(192,134),(166,59),
               (161,90),(142,84),(112,100),(83,82),(90,142),(66,147),(39,182),(24,168),
               (11,233),(0,256)],fill='#586369')
    for x in range(67,232,33):
        d.line((x,0,x-58,69),fill='#6f7d7e',width=6)
    d.line((216,148,164,59,159,87,145,80,113,99,82,79,86,140,65,144,37,178),fill='#b4c1b8',width=3)
    d.polygon([(30,256),(67,214),(83,238),(100,218),(135,236),(162,222),(183,250),(232,237),(256,248),(256,256)],fill='#76807c')
    for j,c in [(5,'#363e3d'),(4,'#637072'),(1,'#929893')]:
        d.rectangle((3,1,253,254),outline=c,width=j)
    yield 'scare_rd_glass',patina(im,53,6)
    im=Image.new('RGB',(256,64),'#95ada6');d=ImageDraw.Draw(im)
    d.rectangle((0,16,255,46),fill='#e2ebe1')
    for x in (0,129):
        d.rectangle((x,0,x+4,63),fill='#637068')
    yield 'rd_ice',patina(im,182,2,.14)
    im=Image.new('RGBA',(512,256),(99,72,68,0));d=ImageDraw.Draw(im)
    for j in range(6):
        a=r.randint(54,464)
        x,y=256,251
        for k in range(8):
            u=x+(a-256)/8+r.uniform(-19,19)
            v=y-r.uniform(14,31)
            d.line((x,y,u,v),fill=r.choice(('#4a3632','#614940')),width=round((10-k)*.6))
            if k>1:
                x0=u+r.uniform(-31,30);y0=v-r.randrange(3,23)
                d.line((u,v,x0,y0),fill='#704c40',width=3)
                for l in range(28):
                    X=r.gauss(x0,15);Y=r.gauss(y0,12)
                    if min(X,Y,512-X,256-Y)<6:continue
                    if r.random()<.17:
                        d.polygon([(X,Y),(X-6,Y-8),(X+14,Y-15),(X+9,Y-5)],fill=r.choice(('#636646','#4c572f','#73835b')))
                        continue
                    c=r.choice(('#af7675','#d38390','#ba8289','#db9c98','#ca8583','#e2acab','#e3bdb3'))
                    for i in range(4):
                        U=X+2.68*math.cos(i*1.57);V=Y+2.68*math.sin(i*1.57)
                        d.ellipse((U-2.4,V-3.1,U+2.7,V+3.2),fill=c)
                    d.ellipse((X-1.2,Y-1.2,X+1.2,Y+1.2),fill='#8c5747')
            x,y=u,v
    yield 'scare_rd_flower',patina(im,576,8,.66)
    im=Image.new('RGBA',(256,256),(81,63,62,0));d=ImageDraw.Draw(im)
    for i in range(632):
        x,y=r.gauss(125,49),r.gauss(144,48)
        if not 5<x<250 or not 4<y<248:continue
        c=r.choice(('#915e4c','#cc9483','#b56867','#d39b9b','#cfa996','#975754','#917860'))
        d.ellipse((x-1,y-1,x+3,y+4),fill=c)
    yield 'scare_rd_fallen',patina(im,630,9,.62)

    # Damaged acrylic in the small campus shelters. Write only fragments of
    # notices; neither a current timetable nor invented stop names.
    im=Image.new('RGBA',(1024,256),(55,73,72,0));d=ImageDraw.Draw(im)
    r=random.Random(387)
    for k in (0,1,2):
        base=340*k
        left=base+5
        right=base+334
        for j in range(4):
            d.rectangle((left+j,7+j,right-j,247-j),outline=('#424a48','#818787','#434a4a','#646a66')[j])
        for x in range(left+10,right-21,9):
            y=r.randint(10,26)
            d.line((x,11,x-r.randrange(3,9),y),fill='#53615c',width=2)
        d.rectangle((left+6,216,right-6,240),fill='#455756')
        for j in range(120):
            x=r.randrange(left+7,right-6);y=r.randrange(216,240)
            d.ellipse((x,y,x+1,y+2),fill='#8b8c7d')
    for x,y,k in ((75,46,0),(561,79,1),(199,102,1),(880,43,2),(472,144,2)):
        shade=r.choice(('#aaa58d','#cec2a1','#c3bbaa','#a79e82'))
        d.polygon([(x,y),(x+101,y+3),(x+94,y+57),(x+90,y+59),(x+88,y+70),
                   (x+82,y+65),(x+75,y+81),(x+62,y+84),(x+35,y+66),(x+14,y+76),(x-4,y+42)],fill=shade)
        d.text((x+17,y+7),('遗  失','告 示','招 领')[k],fill='#493d32',font=font(17))
        for i in range(5):
            d.line((x+9,y+30+6*i,x+r.randint(50,88),y+32+6*i),fill='#716453',width=2)
        d.line((x+8,y-3,x+23,y-2),fill='#918167',width=8)
    for x,y in ((378,118),(947,82)):
        for i in range(7):
            a=i*.9
            fracture(d,r,x,y,7,a,8,(149,165,160,188))
    yield 'scare_rd_panes',patina(im,77,8,.67,chip=.77)
