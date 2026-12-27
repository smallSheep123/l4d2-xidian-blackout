"""Real returns at the teaching wings and the two shopping streets.

Install after model_seams, before plan_course. All new work is visual only.
The window profiles stay inside the 16-HU distance to a solid wall. No model,
trigger, portal brush, marked route, equipment or room contents are moved.
"""
from collections import Counter
from math import hypot

from source import HIDE, decoration


_WINDOWS={'xdu/ed_cold','xdu/ed_front','xdu/ed_day'}
_TEACHING={'admin','a','b','c','e','g','xy1','xy2','eng_train','lib'}


def _overlap(a,b):
    return (a[0]<b[3] and b[0]<a[3] and a[1]<b[4] and b[1]<a[4]
            and a[2]<b[5] and b[2]<a[5])


class _Front:
    """Dimensions along the street (u), outward from the wall (d) and up."""
    def __init__(self,s,o,f):
        self.s,self.o,self.f=s,o,f
        self.a=a=f//2
        self.sign=1 if f%2 else -1
        self.v=o.b[a+3*(f%2)]
        self.l,self.r=o.b[1-a],o.b[4-a]
        self.bottom,self.top=o.b[2],o.b[5]

    def bounds(self,u,U,z,h,d,D):
        v,V=sorted((self.v+self.sign*d,self.v+self.sign*D))
        return (u,v,z,U,V,h) if self.a else (v,u,z,V,U,h)

    def trim(self,u,U,z,h,d,D,m,face=None):
        sides={self.f^1:HIDE}
        if face:sides[self.f]=face
        item=self.s.box(*self.bounds(u,U,z,h,d,D),m,sides=sides)
        item.group,item.tier=self.o.group,0
        item.visual_only=item.full=True
        item.scale_lip=False
        return item

    def trim_distance(self):
        """A street-facing bay needs a real backing, with room for its returns."""
        l,r,a=self.l,self.r,self.a
        z,h=self.bottom,self.top
        front=self.bounds(l+1,r-1,z+14,h-12,0,11)
        gap=99
        for q in self.s.boxes:
            if q is self.o:continue
            b=q.b
            if _overlap(front,b):return
            if (q.group!=self.o.group or q.owner or hasattr(q,'quad') or b[2]>z or
                    b[5]<h or b[1-a]>l or b[4-a]<r or b[a+3]-b[a]<60):continue
            edge=(self.v-b[a+3*(self.f%2)])*self.sign
            if 1<=edge<=3 and not decoration(q):gap=min(gap,edge)
        if gap>3:return
        # Where a pavement edge, covered crossing or older frontage already
        # occupies the rear seam, leave the entire original bay in place.
        bed=self.bounds(l,r,z,h,-gap,0)
        if any(q is not self.o and _overlap(bed,q.b) for q in self.s.boxes):return
        # The northern G wing receives a wall trace *after* plan_course.
        if (self.o.group=='g' and self.f==3 and self.v+self.s.campus_origin[1]==31970
                and l+self.s.campus_origin[0]==38328):return
        # The protruding ledge must not bury an instruction, prop or use point.
        def near(p):
            return (l-36<p[1-a]<r+36 and -3<(p[a]-self.v)*self.sign<52
                    and p[2]<h+22)
        if any(near(p['origin']) for p in self.s.props):return
        if any(near(t['pos']) or t.get('panel') and near(t['panel']) for t in self.s.tasks):return
        # Check from standing height along the original, local plan. Reject a
        # bay if another wing screens it, even if the route is close in plan.
        points=[]
        for p in self.s.walk:
            d=(p[a]-self.v)*self.sign
            along=p[1-a]
            if not (p[2]<72 and 16<d<840 and l-200<along<r+200):continue
            u=min(r-24,max(l+24,along))
            points.append((hypot(d,along-u),d,along,u))
        for dist,d,t,u in sorted(points)[:6]:
            zone=self.bounds(min(t,u)-1,max(t,u)+1,68,69,12,d)
            if not any(_overlap(zone,q.b) and not q.owner and not decoration(q)
                       for q in self.s.boxes):
                return dist,gap

    def windows(self,gap):
        # teaching_art._front: 4 independent bays in 1024x256. The glass
        # runs from rows 30 to 216, with the opening transom at row 82.
        o,f=self.o,self.f
        l,r,z,h=self.l,self.r,self.bottom,self.top
        b=list(o.b)
        b[self.a+3*(1-f%2)]=self.v-self.sign*gap
        o.b=tuple(b)
        o.full=True
        o.mats=['xdu/wc_return' if m==HIDE and i!=f^1 else m
                for i,m in enumerate(o.mats)]
        low=z+round((h-z)*40/256)
        split=h-round((h-z)*82/256)
        high=h-round((h-z)*30/256)
        # Water drip beneath the projecting sill, four dark head shadows.
        light='wc_sill' if o.group in ('admin','e','g','xy1','xy2') else 'stone'
        self.trim(l+1,r-1,low-9,low-6,0,5,'wc_return')
        self.trim(l+1,r-1,low-6,low,0,11,'wc_sill',light)
        self.trim(l+1,r-1,high,high+5,0,8,'wc_return',light)
        cuts=[l+round(i*(r-l)/4) for i in range(5)]
        for i,u in enumerate(cuts):
            self.trim(max(l+1,u-4),min(r-1,u+4),low,high,0,8,'wc_return',light)
            if i==4:break
            U=cuts[i+1]
            self.trim(u+4,U-4,split-2,split+2,0,5,'wc_metal','iron')
            mid=(u+U)//2
            self.trim(mid-2,mid+2,low,split-2,0,4,'wc_metal','silver')


