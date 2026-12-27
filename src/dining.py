"""Dining halls. Documented uses, playable aisle and stair locations adapted."""
from source import HIDE
from roomlife import _Room

def upper(s,key,x,y,a,c,h,zh):
    def b(l,d,z,r,t,H,m,**kw):return s.box(x+l,y+d,z,x+r,y+t,H,m,**kw)
    mint=key=='dxc'
    trim='sage' if mint else 'blue'
    A=a-20
    f=-74
    stairs=[]
    # Stairs are in the open entrance hall. The shortened upper floor keeps
    # the two ground-level side exits and its central street unobstructed.
    b(-a-12,f,184,a+12,c+15,206,'tile',sides={4:'ceiling'},structural=True)
    b(-a,-c,394,a,c,h,'faculty',sides={4:'ceiling'},structural=True)
    # Cut the old fascia into piers around the two clear wells.
    q=325 if mint else 267
    for L,R in [(-a,-q-73),(-q+73,q-73),(q+73,a)]:
        # Only the outermost returns are facade. The four returns between
        # piers line the stairs and share the upper hall's wall finish.
        faces={4:'ceiling',3:'inside'}
        if L>-a:faces[0]='inside'
        if R<a:faces[1]='inside'
        b(L,-c,184,R,f,394,'faculty',sides=faces,structural=True)
    b(-a,c-20,206,a,c,394,'windows',sides={2:'inside'},structural=True)
    s.upper.append(dict(bounds=(x-A,y+f,x+A,y+c-20),z=206,stairs=stairs))
    for j in (-1,1):
        u=q*j
        b(u-73,-c,184,u+73,f-312,394,'faculty',sides={4:'ceiling',3:'glazing'},structural=True)
        b(j*(a-10)-10,f,206,j*(a-10)+10,c-20,394,'windows',sides={int(j<0):'inside'},structural=True)
        stairs.append((x+u,y+f-312,0,1,146,13,24,16))
        for i in range(13):
            v=f-312+i*24
            o=b(u-73,v,6,u+73,v+24,min(206,16*(i+1)),'stone',sides={5:'arena_tread',2:'arena_riser'},mode='fit',structural=True)
        for k in (-1,1):
            v=u+77*k
            b(v-4,f-312,6,v+4,f,184,'tile')
        s.gallery_lights.extend([(x+u,y-198,187,(52,67,56),194),(x+u,y+78,352,(65,64,47),292)])
        b(u-108,26,387,u+108,46,394,'tube')
        # Bussed dishes and lost items at the foot of the stairs.
        u=j*(a-100)
        m=_Room(s,x+u,y,6,-1)
        m.prop('cart',0,345,path='equipment/cart_utility_01')
        m.prop('bin',0,254,path='interiors/trashcankitchen01')
        m.prop('litter',j*16,198,1,32,path='fairgrounds/garbage_pile01')
        m.solid(0,303,72,162,36,HIDE)
        m.solid(0,418,113,54,114,'silver',0,'vending')
        m.prop('mop',j*-83,414,0,28,path='unique/mopbucket01')
        s.gallery_lights.append((x+u,y-302,113,(64,57,38),236))
        # Upstairs flanks. Tables stay out of both stair landings.
        m=_Room(s,x+j*(a-148),y,206,1)
        m.solid(0,115,199,92,30,HIDE)
        for off in (-46,46):
            m.prop('folding',off,115,path='interiors/table_folding')
            for k in (-1,1):m.prop('chair',off+9*k,115+k*36,0,180 if k==-1 else 0,2)
        m.prop('plate',12,112,31,path='fairgrounds/garbage_paper_plate')
        m.prop('bag',35,55,0,23,path='collectables/backpack')
    m=_Room(s,x,y,206,1)
    if mint:
        m.service(c-32,'dxc2',133,key)
        for j in (-1,1):
            r=_Room(s,x+j*572,y,206,1)
            r.solid(0,c-93,174,82,46,'silver',0,'hatch',top='trays')
            r.prop('pot',-34,c-90,47,path='misc/pot-1')
            r.prop('register',32,c-86,47,180,path='interiors/cashregister01')
        m.mint_tables(129)
    else:
        for j in (-1,1):_Room(s,x+j*366,y,206,1).service(c-32,'hc2' if j<0 else 'late',116,key)
        m.row(125,3,True,66)
    s.waypoints.append((zh+'二层大厅',x,y+39,206))
    s.ent('weapon_pain_pills_spawn',x-5,y+217,211,spawnflags=2,solid=6,count=1)

def facets():
    from math import cos,sin,tau
    for centre in (-5381,-4411):
        for dx in (-201,-105,105,201):
            for y in (11476,11546):
                a=-4896-(y-11328)
                b=11448+round((centre+dx+4896)*1344/1690)
                def p(i,z,r):return round(a+cos(i*tau/9)*r,2),round(b+sin(i*tau/9)*r,2),z
                for i in range(9):
                    yield (p(i,24,10),p(i,28,11),p(i+1,28,11),p(i+1,24,10)),'blue'
                    yield (p(i+1,28,11),p(i,28,11),(a,b,28)),'blue'

def details(s):
    for key,x,y,w,d in s.buildings:
        if key not in ('hc','dxc','zcant'):continue
        name=s.styles['name_'+key][0]
        for j in (-1,1):
            for i in (-1,1):
                u=x+j*(147+(w//2-168)//2)+216*i
                v=y+103
                col='nic_siding' if key=='hc' else 'birch' if key=='zcant' else 'nic_ceramic'
                s.box(u-17,v-17,6,u+17,v+17,144 if key=='zcant' else 92,col)
                if key=='zcant':s.box(u-4,v-19,21,u+4,v-17,135,'tube')
                s.box(u-33,v-136,174,u+33,v+256,183,'iron' if key=='hc' else 'birch' if key=='zcant' else 'ceiling').visual_only=True
        if key=='hc':
            for i in range(-3,4):
                u=x+i*209
                s.box(u-4,y-358,173,u+4,y+443,181,'silver').visual_only=True
                s.box(u-2,y+156,129,u+2,y+160,182,'iron').visual_only=True
                s.box(u-26,y+139,125,u+26,y+174,137,'iron',sides={4:'tube'}).visual_only=True
        if key!='zcant':
            s.points.extend([(name+' · 门厅双梯',x,y-30,-98 if key=='hc' else -77,6),
                             (name+' · 二层餐区',x,y-21,90,206)])
        else:
            # West lift shaft beside the outside steps. Closed car.
            u=x-w//2-76
            s.box(u-73,y-298,0,u+73,y-117,558,'glazing',sides={0:'windows',5:'iron'},structural=True)
            for j in (-1,1):
                s.box(u-77,y-207+j*90-6,0,u-67,y-207+j*90+6,563,'silver')
            for z in (0,206,414):
                s.box(u-80,y-278,z,u-73,y-133,z+128,'iron',sides={0:'shutters'},mode='fit')
            s.points.append((name+' · 西门与停用电梯',x-w//2-676,y-93,6,6))
        for j in (-1,1):
            u=x+j*(w//2-73)
            # Return signs do not repeat menus or invent a stall number.
            s.gallery_lights.append((u,y+170,144,(52,68,73),278))
        s.points.append((name+' · 一层横向通道',x-w//2+112,y+9,11,6))

