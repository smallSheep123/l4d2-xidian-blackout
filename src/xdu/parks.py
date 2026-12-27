"""Exterior landmarks which are terrain, not building footprints."""
from math import sin,cos,radians,pi,atan2,degrees,hypot
from random import Random
from shapely import box,Polygon,Point,LineString
from .planar import floors,shaped,beam,band,wall,parts,walk,join
from .world import xy,ext,uv
from .gardens import row,tree
from .fixtures import hull,lamp,prop,rod,bench
from .streets import patch
from source import HIDE

def horizontal(s,base,z,key):
    s.facet(tuple((x,y,z) for x,y in reversed(base)),key)

def quad(s,base,z,h,top='rd_verge',side='rd_cast',*,step=False):
    shaped(s,base,z,h,ground=step)
    horizontal(s,base,h,top)
    for a,b in zip(base,base[1:]+base[:1]):wall(s,a,b,z,h,side)

def parterre(s,U,V,w,d,h,*,rim=True,base=0,top='rd_verge',stone='rd_cast',step=False):
    x,y=xy(U,V)
    W,D=round(w*24),round(d*24)
    if step:s.pave(x-W,y-D,base,x+W,y+D,h,stone,sides={5:top})
    else:s.box(x-W,y-D,base,x+W,y+D,h,stone,sides={5:top},structural=True)
    if rim:
        before=s.tier;s.tier=1
        # Shallow profiled edging on the visible surface, not another hull.
        for i in (-1,1):
            u,v=x+i*W,y+i*D
            s.skin(x-W-6,v-6,h-1,x+W+6,v+6,h+4,'rd_nose',(5,2 if i<0 else 3))
            s.skin(u-6,y-D+6,h-1,u+6,y+D-6,h+4,'rd_nose',(5,0 if i<0 else 1))
        s.tier=before
    return x,y

