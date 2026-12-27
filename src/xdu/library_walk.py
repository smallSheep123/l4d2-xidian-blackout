"""First-floor library exhibition, chapter 8.

References for timber strips, sinuous suspended fascia and book tables:
https://news.xidian.edu.cn/info/2106/312446.htm (photos 2, 3 and 4).
The receiver is an original scene prop referring to the school's history,
not a scan of an exhibit. Exact placement and panel contents are fictional.
"""
from math import cos,sin,pi,tau
from random import Random
from .fixtures import rod
from source import HIDE


def paints():
    from furniture import Face
    from materials import label
    # The four brush skins are also used on the separate book blocks.
    rg=Random(57784)
    for i,color in enumerate(('#743733','#65624f','#424b45','#404958')):
        f=Face(198,286,color)
        f.line((13,2,13,284),(20,19,13,87),3)
        f.line((17,2,17,284),(211,204,177,69),2)
        f.line((40,53,170,53),(191,177,137,150),2)
        label(f.d,(104,91),('电波','电讯','通信','无线电')[i],134,43,'#c3b79d')
        f.line((39,128,172,128),(177,175,141,160),2)
        for n in range(5):
            f.d.arc((38+n*8,153+n*8,171-n*8,288-n*8),211,329,'#ab9873',2)
        f.box((159,246,197,275),'#cdc3a9')
        for j in range(162,195,4):
            f.line((j,250,j,270),'#494641',rg.randrange(1,4))
        yield 'cw_cover'+str(i),f.result((128,128),7)
    f=Face(864,210,'#702f2a')
    for j in range(4):
        points=[(x,147+j*14+int(17*sin(x*.013+j*.6)+6*sin(x*.037))) for x in range(0,870,5)]
        f.line(points,(175,110,72,71),5)
    f.line((0,24,864,24),(181,144,105,137),3)
    f.label(432,98,'校 史 专 题 书 展',68,'#d8c4a5','print')
    for x,y in ((47,23),(694,13),(789,159),(217,32)):
        f.line((x,y,x-9,y+49),(64,36,34,152),4)
        f.line((x+2,y,x-7,y+49),(211,181,141,77),2)
    yield 'cw_books',f.result((512,128),5)
    f=Face(892,234,'#c7c1ae')
    f.box((0,0,221,233),'#77342f')
    f.line((247,31,853,31),'#9b6b50',4)
    f.label(110,96,'半部电台',42,'#e0caaf','print')
    f.label(104,157,'收 报 机',27,'#cdb592','print')
    # A schematic of a crystal radio and headphones. No historic photo.
    brown='#463b33'
    for x in (319,480,670):
        f.line((x,77,x,191),brown,2)
        f.oval((x-5,186,x+5,196),brown)
        f.oval((x-5,72,x+5,82),brown)
    f.line((275,50,319,77,363,50),brown,3)
    f.line((319,77,712,77),brown,2)
    f.line((284,191,742,191),brown,2)
    for x in range(369,433,16):f.d.arc((x,65,x+17,89),179,359,brown,2)
    for x in range(519,627,5):f.line((x,108,x,139),brown,2)
    f.line((480,111,520,111,520,137,625,137,625,111,670,111),brown,3)
    f.d.arc((730,63,841,184),155,386,brown,7)
    for x in (740,824):
        f.panel((x-8,131,x+9,173),'#574838',3)
    yield 'cw_panel',f.result((512,128),5)
    f=Face(470,177,'#343834')
    f.panel((4,4,464,172),'#50564e',6)
    f.panel((22,18,320,120),'#1f211f',4,True)
    for x in range(30,311,9):
        f.line((x,32,x,108),'#555947',4)
        f.line((x,37,x,104),'#232921',1)
    for x in range(29,316,29):f.line((x,27,x,45),'#867e67',2)
    f.panel((329,20,444,106),'#baae8b',5,True)
    for a in range(-63,65,12):
        q=a*pi/180
        f.line([(386+34*sin(q),91-45*cos(q)),(386+42*sin(q),91-55*cos(q))],brown,2)
    f.line((386,90,357,49),'#661a15',3)
    for x in (27,230,347):f.box((x,137,x+47,146),'#2a2b27')
    yield 'cw_tuner',f.result((256,128),5)
    f=Face(512,172,'#62342c')
    for i in range(450):
        x,y=rg.randint(0,510),rg.randint(0,164)
        f.line((x,y,x+rg.randrange(1,13),y+1),(120,77,44,82),2)
    f.line((0,3,512,3),'#86614a',4)
    f.line((0,163,512,163),'#9a6c4e',2)
    yield 'cw_band',f.result((256,128),7)
    f=Face(550,146,'#292c29')
    for x in range(0,550,25):
        f.panel((x,0,x+18,145),'#8c7157',3)
        for i in range(8):
            a=rg.randint(x+2,x+16)
            f.line((a,rg.randrange(80),a,rg.randrange(90,146)),(61,42,21,40),1)
    yield 'cw_slats',f.result((512,128),6)


def install(s):
    if s.chapter!=8 or hasattr(s,'culture_walk'):return
    old=s.group,s.tier
    s.group,s.tier='lib_gallery',0
    try:
        _build(s)
        s.culture_walk=((-2616,2288,6),(-1984,2288,6),(-536,2288,6))
    finally:s.group,s.tier=old

