"""Building parts for the teaching district. Footprints are raw OSM campus units.

Small mouldings, treads, rails and fixtures use HU. Structural walls remain
independent of facade panels and the near-only detail pass.
"""
from .world import ext,xy
from source import HIDE


def near(s,box,*args,**kw):
    tier=s.tier
    s.tier=1
    try:return box(*args,**kw)
    finally:s.tier=tier


def trim(s,l,b,z,r,t,h,material,faces=(0,1,2,3,4,5),mode='tile'):
    return near(s,s.skin,l,b,z,r,t,h,material,faces=faces,mode=mode)


def lit(s,x,y,z,*,cross=False,cold=False,dim=False):
    a,c=(10,57) if cross else (57,10)
    trim(s,x-a-3,y-c-3,z-8,x+a+3,y+c+3,z,'iron',(0,1,2,3,4))
    if dim:return
    trim(s,x-a,y-c,z-10,x+a,y+c,z-8,'tube',(4,))
    s.pools.append((x,y,z-36,(51,78,90) if cold else (97,81,48),361))


def side(s,face,q,u,v,z,h,key,*,width=1056,offset=2,detail=False):
    """Flush panels with a fixed number of windows and repeated vertical seams."""
    if v-u<=1 or h<=z:return
    n=max(1,round((v-u)/width))
    painter=trim if detail else lambda s,*a:s.skin(*a)
    q+=offset*(1 if face%2 else -1)
    lo,hi=(q-1,q) if face%2 else (q,q+1)
    for i in range(n):
        a=u+round((v-u)*i/n)
        b=u+round((v-u)*(i+1)/n)
        bounds=(lo,a,z,hi,b,h) if face<2 else (a,lo,z,b,hi,h)
        painter(s,*bounds,key,(face,),'fit')


def parapet(s,l,b,r,t,h,cornice='stone'):
    """Thin overlapping drip lip with a darker recessed strip below it."""
    s.skin(l-13,b-13,h-9,r+13,t+13,h+9,cornice,(0,1,2,3,4,5))
    trim(s,l-6,b-6,h-18,r+6,t+6,h-9,'iron',(0,1,2,3))


