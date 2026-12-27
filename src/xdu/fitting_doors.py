"""Relief for printed door fittings, lockers and dormitory desk cubbies.

SHAPES gives the dimensions before resampling. Draw in the coordinate system
of each original painting. Face-normal measurements and tube radii are HU.
"""

SHAPES = {
    **{f'xydoor_{i}': (384, 576) for i in range(3)},
    'lv_firedoor': (256, 256),
    'so_unit': (256, 256),
    'rs_lobby': (512, 512),
    'rs_display': (512, 256),
    'rs_slats': (512, 256),
    'rs_slats_old': (512, 256),
    'east_shopdoor': (512, 256),
    'ws_recess': (512, 512),
    'ws_hangar': (1024, 256),
    'lv_wardrobe': (128, 512),
    'lv_twincup': (512, 512),
    'lv_drawers': (128, 128),
    'locker': (512, 512),
    **{f'locker__{i}': (512, 512) for i in (1, 2, 3)},
    'locker__drawers': (972, 292),
    'lv_boxes': (256, 256),
    'nr_boxwall': (512, 256),
    'hp_chute': (384, 688),
    **{f'lv_cubby{i}': (512, 256) for i in range(3)},
}


def _pull(f, x, top, bottom, r, depth, metal=2):
    """A round grip bent back to the door on two short stand-offs."""
    for y in (top, bottom):
        f.rod(x, y, -.1, x, y, depth, r * 1.15, 11, n=6)
    f.rod(x, top, depth, x, bottom, depth, r, metal)


def _keyhole(f, x, y, radius, depth):
    f.disc(x, y, radius, -.1, depth, 2, 10, n=8)
    f.box(x - radius * .18, y - radius * .59,
          x + radius * .18, y + radius * .59, depth, depth + .1, 10)


def _classroom(f):
    # Xinyuan's locked panels use a right pivot and a left-hand lever.
    # The timetable, worn timber and existing kick-plate scratches stay visible.
    f.frame(54, 55, 328, 229, 8, -.1, 1.07, 2, 11)
    f.box(26, 487, 359, 493, -.1, .48, 1, 11)
    for y in (59, 398, 506):
        f.box(362, y, 371, y + 43, -.1, .64, 11, 10)
        f.rod(369, y + 3, 1, 369, y + 40, 1, .86, 2, n=6)
        f.rod(369, y + 19, 1, 369, y + 24, 1, .98, 11, n=6)
    f.box(53, 268, 78, 346, -.1, .86, 1, 10)
    f.disc(66, 290, 10, .86, 1.38, 11, 10)
    f.rod(66, 290, 1.38, 66, 290, 3.62, 1.02, 2)
    f.rod(62, 290, 3.62, 124, 290, 3.62, 1.27, 15)
    f.rod(124, 290, 3.62, 124, 290, 2.25, 1.1, 2)
    f.disc(66, 325, 6, .86, 1.12, 22, 4, n=8)
    f.box(65, 321, 67, 329, 1.12, 1.24, 10)


def _fire(f):
    f.box(126, 6, 129, 252, -.1, .83, 11, 10)
    for a in (6, 128):
        f.frame(a + 34, 28, a + 86, 105, 3, -.1, 1.24, 1, 10)
        for x in (a + 18, a + 101):
            f.box(x - 5, 124, x + 5, 141, -.1, 2.56, 11, 10)
        f.box(a + 13, 129, a + 106, 135, 2.56, 3.73, 2, 11)
        f.box(a + 4, 212, a + 116, 252, -.1, .36, 1, 11)


