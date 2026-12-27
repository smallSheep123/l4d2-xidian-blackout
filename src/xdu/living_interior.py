"""Room-scale joinery for the north campus, in the existing local cores.

Public guides identify the uses of these spaces. The precise stall fixtures,
work surfaces, screens and furniture arrangements are scene dressing. The
service openings are real cuts. No waypoint or script depends on them.
"""
from random import Random

from source import collision_brush
from .shop_depth import _Face


class _Room(_Face):
    """Positive V is the public side. Measurements are in HU above the floor."""

    def solid(self, l, b, z, r, t, h, key, top=None):
        sides = {5: top} if top else None
        o = self.s.box(*self.bounds(l, b, z, r, t, h), key,
                       sides=sides, structural=True)
        o.full = True
        return o

    def screen(self, width, height, timber=False, fins=0):
        """Solid dado capped by a see-through timber or brushed steel grid."""
        w = width / 2
        trim, core = ('wr_oak', 'wood') if timber else ('wc_metal', 'sage')
        self.solid(-w, -4, 0, w, 4, height, core)
        self.slab(-w-.6, -5, 0, w+.6, 5, 5, 'wc_plinth', omit=(4,))
        self.slab(-w-1, -6, height, w+1, 6, height+3, trim)
        if not fins:
            return
        rise = height + 36
        for k in range(fins+1):
            u = -w + 2 + (width-4)*k/fins
            self.slab(u-2, -3, height+3, u+2, 3, rise, trim, omit=(4, 5))
        self.slab(-w, -4, rise, w, 4, rise+3, trim)

    def table(self, width, depth, height=36, timber=False):
        """Inset kick, overhanging counter and individually edged drawer faces."""
        w, d = width/2, depth/2
        rim, case = ('wood', 'wr_oak') if timber else ('wr_zinc', 'wc_metal')
        self.solid(-w, -d, 0, w, d, height-3, case)
        self.slab(-w-2, -d-2, height-3, w+2, d+2, height, rim,
                  top='birch' if timber else 'silver')
        self.slab(-w, d, 0, w, d+1, 4, 'wc_plinth', omit=(2, 4))
        num = max(2, int(width/38))
        for i in range(num):
            a = -w+width*i/num
            c = a+width/(2*num)
            self.slab(a+1, d, 5, a+width/num-1, d+1, height-5, rim, omit=(2,))
            self.slab(c-6, d+1, height-11, c+6, d+2, height-9, 'iron', omit=(2,))

    def stack(self, u, v, z, count=4):
        """Returned metal trays with rolled lips and an exposed empty well."""
        for i in range(count):
            a = z+i*1.3
            self.slab(u-10, v-7, a, u+10, v+7, a+1.3, 'wc_metal',
                      top='silver', omit=(4,) if i == count-1 else (4, 5))
            self.slab(u-10.5, v-7.5, a+.65, u+10.5, v+7.5, a+1.25, 'wr_zinc',
                      omit=(4, 5))
        a = z+count*1.3
        self.slab(u-9, v-6, a, u+9, v+6, a+.28, 'wc_metal', omit=(4,))

    def hood(self, width, height, key='wc_metal', floor=117):
        """Low soffit with suspended narrow channels and a shielded underside."""
        w = width/2
        self.slab(-w, -16, floor, w, 16, floor+9, key)
        self.slab(-w-1, -17, floor-2, w+1, 17, floor, 'iron', omit=(5,))
        for u in (-w+10, w-10):
            self.slab(u-1.5, -2, floor+9, u+1.5, 2, height, 'wc_metal', omit=(4, 5))
        h = min(49, w-19)
        self.slab(-h, -7, floor-4, h, 7, floor-2, 'wc_return', omit=(5,))
        self.s.skin(*self.bounds(-h+3, -5, floor-5, h-3, 5, floor-4),
                    'tube', (4,), 'fit')


