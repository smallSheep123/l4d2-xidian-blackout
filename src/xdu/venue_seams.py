"""Local joinery for five campaign cuts. Run before building the NAV grid.

The measurements here are from routes94 in *cut* HU. A different crop only
changes the origin, never a survey coordinate. Do not fill nearby spaces by
width alone: the stairs, water channels, clerestories and broken panes are
deliberately open. Only touch the named pieces, never the campaign cordon.
"""
from source import HIDE


_REF = {2:(41776,16368), 3:(37712,14192), 6:(7936,26288),
        8:(20512,24160), 15:(3248,40960)}


class _Cut:
    def __init__(self, s, sector):
        self.s = s
        self.x, self.y = (v-w for v,w in zip(_REF[sector],s.campus_origin))
        self.delta = (self.x,self.y,0)*2
        self.parts = {}
        for o in s.boxes:
            if not o.owner and not hasattr(o,'quad'):
                b = tuple(n-d for n,d in zip(o.b,self.delta))
                self.parts.setdefault(o.group,[]).append((o,b))

    def edit(self,o,b):
        assert all(b[j+3]>b[j] for j in range(3)), b
        o.b = tuple(n+d for n,d in zip(b,self.delta))

    def put(self,group,b,mat,detail=False,**kw):
        self.s.group = group
        q = self.s.box(*(n+d for n,d in zip(b,self.delta)),mat,
                       structural=not detail,**kw)
        if detail:
            q.visual_only = True
            q.full = True
        return q


def _heads(c,group):
    # The old detail pass had flattened single-material iron lintels onto
    # a single sheet. Restore their thickness and underside, above headroom.
    for o,(l,b,z,r,t,h) in c.parts[group]:
        if (z in (130,132) and h in (160,184) and 180<=max(r-l,t-b)<=212
                and set(o.mats)=={'xdu/iron'} and getattr(o,'legacy',False)):
            o.structural = True


def _glass_base(c,group,top):
    # The collision chords continue down to the terrain, but the textured
    # curtains assumed a 5-HU plinth even where the grass returns to zero.
    # Lower both sides in place. Do not introduce chords in the doorways.
    for i,(g,t,p,m) in enumerate(c.s.surfaces):
        if g!=group or m not in ('so_blueglass','so_foyer'):continue
        if len(p)==4 and {q[2] for q in p}=={5,top}:
            c.s.surfaces[i]=(g,t,tuple((x,y,0 if z==5 else z) for x,y,z in p),m)


def _arena(c):
    _heads(c,'sport')
    _heads(c,'swim')
    for o,box in c.parts['sport']:
        l,b,z,r,t,h = box
        if box==(1772,1344,133,2132,1728,160):
            # End the upper deck at the restored gate lintel, at the same Z.
            c.edit(o,(l,b,z,r,1708,h))
        if z==308 and h==315 and r-l==140 and 'xdu/tube' in o.mats:
            c.put('sport',(l,b,309,r,t,320),'iron',True,sides={4:'silver'})

    # Outermost door heads. The strip above each canopy ran the full
    # width of the door, straight through into the changing rooms.
    for x,y,along_x in ((1040,-4896,True),(1040,-2352,True),
                        (-400,-3936,False),(3536,-3648,False)):
        def transom(a,b,z,h):
            q = (x+a,y-7,z,x+b,y+7,h) if along_x else (x-7,y+a,z,x+7,y+b,h)
            c.put('swim',q,'so_foyer',sides={4:'iron',5:'iron'})
        transom(-123,123,142,162)
        transom(-123,-116,124,134)
        transom(116,123,124,134)

    # The coping and the bronze inner wall previously shared the same
    # visible plane along both long sides and both short sides of the pool.
    for o,box in c.parts['swim']:
        l,b,z,r,t,h = box
        if 'xdu/scare_so_pool' in o.mats:
            # Sign letters sit on two steel rails against the projecting fins.
            for height in (447,555):
                c.put('swim',(-471,b+12,height,-460,t-12,height+5),'iron',True,
                      sides={5:'silver'})
        if z==180 and h==203 and set(o.mats)=={'xdu/iron'}:
            if t==-4302:t+=2
            elif b==-2994:b-=2
            elif r==-152:r+=2
            elif l==2232:l-=2
            c.edit(o,(l,b,z,r,t,h))

    # Exhibition wing. Let the west block occupy its corner only once.
    # Split the two stacked north skins at the actual bottom of the fins.
    for o,box in c.parts['mus']:
        l,b,z,r,t,h = box
        if box==(-64,-2016,0,436,-672,431):
            c.edit(o,(l,b,z,438,t,430))
        elif l==-64 and b in (-2016,-694) and t in (-1996,-1994,-672):
            c.edit(o,(438,b,z,r,t,155 if b==-694 and z==0 else h))
        elif box==(3235,-650,104,3262,-502,139):
            c.edit(o,(l,b,z,r,t,140))
        elif z in (172,372) and h==z+6 and 'xdu/tube' in o.mats:
            # Mounted fixtures downstairs, suspended fixtures above the cases.
            o.full=True
            for x in (l+17,r-17):
                v = (b+t)//2
                c.put('mus',(x-2,v-2,h,x+2,v+2,184 if z==172 else 410),'iron',True)
    c.put('mus',(1813,270,172,2091,288,199),'so_foyer',sides={4:'silver'})


