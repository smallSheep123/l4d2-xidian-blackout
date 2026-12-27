"""Low conference wings, separated red stage volume and accessible court gallery.

The public campus model fixes the two high Ls and the shape of the opening.
The landings, steps and emergency paths are gameplay approximations.
"""
from math import cos,sin,pi
from source import HIDE
from .world import xy,ext
from .living import Front,visual
from .fixtures import rod
from .planar import shaped,beam

LEVEL=192
WEST=641
EAST=705.5
LANDING=444
BOUNDS=ext(636,LANDING,709,469)

def _flights(s):
    """One straight run on each side; keep both ground-level crossings open."""
    flights=[]
    for j,x in [(-1,WEST),(1,EAST)]:
        X,Y=xy(x,434)
        flights.append((X,Y,0,1,168,16,30,12))
        for k in range(16):
            z=12*(k+1)
            v=Y+30*k
            tread=s.box(X-84,v,0,X+84,v+30,z,'stone',
                        sides={2:'arena_riser',5:'arena_tread'},mode='fit',structural=True)
            tread.tread_direction=1
        for i in (-1,1):
            a=X+i*90
            # Reinforced stair cheeks and sloping steel handrail.
            for k in range(4):
                v=Y+120*k
                s.box(a-6,v,0,a+6,v+120,48*(k+1),HIDE,structural=True)
            for dx in (-7,7):
                q=((a+dx,Y,0),(a+dx,Y+480,0),(a+dx,Y+480,209),(a+dx,Y,17))
                s.facet(q if dx<0 else q[::-1],'so_pier')
            s.facet(((a-7,Y,17),(a-7,Y+480,209),(a+7,Y+480,209),(a+7,Y,17)),'so_pier')
            for k in range(5):
                v=Y+119*k
                visual(s,a-2,v,48*k+15,a+2,v+4,48*k+52,'silver')
            for h in (34,52):rod(s,(a,Y,h),(a,Y+480,h+192),2.2,'silver')
        s.entrance('会议中心'+('西' if j<0 else '东')+'梯下口',x,428.5,90)
        s.pools.append((X,Y+288,249,(93,101,101),314))
    return flights

def _segments():
    # Orthogonal collision strips are sampled on the inside of the rail.
    # Ellipse chords are independently rendered, leaving no stepped wall.
    for i in range(25):
        a=pi*(1-i/24)
        yield xy(673.5+18.5*cos(a),444+16.75*sin(a))

def _opening(s):
    """A real opening over the court. The covered cross-aisle runs north of it."""
    points=list(_segments())
    voids=[]
    y0=LANDING*48
    top=469*48
    for i,((x,y),(u,v)) in enumerate(zip(points,points[1:])):
        floor_y=(y+v)//2
        voids.append((x,y0,u,max(y,v)))
        shaped(s,[(x,y),(u,v),(u,top),(x,top)],173,LEVEL)
        beam(s,(x,y),(u,v),14,LEVEL,238)
        def slab(z,m,below=False):
            q=((x,y,z),(x,top,z),(u,top,z),(u,v,z))
            s.facet(q[::-1] if below else q,m)
        def side(z,h,m,back=False):
            q=((x,y,h),(u,v,h),(u,v,z),(x,y,z))
            s.facet(q,m)
            if back:s.facet(q[::-1],m)
        slab(173,'ceiling',True)
        slab(LEVEL,'so_walk')
        side(173,200,'nic_bronze',True)
        side(200,237,'so_blueglass',True)
        side(237,241,'silver',True)
        side(241,359,'scare_so_framed')
        side(359,384,'so_blueglass',True)
        side(384,409,'nic_bronze',True)
        slab(384,'ceiling',True)
        slab(409,'so_pier')
        # The floor is open over the north approach, with dark glass flanks.
        if i not in (10,11,12,13):
            side(5,173,'so_blueglass')
            s.facet(((u,v,173),(x,y,173),(x,y,5),(u,v,5)),'so_foyer')
            beam(s,(x,y),(u,v),17,0,173)
        if i%3==1:
            X,Y=(x+u)//2,floor_y+47
            if i not in (10,13):
                s.box(X-12,Y-12,0,X+12,Y+12,173,'so_pier')
            visual(s,X-14,Y+62,379,X+14,Y+147,384,'tube')
            s.pools.append((X,Y+93,328,(78,94,102),342))
    return voids

