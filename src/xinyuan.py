"""XY I. Student archive, maps/building/xinyuan/floor_1.JPG.
Generalised width and depth; the bent corridor, classroom sides, stair-end
entries and service bays are the meaningful features. Some bays are locked.
"""
from source import HIDE
from interior_models import MODELS

def door_art():
    from furniture import Face
    import random
    items={}
    for n in range(3):
        f=Face(384,576,'#262c2a')
        r=random.Random(173+n)
        f.panel((3,0,380,575),'#748181',8)
        f.box((16,15,368,575),'#131913')
        f.fade((20,20,365,568),'#928773',['#615447','#554e3f','#49483e'][n])
        for i in range(500):
            u=r.randrange(21,363)
            f.line((u,21,u,565),(48,30,17,r.randrange(25)),1)
        f.panel((29,29,356,548),'#746558',3,True)
        for i in range(300):
            u=r.randrange(31,354)
            f.line((u,31,u,546),(39,34,29,r.randrange(18)),1)
        f.panel((54,55,328,229),'#98978b',7)
        f.fade((64,64,318,219),'#363e40','#212527' if n else '#525448')
        for k in range(3):
            x=65+81*k
            f.line((x+4,65,x+4,218),'#6b746a',2)
            f.line((x+6,65,x+7,218),'#171f20',2)
        f.line((71,75,254,75),(182,208,194,56),5)
        if n!=2:
            f.box((156,248,232,351),'#c9c7b0')
            f.label(194,262,'课 程 表' if n else '考试安排',13,'#3b3931','print')
            for y in range(276,345,8):f.line((162,y,225,y),'#8a8071',1)
            for u in range(162,230,9):f.line((u,276,u,340),'#938677',1)
            f.box((178,241,206,253),(233,213,173,108))
        # Lock, cylinder, hinges and lever are separate metalwork.
        f.panel((25,488,359,562),'#737775',4)
        for k in range(275):
            u=r.randrange(22,347);v=r.randrange(442,559)
            f.line((u,v,min(u+r.randrange(16),360),v-r.randrange(5)),(34,25,14,r.randrange(103)),r.randrange(1,4))
        items['xydoor_'+str(n)]=f.result((256,512),6)
    return items


