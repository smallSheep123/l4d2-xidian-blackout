"""Near detail in the two north-facing bedrooms and shared entry of 707.

Heights are relative to the seventh-floor finish. Detail each station in
local coordinates before moving it onto its new north-south axis.
"""
from collections import Counter

from source import HIDE, decoration
from . import uv


class _Room:
    def __init__(self,s):
        self.s=s
        self.base=(*s.cores['ht'][:2],934)
        self.stats=Counter()
        self.items=[]
        for o in s.boxes:
            if o.group!='ht' or o.owner or hasattr(o,'quad'):continue
            b=tuple(v-origin for v,origin in zip(o.b,self.base*2))
            if -1130<=b[0]<682 and 968<=b[1]<1398 and 0<=b[2]<140:
                self.items.append((o,b))

    def world(self,b):
        return tuple(v+origin for v,origin in zip(b,self.base*2))

    def part(self,box,mat,sides=None):
        o=self.s.box(*self.world(box),mat,sides=sides)
        o.visual_only=o.full=True
        o.scale_lip=False
        return o

    def plate(self,q,mat,normal):
        pts=[self.world(p) for p in q]
        if uv.dot(uv.frame(pts)[0],normal)<0:pts.reverse()
        self.s.facet(pts,mat)

    def adjust(self,o,b):
        assert decoration(o)
        o.b=self.world(b)
        o.full=True
        o.scale_lip=False

    def article(self,kind,old,xy,turn=None):
        # Only reposition non-interactive desk and washing items.
        for p in self.s.props:
            if p.get('_group')!='ht' or p['kind']!=kind:continue
            x,y,h=(v-u for v,u in zip(p['origin'],self.base))
            if (x,y)!=old or not 0<=h<=80:continue
            p['origin'][:len(xy)]=self.world(xy)
            if turn is not None:p['yaw']=turn
            self.stats['articles']+=1
            return

    def beds(self):
        for o,(l,b,z,r,t,h) in self.items:
            if not decoration(o):continue
            # Fit-mode furniture normally drops repeated edge materials,
            # and thin desk tops can be reduced to a single pair of faces.
            # Retain the four edges of these eight particular loft units.
            if (993<=b<t<=1034 or 1246<=b<t<=1287) and any(
                    x<=l<r<=x+80 for x in (-966,-702,171,435)):
                o.full=True
                if (r-l,t-b,z,h)==(2,4,0,75):
                    self.adjust(o,(l,b+int(b==1030),z,r,t-int(t==1250),h))
                if (l,b,z,r,t,h)==(196,997,54,241,1012,56):
                    self.adjust(o,(l,b,57,r,t,59))
                if 'xdu/lv_tick' in o.mats:
                    self.pillow(o,l,b,r,t)
                    continue
            elif (z,h,r-l) in ((78,82,96),(37,40,118),(55,58,34)):
                o.full=True
            if 'xdu/scare_lv_rungs' in o.mats and (r-l,t-b,z,h)==(17,1,4,70):
                # Replace the front-only alpha sheet. The original ladder's
                # steel stiles occupy one HU at either end of the painting.
                v,V=(b,b+3) if b==1246 else (t-3,t)
                for i,height in enumerate((8,19,30,41,52,63)):
                    new=(l+1,v,height,r-1,V,height+2)
                    if not i:
                        self.adjust(o,new)
                        o.mats=['xdu/iron']*5+['xdu/silver']
                        o.mode='tile'
                    else:self.part(new,'iron',{5:'silver'})
                self.stats['ladders']+=1
            elif 'xdu/bedrail' in o.mats and (r-l,t-b,z,h)==(56,3,76,86):
                # Make the rail open so the pillow and blanket show through.
                self.adjust(o,(l,b,84,r,t,86))
                o.mats=['xdu/silver']*6
                o.mode='tile'
                for x in (l+1,r-3):
                    self.part((x,b,76,x+2,t,84),'wc_metal',{4:HIDE,5:HIDE})
                self.stats['guards']+=1
            elif (r-l,z,h)==(55,30,68) and any(k.startswith('xdu/lv_cubby') for k in o.mats):
                # High, shallow shelves leave room for the monitor. One of
                # the eight desks already has a full shelf at this height.
                if l==193:continue
                v,V=(t,t+10) if b==994 else (b-12,b)
                self.part((l+1,v,57,r-1,V,59),'birch',{4:'wood'})
                if b==1283:
                    # A pair of books laid flat against alternate ends.
                    x=l+(4 if l in (-963,438) else 31)
                    self.part((x,v+1,59,x+17,V-1,61),'paper',
                              {2:'blue' if l<0 else 'sage',5:'sage' if l<0 else 'wood'})
                    self.part((x+2,v+2,61,x+16,V-1,63),'paper',{2:'red',5:'wc_return'})
                self.stats['ledges']+=1

        # Keep the computer pair facing the occupants. Move the second
        # clipboard to a clear side shelf instead of stacking it in a mug.
        self.article('clipboard',(478,1265),(651,1072,58),74)
        self.article('clipboard',(214,1265),(215,1262),6)
        self.article('mug',(221,1271),(221,1277))
        self.article('mug',(485,1271),(479,1259))
        self.article('books',(-945,1271),(-945,1268),274)
        self.article('books',(192,1271),(192,1268),273)
        self.article('books',(456,1271),(461,1268),265)

    def pillow(self,o,l,b,r,t):
        # Sloped sides below an inset fabric top. Keep the old striped cover.
        self.adjust(o,(l,b,76,r,t,78))
        o.mats=['xdu/paper']*4+[HIDE,HIDE]
        k=2 if l<0 else 3
        base=((l,b,78),(r,b,78),(r,t,78),(l,t,78))
        top=((l+k,b+3,81),(r-2,b+3,81),(r-2,t-3,81),(l+k,t-3,81))
        for i,n in enumerate(((0,-1,0),(1,0,0),(0,1,0),(-1,0,0))):
            j=(i+1)%4
            self.plate((base[i],base[j],top[j],top[i]),'paper',n)
        self.part((l+k,b+3,78,r-2,t-3,81),HIDE,{5:'lv_tick'}).mode='fit'
        self.stats['pillows']+=1

    def door(self):
        plate=next((o for o,b in self.items if 'xdu/room_actual_ht_707' in o.mats
                    and b==(-340,972,67,-312,974,78)),None)
        if not plate:return
        # Reuse the room lettering. A dark folded surround and dull lower lip
        # stop the silver side from ending in a zero-thickness edge.
        self.adjust(plate,(-340,970,67,-312,973,78))
        self.part((-342,973,65,-310,974,80),'wc_metal',{3:HIDE})
        self.part((-342,969,65,-310,973,67),'wc_return',{5:'silver'})
        self.part((-342,969,78,-310,973,80),'silver',{4:'wc_return'})
        self.stats['plate']+=1

    def basin(self,l,r):
        """Convex counter sections meet a rolled lip and recessed basin."""
        x=(l+r)/2
        y=1299
        radial=((-1,-1),(0,-1),(1,-1),(1,0),(1,1),(0,1),(-1,1),(-1,0))
        def rim(w,d,z):
            return [(x+a*w*(.74 if a*b else 1),y+b*d*(.74 if a*b else 1),z)
                    for a,b in radial]
        boundary=[(x+(r-l)*a/2,y+(15 if b<0 else 19)*b,36) for a,b in radial]
        outer=rim(20,11,36)
        crest=rim(19,10,37.2)
        bowl=rim(16.5,8.8,37)
        base=rim(10.5,5,29)
        for a,b,m in ((boundary,outer,'wc_sill'),(outer,crest,'paper'),
                      (crest,bowl,'paper'),(bowl,base,'paper')):
            for i in range(8):
                j=(i+1)%8
                self.plate((a[i],a[j],b[j],b[i]),m,(0,0,1))
        self.plate(base,'wc_sill',(0,0,1))
        self.plate(rim(2.1,2.1,29.15),'iron',(0,0,1))
        # Narrow square-neck tap with a projecting spout and separate lever.
        u=round(x)
        self.part((u-2,1312,36,u+2,1316,45),'silver',{4:HIDE})
        self.part((u-1,1301,45,u+2,1316,47),'silver',{4:'iron'})
        self.part((u-1,1301,43,u+2,1304,45),'iron',{5:HIDE})
        self.part((u+2,1313,42,u+7,1315,44),'silver')


