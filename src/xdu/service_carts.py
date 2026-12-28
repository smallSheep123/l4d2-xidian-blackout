"""Small stationary service equipment on three campus forecourts.

These are imagined dressing, anchored to surveyed paving in campus HU.
Only the loaded volumes are solid. Caster forks, cloth, bent tubing and
short traces on the three pavements are render-only.
"""
from math import cos, sin, tau
from source import HIDE
from . import uv
from .floor_tools import Frame


# Centre in the atlas, worn patch (half-width, depth, offset), wheel centres.
# The linen cart sits at the east end of its patch, clear of the footpath.
_SITES = {
    4:  (32110, -9422, 85, 39, 0, (16, -2, 22, 12)),
    12: (38234, 46990, 63, 35, -32, (1, 0, 14, 22)),
    13: (22622, 40171, 47, 38, 0, (-3, -3, 20, 12)),
}
_Z = 1.68                      # top of rd_slab, rd_court and rd_tile
_STEEL = 'svc_steel'
_RIM = 'wr_zinc'
_TIRE = 'd7_tread'


def _rim(x,y,a,b,z,c=1):
    """Counterclockwise horizontal section, mitred corners."""
    return [(x+u,y+v,z) for u,v in (
        (c-a,-b),(a-c,-b),(a,c-b),(a,b-c),
        (a-c,b),(c-a,b),(-a,b-c),(-a,c-b))]


class _Bench(Frame):
    def __init__(self,s):
        self.s=s
        X,Y,w,d,dx,axles=_SITES[s.chapter]
        self.x=X-s.campus_origin[0]
        self.y=Y-s.campus_origin[1]
        s.skin(*self.at(dx-w,-d,1),*self.at(dx+w,d,2),
               f'scare_svc_track{s.chapter}',faces=(5,),mode='fit')
        x,y,a,b=axles
        for i in (-1,1):
            for j in (-1,1):
                self.wheel(x+a*i,y+b*j,i,j)

    def sheet(self,q,m):
        self.s.facet(tuple(self.at(*p) for p in q),m)

    def join(self,a,b,m):
        for i in range(len(a)):
            self.sheet([a[i-1],b[i-1],b[i],a[i]],m)

    def body(self,a,b,m,top=None):
        self.sheet(a,m)
        self.join(a,b,m)
        self.sheet(b[::-1],top or m)

    def tray(self,x,y,a,b,z,h,m,top=None,c=1):
        self.body(_rim(x,y,a,b,z,c),_rim(x,y,a,b,h,c),m,top)

    def bend(self,path,r,axis,m=_STEEL,n=6):
        """Continuous bent tube in a plane normal to axis, with capped ends."""
        prev=None
        for i,p in enumerate(path):
            d=uv.unit(uv.sub(path[min(i+1,len(path)-1)],path[max(i-1,0)]))
            v=uv.unit(uv.cross(d,axis))
            u=uv.cross(v,d)
            row=[]
            for k in range(n):
                angle=tau*(k+.5)/n
                row.append(tuple(x+r*(a*cos(angle)+b*sin(angle))
                                 for x,a,b in zip(p,u,v)))
            if prev is None:self.sheet(row,m)
            else:self.join(prev,row,m)
            prev=row
        self.sheet(prev[::-1],m)

    def wheel(self,x,y,i,j):
        # A cast tyre, silver pressed hub, two tapered fork cheeks and a
        # swivel block. Front pair have slewed a little at the last turn.
        theta=.29*j if i>0 else 0
        u,v=cos(theta),sin(theta)
        def axle(a,b,h):return (x+a*u-b*v,y+a*v+b*u,_Z+h)
        r=3.25
        outer=j
        self.bend([axle(0,-1.32,r),axle(0,1.32,r)],
                  r/cos(tau/24),(u,v,0),_TIRE,12)
        self.bend([axle(0,1.25*outer,r),axle(0,1.62*outer,r)],
                  1.86,(u,v,0),_RIM,6)
        for side in (-1,1):
            def cheek(b):
                return [axle(t,b,h) for t,h in
                        ((-1.12,2.7),(-.7,7.7),(2.2,7.7),(.89,2.7))]
            self.body(cheek(side*1.7-.24),cheek(side*1.7+.24),_STEEL)
        self.bend([axle(0,outer*1.82,r+.22),axle(0,outer*2.26,r+.22)],
                  .73,(u,v,0),'wc_metal',6)
        self.box(x-2,y-2,9,x+2,y+2,11,'wc_metal')
        if j>0:
            self.rail(axle(.8,0,7.6),axle(4.4,0,6.15),.66,_RIM,4)
            self.rail(axle(4.4,-1.1,6.15),axle(4.4,1.1,6.15),.85,_TIRE,4)


