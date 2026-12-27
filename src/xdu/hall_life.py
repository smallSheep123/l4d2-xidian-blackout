"""Occupied edges of campus lobbies, workshops and common rooms.

These are fictional arrangements for the campaign. Use only existing game
model references, retain the actual aisle and leave all information panels
and story objects functional. The small collision proxies are for furniture,
never the papers, cables, luggage handles, projector controls or utensils.
"""
from source import HIDE
from .living import Front
from .lakeside import _Frame
from .fixtures import rod


# Origin above the supporting surface. Solid footprint = half width across
# the wall, half depth, height in HU. Width and depth follow model yaw zero.
_ITEMS = {
    'desk':('workdesk','office/desk_01',0,(51,19,32)),
    'trestle':('folding','interiors/table_folding',0,(42,17,30)),
    'chair':('chair','interiors/foldingchair',0,(10,10,36)),
    'office':('chair','interiors/chair_office2',0,(12,12,39)),
    'lobby':('lobby','interiors/chairlobby01',0,(17,16,43)),
    'sofa':('sofa','interiors/sofa01',0,(52,19,38)),
    'easy':('armchair','interiors/sofa_chair01',0,(21,21,39)),
    'bench':('bench','de_train/lockerbench',0,(58,5,22)),
    'locker':('filegroup','interiors/file_cabinet1_group',0,(31,13,63)),
    'file':('drawers','cs_office/file_cabinet1',0,(10,13,63)),
    'bookshelf':('shelf','interiors/bookcase_64_96',0,(31,8,95)),
    'phone':('landline','interiors/phone',0,None),
    'coffee':('coffeemaker','interiors/coffee_maker',0,None),
    'mug':('mug','cs_office/coffee_mug',0,None),
    'tall':('plant','plants/pottedplant_tall01',0,(6,6,29)),
    'papers':('file','interiors/clipboard01',0,None),
    'archive':('filebox','cs_office/file_box',0,None),
    'book':('shelfbooks','interiors/books01',0,None),
    'books':('shelfbooks','interiors/books02',0,None),
    'printer':('printer','interiors/printer',0,None),
    'box':('box','cs_office/cardboard_box01',0,(11,12,19)),
    'smallbox':('box','junk/cardboard_box07',4,None),
    'crate':('crate','junk/plasticcrate01a',7.5,(12,8,15)),
    'shoe':('shoe','junk/shoe001a',2,None),
    'drinks':('cooler','interiors/water_cooler',0,(7,8,64)),
    'jug':('flask','interiors/waterbottle',0,None),
    'laundry':('washer','interiors/washer',0,(15,15,53)),
    'flight':('case','fairgrounds/anvil_case_casters_64',0,(31,15,35)),
    'flight32':('case','fairgrounds/anvil_case_32',0,(15,15,32)),
    'wedge':('speaker','fairgrounds/monitor_speaker',0,(15,10,16)),
    'bag':('holdall','unique/airport/luggage4',0,(15,6,21)),
    'case':('suitcase','unique/airport/luggage2',0,(16,5,24)),
    'open':('opencase','waterfront/suitcase_open',0,None),
    'iv':('iv','unique/hospital/iv_pole',0,(6,6,60)),
    'med':('medcart','c17/hospital_cart01',17,(8,12,34)),
    'cart':('cart','equipment/cart_utility_01',0,(16,11,40)),
    'bucket':('mop','unique/mopbucket01',0,(11,11,32)),
    'bin':('bin','interiors/trashcan01',0,(11,11,54)),
    'lamp':('desklamp','interiors/lamp_table01',-.75,None),
    'monitor':('monitor','interiors/computer_monitor',0,None),
    'keyboard':('keypad','c17/computer01_keyboard',0,None),
    'mouse':('mouse','cs_office/computer_mouse',0,None),
}


