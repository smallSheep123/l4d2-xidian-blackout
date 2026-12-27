"""The western approach to Jiaoyuan, and the first bend towards Lilac.

The university 3-D map is the reference for setbacks, terracotta masonry,
the nursery mural and rooftop lattice, A8/12's blue corner bays, A3/9's
recessed green balconies, C24's paired fins, and the tall glazed returns
on Lilac 13/14. https://gis.xidian.edu.cn/#/home?campus=21047
The address/parcel crosswalk in south_homes uses the original survey grid.
Storey spacing, fittings, window treatment and night lighting are estimates,
not measured elevations. No new entrances, addresses or navigation cues.
"""
from math import atan2, degrees, hypot
from random import Random

from . import south_homes
from .fixtures import rod
from .lakeside import _Frame


def _terracotta(seed, base):
    """Flashed clay bricks with recessed joints. The full tile covers 256 HU."""
    from furniture import Face
    rng = Random(seed)
    f = Face(512, 512, '#786f65')
    for j in range(32):
        for x in range(-16*(j%2), 512, 32):
            y = j*16
            v = rng.randrange(-10, 10)
            c = tuple(a+v+rng.randrange(-3,4) for a in base)
            f.box((x,y,x+30,y+14),c)
            f.line((x,y,x+30,y),(224,203,171,90))
            f.line((x,y+14,x+30,y+14),(59,42,34,68))
            for _ in range(3):
                i = rng.randrange(3,24)
                q = rng.randrange(3,14)
                f.line((x+i,y+q,x+i+4,y+q),(46,28,14,rng.randrange(8,28)))
    for _ in range(30):
        x,y = rng.randrange(512),rng.randrange(0,512,16)
        f.line((x,y,x+1,y+rng.randrange(11,98)),(61,55,45,13),rng.randrange(1,8))
    return f.result((512,512), 6)


def _oriel(blue, narrow, seed):
    """Return glazing has its own scale. The green bays have a low guard."""
    from furniture import Face
    rng = Random(seed)
    w = 74 if narrow else 202
    n = 1 if narrow else (4 if blue else 3)
    f = Face(w, 11*248, '#816552')
    for level in range(11):
        y = level*248
        f.panel((0,y,w-1,y+247),'#aa856f' if blue else '#967d6b')
        f.box((0,y+217,w-1,y+222),'#69564a')
        f.line((0,y+224,w-1,y+224),'#cfab87',3)
        h = 189 if blue else 177
        f.box((1,y+14,w-1,y+h+6),'#252d2e')
        for i in range(n):
            l = 3+round((w-6)*i/n)
            r = round(3+(w-6)*(i+1)/n)-2
            tint = rng.randint(-8,7)
            glass = tuple(v+tint for v in ((50,70,86) if blue else (57,75,71)))
            f.box((l,y+18,r,y+h),glass)
            if not narrow:
                if rng.random()<.47:
                    depth = rng.choice((59,99,155,175))
                    color = rng.choice(('#5f6864','#726658','#5f5e58','#474f51','#596066'))
                    if rng.random()<.062:color = '#9b805c'
                    f.box((l,y+18,r,y+depth),color)
                    for x in range(l+2,r,6):
                        f.line((x,y+21,x,y+depth),(29,25,20,46),2)
                if (level+i*3)%7==3:
                    for j in range(22,116,7):
                        f.line((l,y+j,r,y+j),'#808478',2)
            f.poly(((l,y+64),(r,y+37),(r,y+69),(l,y+92)),(174,193,203,24))
            f.line((l,y+15,l,y+h),'#978f7d',2)
        f.line((0,y+57,w-1,y+57),'#212a2b',4)
        f.line((0,y+60,w-1,y+60),'#888e85',2)
        if not blue:
            for u in range(3,w,11):
                f.line((u,y+126,u,y+h+5),'#96896f',2)
            f.line((0,y+126,w-1,y+126),'#c9b898',4)
        f.line((1,y+h+6,w-1,y+h+6),'#cfb698',3)
    return f.result((64 if narrow else 128,2048), 6)


