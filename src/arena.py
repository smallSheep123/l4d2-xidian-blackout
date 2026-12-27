"""Invengo arena, set for basketball rather than a full competition layout.

Sources for the seating banks, acoustic ceiling and two end displays:
https://tyb.xidian.edu.cn/info/1021/2001.htm
https://gh.xidian.edu.cn/info/1037/50174.htm
https://sn.people.com.cn/n2/2020/0507/c378288-33998083.html

The interior is compressed to the campus grid. Stadium seats, trusses,
speakers and scorer's table are stock models referenced by path only.
"""
from math import cos, sin, sqrt, pi
import random


def textures():
    """Generate materials in place. No photographs are embedded."""
    from PIL import Image, ImageDraw
    import numpy as np
    rng = random.Random(1750)
    noise = np.random.default_rng(131)

    def finish(img, amount):
        a = np.asarray(img, dtype=float)
        h, w = a.shape[:2]
        a += noise.normal(0,amount,(h,w,1))
        return Image.fromarray(np.clip(a,0,255).astype('uint8'))

    # Maple court, long staggered strips with dark painted basketball lines.
    im = Image.new('RGB',(2048,1024),'#926842')
    d = ImageDraw.Draw(im)
    for y in range(0,1024,9):
        x = -rng.randrange(100)
        while x < 2048:
            w = rng.randrange(83,226)
            col = np.array((210,164,111))+rng.randint(-16,19)
            d.rectangle((x,y,x+w-1,y+7),tuple(col))
            d.line((x,y,x+w-1,y),tuple(col+7))
            d.line((x+w-1,y+1,x+w-1,y+7),tuple(col-15))
            for i in range(4):
                u,v = x+rng.randrange(w), y+rng.randint(1,7)
                d.line((u,v,min(x+w-1,u+rng.randrange(52)),v),tuple(col+rng.randrange(-11,10)))
            x+=w
    navy = '#223651'
    d.rectangle((192,66,1856,958),outline=navy,width=5)
    d.line((1024,66,1024,958),navy,5)
    d.ellipse((917,405,1131,619),outline=navy,width=5)
    for s in (-1,1):
        base = 1024+s*832
        mid = base-s*343
        basket = base-s*94
        d.rectangle((min(base,mid),365,max(base,mid),659),outline=navy,width=5)
        d.ellipse((mid-107,405,mid+107,619),outline=navy,width=4)
        d.arc((basket-400,112,basket+400,912),90*s,90*s+180,navy,5)
        d.arc((basket-76,436,basket+76,588),90*s,90*s+180,navy,4)
        for y in (112,912):
            d.line((base,y,basket,y),navy,5)
        for i in range(1,6):
            x = base-s*(80+i*39)
            d.line((x,356,x,366),navy,4)
            d.line((x,658,x,668),navy,4)
    # Faint alternate markings for badminton on either half of the floor.
    for x in (594,1454):
        d.rectangle((x-182,114,x+182,910),outline='#efdfac',width=2)
        for z in (x-154,x+154):
            d.line((z,114,z,910),'#efdfac',2)
        for y in (159,395,629,865):
            d.line((x-182,y,x+182,y),'#efdfac',2)
        for y, Y in [(114,395),(629,910)]:
            d.line((x,y,x,Y),'#efdfac',2)
    court = finish(im,3)
    # One narrow band on each stepped riser. Recess the folded telescopic
    # seating below the public gallery in a separate, much darker panel.
    seats = Image.new('RGB',(1024,64),'#30363b')
    d = ImageDraw.Draw(seats)
    for i in range(22):
        x = round(i*1024/22)+1
        grey = rng.randint(173,207)
        d.rounded_rectangle((x,2,x+43,62),8,(grey-40,grey-37,grey-37))
        d.rounded_rectangle((x+2,2,x+40,58),7,(grey-8,grey,grey+1))
        d.line((x+5,4,x+37,4),'#ecede4',2)
        d.rounded_rectangle((x+9,9,x+33,14),2,'#676e72')
        for u in (x+6,x+36):
            d.ellipse((u-1,43,u+1,45),'#51565e')
        d.rounded_rectangle((x+1,49,x+41,59),4,(grey-21,grey-17,grey-15))
    folded = Image.new('RGB',(1024,256),'#211f20')
    d = ImageDraw.Draw(folded)
    for y in range(0,256,32):
        d.rectangle((0,y,1023,y+8),fill='#534940')
        d.line((0,y+2,1023,y+2),'#8a8176',2)
        for x in range(0,1024,64):
            d.rounded_rectangle((x+3,y+13,x+61,y+23),5,fill='#564d45')
            d.line((x+8,y+14,x+56,y+14),'#9a9189',2)
            d.line((x+6,y+27,x+58,y+27),'#6b6663',2)
    for x in range(0,1024,128):
        d.rectangle((x,0,x+5,255),fill='#353b3f')
        d.line((x,0,x,255),'#7b8382',2)
    seats=finish(seats,3)
    result={'arena_court':court,'arena_seats':seats,'arena_fold':finish(folded,4)}
    # Preserve seat widths when a row is interrupted by a radial aisle.
    for count in (9,16):
        result[f'arena_row{count}']=seats.crop((0,0,round(1024*count/22),64)).resize(
            (512 if count==9 else 1024,64),Image.Resampling.LANCZOS)
    from xdu.stair_trim import finishes
    result.update(finishes())
    from materials import font
    for key,zh,en,tone in [('north','北看台','NORTH  /  N','#18576c'),
                           ('south','南看台','SOUTH  /  S','#74382e'),
                           ('aid','应急补给','SUPPLIES','#17594b')]:
        sign=Image.new('RGB',(512,128),tone)
        d=ImageDraw.Draw(sign)
        d.rounded_rectangle((5,5,506,122),radius=7,outline='#e5eee5',width=3)
        if key=='aid':
            d.rectangle((49,26,75,102),'#fff7e4')
            d.rectangle((24,51,100,77),'#fff7e4')
        else:
            d.line([(24,94),(48,94),(48,72),(70,72),(70,50),(94,50)],
                   fill='#fff5d8',width=8,joint='curve')
            d.line([(22,64),(61,25),(37,25)],fill='#fff5d8',width=6)
            d.line([(61,25),(61,46)],fill='#fff5d8',width=6)
        d.line((121,19,121,109),'#afc3c4',2)
        d.text((316,46),zh,font=font(64),fill='#ffffee',anchor='mm')
        d.text((316,98),en,font=font(26),fill='#ffdf9b',anchor='mm')
        result['arena_'+key]=finish(sign,1.4)
    return result


