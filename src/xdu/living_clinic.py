"""Southern outpatient entrance, stepped roof and the older rear court.

The heights are scaled from the completion aerial, not a claim about
individual wards, bed locations or the original clinic floor plan.
"""
from .living import Front,visual,xy,roof_box
from .living_halls import planter


def trim(s,x,y,w,d):
    def obsolete(o):
        if o.group!='hospital' or not getattr(o,'legacy',False):return False
        if o.part in ('hospital','@facades') and o.b[2]>=154:return True
        return 'xdu/name_hospital' in o.mats
    s.boxes[:]=[o for o in s.boxes if not obsolete(o)]


def solar(s,x,y,z):
    for i in range(3):
        v=y+i*134
        for j in range(4):
            a=x+94*j
            pts=((a,v,z),(a,v+107,z+46),(a+92,v+107,z+46),(a+92,v,z))
            s.facet(pts,'lv_pv')
            s.facet(pts[::-1],'iron')
            visual(s,a+4,v+95,z-6,a+10,v+102,z+45,'silver')


def _outpatient(s):
    s.group = 'lv_former_hospital'
    name = '门诊部'
    s.labels.append((name, *xy(922.5, 992.5)))
    # The west return is shorter on the south. Keep the south shutter,
    # east facade and north lane in place. Use a single continuous roof
    # over the east range, with the two return caps abutting it.
    for l,b,r,t,west in ((927,979,936,1006,False),
                         (909,998,927,1006,True),
                         (914,979,927,987,True)):
        s.block(name,l,b,r,t,313,'lv_clay')
        visual(s,l*48-10,b*48-10,313,r*48+(-10 if west else 10),t*48+10,330,
               'stone',sides={5:'lv_limestone'})

    # Each pair describes one exposed wall only. Upper windows are set
    # into light masonry, separate lower lights into a red brick dado.
    for u,v,side,n,bays in (
        (936,979,1,27,12),(936,1006,3,27,12),(909,1006,0,8,3),
        (909,998,2,18,8),(927,998,0,11,5),(927,987,3,13,5),
        (914,987,0,8,3),(914,979,2,22,10)):
        f=Front(s,*xy(u,v),side)
        w=n*48
        f.box(0,-8,146,w,0,155,'stone',decor=True)
        runs=max(1,round(bays/4))
        for i in range(runs):
            a,b=(round(k*w/runs) for k in (i,i+1))
            f.skin(a,-1,155,b,313,'lv_clinic_band')
        # Floor-level window trim is not needed across the district.
        s.tier=1
        for i in range(bays):
            x=round((i+.5)*w/bays)
            if v==979 and side==2 and abs(x-432)<152:
                continue
            f.skin(x-23,-1,36,x+23,121,'lv_stair')
        s.tier=0
    f=Front(s,*xy(923,979))
    f.box(-110,-18,0,110,0,129,'iron','shutters')
    f.box(-141,-101,129,141,0,143,'stone')
    f.skin(-79,-102,124,79,151,'lv_outpatient')
    f.light(0,-46,129,False)


def _substation(s):
    s.group='lv_utility2'
    name='2号变电所'
    s.labels.append((name,*xy(894.5,992)))
    # Two low brick wings with a through canopy. The blue part occupies
    # the slot between them, rather than a new freestanding shed.
    for b,t in ((979.5,986.5),(993,1008)):
        s.block(name,890,b,899,t,152,'lv_clay')
        f=Front(s,*xy(899,(b+t)/2),1)
        half=round(24*(t-b))
        if t>993:
            for i in range(-2,3):
                f.skin(i*118-23,-2,47,i*118+23,115,'lv_stair')
        f.box(-half,-6,0,half,0,18,'stone',decor=True)
        f.box(-half,-8,152,half,440,163,'stone',top='roof',decor=True)
    s.block(name,890,986.5,899,993,148,'iron',z=138,roof='lv_tin')
    for v in (986.8,992.7):
        for u in (891.5,898.5):
            p,q=xy(u,v)
            s.box(p-9,q-9,0,p+9,q+9,138,'stone',structural=True)
    f=Front(s,*xy(899,989.75),1)
    f.box(-156,-32,134,156,0,151,'iron',top='lv_tin',decor=True)
    f.skin(-77,-33,125,77,155,'lv_electrical')


