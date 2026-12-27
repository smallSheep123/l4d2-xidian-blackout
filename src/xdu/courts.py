"""West campus court runs. Basketball hardware, dry outdoor pools and their gatehouse."""
from .fixtures import prop,rod,strip,gapline,gate_frame,bench
from .world import ext
from source import HIDE
from math import cos,sin,tau

def hoop(s,x,y,k,detail):
    # A painted, padded upright with a slanting arm, a rim and two nylon drops.
    s.box(x-14,y-23,4,x+14,y+23,24,'sage',sides={5:'ws_nose'})
    s.box(x-6,y-6,23,x+6,y+6,115,'sage',structural=True)
    s.box(x-9,y-8,22,x+9,y+8,76,'blue').visual_only=True
    y0=y-55*k
    rod(s,(x,y,87),(x,y0,123),6,'sage')
    rod(s,(x,y,113),(x,y0,123),3,'sage')
    s.box(x-34,y0-1,105,x+34,y0+1,149,'iron',sides={2:'ws_board',3:'ws_board'},mode='fit').visual_only=True
    x0=x;y0-=k*10
    if detail:
        p=[(x+9*cos(a*tau/8),y0+9*sin(a*tau/8),115) for a in range(8)]
        for i in range(8):strip(s,p[i-1],p[i],2.2,'red',True)
    else:s.skin(x-10,y0-10,114,x+10,y0+10,116,'scare_hoop',faces=(5,),mode='fit')
    s.skin(x-10,y0,99,x+10,y0+1,115,'scare_basket_net',faces=(2,),mode='fit')

def court(s,u,v,w,d,kind,detail=False,*,coating=None):
    x,y=s.xy(u,v);l,b,r,t=ext(u-w/2,v-d/2,u+w/2,v+d/2)
    s.pave(l,b,2,r,t,4,coating or 'ws_'+kind,mode='fit')
    if kind=='basket':
        for k in (-1,1):hoop(s,x,round(y+k*(t-b)*.453),k,detail)
    else:
        h={'volley':91,'badminton':59,'tennis':41}[kind]
        for a in (l+21,r-21):
            s.box(a-3,y-3,3,a+3,y+3,h+8,'blue',structural=True)
            s.box(a-8,y-6,4,a+8,y+6,14,'silver').visual_only=True
        if kind!='badminton' or detail:
            s.box(l+21,y-2,h-32 if h>50 else 4,r-21,y+2,h+3,HIDE,sides={2:'scare_goalnet'},structural=True)
            s.box(l+20,y-2,h+2,r-20,y+2,h+6,'ws_post').visual_only=True

def fence_court(s,l,b,r,t,n=(),w=(),e=(),a=(),color='ws_base'):
    L,B,R,T=ext(l,b,r,t)
    s.pave(L,B,0,R,T,2,color)
    for y,slots in ((t,n),(b,a)):gapline(s,l,y,r,y,slots,z=2)
    for x,slots in ((l,w),(r,e)):gapline(s,x,b,x,t,slots,z=2)

def ping(s,u,v):
    x,y=s.xy(u,v)
    s.box(x-29,y-51,29,x+29,y+51,33,'blue',sides={5:'ws_table'},mode='fit',structural=True)
    for i in (-34,34):s.box(x-17,y+i-5,2,x+17,y+i+5,29,'stone')
    s.box(x-32,y-1,33,x+32,y+1,39,'ws_post').visual_only=True

def shade(s,x,y,sign,lit):
    # Narrow barrel vaults carried on one row of posts. Leave the crossings
    # to the basins free between the columns, including the central aisle.
    q=x+sign*627
    def rail(j,v):
        return q+24*j,y+v,189-3*j*j
    for j in range(-3,3):
        pts=[rail(j,-892),rail(j,892),rail(j+1,892),rail(j+1,-892)]
        s.facet(pts,'ws_metal')
        s.facet(pts[::-1],'ws_shade')
    for j in (-3,3):
        rod(s,rail(j,-892),rail(j,892),5,'iron')
    # The underside rises from 188 at +/-8 to 189 at the ridge. Seat
    # both the posts and the light brackets in a continuous steel spine.
    spine=s.box(q-8,y-892,185,q+8,y+892,188,'iron',sides={5:HIDE})
    spine.full=spine.visual_only=True
    for k in (-1,1):
        v=y+k*892
        s.facet([(q-8*k,v,188),(q+8*k,v,188),(q,v,189)],'iron')

    def brace(v,side):
        # Cut both ends of the square tube to the receiving surface.
        # The post face is at 4 and the outer roof panel falls from
        # 177 to 162 over 24 HU. A perpendicular cut leaves daylight.
        slope=42/62
        run=(177-125+48*15/24)/(slope+15/24)
        start=[];end=[]
        for dy,dz in ((2,2.4),(-2,2.4),(-2,-2.4),(2,-2.4)):
            u=run-dz/(slope+15/24)
            start.append((q+side*4,v+side*dy,125+4*slope+dz))
            end.append((q+side*u,v+side*dy,177-(u-48)*15/24))
        for i in range(4):
            s.facet((start[i-1],end[i-1],end[i],start[i]),'silver')
    for n in range(-5,6):
        v=y+n*173
        s.box(q-4,v-4,2,q+4,v+4,188,'silver',structural=True)
        s.box(q-7,v-7,2,q+7,v+7,11,'stone').visual_only=True
        if n%2:
            for j in (-1,1):brace(v,j)
    s.tier=1
    for n in (-2,0,3):
        v=y+n*173+86
        if n!=0 or sign==1:bench(s,q,v,2,90 if sign>0 else -90)
        s.box(q-6,v-52,175,q+6,v+52,182,'tube' if lit else 'silver').visual_only=True
        if lit and n!=0:s.pools.append((q-sign*40,v,146,(44,69,74),340))
    s.tier=0

