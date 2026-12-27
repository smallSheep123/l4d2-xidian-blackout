"""Local mesh primitives for low-relief hardware on a measured wall.

All fitting recipes use the drawing's true pixel coordinates, and depths
in world units. X points along the facade. A positive depth faces the
viewer (local -Y). Both previews and compiled props use these exact faces.
"""
import math
from functools import lru_cache
from source import face
from . import window_frames

PAINTS=window_frames.COLOURS+(
    (125,56,44), (58,92,77), (158,121,67), (99,72,54),     # enamel, brass, worn timber
    (165,134,97), (45,36,29), (142,117,78), (71,72,64),   # grain, split, weathered brass
    (109,129,135), (116,91,63), (65,70,70), (200,189,164),
    (94,69,55), (64,49,38), (167,165,143), (55,55,50)
)
ATLAS='hardware'


def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def cross(a,b):
    x,y,z=a;X,Y,Z=b
    return (y*Z-z*Y,z*X-x*Z,x*Y-y*X)
def unit(d):
    l=math.hypot(*d)
    return tuple(v/l for v in d)


class Panel:
    def __init__(self,w,h,size,variant=0):
        self.w,self.h,self.variant=w,h,variant
        self.W,self.H=size
        self.dx=w/self.W
        self.dy=h/self.H
        self.faces=[]

    def pt(self,x,y,d):
        return ((x-self.W/2)*self.dx,-d,(self.H/2-y)*self.dy)

    def polygon(self,pts,paint):
        assert 0<=paint<len(PAINTS)
        pts=tuple(tuple(round(x,5) for x in p) for p in pts)
        # Clockwise looking at the outside. A convex cap can be shared
        # by a fan of coplanar quads and at most one triangular end.
        for j in range(1,len(pts)-1,2):
            self.faces.append(((pts[0],*pts[j:j+3]),paint))

    def box(self,l,t,r,b,d0,d1,paint,edge=None):
        assert l<r and t<b and d0<d1,(l,t,r,b,d0,d1)
        a=(*self.pt(l,b,d1),*self.pt(r,t,d0))
        for i in range(6):
            if i==3 and d0<0:continue
            self.polygon(face(a,i),paint if (i==2 or edge is None) else edge)

    def frame(self,l,t,r,b,rim,d0,d1,paint,edge=None):
        for a,z,c,h in ((l,t,r,t+rim),(l,b-rim,r,b),(l,t+rim,l+rim,b-rim),(r-rim,t+rim,r,b-rim)):
            self.box(a,z,c,h,d0,d1,paint,edge)

    def rings(self,a,b,side,cap=None,back=True):
        # a and b are CCW in the same plane normal to the cylinder axis.
        for i in range(len(a)):
            self.polygon((a[i-1],b[i-1],b[i],a[i]),side)
        if cap is not None:
            if back:self.polygon(a,side)
            self.polygon(b[::-1],cap)

    def disc(self,x,y,r,d0,d1,paint,edge=None,n=10):
        assert d0<d1 and r>0 and n>=3
        def ring(d):
            return [self.pt(x+r*math.cos(i*math.tau/n),y-r*math.sin(i*math.tau/n),d) for i in range(n)]
        self.rings(ring(d0),ring(d1),paint if edge is None else edge,paint,d0>=0)

    def rod(self,x,y,d,X,Y,D,r,paint,n=8):
        a=self.pt(x,y,d);b=self.pt(X,Y,D)
        k=unit(sub(b,a))
        u=unit(cross(k,(0,0,1) if abs(k[2])<.92 else (0,1,0)))
        v=cross(k,u)
        def ring(p):
            return [tuple(w+r*(i*math.cos(t*math.tau/n)+j*math.sin(t*math.tau/n))
                          for w,i,j in zip(p,u,v)) for t in range(n)]
        self.rings(ring(a),ring(b),paint,paint)

    def bow(self,x,y,d,span,r,paint,n=8,bend=10):
        """Smooth half-circle of a shackle with shared cross sections, in HU."""
        cx,cy,cz=self.pt(x,y,d)
        last=None
        for j in range(bend+1):
            a=math.pi-j*math.pi/bend
            ring=[]
            for i in range(n):
                u=math.tau*i/n
                arc=span+r*math.cos(u)
                ring.append((cx+arc*math.cos(a),cy-r*math.sin(u),cz+arc*math.sin(a)))
            if last:self.rings(last,ring,paint)
            last=ring