def _annexes(s):
    # GIS shows an arched blue roof, two offset strips with different
    # roofing, then a longer strip turning south next to the east wall.
    # The campus boundary here is compressed. Retain the gap for the
    # x=958 service lane and end the vault clear of the return path.
    s.group='lv_ne_annex'
    name='蓝顶附房'
    s.tier=1
    o=s.block(name,943,991,952,1002,138,'lv_tin',roof='lv_tin')
    l,b,_,r,t,h=o.b
    ribs=[(b+i*88,h+z) for i,z in enumerate((0,43,66,74,66,43,0))]
    for (v,z),(V,Z) in zip(ribs,ribs[1:]):
        s.facet(((l,v,z),(l,V,Z),(r,V,Z),(r,v,z)),'so_blue_roof')
        cap=[(l,v,h),(l,V,h),(l,V,Z),(l,v,z)]
        if z==h:cap.pop()
        if Z==h:cap.pop(2)
        s.facet(cap,'lv_tin')
        s.facet([(r,y,a) for x,y,a in reversed(cap)],'lv_tin')
    s.tier=0
    # A pair of grey and blue runs faces south. The east-wall runs face
    # back towards the campus. Only the low shed at the knee is shorter.
    for l,b,r,t,h,face,roof in (
        (966,1005,978,1011,137,2,'silver'),
        (978,1005,990,1011,137,2,'so_blue_roof'),
        (965,995,973,1001,132,2,'silver'),
        (973,995,981,1001,132,2,'so_blue_roof'),
        (989,963,997,981,135,0,'lv_tin'),
        (990,981,997,987,128,0,'lv_tin'),
        (989,987,997,1004,135,0,'lv_tin'),
        (988,941,994,950,128,0,'lv_tin'),
        (987,953,994,959,128,2,'so_blue_roof')):
        o=s.block(name,l,b,r,t,h,'lv_limestone',roof=roof)
        a,c,_,A,C,_=o.b
        f=Front(s,a,c if face==2 else C,face)
        w,d=(A-a,C-c) if face==2 else (C-c,A-a)
        # Keep the eaves between the two flashes at changes in height.
        f.box(0,-7,h,w,d+7,h+8,'iron',top=roof,decor=True)
        count=max(2,round(w/137))
        for i in range(count):
            mid=round(w*(i+.5)/count)
            f.skin(mid-34,-2,38,mid+34,101,'lv_stair')


def rear(s):
    # Separate unnamed outbuildings from the clinic and transformer station.
    previous=s.group,s.tier
    s.tier=0
    _outpatient(s)
    _substation(s)
    _annexes(s)
    s.group,s.tier=previous


def parking(s):
    """Permeable paving and stationary bays, either side of the hospital walk."""
    s.group,s.tier='lv_clinic_parking',1
    for u,n,used in ((905.7,6,(0,3)),(939.5,5,(1,4))):
        x,y=xy(u,924)
        w=124*n
        f=Front(s,x,y)
        f.pavement(0,-32,w,305,'lv_grassgrid',7)
        for i in range(n+1):
            a=i*124
            f.box(a,-9,7,a+3,271,8,'paper',decor=True)
            if i==n:break
            for j in (20,70):f.box(a+j,248,7,a+j+34,256,14,'iron',decor=True)
            if i not in used:continue
            model='cara_95sedan' if i%2 else 'cara_82hatchback'
            yaw=90 if i in (0,1) else 270
            cx=x+a+62
            for suffix,kind in (('','car'),('_glass','glass')):
                s.prop(kind,'models/props_vehicles/'+model+suffix+'.mdl',cx,y+125,9,yaw)
            h,a=(108,44) if i%2 else (83,38)
            s.box(cx-a,y+125-h,7,cx+a,y+125+h,68,'tools/toolsnodraw',structural=True)
        f.box(0,271,7,w,276,8,'paper',decor=True)


