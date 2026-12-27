"""Build real tiled wells below the surrounding floors.

Coordinates are survey HU. The indoor practice pool sits on the actual
soffit of the plant. Both exit stairways and both basement passages remain
walkable. Outside the west gate area the other two pools are disused.
"""
from copy import copy
from math import sin,cos,pi,ceil,hypot
from random import Random
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw
from source import HIDE,mat,normal,output
from .fixtures import rod
from . import ceramic
from .undercroft import _minus
from materials import label

# x0, y0, x1, y1, deck, floor, remaining water, lanes
MAIN=(41891,12316,43741,13241,17,-63,-18,10)
CLASS=(44232,12264,45144,13176,5,-40,-9,8)
WEST=[(x-436,35134,x+436,36962,43,-29,None,8) for x in (1200,2784)]

def texture(col,seed):
    rng=np.random.default_rng(seed)
    y,x=np.mgrid[:256,:256]
    f=rng.normal(0.,5.,size=x.shape)
    for n in (6,16,51):
        q=Image.fromarray(rng.normal(128,30,(n,n)).clip(0,255).astype('uint8'))
        f+=(np.asarray(q.resize((256,256),Image.Resampling.BICUBIC))-128.)*.28
    return Image.fromarray((f[:,:,None]+col).clip(0,255).astype('uint8'))

def paints():
    from . import swim_lockers,pool_service
    yield from swim_lockers.paints()
    yield from pool_service.paints()
    for j,(key,c) in enumerate((('nt_bed',(129,162,154)),('nt_stripe',(37,62,69)),('nt_wall',(167,177,157)),
              ('nt_pad',(49,77,101)),('nt_rim',(182,179,161)),('nt_flag',(168,126,61)),('nt_rust',(126,56,47)))):
        yield key,(ceramic.ceramic(c,6281+j,key=='nt_wall') if j<3 else texture(c,6281+j))
    for key,level in [('nt_matchwall',MAIN[6]),('nt_classwall',CLASS[6]),('nt_oldwall',23)]:
        yield key,ceramic.ceramic((167,177,157),6283,True,level=level,dry=key=='nt_oldwall')
    yield 'scare_nt_sockets',ceramic.sockets()
    for j,col in enumerate(((151,68,53),(187,143,51),(38,84,111),(42,100,82))):
        yield 'nt_cord'+str(j),ceramic.roller(col,j)
    yield 'nt_sole',ceramic.rubber()
    for i in range(10):
        im=texture((172,172,158),130+i)
        d=ImageDraw.Draw(im)
        label(d,(128,122),str(i),174,165,'#853b32')
        d.line((14,224,242,224),'#4c6269',10)
        yield f'nt_num{i}',im.resize((128,128),Image.Resampling.LANCZOS)
    yield 'nt_grate',ceramic.grate()
    im=texture((42,56,56),987)
    d=ImageDraw.Draw(im)
    for r in range(90,4,-17):
        d.ellipse((128-r,128-r,128+r,128+r),outline='#121a1b',width=9)
    yield 'nt_drain',im
    # A periodic tangent field, small capillary ripples over two surface waves.
    y,x=np.mgrid[:256,:256]*2*pi/256
    q=np.zeros_like(x);r=Random(131)
    for i in range(43):
        u,v=r.randint(2,33),r.randint(-29,29)
        q+=np.sin(u*x+v*y+r.random()*9)/hypot(u,v)**1.29
    n=np.stack([np.roll(q,-1,i)-np.roll(q,1,i) for i in (0,1)]+[np.ones_like(x)*1.4415],axis=2)
    n/=np.linalg.norm(n,axis=2)[:,:,None]
    waves=Image.fromarray((127.5+n*127.4).clip(0,255).astype('uint8'))
    yield 'nt_ripple',waves
    # The two materials use different probes and independent wave directions.
    yield 'nt_ripple_train',Image.fromarray((127.5+n.transpose(1,0,2)[:,:,[1,0,2]]*127.4).clip(0,255).astype('uint8'))

def cut(s,o,rect):
    x,y,z,X,Y,Z=o.b
    idx=next(i for i,v in enumerate(s.boxes) if o is v)
    parts=[]
    for l,b,r,t in _minus(((x,y,X,Y),),rect):
        v=copy(o);v.b=(l,b,z,r,t,Z);v.mats=o.mats.copy()
        parts.append(v)
    s.boxes[idx:idx+1]=parts

