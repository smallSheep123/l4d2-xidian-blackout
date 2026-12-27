"""The low presentation halls, cascade, clock, and library's cylindrical foyer."""
import math
from source import HIDE
from .world import xy,ext
from .teaching_forms import wing,hall,lit,trim,side,bridge


def _polar(x,y,r,a,z):
    return round(x+r*math.cos(a),3),round(y+r*math.sin(a),3),z


def _band(s,x,y,r,z,R,Z,key,N=32):
    for i in range(N):
        a=i*math.tau/N
        A=(i+1)*math.tau/N
        s.facet((_polar(x,y,r,a,z),_polar(x,y,R,a,Z),
                 _polar(x,y,R,A,Z),_polar(x,y,r,A,z)),key)


def vault(s,a,v,A,V,z,rise,*,roof='glazing',rib='silver',count=9):
    """Barrel skylight over the workshop's asymmetric courtyard hall."""
    def p(u,i):
        w=math.pi*i/16
        return u,round((V+v)/2-math.cos(w)*(V-v)/2,3),round(z+rise*math.sin(w),3)
    for i in range(16):
        s.facet((p(a,i),p(a,i+1),p(A,i+1),p(A,i)),'silver' if i in (0,15) else roof)
        for k in range(1,count+1):
            u=round(a+(A-a)*k/(count+1))
            def lift(pt):return (*pt[:2],pt[2]+3)
            s.facet(tuple(map(lift,(p(u,i),p(u,i+1),p(u+44,i+1),p(u+44,i)))),rib)
        for u in (a,A):
            q=(p(u,i),p(u,i+1),(*p(u,i+1)[:2],z),(*p(u,i)[:2],z))
            q=tuple(dict.fromkeys(q))
            s.facet(q if u==A else q[::-1],'iron')


def roof_lattice(s,u,v,U,V,z):
    a,b,A,B=ext(u,v,U,V)
    x,y=(a+A)//2,(b+B)//2
    # The two light-coloured spines, circular cutout and cross through it
    # are clearer in the aerial view at 01:55 than in the isometric map.
    z+=39
    for lo,hi in ((a+8,x-190),(x+190,A-8)):
        s.skin(lo,b+8,z-3,hi,B-8,z,'ed_slat',(4,5))
        for q in range(lo+8,hi,186):
            trim(s,q-6,b,z,q+6,B,z+22,'silver',(0,1,5))
    for v0 in (b,B):
        s.skin(a,v0-8,z-5,A,v0+8,z+27,'stone',(0,1,2,3,4,5))
        for q in range(a+16,A-16,510):
            trim(s,q-9,v0-9,z-75,q+9,v0+9,z-5,'silver',(0,1,2,3))
    _band(s,x,y,189,z+4,189,z+26,'stone',24)
    _band(s,x,y,172,z+26,172,z+4,'stone',24)
    _band(s,x,y,189,z+26,172,z+26,'stone',24)
    _band(s,x,y,172,z+4,189,z+4,'stone',24)
    trim(s,a,y-7,z,A,y+7,z+29,'silver')
    trim(s,x-8,b,z,x+8,B,z+29,'silver')


