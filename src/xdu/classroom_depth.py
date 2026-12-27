"""Near the working end of a desk. Chapter-local HU after indoor_depth.

Use the actual tops of the writing benches/reading tables as supports. Do
not add pickup-like items to the aisles, change a lectern or move collision.
"""
from math import cos, sin, tau

from source import collision_brush
from .lakeside import _Frame as _Base


class _Frame(_Base):
    """Suspended objects are also seen from below."""
    def box(self, l, b, z, r, t, h, key, top=None):
        super().box(l,b,z,r,t,h,key,top)
        if z<0:
            self.s.facet([self.pt(x,y,z) for x,y in ((l,b),(r,b),(r,t),(l,t))],key)


def _strip(f, pts, r, key):
    for a,b in zip(pts,pts[1:]):
        f.bar(a,b,r,key)


def _open(f, cloth='sage', folded=False):
    """Open binding. The two page blocks rise near the fold and curve back."""
    f.box(-10,-7.1,0,10,7.1,.28,cloth)
    for d in (-1,1):
        knots=[(.12,.8),(1.65,1.46),(6.5,1.25),(9.65,1.01)]
        for (l,z),(r,h) in zip(knots,knots[1:]):
            a,b=sorted([(l*d,z),(r*d,h)])
            x,z=a
            u,h=b
            f.s.facet([f.pt(x,-6.8,z),f.pt(x,6.8,z),
                       f.pt(u,6.8,h),f.pt(u,-6.8,h)],'paper')
            for y in (-6.8,6.8):
                p=[f.pt(x,y,.28),f.pt(x,y,z),f.pt(u,y,h),f.pt(u,y,.28)]
                f.s.facet(p if y<0 else p[::-1],'birch')
        p=[f.pt(d*9.65,y,z) for y,z in ((-6.8,.28),(-6.8,1.01),(6.8,1.01),(6.8,.28))]
        f.s.facet(p if d>0 else p[::-1],'birch')
        for i in range(6 if d<0 else 4):
            y=4.65-i*1.47
            x=(6.07,5.74,5.48,4.38,5.95,4.94)[i]
            f.bar((2.2*d,y,1.50),(x*d,y,1.50-(x-2.2)*.043),.105,'iron')
    if folded:
        # A couple of leaves lift and turn. Both faces of the curl are visible.
        for (u,h),(v,k) in zip(((0,.8),(2,2.5),(4.3,2.9)),((2,2.5),(4.3,2.9),(9,2.26))):
            p=[f.pt(u,-6.6,h),f.pt(u,6.6,h),f.pt(v,6.6,k),f.pt(v,-6.6,k)]
            f.s.facet(p,'paper')
            f.s.facet(p[::-1],'birch')
    else:
        f.bar((-6,-3,1.63),(-2.8,4,1.78),.32,'seat',6)
        f.bar((-6.4,-3.9,1.55),(-6,-3,1.63),.28,'silver')
    f.box(-.57,-8.35,.34,.48,-5.8,.55,'red')


def _laptop(f, torn=False):
    f.box(-7.6,-5,0,7.6,5,.89,'iron','ws_metal')
    f.box(-6.85,-1,.89,6.85,4,.97,'black')
    f.box(-2.55,-4.6,.89,2.55,-1.4,.96,'iron')
    for j in range(5):
        y=-.83+j*.97
        f.s.facet([f.pt(u,v,1.045)for u,v in ((-6.55,y),(-6.55,y+.65),
                                             (6.55,y+.65),(6.55,y))],'wc_metal')
    for u in (-6,6):
        f.box(u-1,4,.89,u+1,4.83,1.52,'black')
    # Tilt the display away from the user. Front and back have different
    # finishes. Edge strips close the bezel, including the exposed top.
    def point(x,z,off=0):
        return f.pt(x,4+.226*(z-1.28)+off,z)
    def panel(l,b,r,t,off):
        return [point(l,b,off),point(l,t,off),point(r,t,off),point(r,b,off)]
    front=panel(-7.6,1.28,7.6,10.97,0)
    back=panel(-7.6,1.28,7.6,10.97,.69)
    f.s.facet(front,'iron')
    f.s.facet(back[::-1],'wc_metal')
    f.s.facet(panel(-7,1.97,7,10.47,-.06),'black')
    for i in range(4):
        f.s.facet((front[i],front[i-1],back[i-1],back[i]),'iron')
    if torn:
        for a,b in (((3,6),(6.8,10.3)),((3,6),(-1.8,7.6)),((3,6),(2.35,2.22)),
                    ((3,6),(6.85,5.18)),((4.6,7.83),(3.7,10.3))):
            f.bar((a[0],4+.226*(a[1]-1.28)-.14,a[1]),
                  (b[0],4+.226*(b[1]-1.28)-.14,b[1]),.101,'silver')
    _strip(f,[(-7.4,1,.49),(-8.3,1,.38),(-11,2.6,.29),(-13,2.1,.29),
              (-14,-1,.29),(-12,-3.4,.29)],.23,'black')
    f.box(-12.3,-4.6,0,-10,-3.1,.79,'iron')


