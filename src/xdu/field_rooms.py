"""Chapter 15: fitness testing beneath the rostrum, exercise lane opposite.

The three assessment types and the location beneath the north grandstand
are from the PE department. The two doors, test stations and exact room
layout are an interpretation. Keep the track, both stairs and can homes.
"""
from math import cos, sin, tau
from random import Random

from source import HIDE
from .finale import sector_xy
from .floor_tools import Frame


class _Local(Frame):
    def __init__(self, s, x, y):
        self.s, self.x, self.y = s, x, y

    def cylinder(self, u, v, profile, n=8):
        """Stepped tube with integral shoulders and caps, vertical axis."""
        ring = [(cos(tau*(i+.5)/n), sin(tau*(i+.5)/n)) for i in range(n)]
        previous = None
        for z, r, material in profile:
            rim = tuple(self.at(u+r*a,v+r*b,z) for a,b in ring)
            if previous is None:
                self.s.facet(rim,material)
            else:
                for i in range(n):
                    self.s.facet((previous[i-1],rim[i-1],rim[i],previous[i]),material)
            previous = rim
        self.s.facet(rim[::-1],material)


def _podium(f):
    """Leave the original roof surface at 192 and both side flights intact."""
    s,x,y=f.s,f.x,f.y
    slab=(x-88,y-214,0,x+310,y+214,192)
    ledge=(x+310,y-211,3,x+350,y+211,115)
    toe=(x+350,y-141,3,x+385,y+141,58)
    keep=[]
    for o in s.boxes:
        l,b,z,r,t,h=o.b
        if o.group=='north_field':
            if o.b==slab:
                o.b=l,b,150,r,t,h
                o.mats[4]='xdu/ceiling'
                o.pave=False
            elif o.b in (ledge,toe):
                o.b=l,b,z,r,y+(90 if o.b==ledge else 82),h
        elif o.group=='field_depth' and (l in (x+350,x+385) and h<=115
                and y-211<=b<t<=y+211):
            # Cut back only the old fascia ribs intersecting this doorway.
            limit=y+(90 if l==x+350 else 82)
            if b>=limit:continue
            if t>limit:o.b=l,b,z,r,limit,h
        keep.append(o)
    s.boxes[:]=keep
    # Register the raised slab on the ground NAV's 16-unit grid. Its two
    # walkable seams coincide with the old tread edges at Y=-210 and +206.
    s.upper.append(dict(bounds=f.bounds(-100,-228,304,224),z=192,stairs=[],voids=[],
                        _group='north_field',_tier=2))
    s.pave(*f.at(-88,-214,3),*f.at(310,214,6),'stone',sides={5:'lv_terrazzo'})
    for a,b in ((-214,-200),(200,214)):
        f.solid(-88,a,6,310,b,150)
    # The back wall is formed around an existing full-height canopy post.
    for a,b in ((-200,-171),(-67,-10),(10,40),(168,200)):
        f.solid(-88,a,6,-70,b,150,sides={0:'stone'})
    f.solid(-88,-171,114,-70,-67,150,sides={0:'stone'})
    f.solid(-88,40,6,-70,168,50,sides={0:'stone'})
    f.solid(-88,40,119,-70,168,150,sides={0:'stone'})
    # Frosted wired glass has a real recess, sill, beads and opaque solid.
    f.solid(-81,40,50,-77,168,119,'fr_glass')
    f.box(-92,37,48,-65,171,51,'stone')
    for v in (40,81,123,165):
        f.box(-84,v,51,-74,v+3,119,'wr_zinc')
    for z in (51,97,116):
        f.box(-84,40,z,-74,168,z+3,'wr_zinc')
    f.solid(296,-200,6,310,90,150,sides={1:'ws_paint'})
    f.solid(296,194,6,310,200,150,sides={1:'ws_paint'})
    f.solid(296,90,114,310,194,150,sides={1:'ws_paint'})
    # Light-coloured recessed entry under the red apron. The old trim at
    # X=310 remains above it. The two vertical supports end below that trim.
    f.solid(310,194,3,350,211,115,'stone')
    f.solid(310,90,110,350,194,115,'stone')
    f.box(310,90,107,354,194,110,'wr_zinc')
    f.box(350,90,110,354,194,115,'stone')
    for l,r,a in ((296,310,90),(-88,-70,-171)):
        for b in (a,a+101):
            f.box(l,b,6,r,b+3,102,'ws_metal')
        f.box(l,a,102,r,a+104,106,'ws_metal')
        f.box(l,a,110,r,a+104,114,'wr_zinc')
        f.box(l+5,a,106,r-5,a+104,110,'fr_glass')
        for v in (a,a+51,a+102):
            f.box(l,v,106,r,v+2,110,'ws_metal')
        f.box(l,a+3,6,r,a+101,7,'wr_zinc')
    # An open pair of sliding leaves, stacked along the interior wall.
    f.box(288,-19,104,296,195,108,'wr_zinc')
    for v in (-17,36):
        f.box(292,v,8,296,v+53,104,'ws_metal')
        for z,h,key in ((13,41,'wr_zinc'),(46,97,'fr_glass')):
            f.box(291,v+4,z,292,v+49,h,key)
        for z in (49,73):
            f.box(287,v+45,z,291,v+48,z+2,'silver')
        f.rail((287,v+46,49),(287,v+46,75),1.2,'silver')
    f.box(312,93,123,316,191,147,'ws_metal',{1:'fr_class'},True)
    for v in (101,183):
        f.box(310,v,125,312,v+4,145,'iron')
    f.box(321,111,103,336,173,107,'iron')
    f.box(323,113,101,334,171,103,'tube')
    s.pools.append((*f.at(331,142,83),(97,106,92),181))
    # Skirting, soffit cross-members, a service run and pendant battens.
    for a in (-200,198):
        f.box(-70,a,6,296,a+2,15,'wr_skirt')
        for l,r in (((-70,68),(132,296)) if a<0 else ((-70,296),)):
            f.box(l,a,64,r,a+2,66,'wr_zinc')
    for l,a,b in ((-70,-200,-171),(-70,-67,200),(294,-200,90)):
        f.box(l,a,6,l+2,b,15,'wr_skirt')
    for u in (45,193):
        f.box(u,-200,136,u+14,200,150,'ceiling')
    for v in (-92,88):
        for u in (16,170):
            for a in (-18,18):
                f.rail((u+a,v,130),(u+a,v,150),.9,'wr_zinc')
            f.lamp(u,v,130,None if (v<0 and u<100) else (91,101,90),223)
    for z in (126,133):
        f.rail((-63,-200,z),(-63,200,z),1.5,'wr_zinc',6)
    for v in (-191,-44,29,179):
        f.box(-70,v,122,-61,v+3,135,'ws_metal')