def _conference(c):
    _heads(c,'hall')
    _glass_base(c,'hall',173)
    for o,box in c.parts['hall']:
        l,b,z,r,t,h = box
        if z==6 and h==184 and b in (6242,6448) and t==b+14:
            # Close only the two 11-HU returns on each side of the building.
            if l==-6704:l=-6715
            if r==-4016:r=-4005
        elif z==15 and h==58 and 'xdu/radiator' in o.mats:
            if l in (-6712,-6714):l=-6715
            if r in (-4008,-4006):r=-4005
        elif z==174 and h in (178,180) and b in (5975,6706):
            u = (l+r)//2
            o.full=True
            c.put('hall',(u-16,b+5,h,u+16,t-5,184),'iron',True)
        elif b in (6960,6963) and t in (6969,6970,6971):
            t=6972  # backing of the projection screen and classroom signage
        elif box==(-7184,8297,173,-3680,8326,192):
            # North metal edge strip lay coplanar with both the flat and
            # curved floors. Keep the outboard edge, not a second floor.
            b=8320
        else:
            continue
        c.edit(o,(l,b,z,r,t,h))


def _theatre(c):
    for o,box in c.parts['act']:
        l,b,z,r,t,h = box
        if b==1003 and t==1025 and h==138:
            if l==-5645:l=-5649
            if r==-4467:r=-4463
        elif b==1942 and t==2348 and h==315 and 'xdu/ws_drape' in o.mats:
            # Behind the curtains, not across the side-stage entrances.
            if l==-5639:l=-5649
            if r==-4473:r=-4463
            h=318
        elif box==(-4058,1076,6,-4038,1392,699):
            l=-4059
            h=704
        elif box==(-6160,1024,318,-4059,2560,338):
            # Project the slab edge slightly beyond the west cladding.
            l-=2
        elif box==(-3922,448,6,-3904,1074,321):
            # The ceiling over the south entrance already spans the wall.
            h=303
            c.put('act',(-3922,1024,303,-3904,1074,321),'ws_actwall')
        else:
            continue
        c.edit(o,(l,b,z,r,t,h))


