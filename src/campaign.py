"""Four campaign maps sharing one coordinate system. No global director mutations."""
from pathlib import Path
from source import output
import json
CHAPTERS=['东门失联','最后一场比赛','空频','北线末班车']
MAPS=['xd_signal','xd_signal2','xd_signal3','xd_signal4']
# Consecutive pairs form one action. Codes ending in ^ use the exterior stairs.
PLAN=[
 ('东门突破','admin1 eastRd g3F gNorth xySouth xy23'),
 ('信远穿插','xyPass xy14 xyCorner f4F e2 eSouth'),
 ('网安大楼突围','eBridge southRd hall3 hallEast eastLawn eastYard'),
 ('场馆遭遇战','sportDeck sport sportS mus1 swimHall hallS'),
 ('丁香围攻','southX southW diningE dxc4 dx4F dormSW'),
 ('南区转移','service3 clinicE community2 communityE communityN safeS'),
 ('湖畔穿插','linkS dxNorth fieldE treeS south act3'),
 ('书库攻防','lakeBridge a2 b3F libraryW bookBridge lib3F'),
 ('广场尸潮','c3 aud d^ fm plaza plazaWalk'),
 ('竹园巷战','dc1 zcant^ hospital3 bamboo23 zy5F bambooN'),
 ('北门封锁','north zc2 hc4 ht707 treeN poolE'),
 ('北操场决战','west pool poolN trackS track trackN')]
# Each stage has a single noisy crossing. The crossing is a cue to the Director.
# The forward route stays open throughout the event.
FRONTS={
 'g3F':'楼梯间有动静，下楼向北突围。',
 'xyCorner':'楼外有尸群，穿过求真路进 F 楼。',
 'hall3':'报告厅外有尸群，从东翼撤出。',
 'sport':'哨声引来了尸群，从南看台下方撤向副馆。',
 'diningE':'餐厅入口被围了，沿窗口往里走。',
 'community2':'楼后有尸群，掩护队友去东路口。',
 'fieldE':'桥头有尸群，向梧桐大道转移。',
 'b3F':'教室外有尸群，沿侧廊撤向图书馆。',
 'fm':'广播把它们引来了，掩护队友下楼。',
 'hospital3':'门诊外有尸群，向竹园的门洞转移。',
 'hc4':'餐厅外有尸群，向海棠 18 号楼转移。',
 'trackS':'跑道两侧有动静，往北清出一条路。'}
MODES=['前压','侧袭','尸潮','穿插','合围','强攻']

# X and Y use the campus plan grid. Optional Z is an absolute deck height in HU.
PATHS={
 'eastRd':('东门临时地道',857,580,-192), 'gNorth':('G 楼北侧路口',822,666),
 'xySouth':('信远Ⅱ区南门外',855,702), 'xyPass':('信远两区之间',797,748),
 'xyCorner':('信远Ⅰ区南门外',697,704), 'eSouth':('E 楼南侧空地',697,545),
 'eBridge':('东区廊桥',673,522,144), 'southRd':('内环南路网安楼路口',678,483),
 'hallEast':('网安大楼东侧',770,410), 'eastLawn':('网安大楼东北草坪',810,447),
 'eastYard':('体育馆西北角',862,454),
 'sportN':('体育馆北门外',896,404), 
 'hallS':('网安大楼南路口',675,270),
 'southX':('南区地下卸货通道',539,270,-192), 'southW':('丁香东路口',414,270),
 'diningE':('丁香餐厅东侧',352,335), 'dormSW':('丁香公寓西南路口',235,175),
 'clinicE':('南社区西侧路口',198,95), 'communityE':('南社区东路口',417,95),
 'communityN':('南社区东北角',460,145), 'safeS':('丁香东南转角',460,196),
 'linkS':('丁香东侧街口',417,270), 'dxNorth':('外环南路丁香段',340,372),
 'fieldE':('外环南路临时栈桥',232,372,144), 'treeS':('梧桐大道南段',145,395),
 'south':('南操场',76,445), 'lakeBridge':('湖畔廊桥',80,608,120),
 'libraryW':('图书馆西侧',318,547), 'bookBridge':('藏书廊桥面',392,486,192),
 'plaza':('礼仪广场',515,718), 'plazaWalk':('礼仪广场北步道',534,754),
 'houde':('厚德路竹园段',675,813), 'bambooRd':('竹园餐厅北侧',736,888),
 'bambooN':('竹园北路口',651,971), 'north':('北门',538,975),
 'treeN':('梧桐大道北段',145,813), 'poolE':('游泳池东南角检票台',145,715,120),
 'west':('西门',28,699), 'pool':('游泳池',74,745), 'poolN':('泳池北侧',72,793),
 'trackS':('北操场南端',74,837), 'track':('北操场中场',75,889),
 'trackN':('北操场北端',74,936),
}

