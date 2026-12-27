"""Invengo auxiliary hall. Exhibit order from a 2021 visit.
Dividing wall, galleries, stairs and court placement are gameplay choices.
"""
from source import HIDE

def art():
    from materials import canvas,age,label
    from PIL import Image,ImageDraw
    from math import cos,sin,pi
    out={}
    pic,d=canvas('#265b57',1024,512)
    for n in range(0,512,16):
        d.line((0,n,1024,n),'#305b55',1)
    cream='#dfd9b4'
    for y in (34,69,443,478):
        d.line((26,y,998,y),cream,4)
    for x in (26,80,371,653,944,998):
        d.line((x,34,x,478),cream,4)
    for x,X in ((26,371),(653,998)):d.line((x,256,X,256),cream,4)
    out['auxcourt']=age(pic,.52)
    pic=Image.new('RGBA',(512,64))
    d=ImageDraw.Draw(pic)
    for x in range(0,512,8):d.line((x,0,x,64),'#303336',2)
    for y in range(0,64,8):d.line((0,y,512,y),'#252c2a',2)
    d.rectangle((0,0,512,5),'#d7c7a7')
    out['scare_sportnet']=pic
    pic,d=canvas('#7b6447',1024,256)
    for x in range(0,1024,32):
        for a,b,v in [(0,7,'#39352e'),(8,13,'#746145'),(14,16,'#bb9761'),(17,24,'#9e7846'),(25,31,'#4b4235')]:
            d.rectangle((x+a,0,x+b,255),v)
    for y in (4,249):d.line((0,y,1023,y),'#494035',3)
    out['auxflutes']=age(pic,.68)
    for n,(title,caption) in enumerate([
        ('序  厅','西安电子科技大学博物馆'),('通信厅','短波无线电接收机'),('雷达厅','平面位置显示器'),
        ('计算机厅','早期微型计算机'),('电子元器件厅','电子管与集成电路'),('电子测量仪器厅','双踪示波器'),('未来厅','数字通信')]):
        pic,d=canvas('#162b30',512,256)
        ink='#c7b18c'
        d.rectangle((0,0,7,256),'#976747')
        d.line((36,78,478,78),ink,1)
        label(d,(40,45),title,370,36,'#e0d7bd','lm')
        label(d,(42,109),caption,314,20,ink,'lm')
        label(d,(470,45),f'0{n+1}',49,28,ink,'rm')
        for x in range(37,483,9):
            h=int((.22+.78*abs(sin(x/38+n)))*abs(33*sin(x*.3+n)))
            d.line((x,185-h,x,185+h),'#648381',3)
        out['exh'+str(n)]=age(pic,.56)
    for i in range(5):
        # Individual equipment faces are paired with solid instrument housings.
        im,d=canvas(('#544e40','#2e3835','#aaa18b','#353333','#657370')[i],256,128)
        def knob(x,y,r=9):
            d.ellipse((x-r-1,y-r+1,x+r+2,y+r+3),'#121616')
            d.ellipse((x-r,y-r,x+r,y+r),'#272723','#afa182',1)
            d.line((x,y,x-1,y-r+2),'#eeebce',2)
        if i==0:
            for x in range(12,112,6):d.line((x,14,x,108),'#171719',3)
            d.rectangle((122,18,242,68),'#b59658','#181a1c',4)
            for x in range(129,238,5):d.line((x,27,x,40+7*(x%3==0)),'#30231d',2)
            d.line((181,21,181,63),'#862d1a',2)
            for x in (139,177,219):knob(x,92,13)
        elif i==1:
            d.ellipse((10,4,143,126),'#0c221c','#161918',7)
            for r in (16,31,45,54):d.ellipse((77-r,65-r,77+r,65+r),outline='#467354')
            for k in range(12):
                a=pi*k/6
                d.line((77,65,77+53*cos(a),65+53*sin(a)),'#396449')
            d.line((77,65,106,21),'#a7cd82',2)
            for x in (168,217):
                for y in (26,62,98):knob(x,y,11)
        elif i==2:
            d.rounded_rectangle((11,8,163,119),10,'#312e26')
            d.rounded_rectangle((20,17,154,110),10,'#1b322b')
            for y in (26,35,46,55):
                for x in range(28,125-y//2,5):d.line((x,y,x+2,y),'#719470',4)
            for y in (21,52):d.rectangle((177,y,242,y+22),'#252624')
            for x in range(184,236,6):d.line((x,91,x,114),'#353731',3)
        elif i==3:
            for x in range(10,246,12):
                for y in (4,94):d.rectangle((x,y,x+4,y+27),'#b7b4a1')
            d.rectangle((8,24,248,104),'#212225')
            for x in range(15,228,9):d.line((x,24,x+35,104),'#333437',1)
            label(d,(124,63),'74LS 138',166,30,'#afa685')
        else:
            d.rounded_rectangle((10,10,148,118),7,'#0a262b','#1e2220',6)
            for x in range(18,142,12):d.line((x,18,x,110),'#215153')
            for y in range(20,111,12):d.line((18,y,140,y),'#215153')
            d.line([(x,60+23*sin(x/8)) for x in range(19,140)],'#81d7ad',2)
            for x in (168,199,231):
                for y in (26,63,99):knob(x,y,10)
        out['instrument'+str(i)]=age(im,.46)
    # New optical communications display and low blue exhibition plinths.
    im,d=canvas('#091b22',256,128)
    for rad in range(52,0,-5):
        d.ellipse((109-rad,63-rad,109+rad,63+rad),outline='#284b59',width=1)
    for k in range(19):
        a=2*pi*k/19
        u,v=109+43*cos(a),63+43*sin(a)
        d.line((u,v,109+43*cos(4*a),63+43*sin(4*a)),'#55a8bc',1)
        d.ellipse((u-2,v-2,u+2,v+2),'#c5ece9')
    for j in range(9):
        d.line((180,40+j*6,185+44*abs(sin(.5*j)),40+j*6),'#608f9d',2)
    out['instrument5']=im
    pic,d=canvas('#172c31',512,128)
    for m in range(5):
        d.rectangle((0,m*3,512,m*3+3),['#958f79','#333735','#696557','#4b5146','#29312e'][m])
    d.rectangle((0,107,512,127),'#121a1b')
    for h in (44,52,60):d.line((377,h,442,h),'#101817',3)
    d.rectangle((47,39,85,74),'#887454')
    label(d,(100,57),'西安电子科技大学博物馆',214,15,'#b5af98','lm')
    out['displaycase']=age(pic,.46)
    pic,d=canvas('#c5c1b2',512,512)
    for row in range(7):
        for col in range(6):
            u=7+col*83
            v=9+row*71
            if col in (2,3) and row in (2,3,4):continue
            d.rectangle((u,v,u+81,v+69),'#bdbab0','#4b524f',2)
            d.rectangle((u+62,v+22,u+72,v+34),'#3f4c47')
            d.line((u+4,v+4,u+77,v+4),'#e0dcd1',2)
            label(d,(u+18,v+16),f'{row*6+col+1:02}',24,16,'#45534e')
    d.rectangle((173,151,336,361),'#2a373a')
    d.rectangle((185,164,324,267),'#385566')
    label(d,(254,201),'自助取钥匙',123,20,'#e6e9e1')
    label(d,(254,235),'请刷校园卡',115,13,'#e6e9e1')
    d.rectangle((222,291,288,339),'#182022')
    d.line((240,317,271,317),'#5ac087',3)
    out['keybank']=age(pic,.42)
    return out

def build(s,x,y):
    # 90 x 37.5 m lantern roof, west of the circular roof axis. Draw the
    # playing and display rooms in their own coordinates. Reserve full-size
    # stair flights and clearances even where the two rooms meet.
    def depth(v):
        if v>615:return v-135
        return round(v*480/615)
    def width(a):
        return a if abs(a)<990 else a+(115 if a>0 else -115)
    def b(a,c,z,A,C,Z,m,panels=None):
        return s.box(x+width(a),y+depth(c),z,x+width(A),y+depth(C),Z,m,sides=panels,mode='fit' if panels else 'tile')
    def light(u,v,z,col,r):s.gallery_lights.append((x+u,y+depth(v),z,col,r))
    # A continuous platform with a sheltered crossing, below the circular eave.
    # Off-centre connector. Its east end faces the parking apron. The
    # south face towards the pool is an unlettered staff exit.
    b(-748,615,0,980,1780,6,'stone')
    b(-90,615,206,981,1158,371,'stone',{1:'auxflutes',3:'auxflutes',0:'auxflutes',4:'ceiling'})
    b(-111,615,371,986,1176,389,'silver',{5:'roof'})
    for u in (-66,953):
        for v in (686,1084):b(u-16,v-20,6,u+16,v+20,206,'stone')
    b(-385,616,175,478,1574,197,'stone',{4:'ceiling'})
    for j in (-1,1):
        u=46+j*386
        for v in (711,1280):b(u-15,v,0,u+15,v+37,175,'stone')
        v=761 if j<0 else 1280
        b(-110,v-53,168,212,v-37,175,'tube')
        light(63,795 if j<0 else 1240,133,(53,67,62),346)
    # One envelope. Recessed glazed doors below the fluted upper rainscreen.
    for j in (-1,1):
        y0=595 if j>0 else -615
        face=3 if j>0 else 2
        for a,A in ((-1015,-136),(136,1015)):
            b(a,y0,6,A,y0+20,149,'glazing',{5-face:'inside'})
        b(-1015,y0,149,1015,y0+20,180,'stone')
        b(-1015,y0,180,1015,y0+20,410,'stone',{face:'auxflutes',5-face:'inside'})
        v=615 if j>0 else -622
        if j>0:b(-612,v,206,-261,v+7,245,'iron',{face:'name_mus'})
        b(-291,min(j*615,j*679),151,291,max(j*615,j*679),165,'stone')
        a=995 if j>0 else -1015
        if j<0:
            b(a,-595,6,a+20,595,414,'stone',{0:'auxflutes',1:'inside'})
        else:
            for c,C in [(-595,-240),(-72,595)]:b(a,c,6,a+20,C,149,'glazing',{0:'inside'})
            b(a,-595,149,a+20,595,188,'stone')
            b(a,-595,188,a+20,595,414,'stone',{1:'auxflutes',0:'inside'})
            b(1015,-285,145,1127,-36,155,'stone')
            b(1015,-258,158,1020,-52,184,'iron',{1:'name_exhibit'})
            b(1015,-315,0,1188,58,8,'stone')
            light(1070,-152,113,(98,70,45),226)
    s.styles['name_exhibit']=('西安电子科技大学博物馆','')
    b(-1028,-627,410,1028,627,429,'roof',{4:'ceiling'})
    for u in range(-875,876,250):
        b(u-44,-478,429,u+44,478,451,'silver',{5:'glazing'})
    for u in (-770,-378,8,400,792):
        b(u-11,-20,366,u+11,595,410,'iron')
        b(u-9,85,359,u+9,452,366,'tube')
        light(u,310,246,(56,87,92),450)
    for a,A in ((-995,-695),(-524,-106),(106,524),(695,995)):
        b(a,-64,6,A,-42,152,'inside')
    b(-995,-64,152,995,-42,410,'inside',{3:'glazing'})
    # Removable badminton nets, two open sidelines and a central return lane.
    for j in (-1,1):
        u=j*432
        b(u-354,81,6,u+354,478,8,'deck',{5:'auxcourt'})
        for v in (101,457):b(u-4,v-4,8,u+4,v+4,75,'iron')
        b(u-1,101,39,u+1,457,75,HIDE,{0:'scare_sportnet',1:'scare_sportnet'})
        b(j*830-90,546,6,j*830+90,587,54,'wood',{2:'locker'})
        b(j*830-94,541,54,j*830+94,589,59,'birch')
        for k in (-1,1):
            s.prop('bench','models/props_urban/bench001.mdl',x+j*348+k*81,y+depth(553),6,-90)
        b(j*348-151,531,6,j*348+151,574,42,HIDE)
        for u,v,kind,model,angle in [(836,516,'luggage','unique/airport/luggage2',17),(766,493,'opencase','waterfront/suitcase_open',-16),(904,517,'luggage','unique/airport/luggage4',14)]:
            s.prop(kind,'models/props_'+model+'.mdl',x+j*u,y+depth(v),6,angle*j)
        s.prop('litter','models/props_fairgrounds/garbage_pile01.mdl',x+j*383,y+depth(495),6,j*65)
        s.prop('flask','models/props_interiors/waterbottle.mdl',x+j*803,y+depth(567),59,j*18)
        b(j*415-176,-41,53,j*415+176,-36,133,'silver',{3:'gym'})
    # Two accessible storeys in the exhibition wing; leave clear ground at
    # each stair foot and on either side of the temporary display partitions.
    b(-484,-595,184,484,-64,206,'birch',{4:'ceiling'})
    stairs=[]
    s.upper.append(dict(bounds=(x-484,y+depth(-595),x+484,y+depth(-64)),z=206,stairs=stairs))
    for j in (-1,1):
        stairs.append((x+j*892,y+depth(-327),-j,0,126,17,24,12))
        for n in range(17):
            u=j*(880-24*n)
            b(u-12,-409,6,u+12,-245,12*(n+1),'stone' if n%4 else 'iron')
        u=j*478
        for v,V in ((-595,-409),(-245,-64)):b(u-6,v,206,u+6,V,263,'iron')
        for k in range(3):
            u=j*(832-144*k)
            for v in (-419,-245):b(u-72,v,6,u+72,v+10,101+k*72,'iron')
        light(697*j,-306,272,(60,61,52),351)
    s.waypoints.extend([('副馆展厅二层',x+136,y+depth(-326),206),('副馆训练厅',x+668,y+depth(230)),('博物馆通信厅',x-311,y+depth(-319))])
    def gallery(u,v,z,j,i):
        face=2 if j>0 else 3
        b(u-116,v-6,z,u+116,v+6,z+160,'iron',{face:'exh'+str(i)})
        if i:
            at=v-j*60
            b(u-74,at-24,z,u+74,at+24,z+37,'wood',{face:'displaycase'})
            b(u-78,at-27,z+37,u+78,at+27,z+41,'silver')
            b(u-48,at-19,z+41,u+48,at+19,z+83,'iron',{face:'instrument'+str(i-1)})
            b(u+51,at-12,z+41,u+70,at+12,z+42,'paper')
        b(u-68,v-j*71-9,z+166,u+68,v-j*71+9,z+172,'tube')
        light(u,v-142*j,z+129,(98,78,53) if i%2 else (52,73,82),297)
    gallery(242,-578,6,-1,0)
    gallery(-304,-76,6,1,1)
    gallery(307,-76,6,1,2)
    for i,(u,j) in enumerate(((-266,1),(-224,-1),(222,-1),(265,1)),3):
        gallery(u,-77 if j>0 else -582,206,j,i)
    for j in (-1,1):
        u=j*368
        b(u-24,-441,6,u+24,-339,47,'iron',{int(j<0):'displaycase'})
        b(u-25,-441,47,u+25,-339,52,'silver')
        b(u-14,-422,52,u+14,-360,88,'iron',{int(j<0):'instrument'+str(int(j>0))})
        s.prop('chair','models/props_interiors/foldingchair.mdl',x+j*434,y+depth(-542),6,53*j)
        s.prop('case','models/props_fairgrounds/anvil_case_32.mdl',x+j*406,y+depth(-209),206,16*j)
    b(-30,-373,206,30,-281,325,'silver',{0:'lab',1:'rack'})
    s.ent('weapon_adrenaline_spawn',x+122,y+depth(-332),216,angles='0 12 90',spawnflags=2,count=1,solid=6)

def views(s,x,y):
    s.points.extend([('远望谷副馆 · 训练场',x-846,y+136,14,6),
                     ('副馆博物馆 · 二层电子测量仪器',x+95,y-218,-63,206),
                     ('主副馆之间 · 平台',x-195,y+1366,-69,5),
                     ('副馆博物馆 · 东入口',x+1568,y-337,155,4)])

