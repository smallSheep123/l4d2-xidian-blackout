"""Original period receiver illustrations, campus gallery and training-arcade finishes.

The short institutional chronology is from https://www.xidian.edu.cn/xxgk/xxjj.htm.
The little floor diagram follows the built layout of src/xinyuan.py.
"""
from math import cos, sin, radians
from random import Random
from PIL import Image, ImageDraw, ImageFilter
from materials import canvas, age, label


def _plate(title, colour, wide=False):
    h = 64 if wide else 128
    im, d = canvas(colour, 1024, h)
    d.rectangle((3, 3, 1020, h-4), outline='#b6a484', width=2)
    d.line((3, h-7, 1021, h-7), '#292c2d', 2)
    for x in (14, 1009):
        for y in (14, h-15):
            d.ellipse((x-4, y-4, x+4, y+4), '#9c9486', outline='#342c25')
    size = round(h*.65)
    label(d, (515, h//2+3), title, 929, size, '#24292c')
    label(d, (512, h//2), title, 929, size, '#eadfbd')
    return age(im, .58)


def _timeline():
    # Dark red exhibition panels and a thin line of warm overhead light.
    im, d = canvas('#792024', 2048, 512)
    for x in range(0, 2048, 256):
        d.line((x, 0, x, 512), '#481c1f', 2)
        d.line((x+2, 0, x+2, 512), '#a13935')
    light = ImageDraw.Draw(im, 'RGBA')
    for x in (190, 980, 1740):
        for i in range(18):
            w = 410-i*16
            light.ellipse((x-w, -415, x+w, 513-i*12), (249, 157, 64, 7))
    d.rectangle((0, 15, 2048, 23), '#daae75')
    d.rectangle((0, 486, 2048, 512), '#431f24')
    d.line((40, 185, 2008, 185), '#e0b579', 4)
    items = (('1931', '江西瑞金', '中央革命军事委员会无线电学校'),
             ('1958', '迁址西安', '从张家口迁至陕西西安'),
             ('1960', '西军电', '中国人民解放军军事电信工程学院'),
             ('1988', '定名', '西安电子科技大学'))
    for i, (year, text, note) in enumerate(items):
        x = i*512+256
        label(d, (x, 99), year, 330, 92, '#ffe6ad')
        d.ellipse((x-11, 174, x+11, 196), '#f9e2a9', outline='#77352c', width=3)
        label(d, (x, 246), text, 300, 52, '#f3d6ad')
        label(d, (x, 313), note, 449, 29, '#e1c59e')
        # Line etchings of stepped roofs, windows and an antenna mast.
        for j in range(5):
            u = x-180+j*72
            y = 365+(i*9+j*31)%51
            d.line((u, 465, u, y, u+72, y, u+72, 465), '#bd7158', 3)
            for offset in range(8, 63, 14):
                d.line((u+offset, y+7, u+offset, 453), '#aa5947', 2)
        d.line((x-191, 464, x+191, 464), '#d7855a', 3)
    return age(im, .62)


def _print(index, seed):
    """Tiny, soft-focus architectural studies. No portraits or imported photos."""
    rng = Random(seed)
    im, d = canvas('#b9c9cd', 384, 304)
    for y in range(200):
        k = round(38*y/200)
        d.line((0, y, 384, y), (170+k, 187+k, 193+k))
    for y in range(201, 304):
        k = (304-y)//3
        d.line((0, y, 384, y), (77+k, 97+k, 111+k))
    if index == 0:
        # Roof and lantern on the classroom block.
        d.polygon(((14, 153), (219, 66), (359, 115), (368, 237), (12, 237)), '#637982')
        for z in range(4):
            d.line((12, 154+z*22, 219, 68+z*42, 363, 119+z*29), '#c9d3cd', 7)
        for x in range(28, 218, 19):
            d.line((x, 151-(x-12)*.42, x, 236), '#485e69', 6)
        d.rectangle((198, 20, 239, 150), '#b7c6ca', outline='#526269', width=3)
        d.ellipse((203, 40, 234, 71), '#172732', outline='#8aa3a9', width=3)
        d.line((208, 44, 218, 56, 229, 56), '#d1ded8', 3)
    elif index == 1:
        # Curved reading room, bandeau windows and entrance steps.
        d.rectangle((26, 85, 356, 224), '#384b5d')
        for y in (37, 85, 133, 181):
            d.arc((25, y-10, 367, y+61), 0, 180, '#d2dad4', width=9)
        for x in range(34, 353, 23):
            d.line((x, 86, x, 222), '#9faeaf', 5)
        for i in range(7):
            d.line((119-i*11, 217+i*6, 254+i*11, 217+i*6), '#bec9c7', 4)
    elif index == 2:
        # A covered walkway vanishing into the distance.
        d.polygon(((0, 250), (220, 167), (245, 167), (385, 288), (385, 304), (0, 304)), '#b1bcc0')
        d.polygon(((0, 0), (153, 0), (250, 155), (170, 145), (0, 63)), '#4d6369')
        for i in reversed(range(14)):
            x = 238-265/(1+i*.44)
            y = 169-141/(1+i*.44)
            d.line((x, y, x, 169+142/(1+i*.44)), '#7d9398', int(37/(1+i*.44)))
        d.line((0, 21, 233, 148), '#c7d2d1', 8)
    elif index == 3:
        # Repeating barrel vaults over the workshop.
        d.rectangle((25, 142, 372, 221), '#304657')
        for k in range(7):
            x = 25+k*49
            d.rectangle((x, 157, x+8, 221), '#b2bbbb')
            d.arc((x, 90, x+49, 195), 180, 360, '#455765', 14)
            d.arc((x, 93, x+49, 192), 180, 360, '#a5b8bf', 5)
    else:
        # Deeply recessed frames of the Xinyuan colonnade.
        for i in reversed(range(9)):
            x = 30+int(335*i/(i+2))
            h = int(200/(1+.45*i))
            d.rectangle((x, 217-h, x+int(h*.52), 217), '#253744')
            d.line((x, 217, x, 217-h, x+h*.6, 217-h), '#9cacb0', max(h//6, 3))
    for _ in range(840):
        x = rng.choice((rng.randint(-23, 87), rng.randint(320, 411)))
        y = rng.randrange(95, 248)
        r = rng.randrange(3, 16)
        d.ellipse((x-r, y-r, x+r, y+r), rng.choice(('#425356', '#465d62', '#556c73', '#748885')))
    if seed % 3:
        # Loose graduation groups. Overlapping shoulders, fabric folds and
        # uneven spacing stay legible at the final postcard size.
        for y, n in ((226, 14), (262, 12)):
            for i in range(n):
                x = round((i+1)*380/(n+1))+rng.randint(-4, 4)
                v = y+rng.randrange(-10, 10)
                col = rng.choice(('#182a38', '#223944', '#718a99', '#d6dcd7'))
                d.ellipse((x-10, v-16, x+10, v+10), '#24313b')
                d.ellipse((x-8, v-9, x+7, v+11), '#a6aeac')
                d.polygon(((x-17, v+60), (x-15, v+20), (x-5, v+11), (x+7, v+10),
                           (x+15, v+14), (x+18, v+60)), col)
                d.polygon(((x-6, v+11), (x+6, v+11), (x, v+25)), '#d2d4c8')
    return age(im.filter(ImageFilter.GaussianBlur(1.55)), .66).resize((192, 154), Image.Resampling.LANCZOS)


def _archive(roll=0):
    """Rows of matted cyanotypes from different parts of the campus."""
    im, d = canvas('#cecac1', 1024, 512)
    for row in range(2):
        for col in range(4):
            x, y = 8+col*254, 14+row*255
            d.rectangle((x+6, y+7, x+238, y+224), '#81756d')
            d.rectangle((x, y, x+232, y+217), '#e3dfd4', outline='#64594d', width=6)
            im.paste(_print((row*3+col+roll*2)%5, 903+row*4+col+13*roll), (x+21, y+24))
            d.line((x+73, y+194, x+161, y+194), '#8b8279', 3)
    return age(im, .72)


def _receiver(portable=False):
    im, d = canvas('#272722', 512, 256)
    d.rectangle((5, 6, 506, 248), '#49493c', outline='#93826a', width=5)
    for x in (21, 490):
        for y in (21, 235):
            d.ellipse((x-7, y-7, x+7, y+7), '#b49c79', outline='#302d22', width=2)
            d.line((x-4, y+2, x+4, y-2), '#282623', 3)
    d.rectangle((129, 25, 384, 135), '#231e19', outline='#998865', width=4)
    d.pieslice((148, 37, 364, 263), 205, 335, '#d0b47a')
    for i in range(43):
        a = radians(208+3*i)
        r = 82 if i%5 == 0 else 92
        d.line((256+104*cos(a), 150+104*sin(a), 256+r*cos(a), 150+r*sin(a)), '#514629', 2)
    d.line((256, 133, 216, 55), '#98332a', 3)
    d.rectangle((148, 113, 364, 135), '#282822')
    for x in (70, 442):
        for y in range(44, 113, 10):
            d.rectangle((x-29, y, x+29, y+5), '#191e17')
            d.line((x-29, y+6, x+29, y+6), '#887c65')
    for i, x in enumerate((67, 150, 256, 361, 444)):
        r = (19, 25, 40, 25, 19)[i]
        for dr, c in ((5, '#121414'), (2, '#837964'), (0, '#272c2b'), (-6, '#3a3832')):
            a = r+dr
            d.ellipse((x-a, 190-a, x+a, 190+a), c)
        d.line((x, 190, x-6, 196-r), '#d1bc93', 3)
    if portable:
        d.rectangle((11, 12, 501, 139), '#534434', outline='#765d42', width=6)
        for y in range(29, 124, 13):
            d.rounded_rectangle((24, y, 276, y+8), radius=4, fill='#211f19')
        d.rectangle((295, 24, 486, 127), '#362b1e', outline='#a4895d', width=4)
        for y in range(44, 110, 21):
            d.line((306, y, 476, y), '#cead6b', 2)
            for x in range(306, 476, 9):
                d.line((x, y-7, x, y), '#cead6b', 2)
        d.line((403, 28, 403, 121), '#bb574f', 4)
    return age(im, 1.5)


def _bags():
    rng = Random(9102)
    im, d = canvas('#353c3d', 512, 256)
    for j in range(3):
        for i in range(6):
            x, y = 3+84*i, 3+84*j
            d.rectangle((x, y, x+81, y+81), rng.choice(('#899291', '#86918e', '#889897')),
                        outline='#b1b8b3', width=2)
            label(d, (x+40, y+26), f'{i+6*j+1:02d}', 46, 21, '#364347')
            d.rectangle((x+6, y+31, x+16, y+58), '#3d4849')
            d.ellipse((x+7, y+34, x+14, y+41), '#a3a89e')
            for a in (60, 65, 70):
                d.line((x+29, y+a, x+56, y+a), '#424b4c', 2)
    return age(im, .93)


def _slats():
    im, d = canvas('#343e42', 512, 128)
    for i in range(0, 512, 16):
        d.rectangle((i+2, 0, i+14, 127), '#7f8b89')
        d.rectangle((i+2, 0, i+5, 127), '#b2b7ab')
        d.rectangle((i+10, 0, i+14, 127), '#626d71')
    for y in (0, 118):
        d.rectangle((0, y, 512, y+9), '#444f53')
    return age(im, .75)


def _glass():
    rng = Random(144)
    im, d = canvas('#151f22', 1024, 128)
    for i in range(12):
        a = 3+i*85
        d.rectangle((a, 3, a+83, 125), '#81908e', outline='#363e41', width=4)
        d.rectangle((a+6, 9, a+77, 120), rng.choice(('#425b69', '#3b484e', '#5f757b')))
        for _ in range(32):
            x = rng.randint(a+7, a+74)
            ImageDraw.Draw(im, 'RGBA').line((x, 12, x, rng.randrange(20, 118)),
                                          (28, 43, 48, rng.randrange(22, 83)), 2)
        d.rectangle((a+4, 47, a+79, 53), '#293337')
        d.line((a+4, 53, a+79, 53), '#a5aea9', 2)
        if i in (5, 9):
            d.line((a+7, 74, a+35, 87, a+47, 67, a+74, 55), '#c0bdb0', 2)
            d.line((a+35, 87, a+25, 111, a+34, 118), '#1a282a', 3)
    return age(im)


def _industrial(roller):
    rng = Random(681 if roller else 649)
    im, d = canvas('#424f50', 512, 256)
    if roller:
        for y in range(0, 256, 11):
            d.rectangle((0, y, 511, y+8), '#73858a')
            d.line((0, y+1, 511, y+1), '#a3a59a', 2)
    else:
        for x in (1, 256):
            d.rectangle((x, 1, x+253, 255), '#546861', outline='#212b2a', width=3)
            for u in (x+18, x+129):
                d.rectangle((u, 24, u+104, 121), '#202d32', outline='#a8a995', width=4)
                for v in range(32, 117, 20):
                    d.line((u+5, v, u+100, v), '#515f5d', 2)
                d.rectangle((u, 134, u+104, 230), outline='#31463e', width=3)
            u = x+218 if x == 1 else x+26
            d.rectangle((u, 113, u+12, 161), '#3e3731', outline='#d2b373', width=2)
    for _ in range(245):
        x, y = rng.randrange(510), rng.randrange(254)
        ImageDraw.Draw(im, 'RGBA').line((x, y, x+rng.randrange(-3, 4), y+rng.randrange(8, 32)),
                                      (74, 41, 14, rng.randrange(20, 123)), rng.randrange(1, 6))
    d.rectangle((0, 232, 512, 255), '#282c2a')
    for x in range(-20, 512, 50):
        d.polygon(((x, 235), (x+26, 235), (x+11, 253), (x-15, 253)), '#d7ad58')
    return age(im, 1.32)


def _notice(lines, colour):
    im, d = canvas('#d0c9b3', 512, 256)
    d.rectangle((0, 0, 511, 255), outline='#535b5a', width=8)
    d.rectangle((14, 13, 497, 83), colour)
    label(d, (256, 48), lines[0], 460, 45, '#f8edda')
    for y, text in zip((125, 196), lines[1:]):
        label(d, (256, y), text, 448, 36, '#343b39')
    return age(im, .84)


def _diagram():
    im, d = canvas('#dfdfd5', 512, 512)
    d.rectangle((3, 3, 508, 508), outline='#515f63', width=8)
    d.rectangle((15, 15, 496, 92), '#284854')
    label(d, (256, 53), '信远楼 Ⅰ 区  /  一层', 447, 41, '#f0efe4')
    d.polygon(((46, 123), (171, 123), (171, 252), (470, 252), (470, 422), (46, 422)), '#a4b9b9')
    d.line((111, 123, 111, 307, 464, 307), '#fff8ea', 33)
    d.line((46, 307, 112, 307), '#fff8ea', 33)
    for x in (65, 152):
        for y in (146, 201, 254):
            d.rectangle((x-16, y-19, x+16, y+19), '#567882')
    for x, dx, text in ((54, 49, '115'), (108, 49, '114'), (162, 49, '113'),
                        (224, 92, '111'), (348, 89, '105')):
        d.rectangle((x, 331, x+dx, 414), '#3d686f')
        label(d, (x+dx//2, 372), text, dx-4, 23, '#f6f2da')
    d.ellipse((35, 296, 57, 318), '#bb4d34')
    label(d, (107, 461), '西入口', 147, 28, '#843b2b')
    label(d, (381, 461), '南侧教室', 196, 27, '#3f524f')
    return age(im, .54)


def paints():
    for key, text, base in (
        ('history', '西安电子科技大学校史馆', '#762e2a'), ('hours', '参 观 入 口', '#412c26'),
        ('alumni', '校 友 之 家', '#6b4937'), ('workshop', '工 程 训 练 中 心', '#383b3b'),
        ('xy1', '信 远 楼    Ⅰ 区', '#324f5a'), ('xy2', '信 远 楼    Ⅱ 区', '#324f5a')):
        yield 'east_'+key, _plate(text, base, key.startswith('xy'))
    yield 'east_timeline', _timeline()
    yield 'east_archive', _archive()
    yield 'east_album', _archive(1)
    yield 'east_receiver', _receiver()
    yield 'east_dial', _receiver(True)
    im, d = canvas('#29383c', 128, 256)
    d.rectangle((2, 2, 125, 253), outline='#8b908e', width=4)
    d.rectangle((7, 8, 120, 247), '#556365', outline='#232f31', width=3)
    d.polygon(((9, 80), (118, 13), (118, 68), (9, 137)), '#657375')
    d.rectangle((9, 136, 118, 150), '#713b35')
    return_pane = age(im)
    yield 'east_doorpane', return_pane
    yield 'east_bags', _bags()
    yield 'east_blind', _slats()
    yield 'east_shopglass', _glass()
    yield 'east_gate', _industrial(True)
    yield 'east_shopdoor', _industrial(False)
    yield 'east_xyplan', _diagram()
    yield 'east_notice', _notice(('参观须知', '请先登记', '背包请寄存'), '#753328')
    yield 'east_workboard', _notice(('实习须知', '穿好工作服', '按工位领取工具'), '#16485e')
    im, d = canvas('#c1bda7', 256, 64)
    label(d, (128, 32), '无线电接收机', 214, 32, '#353b3d')
    yield 'east_label', age(im, .66)
    im, d = canvas('#c8c9c3', 512, 256)
    d.rectangle((0, 0, 511, 255), outline='#2a3235', width=13)
    d.rectangle((17, 16, 495, 238), outline='#a3ada5', width=3)
    yield 'east_screen', age(im, .67)
    im, d = canvas('#707773', 128, 256)
    d.rectangle((6, 5, 121, 251), '#a9afa4', outline='#383c37', width=5)
    d.rectangle((21, 26, 104, 67), '#30383b', outline='#696d6c', width=4)
    for x, colour in ((39, '#497c69'), (88, '#b5402a')):
        d.ellipse((x-14, 92, x+14, 120), colour, outline='#222b2c', width=4)
    d.polygon(((62, 145), (22, 218), (103, 218)), '#d9ae4f', outline='#2b3131', width=4)
    d.polygon(((68, 161), (48, 197), (62, 188), (52, 212), (79, 178), (63, 185)), '#313837')
    yield 'east_switch', age(im)
