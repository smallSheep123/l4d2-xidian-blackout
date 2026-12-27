"""707 shared space. Plan from the resident's sketch, read from the door.

Walking in from the numbered door, branch to the two sleeping aisles.
Inside the shared passage the left side has a twin vanity and the right
has two equally sized, individually accessible shower rooms. At the far
end a window faces the hall, with an operable toilet door to either side.
"""
from source import HIDE,vec
from .dorm_photo import MID as C, CENTRES


def build(w):
    r=w.r
    box=w.piece
    def rect(u,v,z,U,V,h,m='wc_lime934',solid=False,face=None,fit=False):
        if m=='tile':m='d7_wetfloor' if h<=2 else 'd7_wetwall'
        return box((C+u,v,z,C+U,V,h),m,sides=face,solid=solid,fit=fit)
    def prop(name,path,u,v,z,turn=0):
        w.prop(name,path,C+u,v,z,turn)
    # Party walls close against the two private balconies. The neighbouring
    # dwellings have their own front walls and do not share this bathroom.
    for i,c in enumerate(CENTRES):
        sign=-1 if i==0 else 1
        a,b=sorted((c+sign*112,-1129 if i==0 else 681))
        box((a,988,0,b,1289,140),'inside',solid=True)
        box((a,1289,0,b,1301,41),'lv_clay',solid=True)
        box((a,1289,41,b,1301,44),'wc_sill',solid=True)
        box((a,1292,44,b,1298,117),'glazing',sides={3:'nr_curtain'},fit=True,solid=True)
        box((a,1289,117,b,1301,140),'wc_flat',solid=True)
        for k in range(1,6):
            x=round(a+(b-a)*k/6)
            box((x-2,1290,44,x+2,1301,117),'wc_metal')
        # Each drying area is separate. There is no shortcut around the
        # partition through the outside of the building.
        box((c-97,1365,124,c+97,1369,128),'silver')
        for k in (-1,1):
            x=c+84*k
            box((x-1,1366,128,x+2,1369,140),'iron')
        for j,(a,b,z) in enumerate(((-87,-44,74),(48,83,61))):
            box((c+a,1363,z,c+b,1370,123),'blue' if i==j else 'sage')
            for x in (a+4,b-6):
                box((c+x,1362,118,c+x+3,1371,128),'wood')
            r.stats['hung']+=1
        # Leave a small bag on the outside of the entry turn, clear of the aisle.
        box((c-104,1314,0,c-82,1349,8),'wc_metal')
        box((c-101,1316,8,c-84,1346,10),'lv_vent',fit=True)
        box((c-28,1305,0,c+28,1310,1),'wr_zinc')
        # Short external lining between the closed façade pier and drying deck.
        L,U=sorted((c-sign*100,c-sign*112))
        box((L,1382,0,U,1396,140),'lv_clay',solid=True)
    # Common entrance and the cross aisle form a T. The two bedroom doors
    # are directly opposite. Nothing may stand in their line to either bed.
    # The branch leading to the window has a door on each side.
    w.s.wc707=[]
    for side in (-1,1):
        def jamb(u,v,z,U,V,h,m='tile',solid=False,face=None,fit=False):
            a,A=sorted((side*u,side*U))
            return rect(a,v,z,A,V,h,m,solid,face,fit)
        jamb(60,1162,0,160,1169,140,'wc_lime934',True)
        jamb(38,1299,0,160,1308,140,'tile',True)
        jamb(156,1169,0,160,1299,140,'tile')
        jamb(156,1308,0,160,1396,140,'tile')
        # Foyer shoe racks are outside of the sightline to both rooms.
        jamb(91,988,0,157,1017,42,'d7_oak',True,{3:'lv_boxes'},True)
        jamb(90,988,42,158,1019,44,'wc_return')
        prop('shoe','_junk/shoe001a',side*112,1002,46.04,-28)
        prop('shoe','_junk/shoe001a',side*125,1003,46.04,-45)
        r.stats['shoe_rack']+=1
        def entry(a,b):
            y=a+27
            for v,V in ((a,y-27),(y+27,b)):
                if v<V:jamb(60,v,0,68,V,140,'tile',True)
            jamb(60,y-27,101,68,y+27,140,'wc_lime934',True)
            jamb(58,y-30,100,69,y+30,105,'wc_metal')
            for v in (y-28,y+26):
                jamb(58,v,0,69,v+2,101,'wc_metal')
            jamb(59,y-26,0,69,y+26,2,'wc_sill')
            # Door leaves stand open against the reveals, not across the tile.
            jamb(68,b-5,1,119,b-1,101,'sage',True)
            jamb(70,b-6,8,116,b-5,92,'d7_oak',False,{2:'d7_stall'},True)
            jamb(106,b-9,41,116,b-6,44,'silver')
            jamb(58,y-27,106,63,y+27,108,'wc_sill')
            jamb(60,a,0,156,b,1,'tile')
        # The last bay is a through passage to a real exterior window.
        # At the window turn ninety degrees left or right. The hinge
        # directions keep each open leaf against its own cubicle wall.
        jamb(29,1299,0,38,1311,140,'tile',True)
        jamb(29,1371,0,38,1396,140,'tile',True)
        jamb(29,1311,119,38,1371,140,'tile',True)
        jamb(28,1311,114,39,1371,119,'wc_metal',True)
        jamb(28,1311,0,39,1371,2,'wc_sill')
        jamb(38,1308,0,156,1396,1,'tile')
        # +Y leaf on the near jamb. Forward rotates clockwise in game.
        yaw=0
        hinge=r.world((C+32*side,1313,2.25))
        doorname='xd_wc_left' if side<0 else 'xd_wc_right'
        w.s.wc707.append((doorname,hinge,yaw))
        w.s.prop('service_frame','models/props_downtown/metal_door_112_frame.mdl',*hinge,yaw)
        if getattr(w.s,'chapter',0)==14:
            w.s.ent('prop_door_rotating',*hinge,targetname=doorname,
                    model='models/props_downtown/door_interior_112_01.mdl',
                    angles=vec((0,yaw,0)),axis=vec(hinge)+', '+vec(hinge),
                    spawnflags=8192,spawnpos=0,opendir=2 if side<0 else 1,speed=162,distance=90,
                    hardware=1,forceclosed=0,returndelay=-1,dmg=0,skin=0,body=0,
                    disableshadows=1,rendercolor='168 183 169')
        # The cistern sits against the outer wall, clear of the full sweep.
        jamb(128,1384,0,131,1387,140,'iron')
        for level in (27,100):
            jamb(126,1383,level,133,1391,level+3,'wc_metal')
        jamb(127,1383,44,132,1388,50,'silver')
        jamb(127,1379,46,131,1383,48,'iron')
        jamb(125,1377,45,133,1379,49,'wr_zinc')
        w.glow(C+side*96,1356,113,(43,54,58),112)
        jamb(115,1341,0,156,1377,36,HIDE,True)
        prop('toilet','_interiors/toilet',side*155,1359,1,180 if side>0 else 0)
        jamb(119,1308,30,136,1321,33,'wc_sill')
        for at in (121,132):
            jamb(at,1308,23,at+2,1310,30,'wc_metal')
            jamb(at,1310,28,at+2,1318,30,'wc_metal')
        prop('roll','_interiors/toiletpaperroll',side*127,1315,37,90)
        jamb(95,1394,93,119,1396,117,'wc_metal',False,{2:'lv_vent'},True)
        jamb(124,1335,135,143,1387,140,'silver',False,{4:'wc_sill'})
        r.stats['toilets']+=1
        if side<0:continue
        # Identical cubicles with real walls, hot/cold mixers, separate drains.
        # Two equal 60-unit stalls spaced 64 units apart keep both clear
        # lanes centred on the same NAV raster as the shared passage.
        jamb(60,1229,0,160,1233,140,'tile',True)
        jamb(60,1293,0,160,1299,140,'tile',True)
        for j,a in enumerate((1169,1233)):
            entry(a,a+60)
            v=a+30
            # Exposed riser, flexible hose and crossbar. The hose dips
            # well below the hot and cold taps, clear of the main hull.
            from .fixtures import rod
            def riser(path,d,m):
                for p,q in zip(path,path[1:]):
                    rod(w.s,r.world((C+p[0],v+p[1],p[2])),r.world((C+q[0],v+q[1],q[2])),d,m,5)
            riser([(152,0,45),(152,0,103),(150,0,107),(146,0,108),(130,0,108),(128,0,106)],1.3,'silver')
            for z in (63,96):
                jamb(148,v-3,z,156,v+3,z+3,'wc_metal')
            jamb(121,v-7,102,135,v+7,106,'silver',False,{4:'d7_drain'},True)
            jamb(146,v-10,42,154,v+10,47,'silver')
            for h in (-8,8):
                jamb(141,v+h-2,42,147,v+h+2,47,'wc_metal')
                jamb(140,v+h-1,45,143,v+h+1,51,'silver')
            riser([(149,0,42),(147,0,35),(146,1,28),(143,4,21),(139,9,17),
                   (137,14,17),(136,18,21),(139,20,33),(145,20,59),(150,19,79)],.8,'iron')
            riser([(150,19,77),(144,19,89)],1.7,'silver')
            jamb(142,v+16,87,147,v+22,94,'wc_metal')
            jamb(99,v-9,1,116,v+8,2,'iron',False,{5:'d7_drain'},True)
            # Two wall brackets, tubular towel rail and a visible folded
            # edge. A cloth top coplanar with the old bar flickered in view.
            towel='sage' if j else 'paper'
            for u in (83,120):
                jamb(u,v-30,58,u+3,v-26,62,'wc_metal')
            rod(w.s,r.world((C+84,v-26,60)),r.world((C+122,v-26,60)),1.0,'silver',6)
            jamb(87,v-28,61,112,v-23,63,towel)
            jamb(87,v-28,39,112,v-27,61,towel)
            jamb(87,v-25,29,112,v-23,61,towel)
            jamb(100,v-20,134,115,v+20,140,'wc_sill')
            w.glow(C+113,v,113,(57,71,77) if j else (46,57,62),126)
            r.stats['showers']+=1
    # Cut the opaque facade AND its outer finish. A translucent decal on
    # an uncut wall would leave a dead end when viewed through the glass.
    from copy import copy
    X,Y,Z=r.world((C,0,0))
    cut_wall=0
    for o in list(w.s.boxes):
        if o.group!='ht' or o.owner:continue
        l,b,z,u,v,h=o.b
        if not (l<=X-26<X+26<=u and Y+1396<=b<v<=Y+1417 and z<=Z+41 and h>=Z+118):continue
        if b==Y+1396:cut_wall+=1
        w.s.boxes.remove(o)
        for a,c,d,e in ((l,z,X-26,h),(X+26,z,u,h),(X-26,z,X+26,Z+41),(X-26,Z+118,X+26,h)):
            q=copy(o);q.b=(a,b,c,d,v,e);q.mats=list(o.mats)
            w.s.boxes.append(q)
    assert cut_wall==1,('707 window reveal',cut_wall)
    rect(-29,1386,0,29,1396,40,'tile',True)
    rect(-29,1386,118,29,1396,140,'tile',True)
    rect(-29,1384,40,29,1396,43,'wc_sill',True)
    rect(-26,1396,41,26,1414,43,'wc_metal',True)
    for side in (-26,22):
        rect(side,1386,43,side+4,1413,118,'wc_metal',True)
    rect(-22,1386,114,22,1413,118,'wc_metal',True)
    rect(-22,1397,43,22,1401,46,'wc_metal',True)
    rect(-22,1397,93,22,1401,97,'silver',True)
    rect(-2,1396,46,2,1401,93,'wc_metal',True)
    # Separate clear areas of weathered glass and a real transom. A
    # collision pane prevents falls without obscuring the school outside.
    for a,b,c,d in [(-22,46,-2,93),(2,46,22,93),(-22,97,22,114)]:
        rect(a,1398,b,c,1400,d,HIDE,True,{2:'scare_d7_rain'},True)
    rect(-3,1393,58,3,1396,69,'silver')
    rect(-2,1391,61,10,1393,64,'iron')
    for x in (-21,-1,19):
        rect(x,1388,43,x+2,1397,45,'iron')
    rect(-54,1166,0,54,1299,1,'tile')
    rect(-29,1299,0,29,1386,1,'tile')
    w.glow(C,1370,80,(43,64,82),148)
    # Common vanity on the bedroom side, looking east across the passage.
    def face(a,y,z,b,Y,Z,*args):
        return rect(-b,y+81,z,-a,Y+81,Z,*args)
    face(114,1088,0,160,1218,140,'tile',True)
    face(78,1100,0,114,1214,36,'wc_metal',True,{5:HIDE})
    face(76,1097,34,114,1100,36,'wc_sill')
    face(76,1214,34,114,1217,36,'wc_sill')
    face(76,1100,33,78,1214,36,'wc_sill')
    face(112,1100,36,114,1214,44,'tile')
    face(111,1098,44,114,1218,108,'wc_metal',False,{1:'d7_mirror'},True)
    for v in (1097,1156,1214):
        face(109,v,42,114,v+3,111,'wc_metal')
    face(106,1097,108,114,1217,112,'wc_metal',False,{4:'wc_sill'})
    for v in (1100,1128.5,1157,1185.5):
        face(76,v+.4,4,78,v+28,33,'in_laminate')
    for v in (1124,1132,1181,1189):
        face(74,v,16,76,v+2,28,'silver')
    class Cross:
        @staticmethod
        def plate(points,m,normal):
            return r.plate([(C-78-y+1284,1246+x+377,z)for x,y,z in points],m,
                           (-normal[1],normal[0],normal[2]))
        @staticmethod
        def part(b,m,sides=None):
            x,y,z,X,Y,h=b
            return face(78+y-1284,1165+x+377,z,78+Y-1284,1165+X+377,h,m,False,sides)
    for x in (-442,-385):
        type(r).basin(Cross(),x,x+57)
    r.stats['basins']=2
    prop('soap','_interiors/soap_dispenser_static',-97,1238,36,90)
    prop('flask','_interiors/waterbottle',-95,1187,35.84,30)
    prop('mug','/cs_office/coffee_mug',-94,1290,36,-28)
    rect(-9,1050,133,9,1150,140,'iron',False,{4:'wc_sill'})
    w.glow(C,1072,116,(69,75,69),211)
    w.glow(C-48,1220,92,(82,79,65),172)
    w.glow(C,1350,109,(54,68,68),159)
    r.stats['suite_span']=CENTRES[1]-CENTRES[0]

