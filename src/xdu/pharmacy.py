"""Chapter 11. A sealed aid case, the pharmacy preparation bench and a receiving trolley.

The two fixtures are fictional campaign props. No extra weapon, use target,
door or mandatory inventory slot. The story script moves the inline render
model between HOME, a carrier, and DROP.
"""
from math import cos, sin, pi

from source import HIDE
from .fixtures import rod
from .handgoods import block


HOME = (389, 4956, 52)
STAND = (389, 5006, 6)
DROP = (387, 6840, 51)
TROLLEY = (387, 6840, 42)
FINISH = (450, 6840, 0)


def _ring(x, y, z, cut):
    return ((-x+cut, -y, z), (x-cut, -y, z), (x, -y+cut, z), (x, y-cut, z),
            (x-cut, y, z), (-x+cut, y, z), (-x, y-cut, z), (-x, -y+cut, z))


def _band(low, high, key):
    for i in range(len(low)):
        yield (high[i-1], high[i], low[i], low[i-1]), key


def _cross(width):
    """Three flush bars, facing +Y. Rotate with the side of the case."""
    a = width/6
    for x, z, X, Z in ((-a, -3*a, a, 3*a), (-3*a, -a, -a, a), (a, -a, 3*a, a)):
        yield ((X, 0, Z), (x, 0, Z), (x, 0, z), (X, 0, z)), 'paper'


def faces():
    """Local clockwise Source faces. The steel worktop at HOME is 42 HU high."""
    # Four rubber feet sit within the 26 by 8 transaction pad. The shell
    # overhangs that pad, well clear of both the shutter and its sliding rail.
    for x in (-9, 9):
        for y in (-2.4, 2.4):
            yield from block(x-1.7, y-1, -10.4, x+1.7, y+1, -9.6, 'black',
                             only=(0, 1, 2, 3, 4))
    rings = [
        (12.7, 5.6, -9.6, 1.2),
        (13.6, 6.5, -8.6, 1.7),
        (13.6, 6.5, -7.8, 1.7),
        (13.6, 6.5, 1.3, 1.7),
        (14.2, 7.1, 1.6, 2),
        (14.2, 7.1, 2.1, 2),
        (14.4, 7.3, 2.3, 2.2),
        (14.4, 7.3, 4.1, 2.2),
        (13.4, 6.3, 5.2, 1.6),
    ]
    layers = [_ring(*p) for p in rings]
    yield layers[0], 'black'
    for a, b, m in zip(layers, layers[1:],
                       ('iron', 'black', 'red', 'red', 'black', 'red', 'red', 'red')):
        yield from _band(a, b, m)
    yield layers[-1][::-1], 'red'
    for side in (-1, 1):
        for poly, m in _cross(7.4):
            yield tuple((x*side, 6.59*side, z-3.2) for x, y, z in poly), m
            yield tuple((-13.69*side, x*side, z-3.2) for x, y, z in poly), m
        a = 10*side
        # Two steel toggle catches, a pair of hinge barrels on the back,
        # and a recessed carrying bow bolted through the reinforced lid.
        yield from block(a-1.5, 6.44, -2.8, a+1.5, 7.5, 3.8, 'iron', only=(0,1,3,4,5))
        yield from block(a-1.2, 7.5, -.2, a+1.2, 7.88, 2.95, 'silver', only=(0,1,3,4,5))
        yield from block(a-1, 7.5, -2.1, a+1, 7.86, -1.25, 'silver', only=(0,1,3,4,5))
        yield from block(a-2, -7.83, .1, a+2, -6.44, 3.3, 'black', only=(0,1,2,4,5))
        b = side*6
        yield from block(b-1.6, -2, 5.2, b+1.6, 2, 5.95, 'iron', only=(0,1,2,3,5))
        yield from block(b-.74, -.85, 5.95, b+.74, .85, 8.6, 'silver', only=(0,1,2,3))
    yield from block(-6.74, -.85, 8.6, 6.74, .85, 10.15, 'iron')
    yield from block(-4.9, -1.15, 8.35, 4.9, 1.15, 10.4, 'black')


