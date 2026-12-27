"""Site checkpoints beside public ways or in existing campus buildings.

These are offsets in the common survey frame of the two sectors. The room
and door hinges are invariant. A service wing may join an existing masonry
wall, a covered arcade or a planted return in the terminal street. Neither
the centreline nor a stair, door or trigger is used as a player clip.
"""
from math import dist,ceil
from shapely import Point,LineString,Polygon
from source import HIDE,collision_brush
from .planar import beam,wall,band,walk
from .barrier_details import _outline
from .shelter import _Frame

# The leading face is west, east, south, north. The passage, not the
# crossover mechanism, determines which surfaces can be seen in each map.
BAYS={
 5:((-99,208,86,466,170),),
 11:((-119,208,61,457,169),),
}
STYLE={
 1:('ws_brick','wc_sill','sh_privacy'),2:('lv_limestone','wr_zinc','ws_eastglass'),
 3:('so_pier','stone','sh_roller'),4:('so_pier','so_stack','sh_privacy'),
 5:('lv_clay','stone','sh_privacy'),6:('ws_brick','wr_zinc','ws_eastglass'),
 7:('plaster','wr_oak','sh_privacy'),8:('lv_limestone','stone','ws_eastglass'),
 9:('plaster','wr_zinc','sh_roller'),10:('so_rib','wc_sill','ws_eastglass'),
 11:('lv_clay','stone','sh_privacy'),12:('lv_limestone','iron','sh_roller'),
 13:('brick','wr_zinc','sh_roller'),14:('lv_clay','stone','sh_privacy')
}