def _landing():
    """A single service-storey wall beside A3's real opening."""
    from furniture import Face
    f = Face(1536,390,'#7f7365')
    f.fade((0,0,1535,389),'#726155','#948573')
    for j in range(4):
        for i in range(8):
            x,y = i*192,j*98
            f.line((x,y+96,x,y,x+191,y),'#605547',3)
            f.line((x+2,y+96,x+2,y+3,x+191,y+3),'#af9b85')
    f.panel((0,326,1535,389),'#4c4941')
    # A ventilator, not an entry, at the end of the closed service front.
    for l,r in ((48,370),(1083,1262),(1290,1479)):
        f.panel((l,101,r,263),'#45473f',7,True)
        for y in range(112,254,12):
            f.line((l+7,y,r-7,y),'#ada595',3)
            f.line((l+7,y+5,r-7,y+5),'#272f2c',5)
    return f.result((1024,256),6)


def _stair_windows(seed):
    """Keep the independent sill geometry aligned with each original opening."""
    from .south_art import bays
    from PIL import ImageDraw
    rng = Random(seed)
    im = bays(11,'north',height=2048).convert('RGB')
    d = ImageDraw.Draw(im,'RGBA')
    d.rectangle((0,0,1024,2048), (105,72,58,43) if seed==31 else (164,135,91,19))
    for j in range(11):
        y=round(j*2048/11)
        for i in range(7):
            a=round(i*1024/7)+29
            if i%4==3:
                for k in range(15):
                    d.line((a-23,y+15+k*10,a-14,y+15+k*10),(67,47,35,144),2)
            if rng.random() < .42:
                # Drawn blinds stop at different heights behind the horizontal sash.
                h=rng.randint(55,131)
                for Y in range(y+39,y+h,6):
                    d.line((a+4,Y,a+78,Y),(181,174,145,97),3)
            if j>8 and rng.random()<.46:
                for k in range(8):
                    d.line((a+7+k*10,y+72,a+7+k*10,y+139),(65,62,54,241),3)
                    d.line((a+8+k*10,y+72,a+8+k*10,y+139),(194,199,182,154))
                d.line((a+4,y+72,a+79,y+72),(54,58,55,211),3)
            if rng.random()<.66:
                for _ in range(36):
                    x=rng.randrange(a-3,a+91)
                    d.line((x,y+153,x,y+155+rng.randrange(0,37)),(63,45,35,27))
    return im


def paints():
    from .south_art import bays
    for key,base,seed in (('wheat',(163,129,104),408),('oat',(173,148,120),312),
                          ('rose',(142,92,76),416)):
        yield 'es_'+key,_terracotta(seed,base)
    for key,blue in (('blue',True),('jade',False)):
        yield 'es_'+key+'_side',_oriel(blue,True,671)
        for j in range(2):
            yield 'es_'+key+str(j),_oriel(blue,False,404+13*j)
    yield 'es_ground',_landing()
    yield 'es_north',_stair_windows(31)
    yield 'es_north2',_stair_windows(64)
    yield 'es_a3',bays(10,'north',height=2048)


class _Block:
    # Coordinates relative to fixed architectural faces. The two chapter
    # offsets let both sides of the transition share the exact same shell.
    def __init__(self, s, origin=(26352,1456)):
        self.s = s
        self.x, self.y = (a-b for a,b in zip(origin,s.campus_origin))

    def at(self,x,y,z):
        return x+self.x,y+self.y,z

    def box(self,l,b,z,r,t,h,key='iron',faces=None):
        o=self.s.box(*self.at(l,b,z),*self.at(r,t,h),key,
                     sides=faces,mode='fit' if faces else 'tile')
        o.visual_only=o.full=True
        return o

    def bar(self,a,b,r,key='wr_zinc'):
        rod(self.s,self.at(*a),self.at(*b),r,key)

    def lamp(self,x,y,z,colour,size):
        self.s.pools.append((*self.at(x,y,z),colour,size))


def _group(number):
    return 'south_'+str(south_homes.RESIDENTIAL[number])


