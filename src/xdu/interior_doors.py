"""Open leaves on the backs of the existing jambs.

These are small fixed architectural trims, fitted after route selection.
No interactive door entities, usable widths, targets or nav hulls change.
Work in the chapter's local HU, with all panels parked against real walls.
"""
from math import ceil

import numpy as np
from source import collision_brush


# Extra world vertices, before the compiler merges shared seams. Some cuts
# leave very little headroom. Leave the 707 suite and its working doors alone.
_LIMIT={1:1240,2:984,3:1160,4:1140,5:488,6:1180,7:584,8:312,
        9:1460,10:1560,11:1150,12:1340,13:1470,14:208}
_SMALL={5,7,8,14}

# Header sections of portals in the outer wings, not the inner block.
# (span, thickness, sill of head, top): (reveal width, approach floor).
# Some long covered crossings are deliberately left as open colonnades.
_HEADS={
    'sport':{(208,16,115,148):(190,5)},
    'mus':{(266,16,131,164):(248,5),(244,16,113,146):(226,5)},
    'swim':{(214,16,101,134):(196,5)},
    'service':{(212,24,115,138):(212,6),(196,24,115,138):(196,6)},
    'act':{(240,18,119,303):(240,6),(258,18,134,321):(258,6),
           (171,18,134,321):(171,6)},
    'd':{(130,18,132,194):(130,6),(144,18,128,194):(144,6)},
    'xy1':{(170,18,142,184):(170,6),(140,17,137,184):(140,6),
           (170,17,137,184):(170,6),(170,19,134,184):(170,6)},
    'hospital':{(144,13,117,140):(144,6)},
    'ht':{(155,17,116,140):(155,6)},
    'hc':{(166,20,132,184):(166,6)},
}
for _key in ('dxc','zcant','hc'):
    _HEADS.setdefault(_key,{})[246,20,134,184]=(232,6)
for _key in ('dx','lv_12','lv_23','lv_9'):
    _HEADS[_key]={(360,10,116,138):(168,6)}
for _key in ('dc','zc'):
    _HEADS[_key]={(210,18,138,180):(210,6),(212,24,130,184):(212,6),
                  (196,24,167,184):(196,6)}


def _bounds(s):
    """All existing trims, paintings and solids, including dynamic screens.
    Point props by the reveals are usually lamps, leaflets or narrow bins.
    """
    for o in s.boxes:
        yield o.b
        if o.group in ('wayfinding','guideboards','mission_focus','dispatch','switchgear') or any(
                m.startswith(('xdu/room_','xdu/notice','xdu/xydoor')) for m in o.mats):
            l,b,z,r,t,h=o.b
            yield (l-13,b,z,r+13,t,h) if r-l<t-b else (l,b-13,z,r,t+13,h)
    for g,t,p,m in s.surfaces:
        if g in ('site','garden_edge','barrier_profile','streets'):continue
        yield (*map(min,zip(*p)),*map(max,zip(*p)))
    for obj in s.props:
        x,y,z=obj['origin']
        radius=23 if obj['kind'] in ('chair','cabinet','locker','bin','bed') else 12
        yield x-radius,y-radius,z-5,x+radius,y+radius,z+54
    for task in s.tasks:
        x,y,z=task['pos']
        yield x-22,y-22,z,x+22,y+22,z+74


def _hit(rows,q):
    a,b,c,A,B,C=q
    return ((rows[:,0]<A)&(rows[:,3]>a)&(rows[:,1]<B)&(rows[:,4]>b)
            &(rows[:,2]<C)&(rows[:,5]>c))


