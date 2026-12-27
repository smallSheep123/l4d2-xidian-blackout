"""Close views of D and the clock in chapter nine.

BV1eJ2NYtE5k, 02:00 to 02:05.5, crosses from east to south-east.
In the last frames the dial at the east end of the *south* wall and
the one on the *east* wall are both visible. The north elevation is
visible from the plaza in https://smapse.ru/storage/2021/08/img-xd.jpg .
The west wall is unconfirmed. Leave it glazed. Dimensions are estimated.
"""
from math import cos, sin, pi
from .world import xy
from .uv import frame, dot


# Dial coordinates, from the perspective of someone facing the clock.
# A shared profile keeps the physical raised markers on the silhouettes
# printed on the backlight diffuser after the renderer culls small parts.
def _bars():
    for hour in range(12):
        major = hour % 3 == 0
        yield hour, 56 if major else 61, 87, 9 if major else 7, 4
    # Stopped at 07:05, close to the aerial. Two separate hand shafts.
    yield 7+5/60, 0, 42, 10, 7
    yield 1, -7, 56, 7, 10


def _rect(hour, lo, hi, width):
    a = hour*pi/6
    return tuple((r*sin(a)+t*cos(a), r*cos(a)-t*sin(a))
                 for r,t in ((lo,-width/2),(hi,-width/2),(hi,width/2),(lo,width/2)))


def paints():
    """One backlit material. rd_ice variants have the same unlit treatment
    in the game and in the WebGL viewer. No change to either shader.
    """
    from PIL import Image, ImageDraw, ImageFilter, ImageChops
    import numpy as np
    scale = 1024/192
    v,u = np.ogrid[-512:512,-512:512]
    grain = np.random.default_rng(904).normal(0,1.6,(1024,1024))
    glass = 4*np.sin(.0028*(v-u))+4*np.cos(.006*v)+grain
    rgb = np.clip(glass[:,:,None]+np.array([11,18,23]),2,42).astype('uint8')
    pane = Image.fromarray(rgb)
    mask = Image.new('L',pane.size)
    pen = ImageDraw.Draw(mask)
    for hour,lo,hi,width,h in _bars():
        pen.polygon([(512+x*scale,512-y*scale) for x,y in _rect(hour,lo,hi,width)],246)
    pen.ellipse((478,478,546,546),225)
    for radius,amount in ((9,.46),(26,.31)):
        halo = mask.filter(ImageFilter.GaussianBlur(radius))
        pane = ImageChops.add(pane,halo.point(lambda p:p*amount).convert('RGB'))
    pane.paste((230,236,220),mask=mask)
    d = ImageDraw.Draw(pane)
    d.rectangle((4,4,1019,1019),outline=(38,52,59),width=6)
    d.rectangle((11,11,1012,1012),outline=(6,9,12),width=6)
    yield 'rd_ice__dial',pane.resize((512,512),Image.Resampling.LANCZOS)


def _panel(s, poly, direction, mat):
    q = tuple(tuple(round(v,4) for v in p) for p in poly)
    s.facet(q if dot(frame(q)[0],direction)>0 else q[::-1],mat)


def _strip(s, face, q, lo, hi, z, top, depth, key, *, front=False, fit=False):
    """A vertical member running between horizontal coordinates lo and hi.
    q is the axis coordinate of its inner face. The rear meets the wall.
    """
    v = q + depth * (1 if face % 2 else -1)
    a,b = min(q,v),max(q,v)
    coords = (a,lo,z,b,hi,top) if face<2 else (lo,a,z,hi,b,top)
    faces = (face,) if front else tuple(i for i in range(6) if i != (face^1))
    return s.skin(*coords,key,faces,'fit' if fit else 'tile')