def turn(s,x,y,a,b):
    # 76 HU quarter-circle corner. The angular collider shares the same
    # chord endpoints as the inner blue wall and cement coping.
    from .planar import shaped,wall
    def point(q,d):
        return x+a*d*cos(q*tau/12),y+b*d*sin(q*tau/12)
    for i in range(3):
        f=[point(i,54),point(i,98),point(i+1,98),point(i+1,54)]
        if a*b<0:f.reverse()
        obj=shaped(s,f,2,43)
        pts=obj.quad
        s.facet([(*p,43) for p in pts[::-1]],'stone')
        for j in (1,3):
            wall(s,pts[j],pts[(j+1)%4],2,36,'tile')
            wall(s,pts[j],pts[(j+1)%4],36,43,'silver')
    # Cover the little slivers of tiled blue floor beyond the coping.
    tri=[(x+76*a,y,5),(x,y+76*b,5),(x+76*a,y+76*b,5)]
    s.facet(tri if a*b>0 else tri[::-1],'tile')

def bathhouse(s):
    # The street-facing brickwork and two window bands appear in the first
    # seconds after 03:04. Leave a dry, open passage below the middle span.
    for a,b in ((7,38.5),(45.5,73.25)):
        s.block('西门游泳池楼',a,718.25,b,725.25,276,'ws_brick',
                sides={2:'ws_poolhouse',3:'ws_poolhouse'},mode='fit')
        l,t=s.xy(a,718.25);r,T=s.xy(b,725.25)
        s.box(l-8,t-8,271,r+8,T+8,285,'ws_brick',sides={5:'roof'}).visual_only=True
        for i in range(6):
            u=l+round((r-l)*(i+.5)/6)
            for v in (t-8,T+7):
                s.box(u-86,v-7,155,u+86,v+7,163,'stone').visual_only=True
        for v in (t+45,t+186):
            s.skin(l-4,v,41,l,v+96,108,'ws_eastglass',(0,),'fit')
            s.skin(r,v,41,r+4,v+96,108,'ws_eastglass',(1,),'fit')
    s.block('西门游泳池楼门厅',38.5,718.25,45.5,725.25,306,'ws_brick',z=145,
            sides={2:'ws_eastglass',3:'ws_eastglass',4:'ceiling'},mode='fit')
    for v in (718,725.5):
        s.box(*s.xy(38,v-.55),136,*s.xy(46,v+.55),150,'stone')
        s.box(*s.xy(40.75,v-.25),131,*s.xy(43.25,v+.25),136,'tube').visual_only=True
        s.pools.append((*s.xy(42,v),116,(67,65,51),315))
    for u in (38.5,45.5):
        for v in (718.25,725.25):
            s.box(*s.xy(u-.2,v-.2),2,*s.xy(u+.2,v+.2),305,'ws_brick',structural=True)

def pool(s):
    # Keep two separate west-gate pools with their own shade structures and
    # steps into and out of the drained beds. These are NOT Zhongnan.
    s.group='twin_pools'
    fence_court(s,4,717,79,776,n=[(42,6.5)],a=[(42,6)],e=[(724,6)],color='tile')
    bathhouse(s)
    for k,u in enumerate((25,58)):
        x,y=s.xy(u,751);w,h=458,936
        s.pave(x-w,y-h,2,x+w,y+h,4,'ws_swim',mode='fit')
        for sign in (-1,1):
            q=x+sign*w
            for lo,hi in ((-860,-678),(-530,530),(678,860)):
                s.box(q-22,y+lo,2,q+22,y+hi,36,'tile',structural=True)
                s.box(q-22,y+lo,36,q+22,y+hi,43,'silver',structural=True)
            for j in (-1,1):
                turn(s,x+(w-76)*sign,y+j*(h-76),sign,j)
                prop(s,'poolladder','urban/pool_ladder001',q-sign*16,y+j*742,45,0 if sign==1 else 180)
                a=y+604*j
                s.pave(q-22,a-74,2,q+22,a+74,43,'tile',sides={5:'silver'})
                for d in (-1,1):
                    for offset,H in ((22,29),(54,15)):
                        l,r=sorted((q+d*offset,q+d*(offset+32)))
                        s.pave(l,a-74,2 if d==sign else 4,r,a+74,H,'stone',sides={5:'ws_step' if H==15 else 'ws_nose'})
            t=y+h*sign
            s.box(x-w+76,t-22,2,x+w-76,t+22,43,'tile',sides={5:'stone'},structural=True)
            for i in range(8):
                v=x+round((i-3.5)*102)
                s.box(v-7,t-9,43,v+7,t+9,60,'silver')
                s.box(v-12,t-13,60,v+12,t+13,64,'blue')
            shade(s,x,y,sign,(sign==1)==(k==0))
        for j in (1,4,6):
            a=x+round((j-3.5)*102)
            prop(s,'buoy','unique/small_town/swimming_buoy001a',a,y+405-167*j,6,77)
    gate_frame(s,717*48,42*48,6*48,True,2)
    s.entrance('露天双池南门',42,714,90)
    s.entrance('露天双池东门',79,724,180)
    s.look('西门 · 露天双池',42,730,112,3)
    s.look('西门 · 池畔长棚',37,736,106,2)
    s.look('西门 · 旧泳池楼',39,733,-86,2)

