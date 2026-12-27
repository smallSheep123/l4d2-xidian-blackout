"""Chapter four, the stretch from the south-east gate to the arched shed.

The GIS roof lines, playable market, sidewalks and existing solids are fixed.
The goods windows have solid lower fronts. Their recesses are display cases,
not new doorways. All positions follow the actual edges of the oblique sheds.
"""
from collections import Counter
from math import atan2, degrees, hypot

from .indoor_depth import _Bay


class _Edge(_Bay):
    """u runs down the frontage, negative v is the public side."""

    def __init__(self, s, a, b, counts):
        self.s, self.counts = s, counts
        self.x, self.y = a
        x, y = b[0]-a[0], b[1]-a[1]
        self.w = hypot(x,y)
        self.dx, self.dy = x/self.w, y/self.w
        self.yaw = degrees(atan2(y,x))

    def point(self, u, v, z):
        return (self.x+u*self.dx-v*self.dy, self.y+u*self.dy+v*self.dx, z)

    def panel(self, l, r, v, z, h, material):
        self.face(((l,v,z),(l,v,h),(r,v,h),(r,v,z)),material,(0,-1,0))

    def light(self, u, v, z, col, radius):
        self.s.pools.append((*self.point(u,v,z),col,radius))

    def item(self, u, v, z, kind, model, angle=0):
        self.s.prop(kind,'models/props_'+model+'.mdl',*self.point(u,v,z),self.yaw+angle)

    def strip(self, l, r, z, h, v, m):
        self.slab(l,v,z,r,0,h,m,omit=(3,))

    def slope(self, l, r, v, V, z, Z, gauge, m, under):
        """Folded metal or cloth, with actual soffit and returns."""
        q = [(l,v,z),(l,V,Z),(r,V,Z),(r,v,z)]
        p = [(a,b,h-gauge) for a,b,h in q]
        self.face(q,m,(0,0,1))
        self.face(p,under,(0,0,-1))
        for j,n in enumerate(((0,-1,0),(-1,0,0),(0,1,0),(1,0,0))):
            self.face((q[j-1],q[j],p[j],p[j-1]),'iron',n)

    def hood(self, l, r, z, v, m, *, shop=False, lit=True):
        # A light truss starts at the wall, under the existing shop fascia.
        # The bottom of the free edge is above a standing survivor.
        end = z-(14 if shop else 8)
        V = -51 if shop else 0
        self.slope(l,r,-v,V,end,z,3,m,'ceiling')
        self.slab(l,-v-1,end-8,r,-v+2,end-3,'iron' if not shop else m,omit=(5,))
        for u in (l+10,r-10):
            self.slope(u-2,u+2,-v+6,V,end-3,z-3,4,'iron','iron')
            self.slope(u-1.6,u+1.6,-v+11,-7,end-7,91,3,'silver','iron')
            self.strip(u-3,u+3,85,104,-7,'iron')
        if lit:
            x=(l+r)/2
            self.slab(x-39,-v+6,end-9,x+39,-v+13,end-2,'iron',omit=(5,))
            self.slab(x-36,-v+7,end-10,x+36,-v+12,end-9,'tube',omit=(5,))
            self.light(x,-v+10,end-13,(68,79,73) if shop else (74,71,58),226)
        self.counts['hoods'] += 1

    def carton(self, l,v,z,w,d,h,cover='wood'):
        self.slab(l,v,z,l+w,v+d,z+h,cover,top='birch',omit=(4,))
        u = l+w*.58
        self.slab(u-1.6,v-.32,z+.6,u+1.6,v,z+h,'rb_rim',omit=(3,))
        self.face(((u-1.6,v,z+h+.18),(u-1.6,v+d,z+h+.18),
                   (u+1.6,v+d,z+h+.18),(u+1.6,v,z+h+.18)),'rb_rim',(0,0,1))
        self.panel(l+2,l+min(13,w*.46),v-.34,z+h*.55,z+h*.8,'paper')
        self.counts['cases'] += 1


