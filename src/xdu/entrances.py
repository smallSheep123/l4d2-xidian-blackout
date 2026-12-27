"""School frontage and gatehouses. No campaign state in the public routes."""
from math import sin,cos,pi,radians,hypot,atan2,degrees,ceil
from random import Random
import shapely as geo
from shapely import Polygon,Point,box,LineString
from source import HIDE
from .world import xy,uv,ext
from .plan import SITE
from .planar import band,beam,walk,wall,floors,parts,join,shaped
from .gardens import row,tree
from .parks import parterre,quad,horizontal
from .fixtures import lamp,bench,rod,prop,hull,gapline
from .streets import patch

def kiosk(s,u,v,*,windows=True,north=False,mirror=False):
    """A damaged gate lodge with a staffed side, service hatch and deep roof."""
    x,y=xy(u,v);m=-1 if mirror else 1
    def place(a,b):return (x+m*a,y+b) if not north else (x+(b if north==1 else -b),y+m*a)
    def panel(a,b,z,A,B,h,M,solid=False,**kw):
        l,t=place(a,b);r,d=place(A,B)
        if north and 'sides'in kw:kw['sides']={(i if i>=4 else i^2^int(i>=2 and north==2)):k for i,k in kw['sides'].items()}
        q=s.box(min(l,r),min(t,d),z,max(l,r),max(t,d),h,M,structural=solid,**kw)
        if not solid:q.visual_only=True
        return q
    panel(-106,-125,0,106,125,11,'rd_cast',True,sides={5:'tile'})
    panel(-96,-116,11,96,116,17,'stone',True,sides={5:'floor'})
    panel(-96,-116,17,-87,116,51,'rd_cast',True)
    panel(87,-116,17,96,116,51,'rd_cast',True)
    panel(-87,-116,17,87,-107,139,'inside',True,sides={2:'rd_cast'})
    # door opens in +b. Side counter is narrow enough to walk past.
    for a,A in ((-87,-34),(34,87)):panel(a,107,17,A,116,139,'rd_cast',True,sides={2:'inside'})
    panel(-35,107,120,35,116,139,'iron',True)
    for a in (-96,87):
        panel(a,-115,106,a+9,115,139,'iron',True)
        panel(a,-117,46,a+9,117,54,'silver')
        for b in (-115,-59,9,63,109):
            panel(a,b,48,a+9,b+6,108,'silver',True)
        for b in (-109,-53,15,69):
            if a==87 and windows and b==-53:continue
            panel(a+3,b,54,a+5,b+42,106,'scare_rd_glass',True,mode='fit')
    panel(-105,-127,136,105,127,147,'stone',True,sides={4:'ceiling',5:'roof'})
    panel(-124,-140,144,124,140,155,'silver',sides={4:'iron',5:'rd_grey'})
    panel(-121,-138,153,121,138,164,'iron',sides={5:'roof'})
    panel(-118,-140,146,118,140,149,'rd_ice')
    for b in (-111,105):
        for a in (-97,86):panel(a,b,15,a+11,b+11,141,'silver',True)
    panel(46,-98,17,86,56,49,'wood',True,sides={5:'birch'})
    panel(40,-103,49,95,58,53,'wood',True,sides={5:'inside'})
    panel(-86,-101,17,-39,-70,122,'silver',True,sides={3:'locker'},mode='fit')
    panel(-51,20,119,36,41,127,'tube' if windows else 'stone')
    s.pools.append((*place(0,22),99,(64,85,80) if windows else (107,63,38),277))
    prop(s,'deskpc','interiors/computer_monitor',*place(62,-37),53,(180 if m==1 else 0)+(90 if north else 0))
    prop(s,'chair','interiors/chair_office2',*place(6,-59),17,(70 if m==1 else 116)+(90 if north else 0))
    prop(s,'papers','fairgrounds/garbage_pile03',*place(-33,33),18,72)
    a,b=place(0,164)
    s.entrance('门房侧门',a/48,b/48,-90 if not north else 180 if north==1 else 0)
    s.look('门岗 · 破损的值班室',a/48,b/48,-102 if not north else 166 if north==1 else 11,3)