def _openings(s):
    """Only known door heads. Never infer a door from a free gap between
    furniture, gaps under flight landings, or a bare window sill.
    """
    for o in s.boxes:
        key=o.group
        if o.owner or (key not in s.cores and
                       (s.chapter,key) not in ((5,'lv_12'),(11,'lv_23'),(14,'lv_9'))):continue
        l,b,z,r,t,h=o.b
        x,y=(l+r)/2,(b+t)/2
        vertical=t-b>r-l
        span,depth=sorted((t-b,r-l),reverse=True)
        X,Y,w,d=s.cores.get(key,(x,y,0,0))
        u,v=x-X,y-Y
        spec=_HEADS.get(key,{}).get((span,depth,z,h))
        if (key in ('b','dx','lib','d','f','g','zy','zcant') and vertical and
            (span,depth,z,h) in ((164,16,266,294),(164,16,328,393))):
            # On the play route these stair landing entries often precede
            # the ground-floor doorway by an entire building length.
            spec=(164,154 if z==266 else 206)
        if spec:
            opening,floor=spec
            face=1 if (u if vertical else v)<0 else -1
            if key=='ht' and opening==155:
                # The north lift bay has a brick pier extending 7 HU
                # beyond the head at one end.
                y+=3.5
                opening-=7
            if key.startswith('lv_'):
                # Satellite through-block lobbies don't have a core.
                face=-1 if any(b1.group==key and b1.b[2]==116 and
                    b1.b[5]==138 and b1.b[3]-b1.b[0]==360 and
                    b1.b[0]==l and b1.b[1]<b for b1 in s.boxes) else 1
            if key in ('dc','zc') and span==196:
                # The two return walls start 10 HU from the centre.
                depth=20
            if key in ('dc','zc') and span in (196,210):z=128
            yield key,x,y,vertical,face,opening,depth,floor,z,True
            continue
        if key not in s.cores:continue
        if depth<8 or depth>35 or span<74 or span>274:continue
        if abs(u)>w/2+4 or abs(v)>d/2+4:continue
        entry=False
        base=6
        face=1 if (u if vertical else v)<0 else -1
        if 'xdu/iron' in o.mats and not vertical and depth==14 and (
            (abs(v)==103 and (span,z,h) in ((80,112,138),(76,112,138),(96,112,138),
                                             (96,123,184),(100,123,184))) or
            (abs(v)==98 and (span,z,h) in ((152,114,138),(152,128,184)))):
            # Two units of overlap in the original lintel on private rooms.
            if span in (80,100):span-=4
        elif (key in ('zc','dc') and abs(v)==504 and abs(u)==144
              and (span,depth,z,h)==(166,16,133,184)):
            # Retail side doors. One upper stair carries its own return.
            if key=='dc' and u>0 and v>0:continue
            span=164
        elif key=='act' and (span,depth,z,h) in (
                (190,35,132,320),(160,35,132,320),(236,22,119,138)):
            entry=True
        elif key=='b' and (span,depth,z,h) in ((155,10,419,450),(145,10,419,450)):
            base=310
        elif key in ('zy','dx') and (span,depth,z,h) in ((116,10,417,450),(136,12,416,450)):
            base=310
            if vertical:span=132
        elif key in ('sport','swim','hall','admin','community','hospital','g','d','f','ht',
                     'xy2','zy','zcant','dxc','a','b','c','lib','dx') and (
                abs(u)==w/2 and abs(v)<=1 or abs(v)==d/2 and abs(u)<=1) and (
                (z,h) in ((116,138),(115,138),(130,184),(132,184),(132,160))
                and 'xdu/iron' in o.mats and depth>=18):
            entry=True
            if key=='swim':base=17
            if z in (115,116) and span!=126:span=124 if vertical else 140
            if span in (208,182):span-=2 if vertical else 6
        else:continue
        yield key,x,y,vertical,face,span,depth,base,z,entry
    if 'mus' in s.cores:
        # Three cuts below one continuous head between the exhibition
        # space and the court. The two exterior lobbies also share a head.
        x,y,_,_=s.cores['mus']
        for l,r in ((-695,-524),(-106,106),(524,695)):
            yield 'mus',x+(l+r)/2,y-41.5,False,1,r-l,17,6,152,False
        for side in (-1,1):
            yield 'mus',x,y+side*472,False,-side,272,16,6,149,True

