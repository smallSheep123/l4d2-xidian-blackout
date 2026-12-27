"""Human-height camera locations derived from the two sides of a room.

This data is used by the offline gallery and by the web preview only. No
bookmark changes a server-side objective, spawn, NAV polygon or door.
"""
from math import atan2, degrees, hypot
from .shelter import _Frame


# Frame-local interior poses. Aim across the circulation path at the
# characteristic fixture while leaving the survivor free to start walking.
INSIDE = {
    1: (-110,0,-4,-6),
    2: (-84,-36,15,-6),
    3: (-78,-25,6,-5),
    4: (94,-41,163,-5),
    5: (-34,54,-62,-9),
    6: (-86,-45,26,-5),
    7: (-83,-18,9,-6),
    8: (-54,53,-30,-9),
    9: (90,-28,158,-8),
    10: (-30,-56,57,-6),
    11: (23,-45,57,-6),
    12: (72,-75,120,-5),
    13: (-67,-54,37,-7),
    14: (157,60,207,-7),
}
# Distances follow the navigable portion of the actual approach.
FRONT=(0,285,391,390,334,340,360,295,366,364,258,361,319,320,395)
BACK=(0,376,375,460,271,345,244,411,397,332,400,311,385,353,490)


def along(course,x,y,m):
    # Walk away from the opening. The course contains the threshold
    # (or a sample within the opening), independent of landmark spacing.
    a=min(range(len(course)),key=lambda j:hypot(course[j][0]-x,course[j][1]-y))
    q=course[a]
    for p in course[a+1:]:
        d=hypot(p[0]-q[0],p[1]-q[1])
        if d>=m:
            return tuple(round(b+(c-b)*m/d,2) for b,c in zip(q,p))
        m-=d
        q=p
    return q


def views(s):
    out={}
    ox,oy=s.campus_origin
    for i,r in s.rooms.items():
        incoming=not r['entering']
        x,y,a=r['ports'][int(incoming)]
        path=list(s.course if incoming else s.course[::-1])
        u,v,h=along(path,x,y,(BACK if incoming else FRONT)[i])
        yaw=degrees(atan2(y-v,x-u))
        # Keep the high angled plaque and the door in view together when
        # approaching the side of B or Haitang 20 along the building.
        oblique=not incoming and i in (7,13)
        if oblique:yaw+=12
        out['landing' if incoming else 'porch']=[u+ox,v+oy,h,round(yaw,2),9 if oblique else 3,.54]
        if not incoming:
            f=_Frame(*r['center'],r['yaw'],r['z']-6)
            l,t,b,c=INSIDE[i]
            X,Y=f.xy(l,t)
            out['inside']=[X+ox,Y+oy,r['z'],(r['yaw']+b)%360,c,.45]
    return out
