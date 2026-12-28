"""Changing rooms, life guard station and the old west pool's towel counter.

The training hall photograph shows a raised chair beside the wall.
The exact station, colours, wear, loan baskets and fixtures in the
west gate passage are interpretations for the evacuation setting.
"""
from math import cos,sin,tau
from PIL import Image,ImageDraw
from source import HIDE,mat
from .fixtures import rod


def paints():
    from furniture import Face
    from .basins import texture
    yield 'nt_float',texture((205,82,32),8214)
    yield 'nt_caddy',texture((79,117,113),4928)
    # Suspended metal-backed acoustic rafts. The actual plenum is visible
    # in the spaces between the separate rows and over a missing panel.
    for slot in range(2):
        panel=Face(768,288,'#343d40')
        panel.rng.seed(201+slot)
        for i in range(6):
            for j in range(3):
                u,v=i*128,j*96
                tint=panel.rng.randint(-7,6)
                panel.box((u+3,v+3,u+125,v+93),(147+tint,154+tint,148+tint))
                panel.line((u+3,v+92,u+3,v+3,u+125,v+3),'#b5b9ad',2)
                for x in range(u+10,u+122,5):
                    for y in range(v+10,v+90,5):
                        panel.box((x,y,x+1,y+1),'#677171')
                if slot and (i,j) in ((1,1),(0,1),(0,2)):
                    for _ in range(26):
                        a,b=panel.rng.randrange(35,82),panel.rng.randrange(8,27)
                        panel.oval((128-a,187-b,128+a,187+b),(68,62,41,7))
        yield 'nt_raft'+str(slot),panel.result((512,256),4)
    # Rubber runner with actual openings. Water and floor grout remain
    # visible through the slots. A few worn ribs have chipped corners.
    im=Image.new('RGBA',(512,128),(51,72,68,0))
    d=ImageDraw.Draw(im)
    for i in range(32):
        x=i*16
        d.rectangle((x+1,1,x+11,126),'#375956')
        d.line((x+2,1,x+2,126),'#729087',2)
        d.line((x+10,1,x+10,126),'#20383a',2)
        for y in range(3,124,6):
            d.line((x+4,y,x+8,y),'#4e7168',2)
        if i in (2,16,23):
            d.polygon(((x,0),(x+12,0),(x+6,22-i%12)),(55,89,86,0))
    for y in (5,41,79,119):
        d.line((0,y,511,y),'#324748',5)
        d.line((0,y,511,y),'#62857e',2)
    yield 'scare_nt_runner',im
    # The lattice casts a different silhouette through each side of
    # the real open tubs. Their lip, foot and handle are separate pieces.
    im=Image.new('RGBA',(128,64),'#506e6a')
    d=ImageDraw.Draw(im)
    for x in range(5,122,10):
        for y in (7,35):
            d.rounded_rectangle((x,y,x+7,y+22),3,fill=(52,69,68,0))
            d.line((x+1,y+23,x+6,y+23),'#8da49b',1)
    yield 'scare_nt_lattice',im
    face=Face(340,108,'#284348')
    face.d.rounded_rectangle((5,5,334,102),radius=9,outline='#babdaa',width=3)
    face.label(169,53,'浴篮借还',61,'#e6e3ca')
    for x in (17,322):
        face.oval((x-4,49,x+4,57),'#171f23')
    yield 'nt_returns',face.result((256,64))
    sheet=Face(232,308,'#c8c2a6')
    sheet.label(116,32,'借 还 记 录',22,'#444f4d','regular')
    for x in (14,69,130,191,217):
        sheet.line((x,60,x,282),'#666954',2)
    for y in range(60,283,20):
        sheet.line((14,y,217,y),'#666954',2)
    for x,y,v in ((36,71,'17'),(35,92,'03'),(35,110,'31'),(35,132,'25'),(35,153,'26')):
        sheet.label(x,y,v,18,'#404857','hand')
        sheet.line((78,y+1,83,y+7,99,y-7),'#394753',2)
        if y<120:sheet.line((151,y+3,155,y+7,169,y-5),'#394753',2)
    yield 'nt_loanbook',sheet.result((128,256)).transpose(Image.Transpose.ROTATE_90)


def _piece(s,x,y,z,X,Y,Z,key,**kw):
    item=s.box(x,y,z,X,Y,Z,key,**kw)
    item.full=item.visual_only=True
    item.scale_lip=False
    return item


