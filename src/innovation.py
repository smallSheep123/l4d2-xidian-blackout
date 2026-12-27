"""Xidian innovation complex. Survey sources in docs/网安大楼.md.
12 storeys at the highest wings. The perimeter is a set of perforated
facades, not 12 accessible office levels. Local axes east and north.
"""
from source import HIDE
from math import cos,sin,pi
X,Y=4272,-1560
Z=206
def facade(rise):
    from furniture import Face
    import random
    # A course combines the vertical bronze fins, double-glazed units,
    # outside blinds, dark transoms and the concrete spandrel.
    h=rise*176
    f=Face(1024,h,'#303f4b')
    r=random.Random(281+rise)
    for k in range(rise):
        y=k*176
        for i in range(12):
            u=i*85
            c=r.choice(('#30404a','#293840','#27353e','#334552','#2b3e47'))
            f.fade((u,y,u+85,y+176),c,'#1d282c')
            if r.random()<.06:f.fade((u+9,y+5,u+80,y+113),'#a9854b','#67523a')
            f.line((u+48,y,u+48,y+176),'#1e262b',4)
            for v in (23,117,162):f.line((u,y+v,u+85,y+v),'#14191b',5)
            for v in range(5,r.randrange(8,112),7):f.line((u+12,y+v,u+83,y+v),'#647070',2)
            f.box((u,y,u+16,y+176),'#594e42')
            f.fade((u,y,u+10,y+176),'#d1aa80','#907459',True)
        f.box((0,y+145,1023,y+174),'#2b2623')
        f.fade((0,y+137,1023,y+157),'#c4a782','#8b7157')
        f.line((0,y+138,1023,y+138),'#e1c7a1',2)
    return f.result((1024,2048 if rise>6 else 1024 if rise>3 else 512),5)

def art():
    from furniture import Face
    r={f'nic_{n}':facade(n) for n in (1,2,3,4,5,6,7,8,11)}
    for mat in ['screen','bronze','siding','ceramic']:
        f=Face(512,512,'#413632')
        if mat=='screen':
            for i in range(0,512,12):
                f.fade((0,i,511,i+8),'#b4a388','#514e49')
                f.line((0,i,511,i),'#d0bba1',1)
        else:
            c1,c2={'bronze':('#d3aa64','#947042'),'siding':('#854236','#622c28'),'ceramic':('#abaaa2','#88847e')}[mat]
            for y in range(0,512,64):
                for x in range(0,512,128):f.fade((x+1,y+1,x+127,y+63),c1,c2,True)
        r['nic_'+mat]=f.result((512,512),5)
    for k,t in [('meeting','会议中心'),('east','网安大楼   B 区')]:
        f=Face(768,128,'#23313a')
        f.label(384,61,t,75,'#ddcfab','bold')
        r['nic_'+k]=f.result((512,128),4)
    return r

def facets():
    # North-facing curved drum, rooflight and a recessed glazed foyer.
    for v,rx,ry,z,h,mat in [(552,508,295,206,349,'glazing'),(552,530,307,349,481,'nic_bronze'),
                            (552,518,298,481,494,'nic_ceramic'),(44,422,242,211,239,'nic_bronze')]:
        def p(i,a,b,H):return (round(X+a*cos(i*pi/14),3),round(Y+v+b*sin(i*pi/14),3),H)
        for i in range(28):
            yield (p(i,rx,ry,z),p(i,rx,ry,h),p(i+1,rx,ry,h),p(i+1,rx,ry,z)),mat
            if h in (494,239):
                yield (p(i,rx,ry,h),p(i,rx*.60,ry*.60,h),p(i+1,rx*.60,ry*.60,h),p(i+1,rx,ry,h)),'roof'
                yield (p(i,rx*.60,ry*.60,h),p(i,rx*.60,ry*.60,z),p(i+1,rx*.60,ry*.60,z),p(i+1,rx*.60,ry*.60,h)),'glazing'
    # Inclined roof link to the projecting western volume.
    for l,b,r,t in [(-1010,-417,-394,35)]:
        top=((X+l,Y+b,245),(X+l-144,Y+b+185,245),(X+r-144,Y+t+185,245),(X+r,Y+t,245))
        yield top,'stone'
        for i in range(4):
            a,c=top[i],top[(i+1)%4]
            yield (a,c,(*c[:2],204),(*a[:2],204)),'nic_bronze'

