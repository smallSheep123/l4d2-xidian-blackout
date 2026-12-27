"""Original, weathered fixtures tied to specific sightlines, never waypoints."""
from random import Random
from math import sin,pi
from .world import xy

def _wear(f,seed,rust=False):
    # Fine streaks from the folded top edge and fasteners. Hand painted
    # rub-through is local to the edges; preserve readable contrast.
    rng=Random(seed)
    for j in range(f.w//4):
        x=rng.randrange(f.w);h=int(f.h*(.01+.42*rng.random()**4))
        tint=(25,18,14,rng.randint(12,71)) if not rust else (35,21,13,rng.randint(21,99))
        f.line((x,0,x+rng.randrange(-3,4),h),tint,rng.choice((1,2,3)))
    for j in range(f.w//3):
        x=rng.randrange(f.w);y=rng.randrange(f.h)
        f.line((x,y,x+rng.randrange(1,14),y+rng.randrange(-2,3)),(167,163,145,rng.randrange(25,88)),rng.randrange(1,4))

def paints():
    from furniture import Face
    # Steel monument seen ahead of the bronze bowl, offset to the west
    # of the radial walk. Widely spaced lettering casts its own short lip.
    f=Face(1584,480,'#674537')
    f.fade((0,0,1583,479),'#89614a','#553524')
    rng=Random(913)
    for i in range(4300):
        x,y=rng.randrange(1584),rng.randrange(480)
        f.line((x,y,x+rng.randint(-1,2),y+rng.randint(5,127)),rng.choice(((22,14,11,12),(163,86,52,17))),rng.randint(1,5))
    for i,c in enumerate('远望谷体育馆'):
        x=207+i*234
        for u,v,ink in ((8,13,'#321e16'),(4,8,'#786658'),(-2,-2,'#f0dec9'),(0,1,'#d4c1a8')):
            f.label(x+u,178+v,c,181,ink,'print')
    for dy,col in ((4,'#39241a'),(0,'#d5bda1')):
        f.label(791,349+dy,'I N V E N G O     G Y M N A S I U M',62,col,'bold')
    _wear(f,303,True)
    yield 'id_invengo',f.result((1024,256),8)
    f=Face(320,1280,'#ad9c80')
    f.fade((0,0,319,1279),'#ad9e82','#93856c')
    f.line((5,0,5,1280),'#756b5c',7)
    for i,c in enumerate('丁香餐厅'):
        y=180+309*i
        f.label(158,y+13,c,240,'#51443a','print')
        f.label(149,y,c,244,'#372923','print')
        f.label(149,y-2,c,226,'#ccb998','print')
        f.label(150,y,c,217,'#472424','print')
    _wear(f,818)
    yield 'id_dining',f.result((256,1024),7)
    f=Face(1536,160,'#442523')
    f.fade((0,0,1535,159),'#3d2926','#65332a')
    for i in range(1,10):
        x=i*155+rng.randrange(-64,63)
        for j in range(8):f.line((x+j,1,x-11+j*4,159),(20,10,6,11),7)
    for i,c in enumerate('研究生学术交流周'):
        f.label(116+i*134,81,c,86,'#d2c4a4','print')
    f.line((1141,31,1141,120),'#94745d',2)
    f.label(1327,79,'论文展区',60,'#c4b493','regular')
    _wear(f,109)
    yield 'id_forum',f.result((1024,128),7)
    for k,title in enumerate(('信号处理','电子信息','智能感知')):
        f=Face(1024,512,'#554d40')
        f.panel((4,2,1019,509),'#536061',10)
        f.label(48,46,title,44,'#d0cbb4','bold','lm')
        f.label(966,46,'P '+str(17+k),38,'#b3b1a5','mono','rm')
        for col in range(3):
            u=32+col*324
            f.box((u+5,96,u+313,491),'#413e34')
            f.box((u,90,u+308,485),'#c4bfac')
            f.box((u+12,111,u+268,123),'#685551')
            for j in range(16):
                y=149+19*j
                if 3<=j<9:
                    if j==3:
                        block=rng.choice(('#514b44','#42464c','#584c41'))
                        f.box((u+21,y,u+278,y+101),block)
                        for row in range(2):
                            f.line([(u+26+t,y+47+int(27*sin((t+30*row)*(k+1)*.04))+rng.randrange(-8,9))for t in range(0,243,3)],('#a1b1a6','#bca388')[row],3)
                    continue
                f.line((u+21,y,u+rng.randrange(144,277),y),(62,61,53,112),6)
            f.poly([(u+308,442),(u+308,485),(u+268,485)],'#747266')
            f.poly([(u+268,485),(u+308,442),(u+269,448)],'#e1d6ba')
        _wear(f,77+k,True)
        yield 'id_abstract'+str(k),f.result((512,256),8)

def install(s):
    old=s.group,s.tier
    s.group,s.tier='campus_identity',0
    if s.chapter==2:
        # On the paved arc on the west side of the NE approach. The old
        # centre was on a stair tread with the plinth buried in the next
        # four risers. Keep both handrail aisles and the radial centre free.
        X,Y=3168,4776
        # Recess beneath the overhanging steel plinth.
        for a,b,z,h,k in ((212,57,6,17,'rd_cast'),(162,34,17,27,'stone'),
                          (198,40,27,34,'wr_zinc'),(177,24,34,142,'so_rib')):
            s.box(X-a,Y-b,z,X+a,Y+b,h,k,structural=True,
                  sides=({2:'id_invengo',3:'id_invengo'} if z==34 else {}),
                  mode='fit' if z==34 else 'tile')
        s.box(X-181,Y-27,142,X+181,Y+27,145,'iron',structural=True)
        for i in (-1,1):
            s.box(X+i*125-14,Y+40,17,X+i*125+14,Y+51,22,'iron',sides={5:'rd_ice'}).visual_only=True
            s.pools.append((X+i*105,Y+74,57,(77,61,44),213))
    if s.chapter==5:
        # Raised vertical corner blade facing the crossing from the dorms.
        # Rear brackets are fixed to the actual return of the canteen.
        for z in (235,371,535):
            s.box(2960,3820,z,3006,3872,z+13,'wr_zinc',structural=True)
        s.box(3006,3792,214,3020,3894,587,'iron',sides={1:'id_dining'},mode='fit',structural=True)
        s.box(2844,3755,216,2946,3769,589,'iron',sides={2:'id_dining'},mode='fit',structural=True)
        for z in (249,387,550):
            s.box(2864,3769,z,2930,3808,z+14,'wr_zinc',structural=True)
        s.pools.append((3028,3706,333,(85,74,52),470))
    s.group,s.tier=old
