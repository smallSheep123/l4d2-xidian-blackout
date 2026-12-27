"""One survey frame independent of checkpoints or the order of play."""
from . import gardens,crossings,parks,streets,entrances
from .world import campus

def landscape(s):
    p=crossings.campus_plan(s)
    from . import bikes
    s.bike_sites=bikes.build(s,p)
    gardens.reserve(s,p)
    s.land_plots=tuple(p.parks)
    gardens.rails(s,p)
    gardens.forest(s,p)
    streets.build(s,p)
    _haitang_forecourt(s)
    parks.sunken(s,p)
    parks.lake(s,p)
    entrances.build(s,p)
    parks.formal(s,p)
    parks.frontages(s,p)
    from . import micro,traffic
    traffic.build(s,p)
    micro.banks(s,p)
    micro.build(s,p)
    from . import undercroft
    undercroft.build(s,p)
    from . import east_detail
    east_detail.build(s,p)
    from . import north_detail
    north_detail.build(s,p)
    from . import resident_detail
    resident_detail.build(s,p)
    from . import basins
    basins.build(s)
    from . import finishes,south_gardens
    finishes.install(s)
    south_gardens.install(s)
    s.tier=0;s.group='site'
    return s

def _haitang_forecourt(s):
    """The red pavers in the two rows of tree pits, just south of #22."""
    from random import Random
    from .world import xy
    rng=Random(2209)
    s.group,s.tier='ht_court',1
    # Leave the straight approach at x=223 and the corner of the cycle shed.
    # Each red panel sits on the paved court at 1.68. They do not touch the
    # kerb of the curved road, the silver access lane or the bicycle rack.
    for v in (741.0,749.6):
        for u in (231,239,247):
            x,y=xy(u,v)
            streets.patch(s,(x,y),334,352,0,2.31,'rd_red')
            streets.patch(s,(x,y),108,108,0,2.72,'rd_bed')
            gardens.tree(s,rng.choice(('tree_city01','tree_deciduous_01a','trees_small01')),
                         u,v,3,rng,solid=True)
    s.group,s.tier='streets',0

def atlas():
    s=campus()
    s.changes.clear()
    return landscape(s)

