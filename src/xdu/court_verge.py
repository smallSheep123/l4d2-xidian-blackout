"""Small outdoor and covered spaces, in local chapter HU.

The Xin Yuan court retains both rings and the traversable planter on the
route. The other sites sit on existing verge, tile or service paving.
"""
from math import cos, sin, tau
from random import Random

from source import HIDE
from .uv import cross, sub, unit


def _tube(s, path, mat, n=5):
    """Sweep a tapered stem or bent tube with shared rings and capped ends."""
    old = None
    guide = None
    for i, (*xyz, r) in enumerate(path):
        along = unit(sub(path[min(i+1, len(path)-1)], path[max(i-1, 0)]))
        if guide is None:
            guide = (1, 0, 0) if abs(along[0]) < .8 else (0, 1, 0)
        up = unit(cross(along, guide))
        guide = cross(up, along)
        ring = []
        for k in range(n):
            a = (k+.5)*tau/n
            ring.append(tuple(round(x+r*(u*cos(a)+v*sin(a)), 4)
                              for x, u, v in zip(xyz, guide, up)))
        if old is None:
            s.facet(ring, mat)
        else:
            for k in range(n):
                s.facet((old[k-1], ring[k-1], ring[k], old[k]), mat)
        old = ring
    s.facet(old[::-1], mat)


def _wood(s, x, y, z, scale=1, angle=0):
    """One clipped shrub with a snapped leader and two split main limbs."""
    def limb(points, mat='bark'):
        _tube(s, [(x+(u*cos(angle)-v*sin(angle))*scale,
                   y+(u*sin(angle)+v*cos(angle))*scale,
                   z+w*scale, r*scale) for u,v,w,r in points], mat)
    limb([(0,0,-1,3),(-2,1,11,2.7),(2,-1,24,2),(5,3,33,1.6),
          (3,4,43,1.08),(6,6,49,.68)])
    limb([(1,-1,22,1.52),(-8,-3,27,1.3),(-12,-6,37,.95),(-11,-9,43,.4)])
    limb([(-9,-4,30,.93),(-16,-1,33,.69),(-21,-1,39,.42)],'wood')
    limb([(-2,1,10,2),(-8,10,17,1.4),(-6,15,25,.95),(-12,20,31,.48)])
    limb([(-6,15,24,.95),(-3,17,29,.75),(-2,14,34,.44)])
    limb([(4,2,31,1.3),(12,1,34,1.08),(18,-3,44,.65),(21,-3,46,.38)])
    limb([(12,1,34,.9),(13,-5,36,.7),(17,-9,38,.41)],'wood')
    limb([(-1,0,13,1.32),(7,-10,19,1.14),(8,-17,26,.59),(13,-19,27,.45)])
    limb([(3,4,40,.85),(0,9,44,.66),(-4,10,51,.38)])
    for u,v in ((8,4),(-4,-8),(-6,6)):
        limb([(0,0,4,2.2),(u,v,1,1.45),(u*1.7,v*1.5,0,.8)])


def _litter(s, x, y, z, count, span, rng):
    """Windblown, folded dry leaves. Neither half is coplanar with the soil."""
    for i in range(count):
        a = rng.random()*tau
        u = x+rng.uniform(-1,1)*span[0]
        v = y+rng.uniform(-1,1)*span[1]
        r = rng.uniform(2.5,4.2)
        def pt(p,q,h):
            return (u+r*(p*cos(a)-q*sin(a)),v+r*(p*sin(a)+q*cos(a)),z+h)
        low, tip = pt(-.9,0,.18),pt(1.18,0,.63)
        for j in (1,-1):
            side = [low,pt(-.25,j*.45,.58),pt(.42,j*.38,.7),tip]
            s.facet(side if j>0 else side[::-1],rng.choice(('wood','nt_rust','bark','sage')))


def _court(s):
    # The course passes over (-1264, 2240) and near (-1072, 3488).
    # Keep both bare. In particular, do not populate a whole regular row.
    rng = Random(17981)
    for x,y,plant,yaw in ((-1648,2240,'urban_bush01',127),
                         (-1072,2240,'urban_fern01',53),
                         (-1648,3488,'shrub_small',202)):
        s.prop('understory','models/props_foliage/'+plant+'.mdl',
               x+12 if y==3488 else x,y-7,15,yaw)
        _litter(s,x,y,15,10,(31,26),rng)
    _wood(s,-1660,3496,15,1.16,.7)
    _wood(s,-1061,2253,15,.69,-.8)
    # Bench001 is 76 x 31, with its back in local -Y, on the 3 HU deck.
    s.prop('bench','models/props_urban/bench001.mdl',-1325,3640,3,180)
    s.box(-1362,3626,3,-1288,3654,42,HIDE,structural=True)
    _litter(s,-1354,3614,3,12,(31,9),rng)