def sunken(s,p):
    """The circular green in front of the long E facade.

    Ten overlapping tread heights descend to the event space. The four pale
    stairs and the green courses share an exact collision surface. The outside
    corners return to the rectangular ground cut. No flat world floor underneath
    the walking surface at grade. It is about 3.3 m lower at the bottom.
    """
    s.group='arena_garden';s.tier=0
    cx,cy=xy(535,514)
    s.depressions=[(*ext(*p.pit.bounds),-120)]
    rng=Random(2407)
    s.labels.append(('下沉广场',cx,cy))
    # Segments at the diagonals and at the margins of the four stair axes.
    angles=[quadrant+a for quadrant in (0,90,180,270) for a in (0,6.5,19,32,45,58,71,83.5)]
    def pt(a,r):
        t=radians(a)
        rad=(1584/max(abs(cos(t)),abs(sin(t)))) if r is None else r
        return round((cx+rad*cos(t))*16)/16,round((cy+rad*sin(t))*16)/16
    for j,a in enumerate(angles):
        b=angles[j+1] if j<31 else 360
        bearing=(a+b)/2
        aisle=min(bearing%90,90-bearing%90)<6.5
        def panel(i,o):return (pt(a,i),pt(a,o),pt(b,o),pt(b,i))
        def face(i,low,high,k):
            wall(s,pt(b,i),pt(a,i),low,high,k)
        # The lower performance circle breaks up the green but remains at the
        # same height as the outer buffer. The z=-120 collision floor is global.
        s.facet(((cx,cy,-119.97),(*pt(b,477),-119.97),(*pt(a,477),-119.97)),'rd_stage')
        for i,o,key in ((477,514,'rd_grey'),(514,785,'rd_path' if aisle else 'rd_verge'),
                        (785,876,'rd_path')):
            horizontal(s,panel(i,o),-119.97,key)
        # Keep the paving continuous under every footfall at the inner lip.
        # Alternating seats and soil terraces show even through the fog.
        for k in range(10):
            i,o=876+k*58,876+(k+1)*58
            h=-108+k*12
            base=panel(i,o)
            shaped(s,base,-124,h,ground=True)
            horizontal(s,base,h,'rd_flag' if aisle else ('rd_shadow' if k%2 else 'rd_verge'))
            face(i,h-12,h,'rd_nose' if aisle else 'rd_bed')
            if aisle or k%2:
                horizontal(s,panel(i,i+(10 if aisle else 6)),h+.32,'rd_nose' if aisle else 'rd_moss')
        q=panel(1456,None)
        shaped(s,q,-124,0,ground=True)
        horizontal(s,q,.22,'rd_granite')
        if not aisle:
            for i in (913,1038,1274,1394):
                k=(i-876)//58
                a0,b0=pt(a,i),pt(b,i)
                waist=-108+k*12
                # A clipped hedge curving with the masonry, separate to the
                # four aisles. An interrupted course leaves fall-back routes.
                if k==2 and j%8 in (1,2,5,6):
                    beam(s,a0,b0,21,waist,waist+52)
                    wall(s,b0,a0,waist,waist+52,'rd_bed')
                    wall(s,a0,b0,waist,waist+52,'rd_bed')
                    band(s,a0,b0,23,waist+52,'rd_verge')
        if aisle:continue
        if j%8 in (2,5):
            pos=pt(bearing,1519)
            prop(s,'bench','urban/bench002',*pos,2,bearing+180)
            beam(s,pt(bearing-2.5,1519),pt(bearing+2.5,1519),35,0,31)
    # Traditional planting around the rim, with a clear break at every mouth.
    p.clear(Point(535,514).buffer(45))
    for k in range(4):
        for i in range(6):
            alpha=k*90+14+12.5*i+rng.uniform(-1.5,1.5)
            x,y=pt(alpha,1781+(-1)**i*64)
            u,v=uv(x,y)
            if p.center.distance(Point(u,v))<2.3:continue
            tree(s,'trees_small01' if i%3 else 'tree_deciduous_01a',u,v,0,rng,solid=True)
            s.tier=1
            tree(s,'tree_base_bushes02',u,v,0,rng,kind='understory')
            s.tier=0
        for i in (10,80):
            a=k*90+i
            X,Y=pt(a,1663)
            lamp(s,round(X),round(Y),0,a+90,(62,65,49) if k+i%2!=1 else None)
    # Damp grates and slippage drains at the low point.
    for angle in (0,90,180,270):
        pos=pt(angle,799)
        patch(s,pos,141,24,angle+90,-119.38,'scare_rd_drain')
    s.look('下沉广场 · 地漏与草阶',536,516,86,-120)
    s.look('下沉广场 · 向东进阶',505,514,0,0)
    s.look('E 楼中轴 · 广场入口',534,557,92,2)