def paints():
    """Original enamel, faded exercise vinyl, short pile and instrument dials."""
    from materials import age, canvas, label, noisy
    rng=Random(919)
    im,d=canvas('#2b5354',512,128)
    for y in (5,119):
        d.rectangle((6,y,505,y+2),'#c8c2a3')
    for x in (14,497):
        for y in (16,111):
            d.ellipse((x-4,y-4,x+4,y+4),'#242826')
            d.line((x-2,y,x+2,y),'#c2cac0',2)
    label(d,(256,62),'体 测 教 室',404,82,'#e5dfc6')
    yield 'fr_class',age(im,1.05)

    # Small steel-backed pictograms. A subject name is all that is known,
    # so there is no invented official notice, date, score or instruction.
    ink='#354d50'
    im,d=canvas('#c7c9b6',512,512)
    for i,name in enumerate(('身高体重','肺活量','坐位体前屈')):
        z=96+160*i
        d.rounded_rectangle((30,z-66,160,z+66),13,'#386361')
        d.line((179,z+44,478,z+44),'#909c8e',2)
        label(d,(330,z-3),name,283,52,ink)
    white='#e0dfc8'
    d.ellipse((79,52,102,75),white)
    for a in (((90,85),(90,111),(76,138)),((90,111),(103,138)),
              ((70,104),(81,85),(100,85),(110,104))):
        d.line(a,white,9)
    d.line(((64,144),(122,144),(122,47),(86,47)),white,5)
    for y in range(53,136,10):d.line((117,y,121,y),white,2)
    d.line(((95,206),(95,244)),white,9)
    for k in (-1,1):
        d.line(((95,243),(95+k*30,268)),white,8)
        d.polygon([(95+k*x,256+y) for x,y in ((6,-16),(19,-30),(28,-30),
                   (39,-13),(45,14),(41,40),(19,35),(6,24))],white)
    d.ellipse((77,384,99,406),white)
    d.line(((137,444),(63,444),(83,410),(124,412)),white,11)
    d.line(((106,430),(137,430),(137,450)),white,5)
    yield 'fr_tests',age(im,1.12)

    im,d=canvas('#597274')
    for x in range(0,256,8):
        d.line((x,0,x,255),'#425457',2)
        d.line((x+2,0,x+2,255),'#7c8d88',1)
        d.line((x+3,0,x+3,255),'#667d7b',2)
    yield 'fr_glass',age(im,1.79)

    im,d=canvas('#d1cdbb',512,64)
    for k in range(51):
        x=6+10*k
        d.line((x,0,x,31 if not k%5 else 16),('#91402f' if not k%10 else ink),2)
        if k%10==0 and k not in (0,50):
            label(d,(x,45),str(k),48,23,ink)
    yield 'fr_cm',age(im,.71)
    im,d=canvas('#242d2b',256,128)
    for u in (15,74,133,192):
        for y in (15,61,107):
            d.line((u+3,y,u+36,y),'#414c43',6)
        for x in (u,u+39):
            for y in (20,66):d.line((x,y,x,y+35),'#38433e',5)
    d.polygon(((7,2),(194,2),(92,121),(0,121)),'#34403a')
    yield 'fr_lcd',noisy(im,2)

    im,d=canvas('#385846',512,512)
    for _ in range(32000):
        u,v=rng.randrange(512),rng.randrange(512)
        d.line((u,v,u+rng.randrange(-2,3),v+rng.randrange(2,8)),
               rng.choice(('#415b49','#6a7d50','#324d42','#264838','#586845')))
    yield 'fr_grass',age(im,1.15)
    im,d=canvas('#315675',512,512)
    for k in range(0,512,32):
        for y in (4,506):
            q=rng.randrange(2,13)
            d.line(((k,y),(k+7,y+q*(1 if y<255 else -1)),(k+17,y)),'#2a4e68',2)
    for k,c in ((2,'#203542'),(6,'#5a7685'),(13,'#203c4b')):
        d.rounded_rectangle((k,k,511-k,511-k),11,outline=c,width=3)
    for k in range(18,494,8):
        for y in (11,500):
            d.line((k,y,k+4,y),'#869391')
            d.line((y,k,y,k+4),'#869391')
    for _ in range(164):
        x,y=rng.randrange(512),rng.randrange(512)
        d.line((x,y,x+rng.randrange(-14,15),y+rng.randrange(-9,8)),
               rng.choice(('#697b7f','#455d6c','#243c5a')))
    yield 'fr_cushion',age(im,1.22)
    for key,color in (('fr_blue','#26577a'),('fr_grip','#cba846')):
        im,d=canvas(color)
        for _ in range(214):
            x,y=rng.randrange(256),rng.randrange(256)
            d.line((x,y,x+rng.randrange(-3,4),y+2),
                   rng.choice(('#767d79','#554539','#776e52')))
        yield key,age(im,1.13)