def _lobby(f, m):
    if m == 'so_unit':
        # A pressed intercom and a shallow grille on the residential gate.
        f.box(225, 86, 246, 131, -.1, 1.08, 11, 10)
        f.box(229, 91, 241, 103, 1.08, 1.34, 9)
        for y in (108, 113, 118, 123):
            f.box(229, y, 241, y + 2, 1.08, 1.44, 2)
        for x in (111, 128):
            _pull(f, x, 123, 168, .93, 3.05)
        for x in (34, 124):
            f.frame(x, 44, x + 84, 244, 5, -.1, .82, 3, 4)
            f.box(x + 6, 184, x + 78, 190, -.1, 1.1, 1, 4)
    elif m == 'ws_recess':
        for x in (233.5, 285.5):
            _pull(f, x, 267, 363, 1.03, 3.6, 6)
        f.box(252, 130, 260, 448, -.1, 1.4, 11, 10)
    elif m == 'east_shopdoor':
        for a, x in ((1, 225), (256, 288)):
            for u in (a + 18, a + 129):
                f.frame(u, 24, u + 104, 121, 4, -.1, .87, 2, 11)
            f.box(x - 6, 113, x + 6, 161, -.1, 1, 4, 10)
            _pull(f, x, 116, 158, 1.08, 3.9, 22)
    elif m == 'ws_hangar':
        # One inset service leaf and two sliding steel panels.
        f.box(135, 182, 156, 189, -.1, .75, 4, 10)
        f.rod(151, 185, .75, 151, 185, 2.62, 1.23, 11)
        f.rod(136, 185, 2.62, 152, 185, 2.62, 1.32, 2)
        for x in (500, 518):
            _pull(f, x, 116, 154, 1.4, 3.4)
    elif m in ('rs_slats', 'rs_slats_old'):
        for x in (89, 385):
            f.frame(x, 188, x + 39, 201, 2, -.1, .75, 1, 10)
            f.rod(x + 1, 195, .81, x + 38, 195, .81, .79, 2, n=6)
    else:
        home = m == 'rs_lobby'
        if home:
            f.box(16, 128, 56, 228, -.1, 1.12, 11, 10)
            f.disc(36, 147, 11, 1.12, 1.64, 0, 8)
            for i in range(4):
                f.box(23, 174 + i * 11, 49, 180 + i * 11, 1.12, 1.51, 1)
            for x in (40, 359):
                f.box(x, 106, x + 110, 122, -.1, 1.82, 11, 10)
                f.rod(x + 16, 119, 1.7, x + 44, 144, 3, .69, 1, n=6)
                f.rod(x + 44, 144, 3, x + 88, 122, 1.7, .69, 1, n=6)
        y = 296 if home else 148
        for x in ((223, 289) if home else (237, 275)):
            _pull(f, x, y - 47, y + 43, 1.07, 3.4)


def _drawers(f, m):
    if m == 'lv_twincup':
        for x in (227, 277):
            for y in (81, 210):
                f.box(x - 10, y, x + 10, y + 35, -.1, .32, 4, 10)
                f.box(x - 7, y + 3, x + 6, y + 10, .32, 1.22, 2, 11)
                # The upper retaining lip covers the top lock impression.
                if y == 210:
                    _keyhole(f, x, y + 51, 5, .62)
        f.box(251, 8, 258, 489, -.1, .58, 28, 29)
    elif m == 'lv_wardrobe':
        # The checkpoint cabinets already have standing pulls and a grille.
        if f.w >= 30:
            return
        for y in (65, 284, 475):
            f.box(85, y - 5, 110, y + 5, -.1, .25, 0)
            f.box(88, y - 4, 108, y, .25, 1.07, 2, 11)
        for y in (124, 435):
            f.box(7, y - 3, 121, y, -.1, .59, 20, 29)
    elif m == 'lv_drawers':
        # Full-width headboards close off the small balcony-side chests.
        if abs(f.w - 39) < .5 and abs(f.h - 30) < .5:
            return
        # The small pedestals sit just behind the rungs of the loft ladder.
        depth = .74 if f.w < 24 else 1.2
        f.box(85, 60, 110, 70, -.1, .28, 0)
        f.box(88, 61, 108, 64, .28, depth, 2, 11)
    else:
        if abs(f.w - 184) < .5 and abs(f.h - 33) < .5:
            return  # zhuyuan_detail already fitted the towel rail
        for x in range(7, 732, 240):
            for y in (7, 145):
                f.box(x + 56, y + 53, x + 184, y + 91, -.1, .29, 14, 0)
                f.box(x + 54, y + 49, x + 185, y + 65, .29, 1.55, 2, 11)
                f.frame(x + 66, y + 13, x + 174, y + 43, 4, -.1, .53, 11, 10)


