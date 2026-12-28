"""A map-local script for each cut. Only evacuation and the finale use a HUD
continuously. The Director, checkpoints and rescue spawns belong to the game.
"""
from math import dist,hypot
from random import Random
from pathlib import Path
from .world import xy
from . import sector,cordon,closures,finale,stair_gates
from .planning import Graph
from source import output,HIDE,vec,collision_brush,quad_slices

# Reference controls, not arbitrary pixels. Radius is horizontal. Vertical
# tolerance is deliberately smaller than the distance between any two floors.
# Only 'pass' is a cartographic landmark. Walking onto one never gates play.
REQUIRED=frozenset(('switch','timer','confirm','escape','room','alarm','lock','aid','triage','parcel'))
# A crescendo can only be requested by a handful of noisy actions.
# An empty fourth argument gives no chapter announcement at a quiet crossing.
STORY={
 1:[((852.46,628.63,6),'校史馆前厅',214,'从东门北侧柱廊穿过前厅，往校友之家走'),
    (13,'行政楼南厅',0,'穿过校友之家，沿一楼走到南厅，按 E 送电开闸','switch',1)],
 2:[((911,392,6),'远望谷主馆一层',278,'从场地往南穿过主馆，去副馆'),
    ((900.917,308.708,6),'远望谷副馆内的博物馆',264,'从北侧更衣区进馆，沿训练池北岸去检修梯'),
    (15,'泳馆地下设备层',0,'按 E 排水，从设备层南口上楼','switch',1),
    ((919.79,249.96,5),'终南游泳馆池畔',266,'沿池边去南门')],
 3:[((708.8,433.6,5),'网安大楼会议中心',388,'沿内庭往西，报告厅在一层'),
    ((658.479,436.5,6),'会议中心 103 报告厅',232,'从东侧后门进，经过讲台，从南厅出楼')],
 4:[(4,'家属区北段',356,'过幼儿园后沿街向西，联防警报器在街角'),
    ('alarm','家属区联防警报',70,'冲到街角，按 E 关闭联防警报，打开小区出口','alarm'),
    ((356.6,112,6),'家属区A区11号楼门厅',236,'沿楼间小路往丁香走，门厅内有补给')],
 5:[(5,'丁香14号楼南厅',175,'穿过南厅往中庭走，北门被人锁上了'),
    (12,'丁香14号楼中庭',260,'穿过一层门厅，出北门往丁香餐厅走'),
    ('lock','丁香14号楼北门',90,'瞄准北门左侧的黄铜挂锁，开枪或用近战武器打断它','lock',1),
    (18,'丁香餐厅一层',278,'经过连续的打饭窗口，从北侧出餐厅')],
 6:[(3,'南操场东直道',396,'沿东侧跑道往北，从北门出场去大活'),
    ((85,583,6),'大活小剧场',240,'沿一层穿过剧场去东桥')],
 7:[((198,647,6),'A楼一层门厅',235,'从北门进，沿一楼东廊去B楼'),
    ((306,618,6),'B楼一层',244,'从一楼穿过B楼，往南走'),
    ((405,649,6),'C楼打印区',248,'打印台旁有投掷物，赶路可从B楼直接往南走')],
 8:[((394,551,6),'图书馆一层',263,'从 A 楼一层向东穿过 B 楼，南下进图书馆，穿过圆厅'),
    ((530.542,518.042,-120),'下沉广场',417,'沿圆厅东侧往北，进 E 楼西端的安全屋')],
 9:[((499,660,5),'D楼一层',230,'沿一楼向北去礼仪广场取稿'),
    (10,'礼仪广场展台取稿',0,'等队友靠近后按 E 取稿，警报响起后限时护送持稿人撤离','timer',1),
    (12,'E 楼一层西穿堂',0,'向钟楼方向突围，到 E 楼西穿堂按 E 接通回路','confirm'),
    (14,'南侧林道交稿',204,'持稿人靠近路边收件箱交稿，队友一起撤到林道','escape'),
    (16,'东穿堂',324,'向北穿过 E 楼东穿堂，右转进 F 楼西门'),
    ((665,652,6),'F 楼一层',281,'从 F 楼一层穿过，沿北侧道路进安全屋')],
 10:[((776.44,735.25,6),'信远楼南路口',268,'从路口往北进信远一区'),
    ((800.5,775,3),'信远一区内院',248,'从南门进，经过 111 教室外的走廊，穿内院去二区'),
    ((830.229,799.958,6),'信远二区一层',257,'从西门进，沿一层穿过二区去安全屋')],
 11:[((916,872,5),'竹园23号楼',516,'穿过信远内院，往竹园 23 号楼走，过停车带进校医院'),
     ('aid','校医院一楼西药房',78,'进南门右转，到西药房配药台带上救援药箱','aid'),
     ('triage','门诊楼外接应点',84,'从两张桌子间穿过侧门，经北门交到雨棚下的推床上','triage')],
 12:[((772.5,958,6),'竹园2号楼一层',260,'穿过一层，从西门出来沿竹园 2、3 号楼之间的路往南走'),
     ((665.292,870.292,6),'竹园餐厅窗口',238,'从东门进餐厅，沿一层打饭窗口往南走')],
 13:[(3,'老综穿堂',255,'从老综南门直穿中街'),
     (8,'老综北二楼快递站',165,'到老综北二楼取回寄给 707 的包裹，再去新综','parcel'),
     (15,'新综穿堂',276,'从老综往西，沿一楼穿过新综去南口')],
 14:[('ht707','海棠18号楼 707 左室',78,'进 707 左室带上肥嘟嘟','room'),
     ((339.417,847.646,6),'海棠18号楼西南电梯厅',238,'乘西南角电梯下楼，出西门往海棠餐厅走'),
     (16,'海棠餐厅就餐区',228,'餐厅在路北，赶路沿海棠7号楼和10号楼之间的路往西走')],
 15:[(6,'球场东侧',482,'穿过铁网开口，直接去西看台下的电台')]
}

