"""Join furniture, glazing and luminaires to measured supports in the cuts.

Only authored solid/detail brushes are changed. Never translate a Source prop,
interactive brush, door, rescue room, navigation marker or pickup.
"""
from collections import defaultdict
from source import HIDE, decoration


_REF = {1:(41568,26672),2:(41776,16368),3:(37712,14192),4:(26352,1456),
        5:(10144,12032),6:(7936,26288),7:(14560,31136),8:(20512,24160),
        9:(29696,30736),10:(39616,34336),11:(44592,40656),12:(35232,41664),
        13:(24912,41152),14:(13504,42688),15:(3248,40960)}


def _allowed(o):
    return (not o.owner and not hasattr(o,'quad') and
            o.group not in ('scenario','resupply','detour','closures','wayfinding',
                            'traffic','streets','finale') and
            not o.group.startswith(('xd_shelter','bike_')))


class _Cut:
    def __init__(self,s,sector,owners):
        self.s=s
        self.sector=sector
        self.x,self.y=(v-w for v,w in zip(_REF[sector],s.campus_origin))
        self.delta=(self.x,self.y,0)*2
        self.parts=defaultdict(list)
        for o in s.boxes:
            if owners.get(o.group,s.chapter)==sector and _allowed(o):
                self.parts[o.group].append((o,tuple(n-d for n,d in zip(o.b,self.delta))))

    def edit(self,o,b):
        assert all(b[i+3]>b[i] for i in range(3)),b
        o.b=tuple(n+d for n,d in zip(b,self.delta))
        o.full=True

    def replace(self,g,m,old,new):
        for o,b in self.parts[g]:
            if b==old and 'xdu/'+m in o.mats:
                self.edit(o,new)
                return o


def _study(c):
    if c.sector==7:
        # Rehang the display above the clear stretch of plaster in A.
        c.replace('a','notice__1',(-4850,389,55,-4664,395,117),(-4777,389,55,-4664,395,117))
        # The two boards shared 35 HU of one front plane and a third screen
        # hung inside them, partway across the open window.
        c.replace('c','pc',(4358,494,70,4442,502,112),(4386,498,70,4470,506,112))
        c.replace('c','notice__1',(4383,488,72,4517,496,117),(4485,498,72,4619,506,117))
        c.replace('c','notice__1',(4482,488,72,4616,496,117),(4634,498,72,4768,506,117))
    if c.sector==9:
        # The recessed rail has two hidden faces, so automatic wall
        # attachment cannot see it. Close the gap and expose its front rim.
        board=c.replace('d','blackboard',(-3601,909,57,-3209,910,161),(-3601,909,57,-3209,911,161))
        if board:
            board.mats=['xdu/iron' if m==HIDE else m for m in board.mats]
            for rail,b in c.parts['d']:
                if b==(-3606,911,54,-3204,926,165) and rail.mats[2]==HIDE:
                    rail.mats=list(rail.mats)
                    rail.mats[2]='xdu/iron'
                    rail.full=True
        # Leave a hand's width at both ends of the 2F waiting benches.
        c.replace('d','lounge',(-5170,-158,206,-5030,-98,272),(-5149,-158,206,-5030,-98,272))
        c.replace('d','lounge',(-6218,-158,206,-6078,-98,272),(-6218,-158,206,-6099,-98,272))
        # Turn both board faces back towards the room on 4F.
        c.replace('d','blind',(-6342,190,656,-6328,546,763),(-6321,190,656,-6313,546,763))
        c.replace('d','blind',(-4920,190,656,-4906,546,763),(-4935,190,656,-4927,546,763))
    if c.sector==10:
        # The complete cabinet had been swallowed by the filled store room.
        # It now faces out from the western return, well north of the door.
        o=c.replace('xy1','locker__1',(-1126,981,6,-1035,1007,128),
                    (-1200,1148,6,-1174,1239,128))
        if o:
            o.mats=list(o.mats)
            o.mats[0],o.mats[3]=o.mats[3],o.mats[0]
        c.replace('xy1','drpgray',(-2105,969,25,-2061,977,174),(-2119,969,25,-2088,977,174))
        c.replace('xy1','clock',(-2240,1234,49,-2236,1266,80),(-2241,1234,49,-2236,1266,80))
    if c.sector==13:
        # The last 7 HU of this vending bank covered the side-shop jamb.
        c.replace('zc','vending',(-1426,2200,6,-1372,2476,124),(-1432,2176,6,-1378,2452,124))


