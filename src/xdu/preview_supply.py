"""Original, stationary tabletop miniatures for the WebGL chapter views.

One silhouette per checkpoint spawn, not per use of the spawn. The scene's
actual counter sets the contact plane. Model pivots (and even the roll axes
of guns and carried tools) differ, so drawing everything at origin.z leaves
the little bags hanging above the wood. Nothing here creates game entities.
"""
from collections import defaultdict
from functools import lru_cache
from math import cos, sin, radians, tau, hypot


def _rim(x, y, a, b, r):
    return ((x-a+r,y-b),(x+a-r,y-b),(x+a,y-b+r),(x+a,y+b-r),
            (x+a-r,y+b),(x-a+r,y+b),(x-a,y+b-r),(x-a,y-b+r))


def _join(out, low, high, material):
    for j in range(len(low)):
        out.append(((low[j-1],high[j-1],high[j],low[j]),material))


class _Shape(list):
    """Clockwise visible faces to match visit.Mesh.facet."""
    def solid(self, outline, low, high, material, bottom=False):
        a=tuple((x,y,low) for x,y in outline)
        b=tuple((x,y,high) for x,y in outline)
        _join(self,a,b,material)
        self.append((b[::-1],material))
        if bottom and low>0:self.append((a,material))

    def bar(self, l,b,z,r,t,h, material, bottom=False):
        self.solid(((l,b),(r,b),(r,t),(l,t)),z,h,material,bottom)

    def strip(self,x,y,X,Y,width,z,h,material):
        scale=width/(2*hypot(X-x,Y-y))
        u,v=(y-Y)*scale,(X-x)*scale
        self.solid(((x-u,y-v),(X-u,Y-v),(X+u,Y+v),(x+u,y+v)),z,h,material)

    def tube(self, l, r, y, z, radius, material):
        # Horizontal six-sided tube. Slightly flatten the lower surface.
        if z is None:z=radius*sin(tau/6)
        ring=[(y+radius*cos(i*tau/6),z+radius*sin(i*tau/6)) for i in range(6)]
        a=tuple((l,*p) for p in ring)
        b=tuple((r,*p) for p in ring)
        _join(self,a,b,material)
        self.append((a,material))
        self.append((b[::-1],material))


def _bag(o):
    # Soft corner gussets, zipper, raised pocket, two lashings and a loop
    # with actual negative space between its ends and the padded case.
    last=None
    for z,w,d,m in ((0,8.3,6.6,''),(1.5,9.6,7.5,'red'),(5.3,9.6,7.5,'red'),
                    (6.1,9.6,7.5,'black'),(8.4,8.6,6.6,'red')):
        edge=tuple((x,y,z) for x,y in _rim(0,0,w,d,1.8))
        if last:_join(o,last,edge,m)
        last=edge
    o.append((last[::-1],'red'))
    o.solid(_rim(0,0,5.65,5.55,1.35),8.4,9.35,'red')
    for x in (-6.7,6.7):
        o.bar(x-.68,-6.5,8.4,x+.68,6.5,8.76,'black')
        o.bar(x-1,-3.2,8.76,x+1,-1.55,9.25,'iron')
    for x in (-4,4):
        o.bar(x-.65,7.5,2.3,x+.65,10.3,4,'black',True)
    o.bar(-4.65,10.3,2.3,4.65,11.6,4,'black',True)
    o.bar(6.2,-8.25,5,7.2,-7.5,6.9,'silver',True)
    # A sewn white cross on the upward face, without a sign or glow.
    o.bar(-4.4,-1.42,9.35,4.4,1.42,9.66,'paper')
    for a,b in ((-4.4,-1.42),(1.42,4.4)):
        o.bar(-1.42,a,9.35,1.42,b,9.66,'paper')


def _ammo(o):
    # An open olive tin, lid tipped away, and two smaller paper sleeves.
    o.solid(_rim(-4,0,12,8,1),0,6.8,'lv_scale')
    o.bar(-15,-7,6.8,7,7,7.15,'black')
    sleeve=_Shape()
    sleeve.tube(-6.2,2.8,0,None,1.18,'nic_bronze')
    sleeve.tube(2.8,5.65,0,1.02,.8,'dw_bronze')
    for x in (-12.8,-9.7,-6.6,-3.5,-.4,2.7,5.8):
        for p,m in sleeve:
            o.append((tuple((x-b,a,7.15+z) for a,b,z in p),m))
    o.bar(-6,-8.5,3,-2,-8,6.75,'silver',True)
    a=((-15,7,6.8),(7,7,6.8),(7,8,6.8),(-15,8,6.8))
    b=tuple((x,y+5,16) for x,y,z in a)
    _join(o,a,b,'sage')
    o.append((b[::-1],'iron'))
    for y,h,key in ((-7,6,'red'),(1,7.5,'dw_bronze')):
        o.bar(9,y,0,18,y+7,h,key)
        o.bar(11.1,y,h,14,y+7,h+.24,'paper')
        o.bar(15,y+1,h,16.6,y+6,h+.24,'gold')


