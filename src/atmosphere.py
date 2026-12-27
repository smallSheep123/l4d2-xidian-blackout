"""Local visual and sound cues. The stock dependencies are engine references only."""
from source import output
import math
import random


def _room_lights(s):
    """Light actual ceiling fixtures. A few rooms have lost their main tube."""
    rng = random.Random(482)
    warm = ((73,59,37),(66,52,36),(61,55,42))
    work = ((50,65,73),(57,69,65),(47,59,68))
    for b in s.boxes:
        l, t, z, r, u, h = b.b
        if b.mats[0] != 'xdu/tube' or z not in (174,176,386):
            continue
        x, y = (l+r)//2, (t+u)//2
        room = next((k for k,X,Y,w,d in s.buildings
                     if abs(X-x)<w//2 and abs(Y-y)<d//2), None)
        if room is None:
            continue
        if rng.random() < (0.12 if z == 386 else 0.20):
            # The lamp housing remains visible even where the tube is dead.
            b.mats[:] = ['xdu/iron']*6
            continue
        color = rng.choice(warm if room in ('lib','admin','ht','dx','zy','mus','act') else work)
        radius = 380 if z == 386 else 294 if room == 'sport' else 341
        s.pools.append((x,y,z-25,color,radius))


def _planks(s, key, x, y, w, side, direction, rng):
    # Follow the two bays of the existing ground-floor window material.
    # A few damaged boards remain, with no second window frame in front.
    if key in ('sport','lib','mus','admin','hall') or rng.random() > .23:
        return
    a = w//2
    centre = 101 + round((a-101)*.75)
    shifts = (-46,46) if a>=760 and rng.random()<.57 else (0,)
    for shift in shifts:
        variant = rng.randint(1,5)
        offset = (2.18,1.16,1.25,1.32,1.16)[variant-1]
        model = f'models/props_buildables/plank_barricade01_dmg0{variant}.mdl'
        s.prop('board',model,x+direction*(centre+shift),y+(10+offset)*side,
               rng.randint(24,33),90 if side>0 else 270)


def dress(s):
    rng=random.Random(7433)
    s.world.update(timeofday='0',skyname=['sky_l4d_c4m4_hdr','sky_l4d_night02_hdr','sky_l4d_night02_hdr','sky_l4d_predawn02_hdr'][s.chapter])
    s.ent('env_tonemap_controller',*s.start,135,targetname='xd_exposure')
    s.ent('logic_auto',*s.start,120,spawnflags=0,out=[
        output('OnMapSpawn','xd_exposure','SetAutoExposureMin','0.56'),
        output('OnMapSpawn','xd_exposure','SetAutoExposureMax','0.91'),
        output('OnMapSpawn','xd_exposure','SetBloomScale','0.38')])
    s.pools=[]
    import arena
    if hasattr(s,"group"):s.group="@stands"
    arena.dress(s)
    if hasattr(s,"group"):s.group="@atmosphere"
    _room_lights(s)
    def lamp(x,y,z,rgb,reach):s.pools.append((x,y,z,rgb,reach))
    def decal(x,y,z,k):s.ent('infodecal',x,y,z,texture='decals/'+k)
    # Paving changes height between the grass, roads, platforms and interiors.
    paving=[b.b for b in s.boxes if b.b[2]==0 and 0<b.b[5]<=6]
    def ground(x,y):
        return max((z for l,b,_,r,t,z in paving if l<=x<=r and b<=y<=t),default=0)
    papers = ('dirt02','shelldebris','decalstain001a')
    for j,(key,x,y,w,d) in enumerate(s.buildings):
        # What is left of the makeshift barricades after the entrances were breached.
        for side in [-1,1]:
            face=y+d//2*side
            tint=(106,43,17) if (j+side+s.chapter)%4==0 else (46,68,70)
            lamp(x,face+83*side,125,tint,368 if key in ('lib','admin','d','sport') else 312)
            for a in [-1,1]:
                _planks(s,key,x,face,w,side,a,rng)
                if rng.random()<.45:
                    decal(x+a*rng.randrange(195,w//2-105),face+11*side,rng.randint(28,115),
                          rng.choice(['decalstain006a','decalstain012a','drainage_stain_03','drainage_stain_05']))
            xx, yy = x+rng.randint(-165,165), face+side*rng.randrange(72,164)
            decal(xx,yy,ground(xx,yy)+1,rng.choice(('dirt02','decalstain001a','debris_tile001a',*papers)))
        for direction in [-1,1]:
            lamp(x+direction*(w//2-265),y,114,(36,45,43),236)
            if key in ('g','e','admin'):
                lamp(x+direction*(w//2+87),y,166,(58,78,86),305)
        if key in ('admin','hall','xy1','hospital','dc','zcant','dx','zy','lib'):
            decal(x+65,y+134,7,rng.choice(papers))
            if key in ('hospital','dc','admin','xy1'):
                decal(x-31,y-108,7,rng.choice(('bloodstain_001','bloodstain_002')))
            if key in ('admin','lib','hall','xy1'):
                s.prop('filebox','models/props/cs_militia/newspaperstack01.mdl',x-110,y+116,6,9+j)
        if key in ('admin','d','g','dc','hospital','sport','hall','act','mus','dx','zy','ht'):
            a=x-226
            b=y-d//2-190
            cover = key in ('dc','hospital','admin','dx')
            name = 'sandbags_line2' if cover else 'police_barrier001_128_reference'
            s.prop('sandbag' if cover else 'barrier','models/props_fortifications/'+name+'.mdl',
                   a,b,ground(a,b),90 if cover else 78+j%17)
            if cover:
                s.box(a-69,b-14,ground(a,b),a+69,b+14,ground(a,b)+43,'tools/toolsnodraw')
            elif key in ('act','zy','ht','hall'):
                lamp(a,b,48,(81,30,14),180)
            decal(a-36,b-64,ground(a-36,b-64)+1,rng.choice(('shelldebris','dirt02','debris_concrete001a')))
            if key in ('dc','hospital'):
                for i in range(3 if key=='hospital' else 1):
                    u,v = a-161,b-61*i
                    z=ground(u,v)+(1.4,5.3,6.4)[i]
                    s.prop('bag','models/props_misc/bodybag_0%d/bodybag_0%d.mdl'%(i+1,i+1),u,v,z,12+i*5)
        lamp(x,y,141,(46,52,41),346)
    for p in s.props:
        x,y,z=p['origin']
        if p['kind']=='lamp' and rng.random()<.82:
            y+=round(99*math.cos(math.radians(p['yaw'])))
            lamp(x,y,z+150,(90,62,36),440)
    for x,y in [s.start,s.end,s.escape]:
        lamp(x,y,139,(85,60,33),481)
    # Only one flickering dynamic light per map. The remaining pools are baked.
    x,y=s.active[0]['goals'][0]['pos'][:2]
    s.ent('light_dynamic',x,y,132,targetname='xd_fault',_light='226 64 23 128',brightness=3,
          distance=236,style=0,spawnflags=2,angles='0 0 0',_inner_cone=0,_cone=0)
    s.ent('logic_timer',x+20,y,132,targetname='xd_faultcycle',StartDisabled=0,UseRandomTime=1,
          LowerRandomBound=2.7,UpperRandomBound=8.4,RefireTime=5.6,
          out=[output('OnTimer','xd_fault','TurnOn'),output('OnTimer','xd_fault','TurnOff','',.16),
               output('OnTimer','xd_fault','TurnOn','',.29),output('OnTimer','xd_fault','TurnOff','',.57)])

