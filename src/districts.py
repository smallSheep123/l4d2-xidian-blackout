"""Walk-through commercial streets, new sports hall and residential courts.

Coordinates in each hall are local to the centre of its plan. Keep both the
main aisle and cross aisle continuous for the Director and return visits.
"""
from interior_models import MODELS, workstation


# Restaurant types are drawn from past student guides. Exact tenancy, price
# boards and compass quadrants are campaign dressing, not postal addresses.
SHOPS = {
    'zc': ('小碗菜', '羊肉面馆', '江南小馆', '生活超市'),
    'dc': ('杂粮煎饼', '东北家常菜', '柠檬鱼', '快递收寄'),
    'service': ('值班室', '工具室', '维修间', '备件库'),
}

MENUS = {
    '小碗菜': ('#604435','番茄炒蛋 4|回锅肉 7|手撕包菜 3|红烧茄子 5|青椒肉丝 6|米饭 1'),
    '羊肉面馆': ('#274637','羊肉面 14|油泼面 10|臊子面 11|羊杂汤 12|干拌面 10|加面 2'),
    '江南小馆': ('#284950','葱油拌面 9|小馄饨 10|排骨年糕 15|鲜肉汤包 8|雪菜肉丝面 12|豆浆 2'),
    '杂粮煎饼': ('#733a2a','杂粮煎饼 6|烤冷面 7|鸡蛋灌饼 6|加薄脆 1|加里脊 3|热豆浆 2'),
    '东北家常菜': ('#533329','地三鲜 12|锅包肉 22|酸菜粉条 14|尖椒干豆腐 12|酱骨饭 15|米饭 1'),
    '柠檬鱼': ('#515326','柠檬鱼 16|酸菜鱼 15|番茄鱼 15|加豆皮 2|加宽粉 2|乌梅汁 3'),
}


