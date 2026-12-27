"""Road shoulders, service yards and evacuation diversions, in Hammer space.
All closures use visible stock props and matching navigation/physics solids.
"""
from source import HIDE
from math import cos,sin,radians
from random import Random

# model, local collision half extents, height
STOCK={
 'screen256':('urban/fence_cover001_256',6,128,133),
 'hedge256':('foliage/urban_hedge_256_128_high',128,44,129),
 'curb128':('fortifications/concrete_barrier001_128_reference',11,64,40),
 'yardbox':('equipment/cargo_container01',64,192,127),
 'skipbin':('urban/dumpster001',192,61,94),
 'bus':('vehicles/bus01_2',231,53,131),
 'van':('vehicles/bus01_2',231,53,131),
 'wreck':('vehicles/cara_95sedan_wrecked',101,40,57),
 'small':('vehicles/cara_82hatchback_wrecked',78,34,52),
 'suv':('vehicles/suv_2001',111,47,73),
 'pickup':('vehicles/pickup_truck_78',113,46,65),
 'med':('vehicles/ambulance',52,111,100)
}
PAINT=[(117,134,148),(103,103,92),(149,121,97),(109,129,125),(122,66,57),(174,165,144),(89,99,118)]

def build(s):
    rng=Random(6348)
    collision=[o.b for o in s.boxes if o.b[2]<139 and o.b[5]>16]+list(s.car_hulls)
    special=[(u,v) for _,u,v,*_ in s.waypoints+s.points]
    special.extend(g[k][:2] for stage in s.route for g in stage['goals'] for k in ('pos','second'))
    special.extend((s.start,s.end,s.escape))
    import scavenge
    conf=scavenge.config()
    special.extend(p[:2] for p in conf['cans']+[conf['tank'],conf['generator'],conf['nozzle']])
    for x,y,_,_,w,n,run,rise in s.ramps:
        length=2*n*run+(1344 if rise<0 else 360)
        collision.append((x-119,y-w//2-54,0,x+length+119,y+w//2+54,192))
    for f in s.upper:
        if f['z']!=206:continue
        for x,y,d,_,w,n,run,rise in f['stairs']:
            a,b=sorted([x,x+d*n*run])
            collision.append((a-100,y-w//2-46,0,b+100,y+w//2+46,320))
    for p in s.props:
        if p['kind'] in ('hatchback','car') and 'ambulance' not in p['model']:
            p['tint']=rng.choice(PAINT)
        if p['kind'] in ('tree','lamp','pine','bench','pot','barrier','cart','cherry'):
            x,y,z=p['origin']
            if z<70:collision.append((x-32,y-32,z,x+32,y+32,z+99))
    # The west/east crossing of both shopping arcades is part of the route.
    for k,x,y,w,h in s.buildings:
        if k in ('dc','zc'):collision.append((x-w//2-257,y-103,0,x+w//2+257,y+103,174))
    s.street_details=[]
    def free(x,y,a,b,pad=7):
        if abs(x)+a>11850 or y+b>12400 or y-b<-14800:return False
        # A displaced planter or wreck must still leave a pedestrian lane
        # on Qiuzhen Rd, the Xinyuan paths and the East Gate boulevard.
        for l,bottom,r,top in [(1550,4510,5280,4700),(5280,4560,10698,4800),
                               (5600,4730,5770,8100),(8890,4670,9060,5640),
                               (10528,2500,10710,4670),(-2500,7980,-840,8110)]:
            if x+a>l and x-a<r and y+b>bottom and y-b<top:return False
        if any(abs(u-x)<a+103 and abs(v-y)<b+103 for u,v in special):return False
        return not any(x+a+pad>L and x-a-pad<R and y+b+pad>B and y-b-pad<T for L,B,_,R,T,_ in collision)
    def prop(k,name,x,y,z,yaw):
        s.prop(k,'models/props_'+name+'.mdl',x,y,z,yaw)
        s.props[-1]['street']=True
    def floor(x,y):
        return max((o.b[5] for o in s.boxes if o.b[0]<=x<=o.b[3] and o.b[1]<=y<=o.b[4] and 0<=o.b[5]<=6),default=0)
    def add(k,x,y,yaw,n=1,maxshift=3):
        path,a,b,h=STOCK[k]
        vertical=yaw%180==90
        if vertical:a,b=b,a
        along=a>b
        A=a*n if along else a
        B=b if along else b*n
        for move in [0]+[m*j*48 for m in range(1,maxshift+1) for j in (-1,1)]:
            X=x+(0 if along else move)
            Y=y+(move if along else 0)
            if free(X,Y,A,B):break
        else:return False
        z=floor(X,Y)
        o=s.box(X-A,Y-B,z,X+A,Y+B,z+h,HIDE,structural=True)
        collision.append(o.b)
        s.street_details.append((k,n,*o.b))
        for i in range(n):
            u=X+(2*i-n+1)*a*along
            v=Y+(2*i-n+1)*b*(not along)
            body={'wreck':'car','small':'hatchback','suv':'car','pickup':'car','med':'car','bus':'van'}.get(k,k)
            prop(body,path,u,v,z,yaw)
            if k in ('wreck','small','suv','pickup'):
                s.props[-1]['tint']=rng.choice(PAINT)
                prop('glass',path+'_glass',u,v,z,yaw)
            if k=='hedge256':
                for j in (-1,1):
                    xx=u+(j*81 if along else rng.randrange(-24,25))
                    yy=v+(j*81 if not along else rng.randrange(-24,25))
                    prop('grass','foliage/urban_fern01',xx+(52 if not along else 0),yy+(52 if along else 0),z,rng.randrange(360))
                if i%2==0:
                    prop('tree',rng.choice(['foliage/urban_tree01','foliage/urban_streettree01','foliage/tree_deciduous_01a']),u,v,z,rng.randrange(360))
            if k=='screen256' and i%2==0:
                prop('grass','foliage/urban_grass_bush01',u+15*(not along),v+15*along,z,rng.randrange(360))
        if k in ('suv','small','pickup','bus','wreck','med','skipbin','yardbox'):
            for j in (-1,1):
                u=X+j*(A+36)
                v=Y+j*(B+35)
                if not free(u,v,18,18,0):continue
                kind,m,dz=rng.choice([('cone','fortifications/orange_cone001_reference',0),
                     ('luggage','unique/airport/luggage4',0),('litter','fairgrounds/garbage_pile02',0),
                     ('litter','urban/tire001',17),('opencase','waterfront/suitcase_open',0),
                     ('rubble','debris/concrete_debris128pile001a',-6)])
                prop(kind,m,u,v,floor(u,v)+dz,rng.randrange(360))
            if k in ('wreck','small'):
                prop('litter','junk/garbage_hubcap01a',X+(A+20),Y+31,z+3,rng.randrange(360))
            if k in ('bus','med','yardbox'):
                s.pools.append((X+30,Y+12,150,(78,49,27) if X%3 else (32,72,84),395))
        return True

    # X/Y are real road coordinates. A long hedge or fence is a single hull
    # assembled from adjacent models. Intersections, doors and ramps stay open.
    def line(k,u,v,count,horizontal):
        yaw=90 if (k!='hedge256')==horizontal else 0
        for n in range(count,0,-1):
            if add(k,u,v,yaw,n,4):return
    def hedge(x,y,n,along=True):line('hedge256',x,y,n,along)
    def screen(x,y,n,along=True):line('screen256',x,y,n,along)
    def curb(x,y,n,along=True):line('curb128',x,y,n,along)
    # The two shop bars face each other across a planted median. Keep the
    # paved middle crossing, sidewalk and two longitudinal lanes continuous.
    for u,v,n in [(509,9485,3),(967,9505,3),(480,10730,3),(933,11248,2)]:
        hedge(u,v,n,False)
    for u,v in [(755,9954),(762,10413),(747,10935),(915,9140)]:
        if free(u,v,54,22):
            prop('bench','urban/bench001',u,v,3,90)
            prop('bin','street/trashbin01',u+73,v,3,0)
    # South loading yard: alternate across the road at the two tunnel mouths.
    for x,y,n,k in [(2760,-4860,5,0),(-887,-5033,5,1),(6944,-5698,6,1),
                    (-7832,-7160,4,0),(-5730,-9210,3,0),(-999,-7337,2,1)]:
        (screen if k else hedge)(x,y,n,False)
    for x,y,n in [(6710,-4828,4),(5980,-5816,4),(4040,-5420,4),(3145,-4405,3),
                    (-1500,-4470,4),(-3230,-5075,4),(-8390,-6730,5),(-4700,-8900,4),
                    (4700,-3880,5),(5800,-3010,6),(7230,-2510,4)]:
        hedge(x,y,n)
    # The asphalt forecourts are loading spaces with a staggered exit.
    # Teaching district, garden edge and west campus. Do not wall off sports
    # fields: leave them open for waves beyond the staggered entry lines.
    for x,y,n in [(-5010,-2480,4),(-7720,-2290,3),(-9350,-1320,4),
                (-9900,5580,5),(-10640,6060,3),(-7150,8000,3),(5720,-1480,3),
                (6860,-940,3),(7850,5140,2),(-815,3870,3),(6240,6220,4),
                (9250,9440,3),(7400,8850,4),(-8580,2930,3),(6010,1950,3)]:
        hedge(x,y,n,False)
    for x,y,n in [(8100,4965,4),(7910,-657,3),(-10120,7080,3),
                 (-9360,6010,3),(10040,9930,3),(-8570,1275,4),(-6730,5630,5),
                 (3860,5110,3),(8660,1700,3),(9060,3420,2),(-2940,5100,4)]:
        screen(x,y,n)
    for x,y,n in [(-5030,-1940,4),(-7540,-2850,3),(-8870,-1490,3),(-9570,4660,4),
                  (-9370,7730,5),(-6370,7790,5),(-5050,8430,4),(-3420,7840,5),
                  (-910,8570,4),(1770,8360,2),(2790,7820,5),(5010,7840,4),
                  (7220,8420,4),(9200,7800,5),(-6950,4280,5),(-4380,4560,5),
                  (-2740,5050,4),(2520,5080,2),(5180,5180,3),
                  (7170,4970,4),(9530,4900,3),(6630,1870,4),(9680,1840,4),
                  (-1330,2180,3),(-4120,2190,4),(-6740,2220,4),(-8100,2840,3),
                  (-3420,81,3),(7700,540,4),(5090,29,4),(-510,583,4),
                  (-7420,431,5),(8700,-1190,4),(-5155,-6740,6)]:
        hedge(x,y,n)
    for x,y,n in [(-8350,7012,4),(-9100,8730,5),(-8240,-3980,4),(-9020,490,4),
                  (-2510,-2360,6),(-730,-3660,5),(-1160,-1580,6),(2620,-3060,5),
                  (6070,-1860,3),(7140,820,4),(7760,3240,4),(10390,3940,3),
                  (2430,10450,5),(-3040,9910,4),(10225,9110,4)]:
        hedge(x,y,n,False)
    for x,y,kind,yaw in [
       (10063,2659,'small',180),(9692,2710,'suv',0),(9430,2138,'wreck',90),
       (7870,1770,'bus',0),(7730,1425,'pickup',90),(8810,1876,'small',180),
       (7180,2710,'bus',0),(7800,4930,'wreck',90),(8370,4850,'small',0),
       (8650,5080,'bus',0),(5580,4500,'suv',180),(5120,5084,'skipbin',0),
       (6120,6590,'pickup',90),(5970,6270,'yardbox',0),(5490,5640,'small',90),
       (5190,1820,'yardbox',90),(6450,2110,'skipbin',0),(6300,1610,'wreck',0),
       (4840,80,'bus',0),(5640,-207,'wreck',0),(5150,-335,'small',180),
       (6000,-1245,'yardbox',0),(6355,-1670,'pickup',90),(7120,-860,'small',0),
       (8060,-820,'wreck',90),(7600,-2020,'bus',90),(7270,-2330,'small',90),
       (7290,-5780,'bus',90),(6710,-5530,'yardbox',0),(6090,-5210,'skipbin',0),
       (5500,-5390,'pickup',90),(4410,-5160,'small',0),(3290,-4720,'bus',90),
       (2470,-5130,'yardbox',90),(-600,-4650,'skipbin',0),(-1380,-4980,'yardbox',0),
       (-1750,-5175,'pickup',0),(-2550,-4260,'small',90),(-3170,-3920,'bus',90),
       (-5830,-6720,'wreck',0),(-6610,-7420,'suv',180),(-7330,-7310,'bus',90),
       (-8410,-7380,'skipbin',0),(-9070,-6970,'small',0),(-7510,-9050,'small',90),
       (-5600,-9220,'pickup',90),(-2100,-8300,'yardbox',90),(-1220,-7230,'wreck',0),
       (-4480,-2430,'suv',0),(-5370,-2290,'wreck',0),(-7390,-2080,'bus',90),
       (-8630,-1710,'pickup',0),(-9400,-1020,'skipbin',0),(-8560,288,'wreck',0),
       (-8660,1230,'bus',90),(-8970,2510,'small',0),(-7990,2700,'pickup',0),
       (-5110,2300,'bus',0),(-3790,2310,'wreck',180),(-4090,2530,'small',90),
       (-3700,1610,'skipbin',0),(-283,5030,'wreck',0),
       (6570,7970,'bus',0),(5480,8390,'small',180),(10035,10130,'med',0),
       (9240,10260,'med',90),(9250,8670,'skipbin',0),(8300,7970,'pickup',0),
       (3230,11530,'yardbox',0),(-1910,8150,'bus',0),(-2260,8350,'small',180),
       (-5560,8100,'pickup',0),(-6190,7900,'bus',90),(-8950,8100,'wreck',90),
       (-8590,7090,'small',90),(-9600,5260,'wreck',90),(-10300,5560,'bus',90),
       (-11050,5950,'small',0),(-10430,6680,'suv',90)]:
        add(kind,x,y,yaw,1,4)
    for x,y,n in [(9990,2770,3),(9160,1540,4),(8310,4830,3),(5220,4325,5),
                 (6000,-390,5),(5100,-4755,5),(3380,-4530,4),(-6640,-6940,4),
                 (-3860,-2140,4),(-7360,-2650,4),(-7380,4400,5),(8925,10690,4),
                 (9790,9670,3),(7770,8000,3),(-10700,5480,4),(-6860,8210,5)]:
        curb(x,y,n)
    s.points.extend([('南区货场 · 卸货通道东侧',3750,-4890,161,6),
                     ('竹园 · 医疗转运口',9485,9980,28,6),
                     ('海棠 · 校车停靠区',-1420,8070,181,6),
                     ('两综之间 · 绿地横街',755,10145,7,6),
                     ('新长征路 · 事故车辆',10325,2415,187,6),
                     ('信远Ⅰ区 · 转角走廊',3792,6258,0,6),
                     ('信远Ⅰ区 · 西侧教室外廊',3789,6494,90,6)])
    import clearpaths
    clearpaths.align(s)

