"""Window and entry relief on closed buildings visible from a chapter route.

The university 3-D guide (gis.xidian.edu.cn, campus 21047) distinguishes
vertical stair glazing on the brick residences, the deep teaching windows,
the precast south flats and the pale metal spandrels on the research wings.
See docs/复核北区.md, 复核教学区.md and 复核南区与场馆.md. The relief depths
are estimates. Window positions come from the actual artwork in this project.
No room, entrance, lamp, blocker or collision proxy is introduced here.
"""
from collections import Counter

import numpy as np
import shapely as geo

from source import HIDE, collision_brush
from .living import Front

# Limit added unique vertices, independent of visibility and the number of
# route samples. Includes upper windows, mouldings, handles and all returns.
BUDGET={2:992,5:616,7:832,8:416,14:280}
_SKIP={'shelter','scenario','resupply','field_rooms','detour','closures',
       'fence_line','indoor','road','water','streets'}
_FRAMES={'lv_stair','so_unit','ws_hangar','ws_poolhouse','ws_cabin','ed_louvre',
         'so_foyer','so_corridor','so_flat','so_lab_base','so_semi',
         'so_teacher','so_projecting','so_recess_bay','ed_glass','ed_workshop',
         'ed_archive','ed_xy','ed_cold','ed_day','ed_front','shutters'}


