"""Projection materials for the south district. Drawings in local coordinates.

Tileable sheets on sloping BSP faces are drawn at one texel per Hammer unit.
Cut-out steel lettering and mesh use the project's alpha-test material family.
"""
from random import Random
from math import cos,sin,tau
from PIL import Image, ImageDraw
from materials import canvas, label, age
from . import arena_envelope

def sheets():
    # Metallic standing seams, warm panels and a high-frequency folded soffit.
    rng=Random(7549)
    yield 'so_bowl',arena_envelope.bronze()
    im,d=canvas('#b2b1a8')
    for i in range(0,256,8):
        d.line((i,0,i,255),'#80868a',2)
        d.line((i+2,0,i+2,255),'#dbd7ce')
    d.line((0,0,255,0),'#7f8482',2)
    yield 'so_rib',age(im,.55)
    for name,colour in [('so_fold','#cbb791'),('so_pier','#b3b0a7')]:
        im,d=canvas(colour)
        for y in range(0,256,64):
            d.line((0,y,255,y),'#776f64',2)
            d.line((0,y+2,255,y+2),'#e4daca')
        for x in range(0,256,64 if name=='so_fold' else 128):
            d.line((x,0,x,255),'#716b5e')
            d.line((x+1,0,x+1,255),'#ddd0b9',2)
            if name=='so_fold':
                for c in range(4,12):
                    d.line((x+c,0,x+c,255),(106+c*6,87+c*6,72+c*6))
        yield name,age(im,.45)
    for name in ('so_foyer','so_fins'):
        im,d=canvas('#17232b',512,512)
        for x in range(0,512,64):
            for y in range(0,512,64):
                k=rng.randrange(-8,8)
                d.rectangle((x+2,y+2,x+61,y+61),(45+k,58+k,67+k))
                d.line((x+3,y+4,x+3,y+60),'#7a8685')
                d.line((x+3,y+3,x+61,y+3),'#687377')
                if name=='so_fins':
                    d.rectangle((x,y,x+43,y+62),'#baa47c')
                    d.rectangle((x+39,y,x+47,y+63),'#76634e')
                    d.line((x,y,x,y+63),'#f0dfbc',2)
                else:
                    d.polygon(((x+9,y+12),(x+42,y+14),(x+57,y+36),(x+13,y+29)),
                              (46+k,61+k,71+k))
                    if rng.random()<.09:
                        d.line((x+10,y+20,x+45,y+20),'#958c74',2)
        yield name,age(im,.53)

def letters():
    for key,title,cap,hue in [
            ('arena','远 望 谷 体 育 馆','I N V E N G O    G Y M N A S I U M','#f6f2e6'),
            ('museum','西安电子科技大学博物馆','XIDIAN UNIVERSITY    MUSEUM','#bd3640'),
            ('pool','西安电子科技大学    终南游泳馆','X I D I A N   U N I V E R S I T Y         Z H O N G N A N   N A T A T O R I U M','#fff6dc')]:
        im=Image.new('RGBA',(1024,256))
        d=ImageDraw.Draw(im)
        if key=='museum':
            for x in range(25,1024,88):
                d.line((x,3,x,255),'#686e70',3)
                d.line((x,19,x+88,143),'#686e70',2)
            for y in (16,77,137,179,227):d.line((26,y,998,y),'#6f7476',2)
        for o,col in [(6,'#28272a'),(3,'#545151'),(0,hue)]:
            label(d,(512+o,80+o),title,962,112,col)
            label(d,(512+o/2,191+o/2),cap,920,45,col)
        if key=='arena':
            for i in range(4):
                # The flared wall widens from 234 HU to 256 HU per sector.
                # Pre-project each row. The left edge crosses the U seam.
                panel=Image.new('RGBA',(256,256))
                for y in range(256):
                    w=round(256-22*y/255)
                    u=round(117-w*.5)
                    strip=im.crop((256*i,y,256*(i+1),y+1)).resize((w,1))
                    panel.paste(strip,(u,y))
                    if u<0:panel.paste(strip,(u+256,y))
                yield 'scare_so_arena'+str(i),panel
        else:yield 'scare_so_'+key,im
    from .wire_art import court
    yield 'scare_so_mesh',court()

