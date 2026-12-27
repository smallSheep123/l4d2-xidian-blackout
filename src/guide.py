"""Illustrated campaign map using the playable street grid and mission order."""

from functools import lru_cache
import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from campaign import CHAPTERS
from checkpoints import APPROACH, STOPS


INK = "#102c36"
NIGHT = "#0d242e"
PAPER = "#f5f2e6"
MINT = "#79dbbc"
TURF = "#d3e1ca"
TEAL = "#17576a"
ORANGE = "#ffb838"
FLAME = "#b64520"
RED = "#b02e34"
GREEN = "#006c57"
SCALE = 2
CHAPTER_COLORS = ("#007663", "#b33b32", "#1b5eaa", "#773e92")
ACCENTS = ("#81eac5", "#ff9f80", "#90c9ff", "#d9abfa")


@lru_cache(maxsize=128)
def _font(n, mono=False):
    faces = (["consolab.ttf", "DejaVuSansMono-Bold.ttf"] if mono else []) + [
        os.getenv("XDU_FONT", "msyhbd.ttc"), "NotoSansCJK-Bold.ttc", "NotoSansCJK-Regular.ttc"]
    for f in faces:
        try:
            return ImageFont.truetype(f, n * SCALE)
        except OSError:
            continue
    raise OSError("Provide a Chinese TrueType font in XDU_FONT.")


def _scaled(vals):
    return tuple(round(v*SCALE) for v in vals)


class Sheet:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.image = Image.new("RGB", (w*SCALE, h*SCALE), bg)
        self.d = ImageDraw.Draw(self.image)

    def box(self, x, y, X, Y, fill, outline=None, width=1, radius=0):
        self.d.rounded_rectangle(_scaled((x, y, X, Y)), round(radius*SCALE), fill, outline, round(width*SCALE))

    def circle(self, x, y, r, fill, outline=None, width=1):
        self.d.ellipse(_scaled((x-r, y-r, x+r, y+r)), fill, outline, round(width*SCALE))

    def line(self, xy, color, width=1):
        self.d.line(_scaled(xy), color, round(width*SCALE), joint="curve")

    def polygon(self, xy, color):
        self.d.polygon(_scaled(xy), color)

    def text(self, x, y, label, size, color=INK, anchor="mm", mono=False, limit=None, halo=None):
        if limit:
            while size > 12 and self.width(label, size, mono) > limit:
                size -= 1
        self.d.text(_scaled((x, y)), label, fill=color, font=_font(size, mono), anchor=anchor,
                    stroke_width=SCALE*2 if halo else 0, stroke_fill=halo)

    def width(self, label, n, mono=False):
        return self.d.textlength(label, font=_font(n, mono))/SCALE

    def badge(self, x, y, label, color, size=25, fg=PAPER):
        w = self.width(label, size)/2 + 15
        h = size*.84
        x = min(self.w-w-6, max(w+6, x))
        y = min(self.h-h-6, max(h+6, y))
        self.box(x-w, y-h, x+w, y+h, color, PAPER, 2, 7)
        self.text(x, y-1, label, size, fg)

    def icon(self, x, y, kind, r=24):
        color = {"spawn": GREEN, "radio": RED, "charge": ORANGE}[kind]
        self.circle(x+1, y+3, r+2, "#324a48")
        self.circle(x, y, r+2, color, INK if kind == "charge" else PAPER, 3)
        if kind == "charge":
            self.polygon((x+2, y-r*.78, x-r*.5, y+3, x-2, y+3,
                          x-5, y+r*.78, x+r*.52, y-3, x+3, y-3), INK)
        elif kind == "spawn":
            self.polygon((x-r*.68, y, x+r*.52, y-r*.64, x+r*.29, y, x+r*.52, y+r*.64), PAPER)
        elif kind == "radio":
            self.circle(x, y-3, 4, PAPER)
            self.line((x, y-3, x, y+r*.65), PAPER, 3)
            for a in (140, -40):
                for d in (.39, .67):
                    self.d.arc(_scaled((x-r*d, y-3-r*d, x+r*d, y-3+r*d)), a, a+80, PAPER, 3*SCALE)


