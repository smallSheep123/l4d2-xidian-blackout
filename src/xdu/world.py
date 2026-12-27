"""The uncompressed, campus-wide scene. All positions in this scene are absolute.

The geography remains unchanged by the level cuts or pressure from gameplay.
One grid cell = 48 HU, about 1.32 m in the survey. Separate building entries,
terrain, public ways and chapter closures remain queryable until export.
"""
from dataclasses import dataclass
from source import Scene,HIDE,mat

SCALE=48
def xy(u,v):return round(u*SCALE), round(v*SCALE)
def uv(x,y):return x/SCALE,y/SCALE
def ext(l,b,r,t):return (*xy(l,b),*xy(r,t))
def offset(rect,x,y):return rect[0]+x,rect[1]+y,rect[2]+x,rect[3]+y

# Old interior centres are anchors, never used to locate a new building.
CORES={
 'a':(-7176,3672,1460,970,780,'A 楼'), 'b':(-4800,3384,2000,1030,785,'B 楼'),
 'c':(-2304,3744,1670,1000,780,'C 楼'),'d':(840,3552,2470,1290,816,'D 楼'),
 'e':(4800,2952,3240,724,780,'E 楼'),'f':(4032,3984,1780,812,780,'F 楼'),
 'g':(8424,3696,1990,1084,1092,'G 楼'),'lib':(-2592,1320,2220,1534,640,'图书馆'),
 'admin':(8640,1176,1960,1140,1092,'办公楼'),'hall':(4272,-1560,2730,1260,600,'网安大楼'),
 'act':(-10128,2304,1320,1078,785,'大学生活动中心'),'xy1':(4488,6480,1960,1290,1030,'信远 Ⅰ 区'),
 'xy2':(8400,6432,1570,1420,785,'信远 Ⅱ 区'),'zc':(-480,10152,1300,2940,570,'新综合楼'),
 'dc':(1992,10152,1300,2940,560,'老综合楼'),'ht':(-3648,9096,1460,990,1092,'海棠 18'),
 'hc':(-4896,11448,947,1344,614,'海棠餐厅'),'zy':(6072,10944,1480,1010,936,'竹园公寓'),
 'zcant':(4920,8976,1820,1050,614,'竹园餐厅'),'dx':(-4368,-5472,1510,1020,936,'丁香公寓'),
 'dxc':(-5448,-3360,1820,1000,614,'丁香餐厅'),'mus':(9144,-5112,2260,960,589,'远望谷副馆'),
 'sport':(9480,-2736,1900,1460,460,'远望谷主馆'),'hospital':(10080,11256,1720,1060,630,'校医院'),
 'community':(-4392,-9120,1660,1000,535,'南社区'),'service':(-9960,-7536,1720,1060,320,'后勤维修站'),
 'swim':(9312,-6528,2420,1344,520,'终南游泳馆')
}

@dataclass(frozen=True)
class Site:
    key:str
    name:str
    rect:tuple
    h:int
    z:int=0

@dataclass(frozen=True)
class Entry:
    key:str
    name:str
    x:int
    y:int
    yaw:int

class Atlas(Scene):
    wide=True
    xy=staticmethod(xy)
    uv=staticmethod(uv)
    def __init__(self):
        super().__init__()
        self.upper=[];self.ramps=[];self.pools=[];self.banks=[]
        self.group='site';self.tier=0
        self.buildings=[];self.cores={};self.survey_blocks=[]
        self.footprints=[];self.entrances=[];self.surfaces=[]
        self.changes=[];self.open_windows=[];self.drying_decks=[]
        self.human_zones=[];self.car_hulls=[];self.alarm_props=[]
        self.old={};self.recesses=[];self.routes=[];self.terraces=[]
    def core(self,key,cx,cy):
        assert key not in self.cores,key
        ox,oy,w,d,h,name=CORES[key]
        self.group,self.tier=key,0
        x,y=xy(cx,cy)
        self.cores[key]=(x,y,w,d)
        self.buildings.append((key,x,y,w,d))
        self.old[key]=(x-ox,y-oy)
        self.footprints.append(Site(key,name,(x-w//2,y-d//2,x+w//2,y+d//2),h))
        self.labels.append((name,x,y))
        return self.cores[key]
    def adjust(self,key,fn):
        self.changes.append((key,fn))
    def site(self,title,l,b,r,t,height,*,z=0):
        f=Site(self.group,title,ext(l,b,r,t),round(height),round(z))
        self.footprints.append(f)
        return f
    def block(self,title,l,b,r,t,height,material='campus',*,z=0,roof='roof',sides=None,mode='tile'):
        a,c,u,v=self.site(title,l,b,r,t,height,z=z).rect
        obj=self.box(a,c,z,u,v,height,material,sides={5:roof,**(sides or {})},mode=mode,structural=True)
        obj.building=title
        return obj
    def shell(self,title,l,b,r,t,height,material='campus',*,z=0,roof='roof',sides=None,mode='tile'):
        a,c,u,v=ext(l,b,r,t)
        obj=self.box(a,c,z,u,v,height,material,sides={5:roof,**(sides or {})},mode=mode,structural=True)
        obj.building=title
        obj.tier=-1
        return obj
    def skin(self,l,b,z,r,t,h,m,faces=(2,),mode='tile'):
        o=self.box(l,b,z,r,t,h,HIDE,sides={idx:m for idx in faces},mode=mode)
        o.visual_only=True;o.full=True;o.scale_lip=False
        return o
    def pave(self,l,b,z,r,t,h,m,**kwargs):
        p=self.box(l,b,z,r,t,h,m,structural=True,**kwargs)
        p.pave=True
        return p
    def facet(self,poly,mat):
        self.surfaces.append((self.group,self.tier,tuple(tuple(p) for p in poly),mat))
    def entrance(self,title,u,v,yaw):
        self.entrances.append(Entry(self.group,title,*xy(u,v),yaw))
    def look(self,title,u,v,yaw,z=0):
        self.points.append((title,*xy(u,v),yaw,z))
    def imported(self,key,x,y):
        """Relocate a point authored relative to one interior."""
        a,b=self.old[key]
        return round(x+a),round(y+b)

def campus(districts=('living','teaching','south','west'),interiors=True):
    import importlib
    s=Atlas()
    for name in districts:
        s.group=name;s.tier=0
        importlib.import_module('xdu.'+name).build(s)
    if interiors:
        from .legacy import install
        install(s)
    s.group='site';s.tier=0
    return s
