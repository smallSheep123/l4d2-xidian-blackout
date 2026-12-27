"""Near-wall finishes on the eastern walk and the occupied living districts.

Run after the partition and sill checks. Keep service panels, story entities,
the checkpoint kit, stairs and actual openings out of the trim pass.
"""
from math import hypot
from source import HIDE, collision_brush

_DISTRICTS = {
    1: ('admin','g'), 4: ('community',),
    5: ('dx','dxc','service','lv_11','lv_12','lv_13','lv_15'),
    11: ('hospital','lv_23','lv_1'),
    12: ('zy','zcant','lv_3','lv_4','lv_1'),
    13: ('dc','zc'),
    14: ('ht','hc','lv_21','lv_19','lv_20'),
}
_LEVELS = (6,154,310,466,622,778,934)
_DORM = ('ht','dx','zy')


def paints():
    """Original painted plaster, terrazzo, dark enamel and roller blinds."""
    import numpy as np
    from PIL import Image, ImageDraw
    from random import Random
    rng = np.random.default_rng(10645)
    rnd = Random(821)

    def rgb(a):
        return Image.fromarray(np.clip(np.rint(a),0,255).astype('uint8'))

    def field(n,m):
        a=rng.standard_normal((m,n)).astype('float32')
        p=Image.fromarray(np.tile(a,(3,3))).resize((1536,1536),Image.Resampling.BICUBIC)
        return np.asarray(p)[512:1024,512:1024]

    # The projector for a tiled box is -Z/256. Paint once relative to the
    # finished floor, and rotate the texture for each actual storey elevation.
    y,x=np.ogrid[:512,:512]
    z=(511.5-y)/2
    grit=rng.standard_normal((512,512))
    mottled=field(5,6)*5+field(17,15)*3.5+field(85,75)*2.8+grit*2.2
    stains=field(30,3)*2.3+field(122,3)*1.4
    chip=field(42,39)*.39+field(134,150)*.26+grit*.14
    breaks=np.clip((chip+.44*np.exp(-z/19)-1.05)*5,0,1)
    lime=np.asarray([190.,185.,164.])+mottled[...,None]
    lime+=np.clip(stains,-8,8)[...,None]
    flat=lime+(np.roll(breaks,2,axis=0)-breaks)[...,None]*15
    yield 'wc_flat',rgb(flat)
    lower=np.asarray([112.,136.,127.])+mottled[...,None]*.85
    coat=np.where((z<69)[...,None],lower,lime)
    coat-=np.exp(-abs(z-9)/10)[...,None]*np.maximum(8,24+stains)[...,None]
    coat-=np.exp(-abs(z-67)/3.5)[...,None]*(10+stains[...,None])
    coat+=breaks[...,None]*(np.asarray([147.,135.,117.])-coat)
    coat+=(np.roll(breaks,2,axis=0)-breaks)[...,None]*19
    coat[374:378]=np.asarray((57,77,72))+mottled[374:378,...,None]
    coat[373]+=14
    foot=np.asarray((68,75,71))+mottled[...,None]+grit[...,None]*6
    foot[:,::88]-=26
    foot[:,1::88]+=12
    coat[492:]=foot[492:]
    coat[492:494]+=31
    coat[-4:]-=23
    im=rgb(coat)
    d=ImageDraw.Draw(im,'RGBA')
    for i in range(52):
        a=rnd.randrange(20,480)
        b=rnd.randrange(204,489)
        c=a+rnd.randrange(3,27)
        d.line((a,b,c,b+rnd.randrange(-3,4)),(55,48,42,rnd.randrange(20,61)))
    for a,b in ((68,292),(74,292),(348,267),(351,267),(212,384)):
        d.ellipse((a-1,b-1,a+2,b+3),fill=(240,232,208,70))
        d.ellipse((a-1,b-1,a+1,b+1),fill=(54,49,42,114))
        d.line((a,b+1,a-1,b+rnd.randrange(8,29)),(92,60,34,38))
    coat=np.asarray(im)
    for i,floor in enumerate(_LEVELS):
        yield 'wc_lime'+str(floor),Image.fromarray(np.roll(coat,(-floor*2,i*58),axis=(0,1)))

    # The salvaged rooms belong to different buildings. Reuse the
    # continuous survey-space grain, but keep tile joints and dado lines
    # aligned across all the separate reveals, including the transoms.
    # The story wall always needs a pale upper half for the charcoal text.
    clipped=np.clip
    from .room_finish import COATS,notes
    yield from notes()
    from . import weathering
    yield from weathering.paints()
    for k,(tint,dado,hi,kind) in enumerate((
        ((-1.,-4.,-6.),(106.,129.,114.),65,'paint'),
        ((-9.,-3.,4.),(103.,130.,140.),68,'glaze'),
        ((4.,-2.,3.),(146.,130.,120.),58,'paint'),
        ((3.,-9.,-5.),(119.,104.,87.),62,'timber'),
        *COATS.values(),
    )):
        plaster=flat+np.asarray(tint)
        plaster-=clipped((z[...,None]-140)*.6,0,11)
        chips=clipped((chip+.45*np.exp(-z/27)-.86)*6,0,1)
        layer=(mottled*.89+stains*.8)[...,None]+np.asarray(dado)
        if kind=='glaze':
            # Glazed lower course in wet-service buildings. Old grout
            # is darker at the bottom and just under the cap strip.
            dx=(x+1)%32
            dy=(y-24)%28
            bevel=(np.where((dx==1)|(dy==1),15.,0.)
                    -np.where((dx==0)|(dy==0),41.,0.)
                    -np.where((dx==31)|(dy==27),10.,0.))
            val=4*np.sin(43.7*(x//32)+27.*(y//28))
            layer+=(bevel+val)[...,None]
        elif kind=='cement':
            layer+=(grit*3.2+stains*.6)[...,None]
            layer-=(np.exp(-abs(z-17.)/8.)*np.maximum(3.,mottled+6.))[...,None]
        elif kind=='timber':
            # Recessed seams between dark oak wall liners.
            layer+=(np.sin((x*.37+stains*.35))*3+np.sin(x*.84)*1.2)[...,None]
            layer[:,::32]-=33
            layer[:,1::32]+=13
            layer[:,31::32]-=8
        layer+=chips[...,None]*(np.asarray([151.,137.,121.])-layer)
        wall=np.where((z<hi)[...,None],layer,plaster)
        wall-=np.exp(-abs(z-10)/9)[...,None]*np.maximum(8,19+stains)[...,None]
        wall+=(np.roll(chips,2,axis=0)-chips)[...,None]*12
        wall-=np.exp(-abs(z-hi)/3.1)[...,None]*(9+stains[...,None])
        cap=512-2*hi
        wall[cap:cap+4]=np.array(dado)*.54+mottled[cap:cap+4,...,None]
        wall[cap-1]+=14
        wall[484:]=np.array(dado)*.47+mottled[484:,...,None]+grit[484:,...,None]*3
        wall[484:486]+=16
        wall[-3:]-=24
        if k>=4 or k==1:
            # Plaster separates around the skirting first. Damp rises unevenly
            # and runs down from the beam, clear of eye-level hand lettering.
            rough=field(7,8)*.6+field(30,26)*.28+chip*.56
            damp=np.clip(np.exp(-abs(z-15)/16)*(1.5+rough*1.2)+
                         np.exp(-abs(z-148)/17)*(.5+stains*.13+rough*.49),0,1)
            wall-=damp[...,None]*np.array([36,33,26])
            edge=.55*np.exp(-abs(z-17)/18)+.47*np.exp(-abs(z-142)/19)
            skin=np.clip((rough*.5+chip*.55+edge-1.07)*7.,0,1)
            skin*=np.where((z>48)&(z<103),.21,1.)
            wall+=skin[...,None]*(np.array([95,85,69])+grit[...,None]*13-wall)
            wall+=(np.roll(skin,3,axis=0)-skin)[...,None]*19
            drag=(np.maximum(0.,field(39,2)-.65)*10+np.maximum(0.,field(136,3)-1.)*13)
            wall-=(drag*np.clip((z-87)/44,0,1))[...,None]
        key='wc_lime_sh'+str(k) if k<4 else 'wc_lime_bay%02d'%(k-3)
        yield key,rgb(np.roll(wall,37*k,axis=1))

    # The cap is exposed to cleaning and the lower edge to shoe scuffs.
    stone=np.asarray((75,80,76))+mottled[...,None]+grit[...,None]*5
    stone=stone[:32].copy()
    stone[:2]+=28
    stone[2:4]+=13
    stone[5:8]-=12
    stone[-5:]-=21
    stone[:,::64]-=24
    stone[:,1::64]+=9
    yield 'wc_plinth',rgb(stone)
    # Contrasting planes on opposing jambs. Tiled at actual world scale.
    yield 'wc_return',rgb(np.asarray((74,78,71))+mottled[...,None]+stains[...,None])
    yield 'wc_metal',rgb(np.asarray((66,74,73))+mottled[...,None]*.55+stains[...,None]*1.5)
    yield 'wc_sill',rgb(np.asarray((138,140,127))+mottled[...,None]+stains[...,None]+grit[...,None]*6)
    # Dark secondary panes on shop entrances. The primary red safety stripe
    # stays on the street side. The inside has a worn translucent privacy band.
    smoke=np.asarray((45,56,57))+mottled[...,None]*.68+stains[...,None]
    smoke+=np.clip((y-170+x*.35)/16,0,1)[...,None]*14
    smoke[235:260]+=26
    smoke[226:229]+=35
    smoke[266:269]+=16
    smoke-=np.exp(-np.minimum(511-x,x)/15)[...,None]*16
    smoke-=np.exp(-np.minimum(511-y,y)/18)[...,None]*22
    yield 'wc_smoke',rgb(smoke)
    for num in (0,1):
        glass=smoke[:256].copy()
        glass[203:]-=12
        glass[225:]=glass[152:183]
        sheet=rgb(glass)
        d=ImageDraw.Draw(sheet,'RGBA')
        for j,end in enumerate(((139,211,179),(209,122,194))[num]):
            a=171*j
            col=(125,136,131) if j!=1 else (110,122,116)
            tilt=rnd.choice((-3,-1,2,3))
            for p in range(-4,end,11):
                d.polygon(((a,p),(a+170,p+tilt),(a+170,p+8+tilt),(a,p+9)),(*col,210))
                d.line((a,p+1,a+170,p+1+tilt),(199,197,186,134),2)
                d.line((a,p+8,a+170,p+7+tilt),(37,44,40,174),2)
            for v in (a+23,a+143):
                d.line((v,0,v,end),(47,47,41,112),2)
                d.line((v+2,0,v+2,end),(181,178,151,99))
            d.rectangle((a,0,a+3,255),(22,27,27,255))
            d.line((a+4,0,a+4,255),(80,89,88,240))
        d.rectangle((0,0,511,255),outline=(23,31,32),width=5)
        shade=1-.53*np.exp(-y[:256]/10)-.25*np.exp(-(255-y[:256])/9)
        yield 'wc_blind'+str(num),rgb(np.asarray(sheet)*shade[...,None]+mottled[:256,...,None]*.55)


def _face(o,f):
    """Plane origin, long direction and outward normal in the two map axes."""
    a=f//2
    b=o.b
    return b[1-a],b[4-a],b[a+3*(f%2)],1 if f%2 else -1


class _Finish:
    """Allocate shallow returns only at solid backing faces."""
    def __init__(self,s):
        groups=_DISTRICTS[s.chapter]
        self.s=s
        self.source=[o for o in s.boxes if o.group in groups and not o.owner
                     and not hasattr(o,'quad') and not hasattr(o,'tread_direction')]
        self.obstacles=[o for o in self.source if collision_brush(o)]
        self.guide=[p[:2] for p in s.walk[::3]]+[t['pos'][:2] for t in s.tasks]
        self.total=0
        self.added=0

    def trim(self,o,f,u,U,z,h,surface,depth,mat,front=None,solid=False):
        """surface is the original facade plane. Span is in world HU."""
        if U<=u or z>=h:
            return
        v,V=sorted((surface,surface+(depth if f%2 else -depth)))
        b=(u,v,z,U,V,h) if f>=2 else (v,u,z,V,U,h)
        sides={f^1:HIDE}
        if z==6:sides[4]=HIDE
        if front:sides[f]=front
        p=self.s.box(*b,mat,sides=sides,structural=solid,mode='fit' if front else 'tile')
        p.group,p.tier=o.group,0
        p.full=True
        p.scale_lip=False
        if solid:
            self.added+=1
        else:
            p.visual_only=True
        self.total+=1

    def distance(self,o):
        l,b,z,r,t,h=o.b
        return min(hypot(max(0,l-x,x-r),max(0,b-y,y-t)) for x,y in self.guide)

    def supported(self,o,f,lo,hi):
        """Return the visible veneer-to-wall gap, across its whole length."""
        a=f//2
        l,r,v,sign=_face(o,f)
        gaps=[]
        for q in self.obstacles:
            if q.group!=o.group or q is o:continue
            b=q.b
            if b[2]>lo or b[5]<hi or b[1-a]>l+3 or b[4-a]<r-3:continue
            gap=(v-b[a+3*(f%2)])*sign
            if 0<=gap<=16:gaps.append(gap)
        return min(gaps,default=None)

    def bed(self,o,f,depth,metal='wc_return'):
        """Wrap a film-thin attached front back to its actual support."""
        l,r,v,sign=_face(o,f)
        b=list(o.b)
        b[f//2+3*(1-f%2)]=v-sign*depth
        o.b=tuple(b)
        # Leave the inward-facing contact hidden.
        for i in range(6):
            if i//2!=f//2:o.mats[i]='xdu/'+metal
        o.mats[f^1]=HIDE
        if b[2]<=0:o.mats[4]=HIDE
        o.full=True
        o.scale_lip=False

    def boards(self,o):
        l,b,z,r,t,h=o.b
        if not 2<=min(r-l,t-b)<=10 or h-z<22 or z>=1050:
            return
        axis=int(r-l>t-b)
        sides=[i for i in (2*axis,2*axis+1) if o.mats[i].startswith((
            'xdu/hallpapers','xdu/notice','xdu/diner_','xdu/lv_menu',
            'xdu/east_','xdu/blackboard','xdu/lv_notice'))]
        if not sides or 'xdu/east_doorpane' in o.mats:return
        for f in sides:
            gap=self.supported(o,f,z+8,h-8)
            # G and the administrative building have notice cases on the wall. Stop the
            # removable printed face on the outside of the metal body.
            if o.group in ('g','admin') and o.mats[f].startswith('xdu/notice'):
                u,U,v,sign=_face(o,f)
                for case in self.source:
                    if case.group!=o.group or case.mats[f]!='xdu/iron':continue
                    a,A,b,_=_face(case,f)
                    d=(v-b)*sign
                    if a<=u and U<=A and case.b[2]<=z<h<=case.b[5] and 1<=d<=6:
                        gap=min(d,gap or d)
            if gap is not None and gap>=1:
                self.bed(o,f,gap,'wc_metal')
                return
        # A suspended menu or freestanding notice case still has side edges.
        o.full=True
        o.scale_lip=False

    def blinds(self,o):
        l,b,z,r,t,h=o.b
        x=self.s.cores[o.group][0]
        f=int((l+r)*.5<x)
        gap=self.supported(o,f,z+5,h-5)
        if gap is None or gap<4:return
        # The window starts at the masonry. Pull the glass into the recess,
        # leaving a separate projecting sill, two mullions and a boxed blind.
        face=(l,r)[f]
        sign=1 if f else -1
        back=face-gap*sign
        pane=back+2*sign
        o.b=(min(back,pane),b,z,max(back,pane),t,h)
        o.mats[f]='xdu/wc_blind'+str((b//71+f)%2)
        self.bed(o,f,2)
        for u,U in ((b,b+5),(t-5,t)):
            self.trim(o,f,u,U,z,h,pane,gap,'wc_sill')
        for i in (1,2):
            u=b+round((t-b)*i/3)
            self.trim(o,f,u-2,u+2,z+3,h-6,pane,5,'wc_metal')
        self.trim(o,f,b+5,t-5,h-6,h,pane,gap+2,'wc_metal')
        self.trim(o,f,b+5,t-5,z,z+3,pane,gap,'wc_return')

    def wall(self,o):
        l,b,z,r,t,h=o.b
        if h-z<22:
            if z>100 and o.group in _DORM:
                for f,m in enumerate(o.mats[:4]):
                    if m.startswith('xdu/inside'):o.mats[f]='xdu/wc_flat'
            return
        # The upper returns formerly pointed at the texture for the old
        # 208 HU storeys, putting the skirting at eye height after scaling.
        for f,m in enumerate(o.mats[:4]):
            if not m.startswith('xdu/inside'):continue
            if o.mode=='fit' and min(r-l,t-b)==1 and z==4 and o.group in ('g','admin'):
                # A ground facade variation accidentally used interior plaster.
                o.mats[f]='xdu/ed_day'
                continue
            if o.mode!='tile':
                if h-z>=104:o.mats[f]='xdu/wc_flat'
                continue
            floor=6 if z<=12 else (z if z in _LEVELS else None)
            if o.group not in _DORM and floor not in (6,None):
                continue
            if h-z>228 or m=='xdu/inside__full':
                o.mats[f]='xdu/wc_flat'
            elif floor is not None:
                o.mats[f]='xdu/wc_lime'+str(floor)
            elif o.group in _DORM and z>134:
                # Isolated lintels do not carry a second ankle-height band.
                o.mats[f]='xdu/wc_flat'

    def passage(self):
        # The administrative block has two separate pairs of rooms on
        # either side of the crossing. Keep the overhead runs on the walls
        # and across the four steel door heads, never across the crossing.
        if 'admin' not in self.s.cores:return
        x,y,_,_=self.s.cores['admin']
        for f,v in ((3,y-96),(2,y+96)):
            for side in (-1,1):
                pair=[]
                for o in self.obstacles:
                    if o.group!='admin' or o.b[2]!=6 or o.b[5]!=138:continue
                    l,r,V,_=_face(o,f)
                    if V==v and r-l>=300 and (l+r-2*x)*side>0:
                        pair.append((l,r,o))
                if len(pair)!=2:continue
                (l,m,o),(M,r,q)=sorted(pair,key=lambda b:b[0])
                if not 70<=M-m<=85:continue
                self.trim(o,f,l,r,127,133,v,4,'wc_metal')
                self.trim(o,f,l,r,126,127,v,2,'wc_return')
                for u in range(l+38,r-12,149):
                    self.trim(o,f,u,u+4,125,134,v,6,'wc_sill')
                # Short returns into closed electrical inspection covers.
                u=(M+104 if side>0 else r-192)
                self.trim(q,f,u-2,u+2,74,126,v,3,'wc_sill')
                self.trim(q,f,u-7,u+7,60,74,v,4,'wc_metal')
                self.trim(q,f,u-5,u+5,62,72,v,5,'wc_sill')
                self.trim(o,f,l,m-5,71,75,v,2,'wc_return')
                self.trim(q,f,M+5,u-7,71,75,v,2,'wc_return')
                if f!=2 or side<0:
                    self.trim(q,f,u+7,r,71,75,v,2,'wc_return')

    def portal(self,o,f):
        u,U,v,sign=_face(o,f)
        z,h=o.b[2],o.b[5]
        # Return panes face a lit corridor. Avoid duplicating the red warning
        # on every reverse face in a long row of shop fronts.
        if not collision_brush(o):
            gap=self.supported(o,f,z+3,h-3)
            if gap and gap<=4:
                self.bed(o,f,gap)
                o.mats[f]='xdu/wc_smoke'
        if U-u<55:return
        m=(u+U)//2
        self.trim(o,f,m-2,m+2,z+9,h-4,v,4,'wc_metal')
        self.trim(o,f,u+6,U-6,z,z+9,v,3,'wc_return','wc_plinth')
        self.trim(o,f,u+6,U-6,h-4,h-1,v,3,'wc_metal')

    def gallery(self,o,f):
        l,r,v,sign=_face(o,f)
        z,h=o.b[2],o.b[5]
        n=o.mats[f]
        if n.startswith('xdu/ed_'):
            a=z+round((h-z)*.16)
            c=h-round((h-z)*.12)
            for i in range(5):
                u=l+round(i*(r-l)/4)
                self.trim(o,f,max(l,u-3),min(r,u+3),a,c,v,10,'wc_sill',solid=True)
            self.trim(o,f,l,r,a-8,a,v,12,'wc_sill',solid=True)
            self.trim(o,f,l,r,c,c+5,v,11,'wc_return')
            # The tight shadow is part of the ledge, not a flat black outline.
            self.trim(o,f,l,r,a-11,a-8,v,5,'wc_return')
        elif n.startswith(('xdu/lv_old','xdu/lv_tower','xdu/lv_grad')):
            # Match the actual four balconies in each strip. Graduate rooms
            # use a higher concrete knee wall and a closer pair in the middle.
            tower='tower' in n
            grad='grad' in n
            a=z+(48 if grad else 25)
            cuts=((20,246),(265,492),(532,759),(777,1004)) if tower else (
                ((21,185),(328,492),(532,696),(839,1003)) if grad else
                ((21,194),(318,492),(532,706),(830,1003)))
            for i,j in cuts:
                u=l+round((r-l)*i/1024)
                U=l+round((r-l)*j/1024)
                self.trim(o,f,u-3,U+3,a-6,a,v,12,'wc_sill',solid=self.added<61)
                self.trim(o,f,u-4,u+3,a,z+144,v,9,'wc_return')
                self.trim(o,f,U-4,U+4,a,z+144,v,9,'wc_return')
                self.trim(o,f,u+3,U-4,z+136,z+144,v,10,'wc_return')
                self.trim(o,f,u+3,U-4,z+60,z+64,v,10,'wc_metal')
        else:
            # Food hall and stair glass. Physical shelf and shadowed soffit,
            # raised steel mullions tied to the texture's pane rhythm.
            count=4 if 'stair' in n else 6
            self.trim(o,f,l+2,r-2,z+1,z+5,v,9,'wc_sill',solid=self.added<61)
            self.trim(o,f,l+2,r-2,h-6,h-1,v,7,'wc_return')
            for i in range(1,count):
                u=l+round((r-l)*i/count)
                self.trim(o,f,u-2,u+2,z+5,h-6,v,5,'wc_metal')


def install(s):
    if s.chapter not in _DISTRICTS or getattr(s,'wallcraft_fixed',False):
        return
    w=_Finish(s)
    panes=[]
    cases=[]
    foot=[]
    for o in w.source:
        l,b,z,r,t,h=o.b
        if z>=1074 or h<=23:continue
        w.wall(o)
        if 'xdu/blind' in o.mats and o.group in s.cores:
            w.blinds(o)
        elif o.mode=='fit' and not collision_brush(o):
            w.boards(o)
        for f,m in enumerate(o.mats[:4]):
            u,U,v,sign=_face(o,f)
            if z<10 and 106<h<=188 and m=='xdu/wc_lime6' and U-u>=126:
                foot.append((w.distance(o),o,f))
            if z>=40 or h<97 or U-u<48:continue
            if m=='xdu/lv_entry':
                cases.append((w.distance(o),o,f))
                if not collision_brush(o):
                    o.mats[f]='xdu/wc_smoke'
            if not m.startswith(('xdu/ed_day','xdu/ed_front','xdu/ed_cold',
                    'xdu/lv_old3','xdu/lv_tower3','xdu/lv_grad3',
                    'xdu/lv_stair','xdu/refectory_strip')):
                continue
            if U-u<115 or h-z<82:continue
            if min(r-l,t-b)==1:
                gap=w.supported(o,f,z+12,min(z+125,h-12))
                if gap and gap<=4:w.bed(o,f,gap)
            panes.append((w.distance(o),o,f))
    # The stair stack backing is 23-27 HU proud of the tower wall. It carries
    # the painted windows. The former collision let players stand inside it.
    for o in w.source:
        l,b,z,r,t,h=o.b
        if o.group=='lv_23' and z==0 and r-l in (23,25,27) and h>1700 and t-b in (76,414,981):
            o.structural=True
            o.visual_only=False
            w.added+=1
    for dist,o,f in sorted(foot,key=lambda p:p[0])[:39]:
        u,U,v,_=_face(o,f)
        w.trim(o,f,u+5,U-5,6,16+f//2,v,3,'wc_return','wc_plinth')
    for dist,o,f in sorted(cases,key=lambda p:p[0])[:(51 if s.chapter==13 else 18)]:
        w.portal(o,f)
    for dist,o,f in sorted(panes,key=lambda p:p[0]):
        if w.total>183 or w.added>=60 or dist>2450:break
        w.gallery(o,f)
    if s.chapter==1:w.passage()
    s.wallcraft_fixed=True
