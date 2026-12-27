"""Book stacks, reading bays and teaching spaces. Coordinates are local HU.

The original floor plates, openings, stairs and task positions are retained.
Room furnishings are interpretations for play, not a surveyed seating plan.
"""
from source import HIDE

from .academic_stacks import fill
from .classroom_depth import _Frame, _laptop, _open


def _trim(s,l,b,z,r,t,h,key):
    o=s.box(l,b,z,r,t,h,key)
    o.visual_only=o.full=True


def _solid(s,l,b,z,r,t,h):
    s.box(l,b,z,r,t,h,HIDE,structural=True)


def _item(s,k,m,x,y,z,yaw=0):
    path=('models/props/' if m.startswith('cs_office/') else 'models/props_')+m+'.mdl'
    s.prop(k,path,x,y,z,yaw)


def _chair(s,x,y,z,yaw,office=False):
    m='interiors/chair_office2' if office else 'interiors/chair_cafeteria_atrium'
    _item(s,'chair',m,x,y,z,yaw)
    _solid(s,x-12,y-12,z,x+12,y+12,z+(40 if office else 37))


def _terminal(s,x,y,z,side):
    """Y facing. Keyboard and mouse are on the operator's side."""
    _item(s,'monitor','interiors/computer_monitor',x,y-7*side,z,side*90)
    _item(s,'keypad','c17/computer01_keyboard',x,y+7*side,z,side*90)
    _item(s,'mouse','cs_office/computer_mouse',x-19*side,y+7*side,z)


def _range(s,x,b,z,n,counts):
    """Opposed open bays, a steel cap and wood end cheeks. Real end turns."""
    t=b+64*n
    _solid(s,x-19,b-2,z,x+19,t+2,z+98)
    for a in (b-2,t):
        _trim(s,x-18,a,z,x+18,a+2,z+96,'wr_oak')
        for u in (x-17,x+15):
            _trim(s,u,a-1 if a<b else a,z+4,u+2,a+2 if a<b else a+3,z+94,'wc_metal')
    _trim(s,x-19,b-2,z+96,x+19,t+2,z+98,'wc_metal')
    for k in range(n):
        for d in (-1,1):
            fill(s,x+9*d,b+32+64*k,z,180 if d<0 else 0,counts)
    counts['cross_ranges']+=1


def _long_table(s,x,y,z,places,counts,lit=False):
    """Individual reading spaces either side of one shared light rail.
    Trestles and the central cable tray sit behind the readers' knees.
    """
    L=32*places
    _solid(s,x-L,y-26,z,x+L,y+26,z+32)
    _trim(s,x-L,y-26,z+29,x+L,y+26,z+32,'wr_oak')
    _trim(s,x-L+5,y-6,z+21,x+L-5,y+6,z+29,'wc_metal')
    for u in (x-L+4,x+L-8,x-2):
        _trim(s,u-1,y-22,z,u+5,y+22,z+2,'iron')
        _trim(s,u,y-17,z+2,u+4,y+17,z+29,'wc_metal')
    _trim(s,x-L+4,y-2,z+32,x+L-4,y+2,z+47,'sage')
    _trim(s,x-L+4,y-3,z+47,x+L-4,y+3,z+49,'wc_metal')
    _solid(s,x-L+4,y-2,z+32,x+L-4,y+2,z+49)
    for i in range(places):
        u=x-L+32+64*i
        for d in (-1,1):
            offset=6 if (i+d)%4==0 else -2
            _chair(s,u+offset,y+d*(42+abs(offset)),z,-d*90+offset*2)
        if not i:
            _open(_Frame(s,u,y-14,4,z+32),'red',True)
        if i==places-1:
            _laptop(_Frame(s,u+7,y+15,174,z+32),not lit)
        if i==1:
            _item(s,'shelfbooks','interiors/books01',u,y+13,z+32)
            _item(s,'mug','cs_office/coffee_mug',u+18,y-17,z+32)
        if i==2:
            _item(s,'file','interiors/clipboard01',u+6,y-16,z+32,-14)
        if i%2:continue
        u+=32
        for p in (u-34,u+34):
            _trim(s,p-1,y-1,z+49,p+1,y+1,z+59,'iron')
        _trim(s,u-43,y-5,z+59,u+43,y+5,z+62,'wc_metal')
        for d in (-3,3):
            _trim(s,u-40,y+d-1,z+58,u+40,y+d+1,z+59,'tube' if lit else 'silver')
        if lit:s.pools.append((u,y,z+56,(54,60,53),108))
    counts['reading_places']+=places*2