def _verge(s):
    # A short oval bed beside the dormitory. The low curb has irregular
    # coping, one broken joint and an earthen centre. Walk over its rim.
    x,y = -3500,-796
    rng = Random(503)
    def pt(a,d,z):
        return x+(24-d)*cos(a),y+(38-d)*sin(a),z
    count = 13
    ring = [pt(-i*tau/count,3,5) for i in range(count)]
    s.facet(ring,'bark')
    for i in range(count):
        a,b = i*tau/count+.012,(i+1)*tau/count-.012
        h = rng.uniform(8.1,10.1) if i!=8 else 6.2
        h1 = h+rng.uniform(-.7,.7)
        if i==7:
            b -= .093
            h1 -= 2.2
        foot = (pt(a,0,0),pt(b,0,0),pt(b,6,0),pt(a,6,0))
        collar = (pt(a,0,h-1),pt(b,0,h1-1),pt(b,6,h1-1),pt(a,6,h-1))
        cap = (pt(a+.02,.8,h),pt(b-.02,.8,h1),pt(b-.02,5.3,h1),pt(a+.02,5.3,h))
        for lo,hi,key in ((foot,collar,'rd_cast'),(collar,cap,'rd_curb')):
            for k in range(4):
                s.facet((lo[k-1],hi[k-1],hi[k],lo[k]),key)
        s.facet(cap[::-1],'rd_moss' if i in (2,3,9) else 'rd_nose')
    s.box(x-20,y-31,0,x+20,y+31,7,HIDE,structural=True)
    _wood(s,x-2,y+5,5,.94,-.41)
    s.prop('understory','models/props_foliage/urban_fern01.mdl',x+3,y-13,5,174)
    _litter(s,x,y,5,12,(13,19),rng)
    _litter(s,x-29,y-16,0,7,(4,16),rng)


def _display(s):
    # North-facing board mounted against the existing inside finish y=-202.
    # Each folded aluminium extrusion is mitred into the next one.
    x,z = -2962,72
    s.box(x-84,-202,z-36,x+84,-198,z+36,'iron',
          sides={3:'cv_pinboard'},mode='fit',structural=True)
    def ring(a,b,y):
        return [(x+u,y,z+w) for u,w in ((-a,-b),(a,-b),(a,b),(-a,b))]
    previous = None
    for a,b,y,key in ((86,38,-202,'iron'),(86,38,-195.6,'wr_zinc'),
                      (85,37,-194.6,'silver'),(82.4,34.4,-194.6,'wc_metal'),
                      (81,33,-196,'wr_zinc'),(81,33,-198,'iron')):
        r = ring(a,b,y)
        if previous:
            for i in range(4):
                s.facet((previous[i-1],previous[i],r[i],r[i-1]),key)
        previous = r
    # The wall face looks north. Positive local u reads leftwards here.
    for u in (-83.5,83.5):
        for w in (-34.9,34.9):
            _tube(s,[(x+u,-194.7,z+w,1.1),(x+u,-194,z+w,.83)],'iron',6)
    # A few torn corners remain under the pins, curling away from the backing.
    for u,w,width,drop in ((-59,26,12,17),(15,20,17,7),(62,27,10,20),(-27,-9,7,6)):
        def at(a,b,lift=0):
            return (x+u+a,-197.76+lift,z+w+b)
        p,q = at(-2,2),at(width,1.7)
        a,b,c = at(-1,-drop*.6,.2),at(width*.44,-drop*.46,.5),at(width*.81,-drop*.33,.2)
        d,e = at(width*.25,-drop,2.5),at(width*.71,-drop*.6,1.1)
        for sheet in ((p,a,b,q),(q,b,c),(a,d,b),(b,e,c)):
            s.facet(sheet,'paper')
            s.facet(sheet[::-1],'paper')
        _tube(s,[(*at(0,0),.8),(*at(0,0,1.4),1.12)],'nt_rust' if u<0 else 'sage',6)
    # An unmarked bottom drip rail with a worn steel lip.
    for a,b,key in (((-198,-38),(-193,-39),'wr_zinc'),((-193,-39),(-193,-40),'iron')):
        poly = [(x+k,y,z+h) for k,(y,h) in ((-86,a),(86,a),(86,b),(-86,b))]
        s.facet(poly,key)
        s.facet(poly[::-1],key)


