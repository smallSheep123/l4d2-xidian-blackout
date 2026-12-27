"""Ground-level crossings, with built-through rooms and deep window reveals.

The east E passage is on the line from the north-south service road south of
the building to the road between D and F. The central portal is an inferred
continuation of the landscaped axis. Keep both free in plan and in section.
"""
from .world import xy,ext
from .teaching_forms import lit,side,trim,wing
from .fixtures import prop,hull


def _corner(s,title,l,b,r,t,f,wall,soffit):
    """Opaque wing at a corner, its inhabited end opening into the covered hall."""
    if r<=l:return
    s.block(title,l/48,b/48,r/48,t/48,soffit,'brick')
    for face,q,m in ((f,wall,'ed_cold'),(5-f,b if f==3 else t,'ed_front')):
        side(s,face,q,l,r,21,soffit-16,m,width=640)
        trim(s,l,q-9,4,r,q+9,20,'stone',(face,5))
        trim(s,l,q-11,soffit-17,r,q+11,soffit,'iron',(face,4))


def _counter(s,x,y,sx,sy):
    """Narrow duty station against the back of a bay, facing its side door."""
    u=x-sx*29
    v=y+sy*38
    prop(s,'workdesk','office/desk_01',u,v,6,180 if sx==1 else 0)
    prop(s,'chair','interiors/chair_office2',u-sx*42,v+sy*9,6,-8 if sx==1 else 172)
    prop(s,'books','interiors/books02',u+sx*4,v+sy*32,38,17)
    prop(s,'clipboard','interiors/clipboard01',u-sx*7,v+sy*8,38,94)
    prop(s,'desklamp','interiors/lamp_table01',u+sx*6,v-sy*26,38,155 if sx==1 else 24)
    hull(s,u-23,v-49,6,u+23,v+49,39)
    f=0 if sx==1 else 1
    side(s,f,x,v-88,v+51,69,142,'notice__2' if sy==1 else 'notice__4',offset=4)


