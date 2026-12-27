"""Finish clipped fence runs against the final chapter cut.

Only ornamental skins and non-solid scenery change. Keep the stock 8/9 HU
collision envelopes, all paths through the nets and the gate sweeps intact.
"""
from collections import Counter, defaultdict
from math import dist

import shapely as geo
from shapely import LineString, Point, Polygon

from .barrier_details import _box, _cap, _ends, _section, _sides
from .streets import WALLPANELS


def _between(a, b, t, side=0):
    d = dist(a, b)
    u, v = (b[0]-a[0])/d, (b[1]-a[1])/d
    return a[0]+t*u-side*v, a[1]+t*v+side*u


def _brace(a, b, foot, head):
    """A flat iron stay on the back of the fabric, welded to two uprights."""
    ends = _between(a, b, 1, 2.12), _between(b, a, 1, -2.12)
    for q, mat in _box(_section(*ends, 2.05), 0, 3.4, 'iron', 'wr_zinc', True):
        yield tuple((x, y, round(z+(foot if dist((x,y),a)<dist((x,y),b) else head),4))
                    for x,y,z in q), mat


class _Works:
    def __init__(self, s):
        self.s = s
        self.faces = []
        self.stats = Counter()
        self.path = LineString([p[:2] for p in s.course])
        self.vertices = set()
        self.levels = defaultdict(list)
        for group,_,q,_ in s.surfaces:
            if group=='barrier_profile' and len({p[2] for p in q})==1:
                self.levels[q[0][2]].append(Polygon([p[:2] for p in q]))

    def seat(self, section, lo, hi):
        # At a butt joint one flange sits on top of the next one. Recess
        # the return very slightly so the exposed corners never share a plane.
        shape=Polygon(section)
        while any(shape.intersection(p).area>.05 for z in (lo,hi) for p in self.levels[z]):
            lo,hi=round(lo+.18,3),round(hi+.18,3)
        for z in (lo,hi):
            self.levels[z].append(shape)
        return lo,hi

    def add(self, name, faces):
        faces = list(faces)
        points = {v for q, m in faces for v in q}
        l,b,r,t = self.s.bounds
        if any(not (l<=x<=r and b<=y<=t) for x,y,z in points):
            return
        self.faces.extend(('barrier_profile',0,q,m) for q,m in faces)
        self.vertices.update(points)
        self.stats[name] += 1

    def post(self, a, b, lo, hi, length=6.4, width=6.8, skin='iron'):
        ends = _between(a,b,-length/2), _between(a,b,length/2)
        section=_section(*ends,width)
        self.add('stiles',_box(section,lo,self.seat(section,lo,hi)[1],skin,'wr_zinc'))

    def rail(self, a, b, lo, hi, width, mat='iron', top='wr_zinc'):
        section=_section(a,b,width)
        self.add('channels',_box(section,*self.seat(section,lo,hi),mat,top,True))

    def truss(self, a, b, lo, hi):
        self.add('stays',_brace(a,b,lo,hi))


def _end_bay(w, a, b, z, compact):
    """Fill the *remaining* length. Never slide a mesh over its neighbour."""
    d=dist(a,b)
    if d<1:
        return
    if d<=16:
        section=_section(a,_between(a,b,d-.35),6.3)
        w.add('end_jambs',_box(section,z,w.seat(section,z,z+129)[1],'iron','wr_zinc'))
        return
    last=_between(a,b,d-3.4)
    w.post(last,a,z,z+130,6,6.6)
    w.add('returns',[(((*a,z+4),(*a,z+128),(*last,z+128),(*last,z+4)),'scare_rd_wire')])
    if compact:
        return
    w.rail(a,last,z+5,z+10,5.25)
    w.rail(a,last,z+120,z+125,5.6)
    bays=max(1,round((d-3.4)/192))
    for i in range(1,bays):
        w.post(_between(a,last,(d-3.4)*i/bays),a,z,z+129)
    if d>90:
        w.truss(_between(a,last,1+(d-3.4)*(bays-1)/bays),last,z+11,z+116)


