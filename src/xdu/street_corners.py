"""Open five verges to the adjacent walk. All furnishings are fictional.

The keys are surveyed fence endpoints, in world HU before sector cutting.
Keep both the drawn and the solid back of the planting bed. No change to
the chapter perimeter, authored destinations, button logic or supplies.
"""
from math import atan2, cos, degrees, dist, sin, tau

from source import HIDE
from .lakeside import _Frame
from .planar import beam, shaped, wall


# Original start, end, and any setback vertices relative to the same edge.
# Positive U runs from start to end. On these two beds, negative V is grass.
_RUNS = {
    5: ((10807, 7721), (8935, 7721), ()),
    8: ((22958, 23652), (22927, 24408), ()),
    11: ((41753, 39687), (41771, 38619),
         ((603, 0), (627, -166), (919, -170), (950, 0))),
    12: ((31593, 43049), (33260, 43083), ()),
    13: ((22007, 41310), (22009, 40330),
         ((528, 0), (568, -325), (735, -294), (850, 0))),
}


def _open(s):
    start, end, inset = _RUNS[s.chapter]
    ox, oy = s.campus_origin
    def key(p):
        return round(p[0]+ox), round(p[1]+oy)
    edge, = (row for row in s.surfaces
             if row[0] == 'garden_edge' and row[3] in ('scare_rd_park','scare_rd_wire')
             and key(row[2][0]) == start and key(row[2][2]) == end)
    q, mat = edge[2:]
    a, b = q[0][:2], q[2][:2]
    length = dist(a,b)
    height = max(v[2] for v in q)-1
    # Each hull extends by 4 HU at both ends, with 4.5 HU half thickness.
    # Check the actual two endpoints. A park index can change on a fresh cut.
    def matches(o):
        if o.group!='garden_edge' or o.b[5]!=height or o.mats[0]!=HIDE:
            return False
        l,y,_,r,t,_ = o.b
        corners = getattr(o,'quad',((l,y),(r,y),(r,t),(l,t)))
        return all(min(dist(v,p) for p in (a,b))<8 for v in corners) and (
            dist(((l+r)/2,(y+t)/2), ((a[0]+b[0])/2,(a[1]+b[1])/2)) < 1)
    old, = (o for o in s.boxes if matches(o))
    s.surfaces.remove(edge)
    def remove(o):
        if o is old:
            return True
        if inset or o.group!='garden_edge' or o.mats[0]!='xdu/rd_post':
            return False
        l,y,_,r,t,_ = o.b
        return min(dist(((l+r)/2,(y+t)/2),p) for p in (a,b))<1
    s.boxes[:] = [o for o in s.boxes if not remove(o)]
    if inset:
        u, v = (b[0]-a[0])/length, (b[1]-a[1])/length
        run = [a,*[(a[0]+u*x-v*y,a[1]+v*x+u*y) for x,y in inset],b]
        s.group = 'garden_edge'
        for p,r in zip(run,run[1:]):
            hull = beam(s,p,r,9,0,height,extra=4)
            if hasattr(old,'park'):
                hull.park = old.park
            wall(s,p,r,0,height+1,mat)


def _trunks(s,positions):
    # These models used to be entirely behind garden railings. Only the
    # trunks need collision, never branches, the crowns or low shrubs.
    for x,y in positions:
        tree, = (p for p in s.props if p['kind']=='tree' and p['origin'][:2]==[x,y])
        r = 10 if 'tree_city' in tree['model'] else 8
        s.box(x-r,y-r,0,x+r,y+r,126,HIDE,structural=True).trunk=True


def _item(s,kind,model,x,y,z,yaw,body=None):
    path = 'models/props'+('/' if model.startswith('cs_office/') else '_')+model+'.mdl'
    s.prop(kind,path,x,y,z,yaw)
    if body:
        f=_Frame(s,x,y,yaw)
        r,d,h=body
        shaped(s,[f.pt(u,v)[:2] for u,v in ((-r,-d),(r,-d),(r,d),(-r,d))],
               round(z),round(z+h))


