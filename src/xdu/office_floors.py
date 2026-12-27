"""The main office block. The two side passages and cross hall stay open.

Rooms 206, 414, 602, 603 and 701 are documented uses on these floors.
Their positions, the stair cores and the other partitions are interpretive.
The first chapter still has two independent ways to open the same gate.
"""
from copy import copy
from math import cos,sin,pi
from source import HIDE,mat
from .floor_tools import Frame

DECKS=(154,310,466,622,778,934)


def _open(f):
    # Cut through the existing hall shell. Trim its baseboards and shallow
    # conduit on both sides of each opening. Retain the transoms and trunking.
    kept=[]
    removed=doors=0
    for o in f.s.boxes:
        if o.group!='admin' or o.owner:
            kept.append(o)
            continue
        l,b,z,r,t,h=o.b
        l-=f.x
        r-=f.x
        b-=f.y
        t-=f.y
        if (l,b,z,r,t,h) in ((-980,-570,154,980,570,1084),(-998,-588,138,998,588,154)):
            removed+=1
            continue
        if 88<=b<t<=115 and z<114 and h>6 and (l<260 and r>162 or l<-162 and r>-260):
            a,c=(-260,-162) if l<0 else (162,260)
            def piece(u,v,w,H):
                if v<=u or H<=w:return
                p=copy(o)
                p.mats=list(o.mats)
                p.b=(*f.at(u,b,w),*f.at(v,t,H))
                kept.append(p)
            piece(l,a,z,h)
            piece(c,r,z,h)
            if h>114:
                piece(a,c,114,h)
                doors+=1
            continue
        kept.append(o)
    assert (removed,doors)==(2,2),('office block',removed,doors)
    f.s.boxes=kept
    for k in (-1,1):
        x=211*k
        f.box(x-49,93,111,x+49,113,114,'wc_metal')
        for l in (x-49,x+46):
            f.box(l,93,6,l+3,113,111,'wc_return')


def _masonry(f):
    S,B=f.solid,f.box
    for x in (-980,960):
        S(x,-570,154,x+20,570,1084,'wc_lime154')
    for y in (-570,550):
        S(-960,y,154,960,y+20,1084,'wc_lime154')
    # The headhouse and exterior multi-storey reveals stay in situ.
    S(-960,-550,1074,960,550,1084,'ceiling')
    for sign in (-1,1):
        def wall(a,b,z,c,d,h,col='wc_lime6'):
            a,c=sorted((a*sign,c*sign))
            S(a,b,z,c,d,h,col)
        # Neither bank enters the two working offices on the first floor.
        wall(146,110,6,162,428,138)
        wall(372,110,6,384,428,138)
        wall(162,416,6,372,428,138)
        for a,c in ((146,162),(372,384)):
            wall(a,101,138,c,408,1074,'wc_return')
        wall(260,132,6,274,405,1074,'wc_sill')
        # Under stair enclosures. No accessible dead space below the treads.
        wall(274,110,6,372,416,138,'wc_lime6')
        wall(260,110,6,274,132,138,'wc_lime6')
    for k,z in enumerate(DECKS):
        start,end=(140,404) if k==0 else (140,400)
        a,c=(162,260) if k%2==0 else (274,372)
        width,height=(998,588) if k==0 else (960,550)
        def floor(l,b,r,t):
            S(l,b,z-16,r,t,z,'wc_sill',{4:'ceiling',5:'in_lecture'})
        floor(-width,-height,width,start)
        floor(-width,end,width,height)
        floor(-a,start,a,end)
        floor(c,start,width,end)
        floor(-width,start,-c,end)
        if k==0:
            for sign in (-1,1):
                # Preserve the opening from the old main hall into the original room.
                f.lamp(211*sign,123,138,(83,98,98),165)