def _windows(s):
    available=[]
    for o in s.boxes:
        if (o.group not in _TEACHING or o.owner or hasattr(o,'quad') or
                o.mode!='fit' or o.b[2]>12 or not 140<=o.b[5]<=205 or not decoration(o)):continue
        for f,m in enumerate(o.mats[:4]):
            if m not in _WINDOWS:continue
            front=_Front(s,o,f)
            if not 370<=front.r-front.l<=1120:continue
            result=front.trim_distance()
            if result:available.append((front,*result))
    # Give each visible wing its first close bay before detailing a second.
    used=Counter()
    for _ in range(6):
        if not available:break
        front,d,gap=min(available,key=lambda row:row[1]+used[row[0].o.group]*175)
        available.remove((front,d,gap))
        if front.trim_distance() is None:continue
        front.windows(gap)
        used[front.o.group]+=1
    return dict(used)


def _shade(front):
    """Fit a pitched canopy between piers, keeping the level of its valance."""
    s,g=front.s,front.o.group
    x,n,l,r=front.v,front.sign,front.l,front.r
    facets=[]
    for i,(group,tier,poly,m) in enumerate(s.surfaces):
        if group!=g or m not in ('lv_awning','lv_shade','iron') or len(poly)!=4:continue
        if {p[0] for p in poly}!={x+n*86,x+n*2} or {p[1] for p in poly}!={l+17,r-17}:continue
        if {p[2] for p in poly}!={117,144}:continue
        facets.append((i,group,tier,poly,m))
    if len(facets)!=2:return False
    rail=front.bounds(l+17,r-17,108,117,83,87)
    rods=[front.bounds(u-3,u+3,111,115,-3,84) for u in (l+23,r-23)]
    match={o.b:o for o in s.boxes if o.group==g and not o.owner and decoration(o)
           and o.b in (rail,*rods)}
    if len(match)!=3:return False
    for i,group,tier,poly,m in facets:
        new=tuple((px,l+21 if py==l+17 else r-21,z) for px,py,z in poly)
        s.surfaces[i]=(group,tier,new,m)
    match[rail].b=front.bounds(l+21,r-21,108,117,83,87)
    match[rail].full=True
    for u,b in zip((l+27,r-27),rods):
        match[b].b=front.bounds(u-3,u+3,111,115,0,83)
        match[b].full=True
        # The return under each sloping edge runs from the outer strut to
        # the wall plate, above head level. Render both sides of the sheet.
        poly=((x+83*n,u,115),(x+2*n,u,115),(x+2*n,u,144),(x+83*n,u,117+27*3/84))
        s.surfaces.extend([(g,0,poly,'wc_metal'),(g,0,poly[::-1],'wc_return')])
    return True


def _shops(s):
    counts=Counter()
    for o in tuple(s.boxes):
        if o.group not in ('dc','zc') or o.owner or not decoration(o):continue
        for f,m in enumerate(o.mats[:2]):
            if not m.startswith('xdu/lv_shop'):continue
            front=_Front(s,o,f)
            width=o.b[3]-o.b[0]
            outer=(o.b[2],o.b[5],width)==(136,179,14)
            if not outer and (o.b[2],o.b[5],width)!=(131,177,1):continue
            # Reference the back of the sign, i.e. the solid shop lintel.
            front.v-=front.sign*width
            shade=outer and _shade(front)
            if shade:counts['awnings']+=1
            l,r=front.l+22,front.r-22
            z=(147 if shade else 136) if outer else 132
            h=176
            # Wide bays used to stretch an 8:1 sign to nearly 15:1. Fit its
            # panel to 8.5:1 and recess the flanking aluminium slat cassettes.
            half=min((r-l)//2-16,round(4.25*(h-z)))
            lo=(l+r)//2-half
            hi=lo+half*2
            o.b=front.bounds(lo,hi,z,h,0,17 if outer else 10)
            o.mats=['xdu/wc_metal']*6
            o.mats[f],o.mats[f^1]=m,HIDE
            o.full=True
            if outer:
                slat='ed_slat' if int(m[-1]) in (0,3,4,5) else 'ed_louvre'
                for a,b,edge in ((l,lo,3),(hi,r,2)):
                    q=front.trim(a,b,z,h,0,9,'wc_metal',slat)
                    q.mats[edge]=q.mats[4]=q.mats[5]=HIDE
                front.trim(l,r,z-3,z,0,19,'wc_return','wc_metal')
                front.trim(l,r,h,h+4,0,21,'wc_metal','wc_sill')
            else:
                # The public arcade has a lower ceiling and narrow return.
                # Leave the wall visible at each end of the smaller plaque.
                front.trim(lo-4,hi+4,h,h+3,0,13,'wc_return','wc_sill')
            counts['street' if outer else 'arcade']+=1
    return dict(counts)


def install(s):
    if getattr(s,'exterior_depth',None) is not None:return
    stats={}
    if s.chapter in (1,7,8,9,10,12):stats['bays']=_windows(s)
    if s.chapter==13:stats['shops']=_shops(s)
    s.exterior_depth=stats
