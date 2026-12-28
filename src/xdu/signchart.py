"""Print a geo-referenced emergency field sheet and an outdoor sign.

Labels and trajectory use one projection. Marking a location never starts
a mission. Only the hand-held copy follows the observer.
"""
from . import fieldpaper
from functools import lru_cache
from math import atan2, ceil, cos, hypot, pi, sin
from pathlib import Path
import os
import re

from PIL import Image, ImageDraw, ImageFont


_S = 2
_PAPER = '#c0baaa'
_PINE = '#323b38'
_INK = '#262622'
_BLACK = '#171817'
_YELLOW = '#ccbd98'
_RED = '#6c332b'
_WHITE = '#d6cfb9'
_ENTRY = '#44453e'
_FOOT = '#898474'
PLAYER = '#005f9a'

# Sign locations are geographic. The campaign and chapter titles belong on
# the loading screen. Numbers identify the sheet when viewed in sequence.
_AREA = ('', '东门', '远望谷', '网安大楼', '家属区', '丁香',
         '大活', 'A、B、C 楼', '图书馆', '钟楼', '信远楼',
         '校医院', '竹园', '综合楼', '海棠', '北操场')


@lru_cache(None)
def _font(size):
    file = Path(os.getenv('XDU_FONT', 'C:/Windows/Fonts/simhei.ttf'))
    return ImageFont.truetype(str(file), _S*size)


def _dist(a,b):
    return hypot(a[0]-b[0],a[1]-b[1])


def _route_projection(points, rect, bounds, pad=53):
    """Keep north up and the scale identical in X/Y, including near map edges."""
    l,t,r,b = rect
    west,south,east,north = bounds
    xs,ys = zip(*(p[:2] for p in points))
    spanx,spany = max(xs)-min(xs),max(ys)-min(ys)
    scale = min((r-l-2*pad)/max(1,spanx), (b-t-2*pad)/max(1,spany), .22)
    # Allow a narrow strip of overrun if a waypoint lies at the atlas edge.
    # Otherwise use the spare room for more campus, not empty background.
    def centre(u,v,a,z,h):
        return max(v-h+pad/scale,min(u+h-pad/scale,max(a+h,min(z-h,(u+v)/2))))
    cx = centre(min(xs),max(xs),west,east,(r-l)/(2*scale))
    cy = centre(min(ys),max(ys),south,north,(b-t)/(2*scale))
    def project(x,y):
        return round((l+r)/2+(x-cx)*scale), round((t+b)/2-(y-cy)*scale)
    project.scale=scale
    project.rect=(l,t,r,b)
    return project, (cx-(r-l)/2/scale,cy+(b-t)/2/scale,
                     cx+(r-l)/2/scale,cy-(b-t)/2/scale)


def _background(im,base,bounds,crop,rect):
    w,s,e,n = bounds
    l,t,r,b = rect
    x0,y0,x1,y1 = crop
    a,h = base.width/(e-w),base.height/(n-s)
    box = ((x0-w)*a,(n-y0)*h,(x1-w)*a,(n-y1)*h)
    size = (_S*(r-l),_S*(b-t))
    if box[0]>=0 and box[1]>=0 and box[2]<=base.width and box[3]<=base.height:
        region = base.resize(size,Image.Resampling.LANCZOS,box=box)
    else:
        region = base.transform(size,Image.Transform.EXTENT,box,
                                Image.Resampling.BICUBIC,fillcolor='#122329')
    # The atlas' distant southwest margin includes its own scale bar. It
    # would be misleading when cropped in half by the south community sheet.
    if x0<322*48 and x1>60*48 and y1<-80*48 and y0>-78*48:
        xl = round((55*48-x0)/(x1-x0)*size[0])
        xr = round((322*48-x0)/(x1-x0)*size[0])
        yt = round((y0+78*48)/(y0-y1)*size[1])
        yb = round((y0+163*48)/(y0-y1)*size[1])
        if yt>1 and xr>xl:
            copy = region.crop((xl,yt-1,xr,yt)).resize((xr-xl,yb-yt))
            region.paste(copy,(xl,yt))
    im.paste(fieldpaper.ink(region),(_S*l,_S*t))
    # Only preprinted type and symbols on the atlas are this bright. Move
    # overlapping number plates away with a leader rather than repainting names.
    return region.convert('L').resize((r-l,b-t)).point(lambda v:255 if v>164 else 0)