def shell(s,x,y):
    """Hollow the two lower courses of the flared facade around the arena."""
    for radius,z,Z in [(1160,224,382),(1260,382,562)]:
        for side in (-1,1):
            # The ends of the annulus are solid. Keep the central bowl open.
            for i in range(4):
                l,r = sorted(round(y+side*(720+(radius-720)*k/4)) for k in (i,i+1))
                w = round(sqrt(radius*radius-((l+r)/2-y)**2))
                s.box(x-w,l,z,x+w,r,Z,'gold')
            for i in range(4):
                l,r = sorted((y+side*i*180,y+side*(i+1)*180))
                w = int(sqrt(radius*radius-((i+1)*180)**2))-4
                if w > 960:
                    s.box(x-w,l,z,x-960,r,Z,'gold')
                    s.box(x+960,l,z,x+w,r,Z,'gold')
    # The upper weatherproof roof remains solid.
    for radius,z,h,material in [(1380,562,37,'silver'),(1260,599,30,'roof'),
                                (905,629,32,'iron'),(683,661,18,'glazing')]:
        for i in range(-5,5):
            w=round(sqrt(radius**2-((i+.5)*radius/5)**2))
            s.box(x-w,y+round(i*radius/5),z,x+w,y+round((i+1)*radius/5),z+h,material)


def _local(s,x,y):
    def box(u,v,z,w,d,h,material,face=0,print_on=None,extra=None):
        sides = {face:print_on} if print_on else None
        if extra:
            sides={**(sides or {}),**extra}
        s.box(x+u-w/2,y+v-d/2,z,x+u+w/2,y+v+d/2,z+h,material,
              sides=sides, mode='fit' if sides else 'tile')
    return box


