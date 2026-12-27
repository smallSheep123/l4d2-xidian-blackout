"""Original small-scale surfaces for the living districts. No photographs shipped."""
import math
import random
from PIL import Image, ImageDraw
from materials import canvas,label,age


def tone(col,step):
    return tuple(min(255,max(0,q+int(step))) for q in col)


def masonry(w,h,col,rand,tw=16,th=6):
    im,d=canvas(tone(col,-24),w,h)
    for y in range(0,h,th):
        for x in range(-tw//2 if y//th%2 and tw<=20 else 0,w,tw):
            rgb=tone(col,rand.randint(-8,8))
            d.rectangle((x,y,x+tw-2,y+th-2),rgb)
            d.line((x,y,x+tw-2,y),tone(rgb,6 if tw<20 else 19))
    return im,d


def pane(d,l,t,r,b,count,rng,warm=False,rail=False):
    d.rectangle((l-2,t-3,r+2,b+3),'#222728')
    for i in range(count):
        a=round(l+(r-l)*i/count)
        c=round(l+(r-l)*(i+1)/count)
        opened=rng.random()<.13
        col=((17,24,27) if opened else (127,113,85) if warm else
            rng.choice(((45,54,56),(41,55,58),(60,68,71),(56,70,76),(61,68,66))))
        for y in range(t,b):
            f=(y-t)/(b-t)
            g=17*math.cos(3.3*f)-25*max(0,1-f*5)-12*(f>.42 and i%3==1)
            d.line((a,y,c,y),tone(col,g))
        if not opened and rng.random()<.39:
            n=rng.randint(8,max(10,(c-a)//2))
            curtain=rng.choice(((62,62,58),(84,89,83),(123,113,92),(69,77,78)))
            for u in range(n):d.line((a+u,t,a+u,b-2),tone(curtain,15*math.sin(u/1.7)))
        d.line((a,t,a,b),'#182122',4)
        d.line((a+2,t,a+2,b),'#90968f')
    for y in (t,t+round((b-t)*.24),b-1):
        d.line((l,y,r,y),'#121d1c',4)
        d.line((l,y+2,r,y+2),'#686f6c')
    if rail:
        for x in range(l+5,r,12):d.line((x,b-40,x,b),'#101919',3)
        d.line((l,b-41,r,b-41),'#999e95',3)
        d.line((l,b-39,r,b-39),'#1e2427',3)


def field(style,n,seed=0):
    rng=random.Random(3911+seed*906+len(style)*8+n)
    tower=style=='tower'
    old=style=='old'
    height=256*n
    col=(142,97,79) if old else (147,114,97) if not tower else (130,116,104)
    im,d=masonry(1024,height,col,rng)
    for k in range(n):
        y=k*256
        # Four unequal bays. Narrow panes beside each pair light the wash area.
        for j in range(4):
            x=256*j
            wide=225 if tower else 173 if old else 163
            left=x+(21 if j%2==0 else 235-wide)
            right=left+wide
            t=y+19
            b=y+221
            d.rectangle((left,t,right,b),'#202522')
            d.polygon([(left,t),(left+11,t+13),(left+11,b),(left,b)],fill='#43433b')
            d.polygon([(right,t),(right-13,t+18),(right-13,b),(right,b)],fill='#393632')
            pane(d,left+14,t+16,right-14,b-7,4,rng,rng.random()<.075)
            if not tower:
                sx=x+(228 if j%2==0 else 28)
                pane(d,sx-18,y+48,sx+18,y+186,1,rng)
                d.rectangle((sx-21,y+190,sx+21,y+223),'#aaa794')
            # Clothes left on a washing pole, small pots, inner security railing.
            d.line((left+6,t+28,right-6,t+28),'#a5a89c',2)
            for i in range(rng.choice((0,0,1,2,3))):
                a=left+rng.randint(25,wide-26)
                p=t+29+rng.randint(-2,5)
                q=p+rng.randint(32,76)
                fabric=rng.choice(((98,73,64),(167,162,141),(53,70,82),(77,101,111),(40,46,50),(113,113,108)))
                d.line((a,p-5,a,p+6),'#acb0a3',2)
                if rng.random()<.47:
                    d.polygon([(a,p+5),(a+20,p+13),(a+17,p+24),(a+11,p+19),(a+13,q),
                            (a-12,q+3),(a-10,p+18),(a-16,p+23),(a-21,p+13)],tone(fabric,-12))
                    d.polygon([(a-6,p+12),(a+5,p+9),(a+10,q-2),(a-8,q-1)],fabric)
                else:
                    d.polygon([(a-15,p),(a+14,p),(a+16,q-4),(a-13,q)],fabric)
                    d.line((a-11,p,a-8,q-2),tone(fabric,-22),4)
                    d.line((a+6,p,a+8,q-5),tone(fabric,17),3)
            for i in range(rng.randint(2,6)):
                a=left+rng.randint(11,wide-37)
                d.rectangle((a,b-rng.randint(12,49),a+rng.randint(10,28),b),rng.choice(('#504d41','#575c51','#2d3534','#6d6052')))
            rail=y+(152 if old else 143)
            for u in range(left+4,right,12 if old else 14):
                d.line((u,rail,u,b),'#171c1a',3)
                d.line((u+1,rail,u+1,b),'#676d67')
            d.line((left,rail,right,rail),'#121b1c',5)
            d.line((left,rail-2,right,rail-2),'#a19e90',2)
            trim=y+(215 if old or tower else 177)
            d.rectangle((left-3,trim,right+3,y+249),'#ada896' if not old else '#928877')
            d.line((left-5,trim,right+5,trim),'#c4bfaf',3)
            for _ in range(18):
                q=rng.randint(left,right)
                d.line((q,trim+2,q,rng.randrange(trim+3,y+249)),rng.choice(('#958c7d','#8a8476','#a09a8c')))
        d.rectangle((0,y+244,1023,y+251),'#b0a997' if not tower else '#c6c4b5')
        d.rectangle((0,y+252,1023,y+255),'#625e55')
    if n==3:im=im.resize((1024,1024),Image.Resampling.LANCZOS)
    return age(im,.93)


def components(rng):
    im,d=canvas('#34567b',256,256)
    for y in range(0,256,16):
        d.line((0,y,255,y),'#23384f',4)
        d.line((0,y+3,255,y+3),'#6a86a1',3)
        for x in (21,124,231):d.point((x,y+3),'#ddd1bc')
    yield 'tin',age(im,.62)
    im,d=canvas('#77816b',256,256)
    r=random.Random(18616)
    for b in range(0,256,32):
        for x in range(0,256,32):
            d.rectangle((x,b,x+30,b+30),tone((133,130,109),r.randint(-18,16)))
            d.rounded_rectangle((x+6,b+6,x+24,b+24),3,tone((68,85,57),r.randint(-10,18)))
    yield 'grassgrid',age(im)
    im,d=canvas('#283338',256,128)
    pane(d,2,2,254,126,4,random.Random(223))
    yield 'wave',age(im,.48)
    im,d=canvas('#8a5943',128,128)
    label(d,(63,60),'21',111,84,'#dfd3bf')
    yield 'end21',age(im,.56)
    for key,text,col in (('service','总  服  务  台','#244c56'),('wash','自  助  洗  衣','#415a58'),
                         ('electrical','2 号变电所','#30434c'),('outpatient','门  诊  部','#285556')):
        im,d=canvas(col,512,128)
        d.rectangle((6,7,505,120),outline='#a3aca3',width=2)
        label(d,(255,60),text,456,74,'#e3dfcf')
        yield key,age(im,.51)
    im,d=canvas('#363935',512,256)
    rr=random.Random(9617)
    for y in (4,87,169):
        for x in range(9,488,55):
            d.rectangle((x,y,x+50,y+77),'#687070')
            d.rectangle((x+10,y+8,x+41,y+21),'#cfc2a3')
            d.ellipse((x+22,y+23,x+31,y+31),'#181c1a')
            if rr.random()<.67:
                d.ellipse((x+15,y+27,x+37,y+49),outline='#b5aa8d',width=3)
                d.line((x+25,y+47,x+21,y+69),'#c0b293',5)
                d.rectangle((x+27,y+45,x+40,y+65),rr.choice(('#345669','#903f32')))
    yield 'keypanel',age(im,.51)
    im,d=canvas('#233237',256,256)
    pane(d,4,5,251,250,4,rng)
    d.rectangle((0,112,255,123),'#767f7a')
    yield 'stair',age(im)
    im,d=canvas('#303d41',256,256)
    pane(d,7,6,248,247,2,rng)
    d.rectangle((0,115,255,130),'#85382a')
    label(d,(126,122),'小 心 玻 璃',114,13,'#e3d9bf')
    yield 'entry',age(im)
    im,d=canvas('#293331',256,256)
    for x in (6,128):
        d.rectangle((x,5,x+120,254),'#667571',outline='#929e96',width=3)
        pane(d,x+35,29,x+85,104,1,rng)
        # Fitted panic bar and stand-offs in fitting_doors.
        d.rectangle((x+4,212,x+116,252),'#797c71')
    label(d,(128,184),'常闭防火门',147,21,'#dcdabc')
    yield 'firedoor',age(im)
    im,d=canvas('#646664',256,128)
    for x in range(13,229,70):
        d.rectangle((x,12,x+63,115),'#1a2022')
        for j in range(15,113,6):
            d.line((x+1,j,x+62,j),'#4c5657',3)
            d.line((x+1,j,x+62,j),'#95968d')
    yield 'vent',age(im)
    im,d=canvas('#948f7d',128,64)
    d.ellipse((9,5,64,59),'#2e3635')
    for j in range(7,58,3):d.line((10,j,64,j),'#787c78')
    d.ellipse((7,3,66,61),outline='#b0a897',width=3)
    d.line((75,1,75,63),'#555851')
    d.rectangle((88,12,118,22),'#344b59')
    yield 'ac',age(im)
    im,d=canvas('#525c59',256,256)
    for j in range(7):
        for i in range(5):
            x,y=3+50*i,3+36*j
            d.rectangle((x,y,x+47,y+32),rng.choice(('#878c85','#777e7a','#717a78')))
            d.line((x+6,y+7,x+40,y+7),'#2a2c2a',4)
            d.rectangle((x+11,y+14,x+32,y+23),'#b9af93')
            d.ellipse((x+37,y+20,x+41,y+24),'#454b48')
    yield 'boxes',age(im)
    im,d=canvas('#163e49',256,128)
    d.rectangle((5,5,250,122),outline='#abb3a2',width=3)
    label(d,(128,63),'值 班 室',207,60,'#e8e2d3')
    yield 'duty',age(im,.55)
    im,d=canvas('#355550',256,256)
    d.rectangle((5,6,251,245),outline='#b8b19a',width=3)
    label(d,(128,30),'通 知 栏',181,28,'#eee3cb')
    for x,y in ((15,52),(119,63),(73,134),(150,114)):
        d.rectangle((x,y,x+81,y+108),rng.choice(('#bdb6a5','#dfd3bc','#cbc6b4')))
        d.line((x+12,y+12,x+71,y+12),'#903d2e',3)
        for j in range(11):d.line((x+6,y+21+6*j,x+rng.randint(51,76),y+21+6*j),'#6a655f',1)
        d.ellipse((x+46,y+74,x+67,y+94),outline='#994a40',width=2)
    yield 'notice',age(im)
    for num in list(range(1,16))+list(range(18,24)):
        im,d=canvas('#254249' if num<18 else '#534941',512,64)
        d.rectangle((5,4,506,59),outline='#aaa996',width=2)
        from .names import residence
        label(d,(253,29),residence(num),438,43,'#e0dbca')
        yield 'hall'+str(num),age(im,.53)


def clinic(rng):
    for name,words,col,fg in (
        ('clinic','西安电子科技大学医院','#bebbb0','#63322e'),
        ('clinic_dir','← 预防接种室     ↑ 门诊大厅   急诊诊室   输液间','#186169','#e0e4da'),
        ('clinic_exit','↓  门诊大厅出口','#186169','#e0e4da'),
        ('clinic_rear','后勤通道','#425258','#eceadb'),
        ('clinic_led','请有序排队挂号','#242424','#b85940')):
        im,d=canvas(col,1024,128)
        label(d,(510,60),words,961,89,fg)
        if name=='clinic_led':
            for j in range(0,128,4):d.line((0,j,1024,j),'#161716')
        yield 'lv_'+name,age(im,.63)
    for name in ('limestone','clinic_band','clinic_strip'):
        im,d=masonry(256 if name=='limestone' else 1024,256,(179,177,166),rng,64,32)
        if name=='clinic_band':
            for x in (55,304,572,831):pane(d,x,32,x+98,202,2,rng)
        elif name=='clinic_strip':
            pane(d,35,30,966,202,10,rng)
        yield 'lv_'+name,age(im,.6)
    im,d=canvas('#353f4a')
    for i in range(0,256,32):d.line((i,0,i,255),'#77868c')
    for i in range(0,256,16):d.line((0,i,255,i),'#5b686f')
    d.rectangle((1,1,254,254),outline='#a2a4a5',width=5)
    yield 'lv_pv',age(im,.38)


def food(rng):
    for name,word,bg in (
            ('ground_h','豆浆油条    ·    肉夹馍    ·    小炒','#214557'),
            ('ground_z','小笼包    ·    特色面点    ·    粥品','#51392a'),
            ('ground_d','大众快餐    ·    手工面食    ·    汤粉','#3c6258'),
            ('top_zcant','民族餐厅       03    牛肉拉面','#22554e'),
            ('top_dxc','教工餐厅         自选餐区','#594e43')):
        im,d=canvas(bg,1024,128)
        d.line((0,89,1023,89),'#cab879',3)
        label(d,(511,42),word,945,65,'#e3dcc1')
        for i,title in enumerate(('取餐处','餐盘回收','取餐处')):
            label(d,(172+340*i,107),title,220,24,'#ccc6ae')
        yield 'lv_'+name,age(im,.68)
    im,d=canvas('#264955',512,64)
    label(d,(255,28),'开  水  房',339,51,'#e3dec9')
    yield 'lv_water',age(im,.71)
    im,d=canvas('#949a96',512,256)
    for x in range(32,512,92):
        d.rectangle((x-16,21,x+37,219),'#657072')
        d.rectangle((x-13,45,x+34,69),'#161b1b')
        label(d,(x+11,55),'100',35,17,'#ba5439')
        d.rectangle((x-11,87,x+32,214),'#303738')
        d.rectangle((x+6,87,x+18,129),'#b2b5ac')
        d.line((x-5,106,x+25,106),'#a14432',7)
    yield 'lv_boiler',age(im)
    # Remnants of paint along six serving windows, scraped in both directions.
    # A thin layer keeps the terrazzo and wear in the original floor visible.
    im=Image.new('RGBA',(1024,128))
    d=ImageDraw.Draw(im)
    for i in range(6):
        x=round((i+.5)*1024/6)
        col=(197,165,87,207)
        d.line((x-51,57,x+51,57),col,8)
        for j in (-50,50):d.line((x+j,59,x+j,89),col,5)
        for j in range(30):
            l=x+rng.randint(-56,49)
            y=rng.randint(51,83)
            d.line((l,y,l+rng.randint(3,22),y-3),(48,39,30,45),rng.randint(1,5))
        for j in range(7):
            l,y=x+rng.randint(-58,28),rng.randint(6,120)
            d.arc((l,y,l+30,y+10),5,159,(35,28,21,67),2)
    yield 'scare_lv_queue',im
    yield 'scare_lv_queue_turn',im.transpose(Image.Transpose.TRANSPOSE)


def counters():
    # Only the three concessions without a corresponding legacy menu need
    # extra boards. Avoid inventing a price list or attributing a business.
    for i,col,words in ((3,'#583f32',('桂花乌龙','红豆奶茶','金桔柠檬','绿豆糕','红糖酥','蛋黄酥')),
                        (6,'#284853',('招牌渔粉','番茄鱼粉','麻辣鱼粉','酸菜鱼粉','加鱼片','加米粉')),
                        (7,'#49372d',('鱼香肉丝','宫保鸡丁','尖椒鸡蛋','西红柿鸡蛋','青笋肉片','土豆丝'))):
        im,d=canvas(col,1024,256)
        d.rectangle((6,6,1017,249),outline='#ab9368',width=4)
        for k,text in enumerate(words):
            x=23+k%3*331
            y=22+109*(k//3)
            d.rectangle((x,y,x+314,y+96),'#cfc3a7')
            label(d,(x+156,y+46),text,256,57,'#38332b')
        yield 'lv_menu'+str(i),age(im,.76).resize((512,128))
    im,d=canvas('#414742',256,64)
    d.rectangle((7,6,248,57),'#16211e',outline='#888775',width=4)
    label(d,(124,31),'0. 00    kg',178,35,'#789775')
    yield 'lv_scale',age(im,.51)


def loft_art():
    rng=random.Random(704913)
    im=Image.new('RGBA',(64,256),(0,0,0,0))
    d=ImageDraw.Draw(im)
    for y in range(15,255,41):
        d.rectangle((0,y,63,y+8),(46,49,47,255))
        d.line((0,y+1,63,y+1),(158,155,137,255),2)
        for x in (3,58):d.ellipse((x,y+1,x+3,y+4),(89,80,67,255))
    yield 'scare_lv_rungs',im
    for k,shade in enumerate(((65,93,100),(110,105,89),(89,100,95))):
        im,d=canvas(shade,512,256)
        for i in range(0,512,35):
            d.line((i,0,i,255),tone(shade,33),4)
            d.line((i+7,0,i+7,255),tone(shade,12),2)
        for i in range(0,256,35):
            d.line((0,i,511,i),tone(shade,23),4)
        for i in range(14):
            x=rng.randint(8,504)
            y=rng.choice((0,255))
            X=x+rng.randint(-71,73)
            Y=y+rng.randrange(21,128)*(1 if y==0 else -1)
            d.polygon(((x-5,y),(x+6,y),(X,Y)),tone(shade,-14))
            d.line((x+6,y,X,Y),tone(shade,22),2)
        d.rectangle((2,2,509,253),outline=tone(shade,25),width=4)
        yield 'lv_cover'+str(k),age(im,.51)
    im,d=canvas('#c4b9a3',128,256)
    d.rounded_rectangle((4,3,124,251),13,outline='#928977',width=3)
    d.line((21,4,21,248),'#6d7771',4)
    d.line((26,4,26,248),'#7b837b',2)
    yield 'lv_tick',age(im,.52)
    im,d=canvas('#746553',128,512)
    for y,h in ((4,123),(131,307),(444,63)):
        d.rectangle((5,y,122,y+h),'#897960',outline='#413c31',width=3)
        d.line((10,y+3,119,y+3),'#ad9777',3)
        d.rounded_rectangle((85,y+h//2-5,110,y+h//2+5),3,'#2c322f')
        d.line((88,y+h//2-3,108,y+h//2-3),'#b4aca1',2)
    for y in range(16,58,10):d.line((23,y,107,y),'#4e4437',4)
    d.rectangle((14,157,67,186),'#c9b790')
    d.line((20,164,55,164),'#657676',2)
    d.line((21,174,60,174),'#735753',3)
    yield 'lv_wardrobe',age(im,.89)
    yield 'lv_drawers',age(im.crop((0,0,128,128)).resize((256,128)),.63)
    im,d=canvas('#463b32',512,512)
    for start,end,handle in ((6,251,227),(258,505,277)):
        for y,b in ((5,128),(134,488)):
            for u in range(start,end):
                grain=4*math.sin(u*.09)+rng.randint(-5,5)
                d.line((u,y,u,b),tone((132,114,87),grain))
            d.line((start,b,start,y,end,y),'#ab926f',4)
            a=y+76
            d.rounded_rectangle((handle-10,a,handle+10,a+35),4,'#403f37')
            d.rectangle((handle-7,a+3,handle+6,a+10),'#a6ac9c')
            d.ellipse((handle-4,a+47,handle+4,a+55),'#504c41')
        for i in range(4):
            a=38+i*10
            d.line((start+60,a,end-70,a),'#443e34',4)
        d.line((start,494,end,494),'#736451',6)
    yield 'lv_twincup',age(im,.82)
    im,d=canvas('#352d27',512,256)
    for k,z in enumerate((78,162,246)):
        x=12
        while x<290+k*25:
            t=z-rng.randint(43,69)
            w=rng.randint(7,23)
            c=rng.choice(((78,102,108),(109,64,53),(138,118,85),(73,95,76),(144,143,130)))
            d.rectangle((x,t,x+w,z-1),c)
            d.line((x,t,x,z-1),tone(c,-39),2)
            d.line((x+2,t+9,x+w,t+9),tone(c,46),3)
            d.line((x+2,z-11,x+w,z-11),tone(c,33),2)
            x+=w+1
        for q in (362,432):
            c=rng.choice(((73,87,87),(143,124,91),(103,94,84)))
            t=z-rng.randint(26,53)
            d.rectangle((q,t,q+65,z-1),c)
            d.rectangle((q-1,t,q+66,t+6),tone(c,19))
            d.rectangle((q+18,t+13,q+47,t+19),'#cbc5a9')
        d.line((3,z+3,509,z+3),'#8a7455',7)
        d.line((3,z,509,z),'#ac936f',2)
    for q in (5,352,506):d.line((q,0,q,255),'#8e7655',7)
    yield 'lv_books',age(im,.71)
    # Retain clear sight through the recessed openings. Only the screen,
    # locking stile and a gathered curtain occupy pixels on this sheet.
    for i in range(2):
        im=Image.new('RGBA',(1024,256))
        d=ImageDraw.Draw(im)
        for x in (0,253,506,759,1009):
            d.rectangle((x,0,x+14,255),'#454d4a')
            d.line((x+3,0,x+3,255),'#989d91',5)
            d.line((x+9,0,x+9,255),'#676d67',3)
        for y in (1,56,245):
            d.rectangle((1,y,1023,y+10),'#3d4543')
            d.line((1,y+2,1023,y+2),'#a1a598',3)
        d.rectangle((500,163,512,199),'#353634')
        d.line((506,166,506,194),'#b1b0a7',4)
        base=(94,87,75) if i else (68,86,88)
        for x in range(245 if i else 157):
            k=22*math.sin(x/6)+12*math.cos(x/14)
            h=238+int(5*math.cos(x/9))
            d.line((x,4,x,h),tone(base,k))
            d.line((x,h-13,x,h-10),tone(base,k+17))
        if i:im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        yield 'scare_lv_sash'+str(i),im
    for k in range(3):
        im,d=canvas('#58493b',512,256)
        d.rectangle((7,104,501,246),'#756650')
        d.rectangle((6,4,506,98),'#2d2924')
        for x in range(19,rng.randrange(164,432),24):
            t=rng.randint(15,48)
            c=rng.choice(((83,101,94),(86,63,55),(144,126,93),(57,80,89)))
            d.rectangle((x,t,x+20,93),c)
            d.line((x+2,t+9,x+18,t+9),tone(c,56),4)
            d.line((x+1,t,x+1,92),tone(c,-19),3)
        d.rectangle((3,94,509,105),'#9e8662')
        d.line((2,107,509,107),'#402f26',5)
        for i in range(2+k):
            x,y=rng.randint(29,373),rng.randint(118,151)
            d.rectangle((x+4,y+3,x+109,y+77),'#503a31')
            d.rectangle((x,y,x+106,y+74),rng.choice(('#beb6a0','#b9b3a2','#b4a979')))
            d.rectangle((x+31,y-6,x+67,y+5),'#997d50')
            for z in range(12,61,9):d.line((x+9,y+z,x+rng.randint(56,95),y+z),'#756954',2)
        yield 'lv_cubby'+str(k),age(im,.74)


def paints():
    rng=random.Random(51232)
    for name,col,sw,sh in (('clay',(129,91,74),18,7),('paving',(128,124,111),64,32),
                            ('terrazzo',(158,154,137),64,64)):
        span=512 if name=='clay' else 256
        im,d=masonry(span,span,col,rng,sw,sh)
        if name=='terrazzo':
            for k in range(1060):
                d.point((rng.randrange(256),rng.randrange(256)),tone(col,rng.randint(-67,37)))
        yield 'lv_'+name,age(im)
    im,d=masonry(512,128,(94,90,82),rng,64,31)
    for _ in range(320):
        x=rng.randint(0,511)
        y=rng.randint(90,134)
        d.line((x,y,x,127),tone((72,69,61),rng.randint(-18,19)),rng.randint(1,5))
    yield 'lv_wainscot',age(im,1.22)
    for name,im in components(rng):yield 'lv_'+name,im
    yield from clinic(rng)
    from . import clinic_floors
    yield from clinic_floors.paints()
    from . import office_floors
    yield from office_floors.paints()
    from . import emergency_kit
    yield from emergency_kit.paints()
    from . import shop_depth
    yield from shop_depth.paints()
    from . import forum_detail,field_rooms
    yield from forum_detail.paints()
    yield from field_rooms.paints()
    yield from food(rng)
    yield from loft_art()
    yield from counters()
    for i,(text,bg) in enumerate((('小碗菜','#503e34'),('羊肉面','#404d3a'),('江南风味','#234346'),
                                  ('热饮  ·  茶点','#543f37'),('杂粮煎饼','#793628'),('家常菜','#683e28'),
                                  ('渔粉','#2b4446'),('现炒盖饭','#442e24'))):
        im,d=canvas(bg,1024,128)
        d.line((0,5,1023,5),'#b49e7e',2)
        for j in range(9):d.line((j*128,0,j*128,128),'#302a24',2)
        label(d,(516,62),text,753,99,'#1d211e')
        label(d,(510,56),text,753,99,'#dfd3a8')
        d.line((1,120,1022,120),'#332e27',8)
        yield 'lv_shop'+str(i),age(im,1.08)
    for name,bg in [('awning',(116,58,51)),('shade',(43,68,64))]:
        im,d=canvas(bg,256,128)
        for x in range(0,256,32):
            d.rectangle((x+19,0,x+31,128),'#bab099')
            d.line((x+5,0,x+5,128),tone(bg,-18),3)
        yield 'lv_'+name,age(im)
    for style in ('old','grad','tower'):
        for n in range(1,4):
            yield 'lv_'+style+str(n),field(style,n)
    yield 'lv_old3b',field('old',3,1)
