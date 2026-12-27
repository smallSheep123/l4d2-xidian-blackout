"""Temporary shutters at two actual sets of doors.

Leave the east stair in the clinic and the west hall in Xinyuan open. A
player can choose which floor to cross. No invisible steps on the route.
"""
from . import cordon


def _track(s,l,b,z,r,t,h,across=False):
    w,d=(t-b,r-l) if across else (r-l,t-b)
    def component(x,y,a,u,v,c,key,struct=False,side=None):
        start,end=((l+y,b+x,z+a),(l+v,b+u,z+c)) if across else ((l+x,b+y,z+a),(l+u,b+v,z+c))
        q=s.box(*start,*end,key,sides=side,structural=struct)
        if not struct:
            q.full=True
            q.visual_only=True
            q.scale_lip=False
        return q
    H=h-z
    # Recess the steel slats between the two return jambs. The bottom shoe and
    # the rolling slats are two-sided, so the back is legible from inside.
    mid=d//2
    component(0,mid-3,0,w,mid+3,H,'shutters',True)
    component(0,1,H-12,w,d-1,H,'wc_metal')
    component(0,1,0,w,d-1,7,'iron')
    for x in (0,w-6):
        component(x,0,0,x+6,d,H,'wr_zinc',True)
        component(x+1,1,8,x+5,d-1,H-12,'iron')
    for v in range(12,H-15,13):
        component(6,mid-4,v,w-6,mid+4,v+1,'wc_metal')
    # Bottom latch, two angled tabs secured onto the sill.
    for x in (w//2-21,w//2+12):
        component(x,0,1,x+9,d,16,'iron')
        component(x+3,-1,10,x+6,d+1,13,'wr_zinc')
    component(w//2-24,0,9,w//2+24,d,12,'wc_metal')


def install(s):
    prev=s.group,s.tier
    try:
        s.group,s.tier='detour',0
        if s.chapter==10:
            _track(s,-1336,947,6,-1188,966,124)
            # The west entrance now leads through the real south wall to 111.
            cordon.mark(s,(-1004,978),(-880,978),'mesh',117,z=0,H=132)
        elif s.chapter==11:
            # The south entrance faces building 23 across the parking bays.
            # Keep it open. Upstairs is a resource detour, not a forced climb.
            _track(s,874,5338,6,894,5462,115,True)
            cordon.mark(s,(-1364,4862),(-1152,4862),'mesh',131,z=0,H=138)
            cordon.mark(s,(1200,5546),(1661,5546),'mesh',137,z=0,H=138)
        elif s.chapter==2:
            s.ent('weapon_upgradepack_incendiary_spawn',1510,-2495,27.25,
                  targetname='xd_bench_pack',spawnflags=2,solid=6,count=1,angles='0 180 0')
        elif s.chapter==7:
            s.ent('weapon_pain_pills_spawn',2620,104,38.75,targetname='xd_copy_pills',
                  spawnflags=2,solid=6,count=1,angles='0 20 0')
    finally:
        s.group,s.tier=prev

