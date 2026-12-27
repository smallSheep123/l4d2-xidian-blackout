"""Small, walk-up elevations for the east entrance garden and southern campus.

The two facing wings and the openings in the network building follow the
university's public 3-D map (https://gis.xidian.edu.cn/#/home?campus=21047).
Facade references:
  https://xyzh.xidian.edu.cn/xyzh/xyzj.htm
  https://news.xidian.edu.cn/info/1397/40168.htm
  https://jjc.xidian.edu.cn/__local/6/60/B0/FC65AA072725312A1FC4AF702BB_FF42A3C5_4B7F6.jpg
  https://news.xidian.edu.cn/__local/6/16/09/AF6DE714BEAD64E395A507214F8_81C1CFB2_3FCC2.jpeg

The smaller entrance plates, blade spacing, brackets and light
fittings here are inferred. The swimmer pictogram is drawn for this map.
"""
from math import cos, sin, pi

from .fixtures import rod


def paints():
    from furniture import Face
    from .campus_identity import _wear

    # Warm brushed metal in the entrance garden, cold vitreous enamel
    # on the service entrance to the pool. No directions or room numbers.
    f = Face(1512, 208, '#64503f')
    f.panel((0, 0, 1511, 207), '#655241', 4)
    for j in range(7, 204, 3):
        f.line((10, j, 1502, j), (224, 208, 171, f.rng.randint(3, 22)))
    f.line((721, 40, 721, 167), '#ab9d84', 4)
    for x, text in ((368, '办公楼Ⅱ区'), (1100, '校友之家')):
        for dy, col in ((6, '#3a2b1c'), (0, '#d6c6a2'), (-2, '#ebdfbc')):
            f.label(x, 100 + dy, text, 119, col, 'print')
    f.screws((23, 22, 1488, 185))
    _wear(f, 847)
    yield 'lm_office', f.result((1024, 128), 7)

    f = Face(1200, 220, '#2d494f')
    f.panel((0, 0, 1199, 219), '#2f5158', 5)
    for j, c in enumerate('终南游泳馆'):
        for dy, color in ((4, '#1b2f35'), (0, '#d4dcd1')):
            f.label(186+j*207, 104+dy, c, 137, color)
    f.screws((22, 21, 1176, 198))
    _wear(f, 239)
    yield 'lm_pool', f.result((512, 128), 6)

    f = Face(350, 350, '#234851')
    f.panel((0, 0, 349, 349), '#30505b', 6)
    ink = '#d3ded7'
    f.oval((208, 98, 267, 157), ink)
    f.poly([(70,175),(149,143),(89,92),(152,54),(171,69),(124,96),
            (222,174),(202,183),(178,171),(147,186),(114,172),(87,185)], ink)
    for y in (210, 252):
        f.line([(x, y+round(sin((x-37)*pi/34)*7)) for x in range(39,312)], ink, 13)
    f.screws((20, 21, 328, 330))
    _wear(f, 931)
    yield 'lm_swimmer', f.result((256, 256), 6)


class _Front:
    """Horizontal origin is a fixed point on the campus, never a task or a door."""
    def __init__(self, s, origin):
        self.s = s
        self.x, self.y = (a-b for a,b in zip(origin, s.campus_origin))

    def pt(self, x, y, z):
        return x+self.x, y+self.y, z

    def bounds(self, x, y, z, X, Y, Z):
        return (*self.pt(x,y,z), *self.pt(X,Y,Z))

    def box(self, x,y,z, X,Y,Z, key='iron', plates=None):
        o = self.s.box(*self.bounds(x,y,z,X,Y,Z), key,
                       sides=plates, mode='fit' if plates else 'tile')
        o.visual_only = o.full = True
        return o

    def tie(self, a,b, w, m='wr_zinc'):
        rod(self.s, self.pt(*a), self.pt(*b), w, m)

    def lamp(self, x,y,z, radius, rgb=(79,68,49)):
        self.s.pools.append((*self.pt(x,y,z),rgb,radius))

    def move_panel(self, mat, old, new, edge):
        for o in self.s.boxes:
            if o.b == self.bounds(*old) and 'xdu/'+mat in o.mats and getattr(o,'visual_only',False):
                o.b = self.bounds(*new)
                o.mats = [k if k == 'xdu/'+mat else 'xdu/'+edge for k in o.mats]
                o.full = True
                return
        raise ValueError(('missing facade', mat, self.bounds(*old)))


