"""Recess the two inventory panels on the route through Xinyuan and the clinic.

The label artwork stays on a fitted inner panel. The old display case keeps
its exact outer dimensions, solid, metal returns, top and supporting props.
"""
from collections import Counter
from math import cos, sin, tau
from random import Random

from source import HIDE, collision_brush
from .indoor_depth import _Bay


class _Case(_Bay):
    def __init__(self, s, o, side, depth):
        super().__init__(s, o.b, side)
        self.flip = side in (0, 3)
        self.depth = depth
        old = collision_brush(o)
        o.full = True
        o.mats = list(o.mats)
        key = o.mats[side]
        # Opposite clinic walls use opposite orientations. A second painted
        # inventory would be visible outside the clinic through the window.
        if o.mats[side ^ 1] == key:
            o.mats[side ^ 1] = 'xdu/silver'
        o.mats[side] = HIDE
        assert collision_brush(o) == old
        b = list(o.b)
        outer = self.k + (side % 2)*3
        b[outer] += self.sign*depth
        b[self.k+3*(1-side%2)] = b[outer]+self.sign
        s.skin(*b, key[4:], (side,), 'fit')

    def point(self, u, v, z):
        return super().point(self.w-u if self.flip else u, v, z)

    def rim(self, a, b, A, B, thick, key):
        """Inside edges of an aperture. Cut returns to meet at the corners."""
        d = self.depth
        self.slab(a-thick,0,b-thick,a,d,B+thick,key,omit=(3,))
        self.slab(A,0,b-thick,A+thick,d,B+thick,key,omit=(3,))
        self.slab(a,0,b-thick,A,d,b,key,omit=(0,1,3))
        self.slab(a,0,B,A,d,B+thick,key,omit=(0,1,3))

    def bottle(self, u, z, r, h, body, cap, label, *, drink=False):
        """A hexagonal bottle with a paper sleeve, shoulder and separate cap."""
        v = self.depth/2 + .15
        unit = [(cos(tau*i/6), sin(tau*i/6)) for i in range(6)]
        layers = ((0,.97,None),(.14,1,body),(.68,1,label),
                  (.78,1,body),(.86,.63,'silver' if drink else body),
                  (1,.63,cap))
        prev = None
        for height, radius, key in layers:
            loop = [(u+x*r*radius, v+y*r*radius, z+h*height) for x,y in unit]
            if prev:
                for i in range(6):
                    p,q = unit[i-1],unit[i]
                    self.face((prev[i-1],prev[i],loop[i],loop[i-1]),key,
                              (p[0]+q[0],p[1]+q[1],0))
            prev = loop
        self.face(loop,cap,(0,0,1))
        if drink:
            # A small diagonal colour break on the flat side of the sleeve.
            # No fake brand names, and no new text on the price display.
            front = v-r*sin(tau/6)-.12
            mark = 'seat' if label == 'paper' else 'paper'
            rise = 1 if label in ('rb_red','uc_steel') else -1
            self.face([(u+x*r,front,z+h*y+.98*x*rise)
                       for x,y in ((-.48,.33),(.48,.33),(.48,.46),(-.48,.46))],
                      mark,(0,-1,0))


def _medicines(f, index, counts):
    """Two doors, three courses of stock, a pair of shallow drawers below."""
    w, h, d = f.w, f.h, f.depth
    mid = w/2
    rng = Random(213+31*index)
    # Normalised from the existing 512-square cabinet artwork. Preserve the
    # enamel header and set the display panel behind the two door frames.
    head = h*(1-86/512)
    base = h*(1-411/512)
    f.rim(2.2,2,w-2.2,h-2,2,'iron')
    f.slab(2.2,0,head-1,w-2.2,d,head+1.1,'silver',omit=(0,1,3))
    f.slab(2.2,0,base-1,w-2.2,d,base+1,'silver',omit=(0,1,3))
    f.slab(mid-2,0,base+1,mid+2,d,head-1,'silver',omit=(3,4,5))
    f.slab(mid-2,.8,2,mid+2,d,base-1,'iron',omit=(0,1,3,4,5))
    # The old north door pulls remain in place, with their ends tied to
    # the metal door stiles. The unused reverse elevation is now plain steel.
    for side in (-1,1):
        x = mid+side*4.15
        f.slab(x-2.15,1,base+1,x+2.15,2,head-1,'iron',omit=(4,5))
        if f.sign < 0:
            x = mid+side*5.5
            f.slab(x-.8,-1.3,56,x+.8,1,71,'silver',omit=(3,))
    for a,b in ((2.2,mid-2),(mid+2,w-2.2)):
        f.slab(a,d-.5,base+1,b,d,head-1,'wc_smoke',omit=(0,1,3,4,5))
        c = (a+b)/2
        f.slab(a,.8,2,b,d,base-1,'iron',top='silver',omit=(0,1,3,4,5))
        f.slab(a+.6,0,2.6,b-.6,.8,base-1.6,'silver',omit=(3,))
        f.slab(c-11,-.8,9,c+11,0,13,'rb_gasket',omit=(3,))
        f.slab(c-11,-1.9,11.6,c+11,-.8,13.2,'iron',omit=(3,))
        levels = [base+1,h*(1-296/512),h*(1-194/512),head-1]
        for row,(lo,hi) in enumerate(zip(levels,levels[1:])):
            if row:
                # Clear the original pulls which end 1 HU inside the doors.
                f.slab(a,2,lo-1.3,b,d-.5,lo,'silver',omit=(0,1,3))
            # Empty slots occur in different places on the four cabinets.
            # Keep the door stiles free and the stock just behind their line.
            for i in range(5):
                if rng.random() < (.18 if row==0 else .31):
                    continue
                x = a+4+(i+.5)*(b-a-8)/5
                H = min(hi-lo-3,rng.choice((10,11.8,13,15.2)))
                col = rng.choice(('sage','uc_steel','rb_red','seat','rb_housing'))
                if row and (i+row+index)%3:
                    f.bottle(x,lo,3.55,H,'wood','paper',col if i==1 else 'deskwhite')
                    counts['jars'] += 1
                else:
                    r = rng.choice((2.65,3.4,3.78))
                    v = rng.choice((2.4,3.3,4.5))
                    f.slab(x-r,v,lo,x+r,d-1,lo+H,'paper',top='deskwhite',omit=(3,4))
                    f.slab(x-r,v-.27,lo+H-4,x+r,v,lo+H-1.65,col,omit=(3,))
                    counts['cartons'] += 1
    counts['cupboards'] += 1