def _scales(f):
    """Two scales with a head stop, standing pad and side readout."""
    for u in (22,103):
        f.solid(u-16,163,6,u+16,198,10,'ws_metal')
        f.box(u-14,164,10,u+14,196,12,'deskwhite')
        for k in (-1,1):
            a=u+k*6
            f.box(a-5,167,12,a+5,187,13,'bike_rubber')
            for v in range(170,185,4):
                f.box(a-4,v,13,a+4,v+1,14,'iron')
        f.solid(u-3,190,12,u+3,197,96,'wr_zinc')
        f.box(u-2,189,14,u+2,190,94,'iron')
        for z in range(22,91,4):
            f.box(u-2,188,z,u+(2 if z%20==2 else 0),189,z+1,'deskwhite')
        f.solid(u-5,169,93,u+5,197,99,'deskwhite',{4:'iron'})
        f.cylinder(u,176,((91,2,'iron'),(93,2,'ws_metal')))
        f.box(u-4,188,56,u+15,194,62,'wr_zinc')
        f.box(u+5,183,54,u+21,189,64,'deskwhite')
        f.box(u+7,182,56,u+19,183,62,'fr_lcd',fit=True)
        f.rail((u+13,189,55),(u+10,194,47),.95,'bike_rubber')
        f.rail((u+10,194,47),(u,194,45),.95,'bike_rubber')
    f.box(69,-200,55,131,-197,117,'ws_metal')
    f.sign(100,-197,57,58,58,3,'fr_tests')
    # Waiting seats built over the enclosed metal equipment chest.
    f.solid(-68,45,6,-43,163,22,'ws_metal')
    for v in (47,86,125):
        f.box(-66,v,22,-41,v+36,25,'fr_blue',{5:'fr_cushion'},True)
        f.box(-68,v,25,-64,v+36,46,'fr_blue',{1:'fr_cushion'},True)
        f.box(-43,v,10,-42,v+36,21,'wr_zinc')
        f.box(-42,v+14,16,-40,v+22,19,'iron')
    for v in (46,85,124,162):
        for u in (-65,-44):
            f.rail((u,v,22),(u,v,33),1.3,'silver')
        f.rail((-66,v,33),(-43,v,33),1.4,'silver')