def column(s,u,v,height=171,width=31,*,led=False):
    x,y=xy(u,v)
    s.box(x-width,y-width,2,x+width,y+width,27,'rd_cast',structural=True)
    wing=round(width*.8)
    s.box(x-wing,y-wing,25,x+wing,y+wing,height,'rd_grey',structural=True)
    for z,h in ((31,38),(height-62,height-56),(height-4,height+3)):
        s.box(x-wing-4,y-wing-4,z,x+wing+4,y+wing+4,h,'silver').visual_only=True
    if led:
        s.box(x-wing+5,y-wing+5,height,x+wing-5,y+wing-5,height+27,'tube').visual_only=True
        s.box(x-wing-3,y-wing-3,height+27,x+wing+3,y+wing+3,height+32,'iron').visual_only=True
        s.pools.append((x,y,height-12,(52,68,61),306))
    return x,y

def perimeter(s,p):
    s.group='fence_line';s.tier=0
    # The pedestrian entrance by the stands is distinct from the older west
    # gate. Additional boundary cuts follow the two southern road exits.
    openings=[box(950,554,1023,640),box(979,826,1023,851),box(508.6,999,552.4,1026),
              box(-24,978,16,1020),box(-21,695,10,711),box(123,-19,149,10),
              box(772,-186,826,-135),box(582,-194,612,-145)]
    p.portal_gaps=openings
    rim=SITE.buffer(1.95,join_style=2,mitre_limit=1.65,quad_segs=2).boundary
    for loop in parts(rim.difference(join(openings)),LineString):
        for x,y,X,Y,d,u,v in walk(list(loop.simplify(.6).coords)):
            if d<.18:continue
            a,b=xy(x,y),xy(X,Y)
            beam(s,a,b,17,0,132,extra=9)
            wall(s,a,b,0,28,'rd_cast')
            wall(s,b,a,0,28,'rd_cast')
            band(s,a,b,20,28,'rd_nose')
            wall(s,a,b,26,133,'scare_rd_park')
            s.tier=1
            N=ceil(d/14)
            for j in range(N):column(s,x+u*d*j/N,y+v*d*j/N,142,14)
            s.tier=0
    # Keep a real, visible edge beyond the footway in front of each gate.
    # The first map can begin outside, on the paved part of Xifeng road.
    p.avenues=[
        ([(1014,376),(1012,606),(1009,842),(1009,992)],20.5),
        ([(998,1027),(521,1021),(4,1011),(-25,1008)],19.5),
        ([(-24,1008),(-21,840),(-19,698),(-14,207),(-12,-9)],21),
        ([(-12,-9),(138,-6),(413,-10),(461,-21),(515,-55),(620,-263)],17)]
    for pts,width in p.avenues:
        for x,y,X,Y,d,u,v in walk(pts):
            n=int(d//54)+1
            for j in range(n):
                a=xy(x+u*d*j/n,y+v*d*j/n);b=xy(x+u*d*(j+1)/n,y+v*d*(j+1)/n)
                band(s,a,b,width*48,.57,'rd_asphalt')
                band(s,a,b,23,1.41,'scare_rd_center')
                for sign in (-1,1):
                    band(s,a,b,14,1.47,'scare_rd_dash',offset=sign*width*8)
                    band(s,a,b,13,1.47,'scare_rd_dash',offset=sign*width*16)
                    band(s,a,b,8,1.47,'scare_rd_side',offset=sign*width*22.7)
    rng=Random(5583)
    for x,y,X,Y in ((1027,326,1023,1001),(989,1040,18,1025),
                    (-34,975,-25,23),(-3,-24,350,-24),(467,-45,583,-235)):
        row(s,(x,y),(X,Y),14,0,['tree_pine04_efficient','tree_city01','trees_cluster01'],jitter=2)
        # The low plants break the view through the gap under the crowns.
        s.tier=1
        row(s,(x-1,y),(X-1,Y),19,0,['tree_base_bushes02','tree_base_bushes01','hedge_256'],jitter=2)
        s.tier=0
    s.group='site'

def east(s,p):
    s.group='east_gate';s.tier=0
    rng=Random(210490)
    s.styles['entrance']=('西安电子科技大学','')
    # Outside, the school name is low and long on an island edged in a
    # shallow arc. The flower bank rises behind it without covering the text.
    x,y=xy(991,598.2)
    s.labels.append(('东门',*xy(965,598.2)))
    for j in range(15):
        a=pi*(j/15-.5);b=pi*((j+1)/15-.5)
        def ring(a,r,d):
            return x+30-round(r*cos(a)), y+round(d*sin(a))
        q=(ring(b,514,1188),ring(a,514,1188),ring(a,113,1106),ring(b,113,1106))
        quad(s,q,1,22,'rd_verge','rd_nose')
        w,v=ring((a+b)*.5,297,1145)
        tree(s,'tree_base_bushes02' if j%2 else 'shrub_small',*uv(w,v),22,rng,kind='understory')
        if j%2 and j not in (7,):tree(s,'tree_apple01',*uv(w-46,v),22,rng)
    parterre(s,990.6,598.2,2.8,28,23)
    s.box(x-48,y-449,22,x+35,y+450,45,'rd_grey',structural=True)
    s.box(x-41,y-425,44,x+30,y+426,153,'stone',sides={1:'entrance',5:'rd_nose'},mode='fit',structural=True)
    # Misaligned stone caps, beds of short grasses under the letters.
    for j in range(-6,7):
        prop(s,'grass','foliage/urban_fern01',x+60,y+j*68,22,rng.randint(0,359))
    s.pools.append((x+157,y-63,83,(89,73,52),509))
    # Island between two gently separating lanes. The pavement is interrupted
    # by a real verge and a crossing between the security booths.
    def point(a):
        return (950+23*cos(a),598+13*sin(a))
    island=Polygon([point(pi/2)] + [point(i*pi/32) for i in range(15,-17,-1)]+[(948.5,585),(948.5,611)])
    island=island.difference(p.lanes.buffer(.4)).difference(p.pathbeds.buffer(.15))
    floors(s,island,3.51,'rd_verge')
    for side in (-1,1):
        u=958;v=598+side*10.6
        kiosk(s,u,v,windows=side>0,mirror=side<0)
        for q in (4.18,6.02):
            X,Y=xy(958,598+q*side)
            prop(s,'turnstile','equipment/turnstile01',X,Y,4,0 if side>0 else 180)
            hull(s,X-22,Y-24,4,X+22,Y+24,44)
        # The swing arm is bent upwards over the side of the lane.
        X,Y=xy(962,598+side*11.1)
        s.box(X-11,Y-12,2,X+11,Y+12,47,'iron',sides={5:'signal'},structural=True)
        rod(s,(X,Y,36),(X+11,Y+side*131,153),4.8,'rd_nose',4)
        for j in range(0,5):
            a=j/5
            rod(s,(X+11*a,Y+side*131*a,36+117*a),(X+11*(a+.1),Y+side*131*(a+.1),36+117*(a+.1)),5,'red',4)
        lamp(s,*xy(964,598+side*28),2,90-90*side,(64,84,82))
    s.look('东门 · 西沣路人行道',1001.5,601.2,189,1)
    s.look('东门 · 南车道',992,572,152,1)
    s.look('东门 · 门岗内看题词石',952,599,180,3)
    s.entrance('东门主路',978,598,180)
    inscription(s,p)

def inscription(s,p):
    x,y=xy(896.5,598.75)
    # Rough mass behind the calligraphy has actual thickness and tapered edges.
    s.labels.append(('题词石',x,y))
    s.box(x-117,y-119,0,x+82,y+119,66,'rd_cast',sides={5:'rd_flag'},structural=True)
    for i in range(5):
        s.pave(x+82+i*33,y-99,0,x+115+i*33,y+99,60-12*i,'rd_cast',sides={5:'rd_flag'})
    rng=Random(92797)
    # The east face and the weathered flanks share the same silhouette.
    # Walk round the stone and the lettering stays on the rock.
    outline=[(10,831),(47,644),(48,394),(68,302),(101,289),(125,112),
             (192,81),(270,68),(342,24),(387,38),(425,103),(435,213),
             (463,246),(462,486),(503,826)]
    def point(u,v):
        return x+52,round(y-99+u*198/512,3),round(64+(832-v)*311/832,3)
    face=[point(*uv) for uv in outline]
    mid=[(x-26+7*sin(j*1.74),y+.91*(v-y)+7,66+(z-66)*.95) for j,(_,v,z) in enumerate(face)]
    # Back facets rise toward a spine, leaving no open end on either shoulder.
    pivot=(x-53,y+8,188)
    for j in range(len(face)):
        a,b=face[j-1],face[j];c,d=mid[j-1],mid[j]
        for tri in ((a,c,b),(b,c,d),(c,pivot,d)):
            s.facet(tri,'rd_cast')
    s.skin(x+51,y-99,64,x+52,y+99,375,'scare_inscription',(1,),mode='fit')
    hull(s,x-45,y-84,66,x+52,y+87,239)
    hull(s,x-32,y-57,239,x+52,y+49,331)
    hull(s,x-19,y+5,331,x+52,y+53,359)
    # Parallel bands in the circular lawn. No kerbs across the radial walks.
    for j in (-1,1):
        for i in range(-6,7):
            t=round((528**2-(i*76)**2)**.5)
            w=155 if -2<=i<=3 else 59
            if t-w<80:continue
            a,b=sorted((j*w,j*t))
            s.pave(x+i*76-16,y+a,1,x+i*76+16,y+b,7,'rd_bed',sides={5:'rd_verge'})
    for i in (-32,-21,21,32):
        parterre(s,896.5+i,598.55,6.4,5.4,9,step=True,rim=False)
    for j in (-1,1):
        # Clusters in the four garden squares outside the axial path.
        for i,xx in enumerate((877.1,882.2,913.9,921.3)):
            v=598.5+j*(13.5 if i in (0,3) else 15.6)
            tree(s,'tree_apple01' if i%2==1 else 'urban_tree01',xx,v,0,rng,solid=True)
            for delta in (-1.22,1.51):
                tree(s,'tree_base_bushes02',xx+delta,v+j*.6,0,rng,kind='understory')
    for j in (-1,1):
        for k in range(4):
            yy=598.75+j*(10,13.5,17,25)[k]
            xx=893.5-1.35*k
            column(s,xx,yy,212+5*k,18,led=k==2)
        for k in range(3):
            parterre(s,896.5+1.4*k,598.75+j*3.31,1.45,1.25,49-k*11)
            prop(s,'grass','foliage/urban_fern01',*xy(896.5+1.4*k,598.75+j*3.31),49-k*11,k*118)
    s.pools.append((x+201,y-16,142,(116,91,61),430))
    s.look('题词石 · 望向 G 楼和办公楼',907,599,179,3)
    s.look('校史馆 · 临东门前场',887,630,-74,3)
    s.group='site'


def other_gates(s,p):
    s.group='other_gates';s.tier=0
    # North gate and twin slip roads. Keep both ways through the green strip
    # in addition to the perimeter road at its upper end.
    for x in (511,550):
        column(s,x,1002,172,39,led=True)
        kiosk(s,x,1006.5,north=1 if x==511 else 2,windows=x==511)
    s.labels.append(('北门',*xy(530,1003)))
    s.look('北门 · 老综在左，新综在右',530,1007.8,-90,1)
    s.entrance('北门人行入口',530,1002,-90)
    pnt=xy(530,1006.3)
    patch(s,pnt,107,1152,90,2.4,'scare_rd_cross')
    for x in (519,523.8,536.2,541):
        column(s,x,1002,42,9)
    # Just inside the west entrance the two old pools are on the north side.
    s.labels.append(('西门',*xy(-2,703)))
    s.look('西门 · 望向厚德路',-6.1,703,0,3)
    s.entrance('西门人行通道',1,703,0)
    for y in (695,711):
        column(s,0,y,158,33,led=True)
    kiosk(s,4.5,711.7)
    for v in (698.4,707.8):prop(s,'turnstile','equipment/turnstile01',*xy(0,v),4,0)
    # Side gates sit back from the main traffic and from the track steps.
    for title,x,y,k in [('西北人行口',3.7,999.5,-90),('南侧出入口',135,0,90),
                         ('竹园东侧门',995,838,180),('南社区',793,-150,117)]:
        X,Y=xy(x,y)
        s.labels.append((title,X,Y))
        s.look(title+' · 进入校区',x,y,k)
        a=radians(k);vx,vy=-sin(a),cos(a)
        for side in (-1,1):
            d=7.2 if y<900 else 5.2
            column(s,x+d*side*vx,y+d*side*vy,141,24,led=side==1)
    for u,v,a in ((997,844,180),(127,6,90),(13,1004,-90)):
        kiosk(s,u,v,windows=a!=90,north=a!=180)
    s.group='site'

def build(s,p):
    perimeter(s,p)
    east(s,p)
    other_gates(s,p)

