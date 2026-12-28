"""Scaled, inset locker runs, including stripped-out bays in the changing rooms."""
from collections import defaultdict
from math import cos,sin,tau
from source import HIDE,mat
from .living import Front


def paints():
    """Each bank shares number plates across its three doors."""
    from furniture import Face,_tint
    # Worn cotton at the broken doors. Use a small repeat so that it
    # stays fine at arm's length on the horizontal and hanging pieces.
    import numpy as np
    from PIL import Image
    u,v=np.mgrid[:128,:128]
    grain=np.random.default_rng(482).normal(0,4.2,u.shape)
    nap=grain+(u%4-1.5)*2.5+(v%3-1.)*1.7+np.sin(v*np.pi/32.)*4.8
    for key,col in (('nt_towel',(159,156,138)),('nt_fold',(48,63,63))):
        yield key,Image.fromarray((nap[:,:,None]+np.array(col)).clip(0,255).astype('uint8'))
    # Rubber outlets and a retaining screw below the flared shower head.
    head=Face(192,192,'#919894')
    for r,c in ((92,'#414747'),(87,'#b1b4aa'),(83,'#677477')):
        head.oval((96-r,96-r,96+r,96+r),c)
    for n,r in ((6,25),(12,48),(18,71)):
        for i in range(n):
            a=(i+.25)*tau/n
            x,y=round(96+cos(a)*r),round(96+sin(a)*r)
            head.oval((x-7,y-6,x+7,y+8),'#acb4ad')
            head.oval((x-6,y-7,x+6,y+4),'#263335')
            head.oval((x-3,y-3,x+3,y+2),'#080e10')
    head.oval((88,88,104,104),'#9ca19c','#343c38',2)
    head.line((91,93,101,99),'#303a39',2)
    yield 'nt_rain',head.result((128,128),3)
    for i in range(18):
        f=Face(504,584,'#182729')
        r=f.rng
        r.seed(72902+i)
        for col in range(3):
            x=168*col
            base=_tint(('#6b7f81','#758584','#64747b','#677c80')[(i//3)%4],r.randint(-5,6))
            f.panel((x+3,4,x+164,580),base,5)
            # Shallow louvers, an inserted number card and a keyed latch.
            for top in (29,494):
                for y in range(top,top+59,12):
                    f.line((x+32,y,x+136,y),'#343e3f',5)
                    f.line((x+34,y-3,x+133,y-3),'#a3aca4',2)
            f.panel((x+38,128,x+132,183),'#354247',3,True)
            f.box((x+43,133,x+127,176),'#d2d4c7')
            f.label(x+85,155,f'{i*3+col+1:02}',33,'#343c38','mono')
            f.panel((x+113,232,x+149,325),'#445154',3,True)
            f.line((x+130,243,x+130,311),'#b7b6a9',7)
            f.oval((x+118,344,x+142,368),'#a9afa9','#283333',3)
            f.line((x+130,351,x+130,363),'#303430',4)
            for y in (82,282,468):
                f.box((x+1,y,x+9,y+24),'#4e5c5e')
                f.line((x+3,y,x+3,y+22),'#a5a999',2)
            for _ in range(180):
                a,b=x+r.randrange(11,155),r.randrange(7,580)
                f.line((a,b,a+r.randrange(2,14),b+r.randrange(-3,3)),(218,219,209,r.randrange(11,61)),r.choice([1,1,2]))
            for a in range(x+6,x+166,2):
                b=580-r.randrange(2,85)
                f.line((a,580,a,b),(51,37,25,r.randrange(9,61)),2)
        if i in (4,14):
            f.poly([(15,254),(111,246),(122,358),(80,352),(42,366),(24,355)],'#c5b692')
            f.label(65,283,'停用' if i==4 else '缺锁',24,'#5b332b','chalk')
            f.line((25,309,108,301),'#715543',2)
            f.line((51,249,77,247),'#999286',13)
            f.line((48,249,62,244),'#c8bea8',3)
        yield 'nt_keys'+str(i),f.result((256,256),4)


def stripped(f,a,b,low,top,depth):
    """The bank has lost its leaves. A wet towel laps over a real shelf."""
    def trim(u,d,z,U,D,h,m):
        f.box(u,d,z,U,D,h,m,decor=True).full=True
    trim(a,depth-2,low,b,depth,top,'iron')
    div=[a,a+round((b-a)/3),b-round((b-a)/3),b]
    for j,u in enumerate(div):
        trim(u-(1 if j else 0),0,low,u+(1 if j<3 else 0),depth-1,top,'wr_zinc')
    for z in (low+1,top-21,top-2):trim(a,1,z,b,depth-2,z+1,'wr_zinc')
    u,U=div[1]+2,div[2]-2
    trim(u,-1,low+36,U,depth-2,low+37,'wr_zinc')
    trim(u+3,-1,low+37,U-3,depth-6,low+39,'nt_towel')
    trim(u+3,-3,low+15,U-3,-1,low+39,'nt_towel')
    trim(u+3,-4,low+19,U-3,-3,low+21,'nt_pad')
    trim(div[2]+4,3,low+2,div[3]-4,depth-6,low+7,'nt_fold')



def _head(s,x,y):
    """Gravity-fed head with a rolled rim. The arm bears on its upper neck."""
    def ring(r,z):
        return [(x+r*cos(i*tau/12),y+r*sin(i*tau/12),z) for i in range(12)]
    lower=ring(5,98)
    s.facet(lower,'nt_rain')
    for radius,height,key in ((5,99,'wr_zinc'),(1.75,102,'silver')):
        upper=ring(radius,height)
        for i in range(12):
            s.facet([lower[i-1],upper[i-1],upper[i],lower[i]],key)
        lower=upper
    s.facet(lower[::-1],'wr_zinc')


def _wet_fittings(s):
    """Restore the thickness of wet-room fittings without changing player hulls."""
    from .fixtures import rod
    cy=s.cores['swim'][1]
    parts={o.b:o for o in s.boxes if o.group=='swim' and not o.owner}
    heads=set()
    def trim(*args):
        item=s.box(*args)
        item.visual_only=item.full=True
        item.scale_lip=False
    for (l,b,z,r,t,h),o in parts.items():
        w,d=r-l,t-b
        if (w,d,z,h)==(32,22,6,528) and o.mats[0]==mat('so_pier'):
            # The practice pool has a lower floor than the competition hall.
            # Bridge both the foot and the gap under the reinforced ceiling.
            trim(l,b,5,r,t,6,'wr_skirt')
            trim(l-3,b-3,528,r+3,t+3,538,'wr_zinc')
        if o.structural:continue
        # Ceiling-mounted luminaires, headers over the changing stalls,
        # raft suspension channels, two gallery edges, and practice lights.
        if ((w,d,z,h) in ((16,188,179,190),(96,16,186,208),(16,286,481,488),
                          (4,1198,509,516),(1268,10,243,247),(1268,20,396,414))
                or (min(w,d),max(w,d),z,h) in ((18,60,186,190),(12,54,184,186))):
            o.full=o.visual_only=True
            o.scale_lip=False
        if (w,d,z,h)!=(6,12,28,104) or o.mats[0]!=mat('silver'):continue
        # Reuse the three non-solid shower pieces. The old flattened riser
        # ended one unit short of its backing. Assemble from the tile face.
        x=(l+r)//2
        north=b>cy
        f=Front(s,x,b-1 if north else t+1,2 if north else 3)
        arm=parts[f.bounds(-6,3,103,6,27,109)]
        head=parts[f.bounds(-4,25,99,4,35,105)]
        o.b=f.bounds(-6,0,42,6,9,48)
        arm.b=f.bounds(-2,4,102,2,32,105)
        arm.mats=[mat('wr_zinc')]*6
        heads.add(id(head))
        _head(s,*f.pt(0,30))
        o.full=arm.full=True
        # Wall-mounted mixer and keeper carry a six-sided pipe. Keep the
        # head at its original height and reach, outside the standing hull.
        a,c=f.pt(0,6)
        rod(s,(a,c,47.5),(a,c,102.5),1.35,'wr_zinc',6)
        f.box(-2,0,84,2,5,88,'iron',decor=True).full=True
        for u,colour in ((-5,'nt_pad'),(2,'nt_rust')):
            f.box(u,9,43,u+3,11,47,'wr_zinc',colour,side=f.f^1,decor=True).full=True
    assert len(heads)==12
    s.boxes[:]=[o for o in s.boxes if id(o) not in heads]


def install(s):
    """Retain every base collision hull. Face numbers increase left to right."""
    from .sector import site
    if 'swim' not in s.ch.active or hasattr(s,'locker_runs'):return
    _,dy=site(s,2)
    rows=defaultdict(list)
    for o in s.boxes:
        if o.group!='swim' or o.owner:continue
        l,b,z,r,t,h=o.b
        for k,m in enumerate(o.mats[:4]):
            if m!=mat('locker'):continue
            assert k in (1,2,3)
            a,v,w,d={1:(r,b,t-b,r-l),2:(l,b,r-l,t-b),3:(r,t,r-l,t-b)}[k]
            rows[k,v if k>1 else a].append((v if k==1 else a if k==2 else -a,o,a,v,w,d))
    old=s.group,s.tier
    stats=dict(walls=0,banks=0,open=0,latches=0)
    try:
        s.group,s.tier='swim',0
        for (k,side),row in sorted(rows.items()):
            n=0
            for _,o,x,y,w,d in sorted(row,key=lambda t:t[0]):
                z,h=o.b[2],o.b[5]
                o.mats[k]=HIDE
                o.full=True
                f=Front(s,x,y,k)
                def face(a,b,low,high,key,v=0,mode='fit'):
                    return s.skin(*f.bounds(a,v,low,b,v+1,high),key,(k,),mode)
                # A divider also has a tiled wall above both banks.
                low=z+5
                top=min(h-4,low+79)
                head=min(h,top+9)
                face(0,w,z,low,'iron')
                face(0,w,top,head,'wr_zinc')
                if head<h:face(0,w,head,h,'nt_wall',mode='tile')
                f.box(0,-2,top-1,w,1,top+2,'iron',decor=True).full=True
                count=round(w/72)
                stats['walls']+=1
                for i in range(count):
                    a,b=round(i*w/count),round((i+1)*w/count)
                    if (k,side-dy,n) in ((2,-3033,7),(3,-4518,10),(3,-4832,14)):
                        stripped(f,a,b,low,top,min(31,d-3))
                        stats['open']+=1
                    else:
                        face(a,b,low,top,'nt_keys'+str(n))
                        # Raised pulls on the two banks beside the competition deck.
                        if side-dy==-3033:
                            for j in range(3):
                                u=round(a+(j+.774)*(b-a)/3)
                                f.box(u-1,-2,low+37,u+1,0,low+46,'wr_zinc',decor=True).full=True
                                stats['latches']+=1
                    n+=1
                    stats['banks']+=1
                assert n<=18
        _wet_fittings(s)
        s.locker_runs=stats
    finally:s.group,s.tier=old

