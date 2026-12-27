"""Full-outline dining halls. Actual concessions are examples, not a tenant list."""
import math
from .living import Front,visual,roof_box,xy
from .fixtures import rod
from .living_market import dining_set


def station(f,u,v,z,w,menu):
    """Kitchen rear wall, pass, pickup shelf and divided hatches."""
    l,r=u-w//2,u+w//2
    f.box(l,v-9,z,r,v,z+172,'silver','backkitchen')
    f.box(l,v-114,z,r,v-61,z+46,'silver','hatch')
    f.box(l-1,v-121,z+46,r+1,v-61,z+50,'silver',top='trays')
    f.box(l,v-111,z+114,r,v-63,z+164,'iron',menu)
    f.box(l,v-121,z+164,r,v,z+172,'wood')
    stripe='scare_lv_queue' if f.ux else 'scare_lv_queue_turn'
    f.s.skin(*f.bounds(l,v-191,z,r,v-133,z+1),stripe,(5,),'fit')
    for i in range(7):
        a=l+round(w*i/6)
        f.box(a-2,v-99,z+50,a+2,v-74,z+114,'silver',decor=True).full=True
        if i==6:break
        b=a+w//12
        f.box(b-24,v-107,z+109,b+24,v-85,z+113,'tube',decor=True)
        if i%2:
            f.s.prop('register','models/props_interiors/cashregister01.mdl',*f.pt(b,v-99),z+50,(f.yaw+90)%360)
        else:
            f.s.prop('pot','models/props_misc/pot-1.mdl',*f.pt(b,v-88),z+51,i*17)
            for j in range(3 if i==2 else 1):
                f.s.prop('plate','models/props_fairgrounds/garbage_paper_plate.mdl',
                         *f.pt(b+21,v-103),z+50+j*2,53+j*38)
    f.glow(u,v-148,z+101,318,(125,106,85))


def integrated(f,u,v,key,z=6,idx=0):
    """Blue stool sets, pale green attached benches, or wood chair clusters."""
    if key=='zcant' and z==6:
        # Only the extra laminate on these canteen tables. The folding
        # table model, its single collision hull and the shop sets stay put.
        start=len(f.s.boxes)
        dining_set(f,u,v,idx)
        for part in f.s.boxes[start:]:
            if getattr(part,'visual_only',False):part.full=True
        return
    m='sage' if key=='dxc' else 'blue' if key=='hc' else 'birch'
    top='sage' if key=='dxc' and idx%3 else 'paper'
    f.box(u-51,v-54,z,u+51,v+54,z+30,'tools/toolsnodraw')
    # Whole planks rather than the centre planes of the plank and legs.
    # The supports meet the underside. Plates and mugs rest on the top.
    f.box(u-53,v-24,z+29,u+53,v+24,z+33,top,decor=True).full=True
    for du in (-38,38):
        f.box(u+du-3,v-15,z,u+du+3,v+15,z+29,'iron',decor=True).full=True
    for j in (-1,1):
        t=v+j*42
        if key=='hc':
            for du in (-26,26):
                a,b=f.pt(u+du,t)
                rod(f.s,(a,b,z),(a,b,z+17),3,'iron',4)
                rod(f.s,(a,b,z+17),(a,b,z+21),11,m,6)
                # Reuse the rod's two rings to close the seat from below.
                rim=[(round(a+11*math.cos((i+.5)*math.pi/3),4),
                      round(b+11*math.sin((i+.5)*math.pi/3),4)) for i in range(6)]
                f.s.facet(tuple((*p,z+21) for p in reversed(rim)),m)
                f.s.facet(tuple((*p,z+17) for p in rim),m)
        else:
            f.box(u-51,t-9,z+16,u+51,t+9,z+20,m,decor=True).full=True
            for du in (-38,38):
                f.box(u+du-3,t-3,z,u+du+3,t+3,z+16,'iron',decor=True).full=True
    if idx%2:
        f.prop(u+24,v-6,z+33,'mug')
        f.s.prop('plate','models/props_fairgrounds/garbage_paper_plate.mdl',*f.pt(u-23,v+4),z+33,39)


