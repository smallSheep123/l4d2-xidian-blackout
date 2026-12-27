"""Chapter 12, older Zhuyuan residence, local coordinates in HU.

Reference for the loft fittings, suite and floor amenities:
https://m.thepaper.cn/newsDetail_forward_8969879 (Xidian, 2020).
The exact placement of the public laundry and hot-water points and the
state of the rooms at night are scene design, not a survey of building 2.
"""
from source import HIDE, decoration
from .indoor_depth import _Bay
from .lakeside import _Frame


_TABLE_X, _TABLE_Y = -293, 72


class _Room(_Frame, _Bay):
    point = _Frame.pt

    def solid(self,l,b,z,r,t,h):
        a,c,Z=self.pt(l,b,z)
        A,C,H=self.pt(r,t,h)
        self.s.box(min(a,A),min(c,C),Z,max(a,A),max(c,C),H,HIDE,structural=True)

    def pipe(self,*points,mat='silver',r=.87):
        for a,b in zip(points,points[1:]):
            self.bar(a,b,r,mat)


def _ladder(f,l,b,r,t):
    # Reuse both stiles of each ladder. These are continuous black steel
    # treads, with air gaps through to the desk and drawers behind them.
    mid=105 if b>0 else -105
    for k in range(11,69,14):
        f.slab(l+1,mid-1.9,k,r-1,mid+1.9,k+1.5,'iron',
               top='wc_metal',omit=(0,1))


def _rail(f,l,b,r,t):
    z=76
    # The only opening is at the foot, directly over the existing ladder.
    v=(b+t)/2
    front=1 if b<0 else -1
    end=r-1 if (l+r)>0 else l+1
    if l==-295:  # West room, north wall, bed with the mirrored ladder
        end=r-1
    far=v-front*35
    f.pipe((l+1,v,z-1),(l+1,v,z+9),(l+2,v,z+11),(l+4,v,z+12),
           (r-4,v,z+12),(r-2,v,z+11),(r-1,v,z+9),(r-1,v,z-1),
           mat='iron',r=1.2)
    for u in (l+14,r-14):
        f.bar((u,v,z-1),(u,v,z+12),.91)
    f.bar((l+14,v,z+6),(r-14,v,z+6),.87,'wc_metal')
    # Narrow end panel and the two thin uprights on the end of the
    # mosquito-net support, in the same plane as the steel end frame.
    f.pipe((end,v,z+9),(end,v-front*2,z+14),(end,far+front*2,z+14),
           (end,far,z+12),(end,far,z-1),mat='iron',r=1.1)
    for yy in (v-front*8,v-front*26):
        f.bar((end,yy,z-1),(end,yy,z+47),.79)
    f.bar((end,v+front*2,z+47),(end,far-front*2,z+47),.87,'wc_metal')


def _pillow(f,o,l,b,r,t):
    # A shallow perimeter seam and sloping shoulder instead of a cuboid.
    # The old fitted striped cover stays on the inset top.
    base=[(l,b,77),(r,b,77),(r,t,77),(l,t,77)]
    top=[(l+2,b+3,81),(r-2,b+3,81),(r-2,t-3,81),(l+2,t-3,81)]
    f.slab(l,b,76,r,t,77,'paper',omit=(4,5))
    for i,normal in enumerate(((0,-1,0),(1,0,0),(0,1,0),(-1,0,0))):
        j=(i+1)%4
        f.face([base[i],base[j],top[j],top[i]],'paper',normal)
    o.b=(*f.pt(l+2,b+3,77),*f.pt(r-2,t-3,81))
    o.mats=[HIDE]*5+['xdu/lv_tick']
    o.visual_only=True