def _terrain(s, p, project):
    """Layer all road brushes first, so line casings do not cross intersections."""
    surfaces = {}
    for obj in s.boxes:
        x, y, z, X, Y, Z = obj.b
        left, top = project(x, Y)
        right, bottom = project(X, y)
        if left >= p.w or right <= 0 or top >= p.h or bottom <= 0:
            continue
        material = obj.mats[0].split("/")[-1]
        if (not z and Z <= 5) or material in ("leaves", "leaf2", "flower", "seat"):
            surfaces.setdefault(material, []).append((left, top, right, bottom))
        if (obj.structural or material == "residence") and z == 0 and Z > 150 and material in ("residence", "faculty", "campus"):
            surfaces.setdefault("block", []).append((left, top, right, bottom))
        if "xdu/strip" in obj.mats or "xdu/bus" in obj.mats:
            surfaces.setdefault("obstacle", []).append((left, top, right, bottom))
    import precinct
    p.image.paste(precinct.ground(True).resize(p.image.size,Image.Resampling.LANCZOS))
    surfaces['block']=[(*project(l,t),*project(r,b)) for l,b,r,t,_ in s.wing_shapes]
    for l, t, r, b in surfaces.get("block", []):
        p.box(l+4, t+6, r+4, b+6, "#a3b1a6", radius=2)
        p.box(l, t, r, b, "#b6c0b5", "#87998e", 2, 2)
        p.box(l+5, t+5, r-5, b-5, None, "#dadfd1", 2)
        p.line((l+9, (t+b)/2, r-9, (t+b)/2), "#a5b1a9", 3)
    canopy = {"tree": (9, "#7ca778"), "pine": (9, "#568367"),
              "cherry": (7, "#cb8f81"), "bush": (5, "#82aa79")}
    for obj in s.props:
        x, y = project(*obj["origin"][:2])
        if obj["kind"] in canopy:
            radius, col = canopy[obj["kind"]]
            p.circle(x+1, y+2, radius, "#8ca38b")
            p.circle(x, y, radius, col)
            p.circle(x-2, y-2, radius*.54, "#a4c39a" if obj["kind"] != "cherry" else "#eba993")
        elif obj["kind"] == "van":
            p.box(x-19, y-5, x+19, y+5, "#7c8785", radius=2)
    for l, t, r, b in surfaces.get("obstacle", []):
        p.box(l, t-1, r, b+1, "#99563e", radius=1)
    for start, y, _, _, width, n, step, rise in s.ramps:
        l, t = project(start, y+width/2)
        r, b = project(start+2*n*step+(1344 if rise < 0 else 360), y-width/2)
        if rise < 0:
            p.box(l, t, r, b, "#42545a", "#243c42", 2)
            for q in range(n):
                dx = step*(q+.5)/12
                for X in (l+dx,r-dx):
                    p.line((X,t+1,X,b-1),"#b2beba",1)
            continue
        p.box(l, t, r, b, "#976c46", "#6c5a3b", 1)
        for i in range(1, 8):
            x = l+(r-l)*i/8
            p.line((x, t+1, x, b-1), "#e4c79f", 1.5)


def _point(entity):
    return tuple(float(c) for c in entity["origin"].split()[:2])


def _levels(s):
    """Pair the mission floor with the highest floor actually built."""
    goals = [g["pos"] for stage in s.route for g in stage["goals"]]
    levels = {}
    for key, x, y, w, d in s.buildings:
        if key == "sport":
            continue
        floors = sorted(f["z"] for f in s.upper if f["bounds"][0] < x < f["bounds"][2]
                        and f["bounds"][1] < y < f["bounds"][3])
        if key=='ht':floors=sorted(set(floors))
        if not floors:
            continue
        hits = [floors.index(z)+2 for u, v, z in goals if z in floors
                and (key=='ht' and y+820<v<y+1412 and x-1200<u<x+700 or abs(x-u)<w/2 and abs(y-v)<d/2)]
        levels[key] = (max(hits, default=1), len(floors)+1)
    return levels


