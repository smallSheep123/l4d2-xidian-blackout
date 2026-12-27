"""Walkable terrain independent of the rendered shapes.

The same 16 HU clearance grid is used for the uncut campus and exported NAVs.
Oblique walls are tested as convex solids. An overhead bridge has a separate
deck and a free lower passage. A paving stone may actually be lower than 0.
"""
import math
import numpy as np
from source import collision_brush
from navmesh import CELL,MARGIN,_cover
from collections import Counter

class Ground:
    def __init__(self,s,bounds,extra=(),*,margin=MARGIN):
        x,y,X,Y=bounds
        self.bounds=bounds
        self.x=x=math.ceil(x+MARGIN);self.y=y=math.ceil(y+MARGIN)
        self.w=w=math.floor((X-MARGIN-x)/CELL)
        self.h=h=math.floor((Y-MARGIN-y)/CELL)
        assert w>0 and h>0
        self.ht=base=np.zeros((h,w),dtype='int16')
        self.free=clear=np.ones((h,w),dtype='bool')
        self.xc=np.arange(w,dtype='float64')*CELL+x+CELL/2
        self.yc=np.arange(h,dtype='float64')*CELL+y+CELL/2
        for l,b,r,t,z in getattr(s,'depressions',()):
            at=self.rect(l,b,r,t)
            base[at]=z
        solids=[]
        risers=[]
        for o in s.boxes:
            if getattr(o,'tier',0)==-1 or getattr(o,'base',False) or getattr(o,'nav_skip',False) or not collision_brush(o):continue
            l,b,z,r,t,H=o.b
            if z>310 or H<=-120 or l>=X or r<=x or b>=Y or t<=y:continue
            deck=getattr(o,'pave',False) and z<=17
            quad=getattr(o,'quad',None)
            if deck or (z<=12 and 0<H<18):
                at=self.rect(l,b,r,t)
                if quad:
                    mask=self.hit(at,quad)
                    np.maximum(base[at],H,where=mask,out=base[at])
                else:np.maximum(base[at],H,out=base[at])
                if deck:
                    # A centre inside a narrow crack between high platforms is
                    # not a walkable cell. Compare after ALL treads are known.
                    # A coping or tread below grade may still rise by
                    # 20..80 HU above a pool floor. Exclude centres less
                    # than one survivor radius from its non-climbable edge.
                    if H>17 or z<0:risers.append((o.b,quad))
                    continue
            if H>17 or z<0:
                solids.append((o.b,quad))
        for (l,b,z,r,t,H),quad in risers:
            half=15.98
            at=self.rect(l-half,b-half,r+half,t+half)
            heights=base[at]
            if not heights.size:continue
            bad=(heights+18<H)&(heights+72>z)
            if quad:bad&=self.hit(at,quad,half)
            clear[at]&=~bad
        for rect,quad in solids:
            self.close(rect,margin,quad)
        for rect in getattr(s,'car_hulls',()):self.close(rect,margin)
        for cellar in getattr(s,'underpasses',()):
            for opening in cellar['holes']:
                clear[self.rect(*opening,MARGIN)]=False
        # Some enclosed flights use nav_skip treads. Keep the same footprint
        # excluded from the ground grid even when no ascent is exported.
        clinic={stair for f in getattr(s,'upper',()) if f.get('_group')=='hospital'
                for stair in f['stairs']}
        for stair,gate in getattr(s,'stair_gates',{}).items():
            x,y,dx,dy,w,n,run,_=stair
            X,Y=x+dx*n*run,y+dy*n*run
            if stair in clinic:
                # The clinic's two stair doors open onto a short vestibule.
                # Mask from the steel screen, leaving the last 16 HU ground
                # cell in front of it on the same NAV as the ground floor.
                assert (dx,dy)==(0,1) and 0<=gate[1]-y<run
                y=gate[1]
            a,b=abs(dy)*w/2,abs(dx)*w/2
            clear[self.rect(min(x,X)-a,min(y,Y)-b,max(x,X)+a,max(y,Y)+b,MARGIN)]=False
        for l,b,z,r,t,H in extra:
            at=self.rect(l,b,r,t,MARGIN)
            clear[at]=False

    def rect(self,l,b,r,t,pad=None):
        if pad is None:
            a=math.ceil((l-self.x)/CELL-.5);c=math.ceil((r-self.x)/CELL-.5)
            v=math.ceil((b-self.y)/CELL-.5);d=math.ceil((t-self.y)/CELL-.5)
        else:
            a=math.floor((l-self.x-pad)/CELL);c=math.ceil((r-self.x+pad)/CELL)
            v=math.floor((b-self.y-pad)/CELL);d=math.ceil((t-self.y+pad)/CELL)
        return (slice(max(0,v),min(self.h,max(0,d))),slice(max(0,a),min(self.w,max(0,c))))

    def hit(self,at,pts,extra=0):
        x=self.xc[at[1]][None,:];y=self.yc[at[0]][:,None]
        q=True
        for (a,b),(c,d) in zip(pts,pts[1:]+pts[:1]):
            u=c-a;v=d-b
            q=q&((x-a)*v-(y-b)*u <= (abs(u)+abs(v))*extra+.0001)
        return q

    def close(self,rect,pad,quad=None):
        l,b,z,r,t,h=rect
        at=self.rect(l,b,r,t,pad)
        heights=self.ht[at]
        if not heights.size:return
        bad=(heights+17<h)&(heights+85>z)
        if quad:bad&=self.hit(at,quad,pad+CELL/2)
        self.free[at]&=~bad

    def coord(self,x,y):
        return (math.floor((y-self.y)/CELL),math.floor((x-self.x)/CELL))

    def centre(self,v,u):
        return (self.x+u*CELL+CELL/2,self.y+v*CELL+CELL/2)

    def rects(self):
        # The small difference between turf and the kerb does not need
        # another strip of tiny NAV areas. Keep high treads separate.
        levels=np.where((self.ht>=0)&(self.ht<=6),0,self.ht)
        for z in np.unique(levels):
            use=np.packbits((levels==z)&self.free,axis=1,bitorder='little')
            yield from _cover([int.from_bytes(a,'little') for a in use],self.x,self.y)

    def elevations(self,rects):
        base=self.ht
        out=[]
        for a,b,c,d in rects:
            j,i=self.coord(a,b);J,I=self.coord(c,d)
            h=int(base[j:J,i:I].max())
            out.append((h,h,h,h))
        return out

    def component(self,x,y):
        # Split cells on either side of a rise above Source step height.
        # BFS through the merged rectangles also handles 16-HU risers.
        from navmesh import _edges,_distances,_nearest
        rects=list(self.rects())
        heights=self.elevations(rects)
        links=_edges(rects,heights)
        root=_nearest(rects,heights,(x,y),len(rects))
        costs=_distances(rects,links,root,heights)
        found=np.zeros_like(self.free)
        for i in costs:found[self.rect(*rects[i])]=True
        return found

