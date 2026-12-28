"""Completion details at the two indoor pools in the opening chapter.

Apply in sector coordinates, after the base equipment and furniture passes,
before sector.finish. Treads keep their original support hulls. Ladders
use a separate, narrow native climbing volume.
"""
from math import cos, sin, tau
from source import HIDE, mat
from . import basins
from .fixtures import rod


class End:
    """U points to the water and V across the lane, preserving handedness."""
    def __init__(self,s,x,y,side):
        self.s=s
        self.x,self.y,self.side=x,y,side

    def pt(self,u,v,z):
        return self.x+self.side*u,self.y+self.side*v,z

    def face(self,points,key):
        self.s.facet([self.pt(*pt) for pt in points],key)

    def moulding(self,left,right,outline,key='nt_rim',edge=None):
        """Convex U/Z cross-section, positive winding, extruded across V."""
        a=[self.pt(u,left,z) for u,z in outline]
        b=[self.pt(u,right,z) for u,z in outline]
        self.s.facet(a[::-1],key)
        self.s.facet(b,key)
        for j in range(len(outline)):
            i=(j+1)%len(outline)
            self.s.facet((a[j],a[i],b[i],b[j]),edge.get(j,key) if edge else key)

    def deck(self,top,full,width):
        # Replace the visible faces of the existing five-unit collision
        # cap. The pad is slightly higher at its dry end. An enamel border
        # surrounds a chamfered anti-slip insert.
        def level(u):
            return top+(.96-.042*u if full else .07)
        w=width-1.2
        shape=((-w,top-5),(w,top-5),(width,top-3.8),(width,level(w)-1),
               (w,level(w)),(-w,level(-w)),(-width,level(-w)-1),(-width,top-3.8))
        self.moulding(-21,21,shape,edge={0:'silver'})
        self.face([(u,v,level(u)+.22) for u,v in (
            (-19,-16),(-19,16),(-17,18),(17,18),(19,16),(19,-16),(17,-18),(-17,-18))],
            'nt_sole')
        if not full:return
        # The freestanding, rounded rear footrest is white on the supplied
        # installation photograph. The dark-blue surface continues below it.
        self.moulding(-17,17,((-12,level(-12)+.22),(3,level(3)+.22),(-4.6,top+10.2),
                              (-5.6,top+11.1),(-6.8,top+11.3),(-7.9,top+10.6),(-10.8,top+6.8)))
        # Shallow rail socket markings on a single enamel strip per side.
        # Match the very slight downward slope of the lip with the upper
        # margin, staying within the straight vertical part of its cheek.
        for side in (-1,1):
            q=[(u,21.08*side,top+z) for u,z in ((-19,-3.64),(-3,-3.64),(-3,.02),(-19,.02))]
            self.face(q if side==1 else q[::-1],'scare_nt_sockets')

    def pedestal(self,d,top,w):
        # Wet-side moulded support flares out to the underside of the tray.
        # Leave the existing stainless grab bar and the side number exposed.
        levels=((d+3,w),(d+6,w+.65),(top-10,w+1.1),
                (top-7,w+(19.15-w)*.72),(top-5,19.15))
        for (z,u),(h,U) in zip(levels,levels[1:]):
            self.face(((u,-10,z),(U,-10,h),(U,10,h),(u,10,z)),'nt_rim')
            for side in (-1,1):
                q=((w,side*10,z),(u,side*10,z),(U,side*10,h),(w,side*10,h))
                if u==w:q=q[1:]
                self.face(q if side>0 else q[::-1],'nt_rim')
        # A short access step occupies only the existing dry overhang. Its
        # pair of brackets and boot tread clear the moving hands and feet.
        toe=21.5 if w==13 else 20.5
        h=d+(11 if w==13 else 9)
        self.moulding(-11,11,((-toe+.6,h-2),(-w,h-2),(-w,h),(-toe,h),(-toe,h-1.4)),
                      edge={2:'nt_pad'})
        for side in (-1,1):
            u,v=sorted((side*9,side*7.5))
            self.moulding(u,v,((-toe+1,h-2),(-w,d+1),(-w,h-2)),'silver')
        for v in (-12,12):
            rod(self.s,self.pt(w,v,top-16),self.pt(20,v,top-16),1.1,'nt_rim',5)

    def turn(self,deck,water):
        # A short, transverse tile at the end of the existing dark vertical
        # centre line. There is no opaque false wall over the rest of the tiles.
        z=water-10
        self.moulding(-11.5,11.5,((0,z-1.8),(1.36,z-1.8),(1.36,z+1.8),(0,z+1.8)),
                      'nt_stripe')
        # A shallow finger ledge at deck level, with two inset end fixtures.
        self.moulding(-19,19,((0,deck-6.8),(1.9,deck-6.8),(2.6,deck-5.9),
                              (2.6,deck-4.7),(0,deck-4.7)),'silver')
        for side in (-1,1):
            a,b=sorted((side*14,side*17))
            self.moulding(a,b,((0,deck-10),(1.95,deck-6.8),(0,deck-6.8)),'nt_rim')