def _chair(s):
    # The North side faces the approach from the changing rooms. The
    # chair faces the water and has a real through opening in the float.
    from .sector import site
    x,y=site(s,2,2912,-3094)
    def at(u,v,z):return x+u,y+v,z
    def piece(l,b,z,r,t,h,key):
        _piece(s,*at(l,b,z),*at(r,t,h),key)
    def tube(a,b,r,key='wr_zinc'):
        rod(s,at(*a),at(*b),r,key,6)
    s.box(*at(-17,-18,5),*at(17,18,83),HIDE,structural=True)
    for i in (-1,1):
        for j in (-1,1):
            piece(18*i-3,20*j-3,5,18*i+3,20*j+3,7,'rb_gasket')
            tube((18*i,20*j,6.8),(13*i,12*j,72),1.9)
        tube((17*i,-18,23),(17*i,18,23),1.22)
        # A surface-mounted grab rail above each end of the seat.
        tube((14*i,-10,75),(14*i,-10,86),1.27)
        tube((14*i,-10,86),(14*i,15,86),1.27)
        piece(14*i-2,-12,84,14*i+2,-8,88,'wr_zinc')
    for z in (16,29,42,55):
        span=round(18-5*(z-7)/65)
        v=round(-20+8*(z-7)/65)
        piece(-span,v-3,z-2,span,v+3,z,'wr_zinc')
        piece(1-span,v-3,z,span-1,v+3,z+1,'rb_gasket')
    piece(-17,-17,71,17,17,75,'nt_pad')
    piece(-17,13,75,17,17,98,'nt_pad')
    piece(-17,13,98,17,17,100,'wr_zinc')
    piece(-16,17,75,16,20,78,'wr_zinc')
    for u in (-6,6):
        piece(u-1,20,74,u+1,29,77,'wr_zinc')
        piece(u-1,27,69,u+1,29,74,'iron')
    # Reflective canvas bands wrap around the orange foam body. Connect
    # the first and last radial rings by index, leaving no duplicate seam.
    loops=[]
    for i in range(20):
        a=i*tau/20
        loops.append([at((14+4*cos(j*tau/6))*cos(a),23+4*sin(j*tau/6),
                         58+(14+4*cos(j*tau/6))*sin(a)) for j in range(6)])
    for i,b in enumerate(loops):
        a=loops[i-1]
        for j in range(6):
            s.facet([a[j-1],b[j-1],b[j],a[j]],'nt_rim' if i%5==2 else 'nt_float')


def _rafts(s):
    # Soffit of the real pool: parallel groups of perforated panels in
    # the gaps above the light rows. Rest each end on a beam side,
    # 21 HU above the existing soffit lights. Leave their bulbs clear.
    from .sector import site
    for u in (440,840,1240,1640):
        for v0 in (-3856,-3672,-3488,-3304,-3120):
            x,y=site(s,2,u,v0)
            if (u,v0)==(440,-3672):
                for v in (-43,43):
                    _piece(s,x-179,y+v-2,482,x+179,y+v+2,489,'iron')
                continue
            damaged=(u,v0) in ((440,-3488),(1640,-3856))
            _piece(s,x-179,y-68,476,x+179,y+68,482,'wr_zinc',sides={
                4:'nt_raft1' if damaged else 'nt_raft0'},mode='fit')


def indoor(s):
    from .sector import site
    # Remap only actual pool returns, not the tiled locker bulkheads.
    for o in s.boxes:
        if o.group!='swim' or o.b[2] not in (-40,-63):continue
        key=mat('nt_matchwall' if o.b[2]==-63 else 'nt_classwall')
        for i in range(4):
            if o.mats[i]==mat('nt_wall'):o.mats[i]=key
    # Leave the crossing to the south steps free even when the NAV
    # routing runs between the original non-solid folding chairs.
    s.props[:]=[p for p in s.props if not
                (p.get('_group')=='swim' and p.get('kind')=='chair'
                 and tuple(p['origin'][:2]) in (site(s,2,3010,-4202),site(s,2,2912,-3094)))]
    _chair(s)
    _rafts(s)
    for idx,(x,y,k) in enumerate(((584,-4532,-1),(1520,-4532,-1),
                                  (1496,-2716,1),(560,-2716,1))):
        x,y=site(s,2,x,y)
        s.skin(x-96,y-5,5,x+96,y+5,6,'nt_grate',(5,),'channel')
        if idx in (0,2):
            u=x+(6 if idx==0 else -9)
            v=y+35*k
            s.skin(u-88,v-24,5,u+88,v+24,6,'scare_nt_runner',(5,),'fit')