def _roller(f, l, r, lift, z, *, old=False):
    """A guided metal shutter with optional open upper part above a sill."""
    f.panel(l,r,-1.2,lift,z,'rs_slats_old' if old else 'rs_slats')
    f.strip(l-5,l+2,0,z+5,-6,'iron')
    f.strip(r-2,r+5,0,z+5,-6,'iron')
    f.strip(l+2,r-2,z,z+7,-9,'silver')
    f.slab(l+2,-6,lift,r-2,-1.2,lift+4,'rb_gasket',omit=(3,))
    # Bent steel grips at the bottom. There is no button or door trigger.
    for x in (l+30,r-30):
        f.slab(x-8,-4,lift+7,x+8,-1.2,lift+9,'iron',omit=(3,))


def _dock(f, l, r, z, style):
    """An inset hatch behind its waist-height loading ledge."""
    d = 58
    f.panel(l,r,0,0,37,'so_stack')
    f.slab(l,-8,37,r,d,42,'iron',top='silver',omit=(3,))
    f.panel(l,r,d,42,88,'wc_smoke')
    for u,n in ((l,1),(r,-1)):
        f.face(((u,0,42),(u,d,42),(u,d,88),(u,0,88)),'so_pier',(n,0,0))
    f.face(((l,0,88),(r,0,88),(r,d,88),(l,d,88)),'iron',(0,0,-1))
    _roller(f,l,r,88,z,old=style!=0)
    # Stock behind the roll-up. Leave a strip of depth in front of the goods.
    if style==0:
        for x,w,h in ((10,41,22),(55,31,29),(91,43,20),(141,37,24)):
            f.carton(l+x,12+x%8,42,w,31,h,'birch' if x==55 else 'wood')
        f.carton(l+18,17,64.2,28,22,16,'deskwhite')
        f.carton(r-65,24,42,50,26,25,'rb_housing')
    else:
        f.carton(l+14,10,42,42,35,24)
        f.carton(l+22,18,66.2,30,26,12,'birch')
        for x in (r-114,r-68):
            f.slab(x,8,42,x+38,40,62,'uc_steel',top='iron',omit=(4,))
            f.slab(x-1,7,61,x+39,41,64,'sage',top='rb_housing',omit=(4,))
            f.slab(x+9,6,55,x+29,8,59,'rb_gasket',omit=(3,))
    f.slab(l+5,13,85,r-5,19,88,'tube',omit=(5,))
    f.light((l+r)/2,15,79,(65,73,62),148)
    f.counts['docks'] += 1