def _clinic(s):
    # The old fee and dispensing signs were on a solid wall in front of
    # the staffed desks. Lift them to the lintel. Preserve the existing
    # waist rail and the 76 HU clear doorway between the two windows.
    x, y = s.cores['hospital'][:2]
    for c, l, r, sign in ((324, 146, 455, 'hp_cash'), (639, 531, 850, 'hp_pharmacy')):
        o = next((j for j in s.boxes if j.group == 'hospital' and
                  j.b == (x+l, y-110, 6, x+r, y-96, 138)), None)
        if not o:
            continue
        for j in s.boxes:
            if j.group == 'hospital' and 'xdu/'+sign in j.mats:
                a,b,_,A,B,_ = j.b
                j.b = (a, b, 101, A, B, 125)
        f = _Room(s, x+c, y-96, 0)
        s.boxes.remove(o)
        # Keep the original jamb centre but notch the masonry around
        # the wider lintel. Stop the running base trim at the wall.
        if c == 324:
            ends = ((l-c,-55,6,138), (55,r-c,6,112), (55,r-c-2,112,138))
        else:
            ends = ((l-c,-55,6,112), (l-c+2,-55,112,138), (55,r-c,6,138))
        for a,b,z,h in (*ends,(-55,55,6,47), (-55,55,83,138)):
            q = f.solid(a,-14,z,b,0,h,'wc_lime6')
            q.mats = list(o.mats)
        for j in list(s.boxes):
            if j.group != 'hospital' or 'xdu/wc_plinth' not in j.mats:
                continue
            a,b,z,A,B,h = j.b
            if (a-x, B-y) == (146,-101):
                j.b = (a,b,z,A,y-110,h)
            elif (a-x, B-y) == (847,-67):
                j.b = (a,b,z,A,y-110,h)
                f.slab(a-x-c,0,z,A-x-c,29,h,'wc_plinth',top='wc_return',omit=(1,2,4))
        f.solid(-55,-23,47,55,12,50,'wr_zinc',top='wc_sill')
        for a in (-55,51):
            f.slab(a,-15,50,a+4,1,83,'wc_metal',omit=(4,5))
        # Sliding tracks, folded shutter and transaction tray. The opening
        # is low enough that it cannot be mistaken for another crawl route.
        f.slab(-51,-8,50,51,-4,51,'wr_zinc',omit=(0,1,4))
        f.slab(-51,-10,77,51,-3,83,'wc_metal',omit=(0,1,5))
        f.slab(-3,-9,51,0,-3,77,'wr_zinc',omit=(4,5))
        for a in (-43,5):
            f.slab(a,-2,50,a+30,10,51.3,'wc_metal',top='wr_zinc',omit=(4,))
            f.slab(a+2,0,51.3,a+28,8,51.6,'sage',omit=(4,))
        f.item('clipboard','_interiors/clipboard01',-26,-15,50,9)
        if c == 639:
            for a in (12,23,34):
                f.slab(a,-20,50,a+8,-11,56,'deskwhite',top='paper',omit=(4,))
                f.slab(a,-11,51,a+8,-10.7,53,'sage',omit=(2,))
    # Short return between the waiting seats and the corridor. The other
    # end remains open to both the room door and the northern cross aisle.
    _Room(s,x+276,y+268,0,6).screen(206,48,False,4)
    _Room(s,x+718,y+367,90,6).screen(178,55)
    # Back counter faces the staff. A separate short wall shields the
    # consultation corner without deflecting the north-south main route.
    f = _Room(s,x+378,y-454,0,6)
    f.table(156,41)
    f.item('filebox','/cs_office/file_box',-48,-5,36,5)
    f.item('mug','/cs_office/coffee_mug',47,7,36)
    f.item('clipboard','_interiors/clipboard01',17,-3,36,-8)
    _Room(s,x+515,y-394,90,6).screen(174,63,False,3)
    # A pulled screen in the second observation bay. The opposite bank
    # already has curtains, oxygen fittings and the specimen waypoint.
    for u in (-699,-283):
        f = _Room(s,x+u,y-200,90,6)
        f.solid(-71,-3,0,71,3,83,'sage')
        for d in (-1,1):
            for j in range(8):
                a = -69+j*18
                f.slab(a,min(d*3,d*4.5),13,a+5,max(d*3,d*4.5),81,
                       'wc_return',omit=(3 if d<0 else 2,))
        f.slab(-72,-4,83,72,4,86,'wr_zinc',omit=(4,))
        for a in (-70,68):
            f.slab(a,-2,86,a+2,2,132,'wc_metal',omit=(4,5))
    # Shared rear wall of the two beds is no longer an unbroken blank.
    for u in (-652,-334):
        f = _Room(s,x+u,y-110,180,6)
        f.slab(-39,0,38,39,6,50,'wc_sill',top='wr_zinc',omit=(2,))
        f.slab(-39,6,41,39,7,44,'sage',omit=(2,))
        for a in (-32,-18,18,32):
            f.slab(a-4,7,40,a+4,8,48,'wc_metal',omit=(2,))
            f.slab(a-2,8,42,a+2,9,46,'black',omit=(2,))



