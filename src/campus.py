"""Spatial layout. Input centres use docs/campus-layout.md, dimensions are Hammer units."""
from source import Scene,SKY,HIDE,output,mat
import math,random
import upstairs
def xy(x,y):return round((x-500)*24),round((y-475)*24)
BOUNDS=(*xy(0,-179),*xy(1000,1000))
START=xy(948,580)
FINALE=xy(77,954)
ESCAPE=xy(29,970)
def make(chapter=0,*,library=False):
    s=Scene()
    if library:s.group="outdoors"
    s.upper=[]
    s.gallery_lights=[]
    s.chapter=chapter
    b=s.box
    def spot(label,x,y,yaw=90,check=True):
        s.points.append((label,x,y,yaw))
        if check:s.waypoints.append((label,x,y))
    def flat(x,y,w,h,z,m,mode='tile'):
        b(x-w/2,y-h/2,0,x+w/2,y+h/2,z,m,mode=mode)
    def pad(x,y,w,h,z,m,mode='tile'):
        flat(*xy(x,y),w*24,h*24,z,m,mode)
    def sign(key,zh,en):
        if key.startswith('room_'):
            from signage import room_title
            zh=room_title(key,zh)
        s.styles[key]=(zh,en)
        return key
    def mark(zh,x,y):s.labels.append((zh,*xy(x,y)))
    def prop(x,y,z,w,d,h,m,front=None,axis=1):
        faces={axis*2:front,axis*2+1:front} if front else None
        b(x-w/2,y-d/2,z,x+w/2,y+d/2,z+h,m,sides=faces,mode='fit' if front else 'tile')
    x0,y0,x1,y1=BOUNDS
    # Enclose the playable campus, keeping the sky material out of the walkable space.
    b(x0,y0,-64,x1,y1,0,'grass',structural=True)
    b(x0-64,y0-64,-64,x0,y1+64,2432,SKY,structural=True)
    b(x1,y0-64,-64,x1+64,y1+64,2432,SKY,structural=True)
    b(x0,y0-64,-64,x1,y0,2432,SKY,structural=True)
    b(x0,y1,-64,x1,y1+64,2432,SKY,structural=True)
    b(x0,y0,2432,x1,y1,2496,SKY,structural=True)
    for x in (x0+12,x1-12):prop(x,(y0+y1)/2,0,24,y1-y0,128,'brick')
    for y in (y0+12,y1-12):prop(0,y,0,x1-x0-48,24,128,'brick')
    for y,l,r in [(580,20,990),(666,141,945),(483,30,940),(813,145,935),(372,12,810),
                  (175,115,775),(70,110,760),(970,12,929),(715,5,372),(270,425,925),(-22,361,790)]:
        pad((l+r)/2,y,r-l,20,1,'asphalt')
        pad((l+r)/2,y,r-l-12,.37,2,'roadpaint')
    for x,l,r in [(145,50,980),(471,60,820),(936,410,813),(967,813,975),(784,15,585),(533,647,998),
                  (14,350,977),(417,60,475),(584,-18,481),(800,673,976),(372,679,975),(977,255,587)]:
        pad(x,(l+r)/2,16,r-l,2,'asphalt')
    # The perimeter road bends around the clinic and the new residence.
    for gy in (813,970):pad(948,gy,54,18,2,'asphalt')
    pad(886,898,160,9,2,'asphalt')
    # Squares and athletic grounds.
    pad(534,734,128,142,3,'stone')
    pad(534,865,56,205,3,'stone')
    pad(535,725,28,132,4,'deck')
    pad(915,580,148,38,3,'stone')
    for cx,cy in ((74,899),(76,445)):
        x,y=xy(cx,cy)
        for j in (-1,1):
            for i in (-1,1):prop(x+134*i,y+975*j,0,8,8,94,'silver')
            prop(x,y+975*j,94,274,8,8,'silver')
        for j in range(4):
            prop(x-1028+j*39,y,0,39,1150,104-j*24,'seat' if j%2 else 'red')
    for title,cx,cy in [('北操场',74,889),('南操场',76,445),('游泳池',70,745),('南区球场',87,288)]:
        mark(title,cx,cy)
    # Shallow ornamental lake, bank and footbridges.
    pad(76,571,42,85,4,'stone')
    pad(87,571,128,11,5,'deck')
    for side in (-1,1):
        prop(*xy(122,571+5*side),5,600,7,42,'wood')
        for i in range(5):prop(*xy(110+6*i,571+5*side),5,15,15,55,'signal')
    # Entry marker faces east. Players enter from the east gate.
    spot('东门 · 战役起点',*START,180)
    spot('礼仪广场',*xy(535,729),-90)
    spot('东门 · 校名石',*xy(993,580),180)
    px,py=xy(968,580)
    prop(px,py,3,128,956,10,'stone')
    prop(px,py,13,100,925,6,'iron')
    prop(px,py,19,62,820,105,'stone',sign('entrance','西安电子科技大学',''),0)
    for i in (-1,1):
        s.sites.append(('bush',px,py+580*i,3,0))
        prop(px-54,py+871*i,0,175,190,141,'glazing')
        prop(px-54,py+871*i,141,318,246,15,'iron')
        prop(px-54,py+871*i,156,322,252,5,'silver')
        prop(px-144,py+871*i,0,15,194,141,'brick')
        prop(px-154,py+871*i,44,9,164,72,'glazing')
        prop(px-199,py+653*i,0,19,19,162,'iron')
        prop(px-199,py+653*i,162,23,23,17,'signal')
        for r in range(4):
            prop(px-152,py+i*(1155+r*220),0,28,29,170,'iron')
            for k in range(6):
                prop(px-152,py+i*(1169+r*220+32*k),0,5,6,139,'iron')
            prop(px-152,py+i*(1246+r*220),119,7,220,9,'iron')
    for j,(cx,cy,zh,en) in enumerate([(8,700,'西门','WEST'),(14,978,'西北门 · 地铁 6 号线','METRO 06'),(529,985,'北门','NORTH'),(986,293,'东南门','SOUTHEAST')]):
        x,y=xy(cx,cy)
        for i in (-1,1):prop(x+224*i if j==2 else x,y if j==2 else y+224*i,0,55,55,152,'iron')
        label=sign(f'gate{j}',zh,en)
        prop(x,y,152,570 if j==2 else 94,94 if j==2 else 570,97,'iron',label,1 if j==2 else 0)
        mark(zh,cx,cy)
    mark('东门',969,580)
    # Multi-entrance buildings. Room layout uses an inward-facing local coordinate system.
    def room(x,y,side,direction,kind,span,depth,idx):
        import roomlife
        if roomlife.fill(s,x,y,side,direction,kind,span,depth,idx):return
        def item(u,v,w,d,h,m,front=None,z=6,axis=1):
            prop(x+u*side,y+v*direction,z,w,d,h,m,front,axis)
        def desk(u,v,w=138,pc=False):
            from interior_models import workstation
            workstation(s,x+u*side,y+v*direction,6,direction,pc,w==134,kind=='reading')
        def poster(key,w=186,h=80):
            item(32,depth-3,w,6,h,'iron',key,z=55)
        item(20,depth//2,154,33,6,'silver',z=178)
        item(20,depth//2,143,24,4,'tube',z=174)
        # Recessed blinds, radiators and a continuous sill at the perimeter.
        item(span//2+8,depth//2,9,min(216,depth-34),94,'iron','blind',z=68,axis=0)
        item(span//2+2,depth//2,18,min(226,depth-29),6,'birch',z=62)
        item(span//2+4,depth//2,13,141,43,'silver','radiator',z=15,axis=0)
        if kind in ('class','lab','reading','office','seminar'):
            if kind in ('class','seminar'):
                poster('blackboard',258,87)
                item(45,depth-65,76,36,49,'wood','podium')
                item(45,depth-65,84,42,5,'birch',z=55)
                item(45,depth-64,25,13,2,'paper',z=60)
                item(32,depth-8,259,9,4,'silver',z=52)
                item(-57,depth-8,17,6,4,'plaster',z=56)
                item(-143,depth-6,36,8,36,'iron','clock',z=123)
            elif kind=='lab':
                poster('lab',186,92)
                item(span//2-45,depth-35,66,58,138,'iron','rack')
            elif kind=='reading':
                for k in range(3):item((k-1)*150,depth-19,148,36,108,'wood','books')
            else:
                poster('notice')
                item(-span//2+73,depth-18,100,32,98,'silver','locker')
            for i in (-1,1):
                desk(i*114,88,136,kind in ('office','lab'))
                if depth>=374 and kind!='office':desk(i*114,189,136,kind=='lab')
            if kind=='office':item(147,depth-53,142,55,60,'wood','lounge')
        elif kind in ('stacks','archive'):
            for u in (-127,88):
                for v in (90,depth-51):item(u,v,158,36,114,'wood','books')
            item(span//2-51,depth-38,66,48,128,'iron','vending' if kind=='stacks' else 'rack')
        elif kind in ('canteen','cafe'):
            poster('menu',312,79)
            for i in (-1,1):
                item(i*83,depth-88,165,56,54,'silver','counter')
                desk(i*117,90,134)
            item(span//2-42,depth-30,62,52,125,'iron','vending')
        elif kind.startswith('dorm'):
            for i in (-1,1):
                item(i*128,depth-41,190,75,96,'wood','bunk')
                item(i*128,depth-42,192,77,5,'wood',z=102)
            item(-157,49,95,46,100,'silver','locker')
            desk(103,86,142,True)
            # Ladder rails, footlocker and a shelf of personal belongings.
            for u in [-90,90]:
                for p in (-1,1):item(u+p*10,depth-81,3,4,101,'silver')
                for k in range(5):item(u,depth-81,20,4,3,'silver',z=17+k*18)
            item(-157,49,71,32,16,'wood',z=106)
            item(-144,48,18,5,3,'iron',z=122)
            if kind=='dorm2':item(2,depth-104,71,55,30,'birch')
            elif kind=='dorm3':item(-160,142,86,40,89,'wood','books')
            else:item(-4,depth-122,56,55,46,'blue')
        elif kind=='clinic':
            item(-108,depth-30,121,50,120,'silver','med')
            item(95,depth-30,121,50,120,'silver','med')
            for i in (-1,1):
                item(i*116,93,163,67,30,'iron')
                item(i*116,93,163,67,10,'plaster',z=36)
                item(i*116+58,93,33,47,9,'tile',z=46)
        elif kind=='server':
            for i in range(4):item(-134+92*i,depth-58,70,64,140,'iron','rack')
            desk(75,90,143,True)
            item(-131,83,64,56,128,'iron','rack')
            for k in (-1,1):
                item(k*111,depth//2,8,depth-30,6,'blue' if k>0 else 'signal',z=163)
                item(k*111,depth-58,8,9,22,'iron',z=142)
        elif kind=='exhibit':
            poster('notice',235,110)
            for i in (-1,1):
                item(i*112,114,106,61,48,'iron')
                item(i*112,114,104,58,56,'glazing','lab',z=54)
                item(i*112,114,110,63,5,'silver',z=110)
        else:
            poster('gym' if kind=='gym' else 'notice',92 if kind=='gym' else 188,106 if kind=='gym' else 89)
            for i in (-1,1):item(i*97,depth-70,171,64,66,'wood','lounge')
            item(0,depth-163,154,63,28,'birch')
            item(-19,depth-158,29,17,2,'paper',z=34)
            item(span//2-55,76,63,54,128,'iron','vending')
    buildings=[]
    sets={
      'housing':['lobby','lobby','reading','lobby'],
      'class':['class','seminar','class','office'],'lab':['lab','server','class','lab'],
      'dorm1':['dorm1','dorm1','lobby','dorm1'],'dorm2':['dorm2','lobby','dorm2','dorm2'],
      'dorm3':['lobby','dorm3','dorm3','dorm3'],'canteen':['cafe','canteen','lobby','canteen'],
      'library':['reading','stacks','stacks','reading'],'admin':['office','archive','office','seminar'],
      'gym':['gym','lobby','gym','gym'],'hall':['exhibit','lobby','seminar','class'],
      'clinic':['clinic','office','clinic','lobby'],'museum':['exhibit','archive','exhibit','lobby']}
    def build(key,zh,en,cx,cy,w,d,h,theme='class',front='campus',control=False):
        x,y=xy(cx,cy)
        if library:s.group=key
        mark(zh,cx,cy)
        buildings.append((key,x,y,w,d))
        a,c=w//2,d//2
        assert a>=634 and c>=360
        title=sign('name_'+key,zh,en)
        side_title=sign('side_'+key,zh,key.upper() if key in 'abcdefg' else f'{len(buildings):02}')
        if key=='ht':
            title=sign('name_ht18','海棠公寓18号楼','HAITANG 18')
            sign('side_ht',zh,'18')
        s.waypoints.append((zh,x,y))
        floor={'gym':'deck','canteen':'tile','library':'wood','admin':'carpet','hall':'carpet','museum':'birch'}.get(theme,'floor')
        if key=='xy1':
            import xinyuan
            s.waypoints[-1]=(zh,x-360,y-207)
            xinyuan.build(s,x,y,title)
            return x,y
        flat(x,y,w,d,6,floor)
        if theme in ('arcade','work','swim'):
            import districts
            districts.build(s,key,zh,x,y,a,c,h,prop,spot)
            return x,y
        if theme=='museum':
            import annex
            annex.build(s,x,y)
            return x,y
        if theme=='gym':
            import arena
            arena.portals(s,x,y,title,side_title)
            return x,y
        from human_scale import BLOCKS
        entry,side_entry=(70,62) if key in BLOCKS else (101,90)
        # Four openings with visible interior returns, lintels and entrance canopies.
        for direction in (-1,1):
            inner=2 if direction==1 else 3
            wall_y=y+c*direction
            for side in (-1,1):
                X=x+side*(a+entry)//2
                b(X-(a-entry)/2,wall_y-10,0,X+(a-entry)/2,wall_y+10,184,
                  'windows',sides={inner:'inside'},mode='tile')
                wall_x=x+a*side
                Y=y+direction*(c+side_entry)//2
                b(wall_x-10,Y-(c-side_entry)/2,0,wall_x+10,Y+(c-side_entry)/2,184,
                  'brick',sides={0 if side==1 else 1:'inside'},mode='tile')
                prop(x+side*(entry+21),wall_y+direction*20,0,24,38,150,'iron')
                prop(x+side*(a-32),wall_y,0,56,34,194,'stone')
            prop(x,wall_y,132,208,20,52,'iron')
            prop(x+a*direction,y,130,20,182,54,'iron')
            prop(x,wall_y+direction*65,147,398,128,12,'iron')
            prop(x,wall_y+direction*122,159,235,8,48,'iron',title)
            prop(x,wall_y+direction*61,142,198,20,5,'tube')
            prop(x+(a+13)*direction,y,138,6,84,35,'iron',side_title,0)
        # Windows are a repeating architectural texture on upper floors.
        if key in ('hc','dxc'):
            import dining
            dining.upper(s,key,x,y,a,c,h,zh)
        elif key in upstairs.PROGRAMS:
            upstairs.second(s,prop,sign,key,zh,x,y,a,c,h,front)
        else:
            b(x-a-18,y-c-18,184,x+a+18,y+c+18,206,'stone',sides={4:'ceiling'})
            if key!='hall':b(x-a,y-c,206,x+a,y+c,h,front,structural=True)
        if key!='hall':
            prop(x,y,h,w+36,d+36,20,'roof')
            prop(x-a//2,y,h+20,201,145,55,'silver')
            prop(x+a//2,y,h+20,94,102,40,'iron')
            for side in (-1,1):
                prop(x+side*(a-48),y+c+8,206,94,29,h-180,'stone')
                prop(x+side*(a-48),y-c-8,206,94,29,h-180,'stone')
            prop(x,y+c+10,206,266,37,h-206,'glazing')
            prop(x,y-c-10,206,266,37,h-206,'glazing')
        # Internal walls form four rooms linked by a cross hall. Each has two openings.
        for idx,(side,direction) in enumerate([(-1,-1),(1,-1),(-1,1),(1,1)]):
            width=a-168; depth=c-118
            opening=76 if theme in ('dorm1','dorm2','dorm3','housing','clinic','admin') else 96
            X=x+side*(147+width//2)
            Y=y+direction*103
            # D's east wing combines two classrooms into a single lecture theatre.
            if key=='d' and side==1:
                prop(x+138,y+direction*309,6,16,422,178,'inside')
                if direction==1:
                    prop(X,y+610,6,782,42,172,'wood','blackboard')
                    prop(X,y+494,6,617,178,11,'deck')
                    prop(X+154,y+514,17,102,46,64,'wood','podium')
                    for k in (-1,1):
                        prop(X+434*k,y+568,6,51,72,154,'iron','rack')
                        for row in range(6):
                            pos=y-423+row*134
                            prop(X+k*224,pos,6,310,48,24,'seat')
                            prop(X+k*224,pos-21,30,310,8,29,'seat')
                            prop(X+k*224,pos+47,6,310,14,31,'wood')
                            prop(X+k*224,pos+47,37,315,28,5,'birch')
                            prop(X+k*224,pos+45,42,23,15,2,'paper')
                            prop(X+k*224,pos+70,178,176,21,6,'tube')
                    s.points.append(('D 楼 · 报告厅',X,y-325,90))
                    s.waypoints.append(('报告厅中间过道',X,y-325))
                continue
            if key in ('hc','dxc') and direction<0:
                sign(f'room_cafe_{key}_{101+idx}','就餐区',str(101+idx))
                s.waypoints.append((zh+'房间'+str(idx+1),X,Y+direction*42))
                continue
            if key=='zcant' and idx==0:
                # Keep a second approach from the side aisle while the roll-up
                # is locked. The longer serving line closes the old back gap.
                prop(x-138,Y-54,6,16,108,178,'inside')
                prop(x-138,Y-256,6,16,62,178,'inside')
                prop(x-138,Y-166,136,16,118,48,'inside')
            elif key=='ht' and idx==0:
                # The west bedroom opens onto the cross hall. Without the
                # last 125 HU of wall, bots cut between the bunks to reach
                # the entrance. Join the partition to the south window wall.
                length=c-113
                prop(x-138,Y-length/2,6,16,length,178,'inside')
            elif theme!='canteen' or direction<0:prop(x+side*138,Y+direction*(depth-120)/2,6,16,depth-120,178,'inside')
            if theme=='library' and side==1:
                for k in (-1,1):
                    prop(X+279*k,Y,6,200,38,139,'wood','books')
            elif theme=='canteen' and direction==1:
                for k in (-1,1):
                    prop(X+216*k,Y,6,26,27,178,'silver')
                    prop(X+216*k,Y,143,44,44,18,'signal')
            else:
                for q in (-1,1):
                    prop(X+q*(width+opening)/4,Y,6,(width-opening)/2,14,178,'inside')
            if theme!='canteen' or direction<0:prop(X,Y,123,opening+4,14,61,'iron')
            kind='canteen' if theme=='canteen' and idx==2 else sets[theme][idx]
            s.waypoints.append((zh+'房间'+str(idx+1),X-(40 if kind=='server' else 0),Y+direction*42))
            # Dorm, library and classroom cards over each room opening.
            tag=sign(f'room_{kind}_{key}_{101+idx}',{'class':'教室','lab':'电路实验室','reading':'阅览室','stacks':'开架书库',
                'lobby':'休息区','gym':'球队休息室','exhibit':'展陈区','server':'通信机房','clinic':'诊疗室',
                'dorm1':'竹园宿舍','dorm2':'海棠宿舍','dorm3':'丁香宿舍','canteen':'餐饮区',
                'archive':'档案室','seminar':'研讨室','office':'办公室','cafe':'自选餐区'}[kind],str(101+idx))
            plate_y=Y-direction*8
            if theme!="canteen" or direction<0:b(X-29,plate_y-1,128,X+29,plate_y+1,146,'iron',sides={2 if direction==1 else 3:tag},mode='fit')
            use={('act',2):'office',('a',1):'class',('hall',2):'class'}.get((key,idx),kind)
            room(X,Y+direction*8,side,direction,use,width,depth-3,idx)
            if control and idx==0:
                gate='shutter_'+key
                s.control('func_door',(X-opening//2-1,Y-6,6,X+opening//2+1,Y+6,123),gate,'shutters',[],
                          movedir='-90 0 0',speed=125,wait=-1,lip=2,spawnflags=0,forceclosed=0,dmg=0)
                s.doors.append(gate)
                panel=(X+95,Y+7,44,X+142,Y+20,91)
                s.control('func_button',panel,'switch_'+key,'power',
                    [output('OnPressed',gate,'Open'),output('OnPressed','grid','Add',1),
                     output('OnPressed','chime_'+key,'PlaySound')],spawnflags=1025,wait=-1,sounds=0)
                s.ent('ambient_generic',X+113,Y+20,78,targetname='chime_'+key,message='buttons/button14.wav',
                      health=9,radius=850,spawnflags=48)
                s.waypoints.append(('配电箱 '+zh,X+119,Y+65))
        # Lit corridor and informational wall.
        for j in (-1,1):
            prop(x+j*(a-150),y,178,143,22,6,'tube')
            prop(x,y+j*(c-144),178,26,162,6,'tube')
        if key not in ('d','lib','sport') and theme!='canteen':
            prop(x+a-146,y+92,35,174,6,80,'iron','notice')
        s.ent('light',x,y,150,_light='239 218 177 400',_distance=450,_fifty_percent_distance=280)
        for j in (-1,1):s.ent('light',x+j*(a-225),y,145,_light='214 233 255 290')
        return x,y
    # Central teaching complex and its long, elevated linking galleries.
    specs=[('a','A 楼 · 西一楼','A   /   LECTURE',201,628,1460,970,1030,'class'),
           ('b','B 楼 · 西二楼','B   /   LECTURE',300,616,2000,1030,1030,'class'),
           ('c','C 楼 · 西三楼','C   /   LECTURE',404,631,1670,1000,1030,'class'),
           ('d','D 楼 · 中心大教室','D   /   BROADCAST',535,623,2470,1290,796,'hall'),
           ('e','E 楼 · 东三楼','E   /   LABS',700,598,3240,724,1030,'lab'),
           ('f','F 楼 · 东二楼','F   /   LABS',668,641,1780,812,1030,'lab'),
           ('g','G 楼 · 东一楼','G   /   ENGINEERING',851,629,1990,1084,1446,'lab')]
    for row in specs:
        k=row[0];x,y=build(*row,control=k in ('d','b','f'))
        w,d,h=row[5:8]
        if k in ('a','c','e'):spot(row[1],x-w//4-63,y+142,90)
        if k=='g':spot(row[1],x+w//4+63,y+142,90)
        if k=='a':
            for i in range(3):prop(x+i*68,y,h+20+102*i,1070-225*i,820-i*180,102,'campus')
        if k in ('b','g'):
            for j in (-1,1):
                prop(x+j*(w//2-183),y,h+20,364,d,197,'glazing')
                prop(x+j*(w//2-183),y,h+217,405,d+55,17,'stone')
        if k=='d':
            for j in range(-5,6):
                prop(x+j*203,y,h+20,206,d,160-abs(j)*23,'glazing')
            for j in (-1,1):
                for i in range(5):
                    prop(x+j*(362+168*i),y+d//2+110,0,49,49,260,'stone')
                prop(x+j*684,y+d//2+83,260,1004,217,18,'iron')
    if library:s.group="outdoors"
    for first,second in zip(buildings[:6],buildings[1:7]):
        k,x,y,w,d=first; kk,X,Y,W,D=second
        if k=='e':continue
        if k=='f':k,x,y,w,d=buildings[4]
        L=x+w//2; R=X-W//2
        if R<=L:continue
        mid=(y+Y)//2
        prop((L+R)/2,mid,312,R-L,195,156,'glazing')
        prop((L+R)/2,mid,468,R-L,216,17,'stone')
        for q in (-1,1):
            u,v=(L+R)/2,mid+q*82
            if not any(abs(start+204*dx-u)<288 and abs(line-v)<138
                       for floor in s.upper for start,line,dx,*_ in floor['stairs']):
                prop(u,v,0,31,31,312,'iron')
    # D is the focal point. Clock tower, covered arcade and planters remain open underneath.
    X,Y=xy(535,623)
    spot('D 楼 · 中心大教室',X,Y+31,171)
    spot('B 楼 · 教室',xy(300,616)[0]+563,xy(300,616)[1]+153,90)
    spot('F 楼 · 通信机房',xy(668,641)[0]+469,xy(668,641)[1]-145,-90)
    for q in (-1,1):
        for j in range(5):
            gx,gy=xy(535+q*42,685+j*20)
            prop(gx,gy,3,396,267,28,'stone')
            s.sites.append(('bush',gx,gy,31,0))
    # The tower sits behind the front pavilions, west of the axis.
    # Continue the shaft through the roof above the classroom interiors.
    tx,ty=xy(520,619)
    prop(tx,ty,816,186,192,1172,'glazing')
    prop(tx+152,ty+40,1550,172,106,180,'black','clock')
    for k in range(6):prop(tx-85+k*34,ty+98,946,6,9,1044,'silver')
    mark('礼仪广场',535,727)
    spot('钟塔 · 礼仪广场',*xy(515,718),-81)
    # Library reading halls, service sectors, galleries and residential areas.
    lx,ly=build('lib','图书馆','XIDIAN LIBRARY',392,530,2220,1534,824,'library','faculty',True)
    for side in (-1,1):
        prop(lx+side*786,ly,844,484,1040,127,'glazing')
        for i in range(5):
            prop(lx+side*(316+i*150),ly+788,0,44,49,852,'stone')
    prop(lx,ly,844,864,601,159,'glazing')
    prop(lx,ly,1003,937,654,28,'stone')
    spot('图书馆 · 开架书库',lx+622,ly-142,-90)
    spot('图书馆 · 阅览室',lx-622,ly-144,-90)
    more=[
      ('admin','办公楼','ADMINISTRATION',860,524,1960,1140,1446,'admin','campus'),
      ('hall','网安大楼','INNOVATION CENTRE',678,410,2730,1260,581,'hall','glazing'),
      ('act','大学生活动中心','STUDENT CENTRE',78,571,1320,1078,1030,'hall','brick'),
      ('xy1','信远楼 Ⅰ 区','XINYUAN  I',687,745,1960,1290,1030,'lab','faculty'),
      ('xy2','信远楼 Ⅱ 区','XINYUAN  II',850,743,1570,1420,1030,'admin','campus'),
      ('zc','西综合楼','WEST CENTRE',480,898,1300,2940,570,'arcade','faculty'),
      ('dc','东综合楼','EAST CENTRE',583,898,1300,2940,560,'arcade','faculty'),
      ('ht','海棠公寓','HAITANG',348,854,1460,990,1446,'dorm2','residence'),
      ('hc','海棠餐厅','HAITANG DINING',296,947,1690,947,614,'canteen','faculty'),
      ('zy','竹园公寓','ZHUYUAN',753,931,1480,1010,1238,'dorm1','residence'),
      ('zcant','竹园餐厅','ZHUYUAN DINING',705,849,1820,1050,614,'canteen','campus'),
      ('dx','丁香公寓','DINGXIANG',318,247,1510,1020,1238,'dorm3','residence'),
      ('dxc','丁香餐厅','DINGXIANG DINING',273,335,1820,1000,614,'canteen','faculty'),
      ('mus','远望谷副馆','TRAINING HALL',881,262,2260,960,589,'museum','gold'),
      ('sport','远望谷体育馆','INVENGO GYM',895,361,1900,1460,460,'gym','gold'),
      ('hospital','校医院','CLINIC',920,944,1720,1060,822,'clinic','faculty'),
      ('community','南社区','SOUTH COMMUNITY',317,95,1660,1000,691,'housing','faculty'),
      ('service','南区维修站','WORKSHOP',85,161,1720,1060,405,'work','brick'),
      ('swim','终南游泳馆','ZHONGNAN',888,203,2420,1344,520,'swim','glazing')]
    for row in more:
        k=row[0]
        x,y=build(*row,control=k=='zcant')
        if k=='sport':
            spot(row[1],x-421,y-166,16)
        elif k in ('zy','ht','dx','zcant','act','xy1','mus','hospital','hall'):
            if k=='xy1':spot(row[1]+' · 111 教室',x+103,y-465,180)
            elif k=='mus':spot('副馆博物馆 · 通信厅与雷达厅',x-179,y-337,96)
            elif k in ('act','hospital','hall'):spot(row[1],x-row[5]//4-63,y-144,-90)
            elif k=='ht':spot(row[1],x+row[5]//4+63,y+145,90)
            else:spot(row[1],x+row[5]//4+63,y-144,-90)
        elif k in ('dc','admin','dxc','hc','xy2','zc','community','service'):
            spot(row[1],x-row[5]//4-63,y-144,-90)
    if library:s.group="outdoors"
    # The arena is a flared ring. Horizontal chord slices avoid sloped collision in the test build.
    x,y=xy(895,361)
    import arena
    arena.shell(s,x,y)
    for j in range(12):
        a=math.tau*j/12
        if abs(math.sin(a)*math.cos(a))<.05:continue
        prop(x+math.cos(a)*1100,y+math.sin(a)*1100,0,46,48,224,'gold')
    spot('远望谷 · 主馆外',*xy(941,436),-124)
    # Neighbouring residential blocks, service yards, secondary wings and courtyards.
    import districts, precinct
    districts.residences(s,xy,prop)
    mark('竹园23号楼',919,856)
    spot('竹园23号楼 · 门前',*xy(919,818),90)
    spot('海棠18号楼 · 南门',*xy(342,815),81)
    s.buildings=buildings
    precinct.construct(s,xy)
    # Garden axes and grove. Deterministic placements sit clear of all primary entries.
    rng=random.Random(1931)
    def tree(cx,cy,kind='leaves'):
        x,y=xy(cx,cy)
        s.sites.append(({'leaves':'tree','leaf2':'pine','flower':'cherry'}[kind],x,y,0,rng.randrange(360)))
    for X,Y,R in [(535,526,32),(534,523,17),(320,445,23)]:
        for i in range(18):
            a=math.tau*i/18
            if i%9==0:continue
            gx,gy=xy(X+R*math.cos(a),Y+R*math.sin(a))
            s.sites.append(('bush',gx,gy,0,i*20))
    for cx,cy,w,h,num in [(611,321,307,69,38),(892,98,162,226,40),(544,421,73,74,16),
                          (446,730,38,76,10),(305,732,79,26,8),(204,519,67,48,10),(889,682,86,11,6),
                          (360,427,53,39,8),(904,208,102,28,8),(669,527,150,44,16)]:
        placed=[]
        for j in range(num*5):
            x=cx+rng.uniform(-w/2,w/2);y=cy+rng.uniform(-h/2,h/2)
            if any((x-X)**2+(y-Y)**2<12**2 for X,Y in placed):continue
            tree(x,y,rng.choice(['leaves','leaf2','leaves']))
            placed.append((x,y))
            if len(placed)==num:break
    for cx,lo,hi in [(134,102,966),(482,94,476),(951,438,959),(570,677,792)]:
        for y in range(lo,hi,29):
            if min(abs(y-a) for a in [175,372,483,580,666,715,813])>11:
                tree(cx,y,'flower' if cx==482 else 'leaf2')
    for X in (489,581):
        for Y in range(688,779,22):tree(X,Y,'flower')
    for idx,(cy,zh,en) in enumerate([(813,'厚德路','HOUDE RD.'),(666,'内环北路','INNER RING N.'),
                  (580,'新长征路','XINCHANGZHENG RD.'),(483,'内环南路','INNER RING S.'),(372,'外环南路','OUTER RING S.')]):
        sym=sign('road'+str(idx),zh,en)
        for cx in (159,456,599,920):
            x,y=xy(cx,cy+8)
            prop(x,y,1,5,5,108,'iron')
            prop(x,y,109,6,117,30,'iron',sym,0)
    for idx,(cx,cy,zh,en) in enumerate([(145,813,'梧桐大道','WUTONG DADAO'),
                  (936,666,'银杏大道','YINXING DADAO'),(471,372,'樱花大道','YINGHUA DADAO')],5):
        sym=sign('road'+str(idx),zh,en)
        x,y=xy(cx-9,cy+13)
        prop(x,y,1,5,5,108,'iron')
        prop(x,y,109,139,6,34,'iron',sym)
    for cy in [568,678,493,800]:
        for cx in range(166,929,65):
            if 465<cx<595:continue
            x,y=xy(cx,cy)
            s.sites.append(('lamp',x,y,1,0 if cy in (568,800) else 180))
    for cx,cy in [(75,889),(76,445),(74,745),(538,975),(28,699)]:
        spot({889:'北操场',445:'南操场',745:'泳池',975:'北门',699:'西门'}[cy],*xy(cx,cy),0 if cy==699 else 90 if cy<960 else -90)
    spot('西北门 · 撤离',*ESCAPE,180)
    spot('北操场 · 接驳站',*FINALE,-90,False)
    s.buildings=buildings
    import facades
    if library:s.group="@facades"
    facades.dress(s)
    if library:s.group="@mechanics"
    mechanics(s,prop,sign)
    import campaign,dressing
    if library:s.group="@campaign"
    campaign.setup(s,xy,FINALE,ESCAPE)
    if library:s.group="@dressing"
    dressing.dress(s)
    import interior_models
    if library:s.group="@interior_models"
    interior_models.dress(s)
    import atmosphere
    if library:s.group="@atmosphere"
    atmosphere.dress(s)
    import ghosts
    if library:s.group="@ghosts"
    ghosts.dress(s)
    s.pools.extend(s.gallery_lights)
    import furniture
    import roomlife
    if library:s.group="@roomlife"
    roomlife.dress(s)
    if library:s.group="@furniture"
    furniture.dress(s)
    import caralarms,contours
    if library:s.group="@caralarms"
    caralarms.dress(s)
    if library:s.group="@contours"
    contours.dress(s)
    import landmarks
    if library:s.group="@landmarks"
    landmarks.fit(s,xy)
    # Preserve existing public visit URLs. Move the old theatre view with
    # its seats, and give the newly surveyed top floor its own entry.
    high=[t for t in s.points if t[0].startswith(('G 楼 6F','G 楼 7F'))]
    for t in high:s.points.remove(t)
    lab=next(t for t in s.points if t[0].startswith('F 楼 3F'))
    theatre=next(t for t in s.points if t[0].startswith('B 楼 3F'))
    i,j=s.points.index(lab),s.points.index(theatre)
    s.points[i],s.points[j]=theatre,lab
    s.points.insert(i+3,high[0])
    s.points.append(high[1])
    import annex
    if library:s.group="@annex"
    annex.views(s,*xy(881,262))
    import balconies
    if library:s.group="@balconies"
    balconies.fit(s)
    import streets,links
    if library:s.group="@links"
    links.south(s)
    s.points.extend([('终南游泳馆 2F · 看台',9312,-6888,62,206),
                     ('终南游泳馆 3F · 侧廊',8840,-6888,5,414)])
    if library:s.group="@streets"
    streets.build(s)
    import north_shop
    if library:s.group="@north_shop"
    north_shop.build(s)
    s.points.extend([('信远Ⅰ区 · 105 教室',5087,6014,180,6),
                     ('老综 · 南侧餐饮铺面',1604,9852,-90,6),
                     ('新综 · 南侧餐饮铺面',-868,9852,-90,6)])
    import remnants
    if library:s.group="@remnants"
    remnants.dress(s)
    import habitation
    if library:s.group="@habitation"
    habitation.dress(s)
    import innovation
    if library:s.group="@innovation"
    innovation.dress(s)
    import trackside
    if library:s.group="@trackside"
    trackside.dress(s)
    import dining
    if library:s.group="@dining"
    dining.details(s)
    import approach
    if library:s.group="@approach"
    approach.dress(s)
    import quad
    doors=[p for p in s.points if p[0].endswith(" · 南侧门廊")]
    s.points=[p for p in s.points if p not in doors]+doors
    if library:s.group="@quad"
    quad.dress(s)
    import reading
    if library:s.group="@reading"
    reading.dress(s)
    s.points.extend([("图书馆 · 二层开架区",-2570,1466,163,206),("D 楼 · 二层播控区",840,3470,-140,206),("G 楼 · 四层机房",8435,3534,6,622)])
    import haitang
    if library:s.group="@haitang"
    haitang.rebuild(s)
    import hc_shape, street_grade
    if library:s.group="@hc_shape"
    hc_shape.apply(s)
    if library:s.group="@street_grade"
    street_grade.place(s)
    import human_scale
    if library:s.group="@human_scale"
    human_scale.apply(s)
    if library:return s
    from source import prepare_models
    prepare_models(s)
    precinct.terrain(s,xy)
    return s


def mechanics(s,prop,sign):
    X,Y=xy(535,623)
    sx,sy=START
    e=s.ent
    s.ramps=[]
    def bridge(x,y,n,w,covered=False):
        length=n*24*2+360
        s.ramps.append((x-length//2,y,1,0,w,n,24,12))
        for side in [-1,1]:
            for i in range(n if side<0 else n-1):
                pos=length//2-24*(i+(1 if side>0 else 0))-12
                prop(x+side*pos,y,0,24,w,12*(i+1),'stone' if not i%3 else 'deck')
            prop(x,y+side*(w//2+9),0,412,18,n*12+38,'iron')
            for i in [-1,1]:
                prop(x+i*183,y+side*(w//2+25),0,23,23,n*12+172,'wood')
        prop(x,y,0,360,w,n*12,'deck')
        prop(x,y,n*12+172,521,w+104,17,'iron')
        prop(x,y,n*12+189,412,w+53,22,'roof')
        prop(x,y,n*12+166,130,32,6,'tube')
        if covered:
            prop(x,y-w//2-26,n*12+38,337,20,133,'wood','books')
            prop(x,y+w//2+26,n*12+38,337,20,133,'iron','windows')
            for j in (-1,1):
                for t in range(n):
                    prop(x+j*(192+t*24),y-w//2-12,0,24,22,(n-t)*12+32,'wood')
        else:
            for i in [-1,1]:prop(x+i*149,y-w//2-33,n*12+126,22,20,42,'signal')
    bridge(*xy(392,486),16,206,True)
    bridge(*xy(80,608),10,161)
    bridge(*xy(673,522),12,178)
    s.points.append(('图书馆 · 南侧藏书廊',*xy(364,486),0))
    s.waypoints.append(('藏书廊西阶',*xy(364,486)))
    # A radio on the approach to D. Clear gap behind it and on both sides.
    ry=Y+874
    prop(X,ry,0,145,54,36,'iron')
    prop(X,ry-22,36,144,8,65,'iron')
    s.control('func_button',(X-47,ry-16,36,X+47,ry+24,99),'broadcast','radio',[
        output('OnPressed','gong','PlaySound'),output('OnPressed','beacon','TurnOn'),
        output('OnPressed','pulse','Enable'),output('OnPressed','mist','SetEndDist','4700',6),
        output('OnPressed','mist','SetStartDist','375',6),output('OnPressed','mist','StartFogTransition','',6.1)],
        spawnflags=1025,wait=-1,sounds=0)
    s.waypoints.insert(0,('启动广播',X,ry+72))
    s.points.insert(1,('应急广播台',X,ry+188,-90))
    for j in [-1,1]:
        prop(X+j*58,ry-10,36,15,15,115,'black')
        prop(X+j*58,ry-10,194,16,16,12,'signal')
        prop(X+j*150,ry-20,0,28,28,174,'silver')
        prop(X+j*150,ry-20,174,48,48,28,'red')
    prop(X,ry-10,151,182,6,43,'iron',sign('fm','校园广播站','FM 103.1'))
    def weap(kind,x,y,z=18,count=1,angle=0):
        kv={'spawnflags':2,'solid':6,'angles':f'0 {angle} 90','count':count,'disableshadows':1}
        if kind=='ammo':kv.update(model='models/props_unique/spawn_apartment/coffeeammo.mdl',angles='0 0 0')
        if kind=='melee':kv['melee_weapon']='fireaxe'
        e('weapon_'+kind+'_spawn',x,y,z,**kv)
    import checkpoints
    s.start=START if not s.chapter else checkpoints.STOPS[s.chapter-1]
    for j,(dx,dy,c) in enumerate([(-43,35,'Nick'),(43,35,'Rochelle'),(-43,-35,'Coach'),(43,-35,'Ellis')]):
        a,b=s.start
        e('info_survivor_position',a+dx,b+dy,14,angles='0 180 0',Order=1,SurvivorName=c)
        s.waypoints.append((c,a+dx,b+dy))
    e('info_player_start',*s.start,14,angles='0 180 0')
    e('info_director',sx,sy+68,92,targetname='director')
    e('light_environment',sx,sy,790,angles='0 218 0',pitch=-34,
      _light='116 143 177 102',_ambient='80 101 132 74',_lightHDR='-1 -1 -1 1',_ambientHDR='-1 -1 -1 1',SunSpreadAngle=4)
    e('env_fog_controller',sx+65,sy,184,targetname='mist',fogstart=231,fogend=5120,
      farz=35900,fogenable=1,fogcolor=['65 80 89','47 65 80','35 48 62','58 77 87'][s.chapter],
      fogcolor2='72 83 92',fogdir='1 0 0',fogblend=0,fogmaxdensity=.99,foglerptime=32,spawnflags=1)
    e('ambient_generic',X,ry,140,targetname='gong',message='ambient/alarms/klaxon1.wav',
      health=9,radius=2490,spawnflags=48)
    e('light_dynamic',X,ry+58,175,targetname='beacon',_light='255 68 22 225',brightness=4,
      distance=381,style=0,spawnflags=2,angles='0 0 0',_inner_cone=0,_cone=0)
    e('logic_timer',X,ry,212,targetname='pulse',StartDisabled=1,RefireTime=.72,
      out=[output('OnTimer','beacon','Toggle')])
    e('info_target',X,ry+28,128,targetname='radio_target')
    def hint(name,origin,caption,target,icon,seconds=14):
        e('env_instructor_hint',*origin,targetname=name,hint_target=target,hint_caption=caption,
          hint_icon_onscreen=icon,hint_icon_offscreen='icon_direction',hint_color='255 210 97',
          hint_timeout=seconds,hint_range=0,hint_static=0,hint_forcecaption=1,hint_nooffscreen=0)
    hint('hint_open',(X+24,ry+24,124),'补给柜已解锁','reserve','icon_info')
    # One random shortcut at round start. Players can operate all switches independently.
    e('logic_case',sx+91,sy,169,targetname='routing',
      out=[output(f'OnCase{i:02}',name,'Open') for i,name in enumerate(s.doors,1)],
      **{f'Case{i:02}':name for i,name in enumerate(s.doors,1)})
    e('logic_auto',sx+92,sy+24,163,spawnflags=0,
      out=[output('OnMapSpawn','routing','PickRandom','',.5),
           output('OnMapSpawn','beacon','TurnOff')])
    e('math_counter',sx+62,sy,153,targetname='grid',startvalue=0,min=0,max=3,
      out=[output('OnHitMax','reserve','Open','',.1,1)])
    x,y=sx+224,sy+378
    for j in [-1,1]:prop(x+j*162,y,3,16,152,146,'iron')
    prop(x,y+74,3,312,12,146,'iron')
    prop(x,y,146,339,163,20,'iron')
    prop(x,y-79,150,162,7,37,'iron',sign('res','应急物资储备','EMERGENCY SUPPLIES'))
    s.control('func_door',(x-155,y-76,4,x+155,y-63,146),'reserve','shutters',
      [output('OnFullyOpen','hint_open','ShowHint','',0,1)],movedir='-90 0 0',speed=90,wait=-1,lip=3,spawnflags=0,dmg=0)
    for j,kind in enumerate(['rifle_m60','grenade_launcher','defibrillator','first_aid_kit']):
        weap(kind,x-109+j*72,y+4,19)
    s.waypoints.append(('储备柜',x,y-131))
    for j,kinds in [(-1,['smg_silenced','shotgun_chrome','melee','ammo']),(1,['first_aid_kit']*4)]:
        xx=sx-285; yy=sy+j*185
        # Folding tables by the gate. Labels are fastened to the east apron.
        for i in (-1,1):
            for t in (-1,1):prop(xx+t*84,yy+i*28,3,4,4,36,'iron')
            prop(xx,yy+i*28,10,171,4,4,'iron')
        prop(xx,yy,39,198,74,4,'birch' if j==1 else 'silver')
        for k,kind in enumerate(kinds):
            weap(kind,xx-73+k*48,yy+[6,-4,5,0][k],49,5 if kind in ('smg_silenced','shotgun_chrome') else 1,[79,95,71,92][k])
        prop(xx+88,yy,22,3,62,17,'iron',sign('supply'+str(j),'急救用品' if j>0 else '装备领取','MEDICAL' if j>0 else 'EQUIPMENT'),0)
    kits=[['rifle_ak47','ammo','adrenaline'],['autoshotgun','pain_pills','pipe_bomb'],
          ['hunting_rifle','molotov','ammo'],['rifle','defibrillator','vomitjar'],
          ['sniper_military','first_aid_kit','ammo'],['shotgun_spas','pistol_magnum','first_aid_kit']]
    for i,(key,x,y,w,d) in enumerate(s.buildings):
        selected=kits[i%len(kits)]
        if key=='hospital':selected=['defibrillator','first_aid_kit','pain_pills']
        if key in ('b','f','xy1'):e('upgrade_laser_sight',x-51,y-215,14,angles='0 90 0',spawnflags=2)
        if key=='xy1':x-=366
        for j,k in enumerate(selected):weap(k,x+61,y-235+j*63,17,4 if j==0 else 1)
    # Distinct set dressing, detours and improvised cover.
    sign('strip','','')
    sign('evac','应急避难场所','EMERGENCY SHELTER')
    sign('bus','校内通勤   /   暂停运行','XIDIAN   SHUTTLE')
    def barricade(x,y,n):
        for i in range(n):
            u=x+i*173
            prop(u,y,38,153,6,16,'iron','strip')
            for j in (-1,1):
                prop(u+59*j,y,2,12,44,5,'black')
                prop(u+59*j,y,7,6,6,31,'iron')
    for i,j,n in [(199,581,3),(348,668,3),(738,813,2),(862,480,3),(445,570,2),(330,359,2)]:
        barricade(*xy(i,j),n)
    for i,j in [(625,667),(824,583),(223,714),(642,373),(431,811)]:
        x,y=xy(i,j)
        s.sites.append(('van',x,y,2,0))
    for i,j in [(164,580),(467,658),(698,720),(882,429),(343,533)]:
        x,y=xy(i,j)
        prop(x,y,0,98,74,67,'wood')
        prop(x+80,y,0,60,58,48,'iron')
        prop(x+4,y,67,61,46,32,'sage')
        for k in [-1,1]:prop(x+k*36,y,0,5,79,70,'black')
    for i,j in [(562,736),(895,570),(334,483)]:
        x,y=xy(i,j)
        prop(x,y,0,5,5,103,'iron')
        prop(x,y,103,98,5,30,'iron','evac')