def hide(s,l,b,z,r,t,h,key,visible=(0,1,2,3,4,5),mode='tile'):
    s.skin(l,b,z,r,t,h,key,visible,mode)

def skin(s,l,b,r,t,z,m):
    # Horizontal marking laid on the tile. Only the top is submitted.
    # Tile joints must retain their world pitch over a full 50 m lane.
    mode='channel' if m=='nt_grate' else 'tile' if m in ('nt_stripe','nt_rim') else 'fit'
    hide(s,l,b,z,r,t,z+1,m,(5,),mode)

def strainer(s,x,y,floor):
    # Recessed dark disk, bevelled metal annulus, five raised bars and
    # mounting bolts. The visible height above the walkable bed is <2 HU.
    def circle(r,z,n=16):
        return [(x+r*cos(i*2*pi/n),y-r*sin(i*2*pi/n),floor+z) for i in range(n)]
    prev=circle(10.4,.16)
    for radius,z,key in ((9.8,1.22,'wr_zinc'),(7.6,1.22,'silver'),(7.4,.34,'iron')):
        nxt=circle(radius,z)
        for j in range(16):s.facet([prev[j-1],prev[j],nxt[j],nxt[j-1]],key)
        prev=nxt
    s.facet(prev,'nt_drain')
    for i in range(-6,7,3):
        w=(7.6**2-i*i)**.5
        rod(s,(x+i,y-w,floor+.91),(x+i,y+w,floor+.91),.58,'wr_zinc',5)
    for u,v in ((8.65,0),(-8.65,0),(0,8.65),(0,-8.65)):
        s.facet([(a+u,b+v,h) for a,b,h in circle(.63,1.35,6)],'iron')


def slab(s,q,west=False):
    l,b,r,t,deck,floor,liquid,n=q
    if q==MAIN:
        s.depressions.append((l,b,r,t,-68))
        slab=next(o for o in s.boxes if o.b==(41606,12048,0,44026,13392,6))
        cut(s,slab,q[:4])
        for o in s.boxes:
            if o.b==(42786,12504,7,42922,12586,8):
                o.b=(42786,12504,-62,42922,12586,-61)
    if q==CLASS:
        # Cut through the practice deck and the roof down to the concrete
        # soffit. No second surface at ground level can block player descent.
        for kind in ('top','slab','wall'):
            o=next(o for o in s.boxes if getattr(o,'under',None)==kind and
                   o.b[0]<l and o.b[3]>r and o.b[1]<b+8 and o.b[4]>=t)
            cut(s,o,q[:4])
        for o in s.boxes:
            a,v,z,A,V,H=o.b
            if l<a<A<r and 12242<=v<=12264 and V>12264 and -33<=z<=-22:
                o.b=a,v-26,z,A,V-26,H
        # Remove four raised steel bars where they overhung the old top.
        s.boxes[:]=[o for o in s.boxes if not (o.group=='swim' and o.b[2]==5 and
             o.b[5]==11 and l-20<=o.b[0]<=o.b[3]<=r+20 and b-20<=o.b[1]<=o.b[4]<=t+20)]
    if west:
        s.depressions.append((l,b,r,t,-32))
        o=next(o for o in s.boxes if o.group=='twin_pools' and o.b[2]==0 and o.b[5]==2 and
               o.b[0]<=l and o.b[3]>=r and o.b[1]<=b and o.b[4]>=t)
        cut(s,o,q[:4])
    low=-32 if west else -68 if q==MAIN else -52
    bed=s.pave(l,b,low,r,t,floor,'nt_bed',sides={4:'ceiling'})
    if q==CLASS:bed.under='poolfloor'
    # Dry, grouted inside face. The low wall has real 9-HU thickness
    # behind the finish. Keep the grate on the deck side of the rim.
    for i,(x,y,X,Y) in enumerate(((l-9,b,l,t),(r,b,r+9,t),(l,b-9,r,b),(l,t,r,t+9))):
        if q==CLASS:
            # The remaining deck already contains an actual 57 HU wall.
            # Slim tile returns are bonded to the inside of that wall.
            h=deck
            side=i^1;u,v,_=normal(side)
            if i==0:x=X
            if i<2:
                xx=x+u
                hide(s,min(x,xx),y,floor,max(x,xx),Y,h,'nt_wall',(side,))
            else:
                y=b if i==2 else t
                hide(s,l,min(y,y+v),floor,r,max(y,y+v),h,'nt_wall',(side,))
        else:
            # A narrow wall under the deck. Expose the upper edge of
            # the coping below the original 6..17 HU perimeter platform.
            # The west paving already closes z=0..2 on these surfaces.
            s.pave(x,y,floor,X,Y,0,'nt_wall')
        # Raised lip and trench sit outside every entrance step.
        def band(a,A):
            if i==0:return (l-A,b,l-a,t)
            if i==1:return (r+a,b,r+A,t)
            if i==2:return (l,b-A,r,b-a)
            return (l,t+a,r,t+A)
        if not west:
            skin(s,*band(0,6),deck,'nt_rim')
            start,end=(b,t) if i<2 else (l,r)
            count=ceil((end-start)/180)
            cuts=[round(start+(end-start)*v/count) for v in range(count+1)]
            for u,v in zip(cuts,cuts[1:]):
                x0,y0,x1,y1=band(8,18)
                if i<2:y0,y1=u,v
                else:x0,x1=u,v
                if min(x1-x0,y1-y0)>0:skin(s,x0,y0,x1,y1,deck,'nt_grate')
    # Dark tiled Ts follow each individual lane and turn up at the ends.
    for j in range(n):
        if west:
            x=(l+r)//2+round((j-(n-1)/2)*102)  # line up with both rows of plinths
            skin(s,x-5,b+64,x+5,t-64,floor,'nt_stripe')
            for k in (b+64,t-64):skin(s,x-21,k-6,x+21,k+6,floor+1,'nt_stripe')
        else:
            y=round(b+(t-b)*(j+.5)/n)
            skin(s,l+65,y-5,r-65,y+5,floor,'nt_stripe')
            for k in (l+65,r-65):skin(s,k-5,y-22,k+5,y+22,floor+1,'nt_stripe')
            for i,(x,u) in enumerate(((l,1),(r,-1))):
                a=x+(q==CLASS)*u
                hide(s,min(a,a+u),y-5,floor+2,max(a,a+u),y+5,deck-8,'nt_stripe',(1-i,),'tile')
    for x in (l+44,r-44):
        for y in (b+42,t-42):strainer(s,x,y,floor)


