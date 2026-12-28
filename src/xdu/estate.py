"""Street-side spaces on the approaches from the south sports halls.

The anchors are ends of surveyed planting strips in the uncut campus frame.
The furniture and notice contents are fictional. Keep both sides of each
transition consistent and leave the original walk, NAV and fence hull intact.
"""
from copy import copy
from math import hypot, atan2, degrees, cos, sin, tau
from random import Random
from source import HIDE, face
from .fixtures import rod
from .lakeside import _Frame

# Source coordinates of the first post, and length of the original mesh.
RUNS={(43054,9974):(0,4993), (29512,12882):(1,3450),
      (28229,8362):(2,1301), (34996,6808):(3,3066),
      (33047,5440):(4,2365), (37443,-1184):(5,2096),
      (28387,4005):(6,3331)}


def paints():
    from furniture import Face
    # Short, readable messages. Header is a separate backing plate.
    rows=[('夜班交接','闭馆前把钥匙放回原处。','泵停了，','怎么还有拍水声？'),
          ('认领登记','更衣柜里有件旧外套。','袖口缝的名字','是我的。'),
          ('交接记录','晚班应该只有两个人。','监控里那个','一直没有下班。'),
          ('招领启事','车棚捡到一串钥匙。','刚刚有人在门外','试了第三遍。')]
    for i,(title,main,a,b) in enumerate(rows):
        r=Random(246+i)
        f=Face(476,544,'#c3bba5')
        f.fade((0,0,475,543),'#b9b29d','#d5cab0')
        for x in range(0,476,4):
            t=r.randrange(8)
            f.line((x,0,x+1,r.randrange(30,120)),(48,35,21,6+t),3)
        for y in (42,438):
            f.line((22,y,453,y),'#7d4036',4)
            f.line((22,y+7,453,y+7),'#915b4d',2)
        f.label(236,101,title,52,'#583934','bold')
        f.label(238,179,main,32,'#393e3a','regular')
        for j in range(3):
            f.line((28,230+j*59,451,230+j*59),(65,72,78,58),2)
        for j,s in enumerate((a,b)):
            w=min(41,372//len(s))
            for k,c in enumerate(s):
                f.label(60+k*w+r.randrange(-2,3),265+j*61+r.randrange(-2,3),
                        c,w,'#602d22','hand')
        f.line((25,5,25,535),'#ab9a7d',3)
        f.line((26,5,26,535),'#dbcfb3',1)
        for y in (60,479):
            f.oval((32,y,46,y+14),'#96866a')
            f.oval((34,y+2,45,y+13),'#283633')
        f.oval((332,370,421,459),outline=(123,43,33,135),width=5)
        f.oval((341,379,412,450),outline=(130,57,46,96),width=2)
        f.label(376,414,'存',31,'#8b5440','print')
        f.line((24,398,445,400),(140,122,92,101),2)
        f.line((24,400,445,402),(233,217,182,137),2)
        for _ in range(90):
            x,y=r.randrange(456),r.randrange(525)
            f.oval((x,y,x+r.randrange(1,7),y+r.randrange(1,7)),(65,39,22,r.randrange(8,48)))
        yield 'rd_watch'+str(i),f.result((512,512),4)


def _frame(f,u,v,turn=0):
    return _Frame(f.s,*f.pt(u,v)[:2],degrees(atan2(f.v,f.u))+turn)


def _front(f,l,v,z,r,h,key):
    f.s.facet([f.pt(*p)for p in ((l,v,z),(r,v,z),(r,v,h),(l,v,h))],key)


def _board(f,c,ids):
    # The cabinet is hung on the property side of the rail, facing the walk.
    a=_frame(f,c,2.8)
    for x in (-49,49):
        a.box(x-6,-12,0,x+6,1,21,'rd_cast','rd_nose')
        a.box(x-2,-8,21,x+2,-4,116,'iron')
    a.box(-61,-7,44,61,-1,110,'iron')
    a.box(-60,-1,45,60,0,109,'sage')
    for z in (44,107):
        a.box(-62,-7,z,62,2,z+3,'wr_zinc')
    for x in (-62,-1,60):
        a.box(x,-5,47,x+2,1.7,107,'silver')
    a.box(-67,-12,111,67,5,114,'so_rib','so_blue_roof')
    a.box(-44,-1,106,44,4,108,'tube')
    for x,idx in ((-30,ids[1]),(30,ids[0])):
        a.box(x-21,.08,50,x+21,.66,102,'paper')
        _front(a,x-20.98,.70,50,x+20.98,102,'rd_watch'+str(idx))
        for u in (-15,15):
            a.lathe(x+u,0,100,[(.62,.86,'rb_gasket'),(1.15,1,'wr_zinc'),(1.5,.71,'silver')],6)
    a.s.pools.append((*a.pt(0,29,98),(92,91,76),163))


def _wick(f,c,floor=126,cold=False):
    # Keep light spill local. The bulb is inside a hood below the pole cap.
    f.box(c-3,-14,0,c+3,-8,floor+29,'iron')
    f.box(c-7,-18,0,c+7,-4,21,'rd_cast','rd_nose')
    f.box(c-2.5,-10,floor+19,c+2.5,20,floor+23,'wr_zinc')
    f.box(c-17,9,floor+16,c+17,27,floor+21,'iron')
    f.box(c-14,11,floor+14,c+14,25,floor+16,'tube')
    f.bar((c,-9,floor-2),(c,12,floor+19),1.4,'wr_zinc')
    f.s.pools.append((*f.pt(c,36,floor+4),(85,97,104) if cold else (122,98,71),305))


def _cloth(f,c,width,z,depth,tone,k):
    # A line of uneven hems, bowed forward in the wind. Paired inside faces
    # avoid stretching a tear texture over the whole run.
    rng=Random(k)
    last=None
    for j in range(13):
        u=c+width*(j/12-.5)
        wave=sin(tau*(j*.17+k*.249))
        top=z-.47*sin(j*tau/24)
        length=depth-abs(j-5)*1.4-(13 if j==8 else 0)-rng.uniform(0,7)
        curr=[f.pt(u,-8,top),f.pt(u+.95*wave,-10+1.8*wave,top-length*.38),
              f.pt(u+1.4*wave,-14+4.4*wave,top-length)]
        if last:
            for i in (0,1):
                p=[last[i],curr[i],curr[i+1],last[i+1]]
                f.s.facet(p,tone)
                f.s.facet(p[::-1],tone)
        last=curr
    f.bar((c-width/2-1,-8,z),(c+width/2+1,-8,z),1.17,'wr_zinc',5)
    for j in (-1,1):
        x=c+j*(width/2-1)
        f.box(x-1,-10,z-3,x+1,-2,z+2,'iron')


def _pipework(f,c):
    # Four old supply lines, removable access panel and two spindle wheels.
    a=_frame(f,c,-43)
    a.box(-113,-30,0,113,30,5,'rd_cast','rd_nose')
    for x in (-84,-31,31,84):
        a.box(x-7,-10,5,x+7,11,15,'iron')
        a.bar((x,0,14),(x,0,92),5.3,'wr_zinc',8)
        for h in (22,72,86):
            a.box(x-6.2,-6.2,h,x+6.2,6.2,h+3,'iron','silver')
    for j in (-1,1):
        a.bar((89*j,0,92),(27*j,0,92),5.3,'wr_zinc',8)
        x=31*j
        a.lathe(x,0,58,[(1,5,'iron'),(11,7,'wr_zinc'),(14,7,'iron'),
                        (14.2,2,'wr_zinc'),(23,2,'iron')],8)
        last=None
        for k in range(13):
            t=tau*k/12
            p=a.pt(x+10*cos(t),22,58+10*sin(t))
            if last:rod(a.s,last,p,.98,'red',4)
            if not k%3 and k:rod(a.s,a.pt(x,22,58),p,.74,'red',4)
            last=p
    a.box(-12,-4,14,12,4,71,'iron')
    a.box(-14,-6,71,14,7,74,'silver')
    for z in range(46,65,4):a.box(-10,3.9,z,10,5.2,z+2,'wr_zinc')


def _racks(f,c):
    """A partially collapsed cycle shelter behind the closed planting strip."""
    from .bikes import vehicle
    a=_frame(f,c,-69)
    a.box(-247,-60,0,247,61,5,'stone','rd_cast')
    a.box(-238,-53,5,238,-46,12,'iron')
    for u in (-231,-77,77,231):
        a.box(u-3,-53,12,u+3,-47,120,'wr_zinc')
        a.bar((u,-49,76),(u,13,124),2.5,'iron',5)
        for v,w,h,k in [(-56,6,115,126),(6,57,126,120)]:
            a.bar((u,v,h),(u,w,k),3.2,'wr_zinc')
    for i,v in enumerate((-56,6,57)):
        z=[115,126,120][i]
        a.box(-241,v-1.5,z-3,241,v+1.5,z+1,'iron')
    for i in range(6):
        x=-240+i*80
        for j,(v,w,h,k) in enumerate(((-58,6,118,129),(6,58,129,123))):
            if i==1 and j==1:
                w-=10
                k-=19
            p=[a.pt(x,w,k),a.pt(x+80,w,k),a.pt(x+80,v,h),a.pt(x,v,h)]
            bot=[(b,d,z-2)for b,d,z in p]
            a.s.facet(p,'bike_roof')
            a.s.facet(bot[::-1],'so_rib')
            for u in (0,1,2,3):
                if (u==0 and i==0) or u in (1,2,3):
                    a.s.facet((p[u-1],p[u],bot[u],bot[u-1]),'wr_zinc')
    for x in (-118,155):
        a.box(x-32,-15,119,x+32,-10,122,'tube')
        a.s.pools.append((*a.pt(x,3,109),(74,86,81),244))
    # Rotate the original campus bike components as one assembly.
    for x,angle,index in ((-187,69,4),(-146,54,0),(-93,70,3),(-16,65,0),
                          (30,69,1),(70,54,5),(150,56,2),(196,61,4)):
        sub=copy(a.s)
        sub.surfaces=[];sub.boxes=[];sub.pools=[];sub.props=[]
        vehicle(sub,0,0,0,2,index)
        r=_frame(a,x,5,angle)
        def add(q,key):
            a.s.facet([r.pt(u,v,z+5.04)for u,v,z in q],key)
        for _,_,q,m in sub.surfaces:add(q,m)
        for b in sub.boxes:
            for j,m in enumerate(b.mats):
                if m!=HIDE:add(face(b.b,j),m[4:])


def _run(s,pts,key):
    (x,y,_),_,_,(u,v,_)=pts
    span=hypot(u-x,v-y)
    theta=degrees(atan2(v-y,u-x))
    f=_Frame(s,x,y,theta)
    kind,nominal=RUNS[key]
    assert abs(span-nominal)<.7,(key,span)
    # All share the surveyed 9-HU envelope. The plinth, coping and top
    # continue up to each original corner, with framed individual openings.
    h=[31,41,33,28,24,48,29][kind]
    bays=round(span/(211 if kind in (0,3) else 186))
    dx=span/bays
    wt=('rd_cast','brick','rd_bed','brick','rd_cast','rd_bed','rd_cast')[kind]
    board_at={0:1350,6:1820}.get(kind)
    cabinet=int(board_at/dx) if board_at else -1
    for j in range(bays):
        l,r=j*dx,(j+1)*dx
        f.box(l,-4.5,0,r,4.5,h,wt)
        f.box(l,-5,h,r,5,h+3,'rd_nose','wr_zinc')
        f.box(l,-3,119,r,3,125,'iron','wr_zinc')
        f.box(l,-2.6,h+9,r,2.6,h+12,'iron')
        woven=j%3==kind%3 and kind in (1,4,5)
        # Along the long, oblique shop run, repair panels alternate with
        # pickets. Keep posts, coping, collision and both notice recesses.
        if s.chapter==4 and j!=cabinet and (j+kind)%3==1:woven=True
        # On the pool and residential approaches, keep the railings at
        # corners and at the notice board. Intermediate bays are brick
        # screens with a recessed, open row of clerestory slots. These
        # read in silhouette, break up the wire runs and use the original
        # nine-unit collision envelope. Match both halves of a transfer.
        screen=(kind in (0,1,2) and j not in (0,cabinet,bays-1)
                and (j+kind)%4!=0)
        if screen:
            skin=('lv_limestone','brick','lv_clay')[kind]
            f.box(l,-4,h+3,r,4,89,skin)
            f.box(l,-4.8,89,r,4.8,94,'rd_cast','rd_nose')
            for a in (l+dx*.29,l+dx*.71):
                f.box(a-6,-3.3,94,a+6,3.3,119,skin)
            if j%3==1:
                f.box(l+12,-4.2,51,r-12,4.2,78,'rd_bed')
        elif woven:
            # Leave some woven panels to break the rhythm of the bars.
            _front(f,l+.25,0,h+3,r-.25,119,'scare_rd_wire')
        else:
            # A staggered double channel in each inserted metal gate.
            gaps=max(8,round(dx/(17.3 if kind!=0 else 19)))
            for p in range(1,gaps):
                a=l+dx*p/gaps
                if j==cabinet and abs(a-(l+r)/2)<62:
                    f.box(a-1.25,-1.4,h+3,a+1.25,1.4,44,'iron')
                    f.box(a-1.25,-1.4,110,a+1.25,1.4,119,'iron')
                else:
                    f.box(a-1.25,-1.4,h+3,a+1.25,1.4,119,'iron')
            if kind in (1,2,5):
                f.box(l,-2,102,r,2,105,'wr_zinc')
        if j:
            w=5 if j%3 else 8
            f.box(l-w,-4.65,h+3,l+w,4.65,126,wt if w==8 else 'iron')
            f.box(l-w-1,-5.2,126,l+w+1,5.2,129,'wr_zinc','rd_nose')
    def bay(u):return (int(u/dx)+.5)*dx
    if kind==0:
        # Mount the notices in a real opening between the steel bars.
        _board(f,bay(board_at),(0,1))
        _wick(f,3178,cold=True)
    elif kind==1:
        _cloth(f,bay(1318),127,117,73,'ws_fabric',12)
        _pipework(f,435)
        _wick(f,592,124,True)
    elif kind==2:
        _wick(f,1036)
        _cloth(f,bay(717),139,118,69,'lv_awning',8)
    elif kind==3:
        _racks(f,1487)
        _wick(f,1113)
    elif kind==4:
        _cloth(f,bay(492),125,119,87,'ws_fabric',2)
        _cloth(f,bay(727),67,119,53,'lv_awning',5)
        _cloth(f,bay(2086),129,119,66,'ws_fabric',3)
    elif kind==5:
        _pipework(f,610)
        _wick(f,463,126,True)
    elif kind==6:
        _board(f,bay(board_at),(2,3))
        _wick(f,1724,132)
        _cloth(f,bay(858),122,118,57,'ws_fabric',17)


def install(s):
    if s.chapter not in (2,3,4) or hasattr(s,'estate_runs'):return False
    old=s.group,s.tier
    lookup={}
    ox,oy=s.campus_origin
    for i,(g,t,q,m) in enumerate(s.surfaces):
        if g!='garden_edge' or m!='scare_rd_wire':continue
        k=round(q[0][0]+ox),round(q[0][1]+oy)
        if k in RUNS:lookup[i]=k
    ids=sorted(RUNS[k][0]for k in lookup.values())
    assert ids=={2:[0],3:[0,1,2],4:[0,1,2]}[s.chapter],ids
    s.estate_runs=ids
    before=s.surfaces
    s.surfaces=[row for idx,row in enumerate(before) if idx not in lookup]
    try:
        s.group='garden_front'
        s.tier=0
        for i,k in lookup.items():_run(s,before[i][2],k)
    finally:
        s.group,s.tier=old
    return True

