"""Campus signs painted at their physical aspect, then packed for Source.

Names and road labels come from the scene. The room numbers, uses and finishes
are fictional details specific to these simplified interior floor plans.
"""
from functools import lru_cache
import os
import random

from PIL import ImageFont

from furniture import Face


@lru_cache(maxsize=160)
def _font(face, size):
    choices = {
        "kai": ["STKAITI.TTF", "simkai.ttf"],
        "brush": ["STXINGKA.TTF", "simkai.ttf"],
        "song": ["STZHONGS.TTF", "simsun.ttc"],
        "number": ["ARIALNB.TTF", "arialbd.ttf"],
        "black": ["simhei.ttf", "Dengb.ttf"],
        "bold": ["msyhbd.ttc", "Dengb.ttf"],
    }
    for name in choices[face] + [os.getenv("XDU_FONT", "msyhbd.ttc"), "NotoSansCJK-Bold.ttc"]:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    raise OSError("Set XDU_FONT to a TrueType font containing Chinese characters.")


def _text(f, x, y, value, size, ink, face="bold", gap=0, stroke=0, width=None, raised=False):
    # Centre on the actual ink outlines, including mixed Chinese and Latin faces.
    while True:
        from xdu.sign_ink import choose
        font = choose(value,size,_font(face,size),face=='brush')
        steps = [font.getlength(c) + gap for c in value]
        total = sum(steps) - gap
        if width is None or total <= width or size <= 10:
            break
        size -= 1
    left = x - total/2
    boxes = [font.getbbox(c) for c in value if c.strip()]
    top = y - (min(b[1] for b in boxes) + max(b[3] for b in boxes))/2
    layers = [(0, 0, ink)]
    if raised:
        layers[:0] = [(2, 3, (10, 7, 4, 78)), (1, 2, (41, 29, 19, 128)),
                      (-1, -1, (255, 246, 201, 149))]
    for dx, dy, color in layers:
        px = left
        for ch, step in zip(value, steps):
            f.d.text((round(px)+dx, round(top)+dy), ch, font=font, fill=color, stroke_width=stroke)
            px += step


