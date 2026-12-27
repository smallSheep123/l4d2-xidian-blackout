"""Ceiling finish shared by both sides of a campaign checkpoint.

Some early counters had a full-width decorative ceiling volume but only
the slab 18 units above was solid. A survivor could jump inside the lower
plane. Keep one continuous slab and use shallow, backed light fittings.
"""
from source import HIDE, collision_brush

def _solid(o):
    o.structural=True
    o.visual_only=False
    o.full=True
    # All these fittings are wholly above the standing hull. They are
    # overhead stops, never a new walkable surface or NAV obstruction.
    assert o.b[2]>=90
    o.nav_skip=True
    assert collision_brush(o)

def install(s):
    if getattr(s,'ceiling_finish',None) is not None:return s.ceiling_finish
    from .shelter import _Room
    from .room_profiles import USES
    original=s.group,s.tier
    report={}
    remove=set()
    try:
        for i,r in s.rooms.items():
            room=_Room(s,r,r['entering'],r['variant'])
            s.group,s.tier=r['name'],0
            l,b,u,v=r['inside']
            H=room.z+r.get('clearance',162)
            assert room.z==0
            lamps=fascias=0
            legacy=i in (5,11)
            slabs=0
            for o in s.boxes:
                if o.group!=s.group or o.owner:continue
                a,c,z,A,C,h=o.b
                if min(A,u)<=max(a,l) or min(C,v)<=max(c,b):continue
                if z==H and o.mats[4]=='xdu/ceiling' and collision_brush(o):
                    slabs+=1
                if h<=86 or z>=H:continue
                small,long=sorted((A-a,C-c))
                if legacy:
                    if (small,long,z,h) in ((112,448,144,162),(3,448,142,155)):
                        remove.add(id(o))
                        continue
                    if (small,long,z,h)==(9,82,140,144):
                        # In the service bay move the strip fully onto the
                        # main slab, away from the suspended curtain track.
                        x=(a+A)//2
                        y=room.y+(-125 if c<room.y else 125)
                        o.b=(a,y-5,H-3,A,y+5,H)
                        lamps+=1
                        continue
                    if (small,long,z,h)==(18,116,154,162):
                        o.b=(a,c,H-3,A,C,H)
                        lamps+=1
                        continue
                    if i==5 and (small,long,z,h)==(12,110,116,144):
                        o.b=(a,c,z,A,C,H)
                        _solid(o)
                        fascias+=1
                        continue
                    if i==11 and (small,long,z,h)==(6,149,134,144):
                        # Retain the visible curtain rail, its rings and the
                        # existing cloth. Two metal hangers take it to the slab.
                        _solid(o)
                        fascias+=1
                        continue
                if (small,long,z,h)==(16,116,H-6,H):
                    o.b=(a,c,H-2,A,C,H)
                    lamps+=1
                elif (small,long,z,h)==(10,104,H-8,H-6):
                    o.b=(a,c,H-3,A,C,H-2)
                elif h>=H-8 and 90<=z<H-10 and long>70 and not collision_brush(o):
                    # Return and collection windows have a header, and in
                    # workshop 12 a lowered roller, right over a climbable desk.
                    _solid(o)
                    fascias+=1
            assert slabs==1 and lamps==(4 if legacy else 1 if i in (2,9,12) else 2),(i,slabs,lamps)
            if i==11:
                for x in (83,211):
                    for ext,z,h in ((2,144,159),(5,159,162)):
                        _solid(room.box(x-ext,85-ext,z,x+ext,85+ext,h,'wr_zinc'))
            if i in (6,10):
                # A narrow collision sleeve around each actual metal pipe.
                y=USES[i].Y
                for x in (109,128):
                    _solid(room.box(x-5,-y,H-17,x+5,y-(6 if i==10 else 0),H-7,HIDE))
            if legacy:
                # Preserve lighting position in plan and move the source
                # with the formerly low strip.
                for k,(x,y,z,rgb,reach) in enumerate(s.pools):
                    if l<x<u and b<y<v and z==134 and reach==245:
                        s.pools[k]=(x,room.y+(-125 if y<room.y else 125),H-10,rgb,reach)
            report[i]=dict(height=H,lamps=lamps,fascias=fascias)
    finally:
        s.group,s.tier=original
    assert len(remove)==sum(2 for i in s.rooms if i in (5,11))
    # Mounted models retain the index of their original backing brush.
    # Deleting an old soffit must not silently retarget later hinges or locks.
    if remove:
        from bisect import bisect_left
        cuts=[j for j,o in enumerate(s.boxes) if id(o) in remove]
        for group in ('bay_props','fitting_props'):
            for p in getattr(s,group,()):
                assert p['wall'] not in cuts
                p['wall']-=bisect_left(cuts,p['wall'])
        s.boxes[:]=[o for o in s.boxes if id(o) not in remove]
    s.ceiling_finish=report
    return report
