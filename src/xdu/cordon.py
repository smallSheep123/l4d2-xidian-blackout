"""Bound individual chapters on the public circulation network.

Close *branches*, not lawns already fenced, nor every street edge. Trace the
part of each closing line that can actually be approached. If a street is
already interrupted by a building, a bank, a pond or a garden fence there is
no reason to install a second row of mesh on the far side.
"""
from math import ceil,floor,hypot,degrees,atan2,dist
import shapely as geo
import numpy as np
from shapely import box,LineString,Point,Polygon
from scipy.ndimage import binary_propagation,maximum_filter
from random import Random
from .world import SCALE,xy,ext,offset
from .grade import Ground
from .planar import beam,wall,walk,parts,join
from source import HIDE

# Width in HU to either side of the chosen ways. Dense entertainment areas
# retain courtyards. Open playing fields stay open for kiting.
RADIUS={1:836,2:806,3:831,4:694,5:836,6:822,7:860,8:755,9:809,10:840,
        11:803,12:768,13:725,14:731,15:797}

# Keep these spaces whole when the chapter uses them. The exterior limits
# follow the nearest road on the other side of the wall or field.
POCKETS={
 3:[(685,356,695,375),(735,433,746,444),(675,476,695,491),(602,349,673,414),(646,399,681,417),(775,272,798,311),(725,291,794,356),(677,399,729,455),(778,215,934,231),(908,198,935,227)],
 7:[(267,585,409,656),(141,657,224,718),(180,712,194,729)],
 1:[(837,502,933,528),(939,572,992,623),(851,599,891,634),(849,572,949,637)],
 # Wrap the NE fountain. Cutting diagonally across the coping breaks
 # the fence at the water and leaves a jump-through gap in the mesh.
 2:[(947,416,969,455),(822,197,937,262),(872,354,951,424),(877,297,945,352),(857,236,951,293),
    (937,449,951,464)],
 5:[(152,717,166,725),(275,255,321,301),(289,253,345,296),(213,326,279,384)],
 6:[(88,592,97,603),(130,564,139,573),(0,373,118,512),(30,548,90,609),(96,501,130,557),(102,621,136,675)],
 8:[(445,421,455,430),(394,461,540,558),(338,516,460,580),(499,478,571,551),(474,438,543,479)],
 9:[(500,571,535,619),(532,597,598,654),(590,512,606,675),(472,673,594,801),(475,624,597,674)],
 10:[(785,643,892,685),(777,727,864,818)],
 11:[(905,700,921,708),(900,939,959,979),(875,837,896,853)],
 12:[(602,810,610,820),(612,812,697,837),(595,823,700,844),(720,936,783,993),(608,844,701,896),(707,857,749,952)],
 13:[(600,965,609,974),(579,817,597,860),(435,819,497,855),(468,854,504,978),(556,851,592,980),(500,942,564,982)],
 14:[(252,911,268,950),(300,828,365,924),(333,833,394,887),(264,915,327,996),(184,881,277,912)],
 15:[(12,713,128,844),(-3,847,126,993)]
}

def zone(s):
    ox,oy=s.campus_origin
    def shifted(q):return box(*offset(ext(*q),-ox,-oy))
    masks=[s.guide.simplify(94,preserve_topology=False).buffer(RADIUS[s.chapter],quad_segs=2,
                                                      join_style=1)]
    masks.extend(shifted(q).buffer(76,quad_segs=1) for sector in s.ch.sectors for q in POCKETS.get(sector,()))
    for x,y,w,d in s.cores.values():
        masks.append(box(x-w*.5-164,y-d*.5-164,x+w*.5+164,y+d*.5+164))
    for f in s.upper:
        masks.append(box(*f['bounds']).buffer(144,quad_segs=1))
        for x,y,dx,dy,w,n,run,rise in f['stairs']:
            masks.append(LineString([(x,y),(x+n*dx*run,y+n*dy*run)]).buffer(w/2+148,quad_segs=1))
    for f in s.rooms.values():masks.append(box(*f['bounds']).buffer(288,quad_segs=1))
    for x,y,X,Y,z in s.depressions:
        if s.guide.distance(box(x,y,X,Y))<880:masks.append(box(x,y,X,Y).buffer(196,quad_segs=1))
    # Remove small slivers on the perimeter but retain major closed loops.
    region=join(masks).buffer(145,quad_segs=1,join_style=2,mitre_limit=2).buffer(-145,quad_segs=1,join_style=2,mitre_limit=2)
    region=region.simplify(94)
    assert region.geom_type=='Polygon'
    region=Polygon(region.exterior.coords,[q.coords for q in region.interiors if Polygon(q).area>340*340])
    return region

