"""A temporary academic exhibition, confined to the formal square.

The two garden alleys, cross-aisles, broad stone axis and fan stairs
belong to the campus. No stand, tent, poster or story prop is a building
on the site plan. The event has no extra use trigger or path requirement.
"""
from math import sin,cos,pi,hypot
from random import Random
from .world import xy
from .fixtures import rod,prop
from .planar import beam,wall,band
from source import HIDE

def position(s):
    a,b=xy(536.5,774)
    return a-s.campus_origin[0],b-s.campus_origin[1],22

def install(s):
    if s.chapter!=9:return
    keep=s.group,s.tier
    s.group,s.tier='academic_fair',0
    X,Y,Z=position(s)
    def panel(x,y,z,u,v,h,k,faces=None,visual=False):
        q=s.box(X+x,Y+y,z,X+u,Y+v,h,k,structural=not visual,
                sides=faces or {},mode='fit' if faces else 'tile')
        if visual:q.full=q.visual_only=True
        return q
    def step(x,y,u,v,h,top):
        s.pave(X+x,Y+y,0,X+u,Y+v,h,'wr_zinc',sides={5:top})
    # A through stage with a large opening at the back, no trapping rail.
    # The three broad levels are real steps on every approach.
    step(-322,-228,322,206,7,'rd_flag')
    step(-296,-202,296,180,14,'rd_stage')
    step(-266,-175,266,153,22,'wood')
    def frame(u,v,a,b,h):
        for x in (u,a):
            for y in (v,b):
                panel(x-10,y-10,Z,x+10,y+10,Z+5,'wr_zinc')
                panel(x-4,y-4,Z+5,x+4,y+4,h,'iron')
                panel(x-7,y-7,h-14,x+7,y+7,h,'silver',visual=True)
                # Knee braces keep the full width clear at eye height.
                rod(s,(X+x,Y+y,h-54),(X+x+(55 if x<0 else -55),Y+y,h-1),3,'wr_zinc')
        for y in (v,b):panel(u-6,y-5,h-4,a+6,y+5,h+5,'wr_zinc')
        for x in (u,a):panel(x-4,v+4,h-4,x+4,b-4,h+4,'iron')
    frame(-239,-152,239,128,182)
    # Uneven runs of waxed canvas over a continuous ridge pole. Double
    # sided, with a folded and torn skirt, visible through both aisles.
    points=[(-265,178),(-183,195),(-108,212),(-19,231),(64,208),(142,198),(267,176)]
    for j,((x,z),(u,h)) in enumerate(zip(points,points[1:])):
        q=((X+x,Y-175,z),(X+x,Y+148,z),(X+u,Y+148,h),(X+u,Y-175,h))
        s.facet(q,'ws_fabric')
        s.facet(q[::-1],'ws_fabric')
        for v in (-175,148):
            E=((X+x,Y+v,z),(X+x,Y+v,z-(31 if j==4 else 14)),
               (X+u,Y+v,h-(29 if j in (0,5) else 13)),(X+u,Y+v,h))
            s.facet(E,'ws_fabric');s.facet(E[::-1],'ws_fabric')
    panel(-22,-173,224,-16,148,231,'wr_zinc',visual=True)
    for v in (129,-154):
        panel(-237,v,139,237,v+4,180,'iron',{2:'id_forum',3:'id_forum'},True)
    # A ring of light over the paper. Keep the middle of the open-air
    # lane dark enough to read the clock and the lit entrance beyond.
    for x in (-141,131):
        panel(x-44,-41,181,x+44,-29,189,'iron',visual=True)
        panel(x-41,-40,179,x+41,-30,181,'tube',visual=True)
        s.pools.append((X+x,Y-32,144,(101,86,58),268))
    # Transport cases hold deployable explosive ammunition, one bile jar,
    # and a stimulant. No loadout is granted or required on pickup.
    for side in (-1,1):
        x=side*145
        prop(s,'case','fairgrounds/anvil_case_casters_64',X+x,Y-28,Z,90)
        panel(x-32,-44,Z,x+32,-12,Z+35,HIDE)
    for name,key,x,y,lift,turn,roll in (
        ('pack','upgradepack_explosive',-144,-27,1.25,87,0),
        ('bile','vomitjar',132,-28,2.25,171,90),
        ('dose','adrenaline',164,-30,.75,90,0)):
        s.ent('weapon_'+key+'_spawn',X+x,Y+y,Z+35+lift,
              targetname='xd_lecture_'+name,spawnflags=2,solid=6,count=1,angles=f'0 {turn} {roll}')
    # Poster bays on the shoulders of the central axis. A real open centre
    # and two flanks. No invisible barriers, collision posts, or extra tasks.
    def stand(a,b,kind):
        a=(X+a[0],Y+a[1]);b=(X+b[0],Y+b[1])
        d=hypot(b[0]-a[0],b[1]-a[1]);u,v=(b[0]-a[0])/d,(b[1]-a[1])/d
        def point(t,w=0):return a[0]+t*u-w*v,a[1]+t*v+w*u
        beam(s,a,b,11,19,110)
        for w in (-1,1):
            start,end=point(0,w*5.5),point(d,w*5.5)
            if w==1:start,end=end,start
            wall(s,start,end,19,110,'id_abstract'+str(kind))
            mid=point(0,w*5.5);far=point(0,-w*5.5)
            if w==-1:mid=point(d,-5.5);far=point(d,5.5)
            wall(s,mid,far,19,110,'wr_zinc')
        band(s,a,b,13,110,'wr_zinc')
        for along in (7,d-7):
            x,y=map(round,point(along))
            s.box(x-8,y-9,0,x+8,y+9,7,'iron',structural=True)
            s.box(x-3,y-4,7,x+3,y+4,19,'wr_zinc',structural=True)
    for j,(a,b) in enumerate((
         ((-524,-361),(-342,-330)),((378,-591),(541,-680)),
         ((-461,-843),(-302,-925)),((197,-1262),(385,-1251)),
         ((-517,-1688),(-349,-1632)),((321,-2117),(504,-2191)),
         ((-347,-2564),(-164,-2573)),((359,-2891),(518,-2796)))):
        stand(a,b,j%3)
    rng=Random(1887)
    for x,y in ((-319,-455),(437,-732),(-385,-1021),(337,-1435),
                (-364,-1757),(408,-2079),(-146,-2438),(479,-2893)):
        prop(s,'papers','junk/garbage_newspaper001a',X+x,Y+y,2,rng.randrange(360))
    # The exhibition ends at the southern cross-walk. Interrupt static
    # silhouettes with a few seats at the side instead of cluttering the escape.
    for side,v0 in ((-1,-580),(1,-1510),(-1,-2012)):
        for k in range(3):
            x=X+side*(306+54*k);y=Y+v0+rng.randint(-10,10)
            prop(s,'chair','interiors/foldingchair',x,y,2,90+rng.randint(-24,23))
            s.box(x-10,y-10,0,x+10,y+10,29,HIDE,structural=True)
    # The outer rows on the 3D survey are continuous trees with low brush.
    # Keep the radial view through the open middle and both side paths.
    for sign in (-1,1):
        for x in (sign*24,sign*43):
            for y in (732,753,774,795):
                if abs(x)==24 and y in (732,774):continue
                w=3.3 if abs(x)==24 else 2.7
                for k in (-1,1):
                    cx,cy=xy(536.5+x+k*w,y+rng.uniform(-1,1))
                    u,v=cx-s.campus_origin[0],cy-s.campus_origin[1]
                    h=14 if abs(x)==24 else 0
                    prop(s,'tree','foliage/'+('tree_apple01' if abs(x)==43 else 'urban_tree01'),
                         u,v,h,rng.randrange(360))
                    s.box(u-11,v-11,h-2,u+11,v+11,h+140,HIDE,structural=True).trunk=True
                    prop(s,'understory','foliage/tree_base_bushes02',u+19,v-16,h,rng.randrange(360))
    s.group,s.tier=keep