def stairs(s,q):
    l,b,r,t,deck,floor,liquid,n=q
    x=(l+r)//2;y=(b+t)//2
    west=q in WEST
    for sign in (-1,1):
        if west:
            # Align these continuation steps with both 148-HU breaks in
            # the existing coping. The old two top treads are kept.
            side=l if sign==1 else r
            for mid in (y-604,y+604):
                for o in s.boxes:
                    a,v,z,A,V,h=o.b
                    if o.group=='twin_pools' and z==4 and v==mid-74 and V==mid+74 and min(abs(side-a),abs(side-A))<35:
                        o.b=a,v,floor,A,V,h
                for j,H in enumerate((4,-7,-18)):
                    a,A=sorted((side+sign*(64+32*j),side+sign*(96+32*j)))
                    s.pave(a,mid-74,floor,A,mid+74,H,'stone',sides={5:'ws_step'})
            continue
        edge=b if sign==1 else t
        count=6 if q==MAIN else 4
        for mid in ([x-342,x+342] if q==MAIN else [x+sign*185]):
            # These portable service steps keep the drained basin reversible
            # for bots even when the rail ladders are not climbable MDLs.
            for j in range(1,count):
                y0,y1=sorted((edge+sign*32*(j-1),edge+sign*32*j))
                H=round(deck+(floor-deck)*j/count)
                s.pave(mid-72,y0,floor,mid+72,y1,H,'nt_wall',sides={5:'nt_rim'})
                v=y1-4 if sign>0 else y0
                skin(s,mid-72,v,mid+72,v+4,H,'nt_stripe')
            # Tube rails follow the slope and finish over the lowest tread.
            for u in (-67,67):
                a=mid+u
                end=32*(count-1)-5
                for d,H in ((4,deck-11),(end,floor+11)):
                    rod(s,(a,edge+d*sign,H-4),(a,edge+d*sign,H+38),1.8,'silver',6)
                rod(s,(a,edge+4*sign,deck+26),(a,edge+end*sign,floor+48),2.1,'silver',6)
            s.pools.append((mid,edge+sign*81,deck+67,(44,52,46),203))
    if west:
        for p in s.props:
            X,Y,H=p['origin']
            if not (l<X<r and b<Y<t and p['kind']=='buoy'):continue
            if min(X-l,r-X)<198 and abs(abs(Y-y)-604)<128:
                p['origin'][1]+=172
            p['origin'][2]=floor