def _dial(s, x, y, face):
    """Rebated black panel, four trim returns, twelve bars and two hands."""
    # Centre of panel on each glass wall and its outward unit vector.
    cx,cy,nx,ny = {1:(x+280,y+189,1,0),
                   2:(x+173,y-188,0,-1),
                   3:(x+72,y+293,0,1)}[face]
    z = 1697
    q,mid = (cx,cy) if face==1 else (cy,cx)
    def point(u,v,d):
        return cx+nx*d-ny*u,cy+ny*d+nx*u,z+v

    # The square diffuser remains behind the relief in close view.
    _strip(s,face,q,mid-96,mid+96,z-96,z+96,6,'rd_ice__dial',front=True,fit=True)
    for t in (-1,1):
        a = mid+98*t
        _strip(s,face,q,a-2,a+2,1599,1796,14,'iron')
        _strip(s,face,q+14*(nx+ny),a-2,a+2,1599,1796,2,'silver',front=True)
    for lo,hi in ((1599,1601),(1793,1796)):
        _strip(s,face,q,mid-96,mid+96,lo,hi,14,'iron')
    for hour,lo,hi,width,h in _bars():
        curve = _rect(hour,lo,hi,width)
        def at(d):
            return tuple(point(u,v,6+d) for u,v in curve)
        P,Q = at(0 if h==4 else h-3),at(h)
        _panel(s,Q,(nx,ny,0),'rd_ice' if h==4 else 'tube')
        for j in range(4):
            # In-plane vector from the centre of the bar through this edge.
            n = tuple(Q[j][i]-Q[(j+1)%4][i] for i in range(3))
            _panel(s,(P[j-1],Q[j-1],Q[j],P[j]),n,'iron')
    _strip(s,face,q,mid-6,mid+6,z-6,z+6,19,'silver')


def _housing(s,x,y):
    # Broader cantilever toward the central opening with a glazed bay to
    # the east of the north dial. Do not stretch the original dial decal.
    keys = {(x-152,y-188,1594,x+151,y+293,1796): (x-195,y-188,1594,x+280,y+293,1796)}
    for z in (1585,1796):
        keys[x-162,y-201,z,x+161,y+297,z+14] = (x-208,y-201,z,x+296,y+306,z+14)
    for o in s.boxes:
        if o.group=='d' and o.b in keys:
            o.b = keys[o.b]
    s.boxes[:] = [o for o in s.boxes if not (o.group=='d' and 'xdu/ed_clock' in o.mats
                    and o.b[2]==1599 and x-300<o.b[0]<x+300 and y-305<o.b[1]<y+305)]
    # Split the still-exposed green glass into panels. The north and south
    # clock centres differ: the south clock sits at the outside corner.
    for face,q,bays in (
        (0,x-195,((y-188,y+293,7),)),
        (1,x+280,((y-188,y+89,4),)),
        (2,y-188,((x-195,x+73,4),)),
        (3,y+293,((x-195,x-28,3),(x+172,x+280,2)))):
        for a,b,n in bays:
            for i in range(n+1):
                v = round(a+3+(b-a-6)*i/n)
                _strip(s,face,q,v-3,v+3,1599,1796,8,'iron')
            for z in (1638,1756):
                _strip(s,face,q,a+3,b-3,z,z+6,10,'wr_zinc')
        if face:
            _dial(s,x,y,face)

    # The soffit is the dominant surface from the alley. Return ribs to
    # the tower instead of leaving the underside as a blank silver plane.
    s.skin(x-196,y-189,1576,x+284,y+294,1585,'wr_zinc',(0,1,2,3,4))
    for a in (x-186,x-94,x-6,x+87,x+180,x+274):
        s.skin(a-4,y-189,1569,a+4,y+294,1576,'iron',(0,1,2,3,4))
    for a in (x-146,x+227):
        for b in (y-162,y+251):
            s.skin(a-27,b-10,1570,a+27,b+10,1576,'iron',(0,1,2,3,4))
            s.skin(a-23,b-7,1568,a+23,b+7,1570,'rd_ice',(4,),'fit')
    s.pools.extend([(x+154,y-267,1657,(120,135,135),342),
                    (x-259,y+12,1578,(94,105,118),362)])