def _meals(f):
    # Insulated hot box, sliding cupboard panels and pressed-steel lips.
    f.tray(16,-2,30,17,10,13,_TIRE,_RIM,2)
    f.solid(-12,-18,13,44,14,44,_STEEL)
    f.tray(16,-2,29.5,17,43.6,46,_STEEL,_RIM,2)
    for x in (2,29):
        f.box(x-13,14,14,x+13,15,42,_STEEL,{3:'svc_hatch'},True)
        for a in (-3,3):
            f.rail((x+a,14.9,37),(x+a,17,37),.55,_RIM)
        f.rail((x-3.45,17,37),(x+3.45,17,37),.67,'wc_metal',4)
    # Short locking pedal under the front lip, nose plate over its joint.
    f.box(12,13,8,20,20,11,_RIM)
    f.box(11,18,11,21,22,12,_TIRE)
    for x in (13,16,19):f.rail((x,18,12),(x,22,12),.31,_RIM,4)
    # Wrap-around push bar and the bent drain cock of the water bath.
    f.bend([(44,-15,39),(50,-15,42),(52,-13,43),
            (52,9,43),(50,11,42),(44,11,39)],1.1,
           uv.unit((-.5,0,1)))
    f.rail((52,-8,43),(52,4,43),1.34,_TIRE,8)
    f.bend([(43.8,5,19),(47,5,19),(48,5,18),(48,5,15)],1.05,uv.Y,_RIM)
    f.rail((46,5,19),(46,5,22),.77,'wc_metal',4)
    f.rail((46,2,22),(46,8,22),.76,'svc_oxide',4)
    # GN pan lids with raised rims and bent strap grips.
    for x in (-2,13):
        f.tray(x,-2,7.3,14,46,47.1,'wc_metal')
        f.body(_rim(x,-2,7,13.75,47,1.4),_rim(x,-2,6,12.6,48.6,2),_STEEL)
        f.bend([(x,-6,48.5),(x,-5.6,50.4),(x,-4.8,50.8),
                (x,.8,50.8),(x,1.6,50.4),(x,2,48.5)],.59,uv.X,_RIM,4)
    # A round double-wall soup carrier, crimped collar, black lid knob.
    def ring(r,z):
        return [(32+r*cos(tau*i/12),-2+r*sin(tau*i/12),z) for i in range(12)]
    prev=ring(9.25,46)
    for h,r,m in ((47,9.8,_RIM),(60,9.8,_STEEL),(60.6,10.3,_RIM),
                  (61.5,10.3,'wc_metal'),(62.3,10.4,_STEEL),(63.7,6.3,_STEEL)):
        row=ring(r,h)
        f.join(prev,row,m)
        prev=row
    f.sheet(prev[::-1],_STEEL)
    f.bend([(32,-2,63.5),(32,-2,65.5)],2,uv.X,_TIRE,8)
    for dy in (-1,1):
        f.bend([(28,-2+9*dy,58),(28,-2+12*dy,58),
                (36,-2+12*dy,58),(36,-2+9*dy,58)],.71,uv.Z,_RIM,4)

    # Three returned produce crates left upside down to dry. Distinct
    # pressed rims and vertical corner bars, genuinely perforated side walls.
    for k,(x,y) in enumerate(((-43,5),(-44,6),(-42,5))):
        z=2+11*k
        m='svc_sage' if k<2 else 'svc_oxide'
        f.tray(x,y,15,10,z-.3,z+1.5,m)
        f.tray(x,y,14,9,z+9.8,z+11,m,c=1.4)
        for a in (-14,12):
            for b in (-9,7):
                f.box(x+a,y+b,z+1,x+a+2,y+b+2,z+10,m)
        f.s.skin(*f.at(x-13,y-8,z+1),*f.at(x+13,y+8,z+10),
                 'scare_svc_slots' if k<2 else 'scare_svc_vents',
                 faces=(0,1,2,3),mode='fit')
    for x in (-52,-47,-42,-37,-32):
        f.rail((x,-3,35),(x,13,35),.56,'svc_oxide',4)
    for y in (1,9):
        f.rail((-55,y,35),(-29,y,35),.56,'svc_oxide',4)
    f.solid(-56,-3,2,-30,13,35,HIDE)