def _clock(s):
    # Viewed from the north the clock projects towards the axis. On the east
    # elevation the black dial occupies the north end of a long glazed box.
    # Reference BV1eJ2NYtE5k at 01:55, 02:00 and 02:03.
    x,y=xy(521,629.5)
    first=len(s.boxes)
    s.site('观光塔',518.35,626.9,523.65,632.1,2648)
    s.box(x-126,y-124,0,x+126,y+124,164,'stone',structural=True)
    for z,h in ((164,1594),(1796,2037)):
        s.box(x-126,y-124,z,x+126,y+124,h,'glazing',structural=True)
    # The two upper glazed stages keep the dial-side (north) face flush.
    for q,Q,Z,H in ((-126,126,164,884),(-126,126,884,1594),(-126,126,1798,2037),
                    (-109,110,2042,2257),(-80,78,2264,2418)):
        b,t=(y+124+q-Q,y+124) if Z>=2042 else (y-124,y+124)
        if Z>=2042:s.box(x+q,b,Z,x+Q,t,H,'glazing',structural=True)
        for f,d in enumerate((x+q,x+Q,b,t)):
            lo,hi=(b,t) if f<2 else (x+q,x+Q)
            side(s,f,d,lo,hi,Z,H,'ed_tower',offset=4)
        for i in (q,Q):
            for j in (b,t):s.skin(x+i-6,j-6,Z,x+i+6,j+6,H,'iron',(0,1,2,3))
        s.skin(x+q-12,b-12,H-5,x+Q+12,t+12,H+8,'silver',(0,1,2,3,4,5))
    # The narrow opaque machine column behind the translucent lift enclosure.
    for z,h in ((156,1594),(1796,2029)):
        s.box(x-148,y-138,z,x-126,y+134,h,'iron',structural=True)
    for k in range(170,1600,180):
        trim(s,x-132,y-132,k,x+132,y+132,k+8,'iron',(0,1,2,3))
    for a in (-54,58):
        s.skin(x+a-4,y+127,168,x+a+4,y+140,1604,'silver',(0,1,3))
    s.box(x-40,y+99,2418,x-29,y+110,2648,'iron',structural=True)
    s.box(x-152,y-188,1594,x+151,y+293,1796,'ed_glass',mode='fit',structural=True)
    for z in (1585,1796):
        s.skin(x-162,y-201,z,x+161,y+297,z+14,'silver',(0,1,2,3,4,5))
    # Retain the whole profile at a sector boundary. The dial housing and
    # three raised faces are fitted to this shared frame by dial_depth.
    for piece in s.boxes[first:]:
        piece.clock_tower=True
    s.pools.extend([(x+245,y+183,1667,(133,137,125),476),(x+37,y+386,1706,(117,131,137),468)])
    s.look('观光塔 · 楼间街东侧',551,625,172)


