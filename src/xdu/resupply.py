"""Small native supply caches and rescue closets for the cut campaign maps.

Run after the checkpoint, diversions, starts and usable panels are in place.
Distances here are travel distances on the ordered, 3D route, not guarantees
about how long a player spends shooting or which branches they take.
"""
from math import ceil, dist, hypot
from random import Random

import numpy as np
from shapely import LineString, Point, Polygon, STRtree, box

from source import HIDE, collision_brush, vec
from navmesh import CELL, EMPTY, NO_MOBS
from .grade import Ground
from .fixtures import prop

# L4D2 NAV 16.14 spawn attributes, distinct from base movement flags.
CLOSET = 0x10000
DOOR = 'models/props_downtown/metal_door_112.mdl'
AMMO = 'models/props_unique/spawn_apartment/coffeeammo.mdl'
LAYERS = ((1,0),(0,1),(-1,0),(0,-1))
# Rest height from the model pivot, roll, count. At 90 degrees roll use the
# depth on the -Y side. Allow a fraction of a unit for the final drop.
ITEMS = {
    'ammo':(1.25,0,5), 'first_aid_kit':(6.5,90,1), 'defibrillator':(.75,0,1),
    'pain_pills':(.75,0,1), 'adrenaline':(.75,0,1),
    'molotov':(2.25,90,1), 'pipe_bomb':(1.9,90,1), 'vomitjar':(2.25,90,1),
    'smg':(2.25,90,4), 'pumpshotgun':(3.25,90,4),
    'shotgun_chrome':(3.5,90,4),
    'hunting_rifle':(2.1,90,2), 'rifle':(2,90,2),
    'rifle_ak47':(2.25,90,2), 'rifle_desert':(2.5,90,2),
    'sniper_military':(2,90,2), 'autoshotgun':(1.35,90,2),
    'shotgun_spas':(5,90,2)
}

# At roll 90 the resting side is -Y of the animated world model. Distance
# along Z from the grip to the middle of the tool, then the pivot lift.
# The mission's existing meleeweapons list contains all four script names.
TOOLS = {'fireaxe': (8.8,1.3), 'crowbar': (12.5,1.95),
         'baseball_bat': (16.6,1.9), 'frying_pan': (6.8,.56)}
ROAD_TOOLS = ('crowbar','baseball_bat','fireaxe','frying_pan','frying_pan',
              'crowbar','crowbar','baseball_bat','fireaxe','crowbar',
              'crowbar','frying_pan','crowbar','baseball_bat','baseball_bat')


class _Frame:
    """The face at u=0 looks in the +u direction, along the path back out."""
    def __init__(self,s,x,y,z,k):
        self.s,self.x,self.y,self.z,self.k=s,x,y,z,k
        self.a,self.b=LAYERS[k]
        self.yaw=k*90
        self.items=[]

    def pt(self,u,v,h=0):
        return (self.x+u*self.a-v*self.b,self.y+u*self.b+v*self.a,self.z+h)

    def rect(self,u,v,U,V):
        x,y,_=self.pt(u,v)
        X,Y,_=self.pt(U,V)
        return min(x,X),min(y,Y),max(x,X),max(y,Y)

    def box(self,u,v,h,U,V,H,m,*,face=None,top=None,solid=True):
        x,y,X,Y=self.rect(u,v,U,V)
        sides={}
        if face:sides[(1,3,0,2)[self.k]]=face
        if top:sides[5]=top
        obj=self.s.box(x,y,self.z+h,X,Y,self.z+H,m,structural=solid,
                       sides=sides,mode='fit' if face else 'tile')
        if not solid:obj.visual_only=True
        return obj

    def decking(self,v,V):
        """Keep the foundation. Only draw planks where the floor ends.

        Some aid stations straddle a finished tiled lobby and the service
        road. Two coplanar finishes flicker on the strip between the cases.
        Split that strip in plan without altering lifts, pickups or NAV.
        """
        # A painted crosswalk or raised kerb can be higher than the NAV
        # grid. Seat the entire assembly just above its visible paving.
        pad=box(*self.rect(-56,v,1,V))
        for group,_,points,_ in self.s.surfaces:
            if group not in ('streets','roadpaint'):continue
            h=max(p[2] for p in points)
            if self.z-.05<=h<8 and pad.intersects(Polygon([p[:2] for p in points])):
                self.z=ceil(h+.6)
        base=self.box(-56,v,-self.z-1,1,V,0,'stone',top='deck')
        l,b,_,r,t,z=base.b
        tiles=[(l,b,r,t)]
        for other in self.s.boxes:
            if (other is base or other.owner or other.b[5]!=z
                    or other.mats[5]==HIDE or other.group=='resupply'):continue
            a,d,_,A,D,_=other.b
            if a>=r or A<=l or d>=t or D<=b:continue
            pieces=[]
            for L,B,R,T in tiles:
                x,y,X,Y=max(a,L),max(d,B),min(A,R),min(D,T)
                if x>=X or y>=Y:
                    pieces.append((L,B,R,T))
                    continue
                if L<x:pieces.append((L,B,x,T))
                if X<R:pieces.append((X,B,R,T))
                if B<y:pieces.append((x,B,X,y))
                if Y<T:pieces.append((x,Y,X,T))
            tiles=pieces
            if not tiles:break
        if tiles==[(l,b,r,t)]:return
        base.mats[5]=HIDE
        for a,d,A,D in tiles:
            self.s.skin(a,d,z-1,A,D,z,'deck',(5,))

    def model(self,kind,path,u,v,z,angle=0):
        prop(self.s,kind,path,*self.pt(u,v,z),(self.yaw+angle)%360)

    def light(self,u,v,z,radius=194,c=(78,86,81)):
        self.s.pools.append((*self.pt(u,v,z),c,radius))

    def item(self,key,u,v,z,turn=0):
        dh,roll,count=ITEMS[key]
        if z>0 and self.z<20:  # Preserve interior pickups and the seventh floor.
            dh={'ammo':.18,'pumpshotgun':1.7,'shotgun_chrome':1.75,'rifle_desert':1.8}.get(key,dh)
        angle=(self.yaw+turn)%360
        kw={'model':AMMO} if key=='ammo' else {}
        self.s.ent('weapon_'+key+'_spawn',*self.pt(u,v,z+dh),spawnflags=2,
                   solid=6,count=count,angles=vec((0,angle,roll)),**kw)
        self.items.append(key)

    def tool(self,key,u,v,z,along=False):
        # Lay the blade or barrel across the supporting lid, not through
        # the stack beside it. The spawn itself owns the model and pickup.
        offset,lift=TOOLS[key]
        pivot=(u,v-offset) if along else (u+offset,v)
        self.s.ent('weapon_melee_spawn',*self.pt(*pivot,z+lift),
                   melee_weapon=key,spawnflags=2,solid=6,count=1,
                   angles=vec((0,(self.yaw+(180 if along else 270))%360,90)))
        self.items.append(key)

    def store(self,name,station):
        self.s.stores.append(dict(kind=name,pos=self.pt(0,0),yaw=self.yaw,
                                  along=round(station),items=self.items.copy()))