def _utility(f, west=False):
    """Re-panel the side facing the original drive. No interior is opened."""
    w=f.w
    h=202 if west else 155
    # A diagonal boundary fence terminates at u=855..870 on the arched
    # building. Its anchor must meet masonry, never the middle of a shutter.
    order=((108,378,'well'),(566,772,'old'),(1020,1215,'closed')) if west else (
           (142,344,'closed'),(398,662,'well'),(752,951,'old'),(1101,1284,'closed'))
    cursor=0
    for a,b,kind in order:
        f.panel(cursor,a,0,0,112,'so_pier')
        if kind=='well':
            _dock(f,a,b,112,int(west))
            f.hood(a-39,b+41,124,101 if west else 112,'so_blue_roof')
        else:
            _roller(f,a,b,0,112,old=kind=='old')
        cursor=b
    f.panel(cursor,w,0,0,112,'so_pier')
    f.panel(0,w,0,112,h,'so_pier')
    if west:
        f.strip(0,827,117,121,-4,'iron')
        f.strip(900,w,117,121,-4,'iron')
    else:
        f.strip(0,w,117,121,-4,'iron')
    f.strip(0,w,h-5,h,-8,'nic_siding')
    # Banks of high windows. Real sills, head flashing and separated frames.
    pitch=w/(6 if west else 7)
    for j in range(6 if west else 7):
        l,r=j*pitch+13,(j+1)*pitch-13
        if west and j==3:
            continue
        if west or j in (0,3,4,6):
            f.panel(l,r,-1,127,h-10,'rs_glass')
            f.strip(l-2,r+2,123,127,-6,'silver')
            for u in (l,(l+r)/2,r):
                f.strip(u-1.5,u+1.5,127,h-9,-4,'iron')
        else:
            f.panel(l,r,-1,127,h-10,'nic_screen')
    for u in ((50,475,1261) if west else (56,701,1353)):
        f.strip(u-2,u+2,2,h-5,-9,'iron')
        for z in (16,92,h-19):
            f.slab(u-4,-11,z,u+4,-9,z+3,'silver',omit=(3,))
    if west:
        f.item(433,-25,1.79,'cart','equipment/cart_utility_01',-83)
        f.item(487,-47,3.45,'papers','junk/garbage_newspaper001a',18)
        f.item(523,-20,9.25,'crate','junk/plasticcrate01a',-90)
        f.item(522,-20,24.3,'crate','junk/plasticcrate01a',-89)
    else:
        f.item(368,-23,1.8,'cart','equipment/cart_utility_01',-77)
        f.item(438,-32,1.78,'papers','fairgrounds/garbage_pile01',11)
        f.item(735,-19,9.25,'crate','junk/plasticcrate01a',-88)
        f.item(734,-19,24.3,'crate','junk/plasticcrate01a',-90)
        f.item(777,-29,3.1,'litter','junk/garbage_sodacan01a_crushed',71)
        f.item(1005,-20,1.78,'trolley','fairgrounds/metal_cart',-90)
        f.item(1099,-29,1.8,'papers','fairgrounds/garbage_pile02',-7)
        f.hood(1075,1310,123,74,'lv_shade',lit=False)


def _gable(f, h, style):
    # Short returns in the turn of the street. The route skims the western
    # corner of the eastern one, so all work here hugs the original face.
    a,b=23,f.w-23
    if style==0:
        _roller(f,46,f.w-46,0,106,old=True)
        f.hood(a,b,118,63,'so_blue_roof')
        for u in (16,f.w-16):
            f.strip(u-3,u+3,2,h-6,-7,'iron')
    elif style==1:
        f.strip(0,f.w,113,120,-7,'iron')
        for l,r in ((28,236),(307,f.w-28)):
            _roller(f,l,r,0,107,old=l==28)
        f.hood(19,f.w-19,132,67,'so_rib',lit=False)
        f.panel(35,f.w-35,-1,144,h-17,'rs_hall')
        for u in (35,164,289,413,f.w-35):
            f.strip(u-2,u+2,143,h-15,-5,'silver')
        f.strip(26,f.w-26,139,145,-7,'iron')
        f.strip(102,f.w-102,h+16,h+49,-5,'nic_screen')
        f.light(263,-24,93,(51,63,69),208)
    else:
        # Frosted, barred window in the two small service huts. No invented
        # tenant names. A downpipe is on the side clear of the gate pillar.
        f.strip(0,f.w,h-7,h,-7,'iron')
        f.panel(a,b,-1,42,103,'rs_glass')
        f.strip(a-5,b+5,36,42,-8,'silver')
        f.strip(a,b,103,109,-6,'iron')
        for i in range(5):
            x=a+(b-a)*i/4
            f.strip(x-1.6,x+1.6,42,103,-4,'silver')
        f.strip(a,b,60,63,-6,'iron')
        f.slope(a-6,b+6,-41,0,106,116,4,'so_blue_roof','iron')
        if style==2:
            f.light(f.w/2,-11,95,(62,65,53),171)