def lake(s,p):
    s.group='water';s.tier=0
    water=p.water
    floors(s,water,2.18,'rd_pond',tol=.095)
    # Wet coping and intermittent guard rails. No full-width invisible wall.
    # The metal railing follows the entire accessible bank except at bridges.
    skips=join([LineString(g).buffer(2.27,quad_segs=2)for g in p.bridges])
    edges=water.boundary.difference(skips)
    p.banks=[]
    for loop in parts(edges,LineString):
        a=list(loop.simplify(.3).coords)
        p.banks.append(a)
        for x,y,X,Y,d,u,v in walk(a):
            if d<.23:continue
            pts=xy(x,y),xy(X,Y)
            angle=degrees(atan2(v,u))
            # Rusted rails above a base ledge. Unlike a hedge, this still
            # gives the survivors a sight line across the water.
            beam(s,*pts,16,0,76,extra=4)
            band(s,*pts,23,16,'rd_nose')
            for A,B in (pts,pts[::-1]):
                wall(s,A,B,0,16,'rd_cast')
            wall(s,*pts,15,77,'scare_rd_guard')
    # The handrail on the outside of a bend continues across the mitre.
    # On the inside, the approach walk always overrides a short return.
    for j,ps in enumerate(p.bridges):
        line=LineString(ps)
        avoid=p.center.intersection(line.envelope.buffer(5)).buffer(1.46,quad_segs=3)
        for x,y,X,Y,d,tx,ty in walk(ps):
            a,b=xy(x,y),xy(X,Y)
            beam(s,a,b,196,0,11,ground=True,extra=4)
            band(s,a,b,198,11,'rd_slab')
        for side in (-1,1):
            fence=line.offset_curve(side*1.96,quad_segs=2,join_style=2,mitre_limit=1.75)
            for run in parts(fence.difference(avoid),LineString):
                for x,y,X,Y,d,tx,ty in walk(list(run.coords)):
                    if d<.21:continue
                    P,Q=xy(x,y),xy(X,Y)
                    beam(s,P,Q,9,5,82,extra=6)
                    wall(s,P,Q,11,83,'scare_rd_guard')
                    band(s,P,Q,10,82.5,'rd_nose')
        A=ps[0];s.look(('大活 · 跨水小桥' if j==3 else '西园 · 林荫石桥')+str(j+1),*A,degrees(atan2(ps[1][1]-A[1],ps[1][0]-A[0])),11)
    # Small islet and concrete neck supporting the lake sculpture.
    rng=Random(1434)
    for i,j in ((79.5,635),(83.3,640),(86,638),(81,642),(84,632)):
        tree(s,'tree_base_bushes01',i,j,0,rng,kind='understory')
    tree(s,'trees_small01',83,643,0,rng)
    x,y=xy(82,636)
    s.box(x-79,y-91,0,x+79,y+91,41,'rd_cast',sides={5:'rd_nose'})
    rod(s,(x,y,41),(x+77,y+63,189),14,'silver',6)
    rod(s,(x+16,y,41),(x-49,y+19,132),11,'silver',6)
    for i in range(4):
        segment=radians(45+90*i)
        dx,dy=cos(segment),sin(segment)
        rod(s,(x+12*dx,y+12*dy,44),(x+52*dx,y+55*dy,118),6,'iron')
    # Soft landing lamps mark the only broad motor entrance on the island.
    for side in (-1,1):
        a=xy(94,582+5.3*side);b=xy(115,582+5.3*side)
        wall(s,a,b,9,71,'scare_rd_guard')
        beam(s,a,b,13,0,72)
        for v in (94,115):lamp(s,*xy(v,582+5.45*side),0,90 if side>0 else -90,(68,87,101) if v>100 else None)
    s.look('大活 · 东引桥',110,582.2,177,2)
    s.look('大学生活动中心 · 环水西堤',24,596,11,2)


def flowering(s,u,v,rng,z=0,solid=True):
    """Crown and natural trunk first. Broken sprays, never opaque billboards."""
    x,y=xy(u,v)
    tree(s,rng.choice(('tree_apple01','tree_apple01','trees_small01')),u,v,z,rng,solid=solid,kind='cherry')
    s.props[-1]['tint']=(223,163,161)
    tier=s.tier;s.tier=1
    H=z+(165 if 'apple' in s.props[-1]['model'] else 322)
    # Thin sprays sit just outside the irregular native crown.
    for j in range(5):
        a=2*pi*j/5+rng.uniform(-.46,.46)
        ux,uy=cos(a),sin(a)
        X=x+ux*87;Y=y+uy*87
        k=rng.randrange(54,92)
        h=H-rng.randrange(84,112)
        tilt=rng.uniform(18,47)
        s.facet([(X-uy*k,Y+ux*k,h),(X+uy*k,Y-ux*k,h),(X+uy*k-tilt*ux,Y-ux*k-tilt*uy,h+k),
                 (X-uy*k-tilt*ux,Y+ux*k-tilt*uy,h+k)],'scare_rd_flower')
    patch(s,(x-24,y+17),rng.randint(74,175),rng.randint(65,149),rng.randint(-50,120),z+.52,'scare_rd_fallen')
    s.tier=tier