def tables(s):
    # Both the GIS and the 03:04-03:11 aerial pass show four runs of blue
    # tables between the bathing block and dorm 21. Long axis east-west.
    fence_court(s,84,715,114,775,n=[(100,6)],e=[(745,6)],a=[(97,6)])
    for a in (85,100):
        for b in (716,736,756):
            s.pave(*s.xy(a,b),2,*s.xy(a+13,b+18),3,'ws_hard')
    for j,u in enumerate((88.5,95.5,102.5,109.5)):
        for i in range(18):
            x,y=s.xy(u,718.3+3*i+(2.4 if i>=9 else 0))
            if (j,i) in ((0,5),(2,13),(3,6)):continue
            s.box(x-51,y-29,29,x+51,y+29,33,'blue',sides={5:'ws_table_side' if j%3 else 'ws_table_east'},mode='fit',structural=True)
            for d in (-35,35):s.box(x+d-6,y-17,2,x+d+6,y+17,29,'stone').visual_only=True
            s.box(x-1,y-32,33,x+1,y+32,39,'ws_post').visual_only=True
    for u,v in ((92,729),(106,753),(106,734),(92,763)):
        x,y=s.xy(u,v)
        s.box(x-5,y-5,3,x+5,y+5,338,'silver',structural=True)
        s.box(x-41,y-5,334,x+41,y+5,340,'silver').visual_only=True
        for d in (-28,28):prop(s,'flood','urban/flood_light001_02',x+d,y,340,0 if d<0 else 180)
        if u==92:
            s.pools.append((x,y,235,(46,52,62),576))
            s.pools.append((x+122,y,129,(64,83,97),477))
    s.look('西门 · 乒乓球场',117,746,184,4)

def build(s):
    pool(s)
    s.group='west_sports'
    tables(s)
    fence_court(s,53,783,112,835,n=[(79,6)],e=[(809,6)],a=[(79,5)],w=[(808,8)])
    for i,u in enumerate((60,74,88,102)):
        for v in (797,820):court(s,u,v,12.5,22,'basket',i in (0,3))
    fence_court(s,-3,785,46,835,n=[(26,5)],e=[(810,6)],a=[(30,6)])
    # The western margin is a separated red/blue court run. Satellite
    # footprints and the icon count disagree. Fit the six full-width runs.
    for u in (4,20,36):
        for v in (798,822):
            court(s,u,v,12 if u==4 else 14,22,'tennis',
                  coating='ws_clay' if u==4 and v==798 else None)
    gapline(s,11.5,785,11.5,835,[(809,6)],z=2,style='screen')
    for v in (788,830):
        bench(s,*s.xy(116,v),4,90)
    s.look('北场南 · 篮球场巷',50,837,-65,3)
    s.group='south_courts'
    fence_court(s,3,198,122,246,n=[(64,7)],e=[(222,7)],a=[(72,7)],w=[(220,6)])
    for i in range(8):
        for j in range(2):court(s,11+14.6*i,210+24*j,13,22,'basket',i in (0,7))
    fence_court(s,84,253,122,315,n=[(99,6)],a=[(99,6)],e=[(285,7)])
    for u in (94,112):
        for v in (268,300):court(s,u,v,15,25,'tennis')
    fence_court(s,4,252,42,297,a=[(21,7)],e=[(275,6)],n=[(25,6)])
    for u in (14,32):
        for v in (264,286):court(s,u,v,14,20,'tennis')
    fence_court(s,4,305,41,366,n=[(23,6)],e=[(333,7)],a=[(23,6)])
    for u in range(10,38,8):
        for v in range(311,363,9):ping(s,u,v)
    fence_court(s,48,322,78,365,n=[(63,6)],e=[(343,7)],a=[(63,6)])
    for u in (56,70):
        for v in (330,343,356):court(s,u,v,8,12,'badminton',v==343)
    s.look('丁香西侧 · 南区球场',125,224,170,5)