def _courts(w):
    """Stock roadside fence panels are 512/64 HU. The 256 model is asymmetric.

    fixtures.fence backtracks to fit a short last interval. Split only that
    joint. For the vertex-limited north sector retain full stock modules up
    to the very last cut. All positions are measured before pivot correction.
    """
    s=w.s
    compact=s.chapter==14
    runs=defaultdict(list)
    lengths={'trackwire512':512,'wire256':256,'trackwire64':64}
    for i,p in enumerate(s.props):
        if p['_group'] not in ('north_field','south_field','west_sports','south_courts','twin_pools','radio'):
            continue
        if p['kind'] not in lengths or p['yaw'] not in (0,90):
            continue
        axis=0 if p['yaw']==90 else 1
        xyz=p['origin']
        half=lengths[p['kind']]/2
        runs[p['_group'],axis,xyz[1-axis],xyz[2]].append((xyz[axis]-half,xyz[axis]+half,i))
    replacements={}
    for (_,axis,fixed,z),parts in runs.items():
        def xy(x):
            return (x,fixed) if axis==0 else (fixed,x)
        stop=None
        for lo,hi,j in sorted(parts):
            p=s.props[j]
            if stop is not None and lo<stop:
                w.stats['overlap_hu']+=int(min(stop,hi)-lo)
                w.stats['joints']+=1
                replacements[j]=[]
                if hi<=stop:
                    continue
                if compact:
                    while hi-stop>=64:
                        replacements[j].append(dict(p,kind='trackwire64',
                            model='models/props_exteriors/roadsidefence_64.mdl',
                            origin=[*xy(stop+32),z]))
                        stop+=64
                _end_bay(w,xy(stop),xy(hi),z,compact)
            elif p['kind']=='wire256':
                # The stock MDL runs from local Y -130 to +126.
                p['origin']=[*xy((hi+lo)/2+(2 if axis==1 else -2)),z]
                w.stats['pivots']+=1
            stop=hi
    if replacements:
        s.props[:]=[p for j,old in enumerate(s.props) for p in replacements.get(j,(old,))]


def _screens(w):
    """Sit the green ball net *on* the posts. Its old outer face stood
    one unit clear of the steel. The hidden solid is a separate box.
    """
    for o in w.s.boxes:
        if 'xdu/scare_net' not in o.mats or not getattr(o,'visual_only',False):
            continue
        side=o.mats.index('xdu/scare_net')
        if side not in (0,2):
            continue
        k=side//2
        box=list(o.b)
        lo,hi,z=box[1-k],box[4-k],box[2]
        if box[k+3]-box[k]!=8 or hi-lo<48:
            continue
        box[k]+=4
        o.b=tuple(box)
        def at(x):
            return (box[k],x) if k==0 else (x,box[k])
        a,b=at(lo+3),at(hi-3.4)
        w.rail(a,b,z+3,z+8,4.72,'sage')
        # A final course shorter than the repeat used to hang free.
        gap=(hi-lo-4)%162-2
        if gap>10:
            w.post(b,a,z,z+135,6,6.6,'sage')
        if gap>62:
            w.truss(at(hi-3-gap),b,z+10,z+119)
        if hi-lo>=169:
            w.truss(a,at(lo+165),z+119,z+10)
        w.stats['nets']+=1


def _ties(w,limit):
    """Give the coil a supporting cable and steel tie-offs. Ignore solid
    hoarding, covered spans and rolls clipped low to fit an arcade."""
    candidates=[]
    for group,_,q,m in w.s.surfaces:
        if m!='scare_cp_spiral' or min(p[2] for p in q)!=123:
            continue
        a,b=_ends(q)
        if dist(a,b)<126:
            continue
        line=LineString((a,b))
        near=line.distance(w.path)
        if w.s.chapter==1 and abs(a[1]-707)<2:
            near=0
        if group=='finale':
            near*=.5
        if near<=940:
            candidates.append((near,group,a,b,line.centroid))
    for _,group,a,b,mid in sorted(candidates, key=lambda row:row[0]):
        if not any(o.group==group and getattr(o,'transparent',False)
                   and o.b[5]>=128 and Polygon(o.quad).distance(mid)<2
                   for o in w.s.boxes if hasattr(o,'quad')):
            continue
        d=dist(a,b)
        count=max(1,round(d/256))
        if len(w.vertices)+8*(count+2)>limit:
            continue
        start=_between(a,b,3,-.75)
        end=_between(b,a,3,.75)
        w.rail(start,end,130.85,132.55,2.25,'iron','iron')
        for i in range(count+1):
            p=_between(start,end,(d-6)*i/count)
            w.post(p,start if i else end,121,148,3.8,3.8)
        w.stats['coil_runs']+=1


