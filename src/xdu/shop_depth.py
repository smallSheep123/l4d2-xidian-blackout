"""The two shopping streets of chapter 13.

The published plan supports the two arcades and mixed use. Tenant order,
fixtures and the degree to which the shutters came down are interpretations.
All coordinates are relative to the established east/west building centres.
"""
from random import Random

from .lakeside import _Frame
from .kitchen_depth import _Pass as _Surface, _chopsticks, _rack, _sink, _steamer, _urn, _vessel, _well


class _Pass(_Surface):
    pt=_Surface.point
    bar=_Frame.bar


def paints():
    """Existing tenant names, with no made-up logos, addresses or prices."""
    from districts import SHOPS
    from materials import age, canvas, label
    for i,(name,bg) in enumerate(zip((*SHOPS['dc'],*SHOPS['zc']),
            ('#723e32','#61362f','#4e562e','#34505a',
             '#804538','#353f32','#365756','#31513e')),1):
        im,d=canvas(bg,512,128)
        rng=Random(410+i)
        for y in (5,120):
            d.rectangle((0,y,511,y+2),'#a08f70')
        # Only the enamel edge and the old mounting holes are distressed.
        for x in (10,502):
            for y in (16,111):
                d.ellipse((x-3,y-3,x+3,y+3),'#202221')
                d.line((x,y-1,x+1,y-1),'#917d65')
        for _ in range(41):
            x=rng.randrange(512)
            y=rng.choice((rng.randrange(11),rng.randrange(115,128)))
            d.rectangle((x,y,x+rng.randrange(1,17),y+1),'#5d5043')
        word=' '.join(name)
        label(d,(257,67),word,446,84,'#252722')
        label(d,(254,64),word,446,84,'#e5d7b9')
        yield 'sh_tenant'+str(i),age(im,1.25)
    im,d=canvas('#60635e',512,256)
    for y in range(0,256,16):
        for i,m in enumerate(('#222925','#373e3a','#888b80','#797b72','#6d7067')):
            d.line((0,y+i,511,y+i),m)
        d.line((0,y+15,511,y+15),'#4a4e49')
    rng=Random(733)
    for _ in range(99):
        x=rng.randrange(512)
        y=rng.randrange(256)
        d.line((x,y,x+rng.randrange(1,9),y+1),rng.choice(('#4b4840','#605345','#787971')))
    yield 'sh_shutter',age(im,1.84)


