"""The upstairs teaching district mail office, facing its neighbouring deli.

The public location and building are known. The number of shelves and the
layout behind the two desks are an interpretation. Keep the original floor,
circulation, stair void and use volume. No names or real codes on parcels.
"""
from random import Random
from source import HIDE,mat
from materials import canvas,label,age
from .fixtures import rod
from .mural import Pen

def paints():
    # Old, chipped service fascia with a separate bay number at each end.
    rng=Random(315)
    im,d=canvas('#35535c',1024,192)
    ivory='#dcdaca'
    d.line((0,172,1024,172),'#998562',6)
    label(d,(216,89),'菜鸟驿站',282,58,ivory)
    d.line((421,40,421,143),'#849391',2)
    label(d,(678,72),'教学区快递服务中心',390,42,ivory)
    label(d,(601,123),'北区　　二楼',231,26,'#abb8ae')
    label(d,(951,89),'2F',78,55,'#c3c5bb')
    for j in range(27):
        x,y=rng.randrange(1024),rng.randrange(191)
        d.line((x,y,x+rng.randrange(13,67),y+1),'#425359',rng.randrange(1,4))
    yield 'ds_sign',age(im,1.15)
    for n in range(3):
        im,d=canvas(('#5b5243','#405660','#544c4d')[n],256,256)
        d.rounded_rectangle((11,11,245,245),6,outline='#acae9a',width=3)
        label(d,(127,87),'ABC'[n],152,119,ivory)
        label(d,(130,190),f'0{1+n*2} — 0{2+n*2}',182,30,ivory)
        for x in (25,230):
            d.ellipse((x-3,25-4,x+3,25+4),'#393530')
        yield f'ds_row{n}',age(im,.79)
    for n,txt in enumerate(('出库扫码','滞留件')):
        im,d=canvas('#ddd6bc',256,104)
        pen=Pen(264+n,256,104)
        pen.row(24+n*18,48,txt,56,('#344241','#78372b')[n],0,1.7,209)
        art=pen.age();im.paste(art,(0,0),art)
        d.line((0,96,256,96),'#8b7a61',2)
        yield f'ds_table{n}',age(im,.94)
    for i,col in enumerate(('#aa855a','#b99a70','#89653f','#c5b89d','#a48969')):
        im,d=canvas(col,256,170)
        d.rectangle((101,0,141,rng.randrange(28,84)),'#a27c4e')
        d.line((0,3,255,4),'#71593f',4)
        d.line((0,165,255,166),'#705038',3)
        x=rng.randrange(19,122);y=rng.randrange(29,76)
        d.rectangle((x,y,x+109,y+66),'#d9d2b9')
        d.line((x+3,y+24,x+107,y+24),'#6e705e',2)
        for j in range(9,64,4):d.line((x+j,y+34,x+j,y+59),'#35332c',rng.randint(1,3))
        label(d,(x+49,y+12),('已检','北区','加急','普件','已收')[i],74,16,'#4c4a41')
        label(d,(x+86,y+42),str(3+i),32,23,'#a03f25')
        if i==2:d.polygon(((0,127),(30,170),(0,170)),'#5b4b3a')
        if i==3:d.rectangle((208,12,227,152),'#807459')
        yield f'ds_bag{i}',age(im,1.27)