def _counter(s,x,y,z,counts):
    """Walk-in lending desk. Its staff opening looks onto the old register.
    The two wings enclose the workstations; both ends of the public aisle
    stay open. The slatted canopy is suspended from the slab at z=294.
    """
    for l,b,r,t in ((x-186,y,x+186,y+44),
                    (x-186,y+44,x-150,y+166),(x+150,y+44,x+186,y+166)):
        _solid(s,l,b,z,r,t,z+38)
        _trim(s,l+3,b+3,z,r-3,t-3,z+5,'wc_plinth')
        _trim(s,l+1,b+1,z+5,r-1,t-1,z+35,'wr_oak')
        _trim(s,l,b,z+35,r,t,z+38,'birch')
    for u in range(x-184,x+184,46):
        _trim(s,u,y,z+6,u+44,y+1,z+33,'wc_return')
    for u in (x-99,x+99):
        _terminal(s,u,y+22,z+38,1)
        _chair(s,u+5,y+69,z,-84,True)
    _item(s,'printer','interiors/printer',x+168,y+83,z+38,180)
    _item(s,'file','interiors/clipboard01',x+169,y+128,z+38,18)
    _item(s,'shelfbooks','interiors/books02',x-162,y+80,z+38,-90)
    _item(s,'shelfbooks','interiors/books01',x-162,y+104,z+38,-90)
    _item(s,'landline','interiors/phone',x-167,y+57,z+38)
    _open(_Frame(s,x,y+22,193,z+38),'seat')
    # Canopy with gaps. Leave views to the stair landing below it.
    for u in (x-156,x-53,x+53,x+156):
        for a in (y+4,y+60):
            _trim(s,u-1,a-1,z+116,u+1,a+1,z+140,'iron')
        _trim(s,u-2,y,z+112,u+2,y+64,z+116,'wc_metal')
    for i in range(8):
        a=y+8*i
        _trim(s,x-182,a,z+106,x+182,a+4,z+112,'wr_oak')
    for u in (x-99,x+99):
        _trim(s,u-40,y+29,z+103,u+40,y+38,z+106,'iron')
        _trim(s,u-37,y+30,z+102,u+37,y+37,z+103,'tube')
        s.pools.append((u,y+33,z+100,(60,59,48),122))
    counts['circulation_desks']+=1


def _entry_stacks(s,counts):
    """Complete the *backs* of the pre-existing ranges on the approach.
    The old western passage went between two blank wooden backs. Preserve
    the gaps beside the stair by widening each range on its blind side only.
    """
    for x,b,d in ((-2456,2490,1),(-2262,2502,-1),(-2068,2490,1),
                  (-1132,2490,-1),(-938,2502,1),(-744,2490,-1)):
        t=b+192
        old=(x-9,b,154,x+9,t,245)
        case=next(o for o in s.boxes if o.group=='lib' and o.b==old)
        a=x-9*d
        case.b=(a-18,b-1,154,a+18,t+1,252)
        for k in range(3):
            fill(s,x-18*d,b+32+64*k,154,180 if d>0 else 0,counts)
        for y in (b-1,t):
            _trim(s,a-18,y,154,a+18,y+1,250,'wr_oak')
            v=y-1 if y<b else y+1
            _trim(s,a-15,v,219,a+15,v+1,222,'wc_metal')
            _trim(s,a-12,v,222,a+12,v+1,228,'birch')
        _trim(s,a-18,b-1,250,a+18,t+1,252,'wc_metal')
        counts['paired_ranges']+=1