def frontage(f,a,key):
    """Doorway with a high transom and true wall reveals. Main opening ±123."""
    for d in (-1,1):
        left,right=(-a,-123) if d<0 else (123,a)
        count=max(1,round((right-left)/533))
        for i in range(count):
            l=left+round((right-left)*i/count)
            r=left+round((right-left)*(i+1)/count)
            f.box(l,0,0,r,20,184,'iron','refectory_base')
            f.skin(l,21,29,r,170,'refectory_strip',True)
            f.box(l,-7,0,r,0,28,'stone',decor=True)
            f.box(l,20,6,l+18,38,184,'lv_limestone' if key!='hc' else 'lv_clay')
            if key=='dxc':
                f.box(l+78,22,13,l+191,36,47,'silver','radiator',side=f.f^1)
    f.box(-123,0,134,123,20,184,'silver','refectory_strip')
    for i in (-123,123):f.post(i,-7,0,148,15,'silver')
    f.box(-205,-120,141,205,0,152,'iron',decor=True)
    f.light(0,-73,141)


def outer(f,a,key,main):
    """Wrap the upper parts of each elevation with aligned 206 HU floor bands."""
    if key=='dxc':mat='refectory_tile'
    elif key=='hc':mat='stone'
    else:mat='silver'
    count=max(1,round(a/358))
    high=403 if key=='hc' else 601
    for i in range(count):
        l=-a+round(2*a*i/count)
        r=-a+round(2*a*(i+1)/count)
        if key=='dxc':
            f.skin(l+2,-2,206,r-2,608,'refectory_d')
            f.box(l,-38,182,l+27,0,615,mat,decor=True)
        else:
            for z in ((206,) if key=='hc' else (206,414)):
                f.skin(l,-2,z,r,z+147,'refectory_strip')
                f.box(l,-11,z+147,r,0,z+195,mat,decor=True)
    f.box(-a,-28,167,a,0,206,mat,decor=True)
    f.box(-a,-39,high,a,0,high+34,mat,decor=True)
    if key=='dxc' and f.f==1:
        # Full height rectangular glass entrance on the small paved east court.
        f.box(-731,-55,167,1028,-38,627,'lv_limestone',decor=True)
        for z in (204,395):
            for u,U in ((-661,-326),(-297,249),(283,612),(642,972)):
                f.skin(u,-56,z,U,z+155,'refectory_strip')
        for u in (-699,-313,265,627,1005):
            f.post(u,-67,0,630,28,'lv_limestone')
        f.box(-337,-176,145,279,0,167,'silver',decor=True)
        for u in (-228,206):f.light(u,-129,145,u<0)
    if not main:return
    if key=='zcant':
        f.box(-398,-41,376,398,-11,413,'silver','refectory_z',decor=True)
        f.box(-404,-54,594,404,-38,638,'silver','refectory_z',decor=True)
        f.box(-453,-184,148,453,0,157,'silver',decor=True)
        f.box(-451,-182,143,451,-169,148,'iron',decor=True)
        for j in (-1,1):
            u=j*408
            x,y=f.pt(u,-98)
            f.box(u-32,-130,0,u+32,-66,639,'tools/toolsnodraw')
            rod(f.s,(x,y,0),(x,y,640),40,'silver',18)
            for i in range(7):
                rod(f.s,(x,y,75+84*i),(x,y,77+84*i),41,'stone',18)
        f.box(-458,-153,639,458,0,650,'silver',decor=True)
        # The silver pillars and centred bilingual sign are the EAST elevation.
        f.box(-343,-43,313,343,-9,377,'silver','refectory_bamboo',decor=True)
        for l,r in ((-a,-536),(536,a)):
            f.box(l,-63,182,r,0,614,'lv_limestone',decor=True)
            f.skin(l+97,-64,445,r-97,557,'lv_stair')
    elif key=='hc':
        f.box(-1212,-106,0,-622,0,465,'lv_limestone',decor=True)
        f.box(-1199,-108,0,-1072,0,464,'stone','refectory_slot',decor=True)
        f.box(-1161,-99,0,-634,0,142,'tools/toolsnodraw')
        f.skin(-955,-107,117,-836,428,'refectory_crabapple')
        f.box(-1261,-123,465,-603,0,477,'stone',decor=True)
        f.box(-613,-151,401,828,0,432,'stone',decor=True)
        for u in (-566,301,762):f.post(u,-108,0,401,44,'stone')
        f.box(-619,-135,371,828,-9,387,'stone',decor=True)
    else:
        f.box(-a,-163,154,a,0,199,'refectory_tile',decor=True)
        f.box(-a,-168,145,a,-153,155,'iron',decor=True)
        for q in (-1137,-831,-525,-219,219,525,831,1137):
            f.post(q,-121,0,154,55,'refectory_tile')
        f.box(899,-79,189,a,0,640,'refectory_tile',decor=True)
        f.skin(1000,-80,275,1103,555,'refectory_lilac')
        f.skin(925,-81,567,1171,615,'refectory_slot')


