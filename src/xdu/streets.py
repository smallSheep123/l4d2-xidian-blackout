"""Kerbs, asphalt, clinker walks, crossings, drainage and service cuts.

The input paths are the observed campus streets in the survey frame, plus the
reviewed connections to the individual buildings. There is no minimap texture
on the playable floor. Road details have their own texture coordinates.
"""
from collections import defaultdict
from math import sin,cos,radians,atan2,degrees,ceil,hypot,floor
from random import Random
import shapely as geo
from shapely import box,Point,LineString,Polygon
from shapely.ops import substring
from .planar import wall,band,beam,walk,parts,floors,join
from .world import xy,uv,SCALE
from .plan import PRIMARY,SITE

# Surface layers and their z values. Negative cuts in the ground are built in
# parks.py and excluded from these polygons even when a footway crosses them.
GROUND={
    'rd_asphalt':384,'rd_lane':320,'rd_slab':256,'rd_granite':320,'rd_tile':192,
    'rd_brick':162,'rd_red':224,'rd_walk':192,'rd_court':256,'rd_lab':256,
    'rd_soil':256,'rd_marsh':382,'rd_earth':320,'rd_rough':256,
    'rd_pool':320,'rd_flag':276,'rd_verge':192,'rd_pink':218,'rd_parterre':312,
    'rd_strip':192,'rd_shadow':224,'rd_cast':172,'rd_moss':196,'rd_silt':128,
    'rd_grey':228,'rd_stage':256,'rd_loam':256,'rd_path':192,'rd_pond':512}
WALLPANELS={'scare_rd_wire':192,'scare_rd_park':174,'scare_rd_guard':137,'scare_rd_baluster':114,
            'scare_rd_parapet':152,'scare_rd_notice':128,'rd_grille':221,'rd_wiring':192,
            'rd_seat':173,'rd_bed':144,'rd_front':163,'rd_frieze':155,'scare_rd_barb':224}
LENGTHS={'rd_nose':156,'rd_coping':95,'rd_edge':204,'rd_mortar':124,'rd_gutter':188,
         'scare_rd_dash':224,'scare_rd_center':252,'scare_rd_side':227,'scare_rd_paving':167,
         'scare_rd_edge':63,'scare_rd_walk':112,'rd_curb':152,'rd_gash':149,'scare_rd_tyre':220}
# These are projected once onto each patch. They do not repeat, even on a
# wide crossing seen at a grazing angle.
FITTED={'scare_rd_cross','scare_rd_hatch','scare_rd_crossout','scare_rd_drain',
        'scare_rd_parking','scare_rd_scar','scare_rd_dirt','scare_rd_redpaint',
        'scare_rd_fallen','scare_rd_patch','scare_rd_cover','scare_rd_sand',
        'scare_rd_brake','scare_rd_tar','scare_rd_sweep','scare_rd_bike',
        'scare_rd_arrow','scare_rd_flower','scare_rd_ring','scare_rd_square',
        'scare_rd_panes','scare_rd_hot','scare_rd_bollard','scare_rd_flow'}

def polygon_top(s,a,z,key):
    pts=[(round(x*SCALE,3),round(y*SCALE,3),z) for x,y in a]
    s.facet(pts,key)

def patch(s,center,length,width,yaw,z,key):
    x,y=center; u,v=cos(radians(yaw)),sin(radians(yaw))
    pts=[]
    for a,b in ((-1,1),(1,1),(1,-1),(-1,-1)):
        pts.append((round(x+length*.5*a*u-width*.5*b*v,4),round(y+length*.5*a*v+width*.5*b*u,4),z))
    s.facet(pts,key)

