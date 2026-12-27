"""Fourteen paired interiors in landmark coordinates.

These are improvised uses of the checkpoint buildings, not claims about the
actual rooms at the university. Coordinates are local to _Room, so moving an
entrance or rotating the building cannot detach its fittings from the walls.
"""
from typing import NamedTuple

from source import HIDE
from .fixtures import rod


class Plan(NamedTuple):
    # Bench X centre and signed distance to its front edge. Positive Y faces
    # the medical wall. A positive second value on guns joins the two counters.
    med: tuple
    guns: tuple
    ceiling: str
    shelf: bool = False


PLANS = {
    1: Plan((-46, 92), (32, -116), 'counter', True),   # night porter
    2: Plan((42, 116), (-62, -90), 'pipes'),          # changing room
    3: Plan((-92, 114), (124, 114), 'stores', True),  # stage equipment
    4: Plan((-84, 110), (-14, -101), 'beam', True),   # community office
    5: Plan((66, 86), (-42, -115), 'counter'),        # laundry
    6: Plan((-16, 98), (96, -111), 'pipes', True),    # pump house
    7: Plan((-80, 102), (-94, -115), 'stores'),       # tutorial room
    8: Plan((58, 107), (8, -114), 'beam', True),      # returns and stacks
    9: Plan((18, 114), (-20, -87), 'stores'),         # print office
    10: Plan((-78, 112), (94, -100), 'pipes'),        # workshop
    11: Plan((12, 109), (-48, -116), 'stores', True), # isolation bay
    12: Plan((92, 109), (-124, 109), 'counter'),      # food collection
    13: Plan((76, 114), (-60, -91), 'beam', True),    # parcel collection
    14: Plan((-92, 97), (124, 108), 'counter'),       # team waiting area
}


def ceiling(room):
    p = room.supply_side()
    style = room.plan.ceiling
    def part(*args, **kw):
        return room.box(*args, solid=False, **kw)

    if style in ('counter', 'stores'):
        # One lowered service bay. The upper lights of the privacy windows
        # stop at 143, the soffit at 144. Leave the doorway and switchgear free.
        d = p if style == 'counter' else -p
        b, t = sorted((80*d, 192*d))
        part(-224,b,144,224,t,162,'wc_flat',sides={4:'ceiling'})
        b, t = sorted((77*d, 80*d))
        part(-224,b,142,224,t,155,'wr_oak' if room.index in (1,7,14) else 'wc_metal')
        for x in (-82, 82):
            b, t = sorted((89*d, 98*d))
            part(x-41,b,140,x+41,t,144,'iron',sides={4:'tube' if x*d < 0 else 'silver'})
        room.light(-82*d,94*d,134,(73,79,64),245)
    elif style == 'pipes':
        # An exposed pair carried on a unistrut trapeze, between the lamps.
        for x, radius in ((-32,7),(2,4)):
            rod(room.s,room.point(x,-192,152),room.point(x,192,152),radius,'wr_zinc',8)
        for y in (-123, 33, 134):
            part(-49,y-2,142,17,y+2,145,'wc_metal')
            for x in (-46, 13):
                part(x-1,y-1,145,x+1,y+1,162,'iron')
    else:
        for x in (-46, 46):
            part(x-11,-192,144,x+11,192,162,'wc_flat')
            part(x-9,-189,141,x+9,189,144,'wc_metal')
    for a in (-109, 109):
        part(a-9,-58,154,a+9,58,162,'iron',sides={4:'tube' if a*p < 0 else 'silver'})
    room.light(-109*p,12*p,144,(55,65,69),323)


