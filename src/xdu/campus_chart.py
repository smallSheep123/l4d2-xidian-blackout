"""North-up atlas chart. The offline viewer supplies routes and position markers.

World coordinates are HU, plan coordinates are the original survey units.
No external map tiles, model textures or campus images are embedded here.
"""
from collections import defaultdict
from functools import lru_cache
from math import atan2, cos, degrees, hypot, pi, sin
from random import Random
from pathlib import Path
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from shapely import Point, Polygon, box, union_all

from .plan import METERS, SITE
from .world import SCALE


# Room for the entire survey, including the diagonal southern extension,
# perimeter avenues, gatehouses and the last row of trees outside the wall.
FRAME = (-48, -280, 1040, 1056)
PX = 5
SIZE = ((FRAME[2]-FRAME[0])*PX, (FRAME[3]-FRAME[1])*PX)


def _pt(x, y):
    return round((x-FRAME[0])*PX), round((FRAME[3]-y)*PX)


def _rect(l, b, r, t):
    return *_pt(l, t), *_pt(r, b)


def _points(coords):
    return [_pt(x, y) for x, y in coords]


def _parts(g):
    if g.is_empty:
        return
    if g.geom_type == 'Polygon':
        yield g
    elif hasattr(g, 'geoms'):
        for p in g.geoms:
            yield from _parts(p)


def _fill(im, g, col, edge=None, stroke=1, offset=(0, 0)):
    """Retain courtyards and islands in the supplied geometry."""
    d = ImageDraw.Draw(im)
    dx, dy = offset
    for p in _parts(g):
        if p.area < .06:
            continue
        pts = [(x+dx, y+dy) for x, y in _points(p.exterior.coords)]
        if not p.interiors:
            d.polygon(pts, fill=col)
            if edge:
                d.line(pts, edge, stroke, joint='curve')
            continue
        l, b, r, t = _rect(*p.bounds)
        mask = Image.new('L', (r-l+1, t-b+1))
        q = ImageDraw.Draw(mask)
        q.polygon([(x-l-dx, y-b-dy) for x, y in pts], 255)
        holes = []
        for ring in p.interiors:
            xy = _points(ring.coords)
            q.polygon([(x-l, y-b) for x, y in xy], 0)
            holes.append([(x+dx, y+dy) for x, y in xy])
        im.paste(col, (l+dx, b+dy, r+1+dx, t+1+dy), mask)
        if edge:
            for line in [pts, *holes]:
                d.line(line, edge, stroke, joint='curve')


def _disk(d, x, y, r, col=None, edge=None, w=1):
    d.ellipse((x-r, y-r, x+r, y+r), fill=col, outline=edge, width=w)