def _dorm(c):
    # The original blind, casing and radiator ran into the external stair.
    # Re-space the *whole* assembly in a clear bay, including its thin fins.
    for g,wall,old,span,new in (
        ('dx',4351,707,216,644), ('zy',1118,4515,216,4655),
        ('ht',4856,-2246,216,-2310)):
        if g not in c.parts:continue
        def scale(q):return new+round((q-old)*136/span)
        for o,(l,b,z,r,t,h) in c.parts[g]:
            if l<wall-23 or r>wall+23 or z<62 or h>128:continue
            if b<old-5 or t>old+span+5:continue
            if not any(m.startswith(('xdu/wc_','xdu/birch','xdu/blind')) for m in o.mats):continue
            c.edit(o,(l,scale(b),z,r,scale(t),h))
    for g,l,b,L,B in (('dx',4352,744,4351,648),('dx',5824,748,5827,648),
                      ('zy',1118,4552,1118,4659),('zy',2562,3950,2564,3851),
                      ('ht',4842,-2208,4842,-2306),('ht',3418,-1608,3416,-1498)):
        for o,box in c.parts[g]:
            if box[:3]==(l,b,15) and 'xdu/radiator' in o.mats:
                c.edit(o,(L,B,16,L+14,B+128,58))
    # Match each dorm notice frame to one side of the perpendicular wall.
    for g in ('dx','zy'):
        for o,(l,b,z,r,t,h) in c.parts[g]:
            if r-l==4 and t-b==82 and any(m.startswith('xdu/hallpapers') for m in o.mats):
                for q,(a,v,k,A,V,K) in c.parts[g]:
                    if a==l and b<v<V<t and V-v==10 and k<=z<h<=K and 'xdu/inside' in q.mats:
                        c.edit(o,(l,b,z+9,r,v-2,h-9))
                        break
    # Move the two 2F lockers off the open window and its projecting sill.
    c.replace('zy','locker__2',(1314,3840,154,1450,3910,274),(1554,3831,154,1690,3901,274))
    c.replace('zy','locker',(2246,3840,154,2382,3910,274),(2090,3831,154,2226,3901,274))


def _kitchens(c):
    # Narrow the two affected blinds and their sills to the glazed ends.
    for o,(l,b,z,r,t,h) in c.parts['zcant']:
        if (b,z,t,h) not in ((619,261,629,362),(606,255,628,261)):continue
        if 'xdu/blind' not in o.mats and 'xdu/birch' not in o.mats:continue
        if l<-4500:r=-4544 if z==261 else -4540
        elif r>-3000:l=-3088 if z==261 else -3092
        else:continue
        c.edit(o,(l,b,z,r,629,h))
    # These are serving counter backs. The overhead slab used to share its
    # front pixels with the last eight HU of the kitchen illustration.
    for g in {5:('dxc',),12:('zcant',),14:('hc',)}.get(c.sector,()):
        for o,(l,b,z,r,t,h) in c.parts[g]:
            if 'xdu/backkitchen' not in o.mats:continue
            if h-z==172 and z in (6,206,414):
                for q,(a,v,k,A,V,K) in c.parts[g]:
                    if K!=h or k!=h-8 or 'xdu/wood' not in q.mats:continue
                    if min(A,r)>max(l,a) and min(V,t)>max(b,v):
                        if z==6:
                            if g=='dxc':b=3846
                            if g=='zcant':t=1018
                            if g=='hc':b=1558
                        c.edit(o,(l,b,z,r,t,k))
                        break
            # Preserve the customer side and the table locations. Only the
            # extreme ends of the backsplash entered the stone columns.
            if (z,h)!=(6,172):continue
            if g in ('dxc','zcant') and t-b==6 and r-l==696:
                if l in (822,-4682):l+=16
                if r in (2554,-2950):r-=16
                if g=='dxc':z=17
            elif g=='hc' and r-l==6 and t-b==496:
                if b==2638:b+=10
                if t==3906:t-=10
                z=16
            else:continue
            c.edit(o,(l,b,z,r,t,h))
    # Reuse the heater on the same side of the lobby, outside the kitchen.
    c.replace('dxc','radiator',(1068,3830,13,1181,3844,47),(1414,3829,13,1527,3844,47))