def install(s):
    if s.chapter!=13:return
    old=s.group,s.tier
    s.group,s.tier='dc',0
    def piece(l,b,z,r,t,h,m,sides=None):
        p=s.box(l,b,z,r,t,h,m,structural=False,mode='fit' if sides else 'tile',sides=sides or {})
        p.full=p.visual_only=True;p.scale_lip=False
        return p
    def one(texture):
        res=[o for o in s.boxes if o.group=='dc' and mat(texture) in o.mats]
        assert len(res)==1,(texture,len(res))
        return res[0]
    def face(o,f,m):
        o.mats=list(o.mats);o.mats[f]=mat(m)
        o.mode='fit';o.full=True;o.scale_lip=False
    rng=Random(2725)
    cartons=ties=0
    for j in range(3):
        case=one('pickup_rack'+str(j))
        l,b,z,r,t,h=case.b
        assert (r-l,t-b,z,h)==(343,52,206,316)
        # The solid back and end plates justify the existing collision.
        case.mats=[HIDE]*6
        mid=(b+t)//2
        piece(l+5,mid-1,z+4,r-5,mid+1,h-2,'wc_metal')
        for x in (l,l+84,l+170,l+257,r-4):
            for y in (b,t-4):
                piece(x,y,z,x+4,y+4,h,'rb_rim')
                piece(x-1,y,206,x+5,y+4,210,'rb_gasket')
        piece(l+1,b+3,z+3,l+4,t-3,h-2,'rb_housing')
        piece(r-3,b+3,z+3,r,t-3,h-2,'rb_housing')
        plate=one('pickup_num'+str(j))
        plate.b=(l-3,b+9,269,l+1,t-9,303)
        plate.mats=[mat('iron')]*6
        face(plate,0,'ds_row'+str(j))
        for z0 in (210,236,262,288,314):
            piece(l+4,b+4,z0,r-4,t-4,z0+2,'wc_metal')
            for y in (b+1,t-4):piece(l+4,y,z0-1,r-4,y+3,z0+2,'rb_rim')
        for left,right in ((l+4,l+84),(l+88,l+170),(l+174,l+257),(l+261,r-4)):
            for f in ([3] if j==0 else [2,3] if j==1 else [2]):
                for z0 in (212,238,264,290):
                    x=left+rng.randint(2,14)
                    if rng.random()<.11:continue
                    while x<right-14:
                        a=min(right-2,x+rng.randint(14,33))
                        height=rng.randint(8,22)
                        d=rng.randint(12,23)
                        y,Y=(mid-1-d,mid-1) if f==2 else (mid+1,mid+1+d)
                        style=rng.randrange(5)
                        piece(x,y,z0,a,Y,z0+height,'ms_carton',{f:'ds_bag'+str(style)})
                        cartons+=1
                        if rng.random()<.49:
                            m=(x+a)//2
                            piece(m-2,y,z0+height,m+2,Y,z0+height+1,'wood')
                            ties+=1
                        x=a+rng.randint(2,14)
    for j,y in enumerate((2791,3047)):
        counter=next(o for o in s.boxes if o.b==(2725,y,206,2773,y+136,247))
        face(counter,0,'lv_limestone')
        piece(2723,y-2,244,2725,y+138,247,'rb_rim')
        piece(2724,y,206,2725,y+136,212,'wc_metal')
        for slot in range(3):
            a=y+2+slot*44
            piece(2724,a,213,2725,a+42,243,'wood')
            piece(2722,a+12,236,2724,a+30,238,'iron')
        piece(2720,y+47,219,2724,y+90,235,'wc_metal',{0:'ds_table'+str(j)})
    sign=one('pickupname')
    face(sign,0,'ds_sign')
    sign.b=(2748,2820,329,2753,3148,380)
    for u in (2821,3145):
        piece(2746,u,329,2754,u+3,380,'wc_metal')
        rod(s,(2750,u+1,380),(2750,u+1,393),1.25,'iron',6)
    for h in (327,380):piece(2747,2818,h,2754,3150,h+2,'rb_rim')
    # Two raised weighing plates, backlit by the existing ceiling strip.
    # The northern one stays below the collectible carton.
    piece(2732,2800,247,2762,2829,251,'rb_housing')
    piece(2731,2799,251,2763,2830,252,'silver')
    piece(2727,2802,248,2732,2827,251,'rb_gasket')
    piece(2738,2892,247,2752,2905,250,'iron')
    rod(s,(2744,2897,250),(2746,2897,261),1.7,'rb_rim',7)
    piece(2740,2893,260,2752,2904,266,'rb_gasket')
    piece(2739,2895,261,2740,2902,265,'rb_red')
    s.pools.extend([(2957,2889,369,(74,78,70),238),(3068,3082,345,(59,53,40),210)])
    s.dispatch=dict(shelves=3,cartons=cartons,tape=ties)
    s.group,s.tier=old