def _library(s,counts):
    s.group,s.tier='lib',2
    # Ground floor: opposite stack rooms, each with two cross aisles.
    # The two other cells take long work tables beside their existing pairs.
    for x in (-2520,-2310,-2100):_range(s,x,2608,6,4,counts)
    for x in (-1260,-1050,-840):_range(s,x,1706,6,4,counts)
    for x,y in ((-2414,1775),(-1994,1775),(-1206,2798),(-786,2798)):
        _long_table(s,x,y,6,4,counts,x in (-2414,-786))
    _entry_stacks(s,counts)
    # Offset toward the east, leaving the diagonal from the west entrance
    # through the existing open stacks to the north stair unobstructed.
    _counter(s,-1520,2456,154,counts)
    _long_table(s,-1600,2012,154,6,counts,True)
    # Two open work bays behind the partitions around the return desk.
    # The central crossing, stair and queue remain free on the third floor.
    _long_table(s,-2512,2696,310,2,counts,True)
    _long_table(s,-688,1880,310,2,counts)
    # The reading pockets grow out of the two existing return walls.
    # Do not panel off either end of the main circulation hall.
    _screen(s,-2590,2558,310,231,140,counts)
    _lintel(s,-2694,2558,310,104,140)
    _screen(s,-841,2018,310,231,140,counts,door=-1)
    _lintel(s,-610,2018,310,104,140)
    # The upper hall is for quiet consultation. Preserve the long view down
    # the centre and the north-south route between the short partitions.
    for x in (-1820,-1380):_range(s,x,2160,466,4,counts)


def _screen(s,x,y,z,span,height,counts,along_y=False,door=0):
    """A framed clerestory above an open observation slot. The solid rails
    and actual uprights also stop shots; there is no invisible glass brush.
    One open leaf lies back against the last bay, clear of the passage.
    """
    def piece(l,b,h,r,t,H,key,blocking=False):
        if along_y:
            q=x+b,y+l,z+h,x+t,y+r,z+H
        else:
            q=x+l,y+b,z+h,x+r,y+t,z+H
        if blocking:
            o=s.box(*q,key,structural=True)
            o.full=True
        else:
            _trim(s,*q,key)
    # A lower sill at the broadcasting desk exposes the mixing board.
    sill=39 if s.group=='d' else 48
    piece(0,-5,0,span,5,sill,'wc_return',True)
    piece(0,-6,0,span,-5,6,'wc_plinth')
    piece(0,5,0,span,6,6,'wc_plinth')
    piece(0,-7,sill,span,7,sill+2,'wr_oak')
    piece(0,-5,94,span,5,height,'wc_lime310' if z==310 else 'wc_return',True)
    piece(0,-6,91,span,6,94,'wc_metal')
    n=max(2,round(span/65))
    for i in range(n+1):
        p=round(i*(span-4)/n)
        piece(p,-4,sill+2,p+4,4,91,'iron',True)
    if door:
        # Positive end is the hinge jamb. A long observation cut-out and
        # two rails are built into the opened wooden door.
        def leaf(l,b,h,r,t,H,key='wr_oak',blocking=False):
            a,c=sorted((door*b,door*t))
            piece(span-4+l,a,h,span-4+r,c,H,key,blocking)
        leaf(0,0,0,4,10,104,'wc_metal',True)
        leaf(-48,8,1,0,11,48,blocking=True)
        leaf(-48,8,48,-38,11,91)
        leaf(-7,8,48,0,11,91)
        leaf(-38,8,81,-7,11,91)
        leaf(-47,11,4,-1,12,12,'wc_metal')
        leaf(-44,11,36,-41,14,39,'silver')
        leaf(-45,14,37,-34,15,39,'silver')
        for h in (10,72):leaf(-1,11,h,1,12,h+9,'iron')
        counts['swing_leaves']+=1
    counts['screens']+=1


def _lintel(s,x,y,z,span,height,along_y=False):
    """Connect the wall heads over a real, unobstructed 100-HU opening."""
    def box(l,b,h,r,t,H,key,solid=False):
        q=(x+b,y+l,z+h,x+t,y+r,z+H) if along_y else (x+l,y+b,z+h,x+r,y+t,z+H)
        if solid:
            o=s.box(*q,key,structural=True)
            o.full=True
        else:_trim(s,*q,key)
    box(0,-5,104,span,5,height,'wc_lime310' if z==310 else 'wc_return',True)
    box(0,-7,100,span,7,104,'wc_metal')
    for u in (0,span-3):
        box(u,-7,0,u+3,7,100,'wc_metal',True)


