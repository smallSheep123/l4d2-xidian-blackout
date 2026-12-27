"""Thin hulls follow the existing pitched cycle roofs on either map cut."""
from math import ceil
from source import HIDE,collision_brush


def install(s):
    if hasattr(s,'cycle_roofs'):return
    orig=s.group,s.tier
    s.cycle_roofs={}
    try:
        for group,t,q,m in s.surfaces:
            if not group.startswith('bike_') or m not in ('roof','bike_roof'):continue
            if t<0:continue
            low=[v for v in q if v[2]==115]
            hi=[v for v in q if v[2]==132]
            if len(low)!=2 or len(hi)!=2:continue
            # The two directions of travel use the same 17 HU rise. Make
            # the contact at most 3 HU above the drawn slope at any point.
            axis=0 if low[0][0]==low[1][0] else 1
            assert hi[0][axis]==hi[1][axis]
            span=sorted(int(v[1-axis]) for v in low)
            a,b=low[0][axis],hi[0][axis]
            assert abs(a-b)>=36
            s.group,s.tier=group,0
            def seal(v,w,z,h):
                l,u=sorted((v,w))
                x,y,X,Y=(l,span[0],u,span[1]) if not axis else (span[0],l,span[1],u)
                o=s.box(x,y,z,X,Y,h,HIDE,structural=True)
                o.nav_skip=True
                o.cycle_skin=True
                assert collision_brush(o)
            # No collision below the actual folded edge. Parked scooters
            # keep their separate hulls so the empty bays stay open.
            n=ceil(17/2)
            for k in range(n):
                v,w=(round(a+(b-a)*j/n)for j in (k,k+1))
                seal(v,w,113+int(17*k/n),115+ceil(17*abs((w-a)/(b-a))))
            seal(a,a+(3 if b>a else -3),109,115)
            s.cycle_roofs[group]=s.cycle_roofs.get(group,0)+1
    finally:
        s.group,s.tier=orig
