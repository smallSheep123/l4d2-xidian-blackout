"""Pressed steel cabinets, bored mounts, and moving switch plungers.

Use the native func_button as the visible moving cap and as the hit target.
The rim, hinge, conduit and brass plate remain fixed to the back box.
Local geometry uses right/up/depth coordinates for all four orientations.
"""
from math import sin,cos,pi
from source import HIDE,normal,output,vec
from .uv import frame
from materials import canvas,label,age
from random import Random
from PIL import Image,ImageDraw

HEADINGS=('取件','疏散回路','路闸电源','启动排水','接通电源','呼叫值班室','应急开启','警报消音')

def paints():
    rng=Random(21865)
    for key,col in (('housing','#6e7b72'),('rim','#887f65'),('lip','#d5d1bf'),
                 ('gasket','#252d2e'),('button','#327e69'),('mushroom','#b9361f'),
                 ('red','#6e3025'),('active','#346a45')):
        im,d=canvas(col,128,128)
        for _ in range(45):
            x=rng.randrange(128);y=rng.randrange(128)
            d.line((x,y,x+rng.randint(1,4),y+rng.randrange(3)),rng.choice(['#605548','#b0b2a8']))
        yield 'rb_'+key,age(im,.54)
    for i,text in enumerate(HEADINGS):
        im,d=canvas('#27312f',512,128)
        d.rounded_rectangle((6,6,506,122),9,fill='#711b13' if i==6 else '#14312d',outline='#e6dcbd',width=4)
        label(d,(256,61),text,416,81,'#e5e5cf')
        for x in (31,481):
            d.ellipse((x-8,56,x+8,72),'#999890')
            d.line((x-6,65,x+6,63),'#433a2f',3)
        yield f'rb_legend{i}',age(im,.68)


def transform(p,f):
    x,y,z=p
    a,b,_=normal(f)
    def pt(u,v,d):
        return (round(x+a*d-b*u,4),round(y+b*d+a*u,4),round(z+v,4))
    return pt


def rotate(pt,f,u,v,sections,n=16,cap=True):
    """Revolve a stepped profile around the depth axis."""
    a,b,_=normal(f)
    rings=[]
    def orient(points,x,y,z):
        norm=frame(points)[0]
        if norm[0]*x+norm[1]*y+norm[2]*z<0:return tuple(reversed(points))
        return tuple(points)
    for d,r,mat in sections:
        ring=[pt(u+cos(i*2*pi/n)*r,v+sin(i*2*pi/n)*r,d) for i in range(n)]
        if rings:
            prev,lr=rings[-1]
            for i in range(n):
                angle=(i-.5)*2*pi/n
                points=[prev[i-1],prev[i],ring[i],ring[i-1]]
                if r==lr:
                    x,y,z=-b*cos(angle),a*cos(angle),sin(angle)
                elif r>lr:x,y,z=-a,-b,0
                else:x,y,z=a,b,0
                yield orient(points,x,y,z),mat
        rings.append((ring,r))
    if cap:yield orient(ring,a,b,0),sections[-1][2]


def moving(entity):
    f=entity['_face']
    k=entity['_kind']
    pt=transform((0,0,0),f)
    color='rb_mushroom' if k==6 else 'rb_button'
    yield from rotate(pt,f,-3,-4,[
        (-2.9,4.5,'rb_gasket'),(.2,4.5,'rb_gasket'),(.4,5.1,color),
        (2.15,5.1,color),(2.91,4.48,color)],16)


def install(s):
    before=s.group,s.tier
    s.group='scenario';s.tier=0
    for t in s.tasks:
        name=t.get('button')
        if not name or t['act']=='timer':continue
        o=next(b for b in s.boxes if b.owner and b.owner.get('targetname')==name)
        f=next(i for i,m in enumerate(o.mats) if m.startswith('xdu/cp_panel'))
        kind=int(o.mats[f][-1])
        position=t['panel']
        t['panel']=mount(s,o,f,kind,position)
    s.group,s.tier=before


