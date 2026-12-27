"""Openings in fitted residential sheets, in the original wall's coordinates.

Use the unsplit face for W, b and t. A cut through a wall clips its texture,
so the caller must discard incomplete openings after projecting the results.
Tiled diagonal facets have their own world-space phase and aren't fit sheets.
"""
import re


# south_art.bays(levels, variant, cols, width, height), before resampling.
_BAYS = {
    'so_flat':       (11, 'south',    7, 1024, 2048),
    'so_corridor':   (11, 'north',    7, 1024, 2048),
    'es_north':      (11, 'north',    7, 1024, 2048),
    'es_north2':     (11, 'north',    7, 1024, 2048),
    'es_a3':         (10, 'north',    7, 1024, 2048),
    'so_end7':       ( 7, 'bookend',  1,  128, 1024),
    'so_end11':      (11, 'bookend',  1,  128, 2048),
    'so_upper_n':    ( 7, 'north',    7, 1024, 1024),
    'so_upper_s':    ( 7, 'south',    7, 1024, 1024),
    'so_teacher':    (17, 'tower',    7, 1024, 2048),
    'so_tower_slot': (17, 'tower',    3,  256, 2048),
    'so_school':     ( 3, 'office',   7, 1024,  512),
    'so_semi':       ( 3, 'semi',     7, 1024,  512),
    'so_anx_header': ( 1, 'semi',     5,  512,  128),
    'so_lab_base':   ( 2, 'lab',      7, 1024,  512),
}

_OLD = re.compile(r'lv_(old|grad|tower)([123])b?')
_DISTRICT = re.compile(r'er_(?:bamboo|ding|haitang|tower)-(old|grad|tower)_([123])_[0-9]+')


def _dorm(style, rows):
    """living_art.field and elevations._district share one 1024 × 256n grid."""
    width = {'old': 173, 'grad': 163, 'tower': 225}[style]
    kind = 'highrise' if style == 'tower' else 'dorm'
    # The opaque apron covers part of the outer frame on graduate halls.
    bottom = 177 if style == 'grad' else 215
    for row in reversed(range(rows)):
        y = row * 256
        for j in range(4):
            x = j * 256
            left = x + (235 - width if j % 2 else 21)
            main = left, left + width, y + 19, y + bottom, kind
            if style == 'tower':
                yield main
                continue
            mid = x + (28 if j % 2 else 228)
            wash = mid - 18, mid + 18, y + 48, y + 186, 'wash'
            yield from ((wash, main) if j % 2 else (main, wash))


def _flats(rows, variant, cols, width, height):
    # Mirror the two rounds in south_art.bays. On 17-storey faces a small
    # error per storey is noticeable at the upper end of the stair lights.
    dx, dy = width / cols, height / rows
    for row in reversed(range(rows)):
        top = round(row * dy) + round(dy * (.05 if variant == 'lab' else .18))
        low = round((row + 1) * dy)
        for j in range(cols):
            l, r = round(j * dx), round((j + 1) * dx)
            if variant == 'bookend':
                # Stair glazing occupies the outer part of a blind gable.
                yield l + round(.48 * dx), r - round(.12 * dx), top, low - round(.22 * dy), 'stair'
            elif variant == 'south' and j in (0, 3, 6):
                yield l + round(.06 * dx), r - round(.05 * dx), top, low - round(.12 * dy), 'balcony'
            else:
                kind = 'class' if variant in ('office', 'semi', 'lab') else 'flat'
                yield l + round(.19 * dx), r - round(.21 * dx), top, low - round(.22 * dy), kind


def _oriels(m, width):
    for row in reversed(range(11)):
        if m.startswith('so_'):
            # south_art._balconies, on the wings still using the old sheet.
            a, b = round(row * 2048 / 11), round((row + 1) * 2048 / 11)
            yield 4, 123, a + int((b - a) * .13), b - int((b - a) * .19), 'bay'
        else:
            # south_estate._oriel: corner returns have their own narrow UVs.
            y = row * 248
            yield 3, width - 5, y + 18, y + (189 if 'blue' in m else 177), 'bay'


def spans(m, W, b, t):
    """Yield (left, right, sill, head, kind) in HU, seen from outside.

    The caller supplies the material key without xdu/. Horizontal distances
    are measured rightward from the wall's left edge. Z is absolute. Keep
    fractional positions until projection to avoid a bias on mirrored walls.
    """
    if W < 16 or t - b < 36:
        return
    match = _OLD.fullmatch(m) or _DISTRICT.fullmatch(m)
    if match:
        rows = int(match[2])
        width, height = 1024, rows * 256
        lights = _dorm(match[1], rows)
    elif m == 'lv_stair':
        width = height = 256
        lights = ((4, 251, 5, 250, 'stair'),)
    elif m in _BAYS:
        width, height = _BAYS[m][-2:]
        lights = _flats(*_BAYS[m])
    elif m in ('so_projecting', 'so_recess_bay'):
        width, height = 128, 2048
        lights = _oriels(m, width)
    elif m in ('es_blue0', 'es_blue1', 'es_jade0', 'es_jade1', 'es_blue_side', 'es_jade_side'):
        width, height = (74 if m.endswith('_side') else 202), 11 * 248
        lights = _oriels(m, width)
    else:
        return
    dx, dz = W / width, (t - b) / height
    for left, right, top, bottom, kind in lights:
        # Exclude thin returns and sheets stretched across an entire hall.
        # A single stair light should not become a 420-HU picture window.
        min_width = 10.5 if kind == 'wash' else 22
        if not min_width <= (right - left) * dx <= 240 or not 36 <= (bottom - top) * dz <= 190:
            continue
        yield left * dx, right * dx, t - bottom * dz, t - top * dz, kind