def _finish(f, key, size=(512, 128), outside=True, stone=False):
    w, h = f.im.size
    rng = random.Random("xdu-" + key)
    # Surface grime is concentrated below the fasteners, along the lower lip
    # and in the recesses. Keep the printed area intact at smaller mip levels.
    if outside:
        for x in range(0, w, 3):
            n = rng.choice([4, 7, 10, 12, 23])
            f.line((x, h-1, x, h-n), (49, 34, 15, rng.randrange(4, 26)), 3)
        for _ in range(w//16):
            x = rng.randint(0, w)
            y = rng.choice([0, 0, h-5, rng.randint(2, h)])
            f.line((x, y, x+rng.randint(-2, 2), y+rng.randint(4, 55)),
                   (54, 37, 17, rng.randrange(6, 34)), rng.randrange(1, 6))
        for _ in range(w//6):
            x = rng.randrange(w)
            y = rng.choice([rng.randrange(1, 15), rng.randrange(h-15, h-1), rng.randrange(h)])
            f.line((x, y, x+rng.randint(1, 5), y+1), rng.choice([(59, 36, 11, 93), (208, 203, 177, 95)]))
    if not stone:
        for y in [0, h-4, h-2]:
            f.line((0, y, w, y), (255, 247, 221, 96) if y != h-2 else (22, 13, 6, 151), 2)
        if outside:
            f.screws((13, 12, w-14, h-13))
        else:
            f.screws((9, 9, w-10, h-10))
    return f.result(size, 9 if stone else 5 if outside else 3)


def scoreboard():
    f = Face(768, 252, "#11161a")
    f.panel((0, 0, 767, 251), "#3c403f", 6)
    f.box((10, 10, 757, 241), "#141915")
    for x, name, score in [(130, "主队", "58"), (638, "客队", "61")]:
        _text(f, x, 53, name, 40, "#ebe8ca", gap=14)
        _text(f, x, 157, score, 148, "#ffad49", "number", 5)
    _text(f, 384, 74, "02:17", 104, "#f85933", "number", 2)
    _text(f, 384, 175, "第 4 节", 39, "#a5d683")
    for y in range(12, 240, 5):
        f.line((10, y, 757, y), (3, 6, 5, 116), 1)
    f.screws((7, 7, 760, 244))
    return f.result((512, 256))


_TEACHING = dict(a="西一楼", b="西二楼", c="西三楼", d="中心大教室",
                 e="东三楼", f="东二楼", g="东一楼")


def _palette(building):
    if building in ("ht", "zy", "dx", "community"):
        return "#6a3931"
    if building in ("hc", "zcant", "dxc", "act"):
        return "#98462a"
    if building in ("hospital", "dc", "lib"):
        return "#165952"
    if building in ("admin", "hall", "mus", "sport"):
        return "#41352f"
    return "#1e4860"


def _metal(f):
    f.fade((0, 0, f.w-1, f.h-1), "#e3e0d7", "#afa99c")
    for y in range(f.h):
        f.line((0, y, f.w-1, y), (255, 255, 247, f.rng.randint(0, 43)))


def _building(key, zh):
    name = key[5:]
    f = Face(626, 128, "#968f84")
    _metal(f)
    if name in _TEACHING:
        # The large letter can be read from the avenue. The Chinese building
        # name is the long-form name used on the campus map.
        f.fade((0, 0, 144, 127), "#953628", "#65211e")
        _text(f, 72, 62, name.upper(), 113, "#f6ecce", "number", raised=True)
        f.line((147, 3, 147, 124), "#77766b", 3)
        _text(f, 384, 60, _TEACHING[name], 77, "#2a3334", "black", 23, 2, 435, True)
    elif name in ("dc", "zc", "xy1", "xy2", "admin", "community"):
        text = zh.replace(" ", "").replace("Ⅰ", "一").replace("Ⅱ", "二")
        _text(f, 313, 61, text, 73, "#75251e", "black", 13, 1, 567, True)
    elif name == "hospital":
        f.box((60, 52, 133, 74), "#137360")
        f.box((86, 26, 108, 100), "#137360")
        _text(f, 365, 61, zh, 82, "#104c47", "black", 22, 2, 425, True)
    elif name in ("hc", "zcant", "dxc", "ht", "zy", "dx"):
        f.fade((0, 0, 625, 127), "#783b2d", "#4e2923")
        for _ in range(450):
            x, y = f.rng.randrange(f.w), f.rng.randrange(f.h)
            f.line((x, y, x+f.rng.randrange(6, 106), y), (206, 157, 101, f.rng.randint(5, 42)))
        _text(f, 312, 61, zh, 86, "#ffe2ad", "kai", 23, 1, 562, True)
    else:
        formal = name in ("lib", "mus", "hall")
        f.fade((0, 0, 625, 127), "#544843" if formal else "#465558",
               "#2e2825" if formal else "#223137")
        _text(f, 313, 60, zh, 91 if formal else 74, "#ffe5ad" if formal else "#f1ebd8",
              "kai" if formal else "black", 22 if formal else 9, 1, 570, True)
    return _finish(f, key)


def _side(key, zh, code):
    building = key[5:]
    f = Face(308, 128, _palette(building))
    f.box((0, 110, 307, 127), "#c6b89c")
    if building not in _TEACHING:
        names=dict(sport='远望谷体育馆',mus='博物馆',swim='终南游泳馆',act='大学生活动中心',
                   xy1='信远楼Ⅰ区',xy2='信远楼Ⅱ区',dc='老综合楼',zc='新综合楼',
                   hall='网安大楼',lib='图书馆',admin='行政楼',hospital='校医院')
        _text(f,154,54,names.get(building,zh).replace(" ",""),49,"#eddec3","black",2,1,279,True)
        return _finish(f,key,(256,128))
    _text(f, 65, 53, building.upper(), 89, "#fff3d9", "number", width=97)
    f.line((124, 24, 124, 86), "#aeae9c", 2)
    name = _TEACHING.get(building, zh).replace(" ", "")
    name = dict(act="活动中心", sport="体育馆", xy1="信远一区", xy2="信远二区").get(building, name)
    _text(f, 212, 54, name, 43, "#fff9e8", "black", 2, 1, 153)
    return _finish(f, key, (256, 128))


def room_title(key, fallback):
    """Use this same local room description for signage and in-game prompts."""
    args = key.split("_")
    kind = args[1]
    building = args[2] if len(args) >= 4 else ""
    n = int(args[-1]) % 100 if args[-1].isdecimal() else 1
    names = {
        "class": "多媒体教室" if n == 1 else "普通教室",
        "seminar": "小会议室" if building in ("admin", "xy2", "hall", "zc") else "研讨室",
        "server": "网络机房",
        "office": {("admin", 1): "综合科", ("admin", 3): "文印室", ("hospital", 2): "值班室",
                   ("dc", 2): "值班室", ("xy2", 1): "教务办公室", ("xy2", 3): "资料室",
                   ("zc", 1): "学生工作室", ("zc", 3): "辅导员室"}.get((building, n), "教研室"),
        "lab": {("b", 1): "电路实验室", ("b", 4): "模电实验室", ("f", 1): "微机原理",
                ("f", 4): "数字电路", ("g", 1): "通信原理", ("g", 4): "信号与系统",
                ("xy1", 1): "光电实验室", ("xy1", 4): "基础物理"}.get((building, n), "实验室"),
        "reading": "报刊阅览室" if n == 1 else "自习室",
        "stacks": "自然科学" if n == 2 else "社会科学",
        "archive": "资料室" if building == "mus" else "档案室",
        "lobby": "公共活动室" if building in ("zy", "ht", "dx", "community") else "休息室",
        "clinic": "内科诊室" if n == 1 else "处置室",
        "exhibit": ("序厅" if n == 1 else "通信展厅") if building == "mus" else "展览厅",
        "dorm1": "竹园宿舍", "dorm2": "海棠宿舍", "dorm3": "学生宿舍" if building == "community" else "丁香宿舍",
        "cafe": "自选餐厅", "canteen": "大众餐厅" if n == 2 else "风味餐厅",
    }
    if (building,n) in {('c',3),('a',2),('hall',3),('act',3)}:
        return {'c':'自助打印','a':'教室','hall':'报告厅','act':'双创办公室'}[building]
    if kind=='office':return '办公室'
    if kind=='lab':return '实验室'
    if kind=='clinic':return '诊疗区'
    if kind=='server':return '机房'
    if building=='community':return '住宅'
    if building in ('dxc','hc','zcant'):return '就餐区'
    return names.get(kind, fallback)


def _room(key, zh, en):
    args = key.split("_")
    building = args[2] if len(args) >= 4 else ""
    number = en if en.isdecimal() else args[-1] if args[-1].isdecimal() else "101"
    # Reserve numeric doorplates for sourced rooms only.
    if not key.startswith('room_actual_') and (building,number) not in {('c','103'),('a','102'),('hall','103'),('act','103')}:
        number='1F'
    f = Face(412, 128, "#afaca2")
    _metal(f)
    color = _palette(building)
    f.box((0, 0, 146, 127), color)
    f.line((147, 4, 147, 122), "#817d72", 3)
    f.line((149, 4, 149, 122), "#efefdc", 2)
    _text(f, 73, 65, number, 80, "#fff8e5", "number", 1, width=125)
    label = zh if key.startswith('room_actual_') else room_title(key, zh)
    _text(f, 277, 63, label, 52, "#182628", "black", 5 if len(label)<5 else 1, 1, 228)
    return _finish(f, key, (256, 128), outside=False)


def _road(key, zh, en):
    f = Face(502, 128, "#09614c")
    f.d.rounded_rectangle((5, 5, 496, 122), 11, outline="#eeeedd", width=4)
    _text(f, 251, 46, zh, 68, "#fffde9", "black", 19, 2, 428)
    pinyin = en.replace("RD.", "LU").replace("ROAD", "LU").strip()
    if pinyin:
        _text(f, 251, 98, pinyin, 28, "#eaeede", "number", 5, width=424)
    return _finish(f, key)


def _gate(key, zh):
    f = Face(752, 128, "#534945")
    f.fade((0, 0, 751, 127), "#514a44", "#302b28")
    for x in range(0, f.w, 94):
        f.line((x, 0, x, 127), (0, 0, 0, 102))
        f.line((x+1, 0, x+1, 127), (230, 209, 173, 73))
    _text(f, 375, 61, zh.split("·")[0].strip(), 90, "#f8e5bc", "kai", 43, 3, 660, True)
    return _finish(f, key, (1024, 128))


def _level(key, zh):
    # Faded enamel painted on the plaster. The exposed patches interrupt the
    # stencil but leave a continuous outline for recognition in the stairwell.
    f = Face(300, 380, "#cecabb")
    f.fade((0, 0, 299, 379), "#d6d3c6", "#b6ae9c")
    f.rng.seed("level-" + key)
    _text(f, 149, 184, zh, 375 if len(zh)==1 else 218, "#773124", "number", width=246)
    for _ in range(1650):
        x, y = f.rng.randrange(300), f.rng.randrange(380)
        a, b = f.rng.randint(1, 3), f.rng.randint(1, 4)
        f.oval((x, y, x+a, y+b), f.rng.choice([(109, 70, 44, 82), (214, 211, 192, 104)]))
    for _ in range(33):
        x, y = f.rng.randrange(300), f.rng.randrange(380)
        for j in range(f.rng.randint(4, 23)):
            u, v = x+f.rng.randint(-9, 9), y+f.rng.randint(-7, 7)
            f.oval((u, v, u+f.rng.randint(1, 5), v+f.rng.randint(2, 6)), (132, 63, 26, 112))
            f.line((u, v, u+f.rng.randint(-2, 2), v+f.rng.randint(9, 44)), (123, 57, 16, 48), 2)
        f.oval((x-4, y-1, x+5, y+7), "#bcb5a4")
    return _finish(f, key, (256, 256), stone=True)


def _note(zh):
    f = Face(480, 256, "#c1b38d")
    f.fade((2, 1, 477, 250), "#d8cfae", "#e1d5ae")
    for x in [66, 246, 408]:
        f.line((x, 0, x-4, 255), (89, 48, 14, 59), 4)
        f.line((x+3, 0, x-1, 255), (255, 248, 219, 102), 3)
    for x, delta in [(15, 32), (431, -29)]:
        f.poly([(x, 1), (x+34, 1), (x+34+delta, 63), (x+delta, 72)], (173, 146, 92, 151))
    blocks = max(1, len(zh))
    space = min(131, 414/blocks)
    for j, ch in enumerate(zh):
        x = int(239+space*(j-(blocks-1)*.5))
        y = 129+f.rng.randint(-10, 10)-7*j
        _text(f, x, y, ch, int(space), "#572921", "brush", stroke=2)
    f.line((53, 207, 184, 189, 426, 179), "#662e20", 6)
    f.line((81, 214, 239, 195, 401, 182), "#662e20", 3)
    for _ in range(310):
        x, y = f.rng.randrange(480), f.rng.randrange(256)
        f.line((x, y, x+f.rng.randint(3, 18), y-3), (93, 53, 26, f.rng.randint(11, 45)))
    return f.result((512, 256), 9)


def _supplies(key, zh):
    # Stencilled boards attached to the temporary distribution points.
    f = Face(468, 128, "#c7be9f")
    for y in range(0, 128, 43):
        f.fade((0, y, 467, y+42), "#ded7bd", "#bab29a")
        f.line((0, y, 467, y), "#83775f", 2)
        for _ in range(140):
            x, v = f.rng.randrange(514), y+f.rng.randrange(42)
            f.line((x, v, x+f.rng.randrange(5, 110), v+1), (84, 62, 32, f.rng.randint(4, 29)))
    medical = key == "supply1"
    ink = "#116051" if medical else "#352d24"
    sign = "#116051" if medical else "#754324"
    if medical:
        f.box((64, 25, 94, 103), sign)
        f.box((40, 49, 118, 79), sign)
    else:
        f.box((36, 47, 124, 96), sign)
        f.box((33, 31, 127, 45), sign)
        f.box((49, 28, 56, 99), "#d8cbb1")
        f.box((104, 28, 111, 99), "#d8cbb1")
        f.box((68, 54, 92, 63), "#d8cbb1")
    _text(f, 291, 64, zh, 76, ink, "kai", 4, 2, 311)
    for x, d in [(6, -1), (423, 1)]:
        f.poly([(x, 0), (x+27, 0), (x+17*d+27, 40), (x+17*d, 37)], (174, 154, 108, 143))
    for _ in range(130):
        x, y = f.rng.randrange(33, 485), f.rng.randrange(34, 100)
        f.line((x, y, x+f.rng.randrange(2, 8), y), (224, 215, 192, 98))
    return _finish(f, key)


def _refuge(key):
    """Local survivors' chalk path and a battered roller shutter."""
    from omens import Ink, CHALK, COAL, RUST, BLUE
    from PIL import Image
    if key.startswith('scare_watch_'):
        n=int(key[-1])
        f=Ink(960,480,key)
        words=['还有人吗','别回头','听见了'][n-1]
        if n==1:words='有人吗'
        f.word(words,119,143,148,RUST if n==2 else COAL,.065,spacing=1.13)
        f.stroke([(44,264),(230,240),(509,223)],BLUE,6)
        for j in range(n+1):
            x=493+j*98
            for u in range(4):
                v=x+u*19
                f.stroke([(v+10,300+f.r.randint(-9,9)),(v,396+f.r.randint(-15,15))],COAL,8)
            if j!=n:f.stroke([(x-8,380),(x+84,312)],COAL,9)
        return f.finish((512,256))
    if key=='safe_lintel':
        f=Face(768,180,'#393535')
        f.fade((0,6,767,175),'#883a30','#502421')
        for i in range(-64,801,90):
            f.poly([(i,146),(i+47,146),(i+69,105),(i+22,105)],'#dfaf56')
        f.box((0,149,767,172),'#302828')
        f.panel((188,21,580,88),'#3e4242',6)
        f.fade((202,31,566,75),'#efae52','#b84c22')
        for x in range(218,566,32):
            f.line((x,31,x,76),'#573830',6)
        return _finish(f,key,(512,128))
    roller=key=='safe_roller'
    f=Ink(1024,512,key,CHALK)
    # An interrupted roof, four short strokes for four people, and one
    # downhill sweep. Opposite walls are mirrored to lead to the same door.
    def spray(points,width):
        for dx,dy,pigment,weight in [(6,8,COAL,width+12),(0,0,CHALK,width)]:
            path=[(x+dx,y+dy) for x,y in points]
            f.stroke(path,pigment,weight)
            for a,b in zip(path,path[1:]):
                for _ in range(330):
                    t=f.r.random()
                    x=a[0]+t*(b[0]-a[0])+f.r.gauss(0,width*.57)
                    y=a[1]+t*(b[1]-a[1])+f.r.gauss(0,width*.57)
                    f.d.ellipse((x,y,x+3,y+3),(*pigment,f.r.randint(70,210)))
    spray([(50,237),(232,70),(445,210)],39)
    spray([(120,192),(123,375),(378,365),(376,177)],32)
    for x in (177,224,274,320):
        spray([(x,240),(x-6,314)],21)
    spray([(491,242),(677,229),(939,202)],41)
    spray([(783,97),(938,201),(795,353)],42)
    for x,y in [(122,373),(335,371),(940,209),(589,245),(790,350)]:
        f.stroke([(x,y),(x+3,y+f.r.randint(42,96))],CHALK,6)
    if not roller:
        im=f.finish((512,256))
        return im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if key.endswith('left') else im
    # Retain just the shelter symbol on the front, without an arrow.
    paint=f.finish((1024,512)).crop((0,0,470,512)).resize((384,384))
    d=Face(512,512,'#332727')
    for y in range(5,485,26):
        d.fade((7,y,504,y+24),'#a44936','#682a21')
        d.line((7,y+2,504,y+2),'#d47756',2)
    d.im.paste(paint,(64,53),paint)
    for y in range(5,485,26):
        d.line((7,y,504,y),(31,24,20,155),3)
    for x in (4,477):
        d.panel((x,5,x+30,507),'#5b554a',5)
        for y in range(17,492,47):
            d.oval((x+9,y,x+17,y+9),'#282729')
    d.panel((14,471,498,508),'#474341',5)
    for i in range(1500):
        x,y=d.rng.randrange(512),d.rng.randrange(512)
        d.line((x,y,x+d.rng.randint(2,15),y-1),(45,37,29,d.rng.randint(50,210)),d.rng.randint(1,3))
    return _finish(d,key,(512,512))


def _emergency(key, zh):
    if key == "strip":
        f = Face(612, 64, "#89847a")
        f.fade((0, 0, 611, 63), "#c1bdb2", "#79766c")
        f.box((0, 5, 611, 57), "#e9e3ce")
        for x in range(-80, 651, 80):
            f.poly([(x, 5), (x+40, 5), (x+75, 57), (x+35, 57)], "#ae3027")
        for _ in range(700):
            x, y = f.rng.randrange(612), f.rng.randrange(64)
            f.line((x, y, x+f.rng.randint(1, 6), y+2), (71, 65, 49, f.rng.randint(8, 96)))
        return _finish(f, key, (512, 64))
    w = {"fm":542, "res":560, "evac":418, "station":418, "safe_in":502, "safe_out":502}.get(key, 462)
    green, white = "#145b46", "#f2f1dc"
    if key == "evac":
        f = Face(w, 128, green)
        for x, y, r in [(66, 46, 10), (45, 52, 7), (87, 52, 7)]:
            f.oval((x-r, y-r, x+r, y+r), white)
            f.d.rounded_rectangle((x-r, y+r+3, x+r, y+3*r+8), 5, fill=white)
        for i in (-1, 1):
            for j in (-1, 1):
                x, y = 66+i*27, 63+j*25
                f.line((x+10*i, y+10*j, x, y), white, 5)
                f.poly([(x, y), (x+10*i, y), (x, y+10*j)], white)
        _text(f, 263, 62, zh.replace("←","").strip(), 57, white, "black", 3, 1, 271)
    elif key in ("station", "fm"):
        f = Face(w, 128, "#7c2920" if key == "station" else "#383b39")
        # The icon denotes a radio, so it remains meaningful from both sides.
        for radius in (22, 35):
            for ang in (-44, 136):
                f.d.arc((68-radius, 55-radius, 68+radius, 55+radius), ang, ang+88, white, 5)
        f.oval((60, 47, 76, 63), white)
        f.line((68, 55, 68, 99), white, 7)
        f.line((52, 99, 84, 99), white, 6)
        label = "紧急呼叫" if key == "station" else "应急广播"
        if "按" not in zh and len(zh) <= 6:
            label = zh
        _text(f, (w+102)/2, 63, label, 67, white, "black", 7, 2, w-150)
    else:
        f = Face(w, 128, "#d1c8ae")
        label = zh if key == "res" else "校内通勤车"
        _text(f, w/2, 63, label, 58, "#41332d", "black", 4, 2, w-49)
        for y in (7, 116):
            f.box((26, y, w-26, y+4), "#90482f")
    return _finish(f, key)


def lettering(key, zh, en):
    if key.startswith("safe_memo_"):
        return _note(zh)
    if key.startswith(("safe_", "scare_watch_", "scare_way_")):
        return _refuge(key)
    if key.startswith("annex_"):
        f = Face(512, 128, "#d0ccc0")
        _metal(f)
        color = "#673024" if key.startswith(("annex_lib", "annex_ht", "annex_dx")) else "#13493f"
        f.box((0, 0, 95, 127), color)
        _text(f, 47, 64, en, 47, "#fff2dc", "number", 2, width=68)
        f.line((97, 3, 97, 124), "#928b7d", 2)
        first, *rest = zh.split(maxsplit=1)
        if first.isdigit() and rest:
            _text(f, 166, 64, first, 62, color, "number", 1, width=113)
            f.line((229, 34, 229, 95), "#8b8c81", 2)
            _text(f, 366, 63, rest[0], 61, color, "black", 3, 1, 244)
        else:
            _text(f, 302, 63, zh, 66, color, "black", 4, 1, 363)
        return _finish(f, key, outside=False)
    if key == "arena_cup":
        f = Face(1092, 128, "#b5241d")
        # Plain red cloth with a hem and the occasional compression fold.
        for x in range(0, 1092, 75):
            y = f.rng.randrange(15, 97)
            f.poly([(x, 0), (x+11, y), (x+6, 0)], (64, 0, 0, 29))
            f.poly([(x+7, 0), (x+11, y), (x+15, 0)], (255, 145, 91, 26))
        _text(f, 546, 62, zh, 89, "#fff7e8", "black", 24, 2, 1033)
        for y in (4, 123):
            f.line((0, y, 1091, y), "#941c19", 2)
        return f.result((1024, 128), 5)
    if key == "arena_motto":
        f = Face(1100, 128, "#d7d5cd")
        f.fade((0, 0, 1099, 127), "#bdbfbb", "#e1ded4")
        for x in range(0, 1100, 137):
            f.line((x, 0, x, 127), "#a9a99f")
            f.line((x+1, 0, x+1, 127), "#e1e0d2")
        _text(f, 550, 61, zh, 103, "#183450", "brush", 23, 0, 1030, False)
        return _finish(f, key, (1024, 128), outside=False, stone=True)
    if key.startswith("level"):
        return _level(key, zh)
    if key == "radio_note":
        return _note(zh)
    if key == "ward":
        f = Face(388, 128, "#b3a895")
        _metal(f)
        _text(f, 193, 63, zh, 79, "#54251d", "black", 19, 2, 351)
        return _finish(f, key)
    if key.startswith("u") and "·" in zh:
        f = Face(470, 128, _palette(key[1:]))
        level, label = map(str.strip, zh.split("·", 1))
        f.box((0, 0, 110, 127), "#d9d1bc")
        _text(f, 55, 63, level, 67, "#203438", "number", width=83)
        _text(f, 285, 63, label, 56, "#f2eedb", "black", 4, 1, 314)
        return _finish(f, key)
    if key == "live":
        f = Face(474, 128, "#783022")
        _text(f, 236, 62, zh, 64, "#fff1d8", "black", 12, 2, 405)
        return _finish(f, key)
    if key.startswith("supply"):
        return _supplies(key, zh)
    if key in ("strip", "evac", "res", "fm", "station", "bus") or key.startswith("safe_"):
        return _emergency(key, zh)
    if key.startswith("name_"):
        return _building(key, zh)
    if key.startswith("side_"):
        return _side(key, zh, en)
    if key.startswith("room_"):
        return _room(key, zh, en)
    if key.startswith("road"):
        return _road(key, zh, en)
    if key.startswith("gate"):
        return _gate(key, zh)
    if key == "entrance":
        f = Face(1000, 128, "#c2b5a2")
        for _ in range(16000):
            x, y = f.rng.randrange(f.w), f.rng.randrange(f.h)
            f.line((x, y, x+1, y), f.rng.choice([(79, 53, 34, 57), (255, 253, 226, 79)]))
        for x in range(0, f.w, 125):
            f.line((x, 0, x, f.h), "#81756a")
            f.line((x+1, 0, x+1, f.h), "#d6cabc")
        _text(f, 500, 62, zh, 102, "#a5221b", "brush", 20, 0, 954, True)
        return _finish(f, key, (1024, 128), stone=True)
    f = Face(622, 128, "#d2cabb")
    _text(f, 311, 62, zh, 70, "#352d27", gap=7, width=570)
    return _finish(f, key)