def _backroom(s, x, y, i, j, timber):
    # A return at the true end of the existing kitchen wall. Keep the
    # 99 HU gap between the rear service door and the drinks machine.
    f = _Room(s,x+i*540,y+j*1059,0 if j<0 else 180,6)
    w = 49
    f.solid(-w,-8,101,w,8,178,'wc_flat')
    f.slab(-w,-8,97,w,8,101,'wc_metal',omit=(5,))
    for a in (-w,w-4):
        f.solid(a,-8,0,a+4,8,97,'wc_metal')
        f.slab(a,8,0,a+4,10,34,'wr_zinc',omit=(2,))
    # One sliding leaf pulled aside over the service wall. An exposed
    # hanger track, metal kickplate and handle face the stock room.
    edge = -i*j
    g = _Room(s,x+i*445,y+j*1067,180 if j<0 else 0,6)
    g.slab(-42,0,1,42,5,102,'wr_oak' if timber else 'wc_metal',omit=(2,))
    g.slab(-40,5,3,40,6,23,'wr_zinc',omit=(2,))
    for h in (43,56):
        g.slab(edge*33-1,5,h,edge*33+1,9,h+2,'iron',omit=(2,))
    g.slab(edge*33-1,9,43,edge*33+1,11,58,'silver',omit=(2,))
    a,b = sorted((-42*edge,143*edge))
    g.slab(a,0,102,b,8,107,'wc_metal',omit=(2,))
    # A working shelf over the metal prep counter, leaving the chopping
    # block, note, misplaced cardboard box and locker approach intact.
    g = _Room(s,x+i*447,y+j*1459,0 if j<0 else 180,6)
    g.slab(-126,0,74,126,24,77,'wr_zinc',top='silver',omit=(2,))
    for a in (-114,0,114):
        g.slab(a-2,0,56,a+2,3,74,'wc_metal',omit=(2,5))
        g.bar((a,3,58),(a,20,74),1.1,'wc_metal')
    g.stack(-91,13,77,3)
    g.item('mealbox','_junk/garbage_fastfoodcontainer01a',-23,12,78,25)
    g.stack(73 if timber else 37,13,77,2)


def _endcap(s,o,rng):
    """Unpainted customer side of the two island racks in the west shop."""
    a,b,z,A,B,h = o.b
    o.mats[1] = 'xdu/wr_skirt'
    f = _Room(s,A,(b+B)/2,-90,z)
    for u in (-74,-2,70):
        f.slab(u,0,0,u+4,14,h-z,'wc_metal',omit=(2,4))
    for i in range(4):
        level = 3+i*20
        for u in (-70,2):
            f.slab(u,0,level,u+68,14,level+2,'wr_zinc',omit=(0,1,2))
            f.slab(u,14,level,u+68,15,level+2.5,'iron',omit=(2,))
            if rng.random()<.18:
                continue
            f.slab(u+5,15,level+.2,u+18,15.3,level+2.2,'paper',omit=(2,))
            tone = rng.choice(('birch','wr_oak','sage','deskwhite','seat'))
            if i==1:
                for k in range(rng.randrange(2,5)):
                    f.turned(u+7+k*11,8,((4,level+2,None),(4,level+11,tone),
                                          (2,level+14,tone),(2,level+15,'wc_metal')),6)
            else:
                for k in range(rng.randrange(2,5)):
                    v = u+3+k*15
                    t = rng.randrange(10,14)
                    g = level+rng.randrange(11,17)
                    f.slab(v,2,level+2,v+12,t,g,tone,top='birch',omit=(4,))
                    f.slab(v+1,t,g-5,v+11,t+.35,g-2,'paper',omit=(2,))


