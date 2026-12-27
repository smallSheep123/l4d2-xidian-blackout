"""G block, chapter 10. Dress the existing upper-floor rooms in core-local HU.

The teaching equipment is an interpretation of the existing furnished plan.
No new room names, live devices, events, lights or changes to the two stairs.
"""
from source import HIDE
from .indoor_depth import _Bay
from .lakeside import _Frame


class _Station(_Frame, _Bay):
    """U across the work surface, V out towards the operator."""
    point = _Frame.pt

    def item(self, kind, model, u, v, z, yaw):
        self.s.prop(kind, 'models/props'+model+'.mdl', *self.pt(u,v,z), yaw)

    def solid(self, l, b, z, r, t, h):
        a, c, low = self.pt(l,b,z)
        A, C, high = self.pt(r,t,h)
        self.s.box(min(a,A),min(c,C),low,max(a,A),max(c,C),high,
                   HIDE,structural=True)

    def lead(self, *points, material='black', radius=.62):
        for a,b in zip(points,points[1:]):
            self.bar(a,b,radius,material,4)


def _writing_board(f, eraser):
    # The dry tray and edge trims fall within the 16 HU player clearance.
    # The room number on 3F starts above z124. Do not overlap it.
    for i in (-93,91):
        f.slab(i,0,55,i+2,5,120,'wr_zinc',omit=(2,))
    f.slab(-93,0,120,93,5,122,'wc_metal',omit=(2,))
    f.slab(-94,0,54,94,11,56,'wr_zinc',omit=(2,))
    f.slab(-94,10,56,94,11,57.5,'wc_metal',omit=(4,))
    if eraser:
        f.slab(-64,5,56,-56,9,58.5,'wr_oak',top='wr_skirt',omit=(4,))
        for u,v in ((-37,6),(-31,8)):
            f.slab(u,v,56,u+4,v+.83,56.9,'paper',omit=(4,))


def _breakout(s,x,y):
    # Two low meeting tables between the actual pairs of sofas. The centre
    # cross aisle, goal radius, stair landings and supply case stay clear.
    for j in (-1,1):
        f=_Station(s,x+j*832,y+j*186,0,310)
        f.item('coffee','/cs_office/table_coffee',0,0,0,90)
        f.solid(-32,-16,0,32,16,24)
        if j<0:
            f.item('clipboard','_interiors/clipboard01',-13,-4,24.08,23)
            f.item('mug','/cs_office/coffee_mug',19,7,24.08,-47)
            f.slab(-11,7,24.08,6,7.8,24.92,'blue',omit=(4,))
        else:
            f.item('filebox','/cs_office/file_box',14,3,24.08,-8)
            f.item('books','_interiors/books02',-15,5,24.08,-7)
            f.item('papers','_junk/garbage_newspaper001a',-60,-16,1.7,21)


def _computer(f, light):
    # The imported desk is 103.6 x 39.56, top 31.86. Keep the case on
    # the side opposite the mug, the mouse in front and the cables behind.
    B=f.slab
    m='wr_zinc' if light else 'wc_metal'
    B(-5,-12,0,5,11,23.5,m,omit=(3,4))
    B(-5.1,11,.2,5.1,12,23.5,'iron',omit=(2,))
    B(-4,12,17,4,12.7,21,'black',omit=(2,))
    B(-3.5,12.7,19.4,3.5,12.94,19.94,m,omit=(2,))
    for i in (2,3.5,5,6.5):
        B(-3.6,12,i,3.6,12.3,i+.72,'black',omit=(2,4))
    B(-2,12,11,2,12.5,12.5,'wc_metal',omit=(2,))
    # PCI bracket, cable strain relief and cable hooked around the back.
    B(-2,-13,6,2,-12,15,'black',omit=(3,))
    f.lead((0,-12.8,8),(0,-15,8),(-2,-16,2),(-6,-16,.74),
           (-23,-15,.74),(-28,-12,5),(-28,-6.3,14))


def _computing(s,x,y):
    for sign in (-1,1):
        for v in (-1,1):
            for k,u in enumerate((352,521)):
                # On the south desks the mugs are 32 HU west of the
                # monitor. Turn case and cable together on the north row.
                turn=0 if v<0 else 180
                f=_Station(s,x+u*sign,y+v*153,turn,466+31.86)
                # In local coordinates the keyboard is at (0,9) and
                # the monitor centre at (0,-7).
                _computer(_Station(s,x+u*sign-v*32,y+v*153,turn,466+31.86),
                          (sign==v)==bool(k))
                # Sheet-metal conduit at the rear of each desk. Do not
                # bridge the walkable gap between adjacent desks.
                f.slab(-46,-21,-11,46,-17.5,-4,'wc_metal')
                f.slab(-47,-22,-5,47,-17.5,-3,'wr_zinc')
                f.lead((-4,-6.3,13),(-4,-15,7),(3,-21,3),(4,-21.5,-3))