def _study(f,l,b,r,index):
    # Move the lower edge clear of the 25.5 HU tall monitors.
    # Shelf backs are at y +/-140. A projecting oak shelf faces the aisle.
    v,V=(-140,-128) if b<0 else (128,140)
    f.slab(l,v,57,r,V,58.5,'wr_oak',top='birch',omit=(0,1))
    u=(r-17) if index%2 else (l+16)
    f.slab(u,v,58.5,u+1,V,68,'wr_oak',omit=(4,5))
    a=l+2 if index%2 else r-14
    # A few different arrangements of exercise books or files. Avoid a
    # solid row of identical spines on the actual sightline through the room.
    if index in (1,4,7):
        return
    for i in range(2+index%3):
        tone=('sage','red','paper','seat','wr_skirt')[(index+i)%5]
        if index in (0,3):
            f.slab(a,v+1,58.5+i*1.2,a+11,V-1,59.7+i*1.2,tone,top='paper',omit=(4,))
        else:
            f.slab(a+i*3,v+1,58.5,a+i*3+2.7,V-1,65.4+(index+i)%3,
                   tone,top='paper',omit=(4,))


def _wash(f,u,v,z):
    """Above-counter ceramic bowl, open at the top. V faces the user."""
    f.lathe(u,v,z,[(0,9,'deskwhite'),(2,12,'deskwhite'),(6,14,'deskwhite'),
                   (6,12.7,'paper'),(.9,8,'deskwhite')],12,vertical=True)
    f.lathe(u,v,z+.9,[(0,1.5,'silver'),(.5,1.5,'iron')],8,vertical=True)
    f.lathe(u,v-17,z,[(0,2.4,'iron'),(1.1,2.4,'silver'),(1.2,1.4,'silver'),
                      (10,1.4,'wr_zinc')],8,vertical=True)
    f.pipe((u,v-17,z+10),(u,v-17,z+15),(u,v-15,z+17),
           (u,v-9,z+17),(u,v-7,z+15),(u,v-7,z+13),r=1.16)
    f.pipe((u,v-17,z+7),(u+4,v-17,z+7),(u+5,v-17,z+10),mat='iron')


def _soap(f,u,v,z,tone):
    f.lathe(u,v,z,[(0,2.4,tone),(6,2.4,tone),(7,1.15,tone),(8,1.15,'paper'),
                   (9.5,.75,'silver')],6,vertical=True)
    f.slab(u-2.5,v-.7,z+9,u+.8,v+.7,z+10,'paper')


def _washing_bays(s,x,y):
    # The existing mug and glass bottle still sit on the same 36 HU vanity.
    f=_Room(s,x-70,y+280,180,310)
    for u in (-29,30):
        _wash(f,u,0,36)
    _soap(f,8,-5,36,'sage')
    # Level 4. Turn taps towards the accessible side; the long sink islands
    # keep their existing floor footprints. The previous two short pegs
    # and inset plate are removed in _replace().
    for j in (-1,1):
        f=_Room(s,x+j*236,y+j*194,0 if j>0 else 180,466)
        f.slab(-93,-29,33,93,29,36,'wr_zinc',top='tile',omit=(4,))
        for u in (-42,42):
            _wash(f,u,7,36)
        _soap(f,j*63,0,36,'blue' if j==1 else 'deskwhite')
        # Towel bar with a folded cloth on the near edge, away from
        # the two stair landings and out of the way of the floor arrows.
        for u in (-17,17):
            f.bar((u,28,25),(u,32,25),.94)
        f.bar((-18,32,25),(18,32,25),1)
        left=-15 if j==1 else 2
        cloth='sage' if j==1 else 'seat'
        f.slab(left,31,7,left+12,33,26,cloth)
        f.slab(left,33,9,left+12,33.4,10,'paper',omit=(0,1,2,4,5))


