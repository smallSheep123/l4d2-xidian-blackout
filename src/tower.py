"""Independent east- and westbound stairs at opposite ends of each floor."""
from interior_models import MODELS

def extend(s,prop,sign,key,x,y,a,c,h,front):
    A,C=a-16,c-16
    bounds=(x-A,y-C,x+A,y+C)
    from wings import LEVELS,place
    dorm=key=='zy'
    prefix=s.styles['name_'+key][0].split(' · ')[0]
    last=LEVELS[key]
    cap=h-13
    # North and south stairs run in opposite directions. Thin, stacked
    # treads leave the full headroom of the flight immediately below.
    b=s.box
    b(x-a,y-c,cap,x+a,y+c,h,front,structural=True,sides={4:'ceiling'})
    for j in (-1,1):
        b(x-a,y+j*(C+8)-8,414,x+a,y+j*(C+8)+8,cap,'windows',sides={2 if j==1 else 3:'inside'})
        b(x+j*(A+8)-8,y-C,414,x+j*(A+8)+8,y+C,cap,'brick',sides={0 if j==1 else 1:'inside'})
    for level in range(2,last+1):
        z=206+(level-2)*208
        inside=min(187,cap-z)
        label=sign('level'+str(level),str(level),str(level)+'F')
        def box(u,v,w,d,H,m,detail=None,t=0,axis=1):
            prop(x+u,y+v,z+t,w,d,H,m,detail,axis)
        def model(kind,i,u,v,t,yaw):
            s.prop(kind,MODELS[kind][i],x+u,y+v,z+t,yaw)
        def light(u,v,t,col,r=266):
            s.gallery_lights.append((x+u,y+v,z+t,col,r))
        if level>2:
            stairs=[]
            s.upper.append(dict(bounds=bounds,z=z,from_z=z-208,stairs=stairs))
            # Slab with two stair wells 312 x 164.
            b(x-A,y-C+164,z-21,x+A,y+C-164,z,'floor',sides={4:'ceiling'})
            for j in (-1,1):
                center=y+j*(C-82)
                for p in (-1,1):
                    lo,hi=sorted([x+p*156,x+p*A])
                    b(lo,center-82,z-21,hi,center+82,z,'floor',sides={4:'ceiling'})
                stairs.append((x-j*156,center,j,0,164,13,24,16))
                for n in range(13):
                    z2=z-208+(n+1)*16
                    xx=x+j*(-144+n*24)
                    step=b(xx-12,center-82,z2-16,xx+12,center+82,z2,'stone' if n%4!=3 else 'iron')
                    # Reverse risers and stepped undersides are enclosed between
                    # the exterior wall and inner spine. BSP uses a sloping soffit.
                    step.tread_direction=j
                # Enclosed stair spine protects players from the open edge.
                box(0,j*(C-163),314,20,208,'inside',t=-208)
                if level==last:
                    box(0,j*(C-163),314,20,52,'iron')
                    box(-j*150,j*(C-82),12,152,52,'iron')
                s.waypoints.append((prefix+str(level)+'楼梯口'+str(j),x+j*231,center,z))
        for j in (-1,1):
            # Both approaches show a number painted on the wall.
            box(318*j,(C-2)*j,30,4,38,'inside',label,t=74)
            light(j*225,j*(C-87),142,(93,63,35) if (level+j)%3 else (37,63,73))
            if level>2:
                box(j*262,j*(C-84),101,13,5,'tube',t=inside-6)
        # Recessed night views avoid blank walls in the ends of the upper wings.
        # All panes have one visible side. Keep clear of both 2F outside doorways.
        from source import HIDE
        for j in (-1,1):
            for q in (-1,1):
                u=x+j*(A-192)
                v=y+q*(C-1)
                view='innerpane_warm' if (j+q+level+len(key))%5==1 else 'innerpane_cold'
                b(u-120,v-1,z+45,u+120,v+1,z+141,HIDE,sides={2 if q>0 else 3:view},mode='fit')
            if level>=3:
                v=y+168*j if key in ('d','lib') else y
                u=x+j*(A-1)
                b(u-1,v-120,z+46,u+1,v+120,z+142,HIDE,
                  sides={int(j<0):'innerpane_cold' if j>0 else 'innerpane_warm'},mode='fit')
        if level==2:continue
        signum=1 if level%2 else -1
        # Stock paper decals project several metres across a hall. Give each
        # loose page its physical size and place it off the centre of the aisle.
        px=x+signum*(175+(level*37+x)%93)
        py=y+signum*(71+(level*23+y)%79)
        b(px-7,py-10,z,px+7,py+10,z+1,HIDE,sides={5:'paper'},mode='fit')
        if (level+len(key))%3==0:
            b(px+12,py-20,z,px+32,py-6,z+1,HIDE,sides={5:'paper'},mode='fit')
        if (level*7+x//36)%5==0:
            s.ent('infodecal',x-197*signum,y+42*signum,z+1,texture='decals/bloodstain_001')
        if key not in ('f','zy') and (key,level)!=('b',3):
            place(s,key,level,x,y,A,C,z,inside)
            continue
        subject=(['四人间','盥洗间','自习区','晾衣间'] if dorm else
                 ['阶梯教室' if key=='b' else '通信实验室','仪器室','微电子实验室'])[level-3]
        s.points.append((prefix+' '+str(level)+'F · '+subject,x-253,y-84,16,z))
        s.waypoints.append((prefix+str(level)+'层走道',x,y-111,z))
        if key=='b' and level==3:
            from lecture_rebuild import b3
            b3(s,x,y,z,A,inside)
            continue
        if dorm and level==3:
            s.points[-1]=(s.points[-1][0],x-239,y-22,171,z)
            from roomlife import suite
            suite(s,x,y,A,C,z,level,inside)
            light(0,0,150,(87,57,30),361)
            s.ent('weapon_pain_pills_spawn',x+92,y-73,z+9,spawnflags=2,count=1,solid=6,angles='0 34 90')
            continue
        # A cross-corridor with returns. The exits turn away from each other.
        tone=(51,69,75) if (level%2==0)^dorm else (87,57,30)
        for j in (-1,1):
            box(j*(A-191),0,14,292 if dorm else 222,187,'inside')
            box(j*(A-183),0,2,96,44,'iron','notice',t=63,axis=0)
            box(j*226,0,141,23,6,'tube',t=181)
            light(j*243,0,150,tone,361)
            box(j*(A-42),-j*(52 if dorm else 224),76,176,128,'silver','locker' if (j+level)%2 else 'rack',axis=0)
            box(j*(A-32),j*264,51,124,92,'iron','radiator',axis=0)
            light(j*(A-66),j*185,113,(43,37,27),193)
        if dorm:
            for j in (-1,1):
                box(j*365,j*115,12,270,187,'inside')
                box(j*398,-j*271,141,49,129,'silver','locker' if level!=6 else 'vending')
                box(j*475,j*199,142,49,5,'birch',t=35)
                for k in (-1,1):box(j*475+61*k,j*199,6,42,35,'iron')
                model('chair',1,j*474,j*145,0,76 if j>0 else -82)
                model('books',1,j*442,j*198,40,21)
                if level==5:
                    from interior_models import workstation
                    workstation(s,x+j*243,y+j*185,z,j,True)
                elif level==4:
                    box(j*236,j*194,184,57,33,'tile','counter')
                    box(j*236,j*204,183,38,3,'silver',t=33)
                    for k in (-1,1):box(j*236+k*42,j*215,4,6,14,'iron',t=36)
                else:
                    box(j*245,j*212,178,46,79,'wood','locker')
                    for k in (-1,1):box(j*245+k*77,j*212,4,4,71,'iron',t=79)
                    box(j*245,j*212,160,5,4,'silver',t=150)
                    box(j*209,j*212,65,7,55,'sage',t=95)
                    box(j*286,j*212,53,7,43,'blue',t=107)
            if level==5:
                box(0,0,108,67,7,'birch',t=34)
                for k in (-1,1):box(43*k,0,8,59,34,'wood')
                model('books',0,17,0,41,15)
        else:
            if level==5:
                box(0,0,308,12,111,'iron','blackboard',t=49)
                box(0,0,308,15,49,'wood')
            else:
                # Island instrument benches with freestanding test gear.
                box(0,0,304,72,39,'wood','locker')
                box(0,0,310,77,5,'birch',t=39)
                for j in (-1,1):
                    box(j*81,0,96,43,44,'iron','lab',t=44)
                    model('books',1,j*18,0,46,7)
                    box(j*82,0,83,44,3,'black',t=88)
                    for n in (-1,1):box(j*82+36*n,0,4,26,3,'iron',t=91)
            for j in (-1,1):
                for k in (-1,1):
                    u=j*(405 if level!=5 else 442)
                    v=k*142
                    box(u,v,152,52,5,'birch',t=34)
                    for p in (-1,1):box(u+p*68,v,7,44,34,'iron')
                    model('chair',0 if level==3 else 1,u,v-k*47,0,k*79)
                    if level in (3,4,5):
                        model('monitor',0,u,v,39,-k*82)
                        model('keyboard',0,u,v-k*17,39,-k*84)
                        box(j*595,k*198,71,73,153,'black','rack')
                    else:
                        model('books',0,u-24,v,39,11*j*k)
                        model('mug',0,u+28,v-8,40,82)
                if level==3:
                    box(j*268,0,71,56,102,'iron','rack')
                elif level==5:
                    box(j*272,0,109,84,34,'birch')
                    model('books',1,j*270,0,34,j*18)
                else:
                    box(j*258,0,82,72,132,'iron','rack')
        # The deepest route has a weapon cache. Each floor offers a reason to detour.
        item=(['pain_pills','first_aid_kit','pipe_bomb','rifle_m60'] if dorm else
              ['adrenaline','molotov','first_aid_kit','grenade_launcher'])[level-3]
        bx,by=(A-99,-210) if dorm else (A-104,-40)
        box(bx,by,97,52,32,'wood')
        box(bx,by,101,55,4,'iron',t=32)
        s.ent('weapon_'+item+'_spawn',x+bx,y+by,z+44,spawnflags=2,count=1,solid=6,angles='0 14 90')