def abutments(areas,zs,floors,spans,ground_count):
    """Fill only the three confirmed seams where the rampart changes from
    solid concrete to overhead slab. Maintain an uninterrupted lower NAV.
    """
    added=[]
    # One elevated strip over the southern doorway must meet two different
    # tile grids. Its east end fits the podium, its north end the seating.
    for f,idxs in zip(floors,spans):
        if not f.get('podium_gate'):continue
        x=(f['bounds'][0]+f['bounds'][2])//2
        y=f['bounds'][1]+720
        seam=x+27*48
        edge=min((areas[i][0] for i in range(ground_count) if zs[i][0]==196 and
                 areas[i][1]<y-2004<areas[i][3] and abs(areas[i][0]-seam)<40), default=seam)
        west=x-102;east=x+102
        def span(u,v,r,t,h,H=None):
            H=h if H is None else H
            areas.append((u,y+v,r,y+t));zs.append((h,H,h,H))
        span(west,-2070,east,-1918,196)
        pos=east
        while pos<edge:
            until=min(edge,pos+268)
            span(pos,-2070,until,-1918,196)
            pos=until
        span(west,-1918,east,-1644,196)
        span(west,-1644,east,-1434,196)
        span(west,-1434,east,-1264,196)
        span(west,-1264,east,-1104,196,160)
        span(west,-1104,east,-859,160)
        span(x-57,-859,x+57,-720+MARGIN,160)
        added.append(('sport_entry',True,1))
    for f,ids in zip(floors,spans):
        if f.get('z')!=196 or f.get('_group') not in ('sport','swim'):continue
        x,y,r,t=f['bounds']
        sport=f['_group']=='sport'
        # Deck edges are inside the rails. The centre strip at the northern
        # end of the swimming bridge is 5 rather than 16.5 survey units wide.
        for high in ([False,True] if sport else [True]):
            seam=t if high else y
            l=x+34;u=(r if sport else x+5*48)-34
            landing=[i for i in ids if areas[i][2]>l and areas[i][0]<u and
                     (areas[i][3] > seam-52 if high else areas[i][1] < seam+52)]
            other=[i for i in range(ground_count) if zs[i][0]==196 and areas[i][2]>l and areas[i][0]<u
                   and abs(areas[i][1 if high else 3]-seam)<20]
            count=0
            for i in landing:
                for j in other:
                    a,b=(areas[i],areas[j]) if high else (areas[j],areas[i])
                    m=max(a[0],b[0],l);M=min(a[2],b[2],u)
                    if M-m<8 or not 0<b[1]-a[3]<55:continue
                    area=m,a[3],M,b[1]
                    areas.append(area)
                    zs.append((196,)*4)
                    count+=1
            added.append((f['_group'],high,count))
    return added


