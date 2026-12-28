"""Two carried objects. A field dispatch case and optional marginal notes.

The paper map is always player-initiated. Keep its header, goal key, landmarks,
own position and compass intact. Only update the one-line instruction strip.
"""
from random import Random
from PIL import Image, ImageDraw

from materials import canvas, label, age

# Printed side of the submitted paper faces the approaching team (-X).
# Its centre rests between the two flanges inside the open lid.
RECEIPT=(-848,-5104,57)
NOTES={
 1: [('南厅已通电','穿过体育馆去泳馆地下排水'),('排水泵已启动','从设备层上楼，走南侧路闸')],
 2: [('排水泵已启动','从设备层上楼，走南侧路闸')],
 4: [('联防警报','冲过尸潮，到街角消音开闸'),('联防已解除','过街角，向北去安全屋')],
 5: [('挂锁已打断','过丁香餐厅，沿南操场去大活')],
 11:[('药箱已交接','往西穿过竹园2号楼去餐厅'),('你背着药箱','出北门送到东侧雨棚的推床'),
     ('队友背着药箱','护送到北门外的雨棚'),('广播惊动了感染者','穿过信远二区，前往校医院')],
 13:[('707 的包裹已取','向西穿过新综，从南口撤离')],
 15:[('电台已接通','搬回 13 桶汽油，按住左键加油'),
     ('油已加满','等接应到达，沿看台跑向西北门')],
 9: [('论文在你身上','到 E 楼西穿堂接通回路'),
     ('论文在队友身上','护送到 E 楼西穿堂'),
     ('论文在你身上','送到南侧林道的收件箱'),
     ('论文在队友身上','护送到南侧林道的收件箱'),
     ('论文掉落','到纸张标记旁按 E 拾回'),
     ('论文已入箱','全队撤过南侧林道'),
     ('论文已交','从东穿堂向北去安全屋')],
 14:[('你背着肥嘟嘟','出门左转  乘西南角电梯下楼'),
     ('队友背着肥嘟嘟','出门左转  乘西南角电梯下楼'),
     ('包裹已取','穿过新综，到海棠18东南角乘梯')]
}

def inks():
    for chapter,rows in NOTES.items():
        # A frayed strip of brown masking tape with a red underlined note.
        for idx,(left,right) in enumerate(rows,1):
            r=Random(7070+chapter*8+idx)
            im,d=canvas('#c6b594',1024,64)
            for i in range(492):
                x=r.randrange(1024);y=r.randrange(64)
                d.line((x,y,x+r.randint(1,18),y),r.choice(['#bdac8d','#cfc0a2']))
            for x in [8,1015]:
                for start in range(0,64,7):
                    d.line((x,start,x+r.randint(-6,6),start+8),'#847456',3)
            d.line((388,7,385,57),'#8b7256',2)
            d.line((66,55,184,54,252,56,344,51),'#895445',3)
            label(d,(201,30),left,345,39,'#55231d')
            label(d,(694,31),right,586,37,'#2c2a23')
            yield f'scare_chart_slip{chapter}_{idx}',age(im,.54)

    for kind in (9,11,14):
        im=Image.new('RGBA',(128,128))
        d=ImageDraw.Draw(im)
        d.ellipse((5,5,122,122),'#e7d8b7',outline='#4d3028',width=5)
        d.ellipse((12,12,115,115),'#713a2f')
        if kind==11:
            d.rectangle((52,30,76,98),'#f3e7d3')
            d.rectangle((30,52,98,76),'#f3e7d3')
        elif kind==9:
            d.polygon([(37,29),(76,29),(93,47),(93,98),(37,98)],'#f2e6c8')
            d.polygon([(74,27),(74,48),(96,48)],'#8f5949')
            for y in [60,73,85]:d.line((47,y,81,y),'#74372c',5)
        else:
            d.polygon([(36,59),(24,36),(32,24),(54,48),(70,48),(96,28),(102,42),(92,61)],'#e4c187')
            d.ellipse((33,42,94,99),'#e4c187')
            for x in (48,77):d.ellipse((x-4,61,x+4,71),'#2d221b')
            d.ellipse((50,72,76,89),'#583225')
        yield 'scare_chart_cargo'+str(kind),im

    im,d=canvas('#575d4c',512,180)
    d.rectangle((9,9,502,170),outline='#cac6ac',width=3)
    label(d,(252,73),'收 件 箱',416,80,'#d2cfb7')
    label(d,(255,142),'南侧林道    资料转运',406,30,'#d4ccb1')
    for p in ((22,21),(489,23),(21,156),(491,156)):
        x,y=p;d.ellipse((x-5,y-5,x+5,y+5),'#2c302b',outline='#969478',width=2)
    yield 'ms_post',age(im,1.34)
    im,d=canvas('#4b5147',256,256)
    rng=Random(612)
    for n in range(420):
        x=rng.randrange(256);y=rng.randrange(256)
        d.line((x,y,x+rng.randrange(2,13),y+rng.randrange(-2,2)),rng.choice(['#474b44','#545749','#4b5044']))
    yield 'ms_olive',age(im,1.6)