def portals(s,x,y,title,side_title):
    """Retain all four entries and an uninterrupted, five-storey air volume."""
    box=_local(s,x,y)
    for sy in (-1,1):
        ix=0 if sy>0 else 1
        iy=ix+2
        for sx in (-1,1):
            # Glazed street level, opaque acoustic panels higher up.
            s.box(x+sx*525-424,y+sy*730-10,0,x+sx*525+424,y+sy*730+10,184,
                  'windows',sides={iy:'inside'})
            s.box(x+sy*950-10,y+sx*405-315,0,x+sy*950+10,y+sx*405+315,184,
                  'brick',sides={ix:'inside'})
            box(sx*122,sy*752,0,24,34,150,'iron')
            box(sx*946,sy*728,0,28,34,224,'stone')
        box(0,sy*730,132,202,20,52,'iron')
        box(sy*950,0,130,20,180,54,'iron')
        box(0,sy*803,147,398,126,12,'iron')
        box(0,sy*858,159,236,8,48,'iron',5-iy,title)
        box(0,sy*798,142,198,20,5,'tube')
        box(sy*963,0,138,6,84,35,'iron',1-ix,side_title)
        box(0,sy*736,184,1876,32,41,'silver')
        box(sy*952,0,184,28,1504,40,'silver')
        box(0,sy*731,225,1876,22,325,'stone')
        box(sy*949,0,224,22,1484,326,'stone')
        # Scoreboard recess and the deep perimeter truss ledge.
        box(0,sy*699,318,506,42,174,'iron')
        box(0,sy*674,325,488,8,160,'black',iy,'score')
        box(0,sy*695,493,1876,50,22,'iron')
        box(sy*917,0,482,42,1340,36,'iron')
    box(0,0,550,1920,1484,12,'roof')


def _gallery(s,x,y,j,box,prop,light):
    """One cross aisle links two outside staircases and three viewing bays."""
    z=160
    iy=2 if j>0 else 3
    key='north' if j>0 else 'south'
    label='远望谷 · '+('北看台' if j>0 else '南看台')
    stairs=[]
    lo,hi=sorted((y+j*423,y+j*720))
    s.upper.append(dict(z=z,bounds=(x-640,lo,x+640,hi),stairs=stairs))
    s.points.append((label,x-j*384,y+j*464,-53 if j>0 else 127,z))
    # Span the ground-level gate above the existing route, leaving 99 HU
    # under the fascia and through the full width of the entry tunnel.
    box(0,j*571.5,139,256,297,21,'floor')
    box(0,j*419,105,204,8,47,'iron',iy,'arena_'+key)
    box(0,j*567,134,152,14,5,'tube')
    box(0,j*418,194,1280,4,5,'silver')
    box(0,j*418,178,1280,3,3,'silver')
    box(0,j*418,152,1280,10,10,'silver')
    for u in range(-630,631,126):
        box(u,j*418,162,4,4,32,'silver')
    s.waypoints.append((label+'补给处',x,y+j*592,z))

    for k in (-1,1):
        # Ten tread tops from 16 to 160. The first step above the existing
        # 6-HU deck is 10 HU. The landing is flush with the highest tread.
        stairs.append((x+k*850,y+j*592,-k,0,120,10,21,16))
        for i in range(10):
            base=16*i if i else 6
            box(k*(839.5-i*21),j*592,base,21,120,16*(i+1)-base,'stone',5,'arena_tread',
                {1 if k>0 else 0:'arena_riser'})
        for i in range(5):
            for v in (527,657):
                box(k*(829-i*42),j*v,6,42,10,32*(i+1)+14,'iron')
                box(k*(829-i*42),j*v,32*(i+1)+20,4,4,25,'silver')
        # Direction panels cantilever above the two clear end aisles.
        box(k*886,j*126,110,108,6,28,'iron',iy,'arena_'+key)
        box(k*899,j*126,107,80,6,3,'tube')
        s.waypoints.append((label+('东' if k>0 else '西')+'楼梯入口',x+k*897,y+j*421,6))
        light(k*907,j*456,124,(64,67,68),246)
        light(k*707,j*592,225,(63,79,87),322)
        box(k*384,j*571.5,6,512,297,88,'wood',iy,'arena_fold')
        box(k*384,j*571.5,94,512,297,60,'plaster',iy,
            'arena_motto' if j==k else 'arena_cup')
        box(k*384,j*571.5,154,512,297,6,'floor')
        # The two front banks flank a 96-HU aisle to the guard rail.
        # Leave the entire 136-HU longitudinal passage free of seating.
        for u in (232,536):
            for n in range(3):
                v=439+32*n
                h=16*n
                if h:
                    box(k*u,j*v,z,208,32,h,'stone')
                box(k*u,j*(v+8),z+h,208,6,19,'silver',iy,'arena_row9',{5-iy:'arena_row9'})
        for n in range(2):
            v=671+32*n
            h=16*(1+n)
            box(k*448,j*v,z,384,32,h,'stone')
            box(k*448,j*(v+8),z+h,384,6,19,'silver',iy,'arena_row16')
        box(k*642,j*472,z,6,100,42,'iron')
        box(k*642,j*691,z,6,58,46,'iron')
        s.waypoints.append((label+('东' if k>0 else '西')+'通道',x+k*384,y+j*592,z))
        s.waypoints.append((label+('东' if k>0 else '西')+'前排',x+k*384,y+j*464,z))
        if j>0:
            box(k*189,j*696,z,118,48,140,'silver',iy,'locker')
        else:
            box(k*211,j*690,z,66,60,124,'iron',iy,'vending')
            prop('water','props_interiors/water_cooler',k*151,j*676,z,90)
    # A low chest below the main display, reachable from either staircase.
    box(0,j*690,z,218,54,34,'iron')
    box(0,j*690,z+34,224,56,4,'silver')
    box(0,j*716,z+66,158,8,40,'iron',iy,'arena_aid')
    box(0,j*704,z+114,170,32,6,'iron')
    box(0,j*698,z+110,148,12,4,'tube')
    light(0,j*651,231,(48,72,66),225)
    for u,kind in [(-70,'pain_pills' if j<0 else 'first_aid_kit'),(0,'ammo'),
                   (70,'pipe_bomb' if j<0 else 'molotov')]:
        params=dict(spawnflags=2,solid=6,angles='0 0 90',count=1,disableshadows=1)
        if kind=='ammo':
            params.update(model='models/props_unique/spawn_apartment/coffeeammo.mdl',angles='0 0 0')
        s.ent('weapon_'+kind+'_spawn',x+u,y+j*690,z+44,**params)