def fit(room):
    """Use signed alcoves outside the spawn rectangle and both swing arcs."""
    i, p = room.index, room.supply_side()
    prop = room.prop

    def bank(d, l, y, z, r, Y, h, mat, face=None, solid=False):
        b, t = sorted((p*d*y, p*d*Y))
        sides = {2 if p*d > 0 else 3: face} if face else {}
        return room.box(l,b,z,r,t,h,mat,sides=sides,fit=bool(face),solid=solid)

    def partition(d, x, start=82, style='sash'):
        # Full-depth returns stop outside the windows (including mullions).
        # The low divider is below the mural sill, flush with the counter.
        def wall(a,b,z,h,mat,w=6,solid=False):
            bank(d,x-w,a,z,x+w,b,h,mat,solid=solid)
        if style == 'low':
            wall(start,189,6,46,'lv_limestone',solid=True)
            wall(start-2,189,46,50,'wr_oak',8)
            return
        top = 144 if room.plan.ceiling == ('counter' if d==1 else 'stores') else 162
        wall(start,189,6,15,'wc_plinth')
        wall(start,192,15,63,'lv_limestone',solid=True)
        hatch = i in (9,12)
        wall(start,192,63,67,'wr_zinc' if hatch else 'wc_sill',16 if hatch else 8)
        wall(start,192,116,top,'wc_flat',solid=True)
        wall(start,192,113,116,'wr_zinc')
        for a in (start, 187):
            wall(a,a+5,67,113,'wc_metal',solid=True)
        half = (start+192)//2
        if hatch:
            # The takeaway shutter is halfway up. The copy room has a
            # smaller open pass-through with one fixed light alongside.
            wall(start+5,187,103,113,'wc_metal',solid=True)
            if i == 12:
                wall(start+5,187,88,103,'wr_zinc',4,solid=True)
                for h in (89,94,99):
                    for a in (x-5,x+4):
                        bank(d,a,start+5,h,a+1,187,h+1,'iron')
                prop('mug','/cs_office/coffee_mug',x-6,112*p*d,67,21)
            else:
                wall(half,half+4,67,103,'wc_metal',solid=True)
                wall(half+4,187,67,103,'wc_smoke',3,solid=True)
                prop('books','_interiors/books01',x-3,109*p*d,67,90)
            return
        wall(half-2,half+2,67,113,'wc_metal',solid=True)
        for a,b in ((start+5,half-2),(half+2,187)):
            lo,hi=sorted((p*d*a,p*d*b))
            glass=room.box(x-2,lo,67,x+2,hi,113,'iron',
                           sides={0:'sh_privacy',1:'sh_privacy'},fit=True)
            glass.full=True

    def desk(d, x):
        # Drawer pedestal, clear knee well and a projecting work surface.
        bank(d,x-31,139,6,x-8,183,39,'wood','lv_drawers',True)
        bank(d,x+25,139,6,x+30,183,39,'wr_oak',solid=True)
        bank(d,x-34,135,39,x+34,185,43,'wr_oak',solid=True)
        prop('books','_interiors/books01',x+11,161*p*d,43,9)
        prop('mug','/cs_office/coffee_mug',x+21,146*p*d,43,-15)
        lamp(d,x-19,152,43)

    def lamp(d,x,y,z):
        prop('lantern','_unique/spawn_apartment/lantern',x,p*d*y,z,-16)
        room.light(x,p*d*y,z+18,(156,97,43),188)

    def cases(d,x):
        for y in (127,161):
            prop('case','_fairgrounds/anvil_case_casters_32',x,y*p*d,6)
        bank(d,x-16,111,6,x+16,177,41,HIDE,solid=True)
        lamp(d,x,129,41)
        prop('mug','/cs_office/coffee_mug',x+1,159*p*d,41,63)

    def lockers(d, x, n):
        bank(d,x,146,6,x+32*n,186,12,'iron')
        for j in range(n):
            u=x+32*j
            bank(d,u,146,12,u+32,186,97,'wc_metal','lv_wardrobe',True)
            bank(d,u+4,144,42,u+6,146,55,'wr_zinc')
            bank(d,u+6,144,79,u+26,146,87,'iron','ed_louvre')
        bank(d,x-1,144,97,x+32*n+1,187,100,'wr_zinc')

    def rack(d,x,archive=False):
        # Shelves run perpendicular to the wall. Separate end uprights,
        # recessed loads and a deep toe kick give a readable end profile.
        n=3 if archive else 4
        step=31 if archive else 22
        key='lv_boxes' if archive else 'lv_books'
        steel='wc_metal' if archive else 'wr_oak'
        bank(d,x-20,86,6,x+20,183,11,'iron')
        for j in range(n):
            h=11+j*step
            bank(d,x-21,89,h,x+21,180,h+3,steel,solid=bool(j))
            a,b=sorted((p*d*(91+j%2*4),p*d*(179-j%3*2)))
            room.box(x-17,a,h+3,x+17,b,h+step-2,'wood',
                     sides={0:key,1:key},fit=True)
        top=11+n*step
        bank(d,x-21,85,top,x+21,184,top+3,steel,solid=True)
        for y in (86,180):
            bank(d,x-20,y,11,x+20,y+3,top,steel,solid=True)
        bank(d,x-14,84,top-18,x+14,86,top-10,'wc_sill')

    def seats(d,x,n):
        # Slatted waiting bench with a usable aisle on the front side.
        l,r=x-26*n,x+26*n
        bank(d,l,143,22,r,179,26,'wr_oak',solid=True)
        bank(d,l,179,23,r,184,48,'iron',solid=True)
        for a in (l+5,r-10):
            bank(d,a,146,6,a+5,181,22,'wc_metal',solid=True)
        for j in range(n):
            u=l+j*52+2
            bank(d,u,144,26,u+48,178,29,'seat')
            bank(d,u,175,29,u+48,179,46,'seat')

    if room.plan.shelf:
        prop('shelf','_interiors/shelvinggrocery01',-202,-142*p,6)
        bank(-1,-213,105,6,-187,179,102,HIDE,solid=True)
        if i in (3,6,13):
            prop('luggage','_unique/airport/luggage2',-203,-155*p,89.63)

    if i == 1:
        partition(1,137)
        desk(1,181)
        partition(-1,-109,98,'low')
        prop('chair','_interiors/foldingchair',167,-144*p,6,180)
    elif i == 2:
        partition(1,-139,93)
        cases(1,-175)
        lockers(-1,88,4)
    elif i == 3:
        partition(-1,141)
        cases(-1,177)
        prop('luggage','_unique/airport/luggage1',-133,-142*p,0,9)
        prop('luggage','_unique/airport/luggage4',-96,-131*p,6,55)
    elif i == 4:
        partition(1,102,96,'low')
        desk(1,165)
        seats(-1,157,2)
    elif i == 5:
        lockers(-1,71,1)
        partition(1,-135)
        cases(1,-176)
    elif i == 6:
        partition(-1,-73,89,'low')
        cases(-1,-127)
        lockers(1,139,2)
    elif i == 7:
        partition(1,136)
        desk(1,181)
        seats(-1,120,3)
    elif i == 8:
        rack(1,-137)
        rack(1,-192)
        partition(-1,138,97)
        desk(-1,181)
    elif i == 9:
        partition(-1,136)
        desk(-1,181)
        lockers(1,-210,3)
    elif i == 10:
        partition(1,102,82,'low')
        cases(1,161)
        rack(-1,-154,True)
    elif i == 11:
        # Only this refuge has a patient bed. Its partition and short
        # privacy return leave a real opening in front of the trolley.
        partition(-1,66,87,'low')
        prop('bed','_unique/hospital/hospital_bed',181,-135*p,6,180)
        bank(-1,157,85,6,205,185,37,HIDE,solid=True)
        prop('case','_c17/hospital_cart01',123,-142*p,23,-15)
        bank(-1,109,131,6,137,153,44,HIDE,solid=True)
        bank(-1,75,82,134,224,88,144,'wc_metal')
        last=None
        for j,h in enumerate((58,59,57,56,58,57,59,60,57,56,59)):
            x = 183+3.5*j
            if j%2 == 0:
                bank(-1,x-1,84,129,x+1,86,134,'silver')
            edge=(room.point(x,-p*(85-2*(j%2)),129),
                  room.point(x-.7,-p*(82-4*(j%2)),h))
            if last:
                for tri in ((last[0],last[1],edge[0]),(edge[0],last[1],edge[1])):
                    room.s.facet(tri,'ws_fabric')
                    room.s.facet(tri[::-1],'ws_fabric')
            last=edge
    elif i == 12:
        # A serving hatch with a gap below the suspended extractor.
        partition(-1,140)
        desk(-1,181)
        bank(-1,-167,103,6,-123,183,43,'wc_metal','lv_drawers',True)
        bank(-1,-173,102,43,-116,185,47,'wr_zinc',solid=True)
        bank(-1,-177,99,117,-115,191,145,'wc_metal','ed_louvre')
        bank(-1,-163,127,145,-124,175,162,'iron')
        prop('mug','/cs_office/coffee_mug',-129,-120*p,47,48)
    elif i == 13:
        rack(1,-161,True)
        rack(1,-96,True)
        cases(-1,160)
    else:
        seats(-1,-2,4)
        partition(-1,137,89)
        cases(-1,178)
        prop('luggage','_unique/airport/luggage1',-161,-151*p,0,14)
        prop('luggage','_unique/airport/luggage4',-180,-111*p,6,28)
