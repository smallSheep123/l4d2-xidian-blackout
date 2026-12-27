"""Dahuo. West-side light plaster, a high red stage, clerestory and lake-facing studios.

Aerial envelope and porch are from the university map and the 10:08–10:24
drone pass. The black-box theatre, gallery and rehearsal bays are playable
interpretations, not a room-numbered campus floor plan.
"""
from .fixtures import prop,hull,rod
from source import HIDE

def stage_skin(s,x,y,B):
    # The two returns frame a recessed slot. A separate orange screen wraps
    # around the brick volume, leaving a visible gap behind the perforations.
    for v in (-440,-112):
        B(997,v,6,1152,v+12,700,'ws_actwall' if v==-440 else 'ws_actred')
    B(998,-428,6,1018,-112,699,'iron',sides={1:'ws_eastglass'},mode='fit')
    B(1017,-353,6,1025,-184,125,'iron',sides={1:'ws_recess'},mode='fit')
    B(1018,-370,124,1069,-162,131,'silver')
    B(1022,-351,118,1035,-181,123,'tube')
    s.pools.append((x+1067,y-279,112,(45,58,60),232))
    for z in (27,177,322,477,626):
        for v in (-561,-645):
            B(1151,v,z,1157,v+27,z+100,'iron',sides={1:'ws_pane'},mode='fit').visual_only=True
            B(1155,v-3,z-4,1162,v+30,z,'stone').visual_only=True
    s.skin(x+1152,y-997,343,x+1159,y-914,741,'scare_ws_name',(1,),'fit')
    # Full-height glazing under the openwork. The stage is screened from the lake.
    for i in range(4):
        v=284+192*i
        B(1152,v,15,1159,v+190,137,'iron',sides={1:'ws_eastglass'},mode='fit').visual_only=True
    B(1152,-114,218,1159,1056,660,'iron',sides={1:'ws_shadow'},mode='fit').visual_only=True
    B(1152,-128,209,1196,1064,221,'ws_terra').visual_only=True
    B(1152,-128,639,1196,1064,653,'ws_terra').visual_only=True
    B(1152,-128,218,1195,-114,639,'ws_terra').visual_only=True
    B(1152,1056,218,1195,1064,639,'ws_terra').visual_only=True
    for i in range(6):
        v=-124+198*i
        B(1160,v,219,1192,v+5,640,'iron').visual_only=True
        s.skin(x+1193,y+v,220,x+1196,y+v+198,640,'scare_ws_lattice',(1,),'fit')
    for v in (-82,45,172):
        B(1196,v,229,1208,v+63,301,'iron',sides={1:'ws_pane'},mode='fit').visual_only=True
        B(1194,v-2,223,1213,v+65,230,'stone').visual_only=True
    # Inclined open grillage. The grid stops just beyond the facade so the
    # top cornice stays legible from the east drive and through the tree line.
    def z(v):return 800+(v+458)*.078125
    def beam(u,v,U,V,depth):
        # Retain sharp vertical sides, a slim top flange and a dark underside.
        def q(t):return [(x+a,y+b,z(b)+t) for a,b in ((u,v),(u,V),(U,V),(U,v))]
        a,b=q(0),q(-depth)
        s.facet(a,'ws_post')
        s.facet(b[::-1],'ws_shade')
        for i in range(4):s.facet((a[i-1],b[i-1],b[i],a[i]),'ws_post')
    for j in range(11):
        u=-555+181*j
        beam(u,-458,u+12,1084,72 if j in (0,10) else 49)
    for j in range(11):
        v=-458+153*j
        B(-555,v,z(v)-54,1267,v+12,z(v)-3,'ws_post').visual_only=True
    for u in (-546,191,1102):
        for v in (-84,539,1037):
            B(u-10,v-8,704,u+10,v+8,z(v)-16,'silver').visual_only=True
    # Trapezoidal screen above the perforated wall. The dark reveals and
    # corner mullions carry up into the high side of the inclined canopy.
    f=[(x+1117,y+v,z(v)-49 if top else 702) for v,top in
       ((-95,False),(-95,True),(1055,True),(1055,False))]
    s.facet(f,'ws_metal')
    for v in (-105,1046):
        B(1113,v,651,1193,v+15,z(v)-34,'silver').visual_only=True

