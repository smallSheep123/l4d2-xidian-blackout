"""Architectural profiles seen from the campus paths.

The university's building photographs (docs/复核教学区.md) distinguish A/C/F's
paired recessed openings, B's concrete studios, the metal veil at D, E's
brick piers, the strip library windows and Xinyuan's turned glass corner.
Use the dimensions of the *remaining* wall, not the nominal storey count
before a passage was cut. Colours, interior blinds and damage are inferred.
No photography or engine-owned bitmap is part of these materials.
"""
from collections import Counter
from functools import lru_cache
from math import ceil
import random
import numpy as np
from PIL import Image, ImageDraw

from source import HIDE

# Jobs keyed by the actual architectural bay, not the map index. Facing
# walls in adjacent chapters resolve to the same frame, even around cuts.
_requests=set()
CAMPUSES={'a':'apricot','b':'studio','c':'sand','d':'foil','e':'russet',
          'f':'fins','g':'pillars','lib':'stacks','admin':'chancery',
          'xy1':'works','xy2':'faculty','eng_train':'works'}
COLOUR={'apricot':(180,145,104),'sand':(184,151,116),'fins':(178,159,128),
        'pillars':(161,137,110),'chancery':(177,151,115),'stackend':(136,137,130),
        'gallery':(166,148,124),'history':(164,137,101),'alumni':(181,154,116),
        'russet':(154,113,89),'studio':(170,170,162),'stacks':(173,163,142),
        'works':(146,108,88),'faculty':(153,118,100),'foil':(142,151,151),
        'clinic':(177,174,157),'feed':(166,155,132),'glazed':(91,107,112),
        'kiosk':(126,116,103),'market':(119,124,116),'awning':(145,146,140),
        'wave':(68,104,115),'trophy':(89,99,103),'track':(103,109,108)}
BRICKS={'apricot','sand','russet','fins','works','faculty'}
LODGE={'dx':'ding','zy':'bamboo','ht':'haitang'}
INNER={'lib':'read','admin':'gallery','b':'studio','g':'mineral','hospital':'ward',
       'xy1':'slate','xy2':'slate','dc':'parcel','zc':'shops','dxc':'mess',
       'hc':'mess','zcant':'mess','e':'lab','f':'lab','lv_23':'loft',
       'dx':'dorm','zy':'dorm','ht':'home'}
GLASS={'history','alumni','gallery','chancery','pillars','glazed','wave','trophy','track'}


def address(g):
    if g in LODGE:return LODGE[g]
    if not g.startswith('lv_') or not g[3:].isdigit():return None
    n=int(g[3:])
    if n==23:return 'tower'
    if n in (1,2,3,4):return 'bamboo'
    if n in range(11,16):return 'ding'
    return 'haitang'


def _rgb(x):
    return Image.fromarray(np.uint8(np.clip(x,0,255)))


def _c(rgb,d):
    return tuple(max(0,min(255,int(v+d))) for v in rgb)


def _noise(rng,w,h,n,m):
    return np.asarray(Image.fromarray(rng.standard_normal((m,n),dtype='float32'))
                      .resize((w,h),Image.Resampling.BICUBIC))


