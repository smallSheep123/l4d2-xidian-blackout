"""South turn on the east podium and the door to the upper stand.

The connection of the terrace across the front of the annex is visible in
the campus navigator. The inside of the vomitory, including the short change
in level, is a game interpretation. No lower passage is filled in.
"""
from .fixtures import prop,rod
from .world import xy
from source import HIDE
from copy import copy

def public_deck(s,x,y):
    s.group='sport'
    s.tier=0
    # Platform over the north door of the annex extends to the turn below
    # the sloped bronze wall. Below is the original 168-HU arch.
    s.box(x-180,y-1632,169,x,y-1380,196,'so_pier',sides={4:'ceiling'},structural=True)
    s.box(x-180,y-1380,169,x+180,y-1248,196,'so_pier',sides={4:'ceiling'},structural=True)
    # Raised sill at the opening in the acoustic baffle. The division of
    # entry paths keeps the lower southern lobby and its headroom intact.
    s.box(x+180,y-1512,196,938*48,y-1496,247,'so_pier',structural=True)
    s.box(x-192,y-1949,196,x-178,y-1504,244,'so_pier',structural=True)
    for a in (-1,1):
        k=x+a*176
        for lo,hi,h in ((-1514,-1369,196),(-1369,-1248,196),(-1248,-1104,160),(-1104,-742,160)):
            s.box(k-7,y+lo,h-1,k+7,y+hi,313,'so_foyer',sides={0:'iron' if hi==-1369 else 'so_foyer'},structural=True)
            s.skin(k-10,y+lo,h-3,k+10,y+hi,h+22,'so_pier')
        for t in (-1496,-1385,-1249,-1110,-995,-853,-756):
            s.box(k-9,y+t-5,184,k+9,y+t+5,316,'iron',structural=True)
        s.box(k-22,y-1509,196,k+22,y-1490,315,'so_pier',structural=True)
        rod(s,(x+a*156,y-1333,234),(x+a*156,y-1248,234),3.4,'silver',6)
        rod(s,(x+a*156,y-1248,234),(x+a*156,y-1104,198),3.4,'silver',6)
        rod(s,(x+a*156,y-1104,198),(x+a*156,y-997,198),3.4,'silver',6)
    for i in range(3):
        Y=y-1248+48*i
        h=184-i*12
        s.box(x-180,Y,137,x+180,Y+48,h,'so_pier',sides={4:'ceiling',5:'floor'},structural=True)
        s.skin(x-171,Y,h,x+171,Y+6,h+1,'gold',faces=(5,))
    s.box(x-180,y-1104,133,x+180,y-720,160,'so_pier',sides={4:'ceiling',5:'floor'},structural=True)
    for h,t in ((320,-1462),(320,-1106),(320,-839)):
        s.skin(x-70,y+t-11,h-12,x+70,y+t+11,h-5,'tube',(4,))
        s.pools.append((x,y+t,h-53,(81,91,88),264))
    # Hinge post, guard rail and a pair of folding seats along the southern return.
    s.box(x-184,y-1518,196,x+184,y-1499,309,'so_foyer',structural=True).tier=-1
    s.box(x-183,y-1512,295,x+183,y-1498,319,'iron',structural=True)
    s.skin(x-142,y-1515,295,x+142,y-1512,300,'tube',(4,))
    for i in range(0,8,2):
        a=x+264+107*i
        prop(s,'bench','urban/bench002',a,y-1554,196,-90)
        s.box(a-48,y-1575,196,a+48,y-1535,228,HIDE,structural=True)
    for u in (907,914,920,925,932,936):
        a,b=xy(u,347.35)
        s.box(a-9,b-5,196,a+9,b+5,328,'iron',structural=True)
        s.box(a-20,b,293,a+20,b+23,307,'silver').visual_only=True
        s.skin(a-16,b+4,290,a+16,b+23,293,'tube',(4,))
        s.pools.append((a,b+36,265,(97,86,57),303))
    s.tier=2
    s.look('远望谷 · 平台转入上层看台',920.8,350.3,178,196)
    s.look('远望谷 · 南侧观众通道',911,361.6,90,196)
    s.adjust('sport',stand_door)
    s.tier=0

def stand_door(s,x,y,w,d):
    out=[]
    for o in s.boxes:
        if o.group!='sport' or not getattr(o,'legacy',False):
            out.append(o)
            continue
        a,b,z,A,B,h=o.b
        if b<y-870 or b>y-655 or a>x+112 or A<x-112 or z>=314 or h<=160:
            out.append(o)
            continue
        if o.part=='@stands' and a>=x-140 and A<=x+140:
            continue
        if b==y-862 and z==159:continue
        # Leave a 190-HU break in the cladding; only the lower doorway
        # has a lintel at 132, now supported by the floor at 160.
        if b>=y-752 and B<=y-720 and o.part=='sport':
            if h>301:
                cap=copy(o);cap.b=(a,b,301,A,B,h);out.append(cap)
            if a<x-95:
                side=copy(o);side.b=(a,b,z,x-95,B,min(301,h));out.append(side)
            if A>x+95:
                side=copy(o);side.b=(x+95,b,z,A,B,min(301,h));out.append(side)
            if z<160:
                low=copy(o);low.b=(max(a,x-95),b,z,min(A,x+95),B,160)
                if low.b[0]<low.b[3]:out.append(low)
            continue
        out.append(o)
    s.boxes[:]=out
    s.tier=2
    for i in (-1,1):
        v=x+i*95
        s.box(v-6,y-753,160,v+6,y-717,301,'silver',structural=True)
        s.box(v-7,y-754,176,v+7,y-716,181,'gold').visual_only=True
    s.box(x-95,y-752,274,x+95,y-720,301,'silver',structural=True)
    s.skin(x-34,y-743,272,x+34,y-724,274,'tube',(4,))
    s.pools.append((x,y-698,244,(107,90,49),229))
    f=next(f for f in s.upper if f.get('_group')=='sport' and f['z']==160 and f['bounds'][1]<y)
    f['podium_gate']=True
    s.tier=0

