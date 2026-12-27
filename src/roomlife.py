"""Universities after closing time. Coordinates are Source hammer units."""
from source import HIDE
from interior_models import MODELS
import random

# Each numbered token appears once on the floor where the university listed
# it. Grouped windows stay together. A separate fascia is not evidence that
# two numbered stalls were neighbours. Gaps have torn or peeled boards.
# https://www.thepaper.cn/newsDetail_forward_32783420
def _bank(*entries):
    out=[('', '')]*6
    for pos,no,text in entries:
        out[pos]=(str(no),text)
    return tuple(out)


SERVICES={
    'hc': _bank((0,19,'豆浆油条'),(4,23,'腊汁肉夹馍')),
    'hcside': _bank((3,7,'川香小炒')),
    'hc2': _bank((1,4,'大盘鸡')),
    'hc2side': _bank((0,13,'兰州牛肉拉面'),(5,19,'瓦香鸡')),
    'dxc': _bank((0,9,'大众快餐'),(1,10,'大众快餐')),
    'dxcside': _bank((0,20,'广东粿条'),(3,23,'手工拉条子'),(4,24,'手工拉条子')),
    'dxc2': _bank((0,20,'兰州牛肉拉面'),(1,21,'兰州牛肉拉面'),
                  (3,25,'烤盘饭'),(4,26,'烤盘饭'),(5,27,'烤盘饭')),
    'dxc2side': _bank((2,8,'烤肉饭')),
    'zcant': _bank(*[(j,6+j,'明厨优选') for j in range(4)]),
    'zcantside': _bank((4,27,'母鸡汤泡饼')),
    'night': _bank((0,10,'石锅菜')),
    'noodles': _bank((4,28,'羊杂面')),
    'hot': _bank(),
    'late': _bank(),
    'nightwall': _bank(),
}


def stall_bank(group,z,side,key):
    """Choose one distinct service pass in the full and chapter scenes."""
    if group=='zcant':
        if z==320 and key=='night':return 'nightwall'
        if z==117 and side==3 and key=='hot':return 'zcantside'
    if group=='hc':
        if z==117 and key=='late':return 'hcside'
        if z==317 and key=='late':return 'hc2side'
    if group=='dxc':
        if z==117 and key=='hot':return 'dxcside'
        if z==320 and key=='dxc2':return 'dxc2side'
    return key

WALL=((2,3),(0,1))