def _laundry(s,x,y,j):
    # A shallow laundry line replaces the computer-rack facade at each
    # end of the fifth floor. The machines' raised rear controls are 7 HU
    # above sill level. The main window, previously covered to z115, is open.
    f=_Room(s,x+724*j,y-43*j,90*j,622)
    for u in (-39,0,39):
        s.prop('washer','models/props_interiors/washer.mdl',
               *f.pt(u,24,0),180 if j==1 else 0)
        f.solid(u-16,8,0,u+16,41,45)
        f.pipe((u,8,30),(u,4,30),(u,4,37),r=1.1)
    f.bar((-61,4,37),(61,4,37),1.5,'wr_zinc',6)
    for u in (-59,59):
        f.bar((u,0,37),(u,4,37),1.1)
    # The two mullions sit directly over the existing casement divisions.
    # Extend the sill edge over the water union.
    f.slab(-77,0,43,163,7,46,'wr_zinc',top='tile',omit=(2,))
    for u in (3,83):
        f.slab(u-1.5,0,46,u+1.5,2,121,'wc_metal',omit=(2,4,5))
    if j==1:
        _soap(f,137,3.5,46,'sage')


def _boiler(s,x,y):
    f=_Room(s,x-359,y-65,-90,622)
    # Steel wall boiler over a drained shelf. Keep the cup, tap recess and
    # pipework dark: this is not a button, nor a second campaign objective.
    f.solid(-32,0,0,32,29,84)
    f.slab(-32,0,0,32,24,5,'iron',omit=(2,4))
    f.slab(-32,0,5,32,28,29,'wr_zinc',omit=(2,))
    f.slab(-32,0,29,32,9,59,'iron',omit=(2,4,5))
    f.slab(-32,0,59,32,24,84,'wc_metal',omit=(2,))
    for u in (-32,30):
        f.slab(u,9,31,u+2,24,59,'wr_zinc',omit=(2,4,5))
    for u in (-15,15):
        f.lathe(u,9,53,[(0,2.5,'iron'),(2,2.5,'wr_zinc'),(3,1.2,'silver'),
                        (8,1.2,'silver')],6)
        f.bar((u,16,53),(u,16,49),1.4,'silver',6)
        f.slab(u-1,12,54,u+1,17,56,'black')
    f.slab(-32,9,29,32,29,31,'iron',omit=(2,4))
    for u in range(-29,30,4):
        f.slab(u,11,31,u+2,28,32,'wr_zinc',omit=(4,))
    for z in (8,11,14):
        f.slab(-24,28,z,24,28.6,z+1,'iron',omit=(2,))
    f.pipe((-32,5,21),(-37,5,21),(-37,5,0),mat='wr_zinc',r=1.5)
    f.pipe((25,5,84),(25,5,95),(25,0,95),mat='iron')
    # Reusable vacuum flask left to fill. No interactive emblem.
    f.lathe(-15,17,32,[(0,4,'iron'),(2,4,'silver'),(12,4,'sage'),
                       (14,2.4,'wr_zinc'),(15,2.4,'silver'),(15,1.7,'iron')],8,
            vertical=True)
    f.pipe((-18,17,42),(-21,17,42),(-21,17,36),(-18,17,36),mat='iron')


def _reading(s,x,y):
    # The original desk sat in the middle of the path from the fifth-floor
    # landing. Shift the entire kit west, including the book and its support.
    f=_Room(s,x+_TABLE_X,y+_TABLE_Y,0,622)
    f.solid(-54,-34,0,54,34,41)
    s.prop('chair','models/props_interiors/chair_office2.mdl',*f.pt(1,-49,0),81)
    s.prop('clipboard','models/props_interiors/clipboard01.mdl',*f.pt(-7,-16,41),73)
    s.prop('mug','models/props/cs_office/coffee_mug.mdl',*f.pt(-25,-9,41),163)
    f.lathe(-34,12,41,[(0,6,'black'),(1,6,'sage'),(2,2,'sage')],8,vertical=True)
    f.pipe((-34,12,43),(-38,12,58),(-24,6,68),mat='iron',r=1)
    f.lathe(-24,6,61,[(0,5.5,'deskwhite'),(1,5.5,'iron'),(6,2.4,'sage'),
                      (8,2.4,'iron')],8,vertical=True)
    f.slab(-66,-68,12,-64,-62,18,'deskwhite',omit=(0,))
    f.pipe((-37,14,42),(-54,9,42),(-56,6,41),(-58,-2,22),
           (-59,-14,6),(-60,-28,1),(-62,-48,2),(-63,-63,9),
           (-63,-65,15),(-65,-65,15),mat='black',r=.64)


