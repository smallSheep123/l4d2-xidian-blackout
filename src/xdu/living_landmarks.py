"""Entrance details in the sightlines of the five residential chapters.

Use the existing openings, canopies, wing offsets and host walls. The small
enamel plates and hardware are an interpretation, not copies of campus signs.
"""
from random import Random

from .fixtures import rod
from .living import Front


def paints():
    from furniture import Face
    from .campus_identity import _wear

    # Local door numbers, with rubbed paint around the pressed rim and bolts.
    for number, court, enamel in ((14, '丁香', '#385347'), (23, '竹园', '#2f4950'),
                                   (2, '竹园', '#3b5359'), (18, '海棠', '#684136')):
        f = Face(400, 480, '#454540')
        f.panel((3, 3, 396, 476), '#938e78', 5)
        f.panel((11, 11, 388, 468), enamel, 5)
        f.d.rounded_rectangle((22, 23, 377, 456), 18, outline='#c6c1a7', width=3)
        for x, c in zip((140, 260), court):
            f.label(x, 96, c, 84, '#d7cdb4', 'print')
        f.line((63, 158, 337, 158), '#acaa95', 3)
        for u, v, ink in ((3, 6, '#292d29'), (-2, -2, '#eee5cb'), (0, 0, '#d1c7ad')):
            f.label(200 + u, 300 + v, str(number), 242, ink, 'mono')
        f.screws((39, 41, 361, 438))
        _wear(f, 906 + number, True)
        yield 'lm_court' + str(number), f.result((256, 256), 10)

    # Grease, worn safety stripes and remnants of tape. These go on the
    # fixed panels to either side of an open doorway, never across the lane.
    for i, band in enumerate(('#607b72', '#926651', '#526873')):
        rng = Random(972 + i)
        f = Face(436, 586, '#3c4444')
        f.fade((0, 0, 435, 585), '#202b2f', '#515959')
        for x, w in ((13, 21), (45, 57), (135, 14), (298, 103)):
            f.poly(((x, 0), (x+w, 0), (x+w-112, 586), (x-112, 586)),
                   (173, 183, 175, 21))
        for _ in range(650):
            x, y = rng.randrange(436), rng.randrange(586)
            f.line((x, y, x-1, y+rng.randrange(6, 116)), (22, 26, 28, rng.randrange(5, 38)), 2)
        f.box((0, 269, 435, 294), band)
        for y in (264, 300):
            f.line((0, y, 435, y), '#989886', 4)
        for _ in range(190):
            x, y = rng.randrange(436), rng.randrange(261, 303)
            f.line((x, y, x+rng.randrange(2, 14), y+1), (34, 42, 43, 75), 2)
        for x, y in ((66+47*i, 65), (191+47*i, 71), (80+47*i, 218)):
            f.poly(((x, y), (x+29, y-10), (x+33, y), (x+4, y+9)), (184, 173, 137, 127))
        f.panel((0, 0, 435, 7), '#1f2726')
        f.line((2, 0, 2, 586, 433, 586, 433, 0), '#1d2425', 6)
        yield 'lm_frost' + str(i), f.result((256, 512), 9)