def _reach(f):
    # Low vinyl benches, vertical sole plates and movable reach stops.
    # Position these along a side wall, out of both doorway approaches.
    for u,v in ((68,-180),(145,-193)):
        f.solid(u-21,-198,6,u+21,-117,10,'ws_metal')
        f.box(u-20,-167,10,u+20,-117,12,'fr_blue',{5:'fr_cushion'},True)
        f.solid(u-20,-198,10,u+20,-168,23,'wr_zinc')
        f.box(u-20,-168,10,u+20,-166,24,'deskwhite')
        for a in (u-16,u+6):
            f.box(a,-166,11,a+10,-165,22,'bike_rubber')
        f.box(u-4,-198,23,u+4,-154,26,'deskwhite')
        f.box(u-3,-198,26,u+3,-154,27,'ws_metal')
        f.box(u-2,-196,27,u+2,-156,28,'wr_zinc')
        f.box(u+5,-196,23,u+9,-169,24,'deskwhite')
        for j in range(13):
            f.box(u+5,-195+2*j,24,u+(9 if j%4==0 else 7),-194+2*j,25,'iron')
        f.box(u-9,v,27,u+9,v+2,33,'fr_grip')
        f.box(u-3,v-1,27,u+3,v+3,29,'iron')
        f.box(u-16,-195,23,u-7,-182,28,'deskwhite',{5:'fr_lcd'},True)
    # Ventilated lockers at the corner. Tops are capped against the wall.
    f.solid(-68,-198,6,7,-174,90,'ws_metal')
    for u in (-67,-42,-17):
        for z in (9,49):
            f.box(u,-174,z,u+23,-173,z+39,'wr_zinc')
            for h in range(z+29,z+36,3):
                f.box(u+5,-173,h,u+18,-172,h+1,'iron')
            f.box(u+16,-173,z+11,u+20,-171,z+17,'ws_metal')
            f.rail((u+7,-170,z+11),(u+7,-170,z+19),1.15,'silver')
            for h in (11,19):
                f.rail((u+7,-173,z+h),(u+7,-170,z+h),1.15,'silver')
    f.box(-69,-199,90,8,-173,92,'wr_zinc')