def build(s,x,y,title):
    def b(l,d,r,t,z,h,m,**kw):return s.box(x+l,y+d,z,x+r,y+t,h,m,**kw)
    def panel(u,v,n,text,face=2):
        code='room_actual_xy1_'+str(n)
        s.styles[code]=(text,str(n))
        a,c=(48,2) if face>=2 else (2,48)
        b(u-a,v-c,u+a,v+c,121,152,'silver',sides={face:code},mode='fit')
        if n in (105,111):return
        # Solid classroom frontages, with a narrow glazed light, worn edge and pull.
        du,dv=[(-1,0),(1,0),(0,-1),(0,1)][face]
        u+=du*2;v+=dv*2
        a,c=(39,3) if face>=2 else (3,39)
        b(u-a,v-c,u+a,v+c,6,121,'iron',sides={face:'xydoor_'+str(n%3)},mode='fit')
        if n in (114,119,120,108,106):
            U,V=u+(0 if du else 68),v+(68 if du else 0)
            a,c=(17,2) if face>=2 else (2,17)
            b(U-a,V-c,U+a,V+c,65,94,'silver',sides={face:'notice__1'},mode='fit')
    # Main body and the north-facing west return. Open court to their NE.
    for l,d,r,t in [(-980,-645,980,94),(-980,94,-423,645)]:
        b(l,d,r,t,0,6,'tile')
        b(l,d,r,t,184,1030,'faculty',sides={4:'ceiling'},structural=True)
        b(l-6,d-7,r+6,t+7,1030,1049,'stone',sides={5:'roof'})
    # Cross-axis runs east–west at -218, branching north at -701.
    for lo,hi in [(-645,-299),(-129,645)]:
        b(-980,lo,-962,hi,6,184,'windows',sides={1:'inside'})
    b(-980,-299,-962,-129,142,184,'brick')
    b(-442,94,-423,645,6,184,'windows',sides={0:'inside'})
    for l,r in [(-980,-790),(-620,-423)]:b(l,626,r,645,6,184,'brick')
    b(-790,626,-620,645,134,184,'stone')
    b(961,-645,980,94,6,184,'brick')
    for l,r in [(-980,-451),(-275,648),(796,980)]:b(l,-645,r,-626,6,184,'windows',sides={3:'inside'})
    for l,r in [(-451,-275),(648,796)]:
        b(l,-645,r,-626,137,184,'silver')
        b(l-61,-727,r+61,-645,154,169,'stone')
        u=(l+r)//2
        b(u-110,-729,u+110,-724,170,213,'iron',sides={2:title},mode='fit')
    for l,r in [(-423,-256),(-86,528),(668,980)]:
        b(l,77,r,94,6,184,'windows',sides={2:'inside'})
        b(l,95,l+29,131,0,1044,'stone')
    for l,r in [(-256,-86),(528,668)]:
        b(l,77,r,94,137,184,'silver')
        b(l-36,94,r+36,178,157,174,'stone')
    for u in (-444,-279,641,797,-4,259,958):
        b(u-14,-681,u+14,-645,184,1049,'stone')
    for z in (396,604,812):b(-963,-701,962,-681,z,z+16,'silver')
    # Open 111 and 105. Two front doors to each room and clear aisles.
    for l,r,n in [(-273,150,111),(238,638,105)]:
        u=(l+r)//2
        for a in (l,r-12):b(a,-626,a+12,-306,6,184,'inside')
        b(l+115,-321,r-115,-307,6,184,'inside')
        b(l,-321,r,-307,126,184,'inside')
        panel(u,-305,n,'教室',3)
        import lectures
        lectures.xinyuan(s,x,y,l,r,n)
    # The distribution plan marks 107/109 as rest spaces and 113 as duty.
    b(154,-555,235,-416,6,41,'wood',sides={0:'lounge'},mode='fit')
    b(-959,-625,-460,-310,6,184,'inside',sides={3:'glazing'})
    for u,n in [(-872,115),(-708,114),(-533,113)]:
        panel(u,-307,n,'值班室' if n==113 else '教室',3)
    for a,A,n in [(-80,127,110),(127,346,108),(346,512,106)]:
        b(a,-130,A,77,6,184,'inside',sides={2:'glazing'})
        panel((a+A)//2,-132,n,'教室')
    b(695,-117,960,77,6,184,'tile')
    panel(821,-119,104,'卫生间')
    b(810,-626,961,-300,6,184,'inside')
    b(858,-611,949,-585,6,128,'silver',sides={3:'locker'},mode='fit')
    # West return flanked by three west classrooms and two east classrooms.
    for j,pairs in [(-1,[(12,213,117),(213,417,119),(417,626,121)]),
                    (1,[(170,397,118),(397,626,120)])]:
        for a,A,n in pairs:
            l,r=(-962,-793) if j<0 else (-609,-442)
            b(l,a,r,A,6,184,'inside',sides={int(j<0):'glazing'})
            panel(r+2 if j<0 else l-2,(a+A)//2,n,'教室',int(j<0))
    for u,v in [(-698,490),(-698,129),(-774,-204),(-347,-212),(71,-210),(511,-211),(816,-201)]:
        b(u-52,v-8,u+52,v+8,177,184,'tube')
        s.gallery_lights.append((x+u,y+v,135,(58,73,74),304))
    b(-137,-110,-80,-33,6,132,'iron',sides={0:'vending'},mode='fit')
    b(-608,381,-605,450,56,107,'silver',sides={0:'notice__3'},mode='fit')

    b(-779,-309,-752,-305,59,94,'silver',sides={3:'notice__1'},mode='fit')
    s.waypoints.extend([('信远Ⅰ区西廊',x-700,y+431),('信远Ⅰ区门厅',x-354,y-214)])