def _railings(w, limit):
    """Give only unfinished wire and picket runs a cross section. Respect
    previous folded caps and brick/steel inserts built by sideyards/estate.
    """
    s=w.s
    members=[]
    posts=[]
    ranked=[]
    for group,_,q,mat in s.surfaces:
        if group=='barrier_profile' and len({p[2] for p in q})==1:
            face=Polygon([v[:2] for v in q])
            h=q[0][2]
            if face.length<42 and h>64:
                posts.append(face.centroid)
            elif face.length>24:
                members.append((face,h))
        if mat not in ('scare_rd_wire','scare_rd_park','scare_rd_guard'):
            continue
        if group in ('garden_front','sideyards'):
            continue
        a,b=_ends(q)
        if dist(a,b)<16:
            continue
        line=LineString([a,b])
        near=line.distance(w.path)
        if s.chapter==3 and line.distance(Point(-702,-956))<760:
            near=0
        if group=='fence_line' and s.chapter==1:
            near=0
        if group=='finale':
            near*=.3
        if near>2050 or (group=='water' and near>380):
            continue
        ranked.append((near,group,a,b,mat,min(p[2] for p in q),max(p[2] for p in q)))
    for o in s.boxes:
        if o.group in ('fence_line','garden_edge') and o.b[5]>90 and 'tools/toolsnodraw' not in o.mats:
            x,y,z,X,Y,h=o.b
            posts.append(Point((x+X)/2,(y+Y)/2))
    l,B,r,T=s.bounds
    for near,group,a,b,mat,z,h in sorted(ranked):
        if len(w.vertices)+64>limit:
            break
        d=dist(a,b)
        guard=mat=='scare_rd_guard'
        park=mat=='scare_rd_park'
        mid=LineString((a,b)).centroid
        floors=[H for poly,H in members if poly.distance(mid)<.5]
        def safe(point,other):
            x,y=point
            return point if l+5<x<r-5 and B+5<y<T-5 else _between(point,other,6)
        A,D=safe(a,b),safe(b,a)
        if not any(h-14<=H<=h+2 for H in floors) and not (guard and z==11):
            level=h-(h-z)*(.075 if park or guard else .04)
            w.rail(A,D,round(level-2.8,3),round(level+2.2,3),6.6)
        foot=z+(h-z)*(.15 if park else .071)
        if not guard and not any(z+3<=H<=foot+1 for H in floors):
            w.rail(A,D,z+.12,round(foot,3),7.6,
                   'rd_cast' if park else 'iron','rd_nose' if park else 'wr_zinc')
        n=max(1,round(d/WALLPANELS[mat]))
        seams=[A]+[_between(a,b,d*i/n) for i in range(1,n)]+[D]
        for p in seams:
            if len(w.vertices)+8>limit:
                break
            pt=Point(p)
            if any(q.distance(pt)<7 for q in posts):
                continue
            w.post(p,a if p!=A else b,z-.15,h+1.25)
            posts.append(pt)
        if guard or d<108 or near>910:
            continue
        # End stays carry tension at an exposed corner. Park pickets get
        # a second narrow horizontal channel instead of a chain-link brace.
        if park:
            level=h-(h-z)*.18
            w.rail(A,D,round(level-1.6,3),round(level+1.3,3),4.3)
        else:
            for j in ([0,n-1] if n>2 else [0]):
                u,v=seams[j:j+2]
                if len(w.vertices)+8>limit or not all(
                        any(q.distance(Point(p))<5 for q in posts) for p in (u,v)):
                    continue
                if j:
                    u,v=v,u
                w.truss(u,v,round(foot+2,3),h-14)