def build(s):
    s.group,s.tier='hospital',0
    x,y,w,d=s.cores['hospital']
    name='校医院'
    s.adjust('hospital',trim)
    s.shell(name,*s.uv(x-860,y-530),*s.uv(x+860,y+530),154,'lv_clay')
    s.site(name,905,947,954,972,313,z=154)
    s.site(name,907.5,959,951.5,973.5,622,z=313)
    # Both end pavilions deliberately split at the through aisle. A new
    # patient entrance connects back into the old, playable pair of corridors.
    for j in (-1,1):
        a,c=sorted((x+870*j,x+1176*j))
        for low,high in ((-590,-107),(107,592)):
            s.site(name,*s.uv(a,y+low),*s.uv(c,y+high),154)
            s.box(a,y+low,0,c,y+high,154,'lv_clay',structural=True)
            f=Front(s,x+j*1176,y+(low+high)//2,1 if j==1 else 0)
            f.skin(-182,-1,35,182,132,'refectory_strip')
        f=Front(s,x+j*1176,y,1 if j==1 else 0)
        f.box(-130,-87,118,130,0,131,'silver',decor=True)
        f.light(0,-41,118,j<0)
        f.entrance(name+('东门' if j==1 else '西门'))
        f.pavement(-107,-25,107,313,'lv_terrazzo',6)
        f.skin(-515,-4,175,515,287,'lv_clinic_band')
    s.box(x-1176,y-600,154,x+1176,y+600,313,'plaster',sides={4:'ceiling'},structural=True)
    visual(s,x-1190,y-610,304,x+1190,y+610,327,'lv_limestone',sides={5:'roof'})
    visual(s,x-1110,y-561,327,x+1110,y-47,335,'stone',sides={5:'grass'})
    # The top block is set back almost the full depth of the planted terrace.
    s.box(x-1056,y-24,313,x+1056,y+672,621,'lv_clay',structural=True)
    visual(s,x-1064,y-31,621,x+1064,y+679,661,'lv_limestone',sides={5:'roof'})
    for i in range(15):
        xx=x+(i-7)*132
        for v,side in ((y-24,2),(y+672,3)):
            f=Front(s,xx,v,side)
            f.box(-38,-4,329,38,0,597,'plaster',decor=True)
            for k in (342,485):
                f.skin(-38,-6,k,38,k+90,'lv_stair')
                f.box(-39,-12,k-8,39,0,k,'stone',decor=True)
    for j in (-1,1):
        f=Front(s,x+1056*j,y+323,1 if j==1 else 0)
        for v in (-140,107):
            for z in (333,482):f.skin(v,-1,z,v+58,z+94,'lv_stair')
        # Roof stair core and narrow access to the planted terrace.
        a,c=sorted((x+1032*j,x+1181*j))
        visual(s,a,y-469,327,c,y+243,413,'lv_clay')
        visual(s,a-6,y-474,413,c+6,y+247,439,'lv_limestone',sides={5:'roof'})
        visual(s,a-4,y+174,313,c+4,y+603,621,'lv_clay')
        visual(s,a-11,y+169,621,c+11,y+607,663,'lv_limestone',sides={5:'roof'})
    for a in (x-187,x+214,x+613):solar(s,a,y+46,667)
    for i in range(4):
        for j in range(2):
            a=x-961+i*147
            v=y+56+j*131
            visual(s,a,v,662,a+126,v+103,750,'silver',sides={2:'lv_vent',5:'lv_ac'},mode='fit')
    roof_box(s,x-204,y+533,661,157,152,116)
    for v,side in ((y-600,2),(y+600,3)):
        f=Front(s,x,v,side)
        for j in range(4):
            t=-1176+588*j
            f.skin(t,-2,157,t+588,304,'lv_clinic_band' if j<2 else 'lv_clinic_strip')
        f.box(-1179,-11,144,1179,0,158,'stone',decor=True)
    # White porch shifted to the right of the central approach. Ground access
    # is flush, also on the western return where the ambulance bays would be.
    f=Front(s,x,y-543)
    f.pavement(-127,-360,479,10,'lv_terrazzo',6)
    for u in (-96,439):f.post(u,-286,6,137,31,'plaster')
    f.box(-134,-326,137,476,0,158,'lv_limestone',decor=True)
    f.box(-137,-332,131,479,-323,172,'plaster',decor=True)
    f.skin(-12,-333,134,350,170,'lv_clinic')
    for a in (0,306):f.light(a,-179,137)
    f.box(171,-96,6,427,0,132,'plaster','lv_entry')
    f.skin(191,-97,80,402,111,'lv_clinic_led')
    f.bench(284,-139)
    f.entrance(name+'南门',10,-413)
    f=Front(s,x,y+542,3)
    f.entrance(name+'北门',0,-309)
    f.skin(-75,-114,131,75,151,'lv_clinic_rear')
    s.tier=2
    q=Front(s,x,y-355)
    q.box(-108,0,105,108,7,127,'silver','lv_clinic_dir',decor=True)
    q.skin(-108,8,105,108,127,'lv_clinic_exit',True)
    for u in (-81,81):q.box(u-1,2,127,u+1,5,138,'iron',decor=True)
    q.light(0,11,133)
    s.tier=1
    planter(s,945,945,380)
    planter(s,916,945,491)
    s.look('校医院 · 门诊入口',939,935,105)
    s.look('校医院 · 北侧门诊部',935,976,142)
    rear(s)
    parking(s)