def world(s,u,v,z):
    x,y=xy(u,v)
    return (x-s.campus_origin[0],y-s.campus_origin[1],z)

# Offsets from local controls. The final number is the face on the front of
# the panel (-x,+x,-y,+y), not a guessed compass heading for the player.
PANELS={(1,13):(423,45,1,2),(2,15):(82,-98,3,3),
 (9,10):(0,-46,3,0),
 (9,12):(-284,-48,1,1)}
def panel(s,task,n):
    k=task['sector']
    i=task['control']
    x,y,z=map(round,task['pos'])
    u,v,f,kind=PANELS[k,i]
    x+=u;y+=v
    a,b=((-1,0),(1,0),(0,-1),(0,1))[f]
    def rect(d,D,w,h,H):
        t=[[x+a*r-b*q,y+b*r+a*q] for r in [d,D] for q in [-w,w]]
        return (*map(min,zip(*t)),z+h,*map(max,zip(*t)),z+H)
    name='xd_call'+str(n)
    if kind==0:
        # The outdoor intercom has a plinth, a weather hood, rear access,
        # a speaker grille and a repeater lamp. Keep the landing walkable.
        s.box(*rect(-34,16,36,0,5),'stone',structural=True)
        s.box(*rect(-25,0,29,5,95),'iron',sides={2:'sh_breaker',0:'silver',1:'silver'},mode='fit',structural=True)
        s.box(*rect(-28,18,34,95,98),'silver',structural=True)
        s.box(*rect(-13,1,17,69,89),'iron',sides={3:'ed_louvre'},mode='fit')
        for sign in (-1,1):s.box(x+sign*24-2,y,z+8,x+sign*24+2,y+2,z+94,'silver')
    else:
        s.box(*rect(0,2,2,2,44),'iron').visual_only=True
        s.box(*rect(0,2,2,64,111),'silver').visual_only=True
    s.box(*rect(0,6,18,32,69),'iron',sides={5:'silver'}).visual_only=True
    s.box(*rect(0,8,20,69,71),'silver').visual_only=True
    s.box(*rect(3,7,10,71,74),'iron',sides={f:'tube'}).visual_only=True
    s.control('func_button',rect(6,9,16,34,66),name,'iron',
        [output('OnPressed','xd_story','RunScriptCode',f'Press({n})')],
        spawnflags=1025,wait=.7,sounds=0,locked_sound=0)
    s.boxes[-1].mats[f]='xdu/cp_panel'+str(kind)
    pos=x+9*a,y+9*b,z+50
    # The eastern face of the E-building pier has a projecting base.
    reach=56 if kind==1 else 48
    stand=(x+reach*a,y+reach*b,z)
    task.update(pos=stand,panel=pos,button=name)
    s.pools.append((x+36*a,y+36*b,z+84,(93,86,52),165))
    s.ent('env_sprite',x+10*a,y+10*b,z+73,targetname=name+'_light',
          model='sprites/glow01.vmt',rendermode=9,scale=.135,
          rendercolor='255 176 49',renderamt=195,spawnflags=0)
    s.ent('ambient_generic',*pos,targetname=name+'_click',message='buttons/arena_switch_press_01.wav',
          health=8,radius=685,spawnflags=48)