def mirror():
    """Two panes, with fingertip traces drawn in the steam of just this suite."""
    import numpy as np
    from PIL import Image,ImageDraw,ImageFilter
    r=np.random.default_rng(70718)
    H,W=256,512
    y,x=np.mgrid[:H,:W]
    def haze(scale):
        field=Image.fromarray(r.normal(size=(scale,2*scale)).astype('f'))
        return np.asarray(field.resize((W,H),3))
    e=np.minimum.reduce((x,y,W-x,H-y,abs(x-W/2)))
    v=10*haze(6)+4*haze(19)+r.normal(0,2,x.shape)
    v+=np.clip((105-y)*.38,0,35)+19*np.exp(-((x-y*.63-133)/49)**2)
    v+=np.exp(-((y-31)/7)**2-((x-208)/125)**4)*33
    v+=3*np.sin(np.hypot(x-206,y+220)*1.27)
    v-=np.clip(6-e*.28+3*haze(16),0,5)*6
    v-=np.where(e<2+3*haze(48),31,0)
    streak=haze(13)
    # Irregular condensate. The second panel is partially wiped clear.
    d=np.sqrt(((x-373)/163)**2+((y-143)/84)**2)
    v+=34*np.exp(-((d+.08*streak)/.99)**4)
    v+=23*np.exp(-((x-126)/100)**4-((y-150)/87)**4)
    for i in range(35):
        u=r.integers(5,W-5);top=r.integers(8,H)
        length=r.uniform(11,106)
        t=np.clip((y-top)/length,0,1)
        f=x-u-.5*np.sin(t*6.5)
        v-=np.where((y>=top)&(t<1),np.exp(-f*f*1.8)*r.uniform(6,22),0)
        v+=17*np.exp(-f*f*.63-((y-top-length)/2.2)**2)
    mark=Image.new('L',(W,H))
    p=ImageDraw.Draw(mark)
    # A second tally has been interrupted just short of its final stroke.
    # No font or photograph is used. All writing is inside a single pane.
    def trace(u,w,strokes,width):
        for stroke in strokes:
            points=[(a+u+round(r.normal(0,.75)),b+w+round(r.normal(0,.7))) for a,b in stroke]
            p.line(points,fill=int(r.integers(201,248)),width=width,joint='curve')
            for a,b in (points[0],points[-1]):p.ellipse((a-width/2+.5,b-width/2+.5,a+width/2-.5,b+width/2-.5),fill=194)
    count=[[(0,7),(25,5),(53,3)],[(29,7),(28,37),(28,58)],[(30,32),(51,28)],[(10,29),(11,57)],[(0,61),(15,58),(56,57)]]
    trace(64,109,count,7)
    trace(141,104,count[:-1],6)
    trace(284,113,[[(3,6),(6,24)],[(3,6),(27,3),(23,21)],[(7,22),(22,20)],[(15,24),(12,39),(7,50),(0,58)],[(13,35),(27,32),(24,48),(21,55),(16,53)],[(37,13),(36,40)],[(52,0),(50,55),(44,60),(40,54)]],5)
    trace(352,102,[[(3,5),(7,11)],[(15,2),(15,29)],[(27,1),(22,9)],[(1,17),(13,16),(26,14)],[(14,17),(3,28)],[(15,18),(26,23)],[(0,38),(12,37),(29,34)],[(15,28),(9,45),(24,54)],[(24,35),(20,45),(16,51),(3,59)],[(42,1),(36,18),(30,26)],[(36,19),(60,15)],[(53,19),(47,37),(40,48),(27,59)],[(36,27),(45,43),(59,58)]],5)
    trace(427,111,[[(0,6),(19,4),(46,2),(23,20),(27,39),(24,51),(20,57),(11,49)]],6)
    a=np.asarray(mark.filter(ImageFilter.GaussianBlur(1.05)))/255.
    v-=a*(88+8*haze(54))
    v+=np.roll(a,3,axis=0)*14
    return Image.fromarray(np.clip([90,103,101]+v[:,:,None],0,255).astype('uint8'))