def _breath(f):
    # Spirometry. A pair of handheld turbines docked on a short retaining
    # fork, a flexible hose back to each box, and loose disposable tips.
    f.solid(244,-161,6,294,-35,38,'wr_oak')
    f.solid(242,-162,38,295,-34,41,'deskwhite')
    for v in (-159,-118,-77):
        f.box(243,v,9,244,v+39,36,'birch')
        f.box(242,v+4,29,243,v+16,32,'ws_metal')
    for v in (-139,-58):
        f.box(259,v-10,41,281,v+10,47,'wr_zinc')
        f.box(271,v-9,47,280,v+9,58,'deskwhite')
        f.box(270,v-7,49,271,v+7,56,'fr_lcd',fit=True)
        for a in (v-6,v-1,v+4):
            f.box(262,a,47,267,a+3,48,'ws_metal')
        f.cylinder(252,v,((41,5,'iron'),(42,5,'ws_metal'),(43,2,'wr_zinc'),
                          (49,2,'wr_zinc'),(49,3,'iron'),(51,3,'ws_metal')))
        f.rail((252,v,51),(251,v,57),1.8,'fr_blue',7)
        f.rail((248,v,57),(256,v,57),3.2,'fr_blue',8)
        f.rail((245,v,57),(249,v,57),1.7,'deskwhite',7)
        pts=((255,v,57),(257,v+7,55),(255,v+11,48),(257,v+14,42),
             (266,v+15,42),(275,v+13,44),(274,v+9,45))
        for a,b in zip(pts,pts[1:]):
            f.rail(a,b,.91,'bike_rubber',6)
        f.rail((275,v-8,45),(285,v-12,42),.9,'bike_rubber')
        f.rail((285,v-12,42),(296,v-12,46),.9,'bike_rubber')
        f.box(293,v-16,43,296,v-8,49,'wr_zinc')
    f.box(249,-115,41,270,-98,42,'ws_metal',{5:'paper'},True)
    f.box(267,-110,42,269,-102,43,'silver')
    f.rail((250,-113,42.7),(264,-109,42.7),.56,'iron')
    f.box(270,-97,41,287,-82,46,'wr_oak')
    for u,v in ((274,-88),(279,-92),(283,-88)):
        f.cylinder(u,v,((46,1.7,'deskwhite'),(52,1.7,'deskwhite'),
                        (52,1.2,'deskwhite'),(51,1.2,'iron')),7)
    f.prop('chair','_interiors/chair_office2',224,-105,6,22)
    f.solid(211,-116,6,240,-94,39,HIDE)
    # Electrical raceway will meet the wall, never the sliding leaves.
    f.box(294,-170,48,296,-34,51,'ws_metal')
    f.box(294,-170,51,296,-166,150,'ws_metal')
    f.box(273,-117,41,293,-115,42,'deskwhite',{5:'fr_cm'},True)