def routes(s,xy):
    import upstairs
    rooms={p[0]:p[1:] for p in s.waypoints}
    targets={}
    def add(code,label,point,second=None):
        x,y,z=point
        targets[code]=(label,list(point),list(second or (x+64,y,z)))
    for code,(label,x,y,*z) in PATHS.items():
        add(code,label,(*xy(x,y),z[0] if z else 6))
    add('xy14','信远Ⅰ区 111 教室',(*rooms['信远Ⅰ区111教室'],6),(4480,6088,6))
    add('swimHall','终南游泳馆池畔',(*rooms['终南游泳馆 · 池畔'],17))
    add('bamboo23','竹园23号楼门前',(*rooms['竹园23号楼 · 门前'],6))
    add('fm','D 楼北侧广播台',(*rooms['启动广播'],6))
    add('aud','D 楼中心大教室',(*rooms['报告厅中间过道'],6),(*xy(535,623),6))
    add('sportDeck','远望谷北看台补给处',(9480,-2144,160))
    add('g3F','G 楼三层走廊',rooms['G 楼3层走道'])
    add('b3F','B 楼三层阶梯教室',rooms['B 楼3层走道'])
    add('dx4F','丁香14号楼四层连廊',rooms['丁香公寓4层走道'])
    add('ht707','海棠18号楼 707 左室',(-4442,10237,1246),(-4378,10237,1246))
    lx,ly,lz=rooms['图书馆3层走道']
    add('lib3F','图书馆三层西军电文库',(lx-416,ly,lz))
    add('f4F','F 楼四层走廊',rooms['F 楼4层走道'])
    add('zy5F','竹园2号楼五层走廊',rooms['竹园公寓5层走道'])
    signs={tuple(k.rsplit('_',2)[1:]):v[0] for k,v in s.styles.items() if k.startswith('room_')}
    for key,x,y,*_ in s.buildings:
        title=s.styles['name_'+key][0]
        name=title.split(' · ')[0].replace('楼 Ⅰ 区','Ⅰ区').replace('楼 Ⅱ 区','Ⅱ区')
        if key=='mus':
            add('sportS','远望谷副馆训练场',(x+668,y+180,8))
            add('mus1','副馆博物馆通信厅',(x-311,y-249,6))
        if key=='sport':
            add(key,'远望谷体育馆中场',(x,y,8))
        if key in upstairs.PROGRAMS:
            px,py,pz=rooms[title+'二层大厅']
            # A west-side rendezvous keeps D's stair descent inside the radio objective.
            point=(px-320 if key=='d' else px,py,pz)
            add(key+'^',name+'二层'+upstairs.PROGRAMS[key][0],point,(px+288,py-44,pz))
        for n in range(1,5):
            door=rooms.get(title+'房间'+str(n))
            if not door:continue
            # Stand inside the room, away from the shared corridor. E has shallower rooms.
            px,py=door
            depth=80 if key=='e' else 112
            purpose=signs[key,str(100+n)]
            if purpose.endswith('宿舍'):purpose='宿舍'
            # A destination's room number needs a documented contemporary use.
            # Give other goals physical cues that players can actually see.
            known={'admin1':'办公楼一层西南侧','xy23':'信远Ⅱ区一层西北侧',
                   'e2':'E 楼一层东侧','hall3':'网安大楼内 · 会议中心 103 报告厅','dxc4':'丁香餐厅就餐区',
                   'service3':'临时维修间','community2':'南社区住宅楼一层','act3':'大活Ⅱ区 103 双创办公室',
                   'a2':'A 楼 102 教室','c3':'C 楼 103 自助打印区','dc1':'老综一层过道南侧',
                   'hospital3':'校医院一层西北侧','zc2':'新综一层过道南侧','hc4':'海棠餐厅就餐区'}
            add(key+str(n),known.get(key+str(n),f'{name}一层{purpose}'),
                (px,py+depth*(1 if n>2 else -1),6),(px,py,6))
    for i,(title,codes) in enumerate(PLAN):
        story='沿路通过，遇到尸群时掩护队伍继续前进。'
        operations=[]
        for j,code in enumerate(codes.split()):
            label,point,nearby=targets[code]
            mode=((0,1,2,3,4,5),(1,3,5,0,4,2),(0,5,4,3,1,2))[i%3][j]
            operations.append(dict(label=label,pos=point,second=nearby,mode=mode,
                                   kind=MODES[mode],code=code,radius=105 if code=='ht707' else 290 if code in PATHS and point[2]==6 else 155))
        assert len(operations)==6 and sum(g['code'] in FRONTS for g in operations)==1
        s.route.append(dict(title=title,story=story,chapter=i//3+1,goals=operations))

def setup(s,xy,finale,escape):
    import checkpoints
    routes(s,xy)
    chapter=s.chapter
    s.active=s.route[chapter*3:chapter*3+3]
    checkpoints.add(s,chapter)
    s.navconfig=checkpoints.route(chapter,finale,escape)
    s.end=checkpoints.APPROACH[chapter] if chapter<3 else finale
    s.escape=escape
    s.waypoints.append(('本章出口',*s.end))
    for stage in s.active:
        for item in stage['goals']:
            for key in ('pos','second'):
                x,y,z=item[key]
                s.waypoints.append((item['label']+key,x,y,z if abs(z)>10 else 0))
    e=s.ent
    x,y=s.start
    e('logic_script',x,y,110,targetname='xd_story',vscripts='relay_'+MAPS[chapter]+'.nut')
    e('logic_timer',x,y,116,targetname='xd_clock',StartDisabled=0,RefireTime=.25,
      out=[output('OnTimer','xd_story','RunScriptCode','Step()')])
    e('info_target',x,y,64,targetname='xd_beacon',spawnflags=1)
    e('env_instructor_hint',x,y,60,targetname='xd_hint',hint_target='xd_beacon',hint_caption='推进',
      hint_icon_onscreen='icon_tip',hint_icon_offscreen='icon_direction',hint_color='255 200 65',
      hint_timeout=11,hint_range=0,hint_static=0,hint_forcecaption=1,hint_nooffscreen=0,hint_allow_nodraw_target=1)
    e('ambient_generic',x,y,60,targetname='xd_ping',message='buttons/button14.wav',health=8,radius=2000,spawnflags=49)
    if chapter==1:
        ax,ay=xy(895,361)
        e('ambient_generic',ax,ay-360,177,targetname='xd_whistle',message='level/timer_bell.wav',
          health=7,radius=1750,spawnflags=48)
        e('light_dynamic',ax,ay-421,209,targetname='xd_buzzer',_light='255 61 14 178',brightness=4,
          distance=535,style=0,spawnflags=2,angles='0 0 0',_inner_cone=0,_cone=0)
        e('logic_auto',ax,ay,122,spawnflags=0,out=[output('OnMapSpawn','xd_buzzer','TurnOff')])
    # Only entity references are packaged. Reposition before each spawn.
    for j in range(4):
        e('info_zombie_spawn',x,y,28,targetname='xd_spawn'+str(j),population='default',angles='0 0 0')
    e('ambient_generic',x,y,68,message='ambient/ambience/streetwind01_loop.wav',
        health=3,radius=9999,spawnflags=1,targetname='xd_air')
    # Hand-placed resupply sites. Search a clear verge near each meeting point
    # and keep doors, stairs and the destination itself passable.
    for i,stage in enumerate(s.active):
        a,b,z=stage['goals'][2]['pos']
        def vacant(u,v):
            for o in s.boxes:
                l,d,q,r,t,h=o.b
                if l-156<u<r+156 and d-96<v<t+96 and q<122 and h>10:return False
            return all(abs(u-X)>207 or abs(v-Y)>127 for _,X,Y,*_ in s.waypoints)
        views=[(a+dx,b+dy) for d in (224,353,495,623,735,883,1047,1232)
               for dx,dy in [(0,d),(0,-d),(-d,0),(d,0),(d,d),(-d,-d),(d,-d),(-d,d)]]
        u,v=next((u,v) for u,v in views if vacant(u,v))
        base=max((o.b[5] for o in s.boxes if o.b[0]<=u<=o.b[3] and o.b[1]<=v<=o.b[4] and o.b[5]<=10),default=0)
        for dx,dy,w,h,mat in [(-56,8,124,36,'wood'),(60,-9,92,28,'iron')]:
            s.box(u+dx-w//2,v+dy-31,base,u+dx+w//2,v+dy+31,base+h,mat)
            s.box(u+dx-w//2-2,v+dy-33,base+h,u+dx+w//2+2,v+dy+33,base+h+3,'silver')
        s.gallery_lights.append((u,v,78,(74,49,24),184))
        supplies=('first_aid_kit','first_aid_kit','pain_pills' if i!=2 else 'first_aid_kit',
                  'ammo',['molotov','pipe_bomb','vomitjar'][(i+chapter)%3],'adrenaline')
        for k,(kind,(dx,dy,dz,angle)) in enumerate(zip(supplies,
                [(-98,9,47,73),(-54,15,47,109),(-21,-5,47,35),(48,-7,33,0),(88,-14,41,27),(90,10,40,54)])):
            q={'spawnflags':2,'count':1,'angles':f'0 {angle} 90','solid':0}
            if kind=='ammo':q.update(model='models/props_unique/spawn_apartment/coffeeammo.mdl',angles='0 0 0')
            e('weapon_'+kind+'_spawn',u+dx,v+dy,base+dz,**q)
    if chapter!=3:return
    import scavenge
    scavenge.add(s)
    # The release switch starts below the sealed world and is placed when all signals are back.
    a,b=finale
    e('trigger_finale',a,b,-140,model='models/props_unique/generator_switch_01.mdl',
      type=2,UseDelay=0,angles='0 270 0',targetname='xd_radio',VersusTravelCompletion=.2,
      out=[output('UseStart','xd_story','RunScriptCode','Called()',0,1),
           output('FinaleStart','xd_story','RunScriptCode','Depart()',0,1),
           output('FinaleEscapeStarted','xd_story','RunScriptCode','Depart()',0,1)])
    s.box(a-34,b+18,0,a+34,b+37,108,'iron')
    s.styles['station']=('西北门联络点','RADIO')
    s.box(a-76,b+25,108,a+76,b+31,148,'iron',sides={2:'station',3:'station'},mode='fit')
    for i,kind in enumerate(['first_aid_kit']*4+['ammo','rifle','vomitjar','adrenaline']):
        q=dict(spawnflags=2,count=4 if i==5 else 1,angles='0 30 90')
        if i==4:q.update(model='models/props_unique/spawn_apartment/coffeeammo.mdl',angles='0 0 0')
        e('weapon_'+kind+'_spawn',a-138+40*i,b-116,18,**q)
    a,b=escape
    s.waypoints.append(('西北门撤离',a,b))
    s.control('trigger_multiple',(a-112,b-96,0,a+112,b+96,138),'xd_rescue','tools/toolstrigger',
              [output('OnEntireTeamStartTouch','xd_story','RunScriptCode','Finish()','0',1)],
              wait=1,StartDisabled=1,spawnflags=1,entireteam=2,allowincap=0)
    e('env_outtro_stats',a,b,88,targetname='xd_stats')
    e('env_fade',a,b,86,targetname='xd_black',duration=2,holdtime=7,renderamt=255,rendercolor='0 0 0',spawnflags=0)

def script(s):
    def v(p):return 'Vector('+','.join(map(str,p))+')'
    def quote(value):return json.dumps(value,ensure_ascii=False)
    lines=['chapter <- '+str(s.chapter),'departure <- '+v([*s.start,6]),'exitPoint <- '+v([*s.end,6]),'platform <- '+v([*s.escape,6]),'jobs <- [']
    for stage in s.active:
        for item in stage['goals']:
            row=[quote(item['label']),v(item['pos']),v(item['second']),str(item['mode']),str(item['radius']),
                 quote(stage['title']),quote(''),quote(item['code'])]
            lines.append('    ['+', '.join(row)+'],')
    lines.append(']')
    fronts=[[j,FRONTS[g['code']]] for j,g in enumerate([g for stage in s.active for g in stage['goals']]) if g['code'] in FRONTS]
    assert [j//6 for j,*_ in fronts]==[0,1,2]
    lines.append('fronts <- '+json.dumps(fronts,ensure_ascii=False))
    import scavenge
    lines.extend(scavenge.script(s,v))
    # At least two approaches per arena, with preference for corners and the far side of cover.
    import math
    lines.append('lanes <- [')
    for stage in s.active:
        for goal in stage['goals']:
            x,y,z=goal['pos']
            opts=[]
            boxes=[o.b for o in s.boxes if o.b[2]<85 and o.b[5]>16 and o.b[0]<x+2000 and o.b[3]>x-2000 and o.b[1]<y+2000 and o.b[4]>y-2000]
            for j in range(16):
                angle=math.tau*j/16
                for radius in [925,1120,1340,1510,780]:
                    a=x+round(math.cos(angle)*radius)
                    b=y+round(math.sin(angle)*radius)
                    if abs(a)>11890 or abs(b)>12470:continue
                    if any(l-46<a<r+46 and bottom-46<b<t+46 for l,bottom,_,r,t,_ in boxes):continue
                    opts.append(v((a,b,12)))
                    break
            if z<0:
                opts=[v((x+step,y+wing,z+8)) for step,wing in [(-596,66),(596,-66),(-524,-53),(524,53)]]+opts
            if z>206:
                for floor in s.upper:
                    l,d,r,t=floor['bounds']
                    if not (l<x<r and d<y<t):continue
                    # Use verified landings on this and neighbouring levels.
                    if abs(floor['z']-z)>416 or floor['z'] in (154,206):continue
                    for sx,sy,dx,dy,w,n,run,rise in floor['stairs']:
                        a=sx+dx*(n*run+75)
                        opts.insert(0,v((a,sy,floor['z']+7)))
            assert len(opts)>=5,goal
            lines.append('    ['+', '.join(opts)+'],')
    lines.append(']')
    import nearby
    lines.extend(nearby.write(s))
    return '\n'.join(lines)+'\n'+Path(__file__).with_name('signal.nut').read_text(encoding='utf8')

