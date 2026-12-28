"""Close views of the teaching precinct, concourses and indoor sports halls.

Run on a cut after the seam fixes. Heights are in HU. A cover strip is a
shallow, closed piece on a real wall, never a replacement for its collision.
"""
from collections import defaultdict
from copy import copy
from math import floor,ceil,hypot

from source import collision_brush, mat


_GROUPS={2:('sport','mus','swim'),3:('hall',),6:('act',),7:('a','b','c'),
         8:('lib',),9:('d','e','f'),10:('g','xy1','xy2'),
         15:('north_field','twin_pools','finale')}
_FLOORS=(6,154,310,466,622,778,934)
_SHORT={'a','b','c','e','f','g','xy1','xy2','lib'}


def paints():
    """Original periodic 256-HU tile sets. Grout and chipped enamel, no text."""
    import numpy as np
    from finishes import _rgb,_fractal,_patina
    rng=np.random.default_rng(28963)
    y,x=np.ogrid[:512,:512]
    def noise(a,b):return _fractal(rng,512,512,a,b)
    worn=_patina(rng)
    # Teal glazed tile in the wet rooms. The original floor tile, wrapped
    # around every vertical cut face, had no edge, separate joints or drip.
    dx=x%64
    tiles=rng.normal(0,6.2,(11,8))[((-y-10)%512)//48,x//64]
    dy=((-y-10)%512)%48
    hair=noise(131,173)*.38+noise(21,27)*.64
    film=np.clip((hair-.371)*8,0,1)
    stain=np.maximum(0,noise(66,4)+noise(127,12)*.46+.14)
    val=worn*.74+tiles-stain*23+film*19
    val+=np.where((dx==2)|(dy==3),19,0)-np.where((dx==63)|(dy==47),16,0)
    base=np.where((((-y-10)%512)<156)[...,None],(91,130,129),(164,182,173))
    tile=base+val[...,None]
    joint=(dx<2)|(dy<2)
    tile=np.where(joint[...,None],np.array((61,68,64))+worn[...,None]*1.4,tile)
    yield 'wr_wet',_rgb(tile)
    # High translucent wired lights over the tiled plinth in the pool hall.
    # Two bays per repeat. The horizontal frame lines coincide with the
    # projecting ledge and the clerestory rail in _pool.
    z=(-y%512)/2
    pane=(38,62,67)+(noise(9,6)*18+noise(73,17)*6+val*.53)[...,None]
    pane-=np.exp(-np.minimum(x%128,128-x%128)/12)[...,None]*(16,23,23)
    pane+=np.exp(-abs(z-70)/22)[...,None]*(12,16,15)
    pane+=np.where((((x+y)%16)==0)|(((x-y)%16)==0),-6,0)[...,None]
    gasket=(x%128<7)|(abs(z-133)<2)|(abs(z-58)<3)|(abs(z-174)<3)
    pane=np.where(gasket[...,None],(36,40,39)+worn[...,None],pane)
    pane+=np.where((x%128==5)|(z==131)|(z==171),58,0)[...,None]
    yield 'wr_pool',_rgb(np.where((z<55)[...,None],tile,pane))
    # Hammer-finish metal around the shower partitions and cool glass.
    brushed=noise(6,272)*17+noise(108,11)*9+worn
    chip=np.clip((noise(52,84)*.5+noise(99,126)*.55+.006*worn-.369)*14,0,1)
    steel=brushed[...,None]+(105,120,119)+chip[...,None]*(22,-26,-48)
    steel+=(np.roll(chip,1,0)-chip)[...,None]*30
    yield 'wr_zinc',_rgb(steel)
    # Straight-grain dark timber. For the narrow jamb returns this remains
    # at world scale instead of stretching across the height of a door.
    xx=(x+(noise(8,7)*8).astype(int))%512
    grain=(noise(155,4)*25+noise(86,6)*17+noise(27,3)*27)[y,xx]
    yield 'wr_oak',_rgb((116,79,57)+(grain+worn*.73)[...,None])
    chip=noise(191,231)*.7+noise(105,116)*.36+worn*.004
    aggregate=worn+np.where(chip>.21,39,np.where(chip<-.24,-28,0))
    yield 'wr_skirt',_rgb((71,76,73)+aggregate[...,None])


def _curtain(s,g,lo,hi,front,back,width,*,lower=True,upper=True):
    """Mitre the two faces of every chord around its original centreline.

    The old mesh had two coincident quads at every chord. A corner shared
    by two chords is offset by their bisector, not two independent normals.
    These are the same chords as planar.beam. Keep its original convex hull.
    """
    rows=defaultdict(list)
    for i,(group,t,poly,m) in enumerate(s.surfaces):
        if group!=g or m not in (front,back) or len(poly)!=4:continue
        if {v[2] for v in poly}!={lo,hi}:continue
        if len({p[:2] for p in poly})!=2:continue
        rows[tuple(sorted(poly))].append(i)
    segments=[]
    normals=defaultdict(list)
    for pair in rows.values():
        if len(pair)!=2:continue
        j=next((i for i in pair if s.surfaces[i][3]==front and
                s.surfaces[i][2][0][2]==s.surfaces[i][2][1][2]==hi),None)
        if j is None:continue
        a,b=(p[:2] for p in s.surfaces[j][2][:2])
        dx,dy=b[0]-a[0],b[1]-a[1]
        size=hypot(dx,dy)
        n=dy/size,-dx/size
        for v in (a,b):normals[v].append(n)
        segments.append((j,pair[0] if j==pair[1] else pair[1],a,b))
    def mitre(pt):
        ns=normals[pt]
        x,y=map(sum,zip(*ns))
        f=width*.5/(x*ns[0][0]+y*ns[0][1])
        return tuple((round(pt[0]+d*x*f,4),round(pt[1]+d*y*f,4)) for d in (1,-1))
    corners={a:mitre(a) for a in normals}
    def pane(a,b):
        return ((*a,hi),(*b,hi),(*b,lo),(*a,lo))
    for i,j,a,b in segments:
        outside,inside=corners[a]
        far,near=corners[b]
        for index,poly,m in ((i,pane(outside,far),front),(j,pane(near,inside),back)):
            s.surfaces[index]=(g,s.surfaces[index][1],poly,m)
        if len(normals[a])==1:s.facet(pane(inside,outside),'wr_zinc')
        if len(normals[b])==1:s.facet(pane(far,near),'wr_zinc')
        if upper:s.facet([(*v,hi) for v in (inside,near,far,outside)],'wr_zinc')
        if lower and lo>0:s.facet([(*v,lo) for v in (outside,far,near,inside)],'iron')


def _finish(o,face,m):
    o.mats=list(o.mats)
    o.mats[face]=mat(m)
    o.full=True


def _seat_panels(s):
    # These exhibit boards were either standing several HU off the backing
    # or, at the two side openings, overhanging a clear opening by 67 HU.
    if 2 in s.ch.sectors and 'mus' in s.cores:
        x,y,w,d=s.cores['mus']
        for o in s.boxes:
            if o.group!='mus' or not getattr(o,'legacy',False):continue
            l,b,z,r,t,h=o.b
            if 'xdu/gym' in o.mats and r-l==352 and z==53:
                mid=x-315 if r<x else x+315
                o.b=(mid-176,y-33,z,mid+176,t,h)
                o.full=True
            if r-l==232 and any(m.startswith('xdu/exh') for m in o.mats):
                if z==6 and b==y-456:l,r=l+26,r+26
                if t==y-55:t=y-50
                if b in (y-459,y-456):b=y-464
                o.b=(l,b,z,r,t,h)
                o.full=True
    if 6 in s.ch.sectors:
        for o in s.boxes:
            if o.group!='act' or 'xdu/ws_stage' not in o.mats:continue
            l,b,z,r,t,h=o.b
            o.b=(l,t-8,z,r,t,h)
            o.mats=[mat('iron')]*6
            _finish(o,2,'ws_stage')
            o.structural=True


def _upper(s,g,parts):
    """Short teaching floors use a 156 HU pitch, D has a separate 208 HU pitch.

    Only split original continuous window walls along their floor joint.
    Cutting vertically changes neither their plan nor the covered volume.
    """
    for o in parts:
        l,b,z,r,t,h=o.b
        if not getattr(o,'legacy',False) or o.mode!='tile':continue
        if h-z<10 or min(r-l,t-b)>35 or max(r-l,t-b)<45:continue
        faces=[i for i,m in enumerate(o.mats[:4]) if m=='xdu/inside' or m.startswith('xdu/inside__')]
        if not faces:continue
        if g not in _SHORT:continue
        if h<=194:
            if z<=6 and h>=110:
                for i in faces:_finish(o,i,'wc_lime6')
            continue
        if z<154 or not collision_brush(o):continue
        # Stand-alone walls, window spandrels and stair returns all share
        # the same phase. A spandrel sometimes begins 27 HU below the deck.
        if h-z<=164:
            floor=max(f for f in _FLOORS if f<=min(z+27,h-8))
            if floor+154<h and h-z<70:continue
            for i in faces:_finish(o,i,'wc_lime'+str(floor))
            continue
        if z!=310 or 'xdu/inside__full' not in o.mats:continue
        seams=[v for v in _FLOORS if z<=v<h-8]+[h]
        original=tuple(o.mats)
        for i,(base,top) in enumerate(zip(seams,seams[1:])):
            q=copy(o) if i else o
            q.b=(l,b,base,r,t,top)
            q.mats=list(original)
            for j in faces:_finish(q,j,'wc_lime'+str(base))
            if i:s.boxes.append(q)


def _intersects(a,b):
    return (a[0]<b[3] and a[3]>b[0] and a[1]<b[4] and a[4]>b[1]
            and a[2]<b[5] and a[5]>b[2])


class _Frames:
    """Small closed profiles on the exposed faces, with an overlap check."""
    def __init__(self,s):
        self.s=s
        self.grid=defaultdict(list)
        self.count=0
        for o in s.boxes:
            if o.b[2]>=1150 or o.b[5]<=0:continue
            if max(o.b[3]-o.b[0],o.b[4]-o.b[1])>12500:continue
            self.index(o.b)
        # The two nailed boards in the pool hall sit proud of the glazing.
        # They are models, so a brush-only overlap check would miss them.
        for p in s.props:
            if p.get('_group')=='swim' and p['kind']=='board':
                x,y,z=p['origin']
                self.index((floor(x-80),floor(y-8),floor(z-24),
                            ceil(x+80),ceil(y+8),ceil(z+38)))

    def cells(self,b):
        for x in range(b[0]//256,(b[3]-1)//256+1):
            for y in range(b[1]//256,(b[4]-1)//256+1):
                yield x,y

    def index(self,b):
        for cell in self.cells(b):self.grid[cell].append(b)

    def trim(self,b,m,top='iron',*,support=False):
        if min(b[j+3]-b[j] for j in range(3))<1:return False
        if any(_intersects(b,r) for cell in self.cells(b) for r in self.grid[cell]):return False
        q=self.s.box(*b,m,sides={5:top if m!=top else 'silver'},structural=support)
        q.full=True
        if not support:q.visual_only=True
        self.index(b)
        self.count+=1
        return True

    def portal(self,span,floor,matl,*,width=6,depth=3,side=0,step=0):
        """Two cheeks, two wear plates and a head fitted *outside* the void.
        The width of the walkable door is unchanged on both sides.
        """
        l,b,z,r,t,h=span
        vertical=t-b>r-l
        if vertical:l,b,r,t=b,l,t,r
        def bounds(a,v,k,A,V,K):
            return (v,a,k,V,A,K) if vertical else (a,v,k,A,V,K)
        for sign in ((side,) if side else (-1,1)):
            p,P=(b-depth,b) if sign<0 else (t,t+depth)
            for a in (l-width,r):
                self.trim(bounds(a,p,floor+step,a+width,P,z),matl)
                if step:self.trim(bounds(a,p,floor,a+width,P,floor+step),'wr_skirt','wr_zinc')
            self.trim(bounds(l-width,p,z,r+width,P,min(z+width,h)),matl,'wr_zinc')

    def band(self,o,face,start,end,z,h,depth,material,*,top='iron'):
        """Trim measured along an absolute wall coordinate, plus its return."""
        wall=o.b[face//2+(face%2)*3]
        a,A=(wall,wall+depth) if face%2 else (wall-depth,wall)
        q=(a,start,z,A,end,h) if face<2 else (start,a,z,end,A,h)
        return self.trim(q,material,top)


def _joinery(s,g,parts,f):
    """Identify door heads by section and material, never by size alone."""
    for o in parts:
        l,b,z,r,t,h=o.b
        if z>160 or h<100:continue
        d,w=sorted((r-l,t-b))
        if g=='lib' and set(o.mats)=={'xdu/iron'}:
            if (z,h,w) in ((112,138,100),(116,138,208),(115,138,182)):
                if w==100:l,r=l+2,r-2
                if w==208:l,r=l+34,r-34
                if w==182:b,t=b+29,t-29
                o.b=(l,b,z,r,t,h)
                o.structural=True
        if g=='hall' and (z,h,w) in ((132,184,208),(130,184,182)) and d==20:
            if w==208:l,r=l+3,r-3
            else:b,t=b+1,t-1
            o.b=(l,b,z,r,t,h)
        if (g=='act' and (z,h,w,d)==(119,138,236,22)) or (
                g=='hall' and (z,h,w,d)==(123,184,100,14)):
            o.structural=True
            if g=='hall':o.b=(l+2,b,z,r-2,t,h)
        if not collision_brush(o):continue
        if (z,h) in ((112,138),(123,184)) and d==14 and 76<=w<=100 and 'xdu/iron' in o.mats:
            _finish(o,4,'wr_oak')
            f.portal(o.b,6,'wr_oak',width=6,step=12)
        elif ((z,h) in ((115,138),(116,138),(130,184),(132,184),(132,160))
              and 18<=d<=24 and 120<=w<=212 and 'xdu/iron' in o.mats):
            _finish(o,4,'wr_zinc')
            f.portal(o.b,17 if g=='swim' else 6,'wr_zinc',width=7,depth=4)
        elif g=='e' and z in (134,139) and h==212 and 'xdu/iron' in o.mats:
            f.portal(o.b,6,'wr_zinc',width=5,depth=3)
        elif g=='xy1' and z in (134,137,142) and h==184 and 140<=w<=176 and d<=19:
            f.portal(o.b,6,'wr_zinc',width=6)
        elif g=='act' and z in (119,126,134) and h in (138,303,321) and w>=150:
            _finish(o,4,'wr_oak')
            f.portal(o.b,6,'wr_oak',width=10,depth=5,step=22)


def _bays(s,g,parts,f):
    x,y,w,d=s.cores[g]
    for o in parts:
        l,b,z,r,t,h=o.b
        if (z,h) in ((6,138),(6,184)) and t-b==14 and b in (y-110,y+96):
            if not any(m in ('xdu/inside','xdu/wc_lime6') for m in o.mats):continue
            face=3 if b<y else 2
            f.band(o,face,l+6,r-6,6,15,3,'wr_skirt',top='wr_zinc')
            band=73 if g in _SHORT else 80
            f.band(o,face,l+6,r-6,band,band+4,2,'wr_oak')
        if (z,h) in ((128,138),(160,184)) and r-l==240 and t-b==20:
            # A metal soffit now occupies the full thickness of the lintel.
            o.structural=True
            _finish(o,4,'wr_zinc')
        if not any(m.startswith('xdu/scare_casement_') for m in o.mats):continue
        # Leave a clear view between the two existing physical mullions.
        # The end returns project into the room, not across the open window.
        if r-l==240:
            v=t if b<y else b-4
            if z==55:
                for a in (l-6,r):
                    f.trim((a,v,z+1,a+6,v+4,h),'wr_zinc')
            f.trim((l-6,v,h,r+6,v+4,h+5),'wr_zinc')
        if t-b==240:
            u=r if l<x else l-4
            f.trim((u,b-6,h,u+4,t+6,h+5),'wr_zinc')
    if g=='lib':
        # The circular reading vestibule has tall, bare glazing facing the
        # two exterior approaches. The book-return side remains unobstructed.
        for o in parts:
            l,b,z,r,t,h=o.b
            if (z,h,t-b)==(0,169,34) and 'xdu/ed_front' in o.mats:
                side=2 if b<y else 3
                f.band(o,side,l,r,5,21,8,'wr_skirt',top='wr_zinc')
                for u in range(l+31,r-8,98):
                    f.band(o,side,u-4,u+4,21,158,6,'wr_zinc')
                f.band(o,side,l,r,158,168,8,'wr_zinc')


def _pool(parts,f):
    # Tile bulkheads stop below the fake ceiling over both changing areas.
    # The two rows do not line up: build bearings from the cut geometry.
    for o in parts:
        l,b,z,r,t,h=o.b
        if not collision_brush(o):continue
        if (z,h) in ((4,187),(5,191),(5,179)) and set(o.mats)=={'xdu/tile'}:
            if h==187:h=190
            if h==191:h=190
            if z==4:z=5
            o.b=(l,b,z,r,t,h)
            o.mats=[mat('wr_wet')]*4+[mat('wr_skirt'),mat('wr_zinc')]
            o.structural=True
            if t-b==14:
                for face in (2,3):
                    f.band(o,face,l,r,5,15,3,'wr_skirt',top='silver')
                    for a in (l,r-5):
                        f.band(o,face,a,a+5,15,185,3,'wr_zinc')
            elif t-b==169:
                for face in (0,1):
                    # The other end bears directly against the locker run.
                    a=t-5 if b<f.s.cores['swim'][1] else b
                    f.band(o,face,a,a+5,5,h,3,'wr_zinc')
        elif z==0 and h==184 and set(o.mats) in ({'xdu/windows'},{'xdu/glazing'}):
            along_x=t-b==22
            o.structural=True
            a,A=(l,r) if along_x else (b,t)
            for i in range(4):
                _finish(o,i,'wr_pool' if ((i>=2)==along_x) else 'wr_zinc')
            for side in ((2,3) if along_x else (0,1)):
                # The corner returns and canopies interrupt some of these
                # bands. Never run through a stair stringer or a locker.
                f.band(o,side,a+16,A-16,55,61,5,'wr_zinc',top='silver')
                f.band(o,side,a+16,A-16,131,135,3,'wr_zinc')
                for u in range((a+265)//256*256,A-7,256):
                    f.band(o,side,u-3,u+3,61,131,4,'wr_zinc')
        elif z==17 and h==249 and r-l==312 and t-b in (10,18):
            o.structural=True
            for face in (0,1):_finish(o,face,'wr_zinc')
            _finish(o,5,'wr_zinc')
        elif z==0 and h==164 and min(r-l,t-b)==24 and 'xdu/so_foyer' in o.mats:
            for face in ((2,3) if r-l==24 else (0,1)):_finish(o,face,'wr_zinc')


def _annex(s,parts,f):
    x,y,w,d=s.cores['mus']
    # The three openings through the gallery have no separate lintel
    # brushes. Their head is the common wall over the centre of the hall.
    for o in parts:
        l,b,z,r,t,h=o.b
        if not collision_brush(o):continue
        if z==6 and h==152 and t-b==17:
            o.structural=True
            for i in (0,1):_finish(o,i,'wr_oak')
            for i in (2,3):f.band(o,i,l+7,r-7,6,19,3,'wr_skirt',top='wr_oak')
        if z==152 and h==410 and t-b==17:
            _finish(o,4,'wr_oak')
            for a,A in ((-695,-524),(-106,106),(524,695)):
                f.portal((x+a,b,152,x+A,t,176),6,'wr_oak',width=7,step=17)
        if (z,h)==(6,149) and 'xdu/glazing' in o.mats:
            along_x=t-b==16
            a,A=(l,r) if along_x else (b,t)
            # Inside paint uses negative world Z. Fitting it to a single
            # full-width panel had distorted all the surface grain.
            o.mode='tile'
            for i,m in enumerate(o.mats[:4]):
                if m=='xdu/inside':_finish(o,i,'wc_lime6')
                elif (i>=2)!=along_x:_finish(o,i,'wr_zinc')
                else:
                    f.band(o,i,a+7,A-7,6,23,5,'wr_skirt',top='silver')
                    for u in range(a+96,A-14,160):
                        f.band(o,i,u-3,u+3,23,148,4,'wr_zinc')
        if h>=410 and 'xdu/inside' in o.mats and max(r-l,t-b)>900:
            # Tall fluted walls have no second ground-floor skirting.
            for i,m in enumerate(o.mats[:4]):
                if m=='xdu/inside':_finish(o,i,'inside__full')
        if (z,h)==(149,180) and r-l==2260:
            f.portal((x-136,b,149,x+136,t,h),6,'wr_zinc',width=8,step=19)
        if (z,h)==(149,188) and t-b==928:
            f.portal((l,y-187,149,r,y-56,h),8,'wr_zinc',width=7)
        if z==0 and h==148 and r-l==21:
            for i in (2,3):_finish(o,i,'wr_zinc')
            for u in range(b+102,t-15,176):
                # The coloured east glazing has its own 1-HU painted panel.
                # Frame over its front face instead of behind that panel.
                f.trim((r+1,u-3,11,r+6,u+3,144),'wr_zinc')
        if 'xdu/gym' in o.mats or (z==6 and r-l==232 and any(m.startswith('xdu/exh') for m in o.mats)):
            face=2 if o.mats[2].startswith('xdu/exh') else 3
            for a in (l,r-4):f.band(o,face,a,a+4,z,h,2,'wr_oak')
            for u in (z,h-4):f.band(o,face,l+4,r-4,u,u+4,2,'wr_oak')


def _arena(s,parts,f):
    x,y,w,d=s.cores['sport']
    # Close the open 13 HU strip above the external east-door eyebrow.
    f.trim((x+1945,y-112,156,x+1967,y+112,169),'so_foyer',support=True)
    for o in parts:
        l,b,z,r,t,h=o.b
        if 'xdu/side_sport' in o.mats or 'xdu/name_sport' in o.mats:
            # Keep the returns of the metal sign visible from the stairs.
            o.full=True
        elif z==0 and h==184 and (r-l,t-b)==(20,630) and 'xdu/brick' in o.mats:
            # The 28-HU stone corner posts already occupy these nine HU.
            # Butt the brick into the jamb instead of painting both skins.
            if b==y-720:o.b=(l,b+9,z,r,t,h)
            elif t==y+720:o.b=(l,b,z,r,t-9,h)
        elif z==0 and h==184 and r-l>600 and 'xdu/windows' in o.mats:
            front=2 if b<y else 3
            for i in (0,1):_finish(o,i,'wr_zinc')
            f.band(o,front,l+12,r-12,6,28,5,'wr_skirt',top='silver')
            for u in range(l+85,r-28,135):
                f.band(o,front,u-4,u+4,28,176,6,'wr_zinc')
        elif z==5 and h==153 and r-l==8 and 'xdu/so_foyer' in o.mats:
            # The short display bays have only one exposed face. Show
            # the thickness of their metal ends at the two egress doors.
            for i in (2,3):_finish(o,i,'wr_zinc')
        elif z==0 and h==169 and r-l==23:
            for i in (2,3):_finish(o,i,'wr_zinc')
            for v in range(b+42,t-25,90):
                f.band(o,1,v-3,v+3,5,148,5,'wr_zinc')


def _auditorium(parts,f):
    for o in parts:
        l,b,z,r,t,h=o.b
        if not collision_brush(o):continue
        if 'xdu/inside' in o.mats and h-z>245:
            # The double-height auditorium does not have a second row of
            # ground-level skirting at the top of its stage.
            for i,m in enumerate(o.mats[:4]):
                if m=='xdu/inside':_finish(o,i,'inside__full')
        if 'xdu/ws_stage' in o.mats:
            for a in (l-9,r):f.trim((a,b-4,z,a+9,t,h),'wr_oak')
            f.trim((l-9,b-7,h,r+9,t,h+9),'wr_oak')
            f.trim((l-9,b-4,z-6,r+9,t,z),'wr_oak')
        if 'xdu/ws_eastglass' not in o.mats or min(r-l,t-b)>5 or z<20:continue
        for i,m in enumerate(o.mats[:4]):
            if m!='xdu/ws_eastglass':continue
            a,A=(b,t) if i<2 else (l,r)
            o.full=True
            f.band(o,i,a,A,z,z+6,9,'wr_skirt',top='silver')
            f.band(o,i,a,A,h-5,h,6,'wr_zinc')
            for u in (a,(a+A)//2-2,A-5):
                f.band(o,i,u,u+5,z+6,h-5,4,'wr_zinc')


def _stands(parts,f):
    for o in parts:
        l,b,z,r,t,h=o.b
        if (o.group=='north_field' and getattr(o,'pave',False) and
                (r-l,t-b,z,h)==(70,738,0,192) and b+f.s.campus_origin[1]==43160):
            # The path behind the south end of the main stand brushes its
            # concrete return by up to 4 HU. Keep the full seating deck and
            # handrail, but recess the footing at that one exposed corner.
            o.b=(l,b+20,z,r,t,h)
            f.s.pave(l+12,b,0,r,b+20,192,'stone')
            f.s.pave(l,b,124,l+12,b+20,192,'stone',sides={4:'wr_skirt'})
            continue
        if z==0 and r-l==96 and t-b in (19,28) and 'xdu/ws_gold' in o.mats:
            # Bearing and drip on the two stepped end cheeks of the grandstand.
            for i in (2,3):
                f.band(o,i,l,r,h-10,h-4,4,'wr_zinc')
                f.band(o,i,l,r,h-4,h,6,'wr_skirt',top='silver')
            _finish(o,5,'wr_zinc')
        if z==0 and h==276 and 'xdu/ws_poolhouse' in o.mats:
            for i in (2,3):
                f.band(o,i,l+15,r-15,3,21,4,'wr_skirt',top='wr_zinc')
                for u in range(l+74,r-17,162):
                    f.band(o,i,u-4,u+4,21,137,5,'wr_zinc')
        if z==145 and h==306 and r-l==336 and 'xdu/ws_eastglass' in o.mats:
            for i in (2,3):
                for u in range(l+42,r-22,84):
                    f.band(o,i,u-4,u+4,150,300,6,'wr_zinc')
                f.band(o,i,l+12,r-12,300,306,6,'wr_skirt')


def install(s):
    groups=[g for k in s.ch.sectors for g in _GROUPS.get(k,())]
    if not groups or getattr(s,'wall_reveals_fixed',False):return
    old=s.group,s.tier
    try:
        s.tier=0
        _seat_panels(s)
        frames=_Frames(s)
        for g in groups:
            parts=[o for o in s.boxes if o.group==g and not o.owner and not hasattr(o,'quad')]
            if not parts:continue
            s.group=g
            _upper(s,g,parts)
            _joinery(s,g,parts,frames)
            if g in _SHORT or g in ('d','hall'):_bays(s,g,parts,frames)
            if g=='sport':
                from .south_venues import ARENA_SOFFIT
                _curtain(s,g,0,ARENA_SOFFIT,'so_foyer','so_foyer',17,upper=False)
                _arena(s,parts,frames)
            if g=='mus':_annex(s,parts,frames)
            if g=='swim':_pool(parts,frames)
            if g=='hall':
                _curtain(s,g,0,173,'so_blueglass','so_foyer',17,upper=False)
                for lo,hi,m in ((173,200,'nic_bronze'),(200,237,'so_blueglass'),
                                (237,241,'silver'),(359,384,'so_blueglass'),
                                (384,409,'nic_bronze')):
                    _curtain(s,g,lo,hi,m,m,14,lower=lo in (173,359),upper=hi in (241,409))
            if g=='act':_auditorium(parts,frames)
            if g in ('north_field','twin_pools'):_stands(parts,frames)
        s.wall_reveals_fixed=True
    finally:
        s.group,s.tier=old