def clean(s,x,y,w,d):
    key=s.group
    if key=='hc':
        # The older row in dining.facets uses tapered nine-sided seats.
        # Its open bottom ring sits exactly on the end of each steel foot.
        # Close it with the original rim points after the legacy translation.
        lower={p[0]:p[3] for g,t,p,m in s.surfaces if g==key and t==2 and
               m=='blue' and tuple(q[2] for q in p)==(24,28,28,24)}
        while lower:
            end=next(iter(lower))
            rim=[]
            while end in lower:
                rim.append(end)
                end=lower.pop(end)
            if len(rim)==9 and end==rim[0]:
                s.surfaces.append((key,2,tuple(rim),'blue'))
    def keep(o):
        if o.group!=key or not getattr(o,'legacy',False):return True
        if o.part=='@facades':return False
        if key=='hc' and o.part=='hc' and o.b[2]>=394:
            if o.b[2]>=614:return False
            o.b=(*o.b[:5],408)
        if o.part=='@dining' and key=='zcant' and o.b[3]<x-910:
            a,b,z,c,e,h=o.b
            o.b=a-1034,b-68,z,c-1034,e-68,h
        return True
    s.boxes[:]=[o for o in s.boxes if keep(o)]
    if key=='zcant':
        # Move both legacy camera targets with the distinctive facade and shaft.
        for i,p in enumerate(s.points):
            label,u,v,yaw=p[:4]
            z=p[4] if len(p)>4 else 0
            if '竹园餐厅' not in label:continue
            if '南侧门廊' in label:s.points[i]=('竹园餐厅 · 东门广场',x+2560,y-335,155,z)
            if '西门与停用电梯' in label:s.points[i]=(label,x-2400,y-93,6,z)