def _spans(m,W,b,t,offset):
    """U goes to the right as seen from the route. Z is room elevation.
    Yield independent lights so a cut-out, doorway or AC box can interrupt
    an elevation without discarding the rest of that building.
    """
    H=t-b
    if m.startswith(('lv_old','lv_grad','lv_tower')):
        # living_art.field: four paired bays with alternating narrow wash
        # lights. The bearing wall continues behind the full balcony frame.
        k=int(m.rstrip('b')[-1])
        if not 142<=H/k<=173 or not 388<W<1080:return
        kind='old' if 'old' in m else 'grad' if 'grad' in m else 'tower'
        w={'tower':225,'old':173,'grad':163}[kind]
        for floor in range(min(k,3)):
            z=b+floor*H/k
            for j in range(4):
                x=256*j+(21 if j%2==0 else 235-w)
                # Leave the brick edge exposed next to the existing jambs.
                lo=46 if kind=='grad' else 33 if z<15 else 26
                yield x*W/1024+1,(x+w)*W/1024-1,z+lo,z+140,kind
    elif m=='lv_stair' and 64<=W<=226:
        yield 15,W-15,max(36,b+5),t-5,'stair'
    elif m=='so_unit' and 80<W<150:
        yield W*.10,W*.86,b+3,b+H*.854,'entrance'
    elif m=='shutters' and 104<W<420 and H<184:
        yield 5,W-5,b+5,t-3,'roller'
    elif m=='ws_hangar' and W>440:
        yield W*57/1024,W*163/1024,b+3,b+H*170/256,'entrance'
        for j in range(2,8):
            x=(6+j*126)*W/1024
            yield x-4,x+4,b+4,t-6,'blade'
    elif m=='ws_cabin' and W>126:
        yield W*.106,W*.41,b+4,b+H*.85,'entrance'
        yield W*.54,W*.9,b+H*.36,b+H*.79,'work'
    elif m=='ws_poolhouse' and W>830:
        for j in range(6):
            u=(j+.5)*W/6
            for i in (0,1):
                door=not i and j in (0,4)
                r=W*(68 if door else 110)/2048
                lo=b+(4 if door else H*(83+i*246)/512)
                yield u-r,u+r,lo,b+H*(214+i*246)/512,'entrance' if door else 'work'
    elif m.startswith(('ed_day','ed_front','ed_cold')) and W>331:
        for i in range(4):
            yield (i+.042)*W/4,(i+.959)*W/4,b+.156*H,b+.883*H,'faculty'
            # A partly opened transom can still fit inside a bay whose
            # sill and jambs were already modelled by exterior_depth.
            if i in (0,3):
                x=i+(.07 if i==0 else .53)
                yield x*W/4,(x+.40)*W/4,b+.725*H,b+.855*H,'casement'
    elif m in ('ed_archive','ed_xy','ed_workshop'):
        levels,n={'ed_archive':(4,4),'ed_workshop':(4,6),'ed_xy':(5,5)}[m]
        if not 110<=H/levels<226:return
        for i in range(3):
            z=b+i*H/levels
            for j in range(n):
                e=.044 if n==6 else .004 if n==4 else .021 if j%2 else .028
                l,r=j*W/n+max(6,e*W),(j+1)*W/n-max(6,e*W)
                lo,hi=(.18,.875) if n==6 else (.343,.755) if n==4 else (.062,.95) if j%2 else (.29,.837)
                yield l,r,z+H/levels*lo,z+H/levels*hi,'work' if n==6 else 'faculty'
    elif m=='ed_glass' and W>130:
        for i in range(3):
            z=b+i*H/4
            yield 17,W-17,z+8,z+H/4-8,'atrium'
    elif m=='ed_louvre' and W>130 and H>260 and b>=145:
        yield 13,W-13,b+12,min(t-12,b+286),'louvre'
    elif m.startswith('ed_') and m.endswith('_upper'):
        # teaching_art._wall removes one level on the upper sheets. These
        # are independent profiles, not scaled copies of the ground windows.
        kind=m[3:-6]
        levels,cols={'office':(6,6),'research':(6,5),'annex':(2,3),
                     'studio':(4,3),'workshop':(3,6),'archive':(3,4)}.get(kind,(4,5))
        pitch=H/levels
        if not 104<=pitch<=205:return
        e,lo,hi={'office':(12,.12,.94),'research':(12,.12,.94),
                 'annex':(15,.143,.906),'studio':(15,.145,.906),
                 'workshop':(45,.135,.906),'archive':(10,.33,.775)}.get(kind,(29,.289,.837))
        for i in range(min(2,levels)):
            for j in range(cols):
                yield W*(j/cols+e/1024),W*((j+1)/cols-e/1024),b+(i+lo)*pitch,b+(i+hi)*pitch,'faculty'
    elif m=='so_foyer' and W>=224:
        # Regular 32-HU curtain grid, tiled in world space, not stretched.
        a=(-offset)%32+32
        for u in range(a,int(W)-99,128):
            yield u+6,u+122,max(8,b+5),min(154,t-7),'atrium'
    elif m in ('so_projecting','so_recess_bay'):
        for i in range(3):
            yield 6,W-6,b+H*(i+.19)/11,b+H*(i+.87)/11,'projected'
    elif m.startswith('so_end') or m.startswith('so_'):
        levels={'so_corridor':11,'so_flat':11,'so_lab_base':2,'so_semi':3,'so_teacher':17}.get(m)
        if m.startswith('so_end'):
            levels=int(m[6:])
            if W>270:return
        if not levels or H/levels<90:return
        cols=1 if m.startswith('so_end') else 7
        for i in range(min(levels,3)):
            for j in range(cols):
                balcony=m=='so_flat' and j in (0,3,6)
                l,r=(.06,.95) if balcony else (.19,.79)
                lo,hi=(.12,.82) if balcony else (.22,.95 if m=='so_lab_base' else .82)
                yield (j+l)*W/cols,(j+r)*W/cols,b+(i+lo)*H/levels,b+(i+hi)*H/levels,'projected' if balcony else 'flat'


