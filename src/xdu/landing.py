"""Haitang's quiet floor indices and the 7F notice case.

Only the supplied room number is used. The maintenance slips and pencil
drawing are fiction. The plates are in the hall, clear of the lift hulls.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def art():
    rng=np.random.default_rng(1800707)
    out={}
    ink='#303d39'
    def text(d,x,y,v,sz,c,kind='msyhbd.ttc',anchor='mm'):
        f=ImageFont.truetype('C:/Windows/Fonts/'+kind,sz)
        from .sign_ink import choose
        d.text((x,y),v,font=choose(v,sz,f),fill=c,anchor=anchor)
    def rivet(d,x,y,r=4):
        d.ellipse((x-r,y-r,x+r,y+r),fill='#232c28',outline='#aaad9e')
        d.line((x-r+2,y+2,x+r-2,y-2),'#8d9388',2)
    def worn(name,im,age=1.):
        h,w=im.height,im.width
        d=ImageDraw.Draw(im,'RGBA')
        for _ in range(round(w*.8*age)):
            x,y=map(int,(rng.integers(w),rng.integers(h)))
            d.line((x,y,x+int(rng.normal(0,5)),y-int(rng.normal(0,2))),
                   (31,23,20,int(rng.integers(12,84))),int(rng.integers(1,4)))
        pat=np.asarray(im).astype('f')
        p=rng.normal(113,27,(max(4,h//28),max(4,w//25))).astype('uint8')
        stain=Image.fromarray(p).resize((w,h),Image.Resampling.BICUBIC)
        pat+=(np.asarray(stain).astype('f')-118)[:,:,None]*.34*age
        pat+=rng.normal(0,5*age,(h,w,1))
        out[name]=Image.fromarray(np.clip(pat,0,255).astype('uint8'))
    for wing,label in (('n','北廊'),('s','南廊')):
        for i in range(1,8):
            im=Image.new('RGB',(512,128),'#284038')
            d=ImageDraw.Draw(im)
            d.rounded_rectangle((7,6,505,121),5,outline='#9ca997',width=3)
            d.rectangle((264,9,501,118),'#c5c5ae')
            text(d,142,59,label,64,'#e2dec7')
            text(d,333,64,str(i),79,ink,'arialbd.ttf')
            text(d,420,58,'层',57,ink)
            for x in (23,487):
                for y in (21,106):rivet(d,x,y)
            worn('hl_'+wing+str(i),im)
    # A projecting room blade made from a discarded file divider. A student
    # has drawn the same round-eared animal as the toy on a scrap of paper.
    im=Image.new('RGB',(512,256),'#b6a681')
    d=ImageDraw.Draw(im)
    d.rectangle((13,14,499,241),fill='#dbd1ae',outline='#594c37',width=4)
    for off in (0,2):
        a='#684639' if off else '#392f2b'
        d.line([(55,75+off),(119,71+off),(77,185+off)],a,10)
        d.ellipse((137,70+off,202,185+off),outline=a,width=10)
        d.line([(223,74+off),(292,70+off),(244,184+off)],a,10)
    d.line([(49,206),(143,199),(251,203),(289,199)],'#935646',5)
    for x,k in ((355,-1),(438,1)):
        d.ellipse((x-22,44-k*5,x+20,109),fill='#b78e56',outline='#553c34',width=6)
        d.ellipse((x-10,60-k*5,x+9,105),fill='#836049')
    d.ellipse((331,78,458,203),fill='#c89e5a',outline='#5c4437',width=6)
    d.ellipse((350,135,439,195),fill='#ddc9a2')
    d.ellipse((374,133,412,160),fill='#4d372e')
    for x in (365,425):
        d.ellipse((x-5,112,x+5,127),fill='#443429')
    d.line([(377,172),(393,178),(405,175),(414,169)],'#523c2c',4)
    for x in (32,480):
        rivet(d,x,32,6)
    worn('hl_scrap',im,1.21)
    im=Image.new('RGB',(512,256),'#684c31')
    d=ImageDraw.Draw(im)
    d.rectangle((10,11,502,246),fill='#73644c',outline='#402f24',width=5)
    for t in range(8):
        x=int(rng.integers(18,468))
        d.rectangle((x,37+t*24,x+33,45+t*24),fill='#897852')
        rivet(d,x+22,39+t*24,3)
    for t in range(19):
        x,y=map(int,(rng.integers(23,491),rng.integers(20,214)))
        d.ellipse((x,y,x+4,y+5),fill='#362418')
    worn('hl_board',im,1.8)
    for i,title in enumerate(('值日表','报修登记','停水通知')):
        im=Image.new('RGB',(256,384),['#bcb9a1','#c3b893','#c4b99a'][i])
        d=ImageDraw.Draw(im)
        text(d,128,42,title,28,['#35423d','#54382d','#714135'][i])
        d.line((19,79,236,79),'#8f5842',3)
        d.line((19,85,236,85),'#8f5842')
        if i!=2:
            for x in (19,75,155,236):
                d.line((x,99,x,333),'#6c6d60',2)
            for row in range(10):
                y=99+row*26
                d.line((19,y,236,y),'#6c6d60',2)
                if row>5:continue
                for px in (25,83,162):
                    stroke=[(px+j*3,y+int(rng.integers(4,21))) for j in range(13)]
                    d.line(stroke,'#646462',2)
        else:
            for j,v in enumerate(('水泵检修','请提前蓄水','离开宿舍时','请关好水龙头')):
                text(d,24,130+j*35,v,19,'#534b3d','msyh.ttc','lm')
            d.ellipse((136,266,221,351),outline='#975845',width=4)
            d.arc((142,272,215,345),28,268,'#975845',2)
            text(d,178,306,'作废',24,'#9a5b48')
            d.polygon([(255,294),(148,384),(255,384)],fill='#73644c')
        rivet(d,122,14,6)
        worn('hl_paper'+str(i),im,1.4)
    im=Image.new('RGB',(512,512),'#642f28')
    d=ImageDraw.Draw(im)
    d.rectangle((11,11,500,500),fill='#974534',outline='#a76854',width=3)
    for x,y in ((27,27),(485,27),(27,485),(485,485)):
        rivet(d,x,y,6)
    d.rectangle((52,53,458,336),fill='#2c3330',outline='#342821',width=7)
    d.rectangle((56,60,452,330),outline='#a07d68',width=4)
    d.rectangle((66,65,134,333),fill='#3c2923')
    for i in range(4):
        x=139+65*i
        d.rectangle((x,78,x+64,330),fill='#494a3e')
        for k in range(10):
            px=x+k*6
            d.line((px,94-2*k,px-7,329),'#353b31',2)
    d=ImageDraw.Draw(im,'RGBA')
    d.polygon([(64,61),(317,61),(153,327),(64,327)],(150,165,158,30))
    d.polygon([(344,65),(389,65),(235,326),(195,326)],(183,185,167,28))
    text(d,253,222,'消 火 栓',56,'#bead96')
    for t in (395,416,437):
        d.line((89,t-3,358,t-3),'#562921',6)
        d.line((91,t+3,356,t+3),'#9d5541',5)
    worn('hl_fire',im,1.9)
    im=Image.new('RGB',(128,256),'#918775')
    d=ImageDraw.Draw(im)
    d.rectangle((6,6,121,249),outline='#403b35',width=4)
    for y in (20,236):rivet(d,63,y,6)
    for y in (38,131):
        d.rectangle((17,y,110,y+86),fill='#302e2a')
        d.rectangle((20,y+4,107,y+76),fill='#c3b79f')
        d.line((24,y+6,104,y+6),'#ddd1b9',5)
        d.line((26,y+71,103,y+71),'#897f6d',4)
    worn('hl_switch',im,1.36)
    return out


def install(s):
    if s.chapter!=14 or hasattr(s,'landing_finish'):return
    from htlift import FINAL_STOPS
    ox,oy=s.cores['ht'][:2]
    keep=s.group,s.tier
    s.group,s.tier='ht',0

    def part(l,b,z,r,t,h,base='wc_metal',faces=None):
        a=s.box(ox+l,oy+b,z,ox+r,oy+t,h,base,mode='fit' if faces else 'tile',sides=faces)
        a.landing_fit=True
        a.visual_only=True
        a.scale_lip=False
        a.full=True
        return a

    # Four quiet hanging indices. Keep a minimum of 101 HU beneath them.
    # Bars clamp to the ceiling, not the deck of the floor overhead.
    indices=0
    for wing,u,v in [('n',508,905),('n',-1236,1150),('s',-1226,-161),('s',654,318)]:
        for i,z in enumerate(FINAL_STOPS,1):
            top=1074 if i==7 else FINAL_STOPS[i]-(16 if u==654 else 14)
            key='hl_'+wing+str(i)
            part(u-2,v-32,z+101,u+2,v+32,z+117,faces={0:key,1:key})
            for dv in (-23,23):
                part(u-1,v+dv-1,z+117,u+1,v+dv+1,top,'iron')
            indices+=1

    # The north passage is between walls at 835 and 974. A perpendicular
    # room sign just above eye level is readable on the approach from
    # either end. The number on the original jamb is preserved.
    part(-131,969,1025,-118,974,1050,'wood')
    for h in (1029,1045):
        part(-126,963,h,-122,969,h+2,'iron')
    part(-126,927,1028,-122,963,1046,'wood',{0:'hl_scrap',1:'hl_scrap'})
    # Old brass skirting. Stop at the two returns of the open door.
    for x,r in ((-1132,-292),(-159,681)):
        part(x,972,934,r,974,942,'wc_sill')
    part(-1132,835,934,681,837,942,'wc_sill')
    # Supply-side notice case. Its ledge and paper clips have their own
    # profile. Framed items occupy at most ten units from the wall.
    def case(cx,positive):
        def item(l,a,z,r,b,h,m='wc_metal',key=None):
            face=3 if positive else 2
            j,k=(835+a,835+b) if positive else (974-b,974-a)
            return part(cx+l,j,934+z,cx+r,k,934+h,m,{face:key} if key else None)
        item(-57,0,43,57,3,101,'wood','hl_board')
        for x in (-60,57):
            item(x,0,40,x+3,6,104)
        item(-57,0,101,57,6,104)
        item(-57,0,40,57,8,43)
        item(-57,7,43,57,8,45,'silver')
        for j,x in enumerate((-52,-15,22)):
            z=53-(j%2)*4
            i=j if positive else (j+1)%3
            item(x,3,z,x+27,4,z+41,'paper','hl_paper'+str(i))
            item(x+11,4,z+38,x+16,5,z+42,'iron')
        item(25,4,43,46,6,45,'wood')
    case(357,True)
    case(-650,False)
    # Surface-mounted fire cabinet, cover, clips and conduit. Two
    # existing game props in the open lower bay keep the gauge and hose.
    # Their local back is x=-.0845 and the foot is z=-1. Set them on
    # the lower tray (top at 14) with the wall mounts on the back sheet.
    base=490
    def bay(a,b,z,c,d,h,m='wc_metal',faces=None):
        return part(base+a,835+b,934+z,base+c,835+d,934+h,m,faces)
    bay(-28,0,13,28,2,101,'iron')
    for a in (-28,25):
        bay(a,2,14,a+3,16,98,'wc_metal')
    for z in (11,50,98):
        bay(-25 if z==50 else -28,2,z,25 if z==50 else 28,16,z+3,'wc_metal')
    bay(-25,2,53,25,14,98,'wc_metal',{3:'hl_fire'})
    for z in (65,87):
        bay(-26,16,z,-23,18,z+6,'silver')
    for z in (68,78):
        bay(16,14,z,18,18,z+2,'silver')
    bay(16,17,70,18,18,78,'silver')
    for a in (-10,10):
        s.prop('extinguisher','models/props/cs_office/fire_extinguisher.mdl',
               ox+base+a,oy+837.09,934+15,90)
    for x in (507,486):
        part(x,839,1035,x+4,843,1074,'iron')
        part(x-1,835,1055,x+5,839,1059,'wc_metal')
        part(x-1,843,1055,x+5,845,1059,'wc_metal')
    # A visible service duct with bends over the 7F passage, set behind
    # the index and the existing lamp. No route or aperture is sealed.
    for x,r in ((-1102,-477),(-467,444)):
        part(x,835,1057,r,843,1063,'wc_metal')
        for a in range(x+48,r-5,173):
            part(a,843,1056,a+3,844,1064,'silver')
    part(-477,835,1050,-467,848,1067,'iron')
    for x in (-563,90):
        part(x,835,942,x+3,838,967,'wc_metal')
        part(x,835,984,x+3,838,1057,'wc_metal')
        part(x-4,835,967,x+7,840,984,'iron',{3:'hl_switch'})
    s.landing_finish={'indices':indices,'cases':2,'number':707}
    s.group,s.tier=keep

