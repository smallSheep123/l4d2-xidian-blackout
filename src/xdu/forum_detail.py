"""Chapter 03. A103 platform, split rear exits and the curved conference foyer.

References for the visible fittings and the two outside rear doors:
https://ce.xidian.edu.cn/info/1323/18963.htm
https://news.xidian.edu.cn/info/1399/241336.htm
https://jjh.xidian.edu.cn/info/1108/1894.htm
The university's photographs of a career fair outside B101 show full-height
glazing, pale columns, ribbed coves, folding chairs and skirted desks:
https://ce.xidian.edu.cn/info/1323/18813.htm
North view, showing the projecting bronze arc and paired diagonal braces:
https://news.xidian.edu.cn/info/2106/315466.htm
https://news.xidian.edu.cn/__local/F/59/E1/ED91B24FA18B1FBF7C2FE0DA849_3B3446D1_256C8.jpeg

No public measured seating/egress plan was available. Retain the campaign's
central entrance and its route. Side connections, relative room placement,
the fair upstairs, lighting faults and abandoned papers are interpretations.
No additional building or floor numbers are inferred.
"""
from collections import Counter
from copy import copy
from math import cos, sin, pi, hypot, degrees, atan2

from source import HIDE, mat
from .classroom_depth import _Frame, _open
from .planar import shaped
from .fixtures import rod