def courts():
    im,d=canvas('#4d7066')
    yield 'so_court_base',age(im,.72)
    im=Image.new('RGBA',(64,64))
    d=ImageDraw.Draw(im)
    for i in range(0,64,10):
        d.line((i,0,57-i*.8,58),'#c8c6b1',3)
        d.line((i,0,7+i*.8,58),'#b2ad99',3)
    d.line((5,58,58,58),'#bebaa2',3)
    yield 'scare_so_net',im
    # One north-south court. Line width of 3px is roughly 5 cm in the world.
    for name,green,red in [('so_court','#618479','#ac5854'),('so_blue','#446a8f','#67859e'),
                           ('so_half','#648675','#b75852')]:
        h=512 if name=='so_half' else 1024
        im,d=canvas(green,512,h)
        paint='#d9ddcb'
        d.rectangle((20,31,491,h-32),outline=paint,width=3)
        if h==1024:
            d.line((20,512,491,512),fill=paint,width=3)
            d.ellipse((192,448,320,576),fill=red,outline=paint,width=3)
        d.rectangle((171,31,341,230),fill=red,outline=paint,width=3)
        d.ellipse((194,171,318,295),outline=paint,width=3)
        d.arc((41,-126,471,313),0,180,paint,width=3)
        for x in (41,469,254):
            d.line((x,31,x,94),paint,width=3)
        d.arc((215,46,297,128),0,180,paint,width=3)
        d.line((222,71,290,71),fill=paint,width=3)
        if h==1024:im.paste(im.crop((0,0,512,420)).transpose(Image.Transpose.FLIP_TOP_BOTTOM),(0,604))
        yield name,age(im,.7)
    im,d=canvas('#b6d3d2',512,512)
    for i in range(0,512,8):
        d.line((0,i,511,i),'#859d9e')
        d.line((i,0,i,511),'#859d9e')
    for i in range(8):
        y=32+i*64
        d.line((28,y,484,y),'#284862',5)
        for x in (28,484):d.line((x,y-12,x,y+12),'#213a52',5)
    yield 'so_learn',age(im,.73)
    im,d=canvas('#3d5c69',128,64)
    d.rectangle((1,1,126,62),outline='#d7d5bf',width=4)
    d.rectangle((44,27,84,57),outline='#fdf2dc',width=3)
    yield 'so_board',age(im,.48)

def paints():
    yield from sheets()
    yield from letters()
    yield from courts()
    yield from elevations()
    yield from site_art()
    yield from south_metal()
    yield from conference()
    yield from laboratory_facades()