def _tool(o,key):
    if key=='frying_pan':
        o.bar(-19,-1.15,0,5,1.15,1.85,'black')
        o.bar(-3,-1.2,1.85,.5,1.2,2.15,'silver')
        def bowl(r,z):
            return tuple((10+r*cos(i*tau/14),r*sin(i*tau/14),z) for i in range(14))
        a,b,c,d=bowl(7.4,0),bowl(9.4,3.65),bowl(8.6,3.65),bowl(7,.65)
        for lower,upper,m in ((a,b,'wc_metal'),(b,c,'iron'),(c,d,'black')):
            _join(o,lower,upper,m)
        o.append((d[::-1],'black'))
    elif key=='tonfa':
        o.tube(-15,16,0,None,1.5,'black')
        o.bar(-8,1,0,-5,10,2.45,'wc_metal')
        o.bar(-8.35,9.6,0,-4.65,10.7,2.72,'black')
    elif key=='fireaxe':
        o.strip(-22,-1,14,0,2.6,0,2.4,'wood')
        o.solid(((11,-6),(16,-6),(19,7),(9,7)),0,3.4,'red')
        o.solid(((9,7),(19,7),(19.5,9),(8.7,9)),.45,2.8,'silver',True)
        o.bar(12,-1,3.4,15,1.5,3.6,'wr_oak')
    elif key=='crowbar':
        o.strip(-16,-1,14,-1,2,0,2,'red')
        for a,b,c,d in ((-20,2,-15.5,-1.2),(13.5,-1,17,1),(16.7,.6,17,4),
                        (17.5,3.7,13,6.4)):
            o.strip(a,b,c,d,2,0,1.9,'wc_metal')
    elif key=='golfclub':
        o.tube(-22,-10,0,None,1.15,'black')
        o.tube(-10,18,0,1,.65,'silver')
        o.strip(17,0,21,7,3.6,0,2.5,'iron')
    elif key=='cricket_bat':
        o.tube(-20,-6,0,None,1.4,'black')
        o.solid(((-6,-1),(-2,-3.15),(17,-3.15),(17,3.15),(-2,3.15),(-6,1)),0,2.5,'wood')
        o.bar(1,-3.15,2.5,4,3.15,2.8,'paper')
    elif key in ('katana','machete'):
        long=key=='katana'
        a,b,c=(-25,-12,26) if long else (-15,-5,16)
        o.bar(a,-1.38,0,b,1.38,2.35,'black')
        for l in (a+1,b-2):o.bar(l,-1.4,2.35,l+1,1.4,2.58,'gold')
        if long:o.bar(b-1,-3,0,b,3,3.6,'dw_bronze')
        tip=2.6 if long else 4
        o.solid(((b,-1),(c-5,-1),(c,tip),(b,1)),.42,1.65,'silver',True)
        o.solid(((b,1),(c,tip),(c-4,tip+1.15),(b,1.7)),.65,1.4,'paper',True)