def _salvage(s):
    """A row of old classroom furniture waiting for the maintenance crew."""
    _trunks(s,((566,-4128),(473,-3381)))
    # Separate concrete bays, with an open strip of grass left to the road.
    for x in (-81,76,233):
        s.pave(x-78,-4254,0,x+78,-4086,3,'rd_cast',sides={5:'rd_slab'})
    _item(s,'workdesk','office/desk_01',-86,-4172,3,-97,(19,50,31))
    _item(s,'workdesk','office/desk_01',63,-4130,3,90,(19,50,31))
    _item(s,'chair','interiors/chair_office2',-33,-4224,3,147,(12,12,37))
    _item(s,'clipboard','interiors/clipboard01',-112,-4162,34.9,62)
    _item(s,'parcel','cs_office/cardboard_box01',-62,-4172,34.9,-5,(11,11,18))
    _item(s,'filegroup','office/filecabinet01group',-861,-4124,0,-93,(13,31,62))
    _item(s,'filegroup','office/filecabinet01group',-776,-4128,0,-83,(13,31,62))
    _item(s,'trolley','fairgrounds/metal_cart',224,-4205,3,91,(14,55,73))
    # A low dolly with two A-frames carrying a bundle of folded desks.
    f=_Frame(s,201,-4121,0,3)
    for u in (-42,42):
        for v in (-17,17):
            f.lathe(u,v,5,[(-2.3,5,'bike_rubber'),(2.3,5,'bike_rubber')],8)
            f.lathe(u,v,5,[(-2.6,2,'silver'),(2.6,2,'iron')],6)
            f.box(u-2,v-1,8,u+2,v+1,12,'iron')
    f.box(-58,-24,12,58,24,16,'pv_zinc','wr_oak',solid=True)
    for u in (-48,48):
        for v in (-20,20):
            f.bar((u,v,16),(u,0,62),2.1,'wc_metal')
        f.bar((u,-19,17),(u,19,17),2,'iron')
    f.bar((-48,0,62),(48,0,62),2,'pv_zinc')
    for y in (-14,-9,-4,1,6,11,16):
        _item(s,'arc_set','interiors/table_folding_folded_new',201,-4121+y,19,90)
    s.box(157,-4137,19,245,-4104,55,HIDE,structural=True)
    for u in (-29,32):
        f.box(u,-17,16,u+3,-16,54,'ms_olive')
        f.box(u,18,16,u+3,19,54,'ms_olive')
        f.box(u,-17,54,u+3,19,56,'ms_olive')
    # Side-mounted inspection light, not another marker on the road.
    f.box(94,12,0,100,18,131,'wr_zinc',solid=True)
    f.box(94,-33,129,100,12,132,'iron')
    f.bar((97,14,103),(97,-16,130),1.8,'wc_metal')
    f.box(80,-39,125,114,-21,129,'wc_metal')
    f.box(83,-37,124,111,-23,125,'tube')
    s.pools.append((298,-4160,113,(98,89,70),325))


