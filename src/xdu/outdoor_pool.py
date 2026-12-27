"""The two retired west-gate outdoor pools, kept distinct from Zhongnan.

The north field sector uses the same rim, steps, rusty platforms and eight working
ladders. Keep the entire middle of each empty pool open to combat.
"""
from source import HIDE
from .basins import WEST,skin,hide
from .swim_depth import End
from .fixtures import rod


class Platform(End):
    """Older, narrower cast platforms. Local U always points into the pool."""
    def pt(self,u,v,z):
        return self.x-self.side*v,self.y+self.side*u,z

    def cast(self,n,damaged):
        self.moulding(-10,10,((-10,43),(10,43),(10,45),(7,47),(-7,47),(-10,45)),'wr_skirt')
        self.moulding(-8,8,((-9,45),(9,45),(8,55),(-8,55)),'nt_rim')
        self.moulding(-8,8,((-8,55),(8,55),(12,59),(12,60),(-12,60),(-12,59)),'nt_rim')
        # An enamel rim, chamfered corners, an inset rubber pad and a grab bar.
        self.moulding(-14,14,((-13,60),(13,60),(14,61),(14,63),
                              (13,64),(-13,65),(-14,64),(-14,61)),edge={0:'wr_zinc'})
        pts=((-12,-10),(-12,10),(-10,12),(10,12),(12,10),(12,-10),(10,-12),(-10,-12))
        self.face([(u,v,64.8-u/26) for u,v in pts],'wr_skirt' if damaged else 'nt_sole')
        if not damaged:
            for v in (-10,10):
                rod(self.s,self.pt(9,v,60),self.pt(18,v,51),1.45,'silver',6)
            rod(self.s,self.pt(18,-11,51),self.pt(18,11,51),1.45,'silver',6)
        # Number on the dry face, visible when coming from the bathhouse.
        a,b,z=self.pt(-8,0,46)
        v=b-3*self.side
        tag=self.s.box(a-6,min(b,v),z,a+6,max(b,v),56,'nt_rim',mode='fit',
                       sides={2 if self.side==1 else 3:'nt_num'+str(n)})
        tag.full=tag.visual_only=True

    def touchwall(self):
        # This narrow ledge matches the coping and does not obscure the player.
        self.moulding(-17,17,((0,34),(2,34),(3,36),(2,37),(0,37)),'wr_zinc')
        self.moulding(-4,4,((0,-26),(.75,-26),(.75,31),(0,31)),'nt_stripe')
        self.moulding(-16,16,((0,6),(1.1,6),(1.1,11),(0,11)),'nt_stripe')


def climbing(s,l,b,r,t,deck,floor):
    for p in s.props:
        if p.get('_group')!='twin_pools' or p['kind']!='poolladder':continue
        x,y,_=p['origin']
        if not b<y<t or min(abs(x-l),abs(x-r))>12:continue
        # The MDL's local +X is the wet side of the wall. The short end
        # returns and rubber feet touch the same lip as the adjacent steps.
        x,k=(l,1) if abs(x-l)<12 else (r,-1)
        p['origin']=[x,y,deck+2]
        p['yaw']=0 if k==1 else 180
        a,A=sorted((x+2*k,x+5*k))
        s.control('func_simpleladder',(a,y-12,floor,A,y+12,deck),
            'xd_west_ladder'+str(len(s.west_ladders)),HIDE,[],team=0,
            **{'normal.x':float(k),'normal.y':0.,'normal.z':0.})
        s.boxes[-1].nav_skip=True
        s.west_ladders.append((x,y,k,floor,deck))
        for v in (-10,10):
            h=x-12*k
            hide(s,h-3,y+v-3,deck,h+3,y+v+3,deck+2,'wr_zinc')
            rod(s,(x,y+v,1),(x+2.25*k,y+v,1),1.8,'iron',6)
        # A dry approach needs the player to look up at the upper grip.
        # Two worn off-white chevrons on the wall between the stanchions
        # are visible from the floor. No popup, trigger, light or collider.
        end=End(s,x,y,k)
        for base in (22,29):
            for v in (-1,1):
                reach=6.7 if v>0 else 5.9
                u=.38
                points=[(u,0,base+3.7),(u,0,base+6.35),
                        (u,reach*v,base+2.45),(u,reach*v,base)]
                end.face(points if v>0 else points[::-1],'nt_rim')
        s.pools.append((x+23*k,y,78,(35,52,50),210))


def steps(s,l,b,r,t):
    for x,k in ((l,1),(r,-1)):
        for m in ((b+t)//2-604,(b+t)//2+604):
            for j in (-69,69):
                # Rated step heights change at the coping. Both rails terminate
                # above their own step. Keep the 134 HU between them unbroken.
                h=[(x-14*k,m+j,79),(x+89*k,m+j,40),(x+150*k,m+j,18)]
                for (a,y,z),base in zip(h,(43,4,-18)):
                    rod(s,(a,y,base),(a,y,z),1.7,'silver',6)
                for p,q in zip(h,h[1:]):rod(s,p,q,2,'silver',6)
            for i,h in enumerate((29,15,4,-7,-18)):
                a=x+(32*i+28)*k
                skin(s,a-2,m-72,a+2,m+72,h,'nt_stripe')
        # Open gutter sections stay clear of the ladder feet and stairs.
        for start,stop in ((-841,-769),(-509,509),(768,841)):
            for n in range(start,stop,150):
                u=x-11*k
                skin(s,u-5,(b+t)//2+n,u+5,(b+t)//2+min(stop,n+150),43,'nt_grate')


def install(s):
    if s.chapter!=15 or hasattr(s,'west_ladders'):return
    old=s.group,s.tier
    s.west_ladders=[]
    ox,oy=s.campus_origin
    s.group,s.tier='west_pool_depth',0
    try:
        # Retain each existing solid hull to avoid any change in the AI graph.
        existing={o.b:o for o in s.boxes if o.group=='twin_pools' and o.b[2] in (43,60)}
        for j,(L,B,R,T,deck,floor,_,n) in enumerate(WEST):
            l,b,r,t=L-ox,B-oy,R-ox,T-oy
            for y,k in ((b,1),(t,-1)):
                centre=y-22*k
                for i in range(n):
                    x=(l+r)//2+round((i-3.5)*102)
                    for d,h,u,v in ((43,60,7,9),(60,64,12,13)):
                        existing[(x-u,centre-v,d,x+u,centre+v,h)].mats=[HIDE]*6
                    Platform(s,x,centre,k).cast(i+1,(i+3*j+2*k)%9==0)
                    Platform(s,x,y,k).touchwall()
                s.pools.append(((l+r)//2,y+k*32,93,(60,70,66),335))
            climbing(s,l,b,r,t,deck,floor)
            steps(s,l,b,r,t)
        assert len(s.west_ladders)==8
    finally:
        s.group,s.tier=old