def bays(levels,variant,*,cols=7,width=1024,height=1024):
    """Shadowed inset windows, perforated guards, curtains and HVAC boxes."""
    house=variant in ('south','north','bookend','tower')
    colour={'south':'#b8aca0','north':'#beb0a4','bookend':'#c1b29e','tower':'#c9c3b9',
            'office':'#af8671','lab':'#b8aa8f','semi':'#bdaa8a'}[variant]
    im,d=canvas(colour,width,height)
    rng=Random(levels*983+cols+sum(map(ord,variant)))
    base=im.getpixel((0,0))
    for y in range(0,height,20):
        d.line((0,y,width,y),tuple(c-12 for c in base))
    W,H=width/cols,height/levels
    for n in range(levels):
        u=round(n*H)
        v=round((n+1)*H)
        for i in range(cols):
            L=round(i*W)
            R=round((i+1)*W)
            if variant=='bookend' and i>0:continue
            if variant=='tower' and i in (1,5):
                d.rectangle((L,u,R,v),fill='#44515a')
                d.rectangle((L+2,u,L+15,v),fill='#736f65')
            if variant=='lab':
                d.rectangle((L,u,L+11,v),fill='#a19278')
                d.line((L+12,u,L+12,v),fill='#d1c1a6',width=4)
            if variant=='north' and i%4==3:
                d.rectangle((L+3,u,R,v),fill='#a18e7b')
                d.line((L,u,L,v),fill='#726957',width=6)
            balcony=variant=='south' and i in (0,3,6)
            a=L+round(W*(.06 if balcony else .19))
            b=u+round(H*(.05 if variant=='lab' else .18))
            c=R-round(W*(.05 if balcony else .21))
            e=v-round(H*(.12 if balcony else .22))
            if variant=='bookend':
                a=L+round(W*.48)
                c=R-round(W*.12)
            d.rectangle((a-4,b-4,c+5,e+7),fill='#746d62')
            d.rectangle((a-2,b-2,c+2,e+3),fill='#383b39',outline='#d2cfbc',width=3)
            k=rng.randrange(-8,11)
            glass=(42+k,53+k,59+k)
            lit=rng.random()<.062
            d.rectangle((a+4,b+6,c-3,e-4),fill='#a98459' if lit else glass)
            if rng.random()<.46:
                d.rectangle((a+4,b+6,c-3,b+rng.randrange(10,max(13,e-b-4))),
                            fill='#d4b582' if lit else rng.choice(('#6d756d','#566465','#333742')))
            if house and rng.random()<.49:
                for p in range(a+4,a+round(.2*W),4):
                    d.line((p,b+7,p,e-5),fill=rng.choice(('#7a7566','#806e64','#655755')),width=2)
            for r in (1/3,2/3):
                x=round(a+r*(c-a))
                d.line((x,b,x,e),'#292b28',5)
                d.line((x-2,b,x-2,e),'#a9a69d',2)
            d.line((a,b+round((e-b)*.23),c,b+round((e-b)*.23)),'#2b3033',3)
            d.line((a-4,e+2,c+4,e+2),'#d2c7b6',4)
            if balcony:
                for x in range(a,c,6):
                    d.line((x,e-31,x,e),'#a29c90',2)
                d.line((a,e-30,c,e-30),'#ded7c7',4)
                d.line((L,v-8,R,v-8),'#766956',7)
            if house and not balcony and rng.random()<.63:
                d.rectangle((c-11,e-18,c+19,e+1),'#a69e8b',outline='#635e53',width=1)
                d.ellipse((c-8,e-16,c+5,e-3),fill='#535554',outline='#c3bfb6',width=2)
                for x in range(c+8,c+18,3):d.line((x,e-15,x,e-3),'#5d5d53')
        d.line((0,v-1,width,v-1),'#8c8174',2)
    return age(im,.72)