def dress(s):
    """Fit the concourse, retracted seating banks and suspended court lighting."""
    x,y=next((x,y) for key,x,y,*_ in s.buildings if key=='sport')
    box=_local(s,x,y)
    def prop(kind,path,u,v,z,yaw=0):
        s.prop(kind,'models/'+path+'.mdl',x+u,y+v,z,yaw)
    def light(u,v,z,colour,r):
        s.pools.append((x+u,y+v,z,colour,r))
    s.styles['arena_motto']=('西安电子科技大学','')
    s.styles['arena_cup']=('西军电杯　篮球联赛','XIDIAN / BASKETBALL')
    box(0,0,6,1360,680,2,'deck',5,'arena_court')

    for j in (-1,1):
        ix=0 if j>0 else 1
        _gallery(s,x,y,j,box,prop,light)
        for k in (-1,1):
            u=k*384
            # Leave a 90-HU aisle behind each end bank so that the survivor
            # hull and the navigation raster both clear the corner columns.
            v=k*328
            box(j*765,v,6,170,384,2,'iron')
            box(j*761,v,8,178,384,124,'wood',ix,'arena_fold')
            for n in range(5):
                box(j*(710+32*n),v,132,32,384,16*(n+1),'stone')
            for n in (-1,0,1):
                prop('stands','props_fairgrounds/stadium_bench6',j*838,v+128*n,212,-90*j)
            light(u,j*550,307,(67,78,93),450)
            light(j*812,v,290,(58,64,76),362)
            light(j*794,k*552,135,(50,53,62),338)

        # Padded portable bases and counterbalanced backboards. Leave two
        # unobstructed passing lanes between each support and the front rows.
        box(j*728,0,6,96,68,29,'blue')
        box(j*708,0,35,26,48,68,'blue')
        box(j*708,0,103,14,24,43,'silver')
        box(j*608,0,134,186,14,12,'silver')
        box(j*512,0,112,6,84,54,'plaster',ix,'hoop')
        box(j*508,0,124,4,8,3,'red')
        box(j*938,-202,30,4,90,120,'iron',ix,'gym')
        prop('speaker','props_fairgrounds/front_speaker',j*648,-369,6,90)
        prop('sidetable','props_interiors/table_folding',j*314,-361,6,90)
        prop('monitor','props_interiors/computer_monitor',j*324,-353,36,-90-j*7)
        prop('clipboard','props_interiors/clipboard01',j*289,-362,36,-90+j*16)
        prop('chair','props_interiors/foldingchair',j*321,-398,6,90+j*9)
        prop('chair','props_interiors/foldingchair',j*283,-398,6,90-j*12)
        for u in (218,252,286,320,354,388):
            prop('chair','props_interiors/foldingchair',j*u,390,6,-90+(6 if u==286 else 0))
        light(j*385,0,145,(126,122,109),577)
        light(0,j*350,138,(96,97,102),525)
        light(j*797,0,136,(66,73,92),354)
        light(0,j*709,141,(71,82,98),375)
        light(0,j*666,337,(68,73,95),478)
        light(0,j*454,489,(73,78,97),464)

        # Suspended rectangular trusses flank the round timber ceiling.
        for v in (-480,-160,160,480):
            for u in (371,632):
                prop('truss320','props_c17/truss02d',j*u,v,465)
        for u in range(-768,769,256):
            prop('truss256','props_c17/truss02e',u,j*426,497,90)
        for u in (-632,-371,371,632):
            box(u,j*658,448,36,124,36,'iron')
        for v in (-435,-146,146,435):
            for u in (371,632):
                box(j*u,v,440,20,100,9,'tube')
                if u==371:
                    light(j*444,v,498,(59,67,82),374)
                    s.ent('light',x+j*u,y+v,429,_light='250 232 210 775',_distance=775,
                          _fifty_percent_distance=430)
    prop('cart','props_equipment/cart_utility_01',-465,-385,6,80)
    light(0,0,479,(103,89,73),505)
    light(0,0,141,(88,87,84),480)