def _library(c):
    # Upper gallery slabs stop at the insides of the four walls. The exterior
    # was missing the whole perimeter between storeys 2 and 3. Never bridge
    # the two open stairs inside the slab.
    for l,b,r,t in ((-2710,1521,-2694,3055),(-506,1521,-490,3055),
                    (-2694,1521,-506,1537),(-2694,3039,-506,3055)):
        c.put('lib',(l,b,294,r,t,310),'stone',sides={4:'ceiling',5:'floor'})
    for o,box in c.parts['lib']:
        l,b,z,r,t,h = box
        if any(m.startswith('xdu/scare_casement_') for m in o.mats):
            # Two actual mullions behind the 332/672 px bars drawn by
            # contours.frames(). Keep all three open lights in each bay.
            if r-l==240:
                v=b-2 if b<2288 else t+2
                for a in (l+80,l+160):
                    c.put('lib',(a-2,v-2,z,a+2,v+2,h),'iron')
            elif t-b==240:
                u=l-2 if l<-1600 else r+2
                for a in (b+80,b+160):
                    c.put('lib',(u-2,a-2,z,u+2,a+2,h),'iron')
            continue
        if z==6 and h==138 and b in (2178,2384) and t==b+14:
            if l==-2689:l=-2700
            if r==-1747:r=-1746
        elif box==(-1746,2835,186,-1454,2849,282):
            t=2866  # board was 17 HU in front of the stair partition
        elif z==6 and h==105 and b in (1532,3008) and r-l==148:
            # Move only the two short bookcase runs clear of their windows.
            dx=62 if b==1532 else -62
            l+=dx
            r+=dx
        elif box==(-4,1916,0,1394,2564,5):
            # Return shelves were straddling the edge of the circular foyer.
            b,t=1896,2584
            for v in (1913,2567):
                c.put('lib',(397,v-11,5,525,v+11,6),'stone',True,sides={5:'wood'})
        elif z==49 and h==55 and r-l==254 and t-b==30:
            h=56
        elif h in (138,294,608) and r-l==240 and z in (128,283,595):
            o.structural=True
        else:
            continue
        c.edit(o,(l,b,z,r,t,h))
    # Keep the old visibility gap west of the barrier. Move the planting,
    # its ground cover and its trunk hull together onto the same grass strip.
    for o,box in c.parts.get('arena_garden',[]):
        if box==(6950,936,-2,6972,958,123) and set(o.mats)=={HIDE}:
            c.edit(o,(6850,936,-2,6872,958,123))
            for p in c.s.props:
                if p.get('_group')!='arena_garden' or p['kind'] not in ('tree','understory'):continue
                x,y,z=p['origin']
                if x==6961+c.x and y==947+c.y:p['origin']=[x-100,y,z]


def _stadium(c):
    for o,box in c.parts['north_field']:
        l,b,z,r,t,h = box
        if (z==0 and t-b==15 and r-l==96 and h in (89,137,185,233)
                and 'xdu/ws_gold' in o.mats):
            # Meet the last tread (4 HU) and the short open stand (9 HU).
            # Only the two east sections adjoin the latter.
            extra=9 if l>=-3074 else 0
            if b==2181:b,t=b-extra,2200
            if t==4123:b,t=4104,t+extra
            c.edit(o,(l,b,z,r,t,h))
    for o,(l,b,z,r,t,h) in c.parts['finale']:
        if l in (865,1081) and r-l==t-b==6 and z in (27,63,99):
            # Clamp the off-stringer uprights to each side of the camera
            # stairs without narrowing the usable width or moving a can.
            a,A=(l,878) if l==865 else (1074,r)
            c.put('finale',(a,b,z,A,t,z+6),'iron',True)
        if (l,b,z,r,t,h)==(-1906,2503,88,-1826,2528,93):
            c.edit(o,(l,b,z,r,t,95))


def _canopy_lamps(c):
    for o,(l,b,z,r,t,h) in c.parts.get('twin_pools',[]):
        if z==175 and h==182 and r-l==12 and t-b==104:
            # Barrel-vaulted steel roof is at 188-189 HU over each fixture.
            o.full=True
            c.put('twin_pools',(l+3,b+20,h,r-3,t-20,189),'iron',True)


def install(s):
    repairs={2:_arena,3:_conference,6:_theatre,8:_library,15:_stadium}
    old=s.group,s.tier
    try:
        s.tier=0
        for sector in s.ch.sectors:
            if sector not in repairs:continue
            c=_Cut(s,sector)
            repairs[sector](c)
            if sector in (6,15):_canopy_lamps(c)
    finally:
        s.group,s.tier=old