def _gun(o,key):
    # Profiles lie on one side along the entity's forward vector. The
    # cartridges, controls and sights here are deliberately abstract.
    short=key.startswith('pistol')
    smg=key.startswith('smg')
    shot='shotgun' in key
    scope=key.startswith('sniper') or key=='hunting_rifle'
    wood=key in ('pumpshotgun','rifle_ak47','hunting_rifle')
    butt='wr_oak' if wood else 'black'
    chrome=key in ('shotgun_chrome','pistol_magnum')
    if short:
        end=11.5 if chrome else 9
        o.solid(((-1.5,1.4),(3,1.4),(1.4,8.7),(-3.6,8.7)),0,2.45,'black')
        o.bar(-2.4,-1.7,0,end,1.5,2.7,'silver' if chrome else 'wc_metal')
        o.bar(-2.35,1.1,2.7,5,1.55,3.1,'black')
        o.bar(3,-1.25,2.7,6,.35,2.92,'iron')
        o.strip(-1,3.2,-2,7.45,1.6,2.45,2.75,'wc_metal')
        o.bar(2,4.2,.76,5,4.9,1.7,'black',True)
        o.bar(4.3,1.5,.76,5,4.2,1.7,'black',True)
        return

    stock=-9 if smg else -16
    body=9 if smg else 12
    end=(21 if key=='smg_silenced' else 15) if smg else 35 if scope else 32 if shot else 29
    if smg:
        for y in (-1.7,1.2):o.bar(stock,y,1,-1,y+.6,1.9,'iron',True)
    else:
        o.solid(((stock,-2),(-3,-1.4),(0,1),(-2,3.2),(stock,5.85)),0,3.3,butt)
    o.bar(stock-1,-2.25,0,stock,3 if smg else 6,3.5,'wc_metal')
    o.solid(((-3,-2.4),(body,-2.4),(body,1.7),(body-3,2.9),(-2,2.9)),
            0,3.95,'iron' if chrome else 'wc_metal')
    o.bar(-2,-2.35,3.95,body,-1.5,4.38,'black')
    o.bar(1,-.9,3.95,6.2,.9,4.24,'silver' if chrome else 'iron')
    o.bar(5,.6,4.24,6.3,1.7,4.85,'black')
    if not wood or not (scope or shot):
        o.solid(((-1,2.6),(2.5,2.6),(.3,8.55),(-3.5,8.55)),.2,3,'black',True)
    o.tube(body,end,-1,1.88,.93,'silver' if chrome else 'black')
    if shot:
        o.tube(body,27,1,1.88,.98,'iron')
        o.bar(14,-.4,.25,23.5,2.85,3.55,butt,True)
        for x in (15,17,19,21,23):
            o.bar(x,-.4,3.55,x+.36,2.85,3.93,'dw_bronze' if wood else 'wc_metal')
        if key=='shotgun_spas':
            o.bar(11,-2.45,3.55,24,-1.35,4.12,'wc_metal',True)
    else:
        if not smg:
            o.bar(body,-2.2,.4,24,1.55,3.6,'wood' if wood else 'black',True)
        bottom=6 if scope else 12 if smg else 10.75
        sweep=2.8 if key=='rifle_ak47' else -.8 if smg else .7
        o.solid(((4,2.9),(8,2.9),(8+sweep,bottom),(4+sweep,bottom)),.25,3,'black',True)
        o.strip(6,3.5,6+sweep,bottom-.4,1.15,3,3.18,'wc_metal')
        if key=='smg_silenced':o.tube(12,21,-1,1.88,1.8,'wc_metal')
    if scope or key in ('rifle_sg552','rifle_desert'):
        for a in (0,8):
            o.bar(a,-5,.75,a+1.6,-2.4,3.32,'iron',True)
        o.tube(-3,12,-5.8,2.12,1.42,'black')
        for a,b in ((-5,-2),(10.6,15)):
            o.tube(a,b,-5.8,2.12,2.13,'wc_metal')
    elif not smg:
        o.bar(end-4,-3.6,1,end-3,-1,2.85,'iron',True)


@lru_cache(maxsize=32)
def _miniature(key):
    o=_Shape()
    if key=='first_aid_kit':_bag(o)
    elif key=='ammo':_ammo(o)
    elif key.startswith(('pistol','rifle','smg','sniper')) or 'shotgun' in key or key=='hunting_rifle':
        _gun(o,key)
    else:_tool(o,key)
    return tuple(o)


def placements(s):
    """Derive the support and heading from the same room as each pickup."""
    counters=defaultdict(list)
    for o in s.boxes:
        if o.mode=='bench' and o.group.startswith('xd_shelter_'):
            counters[o.group].append(o.b)
    for e in s.entities:
        group=e.get('_group')
        cls=e['classname']
        if group not in counters or not (cls.startswith('weapon_') and cls.endswith('_spawn')):
            continue
        x,y,z=map(float,e['origin'].split())
        # The stock medkit origin is 6.5 HU above its resting plane.
        # Restrict this to the counter under the pivot, never a nearby
        # partition, backrest, or another chapter's mirrored furniture.
        h=max((top for l,b,_,r,t,top in counters[group]
               if l<=x<=r and b<=y<=t and 0<=z-top<8),default=None)
        if h is None:continue
        yaw=float(e['angles'].split()[1])
        key=cls[7:-6]
        if key in ('melee','first_aid_kit'):yaw-=90
        yield e.get('melee_weapon',key),x,y,h,yaw


def faces(s):
    for key,x,y,z,yaw in placements(s):
        c,d=cos(radians(yaw)),sin(radians(yaw))
        for poly,material in _miniature(key):
            yield tuple((x+c*a-d*b,y+d*a+c*b,z+h) for a,b,h in poly),material