def _ladder(s,count,x,y,k,floor,deck):
    # In the reference engine a one-sided ladder is its own hidden
    # inline model. The climbing normal faces the basin, team 0 admits
    # survivors. Stop at the coping so walking past on deck stays free.
    Y,V=sorted((y+2*k,y+5*k))
    s.control('func_simpleladder',(x-12,Y,floor,x+12,V,deck),
        'xd_swim_ladder'+str(count),HIDE,[],team=0,
        **{'normal.x':0.,'normal.y':float(k),'normal.z':0.})
    s.boxes[-1].nav_skip=True
    if not hasattr(s,'swim_ladders'):s.swim_ladders=[]
    s.swim_ladders.append((x,y,k,floor,deck))


def _ladders(s,regions):
    count=0
    for p in s.props:
        if p.get('_group')!='swim' or not p['model'].endswith('/pool_ladder001.mdl'):continue
        x,y,z=p['origin']
        for main,(l,b,r,t,deck,_,_,_) in regions:
            if not l<x<r or min(abs(y-b),abs(y-t))>10:continue
            k=1 if abs(y-b)<abs(y-t) else -1
            # Model local +X holds the submerged rungs, -X the dry clamps.
            # Keep a full standing width behind the handrail, outside the
            # gallery stair cheek, locker benches and portable pool stairs.
            a=(l+r)//2+(540 if main else -270)*k
            edge=b if k==1 else t
            wet=edge+(0 if main else k)
            z=deck+2
            p['origin']=[a,wet,z]
            p['yaw']=90 if k==1 else 270
            floor= -63 if main else -40
            _ladder(s,count,a,wet,k,floor,deck)
            for u in (-10,10):
                # Bearing shoe on the trench cover, and the small rubber
                # end-stop where the lower return actually meets the wall.
                h=wet-12*k
                pad=s.box(a+u-3,h-3,deck+1,a+u+3,h+3,z,'wr_zinc',sides={4:HIDE})
                pad.full=pad.visual_only=True
                pad.scale_lip=False
                rod(s,(a+u,wet,z-44),(a+u,wet+2.25*k,z-44),1.9,'iron',8)
            count+=1
            break
    return count


def _practice_ceiling(s,q):
    """Low tiled return, suspended acoustic rafts and two pennant strings."""
    l,b,r,t,*_=q
    cx,cy=(l+r)//2,(b+t)//2
    # Each opening between the rafts leaves a view of the real roof.
    # The three existing lighting tracks run clear on the centre lines.
    def fixture(x,y,z,X,Y,Z,key,underside=None):
        piece=s.box(x,y,z,X,Y,Z,key,sides={4:underside} if underside else {})
        piece.full=piece.visual_only=True
    for a,sign in ((cx-390,1),(cx,-1),(cx,1),(cx+390,-1)):
        x=a+sign*96
        for u in (x-53,x+53):
            fixture(u-2,cy-599,509,u+2,cy+599,516,'iron')
            for v in (cy-541,cy,cy+541):
                rod(s,(u,v,516),(u,v,538),1.65,'wr_zinc',5)
        for i in range(24):
            if a==cx and sign==1 and i in (8,9):continue
            y=cy-600+50*i
            fixture(x-68,y,504,x+68,y+48,509,'wr_zinc','ceiling' if i%7 else 'nt_rim')
    # Hung from the acoustic frame, with a shallow catenary down to the
    # centre line. No posts to block players circling the training pool.
    for tag,x in enumerate((cx-294,cx+294)):
        for y in (b-42,t+42):
            rod(s,(x,y,171),(x,y,504),.84,'iron',4)
            rod(s,(x,y,166),(x,y,179),2.1,'silver',5)
        def point(f):return (x,b-42+(t-b+84)*f,171-21*sin(tau*.5*f))
        for i in range(26):
            f=i/26
            rod(s,point(f),point(f+1/26),.85,'iron',4)
            if (tag,i) in ((1,6),(0,18),(0,19)):continue
            _,y,z=point(f+.5/26)
            pts=[point(f+.16/26),point(f+.83/26),
                 (x+4*sin(i*1.3),y+4*cos(i*2),z-27-4*sin(i))]
            key=('nt_rust','nt_flag','nt_pad','nt_rim')[(i+2*tag)%4]
            s.facet(pts,key)
            s.facet(pts[::-1],key)