def _drinks(f, counts):
    """Keep the old Chinese legend and pricing. The five actual shelves are
    separated by stepped steel rails. Empty lanes follow the original stock."""
    X = lambda x: x*f.w/512
    Z = lambda y: (1024-y)*f.h/1024
    d = f.depth
    a,b = X(29),X(366)
    f.rim(1.5,1.5,f.w-1.5,f.h-1.5,1.45,'rb_red')
    f.rim(a,Z(798),b,Z(118),1.4,'rb_gasket')
    f.rim(X(390),Z(609),X(486),Z(238),1.4,'iron')
    f.rim(X(32),Z(963),X(366),Z(842),1.35,'rb_gasket')
    # Rolled metal flap on the chute. Recess the original legend behind it.
    f.slab(X(34),.6,Z(952),X(364),d,Z(940),'iron',top='silver',omit=(3,))
    f.slab(X(34),0,Z(852),X(364),d,Z(842),'iron',omit=(3,5))
    for i in range(7):
        h = Z(957-19*i)
        f.slab(X(401),1,h,X(479),d,h+.95,'rb_gasket',omit=(3,))
    for j in range(4):
        for i in range(3):
            x,h = X(400+27*i),Z(414+31*j)
            f.slab(x,d-1.45,h,x+2.98,d,h+2.65,'iron',top='silver',omit=(3,))
    colours = {'r':'rb_red','o':'birch','b':'uc_steel','g':'sage','w':'paper','p':'seat'}
    stock = ('rroobb','oo..ww','bbwwg.','ww.gpp','.gpprr')
    f.slab(a,d-.55,Z(798),b,d,Z(118),'wc_smoke',omit=(0,1,3,4,5))
    for j, row in enumerate(stock):
        z = Z(233+133*j)
        f.slab(a,.9,z-2.65,b,d-.55,z,'iron',top='silver',omit=(0,1,3))
        f.slab(a,.4,z-1.3,b,.9,z+.55,'rb_housing',omit=(0,1,3))
        for i, kind in enumerate(row):
            if kind == '.':
                continue
            x = X(68+52*i)
            col = colours[kind]
            f.bottle(x,z,3.08,11.3,'silver',col,col,drink=True)
            counts['drinks'] += 1
    counts['machines'] += 1


def install(s):
    """Run after the other furniture passes, before plan_course."""
    if hasattr(s,'close_scenery'):
        return s.close_scenery
    group = {10:'xy1',11:'hospital'}.get(s.chapter)
    if not group or group not in s.ch.active:
        return {}
    initial, old = len(s.surfaces), (s.group, s.tier)
    counts = Counter()
    try:
        for o in list(s.boxes):
            if o.group != group or o.owner or not collision_brush(o):
                continue
            s.group, s.tier = o.group, o.tier
            l,b,z,r,t,h = o.b
            if (group == 'xy1' and o.mats[0] == 'xdu/vending' and
                    (r-l,t-b,h-z) == (57,77,126)):
                _drinks(_Case(s,o,0,9),counts)
            elif (group == 'hospital' and o.mats[2:4] == ['xdu/med']*2 and
                  (t-b,h-z) == (50,107) and 120 <= r-l <= 122):
                side = 2 if b > s.cores[group][1] else 3
                _medicines(_Case(s,o,side,13),counts['cupboards'],counts)
    finally:
        s.group, s.tier = old
    new = s.surfaces[initial:]
    if hasattr(s,'geometry'):
        s.geometry.extend((poly,key) for g,t,poly,key in new)
    counts['facets'] = len(new)
    s.close_scenery = dict(counts)
    return s.close_scenery