class _Room:
    """Place an ensemble with either local axis at the front of the room."""
    def __init__(self,s,x,y,z,front,turn=False):
        self.s=s
        self.x=x
        self.y=y
        self.z=z
        self.front=front
        self.turn=int(turn)
        self.face=WALL[self.turn][int(front<0)]
        self.yaw=(180 if front>0 else 0) if turn else -90*front
        self.rng=random.Random(int(x)*937+int(y)*419+int(z))
    def at(self,u,v):
        return (self.x+v*self.front,self.y+u) if self.turn else (self.x+u,self.y+v*self.front)
    def solid(self,u,v,w,d,h,m,base=0,panel=None,face=None,top=None):
        x,y=self.at(u,v)
        if self.turn:w,d=d,w
        sides={}
        if panel:sides[self.face if face is None else face]=panel
        if top:sides[5]=top
        b=self.z+base
        return self.s.box(x-w/2,y-d/2,b,x+w/2,y+d/2,b+h,m,
                          sides=sides,mode='fit' if sides else 'tile')
    def prop(self,k,u,v,t=0,rot=0,idx=0,path=None):
        mdl='models/props_'+path+'.mdl' if path else MODELS[k][idx]
        self.s.prop(k,mdl,*self.at(u,v),self.z+t,(self.yaw+rot)%360)

    def row(self,v,n=2,dining=False,gap=62):
        if not dining:
            from lectures import general_row
            general_row(self,v,n,gap)
            return
        # Keep each half a single low obstacle. The central path stays continuous,
        # with outer return passages and a cross-aisle at each end.
        # Split out a second RNG. Rows sharing an elevation used to have the
        # same empty seats and the same chair angles. Don't change the number
        # of props or the assembler's random sequence to break that pattern.
        tilt=random.Random(round(self.x*427+self.y*93+self.z*31+v*17))
        for j in (-1,1):
            self.solid(j*(gap+46*n),v if dining else v-14,92*n,96 if dining else 66,30,HIDE)
            for col in range(n):
                u=j*(gap+46+92*col)
                self.prop('folding',u,v,path='interiors/table_folding')
                for q in ((1,-1) if dining else (1,)):
                    flip=tilt.choice((-1,1))
                    for a in (-1,1):
                        if self.rng.random()<(.26 if dining else .19):continue
                        off=self.rng.randint(-2,3)
                        turn=self.rng.randint(-8,8)
                        if tilt.random()<.17:
                            turn=tilt.choice((-66,-43,38,71,119))
                            off=3
                        self.prop('chair',u+flip*a*22,v-q*(34+off),0,(180 if q==1 else 0)+turn,2)
                if dining:
                    if self.rng.random()<.38:
                        self.prop('mealbox',u+j*20,v+5,33,j*14,path='junk/garbage_fastfoodcontainer01a')
                    elif self.rng.random()<.50:
                        self.prop('plate',u-j*19,v-7,30,7,path='fairgrounds/garbage_paper_plate')
                elif self.rng.random()<.23:
                    self.prop('books',u-j*18,v+4,30,j*11,self.rng.randrange(2))
        if gap==39 and self.turn and not dining:
            # B3: the last two tables are close to the rear entrance. Leave
            # the 78-unit central aisle empty. Only place items on this tier.
            hand=-1 if v in (163,-57,-277) else 1
            self.prop('clipboard',hand*108,v-5,30,hand*16,path='interiors/clipboard01')
            if v==-387:
                self.prop('books',-102,v+1,30,-6,1)
                self.prop('mug',-79,v-10,30,13)
                self.prop('litter',-128,v-101,0,63,path='fairgrounds/garbage_pile01')
                self.prop('luggage',142,v-89,0,74,path='unique/airport/luggage4')
            elif v==-210:
                self.prop('luggage',-135,v-72,0,93,path='unique/airport/luggage2')
                self.prop('books',103,v+2,30,-8)
            else:
                self.prop('mug',-hand*114,v-8,30,tilt.randrange(360))

    def loft(self,u,v,n):
        # Storage at one end doubles as support, and a steel ladder climbs
        # the other end. The student desk sits under the sleeping platform.
        j=1 if n%2 else -1
        self.solid(u+j*60,v,37,58,94,'birch',0,'studylocker')
        self.solid(u-j*76,v,5,60,103,'iron')
        self.solid(u,v,156,58,11,'iron',84,'duvet'+str(n%3),top='sheet')
        self.solid(u+j*13,v-30,126,4,13,'silver',95,'bedrail')
        self.prop('ladder',u-j*58,v-33,58.6,path='c17/metalladder005')
        self.prop('workdesk',u-j*15,v-3,path='office/desk_01')
        self.solid(u-j*15,v-3,108,44,32,HIDE)
        self.prop('pillow',u+j*48,v,98.5,90+(n-3)*2,path='unique/spawn_apartment/pillow01')
        self.prop('chair',u-j*8,v-46,0,180+self.rng.randint(-18,20),1 if n%3==1 else 2)
        if n%3:
            self.prop('books',u+j*20,v,32,-9*n,n%2)
        else:
            self.prop('monitor',u-j*12,v+5,32)
            self.prop('keyboard',u-j*12,v-13,32)
        if n%2:self.solid(u-j*38,v,54,56,8,'sage' if n%3 else 'blue',95)
        if n%4==1:self.prop('mug',u-j*41,v-9,32,38)

    def service(self,d,key,w,hall='zcant'):
        # Continuous steel kick plate, pass shelf and under-fascia task lights.
        # Leave the central queue and both ends of the upstairs hall free.
        signs=('night','noodles') if key=='night' else (key,)
        width=6*w*len(signs)
        trim,light={'hc':('birch',(63,58,46)),'dxc':('sage',(35,61,54)),
                    'zcant':('wood',(69,44,27))}.get(hall,('iron',(42,44,47)))
        prep=random.Random(round(self.x*193+self.y*53+self.z))
        self.solid(0,d-88,width,52,46,'silver',0,'hatch')
        self.solid(0,d-91,width,8,4,'tube',107)
        # The serving ledge and the inset prep top meet at d-104. Keep
        # their real upper faces under the dishes even on the upper floors,
        # where a long silver strip would otherwise be treated as a shade.
        ledge=self.solid(0,d-111,width+4,14,6,'silver',46)
        ledge.full=True
        ledge.scale_lip=False
        self.solid(0,d-68,width,116,8,trim,166)
        self.solid(0,d-116,width,4,12,trim,31).full=True
        for n in range(6*len(signs)+1):
            self.solid(n*w-width//2,d-81,5,24,57,'silver',50).full=True
        for bank,menu in enumerate(signs):
            u=(6*bank+3)*w-width//2
            self.solid(u,d-3,6*w,6,166,'silver',0,'backkitchen')
            self.solid(u,d-83,6*w,42,4,'silver',46,top='trays').full=True
            self.solid(u,d-84,6*w,45,55,trim,111,'stall_'+menu)
            cook=prep.sample(range(6),3)
            till=prep.sample((0,1,2),1)+prep.sample((3,4,5),1)
            served=prep.sample(range(6),3)
            for k in range(6):
                x=u+(k-2.5)*w
                # These Valve models have rear-edge pivots. Keep the intake
                # against the tiled rear wall and the preparation bench below.
                if k in cook:
                    self.prop('vent',x,d-8,159,path='furniture/kitchen_vent1')
                    self.prop('kitchen',x,d-8,0,path='furniture/kitchen_countertop1')
                    pot,h=(('misc/pot-1',46),('misc/pot-2',45),('unique/coffeepot01',45))[cook.index(k)]
                    self.prop('pot',x+prep.randint(-15,15),d-22,h,prep.randrange(-26,27),path=pot)
                if k in till:
                    self.prop('register',x+26,d-91,50,180,path='interiors/cashregister01')
                if k in served:
                    if served[0]==k:
                        self.prop('mealbox',x-16,d-94,53,15,path='junk/garbage_fastfoodcontainer01a')
                        self.prop('mealbox',x-32,d-83,53,-7,path='junk/garbage_fastfoodcontainer01a')
                    else:self.prop('plate',x-17,d-111,52,path='fairgrounds/garbage_paper_plate')
                if k in (1,4):
                    self.s.gallery_lights.append((*self.at(x,d-133),self.z+101,
                        light,202))

    def blue_tables(self,v):
        for j in (-1,1):
            u=j*153
            self.solid(u,v,184,96,30,HIDE)
            self.solid(u,v,178,33,4,'stone',27).full=True
            for side in (-1,1):
                x=u+side*48
                # Butt the upright against the crossbar at both ends. A
                # through-post would have coplanar faces after the hall turn.
                self.solid(x,v,7,7,6,'silver').full=True
                self.solid(x,v,7,76,5,'iron',6).full=True
                self.solid(x,v,7,7,16,'silver',11).full=True
                for hand in (-1,1):
                    self.solid(x,v+hand*35,5,5,7,'iron',11).full=True
            if j>0:self.prop('plate',u-28,v,32,path='fairgrounds/garbage_paper_plate')
            else:self.prop('mealbox',u+21,v-5,34,9,path='junk/garbage_fastfoodcontainer01a')

    def mint_tables(self,v):
        # Dingxiang. Keep the original collision envelope but replace loose
        # chairs with two long benches carried by the frame under the table.
        for j in (-1,1):
            u=j*153
            self.solid(u,v,184,96,30,HIDE)
            for side in (-1,1):
                self.solid(u,v+side*36,178,15,4,'mintseat',15).full=True
                self.solid(u+side*57,v,5,80,15,'silver').full=True
                self.prop('folding',u+side*46,v,path='interiors/table_folding')
                self.solid(u+side*46,v,90,34,1,HIDE,29,'mealglass',5)
            off=self.rng.choice((-63,-32,29,60))
            if self.rng.random()<.42:self.prop('plate',u+off,v+1,30,-17,path='fairgrounds/garbage_paper_plate')
            else:self.prop('mealbox',u+off,v-6,33,23,path='junk/garbage_fastfoodcontainer01a')

    def abandoned_lunch(self,key,depth):
        # One cart against the hatch, the lids and plates it left behind,
        # and two unfinished meals. Keep the 122 HU queue lane free.
        if key=='hc':
            self.prop('cart',181,depth-143,0,-8,path='equipment/cart_utility_01')
            self.prop('plate',124,depth-151,0,80,path='fairgrounds/garbage_paper_plate')
            self.prop('mealbox',99,depth-141,3,42,path='junk/garbage_fastfoodcontainer01a')
            self.prop('litter',93,depth-159,0,-8,path='fairgrounds/garbage_pile01')
            self.prop('mug',102,64,30,-47)
            self.prop('teapot',145,78,30,28,path='misc/tea_pot-1')
        elif key=='dxc':
            self.prop('mop',-207,depth-142,2,43,path='unique/mopbucket01')
            self.prop('bin',-249,depth-136,0,23,path='interiors/trashcankitchen01')
            self.prop('plate',-168,depth-154,0,-18,path='fairgrounds/garbage_paper_plate')
            self.prop('bag',156,107,19,92,path='collectables/backpack')
            self.prop('can',151,72,34,11,path='junk/garbage_sodacan01a')
        else:
            self.prop('pot',-157,73,32,17,path='misc/pot-2')
            self.prop('mug',-102,64,30,-47)
            self.prop('bottle',-219,78,38,18,path='junk/garbage_glassbottle003a')
            self.prop('box',242,depth-148,14,-12,path='junk/cardboard_box04')
            self.prop('box',235,depth-146,34,8,path='junk/cardboard_box07')
        self.prop('clipboard',0,depth-88,52,-13,path='interiors/clipboard01')

def fill(s,x,y,side,direction,kind,span,depth,idx):
    if not (kind in ('class','canteen','cafe') or kind.startswith('dorm')):return False
    key=next(reversed(s.styles)).rsplit('_',2)[1]
    a=_Room(s,x,y,6,direction)
    b=a.solid
    # Keep the supply and room-entry waypoints in the middle aisle clear.
    limit=span//2
    for j in (-1,1):
        b(j*int(limit*.48),depth//2,144,23,6,'tube',168)
    b(side*(limit+2),depth//2,15,133,43,'silver',9,'radiator',int(side<0))
    if key=='c' and idx==2:
        # Digital services: separate terminals, printers, paper and a queue.
        from interior_models import workstation
        for j in (-1,1):
            workstation(s,x+163*j,y+direction*106,6,direction,True)
            b(j*165,depth-52,137,54,37,'silver',0,'locker')
            a.prop('printer',j*174,depth-53,37,0,path='interiors/printer')
            a.prop('books',j*129,depth-42,37,7)
            b(j*149,depth-14,133,9,62,'iron',68,'notice')
        b(0,depth-8,83,8,52,'iron',65,'pc')
        a.prop('litter',214,206,1,27,path='fairgrounds/garbage_pile01')
        return True
    if key=='hall' and idx==2:
        b(0,depth-7,408,11,119,'iron',46,'deadmonitor')
        b(0,depth-85,568,117,12,'deck')
        b(-148,depth-79,67,45,51,'wood',12,'podium')
        for r in range(5):
            for j in (-1,1):
                b(205*j,80+63*r,282,32,33,HIDE)
                for col in range(8):
                    a.prop('chair',j*(80+36*col),80+63*r,0,180,0)
        return True
    if kind=='class':
        # Shallow rooms in E have a wider layout and fewer front-to-back rows.
        # Clear the 240-HU open casement at the outer end of the teaching wall.
        bay=key in ('a','b','c','d','e','f','g')
        bw=min(294,span-338) if bay else 294
        shift=max(0,319-limit+bw//2) if bay else 0
        bx=-side*shift
        lectern=-75 if shift==0 else -side*max(82,shift-24)
        b(bx,depth-6,bw,10,91,'iron',52,'blackboard')
        b(bx,depth-13,bw+2,8,4,'silver',48)
        b(bx,depth-6,213,6,19,'inside',148,'motto')
        if shift+bw//2+42<limit:
            b(-side*(shift+bw//2+22),depth-4,30,8,30,'iron',115,'clock')
        b(lectern,depth-54,86,42,49,'wood',0,'podium',top='birch')
        a.prop('books',lectern-12,depth-58,49,2)
        # All courses have a central aisle; the wider studios get extra columns.
        nr=max(2,min(6,1+(depth-180)//54))
        n=2 if limit>=269 else 1
        for r in range(nr):
            a.row(68+54*r,3 if limit>490 else n,gap=55)
        a.prop('clipboard',lectern+21,depth-63,49,side*16,path='interiors/clipboard01')
        if shift+bw//2+200<limit:
            b(-side*(shift+bw//2+122),depth-4,131,8,85,'iron',59,'notice')
        if limit>=311:
            b(0,int(depth*.43),4,6,31,'iron',147)
            b(0,int(depth*.43),90,8,48,'black',99,'deadmonitor')
    elif kind.startswith('dorm'):
        # Four loft stations per room, two on each side, facing a central aisle.
        off=min(limit-57,166)
        for j in (-1,1):
            ax=_Room(s,x+j*off,y+direction*(depth//2),6,j,True)
            for q in (-1,1):
                ax.loft(q*83,0,(idx+int(j>0)*2+int(q>0))%6)
        b(side*169,3,111,4,84,'wood',48,'hallpapers'+str(idx%3),a.face^1)
        a.prop('luggage',73,depth-55,0,14,path='unique/airport/luggage1')
        b(73,depth-55,22,26,37,HIDE)
        a.prop('litter',-82,depth-44,0,idx*22,path='fairgrounds/garbage_pile01')
    else:
        cook=key if idx==3 and key in SERVICES else 'late' if idx==0 or (idx==2 and key!='dxc') else 'hot'
        a.service(depth,cook,104 if key=='hc' else 116,key)
        # Centre tables kept in paired rows. Gap behind the second bank is
        # deliberately omitted in the shortest court to preserve the queue line.
        if key=='hc':
            a.blue_tables(72)
        elif key=='dxc':
            a.mint_tables(72)
            if depth>=404:a.mint_tables(177)
        else:
            a.row(72,2,True,61)
            if depth>=372 and not (key=="zcant" and idx==0):a.row(177,2,True,61)
            # Preserve a full queue aisle even in the shallower Haitang hall.
        if idx==3 and key in SERVICES:a.abandoned_lunch(key,depth)
    return True

def _dingxiang_middle(a,level):
    # The university's 2021 welcome guide shows four lofts in the middle
    # bedroom of type B. Keep the aisle clear to the north bedroom wall.
    # https://imagepphcloud.thepaper.cn/pph/image/149/460/617.jpg
    for j in (-1,1):
        side=_Room(a.s,a.x,a.y,a.z,j,True)
        side.solid(215,115,18,55,84,'birch',0,'studylocker')
        side.solid(215,124,186,36,32,HIDE)
        for q in (-1,1):
            v=215+q*47
            n=(level+int(j>0)*2+int(q>0))%3
            side.solid(v+44*q,115,5,56,84,'iron')
            side.solid(v,115,94,56,11,'iron',84,'duvet'+str(n),top='sheet')
            side.solid(v-q*13,86,61,4,13,'silver',95,'bedrail')
            side.prop('ladder',v+q*29,82,58.6,path='c17/metalladder005')
            side.prop('pillow',v-q*27,115,99,90+3*q,path='unique/spawn_apartment/pillow01')
            side.prop('workdesk',v+q*3,124,path='interiors/desk_metal')
            side.prop('chair',v-q*10,84,0,180+j*q*9,2)
            if n==0:side.prop('mug',v,117,33,27)
            else:side.prop('books',v+q*12,126,33,7*j,n-1)
    # Three basins face the common room. The existing tall cabinet doubles
    # as their backing. Keep the supply case and south stairs accessible.
    a.solid(-61,-275,124,4,62,'glazing',53)
    a.solid(-61,-256,116,32,32,HIDE)
    for offset in (-39,0,39):
        a.prop('basin',-61+offset,-260,1,180,path='interiors/pedestal_sink')

def suite(s,x,y,A,C,z,level,ceiling,key='zy'):
    """Four sleeping stations per wing. Both wings have a second way out."""
    a=_Room(s,x,y,z,1)
    # The north bay is a common washroom in Zhuyuan. In Dingxiang 14 the
    # two outer rooms share a third compact sleeping space across the hall.
    if key in ('zy','dx'):
        for j in (-1,1):
            a.solid(105*j,111,94,11,ceiling,'inside')
            a.solid(154*j,233,12,164,ceiling,'inside')
        a.solid(0,111,116,11,ceiling-116,'inside',116)
        a.solid(0,218,110,17,6,'tube',ceiling-7)
        s.gallery_lights.append((x,y+203,z+139,(42,63,58),226))
        if key=='zy':
            # Shared vanity, two basins, narrow mirror and WC partition.
            a.solid(-70,284,128,46,36,'tile',0,'hatch',top='washbasin')
            a.solid(-70,311,126,7,57,'glazing',57)
            a.solid(20,257,10,109,144,'sage')
            a.solid(108,204,80,9,136,'sage')
            a.prop('flask',-71,292,36,20,path='interiors/waterbottle')
            a.prop('mug',-16,290,36,-8)
            a.prop('sofa',-112,-138,0,88,path='interiors/sofa01')
            a.solid(-112,-138,40,103,35,HIDE)
            a.solid(113,-161,59,93,39,'birch',0,'locker',0)
            a.prop('books',108,-158,39,11)
        else:
            _dingxiang_middle(a,level)
    for j in (-1,1):
        # Central spine, entries under the lintels, rear exits into stair halls.
        for q in (-1,1):
            a.solid(j*158,q*110,12,87,ceiling,'inside')
            a.solid(j*363,q*153,417,12,ceiling,'inside')
            side=_Room(s,x,y,z,q)
            for i in (0,1):
                side.loft(j*(278+i*178),116,(i+level+int(q>0)*2+int(j>0))%6)
        a.solid(j*150,-j*110,4,82,84,'wood',56,'hallpapers'+str((level+j)%3),int(j<0))
        a.solid(j*158,0,13,135,ceiling-115,'iron',115,'suite'+str(1+int(j>0)),int(j<0))
        a.solid(j*407,31,151,19,6,'tube',ceiling-6)
        a.prop('luggage',j*572,j*101,0,12*j,path='unique/airport/luggage1')
        a.solid(j*572,j*101,26,29,36,HIDE)
        # The rear landing serves as a drying balcony. The window remains
        # clear at eye height, and there is a route around each end of the bay.
        a.solid(j*(A-21),j*21,23,153,44,'silver',6,'radiator',int(j<0))
        a.solid(j*(A-61),j*33,5,243,5,'iron',149)
        a.solid(j*(A-61),j*105,7,49,61,'sage' if level%2 else 'blue',90)
        a.solid(j*(A-60),j*45,7,42,46,'sheet',107)
        a.solid(j*(A-37),-j*134,49,57,81,'iron',0,'locker',int(j<0))
        a.prop('flask',j*(A-31),-j*135,81,0,path='interiors/waterbottle')
        a.prop('mug',j*(A-48),-j*126,81,23)
        a.solid(j*322,45,19,27,1,HIDE,0,'paper',5)
        # Lamp and notes share neither the monitor nor the book stack.
        # The desk centre is 15 units off-axis, its top is 31.86 above floor.
        for q in (-1,1):
            i=int(q==j)
            n=(i+level+int(q>0)*2+int(j>0))%6
            end=1 if n%2 else -1
            desk=_Room(s,x,y,z,q)
            u=j*(278+i*178)-end*42
            if q==j:
                desk.prop('desklamp',u,121,31.5,17*j,path='interiors/lamp_table01')
            else:
                desk.prop('clipboard',u,118,32,-12*j,path='interiors/clipboard01')
        if j<0:
            a.prop('litter',j*531,-68,0,20,path='fairgrounds/garbage_pile01')
        else:
            a.prop('luggage',j*548,105,0,177,path='unique/airport/luggage4')

def dress(s):
    for key,x,y,w,d in s.buildings:
        if key in ('a','b','c','d','e','f','g','ht','dx','zy','lib','admin','hospital'):
            # Older seminars and lobbies also have wall charts. Keep these
            # entirely on the wall pier beside the new exterior casement.
            for o in s.boxes:
                l,b,z,r,t,h=o.b
                if z>=180 or not x-w//2<l<r<x+w//2 or abs(abs((b+t)/2-y)-d//2)>45:continue
                if not any(m.startswith(('xdu/blackboard','xdu/notice')) for m in o.mats):continue
                hand=1 if l>x else -1
                stop=x+hand*(w//2-338)
                if (r>stop if hand>0 else l<stop):
                    size=min(r-l,w//2-495)
                    start=stop-hand*size
                    o.b=(min(start,stop),b,z,max(start,stop),t,h)
        if key in ('hc','zcant','dxc'):
            name=s.styles['name_'+key][0].split(' · ')[0]
            s.points.append((name+' · 取餐窗口',x+147+(w//2-168)//2,y+150,90,6))
        if key in ('ht','dx'):
            floor=4 if key=='ht' else 3
            label=s.styles['name_'+key][0].split(' · ')[0]
            s.points.append((label+' · 宿舍套间',x+244,y-21,7,206+208*(floor-2)))


def _station():
    from furniture import Face
    a={}
    dark='#22282a'
    trim='#7d8079'
    f=Face(192,488,dark)
    for y,h in [(3,114),(122,347)]:
        f.panel((6,y,185,y+h),'#a49a7d',4)
        f.panel((14,y+9,178,y+h-10),'#a19476',2,True)
        for j in range(4):
            f.line((62,y+27+8*j,132,y+27+8*j),'#514534',4)
            f.line((62,y+30+8*j,132,y+30+8*j),'#cdc9ac',2)
        f.panel((32,y+h//2,44,y+h//2+44),'#4d4940')
        f.oval((30,y+h//2+50,43,y+h//2+63),'#c4c3b1',dark)
    # Torn-off inventory sticker, taped timetable and oxidised handle.
    f.poly([(97,185),(159,181),(162,213),(134,211),(121,217),(98,213)],'#d6d2ba')
    f.line((104,190,152,187),'#7f5a41',2)
    f.line((105,201,142,199),'#81735a',2)
    f.box((89,286,161,394),'#675f4e')
    f.box((87,284,159,392),'#ddd9bc')
    f.label(123,297,'课 程 表',13,'#394353','print')
    for n in range(6):
        f.line((94+n*12,308,94+n*12,383),'#948b70')
        f.line((94,308+n*15,154,308+n*15),'#948b70')
    for i,j in [(0,0),(1,1),(3,2),(1,3),(2,1),(4,4)]:
        u,v=96+i*12,310+j*15
        f.box((u,v,u+8,v+10),'#9aa9a5' if i%2 else '#ba8568')
    f.poly([(105,278),(139,279),(137,289),(103,288)],(218,206,158,187))
    for i in range(63):
        xx=f.rng.randint(22,55)
        yy=f.rng.randint(316,363)
        f.line((xx,yy,xx+f.rng.randint(0,6),yy-3),(55,39,21,105))
    a['studylocker']=f.result((128,256),7)
    for i,c in enumerate(('#667879','#8b866d','#586479')):
        f=Face(624,44,dark)
        f.panel((0,1,623,28),c,3)
        for x in range(0,624,26):
            f.line((x,3,x+12,27),(185,184,170,86),3)
            f.line((x,27,x+12,3),(43,58,64,85),3)
        f.panel((0,29,623,43),trim)
        a['duvet'+str(i)]=f.result((512,32),5)
    f=Face(504,52,dark)
    for x in range(8,504,39):f.panel((x,0,x+9,52),trim,2)
    for y in (0,41):f.panel((0,y,504,y+11),'#83877b',2)
    a['bedrail']=f.result((256,32))
    for j,m in enumerate(('左室','右室')):
        f=Face(540,288,'#655c49')
        f.panel((0,0,539,287),'#6d7061',7)
        f.panel((115,133,425,262),'#263e4f',5)
        f.screws((133,150,405,243))
        f.label(270,193,m,68,'#e4debe','hand')
        a['suite'+str(j+1)]=f.result((256,128))
    f=Face(852,76,'#51352b')
    f.panel((0,0,851,75),'#71261f',4)
    f.screws((11,11,840,64))
    f.label(426,32,'厚 德    求 真    砺 学    笃 行',47,'#ddc388','chalk')
    a['motto']=f.result((512,64))
    f=Face(450,240,dark)
    f.panel((2,0,447,239),'#252b2c',5)
    f.fade((12,11,437,220),'#0f1d23','#374445')
    f.poly([(31,211),(218,11),(338,11),(130,211)],(180,183,164,11))
    f.led(398,230,'#df4c25',2)
    f.label(225,229,'X D U',9,'#bcbcae','mono')
    a['deadmonitor']=f.result((256,128),2)
    return a

# Dish names and prices are props, not a campus price list.
DISHES={
    '烤肉饭':'烤肉饭 鸡排饭 加饭','烤盘饭':'烤盘饭 加蛋 加饭',
    '兰州牛肉拉面':'牛肉拉面 加面 加牛肉','大盘鸡':'大盘鸡 皮带面 加面','瓦香鸡':'瓦香鸡 米饭 加饭',
    '豆浆油条':'原味豆浆1 红枣豆浆2 黑米粥2 油条1 茶叶蛋1 素菜包1 肉包2 葱油饼2 胡辣汤3',
    '腊汁肉夹馍':'腊汁肉夹馍8 纯瘦夹馍10 菜夹馍4 凉皮5 凉粉4 岐山擀面皮6 小米粥2 豆浆2 加馍2',
    '川香小炒':'麻婆豆腐7 宫保鸡丁10 回锅肉12 木耳肉片11 鱼香肉丝10 辣子鸡块12 青椒土豆丝6 蒜香油麦菜6 米饭1',
    '大众快餐':'荤菜5 素菜2 半荤3 一素一荤7 两素一荤9 两荤一素12 花卷1 馒头1 加米饭1',
    '广东粿条':'鲜肉粿条9 牛肉粿条12 牛杂粿条11 牛丸粿条11 原味汤粉8 鲜虾云吞10 加蛋2 加牛丸3 加粿条2',
    '手工拉条子':'过油肉12 番茄鸡蛋8 大盘鸡10 青椒炒肉10 孜然牛肉12 土豆牛腩12 加面2 煎蛋2 酸梅汤2',
    '明厨优选':'蒸蛋2 红烧肉6 糖醋里脊5 家常豆腐3 菌菇炒肉4 番茄炒蛋3 青椒肉丝5 干煸豆角3 蒜蓉菜心3 玉米排骨汤4 红薯粥2 米饭1',
    '母鸡汤泡饼':'鸡汤泡饼8 鸡丝泡饼10 鸡腿泡饼12 香菇鸡汤7 砂锅粉丝8 鸡汤米线8 加鸡蛋2 加鸡腿5 加饼2',
    '浇汁米饭':'照烧鸡腿10 黄焖鸡块11 红烧牛肉12 咖喱鸡肉10 酱香茄子7 麻辣鸡丁9 加米饭1 加煎蛋2 加青菜2',
    '石锅菜':'鱼香肉丝10 石锅豆腐8 香菇滑鸡11 土豆肥牛13 黑椒鸡块10 青椒肉丝9 番茄蛋汤3 加蛋2 加米饭1',
    '羊杂面':'羊杂面10 羊肉面13 牛肉面12 羊血粉丝8 羊肉泡馍14 羊杂汤8 加面2 加肉5 加馍2',
    '湖南蒸菜':'剁椒鱼块6 粉蒸肉6 梅菜扣肉7 蒸南瓜2 蒸水蛋3 豆豉排骨7 绿豆汤2 八宝粥2 米饭1',
    '特色炒饭':'扬州炒饭8 火腿蛋炒饭8 老干妈炒饭7 酱油炒饭6 腊肉炒饭10 牛肉炒饭12 酸豆角炒饭8 加蛋2 加饭1',
    '重庆川菜':'水煮肉片14 酸菜鱼15 毛血旺16 宫保鸡丁11 干锅花菜9 椒麻鸡12 拍黄瓜4 冰粉3 米饭1',
    '锅巴饭':'小酥肉锅巴10 酱牛肉锅巴13 脆皮鸡锅巴10 香辣鸡柳9 黑椒牛柳12 香菇青菜7 加菜2 加蛋2 加饭1',
    '油泼面':'油泼扯面8 三合一10 岐山臊子面9 浆水面7 西红柿鸡蛋8 酸汤面6 加面2 加蛋2 加臊子3',
    '砂锅米线':'素砂锅7 三鲜砂锅9 肥牛砂锅12 番茄米线8 酸辣米线8 麻辣米线8 加菜2 加肉4 加米线2',
    '麻辣烫':'素菜串1 荤菜串2 丸子串2 方便面2 土豆粉2 宽粉2 豆皮1 小油菜1 冰粉3'
}

def _closed_panel(f,x,j,bg,fg,seed):
    """Worn sign carrier. An absent label does not invent a tenant or prices."""
    import random
    r=random.Random(seed)
    paper=r.choice(('#b8ad92','#c9c0ad','#b9b4a2','#ddd0b2'))
    ink=r.choice(('#584834','#363e3c','#49372e'))
    kind=(j+seed//123)%4
    f.panel((x+2,2,x+381,74),bg,3)
    f.panel((x+2,78,x+381,187),'#867d6b',3,True)
    for y in (7,66,82,181):
        f.line((x+7,y,x+377,y),(41,37,28,90),2)
        for u in (13,371):
            f.oval((x+u-3,y-3,x+u+3,y+3),'#4d4c44')
            f.line((x+u-2,y-2,x+u+1,y-2),'#cfba96')
    # The ragged edge stays attached to the left side of the aluminium channel.
    def edge(a,b,p,q,flip):
        out=[]
        drift=0
        for y in range(a,b):
            drift=max(-16,min(16,drift+r.randint(-4,4)))
            u=p+(q-p)*(y-a)/(b-a)+r.randint(-5,4)+drift
            out.append((x+round(u),y))
        end=x+(373 if flip else 11)
        shape=[(end,a),*out,(end,b)]
        f.poly([(u+3,v+3) for u,v in shape],(34,26,19,113))
        f.poly(shape,paper)
        f.line(out,'#e3dbc2',2)
    if kind in (0,1):
        edge(11,62,81+kind*34,30,kind==1 and r.random()>.5)
    else:
        for _ in range(4):
            u=r.randint(32,277)
            f.line((x+u,30,x+u+62,28), (129,120,98,65),23)
    if kind==0:
        f.label(x+204,35,'取  餐',36,fg,'bold')
    elif kind==2:
        f.label(x+195,37,'请  排  队',31,fg,'print')
    for k in range(3):
        y=94+k*33
        f.line((x+13,y,x+372,y),'#524c3e',2)
        f.line((x+13,y+2,x+372,y+2),'#aa9e88',2)
    edge(88,176,r.randint(71,290),r.randint(84,313),bool(kind%2))
    if kind==1:
        f.poly([(x+108,98),(x+303,89),(x+307,162),(x+113,173)],'#d8ceaf')
        f.label(x+204,129,'暂停供应',31,ink,'hand')
        f.line((x+128,92,x+176,90),(160,130,76,142),9)
        f.line((x+236,164,x+285,161),(160,130,76,142),9)
    elif kind==3:
        f.line((x+62,90,x+67,153),(173,159,111,172),13)
    for _ in range(22):
        u=r.randint(22,355)
        y=r.randint(13,170)
        f.line((x+u,y,x+u+r.randint(-8,9),y-4),(54,52,40,r.randint(22,63)),2)


def _stalls():
    from furniture import Face
    a={}
    dark='#373f3f'
    ivory='#e8dcc5'
    for key,shops in SERVICES.items():
        # Compose the whole sign in one texture so a single kitchen can span
        # several numbered hatches. Keep the dishes legible across the queue.
        f=Face(2304,190,dark)
        bg,fg={'hc2':('#9ccada','#153645'),'dxc2':('#ebeddf','#274b4b'),'dxc':('#eadbb7','#822e1c'),'hc':('#204769','#f3e6c8'),
               'zcant':('#23564d','#ede8d7'),'night':('#63402f','#eadabc'),
               'noodles':('#63402f','#eadabc'),'hot':('#e3d2b2','#842820'),
               'late':('#284e63','#eadfbe')}['night' if key=='nightwall' else key.removesuffix('side')]
        for j,(num,name) in enumerate(shops):
            x=j*384
            if not num:
                _closed_panel(f,x,j,bg,fg,sum(map(ord,key))*149+j*821)
                continue
            if not j or not shops[j-1][0] or shops[j-1][1]!=name:
                end=j+1
                while end<6 and shops[end][0] and shops[end][1]==name:end+=1
                f.panel((x+2,2,end*384-3,74),bg,4)
                start=j
                f.label((x+end*384)//2,34,' '.join(name),43,fg,'bold')
            f.panel((x+2,78,x+381,187),'#e0d9bd',3)
            f.panel((x+9,83,x+85,181),bg,2)
            # Some disconnected banks show only selected tenants. When
            # the counts skip windows, leave a torn adhesive patch instead
            # of implying these were neighbouring numbers in the building.
            if key in ('hc2side','dxc2'):
                f.poly([(x+12,90),(x+74,85),(x+81,120),(x+64,112),
                        (x+46,118),(x+26,110),(x+12,114)],'#beb6a2')
                f.line((x+18,163,x+78,157),'#857f71',5)
                f.line((x+22,170,x+66,167),'#a59c81',3)
                f.oval((x+45,97,x+51,103),'#615d53')
            else:
                f.label(x+47,117,num,40,fg,'mono')
                f.label(x+47,158,'窗口',18,fg,'regular')
            # Split the dishes across adjacent hatches rather than copying
            # an entire menu six times. The prices have been stripped away.
            dishes=DISHES[name].split()
            for i in range(3):
                item=dishes[(3*(j-start)+i)%len(dishes)]
                food=item.rstrip('0123456789')
                y=98+33*i
                # No fake prices and no row of rectangular strike-throughs.
                f.label(x+231,y,food,25,'#342e23','regular')
                if i<2:f.line((x+101,y+16,x+364,y+16),'#b8a88c',1)
            # The selection identifies stalls, not a full menu. Torn paper
            # and water stains break up the remaining illustrative dish text.
            r=random.Random(928+j*17+sum(map(ord,key)))
            y=93+33*r.randrange(3)
            side=r.choice((-1,1))
            end=x+(374 if side==1 else 92)
            start=x+223+side*r.randint(11,49)
            tail=[(start+r.randint(-8,9)+(k-12)*side//3,y+k-8) for k in range(27)]
            f.poly([(end,y-8),*tail,(end,y+18)],r.choice(('#9c9888','#b8b099','#6f6656')))
            f.line(tail,'#ebe0c8',3)
            for _ in range(14):
                i=r.randrange(93,356)
                b=r.randint(89,171)
                f.line((x+i,b,x+i+r.randrange(3,24),b+r.randint(-1,1)),(54,40,23,63),r.choice((1,2,3)))
            for u in (x+11,x+371):
                f.oval((u-3,7,u+3,13),'#605849')
                f.line((u-2,8,u+1,8),'#c4b99f')
        a['stall_'+key]=f.result((2048,256),5)
    f=Face(1332,357,'#464e4b')
    for x in range(0,1332,65):
        for y in range(0,357,45):
            f.panel((x,y,x+62,y+42),f.rng.choice(('#646961','#696f65','#717469')),2)
    for x in range(0,1332,444):
        # Kitchen pass with a row of steel rice pots, vent hood and squeeze bottles.
        f.fade((x+39,8,x+399,71),'#242c2e','#485452')
        for i in range(50,390,9):f.line((x+i,9,x+i+6,68),'#303432',4)
        f.panel((x+22,66,x+421,89),'#84847b')
        f.panel((x+10,229,x+433,357),'#606765',5)
        for n in range(3):
            u=x+18+n*138
            f.panel((u,240,u+130,347),'#484e49',3,True)
            f.panel((u+38,251,u+92,262),'#737567')
        # Each hatch has its own prep station, visible past the real counter.
        for u in ([x+41] if x==0 else [x+232] if x==444 else [x+41,x+232]):
            f.fade((u,156,u+107,226),'#7c8383','#2e3a39',True)
            f.oval((u-5,147,u+112,164),'#8b8d81','#222b29',3)
            f.oval((u+34,142,u+70,151),'#2e3737')
            f.panel((u-12,173,u+7,181),dark)
            f.panel((u+99,173,u+118,181),dark)
        if x==0:
            # Steam cabinet with a row of tray handles and a dead gauge.
            f.panel((182,100,332,228),'#94968b',4)
            f.panel((191,109,322,217),'#434643',3,True)
            for i in range(4):
                y=113+i*25
                f.panel((195,y,283,y+22),'#7e817d',3)
                f.panel((215,y+5,264,y+12),'#b6b5a5',2)
            f.oval((291,119,314,142),'#b9b199','#272c2a',3)
            f.line((303,131,311,135),'#651b16',2)
            for i in range(3):
                f.oval((296,153+i*19,308,165+i*19),'#703721','#151616',2)
        if x==444:
            # Rinsing sink and the discoloured tea towel on the backsplash.
            f.panel((x+20,213,x+202,227),'#87887b',3)
            f.line((x+41,214,x+41,157,x+87,157,x+87,174),'#353b3c',10)
            f.line((x+39,214,x+39,155,x+86,155,x+86,170),'#a1aaa3',4)
            f.line((x+118,140,x+196,140),'#343a39',7)
            f.poly([(x+127,137),(x+183,137),(x+178,201),(x+159,205),(x+121,198)],'#907052')
            for p in (129,137,157,164,181):
                f.line((x+p,141,x+p-6,196),'#75543b',3)
        # Hooks and utensils vary by kitchen. Dark grease blooms under the hood.
        for i in range(65):
            xx=x+f.rng.randint(20,421)
            f.line((xx,90,xx-1,f.rng.randint(96,128)),(40,27,12,39),f.rng.randint(1,5))
        if x!=444:
            start=x+35 if x==0 else x+155
            f.line((start,105,start+88,105),'#242c2f',6)
            for j in range(3):
                u=start+13+j*29
                y=(134 if x==0 else 158)+j*4
                f.line((u,102,u-2,y),'#aeb4aa',4)
                f.oval((u-11,y-7,u+8,y+9),'#9a9e96','#292e32',2)
                f.oval((u-7,y-5,u+6,y+2),'#535752')
        for n,c in enumerate(('#7d4436','#805423','#8c8473')[:(2,3,1)[x//444]]):
            u=x+348+n*24
            f.panel((u,178,u+20,228),c,2)
            f.panel((u+6,165,u+14,181),c,2)
            f.box((u,192,u+18,215),'#827255')
    a['backkitchen']=f.result((1024,256),7)
    f=Face(1332,138,dark)
    for n in range(9):
        x=n*148
        f.panel((x+2,0,x+146,133),'#7e8684',4)
        f.panel((x+21,21,x+128,113),'#747d7a',2,True)
        for y in range(51,111,9):f.line((x+45,y,x+101,y),'#495555',4)
        f.panel((x+52,15,x+93,29),dark)
        f.screws((x+9,12,x+137,119))
        # Localised streaks below locks and hinges, not a uniform noise layer.
        for j in range((n*7+2)%13):
            u=x+f.rng.choice((19,53,91,130))+f.rng.randint(-7,7)
            y=29+f.rng.randint(0,21)
            f.line((u,y,u+1,y+f.rng.randint(10,67)),(66,40,23,65),f.rng.randint(1,4))
        if n in (1,6):
            f.poly([(x+87,37),(x+126,35),(x+126,70),(x+91,72)],'#cbc7ae')
            f.box((x+99,33,x+115,39),(149,134,104,194))
            for line in (45,51,57,63):
                f.line((x+93,line,x+f.rng.randint(105,122),line-2),'#646352',2)
    a['hatch']=f.result((1024,128),8)
    f=Face(1332,174,'#808985')
    for n in range(15):
        x=n*88
        f.panel((x+7,18,x+86,154),'#bac3b8')
        f.panel((x+12,23,x+81,149),'#4c534a',5,True)
        if n%4==2:continue
        color=('#904526','#a18c59','#536338','#b8a782','#42342a')[n%5]
        for _ in range(122):
            u,v=f.rng.randint(x+19,x+64),f.rng.randint(34,124)
            f.oval((u,v,u+12,v+12),f.rng.choice((color,color,'#705a34','#634e25')), '#695732')
            f.line((u+2,v+4,u+6,v+3),(214,199,148,105),2)
    a['trays']=f.result((1024,128),8)
    return a


def materials():
    from furniture import Face
    f=Face(768,280,'#496470')
    f.panel((3,3,764,276),'#b6c8bd',3)
    for x in (6,387):
        f.panel((x,9,x+373,271),'#327ba0',5)
        f.panel((x+14,26,x+359,242),'#d5e6d8',2)
        f.oval((x+147,56,x+226,134),'#edf0da','#537f86')
        f.oval((x+159,68,x+214,122),'#accabb','#6296a6')
        f.line((x+133,60,x+127,131),'#517473',3)
        f.line((x+241,60,x+246,131),'#517473',3)
        f.label(x+187,178,'一粥一饭' if x==6 else '按需取餐',38,'#244c5a','print')
        f.line((x+68,213,x+307,213),'#698b85',2)
    glass=f.result((512,256),4)
    f=Face(400,80,'#619583')
    f.panel((0,0,399,79),'#86bea5',5)
    for i in (3,74):f.line((0,i,400,i),'#548979',3)
    bench=f.result((256,64),6)
    f=Face(512,192,'#a9b5a7')
    for i in (135,372):
        f.oval((i-92,22,i+92,177),'#d5dacc','#788a84')
        f.oval((i-75,31,i+75,159),'#869794','#a1b3a1')
        f.oval((i-9,95,i+9,114),'#454f51')
        f.panel((i-6,8,i+6,61),'#52626a',2)
    return {'washbasin':f.result((256,128),6),'mealglass':glass,'mintseat':bench,**_station(),**_stalls(),**{'hallpapers'+str(i):_hall_papers(i) for i in range(3)}}


def _hall_papers(variant):
    """An old cork noticeboard, not an additional direction marker."""
    from furniture import Face
    f=Face(552,416,'#645341')
    f.panel((3,3,548,412),'#817c67',5)
    f.panel((16,14,535,399),'#564836',5,True)
    f.screws((11,9,541,406))
    f.label(274,44,('值日安排','失物招领','宿舍公约')[variant],29,'#d9caae','print')
    for i in range(100):
        x=f.rng.randint(24,523)
        y=f.rng.randint(67,385)
        f.oval((x-1,y-1,x+2,y+2),'#241d19')
    for x,y,w,h,col in [(37,89,246,257,'#cec8b0'),(308,74,192,123,'#c2b58c'),(264,236,225,134,'#b9b9a5')]:
        f.box((x+4,y+6,x+w+5,y+h+9),(15,12,9,80))
        f.box((x,y,x+w,y+h),col)
        for u in (x+13,x+w-16):f.oval((u-3,y+5,u+3,y+11),'#892812')
    f.label(156,124,'公 寓 安 全 提 示',22,'#6b3028','print')
    for i,line in enumerate(('最后离寝请关灯断电','请勿在走道堆放杂物','洗衣房用后及时清理','外出记得带校园卡','返校后到值班室登记')):
        f.label(62,166+30*i,line,18,'#454942','regular','lm')
    for i,line in enumerate((('该右室值日了','别忘了倒水'),('捡到钥匙一串','在值班室'),('晚上十一点后','请保持安静'))[variant]):
        f.label(402,111+40*i,line,28,'#4c453a','hand')
    f.label(375,270,('水房检修','借用手电','熄灯以后')[variant],24,'#43312a','chalk')
    f.line((299,294,467,291),'#4c3c32',2)
    f.label(375,320,('暂停供水','用完放回原处','别给敲门的开门')[variant],24,'#73362b','hand')
    return f.result((512,512),6)


def weather(key,im):
    """Reproduce splash marks, rubbed corners, staining and bleached inks."""
    import numpy as np
    from PIL import Image
    from finishes import _fractal
    rng=np.random.default_rng(sum((i+9)*ord(c) for i,c in enumerate(key)))
    w,h=im.size
    paint=np.asarray(im,dtype='float32')
    x,y=np.arange(w,dtype='float32')/w,np.arange(h,dtype='float32')[:,None]/h
    fine=_fractal(rng,w,h,103,69)
    fog=_fractal(rng,w,h,9,9)+.52*_fractal(rng,w,h,31,24)
    # Moisture seeps from overhead fixings, mostly near the frame.
    edge=np.minimum(np.minimum(x,1-x),np.minimum(y,1-y))
    drips=(_fractal(rng,w,h,61,3)+fine*.18+fog*.43)
    stains=np.clip((drips-.31-y*.28)*3,0,.95)
    scuff=np.clip((fog+fine*.52-edge*3-.51)*4,0,1)
    bleach=np.clip(fog+.28,0,1)*.13
    grime=np.exp(-edge*25)*.22+np.exp(-(1-y)*12)*.18+stains*.53
    old=paint*(1-bleach[...,None])+np.array([170,157,129])*bleach[...,None]
    old*=1-grime[...,None]*np.array([.78,.91,1.04])
    old+=np.array([1,.92,.75])*(fog*16+fine*9)[...,None]
    old+=(np.array([143,130,104])-old)*(scuff*.49)[...,None]
    return Image.fromarray(np.clip(old,0,255).astype('uint8'))