def _base(s):
    im = Image.new('RGB', SIZE, '#101a22')
    d = ImageDraw.Draw(im)
    for pts, width in s.plan.avenues:
        line = _points(pts)
        d.line(line, '#263a43', width=round(width*PX), joint='curve')
        d.line(line, '#162a33', width=round(width*PX-5), joint='curve')
        d.line(line, '#3d5157', width=5, joint='curve')
    _fill(im, SITE, '#1f3437', '#54676a', 4)
    _fill(im, s.plan.green, '#25423e', '#2e4c47', 2)
    # The plazas are kept separate from the lawns and from service drives.
    colours = {'rd_tile': '#37484d', 'rd_slab': '#405257', 'rd_granite': '#465860',
               'rd_court': '#34474c', 'rd_lab': '#29413c'}
    for name, shape, key in s.plan.zones:
        _fill(im, shape, colours.get(key, '#324347'))
    for name, shape in s.plan.waters:
        _fill(im, shape, '#236778', '#598c96', 4)
        for depth, col in ((1.4, '#225b6e'), (3.8, '#1c5063'), (8.6, '#183f52')):
            _fill(im, shape.buffer(-depth, quad_segs=3), col)
        rng = Random(len(name)*182)
        a, b, c, e = shape.bounds
        for _ in range(round(shape.area/7)):
            u, v = rng.uniform(a, c), rng.uniform(b, e)
            if shape.contains(Point(u, v)):
                x, y = _pt(u, v)
                d.line((x-5, y, x+rng.randrange(6, 24), y), '#2d6271')
    # Use the already clipped triangles of the built streets instead of a
    # buffer around every pedestrian path. That preserves the underpasses.
    ground = {
        'rd_granite': '#475b62', 'rd_tile': '#415159', 'rd_court': '#344950',
        'rd_slab': '#44575d', 'rd_verge': '#324c43', 'rd_earth': '#384841',
        'rd_loam': '#3c4d41', 'rd_walk': '#516364', 'rd_brick': '#51595a',
        'rd_path': '#596968', 'rd_asphalt': '#53666d', 'rd_lane': '#495b63',
        'rd_stage': '#54636a', 'rd_cast': '#506065', 'rd_bed': '#405144',
        'rd_pond': '#235f6e', 'rd_flag': '#607577', 'rd_grey': '#40595f',
        'rd_moss': '#315148', 'rd_pink': '#694a4b', 'rd_mortar': '#374b4f',
        'rd_strip': '#415f50', 'rd_red': '#644b45', 'rd_pool': '#23566b',
        'rd_parterre': '#3a5649', 'rd_shadow': '#32474c',
    }
    for group, tier, pts, m in s.surfaces:
        if group in ('streets', 'arena_garden', 'ceremony', 'east_gate', 'water', 'ht_court', 'south_orchard_pool') and m in ground:
            d.polygon([_pt(x/SCALE, y/SCALE) for x, y, z in pts], ground[m])
    # The primary road edge has a brighter kerb. A dim centre line reads as
    # road paint at close range and leaves room for the separate live route.
    for kind in ('lane', 'road', 'avenue'):
        roads = [w for w in s.plan.ways if w.kind == kind]
        for w in roads:
            d.line(_points(w.path.coords), '#82938f' if kind == 'avenue' else '#697e80',
                   width=max(4, round(w.width*PX+3)), joint='curve')
        for w in roads:
            d.line(_points(w.path.coords), '#586b72' if kind == 'avenue' else '#465b63',
                   width=max(3, round(w.width*PX)), joint='curve')
    for group, tier, pts, m in s.surfaces:
        if group != 'roadpaint':
            continue
        line = [_pt(x/SCALE, y/SCALE) for x, y, z in pts]
        if m == 'scare_rd_cross':
            a, b, c, e = line
            n = max(4, 2*round(hypot(a[0]-e[0], a[1]-e[1])/7))
            for i in range(1, n, 2):
                def mix(u, v):
                    return tuple(round(x+(y-x)*i/n) for x, y in zip(u, v))
                d.line([mix(a, e), mix(b, c)], '#94a7a2', 3)
        elif m in ('scare_rd_dash', 'scare_rd_center'):
            d.polygon(line, '#9a9c84')
    # Shallow steps, circular water features and greens below grade.
    for group, tier, points, mat in s.surfaces:
        if group not in ('arena_garden', 'd', 'ceremony', 'invengo_plaza', 'xy1'):
            continue
        if group == 'd' and (min(y for x, y, z in points) < 676*SCALE or max(z for x, y, z in points) > 205):
            continue
        if mat in ('iron', 'stone', 'rd_nose', 'so_pier', 'rd_flag'):
            d.polygon([_pt(x/SCALE, y/SCALE) for x, y, z in points], '#677a78')
    for pts in s.plan.bridges:
        line = _points(pts)
        d.line(line, '#182d36', width=19, joint='curve')
        d.line(line, '#829396', width=12, joint='curve')
    return im