def _landmarks(s, p, project, targets):
    # Draw labels over the actual blueprints. Every accessible building has a supply drop.
    levels = _levels(s)
    for key, x, y, w, d in s.buildings:
        cx, cy = project(x, y)
        l, t = project(x-w/2, y+d/2)
        r, b = project(x+w/2, y-d/2)
        charge = targets.get("switch_"+key)
        name = s.styles["name_"+key][0].split(" · ")[0].replace(" ", "")
        if key == "ht":
            name = "海棠18号楼"
        bg, edge = (FLAME, "#893519") if charge else (TEAL, "#123e4c")
        if key == 'ht':
            from haitang import parts
            for a,g,c,o in parts:
                u,v=project(x+a,y+o)
                U,V=project(x+c,y+g)
                p.box(u,v,U,V,bg,edge,2)
        if key == "sport":
            p.circle(cx+5, cy+7, 115, "#839584")
            p.circle(cx, cy, 115, TEAL, edge, 4)
            p.circle(cx, cy, 105, None, "#669099", 3)
            p.circle(cx, cy, 97, None, "#669099", 1)
            for dy, title in ((-52, "北看台"), (52, "南看台")):
                p.box(cx-58, cy+dy-17, cx+58, cy+dy+17, "#16433f", "#8aceb8", 2, 6)
                p.text(cx+11, cy+dy-1, title, 21, MINT)
                p.line((cx-44, cy+dy, cx-26, cy+dy), PAPER, 5)
                p.line((cx-35, cy+dy-9, cx-35, cy+dy+9), PAPER, 5)
        else:
            p.box(l+4, t+7, r+4, b+7, "#97a79c", radius=4)
            p.box(l, t, r, b, bg, edge, 3, 4)
            p.box(l+6, t+6, r-6, b-6, None, "#d27d45" if charge else "#487884", 2)
            for a in [t, b]:
                p.line((cx-10, a, cx+10, a), PAPER, 4)
            for a in [l, r]:
                p.line((a, cy-8, a, cy+8), PAPER, 4)
        if key in levels:
            tx, span = cx, r-l-16
            if charge:
                px, py = project(*charge)
                p.icon(px, py, "charge", 19)
                tx, span = (px+23+r-6)/2, r-px-31
            goal, height = levels[key]
            p.text(tx, cy-14, name, 26, PAPER, limit=span)
            p.box(tx-38, cy+2, tx+38, cy+26, NIGHT, radius=5)
            p.text(tx-16, cy+14, f"{goal}F", 21, ORANGE, mono=True)
            p.text(tx+1, cy+14, "/", 18, "#8facad", mono=True)
            p.text(tx+17, cy+14, f"{height}F", 20, PAPER, mono=True)
        elif charge:
            px, py = project(*charge)
            p.icon(px, py, "charge", 21)
            label_x = (px+23+r-6)/2
            if key == "zcant":
                p.text(label_x, cy-17, "竹园", 25, PAPER)
                p.text(label_x, cy+14, "餐厅", 25, PAPER)
            else:
                p.text(label_x, cy-3, name, 29, PAPER, limit=r-px-34)
        elif key in ("dc","zc"):
            for i, char in enumerate(name):
                p.text(cx, cy+(i-1.5)*37, char, 31, PAPER)
        elif key == "swim":
            for n in range(6):
                p.line((l+21,t+17+n*3,r-21,t+17+n*3),"#7ab5bc",1.5)
            p.text(cx,cy+10,name,27,PAPER,limit=r-l-22)
        elif key == "act":
            p.text(cx, cy-15, "大学生", 24, PAPER)
            p.text(cx, cy+15, "活动中心", 22, PAPER)
        else:
            p.text(cx, cy-1, name, 29 if len(name) <= 3 else 26, PAPER,
                   limit=180 if key == "sport" else r-l-17)

    for level in s.upper:
        if 'from_z' in level:
            continue
        for x,y,dx,dy,w,n,run,rise in level["stairs"]:
            sx,sy=project(x,y)
            for i in range(5):
                xx=sx+(4*i-12 if level["z"] == 160 else 4+6*i)*dx
                p.line((xx,sy-7,xx,sy+7), MINT if level["z"] == 160 else "#405e69", 3)

    for name, x, y in s.labels:
        cx, cy = project(x, y)
        if name in ("北操场", "南操场", "南区球场", "游泳池"):
            p.badge(cx, cy, name, "#35675b" if name != "游泳池" else "#26748f", 23)
        elif name in ("射电望远镜模型","西小电喷泉"):
            p.badge(cx,cy,name,"#44635c",17)
        elif name in ("北门", "西门", "东南门"):
            p.badge(cx, cy, name, INK, 24)
        elif name == "竹园23号楼":
            # Passage between the clinic and the two accommodation wings.
            for delta in (-29,29):
                p.box(cx-71,cy+delta-17,cx+71,cy+delta+17,"#6a8079","#4f6963",2,3)
                p.line((cx-60,cy+delta,cx+60,cy+delta),"#afc0a9",3)
            p.badge(cx,cy,name,INK,23)

    # Use the sign entities to match the roads even after a name change.
    for i, (x, y) in enumerate([(255, 813), (221, 666), (245, 580), (637, 483), (233, 372)]):
        name = s.styles["road"+str(i)][0]
        p.text(x*2, (1000-y)*2-1, name, 23, "#486255", halo="#fcf9ef")
    p.text(1138, 2120, "南 社 区 住 宅 组 团", 23, "#5d7964", halo="#fcf9ef")
    for name, x, y in s.labels:
        if name == "礼仪广场":
            u, v = project(x, y)
            p.badge(u, v-46, name, INK, 24)
    p.icon(*project(*targets["broadcast"]), "radio", 19)


