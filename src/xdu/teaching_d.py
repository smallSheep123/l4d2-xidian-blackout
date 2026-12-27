"""D's eastern pair, at grade. The teaching fit-outs are gameplay estimates.

The real D205 photographs inform the green seats, multiple sliding boards,
drop screen and ceiling lights. No authenticated room plan exists for either
of these new rooms, so neither is given a room number or presented as D205.
"""
from .world import xy,ext
from .teaching_forms import side,trim,lit
from .fixtures import bench,hull,prop,rod
from roomlife import _Room
from lectures import bank


def _doors(s,l,y,r,centres):
    """Flush floor with framed openings. A solid wall is never used as a door."""
    cursor=l
    for c in centres:
        s.box(cursor,y,0,c-72,y+18,194,'inside',structural=True)
        s.box(c-72,y,128,c+72,y+18,194,'stone',structural=True)
        side(s,2,y,c-69,c+69,133,170,'ed_cold')
        for a in (c-76,c+76):
            trim(s,a-5,y-6,6,a+5,y+22,136,'iron',(0,1,2,3))
        trim(s,c-82,y-8,126,c+82,y+24,134,'iron')
        cursor=c+72
    s.box(cursor,y,0,r,y+18,194,'inside',structural=True)


def _side(s,x,b,t,sign):
    """Paired deep windows, two rows of lights, and a separate side exit."""
    q=x+sign*18
    l,r=sorted((q,x))
    f=int(sign>0)
    # The side exit is set back from the front of the stage. Its approach
    # crosses the side aisle, never a bank of seats.
    b+=18
    v=t-180
    for a,A in ((v+130,t),(b,b+21),(v-24,v)):
        s.box(l,a,0,r,A,194,'stone',structural=True)
    s.box(l,v,132,r,v+130,194,'iron',structural=True)
    # An open 82 HU reveal with a recessed head and 24 HU sill.
    a,A=b+21,v-24
    s.box(l,a,0,r,A,55,'brick',sides={1-f:'inside'},structural=True)
    s.box(l,a,137,r,A,194,'brick',sides={1-f:'inside'},structural=True)
    trim(s,l-6,a,50,r+6,A,56,'silver',(0,1,5))
    trim(s,l-7,a,135,r+7,A,142,'iron',(0,1,4))
    for j in (1,2,3):
        u=a+round((A-a)*j/4)
        s.box(l,u-9,55,r,u+9,137,'stone',structural=True)
    trim(s,l+5,a,114,r-5,A,120,'iron',(0,1,4))
    for j in (.255,.745):
        u=round(a+(A-a)*j)
        L,R=sorted((x,x-sign*10))
        trim(s,L,u-79,14,R,u+79,48,'silver',(2,3,5))
        side(s,1-f,x-sign*10,u-79,u+79,14,48,'ed_rad')
    # Short steel brackets carry a round track. The gathered fabric
    # hangs room-side of the projecting lintel, clear of the head beam.
    rail=x-sign*13
    rod(s,(rail,a,159),(rail,A,159),1.5,'silver',8)
    for u in (a+13,A-13):
        rod(s,(x,u,160),(rail,u,160),1.8,'iron',6)
        L,R=sorted((x-sign*7,x-sign*20))
        fabric='drpgray' if f else 'drpblue'
        trim(s,L,u-13,57,R,u+13,155,fabric,(0,1,2,3,4,5))
        for j in (-9,0,9):
            rod(s,(rail,u+j,155),(rail,u+j,159),1.2,'silver',5)
            X=x-sign*20
            rod(s,(X,u+j,57),(X,u+j,155),2,fabric,5)


def _lecture(s,x,b,t):
    room=_Room(s,x,b,6,1)
    # Stage, teacher's cabinet and two sets of sliding chalkboards. The screen
    # hides the right panel. A thin rail is visible below the board.
    s.pave(x-308,t-116,6,x+308,t,16,'deck')
    s.box(x-187,t-102,16,x-66,t-42,58,'wood',
          sides={2:'podium',5:'deskwhite'},mode='fit',structural=True)
    prop(s,'books','interiors/books02',x-160,t-80,58,17)
    prop(s,'monitor','interiors/computer_monitor',x-101,t-57,58,90)
    # The stage runs right up to the wall. Keep the screen, blackboard
    # and tray nested within the last 14 HU, with no gap under the paint.
    for q in (x-205,x+205):
        trim(s,q-201,t-6,54,q+201,t,165,'iron',(0,1,2,4,5))
        side(s,2,t-5,q-196,q+196,57,161,'blackboard')
    trim(s,x-410,t-13,49,x+411,t,54,'silver',(0,1,2,4,5))
    trim(s,x+71,t-14,156,x+337,t-7,168,'iron')
    trim(s,x+83,t-11,66,x+328,t-9,156,'plaster',(0,1,2,4))
    trim(s,x+81,t-13,63,x+330,t-8,67,'iron')
    for j in range(6):
        for offset in (-274,0,274):
            bank(room,offset,131+j*66,8,174,'green')
    prop(s,'clipboard','interiors/clipboard01',x+251,b+196,36,-23)
    prop(s,'books','interiors/books02',x-272,b+392,36,5)
    s.look('D 楼东侧 · 绿背排椅和双板讲台',x/48-2.86,(b+72)/48,77,6)