def _fan(s,x,y,left,right,lo):
    """Semi-circular amphitheatre, facing north.

    Stair navigation follows two parallel radii on the centreline. Each 12 HU
    collision layer follows the same chords as the visible stone. Cutting
    the fan with horizontal trapezoids keeps a character at the correct
    height even on diagonal approaches near the two outside edges.
    """
    n,run,rise=17,54,12
    from .planar import shaped
    first,cut,N=628,7,20
    top=first-cut-run
    end=top+run*n
    stairs=[(x+i,y+end,0,-1,154,n,run,rise) for i in (-91,91)]
    voids=[(left,y,x-217,y+top),(x+217,y,right,y+top)]
    s.upper.append(dict(bounds=(left,lo,right,y+top),z=204,voids=voids,
                        outdoor=True,stairs=stairs,_group=s.group,_tier=0))
    s.site('礼仪广场扇形叠水',505,676,568,(y+end+cut)/48,204)
    def p(r,i,z):return _polar(x,y,r,i*math.pi/N,z)
    for i in range(n):
        r=first+i*run
        h=204-i*rise
        # Identical chord angles keep each layer inside the next. Varying
        # the angle by course can create a 24 HU double tread on the side.
        for j in range(N//2):
            R,v,_=p(r,j,h)
            T,V,_=p(r,j+1,h)
            # 1/8-HU wide cap avoids a zero-length bevel at the very tip.
            T=max(T,x+.0625)
            shaped(s,((2*x-R,v),(R,v),(T,V),(2*x-T,V)),h-rise,h,ground=True)
        for k in range(N):
            if i:
                s.facet((p(r,k,h),p(r-run,k,h),p(r-run,k+1,h),p(r,k+1,h)),'stone')
            else:
                s.facet(((x,y,h),p(r,k+1,h),p(r,k,h)),'deck')
                for R in (95,191,287,383,479,575):
                    s.facet((p(R,k,h+1),p(R-10,k,h+1),p(R-10,k+1,h+1),
                             p(R,k+1,h+1)),'iron')
            s.facet((p(r,k,h-rise),p(r,k,h),p(r,k+1,h),p(r,k+1,h-rise)),'iron')
        if i:
            # Each dark stone seam runs radially across all treads, leaving
            # a wide opening for the two stair flights in the middle.
            for k in (1,3,5,7,13,15,17,19):
                d=.10
                s.facet((p(r,k-d,h+1),p(r-run,k-d,h+1),
                         p(r-run,k+d,h+1),p(r,k+d,h+1)),'iron')
        # At street level one can look under the whole platform from Y672.
        # The south face of the stepped foundation must be visible there.
        spans=((-r,-r+run),(r-run,r)) if i else ((-r,r),)
        for l,rgt in spans:
            s.skin(x+l,y-1,0,x+rgt,y,h,'stone',(2,))


def _cascade(s):
    # The through road is Y672. Only the deck crosses it. Steps are north of
    # the carriageway and grow from the central landing to a 62-unit semicircle.
    x,y=xy(536.5,676)
    left,lo,right,hi=ext(505,663,568,676)
    s.site('D 楼北平台',505,663,568,676,204,z=182)
    s.box(left,lo,182,right,hi,204,'stone',sides={4:'ceiling',5:'deck'},structural=True)
    for q in range(left+102,right-32,313):
        if abs(q-x)<170:continue
        s.box(q-17,lo+69,0,q+17,lo+103,182,'stone',structural=True)
        lit(s,q,(lo+hi)//2,182,cold=q<x)
    for q in (left,right):
        s.box(q-9,lo,204,q+9,hi,252,'stone',sides={5:'silver'},structural=True)
    # The landing is walkable. Low outer return and two flights give bots
    # independent routes while the remaining stone courses can be climbed.
    s.box(left+9,lo,204,right-9,lo+18,254,'stone',sides={5:'silver'},structural=True)
    for a,A in ((left+9,x-728),(x+728,right-9)):
        # A shade lattice and a protective parapet where the deck extends
        # outside the semicircle. Leave a clear view down the central axis.
        s.box(a,hi-17,204,A,hi,251,'stone',sides={5:'silver'},structural=True)
        for q in (a+27,A-27):
            for v in (lo+43,hi-44):
                s.box(q-12,v-12,204,q+12,v+12,399,'silver',structural=True)
            trim(s,q-13,lo,399,q+13,hi,424,'silver')
        for v in range(lo+26,hi,82):
            trim(s,a,v-6,424,A,v+6,442,'silver',(2,3,4,5))
    _fan(s,x,y,left,right,lo)
    # A raised flag plinth leaves both bypasses at grade.
    x,y=xy(536.5,717)
    for i in range(3):
        w=178-i*33
        s.pave(x-w,y-w//2,12*i,x+w,y+w//2,12*(i+1),'stone')
    s.box(x-8,y-8,36,x+8,y+8,662,'silver',structural=True)
    s.skin(x-12,y-12,662,x+12,y+12,676,'gold',(0,1,2,3,4,5))
    s.entrance('礼仪广场叠水 · 西侧',526,710,-90)
    s.entrance('礼仪广场叠水 · 东侧',547,710,-90)
    s.look('礼仪广场 · 由北步道看钟塔',543,749,-95)
    s.look('礼仪广场 · 叠水广场西侧',512,716,-61)
    s.look('D 楼 · 平台向北看两综',535,673,88,204)
    s.look('D 楼 · 穿过架空平台',497,672,2)


def quad(s,bounds):
    from .teaching_d import east_hall
    l,b,r,t=bounds
    s.adjust('d',_turn_d_stair)
    _clock(s)
    _cascade(s)
    # West pair: the old D interior is retained behind its new pale perforated
    # projecting boxes. Separate their edges so the middle stays dark.
    for a,A in ((l+28,(l+r)//2-91),((l+r)//2+91,r-28)):
        s.skin(a,t+18,226,A,t+65,808,'ed_mesh',(0,1,3,4),'tile')
        trim(s,a-14,t+13,801,A+14,t+75,823,'silver',(0,1,3,4,5))
        trim(s,a-12,t+13,209,A+12,t+71,226,'iron',(0,1,3,4))
        s.skin(a,b+53,817,A,t+37,831,'ed_mesh',(0,1,2,3,5))
    # East pair flanks a crossing to the E laboratories. The first-floor
    # approach to the bridge is independent from the east-west street below.
    for u,U in ((542,562),(572,592)):
        a,q,A,Q=wing(s,'D 楼东侧报告厅',u,636,U,662,'mesh',802,z=194)
        east_hall(s,u,U,u==572)
        for k in (a+35,A-35):s.box(k-13,Q-49,0,k+13,Q-23,194,'stone',structural=True)
        for x in range(a+85,A,286):
            trim(s,x-3,Q,212,x+3,Q+12,798,'silver',(0,1,3))
    # Keep the void between D's two sides visible from the flag. The western
    # stair of the imported core remains the route up into D itself.
    _gate_lattice(s)
    s.look('D 楼 · 中央开口与观光塔',536,669,-101)
    s.look('D 楼 · 从楼间街看东西两侧',533,622,89)
    s.entrance('D 楼西侧 · 报告厅北口',501.5,664,-90)
    s.entrance('D 楼西侧 · 楼间街入口',501.5,632,90)
    s.group='de_walk'
    bridge(s,'D、E 楼间桥',567,605.5,646)


def _turn_d_stair(s,x,y,w,d):
    """Rotate just the east exterior flight, preserving its upper doorway.

    Extending the landing beside the facade frees the main X535 axis. Keep
    identical bounds on all indoor upper records: navmesh joins floors by the
    bounds and elevation pair. Extra voids above the new landing prevent a
    fictitious third or fourth floor outside the building.
    """
    levels=[f for f in s.upper if f['_group']=='d' and not f.get('outdoor')]
    first=next(f for f in levels if f['z']==206)
    l,b,r,t=first['bounds']
    old=next(q for q in first['stairs'] if q[2]==-1)
    end,center,_,_,width,count,run,rise=old
    assert end-count*run==r and width==164 and count*rise==204
    v,V=center-width//2,center+width//2
    def replaced(o):
        if not getattr(o,'legacy',False) or o.group!='d' or o.part!='d':return False
        a,q,z,A,Q,h=o.b
        return (a>=r-24 and v-14<=q and Q<=V+14 and h<=250 and A<=end
                or end<a<end+11 and V+17<q<V+105 and h<=119)
    s.boxes[:]=[o for o in s.boxes if not replaced(o)]
    X=r+135
    low=b-count*run
    left,right=X-width//2,X+width//2
    first['stairs'][first['stairs'].index(old)]=(X,low,0,1,width,count,run,rise)
    for f in levels:
        f['bounds']=l,b,right,t
        f.setdefault('voids',[]).extend([(r,b,left,v),(r,V,right,t)] if f is first
                                       else [(r,b,right,t)])
    s.tier=2
    # Clear width across the landing is 164 HU. The mouth of the stairs
    # opens toward E, so the original path east of D is now entirely flat.
    for j in range(count):
        q=low+j*run
        s.pave(left,q,0,right,q+run,(j+1)*rise,'stone',sides={5:'deck'})
    for u in (left-14,right):
        for j in range(0,count,3):
            k=min(j+3,count)
            s.box(u,low+j*run,0,u+14,low+k*run,k*rise+39,'stone',structural=True)
    s.box(left,b,184,right,v,206,'stone',sides={5:'deck',4:'ceiling'},structural=True)
    s.box(r,v,184,right,V,206,'stone',sides={5:'deck',4:'ceiling'},structural=True)
    for u,q,U,Q in ((right,b,right+14,V+14),(left-14,b,left,v),
                    (r+38,V,right,V+14),(r+38,v-14,left-14,v)):
        s.box(u,q,206,U,Q,254,'stone',sides={5:'silver'},structural=True)
    lit(s,X,(b+v)//2,184,cross=True)
    s.entrance('D 楼东外梯 · 转向楼间街',X/48,(low-112)/48,90)
    s.look('D 楼 · 东梯旁的中轴通道',535.5,639,104)
    s.tier=0


def _gate_lattice(s):
    # Tall light metal frame above the southern enclosure. The gap seen from
    # the plaza is a real opening with a road continuing under it.
    l,b,r,t=ext(515,616.5,550,617.6)
    for x in (l,r):
        s.skin(x-12,b,758,x+12,t,964,'iron',(0,1,2,3,5))
    for z in (789,869,949):
        s.skin(l,b,z,r,t,z+14,'silver',(2,3,4,5))
    for x in range(l+67,r,101):
        trim(s,x-5,b+8,783,x+5,t-8,957,'iron',(0,1,2,3))


def _rotunda(s):
    """Walk below the curved curtain wall from the circular court to the stacks."""
    x,y=xy(440,550)
    n=32
    s.site('图书馆 A 区圆厅',426.58,536.58,453.42,563.42,966,z=169)
    # Leave the eye of the skylight open all the way from the lobby to the
    # recessed glass. Retain collision in the outer drum and under the glass.
    for dx,dy in ((0,1),(0,-1),(1,0),(-1,0)):
        X,Y=x+dx*425,y+dy*425
        w,h=(61,355) if dx else (355,61)
        s.box(X-w,Y-h,169,X+w,Y+h,875,HIDE,structural=True)
    s.box(x-359,y-359,860,x+359,y+359,868,HIDE,structural=True)
    for a,z,b,h,m in [(609,169,645,191,'stone'),(645,191,645,906,'glazing'),
                       (645,906,665,918,'silver'),(665,918,656,955,'stone'),
                       (656,955,444,955,'roof'),(444,955,444,966,'silver'),
                       (444,966,398,966,'stone'),(398,966,398,866,'iron'),
                       (398,866,356,866,'silver'),(356,866,356,169,'glazing'),
                       (356,169,609,169,'ceiling')]:
        _band(s,x,y,a,z,b,h,m,n)
    for z in (169,341,513,685,851):
        _band(s,x,y,352,z+13,352,z,'stone',n)
    # White chord members remain visible both from the lobby and from above.
    for u in range(-300,301,100):
        h=round(math.sqrt(356**2-u**2))
        s.skin(x-h,y+u-4,852,x+h,y+u+4,872,'silver',(2,3,4,5))
        s.skin(x+u-4,y-h,852,x+u+4,y+h,872,'silver',(0,1,4,5))
    for i in range(n):
        a=i*math.tau/n;A=(i+1)*math.tau/n
        # Recessed circular lantern and radial bays on the campus GIS roof.
        # This upper storey is a silhouette only. No playable room is implied.
        for z in (860,866):
            f=((x,y,z),_polar(x,y,356,A,z),_polar(x,y,356,a,z))
            s.facet(f if z==866 else f[::-1],'glazing')
        s.facet((_polar(x,y,650,a,958),_polar(x,y,444,a,958),
                 _polar(x,y,444,a+.031,958),_polar(x,y,650,a+.031,958)),'stone')
        for r,z,Z in ((393,866,965),(348,169,861)):
            s.facet((_polar(x,y,r,a,z),_polar(x,y,r,a+.018,z),
                     _polar(x,y,r,a+.018,Z),_polar(x,y,r,a,Z)),'silver')
        if i%2==0:
            # Leave two opposite pairs of bays open at grade. No invisible
            # polygon across the doors and no collision beyond visible pillars.
            if i not in (0,n//2):
                u,v,_=_polar(x,y,583,a,0)
                s.box(u-19,v-19,0,u+19,v+19,174,'stone',structural=True)
                trim(s,u-21,v-21,3,u+21,v+21,26,'iron',(0,1,2,3))
            # A pair of facets forms each upright retaining its outward normal.
            for angle in (a,a+math.tau/n):
                p=((angle-.014,192),(angle-.014,924),(angle+.014,924),(angle+.014,192))
                s.facet(tuple(_polar(x,y,654,q,z) for q,z in p),'stone')
        # Thin white bracing on alternate window bays. The four vertices must
        # remain coplanar, so each segment lies on a single glass chord.
        if i%4<2:
            z=187+349*(i%2)
            s.facet((_polar(x,y,651,a,z),_polar(x,y,651,a,z+38),
                     _polar(x,y,651,A,z+387),_polar(x,y,651,A,z+349)),'stone')
    # Eight visible courses of glazing on the GIS panorama, independent of
    # floor elevations. Public room guides list only four occupied storeys.
    for j in range(9):
        z=190+j*90
        _band(s,x,y,658,z,658,z+(16 if j%2==0 else 10),'stone',n)
    # Return glazing reads as separate doors recessed below the curved wall.
    for k in (-1,1):
        q=y+k*379
        s.box(x-278,q-17,0,x+271,q+17,169,'stone',sides={2:'ed_front',3:'ed_front'},
              structural=True,mode='fit')
        for u in (-388,388):
            lit(s,x+u,y+k*192,169,cold=k>0)
        lit(s,x,y+k*459,169,cold=k>0,dim=k<0)
    # A curved, projecting glass awning follows the east elevation. The outer
    # chord stays west of the path and the two supports flank the entrance.
    for k in range(-4,4):
        a=k*math.tau/n; A=(k+1)*math.tau/n
        for z in (147,155):
            face=(_polar(x,y,838,a,z),_polar(x,y,568,a,z),
                  _polar(x,y,568,A,z),_polar(x,y,838,A,z))
            s.facet(face if z==155 else face[::-1],'glazing')
        s.facet((_polar(x,y,839,a,146),_polar(x,y,839,a,157),
                 _polar(x,y,839,A,157),_polar(x,y,839,A,146)),'silver')
        p=(_polar(x,y,838,a,142),_polar(x,y,567,a,142),
           _polar(x,y,567,a+.017,142),_polar(x,y,838,a+.017,142))
        s.facet(p[::-1],'silver')
    lit(s,x+697,y,147,cross=True)
    for i in (-1,1):
        s.box(x+679,y+i*189-13,0,x+699,y+i*189+13,147,'silver',structural=True)
    s.pave(x-612,y-324,0,x+786,y+324,5,'tile')
    s.entrance('图书馆 A 区 · 弧形东门',458,550,180)
    s.look('图书馆 · 环形门廊内',445,550,175,5)
    s.look('图书馆 · 东侧弧形玻璃与白色斜撑',466,538,152)


def library(s,bounds):
    l,b,r,t=bounds
    _rotunda(s)
    # At first-floor level a transport alley separates C from the west stacks.
    # Do not cover the imported external stair to the west of the main core.
    for u,U,v,V in [(327,345,524,576),(351,360,523,542),(351,360,560,578)]:
        a,q,A,Q=wing(s,'图书馆西部书库',u,v,U,V,'archive',720,fronts=(0,1),ends=(2,3))
        for z in (176,347,519,686):
            trim(s,a-21,q-21,z,A+21,Q+21,z+9,'stone',(0,1,2,3,4))
    for v,V in ((528,539.5),(563,575)):
        for x0,x1 in ((345,351),(360,367)):
            wing(s,'图书馆运输道上方连楼',x0,v,x1,V,'archive',720,z=214,ends=())
    for x0,x1 in [(371,385),(389,391.5),(396.5,405),(409,421)]:
        wing(s,'图书馆北侧分翼',x0,571,x1,579,'archive',705)
        wing(s,'图书馆南侧分翼',x0,522,x1,531,'archive',705)
    for y0,y1 in [(531,532.6),(569.6,571)]:
        wing(s,'图书馆采光天井边廊',371,y0,418,y1,'archive',692,z=202,par=False)
    # Keep clear of the east-facing opening at Y552–557 on 3F and 4F.
    # The soffit leaves 165 HU above the high end of the imported stair.
    wing(s,'图书馆圆厅西侧上部连楼',r/48,545.1,426.58,551.93,
         'glass',617,z=319,ends=(),par=False)
    # The curved glass remains visible from the east. The service centre is
    # reached past the north return, not through a stack of unlabelled blocks.
    wing(s,'图书馆东南阅览翼',426,526,457,535,'archive',734)
    a,q,A,Q=hall(s,'一站式服务大厅',428,565,457,579,'archive',915,axis=572)
    # Above the service entrance, the north-east return has narrow, paired
    # horizontal strips. Each pair lights a single storey.
    s.skin(A+1,q,166,A+7,Q,914,'stone',(1,))
    for z in (250,341,451,542,651,742):
        side(s,1,A,q+29,Q-37,z,z+45,'ed_cold',width=631,offset=10)
        trim(s,A+4,q+25,z-7,A+17,Q-33,z,'silver',(1,2,3,5))
    # Recessed glazing in the low corner of the projecting southern bays.
    for u,U in ((351,360),(371,385),(396.5,405),(409,421)):
        x0,x1=round(u*48),round(U*48)
        v=(523 if u==351 else 522)*48
        side(s,2,v,x0+6,x1-6,535,681,'ed_cold',offset=13)
        trim(s,x0-9,v-32,520,x1+9,v,535,'silver',(0,1,2,4))
    for u in (371,386,397,408):
        a,v,A,V=ext(u,548,u+8,551)
        trim(s,a,v,625,A,V,664,'iron',(0,1,2,3))
        s.skin(a,v,664,A,V,670,'ed_glass',(0,1,2,3,5),'fit')
        for x in range(a+44,A,96):
            trim(s,x-4,v,663,x+4,V,673,'silver',(0,1,5))
    for u in (432,438,444,450):
        s.box(*xy(u-.34,563.51),0,*xy(u+.34,564.25),186,'stone',structural=True)
    trim(s,*xy(429,563.5),185,*xy(455,565),199,'silver')
    s.entrance('一站式服务大厅 · 东侧',459,572,180)
    s.entrance('图书馆 · 首层运输通道',348,577,-90)
    s.entrance('图书馆 · B 区西侧入口',368.5,551,0)
    s.entrance('图书馆 · B 区检索厅北口',394,569,-90)
    s.look('图书馆 · C 区运输通道',348,554,-89)
    s.look('图书馆 · 从北面穿行至 B 区西口',348,551,0)
    s.look('图书馆 · 由教学南路进馆',461,588,-112)