def paths(s,p):
    # Priority is by use. No coplanar duplicates under the estate, central
    # square, garden paths or the angular edges of the road intersections.
    s.group='streets';s.tier=0
    base=join(p.no_fill+[p.water,p.bridgebed.buffer(-.32,quad_segs=1)])
    water=p.water
    plazas=defaultdict(list)
    for name,g,key in p.zones:plazas[key].append(g)
    mask=base
    # Pavement of the two circles shares the same footprint as a road.
    # Ceremonial and sports forecourts are drawn before pedestrian lanes.
    major=join(w.stroke() for w in p.ways if w.kind in ('avenue','road'))
    inside=join([p.pit,p.water,p.bridgebed.buffer(-.35,quad_segs=1)])
    floors(s,major.difference(inside),.76,'rd_asphalt',tol=.09)
    floors(s,p.lanes.difference(major).difference(inside),.76,'rd_lane',tol=.09)
    mask=join([base,p.lanes])
    for key in ['rd_granite','rd_tile','rd_slab','rd_court','rd_lab']:
        g=join(plazas[key]).difference(mask)
        if key=='rd_lab':continue # grass between the pads and narrow concrete spokes
        floors(s,g,1.68,key,tol=.15)
        mask=mask.union(g)
    # Walks alternate grey slabs, rust-coloured herringbone on the south
    # estate, and fine aggregate in the winding garden.
    estate=join(w.stroke() for w in p.ways if w.kind=='estate')
    garden=p.pathbeds.difference(estate).difference(mask)
    floors(s,garden,2.18,'rd_path',tol=.155)
    floors(s,estate.difference(mask),2.18,'rd_red',tol=.11)
    mask=mask.union(p.pathbeds)
    # Only a narrow margin outside a wall gets a concrete apron. Leaving
    # the centre under the building empty avoids bright squares at windows.
    apron=p.aprons.simplify(1.1).difference(mask).difference(p.sites.simplify(1.1)).difference(p.paving)
    floors(s,apron,1.24,'rd_rough',tol=.36)
    shoulder=p.paving.difference(mask)
    floors(s,shoulder,4.82,'rd_walk',tol=.09)
    # Curb returns are interrupted by every walk and lowered apron. Full
    # sections have a shallow matching hull beneath the pavement.
    interrupts=join([p.foot,p.pathbeds,p.pit,p.bridgebed]).buffer(.44,quad_segs=2)
    edges=p.lanes.boundary.difference(interrupts)
    walls=[]
    for chain in parts(edges,LineString):
        line=chain.simplify(.12)
        for x,y,X,Y,length,tx,ty in walk(list(line.coords)):
            if length<.48:continue
            a=(round(x*48,3),round(y*48,3));b=(round(X*48,3),round(Y*48,3))
            # Find which side faces the road. Both the outside of long road
            # islands and their inner holes occur in the same union.
            mx=(x+X)*.5;my=(y+Y)*.5
            if geo.contains_xy(p.lanes,mx-ty*.31,my+tx*.31):
                a,b=b,a;tx,ty=-tx,-ty
            # The right hand side now faces the lane.
            walls.append((a,b,tx,ty,length))
    p.kerbs=walls
    for a,b,u,v,d in walls:
        wall(s,a,b,-1,5.16,'rd_curb')
        band(s,a,b,8.8,5.22,'rd_nose',offset=3.6)
        if d>=2.3:
            q=(a[0]-v*19,a[1]+u*19);r=(b[0]-v*19,b[1]+u*19)
            # A clipped 39-HU wide curb strip gives the player a real
            # threshold at the edge but never stops a chair or a normal step.
            beam(s,q,r,39,0,5,ground=True)
        if d>=4.4:
            band(s,a,b,12,1.04,'rd_gutter',offset=-6.6)
        if d>14:
            s.tier=1
            count=max(1,round(d/27))
            for i in range(count):
                t=(i+.29)/count
                x,y=a[0]+(b[0]-a[0])*t+v*12,a[1]+(b[1]-a[1])*t-u*12
                patch(s,(x,y),37,19,degrees(atan2(v,u)),1.28,'scare_rd_drain')
            s.tier=0
    # The principal avenues pick up a tactile strip and a weathered paint line.
    s.group='site'