def _shopcase(f, l, r, mode):
    """Shallow stock in front of the existing painted, closed glass units."""
    a,b=l+13,r-4
    for u in (a,(a+b)/2,b):
        f.slab(u-2,-15,3,u+2,-2,104,'iron',omit=(3,))
    for z in (3,35,75,102):
        f.slab(a-2,-15.4,z,b+2,-2,z+2.5,'silver' if z in (35,75) else 'iron',
               omit=(3,))
    for j in range(2):
        left=a+j*(b-a)/2+4
        right=left+(b-a)/2-8
        f.panel(left-1,right+1,-2.35,38,75,'wc_smoke')
        if mode in (1,8,12) and (j==0 or mode==8):
            # Shallow bins of folded print, in a tilted display rack.
            f.slab(left+1,-12,37.5,right-1,-4,44,'wood',omit=(3,4))
            for k in range(4):
                x=left+4+13*k
                top=66-(4*k+mode)%9
                col=('seat','sage','rb_red','rb_rim')[(k+mode+j)%4]
                f.slope(x,x+12,-11,-4,44.9,top,1.4,col,'wood')
                f.slope(x+2,x+10,-6.2,-5.35,top-(top-44.9)*2.2/7+.35,
                        top-(top-44.9)*1.35/7+.35,.2,'paper',col)
        elif (mode+j)%2:
            # A row of paper bags, folded tops and an empty end of the run.
            for k in range(3):
                x=left+4+15*k
                h=51+(mode*13+k*4)%8
                f.slab(x,-13,37.5,x+12,-4,h,'birch',omit=(3,4))
                f.slab(x-.35,-13.5,h-2,x+12.35,-4,h+.3,'rb_rim',omit=(3,4))
                f.panel(x+2,x+8,-13.2,41,46,'paper')
        else:
            # Alternating stacks of wrapped books and a small price rail.
            for k in range(2):
                x=left+5+27*k
                for n in range(3+k):
                    z=37.5+3*n
                    f.slab(x+n%2,-14,z,x+20+n%2,-3,z+3,
                           ('sage','deskwhite','rb_red','seat')[(k+n+mode)%4],
                           top='paper',omit=(3,4))
        f.slab(left,-15.5,37.5,right,-14.2,39,'iron',omit=(4,))
    f.counts['display_windows'] += 1


def _stalls(north, south):
    # The open shop is in four existing bays of the low row, indices 4..7.
    # Never place furniture on its threshold or either wing of the entrance.
    for f,n,bays,awnings in ((north,18,(1,6,8,13,15),((1,2),(5,7),(12,14))),
                             (south,15,(0,12,14),((1,3),(9,11)))):
        w=f.w/n
        for j in bays:
            _shopcase(f,j*w,(j+1)*w,j)
        # Intermittent canvas on rolled metal arms, clipped under the
        # continuous 54 HU fascia. Leave the rest of the shutters in rain.
        for i,(j,k) in enumerate(awnings):
            f.hood(j*w+19,k*w-12,127,93+8*i,('lv_awning','lv_shade','ws_fabric')[i],
                   shop=True,lit=(j in (1,12)))
        for j in ((2,7,12,14,17) if f is north else (2,9,11)):
            x=j*w+14
            f.slab(x,-12,3,x+4,-3,126,'iron',omit=(3,))
            for z in (12,88,116):
                f.slab(x-1,-13,z,x+5,-12,z+3,'silver',omit=(3,))
        # The existing eaves were two parallel surfaces with daylight
        # between them from a distance.
        f.panel(0,f.w,-54,132,136,'iron')
    w=north.w/18
    north.item(1.41*w,-44,1.79,'chair','interiors/foldingchair',-82)
    north.item(1.72*w,-31,3.45,'litter','junk/garbage_newspaper001a',26)
    north.item(5.34*w,-23,9.25,'crate','junk/plasticcrate01a',-82)
    north.item(5.34*w,-23,24.3,'crate','junk/plasticcrate01a',-85)
    north.item(5.62*w,-33,9.25,'crate','junk/plasticcrate01a',-67)
    north.item(7.66*w,-23,1.78,'bin','street/trashbin01',-98)
    north.item(7.98*w,-43,1.8,'papers','fairgrounds/garbage_pile01',7)
    north.item(9.43*w,-25,1.78,'cart','urban/shopping_cart001',-73)
    north.item(11.58*w,-29,3.1,'litter','junk/garbage_sodacan01a_crushed',91)
    north.item(13.58*w,-33,1.78,'magazines','interiors/magazine_rack',-90)
    north.item(13.88*w,-48,3.45,'papers','junk/garbage_newspaper001a',38)
    w=south.w/15
    south.item(2.51*w,-23,1.79,'cart','equipment/cart_utility_01',-82)
    south.item(2.78*w,-31,9.25,'crate','junk/plasticcrate01a',-71)
    south.item(3.48*w,-48,1.8,'papers','fairgrounds/garbage_pile03',18)
    south.item(8.53*w,-26,1.78,'magazines','interiors/magazine_rack',-90)
    south.item(9.48*w,-26,1.78,'bin','street/trashbin01',-128)
    south.item(10.65*w,-21,1.79,'chair','interiors/foldingchair',-123)
    south.item(11.8*w,-39,1.8,'papers','fairgrounds/garbage_pile02',-6)


