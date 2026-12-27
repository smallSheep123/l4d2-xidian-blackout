"""Three canteens. Fit the kitchen to each existing six-window pass.

The old back elevation and printed row of dishes have real depth now.
u runs along the row, v goes into the kitchen from the public edge of
the serving surface and z=0 is the upper face of that surface. Keep the
original queue, collision, lights, stock cooking equipment and switches.
"""
from collections import Counter
from math import cos, sin, tau

from .indoor_depth import _Bay


_ROOM = {5: 'dxc', 12: 'zcant', 14: 'hc'}
_TILES = {'dxc': 'uc_ceramic', 'zcant': 'ed_tile', 'hc': 'nic_ceramic'}


class _Pass(_Bay):
    def local(self, p):
        x, y, z = p
        a, b = (x, y) if self.k else (y, x)
        return a-self.start, (b-self.front)*self.sign, z-self.z

    def turned(self, u, v, levels, n=8):
        """Revolve a stepped cross-section, including inward rolled lips."""
        unit = [(cos(tau*(i+.5)/n), sin(tau*(i+.5)/n)) for i in range(n)]
        last = None
        for r, z, key in levels:
            loop = [(u+r*x, v+r*y, z) for x, y in unit]
            if last:
                for i, (x, y) in enumerate(unit):
                    a, b = unit[i-1]
                    self.face((last[i-1], last[i], loop[i], loop[i-1]), key,
                              ((a+x)*(z-h), (b+y)*(z-h), 2*(R-r)))
            last, R, h = loop, r, z
        self.face(loop, key, (0, 0, 1))

    def stem(self, u, v, z, U, V, Z, radius, key):
        """A slightly tilted square section, with its lower end in a holder."""
        a = [(u+x*radius, v+y*radius, z) for x, y in ((-1,-1),(1,-1),(1,1),(-1,1))]
        b = [(x+U-u, y+V-v, Z) for x, y, _ in a]
        self.face(b, key, (0, 0, 1))
        for i, normal in enumerate(((-1,0,0), (0,-1,0), (1,0,0), (0,1,0))):
            self.face((a[i-1], a[i], b[i], b[i-1]), key, normal)


def _rows(s, group):
    """Pair by rear plane, not by box index or the order of the menu boards."""
    walls, tops = [], []
    for o in s.boxes:
        if o.owner or o.group != group:
            continue
        if 'xdu/backkitchen' in o.mats:
            walls.append((o, o.mats.index('xdu/backkitchen')))
        elif o.mats[5] == 'xdu/trays' and max(o.b[3]-o.b[0], o.b[4]-o.b[1]) > 430:
            tops.append(o)
    for top in tops:
        for wall, side in walls:
            f = _Pass(s, top.b, side)
            f.z = top.b[5]
            D = (wall.b[f.k+3*(side%2)]-f.front)*f.sign
            if D not in (98, 112) or not (wall.b[2] < f.z < wall.b[5]):
                continue
            if max(abs(wall.b[i]-top.b[i]) for i in (1-f.k, 4-f.k)) > 20:
                continue
            # A tile pattern has a constant scale across the entire row.
            wall.mats = list(wall.mats)
            wall.mats[side] = 'xdu/'+_TILES[group]
            wall.mode = 'tile'
            top.mats = list(top.mats)
            top.mats[5] = 'xdu/silver'
            top.mode = 'tile'
            f.depth = D
            f.pitch = f.w/6
            f.group = group
            f.compact = group == 'hc'
            f.bell = (group == 'zcant' and f.z == 56 and f.k == 1 and f.sign == 1
                      and D == 98 and any(o.owner and o.owner.get('targetname') == 'egg_bell'
                                          and abs(f.local(o.b[:3])[0]-166) < 1
                                          for o in s.boxes))
            f.hc_steam = (f.compact and D == 98 and f.z == 56 and
                          any(o.group == group and o.b[2:6:3] == (61, 63)
                              and 0 < f.local(o.b[:3])[0] < f.w for o in s.boxes))
            f.front_items, f.cook = [], []
            for p in s.props:
                if p.get('_group') != group:
                    continue
                u, v, z = f.local(p['origin'])
                if not (0 < u < f.w and -9 < v < D):
                    continue
                if p['kind'] == 'kitchen' and -53 < z < -45:
                    f.cook.append(u)
                if not (0 <= z <= 10 and v < 60):
                    continue
                # The till at the bell is visible in two different renderers.
                # Keep it in use at the empty right-hand end of the same bank.
                if f.bell and p['kind'] == 'register' and abs(u-200) < 1:
                    u, v = f.w-24, 15
                    p['origin'] = list(f.point(u, v, 0))
                # Two old pads sat through the centre mullion.
                if (D == 98 and p['kind'] == 'clipboard' and
                        abs(u-f.w/2) < 2 and v < 24):
                    # One of the two windows immediately to the right has
                    # takeaway cartons. Use the space behind its till.
                    if f.hc_steam:
                        u, v = 318, 31
                    else:
                        u += 15
                    p['origin'] = list(f.point(u, v, z))
                f.front_items.append((u, v))
            s.group, s.tier = group, top.tier
            yield f
            break


