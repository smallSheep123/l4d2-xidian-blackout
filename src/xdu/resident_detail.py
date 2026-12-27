"""Player-height treatment for the faculty street and conference gallery.

The one/two-storey distinction, gables and sheet aprons follow the university
GIS (gisdetailRim). Shop use, fit-out and open shutters are campaign dressing.
Only the former solid single-storey shop footprint is hollowed. Its exterior
planes, pitched roof, side roads and the other survey solids stay in place.
"""
from math import hypot, atan2, degrees
from .fixtures import prop
from .planar import shaped
from .world import xy


class _Front:
    """Local u follows the outward-facing facade, v points INTO the building."""
    def __init__(self,s,a,b):
        self.s=s
        self.x,self.y=a
        dx,dy=b[0]-a[0],b[1]-a[1]
        self.w=hypot(dx,dy)
        self.u,self.v=dx/self.w,dy/self.w
        self.angle=degrees(atan2(dy,dx))

    def point(self,u,v,z=None):
        p=(round(self.x+u*self.u-v*self.v,4),round(self.y+u*self.v+v*self.u,4))
        return p if z is None else (*p,z)

    def wall(self,l,b,r,t,z,h,m,back=False):
        p=self.point
        q=(p(l,b,z),p(l,b,h),p(r,t,h),p(r,t,z))
        self.s.facet(q,m)
        if back:self.s.facet(q[::-1],m)

    def face(self,l,r,v,z,h,m,back=False):
        self.wall(l,v,r,v,z,h,m,back)

    def lid(self,l,b,r,t,z,m,down=False):
        p=self.point
        q=(p(l,b,z),p(l,t,z),p(r,t,z),p(r,b,z))
        self.s.facet(q[::-1] if down else q,m)

    def solid(self,l,b,r,t,z,h):
        p=self.point
        return shaped(self.s,[p(l,b),p(r,b),p(r,t),p(l,t)],z,h)

    def furniture(self,l,b,r,t,z,h,m,top='silver'):
        self.solid(l,b,r,t,z,h)
        for a,c,x,y in ((l,b,r,b),(r,b,r,t),(r,t,l,t),(l,t,l,b)):
            self.wall(a,c,x,y,z,h,m)
        self.lid(l,b,r,t,h,top)

    def item(self,kind,key,u,v,z,angle=0):
        x,y=self.point(u,v)
        prop(self.s,kind,key,round(x),round(y),z,round(self.angle+angle)%360)

    def light(self,u,v,z,color,radius):
        x,y=self.point(u,v)
        self.s.pools.append((round(x),round(y),z,color,radius))