def _waiting(f):
    # A half-collapsed kit bag, bands and a raised zip on the window seat.
    U,V=-53,65
    outline=((-6,-10),(-4,-13),(4,-13),(7,-9),(7,10),(4,13),(-4,13),(-6,10))
    prev=None
    for z,s,c in ((25,.87,'iron'),(27,1,'bike_rubber'),(34,.98,'fr_blue'),(37,.73,'fr_blue')):
        rim=[f.at(U+x*s,V+y*s,z) for x,y in outline]
        if prev:
            for i in range(8):f.s.facet((prev[i-1],rim[i-1],rim[i],prev[i]),c)
        prev=rim
    f.s.facet(rim[::-1],'fr_blue')
    f.rail((U,55,37),(U,75,37),.64,'iron')
    for v in (59,71):
        for k in (-1,1):
            a=U+k*7
            f.rail((a,v,26),(a,v,34),.81,'ws_metal')
            f.rail((a,v,34),(U+2*k,v,41),.81,'ws_metal')
        f.rail((U-2,v,41),(U+2,v,41),1,'iron')
    f.cylinder(-53,103,((25,3,'iron'),(26,3,'wr_zinc'),(36,3,'ws_seagreen'),
                         (37,2.5,'wr_zinc'),(39,2.5,'iron')))
    # Wall fan. No hidden moving entity, use prompt or interactive switch.
    u=216
    f.box(u-6,187,93,u+6,200,110,'ws_metal')
    f.rail((u,173,104),(u,189,104),5,'wr_zinc',8)
    def pt(i,r,v):
        t=tau*i/20
        return u+cos(t)*r,v,104+sin(t)*r
    for i in range(20):
        f.rail(pt(i,24,178),pt(i+1,24,178),1.12,'wr_zinc')
        f.rail(pt(i,16,175),pt(i+1,16,175),.56,'wr_zinc',4)
        f.rail(pt(i,24,178),pt(i,4,173),.54,'ws_metal',4)
        if i%4:continue
        poly=[f.at(*pt(i+t,r,182)) for t,r in ((0,3),(0,20),(1.6,21),(1.1,4))]
        for p in (poly,poly[::-1]):f.s.facet(p,'fr_blue')
        f.rail(pt(i,24,178),pt(i,24,185),.84,'ws_metal')
        f.rail(pt(i,24,185),pt(i,4,186),.93,'ws_metal')
    f.s.facet([f.at(*pt(i,5,173)) for i in reversed(range(20))],'ws_metal')
    cord=((u,195,94),(226,194,67),(237,194,55),(251,194,52),(259,197,55))
    for a,b in zip(cord,cord[1:]):f.rail(a,b,.8,'bike_rubber')
    f.box(256,196,51,264,200,59,'wr_zinc')


def _post(f,u):
    # Diameters include the sleeve and collar, not a square filler. The
    # small stepped support hulls follow the short welded diagonal braces.
    f.cylinder(u,0,((5,6,'iron'),(7,6,'ws_metal'),(8,4,'wr_zinc'),
                    (13,4,'fr_blue'),(14,3.2,'fr_blue'),
                    (43,3.2,'fr_blue'),(43,4,'ws_metal'),(50,4,'fr_blue'),
                    (50,3.2,'fr_blue'),(88,3.2,'fr_blue'),(89,4,'wr_zinc'),
                    (98,4,'fr_blue'),(98,4.8,'wr_zinc'),(100,4.8,'wr_zinc'),
                    (100,4,'fr_blue'),(107,4,'fr_blue'),(108,3,'ws_metal')))
    f.solid(u-2,-26,5,u+2,26,23,HIDE)
    f.solid(u-2,-14,23,u+2,14,39,HIDE)
    for k in (-1,1):
        a,b=sorted((k*24,k*36))
        f.box(u-5,a,5,u+5,b,7,'wr_zinc')
        f.rail((u,30*k,7),(u,2*k,47),1.68,'fr_blue',6)
        f.rail((u,30*k,7),(u,27*k,11.3),2.38,'ws_metal',6)
        for j in (-3,3):
            f.cylinder(u+j,k*33,((7,1,'iron'),(8.5,1,'ws_metal')),5)
    # Through-bolts on the side of the adjustable clamp.
    for z in (92,96):
        f.rail((u,-4.6,z),(u,4.6,z),1,'iron',5)


