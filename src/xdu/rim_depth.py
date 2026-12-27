"""Arena plaza paving shared by adjacent cuts, and chapter 2 stair details.

Apply once before the first plan_course(). The original two moving wells,
trigger outputs, upper decks and standing task coordinates are unchanged.
"""
from shapely import Point
from source import HIDE
from .arena_envelope import PLAZAS
from .planar import shaped
from .south_venues import ring
from .world import xy


def _disk(s,x,pt,radius,h,stride=1,ground=False):
    # The north and south tips need a 1/4 HU end for a convex quad.
    def row(i):
        a,b,_=pt(i,radius,h)
        return max(.125,a-x),b
    for i in range(-8,8,stride):
        a,b=row(i)
        A,B=row(i+stride)
        shaped(s,((x-a,b),(x+a,b),(x+A,B),(x-A,B)),0,h,ground=ground)


def _fountain(s,x,y,jet):
    """Fit the coping and the shallow centre to south_venues.plaza."""
    old={(x-w,y+a,0,x+w,y+b,41)
         for a,b,w in ((-205,-121,116),(-121,121,195),(121,205,116))}
    # Replace just the three rectangular stand-ins. A distant cut may
    # carry the edge of the pavement without the centre of the plaza.
    keep=[o for o in s.boxes if not (o.group=='invengo_plaza' and
          o.b in old and set(o.mats)=={HIDE})]
    if len(keep)==len(s.boxes):
        return
    s.boxes[:]=keep
    pt,_=ring(s,x,y,32)
    stride=1 if jet else 2
    # Keep the jump-only pool off the through NAV. The apron is at 7,
    # the coping at 41, the water (or the dry stone inset) at 20.
    _disk(s,x,pt,187,20,stride)
    for i in range(0,32,stride):
        j=i+stride
        shaped(s,(pt(i,187,41)[:2],pt(i,213,41)[:2],
                  pt(j,213,41)[:2],pt(j,187,41)[:2]),0,41)
    if jet:
        # The eight low heads are a 13 HU step. Use the actual silver
        # brushes, including all three tiers of the centre jet.
        for o in s.boxes:
            a,b,z,A,B,h=o.b
            if (o.group=='invengo_plaza' and o.mats[0]=='xdu/silver'
                    and x-140<=a<A<=x+140 and y-140<=b<B<=y+140
                    and (z,h) in ((20,33),(19,37),(37,61),(61,77))):
                o.structural=True
                o.visual_only=False


def _apron(s,x,y):
    s.group='invengo_plaza'
    pt,span=ring(s,x,y,32)
    _disk(s,x,pt,1110,7,ground=True)
    # The checkpoint is inside the arena now. There is no cut in the rim.
    for i in range(32):
        span(i,1110,7,1110,0,'nic_siding')


def _terraces(s):
    # These fills are actual flooring. They have the same authored top as
    # the central bridge, steps and upper NAV. Keep plaster decks beneath.
    for o in s.boxes:
        if (o.group=='sport' and getattr(o,'part','')=='@stands'
                and o.b[2::3]==(154,160) and o.mats[5]=='xdu/floor'
                and o.b[0] in (1312,2080) and o.b[1] in (1728,2871)):
            o.structural=True
            o.scale_visual=False


def _rails(s):
    # Follow the port and starboard tubes on each 144 HU service stair.
    # Nothing below the bed or across the water line is joined to the
    # moving basin. The unaltered upper deck remains accessible at both ends.
    s.group='swim'
    for mid,edge,d in ((3097,-4104,1),(2727,-3192,-1)):
        for x in (mid-67,mid+67):
            for lo,hi,z,h in ((2,32,-6,31),(32,64,-18,21),(64,93,-29,11)):
                a,b=sorted((edge+d*lo,edge+d*hi))
                s.box(x-2,a,z,x+2,b,h,HIDE,structural=True)


def install(s):
    old=s.group,s.tier
    s.tier=0
    try:
        # The East Gate approach now crosses the same fountain as the
        # sports chapter. Base the test on the entire playable area so it
        # also covers the accessible edge of the dry southwest plaza.
        ox,oy=s.campus_origin
        for u,v,jet in PLAZAS:
            x,y=xy(u,v)
            if s.cordon_zone.distance(Point(x-ox,y-oy)) <= 1110+16:
                _apron(s,x-ox,y-oy)
                _fountain(s,x-ox,y-oy,jet)
        if s.chapter==2:
            _terraces(s)
            _rails(s)
    finally:
        s.group,s.tier=old
