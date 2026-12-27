"""Reading wing west entrances and the approach to F from the clock court.

The library panorama shows pale frames and green glazing. The local F close-up
shows the L-shaped terracotta screens in front of recessed casements. Use
those details on the existing bays, without claiming surveyed fixing positions.
No signage, new door apertures, mission logic or movement hulls here.
"""

from source import face
from .fixtures import rod


class _Trim:
    """Use the building frame, not absolute world or sector coordinates."""
    def __init__(self,s,key,origin):
        self.s=s
        x,y,_,_=s.cores[key]
        self.dx=x-origin[0]
        self.dy=y-origin[1]

    def point(self,x,y,z):
        return x+self.dx,y+self.dy,z

    def __call__(self,x,y,z,X,Y,Z,m):
        o=self.s.box(*self.point(x,y,z),*self.point(X,Y,Z),m)
        o.full=o.visual_only=True

    def slope(self,x,y,z,X,Y,Z,h,m):
        """Closed sloping section with vertical end cuts."""
        for k in range(6):
            self.s.facet([self.point(a,b,c+(Z-z if a==X else 0))
                          for a,b,c in face((x,y,z,X,Y,z+h),k)],m)

    def tie(self,p,q,r=2):
        rod(self.s,self.point(*p),self.point(*q),r,'wr_zinc',6)

    def light(self,x,y,z,color,r):
        self.s.pools.append((*self.point(x,y,z),color,r))

    def pieces(self,key):
        for o in self.s.boxes:
            if o.group==key and not o.owner:
                yield o,tuple(v-d for v,d in zip(o.b,(self.dx,self.dy,0)*2))


def _library(t):
    # Re-clad the west wall only. The generic large red brick modules at
    # this distance were about the width of an entire door leaf. Reassign
    # the material list so another sector cannot inherit a local edit.
    for o,(x,y,z,X,Y,Z) in t.pieces('lib'):
        if (x,X) in ((-2720,-2700),(-2710,-2694),(-2776,-2710),(-2804,-2728)) and o.mats[0]=='xdu/brick':
            o.mats=['xdu/lv_limestone' if m=='xdu/brick' else m for m in o.mats]
        elif (y,Y) in ((2418,2432),(2596,2610)) and -3102<=x<-2700 and X-x==108 and z==0:
            o.mats=['xdu/wc_sill' if m=='xdu/iron' else m for m in o.mats]
    # Both doors already have small enamel inscriptions. Keep the sightline
    # under the eaves open for someone looking up from the foot of the stair.
    # The low canopy stops before the solid stair cheek. Its back sits on
    # the outer edge of the projecting floor slab.
    def canopy(x,X,y,Y,z,Z,count):
        t.slope(x,y,z,X,Y,Z,4,'glazing')
        t(x-5,y-2,z-7,x,Y+2,z+6,'wr_zinc')
        t(x-6,y-1,z-4,x-5,Y+1,z-2,'wc_metal')
        for i in range(count+1):
            a=y+round((Y-y)*i/count)
            t.slope(x,a-2,z-5,X,a+2,Z-5,5,'silver')
        # One continuous strip set in a recessed housing at the leading
        # edge. Keep it well above even a standing survivor on the top step.
        mid=(y+Y)//2
        t(x,mid-53,z-9,x+12,mid+53,z-5,'wc_metal')
        t(x+2,mid-50,z-11,x+10,mid+50,z-9,'tube')
        t.light(x+10,mid,z-22,(57,68,68),202)

    canopy(-2824,-2728,2144,2410,130,144,5)
    for a,k in ((2144,2144),(2414,2410)):
        t(-2726,a-2,7,-2720,a+2,138,'lv_limestone')
        t(-2730,a-2,117,-2726,a+2,137,'wr_zinc')
        t.tie((-2728,a,120),(-2819,k,127))
    canopy(-2856,-2710,2336,2692,292,306,7)
    for a in (2336,2692):
        t(-2718,a-6,154,-2710,a+6,294,'lv_limestone')
        t(-2718,a-7,338,-2710,a+7,356,'wr_zinc')
        t(-2843,a-4,297,-2833,a+4,304,'iron')
        t.tie((-2838,a,301),(-2714,a,347),2.4)
    # The stair was bounded by four very tall square steps on each side.
    # Follow their tops with a continuous rail above the existing cheeks.
    for a in (2425,2603):
        for i,h in enumerate((84,124,165,206)):
            x=-3102+i*108
            t(x+2,a-5,h,x+15,a+5,h+2,'iron')
            t(x+6,a-3,h+2,x+11,a+3,93+i*41,'wr_zinc')
        t.slope(-3102,a-4,90,-2724,a+4,233,5,'silver')
        t(-2730,a-4,206,-2724,a+4,231,'wr_zinc')
        # Seat the lower hand grip on the inner cheek. The bronze strip is
        # set into the cheek, not a separate floating rail beside it.
        b=2432 if a<2500 else 2596
        l,r=(b,b+2) if a<2500 else (b-2,b)
        t.slope(-3102,l,38,-2724,r,181,4,'nic_bronze')
        # A slim facing moulding follows the incline on the street side.
        l,r=(2415,2418) if a<2500 else (2610,2613)
        t.slope(-3102,l,37,-2736,r,175,7,'lv_limestone')
        for x in (-3099,-2995,-2887,-2779):
            t(x,l,7,x+2,r,int(37+(x+3102)*138/366),'wr_zinc')


