"""Student districts. Positions are campus grid units, never scaled legacy coords."""
from .world import xy

CENTRES={
    'ht':(367.5,851), 'zy':(772.5,958), 'dx':(317.5,274),
    'zc':(486,900), 'dc':(574,902.5), 'hospital':(929.5,959.5),
    'hc':(294.5,957.5), 'zcant':(654.5,870.5), 'dxc':(246.5,356)
}


def build(s):
    for key,p in CENTRES.items():
        s.core(key,*p)
    from . import living_halls,living_market,living_clinic,living_food,living_interiors
    living_halls.build(s)
    living_market.build(s)
    living_clinic.build(s)
    living_food.build(s)
    living_interiors.install(s)
    s.tier=0


def visual(s,*args,**kw):
    o=s.box(*args,**kw)
    o.visual_only=True
    return o


class Front:
    """Exterior face in HU. u goes to viewer's right, v goes into the wall."""
    def __init__(self,s,x,y,side=2):
        self.s,self.x,self.y,self.f=s,x,y,side
        self.ux,self.uy=((0,-1),(0,1),(1,0),(-1,0))[side]
        self.yaw=(0,180,90,-90)[side]

    def pt(self,u,v):
        return self.x+u*self.ux-v*self.uy,self.y+u*self.uy+v*self.ux

    def bounds(self,u,v,z,U,V,Z):
        assert u<U and v<V and z<Z,(u,v,z,U,V,Z)
        x,y=self.pt(u,v)
        X,Y=self.pt(U,V)
        return min(x,X),min(y,Y),z,max(x,X),max(y,Y),Z

    def box(self,u,v,z,U,V,Z,m,face=None,*,decor=False,side=None,top=None):
        sides={}
        if face:sides[self.f if side is None else side]=face
        if top:sides[5]=top
        o=self.s.box(*self.bounds(u,v,z,U,V,Z),m,sides=sides,mode='fit' if face else 'tile',structural=not decor)
        if decor:o.visual_only=True
        return o

    def skin(self,u,v,z,U,Z,m,reverse=False):
        if reverse:return self.s.skin(*self.bounds(u,v-1,z,U,v,Z),m,(self.f^1,),'fit')
        return self.s.skin(*self.bounds(u,v,z,U,v+1,Z),m,(self.f,),'fit')

    def pavement(self,u,v,U,V,m='lv_paving',z=5):
        return self.s.pave(*self.bounds(u,v,0,U,V,z),m)

    def glow(self,u,v,z,reach=250,tint=(198,190,153)):
        self.s.pools.append((*self.pt(u,v),z,tint,reach))

    def entrance(self,name,u=0,v=-160):
        self.s.entrance(name,*self.s.uv(*self.pt(u,v)),self.yaw)

    def prop(self,u,v,z,kind,index=0,turn=0):
        from interior_models import MODELS
        self.s.prop(kind,MODELS[kind][index],*self.pt(u,v),z,(self.yaw+turn)%360)

    def post(self,u,v,z,h,d=24,m='lv_clay',foot='stone'):
        r=d//2
        self.box(u-r,v-r,z,u+r,v+r,h,m)
        self.box(u-r-3,v-r-3,z,u+r+3,v+r+3,z+26,foot,decor=True)

    def light(self,u,v,h,on=True,*,boxed=False):
        frame=self.box(u-30,v-9,h-4,u+30,v+9,h,'iron',decor=True)
        lens=self.box(u-27,v-6,h-6,u+27,v+6,h-4,'tube' if on else 'silver',decor=True)
        if boxed:
            frame.full=lens.full=True
            frame.mats[5]=lens.mats[5]='tools/toolsnodraw'
        if on:self.glow(u,v,h-23)

    def bench(self,u,v,z=6):
        self.box(u-60,v-11,z+13,u+60,v+11,z+18,'wood')
        self.box(u-60,v+7,z+18,u+60,v+11,z+34,'wood')
        for j in (-42,42):
            self.box(u+j-4,v-9,z,u+j+4,v+9,z+13,'iron')

    def kiosk(self,u,v,z=6,half=69):
        """Small duty counter with monitor and recessed kickboard."""
        self.box(u-half+2,v+2,z,u+half-2,v+34,z+38,'birch')
        self.box(u-half,v,z+38,u+half,v+36,z+41,'stone')
        self.skin(u-half+14,v+1,z+13,u+1,z+32,'lv_duty')
        self.prop(u+32,v+15,z+41,'monitor',turn=3)
        self.prop(u+33,v+29,z+41,'keyboard',turn=-3)
        self.prop(u-half+20,v+12,z+41,'books',1)
        self.prop(u+9,v+16,z+41,'mug')
        self.prop(u+32,v+57,z,'chair',1,168)


def roof_box(s,x,y,h,w=208,d=158,high=91):
    l,b=x-w//2,y-d//2
    r,t=l+w,b+d
    visual(s,l,b,h,r,t,h+high,'lv_clay',sides={1:'lv_vent',2:'lv_vent'},mode='fit')
    visual(s,l-6,b-6,h+high,r+6,t+6,h+high+9,'stone')
    for i in (-1,1):
        visual(s,x+i*37-12,y-16,h+high+9,x+i*37+12,y+16,h+high+43,'iron')
        visual(s,x+i*37-16,y-20,h+high+43,x+i*37+16,y+20,h+high+48,'silver')