def _laundry(f):
    # Galvanised frame set across the walk. The empty duck bag is hung
    # from the two end bows, so it slumps between them. Both sides of its
    # lip, the lining and the canvas floor are visible from eye level.
    f.tray(1,0,17,26,10,12,'wc_metal',_RIM,c=2)
    f.solid(-14,-24,10,16,24,46,HIDE)
    for y in (-25,25):
        f.bend([(-15,y,11),(-15,y,48),(-14,y,50),(-12,y,51),
                (14,y,51),(16,y,50),(17,y,48),(17,y,11)],1.06,uv.Y)
        f.rail((-12,y,51),(14,y,51),1.35,_TIRE,6)
    sections=[]
    for a,b,z,dip in ((13,22,13,0),(14.6,24,46,4.6),
                      (15.4,24.6,49,4.8),(14.4,23.6,49.4,4.8),
                      (13.6,23.2,46,4.6),(12,21,15,0)):
        ring=[]
        for u,v,l in ((-.88,-1,0),(.88,-1,0),(1,-.90,.09),(.98,-.36,.74),
                      (.92,.08,1),(.99,.56,.53),(1,.90,.12),(.88,1,0),
                      (-.88,1,0),(-1,.9,.12),(-.96,.18,.85),(-.98,-.5,.61),(-1,-.9,.08)):
            ring.append((1+u*a,v*b,z-l*dip))
        sections.append(ring)
    f.sheet(sections[0],'svc_duck')
    for a,b,m in zip(sections,sections[1:],
                     ('svc_duck','svc_tape','svc_tape','svc_lining','svc_lining')):
        f.join(a,b,m)
    f.sheet(sections[-1][::-1],'svc_lining')
    # Folding stays, rivets and short webbing loops at the end handles.
    for side in (-1,1):
        x=1+16*side
        f.rail((x,-24,12),(x,24,44),.96,_RIM,5)
        f.rail((x+side,24,12),(x+side,-24,44),.94,_STEEL,5)
        f.bend([(x,0,28),(x+side*2.3,0,28)],1.62,uv.Z,'wc_metal',8)
        for y in (-25,25):
            f.rail((x-4*side,y,51),(x-8*side,y,51),1.65,'svc_tape',6)
            f.box(min(x-5*side,x-7*side),y-1,45,
                  max(x-5*side,x-7*side),y+1,51,'svc_tape')
    # Rolled waterproof cover. Different end radii and a turned-down flap
    # break up the silhouette. Two dark webbing bands and metal clips.
    for y in (-19,19):
        f.rail((-15,y,44),(-15,y,51),1.1,_RIM)
    f.bend([(-15,-24,53),(-15,-17,52.8),(-15,4,52.35),
            (-15,19,53.1),(-15,24,53)],3.55,uv.X,'svc_sage',10)
    for y in (-17,17):
        f.bend([(-15,y-1.15,52.9),(-15,y+1.15,52.9)],3.91,uv.X,'wc_metal',10)
        f.box(-17,y-2,56,-13,y+2,57,_RIM)
    for y,j in ((-24,-1),(24,1)):
        f.bend([(-15,y,53),(-15,y+.36*j,53)],2.05,uv.X,'svc_lining',10)
        f.bend([(-15,y+.24*j,53),(-15,y+.58*j,53)],1.05,uv.X,_TIRE,8)
    # One pale, uncollected cloth caught under its folded end. Distort
    # both the outside and the return instead of placing an upright decal.
    rows=[]
    for x,z,shift in ((11,35,1.1),(13,47,0),(15.6,48.2,0),(18.4,47.3,0),
                      (19.5,37,0),(19.6,35,-.25),(19.9,32,-.9)):
        rows.append([(x+dx,y+shift,z+dz) for y,dx,dz in
                     ((-16,.6,1),(-14,-.14,.5),(-11,.72,0),(-8,-.24,-.4),(-6,.5,-.8))])
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        for k in range(4):
            q=(a[k],b[k],b[k+1],a[k+1])
            m='svc_sage' if i==4 else 'svc_tape'
            f.sheet(q,m)
            f.sheet(q[::-1],m)
    # Piped hem and two slipped canvas keepers at the frame pivots.
    for p,q in zip(rows[-1],rows[-1][1:]):
        f.rail(p,q,.26,'svc_tape',4)
    for side in (-1,1):
        x=1+side*16
        f.bend([(x-2*side,2,26),(x+2*side,2,26),
                (x+2*side,2,30),(x-2*side,2,30)],.69,uv.Y,'svc_tape',4)
        f.bend([(x+2*side,0,28),(x+side*3,0,28)],.88,uv.Z,_STEEL,6)


