"""Small 1F vignettes. All meshes stay in Valve's original pak01."""
from math import cos, sin, radians
from random import Random


# Path, half-width, half-depth, height and vertical pivot above support.
# Rounded outwards from the installed LOD0 vertex bounds, in Hammer units.
_MODELS = {
    'iv': ('props_unique/hospital/iv_pole', 13, 13, 62, 0),
    'medcart': ('props_c17/hospital_cart01', 13, 9, 35, 17),
    'intercom': ('props_equipment/intercom', 3, 4, 10, 5),
    'breaker': ('props_lab/powerbox02b', 7, 7, 26, 12.9),
    'extinguisher': ('props/cs_office/fire_extinguisher', 9, 6, 25, 0),
    'cooler': ('props_interiors/water_cooler', 10, 8, 66, 0),
    'bin': ('props_interiors/trashcan01', 13, 13, 55, 0),
    'landline': ('props_interiors/phone', 6, 4, 4, 0),
    'directory': ('props_downtown/phone_book', 7, 6, 5, 0),
    'clipboard': ('props_interiors/clipboard01', 8, 5, 2, 0),
    'filebox': ('props/cs_office/file_box', 14, 7, 17, 0),
    'drawers': ('props/cs_office/file_cabinet1', 14, 11, 63, 0),
    'parcel': ('props/cs_office/cardboard_box01', 13, 12, 20, 0),
    'papers': ('props/cs_militia/newspaperstack01', 14, 14, 25, 0),
    'suitcase': ('props_unique/airport/luggage2', 5, 17, 25, 0),
    'holdall': ('props_unique/airport/luggage4', 7, 16, 22, 0),
    'can': ('props_junk/garbage_sodacan01a', 2, 2, 7, 3.1),
    'mealbox': ('props_junk/garbage_fastfoodcontainer01a', 3, 5, 2, 1),
    'fanmotor': ('props_downtown/fan_ceiling32', 11, 11, 33, 32),
    'fanblade': ('props_downtown/fan_ceiling_blade_static', 5, 40, 4, 3.3),
}


def dress(s):
    start = len(s.props)
    original = s.props[:]
    dorms = ('ht', 'zy', 'dx')
    for key, x, y, w, d in s.buildings:
        if key not in (*dorms, 'admin', 'act', 'hospital', 'xy2'):
            continue
        rng = Random(key + '/night-shift')
        a, c = w//2, d//2
        occupied = [q.b for q in s.boxes if q.b[2] < 184 and q.b[5] > 6
                    and q.b[0] < x+a and q.b[3] > x-a and q.b[1] < y+c and q.b[4] > y-c]
        local = []
        for obj in original:
            u, v, z = obj['origin']
            if abs(u-x) >= a or abs(v-y) >= c or not 0 <= z < 184:
                continue
            local.append(obj)
            kind = obj['kind']
            if kind in ('workdesk', 'bed'):  # already boxed
                continue
            r = {'mug': 5, 'mouse': 5, 'books': 14, 'monitor': 19,
                 'keyboard': 15, 'sofa': 54, 'litter': 32}.get(kind, 25)
            occupied.append((u-r, v-r, z-4, u+r, v+r, z+50))

        def clear(u, v, z, rx, ry, h):
            return not any(l < u+rx and r > u-rx and b < v+ry and t > v-ry
                           and lo < z+h and hi > z for l,b,lo,r,t,hi in occupied)

        def put(kind, u, v, yaw=0, base=6):
            name, hw, hd, h, offset = _MODELS[kind]
            co, si = round(abs(cos(radians(yaw))),8), round(abs(sin(radians(yaw))),8)
            pivot = u
            if kind in ('intercom','extinguisher'):
                hw /= 2
                u += hw if yaw==0 else -hw
            rx, ry = hw*co+hd*si, hd*co+hw*si
            if len(s.props)-start >= 220 or not clear(u,v,base,rx,ry,h):
                return False
            s.prop(kind, 'models/'+name+'.mdl', pivot,v,base+offset,yaw%360)
            occupied.append((u-rx,v-ry,base,u+rx,v+ry,base+h))
            return True

        # The through lanes and both room entrances remain open. Mounting
        # pivots for the intercom and extinguisher are on their back plates.
        hand = rng.choice((-1,1))
        put('intercom', x+hand*130, y-161, 180 if hand>0 else 0, 56)
        put('breaker', x+hand*123, y-203, 180 if hand>0 else 0, 58)
        put('extinguisher', x-hand*130, y+167, 0 if hand>0 else 180, 17)
        put('cooler', x+hand*(a-109),y+86,0)
        put('bin', x+hand*(a-144),y+80)
        put('can', x+hand*(a-164),y+68,74)
        put('papers' if key in dorms else 'filebox', x-hand*(a-145),y-76,7)
        put('clipboard',x-hand*(a-183),y-63,rng.randrange(360))

        bedrooms = set()
        for item in local:
            u,v,z = item['origin']
            if z != 6:
                continue
            i,j = (1 if u>x else -1), (1 if v>y else -1)
            if item['kind']=='bed' and key=='hospital':
                head = 1 if item['yaw']==90 else -1
                put('iv',u+head*65,v+7*j,rng.randrange(360))
                put('medcart',u-head*68,v-6*j,rng.randint(-12,12))
            if item['kind']!='workdesk':
                continue
            if key in dorms:
                bedrooms.add((i,j))
                if rng.random()<.76:
                    put(rng.choice(('mealbox','can','clipboard')),u+8*i,
                        v+rng.choice((-36,36)),rng.randrange(360),38)
                continue
            put(rng.choice(('landline','clipboard','directory')),u+37*j,v-4*j,
                rng.randint(-14,14)+(180 if j>0 else 0),38)
            put('can',u-39*j,v+7*j,rng.randrange(360),38)
            if abs(u-x) > a/2+64:
                put('drawers',x+i*(a-68),y+j*127,180 if j<0 else 0)
                put('filebox',x+i*(a-103),y+j*125,4)
                put('papers',x+i*(a-137),y+j*131,-5)

        for i,j in sorted(bedrooms):
            mid = x+i*(147+(a-168)//2)
            cy = y+j*(111+(c-121)//2)
            put(rng.choice(('suitcase','holdall')),mid-24,y+j*(c-35),
                rng.randint(76,103))
            if rng.random()<.55:
                put('parcel',mid+17,y+j*(c-40),rng.randint(-9,9))
            put('mealbox',mid-61,y+j*(c-97),rng.randrange(360))
            # Verify the entire sweep and the overhead slab before installing
            # either part. The blade's pivot sits just below the motor.
            if (len(s.props)-start <= 218 and clear(mid,cy,148,41,41,36)
                and any(o.b[2]==184 and o.b[0]<=mid<=o.b[3] and
                        o.b[1]<=cy<=o.b[4] for o in s.boxes)):
                put('fanmotor',mid,cy,0,152)
                put('fanblade',mid,cy,rng.randrange(180),148)