def _chopsticks(f, u, v):
    """Scratched steel pot in a dark red sleeve. A spoon rests against the rim."""
    f.turned(u, v, [(4.55,0,None), (4.9,.8,'iron'), (5.1,1.1,'silver'),
                    (5.15,8.1,'red'), (5.4,8.6,'silver'), (5.4,9.2,'silver'),
                    (4.85,9.2,'rb_lip'), (4.7,7.7,'rb_gasket')], 12)
    for i, (x,y,a,b,z) in enumerate(((-2.9,.5,-5,.6,16.3), (-2.3,-1,-3.5,-1.9,17.6),
                                      (-1.4,1,-2.8,2,17), (0,-1.5,-.7,-2,15.7),
                                      (.4,1.6,1.8,2.7,17.9), (1.6,-1.8,3.2,-2.7,16))):
        f.stem(u+x,v+y,7.7,u+a,v+b,z,.35,'birch' if i % 3 else 'wood')
    f.stem(u+2.8,v+.5,7.7,u+5,v+.5,15.2,.49,'silver')
    # Curved scoop, with a bright narrow rim on the shadowed face.
    profile = [(-1,0),(1,0),(1.7,1.6),(1.3,3.5),(0,4.3),(-1.3,3.5),(-1.7,1.6)]
    outer = [(u+5+x+z*.26, v, 15+z) for x,z in profile]
    inner = [(x, v+1, z) for x,y,z in outer]
    for i in range(len(outer)):
        f.face((outer[i-1],outer[i],inner[i],inner[i-1]), 'silver',
               (outer[i][2]-outer[i-1][2], 0, outer[i-1][0]-outer[i][0]))
        f.face((outer[i-1],outer[i],(u+5.5,v+.8,17)), 'iron' if i in (1,2,3) else 'silver',
               (0,-1,0))
    f.face(inner, 'silver', (0,1,0))


def _urn(f, u, v, z):
    """Insulated boiler. A red tap and a vertical level gauge face the server."""
    f.turned(u, v, [(10,z,None),(10,z+3,'rb_gasket'),(10.25,z+4,'iron'),
                    (10.25,z+28,'silver'),(10.6,z+29,'iron'),(10.6,z+30,'silver'),
                    (3,z+31.8,'silver'),(2,z+33,'rb_gasket'),(2.6,z+34.4,'iron')], 12)
    f.slab(u-1,v-15,z+6,u+1,v-9.85,z+8,'iron')
    f.slab(u-1,v-15,z+4.1,u+1,v-13,z+6,'silver',omit=(5,))
    f.slab(u-.8,v-14,z+8,u+.8,v-11,z+10,'red',omit=(4,))
    f.slab(u+2,v-10.4,z+9,u+4,v-9.2,z+25,'rb_housing',omit=(3,))
    for hand in (-1,1):
        x = u+hand*11.8
        f.slab(x-2,v-2,z+22,x+2,v+2,z+24,'rb_gasket')


def _steamer(f, u, d, z):
    """A cabinet with one pan drawn forward, an open rail and a side control."""
    f.slab(u-23,d-24,z,u+23,d,z+42,'iron',top='silver',omit=(3,4))
    f.slab(u-21,d-24.6,z+2,u+13,d-24,z+40,'rb_gasket',omit=(3,))
    for j in range(4):
        h, v = z+3+9.4*j, d-(36 if j==1 else 26)
        f.slab(u-20,v,h,u+12,d-24.6,h+6.6,'iron',top='silver',omit=(3,))
        f.slab(u-20.5,v-.7,h+6.6,u+12.5,d-24.6,h+7.5,'silver',omit=(3,4))
        if j == 1:
            f.slab(u-19,v+.45,h+7.5,u+11,d-25,h+7.8,'rb_housing',omit=(4,))
        f.slab(u-12,v-1.5,h+3,u+4,v,h+4.7,'silver',omit=(3,))
    f.slab(u+14,d-24.75,z+2,u+22,d-24,z+40,'rb_housing',omit=(3,))
    for j in range(3):
        x, h = u+16.4, z+13+j*6.3
        f.slab(x,d-26,h,x+3,d-24.75,h+2.4,('red','iron','rb_lip')[j],omit=(3,))
    f.slab(u+15,d-25,z+32,u+21,d-24.75,z+37,'rb_gasket',omit=(3,))