def build(s):
    x,y,w,d=s.core('act',60,579)
    s.adjust('act',replace)
    s.site('大学生活动中心',37,557,84,601,921)
    # Closed shell for the distant view, with the same step-back pattern.
    s.shell('大活 · 剧场',46,565,84,601,695,'ws_actred')
    s.shell('大活 · 工作室',37,557,46,601,773,'ws_actwall')
    s.shell('大活 · 南翼',46,557,84,565,773,'ws_actwall')
    s.tier=0
    def B(l,b,z,r,t,h,m,**kw):return s.box(x+l,y+b,z,x+r,y+t,h,m,**kw)
    def side(l,b,z,r,t,h,m,face,skin):return B(l,b,z,r,t,h,m,sides={face:skin},mode='fit')
    def light(u,v,z,c,r):s.pools.append((x+u,y+v,z,c,r))
    # The red block reads as a single deep volume from the north shore.
    # Two pale four/five-storey returns wrap around its far sides.
    B(-1104,-1056,321,-654,1056,776,'ws_actwall',sides={5:'roof'})
    B(-654,-1056,321,1152,-430,776,'ws_actwall',sides={5:'roof'})
    B(-654,-430,338,997,1056,704,'ws_actred',sides={5:'roof'})
    B(997,-100,338,1152,1056,704,'ws_actred',sides={5:'roof'})
    stage_skin(s,x,y,B)
    for j in range(3):
        z=321+j*151
        for i in range(9):
            t=-1026+232*i
            s.skin(x-1109,y+t,z,x-1104,y+t+217,z+148,'ws_actrow',faces=(0,),mode='fit')
            u=-1087+244*i
            s.skin(x+u,y-1062,z,x+u+230,y-1056,z+148,'ws_actrow',faces=(2,),mode='fit')
    for z in (316,771):
        B(-1122,-1070,z,-654,1062,z+15,'stone')
        B(-655,-1070,z,1161,-422,z+15,'stone')
    s.tier=1
    # Roof lattice, southern plant, brick stage bay and fire door.
    for i in range(6):
        p=-547+224*i
        B(p,-247,705,p+155,747,713,'glazing').visual_only=True
    B(-510,-966,776,54,-704,895,'plaster',sides={5:'roof'})
    for i in range(3):
        u=214+185*i
        B(u,-881,776,u+138,-793,824,'silver',sides={2:'radiator'},mode='fit')
    for i in range(7):
        u=-227+i*123
        B(u,1055,291,u+78,1065,479,'glazing')
        B(u,1066,375,u+78,1068,379,'iron')
    s.tier=2
    # Main arrival faces the lake causeway. The exterior can be circled at ground level.
    B(-1104,-1056,0,1152,1056,6,'tile')
    B(-1105,-1056,303,1152,-480,321,'stone',sides={4:'ceiling'})
    B(-1104,-480,318,997,1056,338,'stone',sides={4:'ceiling'})
    B(997,-480,303,1152,-430,321,'stone',sides={4:'ceiling'})
    B(997,-100,318,1152,1056,338,'stone',sides={4:'ceiling'})
    for a,b,m in ((-1104,-655,'ws_actwall'),(-655,1152,'ws_actred')):
        p,q=(-892,-734) if a==-1104 else (750,931)
        B(a,1038,6,p,1056,321,m)
        B(q,1038,6,b,1056,321,m)
        B(p,1038,126,q,1056,321,m)
    for left in (True,False):
        u=-1104 if left else 1134
        p,q=(480,651) if left else (14,272)
        m='ws_actwall' if left else 'ws_actred'
        if not left:B(1134,-1056,6,1152,-430,321,'ws_actwall',sides={0:'inside'})
        for v,V in ((-1056 if left else -100,p),(q,1038)):
            B(u,v,6,u+18,V,321,m,sides={int(left):'inside'})
            if not left:continue
            z=6
            for j in range((V-v)//200):
                a=v+13+200*j
                side(u-3 if left else u+18,a,37,u if left else u+21,a+163,125,'iron',int(not left),'ws_eastglass')
        B(u,p,134,u+18,q,321,m)
    for u,v in ((-1104,-120),(120,1152)):
        B(u,-1056,6,v,-1038,303,'ws_actwall',sides={3:'inside'})
        for i in range((v-u)//194):
            a=u+26+194*i
            side(a,-1059,32,a+149,-1056,119,'iron',2,'ws_eastglass')
            side(a,-1059,187,a+149,-1056,276,'iron',2,'ws_eastglass')
    B(-120,-1056,119,120,-1038,303,'ws_actwall')
    B(1146,-161,143,1344,467,162,'stone',sides={4:'ceiling'})
    for p in (-114,422):B(1298,p,0,1321,p+22,144,'iron')
    B(1334,-79,147,1350,392,180,'iron',sides={1:'ws_flute'},mode='fit')
    B(1202,-18,138,1221,332,143,'tube')
    light(1238,144,105,(87,65,48),415)
    for k in (-1,1):
        u=-628 if k<0 else 593
        for f,t in ((-504,-383),(-193,166),(326,882)):
            B(u,f,6,u+35,t,324,'inside',sides={int(k<0):'wood'})
        B(u,-383,132,u+35,-193,320,'inside')
        B(u,166,132,u+35,326,320,'inside')
        # Brass-edged frame and damaged crimson stage drapes.
        u=k*558
        B(u-38,352,6,u+38,438,315,'ws_drape')
        B(u-25,438,6,u+25,844,315,'ws_drape')
    B(-621,843,6,621,879,320,'ws_drape',sides={3:'inside'})
    B(-514,842,89,514,843,253,HIDE,sides={2:'ws_stage'},mode='fit')
    B(-567,354,254,567,399,318,'ws_drape')
    B(-530,369,6,530,844,48,'wood',sides={5:'deck'},structural=True).pave=True
    for j in range(3):
        B(-214,282+29*j,6,214,311+29*j,16+11*j,'wood',structural=True).pave=True
    for k in (-1,1):
        u=k*459
        prop(s,'speaker','fairgrounds/front_speaker',x+u,y+414,48,90)
        hull(s,x+u-19,y+395,48,x+u+19,y+433,147)
        prop(s,'truss320','c17/truss02d',x+k*160,y+257,271,90)
        for j in (76,208,281):
            prop(s,'flood','urban/flood_light001_02',x+k*j,y+261,251,75)
        light(u-68*k,467,196,(112,57,29) if k>0 else (53,51,66),504)
    prop(s,'piano','furniture/piano',x-301,y+588,48,-18)
    prop(s,'piano_stool','furniture/piano_bench',x-227,y+565,63,-16)
    hull(s,x-339,y+539,48,x-261,y+639,119)
    from .rigging import patch_lead
    patch_lead(s,x+352,y+537,48)
    # Two banks with a main aisle and a broad crossover below the seats.
    B(-591,-476,5,591,300,7,'carpet')
    for n in range(6):
        for k in (-1,1):
            t=-239+71*n
            seats=(6 if (n,k)==(3,-1) else 8)
            if n==5:t+=8
            for i in range(seats):
                u=k*(108+i*45)
                prop(s,'lobby','interiors/chairlobby01',x+u,y+t,7,90 if (n,i)!=(1,7) else (61 if k>0 else 126))
            a,b=sorted((k*85,k*(86+45*seats)))
            hull(s,x+a,y+t-17,7,x+b,y+t+17,49)
    # Rear balcony. Both stairs are actual routes from the two side aisles.
    B(-1088,-1041,138,1136,-480,156,'stone',sides={5:'carpet',4:'ceiling'},structural=True)
    stairs=[]
    for u in (-849,870):
        for j in range(12):
            t=-480+26*(11-j)
            B(u-91,t,6,u+91,t+26,13*(j+1),'ws_step',sides={5:'tile'},structural=True)
        stairs.append((x+u,y-168,0,-1,182,12,26,13))
        for k in (-1,1):
            p=u+k*93
            for j in range(6):
                t=-480+j*52
                B(p-5,t,6,p+5,t+52,192-j*26,'stone',structural=True)
            rod(s,(x+p,y-158,60),(x+p,y-475,208),3.1,'silver')
        light(u,-631,243,(66,74,67),345)
    for l,r in ((-1088,-946),(-752,772),(968,1136)):
        B(l,-494,156,r,-480,203,'ws_actred',sides={5:'silver'},structural=True)
    s.upper.append(dict(bounds=(x-1086,y-1038,x+1134,y-480),stairs=stairs,z=156,_group='act',_tier=2))
    for u in (-503,0,492):
        for j in range(4):
            prop(s,'lobby','interiors/chairlobby01',x+u+45*j-68,y-669,156,90)
        hull(s,x+u-88,y-688,156,x+u+88,y-652,198)
        B(u-145,-883,295,u+149,-862,303,'tube')
    B(-589,-501,6,-118,-479,138,'inside')
    B(118,-501,6,589,-479,138,'inside')
    B(-118,-501,119,118,-479,138,'iron')
    # South rehearsal access, staffed booth, rehearsal-case clutter.
    for k in (-1,1):
        u=530*k
        B(u-27,-990,6,u+27,-711,115,'iron',sides={int(k<0):'locker'},mode='fit')
        prop(s,'sofa','interiors/sofa01',x+u-78*k,y-849,6,0 if k==-1 else 180)
        hull(s,x+u-78*k-22,y-899,6,x+u-78*k+22,y-799,40)
        B(u-183,-855,132,u+28,-843,138,'tube')
        light(u,-855,113,(49,56,67),406)
        t=k*809
        for y0 in (-15,554,878):
            B(t-64,y0,310,t+122,y0+21,318,'tube')
            light(t+17,y0,177,(57,71,85),423)
    B(697,453,6,749,776,44,'wood',sides={5:'stone'})
    for q in range(3):
        prop(s,'monitor','interiors/computer_monitor',x+720,y+496+96*q,44,180)
    for q in range(2):
        prop(s,'chair','interiors/chair_office2',x+824,y+514+115*q,6,180)
    for u in (-451,462):
        prop(s,'luggage','unique/airport/luggage1',x+u,y-403,6,30)
    # Roof and apron are registered separately from the off-campus road graph.
    for name,u,v,yaw in [('东侧门廊',1395,144,180),('西侧湖道',-1224,542,0),('南侧外门',0,-1153,90),('北侧后台',-803,1159,-90)]:
        s.entrance('大活 · '+name,(x+u)/48,(y+v)/48,yaw)
    for name,u,v,yaw,z in [('大活 · 小剧场',0,-363,90,7),('大活 · 侧台',359,616,-111,48),('大活 · 楼座',309,-572,113,156),('大活 · 东门进厅',1013,182,204,6)]:
        s.look(name,(x+u)/48,(y+v)/48,yaw,z)
    s.tier=0
    s.look('大活 · 临湖东立面',94,586,189)

def replace(s,x,y,w,d):
    s.boxes[:]=[o for o in s.boxes if not (o.group=='act' and getattr(o,'legacy',False))]
    s.props[:]=[p for p in s.props if not (p.get('_group')=='act' and p.get('_legacy'))]
    s.entities[:]=[e for e in s.entities if e.get('_group')!='act']
    s.points[:]=[q for q in s.points if s.point_groups.get(q)!='act']
    s.waypoints[:]=[q for q in s.waypoints if s.way_groups.get(q)!='act']
    s.waypoints.extend([('大活 · 后台',x+52,y+701,48),('大活 · 楼座',x-150,y-851,156)])
    s.spares[:]=[p for p in s.spares if p.get('_group')!='act']
    s.original_goals.pop('act3',None)

