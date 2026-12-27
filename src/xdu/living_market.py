"""New and old shopping streets. The ramp and parcel shop belong to the east."""
import math
from .living import Front,visual


def dining_set(f,u,v,n=0):
    """One cluster, deliberately kept away from the service and walking lines."""
    x,y=f.pt(u,v)
    f.s.prop('folding','models/props_interiors/table_folding.mdl',x,y,6,f.yaw)
    f.box(u-45,v-46,6,u+45,v+46,36,'tools/toolsnodraw')
    f.box(u-45,v-19,36,u+45,v+19,38,'birch' if n%2 else 'paper',decor=True)
    for j in (-1,1):
        for k in (-1,1):
            t=(n*7+j*3+k*5)%9
            if t==0:continue
            f.prop(u+21*k,v+36*j,6,'chair',0 if n%3==0 else 2,90+j*90+t*3-12)
    if n%2:
        f.s.prop('plate','models/props_fairgrounds/garbage_paper_plate.mdl',*f.pt(u-21,v+7),38,28)
        f.s.prop('can','models/props_junk/garbage_sodacan01a.mdl',*f.pt(u+21,v-6),38,12)
    elif n%4==2:f.prop(u+24,v-5,38,'mug')


def awning(f,l,r,m='lv_awning'):
    p=tuple((*f.pt(a,b),z) for a,b,z in ((l,-86,117),(l,-2,144),(r,-2,144),(r,-86,117)))
    f.s.facet(p,m)
    f.s.facet(p[::-1],'iron')
    f.box(l,-87,108,r,-83,117,m,decor=True)
    for i in (l+6,r-6):
        f.box(i-3,-84,111,i+3,3,115,'iron',decor=True)


def shop(f,span,depth,idx):
    """Independent street entry and a second door opening to the axial arcade."""
    a=span//2
    for u,U in ((-a,-81),(81,a)):
        f.box(u,0,6,U,13,126,'iron','lv_entry')
        f.skin(u,14,6,U,126,'lv_entry',True)
        f.box(u,depth-14,6,U,depth,126,'iron','lv_entry')
        f.skin(u,depth+1,6,U,126,'lv_entry',True)
    f.box(-a,0,126,a,14,180,'iron')
    f.box(-a,depth-14,126,a,depth,180,'iron')
    f.box(-a,-14,136,a,0,179,'silver','lv_shop'+str(idx),decor=True)
    f.skin(-a,depth+1,131,a,177,'lv_shop'+str(idx),True)
    for u in (-a+9,a-9):
        f.box(u-9,13,6,u+9,depth-14,180,'inside')
        f.box(u-10,-36,0,u+10,0,180,'stone')
    side={0:3,1:2}[f.f]
    # Counter, order boards, pickup desk and front window tables.
    p=depth//2
    f.box(-a+24,p-107,6,-a+70,p+112,49,'silver','counter',side=side)
    f.box(-a+20,p-112,49,-a+75,p+118,53,'wood',decor=True)
    menu=('diner_0','diner_1','diner_2','lv_menu3','diner_3','diner_4','lv_menu6','lv_menu7')[idx]
    f.box(-a+22,p-105,94,-a+28,p+111,156,'iron',menu,side=side,decor=True)
    f.prop(-a+45,p-53,53,'monitor',turn=-90)
    f.prop(-a+42,p+37,53,'mug')
    f.prop(-a+42,p+60,53,'mug')
    for j in (-1,1):
        dining_set(f,a-91,p+j*104,idx+j)
        f.light(0,p+j*130,179,j<0 or idx%3!=0)
    if a>313:
        f.bench(-a+112,depth-39,6)
        f.box(a-92,38,6,a-26,84,133,'silver','vending')
        f.s.prop('mop','models/props_unique/mopbucket01.mdl',*f.pt(a-108,49),6,14*idx)
    if idx%3:awning(f,-a+17,a-17,'lv_awning' if idx%2 else 'lv_shade')


def round_roof(s,x,y,z):
    """Low circular roof monitor on the south part of the western street."""
    n=24
    def point(i,r,h):
        t=i*math.tau/n
        return x+round(r*math.cos(t),4),y+round(r*math.sin(t),4),z+h
    for i in range(n):
        for r,h,R,H,col in ((214,0,214,70,'glazing' if i%3 else 'silver'),
                            (214,70,236,81,'plaster'),(236,81,236,100,'plaster'),
                            (236,100,59,108,'silver')):
            s.facet((point(i,r,h),point(i,R,H),point(i+1,R,H),point(i+1,r,h)),col)
        s.facet(((x,y,z+108),point(i+1,59,108),point(i,59,108)),'glazing')