def _shop(s,key,x,y):
    east = key == 'dc'
    # No narrowing of the two perpendicular public streets. Only the
    # dining bays have screens, placed between existing groups of seats.
    for i,j in ((-1,-1),(1,-1),(-1,1)):
        _backroom(s,x,y,i,j,east)
        # Kitchen-side timber or steel returns. Gaps on both sides allow
        # flanking movement and preserve the original table approaches.
        if (i,j) == (-1,-1) and east:
            for v in (-310,-600):
                _Room(s,x-564,y+v,0,6).screen(126,52,True,5 if v==-310 else 0)
            _Room(s,x-223,y-267,0,6).screen(112,61,True)
            _Room(s,x-491,y-222,90,6).screen(152,44,True,4)
        elif (i,j) == (1,-1) and not east:
            _Room(s,x+557,y-365,0,6).screen(140,60,False,5)
            _Room(s,x+249,y-254,0,6).screen(150,52)
            _Room(s,x+486,y-454,90,6).screen(126,50)
        else:
            _Room(s,x+i*472,y+j*215,90,6).screen(151,48,east,4)
        # Door-side service station. The guest can walk either side of
        # the wall end or stop short of the hatch without blocking it.
        if j<0 and (i<0)==east:
            g = _Room(s,x+i*337,y-680,90*i,6)
            g.table(132,46,39,east)
            if east:
                g.item('register','_interiors/cashregister01',-38,-2,39,180)
                g.item('clipboard','_interiors/clipboard01',26,4,39,12)
            else:
                g.stack(-37,0,39,4)
                g.stack(-9,4,39,2)
                g.item('mealbox','_junk/garbage_fastfoodcontainer01a',43,-8,40,9)
            g.hood(156,178,'wr_oak' if east else 'wc_metal',106)
        # A true room within the hall: lower the back preparation ceiling
        # behind the existing dividing wall, with its own wall-end fascia.
        g = _Room(s,x+i*397,y+j*1174,0 if j<0 else 180,6)
        g.slab(-239,-68,142,239,106,147,'wc_return',omit=(5,))
        g.slab(-239,98,138,239,106,142,'wc_metal',omit=(5,))
        for u in (-136,136):
            g.slab(u-44,-14,139,u+44,1,142,'wr_zinc',omit=(5,))
    if east:
        # Upstairs newspaper/parcel counter with the dining room open
        # directly opposite it. Leave the entire central landing intact.
        _Room(s,x-158,y+921,90,206).screen(224,50,True,6)
        _Room(s,x-370,y+879,0,206).screen(312,47,True)
    else:
        # Both sides of the island shelves should read as stocked bays.
        rng = Random(817)
        for o in list(s.boxes):
            if (o.group == key and o.b[0]==x+362 and o.b[3]==x+420 and
                    o.b[1]-y in (980,1159) and o.mats[1]=='xdu/vending'):
                _endcap(s,o,rng)
        # L-shaped till, open staff side to the west and a customer bag
        # ledge below the register. The south pass-through remains free.
        g = _Room(s,x+517,y+765,270,6)
        g.table(130,35,43)
        g.item('mealbox','_junk/garbage_fastfoodcontainer01a',-48,0,44)
        g.item('clipboard','_interiors/clipboard01',30,3,43,-9)
        g.hood(138,178,'wc_metal',113)


def _markets(s):
    for key in ('dc','zc'):
        _shop(s,key,*s.cores[key][:2])