def elevations():
    yield 'so_school',bays(3,'office',height=512)
    # The GIS shows a tall painted wall at the kindergarten. Preserve its
    # colour bands with a new weathered rainbow and paper-kite composition.
    im,d=canvas('#839fa1',512,512)
    for i,c in enumerate(('#a94c41','#dc9363','#bfaa69','#698877','#557788')):
        a=i*14
        d.arc((16+a,202+a,482-a,794-a),178,358,c,15)
    for a,b,c in ((99,103,'#c38363'),(242,162,'#928075'),(378,73,'#a55f52')):
        d.polygon(((a-23,b),(a+5,b-42),(a+29,b+5),(a-12,b+69)),c,'#dfcab4')
        d.line((a-12,b+69,a-28,b+98,a-12,b+113,a-21,b+141),'#d0c9ad',3)
    for y in range(0,512,22):d.line((0,y,511,y),'#707e7a')
    yield 'so_school_art',age(im,.85)
    yield 'so_anx_header',bays(1,'semi',cols=5,width=512,height=128)
    yield 'so_tower_slot',bays(17,'tower',cols=3,width=256,height=2048)
    for count in (7,11):
        yield f'so_end{count}',bays(count,'bookend',cols=1,width=128,height=2048 if count>7 else 1024)
    yield 'so_upper_n',bays(7,'north')
    yield 'so_upper_s',bays(7,'south')
    # Corner glazing differs from the muted green balconies on the inner
    # streets. Elevation skins and free facets use opposite V directions.
    for key,c in [('so_projecting','#475d75'),('so_recess_bay','#475654')]:
        yield key,_balconies(c,11,2048)
    yield 'so_recess',_balconies('#455854',7,1024).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    yield 'so_slot',_balconies('#4a4a42',7,1024,rail=True).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    # Recessed grille and intercom, with a slim glazed transom. This is a
    # closed residential entry. Avoid inventing an address or shop name.
    im,d=canvas('#927e6c',256,256)
    d.rectangle((5,1,251,255),'#363e3b','#b19d83',5)
    d.rectangle((26,38,219,251),'#252e31','#836b54',6)
    for i in range(5):
        x=35+i*35
        d.rectangle((x,5,x+29,31),'#525855','#252c2b',4)
    for x in (34,124):
        d.rectangle((x,44,x+84,244),'#433e36','#9a8266',3)
        d.rectangle((x+9,51,x+75,183),'#263035','#867159',2)
        d.rectangle((x+8,192,x+76,234),'#483c30','#6e5947',3)
        for i in range(4):
            u=x+17+i*16
            d.line((u,52,u,181),'#876e53',3)
        for y in (97,132):d.line((x+10,y,x+75,y),'#76644d',3)
    for x in (111,128):
        d.line((x,123,x,168),'#c4b496',4)
    d.rectangle((225,86,246,131),'#3f4443','#afa491',2)
    d.rectangle((229,91,241,103),'#272f2e')
    for j in range(4):
        for i in range(3):
            x=230+5*i
            y=108+5*j
            d.rectangle((x,y,x+2,y+2),'#ada79b')
    yield 'so_unit',age(im,.56)
    for name,n,v in [('so_semi',3,'semi'),('so_lab_base',2,'lab'),
                     ('so_flat',11,'south'),('so_corridor',11,'north'),
                     ('so_teacher',17,'tower')]:
        yield name,bays(n,v,height=2048 if n>10 else 1024 if n>3 else 512)
    for v in ('south','north','bookend'):
        # Quick BSP facets use a right-handed v tangent and physical pixels.
        im=bays(7,v,cols=4 if v=='bookend' else 7,width=512 if v=='bookend' else 1024)
        yield 'so_diag_'+v,im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)

def _balconies(glass,n,H,rail=False):
    rng=Random(232+n)
    im,d=canvas('#b2917f',128,H)
    for i in range(n):
        a,b=round(i*H/n),round((i+1)*H/n)
        d.line((0,a+2,127,a+2),'#77604e',5)
        d.line((0,a+7,127,a+7),'#ceb39e',3)
        if rail:
            d.rectangle((13,a+9,114,b-9),'#51453c')
            d.rectangle((25,a+15,102,b-11),'#8c7768')
        t=a+int((b-a)*.13)
        y=b-int((b-a)*.19)
        d.rectangle((4,t,123,y),glass,'#352f2d',4)
        for x in (7,36,65,94):
            if rng.random()<.32:
                d.rectangle((x,t+7,x+25,t+rng.randint(20,61)),
                            rng.choice(('#676960','#858073','#444341','#6b6054')))
            d.line((x,t,x,y),'#383b36',3)
            d.line((x+2,t,x+2,y),'#9c9982')
        d.line((7,t+24,123,t+24),'#2e3433',4)
        d.line((6,t+26,123,t+26),'#8b8c7f',1)
        if rail:
            d.rectangle((0,y,127,b-5),'#4a4039')
            for x in range(4,128,7):d.line((x,y-24,x,b-5),'#928678',3)
            d.line((0,y-24,127,y-24),'#d0b196',5)
        else:
            d.line((2,y+2,125,y+2),'#d2bcac',5)
            d.line((4,y+6,123,y+6),'#665447',3)
    return age(im,.74)