def dress(s):
    def b(l,d,z,r,t,h,m,**kw):
        return s.box(X+l,Y+d,z,X+r,Y+t,h,m,**kw)
    # Open the old solid north satellite, leaving a portal to the interior.
    s.boxes=[o for o in s.boxes if o.b not in {
        (3216,-732,0,5328,-420,426),(3207,-741,426,5337,-411,442),
        (2436,-1920,0,2730,-720,568),(2427,-1929,568,2739,-711,584)}]
    def wing(l,d,r,t,start,count,faces=()):
        z=Z+start*180;top=z+count*180
        # The grid fronts deliberately stop either side of the sky openings.
        sides={i:'nic_screen' for i in faces}
        sides.update({4:'nic_ceramic',5:'roof'})
        b(l,d,z,r,t,top,'nic_'+str(count),sides=sides,mode='fit',structural=True)
        if start+count==11:
            b(l-9,d-9,top,r+9,t+9,top+17,'nic_ceramic',sides={5:'roof'})
            for j in (0,1):b(l+57+j*114,d+53,top+17,l+139+j*114,d+136,top+59,'silver')
    # Front portal. Long north and east bridges carry the upper courses
    # across genuinely empty multistorey voids.
    for j in (-1,1):
        l,r=sorted((j*470,j*1056))
        b(l,828,0,r,1140,206,'glazing',sides={3:'nic_screen'})
        wing(l,828,r,1140,0,8,(1 if j<0 else 0,))
        # Recessed returns, smaller outer piers and near-black belt course.
        b(l-6,821,743,r+6,1148,773,'glazing')
        for u in range(l+19,r-15,91):b(u,1140,7,u+11,1160,1645,'nic_bronze')
        for v in (854,1047):b(j*435-14,v,0,j*435+14,v+28,207,'nic_ceramic')
    wing(-1056,828,1056,1140,8,3)
    b(-1066,811,1602,1066,1151,1646,'glazing')
    b(-436,792,1615,436,817,1646,'nic_bronze')
    b(-504,791,149,504,1098,172,'iron',sides={4:'ceiling'})
    for u in range(-367,368,122):b(u-37,870,144,u+37,891,149,'tube')
    # Perimeter arms, west return and offset red auditorium plant volume.
    for l,r in [(-1365,-524),(123,965)]:
        wing(l,-630,r,-302,0,11)
        b(l,-640,740,r,-630,783,'glazing')
    wing(-524,-630,123,-302,0,3)
    wing(-524,-630,123,-302,8,3)
    wing(965,-630,1365,1140,0,3)
    wing(965,-630,1365,-200,3,8,(3,))
    wing(965,448,1365,1140,3,8,(2,))
    wing(965,-200,1365,448,8,3)
    b(963,-636,735,1377,1145,772,'glazing')
    b(986,630,0,1365,828,206,'glazing')
    b(1056,828,0,1365,1140,206,'glazing')
    b(-1836,-360,0,-1542,840,206,'glazing')
    wing(-1836,-360,-1542,840,0,3)
    wing(-1836,-360,-1542,31,3,8,(3,))
    wing(-1836,562,-1542,840,3,8,(2,))
    wing(-1836,31,-1542,562,8,3)
    b(-1377,-215,206,-932,312,728,'nic_siding',sides={5:'roof'})
    b(-1389,-223,728,-920,319,745,'silver')
    # The low entrance belongs to the conference centre. B is an eastern
    # arrival, not a second invented campus building.
    b(-151,760,147,151,765,193,'iron',sides={3:'nic_meeting'},mode='fit')
    b(1378,-129,150,1384,129,198,'iron',sides={1:'nic_east'},mode='fit')
    b(-394,1151,1648,394,1159,1753,'iron',sides={3:'name_hall'},mode='fit')
    for j in (-1,1):
        s.pools.append((X+365*j,Y+908,114,(113,74,41),386))
        s.pools.append((X+795*j,Y+1226,293,(84,86,79),467))
    s.points.extend([('网安大楼 · 北侧框景',X-56,Y+1670,-88,3),
                     ('网安大楼 · 会议中心入口',X+203,Y+1090,-118,3),
                     ('网安大楼 · 103 报告厅',X-745,Y+155,90,6),
                     ('网安大楼 · 东翼',X+2020,Y+134,-171,3)])
    s.waypoints.append(('网安大楼北穿口',X,Y+1034))

