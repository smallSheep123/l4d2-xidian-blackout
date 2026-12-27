"""Teaching-area thresholds, from B's back-of-house to the reading rooms.

The connector above the library delivery alley is retained. The service
window and loading door below it are a campaign arrangement. The modelled
lecture benches determine the seating plan. Course allocations are fictional.
"""
def paints():
    """Small folded sheets in actual holders. Avoid inventing staff or dates."""
    from PIL import Image,ImageDraw,ImageFont
    import numpy as np
    def page():
        im=Image.new('RGB',(1024,704),(208,202,180))
        d=ImageDraw.Draw(im)
        def text(x,y,t,h=29,heavy=False,ink='#313f41'):
            f=ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if heavy else '')+'.ttc',h)
            from .sign_ink import choose
            d.text((x,y),t,font=choose(t,h,f),fill=ink,anchor='mm')
        return im,d,text
    def printout(im,number):
        rng=np.random.default_rng(98+number)
        yy,xx=np.indices((704,1024))
        p=xx+yy*.024-518
        cast=-11*np.exp(-abs(p/6))+6*np.exp(-abs((p-7)/4))
        edge=np.minimum.reduce((xx,yy,1023-xx,703-yy))
        cast+=rng.normal(0,4,(704,1024))-28*np.exp(-edge/20)
        for _ in range(13):
            r=rng.uniform(15,90)
            D=((xx-rng.uniform(0,1024))**2+(yy-rng.uniform(625,786))**2)/r**2
            cast-=np.exp(-D)*rng.uniform(10,25)
        return Image.fromarray(np.clip(np.asarray(im)+cast[:,:,None],0,255).astype('uint8')).resize(
            (512,512),Image.Resampling.LANCZOS)
    for j,grid in enumerate((
        (('高等数学','','线性代数','高等数学',''),
         ('','大学物理','大学英语','','大学物理'),
         ('讨论课','概率论','','概率论','研讨'),
         ('','研讨','','大学英语',''),('','','','','')),
        (('','电路分析','高等数学','','电路分析'),
         ('大学物理','高等数学','','大学物理',''),
         ('信号与系统','','大学英语','信号与系统',''),
         ('','数字电路','','习题课','大学英语'),
         ('','','专题讲座','','')))):
        im,d,text=page()
        text(512,69,'教 室 课 表' if j==0 else '信远楼 111   课表',51,True)
        for i in range(6):
            x=44+i*156
            if i==0:d.rectangle((44,133,980,195),'#566866')
            text(x+78,164,('节次','周一','周二','周三','周四','周五')[i],33,True,'#eee9d7')
            d.line((x,133,x,645),'#505c58',3)
        d.line((980,133,980,645),'#505c58',3)
        for i,row in enumerate(grid):
            y=195+i*90
            d.line((44,y,980,y),'#616765',2)
            text(122,y+45,('1–2','3–4','5–6','7–8','9–10')[i],33)
            for k,title in enumerate(row):
                if title:text(278+k*156,y+46,title,26 if len(title)>4 else 30)
        d.line((44,645,980,645),'#535e5a',3)
        yield 'cp_course'+str(j),printout(im,j)
    im,d,text=page()
    text(512,59,'阶梯教室座位图',49,True)
    d.rectangle((376,115,648,164),'#536462')
    text(512,140,'讲  台',30,True,'#eae6d2')
    for i in range(8):
        y=190+i*54+(42 if i>=4 else 0)
        text(46,y+17,str(i+1),26,True)
        for j in range(24):
            x=82+j*33+46*(int(j>=6)+int(j>=18))
            d.rounded_rectangle((x,y,x+26,y+30),3,'#697477','#414c50',2)
            d.line((x+3,y+24,x+23,y+24),'#c5c6b8',2)
    yield 'cp_seats',printout(im,2)


def _part(s,x,y,z,X,Y,Z,key,*,solid=False,front=None):
    o=s.box(x,y,z,X,Y,Z,key,structural=solid,sides=front,
            mode='fit' if front else 'tile')
    o.full=True
    if not solid:o.visual_only=True
    return o


def _paper(s,x,y,z,key,w=25,rail=False):
    """North face of the corridor wall, two wall cleats and a steel clip."""
    Y=y+(2 if rail else 0)
    if rail:
        for h in (z+2,z+30):
            _part(s,x-w+4,y,h,x+w-4,Y,h+2,'iron')
    _part(s,x-w-2,Y,z-2,x+w+2,Y+2,z+36,'wr_zinc')
    _part(s,x-w,Y+2,z,x+w,Y+3,z+34,'paper',front={3:key})
    _part(s,x-w-3,Y+2,z-2,x+w+3,Y+4,z,'silver')
    _part(s,x-w-3,Y+2,z+34,x+w+3,Y+5,z+36,'silver')
    _part(s,x-7,Y+3,z+31,x+7,Y+5,z+34,'iron')


