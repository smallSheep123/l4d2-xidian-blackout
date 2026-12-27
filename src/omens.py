"""Original scratch lettering and paper scenes. No sampled handwriting or decals."""
from math import sin, cos, pi, hypot
from random import Random
from PIL import Image, ImageDraw, ImageFont
import numpy as np


# Pen strokes, in a loose 100-unit writing square. Each two-digit pair gives x,y.
# Repeated characters use fresh trajectories, bristle streaks and pressure.
STROKES={
    "别":"1017 1339/1219 4409 3940/1438 4040/0858 3650 4851 4088 2982/2740 2158 1269 0386/6319 5966/8505 8184 7789 6577",
    "替":"1020 4417/0635 4730/3104 2530 0449/2932 4241/5720 8815/5231 9229/7101 6830 5348/7130 9847/2454 2394/2654 7350 7293/2769 6666/2591 7286",
    "他":"3103 2118 0444/2130 1688/3052 8040 7462 6959/4409 3880 4778 8891 9580/6310 5971",
    "答":"2103 0719/1720 4310/2321 3230/6203 5219/6015 9310/7016 7828/5028 2839 0458/5029 9353/3356 6652/2568 3095/3168 7863 7390/3089 7390",
    "到":"0719 5510/3116 1039 4735/4025 5538/2650 2581/1059 4452/0786 5272/6324 6063/8505 8395 7080",
    "多":"3900 2717 1426/3415 6905 3827 0739/3021 4734/6729 4349 2359/5150 8240 7159 5581 1696/3359 5173",
    "了":"1020 4907 8520 5138/4241 5147 4973 3989 2078",
    "一":"0456 3749 8744 9845",
    "个":"5502 4131 0749/5131 9760/5143 4689",
    "人":"5405 4436 2668 0393/4634 6065 7791 9489",
    "没":"1313 2418/0235 1739/0964 1284 2749/4527 4610 7211 7030 8728/4445 8140 7256 5182 2989/4555 6474 9385",
    "有":"1025 8520/4902 3335 0359/3741 3193/3642 7536 7494 6184/3657 6954/3572 7270",
    "七":"0452 2544 8824/4404 4173 4887 8087 9476",
    "楼":"0331 3025/1805 1592/1633 0358/2138 3148/4109 5119/8410 7522/3628 9122/6402 6041/5927 3446/6729 9042/5844 4168 6677 8792/7852 6674 3694/2959 9855",
    "听":"0518 1055/0718 3616 3254/1053 3353/8410 5121 4762 3487/4842 9335/7241 6989",
    "见":"2113 1759/2115 7210 7162/4830 4149 3167 0690/5254 5277 6587 8791 9771",
    "点":"4603 4238/4821 7915/2237 2258/2638 8133 7659/2457 7760/1770 0386/3369 3991/5466 6387/7768 9290",
    "名":"3610 1329/3117 7609 5541 0758/2531 3938/2959 2992/2957 8250 7385/3087 7385",
    "回":"0909 0988/1012 8910 8592/1088 8991/3131 2959/3031 6227 6160/3159 6160",
    "头":"2408 3721/0924 2736/0852 9444/6205 5359 3876 0990/5358 9084",
    "里":"1810 1948/2011 7805 7849/2029 7423/2049 8043/4812 4687/1670 8264/0489 9385",
    "面":"0614 8908/4713 3630/1134 1187/1232 8627 8390/3534 3489/6532 6389/3548 6546/3268 6464/1490 8387",
    "吗":"0719 0758/0619 3216 3054/0959 3353/4110 7910 6952/4926 4351 9450 7892 6680/3571 7866",
    "无":"1819 7316/0643 8840/4518 3855 2767 0792/5350 5175 5986 8690 9580"
}
CHALK=(241,231,194)
RUST=(129,27,19)
COAL=(38,29,24)
BLUE=(32,39,47)