def _return(f, ceiling, slim=False):
    """Tray return with two pass-throughs, a side splash and a drying rack."""
    f.table(160,50)
    f.solid(-82,-37,0,82,-28,94,'wc_return')
    f.slab(-82,-37,94,82,-27,97,'wr_zinc')
    for a in (-79,77):
        f.slab(a,-28,36,a+2,25,88,'wc_metal',omit=(2,4,5))
    for z in ((87,) if slim else (62,87)):
        f.slab(-77,-28,z,77,-3,z+2,'wc_metal',top='silver',omit=(0,1,2))
        f.slab(-77,-4,z+2,77,-2,z+4,'wr_zinc',omit=(0,1,4))
    if not slim:
        f.stack(36,-16,64,5)
        f.stack(6,-15,64,3)
        for u in range(-68,-19,7):
            f.slab(u,-23,64,u+1,-5,78,'wr_zinc',omit=(4,))
        f.item('crate','_junk/plasticcrate01a',-54,0,43.5,90)
        f.hood(158,ceiling)
    f.stack(38,6,36,3)
    f.item('plate','_fairgrounds/garbage_paper_plate',59,16,36)


def _lofts(s):
    # Ground-floor bunks run north-south, perpendicular to the upper
    # suite previously treated by zhuyuan_detail. Leave bed, lighting,
    # desk and ladder endpoints intact. The continuous solid is separate.
    drop = set()
    count = 0
    for o in s.boxes:
        if o.group!='zy' or o.owner or collision_brush(o):
            continue
        l,b,z,r,t,h = o.b
        if z==10 and 'xdu/scare_lv_rungs' in o.mats:
            centre = l+2 if o.mats[0]=='xdu/scare_lv_rungs' else r-2
            f = _Room(s,centre,b,0)
            for a in range(15,73,14):
                f.slab(-1.6,1,a,1.6,t-b-1,a+1.8,'iron',top='wc_metal',omit=(2,3))
            drop.add(id(o))
        elif z==82 and 'xdu/bedrail' in o.mats and t-b==56:
            f = _Room(s,(l+r)/2,b,0,z)
            for u in (0,27,54):
                f.slab(-1,u,0,1,u+2,8,'wc_metal',omit=(4,5))
            f.slab(-1.35,0,8,1.35,56,10,'silver')
            drop.add(id(o))
        elif z==36 and any(m.startswith('xdu/lv_cubby') for m in o.mats):
            open_right = o.mats[1].startswith('xdu/lv_cubby')
            o.mats = ['xdu/wr_oak']*6
            o.full = True
            # Only three of the painted backs had shelves. Fit all twelve
            # above the actual monitor tops and between the end panels.
            f = _Room(s,r if open_right else l-15,b+5,0,65)
            f.slab(0,0,-2,15,45,0,'birch',omit=(0 if open_right else 1,))
            start = 3 if count%2 else 27
            for k in range(1+count%3):
                tone = ('seat','sage','wr_oak')[(count+k)%3]
                f.slab(1+k*.45,start+k,1.5*k,12+k*.45,start+14+k,1.5*(k+1),
                       tone,top='paper',omit=(4,))
            count += 1
        elif (z,h,r-l,t-b)==(60,62,15,45) and 'xdu/birch' in o.mats:
            drop.add(id(o))
    s.boxes[:] = [o for o in s.boxes if id(o) not in drop]


def _bamboo(s):
    _lofts(s)
    x,y = s.cores['zcant'][:2]
    # The seats opposite the south doors now belong to two alcoves rather
    # than one undifferentiated ring. Preserve both the cross aisle and
    # the straight line out through the middle of the glazed vestibule.
    _return(_Room(s,x+298,y-584,180,6),178)
    _Room(s,x+375,y-798,90,6).screen(186,58,False,5)
    _Room(s,x-477,y-799,90,6).screen(188,52,True,5)
    _Room(s,x-645,y-676,0,6).screen(296,56,True)
    # The empty strip at the east stair now opens into a return bay and
    # the west stair has a short screen shielding the service worktop.
    f = _Room(s,x+1481,y+246,180,6)
    _return(f,178)
    _Room(s,x+1588,y+389,90,6).screen(332,60,False,5)
    _Room(s,x-1057,y-289,90,6).screen(247,56,True,4)
    # Keep the inner queue-sized gap between chair backs and the hatch.
    # Lower dividers sit *between* seat banks. Dining tables remain
    # approachable from either end of the long shared aisle.
    for a in (-655,-381,381,655):
        f = _Room(s,x+a,y+110,0,6)
        f.screen(120,40,True)
    # Upper crossing: wooden booths on the left, a low collection counter
    # with a projecting end and staff side on the right. No new detour.
    for a in (-282,282):
        _Room(s,x+a,y-89,0,206).screen(360,46,True,7)
        _Room(s,x+a,y+190,0,206).screen(338,43)
    _return(_Room(s,x+671,y+185,180,206),187)
    _Room(s,x+779,y+120,90,206).screen(207,61,False,4)
    # Slim low lighting over the ends of the booths, not over the stairs.
    for a in (-275,275):
        _Room(s,x+a,y+112,0,206).hood(316,187,'wr_oak',125)