def _garden(s):
    f = _Front(s,(41568,26672))
    b = f.box
    # The G wing's old title was completely hidden behind the colonnade
    # until after leaving the gallery. Hang the same enamel plate ahead of
    # the perforated soffit. The opening-hours plate stays on the inner wall.
    f.move_panel('east_history', (-528,2725,148,-520,3005,183),
                 (-219,3371,154,-211,3651,189),'wc_metal')
    for y in (3384,3511,3638):
        b(-225,y-6,179,-219,y+6,189)
    b(-226,3365,191,-205,3657,196,'wr_zinc')
    b(-222,3367,189,-207,3655,191,'nic_bronze')
    b(-221,3368,151,-208,3654,154,'nic_bronze')
    for y in (3403,3619):
        b(-220,y-14,146,-211,y+14,151)
        b(-218,y-11,144,-213,y+11,146,'tube')
    f.lamp(-160,3509,174,288,(94,74,54))

    # Close the returns of the stone soffit against the five columns.
    # Match the existing window fins, changing rhythm between the two wings.
    for y in (2704,3026,3348,3670,3992):
        b(-528,y-12,163,-347,y+12,188,'so_pier')
        b(-347,y-23,150,-297,y+23,161,'wc_sill')
        b(-341,y-19,145,-299,y+19,150,'wr_zinc')
        b(-301,y-8,164,-288,y+8,184,'so_pier')
    for z in (313,456,597,738,879,1021):
        b(-264,2651,z,-249,4052,z+7,'wr_zinc')
        b(-252,2651,z+7,-245,4052,z+10,'nic_ceramic')
    # The long overhang at office II has a projecting return over its north
    # passage. Keep its narrow lanes clear even when the porch is crowded.
    for z in (304,449,592,735,878,1016):
        b(-312,-124,z,-301,1411,z+9,'nic_ceramic')
        b(-956,1430,z,-337,1441,z+9,'wr_zinc')
    for j in range(1,10):
        x = -960+round(624*j/10)
        b(x-5,1410,190,x+5,1430,1026,'so_fold' if j%3 else 'nic_bronze')
    b(-777,1410,166,-374,1509,175,'so_blueglass')
    b(-777,1509,158,-374,1518,177,'wc_metal')
    for x in (-771,-673,-576,-479,-380):
        b(x-6,1410,160,x+6,1509,166,'wr_zinc')
        b(x-5,1410,175,x+5,1509,179,'silver')
    for x in (-754,-398):
        b(x-9,1430 if x==-398 else 1410,227,x+9,1438,245,'wc_metal')
        f.tie((x,1435,236),(x,1499,176),4)
    b(-718,1518,151,-434,1526,187,'wr_zinc',{3:'lm_office'})
    b(-723,1517,187,-429,1531,191,'nic_bronze')
    b(-719,1518,148,-433,1528,151,'nic_bronze')
    for x in (-720,-432):
        b(x-29,1447,161,x+29,1467,166)
        b(x-25,1449,159,x+25,1465,161,'tube')
        f.lamp(x,1501,121,254)
    f.lamp(-576,1577,176,235)


