"""In-hand maps. Use local NAV extents, floor plates and survey landmarks.

A zone is (x0,y0,x1,y1,minZ,maxZ,slip). Test in order: checkpoint,
underground, upper room, ground floor, district. Don't infer a floor from
height on a roof, on a bridge or in a high-ceilinged hall.
"""
from PIL import Image,ImageDraw
from .world import xy
from . import signchart
from functools import lru_cache
import numpy as np

CORE={
 'admin':'行政楼','sport':'远望谷主馆','mus':'远望谷副馆','swim':'终南游泳馆',
 'hall':'网安大楼','community':'家属区 A11','dx':'丁香14','dxc':'丁香餐厅',
 'act':'大活','lib':'图书馆','xy1':'信远一区','xy2':'信远二区',
 'hospital':'校医院','zy':'竹园2','zcant':'竹园餐厅','dc':'老综','zc':'新综',
 'ht':'海棠18','hc':'海棠餐厅','north_field':'北操场',
 **{x:x.upper()+'楼' for x in 'abcdefg'}
}
# Zone labels for ground outside the small playable room cores. Coordinates
# are the same geographic grid used to place the architecture. A walkway
# through an outdoor courtyard must not report that we entered a bedroom.
DISTRICT={
 1:[('校史馆',835,611,880,641),('校友之家',838,548,878,611),('东门',950,580,1030,644)],
 2:[('远望谷主馆',882,349,948,434),('远望谷副馆',870,293,945,346),('终南游泳馆',869,230,945,289)],
 3:[('网安大楼',610,400,762,530),('终南游泳馆南侧',868,200,951,242)],
 4:[('幼儿园附近',400,101,461,163),('家属区A区',312,92,378,138)],
 5:[('丁香14',289,232,346,316),('丁香餐厅',218,316,287,403)],
 6:[('南操场',13,356,108,520),('大活',32,551,95,609)],
 7:[('A楼',176,621,221,673),('B楼',278,594,333,643),('C楼',377,628,433,675)],
 8:[('图书馆',359,526,445,582),('下沉广场',497,487,560,539)],
 9:[('礼仪广场',487,725,580,797),('钟楼',506,617,536,643),('E楼西穿堂',516,594,546,622),
    ('E楼东穿堂',587,599,611,633),('南侧林道',528,518,629,552)],
 10:[('信远内院',766,751,825,790),('G楼',810,632,870,682)],
 11:[('竹园23',891,839,942,918),('校医院',899,938,955,978)],
 12:[('竹园2',747,914,798,1002),('竹园餐厅',610,841,711,903)],
 13:[('老综',551,830,588,964),('新综',472,827,510,964)],
 14:[('海棠18',331,836,391,884),('海棠餐厅',259,925,324,989),('海棠7、10号楼间',204,887,278,904)],
 15:[('北操场西看台',4,872,34,966),('西北门',-8,975,25,1014)]
}
AREA=('','东门一带','体育馆一带','网安大楼一带','家属区','丁香','南操场一带',
      '教学区西侧','图书馆一带','教学区东侧','信远楼一带','竹园东侧','竹园','新老综之间','海棠','北操场')

def location(s):
    ox,oy=s.campus_origin
    labels=[AREA[s.chapter]]
    zones=[]
    def add(text,rect,lower=-2048,upper=2048):
        if text not in labels:labels.append(text)
        zones.append([*map(round,rect),round(lower),round(upper),labels.index(text)])
    for room in (s.incoming,s.outgoing):
        if room:add('安全屋',room['inside'],-40,130)
    if 'swim' in s.cores:
        add('泳馆设备层 B1',s.depressions[0][:4],-350,-62)
        for l,b,r,t,z in s.depressions[1:]:
            add('泳池内',(l,b,r,t),-250,-23)
    if 8 in s.ch.sectors:
        for l,b,r,t,z in s.depressions:
            if z==-120:add('下沉广场',(l,b,r,t),-300,-36)
    if s.chapter==14:
        from .world import offset
        add('海棠18　7F·707',offset((3508,-2355,4368,-1778),*s.site_offset),872,998)
        for key in ('nw','ne','sw','se'):
            from .direct import cabin
            a,b,_=cabin(s,key)
            add('海棠18　电梯',(a-99,b-99,a+99,b+99),63,883)
    upper=[]
    for row in s.upper:
        key=row.get('_group')
        height=row['z']
        if height<130:continue
        bounds=row['bounds']
        if key in ('de_walk','ef_walk'):
            title='D楼至E楼连廊' if key=='de_walk' else 'E楼至F楼连廊'
        elif key in ('sport','swim') and height==196:title='场馆连桥'
        elif key=='hall':title='会议中心　2F'
        elif key=='admin' and height==180:title='校友之家　2F'
        elif key=='d' and height==204:title='D楼平台'
        elif key in CORE:
            interval=206 if key in ('d','swim','dxc','hc','zcant','dc','mus') else 156
            deck=1+round(height/interval)
            title=f'{CORE[key]}　{deck}F'
        else:continue
        upper.append((title,bounds,height))
    for title,bounds,height in sorted(upper,key=lambda r:-r[2]):
        add(title,bounds,height-66,height+103)
    for key,(x,y,w,d) in s.cores.items():
        if key not in CORE:continue
        add(CORE[key]+'　1F',(x-w/2,y-d/2,x+w/2,y+d/2),-30,88)
    if s.chapter==14:
        # Lower plate of the annex and four lift lobbies.
        add('海棠18　1F',offset((2496,-2148,5040,-462),*s.site_offset),-30,88)
    for text,x,y,u,v in (area for i in s.ch.sectors for area in DISTRICT[i]):
        l,b=xy(x,y);r,t=xy(u,v)
        add(text,(l-ox,b-oy,r-ox,t-oy))
    return labels,zones

def at(labels,zones,p):
    x,y,z=p
    return next((labels[i] for l,b,r,t,a,h,i in zones if l<=x<=r and b<=y<=t and a<=z<=h),labels[0])

def extent(s):
    from .scenario import nav
    rects=np.asarray(nav(s)['rects'])
    left=rects[:,:2].min(axis=0)
    right=rects[:,2:].max(axis=0)
    return [[int(x)+ox,int(y)+oy] for x,y in (left,right) for ox,oy in [s.campus_origin]]

@lru_cache(None)
def tab(text):
    # A single inked index slip. The material uses a 6:1 physical face.
    im=Image.new('RGBA',(512,128),(0,0,0,0))
    d=ImageDraw.Draw(im)
    d.line((6,11,6,116),fill='#928a77',width=3)
    sz=36
    while sz>22 and signchart._font(sz).getlength(text)>477:sz-=1
    textfont=signchart._font(sz)
    d.text((262,57),text,font=textfont,anchor='mm',fill='#47372e')
    return im