def _reading(s):
    """Stone garden table, two fixed stools and a stray folding chair."""
    _trunks(s,((2509,-49),(2806,-806)))
    f=_Frame(s,2608,-252,0)
    f.lathe(0,0,0,[(0,91,'rd_cast'),(2,91,'rd_cast'),(3,89,'rd_slab')],
            12,vertical=True)
    rim=[f.pt(91*cos(tau*j/12),91*sin(tau*j/12))[:2] for j in range(12)]
    for j in range(1,11,2):
        shaped(s,[rim[0],*rim[j:j+3]],0,3,ground=True)
    f.lathe(0,0,3,[(0,15,'rd_cast'),(4,15,'rd_cast'),(7,8,'stone'),
                    (25,8,'rd_cast'),(27,16,'stone'),(27,34,'stone'),
                    (31,34,'rd_nose'),(32,33,'rd_slab')],10,vertical=True)
    s.box(2582,-278,3,2634,-226,35,HIDE,structural=True)
    for x,y in ((15,-50),(37,37)):
        f.lathe(x,y,3,[(0,8,'rd_cast'),(14,8,'stone'),(14,13,'stone'),
                        (18,13,'rd_nose'),(19,12,'rd_slab')],8,vertical=True)
        s.box(2598+x,-262+y,3,2618+x,-242+y,22,HIDE,structural=True)
    _item(s,'chair','interiors/foldingchair',2552,-235,3,-23,(10,10,34))
    _item(s,'mug','cs_office/coffee_mug',2594,-238,35,178)
    _item(s,'clipboard','interiors/clipboard01',2615,-263,35,-79)
    # Open exercise book. Thin sheets have a cover and a pitched spine.
    f.box(-25,-9,35,-4,6,35.45,'ms_olive')
    for x0,x1,a,b in ((-24,-14.5,35.7,36.8),(-14.5,-5,36.8,35.7)):
        s.facet((f.pt(x0,-8,a),f.pt(x0,5,a),f.pt(x1,5,b),f.pt(x1,-8,b)),'paper')
        for y in (-8,5):
            q=(f.pt(x0,y,35.45),f.pt(x0,y,a),f.pt(x1,y,b),f.pt(x1,y,35.45))
            s.facet(q if y<0 else q[::-1],'birch')
    for x in (-24,-5):
        f.box(x-.15,-8,35.45,x+.15,5,35.7,'birch')
    # Warm light caught off the existing reading path.
    f.lathe(62,48,3,[(0,7,'iron'),(4,7,'iron'),(5,4,'iron'),(42,4,'iron'),
                     (42,6,'iron'),(51,6,'tube'),(54,8,'iron')],8,vertical=True)
    s.box(2666,-208,3,2674,-200,57,HIDE,structural=True)
    s.pools.append((2663,-205,46,(84,74,54),212))
    # A freestanding stone seat at the northern end, open on either side.
    seat=_Frame(s,2445.734-(104+508.267)*.04+5,104,degrees(atan2(1,-.04)))
    for u in (-33,33):
        seat.box(u-5,-8,0,u+5,8,18,'rd_cast')
    seat.box(-49,-9.5,18,49,9.5,23,'stone','rd_nose')
    seat.box(-49,-9.5,23,49,9.5,24,'rd_slab')
    beam(s,seat.pt(-49,0)[:2],seat.pt(49,0)[:2],19,0,24)


