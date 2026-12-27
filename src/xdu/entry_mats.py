"""Chapter 11. Keep the two loose mats fully on the existing terrazzo."""
from copy import copy


def install(s):
    if s.chapter!=11:
        return
    # Both 6 HU entrance slabs end before the original mat's north edge.
    # Keep the 1 HU rubber edge visible. Never create a step or move a door.
    moved={
        # Reader pedestals end at y=2699. Keep a 16 HU player half-width.
        ('lv_23',(-178,2745,6,-14,2815,7)):(-178,2716,6,-14,2776,7),
        ('hospital',(-43,5935,5,91,6032,6)):(-43,5830,6,91,5927,7),
    }
    for i,o in enumerate(s.boxes):
        if o.mats[5]!='xdu/nr_rug' or not getattr(o,'visual_only',False):
            continue
        target=moved.get((o.group,tuple(o.b)))
        if target is None:
            continue
        rug=copy(o)
        rug.b=target
        rug.mats=['xdu/black']*4+list(o.mats[4:])
        s.boxes[i]=rug
