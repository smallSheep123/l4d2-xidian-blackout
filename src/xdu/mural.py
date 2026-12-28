"""Original, diegetic marks. No quest, sound, glow, popup or counter is attached.

The next building may be foreshadowed on a scrap or an overheard reply.
Other stops have only a torn corner or a rubbed-out line. Lettering uses
the bundled OFL fonts. The pictures below are drawn from pen strokes.
"""
from math import sin,cos,pi,ceil,hypot
from functools import lru_cache
from pathlib import Path
from random import Random
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps

FONT=Path(__file__).resolve().parents[1]/'fonts'
CHALK='#d4ceb4'
MILK='#c3c5b6'
PENCIL='#302c28'
INK='#28282a'
DRY='#692c26'
WINE='#752e24'
FADE='#92695a'

# The evacuation is told by people who heard one familiar voice after
# another. Each inscription stands alone. The chapter order gives the
# reader more information than any one of the witnesses had that night.
ROOMS=(
 ('radio','我早把广播关了','是谁用我的声音','把人往泳馆里叫'),
 ('wave','','',''),
 ('clock','家属院的老师们','你们听到学生喊门了吗',''),
 ('bike','丁香十四  查寝底单','七人未归','七张床都是热的'),
 ('laundry','','',''),
 ('board','有人在B楼替我答到','',''),
 ('book','图书馆闭馆登记','清场后还有翻书声',''),
 ('book','','',''),
 ('plane','信远的师兄回消息了','他让我别听语音',''),
 ('hand','去校医院的那几个','被咬的坐一起','别让他们给家里打电话'),
 ('hand','','',''),
 ('box','老综代取','七件  同一手机号','全寄到海棠十八'),
 ('roo','海棠十八  七楼','我只敢写在这儿','它知道我妈怎么喊我'),
 ('track','','',''),
)
CORRIDORS=(
 ('ticket','妈  我到宿舍了','怕她担心才这么说','其实我还困在东门'),
 ('wave','终南闭馆前清过场','我下水捡了趟钥匙','岸上的拖鞋全围着我'),
 ('radio','网安楼门禁  凌晨两点','师兄的卡还在我手里','他又刷进了三楼'),
 ('bike','家属院的门铃响了','猫眼里站着我学生','他没了半边脸'),
 ('laundry','丁香楼下有人喊我下去','说给我带了夜宵','我刚替她盖上白布'),
 ('radio','今晚大活取消了排练','调音台只接了一支麦','耳机里有一屋子人'),
 ('board','B楼只剩我在监考','我收了最后一份卷子','讲台底下又递出一份'),
 ('book','图书馆闭馆前十分钟','有人挨排读座位号','念一个  灭一盏灯'),
 ('plane','老师  论文录用了','您说中了就给您打电话','楼里只剩铃声了'),
 ('board','信远  盲审前一晚','师兄发来最后一版','批注里全是救命'),
 ('hand','竹园那晚被咬的同学','一路都在求我','别让我妈听见我这样'),
 ('noodles','竹园二楼早就停火了','窗口外还在排队','最前面那个没了下巴'),
 ('box','老综取件码发到了群里','师弟说帮我带回来','他手机还在我抽屉里'),
 ('roo','海棠十八查寝那晚','我们四个挤在上铺','底下四把椅子挨个响了'),
 ('track','北操场的广播响了','我听见东门那段语音','妈  我到宿舍了'),
)
# Different writers marked only the pieces they couldn't bring themselves
# to say aloud. Do not use blood as a substitute for navigation.
RED_ROOMS={1,4,6,9,10,13}
RED_HALLS={2,4,5,8,12,15}
@lru_cache(maxsize=112)
def font(which,px):
    name=('LongCang','MaShanZheng')[which]
    return ImageFont.truetype(str(FONT/name/(name+'-Regular.ttf')),px*2)