def _landing(f):
    """Include raised paving outside the footprint, under the outswing."""
    slab=box(*f.rect(-176,-92,16,92))
    apron=box(*f.rect(16,-42,68,42))
    level=f.z
    # The stone ring has its own visible top independent of the walk hull.
    # Preserve the original frame clearance without a floating decal.
    if f.s.chapter==2:
        from .arena_envelope import PLAZAS
        from .world import xy
        ox,oy=f.s.campus_origin
        for u,v,jet in PLAZAS:
            x,y=xy(u,v)
            centre=Point(x-ox,y-oy)
            if min(centre.distance(slab),centre.distance(apron))<1080:
                level=max(level,9 if jet else 10)
    for o in f.s.boxes:
        if o.group!='streets':continue
        l,b,z,r,t,h=o.b
        if h<=level or h>12:continue
        if getattr(o,'pave',False):
            paving=Polygon(o.quad) if hasattr(o,'quad') else box(l,b,r,t)
            if not (paving.intersects(slab) or paving.intersects(apron)):continue
        else:continue
        level=ceil(h)+1
    if level>f.z:
        # Raise the entire room, including its frame, hinge and rescue NAV
        # markers. Keep a level step in front of the full arc of the leaf.
        f.z=level
        f.box(16,-42,-12,68,42,0,'stone',top='tile').pave=True


def _closet(f,index,station):
    """A service bay sharing a solid wall of its host. Keep the nominal
    56 HU opening and NAV datum used by the swinging-door pass."""
    _landing(f)
    s=f.s
    style=(s.chapter+index)%3
    back,left,right,host,wall=f.abut
    # In a lobby, take the partition up to the existing soffit. Outside,
    # return one low coping to the wall, under any first-storey window band.
    l,b,r,t=f.rect(back,left,4,right)
    soffit=min((z for o in s.boxes if not o.owner and not hasattr(o,'quad')
                for x,y,z,X,Y,_ in [o.b] if x<=l and y<=b and X>=r and Y>=t
                and 154<=z<=340),default=None)
    from . import rescue_bays
    inset=getattr(f,'bay',None)
    if inset:
        soffit=inset.soffit
    elif s.chapter==2 and host=='swim':
        soffit=199
    elif host=='act':
        soffit=318
    inside=soffit is not None
    if inside and not inset:wall='wc_flat' if wall!='so_foyer' else wall
    from . import room_finish
    if inside and not inset and s.chapter==2:wall='wc_lime_bay02'
    room_finish.rescue(f,index,back,left,right,wall)
    cornice=f.box(back,left,139,4 if inside else 12,right,
                  soffit-f.z if inside else 145,wall if inside else 'stone',
                  top=HIDE if inside else 'roof')
    cornice.mats[4]='xdu/ceiling'
    if inset:
        rescue_bays.finish(f,index)
    elif inside:
        rescue_bays.foyer(f,soffit)
        # A strip above the door and a flush vent, no outdoor canopy.
        f.box(4,-22,125,9,22,131,'iron',face='tube',solid=False)
        if s.chapter!=2:
            f.box(4,38,65,6,73,88,'iron',face='ed_louvre',solid=False)
    else:
        f.box(4,-51,119,24,51,123,'iron',solid=False)
        f.box(8,-19,117,17,19,119,'tube',solid=False)
        if style==0:
            f.box(4,-72,55,9,-40,96,'iron',face='sh_breaker',solid=False)
            f.box(4,-60,0,7,-56,55,'silver',solid=False)
        elif style==1:
            for z in (22,91):
                f.box(4,40,z,7,73,z+22,'iron',face='ed_louvre',solid=False)
        else:
            # Local depth ±5.11. Seat the back on the return, clear of
            # the doorframe which extends to v=-33.09.
            f.model('hose','equipment/firehosebox01',9,-61,64)
    f.box(-115,-6,136,-61,6,139,'tube',solid=False)
    f.light(48,0,96,186,(83,79,70))
    f.light(-82,-7,109,145,(75,81,81))
    hinge=f.pt(0,-28,.25)
    doorname='xd_store_door_%d'%index
    f.model('service_frame','downtown/metal_door_112_frame',0,-28,.25)
    # Settings measured in the retail highway and hotel maps. Rescue doors
    # do not need a script callback, a checkpoint flag or a use trigger.
    s.ent('prop_door_rotating',*hinge,model=DOOR,targetname=doorname,
          angles=vec((0,f.yaw,0)),axis=vec(hinge)+', '+vec(hinge),
          spawnflags=8192,spawnpos=0,opendir=0,speed=200,distance=90,
          hardware=1,forceclosed=0,returndelay=-1,dmg=0,skin=0,body=0,
          disableshadows=1,rendercolor=('158 163 156','138 153 147','165 150 132')[style])
    markers=[]
    for u,v in ((-67,0),(-125,-43),(-125,43)):
        p=f.pt(u,v,1)
        s.ent('info_survivor_rescue',*p,angles=vec((0,f.yaw,0)),
              rescueEyePos=vec(p),model='models/editor/playerstart.mdl')
        markers.append(p)
    s.rescues.append(dict(door=doorname,entry=f.pt(0,0),points=markers,
                         rect=f.rect(-164,-80,4,80),yaw=f.yaw,along=round(station),
                         host=host,interior=inside))