def gallery(s):
    L,B,R,T=BOUNDS
    title='网安大楼'
    # Continuous return over the north gate. White stone nosing surrounds
    # bronze mullions; the lower storey opens beneath the central span.
    s.site(title,636,444,709,469,409,z=173)
    stairs=_flights(s)
    voids=_opening(s)
    s.upper.append(dict(bounds=BOUNDS,z=LEVEL,stairs=stairs,voids=voids,_group='hall',_tier=0))
    for j,l,r,X in [(-1,L,655*48,WEST*48),(1,692*48,R,EAST*48)]:
        s.box(l,B,173,r,T,LEVEL,'nic_bronze',sides={4:'ceiling',5:'so_walk'},structural=True)
        s.box(l,B,384,r,T,409,'nic_bronze',sides={4:'ceiling',5:'so_pier'})
        # Stair recesses interrupt the bronze apron, including the railing.
        for a,b in ((l,X-90),(X+90,r)):
            s.box(a,B,LEVEL,b,B+16,384,'so_blueglass',structural=True)
        s.box(X-90,B,348,X+90,B+14,384,'nic_bronze')
        xedge=l if j<0 else r-16
        s.box(xedge,B,LEVEL,xedge+16,T,384,'so_blueglass',structural=True)
        for Y in range(B+82,T-100,376):
            X0=l+50 if j<0 else r-50
            s.box(X0-17,Y-17,0,X0+17,Y+17,173,'so_pier')
            visual(s,X-66,Y-9,379,X+66,Y+9,384,'tube')
            s.pools.append((X,Y,329,(87,95,100),389))
        # Stair landings join the long aisle through the two side foyers.
        u=(l+r)//2
        s.box(u-23,B+342,LEVEL,u+23,B+388,384,'so_pier',structural=True)
        for y in (T-399,T-209):
            s.prop('bench','models/props_urban/bench001.mdl',xedge-j*68,y,LEVEL,0 if j<0 else 180)
        s.prop('bin','models/props_street/trashbin01.mdl',xedge-j*66,T-526,LEVEL,90)
        # Small rising mechanical rooflights, visible from the upper wings.
        visual(s,u-66,T-263,409,u+66,T-122,448,'nic_screen',sides={5:'so_rib'})
        # Work from the inside face of the 16 HU solid glass wall.
        # The two gallery wings have opposite outside edges.
        wall=Front(s,xedge+(16 if j<0 else 0),(T+B)//2,1 if j<0 else 0)
        wall.box(-512,-8,LEVEL,-33,0,232,'nic_ceramic',decor=True)
        for i,a in enumerate((-421,-279,-137)):
            wall.box(a-59,-9,250,a+59,0,321,'iron',decor=True)
            wall.skin(a-55,-10,253,a+55,318,f'so_relief{i}')
        # Local reading counter and a row of shallow relief panels, without
        # inventing rooms or posting a fictional directory.
        for a in (u-126,u+108):
            s.box(a-23,T-73,LEVEL,a+23,T-21,372,'birch')
            visual(s,a-17,T-75,211,a+17,T-71,362,'nic_screen')
        desk=Front(s,u,T-106,2)
        desk.kiosk(0,0,LEVEL)
    s.box(L,T-16,LEVEL,R,T,384,'so_blueglass',structural=True)
    s.box(L,T-23,384,R,T+6,413,'nic_bronze')
    s.box(L,T-23,173,R,T+6,LEVEL,'nic_bronze')
    # Two links to the west and east courtyards; keep the main gate open.
    for l,r in ((636,652),(693,709)):
        s.block(title,l,469,r,471,409,'so_blueglass',z=173,roof='so_pier')
    for j in (-1,1):
        u=(673+j*14)*48
        a=u-158; b=u+158
        s.box(a,T-51,LEVEL,b,T-18,231,'birch')
        s.box(a-4,T-56,231,b+4,T-16,235,'stone')
        for dx in (-121,119):
            s.prop('chair','models/props_interiors/chair_cafeteria_atrium.mdl',u+dx,T-81,LEVEL,91)
    # Large through-opening below the curved lobby, with slender supports
    # clear of the E-W crossing and the old north door's centre line.
    for X in (664*48,683*48):
        for Y in (463*48,468*48):
            s.box(X-25,Y-25,0,X+25,Y+25,173,'so_pier')
            s.pools.append((X,Y,133,(80,81,75),329))
    # A split crescent lawn in the opening. The broad strip between the
    # halves remains walkable from the high north portal to the auditorium.
    def lawn(i,j,r):
        return (*xy(673.5+j*r*18.5*cos(i*pi/24),444+r*16.75*sin(i*pi/24)),9)
    for j in (-1,1):
        for i in range(9):
            for a,b,m in ((.64,.9,'grass'),(.90,.94,'so_pier')):
                q=(lawn(i,j,a),lawn(i+1,j,a),lawn(i+1,j,b),lawn(i,j,b))
                s.facet(q if j>0 else q[::-1],m)
        for i in (4,6,8):
            s.prop('bush','models/props_foliage/shrub_small.mdl',*lawn(i,j,.77),i*45)
    # Wing connections follow the different curves on either side of
    # the open lawn. The two ground approaches are left entirely separate.
    for a,b in ((650,655),(693,699)):
        s.block(title,a,441,b,444,393,'so_blueglass',z=224,roof='so_pier')
        s.box(a*48,441*48,0,b*48,444*48,224,'so_foyer',structural=True)
    s.look('会议中心 · 弧廊内庭',673,464,-92,LEVEL)
    s.look('会议中心 · 西梯上平台',645,455,26,LEVEL)
    s.look('会议中心 · 东梯望内院',700,456,153,LEVEL)

def _swept_wing(s):
    """Two concave setbacks widen towards the support of the red skylight."""
    sections=[(640,404,423),(643,403.7,423.4),(646,402.8,424.4),(649,401.4,426),
              (651,399.7,427.6),(653,397.3,429.9),(654,394.7,432.2)]
    for (u,a,b),(v,c,d) in zip(sections,sections[1:]):
        A,B,C,D=xy(u,a),xy(v,c),xy(v,d),xy(u,b)
        shaped(s,(A,B,C,D),224,499)
        s.facet([(*p,499) for p in (A,D,C,B)],'so_pier')
        s.facet([(*p,224) for p in (A,B,C,D)],'ceiling')
        for X,Y in [(A,B),(C,D)]+([(B,C)] if v==654 else []):
            for z,h,m in [(224,241,'nic_bronze'),(241,345,'so_blueglass'),
                          (345,367,'nic_bronze'),(367,477,'so_blueglass'),
                          (477,499,'nic_bronze')]:
                s.facet(((*X,h),(*Y,h),(*Y,z),(*X,z)),m)
    s.site('网安大楼',640,398,654,427,499,z=224)
    for a,b in ((650,403),(652,409)):
        x,y=xy(a,b)
        s.box(x-19,y-19,0,x+19,y+19,224,'so_pier')

def auditorium(s):
    """Separate the tall red stage from the west arm. Its curved lightwell
    sits above the low return, with a passage instead of a tall west bridge."""
    title='网安大楼'
    s.block(title,610,404,640,423,193,'so_blueglass')
    stage=(610,404,640,423)
    L,B,R,T=ext(*stage)
    s.block(title,*stage,961,'so_redwall',z=193,roof='so_pier')
    for y in (B,T-11):visual(s,L,y,961,R,y+11,1003,'nic_siding')
    for x in (L,R-11):visual(s,x,B,961,x+11,T,1003,'nic_siding')
    visual(s,L+94,B+78,961,L+164,T-308,1015,'nic_screen')
    visual(s,L+164,B+78,961,L+662,B+141,1015,'nic_screen')
    # Low swept roof below a semicircular clerestory.
    _swept_wing(s)
    s.block(title,640,405,645,423,223,'so_blueglass')
    def arch(i,side):
        a=pi*i/16
        return (R+54+side*342,round(B+439+304*cos(a),4),round(499+247*sin(a),4))
    for i in range(16):
        s.facet((arch(i,0),arch(i+1,0),arch(i+1,1),arch(i,1)),'so_redwall')
        for j in (0,1):
            q=(arch(i,j),arch(i+1,j),(R+54+j*342,B+439,499))
            s.facet(q[::-1] if j else q,'nic_siding')
    # Inclined access cover on the auditorium's south approach.
    a,b=xy(609,403)
    c,d=xy(639,399)
    roof=((a,b,385),(c,b,385),(c,d,274),(a,d,274))
    s.facet(roof,'so_rib')
    s.facet(roof[::-1],'ceiling')
    for X in (a+42,a+571,c-46):
        s.box(X-17,d+12,0,X+17,d+46,285,'so_pier')
        rod(s,(X,d,269),(X,b,380),8,'nic_bronze')
    # Inside-wall fins around the western open court.
    for X in range(L+62,R-45,119):
        visual(s,X,T,4,X+12,T+18,190,'nic_bronze')
    s.look('会议中心 · 西侧红色厅体',633,434,-123)