def _bench(s,x,y,z,stations,counts,side=1,lab=False):
    """Tied metal-leg rails and a raised service chase at the wall edge."""
    L=32*stations
    _solid(s,x-L,y-21,z,x+L,y+21,z+33)
    _trim(s,x-L,y-21,z+30,x+L,y+21,z+33,'birch')
    for j in range(0,stations+1,2):
        u=x-L+4+round(j*(2*L-8)/stations)
        for v in (y-16,y+16):
            _trim(s,u-2,v-2,z,u+2,v+2,z+30,'wc_metal')
        _trim(s,u-2,y-14,z+24,u+2,y+14,z+30,'iron')
    v=y-18*side
    _trim(s,x-L+1,v-2,z+7,x+L-1,v+2,z+30,'wc_return')
    _trim(s,x-L,v-2,z+33,x+L,v+2,z+41,'wc_metal')
    for j in range(stations):
        u=x-L+32+j*64
        if lab and j%2:
            _scope(s,u,y,z+33,side)
        else:
            _terminal(s,u,y,z+33,side)
        _chair(s,u+(5 if j==1 else -2),y+side*(41 if j else 54),z,
               -side*90+(13 if not j else 0),True)
    counts['lab_places']+=stations


def _scope(s,x,y,z,side):
    """A benchtop oscilloscope with separate bevel, knobs and probes."""
    f=_Frame(s,x,y,-90+side*90,z)
    for u in (-12,10):f.box(u,-10,0,u+2,4,1,'iron')
    f.box(-14,-12,1,14,6,17,'wc_metal')
    f.box(-13,6,2,3,6.6,16,'iron')
    f.box(-12,6.6,3,2,6.8,15,'wc_smoke')
    for u in (6,10):
        for v in (5,10,14):
            f.lathe(u,6,v,[(0,1.2,'iron'),(1.7,1.2,'wc_return')],8)
    for j in range(5):
        f.box(6,-10+2.2*j,17,11,-9+2.2*j,17.08,'iron')
    for sign in (1,-1):
        path=((7+sign*2,6,3),(9+sign*2,9,1),(11+sign*4,13,.4),
              (16+sign*3,14,.4),(20+sign*3,9,.4),(22+sign*3,3,.4))
        for a,b in zip(path,path[1:]):f.bar(a,b,.36,'black',4)
        f.bar(path[-1],(22+sign*3,-5,.6),.68,'red' if sign>0 else 'iron',6)


def _teaching(s,counts):
    s.group,s.tier='a',1
    # Second row facing the board in the small upper-right teaching room.
    # Leave both the short landing and the east-west hall intact.
    _bench(s,-4610,272,6,4,counts,-1)
    s.group,s.tier='b',1
    # The two broad sides of the third-floor auditorium have different
    # uses. The west one is a screened waiting bay, not a second lecture.
    _screen(s,-808,-1600,310,199,140,counts,door=1)
    for i in range(4):
        u=-778+45*i
        _item(s,'lobby','interiors/chairlobby01',u,-1566,310,90)
        _solid(s,u-17,-1583,310,u+17,-1549,354)
    _screen(s,851,-1370,310,184,140,counts,door=-1)
    _bench(s,943,-1412,310,2,counts,-1)
    for p in (873,939):
        _item(s,'filegroup','interiors/file_cabinet1_group',p,-1346,310,90)
        _solid(s,p-31,-1359,310,p+31,-1333,373)
    s.group,s.tier='c',1
    # Walk-up copying and binding desk between the existing front desks
    # and the rear machines. The paper receiving slot faces the hall.
    x,y,z=4398,341,6
    _trim(s,x-102,y-18,z,x+102,y+18,z+5,'wc_plinth')
    _trim(s,x-106,y-19,z+5,x+106,y+19,z+35,'wc_metal')
    _trim(s,x-108,y-20,z+35,x+108,y+20,z+38,'birch')
    _solid(s,x-108,y-20,z,x+108,y+20,z+38)
    for d in (-1,1):
        _item(s,'printer','interiors/printer',x+d*76,y,z+38,-90)
        for h in (12,26):
            u=x+d*72
            _trim(s,u-28,y-20,z+h-4,u+28,y-19,z+h+4,'wc_return')
            _trim(s,u-7,y-21,z+h+1,u+7,y-20,z+h+2,'iron')
    _item(s,'landline','interiors/phone',x+42,y,z+38,-90)
    _item(s,'file','interiors/clipboard01',x-22,y-3,z+38,9)
    _item(s,'filebox','cs_office/file_box',x+13,y,z+38,2)
    counts['copy_desks']+=1


