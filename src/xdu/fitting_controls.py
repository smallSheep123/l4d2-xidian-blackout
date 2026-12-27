"""Shallow relief for fitted equipment faces in the campus.

Coordinates are in the original art's pixel grid. The cut uses the existing
face as the backing, retaining the warnings, glass, dial scales and wear.
Moving and interactive brushes are excluded by the caller.
"""
from math import cos, sin, tau


SHAPES = {
    'sh_breaker': (256, 256), 'hl_fire': (512, 512),
    'hl_switch': (128, 256), 'ep_bell': (128, 256),
    'east_switch': (128, 256), 'uc_control': (256, 512),
    'uc_dial': (128, 128), 'pv_meter': (256, 128),
    'svc_hatch': (256, 256), 'lift_call': (128, 256),
    'ed_louvre': (512, 512), 'lv_vent': (256, 128),
    'd7_vent': (512, 64), 'radiator': (512, 128),
}


def _breaker(f):
    # room_life already fitted a zinc pull across the top of this one.
    pull = (round(f.w), round(f.h)) == (50, 89)
    f.frame(5, 5, 251, 251, 5, -.1, .59, 2, 11)
    if not pull:
        f.frame(33, 31, 225, 113, 6, -.1, .68, 11, 14)
    for i in range(6):
        x = 52 + 25*i
        y = 75 if i in (0, 2, 3, 5) else 64
        f.box(x+1, 52 if pull else 43, x+23, 99, -.1, .74, 6, 1)
        f.box(x+3, 62, x+21, 86, .74, .97, 14, 10)
        f.box(x+2, y, x+22, y+9, .97, 1.64, 16 if not i else 11, 10)
    f.disc(221, 187, 14, -.1, .52, 1, 14)
    f.box(214, 185, 228, 189, .52, .64, 10)


def _hydrant(f):
    # landing, room_bays and porches supply the different pulls and hinge
    # barrels. Keep clear of each of them around the inspection window.
    f.frame(44, 45, 466, 351, 8, -.1, .87, 11, 10)
    f.box(53, 52, 457, 58, -.1, .48, 8, 4)
    if round(f.w) != 85:
        f.box(53, 60, 59, 333, -.1, .48, 8, 4)
    for y in (395, 416, 437):
        f.box(90, y-5, 357, y+2, -.1, .72, 16, 4)
    for x in (27, 485):
        for y in (27, 485):
            f.disc(x, y, 5, -.1, .31, 2, 4, n=6)


def _intercom(f):
    f.frame(6, 6, 122, 249, 4, -.1, .28, 11, 10)
    for y in range(34, 88, 7):
        f.box(23, y-2, 104, y, -.1, .25, 2, 10)
    f.frame(21, 103, 107, 134, 4, -.1, .37, 14, 10)
    for x in (35, 63, 91):
        for y in (155, 176, 197, 218):
            f.box(x-9, y-6, x+9, y+6, -.1, .52, 6, 4)


def _pump(f):
    f.frame(4, 4, 252, 508, 5, -.1, .58, 7, 11)
    # One of the small vessels has a lit strip at (62,124)-(194,198).
    top, bottom = (81, 205) if f.w < 42 else (83, 199)
    f.frame(39, top, 213, bottom, 6, -.1, 1, 14, 11)
    for x, colour in ((60, 17), (128, 16), (196, 18)):
        f.disc(x, 272, 18, -.1, .67, 11, 10, n=10)
        f.disc(x, 271, 11, .67, 1.39, colour, 14, n=10)
    f.box(19, 324, 31, 408, -.1, .48, 11, 1)
    f.box(20, 324, 28, 383, .48, 1.06, 15, 1)


def _gauge(f):
    # Raised retaining ring and needle leave the calibrated scale intact.
    r = min(.59, min(f.w, f.h)*.033)
    def q(i):
        a = i*tau/12
        return 64+58*cos(a), 64+58*sin(a), .7*r
    for i in range(12):
        f.rod(*q(i), *q(i+1), r, 2, n=5)
    f.rod(73, 73, .13, 30, 46, .13, .15, 10, n=5)
    f.disc(64, 64, 6, -.1, .47, 11, 10, n=8)