def finishes():
    """Damp glazed ceramic, etched drain, silvered mirror and partition door."""
    import numpy as np
    from PIL import Image,ImageDraw
    rng=np.random.default_rng(23752)
    def pack(rgb):
        return Image.fromarray(np.clip(rgb,0,255).astype('uint8'))
    def cloud(n,f):
        a=Image.fromarray(rng.normal(size=(f,f)).astype('f'))
        return np.asarray(a.resize((n,n),3))
    for name,rgb,d in (('d7_wetwall',[178,178,161],16),('d7_wetfloor',[112,115,106],24)):
        n=512
        y,x=np.mgrid[:n,:n]
        u=x*d/n;v=y*d/n
        g=8*cloud(n,9)+3*cloud(n,60)+rng.normal(0,4,x.shape)
        g+=rng.normal(0,6,(d,d))[v.astype(int),u.astype(int)]
        g+=4*np.sin(u*1.3+.76*v)
        edge=np.minimum.reduce((u%1,1-u%1,v%1,1-v%1))
        g-=np.maximum(0,.19-edge)*47
        g+=np.where((u%1<.08)|(v%1<.08),14,0)
        g-=np.where(edge<.03,54+np.maximum(0,18*cloud(n,21)),0)
        cover=np.maximum(0,cloud(n,13)-1.13)
        yield name,pack(rgb+g[:,:,None]-cover[:,:,None]*[14,11,18])
    yield 'd7_mirror',mirror()
    pane=Image.new('RGBA',(256,256))
    d=ImageDraw.Draw(pane)
    rain=np.random.default_rng(18707)
    for _ in range(265):
        x=int(rain.uniform(0,256));y=int(rain.uniform(0,256))
        k=min(x,255-x,y,255-y)
        if k>24 and rain.random()<.86:continue
        h=int(rain.uniform(4,76 if k<25 else 30))
        d.line((x,y,x+1,y+h),(107,135,144,114),1)
        d.ellipse((x-1,y+h-2,x+1,y+h+1),(137,165,164,146))
    for i in range(12):
        d.line((0,i,255,i),(67,78,75,182-i*14))
        d.line((0,255-i,255,255-i),(108,142,145,185-i*14))
    yield 'scare_d7_rain',pane
    d=Image.new('RGB',(128,128),(67,69,63))
    pen=ImageDraw.Draw(d)
    pen.rounded_rectangle((6,6,122,122),radius=9,fill=(108,105,92),outline=(159,155,137),width=4)
    for i in range(20,113,13):
        pen.rounded_rectangle((20,i,108,i+8),radius=4,fill=(41,44,41),outline=(153,147,127))
    for a in (12,116):
        for b in (12,116):pen.ellipse((a-3,b-3,a+3,b+3),fill=(60,59,50))
    yield 'd7_drain',pack(np.asarray(d)+rng.normal(0,11,(128,128,1)))
    d=Image.new('RGB',(192,384),(104,126,117))
    p=ImageDraw.Draw(d)
    p.rectangle((8,8,183,375),fill=(97,113,105),outline=(147,156,132),width=3)
    p.rectangle((14,14,177,370),fill=(125,139,127),outline=(70,74,64),width=3)
    for j in range(271,346,8):
        p.line((34,j,158,j),fill=(71,81,75),width=5)
        p.line((34,j+3,158,j+3),fill=(149,157,140),width=2)
    a=np.asarray(d).astype(float)
    a+=np.asarray(Image.fromarray(rng.normal(0,4,(32,92)).astype('f')).resize((192,384),3))[:,:,None]
    a-=rng.uniform(0.,22.,(1,192,1))*np.clip((np.arange(384)-340)/25,0,1)[:,None,None]
    yield 'd7_stall',pack(a+rng.normal(0,3,(384,192,1)))