def _fan_bank(s):
    """Back-to-back chapter views of the same condenser under the B wing.

    The previous side screen ended 90 HU short of the wall. Seat its last
    support on the casing rather than running a second fence into the wall.
    """
    x=2816 if s.chapter==7 else -3136
    y=-2290 if s.chapter==7 else 4686
    def panel(l,b,z,r,t,h,key,**kwargs):
        return _part(s,x+l,y+b,z,x+r,y+t,h,key,**kwargs)
    if s.chapter==8:
        for o in s.boxes:
            if o.group=='detour' and o.b==(-3141,3530,0,-3131,4598,145):
                # Four existing 256-HU panels run from 3535.75 to 4559.75
                # and end at 128 high. Fit the actual end plates as well.
                o.b=(-3141,3535,0,-3131,4561,128)
    panel(-21,-124,0,113,0,8,'stone',solid=True)
    panel(-18,-121,8,110,-2,145,'wc_metal',solid=True)
    panel(-21,-124,145,113,0,150,'wr_zinc')
    panel(-21,-111,17,-18,-14,135,'iron')
    panel(-22,-106,23,-21,-19,130,'ed_louvre')
    panel(-17,-124,16,107,-121,137,'wc_return')
    for z in (21,78):
        for u in (-12,49):
            panel(u,-125,z,u+55,-124,z+54,'ed_louvre')
    for z in (12,74,137):
        panel(-20,-125,z,112,-120,z+3,'wr_zinc')
        panel(-23,-114,z,-21,-10,z+3,'silver')
    for a in range(28,129,12):
        panel(-24,-109,a,-22,-16,a+2,'wr_zinc')
    panel(110,-108,14,113,-8,139,'ed_louvre')
    for u in (77,91):
        panel(u,-5,150,u+5,0,165,'iron')
    if s.chapter==8:
        panel(-5,-126,0,5,-125,128,'wr_zinc')


def _receiving(s):
    """A recessed receiving hatch, shutter and steel plant door under the
    existing bridge. Neither the stairs nor the ground-floor entry move.
    """
    def P(x,y,z,X,Y,Z,m,**kw):
        return _part(s,x,y,z,X,Y,Z,m,**kw)
    # The rear return meets the end of the existing campus screen.
    P(-3230,3144,0,-3118,3530,168,'lv_limestone',solid=True)
    P(-3141,3530,0,-3131,3535,137,'wr_zinc',solid=True)
    P(-3230,3004,163,-3118,3144,168,'stone',solid=True)
    P(-3127,3004,0,-3118,3144,163,'wc_return',solid=True)
    P(-3230,3004,0,-3127,3012,44,'wc_return',solid=True)
    P(-3230,3004,97,-3127,3012,163,'lv_limestone',solid=True)
    P(-3230,3004,48,-3218,3012,97,'iron',solid=True)
    P(-3138,3004,48,-3127,3012,97,'iron',solid=True)
    P(-3230,2988,44,-3127,3031,48,'wr_oak',solid=True)
    # Steel shutter lifted halfway over a parcel shelf. The narrow grille
    # leaves the interior visible and is too short for a crouching survivor.
    P(-3218,3005,84,-3138,3011,97,'wr_zinc',solid=True)
    for x in (-3193,-3165):
        P(x,3007,48,x+3,3010,84,'wc_metal',solid=True)
    for x in (-3210,-3172):
        P(x,3110,0,x+33,3144,82,'wood',solid=True)
        for h in (18,46,74):P(x+4,3108,h,x+29,3110,h+3,'silver')
    P(-3220,2997,102,-3133,3004,110,'wr_zinc')
    P(-3216,2995,103,-3137,2997,107,'tube')
    s.pools.append((-3179,3030,88,(73,69,55),137))
    # A stack of volumes sits on the plywood counter. This is not the
    # optional book-return control, which stays upstairs in the library.
    s.prop('shelfbooks','models/props_interiors/books01.mdl',-3206,3025,48,0)
    s.prop('file','models/props_interiors/clipboard01.mdl',-3147,2997,48,8)
    s.prop('printer','models/props_interiors/printer.mdl',-3156,3127,82,-90)
    # Recess between two real rails. All shutter ribs have a visible return.
    P(-3118,3010,0,-2814,3024,148,'wc_metal',solid=True)
    for x in (-3118,-2830):
        P(x,2998,0,x+16,3010,148,'wr_zinc',solid=True)
        P(x+4,2995,0,x+12,2998,148,'silver')
    for z in range(12,148,9):
        P(-3102,3007,z,-2830,3010,z+3,'wr_zinc')
    P(-3102,3004,0,-2830,3010,9,'iron')
    for x in (-3072,-2874):
        for a in (x,x+11):P(a,3000,28,a+2,3010,32,'iron')
        P(x,2999,28,x+13,3001,32,'silver')
    P(-3118,2991,148,-2814,3024,170,'iron',solid=True)
    P(-3118,2988,165,-2814,2991,170,'wr_zinc')
    P(-3118,3010,170,-2896,3024,214,'wc_return',solid=True)
    # Short, louvred motor compartment beyond the end of the bridge.
    P(-2814,3010,0,-2729,3024,170,'lv_limestone',solid=True)
    P(-2808,3005,12,-2735,3010,137,'wc_return')
    for z in (18,78):
        P(-2804,3003,z,-2739,3005,z+52,'ed_louvre')
        for h in range(z+6,z+50,10):P(-2804,3001,h,-2739,3003,h+2,'wr_zinc')
    P(-2896,2988,170,-2729,3030,176,'stone')
    for x in (-3104,-2830):
        P(x,2961,0,x+13,2990,17,'iron',solid=True)
        P(x,2967,17,x+13,2984,57,'wr_zinc',solid=True)
        P(x,2967,57,x+13,2984,67,'lv_limestone',solid=True)
    s.pools.append((-2980,2952,150,(63,67,58),244))


def install(s):
    if s.chapter not in (7,8,10) or getattr(s,'campus_passages',False):
        return
    state=s.group,s.tier
    try:
        s.tier=1
        if s.chapter in (7,8):
            s.group='b'
            _fan_bank(s)
        if s.chapter==7:
            s.group='a'
            _paper(s,-4788,-176,52,'cp_course0',rail=True)
            s.group='b'
            _paper(s,532,-1143,362,'cp_seats',29)
        elif s.chapter==8:
            s.group='lib'
            _receiving(s)
        else:
            s.group='xy1'
            _paper(s,-1987,1285,59,'cp_course1')
        s.campus_passages=True
    finally:
        s.group,s.tier=state