def _stairs(f):
    # Opposed 98-HU flights, full-width intermediate landings. The lower
    # hall has a 6 HU finished floor on the ground raster.
    S,B=f.solid,f.box
    for k,z in enumerate(DECKS):
        old=DECKS[k-1] if k else 0
        a,p,q,n,d= (211,140,24,11,14) if k==0 else (
            (323,400,20,13,12) if k%2 else (211,140,20,13,12))
        step=-1 if k%2 else 1
        stairs=[]
        h=1074 if z==934 else z+140
        for sign in (-1,1):
            mid=a*sign
            l,r=mid-49,mid+49
            stairs.append((*f.at(mid,p,0)[:2],0,step,98,n,q,d))
            for j in range(n):
                t=p+step*q*j
                b=min(t,t+step*q)
                top=old+d*(j+1)
                tread=S(l,b,old if old else 6,r,b+q,top,'wc_sill',{5:'lv_terrazzo'})
                tread.nav_skip=True
                B(l+1,t+step*2-1,top,r-1,t+step*2+1,top+1,'wc_metal')
            # Bracketed outside handrail. The spine is continuous where
            # the upper floor crosses the adjacent stair opening.
            x=mid+sign*(-44 if k%2==0 else 44)
            f.rail((x,p,old+d+35),(x,p+step*q*(n-1),z+35),2,'wr_oak')
            for j in (0,n//2,n-1):
                v=p+step*q*j
                w=old+d*(j+1)+28
                f.rail((x,v,w),(x+(x-mid)*.15,v,w),1.5,'iron',4)
                f.rail((x,v,w),(x,v,w+5),1.6,'iron',4)
            # The blank end over the first tread has a concrete upstand.
            y=p-10 if step>0 else p
            S(l,y,z,r,y+10,z+48,'wc_lime'+str(z),{5:'wc_sill'})
            B(l-1,y-1,z+48,r+1,y+11,z+51,'wr_oak')
            f.lamp(264*sign,470,h,(102,104,91),178)
            f.lamp(268*sign,49,h,(89,105,103),212)
        f.s.upper.append(dict(bounds=f.bounds(-970,-560,970,560),z=z,from_z=old,
                              stairs=stairs,voids=[],_group='admin',_tier=2))


# Only numbers paired with a function in a university publication are legible.
LABELS={'204':'教务','206':'','209':'课程教材','211':'学籍','212':'资助与辅导',
        '213':'综合','214':'学生管理','301':'校工会','306':'国际合作与交流',
        '317':'国际合作与交流','414':'会议室','507':'会议室','601':'接待室',
        '602':'会议室','603':'会议室','701':'职工之家','702':'文印室',
        'reading':'图书漂流角','milk':'母婴室','bar':'水吧'}


def paints():
    from furniture import Face
    # These rooms have a continuous inner reveal. Roller shades are at
    # different heights. A few taller silhouettes can be seen through the
    # unshaded strip. The frame, sash and sill itself are brushwork.
    for k in range(5):
        a=Face(468,332,'#202d36')
        a.rng.seed(5440+k)
        a.fade((3,3,465,329),'#394753','#505557')
        for x in range(-16,460,53):
            u=x+a.rng.randint(-4,6)
            y=a.rng.randint(122,267)
            a.box((u,y,u+60,329),'#26303a')
            for r in range(y+11,320,17):
                for t in range(u+5,u+54,13):
                    if a.rng.random()<.36:a.box((t,r,t+5,r+6),a.rng.choice(['#635745','#4a5253','#36424e']))
        for i in range(34):
            x=a.rng.randint(0,465)
            y=a.rng.randrange(3,303)
            a.line((x,y,x-4,y+a.rng.randint(6,57)),(169,180,188,26),a.rng.randint(1,3))
        for x,y in ((0,0),(234,1)):
            end=((123,123),(104,238),(305,272),(218,124),(309,310))[k][y]
            for p in range(5,end,7):
                tint=a.rng.randrange(-4,4)
                a.line((x+3,p,x+230,p),tuple(v+tint for v in ((104,101,87) if k%2 else (86,95,96))),6)
                a.line((x+3,p+1,x+230,p+1),(171,173,163,116),1)
            a.line((x+4,end-1,x+230,end),(46,46,43),4)
            for u in (x+24,x+202):
                a.line((u,6,u,end),(55,51,46,153),3)
            if k in (0,1,2):
                a.line((x+218,5,x+218,238),'#8c8a7f',2)
                a.box((x+215,236,x+221,248),'#595850')
        for b in range(2):
            a.box((b*452,0,b*452+15,331),'#424948')
            a.line((b*452+11,4,b*452+11,327),'#7b817c',2)
        a.line((0,91,467,91),'#252d2e',10)
        a.line((0,96,467,96),'#92948e',3)
        yield 'oa_blind'+str(k),a.result((512,256),4)
    for key,txt in LABELS.items():
        a=Face(460,154,'#68635a')
        a.panel((2,2,457,151),'#beb6a9',4)
        a.fade((11,10,449,143),'#263437','#273d48')
        num=key.isdigit()
        if num:
            a.label(96 if txt else 230,72,key,71 if txt else 83,'#e5daca','mono')
            if txt:a.line((173,35,173,118),'#aa9870',3)
        if txt:
            a.label(308 if num else 230,74,txt,min((245 if num else 384)//len(txt),65),'#dcd6bb','print')
        a.screws((18,19,441,134))
        yield 'oa_'+key,a.result((256,128),4)
    # Worn LCD, dot matrix stub and a notice next to the feed button.
    a=Face(462,319,'#172426')
    a.label(221,50,'自助打印',47,'#c1cbb8','print')
    a.line((35,92,422,92),'#7e8e85',3)
    a.label(222,155,'上次任务中断',43,'#c3b68d','print')
    a.label(226,239,'按黄键补打回执',35,'#9da899','print')
    for j in range(10,310,4):a.line((9,j,451,j),'#394748',1)
    for i in range(66):
        y=a.rng.randint(14,292)
        x=a.rng.randint(38,330)
        a.line((x,y,x+a.rng.randint(2,39),y),'#655954',1)
    yield 'oa_out',a.result((256,256),3)
    a=Face(414,451,'#d0cbb2')
    for k in range(4,450,18):
        for x in (7,402):a.oval((x-3,k,x+3,k+6),'#776f57')
    a.label(207,43,'补打回执',50,'#313b37','print')
    a.line((20,80,392,80),'#64675b',3)
    for k,(key,txt) in enumerate((('接收端','文印室 702'),('提交时间','02:17'),('请求份数','4'),('出纸份数','5'))):
        y=126+k*65
        a.label(104,y,key,34,'#3c4137','print')
        a.label(289,y,txt,35,'#423a35' if k!=3 else '#743526','print')
        for j in range(33,376,14):a.line((j,y+33,j+6,y+33),'#777363',1)
    a.label(202,396,'多的那张别拿。',38,'#783e34','hand')
    for i in range(70):
        x=a.rng.randrange(19,374)
        y=a.rng.randrange(6,441)
        a.line((x,y,x+10,y),'#c3bda4',a.rng.randrange(1,3))
    yield 'oa_stub',a.result((256,256),3)
    for level in range(1,8):
        a=Face(198,198,'#4b5152')
        a.panel((4,4,193,193),'#8e8c7e',4)
        a.label(99,92,str(level),124,'#c6c9c0','print')
        a.screws((12,12,186,186))
        yield 'oa_landing'+str(level),a.result((64,64),4)
    # A circular clock has a case, dial, painted hands and brass mounting stud.
    a=Face(352,352,'#352d25')
    a.oval((4,4,347,347),'#1d2020','#9a9176',7)
    a.oval((21,21,331,331),'#d5d1bb','#706f61',6)
    for j in range(60):
        ang=j*pi/30
        def p(r):return 176+round(r*sin(ang)),176-round(r*cos(ang))
        a.line((*p(132 if j%5 else 121),*p(143)),'#302e29',3 if j%5 else 5)
        if j%5==0:a.label(*p(98),str(j//5 or 12),38,'#272d2a','mono')
    a.line((241,123,176,176,69,247),'#262621',10)
    a.line((193,164,176,176,177,38),'#76392e',3)
    a.oval((168,168,184,184),'#92704a')
    yield 'oa_clock',a.result((128,128),2)
    # Red diodes left almost dark. The projector screen has a water mark
    # along the torn lower corner instead of invented meeting text.
    a=Face(768,270,'#191b1b')
    for x in range(5,768,6):
        for y in range(5,270,6):
            a.box((x,y,x+2,y+2),'#562a21' if not 569<x<635 else '#211b1b')
    a.line((4,57,762,57,762,62,4,62),'#45221b',2)
    a.line((64,230,700,230),'#492e24',2)
    yield 'oa_led',a.result((512,256),3)
    a=Face(624,356,'#242628')
    a.fade((8,8,615,347),'#aeaea2','#cbc9b9')
    for x in range(14,607,7):
        y=a.rng.randint(310,345) if x>474 else a.rng.randint(340,346)
        a.line((x,y,x,347),'#ada797',a.rng.randint(1,4))
    yield 'oa_screen',a.result((512,256),3)
    a=Face(550,414,'#6b635b')
    a.panel((8,6,544,408),'#a7a192',6)
    a.box((20,21,529,394),'#41423f')
    for j in range(28,530,13):
        a.line((j,23,j,392),'#4b4841',8)
    for i,txt in enumerate(['下班前记得清空队列','凌晨两点又打了四张。','每张都少了一个人。']):
        x=39+17*i
        y=39+114*i
        a.poly([(x,y),(482,y-12),(490,y+71),(x+5,y+82)],['#d1cab1','#c5c9b7','#babca8'][i])
        a.label(271,y+29,txt,39 if i<2 else 42,['#424647','#42342f','#5e3024'][i],'hand' if i else 'print')
        a.oval((x+15,y+6,x+23,y+14),'#762e26')
    yield 'oa_queue',a.result((256,256),4)
    a=Face(664,132,'#53483c')
    for j in range(3):
        x=j*219+7
        a.panel((x,7,x+214,124),'#918676',3)
        a.panel((x+38,18,x+176,56),'#c0bca7',2)
        a.line((x+78,86,x+139,86),'#454641',10)
        a.line((x+78,81,x+139,81),'#7c7b72',5)
    yield 'oa_file',a.result((256,64),4)
    for key,top,bottom in [('rust','#95624a','#81462f'),('cream','#b6a789','#7c7160'),
                           ('blue','#34516c','#1c3342'),('walnut','#73503b','#493527')]:
        a=Face(256,256,top)
        a.fade((0,0,255,255),top,bottom)
        for _ in range(320):
            x,y=a.rng.randrange(256),a.rng.randrange(256)
            a.line((x,y,x+(a.rng.randint(15,94) if key=='walnut' else 2),y),top)
        yield 'oa_'+key,a.result((128,128),5)


from .clinic_floors import Bay


class Office(Bay):
    """The long side of each bay faces the corridor at v=435."""
    def __init__(self,f,l,r,z,d,task,style):
        super().__init__(f,(l+r)//2,-550*d,z,d,435,r-l,140)
        self.key=task
        self.seed=style
        self.u=(r-l)//2-6
        self.side=1 if style%2 else -1

    def enter(self):
        q=self.rect
        w=self.u
        col='wc_lime'+str(self.z)
        # The doorway into the studios is always on the actual circulation
        # side. Only the larger rooms have double leaves and sight glass.
        double=self.key in ('414','507','601','602','603','701')
        a=62 if double else 46
        x=(w-a-87)*self.side if w>201 else 0
        if self.key in ('206','301'):x=52
        self.entry=x
        l,r=x-a,x+a
        for j,k in ((-w,l),(r,w)):
            q(j,435,0,k,449,140,col,solid=True)
            q(j,449,0,k,451,9,'wc_plinth')
        q(l,435,109,r,449,140,col,solid=True)
        for j in (l,r-3):q(j,433,1,j+3,450,109,'oa_walnut')
        q(l,433,106,r,451,109,'oa_walnut')
        q(l,433,0,r,452,1,'wc_sill')
        if self.key in LABELS:
            u=l-42 if l+w>=82 else r+42
            q(u-34,449,64,u+34,452,86,'wc_metal','oa_'+self.key)
        if double:
            # Timber leaves resting against the inner wall. Recessed glass,
            # rails and a separate pull, rather than a printed door handle.
            for a,sgn in ((l,-1),(r,1)):
                p,t=sorted((a,a+sgn*61))
                q(p,430,1,t,435,41,'oa_walnut')
                q(p,430,96,t,435,106,'oa_walnut')
                q(p,430,41,p+17,435,96,'oa_walnut')
                q(t-17,430,41,t,435,96,'oa_walnut')
                q(p+17,432,41,t-17,434,96,'wc_smoke')
                u=a+sgn*52
                q(u-2,426,42,u+2,430,67,'gold')
                q(p+1,429,2,t-1,430,10,'wc_metal')
        # Crossing the whole door in both directions is replayed against
        # the compiled hull, not just the graph used to plan the staircase.
        self.f.s.admin_rooms.append((self.key,self.x+x,self.d,self.z))
        yards=max(1,round(self.w/156))
        span=(self.w-30)//yards
        half=(span*yards-17)//2
        q(-half-5,0,33,half+5,14,37,'wc_sill')
        q(-half-3,0,120,half+3,7,124,'wc_return')
        for k in range(yards):
            u=round((k-(yards-1)*.5)*span)
            a=u-(span-17)//2
            b=a+span-17
            q(a,0,37,b,2,120,'iron','oa_blind'+str((self.seed*2+k+self.z//156)%5))
            q(u-2,2,37,u+2,8,120,'wc_metal')
            if (self.seed+k)%4==0:
                q(a,2,96,b,9,99,'wc_sill')
        cols=[(110,108,97),(94,101,98),(88,96,111),(121,103,80)]
        for k in range(max(1,round(self.w/283))):
            n=max(1,round(self.w/283))
            u=round(self.w*(k+.5)/n-self.w*.5)
            self.light(u,133,cols[(self.seed+k)%4],238)
            self.light(u,318,cols[(self.seed*3+k)%4] if (self.seed+k)%7 else None,239)

    def files(self,x,v,flip=1):
        self.prop('filegroup','_office/filecabinet01group',x,v,0,0 if flip>0 else 180)
        self.rect(x-14,v-32,0,x+14,v+32,63,HIDE,solid=True)
        if self.seed%3:
            self.prop('filebox','/cs_office/file_box',x,v-17,63.1,0)
            self.prop('clipboard','_interiors/clipboard01',x+1,v+10,63.1,29)

    def longdesk(self,x,v,width=126,tone='deskoak',height=32):
        q=self.rect
        l=x-width//2
        r=l+width
        q(l,v-22,height-4,r,v+22,height,tone,solid=True)
        for u in (l+4,r-10):q(u,v-19,0,u+6,v+19,height-4,'wc_metal',solid=True)
        q(l+10,v-18,6,r-10,v-14,height-4,tone)

    def visitor(self,x,v,angle=90):
        self.prop('chair','_interiors/chair_office2',x,v,0,angle)
        self.rect(x-11,v-11,0,x+11,v+11,35,HIDE,solid=True)

    def water(self,x,v,side):
        self.prop('cooler','_interiors/water_cooler',x,v,0,90 if not side else (0 if side<0 else 180))
        self.rect(x-8,v-7,0,x+8,v+7,59,HIDE,solid=True)

    def machine(self,x,v):
        self.longdesk(x,v,104,'wc_sill',37)
        self.prop('printer','_interiors/printer',x-15,v,37.04,91)
        self.prop('filebox','/cs_office/file_box',x+29,v,37,81)
        self.rect(x+10,v-8,37,x+18,v+9,40,'paper')

    def deskoff(self,x,v,flip,active):
        self.prop('workdesk','_office/desk_01',x,v,0,90*flip)
        self.rect(x-51,v-21,0,x+51,v+21,31,HIDE,solid=True)
        self.visitor(x+7*flip,v+41*flip,-90*flip+self.seed%7*4-10)
        if active:
            self.prop('monitor','_interiors/computer_monitor',x+8,v-10*flip,32,90*flip)
            self.prop('keyboard','_c17/computer01_keyboard',x+8,v+9*flip,32,92*flip)
            self.prop('mug','/cs_office/coffee_mug',x-25,v-8,32,-23)
        elif self.seed%2:
            self.prop('filebox','/cs_office/file_box',x-21,v,32,3)
        else:
            self.prop('desklamp','_interiors/lamp_table01',x-36,v-4,31.4,62)
        self.prop('clipboard','_interiors/clipboard01',x+35,v+2,32,13+7*self.seed)

    def generic(self):
        # Vary orientation, visitor chairs, service bays and open archives.
        q=self.rect
        w=self.u
        side=self.side
        split=self.key in ('206','301')
        if split:
            # Two rooms with a separate outer-room service desk, documented
            # for the ticket desk of 301 and the two-part 206.
            q(-w,200,0,-102,212,140,'wc_lime'+str(self.z),solid=True)
            q(-16,200,0,w,212,140,'wc_lime'+str(self.z),solid=True)
            q(-102,200,107,-16,212,140,'wc_lime'+str(self.z),solid=True)
            q(-105,198,105,-13,214,108,'wc_metal')
            q(-100,212,20,-98,214,100,'wr_zinc')
            self.deskoff(w-84,111,-1,True)
            self.files(23-w,80)
            self.deskoff(-23,309,-1,False)
            self.visitor(-33,362,101)
            self.machine(w-70,250)
            self.water(17-w,389,-1)
            return
        self.deskoff((w-107)*side,128,-1,True)
        self.files((w-25)*-side,68,side)
        if w>220:
            self.deskoff((w-110)*-side,232,1,False)
            self.visitor((w-97)*-side,182,103)
            self.machine((w-104)*side,286)
            self.files((w-23)*side,374,-side)
        else:
            self.visitor((w-91)*side,188,79+8*(self.seed%4))
            if self.seed%3==1:
                self.machine((w-78)*-side,302)
            elif self.seed%3==2:
                self.deskoff((w-89)*-side,303,-1,False)
            else:
                self.files((w-25)*-side,205,side)
                self.files((w-25)*-side,278,side)
                self.longdesk((w-70)*side,300,103)
                self.prop('filebox','/cs_office/file_box',(w-70)*side,300,32,16)
        self.water((w-19)*-side,397,-side)

    def talk(self):
        q=self.rect
        half=self.u
        # Photos show a screen set into a dark end wall, with a narrow
        # clock at the head of the table. Use the cross-wall, not the glass.
        cherry=self.key not in ('603','414')
        f=self.f
        back=self.x+half
        middle=210
        plane='oa_walnut' if cherry else ('oa_blue' if self.key=='603' else 'wc_return')
        q(half-7,7,0,half,428,139,plane,solid=True)
        for p in (41,52,63,356,367,378):
            q(half-9,p,4,half-7,p+4,135,'wr_oak' if cherry else 'wr_zinc')
        f.sign(back-7,self.y+middle,self.z+47,177,67,0,
               'oa_led' if self.key=='602' else 'oa_screen')
        f.sign(back-7,self.y+336,self.z+92,28,28,0,'oa_clock')
        q(half-12,118,113,half-7,301,118,'iron')
        q(half-14,109,40,half-7,312,45,'wr_oak')
        if self.key in ('602','603'):
            for x in (-half+61,half-72):
                q(x-20,14,0,x+20,48,140,'wc_return',solid=True)
                q(x-21,13,0,x+21,49,11,'wc_plinth')
        if self.key in ('507','602','414'):
            for x in range(23-half,half-110,72):
                q(x,12,14,x+29,17,127,'nr_curtain')
                q(x-2,17,14,x+5,22,127,'wc_sill')
            q(4-half,7,126,half-6,19,131,'wc_metal')
        if self.key=='507':self.hollow()
        else:
            a=half-114
            v=middle
            # Profiled edge of a long oval board table. A low pedestal and
            # hidden top hull make the seat and tabletop actual steps.
            from .lakeside import _prism
            ring=[]
            for h in (1,-1):
                for i in range(9):
                    theta=(i-4)*pi/8
                    u=h*(a-44+44*cos(theta))
                    y=v+h*48*sin(theta)
                    ring.append(self.f.at(self.x+u,self.y+y,0)[:2])
            _prism(f.s,ring,self.z+29,self.z+34,'oa_walnut','wood',True)
            q(36-a,v-48,29,a-36,v+48,34,HIDE,solid=True)
            q(-a+3,v-24,29,a-3,v+24,34,HIDE,solid=True)
            for u in (-a+46,0,a-46):
                q(u-12,v-27,0,u+12,v+27,29,'oa_walnut',solid=True)
                q(u-15,v-30,0,u+15,v+30,3,'wood')
            q(-a+45,v-3,34,a-45,v+3,35,'wr_oak')
            count=(a-41)//49
            for j in range(-count,count+1):
                u=j*49
                for sign in (-1,1):
                    self.delegate(u,v,sign,48,self.key=='602' and (sign==1 or j%2==0))
            self.visitor(-a-22,v,-2)
            self.visitor(a+22,v,174)
            if self.key=='603':self.projector()
        if self.key=='602':self.files(-half+20,354)

    def delegate(self,u,v,sign,depth,hot):
        q=self.rect
        y=v+sign*depth
        self.visitor(u,y+sign*(23+3*(u%3)),-90*sign+u%13-6)
        if hot:
            # Low profile microphone on the gooseneck and folded place card.
            fx,fy=self.x+u+11,self.y+y-sign*11
            z=self.z
            q(u+5,y-sign*11-4,34,u+17,y-sign*11+4,36,'iron')
            self.f.rail((fx,fy,z+36),(fx,fy,z+44),1.1,'wc_metal',4)
            self.f.rail((fx,fy,z+44),(fx,fy+sign*9,z+48),1,'iron',5)
            self.f.rail((fx,fy+sign*9,z+48),(fx,fy+sign*13,z+50),2,'iron',6)
            q(u-15,y-sign*22-1,34,u+4,y-sign*22+1,41,'paper')
            q(u-15,y-sign*22-3,34,u+4,y-sign*22+3,35,'gold')
        if (u+sign)%3==1:self.prop('mug','/cs_office/coffee_mug',u-17,y-sign*10,34.04,73)
        if (u+sign)%3==0:self.prop('clipboard','_interiors/clipboard01',u-6,y-sign*11,34.12,4)

    def projector(self):
        self.rect(62,197,119,68,203,140,'wc_metal')
        self.rect(50,181,107,79,219,119,'wc_sill')
        self.rect(79,184,109,82,193,117,'iron')
        self.rect(55,180,110,66,181,116,'wc_metal')

    def hollow(self):
        q=self.rect
        a=339
        v=215
        for sign in (-1,1):
            y=v+sign*74
            q(-a,y-22,30,a,y+22,34,'deskoak',solid=True)
            for j in range(-6,7):
                x=50*j
                self.delegate(x,v,sign,96,j%3==0)
                if j!=6:q(x+24,y-22,34,x+25,y+22,35,'iron')
                if j%2==0:q(x-3,y-18,0,x+3,y+18,30,'wood',solid=True)
            u=(a-23)*sign
            q(u-23,v-52,30,u+23,v+52,34,'deskoak',solid=True)
            q(u-18,v-5,0,u+18,v+5,30,'wood',solid=True)
            for dy in (-24,24):self.visitor(u+sign*46,v+dy,180 if sign>0 else 0)
            # Twin side monitors and dark upholstered seating.
            x=sign*246
            q(x-59,422,62,x+59,431,123,'iron')
            q(x-55,421,66,x+55,422,119,'wc_smoke')
            self.prop('sofa','_interiors/sofa02',x,392,0,270)
            q(x-49,371,0,x+49,412,32,HIDE,solid=True)
        self.projector()
        for x in range(-480,480,94):q(x,25,138,x+2,420,140,'wr_zinc')
        for y in (91,185,277,371):q(-532,y,138,528,y+2,140,'wr_zinc')
        for x in (-153,0,153):
            self.prop('sofa','_interiors/sofa02',x,46,0,90)
            q(x-49,26,0,x+49,67,30,HIDE,solid=True)

    def easy(self,x,y,yaw=0,shade='01'):
        self.prop('armchair','_interiors/sofa_chair'+shade,x,y,0,yaw)
        self.rect(x-20,y-19,0,x+20,y+19,32,HIDE,solid=True)

    def coffee(self,x,y,vertical=False):
        self.prop('coffee','_interiors/coffee_table_oval',x,y,0,0 if vertical else 90)
        a,b=(14,28) if vertical else (28,14)
        self.rect(x-a,y-b,0,x+a,y+b,20,HIDE,solid=True)
        self.prop('mug','/cs_office/coffee_mug',x-7,y,20.17,-68)

    def greet(self):
        q=self.rect
        # U-shaped reception suite. Broad residual aisles lead to both
        # sides of the group and to the continuous window behind it.
        q(-211,50,0,221,371,1,'carpet')
        # Offset furniture to sit on the carpet surface.
        self.z+=1
        for x in (-123,-40,43,126):
            self.easy(x,92,90)
            self.easy(x,327,270)
        for y in (151,222,293):self.easy(-174,y,0)
        for x in (-84,84):
            self.coffee(x,92,True)
            self.coffee(x,327,True)
        for y in (149,266):self.coffee(93,y)
        self.z-=1
        q(-274,78,12,-263,347,121,'wc_sill')
        q(-263,80,16,-260,344,118,'oa_cream')
        for y in range(87,344,24):
            q(-260,y,42,-257,y+15,72+y%31,'wc_sill')
        q(-274,0,123,266,12,130,'wc_sill')
        for x in (-249,-73,97,234):q(x,12,1,x+19,26,123,'nr_curtain')
        self.water(241,78,1)

    def library(self,x,v,n=5):
        # White open-backed grid. Vary the fill depth rather than putting
        # a flat bookshelf facade in front of a solid wall.
        q=self.rect
        l=x-n*21
        q(l,v,2,l+n*42+3,v+2,104,'wc_return')
        for i in range(n+1):
            q(l+i*42,v,0,l+i*42+3,v+22,105,'wc_sill')
        for j in range(5):
            z=j*24+5
            q(l,v,z,l+n*42+3,v+22,z+3,'wc_sill')
            if j>=4:continue
            for i in range(n):
                k=(i*3+j+7*self.seed)%11
                u=l+42*i+5
                if k==10:continue
                if k==1:
                    self.prop('filebox','/cs_office/file_box',u+17,v+12,z+3)
                elif k==5:
                    q(u,v+4,z+3,u+33,v+20,z+9,'paper')
                    q(u,v+3,z+9,u+27,v+21,z+11,'sage')
                else:
                    q(u,v+3,z+3,u+29+k%8,v+15+k%7,z+17+k%6,
                      'wood',('books','books__1','books__2','books__3')[k%4])
        q(l,v,0,l+n*42+3,v+21,105,HIDE,solid=True)

    def commons(self):
        q=self.rect
        # Reading wall is split by glazed bays. The lounge looks down the
        # line of windows. Low seating never blocks either side of the door.
        for p in (-520,-265,0):
            self.library(p,16)
        for p in (-502,-178,116):
            self.longdesk(p,224,169,'wc_sill')
            for u in (-54,0,54):
                for side in (-1,1):
                    self.visitor(p+u,224+side*(44+abs((p+u)%9)),-90*side+(u%8))
            self.prop('clipboard','_interiors/clipboard01',p+28,230,32,25)
            self.prop('mug','/cs_office/coffee_mug',p-46,213,32,-10)
            self.prop('books','_interiors/books02',p-11,232,32,11)
            self.prop('desklamp','_interiors/lamp_table01',p+68,215,31.34,120)
        for x in (287,451):
            # Original sectional sofa frame, three cushions, rolled arms.
            q(x-71,45,3,x+71,98,14,'wood',solid=True)
            q(x-65,44,14,x+65,55,44,'oa_rust',solid=True)
            for u in (-43,0,43):
                q(x+u-21,55,13,x+u+21,99,23,'oa_rust',solid=True)
                q(x+u-21,54,23,x+u+21,63,45,'oa_rust')
                q(x+u-20,62,43,x+u+20,64,45,'oa_cream')
            for u in (-72,65):
                q(x+u,44,9,x+u+8,98,32,'oa_rust',solid=True)
                q(x+u,49,0,x+u+6,95,9,'iron')
            self.coffee(x,149)
            self.easy(x+31,209,270)
        self.water(-626,332,-1)
        self.library(382,322,6)
        # Window-end sideboard. Used crockery and appliances sit ON it.
        self.counter(540,250)
        self.f.sign(self.x+211,self.y+435,self.z+61,79,26,2,'oa_reading')

    def counter(self,x,v):
        q=self.rect
        q(x-79,v-19,0,x+48,v+19,38,'wr_oak','lv_drawers',solid=True)
        q(x-81,v-21,38,x+80,v+21,42,'wc_sill',solid=True)
        q(x+76,v-19,0,x+80,v+19,38,'wr_oak',solid=True)
        self.prop('fridge','_interiors/fridge_mini',x+62,v,0,90)
        q(x+49,v-11,0,x+74,v+11,33,HIDE,solid=True)
        self.prop('microwave','/cs_office/microwave_static',x-49,v,42,180)
        self.prop('coffeemaker','_interiors/coffee_maker',x+4,v-4,42,92)
        self.prop('mug','/cs_office/coffee_mug',x+18,v+11,42,18)
        self.prop('mug','/cs_office/coffee_mug',x+33,v+7,42,25)
        self.prop('clipboard','_interiors/clipboard01',x+58,v+6,42,-11)

    def printshop(self):
        f=self.f
        q=self.rect
        self.files(-261,79)
        self.files(-261,157)
        self.deskoff(-135,131,-1,True)
        self.machine(-114,284)
        for x,y in ((3,295),(124,295),(241,295)):
            self.machine(x,y)
            q(x-51,y-19,6,x-11,y+21,32,'wc_sill','oa_file')
            self.prop('filebox','/cs_office/file_box',x+22,y+2,0,2)
        # A torn note and the abandoned print queue.
        f.sign(self.x+self.u,self.y+173,self.z+49,106,79,0,'oa_queue')
        for u in (88,189):
            q(u-46,34,0,u+46,90,32,'oa_walnut','oa_file',solid=True)
            q(u-49,32,32,u+49,93,36,'wr_oak',solid=True)
            for j in range(3):
                y=49+17*j
                q(u-33,y-7,36,u-10,y+7,46+j*5,'paper')
                q(u-32,y-8,46+j*5,u-10,y+9,48+j*5,'wc_return')
        self.prop('filebox','/cs_office/file_box',207,63,36,6)
        for x in (-82,2,79,149):
            q(x,111+abs(x%65),0,x+21,139+abs(x%65),1,'paper')
        # One personal stash, well off the critical path. A player who
        # skips this floor can still use the main switch immediately.
        self.longdesk(-226,413,104,'wc_metal')
        for u,key,yaw in ((-240,'shotgun_chrome',9),(-192,'pain_pills',27)):
            from .resupply import ITEMS
            dz,roll,_=ITEMS[key]
            f.s.ent('weapon_'+key+'_spawn',*f.at(self.x+u,self.y+413,self.z+32+dz),
                    targetname='xd_print_'+key,spawnflags=2,solid=6,count=1,
                    angles='0 %d %d'%(yaw,roll))

    def training(self):
        q=self.rect
        f=self.f
        # Rower rails, adjustable seat and flywheel. The two stationary
        # bicycles have spoked flywheels, cranks, pedals and two handles.
        def point(x,y,z):return f.at(self.x+x,self.y+self.d*y,self.z+z)
        def tube(a,b,r=2.1,c='wc_metal',n=6):
            from .fixtures import rod
            rod(f.s,point(*a),point(*b),r,c,n)
        def wheel(x,y,z,r,w):
            from .lakeside import _Frame
            o=_Frame(f.s,*point(x,y,0)[:2],0,self.z)
            o.lathe(0,0,z,[(-w,0.35,'iron'),(-w,r-2,'wc_smoke'),
                           (1-w,r,'iron'),(w-1,r,'wc_metal'),
                           (w,r-2,'iron'),(w,.35,'wc_smoke')],14)
            tube((x,y-w-2,z),(x,y+w+2,z),3,'wr_zinc',7)
        q(-239,63,0,220,354,2,'carpet')
        for x in (-155,-43):
            y=161
            q(x-37,y-18,2,x+37,y+18,40,HIDE,solid=True)
            for u in (-27,29):tube((x+u,y-19,5),(x+u,y+19,5),3,'iron')
            tube((x-27,y,6),(x+29,y,6),3)
            tube((x-27,y,6),(x+15,y,46),3,'wc_smoke')
            tube((x-20,y,56),(x+6,y,6),2)
            tube((x+29,y,6),(x+11,y,56),2)
            tube((x+11,y,56),(x+13,y,63),2)
            tube((x+13,y-15,63),(x+13,y+15,63),1.6,'iron')
            for sign in (-1,1):
                tube((x+13,y+sign*14,63),(x+20,y+sign*14,69),2,'iron')
                tube((x-4,y+sign*6,19),(x-4,y+sign*6,19+sign*9),1.5,'wr_zinc')
                q(x-9,y+sign*11-4,17+sign*9,x+2,y+sign*11+4,20+sign*9,'iron')
            q(x-28,y-8,54,x-10,y+8,60,'iron')
            wheel(x+19,y,21,13,3)
            wheel(x-4,y,19,8,5)
        wheel(170,265,21,17,9)
        q(14,247,2,193,283,29,HIDE,solid=True)
        for x in (25,169):
            tube((x,246,5),(x,284,5),3,'iron')
            tube((x,265,5),(x,265,19),4)
        q(22,260,16,170,270,22,'wc_metal')
        q(73,254,22,98,276,28,'wc_smoke')
        tube((148,265,21),(135,265,44),2.5,'wr_zinc')
        q(128,256,43,141,274,54,'iron','wc_smoke')
        tube((121,249,38),(121,281,38),2.3,'iron')
        tube((156,265,20),(121,265,38),1,'iron',4)
        self.water(247,102,1)
        self.easy(-192,311,0)


def _alumni(f):
    """Reopen the north wing. A gallery joins two genuinely separate shafts."""
    kept=[]
    opened=0
    for o in f.s.boxes:
        if o.group!='admin' or o.owner:
            kept.append(o)
            continue
        l,b,z,r,t,h=o.b
        l-=f.x
        r-=f.x
        b-=f.y
        t-=f.y
        if (l,b,z,r,t,h) in ((-384,720,181,240,2256,1044),(-366,1910,6,-133,2238,181),
                            (-361,1907,6,-138,1910,17),(-366,738,179,-131,2238,180)):
            opened+=1
            continue
        if 550<=b<720 and t<=720 and l<143 and r>-143 and z<450 and h>294:
            # Separate the upper and lower spandrels. Do not scale either
            # of the broad window maps into the small bridge jamb.
            def piece(a,c,u,v):
                if a>=c or u>=v:return
                obj=copy(o)
                obj.mats=list(o.mats)
                obj.b=(*f.at(a,b,u),*f.at(c,t,v))
                kept.append(obj)
            half=110 if b==550 else 143
            piece(l,-half,z,h)
            piece(half,r,z,h)
            piece(max(l,-half),min(r,half),z,294)
            piece(max(l,-half),min(r,half),450,h)
            continue
        if 720<=b<t<=2256 and -384<=l<r<=240 and z<165 and h==181:
            o.b=(*f.at(l,b,z),*f.at(r,t,165))
        if b>=708 and -13<=l<r<=13 and 171<=z<h<=181:
            o.b=(*f.at(l,b,z-16),*f.at(r,t,h-16))
        if b>=720 and l==-120 and z==146 and h==177:
            o.b=(*f.at(l,b,z-13),*f.at(r,t,h-13))
        kept.append(o)
    # The additional skirting under the closed door belongs to wallcraft,
    # a detail pass applied to the playable chapter only.
    assert opened==(4 if hasattr(f.s,'chapter') else 3),opened
    f.s.boxes=kept
    S,B=f.solid,f.box
    S(-384,720,450,240,2256,1044,'brick',{5:'roof',4:'ceiling'})
    # Elevated passage over the public arcade, with recessed glazing in
    # three bays. A continuous 220 HU clear opening at either end.
    S(-143,570,294,143,720,310,'silver',{4:'ceiling',5:'in_lecture'})
    S(-143,570,450,143,720,1016,'glazing',{4:'ceiling',5:'roof'})
    for l,r in ((-143,-110),(110,143)):
        face=1 if r<0 else 0
        x=r if face==1 else l
        S(l,570,310,r,720,450,'glazing',{face:'wc_smoke'})
        x1,x2=sorted((x,x+(4 if x<0 else -4)))
        B(x1,570,310,x2,720,351,'wc_sill')
        B(x1-1,570,351,x2+1,720,355,'wr_oak')
        B(x1,570,429,x2,720,450,'wc_return')
        for j in (570,618,669,715):
            B(x1,j,355,x2,j+5,429,'wc_metal')
    f.lamp(0,640,450,(91,117,119),182,True)
    for x in (-384,222):
        S(x,720,180,x+18,2256,450,'brick',{1 if x<0 else 0:'wc_lime154'})
    S(-366,2238,180,222,2256,450,'wc_lime154')
    S(-366,720,180,222,738,294,'wc_lime154')
    for l,r in ((-366,-110),(110,222)):
        S(l,720,310,r,738,450,'wc_lime310')
    for x,y,step,w,n,run,rise,old,z,c in (
            (-192,1882,1,104,15,18,12,0,180,294),
            (-68,2136,-1,100,10,22,13,180,310,450)):
        l,r=x-w//2,x+w//2
        b,t=sorted((y,y+step*run*n))
        for a,u,m,v in ((-384,720,240,b),(-384,t,240,2256),(-384,b,l,t),(r,b,240,t)):
            S(a,u,z-(15 if old==0 else 16),m,v,z,'wc_sill',{4:'ceiling',5:'lv_terrazzo'})
        for k in range(n):
            u=y+step*run*k
            h=old+rise*(k+1)
            v=min(u,u+step*run)
            slab=S(l,v,max(old,6),r,v+run,h,'wc_sill',{5:'lv_terrazzo'})
            slab.nav_skip=True
            B(l+1,u+step*2-1,h,r-1,u+step*2+1,h+1,'wr_zinc')
        for a in (l-9,r):
            S(a,b,max(old,6),a+9,t,z+42,'wc_return')
            B(a-1,b,z+42,a+10,t,z+46,'wr_oak')
            x0=a+14 if a<l else a-5
            f.rail((x0,y,old+rise+33),(x0,y+step*run*(n-1),z+33),1.8,'wr_zinc')
        v=y-10 if step>0 else y
        S(l,v,z,r,v+10,z+42,'wc_return')
        B(l-1,v,z+42,r+1,v+10,z+46,'wr_oak')
        f.lamp(x,2184,c,(104,119,114),194)
        f.lamp(x,1810,c,(117,101,81),203)
        deck=dict(bounds=f.bounds(-384,720,240,2256),z=z,from_z=old,
                  stairs=[(*f.at(x,y,0)[:2],0,step,w,n,run,rise)],voids=[],
                  _group='admin',_tier=2)
        if z==310:
            deck['gallery']=[(f.bounds(-79,530,79,738),(z,)*4)]
        f.s.upper.append(deck)
    _salons(f)


def _salons(f):
    S,B=f.solid,f.box
    # The second-floor salon has an unbroken central view towards the
    # screen. On the third floor the exhibits flank a free passage.
    for z,ceiling in ((180,294),(310,450)):
        for k in range(5):
            y=750+211*k
            for x,face in ((-366,1),(222,0)):
                a,b=(x,x+3) if x<0 else (x-3,x)
                B(a,y,z+25,b,y+187,z+94,'wr_zinc',{face:'wc_smoke'})
                B(a-4,y-2,z+21,b+4,y+189,z+25,'wc_sill')
                B(a-1,y+91,z+25,b+1,y+96,z+94,'wr_zinc')
                B(a-3,y-4,z+91,b+3,y+191,z+97,'wr_zinc')
                a,b=(x+6,x+9) if x<0 else (x-9,x-6)
                for u in range(0,45+10*(k%3),8):
                    B(a+u%3,y+u,z+18,b+u%3,y+u+8,z+93,'nr_curtain')
        for x in (-218,73):
            for i,y in enumerate((859,1088,1323,1596)):
                f.lamp(x,y,ceiling,(120,106,81) if (x+i)%4 else (69,87,83),217)
        for l,r in ((-366,-148),(4,222)):
            S(l,1382,z,r,1397,ceiling,'wc_return')
            B(l,1397,z,r,1399,z+12,'wc_plinth')
            B(l,1379,z,r,1382,z+11,'wc_plinth')
        S(-148,1382,z+102,4,1397,ceiling,'wc_return')
        B(-148,1382,z+99,4,1398,z+102,'oa_walnut')
        for a in (-148,0):B(a,1381,z,a+4,1398,z+99,'oa_walnut')
        f.sign(115,1397,z+35,176,67,3,'east_album' if z==180 else 'east_archive')
        f.sign(-251,1397,z+35,173,67,3,'east_archive' if z==180 else 'east_album')
        a=Office(f,-366,222,z,1,'salon',1)
        a.y=738
        a.water(267,702,1)
        a.files(261,1285,-1)
        a.files(261,1363,-1)
        # A pair of small conversation groups just off the east window.
        a.easy(213,845,258)
        a.coffee(212,900,True)
        a.easy(205,966,114)
        a.easy(-217,878,12,'02')
        a.coffee(-149,878,True)
    # Second-floor panel and audience. A real opening behind the desk
    # allows a player to get to the lectern and either side of the room.
    a=Office(f,-366,222,180,1,'salon',0)
    a.y=738
    f.sign(-72,738,211,248,74,3,'east_screen')
    for i in (-1,1):
        for k in range(5):
            u=-72+i*(136+k*13)
            B(u-5,738,181,u+5,746,293,'oa_walnut')
        a.longdesk(i*82,137,164,'oa_walnut')
        for x in (42,124):
            a.visitor(i*x,83,90)
            a.prop('mug','/cs_office/coffee_mug',i*x+19,135,32.1,48)
        for j in range(4):
            y=277+88*j
            a.longdesk(i*136,y,164,'deskoak')
            for h in range(3):
                u=i*(80+55*h)
                if (j+h+i)%8!=0:a.visitor(u,y+46,-90+j*2+h)
                if (j+h)%3==1:a.prop('clipboard','_interiors/clipboard01',u,y,32.2,h*6-17)
    B(-75,1103,274,-69,1109,294,'wc_metal')
    B(-86,1086,263,-57,1126,274,'wc_sill')
    B(-79,1082,266,-65,1086,271,'iron')
    a=Office(f,-366,222,310,1,'exhibits',0)
    a.y=738
    for j,(key,u,v) in enumerate((('east_album',-160,155),('east_archive',-160,463),
                                  ('east_archive',200,155),('east_album',200,463))):
        # Double sided framed photographs on two splayed feet, and a
        # shallow sloping case of files at the bottom of each panel.
        x=u-72
        y=v+738
        face=1 if u<0 else 0
        d=1 if u<0 else -1
        S(x-6,y-106,341,x+6,y+106,425,'oa_walnut')
        f.sign(x+6*d,y,345,200,76,face,key)
        f.sign(x-6*d,y,345,200,76,face^1,'east_blind')
        for e in (-1,1):
            h=y+e*86
            B(x-24,h-5,310,x+24,h+5,314,'wr_zinc')
            f.rail((x+e*16,h,314),(x,h,353),3.4,'wc_metal',5)
            B(x-3,h-6,313,x+3,h+6,341,'wc_metal')
        x+=d*25
        S(x-19,y-76,310,x+19,y+76,342,'oa_walnut')
        for k in range(3):
            y0=y-72+k*49
            B(x-15,y0,342,x+15,y0+44,345,'wc_sill')
            B(x-11,y0+2,345,x+12,y0+37,346,'paper')
            B(x-7,y0+8,346,x+8,y0+18,347,'wr_oak')
        B(x-19,y-76,347,x+19,y+76,350,'wc_smoke')
        for e in (-19,17):B(x+e,y-76,342,x+e+2,y+76,351,'wr_zinc')


def _crossing(f):
    S,B=f.solid,f.box
    # Output slips down behind the feed rollers when the real Use
    # button is pressed. No VScript progress or game director input.
    from source import output
    x,y=352,-91
    def unit(l,b,z,r,t,h,key,solid=False):
        return (S if solid else B)(x+l,y+b,z,x+r,y+t,h,key)
    unit(-29,0,6,29,39,12,'iron',True)
    unit(-27,0,12,27,36,18,'wc_return',True)
    unit(-27,1,18,27,25,50,'iron',True)
    for l in (-27,20):unit(l,25,18,l+7,37,50,'wc_sill',True)
    unit(-27,1,50,27,39,55,'wr_zinc',True)
    unit(-27,0,55,27,35,93,'wc_sill',True)
    unit(-27,0,93,27,36,98,'wc_metal')
    unit(-26,35,56,26,36,92,'wc_smoke')
    f.sign(x,y+36,59,44,31,3,'oa_out')
    unit(-19,33,47,19,39,50,'iron')
    unit(-18,30,17,18,40,19,'wc_metal')
    unit(-15,39,51,-6,40,53,'iron')
    unit(-22,38,49,-21,40,53,'sage')
    unit(7,39,49,19,41,57,'iron')
    unit(9,41,50,17,44,56,'gold')
    for i in (-16,15):unit(i,25,22,i+1,27,48,'wr_zinc')
    for v in (12,15):unit(-17,36,v,18,37,v+1,'iron')
    f.s.pools.append((*f.at(x+13,y+72,72),(91,98,86),128))
    if getattr(f.s,'chapter',0)==1:
        def coords(a,b,z,u,v,h):return *f.at(x+a,y+b,z),*f.at(x+u,y+v,h)
        s=f.s
        s.control('func_button',coords(-20,39,46,24,46,89),'xd_reprint',HIDE,[
            output('OnPressed','xd_print_stub','Open','',.45,1)],
            spawnflags=1025,wait=-1,sounds=0,rendermode=10,renderamt=0)
        s.boxes[-1].nav_skip=True
        s.control('func_movelinear',coords(-15,30,50,15,31,84),'xd_print_stub','paper',[],
                  spawnflags=8,movedir='90 0 0',movedistance=31,startposition=0,
                  speed=14,blockdamage=0)
        s.boxes[-1].mats[3]=mat('oa_stub')
        s.boxes[-1].nav_skip=True
        s.reprint=dict(button=f.at(x+13,y+44,53),stand=f.at(x+6,y+97,6))
    for j,z in enumerate((6,*DECKS),1):
        # Small enamel landing plaques. Keep the passage across the
        # mezzanine and both door leaves free of any collision proxy.
        for side in (-1,1):
            if j==1:
                f.sign(305*side,96,z+64,22,22,2,'oa_landing1')
            else:
                f.sign(146*side,164,z+58,22,22,0 if side>0 else 1,'oa_landing'+str(j))
        def case(l,b,a,r,t,h,key,solid=False):
            if j==1:q=(-403+l,-92+b,z+a,-403+r,-92+t,z+h)
            else:q=(-146+b,312-r,z+a,-146+t,312-l,z+h)
            return (S if solid else B)(*q,key)
        case(-66,0,0,66,22,84,HIDE,True)
        for l in (-66,-23,20,63):case(l,0,0,l+3,22,86,'wc_sill')
        for k in range(4):
            v=5+22*k
            case(-66,0,v,66,22,v+3,'wc_sill')
            if k==3:break
            for i in range(3):
                if (j*4+k*3+i)%7==0:continue
                l=-62+i*43
                w=20+((i+4)*j+3*k)%18
                key=('books','books__1','books__2','books__3')[(i+k+j)%4]
                case(l,2,v+3,l+w,17+i,v+17+k,key)
        case(-65,0,73,65,22,85,'wc_return')
        case(-62,0,6,63,2,73,'wr_oak')
        if j==1:f.sign(-403,-70,z+71,73,17,3,'oa_reading')
        else:f.sign(-124,312,z+71,73,17,1,'oa_reading')


# (width, function). North wings stop at the two circulation spines.
SOUTH=(
    ((416,'204'),(520,'206'),(536,'209'),(448,'211')),
    ((508,'301'),(366,'306'),(338,'study'),(332,'317'),(376,'archives')),
    ((832,'414'),(398,'study'),(364,'records'),(326,'archive')),
    ((1104,'507'),(446,'study'),(370,'desk')),
    ((560,'601'),(808,'602'),(552,'603')),
    ((592,'702'),(1328,'701')),
)
NORTH=(
    (((288,'212'),(288,'213')),((576,'214'),)),
    (((576,'records'),),((288,'study'),(288,'desk'))),
    (((288,'desk'),(288,'archive')),((576,'records'),)),
    (((576,'records'),),((288,'study'),(288,'desk'))),
    (((576,'desk'),),((576,'records'),)),
    (((576,'fitness'),),((288,'milk'),(288,'bar'))),
)


def _interior(f):
    f.s.admin_rooms=[]
    for i,z in enumerate(DECKS):
        # South corridor and the two north wings have 12 HU partitions.
        # The four upper landings can also be reached via the central gallery.
        for d,L,rooms in [(1,-960,SOUTH[i]),(-1,-960,NORTH[i][0]),(-1,384,NORTH[i][1])]:
            start=L
            for width,key in rooms:
                room=Office(f,L,L+width,z,d,key,len(f.s.admin_rooms))
                room.enter()
                _decorate(room)
                L+=width
            assert L==start+(1920 if d==1 else 576)
            b,t=(-550,-101) if d==1 else (101,550)
            for x in (start,*[start+sum(w for w,_ in rooms[:j+1]) for j in range(len(rooms))]):
                f.solid(x-6,b,z,x+6,t,z+140,'wc_lime'+str(z))
        for x in (-832,-557,0,557,832):
            f.lamp(x,0,z+140,(93,104,103) if (x+i)%3 else (109,100,74),218)
        f.lamp(0,311,z+140,(111,104,88),231,True)
        f.lamp(0,482,z+140,(69,81,87),166)


def _decorate(w):
    if w.key in ('414','507','602','603'):w.talk()
    elif w.key=='601':w.greet()
    elif w.key=='701':w.commons()
    elif w.key=='702':w.printshop()
    elif w.key=='fitness':w.training()
    elif w.key=='bar':
        w.counter(0,88)
        w.longdesk(0,231,120,'wc_sill')
        for x in (-35,35):w.visitor(x,287,-90+x//4)
        w.water(-110,357,-1)
    elif w.key=='milk':
        w.easy(-55,116,0)
        w.coffee(24,116,True)
        w.longdesk(43,271,124,'wc_sill',37)
        w.privacy(95,110,54)
        w.water(-114,335,-1)
    else:w.generic()


def install(s):
    if hasattr(s,'admin_decks'):return
    if hasattr(s,'chapter') and s.chapter!=1:return
    prev=s.group,s.tier
    try:
        s.group,s.tier='admin',2
        f=Frame(s,'admin')
        _open(f)
        _masonry(f)
        _stairs(f)
        _interior(f)
        _alumni(f)
        _crossing(f)
        s.admin_decks=DECKS
    finally:
        s.group,s.tier=prev