def _parcels(f):
    # Flatbed with a continuous rubber bumper, worn blue anti-slip deck,
    # hinge shoes and a folded telescoping rail under the flattened cartons.
    f.tray(-3,-3,25,16.5,10,12,_TIRE,c=2)
    f.tray(-3,-3,24.5,16,12,13.5,'svc_sage','svc_duck',2)
    for y in (-16,10):
        f.box(14,y-2,13,20,y+2,17,_RIM)
        f.bend([(17,y-2.2,15),(17,y+2.2,15)],1.3,uv.X,'wc_metal',6)
        f.rail((-5,y,14.8),(15,y,14.8),1.36,_STEEL,8)
        f.rail((-8,y,14.8),(-3,y,14.8),1.53,'wc_metal',6)
    f.bend([(-5,-16,14.8),(-19,-16,14.8),(-21,-15,14.8),
            (-22,-13,14.8),(-22,7,14.8),(-20,10,14.8),(-5,10,14.8)],
           1.09,uv.Z,_STEEL)
    f.rail((-22,-11,14.8),(-22,5,14.8),1.42,_TIRE,8)
    # Several courses of crushed double-wall board with scored returns.
    # The shorter pieces leave the grip and both hinges exposed.
    for i,(l,b,r,t) in enumerate((
            (-19,-17,13,12),(-18,-18,13,12),(-20,-15,12,10),(-20,-16,14,11),
            (-18,-15,14,11),(-17,-14,12,11),(-19,-16,13,12),(-19,-15,13,10),
            (-16,-14,11,11),(-17,-13,12,10),(-17,-14,12,10),(-18,-14,12,10))):
        z=16+i*1.25
        m=('svc_board','svc_kraft','svc_pulp','svc_kraft','svc_board')[i%5]
        a=_rim((l+r)/2,(b+t)/2,(r-l)/2,(t-b)/2,z,.84)
        c=_rim((l+r)/2,(b+t)/2,(r-l)/2-.31,(t-b)/2-.18,z+1.25,1.2)
        f.body(a,c,m)
    f.box(-17,-13,31,11,10,32,'svc_board',{5:'svc_label'},True)
    # Clouded lengths of old tape and torn-off white packing slips over
    # folded edges. Leave the separate courses visible at both corners.
    for l,r,t,z,m in ((-8,-3,12,16,'svc_tape'),(-4,4,11,19.75,'svc_board'),
                      (-9,-1,12,23.5,'svc_kraft'),(-5,1,11,26,'svc_tape')):
        f.body([(l,t-.5,z),(r,t-.5,z),(r,t+.18,z),(l,t+.18,z)],
               [(l+.36,t-.7,z+1.3),(r-.5,t-.7,z+1.3),
                (r-.5,t+.08,z+1.3),(l+.36,t+.08,z+1.3)],m)
    for y in (-9,3):
        f.bend([(-18.8,y,21.2),(-20.2,y,20.7),(-20.35,y,19.4),
                (-19.2,y,19.15)],.49,uv.Y,'svc_board',4)
    f.solid(-26,-18,10,21,12,13,HIDE)
    f.solid(-18,-15,13,12,10,32,HIDE)
    # Bound bale with springy, bent PET band draped over the front.
    for x in (-12,6):
        f.bend([(x,-16.9,16),(x,-18.35,17.4),(x,-16.8,26.8),(x,-13.5,32.25),
                (x,10.35,32.25),(x,12.35,25),(x,12.35,16),(x,-17,16)],
               .79,uv.X,'svc_sage',4)
        f.box(x-1,1,32,x+1,4,33,'wc_metal')
    f.bend([(6,1,32.54),(6,9,33.8),(6,14,31.8),(6.3,18,27.7),
            (6.7,19,20),(6.8,18.4,15.8),(7,16,14),(7,14,14)],
           .69,uv.X,'svc_sage',4)

    # A slumped second stack at the foot of the truck. One scored flap
    # stands proud. A cut band has sprung open on the paving beside it.
    for i in range(4):
        f.tray(34+i%2,1-i*.65,9.5,13.5,1.72+i*1.18,2.9+i*1.18,
               ('svc_pulp','svc_board')[i%2])
    f.solid(25,-12,2,43,12,6,HIDE)
    f.bend([(35,-11,6.7),(35,7,6.76),(35,13,5.68),
            (35,14.3,2.8),(34,16.4,2.38),(30,23,2.38),
            (24,25,3.4),(20,23,4.4),(17,18,2.42)],.65,uv.Z,'svc_tape',4)
    a=[(26,-12,6.42),(26,11,6.42),(33,10,9.6),(33,-12,10.2)]
    b=[(x,y,z+.52) for x,y,z in a]
    f.body(a[::-1],b[::-1],'svc_kraft')


