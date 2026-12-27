"""D-front cascade and planted commons. See docs/入校实景.md.
Green zones based on the existing OSM extract; individual trees are scenic.
"""
from source import HIDE
import json,math,random
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw
from dressing import MODELS

@lru_cache(None)
def greens():
    import numpy as np
    s=Image.new('L',(1001,1179))
    d=ImageDraw.Draw(s)
    for o in json.loads(Path(__file__).with_name('survey.json').read_text('utf8'))['objects']:
        t=o['tags']
        v=2 if t.get('natural') in ('wood','scrub') else 1 if t.get('leisure')=='park' else 0
        if not v:continue
        pts=[(int(np.interp(x,[0,131,334,465,530,604,944,1010],[7,145,347,465,534,604,942,998])),
            1000-int(np.interp(y,[-248,-145,0,190,263,399,512,590,673,834,899,1000],
                    [-170,-142,0,184,258,372,483,580,666,813,897,988]))) for x,y in o['poly']]
        if len(pts)>2:d.polygon(pts,fill=v)
    return s

def dress(s):
    b=s.box
    # Clock above the west return of D, a raised walkway over the bus lane,
    # louvred faces and two smaller end structures at the back of the fan.
    for i in (-1,1):
        u=840+i*454
        for j in (-1,1):
            U=u+j*101
            b(U-97,4266,204,U+97,4740,394 if i*j<0 else 373,'nic_ceramic',
              sides={3:'nic_screen',5:'roof'},mode='fit',structural=True)
        b(u-211,4260,394,u+211,4748,410,'silver').visual_only=True
        for j in (-1,1):b(u+170*j-16,4650,3,u+170*j+16,4688,204,'stone')
    b(158,4247,182,1522,4788,204,'stone',sides={4:'ceiling'},structural=True)
    # Clock projection on the observation tower. The small gap in the
    # spine behind the radio is kept open at ground level.
    b(380,3353,1988,580,3559,2006,'silver')
    b(410,3372,2006,558,3540,2115,'glazing')
    b(426,3434,2115,441,3449,2322,'iron')
    for z in (1130,1415,1780,1900):b(379,3349,z,581,3563,z+13,'iron').visual_only=True
    for j in range(8):
        u=645+j*57
        b(u-7,2990,816,u+7,3012,1090,'iron').visual_only=True
    for z in (990,1040,1090):b(591,2991,z,1123,3021,z+10,'silver').visual_only=True
    # Twelve stone courses and dark separators flare towards the square.
    # A broad sector of each side remains at grade around the dry fountain.
    s.upper.append(dict(bounds=(158,4247,1522,4788),z=204,outdoor=True,
                        stairs=[(x,5340,0,-1,168,12,46,17) for x in (710,970)]))
    s.waypoints.append(('礼仪广场叠水平台',840,4620,204))
    for j in range(12):
        w=412+j*22
        y=4788+46*j
        z=204-j*17
        b(840-w,y,2,840+w,y+46,z,'stone',sides={3:'stone',5:'deck'},mode='tile',structural=True)
    for j in range(3):
        w=154-j*27
        b(840-w,5544-w//2,4+8*j,840+w,5544+w//2,12+j*8,'stone',structural=True)
    b(833,5537,28,847,5551,612,'silver',structural=True)
    b(831,5535,609,849,5553,621,'gold')
    for i in (-1,1):
        s.pools.append((840+i*140,5525,54,(88,69,42),208))
        for v in range(5587,7520,203):
            u=840+i*741
            if not any(l-55<u<r+55 and d-70<v<t+70 and z<100 and h>18 for o in s.boxes for l,d,z,r,t,h in (o.b,)):
                s.prop('tree',MODELS['tree'][1],u,v,3,v%360)
                b(u-10,v-10,3,u+10,v+10,144,HIDE)
    s.points.extend([('礼仪广场 · 观光塔与叠水',1055,5793,-102,5),
                     ('礼仪广场 · 两侧草坪',816,6696,-90,4)])
    groves(s)

def facets():
    # A dark raised border between the runoff channels. Keep this trim
    # independent of collision so the irregular edge cannot snag a player.
    for i in (-3,-2,-1,1,2,3):
        for j in range(12):
            y=4788+j*46
            z=205-17*j
            a=840+(402+j*22)*i/4
            c=840+(424+j*22)*i/4
            yield ((a-9,y,z),(c-9,y+46,z),(c+9,y+46,z),(a+9,y,z)),'iron'
            yield ((c-9,y+46,z),(c-9,y+46,z-17),(c+9,y+46,z-17),(c+9,y+46,z)),'iron'

def groves(s):
    # Plant only inside surveyed parks, scrub and woods. The campus uses
    # compressed footprints, so discard conflicts with rooms, paths and water.
    import precinct
    from west_blocks import LAKES,COURTS
    mask=greens().copy()
    d=ImageDraw.Draw(mask)
    for poly in LAKES:d.polygon([(x,1000-y) for x,y in poly],fill=0)
    for title,x,y,w,h,*_ in COURTS:d.rectangle((x-w/2,1000-y-h/2,x+w/2,1000-y+h/2),fill=0)
    def clear(x,y,r):
        u,v=500+x/24,525-y/24
        d.ellipse((u-r,v-r,u+r,v+r),fill=0)
    for o in s.boxes:
        l,w,z,r,t,h=o.b
        if z>272 or h<15:continue
        d.rectangle((500+l/24-4,525-t/24-4,500+r/24+4,525-w/24+4),fill=0)
    for p in s.props:
        if p['origin'][2]<130:clear(*p['origin'][:2],7 if p['kind'] in ('tree','pine') else 4)
    for p in s.waypoints+s.points:clear(p[1],p[2],8)
    for p in s.street_details:
        _,_,l,w,z,r,t,h=p
        d.rectangle((500+l/24-5,525-t/24-5,500+r/24+5,525-w/24+5),fill=0)
    for pts,w,name in precinct.raw_paths():
        d.line([(x,1000-y) for x,y in pts],fill=0,width=round(w+7))
    rng=random.Random(457)
    s.groves=[]
    s.banks=[]
    for i in range(5200):
        u,v=rng.randrange(12,985),rng.randrange(12,989)
        kind=mask.getpixel((u,1000-v))
        if not kind:continue
        x,y=(u-500)*24,(v-475)*24
        if 460<u<613 and 664<v<816 or 779<u and 158<v<420:continue
        if len(s.groves)>=104:break
        s.groves.append((u,v))
        clear(x,y,9 if kind==2 else 13)
        tree='pine' if rng.random()<.25 else 'tree'
        # Tapered planting beds take advantage of clear ground in the tree
        # belts. Keep the top flat and avoid shifting any road or doorway.
        rise=0
        if (len(s.banks)<34 and 10<u<988 and not (270<u<390 and 820<v<920)
            and not any(l-151<x<r+151 and w-145<y<t+145 and z<115 and h>10 for l,w,z,r,t,h in (o.b for o in s.boxes))
            and not any(abs(x-p[1])<260 and abs(y-p[2])<260 for p in s.waypoints+s.points)):
            rise=(48,66,81,92)[len(s.banks)%4]
            rx=88+(u%6)*8;ry=87+(v%5)*8
            s.banks.append((x,y,rx,ry,rise))
            for j in range(2):
                a=rx-26*j;c=ry-24*j
                o=s.box(x-a,y-c,1,x+a,y+c,rise if j else rise//2,'grass',structural=True)
                o.slope=True
        s.prop(tree,rng.choice(MODELS[tree][:3]),x,y,rise,rng.randrange(360))
        s.box(x-12,y-12,rise,x+12,y+12,rise+136,HIDE,structural=True)
        for j in range(4):
            a=rng.uniform(0,math.tau)
            r=rng.uniform(16,88)
            k='grass' if j>=2 else 'bush'
            s.prop(k,rng.choice(MODELS[k]),x+r*math.cos(a),y+r*math.sin(a),1+rise*(1 if r<56 else .73),rng.randrange(360))

def banks(s):
    for x,y,a,b,h in s.banks:
        def ring(rx,ry,z):
            return [(x-rx,y-ry,z),(x-rx,y+ry,z),(x+rx,y+ry,z),(x+rx,y-ry,z)]
        bottom=ring(a+34,b+38,0)
        rim=ring(a-32,b-29,h)
        yield rim,'grass'
        for j in range(4):
            yield (bottom[j-1],bottom[j],rim[j],rim[j-1]),'grass'