def chart_items(s,x,y,slot):
    if s.chapter not in NOTES:return
    from .errands import mobile
    for i in range(1,len(NOTES[s.chapter])+1):
        o=mobile(s,f'xd_slip{slot}_{i}',(x,y,76),(1,18,1),_handheld=True)
        o.mats[0]=f'xdu/scare_chart_slip{s.chapter}_{i}'
    if s.chapter not in (9,11,14):return
    mark=mobile(s,f'xd_cargo{slot}',(x,y,76),(1,1,1),_handheld=True)
    mark.mats[0]=f'xdu/scare_chart_cargo{s.chapter}'

def station(s):
    """A transit trunk with a hinged, lined presentation cover, on the curb.
    The player crosses *beside* it. No invisible trigger solid on the road.
    """
    from .errands import mobile
    from .handgoods import detail
    assert s.chapter==9
    x,y,z=RECEIPT
    from math import hypot
    nearest=min(hypot(cx-x,cy-y) for cx,cy,cz in s.course if cz<92)
    assert 66<nearest<=185,('clear approach to the case',nearest)
    old=s.group,s.tier
    s.group,s.tier='scenario',0
    def box(a,b,c,d,e,f,mat='iron',front=None,solid=False):
        q=s.box(x+a,y+b,c,x+d,y+e,f,mat,structural=solid,
                sides={0:front} if front else None,mode='fit' if front else 'tile')
        if not solid:q.visual_only=True
    # Castors stand on the curb top, not on the asphalt. The deep base
    # and open lid have independent collision. Hardware is render-only.
    for side in (-24,24):
        for xx in (0,24):
            box(xx-2,side-3,5,xx+2,side+3,10,'rb_gasket')
            box(xx-3,side-4,10,xx+3,side+4,12,'silver')
    box(-4,-30,12,29,30,42,'ms_olive',solid=True)
    box(-5,-31,12,30,31,14,'iron')
    box(-5,-31,39,30,31,42,'silver')
    box(-5,-30,42,29,30,44,'rb_gasket')
    box(-5,-23,19,-4,23,35,'ms_olive','ms_post')
    for side in (-27,27):
        box(-6,side-2,12,-4,side+2,42,'silver')
        box(-7,side-2,32,-6,side+2,43,'rb_gasket')
        box(-8,side-1,35,-7,side+1,41,'silver')
        box(2,side-2,43,6,side+2,79,'iron')
        box(-3,side-3,43,6,side+3,45,'silver')
    box(3,-25,44,6,25,78,'ms_olive',solid=True)
    box(2,-24,45,3,24,76,'rb_gasket')
    box(1,-23,46,2,-12,74,'paper')
    box(0,-19,47,1,-13,64,'ms_carton')
    box(1,13,48,2,21,73,'ms_carton')
    box(-1,14,47,1,20,61,'paper')
    box(-3,-12,44,3,12,45,'iron')
    box(1,-30,77,7,30,80,'silver')
    box(-2,-15,74,2,15,77,'tube')
    s.pools.append((x-24,y,74,(115,90,57),146))
    s.receipt=RECEIPT
    packet=mobile(s,'xd_packet',RECEIPT,(3,11,12))
    detail(packet)
    detail(mobile(s,'xd_folio_straps',RECEIPT,(11,9,15),parentname='xd_packet'))
    s.group,s.tier=old