def _cases(s):
    # Replace the painted fronts outside suite 707. The old case becomes
    # the full-depth closed lower cupboard. Physical upper backs sit 18 HU
    # behind the new shelf lips, so the models stand in free space.
    rng = Random(939)
    for o in list(s.boxes):
        if o.group != 'ht' or o.owner or not collision_brush(o):
            continue
        side = next((i for i,m in enumerate(o.mats[:4])
                     if m.startswith('xdu/books') or m=='xdu/lv_books'),None)
        if side is None:
            continue
        a,b,z,A,B,h = o.b
        height = h-z
        if height not in (37,55,106):
            continue
        yaw = (90,-90,180,0)[side]
        w = (B-b if side<2 else A-a)/2
        depth = A-a if side<2 else B-b
        x,y = ((a,(b+B)/2),(A,(b+B)/2),((a+A)/2,b),((a+A)/2,B))[side]
        f = _Room(s,x,y,yaw,z)
        bottom = {37:16, 55:33, 106:44}[height]
        o.b = a,b,z,A,B,z+bottom
        o.mats = ['xdu/wood']*6
        o.mode = 'tile'
        o.full = True
        f.solid(-w,-depth,bottom,w,-18,height,'wood')
        f.solid(-w,-18,height-3,w,0,height,'wood')
        for u in (-w,w-3):
            f.slab(u,-18,bottom,u+3,0,height-3,'wood',omit=(2,4,5))
        if height == 106:
            # Hollow framed cubbies over the shut cabinet. A continuous
            # top still supports the old residents' own pile of books.
            f.slab(-w+3,-18,72,w-3,0,75,'wr_oak',top='birch',omit=(0,1,2))
            f.slab(-2,-18,bottom,2,0,72,'wr_oak',omit=(2,4,5))
            f.slab(-1,0,0,1,1,bottom,'iron',omit=(2,4))
            f.slab(-8,1,32,8,2,35,'wc_metal',omit=(2,))
        for level in ((bottom,75) if height==106 else (bottom,)):
            places=[-w+20,w-20]
            if w>65 and height==106:
                places.append(rng.choice((-18,18)) if level==bottom else 0)
            for pos in places:
                f.item('books','_interiors/books0'+str(rng.choice((1,2))),
                       pos,-4,level,yaw+rng.choice((-3,0,4)))


def _haitang(s):
    _cases(s)
    x,y = s.cores['hc'][:2]
    # Recessed tray collection next to the broad southern vestibule. The
    # pair of screens leaves the view to the staircase and exits intact.
    _return(_Room(s,x+389,y-783,180,6),178,slim=True)
    _Room(s,x-540,y-972,0,6).screen(334,52,True,6)
    _Room(s,x+494,y-891,90,6).screen(251,49)
    _Room(s,x-248,y-435,90,6).screen(288,44,True,4)
    _Room(s,x-103,y+285,90,6).screen(114,48)
    for j in (-1,1):
        _Room(s,x-173,y+j*394,0,206).screen(188,55,True)


def install(s):
    """After the existing detailed fixtures, before the first route solve."""
    work = {11:_clinic,12:_bamboo,13:_markets,14:_haitang}.get(s.chapter)
    if not work or hasattr(s,'living_interior'):
        return getattr(s,'living_interior',{})
    previous = s.group,s.tier
    nb,nf,np = len(s.boxes),len(s.surfaces),len(s.props)
    try:
        s.group,s.tier = 'living_interior',0
        work(s)
    finally:
        s.group,s.tier = previous
    s.living_interior = dict(brushes=len(s.boxes)-nb, facets=len(s.surfaces)-nf,
                             props=len(s.props)-np)
    return s.living_interior