class _Porch(Front):
    """U points right looking in. The V=0 plane is the outer masonry."""

    def trim(self, l, v, z, r, t, h, mat='iron', face=None):
        o = self.box(l, v, z, r, t, h, mat, face, decor=True)
        o.full = True
        return o

    def bar(self, a, b, radius=2, m='iron', segments=4):
        rod(self.s, (*self.pt(*a[:2]), a[2]), (*self.pt(*b[:2]), b[2]), radius, m, segments)

    def number(self, u, v, z, number, half=25):
        # The deep zinc wrap and two small brackets land on real masonry.
        h = round(half*2.4)
        a = half-7
        for k in (-a, a):
            self.trim(u+k-2, v-5, z+5, u+k+2, v, z+h-4, 'wc_metal')
        self.trim(u-half-1, v-10, z-1, u+half+1, v-5, z+h+1, 'wr_zinc')
        self.trim(u-half, v-12, z, u+half, v-10, z+h, 'iron', 'lm_court'+str(number))
        self.trim(u-half-3, v-16, z+h+1, u+half+3, v-3, z+h+3, 'silver')

    def leaf(self, start, width, variant, metal='silver'):
        # A pair of doors already pushed back against solid sidelights. The
        # handles and kick panels stay within the depth of the stone reveal.
        for d in (-1, 1):
            l, r = sorted((d*start, d*(start+width)))
            self.trim(l, -6, 9, r, 0, 121, metal)
            self.trim(l+4, -7, 26, r-4, -6, 116, 'iron', 'lm_frost'+str(variant))
            self.trim(l+1, -8, 10, r-1, -6, 24, 'wr_zinc')
            a = d*(start+width-9)
            for z in (43, 73):
                self.trim(a-2, -13, z, a+2, -7, z+3, metal)
            self.trim(a-1, -16, 42, a+2, -13, 77, metal)
            for z in (23, 96):
                hinge = d*(start+2)
                self.trim(hinge-2, -9, z, hinge+2, -6, z+10, 'iron')

    def catches(self, d):
        # The canteens already have a folded leaf at 140..195 and a pull
        # near the inside edge. Add only the outside stile and two stops.
        l, r = sorted((140*d, 195*d))
        self.trim(l, -13, 8, r, -11, 17, 'wr_zinc')
        self.trim(l, -13, 125, r, -11, 131, 'wc_metal')
        k = d*193
        self.trim(k-2, -14, 17, k+2, -11, 125, 'silver')
        for h in (25, 104):
            self.trim(k-3, -17, h, k+3, -14, h+8, 'iron')


def _lilac(s):
    x, y = s.cores['dx'][:2]
    # Entering from the south-west, the thin dorm fascia is nearly edge-on.
    # Wrap the number around the west end of the brick porch.
    f = _Porch(s, x, y-2016)
    g = _Porch(s, *f.pt(-193, -74), 0)
    g.number(0, 0, 107, 14)
    for i in (-175, 175):
        f.trim(i-11, -118, 101, i+11, -95, 108, 'stone')
        f.trim(i-13, -120, 118, i+13, -92, 126, 'stone')
        f.bar((i, -98, 101), (i, -43, 125), 3, 'wr_zinc')
        f.trim(i-6, -120, 28, i+6, -116, 95, 'wc_metal')
    # A battered case hangs to the right of the doors, beyond the window.
    f.trim(307, -16, 34, 434, -1, 115, 'iron')
    f.trim(310, -17, 38, 431, -16, 112, 'wood', 'lv_notice')
    f.trim(302, -22, 115, 439, -1, 119, 'wr_zinc')
    f.trim(306, -19, 33, 435, -1, 37, 'wr_zinc')
    f.trim(366, -21, 37, 370, -17, 115, 'wc_metal')
    f.trim(371, -23, 70, 375, -17, 76, 'iron')
    # The east glass gallery has a broad awning inside two tall square piers.
    x, y = s.cores['dxc'][:2]
    f = _Porch(s, x+1272, y, 1)
    for side, end in ((-1, 290), (1, 275)):
        f.catches(side)
        l, r = sorted((side*204, side*end))
        f.trim(l, -10, 28, r, 0, 32, 'wr_zinc')
        f.trim(l, -6, 32, r, 0, 124, 'iron', 'lm_frost0')
        f.trim(l, -12, 124, r, 0, 130, 'silver')
        f.trim(l, -12, 52, r, -6, 55, 'wc_metal')
    for u in (-292, -150, 150, 248):
        f.trim(u-3, -166, 137, u+3, -121, 145, 'wr_zinc')
    f.trim(-338, -181, 143, 280, -176, 169, 'wc_metal')
    f.trim(-340, -184, 167, 282, -176, 171, 'silver')
    for i in range(7):
        f.trim(-330+87*i, -183, 143, -326+87*i, -181, 167, 'wr_zinc')
    # Individual transom frames in the existing tall glass screen.
    for u in (-260, -130, 0, 130, 219):
        f.trim(u-3, -62, 204, u+3, -56, 359, 'silver')
    f.trim(-297, -65, 240, 249, -62, 245, 'silver')