def storefront(s, x, y, i, j, name, part):
    """Leave the 152 HU entrance and 166 HU side exit on separate aisles."""
    from source import HIDE

    def item(kind, path, u, v, z=6, yaw=0):
        s.prop(kind, 'models/props_'+path+'.mdl', x+i*u, y+j*v, z, yaw)

    def face(u, v, z, w, d, h, material, panel, side=None):
        s.box(x+i*u-w/2, y+j*v-d/2, z, x+i*u+w/2, y+j*v+d/2, z+h,
              material, sides={side if side is not None else (2 if j>0 else 3):panel}, mode='fit')

    if name not in MENUS:
        parcel = name == '快递收寄'
        rack = 'parcel_bay' if parcel else 'vending'
        for u in (185, 605):
            for v in (290, 829, 1256):
                face(u,v,6,54,277,118,'iron',rack,int((u<400)==(i>0)))
        part(i*415,j*665,6,199,48,43,'birch','counter')
        workstation(s,x+i*437,y+j*740,6,-j,pc=True)
        face(403,1425,6,335,42,128,'iron',rack)
        if parcel:
            for p in range(3):
                part(i*(354+53*p),j*667,49,48,37,19+7*p,'wood','parcel_label')
            item('clipboard','interiors/clipboard01',492,661,50,19)
            for u,v in ((310,1080),(451,1264),(307,1294)):
                part(u*i,v*j,6,89,74,49,'wood','parcel_label')
        else:
            for v in (1054,1233):
                part(i*391,j*v,6,58,148,84,'iron','vending',0)
        return

    style=list(MENUS).index(name)
    menu='diner_'+str(style)
    # The pancake shop has a short waiting area. Family tables cluster by
    # the windows, leaving the west door and the central passage open.
    seats=(
        ((232,203),(549,255),(549,388),(549,520),(246,683)),
        ((261,190),(261,318),(560,300),(560,471),(560,642)),
        ((237,268),(538,202),(514,550),(251,703)),
        ((565,242),(565,377),(232,659)),
        ((239,212),(552,270),(552,392),(239,681),(552,681)),
        ((247,316),(541,183),(541,533),(541,678)),
    )[style]
    # Fill the two walls up to the service queue. Keep the central aisle
    # and the west/east storefront cut-through between 421 and 586 clear.
    additions=(((244,333),(246,583),(550,664)),((561,190),(235,684)),
               ((538,351),(539,685),(243,383)),((240,210),(243,327),(554,526),(552,670)),
               ((232,354),(549,526)),((544,349),(244,688)))
    seats+=additions[style]
    for v in (298,674):
        side=1 if v==298 else -1
        a=x+i*(632 if side>0 else 157)
        sign=s.box(a-2,y+j*v-85,84,a+2,y+j*v+85,126,HIDE,
                   sides={int(i*side<0):'diner_'+str(style)},mode='fit')
        sign.visual_only=True
    for u in (217,570):
        for v in (340,635):
            item('litter','fairgrounds/garbage_pile01',u+11,v+54,6,(style+v)%170)
    item('mop','unique/mopbucket01',607,748,8,8*style)
    item('bin','interiors/trashcankitchen01',188,765,6,90)
    finish=('birch','sage','paper','birch','wood','sage')[style]
    for row,(u,v) in enumerate(seats):
        item('folding','interiors/table_folding',u,v,6,90)
        s.box(x+i*u-45,y+j*v-47,6,x+i*u+45,y+j*v+47,36,HIDE)
        part(i*u,j*v,36,90,38,1,finish)
        for n,(q,a) in enumerate(((-1,-1),(-1,1),(1,-1),(1,1))):
            event=(row*7+style*3+n*5)%13
            if event<3 or (style==3 and q==1):continue
            s.prop('chair',MODELS['chair'][0 if style in (1,3) else 2],
                   x+i*(u+a*(23 if event==9 else 20)),y+j*(v+q*34),
                   6,-90*j*q+(49 if event==9 else event*2-15))
        state=(row+2*style)%6
        if state in (0,2,4):
            item('plate','fairgrounds/garbage_paper_plate',u-20,v+3,37,27)
            if state==0:
                item('pot','misc/pot-2',u+2,v,39,-23)
                item('plate','fairgrounds/garbage_paper_plate',u+22,v-4,37,18)
            elif state==2:
                s.prop('mug',MODELS['mug'][0],x+i*(u-4),y+j*(v+8),37,-21*j)
                item('teapot','misc/tea_pot-1',u+12,v,37,47)
            else:item('bottle','junk/garbage_glassbottle003a',u+31,v+6,45,114)
        elif state==1:
            item('mealbox','junk/garbage_fastfoodcontainer01a',u+17,v,40,11*i)
            item('can','junk/garbage_sodacan01a',u-6,v-9,41,7)
        elif state==3:
            item('bag','collectables/backpack',u-8,v,37,0)
    # Cooks work between the hatch and tiled back wall. A 144 HU opening
    # at the side serves the scullery and the store behind the kitchen.
    face(324,861,6,332,54,44,'silver','hatch')
    face(324,861,50,338,60,4,'silver','trays',5)
    for u in (164,484):
        part(i*u,j*848,54,6,17,59,'iron')
    face(324,851,113,340,36,60,'iron',menu)
    part(i*324,j*831,108,324,5,5,'tube')
    face(324,1059,6,334,16,170,'inside','backkitchen')
    part(i*324,j*1023,6,326,54,45,'silver','hatch')
    part(i*226,j*1309,6,122,217,132,'silver','locker',0)
    face(452,1421,6,291,59,46,'silver','counter')
    face(614,983,6,48,128,123,'iron','vending',int(i<0))
    stove=(213,276,367,223,412,349)[style]
    item('vent','furniture/kitchen_vent1',stove,1049,164,-90*j)
    item('pot','misc/pot-1' if style%2 else 'misc/pot-2',stove,1016,54 if style%2 else 53,13*i)
    item('register','interiors/cashregister01',204 if style%2 else 448,862,54,90*j)
    if style in (0,3):
        for m in range(3):
            item('mealbox','junk/garbage_fastfoodcontainer01a',272+36*m,850+5*m,57,11*i-9*m)
        item('box','junk/cardboard_box04',329,1360,20,3)
    elif style in (1,5):
        item('mop','unique/mopbucket01',197,1116,8,39)
        item('pot','c17/metalpot001a',449,1015,59,-15)
        item('litter','fairgrounds/garbage_pile01',194,764,6,85*i)
    else:
        item('cart','equipment/cart_utility_01',337,1341,6,90)
        item('teapot','misc/tea_pot-1',242,856,54,31*i)
        item('plate','fairgrounds/garbage_paper_plate',277,849,54)
    item('clipboard','interiors/clipboard01',351+style*33,1420,54,19)
    tone=((86,68,43),(44,68,59),(57,69,73),(112,71,39),(95,53,36),(76,79,51))[style]
    s.gallery_lights.append((x+i*stove,y+j*788,96,tone,234))