class _Wall:
    """Local X is right when facing the wall, Y points into the room."""
    def __init__(self,s,x,y,z,i):
        self.s=s
        self.f=Front(s,x,y,i)
        self.h=z
        self.yaw=(180,0,-90,90)[i]

    def pt(self,x,y,z):
        return (*self.f.pt(x,-y),z+self.h)

    def block(self,l,b,z,r,t,h,m,front=None,solid=False):
        bounds=self.f.bounds(l,-t,self.h+z,r,-b,self.h+h)
        sides={self.f.f:front} if front else None
        o=self.s.box(*bounds,m,sides=sides,mode='fit' if front else 'tile',structural=solid)
        if m!=HIDE:
            o.full=True
            o.visual_only=not solid
        return o

    def tube(self,x,y,z,d,r,m,vertical=False):
        f=_Frame(self.s,*self.f.pt(x,-y),self.yaw-90,self.h+z)
        f.lathe(0,0,0,[(0,r,m),(d,r,m)],8,vertical=vertical)

    def line(self,pts,width,m):
        for a,b in zip(pts,pts[1:]):
            rod(self.s,self.pt(*a),self.pt(*b),width,m,6)

    def item(self,key,x,y,z=0,turn=0):
        kind,path,offset,solid=_ITEMS[key]
        prefix='models/props/' if path.startswith(('de_train/','cs_office/')) else 'models/props_'
        self.s.prop(kind,prefix+path+'.mdl',*self.pt(x,y,z+offset),(self.yaw+turn)%360)
        if solid and z==0:
            u,d,h=solid
            if abs(turn)%180==90:u,d=d,u
            self.block(x-u,y-d,0,x+u,y+d,h,HIDE,solid=True)

    def items(self,*rows):
        for entry in rows:self.item(*entry)


def _mail(w):
    # Open pigeonholes, some shut, with little projecting brass pulls.
    w.block(-56,6,0,56,28,29,'wr_oak',solid=True)
    w.block(-58,4,29,58,32,32,'birch')
    w.block(-56,6,32,56,7,84,'wood')
    for x in range(-56,56,22):
        w.block(x,7,32,x+2,24,84,'wr_oak')
    for z in range(32,85,13):
        w.block(-54,7,z,54,24,z+1,'birch')
    for j in range(4):
        for i in range(5):
            l,z=-54+22*i,33+13*j
            if (i,j) in ((2,0),(0,1),(4,3),(1,3),(3,2)):
                w.block(l+2,10,z,l+19,24,z+2,'paper')
                w.block(l+4,13,z+2,l+18,28,z+3,'ms_olive' if i==2 else 'paper')
            elif (i,j) not in ((1,0),(3,0),(4,1),(0,2)):
                w.block(l,21,z,l+20,24,z+12,'wr_oak')
                w.block(l+5,24,z+4,l+15,25,z+8,'iron')
                w.block(l+6,25,z+5,l+14,26,z+7,'paper')
                w.tube(l+16,24,z+3,2,1.2,'silver')
    w.block(-58,5,85,58,26,88,'wr_oak')
    w.block(-55,6,29,55,23,87,HIDE,solid=True)


def _press(w):
    w.items(('desk',-7,30),('printer',-39,30,31.95),
            ('papers',11,39,31.95,-75),('phone',30,24,31.95,8),('tall',57,18))
    for j in range(4):
        w.block(-20,12,32+j*2,1,24,33+j*2,'paper')
        w.block(-21,11,33+j*2,2,25,34+j*2,('wr_oak','ms_olive')[j%2])
    # Two shallow in-trays and steel brackets above the printer.
    w.block(-54,0,60,-4,18,62,'iron')
    w.block(-53,0,71,-5,17,73,'wc_metal')
    for x in (-51,-10):
        w.block(x,0,53,x+3,2,75,'wr_zinc')
        w.line([(x+1,2,54),(x+1,15,60)],1.2,'wr_zinc')
    w.block(-44,3,62,-20,16,66,'paper')
    w.block(-45,2,66,-18,17,67,'ms_olive')


def _lecture(w):
    w.items(('flight',-26,24),('wedge',-26,24,35.05,6),('flight32',30,25),
            ('papers',31,23,32.05,-17))
    # Microphone stand and a coiled lead, with plugged ends.
    w.tube(48,49,0,2,10,'iron',True)
    w.tube(48,49,2,58,1,'wc_metal',True)
    w.line([(48,49,59),(38,47,65),(30,47,65)],1.05,'iron')
    w.tube(30,45,65,6,2,'black')
    w.line([(30,45,65),(42,44,57),(47,47,35),(47,47,9),(44,49,1),
            (28,54,1),(8,53,1),(-8,46,1),(-15,40,13)],.82,'bike_rubber')


