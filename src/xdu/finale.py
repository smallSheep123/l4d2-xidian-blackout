"""North track, west terraces and courts. Thirteen real native gas cans.

The field is reused as a failed evacuation depot. Temporary equipment and
vehicles are campaign dressing only and do not change the underlying atlas.
"""
from source import output,HIDE
from random import Random
from .world import xy
from .incident import dress
from .cordon import mark
from .fixtures import rod

# Reference heights are the walking surfaces, not the can origins.
HOMES=[
 ('西直道沙袋旁',22,894,5),
 ('南侧分诊篷北边的沙袋旁',47.5,886,6),
 ('主席台顶的长桌后',2.07,920.8,192),
 ('南看台第二组台阶',4,876.54,99),
 ('北看台末排',4,971.86,99),
 ('北侧医疗通道',46.3,939,6),
 ('计时台上层',88,940,149),
 ('东门外勤通道',115,897,3),
 ('北弯道转运车旁',42,976,5),
 ('南弯道器材架旁',72.75,865.5,5),
 ('网球场北门内',26,823,4),
 ('篮球场北门内的桶架旁',80,822,4),
 ('东侧器械区',103,959,3)
]
def sector_xy(s,u,v):
    x,y=xy(u,v);ox,oy=s.campus_origin
    return (x-ox,y-oy)

def config(s):
    def pos(u,v,z):return (*sector_xy(s,u,v),z)
    x,y=sector_xy(s,33,904)
    a,b=s.end
    # Foot positions. Keep the old lamp apron at the entrance, then extend
    # around all four sides of the actual truck. The east track fence runs
    # at b-48. Its field side must not count as boarding through the wire.
    bay=(a-112,b-34,-8,a+544,b+336,192)
    # Both brushes include the old beacon, so the NAV grid can round the
    # edges inward without leaving a seam between escape areas.
    approach=(a-112,b-96,-8,a+112,b+96,192)
    return dict(radio=(x-202,y+58,61),generator=(x,y,7),nozzle=(x+4,y-60,62),
        truck=(a+305,b+145,2),truck_yaw=87,boarding=(bay,approach),
        rally=(a+136,b+93,92),
        cans=[pos(u,v,z+22) for label,u,v,z in HOMES],
        labels=[label for label,u,v,z in HOMES],
        tanks=[pos(67,969,18),pos(79,849,16),pos(114,892,13),pos(16,965,18)],
        need=len(HOMES),pour=2.0,respawn=26,gate=pos(6,987,3),
        limits=(*sector_xy(s,-8,705),*sector_xy(s,132,1005)))

def deck(s):
    # A temporary two-way camera scaffold on the outer straight. Both end
    # stairs let a carrier descend without jumping or throwing the can.
    x,y=sector_xy(s,88,940)
    s.pave(x-157,y-364,4,x+157,y+364,149,'iron',sides={5:'deck'})
    # Side elevation of the camera scaffold. Keep the upright and brace
    # ends against the skirt rather than stretching a shop door along it.
    for sign in (-1,1):
        dx=x+sign*159
        for i in range(7):
            start=y-360+i*120
            rod(s,(dx,start,6),(dx,start,148),3.35,'wr_zinc',5)
            if i<6:
                z,Z=(15,136) if i%2 else (136,15)
                rod(s,(dx,start,z),(dx,start+120,Z),2.64,'silver',5)
        for z in (10,143):
            rod(s,(dx,y-361,z),(dx,y+361,z),3.17,'wr_zinc',5)
    for k in (-1,1):
        for j in range(12):
            a,b=sorted([y+k*(364+j*31),y+k*(395+j*31)])
            s.pave(x-101,a,4,x+101,b,137-12*j,'iron',sides={5:'ws_nose'})
        for sign in (-1,1):
            a=x+sign*108
            rod(s,(a,y+364*k,189),(a,y+736*k,45),2.9,'silver',5)
            for j in range(0,13,3):
                b=y+(364+j*31)*k;z=149-j*12
                s.box(a-3,b-3,max(5,z-14),a+3,b+3,z+40,'silver',structural=True)
            b=y+k*361
            a,A=sorted([x+sign*103,x+sign*157])
            s.box(a,b-3,149,A,b+3,192,'iron',structural=True)
    for k in (-1,1):
        a=x+k*154
        s.box(a-5,y-364,149,a+5,y+364,197,HIDE,structural=True)
        for v in range(-360,361,120):
            s.box(a-3,y+v-3,149,a+3,y+v+3,197,'iron')
        for h in (175,195):
            rod(s,(a,y-364,h),(a,y+364,h),2.4,'silver',5)
    dress(s,'woodstack',x-79,y-134,149,8,variant=5)
    dress(s,'waterrack',x+85,y+167,149,-8)
    s.pools.append((x,y,260,(124,85,47),420))