def install(s,*,survey=False):
    if hasattr(s,'room707_depth') or (not survey and s.chapter!=14):return
    old=s.group,s.tier
    try:
        s.group,s.tier='ht',0
        if survey:
            # The campaign applies these jambs and balcony rails before
            # refitting the room. The uncut atlas has not run that pass.
            from . import home_seams,dorm_photo
            for o in list(s.boxes):
                if o.group=='ht' and not o.owner and dorm_photo.FLOOR<=o.b[2]<dorm_photo.FLOOR+140:
                    home_seams._barrier(s,o,*s.cores['ht'][:2])
            # Match the pair on the shoe rack, before the new floor items
            # are added. The old placement was 2.96 HU above the surface.
            for p in s.props:
                if p.get('_group')=='ht' and p['kind']=='shoe' and p['origin'][2]==dorm_photo.FLOOR+47:
                    p['origin'][2]-=2.96
        room=_Room(s)
        room.beds()
        from . import dorm_photo
        dorm_photo.refit(room)
        room.door()
        if survey:
            # Use the same room origin and placement as chapter 14. The old
            # left-room bookmark is now inside the closed neighbouring flat.
            # Keep all #p indices stable, even when adding the case and toy.
            from . import errands
            x,y,z=room.world((dorm_photo.CENTRES[0],dorm_photo.DOOR,0))
            s.original_goals['ht707'][1]['pos']=(x,y,z)
            dx,dy,dz=dorm_photo.TOY
            errands.plush(s,(x+dx,y+dy,z+dz),survey=True)
            for i,(label,*_) in enumerate(s.points):
                if '707室门口' in label.replace(' ',''):
                    s.points[i]=(label,x+dorm_photo.HALF,y-225,90,z)
                elif '707左室' in label.replace(' ',''):
                    s.points[i]=(label,x+90,y+dy,180,z)
                elif '707左阳台' in label.replace(' ',''):
                    s.points[i]=(label,x,y+215,-98,z)
        s.room707_depth=dict(room.stats)
    finally:
        s.group,s.tier=old