def set_tasks(s):
    from .chapters import CONNECTORS
    s.tasks=[]
    # Controls in STORY include the original incoming door. Only the two
    # outer doors survive. The controls between them are ordinary walkways.
    items=((key,start,row) for key,start in s.ch.segments()
           if key not in CONNECTORS for row in STORY[key])
    for n,(key,start,(i,label,radius,hint,*extra)) in enumerate(items):
        control=i
        act=extra[0] if extra else 'pass'
        if act in ('aid','triage'):
            from . import pharmacy
            pos=pharmacy.STAND if act=='aid' else pharmacy.FINISH
        elif act=='lock':
            from . import padlock
            pos=padlock.STAND
        elif act=='alarm':
            from .encounters import RESET
            pos=(RESET[0],RESET[1]+54,0)
        else:
            if isinstance(i,str):i=s.ch.route.index(i)+int(bool(s.ch.inlet))
            elif type(i)==int:i+=start-int(key!=1)
            pos=s.controls[i] if type(i)==int else world(s,*i)
        if act=='timer':
            from . import ceremony
            pos=ceremony.position(s)
            s.controls[i]=pos
        if act=='room':
            from . import dorm_photo
            u,v=s.cores['ht'][:2]
            pos=u+dorm_photo.CENTRES[0],v+dorm_photo.DOOR,dorm_photo.FLOOR
            s.controls[i]=pos
        row=dict(i=i,sector=key,control=control,label=label,radius=radius,hint=hint,
                 act=act,pos=pos,panel=None,wave=len(extra)>1)
        if not radius:panel(s,row,n)
        s.tasks.append(row)
    s.waypoints.extend((q['label'],*q['pos']) for q in s.tasks)


def sky(s):
    k=s.chapter
    if k<=3:name,rgb,d='c4m4_hdr','24 37 46',4390
    elif k<=12:name,rgb,d='night02_hdr','21 32 40',(3550 if k in (4,5,8,11) else 3920)
    # The seventh-floor balcony has its own long fog volume. On the
    # street, keep the adjoining residential blocks behind the mist.
    else:name,rgb,d='predawn02_hdr','24 38 47',3450 if k==14 else 4540
    return 'sky_l4d_'+name,rgb,d