def _louvre(f):
    # The undercroft has a transverse brace, the jambs of the other
    # openings carry full-height rails. Fit between the *existing* ones.
    key = round(f.w), round(f.h)
    panes = {
        (185, 112): ((12, 243), (269, 500)),
        (185, 80): ((23, 243), (256, 492)),
        (239, 131): ((18, 495),),
        (98, 84): ((22, 485),),
        (128, 95): ((53, 263), (281, 490)),
    }
    if key in ((87, 60), (111, 75)):
        # A return wall covers most of these faces on the adjoining cut.
        return
    bands = ((6, 355), (381, 506)) if key == (185, 112) else ((6, 506),)
    pitch = 72 if f.h < 33 else 54 if f.h < 61 else 36
    depth = min(1.06, .20 + .012*f.h)
    for l, r in panes.get(key, ((5, 507),)):
        for t, b in bands:
            for y in range(18, 504, pitch):
                if t < y and y+8 < b:
                    f.box(l, y, r, y+8, -.1, depth*.61, 7, 14)
            for x in (128, 256, 384):
                if l+9 < x < r-9:
                    f.box(x-1, t, x+6, b, depth*.61, depth, 2, 11)
            f.box(l, t, r, t+6, -.1, depth*.61, 1, 11)
            f.box(l, b-6, r, b, -.1, depth*.61, 1, 11)


def _vent(f):
    if (round(f.w), round(f.h)) in ((116, 74), (209, 112)):
        return  # recessed behind the end wall or the external plant
    # The last intake is only a half bay in the original metal casting.
    depth = min(.90, .18 + .009*f.h)
    for x in (13, 83, 153, 223):
        r = min(253, x+63)
        for y in range(15, 113, 18):
            f.box(x, y, r, y+3, -.1, depth*.7, 1, 10)
        f.box(x-4, 10, x, 118, -.1, depth, 2, 11)
    for top in (6, 118):
        f.box(8, top, 253, top+4, -.1, depth, 2, 11)


def _radiator(f):
    # A separate turned edge and a pressed crown for each white enamel
    # section. Leave the shadowed channels and the end caps visible.
    if (round(f.w), round(f.h)) == (154, 37):
        return  # the existing steel rack in Xinyuan sits across this one
    depth = min(2.25, f.w*.015)
    for x in range(0, 505, 24):
        end = min(x+20, 511)
        if end-x < 10:
            continue
        f.box(x+1, 8, end-1, 120, -.1, depth*.65, 15, 12)
        f.box(x+4, 6, end-4, 122, depth*.65, depth, 6, 2)


def draw(f, m):
    if f.w < 6 or f.h < 6:
        return
    if m == 'sh_breaker':
        _breaker(f)
    elif m == 'hl_fire':
        _hydrant(f)
    elif m == 'hl_switch':
        f.frame(6, 6, 122, 250, 4, -.1, .24, 2, 4)
        for y in (38, 131):
            f.box(20, y+4, 107, y+76, -.1, .48, 6, 4)
            f.box(22, y+6, 105, y+20, .48, .61, 15, 2)
        for y in (20, 236):
            f.disc(63, y, 5, -.1, .18, 11, 4, n=6)
    elif m == 'ep_bell':
        _intercom(f)
    elif m == 'east_switch':
        f.frame(6, 5, 121, 251, 5, -.1, .65, 1, 10)
        f.frame(21, 26, 104, 67, 4, -.1, 1.01, 11, 10)
        for x, paint in ((39, 17), (88, 16)):
            f.disc(x, 106, 14, -.1, .76, 14, 10)
            f.disc(x, 106, 10, .76, 1.7, paint, 1)
    elif m == 'uc_control':
        _pump(f)
    elif m == 'uc_dial':
        _gauge(f)
    elif m == 'pv_meter':
        f.frame(7, 7, 249, 121, 5, -.1, .53, 11, 10)
        f.rod(128, 79, .11, 75, 40, .11, .15, 16, n=6)
        f.box(108, 69, 148, 81, -.1, .39, 11, 10)
    elif m == 'svc_hatch':
        # service_carts models both the pull and the slide. Only the
        # stamped vents and fasteners belong on this access panel.
        for y in range(158, 222, 14):
            f.box(38, y-3, 218, y+1, -.1, .55, 2, 14)
        for x in (20, 235):
            for y in (22, 234):
                f.disc(x, y, 4, -.1, .30, 11, 10, n=6)
    elif m == 'lift_call':
        # Static castings only. The playable lifts have native button models.
        for y, sign in ((80, 1), (176, -1)):
            f.disc(64, y, 37, -.1, .28, 15, 11)
            f.disc(64, y, 33, .28, .48, 10, 1)
            for x in (46, 82):
                f.rod(x, y+12*sign, .50, 64, y-12*sign, .50, .19, 6, n=5)
    elif m == 'ed_louvre':
        _louvre(f)
    elif m == 'lv_vent':
        _vent(f)
    elif m == 'd7_vent':
        for x in range(37, 488, 37):
            f.box(x-7, 9, x+7, 14, -.1, .56, 6, 1)
            f.box(x-6, 47, x+6, 50, -.1, .32, 2, 4)
        f.box(4, 3, 508, 6, -.1, .37, 2, 3)
    elif m == 'radiator':
        _radiator(f)