def _bays(s,r):
    i=r['index'];X,Y=r['center']
    old=r['entering']
    material,sill,glass=STYLE[i]
    def make(l,b,z,t,u,h,m,solid=False,skins=None):
        o=s.box(X+l,Y+b,z,X+t,Y+u,h,m,structural=solid,
                sides=skins or {},mode='fit' if skins else 'tile')
        if not solid:o.visual_only=o.full=True
        return o
    def wing(l,b,t,u,h,face,style):
        """Wall mass with independently deep light openings, jambs, a
        plinth and eaves. A utility shutter or clerestory fits its bay.
        """
        make(l,b,0,t,u,h,material,True)
        if face is None:return
        if face==0:x,y,a,d=l,u,270,u-b
        if face==1:x,y,a,d=t,b,90,u-b
        if face==2:x,y,a,d=l,b,0,t-l
        if face==3:x,y,a,d=t,u,180,t-l
        # The visible side is local -Y. Rotate the front along each wing.
        def skin(a0,k0,z,a1,k1,Z,m,face_key=None):
            x1,y1=x+a0*ca+k0*sa,y+a0*sa-k0*ca
            x2,y2=x+a1*ca+k1*sa,y+a1*sa-k1*ca
            make(min(x1,x2),min(y1,y2),z,max(x1,x2),max(y1,y2),Z,m,
                  skins={face:face_key} if face_key else None)
        ca,sa=((1,0),(0,1),(-1,0),(0,-1))[a//90]
        skin(1,0,1,d-1,4,25,'stone')
        skin(0,0,h-12,d,13,h+1,sill)
        if h>208:
            skin(2,0,147,d-2,8,157,'stone')
        if d<89:return
        count=max(1,round(d/(167 if style==1 else 192)))
        for j in range(count):
            a0=int(j*d/count);a1=int((j+1)*d/count)
            w=a1-a0
            l0=a0+max(11,w//7)
            t0=a1-max(12,w//6)
            bottom,top=(31,124) if glass=='sh_roller' else ((84,129) if style==1 else (51,126))
            if t0-l0<35:continue
            skin(l0,0,bottom,t0,2,top,'iron',glass)
            skin(l0-5,0,bottom-5,t0+5,9,bottom,sill)
            for v in (l0,t0-4):skin(v,2,bottom,v+4,7,top,'wc_metal')
            if glass!='sh_roller':
                m=(l0+t0)//2
                skin(m-2,2,bottom,m+2,6,top,'iron')
            if h>240:
                skin(l0,0,181,t0,3,h-26,'iron','ws_eastglass')
                skin(l0-3,0,175,t0+3,6,181,'stone')
    sideface=1 if old else 0
    for j,dims in enumerate(BAYS.get(i,())):wing(*dims,sideface,j)
    if i==14:
        # The west passage now runs to the street under the same wing.
        # The shallow north return faces the yard in both maps and
        # separates this passage from the previous approach.
        wing(-478,167,-240,208,168,3,0)
    if i==4:
        # Occupy the redundant bay under the dorm, leaving only the
        # crossing that leads to the live door. The returns meet the
        # original wing under its roof. On the other side it opens west.
        if old:wing(-478,-208,-240,166,163,3,0)
        else:wing(-72,208,242,416,165,3,0)
    if i in (5,11):
        # Back of the old hatch and the unused turning bay.
        dist0=526 if i==5 else 496
        if old:wing(-dist0,-207,-240,167,166,3,1)
        else:wing(240,-207,dist0,174,166,3,0)
# Terminal service wings. The line on each side runs from its own wall
# outwards. Additional support is necessary only on the far side of the
# apron, never across either door leaf. Where a host has side walls the
# building itself provides the stop.
ENDPOINTS={
 5:(((0,445),(-35,1492)),),
 11:(((-16,440),(-53,970)),),
}

def _links(s,r,obstacles):
    k=r['index']
    X,Y=r['center']
    style=STYLE[k]
    paths=ENDPOINTS
    if k not in paths:return []
    done=[]
    from shapely.ops import substring
    for j,line in enumerate(paths[k]):
        link=LineString([(x+X,y+Y)for x,y in line])
        # First contact with an opaque actual wall or the edge of the
        # playable area, ignoring detached lamp posts and tree trunks.
        limits=[]
        for hit in obstacles.query(link,predicate='intersects'):
            q=obstacles.geometries[hit].intersection(link)
            d=link.project(q.centroid) if q.geom_type=='Point' else min(link.project(Point(z)) for z in geo_points(q))
            if d>12:limits.append(d)
        if limits and min(limits)<link.length-1:link=substring(link,0,min(limits)+3)
        if link.length<3:continue
        for x,y,x2,y2,W,u,v in walk(list(link.coords)):
            if W<1:continue
            a,b=(x,y),(x2,y2)
            def pt(h,d):return x+h*u-v*d,y+h*v+u*d
            h=136
            o=beam(s,a,b,26,0,h,extra=3)
            if not o:continue
            # The screen changes from the masonry toe to ventilated
            # service panels. It is opaque and reads from both approaches.
            mat=style[0]
            for side in (-1,1):
                A=pt(0,side*13);B=pt(W,side*13)
                if side==1:A,B=B,A
                wall(s,A,B,0,28,'rd_cast')
                wall(s,A,B,28,h-7,mat)
                wall(s,A,B,h-7,h,style[1])
            band(s,a,b,26,h,style[1])
            for v0 in (0,W):
                a0,b0=pt(v0,13),pt(v0,-13)
                if v0:a0,b0=b0,a0
                wall(s,a0,b0,0,h,mat)
            if W>184:
                count=max(1,round(W/187))
                for m in range(count):
                    t=(m+.53)*W/count
                    w=min(W/count*.34,71)
                    for side in (-1,1):
                        a0,b0=pt(t-w,side*13.8),pt(t+w,side*13.8)
                        if side==1:a0,b0=b0,a0
                        wall(s,a0,b0,43,h-19,'so_stack')
            done.append((a,b))
    return done


def geo_points(g):
    if hasattr(g,'geoms'):
        for q in g.geoms:yield from geo_points(q)
    elif g.geom_type=='Polygon':yield from g.exterior.coords
    else:yield from g.coords


def _forecourt(s):
    # The two sectors inherit the same planted strip. Keep the building
    # envelope and both approaches free of shrubs, trunks and low branches.
    # Delete the actual trunk collider together with its corresponding tree.
    clear=[]
    for r in s.rooms.values():
        l,b,t,h=r['bounds']
        clear.append((l-86,b-86,t+86,h+86))
        for j,(x,y,yaw) in enumerate(r['ports']):
            f=_Frame(x,y,(yaw+180*(1-j))%360,0)
            clear.append(f.rect(0,-137,265,137))
    def outside(x,y):
        return not any(l<x<t and b<y<h for l,b,t,h in clear)
    s.props[:]=[p for p in s.props if p.get('_group')!='grove' or
                p['kind'] not in ('tree','understory') or outside(*p['origin'][:2])]
    s.boxes[:]=[o for o in s.boxes if o.group!='park_tree' or
                outside((o.b[0]+o.b[3])/2,(o.b[1]+o.b[4])/2)]


def install(s):
    import shapely as geo
    if not s.rooms:return
    old=s.group,s.tier
    try:
        s.group,s.tier='transition_edge',0
        _forecourt(s)
        obs=geo.STRtree([s.cordon_zone.boundary]+[Polygon(_outline(o)) for o in s.boxes
                if collision_brush(o) and o.b[2]<=16 and o.b[5]>=110 and not getattr(o,'base',False)
                and not o.group.startswith('xd_') and o.group not in ('park_tree','grove','traffic','public_furniture')
                and max(o.b[4]-o.b[1],o.b[3]-o.b[0])>=62])
        for i,r in s.rooms.items():
            if i in (4,5,11,14):_bays(s,r)
            r['returns']=_links(s,r,obs)
    finally:s.group,s.tier=old