def _studio(s,counts):
    """A listening room in D and a serviceable electronics lab in F."""
    s.group,s.tier='d',1
    # Short control room. The engineer has a view through the open window.
    # A 130-HU break leads round the desk and both ends can be bypassed.
    _screen(s,-5940,459,206,296,187,counts,door=-1)
    _screen(s,-5514,459,206,206,187,counts)
    _lintel(s,-5644,459,206,130,187)
    _screen(s,-5935,464,206,130,187,counts,along_y=True)
    for x in (-5898,-5685):
        _item(s,'case','fairgrounds/anvil_case_casters_64',x,506,206,-90)
        _solid(s,x-32,490,206,x+32,522,241)
        _item(s,'speaker','fairgrounds/monitor_speaker',x,506,241,90)
    _solid(s,-5859,489,206,-5724,537,242)
    _trim(s,-5859,489,238,-5724,537,242,'wr_oak')
    for x in (-5855,-5731):
        _trim(s,x,490,206,x+4,535,238,'wc_metal')
    _trim(s,-5851,491,211,-5731,495,238,'iron')
    f=_Frame(s,-5801,510,180,242)
    # An unpowered sound console with raised channel faders, no use prompt.
    f.box(-32,-16,0,32,14,3,'iron','wc_metal')
    for i in range(12):
        u=-28+5*i
        f.box(u-0.45,-14,3,u+.45,1,3.15,'black')
        h=-11+(i*7)%10
        f.box(u-1.55,h,3.15,u+1.55,h+2.4,4.5,'red' if i>9 else 'birch')
        for v in (5,10):f.lathe(u,v,3,[(0,1.25,'black'),(1.7,1.2,'silver')],6,vertical=True)
    _terminal(s,-5751,511,242,1)
    _chair(s,-5789,561,206,-87,True)
    f=_Frame(s,-5845,515,0,242)
    f.lathe(0,0,0,[(0,5,'iron'),(1,4,'iron'),(2,2,'iron')],10,vertical=True)
    f.bar((0,0,2),(0,0,15),.78,'wc_metal',6)
    f.bar((0,0,15),(8,8,22),.78,'wc_metal',6)
    f.bar((8,8,22),(12,12,24),1.9,'black',8)
    # Record cabinets and a guest position, outside the task/medkit strip.
    for x in (-5468,-5402):
        _item(s,'filegroup','interiors/file_cabinet1_group',x,492,206,90)
        _solid(s,x-31,479,206,x+31,505,269)
    _item(s,'workdesk','office/desk_01',-5415,616,206,-90)
    _solid(s,-5466,597,206,-5364,635,238)
    _item(s,'file','interiors/clipboard01',-5419,612,238,2)
    _chair(s,-5415,572,206,90,True)
    counts['broadcast_booths']+=1
    s.group,s.tier='f',1
    _bench(s,1724,244,6,6,counts,1,True)
    _bench(s,2690,878,6,6,counts,-1,True)


def _seminars(s,counts):
    s.group,s.tier='g',1
    # G: the seats face the boards on the outer edges. Both leave a wide
    # central aisle. Split the two classrooms from the stair landing while
    # leaving the diagonal between the landings and the south cache open.
    # Set the ends back 80 HU from the first and last rows. The return
    # by the north stair is intentionally truncated: it must not force
    # the approach down the narrow strip behind a desk or behind a wall.
    # The separate flights to 4F–7F are approached laterally at Y -2651
    # and -3237. Frame these as two additional openings, not dead corners.
    _screen(s,616,-2882,310,176,140,counts,along_y=True)
    _screen(s,992,-3182,310,185,140,counts,along_y=True,door=-1)
    _lintel(s,616,-2706,310,86,140,along_y=True)
    _lintel(s,992,-3268,310,86,140,along_y=True)
    for u,v in ((616,-2615),(992,-3273)):
        s.box(u-5,v-5,310,u+5,v+5,450,'wc_metal',structural=True).full=True
    _screen(s,992,-2882,310,176,140,counts,along_y=True)
    _lintel(s,992,-2997,310,115,140,along_y=True)
    _lintel(s,504,-2615,310,107,140)
    _lintel(s,997,-3273,310,99,140)
    for x in (128,1096):
        _screen(s,x,-2615,310,376,140,counts,door=-1 if x==128 else 0)
        _screen(s,x,-3273,310,376,140,counts)
    # Xinyuan II: the reading room is on the opposite side from the
    # computer lab. Both existing corridor doorways stay free.
    s.group,s.tier='xy2',1
    _long_table(s,1150,3658,6,6,counts,True)
    _bench(s,236,4521,6,6,counts,-1,True)


def furnish(s,counts):
    {7:_teaching,8:_library,9:_studio,10:_seminars}[s.chapter](s,counts)