def _pack(f, cloth):
    """A sagging rucksack on one seat with webbing and a bulging pocket."""
    def bag(profile,key):
        last=None
        for z,w,d,x,y in profile:
            row=[f.pt(x+w*cos(tau*i/14),y+d*sin(tau*i/14),z) for i in range(14)]
            if last:
                for i in range(14):
                    # Different aspect ratios at the waist and shoulders.
                    f.s.facet((last[i-1],row[i-1],row[i]),key)
                    f.s.facet((last[i-1],row[i],last[i]),key)
            else:
                f.s.facet(row,key)
            last=row
        f.s.facet(last[::-1],key)
    bag(((0,5.5,3.9,0,0),(2,7,4.8,0,0),(8,7.35,4.3,.2,.8),
         (14,6.35,3,.36,1.35),(16.4,4,1.92,.75,1.56),(17.4,2,1,.8,1.6)),cloth)
    bag(((1.2,4,1.18,0,-4),(3,5.52,1.71,0,-4.3),
         (7.4,5.13,1.43,0,-3.83),(8,4.18,1.3,0,-3.64)),'rb_gasket')
    for d in (-1,1):
        _strip(f,[(d*4,-2,1),(d*5.4,-2.91,8),(d*5,-.63,14),
                  (d*3.1,1.54,16.4),(d*4,4.5,14),(d*5,5.15,5),(d*5,3,1)],.59,'iron')
    _strip(f,[(-2,1.5,16.4),(-1.7,1.5,19.1),(1.9,1.5,19.1),(2.4,1.5,16.4)],.67,'black')
    _strip(f,[(-4.13,-4.75,7.25),(-1,-5.33,7.25),(1,-5.33,7.25),(4.13,-4.75,7.25)],.28,'silver')
    f.bar((-.9,-5.3,7.2),(-1.5,-5.81,5.4),.36,'wr_zinc')


def _spill(f):
    """An uncapped flask, its cap and the drying edge of a small puddle."""
    f.lathe(-.8,0,2,((-6,1.8,'silver'),(-5.6,2,'iron'),(2,2,'sage'),
                    (3,1.13,'silver'),(4,1.13,'iron'),(4.34,.85,'black')),12)
    f.lathe(4.3,-4,0,((0,1.5,'iron'),(2.4,1.5,'iron'),(2.65,1.25,'silver')),8,vertical=True)
    for u,v,r in ((-.7,5.35,2.15),(2.37,7.28,.84),(1.1,8.72,.43)):
        p=[f.pt(u+r*w*cos(tau*i/8),v+.88*r*sin(tau*i/8),.07)
           for i,w in enumerate((1.37,1.5,1.13,1.53,1.37,1.14,1.05,1.32))]
        f.s.facet(p[::-1],'ws_shade')


def _chalk(f, span, depth=0):
    # Existing board fronts face -v. Keep the original green writing field.
    if not depth:
        f.box(-span,-4.6,-3,span,.4,0,'silver')
        f.box(-span,-5,-3,span,-4,.86,'iron')
        depth=3
    f.box(-span+12,-3.84,0,-span+19,-.45,1.1,'iron')
    f.box(-span+12.3,-3.77,1.1,-span+18.7,-.51,2.45,'birch')
    for x in (-22,-15,27):
        y=-1.6+x*.03
        f.bar((x,y,.37),(x+4.6,y-.26,.37),.42,'paper',6)
    for x in (-span+3,span-3):
        f.box(x-1,-3.4,-7,x+1,-2,-depth,'iron')
        f.bar((x,-2,-7),(x,.06,-10),.67,'iron')


