"""Source geometry shared by Hammer, the fast build, analysis and the viewer."""
import itertools
from dataclasses import dataclass

SKY = 'tools/toolsskybox'
HIDE = 'tools/toolsnodraw'
MAP = 'xd_signal'
def fmt(n):
    return ('%.7f' % n).rstrip('0').rstrip('.') if isinstance(n,float) else str(n)
def vec(v):
    return ' '.join(map(fmt,v))
def mat(name):
    return name if '/' in name else 'xdu/'+name

@dataclass
class Brush:
    b: tuple
    mats: list
    mode: str
    structural: bool
    owner: dict | None = None
    group: str | None = None
    tier: int = 0

class Scene:
    def __init__(self):
        self.props,self.sites,self.route=[],[],[]
        self.boxes, self.entities, self.points = [], [], []
        self.labels, self.waypoints, self.styles, self.doors = [], [], {}, []
        self.world = dict(classname='worldspawn',skyname='sky_l4d_rural02_hdr',mapversion='80',
                          message='Xidian / Signal Lost',musicpostfix='Waterfront',timeofday='3',
                          detailmaterial='detail/detailsprites',detailvbsp='detail.vbsp',maxpropscreenwidth=-1)
    def box(self,x,y,z,X,Y,Z,m, *, sides=None, mode='tile',structural=False,owner=None):
        b=tuple(round(c) for c in [x,y,z,X,Y,Z])
        assert all(b[i]<b[i+3] for i in range(3)) and max(map(abs,b))<(80000 if getattr(self,'wide',False) else 16000), (m,b)
        mats=[mat(m)]*6
        if sides:
            for i,name in sides.items():mats[i]=mat(name)
        obj=Brush(b,mats,mode,structural,owner)
        if hasattr(self,'group'):
            obj.group=self.group
            obj.tier=getattr(self,'tier',0)
        self.boxes.append(obj)
        return obj
    def prop(self,kind,model,x,y,z,yaw):
        self.props.append(dict(kind=kind,model=model,origin=[round(x,2),round(y,2),round(z,2)],yaw=round(yaw,2),scale=1))
        if hasattr(self,'group'):self.props[-1].update(_group=self.group,_tier=getattr(self,'tier',0))
    def ent(self,kind,x,y,z,out=(),**data):
        e=dict(classname=kind,origin=vec((x,y,z)),**data)
        if out:e['_io']=out
        if hasattr(self,'group'):e.update(_group=self.group,_tier=getattr(self,'tier',0))
        self.entities.append(e)
        return e
    def control(self,kind,b,name,m,out,**data):
        o=[(b[i]+b[i+3])/2 for i in range(3)]
        e=self.ent(kind,*o,out=out,targetname=name,**data)
        self.box(*b,m,mode='fit',owner=e)
        return e
    def preview(self):
        return [(o.b,o.mats,o.mode) for o in self.boxes if SKY not in o.mats and not all(m==HIDE for m in o.mats) and 'tools/toolstrigger' not in o.mats]

def engine_property(key):
    return not key.startswith('_') or key in ('_light','_ambient','_lightHDR','_ambientHDR','_cone','_inner_cone')

def output(event,target,action,param='',delay=0,times=-1):
    return event, '\x1b'.join(map(str,(target,action,param,delay,times)))