def _cabinet(f, width):
    # A shallow base unit under the counter, against the blank reverse
    # of the existing partition. Its footprint is also the collision.
    f.solid(-width,0,0,width,42,36)
    f.slab(-width+3,0,0,width-3,38,4,'iron',omit=(2,4))
    f.slab(-width,0,4,width,40,33,'wc_metal',omit=(2,5))
    f.slab(-width-1,0,33,width+1,43,36,'wr_zinc',top='deskwhite',omit=(2,))
    for j in range(4):
        u=-width+j*width/2
        f.slab(u+1,40,5,u+width/2-1,41,32,'wr_skirt',omit=(2,))
        f.slab(u+width/4-6,41,26,u+width/4+6,42,28,'wr_zinc',omit=(2,))
    # Cable trunk at the rear, with separate pairs of sockets.
    f.slab(-width,0,40,width,3,46,'wr_zinc',omit=(2,))
    for u in (-width+23,width-23):
        f.slab(u-9,3,40,u+9,4,46,'deskwhite',omit=(2,))
        for a in (u-4,u+4):
            f.slab(a-1.6,4,42,a+1.6,4.25,44,'iron',omit=(2,))


def _service(s,x,y):
    # One end handles printouts. The other has a chassis on its side,
    # with the cover removed, heat sink and ribbon boards still attached.
    f=_Station(s,x-683,y,90,466)
    _cabinet(f,101)
    f.item('printer','_interiors/printer',-62,23,36,180)
    f.item('filebox','/cs_office/file_box',65,15,36,90)
    f.item('clipboard','_interiors/clipboard01',28,28,36,103)
    for j in range(3):
        f.slab(-24+j,12,36+j,-8+j,34,37+j,'birch',top='paper',omit=(4,))
    f.lead((-75,9,40),(-75,6,43),(-81,4,43))
    f=_Station(s,x+683,y,-90,466)
    _cabinet(f,82)
    f.item('books','_interiors/books01',-62,22,36,60)
    f.item('desklamp','_interiors/lamp_table01',53,13,35.2,23)
    f.slab(-33,8,36,-5,33,37,'wc_metal',omit=(4,))
    for a in (-33,-6):
        f.slab(a,8,37,a+1,33,47,'wr_zinc',omit=(4,))
    for v in (8,32):
        f.slab(-32,v,37,-6,v+1,47,'iron',omit=(0,1,4))
    f.slab(-31,9,37,-7,31,38,'sage',omit=(4,))
    f.slab(-31,10,38,-24,20,46,'iron',omit=(4,))
    for u in (-22,-19,-16):
        f.slab(u,11,38,u+1,27,44,'sage',top='gold',omit=(4,))
    for v in (17,19,21,23,25):
        f.slab(-14,v,38,-8,v+1,42,'wr_zinc',omit=(4,))
    f.lead((-27,16,46),(-23,22,48),(-21,26,47),(-13,28,39),material='red')
    f.slab(3,9,36,31,34,37,'wc_metal',top='wr_zinc',omit=(4,))
    for u in (9,12,15,18):
        f.slab(u,14,37,u+1,25,37.18,'iron',omit=(4,))
    f.lead((52,7,37),(56,5,37),(60,5,43),(63,4,43))


def _demonstrator(s,x,y):
    # A tabletop antenna on a sliding rail, between the sixth-floor
    # partition and the filing cabinets. The layout is illustrative.
    f=_Station(s,x+683,y,-90,778)
    f.solid(-101,0,0,101,44,36)
    f.slab(-102,0,33,102,45,36,'iron',top='wr_oak',omit=(2,))
    for a in (-99,96):
        for b in (3,39):
            f.slab(a,b,0,a+3,b+3,33,'wc_metal',omit=(4,5))
        f.slab(a,6,6,a+3,39,9,'wc_metal',omit=(2,3))
    f.slab(-96,5,8,96,7,33,'wr_skirt',omit=(0,1,5))
    f.item('clipboard','_interiors/clipboard01',-75,28,36,-56)
    f.item('filebox','/cs_office/file_box',77,17,36,89)
    f.slab(-58,14,36,54,25,37.5,'wc_metal',omit=(4,))
    for u in (-22,37):
        f.slab(u-6,13,37.5,u+6,26,40,'wr_zinc',omit=(4,))
        f.bar((u,20,40),(u,20,59),1.33,'iron',6)
        f.slab(u-2,17.5,57,u+2,22.5,61,'wc_metal')
    f.bar((-55,20,59),(52,20,59),1.23,'wr_zinc',6)
    for u,length in ((-51,18),(-33,16),(-13,13),(3,13),(19,12),(44,11)):
        f.bar((u,20-length,59),(u,20+length,59),.86,'silver',6)
        f.slab(u-1.2,18.5,57.5,u+1.2,21.5,60.5,'black')
    f.slab(-49,29,36,-32,41,42,'iron',top='wc_metal',omit=(4,))
    f.lead((-33,20,58),(-29,20,55),(-24,20,49),(-24,20,41),
           (-30,28,37),(-38,30,39))