def _build(s):
    def trim(x,y,z,X,Y,Z,key,face=None,skin=None,solid=False):
        o=s.box(x,y,z,X,Y,Z,key,sides={face:skin} if face!=None else None,
                mode='fit' if face!=None else 'tile',structural=solid)
        o.full=True
        if not solid:o.visual_only=True
    # Outer west door, both reading-room openings, the crossing and the
    # full headroom of the lintels are left clear. The backs of the panels
    # clear the oak datum rails and their fixings in the existing corridor.
    for x,r,north,poster in ((-2648,-2308,False,'cw_books'),(-2130,-1790,True,'cw_panel')):
        b,t,face=(2375,2380,2) if north else (2196,2201,3)
        trim(x,b,36,r,t,116,'wr_oak',face,poster)
        for j in (x+12,r-17):trim(j,2380 if north else 2192,41,j+5,2384 if north else 2196,112,'iron')
        trim(x-4,b-1,115,r+4,t+1,118,'silver')
        trim(x-4,b-1,33,r+4,t+1,36,'iron')
        for j in (x-4,r):trim(j,b-1,36,j+4,t+1,115,'silver')
    # Timber baffle runs below the slab. Each end has exposed ribs. Leave
    # the previous west fluorescent fixture between the two runs.
    for b,t in ((2205,2271),(2304,2370)):
        for x in (-2594,-2374,-2154,-1934):
            trim(x,b,133,x+220,t,138,'wr_oak',4,'cw_slats')
        for side in (-1,1):
            for i in range(5):
                x=(-2597-9*i if side<0 else -1708+9*i)
                trim(x,b,132,x+3,t,138,'wr_oak')
    # Curved, suspended header. The lower edge has its own backing and
    # return, and is high enough for all standing survivors.
    rows=[]
    for j in range(25):
        x=-2460+j*29
        y=round(2288+41*sin(j*tau/20))
        lo=107+round(4*cos(j*tau/24))
        hi=129
        if j%5==1:
            rod(s,(x,y,hi),(x,y,138),1.25,'iron',4)
        rows.append(((x,y-4,hi),(x,y+4,hi),(x,y+4,lo),(x,y-4,lo)))
    for a,b in zip(rows,rows[1:]):
        for i in range(4):
            k=(i+1)%4
            s.facet((a[i],b[i],b[k],a[k]),'cw_band' if i%2 else 'wr_oak')
    for q in (rows[0],rows[-1][::-1]):s.facet(q,'wr_oak')
    # Book island on the south wall. A low plinth catches feet. Raised
    # volumes, exposed fore edges and damaged corners all sit on the cloth.
    for x,r,b,t in ((-2628,-2344,2202,2237),(-2046,-1868,2337,2374)):
        trim(x+5,b+3,6,r-5,t-3,11,'iron')
        trim(x,b,11,r,t,37,'wr_oak' if t>2300 else 'cw_band')
        trim(x-1,b-1,37,r+1,t+1,40,'wr_oak' if t>2300 else 'cw_band')
        s.box(x-1,b-1,6,r+1,t+1,40,HIDE,structural=True)
    r=Random(636)
    for i in range(11):
        count=(3,1,2,1,0,2,3,0,1,2,1)[i]
        for j in range(count):
            x=-2615+i*24+r.randrange(-1,3)
            y=r.randint(2206,2213)
            z=40+j*3
            trim(x,y,z,x+16,y+21,z+3,'paper',5,'cw_cover'+str((i+j)%4))
            trim(x-1,y,z,x,y+21,z+3,'cw_band' if i%2 else 'wc_smoke')
    # Original tabletop receiver, not a playable weapon or a use button.
    # The movement hull of the receiver is smaller than the plinth.
    x=-1963
    for a in (x-24,x+20):
        trim(a,2344,40,a+5,2364,43,'black')
    trim(x-30,2345,43,x+30,2366,67,'wc_metal',2,'cw_tuner')
    s.box(x-30,2345,40,x+30,2366,67,HIDE,structural=True)
    for a in (x-31,x+30):trim(a,2344,42,a+1,2367,68,'wr_oak')
    for a,d in ((x-24,2.9),(x+6,2.3),(x+20,3.4)):
        rod(s,(a,2345,48),(a,2341,48),d,'iron',8)
        disc=tuple((a+d*cos(i*tau/8),2341,48+d*sin(i*tau/8)) for i in range(8))
        s.facet(disc[::-1],'wc_smoke')
        trim(a-1,2340,48,a,2341,50,'paper')
    for a in (x-14,x+12):trim(a,2350,67,a+3,2356,73,'iron')
    trim(x-14,2350,73,x+15,2356,75,'wc_smoke')
    rod(s,(x+23,2363,67),(x+37,2364,96),.9,'wc_return',6)
    # A short frayed lead and a pair of unplugged headphones.
    line=[(-1993,2362,57),(-2001,2366,48),(-2010,2360,41),(-2024,2367,41),
          (-2035,2361,41),(-2031,2348,41),(-2016,2349,41)]
    for a,b in zip(line,line[1:]):rod(s,a,b,1.,'black',5)
    for a in (-2015,-1999):
        trim(a-3,2345,40,a+3,2353,47,'wc_smoke')
    for a,b in zip(((-2015,2350,44),(-2012,2362,45),(-2003,2362,45)),
                   ((-2012,2362,45),(-2003,2362,45),(-1999,2350,44))):rod(s,a,b,1.2,'iron',4)
    # Dim warm display lighting on the exhibits, no glows on the floor.
    for cx,y in ((-2578,2232),(-2388,2232),(-1960,2343)):
        trim(cx-16,y-4,128,cx+16,y+4,133,'iron',4,'silver')
        s.pools.append((cx,y,116,(64,58,47),138))

