"""Original checkpoint paint: wire glass, scuffed roller, chalk and shift slips."""
from math import hypot
from random import Random

from PIL import Image, ImageDraw, ImageFont
from materials import FONT, age, canvas, label


def _chalk(draw, line, width, rng, colour):
    """A dry, worn stick leaves gaps lengthwise and chips at both ends."""
    for (x, y), (u, v) in zip(line, line[1:]):
        n = max(2, round(hypot(x-u, y-v) / 3))
        dx, dy = (u-x)/n, (v-y)/n
        for _ in range(width*2):
            a = x + rng.gauss(0, width*.22)
            b = y + rng.gauss(0, width*.22)
            start, stop = rng.randrange(-3, 4), n+rng.randrange(-3, 4)
            for i in range(start, stop, 5):
                if rng.random() > .82:
                    continue
                draw.line((a+i*dx, b+i*dy, a+(i+5)*dx+.7, b+(i+5)*dy-.7),
                          colour, rng.randrange(1, 4))


def _chips(im, rng, count):
    d = ImageDraw.Draw(im)
    for _ in range(count):
        x, y = rng.randrange(im.width), rng.randrange(im.height)
        d.line((x, y, x+rng.randrange(1, 5), y-1), (0, 0, 0, 0), rng.randrange(1, 4))
    return im


def _refuge(soot=False):
    rng = Random(41 if soot else 95)
    im = Image.new('RGBA', (512, 512))
    d = ImageDraw.Draw(im)
    # A slate roof sketched in two passes, four survivors below it.
    chalk = (65,51,42,255) if soot else (214,206,179,255)
    _chalk(d, [(47, 231), (255, 68), (459, 218)], 40, rng, chalk)
    _chalk(d, [(117, 213), (123, 411), (401, 399), (394, 206)], 39, rng, chalk)
    for i, xx in enumerate((183, 236, 284, 334)):
        _chalk(d, [(xx+8, 247-i%2*22), (xx-5, 344-i*3)], 25, rng, chalk)
    for x, y in ((98, 213), (409, 381), (315, 409), (49, 235), (218, 381)):
        d.line((x, y, x+2, y+rng.randrange(18, 62)), chalk, 4)
    return _chips(im, rng, 2950)


def _hand(im, text, xy, h, colour, rng):
    from .mural import Pen
    p=Pen(rng.randint(1,9999),im.width,im.height)
    p.row(xy[0]-h*.45,xy[1],text,h,colour,0,2.1,round(h*len(text)*1.05))
    marks=p.canvas.resize(im.size,Image.Resampling.LANCZOS)
    im.paste(marks,(0,0),marks)


def _tally(index):
    im = Image.new('RGBA', (1024, 256))
    d = ImageDraw.Draw(im)
    rng = Random(169+index)
    ink = (74, 50, 46, 255)
    # Layered counting marks and a warning, not a mission objective.
    text, count = {2: ('门外还有个人', 1), 5: ('它也学会敲门了', 2),
                   9: ('那天没人在敲门', 4), 13: ('刚才是谁开的门', 6)}[index]
    for j, x in enumerate((63, 174, 279)):
        for y in (59, 134)[:max(0, min(2, count-j*2))]:
            for a, b, u, v in ((0, 0, 61, -3), (30, 2, 28, 53), (30, 24, 57, 22),
                               (9, 17, 11, 52), (-3, 54, 64, 49)):
                _chalk(d, [(x+a+rng.randint(-3, 3), y+b), (x+u, y+v)], 8, rng, ink)
    _hand(im, text, (462, 150), 71, ink, rng)
    _chalk(d, [(645, 206), (886, 189)], 7, rng, (107, 56, 36, 255))
    im.putalpha(im.getchannel('A').point(lambda x: 255 if x >= 82 else 0))
    return _chips(im, rng, 3400)


def _breaker():
    im, d = canvas('#6b7371')
    d.rectangle((4, 4, 252, 252), '#a0a39b', outline='#3b4246', width=5)
    d.line((14, 242, 14, 14, 242, 14), '#c3c2ab', 4)
    d.rectangle((33, 31, 225, 113), '#242f36', outline='#676961', width=6)
    for i in range(6):
        x = 52+25*i
        d.rectangle((x, 43, x+24, 99), '#d5d5cb', outline='#8b877a', width=2)
        d.ellipse((x+9, 48, x+15, 55), '#30353a')
        d.rectangle((x+3, 65, x+21, 81), '#4f5656')
        y = 75 if i in (0, 2, 3, 5) else 64
        d.rectangle((x+2, y, x+22, y+9), '#283b44' if i else '#954936')
        d.line((x+5, y+1, x+19, y+1), '#8b9391')
    d.rectangle((34, 118, 219, 142), '#d1c9aa')
    label(d, (126, 129), '照明    插座    备用', 168, 18, '#343e46')
    d.polygon(((124, 155), (82, 219), (166, 219)), '#d7b441', outline='#252e2e', width=4)
    d.polygon(((128, 168), (109, 198), (126, 192), (117, 212),
               (142, 183), (123, 187)), '#2c2d33')
    d.ellipse((207, 173, 235, 201), '#636961', outline='#434446', width=4)
    d.line((216, 188, 226, 188), '#1c1e20', 4)
    return age(im, .96)


