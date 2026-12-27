"""An attackable lock on the inside jamb of the Dingxiang north gate."""
from math import cos,sin,pi
from source import HIDE,output
from .handgoods import block
from .uv import frame

AT=(5006,2650,63)
STAND=(5006,2576,6)


def _steel(q):
    # Inline brushes have flat ambient lighting. Grade the nickel by its
    # local normal under the courtyard lamp, including the recessed sides
    # of the bow. All of these are ordinary, non-emissive materials.
    x,y,z=frame(q)[0]
    light=.13*x-.72*y+.68*z
    if light>.76:return 'lock_nickel'
    if light>.14:return 'silver'
    return 'lock_steel' if light>-.42 else 'iron'


def _turned(x,z,profile,count=12,upright=False):
    """Turn a radial profile from the base outwards. Depth points to -Y."""
    prev=None
    for radius,depth,key in profile:
        ring=[]
        for j in range(count):
            a=j*2*pi/count
            u,v=radius*sin(a),radius*cos(a)
            ring.append((x+u,v,z+depth) if upright else (x+u,-depth,z+v))
        if prev:
            for j in range(count):
                q=prev[j-1],prev[j],ring[j],ring[j-1]
                yield q,key or _steel(q)
        prev=ring
    yield ring,'rb_gasket' if upright else 'rb_rim'


def faces():
    # Local -Y looks into the courtyard. A brass body with clipped corners,
    # a real bow, layered steel bottom, screws and a recessed keyway.
    for y,shrink in ((-3.5,.75),(-2.75,0),(2.75,0),(3.5,.75)):
        a,b=-9+shrink,9-shrink
        l,h=-13+shrink,2-shrink
        loop=[(a,y,l+1),(a,y,h-1),(a+1,y,h),(b-1,y,h),
              (b,y,h-1),(b,y,l+1),(b-1,y,l),(a+1,y,l)]
        if y==-3.5:yield loop,'lock_face'
        else:
            for j in range(8):
                # This ring advances towards +Y, opposite to the lock core.
                # Emit clockwise from OUTSIDE each bevel (Source convention).
                q=prev[j],prev[j-1],loop[j-1],loop[j]
                nx,ny,nz=frame(q)[0]
                light=.13*nx-.72*ny+.68*nz
                yield q,('lock_worn' if light>.68 else
                         'lock_brass' if light>.16 else 'lock_tarnish')
        prev=loop
    yield list(reversed(prev)),'lock_tarnish'
    yield from block(-8.45,-3.8,-12,8.45,3.8,-10.6,'iron',
                     {2:'lock_steel',5:'silver'})
    yield from block(-7.4,-3.65,-.4,7.4,3.65,.3,'lock_tarnish',{5:'lock_worn'})
    for u in (-5.8,5.8):
        # A dark rubber throat sits inside each pressed collar.
        yield from _turned(u,0,[(2,1.93,None),(2,2.38,'lock_tarnish'),
                               (1.76,2.64,'lock_worn'),(1.45,2.64,'lock_brass')],
                           count=8,upright=True)
    # Sweep a continuous circular cross-section around a U in XZ.
    path=[(-5.8,1.7,pi),*((5.8*cos(t*pi/10),6+5.8*sin(t*pi/10),t*pi/10)
             for t in range(10,-1,-1)),(5.8,1.7,0)]
    prev=None
    for x,z,t in path:
        ring=[(x+1.36*cos(u*pi/4)*cos(t),1.36*sin(u*pi/4),z+1.36*cos(u*pi/4)*sin(t)) for u in range(8)]
        if prev is not None:
            for j in range(8):
                q=prev[j-1],prev[j],ring[j],ring[j-1]
                yield q,_steel(q)
        prev=ring
    # The recessed core sits behind a rolled steel lip. All exposed steps,
    # including those on the smaller screw heads, survive BSP area culling.
    yield from _turned(0,-5.4,[(3.88,3.47,None),(3.88,3.91,'rb_gasket'),
                              (3.52,4.13,'lock_steel'),(3.38,4.49,None),
                              (3.08,4.80,None),(2.60,4.80,'lock_nickel'),
                              (2.45,4.36,'iron')])
    yield from block(-.55,-4.49,-7.44,.48,-4.31,-5.18,'rb_gasket')
    yield from block(-1.17,-4.53,-5.56,1.18,-4.31,-3.81,'rb_gasket')
    for x in (-6.55,6.55):
        yield from _turned(x,-8.25,[(.95,3.47,None),(.95,3.91,'lock_tarnish'),
                                    (.76,4.14,None)],count=8)
        yield from block(x-.57,-4.27,-8.4,x+.57,-4.14,-8.1,'rb_gasket',only=(2,))

def install(s):
    x,y,z=AT
    # Real hasp plate and keeper over the join, never blocking the central lane.
    s.box(x-25,y+7,z+3,x+9,y+10,z+13,'iron',structural=False).visual_only=True
    s.box(x-3,y-3,z+5,x+3,y+8,z+9,'wr_zinc').visual_only=True
    for u in (-21,-14,6):
        s.box(x+u-1,y+6,z+7,x+u+1,y+7,z+9,'silver').visual_only=True
    s.ent('filter_activator_team',x,y,z+38,targetname='xd_lock_team',filterteam=2,Negated=0)
    s.control('func_breakable',(x-10,y-5,z-14,x+10,y+5,z+14),'xd_lock',HIDE,[
        output('OnBreak','xd_story','RunScriptCode','BreakLock()','0',1),
        output('OnBreak','xd_gates_open','Trigger','',0,1)],
        material=2,health=46,damagefilter='xd_lock_team',spawnflags=0,explodemagnitude=0,
        minhealthdmg=0,disableshadows=1,_detail='handgoods')
    s.boxes[-1].nav_skip=True
    s.pools.append((x+8,y-43,z+43,(149,111,63),136))

def paints():
    from materials import canvas,age
    from random import Random
    rng=Random(503)
    img,d=canvas('#b18c47',128,128)
    for _ in range(204):
        x,y=rng.randrange(128),rng.randrange(128)
        d.line((x,y,x+rng.randrange(2,17),y),rng.choice(('#89703e','#bea263','#a78343')))
    yield 'lock_brass',age(img,.88)
    # Fine horizontal scuffing. No printed keyway, highlights or markings.
    for key,base,dark,pale in (
            ('face','#a48454','#715936','#c2a374'),
            ('worn','#c6ae81','#9d845d','#d6c9a2'),
            ('tarnish','#705638','#594326','#866748'),
            ('nickel','#c7c7b9','#a9afa6','#deded0'),
            ('steel','#606b6c','#4d585b','#7d8480')):
        size=256 if key=='face' else 128
        img,d=canvas(base,size,size)
        for _ in range(size*3):
            x,y=rng.randrange(size),rng.randrange(size)
            d.line((x,y,x+rng.randint(1,6),y),rng.choice((dark,pale)))
        yield 'lock_'+key,age(img,.58)