def formal(s,p):
    # The square has a long unbroken central view. Alternating tree blocks and
    # steps keep the lateral approaches from becoming a featureless field.
    s.group='ceremony';s.tier=0
    s.labels.append(('礼仪广场',*xy(536.5,759)))
    rng=Random(150)
    for side in (-1,1):
        main=536.5+side*24
        outer=483 if side<0 else 586
        for j,(l,r) in enumerate([(721.8,742.4),(742.4,764),(764,785),(785,805),(805,820.5)]):
            y=(l+r)/2
            parterre(s,main,y,18,r-l-5,14,step=True)
            for k in ((-4.05,4.05) if j%2==0 else ()):
                tree(s,'urban_tree01' if j<4 else 'urban_streettree01',main+k,y,14,rng,solid=True)
                s.tier=1
                tree(s,'urban_tree_base_bushes01',main+k,y,14,rng,kind='understory')
                s.tier=0
            if j>0:
                for h in (-3.2,3.2):
                    X,Y=xy(main+side*9.4,y+h)
                    if h>0:bench(s,X,Y,3,90 if side>0 else 270)
                    elif j%2==1:lamp(s,X,Y,0,90*side,(42,73,92))
            parterre(s,outer,y,6,r-l-5,12,step=True)
            for i in range(2):
                flowering(s,outer,y-3.5+7*i,rng,12)
            # Paving teeth and narrow strips separate the planting from the
            # wide access lanes as seen in the official map, not a second road.
            for k in range(3):
                X,Y=xy(492 if side<0 else 580,y+(k-1)*4.4)
                patch(s,(X,Y),429,136,0,2.9,'rd_slab')
            if j%2==0:
                for dy in (-4,4):
                    X,Y=xy((474 if side<0 else 595)+side*4.1,y+dy)
                    if p.center.distance(Point(X/48,Y/48))>1.8:tree(s,'tree_city01',X/48,Y/48,0,rng,solid=True)
        for j in range(4):
            x=side*29;u=536.5+x
            y=683+j*8.7
            if p.center.distance(Point(u,y))<2.3:continue
            if hypot(x,y-676)<34:continue
            flowering(s,u,y,rng,2)
    for u,v in ((515,737),(536,738),(557,737),(503,800),(538,787),(487,767)):
        patch(s,xy(u,v),260,132,45+u,2.7,'scare_rd_tar')
    # A low, marble-set granite edging in front of the tower.
    for side in (-1,1):
        for i in range(4):
            x=513+side*3+i*5
            q=xy(x,714)
            patch(s,q,177,112,90,2.21,'rd_flag')
    # Natural crossing in front of block E with the west-side slotted apron.
    for i in range(9):
        x=496.4+i*3.55
        d=4.9+1.34*i
        y=576.4-d*.28
        if p.center.distance(Point(x,y))<1.9:continue
        parterre(s,x,y,1.36,d,9,rim=False,step=True,top='rd_moss')
    for x in (489,491.5,494,496,498,500,502):
        y=589.85-0.166*(x-467)
        patch(s,xy(x,y),467,47,90,2.74,'rd_cast')
    for x,y in ((475,592.6),(488,592.6),(515,594.5),(553,595.5),(580,596),(601,597)):
        if p.center.distance(Point(x,y))<2.1:continue
        lamp(s,*xy(x,y),1,90,(53,66,83) if x%2 else None)
    s.look('礼仪广场 · 林间反望钟楼',541,810,-95,3)
    s.look('E 楼 · 从圆形绿地东侧穿到 D、F 之间',599.5,584,90,2)
    s.look('E 楼 · 楼下回看下沉广场',535.5,606,-91,4)

