"""Physical open stacks for the library and Xinyuan II.

Reference stock models by name. The five usable shelf heights and the clear
width are in local HU. Book groups use the model's base pivot, not its centre.
The cabinet head, foot, end panels and spine details are our own geometry.
"""
from math import cos, radians, sin
from random import Random

from source import HIDE, face


_CASE='models/props_interiors/bookcase_64_96.mdl'
_ROWS=('models/props_interiors/books01.mdl','models/props_interiors/books02.mdl')
_DECKS=(6.70,23.80,40.50,57.10,73.70)
_CLOTH=('seat','sage','wr_oak','wc_metal','nt_pad','red','ws_fabric')


def _board(s,l,b,z,r,t,h,key):
    if min(r-l,t-b,h-z)<=0:return
    o=s.box(l,b,z,r,t,h,key)
    o.visual_only=o.full=True


def _infill(s,point,z,sign,rng,counts):
    """An incomplete run of upright volumes or books awaiting shelving.
    Use the vacant half of one shelf. A small set-down lets the terminal
    book lean into the empty space, still on the same shelf.
    """
    def hardback(l,b,h,r,t,H,key,tilt=0):
        for i in range(6):
            if i==4:continue
            q=[point(a,v+(tilt if c==H else 0),c)
               for a,v,c in face((l,b,h,r,t,H),i)]
            s.facet(q,key if i!=5 or not tilt else 'birch')
    if rng.random()<.34:
        for _ in range(rng.randint(2,4)):
            x=rng.uniform(-5.5,-4.2)
            y=sign*13+rng.uniform(-1.5,1.5)
            h=z+rng.uniform(1.7,2.8)
            hardback(x,y-7,z,x+9.6,y+7,h,rng.choice(_CLOTH))
            s.facet([point(x+9.64,b,a) for b,a in
                     ((y-6,z+.35),(y-6,h-.35),(y+6,h-.35),(y+6,z+.35))],'paper')
            counts['horizontal']+=1
            z=h
    else:
        v=3.2
        for i in range(5):
            w=rng.uniform(2.0,3.6)
            low,high=sorted((v*sign,(v+w)*sign))
            lean=rng.uniform(1.8,3.7)*sign if i==4 else 0
            r=rng.uniform(3.2,5.75)
            H=z+rng.uniform(10.5,14.25)
            hardback(-5.3,low,z,r,high,H,rng.choice(_CLOTH),lean)
            s.facet([point(r+.04,b+lean*(a-z)/(H-z),a) for b,a in
                     ((low+.2,z+1.6),(low+.2,z+3.6),(high-.2,z+3.6),(high-.2,z+1.6))],
                    'paper')
            v+=w+rng.uniform(.05,.25)
            counts['upright']+=1


def fill(s,x,y,z,yaw,counts,*,existing=False):
    """+X faces the aisle. The book bays are 55.14 wide, 13.45 deep."""
    if not existing:
        s.prop('shelf',_CASE,x,y,z,yaw)
    counts['uprights']+=1
    a=round(cos(radians(yaw)))
    b=round(sin(radians(yaw)))
    def at(u,v,h):
        return x+a*u-b*v,y+b*u+a*v,z+h
    rng=Random(round(x*191+y*107+z*449+yaw))
    vacancy=rng.randrange(10)
    sample=rng.randrange(10)
    for i,level in enumerate(_DECKS):
        for j,side in enumerate((-1,1)):
            slot=i*2+j
            if slot==sample:
                _infill(s,at,level,side,rng,counts)
                continue
            if slot==vacancy or rng.random()<.08:continue
            kind=rng.randrange(2)
            # In the authored frame row A extends from 0 to 11.11 and
            # row B from -1.10 to 9.43. Both clear the back and the lip.
            u=(-5.65 if not kind else -4.68)+rng.uniform(-.43,.27)
            v=13.1*side+rng.uniform(-.62,.62)
            s.prop('shelfbooks',_ROWS[kind],*at(u,v,level),yaw+90)
            s.props[-1]['tint']=rng.choice(((245,238,226),(213,227,235),(236,236,229),
                                         (227,209,183),(242,230,212),(211,219,211)))
            counts['book_rows']+=1


def replace(s,o,sides,counts):
    """Reuse each collision solid for the whole case, including end caps.
    The cap still supports existing boxes, books and any pickup placed on
    top by a later pass.
    """
    s.group,s.tier=o.group,o.tier
    if s.chapter==10 and o.group=='xy2':
        # The two bare entry ranges were staggered against a 76-HU door.
        # Keep the 1F exit and all room walls, centre an open 118-HU lane
        # at X=1159 in the reading room. No props rest on either of them.
        o.b={(953,3845,6,1111,3881,110):(942,3845,6,1100,3881,110),
             (1168,3845,6,1326,3881,110):(1218,3845,6,1376,3881,110)}.get(o.b,o.b)
    l,b,z,r,t,h=o.b
    w,d=r-l,t-b
    assert w>=128 and d>=36 and h-z>=98,o.b
    o.mats=[HIDE]*6
    o.structural=True
    # On the upper floors the ranges stand out in the room. In particular
    # the stairs approach from the former blank side of the third floor.
    if s.chapter==8 and z>=310:sides=(2,3)
    # The rear of the end-wall cases is against masonry.
    sides=[side for side in sides if not (s.chapter==8 and z==6 and
           ((b==1532 and side==2) or (t==3044 and side==3)))]
    n=w//64
    pad=(w-64*n)//2
    x0,x1=l+pad,l+pad+64*n
    low=z+min(6,(h-z-96)//2)
    frame='wr_oak' if z in (6,310) else 'wc_metal'
    _board(s,l,b,z,r,t,low,'wc_plinth')
    _board(s,l,b,low+96,r,t,h,frame)
    _board(s,l,b,low,x0,t,low+96,frame)
    _board(s,x1,b,low,r,t,low+96,frame)
    _board(s,x0,b+18*(2 in sides),low,x1,t-18*(3 in sides),low+96,'wc_return')
    for side in sides:
        y,yaw=(b+9,270) if side==2 else (t-9,90)
        for k in range(n):
            fill(s,x0+32+64*k,y,low,yaw,counts)
        counts['open_faces']+=1
    counts['cases']+=1


def reshelve(s,counts):
    """The existing narrow ranges and round hall had just three groups per
    cabinet. Remove only their contents and retain every actual shelf."""
    existing=[p for p in s.props if p.get('_group')=='lib' and p['model']==_CASE]
    if not existing:return
    def housed(p):
        if p.get('_group')!='lib' or p['kind']!='shelfbooks':return False
        x,y,z=p['origin']
        for case in existing:
            u,v,h=case['origin']
            if h<z<h+96 and abs(u-x)<29 and abs(v-y)<29:return True
        return False
    s.props[:]=[p for p in s.props if not housed(p)]
    for p in existing:
        s.group,s.tier=p['_group'],p['_tier']
        fill(s,*p['origin'],p['yaw'],counts,existing=True)