def outpost(s):
    cfg=s.scavenge
    def at(u,v):return sector_xy(s,u,v)
    def asset(key,u,v,z,r=0,variant=1):
        dress(s,key,*at(u,v),z,r,variant=variant)
    # Leave the goals and the white lane markings visible across the centre.
    # Stagger neighbouring shelters so the view across the pitch opens and
    # closes. All four couriers have room to pass through the lit aisle.
    for i,(u,v,yaw) in enumerate([(39,939,0),(52.5,938,180),(38,876,90),
                        (56,882,90),(65.9,914,0),(58.3,917,180),(65.9,924.5,0)]):
        x,y=at(u,v)
        dress(s,'trauma',x,y,6,yaw)
        tint=[(78,96,83),(60,83,97),(144,75,31)][i%3]
        s.pools.append((x,y,95,tint,278))
        if yaw%180:
            dress(s,'medbed',x+12,y+184,7,yaw)
            dress(s,'bodybag',x-73,y-172,7,7,variant=2)
        else:
            dress(s,'medbed',x-183,y-44,7,yaw)
            dress(s,'bodybag',x+178,y+59,7,83,variant=3)
    for j,(u,v,z,ang) in enumerate([(15.5,933,5,15),(25,965,5,115),(47.6,976,5,88),
                                   (82,911,5,190),(70,868,5,136),(45,856,5,35)]):
        asset('supplyhumvee',u,v,z,ang)
        asset('bodybag',u+3.75,v-1,z+1,ang-15,j%5+1)
    for j,(u,v,z,ang) in enumerate([(18.8,895,5,12),(23,896.4,5,90),(45,883,6,90),
                            (54,946,6,70),(48,945,6,70),(62,889,6,65),
                            (51,919,6,8),(52,921.1,6,8),(35,915,6,75),(73,924,6,0),
                            (84,894,5,6),(75,958,6,90),(78.5,957.6,6,73),
                            (27,925,6,16),(61,857,5,126),(20,876,5,42)]):
        asset('sandbags' if j%2 else 'sandbags2',u,v,z,ang)
    for j,(u,v,z) in enumerate([(37.2,907.7,6),(20,892,5),(43,942.7,6),(63,894,6),
            (67,865,5),(60,898,6),(86,884,5),(79,919,5),(101,962.5,4),
            (102.86,962.5,4),(25,820.7,4),(30,819,4),(80,825,4),(82.06,825,4),
            (110,896,3),(55,979,5),(85,963,5),(41,973,5),(14,867,5)]):
        key='hurdles' if (u,v)==(67,865) else 'woodstack' if j%3 else 'waterrack'
        load={2:2,5:2,7:4,8:5,10:3,13:4,14:4,17:3}.get(j,1)
        asset(key,u,v,z,j*94,variant=load)
    # The track slab ends at grid X=112. Carry its 3 HU threshold through
    # the east service gate, under the can, without a step down at the latch.
    x,y=at(115,897)
    s.pave(x-144,y-53,0,x+62,y+53,3,'iron',sides={5:'deck'})
    # Partition the depot into short flanking lanes. Keep broad, alternate
    # entrances. No long invisible wall across the sports field.
    for j,(a,b,k) in enumerate([
        ((26,928),(43,928),'rail'),((43,928),(44,939),'net'),
        ((54,964),(76,968),'wire'),((70,947),(72,961),'net'),
        ((35,891),(55,893),'wire'),((55,893),(56,905),'rail'),
        ((71,887),(78,883),'rail'),((78,883),(85,866),'wire'),
        ((67,907),(74,908),'net'),((47,923),(58,924),'rail'),
        ((32,863),(43,868),'wire'),((13,951),(23,951),'rail'),
        ((84,935),(84,944),'rail'),((96,920),(107,923),'net')]):
        mark(s,at(*a),at(*b),k,j+81,z=5)
    deck(s)
    x,y,z=cfg['generator']
    # West-side aid point. Leave space directly south for pouring fuel.
    for k in (-1,1):dress(s,'sandbags',x+k*226,y-129,6,0)
    for u in (x-82,x+81):dress(s,'sandbags2',u,y+155,6,90)
    # Three supply stops around the service trailer. A folding table is 87
    # long on local Y, 36 wide and 29.94 high. Only its top stops a bullet.
    # Keep the central approach south of the filler clear for can carriers.
    # Each item has a tabletop XY offset, model origin above the top and yaw.
    s.final_stores=[]
    def table(dx,dy,yaw,items):
        u,v=x+dx,y+dy
        w,d=(43,18) if yaw else (18,43)
        s.prop('folding','models/props_interiors/table_folding.mdl',u,v,6,yaw)
        s.box(u-w,v-d,32,u+w,v+d,36,HIDE,structural=True)
        for kind,a,b,h,turn in items:
            s.final_stores.append((kind,u+a,v+b,36+h,turn))
    # No rescue closets during the finale. Leave a native defibrillator
    # by the radio where a teammate can get it without crossing the field.
    from .resupply import ITEMS
    table(-344,64,0,[
        ('first_aid_kit',-4,-24,6.5,12),('defibrillator',3,23,ITEMS['defibrillator'][0],193),
        ('adrenaline',2,-2,4.75,78)])
    table(-249,-282,90,[
        ('first_aid_kit',-25,-4,6.5,102),('first_aid_kit',26,1,6.5,269),
        ('vomitjar',0,-4,2.25,8)])
    # Widen the corner where runners peel off towards the upper deck.
    # The 137 HU aisle lets one player bring a can past a teammate
    # collecting a rifle. Move both tables, all four pickups and the
    # clamped light together. Keep the sandbag sight breaks intact.
    stand_x,stand_y=219,40
    table(stand_x,stand_y,90,[('rifle',-26,-3,2.25,5),('pistol_magnum',23,3,1.25,346)])
    table(stand_x+91,stand_y,90,[('ammo',-21,7,1.25,0),('autoshotgun',8,-4,1.25,7)])
    for du,dv,angle in ((-359,100,180),(-210,-267,90),(stand_x+40,stand_y+15,90)):
        u,v=x+du,y+dv
        s.box(u-3,v-3,36,u+3,v+3,39,'iron').visual_only=True
        rod(s,(u,v,39),(u,v,91),1.3,'silver',5)
        dress(s,'lampbox',u,v,91,angle)
        s.pools.append((u,v,91,(102,116,106),165))
    s.pools.extend([(x,y,122,(176,125,66),488),(x-175,y-80,105,(109,87,66),220)])
    s.pools.extend([(*at(u,v),108,(92,89,73),238) for u,v in
                    [(26,823),(80,822),(42,976),(103,959),(115,897),(71.5,867),(22,894),(47.5,886)]])
    x,y,z=cfg['radio']
    s.box(x-34,y+18,6,x+34,y+37,108,'iron')
    s.box(x-40,y+13,88,x+40,y+38,93,'silver')
    s.box(x-16,y+12,95,x+16,y+15,100,'tube')
    # The floodlit gate leads to the truck. Crossing the gate alone is not
    # enough. The truck and the original green lamp share one muster area.
    x,y,z=cfg['gate']
    for c in (-1,1):
        u=x+c*180
        dress(s,'block',u,y,3,90)
        s.box(u-5,y-4,50,u+5,y+4,56,'iron')
        s.box(u-2,y-2,56,u+2,y+2,136,'silver')
        s.box(u-24,y-2,131,u+24,y+2,135,'iron')
        for b in (-13,13):dress(s,'lampbox',u+b,y-2,133,90)
        s.pools.append((u,y-48,130,(132,156,141),305))
    from .chapters import EXIT
    a,b=at(*EXIT)
    dress(s,'supplyhumvee',*cfg['truck'],cfg['truck_yaw'])
    dress(s,'sandbags2',a-240,b+40,0,87)
    dress(s,'waterrack',a-232,b+107,0,-5)
    s.pools.extend([(a,b,120,(45,106,88),403),(a+423,b+143,49,(147,54,26),189)])

