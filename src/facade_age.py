"""Weather the six original two-storey facade tiles in linear image coordinates.

Coordinates follow materials.facade and districts.exteriors. A tile can be
used at any elevation, so damp staining terminates on ledges and slab edges.
"""
import numpy as np
from PIL import Image, ImageFilter


# Seed, bay pitch, left jamb, head, sill relative to one 256 px storey.
_BAYS = {
    'residence': (318, 128, 14, 55, 174),
    'faculty': (523, 128, 14, 48, 182),
    'campus': (736, 256, 40, 49, 188),
    'windows': (395, 256, 14, 39, 198),
    'balconies': (719, 256, 14, 43, 198),
    'glazing': (872, 256, 6, 11, 227),
}


def _field(rng, nx, ny):
    """Periodic value noise. The left and right edges may meet mid-wall."""
    a = rng.standard_normal((ny, nx), dtype=np.float32)
    # Pad two samples on each side for the bicubic interpolation kernel.
    return np.asarray(Image.fromarray(np.pad(a, 2, mode='wrap')).resize(
        (512, 512), Image.Resampling.BICUBIC, box=(2, 2, nx+2, ny+2)))


def _fade(dist, width):
    return np.exp(-np.abs(dist) / width)


def _tile(image, seed, pitch, jamb, head, sill, name):
    rng = np.random.default_rng(seed)
    y, x = np.indices((512, 512), dtype=np.float32)
    row = y % 256
    col = x % pitch
    left = col - jamb
    right = pitch - 14 - col
    if name == 'glazing':
        right += 8
    top = row - head
    foot = sill - row
    edge = np.minimum(left, right)
    frame = (edge >= -6) & (top >= -9) & (foot >= -14)
    pane = (edge >= 3) & (top >= 4) & (foot >= 4)
    gallery = name == 'balconies'
    if gallery:
        pane &= row < 177
    original = np.asarray(image, dtype=np.float32)
    src = original.copy()
    # Sparse amber panes drive the preview's window lights. Keep that colour
    # distinction while taking saturation out of the sun-faded masonry.
    warm = pane & (src[..., 0] > 1.12 * src[..., 1]) & (src[..., 1] > 1.24 * src[..., 2])
    large = _field(rng, 10, 7)
    grit = _field(rng, 112, 79)
    mineral = _field(rng, 45, 22)
    seep = _field(rng, 186, 9)
    grain = rng.standard_normal((512, 512), dtype=np.float32)
    # Soften the old hard-edged painted streaks outside the recessed openings.
    soft = np.asarray(image.filter(ImageFilter.GaussianBlur(1.3)), dtype=np.float32)
    streak = ~frame & ((np.abs(edge+5) < 9) | (row < head-10))
    src[streak] = src[streak] * .42 + soft[streak] * .58

    # Ambient occlusion on jambs, lintel, transom, sill and its underside.
    shade = np.full_like(y, .94)
    shade -= .19 * _fade(row-13, 9) * (row >= 13)
    shade -= .14 * _fade(edge+6, 5) * (top > -9) * (foot > -16)
    if not gallery:
        shade -= .31 * _fade(foot+14, 10) * (foot < -12) * (edge > -9)
    shade -= .16 * _fade(top+7, 6) * (edge > -7)
    inside = (.41 * _fade(top-4, 14) + .25 * _fade(left-3, 9)
              + .16 * _fade(right-3, 8) + .21 * _fade(foot-4, 11)
              + .23 * _fade(top-53, 7) * (top > 51))
    shade -= inside * pane
    shade += .10 * (right < 0) * (right >= -4) * (top > -5) * (foot > 0)
    shade += .15 * (foot < 0) * (foot >= -3) * (edge > -6)
    # Deposits below weeps, wet courses and irregular algae along the plinth.
    wet = np.clip(.57 + .22*mineral + .16*seep + .10*grit, .03, 1.0)
    flow = _fade(edge+5, 6) * (foot < -8) * _fade(foot+8, 42)
    dirt = wet * (.42*flow + .29*_fade(row-253, 17) + .18*_fade(row-14, 31))
    if pitch == 128:
        # Condensers occupy only three bays. Runoff starts at each steel foot,
        # with a wider damp stain below the right-hand drain connection.
        ac = ((x//128 + y//256) % 3 == 1)
        u = col - jamb - 10
        v = row - sill - 6
        housing = ac & (u >= 0) & (u <= 62) & (v >= 0) & (v <= 39)
        shade[housing] = .90
        shade -= .22 * ac * (v > 39) * _fade(v-40, 6) * (u > -5) * (u < 68)
        shade -= .21 * ac * (u > 62) * _fade(u-62, 4) * (v > 2) * (v < 43)
        shade -= .19 * ac * (u > 39) * (u < 44) * (v > 1) * (v < 38)
        shade -= .18 * _fade(x-265, 7) * (x > 264)
        drip = _fade(u-8, 3) + _fade(u-51, 4) + .53*_fade(u-62, 7)
        dirt += ac * drip * (v > 39) * (.45+.55*wet) * _fade(v-40, 29) * .68
        dirt[housing] *= .1
    if gallery:
        # Projecting guardrails throw thin shadows on the recessed wall.
        bars = (row >= 143) & (row < 222)
        shade -= .28 * _fade(row-149, 5) + .12 * _fade(row-218, 10)
        shade -= .26 * bars * _fade((x-2) % 14 - 5, 2)
        shade += .24 * bars * ((x-2) % 14 == 0)
        shade += .23 * (row == 141) + .13 * (row == 222)
        dirt += .25 * _fade(row-221, 13) * wet
    shade += .034*large + .025*mineral + .017*grit
    shade = np.clip(shade - dirt, .24, 1.16)
    grey = src.mean(axis=2, keepdims=True)
    src += (grey-src) * np.where(warm, 0, np.where(pane, .13, .23))[..., None]
    src *= shade[..., None]
    src -= dirt[..., None] * np.array([10, 4, 5], dtype=np.float32)

    # Distant tree line reflected across adjacent lites. Sashes, opaque fabric,
    # metalwork and the light inside each room remain in front of the reflection.
    glass = pane & ~warm & (src[..., 2] > src[..., 0] + 6)
    glass &= (top < 46) | (top > 53)
    height = .60 * (sill-head) + 11*_field(rng, 14, 2) + 6*mineral + 2*grit
    crowns = np.clip((top-height)/7, 0, 1)
    sky = 1 - np.clip(top/(sill-head), 0, 1)
    mist = (sky * (10 + 3*large + 2*seep) - crowns*(8 + 2*grit))
    src += (mist * glass)[..., None] * np.array([.65, .90, 1.0], dtype=np.float32)
    if name in ('campus', 'windows'):
        # A slack lift cord gives the last few slats a different slope. Keep
        # them behind the sash and clear of the original cracked pane.
        px = x-(296 if name == 'campus' else 14)
        py = top - 53
        bay = (y >= 256) & (px > 4) & (px < 100) & (py > 0) & (edge > 4)
        bend = np.clip((py-21)/17, 0, 1) * (px*.11 - .0011*(px-48)**2)
        slat = py - bend
        cloth = bay & glass & (slat < 39)
        highlight = np.where(slat%5 < 1.5, 1.24, .79)
        highlight *= np.where((np.abs(px-11) < 1) | (np.abs(px-87) < 1), .58, 1.)
        src[cloth] = .37*src[cloth] + (highlight[cloth, None] * [35, 41, 39])
    if name == 'residence':
        # Thin half-drawn mosquito net in the quieter upper-right bay.
        fold = x + 1.9*np.sin(top*.045) + .047*top
        net = (x > 398) & (fold < 432 + 4*np.sin(top*.06)) & (y < 256)
        net &= glass & (top > 53) & (foot > 27)
        thread = .31 + .10*np.cos(fold*.73) + .05*np.cos(fold*2.9)
        src[net] += thread[net, None] * ([129, 131, 119] - src[net])
    # Independent exposure at each bay and light falloff behind dirty glass.
    gain = rng.uniform(.77, 1.13, (2, 512//pitch))[y.astype(int)//256, x.astype(int)//pitch]
    src *= np.where(pane, gain, 1)[..., None]
    src += (grain * 2.1 + grit * 1.3)[..., None]
    # A lit room is behind the projecting sill. Bounce light compensates for
    # most of the AO there, preserving the amber islands at night.
    src[warm] = original[warm]*.88 + src[warm]*.12
    # Keep non-emissive masonry clear of the preview shader's chroma threshold.
    src[..., 2] = np.where(warm, src[..., 2], np.maximum(src[..., 2], np.ceil(.89 * src[..., 1])))
    return Image.fromarray(np.clip(src, 0, 255).astype(np.uint8))


def apply(textures):
    """Update generated RGB tiles in place before asset names are prefixed."""
    for name, layout in _BAYS.items():
        image = textures.get(name)
        if image is not None and image.mode == 'RGB' and image.size == (512, 512):
            textures[name] = _tile(image, *layout, name)