def _shaft(s,x,y):
    # The alley approach exposes the west machine spine. Previously it
    # occluded the entire glazing pattern behind a 1438 HU wall of iron.
    for o in s.boxes:
        if o.group!='d':continue
        if o.b[:2]==(x-148,y-138) and o.b[3:5]==(x-126,y+134):
            o.mats[0]='xdu/ed_louvre'
        # Set the crown back from the south-west, retaining the north face.
        if o.b[2]>=2042 and o.b[5]<=2648 and x-125<=o.b[0]<x+124 and y-127<o.b[1]<y+137:
            a,b,z,A,B,h = o.b
            shift = 45 if z>=2264 else 15
            o.b = a+shift,b,z,A+shift,B,h

    for lo,hi in ((179,1569),(1810,2029)):
        for bottom in range(lo,hi,360):
            _strip(s,0,x-148,y-58,y+60,bottom,min(hi,bottom+360),6,
                   'ed_glass',front=True,fit=True)
            _strip(s,1,x+130,y+49,y+119,bottom,min(hi,bottom+360),4,
                   'ed_glass',front=True,fit=True)
        for j in (-132,-61,63,128):
            _strip(s,0,x-148,y+j-5,y+j+5,lo,hi,18,'silver')
        for j in (-60,61):
            _strip(s,2,y-128,x+j-5,x+j+5,lo,hi,12,'silver')
        for j in (-63,45,119):
            _strip(s,1,x+130,y+j-4,y+j+4,lo,hi,10,'iron')
    for z in range(170,1569,180):
        # Stepped collars and the thin balcony returns seen on the south.
        s.skin(x-169,y-143,z,x+143,y+139,z+9,'silver',(0,1,2,3,4,5))
        if z in (350,710,1070,1430):
            _strip(s,0,x-154,y-51,y+54,z+33,z+143,2,'ed_tower',front=True,fit=True)
            for q in (-29,21):
                _strip(s,0,x-156,y+q,y+q+5,z+33,z+143,3,'iron',front=True)
        for h in (z+43,z+86,z+129):
            _strip(s,2,y-128,x-56,x+56,h,h+3,6,'wr_zinc')
    for z in (1853,1910,1967,2083,2126,2169,2212):
        west = x-148 if z<2042 else x-94
        _strip(s,0,west,y-56,y+122,z,z+7,16,'silver')
    # Wrap the stone pedestal. Keep the foot and all collision unchanged.
    for face,q,c in ((0,x-126,y),(1,x+126,y),(2,y-124,x)):
        _strip(s,face,q,c-122,c+122,4,31,3,'wr_zinc')
        _strip(s,face,q,c-110,c+110,39,129,2,'ed_louvre',front=True)
        for a in (-109,-38,38,109):
            _strip(s,face,q,c+a-2,c+a+2,39,129,4,'iron')
        _strip(s,face,q,c-123,c+123,138,149,5,'silver')
        _strip(s,face,q,c-37,c+37,132,138,3,'rd_ice',front=True,fit=True)
    s.pools.extend([(x-214,y+4,115,(58,71,78),234),
                    (x+37,y-194,117,(78,77,66),262),
                    (x-227,y-18,540,(68,87,95),313),
                    (x+197,y-109,897,(69,81,89),308)])


def _halls(s):
    # Four separate perforated-metal fronts. Keep the glazed stair slots,
    # door awnings and clear centre of the axis; align to the *cut* wings.
    for o in list(s.boxes):
        if o.group!='d' or o.mats[3]!='xdu/ed_mesh':continue
        a,b,z,A,q,H = o.b
        if H-z<470 or A-a<800:continue
        # West pair has a slightly deeper return than the east pair.
        west = (H==808)
        top = 798 if west else 791
        low = z+4
        for x in (a+6,A-6):
            _strip(s,3,q,x-6,x+6,low,top,9,'silver')
        # Shallow joints following the aluminium cassettes. In the east
        # pair leave the original projecting vertical supports legible.
        for i in range(1,10):
            x = a+round(i*(A-a)/10)
            _strip(s,3,q,x-2,x+2,low,top,3,'wr_zinc',front=True)
        for i in range(1,7):
            h = low+round((top-low)*i/7)
            _strip(s,3,q,a+12,A-12,h-3,h+3,6,'wr_zinc')
        _strip(s,3,q,a+12,A-12,low,low+10,7,'iron')
        # Downlights beneath the cap, not a luminous strip around the roof.
        for i in (2,8):
            u = a+round((A-a)*i/10)
            w = 58 if west else 42
            s.skin(u-w,q+2,top-22,u+w,q+25,top-10,'iron',(0,1,2,3,4,5))
            s.skin(u-w+5,q+7,top-24,u+w-5,q+22,top-22,'rd_ice',(4,),'fit')
            s.pools.append((u,q+52,top-78,(64,76,81),316))


