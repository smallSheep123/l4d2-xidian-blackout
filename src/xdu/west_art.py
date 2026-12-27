"""Original sports surfaces. All measurements derive from the dimensions of a court."""
import random,math
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from materials import font

def grain(im,seed,rms=11,vein=1):
    """Baked mottling from wet patches, rubber aggregate and tread marks."""
    rng=np.random.default_rng(seed)
    w,h=im.size
    def haze(x,y):
        a=rng.normal(128,29,(y,x)).clip(0,255).astype('uint8')
        return np.asarray(Image.fromarray(a).resize((w,h),Image.Resampling.BICUBIC),np.int16)-128
    A=rng.normal(0,rms,(h,w)).astype(np.int16)
    for period,k in ((14,.19),(41,.22),(159,.29),(360,.27)):
        A+=np.int16(haze(max(4,w//period),max(4,h//period))*k*vein)
    data=np.int16(im)+A[:,:,None]
    return Image.fromarray(data.clip(0,255).astype('uint8'))

def wear(im,seed,N):
    w,h=im.size;d=ImageDraw.Draw(im,'RGBA');r=random.Random(seed)
    for i in range(N):
        x=r.randint(0,w);y=r.randint(0,h)
        for _ in range(r.randint(2,11)):
            rr=r.randint(1,5)
            x+=r.randint(-12,12);y+=r.randint(-4,7)
            d.ellipse((x,y,x+rr,y+rr//2+1),fill=r.choice([(19,22,24,62),(218,192,161,54),(94,68,35,100)]))
        if i%12==0:d.line((x-3,y,x+14,y-4),fill=(30,21,18,68),width=2)

def run():
    # 4,032 by 6,576 HU. 9 lanes on the home straight, two vestigial
    # green wedges inside the north bend, stagger and relay markers.
    w,h=2016,3288
    im=Image.new('RGB',(w,h),'#49776e');d=ImageDraw.Draw(im)
    red='#934737';edge='#cdbfa0';dark='#743c36'
    cx,cy=w//2,h//2
    def ring(r,c,n):
        # A circular end on each of the two parallel straights
        d.arc((cx-r,cy-ry-r,cx+r,cy-ry+r),180,360,fill=c,width=n)
        d.arc((cx-r,cy+ry-r,cx+r,cy+ry+r),0,180,fill=c,width=n)
        for j in (-1,1):d.line((cx+j*(r-n//2),cy-ry,cx+j*(r-n//2),cy+ry),fill=c,width=n)
    # Slightly offset straight lengths stand in for the apron behind each goal.
    ry=745
    d.rounded_rectangle((98,9,w-98,h-9),910,fill=red)
    d.rectangle((92,517,335,h-382),fill=red)
    d.rectangle((w-336,530,w-92,h-475),fill=red)
    for i in (-1,1):
        d.polygon([(cx+i*58,cy-ry-630),(cx+i*438,cy-ry-311),(cx+i*65,cy-ry-311)],fill='#465e45')
    for n in range(10):
        rr=707+n*21
        ring(rr+1,dark,3);ring(rr,edge,2)
        if n==9:continue
        x=cx-rr-11
        for j in range(6):
            a=math.pi*(1.06+.112*j+n*.008);A=math.pi*(.02+.104*j+n*.01)
            for u,b in ((a,-ry),(A,ry)):
                p=[(cx+l*math.cos(u),cy+b+l*math.sin(u)) for l in (rr,rr+21)]
                d.line(p,fill=('#d9c382','#6f8c9d')[j%2],width=3)
        d.line((x-11,cy+ry,x+12,cy+ry),edge,3)
        d.text((x,cy+ry+18),str(n+1),font=font(22),fill=edge,anchor='mm')
        d.line((cx+rr,cy-ry,cx+rr+23,cy-ry),edge,4)
        for j in range(-ry,ry,135):
            d.polygon([(x-6,cy+j),(x,cy+j-12),(x+6,cy+j)],fill='#cc9b50')
            d.rectangle((cx+rr+2,cy+j-1,cx+rr+8,cy+j+2),fill='#eddcc5')
    for n in (-1,1):
        d.line((cx+n*685,cy-ry-131,cx+n*685,cy+ry+129),fill='#bcb39a',width=4)
        for j in range(-2,3):d.line((cx+n*918,cy+j*275,cx+n*935,cy+j*275),fill='#c1bfa5',width=6)
    wear(im,7403,4022)
    return grain(im.resize((2048,4096)),7012,13,.84)

def turf():
    w,h=1320,1992
    im=Image.new('RGB',(w,h),'#455d37');d=ImageDraw.Draw(im)
    for y in range(36,h,180):d.rectangle((0,y,w,y+90),'#4a643e')
    white='#dddcbf';x=w//2
    d.rectangle((38,41,w-39,h-42),outline=white,width=3)
    d.line((38,h//2,w-38,h//2),white,3)
    d.ellipse((x-167,h//2-167,x+167,h//2+167),outline=white,width=3)
    d.ellipse((x-4,h//2-4,x+4,h//2+4),fill=white)
    for k in (-1,1):
        y=h//2-k*954
        for a,b in ((368,302),(168,101)):
            p,q=sorted((y,y+k*b));d.rectangle((x-a,p,x+a,q),outline=white,width=3)
        d.ellipse((x-4,y+k*202-4,x+4,y+k*202+4),fill=white)
        d.arc((x-166,y+k*202-166,x+166,y+k*202+166),38 if k>0 else 218,142 if k>0 else 322,fill=white,width=3)
        for j in (-1,1):
            u=x+j*621
            ang={(1,1):90,(-1,1):0,(1,-1):180,(-1,-1):270}[j,k]
            d.arc((u-21,y-21,u+21,y+21),ang,ang+90,fill=white,width=3)
    wear(im,98,1857)
    return grain(im.resize((1024,2048)),219,12,.73)

def court(sport,coating=None):
    w,h=512,1024
    dark='#314d70' if sport=='tennis' else '#476f62'
    im=Image.new('RGB',(w,h),coating or dark);d=ImageDraw.Draw(im);line='#dfd5bc'
    d.rectangle((34,66,478,958),outline=line,width=4)
    d.line((34,512,478,512),line,3)
    if sport=='basket':
        d.ellipse((204,460,308,564),outline=line,width=4)
        for k in (-1,1):
            y=512+446*k
            z=y-k*182
            d.rectangle((181,min(y,z),331,max(y,z)),fill='#924f3d',outline=line,width=3)
            d.ellipse((201,z-55,311,z+55),outline=line,width=3)
            c=y-k*49
            d.arc((52,c-204,460,c+204),180 if k>0 else 0,360 if k>0 else 180,fill=line,width=4)
            for t in (-1,1):
                d.line((256+203*t,y,256+203*t,c),line,3)
                for i in range(4):d.line((256+76*t,y-k*(64+25*i),256+87*t,y-k*(64+25*i)),line,3)
    elif sport=='tennis':
        for x in (91,421):d.line((x,66,x,958),line,3)
        d.rectangle((91,278,421,746),outline=line,width=3)
        d.line((256,278,256,746),line,3)
    elif sport=='volley':
        d.rectangle((36,372,476,652),outline=line,width=3)
        d.line((36,512,476,512),'#e4bd90',6)
    else:
        for x in (60,452):d.line((x,66,x,958),line,3)
        for y in (115,375,649,909):d.line((34,y,478,y),line,3)
        d.line((256,66,256,375),line,2);d.line((256,649,256,958),line,2)
    wear(im,881,282)
    return grain(im,len(sport)*14,10,.67)

def wire(net=False):
    from .wire_art import sports
    return sports(net)

def paints():
    yield from west_structures()
    yield 'ws_run',run()
    yield 'ws_turf',turf()
    im=Image.new('RGB',(512,1024),'#3e5d3a');d=ImageDraw.Draw(im)
    for y in range(0,1024,128):d.rectangle((0,y,511,y+63),'#3f623d')
    line='#b6b9a0'
    d.rectangle((22,55,490,969),outline=line,width=3)
    d.line((22,512,490,512),line,3)
    d.ellipse((170,426,342,598),outline=line,width=3)
    d.ellipse((252,508,260,516),fill=line)
    for k in (-1,1):
        b=512+k*457
        for w,h in ((123,132),(71,48)):
            y,Y=sorted((b,b-k*h))
            d.rectangle((256-w,y,256+w,Y),outline=line,width=3)
        z=b-k*92
        d.arc((190,z-66,322,z+66),218 if k>0 else 38,322 if k>0 else 142,fill=line,width=3)
        d.ellipse((253,z-3,259,z+3),fill=line)
    wear(im,1873,391)
    yield 'ws_short',grain(im,812,11,.93)
    for n in ('basket','tennis','volley','badminton'):yield 'ws_'+n,court(n)
    yield 'ws_clay',court('tennis','#924e3a')
    yield 'scare_net',wire(False)
    yield 'scare_goalnet',wire(True)
    for i,(name,color,k) in enumerate((('base','#4a7669',14),('hard','#995447',11),('riser','#42708b',15),('step','#857559',13),
                                      ('nose','#c7a650',9),('paint','#872e26',11),('post','#d5d3be',6),('fabric','#cbbe9f',6),
                                      ('shade','#988a76',5),('backdrop','#6f2522',7),('gold','#b99454',11))):
        im=Image.new('RGB',(256,256),color);d=ImageDraw.Draw(im,'RGBA')
        if name in ('shade','fabric','backdrop'):
            for x in range(0,256,64):
                d.line((x,0,x,255),(32,22,16,30),3)
                d.line((x+3,0,x+3,255),(235,217,191,40),1)
        if name in ('riser','step','paint','nose','gold'):
            wear(im,43+i,194)
        yield 'ws_'+name,grain(im,724+i,k,.62)

    im=Image.new('RGB',(256,256),'#acb8aa');d=ImageDraw.Draw(im)
    d.rectangle((4,6,251,248),outline='#5e271e',width=12)
    d.rectangle((77,95,179,194),outline='#86352b',width=10)
    yield 'ws_board',grain(im,32,11,.6)
    im=Image.new('RGBA',(128,128));d=ImageDraw.Draw(im)
    d.ellipse((2,2,125,125),outline='#a23921',width=15)
    yield 'scare_hoop',im
    im=Image.new('RGBA',(128,128));d=ImageDraw.Draw(im)
    for j in range(9):
        x=14*j
        for step in (-1,1):
            d.line((x,1,x*.65+22+step*16,60,x*.54+27,126),'#d3c9ac',3)
    d.line((0,4,127,4),'#96371e',9)
    yield 'scare_basket_net',im
    im=Image.new('RGB',(128,256),'#365778');d=ImageDraw.Draw(im)
    d.rectangle((1,1,126,254),outline='#d0c9bd',width=3)
    d.line((64,1,64,254),'#c7c9bb',2)
    table=grain(im,31,7,.53)
    yield 'ws_table',table
    yield 'ws_table_east',table.transpose(Image.Transpose.ROTATE_90)
    d.rectangle((2,2,125,253),'#4d827d')
    d.line((64,1,64,254),'#c7c9bb',2)
    yield 'ws_table_side',grain(im,216,7,.44).transpose(Image.Transpose.ROTATE_90)
    im=Image.new('RGB',(1024,2048),'#355764');d=ImageDraw.Draw(im)
    for y in range(0,2048,16):
        for x in range(0,1024,16):
            n=(13*x+19*y)%43-21
            d.rectangle((x,y,x+14,y+14),(83+n,129+n,145+n))
    for x in range(113,1024,114):
        d.line((x,64,x,1984),'#263747',9)
        for y in (64,1984):d.line((x-24,y,x+24,y),'#263747',9)
    wear(im,443,1117)
    yield 'ws_swim',grain(im,21,6,1.12)
    im=Image.new('RGB',(1024,128),'#bdb7a3');d=ImageDraw.Draw(im)
    d.rectangle((0,97,1024,128),'#545a53')
    for i in range(8):
        u=33+i*124
        if i in (2,5):
            d.rectangle((u,28,u+55,128),'#232625')
            d.rectangle((u+5,32,u+26,127),'#3d5b62',outline='#b9c5c0')
            d.line((u,24,u+90,24),'#45261f',width=5)
        else:
            d.rectangle((u,32,u+75,84),'#373f3e',outline='#d1cbb2',width=2)
            for p in range(u+2,u+74,23):d.line((p,32,p,84),'#918b7a',width=2)
            d.line((u,54,u+74,54),'#968c7f',width=2)
    yield 'ws_bath',grain(im,193,7)

    # Vertical streaks, patched stucco and metal casement frames.
    for name,base in [('actwall',(188,181,169)),('actred',(146,61,49))]:
        drips=random.Random(829)
        im=Image.new('RGB',(512,512),base);d=ImageDraw.Draw(im,'RGBA')
        for y in range(0,512,32 if name=='actred' else 170):
            d.line((0,y,512,y),fill=(32,29,27,51),width=2)
            for x in range(drips.randrange(64),512,96 if name=='actred' else 224):
                d.line((x,y,x,y+32 if name=='actred' else y+170),fill=(24,25,21,38),width=1)
        for i in range(183):
            x=drips.randrange(512);h=drips.randrange(202)
            d.line((x,0,x+1,h),fill=(56,50,43,drips.randrange(6,35)),width=drips.randrange(1,5))
        yield 'ws_'+name,grain(im,1947,5,.64)
    for row in (True,False):
        im=Image.new('RGB',(512,256),'#b5aea0');d=ImageDraw.Draw(im)
        for l,r in ([(41,472)] if row else [(5,507)]):
            a,b=(63,188) if row else (5,250)
            d.rectangle((l-6,a-5,r+7,b+8),fill='#8f877b')
            d.rectangle((l,a,r,b),fill='#272827')
            for j in range(5):
                x=l+5+j*(r-l-6)//5;u=l+(j+1)*(r-l-6)//5
                d.rectangle((x,a+5,u,b-5),('#364250','#19252e','#4e5049','#2e393e','#322b26')[j])
                if j in (0,3):
                    for v in range(a+11,b-18,6):d.line((x+2,v,u-2,v+1),fill='#5a5952',width=3)
                d.line((x+6,a+25,u-6,a+8),fill='#535959',width=1)
            d.line((l,a+39,r,a+39),fill='#8c8a7b',width=4)
            d.line((l,b+1,r,b+1),fill='#ded6c4',width=3)
        yield 'ws_actrow' if row else 'ws_eastglass',grain(im,449,6,.47)
    im=Image.new('RGB',(512,256),'#492326')
    data=np.asarray(im).copy()
    for u in range(512):
        h=math.sin(u*math.pi/16)+.44*math.cos(u*math.pi/8)+.12*math.sin(u*math.pi/4)
        data[:,u,:]=np.int16(np.array([92,35,31])*(.7+.24*h))
    yield 'ws_drape',grain(Image.fromarray(data),143,6,.18)
    im=Image.new('RGB',(1024,256),'#423930');d=ImageDraw.Draw(im,'RGBA')
    d.rectangle((0,16,1024,235),fill='#847e69')
    d.rectangle((0,215,1024,235),fill='#716148')
    for i in range(17):
        x=i*64;d.line((x,17,x,235),fill=(44,35,24,43),width=2)
    for i in range(13):
        x=(i*177+13)%1024
        d.polygon([(x,16),(x+31,16),(x+37,37+i*2),(x+18,29+i*3)],fill='#46372c')
    d.text((554,128),'艺术团春季汇演',font=font(52),fill=(108,30,26,125),anchor='mm')
    d.polygon([(609,17),(654,148),(703,201),(693,16)],fill='#412f28')
    d.polygon([(610,17),(622,138),(700,212),(654,139)],fill='#ab9f86')
    yield 'ws_stage',grain(im,45,11,1)
    im=Image.new('RGB',(1024,128),'#353a39');d=ImageDraw.Draw(im)
    for y in range(0,128,8):d.line((0,y,1023,y),fill='#232625',width=2)
    for x in range(0,1024,128):
        d.line((x,0,x,128),fill='#1b201f',width=4)
        for y in (14,114):d.ellipse((x+13,y-2,x+17,y+2),'#717674')
    yield 'ws_flute',grain(im,471,8,.5)
    im=Image.new('RGB',(512,512),'#181f21');d=ImageDraw.Draw(im)
    for x,r in ((8,87),(91,254),(258,421),(425,504)):
        d.rectangle((x,6,r,511),fill='#323638',outline='#726e68',width=7)
        for y,t in ((19,113),(132,447)):
            d.rectangle((x+12,y,r-12,t),fill='#1c292c',outline='#454747',width=4)
            d.polygon([(x+18,y+9),(r-18,y+9),(x+18,y+50)],fill='#293739')
        if r-x>100:
            d.line((x+9,320,r-9,320),'#95867b',6)
            h=x+24 if x>200 else r-24
            d.rectangle((h,266,h+7,364),fill='#a79b8c')
    yield 'ws_recess',grain(im,459,6,.45)

    im=Image.new('RGBA',(512,512),(93,97,101,0));d=ImageDraw.Draw(im)
    for j in (0,256):
        for k in (0,256):
            d.line((j,k,j+256,k+256),fill='#bcbfb9',width=9)
            d.line((j,k+256,j+256,k),fill='#969ea2',width=9)
            d.line((j,k,j,k+256),fill='#939998',width=12)
            d.line((j,k,j+256,k),fill='#a9afaf',width=13)
            d.rectangle((j+114,k+114,j+142,k+142),fill='#777d79')
    yield 'scare_tower',im
    im=Image.new('RGB',(256,256),'#b9bdb9');d=ImageDraw.Draw(im)
    for x in range(0,256,8):
        d.line((x,0,x,255),fill='#8e9190',width=2)
        d.line((x+2,0,x+2,255),fill='#d6d7ce',width=1)
    d.rectangle((0,179,256,255),fill='#3d617a')
    yield 'ws_shed',grain(im,331,7)

def west_structures():
    # Faded, salt-marked terraces. A darker front edge and worn expansion seams
    # break up the runs where the rows are seen from the track.
    for key,base in (('seat','#72969d'),('seagreen','#548883'),
                     ('pad','#a3a69e'),('metal','#9b9f9f')):
        im=Image.new('RGB',(256,256),base);d=ImageDraw.Draw(im,'RGBA')
        for i in range(0,256,16 if key=='metal' else 128):
            d.line((i,0,i,255),fill=(29,30,27,76),width=2)
            d.line((i+2,0,i+2,255),fill=(243,231,202,58),width=1)
            if key!='metal':
                d.line((0,i,255,i),fill=(29,30,27,53),width=2)
                d.line((0,i+2,255,i+2),fill=(241,229,196,43),width=1)
        if key!='metal':wear(im,148,120)
        yield 'ws_'+key,grain(im,713,7,1.05 if key=='pad' else .52)
    # Four circular frames are visible on the slab in the overhead drone pass.
    im=Image.new('RGB',(512,512),'#acad9f');d=ImageDraw.Draw(im,'RGBA')
    p=[(256+int(155*math.cos(math.tau*i/3)),256+int(155*math.sin(math.tau*i/3))) for i in range(3)]
    d.line(p+[p[0]],fill=(62,67,66,152),width=6)
    for x,y in p+[(256,256)]:
        for a in (61,68):d.ellipse((x-a,y-a,x+a,y+a),outline='#525553',width=3)
        for i in range(12):
            c,s=math.cos(math.tau*i/12),math.sin(math.tau*i/12)
            d.line((x+c*59,y+s*59,x+c*71,y+s*71),fill='#454b48',width=3)
    wear(im,391,671)
    yield 'ws_target',grain(im,413,6,1.17)
    im=Image.new('RGB',(1024,256),'#20272d');d=ImageDraw.Draw(im,'RGBA')
    for j in range(8):
        x=7+126*j
        d.rectangle((x,7,x+123,249),fill=('#305682','#30517a','#344d6b')[j%3])
        for u in range(x+4,x+123,12):
            d.line((u,9,u,247),fill=(5,21,32,112),width=3)
            d.line((u+4,9,u+4,247),fill=(193,205,221,89),width=1)
        d.rectangle((x+4,8,x+120,247),outline='#232f3b',width=4)
    d.rectangle((57,86,163,255),fill='#1e3958',outline='#102234',width=5)
    d.rectangle((69,104,150,163),fill='#1b242b',outline='#7f8386',width=3)
    d.rectangle((135,182,156,189),fill='#a59f89')
    for x in (498,516):d.rectangle((x,115,x+4,155),fill='#b1ada0')
    d.rectangle((0,248,1024,255),fill='#1c242a')
    wear(im,14,219)
    yield 'ws_hangar',grain(im,60,6,.55)
    im=Image.new('RGB',(512,256),'#acaea8');d=ImageDraw.Draw(im)
    for x in range(4,512,14):d.line((x,0,x,255),fill='#8d9895',width=2)
    d.rectangle((0,207,511,255),fill='#405b72')
    d.rectangle((54,38,211,255),fill='#223033')
    for l in (59,135):
        d.rectangle((l,46,l+67,252),fill='#364958',outline='#657988',width=3)
        d.rectangle((l+5,51,l+62,155),fill='#243034',outline='#9c9f95',width=2)
    d.rectangle((276,55,458,164),fill='#374044',outline='#747d7c',width=5)
    for x in (283,339,395,451):d.line((x,57,x,159),'#a1a09a',5)
    d.line((282,97,453,97),'#b3afa1',3)
    yield 'ws_cabin',grain(im,61,5)
    # A warm terracotta screen over a cooler curtain wall. The holes are
    # genuine cutouts; no campus screenshot is baked into this material.
    for key,base in (('terra','#ac523b'),('shadow','#332826')):
        im=Image.new('RGB',(256,256),base)
        if key=='shadow':
            d=ImageDraw.Draw(im)
            for i in range(0,256,18):d.line((i,0,i,255),'#1a2123',3)
        yield 'ws_'+key,grain(im,612,8,.66)
    im=Image.new('RGB',(256,512),'#a24f38');d=ImageDraw.Draw(im)
    alpha=Image.new('L',im.size,255);a=ImageDraw.Draw(alpha)
    rng=random.Random(2250)
    for row in range(16):
        y=row*32
        off=64*(row%2)
        for col in range(-1,3):
            x=128*col+off
            c=rng.choice(('#af5035','#a14732','#b25437','#a64b34','#9f492f'))
            d.rectangle((x,y,x+127,y+31),fill=c)
            d.line((x,y,x,y+31),'#713726',2)
            d.line((x+1,y,x+127,y),'#d2784a',2)
            d.line((x+1,y+29,x+127,y+29),'#713727',3)
            a.rectangle((x+4,y+21,x+119,y+28),fill=0)
    im=grain(im,328,8,.73)
    im.putalpha(alpha)
    yield 'scare_ws_lattice',im
    im=Image.new('RGBA',(128,1024),(0,0,0,0));d=ImageDraw.Draw(im)
    for i,c in enumerate('大学生活动中心'):
        f=font(101);y=71+i*145
        d.text((68,y+3),c,font=f,fill='#746e62',anchor='mm')
        d.text((63,y),c,font=f,fill='#292928',anchor='mm')
    im.putalpha(im.getchannel('A').point(lambda a:255 if a>=97 else 0))
    yield 'scare_ws_name',im
    im=Image.new('RGB',(128,256),'#233237');d=ImageDraw.Draw(im)
    for x in (7,66):
        for y,h in ((8,94),(104,244)):
            d.rectangle((x,y,x+51,h),fill='#406364',outline='#80877c',width=4)
            d.polygon([(x+4,y+4),(x+43,y+4),(x+4,y+23)],fill='#507372')
    yield 'ws_pane',grain(im,207,6,.69)
    # Pool building, dark fired brick and projecting lintels, six bays per wing.
    im=Image.new('RGB',(256,256),'#795550');d=ImageDraw.Draw(im)
    rng=random.Random(1008)
    for r in range(16):
        for j in range(-1,6):
            x=j*64+32*(r%2)
            d.rectangle((x,r*16,x+61,r*16+13),rng.choice(('#995e4a','#9e6b56','#a06850','#926351')))
    yield 'ws_brick',grain(im,39,8)
    a=im.resize((188,168))
    im=Image.new('RGB',(2048,512))
    for x in range(0,2048,188):
        for y in range(0,512,168):im.paste(a,(x,y))
    d=ImageDraw.Draw(im)
    for i in range(6):
        u=round((i+.5)*2048/6)
        for j in range(2):
            y=52+j*246
            cols=3 if j==1 and i in (0,4) else 5
            a=u-21*cols;b=u+21*cols
            t=511 if cols==3 else y+131
            d.rectangle((a-8,y-11,b+8,t+5),fill='#633d2d')
            d.rectangle((a-5,y-5,b+5,t),fill='#252f31',outline='#b7ab96',width=5)
            for k in range(cols):
                x=a+k*42
                d.rectangle((x+3,y+4,x+39,t-8),fill=rng.choice(('#27333a','#454b4a','#343936','#1d292d')))
                d.line((x,y,x,t-2),fill='#988f80',width=5)
                d.line((x+2,y+41,x+40,y+41),fill='#b6afa2',width=4)
            if cols==5:
                d.rectangle((a-11,t+5,b+11,t+14),fill='#ae9986')
            else:
                d.rectangle((a-12,y-15,b+12,y-10),fill='#302e2a')
        for y in (62,128,189,293,352,409):
            d.rectangle((u+137,y,u+166,y+12),fill='#6f4639')
    yield 'ws_poolhouse',grain(im,648,6,.76)