def patina(im,n,bay=True):
    w,h=im.size
    rng=np.random.default_rng(n)
    fine=_noise(rng,w,h,w//6,h//6)*3.2+_noise(rng,w,h,w//44,h//25)*3.9
    fine+=rng.standard_normal((h,w),dtype='float32')*4.8
    seep=_noise(rng,w,h,w//4,max(4,h//104))
    fine-=np.maximum(0,seep-.37)**1.5*4.6
    base=np.asarray(im,dtype='float32')
    if bay:
        # Reflections run continuously across neighbouring panes. A few
        # rooms glow from within. The dark verticals are part of a reflected
        # skyline rather than a second copy of the building across the lane.
        glass=(base[:,:,2]>base[:,:,0]+7)&(base[:,:,0]<103)
        y,x=np.ogrid[:h,:w]
        hedge=_noise(rng,w,1,max(w//29,3),1)[0]*.07+_noise(rng,w,1,max(w//6,7),1)[0]*.025
        edge=(y/h-.68-hedge[None,:]+np.sin(x/w*5)*.06)*7
        fine+=glass*(3.5*np.sin(x*.018)+np.clip(6-edge*17,-17,8)
                     +seep*2+np.sin(x*.087-y*.005)*2.2)
        base[glass]*=(.91,1.0,1.055)
    return _rgb(base+fine[:,:,None])


def _window(d,R,l,t,r,b,style,slats=False):
    W=r-l;H=b-t
    if W<12 or H<12:return
    cold=style in GLASS or style in ('studio','stacks','clinic','works')
    warm=R.random()<(.034 if style in GLASS else .062)
    val=R.randrange(-8,9)
    glass=_c((148,118,77) if warm else ((39,59,72) if cold else (41,53,61)),val)
    frame=(36,41,40) if style not in GLASS else (39,48,51)
    d.rectangle((l,t,r,b),glass)
    d.rectangle((l,t,r,t+max(3,H//8)),_c(glass,-13))
    # Interior depth. Broken-up blinds with a sill, no decorative lit squares.
    if not cold or R.random()<.26:
        size=min(W-4,round(W*R.uniform(.15,.83)))
        a=l if R.getrandbits(1) else r-size
        base=R.choice([(62,72,76),(90,91,86),(84,80,66),(68,80,81),(36,47,54)])
        if warm:base=(101,80,57)
        for x in range(a,a+size,3):
            d.line((x,t+4,x,b-3),_c(base,R.randint(-14,11)),3)
    if H>=30 and W>32:
        y=t+int(H*R.uniform(.25,.37))
        if R.random()<.23:
            for k in range(y+3,R.randrange(y+4,max(y+5,b-2)),4):
                d.line((l+3,k,r-3,k),_c(glass,25),2)
        elif warm or R.random()<.13:
            u=R.randrange(l+6,r-16)
            d.line((u,t+8,min(r-5,u+W//3),t+8),_c(glass,47),2)
        d.line((l,y,r,y),frame,3)
        d.line((l,y+2,r,y+2),_c(frame,45))
    d.rectangle((l,t,r,b),outline=frame,width=3)
    d.line((l+2,b-2,r-2,b-2),(97,101,95))
    cols=max(1,round(W/(31 if style in GLASS else 43)))
    for i in range(1,cols):
        x=l+round(W*i/cols)
        d.line((x,t,x,b),frame,3)
        d.line((x+2,t,x+2,b),_c(frame,38))
    if slats:
        w=max(5,round(W*.30))
        for u in (l,r-w):
            d.rectangle((u,t,u+w,b),_c(frame,11))
            for y in range(t+3,b,5):
                d.line((u,y,u+w,y-2),(100,90,72),2)
                d.line((u,y+1,u+w,y-1),(41,43,39))
    # Light caught on the outer return, soot on the upper one.
    d.line((l,t-1,r,t-1),(33,38,38),3)
    d.line((l-2,t,l-2,b),(67,65,57),3)
    d.line((r+1,t,r+1,b),_c((143,139,124),val),2)
    d.rectangle((l-4,b+1,r+3,b+4),(143,143,132))
    d.line((l-3,b+5,r+3,b+5),(70,67,59),2)


def _field(style,rows,cols,seed):
    w=1024 if cols>=5 or rows>4 and cols>2 else 512
    h=1024 if rows>=4 else (512 if rows>=2 else 256)
    R=random.Random(96000+seed+sum(ord(q) for q in style)*41+17*cols+rows)
    stone=COLOUR[style]
    im=Image.new('RGB',(w,h),stone)
    d=ImageDraw.Draw(im)
    tw,th=(18,6) if style in BRICKS else (82,42)
    if style in ('alumni','history','pillars','chancery'):tw,th=34,14
    for y in range(0,h,th):
        for x in range(-tw//2 if style in BRICKS and y//th%2 else 0,w,tw):
            tone=_c(stone,R.uniform(-6,5))
            d.rectangle((x,y,x+tw-1,y+th-1),tone)
            d.line((x,y,x+tw-1,y),_c(stone,-12))
            d.line((x,y,x,y+th-1),_c(stone,-10))
    for j in range(rows):
        top=round(h*j/rows);end=round(h*(j+1)/rows);H=end-top
        if style=='foil':
            # The silver screen of the lecture halls floats above the lobby.
            for y in range(top,end,6):
                d.line((0,y,w,y),_c(stone,-26))
                d.line((0,y+1,w,y+1),_c(stone,13))
            for i in range(0,w,round(w/cols)):
                d.line((i,top,i,end),_c(stone,-58),3)
            d.line((0,top,w,top),_c(stone,-63),6)
            continue
        for i in range(cols):
            a=round(w*i/cols);u=round(w*(i+1)/cols);W=u-a
            if style in GLASS:
                l=a+3;r=u-3;t=top+6;b=end-9
                if style=='gallery':t+=int(.08*H);b-=int(.12*H)
                if style=='wave':t+=int(.14*H);b-=int(.1*H)
                _window(d,R,l,t,r,b,style)
                if style in ('history','alumni','pillars','chancery'):
                    # Offset masonry piers, with the same module as the 3-D fins.
                    stagger=((i+j+(style=='alumni'))%3==0)
                    sw=max(6,int(W*(.25 if stagger else .088)))
                    d.rectangle((a,top,a+sw,end),stone)
                    for y in range(top,end,15):
                        d.line((a,y,a+sw,y),_c(stone,-21))
                    d.rectangle((a+sw,top,a+sw+5,end),_c(stone,-58))
                elif style in ('trophy','track','wave','gallery'):
                    z=top+round(.64*H)
                    d.rectangle((a,z,u,z+11),_c(stone,-34))
                    d.line((a,z,u,z),_c(stone,32),2)
                    if style=='track':
                        for y in range(z+11,end-4,5):
                            d.line((a+3,y,u-3,y),_c(stone,4))
                continue
            if style in ('stacks','clinic','feed','kiosk','awning','market'):
                l=a+2;r=u-3
                if style=='stacks':t=top+round(H*.245);b=end-round(H*.343)
                elif style=='clinic':t=top+round(H*.12);b=end-round(H*.30)
                else:t=top+round(H*.13);b=end-round(H*.17)
                _window(d,R,l,t,r,b,style)
                if style=='kiosk':
                    for y in range(b+6,end-5,8):d.line((l,y,r,y),(72,79,76),2)
                elif style=='feed':
                    d.line((l,top+8,l,end-8),(211,209,195),7)
                elif style=='market':
                    d.rectangle((a+4,b+6,u-3,end-1),(63,79,74))
                elif style=='awning':
                    d.rectangle((a+4,top,u-1,t-4),(99,77,67) if i%3 else (94,100,93))
                d.line((a,b+6,u,b+6),_c(stone,-45),3)
                continue
            if style=='studio':
                # White cantilevered teaching windows above the arcade.
                l=a+int(W*.062);r=u-int(W*.062)
                t=top+round(H*.19);b=end-round(H*.16)
                _window(d,R,l,t,r,b,style)
                for x in range(l+6,r-4,max(10,round(W/7))):
                    d.line((x,t,x,b),(30,40,41),3)
                for y in (t+10,t+(b-t)*.49,b-14):
                    d.line((l,y,r,y),(28,39,39),3)
                d.line((l,b+7,r,b+7),_c(stone,-37),5)
                continue
            if style in ('works','faculty'):
                if (i in (1,3) if style=='works' else i==cols//2):
                    _window(d,R,a+int(W*.105),top+9,u-int(W*.105),end-14,'glazed')
                else:
                    _window(d,R,a+int(W*.14),top+round(.17*H),u-int(W*.14),end-round(.29*H),style)
                    d.line((a,top,a,end),_c(stone,14),5)
                continue
            # Paired windows recessed into the outer classroom piers.
            margin=round(W*(.13 if style=='russet' else .14))
            t=top+round(.155*H);b=end-round(H*(.26 if style=='fins' else .22))
            z=(a+u)//2
            for l,r in ((a+margin,z-6),(z+6,u-margin)):
                if r-l<17:continue
                d.rectangle((l-5,t-6,r+5,b+6),_c(stone,-59))
                _window(d,R,l,t,r,b,style,True)
                for k in range(6):
                    x=R.choice([l,r])+R.randrange(-4,4)
                    d.line((x,b+7,x,b+R.randrange(8,24)),_c(stone,-R.randint(6,31)))
            if style=='russet':
                d.line((a,top,a,end),_c(stone,-45),4)
                d.line((a+3,top,a+3,end),_c(stone,13),2)
        d.line((0,end-2,w,end-2),_c(stone,-39),3)
    return patina(im,6921+seed+rows+cols)

def _field_key(style,n,k,seed):
    return f'ea_{style}_{n}_{k}_{seed}'


def _bay(style,w,h,*,n=None,c=None,v=0):
    """Put complete floor divisions between the lintel and the parapet."""
    n=n or max(1,min(9,round(h/155)))
    if c is None:
        step={'apricot':242,'sand':242,'russet':253,'fins':238,'studio':350,
              'stacks':216,'works':186,'faculty':191,'clinic':180,'history':94,
              'alumni':92,'pillars':158,'chancery':161,'glazed':131}.get(style,183)
        c=max(1,min(10,round(w/step)))
        if c>6 and style in ('history','alumni'):c=min(18,c)
    return _field_key(style,n,c,v)


def _district(g,n,mount):
    # Recesses coincide with the existing 3-D rails in frontages.py.
    from .living_art import field
    block,style=g.split('-')
    seed={'bamboo':3,'ding':7,'haitang':12,'tower':19}[block]+mount*2
    im=field(style,n,seed=seed)
    im=im.resize((512,512 if n>1 else 256), Image.Resampling.LANCZOS)
    a=np.asarray(im,dtype='float32')
    H,W=a.shape[:2]
    y,x=np.ogrid[:H,:W]
    row=(y*n/H)%1
    u=(x*4/W)%1
    brick=(a[:,:,0]>a[:,:,2]*1.32)&(a[:,:,0]>87)&(a[:,:,0]<201)
    a[brick]+=dict(bamboo=(5,13,13),ding=(5,1,-5),haitang=(2,3,7),tower=(7,15,16))[block]
    lip=np.exp(-row*15)
    drip=np.exp(-abs(row-.965)*53)
    shade=1-lip*.31-drip*.14
    if style=='tower':
        shade=shade-.18*np.exp(-u*18)
        a[(row[:,0]>.922)&(row[:,0]<.98)]+=np.asarray([17,16,11])
    elif style=='old' and block=='ding':
        a[row[:,0]>.87]*=(.91,.87,.84)
    elif block=='haitang':
        a[row[:,0]>.88]*=(.96,.99,1.02)
    return patina(_rgb(a*shade[:,:,None]),n*407+seed)


def _surface(mode):
    """Local materials for blind returns, not false doors or empty windows."""
    tones={'limestone':(162,143,112),'faculty':(157,128,105),'terracotta':(149,108,88),
           'chalk':(174,172,160),'care':(162,167,160),'ding':(130,85,67),
           'bamboo':(143,110,91),'haitang':(127,94,79),'tower':(151,138,122),
           'foyer':(131,127,112),'porcelain':(145,150,143),'gooseneck':(88,86,78),
           'zincrim':(121,125,123),'umber':(112,83,66),'greyblue':(104,120,125)}
    col=tones[mode]
    rng=np.random.default_rng(8031+sum(map(ord,mode)))
    w=512
    y,x=np.indices((w,w),dtype='float32')
    if mode in ('chalk','care','foyer','porcelain','limestone','zincrim','greyblue'):
        dx,dy=(128,64) if mode in ('chalk','care','limestone') else (64,64)
        if mode in ('zincrim','greyblue'):dx,dy=128,256
        sx=x
    else:
        dx,dy=(32,8) if mode in ('terracotta','umber','faculty') else (16,8)
        sx=x+(y//dy%2)*dx/2
    lum=rng.normal(0,3.8,(512//dy,512//dx))[(y//dy).astype(int),(sx//dx).astype(int)%(512//dx)]
    lum[(sx%dx==0)|(y%dy==0)]-=16
    lum[y%dy==(dy-1)]+=8
    if mode in ('zincrim','greyblue'):
        lum+=(y%dy)/dy*9
        lum[((sx%dx-6)**2+(y%dy-8)**2)<5]-=51
    return patina(_rgb(col+lum[:,:,None]),204+sum(map(ord,mode)),False)


def _inside(kind,floor):
    # Lower courses follow the actual local storey, also on the upper
    # return of the double stair. Do not wrap the kick plate in mid-air.
    spec={
     'read':((175,169,150),(121,99,72),46,'oak'),
     'gallery':((167,161,145),(127,119,106),41,'stone'),
     'studio':((179,181,175),(113,128,133),55,'enamel'),
     'mineral':((178,173,161),(138,134,115),37,'buff'),
     'ward':((177,182,175),(126,153,148),67,'rail'),
     'slate':((170,165,152),(100,114,116),32,'stone'),
     'parcel':((155,148,132),(121,110,94),59,'slats'),
     'shops':((169,165,150),(134,129,115),47,'tile'),
     'mess':((182,179,162),(151,148,129),70,'tile'),
     'lab':((181,175,157),(131,120,97),46,'buff'),
     'loft':((189,185,175),(151,152,143),21,'tile'),
     'dorm':((170,168,148),(109,120,105),59,'enamel'),
     'home':((179,176,159),(146,147,137),23,'plain')}
    paper,lower,step,finish=spec[kind]
    w=512
    rng=np.random.default_rng(56111+sum(map(ord,finish)))
    y,x=np.indices((w,w),dtype='float32')
    z=(w-.5-y)*.5
    v=_noise(rng,w,w,11,12)*5+_noise(rng,w,w,92,59)*3.4+_noise(rng,w,w,4,32)*2.1
    streaks=_noise(rng,w,w,92,4)
    v+=streaks*2.45
    base=np.where((z<step)[:,:,None],lower,paper).astype('float32')
    if finish in ('tile','stone','rail'):
        width=56 if finish=='stone' else 32
        height=32 if finish=='stone' else 24
        tiles=(z<step)&((x%width<1.5)|((step-z)*2%height<1.5))
        base[tiles]-=22
        v[tiles]=v[tiles]*.7
    if finish in ('slats','oak'):
        grain=_noise(rng,w,w,345,4)
        v+=np.where(z<step,grain*6,0)
        base[(z<step)&(x%64<3)]-=31
        base[(z<step)&(x%64==3)]+=14
        base[(z<=step)&(z>step-6)]*=.84
    if finish=='rail':
        base[(z>34)&(z<40)]=(61,91,96)
        base[(z>38.5)&(z<39.5)]+=25
        base[(z>32)&(z<34)]*=.71
    if finish!='plain':
        base[np.abs(z-step)<1.4]*=.62
        base[(z>step)&(z<step+.7)]+=19
    if finish in ('enamel','buff','plain'):
        damage=_noise(rng,w,w,24,52)*.5+_noise(rng,w,w,148,129)*.26
        chips=(damage+np.exp(-np.abs(z-step)/5)*.35+np.exp(-z/25)*.41)>1.24
        base[chips]=(126,114,90)
        v+=np.roll(chips,1,axis=0)*9
    base[z<7.5]=[74,71,64] if finish in ('stone','oak') else [74,78,75]
    base[(z<7.5)&(x%108<1)]-=26
    base[(z>7)&(z<8)]+=26
    v-=np.exp(-np.maximum(z-7,0)/11)*(18+streaks*6)
    v-=np.maximum(.0,_noise(rng,w,w,41,12)-.43)*np.exp(-(z-38)**2/940)*15
    # Scuffs from stacked chairs, trolleys and shoes stop at the door edge.
    im=_rgb(base+v[:,:,None]+rng.standard_normal((w,w,1))*2.7)
    d=ImageDraw.Draw(im,'RGBA')
    for _ in range(42):
        u=int(rng.integers(7,w-56));v0=int(rng.integers(392,498))
        d.line((u,v0,u+int(rng.integers(2,35)),v0+int(rng.integers(-3,5))),
               (46,49,39,int(rng.integers(13,65))),int(rng.choice((1,1,1,2))))
    im=Image.fromarray(np.roll(np.asarray(im),(-floor*2,((floor+7)//156)*55),axis=(0,1)))
    return im.resize((256,256),Image.Resampling.LANCZOS) if floor not in (6,934) else im


def size(name):
    family,style,*args=name.split('_')
    if family=='ea':
        rows,cols=map(int,args[:2])
        return (1024 if cols>=5 or rows>4 and cols>2 else 512,
                1024 if rows>=4 else (512 if rows>=2 else 256))
    if family=='er':return (512,512 if int(args[0])>1 else 256)
    if family=='em':return 512,512
    if family=='ei':return (512,512) if int(args[0]) in (6,934) else (256,256)
    raise KeyError(name)


def render(name):
    family,style,*args=name.split('_')
    if family=='ea':return _field(style,*map(int,args))
    if family=='er':return _district(style,*map(int,args))
    if family=='em':return _surface(style)
    if family=='ei':return _inside(style,int(args[0]))
    raise KeyError(name)


def paints():
    for name in sorted(_requests):yield name,render(name)


def required(s):
    for o in s.boxes:
        for m in o.mats:
            if m.startswith(('xdu/ea_','xdu/em_','xdu/er_','xdu/ei_')):
                _requests.add(m[4:])


_MASONRY={'a':'limestone','b':'chalk','c':'faculty','d':'zincrim','e':'terracotta',
           'f':'limestone','g':'faculty','lib':'limestone','admin':'limestone',
           'xy1':'umber','xy2':'terracotta','eng_train':'umber'}
_HALLS={'sport':'trophy','mus':'track','swim':'wave','hall':'glazed'}
_FOOD={'hospital':'clinic','hc':'awning','zcant':'feed','dxc':'market','dc':'kiosk','zc':'market'}


def _wall(g,old,w,h,phase,side):
    if old=='ed_archive':return _bay('stacks',w,h,n=4,c=4,v=phase)
    if old=='ed_archive_upper':return _bay('stacks',w,h,n=max(3,round(h/177)))
    if old=='ed_annex_upper':return _bay('gallery',w,h,n=2,c=6,v=int(g=='g'))
    if old=='ed_office_upper':
        if side==1 and w>1300 and h>800:
            return _bay('history' if g=='g' else 'alumni',w,h,n=6,c=round(w/94))
        if w<225 and h<193:return _bay('chancery',w,h,n=1,c=2)
        if h<220:return _bay('glazed',w,h,n=1,c=max(1,round(w/196)))
        return _bay('pillars' if g=='g' else 'chancery',w,h,c=max(2,round(w/162)))
    if old=='ed_xy':return _bay(CAMPUSES[g],w,h,n=5,c=5)
    if old=='ed_sand_upper':return _bay('sand' if g=='c' else 'studio',w,h,n=4)
    if old=='ed_labs_upper' or old=='ed_labs':
        return _bay('fins' if g=='f' else 'russet',w,h)
    if old=='ed_studio_upper' and w>=430:
        return _bay('studio',w,h,n=3 if h<566 else 4)
    if old in ('ed_ochre_upper','ed_research_upper','ed_xy_upper'):
        return _bay(CAMPUSES[g],w,h)
    if old=='ed_workshop_upper' and h<300:return _bay('glazed',w,h,n=2)
    if old in ('ed_cold','ed_day','ed_front') and w<330:
        # A single side-light must not contain all four windows of the hall.
        return _bay('glazed' if old!='ed_day' else 'gallery',w,h,n=1,c=max(1,round(w/137)))
    if old=='refectory_strip' and g in _FOOD:
        return _bay(_FOOD[g],w,h,c=max(1,round(w/166)))
    district=address(g)
    if not district or not old.startswith(('lv_grad','lv_tower','lv_old')):return
    name=old.rstrip('b')
    if not name[-1].isdigit():return
    if w<250 or h<113:
        return _bay('glazed',w,h,c=1 if w<150 else 2)
    n=max(1,min(int(name[-1]),round(h/156)))
    style=name[3:-1]
    return f'er_{district}-{style}_{n}_{phase if n>=3 else 0}'


def _tile(g,old,w,h,side):
    if old.startswith('wc_lime') and old[7:].isdigit() and g in INNER:
        return 'ei_'+INNER[g]+'_'+old[7:]
    if old=='lv_clay' and address(g):return 'em_'+address(g)
    if old=='brick' and g in _MASONRY and (w>=24 or h>=110):
        return 'em_'+_MASONRY[g]
    if old=='stone' and g in ('b','xy2','hospital') and w>90 and h>64:
        return 'em_'+('care' if g=='hospital' else 'chalk')
    if old=='so_pier' and h>=136 and g in ('swim','sport','hall','mus'):
        return 'em_'+{'swim':'care','sport':'zincrim','hall':'foyer','mus':'greyblue'}[g]


def install(s):
    if hasattr(s,'elevations'):return
    changes=Counter()
    X,Y=getattr(s,'campus_origin',(0,0))
    for o in s.boxes:
        g=o.group
        if o.owner or g is None:continue
        # Split window strips still use the unsplit projection in both
        # renderers. Match the storey count and weathering phase as well.
        l,b,z,r,t,T=getattr(o,'fitted_bounds',o.b)
        h=T-z
        if h<12:continue
        # Old fitted dormitory strips sometimes survive a cut as a narrow
        # side return. Do not apply a new material to an unrelated room.
        replacement=list(o.mats)
        for side,original in enumerate(o.mats[:4]):
            if not original.startswith('xdu/'):continue
            old=original[4:]
            w=t-b if side<2 else r-l
            if min(w,h)<4:continue
            phase=((l+X)//344+(b+Y)//473+side+z//468+int(old.endswith('3b')))%3
            key=None
            if old in ('campus','faculty','windows') and g in CAMPUSES and h>=295:
                key=_bay(CAMPUSES[g],w,h) if w>=200 else 'em_'+_MASONRY[g]
                if w>=200:o.mode='fit'
            elif o.mode=='fit' and h>45:
                key=_wall(g,old,w,h,phase,side)
            elif old=='so_foyer' and g in _HALLS:
                key=_bay(_HALLS[g],256,256,n=2,c=2) if w>=34 else 'em_zincrim'
            if key is None and (o.mode!='fit' or old in ('brick','stone')):
                key=_tile(g,old,w,h,side)
            if key is not None:
                replacement[side]='xdu/'+key
                _requests.add(key)
                changes[(g,old,key)]+=1
        if replacement!=o.mats:o.mats=replacement
    for idx,(g,t,q,m) in enumerate(s.surfaces):
        if g in _HALLS and m=='so_foyer':
            # The bent spandrels use the polygon tiler with a shared UV origin.
            new=_bay(_HALLS[g],256,256,n=2,c=2)
            s.surfaces[idx]=g,t,q,new
            _requests.add(new)
            changes[(g,m,new)]+=1
    s.elevations=dict(changes)