def _fields(im, s):
    d = ImageDraw.Draw(im)
    from .arena_envelope import PLAZAS
    for u,v,has_fountain in PLAZAS:
        x,y=_pt(u,v)
        rad=1080*PX/SCALE
        _disk(d, x, y, rad, '#495e62', '#6a7e7f', 3)
        for j in range(24):
            dx = cos(j*pi/12)*rad
            dy = sin(j*pi/12)*rad
            d.line((x+dx*.32, y+dy*.32, x+dx*.91, y+dy*.91), '#5b7376', 2)
        for ratio in (.91, .7, .54, .32):
            _disk(d, x, y, rad*ratio, edge='#748585', w=2)
        _disk(d, x, y, rad*.22, '#295064' if has_fountain else '#3d4a4f', '#94acaf', 3)
    chalk = '#96b8ad'
    kinds = {'north_field', 'south_field', 'twin_pools', 'south_courts', 'west_sports', 'invengo_park'}
    keys = {'ws_turf', 'ws_run', 'ws_base', 'ws_tennis', 'ws_basket', 'ws_hard',
            'ws_short', 'ws_badminton', 'ws_swim', 'so_court', 'so_court_base', 'so_half', 'so_blue'}
    for o in sorted((o for o in s.boxes if o.group in kinds), key=lambda o:o.b[5]):
        key = o.mats[5].split('/')[-1]
        if key not in keys:
            continue
        a, b, _, c, e, _ = o.b
        l, t, r, B = _rect(a/SCALE, b/SCALE, c/SCALE, e/SCALE)
        w, h = r-l, B-t
        x, y = (l+r)//2, (t+B)//2
        if key in ('ws_base', 'so_court_base'):
            d.rectangle((l, t, r, B), '#284342', outline='#526967', width=3)
        elif key == 'ws_run':
            radius = min(w, h)//2
            d.rounded_rectangle((l, t, r, B), radius, '#714a46')
            for k in range(0, 48, 6):
                d.rounded_rectangle((l+k, t+k, r-k, B-k), radius-k,
                                    '#365d50' if k == 42 else None, '#a17668', 2)
        elif key == 'ws_swim':
            d.rectangle((l, t, r, B), '#24566d', outline='#82b5c6', width=3)
            for u in range(l+8, r-3, 10):
                d.line((u, t+5, u, B-5), '#497f95', 2)
        elif key == 'ws_turf':
            d.rectangle((l, t, r, B), '#336251')
            for i in range(0, 14, 2):
                d.rectangle((l, t+h*i//14, r, t+h*(i+1)//14), '#396958')
            d.rectangle((l+2, t+2, r-2, B-2), outline=chalk, width=3)
            d.line((l, y, r, y), chalk, 2)
            _disk(d, x, y, w//8, edge=chalk, w=2)
            for z, p in ((t, 1), (B, -1)):
                for half, length in ((.29, .14), (.14, .049)):
                    D = round(z+p*h*length)
                    right, left = round(x+w*half), round(x-w*half)
                    d.line((left, z, left, D, right, D, right, z), chalk, 2)
        else:
            base = '#415973' if key in ('ws_tennis', 'so_blue') else '#704e46' if key in ('ws_basket', 'so_half') else '#35645c'
            d.rectangle((l+1, t+1, r-1, B-1), base, outline='#799797', width=2)
            if h > w:
                d.line((l, y, r, y), '#87a19d', 2)
            else:
                d.line((x, t, x, B), '#87a19d', 2)
            if min(w, h)>24:
                d.rectangle((l+6, t+6, r-6, B-6), outline='#8a9f9c', width=1)
                _disk(d, x, y, min(w, h)//8, edge=chalk)
    # Surveyed canopy above the track stand.
    for group, tier, pts, m in s.surfaces:
        if group == 'north_field' and m == 'ws_fabric':
            d.polygon([_pt(x/SCALE, y/SCALE) for x, y, z in pts], '#748c91')


@lru_cache(None)
def _tree(index, radius):
    r = radius
    rng = Random(index*101+77)
    im = Image.new('RGBA', (r*4, r*4))
    d = ImageDraw.Draw(im)
    x = y = 2*r
    _disk(d, x+r//3, y+r//3, r, (8, 26, 29, 118))
    _disk(d, x, y, r*.83, (20, 43, 39, 225))
    green = ((53, 91, 75), (59, 93, 72), (51, 79, 71), (57, 85, 68),
             (68, 93, 74), (51, 95, 87), (51, 79, 75), (91, 79, 73))[index]
    for j in range(15):
        angle = rng.uniform(0, 2*pi)
        u, v = cos(angle), sin(angle)
        rad = rng.uniform(.12, .68)
        k = round(rng.uniform(-8, 4) - (v+u)*14*rad)
        _disk(d, x+r*u*rad, y+r*v*rad, r*rng.uniform(.23, .45),
              tuple(max(0, c+k) for c in green)+(208,))
    return im


def _groves(im, s):
    rng = Random(284)
    for p in sorted(s.props, key=lambda p:-p['origin'][1]):
        kind = p['kind']
        if kind not in ('tree', 'cherry', 'woodline', 'pine', 'understory'):
            continue
        x, y = _pt(*(a/SCALE for a in p['origin'][:2]))
        r = rng.choice((6, 8)) if kind=='understory' else rng.choice((11, 13, 15))
        q = _tree(7 if kind=='cherry' else rng.randrange(7), r)
        im.paste(q, (x-r*2, y-r*2), q)


def _outlines(s):
    # A Site includes the full roof, even where rooms have an open first
    # storey. Use the actual angled roof polygons on the diagonal estate.
    shapes = defaultdict(list)
    z = defaultdict(int)
    oblique = defaultdict(list)
    for group, tier, pts, mat in s.surfaces:
        if not group.startswith('south_') or mat not in ('roof', 'so_blue_roof'):
            continue
        poly = Polygon([(x/SCALE, y/SCALE) for x, y, h in pts])
        if poly.is_valid and poly.area > .3:
            oblique[group].append(poly)
    for f in s.footprints:
        k = f.key
        if (k.startswith('bike_') or f.h<113 or k=='invengo_plaza' or
                '叠水' in f.name or '平台' in f.name or '塔脚' in f.name):
            continue
        z[k] = max(z[k], f.h)
        l, b, r, t = (a/SCALE for a in f.rect)
        g = box(l, b, r, t)
        if k=='lib' and '圆厅' in f.name:
            g = Point(440, 550).buffer(13.75, quad_segs=20)
        if k=='xy1' and f.name=='信远 Ⅰ 区':
            g = g.difference(box(784-423/SCALE, 748.5+94/SCALE, r+1, t+1))
        shapes[k].append(g)
    for k, items in shapes.items():
        geom = union_all(items)
        if k in oblique:
            angle = union_all(oblique[k])
            if .80*geom.area < angle.area < 1.35*geom.area:
                geom = angle
        if k == 'sport':
            # The roof spans the bowl. Leave the subordinate link visible.
            roof = Point(911, 392).buffer(41.5, quad_segs=24)
            geom = roof.union(geom.difference(box(869, 350, 953, 434)))
        yield k, z[k], geom.simplify(.22, preserve_topology=True)


def _roofs(im, s):
    d = ImageDraw.Draw(im)
    items = sorted(_outlines(s), key=lambda row:row[1])
    for k, z, g in items:
        depth = min(19, 5+round(z/74))
        _fill(im, g, '#102429', '#15292e', 5, (depth//2, depth))
        _fill(im, g, '#131f29', '#101b22', 5)
    for k, z, g in items:
        if k in ('hospital', 'lv_former_hospital'):
            col, edge, line = '#805451', '#c99787', '#644747'
        elif k in ('ht', 'zy', 'dx', 'community') or k.startswith(('lv_', 'south_')):
            col, edge, line = '#526860', '#94a697', '#495953'
        elif k in ('zc', 'dc', 'hc', 'dxc', 'zcant'):
            col, edge, line = '#84614d', '#c99e78', '#684d41'
        elif k in ('sport', 'swim', 'mus', 'twin_pools'):
            col, edge, line = '#466873', '#92bdc4', '#344f57'
        else:
            col, edge, line = '#586977', '#9dacb4', '#465965'
        _fill(im, g, col, edge, 3)
        # Pair a fine parapet with a dark edge on the shady elevations.
        for q in _parts(g.buffer(-1.20, join_style='mitre')):
            d.line(_points(q.exterior.coords), line, 2)
            for ring in q.interiors:
                d.line(_points(ring.coords), line, 2)
        for q in _parts(g):
            pts = _points(q.exterior.coords)
            for a, b in zip(pts, pts[1:]):
                if hypot(a[0]-b[0], a[1]-b[1]) < 77:
                    continue
                if b[0] > a[0] or b[1] > a[1]:
                    d.line((a, b), '#b1bcb9', 2)
    # Higher wings, rooflights and plant, taken from the same scene's tops.
    # Preserve the outline of low, large details rather than drawing rooms.
    ink = ImageDraw.Draw(im, 'RGBA')
    heights = {}
    for f in s.footprints:
        if f.h >= 255 and f.name != '观光塔':
            heights[f.key] = max(heights.get(f.key, 0), f.h)
    for o in sorted(s.boxes, key=lambda q:q.b[5]):
        if (o.group not in heights or o.group.startswith('south_') or
                o.group in ('sport','solar','radio') or o.tier == -1):
            continue
        l, b, z, r, t, h = o.b
        if h < heights[o.group]*.71 or min(r-l, t-b) < 50:
            continue
        key = o.mats[5].split('/')[-1]
        if key not in ('roof','lv_wave','lv_clay','lv_pv','ed_tower','lv_tin',
                       'glazing','ed_glass','so_rib','iron','silver','so_fold','grass'):
            continue
        L, T, R, B = _rect(l/SCALE, b/SCALE, r/SCALE, t/SCALE)
        if (R-L)*(B-T) > 71000:
            continue
        sky = key in ('glazing','ed_glass','ed_tower','lv_pv')
        if key=='grass':
            ink.rectangle((L, T, R, B), (41, 82, 64, 108))
        elif sky:
            ink.rectangle((L, T, R, B), (23, 45, 57, 136), (157, 193, 191, 115))
            if R-L > 26 and B-T > 12:
                for u in range(L+14, R, 14):
                    ink.line((u, T+1, u, B-1), (133, 159, 170, 92))
        elif key in ('roof','lv_clay','lv_wave','lv_tin'):
            ink.line((L, B, L, T, R, T), (202, 218, 215, 65), 2)
            ink.line((L, B, R, B, R, T), (13, 34, 38, 92), 2)
        elif key!='so_fold' or (r-l)>55:
            ink.rectangle((L, T, R, B), (33, 52, 61, 72), (169, 191, 190, 89))
    for group, tier, pts, mat in s.surfaces:
        if group in ('solar', 'radio') and mat in ('iron', 'silver'):
            xy = [_pt(x/SCALE, y/SCALE) for x, y, z in pts]
            ink.line(xy, (159, 180, 177, 111), 2)
    # Actual roof hinges, oval skylight and round library atrium.
    for x, y, r, inner in ((440, 550, 13.5, 5.6), (911, 392, 40.2, 25)):
        u, v = _pt(x, y)
        for rad in (r, r*.84, inner):
            _disk(d, u, v, round(rad*PX), edge='#96aeb1', w=2)
        for j in range(24):
            co, si = cos(pi*j/12), sin(pi*j/12)
            d.line((u+inner*PX*co, v+inner*PX*si, u+r*PX*co, v+r*PX*si), '#829ba0', 1)
        _disk(d, u, v, round(inner*PX)-2, '#344f5e')
    # Actual transverse links where a single opaque roof would hide a street.
    for a, b, c, e in ((535.5, 599, 535.5, 623), (599.5, 600, 599.5, 622),
                         (842, 642.5, 842, 666), (854, 553, 854, 585),
                         (714, 772.5, 725, 772.5)):
        d.line((_pt(a, b), _pt(c, e)), '#364951', 14)
        n = round(hypot(a-c, b-e)/2.9)
        for i in range(n):
            d.line([_pt(a+(c-a)*f/n, b+(e-b)*f/n) for f in (i, i+.64)], '#bcd2cb', 4)


def _grain(im):
    # Band-limited fog, paper fibres and a very faint survey grid. Processing
    # strips avoids a full-size floating RGB canvas beside the export image.
    rng = np.random.default_rng(217)
    h, w = im.height, im.width
    mist = Image.fromarray(rng.integers(0, 255, (32, 25), dtype='uint8')).resize(
        im.size, Image.Resampling.BICUBIC)
    for t in range(0, h, 256):
        B = min(t+256, h)
        rect = (0, t, w, B)
        a = np.asarray(im.crop(rect)).astype('int16')
        fuzz = np.asarray(mist.crop(rect)).astype('int16')//20 - 6
        fuzz += rng.integers(-3, 4, size=fuzz.shape, dtype='int16')
        a += fuzz[:, :, None]
        im.paste(Image.fromarray(a.clip(0, 255).astype('uint8')), (0, t))
    d = ImageDraw.Draw(im, 'RGBA')
    grid = (155, 184, 189, 12)
    for x in range(0, 1040, 50):
        u, _ = _pt(x, 0)
        d.line((u, 0, u, h), grid, 2 if x%200==0 else 1)
    for y in range(-250, 1056, 50):
        _, v = _pt(0, y)
        d.line((0, v, w, v), grid, 2 if y%200==0 else 1)


@lru_cache(None)
def _font(size, bold=True):
    file = os.getenv('XDU_FONT', 'C:/Windows/Fonts/msyhbd.ttc')
    regular = Path(file).with_name('msyh.ttc')
    return ImageFont.truetype(str(regular) if not bold and regular.is_file() else file, size)


def _text(im, x, y, title, size=44, col='#e6e8d9', *, weight=True, stroke=None, angle=0):
    if 'field_notes' in im.info and len(title.strip())>1:
        im.info['field_notes'].append((round(x*SCALE),round(y*SCALE),title,size))
    u, v = _pt(x, y)
    font = _font(size, weight)
    stroke = max(2, round(size*.070)) if stroke is None else stroke
    l, b, r, t = font.getbbox(title, stroke_width=stroke)
    w, h = r-l+12, t-b+16
    tag = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(tag)
    d.text((6-l, 8-b), title, font=font, fill='#10202a', stroke_fill='#10202a',
           stroke_width=stroke+1)
    tag = tag.filter(ImageFilter.GaussianBlur(1.6))
    d = ImageDraw.Draw(tag)
    d.text((6-l, 5-b), title, font=font, fill=col, stroke_fill='#223337', stroke_width=stroke)
    if angle:
        tag = tag.rotate(angle, Image.Resampling.BICUBIC, expand=True)
    im.paste(tag, (u-tag.width//2, v-tag.height//2), tag)


def _labels(im, s):
    # Place the type by optical centre. Residential numbering comes from
    # the actual model labels, not a numerical series filled in by guesswork.
    from .south_homes import residence_index
    for name, (way, position) in residence_index().items():
        x, y = position
        if name.startswith('教师公寓'):
            _text(im, x, y, name.removesuffix('号楼'), 26, '#cddcd5', weight=False, stroke=2)
            continue
        tag = name.removesuffix('号楼').replace('区', '')
        _text(im, x, y, tag, 27, '#d3e0d5', weight=False,
              stroke=2, angle=27 if name[0] in 'CDE' else 0)
    dining = {'新综合楼', '老综合楼', '海棠餐厅', '竹园餐厅', '丁香餐厅'}
    for title, x, y, *rest in s.labels:
        u, v = x/SCALE, y/SCALE
        if title in dining:
            _text(im, u, v, title.replace('综合楼','综'), 49, '#ffce98')
        elif title.endswith('号楼') or title in ('海棠 18', '竹园 23', '竹园公寓', '丁香公寓'):
            short = title.removesuffix('号楼').replace('竹园公寓', '竹园2').replace('丁香公寓', '丁香14')
            short = short.replace(' ', '')
            if short == '海棠18':
                u, v = 360, 873.6
            _text(im, u, v, short, 42, '#dbe8c9')
        elif title=='5号续建楼':
            _text(im, u, v, title, 31, '#dbe8c9')
    for title, u, v in (('A 楼',198,647), ('B 楼',306,618), ('C 楼',405,649),
                         ('D 楼',501,648), ('E 楼',665,611), ('F 楼',665,652), ('G 楼',822,654)):
        _text(im, u, v, title, 63, '#eff1e5')
    for u, v, label, size in (
            (394,551,'图书馆',60), (443,572,'一站式服务大厅',27),
            (854,538,'行政楼',56), (60,580,'大活',55),
            (669,803,'工程训练中心',48), (790,742,'信远一区',47), (806,807,'信远二区',47),
            (535,757,'礼仪广场',53), (535,514,'下沉广场',47), (521,629.5,'钟楼',35),
            (855,624,'校史馆',34), (852,569,'校友之家',34), (896,598,'题词石',34),
            (674,427,'网安大楼',55), (773,473,'数学与统计学院',32),
            (217,432,'逐日工程',40), (298,467,'射电望远镜缩比装置',30),
            (313,427,'薄膜实验室',32), (100,157,'后勤院落',35), (44,141,'烟囱厂房',32),
            (48,108,'后勤保障部 / 基建处',26),
            (855,165,'半导体国工实验大楼',34), (930,164,'未来信息科技',34), (930,155,'创新研究大楼',34),
            (928,88,'测试分析中心',38), (426,144,'幼儿园',35), (346,86,'家属区',49),
            (643,-216,'中心厨房',38), (734,-163,'教苑服务中心',39),
            (922.5,992.5,'门诊部',31), (894.5,992,'2号变电所',25),
            (222,303,'丁香开水房',28), (294,1004,'海棠水房',30), (736,1007,'竹园开水房',31)):
        _text(im, u, v, label, size)
    _text(im, 929, 959, '校医院', 54, '#ffbaa3')
    for u, v, label, size in (
        (51,917,'北操场',54), (53,441,'南操场',54), (42,751,'西门游泳池',34),
        (911,392,'远望谷主馆',53), (903,318,'远望谷副馆',48),
        (903,307,'博物馆 · 训练厅',32), (902,265,'终南游泳馆',52)):
        _text(im, u, v, label, size, '#baebe7')
    for u, v, label, size in (
        (974,598,'东门',62), (530,1011,'北门',62), (0,703,'西门',62),
        (21,1000,'西北人行口',37), (135,1,'南侧出入口',40),
        (987,838,'竹园东侧门',37), (797,-150,'家属区出入口',35)):
        _text(im, u, v, label, size, '#ffd28b')
    # These names are anchored to the named road itself. Choose a nearby
    # long straight at each anchor, rather than labelling the chord of a curve.
    for name, u, v in (
        ('求真路',292,669), ('求真路',701,674), ('新长征路',311,586), ('新长征路',700,591),
        ('厚德路',313,775), ('厚德路',659,834), ('梧桐大道',129,844),
        ('梧桐大道',129,531), ('梧桐大道',133,194), ('银杏大道',943,709), ('银杏大道',943,552),
        ('笃行路',435,301), ('笃行路',797,369), ('砺学路',296,512), ('砺学路',751,518),
        ('海棠路',357,897), ('海棠二路',464,873)):
        path = next(w.path for w in s.plan.ways if w.name == name)
        t = path.project(Point(u, v))
        a, q = path.interpolate(max(0, t-10)), path.interpolate(t+10)
        angle = degrees(atan2(q.y-a.y, q.x-a.x))
        if angle < -90:
            angle += 180
        if angle > 90:
            angle -= 180
        c = path.interpolate(t)
        if abs(angle) > 68:
            for j, ch in enumerate(name):
                _text(im, c.x, c.y+(len(name)-1-2*j)*4.4, ch, 30, '#c2d3ce', weight=False, stroke=2)
        else:
            _text(im, c.x, c.y, '  '.join(name), 30, '#c2d3ce', weight=False, stroke=2, angle=angle)


def _north(im):
    # This area is outside the southwest rim. Scale derives from the
    # rectified survey (not an assumption about in-game walking speed).
    d = ImageDraw.Draw(im)
    u, v = _pt(91, -132)
    for r in (113, 121):
        _disk(d, u, v, r, edge='#5f7c7c', w=2)
    for i in range(32):
        a = i*pi/16
        inner = 92 if i%8==0 else 102 if i%4==0 else 109
        d.line((u+inner*cos(a), v+inner*sin(a), u+121*cos(a), v+121*sin(a)), '#8faeac', 2)
    d.polygon([(u, v-104), (u-33, v+32), (u, v+11)], '#edc991')
    d.polygon([(u, v-104), (u+33, v+32), (u, v+11)], '#a58254')
    d.polygon([(u, v+87), (u-17, v+31), (u, v+20), (u+17, v+31)], '#668384')
    _text(im, 91, -95, '北', 52, '#efcea1', stroke=1)
    x = u+248
    width = round(200*PX/METERS)
    for i in range(4):
        left, right = x+round(width*i/4), x+round(width*(i+1)/4)
        d.rectangle((left, v-5, right, v+8), '#a4bdb9' if i%2==0 else '#21383e', '#a4bdb9', 2)
    for k in (0, 100, 200):
        a = x+round(k*PX/METERS)
        d.line((a, v-15, a, v+10), '#a4bdb9', 3)
        d.text((a, v+28), f'{k}' if k < 200 else '200 米', font=_font(36, False),
               fill='#bfd5d0', anchor='mt')


def render(s, out):
    """Write a 5440 × 6680 WebP (or PNG) and return its north-up affine frame."""
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    im = _base(s)
    _groves(im, s)
    _fields(im, s)
    _roofs(im, s)
    _grain(im)
    # Keep a clean print layer so each field sheet can set type *around*
    # the actual itinerary and markers, instead of crossing the names out.
    if out.name=='chart.webp':
        im.save(out.with_name('paper_base.webp'),format='WEBP',quality=88,method=3)
    im.info['field_notes']=[]
    _labels(im, s)
    names=im.info.pop('field_notes')
    _north(im)
    if out.suffix.lower()=='.png':
        im.save(out, compress_level=5)
    else:
        im.save(out, format='WEBP', quality=91, method=3)
    return {'bounds': [v*SCALE for v in FRAME], 'size': list(im.size), 'paperLabels': names}