# Screen-space label positions beside each mission group, in campus grid units.
MARKERS = [(885, 574), (796, 730), (718, 457), (935, 427), (344, 327), (90, 213),
           (148, 407), (312, 545), (467, 683), (566, 860), (259, 902), (123, 755)]


def _paths(s, p, project, targets):
    """Draw the ordered targets as a schematic, behind the street labels."""
    from campus import FINALE
    decks = {}
    for x,y,_,_,_,n,step,rise in s.ramps:
        span = 2*n*step+(1344 if rise < 0 else 360)
        decks[x+span//2,y] = [(x-60,y), (x+span+60,y)]
    outside = [floor for floor in s.upper if 'from_z' not in floor and floor['stairs']]
    for i in range(len(CHAPTERS)):
        if i == 0:
            points = [targets['spawn']]
        else:
            x, y = STOPS[i-1]
            points = [(x, y), (x-380, y)]
        finish = (APPROACH[i], STOPS[i]) if i < len(STOPS) else (FINALE, s.escape)
        stops = [goal['pos'] for stage in s.route if stage['chapter'] == i+1
                 for goal in stage['goals']]
        for (x, y, z), following in zip(stops, stops[1:]+[finish[0]]):
            if (x, y) in decks:
                ends = sorted(decks[x, y], key=lambda q: math.dist(q, points[-1]))
                points.extend(ends)
            elif z == 160:
                # Enter the court through the north tunnel. Go around the rail at
                # the lower corner before going up the stairs.
                points.extend([(x,y+390),(x,y-290),(x-904,y-290),(x-904,y-171),
                               (x-904,y),(x,y),(x+904,y),
                               (x+904,y-171),(x+904,y-290)])
            elif (x,y)==(-4442,10237):
                points.extend([(-2652,9754),(-4880,9754),(-4880,10246),(-4880,10000),(-3870,10000),
                               (-3870,10237),(x,y),(-3870,10237),(-3870,10000),(-4880,10000),(-4880,9754),(-2652,9754)])
            elif z == 154 or z >= 206:
                # Show the outside stairs instead of a line through the facade.
                level = next(f for f in outside if f['bounds'][0] < x < f['bounds'][2]
                             and f['bounds'][1] < y < f['bounds'][3])
                stairs = [(u-45*dx, v-45*dy) for u,v,dx,dy,*_ in level['stairs']]
                points.append(min(stairs, key=lambda q: math.dist(q, points[-1])))
                points.append((x, y))
                points.append(min(stairs, key=lambda q: math.dist(q, following[:2])))
            else:
                points.append((x, y))
        points.extend(finish)
        projected = [project(*pt) for pt in points]
        xy = [q for pt in projected for q in pt]
        p.line(xy, PAPER, 13)
        p.line(xy, CHAPTER_COLORS[i], 7)
        for (x, y), (u, v) in zip(projected, projected[1:]):
            length = math.hypot(u-x, v-y)
            if length < 113:
                continue
            ax, ay = (u-x)/length, (v-y)/length
            for d in range(80, int(length)-22, 172):
                X, Y = x+d*ax, y+d*ay
                p.polygon((X+10*ax, Y+10*ay, X-10*ax+11*ay, Y-10*ay-11*ax,
                           X-10*ax-11*ay, Y-10*ay+11*ax), CHAPTER_COLORS[i])


def _milestones(s, p, project, targets):
    from campus import FINALE
    for n, (stage, (i, j)) in enumerate(zip(s.route, MARKERS), 1):
        x, y = 2*i, (1000-j)*2
        p.circle(x+1, y+3, 30, "#58766b")
        p.circle(x, y, 30, CHAPTER_COLORS[stage["chapter"]-1], PAPER, 4)
        p.text(x, y-1, f"{n:02d}", 32, PAPER, mono=True)
    for idx, pos in enumerate(STOPS):
        x, y = project(*pos)
        p.box(x-30, y-24, x+30, y+33, INK, PAPER, 3, 4)
        p.polygon((x-35, y-17, x, y-43, x+35, y-17), PAPER)
        p.polygon((x-28, y-17, x, y-38, x+28, y-17), INK)
        p.text(x, y+3, f"S{idx+1}", 30, ORANGE, mono=True)
    x, y = project(*targets["spawn"])
    p.icon(x, y, "spawn", 24)
    p.badge(x-6, y-58, "东门出发", GREEN, 25)
    x, y = project(*s.escape)
    p.circle(x, y, 25, RED, PAPER, 3)
    p.line((x-9, y+12, x-9, y-12), PAPER, 3)
    p.polygon((x-8, y-13, x+12, y-7, x-8, y-1), PAPER)
    p.badge(x+117, y-25, "西北门撤离", RED, 25)
    p.icon(*project(*FINALE), "radio", 19)


def _compass(p, cx, cy):
    p.circle(cx, cy, 50, None, "#527a7b", 2)
    for i in range(32):
        a = i*math.pi/16
        p.line((cx+46*math.cos(a), cy+46*math.sin(a), cx+50*math.cos(a), cy+50*math.sin(a)),
               "#83a59c", 1)
    p.polygon((cx, cy-43, cx-15, cy+9, cx, cy, cx+15, cy+9), ORANGE)
    p.polygon((cx, cy+43, cx-15, cy+9, cx, cy+1, cx+15, cy+9), "#9caea4")
    for a, b, t in [(0, -70, "北"), (0, 68, "南"), (-76, 0, "西"), (76, 0, "东")]:
        p.text(cx+a, cy+b, t, 25, ORANGE if t == "北" else PAPER)


def _sidebar(p, s):
    x = 2161
    # The right column identifies the broad stops. Exact tasks are in s.route.
    h = {k: str(n)+"F" for k, (n, _) in _levels(s).items()}
    stops = [f"办公楼一层 → G楼 {h['g']} → 信远Ⅱ", f"信远Ⅰ → F楼 {h['f']} → E楼", "东区廊桥 → 网安大楼",
             "远望谷主副馆 → 终南游泳馆", f"地下卸货通道 → 丁香餐厅 → 公寓 {h['dx']}", "南区维修站 → 南社区",
             "外环南路 → 南操场 → 大活", f"A楼 → B楼 {h['b']} → 藏书廊 → 图书馆 {h['lib']}",
             f"C楼 → D楼 {h['d']} → 礼仪广场", f"东综 → 竹餐 → 校医院 → 23号楼 → 竹园 {h['zy']}",
             f"北门 → 西综 → 海棠18号楼 707 左室", "西门 → 泳池 → 北操场"]
    p.text(x, 250, "四章战斗路线", 44, PAPER, "lm")
    p.text(2816, 253, "12  SECTORS", 27, MINT, "rm", True)
    p.text(x, 323, "每章 3 个战区，分 9 次行动，每次经过两处标记。", 28, "#c7d7cf", "lm", limit=647)
    for i, chapter in enumerate(CHAPTERS):
        y = 419+351*i
        p.box(x, y-39, 2816, y+39, "#1b3946", radius=5)
        p.box(x, y-39, x+8, y+39, ACCENTS[i])
        p.text(x+28, y-1, "第"+"一二三四"[i]+"章", 28, ACCENTS[i], "lm")
        p.text(x+151, y-2, chapter, 35, PAPER, "lm")
        p.text(2794, y, "安全屋 S"+str(i+1) if i < 3 else "西北门", 25, ORANGE, "rm")
        for j in range(3):
            n = 3*i+j
            stage = s.route[n]
            Y = y+90+j*75
            p.circle(x+29, Y, 26, CHAPTER_COLORS[i], ACCENTS[i], 2)
            p.text(x+29, Y-1, f"{n+1:02d}", 26, PAPER, mono=True)
            p.text(x+79, Y-1, stage["title"], 29, PAPER, "lm", limit=200)
            p.text(2814, Y-1, stops[n], 26, "#c4d8d4", "rm", limit=357)
            if j != 2:
                p.line((x+78, Y+36, 2815, Y+36), "#24424b", 1)
    p.line((x, 1786, 2816, 1786), "#527681", 2)
    p.text(x, 1835, "沿途提示", 36, PAPER, "lm")
    p.text(2474, 1835, "3F", 29, ORANGE, "lm", True)
    p.text(2512, 1835, "目标楼层", 24, PAPER, "lm")
    p.text(2625, 1835, "/", 23, "#8facad", "lm")
    p.text(2655, 1835, "5F", 29, PAPER, "lm", True)
    p.text(2695, 1835, "最高楼层", 24, PAPER, "lm")
    p.icon(x+25, 1922, "charge", 22)
    p.text(x+72, 1906, "在五处配电箱中任选三处按 E 送电，", 28, ORANGE, "lm")
    p.text(x+72, 1947, "可解锁东门起点北侧的储备柜。", 28, "#c7d7cf", "lm")
    for i in range(5):
        p.line((x+6+10*i,2017,x+6+10*i,2044),MINT,5)
    p.text(x+72, 2010, "从东西侧外梯上二层，再走楼内楼梯。", 28, PAPER, "lm")
    p.text(x+72, 2051, "体育馆东西门旁有楼梯，南北看台均有补给。", 27, MINT, "lm", limit=580)
    p.text(x+26, 2142, "S", 45, ORANGE, mono=True)
    p.text(x+72, 2119, "清完本章战区后，安全屋自动解锁。", 28, PAPER, "lm")
    p.text(x+72, 2160, "从东侧进门，全队到齐后关门。", 28, "#c7d7cf", "lm")
    p.icon(x+25, 2260, "radio", 22)
    p.text(x+72, 2230, "终章在北操场北端呼叫救援，", 28, PAPER, "lm")
    p.text(x+72, 2273, "加满 6 桶并守住 60 秒，全队撤往西北门。", 28, "#c7d7cf", "lm")


def write(s, path):
    """Export a north-up guide from the first chapter of the four-map campaign."""
    if s.chapter != 0 or len(s.route) != len(MARKERS):
        raise ValueError("The campus guide expects all campaign groups in chapter one.")
    targets = {e["targetname"]: _point(e) for e in s.entities if e.get("targetname")}
    targets["spawn"] = next(_point(e) for e in s.entities if e["classname"] == "info_player_start")

    p = Sheet(2880, 2450, NIGHT)
    p.box(0, 0, 2879, 10, ORANGE)
    p.icon(111, 109, "radio", 49)
    p.text(198, 100, "西电 · 失联", 80, PAPER, "lm")
    p.text(633, 111, "/  XIDIAN 031", 54, MINT, "lm", True)
    for i in range(102):
        q = abs(math.sin(i*.47)*math.sin(i*.225))
        h = 4+39*q if i < 54 else 3
        p.line((1140+i*6, 112-h, 1140+i*6, 112+h), "#589e8e" if i < 54 else "#9b7544", 3)
    p.text(2586, 87, "西安电子科技大学长安校区", 44, PAPER, "rm")
    p.text(2586, 147, "合作战役导览    /    CAMPAIGN", 30, ORANGE, "rm")
    _compass(p, 2725, 107)

    # Tunnels can split the walkable ground into unequal world brushes.
    from campus import BOUNDS
    left, _, right, top = BOUNDS
    scale = 2000/(right-left)
    def project(x, y):
        return (x-left)*scale, (top-y)*scale

    main = Sheet(2000, 2358, TURF)
    _terrain(s, main, project)
    _paths(s, main, project, targets)
    _landmarks(s, main, project, targets)
    _milestones(s, main, project, targets)
    p.box(58, 210, 2070, 2342, PAPER)
    p.image.paste(main.image.resize(_scaled((2000,2120)), Image.Resampling.LANCZOS), _scaled((64, 216)))
    p.line((2113, 213, 2113, 2341), "#425b63", 2)
    _sidebar(p, s)
    p.text(65, 2394, "彩线表示目标顺序。道路与建筑参考 © OpenStreetMap contributors · ODbL 1.0 · openstreetmap.org/copyright", 26, "#a6c4c0", "lm")
    p.text(2815, 2394, "map xd_signal coop", 32, MINT, "rm", True)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    p.image.resize((p.w, p.h), Image.Resampling.LANCZOS).save(path, format="PNG")