def _repair(s):
    """One damaged bicycle at a public air pump beside the dormitory walk."""
    f=_Frame(s,-2904,-1734,90,3)
    s.pave(-2952,-1884,0,-2854,-1597,3,'rd_cast',sides={5:'rd_slab'})
    # Floor rack and the two hoops, at slightly different heights.
    for x in (-72,-17):
        f.box(x-4,15,0,x+4,37,2,'wc_metal')
        for y in (18,34):
            f.bar((x,y,1),(x,y,33),1.65,'wr_zinc',6)
        f.bar((x,18,33),(x,34,33),1.7,'wr_zinc',6)
    for x in (-31,31):
        # Rim and rubber are two continuous annuli around an empty hub.
        def pt(j,d,r):
            return f.pt(x+r*cos(tau*j/18),d,21+r*sin(tau*j/18))
        profile=((5,21,'bike_rubber'),(8,21,'bike_rubber'),(8,18,'bike_rubber'),
                 (7,17,'silver'),(6,17,'iron'),(5,18,'silver'))
        for j in range(18):
            for i,(d,r,k) in enumerate(profile):
                e,R,_=profile[i-1]
                s.facet((pt(j,e,R),pt(j+1,e,R),pt(j+1,d,r),pt(j,d,r)),k)
            if j%2==0:
                a=tau*j/18
                f.bar((x,6.5,21),(x+17*cos(a),6.5,21+17*sin(a)),.38,'wr_zinc')
        f.lathe(x,0,21,[(3,2.7,'wc_metal'),(10,2.7,'iron')],8)
    for a,b in [((-31,21),(-11,45)),((-31,21),(-4,17)),((-4,17),(-12,50)),
                ((-4,17),(19,42)),((-11,45),(19,42)),((17,51),(31,21))]:
        f.bar((a[0],6.5,a[1]),(b[0],6.5,b[1]),1.6,'ws_actred',6)
    f.bar((17,6.5,51),(23,6.5,55),1.5,'wr_zinc',6)
    f.bar((23,-8,55),(23,21,55),1.4,'wr_zinc',6)
    for y in (-8,14):
        f.bar((23,y,55),(23,y+7,55),2,'bike_rubber',6)
    f.box(-19,3,50,-6,10,53,'bike_rubber')
    f.lathe(-4,0,17,[(2,6,'wc_metal'),(5.8,6,'iron')],9)
    f.bar((-4,2,17),(-12,2,10),1,'wr_zinc')
    f.box(-14,-4,9,-10,2,11,'bike_rubber')
    f.bar((-11,6.5,18),(-21,18,0),1,'wc_metal')
    f.bar((-11,6,43),(-17,18,32),1.2,'black')
    s.box(-2915,-1781,3,-2906,-1687,45,HIDE,structural=True)
    for x in (-72,-17):
        s.box(-2940,-1737+x,3,-2921,-1731+x,36,HIDE,structural=True)
    # Plunger, barrel, cylinder gauge and the slack rubber air line.
    f.box(81,-13,0,109,15,3,'iron','pv_zinc',solid=True)
    f.lathe(95,2,0,[(3,6,'iron'),(6,6,'pv_zinc'),(7,4,'iron'),
                     (40,4,'ms_olive'),(43,5,'silver'),(44,5,'iron'),
                     (44,1.5,'iron'),(55,1.5,'silver')],8,vertical=True)
    f.bar((83,2,55),(107,2,55),2.4,'bike_rubber',8)
    f.lathe(95,0,34,[(-7,4,'paper'),(-7,5,'iron'),(-5,5,'wr_zinc'),(-4,4,'iron'),
                     (0,4,'iron')],10)
    f.bar((95,-7.25,34),(97,-7.25,37),.35,'iron')
    s.box(-2911,-1644,6,-2901,-1634,58,HIDE,structural=True)
    cord=[(95,-2,9),(91,-7,5),(84,-16,1),(70,-23,1),(55,-23,1),
          (45,-16,1),(40,-8,3),(40,5,5)]
    for a,b in zip(cord,cord[1:]):
        f.bar(a,b,.93,'bike_rubber',6)
    f.box(-136,21,0,-130,27,125,'wc_metal',solid=True)
    f.box(-136,-10,121,-130,21,125,'pv_zinc')
    f.box(-150,-16,116,-116,-4,122,'iron')
    f.box(-148,-15,115,-118,-5,116,'tube')
    s.pools.append((-2890,-1852,104,(76,91,100),298))