class _Draw:
    def __init__(self,im):
        self.d = ImageDraw.Draw(im)

    def rect(self,b,c,corner=0,edge=None,width=1):
        self.d.rounded_rectangle(tuple(round(v*_S) for v in b),round(corner*_S),
                                 fill=c,outline=edge,width=round(width*_S))

    def disk(self,x,y,r,c):
        self.d.ellipse(tuple(round(v*_S) for v in (x-r,y-r,x+r,y+r)),fill=c)

    def poly(self,pts,c):
        self.d.polygon([(round(x*_S),round(y*_S)) for x,y in pts],fill=c)

    def line(self,pts,c,width):
        self.d.line([(round(x*_S),round(y*_S)) for x,y in pts],fill=c,
                    width=int(width*_S),joint='curve')

    def text(self,x,y,txt,size,color,maxw=999,left=False):
        f = _font(size)
        while size>16 and f.getlength(txt)>_S*maxw:
            size -= 1
            f = _font(size)
        l,t,r,b = self.d.textbbox((0,0),txt,font=f)
        px = x*_S-(l if left else (l+r)/2)
        self.d.text((round(px),round(y*_S-(t+b)/2)),txt,font=f,fill=color)

    def door(self,x,y,entry=False,k=1):
        def box(l,t,r,b,c,rr=0):
            self.rect((x+l*k,y+t*k,x+r*k,y+b*k),c,rr*k)
        box(-29,-29,29,29,_BLACK,8)
        box(-26,-26,26,26,_WHITE,6)
        box(-23,-23,23,23,_ENTRY if entry else _RED,4)
        # Open side of the door faces the direction of crossing.
        q = 5 if entry else -5
        for l,t,r,b in [(-11,-16,10,-12),(-11,12,10,16),
                         (-11 if not entry else 6,-13,-7 if not entry else 10,13)]:
            box(l+q,t,r+q,b,_WHITE)
        a = -16 if entry else -8
        self.poly([(x+u*k,y+v*k) for u,v in
                   [(a,-3),(a+13,-3),(a+13,-10),(a+24,0),(a+13,10),
                    (a+13,3),(a,3)]],_WHITE)

    def seq(self,x,y,i,legend=False):
        r = 17 if legend else 20
        if not legend:
            self.disk(x,y,r+4,_BLACK)
        self.disk(x,y,r,_PINE if legend else _WHITE)
        self.text(x,y-1,str(i),24 if legend else 27,_WHITE if legend else _INK,2*r-3)

    def special(self,x,y,kind):
        if kind in ('supply','closet','extra','gate','here'):
            # Different silhouettes stay legible in greyscale at mip 1.
            if kind=='supply':
                self.rect((x-14,y-14,x+14,y+14),_BLACK,4,_WHITE,2)
                for a,b in ((3,9),(9,3)):self.rect((x-a,y-b,x+a,y+b),'#c0c9a3')
            elif kind=='closet':
                self.disk(x,y,14,_WHITE)
                self.disk(x,y,12,'#4f4a46')
                self.disk(x,y-5,4,_WHITE)
                self.line([(x-7,y+7),(x-4,y+2),(x+4,y+2),(x+7,y+7)],_WHITE,3)
            elif kind=='extra':
                self.poly([(x+a,y+b) for a,b in ((0,-20),(-18,0),(0,20),(18,0))],_BLACK)
                self.poly([(x+a,y+b) for a,b in ((0,-16),(-14,0),(0,16),(14,0))],'#bac8c2')
                self.disk(x,y,5,_BLACK)
            elif kind=='gate':
                self.rect((x-15,y-13,x+15,y+13),_BLACK,2,_WHITE,2)
                for i in (-7,0,7):self.line([(x+i,y-8),(x+i,y+8)],_YELLOW,3)
            else:
                for u,c in ((11,PLAYER),(8,_PAPER),(3,PLAYER)):self.disk(x,y+3,u,c)
                self.poly([(x,y-19),(x+10,y-2),(x,y-5),(x-10,y-2)],_WHITE)
                self.poly([(x,y-16),(x+7,y-4),(x,y-7),(x-7,y-4)],PLAYER)
        elif kind=='can':
            self.rect((x-12,y-15,x+12,y+15),_BLACK,4)
            self.rect((x-10,y-13,x+10,y+13),_RED,3,'#d2c7aa',1.5)
            self.rect((x-1,y-10,x+6,y-7),_WHITE,1)
            self.line([(x-5,y-3),(x+5,y+7)],_WHITE,2.5)
            self.line([(x+5,y-3),(x-5,y+7)],_WHITE,2.5)
        elif kind=='power':
            self.disk(x,y,23,_BLACK)
            self.disk(x,y,20,_WHITE)
            self.disk(x,y,17,'#684031')
            self.poly([(x+u,y+v) for u,v in [(2,-14),(-10,2),(-2,2),
                                               (-4,14),(10,-3),(2,-3),(6,-14)]],_YELLOW)
        elif kind=='lift':
            self.rect((x-17,y-17,x+17,y+17),_BLACK,5)
            self.rect((x-15,y-15,x+15,y+15),'#435457',4,_WHITE,2)
            for a in (-1,1):
                xx = x+5*a
                self.line([(xx,y-a*9),(xx,y+a*8)],_WHITE,2.5)
                self.line([(xx-4,y+a*3),(xx,y+a*8),(xx+4,y+a*3)],_WHITE,2.5)