def install(s):
    assert s.chapter==15
    old=s.group,s.tier
    s.group='finale';s.tier=0
    cfg=s.scavenge=config(s)
    outpost(s)
    e=s.ent
    # Native use target. This is the only source of credit for a gas can.
    x,y,z=cfg['generator']
    s.box(x-36,y-54,6,x+39,y+85,86,HIDE,structural=True)
    for target,tail in (('xd_generator',''),('xd_filler','_fillup')):
        e('prop_dynamic',x,y,z,model='models/props_vehicles/radio_generator'+tail+'.mdl',
          targetname=target,angles='0 0 0',solid=0,spawnflags=0,glowstate=0,
          glowrange=0,glowcolor='240 188 92',disableshadows=1)
    # Stock co-op scavenge progress display counts completed nozzle uses.
    # Leave the 13-can logic under the map's control, including recoveries.
    e('game_scavenge_progress_display',*cfg['radio'],targetname='xd_progress',max=cfg['need'])
    e('point_prop_use_target',*cfg['nozzle'],targetname='xd_fuel_port',nozzle='xd_filler',
      spawnflags=1,angles='0 0 0',out=[output('OnUseFinished','xd_story','RunScriptCode','FuelDone()')])
    for j,q in enumerate(cfg['tanks']):
        e('info_zombie_spawn',*q,population='river_docks_trap',offer_tank=1,
          angles='0 90 0',targetname='xd_fuel_tank'+str(j))
    # Move these to a sampled walkable lane for each scripted attack.
    for j,population in enumerate(('male_clown','charger')):
        e('info_zombie_spawn',*cfg['tanks'][j],population=population,AttackOnSpawn=1,
          angles='0 90 0',targetname='xd_field_'+population)
    for i,(x,y,z) in enumerate(cfg['cans']):
        name='xd_can_'+str(i)
        # Spawn the same scavenge object as the mall finale. The emitter,
        # not an arbitrary physics prop, owns the untouched white contour.
        e('weapon_scavenge_item_spawn',x,y,z,targetname=name,angles=f'0 {i*47} 0',
          model='models/props_junk/gascan001a.mdl',skin=0,body=0,spawnflags=2,
          disableshadows=1,solid=0,glowstate=0)
        e('point_template',x,y,z,targetname='xd_refill'+str(i),Template01=name,spawnflags=2)
        # The loose weapon owns its only contour, at every distance.
        s.waypoints.append((cfg['labels'][i],x,y,z-22))
    a,b,c=cfg['radio']
    e('trigger_finale',a,b,-140,model='models/props_unique/generator_switch_01.mdl',
      type=4,UseDelay=0,angles='0 270 0',targetname='xd_radio',VersusTravelCompletion=.18,
      out=[output('UseStart','xd_story','RunScriptCode','Called()',0,1),
           output('FinaleStart','xd_story','RunScriptCode','Depart()',0,1),
           output('FinaleEscapeStarted','xd_story','RunScriptCode','Depart()',0,1)])
    for kind,u,v,h,turn in s.final_stores:
        q=dict(spawnflags=2,count=4 if kind in ('rifle','autoshotgun') else 1,
               angles=f'0 {turn} 90',solid=6)
        if kind=='defibrillator':
            from .resupply import ITEMS
            q['angles']=f'0 {turn} {ITEMS[kind][1]}'
        if kind=='ammo':
            q.update(model='models/props_unique/spawn_apartment/coffeeammo.mdl',angles='0 0 0',count=12)
        e('weapon_'+kind+'_spawn',u,v,h,**q)
    a,b=s.end
    for name,bounds in zip(('xd_rescue','xd_rescue_entry'),cfg['boarding']):
        s.control('trigger_multiple',bounds,name,'tools/toolstrigger',
                  [output('OnEntireTeamStartTouch','xd_story','RunScriptCode','Finish()')],
                  wait=1,StartDisabled=1,spawnflags=1,entireteam=2,allowincap=0)
    from . import last_bus
    last_bus.install(s)
    e('env_outtro_stats',a,b,88,targetname='xd_stats')
    e('env_fade',a,b,86,targetname='xd_black',duration=1.3,holdtime=1.5,renderamt=255,rendercolor='0 0 0',spawnflags=0)
    e('env_sprite',a,b,110,targetname='xd_clear',model='sprites/glow01.vmt',rendermode=9,
      rendercolor='100 237 148',renderamt=230,scale=.6,spawnflags=0)
    s.group,s.tier=old
    return cfg