def _deliveries(s):
    """Tray return opposite the refectory. The retaining fence stays closed."""
    _trunks(s,((-2388,1328),))
    for x in (-2850,-2716,-2582):
        s.pave(x-66,1223,0,x+66,1390,3,'rd_cast',sides={5:'rd_slab'})
    f=_Frame(s,-2705,1314,0,3)
    # A low trolley carrying two insulated soup urns. Rubber tyres have
    # recessed hubs, and the handle bends out behind the body.
    for x in (-36,36):
        for v in (-18,18):
            f.lathe(x,v,6,[(-2,6,'bike_rubber'),(2,6,'bike_rubber')],10)
            f.lathe(x,v,6,[(-2.4,3,'wc_metal'),(2.4,3,'pv_zinc')],8)
            f.box(x-1.5,v-4,5,x+1.5,v-3,14,'wr_zinc')
            f.bar((x,v-3,6),(x,v,6),1.5,'iron')
    f.box(-49,-24,14,49,24,18,'iron','wc_metal',solid=True)
    for v in (-19,19):
        f.bar((44,v,18),(56,v,51),1.8,'wr_zinc',6)
    f.bar((56,-19,51),(56,19,51),2,'bike_rubber',8)
    for x in (-23,18):
        f.lathe(x,0,18,[(0,13,'iron'),(3,16,'wr_zinc'),(31,16,'pv_zinc'),
                         (32,16.5,'rb_gasket'),(34,16.5,'silver'),(36,14,'wr_zinc'),
                         (36,5,'wr_zinc'),(38,5,'iron')],12,vertical=True)
        for du in (-1,1):
            a=x+du*16
            f.bar((a,-7,44),(a+du*3,-7,42),1,'iron')
            f.bar((a,7,44),(a+du*3,7,42),1,'iron')
            f.bar((a+du*3,-7,42),(a+du*3,7,42),1.3,'wc_metal')
        f.box(x-3,15.6,40,x+3,17.5,50,'iron')
    s.box(-2742,1299,21,-2672,1329,57,HIDE,structural=True)
    for x,y,z,yaw in [(-2870,1297,10.5,4),(-2870,1297,25.45,4),
                      (-2836,1301,10.5,-12),(-2836,1301,25.45,-12),
                      (-2836,1301,40.4,-12),(-2802,1336,10.5,-27)]:
        _item(s,'crate','junk/plasticcrate01a',x,y,z,yaw)
    s.box(-2879,1285,3,-2861,1309,33,HIDE,structural=True)
    s.box(-2846,1289,3,-2826,1313,48,HIDE,structural=True)
    s.box(-2814,1324,3,-2790,1348,18,HIDE,structural=True)
    _item(s,'cart','equipment/cart_utility_01',-2578,1336,3,24,(11,16,39))
    _item(s,'bin','interiors/trashcankitchen01',-2588,1261,3,4,(9,9,38))
    _item(s,'plate','fairgrounds/garbage_paper_plate',-2658,1355,3,17)
    # Narrow wash drain between the crates and the trolley.
    f.box(-72,-68,0,-54,58,.35,'iron')
    for j in range(24):
        f.box(-72,-68+5.3*j,.35,-54,-65+5.3*j,.95,'pv_zinc')
    # Work light on a curved conduit over the rear of the serving cart.
    f.lathe(-15,61,0,[(0,6,'iron'),(3,6,'iron'),(6,3,'wr_zinc'),
                       (86,3,'ms_olive'),(89,2,'iron')],8,vertical=True)
    s.box(-2723,1372,3,-2717,1378,92,HIDE,structural=True)
    neck=[(61,89),(61,100),(59,105),(54,108),(32,108),(25,104),(25,99)]
    for (y,h),(Y,H) in zip(neck,neck[1:]):
        f.bar((-15,y,h),(-15,Y,H),2,'wr_zinc',7)
    f.lathe(-15,25,89,[(0,3,'tube'),(4,4,'tube'),(5,12,'iron'),
                        (9,4,'ms_olive'),(11,3,'iron')],10,vertical=True)
    # A concrete loading curb at the far end. The former tall mesh is
    # absent across the entire apron, including above the rubber buffers.
    curb=_Frame(s,-2210,1419.188+(-2210+1972.327)*.02076-5,degrees(atan2(.02076,1)))
    curb.box(0,-9.5,0,233,9.5,19,'rd_cast')
    curb.box(0,-9.5,19,233,9.5,24,'rd_nose')
    for x in (11,74,137,200):
        curb.box(x,9.5,6,x+22,12,21,'bike_rubber')
        for u in (x+3,x+19):
            curb.box(u,12,12,u+1.8,12.5,14,'silver')
    beam(s,curb.pt(0,0)[:2],curb.pt(233,0)[:2],19,0,24)
    s.pools.append((-2720,1334,87,(79,84,67),264))


