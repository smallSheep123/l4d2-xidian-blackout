"""Indoor sightlines on the first six legs, in sector HU.

The campus museum, auxiliary courts, conference foyer, residential centre,
refectory and auditorium keep their existing routes. The freestanding exhibits,
office fittings, return counter and backstage kit are illustrative staging,
not claims about a specific collection, room number or business.
"""
from math import atan2, degrees

from source import HIDE, collision_brush
from .hall_life import _ITEMS
from .lakeside import _Frame
from .planar import shaped


_EXTRA = {
    'speaker': ('speaker','fairgrounds/front_speaker',0,(16,15,102)),
    'plate': ('plate','fairgrounds/garbage_paper_plate',0,None),
    'meal': ('mealbox','junk/garbage_fastfoodcontainer01a',3,None),
}


class _Room(_Frame):
    def __init__(self,s,x,y,theta=0,z=6):
        super().__init__(s,x,y,theta,z)

    def body(self,l,b,z,r,t,h):
        q=[self.pt(x,y)[:2] for x,y in ((l,b),(r,b),(r,t),(l,t))]
        return shaped(self.s,q,self.z+z,self.z+h)

    def item(self,key,u,v,z=0,turn=0):
        kind,path,dz,solid=_EXTRA[key] if key in _EXTRA else _ITEMS[key]
        root='models/props/' if path.startswith(('cs_office/','de_train/')) else 'models/props_'
        x,y,h=self.pt(u,v,z)
        yaw=(degrees(atan2(self.v,self.u))+turn)%360
        self.s.prop(kind,root+path+'.mdl',x,y,h+dz,yaw)
        if z==0 and solid:
            a,b,ht=solid
            _Room(self.s,x,y,yaw,h).body(-b,-a,0,b,a,ht)

    def items(self,*rows):
        for row in rows:self.item(*row)

    def glow(self,x,y,z,r=145,rgb=(88,69,45)):
        self.s.pools.append((*self.pt(x,y,z),rgb,r))

    def drum(self,x,y,z,levels,n=8):
        self.lathe(x,y,z,levels,n,vertical=True)


def _hide_body(o):
    # Keep the already-tested physical outer extent. The replacement planks
    # and frames are built inside the same bounds and use their own faces.
    assert collision_brush(o)
    o.mats=[HIDE]*6
    o.structural=True
    o.group='hall_layout'