def _market(f):
    """Two wide apertures to the same lane, sightline through display panes.

    The 144 HU clear aisle crosses the shop behind the glazing. No shelves,
    doorposts or props extend into the pavement. The service cupboard remains
    in the solid rear part of the long, blue-roofed block.
    """
    S=f.s
    b=f.w/15
    l,r=4*b,8*b
    end=426
    # Cut at the exact original sloping planes, retaining the full building
    # depth towards the south on the two end sections.
    A,B,C,D=f.rim
    p=f.point
    diag=lambda u:(A[0]+(B[0]-A[0])*(1-u/f.w),A[1]+(B[1]-A[1])*(1-u/f.w))
    shaped(S,[C,p(l,0),diag(l),B],0,154)
    shaped(S,[p(r,0),D,A,diag(r)],0,154)
    shaped(S,[p(l,end),p(r,end),diag(r),diag(l)],0,154)
    f.solid(l,0,r,end,127,154)
    f.solid(l,0,r,end,0,5)
    f.lid(l,0,r,end,5,'tile')
    f.lid(l,0,r,end,127,'ceiling',True)
    for a,c,x,y in ((l,0,l,end),(r,end,r,0),(l,end,r,end)):
        f.wall(a,c,x,y,5,28,'so_stack')
        f.wall(a,c,x,y,28,127,'plaster')
        f.wall(a,c,x,y,92,99,'lv_clay')
    # Two open bays, each flanked by an actual reveal. The high transom
    # blocks movement above the shutters. The alpha-tested frames already
    # have two-sided rendering and must not get a second coplanar face.
    a=l+b-4
    d=r-b+4
    f.solid(l,0,r,14,111,127)
    f.face(r,l,14,111,127,'iron')
    f.lid(l,0,r,14,111,'silver',True)
    f.face(l,r,0,107,154,'so_pier')
    for x,y in ((l,l+10),(a-9,a),(d,d+9),(r-10,r)):
        f.furniture(x,0,y,14,5,111,'silver')
    for x,y in ((l+10,a-9),(d+9,r-10)):
        f.face(x,y,0,107,111,'silver')
    f.solid(a,3,d,12,5,111)
    f.face(a,d,5,5,111,'scare_rs_window')
    # Illuminated canopy strip and tile thresholds.
    for u in (l+b*.5,r-b*.5):
        f.lid(u-46,-43,u+46,0,5,'so_stack')
        f.lid(u-42,0,u+42,6,5.8,'silver')
    for u,v,color in ((l+125,128,(117,128,128)),(l+350,335,None),
                      (r-124,100,(121,112,86)),(r-158,343,(73,84,93))):
        f.lid(u-51,v-7,u+51,v+7,125,'iron',True)
        for dy in (-3,3):
            f.lid(u-47,v+dy-1.2,u+47,v+dy+1.2,124,'tube' if color else 'silver',True)
        if color:f.light(u,v,104,color,256)
    # Behind the front aisle, a broken-up stock run with two coolers, shop
    # fittings, a displaced shopping cart and a manned checkout abandoned.
    f.solid(l+5,199,l+51,349,5,98)
    f.item('cooler','unique/grocerystorechiller01',l+27,274,6)
    f.item('magazines','interiors/magazine_rack',l+19,151,5)
    f.solid(l+6,127,l+28,176,5,55)
    f.solid(r-51,282,r-5,361,5,116)
    f.item('fridge','interiors/refrigerator_industrial01',r-28,321,6,180)
    f.furniture(r-199,187,r-17,227,5,42,'wood','silver')
    f.item('till','interiors/cashregister01',r-82,206,43,94)
    f.item('drink','junk/garbage_sodacan01a',r-145,200,46,11)
    f.item('drink','junk/garbage_milkcarton002a',r-134,218,50)
    f.item('stool','c17/chair_stool01a',r-130,261,5,49)
    f.item('litter','junk/garbage_newspaper001a',r-96,304,7,23)
    f.item('cart','urban/shopping_cart001',r-250,252,7,27)
    f.solid(r-270,226,r-230,278,5,50)
    for j,x in enumerate((l+128,l+210,l+292,r-214,r-132)):
        f.item('shelf','interiors/shelvingstore01',x,408,31,-90)
        f.solid(x-37,398,x+37,419,5,55)
        f.lid(x-41,397,x+41,421,55,'wood')
        f.face(x-41,x+41,397,51,55,'nic_bronze')
        f.face(x-41,x+41,396,5,13,'so_stack')
        for u in (x-41,x+41):
            f.wall(u,396,u,422,5,55,'iron',True)
        if j in (1,2,4):
            f.item('bottles','interiors/bottles_shelf',x,410,55,-90)
        else:
            f.item('crate','junk/plasticcrate01a',x,408,67,90)
    for y in (230,306):
        x=l+221
        f.solid(x-17,y-35,x+17,y+35,5,55)
        for dx in (-10,10):
            f.item('shelf','interiors/shelvingstore01',x+dx,y,31,180 if dx<0 else 0)
    f.lid(l+200,189,l+242,347,55,'silver')
    f.face(l+200,l+242,189,5,55,'nic_screen')
    f.face(l+242,l+200,347,5,55,'nic_screen')
    for x,a,c in ((l+200,347,189),(l+242,189,347)):
        f.wall(x,a,x,c,50,55,'nic_bronze')
        f.wall(x,a,x,c,5,12,'so_stack')
    for y in (228,307):f.item('bottles','interiors/bottles_shelf',l+228,y,55,0)
    for u,v in ((l+366,274),(l+162,163),(r-164,125)):
        f.item('litter','junk/garbage_sodacan01a_crushed',u,v,7,round(u*3)%180)