class _Panel:
    """A reveal with a raised surround and two sets of perpendicular returns.
    All seams are backed by the original wall. Use 12 HU or less at eye level.
    """
    def __init__(self,f):
        self.f=f
        self.faces=[]

    def rect(self,l,r,z,h,d):
        return tuple((*self.f.pt(x,-d),y) for x,y in ((l,z),(l,h),(r,h),(r,z)))

    def join(self,a,b,mat):
        for i in range(4):
            j=(i+1)%4
            self.faces.append(((a[i],a[j],b[j],b[i]),mat))

    def batten(self,l,r,z,h,d,mat,front=None,base=0):
        a=self.rect(l,r,z,h,base)
        b=self.rect(l,r,z,h,d)
        self.join(a,b,mat)
        if base:self.faces.append((a[::-1],mat))
        self.faces.append((b,front or mat))

    def add(self,l,r,z,h,kind,detail):
        w=r-l
        c=(r+l)//2
        band=kind in ('grad','tower','old','projected')
        if kind=='blade':
            self.batten(l,r,z,h,9,'iron','wr_zinc')
            return
        if kind=='casement':
            # Top hinge fixed to the existing crosspiece. Fold the lower
            # edge out and keep a real open shadow behind the pane.
            def tilted(x,X,b,t,d):
                return tuple((*self.f.pt(v,-(h-y)*9/(h-z)-d),y)
                             for v,y in ((x,b),(x,t),(X,t),(X,b)))
            inside=tilted(l,r,z,h,0)
            rim=tilted(l,r,z,h,2)
            glass=tilted(l+2,r-2,z+2,h-2,2)
            self.join(inside,rim,'wc_metal')
            self.join(rim,glass,'wr_zinc')
            self.faces.append((glass,'so_blueglass'))
            self.faces.append((inside[::-1],'iron'))
            return
        if kind=='louvre':
            self.batten(l-4,l,z,h,16,'wc_metal')
            self.batten(r,r+4,z,h,16,'wc_metal')
            for y in range(z+10,h-5,25):
                a=self.rect(l,r,y,y+5,0)
                b=self.rect(l,r,y-7,y-2,16)
                self.join(a,b,'wc_return')
                self.faces.append((b,'wr_zinc'))
            return
        wall='lv_clay' if kind=='old' else 'so_pier' if kind in ('flat','projected') else 'wc_return'
        front='wc_sill' if kind in ('flat','tower','stair','faculty') else (
            'wr_zinc' if kind in ('atrium','work') else 'stone')
        # Construct the four-sided hood as one continuous mitred profile.
        # A deeper sill casts a pronounced return under the lower rail.
        D=9 if z<150 else 16
        d=3 if w<63 else 5
        ring=self.rect(l-d,r+d,z-3,h+3,0)
        lip=self.rect(l-d,r+d,z-3,h+3,D)
        inner=self.rect(l,r,z,h,D)
        self.join(ring,lip,wall)
        self.join(lip,inner,front)
        self.join(inner,self.rect(l,r,z,h,0),'wc_return')
        if not detail:return
        if kind in ('entrance','roller'):
            self.batten(l-3,r+3,h+3,h+9,12,'iron','silver')
            if kind=='roller':
                self.batten(l,r,z,z+5,6,'iron')
                self.batten(c-15,c+15,z+13,z+16,7,'iron','silver')
            else:
                self.batten(c-2,c+2,z,h,4,'iron','wc_metal')
                for x in (c-9,c+9):
                    for a in (z+29,z+50):
                        self.batten(x-2,x+2,a,a+3,7,'iron')
                    self.batten(x-1,x+1,z+28,z+54,10,'wr_zinc',base=7)
        elif band:
            y=z+(23 if kind=='grad' else 35)
            self.batten(l,r,y,y+3,D,'iron','wc_metal')
            # Square tube rail on short spigots, with exposed glass behind.
            for x in (c-20,c+20) if w>85 else (c,):
                self.batten(x-1,x+2,z,y,D,'wc_metal',base=D-3)
            self.batten(l-4,r+4,z-6,z-3,D+3,'wc_return','wc_sill')
        else:
            y=round(z+(h-z)*(.49 if kind=='stair' else .34 if kind=='atrium' else .73))
            self.batten(l,r,y-2,y+2,5,'iron','wc_metal')
            if w>54:
                self.batten(c-2,c+2,z,y-2,4,'wc_metal','wr_zinc')
            if kind=='atrium' and w>=100:
                for x in (c-w//4,c+w//4):
                    self.batten(x-1,x+2,z,h,8,'wc_metal','wr_zinc')


def _covers(s):
    """Broad phase for route visibility and local intersections, including
    original window mouldings, shrubs, moving doors and both shelter cuts.
    """
    blockers=[]
    heights=[]
    items=[]
    outlines={}
    def add(b,outline=None):
        if b[2]<540 and b[5]>4:
            if outline:
                outlines[len(items)]=geo.LineString(outline).convex_hull
            items.append(b)
    for o in s.boxes:
        l,b,z,r,t,h=o.b
        if z>=540 or h<=4:continue
        add(o.b,getattr(o,'quad',None))
        if (h>38 and collision_brush(o) and not o.owner
                and o.group not in ('garden_edge','fence_line','closures','water','detour')
                and max(r-l,t-b)>28):
            blockers.append(geo.Polygon(o.quad) if hasattr(o,'quad') else geo.box(l,b,r,t))
            heights.append(o.b)
    for g,_,p,m in s.surfaces:
        if g in ('streets','berm','roadpaint','trail'):continue
        x,y,z=zip(*p)
        if max(z)>4 and min(z)<540:
            add((min(x),min(y),min(z),max(x),max(y),max(z)),
                p if max(x)-min(x)>80 and max(y)-min(y)>80 else None)
    for room in s.rooms.values():
        l,b,r,t=room['bounds']
        add((l-32,b-32,-64,r+32,t+32,300))
    for p in s.props:
        x,y,z=p['origin']
        d=44 if p.get('kind') in ('tree','bush','pine','cherry') else 29
        add((x-d,y-d,z-20,x+d,y+d,z+155))
    for e in s.tasks:
        for p in (e['pos'],e.get('panel')):
            if p:
                x,y,z=p
                add((x-48,y-48,z-36,x+48,y+48,z+122))
    l,b,z,r,t,h=zip(*items)
    plan=geo.box(l,b,r,t)
    for i,q in outlines.items():plan[i]=q
    return (geo.STRtree(blockers),heights),geo.STRtree(plan),items


def _seen(solid,a,b,h):
    # Trace at eye level at the player, increasing altitude towards an
    # upper opening. A wall below that line does not hide a projecting fin.
    tree,heights=solid
    for i in tree.query(geo.LineString([a,b]),predicate='intersects'):
        rect=heights[i]
        lo,hi=0.,1.
        for j in (0,1):
            d=b[j]-a[j]
            if abs(d)<.001:continue
            t,T=sorted(((rect[j]-a[j])/d,(rect[j+3]-a[j])/d))
            lo=max(lo,t)
            hi=min(hi,T)
        z,Z=sorted((62+(h-62)*lo,62+(h-62)*hi))
        if rect[2]<Z and z<rect[5]:return False
    return True


def _walk(s):
    p=np.asarray(s.course)
    a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    t=np.arange(0,a[-1]+1,86)
    x,y,z=(np.interp(t,a,q) for q in p.T)
    mask=(z<90)&(z>-24)
    return x[mask],y[mask]


def _bays(s,walk):
    X,Y=walk
    for o in s.boxes:
        x,y,z,X1,Y1,h=o.b
        if (o.owner or o.group in _SKIP or o.group in s.cores or z>216 or h-z<80
                or o.group.startswith(('xd_shelter','xd_rescue'))
                or hasattr(o,'quad') or max(X1-x,Y1-y)<72):
            continue
        for i,mat in enumerate(o.mats[:4]):
            if mat==HIDE:continue
            m=mat.removeprefix('xdu/')
            # Finished residential and teaching skins are fitted later,
            # after the district-specific wall profiles are known.
            if m.startswith(('lv_','ed_','so_')) and m not in ('ed_louvre','so_unit','so_foyer'):continue
            if (m not in _FRAMES and not m.startswith(('lv_old','lv_grad','lv_tower','so_end'))
                    and not (m.startswith('ed_') and m.endswith('_upper'))
                    or o.mode!='fit' and m not in ('so_foyer','shutters','ed_louvre')):continue
            a,b=((x,Y1),(X1,y),(x,y),(X1,Y1))[i]
            W=(Y1-y) if i<2 else (X1-x)
            if W<72:continue
            f=Front(s,a,b,i)
            u=(X-a)*f.ux+(Y-b)*f.uy
            v=(X-a)*f.uy-(Y-b)*f.ux
            take=(v>20)&(v<1930)&(u>-1250)&(u<W+1250)
            if not take.any():continue
            us,vs=u[take],v[take]
            for l,r,low,high,kind in _spans(m,W,z,h,f.ux*a+f.uy*b):
                l,r,low,high=map(round,(l,r,low,high))
                if r-l<17 and kind!='blade' or high-low<(14 if kind=='casement' else 42):continue
                if low<3 or high>505:continue
                centre=(l+r)/2
                du=us-centre
                d=np.hypot(du,vs)
                score=d+.38*abs(du)+280*np.maximum(0,.55-vs/d)
                if score.min()>1950:continue
                c=f.pt(centre,-1)
                eye=np.column_stack((X[take],Y[take]))[score.argsort()[:12]]
                yield (f,o.group,m,kind,l,r,low,high,c,score.min(),eye)


def _clean(rect,index,items):
    l,b,z,r,t,h=rect
    for k in index.query(geo.box(l,b,r,t),predicate='intersects'):
        x,y,Z,X,Y,H=items[k]
        if x<r and y<t and z<H and l<X and b<Y and Z<h:
            return False
    return True


def install(s):
    if hasattr(s,'frontage_report'):return s.frontage_report
    cap=BUDGET.get(s.chapter,1280)
    if not cap:return
    solid,index,items=_covers(s)
    route=geo.LineString(s.course)
    candidates=[]
    for f,g,m,k,l,r,z,h,c,score,eyes in _bays(s,_walk(s)):
        # Include 1 HU beyond the casing: abutting a pier exactly would
        # put its side return in the same plane as the existing concrete.
        margin=4 if r-l<63 else 6
        protrude=12 if z<150 else 19
        limit=f.bounds(l-margin,-protrude,z-3,r+margin,0,h+3)
        if not _clean(limit,index,items):continue
        if z<105 and route.distance(geo.box(*limit[:2],*limit[3:5]))<18:continue
        if not any(_seen(solid,p,c,(z+h)/2) for p in eyes[::2]):continue
        important=k in ('entrance','roller','stair')
        cost=score+max(0,z-90)*2-(226 if important else 0)+(55 if k=='casement' else 0)
        candidates.append((cost,g,m,k,l,r,z,h,f,limit))
    used=Counter()
    sample=[]
    spans=[]
    faces=[]
    verts=set()
    # Prefer the next adjoining light, but avoid spending a chapter on a
    # single dorm facade. A high visible sill can be cheaper than a door.
    while candidates and len(verts)+8<=cap:
        node=min(candidates,key=lambda row:row[0]+used[row[1]]*48)
        candidates.remove(node)
        cost,g,m,k,l,r,z,h,f,rect=node
        if any(all(a[j]<rect[j+3] and rect[j]<a[j+3] for j in range(3)) for a in spans):continue
        rich=(z<150 and (cost<730 or k in ('entrance','roller','stair','atrium','faculty','work'))
              or z>=150 and k in ('atrium','faculty') and cost<1320)
        if rich:
            protrude=12 if z<150 else 19
            full=f.bounds(l-6,-protrude,z-6 if k in ('old','grad','tower','projected') else z-3,
                          r+6,0,h+(9 if k in ('entrance','roller') else 3))
            rich=_clean(full,index,items) and not any(
                all(a[j]<full[j+3] and full[j]<a[j+3] for j in range(3)) for a in spans)
        for detail in ((True,False) if rich else (False,)):
            p=_Panel(f)
            p.add(l,r,z,h,k,detail)
            new=verts.union(q for poly,key in p.faces for q in poly)
            if len(new)<=cap:break
        else:continue
        spans.append(full if detail else rect)
        faces.extend(p.faces)
        verts=new
        used[g]+=1
        sample.append((g,m,*f.pt((l+r)//2,0),z,h,detail))
    s.surfaces.extend(('frontages',0,poly,key) for poly,key in faces)
    if hasattr(s,'geometry'):
        s.geometry.extend(faces)
    s.frontage_report=dict(vertices=len(verts),faces=len(faces),openings=sample)
    return s.frontage_report