def _phone(f, dropped=False):
    """Internal classroom telephone. The loose handset hangs off its cradle."""
    f.box(-5,-2,0,5,0,14,'silver','birch')
    for y in (2,4.25,6.5,8.75):
        f.box(-.47,-2.48,y,3.91,-2,y+1.4,'iron')
    for z in (2,10):
        f.box(-4.5,-3.38,z,-1.1,-2,z+2.1,'iron')
    if dropped:
        ends=((-6,-8),(-9.42,-20))
        cable=[(0,-1.32,0),(.4,-1.85,-5),(-1,-2,-10.5),(-3,-2,-13),
               (-4.85,-2.18,-12.2),(-6,-2.4,-8)]
    else:
        ends=((-3,2.3),(-3,11.4))
        cable=[(0,-1.32,0),(.4,-1.85,-4),(-1,-2,-6),(-3.2,-2,-5.2),(-3,-4,2.3)]
    _strip(f,cable,.43,'iron')
    (x,z),(u,h)=ends
    f.bar((x,-4,z),(u,-4,h),1.34,'black',6)
    for x,z in ends:
        f.lathe(x,-5.36,z,((0,2.01,'black'),(2,2.3,'iron'),(3.51,1.69,'black')),7)


def _projector(f):
    """The old triple monitors and their suspension tubes remain in place."""
    f.box(-6,-5,0,6,5,2,'iron')
    f.box(-2,-2,-17,2,2,0,'silver')
    f.box(-7,-4,-19,7,4,-17,'iron')
    f.box(-11,-9,-27,11,9,-19,'ws_metal')
    f.lathe(4,-12,-23,((0,2.3,'black'),(.47,2.84,'iron'),(3.2,2.84,'black')),10)
    for i in range(5):
        z=-25.95+i*1.22
        f.s.facet([f.pt(u,-9.1,v)for u,v in ((-9,z),(-9,z+.62),(-1,z+.62),(-1,z))],'iron')
    _strip(f,[(-6.5,8,-23),(-6,13,-21),(-2,10,-12),(-2,5,-3),(-2,2,0)],.73,'black')


def _front(s):
    s.group,s.tier='a',0
    _chalk(_Frame(s,-4778,-544,180,58),111,4)
    _phone(_Frame(s,-4902,-555,180,79),True)
    _laptop(_Frame(s,-4783,-504,178,55))
    _open(_Frame(s,-4707,-367,177,36),'wood',True)
    _spill(_Frame(s,-4555,-313,175,36))
    _pack(_Frame(s,-4561,-343,0,23),'nt_pad')
    s.group,s.tier='b',2
    _chalk(_Frame(s,770,-1472,270,363),232,5)
    _projector(_Frame(s,507,-1472,90,448))
    _phone(_Frame(s,784,-1210,270,388))
    # Leave the stage books and the injection pickup completely exposed.
    _open(_Frame(s,308,-1368,-88,343),'red')
    _laptop(_Frame(s,61,-1378,-87,348),True)
    _spill(_Frame(s,61,-1412,87,348))
    _pack(_Frame(s,285,-1358.33,96,330),'ws_fabric')
    _open(_Frame(s,-123,-1260,-96,353),'nt_pad',True)
    _pack(_Frame(s,38,-1272,87,335),'sage')
    _open(_Frame(s,-215,-1682,-89,357),'wood')