def _research(t):
    for o,(x,y,z,X,Y,Z) in t.pieces('f'):
        if (y,Y)==(144,164) or (x,X) in ((1324,1344),(1334,1350),(765,1334)):
            if 'xdu/brick' in o.mats:
                o.mats=['xdu/lv_clay' if m=='xdu/brick' else m for m in o.mats]
        elif (x,y,z,X,Z)==(1350,136,138,3098,154) and o.mats[2]=='xdu/carpet':
            # The interior floor finish had wrapped over the outside edge.
            o.mats=[*o.mats[:2],'xdu/wc_sill',*o.mats[3:]]
    # The two first-floor laboratory windows are real openings. Frames seat
    # in the 19 HU recess, clear of the existing casement and central mullions.
    # Three horizontal courses turn the corner into a ladder of clay fins,
    # as on F's ochre returns. Keep the majority of the glass clear.
    for l,side in ((1422,1),(2786,-1)):
        r=l+240
        for a in (l,r-4):
            t(a,149,55,a+4,163,128,'wc_metal')
        t(l+4,155,100,r-4,159,103,'wc_metal')
        t(l+4,155,55,r-4,159,58,'wr_zinc')
        t(l,138,128,r,144,134,'lv_limestone')
        edge=r if side>0 else l
        a,b=sorted((edge,edge+side*68))
        for x in (a+8,b-12):
            t(x,139,29,x+4,144,134,'wc_metal')
        t(a,133,128,b,139,134,'lv_limestone')
        for z in range(29,128,9):
            p,q=(min(a,l),max(b,r)) if z<49 else (a,b)
            t(p,133,z,q,139,z+4,'oa_cream')
        for x in (l+5,l+117,r-10):
            t(x,139,29,x+5,144,49,'wc_metal')
    # The upper façade piers end 25 HU ahead of the floor edge. Return
    # them into the masonry on tapered concrete corbels, above head level.
    for x in (1752,2642):
        t(x,111,138,x+54,136,154,'stone')
        for k in range(6):
            t.s.facet([t.point(a,b,138 if c else (132 if b==118 else 107))
                       for a,b,c in face((x+3,118,0,x+51,144,1),k)],'wc_sill')
    # The south canopy is already present. A folded drip edge, recessed
    # light battens and a pair of stays give its thin slab a visible section.
    t(2025,21,119,2423,25,130,'wr_zinc')
    t(2025,19,120,2423,21,122,'wc_metal')
    for x in (2050,2398):
        t(x-3,25,117,x+3,144,122,'wc_metal')
        t(x-5,32,127,x+5,44,131,'iron')
        t(x-6,142,184,x+6,150,201,'wr_zinc')
        t.tie((x,38,130),(x,146,192),2.5)
    t(2123,80,118,2325,83,122,'wc_metal')
    t(2123,103,118,2325,106,122,'wc_metal')
    for x in (2121,2303):
        t(x,112,16,x+24,115,119,'lv_limestone')
        t(x,109,16,x+24,112,20,'wr_zinc')
    t.light(2224,91,103,(59,65,68),238)
    # The first thing seen from the west is the side entrance. That sign
    # is low and close to the lintel. Keep the soffit back from its face.
    t(1248,429,137,1316,685,143,'lv_limestone')
    t(1244,428,132,1248,686,144,'wr_zinc')
    t(1243,429,133,1244,685,136,'wc_metal')
    for y in (432,494,626,682):
        t(1248,y-3,132,1316,y+3,137,'wc_metal')
    for y,k in ((427,432),(687,682)):
        t(1317,y-2,8,1324,y+2,137,'oa_cream')
        t(1313,y-2,119,1317,y+2,138,'wr_zinc')
        t.tie((1315,y,123),(1250,k,134))
    t(1263,509,133,1279,611,137,'iron')
    t(1265,511,131,1277,609,133,'tube')
    t.light(1268,560,114,(58,67,63),185)


def install(s):
    if s.chapter not in (8,9) or getattr(s,'academic_way',False):
        return
    group,tier=s.group,s.tier
    try:
        s.group,s.tier='academic_way',0
        if s.chapter==8:
            _library(_Trim(s,'lib',(-1600,2288)))
        else:
            _research(_Trim(s,'f',(2224,560)))
        s.academic_way=True
    finally:
        s.group,s.tier=group,tier
