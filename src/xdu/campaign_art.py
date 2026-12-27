"""Small, original campaign marks, aged hoarding and directional paint."""
from random import Random
from math import sin,cos,pi
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from .road_art import field,patina
from materials import label,age,canvas

def sheet():
    X=np.arange(512)[None,:]
    Y=np.arange(256)[:,None]
    strip=np.interp(X%32,[0,4,7,11,17,21,24,27,32],[-14,-14,11,17,6,-4,-23,-11,-14])
    rng=np.random.default_rng(833)
    trails=field((512,256),(76,4),rng)
    rust=np.maximum(0.,trails+.4*field((512,256),46,rng)-1.37)
    env=strip+np.clip(trails,-1.7,1.7)*7-Y/17-12*(Y/256)**5
    a=env[:,:,None]+np.array([86.,113.,117.])+rust[:,:,None]*[17,-24,-25]
    im=Image.fromarray(np.clip(a,0,255).astype('uint8'))
    d=ImageDraw.Draw(im)
    for x in range(13,512,64):
        for y in (10,124,246):
            d.ellipse((x-3,y-3,x+3,y+4),'#303738')
            d.ellipse((x-2,y-2,x+2,y+2),'#7c8079')
            d.point((x-1,y-1),'#c4c4b9')
    for j in range(2):
        x=256*j
        d.line((x,0,x,256),'#343333',3)
        d.line((x+2,0,x+2,256),'#606766',2)
    return patina(im,188,6,1.24)

def spiral():
    im=Image.new('RGBA',(512,96))
    d=ImageDraw.Draw(im)
    for i in range(-1,10):
        x=i*64
        d.arc((x-27,11,x+48,89),0,360,'#454849',5)
        d.arc((x-27,11,x+48,89),18,308,'#8c8b84',2)
        d.line((x-10,22,x+20,83),'#585f5b',3)
        for k in range(6):
            t=k*pi/3+.21
            a=x+11+36*cos(t);b=50+39*sin(t)
            d.polygon([(a-5,b),(a+7*cos(t),b+8*sin(t)),(a+6,b+2)],'#585c5b')
    d.line((0,72,512,72),'#565351',4)
    return im

def notices(k):
    im=Image.new('RGBA',(384,256))
    d=ImageDraw.Draw(im);rng=Random(811+k)
    if k==0:
        for y,diff in ((60,89),(145,-91)):
            d.polygon([(0,y),(384,y+diff),(384,y+diff+26),(0,y+26)],'#ddcda5')
            for x in range(6,382,73):
                z=y+diff*x/384
                d.polygon([(x,z),(x+35,z+diff*35/384),(x+21,z+diff*21/384+26),(x-14,z-diff*14/384+26)],'#76362b')
    if k==1:
        points=[(24,21),(359,39)]+[(x,rng.randint(144,238) if x%40 else rng.randint(86,204)) for x in range(360,22,-10)]
        d.polygon(points,'#887958')
        for x in range(48,355,3):
            d.line((x,32,x-8,139),(91+int(11*sin(x/13)),88,64,115),1)
        d.line((24,18,360,36),'#4a483d',7)
        for x in range(29,366,81):
            d.ellipse((x-3,19+x/20,x+4,27+x/20),'#b5ab97')
        d.rectangle((92,58,313,120),'#826854')
        label(d,(202,90),'临时封闭',200,40,'#dfd8bd')
    if k==2:
        d.polygon([(75,50),(305,42),(311,174),(280,162),(241,196),(191,181),(118,201),(80,197)],'#c5b49c')
        d.line((79,91,305,86),'#6b312a',4)
        label(d,(190,70),'停 用',108,29,'#71382b')
        for x in (86,289):d.rectangle((x,34,x+17,59),'#8c855d')
        for i in range(92,180,13):d.line((92,i+9,rng.randint(154,261),i+4),'#726555',3)
        for _ in range(65):
            x=rng.randint(90,300);y=rng.randint(85,192)
            d.line((x,y,x+rng.randint(1,37),y+3),(0,0,0,0),rng.randint(1,4))
    return patina(im,839+k,8,1.2,chip=.35)

def chalk(index,text=None):
    W,H=512,148
    im=Image.new('RGBA',(W,H))
    d=ImageDraw.Draw(im)
    rng=Random(84+index)
    dirty=['#c4b792','#e3dac5','#e8ddc1','#bdbda7']
    red=['#571914','#81322a','#78251e','#712423']
    colors=red if text else dirty
    if text:
        from .mural import Pen
        p=Pen(3811+index,W,H)
        size=min(112,454/max(1,len(text)*.95))
        shift=(W-len(text)*.94*size)/2
        col=['#702a23','#813a2a','#762d21','#55332a'][index%4]
        p.row(shift,H/2-4,text,size,col,hand=(index//2)%2,tilt=(1.4,-2.2,3,-.5)[index%4],limit=456)
        # Chalk and fingermarks have different stroke endings.
        if index%3==1:p.pen(84,123,174,115,292,115,339,119,width=2,c=col)
        return p.age(512,128,127 if index%3!=2 else 9)
    else:
        for _ in range(35):
            y=rng.uniform(-8,9)
            d.line((rng.randrange(56,125),92+y,271,78+y,416+rng.randrange(-20,13),70+y),rng.choice(colors),rng.randint(1,4))
            d.line((319+rng.randint(-19,17),20+y,413+rng.randint(-12,18),70+y,319,126+y),rng.choice(colors),rng.randrange(1,5))
    return patina(im,611+index,12,1.1,chip=.5)

def panel(k):
    im,d=canvas('#45514e',256,256)
    d.rectangle((4,3,252,251),outline='#242a28',width=5)
    for u in (16,240):
        for v in (16,240):
            d.ellipse((u-5,v-5,u+5,v+5),'#32312a')
            d.line((u-3,v-4,u+3,v+4),'#abac9f',2)
    text=['应急广播','回路确认','卷帘门','排水控制','配电箱','呼叫'][k]
    d.rectangle((23,22,230,74),'#e5dcc4')
    label(d,(126,45),text,188,33,'#2f3333')
    for i in range(3):
        x=51+78*i
        d.ellipse((x-16,80,x+16,112),'#252925')
        d.ellipse((x-10,86,x+10,106),['#773b35','#d9972a','#66875b'][i])
    d.rectangle((33,125,222,224),'#343d38')
    for x in (79,177):
        d.ellipse((x-36,138,x+36,210),'#151b18')
        d.ellipse((x-27,145,x+27,198),'#ce5244' if x==79 else '#609477')
        d.arc((x-23,149,x+23,193),209,302,'#f2cdb4',3)
    return age(im,1.15)

WHISPERS=['我没回宿舍','水面下面有张脸','他没出过实验室','门外在喊老师','她还拎着夜宵','拔了麦也没停',
          '同一个人在答到','那排灯又灭了','老师  接电话啊','师兄的椅子是热的','他还有意识','队伍还在变长',
          '包裹上有我的血','我妈根本不在西安','那是我的声音','它记住我的话了','别答应它','不是本人发的','他们都在学我','外面学会敲门了','又少了一个人']
def paints():
    yield 'cp_sheet',sheet()
    yield 'scare_cp_spiral',spiral()
    for i,k in enumerate(('tape','tarp','memo')):yield 'scare_cp_'+k,notices(i)
    for i,t in enumerate(WHISPERS):yield f'scare_cp_whisper{i}',chalk(i,t)
    yield 'scare_cp_arrow',chalk(22)
    for i in range(6):yield 'cp_panel'+str(i),panel(i)