def _heaters(c):
    """Keep heaters on the window side of their bay, out of stair stringers."""
    c.replace('zcant','radiator',(-2932,-260,15,-2918,-126,58),(-2932,-348,16,-2916,-214,58))
    c.replace('zcant','radiator',(-4714,366,15,-4700,500,58),(-4716,454,16,-4700,588,58))
    for g in ('dx','zy','hc','zcant','dxc','b','act'):
        for o,(l,b,z,r,t,h) in c.parts[g]:
            if 'xdu/radiator' not in o.mats:continue
            if o.b!=tuple(n+d for n,d in zip((l,b,z,r,t,h),c.delta)):continue
            if g=='act' and (z,h)==(776,824):
                c.edit(o,(l,b,786,r,t,834))
                continue
            if g=='dxc' and z==13:
                if l==438 and b==5551:l,r=446,460
                elif l==2924 and b in (4448,5257,5819):l,r=2916,2930
                elif l in (438,2646):l-=1
                elif l in (2924,5132):r+=1
                elif b in (3830,-10426):b-=1
                elif b in (6268,-7988):t+=1
                else:continue
            elif g=='dx' and z==15 and b==1358:
                if l==4354:l,z=4351,16
                if r==5838:r,z=5841,16
            elif g=='zy' and z==15 and b==3950:l,z=1118,16
            elif g=='hc' and b==3923:t,z=3936,16
            elif g in ('dx','zy','b') and z in (316,472,628) and h-z in (41,44):
                if not any(k==z-6 and a<=l<r<=A and v<=b<t<=V for q,(a,v,low,A,V,k) in c.parts[g]):continue
                z-=6
                h-=6
            else:continue
            c.edit(o,(l,b,z,r,t,h))


def _gate(c):
    """Push only the three mesh panels touching the chapter 13 guardhouse."""
    from .planar import beam
    s=c.s
    post=next((o for o,b in c.parts['garden_edge'] if b==(-471,7096,0,-465,7102,100)
               and 'xdu/rd_post' in o.mats),None)
    if post is None:return
    def move(p):
        x,y,z=p
        if abs(x+499.574-c.x)<.1 and abs(y-7242.186-c.y)<.1:return (x-39,y,z)
        if abs(x+467.52-c.x)<.1 and abs(y-7098.56-c.y)<.1:return (x-62,y,z)
        return p
    hulls=[o for o in s.boxes if o.group=='garden_edge' and getattr(o,'park',None)==168
           and hasattr(o,'quad')]
    changes=[]
    for i,(g,t,p,m) in enumerate(s.surfaces):
        if g!='garden_edge' or m!='scare_rd_park':continue
        q=tuple(map(move,p))
        if q==p:continue
        x,y=((p[0][i]+p[-1][i])/2 for i in (0,1))
        o=next((obj for obj in hulls if abs(sum(v[0] for v in obj.quad)/4-x)<.1
                and abs(sum(v[1] for v in obj.quad)/4-y)<.1),None)
        if o is None:return
        changes.append((o,i,(g,t,q,m)))
    if len(changes)!=3:return
    s.group='garden_edge'
    for o,i,data in changes:
        q=data[2]
        new=beam(s,q[0][:2],q[-1][:2],9,0,94,extra=4)
        s.boxes.pop()
        o.b,o.quad=new.b,new.quad
        s.surfaces[i]=data
    c.edit(post,(-533,7096,0,-527,7102,100))


