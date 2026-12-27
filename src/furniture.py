"""Original cabinet faces, equipment, fabric and campus graphics for the XDU map.

Coordinates describe the front of each brush at its intended physical aspect.
Only the last resize quantises the images to power-of-two VTF dimensions.
"""

from functools import lru_cache
import math
import random

from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageFont, ImageOps


@lru_cache(maxsize=256)
def _font(style, size):
    faces = {
        "bold": ["msyhbd.ttc", "Dengb.ttf"],
        "regular": ["msyh.ttc", "Deng.ttf"],
        "chalk": ["simkai.ttf", "STKAITI.TTF"],
        "hand": ["STXINGKA.TTF", "simkai.ttf"],
        "print": ["STZHONGS.TTF", "simsun.ttc"],
        "mono": ["consolab.ttf", "DejaVuSansMono-Bold.ttf"],
    }
    for name in faces[style] + ["NotoSansCJK-Regular.ttc", "wqy-zenhei.ttc", "msyh.ttc"]:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    raise OSError("Install Microsoft YaHei or Noto Sans CJK to render campus furniture.")


def _tint(color, delta):
    rgb = ImageColor.getrgb(color) if isinstance(color, str) else color
    return tuple(max(0, min(255, int(c + delta))) for c in rgb)


@lru_cache(maxsize=12)
def _grain(strength):
    # Fixed noise seeds keep repeat builds byte-identical.
    r = random.Random(1931)
    return Image.frombytes("L", (256, 256), bytes(round(r.gauss(128, strength)) for _ in range(65536)))


