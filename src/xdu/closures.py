"""Physical diversions for the sub-routes that would skip whole districts.

Coordinates are in the same grid as the GIS survey. Keep a route behind each
roadblock to give the Director room to flank behind cover. Each polyline is
shortened at existing buildings. Never rely on a screen prompt to keep a
player from walking through a closed branch.
"""
from math import ceil,dist
from random import Random
from .world import xy
from .cordon import mark
from .grade import Ground
from .planar import walk
from shapely import LineString,Point,box
from scipy.ndimage import maximum_filter
import shapely as geo
import numpy as np

# Street height. Galleries and occupied decks may cross above these lines.
# Keep gates across actual escape shortcuts. Public stairs and the ordinary
# exits on the outbound sides of campus buildings stay unobstructed.
DIVERT={
 1:[],
 2:[('rail',(901,436),(936,436),(936,420))],
 3:[],
 4:[],5:[],
 6:[('solid',(95,566),(117,566))],
 # Keep the native north edge of the library approach. Both flanks
 # of A and B, the south library lane and G's west forecourt stay open.
 7:[],
 8:[('wire',(362,577),(362,599))],
 9:[],
 10:[('wire',(826,728),(826,735)),
     ('wire',(821,750),(821,769.5)),
     ('rail',(823.1,781),(823.1,797.8))],
 11:[],12:[],13:[('rail',(554,795),(554,829)),('rail',(554.3,949),(560.8,949)),
                  ('rail',(499.3,947),(505.8,947))],14:[],15:[]
}

def breaks(s,lines):
    ox,oy=s.campus_origin
    grid=Ground(s,s.bounds,margin=10)
    # Do not install a visible barricade inside a parked car or a concrete
    # tower. Leave just enough overlap at the posts to seal the gaps.
    open_area=maximum_filter(grid.free & (grid.ht>=-6) & (grid.ht<36),size=3)
    for idx,(kind,*pts) in enumerate(lines):
        controls=[(x-ox,y-oy) for p in pts for x,y in [xy(*p)]]
        for x,y,X,Y,W,u,v in walk(controls):
            num=ceil(W/12)
            st=0;on=False
            spans=[]
            for i in range(num+1):
                valid=False
                if i<num:
                    a=x+(i+.5)*W/num*u
                    b=y+(i+.5)*W/num*v
                    j,k=grid.coord(a,b)
                    valid=(0<=j<grid.h and 0<=k<grid.w and open_area[j,k])
                if valid and not on:
                    st=max(0,(i-1)*W/num);on=True
                if not valid and on:
                    ed=min(W,(i+1)*W/num);on=False
                    # Padding one sample on each end can double-cover a
                    # tiny pier. Keep a single continuous corrugated panel
                    # when the padded runs on this straight line overlap.
                    if kind=='solid' and spans and st<=spans[-1][1]:
                        spans[-1]=(spans[-1][0],ed)
                    else:
                        spans.append((st,ed))
            for st,ed in spans:
                yield idx,(x+st*u,y+st*v),(x+ed*u,y+ed*v),kind

def install(s,lines=None):
    if lines is None:lines=[d for i in s.ch.sectors for d in DIVERT[i]]
    s.diversions=lines
    old=s.group,s.tier
    s.shuts=[]
    s.group='detour';s.tier=0
    for idx,a,b,kind in breaks(s,lines):
        mark(s,a,b,kind,idx*991+s.chapter)
        s.shuts.append((a,b,idx))
    s.group,s.tier=old