def _lab(s,x,b,t):
    # Two groups of three screens, separated by the principal aisle. In one
    # row a monitor has been removed, leaving only a cable and a keyboard.
    trim(s,x-249,t-8,41,x+249,t,157,'iron')
    side(s,2,t-7,x-241,x+241,48,150,'videowall')
    for sign in (-1,1):
        a=x+sign*224
        for j in range(4):
            y=b+178+j*101
            hull(s,a-111,y-50,6,a+111,y+23,38)
            trim(s,a-111,y-20,34,a+111,y+20,38,'deskwhite',(0,1,2,3,4,5),'fit')
            trim(s,a-107,y+11,10,a+107,y+15,34,'iron',(2,3,4))
            for U in (-103,103):
                trim(s,a+U-5,y-14,6,a+U+5,y+12,34,'silver',(0,1,2,3))
            for k in (-1,0,1):
                u=a+k*71
                if (j,sign,k)!=(2,1,1):
                    prop(s,'monitor','interiors/computer_monitor',u,y+6,38,-90)
                else:
                    trim(s,u-19,y-2,38,u+14,y+2,39,'iron',(5,))
                prop(s,'keyboard','c17/computer01_keyboard',u,y-12,38,-90)
                if (j,k)!=(1,0):
                    prop(s,'chair','interiors/chair_office2',u,y-34,6,90+k*13)
        u=x+sign*339
        prop(s,'filegroup','interiors/file_cabinet1_group',u,t-24,6,-90)
        hull(s,u-34,t-46,6,u+34,t,78)
        side(s,2,t,u-43,u+43,86,146,'notice__3' if sign>0 else 'notice__2')
    s.look('D 楼东侧 · 机房中央通道',x/48,(b+76)/48,86,6)


def east_hall(s,u,U,lab):
    label='D 楼东侧'+('机房' if lab else '报告厅')
    l,b,r,t=ext(u,637.25,U,660)
    x=(l+r)//2
    y=round(642.5*48)
    v=y+119
    # The 238-HU foyer passes beneath the bridge head. Its opposite side is
    # a service strip with lobby seating, not additional passage-blocking rooms.
    s.site(label,l/48,v/48,r/48,t/48,194)
    s.block(label+'南侧设备间',u,b/48,U,(y-119)/48,194,'stone')
    side(s,2,b,l,r,19,166,'ed_cold',width=479)
    side(s,3,y-119,l,r,24,168,'ed_day' if lab else 'ed_front',width=480)
    s.pave(l,y-119,0,r,v,6,'tile')
    s.pave(l+18,v+18,0,r-18,t-18,6,'tile')
    s.box(l,t-18,0,r,t,194,'inside',sides={3:'brick'},structural=True)
    side(s,3,t,l,r,33,141,'ed_cold',width=480)
    _doors(s,l,v,r,(x-137,x+137))
    for sign in (-1,1):
        _side(s,x+sign*(480-18),v,t-18,sign)
    s.skin(l,y-119,192,r,t,194,'ed_tile',(4,))
    for q in (x-350,x,x+350):lit(s,q,y,192,cold=lab)
    for q in (x-293,x,x+293):
        for Y in (v+136,v+364,v+558):
            # Suspended rectangular fittings with visible steel hangers.
            for a in (q-49,q+49):
                trim(s,a-1,Y-1,174,a+1,Y+1,192,'iron',(0,1,2,3))
            lit(s,q,Y,174,cold=lab,dim=(q==x and Y==v+364))
    s.tier=1
    bench(s,x-286 if lab else x+286,y-88,6,0)
    if lab:_lab(s,x,v+18,t-18)
    else:_lecture(s,x,v+18,t-18)
    s.tier=0
    # The side exits face the space below the bridge, not the stair itself.
    s.entrance(label+' · 前厅西口',u-1.65,642.5,0)
    s.entrance(label+' · 前厅东口',U+1.65,642.5,180)
    s.entrance(label+' · 前厅门',x/48-137/48,642.5,90)