def _shops(s,rims):
    s.group='south_rim'
    s.tier=0
    row=rims[154]
    # The shorter shop wing had a whole two-storey elevation squeezed into
    # 154 HU. Its lower roller shutters covered less than 60 HU. Re-divide
    # the existing frontages, retaining the upper windows on the taller bar.
    s.surfaces[:]=[a for a in s.surfaces if not (
        a[0]=='south_rim' and a[3]=='so_shops' and max(p[2] for p in a[2])==154)]
    s.boxes.remove(row)
    for roof,n in ((154,15),(295,18)):
        A,B,C,D=rims[roof].quad
        for front,(a,b) in enumerate(((A,B),(C,D))):
            f=_Front(s,a,b)
            f.rim=A,B,C,D
            w=f.w/n
            if front and roof==154:
                _market(f)
            if roof==154:
                if front:
                    f.face(0,w*4,0,107,154,'so_pier')
                    f.face(w*8,f.w,0,107,154,'so_pier')
                else:
                    f.face(0,f.w,0,107,154,'so_pier')
            for j in range(n):
                if front and roof==154 and 4<=j<8: continue
                l,r=j*w,(j+1)*w
                v=-1.5 if roof==295 else 0
                style=('rs_display' if (j+2*front+roof)%7 in (0,2) else
                       'rs_slats_old' if (j*3+front)%8 in (1,2,4) else 'rs_slats')
                f.face(l,r,v,0,107,style)
                # Joint covers cast a reveal 6 HU in front of each shutter,
                # shorter than the existing canopy and wholly decorative.
                if (roof==154)==bool(front):
                    f.face(l,l+9,-7,0,107,'so_pier')
                    f.wall(l,v,l,-7,0,107,'so_stack')
                    f.wall(l+9,-7,l+9,v,0,107,'so_pier')
                    if j%4==1:
                        f.lid(l+29,-33,r-19,-24,130,'tube',True)
            if roof==154 and front:
                f.face(4*w-9,4*w,-7,0,107,'so_pier')
                f.wall(4*w,-7,4*w,0,0,107,'so_pier')
            # These are fittings under the existing apron, not wall signs.
            if roof==295 and not front:
                for j in (3,11,16):
                    f.item('ac','rooftop/acunit2',(j+.53)*w,-21,137,0)
        # East-facing gables, visible while approaching from the boundary.
        f=_Front(s,B,C)
        v=f.w
        f.face(29,v-29,-2,3,106,'rs_display' if roof>154 else 'rs_slats')
        f.face(17,v-17,-3,105,123,'so_fascia')
        f.lid(17,-36,v-17,0,124,'ceiling',True)
        f.lid(17,-36,v-17,0,129,'silver')
        f.face(17,v-17,-36,124,129,'iron')
        f.face(v*.5-59,v*.5+59,-1,roof+9,roof+46,'nic_screen')
        if roof>154:
            f.face(27,v-27,-1,171,269,'rs_hall')
        f.light(v*.5,-48,95,(75,79,72),236)