def _shells(f):
    """Never wrap one 11-floor sheet over a 204 HU cut through A3.

    On older oriels the front used a full-height window material, but the
    entire 42 x 1609 side was the same concrete as the roof, scaled to fit.
    Reuse the existing solids; the separate edge units follow the sashes.
    """
    s = f.s
    homes = (2,3,4,8,9,10,12,16,17) if s.chapter==4 else (2,3,4)
    index = {_group(n):n for n in homes}
    oriels = []
    for o in s.boxes:
        i = index.get(o.group)
        if not i:
            continue
        # The shelter cut shallow-copies its original brush. Separate
        # the two elevations before assigning the new service plinth.
        o.mats = list(o.mats)
        a,y,z,A,Y,h = o.b
        l,b,r,t = a-f.x,y-f.y,A-f.x,Y-f.y
        if o.mode=='tile' and h==1609 and t-b>4 and r-l>90:
            finish = 'xdu/es_oat' if i in (3,4,9,17) else 'xdu/es_wheat'
            for j in range(4):
                if o.mats[j]=='xdu/so_pier':
                    o.mats[j] = finish
        if i!=3 and o.mats[3]=='xdu/so_corridor':
            if (i+round(l/812))%3!=0:
                o.mats[3]='xdu/es_north' if i in (8,10,12,16) else 'xdu/es_north2'
        if i==3 and 'xdu/so_corridor' in o.mats:
            if z==204:
                o.mats[3]='xdu/es_a3'
            elif h==204:
                # The shorter end has no space to compress a row of vents.
                if r-l>600:
                    o.mats[3]='xdu/es_ground'
                else:
                    o.mats[3]='xdu/es_oat'
                    o.mode='tile'
        if 'xdu/so_end11' in o.mats:
            for j in (2,3):
                o.mats[j]='xdu/wc_metal'
            o.full=True
        if o.mats[2] not in ('xdu/so_projecting','xdu/so_recess_bay'):
            continue
        blue = o.mats[2]=='xdu/so_projecting'
        key='xdu/es_blue' if blue else 'xdu/es_jade'
        o.mats[2]=key+str((i+round(l/113))%2)
        o.mats[0]=o.mats[1]=key+'_side'
        o.full=True
        if s.chapter==4 and i in (8,9,12):
            oriels.append((i,l,b,r,t))
    for i,l,b,r,t in oriels:
        _sashes(f,i,l,b,r,t)