def site_art():
    # Low projecting museum sign, with individual metal letters on stone.
    im,d=canvas('#aaa79a',1024,256)
    for x in range(0,1024,128):d.line((x,0,x,256),'#9e9d93',2)
    for offset,c in ((6,'#726956'),(-1,'#ecdfca'),(0,'#394850')):
        label(d,(512+offset,98+offset),'西安电子科技大学 博物馆',801,79,c)
        label(d,(512+offset,170+offset),'XIDIAN UNIVERSITY    MUSEUM',795,42,c)
    yield 'so_marquee',age(im,.57)
    im,d=canvas('#241b1a',512,128)
    label(d,(257,65),'欢迎参观西安电子科技大学博物馆！',480,34,'#e8482e')
    d.rectangle((11,12,501,116),outline='#9d3525',width=4)
    for x in range(0,512,4):d.line((x,0,x,128),'#4f211b')
    for y in range(0,128,4):d.line((0,y,512,y),'#4f211b')
    yield 'so_header',age(im,.22)
    im,d=canvas('#a6a49f',512,512)
    rng=Random(148)
    for j in range(8):
        for i in range(5):
            l=i*128-(j%2)*64
            t=64*j
            k=rng.randrange(-10,6)
            d.rectangle((l,t,l+127,t+63),(163+k,162+k,157+k),'#73746d',2)
            d.line((l+2,t+2,l+125,t+2),'#c2c3bc',2)
    yield 'so_walk',age(im,.62)
    im,d=canvas('#4b4c49')
    d.ellipse((0,0,255,255),'#383c39','#736656',6)
    for y in range(-96,100,14):
        w=int((110**2-y*y)**.5)
        d.line((128-w,128+y,128+w,128+y),'#726e63',4)
    d.ellipse((92,92,164,164),'#4c4b48','#94826f',3)
    yield 'so_cap',age(im,.85)
    yield arena_envelope.STONE,arena_envelope.stone()
    # Survey panorama: twenty-two alternating louvre/glass bays over
    # eight rows. Paint only indirect light and a broken tree silhouette.
    im,d=canvas('#182126',1024,256)
    for j in range(8):
        t=j*32
        for i in range(22):
            x=round(i*1024/22)
            R=round((i+1)*1024/22)-2
            if (i+j)%2==0:
                for h in range(t+4,t+31,4):
                    d.line((x+2,h,R,h),'#6e7372',2)
                    d.line((x+2,h+2,R,h+2),'#373a38',2)
            else:
                k=rng.randrange(-12,11)
                for a in range(x+2,R+1):
                    horizon=95+int(33*sin(a*.017)+17*sin(a*.053))+rng.randrange(-11,12)
                    d.line((a,t+3,a,t+29),(76+k,100+k,120+k))
                    if t+29>horizon:
                        d.line((a,max(t+3,horizon),a,t+29),(23+k,43+k,40+k))
                    if t+29>209:d.line((a,max(t+3,210),a,t+29),(62+k,74+k,80+k))
                d.line((x+3,t+3,R,t+3),'#2d383d',3)
                d.line((x+2,t+31,R,t+31),'#687177',2)
    yield 'so_exhibit',age(im,.37)
    im,d=canvas('#b5a38e',128,512)
    for y in range(0,512,64):
        d.line((0,y,127,y),'#675d50',2)
        d.line((0,y+2,127,y+2),'#c9b8a3')
    for y in range(326,378,7):
        for x in range(3,124,7):d.ellipse((x,y,x+2,y+2),'#786e5e')
    yield 'so_perforated',age(im,.49)