def mark(s,rects,elevations,flags):
    """Call on *final retained* areas before NAV encoding. Do not alter the
    base attributes, mission areas, stairways or polygons outside the room."""
    marked=set()
    for room in getattr(s,'rescues',()):
        l,b,r,t=room['rect']
        z=room['entry'][2]
        for i,(a,c,x,y) in enumerate(rects):
            if a>=r or c>=t or x<=l or y<=b:continue
            if max(abs(h-z) for h in elevations[i])>12:continue
            inside=l<=(a+x)/2<=r and b<=(c+y)/2<=t
            start=any(a<=u<=x and c<=v<=y for u,v,_ in room['points'])
            if inside or start:
                flags[i]|=CLOSET|EMPTY|NO_MOBS
                marked.add(i)
    return len(marked)


def _firebox(f,v):
    """Pressed steel service case, separate catches and recessed carry bar."""
    f.box(-55,v-14,0,-4,v+14,23,'wc_metal',face='nt_rust')
    f.box(-56,v-15,23,-3,v+15,26,'rb_rim',top='wr_zinc')
    for y in (v-11,v+8):
        f.box(-4,y,15,-2,y+3,23,'silver',solid=False)
    for y in (v-5,v+4):
        f.box(-4,y,9,-1,y+1,14,'iron',solid=False)
    f.box(-2,v-4,9,-1,v+4,11,'wr_zinc',solid=False)
    f.tool('fireaxe',-29,v,26)


def _start(f):
    """Two benches and a separate wood packing case at the east entrance."""
    f.box(-62,-116,-f.z-1,-1,194,0,'stone',top='deck')
    for y in (-67,56):
        f.model('table','interiors/table_folding',-24,y,0)
        f.box(-42,y-44,0,-6,y+44,30,HIDE)
    # Both weapons can be picked by all four survivors. The medical items
    # sit in pairs, clear of the rifle muzzles and the ammunition stack.
    f.item('smg',-32,-82,30,85)
    f.item('pumpshotgun',-14,-63,30,263)
    for u,v,angle in ((-33,32,18),(-14,38,358),(-33,75,190),(-13,80,169)):
        f.item('first_aid_kit',u,v,30,angle)
    f.model('crate','junk/wood_crate002a',-38,156,20,0)
    f.box(-58,122,0,-18,190,40,HIDE)
    f.item('ammo',-35,180,40)
    f.item('pipe_bomb',-33,135,40,12)
    _firebox(f,-6)
    f.light(6,-12,61,142,(90,68,42))
    f.light(15,76,88,280,(120,109,84))
    f.store('gate',0)


def _context(f):
    """Pick props by the closest occupied wing, falling back to roadside gear."""
    near,host=min(((hypot(max(abs(f.x-x)-w/2,0),max(abs(f.y-y)-h/2,0)),key)
                   for key,(x,y,w,h) in f.s.cores.items()),default=(9999,None))
    if near>1450:return 'road'
    if host in ('sport','hall','swim','act'):return 'stage'
    if host=='hospital':return 'ward'
    if host in ('admin','lib','a','b','c','d','e','f','g','xy1','xy2'):return 'office'
    if host in ('zc','dc','community','dx','zy','ht','hc','dxc','zcant'):return 'delivery'
    return 'road'