def basements(s,rects,zs,ground_count):
    """Tile just the footprint of each partial basement. Vertical landings
    connect to the actual last free tile on both grids, even after cropping.
    """
    from navmesh import _tile
    joints=[]
    for area in getattr(s,'underpasses',()):
        floor=area['floor']
        top=area['top']
        blockers=[(l,b,0,r,t,110) for l,b,r,t in area['holes']]
        for o in s.boxes:
            if getattr(o,'base',False) or not collision_brush(o):continue
            l,b,z,r,t,h=o.b
            if floor+86<=z or h<=floor+16 or getattr(o,'under',None)=='stair':continue
            blockers.append((l,b,z-floor,r,t,h-floor))
        rooms=list(_tile(area['bounds'],blockers))
        lower=range(len(rects),len(rects)+len(rooms))
        rects.extend(rooms);zs.extend([(floor,)*4]*len(rooms))
        for n,(x,y,d,dy,w,num,run,h) in enumerate(area['stairs']):
            assert dy==0 and top+num*h==floor
            half=w//2-26
            def edge(at,dx,band,z):
                matches=[rects[i][2 if dx>0 else 0] for i in band if
                         abs(zs[i][0]-z)<16 and rects[i][1]<=y<rects[i][3]
                         and 0<=(at-rects[i][2 if dx>0 else 0])*dx<80]
                if not matches:raise ValueError(('Missing stair landing',area['group'],at,y,z))
                return min(matches,key=lambda u:abs(at-u))
            first=edge(x,d,range(ground_count),top)
            end=x+d*num*run
            last=edge(end,-d,lower,floor)
            # Middle of a 32-unit tread, rather than the nosing.
            knots=[(first,top),(x,top)]+[(x+d*run*i,top+h*i) for i in range(3,num+1,3)]+[(last,floor)]
            for (a,z),(b,H) in zip(knots,knots[1:]):
                if a==b:continue
                if d<0:a,b,z,H=b,a,H,z
                rects.append((a,y-half,b,y+half))
                zs.append((z,H,H,z))
            joints.append((area['group']+'_plant',bool(n),1))
    return joints