class Face:
    def __init__(self, w, h, color):
        self.w, self.h = w, h
        self.im = Image.new("RGB", (w, h), color)
        self.d = ImageDraw.Draw(self.im, "RGBA")
        self.box = self.d.rectangle
        self.oval = self.d.ellipse
        self.poly = self.d.polygon
        self.line = self.d.line
        self.rng = random.Random(w * 17 + h)

    def label(self, x, y, value, size, color="#f3f4e8", style="bold", anchor="mm"):
        from xdu.sign_ink import choose
        font=choose(value,size,_font(style,size),style in ("chalk","hand"))
        self.d.text((x, y), value, fill=color, font=font, anchor=anchor)

    def fade(self, bounds, top, bottom, across=False):
        x, y, x2, y2 = bounds
        ramp = Image.linear_gradient("L")
        if across:
            ramp = ramp.transpose(Image.Transpose.ROTATE_90)
        ramp = ramp.resize((x2-x+1, y2-y+1))
        self.im.paste(ImageOps.colorize(ramp, top, bottom), (x, y))

    def panel(self, bounds, color, edge=3, inset=False):
        x, y, x2, y2 = bounds
        self.fade(bounds, _tint(color, 14), _tint(color, -16))
        a, b = (42, -44) if not inset else (-44, 42)
        self.line((x, y2, x, y, x2, y), _tint(color, a), edge)
        self.line((x2, y, x2, y2, x, y2), _tint(color, b), edge)

    def led(self, x, y, color="#54facc", r=4):
        self.oval((x-r-2, y-r-2, x+r+2, y+r+2), "#111714")
        self.oval((x-r, y-r, x+r, y+r), color)
        for radius, opacity in [(r*3, 16), (r*2, 25), (r, 50)]:
            self.oval((x-radius, y-radius, x+radius, y+radius), ImageColor.getrgb(color) + (opacity,))
        self.oval((x-r//2, y-r//2, x+1, y+1), "#eeffec")

    def screws(self, bounds):
        x1, y1, x2, y2 = bounds
        for x in (x1, x2):
            for y in (y1, y2):
                self.oval((x-4, y-4, x+4, y+4), "#a6a9a4", "#202428")
                self.line((x-2, y+2, x+2, y-2), "#35393c", 2)

    def result(self, size, strength=4):
        noise = Image.new("L", self.im.size)
        for y in range(0, self.h, 256):
            for x in range(0, self.w, 256):
                noise.paste(_grain(strength), (x, y))
        im = ImageChops.add(self.im, noise.convert("RGB"), offset=-128)
        return im.resize(size, Image.Resampling.LANCZOS)


def _books(variant=0):
    f = Face(728, 520, "#35271e")
    r = random.Random(251+variant*199)
    colors = ["#9a6148", "#485c69", "#d2c6a7", "#9d8e76", "#824847",
              "#747a67", "#436367", "#494d55", "#956e40", "#b3b4a9"]
    titles = [
        ["电路", "数电", "信号", "场论", "通信", "模拟电路", "电磁学", "电工"],
        ["光学", "物理", "力学", "热力学", "波动", "近代物理", "声学", "光谱"],
        ["高数", "矩阵", "线代", "几何", "统计", "微积分", "数论", "复变"],
        ["史记", "宋词", "诗集", "古文", "唐诗", "散文集", "长安", "戏曲"],
    ][variant]
    timber=["#76513c","#6e5342","#876649","#73513b"][variant]
    f.panel((1, 1, 726, 518), timber, 5)
    for row in range(4):
        y = 15 + 124*row
        f.fade((15, y, 712, y+111), "#100f0c", "#382b22")
        x = 21
        while x < 689:
            if r.random()<.16 and x<620:
                # A short horizontal stack, a removed volume or a shelf marker.
                x += r.randrange(5,28)
                if r.random()<.32 and x<608:
                    top=y+108
                    for _ in range(r.randrange(1,5)):
                        c=r.choice(colors)
                        l=x+r.randint(1,8);v=l+r.randrange(62,86)
                        f.panel((l,top-15,v,top),c,2)
                        f.box((l+6,top-12,v-3,top-3),"#c7b99c")
                        top-=16
                    x+=96
            base = r.choice(colors)
            h, w = r.randint(68, 107), r.randint(10, 23)
            title=r.choice(titles)
            for volume in range(r.choice([1, 1, 2, 2, 3, 5])):
                if x+w > 711:
                    break
                top, bottom = y+111-h, y+110
                c = _tint(base, r.randint(-9, 9))
                gold = "#e4c690" if sum(c) < 440 else "#453831"
                f.fade((x, top, x+w-1, bottom), _tint(c, 10), _tint(c, -45), True)
                f.line((x+2, top+1, x+2, bottom), (255, 255, 255, 48))
                f.line((x+1, top+5, x+w-2, top+5), gold)
                f.line((x+1, bottom-21, x+w-2, bottom-21), gold)
                if w > 14:
                    size=min(12,(h-29)//len(title))
                    for i, ch in enumerate(title):
                        f.label(x+w//2, top+12+i*size, ch, size, gold, "regular")
                    if volume and h>len(title)*size+48:
                        f.label(x+w//2, bottom-30, str(volume+1), 10, gold, "mono")
                else:
                    for i in range(9):
                        f.line((x+3, top+12+i*3, x+w-4, top+12+i*3), gold)
                f.box((x, bottom-15, x+w-2, bottom-4), "#d9d3bc")
                f.label(x+w//2, bottom-10, str(r.randrange(10, 99)), 8, "#353135", "mono")
                x += w+1
        f.box((15, y+106, 712, y+111), (0, 0, 0, 56))
        f.panel((12, y+112, 715, y+123), _tint(timber,17), 2)
        f.box((15,y,712,y+9),(0,0,0,41))
        f.box((322,y+112,406,y+123),"#e2deca")
        f.label(364,y+118,["TN","O4","O1","I2"][variant]+f"  {10*variant+row+1:02d}",10,"#21231c","mono")
    return f.result((1024, 512))


def _blackboard(variant=0):
    f = Face(1152, 384, "#364442")
    f.panel((3, 3, 1148, 380), "#a9afaa", 6)
    f.panel((15, 15, 1136, 362), ["#184138","#263939","#203a32","#1d3531"][variant], 5, True)
    r = f.rng
    for _ in range(220):
        x, y = r.randint(18, 905), r.randint(20, 329)
        f.line((x, y, x+r.randint(50, 230), y+r.randint(-12, 12)), (226, 238, 221, 4), r.randint(2, 22))
    chalk, yellow, red = "#e0ebd5", "#f4da83", "#f4a699"
    if variant==1:
        f.label(51, 62, "例 2   牛顿第二定律", 41, yellow, "hand", "lm")
        f.line((44,88,431,87),chalk,2)
        for i,line in enumerate(["沿斜面建立坐标系","F = ma","m g sin θ = m a","a = g sin θ"]):
            f.label(74,127+i*58,line,37,red if i==3 else chalk,"hand" if not i else "chalk","lm")
        f.line((577,306,1022,92,1022,306,577,306),chalk,3)
        f.line((806,196,773,129,862,86,895,153,806,196),yellow,3)
        f.line((835,142,835,262,827,249,835,262,844,249),red,3)
        f.line((835,142,790,46,790,62,790,46,802,55),chalk,3)
        f.label(769,48,"N",34,chalk,"chalk")
        f.label(871,256,"mg",32,red,"chalk")
        f.d.arc((506,231,658,381),335,359,yellow,3)
        f.label(684,278,"θ",28,chalk,"chalk")
    elif variant==2:
        f.label(55,63,"实验三   RC 电路的暂态响应",38,yellow,"hand","lm")
        f.line((48,92,545,94),yellow,2)
        f.label(65,168,"时间常数   τ = RC",37,chalk,"chalk","lm")
        f.label(65,238,"电容两端的电压不能突变",32,chalk,"hand","lm")
        f.label(65,298,"记录上升到 63.2% 的时间",31,red,"hand","lm")
        f.line((627,314,627,61,619,73,627,61,634,74),chalk,2)
        f.line((627,314,1075,314,1061,307,1075,314,1061,321),chalk,2)
        f.line([(627+i,314-227*(1-math.exp(-i/101))) for i in range(420)],yellow,4)
        for k in range(630,1040,17):f.line((k,87,k+10,87),chalk,2)
        for k in range(171,313,14):f.line((728,k,728,k+8),red,2)
        f.label(732,337,"τ",27,chalk,"chalk")
        f.label(1088,309,"t",27,chalk,"chalk")
        f.label(601,67,"U",27,chalk,"chalk")
    elif variant==3:
        # Leave an erased section directly behind the independently rendered
        # chalk message. The room still has a faint trace of the last lecture.
        for i,value in enumerate(["第八周","思考题  5-7","下周一交"]):
            f.label(49,75+60*i,value,36,(212,221,202,78),"hand","lm")
        for _ in range(140):
            u,v=r.randrange(40,850),r.randrange(41,328)
            f.line((u,v,u+r.randint(55,252),v+r.randint(-24,21)),(193,215,202,r.randint(2,9)),r.randrange(7,47))
    else:
        _sampling(f,chalk,yellow,red)
    for _ in range(4200):
        x, y = r.randrange(33, 1124), r.randrange(26, 352)
        f.line((x, y, x+1, y), (20, 54, 43, r.randrange(12, 127)))
    f.box((15, 363, 1135, 369), "#4a5453")
    f.panel((872, 351, 975, 366), "#83543e")
    f.box((771, 360, 816, 365), chalk)
    f.box((823, 360, 861, 365), yellow)
    return f.result((1024, 512), 8)


def _sampling(f,chalk,yellow,red):
    f.label(47, 54, "§ 4.3   连续信号的采样", 44, yellow, "hand", "lm")
    f.line((46, 82, 518, 79), chalk, 2)
    for i, s in enumerate(("x(t) = A cos(2πft + φ)", "Ts = 1 / fs", "fs > 2 fmax", "欠采样 → 频谱混叠")):
        f.label(55, 123+i*60, s, 36, red if i == 2 else chalk, "hand" if i==3 else "chalk", "lm")
    f.d.ellipse((29, 210, 295, 272), outline=red, width=3)
    f.line((558, 42, 560, 326), (255, 255, 230, 95), 2)
    f.label(822, 58, "时域采样   x(nTs)", 31, chalk, "chalk")
    f.line((603, 201, 1090, 201), chalk, 2)
    f.line((1080, 196, 1092, 201, 1080, 206), chalk, 2)
    f.line((630, 296, 630, 93, 623, 104), chalk, 2)
    wave = [(630+x, 201-round(84*math.sin(x*math.pi/110))) for x in range(445)]
    f.line(wave, yellow, 3)
    for x, y in wave[::24]:
        f.line((x, 202, x, y), chalk, 2)
        f.oval((x-4, y-4, x+4, y+4), red)
    f.label(881, 324, "作业  4-3，4-7   下周交", 31, chalk, "hand")


def _podium():
    f = Face(720, 400, "#402e23")
    f.panel((15, 37, 704, 391), "#985333", 8)
    for i in range(1200):
        x, y = f.rng.randint(27, 691), f.rng.randint(48, 353)
        f.line((x, y, x+1, min(y+f.rng.randint(8, 200), 380)), (58, 24, 13, f.rng.randint(6, 36)))
    for x in [63, 620]:
        f.panel((x, 38, x+38, 384), "#854a2d", 7)
    f.panel((0, 3, 719, 43), "#6b3924", 5)
    f.panel((7, 368, 712, 398), "#522e21", 5)
    f.panel((131, 98, 588, 307), "#6d3e26", 4, True)
    for x in range(152, 571, 17):
        f.line((x, 123, x, 276), "#4c2b19", 8)
        f.line((x-4, 123, x-4, 276), "#986449", 2)
    f.box((484, 297, 603, 353), "#d6d8cc")
    f.label(543, 308, "固定资产标签", 13, "#20272b")
    for x in range(493, 593, 5):
        f.line((x, 320, x, 336), "#202526", f.rng.randint(1, 4))
    f.label(543, 344, "JC-0417", 12, "#20272b", "mono")
    return f.result((512, 256))


def _pc():
    f = Face(800, 500, "#111518")
    f.panel((3, 3, 796, 496), "#24292c", 4)
    f.fade((23, 22, 777, 456), "#103444", "#07141f")
    for x in range(30, 778, 31):
        f.line((x, 23, x, 452), (84, 221, 226, 20))
    for y in range(25, 454, 31):
        f.line((23, y, 777, y), (84, 221, 226, 20))
    f.panel((274, 197, 526, 281), "#283237", 2)
    f.label(400, 238, "无信号输入", 29, "#c3cfce", "regular")
    for y in range(23, 456, 4):
        f.line((23, y, 776, y), (0, 5, 12, 45))
    f.poly([(23, 23), (350, 23), (110, 456), (23, 456)], (172, 212, 255, 13))
    f.led(751, 476, "#dc9c49")
    return f.result((1024, 512))


def _lab(variant=0):
    f = Face(960, 480, "#22292b")
    f.rng.seed(124+variant*32)
    for row in [0, 236]:
        idle=(variant==1 and not row) or (variant==2 and row)
        f.panel((16, row+14, 572, row+229), "#c3c4b9", 6)
        f.label(34, row+32, "数字示波器     100 MHz     1 GSa/s", 15, "#233035", anchor="lm")
        f.panel((34, row+52, 336, row+207), "#13262b", 4, True)
        for x in range(47, 333, 23):
            f.line((x, row+60, x, row+199), "#2e4950")
        for y in range(60, 204, 23):
            f.line((47, row+y, 322, row+y), "#2e4950")
        if idle:
            f.fade((39,row+56,330,row+202),"#192123","#293739")
            f.poly([(39,row+56),(231,row+56),(137,row+202),(39,row+202)],(136,148,145,27))
        else:
            for i, color in enumerate(["#f9da50", "#42d5df"]):
                f.line([(47+x,row+130+round((57-13*i)*math.sin(x*(.055+i*.051+variant*.02)+row))) for x in range(276)],color,2)
        for j in range(3):
            for i in range(4):
                x, y = 375+i*51, row+62+j*58
                f.oval((x-17, y-15, x+20, y+21), "#48545a")
                f.oval((x-17, y-17, x+17, y+17), ["#dcdbcc", "#6f868e", "#38444d"][j], "#1c2628", 2)
                f.line((x, y, x+f.rng.randint(-9, 9), y-13), "#ffffff", 3)
                f.label(x, y+27, ["VOLTS", "TIME", "GAIN", "FREQ"][i], 10, "#293034", "mono")
        f.panel((585, row+14, 940, row+229), "#878f90", 6)
        voltage=["12.03","5.01","3.30"][(variant+int(bool(row)))%3]
        for x, value, color in [(605,voltage,"#ff7548"), (767,"0.250" if not row else "0.003","#92f49c")]:
            f.panel((x, row+33, x+147, row+90), "#1d2226", 4, True)
            if not idle:f.label(x+74, row+61, value, 39, color, "mono")
            for k in range(6):
                f.box((x, row+113+k*12, x+78, row+118+k*12), "#192124")
            for k in range(2):
                f.panel((x+95, row+118+40*k, x+138, row+147+40*k), ["#b24d36", "#2d353c"][k])
        f.label(761, row+205, "直流稳压电源    0–30 V     3 A", 16, "#20292c")
        f.panel((0, row+227, 959, row+239), "#495255")
    return f.result((1024, 512))


def _rack(variant=0):
    f = Face(384, 768, "#0c1014")
    f.rng.seed(913+variant*13)
    for x in [4, 355]:
        f.panel((x, 0, x+24, 767), "#353e47")
        for y in range(17, 760, 17):
            f.box((x+7, y, x+15, y+7), "#111416")
    for row in range(14):
        y = 65+row*49
        if variant in (1,2) and (row+variant)%4==0:
            for k in range(6):
                f.line((41,y+6+6*k,347,y+6+6*k),"#3c4747",3)
            continue
        if variant==2 and row in (0,1,4,5,8):
            f.panel((33,y,351,y+44),"#7d8581",2)
            for i in range(12):
                x=44+25*i
                f.box((x,y+6,x+18,y+21),"#151a1d")
                f.label(x+10,y+33,str(1+i),11,"#191e21","mono")
            continue
        f.panel((33, y, 351, y+44), ["#353d43","#4d5658","#36464a"][variant], 2)
        for i in range(6):
            x = 45+37*i
            f.panel((x, y+6, x+32, y+37), "#181c21", 2, True)
            for j in range(4):
                f.box((x+4, y+10+j*5, x+26, y+11+j*5), "#454e55")
            if f.rng.random() < 0.65:
                f.led(x+24, y+32, f.rng.choice(["#ffb537", "#94d03a", "#45edb5"]), 2)
        f.label(298, y+21, "S%02d" % (row+1), 18, "#bcc7c9", "mono")
        f.led(333, y+22, "#92fcdb" if row != 5 else "#ff433d")
    f.panel((32, 8, 351, 56), "#131a21")
    f.label(171,32,["计算节点   A01","存储阵列   B02","楼层配线柜   IDF-03"][variant],21,"#c2c8c8")
    f.led(325, 31, "#7eecff", 5)
    if variant==2:
        for row in (0,4):
            a=78+row*49
            for k in range(6):
                x,y=54+k*25,a+49
                u=329-25*k
                curve=[((1-t)*x+t*u,a+t*49+math.sin(t*math.pi)*(87-8*k))
                       for t in [i/32 for i in range(33)]]
                f.line(curve,"#1c2021",8)
                f.line(curve,["#d0ba63","#5598ab","#ad5131"][k%3],5)
                for end in curve[0],curve[-1]:
                    m,n=end
                    f.box((m-5,n-6,m+5,n+6),"#b8b6ad")
    f.screws((15, 10, 367, 755))
    return f.result((512, 1024))


def _menu():
    f = Face(1280, 320, "#303938")
    f.panel((0, 2, 1279, 318), "#6b665c", 4)
    sections = [
        ("陕西风味", "#91392a", [("油泼扯面", "8"), ("岐山臊子面", "9"), ("腊汁肉夹馍", "7")]),
        ("家常小炒", "#235453", [("西红柿炒蛋", "5"), ("土豆烧牛肉", "12"), ("宫保鸡丁", "8")]),
        ("粥点小食", "#8d5229", [("八宝粥", "2"), ("鸡蛋灌饼", "5"), ("橘子汽水", "3")]),
    ]
    for i, (title, color, dishes) in enumerate(sections):
        x = 13 + 421*i
        f.fade((x, 13, x+410, 307), "#fff6dc", "#e9dec0")
        f.fade((x, 13, x+410, 93), _tint(color, 22), color)
        f.label(x+59, 54, "0%d" % (i+1), 46, "#fff1c0", "mono")
        f.line((x+109, 31, x+109, 78), "#fff1c0", 2)
        f.label(x+252, 53, title, 43, "#fff6db")
        for j, (name, price) in enumerate(dishes):
            y = 132+j*67
            f.label(x+32, y, name, 32, "#392d1e", anchor="lm")
            f.label(x+377, y, price+".00", 30, color, "mono", "rm")
            if j < 2:
                f.line((x+29, y+34, x+381, y+34), "#b5a482", 2)
    f.poly([(80, 13), (298, 13), (599, 307), (355, 307)], (253, 255, 247, 20))
    return f.result((1024, 256), 2)


def _counter():
    f = Face(1200, 400, "#293732")
    f.fade((0, 0, 1199, 175), "#1e302f", "#7b7563")
    # Shallow stainless pans behind the sneeze guard.
    for j, color in enumerate(["#bb8038", "#903520", "#667533", "#cbac54", "#904d32", "#768438"]):
        x = j*196+16
        f.poly([(x+11, 87), (x+167, 87), (x+186, 173), (x-2, 173)], "#c2beb0")
        f.poly([(x+20, 93), (x+156, 93), (x+173, 161), (x+11, 161)], "#383a35")
        for _ in range(130):
            px, py = x+f.rng.randint(24, 150), f.rng.randint(94, 142)
            c = f.rng.choice([color]*7+["#40632d", "#ce4729"])
            f.oval((px, py, px+20, py+11), _tint(c, f.rng.randrange(-33, 43)))
        f.line((x+126, 122, x+169, 50), "#bcb9a7", 7)
    f.box((0, 0, 1199, 170), (136, 214, 209, 30))
    for x in (0, 390, 781):
        f.poly([(x+38, 0), (x+126, 0), (x+262, 169), (x+177, 169)], (231, 255, 255, 27))
    for x in (1, 580, 1172):
        f.panel((x, 0, x+26, 172), "#a9b1af", 3)
    f.panel((1, 169, 1198, 209), "#b3bcb7", 5)
    for j in range(3):
        x = j*400
        f.panel((x+3, 211, x+396, 398), "#777e78", 3)
        f.fade((x+10, 220, x+389, 388), "#bbc0bb", "#7c8686", True)
        f.fade((x+10, 220, x+389, 239), "#626961", "#929c98")
        f.panel((x+132, 247, x+271, 270), "#3d4c4c", 3, True)
        f.screws((x+23, 226, x+375, 377))
    f.box((438, 297, 761, 359), "#19574f")
    f.label(600, 327, "按 需 取 餐    节 约 粮 食", 24)
    return f.result((1024, 512))


def _vending():
    f = Face(384, 768, "#50251d")
    f.panel((4, 4, 379, 763), "#a33426", 6)
    f.label(193, 46, "自动售货机", 35, "#fff3d4")
    f.panel((20, 86, 279, 605), "#223339", 7, True)
    palette = ["#b54530", "#e08721", "#0b7187", "#c1cfbb", "#7d984b", "#414860"]
    for j in range(5):
        y = 96+j*100
        f.fade((29, y, 270, y+98), "#a4cccb", "#243b42")
        for i in range(6):
            if (i, j) in [(2, 1), (3, 1), (5, 2), (2, 3), (0, 4)]:
                continue
            x = 35+i*39
            c = palette[(j+i//2) % len(palette)]
            f.d.rounded_rectangle((x+1, y+15, x+31, y+78), 6, "#acc6ce")
            f.box((x+7, y+9, x+25, y+18), c)
            f.fade((x+1, y+27, x+31, y+70), _tint(c, 30), _tint(c, -51), True)
            f.label(x+16, y+48, ["橘", "茶", "水", "乳", "青", "黑"][(j+i//2) % 6], 18, "#fdf3d2")
            f.line((x+6, y+20, x+6, y+70), (255, 255, 255, 110), 3)
        f.panel((29, y+80, 270, y+98), "#5e727a", 2)
        for i in range(6):
            f.label(51+39*i, y+89, chr(65+j)+str(i+1), 13, "#efffdf", "mono")
    f.poly([(29, 95), (108, 95), (269, 440), (269, 590)], (215, 255, 255, 32))
    f.panel((291, 175, 365, 458), "#293135", 4)
    f.box((299, 194, 357, 245), "#86b3ad")
    f.label(328, 218, "3.00", 20, "#162425", "mono")
    f.label(328, 271, "一卡通", 15)
    for j in range(4):
        for i in range(3):
            x, y = 300+i*20, 295+j*23
            f.panel((x, y, x+15, y+15), "#8d9599", 1)
    f.led(328, 423, "#80e582", 6)
    f.panel((22, 629, 279, 727), "#242824", 6, True)
    f.label(150, 672, "取 货 口", 26, "#b7b7ad")
    for i in range(12):
        f.box((300, 617+i*10, 359, 621+i*10), "#3b1817")
    return f.result((512, 1024))


def _bunk(variant=0):
    from finishes import _fabric
    f = Face(960, 480, "#515345")
    colors=[("#47617b","#697c6c"),("#866952","#9a9993"),("#727781","#556879")]
    f.rng.seed(8025+variant)
    for row, bed in zip((0,230),colors[variant]):
        def cover(x,y,w,h,seed,rgb):
            piece=_fabric(seed,ImageColor.getrgb(rgb),True).resize((w,h),Image.Resampling.LANCZOS)
            mask=Image.new("L",(w,h),0)
            ImageDraw.Draw(mask).rounded_rectangle((0,0,w-1,h-1),h//4,fill=249)
            f.im.paste(piece,(x,y),mask)
        f.fade((16, row, 943, row+187), "#292f2e", "#97998a")
        for x in range(36, 950, 38):
            f.line((x, row, x, row+150), (22, 26, 20, 31), 2)
        cover(43,row+95,209,62,64+variant+row,"#c8c3a8")
        f.d.rounded_rectangle((33, row+141, 927, row+188), 18, "#abb1a3")
        f.box((44, row+157, 919, row+161), "#d4dac9")
        start=390 if variant==1 and not row else 242
        high=78 if variant!=2 else 97
        cover(start,row+high,923-start,188-high,70+variant+row,bed)
        for i in range(start+13,907,[57,44,77][variant]):
            f.line((i,row+high+6,i+10,row+185),(198,202,201,44),5)
            f.line((i+5,row+high+6,i+15,row+185),(56,55,53,38),2)
        if variant!=1:
            for i in range(high+13,186,28):
                f.line((start+6,row+i,919,row+i),(214,230,216,90),3)
        for _ in range(48):
            x=f.rng.randrange(start+10,891)
            f.line((x,row+high+5,x+f.rng.randrange(-19,19),row+178),(38,39,38,22),f.rng.randrange(1,10))
        cover(start+16,row+high+1,96,186-high,90+variant+row,"#b5b4a8")
        f.panel((17, row+188, 942, row+222), "#9da59d", 4)
        f.screws((40, row+197, 916, row+211))
    for x in (3, 929, 735, 885):
        f.panel((x, 1, x+27, 478), "#939e99", 3)
    for y in range(62, 477, 91):
        f.panel((761, y, 886, y+13), "#979f9b", 2)
    for x in [54, 270, 500, 641]:
        f.panel((x, 51, x+14, 190), "#94a09b", 2)
    f.panel((54, 36, 655, 56), "#adb9b2", 4)
    result=f.result((1024,512))
    return ImageOps.mirror(result) if variant==1 else result


def _locker(variant=0):
    f = Face(512, 512, "#232f30")
    f.rng.seed(167+variant)
    for i in range(3):
        x = i*170+2
        c=_tint(["#81958d","#85909a","#918f7d","#8a8f8d"][variant],f.rng.randint(-9,8))
        f.panel((x, 2, x+166, 509), c, 5)
        for y in [48, 405]:
            for j in range(5):
                v = y+j*11
                f.box((x+34, v, x+134, v+4), "#323e40")
                f.box((x+34, v-3, x+134, v-1), "#a5b1a6")
        f.panel((x+35, 123, x+132, 161), "#425459", 3)
        f.box((x+40, 127, x+127, 156), "#dbd7b6")
        f.label(x+83,142,"%02d"%(i+1+variant*3),24,"#424342","mono")
        f.panel((x+119, 221, x+148, 306), "#344446", 3, True)
        f.panel((x+120, 231, x+130, 295), "#c3c5ba", 3)
        f.oval((x+122, 324, x+144, 346), "#bbc1b6", "#2c4142", 3)
        f.line((x+133, 329, x+133, 341), "#333330", 3)
    for _ in range(370):
        x,y=f.rng.randrange(3,496),f.rng.randrange(3,503)
        f.line((x,y,x+f.rng.randrange(1,17),y+f.rng.randrange(-1,4)),(229,228,211,f.rng.randrange(14,69)))
    for x in range(5,500,3):
        h=f.rng.randrange(5,57)
        f.line((x,505,x,505-h),(56,41,28,f.rng.randrange(0,38)),3)
    if variant==0:
        f.box((194,219,271,294),"#d3bf81")
        f.label(233,242,"别忘了",17,"#503620","chalk")
        f.label(233,269,"跑操！",19,"#953328","chalk")
    if variant==1:
        f.box((17,179,107,294),"#dddbcc")
        f.label(61,193,"借用登记",14,"#542b25","print")
        for j in range(6):
            f.line((23,210+j*15,102,210+j*15),"#746c5a")
            f.line((48+j*21,210,48+j*21,285),"#746c5a")
        f.box((33,173,91,183),(197,177,145,170))
    if variant==3:
        for x in (45,211,391):
            f.box((x,356,x+75,378),"#d0cab1")
            f.label(x+38,367,["球衣","护具","球拍"][x//170],14,"#493732","chalk")
    return f.result((512, 512), 6)


def _med():
    f = Face(512, 512, "#516363")
    f.panel((2, 2, 509, 509), "#bcc2bd", 6)
    f.box((13, 13, 497, 76), "#246766")
    f.label(256, 43, "急 救 物 品 柜", 30)
    for side in [0, 244]:
        f.panel((16+side, 88, 250+side, 411), "#839292", 4, True)
        for row in range(3):
            y = 97+row*103
            f.fade((25+side, y, 242+side, y+93), "#203132", "#64736e")
            for col in range(5):
                x = side+31+42*col
                h = f.rng.randrange(47, 78)
                c = f.rng.choice(["#368486", "#8b4532", "#456393", "#6e9774"])
                if row != 2:
                    f.d.rounded_rectangle((x, y+93-h, x+34, y+92), 6, "#634335")
                    f.panel((x+5, y+84-h, x+29, y+94-h), "#d9d9c3", 2)
                else:
                    f.panel((x, y+91-h, x+34, y+93), "#c8d3ca", 2)
                f.box((x, y+104-h, x+33, y+84), "#dae0ce")
                f.box((x, y+104-h, x+33, y+112-h), c)
                for i in range(3):
                    f.line((x+6, y+119-h+i*5, x+29, y+119-h+i*5), "#606556", 2)
            f.panel((22+side, y+94, 243+side, y+100), "#9da6a1", 2)
        f.poly([(side+25, 95), (side+102, 95), (side+242, 331), (side+242, 399),
                (side+190, 399)], (174, 228, 239, 36))
        f.panel((17+side, 417, 249+side, 493), "#a9b7b3")
        f.panel((85+side, 441, 179+side, 461), "#525e5e", 3, True)
    return f.result((512, 512))


def _lounge():
    f = Face(900, 360, "#30221f")
    for x in [38, 784]:
        f.panel((x, 298, x+78, 359), "#4b3022", 5)
    f.d.rounded_rectangle((4, 10, 895, 330), 26, "#462e22")
    for i in range(3):
        x = 75+i*251
        for y, height in [(4, 183), (191, 76)]:
            for k, color in enumerate(["#37261f", "#72513e", "#896247", "#6d4d3b"]):
                f.d.rounded_rectangle((x+k*4, y+k*4, x+246-k*4, y+height-k*4), 22-k*3, color)
        for x1 in [x+73, x+174]:
            for y in [57, 125]:
                for a in [-1, 1]:
                    f.line((x1-34, y-30*a, x1, y, x1+34, y+30*a), "#5f4231", 4)
                f.oval((x1-6, y-6, x1+6, y+6), "#342218", "#997453", 2)
    for x in [3, 828]:
        f.d.rounded_rectangle((x, 121, x+68, 312), 24, "#77523a", "#40291c", 5)
        f.d.rounded_rectangle((x+10, 130, x+56, 167), 17, "#9c7253")
    f.panel((69, 275, 832, 311), "#563422", 5)
    return f.result((1024, 512), 7)


def _gym():
    f = Face(480, 640, "#142d46")
    f.fade((0, 0, 479, 639), "#123854", "#0a1f32")
    f.oval((115, 131, 511, 527), "#eb6035")
    for i in range(8):
        f.line((-5, 482+i*31, 484, 232+i*60), "#eee7d7", 2)
    f.poly([(0, 421), (200, 348), (314, 398), (479, 281), (479, 538), (0, 538)], (6, 33, 51, 191))
    f.label(24, 34, "学生田径协会", 23, "#e8d8b9", anchor="lm")
    f.label(21, 102, "环校长跑", 78, "#fff3dc", anchor="lm")
    f.label(23, 172, "公开组  5 公里", 23, "#fff4de", anchor="lm")
    for i in range(5):
        f.line((21, 321+i*16, 213-i*9, 264+i*16), "#8fced1", 3)
    # Angular silhouette of a sprinter.
    paper = "#fff2d8"
    f.oval((308, 175, 359, 227), paper)
    f.poly([(282, 215), (327, 231), (312, 267), (259, 312), (230, 366),
            (176, 345), (206, 294)], paper)
    f.poly([(278, 216), (206, 205), (137, 270), (149, 278), (217, 238), (252, 249)], paper)
    f.poly([(295, 248), (335, 286), (394, 239), (404, 248), (340, 317), (267, 276)], paper)
    f.poly([(189, 330), (228, 338), (162, 411), (79, 401), (41, 370),
            (65, 358), (87, 375), (152, 370)], "#f8d99e")
    f.poly([(209, 330), (318, 310), (341, 326), (270, 443),
            (292, 470), (257, 461), (239, 443), (284, 354), (211, 374)], paper)
    f.box((0, 533, 479, 639), "#f4e8cc")
    f.label(24, 566, "北操场集合", 31, "#102d42", anchor="lm")
    f.label(24, 606, "本周五晚，提前十分钟检录", 18, "#2c485a", anchor="lm")
    f.label(453, 587, "19:30", 69, "#b3371b", "mono", "rm")
    return f.result((512, 512))


def _records(f,variant):
    """Loose A4 schedules, temporary notes and stapled sheets on a corkboard."""
    red,ink="#803325","#393d39"
    r=random.Random(603+variant)
    def sheet(x,y,w,h,color):
        f.box((x+6,y+8,x+w+6,y+h+8),(32,27,14,136))
        f.box((x,y,x+w,y+h),color)
        f.line((x+3,y+4,x+w-3,y+4),(245,242,229,147),2)
        for v in (x+11,x+w-12):
            f.oval((v-5,y+6,v+5,y+16),"#913c2f","#40271d")
            f.oval((v-3,y+7,v-1,y+10),"#ebaa87")
    if variant==1:
        sheet(54,121,583,328,"#dddac8")
        f.label(344,154,"秋 季 学 期   课 程 表",25,ink,"print")
        for j in range(6):
            y=204+j*40
            x=116+j*93
            f.line((76,y-18,616,y-18),"#686a62")
            f.line((x+35,187,x+35,428),"#686a62")
        f.box((76,186,616,426),outline="#686a62",width=2)
        for j,day in enumerate("一二三四五"):
            f.label(197+93*j,205,"周"+day,17,ink,"print")
            f.label(112,245+40*j,str(j*2+1)+"-"+str(j*2+2),16,ink,"mono")
            for k in range(5):
                val=r.choice(["线性代数","英语","高数","大学物理","电路分析","自习","","",""])
                f.label(197+93*j,245+40*k,val,16,ink,"print")
        sheet(681,137,272,264,"#d5dacf")
        f.label(815,187,"调 课 通 知",29,red,"print")
        f.line((702,212,930,212),red,2)
        for j,t in enumerate(["周三下午的实验课","改在本周五晚七点。","请带好预习报告。"]):
            f.label(708,246+33*j,t,21,ink,"chalk","lm")
        f.label(911,367,"实验中心",17,ink,"print","rm")
    elif variant==2:
        sheet(72,139,235,301,"#d8e1dc")
        f.label(190,179,"阅览室开放时间",23,ink,"bold")
        f.label(190,231,"08:00 – 22:00",25,"#314f50","mono")
        f.line((94,268,282,268),"#494f42")
        for j,t in enumerate(["请勿用书包占座","离开时带走随身物品","废纸请投至回收箱"]):
            f.label(188,304+j*43,t,18,ink,"print")
        sheet(344,112,332,333,"#ebdfc6")
        f.label(510,167,"旧书交换",48,red,"hand")
        for j,t in enumerate(["时间  周六下午两点","地点  一楼大厅","教材与课外书均可交换"]):
            f.label(381,229+39*j,t,23,ink,"chalk","lm")
        for j in range(8):
            x=362+33*j
            f.panel((x,365-r.randint(0,21),x+30,422),r.choice(["#5e7e74","#a46545","#8d413d","#897354"]),2)
        sheet(635,299,318,113,"#e4d390")
        f.label(793,348,"有本电路书落在讲台了",23,ink,"hand")
        f.label(805,381,"封面写着 徐 同学",18,ink,"hand")
    elif variant==3:
        sheet(52,129,318,298,"#dfddd2")
        f.label(212,173,"维修登记簿",29,red,"print")
        for j in range(6):
            y=201+j*35
            f.line((70,y,352,y),"#6b6b60")
        for x in [70,164,270,352]:
            f.line((x,201,x,376),"#6b6b60")
        for j,entry in enumerate([("位置","故障","状态"),("楼梯间","灯不亮","已报"),("走廊","漏水","已修"),("值班室","门锁","待修")]):
            for x,t in zip([116,217,311],entry):
                f.label(x,218+j*35,t,19,ink,"hand" if j else "print")
        sheet(404,153,227,293,"#c2cdcb")
        f.label(519,194,"停电检修",29,red,"print")
        f.label(519,243,"周日  8:00—12:00",19,ink,"regular")
        for j,t in enumerate(["请提前保存文件","关闭仪器电源","离开前检查门窗"]):
            f.label(518,290+j*36,t,19,ink,"print")
        sheet(676,122,271,247,"#ded7bb")
        f.label(811,179,"寻物",34,ink,"hand")
        for j,t in enumerate(["钥匙一串，六把","挂着蓝色塑料牌","捡到请交门房"]):
            f.label(812,221+j*39,t,23,ink,"hand")
        f.line((715,323,899,317),red,2)
    else:
        sheet(50,122,432,329,"#e3dfd2")
        f.label(266,158,"仪器使用记录",28,red,"print")
        for j in range(8):
            f.line((72,193+j*33,461,193+j*33),"#76786f")
        for x in (72,145,310,391,461):
            f.line((x,193,x,424),"#76786f")
        rows=[("组别","设备","状态","签字"),("一组","数字示波器","正常",""),
              ("二组","信号发生器","正常",""),("三组","直流电源","报修",""),("四组","万用表","正常","")]
        for j,row in enumerate(rows):
            for x,t in zip([107,224,350,424],row):
                f.label(x,209+33*j,t,18,red if t=="报修" else ink,"hand" if j else "print")
        sheet(523,147,417,258,"#d7d7ca")
        f.label(727,190,"本周实验安排",30,ink,"print")
        for j,t in enumerate(["周二　示波器的使用","周三　频率响应测量","周五　实验报告答疑"]):
            f.label(581,244+41*j,t,23,ink,"regular","lm")
        f.box((750,359,909,438),"#e1cf83")
        f.label(829,397,"还缺两支表笔",24,"#64372e","hand")
    for x,y in [(647,130),(916,448),(219,459)]:
        f.poly([(x,y),(x+37,y-6),(x+42,y+9),(x+5,y+16)],(242,225,176,126))


def _notice(variant=0):
    f = Face(1024, 512, "#423e32")
    f.panel((3, 3, 1020, 508), "#6c7e83", 5)
    f.panel((17, 16, 1006, 494), "#846242", 5, True)
    bar=["#456154","#4c5e68","#643f35","#575c52","#5d4641"][variant]
    f.fade((22,22,1002,93),bar,_tint(bar,-23))
    head=["信  息  公  告  栏","教  学  安  排","阅  览  园  地","后  勤  通  知","实  验  室  通  知"][variant]
    f.label(512,56,head,39,"#eadfbb","print")
    for i in range(6000):
        x, y = f.rng.randrange(24, 999), f.rng.randrange(93, 484)
        f.line((x, y, x+3, y+1), f.rng.choice(["#8b6c4e", "#73573d", "#ad8462"]), 2)
    if variant:
        _records(f,variant)
        return f.result((1024,512),5)
    # Real notice boards accumulate different paper sizes, handwriting, old
    # tape and overlapping sheets. Give each message its own print hierarchy.
    def pin(sheet, x, y, angle):
        image = sheet.im.convert("RGBA").rotate(angle, Image.Resampling.BICUBIC, expand=True)
        mask = image.getchannel("A")
        f.im.paste("#3f3225", (x+4, y+6, x+4+image.width, y+6+image.height), mask)
        f.im.paste(image, (x, y), mask)
        u = x+image.width//2
        f.oval((u-6, y+8, u+6, y+20), "#982e22", "#511d14")
        f.oval((u-4, y+9, u-1, y+12), "#ffb394")
    ink, red = "#262b28", "#a03225"
    form = Face(247, 327, "#eae7da")
    form.label(123, 42, "停水通知", 33, red, "print")
    form.line((17, 70, 229, 70), red, 2)
    for i, line in enumerate(["因供水管道检修，本周六", "上午八时至十二时教学区", "暂停供水，请大家提前做",
                              "好准备。", "", "      后勤服务中心"]):
        form.label(21, 103+i*31, line, 18, ink, "print", "lm")
    form.d.ellipse((142, 219, 216, 293), outline=(172, 49, 32, 156), width=3)
    form.poly([(223, 327), (247, 302), (247, 327)], "#c1b59e")
    pin(form, 46, 120, -1)
    contest = Face(219, 304, "#21444f")
    contest.label(107, 54, "星火杯", 47, "#ffe1a5", "hand")
    contest.label(108, 100, "科技作品征集", 24, "#faf3cd")
    for j in range(5):
        contest.line((6, 138+17*j, 80+j*10, 138+17*j, 161+j*8, 194+9*j, 218, 194+9*j),
                     (114, 180, 172, 181), 3)
        contest.oval((78+j*10, 134+17*j, 86+j*10, 142+17*j), "#ffc973")
    contest.label(110, 267, "报名请联系各院科协", 18, "#e6ece3")
    pin(contest, 318, 131, 3)
    lost = Face(207, 253, "#efe5c8")
    lost.label(104, 40, "寻物启事", 30, "#422e20", "hand")
    for i, line in enumerate(["昨天中午在竹园餐厅", "丢了一把黑色折叠伞，", "手柄上贴了白胶布。", "捡到请交一楼服务台。", "谢谢！"]):
        lost.label(15, 85+i*31, line, 17, "#323945", "chalk", "lm")
    pin(lost, 553, 123, -3)
    rota = Face(201, 282, "#d6dfd9")
    rota.label(100, 39, "值班安排", 24, ink, "print")
    for j, day in enumerate(("周一", "周二", "周三", "周四", "周五")):
        y = 74 + j*36
        rota.box((13, y-18, 187, y+18), outline="#595f5a")
        rota.line((65, y-18, 65, y+18), "#595f5a")
        rota.label(39, y, day, 16, ink, "regular")
        rota.label(124, y, "第"+"三一五二四"[j]+"组", 20, "#354a65", "hand")
    pin(rota, 781, 149, 1)
    note = Face(170, 98, "#e9ca78")
    note.label(85, 34, "借的转接头", 23, "#493d2a", "hand")
    note.label(85, 70, "还到值班室", 24, "#802e1a", "hand")
    pin(note, 624, 361, 6)
    f.box((673, 360, 747, 379), (250, 236, 208, 144))
    return f.result((1024, 512), 5)


def _radio():
    f = Face(768, 512, "#192125")
    f.panel((5, 5, 762, 506), "#494f51", 7)
    f.panel((30, 22, 737, 95), "#192127", 4, True)
    f.label(53, 58, "应 急 广 播 控 制 台", 36, "#edf0d8", anchor="lm")
    f.label(707, 59, "PA-600", 28, "#b6c0bf", "mono", "rm")
    f.panel((37, 117, 541, 272), "#102b2c", 6, True)
    for y in range(135, 260, 18):
        f.line((54, y, 525, y), "#21423e")
    for x in range(55, 528, 6):
        h = f.rng.randint(1, 46) * (.6+.4*math.cos(x/26))
        f.line((x, 176-h, x, 176+h), "#6ae1af", 3)
    f.label(292, 239, "本地话筒    CH 01", 21, "#9ce2b9")
    for y in [136, 180, 224]:
        f.led(589, y+6, "#ffbd43" if y == 224 else "#73d373", 8)
        f.label(665, y+6, ["电源", "线路", "待机"][(y-136)//44], 23, "#f3eace")
    f.panel((37, 293, 541, 393), "#dad4be", 5)
    f.label(289, 341, "紧急广播", 54, "#251f18")
    f.panel((37, 404, 541, 477), "#75291f", 4)
    f.label(289, 439, "非紧急情况请勿使用", 31, "#fff2d9")
    for radius, color in [(90, "#292820"), (80, "#a5aaa8"), (71, "#411e17"), (64, "#ad2017"), (54, "#ec3120")]:
        f.oval((642-radius, 385-radius, 642+radius, 385+radius), color)
    f.d.arc((593, 334, 689, 430), 197, 316, "#fe9276", 7)
    f.label(642, 385, "启动", 32, "#fff9d8")
    f.screws((17, 17, 750, 494))
    return f.result((1024, 512))


def _power():
    f = Face(512, 512, "#363c3b")
    f.panel((6, 6, 505, 505), "#92958b", 8)
    f.panel((27, 24, 484, 487), "#70766f", 4, True)
    f.panel((44, 44, 467, 126), "#e6b53f", 6)
    f.label(256, 83, "卷帘门电源", 44, "#1d2020")
    f.panel((45, 143, 465, 397), "#282d2c", 5, True)
    f.poly([(144, 168), (65, 313), (223, 313)], "#f6cd4c")
    f.line((144, 183, 78, 305, 211, 305, 144, 183), "#1e231f", 5)
    f.poly([(149, 207), (121, 257), (143, 252), (133, 291), (170, 236),
            (145, 243), (164, 207)], "#1d231e")
    f.label(144, 351, "当心触电", 26, "#ebe2c2")
    f.panel((251, 161, 442, 378), "#b0b2a8", 5)
    f.led(279, 196, "#ffa436", 9)
    f.label(351, 197, "总 开 关", 24, "#282f29")
    f.oval((273, 220, 418, 365), "#222d29")
    f.oval((284, 231, 407, 354), "#086342")
    f.oval((289, 235, 400, 339), "#16bd69")
    f.d.arc((297, 242, 393, 333), 190, 321, "#7af79b", 7)
    f.label(345, 287, "合闸", 34, "#fafff2")
    f.box((47, 412, 463, 469), "#283536")
    f.label(255, 439, "动 力 配 电 箱", 26, "#dcdcc7")
    f.screws((20, 20, 491, 491))
    return f.result((512, 512), 6)


def _shutters():
    f = Face(512, 512, "#2a3131")
    for y in range(0, 491, 22):
        c = f.rng.randint(-9, 9)
        f.fade((12, y, 499, y+20), _tint("#9ba6a7", c), _tint("#677479", c))
        f.line((13, y+1, 499, y+1), "#bbc8c9", 2)
        f.line((13, y+17, 499, y+17), "#475052", 2)
    for _ in range(840):
        x, y = f.rng.randint(15, 496), f.rng.randint(0, 500)
        f.line((x, y, x+1, y+f.rng.randrange(3, 66)), (75, 39, 20, f.rng.randint(4, 37)), 2)
    for i in range(27):
        f.line((12+i, 0, 12+i, 510), (19, 22, 23, 140-i*5))
        f.line((499-i, 0, 499-i, 510), (19, 22, 23, 140-i*5))
    for x in [0, 498]:
        f.panel((x, 1, x+13, 510), "#54605f", 2)
    f.panel((15, 479, 496, 509), "#4c5656", 4)
    # Pulls and locking shoes are built out from the curtain in the map.
    return f.result((512, 512), 6)


def _drawers():
    """A low workbench has shallow drawers in place of full-height lockers."""
    f=Face(972,292,"#293538")
    for col in range(4):
        x=7+240*col
        for row in range(2):
            y=7+138*row
            f.panel((x,y,x+235,y+130),"#82928e",5)
            f.panel((x+56,y+53,x+184,y+91),"#253435",4,True)
            f.panel((x+54,y+49,x+185,y+65),"#bbc2bc",3)
            f.panel((x+66,y+13,x+174,y+43),"#485255",2)
            f.box((x+71,y+17,x+169,y+39),"#e1d7b8")
            f.label(x+119,y+29,str(col+1)+" - "+str(row+1),19,"#313c3e","mono")
            f.screws((x+9,y+12,x+226,y+114))
        for _ in range(125):
            u,v=x+f.rng.randint(4,227),f.rng.randint(11,270)
            f.line((u,v,u+2,v+f.rng.randint(6,17)),(71,47,23,f.rng.randint(12,46)))
    return f.result((512,128))


def _rare_books():
    """Flat archival folios for the library's waist-high cases."""
    f=Face(960,276,"#725038")
    f.panel((9,9,950,266),"#30281e",5,True)
    for col in range(4):
        x=24+232*col
        for j in range(4):
            y=26+j*56
            x0=x+f.rng.randint(-4,4)
            f.panel((x0,y,x0+215,y+49),["#6b4232","#415455","#99865d","#5f4837"][col],3)
            f.box((x0+36,y+9,x0+168,y+40),"#c9be9c")
            f.label(x0+102,y+24,["校史资料","学报合订本","文献目录","院系沿革"][col],18,"#493022","print")
            f.label(x0+192,y+24,f"{j+1:02}",17,"#efe3be","mono")
    for x in [22,256,491,727]:
        f.poly([(x,12),(x+82,12),(x+218,260),(x+136,260)],(175,210,218,25))
    return f.result((512,128))


_FAMILIES = {
    "books":(_books,4), "blackboard":(_blackboard,4), "bunk":(_bunk,3),
    "locker":(_locker,4), "lab":(_lab,3), "rack":(_rack,3), "notice":(_notice,5),
}


def _family_choice(name,room,level,index,span,height):
    if name=="notice":
        if room=="lib":return 2
        if room in ("a","c","e"):return 1
        if room in ("b","g","xy1"):return 4
        if room=="f":return [1,4,0,4,3,1][level-1]
        return 3 if room in ("ht","dx","zy","community") and (level+index)%2 else 0
    if name=="blackboard":
        if room=="f" and level==3:return 3
        if room=="b":return 2
        if room=="d" and level==3:return 1
        return index%3
    if name=="locker":
        if span/height>2:return "drawers"
        if room=="sport":return 3
        return (index+1)%2+1 if room not in ("zy","ht","dx","community") else index%3
    if name=="books" and span/height>3:
        return "folio"
    return index%_FAMILIES[name][1]


def dress(scene):
    """Assign material variations to existing brush faces only."""
    from finishes import FLOORS
    counts={}
    for item in scene.boxes:
        if item.owner is not None:
            continue
        x,y,z,X,Y,Z = item.b
        w,d,h = X-x,Y-y,Z-z
        faces = item.mats
        if all(m == "xdu/tube" for m in faces) and h < min(w,d):
            # Lamp bodies are painted steel. Only the downward diffuser emits.
            faces[:] = ["xdu/silver"]*6
            faces[4] = "xdu/tube" if w>=d else "xdu/tube__v"
            item.mode = "fit"
            continue
        if "xdu/inside" in faces and item.mode=="tile" and h>100:
            level=min(range(6),key=lambda n:abs(FLOORS[n]-z))+1
            suffix = "__full" if h>222 else "" if level==1 else "__"+str(level)
            for i in range(4):
                if faces[i]=="xdu/inside":
                    faces[i]+=suffix
        # Thin mattresses and pillows in the open upper-storey dorm frames.
        if len(set(faces))==1 and h<=10:
            name=None
            if faces[0]=="xdu/plaster" and 138<=w<=180 and 51<=d<=67 and z>206:
                name="sheet"
            elif faces[0]=="xdu/tile" and 26<=w<=43 and 39<=d<=48 and z>206:
                name="pillow"
            elif faces[0] in ("xdu/sage","xdu/blue") and 54<=w<=64 and 50<=d<=64 and z>206:
                name="quilt" if faces[0]=="xdu/blue" else "quilt__2"
            if name:
                faces[:]=["xdu/"+name]*6
                item.mode="fit"
                continue
        if all(m=="xdu/iron" for m in faces) and h in (61,52):
            if h==61 and 148<=w<=152 and d==14:
                faces[2]=faces[3]="xdu/iron__lintel"
                item.mode="fit"
                continue
            if h==52 and z>=600 and ((w==314 and d==20) or (w==12 and 147<=d<=154)):
                a=2 if w>d else 0
                faces[a]=faces[a+1]="xdu/iron__rail"
                item.mode="fit"
                continue
        if "xdu/counter" in faces and h<45:
            faces[:]=["xdu/locker__drawers" if m=="xdu/counter" else m for m in faces]
        if item.mode!="fit":continue
        for i,m in enumerate(faces[:4]):
            name=m.removeprefix("xdu/")
            if name not in _FAMILIES:continue
            level=sum(z>=p-8 for p in FLOORS)
            building=next((k for k,cx,cy,W,H in scene.buildings
                           if abs(x+X-2*cx)<=W+2 and abs(y+Y-2*cy)<=H+2),None)
            group=(name,building,level)
            if group not in counts:
                counts[group]=sum(map(ord,building or ""))+level
            index=counts[group]
            counts[group]+=1
            n=_family_choice(name,building,level,index,d if i<2 else w,h)
            if n:
                for j in range(4):
                    if faces[j]==m:faces[j]=m+"__"+str(n)
            break


def _innerpane(warm):
    """Four bays with a high awning sash, viewed from the room at night."""
    from PIL import ImageFilter
    f=Face(1200,480,"#526875")
    r=random.Random(871+warm)
    f.fade((0,0,1199,479),"#263850","#91a5af" if not warm else "#b5a788")
    # Distant dormitory blocks and the dim windows of the opposite wing.
    for x,y,w in ([(-40,186,520),(476,297,238),(719,128,574)] if warm else
                  [(-60,112,472),(427,303,375),(872,197,460)]):
        f.fade((x,y,x+w,479),"#384f62","#273845")
        f.box((x-3,y-6,x+w+3,y),"#2a424e")
        f.box((x+63,y-23,x+136,y-5),"#314857")
        f.line((x+75,y-42,x+75,y-18),"#314857",2)
        for yy in range(y+16,460,47):
            f.line((x,yy+29,x+w,yy+29),"#4e616c",2)
            for xx in range(x+12,x+w-25,36):
                tint=r.choice(["#ffc782","#e6d8a6","#a8ced2"]) if r.random()<(.105 if warm else .065) else "#182c3b"
                f.box((xx,yy,xx+20,yy+20),tint)
                f.line((xx+10,yy,xx+10,yy+22),"#304957",2)
                f.line((xx,yy+6,xx+20,yy+6),"#304957")
    def branch(x,y,angle,length,depth):
        end=x+length*math.sin(angle),y-length*math.cos(angle)
        f.line((x,y,*end),"#142934",max(1,depth*depth//3))
        if depth:
            for a in (-1,1):
                branch(*end,angle+a*r.uniform(.12,.69),length*r.uniform(.57,.83),depth-1)
        else:
            for _ in range(16):
                a,b=r.gauss(end[0],13),r.gauss(end[1],9)
                f.oval((a,b,a+r.randint(4,14),b+r.randint(3,9)),(13,34,37,r.randint(65,199)))
    for x in ([392,961] if warm else [265,798]):
        branch(x,496,r.uniform(-.36,.36),r.randint(110,140),7)
    f.im.paste(f.im.filter(ImageFilter.GaussianBlur(1.65)))
    for x in range(32,1150,288):
        f.poly(((x+28,23),(x+96,23),(x+235,445),(x+129,445)),(195,225,232,13))
        f.line((x+31,74,x+206,54),(218,233,220,47),7)
    for _ in range(770):
        x,y=r.randrange(1200),r.randrange(445)
        f.line((x,y,x-r.randint(0,2),y+r.randrange(2,38)),(190,215,219,r.randint(5,33)))
        f.oval((x-2,y-2,x+1,y+1),(210,223,226,r.randrange(15,71)))
    # Compression seals, profiled aluminium, small levers and awning latches.
    for i in range(4):
        x=24+289*i
        for y,b in [(19,121),(122,439)]:
            f.box((x,y,x+290,y+8),(5,13,17,130))
            f.box((x,y,x+6,b),(5,13,17,115))
            f.d.rectangle((x,y,x+289,b),outline="#222c2c",width=15)
            f.d.rectangle((x,y,x+289,b),outline="#636d71",width=11)
            f.d.rectangle((x+2,y+2,x+286,b-2),outline="#b0b4ad",width=8)
            f.line((x+3,b-3,x+3,y+2,x+286,y+2),"#d6d9c9",2)
            f.line((x+10,b-10,x+10,y+10,x+281,y+10),"#4a5350",2)
        f.panel((x+122,110,x+163,126),"#888e89",2)
        f.box((x+137,115,x+148,132),"#575c5a")
        lx=x+278 if i%2==0 else x+5
        f.panel((lx-3,279,lx+6,315),"#606967",2)
        f.panel((lx-1,296,lx+7,345),"#b1af9f",2)
    for t in range(2):
        x=t*1171
        f.fade((x,0,x+28,459),"#5d605c","#a0a49e",True)
        f.line((x+23,0,x+23,455),"#3a403e",4)
    f.panel((2,0,1197,21),"#7f8783",3)
    f.fade((0,439,1199,459),"#606363","#bfbfb0")
    f.panel((1,459,1198,479),"#7d807c",3)
    for _ in range(250):
        x,y=r.randrange(1190),r.randrange(437,478)
        f.oval((x,y,x+r.randrange(2,19),y+2),(73,54,35,r.randrange(12,61)))
    if warm:
        for edge,sgn,count in [(16,1,196),(1184,-1,138)]:
            for t in range(count):
                bottom=449+7*math.sin(t*.16)
                a=math.sin(t*.146)+.54*math.sin(t*.313)
                shade=int(126+a*32+10*math.sin(t*.031)+r.randrange(-6,5))
                f.line([(edge+sgn*(t-t*.29*math.sin(y*.0057)+y*.024),y)
                        for y in range(6,int(bottom),5)],(shade+14,shade-4,shade-29),3)
    else:
        for i,n in enumerate((14,6,3,18)):
            x=23+289*i
            for j in range(n):
                y=12+16*j
                skew=int((i-1.5)*j*.37)
                f.poly([(x,y+12),(x+290,y+12+skew),(x+290,y+19+skew),(x,y+19)],(15,21,23,94))
                f.line((x,y+6,x+290,y+6+skew),_tint("#999e9b",r.randint(-17,7)),12)
                f.line((x,y,x+290,y+skew),"#d1d5cc",2)
                f.line((x,y+12,x+290,y+12+skew),"#575f61",2)
            for p in (39,250):
                f.line((x+p,8,x+p,10+16*n),(76,79,74,140),3)
            f.line((x+273,6,x+273,309),"#a6aaa2",2)
            f.oval((x+270,305,x+276,319),"#b6b8ac")
    return f.result((1024,512),6)


def make() -> dict[str, Image.Image]:
    """Build every furniture face with just Pillow and installed system fonts."""
    tiles={paint.__name__[1:]: paint() for paint in (
        _podium, _pc, _menu, _counter, _vending, _med,
        _lounge, _gym, _radio, _power, _shutters,
    )}
    for name,(factory,count) in _FAMILIES.items():
        for index in range(count):
            tiles[name+("__"+str(index) if index else "")]=factory(index)
    tiles["locker__drawers"]=_drawers()
    tiles["books__folio"]=_rare_books()
    tiles["innerpane_warm"]=_innerpane(True)
    tiles["innerpane_cold"]=_innerpane(False)
    import roomlife
    tiles.update(roomlife.materials())
    for key,im in tiles.items():
        if not key.startswith(('innerpane','trays','duvet','deadmonitor')):
            tiles[key]=roomlife.weather(key,im)
    return tiles