def frontages(s,p):
    s.group='shared_lawns';s.tier=0
    rng=Random(872)
    # Plant the east courtyard in open blocks. A sight line cut through
    # Y598 connects the small gate building to the upright relief.
    for y in (568.4,624.6):
        for x,w in ((878,10),(908.5,9),(920,6.5)):
            parterre(s,x,y,w,8.7,14,rim=True,step=True)
            for a in (-2.2,2.2):
                if x>=920 and a>0:continue
                tree(s,'urban_tree01',x+a,y,14,rng,solid=True)
    for x in (874,883,892,901,910,919):
        for y in (555,638.4):
            if p.center.distance(Point(x,y))>2.4:
                flowering(s,x,y,rng,2)
    for v in (574,582,616,625):
        for x in (932,938):
            if p.center.distance(Point(x,v))<2.2:continue
            tree(s,'urban_streettree01',x,v,0,rng,solid=True)
    # Long diagonal paths through the central green in front of the north gate.
    for u in (520.7,543.4):
        for y in range(843,980,10):
            m=Point(u,y)
            if p.center.distance(m)<1.95:continue
            tree(s,'tree_city01',u,y,0,rng,solid=True)
            if y%3==0:
                s.tier=1
                tree(s,'urban_bush01',u,y,0,rng,kind='understory')
                s.tier=0
    for y in (855,892,930,959):
        for x,k in ((509,180),(554,0)):
            if p.center.distance(Point(x,y))>2.18:lamp(s,*xy(x,y),0,k,(67,59,42))
    # Alumnus grove. Tree labels are generic archival metal plaques. No
    # invented donor names or large tutorial text is put on real landmarks.
    for x,y in ((895,727),(906,739),(918,763),(889,796)):
        if p.green.contains(Point(x,y)):continue
        if p.center.distance(Point(x,y))<2.2:continue
        tree(s,'tree_deciduous_01a',x,y,0,rng,solid=True)
    # The T of white pavers in front of Xinyuan I is marked by a long,
    # broad lawn, three narrower strips, and three crosswise terminal beds.
    # The oblique route from Qiuzhen Road runs beside them.
    for x,w,d in ((851.4,7.6,29),(859.3,2.35,29),(865.0,2.25,23),(870.1,2.3,28)):
        parterre(s,x,684.0+d/2,w,d,11,rim=True,step=True)
    for v in (717.1,722,726.2):
        parterre(s,858.8,v,24,2.3,8,rim=False,step=True)
    for x,y in ((832.5,704),(821,701),(819,716),(813,708),(832,723)):
        if p.center.distance(Point(x,y))<2.6 or p.green.contains(Point(x,y)):continue
        flowering(s,x,y,rng,1)
    for x,y in ((838,689.3),(846.2,712.2),(828,726.7),(809,720)):
        if p.center.distance(Point(x,y))>2.4 and not p.green.contains(Point(x,y)):
            bench(s,*xy(x,y),3,0 if y<700 else 90)
    s.look('求真路 · 信远南庭条形绿地',841.8,681.7,65,1)
    s.look('信远Ⅰ区 · G 楼方向林间小道',792,714,-60,1)
    # Small lawns with shade trees at the A entrance.
    for U,V,w,d in ((150,602,8,6),(153,617,11,7),(174,606,10,9),(166,628,16,6)):
        parterre(s,U,V,w,d,14,step=True)
        tree(s,'tree_city01',U,V,14,rng,solid=True)
    # Side-facing residential wings open onto shaded courts with individual
    # trees, not a fenced mass directly in front of a gate.
    for key,g in p.courts:
        if key in ('zy','dx'):continue
        x0,y0,x1,y1=g.bounds
        y=(y0+y1)*.5
        for x in (x0+10,x1-10):
            site=Point(x,y)
            if g.contains(site) and p.center.distance(site)>3.5 and p.sites.distance(site)>3.2:
                tree(s,'tree_apple01',x,y,2,rng,solid=True)
    s.group='site'