def _tower(s):
    # The two wings of No.23 are offset eight survey units from one another.
    # One entrance faces the incoming west approach, the other the clinic.
    x, y = s.campus_origin
    f = _Porch(s, 919*48-x, 846*48-y)
    _Porch(s, *f.pt(-238, -97), 0).number(0, 0, 97, 23, 30)
    for i in (-220, 220):
        f.trim(i-20, -170, 115, i+20, -131, 126, 'wc_metal')
        f.trim(i-16, -168, 28, i+16, -165, 115, 'wr_zinc')
        f.trim(i-14, -169, 36, i+14, -168, 105, 'lv_limestone')
        for z in (51, 86):
            f.trim(i-16, -171, z, i+16, -169, z+2, 'iron')
        f.bar((i, -137, 85), (i, -49, 125), 4, 'silver')
    for u in (-174, -106, -48, 47, 105, 173):
        f.trim(u-2, -171, 121, u+2, -5, 126, 'wc_metal')
    f.trim(-122, -188, 150, 122, -173, 154, 'wr_zinc')
    f.trim(-170, -33, 163, 170, 0, 174, 'lv_limestone')
    for u in (-96, -48, 0, 48, 96):
        f.trim(u-2, -9, 174, u+2, -1, 283, 'silver')
    f.trim(-149, -12, 243, 149, -9, 247, 'silver')
    # Fixed sidelight panels at the two inner, courtyard-facing doors.
    for X, Y, side in ((919, 861, 3), (927, 889, 2)):
        g = _Porch(s, X*48-x, Y*48-y, side)
        for d in (-1, 1):
            u = d*161
            g.trim(u-2, -10, 15, u+2, -8, 114, 'silver')
            for z in (32, 91):
                g.trim(u-3, -14, z, u+3, -10, z+10, 'wc_metal')
            l, r = sorted((d*88, d*158))
            g.trim(l, -10, 108, r, -8, 114, 'wr_zinc')
            g.trim(l, -10, 36, r, -8, 39, 'wr_zinc')
        g.trim(-85, -11, 121, 85, 1, 126, 'wc_metal')
        g.trim(-12, -15, 118, 12, -11, 125, 'black')
    f.glow(-238, -170, 110, 181, (69, 76, 76))


def _bamboo(s):
    x, y = s.cores['zy'][:2]
    # The player crosses the central wing east to west under the stairs.
    for d in (-1, 1):
        f = _Porch(s, x+740*d, y, int(d>0))
        if d>0:
            f.number(141, -10, 53, 2)
        for u in (-127, 127):
            f.trim(u-2, -17, 25, u+2, -10, 113, 'wc_metal')
            f.trim(u-3, -19, 5, u+3, -10, 25, 'stone')
            f.bar((u, -16, 94), (.64*u, -76, 114), 2.6, 'iron')
        for v in (-88, -66, -44, -22):
            f.trim(-87, v, 119, 87, v+3, 122, 'wr_zinc')
        f.trim(-89, -101, 111, 89, -97, 122, 'iron')
    x, y = s.cores['zcant'][:2]
    f = _Porch(s, x+1944, y, 1)
    # Overlapping sheet-metal shoes on the two real full-height round piers.
    for d in (-1, 1):
        f.catches(d)
        u = d*408
        for a, b, radius, m in ((1, 7, 44, 'stone'), (7, 27, 42, 'wr_zinc'),
                                 (27, 30, 43, 'silver')):
            f.bar((u, -98, a), (u, -98, b), radius, m, 18)
        for z in (34, 110):
            l, r = sorted((220*d, 348*d))
            f.trim(l, -9, z, r, 0, z+5, 'silver')
        for u in (222*d, 285*d, 347*d):
            f.trim(u-2, -8, 39, u+2, 0, 110, 'wc_metal')
        for u in (253*d, 316*d):
            f.trim(u-28, -3, 39, u+28, 0, 110, 'iron', 'lm_frost2')
        f.trim(l, -12, 29, r, 0, 34, 'wc_sill')
    # The fascia is elevated; the real handrail and ribbed soffit read below.
    for u in (-336, -241, -125, 125, 241, 336):
        f.trim(u-3, -168, 138, u+3, -122, 148, 'wr_zinc')
    f.trim(-346, -168, 138, 346, -164, 143, 'wc_metal')