def south_metal():
    im,d=canvas('#934f47',256,256)
    for y in range(0,256,8):
        d.line((0,y,255,y),'#82463e')
        for x in range((y%16)*2,256,32):d.line((x,y,x,y+7),'#82463e')
    for x in (18,145):
        for y in (28,158):
            d.rectangle((x,y,x+65,y+54),'#454846','#873f35',4)
            d.line((x+32,y,x+32,y+54),'#93887b',3)
            d.line((x,y+20,x+65,y+20),'#403939',3)
    yield 'so_kitchen',age(im,.71).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    im,d=canvas('#bcab8f',512,256)
    for i in range(3):
        x=i*171
        for y in range(158,256,4):
            d.line((x+11,y,x+161,y),'#635d58',3)
        for a in (0,77):
            d.rectangle((x+a+15,40,x+a+78,102),'#364a4b','#92765a',4)
            d.line((x+a+48,42,x+a+48,101),'#928f81',3)
            d.line((x+a+15,65,x+a+78,65),'#8c8e7c',2)
        d.rectangle((x+4,116,x+169,129),'#6a6661')
    yield 'so_shops',age(im,.58).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    im,d=canvas('#93734f',1024,32)
    for i,c in enumerate(('#923742','#396452','#4a5a79','#a26040','#464761','#5b6244')):
        d.rectangle((i*170+2,0,i*170+167,31),c)
        d.line((i*170+3,2,i*170+166,2),'#bcb18d')
    yield 'so_fascia',age(im,.45)
    for key,c in [('so_blue_roof',(52,73,118)),('so_stack',(155,92,73))]:
        im,d=canvas(c)
        for x in range(0,256,8 if key=='so_blue_roof' else 64):
            d.line((x,0,x,255),tuple(k-30 for k in c),2)
            d.line((x+2,0,x+2,255),tuple(k+17 for k in c),2)
        for y in range(0,256,64):d.line((0,y,255,y),tuple(k-16 for k in c),2)
        yield key,age(im,.84)
    im,d=canvas('#9d6856',512,256)
    for t in range(0,256,32):d.line((0,t,511,t),'#7a4638',2)
    for x in range(0,512,128):
        for y in (19,144):
            d.rectangle((x+13,y,x+111,y+81),'#392f2c','#b58477',2)
            d.rectangle((x+18,y+7,x+107,y+73),'#394246')
            for a in (41,63,83):
                d.line((x+a,y+3,x+a,y+75),'#9d958b',3)
            d.line((x+16,y+25,x+107,y+25),'#938c84',2)
        d.line((x,0,x,255),'#774033',7)
    yield 'so_plant',age(im,.78)
    im,d=canvas('#7b7973',512,256)
    for x in range(0,512,64):
        d.rectangle((x+3,22,x+61,111),'#4d6067','#999b95',3)
        d.rectangle((x+2,136,x+62,250),'#596268','#82745e',3)
        d.line((x+32,22,x+32,112),'#909b9c',3)
        d.line((x+3,60,x+61,60),'#b7b7ae',2)
        for y in range(141,246,7):d.line((x+3,y,x+61,y),'#83877c',2)
    yield 'so_utility',age(im,.72)
    im,d=canvas('#aa8f7d',128,1024)
    for j in range(7):
        t=round(j*1024/7)
        d.rectangle((3,t+13,124,t+108),'#354350','#786456',5)
        d.rectangle((7,t+15,119,t+63),'#586164')
        d.line((6,t+41,120,t+41),'#99938b',3)
        for n in range(1,4):
            d.line((n*32,t+13,n*32,t+108),'#74665f',4)
        for x in range(6,124,7):d.line((x,t+79,x,t+114),'#938f89',2)
        d.line((2,t+79,125,t+79),'#d4cabb',4)
        d.line((1,t+114,126,t+114),'#d2b99e',6)
        d.line((1,t+137,126,t+137),'#76503f',8)
    yield 'so_bay',age(im,.7).transpose(Image.Transpose.FLIP_TOP_BOTTOM)

def conference():
    # Low-reflection blue glass and dark ceramic panels. The waist beam
    # above the courtyard is opaque. Its upper opening has a real sightline.
    rng=Random(1938)
    for name,c,w,h in [('so_blueglass',(52,73,90),64,64),('so_redwall',(113,51,46),128,64)]:
        im,d=canvas(c,512,512)
        for y in range(0,512,h):
            for x in range(0,512,w):
                k=rng.randrange(-8,8)
                d.rectangle((x,y,x+w-1,y+h-1),tuple(i+k for i in c),
                            tuple(i-18 for i in c),width=2)
                d.line((x+2,y+2,x+w-2,y+2),tuple(i+10 for i in c))
                if name=='so_blueglass':
                    d.polygon([(x+3,y+9),(x+w-4,y+4),(x+w-4,y+16),(x+3,y+27)],
                              tuple(i+k+5 for i in c))
                    if rng.random()<.09:
                        for v in range(4,rng.randrange(14,57),4):
                            d.line((x+4,y+v,x+w-4,y+v),'#525d61')
                else:
                    for col in (x+6,x+w-7):
                        d.ellipse((col-1,y+6,col+1,y+8),'#583831')
        yield name,age(im,.61)
    im=Image.new('RGBA',(128,128))
    d=ImageDraw.Draw(im)
    for x in (0,64):
        d.rectangle((x,0,x+4,127),'#554d43')
        d.line((x+4,0,x+4,127),'#b2a582')
    d.rectangle((0,85,127,88),'#474846')
    d.line((0,89,127,89),'#a89f82')
    yield 'scare_so_framed',im
    # Three continuous metal relief panels in the upper waiting area.
    im,d=canvas('#544537',768,128)
    for x in range(0,768,24):
        d.line((x,0,x,127),'#443932')
    for k in range(6):
        y=16+k*18
        w=118+12*k
        d.line((0,y,w,y,w+57,64,233+k*7,64),'#b18e63',2)
        d.line((768,y,768-w,y,712-w,64,524-k*7,64),'#9b805c',2)
    for layer in range(4):
        d.line([(u,63+(33-layer*6)*sin((u-255)*.076)*sin((u-192)*.008))
                for u in range(192,577)],'#e0b782' if not layer else '#977c5b',2)
    for i in range(3):
        yield f'so_relief{i}',age(im.crop((i*256,0,i*256+256,128)),.58)