def install(s):
    if s.chapter not in _SITES or any(o.group=='service_carts' for o in s.boxes):
        return
    # A northern cut may end before the cart's surveyed street.
    x,y,*_=_SITES[s.chapter]
    l,b,r,t=s.bounds
    if not (l<x-s.campus_origin[0]<r and b<y-s.campus_origin[1]<t):return
    old=s.group,s.tier
    s.group,s.tier='service_carts',0
    try:
        {4:_meals,12:_laundry,13:_parcels}[s.chapter](_Bench(s))
    finally:
        s.group,s.tier=old


def paints():
    """Brushed sheet metal, distressed duck, kraft board and tyre grime."""
    import numpy as np
    from PIL import Image,ImageDraw,ImageFilter
    rng=np.random.default_rng(57231)

    def grit(size,amp=6):
        w,h=size
        noise=rng.normal(0,amp,(h,w))
        for n,k in ((7,.88),(38,.56)):
            tile=Image.fromarray(rng.normal(0,amp*k,(n,n)).astype('float32'))
            noise+=np.asarray(tile.resize((w,h),Image.Resampling.BICUBIC))
        return noise

    def worn(im,amp=6):
        arr=np.asarray(im).astype(float)
        arr[:,:,:3]+=grit(im.size,amp)[...,None]
        return Image.fromarray(np.clip(arr,0,255).astype('uint8'))

    def satin(w,h):
        v,u=np.indices((h,w))
        marks=grit((w,h),4.8)+np.repeat(rng.normal(0,3.4,(h,1)),w,axis=1)
        marks+=6*np.cos(u*.093+v*.001)+3*np.sin(v*.056)
        arr=np.array((133,141,139))+marks[...,None]
        return Image.fromarray(np.clip(arr,0,255).astype('uint8'))

    yield _STEEL,satin(512,512)
    for m,c in (('svc_sage',(58,88,87)),('svc_oxide',(124,91,65)),
                ('svc_kraft',(133,104,74)),('svc_board',(107,82,59)),
                ('svc_pulp',(155,133,98))):
        yield m,worn(Image.new('RGB',(256,256),c),7)
    for m,c in (('svc_duck',(57,71,79)),('svc_lining',(81,90,87)),
                ('svc_tape',(158,152,129))):
        v,u=np.indices((512,512))
        fleck=grit((512,512),5)+((v+u)%2-.5)*6
        fleck+=6*np.sin(.29*u+np.cos(v*.104))+3*np.sin(.46*v)
        yield m,Image.fromarray(np.clip(c+fleck[...,None],0,255).astype('uint8'))

    # Finger-polished top edge, shadow around a pressed panel and louvres.
    im=satin(256,256)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((3,3,252,252),6,outline=(60,65,62),width=6)
    d.rounded_rectangle((9,9,246,246),4,outline=(179,182,174),width=3)
    for y in range(158,222,14):
        d.rounded_rectangle((37,y,219,y+7),3,(66,72,71))
        d.rounded_rectangle((37,y-2,219,y+1),2,(186,188,180))
    for x in (20,235):
        for y in (22,234):
            d.ellipse((x-4,y-4,x+4,y+4),(86,90,86))
            d.line((x-2,y-3,x+3,y-3),(206,202,193),2)
    for _ in range(35):
        x=int(rng.integers(14,230));y=int(rng.integers(116,238))
        d.line((x,y,min(241,x+int(rng.integers(3,27))),y-2),(102,114,109))
    yield 'svc_hatch',worn(im,3.7)

    # The slots are cut out of the sheet; the player can see the opposite
    # wall of the basket and the overhanging rim through these openings.
    for m,c in (('scare_svc_slots',(63,93,90)),('scare_svc_vents',(127,94,66))):
        im=Image.new('RGBA',(256,128),c)
        d=ImageDraw.Draw(im)
        low=tuple(k-21 for k in c)
        high=tuple(k+22 for k in c)
        for x in (5,74,176,246):
            d.rectangle((x,0,x+6,127),low)
            d.line((x,0,x,127),high,3)
        def slot(q,r):
            x,y,X,Y=q
            d.rounded_rectangle((x-2,y-3,X+2,Y+3),r,high)
            d.rounded_rectangle((x-2,y-3,X+2,Y),r,low)
            d.rounded_rectangle(q,r,(*low,0))
        slot((93,72,162,96),9)
        for x in (18,36,54,89,108,127,146,190,208,226):
            for y in ((13,64) if x<72 or x>180 else (13,)):
                slot((x,y,x+10,y+36),4)
        yield m,worn(im,5.5)

    # A misaligned shipping label torn back along a scored top flap.
    im=Image.new('RGB',(256,256),(132,101,70))
    d=ImageDraw.Draw(im)
    d.rectangle((0,108,255,147),(151,126,84))
    d.line((0,126,255,126),(82,63,45),3)
    d.rectangle((18,2,234,253),outline=(109,84,61),width=3)
    d.polygon([(70,34),(188,29),(191,111),(181,108),(152,142),
               (163,157),(139,169),(74,164)],(182,177,151))
    for y in (49,54,63,77,81,136,139):
        d.line((83,y,144,y-3),(117,115,102),2)
    for x in range(90,158,4):
        d.line((x,94,x+1,121),(64,62,55),int(rng.integers(1,4)))
    yield 'svc_label',worn(im,7)

    # Stippled tread and contact patches, one fitted pass over each court.
    # No part follows the player's route or points towards an objective.
    for ch,(_,_,w,h,offset,(cx,cy,a,b)) in _SITES.items():
        size=(512,256)
        def p(x,y):
            return (round((w+x-offset)*256/w),round((h-y)*128/h))
        mask=Image.new('L',size,0)
        d=ImageDraw.Draw(mask)
        def smudge(x,y,A,B,t):
            d.ellipse((*p(x-A,y+B),*p(x+A,y-B)),t)
        smudge(cx,cy,a+4,b+4,76)
        if ch==4:smudge(-43,5,16,10,97)
        if ch==13:smudge(34,0,11,13,100)
        for i in (-1,1):
            for j in (-1,1):
                x,y=cx+i*a,cy+j*b
                if i==(-1 if ch==12 else 1):
                    dx,dy={4:(43,10),12:(-68,-10),13:(22,12)}[ch]
                    q=[p(x+dx*t/20,y+dy*(t/20)**2) for t in range(21)]
                    for k in range(20):
                        d.line(q[k:k+2],(172-7*k),max(2,round(560/w)-k//4))
                smudge(x,y,4,3,246)
        gray=np.asarray(mask.filter(ImageFilter.GaussianBlur(1.53))).astype(float)
        worn_through=(gray+rng.normal(0,38,gray.shape)>103)&(gray>5)
        base={4:(76,73,64),12:(71,69,63),13:(72,66,60)}[ch]
        rgb=np.clip(base+(grit(size,6)-gray*.16)[...,None],0,255)
        pixels=np.dstack((rgb,worn_through*255)).astype('uint8')
        yield f'scare_svc_track{ch}',Image.fromarray(pixels)