def _g_hall(s):
    # The G-wing landings lead to two opposing banks of blue chairs.
    # Keep the centre entirely open. Put the evidence on individual seats.
    s.group,s.tier='g',2
    _chalk(_Frame(s,137,-2944,90,366),91)
    _chalk(_Frame(s,1463,-2944,270,366),91)
    _pack(_Frame(s,562,-3013.5,-89,327),'sage')
    _laptop(_Frame(s,539,-3030,94,340),True)
    _spill(_Frame(s,539,-3064,-94,340))
    _open(_Frame(s,447,-3033,89,340),'nt_pad',True)
    _open(_Frame(s,539,-2828,94,340),'wood')
    _pack(_Frame(s,562,-2851.5,-85,327),'ws_fabric')
    _spill(_Frame(s,447,-2859,-93,340))
    _open(_Frame(s,1061,-2871,-94,340),'seat',True)
    _laptop(_Frame(s,1061,-2810,-88,340))
    _pack(_Frame(s,1037,-2838,87,327),'nt_pad')
    _open(_Frame(s,1153,-3068,-86,340),'sage')
    s.group,s.tier='xy1',2
    for p in s.props:
        if p['_group']=='xy1' and p['kind']=='books' and tuple(p['origin'])==(-1544,1247,36):
            # The long axis previously crossed the green backrest by .74 HU.
            # Rotate parallel to the desktop and re-centre the asymmetric MDL.
            p.update(origin=[-1549,1252,36],yaw=90)
    _open(_Frame(s,-2103,1153,90,36),'seat',True)
    _laptop(_Frame(s,-2188,1103,90,58))


def _periodicals(s):
    s.group,s.tier='lib',2
    for p in s.props:
        if p['_group']=='lib' and p['kind']=='books' and tuple(p['origin'])==(-1888,1875,416):
            # Clear the file carton; same cabinet, same shelf.
            p['origin']=[-1837,1875,416]
    for o in tuple(s.boxes):
        l,b,z,r,t,h=o.b
        if (o.group!='lib' or (l,b) not in ((-1969,2071),(-1969,2479),
                                           (-1341,2071),(-1341,2479))
                or (z,h)!=(357,360) or not all(m=='xdu/paper' for m in o.mats)
                or collision_brush(o)):
            continue
        # The obsolete 110 HU sheet pierced 14 vertices of each book model.
        # Replace it with separate, supported journals and a steel bookend.
        s.boxes.remove(o)
        d=1 if b<2200 else -1
        side=1 if l<-1500 else -1
        x=(l+r)/2
        y=(b+t)/2
        u=x-18*side
        f=_Frame(s,u,y,0 if side>0 else 180,357)
        f.box(-6,-6,0,2,6,1,'iron')
        f.box(-2,-6,1,-1,6,14,'iron')
        f.bar((-1,0,10),(2,0,1),.83,'silver')
        for j,key in enumerate(('sage','seat','wood','nt_pad','ws_fabric')[:3+(d>0)]):
            i=5.25+j*2.55
            h=13+j%3*1.66
            f.box(i,-5-j%2,0,i+2.29,6,h,key,'birch')
            f.box(i+.23,-5.12-j%2,1.1,i+2.03,-5-j%2,3.85,'paper')
        _open(_Frame(s,x+14*side,y+8*d,180 if d<0 else -7,357),'sage',d<0)
        f=_Frame(s,x+31*side,y-9*d,-7*side,357)
        for j,key in enumerate(('seat','wood','red')[:2+(side>0)]):
            a=-7+j
            f.box(a,-6,j*1.48,a+16,6,(j+1)*1.48,'birch',key)
            f.box(a,-6.22,j*1.48,a+16,-6,(j+1)*1.48,key)
    # Books and chairs here belong to the original folding tables.
    _laptop(_Frame(s,-2159,2144,-176,339.94),True)
    _open(_Frame(s,-2179,2147,-172,339.94),'seat')
    _open(_Frame(s,-2155,2432,5,339.94),'red',True)
    _spill(_Frame(s,-2179,2439,0,339.94))


def install(s):
    """Run after indoor_depth and model_seams, before plan_course."""
    fn={7:_front,8:_periodicals,10:_g_hall}.get(s.chapter)
    if fn is None:
        return {}
    if hasattr(s,'classroom_depth'):
        return s.classroom_depth
    old=s.group,s.tier
    nf,nb=len(s.surfaces),len(s.boxes)
    try:
        fn(s)
    finally:
        s.group,s.tier=old
    new=s.surfaces[nf:]
    if hasattr(s,'geometry'):
        s.geometry.extend((poly,key) for _,_,poly,key in new)
    s.classroom_depth={'facets':len(new),'removed_paper':nb-len(s.boxes)}
    return s.classroom_depth