def build(s, key, zh, x, y, a, c, h, prop, spot):
    def part(u, v, z, w, d, height, mat, front=None, axis=1):
        prop(x+u, y+v, z, w, d, height, mat, front, axis)

    pool = key == 'swim'
    work = key == 'service'
    # Leave a full-height clear span for the natatorium.
    if not pool:
        s.box(x-a, y-c, 184, x+a, y+c, h, 'brick' if work else 'faculty',
              sides={4:'ceiling'}, structural=True)
    part(0, 0, h, 2*a+58, 2*c+58, 18, 'roof')
    for i in (-1, 1):
        part(0, i*c, 130, 212, 24, 54, 'iron')
        if key in ('dc','zc'):
            # Recesses continue through the building below the main slab.
            part(i*a,0,167,24,196,17,'iron')
        else:part(i*a, 0, 130, 24, 196, 54, 'iron')
        part(0, (c+57)*i, 147, 422, 113, 12, 'iron')
        part(0, (c+113)*i, 158, 278, 8, 57, 'iron', 'name_'+key)
        part((a+16)*i, 0, 176 if key in ('dc','zc') else 139, 7, 96, 38, 'iron', 'side_'+key, 0)
        for j in (-1, 1):
            # Leave 212 and 196 HU openings on the two axes.
            part((a+106)*i/2, j*c, 0, a-106, 22, 184, 'windows')
            if key in ('dc','zc'):
                # Orient each storefront towards the street with its matching
                # room number. Interior faces stay free of reversed lettering.
                n = 1+int(i>0)+2*int(j>0)
                if key=='zc':n+=4
                l,r = sorted((y+j*98,y+j*c))
                s.box(x+i*a-11,l,0,x+i*a+11,r,184,'iron',
                      sides={int(i>0):f'arcade{n}',int(i<0):'inside'},mode='fit')
            else:
                part(i*a, (c+98)*j/2, 0, 22, c-98, 184, 'brick' if work else 'glazing')
    if pool:
        natatorium(s, x, y, a, c, h, part, spot)
        return

    for n, (i, j) in enumerate(((-1,-1),(1,-1),(-1,1),(1,1)), 1):
        u = i*(a//2+63)
        s.waypoints.append((zh+'房间'+str(n), x+u, y+j*145))
        title = f'room_shop_{key}_{100+n}'
        s.styles[title] = (SHOPS[key][n-1], str(n+100))
        # Two independent entrances per shop. The service bay is shallower.
        for l, r in ((144,abs(u)-76), (abs(u)+76,a-10)):
            part(i*(l+r)/2, 98*j, 6, r-l, 14, 178, 'plaster')
        part(u, 98*j, 128, 152, 14, 56, 'iron')
        part(u, 88*j, 136, 116, 6, 36, 'iron', title)
        if work:
            part(144*i, 160*j, 6, 16, 120, 178, 'brick')
            part(144*i, 448*j, 6, 16, 144, 178, 'brick')
            part(i*661, j*306, 6, 60, 196, 106, 'iron', 'locker', 0)
            workstation(s,x+u,y+j*395,6,j,pc=n==1)
            continue
        # Long shop windows broken by a second door and rear stock room.
        part(i*144, j*259, 6, 16, 324, 178, 'glazing')
        part(i*144, j*1022, 6, 16, 872, 178, 'inside')
        part(i*144, j*504, 133, 16, 166, 51, 'iron')
        part(i*133, j*504, 137, 6, 116, 36, 'iron', title, 0)
        storefront(s,x,y,i,j,SHOPS[key][n-1],part)
        for v in (343, 913, 1256):
            part(i*405, j*v, 177, 110, 10, 7, 'tube')
            s.gallery_lights.append((x+i*405,y+j*v,156,(48,63,66),291))
    for j in (-1,1):
        for v in ((335,) if work else (315,766,1250)):
            if key=='dc' and j>0:continue
            part(0,j*v,177,20,142,7,'tube')
            s.gallery_lights.append((x,y+j*v,145,(63,72,62),314))
    s.ent('light',x,y,151,_light='183 196 171 330')


def natatorium(s, x, y, a, c, h, part, spot):
    """A recessed, drained competition basin with no deep-water path hazard."""
    spot('终南游泳馆 · 池畔', x, y+431, -90)
    s.box(x-750, y-300, 6, x+750, y+300, 7, 'swimlanes', mode='fit')
    for i in (-1, 1):
        # The lip is a single step down. Keep all four approaches traversable.
        part((a+750)*i/2,0,6,a-750,600,11,'tile')
        part(0,(c+300)*i/2,6,a*2,c-300,11,'tile')
        part(0,305*i,17,1500,10,2,'silver')
        part(i*a,0,184,36,2*c,h-184,'gold')
        part(0,i*c,184,2*a,36,h-184,'gold')
        part(0,(c+16)*i,180,2*a+34,67,23,'iron')
        part((a+16)*i,0,180,67,2*c+34,23,'iron')
        # Vertical bronze fins, clerestory and an articulated light roof.
        for u in range(-1000,1001,200):
            part(u,(c+39)*i,204,27,48,h-204,'gold')
        for v in (-460,-230,0,230,460):
            part((a+39)*i,v,204,48,27,h-204,'gold')
        if i > 0:
            part(0,c-26,287,2*a-38,17,119,'glazing')
        for j in (-1,1):
            u = 682 if j > 0 else 352
            part(i*u,j*485,17,360,40,33,'wood','lounge')
            part(i*(u+21),j*541,17,418,46,117,'iron','locker')
            for v in (90,150,210,270):
                # Starting blocks with a clear emergency route in the middle.
                part(i*788,j*v,17,28,27,23,'silver')
                part(i*788,j*v,40,53,46,6,'iron')
            if j > 0:
                for u in (267,393):
                    s.prop('chair', MODELS['chair'][0], x+i*u, y+483, 17, -90+i*5)
    for u in (-800,-400,0,400,800):
        # The three middle trusses tuck into the gallery wall (-290..-280).
        # Their original ends crossed the aisle at standing eye height. Keep
        # the north bearing and the two longer trusses outside the wing.
        cut=64 if abs(u)<=400 else 0
        part(u,153+cut//2,h-65,42,2*c-342-cut,65,'silver')
        for j in (-1,1):
            v = 326 if j>0 else -126
            part(u,v,h-71,17,211,6,'tube')
            s.gallery_lights.append((x+u,y+v,h-98,(48,86,92),570))
    s.gallery_lights.append((x,y,174,(43,79,88),578))
    _pool_gallery(s,x,y,h,part)


def _pool_gallery(s,x,y,h,part):
    """Two independent stair routes up the south edge of the tall pool hall."""
    from source import HIDE
    bounds = x-634,y-554,x+634,y-280
    first,second = [],[]
    s.upper.extend((dict(bounds=bounds,z=206,stairs=first,first_tread=18),
                    dict(bounds=bounds,z=414,from_z=206,stairs=second)))
    s.waypoints.extend((('终南游泳馆 2F · 看台',x,y-360,206),
                        ('终南游泳馆 3F · 侧廊',x-472,y-360,414)))

    def slab(l,b,r,t,z):
        s.box(x+l,y+b,z-18,x+r,y+t,z,'tile',sides={4:'ceiling'})

    slab(-634,-554,634,-280,206)
    # An uninterrupted cross aisle in front of the two upper stair openings.
    slab(-634,-422,634,-280,414)
    slab(-146,-554,146,-422,414)
    part(0,-285,206,1268,10,37,'iron')
    part(0,-285,243,1268,10,4,'silver')
    part(0,-285,414,1268,10,h-414,'inside')
    part(0,-270,396,1268,20,18,'silver')
    for side in (-1,1):
        left,right=sorted((side*458,side*634))
        slab(left,-554,right,-422,414)
        for base,start,flights in ((0,946,first),(206,458,second)):
            flights.append((x+side*start,y-488,-side,0,132,13,24,16))
            for n in range(13):
                u=side*(start-12-24*n)
                top=base+16*(n+1)
                # The pool deck already raises the first approach by 17 HU.
                if not base:top=max(18,min(top,206))
                tread=s.box(x+u-12,y-554,top-16 if base else 17,
                            x+u+12,y-422,top,'stone',
                            sides={5:'arena_tread',int(side>0):'arena_riser'},mode='fit',
                            structural=True)
                tread.tread_direction=-side
            # A solid cheek and the rear wall conceal the back of each flight.
            part(side*(start-156),-417,base or 17,312,10,246 if base else 232,'inside')
            s.gallery_lights.append((x+side*(start-160),y-482,base+170,(68,76,70),280))
        part(side*790,-563,17,312,18,232,'inside')
        part(side*302,-563,206,312,18,246,'inside')
        part(side*464,-488,414,12,132,43,'iron')
        part(side*628,-351,206,12,122,46,'iron')
        part(side*628,-417,414,12,274,h-414,'inside')
        # Keep the sightline to the lane ends open over the dark red seat backs.
        for centre in (210,456):
            part(side*centre,-314,206,200,10,34,'red')
            for n in range(7):
                s.prop('chair',MODELS['chair'][0],x+side*(centre+28*(n-3)),y-304,206,90)
        for z in (206,414):
            ceil=396 if z==206 else h
            part(side*318,-369,ceil-6,215,12,6,'tube')
            s.gallery_lights.append((x+side*318,y-369,ceil-20,(53,77,85),403))
        u=x+side*374
        s.box(u-108,y-292,448,u+108,y-290,501,HIDE,sides={2:'innerpane_cold'},mode='fit')
        # Sporting gear left on the landing. Keep the centre of the aisle free.
        s.prop('luggage','models/props_unique/airport/luggage2.mdl',x+side*88,y-526,414,side*21)
        s.prop('flask','models/props_interiors/waterbottle.mdl',x+side*64,y-306,206,side*15)


def residences(s, xy, prop):
    # Separate parallel wings and stair cores produce an actual court. Leave
    # the centre open under the first wing to see through from the hospital.
    x,y = xy(919,856)
    s.styles['name_zy23'] = ('竹园公寓23号楼','ZHUYUAN 23')
    for j in (-1,1):
        v=y+j*351
        s.box(x-850,v-196,128,x+850,v+196,1408,'plaster',
              sides={2:'balconies',3:'balconies'},structural=True)
        prop(x,v,1408,1736,429,21,'roof')
        for i in (-1,1):
            prop(x+i*491,v,0,718,392,128,'glazing')
            prop(x+i*628,v,1429,136,145,53,'stone')
            prop(x+i*812,v+j*197,128,76,13,1280,'stone')
        prop(x,v+j*235,132,447,136,14,'iron')
        prop(x,v+j*299,146,314,8,64,'iron','name_zy23')
        # Mirrored L returns around an open centre as on the project rendering.
        prop(x-j*718,y+j*67,0,264,176,1408,'faculty')
        prop(x-j*718,y+j*67,1408,298,194,21,'roof')


def exteriors():
    """Street faces under shuttered businesses and new dormitory galleries."""
    from materials import canvas,age,label,facade
    import random
    out={}
    im=facade(('#a58f7d','#6f6457','#d9ceb7',256,(81,106,125)))
    from PIL import ImageDraw
    d=ImageDraw.Draw(im)
    for y in (0,256):
        d.rectangle((0,y+177,511,y+233),'#453d36')
        for u in range(2,512,14):d.line((u,y+143,u,y+224),'#8a8581',3)
        d.line((0,y+143,511,y+143),'#625d56',5)
        d.rectangle((0,y+222,511,y+245),'#d4c8b0')
        d.rectangle((0,y+245,511,y+255),'#756659')
    out['balconies']=age(im,.45)
    for m,(text,(bg,items)) in enumerate(MENUS.items()):
        im,d=canvas('#262d2c',1024,256)
        d.rectangle((7,8,1016,248),bg,outline='#a28c64',width=4)
        label(d,(157,102),text,266,65,'#f4dfb0')
        label(d,(157,177),'请  凭  票  取  餐',221,26,'#cfbe93')
        for k,dish in enumerate(items.split('|')):
            u=310+342*(k//3)
            v=21+72*(k%3)
            food,price=dish.split()
            d.rectangle((u,v,u+330,v+68),'#cdc4a8')
            label(d,(u+116,v+34),food,211,39,'#34332c')
            from remnants import strip
            strip(d,u+211,v+4,u+324,v+65,49*m+k)
        out['diner_'+str(m)]=age(im,.72).resize((512,128))
    im,d=canvas('#3e3934',512,512)
    rng=random.Random(909)
    for row in range(4):
        y=row*128
        x=5
        while x<465:
            w=min(501-x,rng.randint(44,110))
            t=y+rng.randint(15,75)
            d.rectangle((x,t,x+w-2,y+121),rng.choice(('#b99763','#988362','#9c744c','#d0c4aa')),outline='#544136')
            d.rectangle((x+w//2-4,t,x+w//2+5,y+121),'#89724f')
            d.rectangle((x+6,t+7,x+33,t+25),'#d8d5c9')
            for a in range(10,30,3):d.line((x+a,t+10,x+a,t+17),'#303334',rng.randint(1,2))
            x+=w
        d.rectangle((0,y+120,511,y+127),'#607077')
        d.line((0,y+120,511,y+120),'#abafb0',2)
    out['parcel_bay']=age(im,.8)
    out['parcel_label']=age(im.crop((5,13,88,121)).resize((128,128)),.45)
    for n,text in enumerate(SHOPS['dc']+SHOPS['zc'],1):
        bg=MENUS[text][0] if text in MENUS else ('#254761' if n==4 else '#264635')
        rng=random.Random(n)
        im,d=canvas('#3e403a',1024,128)
        for i in range(4):
            l=i*256
            d.rectangle((l+5,13,l+251,112),bg)
            words=([text,'堂 食    外 带','取餐处','家常小炒' if n==2 else text] if text in MENUS else
                   ['寄件','快递收寄','取件','打包台'] if n==4 else ['生活超市','果蔬','日用百货','收银台'])
            label(d,(l+128,29),words[i],216,23,'#e1d3ab')
            d.rectangle((l+7,46,l+249,125),'#182226')
            for u in range(l+9,l+247,32):
                d.rectangle((u,48,u+26,119),rng.choice(('#2e3837','#344142','#232c30')))
                d.line((u,60,u+26,60),'#101b21',3)
                for j in range(3):
                    v=85+j*13
                    d.rectangle((u+3,v-9,u+21,v),rng.choice(('#72614e','#454544','#534c43')))
            for v in range(46,rng.choice((58,71,95,123)),4):
                d.rectangle((l+7,v,l+249,v+3),'#686a62')
                d.line((l+7,v,l+249,v),'#8c8c7f')
                d.line((l+7,v+3,l+249,v+3),'#343d3e')
            d.rectangle((l,12,l+6,127),'#8b8575')
        out[f'arcade{n}']=age(im,1.25)
    return out
