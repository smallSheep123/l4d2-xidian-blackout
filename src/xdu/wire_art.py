"""Original chain link, welded cage and woven sports nets.

The wire is drawn in Hammer units. A post on the road roll is at the seam,
on the same centre line as the uprights in barrier_details. Gates and the
short screens already have solid frames, so those tiles have no painted one.
"""
from math import tau

import numpy as np
from PIL import Image


MESH = frozenset(('scare_rd_wire', 'scare_net', 'scare_so_mesh',
                  'scare_goalnet', 'scare_access_wing'))
CUTOFF = .44


def _wrap(x):
    return x - np.floor(x + .5)


def _unit(x):
    return np.clip(x, 0, 1)


def _pattern(size, width, height, columns, rows, colour, radius, seed,
             *, road=False, welded=False, rope=False):
    """Shade two bent strands at each link, including both lips of the twist."""
    # Periodic coordinates keep even half-cut rolls in phase. Measure signed
    # distances in world units so the round highlights follow the pitch.
    u = (np.arange(size, dtype='f') + .5)[None, :] / size
    v = u.T
    x, y = width * u, height * v
    rng = np.random.default_rng(seed)
    def noise(cells):
        grid = rng.random((cells, cells), dtype=np.float32) - .5
        # A wrapped border avoids a hard step in the patina on the join.
        return np.asarray(Image.fromarray(np.pad(grid, 1, mode='wrap')).resize(
            (size, size), Image.Resampling.BICUBIC, box=(1, 1, cells + 1, cells + 1)))

    stain = noise(12)
    freckle = noise(size // 8)
    dust = rng.random((size, size), dtype=np.float32) - .5
    weather = stain * 21 + freckle * 19 + dust * 14
    rust = _unit((stain + .65 * freckle + .27 * dust - .47) * 4)
    if rope:
        rust *= 0

    # Small bows between fixings. Joints are locked to one another instead
    # of adding arbitrary jitter to every diamond.
    a = u * columns + .049 * np.sin(tau * (u * 2 + v * 3)) + .022 * np.sin(tau * (u * 5 - v * 8))
    b = v * rows + .064 * np.sin(tau * (u * 2 - v)) + .029 * np.sin(tau * (u * 6 + v * 4))
    if road or welded:
        b -= .13 * np.sin(tau * u) ** 2
    dx, dy = width / columns, height / rows
    if welded:
        # The green court enclosure uses welded square mesh. One wire lies
        # across the other and casts a fine contact shadow at each weld.
        first = _wrap(a) * dx
        second = _wrap(b) * dy
        top = True
        aa = width / size
        joint = np.exp(-2 * (first * first + second * second))
    else:
        # A rounded triangular wave traces one loop. Each strand hooks
        # *past* its neighbour and returns. Exchange depth across the eyelet.
        t = _wrap(b)
        d = np.abs(t)
        corner = .0004 if rope else .0016
        bow = np.sqrt(d * d + corner)
        back = np.sqrt((.5 - d) ** 2 + corner)
        slope = .51 if rope else .61
        side = slope * (bow - back)
        m = slope * (d / bow + (.5 - d) / back) * dx / dy
        scale = 1 / np.sqrt(1 + m * m)
        first = _wrap(a - .25 - side) * dx * scale
        second = _wrap(a - .75 + side) * dx * scale
        aa = np.sqrt(width ** 2 + (m * height) ** 2) * scale / size
        top = t > 0
        joint = np.exp(-((np.minimum(d, .5 - d) * 11) ** 2))
    rad = radius * (1 + .19 * joint + .05 * freckle)
    def strand(distance):
        coverage = _unit(.5 + (rad - np.abs(distance)) / aa)
        normal = np.clip(distance / rad, -1, 1)
        light = 16 - 36 * normal ** 2 - 20 * normal
        light += (31 if rope else 55) * np.exp(-((normal + .34) * 4.8) ** 2)
        return coverage, light
    cover_a, shine_a = strand(first)
    cover_b, shine_b = strand(second)
    cover = cover_a + cover_b * (1 - cover_a)
    # Model the shadow on the lower strand only, never across a clear hole.
    lower = np.where(top, second, first)
    shade = 38 * np.exp(-((lower - radius) / (.51 if rope else .40)) ** 2)
    weight = np.where(top, cover_b, cover_a)
    light = (np.where(top, shine_b, shine_a) * weight +
             (np.where(top, shine_a, shine_b) - shade) * (cover - weight))
    light /= np.maximum(.005, cover)
    tone = light + weather
    tones = np.empty((size, size, 4), dtype='f')
    for k, c in enumerate(colour):
        tones[:, :, k] = c + tone + (20, -30, -48)[k] * rust
    tones[:, :, 3] = cover * 255

    if road or welded:
        # Rolled pipe with clamps, dark underside and oxidised bolt heads.
        # Registration on road panels follows the two existing solid rails.
        sx = _wrap(u * (2 if welded else 1)) * (width / (2 if welded else 1))
        if road:
            sy = np.where(v < .48, v - .04, v - .929) * height
            tones[:, :, 3] *= (v >= .04) & (v <= .929)
        else:
            sy = _wrap(v * 2) * (height / 2)
        sy = np.broadcast_to(sy, (size, size))
        sx = np.broadcast_to(sx, (size, size))
        def metal(mask, q, delta=0):
            glint = 43 * np.exp(-((q + .4) * 6) ** 2)
            value = 12 - 34 * q * q - 22 * q + glint + delta + weather
            for k, c in enumerate((71, 85, 83) if road else (48, 94, 80)):
                tones[:, :, k][mask] = (c + value + (28, -29, -49)[k] * rust)[mask]
            tones[:, :, 3][mask] = 255
        metal(abs(sy) < 1.36, sy / 1.36)
        metal(abs(sx) < 2.06, sx / 2.06)
        band = _wrap(v * (5 if road else 8) - .23) * (height / (5 if road else 8))
        metal((abs(sx) < 2.55) & (abs(band) < .92), band / .92, 17)
        metal((abs(sx) < 2.9) & (abs(sy) < 1.65), sy / 1.65, 5)
        metal(sx * sx + sy * sy < .74, sy / .87, 21)
    tones[:, :, :3] = np.clip(tones[:, :, :3], 25, 239)
    return Image.fromarray(np.rint(tones).astype(np.uint8))


def roadside():
    return _pattern(1024, 192, 128, 27, 15, (106, 112, 109), .183, 91, road=True)


def wing():
    return _pattern(512, 96, 96, 14, 12, (108, 122, 125), .19, 31)


def court():
    return _pattern(1024, 256, 256, 36, 32, (63, 106, 92), .225, 253, welded=True)


def sports(net=False):
    if net:
        return _pattern(512, 256, 256, 21, 19, (172, 167, 145), .335, 84, rope=True)
    return _pattern(1024, 256, 256, 37, 31, (64, 102, 88), .204, 500)


def mipmaps(image,key):
    """Aperture-preserving cutouts, down to the final 1x1 sample.

    Filter colour by wire coverage. The old generic lettering threshold made
    the averaged holes opaque at distance. Retain the thicker pipes after
    subpixel wires have faded, with no arbitrary dots on the coarse levels.
    """
    # At 1/4 resolution the thin wires are about half a texel across.
    # Compensate only this short range for the extra bilinear blur at draw
    # time. Never pass the compensated alpha on to the next filter kernel.
    strength = {'scare_rd_wire': .61, 'scare_access_wing': .58,
                'scare_goalnet': .34, 'scare_net': .79, 'scare_so_mesh': .72}[key]
    yield image
    level = 0
    while image.width > 1:
        level += 1
        # PIL downsamples RGBA as premultiplied colour. Restore a neutral
        # fringe in vacant pixels before bilinear / anisotropic filtering.
        image = image.resize((image.width // 2, image.height // 2), Image.Resampling.BOX)
        data = np.array(image)
        data[data[:, :, 3] == 0, :3] = (90, 103, 98)
        gain = {1: .24 * strength, 2: strength, 3: .4 * strength}.get(level, 0)
        if image.width <= 32:
            gain = -.2
        if gain:
            alpha = data[:, :, 3].astype('f')
            data[:, :, 3] = np.rint(alpha * (1 + gain * (1 - alpha / 255)))
        yield Image.fromarray(data)