def _splices(s):
    """Two independently clipped branches can cover the same terminal wire
    and both ask for a post. Match the actual end sections, never a map ID.
    """
    rows=s.surfaces
    drop=set()
    panels=defaultdict(list)
    caps=[]
    profiles={}
    for i,(g,t,q,m) in enumerate(rows):
        if g in ('closures','detour') and m in ('scare_rd_wire','scare_cp_spiral'):
            panels[g,t,m,q[0][2],q[1][2]].append(i)
        if g!='barrier_profile':
            continue
        profiles[q,m]=i
        if m=='silver' and len(q)==4 and len({p[2] for p in q})==1:
            if abs(Polygon([p[:2] for p in q]).area-6.84*7.25)<.01:
                caps.append((q[0][2],i,Point((q[0][0]+q[2][0])/2,(q[0][1]+q[2][1])/2)))
    # Keep the tallest of two corner posts less than a third of a post
    # width apart. Each upright has four flanks followed by its cap.
    ends=[]
    for height,i,p in sorted(caps,reverse=True):
        if any(p.distance(q)<2 for q in ends):
            drop.update(range(i-4,i+1))
        else:
            ends.append(p)

    for (group,tier,mat,z,h),indices in panels.items():
        for j,i in enumerate(indices):
            if i in drop:
                continue
            a,b=_ends(rows[i][2])
            run=LineString((a,b))
            for other in indices[j+1:]:
                if other in drop:
                    continue
                c,d=_ends(rows[other][2])
                other_run=LineString((c,d))
                if run.distance(other_run)>.01:
                    continue
                if run.length<15 and max(other_run.distance(Point(p)) for p in (a,b))<.01:
                    drop.add(i)
                    break
                if run.distance(Point(c))>.01 or run.project(Point(c))>=run.length-.5:
                    continue
                if run.distance(Point(d))<.01 and dist(c,d)<15:
                    drop.add(other)
                    continue
                # Join only exactly collinear, same-facing courses. In
                # particular never cross a designed gap in front of a gate.
                if dist(a,d)<=dist(a,b) or dist(b,_between(a,d,dist(a,b)))>.001:
                    continue
                if mat=='scare_rd_wire':
                    def members(u,v):
                        level=round(h-(h-z)*.04,3)
                        yield from _box(_section(u,v,7.5,1),level-3,level+2.75,'iron','silver',True)
                        yield from _box(_section(u,v,8.7,1),z-.1,round(z+(h-z)*.071,3),'iron','silver')
                    old=[*members(a,b),*members(c,d)]
                    if any(k not in profiles for k in old):
                        continue
                    drop.update(profiles[k] for k in old)
                    rows.extend(('barrier_profile',0,q,m) for q,m in members(a,d))
                rows[i]=(group,tier,((*a,z),(*a,h),(*d,h),(*d,z)),mat)
                drop.add(other)
                break
    rows[:]=[row for i,row in enumerate(rows) if i not in drop]


def _curbs(s):
    """A cast foot turns the corner as one piece. Unify the 18 HU wide
    elbows so neither the stone lid nor a return wall doubles at a turn.
    """
    pads={}
    for i,(g,_,q,m) in enumerate(s.surfaces):
        if g=='fence_line' and m=='rd_nose' and all(p[2]==28 for p in q):
            if all(row[0]==g and row[3]=='rd_cast' for row in s.surfaces[i-4:i]):
                pads[i]=Polygon([v[:2] for v in q])
    joints={i for i,p in pads.items() if any(i!=j and p.overlaps(q) for j,q in pads.items())}
    if not joints:
        return
    drop={n for i in joints for n in range(i-4,i+1)}
    s.surfaces[:]=[row for i,row in enumerate(s.surfaces) if i not in drop]
    slab=geo.union_all([pads[i] for i in sorted(joints)]).simplify(.95)
    for p in geo.get_parts(geo.orient_polygons(slab)):
        sides=_sides(list(p.exterior.coords[:-1]),0,28,'rd_cast')
        s.surfaces.extend(('fence_line',0,q,m) for q,m in sides)
    roof=geo.orient_polygons(geo.constrained_delaunay_triangles(slab))
    for tri in geo.get_parts(roof):
        s.surfaces.append(('fence_line',0,*_cap(tri.exterior.coords[:-1],28,'rd_nose')))


def install(s):
    if hasattr(s,'fencework_report'):
        return s.fencework_report
    old=len(s.surfaces)
    _splices(s)
    w=_Works(s)
    w.stats['duplicate_faces']=old-len(s.surfaces)
    if s.chapter in (1,15):
        _curbs(s)
    _courts(w)
    _screens(w)
    limit={1:1620,3:1820,4:1740,6:2860,15:3170}.get(s.chapter)
    if limit:
        _railings(w,limit)
        _ties(w,limit)
    s.surfaces.extend(w.faces)
    if hasattr(s,'geometry'):
        s.geometry[:old]=[(q,m) for g,t,q,m in s.surfaces]
    s.fencework_report=dict(w.stats,vertices=len(w.vertices),faces=len(w.faces))
    return s.fencework_report