def _vessel(f, u, v, z, bamboo=False, small=False):
    """Stacked steam baskets, or a soup kettle with a separate lifting knob."""
    if bamboo:
        levels = [(12,z,None),(12,z+2,'wood')]
        for j in range(2 if small else 3):
            levels.extend(((12,z+8+7*j,'birch'),(12,z+9+7*j,'wood')))
        h = levels[-1][1]
        levels.extend(((10.6,h+1.8,'birch'),(2,h+2,'birch'),(2,h+4.2,'wood')))
    else:
        levels = [(9,z,None),(11,z+2,'iron'),(11,z+15,'silver'),(11.7,z+16,'iron'),
                  (9.5,z+17,'silver'),(2.2,z+18.5,'silver'),(2.2,z+21,'rb_gasket')]
    f.turned(u, v, levels, 6 if small else 10)
    if not bamboo:
        for side in (-1,1):
            # At the handle the wall follows the polygon's apothem.
            x = u+side*(11*cos(tau/(12 if small else 20))+2.2)
            f.slab(x-2.5,v-3,z+11,x+2.5,v+3,z+13,'rb_gasket')


def _rack(f, u, d, blade):
    """Hooks and utensils in the actual clear space below the existing hood."""
    f.slab(u-25,d-3,33,u+25,d,35.1,'iron',top='silver',omit=(3,))
    for j in range(2 if f.compact else 3):
        a = u-15+j*12
        h = 12+(j+1)%3*2
        wide = blade and j != 1
        f.slab(a-.8,d-4,h+6,a+.8,d-2,34,'wood' if wide else 'silver')
        if f.compact:
            f.slab(a-2.3,d-4,h,a+2.3,d-2,h+6,'silver',omit=(5,))
            continue
        if wide:
            profile = [(-3,0),(2,.5),(3,2),(3,6),(-3,6)]
        else:
            profile = [(-1.1,0),(1.1,0),(2.7,1.8),(2.4,4.5),(.9,6),(-.9,6),
                       (-2.4,4.5),(-2.7,1.8)]
        front = [(a+x,d-4.2,h+z) for x,z in profile]
        back = [(x,d-2.9,z) for x,y,z in front]
        if wide:
            f.face(front,'silver',(0,-1,0))
        else:
            for k in range(len(front)):
                f.face((front[k-1],front[k],(a,d-3.1,h+3)),'silver' if k>3 else 'iron',
                       (0,-1,0))
        for k in range(len(front)):
            f.face((front[k-1],front[k],back[k],back[k-1]),'silver',
                   (front[k][2]-front[k-1][2],0,front[k-1][0]-front[k][0]))
        f.face(back,'iron',(0,1,0))


def _sink(f, u, d, z):
    """A raised basin with a dark well and a wall-mounted swan-neck tap."""
    f.slab(u-19,d-24,z,u+19,d-3,z+3,'iron',top='rb_gasket',omit=(4,))
    for a,b,A,B in ((-19,-24,19,-22),(-19,-5,19,-3),(-19,-22,-17,-5),(17,-22,19,-5)):
        f.slab(u+a,d+b,z+3,u+A,d+B,z+5,'silver',omit=(4,))
    f.slab(u-1,d-2.4,z,u+1,d,z+20,'iron',omit=(3,4))
    f.slab(u-1,d-12,z+18,u+1,d-2.4,z+20,'silver',omit=(3,))
    f.slab(u-1,d-12,z+15,u+1,d-10,z+18,'silver',omit=(5,))
    f.slab(u-5,d-4,z+7,u+5,d-2.4,z+9,'iron',omit=(3,))


def _well(f, u, v, twin):
    """Steam table on the counter. One pan can be left uncovered and empty."""
    w = 22 if twin else 12
    f.slab(u-w,v-11,0,u+w,v+11,4.7,'iron',omit=(4,5))
    f.slab(u-w-.7,v-11.7,4.7,u+w+.7,v+11.7,5.7,'silver',omit=(4,))
    for j,c in enumerate((u-11,u+11) if twin else (u,)):
        f.slab(c-9.9,v-10,5.7,c+9.9,v+10,6.25,'rb_gasket',omit=(4,))
        if j == 0:
            f.slab(c-9.4,v-9.5,6.25,c+9.4,v+9.5,7,'silver',omit=(4,))
            f.slab(c-3,v-1,7,c+3,v+1,8.6,'iron',omit=(4,))