class Ink:
    def __init__(self,w,h,key,col=COAL):
        self.im=Image.new("RGBA",(w,h),(*col,0))
        self.r=Random(key)
        self.d=ImageDraw.Draw(self.im)
        self.key=key
        self.base=col

    def stroke(self,path,col,width,opacity=248):
        r=self.r
        for p,q in zip(path,path[1:]):
            x,y=p
            dx,dy=q[0]-x,q[1]-y
            n=max(2,round(hypot(dx,dy)/7))
            u=r.uniform(-.14,.14)
            prev=p
            for i in range(1,n+1):
                t=i/n
                shift=t*(1-t)*u
                end=(x+t*dx+dy*shift+r.uniform(-1,1),y+t*dy-dx*shift+r.uniform(-1,1))
                a=round(width*(.55+.58*sin(t*pi))*r.uniform(.72,1.11))
                self.d.line((prev,end),(*col,opacity),max(a,1))
                prev=end
            # Individual dry bristles, including short run-on marks.
            for _ in range(round(width*.5)):
                t=r.uniform(0,.66); T=r.uniform(t+.1,1.14)
                ox,oy=r.gauss(0,width*.36),r.gauss(0,width*.36)
                self.d.line((x+dx*t+ox,y+dy*t+oy,x+dx*T+ox,y+dy*T+oy),
                            (*col,r.randint(opacity//3,opacity)),1)

    def word(self,s,x,y,size,col,weight=.057,vertical=False,spacing=1,opacity=246):
        r=self.r
        for i,ch in enumerate(s):
            a=r.uniform(-.17,.18)
            scale=size*r.uniform(.91,1.08)/100
            off=i*spacing*size
            m=x+(0 if vertical else off)+r.uniform(-.04,.04)*size
            n=y+(off if vertical else 0)+r.uniform(-.09,.09)*size
            def project(pair):
                u,v=int(pair[:2])-50,int(pair[2:])-50
                return (m+scale*(u*cos(a)+v*sin(a)),n+scale*(v*cos(a)-u*sin(a)))
            for stroke in STROKES[ch].split('/'):
                self.stroke([project(p) for p in stroke.split()],col,
                            size*weight*r.uniform(.78,1.18),opacity)

    def finish(self,size):
        w,h=self.im.size
        rng=np.random.default_rng(sum(map(ord,self.key)))
        f=np.array(self.im,dtype='float32')
        rough=rng.random((h,w))
        wear=np.array(Image.fromarray(rng.random((h//7,w//7),dtype='float32')).resize((w,h)))
        if self.key=='time':
            f[...,3]*=np.clip(.95+.12*rough+.08*wear,.77,1)
        else:
            f[...,3]*=np.clip(.5+rough*.51+wear*.49,.2,1)
            f[...,3][rough<.11]=0
        f[...,:3]+=rng.normal(0,6,(h,w,1))
        out=Image.fromarray(np.clip(f,0,255).astype('uint8')).resize(size,Image.Resampling.LANCZOS)
        # Bleed ink colours into transparent texels before generating mipmaps.
        # The edge colour stays local even for the paper on a dark wall.
        a=out.getchannel('A')
        backing=Image.new('RGB',size,self.base)
        mask=a.point(lambda p: 255 if p>=4 else 0)
        backing.paste(out.convert('RGB'),mask=mask)
        backing.putalpha(a)
        return backing


def _palm(f):
    # Contour ridges, broken finger pads and two shallow creases.
    r=f.r
    for x,y,w,h,a in [(425,326,98,94,-.19),(321,307,31,74,-.7),
                        (361,199,22,65,-.26),(419,175,24,76,-.09),
                        (473,194,21,68,.06),(520,230,18,55,.22)]:
        for j in range(4,h,3):
            start=r.uniform(0,2*pi)
            path=[]
            for i in range(58):
                b=start+i*.119
                u=w*j/h*cos(b)+r.uniform(-1,1)
                v=j*sin(b)
                path.append((x+u*cos(a)+v*sin(a),y-u*sin(a)+v*cos(a)))
            f.d.line(path,(*RUST,r.randint(85,205)),r.choice([2,3,4]))
    for i in range(25):
        x,y=r.gauss(423,36),r.gauss(392,17)
        f.d.line((x,y,x+8,y+r.uniform(8,76)),(*RUST,r.randrange(46,146)),r.randint(1,5))
    for _ in range(640):
        x,y=r.gauss(438,71),r.gauss(328,55)
        f.d.line((x,y,x+1,y+1),(*RUST,r.randrange(55,220)),r.randint(1,3))


def _sheet():
    f=Ink(640,640,"time",(191,172,126))
    d,r=f.d,f.r
    edge=[(69,34),(551,44),(574,575),(525,585)]
    edge += [(x,r.randint(576,586)) for x in range(519,62,-10)]
    d.polygon(edge,(211,200,169,255))
    head=ImageFont.truetype('simhei.ttf',51)
    body=ImageFont.truetype('simkai.ttf',30)
    num=ImageFont.truetype('STXINGKA.TTF',39)
    d.text((315,87),"值 夜 表",COAL,font=head,anchor='mm')
    for x in [111,252,379,534]:
        d.line((x,130,x+3,493),COAL,2)
    for j in range(8):
        d.line((110,130+j*52,535,131+j*52),COAL,2)
    for i,word in enumerate(['日期','值班人','巡查时间']):
        d.text(([182,319,455][i],157),word,COAL,font=body,anchor='mm')
    for j in range(6):
        y=206+52*j
        d.text((182,y),'11月'+str(j+7)+'日',COAL,font=body,anchor='mm')
        d.text((458+r.randint(-6,5),y+r.randint(-4,3)),'03:17',BLUE,font=num,anchor='mm')
    for x in [173,454]:
        d.polygon([(x-40,18),(x+37,11),(x+44,60),(x-39,70)],(164,142,101,230))
    f.stroke([(91,91),(227,212),(395,349),(541,526)],RUST,17,225)
    f.stroke([(512,78),(311,312),(113,558)],RUST,17,227)
    f.word("无人",369,534,75,RUST,.07)
    f.stroke([(321,567),(511,564)],RUST,4)
    return f.finish((512,512))


def textures():
    out={}
    f=Ink(1056,320,"roll",CHALK)
    f.word("别替他答到",154,158,174,CHALK,.052,opacity=79,spacing=1.06)
    f.word("别替他答到",146,163,191,CHALK,.049,spacing=.99)
    f.stroke([(62,267),(281,249),(496,269)],CHALK,5,162)
    f.stroke([(622,264),(931,237),(689,269),(961,247)],CHALK,7)
    out['scare_roll']=f.finish((1024,256))
    f=Ink(1024,512,"count")
    _palm(f)
    for i in range(6):
        x=76+139*i+f.r.randint(-9,8)
        y=f.r.randint(232,270)
        for line in [[(9,6),(98,-1)],[(58,4),(54,127)],[(58,56),(99,49)],
                     [(16,59),(21,126)],[(0,128),(115,119)]]:
            f.stroke([(x+u+f.r.uniform(-7,5),y+v+f.r.uniform(-8,8)) for u,v in line],COAL,9)
    f.stroke([(947,233),(925,399)],RUST,14)
    f.word("多了一个人",155,126,155,COAL,.055,spacing=1.15)
    out['scare_count']=f.finish((1024,512))
    f=Ink(520,800,"steps",RUST)
    f.word("没有七楼",257,122,171,RUST,.062,True,1.08)
    for b,r in [(-1,125),(1,131)]:
        f.stroke([(251+(r+7*sin(k*.4))*cos(k*.14+b),490+101*sin(k*.14+b)) for k in range(47)],RUST,6)
    f.stroke([(100,624),(289,475),(453,323)],RUST,12)
    out['scare_steps']=f.finish((512,1024))
    f=Ink(1200,400,"name")
    f.word("听见点名",104,133,151,COAL,.052,spacing=1.02)
    f.word("别回头",700,193,175,COAL,.062,spacing=1.08)
    f.stroke([(66,272),(428,236),(614,258),(1150,313)],RUST,13)
    f.stroke([(661,288),(1079,336)],RUST,4)
    out['scare_name']=f.finish((1024,512))
    out['scare_time']=_sheet()
    f=Ink(1120,320,"door")
    f.word("里面有人",135,139,204,COAL,.049,spacing=1.06)
    for i in range(9):
        y=46+22*i
        f.stroke([(661,y+24),(897,y-12),(690,y+50)],COAL,f.r.uniform(4,13),177)
    f.word("吗",988,200,145,RUST,.065)
    out['scare_door']=f.finish((1024,256))
    return out