class _Face(_Frame, _Surface):
    """U across the bay, V towards the visitor, Z up. All bays are axial."""
    point=_Frame.pt

    def __init__(self,s,x,y,angle,z=0):
        super().__init__(s,x,y,angle,z)
        self.side=(3,0,2,1)[(angle//90)%4]

    def bounds(self,l,b,z,r,t,h):
        a,c,low=self.pt(l,b,z)
        A,C,high=self.pt(r,t,h)
        return min(a,A),min(c,C),low,max(a,A),max(c,C),high

    def panel(self,l,v,z,r,h,material):
        self.s.skin(*self.bounds(l,v-1,z,r,v,h),material,(self.side,),'fit')

    def item(self,kind,path,u,v,z,yaw=0):
        self.s.prop(kind,'models/props'+path+'.mdl',*self.pt(u,v,z),yaw)

    def cup(self,u,v,z,m='deskwhite'):
        self.lathe(u,v,z,[(0,2.1,m),(5.6,2.8,m),(6.2,2.8,'iron')],8,vertical=True)


def _front(s,o,n,x,y):
    """Cut a real serving slot in the old 1372 x 184 painted wall.

    A masonry curb and the original wall head retain the footprint. Facing
    the pedestrian, the shutter sits 11 HU behind the curb, with a 32 HU
    opening between service shelf and hood. There is no invisible wall.
    """
    j=1 if n%2==0 else -1
    k=1 if (n-1)%4>=2 else -1
    outward=int(j>0)
    def bay(lo,hi):
        return _Face(s,x+j*661,y+k*(lo+hi)/2,-90*j)
    def solid(a,b,z,h,d,m):
        L,R=sorted((x+j*639,x+j*d))
        V,W=sorted((y+k*a,y+k*b))
        p=s.box(L,V,z,R,W,h,m,sides={outward^1:'wc_flat'},structural=True)
        p.full=True
    s.boxes.remove(o)
    solid(98,1470,0,32,661,'wc_return')
    solid(98,1470,32,53,650,'wc_metal')
    solid(98,1470,85,122,650,'wc_metal')
    solid(98,1470,122,184,661,'wc_metal')
    cuts=[(438,520)]
    if n in (4,8):
        cuts.append((1034,1106))
    cursor=98
    for a,b in cuts:
        solid(cursor,a,53,85,650,'iron')
        cursor=b
    solid(cursor,1470,53,85,650,'iron')
    sections=((110,438),(520,1034),(1106,1458)) if len(cuts)==2 else (
              (110,438),(520,816),(816,1042),(1042,1458))
    for idx,(a,b) in enumerate(sections):
        f=bay(a,b)
        w=(b-a)/2
        # Closed bays. Channel guides, foot bar and a shallow dented sill.
        f.panel(-w+4,-10,33,w-4,122,'sh_shutter')
        for u in (-w,w-5):
            f.slab(u,-11,32,u+5,1,122,'wc_metal',omit=(2,4,5))
        f.slab(-w+5,-10,33,w-5,-4,37,'wr_zinc',omit=(0,1,2))
        if idx%2==n%2:
            for u in (-12,12):
                f.slab(u-1,-10,41,u+1,-4,46,'iron',omit=(2,))
            f.slab(-13,-4,42,13,-2,45,'wc_metal',omit=(2,))
    for index,(a,b) in enumerate(cuts):
        f=bay(a,b)
        w=(b-a)/2
        f.panel(-w,-10,32,w,51,'wc_plinth')
        f.panel(-w,-10,85,w,122,'sh_shutter')
        f.slab(-w,-25,50,w,4,53,'rb_rim',top='wr_zinc')
        f.slab(-w,-12,85,w,0,89,'iron')
        for u in (-w,w-3):
            f.slab(u,-22,53,u+3,0,85,'wc_metal',omit=(4,5))
        if index:
            # A second small broken-out panel, cross-braced from within.
            for v in (-20,-15):
                f.bar((-w+2,v,54 if v==-20 else 83),(w-2,v,83 if v==-20 else 54),
                      2.5,'wr_oak',4)
        else:
            # One folded ticket and a used paper cup on the metal reveal.
            f.slab(18,-19,53,29,-7,53.32,'paper',omit=(4,))
            if n%3:
                f.cup(-21,-11,53,'birch' if n%2 else 'paper')
    # One tenant per room, not four identical shop names down the street.
    f=bay(158,524)
    f.slab(-178,0,124,178,6,170,'iron',omit=(2,))
    f.slab(-176,6,126,176,7,168,'wr_skirt',omit=(2,))
    f.panel(-94,8,126,94,168,'sh_tenant'+str(n))
    for u in (-161,-127,127,161):
        f.slab(u,7,126,u+2,8,168,'wc_metal',omit=(2,))
    # Steel canopy channels follow the two different lengths of existing
    # canvas. All diagonal struts finish above the old valance.
    for i,centre in enumerate((341,776,1211)):
        if (j*k+i+(n<=4))%3==0:continue
        f=bay(centre,centre)
        for u in (-153,153):
            f.bar((u,-11,108),(u,84,114),1.7,'wc_metal')
            f.bar((u,7 if not i else 0,140),(u,84,114),1.7,'wc_metal')
    # A dim under-eave fixture; a dead steel housing on alternate fronts.
    if n in (1,4,6,8):
        f=bay(479,479)
        f.slab(-38,5,114,38,23,120,'iron')
        f.slab(-35,7,113,35,21,114,'wr_zinc',omit=(5,))
        s.skin(*f.bounds(-31,9,112,31,19,113),'tube',(4,),'fit')
        for u in (-28,28):
            f.bar((u,14,120),(u,0,128),1.26,'wr_zinc')
        s.pools.append((*f.pt(0,13,102),(66,60,44),187))


def _stock(s,o,rng,parcel):
    """Give the shelf its own boards and goods. Retain the old solid back."""
    k=o.mats.index('xdu/parcel_bay' if parcel else 'xdu/vending')
    l,b,z,r,t,h=o.b
    if parcel and k==2:
        # The side shelving turns the corner in front of the rear unit.
        l+=30
    x,y=((l+r)/2,(b+t)/2)
    if k<2:x=(l,r)[k]
    else:y=(b,t)[k-2]
    w=(t-b if k<2 else r-l)/2
    H=h-z
    f=_Face(s,x,y,(90,-90,180,0)[k],z)
    o.mats=['xdu/wr_skirt' if i==k else m for i,m in enumerate(o.mats)]
    o.full=True
    step=(H-8)/4
    width=2*w
    parts=3 if width>240 else 2
    # Keep all raised elements inside the last 13 HU before collision.
    for i in range(parts+1):
        u=-w+i*(width-3)/parts
        f.slab(u,0,0,u+3,12,H,'wc_metal',omit=(2,4))
    for row in range(5):
        v=3+row*step
        f.slab(-w,0,v,w,12.8,v+2.2,'wr_zinc',top='wc_metal',omit=(2,))
        if row==4:break
        for section in range(parts):
            a=-w+section*(width-3)/parts+5
            A=a+(width-3)/parts-8
            if rng.random()<.14:continue
            if parcel:
                u=a+rng.randrange(0,9)
                while A-u>14:
                    U=min(A,u+rng.randrange(18,35))
                    Z=v+rng.randrange(10,23)
                    R=rng.choice((7,9,11))
                    f.slab(u,0,v+2.2,U,R,Z,'ms_carton',omit=(2,4))
                    f.panel(u,R+1,v+2.2,U,Z,'ds_bag'+str(rng.randrange(5)))
                    u=U+rng.randrange(2,13)
            else:
                # Uneven groups of upright packets and canned goods.
                u=a+rng.randrange(0,7)
                color=rng.choice(('seat','sage','birch','wr_oak','deskwhite','blue'))
                count=min(rng.randrange(2,6),int((A-u)//12))
                high=rng.randrange(11,max(12,int(step-1)))
                for index in range(count):
                    R=rng.choice((8,10,11))
                    if row==1 and section==0 and index<2:
                        f.turned(u+5,6,[(4,v+2.2,None),(4,v+high-5,color),
                                 (2,v+high-2,color),(2,v+high,'wc_metal')],6)
                    else:
                        f.slab(u,1,v+2.2,u+10,R,v+high,color,omit=(4,))
                        f.slab(u,R,v+high*.49,u+10,R+.3,v+high*.77,
                               'wc_metal' if color=='deskwhite' else 'paper',omit=(2,4))
                    u+=12
                if u+10<A and rng.random()<.35:
                    f.item('can','_junk/garbage_sodacan01a',u+3,6,v+5.3,17)
            if rng.random()<.38:
                f.slab(a+6,12.8,v,a+16,13.1,v+2,'paper',omit=(2,))


def _doors(s,key,x,y,sources):
    # Pull torn canvas to the wall beside each opening. A player walking
    # into the 152 HU portal should never walk through the opaque fabric.
    for o in sources:
        if o.group!=key:continue
        if 'xdu/scare_rag1' in o.mats:
            o.b=(x-597,y-86,47,x-494,y-84,162)
            f=_Face(s,x-545,y-91,0)
            f.slab(-56,3,161,56,9,165,'wr_oak')
        if 'xdu/scare_rag2' in o.mats:
            o.b=(x+469,y+83,51,x+630,y+85,164)
            f=_Face(s,x+550,y+91,180)
            f.slab(-84,3,163,84,10,167,'iron')
        if any(m.startswith('xdu/scare_rag') for m in o.mats):
            for u in (-43,43):
                f.slab(u-2,0,158,u+2,4,165,'wc_metal')
        for a in range(1,5):
            old='xdu/room_shop_'+key+'_10'+str(a)
            if old not in o.mats:continue
            new='xdu/sh_tenant'+str(a+(4 if key=='zc' else 0))
            o.mats=[new if m==old else m for m in o.mats]
            o.full=True
    for i in (-1,1):
        for j in (-1,1):
            f=_Face(s,x+388*i,y+91*j,180 if j>0 else 0)
            for u in (-81,76):
                f.slab(u,0,6,u+5,6,128,'wc_metal',omit=(2,4,5))
                f.slab(u,6,10,u+5,8,43,'wr_zinc',omit=(2,))
            f.slab(-84,0,128,84,9,134,'wc_metal',omit=(2,))
            for u in (-54,54):
                f.slab(u-2,6,136,u+2,7,172,'wr_zinc',omit=(2,))
            # Return around the side opening. The post at the stair
            # bypass stands 52 HU further east in the old centre.
            q=188 if key=='dc' and i==j==1 else 136*i
            g=_Face(s,x+q,y+504*j,i*90)
            g.slab(-85,0,133,85,6,136,'wr_zinc',omit=(2,))
            for u in (-86,83):
                g.slab(u,0,6,u+3,6,133,'wc_metal',omit=(2,4,5))


def _inside_window(s,o):
    # Replace the painted two-storey window texture inside the single
    # storey arcade. A pair of real openings looks in at the occupied
    # dining tables. The lowered slats leave 32 HU under each transom.
    l,b,z,r,t,h=o.b
    s.boxes.remove(o)
    s.box(l,b,z,r,t,51,'wc_flat',structural=True)
    s.box(l,b,83,r,t,h,'wc_metal',structural=True)
    mid=(b+t)//2
    for c in (b,mid-4,t-8):
        s.box(l,c,51,r,c+8,83,'wc_metal',structural=True)
    for j in (-1,1):
        f=_Face(s,l if j<0 else r,mid,-90*j)
        for v in (-80,80):
            f.panel(v-74,1,84,v+74,136,'sh_shutter')
        f.slab(-154,0,46,154,8,51,'wc_return',top='wr_zinc',omit=(2,))
        f.slab(-154,0,82,154,6,86,'wc_metal',omit=(2,))
        f.slab(-154,0,137,154,5,139,'wr_zinc',omit=(2,))
        f.slab(-154,0,140,154,2,182,'wc_flat',omit=(2,))


def _griddle(f,u,v):
    f.slab(u-21,v-20,0,u+21,v+20,6,'iron',top='wr_zinc',omit=(4,))
    f.turned(u,v,[(18,6,None),(18,9,'wc_metal'),(17.5,9.8,'black')],16)
    # A flat wooden spreader, left diagonally across the cooling plate.
    f.bar((u-12,v+5,10.8),(u+11,v-7,10.8),1.15,'wr_oak',6)
    f.bar((u-9,v+11,10.8),(u-15,v-1,10.8),1.5,'birch',6)
    for a in (u-14,u-8):
        f.slab(a-1.5,v-21,1,a+1.5,v-20,4,'rb_gasket',omit=(3,))


def _food(s,key,x,y,sources):
    # There is already one stock extractor and at least one real pot in
    # every kitchen. Fit to their free ends; leave the 105 HU aisle intact.
    for o in sources:
        if o.group!=key:continue
        l,b,z,r,t,h=o.b
        if abs(b-y)>1470 or r-l<275:continue
        if 'xdu/backkitchen' in o.mats or 'xdu/trays' in o.mats:
            o.mats=[{'xdu/backkitchen':'xdu/uc_ceramic','xdu/trays':'xdu/wr_zinc',
                     'xdu/counter':'xdu/wc_metal'}.get(m,m) for m in o.mats]
            o.mode='tile'
            o.full=True
    for i,j in ((-1,-1),(1,-1),(-1,1)):
        main=j<0 and (key=='dc')==(i<0)
        c=x+324*i
        face=3 if j<0 else 2
        v=y+j*1051
        R=_Pass(s,(c-162,min(v,v-j*55),51,c+162,max(v,v-j*55),164),face)
        R.compact=not main
        # The hood and the pan sit on different ends of each shop.
        pans=[p['origin'][0]-(c-162) for p in s.props if p['kind']=='pot' and
              abs(p['origin'][1]-(y+1016*j))<8 and abs(p['origin'][0]-c)<162]
        if not pans:continue
        _rack(R,pans[0],55,main)
        if main and key=='dc':
            _griddle(R,57,25)
            _sink(R,135,55,0)
            _steamer(R,198,55,0)
        elif main:
            _sink(R,48,55,0)
            _steamer(R,194,55,0)
            _vessel(R,244,23,0,bamboo=True)
        else:
            free=[u for u in (41,168,277) if min(abs(u-p) for p in pans)>44]
            _sink(R,free[0],55,0)
            if len(free)>1:_vessel(R,free[1],23,0,small=True)
        a=y+j*831
        F=_Pass(s,(c-162,min(a,a+j*60),54,c+162,max(a,a+j*60),108),face)
        # Slim steel rim and the corner pillars of the elevated menu box.
        F.slab(-7,0,-5,331,2,0,'wr_zinc',omit=(3,))
        for u in (2,322):
            F.slab(u-4,7,0,u+4,9,54,'wc_metal',omit=(4,5))
        if not main:
            _well(F,195,34,False)
            continue
        if key=='dc':
            _well(F,86,33,True)
            _chopsticks(F,42,19)
            _vessel(F,262,40,0,bamboo=True,small=True)
        else:
            _vessel(F,97,37,0)
            _well(F,162,33,True)
            _chopsticks(F,230,21)
            _urn(F,285,36,0)
        for u in (27,295):
            F.bar((u,21,119),(u,21,130),1.8,'iron')
        s.pools.append((*F.pt(169,-22,39),(89,74,52),206))


def _deli(s,x,y):
    # Across from the task, west of the stairs. The public pickup counter,
    # parcel, scales, use volume and every rack of the upstairs depot are
    # untouched. This counter already has its own overhead fascia.
    f=_Face(s,x-364,y+628,0,251)
    f.slab(-209,62,-5,209,65,0,'rb_rim',top='wr_zinc',omit=(2,))
    for u in range(-204,204,51):
        f.slab(u,62,-39,u+49,64,-6,'wc_metal',omit=(2,))
        f.slab(u+16,64,-13,u+34,65,-11,'wr_zinc',omit=(2,))
    for u in (-192,187):
        f.slab(u-2,-8,47,u+2,-1,106,'wr_zinc',omit=(2,))
        f.bar((u,-14,106),(u,-14,143),1.34,'iron')
    f.slab(-202,-8,45,200,5,49,'iron')
    s.skin(*f.bounds(-159,-6,44,165,3,45),'tube',(4,),'fit')
    s.pools.append((*f.pt(14,27,31),(91,73,50),255))
    f.item('register','_interiors/cashregister01',172,36,0,90)
    f.item('teapot','_misc/tea_pot-1',-158,26,.25,11)
    f.item('mug','/cs_office/coffee_mug',-139,31,0,44)
    p=_Pass(s,(x-573,y+628,251,x-155,y+690,297),3)
    _urn(p,25,40,0)
    _chopsticks(p,342,20)
    # Heatproof collars carry the claypots. Three remain, the nearest
    # well has been emptied. The lids and handles are separate shapes.
    for n,u in enumerate((-89,-42,5,52)):
        f.slab(u-20,13,0,u+20,51,4,'iron',top='wr_zinc',omit=(4,))
        f.turned(u,32,[(14,4,None),(14,5,'iron'),(11,5,'black')],12)
        if n==1:continue
        f.turned(u,32,[(8,5,None),(11,10,'wr_oak'),(12,16,'wood'),
                       (12,17,'wr_oak'),(11,17,'iron'),(9,18,'wr_oak'),
                       (3,19,'wood'),(2,21,'black')],12)
        for j in (-1,1):
            f.slab(u+j*13-2,29,13,u+j*13+2,35,16,'wr_oak')
    for u in (91,106):
        f.item('mealbox','_junk/garbage_fastfoodcontainer01a',u,42,1,14)
    for u,v in ((-475,812),(-222,945)):
        q=_Face(s,x+u,y+v,0,235.94)
        q.item('plate','_fairgrounds/garbage_paper_plate',-23,-4,0,-6)
        q.item('can','_junk/garbage_sodacan01a',-35,9,3.1,-25)
        for n in (0,1):q.bar((-6+n*2,-8,.5),(-12+n*2,4,.5),.43,'birch')


def _north_shop(s,x,y,sources):
    # This is the shop the actual path takes after the north descent.
    for o in sources:
        if o.b==(x-487,y+2176,6,x-268,y+2222,49):
            o.mats=['xdu/wr_skirt' if n=='xdu/counter' else n for n in o.mats]
            o.full=True
    f=_Pass(s,(x-492,y+2171,53,x-262,y+2226,124),2)
    _griddle(f,108,24)
    _chopsticks(f,194,25)
    f.slab(16,2,0,35,27,2,'birch',top='paper',omit=(4,))
    for u in (0,77,154):
        f.slab(6+u,2,-43,74+u,5,-6,'wc_metal',omit=(3,))
        f.slab(28+u,1,-15,52+u,2,-13,'wr_zinc',omit=(3,))
    for u in (21,205):
        f.bar((u,23,98),(u,23,127),1.3,'iron')
    f.slab(17,16,94,210,32,99,'wc_metal')
    s.skin(x-468,y+2189,146,x-292,y+2201,147,'tube',(4,),'fit')
    s.pools.append((x-386,y+2162,113,(93,78,57),235))


def _checkout(s,x,y):
    # Face the cashier's customer side. The computer and chair remain
    # behind the counter. No working switches or interaction targets here.
    f=_Face(s,x+415,y+665,180,49)
    f.item('register','_interiors/cashregister01',-44,-2,0,-90)
    f.slab(-10,-17,0,13,15,1,'wc_metal',top='black',omit=(4,))
    f.slab(-9,-16,1,12,14,1.4,'wr_zinc',omit=(4,))
    for j in range(3):
        f.slab(-81+j,-12+j,j*.36,-69+j,5+j,(j+1)*.36,'paper',omit=(4,))
    # An empty slotted shopping basket. Rim, uprights, folded handle.
    u=62
    f.slab(u-16,-11,0,u+16,11,2,'seat',omit=(4,))
    for j in (-1,1):
        a=j*10
        for dx in range(-15,16,5):
            f.slab(u+dx-1,a-1,2,u+dx+1,a+1,14,'seat',omit=(4,5))
        for z in (6,13):
            f.slab(u-16,a-1.3,z,u+16,a+1.3,z+2,'seat')
        b=15*j
        f.slab(u+b-1,-9,2,u+b+1,9,15,'seat',omit=(2,3,4))
        f.bar((u+16*j,1,13),(u+18*j,11,17),.86,'black')
    f.bar((u-18,11,17),(u+18,11,17),1,'black')


def install(s):
    if s.chapter!=13:
        return {}
    if hasattr(s,'shop_depth'):
        return s.shop_depth
    previous=s.group,s.tier
    sources=list(s.boxes)
    nf,np=len(s.surfaces),len(s.props)
    rng=Random(8421)
    try:
        s.group,s.tier='shop_depth',0
        for key in ('dc','zc'):
            x,y,_,_=s.cores[key]
            _doors(s,key,x,y,sources)
            for o in sources:
                if o.group!=key:continue
                panel=next((m for m in o.mats if m.startswith('xdu/arcade')),None)
                if panel:
                    _front(s,o,int(panel[-1]),x,y)
                elif ('xdu/glazing' in o.mats and o.b[2:6:3]==(6,184)
                      and o.b[4]-o.b[1]==324 and
                      not (o.b[0]>x and o.b[1]>y)):
                    _inside_window(s,o)
                elif 'xdu/parcel_bay' in o.mats:
                    _stock(s,o,rng,True)
                elif (key=='zc' and 'xdu/vending' in o.mats
                      and x+140<o.b[0]<x+580 and y<o.b[1]<y+1450):
                    _stock(s,o,rng,False)
            _food(s,key,x,y,sources)
            if key=='dc':
                _deli(s,x,y)
                _north_shop(s,x,y,sources)
            else:
                _checkout(s,x,y)
    finally:
        s.group,s.tier=previous
    new=s.surfaces[nf:]
    if hasattr(s,'geometry'):
        s.geometry.extend((p,m) for _,_,p,m in new)
    s.shop_depth=dict(facets=len(new),brushes=len(s.boxes)-len(sources),
                      props=len(s.props)-np)
    return s.shop_depth