def water(s):
    # A shallow, open-sided hot-water stand outside the north road between
    # blocks 3 and 2. The road axis at X737-738 continues beneath the eave.
    s.group,s.tier='lv_hot_z',0
    name='竹园开水房'
    x,y=xy(723,1005.9)
    f=Front(s,x,y)
    s.labels.append((name,*xy(735.5,1007)))
    s.site(name,723,1005.9,731,1008.05,154)
    s.site(name,731,1005.9,748,1008.05,137,z=126)
    f.pavement(0,-48,1200,103,'lv_terrazzo',6)
    f.box(0,0,0,384,103,154,'lv_limestone','refectory_base',top='roof')
    f.box(35,-3,7,122,1,112,'silver','lv_firedoor',decor=True)
    f.box(384,0,126,1200,103,137,'iron',top='lv_tin')
    f.box(382,-6,123,1205,0,138,'lv_tin',decor=True)
    f.skin(405,-7,117,594,144,'lv_water')
    for u in (397,565,858,1011,1191):
        f.box(u-4,5,6,u+4,13,126,'silver')
        f.box(u-4,94,6,u+4,102,126,'silver')
    for a,b in ((402,557),(865,1004),(1019,1185)):
        f.box(a,65,6,b,94,95,'silver','lv_boiler')
        f.box(a,55,25,b,65,31,'iron')
        f.light((a+b)//2,40,126,a!=865)
    f.entrance(name,951,-114)
    for key,name,l,b,r,t in (('lv_hot_h','海棠水房',271,1001.5,316,1007),
                              ('lv_hot_d','丁香开水房',212,297,231,309)):
        s.group,s.tier=key,0
        s.site(name,l,b,r,t,166)
        x,y=xy((l+r)/2,b)
        f=Front(s,x,y)
        h=(t-b)*48
        a=(r-l)*24
        f.pavement(-a,-23,a,h,'lv_terrazzo',6)
        f.box(-a,0,146,a,h,166,'stone',top='roof')
        f.box(-a,h-14,0,a,h,146,'inside')
        for j in (-1,1):
            u=j*(a-9)
            f.box(u-9,0,0,u+9,h-14,146,'lv_clay')
            l,r=(-a,-103) if j<0 else (103,a)
            f.box(l,0,0,r,18,146,'lv_clay','refectory_strip')
            f.skin(l,19,0,r,146,'refectory_strip',True)
            f.light(j*a//2,h//2,146,j==1)
        f.box(-136,-74,121,136,0,136,'silver',decor=True)
        f.skin(-102,-75,120,102,144,'lv_water')
        for u in range(-a+160,a-78,245):
            f.box(u-95,h-48,6,u+95,h-14,103,'silver','lv_boiler')
            f.box(u-100,h-58,23,u+100,h-48,30,'iron')
        f.entrance(name)


def restaurant(f,a,d,key):
    """West side of Zhuyuan, north side of Dingxiang. Two real 13-tread runs."""
    s=f.s
    offset=-a+186
    entry=offset+312
    cross=250
    def rect(l,b,r,t):
        x,y,_,X,Y,_=f.bounds(l,b,0,r,t,1)
        return x,y,X,Y
    left=entry
    right=a-24
    bounds=rect(left,20,right,d-18)
    name='竹园餐厅' if key=='zcant' else '丁香餐厅'
    l,b,r,t=rect(-a,0,a,d)
    s.shell(name,*s.uv(l,b),*s.uv(r,t),614,'stone',z=184)
    s.tier=2
    # A void over the ascending steps replaces part of the end cap.
    f.box(-a,0,184,offset,d,614,'stone')
    f.box(offset,0,184,entry,166,614,'stone')
    f.box(offset,334,184,entry,d,614,'stone')
    f.box(offset,166,395,entry,334,614,'ceiling')
    f.box(entry,0,184,a,d,206,'tile')
    for u,U in ((entry,72),(384,a)):
        f.box(u,0,394,U,d,414,'tile')
    for v,V in ((0,166),(334,d)):f.box(72,v,394,384,V,414,'tile')
    f.box(entry,0,591,a,d,614,'ceiling')
    # Exterior, back wall and return remain above the three-sided first flight.
    f.box(entry,0,206,a,20,591,'stone')
    f.box(entry,d-18,206,a,d,591,'inside')
    f.box(a-24,20,206,a,d-18,591,'inside')
    f.box(entry,18,206,entry+13,166,394,'inside')
    f.box(entry,334,206,entry+13,d-18,394,'inside')
    f.box(entry,18,414,entry+13,d-18,591,'inside')
    # Each upper floor shares the same nav rectangle. The second staircase
    # is a well within it. The first meets its exact edge.
    for n,(u,z,Z) in enumerate(((offset,0,206),(72,206,414))):
        floor=dict(bounds=bounds,z=Z,stairs=[(*f.pt(u,cross),f.ux,f.uy,156,13,24,16)],
                   _group=key,_tier=2)
        if n:floor['from_z']=206
        s.upper.append(floor)
        for i in range(13):
            l=u+24*i
            h=min(Z,z+16*(i+1))
            f.box(l,172,z,l+24,328,h,'stone',top='arena_tread')
        for v in (168,332):
            for i in range(4):
                l=u+78*i
                f.box(l,v-4,z,l+78,v+4,z+96+52*i,'sage' if key=='dxc' else 'birch')
        f.light(u+187,cross,391 if not n else 590,True)
    # Fitted dining rows along the window. A free aisle of at least 130 HU
    # links the landing to the serving hatch without crossing table envelopes.
    for z in (206,414):
        for j in range(3):
            u=left+round((right-left)*j/3)
            U=left+round((right-left)*(j+1)/3)
            f.skin(u+27,21,z+42,U-18,z+141,'refectory_strip',True)
            f.box(u+17,20,z,u+28,48,z+171,'stone' if key=='dxc' else 'wood',decor=True)
        # Keep the stairwell free on the window side too. A continuous row
        # opposite the stringer left three dead pockets between the tables.
        count=2 if key=='zcant' else 4
        seats=[lo+round(i*(hi-lo)/(count-1)) for lo,hi in
               ((left+145,-88),(528,right-72)) for i in range(count)]
        for j,u in enumerate(seats):
            integrated(f,u,93,key,z,j)
            if not j%2:
                f.light(u,114,z+177,z!=206 or j!=4)
        m=('stall_night' if key=='zcant' else 'stall_dxc2') if z==206 else 'lv_top_'+key
        station(f,round((left+right)/2),d-19,z,850 if key=='zcant' else 1150,m)
        f.box(right-82,176,z,right-19,285,z+131,'silver','vending')
        f.light(right-189,316,z+177)
        for u in (left+187,right-232):
            f.box(u-6,d-96,z+171,u+6,d-26,z+177,'silver',decor=True)
    s.look(name+' · 三层西侧' if key=='zcant' else name+' · 三层北侧',
           *s.uv(*f.pt(right-187,266)),90 if key=='zcant' else 0,414)
    s.look(name+' · 二层楼梯口',*s.uv(*f.pt(entry+107,cross)),-90 if key=='zcant' else 180,206)
    s.tier=0


def curved_corner(s,x,y,A,B,j):
    """Glazed corners at the south forecourt, outside the working dining room."""
    radius=237 if j>0 else 202
    ox=x+j*(A-98)
    oy=y-B+98
    def pt(i,r,z):
        t=math.pi*i/16
        return ox+j*round(r*math.cos(t)),oy-round(r*math.sin(t)),z
    def face(poly,m):
        s.facet(poly if j>0 else poly[::-1],m)
    for i in range(8):
        for z,h,m in ((6,34,'lv_clay'),(34,157,'lv_wave'),(157,209,'lv_clay'),
                      (209,342,'lv_wave'),(342,396,'lv_clay'),(396,426,'stone')):
            face((pt(i,radius,z),pt(i+1,radius,z),pt(i+1,radius,h),pt(i,radius,h)),m)
        for z,m,top in ((427,'roof',True),(6,'stone',False)):
            tri=((ox,oy,z),pt(i,radius,z),pt(i+1,radius,z))
            face(tri if top else tri[::-1],m)
        p,q,_=pt(i,radius+3,6)
        visual(s,p-3,q-3,6,p+3,q+3,427,'silver')
    for i,k in ((0,1 if j>0 else 0),(8,2)):
        a,b,_=pt(i,radius,0)
        # Return the metal and glass rim into the existing wall on either end.
        f=Front(s,a,b,k)
        lo,hi=sorted((0,211*j))
        if k==2:lo,hi=sorted((0,-211*j))
        f.box(lo,0,0,hi,radius-98,426,'lv_clay','refectory_strip',top='roof',decor=True)
        for z in (157,341,398):
            f.box(lo,-5,z,hi,3,z+17,'stone',decor=True)
        # Cover each flat return up to its exposed face. Keep the skin
        # independent so the fascia's UV fit and edge trim stay fixed.
        from source import HIDE
        s.box(*f.bounds(lo,0,0,hi,radius-98,426),HIDE,structural=True)
    # The former rectangular approximation left gaps up to 29 HU deep
    # beside the turn. Use exactly the same eight chords as the glass.
    from .planar import shaped
    for i in range(8):
        pts=[pt(n,r,0)[:2] for n,r in ((i,radius),(i+1,radius),(i+1,60),(i,60))]
        shaped(s,pts[::-1] if j>0 else pts,0,426)
    u,v=x+j*A,y-B
    if j>0:
        # Light open brise-soleil over the curved plaza facade.
        for i in (-256,-71,117):
            visual(s,u+i-4,v-191,337,u+i+4,v+152,344,'silver')
        for i in (-188,-13,147):
            visual(s,u-262,v+i-4,344,u+134,v+i+4,351,'silver')


def roof(s,key,x,y,A,B):
    h=410 if key=='hc' else 614
    visual(s,x-A-18,y-B-18,h,x+A+18,y+B+18,h+17,'stone',
           sides={5:'lv_limestone' if key=='hc' else 'roof'})
    if key=='hc':
        # The school GIS depicts a recessed rectangular third-storey ring.
        # Nothing is known about its programme. Do not duplicate the food mall.
        for l,b,r,t in ((-529,-934,529,-494),(-529,494,529,746),
                        (-529,746,-242,934),(241,746,529,934),
                        (-529,-494,-241,494),(241,-494,529,494)):
            s.site('海棠餐厅',*s.uv(x+l,y+b),*s.uv(x+r,y+t),590,z=427)
            visual(s,x+l,y+b,427,x+r,y+t,589,'lv_clay')
            visual(s,x+l-4,y+b-4,589,x+r+4,y+t+4,604,'stone',sides={5:'lv_limestone'})
        for j in (-1,1):
            curved_corner(s,x,y,A,B,j)
            f=Front(s,x+j*241,y,0 if j>0 else 1)
            for i in range(-2,3):f.skin(177*i-50,-1,461,177*i+50,566,'lv_stair')
            f=Front(s,x,y+j*494,2 if j>0 else 3)
            f.skin(-196,-1,464,196,563,'refectory_strip')
            f=Front(s,x,y+j*934,3 if j>0 else 2)
            for i in range(-3,4):
                if j>0 and abs(i)<2:continue
                f.skin(136*i-33,-1,466,136*i+33,534,'lv_stair')
            f=Front(s,x+j*529,y,1 if j>0 else 0)
            for i in range(-6,7):f.skin(136*i-33,-1,466,136*i+33,534,'lv_stair')
        visual(s,x-239,y-491,427,x+239,y+491,429,'lv_terrazzo')
        for j in (-1,1):
            visual(s,x-237,y+j*466-3,429,x+237,y+j*466+3,433,'lv_vent')
            f=Front(s,x+j*(A+14),y,1 if j>0 else 0)
            f.box(-B+174,0,425,B-37,9,448,'lv_clay',top='plaster',decor=True)
            g=Front(s,x,y+j*(B+12),3 if j>0 else 2)
            g.box(-A+160,0,425,A-160,9,448,'lv_clay',top='plaster',decor=True)
    elif key=='zcant':
        visual(s,x-829,y-483,634,x+1095,y+373,655,'stone',sides={5:'silver'})
        visual(s,x-829,y+264,655,x+569,y+429,731,'lv_limestone',sides={5:'red'})
        for j in range(16):
            u=x-783+j*85
            visual(s,u,y-502,655,u+49,y-153,689,'silver',sides={5:'glazing'})
        visual(s,x+939,y-822,634,x+1341,y+824,707,'lv_limestone')
    else:
        visual(s,x-897,y-732,634,x-427,y+267,718,'stone',sides={2:'refectory_base',5:'blue'},mode='fit')
        visual(s,x-1095,y-791,634,x-812,y-353,768,'lv_limestone',sides={1:'lv_stair'},mode='fit')


def ground(s,key,x,y,A,B):
    # Roof and occupied side extensions. The old exposed steps at Zhuyuan
    # now rise through a two-storey entrance gallery, with no change in run.
    if key=='zcant':
        restaurant(Front(s,x-A,y,0),B,564,key)
        L,R,D,T=-1380,A,-B,B
        left,right,low,high=-911,911,-540,540
    elif key=='dxc':
        restaurant(Front(s,x,y+B,3),A,586,key)
        L,R,D,T=-A,A,-B,662
        left,right,low,high=-911,911,-517,517
    else:
        L,R,D,T=-A,A,-B,B
        left,right,low,high=-489,489,-688,688
    for l,b,r,t in ((L,D,R,low),(L,high,R,T),(L,low,left,high),(right,low,R,high)):
        base=395 if key=='zcant' and (l==right or r==left) else 184
        s.box(x+l,y+b,base,x+r,y+t,410 if key=='hc' else 614,'stone',sides={4:'ceiling'},structural=True)
    if key=='zcant':
        s.box(x+1476,y-540,184,x+A,y+540,395,'stone',sides={4:'ceiling'},structural=True)
    roof(s,key,x,y,A,B)
    s.tier=1
    if key=='zcant':
        f=Front(s,x,y+B,2)
        station(f,697,-35,6,671,'lv_ground_z')
        for j in (-1,1):
            g=Front(s,x,y+B*j,2 if j>0 else 3)
            for i,u in enumerate((-1044,-788,-491,-264,350,585,807,1054,1310)):
                if j>0 and 200<u<1120:continue
                integrated(g,u,-156,key,6,i)
            for u in (-1097,-440,414,1141):
                g.light(u,-232,184,u!=-1097)
                g.post(u,-267,6,184,27,'birch')
                g.box(u-10,-297,171,u+10,-56,182,'wood',decor=True)
            for u in (277,412,546,680):
                integrated(Front(s,x+1658,y,1),j*u,4,key,6,u)
        s.look('竹园餐厅 · 东门银柱',711,861,149)
        s.look('竹园餐厅 · 西梯',625,867,21)
        s.look('竹园餐厅 · 民族餐厅楼梯',617,889,-38)
    elif key=='hc':
        for j in (-1,1):
            g=Front(s,x,y+B*j,2 if j>0 else 3)
            if j<0:station(g,502,-39,6,501,'lv_ground_h')
            for i,u in enumerate((-715,-513,-321,313,514,728)):
                for v in (-316,-536):
                    integrated(g,u,v,key,6,i+(v==-316))
            for u in (-832,-399,389,843):
                g.post(u,-426,6,184,32,'lv_clay')
                g.box(u-14,-706,160,u+14,-60,176,'iron',decor=True)
                g.light(u,-560,160,u!=-832)
            for k in (-1,1):
                f=Front(s,x+A*k,y,1 if k>0 else 0)
                f.light(260*j,212,184)
                for v in (396,659):integrated(f,j*v,151,key,6,v)
        s.look('海棠餐厅 · 东门',329,945,136)
        s.look('海棠餐厅 · 南广场',297,908,97)
    else:
        f=Front(s,x,y-B,3)
        station(f,658,-48,6,722,'lv_ground_d')
        for i,u in enumerate((-934,-744,-540,-330,328,551,751,942)):
            for v in (-275,-468):integrated(f,u,v,key,6,i)
        for u in (-1001,-645,-283,261,640,1014):
            f.post(u,-371,6,184,34,'lv_limestone')
            f.box(u-162,-385,167,u+162,-358,180,'silver',decor=True)
            f.light(u,-369,166,u!=640)
        for j in (-1,1):
            g=Front(s,x+A*j,y,1 if j>0 else 0)
            for v in (-388,-235,250,416):
                g.light(v,149,184,v!=250)
                integrated(g,v,103,key,6,v)
        s.look('丁香餐厅 · 南柱廊',252,319,104)
        s.look('丁香餐厅 · 北侧楼梯',270,374,167)
    s.tier=0


def build(s):
    for key,title,A,B in (('hc','海棠餐厅',1032,1752),('zcant','竹园餐厅',1944,936),('dxc','丁香餐厅',1272,1248)):
        s.group,s.tier=key,0
        x,y,w,d=s.cores[key]
        cap=410 if key=='hc' else 614
        s.shell(title,*s.uv(x-w//2,y-d//2),*s.uv(x+w//2,y+d//2),cap,'faculty')
        s.adjust(key,clean)
        a,c=w//2,d//2
        for j in (-1,1):
            for l,b,r,t in ((-A,min(j*B,j*c),A,max(j*B,j*c)),(min(j*A,j*a),-c,max(j*A,j*a),c)):
                s.site(title,*s.uv(x+l,y+b),*s.uv(x+r,y+t),cap)
                s.pave(x+l,y+b,0,x+r,y+t,6,'lv_terrazzo')
            if key!='hc':roof_box(s,x+j*round(A*.69),y+j*round(B*.7),631,288,148,111)
        for side,xx,yy,suffix in ((0,x-A,y,'西'),(1,x+A,y,'东'),(2,x,y-B,'南'),(3,x,y+B,'北')):
            f=Front(s,xx,yy,side)
            a=B if side<2 else A
            main=side==(2 if key=='dxc' else 1)
            frontage(f,a,key)
            f.entrance(title+suffix+'门',0,-258)
            outer(f,a,key,main)
        # Service, seating and circulation across the new public ground-floor area.
        ground(s,key,x,y,A,B)
    water(s)