def facets():
    """Clockwise as viewed from below. The suspended vanes are non-solid."""
    # The stepped steel parapet carries the collision. The continuous top
    # rail follows the stair slope without introducing extra collision steps.
    for k in (-1,1):
        for v in (-657,-527,527,657):
            def rail(upper,i):
                t=pi*i/3
                return (9480+k*(640 if upper else 850),
                        round(-2736+v+3*cos(t),4),round((221 if upper else 61)+3*sin(t),4))
            for i in range(6):
                q=(rail(0,i),rail(1,i),rail(1,i+1),rail(0,i+1))
                yield q if k<0 else q[::-1],'silver'
            for end in range(2):
                for i in range(1,5):
                    q=(rail(end,0),rail(end,i),rail(end,i+1))
                    yield q if bool(end)==(k>0) else q[::-1],'silver'
    def polar(a,r,z,dx=0):
        return round(9480+dx+r*cos(a),4),round(-2736+r*sin(a),4),z
    def band(a,b,r,z,R,Z,m,dx=0):
        return ((polar(a,r,z,dx),polar(a,R,Z,dx),polar(b,R,Z,dx),polar(b,r,z,dx)),m)
    for i in range(36):
        a,b = pi*i/18,pi*(i+1)/18
        v=a+(b-a)*.82
        yield band(a,b,311,483,324,483,'silver')
        yield band(a,b,324,483,324,551,'iron')
        yield band(a,b,311,551,311,483,'silver')
        yield band(a,b,51,483,311,483,'glazing')
        yield band(a,v,51,472,309,472,'birch')
        yield band(a,v,309,472,309,483,'wood')
        yield band(a,v,51,483,51,472,'wood')
        for angle in (a,v):
            q=(polar(angle,51,472),polar(angle,309,472),polar(angle,309,483),polar(angle,51,483))
            yield q if angle==v else q[::-1],'wood'
        yield band(a,b,42,471,51,471,'silver')
        yield (polar(a,42,471),polar(b,42,471),polar(0,0,471)),'tube'
    # Red rims and alternating fine net ribbons.
    for dx in (-496,496):
        for i in range(16):
            a,b=pi*i/8,pi*(i+1)/8
            yield band(a,b,10,124,12,124,'red',dx)
            yield band(a,b,12,124,12,127,'red',dx)
            yield band(a,b,12,127,10,127,'red',dx)
            yield band(a,b,10,127,10,124,'red',dx)
            if i%2==0:
                yield band(a,a+.14,7,109,11,124,'plaster',dx)