def _pool(s):
    f = _Front(s,(41776,16368))
    b = f.box

    # The large mounted name remains on the WEST elevation. The small
    # northern entrance is approached side-on from the museum. A hanging
    # two-sided enamel blade can be seen before reaching its lintel.
    for sign,wall in ((1,-2352),(-1,-4896)):
        def part(x,d,z,X,D,Z,m='iron',plates=None):
            a,c = sorted((wall+sign*d,wall+sign*D))
            b(x,a,z,X,c,Z,m,plates)
        part(838,76,131,1242,82,146,'wr_zinc')
        part(837,82,140,1243,86,145,'silver')
        for x in (845,974,1106,1235):
            part(x-5,10,142,x+5,76,146,'silver')
            part(x-5,12,132,x+5,74,134,'iron')
        for x in (874,1206):
            part(x-5,18,160,x+5,30,165,'wr_zinc')
            f.tie((x,wall+sign*26,162),(x,wall+sign*70,141),2.8,'silver')
        # Ground-level curtain wall on either side of the doors. The first
        # upright is part of the existing jamb. Almost flush below eye level.
        # The south precinct has its own exit-gate post and flashing at
        # x1242..1263. Keep the glass transoms off the return of that post.
        east = (1243,1858) if sign==1 else (1270,1668)
        for a,A in ((518,837),east):
            for j in range(a,A,66):
                part(j,0,18,j+4,5,162,'wr_zinc')
            part(a,5,98,A,9,104,'iron')
            part(a,5,148,A,10,152,'silver')
            part(a,5,26,A,8,29,'wc_metal')
        # Pier caps stand proud of the strip windows. North has an
        # independent stair-glass return above the eastern door jamb.
        for o in s.boxes[:]:
            l,q,z,r,v,h = o.b
            l,r = l-f.x,r-f.x
            if not (o.group=='swim' and h==620 and 182<z<230
                    and 334<l<1940 and 'xdu/so_fold' in o.mats):
                continue
            if (v if sign==1 else q)-f.y != wall+sign*42:
                continue
            part(l,42,z,l+8,49,619,'so_pier')
            part(l+8,42,z,r,48,z+6,'nic_ceramic')
        if sign==1:
            part(943,86,122,1137,93,156,'wc_metal',{3:'lm_pool'})
            part(940,86,156,1140,97,159,'silver')
            part(942,86,119,1138,94,122,'iron')
            part(1236,15,87,1242,57,129,'wc_metal',{0:'lm_swimmer',1:'lm_swimmer'})
            for d in (21,51):
                part(1236,d-3,129,1241,d+3,132,'wr_zinc')
            f.lamp(1171,-2198,115,222,(63,81,84))
        else:
            f.lamp(965,-5030,108,192,(53,71,73))