def wing(s,title,l,b,r,t,profile='sand',h=780,*,z=0,ends=(0,1),fronts=(2,3),par=True):
    """Clad a solid return or an overhead connector. Never seal a core door."""
    assert r>l and t>b,(title,l,b,r,t)
    a,v,A,V=ext(l,b,r,t)
    palette='stone' if profile in ('studio','archive','louvre') else 'brick'
    s.block(title,l,b,r,t,h,palette,z=z,sides={4:'ceiling'})
    for f,q in enumerate((a,A,v,V)):
        if f not in ends and f not in fronts:continue
        lo,hi=(v,V) if f<2 else (a,A)
        if hi-lo<175:continue
        if f in ends and profile not in ('louvre','mesh','archive','office','annex') and hi-lo<1270:
            # Full-height glass slot set into the return of the stair enclosure.
            c=(lo+hi)//2
            half=min((hi-lo)//4,154)
            side(s,f,q,c-half,c+half,z+18,h-14,'ed_glass')
            for u in (c-half,c+half):
                if f<2:trim(s,q-21,u-11,z+11,q+21,u+11,h-12,'silver',(f,2,3))
                else:trim(s,u-11,q-21,z+11,u+11,q+21,h-12,'silver',(0,1,f))
        else:
            upper=z>0 and profile not in ('glass','louvre')
            if profile in ('louvre','mesh'):
                if f<2:s.skin(q-2,lo,z+1,q+2,hi,h-9,'ed_'+profile,(f,))
                else:s.skin(lo,q-2,z+1,hi,q+2,h-9,'ed_'+profile,(f,))
            else:side(s,f,q,lo,hi,z+1,h-9,'ed_'+profile+('_upper' if upper else ''))
    if par:parapet(s,a,v,A,V,h)
    return a,v,A,V


def colonnade(s,x0,x1,y,z=163,spacing=364,mat='stone',skip=()):
    """A row of load-bearing piers. Coordinates in HU, skip spans at entrances."""
    count=max(1,round((x1-x0)/spacing))
    for i in range(count+1):
        x=round(x0+(x1-x0)*i/count)
        if any(a-21<x<b+21 for a,b in skip):continue
        s.box(x-18,y-18,0,x+18,y+18,z,mat,structural=True)
        trim(s,x-19,y-19,3,x+19,y+19,25,'iron',(0,1,2,3))
    s.skin(x0-25,y-23,z-18,x1+25,y+23,z,'iron',(0,1,2,3,4))


def _end_window(s,f,q,b,t,h,profile):
    """People approach the short returns before they see the long elevations."""
    if t-b<151:return
    inset=min(63,(t-b)//6)
    n=1 if t-b<380 else 2
    a,A=b+inset,t-inset
    m='ed_cold' if profile in ('annex','research','office') else 'ed_day'
    side(s,f,q,a,A,38,h-25,m,width=493,detail=True)
    delta=1 if f else -1
    l,r=sorted((q,q+delta*19))
    for u in (a,A):
        trim(s,l,u-8,33,r,u+8,h-15,'stone',(f,2,3,4))
    trim(s,l,a-10,31,r,A+10,39,'silver',(f,2,3,5))
    trim(s,l,a-10,h-28,r,A+10,h-18,'iron',(f,2,3,4))
    if n==2:
        u=(a+A)//2
        trim(s,l,u-4,39,r,u+4,h-28,'iron',(f,2,3))


def hall(s,title,l,b,r,t,profile='sand',h=780,*,axis=None,open_side=None,
         deck=162,south_cut=(),north_cut=()):
    """Separate ground wings on both sides of a lit passage.

    open_side=2 or 3 makes the passage a sheltered outer arcade with piers.
    Nothing is added in the gaps between halls. These are through routes.
    """
    a,v,A,V=ext(l,b,r,t)
    y=round(48*(axis if axis is not None else (b+t)/2))
    half=124
    if open_side==2:y=v+half+40
    if open_side==3:y=V-half-40
    assert v+half<y<V-half,title
    wing(s,title,l,b,r,t,profile,h,z=deck)
    for f,q,Q,face in [(2,v,y-half,3),(3,y+half,V,2)]:
        if f==open_side:
            colonnade(s,a+64,A-64,v+23 if f==2 else V-23,deck)
            continue
        inner=q if f==3 else Q
        spans=[(a,A)]
        opening=south_cut if f==2 else north_cut
        if opening:
            left,right=[round(i*48) for i in opening]
            assert a<left<right<A,title
            spans=[(a,left),(right,A)]
            s.pave(left,q,0,right,Q,6,'tile')
        for u,U in spans:
            s.site(title,u/48,q/48,U/48,Q/48,deck)
            s.box(u,q,0,U,Q,deck,'stone',structural=True)
            for face_id,wall,light in ((f,q if f==2 else Q,0),(face,inner,1)):
                n=max(1,round((U-u)/649))
                for k in range(n):
                    start=u+round((U-u)*k/n)
                    stop=u+round((U-u)*(k+1)/n)
                    slot=(u//17+face_id*3+k+light)%5
                    mat=('ed_front','ed_cold','ed_day','ed_cold','ed_cold')[slot]
                    if light and (k+face_id)%3==0:
                        mat='inside'
                    side(s,face_id,wall,start,stop,4,deck,mat)
            if U-u>500:
                trim(s,u,inner-6,5,U,inner+6,16,'iron',(face,5))
            if profile in ('ochre','sand','research','office','xy','annex','archive'):
                if u==a or opening:_end_window(s,0,u,q,Q,deck,profile)
                if U==A or opening:_end_window(s,1,U,q,Q,deck,profile)
            elif profile=='labs' and U-u<=700:
                _end_window(s,0,u,q,Q,deck,profile)
                _end_window(s,1,U,q,Q,deck,profile)
    s.pave(a,v if open_side==2 else y-half,0,A,V if open_side==3 else y+half,6,'tile')
    count=max(1,round((A-a)/461))
    for j in range(count):
        x=round(a+(A-a)*(j+.5)/count)
        lit(s,x,y,deck,cold=(j%3==2),dim=j%6==4)
        if j%3==0:
            # Bare conduit and a ribbed structural ceiling beam, well overhead.
            trim(s,x+91,y-half,deck-19,x+112,y+half,deck,'stone',(0,1,4))
    trim(s,a,y+77,deck-26,A,y+83,deck-20,'iron',(2,3,4))
    return a,v,A,V


def pier_bay(s,x,y,face,z,h,width=256,project=75,material='ed_glass'):
    """Box projecting from a stone end wall. x,y are on its face in HU."""
    a=x-width//2
    b=x+width//2
    v,V=sorted((y,y+project*(1 if face==3 else -1)))
    s.skin(a,v,z,b,V,h,'silver',(0,1,4,5))
    side(s,face,V if face==3 else v,a,b,z,h,material)
    for q in (a,b):trim(s,q-8,v-13,z,q+8,V+13,h,'stone',(0,1,face,4))
    for level in (z, h):
        trim(s,a-15,v-18,level-5,b+15,V+18,level+7,'silver',(0,1,face,4,5))


def cover(s,x0,x1,y0,y1,z=158):
    """A walk at grade, open at both ends. No second-floor navigation implied."""
    l,b,r,t=ext(x0,y0,x1,y1)
    s.pave(l,b,0,r,t,4,'deck')
    s.box(l-19,b,z,r+19,t,z+16,'stone',sides={4:'ceiling',5:'ed_louvre'},structural=True)
    for v in range(b+31,t,157):
        trim(s,l-21,v-5,z+11,r+21,v+5,z+23,'silver',(0,1,2,3,5))
    for x in (l+13,r-13):
        s.skin(x-12,b,z-15,x+12,t,z,'iron',(0,1,4))
        for y in (b+39,t-39):
            s.box(x-13,y-13,0,x+13,y+13,z,'iron',structural=True)
    for i in range(2):lit(s,(l+r)//2,b+(t-b)*(1+2*i)//4,z,cold=i==0)


def bridge(s,title,u,v0,v1,*,z=204):
    """Reachable raised gallery with two independent flights and open passage below.

    v0 and v1 are the edges of level landings. Treads project away from them.
    The two stair records meet the exact edges used by navmesh._ramp.
    """
    x,b=xy(u,v0)
    _,t=xy(u,v1)
    w,n,run,rise=210,z//12,27,12
    l,r=x-125,x+125
    assert z==n*rise
    s.site(title,l/48,v0,r/48,v1,z,z=z-19)
    s.box(l,b,z-19,r,t,z,'stone',sides={4:'ceiling',5:'deck'},structural=True)
    s.box(l-14,b,z+151,r+14,t,z+166,'iron',sides={4:'ceiling',5:'roof'},structural=True)
    stairs=[]
    for base,dy in [(b,1),(t,-1)]:
        y=base-dy*n*run
        stairs.append((x,y,0,dy,w,n,run,rise))
        s.site(title,(x-w//2)/48,min(y,base)/48,(x+w//2)/48,max(y,base)/48,z)
        for i in range(n):
            q,Q=sorted((y+dy*i*run,y+dy*(i+1)*run))
            s.pave(x-w//2,q,0,x+w//2,Q,(i+1)*rise,'stone',sides={5:'deck'})
        # The cheek blocks continue up the steps. Sloped rail tops follow
        # the staircase, with physical protection along both edges.
        for sign in (-1,1):
            a=x+sign*114
            for i in range(0,n,3):
                j=min(n,i+3)
                q,Q=sorted((y+dy*i*run,y+dy*j*run))
                s.box(a-9,q,0,a+9,Q,j*rise+29,'stone',structural=True)
            q,Q=sorted((base,y))
            for side in (-1,1):
                h0,h1=(55,z+55) if dy==1 else (z+55,55)
                p=((a-7,q,h0),(a-7,Q,h1),(a+7,Q,h1),(a+7,q,h0))
                if side==1:s.facet(p,'silver')
                p=((a+side*7,q,h0),(a+side*7,Q,h1),(a+side*7,Q,h1-9),(a+side*7,q,h0-9))
                s.facet(p if side==1 else p[::-1],'iron')
    for X in (l+7,r-7):
        s.box(X-7,b,z,X+7,t,z+43,'stone',sides={5:'silver'},structural=True)
        s.skin(X-6,b,z+47,X+6,t,z+52,'iron',(0,1,4,5))
        s.skin(X-8,b,z+128,X+8,t,z+152,'iron',(0,1,4))
        count=max(2,round((t-b)/229))
        for i in range(count+1):
            y=b+9+round((t-b-18)*i/count)
            s.box(X-7,y-9,z+43,X+7,y+9,z+151,'silver',structural=True)
        for y in (b+53,t-53):
            s.box(X-12,y-15,0,X+12,y+15,z-19,'stone',structural=True)
    for i in range(3):
        lit(s,x,b+(t-b)*(1+2*i)//6,z+151,cold=i!=1,dim=i==2)
    s.upper.append(dict(bounds=(l,b,r,t),z=z,stairs=stairs,outdoor=True,_group=s.group,_tier=0))
    s.look(title+' · 廊上',u,v0+1.6,86,z)
    for y,dy in [(v0,-1),(v1,1)]:
        s.entrance(title+(' · 南梯' if dy<0 else ' · 北梯'),u,y+dy*(n*run/48+2),90 if dy<0 else -90)
