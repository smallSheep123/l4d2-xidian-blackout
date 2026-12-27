"""Playable cuts, window bays and crowd control on the approach roads."""
from dataclasses import replace
from source import HIDE
import random

CUTS=((8568,2520),(936,-4920))

def frames():
    from PIL import Image,ImageDraw
    out={}
    for i in range(3):
        im=Image.new('RGBA',(1024,448))
        d=ImageDraw.Draw(im)
        rng=random.Random(2793+i)
        def metal(x,y,X,Y):
            d.rectangle((x,y,X,Y),'#111817')
            d.rectangle((x+2,y+2,X-3,Y-3),'#5b6764')
            d.line((x+2,Y-4,x+2,y+2,X-2,y+2),'#b9c2b1',3)
            d.line((X-4,y+4,X-4,Y-4,x+5,Y-4),'#333932',3)
            for _ in range((X-x+Y-y)//7):
                u=rng.randint(x+3,X-4);v=rng.randint(y+3,Y-4)
                d.line((u,v,min(u+2,X),min(v+4,Y)),rng.choice(['#44463b','#282a29','#906c55']),1)
        for x in (0,1004,332,672):metal(x,0,x+19,447)
        for y in (0,105,425):metal(0,y,1023,y+19)
        for x in (349,656):
            d.rectangle((x,221,x+16,267),'#121918')
            d.rectangle((x+3,225,x+12,246),'#a3a795')
        for x in range(13000):
            u=rng.randrange(1024);v=rng.choice([425,105])-int(rng.expovariate(.06))
            d.point((u,v),rng.choice(['#565742','#362d23','#8d968d']))
        if i==1:
            for y in range(9,242,20):
                d.polygon([(0,y),(331,y+11),(331,y+24),(0,y+14)],'#898777')
                d.line((0,y,330,y+11),'#dbd4be',2)
            for x in (55,276):d.line((x,12,x,253),'#333832',3)
            d.line((305,26,309,303,302,287),'#adb5aa',3)
        if i==2:
            for x in (22,353,693):
                pts=[(x,125)]+[(x+q,125+rng.randrange(8,96)) for q in range(0,309,24)]+[(x+308,125)]
                d.polygon(pts,'#576b67');d.line(pts,'#b1d0c8',3)
            d.polygon([(672,276),(613,344),(642,355),(575,426),(672,426)],'#2e4042',outline='#90bab1',width=3)
        out['scare_casement_'+str(i)]=im.resize((1024,512),Image.Resampling.LANCZOS)
    return out

def carve(s):
    # Keep the first six world brushes (foundation, sky) in compiler order.
    base=s.boxes[0]
    s.boxes[0]=replace(base,b=(-12000,-15696,-352,12000,12600,-240))
    s.boxes.append(replace(base,b=(-12000,-15696,-240,12000,12600,0)))
    for x,y in CUTS:
        a,b,c,d=x-1008,y-184,x+1008,y+184
        new=[]
        for o in s.boxes:
            l,v,z,r,t,h=o.b
            if not (z<=4 and h>=0 and l<c and r>a and v<d and t>b):
                new.append(o);continue
            if h>6:
                assert o.mats[0]==HIDE,o
                continue
            for p,q,P,Q in ((l,v,min(a,r),t),(max(c,l),v,r,t),(max(a,l),v,min(c,r),b),(max(a,l),d,min(c,r),t)):
                if p<P and q<Q:new.append(replace(o,b=(p,q,z,P,Q,h)))
        s.boxes=new
        s.props[:]=[m for m in s.props if not (a-68<m['origin'][0]<c+68 and b-83<m['origin'][1]<d+83 and m['origin'][2]<120)]
        s.ramps.append((a,y,1,0,236,12,28,-16))
        s.points.append(('新长征路 · 人行地道' if x>5000 else '南区 · 地下卸货通道',x-492,y,0,-192))
        def box(u,v,z,U,V,h,m,**kw):s.box(x+u,y+v,z,x+U,y+V,h,m,**kw)
        skin='tile' if x>5000 else 'brick'
        box(-672,-184,-240,672,184,-192,'floor' if x>5000 else 'stone',structural=True)
        box(-655,-184,-24,655,184,4,'asphalt',sides={4:'ceiling'},structural=True)
        for j in (-1,1):
            for k in range(12):
                u=j*(994-28*k)
                box(u-14,-184,-240,u+14,184,-16*(k+1) if k else -14,'stone',sides={0 if j>0 else 1:'iron'})
            v=176*j
            box(-1008,v-8,-204,1008,v+8,39,skin,structural=True)
            box(-1016,v-11,39,1016,v+11,45,'silver')
            for u in (-629,-283,315,629):
                box(u-20,j*154-13,-192,u+20,j*154+13,-24,'stone')
                box(u-21,j*139-2,-170,u+21,j*139+2,-102,'strip',mode='fit')
            box(-650,j*101-6,-43,650,j*101+6,-30,'iron' if j<0 else 'red')
            # Ramp parapet. Do not let the bots vault onto the tunnel roof.
            box(j*646-9,-165,4,j*646+9,165,119,'stone')
            box(j*657-2,-130,50,j*657+2,130,85,'strip',mode='fit')
        for u in (-502,0,502):
            box(u-66,-16,-32,u+66,16,-24,'iron')
            box(u-59,-10,-35,u+59,10,-32,'tube')
        box(-240,165,-155,32,167,-42,HIDE,sides={2:'scare_count' if x>5000 else 'scare_name'},mode='fit')
        box(48,-166,-192,244,-121,-120,'wood' if x<5000 else 'locker')
        for i in range(4):
            s.prop('luggage','models/props_unique/airport/luggage1.mdl',x+338+i*48,y-117,-192,(37*i+50)%180)
        for u in (-816,816):
            s.pools.append((x+u,y,45,(72,57,32),216))
        s.ent('ambient_generic',x,y,-78,message='ambient/atmosphere/tunnel1.wav',
              health='5',spawnflags='0',radius='670',pitch='96',pitchstart='96')

def viaduct(s,x,y,n,title):
    dx=n*40+180
    s.ramps.append((x-dx,y,1,0,226,n,40,12))
    s.points.append((title,x-125,y,0,n*12))
    s.box(x-180,y-118,0,x+180,y+118,n*12,'stone',sides={5:'deck'})
    for j in (-1,1):
        for k in range(n):
            u=x+j*(dx-40*k-20)
            s.box(u-20,y-118,0,u+20,y+118,(k+1)*12,'iron',sides={5:'deck'})
        v=y+j*125
        s.box(x-181,v-7,0,x+181,v+7,n*12+49,'iron')
        for k in range(0,n,2):
            u=x+j*(dx-40*k-40)
            for sign in (-1,1):
                v=y+sign*125
                s.box(u-40,v-6,1,u+40,v+6,(k+2)*12+41,'stone',sides={5:'iron'})
    s.pools.append((x,y,n*12+65,(81,66,42),328))

def windows(s):
    from wings import LEVELS
    walls={}
    for key,x,y,w,d in s.buildings:
        if key not in ('a','b','c','d','e','f','g','ht','dx','zy','lib','admin','hospital'):continue
        for j in (-1,1):
            walls[y+j*(d//2)]=key,x,y,j,w//2
            if key in LEVELS:
                walls[y+j*(d//2-8)]=key,x,y,j,w//2
    new=[];opened=set()
    for o in s.boxes:
        l,b,z,r,t,h=o.b
        if o.mats[0]!='xdu/windows' or t-b not in (16,20) or (b+t)//2 not in walls or z not in (0,206,414):
            new.append(o);continue
        key,x,y,side,a=walls[(b+t)//2]
        if r<x-a or l>x+a or (z==206 and key not in LEVELS):
            new.append(o);continue
        # One full-depth, open bay in each classroom. Alternate stair sides
        # upstairs to keep the long glazed wings readable at a distance.
        def segment(lo,hi,floor,ceiling):
            if lo>=hi or floor>=ceiling:return
            mats=list(o.mats)
            mats[0]=mats[1]=mats[4]=mats[5]='xdu/iron'
            if z==0:mats[2 if side<0 else 3]='xdu/brick'
            new.append(replace(o,b=(lo,b,floor,hi,t,ceiling),mats=mats))
        start=l
        for sign in (-1,1):
            u=x+sign*(a-208)
            low,high=u-120,u+120
            if not (l+20<=low and high<=r-20):continue
            segment(start,low,z,h)
            floor=z
            for zz in range(z,h-148,208):
                lo,hi=zz+55,zz+160
                segment(low,high,floor,lo)
                # Both sides share the same opening. No collision plane or
                # opaque glass, only the chipped window frame.
                v=t if side<0 else b
                kind=(zz//208+int(sign>0)+len(key))%3
                s.box(low,min(v,v+side),lo,high,max(v,v+side),hi,HIDE,sides={3 if side<0 else 2:'scare_casement_'+str(kind)},mode='fit')
                if z==0:s.box(low-7,b-5,lo-6,high+7,t+5,lo,'stone')
                opened.add((u,v+(-side),zz+45))
                floor=hi
            segment(low,high,floor,h)
            start=high
        segment(start,r,z,h)
    s.open_windows=len(opened)
    s.boxes=[o for o in new if not (any(m.startswith('xdu/innerpane') for m in o.mats) and
        ((o.b[0]+o.b[3])//2,(o.b[1]+o.b[4])//2,o.b[2]) in opened)]

def end_lights(s):
    # The high side walls have one aligned bay per floor. Put the frame in
    # the reveal so its corners share world vertices with the masonry.
    shells={}
    for key,x,y,w,d in s.buildings:
        for direction in (-1,1):
            shells[x+direction*(w//2-8),y]=(key,direction)
    pieces=[]
    for o in list(s.boxes):
        l,b,z,r,t,h=o.b
        mid=((l+r)//2,(b+t)//2)
        if r-l!=16 or z!=414 or mid not in shells or 'xdu/inside__full' not in o.mats:continue
        key,j=shells[mid]
        y=mid[1]+(j*168 if key in ('d','lib') else 0)
        x=l if j>0 else r
        s.boxes.remove(o)
        for lo,hi in [(b,y-120),(y+120,t)]:
            pieces.append(replace(o,b=(l,lo,z,r,hi,h)))
        cap=z
        for floor in range(414,h-145,208):
            lo=floor+46
            hi=floor+142
            pieces.append(replace(o,b=(l,y-120,cap,r,y+120,lo)))
            s.box(min(x,x+j),y-120,lo,max(x,x+j),y+120,hi,HIDE,
                  sides={int(j<0):'scare_casement_'+str((floor//208+len(key)+j)%3)},mode='fit')
            s.open_windows+=1
            cap=hi
        pieces.append(replace(o,b=(l,y-120,cap,r,y+120,h)))
    s.boxes=[o for o in s.boxes if not any(m.startswith('xdu/innerpane') for m in o.mats)]+pieces

def cordons(s):
    rng=random.Random(117)
    targets=[(u,v) for _,u,v,*_ in s.waypoints+s.points]
    targets.extend((u,v) for st in s.route for item in st['goals'] for u,v,z in (item['pos'],item['second']))
    targets.extend((p['origin'][0],p['origin'][1]) for p in s.alarm_props)
    solids=[o.b for o in s.boxes if o.b[5]>18 and o.b[2]<116]
    def clear(l,b,r,t):
        if any(l-100<x<r+100 and b-100<y<t+100 for x,y in targets):return False
        return not any(l-12<X and r+12>x and b-12<Y and t+12>y for x,y,_,X,Y,_ in solids)
    def line(x,y,n,across=True,gate=False):
        for i in range(n):
            u,v=x+512*i*across,y+512*i*(not across)
            a,b=(256,6) if across else (6,256)
            if not gate and not clear(u-a,v-b,u+a,v+b):continue
            yaw=90 if across else 0
            s.prop('wire512','models/props_exteriors/roadsidefence_512.mdl',u,v,0,yaw)
            for j in (-128,128):
                s.prop('razorwire','models/props_urban/fence_barbwire001_256.mdl',u+j*across,v+j*(not across),127,yaw)
            solids.append(s.box(u-a,v-b,0,u+a,v+b,156,HIDE,structural=True).b)
    # Rear of spawn closed. Turn left before the underpass, or descend
    # and come back along the outside wall of the administration block.
    line(11288,2110,3,False,True)
    line(10022,2196,3,True,True)
    line(10660,3048,2,True,True)
    line(9640,2855,2,True,True)
    line(9424,3108,1,False,True)
    line(9752,1950,1,False,True)
    for a,b,n in [(6900,2115,4),(7290,2940,4),(3900,2300,4),(4180,5110,6),
        (9190,5240,4),(6540,5950,2),(4890,7400,5),(-3030,4760,5),
        (-7030,2480,5),(-8300,4250,4),(-6110,-2010,5),(520,-4520,5),
        (1530,-5330,4),(6300,-4550,3),(8480,-4210,5),(7000,-863,3),
        (-9170,-6230,4),(-5150,-6650,4),(-3960,8090,3),(7830,8570,3),
        (3840,9740,4),(-9170,6160,3),(-8400,11020,3),(-8930,750,4)]:
        line(a,b,n)
    for a,b,n in [(10422,4330,5),(10910,-4050,6),(7740,-3720,3),
        (6320,-2120,3),(5490,65,3),(2320,-2560,4),(614,-6290,2),
        (-2880,-4850,3),(-6400,-6770,4),(-7820,-3790,3),(-8460,2900,4),
        (-7530,5230,4),(-7410,8700,3),(-3070,8610,5),(840,9130,1),
        (7190,8600,5),(10690,8000,4),(2580,2920,3),(-1080,3200,4)]:
        line(a,b,n,False)
    # Raised, planted retaining beds break lines of sight across unused lots.
    for x,y in [(10385,1775),(8715,1955),(8100,3010),(7000,1545),(10100,3560),
       (6900,3960),(5560,4810),(6190,1440),(3880,1920),(1430,1640),(-990,3760),
       (-3550,4600),(-6290,3160),(-8550,3630),(-9210,1320),(-9680,4900),
       (-7600,6530),(-7610,7870),(-5420,8520),(-2430,9730),(1390,7910),
       (4160,7660),(6590,9290),(7880,7550),(9880,5580),(10720,7280),
       (7620,-1580),(9120,-3900),(6260,-3010),(4450,-4120),(3300,-5970),
       (210,-5640),(-1850,-3970),(-2870,-5750),(-6280,-4390),(-7450,-2940),
       (-7900,-6680),(-8850,-8200),(-5450,-7520),(-2830,-8150),(-3990,-1010)]:
        a,b=345,115
        if not clear(x-a,y-b,x+a,y+b):continue
        h=rng.choice([34,53,79,108])
        solids.append(s.box(x-a,y-b,0,x+a,y+b,h,'stone',sides={5:'grass'}).b)
        s.box(x-224,y-94,h,x+283,y+79,h+23,'brick',sides={5:'grass'})
        for j in [-1,1]:
            s.prop('tree','models/props_foliage/urban_tree01.mdl' if j==1 else 'models/props_foliage/urban_streettree01.mdl',
                   x+j*155,y+rng.randint(-40,40),h+14,rng.randint(0,359))
        for t in (-189,0,197):
            s.prop('bush','models/props_foliage/urban_bush01.mdl',x+t,y+36,h+12,rng.randint(0,359))






def dress(s):
    carve(s)
    viaduct(s,-6432,-2472,12,'外环南路 · 临时栈桥')
    viaduct(s,-8520,5760,10,'游泳池 · 检票台')
    if hasattr(s,"group"):s.group="@frames"
    windows(s)
    end_lights(s)
    if hasattr(s,"group"):s.group="@contours"
    cordons(s)
    s.points.insert(1,("B 楼 · 三层窗边",-5530,3063,-108,414))
    s.points.insert(2,("东门 · 警报车与封锁线",10124,2390,197))