def _lockers(f):
    for x in (2, 172, 342):
        f.box(x + 119, 221, x + 148, 306, -.1, .27, 14, 10)
        _pull(f, x + 125, 235, 291, .71, 1.22)
        _keyhole(f, x + 133, 335, 11, .64)
        # The last two rows of vents on the long F-block banks turn
        # behind a column. Only the pull and lock are clear of its return.
        if x == 342 and abs(f.w - 176) < 1:
            continue
        f.frame(x + 35, 123, x + 132, 161, 5, -.1, .49, 1, 10)
        for y in (48, 405):
            for dy in (0, 44):
                f.box(x + 34, y + dy - 3, x + 134, y + dy, -.1, .61, 7, 11)


def _boxes(f, small):
    # Lock barrels only. A tiny circle on a mailbox must not turn into a
    # second knob the size of the address strip on narrow archive shelves.
    if small:
        for i in range(5):
            for j in range(7):
                f.disc(42 + 50 * i, 25 + 36 * j, 2.6, -.1, .53, 11, 10, n=6)
    elif f.w > 80:
        for i in range(6):
            for j in range(6):
                if (i, j) in ((4, 3), (1, 2)):
                    continue  # blown-out mailbox with no door
                f.disc(71.5 + i * 84, 19.5 + j * 41, 6, -.1, .74, 1, 10, n=6)


# Heights and spine finishes of the three fixed living_art desk paintings.
# The bare end of a half-filled shelf is deliberately left empty.
_SPINES = (
    ((45,27,21,32,38,37,16,46,15,42,23,24,21,13,18,34,44,24),
     (7,8,8,1,9,1,1,8,1,4,1,8,9,1,8,8,8,9)),
    ((31,36,25,30,22,20,30), (7,1,1,1,4,4,1)),
    ((41,22,30,35,22,40,14,25,41,18,38,21,39),
     (7,8,1,9,1,1,9,8,8,4,8,8,9)),
)


def _cubby(f, m):
    heights, colours = _SPINES[int(m[-1])]
    f.box(4, 94, 508, 105, -.1, 3.02, 20, 29)
    for i, (y, tone) in enumerate(zip(heights, colours)):
        x = 19 + i * 24
        depth = (1.13, 1.91, 1.66, 2.54, 1.89)[i % 5]
        paint = {8: 20, 7: 24, 1: 26, 4: 28}.get(tone, tone)
        f.box(x, y, x + 20, 94, -.1, depth, paint, 29)
        if i % 3 != 1:
            f.box(x + 2, y + 8, x + 18, y + 12, depth, depth + .09, 12)


def draw(f, m):
    if m.startswith('xydoor_'):
        _classroom(f)
    elif m == 'lv_firedoor':
        _fire(f)
    elif m in ('lv_wardrobe', 'lv_twincup', 'lv_drawers', 'locker__drawers'):
        _drawers(f, m)
    elif m.startswith('locker'):
        _lockers(f)
    elif m in ('lv_boxes', 'nr_boxwall'):
        _boxes(f, m == 'lv_boxes')
    elif m == 'hp_chute':
        # Leave the existing steel lip beneath the deposit slot in place.
        f.frame(22, 317, 362, 662, 6, -.1, .51, 7, 11)
        f.disc(323, 465, 16, -.1, 1.04, 11, 10)
        f.disc(323, 465, 12, 1.04, 1.23, 2, 1)
        f.box(321, 456, 325, 474, 1.23, 1.38, 10)
    elif m.startswith('lv_cubby'):
        _cubby(f, m)
    elif m in SHAPES:
        _lobby(f, m)
