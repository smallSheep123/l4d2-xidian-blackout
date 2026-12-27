"""Fit operable, human-scale entrances into the measured campus wall openings.

Leaf models are references to the player's installed game. Jambs, transoms
and screens come from this project. Nothing is attached to a checkpoint or
requires a mission trigger. Open passageways and colonnades stay open.
"""
from dataclasses import dataclass
from math import ceil,floor
import numpy as np
from source import HIDE, SKY, vec, collision_brush
from . import interior_doors


@dataclass(frozen=True)
class Leaf:
    path:str
    width:int     # hinge spacing per leaf, along the local +Y model axis
    height:int    # clear height required over the finished floor
    pivot:float   # some room doors are modelled from their centre
    style:str
    @property
    def model(self):return 'models/props_'+self.path+'.mdl'


# The 56-wide prefabs with a central hinge datum have another 2 HU of
# hinge backing. Keep the backing inside the rebate, not inside the wall.
WOOD=Leaf('doors/doormain01',56,105,52.65,'oak')
METAL=Leaf('doors/doormainmetal01',56,108,53.6,'service')
VISION=Leaf('doors/doormainmetalwindowsmall01',48,105,52.45,'vision')
SLIM=Leaf('doors/doormainmetalsmall01',48,105,52.45,'service')
GLASS=Leaf('doors/doorglassmain01',56,109,54.7,'glass')
NARROW=Leaf('doors/doorglassmain01_small',48,105,52.55,'glass')
OAK112=Leaf('downtown/door_interior_112_01',56,112,.25,'oak')
FIRE112=Leaf('downtown/metal_door_112',56,112,.36,'service')
WARD=Leaf('doors/doormainmetalwindow01',56,110,54.55,'vision')
TYPES={f.model:f for f in (WOOD,METAL,VISION,SLIM,GLASS,NARROW,OAK112,FIRE112,WARD)}