def _short(task):
    label = task['text'].strip()
    act=task.get('act')
    if act=='switch':
        return '泳馆地下排水' if '泳馆' in label else label+'送电'
    if act=='aid':return '西药房取药箱'
    if act=='triage':return '雨棚交接药箱'
    if act=='lock':return '打断北门挂锁'
    if act=='alarm':return '街角关闭警报'
    if act=='parcel':return '老综二楼取包裹'
    if act=='timer':return '礼仪广场取稿'
    if act=='confirm':return 'E 楼西穿堂接电'
    if act=='escape':return '南侧林道交稿'
    if '707' in label:return '707 左室带上肥嘟嘟'
    brief = {'从北侧绕过 A 楼':'A 楼北侧', '沿树篱往西走':'树篱西侧',
             '沿球场向北':'球场北侧', '沿东穿堂向北':'东穿堂北口',
             '沿竹园东路北上':'竹园东路', '绕过竹园 23 号楼':'竹园 23 号楼',
             '泳馆地下设备层':'泳馆地下设备间'}
    if label in brief:return brief[label]
    # Remove instructions which would obscure the actual room name at mip 1.
    label = re.sub('^(?:从北侧绕过|绕到|绕过|撤到|穿过|沿着|沿)','',label)
    label = re.sub('(?:折返|往西走|向北|北上|前进)$','',label)
    return label.replace('远望谷主馆上看台','主馆上看台')