def _prototype(w):
    # Old bench oscilloscope: separate chassis, rubber feet, bezel, banks of
    # recessed controls, and two leads resting on the benchtop.
    w.item('desk',0,30)
    for x in (-39,-9):
        w.block(x,15,32,x+5,37,34,'black')
    w.block(-44,12,34,0,39,59,'wc_metal')
    w.block(-42,39,35,-2,40,58,'wr_zinc')
    w.block(-40,40,36,-18,42,57,'iron')
    w.block(-39,42,37,-19,43,56,'black','deadmonitor')
    for z in (39,46,53):
        for x in (-12,-5):
            w.tube(x,40,z,3,2.6,'black')
            w.tube(x,43,z,1,1.8,'silver')
    for x in (-27,-21):
        w.tube(x,40,34,4,1.5,'wc_metal')
    w.line([(-27,44,35),(-18,48,33),(17,47,33),(26,41,33),(31,35,33)],.8,'black')
    w.line([(-21,44,35),(-15,45,33),(6,38,33),(19,39,33)],.8,'ws_actred')
    w.items(('papers',26,23,31.95,12),('lamp',42,33,31.95))
    w.block(5,10,32,14,17,36,'iron')
    for x in (5,12):w.block(x,10,36,x+2,17,42,'pv_zinc')
    w.tube(9,10,40,8,3,'ms_olive')


def _returns(w):
    # A wheeled steel tray rack, with some empty runners still visible.
    for x in (-40,40):
        for y in (11,42):
            w.tube(x,y-2,5,4,5,'bike_rubber')
            w.tube(x,y-2.3,5,4.6,2,'wr_zinc')
            w.block(x-2,y-3,4,x+2,y-2,11,'iron')
            w.block(x-2,y-2,10,x+2,y+2,64,'wc_metal')
    for z in (10,21,32,43,54,64):
        w.block(-41,10,z,41,43,z+2,'pv_zinc')
        if z in (21,43):continue
        for x in (-32,-9,14):
            w.block(x,14,z+2,x+18,41,z+3,'wc_metal')
            w.block(x+1,15,z+3,x+17,40,z+4,'wr_zinc')
        if z!=10:w.tube(-24,29,z+4,1,7,'birch',True)
    w.block(-42,9,0,42,44,66,HIDE,solid=True)
    w.item('bin',60,25)


def _reading(w):
    w.item('bookshelf',-17,20)
    for z,parts in ((6.7,(-26,1)),(23.8,(-36,-10)),(40.5,(-31,0)),(57.1,(2,)),(73.7,(-36,-9))):
        for j,u in enumerate(parts):
            w.item('book' if j==0 else 'books',u,25,z,-90)
    w.items(('crate',37,23),('papers',36,48,0,27))


def _laundry(w):
    w.items(('laundry',-36,27),('laundry',1,27),('crate',42,24),('bucket',41,49,0,87))
    w.block(-52,0,68,19,15,70,'wc_metal')
    for x in (-49,12):
        w.line([(x,1,59),(x,12,68)],1,'silver')
    for x,h in ((-46,9),(-37,11),(-9,12),(0,10)):
        w.tube(x,8,70,h,3.7,'birch' if x< -20 else 'ms_olive',True)
        w.tube(x,8,70+h,2,2,'silver',True)
    for x in (-36,1):
        w.line([(x,11,40),(x,8,57),(x+6,4,62),(x+6,1,62)],1.1,'bike_rubber')