def _trolley(s):
    x, y, _ = DROP
    # Every wheel meets the 1.24 HU road surface, whose walking plane is 0.
    # A single solid plinth follows the cart, never the open aisle beside it.
    s.box(x-26, y-54, 0, x+26, y+54, 40, HIDE, structural=True)

    def show(parts):
        for poly, key in parts:
            s.facet([(x+a, y+b, z) for a, b, z in poly], key)

    def rail(a, b, r=1.25, m='silver'):
        rod(s, (x+a[0], y+a[1], a[2]), (x+b[0], y+b[1], b[2]), r, m, 6)

    for a in (-21, 21):
        for b in (-43, 43):
            rings = [tuple((a+d, b+4*cos((i+.5)*pi/5), 5.24+4*sin((i+.5)*pi/5))
                           for i in range(10)) for d in (-1.75, 1.75)]
            show(_band(*rings, 'black'))
            show(((rings[0], 'iron'), (rings[1][::-1], 'iron')))
            show(block(a-2.15,b-1,4.24,a+2.15,b+1,6.24,'silver'))
            show(block(a-1.6,b-1.35,8.2,a+1.6,b+1.35,12,'wr_zinc'))
        # Scissor lift and the brake crossbar. Keep the middle clear under
        # the upper deck so that the fold and both pivots read from the lane.
        rail((a-1.45,-37,15),(a-1.45,37,33),1.65,'wr_zinc')
        rail((a+1.45,37,15),(a+1.45,-37,33),1.65,'wr_zinc')
        show(block(a-3.5,-2.1,22,a+3.5,2.1,26,'iron'))
        show(block(a-2,-49,12,a+2,49,15.6,'wc_metal'))
    for b in (-43, 43):
        show(block(-19,b-1.6,12,19,b+1.6,15.6,'wc_metal'))
    # Stainless tray, rubber contact mat and a raised push handle at each
    # end. No contents on top before handover. The feet meet z=40.6.
    for w, d, low, high, cut, key in ((26,54,32.4,36,3,'iron'),
                                     (27,55,36,38.4,4,'silver'),
                                     (25,52,38.4,40,3,'sage'),
                                     (18,15,40,40.6,2,'black')):
        a, b = _ring(w,d,low,cut), _ring(w,d,high,cut)
        show(_band(a, b, key))
        if low != 32.4:
            show(((b[::-1], key),))
        if low == 32.4:
            show(((a, key),))
        if low == 36:
            show(((a, key),))
    for sign in (-1, 1):
        b = sign*50
        for a in (-17,17):
            rail((a,b,37),(a,b,47))
            show(block(a-1.34,b-1.35,46,a+1.34,b+1.35,48.6,'wc_metal'))
        rail((-17,b,47.3),(17,b,47.3))
        rail((-10,b,47.3),(10,b,47.3),1.6,'black')
        # White registration corners on the dark receiving pad.
        for k in (-1,1):
            def stripe(l,b,r,t):
                q = [(x+sign*u,y+k*v,40.69) for u,v in ((l,t),(r,t),(r,b),(l,b))]
                s.facet(q if sign*k>0 else q[::-1],'paper')
            stripe(10,11,16,12)
            stripe(15,6,16,11)


def _shelter(s):
    # Temporary fabric cover anchored to the east side of the outpatients'
    # building. No posts between the receiving surface and the road.
    def slab(*args, **kw):
        for p,m in block(*args, **kw):
            s.facet(p,m)

    # Sloped upper skin, folded hem and actual thickness over the trolley.
    sections = ((337,134),(364,132),(400,127),(432,119),(448,112))
    for (a,z),(b,h) in zip(sections,sections[1:]):
        q = [(a,6923,z),(b,6923,h),(b,6757,h),(a,6757,z)]
        s.facet(q,'sage')
        s.facet([(x,y,u-2) for x,y,u in reversed(q)],'wc_metal')
        for y in (6757,6923):
            f = [(a,y,z),(b,y,h),(b,y,97),(a,y,97)]
            s.facet(f if y==6757 else f[::-1],'sage')
            p = [(x,y+(2 if y==6757 else -2),u-(2 if u>97 else 0)) for x,y,u in f]
            s.facet(p[::-1] if y==6757 else p,'wc_metal')
    slab(337,6757,95,448,6759,97,'wr_zinc')
    slab(337,6921,95,448,6923,97,'wr_zinc')
    slab(448,6757,97,450,6923,112,'sage')
    slab(448,6757,95,450,6923,97,'wr_zinc')
    for y in (6764,6916):
        slab(337,y-3,86,341,y+3,132,'iron')
        rod(s,(340,y,89),(437,y,109),2.3,'wr_zinc',6)
        rod(s,(340,y,117),(437,y,109),1.9,'wr_zinc',6)
        slab(435,y-2,106,439,y+2,115,'wc_metal')
    # A small medical badge faces arriving survivors, not the old doors.
    slab(364,6754,99,387,6757,122,'red',only=(0,1,2,4,5))
    for q,m in _cross(16):
        s.facet([(375.5-x,6753.89,110.5+z) for x,y,z in q],m)
    slab(450,6832,96,452,6848,112,'red',only=(1,2,3,4,5))
    for q,m in _cross(11):
        s.facet([(452.11,6840-x,104+z) for x,y,z in q],m)
    # Suspended strip light. Its mounting blocks meet the sloped liner.
    for y in (6807,6873):
        slab(390,y-2,114,394,y+2,127,'iron')
    slab(387,6799,110,397,6881,115,'wc_metal')
    slab(388,6801,109,396,6879,110,'tube',only=(0,1,2,3,4))
    s.pools.append((392,6840,106,(119,136,123),203))


def install(s):
    if s.chapter != 11 or hasattr(s, 'aidbox'):
        return
    old = s.group, s.tier
    try:
        s.group, s.tier = 'pharmacy', 0
        # The existing pharmacy sign faces across the ward. This smaller
        # return faces south, visible as players enter from the main doors.
        sign = s.box(173,5493,104,245,5496,124,'iron',
                     sides={2:'hp_pharmacy'},mode='fit')
        sign.visual_only = True
        sign.full = True
        sign.scale_lip = False
        s.pools.append((389,4980,94,(108,112,102),170))
        bounds = tuple(c+i*d for i in (-1,1) for c,d in zip(HOME,(15,8,11)))
        s.control('func_brush', bounds, 'xd_aidbox', HIDE, [],
                  StartDisabled=0, Solidity=1, disableshadows=1,
                  disableshadowdepth=1, _detail='aidbox')
        s.boxes[-1].nav_skip = True
        _shelter(s)
        _trolley(s)
        s.aidbox = dict(home=HOME, stand=STAND, drop=DROP, finish=FINISH)
    finally:
        s.group, s.tier = old