def _layout(points,items,final):
    xs,ys = zip(*(p[:2] for p in points))
    tall = (max(xs)-min(xs)) < .81*(max(ys)-min(ys))
    count = len(items)
    bottom=884
    if final or (tall and 0<count<=9):
        boundary = 712 if final else 722
        gap = min(86,(362 if final else 398)//max(1,count))
        return (30,118,boundary,bottom), (boundary,118,994,bottom), 1,gap,True
    if count==0:
        return (30,118,994,bottom),None,0,0,False
    cols = min(count, 4 if count in (4,7,8) and max(map(len,items))<=8 else 3)
    rows = ceil(count/cols)
    gap = min(62,180//rows)
    boundary = bottom-gap*rows-14
    return (30,118,994,boundary), (30,boundary,994,bottom), cols,gap,False

# The strip is printed on the chart. Nothing is displayed over the playfield.
from . import watch
_NOTES=('', '行政楼南厅送电，穿过远望谷主副馆，到泳馆地下排水',
    '穿过副馆，到终南游泳馆地下设备层启动排水，沿南侧撤离',
    '沿网安大楼一层进会议中心，穿过 103 报告厅往南走', '穿过网安报告厅，沿南路去家属区，街角按 E 消音',
    '打断丁香14北门挂锁，穿过餐厅和南操场，往大活走',
    '从南操场北门去大活，穿过一层小剧场，过东桥沿湖向北', '穿过A楼和B楼一层，从B楼东侧往南走，C楼可另行探索',
    '沿 A、B 楼一层向东，南下进图书馆，慢走穿过圆厅',
    f'取稿后限时 {watch.DURATION_TEXT}，西穿堂送电，交稿后全队过南线',
    '从信远一区南门进，广播响后穿过内院，沿二区东廊撤离',
    '穿过信远，西药房取箱送到北门雨棚，再往竹园餐厅走',
    '从竹园2号楼一层往西穿，向南去竹园餐厅',
    '在老综北二楼取 707 的包裹，下楼穿过新综去南口',
    '老综北二楼取件，海棠18东南角乘梯上七楼，去 707 左室',
    '在西看台下呼叫救援，加满 13 桶油后沿虚线撤到西北门')

def _strip(g,num,keys,outdoor):
    g.line([(30,884),(994,884)],_PINE,3)
    g.text(512,911,_NOTES[num],28,_INK,930)
    g.rect((30,940,994,994),_PAPER,0)
    g.line([(38,940),(986,940)],_FOOT,1.7)
    if outdoor:
        g.text(512,968,'途经校史馆、校友之家，向南穿过行政楼。',26,_INK,922)
        return
    items=[('here','位置与朝向')]
    labels=dict(supply='补给',closet='营救室',gate='路闸',extra='线索',lift='电梯',can='油桶')
    if num in (10,11):labels['extra']='应急柜'
    items.append(('task','当前目标'))
    for kind,caption in labels.items():
        if kind in keys:items.append((kind,caption))
    span=955/len(items)
    for j,(kind,caption) in enumerate(items):
        size=26 if len(items)<=6 else 24
        x=round(35+span*(j+.5)-(size*len(caption)+38)/2)+15
        if kind=='task':
            for r,c in [(17,_RED),(14,_WHITE),(11,_RED),(9,_WHITE)]:
                g.disk(x,967,r,c)
        else:g.special(x,967,kind)
        g.text(x+24,967,caption,size,_INK,span-41,True)

def _furniture(g,num,final,outdoor):
    # Printed archival survey. No coloured title panel or electronic HUD bar.
    title=(_AREA[num] if 0<num<len(_AREA) else '校区')
    title+=('接应草图' if final else '疏散草图')
    if outdoor:title='东门疏散示意图'
    g.line([(34,36),(990,36)],_FOOT,1.3)
    g.line([(34,108),(990,108)],_PINE,2.7)
    g.rect((51,47,112,97),None,2,_RED,2.6)
    from .chapters import chapter
    g.text(81,72,f'{chapter(num).number:02d}',35,_RED)
    if outdoor:g.text(138,72,title,44,_INK,488,True)
    else:g.text(138,72,'接应图' if final else '疏散图',37,_INK,129,True)
    for x,label,ent in [(664,'入口',True),(798,'撤离点' if final else '安全屋',False)]:
        g.door(x,74,ent,.72)
        g.text(x+32,73,label,27,_INK,90,True)
    g.line([(929,45),(929,98)],_FOOT,2)
    g.poly([(961,42),(946,74),(961,66)],_INK)
    g.line([(961,42),(976,74),(961,66)],_INK,2)
    g.text(961,90,'北',22,_INK)


def _order(g,rect,items,lift):
    """Horizontal strip on maps with just one or two numbered locations."""
    l,t,r,b = rect
    y = (b+t)/2
    a,z = l+64,r-64
    g.door(a,y,True,.74)
    g.door(z,y,False,.74)
    def arrow(u,v):
        if v-u<22:return
        g.line([(u,y),(v-4,y)],_PINE,3)
        g.poly([(v,y),(v-12,y-7),(v-12,y+7)],_PINE)
    tail = a+40
    for i,txt in enumerate(items):
        car = lift and '707' in txt
        size = 33
        span = int((z-a)/len(items))-105
        icons = 43+(44 if car else 0)
        while size>17 and _font(size).getlength(txt)/_S+icons>span:
            size -= 1
        width = min(_font(size).getlength(txt)/_S+icons,span)
        x = a+(i+.5)*(z-a)/len(items)-width/2
        arrow(tail,x-19)
        g.seq(x+17,y,i+1,True)
        if car:g.special(x+62,y,'lift')
        g.text(x+icons,y-1,txt,size,_INK,span-icons,True)
        tail = x+width+19
    arrow(tail,z-40)


def _legend(g,rect,items,columns,gap,tall,final,special,lift):
    if not rect:return
    l,t,r,b = rect
    width = (r-l)/columns
    if not tall and len(items)<=2:
        _order(g,rect,items,lift)
        return
    if tall:
        g.text(l+24,t+57,'本章任务' if items else '北操场接应',32,_PINE,204,True)
        g.line([(l+24,t+94),(r-18,t+94)],_PINE,3)
        top = t+104
    else:
        top = t+8
    for i,txt in enumerate(items):
        x = l+width*(i%columns)
        y = top+(i//columns+.5)*gap
        margin = 20 if tall else 9
        if i>=columns:
            g.line([(x+margin,y-gap/2),(x+width-9,y-gap/2)],_FOOT,1.5)
        g.seq(x+margin+18,y,i+1,True)
        dx = 40 if lift and '707' in txt else 0
        if dx:g.special(x+margin+61,y,'lift')
        g.text(x+margin+48+dx,y-1,txt,32 if tall or columns<=3 else 30,_INK,
               width-margin-54-dx,True)
    if final and tall:
        if items:
            y = min(b-342,top+len(items)*gap+44)
            g.line([(l+24,y-21),(r-18,y-21)],_PINE,3)
            g.text(l+24,y+18,'北操场接应',30,_PINE,220,True)
        else:
            y = top-13
        for i,(typ,label) in enumerate(special):
            center = y+78+62*i
            if typ=='end':g.door(l+46,center,False,.72)
            else:g.special(l+46,center,typ)
            g.text(l+82,center-1,label,27,_INK,r-l-94,True)
        g.line([(l+24,b-67),(l+93,b-67)],_BLACK,9)
        for x in range(l+24,l+87,19):g.line([(x,b-67),(x+12,b-67)],'#b57861',6)
        g.text(l+109,b-68,'接应路线',26,_INK,r-l-117,True)


def _locator(im,g,legend,base,bounds,crop):
    """Use the spare space on narrow boards to locate this detail in campus."""
    l,t,r,b = legend
    w,s,e,n = bounds
    x0,y0,x1,y1 = crop
    sw = r-l-38
    sh = round(sw*(n-s)/(e-w))
    left,top = l+24,b-sh-12
    if top<t+534:return
    mini = base.resize((_S*sw,_S*sh),Image.Resampling.BILINEAR,
                       reducing_gap=2)
    a = left+max(2,(x0-w)/(e-w)*sw)
    c = left+min(sw-2,(x1-w)/(e-w)*sw)
    z = top+max(2,(n-y0)/(n-s)*sh)
    v = top+min(sh-2,(n-y1)/(n-s)*sh)
    im.paste(fieldpaper.ink(mini),(_S*left,_S*top))
    g.rect((a,z,c,v),None,0,_RED,4)
    g.text(left,top-28,'校区位置',25,_PINE,sw,True)


def _plot(points):
    """Drop subpixel NAV noise but keep the turns at doors and at crossings."""
    from shapely import LineString
    if len(points)<2:return points
    return list(LineString(points).simplify(2.3,preserve_topology=False).coords)


def _sample(points):
    """Equidistant candidates, each with its own arc distance."""
    if len(points)<2:return []
    out = []
    pos = at = 0
    for a,b in zip(points,points[1:]):
        d = _dist(a,b)
        if not d:continue
        while at<pos+d:
            k = (at-pos)/d
            out.append((a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k))
            at += 5
        pos += d
    return out


def _markers(req,rect,track,atlas_type):
    """Separate shared XYs with short leaders. Never move an actual route vertex."""
    boxes = []
    l,t,r,b = rect
    for j,(kind,p,rad) in enumerate(req):
        def candidates():
            yield p
            for dist in (26,40,54,68,82):
                for i in range(16):
                    a = i*pi/8
                    yield round(p[0]+cos(a)*dist),round(p[1]+sin(a)*dist)
        def penalty(q):
            d = _dist(p,q)
            inside = min(q[0]-l,q[1]-t,r-q[0],b-q[1])-rad-4
            score = d + 1.e4*max(0,-inside)
            score += 1.e3*sum(max(0,rad+u+5-_dist(q,c)) for _,_,u,c in boxes)
            if isinstance(kind,int):
                a,h = q[0]-l,q[1]-t
                glyphs = atlas_type.crop((a-rad,h-rad,a+rad,h+rad))
                score += min(124,glyphs.histogram()[-1]*.58)
            if d:
                score += 7*sum(_dist(q,v)<rad+8 for v in track)
                score += 6*sum(max(0,rad+u-_dist(q,c)) for _,c,u in req[j+1:])
                if d<rad+9:score += 41
                if d>42:score += (d-42)*2
            return score
        q = p if not penalty(p) else min(candidates(),key=penalty)
        boxes.append((kind,p,rad,q))
    return boxes


# These names identify the district at a glance. A lift, a supply icon or
# an elbow in the path often lands right on its building's survey centroid.
LANDMARKS={
    1:('东门','校史馆','校友之家','行政楼'), 2:('远望谷主馆','远望谷副馆','终南游泳馆'),
    3:('网安大楼',),4:('家属区','幼儿园'),5:('丁香14','丁香餐厅'),6:('大活','南操场'),
    7:('A 楼','B 楼','C 楼'),8:('图书馆','下沉广场'),
    9:('钟楼','礼仪广场','D 楼','E 楼','F 楼'),10:('信远一区','信远二区','G 楼'),
    11:('校医院','竹园23'),12:('竹园2','竹园餐厅'),13:('老综','新综'),
    14:('海棠18','海棠餐厅'),15:('北操场','西北人行口')}

def _notes(g,rect,route,markers,names,project):
    """Relabel this print scale. Reserve the ink path, leader lines and symbols."""
    mask=Image.new('L',(1024,1024))
    d=ImageDraw.Draw(mask)
    d.line(route,255,24,joint='curve')
    for k,(x,y),r,(a,b) in markers:
        d.line([(x,y),(a,b)],255,14)
        d.rectangle((a-r-2,b-r-2,a+r+2,b+r+2),255)
    l,t,r,b=rect
    focus=LANDMARKS.get(project.district,())
    project.labels={}
    for u,v,text,size in sorted(names,key=lambda it:(it[2] not in focus,-it[-1])):
        main=text in focus
        x,y=project(u,v)
        if size<30 or not l+8<x<r-8 or not t+8<y<b-8:continue
        k=min(29,max(15,round(size*project.scale*8.6)))
        if main:k=max(k,20)
        if k<=15 and size<37:continue
        w=3+ceil(_font(k).getlength(text)/(_S*2))
        h=k//2+4
        candidates=((0,0),(0,-1),(0,1),(-1,0),(1,0),
                      (0,-2),(0,2),(-1,-1),(1,-1),(-1,1),(1,1),
                      (-2,0),(2,0),(-2,1),(2,-1),(-2,-1),(2,1),
                      (3,0),(-3,0),(3,-1),(-3,-1),(3,1),(-3,1))
        if main:
            # Test nearby offsets in distance order, allowing a little
            # more room above and below a long east/west building.
            options=sorted(((u,v) for u in range(-88,89,8) for v in range(-88,89,8)
                            if u*u+v*v<=91*91),key=lambda q:q[0]**2+q[1]**2)
        else:options=[(dx*min(39,w//2+3),dy*(k+2)) for dx,dy in candidates]
        for dx,dy in options:
            a,c=x+dx,y+dy
            box=(a-w,c-h,a+w,c+h)
            if a-w<l+4 or c-h<t+5 or a+w>r-4 or c+h>b-5:continue
            if mask.crop(box).getbbox():continue
            if not main and abs(a-x)>w+13 and size<42:continue
            if main:project.labels[text]=(round(a),round(c))
            d.rectangle(box,255)
            # Narrow pale keyline, without a panel behind the letters.
            for i,j in ((-1,0),(1,0),(0,-1),(0,1)):
                g.text(a+i,c+j,text,k,_PAPER)
            g.text(a,c,text,k,_INK)
            break


def _mark_route(g,route,joint,markers):
    # Final stretch after refuelling is signed separately in red. All other
    # sheets have exactly one continuous walking itinerary.
    first = _plot(route[:joint+1])
    last = _plot(route[joint:])
    for path in (first,last):
        if len(path)>1:
            g.line(path,_PAPER,12)
            for x,y in path:g.disk(x,y,6,_PAPER)
    if len(first)>1:
        g.line(first,_RED,6)
        for x,y in first:g.disk(x,y,3,_RED)
    after = _sample(last)
    for i in range(0,len(after),5):
        g.line(after[i:i+4],_BLACK,7)
    for marker,p,_,q in markers:
        if marker=='can':continue
        if p!=q:
            g.line([p,q],_BLACK,7)
            g.line([p,q],_WHITE,3)
            g.disk(*p,5,_BLACK)
            g.disk(*p,3,_WHITE)
    for k,p,rad,q in markers:
        if k=='can':continue # live, inked by pocket.nut
        if k in ('start','end'):g.door(*q,k=='start')
        elif isinstance(k,int):g.seq(*q,k)
        else:g.special(*q,k)


def paint(sheet,base,frame,outdoor=False):
    """Return a square RGBA sign and a world HU -> integer image XY callable."""
    num = int(sheet.get('index',sheet['number']))
    fuel = sheet.get('fuel')
    tasks = [sheet['tasks'][idx] for idx in sheet.get('required',())]
    start,end = sheet['start'],fuel['exit'] if fuel else sheet['end']
    route = list(sheet.get('route') or [start,end])
    if _dist(route[0],start)>1:route.insert(0,start)
    if _dist(route[-1],end)>1:route.append(end)
    key = [('start',start,33),('end',end,33)]
    extra = []
    if fuel:
        key.append(('power',fuel['port'],23))
        extra.extend([('power','电台与发电机'),('can',f"汽油 {fuel['need']} 桶"),('end','西北门撤离')])
    if outdoor:tasks=[]
    key.extend((i+1,sheet['roo'] if num==14 and t['act']=='room' else t['pos'],24) for i,t in enumerate(tasks))
    access=sheet.get('access')
    if access and not outdoor and num not in (4,5):key.append(('gate',access['pos'],18))
    elevators = []
    if num==14:
        for p,q in zip(route,route[1:]):
            if len(p)>2 and len(q)>2 and _dist(p,q)<28 and abs(p[2]-q[2])>=130:
                if all(_dist(p,v)>100 for v in elevators):
                    elevators.append(p)
        key.extend(('lift',p,18) for p in elevators)
    if fuel:key.extend(('can',p,16) for p in fuel['homes'])
    for v in sheet.get('bonus',[]):key.append(('extra',v['pos'],20))
    if sheet.get('cabinet'):key.append(('extra',sheet['cabinet']['pos'],19))
    # The 707 mascot is already the primary marker. Never duplicate it as a bonus.
    # Plot usable supply caches and closet entries, not the room centre
    # behind a wall. Never add these branches to the main walking route.
    for name,kind in (() if outdoor else (('stores','supply'),('rescues','closet'))):
        key.extend((kind,p,15) for p in sheet.get(name,()))
    points = route+[p for _,p,_ in key]+([] if outdoor else sheet.get('framePoints',[]))
    labels = list(map(_short,tasks))
    rect,legend,cols,gap,side = _layout(points,labels,bool(fuel))
    project,crop = _route_projection(points,rect,frame['bounds'])
    im = Image.new('RGB',(1024*_S,1024*_S),_PAPER)
    g = _Draw(im)
    _furniture(g,num,bool(fuel),outdoor)
    atlas_type = _background(im,base,frame['bounds'],crop,rect)
    _legend(g,legend,labels,cols,gap,side,bool(fuel),extra,bool(elevators))
    if side and not fuel:_locator(im,g,legend,base,frame['bounds'],crop)
    centers = [project(*q[:2]) for q in route]
    req = [(k,project(*p[:2]),rad) for k,p,rad in key]
    markers = _markers(req,rect,_sample(centers),atlas_type)
    # The live circle must land on the actual printed symbol, even if its
    # label had to move to avoid a gate, a room or an adjacent floor.
    ink={k:q for k,_,_,q in markers}
    project.goals=([ink['power']] if fuel else
                   [ink[j+1] for j in range(len(tasks))])+[ink['end']]
    joint = len(centers)-1
    if fuel:
        joint = min(range(len(route)),key=lambda i:_dist(route[i],fuel['receiver']))
    project.district=num
    _notes(g,rect,centers,markers,frame.get('paperLabels',()),project)
    _mark_route(g,centers,joint,markers)
    for k,_,r,p in markers:
        if isinstance(k,int) and tasks[k-1]['act'] in ('timer','confirm','escape','room','switch','alarm','lock','aid','triage','parcel'):
            g.disk(*p,21,'#624e43')
            g.text(p[0],p[1]-1,str(k),27,_WHITE,37)
    _strip(g,num,set(k for k,p,r in key),outdoor)
    plate=im.resize((1024,1024),Image.Resampling.LANCZOS)
    return fieldpaper.weather(plate,num,outdoor),project