@lru_cache(maxsize=1024)
def quads(s):
    from .fittings import RECIPES
    _,key,w,h,variant=s
    size,draw=RECIPES[key]
    panel=Panel(w,h,size,variant)
    draw(panel,key)
    return tuple(panel.faces)


@lru_cache(maxsize=1024)
def bounds(s):
    v=[p for q,c in quads(s) for p in q]
    if not v:return None
    return tuple(f(col) for f in (min,max) for col in zip(*v))


def assets(root):
    """A separate sheet for keys, grain, worn edges and enamel. Matte wood
    does not pick up a chrome reflection when a flashlight sweeps the room."""
    import numpy as np
    from srctools.vtf import VTF,VTFFlags,ImageFormats
    rng=np.random.default_rng(24378)
    dest=root/'materials'/window_frames.DIR
    dest.mkdir(exist_ok=True,parents=True)
    img=np.empty((512,1024,4),np.uint8)
    mask=np.zeros_like(img)
    mask[:,:,3]=255
    rows,cols=np.mgrid[:128,:128]
    for i,base in enumerate(PAINTS):
        u,v=i%8*128,i//8*128
        wood=i in (19,20,21,28,29)
        metal=i in (1,2,7,8,10,11,15,18,22,24,26,27,30)
        pat=rng.normal(0,4.2,(128,128))+rng.normal(0,1.2,(128,1))
        if wood:
            flow=rows+2.2*np.sin(cols/29)+2*np.cos(cols/11+rows*.132)
            pat+=4*np.cos(flow*.44)+7*np.sin(flow*1.35)+3*np.sin(flow*3.2)
            pat+=rng.normal(0,4.1,(128,1))
        if metal:
            pat+=rng.normal(0,2.35,(128,1))+2.1*np.sin(rows*.15)
            pat[8:11]+=26
            pat[11:13]-=15
            pat[:,8:10]+=13
            pat[116:120]-=12
            for _ in range(31):
                x,y=rng.integers(6,122,size=2)
                pat[y,x:x+rng.integers(1,13)]+=rng.uniform(-19,24)
        if i in (8,18,22,25,26):
            pat+=7*np.sin(cols*.164+np.cos(rows*.272))*np.cos(rows*.119)
        img[v:v+128,u:u+128,:3]=np.clip(np.array(base)+pat[:,:,None],0,255)
        img[v:v+128,u:u+128,3]=65 if metal else 46 if i not in (0,10,21,31) else 16
        mask[v:v+128,u:u+128,:3]=45 if metal else 9 if i in (16,17) else 0
    for name,data,alpha in ((ATLAS,img,True),('worn',mask,False)):
        path=dest/(name+'.vtf')
        tex=VTF(1024,512,version=(7,2),fmt=ImageFormats.DXT5 if alpha else ImageFormats.DXT1,
                flags=(VTFFlags.EIGHTBITALPHA|VTFFlags.TRILINEAR) if alpha else VTFFlags.TRILINEAR)
        tex.get().copy_from(data.tobytes())
        with path.open('wb') as out:tex.save(out)
        yield path
    shader=dest/(ATLAS+'.vmt')
    shader.write_text("""VertexLitGeneric
{
 "$basetexture" "models/xdu/glazing/hardware"
 "$envmap" "models/xdu/glazing/street"
 "$envmapmask" "models/xdu/glazing/worn"
 "$envmaptint" "[0.26 0.29 0.33]"
 "$halflambert" "1"
 "$selfillum" "1"
 "$selfillumtint" "[0.421 0.426 0.443]"
 "$nodecal" "1"
}
""","ascii")
    yield shader