def _pad(f,v):
    # One folding crash pad in two leaves. Thin webbing lifting loops stay
    # inside the gap to each post. Top height is also the actual footing.
    for b,t in ((v-42,v),(v,v+42)):
        cushion=f.solid(19,b,5,92,t,8,'fr_blue',{5:'fr_cushion'})
        cushion.mode='fit'
        cushion.pave=True
        for u,k in ((19,-1),(92,1)):
            q=(b+t)//2
            for d in (-7,7):
                f.rail((u,q+d,7),(u+3*k,q+d,6),.8,'bike_rubber',4)
            f.rail((u+3*k,q-7,6),(u+3*k,q+7,6),.8,'bike_rubber',4)
    for u in (21,85):
        f.box(u,v-3,8,u+4,v+3,9,'ws_metal')


def _exercise(s):
    """Preserve the fifteen existing bar pairs and both east gate openings."""
    x,y=sector_xy(s,97,959)
    bases=[]
    for o in s.boxes:
        l,b,z,r,t,h=o.b
        if (o.group=='north_field' and l==x-3 and (r-l,t-b,z,h)==(6,6,4,103)
                and 'xdu/blue' in o.mats):
            bases.append(b+3)
    # The old cuboid bars and their four reinforcing bands are replaced in
    # situ. The original upright solids remain as the exact player hulls.
    old=set()
    for v in bases:
        for u in (x,x+111):
            for d,z,h in ((6,4,11),(4,86,99),(5,98,100),(4,106,108)):
                old.add((u-d,v-d,z,u+d,v+d,h))
    keep=[]
    for o in s.boxes:
        if o.group=='field_depth' and o.b in old:continue
        if o.group=='north_field':
            l,b,z,r,t,h=o.b
            if b+3 in bases and (t-b,z,h)==(6,4,103) and l in (x-3,x+108) and r-l==6:
                o.mats[:]=[HIDE]*6
            if b+3 in bases and (l,r,t-b,z,h)==(x-3,x+114,6,100,106):continue
        keep.append(o)
    s.boxes[:]=keep
    # The two extra end pairs frame the #13 approach but leave a clear
    # east-west corridor wider than the gate, including the return lane.
    rows=sorted([*bases,y-300,y+300])
    for i,v in enumerate(rows):
        f=_Local(s,x,v)
        if v not in bases:
            for u in (0,111):f.solid(u-3,-3,4,u+3,3,103,HIDE)
        # Continue short pile between adjacent stations, ending neatly
        # at the horizontal gates. The two new strips meet an existing
        # paved edge 132 HU behind the frames.
        lo=(rows[i-1]-v)//2 if i and v-rows[i-1]<350 else -106
        hi=(rows[i+1]-v)//2 if i+1<len(rows) and rows[i+1]-v<350 else 106
        if v==y-624:hi=192
        if v==y-300:lo=-132
        if v==y+300:hi=132
        if v==y+624:lo=-192
        base=4 if v in bases else 3
        s.pave(*f.at(-32,lo,base),*f.at(143,hi,5),'bike_rubber',sides={5:'fr_grass'})
        for u in (0,111):_post(f,u)
        f.rail((3,0,103),(108,0,103),1.5,'fr_grip',8)
        for a,b in ((3,9),(102,108)):
            f.rail((a,0,103),(b,0,103),2.35,'fr_grip',8)
        if i%3!=1 or abs(v-y)<=625:
            _pad(f,(0,-11,6,-2,18)[i%5])
        if abs(v-y)==300:
            s.pools.append((*f.at(62,23 if v<y else -23,102),(53,67,65),276))


def install(s):
    if s.chapter!=15 or any(o.group=='field_rooms' for o in s.boxes):
        return
    old=s.group,s.tier
    s.group,s.tier='field_rooms',0
    try:
        f=_Local(s,*sector_xy(s,0,919))
        _podium(f)
        _scales(f)
        _reach(f)
        _breath(f)
        _waiting(f)
        _exercise(s)
    finally:
        s.group,s.tier=old