def _spokes(s,x,y):
    # Narrow stone dividers on the eight existing dark radial joints.
    # Follow the chords of the 20-segment fan. Its highest tread is 204
    # and its first riser is at R=628. The divider is at most 14 HU above
    # each course, leaving the two centre stair lanes untouched.
    for k in (1,3,5,7,13,15,17,19):
        angle = k*pi/20
        c,t = cos(angle),sin(angle)
        def point(r,sign,z):
            off = sign*(11+(r-628)/88)
            return (x+c*r-t*off,y+t*r+c*off,z)
        def band(a,b,h,H,key):
            _panel(s,(point(a,-1,h),point(a,1,h),point(b,1,H),point(b,-1,H)),(0,0,1),key)
            for sign in (-1,1):
                _panel(s,(point(a,sign,h),point(b,sign,H),
                          point(b,sign,H-17),point(a,sign,h-17)),
                       (-t*sign,c*sign,0),'wr_zinc')
        band(624,1476,206,16.67,'rd_curb')
        band(1476,1504,16.67,3,'wr_zinc')
        _panel(s,(point(1504,-1,3),point(1504,1,3),point(1504,1,0),
                  point(1504,-1,0)),(c,t,0),'wr_zinc')
        _panel(s,(point(624,-1,206),point(624,1,206),point(624,1,202),
                  point(624,-1,202)),(-c,-t,0),'wr_zinc')


def _deck(s,x,y):
    # The cantilevered shade screens are open to the sky. Their outer front
    # edges sit above a street, opposite the stepped returns of the fountain.
    for sign in (-1,1):
        a,b = sorted((x+728*sign,x+1503*sign))
        # Coping with a drained fascia immediately below the hand height.
        s.skin(a,y-19,251,b,y+2,255,'silver',(0,1,2,3,5))
        _strip(s,3,y,a,b,181,198,5,'iron')
        for i in range(1,8):
            u = a+round((b-a)*i/8)
            _strip(s,3,y,u-2,u+2,204,250,2,'wr_zinc',front=True)
        for i in (1,4,7):
            u = a+round((b-a)*i/8)
            _strip(s,3,y,u-26,u+26,214,230,5,'iron')
            _strip(s,3,y+5,u-20,u+20,217,222,1,'rd_ice',front=True,fit=True)
            s.pools.append((u,y+41,185,(50,62,72),184))
        # The original 8 cross-slats rest on two beams. Add the cut ends,
        # underside reveals and a recessed linear fitting on each side.
        for u in (a+27,b-27):
            _strip(s,3,y,u-13,u+13,399,424,4,'wr_zinc')
            for v in (y-44,y-581):
                s.skin(u-15,v-15,385,u+15,v+15,399,'iron',(0,1,2,3,4))
                s.skin(u-14,v-14,204,u+14,v+14,222,'wr_zinc',(0,1,2,3,5))
            s.skin(u-7,y-403,391,u+7,y-217,399,'iron',(0,1,2,3,4))
            s.skin(u-4,y-400,389,u+4,y-220,391,'rd_ice',(4,),'fit')
            s.pools.append((u,y-312,333,(74,73,62),285))
        for v in range(y-598,y,82):
            for u,f in ((a,0),(b,1)):
                _strip(s,f,u,v-6,v+6,424,442,3,'silver',front=True)
        # Keep the recessed cabinet and its entire approach clear in centre.
        for u in (x+sign*384,x+sign*673):
            _strip(s,3,y-606,u-33,u+33,215,235,3,'iron')
            _strip(s,3,y-603,u-27,u+27,220,229,2,'rd_ice',front=True,fit=True)
            s.pools.append((u,y-538,249,(59,68,67),191))
        # Two exposed pier bases along the overhead street.
        for u in ((x-1410,x-471) if sign<0 else (x+468,x+1407)):
            v = y-538
            s.skin(u-19,v-19,4,u+19,v+19,25,'wr_zinc',(0,1,2,3,5))
            s.skin(u-22,v-22,166,u+22,v+22,182,'silver',(0,1,2,3,4))
    _spokes(s,x,y)


def install(s):
    if not any(getattr(o,'clock_tower',False) for o in s.boxes) or any(o.group=='dial_depth' for o in s.boxes):
        return
    ox,oy = getattr(s,'campus_origin',(0,0))
    x,y = xy(521,629.5)
    a,b = xy(536.5,676)
    old = s.group,s.tier
    s.group,s.tier = 'dial_depth',0
    try:
        _housing(s,x-ox,y-oy)
        _shaft(s,x-ox,y-oy)
        if getattr(s,'chapter',None)==9:
            _halls(s)
            _deck(s,a-ox,b-oy)
    finally:
        s.group,s.tier = old
