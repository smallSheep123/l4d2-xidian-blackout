"""Finish player contacts on both sides of every staffed checkpoint.

Narrow contacts use the visible bounds of the item. A second full-height
clip around a whole work area would block first aid pickups and door swings.
All dimensions below are in each room's rotated local frame.
"""
from source import HIDE, collision_brush
from .shelter import _Room


def hard(o,kind):
    o.structural=True
    o.visual_only=False
    o.full=True
    o.contact_kind=kind
    # Surfaces above a standing survivor cannot affect floor navigation.
    if o.b[2]>=84:o.nav_skip=True
    assert collision_brush(o)


def boards(s,r):
    for o in s.boxes:
        if o.group!=r.spec['name'] or o.owner:continue
        x,y,z,X,Y,h=o.b
        short,long=sorted((X-x,Y-y))
        if any(m.startswith(('xdu/shift_','xdu/sh_notes_')) or
               m in ('xdu/hl_board','xdu/oa_clock','xdu/nt_returns')
               for m in o.mats[:4]):
            hard(o,'plaque')
        elif r.index==12 and (short,long,z,h)==(4,6,46,146):
            hard(o,'jamb')
        elif r.index==12 and (short,long)==(3,120) and z>=94 and h==z+2:
            hard(o,'shutter')
        elif r.index==13 and 'xdu/ms_carton' in o.mats:
            hard(o,'parcel')
        elif r.index==13 and (short,long,z,h) in {
                (4,47,55,135),(47,70,89,92),(47,70,130,133)}:
            hard(o,'shelf')
        elif r.index==4 and (short,long,z,h) in {
                (3,70,64,118),(5,7,49,147),(9,70,61,64)}:
            hard(o,'service')
        elif r.index==1 and (short,long,z,h) in {(5,6,63,152),(12,84,58,63)}:
            hard(o,'service')
        elif not collision_brush(o) and short>=17 and long>=27 and 18<=z<h<=112 and h-z<=6:
            # A projecting shelf or the top of a cabinet. Ignore the sill
            # running the length of an entire facade.
            if long<=200 and not any(m.startswith('tools/') for m in o.mats):
                hard(o,'worktop')


def stacks(s,r):
    # (x,y,z) uses the actual displayed object, not its pivot on the floor.
    # The stock trolley, printer, baggage and parcel models are non-solid.
    def core(*v):
        b=r.box(*v,HIDE)
        hard(b,'load')
    def adjust(key,z):
        matches=[p for p in s.props if p.get('_group')==r.spec['name'] and p['kind']==key]
        assert len(matches)==1,(key,r.index)
        matches[0]['origin'][2]=r.z+z

    i=r.index
    if i==1:
        core(114,-128,6,134,-108,41)
    elif i==2:
        adjust('crate',49.5)
        core(15,-144,39,39,-112,61)
    elif i==3:
        core(111,-34,40,141,-4,72)
        core(-25,137,49,-6,157,89)
    elif i==4:
        core(191,95,67,207,123,84)
        core(205,90,97,221,102,115)
    elif i==5:
        adjust('crate',98.5)
        core(112,-184,88,136,-152,110)
    elif i==8:
        for x in (114,165):
            core(x-14,-150,125,x+14,-134,140)
        core(-256,-134,67,-229,-118,84)
        core(226,126,29,250,149,54)
    elif i==9:
        core(-165,119,29,-141,143,55)
        core(131,106,44,163,138,62)
        for z,Z,x,X,y,Y in ((53,57,-189,-139,37,112),
                              (57,68,-186,-169,46,104),(57,68,-169,-141,46,72),
                              (68,72,-185,-143,39,110),(72,78,-181,-147,44,105)):
            core(x,y,z,X,Y,Z)
    elif i==10:
        core(-15,111,48,25,139,53)
        for y in (113,132):core(-12,y,53,22,y+5,71)
    elif i==11:
        core(112,134,44,132,150,65)
    elif i==12:
        # The shutter has a real opening from z=46 to 91. Leave both
        # the counter and the gap usable while closing the solid crest.
        adjust('crate',68.5)
        core(-188,-4,58,-164,28,80)
        core(-189,-86,61,-161,-57,73)
        core(-189,-50,61,-161,-21,67)
        core(-28,-174,93,28,-148,146)
        core(11,-151,40,27,-133,53)
        for x in (-194,-164):
            for y in (-89,34):core(x,y,14,x+4,y+4,60)
    elif i==13:
        # The shipping cartons on the steel cart are actual brushes.
        # These are the two freestanding stacks beside it. Match each
        # layer separately so the gaps around the two small parcels remain.
        core(144,-20,6,172,6,26)
        core(144,-19,26,172,7,45)
        core(19,99,6,57,141,31)
        core(34,117,31,50,133,42)
        core(28,102,31,42,116,42)
        core(182,-91,6,210,23,81)
    elif i==14:
        core(115,-168,28,127,-133,52)
        core(6,-167,28,22,-135,48)


def install(s):
    if hasattr(s,'room_contacts'):return
    s.room_contacts={}
    original=s.group,s.tier
    try:
        for i,spec in s.rooms.items():
            s.group,s.tier=spec['name'],0
            r=_Room(s,spec,spec['entering'],spec['variant'])
            boards(s,r)
            stacks(s,r)
            s.room_contacts[i]=sum(o.group==s.group and hasattr(o,'contact_kind') for o in s.boxes)
    finally:
        s.group,s.tier=original