def _east_screen(f):
    """Twelve-storey B wing. Recessed dark stair strips break up the bays."""
    b = f.box
    # Existing 14 HU stone floor lines run along the entire front. Extend
    # their outer lips in short runs, stopping at the two cuts in the block.
    # The taller opening starts on the roof of a two-storey glazed podium.
    for lo,hi,n in ((3424,4096,12),(4960,5260,4),(5920,6784,12),(6784,7024,4)):
        for k in range(n):
            y = lo+round((hi-lo)*(k+.12)/n)
            # Do not cover the suspension points or the existing blue stair slot.
            z = 379 if lo==5920 else 206
            h = 706 if 5711<y<6137 else 1532
            # Clip the folded returns to the outer edge of the masonry
            # bands. They stand off the glass, as in the northern view.
            b(-2658,y-4,z,-2648,y+5,h,'nic_bronze')
            if k%3==0:
                b(-2648,y-4,z,-2645,y+5,h,'so_pier')
    for y in range(5297,5900,98):
        b(-2658,y-4,206,-2645,y+5,706 if y>=5711 else 1532,'nic_bronze')
    for lo,hi in ((3424,4096),(4960,5916),(5920,7024)):
        for j in range(1,8):
            h = 206+168*j
            # Clear the metal edging of the vertical stair window.
            back = -2642 if h>=710 and lo in (4960,5920) else -2645
            b(back,lo,h-6,-2634,hi,h+6,'nic_bronze')
            if back == -2642:
                a,u = (lo,5704) if lo==4960 else (6136,hi)
                b(-2645,a,h-4,back,u,h+5,'wc_metal')
            b(-2634,lo,h+1,-2631,hi,h+7,'so_fold')
            # Shallow projecting sun shelves. The third one is also the
            # coping on the blue-grey horizontal slot in the upper glazing.
            if j<=4:
                for y in range(lo+20,hi-5,155):
                    if not (3951<=y<=4093 or 4963<=y<=5114 or 6787<=y<=6978):
                        b(back,y-3,h-16,-2637,y+3,h-6,'wr_zinc')
    # Outer skin of the service stairs: closely spaced, folded metal vanes,
    # not lines painted over the whole window. Leave the central bays open.
    for l,r in ((3951,4093),(4963,5114),(6787,6978)):
        for j in range(7):
            z = 206+168*j
            b(-2645,l,z+6,-2641,r,z+162,'nic_screen')
            for y in (l,r-5):
                b(-2641,y,z+6,-2637,y+5,z+162,'wr_zinc')
        for j in range(4):
            z = 206+168*j
            for i in range(7):
                v=z+17+i*20
                b(-2641,l+5,v,-2635,r-5,v+4,'nic_ceramic')
    # This is the low podium of the first arch, not a second entrance.
    # Break its otherwise uninterrupted blue strip with toe rails and
    # glazing bars right behind the existing timber bench screens.
    for y in range(4111,4952,66):
        b(-2672,y,12,-2666,y+5,348,'wc_metal')
    for z in (33,114,194,282,344):
        b(-2666,4102,z,-2661,4951,z+5,'wr_zinc')


def _wing_letter(f):
    # B is the wing name on the existing door plate. Most of the approach
    # is parallel to the east facade, with that plate almost edge-on.
    # Cast metal on the street-facing end of the first canopy rib.
    b = f.box
    b(-2625,5977,129,-2573,5984,179,'iron')
    for x in (-2618,-2580):
        b(x-3,5978,179,x+3,5988,183,'wr_zinc')
    b(-2626,5975,179,-2572,5978,182,'wr_zinc')
    b(-2610,5973,138,-2606,5977,170,'so_pier')
    for z,h in ((138,141),(151,157),(167,170)):
        b(-2606,5973,z,-2597,5977,h,'so_pier')
    # Two open half rings meet the three straight bars. The back is
    # seated directly on the dark plate. Keep the two counters open.
    for z in (146,162):
        def point(j,r,y):
            a = (j/6-.5)*pi
            return f.pt(round(-2597+r*cos(a),3), y, round(z+r*sin(a),3))
        for j in range(6):
            def quad(*corners):
                f.s.facet([point(*p) for p in corners], 'so_pier')
            quad((j,5,5973),(j+1,5,5973),(j+1,8,5973),(j,8,5973))
            quad((j,8,5973),(j+1,8,5973),(j+1,8,5977),(j,8,5977))
            quad((j,5,5977),(j+1,5,5977),(j+1,5,5973),(j,5,5973))