def _sashes(f,i,l,b,r,t):
    box=f.box
    # A12 has deep blue corner units over the street. A9 uses a shallower
    # green lintel; avoid the independently fitted lower casements.
    blue=i!=9
    end=7 if i==12 else 5
    fitted = any(f.x+l-5 < x < f.x+r+5 and abs(y-f.y-b)<4 and h>150
                 for g,m,x,y,z,h,d in getattr(f.s,'frontage_report',{}).get('openings',()))
    for j in range(1,end):
        z=round(j*1609/11)
        if j==1 and i==9 and l>-9500:continue
        box(l+4,b-9,z-11,r-4,b,z-4,'es_wheat' if blue else 'wc_sill')
        box(l,b-11,z-5,r,b-9,z,'wr_zinc')
        if j<4:
            for x in (l-3,r):
                box(x,b-8,z-11,x+3,t-2,z-4,'wr_zinc')
    for x in (l,r-4):
        low = 293 if fitted else 164 if i==9 and l>-9500 else 146
        box(x,b-5,low,x+4,b,round(end*1609/11)-11,'wc_metal')
    if blue and not fitted:
        # Two turned drip edges and a slender return at each lower corner.
        for a in (l+24,l+(r-l)//2,r-27):
            box(a,b-4,153,a+3,b,274,'silver')
    elif not blue:
        # Older inner bars have open iron guards, with the sash behind them.
        for z in (146,293):
            if z==146 and fitted:continue
            box(l+4,b-18,z+22,r-4,b,z+26,'wr_zinc')
            box(l,b-18,z+64,r,b-14,z+68,'iron')
            for x in range(l+3,r-1,15):
                box(x,b-17,z+26,x+2,b-15,z+64,'wc_metal')


def _a3(f):
    b=f.box
    # The gated service entry is in the other bay from the red door.
    # No light or new name on that gate. A deep ventilator runs beside it.
    if f.s.chapter==4:
        b(-12266,7113,13,-12066,7122,24,'wc_sill')
        b(-11843,7113,13,-11479,7122,24,'wc_sill')
        for x,X in ((-12244,-12146),(-12131,-12064),(-11665,-11497)):
            for z in (67,87,107,127,139):
                b(x,7113,z,X,7123,z+3,'wc_metal')
            for u in (x-4,X):b(u,7113,65,u+4,7125,143,'wr_zinc')
    # A narrow bronze screen above the porch spans, stopping short of
    # the pre-existing wayfinding, privacy windows and swinging door.
    for x in (-13255,-13118,-12844,-12570,-12433):
        b(x,7113,211,x+6,7140,323,'so_stack')
    b(-13257,7134,323,-12391,7141,331,'wc_metal')
    b(-13259,7141,324,-12389,7145,329,'wr_zinc')
    for x in (-12186,-11792):
        b(x-12,7113,153,x+12,7134,180,'wc_sill')
        for z in range(158,179,5):b(x-11,7134,z,x+11,7138,z+2,'iron')


def _c24(f):
    # The C bars run obliquely. Frame the two paired slots in the actual
    # survey plane, not on the axis-aligned bounding box of the building.
    x,y,_=f.at(3696,6032,0)
    u=_Frame(f.s,x,y,degrees(atan2(-912,-1680)))
    span=hypot(1680,912)
    for j in (1,3):
        c=span*j/4
        for side in (-1,1):
            a=c+side*119
            for k in range(1,7):
                z=round(k*146.3)
                u.box(a-53,34,z,a+53,52,z+7,'wc_sill')
                if k>3 or j==1:continue
                u.box(a-51,48,z+43,a+51,52,z+46,'wr_zinc')
                for i in range(-48,53,16):
                    u.box(a+i,49,z+7,a+i+2,51,z+43,'iron')
            # The narrow outer stone cheeks are already in the GIS shell.
            u.box(a-3,52,146,a+3,56,1024,'wc_metal')
        # Recessed glass over a closed service plinth, no portal.
        u.box(c-54,0,12,c+54,7,142,'nic_screen')
        u.box(c-54,7,122,c+54,17,128,'wr_zinc')
    x,y,_=f.at(2016,5120,0)
    g=_Frame(f.s,x,y,degrees(atan2(432,-240)))
    w=hypot(240,432)
    # The foot course and first sill now follow the C24 lobby cut in
    # south_room. Only the upper storeys are still a continuous gable.
    for z in (292,438):
        g.box(66,0,z,w-2,10,z+6,'es_wheat')
    # Vertical return of the western stair and rainwater riser.
    g.box(31,0,16,52,14,1616,'es_oat')
    g.bar((58,7,14),(58,7,1602),4,'wc_metal',6)
    for k in range(10):
        z=28+146*k
        g.box(52,0,z,64,11,z+4,'iron')
    # The first view from the bend is of the narrow end and north return.
    # Follow the physical (146.3 HU) landings in the sloping gable texture.
    for j in range(1,6):
        z=round(j*146.3)
        g.box(w-119,0,z+24,w-54,15,z+29,'wc_sill')
        g.box(w-116,0,z+118,w-57,9,z+123,'wr_zinc')
        g.box(w-89,0,z+29,w-86,5,z+118,'wc_metal')
    x,y,_=f.at(1776,5552,0)
    north=_Frame(f.s,x,y,degrees(atan2(864,1680)))
    width=hypot(1680,864)
    for k in (8,9,10,11,12):
        a=width-(k+.5)*1024/7
        for j in range(1,4):
            z=round(146.3*j)
            if j>1:north.box(a-52,0,z+24,a+52,16,z+30,'wc_sill')
            north.box(a-50,0,z+118,a+50,11,z+123,'es_wheat')
    for a in (width-12*1024/7,width-9*1024/7):
        north.box(a-3,27,164,a+3,32,1366,'nic_ceramic')


def _nursery(f):
    # The protected outside yard is behind the existing fence. Carry the
    # visible mural around its two actual window slots. No openings through
    # the fence, no brightly lit play equipment suggesting a second route.
    b=f.box
    for o in f.s.boxes:
        if o.group!='south_kindergarten':
            continue
        if o.mode=='tile':
            o.mats=['xdu/es_rose' if k=='xdu/so_pier' else k for k in o.mats]
        if 'xdu/so_school_art' in o.mats:
            o.full=True
    for y in (4724,4932):
        for a in (y-4,y+42):
            b(-5069,a,19,-5059,a+4,404,'wc_metal')
        for z in (49,103,157,211,265,319,373):
            b(-5062,y,z,-5057,y+42,z+4,'silver')
    b(-5087,4614,163,-5054,4623,443,'es_rose')
    b(-5087,5104,7,-5054,5113,443,'es_rose')
    b(-5087,4605,423,-5056,4614,437,'so_pier')

    # Terracotta pergolas track the two ends of the south wing above
    # the courtyard. The narrower return has half-width sets of lights.
    for l,r in ((-6646,-6374),(-5435,-5118)):
        for x in (l,l+(r-l)//2,r-10):
            b(x,4605,473,x+10,4615,554,'es_rose')
            b(x,4699,473,x+10,4709,554,'es_rose')
        for y in (4604,4698):
            b(l-6,y,554,r+7,y+12,567,'es_rose')
        for x in range(l,r-2,38):
            b(x,4596,567,x+5,4715,574,'so_fold')
    for x in (-6671,-6373,-6068,-5769,-5622,-5358,-5106):
        b(x,4566,163 if x==-5106 else 9,x+14,4591,458,'es_rose')
    for z in (12,148,301,445):
        right=-5210 if z<=148 else -5088
        b(-6672,4559,z,right,4566,z+9,'es_rose')
        b(-6672,4556,z+6,right,4559,z+10,'nic_ceramic')
    # Shaded classroom lights and protective rails above the yard.
    for offset in (-6672,-6370,-6069,-5767):
        L,R=offset+23,offset+127
        for z in (0,153,305):
            b(L,4568,z+23,R,4591,z+28,'wc_sill')
            b(L,4576,z+122,R,4591,z+130,'es_rose')
            b(L+49,4582,z+28,L+54,4591,z+122,'silver')
            if z:
                b(L+5,4569,z+57,R-5,4572,z+61,'wc_metal')
                for x in range(L+9,R-6,21):
                    b(x,4569,z+28,x+3,4572,z+57,'wc_metal')
    # Wrap the original shallow roof detail with the end-wall masonry.
    for y in (4668,4881,5090):
        b(-5078,y,443,-5074,y+6,464,'wr_zinc')


def _community(f):
    # A11's publicly accessible core is deeper than its residential
    # neighbours. Give its two old dark display surrounds continuous
    # window returns, and shade the real door without touching its leaves.
    b=f.box
    for o in f.s.boxes:
        if o.group!='community':continue
        if o.b[2]==530 and o.b[5]==1609:
            o.mats[0]=o.mats[1]='xdu/es_wheat'
        if o.mats[1]=='xdu/so_semi':
            o.full=True
    for a in (3504,4046):
        for y in (a+34,a+108,a+182,a+256):
            b(-8842,y-3,23,-8833,y+3,104,'wc_metal')
        b(-8842,a,17,-8831,a+290,23,'wr_zinc')
        b(-8833,a,84,-8829,a+290,89,'iron')
        b(-8831,a,16,-8826,a+290,22,'wc_sill')
        b(-8826,a,113,-8821,a+290,118,'so_fold')
        # Short brackets in the reveal support the deep fascia.
        for y in (a+12,a+271):
            b(-8837,y-4,95,-8828,y+4,104,'iron')
            f.bar((-8839,y,77),(-8832,y,100),2.8)
    b(-8757,3811,132,-8749,4029,155,'wc_metal')
    b(-8749,3808,151,-8744,4032,157,'nic_bronze')
    for y in (3820,3872,3968,4020):
        b(-8848,y-4,151,-8757,y+4,156,'silver')
    for y in (3832,4008):
        b(-8864,y-9,200,-8848,y+9,215,'wc_sill')
        f.bar((-8852,y,208),(-8760,y,151),3.5)
    for y in range(3452,4410,141):
        if y==4016:y=4028
        b(-8864,y,156,-8846,y+9,529,'es_oat')
    for z in (160,332,513):
        b(-8846,3437,z,-8823,4402,z+8,'wc_sill')
        b(-8823,3435,z+3,-8818,4404,z+9,'wr_zinc')
    for y in (3538,4286):
        b(-8841,y-33,124,-8830,y+33,130,'iron')
        b(-8839,y-29,130,-8832,y+29,132,'tube')
    f.lamp(-8744,3915,107,(83,76,53),325)


def _stair_ends(f,numbers):
    for i in numbers:
        for o in f.s.boxes[:]:
            if o.group!=_group(i) or 'xdu/so_end11' not in o.mats:continue
            side=o.mats.index('xdu/so_end11')
            # Only the visible gable, not every face in the district.
            if side!=int(i in (2,3,8,10,12)):continue
            x=o.b[3 if side else 0]-f.x
            y=o.b[1]-f.y
            a,d=sorted((x,x+(9 if side else -9)))
            # The vertical slit is off-centre, in the outer 40% of
            # the split gable. A deep metal return shades each landing.
            for j in range(5):
                z=round(1609*j/11)
                f.box(a,y+16,z+23,d,y+110,z+28,'wc_sill')
            f.box(a,y+11,18,d,y+16,930,'wr_zinc')
            if i in (4,9,12):
                f.box(a,y+111,13,d,y+115,1301,'wc_sill')


def _lilac(f):
    # The 13th building ends in a broad projecting glass stair. On 14
    # the two thinner wings frame an actual three-bay window over the
    # central lobby. Keep the lower entrance controls and number plate clear.
    b=f.box
    # The end of A2 is opposite the shared exit. A downpipe and weather
    # guards follow its blind gable, away from the open blade of the gate.
    f.bar((2369,-3652,16),(2369,-3652,1600),5,'wc_metal')
    for z in range(64,1600,146):
        b(2360,-3659,z,2375,-3645,z+4,'wr_zinc')
    b(2360,-3658,6,2377,-3646,16,'iron')
    b(2360,-3848,17,2369,-3672,128,'wc_metal')
    for z in range(22,124,11):
        b(2369,-3844,z,2378,-3676,z+4,'wr_zinc')
    for y in (-3848,-3764,-3676):
        b(2378 if y==-3764 else 2369,y,19,2381,y+4,126,'iron')
    for l,r,z in ((2726,2852,318),(3759,3870,180)):
        for j in range(6):
            v=156*j
            if v+155<=z:continue
            b(l,-944,max(v+12,z),r,-910,v+144,'so_blueglass')
            b(l,-944,v+144,r,-910,min(v+162,936),'es_rose')
            b(l,-910,max(v+12,z),r,-897,v+144,'so_blueglass')
            b(l,-954,v+82,r,-950,v+87,'silver')
        for x in (l+2,(l+r)//2,r-6):
            b(x,-950,z,x+4,-944,936,'wc_metal')
        for a in (l-18,r):
            b(a,-936,z,a+18,-910,936,'es_rose')
        b(l-21,-953,936,r+21,-921,951,'wc_sill')
    # Return of the clay piers above the central opening; use the
    # existing window panes and preserve their shadows from the lintel.
    for j in range(5):
        z=174+156*j
        for x in (4948,5021,5094,5167,5239):
            b(x,-909,z+6,x+4,-897,z+106,'wr_zinc')
        b(4946,-912,z+71,5246,-909,z+75,'silver')
        b(4940,-925,z-7,5252,-897,z,'wc_sill')
        b(4940,-920,z+109,5252,-897,z+116,'es_rose')
    for x in (4932,5252):
        b(x,-931,188,x+8,-896,936,'es_rose')
    for x in (3970,4168,4498,4704):
        b(x,-926,308,x+13,-910,936,'es_rose')
    for z in (327,637):
        for x in (4112,4514):
            b(x,-949,z,x+51,-897,z+26,'wc_metal',{2:'nic_screen'})
            for t in (x+4,x+41):
                b(t,-948,z-5,t+5,-897,z,'wr_zinc')


def install(s):
    if s.chapter not in (4,5) or hasattr(s,'south_estate'):return
    old=s.group,s.tier
    s.group,s.tier='south_estate',0
    start=len(s.boxes),len(s.surfaces)
    try:
        f=_Block(s)
        _shells(f)
        _a3(f)
        if s.chapter==4:
            _c24(f)
            _nursery(f)
            _community(f)
            _stair_ends(f,(3,4,8,9,10,12))
        else:
            _stair_ends(f,(2,3))
            _lilac(_Block(s,(10144,12032)))
        s.south_estate=(len(s.boxes)-start[0],len(s.surfaces)-start[1])
    finally:
        s.group,s.tier=old
