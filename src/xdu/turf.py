"""Original turf cutouts and worn soil where players leave the paving.

Keep walk surfaces continuous. The damp edge is under the two existing
maintenance ruts, with sparse felted grass on the outside of each patch.
Only the two already traversed strips get these shallow details.
"""
from math import cos, sin, radians
from random import Random
import numpy as np
from PIL import Image, ImageDraw
from .road_art import field


def _earth(seed):
    rng=np.random.default_rng(seed)
    w,h=512,256
    def f(n):return field((w,h),(2*n,n),rng)
    Y,X=np.mgrid[-1:1:complex(0,h),-1:1:complex(0,w)]
    # Blend loam and flattened thatch inside the same cutout. A hard mask
    # is deliberate. Translucent faces are prone to sorting over the grass.
    coarse=f(3)
    cracks=f(11)
    grain=f(50)
    grit=rng.normal(0,1,X.shape)
    fray=.24*coarse+.16*f(8)+.085*grain+.045*grit
    clay=1.-(X/.92)**2-((Y-.14*coarse)/.83)**2+fray
    blend=np.clip(.15+.75*clay+.1*cracks+.11*grit,0.,1.)[...,None]
    straw=np.array([68.,74.,53.])
    soil=np.array([84.,66.,52.]) if seed%2 else np.array([75.,64.,54.])
    rgb=straw+(soil-straw)*blend
    shadow=.62*np.maximum(0.,-cracks-.1)+.49*coarse
    level=-10*shadow+3*cracks+6*grain+7*grit
    level+=15*np.clip((grit+.48*grain-1.8)*1.8,0,1)
    alpha=(clay>.05)&(abs(X)<.98)&(abs(Y)<.98)
    rgba=np.empty((h,w,4),dtype=np.uint8)
    rgba[:,:,:3]=np.clip(rgb+level[...,None],20.,138.)
    rgba[:,:,3]=alpha*255
    im=Image.fromarray(rgba)
    draw=ImageDraw.Draw(im)
    r=Random(seed)
    # Small broken roots, matted grass stems and exposed pebbles.
    for i in range(630):
        x,y=r.randrange(12,w-27),r.randrange(10,h-14)
        if not alpha[y,x]:continue
        v=r.randint(-14,16)
        if i%3:
            length=r.randrange(3,21)
            k=r.randrange(-6,7)
            points=((x,y),(x+length//2,y+k//2-1),(x+length,y+k))
            draw.line(points,(49+v,42+v,36+v),2)
            draw.line([(a,b-1)for a,b in points],(94+v,87+v,61+v))
        else:
            d=r.choice((2,2,2,3,5,7))
            draw.ellipse((x,y,x+d,y+1+d*.7),(49+v,43+v,40+v))
            draw.ellipse((x+1,y,x+d,y+d*.5),(89+v,84+v,76+v))
    return im


def _tuft():
    r=Random(8486)
    im=Image.new('RGBA',(256,128),(58,67,43,0))
    g=ImageDraw.Draw(im)
    for i in range(145):
        x=r.randrange(48,197)
        y=r.randrange(116,130)
        dx=round((x-122)*.33)+r.randrange(-24,39)
        dy=r.randrange(36,108)-int(abs(x-128)*.26)
        u=x+dx;v=max(1,y-dy)
        middle=((2*x+u)//3,(y+v)//2)
        tone=r.randrange(-17,18)
        color=(84,84,57) if i%5==0 else (62,75,50)
        c=tuple(v+tone for v in color)
        g.polygon([(x-3,y),middle,(u,v),(middle[0]+3,middle[1]),(x+3,y)],c)
        g.line(((x,y),(middle[0]+2,middle[1]),(u,v)),tuple(k+14 for k in c))
    return im


def _lawn():
    """A low, damp lawn for the standalone viewer. One 256 HU tile.

    The colour of a blade is correlated across its three channels. Using
    separate red, green and blue streaks is visible as the camera turns.
    The mounted game still resolves its own grass base through the VMT.
    """
    w=512
    rng=np.random.default_rng(161386)
    r=Random(2419)
    def f(n):return field((w,w),n,rng)
    dry=f(7)*.58+f(19)*.47+f(53)*.3
    gleam=f(6)*3.7+f(23)*4.9+f(64)*6+f(135)*6.9
    dust=rng.normal(0,6,(w,w))
    base=np.array([66.,77.,56.])+(gleam+dust)[:,:,None]+dry[:,:,None]*[7.,1.,-1.]
    im=Image.fromarray(base.clip(13,160).astype('uint8'))
    d=ImageDraw.Draw(im)
    wind=f(12)*1.3+f(49)*.63
    for _ in range(11400):
        x,y=r.randrange(w),r.randrange(w)
        m=wind[y,x]
        shadow=r.uniform(-26,-13)
        for j in range(3):
            a=m+r.uniform(-1.42,1.42)
            l=r.uniform(2,10)
            u=round(x+l*cos(a));v=round(y+l*sin(a))
            tone=(shadow if j==0 else r.uniform(-2,28))+gleam[y,x]
            c=(89,85,58) if dry[y,x]+r.random()>1.58 else (66,78,54)
            color=tuple(max(8,round(k+tone)) for k in c)
            for dx in ((0,w) if u<0 else (0,-w) if u>=w else (0,)):
                for dy in ((0,w) if v<0 else (0,-w) if v>=w else (0,)):
                    d.line((x+dx,y+dy,u+dx,v+dy),color,1+(j==0))
    return im.resize((256,256),Image.Resampling.LANCZOS)


def paints():
    yield 'grass',_lawn()
    for i in range(4):
        yield 'scare_worn_soil'+str(i),_earth(379+i)
    yield 'scare_worn_tuft',_tuft()


# Camera axes at the solar concentrator field and east clinic.
# (centre, length, width, yaw, image index). Spacing is intentionally uneven.
MUD={
    6:((852,-3713,107,73,-54,0),(940,-3844,181,115,-49,2),
       (1028,-4002,166,89,119,1),(1110,-4123,122,104,-53,3)),
    11:((503,6519,155,98,78,2),(531,6693,184,128,92,0),
        (521,6852,144,83,-78,3),(562,7052,207,129,77,1),
        (539,7240,165,122,-65,0)),
}
STEMS={
    6:((808,-3734),(866,-3849),(997,-3781),(1070,-3927),
       (948,-4051),(1176,-4058),(1249,-3996),(1031,-4146),(1159,-4241)),
    11:((475,6557),(484,6563),(596,6602),(607,6618),(612,6892),
        (592,6998),(489,7080),(643,7137),(632,7139),(600,7287),(476,7333)),
}


def install(s):
    if s.chapter not in MUD:return
    from .streets import patch
    old=s.group,s.tier
    s.group,s.tier='walk_verge',0
    r=Random(7349+s.chapter)
    for j,(x,y,w,h,yaw,k) in enumerate(MUD[s.chapter]):
        patch(s,(x,y),w,h,yaw,.32+.15*(j%2),'scare_worn_soil'+str(k))
    # Two non-parallel bent fans sit just under the grass at their base.
    for x,y in STEMS[s.chapter]:
        phase=r.randrange(180)
        for i in range(2):
            a=radians(phase+i*r.randrange(62,114))
            w=r.uniform(10.,18.)
            u,v=w*cos(a),w*sin(a)
            h=w*r.uniform(.58,1.07)
            tilt=h*r.uniform(.12,.32)*(-1 if i else 1)
            p,q=x+tilt*sin(a),y-tilt*cos(a)
            s.facet(((p-u,q-v,h),(p+u,q+v,h),
                     (x+u,y+v,-.38),(x-u,y-v,-.38)),'scare_worn_tuft')
    s.group,s.tier=old