def _replace(s,x,y):
    f=_Room(s,x,y,0,310)
    take=set()
    cubbies=0
    for o in s.boxes:
        if o.group!='zy':
            continue
        a,c,z,A,C,H=o.b
        l,b,r,t=a-x,c-y,A-x,C-y
        # Prevent the BSP's distant-prop optimization from collapsing the
        # ladder stiles, desk edges and wardrobe sides to two planar faces.
        loft=310<=z and H<=398 and 238<=abs(l)<=496 and 103<=abs(b)<=144
        desk=(z in (466,622,778,501,657,813) and 404<=abs(l)<=546
              and 174<=abs(b)<=224 and H-z in (5,35))
        if (loft or desk) and decoration(o):
            o.full=True
            o.scale_lip=False
        if z==314 and 'xdu/scare_lv_rungs' in o.mats:
            _ladder(f,l,b,r,t)
        elif z==386 and 'xdu/bedrail' in o.mats:
            _rail(f,l,b,r,t)
        elif z==386 and 'xdu/lv_tick' in o.mats:
            _pillow(f,o,l,b,r,t)
            continue
        elif z==340 and any('xdu/lv_cubby' in m for m in o.mats):
            _study(f,l,b,r,cubbies)
            cubbies+=1
            o.mats=['xdu/wr_oak']*6
            continue
        elif z==310 and 'xdu/washbasin' in o.mats:
            o.mats[5]='xdu/deskwhite'
            continue
        elif z==364 and H==366 and 'xdu/birch' in o.mats and r-l==45:
            pass
        elif z==622 and H==737 and any(m.startswith('xdu/rack') for m in o.mats):
            pass
        elif z==499 and r-l==184 and 'xdu/silver' in o.mats:
            pass
        elif z==502 and H==516 and r-l==4 and 'xdu/iron' in o.mats:
            pass
        elif (z in (622,656) and -54<=l and r<=54 and -34<=b and t<=34
              and H in (656,663) and set(o.mats)<={'xdu/birch','xdu/wood'}):
            o.b=(a+_TABLE_X,c+_TABLE_Y,z,A+_TABLE_X,C+_TABLE_Y,H)
            o.full=True
            continue
        else:
            continue
        take.add(id(o))
    s.boxes[:]=[o for o in s.boxes if id(o) not in take]
    for p in s.props:
        if (p.get('_group')=='zy' and p['kind']=='books'
                and tuple(p['origin'])==(x+17,y,663)):
            p['origin']=[x+_TABLE_X+17,y+_TABLE_Y,663]
    for z in (466,622,778):
        for j in (-1,1):
            f=_Room(s,x+j*475,y+j*199,0,z)
            f.solid(-71,-25,0,71,25,40)
    return dict(removed=len(take),beds=cubbies)


def install(s):
    """Apply to the chapter-12 sector only, after shop_depth, before routing."""
    if s.chapter!=12 or 'zy' not in s.ch.active:
        return {}
    if hasattr(s,'zhuyuan_detail'):
        return s.zhuyuan_detail
    x,y,_,_=s.cores['zy']
    previous=s.group,s.tier
    nf,nb,np=len(s.surfaces),len(s.boxes),len(s.props)
    try:
        s.group,s.tier='zhuyuan_detail',0
        result=_replace(s,x,y)
        _reading(s,x,y)
        _washing_bays(s,x,y)
        _boiler(s,x,y)
        for j in (-1,1):
            _laundry(s,x,y,j)
    finally:
        s.group,s.tier=previous
    new=s.surfaces[nf:]
    if hasattr(s,'geometry'):
        s.geometry.extend((p,m) for _,_,p,m in new)
    s.zhuyuan_detail=dict(result,facets=len(new),boxes=len(s.boxes)-nb,props=len(s.props)-np)
    return s.zhuyuan_detail