def _privacy():
    rng = Random(161)
    im, d = canvas('#263234', 512, 128)
    for panel, col in enumerate(('#485d63', '#53686b', '#758585', '#53656a')):
        x = panel*126+4
        d.rectangle((x, 5, x+125, 121), '#909591')
        d.rectangle((x+5, 10, x+121, 119), '#293539')
        d.rectangle((x+7, 14, x+118, 115), col)
        d.rectangle((x+8, 15, x+117, 32), '#465254')
        mist = ImageDraw.Draw(im, 'RGBA')
        for _ in range(42):
            a = rng.randint(x+9, x+113)
            mist.line((a, 16, a+rng.randint(-2, 2), rng.randint(30, 115)),
                      (32, 34, 42, rng.randint(10, 68)), rng.randint(1, 6))
        for offset in range(0, 215, 12):
            x1, x2 = max(0, offset-100), min(110, offset)
            if x2 <= x1:
                continue
            for sign in (-1, 1):
                y = 115 if sign < 0 else 15
                mist.line((x+8+x1, y+sign*(offset-x1), x+8+x2, y+sign*(offset-x2)),
                          (24, 36, 40, 80))
        d.line((x, 122, x+123, 122), '#b9b9a4')
    d.line((257, 20, 313, 59, 300, 89, 344, 119), '#252d2f', 2)
    d.line((313, 59, 327, 44, 367, 32), '#94a09b')
    d.line((313, 59, 327, 77, 368, 71), '#a4aba5')
    for x in range(36, 511, 63):
        d.rectangle((x-4, 3, x+3, 123), '#252e31')
        d.line((x, 6, x, 122), '#625d54', 2)
    return age(im, .75)


def _roller():
    rng = Random(200)
    im, d = canvas('#403f38', 256, 512)
    for y in range(3, 499, 18):
        d.rectangle((7, y, 249, y+15), '#677372')
        d.line((7, y+2, 248, y+2), '#9ba49a', 2)
        d.line((8, y+13, 249, y+13), '#545953', 3)
    for x in (8, 238):
        d.rectangle((x, 3, x+10, 501), '#353e3f', outline='#828477')
        for y in range(25, 480, 63):
            d.ellipse((x+2, y, x+8, y+6), '#7a7064')
    rust = ImageDraw.Draw(im, 'RGBA')
    for _ in range(86):
        x, y = rng.randrange(14, 238), rng.randrange(28)*18
        rust.line((x, y, x+rng.randint(-2, 2), y+rng.randint(2, 32)),
                  (92, 47, 16, rng.randint(32, 126)), rng.randint(1, 7))
    # Only the slats and their weathering repeat. The actual strap, lock,
    # or pull is fitted to the specific face in fitting_rollers.py.
    return age(im, 1.25)


def _notes(v):
    rng = Random(233+v)
    im, d = canvas('#795744', 1024, 256)
    d.rectangle((12, 13, 1010, 242), '#a18158', outline='#46352a', width=4)
    for _ in range(1600):
        x, y = rng.randrange(17, 995), rng.randrange(18, 230)
        d.line((x, y, x+rng.randrange(1, 8), y), rng.choice(('#806142', '#af926e')), 2)
    title, memo, extra = (
        ('洗衣房失物', '这件白大褂', '每晚都来领'),
        ('药品领用登记', '只剩两卷纱布', '分给三床'),
        ('留观交班记录', '三床昨晚转走了', '铃还在响'),
        ('库房交接单', '当晚封存', '有血渗出'),
    )[v]
    for i, (x, y, w, h) in enumerate(((48, 22, 235, 201), (302, 51, 357, 151), (675, 36, 302, 169))):
        d.rectangle((x+8, y+9, x+w+8, y+h+8), '#60462f')
        d.rectangle((x, y, x+w, y+h), ('#d0cabb', '#d3c697', '#c9c6b0')[i])
        if i == 0:
            label(d, (x+w//2, y+30), title, w-36, 24, '#36444a')
            for u in (x+12, x+56, x+136, x+w-12):
                d.line((u, y+53, u, y+h-12), '#6c7475', 2)
            for a in range(y+53, y+h-11, 27):
                d.line((x+12, a, x+w-12, a), '#636d6c', 2)
            for n in range(3):
                b = y+65+27*n
                label(d, (x+34, b), str(n+1), 21, 17, '#425159')
                label(d, (x+94, b), f'{18+n*2:02d} {rng.randint(0, 59):02d}', 61, 16, '#354149')
                if n < 2:
                    _hand(im, ('陈', '周')[n], (x+164, b), 19, '#374447', rng)
                    d.line((x+185, b, x+191, b+7, x+202, b-7), '#484143', 2)
        else:
            for yy in range(y+36, y+h-8, 29):
                d.line((x+13, yy, x+w-13, yy), '#9c9073')
            _hand(im, (memo, extra)[i-1], (x+52, y+87), 47, '#383a39', rng)
        d.ellipse((x+w//2-7, y+5, x+w//2+9, y+21), '#6a392f')
        d.ellipse((x+w//2-6, y+4, x+w//2+3, y+13), '#d17959')
    return age(im, .92)


def paints():
    from . import bench_art
    yield from bench_art.paints()
    yield 'scare_sh_refuge', _refuge()
    yield 'scare_sh_soot', _refuge(True)
    for i in (2, 5, 9, 13):
        yield f'scare_sh_tally_{i}', _tally(i)
    yield 'sh_breaker', _breaker()
    yield 'sh_privacy', _privacy()
    yield 'sh_roller', _roller()
    for i in range(4):
        yield f'sh_notes_{i}', _notes(i)