class Pen:
    def __init__(self,seed,w=1024,h=256):
        self.seed=seed
        self.r=Random(seed)
        self.w,self.h=w,h
        self.canvas=Image.new('RGBA',(w*2,h*2))
        self.d=ImageDraw.Draw(self.canvas)
        self.move(0,0,1,CHALK)
    def move(self,x,y,s,c):
        self.x,self.y,self.s,self.c=x,y,s,c
    def pos(self,x,y,j=0):
        return (round((self.x+x*self.s+self.r.uniform(-j,j))*2),round((self.y+y*self.s+self.r.uniform(-j,j))*2))
    def pen(self,*q,width=3,c=None):
        pts=list(zip(q[::2],q[1::2]))
        prev=self.pos(*pts[0],.45)
        col=c or self.c
        for (x,y),(u,v) in zip(pts,pts[1:]):
            n=max(1,ceil(hypot(x-u,y-v)/9))
            for i in range(1,n+1):
                a=i/n
                pt=self.pos(x*(1-a)+u*a,y*(1-a)+v*a,.92)
                self.d.line([prev,pt],col,max(2,round(self.r.uniform(1.55,2.48)*width*self.s)))
                prev=pt
    def oval(self,x,y,a,b,width=3,c=None,ang=0,start=0,end=360):
        step=max(8,round((end-start)/10))
        pts=[]
        for t in np.linspace(start*pi/180,end*pi/180,step):
            u,v=a*cos(t),b*sin(t)
            pts.extend((x+cos(ang)*u-sin(ang)*v,y+sin(ang)*u+cos(ang)*v))
        self.pen(*pts,width=width,c=c)
    def row(self,x,y,text,sz,color,hand=0,tilt=0,limit=750):
        if not text:return 0
        r=self.r
        # Vary spacing, lean and nib pressure within a line. Always reserve
        # the whole line first so that long replies don't run into a drawing.
        gaps=[(.39 if c==' ' else .60 if ord(c)<128 else .94)*r.uniform(.92,1.055) for c in text]
        size=min(sz,(limit-5)/sum(gaps))
        lean=r.uniform(-.13,.085)
        jump=0.
        for c,gap in zip(text,gaps):
            n=max(10,round(size*r.uniform(.90,1.075)))
            if c!=' ':
                f=font(hand,n)
                if bytes(f.getmask(c))==bytes(f.getmask('\uffff')):f=font(1-hand,n)
                tile=Image.new('RGBA',(n*4,n*4))
                draw=ImageDraw.Draw(tile)
                draw.text((n*2,n*2),c,font=f,fill=color,anchor='mm',
                          stroke_width=max(1,round(n*r.uniform(.013,.034))))
                angle=lean+r.uniform(-.055,.055)
                glyph=tile.transform(tile.size,Image.Transform.AFFINE,
                    (1,angle,-2*n*angle,0,1,0),Image.Resampling.BICUBIC)
                glyph=glyph.rotate(r.uniform(-7,7)+tilt,Image.Resampling.BICUBIC)
                bounds=glyph.getbbox()
                if bounds:
                    glyph=glyph.crop(bounds)
                    w=min(glyph.width,int(size*gap*2.1))
                    h=min(glyph.height,int(size*1.98))
                    glyph=glyph.resize((max(w,1),max(h,1)),Image.Resampling.LANCZOS)
                    gx=x+jump+size*gap*.50
                    gy=y-jump*tilt/57.3+(r.uniform(-.057,.057)+.042*sin(jump/104))*size
                    self.canvas.alpha_composite(glyph,(round(gx*2-w/2),round(gy*2-h/2)))
            jump+=size*gap
        return jump
    def age(self,w=None,h=None,drips=0):
        rng=np.random.default_rng(self.seed)
        w=w or self.w;h=h or self.h
        im=self.canvas.resize((w,h),Image.Resampling.LANCZOS)
        a=np.asarray(im).astype(np.float32)
        patch=np.asarray(Image.fromarray(rng.integers(0,255,(h//7,w//12),dtype='uint8')).resize((w,h),Image.Resampling.BILINEAR))
        dry=rng.uniform(0,1,(h,w))
        a[:,:,3]*=np.where(dry<.011+np.maximum(95.-patch,0.)/625.,0.,.79+dry*.21)
        jitter=(patch-122)*.087+rng.normal(0.,10.,(h,w))
        a[:,:,:3]+=jitter[:,:,None]
        out=Image.fromarray(a.clip(0,255).astype('uint8'))
        d=ImageDraw.Draw(out)
        r=self.r
        for _ in range(w//2):
            x,y=r.randrange(w),r.randrange(h)
            if out.getpixel((x,y))[3]<90:continue
            d.line([x,y,x+r.randrange(1,9),y+r.randrange(-2,3)],(0,0,0,0),r.randrange(1,3))
        if drips:
            # Gravity starts at a real downward stroke, never out in blank plaster.
            ink=np.asarray(out)
            red=(ink[:,:,0]>69)&(ink[:,:,1]<67)&(ink[:,:,3]>156)
            yy,xx=np.nonzero(red[:-8]&~red[1:-7])
            if len(xx):
                used=[]
                for j in rng.permutation(len(xx))[:120]:
                    x,y=int(xx[j]),int(yy[j])
                    if y>h-15 or any(abs(x-other)<21 for other in used):continue
                    used.append(x)
                    length=min(h-y-4,r.randint(9,31))
                    col=out.getpixel((x,y))[:3]
                    q=x+r.choice((-1,0,0,1))
                    d.line((x,y,q,y+length),(*col,184),2)
                    d.ellipse((q-1,y+length-2,q+1,y+length+1),(*col,209))
                    if len(used)>=min(7,drips):break
        return out


def picture(p,what,accent):
    L=p.pen;O=p.oval; r=p.r
    if what=='roo':
        # Drooping round head, two long ears and a little scarf.
        L(50,69,32,36,30,14,36,9,54,19,76,54)
        L(123,51,149,15,164,11,165,31,150,67)
        L(44,26,59,45,61,54,46,39,44,26,width=5,c=accent)
        L(136,52,157,23,149,48,137,60,c=accent,width=4)
        O(101,104,71,55,4,ang=.043)
        for x in (71,134):
            O(x,100,6,9,width=6);L(x-1,101,x+1,98,width=5)
        O(103,120,8,4,width=5)
        L(103,122,104,130,112,133,119,129)
        L(104,130,96,134,87,130)
        L(41,111,32,114,44,118,29,122,width=2,c=accent)
        L(157,110,166,114,155,119,172,119,c=accent)
        L(44,145,61,153,121,162,159,149,140,170,72,166,44,145,c=accent,width=4)
        L(51,154,19,178,28,158,12,151,43,146,61,157,c=accent)
        L(61,161,47,186,53,190,75,173,78,191,132,194,130,173,152,186,159,179,144,165)
        L(90,175,117,177,109,189,95,187,90,175,width=2)
    elif what=='noodles':
        O(98,104,78,22,4)
        L(20,104,32,141,48,163,68,174,129,173,150,162,167,134,176,104,width=4)
        L(67,174,63,185,135,184,129,174)
        L(39,119,61,95,78,114,92,99,110,117,134,96,142,116,151,108,c=accent)
        for i in range(3):
            x=51+25*i; L(x,75,x-8,57,x+4,33,x-3,18,width=2)
        L(128,103,163,10,167,10,134,109)
        L(136,100,189,17,195,23,143,102)
        L(78,137,118,136,116,158,78,158,78,137,c=accent)
        for x in (85,95,105):L(x,138,x,157,c=accent,width=2)
    elif what=='clock':
        L(48,185,59,53,70,53,71,38,97,10,133,37,134,50,149,51,161,188,48,185)
        L(57,52,151,50,134,59,72,61,53,58)
        O(99,98,32,32,4);L(99,71,98,99,120,106,width=5,c=accent)
        L(39,188,174,189,194,196,7,195)
        for x in range(72,143,14):L(x,138,x-2,175,width=4)
        for u in (0,pi*.5,pi,1.5*pi):
            L(99+cos(u)*23,98+sin(u)*23,99+cos(u)*30,98+sin(u)*30,width=4)
    elif what in ('ticket','board'):
        L(11,51,169,34,178,80,170,85,184,93,192,148,23,166,14,123,22,115,14,108,11,51)
        L(18,79,174,62,c=accent);L(20,139,184,121,c=accent)
        for i in range(45,145,12):L(129+i*.1,i,130+i*.1,i+6,width=2)
        for i in (35,41,52,56,61,72,80,91,114,123):
            L(i,150-i*.1,i,158-i*.1,width=r.randint(2,4))
        if what=='ticket':
            L(35,94,52,92,44,128,60,93,76,91,67,124)
            O(99,103,13,17,c=accent)
            L(147,78,151,113,164,112,173,96,168,85,150,78)
        else:
            for i in range(4):
                x=36+i*36
                L(x,87,x+4,116);L(x+10,87,x+12,111);L(x+17,85,x+18,115);L(x-2,110,x+26,93,c=accent)
    elif what=='radio':
        L(20,61,168,57,187,154,23,162,14,58,20,61,9,45,176,44,188,154)
        L(72,42,160,9,102,44)
        O(158,10,5,4)
        O(70,111,39,36,4);O(70,110,30,26,2);O(70,110,9,9,5)
        for y in range(94,131,6):L(52,y,88,y-7,width=1)
        L(119,78,158,77,163,101,121,102,119,78,c=accent)
        L(134,80,136,99,c=accent,width=5)
        for x in (130,158):O(x,128,9,10)
        for y in (171,180,191):L(36,y,150,y-3,width=1)
    elif what=='laundry':
        L(4,32,107,67,198,34,width=4)
        L(63,55,83,54,90,66,113,70,129,57,149,60,176,85,155,108,140,98,148,168,56,174,63,101,45,114,22,91,63,55)
        for x in (70,137):
            L(x,43,x+3,63,width=5,c=accent)
            L(x-4,48,x-2,69,width=2,c=accent)
        O(98,126,25,24,c=accent)
        L(87,123,96,139,112,112,c=accent)
        for i in (57,69,125,143):L(i,177,i-2,r.randrange(184,200),c=accent)
    elif what=='book':
        L(8,46,62,41,96,57,132,39,191,44,183,153,142,150,96,167,44,157,16,160,8,46)
        L(3,67,6,170,48,164,90,174,103,174,148,159,192,165,196,63)
        L(96,59,96,164,width=5)
        for i in range(5):
            L(26,61+i*17,r.randrange(53,75),66+i*17,width=2)
            L(119,65+i*17,r.randrange(143,176),58+i*17,width=2)
        L(154,39,147,108,158,96,166,109,169,43,c=accent,width=5)
    elif what=='box':
        L(16,61,84,29,178,45,186,137,121,181,28,155,16,61,111,85,179,45)
        L(111,85,121,181)
        L(49,45,144,63,149,105,157,94,157,58,65,38,c=accent)
        L(39,86,89,102,92,141,44,129,39,86)
        L(52,104,71,111,width=4);L(57,117,84,125,width=3)
        for i in range(4):L(130+i*9,149-i*6,132+i*9,137-i*6,width=2)
    elif what=='hand':
        L(58,178,50,146,29,118,12,91,19,85,54,105,34,35,42,30,67,86,65,17,75,11,88,75,94,8,104,9,108,74,132,18,139,26,137,107,134,138,126,164,124,191,74,193)
        for i in range(4):L(63,116+i*12,121,96+i*12,width=2)
        L(75,118,89,115,91,99,100,100,100,113,115,111,118,121,103,124,104,140,94,140,91,125,76,127,75,118,c=accent,width=5)
    elif what=='boat':
        L(7,125,95,147,194,111,156,155,52,170,7,125,width=4)
        L(37,129,97,35,157,122,94,146,37,129)
        L(36,130,54,90,78,98,61,80,38,126)
        L(95,35,94,147,68,124,93,39,c=accent)
        L(92,38,81,16,141,24,101,34,c=accent)
        for i in range(3):L(21+i*19,176+i*9,141+i*11,167+i*8,width=2)
    elif what=='plane':
        L(12,77,191,18,116,154,86,121,61,157,65,102,12,77,width=4)
        L(65,103,191,18,82,115,62,158,75,111,114,153)
        L(31,77,147,40,c=accent,width=2)
        for i in range(5):L(10+i*9,188-i*7,15+i*9,184-i*7,c=accent)
    elif what=='bike':
        for x in (46,153):O(x,129,35,34,4);O(x,129,4,4)
        L(46,129,79,82,103,128,46,129,77,82,137,78,103,128,76,67)
        L(153,129,124,45,156,40);L(62,69,94,65,width=6,c=accent)
        O(103,127,11,12);L(89,87,115,107,127,82,c=accent)
    elif what=='track':
        for a in (0,9,18):
            O(100,60,71-a,37-a,start=180,end=360)
            L(29+a,60,29+a,145);L(171-a,59,171-a,145)
            O(100,145,71-a,37-a,start=0,end=180)
        L(136,131,187,131,187,140,136,140,136,131,c=accent,width=4)
        L(99,70,100,138);O(99,105,21,19)
    elif what=='wave':
        for i in range(3):
            u=14;v=90+i*28
            L(*[q for j in range(32) for q in (u+5.5*j,v+8*sin(j*.62))])
        O(121,60,29,22,c=accent,ang=-.4)
        L(150,64,165,42,175,18,186,37,c=accent)


def slip(p,x,y,w,h,skew=0):
    # A ragged scrap pinned over another person's pencilled note.
    d=p.d;r=p.r
    pts=[(x,y+skew),(x+w-5,y),(x+w,y+h-14)]
    for a in range(x+w-14,x,-17):
        pts.append((a,y+h+r.randint(-9,2)+int(skew*(x+w-a)/w)))
    pts=[(u*2,v*2) for u,v in pts]
    d.polygon([(u+5,v+7) for u,v in pts],(48,39,31,146))
    d.polygon(pts,'#bcb198')
    for yy in range(y+48,y+h-11,39):
        d.line((2*x+8,2*(yy+skew),2*(x+w)-13,yy*2),'#837f71',2)
    for _ in range(210):
        u,v=r.randint(x+3,x+w-12),r.randint(y+7,y+h-10)
        d.line((u*2,v*2,u*2+r.randrange(1,16),v*2-1),r.choice(('#a59a84','#cfc3a8')),r.randint(1,4))
    for a,b in ((x+7,y+skew+2),(x+w-62,y)):
        d.polygon([(a*2-8,b*2-6),(a*2+88,b*2-15),(a*2+92,b*2+20),(a*2,b*2+28)],'#938466')

def board(i,entry,narrow=False):
    motif,a,b,c=entry
    p=Pen(4720+i+333*narrow)
    r=p.r
    blood=i in (RED_HALLS if narrow else RED_ROOMS)
    ink=INK if i%3 else '#312722'
    steel='#2a373b'
    reply=WINE if blood else steel
    # Old adhesive, rubbed-out marks or a torn corner on quiet walls.
    # These rooms have no legible story text.
    if not narrow and not a:
        p.move(0,0,1,(75,64,49,96))
        if i in (5,11):
            for _ in range(36):
                x=r.randint(210,519);y=r.randint(23,163)
                p.pen(x,y,x+r.randrange(26,192),y+r.randrange(-6,8),width=r.uniform(1,3))
        elif i==14:
            for j in range(5):
                x=779+j*12
                p.pen(x,63,x-7,82,x-18,159+r.randrange(-26,50),width=(2 if j==4 else 5),c=(87,37,27,144))
        else:
            for x,y in ((95,40),(292,29),(101,194)):
                for k in range(3):
                    p.pen(x+k,y+k*4,x+31+k,y+k*3-4,width=3)
        return p.age()
    if not narrow:
        if i==1:
            p.row(33,59,a,78,ink,0,-2,825)
            p.row(244,147,b,56,steel,1,1,669)
            p.row(392,219,c,60,DRY,0,1.8,581)
        elif i==3:
            p.row(95,88,a,72,steel,0,3.1,612)
            p.row(205,188,b,74,INK,0,1.7,802)
        elif i in (4,7,12):
            x={4:117,7:422,12:49}[i]
            slip(p,x,19,493,211,12)
            p.row(x+28,77,a,54,steel,0,1.45,453)
            p.row(x+34,159,b,49,INK,1,2,437)
            if i==4:
                p.row(560,206,c,69,WINE,0,5.7,454)
                p.pen(153,175,382,142,176,160,c=DRY,width=2)
            if i==12:
                p.row(587,126,c,61,ink,0,-2.5,410)
                p.pen(558,47,633,40,878,73,c='#514437',width=2)
        elif i==6:
            p.row(45,154,a,81,WINE,0,4.8,920)
        elif i==9:
            p.row(22,63,a,77,ink,0,-1,817)
            p.row(272,190,b,85,DRY,1,3.2,701)
        elif i==10:
            p.row(42,64,a,64,ink,0,3,654)
            p.row(131,140,b,57,ink,0,4,517)
            p.row(377,209,c,58,WINE,0,2.7,615)
        else:
            p.row(62,71,a,73,steel,1,.9,698)
            p.row(101,168,b,51,ink,0,3.5,338)
            p.row(399,174,c,69,DRY,0,-4,588)
    elif i==15:
        p.row(65,52,a,71,CHALK,1,-1,840)
        p.row(121,127,b,59,MILK,0,.8,801)
        p.row(393,223,c,78,'#d6a184',0,3.4,600)
    elif i in (2,3,11):
        # Different pieces of paper: shift handoff, reader log and triage.
        x={2:46,3:187,11:84}[i]
        slip(p,x,16,660,219,10)
        p.row(x+28,70,a,56,INK,1,1,599)
        p.row(x+38,126,b,54,steel,0,.6,587)
        p.row(x+44,191,c,57,DRY if i!=3 else ink,0,.84,596)
        if i==11:p.pen(130,203,648,168,472,189,c=DRY,width=3)
    elif i in (4,7,8,12,14):
        hand=0 if i%3 else 1
        if i==7:ink,reply=CHALK,MILK
        p.row(21,62,a,76,ink,hand,2.35,881)
        p.row(36,147,b,57,ink,hand,3.15,692)
        p.row(312 if i%2 else 211,212,c,70,reply,1-hand,2.25,687)
    elif i in (1,9,10,13):
        # The second hand wrote into the margin, often days later.
        p.row(22,88,a,76,ink,0,3.8,681)
        p.row(92,177,b,64,ink,0,4.1,566)
        p.row(585,181,c,53,DRY if i in (9,13) else steel,1,-4,429)
        p.pen(564,197,511,205,463,210,479,203,c='#514035',width=2)
    else:
        p.row(85,48,a,75,ink,1,-.7,819)
        p.row(40,149,b,63,steel,0,2.4,746)
        p.row(221,218,c,67,reply,0,1.7,756)
    return p.age(1024,256,6 if blood else 0)

@lru_cache(None)
def paints_list():
    return [(f'scare_story{i:02d}',board(i,r)) for i,r in enumerate(ROOMS,1)]+[
            (f'scare_echo{i:02d}',board(i,r,True)) for i,r in enumerate(CORRIDORS,1)]
def paints():
    yield from paints_list()


# Mount only on exposed, solid masonry on the indicated face of the room.
# Sizes are in Source units. A normal mark sits around the standing eye line.
ELIGIBLE=set('inside brick ws_brick stone concrete silver iron plaster lv_clay lv_stair lv_limestone tile shutters wr_pool wr_wet wr_zinc so_foyer so_pier uc_ceramic ws_riser ws_seagreen refectory_base'.split())
GROUPS=('', 'admin east_gate','swim','hall','community','dx','act','b a c','lib',
          'd f e','g xy1 xy2','hospital','zcant','dc zc','ht','north_field finale')
def walls(s,extra=()):
    for o in s.boxes:
        if o.owner or hasattr(o,'quad') or str(o.group).startswith('xd_shelter_') or o.group in ('wayfinding','cordon','alarm','detour','resupply','closures'):continue
        l,b,z,r,t,h=o.b
        if h-z<38:continue
        for f in range(4):
            name=o.mats[f].split('/')[-1].split('__')[0]
            if name not in ELIGIBLE and not name.startswith(('wc_lime','wc_flat','wr_lime')+extra):continue
            a=(l,r,b,t)[f]
            left,right=(b,t) if f<2 else (l,r)
            if right-left<67:continue
            yield f,1 if f%2 else -1,a,left,right,z,h,name,o.group

def free_probe(s):
    boxes=[o.b for o in s.boxes if not getattr(o,'base',False) and not (o.owner and o.owner.get('classname')=='info_changelevel')]
    for p in s.props:
        x,y,z=p['origin']
        boxes.append((x-25,y-25,z,x+25,y+25,z+83))
    l,b,z,r,t,h=np.asarray(boxes).T
    def free(x,y,w,f,H,half=22,depth=44):
        ax=(1 if f==1 else -1 if f==0 else 0)
        ay=(1 if f==3 else -1 if f==2 else 0)
        X=x+ax*(depth+.5);Y=y+ay*(depth+.5)
        u,v=(depth,w) if ax else (w,depth)
        return not np.any((l<X+u)&(r>X-u)&(b<Y+v)&(t>Y-v)&(h>H-half)&(z<H+half))
    return free

def attach(s,x,y,H,f,w,h,m):
    from source import normal
    u,v,_=normal(f)
    return s.skin(x-abs(v)*w+min(u,0),y-abs(u)*w+min(v,0),H-h,
                  x+abs(v)*w+max(u,0),y+abs(u)*w+max(v,0),H+h,m,(f,),'fit')

def story(s):
    from math import dist
    from scipy.spatial import cKDTree
    groups=GROUPS[s.chapter].split()
    site={2:2,5:1,7:1,9:0,11:1,12:1,13:1}.get(s.chapter,0)
    target=[t for t in s.tasks if t['sector']==s.chapter][site]['pos']
    if s.chapter==8:
        # The library's reading-room walls are not generic plaster. Use
        # the north side of the actual ground-floor stair enclosure.
        x,y,H=-1931,2398,72
        if free_probe(s)(x,y,80,3,H,22,87):
            attach(s,x,y,H,3,80,20,'scare_echo08')
            s.pools.append((x,y+86,H+30,(33,28,19),173))
            return dict(wall=(x,y,H),face=3,view=(x,y+165,6),building='lib',finish='ei_read_6')
    if s.chapter==15:
        # Out of the flat centre. This is the back of the *physical*
        # west stand on the way to the southern can at the bleachers.
        for u in (1190,1006,816,694):
            if free_probe(s)(-3098,u,90,0,67,23,75):
                attach(s,-3098,u,67,0,90,22,'scare_echo15')
                return dict(wall=(-3098,u,67),face=0,view=(-3270.,float(u),3.),building='north_field',finish='stone')
        target=s.scavenge['radio']
    path=np.asarray(s.course)
    dist0=np.r_[0.,np.linalg.norm(np.diff(path,axis=0),axis=1).cumsum()]
    pts=np.array([np.interp(np.arange(0,dist0[-1],57),dist0,c) for c in path.T]).T
    pts=np.vstack([pts,target])
    tree=cKDTree(pts)
    candidates=[]
    for f,sign,a,l,r,z,h,m,group in walls(s):
        if r-l<135:continue
        mid=(l+r)/2
        ctr=(a,mid,z+18) if f<2 else (mid,a,z+18)
        for i in tree.query_ball_point(ctr,420+(r-l)/2):
            x,y,H=eye=pts[i]
            d,u=(x,y) if f<2 else (y,x)
            front=(d-a)*sign
            if front<81 or front>359 or H+95<z or H+34>h:continue
            w=min(104,int((r-l-7)//2))
            half=w//4
            height=round(max(z+half+2,min(h-half-2,H+67)))
            if not 40<height-H<91 or height+half>h-1:continue
            for dx in (0,91,-91):
                k=round(max(l+w+3,min(r-w-3,u+dx)))
                if abs(u-k)>149:continue
                X,Y=(a,k) if f<2 else (k,a)
                score=abs(height-H-67)*3+abs(front-184)*.5+abs(u-k)*.76+(104-w)*.47
                score+=min(590,dist((X,Y,H),target)*.14)+min(150,abs(target[2]-H)*.7)
                if group not in groups:score+=630
                if m in ('stone','iron','silver','lv_clay'):score+=48
                candidates.append((score,X,Y,height,f,w,half,m,group,tuple(eye)))
    test=free_probe(s)
    for score,x,y,H,f,w,h,m,group,eye in sorted(candidates):
        if not test(x,y,w,f,H,h+1,62):continue
        if any(hypot(t['panel'][0]-x,t['panel'][1]-y)<95 and abs(t['panel'][2]-H)<85 for t in s.tasks if t.get('panel')):continue
        attach(s,x,y,H,f,w,h,f'scare_echo{s.chapter:02d}')
        s.pools.append(((x+eye[0])*.5,(y+eye[1])*.5,H+32,(32,25,17),176))
        return dict(wall=(x,y,H),face=f,view=tuple(map(float,eye)),building=group,finish=m)
    return None

