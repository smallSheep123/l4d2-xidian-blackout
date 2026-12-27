"""Haitang residential phase I. See docs/海棠18资料.md.
The seven-storey south block contains the through stairs. This module
attaches the west lift hall and the second, parallel northern bar.
"""
from source import HIDE
from roomlife import _Room
import htlift
X,Y=-3648,9096
parts=[(-1674,-335,-1132,1412),(-1132,-335,-710,329),(-1132,820,698,1412),(698,804,926,1006),(730,217,974,419)]
def rebuild(s):
    x,y=X,Y
    def wall(a,b,z,c,d,h,m,**kw):
        return s.box(x+a,y+b,z,x+c,y+d,h,m,**kw)
    east_deck=False
    def remove(o):
        nonlocal east_deck
        a,b,z,c,d,h=o.b
        a-=x;b-=y;c-=x;d-=y
        if (a,b,c,d) in [(572,794,584,1306),(756,302,844,1326)]:return True
        if a==704 and b==232 and c==718:return True
        # The upper landing of the existing stair runs past the SE lift
        # on level two. Finish it exactly at the outside of its sill.
        if (a,b,c,d,h)==(714,-144,748,495,206):
            o.b=(x+a,y+b,z,x+746,y+d,h)
            east_deck=True
            return False
        if a in (714,720) and c in (730,740) and b<=120 and d>=479 and h>100 and h!=206:
            o.b=x+a,y+b,z,x+c,y+235,h
            return False
        if 730<a<1010 and 142<b<1380 and h>15:return True
        if h==136 and (a,b) in ((-1188,-84),(-972,444)):return True
        if a==-715 and b==-120 and c==-714 and z>=460:
            s.open_windows-=1
            return True
        if a==-730 and c==-714 and b==-120 and d==120 and z>=414:return True
        if a==-730 and c==-714 and b==-495 and z==206:
            o.b=(x+a,y+b,z,x+c,y-95,h)
            return False
        if z>=622 and h<1020 and -710<=a<-645 and -168<b<120 and c<-620:return True
        if z==1038 and -650<a<-550 and b<0<d and o.mats[0]==HIDE:return True
        return False
    s.boxes[:]=[o for o in list(s.boxes) if not remove(o)]
    wall(-730,95,206,-714,144,393,'brick')
    wall(714,401,0,730,479,1433,'brick',sides={0:'inside'})
    def retain(p):

        u,v,z=p['origin'];u-=x;v-=y
        if 730<u<1010 and 147<v<1400 and p['kind'] in ('tree','hedge256','bush','grass'):return False
        if p['kind'] in ('wire512','razorwire') and u==578 and 770<v<1310:return False
        if u==-614 and z>=1038 and p['kind']=='piano':return False
        return not (p['kind'] in ('bush','tree','grass') and -1660<u<-802 and -350<v<820)
    s.props[:]=[p for p in s.props if retain(p)]
    # Three distinct hall volumes with a real opening to the east.
    wall(-1674,-335,0,-1658,1412,1620,'brick',sides={0:'ht_rows',1:'inside'},mode='fit')
    wall(-1674,-335,0,-730,-316,1620,'brick',sides={2:'ht_rows',3:'inside'},mode='fit')
    for a,b,z,c,d,h in [(-1658,1396,0,698,1412,414),(-1658,1396,414,-1129,1412,830),
                         (-461,1396,414,9,1412,830),(-1658,1396,830,698,1412,1246),
                         (-1658,1396,1246,-1129,1412,1454),(-461,1396,1246,9,1412,1454),
                         (-1658,1396,1454,698,1412,1620)]:
        wall(a,b,z,c,d,h,'brick',sides={3:'ht_rows',2:'inside'},mode='fit')
    for z in (414,622,1246):
        wall(-1130,1396,z+160,681,1412,z+208,'brick')
    wall(681,975,0,698,1396,1620,'brick',sides={1:'ht_end',0:'inside'},mode='fit')
    wall(-1132,820,0,686,835,1620,'brick',sides={2:'ht_rows',3:'inside'},mode='fit')
    wall(-1132,313,0,-730,329,1620,'brick',sides={3:'ht_end',2:'inside'},mode='fit')
    for a,c in [(-1674,-1132),(-1132,698)]:
        b=-335 if a==-1674 else 820
        wall(a-9,b-10,1618,c+9,1424,1637,'stone',sides={5:'roof'})
    wall(-1132,-335,1433,-730,329,1620,'residence',sides={4:'ceiling'})
    wall(-1658,-316,1433,-1132,1396,1620,'residence',sides={4:'ceiling'})
    wall(-1132,835,1433,681,1396,1620,'residence',sides={4:'ceiling'})
    wall(-1149,329,1433,-1132,820,1620,'ht_end',mode='fit')
    # Keep the original stair's underside clear all the way to the landing.
    for n,z in enumerate(htlift.STOPS,1):
        lo=0 if n==1 else z-18
        def slab(a,b,c,d):
            wall(a,b,lo,c,d,z,'floor',sides={4:'ceiling'},structural=True)
        if n==1:slab(-1658,-316,-1132,1396)
        else:
            slab(-1658,-316,-1132,-262)
            slab(-1658,-60,-1132,1049)
            slab(-1658,1251,-1132,1396)
            for v in (-161,1150):
                slab(-1378,v-101,-1132,v+101)
                slab(-1658,v-101,-1606,v+101)
        slab(-1132,-316,-714,130)
        if n!=2:slab(-1132,130,-714,313)
        slab(-1132,835,681,1396)
        if n>1:
            # Meet each east landing at its outer steel edge. The car
            # centres differ by 48 HU. A common 39 HU infill used to
            # overlap the two thresholds by 7 and 22 HU respectively.
            for u,v,axis in ((714,318,860),(681,905,812)):
                if n==2 and east_deck and v==318:continue
                wall(u,v-83,z-14,axis-114,v+83,z,'stone',structural=True)
        for u,v in ((714,318),(681,905)):
            wall(u,v-83,z+100,u+27,v+83,z+187,'iron',structural=True)
        if n>1:
            holes=[(x-678,y-355,x+720,y+820),(x-1132,y+329,x-660,y+820),
                   (x-1606,y-262,x-1378,y-60),(x-1606,y+1049,x-1378,y+1251)]
            if n==2:holes.append((x-1132,y+130,x-678,y+329))
            s.upper.append(dict(bounds=(x-1674,y-335,x+698,y+1412),stairs=[],z=z,annex=True,voids=holes))
        if n>=3:wall(-730,-120,z+130,-714,120,z+187,'inside',structural=True)
        if n>=2:
            wall(-1149,329,z,-1132,820,z+53,'brick',sides={5:'stone'})
            wall(-1149,329,z+144,-1132,820,z+188,'brick')
        else:
            for b,d in [(329,567),(722,820)]:wall(-1149,b,z,-1132,d,z+179,'brick')
            wall(-1149,567,132,-1132,722,188,'iron')
        wall(-1244,399,z+171,-1224,520,z+176,'tube')
        wall(-852,885,z+170,-691,903,z+177,'tube')
        wall(135,885,z+170,296,903,z+177,'tube')
        # Low cabinets at the two turns of the hall rather than a bare spine.
        a=_Room(s,x,y,z,1)
        a.solid(-1613,195,66,152,123,'silver',0,'locker',1)
        a.solid(-1628,925,49,164,93,'silver',0,'keybank',1)
        a.solid(-1649,720,9,127,76,'wood',63,'hallpapers'+str(n%3),1)
        a.prop('books',-1621,937,93,46,n%2)
        a.prop('flask',-1622,895,93,27,path='interiors/waterbottle')
        for u,v in [(-1236,444),(-791,909),(201,909)]:
            s.pools.append((x+u,y+v,z+138,(61,79,83) if n%3 else (85,71,43),362))
        s.waypoints.extend([(f'海棠北翼{n}层连廊',x-1230,y+444,z),(f'海棠北翼{n}层过道',x+452,y+905,z)])
        if n in (3,4,7):
            suite(s,n,z,wall)
        else:
            # A closed run of rooms. Never show a fictitious room number.
            wall(-1132,975,z,680,1396,z+185,'inside')
            for j in range(4):
                u=-961+451*j
                a.solid(u,971,78,8,128,'wood',0,'locker',2)
                a.solid(u+103,970,113,8,78,'wood',48,'hallpapers'+str((n+j)%3),2)
            a.solid(-1032,867,78,55,96,'silver',0,'keybank',1)
    for v in (363,550,781):
        wall(-1161,v,0,-1124,v+24,1620,'brick')
    for u in range(-1090,691,339):
        wall(u,796,0,u+28,823,1590,'brick')
    # Court and sheltered benches at the west-side lobby.
    wall(-1132,586,0,691,727,7,'stone',structural=True)
    for u in (-802,-121,452):
        wall(u-118,751,3,u+118,805,30,'brick',sides={5:'deck'})
        wall(u-118,784,30,u+118,805,65,'wood')
        s.prop('books','models/props_interiors/books01.mdl',x+u-83,y+771,30,u%90)
    for a,b,slot,side in [(-1492,-161,'sw',1),(-1492,1150,'nw',1),(860,318,'se',-1),(812,905,'ne',-1)]:
        htlift.add(s,x+a,y+b,slot,side)
        if side<0:
            wall(a-114,b-101,0,a+114,b+101,6,'stone')
            wall(a-114,b-101,1438,a+114,b+101,1620,'brick')
            wall(a+114,b-103,6,a+123,b+103,1620,'ht_end',mode='fit')
            for k in (-1,1):
                wall(a-149,b+87*k-8,6,a-114,b+87*k+8,1434,'brick')
    s.styles['room_actual_ht_707']=('海棠','707')
    wall(-340,972,1313,-312,974,1327,'silver',sides={2:'room_actual_ht_707'},mode='fit')
    s.waypoints.append(('海棠北翼707左室',x-794,y+1141,1246))
    for i,(title,*_) in enumerate(s.points):
        if title=='海棠餐厅 · 南侧门廊':s.points[i]=(title,x-665,y+1492,129,5)
    s.points.extend([('海棠18号楼 · 东向院落',x+1001,y+662,179,4),
        ('海棠18号楼 · 电梯厅',x-1201,y+1122,176,6),
        ('海棠18号楼 · 北翼连廊',x-1157,y+898,1,414),
        ('海棠18号楼 · 共用厅',x-246,y+988,77,414),
        ('海棠18号楼 · 北翼四人间',x-795,y+1146,12,414),
        ('海棠18号楼 · 双阳台',x+258,y+1347,201,414),
        ('海棠18号楼 · 盥洗区',x-369,y+1151,34,414),
        ('观光塔 · 北步道看教学区',1058,7133,-94,5),
        ('海棠18号楼 · 707室门口',x-306,y+898,96,1246),
        ('海棠18号楼 · 707左室',x-496,y+1098,157,1246),
        ('海棠18号楼 · 707左阳台',x-766,y+1354,-95,1246),
        ('海棠18号楼 · 轿厢选层',x-1452,y+1186,90,14),
        ('海棠18号楼 · 轿厢内侧',x-1429,y+1099,143,14)])