def blocks(s,q):
    # Two white pedestals at a time. Their numeral sits on the side of
    # an actual solid. The incline, blue cap and kickboard cast shadows.
    l,b,r,t,deck,floor,liquid,n=q
    if q!=MAIN:return
    x=(l+r)//2
    rungs=range(10)
    for j in (-1,1):
        a=x+j*956
        for k in rungs:
            v=round(b+(k+.5)*92.5)
            found=[o for o in s.boxes if o.group=='swim' and sum((o.b[0],o.b[3]))==2*a and o.b[1]+o.b[4]==2*v and deck<=o.b[2]<46]
            if len(found)!=2:raise ValueError(('missing takeoff pad',q,a,v,len(found)))
            plinth,cap=sorted(found,key=lambda o:o.b[5])
            plinth.mats=[mat('nt_rim')]*6
            cap.mats=[mat('nt_rim')]*5+[mat('nt_pad')]
            if plinth.b[5]-deck<12:continue
            for f in (2,3):
                u=plinth.b[1] if f==2 else plinth.b[4]
                c=u-1 if f==2 else u
                hide(s,a-10,c,deck+1,a+10,c+1,plinth.b[5],f'nt_num{k}',(f,),'fit')
            H=cap.b[5]
            ledge=a+j*14
            hide(s,ledge-3,v-16,H,ledge+3,v+16,H+6,'nt_pad')
            # Stainless grab handle on the wet side.
            reach=a-j*20
            for u in (-12,12):rod(s,(reach,v+u,H-4),(reach,v+u,H-16),1.25,'silver',4)
            rod(s,(reach,v-12,H-16),(reach,v+12,H-16),1.25,'silver',4)
    if q==MAIN:
        # Centre the stanchions on the two 8 HU coping strips. At the
        # south end the gallery stair walls end exactly 8 HU from the
        # water. Keep the first pennant and cable wholly clear of them.
        south,north=b-4,t+4
        span=north-south
        for sign in (-1,1):
            a=x+sign*734
            p=lambda dist:(a,south+dist,deck+138-16*sin(pi*dist/span))
            for k in (south,north):
                rod(s,(a,k,deck+4),(a,k,deck+142),2.8,'silver',7)
                # The narrow boot covers the seam between the rail and
                # the stone lip. Close the tube above the cable as well.
                rod(s,(a,k,deck+.5),(a,k,deck+4),3.5,'iron',7)
                for radius,h,m in ((3.5,deck+4,'iron'),(2.8,deck+142,'silver')):
                    s.facet([(round(a+radius*cos(theta),4),round(k+radius*sin(theta),4),h)
                             for theta in (2*pi*(j+.5)/7 for j in reversed(range(7)))],m)
            for i in range(24):
                begin=i*span/24
                end=(i+1)*span/24
                rod(s,p(begin),p(end),.82,'iron',4)
                if i in ((3,9) if sign==1 else (13,)):continue
                X,Y,H=p((begin+end)*.5)
                cloth=('nt_rust','nt_flag','nt_pad','nt_rim')[(i+int(sign>0))%4]
                tip=(X+4*sin(i),Y+7*sin(i*.36),H-27-6*cos(i))
                tri=[p(begin+4),p(end-4),tip]
                s.facet(tri,cloth);s.facet(tri[::-1],cloth)
        # Drain inspection lights on the upper gallery are partially lit.
        for i in range(-2,3):
            for Y in (b+30,t-30):
                a=x+350*i
                if (i,Y) in ((-1,b+30),(1,t-30)):continue
                s.pools.append((a,Y,117,(43,56,58),342))