def _basketball(w):
    from math import cos, sin, pi
    # Pebbled maroon ball with four curved black panel seams. The two
    # dark zones at either pole join the bands without a hole at the axis.
    def pt(j,i):
        a=pi*(j-4)/8
        t=2*pi*(i//4)/4+(.0,.09,.57,1.07)[i%4]+.28*sin(2*a)
        return w.pt(round(8*cos(a)*cos(t),3),round(43+8*cos(a)*sin(t),3),
                    round(8+8*sin(a),3))
    for i in range(16):
        for j in range(8):
            q=(pt(j,i),pt(j+1,i),pt(j+1,i+1),pt(j,i+1))
            # Wall-local Y is left handed relative to the map.
            q=tuple(dict.fromkeys(q))
            w.s.facet(q[::-1],'bike_rubber' if i%4==0 else 'ws_actred')


def _umbrellas(w):
    w.block(-29,8,0,29,30,3,'iron')
    for x in (-28,26):
        for y in (9,27):w.block(x,y,3,x+2,y+2,30,'wc_metal')
    for z in (9,28):
        w.block(-28,9,z,28,11,z+2,'silver')
        w.block(-28,27,z,28,29,z+2,'silver')
        for x in (-28,-9,9,26):w.block(x,11,z,x+2,27,z+2,'silver')
    w.block(-28,9,0,28,29,30,HIDE,solid=True)
    for j,(x,shade) in enumerate(((-18,'seat'),(0,'ms_olive'),(18,'ws_actred'))):
        a=41+3*j
        f=_Frame(w.s,*w.f.pt(x,-18),0,w.h)
        f.lathe(0,0,3,[(0,.85,'iron'),(4,1,'iron'),(6,2,shade),(a-14,4,shade),
                       (a-12,4,'black'),(a-3,6,shade)],7,vertical=True)
        w.line([(x,18,a),(x,18,a+8),(x+2,18,a+11),(x+6,18,a+11),
                (x+8,18,a+8),(x+8,18,a+6)],1.5,'wr_oak')


def _cloakroom(w):
    # A wardrobe rail left by the stage crew. Two folded hangers.
    for x in (-48,48):
        w.block(x-3,7,0,x+3,43,3,'iron')
        w.block(x-2,23,3,x+2,27,79,'wc_metal')
    w.block(-50,23,79,50,27,83,'silver')
    w.block(-48,24,8,48,26,11,'wc_metal')
    for u in (-17,21):
        w.line([(u+2,27,80),(u+3,26,85),(u-2,22,84),(u-2,21,76),
                (u-17,21,67),(u+14,21,67),(u-2,21,76)],.91,'wr_oak')
    w.block(-49,22,0,49,28,82,HIDE,solid=True)
    w.items(('bag',-14,40),('case',23,39))


def _coax(w):
    # Cable reel on an A-frame with a hand crank. A short loose length
    # lies between the drum and the field instrument case.
    for x in (-40,-3):
        w.block(x-4,8,0,x+4,49,4,'wc_metal')
        for y in (11,45):
            w.line([(x,y,4),(x,28,29)],2,'wr_zinc')
    f=_Frame(w.s,*w.f.pt(-44,-28),w.yaw,w.h)
    f.lathe(0,0,28,[(0,2,'iron'),(45,2,'wr_zinc')],8)
    f.lathe(0,0,28,[(10,21,'birch'),(12,21,'wr_oak'),(12,16,'iron'),
                     (33,16,'bike_rubber'),(33,21,'wr_oak'),(35,21,'birch')],14)
    for x in (14,19,24,29):
        f.lathe(0,0,28,[(x,16.6,'black'),(x+1,16.6,'iron')],12,ends=False)
    w.line([(1,28,28),(3,31,36),(10,31,36)],1.6,'iron')
    w.line([(-20,42,24),(-18,49,6),(-14,48,1),(2,45,1),(10,33,1),(21,17,1)],.85,'black')
    w.block(-41,11,0,-2,45,46,HIDE,solid=True)
    w.item('flight32',35,28)
    w.item('papers',33,28,32,-25)


def _dorm(w):
    # Move-in bags are on the side opposite the live switch. No interactive
    # models or illuminated notices compete with that control.
    w.items(('case',-32,20),('bag',-24,40),('box',18,26),('smallbox',22,25,19.3))
    w.block(-42,0,49,43,4,79,'wr_oak')
    w.block(-39,4,52,40,5,76,'ms_olive')
    for j in range(7):
        x=j*11-33
        w.tube(x,5,70,4,1.3,'silver')
        if j in (1,5):continue
        w.line([(x,8,70),(x-3,8,61),(x+2,8,57),(x+3,8,61),(x,8,70)],.63,'black')
        w.block(x-2,7,54,x+3,9,60,'silver' if j%2 else 'birch')


# Anchors are relative to the core in each sector, including the new
# checkpoint shifts. The last index is the wall normal (west/east/south/north).
_BASE={
    'admin':(-576,-848),'sport':(1952,2448),'mus':(1568,-1344),
    'hall':(-5360,6352),'community':(-9696,3920),'act':(-5056,1504),
    'dx':(5096,1120),'dxc':(1688,5056),
    'a':(-5056,-80),'b':(128,-1472),'c':(4880,16),'lib':(-1600,2288),
    'd':(-5624,368),'f':(2224,560),'g':(800,-2944),'xy1':(-1984,1592),
    'xy2':(704,4064),'hospital':(24,5400),'zy':(1848,4320),
    'zcant':(-3816,120),'zc':(-1584,2048),'dc':(2640,2168),
    'ht':(4136,-1840),'hc':(632,3272),
}


def _place(s):
    def at(key,x,y,z,i):
        a,b=s.cores[key][:2]
        u,v=_BASE[key]
        return _Wall(s,x+a-u,y+b-v,z,i)

    n=s.chapter
    if n==1:
        # Leave the east return open. The cabinet used to straddle its jamb.
        _press(at('admin',-341,-1408,6,3))
        at('admin',-430,-595,310,0).items(('locker',-31,23),('file',17,23),
            ('archive',-33,23,63,-5),('crate',49,25))
        at('admin',-773,-298,310,2).items(('easy',-31,32),('easy',23,32),('tall',60,20))
    elif n==2:
        _basketball(at('sport',1012,2196,6,1))
        at('sport',1012,2196,6,1).items(('bench',1,16),('shoe',-32,37,0,74),
            ('shoe',-20,40,0,99),('bag',27,33),('jug',53,38))
        # An uncrated display case and its transport gear at the side exit.
        w=at('mus',1353,-1808,6,3)
        w.items(('flight',-26,24),('papers',-23,23,41.05,17),('cart',40,29))
        w.block(-49,11,35,-8,37,38,'wr_oak')
        w.block(-49,11,38,-8,14,57,'wood')
        for x in (-49,-11):
            w.block(x,14,38,x+3,37,57,'wr_oak')
        w.block(-46,34,38,-11,37,51,'wr_oak')
        w.block(-45,15,38,-12,33,41,'ms_olive')
    elif n==3:
        _lecture(at('hall',-5230,6132,6,0))
        at('hall',-5788,6448,6,2).items(('trestle',-10,30),('book',-40,25,30,-90),
            ('papers',-6,39,30,9),('archive',15,23,30,-90),('chair',54,28,0,-9))
        at('hall',-6715,6583,6,1).items(('lobby',-42,28),('lobby',4,28),
            ('case',49,17),('bag',43,33,0,10))
    elif n==4:
        _mail(at('community',-9373,3824,6,3))
        _umbrellas(at('community',-9019,3824,6,3))
        at('community',-9069,4030,6,3).items(('sofa',-10,30),('tall',59,17))
        at('community',-9566,4206,6,0).items(('desk',6,28),('phone',-33,32,32),
            ('monitor',-5,19,32),('keyboard',-5,37,32),('mouse',18,38,32),
            ('papers',42,29,32,81))
        at('community',-9826,4171,6,1).items(('drinks',-18,19),('jug',5,16),
            ('jug',19,28),('bin',49,23))
    elif n==5:
        _dorm(at('dx',5270,-323,6,0))
        at('dx',4357,1471,154,1).items(('drinks',-28,23),('jug',-5,21),
            ('jug',14,22),('bin',49,24))
        _laundry(at('dx',4675,1279,310,3))
        at('dx',5553,1279,466,3).items(('desk',5,31),('lamp',41,24,32),
            ('mug',24,23,32,48),('papers',-9,42,32,-75),('books',-25,19,32,-90))
        at('dxc',2608,4861,6,1).items(('cart',21,31),('crate',-31,23),('bucket',-7,43))
    elif n==6:
        _cloakroom(at('act',-3922,919,156,0))
        at('act',-5456,1003,6,2).items(('flight',-22,25),('flight32',39,23),
            ('wedge',-30,25,35,6),('papers',45,25,32,-11))
        at('act',-6142,907,156,1).items(('chair',-45,24),('chair',-13,26,0,10),
            ('open',34,33,0,90))
    elif n==7:
        at('a',-5186,102,6,1).items(('drinks',-48,23),('jug',-26,20),
            ('lobby',5,29),('lobby',46,29))
        at('b',569,-1971,154,3).items(('locker',-28,22),('archive',-35,22,63,-90),
            ('chair',25,20,0,16),('bin',54,26))
        at('b',185,-1153,310,2).items(('trestle',6,26),('printer',29,26,30),
            ('books',-9,27,30,28),('papers',-26,37,30,64),('tall',-56,21))
        at('c',5010,-242,6,0).items(('bench',3,20),('case',-34,36),('shoe',11,41,0,9))
    elif n==8:
        _reading(at('lib',-1560,1710,154,3))
        at('lib',-2151,1537,310,3).items(('desk',-4,28),('lamp',-40,23,32),
            ('book',-20,26,32,-90),('papers',11,38,32,61),
            ('books',27,26,32,-84),('bin',64,26))
        at('lib',-2345,2126,310,1).items(('cart',-27,27),('file',10,22),('tall',52,26))
    elif n==9:
        _press(at('d',-5171,263,206,0))
        at('d',-6843,372,206,1).items(('lobby',-45,31),('lobby',-3,31),('lobby',39,31))
        at('f',3098,507,154,0).items(('bin',-52,20),('drinks',5,19),('jug',28,22))
        at('f',2577,950,466,2).items(('desk',0,28),('monitor',-29,18,32),
            ('keyboard',-29,39,32),('mouse',-9,39,32),('printer',25,26,32))
    elif n==10:
        _coax(at('xy1',-2946,1530,6,1))
        at('g',1312,-3470,154,3).items(('sofa',-10,29),('bin',58,21))
        _prototype(at('xy1',-2028,1285,6,3))
        at('xy1',-2328,1669,6,2).items(('locker',30,23),('file',-24,23),
            ('archive',17,23,63,-90),('tall',-53,21))
        at('xy1',-1358,1207,6,0).items(('flight',-26,23),('box',34,24),
            ('smallbox',38,26,19.3),('papers',-31,24,35,-24))
        at('xy2',437,3968,6,3).items(('trestle',-13,31),('coffee',-41,21,30),
            ('mug',-38,38,30),('mug',-25,28,30,49),('papers',16,24,30,43),('drinks',52,22))
        at('xy2',834,4294,6,0).items(('lobby',-33,29),('lobby',10,29),
            ('tall',52,20),('bag',50,41))
    elif n==11:
        at('hospital',726,5549,466,1).items(('lobby',-12,30),('iv',-53,21),('lobby',33,30))
        at('hospital',-859,6054,466,2).items(('med',-28,28),('med',0,33,0,90),('bin',52,20))
        at('hospital',173,5920,6,2).items(('desk',-11,27),('phone',-47,21,32),
            ('monitor',-13,17,32),('keyboard',-13,37,32),
            ('papers',24,34,32,-12),('file',57,22))
    elif n==12:
        _laundry(at('zy',1425,4479,310,3))
        at('zy',1846,4636,622,2).items(('bench',0,19),('shoe',-38,36,0,95),
            ('shoe',-27,38,0,82),('bag',18,39))
        _returns(at('zcant',-4516,24,6,3))
        at('zcant',-2922,72,206,0).items(('cart',-29,28),('bucket',22,36))
    elif n==13:
        at('zc',-1448,699,6,0).items(('flight',-32,24),('cart',34,27),('smallbox',-23,27,35))
        w=at('zc',-1704,1292,6,1)
        w.items(('trestle',-13,27),('printer',9,26,30),('box',-40,27,30),
                ('smallbox',-43,26,49.3),('crate',56,17))
        at('dc',2504,788,6,1).items(('drinks',-52,18),('jug',-32,19),
            ('lobby',1,28),('lobby',44,28))
        _returns(at('dc',2776,1351,6,0))
    elif n==14:
        at('ht',4266,-2015,6,0).items(('case',-36,18),('bag',-28,37,0,7),
            ('chair',15,27,0,9),('tall',47,22))
        at('ht',4006,-1665,6,1).items(('drinks',-24,22),('jug',-5,16),('bin',47,27))
        at('hc',901,3124,6,3).items(('bucket',-46,32),('cart',3,26),('crate',48,32))


def install(s):
    if s.chapter==15 or hasattr(s,'hall_life'):return
    start=(len(s.props),len(s.boxes),len(s.surfaces))
    group,tier=s.group,s.tier
    try:
        s.group='hall_life'
        s.tier=0
        _place(s)
    finally:
        s.group,s.tier=group,tier
    if hasattr(s,'geometry'):
        s.geometry.extend((poly,key) for _,_,poly,key in s.surfaces[start[2]:])
    s.hall_life=(len(s.props)-start[0],len(s.boxes)-start[1],len(s.surfaces)-start[2])