def trims(s,shell):
    # Flood only the ground around the routed components. Keep additional
    # seeds across bridge decks and inside the separate raised entrances.
    grid=Ground(s,s.bounds,margin=7)
    geo.prepare(shell)
    free=grid.free&geo.contains_xy(shell,grid.xc[None,:],grid.yc[:,None])
    seed=np.zeros_like(free)
    for x,y,*rest in [s.start,s.end,*s.walk]:
        j,i=grid.coord(x,y)
        seed[j-2:j+3,i-2:i+3]=True
    live=binary_propagation(seed&free,mask=free)
    pad=maximum_filter(live,size=7)
    for ring in (shell.exterior,*shell.interiors):
        for x,y,X,Y,W,u,v in walk(list(ring.coords)):
            count=max(1,ceil(W/20));step=W/count
            active=False
            for i in range(count+1):
                valid=False
                if i<count:
                    j,k=grid.coord(x+u*(i+.5)*step,y+v*(i+.5)*step)
                    valid=0<=j<grid.h and 0<=k<grid.w and pad[j,k]
                if valid and not active:
                    st=max(0.,(i-1)*step);active=True
                if active and not valid:
                    ed=min(W,(i+1)*step);active=False
                    yield (x+st*u,y+st*v),(x+ed*u,y+ed*v)

def mark(s,a,b,style,seed=0,*,z=0,H=145):
    """A single barrier, with supports in the hull and bounded overhang."""
    x,y=a;X,Y=b
    W=hypot(X-x,Y-y)
    if W<.45:return
    u=(X-x)/W;v=(Y-y)/W
    yaw=degrees(atan2(v,u))-90
    def at(d,side=0):
        return (x+u*d-v*side,y+v*d+u*side)
    rng=Random(seed)
    heavy=style in ('solid','gate')
    obj=beam(s,a,b,13 if heavy else 9,z,H,extra=6)
    if obj:obj.transparent=not heavy
    if style=='mesh':
        wall(s,a,b,z,H,'scare_rd_wire')
        return
    if style=='rail':
        # Stock tarped fencing and original razor wire. The closing panel
        # is a physical part of the wall, not an invisible player clip.
        pos=0.
        while pos+256<=W:
            s.prop('screen256','models/props_urban/fence_cover001_256.mdl',*at(pos+128),z,yaw)
            pos+=256
        if W-pos>1:wall(s,at(pos),b,z,H,'scare_rd_wire')
    elif style=='wire':
        pos=0.
        while pos+256<=W:
            s.prop('wire256','models/props_urban/fence001_256.mdl',*at(pos+130),z,yaw)
            pos+=256
        if W-pos>1:wall(s,at(pos),b,z,128,'scare_rd_wire')
    elif style in ('solid','gate'):
        # Temporary corrugated works panel. The sheet has a painted face
        # on each side and a galvanized top and lower edge.
        wall(s,at(0,4),at(W,4),z,H-10,'cp_sheet')
        wall(s,at(W,-4),at(0,-4),z,H-10,'cp_sheet')
        for h in (z+1,H-13):
            wall(s,at(0,5),at(W,5),h,h+4,'silver')
            wall(s,at(W,-5),at(0,-5),h,h+4,'silver')
    else:
        wall(s,a,b,z,H-19,'scare_rd_wire')
    if W>125:
        wall(s,at(0,1.2),at(W,1.2),H-22,H+14,'scare_cp_spiral')
    if W>320 and style in ('solid','gate','rail','wire'):
        # Place the concrete foot with the post, away from the traffic line.
        p=128
        while p+65<W:
            if rng.random()<.69:
                s.prop('barrier','models/props_c17/concrete_barrier001a.mdl',*at(p),z+2,yaw)
            p+=256
    if W>190 and rng.random()<.54:
        m=max(60,min(W-60,rng.uniform(.28,.72)*W))
        key=rng.choice(['scare_cp_tape','scare_cp_tarp','scare_cp_memo'])
        a1,a2=at(m-58,8),at(m+58,8)
        wall(s,a1,a2,z+40,z+112,key)

def trim_coils(s):
    """Fit the wire crown below a continuous soffit over the whole span.

    Closed branches can start under an arcade. The solid fence already
    reaches the soffit. Keep the visual roll in the free space, leaving
    less than a post width allowance around its two anchors.
    """
    canopies=[o.b for o in s.boxes if 123<=o.b[2]<159 and o.b[5]-o.b[2]>=5
              and o.mats[4]!=HIDE and not getattr(o,'owner',None) and not getattr(o,'transparent',False)]
    for idx,(group,tier,face,material) in enumerate(s.surfaces):
        if material!='scare_cp_spiral':continue
        x,y,lo=face[0]
        u,v,hi=face[2]
        top=min((base-1 for a,b,base,A,B,_ in canopies
                 if a-6<=min(x,u) and max(x,u)<=A+6
                 and b-6<=min(y,v) and max(y,v)<=B+6),default=hi)
        if top>=hi:continue
        foot=min(lo,top-28)
        s.surfaces[idx]=(group,tier,tuple((px,py,top if h==hi else foot) for px,py,h in face),material)


def install(s):
    shell=zone(s)
    pieces=list(trims(s,shell))
    s.cordon_zone=shell
    s.cordon=[]
    old=s.group,s.tier
    s.group='closures';s.tier=0
    rng=Random(s.chapter*9227)
    for k,(a,b) in enumerate(pieces):
        if dist(a,b)<.5:continue
        kind='mesh' if dist(a,b)<220 else rng.choice(['mesh','rail','wire','solid','mesh','wire','net'])
        h=128 if kind=='mesh' else 145
        mark(s,a,b,kind,rng.randrange(40000),H=h)
        s.cordon.append((a,b,kind))
    s.group,s.tier=old