def _markets(s):
    x, y = s.cores['dc'][:2]
    oy = s.campus_origin[1]
    f = _Porch(s, x, 855*48-oy)
    # East building: roller channels and exposed steel ties in the deep
    # south porch. The existing name is on the forward edge of this porch.
    for d in (-1, 1):
        u = d*192
        f.trim(u-6, -12, 6, u+6, 0, 129, 'wr_zinc')
        f.trim(u-2, -14, 9, u+2, -12, 129, 'iron')
        f.trim(u-7, -15, 5, u+7, 0, 21, 'stone')
        f.trim(u-4, -130, 121, u+4, 0, 130, 'iron')
        f.bar((u, -11, 91), (u, -84, 125), 3, 'wr_zinc')
        f.trim(u-5, -23, 77, u+5, -13, 88, 'wc_metal')
        if d<0:
            for u in (-260, -337, -412):
                f.trim(u-3, -8, 24, u+3, 0, 125, 'wc_metal')
    for i in range(3):
        f.trim(-186, -10, 118+4*i, 186, -5, 121+4*i, 'wr_zinc')
    f.trim(-186, -12, 114, 186, -5, 118, 'iron')
    for a,b in ((-423,-198),(198,217)):
        f.trim(a, -9, 24, b, 0, 29, 'stone')
        f.trim(a, -7, 124, b, 0, 130, 'wr_zinc')
    # West building: connect the covered shopfront at the foot of the
    # recessed upper court to the outside gallery. Avoid masking the shop
    # light box beneath with the larger building name.
    x, y = s.cores['zc'][:2]
    f = _Porch(s, x+648, (y+1596+974*48-oy)//2, 1)
    f.trim(-287, -115, 185, 287, -32, 195, 'lv_limestone')
    f.trim(-288, -119, 183, 288, -115, 196, 'silver')
    f.trim(-144, -125, 184, 144, -118, 240, 'wr_zinc', 'name_zc')
    f.trim(-148, -129, 240, 148, -114, 244, 'silver')
    for u in (-239, -174, 199, 282):
        f.bar((u, -116, 189), (u, -21, 273), 3, 'wc_metal')
        f.trim(u-5, -23, 257, u+5, 0, 281, 'wc_metal')
        f.trim(u-3, -113, 179, u+3, -34, 185, 'wr_zinc')
    for u in (-106,106):
        f.bar((u, -118, 234), (u, -59, 194), 2, 'iron')
    f.leaf(87, 78, 1, 'wc_metal')
    for u in (-252,-173,173,252):
        f.trim(u-2, -6, 7, u+2, 0, 126, 'silver')
    for a,b in ((-300,-167),(167,300)):
        f.trim(a, -12, 8, b, 0, 23, 'stone')
    f.glow(0, -99, 148, 211, (88, 87, 79))


def _haitang(s):
    x, y = s.cores['ht'][:2]
    # Blank outer face at the east end of the south wing. The moving car,
    # landing controls and inner doors are on the opposite face of the shaft.
    f = _Porch(s, x+974, y+318, 1)
    f.number(53, -9, 76, 18, 31)
    for z in (153, 309, 465):
        f.trim(-103, -17, z, 103, -9, z+5, 'lv_limestone')
    for u in (-33, 30):
        f.trim(u-2, -13, 158, u+2, -9, 309, 'wc_metal')
        f.trim(u-2, -13, 314, u+2, -9, 465, 'wc_metal')
    f.glow(27, -54, 113, 190, (76, 64, 55))
    # This approach sees the south transom, not the tall east sign.
    x, y = s.cores['hc'][:2]
    f = _Porch(s, x, y-1752)
    f.trim(-132, -128, 131, 132, -120, 181, 'wr_oak', 'name_hc')
    f.trim(-136, -131, 181, 136, -115, 184, 'wr_zinc')
    for u in (-106,106):
        f.bar((u, -121, 173), (u, -62, 152), 2, 'iron')
    for d in (-1, 1):
        f.catches(d)
        lo, hi = sorted((d*202, d*343))
        f.trim(lo, -14, 28, hi, 0, 32, 'wc_sill')
        for a in (lo+6, lo+74):
            f.trim(a, -8, 32, a+61, 0, 116, 'lv_clay', 'lm_frost1')
        for u in (lo+3, (lo+hi)//2, hi-3):
            f.trim(u-3, -12, 32, u+3, 0, 116, 'lv_clay')
        f.trim(lo, -15, 51, hi, -12, 55, 'silver')
        f.trim(lo, -11, 116, hi, 0, 122, 'lv_clay')
        f.trim(lo, -12, 122, hi, 0, 126, 'stone')
    f.glow(0, -185, 132, 172, (88, 70, 51))


def _street(s, x, y, side=2):
    dx, dy = s.campus_origin
    return _Porch(s, round(x*48)-dx, round(y*48)-dy, side)


def _tower_slabs(s):
    # Zhu 23, seen from the south. The project rendering shows pale, nearly
    # continuous horizontal lips outside much darker balcony recesses. Respect
    # the offset of the upper block and the real break above each lobby.
    for u, v, west, east in ((919, 846, 8, 8), (927, 889, 12, 8)):
        f = _street(s, u, v)
        for l,r,count in ((round(48*(884.5-u)), -180, west),
                          (180, round(48*(953.5-u)), east)):
            # Clip the courtyard elevation to the exposed faces of the
            # two bars. Its west end is occupied by the perpendicular arm.
            split = [l+round((r-l)*i/count) for i in range(count+1)]
            if v==889 and l<0:
                l = round(48*(900.5-u))
            for a in split:
                if a<=l or a>=r:
                    continue
                f.trim(a-10, -37, 143, a+10, -1, 1715, 'lv_limestone')
                # Two ground-floor casements now form a service door in
                # the north tower. The balcony fin continues above only.
                door=any(r.get('host')=='lv_23' and r.get('recessed')
                         and abs(u*48+a-s.campus_origin[0]-r['entry'][0])<92
                         and abs(v*48-s.campus_origin[1]-r['entry'][1])<16
                         for r in getattr(s,'rescues',()))
                if l+145<a<r-145 and not door:
                    f.trim(a-4, -15, 26, a+4, -1, 143, 'stone')
            # The recess deepens towards the projecting, all-white returns.
            for storey in range(1, 12):
                h = 156*storey
                f.trim(l, -52, h-8, r, -20, h+12, 'plaster')
                if storey<=5:
                    f.trim(l+3, -49, h-13, r-3, 0, h-8, 'wc_return')
            for a,b in zip(split,split[1:]):
                if a<l or (v==846 and (a<l+145 or b>r-146)):
                    continue
                for j in (1, 2, 3):
                    # Dark cap rail, uprights and a true sill. The stamped
                    # glass sits behind these, so it catches a moving shadow.
                    h = 156*j
                    f.trim(a+10, -41, h+12, b-10, -1, h+18, 'stone')
                    f.trim(a+10, -37, h+62, b-10, -33, h+65, 'wc_metal')
                    if j==1:
                        c=(a+b)//2
                        f.trim(c-2, -36, h+18, c+2, -33, h+62, 'iron')
        # Vertical white corner blades at the south-west turning point.
        if v==846:
            for u in (-1640, -1526, 1526, 1640):
                f.trim(u-12, -62, 137, u+12, -12, 1754, 'plaster')
            for u in (-1583,1583):
                for i in range(4):
                    f.trim(u-45, -48, 141+i*156, u+45, -13, 152+i*156, 'stone')
    # The slot above the 23 north lobby faces the open courtyard. Return
    # a glazed stair tower here instead of another row of private balconies.
    f = _street(s, 927, 889)
    for i in range(1,7):
        h = 156*i
        f.trim(-168, -38, h+4, 168, -1, h+17, 'lv_limestone')
        f.trim(-149, -10, h+87, 149, -1, h+91, 'silver')
    for a in (-149, -75, 0, 75, 149):
        f.trim(a-2, -15, 173, a+2, -10, 1064, 'wc_metal')


def _brick_loggia(f, start, end, count, deep=3, links=None):
    # The older student blocks use pairs of glazed openings separated by
    # narrow washroom panes. Work out the bay widths from each actual wing.
    for i in range(count):
        first=(links or {}).get(i,1)
        if first>=6:
            continue
        a=start+round(i*(end-start)/count)
        r=start+round((i+1)*(end-start)/count)
        left = a+round((r-a)*(.082 if i%2==0 else .242))
        right = left+round((r-a)*.676)
        for x in (left-6,right+6):
            f.trim(x-5, -34, first*156-9, x+5, -1, 929, 'lv_clay')
        for j in range(first,6):
            h=156*j
            f.trim(left-7, -47, h-8, right+7, -12, h+21, 'lv_clay')
            if j>deep:
                continue
            f.trim(left-8, -50, h+21, right+8, -1, h+25, 'stone')
            f.trim(left-3, -37, h+60, right+3, -33, h+64, 'iron')
            if j<=2:
                for p in (1, 2, 3):
                    c=left+round((right-left)*p/4)
                    f.trim(c-1, -36, h+25, c+1, -33, h+60, 'wc_metal')


def _stair_glass(f, count=6, light=False):
    # Only over a closed end wall. Recess the window strip between deep
    # returns and keep the narrow flight landing aligned with the glass.
    for u in (-92, 92):
        f.trim(u-12, -53, 145, u+12, -8, 156*count, 'plaster' if light else 'lv_clay')
    for u in (-59,-20,20,59):
        f.trim(u-2, -28, 151, u+2, -18, 156*count-18, 'silver')
    for i in range(1,count):
        h=156*i
        f.trim(-81, -43, h-11, 81, -2, h+14, 'stone')
        for z in (h+43, h+83, h+120):
            f.trim(-80, -19, z, 80, -2, z+4, 'wc_metal')
    f.trim(-110, -57, 156*count-21, 110, -2, 156*count+7, 'stone')


def _bamboo_courts(s):
    # The east ends overlook the approach from 1. The tall glazed connector
    # crosses an open walk. The two orange masses flank its ribbon glazing.
    x,y = s.cores['zy'][:2]
    f = _Porch(s, x+403, y+972, 1)
    for d in (-1,1):
        c=411*d
        f.trim(c-52, -54, 157, c+52, -1, 940, 'lv_clay')
        f.trim(c-55, -62, 938, c+55, -1, 956, 'stone')
        for j in range(1,6):
            h=156*j
            for i in (-14,14):
                f.trim(c+i-9, -58, h+63, c+i+9, -54, h+88, 'iron')
    for p in range(-5,6):
        u=69*p
        f.trim(u-3, -23, 169, u+3, -16, 911, 'silver')
    for i in range(1,6):
        h=156*i
        f.trim(-359, -31, h+2, 359, 0, h+18, 'stone')
        f.trim(-359, -17, h+91, 359, -1, h+95, 'wc_metal')
    f.trim(-359, -27, 909, 359, 0, 930, 'stone')
    _stair_glass(_Porch(s, x+1224, y+1692, 1), light=True)
    _stair_glass(_street(s, 724, 954.75, 1))
    # Two groups of four actual balconies on the return of the south wing.
    f = _Porch(s, x, y-1440, 3)
    _brick_loggia(f, -1224, -180, 4, links={3:6})
    _brick_loggia(f, 180, 1224, 4, links={1:3})
    # At Zhuyuan dining the slight, suspended rim under the twin columns
    # and the mullions in the double height central screen read from grade.
    x,y = s.cores['zcant'][:2]
    f = _Porch(s, x+1944, y, 1)
    for u in (-319,-168,168,319):
        f.bar((u,-167,156),(u,-14,281),2,'wc_metal',6)
        f.trim(u-5,-17,272,u+5,0,291,'iron')
    for u in range(-312,313,78):
        f.trim(u-2,-12,206,u+2,-2,313,'silver')
    for h in (226,276):
        f.trim(-352,-16,h,352,-12,h+4,'silver')
    f.trim(-451,-188,147,451,-184,158,'wr_oak')


def _terraces(s):
    # The northeast stair cut of the new market is visible above the
    # convenience store. Follow the existing twelve treads up to the roof.
    x,y = s.cores['zc'][:2]
    f = _Porch(s, x-95, y+1596+411, 1)
    for sign in (-1,1):
        for k in range(3):
            c = sign*(235+k*28)
            z = 306+k*64
            v = -113-140*k
            f.trim(c-16,v-139,z,c+16,v,z+6,'stone')
            for p in (v-13,v-124):
                f.trim(c-2,p-2,z+6,c+2,p+2,z+37,'iron')
            f.trim(c-3,v-138,z+37,c+3,v,z+41,'silver')
    # The open upper bay returns to the second floor, providing the deep
    # shadow and vertical jambs on either side of the outside staircase.
    f = _Porch(s,x+648,y+1596,1)
    for u in (14,703):
        f.trim(u-11,-24,189,u+11,4,419,'lv_limestone')
        f.trim(u-12,-37,410,u+12,4,427,'stone')
    for u in range(770,1890,88):
        f.trim(u-3,-11,215,u+3,-2,349,'silver')
    for h in (222,303,347):
        f.trim(738,-15,h,1936,-11,h+4,'silver')
    # The old centre presents an asymmetric deep pier frame to the square.
    # A steel lattice follows the back plane inside that existing frame.
    f = _street(s,574,855)
    for u in (-619,-498,-377,-256,-135,-23,72,184,306,394,477,610):
        f.trim(u-4,-13,215,u+4,-2,349,'wc_metal')
    for a,b in ((-661,-12),(24,217),(280,498),(560,661)):
        f.trim(a,-16,289,b,-13,295,'silver')
        f.trim(a,-29,208,b,-1,215,'stone')
    for u in (292,487):
        f.trim(u-4,-109,196,u+4,-99,413,'wc_metal')
        for z in (202,398):
            f.trim(u-5,-101,z,u+5,-13,z+6,'iron')
    for z in (239,288,337):
        f.trim(288,-114,z,491,-109,z+5,'silver')
    _stair_glass(_street(s,440.5,845.375,1), count=8, light=True)


def _graduate(s):
    # Haitang 18's north wing overlooks the east-open court. This is the
    # permanently closed outside skin, clear of the real balcony cuts, the
    # pair of lift doors and the glazed wave on the western return.
    x,y = s.cores['ht'][:2]
    f = _Porch(s,x-1132,y+820)
    for i in range(1,8):
        z=i*156
        f.trim(42,-57,z-9,1770,-2,z+16,'lv_clay')
        f.trim(42,-60,z+16,1770,-2,z+20,'stone')
    for u in range(56,1752,339):
        f.trim(u-10,-54,135,u+10,-24,1213,'lv_clay')
    for j in (1,2):
        for u in (56,395,734,1073,1412):
            f.trim(u+10,-52,j*156+57,u+329,-48,j*156+61,'iron')
    # On 19 the two straight, eight-storey wings flank the visible lobby.
    f = _street(s,425,874)
    for a,b in ((-1160,-189),(189,1160)):
        for j in range(1,8):
            f.trim(a,-37,j*156-7,b,-12,j*156+7,'lv_limestone')
        for i in range(1,4):
            u=round(a+(b-a)*i/4)
            f.trim(u-7,-29,147,u+7,-1,1240,'lv_clay')
    # In the long street north of the teaching blocks the two six-storey
    # end elevations differ. Brick projections on 9, long ledges on 10.
    f = _street(s,165,883,3)
    for u in range(-1000,1001,400):
        f.trim(u-17,-47,149,u+17,-1,936,'lv_clay')
    f = _street(s,230,885,3)
    for j in range(1,6):
        f.trim(-1296,-49,j*156-7,1296,-10,j*156+9,'stone')


def _field_side(s):
    # From the arcade under Haitang 9, the central wing's southern face is
    # the first visible façade. It has a full-height glazed stair and two
    # brick returns. No work below the existing through-arch ceiling.
    f = _street(s,161,830)
    for d in (-1,1):
        c=175*d
        f.trim(c-12,-58,156,c+12,-10,936,'lv_clay')
        f.trim(c-16,-61,936,c+16,-17,951,'stone')
    for i in range(1,6):
        h=i*156
        f.trim(-163,-38,h+4,163,-1,h+17,'stone')
        f.trim(-149,-17,h+87,149,-1,h+91,'silver')
    for u in (-149,-74,0,74,149):
        f.trim(u-3,-22,173,u+3,-17,870,'wc_metal')
    f.trim(-162,-40,903,162,-1,932,'stone')
    _brick_loggia(f,-1008,-180,4,deep=2)
    _brick_loggia(f,180,786,4,deep=2)
    # Inner corner of the wing, seen approximately at eye level after leaving.
    f = _street(s,146,809,1)
    for u in (14,109,216,323,418):
        f.trim(u-5,-15,33,u+5,-1,922,'lv_clay')
    for j in range(1,6):
        f.trim(5,-24,j*156-9,427,-1,j*156+7,'stone')
        f.trim(10,-28,j*156+7,422,-1,j*156+11,'wc_sill')


def install(s):
    work = {5: (_lilac,), 11: (_tower, _tower_slabs), 12: (_bamboo, _bamboo_courts),
            13: (_markets, _terraces), 14: (_haitang, _graduate), 15: (_field_side,)}.get(s.chapter)
    if not work or getattr(s, 'living_landmarks', False):
        return
    group, tier = s.group, s.tier
    try:
        s.group, s.tier = 'living_landmarks', 0
        for decorate in work:
            decorate(s)
        s.living_landmarks = True
    finally:
        s.group, s.tier = group, tier