def _landing_lights(s):
    """Low, warm bulkheads at the two uphill approaches inside the hall."""
    from .sector import site
    for x,y,z in (site(s,2,2459,-4872,57),site(s,2,1742,-4202,223)):
        # Keep the lamps flush to the south wall, outside the handrail line.
        def half(r,dy):
            v=y+dy
            return [(x+dx+r*cos(a),v,z+r*sin(a)) for dx,start in ((7,-3),(-7,3))
                    for a in [tau*j/12 for j in range(start,start+7)]]
        shell=[(6.3,.04),(6.3,1.5),(5.5,2.5),(4.4,2.5),(4.4,3.1),(3.5,4.3)]
        prev=None
        for j,(radius,offset) in enumerate(shell):
            ring=half(radius,offset)
            if prev:
                for i in range(len(prev)):
                    s.facet((prev[i-1],prev[i],ring[i],ring[i-1]),
                            ('iron','wr_zinc','rb_gasket','silver','nt_rim')[j-1])
            prev=ring
        s.facet(ring,'tube')
        for u in (-7,0,7):
            rod(s,(x+u,y+2.6,z-5.3),(x+u,y+5,z-3.5),.46,'iron',5)
            rod(s,(x+u,y+5,z-3.5),(x+u,y+5,z+3.5),.46,'iron',5)
            rod(s,(x+u,y+5,z+3.5),(x+u,y+2.6,z+5.3),.46,'iron',5)
        rod(s,(x-12,y+4.94,z),(x+12,y+4.94,z),.48,'iron',5)
        s.pools.extend([(x-6,y+25,z-2,(152,129,87),164),
                        (x-37,y+66,z-8,(60,52,36),213)])


def install(s):
    if s.chapter==15:
        from . import pool_service
        pool_service.outdoor(s)
        return
    if 'swim' not in s.ch.active or hasattr(s,'swim_depth'):return
    dx,dy=s.campus_origin
    regions=[]
    for q in (basins.MAIN,basins.CLASS):
        l,b,r,t,*heights=q
        regions.append((q==basins.MAIN,(l-dx,b-dy,r-dx,t-dy,*heights)))
    old=s.group,s.tier
    s.group,s.tier='swim',0
    report=dict(blocks=0,low=0,turns=0,ladders=0)
    try:
        cases={}
        skin=[]
        for o in s.boxes:
            if o.group!='swim' or o.owner:continue
            l,b,z,r,t,h=o.b
            if o.structural and 'xdu/nt_pad' in o.mats and t-b==42 and h-z==5:
                cases[((l+r)//2,(b+t)//2)]=o
            if getattr(o,'visual_only',False):
                if 'xdu/nt_pad' in o.mats and (r-l,t-b,h-z)==(6,32,6):
                    skin.append(o)
                if any(k.startswith('xdu/nt_num') for k in o.mats):
                    # Close the four exposed edges of the 1 HU enamel plaque.
                    for k in (0,1,4,5):o.mats[k]=mat('nt_rim')
        replaced=set()
        for main,(l,b,r,t,deck,_,water,n) in regions:
            for (x,y),cap in cases.items():
                if not b<y<t or min(abs(x-l),abs(x-r))>36:continue
                top=cap.b[5]
                full=top-deck>12
                side=1 if x<l else -1
                f=End(s,x,y,side)
                cap.mats=[HIDE]*6
                f.deck(top,full,22 if main else 21)
                if full:
                    f.pedestal(deck,top,13 if main else 17)
                    for o in skin:
                        if o.b[2]==top and o.b[0]==x-side*14-3 and o.b[1]==y-16:
                            replaced.add(id(o))
                report['blocks' if full else 'low']+=1
            for i in range(n):
                y=round(b+(t-b)*(i+.5)/n)
                for x,side in ((l,1),(r,-1)):
                    # The practice pool has a 1 HU lining over its soffit.
                    f=End(s,x+(0 if main else side),y,side)
                    f.turn(deck,water)
                    report['turns']+=1
        s.boxes[:]=[o for o in s.boxes if id(o) not in replaced]
        report['ladders']=_ladders(s,regions)
        _practice_ceiling(s,regions[1][1])
        _landing_lights(s)
        from . import swim_lockers
        swim_lockers.install(s)
        from . import pool_service
        pool_service.indoor(s)
        s.swim_depth=report
    finally:
        s.group,s.tier=old