def markings(s,p):
    s.group='roadpaint';s.tier=0
    # Only intersections between independent motor routes interrupt a line.
    # A change in the number of sample points along a curve is not a junction.
    main=[w for w in p.ways if w.kind in ('avenue','road')]
    targets=[w for w in p.ways if w.motor]
    centers=[w.path for w in targets]
    tree=geo.STRtree(centers)
    stops=[]
    for w in main:
        near=[targets[j] for j in tree.query(w.path,predicate='dwithin',distance=1.3)
              if targets[j].code!=w.code]
        intr=[]
        for j in near:
            for q in parts(w.path.intersection(j.path),Point):
                v=w.path.project(q)
                if any(abs(v-k)<6 for k in intr):continue
                intr.append(v)
        sections=[]
        cur=0
        for v in sorted(intr):
            if v-cur>=9:sections.append((cur,v-7.3,cur>0,True))
            cur=v+7.3
        if w.path.length-cur>1.2:sections.append((cur,w.path.length,cur>0,False))
        if not intr:sections=[(0,w.path.length,False,False)]
        for l,h,begin,end in sections:
            if h-l<1:continue
            line=substring(w.path,l,h).simplify(.145)
            for x,y,X,Y,d,u,v in walk(list(line.coords)):
                if d<1.3:continue
                a=(x*48,y*48);b=(X*48,Y*48)
                if d>=2.8:
                    key='scare_rd_center' if w.kind=='avenue' and w.width>=8 else 'scare_rd_dash'
                    band(s,a,b,23,1.33,key)
                if w.kind=='avenue' and d>=2.3:
                    for sign in (-1,1):
                        band(s,a,b,7.3,1.34,'scare_rd_side',offset=sign*(w.width*24-21))
                        if d<9.6:continue
                        m=Point((x+X)/2-sign*(w.width/2+1.26)*v,(y+Y)/2+sign*(w.width/2+1.26)*u)
                        if p.foot.distance(m)<.1:continue
                        s.tier=1
                        band(s,a,b,15.5,5.29,'scare_rd_paving',offset=sign*(w.width*24+60))
                        s.tier=0
            for pos,sign,enabled in [(l,1,begin),(h,-1,end)]:
                if not enabled or w.kind!='avenue' or h-l<10:continue
                a=w.path.interpolate(pos+sign*1.78);b=w.path.interpolate(pos+sign*2.0)
                theta=degrees(atan2(b.y-a.y,b.x-a.x))
                if any(a.distance(z)<9.5 for z in stops):continue
                stops.append(a)
                patch(s,(a.x*48,a.y*48),149,w.width*48-12,theta,1.68,'scare_rd_cross')
                if h-l>29:
                    u,v=cos(radians(theta)),sin(radians(theta))
                    patch(s,(a.x*48+u*371-v*87,a.y*48+v*371+u*87),153,51,theta+180,1.6,'scare_rd_arrow')
    p.crossings=stops
    # Grooves, oil tide marks and round inspection covers in the wheel tracks.
    rng=Random(210474)
    s.tier=1
    for w in targets:
        d=rng.uniform(4,12)
        while d<w.path.length-2:
            a=w.path.interpolate(d);b=w.path.interpolate(d+1.6)
            alpha=atan2(b.y-a.y,b.x-a.x)
            shift=rng.uniform(-14,14)+rng.choice((-1,1))*(w.width*9.4)
            k=rng.randrange(8)
            if k<2:skin,L,W='scare_rd_cover',41,41
            elif k<4:skin,L,W='scare_rd_patch',rng.randint(104,215),rng.randrange(73,142)
            elif k==4:skin,L,W='scare_rd_brake',rng.randint(208,453),61
            elif k<7:skin,L,W='scare_rd_tar',rng.randint(159,283),rng.randrange(93,198)
            else:skin,L,W='scare_rd_sweep',rng.randint(91,160),rng.randrange(73,155)
            patch(s,(a.x*48-shift*sin(alpha),a.y*48+shift*cos(alpha)),L,W,
                  degrees(alpha)+rng.uniform(-6,6),1.54,skin)
            d+=rng.uniform(17,36)
    s.group='site';s.tier=0

def build(s,p):
    geo.prepare(p.lanes)
    paths(s,p)
    markings(s,p)