def install(s):
    """After close_scenery, before plan_course. No new street solids."""
    if s.chapter != 4 or not any(g=='south_rim' for g,_,_,_ in s.surfaces):
        return {}
    if hasattr(s,'neighborhood'):
        return s.neighborhood
    counts = Counter()
    old = s.group,s.tier
    first, before = len(s.surfaces), len(s.props)
    drop = set()
    try:
        s.group,s.tier='south_rim',0
        def edge(a,b):
            return _Edge(s,a,b,counts)
        # Locate the survey blocks by their original corners rather than
        # mutable brush indices. Sector cuts only translate these local axes.
        X,Y=s.campus_origin
        def at(x,y):
            return x+26352-X,y+1456-Y
        def facade(a,b):
            return edge(at(*a),at(*b))
        for i,(g,t,q,m) in enumerate(s.surfaces[:first]):
            if g!='south_rim' or m!='so_utility' or len(q)!=4:
                continue
            if q[0][:2] in (at(11023,-8636),at(7452,-10388)):
                f=edge(q[0][:2],q[1][:2])
                _utility(f,q[0][2]==202)
                drop.add(i)
        for a,b,h,style in (((10769,-8772),(11023,-8636),155,0),
                            ((6948,-10668),(7452,-10388),202,1),
                            ((11322,-8693),(11130,-8789),129,2),
                            ((7493,-10634),(7205,-10778),134,3)):
            _gable(facade(a,b),h,style)
        # Road approach. The other half of this wall is a wire-fence return.
        f=facade((10351,-7388),(10097,-7524))
        f.strip(11,15,2,147,-6,'iron')
        f.strip(15,84,108,112,-6,'iron')
        f.strip(33,72,67,107,-8,'silver')
        f.panel(36,69,-8.4,70,104,'lv_vent')
        f.slope(26,79,-26,0,121,126,4,'so_blue_roof','iron')
        f.slab(42,-19,112,63,-13,118,'tube')
        f.light(52,-17,104,(58,69,72),144)
        _stalls(facade((7324,-9561),(10108,-8073)),facade((10073,-8719),(7817,-9967)))
    finally:
        s.group,s.tier=old
    new=s.surfaces[first:]
    if hasattr(s,'geometry'):
        s.geometry.extend((q,m) for g,t,q,m in new)
    for i in sorted(drop,reverse=True):
        del s.surfaces[i]
        if hasattr(s,'geometry'):
            del s.geometry[i]
    counts.update(facets=len(new)-len(drop),stock=len(s.props)-before)
    s.neighborhood=dict(counts)
    return s.neighborhood