def laboratory_facades():
    """Different window rhythms of the two neighbouring 11-storey blocks."""
    rng=Random(3326)
    for key,cols,levels,w,h,bg in [
        ('so_labs_end',4,11,512,2048,'#ccc7bf'),
        ('so_labs_screen',10,8,1024,1024,'#bfbab4'),
        ('so_labs_rib',7,11,1024,2048,'#bcb9b2'),
        ('so_network_tall',8,9,1024,2048,'#ad9078'),
        ('so_maths',2,3,512,512,'#c7aa86'),
        ('so_engineering',7,3,1024,512,'#887361')]:
        im,d=canvas(bg,w,h)
        for v in range(0,h,36):
            d.line((0,v,w,v),'#8f8379')
        for u in range(0,w,64):
            d.line((u,0,u,h),'#a59788')
        for i in range(cols):
            a,b=round(w*i/cols),round(w*(i+1)/cols)
            gap=9
            if key=='so_network_tall':
                gap=(27 if i%4 in (0,3) else 13)
                d.rectangle((a+gap-4,0,b-gap+4,h),'#625a4d')
            elif key=='so_labs_rib':
                d.rectangle((a+8,1,b-7,h-1),'#aaa9a5')
                for x in range(a+13,b-10,6):d.line((x,0,x,h),'#858586',2)
            elif key=='so_labs_screen':
                gap=12
                d.rectangle((a+11,0,b-10,h),'#2e3d47')
            elif key=='so_maths':
                gap=81 if i==0 else 88
            elif key=='so_engineering':
                gap=24
            if key=='so_labs_end':
                gap=7 if i in (1,2) else 22
            l,r=a+gap,b-gap
            for j in range(levels):
                y,z=round(h*j/levels),round(h*(j+1)/levels)
                if key=='so_labs_rib':
                    d.line((a+2,y,b-4,y),'#d4d2cc',6)
                    continue
                if key in ('so_network_tall','so_labs_screen'):
                    t,B=y+3,z-5
                elif key=='so_maths':
                    t,B=y+43,z-33
                else:t,B=y+24,z-27
                k=rng.randint(-8,7)
                g=(46+k,65+k,77+k) if key.startswith('so_labs') else (47+k,62+k,65+k)
                d.rectangle((l,t,r,B),g,'#313332',4)
                if rng.random()<.32:
                    v=rng.randint(21,58)
                    d.rectangle((l+5,t+4,r-5,t+v),rng.choice(('#75706a','#4e5c60','#857559')))
                    d.line((l+5,t+v,r-5,t+v),'#807965',2)
                d.line((l,t+25,r,t+25),'#2d3335',4)
                if key not in ('so_maths','so_labs_screen'):
                    mid=(r+l)//2
                    d.line((mid,t,mid,B),'#252a29',6)
                    d.line((mid+3,t,mid+3,B),'#a3a39c',2)
                d.line((l-2,B+1,r+2,B+1),'#c4b8a7',4)
        yield key,age(im,.56)