def _kitchen(s,rims):
    """Paired service doors and loading-bay apron facing the kitchen walk."""
    for h in (292,391):
        A,B,C,D=rims[h].quad
        for a,b in ((B,C),(D,A)):
            f=_Front(s,a,b)
            pitch=146 if h==292 else 130
            doorway=a==B and h==391
            for low in range(pitch if doorway else 0,h-60,pitch):
                f.face(0,f.w,-1.25,low,low+pitch,'rs_kitchen')
            f.face(f.w*.5-56,f.w*.5+56,-2,h+11,h+48,'nic_screen')
            if doorway:
                f.face(56,f.w-56,-4,0,107,'rs_display')
                f.face(0,f.w,-1.25,0,130,'brick')
                for x in (45,f.w-45):
                    f.face(x-11,x+11,-9,0,111,'so_pier')
                    f.item('lamp','interiors/lightsconce02',x,-13,88,-90)
                f.lid(37,-62,f.w-37,-2,111,'silver')
                f.lid(37,-62,f.w-37,-2,107,'ceiling',True)
                f.face(37,f.w-37,-62,107,111,'iron')
                f.light(f.w/2,-41,95,(82,96,92),230)
    A,B,C,D=rims[139].quad
    f=_Front(s,B,C)
    f.face(45,f.w-45,-2,0,124,'rs_slats_old')
    f.face(30,f.w-30,-7,120,136,'silver')
    f.lid(30,-68,f.w-30,0,137,'silver')
    f.lid(30,-68,f.w-30,0,131,'ceiling',True)
    f.face(30,f.w-30,-68,131,137,'iron')
    f.face(f.w/2-63,f.w/2+63,-1,149,179,'nic_screen')
    f.light(f.w/2,-47,110,(108,101,76),257)
    # Small items only, tucked into the shoulder of the loading shed.
    f.item('crate','junk/plasticcrate01a',22,-20,17,-6)
    f.item('crate','junk/plasticcrate01a',21,-21,40,4)
    f.item('cart','equipment/cart_utility_01',f.w-20,-32,5,9)
    f=_Front(s,A,B)
    for u in (372,872):
        f.face(u-92,u+92,-3,0,116,'rs_slats')
        f.face(u-103,u+103,-7,116,131,'iron')
        f.light(u,-38,104,(65,76,79),184)
    f.item('trolley','fairgrounds/metal_cart',631,-26,5)
    f.item('bin','junk/dumpster',236,-36,5,-90)
    for j in range(3):f.item('crate','crates/static_crate_40',427+j*46,-29,6,2*j)


def _entries(s):
    # Existing sheltered entrances on the sloped apartment fronts. Keep
    # their ca. 120 HU portal, with a pair of 46 HU leaves below a fanlight.
    for i,(group,tier,q,m) in enumerate(s.surfaces):
        if m!='so_foyer' or not group.startswith('south_'):continue
        if not group[6:].isdigit() or len(q)!=4:continue
        if min(a[2] for a in q)!=0 or max(a[2] for a in q) not in (109,115):continue
        f=_Front(s,q[0][:2],q[1][:2])
        if not 116<f.w<128:continue
        s.surfaces[i]=(group,tier,q,'rs_lobby')
        x,y=f.point(60,0)
        if not (510*48<x<820*48 and -129*48<y<177*48):continue
        s.group,s.tier=group,tier
        # Break up a few long, otherwise identical sheltered returns.
        if 585*48<x<760*48 and -116*48<y<156*48:
            f.lid(33,-27,84,-14,105,'tube',True)
            f.face(18,99,-2,5,10,'silver')


def _conference(s):
    """Conference bridge, blue recessed glass and continuous safety band."""
    from .south_arcade import BOUNDS,_segments
    L,B,R,T=BOUNDS
    s.group='hall'
    s.tier=1
    f=_Front(s,(L,T-16),(R,T-16))
    # Lower kick plate, actual storey-height windows and deep reveals. Keep
    # both desk recesses and the two stair landings in the original bounds.
    f.face(0,f.w,-2,192,221,'nic_bronze')
    f.face(0,f.w,-2,221,366,'rs_hall')
    f.face(0,f.w,-2,366,384,'nic_siding')
    bays=round(f.w/333)
    for i in range(1,bays):
        x=f.w*i/bays
        f.wall(x-3,-2,x-3,-9,221,366,'iron')
        f.face(x-3,x+3,-9,221,366,'nic_bronze')
        f.wall(x+3,-9,x+3,-2,221,366,'silver')
    # The existing two-sided curved glazing uses cut-outs. Preserve the
    # court sightline and add a lower safety strip at arm height.
    pts=list(_segments())
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        f=_Front(s,a,b)
        f.face(f.w,0,1.5,259,263,'silver')
        if i not in (10,11,12,13):
            f.face(0,f.w,-1,7,164,'rs_glass')
            f.face(f.w,0,1,7,164,'rs_glass')


def build(s,p):
    """Apply once, after streets and frontages, before chapter slicing."""
    before=(s.group,s.tier)
    try:
        rims={o.b[-1]:o for o in s.boxes if o.group=='south_rim' and hasattr(o,'quad')}
        if 154 in rims:
            _shops(s,rims)
            _kitchen(s,rims)
            _entries(s)
        if 'hall' in s.cores:_conference(s)
    finally:
        s.group,s.tier=before