def residents(s):
    a,b=s.start
    e=s.ent
    k=s.chapter
    s.spawn=s.incoming['spawns'] if s.incoming else [(a+i,b+j,18) for i in (-48,48) for j in (-38,38)]
    orient='0 %d 0'%(s.incoming['ports'][1][2] if s.incoming else 173)
    for loc,who in zip(s.spawn,['Nick','Rochelle','Coach','Ellis']):
        e('info_survivor_position',*loc,angles=orient,Order=1,SurvivorName=who)
    e('info_player_start',a,b,14,angles=orient)
    e('info_director',a,b,88,targetname='director')
    e('logic_script',a,b,110,targetname='xd_story',vscripts='relay_'+s.ch.name+'.nut')
    e('logic_timer',a,b,116,targetname='xd_clock',StartDisabled=0,RefireTime=.25,
       out=[output('OnTimer','xd_story','RunScriptCode','Step()')])
    e('info_target',a,b,64,targetname='xd_beacon',spawnflags=1)
    e('env_instructor_hint',a,b,60,targetname='xd_hint',hint_target='xd_beacon',hint_caption='集合',
      hint_icon_onscreen='icon_tip',hint_icon_offscreen='icon_direction',hint_color='255 216 128',
      hint_timeout=4,hint_range=340,hint_static=0,hint_forcecaption=1,hint_nooffscreen=1,hint_allow_nodraw_target=1)
    e('ambient_generic',a,b,67,message='buttons/button14.wav',health=5,radius=1620,spawnflags=49,targetname='xd_ping')
    skyname,rgb,d=sky(s)
    s.world.update(timeofday='0',skyname=skyname)
    e('env_tonemap_controller',a,b,135,targetname='xd_exposure')
    e('logic_auto',a,b,120,spawnflags=0,out=[
        output('OnMapSpawn','xd_exposure','SetAutoExposureMin','0.56'),
        output('OnMapSpawn','xd_exposure','SetAutoExposureMax','0.94'),
        output('OnMapSpawn','xd_exposure','SetBloomScale','0.32')])
    e('light_environment',a,b,789,angles='0 218 0',pitch=-34,
      _light='116 143 177 102',_ambient='80 101 132 74',_lightHDR='-1 -1 -1 1',_ambientHDR='-1 -1 -1 1',SunSpreadAngle=4)
    e('env_fog_controller',a+66,b,186,targetname='mist',fogstart=300,fogend=d,farz=35500,
      fogenable=1,fogcolor=rgb,fogcolor2=rgb,fogdir='1 0 0',fogblend=0,fogmaxdensity=.997,foglerptime=25,spawnflags=1)
    e('ambient_generic',a,b,68,message='ambient/ambience/streetwind01_loop.wav',
        health=2,radius=9999,spawnflags=1,targetname='xd_air')
    for j,t in enumerate(s.tasks):
        x,y,z=t['pos']
        if z<=-70:loop='underground_wet'
        elif z>600:loop='urb4b_topfloorwind'
        elif k==11 and t['act']=='aid':loop='medroomtone_amb'
        elif k==2 and j==0:loop='arena_tone'
        elif z>100:loop='flourescent_room'
        elif j%2:loop='underpass_bird' if k>12 else 'empty_street_wind'
        else:continue
        e('ambient_generic',x,y,z+80,message='ambient/ambience/crucial_'+loop+'_loop.wav',
           health=4,radius=768,spawnflags=0,targetname='xd_local'+str(j))
    if k in (13,14):
        t=next(t for t in s.tasks if t['act']==('parcel' if k==13 else 'room'))
        x,y,z=t['pos']
        e('ambient_generic',x-108,y+69,z+64,message='physics/metal/metal_box_impact_hard1.wav',
          health=7,radius=920,spawnflags=48,targetname='xd_knock')
    if k==9:timed(s)