def _counter(s,x,y):
    """Basket window in the old 336-HU through passage. Keep 212 HU open."""
    def tile(l,b,z,r,t,h,key,**kw):
        return _piece(s,x+l,y+b,z,x+r,y+t,h,key,**kw)
    def solid(l,b,z,r,t,h):
        s.box(x+l,y+b,z,x+r,y+t,h,HIDE,structural=True)
    # Facing east. The staff opening remains at the north end of the
    # counter. The metal rack is open to the existing glazing behind it.
    solid(-80,-122,2,-44,28,39)
    solid(-164,-122,2,-80,-110,113)
    solid(-164,-110,2,-140,20,91)
    tile(-79,-121,2,-46,27,8,'wr_skirt')
    tile(-79,-121,8,-46,27,36,'lv_clay')
    tile(-80,-122,36,-44,28,39,'wr_zinc',sides={5:'nt_rim'})
    for u in (-75,-55,-3,17):
        tile(-46,u-1,9,-45,u+1,35,'wr_zinc')
    tile(-46,-45,15,-44,-7,27,'iron',sides={1:'nt_returns'},mode='fit')
    tile(-164,-122,2,-80,-110,113,'wr_wet',sides={5:'wr_zinc'})
    for u in (-163,-141):
        for v in (-108,-45,18):
            tile(u-1,v-1,2,u+1,v+1,89,'wr_zinc')
    for z in (5,24,43,62):
        tile(-162,-109,z,-142,19,z+2,'iron')
    tile(-164,-109,89,-140,19,91,'iron')
    def tub(u,v,z,handle=False):
        # Hold the rim and perforated sides above the solid floor of
        # the basket. Stand it on the shelf rather than in the shelf.
        tile(u-9,v-13,z,u+9,v+13,z+1,'nt_caddy')
        for i in (-1,1):
            a=u+9*i
            b=v+12*i
            tile(a-1,v-11,z+1,a+1,v+11,z+10,'scare_nt_lattice',mode='fit')
            tile(u-10,b-1,z+1,u+10,b+1,z+10,'scare_nt_lattice',mode='fit')
            tile(a-1,v-11,z+10,a+1,v+11,z+12,'nt_caddy')
            tile(u-10,b-1,z+10,u+10,b+1,z+12,'nt_caddy')
            if handle:
                rod(s,(x+a,y+v,z+11),(x+a,y+v+3,z+21),.83,'wr_zinc',6)
        if handle:
            rod(s,(x+u-9,y+v+3,z+21),(x+u+9,y+v+3,z+21),.93,'iron',6)
    for row,z in enumerate((7,26,45,64)):
        for j,v in enumerate((-91,-61,-29,2)):
            if (row,j) in ((0,3),(1,1),(2,1),(2,2),(3,0),(3,3)):continue
            tub(-152,v,z)
    tub(-63,-77,39,True)
    # The borrowed-basket ledger and a pencil, well inside the counter.
    tile(-73,-27,39,-52,-10,40,'iron')
    tile(-72,-26,40,-53,-11,41,'nt_rim',sides={5:'nt_loanbook'},mode='fit')
    rod(s,(x-71,y-6,39.7),(x-59,y-4,39.7),.69,'wood',6)
    for v in (-101,11):
        tile(-159,v-2,91,-146,v+2,107,'wr_zinc')
    tile(-159,-105,107,-145,15,111,'iron')
    tile(-151,-87,105,-146,-12,107,'tube')
    s.pools.append((x-124,y-52,92,(62,71,61),141))


def outdoor(s):
    if getattr(s,'pool_counter',None):return
    from .basins import WEST
    dx,dy=s.campus_origin
    for o in s.boxes:
        if o.group!='twin_pools':continue
        l,b,z,r,t,h=o.b
        for i,key in enumerate(o.mats[:4]):
            if key==mat('nt_wall') and z==-29:
                o.mats[i]=mat('nt_oldwall')
            if key!=mat('tile') or z!=2 or h not in (36,43):continue
            # Wet line only on the faces pointing into either dry well.
            for L,B,R,T,*_ in WEST:
                u,v,x,y=L-dx,B-dy,R-dx,T-dy
                if ((i==1 and r==u or i==0 and l==x) and v<=b<t<=y or
                    (i==3 and t==v or i==2 and b==y) and u<=l<r<=x):
                    o.mats[i]=mat('nt_oldwall')
    old=s.group,s.tier
    try:
        s.group,s.tier='pool_counter',0
        s.pool_counter=(2016-dx,34644-dy)
        _counter(s,*s.pool_counter)
    finally:
        s.group,s.tier=old