def paints():
    """Only original procedural materials. Photos are references, not textures."""
    from materials import canvas, age, label
    import numpy as np
    from PIL import Image, ImageFont
    rng = np.random.default_rng(7103)

    # Narrow cuts behind the independent wood panels and the proud ribs.
    y, x = np.mgrid[:512, :512]
    wood = rng.uniform(-12, 13, 64)[x//8]
    wood += 4*np.sin(.13*x+.018*y)+3*np.sin(1.91*x+.028*y)
    wood += rng.normal(0, 2, 512)[x]
    wood += np.choose(x % 8, [-70, -21, 12, 3, 0, 2, 0, -8])
    face = np.array([163, 119, 73])+wood[:, :, None]
    yield 'fm_ash', age(Image.fromarray(np.clip(face, 0, 255).astype('uint8')), .37)

    im, d = canvas('#562e24', 512, 128)
    for j in range(114):
        a = int(rng.integers(0, 128))
        c = int(rng.integers(-8, 7))
        d.line((0, a, 512, a+int(rng.integers(-2, 3))), (87+c, 46+c, 37+c))
    # A typeset inscription, not a scan of the official logotype.
    try:
        font = ImageFont.truetype('C:/Windows/Fonts/simkai.ttf', 55)
    except OSError:
        from materials import font as fallback
        font = fallback(53)
    for dy, color in ((3, '#39231d'), (0, '#d4ab62')):
        d.text((256, 64+dy), '西安电子科技大学', font=font, fill=color, anchor='mm')
    yield 'fm_lectern', age(im, .34)

    # A dark, partly failed LED wall. Keep the centre free of story text.
    y, x = np.mgrid[:256, :1024]
    glow = np.exp(-((x-820)/456)**2-((y-262)/166)**2)
    shade = rng.uniform(.85, 1.04, (8, 16))[y//32, x//64]
    shade *= np.where((x%64 == 0) | (y%32 == 0), .48, 1)
    shade *= np.where((x < 128) | ((x//64 == 4) & (y < 192)), .24, 1)
    shade *= np.where((y+3)%4 == 0, .72, 1)
    raw = np.array([15, 17, 20])+(shade*(.27+glow))[:, :, None]*[103, 16, 12]
    raw[182:184, 695:896] += [45, 7, 1]
    raw[100:244, 895:897] += [68, 9, 5]
    raw += rng.normal(0, 2, (*x.shape, 1))
    yield 'fm_screen', Image.fromarray(np.clip(raw, 0, 255).astype('uint8'))
    for j, (ink, heading, sub) in enumerate((
        ('#245977', '校园双选会', '秋季专场'),
        ('#386867', '简历投递', '应届毕业生'),
    )):
        im, d = canvas('#d3cebc', 256, 512)
        d.rectangle((0, 0, 256, 165), ink)
        d.polygon(((0, 165), (256, 165), (256, 202)), ink)
        for i in range(6):
            d.arc((-145+i*8, 114+i*7, 325+i*8, 652), 199, 310, '#929d91', 1)
        label(d, (128, 67), heading, 208, 41, '#f0e9d2')
        label(d, (128, 117), sub, 190, 21, '#d0d5c8')
        sections = (
            (('现场咨询', '了解岗位方向与专业要求'),
             ('投递简历', '选择意向岗位，现场投递'),
             ('后续安排', '面试时间以单位通知为准')),
            (('专业方向', '所学专业及求职意向'),
             ('项目经历', '主要工作及个人分工'),
             ('补充材料', '可附作品或项目简介')),
        )
        for k, (title, line) in enumerate(sections[j]):
            y = 216+k*76
            d.rectangle((21, y, 24, y+44), ink)
            label(d, (36, y+10), title, 194, 20, ink, 'lm')
            label(d, (36, y+37), line, 204, 15, '#4f5957', 'lm')
        d.rectangle((0, 461, 256, 512), ink)
        label(d, (128, 485), '离场前请带好随身物品', 218, 14, '#cfdbce')
        yield 'fm_fair'+str(j), age(im, .62)


def _stock(s, kind, name, x, y, z, yaw, solid=None):
    s.prop(kind, 'models/props_'+name+'.mdl', x, y, z, yaw)
    if solid:
        a, b, h = solid
        f = _Frame(s, x, y, yaw)
        shaped(s, [f.pt(u, v)[:2] for u, v in
                   ((-a, -b), (a, -b), (a, b), (-a, b))], z, z+h)


def _sweep(s, paths, materials):
    """Consecutive cross-sections following a horizontal curve."""
    last = None
    for row in paths:
        if last:
            for i, key in enumerate(materials):
                s.facet((last[i], row[i], row[i+1], last[i+1]), key)
        last = row


def _rear(s, counts):
    # Cut through the physical wall and the two outer trim courses together.
    # Leave the central jambs, room plate, main path and existing upper floor.
    for i, x in enumerate((-6585, -5625)):
        start = (-6715, -6057)[i]
        a, b = x-56, x+56
        for o in tuple(s.boxes):
            l, y, z, r, t, h = o.b
            if o.group != 'hall' or l >= a or r <= b:
                continue
            wall = (l, y, z, t, h) == (start, 6448, 6, 6462, 184)
            if not wall and (y, z, t, h) not in ((6445, 6, 6448, 15), (6446, 80, 6448, 84)):
                continue
            right = copy(o)
            right.mats = o.mats[:]
            o.b, right.b = (l, y, z, a, t, h), (b, y, z, r, t, h)
            s.boxes.append(right)
            if wall:
                o.mats[1] = right.mats[0] = mat('wr_oak')
                s.box(a, y, 123, b, t, 184, 'inside',
                      sides={4: 'wr_oak'}, structural=True)
                counts['rear_openings'] += 1
        for v, V in ((6443, 6448), (6462, 6467)):
            f = _Frame(s, x, v, 0)
            f.box(-63, 0, 123, 63, V-v, 130, 'wr_oak')
            for u in (-63, 56):
                f.box(u, 0, 6, u+7, V-v, 18, 'wr_skirt')
                f.box(u, 0, 18, u+7, V-v, 123, 'wr_oak')
        f = _Frame(s, x, 6462, 0)
        f.box(-16, 3, 136, 16, 8, 146, 'iron')
        f.box(-13, 8, 138, 13, 8.65, 144, 'sage')
    if counts['rear_openings'] != 2:
        raise ValueError('The A103 wall kit changed. Check both side openings.')


def _acoustic(s):
    # A continuous return at the back row, with cut-outs for all three
    # entries. Vertical laths rise separately over the painted narrow kerfs.
    for o in s.boxes:
        if o.group != 'hall':
            continue
        if o.b == (-6309, 6960, 52, -5901, 6972, 171):
            o.mats[2] = mat('fm_screen')
        if o.b == (-6286, 6870, 18, -6220, 6916, 69):
            o.mats[2] = mat('wr_oak')
    f = _Frame(s, 0, 6462, 0)
    for a, b in ((-6715, -6648), (-6522, -6159), (-6051, -5688), (-5562, -5506)):
        f.box(a, 0, 6, b, 3, 16, 'wr_skirt')
        f.box(a, 0, 16, b, 3, 184, 'fm_ash')
        for x in range(a+12, b-4, 24):
            f.box(x, 3, 16, x+2, 4.7, 184, 'wr_oak')
    for x, a in ((-6585, 63), (-6105, 54), (-5625, 63)):
        f.box(x-a, 0, 130 if a == 63 else 129, x+a, 3, 184, 'fm_ash')
    for a, b in ((-6665, -6309), (-5901, -5506)):
        f.box(a, 505, 6, b, 510, 16, 'wr_skirt')
        f.box(a, 505, 16, b, 510, 184, 'fm_ash')
        for x in range(a+12, b-3, 24):
            f.box(x, 503, 16, x+2, 505, 184, 'wr_oak')
    f.box(-6309, 505, 6, -5901, 510, 52, 'fm_ash')
    f.box(-6309, 505, 171, -5901, 510, 184, 'fm_ash')
    # Full depth of the LED wall casing. The active face stays at Y6960.
    for a in (-6313, -5901):
        f.box(a, 496, 52, a+4, 503, 171, 'black')
    for z in (48, 171):
        f.box(-6313, 496, z, -5897, 503, z+4, 'black')
    # Coordinate the rear camera with the stage rather than inventing
    # a second screen on a blank wall.
    f.box(-6334, 3, 126, -6304, 18, 129, 'iron')
    f.box(-6324, 4, 115, -6314, 13, 126, 'wr_zinc')
    f.box(-6328, 4, 129, -6310, 16, 139, 'black')
    f.lathe(-6319, 16, 134, ((0, 4, 'iron'), (4, 4, 'iron'),
                             (5, 3, 'wc_metal')), 8)
    # Round clock opposite the stage. The hands have separate depths.
    f.lathe(-5881, 3, 133, ((0, 13, 'iron'), (3, 13, 'black'),
                             (4, 11.6, 'wc_metal')), 24)
    f.lathe(-5881, 7, 133, ((0, 11, 'paper'), (.35, 11, 'birch')), 24)
    for i in range(12):
        a = pi*i/6
        f.bar((-5881+8.8*cos(a), 7.6, 133+8.8*sin(a)),
              (-5881+10.5*cos(a), 7.6, 133+10.5*sin(a)), .4, 'iron')
    f.bar((-5881, 7.9, 133), (-5886, 7.9, 136), .65, 'iron')
    f.bar((-5881, 8.2, 133), (-5873, 8.2, 131), .5, 'black')
    # The open strip on the east side of the stage is a public aisle.
    f.box(-5515, 6, 147, -5506, 473, 184, 'wc_flat')
    for i in range(5):
        y = 43+76*i
        f.box(-5516, y, 14, -5506, y+33, 147, 'wc_flat')
        f.box(-5518, y, 6, -5506, y+33, 14, 'wr_skirt')
        f.box(-5516, y+33, 18, -5512, y+35, 147, 'silver')
    # Stone field with a dark runner below the existing chair banks.
    for l, b, r, t, m in ((-6715, 6462, -5506, 6972, 'so_walk'),
                          (-6461, 6521, -6159, 6827, 'wr_oak'),
                          (-6051, 6521, -5749, 6827, 'wr_oak')):
        z = 6.09 if m == 'so_walk' else 6.18
        s.facet(((l, b, z), (l, t, z), (r, t, z), (r, b, z)), m)


def _lights(s, x, y, z, lit=True):
    # Downlights with recessed white lenses and stepped trim.
    f = _Frame(s, x, y, 0, z)
    f.lathe(0, 0, 0, ((-1.56, 3, 'silver' if not lit else 'tube'),
                       (-1.2, 4.5, 'wc_metal'), (0, 4.5, 'silver')),
            8, vertical=True)


def _audience_ceiling(s):
    # Five separate curved coves, each cut into the next lower white band.
    # The old two hanging fluorescent boards would pass through these trays.
    old = {(-6464, 6706, 174), (-5890, 6706, 174),
           (-6408, 6711, 180), (-5834, 6711, 180)}
    s.boxes[:] = [o for o in s.boxes if o.group != 'hall' or o.b[:3] not in old]
    for j in range(5):
        y = 6478+86*j
        z = 150+4*j
        profile = ((0, 184), (0, z+9), (4, z+7), (4, z+4), (9, z),
                   (76, z), (76, z+6), (73, z+6), (73, 184))
        def arc(x):
            return y+34*((x+6105)/610)**2
        paths = [[(x, arc(x)+v, h) for v, h in profile]
                 for x in range(-6715, -5514, 60)]
        _sweep(s, paths, ('wc_flat', 'tube' if j in (1, 3) else 'silver',
                           'iron', 'wc_flat', 'wc_flat', 'wc_flat', 'silver', 'wc_flat'))
        for x in range(-6635, -5540, 134):
            _lights(s, x, arc(x)+38, z, (x+2*j) % 5 != 1)
        for x in (-6490, -6105, -5720):
            f = _Frame(s, x, arc(x)+62, 0)
            f.box(-33, -5, z-1.6, 33, 5, z, 'wc_metal')
            for v in (-3, 0, 3):
                f.box(-31, v-.72, z-2, 31, v+.72, z-1.6, 'black')
    for x in (-6448, -6211, -5996, -5766):
        _lights(s, x, 6930, 184)
    s.pools.extend([(-6105, 6851, 157, (95, 64, 43), 317),
                    (-6397, 6544, 132, (76, 66, 49), 310),
                    (-5769, 6536, 132, (72, 62, 48), 272),
                    (-6035, 6920, 104, (86, 22, 18), 145)])


def _water(f, x, y, z):
    f.lathe(x, y, z, ((0, 1.37, 'silver'), (.7, 1.57, 'wc_metal'),
                      (2, 1.48, 'silver'), (4.8, 1.48, 'sage'),
                      (6.2, 1.57, 'silver'), (7.4, .78, 'wc_metal'),
                      (8.2, .78, 'seat')), 7, vertical=True)


def _placecard(f, x):
    a, b = x-5.4, x+5.4
    for v in (-2.3, 2.3):
        q = [f.pt(a, v, 0), f.pt(a, 0, 4.5), f.pt(b, 0, 4.5), f.pt(b, v, 0)]
        f.s.facet(q, 'birch' if v < 0 else 'paper')
        f.s.facet(q[::-1], 'paper' if v < 0 else 'birch')


def _paper(f):
    f.box(-7, -4.6, 0, 7, 4.6, .4, 'paper')
    for j in range(4):
        u = 4.18-j*.41
        v = 2-j*1.27
        f.s.facet([f.pt(x, y, .46) for x, y in
                   ((-5, v), (-5, v+.3), (u, v+.3), (u, v))], 'wc_metal')
    f.bar((4, -3.7, .64), (6, 2.9, .64), .24, 'black')


def _stage(s):
    # The 12 HU dais, existing lectern solid and screen are still the load
    # bearing parts. Detail the overhanging front and the operator's return.
    f = _Frame(s, -6253, 6870, 0, 18)
    f.box(-35, -2, 0, 35, 47, 3, 'wood')
    f.box(-34, -1, 3, 34, 0, 43, 'wr_oak')
    for x in (-33, 29):
        f.box(x, -2.2, 3, x+4, -1, 44, 'wood')
    f.box(-38, -5, 43, 38, 0, 51, 'wood')
    f.box(-38, -5, 51, 38, 47, 54, 'wood', 'wr_oak')
    f.box(-38, -4, 54, 38, -1, 57, 'wood')
    f.box(-38, -5, 38, 38, 0, 43, 'wood')
    plate = s.box(-6290, 6864, 56, -6216, 6865, 72, 'wood',
                  sides={2: 'fm_lectern'}, mode='fit')
    plate.visual_only = plate.full = True
    # Gooseneck microphone, upper elbow and windscreen.
    f.lathe(14, 6, 54, ((0, 3, 'black'), (.7, 3, 'iron'),
                        (2, 1.4, 'black')), 8, vertical=True)
    f.bar((14, 6, 56), (14, 7, 69), .65, 'black', 6)
    f.bar((14, 7, 69), (8, 18, 72), .65, 'iron', 6)
    f.lathe(14, 7, 68.2, ((0, .86, 'black'), (1.6, .86, 'black')), 6, vertical=True)
    f.lathe(8, 17.8, 72, ((0, .95, 'iron'), (1.4, 1.5, 'iron'),
                          (5.4, 1.53, 'black'), (6, .9, 'black')), 8)
    _open(_Frame(s, -6255, 6896, 173, 72), 'wood', True)
    _water(f, -23, 17, 54)
    for x in (-6366, -5844):
        _stock(s, 'speaker', 'fairgrounds/monitor_speaker', x, 6853, 18, 90)
    # Lipped stage skirt, flush to the existing 12 HU step.
    f = _Frame(s, -6105, 6828, 0)
    f.box(-284, -1, 6, 284, 0, 15, 'wood')
    f.box(-284, -2, 15, 284, 0, 18, 'wr_oak')
    # Low panelled trestles leave the middle aisle at its original 128 HU.
    for l in (-6451, -6041):
        s.box(l, 6809, 6, l+282, 6826, 37, HIDE, structural=True)
        for j in range(4):
            x = l+35.25+70.5*j
            f = _Frame(s, x, 6817.5, 0, 6)
            for u in (-29, 29):
                f.box(u-2, -8.3, 0, u+2, 8.3, 2.6, 'wc_metal')
                f.box(u-1.5, -1.6, 2.6, u+1.5, 2.5, 28.8, 'silver')
            f.box(-34, 3.5, 8, 34, 5.4, 28.8, 'wood')
            f.box(-35, -9.35, 28.8, 35, 9.35, 31, 'wood', 'wr_oak')
            f.box(-28, 5.4, 10, 28, 5.7, 11.3, 'iron')
            d = 1 if l == -6451 else -1
            if (j+d) % 3:
                _water(f, 27*d, 4, 31)
            _placecard(_Frame(s, x, 6823, 0, 37), -16*d)
            _paper(_Frame(s, x-13*d, 6815, -7+j*4, 37))
            if j in (0, 2):
                _stock(s, 'file', 'interiors/clipboard01', x+11*d, 6816, 36.98, 6*d)


def _portals(s):
    # Fold the jambs through the reveal of the existing western entrance.
    # Clear width is unchanged, including the yard map and the trail mark.
    f = _Frame(s, -6715, 6352, 90, 6)
    for u in (-96, 90):
        f.box(u, -7, 0, u+6, 0, 124, 'wc_metal')
        f.box(u, -8, 0, u+6, -7, 14, 'wr_skirt')
    f.box(-96, -7, 124, 96, 0, 131, 'wc_metal')
    for x in (-6619, -6401, -6226, -5980, -5780, -5562):
        f = _Frame(s, x, 6260, 0, 6)
        f.box(-6, -4, 0, 6, 4, 178, 'wr_oak')
        f.box(-7, -4, 0, 7, 5, 13, 'wr_skirt')
        f.box(-6.5, -4, 169, 6.5, 6, 178, 'wc_metal')
    for y in (6270, 6434):
        f = _Frame(s, -6105, y, 0)
        f.box(-602, -5, 168, 593, 5, 184, 'wc_metal')
        f.box(-602, -6, 165, 593, 6, 168, 'silver')
        for x in (-6585, -6105, -5625):
            f.box(x+6055, -3, 164, x+6155, 3, 165, 'tube')
    for x in (-6585, -6105, -5625):
        s.pools.append((x, 6398, 144, (81, 68, 48), 240))


def _stations(s):
    # Follow the actual snapped chords of south_arcade._opening rather than
    # fitting a new ellipse over them. The normals point onto the gallery.
    glass = sorted((q[0][:2], q[1][:2]) for g, t, q, key in s.surfaces
                   if g == 'hall' and key == 'scare_so_framed')
    if len(glass) != 24 or any(b != c for (a, b), (c, d) in zip(glass, glass[1:])):
        raise ValueError('Verify the gallery frame against the new atrium.')
    points = [a for a, b in glass]+[glass[-1][1]]
    for i, (x, y) in enumerate(points):
        a, b = points[max(0, i-1)]
        c, d = points[min(len(points)-1, i+1)]
        if i == 0 or i == 24:
            c = a
        length = hypot(c-a, d-b)
        yield x, y, (b-d)/length, (c-a)/length


def _curve(s, counts):
    stations = list(_stations(s))

    def sweep(profile, finishes):
        _sweep(s, ([(x+u*v, y+w*v, z) for v, z in profile]
                   for x, y, u, w in stations), finishes)

    # The previous 24 transparent sections had no interior returns. The
    # visible cap and sill stay within 4 HU of the old 14-HU-wide rail.
    sweep(((0, 192), (9, 192), (9, 201), (6, 204), (0, 204)),
          ('iron', 'wc_metal', 'silver', 'wc_metal'))
    sweep(((-5, 237), (13, 237), (13, 241), (-5, 241), (-5, 237)),
          ('iron', 'wc_metal', 'silver', 'wc_metal'))
    sweep(((-4, 356), (10, 356), (10, 363), (-4, 363), (-4, 356)),
          ('wc_metal', 'wr_zinc', 'wc_metal', 'iron'))
    # Ribbed ventilation channel between the curved plaster edges.
    sweep(((0, 384), (0, 371), (42, 371), (48, 377), (145, 377),
           (151, 371), (213, 371), (221, 375), (221, 384)),
          ('wc_metal', 'wc_flat', 'silver', 'wc_metal', 'iron',
           'wc_flat', 'tube', 'wc_flat'))
    for v in range(55, 141, 12):
        sweep(((v, 377), (v, 372), (v+4, 372), (v+4, 377)),
              ('iron', 'silver', 'wc_metal'))
    # End returns close both suspended channels above the stair vestibules.
    for x, y, u, w in (stations[0], stations[-1]):
        a, b = sorted((x, x+221*u))
        _Frame(s, a, y, 0).box(0, 15, 371, b-a, 17, 384, 'wc_flat')
    s.boxes[:] = [o for o in s.boxes if not (
        o.group == 'hall' and o.b[2] == 379 and o.b[5] == 384
        and o.b[3]-o.b[0] == 28 and o.b[4]-o.b[1] == 85
        and -6350 < o.b[0] < -4410 and 'xdu/tube' in o.mats)]
    for i, (x, y, u, w) in enumerate(stations):
        f = _Frame(s, x, y, degrees(atan2(-u, w)))
        f.box(-3.5, -4, 204, 3.5, 7, 237, 'wc_metal')
        f.box(-3.5, -4, 241, 3.5, 7, 356, 'wc_metal')
        f.box(-4, -4, 363, 4, 7, 371, 'wc_metal')
        if i not in (11, 12, 13):
            # The four clear ground spans over the north entrance stay
            # clear. These join the existing low glass, not the high deck.
            f.box(-5, -10, 5, 5, 10, 173, 'wc_metal')
        if i in (0, 24):
            continue
        _lights(s, x+u*177, y+w*177, 371, i % 3 == 1)
        if i % 4 == 2:
            s.pools.append((x+u*159, y+w*159, 316, (57, 67, 65), 285))
    counts['window_bays'] = len(stations)-1


def _columns(s):
    # The 46 x 46 square piers leave corners at radius 32.53. Hide the
    # old square cladding inside the new round, flared cover.
    for x, y in ((-6728, 7485), (-4088, 7485), (-5633, 8256), (-5296, 8256)):
        f = _Frame(s, x, y, 0, 192)
        if y == 8256:
            s.box(x-25, y-25, 192, x+25, y+25, 384, HIDE, structural=True)
        f.lathe(0, 0, 0, ((0, 35, 'iron'), (9, 35, 'silver'),
                          (11, 33.7, 'wc_metal'), (173, 33.7, 'wc_flat'),
                          (178, 34.9, 'wc_flat'), (182, 39, 'wc_flat'),
                          (182, 42, 'tube'), (185, 42, 'silver'),
                          (188, 38, 'iron'), (192, 38, 'wc_flat')),
                16, vertical=True, ends=False)
        s.pools.append((x, y-48, 348, (70, 68, 52), 215))
    # Real vertical frames behind the recruiting tables. Use the original
    # clearances of both long counters and both high equipment racks.
    for a, b in ((-7168, -6898), (-6550, -6260), (-5904, -5672),
                 (-5594, -5336), (-5256, -4910), (-4560, -4267), (-3912, -3696)):
        f = _Frame(s, a, 8304, 0)
        for u in range(24, b-a, 104):
            f.box(u-3, -6, 192, u+3, 0, 384, 'wc_metal')
        f.box(0, -8, 192, b-a, 0, 203, 'wc_metal')
    f = _Frame(s, -7168, 8304, 0)
    f.box(0, -7, 374, 3472, 0, 384, 'wc_metal')
    for a in (-6080, -4736):
        _stock(s, 'shelfbooks', 'interiors/books02', a+76, 8287, 235, 183)
        _stock(s, 'file', 'interiors/clipboard01', a-113, 8280, 234.98, -7)
        _open(_Frame(s, a-7, 8281, 4, 235), 'sage' if a == -6080 else 'seat')


def _board(s, x, y, index):
    # Retractable floor stand. Verifiable event type only, no fabricated
    # list of employers, room numbers, dates, phone numbers or routes.
    f = _Frame(s, x, y, 0, 192)
    f.box(-21, -3, 0, 21, 3, 4, 'wc_metal')
    f.box(-21, -1, 79, 21, 2, 81, 'silver')
    f.box(-.79, 2, 3, .79, 3, 79, 'iron')
    for u in (-14, 14):
        f.box(u-1, -9, 0, u+1, 9, 1, 'iron')
    s.box(x-19, y-1, 196, x+19, y+2, 271, 'wc_flat', mode='fit',
          sides={2: 'fm_fair'+str(index)}, structural=True)


def _booth(s, x, y, i):
    # White pleats fall just clear of the floor. A solid table underneath
    # closes the top and carries the documents and registration sheets.
    f = _Frame(s, x, y, 0, 192)
    s.box(x-42, y-16, 192, x+42, y+16, 222, HIDE, structural=True)
    f.box(-44, -18, 27, 44, 18, 30, 'wc_flat', 'deskwhite')
    for u in (-39, 39):
        for v in (-12, 12):
            f.box(u-1.3, v-1.3, 0, u+1.3, v+1.3, 27, 'wc_metal')
    rim = []
    # The sealed gallery is only visible at a distance. Keep the silhouette
    # of the skirts with wider pleats, leaving room for the stair screens.
    for u, v, du, dv, count in ((-43, -17, 1, 0, 22), (43, -17, 0, 1, 8),
                                 (43, 17, -1, 0, 22), (-43, 17, 0, -1, 8)):
        for j in range(count):
            d = (86 if du else 34)*j/count
            k = 0 if not j else (1.7 if j % 2 else -.47)
            X, Y = u+d*du, v+d*dv
            a, b = X+k*dv, Y-k*du
            rim.append([f.pt(a, b, 1.25), f.pt(a*.963, b*.963, 27)])
    # Clockwise when viewed from the outside. Back faces close the skirt
    # for crouched views between the feet of adjacent stands.
    for j, (a, b) in enumerate(rim):
        c, d = rim[j-1]
        q = (c, d, b, a)
        s.facet(q, 'wc_flat')
        s.facet(q[::-1], 'wc_flat')
    sign = 1 if i != 1 else -1
    _stock(s, 'chair', 'interiors/foldingchair', x-16, y+34, 192, -82, (10, 10, 32))
    if i != 2:
        _stock(s, 'chair', 'interiors/foldingchair', x+19, y-38, 192, 76+i*6, (10, 10, 32))
    _stock(s, 'file', 'interiors/clipboard01', x+21, y+4, 221.98, -9+i*3)
    _paper(_Frame(s, x-16, y+2, 176+i*4, 222))
    _placecard(_Frame(s, x, y-12, 0, 222), -15)
    _water(f, 34, 10, 30)
    _board(s, x+sign*72, y+4, i % 2)


def _stair_edges(s):
    # Cap the four previously open sloping stair cheeks and the exposed
    # ends of the old steel tubes. No change to the 16 by 30 HU treads.
    for x in (-6944, -3848):
        for a in (x-90, x+90):
            f = _Frame(s, a, 6640, 0)
            f.box(-7, -1, 0, 7, 0, 17, 'so_pier')
            f.box(-7, 480, 0, 7, 481, 209, 'so_pier')
            for j in range(4):
                v = 60+120*j
                f.box(-1.5, v-1.5, 16+v*.4, 1.5, v+1.5, 52+v*.4, 'silver')
            for v in (0, 480):
                for h in (34, 52):
                    f.lathe(0, v, h+v*.4, ((-2.7, 2.6, 'silver'),
                                             (2.7, 2.6, 'silver')), 8)
        f = _Frame(s, x, 7120, 0)
        for u in (-96, 90):
            f.box(u, -3, 209, u+6, 0, 348, 'wc_metal')
        f.box(-96, -4, 348, 96, 0, 354, 'wr_zinc')
        f.box(-55, -3, 346, 55, 7, 348, 'tube')


def _court(s):
    # The existing lawn and edging had a 9-HU air gap below their outlines.
    # Skin only the exposed edges, not the joins between adjacent sections.
    edges = {}
    for group, tier, q, key in s.surfaces:
        if (group != 'hall' or key not in ('so_pier', 'grass')
                or any(z != 9 or not (-6272 < x < -4496 and 7119 < y < 7924)
                       for x, y, z in q)):
            continue
        for a, b in zip(q, q[1:]+q[:1]):
            if (b, a) in edges:
                del edges[b, a]
            else:
                edges[a, b] = key
    for a, b in edges:
        s.facet((b, a, (*a[:2], 0), (*b[:2], 0)), 'so_pier')


def _north(s):
    # Seen from the portico just past the PA equipment. All projections are
    # above ground-level traffic. No new collision in the north entrance.
    f = _Frame(s, -5504, 8320, 0)
    f.box(-692, 0, 169, 692, 186, 194, 'wc_metal', 'so_pier')
    f.box(-695, 186, 170, 695, 190, 176, 'silver')
    f.box(-695, 186, 177, 695, 190, 195, 'wr_zinc')
    for x in range(-665, 666, 27):
        f.box(x-2, 0, 163, x+2, 177, 169, 'wr_zinc')
    for x in (-550, -307, -145, 152, 314, 557):
        f.box(x-6, 65, 163, x+6, 145, 169, 'tube')
        s.pools.append((*f.pt(x, 126, 141), (66, 77, 76), 234))

    # Round-over in front of the existing gallery wall, with a dark
    # clerestory below it. The top closes against the 409 HU roof.
    rows = []
    for i in range(33):
        a = pi*(1-i/32)
        x = 630*cos(a)
        y = max(.05, sin(a))
        rows.append([f.pt(x, d*y, z) for d, z in (
            (98, 194), (98, 271), (169, 271), (169, 276),
            (165, 276), (165, 425), (170, 425), (170, 433),
            (0, 433), (0, 409))])
        if i % 2 == 1:
            f.box(x-4, 98*y-8, 194, x+4, 98*y+6, 271, 'wc_metal')
    _sweep(s, rows, ('so_blueglass', 'iron', 'silver', 'nic_bronze',
                     'nic_bronze', 'silver', 'nic_bronze', 'so_pier', 'iron'))
    # Short folded ends and a back lip over the fascia.
    for i in (0, -1):
        x = rows[i][0][0]
        a, b = (x-4, x) if i == 0 else (x, x+4)
        _Frame(s, a, 8320, 0).box(0, 0, 194, b-a, 10, 433, 'nic_bronze')
    for d in (-1, 1):
        x = d*319
        f.lathe(x, 115, 194, ((0, 22, 'iron'), (6, 22, 'wc_metal'),
                               (6, 19, 'silver'), (77, 19, 'so_pier')),
                16, vertical=True)
        f.box(x-18, 124, 255, x+18, 154, 271, 'wc_metal')
        for j in (-1, 1):
            u = x+156*j
            f.box(u-15, 143, 194, u+15, 174, 202, 'wc_metal')
            f.bar((u, 158, 199), (x, 146, 265), 5.8, 'silver', 8)
        s.pools.append((*f.pt(x, 231, 278), (97, 70, 49), 341))


def install(s):
    """Chapter-local, after shop_depth and before scenario.plan_course."""
    if s.chapter != 3:
        return {}
    if hasattr(s, 'forum_detail'):
        return s.forum_detail
    state = s.group, s.tier
    start = len(s.boxes), len(s.props), len(s.surfaces)
    counts = Counter()
    try:
        s.group, s.tier = 'hall', 2
        _rear(s, counts)
        _acoustic(s)
        _audience_ceiling(s)
        _stage(s)
        _portals(s)
        s.tier = 0
        _curve(s, counts)
        _columns(s)
        for i, (x, y) in enumerate(((-5796, 8192), (-5450, 8205),
                                   (-5068, 8184), (-4432, 8138))):
            _booth(s, x, y, i)
            counts['booths'] += 1
        _stair_edges(s)
        _court(s)
        _north(s)
    finally:
        s.group, s.tier = state
    counts.update(boxes=len(s.boxes)-start[0], props=len(s.props)-start[1],
                  facets=len(s.surfaces)-start[2])
    s.forum_detail = dict(counts)
    return s.forum_detail