def upper_strip(f,a,z,H,west):
    # Recessed dark band between two lintels. Cladding is deliberately broken
    # up at both floor lines and by the larger vertical fire escape piers.
    count=max(1,round(2*a/596))
    for k in range(count):
        u=-a+round(2*a*k/count)
        U=-a+round(2*a*(k+1)/count)
        f.skin(u+11,-2,z+35,U-11,H-65,'refectory_strip')
        f.box(u+1,-19,z,u+23,0,H,'silver' if west else 'stone',decor=True)
    for low in (z,H-56,H-19):
        f.box(-a,-32,low,a,0,low+15,'stone',decor=True)


def extension(s,key,edge,sign):
    x,y,w,d=s.cores[key]
    west=key=='zc'
    title='新综合楼' if west else '老综合楼'
    half={(True,1):648,(True,-1):696,(False,1):648,(False,-1):672}[west,sign]
    H=414
    outer=round(edge*48)
    back=y+sign*1596
    b,t=sorted((outer,back))
    length=t-b
    s.site(title,*s.uv(x-half,b),*s.uv(x+half,t),H)
    s.site(title,*s.uv(x-648,min(back,y+sign*1470)),*s.uv(x+648,max(back,y+sign*1470)),H,z=220)
    s.pave(x-half,b,0,x+half,t,6,'lv_terrazzo')
    s.pave(x-106,min(back,y+sign*1470),0,x+106,max(back,y+sign*1470),6,'lv_terrazzo')
    recess=west and sign>0
    if recess:
        # Open stage above the north-east shops. Keep the shop ceiling and
        # door intact. The roof volume stops either side of the stepped court.
        s.box(x-half,b,180,x+half,t,206,'plaster',sides={4:'ceiling'},structural=True)
        for l,v,r,V in ((-half,0,half,106),(-half,716,half,length),(-half,106,-95,716)):
            s.box(x+l,b+v,206,x+r,b+V,H,'lv_limestone',structural=True)
            visual(s,x+l,b+v,H,x+r,b+V,H+20,'stone',sides={5:'roof'})
        f=Front(s,x-95,b+411,1)
        f.box(-306,-18,206,306,0,393,'iron','refectory_base',decor=True)
        for i in (-1,1):
            f.skin(i*144-54,-19,211,i*144+54,345,'lv_entry')
        f.box(-305,-113,206,305,-18,211,'lv_terrazzo',decor=True)
        for i in range(12):
            left=113+35*i
            a=201+i*7
            f.box(-a,-left-35,206,a,-left,223+i*16,'stone',top='arena_tread')
        for i in (-1,1):
            for k in range(3):
                u=(235+k*28)*i
                f.box(u-12,-253-140*k,206,u+12,-113-140*k,306+k*64,'lv_limestone')
        f.box(-305,-743,206,305,-533,399,'stone',top='roof')
    else:
        s.box(x-half,b,180,x+half,t,H,'plaster',sides={4:'ceiling'},structural=True)
        visual(s,x-half-15,b-14,H,x+half+15,t+14,H+20,'stone',sides={5:'roof'})
    # Suppress the old end sign where covered by the new canopy, leave the
    # old load-bearing lintel intact. The north parcel stair stays unchanged.
    s.box(x-644,min(back,y+sign*1470),222,x+644,max(back,y+sign*1470),H,'stone',structural=True)
    face=Front(s,x,outer,3 if sign>0 else 2)
    face.entrance(title+('北门' if sign>0 else '南门'),0,-218)
    for u,U in ((-half,-105),(105,half)):
        face.box(u,0,6,U,18,180,'stone','refectory_base')
        face.skin(u,19,6,U,155,'refectory_base',True)
    face.box(-105,0,138,105,18,180,'silver')
    face.box(-226,-143,130,226,0,144,'iron',decor=True)
    face.light(0,-74,130)
    face.box(-135,-148,128,135,-141,174,'iron','name_'+key,decor=True)
    upper_strip(face,half,180,H,west)
    for j in (-1,1):
        # Outer service wall closes the end of each side shop, with a clear
        # central lane shared by the extension and the old longitudinal aisle.
        s.box(*face.bounds(*((-half,length-18,6,-105,length,180) if j<0 else
                              (105,length-18,6,half,length,180))),'inside',structural=True)
        fside=1 if j>0 else 0
        start=b+716 if recess and j>0 else b
        upper_strip(Front(s,x+j*half,(t+start)//2,fside),(t-start)//2,180,H,west)
        count=3 if sign>0 else 1
        for i in range(count):
            low=b+18+round((length-36)*i/count)
            high=b+18+round((length-36)*(i+1)/count)
            idx=(0 if west else 4)+((i+(j>0)*2) if sign>0 else (2+(j<0)))%4
            f=Front(s,x+j*half,(low+high)//2,fside)
            shop(f,high-low,half-112,idx)
            if i==count//2:
                f.entrance(title+('北段' if sign>0 else '南段')+('西排' if j<0 else '东排'),0,-116)
    for i in range(round(length/342)):
        face.light(0,159+i*342,180,i%3!=1)
    if not west and sign<0:
        # Deep, offset portal frame on the garden side of the old mall.
        for u in (248,529):
            face.box(u-31,-131,0,u+31,0,H+80,'stone')
        face.box(214,-145,H,564,190,H+83,'plaster',decor=True)


def cleanup(s,x,y,w,d):
    key=s.group
    old=570 if key=='zc' else 560
    # Preserve the second floor of the northern parcel shop. The original
    # filler above its ceiling gave both malls an extra full-width storey.
    for o in s.boxes:
        if o.group!=key or not getattr(o,'legacy',False):continue
        a,b,z,r,t,h=o.b
        if getattr(o,'part','')=='@facades' and 'xdu/brick' in o.mats:
            o.mats=['xdu/lv_clay' if m=='xdu/brick' else m for m in o.mats]
        if h<old-29:continue
        if z not in (old,old-29,394,217,184):continue
        o.b=(a,b,z if z<old-29 else z-old+414,r,t,h-old+414)
        if 'xdu/faculty' in o.mats:o.mats=['xdu/lv_limestone' if v=='xdu/faculty' else v for v in o.mats]
    s.boxes[:]=[o for o in s.boxes if not (o.group==key and getattr(o,'legacy',False)
                  and abs((o.b[1]+o.b[4])/2-y)>1540 and ('xdu/name_'+key) in o.mats)]
    if key=='dc':
        # Leave the original two stair voids and upper floor completely alone.
        # At grade the route around them used to be only 56 HU on both sides.
        # Widen the parcel-side bypass and move the racks with its partition.
        for o in s.boxes:
            if o.group!=key or getattr(o,'part','')!='dc':continue
            a,b,z,r,t,h=o.b
            if z>=184 or b<y+80:continue
            if (a-x,r-x)==(144,312):
                o.b=(a+52,b,z,r,t,h)
            elif (a-x,r-x) in ((136,152),(130,136),(158,212),(262,352),(266,354)):
                o.b=(a+52,b,z,r+52,t,h)
            elif (a-x,b-y,z)==(383,648,49) and 'xdu/parcel_label' in o.mats:
                # Push a smaller packet onto its neighbour to make room
                # for the weighing pad, without enlarging the counter.
                o.b=(x+334,y+655,68,x+373,y+684,79)
        s.tier=2
        f=Front(s,x,y)
        f.box(385,647,49,427,682,55,'iron','lv_scale',decor=True)
        f.box(385,648,55,427,682,57,'silver',decor=True)
        f.box(390,670,57,414,681,58,'paper',decor=True)
        f.box(442,648,82,460,676,83,'paper',decor=True,top='parcel_label')
        s.tier=0
        # The former sandbags occupied the pickup counter on the southern wing.
        s.boxes[:]=[o for o in s.boxes if not (o.group==key and getattr(o,'part','')=='@atmosphere'
                       and abs(o.b[1]-y+1660)<32)]
        s.props[:]=[p for p in s.props if not (p.get('_group')==key and p.get('_legacy')
                      and p['kind'] in ('sandbag','bag') and abs(p['origin'][1]-y+1660)<32)]


def terrace(s,key,x,y):
    """GIS roof landmarks, from the ceremonial plaza towards the north gate."""
    f=Front(s,x,y)
    def bed(u,v,U,V):
        f.box(u,v,434,U,V,451,'stone',top='grass',decor=True)
        for a in (u,U-8):f.box(a,v,451,a+8,V,466,'plaster',decor=True)
        for a in (v,V-8):f.box(u,a,451,U,a+8,466,'plaster',decor=True)
    def pent(u,v,U,V,h,mat='roof'):
        f.box(u,v,432,U,V,h,'lv_limestone',top=mat,decor=True)
        f.box(u-11,v-11,h,U+11,V+11,h+12,'stone',top=mat,decor=True)
        for a,side in ((u,0),(U,1)):
            g=Front(s,x+a,y+(v+V)//2,side)
            half=(V-v)//2
            n=max(1,round((V-v)/555))
            for i in range(n):
                l=-half+round(i*2*half/n)
                r=-half+round((i+1)*2*half/n)
                g.skin(l+27,-2,459,r-27,h-29,'refectory_strip')
    if key=='zc':
        round_roof(s,x-176,y-1804,434)
        # Long grey ridge on the outside edge, a short glass atrium over
        # the internal street, and the compact blue north roof.
        pent(-607,-1158,-254,2514,577)
        pent(-126,267,583,1005,582)
        pent(-332,2621,220,3231,563,'lv_tin')
        bed(-386,-1541,345,-1207)
        bed(-201,-1203,539,-911)
        bed(-185,-812,357,-127)
        bed(-184,-111,563,212)
        f.box(-396,-1684,432,-358,-1506,465,'stone',decor=True)
        f.box(-161,1090,433,-140,2416,484,'lv_limestone',decor=True)
        for v in (1697,2303):
            f.box(-121,v,432,641,v+10,477,'plaster',decor=True)
        for k in range(6):
            f.box(37,-1321+k*55,471,299,-1267+k*55,482,
                  'lv_tin' if k%2 else 'plaster',decor=True)
    else:
        # The older roof has a deep semicircular notch facing the green
        # island. The raised terrace follows that arc, leaving the centre low.
        pent(260,-2201,601,-462,559)
        pent(27,-433,572,373,538)
        pent(93,455,573,1054,565,'lv_tin')
        pent(321,1135,613,2529,563)
        pent(-287,2644,582,3453,602)
        bed(-591,-2071,-357,-1345)
        bed(-347,-2087,171,-1614)
        bed(-567,-564,-221,-156)
        bed(-548,1065,-232,1313)
        bed(-548,2237,-212,2567)
        def rim(i,z):
            a=math.pi*i/16
            return (x-534+round(448*math.sin(a)),y+1775-round(448*math.cos(a)),z)
        for i in range(16):
            a,b,z=rim(i,554)
            c,d,_=rim(i+1,554)
            s.facet(((a,b,433),(c,d,433),(c,d,z),(a,b,z)),'lv_wave')
            s.facet(((a,b,z),(c,d,z),(x+184,d,z),(x+184,b,z)),'roof')
            s.facet(((a,b,z),(c,d,z),(c,d,581),(a,b,581)),'lv_limestone')
            s.facet(((a,b,581),(c,d,581),(c+11,d,581),(a+11,b,581)),'plaster')
        for v in (1327,2223):f.box(-534,v-8,432,184,v+8,579,'lv_limestone',decor=True)
        f.box(167,1327,432,184,2223,578,'lv_limestone',decor=True)
        for j in (-1,1):
            p=tuple((x+a,y+b,z) for a,b,z in
                    ((-327,-1284,570),(-327,-1284+277*j,434),(116,-1035+277*j,434),(116,-1035,570)))
            s.facet(p if j>0 else p[::-1],'lv_wave')
        for a,b in ((-327,-1284),(116,-1035)):
            tri=((x+a,y+b-277,434),(x+a,y+b,570),(x+a,y+b+277,434))
            s.facet(tri if a>0 else tri[::-1],'lv_limestone')
    for sign in (-1,1):
        g=Front(s,x+sign*650,y,1 if sign>0 else 0)
        # The eastern mall's north half is a real room with ordinary windows.
        for j in (-1,1):
            if key=='dc' and sign*j>0:continue
            for mid in (222,690,1150):
                a=j*mid
                g.skin(a-166,-3,231,a+166,343,'refectory_strip')
        for u in (-360,360):g.skin(u-60,-4,196,u+60,363,'lv_stair')


def build(s):
    for key,south,north in (('zc',857,974),('dc',855,976)):
        s.group,s.tier=key,0
        x,y,w,d=s.cores[key]
        name='新综合楼' if key=='zc' else '老综合楼'
        s.shell(name,*s.uv(x-w//2,y-d//2),*s.uv(x+w//2,y+d//2),432,'lv_limestone')
        terrace(s,key,x,y)
        s.adjust(key,cleanup)
        for sign in (-1,1):
            extension(s,key,north if sign>0 else south,sign)
            f=Front(s,x+sign*661,y,1 if sign>0 else 0)
            f.entrance(name+('东穿堂' if sign>0 else '西穿堂'),0,-258)
            f.box(-161,-148,145,161,0,163,'iron',decor=True)
            f.light(0,-69,145)
            for j in (-1,1):
                for k in range(3):
                    mid=j*(341+435*k)
                    if (j+k+(key=='dc'))%3:
                        awning(f,mid-200,mid+200,'lv_awning' if k==0 else 'lv_shade')
                    f.box(mid-210,-31,0,mid-187,0,177,'stone')
                f.box(*((122,-40,171,1439,2,180) if j>0 else (-1439,-40,171,-122,2,180)),'iron',decor=True)
        s.look(name+' · 穿街',*s.uv(x+(1064 if key=='zc' else -1036),y-213),151 if key=='zc' else 29)
        s.look(name+' · 北段内街',*s.uv(x+33,y+1947),82)