def _mount(c):
    """Back narrow gaps with the existing frame, without moving its face."""
    signs=('xdu/clock','xdu/notice','xdu/hallpapers','xdu/motto','xdu/blackboard')
    for rows in c.parts.values():
        for o,b in rows:
            if not any(m.startswith(signs) for m in o.mats[:4]):continue
            if o.b!=tuple(n+d for n,d in zip(b,c.delta)):continue
            for side,m in enumerate(o.mats[:4]):
                if not m.startswith(signs):continue
                x=side//2
                y=1-x
                if b[x+3]-b[x]>10:continue
                back=x+(0 if side%2 else 3)
                wall=x+(3 if side%2 else 0)
                sign=-1 if side%2 else 1
                faces=[a[wall] for p,a in rows if a[x+3]-a[x]>=14 and
                       a[y]<=b[y] and b[y+3]<=a[y+3] and a[2]<=b[2]<b[5]<=a[5]
                       and 1<=sign*(a[wall]-b[back])<=4 and HIDE!=p.mats[side]]
                if not faces:continue
                box=list(b)
                box[back]=min(faces,key=lambda v:abs(v-b[back]))
                if any(p is not o and all(a[i]<box[i+3] and box[i]<a[i+3] for i in range(3))
                       for p,a in rows):continue
                c.edit(o,box)
                o.mats=['xdu/iron' if m==HIDE else m for m in o.mats]
                break


def _lights(c):
    """Seat flat ceiling lamps against the nearest horizontal bearing.

    A 32-HU ceiling gap on a deliberately suspended display remains open.
    Under an exposed transverse beam, place the light below its lowest face.
    """
    for group,rows in c.parts.items():
        if not rows:continue
        lamps=[(o,b) for o,b in rows if b[2]>=89 and b[5]-b[2]<=10
               and min(b[3]-b[0],b[4]-b[1])>=6 and max(b[3]-b[0],b[4]-b[1])>=35
               and ('xdu/tube' in o.mats or 'xdu/tube__v' in o.mats) and decoration(o)]
        if not lamps:continue
        for o,(l,b,z,r,t,h) in lamps:
            original=(l,b,z,r,t,h)
            if group=='act' and (l,b)==(-4034,1153):l=-4031
            if group=='hospital' and original==(11,4933,135,37,5095,138):t=5038
            if group=='hc' and (l,r,z,h)==(256,264,113,117):l,r=265,273
            if group=='sport' and (b,z,t,h)==(376,163,392,168) and l in (1722,2106):
                # The link canopy belongs to mus, outside this group's rows.
                c.edit(o,(max(l,1724),b,159,min(r,2180),t,164))
                o.mats=['xdu/silver']*4+['xdu/tube','xdu/iron']
                continue
            if group=='solar' and (z,h)==(158,166):
                if r-l==23:l+=3
                if t-b==23:t-=3
            # Ground ring lights reference a sloping canopy in s.surfaces.
            # Leave them alone unless they are actually inside a slab.
            best=15
            for q,(a,v,k,A,V,K) in rows:
                if q is o or k-h>14 or k-h<-19 or K<=z or set(q.mats)=={HIDE}:continue
                if A<=l or a>=r or V<=b or v>=t or any('tube' in m for m in q.mats):continue
                if k==h:
                    best=min(0,best)
                    continue
                share=(min(r,A)-max(l,a))*(min(t,V)-max(b,v))/((r-l)*(t-b))
                if share<(.04 if k<h else .9):continue
                best=min(best,k-h)
            if best==15:best=0
            if best==0 and original==(l,b,z,r,t,h):continue
            if h+best<=z or best>4:
                z+=best
            c.edit(o,(l,b,z,r,t,h+best))
            if len(set(o.mats))==1:
                o.mats=['xdu/silver']*4+['xdu/tube','xdu/iron']


def install(s):
    if s.chapter not in _REF or getattr(s,'fixture_seams_fixed',False):return
    old=s.group,s.tier
    try:
        s.tier=0
        # Use each building's authored coordinates once. Shared landscape
        # and street fixtures belong to the primary sector.
        from .chapters import SECTORS
        owners={g:k for k in s.ch.sectors for g in SECTORS[k-1].active}
        if 13 in s.ch.sectors:owners['garden_edge']=13
        for sector in s.ch.sectors:
            c=_Cut(s,sector,owners)
            _study(c)
            _dorm(c)
            _kitchens(c)
            _heaters(c)
            if sector==13:_gate(c)
            _mount(c)
            _lights(c)
        s.fixture_seams_fixed=True
    finally:
        s.group,s.tier=old