def _filing(s,group):
    """Replace book elevations on the long cases with real two-sided shelves."""
    double=group=='admin'
    for o in list(s.boxes):
        if o.group!=group or o.owner or not any(m.startswith('xdu/books') for m in o.mats):
            continue
        l,b,z,r,t,h=o.b
        if z!=6 or t-b!=36 or r-l<140:continue
        _hide_body(o)
        x,y,a,H=(l+r)/2,(b+t)/2,(r-l)/2,h-z
        f=_Room(s,x,y)
        f.box(-a,-18,0,-a+3,18,H,'wr_oak')
        f.box(a-3,-18,0,a,18,H,'wr_oak')
        f.box(-a+3,-1 if double else 14,0,a-3,1 if double else 18,H,'wood')
        for front in ((0,180) if double else (0,)):
            f=_Room(s,x,y,front)
            back=-1 if double else 14
            f.box(-2,-18,0,2,back,H,'wr_oak')
            for side in (-1,1):
                L,R=(-a+3,-2) if side<0 else (2,a-3)
                for level in (4,23,42,61,80,H):
                    f.box(L,-18,level-2,R,back,level,'wood','birch')
                f.box(L,-16,0,R,back,2,'iron')
                # One row of flat folios, upright files in the others.
                j=int(x+2*y+side*7+front//60)
                for row,Z in enumerate((4,23,42,61,80)):
                    if (j+row)%5==0:
                        f.box(L+1,-17,Z,R-1,-11,Z+15,'ms_olive' if double else 'wr_oak')
                        c=(L+R)/2
                        f.box(c-6,-18,Z+7,c+6,-17,Z+9,'wr_zinc')
                        continue
                    if (j+row)%3:
                        f.item('books' if (j+row)%2 else 'book',L+15,-5,Z)
                    if (j+row)%4:
                        f.item('book' if (j+row)%2 else 'books',R-16,-4,Z)
                    if not double:
                        c=(L+R)/2
                        for k in range((j+row)%4+1):
                            u=c-7+k*3.4
                            f.box(u,-17+k%2,Z,u+3,0,Z+11+(k+j+row)%5,
                                  ('sage','ws_actred','wr_oak','ms_olive')[(j+k)%4],'paper')


def _history(s):
    _filing(s,'admin')
    # The second, short records rack has real slats but its chunks of books
    # were miniature copies of the full bookcase painting.
    f=_Room(s,0,0)
    for o in list(s.boxes):
        l,b,z,r,t,h=o.b
        if o.b==(-1045,-940,6,-913,-918,90) and all(m==HIDE for m in o.mats):
            # One envelope belongs to this shelf and its new contents.
            o.group='hall_layout'
        if (o.group=='admin' and -1042<=l<-915 and b==-938 and z in (14,36,58)
                and o.mats[0].startswith('xdu/books') and not collision_brush(o)):
            f.item('books' if z==36 else 'book',l+16,-933,z-6,180)
            s.boxes.remove(o)

    # Opposite the history entrance, in the bay under the existing spot.
    # Telegraph key and wound induction coils on an ebonite bench. The older
    # receiver case and the timeline on the back wall remain untouched.
    f=_Room(s,-847,3547,-90)
    f.box(-88,-29,0,88,29,6,'iron')
    f.box(-91,-32,6,91,32,39,'wr_oak')
    f.box(-94,-35,39,94,35,43,'wood','birch')
    f.box(-90,-31,43,90,31,45,'rb_gasket')
    for x in (-80,0,80):
        f.box(x-1,32,6,x+1,33,39,'nic_bronze')
    f.box(-70,-23,45,6,14,50,'wr_oak')
    for x in (-52,-13):
        f.drum(x,-6,50,[(0,13,'iron'),(3,13,'iron'),(4,10,'nic_bronze'),
                        (21,10,'nic_bronze'),(22,13,'iron'),(25,13,'iron')],10)
        for dz in (6,10,14,18):
            f.drum(x,-6,50+dz,[(0,10.8,'wood'),(1.2,10.8,'wood')],10)
        f.drum(x,-6,75,[(0,4,'silver'),(6,4,'wc_metal')])
    f.box(-57,-10,81,-8,-2,84,'iron')
    f.box(20,-19,45,74,20,49,'wood')
    for x,h in ((26,11),(42,15),(63,5)):
        f.drum(x,3,49,[(0,3,'silver'),(h,3,'nic_bronze')])
    f.bar((25,3,60),(67,3,70),2.4,'silver',6)
    f.drum(67,3,69,[(0,4,'iron'),(4,7,'iron'),(7,7,'rb_gasket')])
    for x in (-79,13,80):
        f.drum(x,-21,45,[(0,4,'wood'),(5,4,'nic_bronze'),(7,2,'silver')])
    for a,b in zip([(-79,-21,51),(-74,-25,49),(-27,-27,47),(5,-26,47)],
                   [(-74,-25,49),(-27,-27,47),(5,-26,47),(13,-21,51)]):
        f.bar(a,b,1.2,'ws_actred',5)
    f.box(-60,17,45,-20,29,46,'paper')
    f.box(25,22,45,51,30,46,'paper')
    for x in (-90,90):
        for y in (-31,31):f.bar((x,y,43),(x,y,100),1.7,'wc_metal')
        f.box(x-1.5,-32,99,x+1.5,32,102,'iron')
    for y in (-31,31):f.box(-89,y-1,99,89,y+1,102,'iron')
    f.box(-79,-23,97,79,-18,100,'tube')
    f.body(-91,-32,0,91,32,101)
    f.glow(0,8,93,164)

    # Open lattice mast under the stair-lobby ceiling. The island is off
    # the stair landing and the central path to the document-gallery doors.
    f=_Room(s,-829,965,-90,310)
    f.box(-63,-32,0,63,32,5,'iron')
    f.box(-66,-34,5,66,34,35,'oa_walnut')
    f.box(-68,-35,35,68,35,39,'wr_zinc','wc_sill')
    f.body(-66,-34,0,66,34,39)
    for x in (-34,34):
        f.drum(x,-7,39,[(0,19,'wc_flat'),(4,19,'wc_flat')])
        for i in range(3):
            a,b=13-i*3,10-i*3
            z=43+19*i
            for u in (-1,1):
                for v in (-1,1):
                    f.bar((x+u*a,-7+v*a,z),(x+u*b,-7+v*b,z+19),1.6,'wc_metal')
                f.bar((x+u*a,-7+a,z),(x-u*b,-7+b,z+19),1.25,'wr_zinc')
                f.bar((x+u*a,-7+u*a,z),(x+u*b,-7-u*b,z+19),1.25,'iron')
        f.box(x-10,-12,100,x+10,-2,103,'iron')
        f.bar((x,-7,103),(x,-7,118),1.6,'wc_metal')
    f.bar((-34,-7,113),(34,-7,113),1.3,'silver')
    f.box(-22,15,39,22,26,40,'paper')
    f.glow(1,28,111,149)


def _instrument(f,k,w,h,d):
    """Controls register to the instrument faces painted by annex.py."""
    for x in (-w/2,w/2-1.6):
        f.box(x,-2,0,x+1.6,0,h,'wc_metal')
    for z in (0,h-1.6):
        f.box(-w/2+1.6,-2,z,w/2-1.6,0,z+1.6,'wr_zinc')
    def dial(i,j,r):
        x=(i/256-.5)*w
        z=(1-j/128)*h
        f.lathe(x,-4.5,z,[(0,r*.86,'rb_gasket'),(3,r,'iron'),(4.5,r,'silver')],7)
    if k==0:
        for i in (139,177,219):dial(i,92,3.7*w/96)
        for i in range(15,112,12):
            u=(i/256-.5)*w
            f.box(u-1,-1.6,h*.16,u+1,0,h*.89,'nic_bronze')
    elif k==1:
        for i in (168,217):
            for j in (26,62,98):dial(i,j,3.1*w/96)
        # Keep the recessed CRT visible through the open lip.
        x=(77/256-.5)*w
        r=min(w*.24,h*.47)
        f.lathe(x,-3,h*.49,[(0,r,'rb_gasket'),(3,r,'iron')],14,ends=False)
        f.lathe(x,-3,h*.49,[(0,r-1.6,'iron'),(0,r,'wc_metal')],14,ends=False)
    else:
        for i in (168,199,231):
            for j in (26,63,99):dial(i,j,2.9)
    for x in (-w*.25,w*.25-2):
        f.box(x,d*.4,h,x+2,d*.48,h+5,'iron')
    f.box(-w*.25,d*.4,h+5,w*.25,d*.48,h+7,'wc_metal')


def _aux(s):
    _instrument(_Room(s,1264,-1465,0,47),0,96,42,30)
    _instrument(_Room(s,1875,-1465,0,47),1,96,42,30)
    _instrument(_Room(s,1214,-1649,90,52),0,48,36,28)
    _instrument(_Room(s,1922,-1649,-90,52),1,48,36,28)
    _instrument(_Room(s,1790,-1737,180,247),4,96,42,29)
    # Both 708 x 310 decks are badminton courts, not empty exhibition
    # floors. Keep their clear play surface. The south end has room for a
    # slim umpire's chair outside the lines, between two exit channels.
    for x in (1136,2000):
        f=_Room(s,x,-1126,0,8)
        f.body(-2,-139,0,2,139,67)
        f.box(-1,-139,64,1,139,67,'wc_sill')
        for y in (-139,139):
            f.box(-7,y-5,0,7,y+5,4,'wc_metal')
            f.drum(0,y,67,[(0,3,'iron'),(2,3,'wc_metal')],6)
    f=_Room(s,1136,-1322)
    f.body(-15,-17,0,15,18,77)
    for i in (-1,1):
        x=13*i
        f.bar((x,-16,1),(x,-10,59),2.2,'wc_metal')
        f.bar((x,19,1),(x,9,59),2.2,'wc_metal')
        f.bar((x,-13,32),(x,14,32),1.6,'silver')
        f.bar((x,-10,59),(x,-12,83),1.9,'iron')
        f.bar((x,-10,75),(x,12,75),1.9,'iron')
        f.bar((x,12,75),(x,10,59),1.9,'iron')
    for i in range(4):
        y,z=17-i*2,11+i*12
        f.bar((-13,y,z),(13,y,z),2,'wr_zinc')
    f.box(-14,-11,57,14,12,61,'sage')
    f.box(-14,-14,67,14,-11,82,'sage')
    f.items(('bag',-70,4,0,102),('case',73,3,0,86))
    for x in (-42,35,43):
        f.drum(x,6,0,[(0,3.2,'iron'),(2,3.2,'wc_metal'),(29,3.2,'paper'),
                        (31,3.4,'ms_olive')])


def _network_case(s,x,y):
    """Patch bay and slide-out equipment under the existing cabinet cap."""
    f=_Room(s,x,y)
    for o in s.boxes:
        if o.b==(x-52,y-29,54,x+52,y+29,110):
            _hide_body(o)
    f.box(-52,-6,48,52,6,104,'iron')
    for x0 in (-51,0,51):f.box(x0-1,-29,48,x0+1,29,104,'wc_metal')
    for yaw in (0,180):
        f=_Room(s,x,y,yaw)
        for i in range(4):
            z=51+13*i
            for j in (-1,1):
                l=j*25-22
                w=20 if (i+j)%3 else 14
                f.box(l,6,z,l+44,w,z+9,'iron' if i%2 else 'wr_zinc')
                f.box(l+1,w,z+1,l+43,w+1,z+8,'rb_gasket')
                for k in range(4):
                    u=l+3+k*8
                    f.box(u,w+1,z+3,u+5,w+2,z+6,'wc_metal')
                f.box(l+37,w+1,z+3,l+40,w+2,z+6,'ws_actred' if i==0 else 'ms_olive')
        for j in range(3):
            a,d=21+j*4,68+j*13
            path=((-20,21,d),(-20,a+2,d),(-10,a+2,d-4),(8,a+2,d-4),
                  (21,a+2,d-11),(21,21,d-13))
            for p,q in zip(path,path[1:]):f.bar(p,q,.82,'sage' if j==1 else 'bike_rubber')


def _seat_banks(s):
    # The twelve banks used vertical alpha cutouts for both chair backs and
    # table supports. Preserve the original full row hulls, desktop and books.
    for o in list(s.boxes):
        l,b,z,r,t,h=o.b
        if not (o.group=='hall' and l in (-4946,-4560) and 6497<=b<=6810 and r-l==276):continue
        if z==6 and t-b==44 and h==38 and all(m==HIDE for m in o.mats):
            # The row hull now belongs to the folding seats and desk, which
            # share it. Move the old desktop books with the row as well.
            o.group='hall_layout'
            for p in s.props:
                x,y,a=p['origin']
                if p['_group']=='hall' and p['kind']=='books' and l<x<r and b<y<t and a==36:
                    p['_group']='hall_layout'
            continue
        if any(m.startswith(('xdu/scare_cush_','xdu/scare_panel_')) for m in o.mats):
            s.boxes.remove(o)
        if 'xdu/deskoak' in o.mats:o.full=True
        if 'xdu/scare_bank_blue12' not in o.mats:continue
        s.boxes.remove(o)
        f=_Room(s,l,b)
        for k in range(12):
            s.prop('chair','models/props_interiors/foldingchair.mdl',l+11.5+23*k,b+13,6,90)
        f.box(2,39,16,274,42,27,'wood')
        for u in (4,94,182,272):
            f.box(u-1.5,29,0,u+1.5,38,27,'wc_metal')
            f.box(u-2,24,0,u+2,42,2,'iron')
            f.box(u-2,25,25,u+2,41,27,'wr_zinc')


def _foyer(s):
    _seat_banks(s)
    for x in (-6217,-5993):_network_case(s,x,6127)
    # Return along the sheltered eastern passage: retain the foot of the
    # stairs and the central sightline. Register on one side in front of a
    # louvred folding backdrop; travel cases stay with the equipment.
    f=_Room(s,-3256,6146,0,5)
    _station(f)
    _divider(_Room(s,-3256,5998,0,5),145,119)
    f.items(('trestle',146,-8,0,90),('papers',121,-10,30,24),
            ('archive',165,-4,30,-10),('chair',134,-47,0,103),
            ('chair',172,-51,0,78),('box',-144,-40,0,13),
            ('box',-111,-48,0,-11),('box',-144,-40,19,4),
            ('bag',34,-56,0,-14),('case',78,-70,0,86))
    # Framing follows the two existing lines of ceiling fittings and four
    # full-height bronze piers. Nothing hangs below 166 HU.
    f=_Room(s,-3176,6352,0,5)
    for u in (-430,-182,168,460):
        f.box(u-13,-334,178,u+13,334,201,'so_pier')
        f.box(u-15,-335,175,u+15,335,178,'nic_bronze')
        f.box(u-4,-266,173,u+4,266,175,'wc_metal')
    for v in (-363,363):
        f.box(-405,v-14,178,435,v+14,201,'so_pier')
        f.box(-405,v-14,175,435,v+14,178,'nic_bronze')
    for u in (-430,460):
        for v in (-363,363):
            f.box(u-30,v-30,166,u+30,v+30,174,'nic_bronze')
            f.box(u-31,v-31,174,u+31,v+31,178,'wc_metal')
    f=_Room(s,-3171,6710,0,5)
    f.items(('flight',-79,0,0,-88),('flight32',-22,-17,0,3),('flight',49,6,0,92),
            ('wedge',61,6,35,-108),('papers',-22,-17,32,-9),('cart',118,-21,0,77))
    # South lounge: open side facing the cross-hall, a screen behind the
    # seating, and a desk in the return bay. Keep the southwest passage.
    f=_table(s,-4615,5895)
    f.items(('papers',-36,-10,28,52),('mug',19,16,28,237),
            ('bag',-93,-17,0,12),('easy',133,55,0,-149),
            ('easy',54,105,0,-110),('easy',-44,107,0,-77),('easy',-131,49,0,-40))
    _divider(_Room(s,-4867,5959,90),131,116)
    _divider(_Room(s,-4363,5869,90),97,105)
    f=_Room(s,-5042,6105)
    f.items(('desk',0,0,0,-90),('monitor',11,7,32,-90),('keyboard',11,-10,32,-90),
            ('phone',-32,1,32,93),('office',14,-47,0,76),('archive',42,1,32,0),
            ('locker',-108,46,0,0),('file',-108,1),('file',-108,-24),('drinks',-108,-81),
            ('jug',-93,-102),('bin',-106,-131),('tall',93,28))
    f=_Room(s,-4215,6000)
    f.items(('trestle',0,0,0,0),('coffee',-3,27,30),('mug',9,-3,30,-16),
            ('mug',5,-12,30,22),('mug',-7,-19,30,128),('jug',-5,-32,30),
            ('cart',16,78,0,-3),('box',-9,-72,0,19),('tall',33,-177))
    # The demonstration room has the two central cabinets and formerly no
    # place to operate them. A cable test bench stays inside the south bay.
    f=_Room(s,-6358,5841)
    f.items(('desk',0,0,0,90),('monitor',22,-5,32,90),('keyboard',22,12,32,90),
            ('lamp',-36,-5,32),('office',10,50,0,-119),('trestle',103,0,0,90),
            ('archive',127,0,30,-2),('papers',88,2,30,12),('chair',110,44,0,-95),
            ('locker',-134,-38,0,90),('flight',-266,156,0,14),('flight32',-263,212))
    f.glow(-36,0,52,129)
    f=_Room(s,-5740,5874)
    f.items(('trestle',0,0,0,90),('papers',18,4,30,157),('chair',-9,38,0,-74),
            ('box',102,-4,0,15),('box',129,1,0,-6),('crate',133,31,0,12))
    _divider(_Room(s,-5678,6068,90),98,100)


def _table(s,x,y):
    # The former 154 x 62 birch cubes also served as the collision shape.
    for o in list(s.boxes):
        if o.b==(x-77,y-31,6,x+77,y+31,34) and 'xdu/birch' in o.mats:
            _hide_body(o)
        if (o.mats[0]=='xdu/paper' and o.b[2]==34 and abs(o.b[0]-x)<60
                and abs(o.b[1]-y)<23 and not collision_brush(o)):
            s.boxes.remove(o)
    f=_Room(s,x,y)
    for i in (-68,68):
        for j in (-22,22):f.box(i-3,j-3,0,i+3,j+3,25,'wr_oak')
        f.box(i-3,-22,5,i+3,22,10,'wr_oak')
    f.box(-71,-22,10,71,22,12,'wood')
    f.box(-77,-31,25,77,31,28,'wr_oak','birch')
    for y in (-26,23):f.box(-68,y,21,68,y+3,25,'wood')
    return f


def _divider(f,width,top):
    """Standing wood screen, lower closed rail and open sightlines above."""
    f.box(-width,-7,0,width,7,7,'iron')
    f.box(-width,-5,7,width,5,35,'wr_oak')
    f.box(-width,-6,35,width,6,38,'birch')
    for x in range(-width,width,10):
        f.box(x,-5,38,x+4,5,top-4,'wood')
    f.box(-width,-6,top-4,width,6,top,'wr_oak')
    f.body(-width,-5,0,width,5,top)


def _chess(f):
    # An abandoned Xiangqi endgame. Nine files, ten ranks, river, palaces.
    f.box(-24,-26,28,24,26,29.6,'wood','birch')
    for i in range(10):
        v=-22.5+5*i
        f.box(-20.25,v-.23,29.6,20.25,v+.23,29.9,'wr_oak')
    for i in range(9):
        x=-20+5*i
        for a,b in ([(-22.5,22.5)] if i in (0,8) else [(-22.5,-2.5),(2.5,22.5)]):
            f.box(x-.23,a,29.6,x+.23,b,29.83,'wr_oak')
    for i in (-1,1):
        for x in (-5,5):f.bar((x,12.5*i,29.8),(-x,22.5*i,29.8),.34,'wr_oak')
    for index,(u,v) in enumerate(((0,1),(1,0),(-4,3),(-3,6),(2,5),(0,6),(0,9),
                                  (1,8),(4,5),(-3,4),(3,5),(1,7),(6,3),(-6,7))):
        m='ws_actred' if index<6 else 'iron'
        f.drum(5*u,5*v-22.5,29.92,[(0,2,'wood'),(1.2,2,'birch'),(1.55,1.55,m)],8)
    f.items(('mug',-58,5,28,13),('mug',47,-16,28,206))


def _station(f):
    # Desktop faces the clerk. The public side is the +V return-counter edge.
    f.box(-79,-19,0,79,19,5,'iron')
    f.box(-82,-21,5,82,22,36,'wr_oak')
    f.box(-85,-23,36,85,24,39,'birch','wc_sill')
    f.box(-85,21,39,85,24,47,'wr_oak')
    f.box(-87,16,47,87,28,50,'birch')
    for x in (-67,-34,0,34,67):
        f.box(x-1,22,5,x+1,23,36,'nic_bronze')
    f.body(-82,-21,0,82,22,49)
    f.items(('monitor',-34,5,39,-90),('keyboard',-34,-12,39,-90),
            ('papers',17,-3,39,14),('mug',53,5,39,120),('office',-27,-54,0,82))


def _community(s):
    from .classroom_depth import _open
    _filing(s,'community')
    # Reuse the one dispenser near the east entrance. Replace the other
    # two identical machines with appropriate furniture for their rooms.
    for o in list(s.boxes):
        if o.b in ((-8562,3706,6,-8498,3760,117),(-7054,4080,6,-6990,4134,117)):
            if 'xdu/vending' in o.mats:s.boxes.remove(o)
    # South-east residents' reception. Leave the mission point at (-7298,
    # 3663), entrance and the entire east-west run clear.
    f=_table(s,-7298,3593)
    f.items(('papers',28,12,28,162),('mug',51,-7,28,-37),('archive',-43,-4,28,91))
    _station(_Room(s,-7467,3695,-90))
    _divider(_Room(s,-7586,3680,90),92,120)
    f=_Room(s,-7094,3516)
    f.items(('locker',0,-43,0,90),('file',49,-43,0,90),
            ('tall',67,12),('box',-8,-6,0,-12),('box',20,1,0,4))
    # North-east community office. The return is parallel to the original
    # wall. The opening around either end remains a through-route.
    f=_table(s,-7298,4247)
    f.items(('phone',-50,-9,28,117),('mug',49,17,28,32),('papers',24,2,28,-12))
    _open(_Room(s,-7294,4255,11,34),'ms_olive')
    f=_Room(s,-7424,4123)
    f.items(('desk',0,0,0,-90),('office',-12,-45,0,68),('printer',25,0,32,90),
            ('phone',-31,-6,32,125),('tall',-107,-14),('cart',407,-22,0,146))
    f=_Room(s,-7041,4294)
    f.items(('file',0,-78,0,180),('locker',0,-33,0,180),('desk',0,60,0,180),
            ('office',-52,51,0,19),('monitor',5,72,32,180),('mug',0,40,32,-26))
    _divider(_Room(s,-7478,4292,90),78,100)
    # Tea and chess room, with a low sideboard for flasks and cups.
    _chess(_table(s,-8254,3593))
    f=_Room(s,-8511,3634,-90)
    f.box(-80,-17,0,80,17,8,'iron')
    f.box(-82,-19,8,82,19,40,'wr_oak')
    f.box(-84,-21,40,84,21,43,'wc_sill')
    for x in (-60,-20,20,60):
        f.box(x-19,19,9,x+19,21,39,'wood')
        f.box(x+9,21,23,x+12,23,34,'silver')
    f.body(-82,-19,0,82,19,43)
    f.items(('coffee',25,-4,43,90),('mug',48,6,43,19),('mug',57,2,43,258),
            ('jug',-42,-4,43,16),('drinks',-112,-4,0,90))
    f=_Room(s,-8254,3593)
    f.items(('easy',108,74,0,-116),('easy',-84,72,0,-63),('chair',31,63,0,-103),
            ('bag',-147,55,0,-41),('tall',227,-82),('lobby',219,18,0,180),
            ('lobby',219,62,0,180),('lobby',219,106,0,180))
    # Reading tables. Lamps, not a duplicate open book on every desk.
    f=_Room(s,0,0)
    f.items(('lamp',-8332,4125,30,205),('lamp',-8136,4226,30,46),
            ('papers',-8121,4117,30,11),('mug',-8356,4110,30,-56),
            ('bag',-8433,4107,0,146),('cart',-8493,4280,0,43),
            ('bookshelf',-7971,4204,0,180),('bookshelf',-7971,4270,0,180),
            ('tall',-7975,4091),('box',-8519,4124,0,9))
    for j in range(2):
        for i,z in enumerate((6.7,23.8,40.5,57.1,73.7)):
            for k in (-1,1):
                if (i+j*2+k)%5:f.item('books' if (i+j)%2 else 'book',-7964,4204+66*j+15*k,z,-90)
    _open(_Room(s,-8353,4216,-12,36),'sage')
    f.glow(-8332,4125,54,108)
    # Frame the centre crossing overhead; the exit and mission signage
    # retain 116 HU of clear headroom, including the transverse aisle.
    for x in (-7776,-7464,-8092):
        f=_Room(s,x,3920)
        for y in (-78,78):f.box(-108,y-4,119,108,y+4,132,'wr_oak')
        for u in range(-100,101,20):
            f.box(u-3,-83,115,u+3,83,119,'wood')
        if x==-7776:
            f.box(-83,-7,119,83,7,132,'iron')
            f.box(-106,-4,113,106,4,115,'tube')
            f.glow(0,0,111,235)


def _bench(f,n):
    # Pale continuous metal-backed composite bench, not detached chairs.
    for x in (-36,36):
        f.box(x-3,-49,0,x+3,49,4,'wc_metal')
        f.box(x-3,-8,4,x+3,8,29,'iron')
        for y in (-42,42):
            f.box(x-3,y-3,4,x+3,y+3,16,'silver')
    for y in (-42,42):
        f.box(-51,y-9,16,51,y+9,20,'sage','mintseat')
    f.box(-50,-4,24,50,4,29,'iron')
    f.box(-53,-24,29,53,24,33,'wr_zinc','sage' if n%4 else 'paper')
    f.body(-51,-51,0,51,51,31)
    if n%7 in (0,4):
        f.items(('plate',-27,-6,33),('meal',-13,-9,33,15),('mug',17,11,33,167))
    elif n%7 in (1,6):
        f.items(('meal',28,7,33,-19),('plate',14,11,33,137))
    elif n%7==3:
        f.item('papers',-25,4,33,-19)


def _trayline(f):
    # Scrape shelf with inset bin openings, used trays and two pan stacks.
    f.box(-102,-21,0,102,21,7,'iron')
    f.box(-106,-24,7,106,24,37,'wc_metal')
    f.box(-108,-25,37,108,25,40,'silver')
    f.box(-108,-26,40,108,-22,49,'wr_zinc')
    for x in (-103,-35,35,103):
        f.box(x-2,-24,49,x+2,-20,86,'wc_metal')
    for z in (63,84):
        f.box(-106,-20,z,106,-1,z+2,'wr_zinc')
        f.box(-106,-2,z+2,106,0,z+3,'silver')
    for i,x in enumerate((-68,0,68)):
        f.box(x-31,24,8,x+31,25,36,'wr_zinc')
        f.box(x-9,25,29,x+9,27,32,'iron')
        if i<2:
            f.drum(x,0,40,[(0,15,'iron'),(.8,15,'iron'),(.8,13,'wr_zinc'),
                            (.5,12,'silver')],12)
        for j in range(i+1):
            z=65+2*j
            f.box(x-23,-19,z,x+2,-2,z+1,'wc_metal')
            f.box(x-24,-20,z+1,x+3,-1,z+2,'silver')
    f.body(-106,-24,0,106,24,40)
    f.body(-106,-24,40,106,-1,87)
    for x in (51,81):
        for i in range(5 if x==51 else 3):
            f.drum(x,1,40+i*1.9,[(0,8,'iron'),(1.9,11,'wc_sill')],10)
    f.items(('meal',29,16,40,32),('plate',-42,17,40,111),('plate',-83,-10,67))
    f.items(('bin',140,1),('bucket',-149,-7,0,-32))


def _food(s):
    # Ground floor of the north dining wing. Leave the clear central aisle
    # from the serving windows and the transverse route to the real stairs.
    n=0
    for k,y in enumerate((5700,5910,6120)):
        for x in (603,818,1033,1248,1948,2158,2368):
            if (k==0 and x>=1948) or (k==2 and x==2368):continue
            _bench(_Room(s,x,y),n)
            n+=1
    for x in (1086,2290):
        for y in (4712,4900):
            _bench(_Room(s,x,y),n)
            n+=1
    for x in (1350,2026):
        f=_Room(s,x,6015)
        f.box(-18,-18,0,18,18,13,'wc_metal')
        f.box(-15,-15,13,15,15,159,'lv_limestone')
        f.box(-17,-17,60,17,17,65,'sage')
        f.box(-28,-28,159,28,28,178,'wc_flat')
        f.body(-15,-15,0,15,15,159)
    for x in (695,1111,2077):
        for y in (5691,5911,6131):
            f=_Room(s,x,y)
            for u in (-62,62):
                f.bar((u,0,156),(u,0,178),1.4,'wr_zinc')
            f.box(-76,-8,153,76,8,157,'iron')
            f.box(-73,-6,151,73,6,153,'wc_metal' if (x,y)==(695,5911) else 'tube')
            if x!=695 or y==6131:f.glow(0,0,128,301,(64,73,65))
    _trayline(_Room(s,2069,5699))
    f=_Room(s,2384,5704)
    f.items(('cart',-91,27,0,25),('crate',7,-16,0,15),('bucket',-38,-8,0,75),
            ('box',0,25,0,-11),('box',34,25,0,8),('box',0,25,19,15))
    f=_Room(s,1408,5771,90)
    _divider(f,81,83)
    # A kettle and cup station against the west service edge.
    f=_Room(s,537,6212)
    f.box(-56,-18,0,56,18,44,'wc_metal','wr_zinc',solid=True)
    for x in (-35,7):
        f.drum(x,0,44,[(0,12,'iron'),(4,12,'iron'),(5,13,'silver'),(43,13,'wr_zinc'),
                        (45,14,'wc_metal'),(47,14,'silver'),(48,3,'iron'),(51,3,'iron')],10)
        f.bar((x,12,57),(x,19,57),1.9,'iron')
        f.bar((x,19,57),(x,19,54),1.9,'wc_metal')
        f.box(x-2,17,58,x+2,21,62,'ws_actred')
    f.items(('mug',41,3,44,68),('cart',115,-4),('bin',139,23))
    # In the dorm, bags and a pair of student-run sorting shelves occupy
    # the same side as the continuous wall. No objects near the switch.
    f=_Room(s,5219,881,90)
    for x in (-100,0,100):f.box(x-2,0,0,x+2,27,80,'wc_metal')
    for z in (7,31,55,79):f.box(-102,0,z,102,28,z+2,'wr_zinc')
    f.body(-102,0,0,102,27,81)
    f.items(('box',-69,14,9,-3),('box',-40,14,9,1),('bag',51,14,9,-78),
            ('crate',-60,14,33,90),('smallbox',-17,14,33,-10),('box',26,14,33),
            ('box',55,14,33),('box',-82,14,57),('box',-49,14,57),
            ('archive',18,13,57,9),('archive',51,13,57,1),('papers',-34,11,81,13))
    f=_Room(s,4975,1350,-90)
    f.items(('bench',1,9,0,90),('case',-92,14),('bag',85,15,0,-78),('shoe',4,28),
            ('shoe',14,31,0,-21))


def _console(s):
    """Sound desk in the actual balcony gap, facing the performance area."""
    f=_Room(s,-5304,781,0,156)
    for x in (-79,79):
        f.box(x-4,-31,0,x+4,31,4,'iron')
        f.box(x-4,-29,4,x+4,29,34,'wr_oak')
    f.box(-79,23,9,79,27,34,'wood')
    f.box(-85,-31,34,85,31,38,'wood','rb_gasket')
    f.box(-82,-29,38,19,28,43,'iron','wc_metal')
    f.box(-82,17,43,19,28,51,'rb_gasket')
    for x in (-82,19):f.box(x-2,-29,38,x+2,29,51,'wr_oak')
    for i in range(12):
        x=-76+8*i
        z=-20+(11*i)%14
        f.box(x-1,-24,43,x+1,0,43.7,'iron')
        f.box(x-2.5,z,43,x+2.5,z+3.3,45,'ws_actred' if i in (0,6,11) else 'wc_sill')
        for y in (5,12):
            f.drum(x,y,43,[(0,1.8,'iron'),(3,1.8,'iron')],5)
        f.box(x-1.9,16,45,x+1.9,17,49,'ms_olive' if i%4 else 'ws_actred')
    f.body(-84,-30,0,84,30,44)
    f.items(('monitor',50,15,38,-90),('keyboard',50,0,38,-90),
            ('papers',54,-17,38,-13),('office',-19,-66,0,93),('flight32',111,8,0,-8))
    for i in range(3):
        x=-66+i*16
        pts=((x,27,46),(x,35,46),(x+4,38,33),(x+9,39,8),(x+13,36,1),
             (x+20,25,1),(x+55,15,1))
        for a,b in zip(pts,pts[1:]):f.bar(a,b,1.12,'bike_rubber' if i else 'ws_actred')
    f.glow(-14,18,63,125,(40,51,52))


def _velvet(f,w,h):
    # Faceted curtain pleats. Anchor top and bottom to a recessed backed
    # surface. The returns are visible from the wings as well as the aisle.
    U,V=-w,0
    for i in range(1,17):
        u=-w+2*w*i/16
        v=(8 if i%2 else 2) if i<16 else 0
        f.s.facet([f.pt(U,V,0),f.pt(u,v,0),f.pt(u,v,h),f.pt(U,V,h)],
                  'ws_drape' if i%2 else 'ws_actred')
        U,V=u,v
    f.box(-w,-1,h-6,w,10,h,'wr_oak')
    f.box(-w,0,h-9,w,9,h-6,'nic_bronze')


def _auditorium(s):
    _console(s)
    # Equipment in the wings. The first landing, emergency exit southwest,
    # approach to the backstage door and both rescue-door sweeps stay open.
    f=_Room(s,-4254,1629)
    f.items(('flight',-81,9,0,-88),('flight32',-138,-5,0,7),
            ('papers',-143,-7,32,18),('wedge',-83,11,35,-82),
            ('bag',-155,52,0,11))
    f=_Room(s,-5847,1851)
    f.items(('flight',-8,13,0,-70),('speaker',65,29,0,-43),
            ('flight32',-85,24,0,19),('box',-68,-27,0,175),('crate',-29,-52,0,67))
    # Short rail of stage drapes and the spare wardrobe under it. Behind
    # the back door rather than the cross-aisle from stage to exit.
    f=_Room(s,-5854,2310,180)
    f.box(-104,-11,0,104,0,108,'wr_oak')
    _velvet(f,104,108)
    f.body(-104,-11,0,104,4,108)
    f.items(('bench',0,53,0,90),('box',-132,29,0,7),('case',83,51,0,21),
            ('bag',94,81,0,101),('shoe',-22,79,0,123),('shoe',-7,78,0,174))
    # Set the original plain monitor desk on real legs and give the
    # stage manager's screens a physical keyboard, an operator and leads.
    for o in list(s.boxes):
        if o.b==(-4359,1957,6,-4307,2280,44):_hide_body(o)
    f=_Room(s,-4333,1957,-90)
    f.box(-323,-26,34,0,26,38,'wr_oak','wood')
    f.box(-321,-24,9,-2,-19,34,'wood')
    for u in (-316,-252,-137,-7):
        f.box(u-3,-22,0,u+3,22,34,'wc_metal')
    for j,u in enumerate((-43,-139,-235)):
        f.item('keyboard',u,17,38,90)
        f.box(u-2,-19,38,u+2,-3,39,'iron')
        if j<2:f.item('mouse',u+21,18,38,90)
    f.items(('office',-252,81,0,-103),('papers',-291,9,38,23),('mug',-272,4,38,196))
    f=_Room(s,-3987,2269,-90)
    f.items(('locker',0,0,0,-90),('file',45,0,0,-90),('box',87,-1,0,6),('bin',125,1))
    # The proscenium has broad flat crimson jambs. Relief on the fronts
    # and the upper valance reads from the balcony over the drum of lamps.
    for x in (-5614,-4498):
        _velvet(_Room(s,x,1856,180),37,309)
    for j in range(7):
        _velvet(_Room(s,-5506+150*j,1858,180,254),75,64)
    # At the top, retain the gap between the seats and the parapet.
    # Separate the two seating banks from the small technical bay behind.
    for x in (-5580,-4610):
        f=_Room(s,x,710,0,156)
        f.box(-127,-4,0,127,4,6,'iron')
        f.box(-127,-3,6,127,3,50,'wr_oak')
        f.box(-127,-4,50,127,4,53,'birch')
        for a in range(-120,124,12):
            f.box(a-2,3,6,a+2,5,50,'wood')
        f.body(-127,-4,0,127,4,53)
    f=_Room(s,-4818,719,0,156)
    f.items(('trestle',0,0,0,-90),('chair',-23,-36,0,73),
            ('chair',27,-45,0,91),('archive',32,0,30,-4),
            ('papers',-19,-3,30,6),('mug',-1,5,30,183),('case',66,13,0,-21))
    # Exposed camera-side lighting support against the rear concrete wall,
    # tied into the soffit and screened clear of all stair runs.
    for x in (-5920,-4254):
        f=_Room(s,x,527,0,156)
        f.box(-141,-18,126,141,18,147,'iron')
        f.box(-144,-21,122,144,21,126,'wr_oak')
        for k in range(-120,121,60):
            f.drum(k,0,109,[(0,8,'tube' if k else 'iron'),(4,9,'iron'),(13,9,'wc_metal')])
        f.glow(0,8,100,245)
    f=_Room(s,-4089,574,0,156)
    f.items(('flight',0,0,0,101),('flight32',76,11,0,-9),
            ('wedge',72,14,32,-8),('bag',-17,47,0,14))


def install(s):
    if hasattr(s,'hall_layout'):return s.hall_layout
    jobs={1:_history,2:_aux,3:_foyer,4:_community,5:_food,6:_auditorium}
    if s.chapter not in jobs:return
    saved=s.group,s.tier
    a,b,c=len(s.boxes),len(s.surfaces),len(s.props)
    s.group,s.tier='hall_layout',0
    try:
        jobs[s.chapter](s)
    finally:
        s.group,s.tier=saved
    s.hall_layout=(len(s.boxes)-a,len(s.surfaces)-b,len(s.props)-c)
    return s.hall_layout