class _Portal:
    def __init__(self,s,row):
        self.s=s
        (self.key,self.x,self.y,self.vertical,self.face,self.span,self.depth,
         self.z,self.top,self.entry)=row
        self.compact=s.chapter in _SMALL
        # Clear the original enamel sideline sign and its tube.
        if self.key=='sport' and self.vertical:self.top=106

    def rect(self,u,v,z,U,V,h):
        if self.vertical:u,v,U,V=v,u,V,U
        a,b=sorted((round(self.x+u),round(self.x+U)))
        c,d=sorted((round(self.y+v),round(self.y+V)))
        return (a,c,z,b,d,h)

    def edge(self,j):
        return round((self.y if self.vertical else self.x)+j*self.span/2)-(
            self.y if self.vertical else self.x)

    def available(self,solid):
        # Some cuts shut an otherwise identical doorway with a roller
        # shutter. Never fold an open leaf in front of a closed partition.
        probe=self.rect(-self.span/2+5,-self.depth/2,self.z+16,
                         self.span/2-5,self.depth/2,self.z+70)
        return not _hit(solid,probe).any()

    def clear(self,boxes,course,solid,j,face,width,offset=0):
        edge=self.edge(j)+j*offset
        wall=self.depth/2
        # Check both the hinge and the free edge. A cross-wall with only a
        # 12 HU return cannot support a leaf that folds out over a passage.
        for u in (3,width-4):
            pocket=self.rect(edge+j*u,-2,self.z+18,edge+j*(u+2),2,self.z+76)
            if not _hit(solid,pocket).any():return None
        def slot(u,v,U,V):
            return self.rect(edge+j*u,face*(wall+v),self.z+2,
                             edge+j*U,face*(wall+V),self.top-2)
        # Seat the door directly onto the existing frame or plinth. Never
        # hide a sign, a prop or a switch between the wall and the leaf.
        for depth in (0,1,2,3,4,5,6,7,8):
            if _hit(boxes,slot(0,depth,width,depth+8)).any():continue
            if depth>0 and not _hit(boxes,slot(0,depth-(4 if self.entry else 1),6,depth)).any():return None
            if self.entry:
                # It is only the pull that sits proud of the glazing.
                if _hit(course,slot(0,depth,width,depth+5)).any():return None
                if _hit(course,slot(6,depth+5,9,depth+7)).any():return None
                return depth
            return depth if not _hit(course,slot(0,depth,width,depth+8)).any() else None
        return None

    def leaf(self,j,face,width,depth,rich,offset=0):
        """Keep the complete cross section of the aperture free. The rear
        face of the leaf lines up with the existing casing or skirting.
        """
        edge=self.edge(j)+j*offset
        wall=self.depth/2+depth-4
        front=int(face>0)+(0 if self.vertical else 2)
        def part(u,v,z,U,V,h,key,picture=None):
            rect=self.rect(edge+j*u,face*(wall+v),z,edge+j*U,face*(wall+V),h)
            piece=self.s.box(*rect,key,sides={front:picture} if picture else {},
                             mode='fit' if picture else 'tile')
            piece.full=piece.visual_only=True
        high=self.top-2
        bottom=self.z+2
        latch=self.z+46
        teaching=self.key in ('a','b','c','d','e','f','g','xy1','xy2','lib')
        # The old classroom artwork has a left-hand handle. Only use that
        # face on a correctly handed leaf; other leaves use fresh hardware.
        handed=j==(-face if self.vertical else face)
        glazing=self.entry or self.key in ('mus','sport','swim','hall','act',
                                            'zc','dc','service','zcant')
        private=self.key in ('zy','dx','ht','community')
        if (teaching or private) and handed and not self.entry:
            picture='xydoor_2'
        elif glazing:
            picture='east_doorpane'
        else:
            picture=None
        skin='wc_metal' if glazing or self.key=='hospital' else 'wr_oak'
        part(0,4,bottom,width,8,high,skin,picture)
        # Lever on a classroom latch or an upright pull on a glazed panel.
        if picture=='east_doorpane':
            # Exterior sliding leaves park in the recess with both pulls
            # visibly close to the central opening, not its far ends.
            u=6 if self.entry else width-9
            part(u,8,latch-6,u+3,11,latch+20,'silver')
            if self.entry and self.s.chapter in (1,3,4,6,11):
                # The leading stile and the lower aluminium shoe project
                # one HU off the face, separately from the tinted panel.
                part(0,8,bottom,3,9,high,'wr_zinc')
                part(3,8,bottom,width,9,bottom+7,'wc_metal')
        else:
            if picture:latch=bottom+round((high-bottom)*.495)
            part(width-18,8,latch-1,width-6,12,latch+2,'silver')
        if not rich:return
        # Exposed hinge knuckles and a rubbed kick plate.
        for z in (bottom+10,high-24):
            part(0,8,z,3,10,z+14,'wr_zinc')
        if not picture:
            part(width-11,8,latch-9,width-5,9,latch+7,'wc_metal')
            part(4,8,bottom+1,width-3,9,bottom+10,'wr_zinc')
            if not private:
                part(10,8,latch+13,width-10,9,high-9,'wc_metal')
                part(12,9,latch+15,width-12,10,high-11,'wc_smoke')
        elif picture=='east_doorpane':
            part(3,8,bottom+3,width-3,9,bottom+10,'wc_metal')

    def porch(self,boxes,solid,course,budget):
        """A pair of glass doors slid to the sides of the entrance. Try
        the front face first. A structural end post can take up part of
        the pocket, in which case start beyond it or use the other face.
        """
        area=self.rect(-235,-90,self.z,235,90,self.top+40)
        near=boxes[_hit(boxes,area)]
        walls=solid[_hit(solid,area)]
        runs=course[_hit(course,area)]
        width=min(80,round(self.span/2))
        best=[]
        for sign in (-self.face,self.face):
            panels=[]
            for j in (-1,1):
                choices=[(0,width),(0,50),(8,61),(16,58),(24,55),(28,60),
                         (36,62),(18,55),(21,49),(10,42),(0,41),(0,32)]
                if self.key=='xy2' and self.vertical:
                    # Leave the 7 HU brushed-metal corner reveal bare.
                    choices=choices[2:8]
                for skip,length in choices:
                    depth=self.clear(near,runs,walls,j,sign,length,skip)
                    if depth is not None:
                        panels.append((j,sign,length,depth,skip))
                        break
            if len(panels)>len(best):best=panels
            if len(best)==2:break
        cost=32 if self.s.chapter in (1,3,4,6,11) else 16
        if not best or budget<cost:return ()
        if self.s.chapter==14 and (self.key.startswith('lv_') or
                                  self.key=='hc' and self.span==166 or
                                  self.key=='ht' and self.depth==17):
            # At the second bank of doors in the same vestibule, keep a
            # single return. Prioritise pairs on the actual outside wall.
            best=best[:1]
        best=best[:budget//cost]
        for j,sign,w,d,skip in best:self.leaf(j,sign,w,d,False,skip)
        budget-=cost*len(best)
        if self.compact:return best
        # The outer header shoe and two vertical steel reveals are on the
        # masonry. Nothing projects down into the usable door opening.
        sign=best[0][1]
        face=self.depth*.5*sign
        for a,b,c,A,B,C in [
            (self.edge(-1),face,self.top,self.edge(1),face+3*sign,self.top+5),
            *((self.edge(j),face,self.z,self.edge(j)+j*4,face+3*sign,self.top)
              for j in (-1,1) if not any(p[0]==j and p[4]==0 for p in best))]:
            rect=self.rect(a,b,c,A,B,C)
            if budget<8 or _hit(near,rect).any() or _hit(runs,rect).any():continue
            seat=self.rect(a,b,c,A,b-3*sign,C)
            if not _hit(walls,seat).any():continue
            piece=self.s.box(*rect,'wr_zinc')
            piece.full=piece.visual_only=True
            budget-=8
        return best

    def casing(self,boxes,solid,course,face):
        """Finish just the bare reveals. Most lecture rooms already have
        hardwood cases, and patient rooms have protective stainless liners.
        """
        if self.entry or self.key in ('mus','hospital','dc','zc'):return
        out=.5*self.depth*face
        for j in (-1,1):
            edge=self.edge(j)
            trim=self.rect(edge,out,self.z+12,edge+4*j,out+2*face,self.top)
            backing=self.rect(edge,out,self.z+36,edge+4*j,out-2*face,self.top)
            if _hit(boxes,trim).any() or _hit(course,trim).any():continue
            if not _hit(solid,backing).any():continue
            o=self.s.box(*trim,'wr_zinc' if self.key=='service' else 'wr_skirt')
            o.full=o.visual_only=True


def _xinyuan(s,boxes,course):
    """Both east classroom returns are bare, while the opposite returns
    carry a lectern and chalkboard. Fold along the east wall with a full
    90 degree swing. Do not cover the wayfinding chart in the 105 bay.
    """
    x,y,_,_=s.cores['xy1']
    result=[]
    for u in (138,626):
        a=x+u
        rect=(a-9,y-402,8,a,y-315,122)
        if _hit(boxes,rect).any() or _hit(course,rect).any():continue
        def piece(l,b,z,r,t,h,m):
            o=s.box(a+l,y+b,z,a+r,y+t,h,m)
            o.full=o.visual_only=True
        piece(-5,-402,8,0,-315,122,'wr_oak')
        piece(-6,-392,71,-5,-329,112,'wc_return')
        piece(-7,-390,73,-6,-331,110,'wc_smoke')
        for v in (-371,-351):
            piece(-8,v,73,-7,v+2,110,'wc_metal')
        piece(-6,-400,9,-5,-317,20,'wr_zinc')
        piece(-6,-395,45,-5,-389,61,'iron')
        piece(-9,-393,53,-6,-380,56,'silver')
        for z in (19,93):
            piece(-7,-318,z,-5,-315,z+17,'wr_zinc')
        result.append(('xy1',a,y-315,6,-1,(-1,),10))
    for l,r in ((-261,-158),(35,138),(250,353),(523,626)):
        # The end partitions project one HU beyond the long corridor
        # front. Keep that step in the frame and leave the sign above it.
        count=0
        for u,U,v in ((l-4,l,-306 if l in (-261,250) else -307),
                      (r,r+4,-306 if r in (138,626) else -307)):
            b=x+u,y+v,6,x+U,y-303,126
            if _hit(boxes,b).any() or _hit(course,b).any():continue
            o=s.box(*b,'wr_oak')
            o.full=o.visual_only=True
            count+=1
        b=x+l,y-307,126,x+r,y-303,130
        if not _hit(boxes,b).any() and not _hit(course,b).any():
            o=s.box(*b,'wr_skirt')
            o.full=o.visual_only=True
            count+=1
        if count:result.append(('xy1',x+(l+r)/2,y-307,6,1,(),count))
    return result


def install(s):
    if s.chapter not in _LIMIT or hasattr(s,'interior_doors'):return
    old=s.group,s.tier
    try:
        s.group,s.tier='interior_doors',0
        portals=[_Portal(s,row) for row in _openings(s)]
        p=np.asarray(s.course)
        # A bounding box around an entire diagonal approach would reject
        # even panels flush against walls 100 HU away from the player.
        # Subdivide, checking the complete path with extra elbow room.
        n=np.maximum(1,np.ceil(abs(np.diff(p,axis=0)).max(axis=1)/6)).astype(int)
        t=np.interp(np.arange(n.sum()+1),np.r_[0,n.cumsum()],np.arange(len(p)))
        a=np.column_stack([np.interp(t,np.arange(len(p)),v) for v in p.T])
        course=np.column_stack((np.minimum(a[:-1],a[1:])-(23,23,0),
                                np.maximum(a[:-1],a[1:])+(23,23,76)))
        boxes=np.asarray(list(_bounds(s)))
        solid=np.asarray([o.b for o in s.boxes if collision_brush(o)])
        def priority(q):
            d=np.linalg.norm(p-(q.x,q.y,q.z),axis=1).min()
            if not q.entry:return d
            if q.key.startswith('lv_'):return d-130
            if q.key=='hc' and q.span==166:return d-345
            if s.chapter==5 and d>150:return d
            return d+(-740 if d<256 else 760)
        start=len(s.boxes)
        report=_xinyuan(s,boxes,course) if 'xy1' in s.cores else []
        s.door_approaches=[]
        for q in sorted(portals,key=priority):
            used=(len(s.boxes)-start)*8
            if used+16>_LIMIT[s.chapter]:break
            if not q.available(solid):continue
            if q.entry:
                count=len(s.boxes)
                front=q.porch(boxes,solid,course,_LIMIT[s.chapter]-used)
                if front:
                    row=(q.key,q.x,q.y,q.z,front[0][1],tuple(f[0] for f in front),len(s.boxes)-count)
                    s.door_approaches.append(row)
                    report.append(row)
                    # Adjacent lobbies can share a very short pier.
                    boxes=np.vstack((boxes,[o.b for o in s.boxes[count:]]))
                continue
            pair=q.span>=90
            width=min(94,ceil(q.span/(2 if pair else 1)))
            options=[]
            for face in (q.face,-q.face):
                hands=[(j,t) for j in (-1,1) if (t:=q.clear(boxes,course,solid,j,face,width)) is not None]
                if not pair:
                    hands=sorted(hands,key=lambda v:v[0]!=(-face if q.vertical else face))[:1]
                if hands and used+len(hands)*16<=_LIMIT[s.chapter]:options.append((face,hands))
            if not options:continue
            face,hands=max(options,key=lambda v:len(v[1]))
            count=len(s.boxes)
            rich=not q.compact and used+144<=_LIMIT[s.chapter]
            for j,depth in hands:q.leaf(j,face,width,depth,rich)
            if not q.compact and (len(s.boxes)-start)*8+16<=_LIMIT[s.chapter]:
                q.casing(boxes,solid,course,-face)
            report.append((q.key,q.x,q.y,q.z,face,tuple(j for j,_ in hands),len(s.boxes)-count))
        s.interior_doors=report
    finally:
        s.group,s.tier=old