def moving_faces(e):
    # A shared ring at each joint keeps the floats watertight and the
    # glints continuous as the pump lowers each entire line. The walking
    # breaks at the stairs have a cap on BOTH sides of the break.
    size=e['_span'];n=e['_segments'];j=e['_lane']
    main=n==30
    def allowed(i):
        if i<0 or i>=n:return False
        mid=(i+.5)*size/n-size*.5
        if main and j in (1,9) and abs(abs(mid)-342)<106:return False
        if not main and j in (1,7):
            landing=185 if j==1 else -185
            if abs(mid-landing)<101:return False
        return True
    def ring(a,r):
        x=(a-.5)*size
        # Source indexes vertices in local model space. Use a set of five
        # drape profiles across the sixteen separately moving ropes. Adjacent
        # lanes remain different and every drum, end cap and gap is retained.
        profile=(j-1)%5+1
        y=sin(2*pi*a)*(3.1+3*sin(profile))+sin(9*pi*a+profile)*1.2
        z=.46*sin(pi*a*7+profile)
        return [(round(x,4),round(y+cos(pi*b/3)*r,4),round(z+sin(pi*b/3)*r,4)) for b in range(6)]
    for i in range(n):
        if not allowed(i):continue
        band=(0 if i<3 or i>=n-3 else 3 if j in (1,9) else 1 if j in (4,5,6) else 2)
        if not main:band=(0,1,2)[(i+j)%3]
        color='nt_cord'+str(band)
        # Keep each moving inline model well below 1,024 faces.
        # Two broad drums near the ends and the gaps where players climb.
        # Between them, one tapered drum per span retains a narrow spindle.
        # Retain the paired rollers around the entry gaps and both end
        # walls. Long clear spans need fewer changes in the mould profile.
        close=not allowed(i-1) or not allowed(i+1) or i%10==2
        section=(((.070,3.26),(.430,3.26),(.500,1.54),
                  (.570,3.26),(.930,3.26),(1.,1.54))
                 if close else ((.092,3.26),(.908,3.26),(1.,1.54)))
        a=ring(i/n,1.54)
        if not allowed(i-1):yield a,'nt_pad'
        for interval,radius in section:
            b=ring((i+interval)/n,radius)
            # The conical shoulders use the colour of the roller, while
            # the narrow joint catches a darker glint as the line moves.
            for k in range(6):yield [a[k-1],b[k-1],b[k],a[k]],color
            a=b
        if not allowed(i+1):yield a[::-1],'nt_pad'

def fluid(s,q):
    if q in WEST:return
    l,b,r,t,deck,floor,liquid,n=q
    suffix='main' if q==MAIN else 'practice'
    name='xd_pool_'+suffix
    # Stop just above the lowest floor. Water and lane buoys go down
    # together. The solid bed, deck, steps and safety rails never move.
    drop=liquid-floor-(9 if q==MAIN else 7)
    s.control('func_water_analog',(l+1,b+1,floor,r-1,t-1,liquid),name,HIDE,[],
            movedir='90 0 0',speed=round(drop/9,3),movedistance=drop,startposition=0,spawnflags=0)
    water=s.boxes[-1];water.mats[5]=mat('nt_ripple' if q==MAIN else 'nt_ripple_train');water.mode='tile';water.nav_skip=True
    # Both well decks remain reachable by the wide stairs with or without
    # the pump. Parenting is local to this map and uses no global state.
    for i in range(1,n):
        x,y=(l+r)//2,round(b+(t-b)*i/n)
        z=liquid+3
        half=(r-l)//2
        e=s.control('func_brush',(x-half,y-12,z-5,x+half,y+12,z+5),
               'xd_lane_'+suffix+str(i),HIDE,[],parentname=name,Solidity=1,
               _detail='floats',_span=2*half-6,_segments=30 if q==MAIN else 18,_lane=i)
        s.boxes[-1].nav_skip=True
    s.ent('ambient_generic',(l+r)//2,b+120,deck+10,targetname='xd_drain_motor',message='ambient/ambience/crucial_pumproom_amb_loop.wav',
          health=8,spawnflags=16,radius=1700)

def build(s):
    save=s.group,s.tier
    s.boxes[:]=[o for o in s.boxes if not any(m in o.mats for m in ('xdu/swimlanes','xdu/so_learn','xdu/ws_swim'))]
    for q in [MAIN,CLASS,*WEST]:
        s.group,s.tier=('swim',2) if q not in WEST else ('twin_pools',0)
        slab(s,q,q in WEST)
        stairs(s,q)
        blocks(s,q)
        fluid(s,q)
    s.group,s.tier=save

