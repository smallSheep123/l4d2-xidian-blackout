"""Ground-floor furnishings in the new galleries, separate from imported rooms.

Visible meshes use only the game's models referenced by the existing interior
and outdoor dressing modules. Keep a 120 HU strip clear through each hall.
"""
from .fixtures import prop,hull,bench
from .teaching_forms import trim
from .world import xy


def _board(s,x,y,sign,token,*,rotunda=False):
    """A corkboard with a metal channel and a folded sheet behind glass."""
    f=2 if sign>0 else 3
    if rotunda:
        # The stone cheeks end before the glass return. Keep the full
        # width of the board on the stone, with a solid backing channel.
        x-=70
        y+=sign*141
        hull(s,x-85,y-6,42,x+85,y+6,126)
    else:y+=sign*117
    s.skin(x-85,y-6,42,x+85,y+6,126,'iron',(0,1,f,4,5))
    y-=sign*7
    s.skin(x-82,y-1,45,x+82,y+1,123,token,(f,),'fit')


def _duty(s,x,y,sign,*,printer=False,rotunda=False):
    q=y+sign*97
    prop(s,'workdesk','office/desk_01',x,q,6,-90*sign)
    prop(s,'chair','interiors/chair_office2',x+23,q-sign*32,6,90*sign+18)
    hull(s,x-53,min(q-20,q-sign*43),6,x+53,max(q+20,q-sign*43),38)
    if printer:
        prop(s,'printer','interiors/printer',x-27,q,38,-90*sign)
        prop(s,'clipboard','interiors/clipboard01',x+13,q-sign*6,38,-6)
        prop(s,'books','interiors/books02',x+34,q+sign*7,38,90)
    else:
        prop(s,'monitor','interiors/computer_monitor',x+9,q+8*sign,38,-90*sign)
        prop(s,'keyboard','c17/computer01_keyboard',x+6,q-9*sign,38,-90*sign)
        prop(s,'desklamp','interiors/lamp_table01',x-38,q+7*sign,37.2,70*sign)
    prop(s,'filegroup','interiors/file_cabinet1_group',x-99,q+sign*9,6,-90*sign)
    hull(s,x-131,q-11,6,x-67,q+22,69)
    s.prop('filebox','models/props/cs_office/file_box.mdl',x-107,q+sign*9,69,13)
    _board(s,x+131,y,sign,'notice__1' if printer else 'notice__3',rotunda=rotunda)


def _utility(s,x,y,sign):
    """Analog power panel and utility trunking along the rear wall."""
    v=y+sign*109
    prop(s,'breaker','lab/powerbox02b',x,v,70,-90*sign)
    for u in (x-4,x+4):
        trim(s,u-1,v-2,82,u+1,v+2,156,'iron')
    s.prop('extinguisher','models/props/cs_office/fire_extinguisher.mdl',
           x+36,v,24,-90*sign)
    prop(s,'bin','interiors/trashcan01',x-83,v-10*sign,6,0)
    hull(s,x-97,v-10*sign-13,6,x-69,v-10*sign+13,61)
    prop(s,'litter','fairgrounds/garbage_pile03',x-29,y+70*sign,6,27*sign)


def _archive(s,x,y,sign):
    for j in (-1,1):
        q=x+j*32; v=y+sign*109
        prop(s,'shelf','interiors/bookcase_64_96',q,v,6,-90*sign)
        for z in (12.7,46.5,79.7):
            prop(s,'shelfbooks','interiors/books02',q+12*j,v+4*sign,z,0)
    hull(s,x-64,v-11,6,x+64,v+11,102)


def _rotunda(s):
    """Pair of enquiry desks, return shelves and paired detection gates."""
    s.group='lib'
    x,y=xy(440,550)
    for sign in (-1,1):
        # A wide central opening continues toward the B wing. The counters
        # stand slightly back so someone using the return shelves can pass.
        _duty(s,x+115,y+sign*215,sign,printer=sign==1,rotunda=True)
        _archive(s,x-147,y+sign*218,sign)
        bench(s,x-266,y+sign*222,5,0)
        u=x+432
        v=y+sign*92
        s.box(u-25,v-5,5,u+25,v+5,68,'silver',structural=True)
        trim(s,u-25,v-6,65,u+25,v+6,69,'iron')
        trim(s,u-12,v-6,69,u+7,v+6,72,'signal')
    prop(s,'cart','equipment/cart_utility_01',x-5,y-178,5,27)
    hull(s,x-35,y-201,5,x+25,y-155,41)
    s.look('图书馆 · 圆厅咨询台',436.5,552,35,5)


def dress(s):
    s.tier=0
    _rotunda(s)
    for key,u,v,sign,kind in (
        ('a',154,647,1,'wait'),('a',222,647,-1,'notice'),
        ('b',199,607,-1,'desk'),('b',246,607,1,'util'),
        ('b',369,608,1,'wait'),('b',405,608,-1,'notice'),
        ('c',358,649,1,'print'),('c',445,649,-1,'wait'),
        ('e',482,607.75,1,'util'),('e',515,608.5,-1,'notice'),
        ('e',579,609.25,1,'desk'),('e',718,611,1,'util'),
        ('e',753,611.5,-1,'wait'),('e',799,612.5,1,'util'),
        ('f',629.5,652,1,'notice'),('f',704,652,-1,'util'),
        ('g',766,654,1,'notice'),('g',796,654,-1,'desk'),
        ('g',896,654,-1,'wait'),('admin',819,538,-1,'desk'),
        ('admin',895,538,1,'wait'),('eng_train',632,757,1,'wait'),
        ('eng_train',687,757,-1,'notice'),('xy2',790,805,1,'notice'),
        ('xy2',820,775,-1,'wait'),('lib',445,572,1,'print')
    ):
        s.group=key
        x,y=xy(u,v)
        if kind=='desk' or kind=='print':
            _duty(s,x,y,sign,printer=kind=='print')
        elif kind=='notice':
            _board(s,x,y,sign,'notice__2')
            prop(s,'cooler','interiors/water_cooler',x+111,y+sign*105,6,-90*sign)
            hull(s,x+100,y+sign*105-10,6,x+122,y+sign*105+10,72)
        elif kind=='util':
            _utility(s,x,y,sign)
        elif kind=='wait':
            bench(s,x,y+sign*93,6,0 if sign>0 else 180)
            prop(s,'luggage','unique/airport/luggage2',x+88,y+sign*91,6,9*sign)
            hull(s,x+79,y+sign*91-17,6,x+97,y+sign*91+17,31)
            _board(s,x-114,y,sign,'notice__4')
    for key,u,v,angle,title in [('c',353,649,13,'C 楼 · 打印等候区'),
                                ('e',583,609.3,165,'E 楼 · 实验楼值班台'),
                                ('g',891,654,-8,'G 楼 · 东翼等候区')]:
        s.group=key
        s.look(title,u,v,angle,6)
