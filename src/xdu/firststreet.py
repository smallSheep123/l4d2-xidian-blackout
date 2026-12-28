"""First chapter only. Anchor the street works to the OUTSIDE of each wing.

The keys are local coordinates of the old segment starts rounded to HU, not
indices in a list. A new route can split a segment without causing an edit on
an unrelated wall. The plate and the oblique hull are rebuilt as one operation.
"""
from shapely import Point, Polygon


def _layout(s, fences, diversions):
    if tuple(s.campus_origin)!=(41568,26672):
        return fences,diversions
    # The angled cut through the E gallery previously crossed a seat and a
    # suitcase. They are low enough to jump. Use the three actual gaps between
    # the stone piers instead. Keep the covered street clear on the south.
    move = {
        (-6239,2382):((-6192,2430),(-5904,2430),'wire'),
        (-5991,2505):None,
        (-5390,2582):((-4176,2464),(-3792,2464),'rail'),
        (-5389,2596):((-4176,2464),(-3792,2464),'rail'),
        (-5039,2649):None,
        (-2551,2605):((-2496,2480),(-2339,2480),'mesh'),
        (-1489,2684):((-1446,2717),None,'net'),
        # Meet G square to the facade, to the east of the cherry trunk.
        (1516,4184):None,
        (1623,4134):((1776,4144),(1776,3910),'solid'),
        (1707,3910):((1776,3910),None,'mesh'),
        # Keep the administrative service passage closure in the reveal.
        # The diagonal used to protrude through both ends of the east block.
        (568,-1252):None,
        (568,-114):((574,-114),(574,-975),'wire'),
        (2545,-1051):((2588,-972),(2588,-724),'net'),
        (2761,-774):None,
        (-1940,-1030):((-1736,-972),(-1736,-724),'net'),
        (-1793,-419):((-1781,-368),(-1740,-175),'mesh'),
        (-1720,-114):None,
        (-1453,-114):None,
    }
    # Inside the forecourt a closed triangle of fencing intersected the long
    # barrier twice. Retain the southern line, including the crossing at the
    # island, and wrap around the curved plinth rather than cutting it in two.
    start=lambda row:tuple(round(v) for v in row[0])
    island={(1951,2155),(1928,2032),(3428,1203),(3428,1714),(3105,2218)}
    if island.issubset({start(f) for f in fences}) and diversions:
        move.update(dict.fromkeys(island))
        zone=s.cordon_zone
        s.cordon_zone=Polygon(zone.exterior,[h for h in zone.interiors
                               if not Polygon(h).contains(Point(2750,1890))])
        path=[(-288,1552),(2000,1552),(2260,1400),(3600,1400),(4704,1072),
              (5536,1072),(5624,782),(6056,782)]
        diversions=[(a,b,'wire',1,0) for a,b in zip(path,path[1:])]
    revised=[]
    for row in fences:
        addr=start(row)
        if addr not in move:
            revised.append(row)
        elif move[addr]:
            a,b,k=move[addr]
            revised.append((a,b or row[1],k,*row[3:]))
    return revised,diversions


def install(s):
    """Insert after residents and before the final course search."""
    if s.chapter!=1 or hasattr(s,'street_report'):return
    from .street_seams import _install
    _install(s,_layout)