def sites(s):
    for r in interior_doors._openings(s):
        k,x,y,along_y,face,width,wall,z,top,entry=r
        # The long spine of both commercial halls is an open arcade.
        # There are shop doors on the sides, no gate across the street.
        if k in ('zc','dc') and not along_y and width>=200:
            continue
        if k=='lv_9' and y==-2837:
            # The west bank line runs directly across this blind return.
            continue
        if k=='sport' and along_y:top=min(top,106)
        role='public' if entry else 'room'
        if k in ('zc','dc'):role='shop'
        if k in ('mus','act','sport','swim','zcant','hc','dxc') and width>=160:role='public'
        yield k,x,y,along_y,face,width,wall,z,top,role
    def at(group,x,y,axis,width,depth,z,h,side=1,role='public'):
        return group,x,y,axis=='y',side,width,depth,z,z+h,role
    if s.chapter==1:
        for floor in (180,310):
            yield at('admin',-648,541.5,'x',144,15,floor,99,-1,'salon')
        for x in (-845,-493):
            yield at('admin',x,-956,'x',92,12,310,106,-1,'office')
    if s.chapter==2:
        yield at('swim',2690,-2690,'x',214,16,-175,121,1,'plant')
        yield at('swim',3077,-4582,'x',238,16,-175,121,-1,'plant')
        yield at('mus',3248,-576,'y',132,18,7,97,-1)
        yield at('mus',2688,-1465.5,'y',131,20,8,137)
    if s.chapter==3:
        for x in (-5625,-6585):
            yield at('hall',x,6455,'x',112,14,6,117,1,'auditorium')
        for x in (-3848,-6944):
            yield at('hall',x,7128,'x',180,16,192,154)
    if s.chapter==9:
        for x,y in [(-4609.5,-1659.5),(-3374.5,-1396.5),(-367.5,-1599.5)]:
            yield at('e',x,y,'x',137,17,6,128,1,'office')
    if s.chapter==10:
        yield at('xy1',-2347,956.5,'x',176,19,6,118,-1)
        for x in (-2193.5,-1682.5):
            yield at('xy1',x,1278,'x',103,16,6,120,1,'office')
    if s.chapter==12:
        yield at('zcant',-3954,-149.5,'y',117,16,6,130,-1,'service')
    if s.chapter==13:
        for group,x,y in [('dc',1999,4730),('dc',2521,4730),('zc',-1465,4622),
                          ('dc',2759,230),('dc',2521,4098),('dc',2759,4098),
                          ('zc',-1703,218),('zc',-1465,218),
                          ('zc',-1703,3982),('zc',-1465,3982)]:
            yield at(group,x,y,'y',162,14,6,120,1,'shop')
    if s.chapter==14:
        yield at('hc',632,2600,'x',180,16,6,124)
        yield at('ht',3925.5,-1904,'x',121,14,934,114,-1,'suite')
        for x,side in [(4092,1),(3760,-1)]:
            yield at('ht',x,-2051,'y',72,12,934,108,side,'bedroom')
        yield at('ht',4658,-1345,'x',150,20,6,118,1)
        from .ht_passage import PORTALS
        for x,y,axis,width,depth in PORTALS:
            yield at('ht',x,y,axis,width,depth,6,118,-1)
    if s.chapter==15:
        yield at('north_field',-3327,3033,'y',98,18,6,96,1,'track')

    # The old ground-floor plans often have a second entrance with no
    # lintel at the far end of the room divider. Fit only that specific
    # wall pattern. A free corridor between two rooms is not an entrance.
    for key,(x,y,w,d) in s.cores.items():
        if key not in ('a','b','c','f','g','admin','lib','community','zy','dx','ht','hospital'):continue
        for side in (-1,1):
            for direction in (-1,1):
                end=y+direction*(d//2-135)
                X=x+side*138
                if key=='admin' and side==1 and direction==-1 and s.chapter!=1:continue
                if not any(o.group==key and o.b[0]==X-8 and o.b[3]==X+8
                           and o.b[2]<=7 and o.b[5]==138 and o.b[4 if direction>0 else 1]==end
                           for o in s.boxes):continue
                yield at(key,X,end+direction*62.5,'y',125,16,6,132,side,'return')


def course_rows(s):
    p=np.asarray(s.course,dtype=float)
    ticks=np.r_[0,np.cumsum(np.maximum(1,np.ceil(abs(np.diff(p,axis=0)).max(axis=1)/3)).astype(int))]
    return np.column_stack([np.interp(np.arange(ticks[-1]+1),ticks,v) for v in p.T])


def blockers(s):
    for o in s.boxes:
        if o.group=='interior_doors' or SKY in o.mats or 'tools/toolstrigger' in o.mats:continue
        if not collision_brush(o) and all(m==HIDE for m in o.mats):continue
        yield o.b
    for p in s.props:
        x,y,z=p['origin']
        if p['kind'] in ('papers','rubble','litter','blood','trash'):continue
        a=24 if p['kind'] in ('chair','cabinet','locker','bin','bed','pallet') else 12
        yield x-a,y-a,z-1,x+a,y+a,z+56
    for g,t,p,m in s.surfaces:
        if g in ('streets','site','garden_edge') or max(v[2] for v in p)-min(v[2] for v in p)<1:continue
        yield (*map(min,zip(*p)),*map(max,zip(*p)))
    for p in [t['pos'] for t in s.tasks]+[s.course[0],s.course[-1]]:
        x,y,z=p[:3]
        yield x-18,y-18,z+1,x+18,y+18,z+73


def overlap(a,x,y,z,X,Y,Z):
    return ((a[:,0]<X-.02)&(a[:,3]>x+.02)&(a[:,1]<Y-.02)&(a[:,4]>y+.02)
            &(a[:,2]<Z-.02)&(a[:,5]>z+.02))

class Site:
    def __init__(self,row,idx,s,boxes,course):
        (k,x,y,vertical,face,w,depth,z,top,role)=row
        self.id=f'xd_hinge_{s.chapter}_{idx:02d}'
        self.key,self.role=k,role
        self.s,self.span,self.vertical,self.depth=s,w,vertical,depth
        self.x,self.y,self.z,self.face,self.top=x,y,z,face,top
        self.old=(k,x,y,z)
        self.u,self.v=(y,x) if vertical else (x,y)
        radius=max(120,w/2+64)
        obs=boxes[overlap(boxes,x-radius,y-radius,z-2,x+radius,y+radius,top)]
        if vertical:obs=obs[:,[1,0,2,4,3,5]]
        self.near=obs-np.asarray([self.u,self.v,0.]*2)
        p=course[(abs(course[:,0]-x)<radius)&(abs(course[:,1]-y)<radius)&
                 (course[:,2]<top)&(course[:,2]+75>z)]
        if vertical:p=p[:,[1,0,2]]
        self.path=p-np.asarray([self.u,self.v,0.])
        self.cross=self.path[(abs(self.path[:,0])<w/2+15)&(abs(self.path[:,1])<max(24,depth*.5+16))]
        self.walk=bool(len(self.cross))
        self.reason='occupied'
        self.parts=[]
        self.leaves=[]

    def point(self,u,v,z):
        U=self.u+u;V=self.v+v
        return (V,U,z) if self.vertical else (U,V,z)

    def space(self,mid):
        r=self.near
        # A real jamb or a projecting tile strip may be narrower than
        # the lintel. Project the existing case all the way down to the sill.
        w=self.span/2
        a=-w;b=w;z=self.z;h=self.top
        cut=r[overlap(r,-w,mid-3,z+5,w,mid+3,z+86)]
        if len(cut):
            if np.any((cut[:,0]<0)&(cut[:,3]>0)):return
            for l,_,_,R,_,_ in cut:
                if l>=0:b=min(b,l)
                elif R<=0:a=max(a,R)
        if b-a<46:return
        cross=r[overlap(r,a,mid-3,z-1,b,mid+3,h)]
        for l,v,k,L,V,H in cross:
            if k<=z+5 and H<=z+6:z=max(z,H)
            elif k>=z+76:h=min(h,k)
            elif k<h and H>z+6:return
        if h-z<90 or z>self.z+6:return
        return ceil(a+self.u-.01)-self.u,floor(b+self.u+.01)-self.u,ceil(z-.01),floor(h+.01)

    def variants(self,w,h):
        k,role=self.key,self.role
        if role=='bedroom':
            return (WOOD,SLIM)
        if role in ('service','plant'):return (FIRE112,METAL,VISION)
        if role=='suite':return (OAK112,WOOD)
        if role=='auditorium':return (OAK112,WOOD,NARROW)
        if role=='shop':
            if self.vertical and self.span==162:
                return (METAL,VISION,GLASS) if k=='zc' else (WARD,VISION,GLASS)
            return (GLASS,NARROW)
        if role=='public':
            if k=='act' and not self.walk:return (OAK112,GLASS,NARROW)
            if k=='d' and self.span in (130,144):
                return (OAK112,WOOD) if self.span==130 else (WARD,VISION,GLASS)
            if k in ('g','f','lib','b','zcant','zy','dx') and self.z>=154:
                return (WARD,VISION,GLASS) if k not in ('b','lib') else (OAK112,WOOD,GLASS)
            if k=='swim' and self.z==17:return (WARD,GLASS,NARROW)
            if k in ('community','admin') and not self.walk:return (WOOD,GLASS)
            if k=='mus' and self.span<=132:return (FIRE112,GLASS,NARROW)
            if k=='hospital':return (WARD,GLASS,NARROW)
            if k in ('ht','zy','dx','lv_23'):return (WARD,GLASS,VISION)
            return (GLASS,NARROW)
        if k in ('a','b','c','d','e','f','g','xy1','xy2','lib'):
            return (OAK112,VISION,WOOD)
        if k=='hospital':return (WARD,VISION,SLIM)
        if k in ('admin','community','ht','dx','zy'):return (WOOD,OAK112,SLIM)
        return (OAK112,WOOD,VISION)

    def swing(self,hinge,j,mid,z,leaf,direction):
        # In this local frame a closed leaf points -j along the wall,
        # an open one points to 'direction' across it. Intersect the
        # swept quadrant, not the diagonal bounding square.
        q=self.near
        dx=np.minimum((q[:,0]-hinge)*-j,(q[:,3]-hinge)*-j)
        e=np.maximum((q[:,0]-hinge)*-j,(q[:,3]-hinge)*-j)
        dy=np.minimum((q[:,1]-mid)*direction,(q[:,4]-mid)*direction)
        f=np.maximum((q[:,1]-mid)*direction,(q[:,4]-mid)*direction)
        touching=(q[:,5]>z+.47)&(q[:,2]<z+leaf.height-.1)
        if not touching.any():return True
        # The base of the slab is 2 HU thick. The knob only sweeps
        # the outer part of the arc, at wrist height.
        radius=np.maximum(dx,0.)**2+np.maximum(dy,0.)**2
        if np.any(touching&(e>-1.65)&(f>-1.65)&(radius<(leaf.width+.25)**2)):return False
        handle=(q[:,2]<z+61)&(q[:,5]>z+31.95)
        if np.any(handle&(e>-5.5)&(f>-5.5)&(radius<(leaf.width+1)**2)&
                  (e**2+f**2>(leaf.width-15)**2)):return False
        if len(self.path):
            u=abs(self.path[:,0]-hinge)
            v=(self.path[:,1]-mid)*direction
            if np.any((u<22)&(v>-18)&(v<leaf.width+18)):return False
        return True

    def centres(self,a,b,width,mid,margin=0):
        # Leave space for the player hull, weapons, and the bend on
        # either side. An asymmetric portal follows the actual approach.
        low=a+margin
        high=b-width-margin
        if len(self.cross):
            low=max(low,self.cross[:,0].max()+22-width)
            high=min(high,self.cross[:,0].min()-22)
        if self.role=='bedroom' and width==62:
            # Fix the hinge into the southern rebate. This leaves a
            # straight 52 HU band through both bedrooms and the foyer.
            low=max(low,-32)
            high=min(high,-32)
        if high<low:return
        centre=(a+b-width)/2
        preferred=(self.cross[:,0].min()+self.cross[:,0].max()-width)/2 if self.walk else centre
        pick=min(high,max(low,.62*centre+.38*preferred))
        seen=set()
        weights=[pick,centre,preferred,low,high,(low+high)*.5,(low+pick)*.5,(pick+high)*.5]
        # One 16 HU NAV square plus the 18 HU shoulder margin at BOTH
        # sides must fit wholly in the opening. Otherwise bots can see a
        # shut wall where players see a perfectly usable room door.
        if width<68:
            from navmesh import CELL,MARGIN
            bounds=next((f['bounds'] for f in self.s.upper if f['z']==self.z and
                         f['bounds'][0]<=self.x<=f['bounds'][2] and
                         f['bounds'][1]<=self.y<=f['bounds'][3]),self.s.bounds)
            zero=ceil(bounds[int(self.vertical)]+MARGIN)-self.u
            starts=range(ceil((low+MARGIN-zero)/CELL),floor((high+width-MARGIN-zero)/CELL))
            scores=[]
            for tile in starts:
                at=zero+tile*CELL
                lo=max(low,at+CELL+MARGIN-width)
                hi=min(high,at-MARGIN)
                for edge in (at+CELL/2-width/2,pick,centre,lo,hi):
                    edge=min(hi,max(lo,edge))
                    setback=min(edge-a,b-edge-width)
                    scores.append((abs(edge-pick)+.65*abs(edge+width/2-at-CELL/2)+
                                   5*max(0,2-setback),edge))
            weights=[p for _,p in sorted(scores)]
        for left in weights:
            at=round(left+self.u)-self.u
            if at in seen or at<low-.05 or at>high+.05:continue
            seen.add(at)
            yield at

    def fit(self):
        if self.key=='sport':
            # A stadium has paired banks of crowd exits. Keep all three
            # parallel walking lanes clear and park the wings in the side
            # pockets. On the long axis there is no turning traffic.
            a,b,z,h=self.space(0)
            half=80 if self.vertical else 66
            self.aperture=(a,b,0,z,h,-half,half,min(110,h-z-4))
            return 'slide'
        mids=[round(self.v)-self.v]
        if self.depth>=12:mids.extend((mids[0]-2,mids[0]+2))
        # The left bedroom has a bed end close to the knob sweep.
        # Hang it two units towards the hall inside the same 12-unit
        # reveal so both 707 bedrooms can use the full wooden leaf.
        if self.old==('ht',4092,-2051,934) and self.role=='bedroom':
            mids=[-2,0,2]
        for mid in mids:
            space=self.space(mid)
            if not space:continue
            a,b,z,h=space
            self.reason='swing'
            w=b-a
            pair=w>=101 and (self.role not in ('room','return','office') or w>=130)
            for leaf in self.variants(w,h-z):
                if leaf.height>h-z:continue
                count=2 if pair else 1
                gap=count*leaf.width+6
                for l in self.centres(a,b,gap,mid):
                    if self.role=='suite' and abs(l+gap/2)>1:continue
                    right=l+gap
                    if min(l-a,b-right)<2 and w-gap>6 and gap>=68:continue
                    wings=(-1,1) if pair else ((-1,) if self.role=='bedroom' else (self.face,-self.face))
                    chosen=[]
                    for j in wings:
                        hinge=l+3 if j<0 else right-3
                        # At the old complex's parcel stairs a 56-unit wing
                        # would leave an 8-unit gap against the stair return.
                        # Park both leaves inside the shop, checking the full
                        # sweep as usual. If obstructed, prefer a sliding door.
                        inward=self.old==('dc',2496,2672,6) and self.s.chapter==13
                        for direction in ((-1,) if inward else (self.face,-self.face)):
                            if self.swing(hinge,j,mid,z,leaf,direction):
                                chosen.append((hinge,j,direction))
                                break
                        if chosen and not pair:break
                    if len(chosen)!=count:continue
                    self.aperture=(a,b,mid,z,h,l,right,leaf.height)
                    self.leaf=leaf
                    self.leaves=chosen
                    return 'swing'
        # Low athletic change rooms, arrivals and bays with no room for a
        # turning arc use stationary sliding leaves, shoes and a top track.
        # The left bedroom has a bed end close to the knob sweep.
        # Hang it two units towards the hall inside the same 12-unit
        # reveal so both 707 bedrooms can use the full wooden leaf.
        if self.old==('ht',4092,-2051,934) and self.role=='bedroom':
            mids=[-2,0,2]
        for mid in mids:
            space=self.space(mid)
            if not space:continue
            a,b,z,h=space
            for gap in (116,106,96,84,72,64,56,126,140,154,168):
                if self.walk and b-a>=121 and gap<96:continue
                if b-a>=170 and gap>145:continue
                if b-a<96 and gap<54:continue
                if b-a-gap<10:continue
                for left in self.centres(a,b,gap,mid,4):
                    self.aperture=(a,b,mid,z,h,left,left+gap,min(108,h-z-4))
                    return 'slide'
        return ''


    def trim(self,l,b,z,r,t,h,material,face=None,solid=True):
        if r-l<.5 or h-z<.5:return
        sides={i:face for i in ((0,1) if self.vertical else (2,3))} if face else None
        o=self.s.box(*self.point(l,b,z),*self.point(r,t,h),material,
                     sides=sides,mode='fit',structural=solid)
        if not solid:
            o.full=o.visual_only=True
        o.portal=self.id
        self.parts.append(o)

    def frame(self,kind):
        # Existing silver channels line the 707 entrance from sill to
        # lintel. Preserve both finished faces and keep the full jamb width.
        if self.role=='suite':return
        a,b,m,z,h,l,r,H=self.aperture
        slide=kind=='slide'
        wood=(self.role in ('bedroom','suite','salon','auditorium') or
              (not slide and self.leaf.style=='oak'))
        trim='wr_oak' if wood else 'dw_bronze' if self.key in ('hall','act','mus','lib','admin') else 'dw_alu'
        # Uncut ceiling slots at the end of a corridor require a full-depth
        # masonry return, as opposed to a shop transom or a sliding head.
        top=z+H
        if self.role=='return' and h-top>10:
            self.trim(a,m-3,top+5,b,m+3,h,'wc_flat')
            h=top+5
        for L,R,j in ((a,l,-1),(r,b,1)):
            span=R-L
            if span<.5:continue
            if span<12:
                self.trim(L,m-3,z,R,m+3,h,trim)
                continue
            frost=(self.key in ('hospital','ht','zy','dx','swim') or self.role=='plant')
            wall='dw_privacy' if frost else ('dw_shop' if self.role=='shop' else 'dw_pane')
            if wood:wall='dw_timber'
            if not slide and self.role in ('service','plant'):wall='dw_vent'
            # Sidelights have a deep reveal, an interior stop and an opaque
            # bumper. Keep thin rays off both the casing and the leaf swing.
            self.trim(L,m-3,z,R,m+3,h,trim,wall)
            if span<19 or self.s.chapter in (9,14) and not slide:continue
            inner=R if j<0 else L
            u,U=sorted((inner,inner+j*3))
            for f in (-1,1):
                v,V=sorted((m+3*f,m+5*f))
                if overlap(self.near,u,v,z+.1,U,V,h-.1).any():continue
                self.trim(u,v,z,U,V,h,trim,solid=False)
                if not slide:continue
                # A recessed strip with a projecting D pull and its shoes.
                start,end=sorted((inner+5*j,inner+7*j))
                v,V=sorted((m+4*f,m+6*f))
                if overlap(self.near,start,v,z+33,end,V,z+66).any():continue
                self.trim(start,v,z+34,end,V,z+65,'silver',solid=False)
                for foot in (35,62):
                    v,V=sorted((m+3*f,m+4*f))
                    self.trim(start,v,z+foot,end,V,z+foot+2,'iron',solid=False)
        head=('dw_transom' if h-top>=10 else None)
        self.trim(l,m-3,top,r,m+3,h,trim,head)
        if slide and self.s.chapter not in (9,14):
            for f in (-1,1):
                v,V=sorted((m+3*f,m+6*f))
                if not overlap(self.near,l,v,top,r,V,top+3).any():
                    self.trim(l,v,top,r,V,top+3,trim,solid=False)

    def fixed(self):
        # An interior cannot open into a cordon or an unmeshed outlying
        # building. Complete these reveals with a flush security screen or
        # paired wired panes behind a steel bar. Do not leave an E prompt.
        a,b,z,h=self.space(0)
        self.aperture=(a,b,0,z,h,a,b,h-z)
        if self.key=='d':
            self.trim(a,-4,z+5,b,4,h,'dw_alu','shutters')
            self.trim(a,-5,z,b,5,z+5,'iron')
            self.trim(-8,4,z+12,8,7,z+19,'wr_zinc',solid=False)
        else:
            c=round((a+b)/2+self.u)-self.u
            for left,right in ((a,c),(c,b)):
                self.trim(left,-3,z,right,3,h,'dw_alu','dw_closed')
            self.trim(a,3,z+36,b,6,z+40,'iron',solid=False)
            self.trim(a,-6,z+36,b,-3,z+40,'iron',solid=False)

    def spawn(self):
        a,b,mid,z,h,l,r,H=self.aperture
        # The most-used approach stays fully open. Side entrances and
        # secondary shops are found ajar on just one leaf.
        protected=self.walk or self.role in ('suite','plant','service') or (
            self.role=='public' and self.span>170)
        for index,(hinge,j,direction) in enumerate(self.leaves):
            name=self.id+('a' if j<0 else 'b')
            yaw=(0 if j<0 else 180) if self.vertical else (270 if j<0 else 90)
            sign=1 if direction==(-j if self.vertical else j) else 2
            # Do not demand two presses for a landing. Rooms off the critical
            # path can have one shut leaf, or be found shut as in the game.
            opened=protected or (self.role=='bedroom' and self.face==-1)
            if self.role!='bedroom' and not opened:
                opened=(len(self.leaves)==2 and index==0 or
                        len(self.leaves)==1 and int(self.id[-2:])%3!=1)
            # First-floor through-rooms. Show the counter in the pharmacy
            # and the lectern in 111 from the approach, not a shut door.
            if (self.s.chapter,self.old) in ((11,('hospital',162,4942.5,6)),
                                            (10,('xy1',-2193.5,1278,6))):
                opened=True
            p=self.point(hinge,mid,z+self.leaf.pivot)
            shade={'glass':'206 219 214','vision':'188 207 197','oak':'214 201 177','service':'193 200 196'}
            if self.key in ('zy','dx','ht','lv_23'):shade.update(vision='159 183 170',oak='190 176 153')
            if self.key in ('zc','dc','hc','zcant','dxc'):shade.update(glass='195 204 197',service='147 161 158')
            if self.key=='d':shade.update(oak='185 167 143')
            skin=0
            if self.leaf==WOOD:
                skin={'admin':1,'community':2,'dx':1,'ht':3,'zy':0}.get(self.key,0)
            elif self.leaf==FIRE112 and self.role=='plant':skin=1
            self.s.ent('prop_door_rotating',*p,targetname=name,model=self.leaf.model,
                    angles=vec((0,yaw,0)),axis=vec(p)+', '+vec(p),distance=90,
                    spawnflags=8192,spawnpos=sign if opened else 0,opendir=sign,
                    speed=186,hardware=1,forceclosed=0,returndelay=-1,dmg=0,body=0,skin=skin,
                    disableshadows=1,rendercolor=shade[self.leaf.style])
            self.s.campus_doors.append((name,*p[:2],z,yaw,sign,self.leaf.width,
                                        H,self.leaf.style,opened))


def distant_details(s):
    """Omit secondary trim on blocks well outside the playable boundary.
    Opaque massing, balconies, continuous floor stripes, canopies and rooflines remain.
    Work in the local cut so the full survey and nearer chapters keep detail.
    """
    from shapely import box
    def redundant(o):
        if not str(o.group).startswith('lv_') or not getattr(o,'visual_only',False):return False
        l,b,z,r,t,h=o.b
        if h>936 or HIDE in o.mats or o.structural:return False
        if not (min(r-l,t-b,h-z)<=10 and max(r-l,t-b,h-z)<=960):return False
        if not o.mats[0].startswith(('xdu/iron','xdu/silver','xdu/stone','xdu/black','xdu/sage',
                                     'xdu/em_haitang','xdu/lv_stair','xdu/plaster','xdu/wr_')):return False
        return s.cordon_zone.distance(box(l,b,r,t))>660
    s.boxes[:]=[o for o in s.boxes if not redundant(o)]


def install(s):
    if hasattr(s,'campus_doors'):return
    if s.chapter==14:distant_details(s)
    old=s.group,s.tier
    legacy=[o for o in s.boxes if o.group=='interior_doors']
    panels={}
    cursor=0
    for row in getattr(s,'interior_doors',()):
        count=row[-1]
        panels[row[:4]]=legacy[cursor:cursor+count]
        cursor+=count
    assert cursor==len(legacy),(s.chapter,cursor,len(legacy))
    superseded=set()
    s.group,s.tier='door_joinery',0
    s.campus_doors=[]
    s.portal_results=[]
    try:
        bounds=np.asarray(list(blockers(s)),dtype=float)
        path=course_rows(s)
        for idx,row in enumerate(list(sites(s))):
            q=Site(row,idx,s,bounds,path)
            if (s.chapter,q.key,q.x,q.y) in ((9,'d',-4389,368),(5,'lv_12',-2152,651),
                                             (5,'lv_12',-2152,1499),(14,'lv_9',-5776,-1989)):
                assert not q.walk
                q.fixed()
                s.portal_results.append((q.id,q.old,q.role,'shutter',False,q.vertical,q.aperture))
                if q.old in panels:superseded.add(q.old)
                continue
            kind=q.fit()
            if not kind:
                assert q.key=='hospital' and any(o.group=='detour' and 'xdu/shutters' in o.mats and
                    o.b[0]<=q.x<=o.b[3] and o.b[1]<=q.y<=o.b[4] for o in s.boxes),row
                s.portal_results.append((q.id,q.old,q.role,'shutter',q.walk,q.vertical,()))
                continue
            q.frame(kind)
            if kind=='swing':q.spawn()
            s.portal_results.append((q.id,q.old,q.role,kind,q.walk,q.vertical,q.aperture))
            if q.old in panels:
                superseded.add(q.old)
        replaced={id(o) for k in superseded for o in panels[k]}
        s.boxes[:]=[o for o in s.boxes if id(o) not in replaced]
        for attr in ('door_approaches','interior_doors'):
            setattr(s,attr,[r for r in getattr(s,attr,()) if r[:4] not in superseded])
    finally:
        s.group,s.tier=old

def paints():
    """Original sidelight finishes with pressed edges and legible waist rails."""
    from materials import canvas,age
    from random import Random
    rng=Random(74225)
    def extrusion(d,box,dark,light):
        l,b,r,t=box
        d.rectangle(box,outline=dark,width=2)
        d.line([(l+2,t-2),(l+2,b+2),(r-2,b+2)],fill=light,width=2)
    for name,base in [('dw_bronze',(86,71,54)),('dw_alu',(78,86,87))]:
        im,d=canvas(base,128,256)
        for x in range(128):
            value=rng.uniform(-6,6)+max(0,18-abs(x-14)*2)-max(0,18-abs(x-99)*4)
            d.line((x,0,x,255),fill=tuple(int(k+value) for k in base))
        yield name,age(im,.75)
    im,d=canvas('#343839',256,64)
    for i in range(3):
        x=i*84+3
        d.rectangle((x,3,x+81,62),fill='#4c5959')
        for y in range(6,59,4):
            d.line((x+2,y,x+79,y),fill='#7a8481')
        extrusion(d,(x,0,x+81,63),'#22272a','#918a7d')
    yield 'dw_transom',age(im,.65)
    for key in ('privacy','shop','pane','timber','vent','closed'):
        timber=key=='timber'
        edge='#644634' if timber else '#636762'
        im,d=canvas(edge,128,512)
        extrusion(d,(0,0,127,511),'#1f2324','#a7a396')
        if timber:
            for x in range(5,124,2):
                d.line((x,5,x,506),fill=(rng.randrange(96,113),rng.randrange(66,77),49))
        for l,t,r,b in ((8,10,119,248),(8,273,119,476)):
            extrusion(d,(l,t,r,b),'#292d2c','#9f998f')
            extrusion(d,(l+3,t+4,r-3,b-4),'#161c1d','#50595a')
            if key=='vent' or timber and t>240:
                for y in range(t+9,b-7,11):
                    d.rectangle((l+6,y,r-6,y+7),fill='#57402f' if timber else '#434747')
                    d.line((l+7,y+2,r-7,y+2),fill='#856756' if timber else '#707972')
                continue
            for y in range(t+7,b-6):
                tone=round(45+34*(1-y/512)+9*np.sin(y/59))
                if key=='privacy':tone+=23
                d.line((l+6,y,r-6,y),fill=(tone-16,tone+2,tone+7))
            if key=='closed':
                for x in range(-256,130,20):
                    for line in (-1,1):
                        for y in range(t+7,b-6):
                            u=x+(y-t if line==1 else b-y)
                            if l+6<=u<=r-6:d.point((u,y),'#2d3634')
            elif key in ('privacy','timber'):
                for x in range(l+8,r-6,5):
                    d.line((x,t+7,x,b-7),fill='#798580')
                    d.line((x+1,t+7,x+1,b-7),fill='#303f41')
            else:
                for x in (19,22,43,97,102):
                    d.line((x,t+7,x+4,b-7),fill='#4a5659')
                if t<200:
                    d.polygon([(14,91),(113,28),(113,44),(14,103)],fill='#556367')
                    d.line((14,108,113,48),fill='#687172',width=2)
        if key not in ('timber','vent'):
            d.rectangle((6,251,121,267),fill='#4e312a' if key=='shop' else '#ada993')
            d.line((7,266,120,266),fill='#403934')
            for x in (17,47,77,107):
                d.rectangle((x,254,x+4,263),fill='#716d63')
        d.rectangle((5,481,122,505),fill='#707571')
        d.line((6,482,121,482),fill='#9c988d')
        for x in (11,116):
            for y in (19,491):
                d.ellipse((x-2,y-2,x+1,y+1),fill='#24292a')
        for i in range(52):
            x=rng.randint(3,112)
            y=rng.randint(421,505)
            d.line((x,y,x+rng.randint(1,7),y-2),fill='#494544')
        yield 'dw_'+key,age(im,.92)