def _cycle(s):
    """Existing original spokes and brake cables inside real tread and forks."""
    # Positive Y is forward. The worn five-bay stripe follows the existing slab.
    x,y = 1798,735
    s.facet(((x-75,771,1.87),(x+75,771,1.87),(x+75,699,1.87),(x-75,699,1.87)),
            'scare_bike_bays')
    for i,u in enumerate((x-55,x-7,x+52)):
        # Bent U staples with weathered floor shoes. Spaces on either side
        # of the bike remain open instead of a single solid across the row.
        s.box(u-2,718,1,u+2,752,31,HIDE,structural=True).cycle_staple = True
        for b in (719,751):
            s.box(u-4,b-4,1,u+4,b+4,4,'nt_rust',sides={5:'wr_zinc'}).visual_only=True
        _tube(s,[(u,y+b,h,1.42) for b,h in
                 ((-16,4),(-16,26),(-15,29),(-12,30.5),(12,30.5),
                  (15,29),(16,26),(16,4))],'wc_metal' if i==1 else 'wr_zinc')
    s.group = 'bike_court_verge'
    s.box(x-6,y-28,1,x+6,y+28,35,HIDE,structural=True).bike_row = True
    s.skin(x-1,y-32,2,x,y+32,42,'scare_bike_side2',(1,),'fit')
    s.facet(((x-9,y-32,2.04),(x-9,y+32,2.04),(x+9,y+32,2.04),(x+9,y-32,2.04)),
            'scare_bike_shade')
    for hub in (y-19,y+19):
        # Rounded tyre cross-section around the actual 12 HU spoke radius.
        tracks=[]
        for off,r in ((-.84,10.9),(-.74,12),(.74,12),(.84,10.9)):
            tracks.append([(x+off,hub+r*cos(i*tau/16),14+r*sin(i*tau/16))
                           for i in range(16)])
        for j in range(4):
            a,b = tracks[j-1],tracks[j]
            for k in range(16):
                s.facet((a[k-1],b[k-1],b[k],a[k]),'iron' if j==0 else 'bike_rubber')
    def pipe(m,*points):
        _tube(s,[(x+v,y+u,z+2,r) for u,v,z,r in points],m,4)
    pipe('blue',(-19,0,12,.75),(-5,0,11,.83),(-10,0,31,.78))
    pipe('blue',(-19,0,12,.76),(-9,0,26,.8),(11,0,28,.8))
    pipe('blue',(-5,0,11,.9),(12,0,27,.9))
    for j in (-1,1):
        pipe('wc_metal',(19,j*1.5,12,.8),(16,j*1.5,17,.78),(11,0,31,.75))
    pipe('silver',(11,0,30,.72),(10,0,35,.76),(8,0,36,.76))
    pipe('bike_rubber',(8,-11,36,.96),(8,11,36,.96))
    pipe('iron',(-10,0,32,2.1),(-7,0,32,1.5),(-5,0,32,.87))
    # Cable around the seat tube and the near foot of the middle staple.
    pipe('rb_gasket',(-6,-1,19,.55),(-6,2,20,.55),(-9,2,20,.55),
         (-17,-5,20,.55),(-19,-8,21,.55),(-16,-10,21,.55),
         (-13,-8,20,.55),(-6,-1,19,.55))


def install(s):
    fn = {5:_verge,7:_display,10:_court,14:_cycle}.get(s.chapter)
    if fn is None:
        return
    before = s.group,s.tier
    s.group,s.tier = 'court_verge',0
    try:
        fn(s)
    finally:
        s.group,s.tier = before


def paints():
    """Sun-faded cork, pinholes, paper ghosts and the residue of torn tape."""
    from materials import age, canvas
    from PIL import ImageDraw
    rng = Random(751)
    im,_ = canvas('#91694a',1024,512)
    d = ImageDraw.Draw(im,'RGBA')
    for i in range(39500):
        x,y = rng.randrange(1024),rng.randrange(512)
        ink = rng.choice(((224,174,107,73),(76,41,27,62),(60,27,17,90),(241,212,169,48)))
        d.line((x,y,x+rng.randrange(1,6),y+rng.randrange(-3,4)),ink,rng.randrange(1,4))
    for x,y,w,h,tilt in ((88,62,171,236,-10),(283,68,167,250,7),
                        (500,82,250,159,-5),(806,49,130,204,3),(571,278,184,160,9)):
        d.polygon(((x,y),(x+w,y+tilt),(x+w-tilt,y+h+tilt),(x-tilt,y+h)),
                  (88,50,28,41))
        for a,b in ((x,y),(x+w,y+tilt),(x-tilt,y+h),(x+w-tilt,y+h+tilt)):
            for _ in range(3):
                l,t = a+rng.randrange(-4,7),b+rng.randrange(-5,6)
                d.ellipse((l-1,t,l+3,t+4),(239,196,140,116))
                d.ellipse((l-1,t-1,l+2,t+2),(39,25,17,200))
            if rng.random()<.66:
                d.polygon([(a-15,b-4),(a+12,b-7),(a+10,b+6),(a-13,b+9)],
                          (215,198,144,rng.randrange(75,173)))
    for _ in range(72):
        x,y = rng.randrange(47,969),rng.randrange(34,457)
        d.line((x,y,x+2,y+2),(34,21,10,140),2)
    for r in range(45):
        d.rectangle((r,r,1023-r,511-r),outline=(41,25,17,max(0,116-3*r)))
    yield 'cv_pinboard',age(im,.86)
