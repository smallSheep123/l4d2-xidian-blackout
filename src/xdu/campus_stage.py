"""South straight, activity centre and little theatre, campaign chapter six.

GIS detailDahu; east-bank photograph, xidian.edu.cn/images/13/08/08/
1rhrgmdqj3/x46.jpg; auditorium photos in news.xidian.edu.cn/info/2106/
227273.htm and sem.xidian.edu.cn/info/1173/5161.htm. The south entrance,
track meet, blackout and backstage operation are campaign interpretations.
The glazed recess, stage, aisle widths, bridges and both flights stay put.
"""
from .academic_landmarks import _Wall
from .fixtures import rod, hull, prop
from .lakeside import _Frame


def paints():
    """Only glass is fitted to the full window. Other finishes tile at 256 HU."""
    import numpy as np
    from PIL import Image, ImageDraw
    from random import Random

    rng=Random(644)
    gen=np.random.default_rng(613)
    def worn(im,strength):
        w,h=im.size
        a=np.asarray(im).astype(float)
        grain=gen.normal(0,strength,(h,w))+gen.normal(0,1.5,(1,w))
        return Image.fromarray(np.clip(a+grain[:,:,None],0,255).astype('uint8'))

    # Glazed workshop bands. Vary the lowered blinds, darkness of individual
    # lights and reflections. Full-depth sills and dividers are separate.
    for j in range(4):
        im=Image.new('RGB',(512,256),'#232f32')
        d=ImageDraw.Draw(im,'RGBA')
        for i in range(4):
            x=i*128
            c=rng.choice(('#2c4544','#38504c','#375254','#28393a','#274240'))
            d.rectangle((x+2,3,x+125,252),c)
            d.rectangle((x+3,5,x+124,59),rng.choice(('#355152','#4b6963','#59756e')))
            h=((7,117,201,9),(50,25,3,243),(227,242,187,121),(7,20,9,74))[j][i]
            for v in range(73,h,9):
                d.line((x+4,v,x+123,v+1),'#716f5f' if j==2 else '#4c5851',7)
                d.line((x+4,v-3,x+123,v-2),'#90907d' if j==2 else '#697367',2)
            for k in range(154):
                a=rng.randrange(128)
                d.line((x+a,238,x+a,247-rng.randrange(69)),(12,23,26,32),1)
            d.rectangle((x+3,214,x+125,252),(12,19,22,75))
            d.line((x+5,5,x+5,249),'#6d837d',3)
            d.line((x+7,5,x+122,5),'#73817b',2)
        d.polygon([(0,0),(332-40*j,0),(153-38*j,256),(0,256)],(159,197,186,15))
        d.polygon([(360,0),(392,0),(220,256),(188,256)],(191,224,214,14))
        d.rectangle((0,59,511,68),'#1b2728')
        d.line((0,61,511,61),'#70807b',4)
        yield 'cs_reed'+str(j),worn(im,4.5)

    for name,c in (('clay','#b0553e'),('kiln','#98432e'),('ash','#b2ad99'),
                   ('velour','#a13230'),('canopy','#3a6065')):
        im=Image.new('RGB',(256,256),c)
        d=ImageDraw.Draw(im,'RGBA')
        for i in range(0,256,4):
            d.line((0,i,255,i),(14,13,12,10 if name=='ash' else 19))
        if name=='ash':
            for u in range(4,256,8):
                for v in range(4,256,8):
                    d.ellipse((u,v,u+2,v+2),fill='#635d4d')
        elif name=='canopy':
            for i in range(0,256,64):
                d.line((i,0,i,255),(12,22,26,102),3)
                d.line((i+3,0,i+3,255),(234,216,187,61),2)
        for _ in range(470):
            x,y=rng.randrange(256),rng.randrange(256)
            d.line((x,y,x,y+rng.randint(1,25)),(8,15,17,rng.randrange(6,28)))
        yield 'cs_'+name,worn(im,7)


def _part(s,x,y,z,X,Y,Z,m,solid=False,face=None,front=None):
    o=s.box(x,y,z,X,Y,Z,m,structural=solid,
            sides={face:front} if front else None,mode='fit' if front else 'tile')
    o.visual_only=not solid
    o.full=True
    return o