def _room(s,title,x0,y0,sx,sy,depth,distance,z):
    """Side room with an internal service door and a deep outward-facing sill.

    X0 is the edge of the through lane. Y0 is the edge of the long corridor.
    There are no invisible blockers or decals over the entrance.
    """
    x1=x0+sx*depth
    y1=y0+sy*distance
    l,r=sorted((x0,x1))
    b,t=sorted((y0,y1))
    s.site(title,l/48,b/48,r/48,t/48,z)
    s.pave(l,b,0,r,t,6,'tile')
    def piece(u,v,U,V,h,H,mat='stone',solid=True):
        a,A=sorted((x0+sx*u,x0+sx*U))
        q,Q=sorted((y0+sy*v,y0+sy*V))
        if solid:s.box(a,q,h,A,Q,H,mat,structural=True)
        else:trim(s,a,q,h,A,Q,H,mat)
    # Two unobstructed axes around a real corner, with a clerestory overhead.
    mid=distance//2
    for a,A in ((0,mid-61),(mid+61,distance-16)):
        piece(0,a,15,A,0,z)
    piece(0,mid-61,15,mid+61,139,z,'iron')
    piece(0,mid-59,17,mid+59,144,z-9,'glazing',False)
    for a,A in ((15,88),(225,depth-16)):piece(a,0,A,15,0,z,'brick')
    piece(88,0,225,15,134,z,'iron')
    piece(91,-1,222,16,140,z-9,'glazing',False)
    piece(depth-16,0,depth,distance,0,z,'inside')
    # A genuine 82-HU-high aperture with jambs and recessed bronze lintel.
    piece(0,distance-16,depth-16,distance,0,52,'brick')
    piece(0,distance-16,depth-16,distance,134,z,'brick')
    for a,A in ((0,26),(depth-43,depth-16)):
        piece(a,distance-16,A,distance,52,134,'stone')
    piece(21,distance-22,depth-36,distance+9,46,53,'stone',False)
    piece(21,distance-19,depth-36,distance+6,133,140,'iron',False)
    for k in (26,depth-49):piece(k,distance-9,k+6,distance-3,52,134,'iron',False)
    piece(26,distance-8,depth-43,distance-5,112,117,'iron',False)
    # A white radiator below the aperture. Only the sill projects beyond it.
    c=depth//2
    piece(c-64,distance-27,c+64,distance-16,11,47,'silver',False)
    side(s,2 if sy==1 else 3,y1-sy*27,(l+r)//2-64,(l+r)//2+64,12,47,'ed_rad')
    for v in (20,42):piece(c-78,distance-22,c-63,distance-19,v,v+3,'silver',False)
    piece(c-80,distance-24,c-77,distance-21,9,z,'silver',False)
    lit(s,(l+r)//2,(b+t)//2,z,cold=sy<0)
    _counter(s,x1-16*sx,(b+t)//2,sx,-sy)
    s.entrance(title,x0/48-sx*1.35,(b+t)/96,0 if sx==1 else 180)


def _portal(s,title,rect,gate,columns,detail):
    l,b,r,t=ext(*rect)
    L,R=map(lambda u:round(u*48),gate)
    y=(b+t)//2
    z=212
    wing(s,title+'上层',*rect,'labs',781,z=z)
    # A continuous slab over the full opening. The suspended ceiling, edging,
    # lights and junction box never hang below the required 170 HU headroom.
    s.skin(l,b,z-2,r,t,z,'ed_tile',(4,))
    s.pave(L,b,0,R,t,6,'tile')
    for l0,r0 in ((l,L),(R,r)):
        s.pave(l0,y-124,0,r0,y+124,6,'tile')
        n=max(1,round((r0-l0)/494))
        for i in range(n):lit(s,round(l0+(r0-l0)*(i+.5)/n),y,z,cold=i%2==0)
    for sx,x0,end in ((-1,L,l),(1,R,r)):
        for sy in (-1,1):
            y0=y+sy*124
            y1=b if sy<0 else t
            q,Q=sorted((y0,y1))
            depth=min(abs(end-x0),374) if (sx,sy) in detail else 0
            a,A=sorted((end,x0+depth*sx))
            _corner(s,title+'侧翼',a,q,A,Q,3 if sy<0 else 2,y0,z)
            if depth:
                assert depth>=300,(title,depth)
                _room(s,title+('西' if sx<0 else '东')+('南' if sy<0 else '北')+'侧室',
                      x0,y0,sx,sy,depth,Q-q,z)
            else:
                f=0 if sx==1 else 1
                side(s,f,x0,q+4,Q-4,43,161,'ed_day' if sy==1 else 'ed_cold',width=300)
                trim(s,x0-10,q,37,x0+10,Q,44,'stone',(f,4,5))
                trim(s,x0-12,q,157,x0+12,Q,176,'iron',(f,4))
                for u in (q+8,Q-8):
                    trim(s,x0-13,u-7,12,x0+13,u+7,z,'stone',(f,2,3))
    left,right=map(lambda u:round(u*48),columns)
    for x in (left,right):
        for v in (b+45,y-168,y+168,t-45):
            s.box(x-16,v-16,6,x+16,v+16,z,'stone',structural=True)
            trim(s,x-18,v-18,6,x+18,v+18,18,'iron',(0,1,2,3,5))
            trim(s,x-20,v-20,z-16,x+20,v+20,z,'silver',(0,1,2,3,4))
        trim(s,x-17,b,z-22,x+17,t,z,'stone',(0,1,2,3,4))
    for v in (b+45,t-45):
        trim(s,L,v-18,z-26,R,v+18,z,'stone',(2,3,4))
        for q in (left+69,right-69):lit(s,q,v,z-26)
    for v in (y-167,y+167):
        for f in (.25,.75):lit(s,round(left+(right-left)*f),v,z-2,cross=True,cold=f>.5)
    # A thin recessed drainage strip, boundary kerbs and a scuffed lower band.
    for q in (L+21,R-21):
        trim(s,q-4,b,6,q+4,t,7,'iron',(5,))
    for q,f in ((b,2),(t,3)):
        trim(s,L-43,q-24,190,R+43,q+24,z+21,'silver',(0,1,4,5,f))
        trim(s,L-45,q-26,187,R+45,q+26,194,'iron',(0,1,4,f))
        for x in (L-31,R+31):
            trim(s,x-14,q-12,5,x+14,q+12,781,'stone',(0,1,f))
    return l,b,r,t


def e_west(s):
    return _portal(s,'E 楼中央门厅',(508,601,562,616),
                   (525.9,545.1),(529.25,541.75),{(-1,-1),(1,1)})


def e_east(s):
    return _portal(s,'E 楼东穿堂',(591,602.5,614.5,617),
                   (593.25,607.75),(595,606.25),{(1,-1)})