def _steam_lids(f, c, k, counts):
    """Folded lids over the four existing HC table wells, not a second well."""
    if k not in (1,2,4,5):
        return
    for off in (-17, 0, 17):
        a = c+off
        if any(abs(x-a)<13 and abs(y-21)<17 for x,y in f.front_items):
            continue
        f.slab(a-7.9,11,7.3,a+7.9,32,8,'iron',omit=(4,))
        f.slab(a-7.4,11.5,8,a+7.4,31.5,8.7,'silver',omit=(4,))
        f.slab(a-1,18,8.7,a+1,25,10.1,'iron',omit=(4,))
        counts['lids'] += 1


def _bench(f, c, half):
    # Inset below the real pass shelf. The cupboard continues down to the floor.
    a, b, d = c-half, c+half, f.depth
    f.slab(a,d-24,-50,b,d,-6,'iron',omit=(3,4,5))
    f.slab(a-1,d-26,-6,b+1,d,-3,'silver',omit=(3,))
    if not f.compact:
        f.slab(c-1,d-24.5,-46,c+1,d-24,-6.1,'rb_gasket',omit=(3,4,5))
        for x in (c-5,c+5):
            f.slab(x-1,d-26,-21,x+1,d-24,-10,'silver',omit=(3,))


def _rear(f, c, k, n, counts):
    d = f.depth
    if any(abs(x-c)<2 for x in f.cook):
        if not f.compact or k % 2 == 0:
            _rack(f,c,d,(k+n)%2)
            counts['rack'] += 1
        return
    half = min(f.pitch/2-5, 50)
    if k in (0,5):
        half = min(half, f.pitch/2-18)
    _bench(f,c,half)
    counts['bench'] += 1
    # Sealed dining galleries retain counters and cabinets. Spend the
    # remaining BSP vertices on cookware in the playable ground-floor bays.
    if f.z>=206:
        return
    if f.bell and k == 1:
        _steamer(f, c-21,d,-3)
        _urn(f, c+23,d-13,-3)
        counts['bell_rear'] += 1
    elif f.compact:
        if (k+n) % 3 == 1 and half > 25:
            _sink(f,c,d,-3)
            counts['sink'] += 1
        else:
            _vessel(f,c,d-13,-3,(k+n)%3==0,True)
            counts['kettle'] += 1
    elif (k+2*n)%5 == 1:
        _sink(f,c,d,-3)
        counts['sink'] += 1
    elif (k+2*n)%5 == 2:
        _steamer(f,c,d,-3)
        counts['steamer'] += 1
    elif (k+2*n)%5 == 3:
        _urn(f,c,d-13,-3)
        counts['boiler'] += 1
    else:
        _vessel(f,c-11,d-13,-3,(k+n)%2==0)
        if half > 38:
            _vessel(f,c+20,d-13,-3,(k+n)%2!=0, True)
        counts['kettle'] += 1


def _front(f, c, k, n, counts):
    if f.hc_steam:
        _steam_lids(f,c,k,counts)
        return
    if f.bell and k < 2:
        if k == 1:
            _chopsticks(f,c+24,16)
            counts['cutlery'] += 1
        return
    if f.compact and (k+n) % 2:
        return
    a, b = c-f.pitch/2+7, c+f.pitch/2-7
    v = 29 if f.depth == 112 else 22
    # Count a register, a stack of plates or a knocked-over meal as occupied.
    for twin in (True, False):
        w = 23 if twin else 13
        for delta in (0,-20,20,-34,34,-49,49):
            u = c+delta
            if u-w<a or u+w>b:
                continue
            if any(abs(x-u)<w+11 and abs(y-v)<24 for x,y in f.front_items):
                continue
            _well(f,u,v,twin)
            counts['wells'] += 1
            return


def install(s):
    """After easter_wings and model_seams, before plan_course or sector.finish."""
    if hasattr(s,'kitchen_depth'):
        return s.kitchen_depth
    group = _ROOM.get(s.chapter)
    if not group or group not in s.ch.active:
        return {}
    counts = Counter()
    initial, old = len(s.surfaces), (s.group, s.tier)
    try:
        for n, f in enumerate(_rows(s,group)):
            counts['passes'] += 1
            for k in range(6):
                c = (k+.5)*f.pitch
                _rear(f,c,k,n,counts)
                _front(f,c,k,n,counts)
    finally:
        s.group, s.tier = old
    new = s.surfaces[initial:]
    if hasattr(s,'geometry'):
        s.geometry.extend((poly,key) for g,t,poly,key in new)
    counts['facets'] = len(new)
    s.kitchen_depth = dict(counts)
    return s.kitchen_depth
