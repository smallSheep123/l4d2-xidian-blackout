"""Walkable upper floors for focal buildings. Two independent, opposing stairs each."""
from source import output

LEVEL=206
PROGRAMS={
    'lib':('综合阅览室','READING ROOM','wood'),
    'dx':('分区大厅','RECEPTION','tile'),
    'ht':('海棠书吧','READING LOUNGE','birch'),
    'g':('软件实训室','SOFTWARE LAB','floor'),
    'd':('校园广播站','STUDIO   /   FM 103.1','carpet'),
    'b':('普通教室','CLASSROOM','floor'),
    'f':('物理实验教学中心','PHYSICS LAB','carpet'),
    'zy':('宿舍自习室','STUDY LOUNGE','birch'),
    'zcant':('风味档口','DINING','tile'),
}

def second(s,prop,sign,key,zh,x,y,a,c,h,front):
    b=s.box
    label,en,floor=PROGRAMS[key]
    z=LEVEL
    end=393
    half=82
    A,C=a-16,c-16
    bounds=(x-A,y-C,x+A,y+C)
    ramps=[]
    s.upper.append(dict(bounds=bounds,z=z,stairs=ramps))
    def obj(u,v,w,d,height,m,signage=None,base=0,axis=1):
        prop(x+u,y+v,z+base,w,d,height,m,signage,axis)
    # Upper floor slab stops at the edges of both stair runs.
    b(x-A,y-c-18,184,x+A,y+c+18,z,floor,sides={4:'ceiling'})
    from wings import LEVELS,place
    tower=key in LEVELS
    if tower:
        from tower import extend
        extend(s,prop,sign,key,x,y,a,c,h,front)
    else:
        b(x-a-12,y-c-12,end,x+a+12,y+c+12,end+21,'stone',sides={4:'ceiling'})
        b(x-a,y-c,end+21,x+a,y+c,h,front,structural=True)
    card=sign('u'+key,'2F · '+label,en)
    for j in (-1,1):
        side=x+j*a
        center=y-(226 if key=='dx' else j*226)
        u0,u1=sorted([side,side-j*16])
        lo,hi=sorted([side+j*18,side-j*16])
        for v0,v1 in ((y-c,center-half),(center+half,y+c)):
            b(lo,v0,184,hi,v1,z,'stone',sides={4:'ceiling'})
            b(u0,v0,z,u1,v1,end,'windows',sides={0 if j==1 else 1:'inside'},mode='tile')
        b(u0,center-half,z+122,u1,center+half,end,'iron')
        prop(side+j*3,center,z+135,6,118,32,'iron',card,axis=0)
        b(x-A,y+j*(c-8)-8,z,x+A,y+j*(c-8)+8,end,'windows',sides={2 if j==1 else 3:'inside'},mode='tile')
        for d in (-1,1):
            if not tower:obj(d*(A-192),j*(C-5),287,10,101,'silver','blind',base=55)
            obj(d*(A-190),j*(C-12),302,21,6,'birch',base=49)
        # Freestanding staircase. 17 treads, 12 HU rise, with side parapets.
        sx=x+j*(A+408)
        ramps.append((sx,center,-j,0,164,17,24,12))
        for t in range(17):
            xx=sx-j*(12+24*t)
            prop(xx,center,0,24,164,(t+1)*12,'stone' if t%4!=0 else 'deck')
        for side_j in (-1,1):
            for k in range(4):
                xx=sx-j*(54+108*k)
                prop(xx,center+side_j*89,0,108,14,88+54*k,'iron')
        if key=='d' and j==-1:
            # Approaching D from the auditorium, the diagonal desire line
            # used to cut through a free-standing directory. Use the actual
            # northern stair balustrade and keep it below the handrail.
            plate=b(sx+6,center+96,54,sx+102,center+102,80,'iron',
                    sides={3:card},mode='fit')
            plate.visual_only=True
        else:
            prop(sx+j*6,center+154,0,5,5,93,'iron')
            prop(sx+j*6,center+154,93,6,96,26,'blue',card,axis=0)
        # Mark outside and inside both entrances for the navigation checks.
        s.waypoints.append((zh+'外梯'+str(j),sx+j*55,center))
        s.waypoints.append((zh+'二层入口'+str(j),x+j*(A-61),center,z))
        for k in ([-1,1] if tower else [-1,0,1]):
            obj(k*int(A*.61),j*(C//2),163,29,7,'tube',base=180)
            s.ent('light',x+k*int(A*.61),y+j*C//2,z+151,_light='238 223 204 230')
    s.points.append((zh.split(' · ')[0]+' 2F · '+label,x,y-67,90,z))
    s.waypoints.append((zh+'二层大厅',x,y,z))
    def desk(u,v,pc=False):
        from interior_models import workstation
        workstation(s,x+u,y+v,z,1,pc,False,key=='lib')
    if key in ('dx','ht','g','b'):
        place(s,key,2,x,y,A,C,z,187)
    elif key=='lib':
        # Staggered open stacks around a broad study aisle.
        for j in [-1,1]:
            for k in range(3):
                for q in (-1,1):
                    obj(j*(343+k*168),q*(C-153-60*(k%2)),156,45,118,'wood','books')
            desk(j*372,76)
            desk(j*372,-131)
            obj(j*345,-C+89,196,64,69,'wood','lounge')
        obj(0,C-197,291,14,126,'wood','notice',base=32)
        obj(0,C-241,330,67,51,'wood','podium')
        obj(33,C-238,64,38,3,'paper',base=52)
    elif key=='d':
        # Announcer console, recording booth and redundant rack banks.
        obj(0,C-177,145,6,39,'iron',sign('live','正在播音','ON AIR'),base=103)
        obj(0,C-238,497,97,63,'wood','lab')
        for j in (-1,1):
            obj(j*91,C-225,86,9,52,'black','pc',base=63)
            obj(j*87,C-279,68,13,2,'silver',base=63)
            obj(j*160,C-217,9,9,38,'iron',base=63)
            obj(j*160,C-217,19,23,18,'black',base=101)
            obj(j*353,C-153,75,82,153,'black','rack')
            for i in range(3):
                obj(j*(587+i*111),C-92,82,77,159,'iron','rack')
                obj(j*(524+i*148),-C+133,140,61,66,'wood','lounge')
            obj(j*461,84,16,540,186,'inside')
            obj(j*461,-C+115,16,230,186,'inside')
            obj(j*683,85,434,26,186,'glazing')
            desk(j*697,213,True)
            desk(j*697,-156)
            obj(j*347,-C+115,203,74,68,'wood','lounge')
        obj(0,-C+235,219,61,31,'birch')
    elif key=='f':
        for j in (-1,1):
            for k in (-1,1):
                u=j*357
                obj(u,k*138,202,62,36,'wood','locker')
                obj(u-47*j,k*138,77,40,37,'iron','lab',base=36)
                obj(u+45*j,k*138,72,21,6,'black',base=36)
                for col in (-1,1):obj(u+45*j+col*27,k*138,4,5,24,'silver',base=42)
                s.prop('chair','models/props_interiors/chair_office2.mdl',x+u,y+k*85,z,90*k)
            obj(j*409,C-29,204,48,145,'silver','locker')
            obj(j*627,0,62,113,134,'iron','rack',axis=0)
    elif key=='zy':
        for j in (-1,1):
            for k in range(2):desk(j*247,266-193*k,k==0)
            obj(j*417,-C+124,178,73,81,'wood','lounge')
            obj(j*466,-C+44,136,71,139,'silver','locker')
            obj(j*448,C-65,80,64,144,'iron','vending')
        obj(0,-C+224,208,70,32,'birch')
    else:
        from roomlife import _Room
        meal=_Room(s,x,y,z,1)
        # Two six-bay fascias over a continuous counter. Set the kitchen
        # in front of the existing window sills and keep both side doors clear.
        meal.service(C-38,'night',120)
        for v in (-269,-158,118):meal.row(v,4,True,96)
        for j in (-1,1):
            obj(j*531,-C+57,69,63,125,'black','vending')
    item={'dx':'pain_pills','ht':'adrenaline','g':'molotov','lib':'adrenaline','d':'first_aid_kit','b':'pipe_bomb','f':'pain_pills','zy':'molotov','zcant':'first_aid_kit'}[key]
    s.ent('weapon_'+item+'_spawn',x+63,y-67,z+9,spawnflags=2,solid=6,count=1,angles='0 30 90')


