"""Higher floors at the library, central teaching group and residential halls.
Keep both return stairs and the transverse escape paths clear on every level.
"""
from source import HIDE
from interior_models import workstation,MODELS

LEVELS={'lib':4,'b':5,'d':4,'f':5,'g':7,'zy':6,'dx':6,'ht':7}
ROOMS={
    'lib':('综合阅览室','西军电文库','455  职工小家'),
    'b':('普通教室','阶梯教室','普通教室','研讨教室'),
    'g':('软件实训室','323  讨论室','计算机房','网络实验室','实验室','实验室'),
    'd':('校园广播站','小报告厅','录音室'),
    'dx':('分区大厅','宿舍走廊','宿舍套间','宿舍走廊','晾衣间'),
    'ht':('海棠书吧','公共活动室','四人间','四人间','琴房','连廊')
}

def place(s,key,floor,x,y,A,C,z,ceiling):
    title=ROOMS[key][floor-2]
    prefix=s.styles['name_'+key][0].split(' · ')[0]
    if floor>2 and (key,floor)!=('ht',7):
        s.points.append((f'{prefix} {floor}F · {title}',x-87,y-51,20,z))
        s.waypoints.append((prefix+str(floor)+'层走道',x,y,z))
    if (key,floor)==('ht',7):s.waypoints.append(('海棠公寓7层走道',x,y,z))
    def solid(u,v,w,d,h,mat,base=0,panel=None,face=2):
        return s.box(x+u-w/2,y+v-d/2,z+base,x+u+w/2,y+v+d/2,z+base+h,
                     mat,mode='fit' if panel else 'tile',sides={face:panel} if panel else None)
    def prop(k,name,u,v,t=0,yaw=0):
        s.prop(k,'models/props_'+name+'.mdl',x+u,y+v,z+t,yaw)
    def light(u,v,h,col,rad):
        s.gallery_lights.append((x+u,y+v,z+h,col,rad))
    def sign(u,v,code,label):
        s.styles[code]=(label,str(floor)+'F')
        solid(u,v,124,2,31,'silver',89,code)
    def table(u,v,side=1,pc=False,books=False):
        workstation(s,x+u,y+v,z,side,pc,False,books)
    def seat(u,v,j):
        prop('sofa','interiors/sofa0'+str(1+int(j>0)),u,v,0,-j*90)
        solid(u,v,102,40,35,HIDE)
    def storage(u,v,j):
        solid(u,v,138,39,115,'wood',0,'books',2 if j>0 else 3)
        prop('books','interiors/books02',u-36,v,115,10)
    def files(u,v,j):
        prop('filegroup','office/filecabinet01group',u,v,0,0 if j<0 else 180)
        solid(u,v,26,63,62,HIDE)
        prop('books','interiors/books01',u,v,63,92)
    def rack(u,v,j):
        solid(u,v,65,70,145,'iron',0,'rack',int(j<0))
    def wash(u,v,j,count):
        for i in range(count):
            pos=u+(i-(count-1)/2)*39
            prop('washer','interiors/washer',pos,v,0,-90*j)
            if i%2==0:prop('dryer','interiors/dryer',pos,v,79,-90*j)
        solid(u,v,count*39,32,53,HIDE)
    def sample(u,v,j):
        solid(u,v,157,44,36,'wood',0,'locker',2 if j>0 else 3)
        solid(u,v,164,52,4,'silver',36)
        solid(u-35*j,v,59,31,31,'iron',40,'lab',2 if j>0 else 3)
        prop('books','interiors/books01',u+32*j,v,40,(-1+j)*90)
        prop('flask','interiors/waterbottle',u+60*j,v,41,-90*j)
    # Warm landing spill and a cooler strip above the central aisle.
    if floor>2:
        for j in (-1,1):
            solid(j*274,-40,136,19,5,'tube',ceiling-6)
            light(268*j,-40,ceiling-39,(47,68,82) if floor%2 else (74,64,39),393)
    for j in (-1,1):
        light((A-230)*j,j*161,ceiling-51,(54,61,59) if j==1 else (64,41,32),368)
    # Central return faces the transverse aisle, exactly in front of the stair partition.
    back=C-173
    if floor==LEVELS[key]:
        solid(0,back+6,139,12,73,'iron',50)
    if key=='dx' and floor in (3,4,5):
        sign(0,104,f'annex_{key}{floor}','丙室')
    elif key=='dx' and floor==2:
        sign(-85,back-1,'annex_dx2','总服务台')
        solid(75,back-1,144,2,88,'silver',51,'hallpapers1')
        prop('luggage','unique/airport/luggage2',146,118,0,27)
        prop('luggage','unique/airport/luggage4',183,112,0,-12)
        prop('opencase','waterfront/suitcase_open',224,114,0,-34)
        prop('litter','fairgrounds/garbage_pile01',280,72,0,17)
        prop('chair','interiors/chair_office2',-175,212,0,-86)
        solid(-111,266,71,45,39,'birch',0,'locker')
        prop('printer','interiors/printer',-111,266,39,0)
        light(-146,173,125,(112,77,50),301)
    else:sign(0,back-1,f'annex_{key}{floor}',title)
    if key in ('b','g'):
        for j in (-1,1):
            # Two wings with separate exits around the teaching screen.
            side=j*(A-304)
            solid(side,0,16,310,ceiling,'inside')
            solid(side-j*10,0,4,182,84,'iron',56,'blackboard' if floor!=5 else 'lab',int(j<0))
            for q in (-1,1):
                if key=='b' or (key=='g' and floor==3):
                    if q==1:
                        from roomlife import _Room
                        aisle=_Room(s,x,y,z,j,True)
                        for r in range(4):aisle.row(261+r*92,2,gap=58)
                elif key=='g' and floor>=6:
                    table(j*353,q*176,q,True)
                    if floor==6:table(j*532,q*176,q,True)
                    else:sample(j*549,q*176,q)
                    table(j*253,q*82,q,True)
                elif key=='g' or floor==4:
                    table(j*352,q*153,q,floor!=3,floor==3)
                    table(j*521,q*153,q,floor!=3,floor==3)
                else:
                    sample(j*384,q*169,q)
                    table(j*523,q*144,q,True)
                if key=='b' or (key=='g' and floor==3):
                    seat((A-147)*j,q*254,q)
                elif floor in (5,7):
                    rack(j*(A-93),q*149,j)
                    rack(j*(A-93),q*57,j)
                else:
                    files(j*(A-110),q*105,j)
            if key=='g' and floor==3:
                code='annex_g3'+str(j)
                s.styles[code]=('335  讨论室' if j<0 else '347  讨论室','3F')
                solid(side-j*9,0,2,124,31,'silver',149,code,int(j<0))
            else:
                solid(j*439,j*(C-47),216,48,111,'iron',0,'locker',2 if j>0 else 3)
    elif key=='lib':
        for j in (-1,1):
            # Enclosed end rooms and parallel stack aisles.
            u=j*752
            solid(u,0,14,558,ceiling,'inside')
            solid(u-j*9,0,4,144,87,'iron',63,'notice',int(j<0))
            # Library trolley and a low reference shelf facing the window aisle.
            if floor==3:
                storage(j*252,j*413,j)
                s.prop('filebox','models/props/cs_militia/newspaperstack01.mdl',x+j*287,y+j*412,z+115,9*j)
            if floor==3:
                for q in (-1,1):
                    storage(j*426,q*432,q)
                    storage(j*575,q*432,q)
                    table(j*575,q*147,q,False,True)
                    # Glass display cases of bound papers, flanked by shelf aisles.
                    solid(j*314,q*201,150,57,43,'wood',0,'books',2 if q==1 else 3)
                    solid(j*314,q*201,153,60,4,'iron',43)
                    solid(j*314,q*204,110,26,3,'paper',47)
                    prop('books','interiors/books01',j*350,q*224,47,0 if q==1 else 180)
                    files(j*989,q*112,j)
                seat(j*882,j*455,j)
            else:
                for q in (-1,1):
                    # Four workstations, privacy return panels and task lights.
                    table(j*499,q*211,q,True)
                    solid(j*422,q*202,10,174,91,'silver',0,'blind',int(j==1))
                    s.boxes[-1].mats[int(j<0)]='xdu/blind'
                    prop('desklamp','interiors/lamp_table01',j*530,q*218,32,25)
                    storage(j*635,q*501,q)
                    seat(j*899,q*362,q)
                    files(j*986,q*143,j)
                solid(j*494,0,114,48,37,'wood',0,'counter')
                prop('printer','interiors/printer',j*502,0,37,0 if j<0 else 180)
        if floor==3:
            for j in (-1,1):
                solid(j*71,-back+56,126,75,51,'wood',0,'locker',3)
                prop('books','interiors/books02',j*70,-back+55,51,0)
    elif key=='d':
        for j in (-1,1):
            solid(j*706,0,18,604,ceiling,'inside')
            if floor==3:
                solid(j*697,0,6,427,107,'wood',44,'blackboard',int(j<0))
                from roomlife import _Room
                aisle=_Room(s,x,y,z,j,True)
                for r in range(4):aisle.row(244+r*89,2,gap=57)
                solid(j*619,0,72,49,51,'wood',0,'podium',int(j<0))
            else:
                solid(j*711,0,14,357,107,'iron',34,'blind',int(j<0))
                for q in (-1,1):
                    table(j*493,q*171,q,True)
                    rack(j*274,q*225,j)
                    seat(j*872,q*258,q)
            for q in (-1,1):
                rack(j*1078,q*215,j)
                files(j*1098,q*87,j)
    else:
        sleeping=(key,floor) in (('dx',3),('dx',4),('dx',5),('ht',4),('ht',5))
        if sleeping:
            from roomlife import suite
            suite(s,x,y,A,C,z,floor,ceiling,key)
            if key=='dx':
                solid(-61,-back+27,127,34,123,'silver',0,'keybank',3)
        for j in (() if sleeping else (-1,1)):
            solid(j*460,0,15,298,ceiling,'inside')
            if key=='dx' and floor in (2,6):
                if floor==2:
                    s.styles['annex_zone'+str(j)]=('Ⅰ 区' if j>0 else 'Ⅱ 区','2F')
                    solid(j*322,209,143,38,142,'silver',0,'keybank')
                    solid(j*322,191,149,6,31,'iron',141,'annex_zone'+str(j))
                    seat(j*295,-151,-1)
                    if j<0:
                        solid(-187,164,132,51,39,'wood',0,'counter')
                        prop('books','interiors/books01',-216,164,39,4)
                        prop('desklamp','interiors/lamp_table01',-141,170,39,43)
                else:
                    for q in (-1,1):
                        solid(j*309,q*144,174,47,62,'silver',0,'locker',2 if q==1 else 3)
                        for p in (-1,1):solid(j*309+79*p,q*144,4,4,84,'iron',62)
                        solid(j*309,q*144,162,5,4,'silver',146)
                        for n,color in enumerate(['sage','blue','tile']):
                            solid(j*309+(n-1)*49,q*144,39,4,34+9*n,color,112-9*n)
                seat(j*593,j*166,j)
            else:
                for q in (-1,1):
                    table(j*289,q*119,q,floor==4,floor in (2,4))
                    if floor!=6:storage(j*361,q*321,q)
                if floor==6:
                    prop('piano','furniture/piano',j*614,0,1,0 if j==-1 else 180)
                    solid(j*614,0,46,83,70,HIDE)
                else:
                    seat(j*601,j*159,j)
                    files(j*642,-j*131,j)
        if (key,floor)==('ht',3):
            # Common room with mismatched seating and a piano.
            prop('piano','furniture/piano',0,-back+46,1,90)
            solid(0,-back+46,83,45,70,HIDE)
    # Supplies on a low case across from the landing. Avoid the main entry and fire lanes.
    if floor>2:
        px,py=86,-back+117
        if key=='lib' and floor==3:py+=47
        prop('case','fairgrounds/anvil_case_32',px,py,0,-7)
        solid(px,py,30,30,31,HIDE)
        kind=['pain_pills','adrenaline','pipe_bomb','molotov','first_aid_kit'][(floor+len(title))%5]
        s.ent('weapon_'+kind+'_spawn',x+px,y+py,z+39,angles='0 33 90',count=1,solid=6,spawnflags=2)

