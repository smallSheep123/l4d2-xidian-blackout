"""Put after resupply.install, before the final course and sector.finish.

Only the stationary reveals and entry slabs are built here. Every moving leaf,
retail frame, hinge, original angle and use target stays where it was authored.
"""
from source import HIDE, vec
from .shelter import _Frame


def _trim(s, frame, region, material='iron', solid=False):
    o=s.box(*frame.volume(*region), material, structural=solid)
    o.visual_only=not solid
    o.full=True
    o.scale_lip=False
    return o


def _checkpoint(s, room):
    # Local Y is measured from the doorway centre. Both retail frames
    # stop inside the 70 x 112 HU nominal hole. The extruded jambs overlap
    # the *outside* of the frame only, away from the moving door hardware.
    s.group=room['name']
    c=0
    f=_Frame(*room['ports'][int(not room['entering'])],room['z'])
    for l,r in ((-35,-32),(33,35)):
        _trim(s,f,(c-2,l,1,c+2,r,110))
    _trim(s,f,(c-2,-35,110,c+2,35,112))
    sill=_trim(s,f,(c-6,-35,0,c+6,35,1),'silver',True)
    sill.mats[4]=HIDE
    sill.pave=True


def _closet(s,r,objects,markers):
    s.group='resupply'
    x,y,z=r['entry']
    f=_Frame(x,y,r['yaw'],z)
    # The actual frame ranges from -5 to +5 in depth. The former -5 back
    # face was coplanar. Set the masonry back and leave a 2 HU rebate on
    # the hinge side, within the 5 HU steel surround. The rotating edge
    # sweeps just over one unit into the original wall at full travel.
    for lo,hi,h,new in ((-80,-28,0,(-80,-30)),(28,80,0,(28,80)),(-28,28,112,(-30,28))):
        old=f.volume(-5,lo,h,4,hi,139)
        o=objects[old]
        o.b=f.volume(-4,new[0],h,4,new[1],139)
    # A full-size 32 HU survivor at -67 had a corner inside the swing.
    # Keep the same three native rescue points and their NAV metadata.
    old=f.point(-67,0,1)
    pos=f.point(-83,0,1)
    e=markers[old]
    e['rescueEyePos']=e['origin']=vec(pos)
    r['points'][r['points'].index(old)]=pos
    return f


def _paving(s,closets):
    """Cut only horizontal, world-tiled floor artwork, in scene coordinates."""
    import shapely as geo
    from .planar import parts,positive
    work=[]
    for f in closets:
        # The front apron carries the whole outswing. Keep the original
        # threshold level and stop the road finish at the landing edge.
        cover=geo.box(*f.rect(-176,-92,16,92))
        pad=geo.box(*f.rect(16,-42,68,42))
        work.append((f,cover.union(pad)))
    rooms=[geo.box(*r['bounds']) for r in s.rooms.values()]
    # A cache can fall on either side of the 4.82 HU paving strip when a
    # chapter's entrance changes. Remove the strip exactly under each
    # lower wooden platform before sidewalk.install builds its hulls.
    decks=[(o.b[5],geo.box(o.b[0],o.b[1],o.b[3],o.b[4]))
           for o in s.boxes if o.group=='resupply' and o.mats[5]=='xdu/deck'
           and o.b[5]<11]
    old=s.surfaces
    out=[]
    pads=set()
    for row in old:
        group,tier,q,key=row
        road=group=='streets' and key=='rd_walk'
        plaza=group=='invengo_plaza' and key in ('nic_siding','so_pier','so_concentric','silver')
        z=q[0][2]
        if not (road or plaza) or z>10 or any(p[2]!=z for p in q):
            out.append(row)
            continue
        p=geo.Polygon([a[:2] for a in q])
        if p.area<.2:
            out.append(row)
            continue
        shape=p
        if road:
            for level,cut in decks:
                if level<=z+.02 and p.intersects(cut) and p.intersection(cut).area>.001:
                    shape=shape.difference(cut)
            for f,cut in work:
                if z<=f.z or not p.intersects(cut):continue
                if p.intersection(cut).area<.001:continue
                shape=shape.difference(cut)
                pads.add(f)
        elif plaza:
            for room in rooms:
                if room.intersects(p):shape=shape.difference(room)
        if shape is p:
            out.append(row)
            continue
        for part in parts(shape):
            for tri in geo.constrained_delaunay_triangles(part).geoms:
                if tri.area<.2:continue
                xy=[(round(x,4),round(y,4)) for x,y in list(tri.exterior.coords)[:-1]]
                if positive(xy):xy.reverse()
                out.append((group,tier,tuple((*a,z) for a in xy),key))
    s.surfaces=out
    s.group='resupply'
    for f,_ in work:
        if f not in pads:continue
        pad=_trim(s,f,(16,-42,-7,68,42,0),'stone',True)
        pad.mats[5]='xdu/tile'
        pad.mats[4]=HIDE
        pad.pave=True
    return len(pads)


def install(s):
    if hasattr(s,'door_seams'):return
    group,tier=s.group,s.tier
    s.tier=0
    try:
        for room in s.rooms.values():_checkpoint(s,room)
        objects={o.b:o for o in s.boxes if o.group=='resupply' and o.structural}
        markers={tuple(map(float,e['origin'].split())):e for e in s.entities
                 if e['classname']=='info_survivor_rescue'}
        closets=[_closet(s,r,objects,markers) for r in getattr(s,'rescues',())]
        pads=_paving(s,closets)
        # At the covered Dingxiang passage the retracting grille disappears
        # into an overhead chase. Close its 5 HU slit below the concrete slab.
        if s.chapter==5 and getattr(s,'access',None):
            l,b,z,r,t,h=s.access['leaf']
            if s.access['axis']==1 and h==115:
                s.group='scenario'
                cap=s.box(l-8,b-5,h+18,r+8,t+5,138,'iron')
                cap.mats[4]=cap.mats[5]=HIDE
                cap.visual_only=cap.full=True
                cap.scale_lip=False
        s.door_seams=(len(s.rooms),len(closets),pads)
    finally:
        s.group,s.tier=group,tier