def mount(s,obj,f,k,pos):
    x,y,z=map(round,pos)
    pt=transform((x,y,z),f)
    a,b,_=normal(f)
    def rect(l,v,d,r,V,D):
        p,q=pt(l,v,d),pt(r,V,D)
        return tuple(map(min,zip(p,q)))+tuple(map(max,zip(p,q)))
    def trim(l,v,d,r,V,D,m,front=None):
        o=s.box(*rect(l,v,d,r,V,D),m,sides={f:front} if front else None,mode='fit' if front else 'tile')
        o.full=True;o.visual_only=True
        return o
    # Back plate. The two clearance rails, hinges, and folded return are
    # deliberately separated by a shadow gap, not printed onto the label.
    # lane_gate: reference depth 21, iron case face 14. Keep USE cap in place.
    trim(-16,-16,-7 if k==6 else -4,16,16,0,'rb_housing')
    for u in (-15,14):
        trim(u,-16,0,u+1,16,2,'rb_rim')
    for h in (-16,15):trim(-15,h,0,15,h+1,2,'rb_lip')
    for v in (-12,6):
        trim(-18,v,-4,-16,v+6,1,'rb_gasket')
        trim(-18,v+1,1,-16,v+5,2,'rb_lip')
    trim(-12,6,0,12,13,1,'rb_gasket',f'rb_legend{k}')
    trim(-13,13,0,13,14,3,'rb_lip')
    trim(6,-12,0,13,4,1,'rb_gasket')
    trim(-13,-14,0,5,-13,2,'rb_lip')
    for u,v in ((-12,-11),(12,-14),(-13,12),(13,12)):
        for q,m in rotate(pt,f,u,v,[(0,.87,''),(.8,.87,'rb_lip')],6):s.facet(q,m)
    # Turned lip, black gasket and a raised push button.
    for q,m in rotate(pt,f,-3,-4,[(0,7.6,''),(1,7.6,'rb_gasket'),(1.7,7.1,'rb_lip'),
                    (3.0,7.1,'rb_rim'),(3.5,6.7,'rb_lip'),(3.8,5.4,'rb_gasket')],16):s.facet(q,m)
    for h,color in ((0,'rb_red'),(-8,'rb_active')):
        for q,m in rotate(pt,f,9.5,h,[(1,2.8,''),(2,2.8,'rb_lip'),(2.7,2.2,'rb_gasket'),
                                     (3.5,1.95,color),(4,1.7,color)],10):s.facet(q,m)
    old=obj.owner
    name=old['targetname']
    # The effective USE face surrounds the actual button. A moving brush
    # sees a 3 HU push instead of shifting the entire cabinet into the wall.
    obj.mats=[HIDE]*6
    obj.b=tuple(map(round,rect(-14,-14,2,14,14,8)))
    old.update(_detail='plunger',_face=f,_kind=k,origin=vec(pt(0,0,5)),spawnflags=1024,
               movedir='0 %d 0'%(0,180,90,270)[f],speed=32,lip=3,wait=.45,sounds=0)
    for sign,h,col in (('wait',0,'255 117 42'),('done',-8,'91 255 108')):
        s.ent('env_sprite',*pt(9.5,h,4.8),targetname=name+'_'+sign,model='sprites/glow01.vmt',
              rendermode=9,scale=.061,rendercolor=col,renderamt=219,spawnflags=int(sign=='wait'))
    if k not in (1,7):
        target='xd_first_open' if k==2 else 'xd_gates_open'
        relay=next(t for t in s.entities if t.get('targetname')==target)
        relay['_io'].extend([output('OnTrigger',name+'_wait','HideSprite'),output('OnTrigger',name+'_done','ShowSprite')])
    s.pools.append((*pt(3,19,28),(77,77,61),100))
    return tuple(map(round,pt(0,0,8)))