def _side(f,theme,tool,spare,style):
    """Stay in the already surveyed pad. The first tool has its own surface."""
    if tool in ('fireaxe','baseball_bat') and spare:
        f.model('case','fairgrounds/anvil_case_casters_64',-24,98,0)
        f.box(-40,66,0,-8,130,35,HIDE)
        f.tool(tool,-24,98,35,along=True)
        return
    if tool=='fireaxe':
        _firebox(f,-71)
    elif tool=='baseball_bat':
        f.model('piano_stool','furniture/piano_bench',-28,-71,14.9,90)
        f.box(-48,-81,0,-8,-61,19,HIDE)
        f.tool(tool,-28,-71,18.5)
    elif tool=='frying_pan':
        # Use the vacant long end when possible. On the service-centre
        # turn the short end faces the line the finished NAV takes.
        y=73 if spare else -70
        f.model('case','c17/hospital_cart01',-22,y,17)
        f.box(-34,y-8,0,-10,y+8,34,HIDE)
        f.tool(tool,-22,y,34.2)
        return
    elif tool:
        f.model('case','fairgrounds/anvil_case_32',-24,-71,0)
        f.box(-40,-87,0,-8,-55,32,HIDE)
        f.tool(tool,-24,-71,32)
    elif style==3:
        f.model('stool','c17/chair_stool01a',-18,-71,0,18)
    if not spare:return
    # A cart beside the clinic, records and tied papers outside offices,
    # left luggage by the arena. None of these is an interaction marker.
    if theme=='ward':
        f.model('case','c17/hospital_cart01',-28,79,17)
        f.box(-40,71,0,-16,87,34,HIDE)
        f.model('roll','interiors/toiletpaperroll',-30,80,36.9)
    elif theme=='office':
        for k,path,u,v,a in (('filebox','cs_office/file_box',-23,69,7),
                              ('papers','cs_militia/newspaperstack01',-22,101,-9)):
            f.s.prop(k,'models/props/'+path+'.mdl',*f.pt(u,v,0),(f.yaw+a)%360)
        f.box(-34,89,0,-11,112,24,HIDE)
    elif theme=='stage':
        f.model('luggage','unique/airport/luggage1',-33,83,-6,8)
        f.model('luggage','unique/airport/luggage4',-15,103,0,-4)
        f.box(-42,74,0,-25,92,33,HIDE)
        f.box(-21,88,0,-9,118,21,HIDE)
    elif theme=='delivery':
        f.s.prop('parcel','models/props/cs_office/cardboard_box01.mdl',
                 *f.pt(-30,76,0),(f.yaw+7)%360)
        f.model('box','junk/cardboard_box07',-20,98,4,12)
    elif style==2:
        f.model('crate','junk/plasticcrate01a',-29,77,12,4)
    else:
        f.model('cone','fortifications/orange_cone001_reference',-26,73,0,17)


def _cache(f,station,keys,style,tool=None):
    """Keep the same ammunition, medical, throwing and primary weapon slots."""
    theme=_context(f)
    # Model origins and actual surface heights differ from nominal hulls.
    kind,mdl,w,d,z,top=(
        ('table','interiors/table_folding',44,19,0,30),
        ('crate','junk/wood_crate002a',34,20,20,40),
        ('workdesk','furniture/it_mkt_table2',52,24,0,36),
        ('workdesk','furniture/heavy_table',47,21,29,40))[style]
    long_case=tool in ('baseball_bat','fireaxe') and len(keys)<3
    end={'ward':92,'office':122,'stage':123,'delivery':109,'road':96}[theme]
    cart=tool=='frying_pan' and len(keys)<3
    f.decking(-89 if (tool or style==3) and not (long_case or cart) else -w-4,
              137 if len(keys)>2 or long_case else end)
    f.model(kind,mdl,-d,0,z)
    f.box(-2*d,-w,0,0,w,top,HIDE)
    if 'ammo' in keys:
        f.item('ammo',-d+2,22,top)
        others=[k for k in keys if k!='ammo']
        if others:f.item(others[0],-d+3,-16,top,11)
    else:
        for j,key in enumerate(keys[:2]):
            f.item(key,-d+(-3 if j else 4),(-1 if j else 1)*(w-20),top,13 if j else 342)
    if len(keys)>2:
        if theme in ('stage','ward','office'):
            f.model('case','fairgrounds/anvil_case_casters_64',-28,99,0)
            f.box(-44,67,0,-12,131,35,HIDE)
            f.item(keys[2],-28,90,35,87)
        else:
            f.model('crate','junk/wood_crate002a',-32,99,20)
            f.box(-52,65,0,-12,133,40,HIDE)
            f.item(keys[2],-32,90,40,87)
    _side(f,theme,tool,len(keys)<3,style)
    if tool:f.light(3,98 if long_case else 73 if cart else -71,63,127,(94,85,64))
    f.light(7,2,68,175,(83,74,55) if style%2 else (65,79,82))
    f.store(('folding','packing','service','workshop')[style],station)


def _extent(p):
    kind=p['kind']
    if kind in ('streetlamp','lamp','hydrant','bin'):return 21
    if kind in ('bush','understory','grass','cherry','tree','pine','woodline'):return 41
    if kind in ('chair','stool','papers','book','can','trash','bag','litter'):return 18
    if kind in ('car','van','glass','taxi','delivery','pickup','truck','police'):return 117
    if kind in ('bus','ambulance','coach'):return 210
    return 57


def _origin(e):
    return tuple(map(float,e.get('origin','0 0 0').split()))


