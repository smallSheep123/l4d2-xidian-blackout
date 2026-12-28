"""Fluted stone treads with folded stair noses and rails in the aquatic hall."""
from math import sin, cos, pi, sqrt
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from source import UV
from .fixtures import rod


def finishes():
    # One 132 x 16 HU riser and a full 132 x 24 tread. Three stone tiles,
    # repeated with a stagger so the foot marks and chips change per step.
    rng=np.random.default_rng(36821)
    def stone(height,tread):
        y,x=np.mgrid[:height,:512]
        raw=rng.standard_normal(y.shape)
        def wear(ry,rx):
            a=gaussian_filter(raw,(ry,rx),mode='wrap')
            return a/max(.0001,a.std())
        grain=raw*6+wear(.68,1.02)*4.2+wear(7,8)*3.5+wear(14,32)*4.6
        mottled=np.clip(wear(1.55,1.9),-1.7,1.7)
        grain+=np.where(raw>2,18,np.where(raw<-1.95,-28,0))
        tile=((x*3+255)%512)/3
        value=grain+np.choose((x*3+255)//512%3,[1.,-3.,4.])
        value+=(mottled>1.43)*8-(mottled<-1.39)*10
        value+=np.select([tile<1,tile<2,tile<3,tile>169],[-40,-50,13,-14],0)
        drift=wear(11,3)
        if tread:
            value-=np.maximum(0,y-100)*.75
            # Filled anti-slip cuts sit behind a folded stainless lip.
            for row in (13,20,27):
                value+=np.select([y==row-1,y==row,y==row+1,y==row+2],
                                [12,-43,-31,5],0)*(mottled>-.9)
            value+=np.clip(wear(22,42),-1.9,1.9)*3.2
            a=np.array([117.,115.,106.])+value[...,None]
        else:
            value-=19*np.exp(-y/11)+22*np.exp((y-63)/6)
            value-=np.clip(-drift*.9,0,2)*6
            a=np.array([122.,121.,114.])+value[...,None]
            # A worn ochre paint band just below the nose.
            line=(y>=4)&(y<9)&(mottled+raw*.22>-1.15)
            a[line]=a[line]*.23+np.array([130.,104.,55.])+grain[line,None]*.88
            a[y==9]*=.8
            a[y==61]*=.6
        return np.clip(a,0,255).astype('uint8')
    return {'arena_riser':Image.fromarray(stone(64,False)),
            'arena_tread':Image.fromarray(stone(128,True).transpose(1,0,2))}


def _edge(s,b,i):
    # Shallow steel nosing. Fold onto both faces, with a dark bed below
    # the underside. It projects less than half a unit past the stone.
    u=UV[i][0]
    a=i//2
    j=abs(u)-1
    outward=1 if i%2 else -1
    ends=(b[j]+.5,b[j+3]-.5)
    if u<0:ends=ends[::-1]
    def end(w):
        row=[]
        for dist,dz in ((-1.88,.06),(-1.72,.32),(-.12,.32),(.32,-.13),(.32,-.58),(.04,-.84)):
            p=[0,0,b[5]+dz]
            p[a]=b[a+3*(i%2)]+outward*dist
            p[j]=w
            row.append(tuple(p))
        return row
    l,r=map(end,ends)
    for n,k in enumerate(('rb_gasket','wr_zinc','silver','wr_zinc','rb_gasket')):
        s.facet((l[n],r[n],r[n+1],l[n+1]),k)
    # End faces are capped in two pieces so no span crosses a concave lip.
    for row,side in ((l,1),(r,-1)):
        for pts in ((0,1,2),(2,3,4,5)):
            s.facet([row[t] for t in pts][::side],'wr_zinc')


def _join(s,a,b,mat):
    """Skin two corresponding rings with the same winding as fixtures.rod."""
    for i in range(len(a)):
        s.facet((a[i-1],b[i-1],b[i],a[i]),mat)


def _rail(s,x,d,z,side,spine=None,shift=0):
    # The four flights lie between solid cheeks. Clear the upper lamp and
    # return the rail to the wall before the next landing.
    wall=spine if spine is not None else shift+(-4202 if side==1 else -4070)
    rise=2/3 if spine is None else 1/2
    v=wall+side*5.8
    def pos(u,dy=0,dz=0):
        return x+u*d,v+dy*side,z+u*rise+dz
    def circle(r,n):
        for i in range(n):
            a=(2*i+1)*pi/n
            yield r*cos(a),r*sin(a)
    def pt(*xyz):
        return tuple(round(c,4) for c in xyz)
    def socket(u,dy,dz,r,mat):
        # Close the room-facing end of the plate. The back meets the wall.
        X,Y,Z=pos(u,dy,dz)
        rod(s,(X,wall,Z),(X,Y,Z),r,mat,8)
        s.facet([pt(X+side*a,Y,Z+b) for a,b in circle(r,8)],mat)

    rod(s,pos(11),pos(288),1.62,'wr_zinc',8)
    # Sweep one continuous section around each bend. Butt-jointed, open
    # cylinders leave the wall visible through the outside of a bend.
    ca,sa=1/sqrt(1+rise*rise),rise/sqrt(1+rise*rise)
    radius=3.5
    for u,sg in ((11,-1),(288,1)):
        X,Y,Z=pos(u)
        def section(turn,tail=0):
            ring=[]
            for a,b in circle(1.62,8):
                r=radius+a*d*side
                along=sg*r*sin(turn)
                ring.append(pt(X+d*(ca*along-sa*b),Y+side*(r*cos(turn)-radius-tail),
                               Z+sa*along+ca*b))
            return ring[::sg]
        last=section(0)
        for turn,tail in ((pi/6,0),(pi/3,0),(pi/2,0),(pi/2,1.6)):
            cur=section(turn,tail)
            _join(s,last,cur,'wr_zinc')
            last=cur
        socket(u+sg*ca*radius,-4.54,0,2.94,'iron')
    for u in (68,155,242):
        socket(u,-4.12,-6,2.74,'wr_zinc')
        # The two legs share a mitred ring, from the plate into the rail.
        X,Y,Z=pos(u,0,-6)
        base,elbow,top=[],[],[]
        for a,b in circle(1.18,6):
            base.append(pt(X-side*a,Y-side*4.3,Z+b))
            elbow.append(pt(X-side*a,Y-side*b,Z+b))
            top.append(pt(X-side*a,Y-side*b,Z+6))
        _join(s,base,elbow,'iron')
        _join(s,elbow,top,'iron')


def install(s):
    if getattr(s,'stair_noses',None) is not None:return
    old=s.group,s.tier
    try:
        count=0
        for o in s.boxes:
            if 'xdu/arena_riser' not in o.mats:continue
            # The upper room decor may be culled at a closed flight.
            # Folded lips belong to its still visible masonry.
            s.group,s.tier=o.group,0
            _edge(s,o.b,o.mats.index('xdu/arena_riser'))
            count+=1
        if 2 in s.ch.sectors:
            from .sector import site
            dx,dy=site(s,2)
            s.group,s.tier='swim',0
            for start,d,h in ((94,1,48),(1986,-1,48),(582,1,254),(1498,-1,254)):
                for side in (-1,1):_rail(s,start+dx,d,h,side,shift=dy)
        # On the enclosed teaching flights the inner face of the 20 HU
        # spine is 71 HU off centre. Return both ends to the same wall;
        # the entire tube stays inside the 16 HU player-centre clearance.
        wing={7:'b',8:'lib',10:'g'}.get(s.chapter)
        if wing:
            s.group,s.tier=wing,2
            for floor in s.upper:
                if floor.get('_group')!=wing or 'from_z' not in floor:continue
                for x,y,d,dy,w,n,run,r in floor['stairs']:
                    if (dy,w,n,run,r)==(0,164,13,24,12) and abs(d)==1:
                        _rail(s,x,d,floor['from_z']+41,d,spine=y-71*d)
        s.stair_noses=count
    finally:
        s.group,s.tier=old