def alarm_mounts(s):
    """Find finished metalwork after the clock surround has been fitted.

    Positions refer to real upper edges, not the approximate site centre.
    Each origin is just above a solid visual surface and slightly inboard.
    """
    # The last blast follows the lectern. The clock and two D wings
    # must remain fixed to the surveyed skyline as the venue changes.
    px,py,pz=world(s,535,673,204)
    tx,ty,tz=next(t['pos'] for t in s.tasks if t['act']=='timer')
    deck=[b for b in s.boxes if b.group=='d']
    def single(name,possibilities):
        items=list(possibilities)
        if len(items)!=1:
            raise ValueError(f'Clock effect anchor {name}: expected one match, found {len(items)}')
        return items[0]
    # The low metal rim touches the broad projecting box with the dials.
    dial=single('dial',(b.b for b in deck if b.mats[3]=='xdu/ed_glass'
                     and b.b[3]-b.b[0]>380 and b.b[2]>1300 and b.b[5]-b.b[2]<290))
    rim=single('rim',(b.b for b in deck if b.mats[5]=='xdu/silver'
                    and abs(b.b[5]-dial[2])<12 and b.b[0]<=dial[0] and b.b[3]>=dial[3]
                    and b.b[4]>=dial[4] and b.b[1]<=dial[1]))
    # The plaza-facing D wings use different coping profiles.
    west=single('west',(b.b for b in deck if b.mats[5]=='xdu/silver'
                   and b.b[3]-b.b[0]>850 and 28<=b.b[4]-b.b[1]<90
                   and 620<b.b[5]<1000 and 230<px-b.b[3]<640 and 320<py-b.b[4]<640))
    east=single('east',(b.b for b in deck if b.mats[5]=='xdu/stone'
                   and b.b[3]-b.b[0]>850 and b.b[4]-b.b[1]>880
                   and 620<b.b[5]<1000 and 230<b.b[0]-px<640 and 320<py-b.b[4]<640))
    cap=single('console',(b.b for b in s.boxes if b.mats[5]=='xdu/silver'
                   and b.b[0]<tx<b.b[3] and 46<b.b[3]-b.b[0]<95
                   and 5<ty-b.b[4]<90 and 78<b.b[5]-tz<120 and b.b[4]-b.b[1]>=32))
    return [(rim[3]-64,rim[4]-5,rim[5]+3),
            (east[0]+61,east[4]-6,east[5]+3),
            (west[3]-78,west[4]-6,west[5]+3),
            ((cap[0]+cap[3])//2,cap[4]-8,cap[5]+3)]


def alarm_effects(s):
    if s.chapter!=9:return
    for j,q in enumerate(alarm_mounts(s)):
        s.ent('env_explosion',*q,targetname='xd_boom'+str(j),iMagnitude=175,iRadiusOverride=1,spawnflags=1)
        s.ent('info_particle_system',*q,targetname='xd_smoulder'+str(j),effect_name='fire_medium_01' if j==0 else 'smoke_medium_01',start_active=0)


def timed(s):
    # Visual game effects only. The failure path is the cooperative wipe,
    # with native chapter reload and normal checkpoint inventory handling.
    e=s.ent
    x,y,z=next(t['pos'] for t in s.tasks if t['act']=='timer')
    from . import watch
    watch.install(s,(x,y,z+104))
    e('ambient_generic',x,y,z+117,message='level/timer_bell.wav',health=6,radius=1400,spawnflags=49,targetname='xd_bell')
    e('ambient_generic',x,y,z+117,message='ambient/alarms/klaxon1.wav',health=8,radius=1700,spawnflags=49,targetname='xd_warning')
    e('ambient_generic',x,y,z+117,message='ambient/explosions/explode_2.wav',health=9,radius=2000,spawnflags=49,targetname='xd_roll')
    e('env_shake',x,y,z+120,targetname='xd_rumble',amplitude=7,frequency=158,duration=1.8,
      radius=15000,spawnflags=5)
    e('env_fade',x,y,z+115,targetname='xd_ember',duration=.42,holdtime=.1,renderamt=100,rendercolor='255 158 65',spawnflags=1)
    from . import clock_cut
    clock_cut.install(s)
    for task in s.tasks:
        if task['act'] not in ('timer','confirm','escape'):continue
        u,v,w=task['pos']
        e('light_dynamic',u,v,w+95,targetname='xd_red',rendercolor='255 65 23',_light='255 65 23 177',brightness=3,
          distance=310,style=0,spawnflags=2,angles='0 0 0',_inner_cone=0,_cone=0)
    e('logic_auto',x,y,z+109,spawnflags=0,out=[output('OnMapSpawn','xd_red','TurnOff')])
    e('logic_timer',x,y,z+110,targetname='xd_blink',StartDisabled=1,RefireTime=1.62,
       out=[output('OnTimer','xd_red','TurnOn'),output('OnTimer','xd_red','TurnOff','',.42)])

def game_config(s):
    cfg={}
    if s.incoming:cfg['start_bounds']=s.incoming['inside']
    if s.outgoing:
        cfg.update(end=s.end,end_bounds=s.outgoing['inside'],approach=s.outgoing['approach'])
    else:
        x,y,z=s.scavenge['radio']
        bay,entry=s.scavenge['boarding']
        cfg.update(escape=s.end,escape_bounds=bay[:2]+bay[3:5],
                   escape_entry=entry[:2]+entry[3:5],finale=(x,y-42),finale_radius=6050)
    return cfg

def nav(s,path=None,size=0,more=()):
    import navmesh
    blocks=[b for o in s.boxes if collision_brush(o) and o.b[5]>96 and not getattr(o,'base',False)
            and not getattr(o,'nav_skip',False) for b in quad_slices(o)]
    def inspect(d):
        return {k:d[k] for k in 'rects elevations retained_ground links root grid costs ids floors all_links ends ground grade joints targets flow flags'.split() if k in d}
    goals=[q['pos'] for q in s.tasks]+list(more)
    return navmesh.generate(path,size,s.bounds,blocks,s.start,goals,
        upper=[f for f in s.upper if stair_gates.accessible(f)],
        campaign=game_config(s),terrain=s,inspect=inspect)

def plan_course(s,q=None):
    g=Graph(nav(s) if q is None else q)
    s.target=s.end if s.outgoing else game_config(s)['finale']
    pts=[s.start,*(t['pos'] for t in s.tasks),s.target]
    if s.outgoing is None:pts.append(s.end)
    from . import direct,commons
    commons.prefer_walks(s,g)
    walk,anchors,legs,snaps=direct.walk(s,g,pts)
    s.course=walk
    s.anchors=anchors
    s.distances=[round(sum(dist(p,r) for p,r in zip(walk[l:h],walk[l+1:h+1]))) for l,h in zip(anchors,anchors[1:])]
    s.snaps=snaps
    s.path_hu=sum(s.distances)
    return g

def assemble(index,r,stores=True,marks=True):
    s=sector.sector(index,r,locked=False)
    from . import promenades
    promenades.install(s)
    cordon.install(s)
    closures.install(s)
    cordon.trim_coils(s)
    if s.chapter==15:finale.install(s)
    if s.chapter==9:
        from . import ceremony
        ceremony.install(s)
    if s.chapter==14:
        from . import lift_logic
        lift_logic.install(s)
    if s.chapter==11:
        from . import pharmacy
        pharmacy.install(s)
    set_tasks(s)
    residents(s)
    from . import easter_wings,firstinterior,errands
    from . import street_seams,venue_seams,home_seams,lane_gate,academic_seams
    firstinterior.install(s)
    venue_seams.install(s)
    academic_seams.install(s)
    home_seams.install(s)
    from . import wallcraft,wall_reveals
    wallcraft.install(s)
    wall_reveals.install(s)
    from . import fixture_seams
    fixture_seams.install(s)
    street_seams.install(s)
    easter_wings.install(s)
    errands.install(s)
    lane_gate.install(s)
    from . import switchgear,barrier_details
    switchgear.install(s)
    barrier_details.install(s)
    from . import gate_posts
    gate_posts.install(s)
    from . import guideboards
    guideboards.plinth(s)
    from . import door_seams,model_seams
    model_seams.install(s)
    from . import ground_litter
    ground_litter.install(s)
    from . import indoor_depth,sports_depth,exterior_depth
    indoor_depth.install(s)
    from . import classroom_depth
    classroom_depth.install(s)
    sports_depth.install(s)
    exterior_depth.install(s)
    from . import dispatch,room707_depth,kitchen_depth,refuge,swim_depth
    refuge.install(s)
    from . import shelter_depth
    shelter_depth.install(s)
    swim_depth.install(s)
    from . import stair_trim
    stair_trim.install(s)
    from . import outdoor_pool
    outdoor_pool.install(s)
    dispatch.install(s)
    room707_depth.install(s)
    from . import landing
    landing.install(s)
    kitchen_depth.install(s)
    from . import close_scenery
    close_scenery.install(s)
    from . import neighborhood
    neighborhood.install(s)
    from . import arc_front
    arc_front.install(s)
    from . import lakeside
    lakeside.install(s)
    from . import arrival_detail
    arrival_detail.install(s)
    from . import dial_depth
    dial_depth.install(s)
    alarm_effects(s)
    from . import concourse
    concourse.install(s)
    from . import field_depth
    field_depth.install(s)
    from . import verge,west_detail
    verge.install(s)
    from . import g_detail,clinic_floors
    g_detail.install(s)
    clinic_floors.install(s)
    from . import clinic_wait,entry_mats
    clinic_wait.install(s)
    entry_mats.install(s)
    from . import office_floors
    office_floors.install(s)
    from . import emergency_kit
    emergency_kit.install(s)
    west_detail.install(s)
    from . import reading_detail
    reading_detail.install(s)
    from . import library_walk
    library_walk.install(s)
    from . import shop_depth
    shop_depth.install(s)
    from . import zhuyuan_detail
    zhuyuan_detail.install(s)
    from . import forum_detail,field_rooms
    forum_detail.install(s)
    field_rooms.install(s)
    from . import turf,court_verge,campus_pipes,service_carts
    turf.install(s)
    court_verge.install(s)
    campus_pipes.install(s)
    from . import road_depth
    road_depth.install(s)
    service_carts.install(s)
    from . import gate_apron,wing_doors
    gate_apron.install(s)
    wing_doors.install(s)
    from . import rim_depth
    rim_depth.install(s)
    from . import encounters
    encounters.install(s)
    from . import thresholds
    thresholds.install(s)
    from . import campus_identity
    campus_identity.install(s)
    from . import academic_landmarks
    academic_landmarks.install(s)
    from . import campus_passages
    campus_passages.install(s)
    from . import hall_layout
    hall_layout.install(s)
    from . import campus_stage
    campus_stage.install(s)
    from . import living_interior
    living_interior.install(s)
    from . import ht_passage
    ht_passage.install(s)
    from . import south707
    south707.install(s)
    stair_gates.install(s)
    if stores:
        plan_course(s)
        from . import resupply
        resupply.install(s)
        model_seams.supplies(s)
    door_seams.install(s)
    from . import sidewalk
    sidewalk.install(s)
    # F's upper furniture must steer the playable route without moving
    # outdoor supply tables or rescue closets on the earlier timer leg.
    academic_seams.computer_desks(s)
    g=plan_course(s)
    if marks:
        from . import wayfinding
        wayfinding.design(s,g)
    if s.chapter==9:
        # Fit the narrow dispatch case to the outside of the existing bend.
        # It must not move supplies or alter route selection in the E wing.
        # The exported NAV is regenerated with its real lid and trunk solids.
        from . import courier
        courier.station(s)
    from . import mission_focus
    mission_focus.install(s)
    if marks:
        from . import interior_doors,frontages,hall_life,academic_way
        interior_doors.install(s)
        frontages.install(s)
        hall_life.install(s)
        academic_way.install(s)
        from . import south_landmarks,living_landmarks
        south_landmarks.install(s)
        living_landmarks.install(s)
        from . import south_estate,elevations
        south_estate.install(s)
        elevations.install(s)
        from . import arcade_depth
        arcade_depth.install(s)
        from . import door_joinery,entry_works
        entry_works.install(s)
        door_joinery.install(s)
    if stores:
        from . import room_finds
        room_finds.install(s)
        from . import vehicle_finds
        vehicle_finds.install(s)
        from . import side_visits
        side_visits.install(s)
    from . import fencework
    fencework.install(s)
    from . import horizon
    horizon.install(s,index.a)
    from . import distant_trim
    distant_trim.install(s)
    if marks:
        from . import windows,fittings
        windows.install(s)
        fittings.install(s)
        from . import room_finish
        room_finish.install(s)
        from . import canopy_contacts
        canopy_contacts.install(s)
        from . import weathering
        weathering.install(s)
        from . import floor_teaching, floor_housing, floor_dining
        floor_teaching.install(s)
        floor_housing.install(s)
        floor_dining.install(s)
        from . import tower_view
        tower_view.install(s)
        stair_gates.install(s)
    from .reframe import centre
    centre(s)
    return s