def _books(s):
    """Second-hand books by the commercial street, left under a rain fly."""
    _trunks(s,((-3046,-357),))
    s.pave(-3162,-552,0,-2970,-427,3,'rd_cast',sides={5:'rd_slab'})
    _item(s,'folding','interiors/table_folding',-3076,-493,3,0,(17,42,29))
    _item(s,'chair','interiors/foldingchair',-3121,-481,3,-21,(10,10,35))
    _item(s,'books','interiors/books01',-3076,-454,33,1)
    _item(s,'books','interiors/books02',-3078,-477,33,-8)
    _item(s,'mug','cs_office/coffee_mug',-3084,-516,33,78)
    _item(s,'opencase','waterfront/suitcase_open',-3018,-460,3,69)
    _item(s,'box','junk/cardboard_box04',-3020,-515,16.15,-6)
    s.box(-3039,-536,3,-3001,-494,29,HIDE,structural=True)
    f=_Frame(s,-3076,-493,0,3)
    # Staggered hardcover piles. The exposed fore edge and binding are
    # solid surfaces, including on the books protruding from each stack.
    for x,y,base,n in ((-2,-35,30,4),(7,-15,30,2),(55,-21,26.3,5)):
        for j in range(n):
            l=x-9+(j%3)*1.2
            b=y-6+(j%2)*1.4
            z=base+2.6*j
            tint=('ms_olive','ws_actred','blue','wr_oak')[(j+n)%4]
            f.box(l,b,z,l+17,b+12,z+.45,tint)
            f.box(l,b,z+.45,l+16.5,b+11.7,z+2.2,'birch')
            f.box(l,b,z+2.2,l+17,b+12,z+2.6,tint)
            f.box(l+16.5,b,z+.45,l+17,b+12,z+2.2,tint)
    # Three ridges, hem and guy loops, open towards the street at +X.
    for x in (-73,95):
        for y in (-54,55):
            f.box(x-2,y-2,0,x+2,y+2,119 if x<0 else 100,'wc_metal',solid=True)
            f.box(x-6,y-6,0,x+6,y+6,4,'rd_cast')
    roof=((-76,119),(-55,114),(-21,112),(6,117),(43,106),(74,100),(99,100))
    for i,((x,z),(X,Z)) in enumerate(zip(roof,roof[1:])):
        for j in range(6):
            a,b=-60+j*20,-40+j*20
            q=[f.pt(x,a,z),f.pt(x,b,z),f.pt(X,b,Z),f.pt(X,a,Z)]
            mat='ws_fabric' if j in (0,2,5) else 'sage'
            s.facet(q,mat)
            s.facet(q[::-1],mat)
    for x,z in ((-73,118),(6,116),(95,99)):
        f.bar((x,-55,z),(x,56,z),1.4,'iron',6)
    for y in (-54,55):
        f.bar((-73,y,106),(6,y,116),1.6,'iron')
        f.bar((6,y,116),(95,y,91),1.6,'iron')
    for j in range(12):
        a=-60+j*10
        q=[f.pt(99,a,100),f.pt(99,a,90+j%2),f.pt(99,a+10,90+(j+1)%2),f.pt(99,a+10,100)]
        s.facet(q,'ws_fabric')
        s.facet(q[::-1],'ws_fabric')
    f.bar((4,0,115),(4,0,95),.9,'iron')
    f.lathe(4,0,84,[(0,3,'tube'),(5,5,'tube'),(9,4,'tube'),
                    (9,12,'wc_metal'),(12,5,'iron')],9,vertical=True)
    s.pools.append((-3066,-501,82,(106,83,53),250))


def install(s):
    if s.chapter not in _RUNS or hasattr(s,'street_corner'):
        return False
    old=s.group,s.tier
    try:
        s.tier=0
        _open(s)
        s.group='street_corner'
        {5:_salvage,8:_reading,11:_repair,12:_deliveries,13:_books}[s.chapter](s)
        s.street_corner=_RUNS[s.chapter][:2]
    finally:
        s.group,s.tier=old
    return True