def suite(s,n,z,wall):
    # The two rooms have separate balcony openings. An occupied common room
    # connects both bedrooms to the inner hall without crossing a bed bay.
    x,y=X,Y
    a=_Room(s,x,y,z,1)
    def panel(l,b,r,t,m='inside',bottom=0,top=190):
        wall(l,b,z+bottom,r,t,z+top,m,structural=True)
    for l,r in ((-1132,-289),(-162,681)):panel(l,974,r,988)
    panel(-289,974,-162,988,'inside',125)
    for u in (-456,2):
        panel(u,988,u+13,1028)
        panel(u,1146,u+13,1396)
        panel(u,1028,u+13,1146,'inside',125)
    for j,u in enumerate((-794,343)):
        for q in (-1,1):
            room=_Room(s,x+u,y+1140,z,q)
            for i in (-1,1):
                room.loft(i*156,119,(n*3+i+q+2*j)%6)
            room.solid(0,89,165,14,5,'tube',172)
        for l,r in [(u-327,u-77),(u+77,u+327)]:
            panel(l,1289,r,1301,'brick',0,53)
            panel(l,1289,r,1301,'inside',149)
        panel(u-78,1289,u+78,1301,'iron',130)
        # A recessed ledge behind the room line. The original front is
        # replaced with openings below, not covered in opaque glass.
        panel(u-334,1382,u+333,1397,'stone',0,43)
        panel(u-334,1382,u+333,1397,'iron',49,55)
        a.solid(u,1369,606,6,5,'silver',143)
        for i in (-1,1):
            a.solid(u+i*193,1369,60,7,68,'sage' if (j+n)%2 else 'blue',75)
        a.prop('flask',u-99,1387,43,37,path='interiors/waterbottle')
        if n==7 and not j:
            a.solid(u-224,1286,43,7,38,'wood',8,'hallpapers2')
            a.prop('mug',u-181,1252,32,18)
            a.prop('books',u+133,1029,32,67)
            a.prop('clipboard',u-98,1030,32,9,path='interiors/clipboard01')
            s.ent('infodecal',x+u-90,y+1110,z+1,texture='decals/bloodstain_001')
        title=f'海棠北翼{n}层'+('东' if j else '西')+'室'
        s.waypoints.extend([(title,x+u,y+1141,z),(title+'阳台',x+u,y+1349,z)])
        s.drying_decks.append(s.waypoints[-1])
        s.pools.append((x+u,y+1138,z+141,(104,79,51) if (n+j)%2 else (40,68,75),327))
    # Common vanity, closed WC cubicle and separate walk-in shower.
    panel(-303,1228,-291,1396,'tile',0,155)
    panel(-171,1228,-158,1396,'tile',0,155)
    panel(-291,1228,-174,1241,'sage',0,139)
    panel(-86,1228,2,1241,'sage',0,139)
    a.solid(-377,1301,130,35,36,'tile',0,'hatch',top='washbasin')
    a.solid(-377,1324,128,6,71,'glazing',45)
    a.solid(-70,1388,7,7,119,'silver')
    a.solid(-70,1364,14,57,6,'silver',119)
    a.solid(-70,1338,25,17,6,'iron',113)
    a.solid(-402,1009,62,34,56,'birch',0,'locker')
    a.prop('flask',-408,1302,36,39,path='interiors/waterbottle')
    a.prop('mug',-328,1299,36)
    a.prop('books',-407,1012,56,4)
    a.solid(-210,1122,133,15,6,'tube',174)
    s.pools.append((x-223,y+1109,z+141,(97,84,64),311))
    s.waypoints.append((f'海棠北翼{n}层共用厅',x-213,y+1111,z))