class _Survey:
    def __init__(self,s):
        self.s=s
        self.g=Ground(s,s.bounds)
        self.line=LineString(s.course)
        self.xyz=np.asarray(s.course,dtype=float)
        self.seg=self.xyz[1:]-self.xyz[:-1]
        self.step=np.linalg.norm(self.seg,axis=1)
        self.dist=np.r_[0,self.step.cumsum()]
        self.length=float(self.dist[-1])
        self.used=[]
        # These doors go in after the rescue bays. The short wing of E
        # projects beyond the generic setback around the rectangular core.
        # Reserve the threshold, swing and landing on both sides of each leaf.
        self.entrances=[]
        if s.chapter==9:
            from .door_joinery import sites
            for key,x,y,along_y,_,w,_,z,_,kind in sites(s):
                if key!='e' or z>12:continue
                a,b=(144,w/2+32) if along_y else (w/2+32,144)
                self.entrances.append(box(x-a,y-b,x+a,y+b))
        self.limit=self.length
        # Stop far short of the finale. Its fuel, weapons, aid stations and
        # active escape geometry are independently placed by xdu.finale.
        self.final=None
        if s.chapter==15:
            from .finale import config
            cfg=config(s)
            # The southern approach can overlap the north-track map extent,
            # so use the first can district rather than the broad map limits.
            self.final=box(*Polygon([p[:2] for p in cfg['cans']]).bounds).buffer(488,quad_segs=1)
            self.limit=next((float(d) for p,d in zip(self.xyz,self.dist)
                             if self.final.intersects(Point(p[:2]))),self.length*.58)
        self.blockers=[]
        self.low=[]
        self.trim=[]
        self.walls=[]
        self.wall_data=[]
        self.roads=[]
        self.aprons=[]
        self.exclusions=[]
        self._geometry()

    def _geometry(self):
        s=self.s
        for o in s.boxes:
            l,b,z,r,t,h=o.b
            if h<18 or z>175 or getattr(o,'tier',0)<0:continue
            # Include overhanging balconies, hidden hulls and low canopies.
            if getattr(o,'base',False):continue
            if h<27 or not collision_brush(o):
                if z<147 and not o.owner and any(m!=HIDE for m in o.mats):
                    self.trim.append(Polygon(o.quad) if hasattr(o,'quad') else box(l,b,r,t))
                continue
            p=Polygon(o.quad) if hasattr(o,'quad') else box(l,b,r,t)
            self.blockers.append(p)
            if z<157:self.low.append(p)
            if (z<17 and h>=125 and max(r-l,t-b)>=218 and
                o.group not in ('detour','closures','shelter','fence_line','arena_garden')):
                self.walls.append(p)
                self.wall_data.append(o)
        for p in s.props:
            x,y,z=p['origin']
            if z>165 or z<-54:continue
            pad=_extent(p)
            self.blockers.append(box(x-pad,y-pad,x+pad,y+pad))
            self.low.append(self.blockers[-1])
        for g,t,p,m in s.surfaces:
            if m not in ('rd_lane','rd_asphalt','rd_walk','rd_tile','rd_path','rd_brick',
                         'rd_granite','rd_slab','rd_court','rd_pond','rd_pool','rd_marsh'):continue
            if min(a[2] for a in p)>16:continue
            area=Polygon([a[:2] for a in p])
            if area.area<2:continue
            if m in ('rd_lane','rd_asphalt','rd_pool','rd_marsh','rd_pond','rd_court'):
                self.roads.append(area)
            else:self.aprons.append(area)
        def avoid(x,y,d):
            self.exclusions.append(box(x-d,y-d,x+d,y+d))
        for u in s.tasks:
            avoid(*u['pos'][:2],126)
            if u.get('panel'):avoid(*u['panel'][:2],236)
        for x,y,w,d in s.cores.values():
            self.exclusions.append(box(x-w/2-48,y-d/2-48,x+w/2+48,y+d/2+48))
        for f in s.upper:
            self.exclusions.append(box(*f['bounds']))
            for x,y,dx,dy,w,n,run,rise in f['stairs']:
                self.exclusions.append(LineString([(x,y),(x+n*dx*run,y+n*dy*run)]).buffer(w/2+85))
        for room in s.rooms.values():self.exclusions.append(box(*room['bounds']).buffer(352))
        for e in s.entities:
            name=e['classname']
            if name.startswith(('weapon_','info_survivor_position','info_player_start','prop_car_alarm')):
                x,y,z=_origin(e)
                if -64<z<146:avoid(x,y,74 if name.startswith('info') else 128)
        for x,y,_,_ in getattr(s,'alarm_slots',{}).values():avoid(x,y,280)
        if self.final is not None:self.exclusions.append(self.final)
        self.keep=STRtree(self.exclusions)
        self.scenery=STRtree(self.blockers)
        self.motor=STRtree(self.roads)
        self.apron=STRtree(self.aprons)
        self.low=STRtree(self.low)
        self.trim=STRtree(self.trim)

    def station(self,d):
        i=max(0,min(len(self.step)-1,int(self.dist.searchsorted(d))-1))
        t=min(1,max(0,(d-self.dist[i])/max(.001,self.step[i])))
        x,y,z=self.xyz[i]+self.seg[i]*t
        return float(x),float(y),float(z),i

    def projection(self,p):
        t=np.clip(np.sum((np.asarray(p)-self.xyz[:-1])*self.seg,axis=1)/
                  np.maximum(self.step**2,.001),0,1)
        q=self.xyz[:-1]+self.seg*t[:,None]
        ds=np.linalg.norm(q-np.asarray(p),axis=1)
        i=int(ds.argmin())
        return float(self.dist[i]+self.step[i]*t[i]),float(ds[i]),q[i]

    def _snap(self,x,y,k):
        # The human hull leaves a 20 HU strip in a 56 HU door. Place the
        # navigable 16 HU cell on the actual mesh, not the world grid.
        u=self.g.x+CELL/2
        v=self.g.y+CELL/2
        if k%2:x=u+CELL*round((x-u)/CELL)
        else:y=v+CELL*round((y-v)/CELL)
        return _Frame(self.s,round(x),round(y),0,k)

    def _clear(self,rect,flat=False):
        x,y,X,Y=rect
        g=self.g
        if x<=g.x or y<=g.y or X>=g.x+g.w*CELL or Y>=g.y+g.h*CELL:return False
        at=g.rect(x,y,X,Y,1)
        if not g.free[at].all():return False
        if flat:
            h=g.ht[at]
            return h.size>0 and h.min()>=0 and h.max()<=8
        return True

    def valid(self,f,d,reach,typ):
        start=typ=='start'
        u,l,r=(-60,-115,194) if start else (-56,-89,138)
        rect=f.rect(u,l,2,r)
        if not self._clear(rect,True):return
        if not self._clear(f.rect(0,-35,reach+4,35),True):return
        footprint=box(*rect)
        if self.line.distance(footprint)<72:return
        if self.s.chapter==5:
            # Keep the diagonal second approach from the track clear.
            from .sector import site
            lane=LineString([site(self.s,6,-3300,-1920),site(self.s,6,-3150,-1350)])
            if lane.distance(footprint)<55:return
        if len(self.keep.query(footprint,'intersects')):return
        if any(footprint.distance(p)<310 for p in self.used):return
        if not start and len(self.motor.query(footprint,'intersects')):return
        door=box(*f.rect(-4,-31,reach-3,31))
        if len(self.scenery.query(footprint,'intersects')) or len(self.scenery.query(door,'intersects')):return
        g=self.g
        f.z=max(4,int(g.ht[g.rect(*rect,1)].max()))
        beside=len(self.apron.query(footprint,'intersects'))>0
        return (21 if beside else 0),footprint

    def choose(self,goal,span,typ):
        rng=Random(653*self.s.chapter+round(goal))
        best=None
        # A shorter step catches usable margins of gates and railings.
        step=107
        for relaxed in (False,True):
            for j in range(0,ceil(span/step)+1):
                for sign in ((-1,1) if j else (1,)):
                    d=goal+step*j*sign
                    if d<1900 or d>self.limit-1600:continue
                    x,y,z,i=self.station(d)
                    if abs(z)>12:continue
                    if min(hypot(x-u,y-v) for u,v in (self.s.start,self.s.end))<935:continue
                    # Sample both verges first, then the outside of a bend.
                    vx,vy=self.seg[i,:2]
                    k=1 if abs(vx)>abs(vy) else 0
                    if rng.randrange(2):k+=2
                    turns=(k,k^2) if not relaxed else (k,k^2,(k+1)%4,(k-1)%4)
                    for direction in turns:
                        a,b=LAYERS[direction]
                        for reach in (130,183,227,286,341):
                            f=self._snap(x-reach*a,y-reach*b,direction)
                            good=self.valid(f,d,reach,typ)
                            if good is None:continue
                            rating,p=good
                            score=rating-abs(d-goal)*.035-abs(reach-165)*.22+rng.random()*8
                            if best is None or score>best[0]:best=(score,f,d,p)
                if best and j>9:break
            if best:break
        if best:
            _,f,d,p=best
            self.used.append(p)
            return f,d

    def start(self):
        x,y=self.s.start
        for k in (0,2,3,1):
            a,b=LAYERS[k]
            for r in (157,193,234,276):
                for offset in (106,-90,-49,0,76,148):
                    f=self._snap(x-r*a-offset*b,y-r*b+offset*a,k)
                    good=self.valid(f,0,r,'start')
                    if good:
                        self.used.append(good[1])
                        _start(f)
                        return
        raise ValueError('East entrance has no clear start supply position')


    def borrow(self):
        """Keep an existing, reachable item on the floor it was authored for.

        A nearby marker on the wrong storey or inside a sealed cut does not
        become loot. Test the tabletop or floor beneath its pivot, then check
        a short, unobstructed use line at survivor chest height.
        """
        s=self.s
        kept={k for a in s.stores for k in a["items"]}
        options=[]
        for e in getattr(s,'spares',()):
            x,y,z=_origin(e)
            key=e['classname'][7:-6]
            if key not in ('adrenaline','molotov','pipe_bomb','pain_pills','first_aid_kit'):continue
            d,delta,q=self.projection((x,y,z-17))
            if delta>265 or not 1800<=d<self.limit-2000 or not 0<z-q[2]<=62:continue
            if any(dist((x,y,z),t['panel'])<135 for t in s.tasks if t.get('panel')):continue
            line=LineString([q[:2],(x,y)])
            top=None
            for o in s.boxes:
                l,b,h,r,t,H=o.b
                if l-268>x or r+268<x or b-268>y or t+268<y or not collision_brush(o):continue
                if h<=q[2]+50 and H>q[2]+50:
                    p=Polygon(o.quad) if hasattr(o,'quad') else box(l,b,r,t)
                    if p.intersects(line):break
                if (l+4<=x<=r-4 and b+4<=y<=t-4 and z-18<=H<=z+1
                        and not hasattr(o,'quad')):
                    top=H if top is None else max(top,H)
            else:
                if top is None:continue
                if top-q[2]<12 and delta<52:continue
                options.append((delta,d,e,top,key))
        for delta,d,e,top,key in sorted(options,key=lambda x:x[:2]):
            # Haitang 18 climbs to the seventh floor before returning to
            # street level. Place a defib at a verified interior pickup
            # instead of sealing a real corridor with a made-up closet.
            if s.chapter==14 and d<12000:key='defibrillator'
            if key in kept or any(abs(d-a['along'])<3200 for a in s.stores):continue
            x,y,z=_origin(e)
            f=_Frame(s,x,y,top,0)
            f.item(key,0,0,0,round(float(e.get('angles','0 0 0').split()[1])))
            f.store('interior',d)
            kept.add(key)
            self.used.append(box(x-32,y-32,x+32,y+32))
            if len(kept)>=2:break

    def seventh_floor(self):
        # Along the westbound 7F hall, after the bedroom. Keep both
        # returns clear of the door and the staircase route.
        s=self.s
        X,Y,Z=map(round,next(t['pos'] for t in s.tasks if t['act']=='room'))
        f=_Frame(s,X-552,Y+198,Z,1)
        d,delta,q=self.projection(f.pt(0,0))
        if delta>100 or abs(q[2]-Z)>1:raise ValueError('707 supplies not on the landing')
        f.model('table','interiors/table_folding',-19,0,1)
        f.box(-38,-44,0,0,44,32,HIDE)
        f.item('ammo',-17,19,32)
        f.item('defibrillator',-15,-19,32,11)
        f.light(4,-5,73,159,(65,61,44))
        f.store('interior',d)
        self.used.append(box(*f.rect(-41,-47,0,47)))

    def _bays(self):
        """Sample the actual wall faces, not a row of offsets from the route.
        The door may face straight out or along a narrow strip of frontage.
        Snapping is transverse to the door, so a return wall changes thickness
        by up to half a NAV cell to meet its host without leaving a slit.
        """
        for p,o in zip(self.walls,self.wall_data):
            l,b,z,r,t,H=o.b
            if (H<155 or min(r-l,t-b)<10 or hasattr(o,'quad') or o.owner or
                    o.group.startswith(('xd_','shelter','closure','garden','public_'))
                    or self.line.distance(p)>900):continue
            for k,(a,c) in enumerate(LAYERS):
                u=max(l*a+b*c,r*a+t*c)
                lo,hi=sorted((b*a-l*c,t*a-r*c))
                if hi-lo<212:continue
                mat=o.mats[(1,3,0,2)[k]].split('/')[-1]
                if mat in ('wr_pool','glazing','glass','so_blueglass'):continue
                if mat not in ('brick','stone','lv_limestone','so_pier','lv_clay',
                               'ws_brick','plaster','so_rib','so_foyer','ws_shed'):
                    mat='lv_limestone'
                # Full rear contact, a deeper back over an existing plinth,
                # or a side return. The two end bays clear the host corners.
                for side,depth in ((0,176),(0,210),(-1,128),(1,128)):
                    for v in range(int(lo+106+(hi-lo-212)%24/2),int(hi)-105,24):
                        w=v+76*side
                        f=self._snap(a*(u+depth)-c*w,c*(u+depth)+a*w,(k+side)%4)
                        gap=f.x*a+f.y*c-u
                        f.abut=(-176 if side else -gap,-gap if side<0 else -92,
                                gap if side>0 else 92,o.group,mat)
                        bay=self._bay(f)
                        if bay:yield bay

    def _bay(self,f):
        back,left,right,_,_=f.abut
        if not self._clear(f.rect(-122,-72,32,72),True):return
        if not self._clear(f.rect(0,-61,96,61),True):return
        rect=f.rect(back,left,21,right)
        footprint=box(*rect)
        if any(footprint.intersects(p) for p in self.entrances):return
        if self.s.chapter==11:
            # Keep the clinic exit sightline and its diagonal landing free.
            # Let the normal bay scorer choose another wall for the closet.
            throat=LineString([(-32,5831),(138,6256)])
            if footprint.distance(throat)<48:return
        # Measure from the leaf pivot plane, not the projected rain cap.
        # At 96 HU even a 56 HU outward swing leaves 40 HU to the route.
        if self.line.distance(box(*f.rect(back,left,0,right)))<96:return
        g=self.g
        x,y,X,Y=rect
        if x<=g.x or y<=g.y or X>=g.x+g.w*CELL or Y>=g.y+g.h*CELL:return
        if g.ht[g.rect(*rect)].min()<0:return
        pt=f.pt(67,0)
        d,distance,q=self.projection(pt)
        if d<1900 or d>self.limit-1600 or distance>790 or abs(q[2])>12:return
        if min(hypot(q[0]-x,q[1]-y) for x,y in (self.s.start,self.s.end))<935:return
        # The decorative shoulders of a wing may reach inside the broad
        # core setback. Keep the playable part outside, including its door.
        if len(self.keep.query(box(*f.rect(-112,-56,34,56)),'intersects')):return
        if len(self.motor.query(footprint,'intersects')):return
        if len(self.motor.query(box(*f.rect(0,-44,70,44)),'intersects')):return
        if len(self.low.query(box(x+.25,y+.25,X-.25,Y-.25),'intersects')):return
        if len(self.low.query(box(*f.rect(2,-61,96,61)),'intersects')):return
        # Sills, non-solid posts and facade skins can be deeper than the
        # bearing wall. Do not let them show through behind a rescued player.
        if len(self.trim.query(box(*f.rect(-164,-80,65,80)),'intersects')):return
        ray=LineString([pt[:2],q[:2]])
        if ray.distance(footprint)<24 or len(self.scenery.query(ray,'dwithin',19)):return
        # A straight branch to the route, on the same side of its fences.
        # Also catch below-grade basins, stair wells and car hulls.
        for a,b in np.linspace(pt[:2],q[:2],ceil(distance/14)+1):
            cell=g.coord(a,b)
            if not g.free[cell] or not 0<=g.ht[cell]<=12:return
        f.z=max(4,int(g.ht[g.rect(*f.rect(-143,-72,34,72))].max())+2)
        pad=box(*f.rect(16,-48,118,48))
        cost=abs(distance-196)*.38 + abs(back+176)*.4 + (12 if left!=-92 or right!=92 else 0)
        if len(self.apron.query(pad,'intersects')):cost-=42
        return cost,f,d,footprint

    def rescue(self):
        if self.s.chapter==15:return
        from . import rescue_bays
        if rescue_bays.populate(self,_closet):return
        # Keep the native three starts and a direct path back to the course.
        # Neither a fence, a parked car nor an empty grass verge is a host.
        goals=(.29,.69) if self.limit>=35000 else (.51,)
        bays=list(self._bays())
        for goal in goals:
            best=None
            for cost,f,d,footprint in bays:
                if any(p.distance(footprint)<1200 for p in self.used):continue
                if len(goals)>1 and (d<self.limit*.5)!=(goal<.5):continue
                score=cost+abs(d-goal*self.limit)*.042
                if any(f.abut[3]==r['host'] for r in self.s.rescues):score+=115
                if best is None or score<best[0]:best=score,f,d,footprint
            if best:
                _,f,d,footprint=best
                self.used.append(footprint)
                _closet(f,len(self.s.rescues),d)
        if not self.s.rescues:
            raise ValueError(f'chapter {self.s.chapter}: no reachable service bay')

    def provisions(self):
        s=self.s
        chapter=s.chapter
        count=max(1,min(7,round(self.limit/10800)))
        if chapter!=15:count=max(count,2)
        guns=('hunting_rifle','shotgun_chrome','rifle','rifle_ak47','autoshotgun',
              'sniper_military','rifle_desert','rifle','shotgun_spas','autoshotgun',
              'rifle_ak47','sniper_military','rifle','shotgun_spas','rifle')
        bombs=('pipe_bomb','molotov','vomitjar')
        rng=Random(8312+chapter)
        heal='defibrillator' if chapter in (3,4,7,9,12,14) else 'first_aid_kit'
        if any(heal in a['items'] for a in s.stores if a['kind']=='interior'):heal='pain_pills'
        armed=False
        ammo=False
        tool=ROAD_TOOLS[chapter-1]
        for j in range(count):
            station=self.limit*(j+.89+rng.uniform(-.16,.16))/(count+.75)
            # Supply the shared crossing, rather than only players who go
            # upstairs for the optional parcel in the old market.
            common=chapter==13 and j==1
            if common:station=15700
            # Recover after the theatre fight on the way to the dry pool.
            # A crate at the pool gate is already behind the first ambush.
            if (chapter,j)==(6,4):station=44950
            found=self.choose(station,245 if common else min(6800,self.limit*.5/count),'cache')
            if not found:continue
            f,d=found
            if any(abs(d-a['along'])<1150 for a in s.stores):continue
            if not ammo or j%2==0:
                keys=['ammo',('pain_pills','adrenaline')[(j//2+chapter)%2]]
                ammo=True
            else:keys=[bombs[(j//2+chapter)%3]]
            if j==count//2 and chapter!=15:
                keys=keys[:1]+[heal]
            elif len(keys)==1 and (chapter+j)%3==0:
                keys.append('pain_pills')
            # Keep the defibrillator on the long legs. These specific
            # secondary stops have a free spot beside a throwable and an
            # unobstructed approach from the travel lane. The foldout in
            # chapter 5 is the first open sightline after the blind bend.
            # A full kit here lets a downed party recover before the diner.
            if (chapter,j) in ((3,1),(5,1),(6,3),(14,3)):
                assert keys[0] in bombs and len(keys)<=2, (chapter,j,keys)
                keys=[keys[0],'first_aid_kit']
            # One patch-up before the alarm, a defibrillator after it.
            if chapter==4 and j==0:
                assert keys==['ammo','pain_pills']
                keys.append('first_aid_kit')
            if not armed and chapter!=15 and j>=(count-1)//2 and len(keys)<=2:
                if len(keys)==1:keys.append('adrenaline')
                keys.append(guns[chapter-1])
                armed=True
            _cache(f,d,keys,(chapter+3*j)%4,tool)
            tool=None


def install(s):
    """Attach native entities. See s.stores and s.rescues for the audit log."""
    old=s.group,s.tier
    s.group='resupply'
    s.tier=0
    s.stores=[]
    s.rescues=[]
    try:
        survey=_Survey(s)
        if s.chapter==1:survey.start()
        if s.chapter==14:survey.seventh_floor()
        survey.borrow()
        survey.rescue()
        survey.provisions()
        s.stores.sort(key=lambda a:a['along'])
    finally:
        s.group,s.tier=old