def _servers(s,x,y,level):
    # Original 70 x 122 equipment elevations. Give each working face
    # two stiles, a ventilated header and real support under the trays.
    for sign in (-1,1):
        for i,u in enumerate((-149,-57,57,149)):
            f=_Station(s,x+854*sign,y+u,sign*90,level)
            for edge in (-35,32):
                f.slab(edge,0,0,edge+3,3,122,'wc_metal',omit=(2,4))
            f.slab(-32,0,112,32,3,122,'iron',omit=(0,1,2))
            for h in (114,117,120):
                f.slab(-25,3,h,25,4,h+.9,'wc_metal',omit=(2,))
            for n in (0,4,9,14):
                h=1+n*7.8
                f.slab(-32,0,h,32,2,h+1,'wr_zinc',omit=(0,1,2))
            if (i+sign+(level==934))%3==0:
                f.lead((-27,1,103),(-27,6,103),(-27,7,82),(-18,9,64),
                       (-9,9,61),(-4,6,65),(-4,1,65),material='blue',radius=1.1)
        # Roof cable ladder supported from the ceiling, clear to 125 HU.
        f=_Station(s,x+886*sign,y,0,level)
        for edge in (-13,10):
            f.slab(edge,-181,126,edge+3,181,131,'wc_metal')
        for v in range(-171,172,38):
            f.slab(-10,v,126,10,v+3,128,'wr_zinc',omit=(0,1))
        for v in (-144,144):
            f.slab(-16,v,131,16,v+3,133,'wr_zinc')
            for u in (-12,12):
                f.bar((u,v+1,133),(u,v+1,140),.93)
        for u,m in ((-4,'black'),(4,'seat')):
            f.lead((u,-161,121),(u,-145,129),(u,145,129),(u,161,121),
                   material=m,radius=1.45)


def _instruments(s,x,y):
    for j in (-1,1):
        for k in (-1,1):
            # Preserve the existing oscilloscope and power-supply faces.
            # The two channels are separated at mid-height on the original.
            f=_Station(s,x+j*549-k*35,y+160*k,180 if k>0 else 0,974)
            for u in (-30,6,29):
                f.slab(u,0,0,u+1,1.7,30,'wc_metal',omit=(2,4))
            for z in (0,14.7,29.3):
                f.slab(-30,0,z,30,1.5,z+.7,'iron',omit=(2,))
            for u in (-26,26):
                f.slab(u-1,-21,30,u+1,-18,33,'wc_metal',omit=(4,))
            f.slab(-27,-21,33,27,-18,34,'iron')
            for u,m in ((15,'black'),(25,'red')):
                f.lathe(u,0,4,[(0,1.2,'iron'),(3,1.2,'iron'),(4,1,m)],6)
                f.lead((u,4,4),(u,6,4),(u-1,8,.71),(u-6,9,.71),
                       (u-8,6,.71),(u-14,5,.71),material=m)


def install(s):
    """After verge, before plan_course. Also accepts an exported local scene."""
    if s.chapter!=10 or 'g' not in s.ch.active:
        return {}
    if hasattr(s,'g_detail'):
        return s.g_detail
    x,y,_,_=s.cores['g']
    previous=s.group,s.tier
    nf,nb,np=len(s.surfaces),len(s.boxes),len(s.props)
    try:
        s.group,s.tier='g_detail',0
        _breakout(s,x,y)
        for z in (310,466,778,934):
            for j in (-1,1):
                _writing_board(_Station(s,x+j*667,y,j*90,z),j==-1 or z==310)
        _computing(s,x,y)
        _service(s,x,y)
        _demonstrator(s,x,y)
        for z in (622,934):
            _servers(s,x,y,z)
        _instruments(s,x,y)
    finally:
        s.group,s.tier=previous
    new=s.surfaces[nf:]
    if hasattr(s,'geometry'):
        s.geometry.extend((p,m) for _,_,p,m in new)
    s.g_detail=dict(facets=len(new),solids=len(s.boxes)-nb,props=len(s.props)-np)
    return s.g_detail