def _portal(f):
    """A cantilevered glass canopy; its ribs land on the deep through-span."""
    b = f.box
    # The old B lettering floated in front of the window texture. Its
    # new backing touches the drip edge and is readable from the south.
    f.move_panel('nic_east',(-2664,6160,219,-2663,6544,288),
                 (-2544,6205,168,-2535,6499,219),'wc_metal')
    b(-2672,5982,193,-2552,6722,202,'so_blueglass')
    b(-2552,5978,185,-2544,6726,206,'wr_zinc')
    b(-2552,5976,206,-2544,6728,209,'silver')
    b(-2548,6200,219,-2529,6504,223,'nic_bronze')
    b(-2544,6202,164,-2533,6502,168,'nic_bronze')
    for y in (5988,6080,6172,6264,6352,6440,6532,6624,6716):
        b(-2672,y-6,183,-2552,y+6,193,'wc_metal')
        b(-2671,y-5,202,-2552,y+5,208,'wr_zinc')
    for y in (6006,6159,6545,6698):
        b(-2671,y-9,279,-2656,y+9,303,'iron')
        f.tie((-2658,y,290),(-2559,y,201),5.7,'silver')
        b(-2568,y-6,202,-2553,y+6,212,'wc_metal')
    for y in (6126,6578):
        b(-2636,y-31,187,-2620,y+31,193)
        b(-2634,y-28,184,-2622,y+28,187,'tube')
        f.lamp(-2597,y,141,350,(72,82,82))
    f.lamp(-2441,6339,181,312,(74,67,48))
    # Return under the inner door canopy. The blue B plaque has a top
    # and bottom lip, and no longer looks like an unsupported sheet.
    f.move_panel('nic_east',(-3822,6186,135,-3821,6518,180),
                 (-3822,6186,135,-3814,6518,180),'wc_metal')
    b(-3825,6182,180,-3809,6522,184,'wr_zinc')
    b(-3822,6183,131,-3811,6521,135,'wr_zinc')
    _wing_letter(f)


def _cross_span(f):
    b = f.box
    # On the south return, the player walks *between* glass returns with
    # the cut through the upper storeys over their head. Set back louvers
    # on either side of this through-court, stay inside the post line.
    for side,X in ((1,-5936),(-1,-4880)):
        def panel(a,y,z,A,Y,Z,m):
            l,r = sorted((X+side*a,X+side*A))
            b(l,y,z,r,Y,Z,m)
        for k in range(12):
            y=3432+84*k
            if side<0 or y<4220:
                panel(0,y,14,5,y+5,206,'wr_zinc')
            panel(11,y,206,18,y+9,1174,'nic_bronze')
        for z in (24,105,165):
            panel(5,3424,z,10,4432 if side<0 else 4220,z+6,'iron')
        panel(1,3424,206,11,4432,214,'wc_metal')
        panel(1,3424,1166,11,4432,1174,'wc_metal')
        for j in range(6):
            z=206+j*168
            panel(18,3424,z,28,4432,z+11,'nic_bronze')
            panel(28,3424,z+6,31,4432,z+13,'so_fold')
        for y in (3426,4301):
            for j in range(4):
                z=206+168*j
                panel(18,y,z+11,22,y+127,z+168,'nic_screen')
            for z in range(230,365,17):
                panel(22,y,z,32,y+127,z+5,'nic_ceramic')
        for y in (3610,4115):
            panel(5,y-19,129,11,y+19,162,'wc_metal')
            panel(11,y-15,133,14,y+15,157,'tube')
            f.lamp(X+112*side,y,137,340,(55,66,72))
    # High span. The diamond bracing is visible at the far side of
    # the courtyard, not dropped to street level as a false check gate.
    for y in (3471,3928,4357):
        b(-5830,y-10,1436,-4986,y+10,1449,'nic_bronze')
        b(-5830,y-10,1504,-4986,y+10,1516,'so_pier')
        for k in range(10):
            l=-5828+84*k
            f.tie((l,y,1442 if k%2==0 else 1510),
                  (l+84,y,1510 if k%2==0 else 1442),9,'nic_ceramic')
    for x in (-5843,-4986):
        b(x,3460,1436,x+13,4368,1516,'nic_bronze')


def _network(s):
    f = _Front(s,(37712,14192))
    _east_screen(f)
    _portal(f)
    _cross_span(f)


def install(s):
    if s.chapter not in (1,2,3) or hasattr(s,'south_landmarks'):
        return
    old = s.group, s.tier
    s.group, s.tier = 'south_landmarks', 0
    try:
        start = len(s.boxes), len(s.surfaces)
        (_garden, _pool, _network)[s.chapter-1](s)
        s.south_landmarks = (len(s.boxes)-start[0],len(s.surfaces)-start[1])
    finally:
        s.group, s.tier = old