def quote(s):return '"'+fmt(s).replace('"',"'")+'"'
def pair(a,b):return quote(a)+' '+quote(b)
def normal(index):
    n=[0,0,0]
    n[index//2]=1 if index%2 else -1
    return tuple(n)

# Face order -X, +X, -Y, +Y, -Z, +Z. Clockwise when viewed from outside.
UV=[(-2,-3),(2,-3),(1,-3),(-1,-3),(1,2),(1,-2)]
def shade_lip(o):
    if hasattr(o,"scale_lip"):return o.scale_lip
    # Long, thin, elevated non-load-bearing reveals. Keep all floor edges,
    # stairs and structural decks physical.
    l,b,z,r,t,h=o.b
    return (not o.structural and not o.owner and z>=179 and h-z<=20 and
            max(r-l,t-b)>350 and min(r-l,t-b)<87 and len(set(o.mats))==1
            and o.mats[0] in ('xdu/stone','xdu/silver','xdu/iron','xdu/plaster'))

# Only non-blocking decoration uses the shared nearby model pool.
DETAIL_KINDS=set('grass bush litter keyboard mouse books plate clipboard mug can mealbox bottle flask'.split())

def prop_stream(p):
    if p['model'].lower().endswith(('/backpack.mdl','/trashcankitchen01.mdl')):
        return 'prop_dynamic_override'
    return 'near' if p['kind'] in DETAIL_KINDS else 'prop_static'

def prepare_models(s):
    for p in s.props:
        if prop_stream(p)=='prop_dynamic_override':
            s.ent('prop_dynamic_override',*p['origin'],model=p['model'],angles=vec((0,p['yaw'],0)),solid=0,
                  disableshadows=1,disablereceiveshadows=1,fademindist=980,fademaxdist=1500)
    import nearby
    nearby.prepare(s)
    count=sum(prop_stream(p)=='prop_static' for p in s.props)
    assert count<=4096,('L4D2 static prop overflow',count)

def decoration(o):
    """Thin wall art and flush luminaires are visible surfaces without player collision."""
    if o.owner or o.structural or hasattr(o,"tread_direction"):return False
    if hasattr(o,"scale_visual"):return o.scale_visual
    if getattr(o,'visual_only',False):return True
    # Trim above reachable heads and slim blind/door casings never support a floor.
    whd=tuple(o.b[j+3]-o.b[j] for j in range(3))
    # Room lintel faces and roof equipment are scenery. Flight treads above
    # were explicitly classified before any trim tests.
    if whd in ((80,14,61),(100,14,61)) and o.b[2]==123:return True
    if o.b[2]>=450 and (whd in ((196,96,58),(94,102,40)) or
            whd[0] in (200,202) and whd[1] in (144,146) and whd[2]==55):return True
    if whd in ((4,6,139),(10,216,94),(150,14,61),(398,128,12),(208,20,52),
               (20,182,54),(18,246,14),(34,234,12),(34,286,12)) and o.b[2]>=40:return True
    if whd in ((252,83,13),(286,57,10),(82,83,42),(104,14,55),(102,40,35),(14,20,1)) and o.b[2]>123 and HIDE not in o.mats:return True
    if shade_lip(o):return True
    l,b,z,r,t,h=o.b
    # The heads of metal windows and recessed door lights lie entirely
    # above the walkable clearance. Never drop the sill or the slab above it.
    # Posters, inset cabinet backs, ribs and pieces of paper are decorative.
    dims=tuple(sorted(whd))
    if (whd[2]<=2 and z>0 and HIDE in o.mats) or (
        min(whd[:2])<=12 and HIDE not in o.mats and
        (dims in ((4,6,139),(4,60,103),(10,12,128),(10,57,106),(4,42,68),
          (6,80,174),(11,20,1638),(6,60,103),(6,78,115),(4,70,80)) or 
         (whd[2]>38 and o.mats[0] in ('xdu/silver','xdu/strip','xdu/gold') and z>60))):
        return True
    rel=(z+2)%208
    if (rel>=112 and rel+h-z<=208 and min(r-l,t-b)<=32 and
        o.mats[0] in ('xdu/iron','xdu/silver','xdu/signal') and HIDE not in o.mats):
        return True
    if z>=1450 and HIDE not in o.mats and SKY not in o.mats and min(r-l,t-b,h-z)<54:
        return True
    # Non-load-bearing trim: ladder rungs, sills, fascia and equipment details.
    if HIDE not in o.mats:
        a,c,d=sorted((r-l,t-b,h-z))
        if (a<=8 and c<=21 and (z>=8 or d<120)) or (h-z<=7 and z>=14 and not o.structural):
            return True
        if a<=9 and z>=54 and h-z<155:return True
    return any(m.startswith(('xdu/tube','xdu/room_','xdu/side_','xdu/name_',
        'xdu/innerpane','xdu/annex_','xdu/scare_','xdu/level','xdu/clock')) for m in o.mats)

def sheet_axis(o):
    """Only lower small trim to two faces. A solid wall and both door
    reveals must occupy exactly the same space as their collision prism."""
    if o.structural or o.owner or not decoration(o) or shade_lip(o) or getattr(o,'full',False):return
    if hasattr(o,'tread_direction') or len(set(o.mats))!=1 or o.mats[0] in (HIDE,SKY):return
    v=[o.b[i+3]-o.b[i] for i in range(3)]
    if v[2]>=42 and max(v[:2])>=26:return
    if v[2]>=56 and min(v[:2])>=8:return
    if (min(v)<=20 and max(v)>=30 and sorted(v)[1]>=11 or
        min(v)<=8 and sorted(v)[1]<=10 and max(v)>=18 and o.mats[0] in ('xdu/iron','xdu/silver')):
        return v.index(min(v))

def quad_slices(o,step=16):
    """Thin conservative slices for the rectilinear nav rasterizer only."""
    b=o.b
    if not hasattr(o,'quad'):
        yield b
        return
    import math
    swap=b[3]-b[0]<b[4]-b[1]
    points=[(v,u) if swap else (u,v) for u,v in o.quad]
    l=min(p[0] for p in points)
    r=max(p[0] for p in points)
    x=l
    while x<r-.00001:
        X=min(r,x+step)
        vals=[v for u,v in points if x<=u<=X]
        for (u,v),(U,V) in zip(points,points[1:]+points[:1]):
            for mid in (x,X):
                if min(u,U)<mid<max(u,U):vals.append(v+(V-v)*(mid-u)/(U-u))
        y,Y=math.floor(min(vals)),math.ceil(max(vals))
        a,A=math.floor(x),math.ceil(X)
        yield (y,a,b[2],Y,A,b[5]) if swap else (a,y,b[2],A,Y,b[5])
        x=X

def collision_brush(o):
    if o.owner and o.owner.get('classname')=='func_movelinear' and int(o.owner.get('spawnflags',0))&8:return False
    if o.owner and o.owner.get('classname') in ('func_water_analog','func_simpleladder'):return False
    if o.owner and o.owner.get('classname')=='func_brush' and str(o.owner.get('Solidity'))=='1':return False
    return not decoration(o) and 'tools/toolstrigger' not in o.mats and (o.owner or {}).get('targetname')!='xd_seal'

def collisions(s):
    return [b for o in s.boxes if collision_brush(o) for b in quad_slices(o)]+getattr(s,'car_hulls',[])

def brush_face(o,i):
    if not hasattr(o,'quad'):return face(o.b,i)
    a=o.quad
    z,h=o.b[2],o.b[5]
    if i==4:return [(*p,z) for p in a]
    if i==5:return [(*p,h) for p in reversed(a)]
    v=(3,1,0,2)[i]
    p,q=a[v],a[(v+1)%4]
    return [(*p,z),(*p,h),(*q,h),(*q,z)]

def face(b,i):
    a=i//2
    u,v=UV[i]
    p=list(b[:3])
    p[a]=b[a+3*(i%2)]
    U,V=abs(u)-1,abs(v)-1
    p[U]=b[U+3*(u<0)]
    p[V]=b[V+3*(v<0)]
    verts=[tuple(p)]
    for t in [U,V,U]:
        p[t]=b[t]+b[t+3]-p[t]
        verts.append(tuple(p))
    return verts

def riser_side(o):
    # The conference centre rises north (+Y). Its risers are on the
    # south edge. Plain tower stairs run along X in either direction.
    if 'xdu/arena_riser' in o.mats:
        return o.mats.index('xdu/arena_riser')
    return int(o.tread_direction<0)


def step_mode(o,i,mode):
    """The riser orientation also determines the front of the tread."""
    if i<4 and o.mats[i]=='xdu/scare_access_wing':
        return 'wing_mesh'
    if i==5 and o.mats[i]=='xdu/arena_tread':
        if 'xdu/arena_riser' in o.mats:
            return 'tread'+str(o.mats.index('xdu/arena_riser'))
        # Treads with no striped riser have their own trim or a low sill.
        return 'tread'+str(0 if o.b[4]-o.b[1]>o.b[3]-o.b[0] else 2)
    if i<4 and o.mats[i]=='xdu/arena_riser':
        return 'riser12' if o.group=='hall' else 'riser16'
    return mode


def axes(b,i,dim,mode,light=False):
    uv=UV[i]
    if mode=='wing_mesh' and not light:
        # Fixed pitch through the whole bolted gate. Its final wing is
        # sometimes only 25 HU wide. Both facing surfaces share one weave.
        yield (0,1,0) if i<2 else (1,0,0),0,96/dim[0]
        yield (0,0,-1),0,96/dim[1]
        return
    riser=mode in ('riser12','riser16')
    if not light and (riser or mode in ('tread0','tread1','tread2','tread3')):
        # Each solid extends down to the floor. Anchor to the exposed
        # course at the top, so high steps don't become solid yellow.
        if not riser:
            uv=((1,-2),(-1,2),(2,1),(-2,-1))[int(mode[-1])]
        for k,(value,length) in enumerate(zip(uv,dim)):
            a=abs(value)-1
            span=b[a+3]-b[a]
            if a==2:span=min(int(mode[-2:]),span)
            if k==1 and not riser and span>240:span/=round(span/154)
            sign=1 if value>0 else -1
            axis=[0,0,0]
            axis[a]=sign
            # A one-third phase shift changes the wear without detaching
            # the stone joints from one step to the next.
            shift=(round(b[5]/16)%3)/3 if (riser==(k==0)) else 0
            yield axis,((-sign*b[a+3*(sign<0)]/span+shift)%1)*length,span/length
        return
    if mode=='channel' and i==5 and not light:
        # The first texture axis follows the gutter. Fit one whole
        # number of grate modules to the run, across the full width.
        if b[4]-b[1]>b[3]-b[0]:uv=(2,1)
        for k,(value,length) in enumerate(zip(uv,dim)):
            a=abs(value)-1
            span=b[a+3]-b[a]
            pitch=span/max(1,round(span/48)) if not k else span
            sign=1 if value>0 else -1
            axis=[0,0,0]
            axis[a]=sign
            yield axis,(-sign*b[a+3*(sign<0)]*length/pitch)%length,pitch/length
        return
    if mode=='bench':
        if i==5 and b[4]-b[1]>b[3]-b[0] and not light:
            uv=(2,1)
        mode='fit' if i!=4 else 'tile'
    for value,length in zip(uv,dim):
        a=abs(value)-1
        sign=1 if value>0 else -1
        axis=[0,0,0]
        axis[a]=sign
        span=b[a+3]-b[a]
        if light:
            yield axis,0,max(32,2**max(0,int(span//30).bit_length()))
        elif mode=='atlas' and i==5:
            width=(24000,28296)[a]
            yield axis,(12000,12600)[a]*length/width,width/length
        elif mode=='fit':
            yield axis,(-sign*b[a+3*(sign<0)]*length/span)%length,span/length
        else:
            yield axis,0,256/length

def write_vmf(path,scene,dims):
    ids=itertools.count(2)
    with path.open('w',encoding='utf8',newline='\n') as f:
        def w(s):f.write(s+'\n')
        def properties(d):
            for k,v in d.items():
                if engine_property(k):w(pair(k,v))
            if '_io' in d:
                w('connections\n{')
                for k,v in d['_io']:w(pair(k,v))
                w('}')
        def solid(obj):
            w('solid\n{')
            w(pair('id',next(ids)))
            for i,m in enumerate(obj.mats):
                w('side\n{')
                w(pair('id',next(ids)))
                w(pair('plane',' '.join('('+vec(p)+')' for p in brush_face(obj,i)[:3])))
                w(pair('material',m))
                for k,(ax,off,scale) in zip(('uaxis','vaxis'),axes(getattr(obj,'fitted_bounds',obj.b),i,dims.get(m,(256,256)),step_mode(obj,i,obj.mode))):
                    w(pair(k,'['+vec(ax+[off])+'] '+fmt(scale)))
                w('"rotation" "0"\n"lightmapscale" "32"\n"smoothing_groups" "0"\n}')
            w('}')
        w('versioninfo\n{\n"editorversion" "400"\n"editorbuild" "9150"\n"mapversion" "31"\n"formatversion" "100"\n"prefab" "0"\n}')
        w('visgroups\n{\n}\nviewsettings\n{\n"bSnapToGrid" "1"\n"bShowGrid" "1"\n"nGridSpacing" "8"\n"bShow3DGrid" "0"\n}')
        w('world\n{\n"id" "1"')
        properties(scene.world)
        for o in scene.boxes:
            if o.structural:solid(o)
        w('}')
        details=[o for o in scene.boxes if not o.owner and not o.structural]
        for j in range(0,len(details),32):
            w('entity\n{\n'+pair('id',next(ids))+'\n"classname" "func_detail"')
            for o in details[j:j+32]:solid(o)
            w('}')
        owners={id(o.owner):o for o in scene.boxes if o.owner}
        for e in scene.entities:
            w('entity\n{\n'+pair('id',next(ids)))
            properties(e)
            if id(e) in owners:solid(owners[id(e)])
            w('}')
        for prop in scene.props:
            if prop_stream(prop)!='prop_static':continue
            w('entity\n{')
            w(pair('id',next(ids)))
            properties(dict(classname=prop_stream(prop),model=prop['model'],origin=vec(prop['origin']),
                            angles=vec((0,prop['yaw'],0)),rendercolor=vec(prop.get('tint',(255,255,255))),solid=0,fadescale=1))
            w('}')
        w('cameras\n{\n"activecamera" "0"')
        import math
        for label,x,y,yaw,*height in scene.points[:16]:
            yaw=math.radians(yaw)
            z=64+(height[0] if height else 0)
            w('camera\n{\n'+pair('position','['+vec([x,y,z])+']'))
            w(pair('look','['+vec([x+256*math.cos(yaw),y+256*math.sin(yaw),z+10])+']')+'\n}')
        w('}\ncordons\n{\n"active" "0"\n}')