def _workshops(s,x,y):
    """The track faces the pale return, not the red screen over the lake."""
    wall=y-1056
    def band(l,b,z,r,t,h,m):
        return _part(s,x+l,wall+b,z,x+r,wall+t,h,m)
    # Remove the flat upper window strips. Preserve every structural wall.
    upper=[]
    for o in s.boxes:
        if o.group!='act':continue
        if o.mats[2]=='xdu/ws_actrow':
            upper.append(o)
        elif o.mats[2]=='xdu/ws_eastglass':
            l,_,z,r,*_=o.b
            j=round((l-x)/194)
            o.mats[2]='xdu/cs_reed'+str((j*5+(z>145))%4)
            # Wall_reveals has already built the lower-storey mullions.
            # Extend only the projecting weather edge of its sill.
            _part(s,l-4,wall-16,z-5,r+4,wall,z,'stone')
    for j,o in enumerate(upper):
        l,b,z,r,t,h=o.b
        s.boxes.remove(o)
        l+=20
        r-=20
        _part(s,l,wall-3,z+34,r,wall,z+111,'iron',face=2,
              front='cs_reed'+str((j+2*(j//9))%4))
        _sash(s,l,wall-3,z+34,r,z+111,j%3==0)

    for h in (320,472,623,773):
        # Vertical rain runs land on the existing slab, under the roof lip.
        if h in (472,623):
            band(-1104,-7,h-5,1152,0,h,'stone')
        else:
            band(-1104,-18,h-1,1152,-14,h+6,'wc_sill')
    for a,b in ((-906,-850),(-516,-362),(511,371),(901,860)):
        for u,h,H in ((a,4,316),(b,331,771)):
            band(u-3,-14,h,u+3,-8,H,'wr_zinc')
            for z in range(h+35,H,151):band(u-5,-15,z,u+5,0,z+4,'iron')
    # A compact projecting proscenium over the working south entrance.
    # No floor posts between the path and the already hinged leaves.
    w=_Wall(s,x,wall,2)
    w.slab(-163,5,123,163,110,132,'iron')
    w.slab(-168,110,121,168,117,140,'nic_bronze')
    w.slab(-154,2,132,154,109,135,'wr_zinc')
    for u in (-134,134):
        w.slab(u-4,0,135,u+4,5,181,'iron')
        w.pipe((u,4,174),(u,95,135),3,'wr_zinc')
        w.slab(u-8,11,120,u+8,99,123,'wc_sill')
    w.slab(-100,14,120,98,19,123,'tube')
    w.slab(-77,0,138,77,5,181,'stone')
    w.relief('小剧场',5,144,28,42,4,'iron','nic_bronze')
    w.light(22,62,104,(104,78,50),224)


def _sash(s,l,b,z,r,h,open_leaf=False):
    for a in (l,l+(r-l)/2,r):
        _part(s,a-2,b-8,z,a+2,b,h,'wc_sill')
    _part(s,l-5,b-15,z-6,r+5,b+3,z,'stone')
    _part(s,l-3,b-8,h,r+3,b+3,h+4,'wc_metal')
    if open_leaf:
        # A tilted top light, hinged on the horizontal head bar.
        mid=(l+r)/2
        a,b0,c,d=(l+2,b,h),(mid-2,b,h),(mid-2,b-13,h-20),(l+2,b-13,h-20)
        s.facet([a,b0,c,d],'glazing')
        s.facet([a,d,c,b0],'iron')
        rod(s,c,d,2,'wr_zinc',4)


def _lakeside(s,x,y):
    """Actual clay courses, recessed entrance, pale wing with inset name."""
    def part(l,b,z,r,t,h,m):
        return _part(s,x+l,y+b,z,x+r,y+t,h,m)
    for o in list(s.boxes):
        if o.group!='act':continue
        if o.mats[1] in ('xdu/scare_ws_name','xdu/scare_ws_lattice'):
            s.boxes.remove(o)
        elif o.mats[1]=='xdu/ws_flute':
            o.mats=['xdu/cs_kiln']*6
            o.mode='tile'
        elif o.b[0]==x+1298 and o.b[3]==x+1321:
            o.mats=['xdu/cs_kiln']*6
    # Seven separate casts on the south pier, legible when approaching the
    # building from the footpath. Same placement as the previous lettering.
    w=_Wall(s,x+1152,y-953,1)
    for j,c in enumerate('大学生活动中心'):
        w.relief(c,0,692-55*j,44,0,6,'iron','nic_bronze')
    # Horizontal joints remain open all the way to the steel supports.
    for j in range(19):
        b,z=-114,221+22*j
        spans=[b,*range(b+(96 if j%2 else 195),1040,197),1056]
        for i,(a,A) in enumerate(zip(spans,spans[1:])):
            lo=a+1
            for left,right in ((-84,-17),(43,110),(170,237),(1056,1056)):
                if left<1056 and z!=221:continue
                if right<=lo:continue
                end=min(left,A-1)
                if end>lo:
                    part(1192,lo,z,1196,end,z+17,
                         'cs_kiln' if (i+3*j)%7==2 else 'cs_clay')
                lo=right
                if lo>=A-1:break
    # Three narrow punched windows break the openwork instead of being
    # repeated on the entire floor. Their original frames are retained.
    for v in (-82,45,172):
        for a in (v,v+61):part(1208,a,230,1212,a+2,298,'wr_zinc')
        part(1208,v,298,1212,v+63,301,'wc_metal')
    for v in range(3):
        a=392+267*v
        part(1152,a,162 if v==0 else 148,1192,a+6,209,'iron')
    part(1152,276,138,1181,467,143,'cs_kiln')
    part(1152,467,138,1181,1055,148,'cs_kiln')
    for v in range(354,1016,96):
        part(1159,v,15,1164,v+3,137,'wc_metal')
    # The atrium is read between the red show box and the pale wing.
    # Ladder stringers visible above the deep slot in the east photograph.
    for z in (170,324,480,636):
        part(1018,-422,z,1105,-112,z+9,'iron')
        part(1105,-422,z,1110,-112,z+14,'wc_sill')
        for u in (-395,-156):
            rod(s,(x+1020,y+u,z+37),(x+1101,y+u,z+9),3,'wr_zinc')
    for u in (-375,-276,-182):
        for z in (180,334,490):
            part(1018,u,z,1024,u+5,z+144,'wc_metal')
    # Deep painted jambs visible from under the bridge, shallow soffit rails.
    for v in (-114,422):
        part(1297,v,10,1298,v+22,142,'cs_clay')
        part(1321,v,10,1323,v+22,142,'cs_clay')
        part(1321,v,0,1323,v+22,10,'stone')
    for v in range(-144,406,52):
        part(1223,v,137,1337,v+3,143,'nic_bronze')
    part(1344,-155,143,1350,-79,180,'cs_kiln')
    part(1344,392,143,1350,465,180,'cs_kiln')
    part(1350,-155,174,1355,465,180,'cs_clay')
    part(1350,-155,144,1355,465,149,'cs_clay')


def _theatre(s,x,y):
    """Fit the existing narrow lobby seats, retaining the crossover gaps."""
    for p in s.props:
        if p.get('_group')!='act' or p['kind']!='lobby':continue
        X,Y,Z=p['origin']
        if Z not in (7,156) or abs(X-x)>600 or abs(Y-y)>710:continue
        # The back of chairlobby01 at zero yaw is at Y=-19.66, with its
        # narrow shoulder at Z=45. The original 90 degree yaw faced west.
        p['yaw']=0
        # Tailored covers over the headrests. A double bend follows the
        # seat rake and rolls over the upper rail without covering the arms.
        rings=[]
        for z,r,b,f in ((32.7,15.5,-16.7,-8.8),(42.4,15.1,-20.2,-10.9),
                        (45.9,13.9,-19.4,-12.5)):
            rings.append([(X+u,Y+v,Z+z) for u,v in ((-r,b),(r,b),(r,f),(-r,f))])
        for a,b in zip(rings,rings[1:]):
            for i in range(4):
                s.facet((a[i-1],b[i-1],b[i],a[i]),'cs_velour')
        s.facet(rings[-1][::-1],'cs_velour')

    def panel(l,b,z,r,t,h,m):
        return _part(s,x+l,y+b,z,x+r,y+t,h,m)
    # Angled reflector clouds above the stalls, in three bays with a
    # return flange on each low edge. Keep clear of the existing trusses.
    for j in range(5):
        v=-472+131*j
        for u in (-574,-189,196):
            z=289 if u==-189 else 284
            a=[(x+i,y+k,h)for i,k,h in ((u,v,z),(u+376,v,z),
                                        (u+376,v+123,z+17),(u,v+123,z+17))]
            b=[(i,k,h+6)for i,k,h in a]
            s.facet(a,'cs_ash')
            for i in range(4):
                s.facet([a[i-1],b[i-1],b[i],a[i]],'wc_sill')
            for i in (u+8,u+363):panel(i,v+6,z+6,i+4,v+10,318,'iron')
        panel(-574,v+124,301,572,v+130,305,'iron')
        if j in (0,2,4):
            panel(-561,v+125,299,-242,v+129,301,'tube')
            panel(238,v+125,299,559,v+129,301,'tube')
    for k in (-1,1):
        # Splayed wooden proscenium cheeks over the side exits. Glowing
        # joints pick out the stage from above the last row of the gallery.
        a,b=sorted((k*579,k*593))
        c,d=sorted((k*574,k*579))
        for j in range(5):
            z=145+j*29
            panel(a,-467,z,b,323,z+27,'cs_ash')
            panel(c,-467,z+1,d,323,z+3,'wr_oak' if j!=1 else 'wc_sill')
        for v in (-390,-206,147,312):
            panel(c-5*k,v,145,d-5*k,v+4,286,'wc_metal')
        u=k*493
        # Flown black line-array enclosures, recessed from the proscenium.
        panel(u-25,291,305,u+25,335,318,'iron')
        for z in (205,238,271):
            panel(u-20,292,z,u+20,333,z+31,'iron')
            panel(u-19,290,z+2,u+19,292,z+29,'ws_flute')
        for a in (u-22,u+20):panel(a,307,203,a+2,319,305,'wc_metal')
    s.pools.append((x-346,y+92,242,(52,59,70),429))
    s.pools.append((x+320,y-304,229,(77,56,41),385))


def _marquee(s):
    """Sagging meet tent beside the supply point, open to the straight."""
    f=_Frame(s,-3793,-5114,0,5)
    # Hipped canvas with a short ridge and a dipped valance. Roof facets
    # have two sides so the fabric also reads when looking up from inside.
    def fabric(*q,key='cs_canopy'):
        a=[f.pt(*p)for p in q]
        s.facet(a,key)
        s.facet(a[::-1],key)
    corners=[(-121,-143,122),(121,-143,122),(121,143,122),(-121,143,122)]
    ridge=[(0,-44,174),(0,44,174)]
    for a,b in ((0,1),(1,2),(2,3),(3,0)):
        l,r=corners[a],corners[b]
        p,q=ridge[a//2],ridge[b//2]
        m=tuple((i+j)/2 for i,j in zip(l,r))
        centre=(m[0],m[1],117)
        fabric(l,p,centre)
        fabric(centre,q,r)
        if p!=q:fabric(centre,p,q)
        for j,h in ((l,centre),(centre,r)):
            u=(*j[:2],j[2]-13)
            v=(*h[:2],h[2]-13)
            fabric(j,h,v,u)
            fabric(u,v,(*v[:2],v[2]-2),(*u[:2],u[2]-2),key='wc_sill')
        f.bar((*l[:2],114),(*r[:2],114),2.5,'wc_metal')
        f.bar((*l[:2],118),(*p[:2],170),2.1,'iron')
    f.bar(*ridge,2.8,'iron')
    for u,v,_ in corners:
        f.box(u-9,v-9,0,u+9,v+9,9,'stone',solid=True)
        f.box(u-3,v-3,9,u+3,v+3,121,'wr_zinc',solid=True)
        f.bar((u,v,88),(u*.66,v,121),2,'iron')
        f.bar((u,v,87),(u,v*.71,121),2,'iron')
        f.box(u-4,v-4,89,u+4,v+4,94,'iron')
    f.bar((0,0,114),(0,0,173),2,'wr_zinc')
    f.bar((-121,0,114),(121,0,114),2,'iron')
    f.box(-19,-3,109,19,3,113,'iron')
    f.box(-16,-2,107,16,2,109,'tube')
    s.pools.append((-3769,-5114,107,(94,87,61),209))
    # Registration and water. Its solid table precedes the independent
    # provision placement pass, so the two stations cannot share a top.
    prop(s,'folding','interiors/table_folding',*f.pt(-25,0),0)
    hull(s,*f.pt(-43,-43,0),*f.pt(-7,43,30))
    prop(s,'file','interiors/clipboard01',*f.pt(-27,18,30),-81)
    prop(s,'file','interiors/clipboard01',*f.pt(-19,-8,30),-103)
    prop(s,'flask','interiors/waterbottle',*f.pt(-29,-31,30),0)
    for i,v in enumerate((-25,29)):
        X,Y,Z=f.pt(-71,v,0)
        prop(s,'chair','interiors/foldingchair',X,Y,Z,8 if i else -7)
        hull(s,X-10,Y-10,Z,X+10,Y+10,Z+36)
    folds=[(-121,-140),(-116,-112),(-123,-77),(-119,-42),(-124,8),
           (-116,40),(-124,85),(-119,114),(-121,140)]
    for a,b in zip(folds,folds[1:]):
        for z,h,m in ((3,22,'cs_canopy'),(22,25,'wc_sill'),(25,114,'cs_canopy')):
            fabric((*a,z),(*b,z),(*b,h),(*a,h),key=m)
    hull(s,*f.pt(-124,-140,3),*f.pt(-116,140,114))


def _judge_steps(s):
    """Short portable judge stand, three east-facing seats at increasing levels."""
    f=_Frame(s,-3546,-3412,0,5)
    for i in range(3):
        a=-61-54*i
        z=14+14*i
        # Each tread has a solid supporting apron. Blue nosings distinguish
        # it from the running lane and from the cinema's red seat covers.
        f.box(a,-74,0,a+54,74,z-3,'wc_metal',solid=True)
        f.box(a,-75,z-3,a+54,75,z,'ws_seat','wr_oak',solid=True)
        f.box(a+51,-73,z,a+54,73,z+1,'wc_sill')
        for v in (-58,59):
            f.box(a+7,v-2,z,a+11,v+2,z+38,'wr_zinc')
            hull(s,*f.pt(a,v-2,z),*f.pt(a+54,v+2,z+37))
        X,Y,Z=f.pt(a+24,(-20,21,0)[i],z)
        prop(s,'chair','interiors/foldingchair',X,Y,Z,0)
        hull(s,X-10,Y-10,Z,X+10,Y+10,Z+36)
    for v in (-58,59):
        f.bar((-160,v,80),(-52,v,52),2.4,'wr_zinc')
    f.bar((-160,-58,80),(-160,59,80),2.4,'wr_zinc')
    hull(s,*f.pt(-162,-58,42),*f.pt(-158,59,80))
    for i in range(5):
        a=-142+i*22
        f.box(a,-75,2,a+5,-74,23-i*3,'ws_flute')


def _hurdles(s):
    """Wheeled trolley of nested sprint hurdles alongside the east fence."""
    f=_Frame(s,-3186,-3964,0,3)
    for a in (-23,23):
        for v in (-49,49):
            f.lathe(a,v,6,[(-3,6,'bike_rubber'),(3,6,'bike_rubber')],8)
        f.box(a-2,-55,10,a+2,55,14,'wc_metal')
    f.box(-30,-56,14,30,56,17,'iron')
    hull(s,-3215,-4019,3,-3157,-3909,3+59)
    for j in range(6):
        v=-45+j*12
        # Nest the feet inboard on successive hurdles, without laying
        # duplicate upper faces over one another on the cart deck.
        offset=21-4.5*(j%3)
        for a in (-21,21):
            u=offset if a>0 else -offset
            f.box(u-2,v-2,17,u+2,v+32,19,'wc_metal')
            if a!=u:f.box(min(a,u)-1,v-1,19,max(a,u)+1,v+1,21,'wc_metal')
            f.box(a-1,v-1,19 if a==u else 21,a+1,v+1,55,'blue')
        f.box(-25,v-2,55,25,v+2,59,'wc_sill')
        for a in (-15,8):f.box(a,v-2.5,55,a+8,v-2,59,'cs_kiln')
    for a in (-24,24):f.bar((a,53,17),(a,53,52),2.2,'wr_zinc')
    f.bar((-24,53,52),(24,53,52),2.2,'wr_zinc')


def install(s):
    if s.chapter!=6 or hasattr(s,'campus_stage'):return
    x,y=s.cores['act'][:2]
    state=s.group,s.tier
    try:
        s.group,s.tier='act',0
        _workshops(s,x,y)
        _lakeside(s,x,y)
        _theatre(s,x,y)
        s.group='south_field'
        _marquee(s)
        _judge_steps(s)
        _hurdles(s)
        s.campus_stage=True
    finally:
        s.group,s.tier=state
