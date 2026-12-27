// This scope belongs to a map's logic_script. Nothing is installed globally.
index <- 0
last <- Time()
hudTime <- 0.0
hintTime <- 0.0
panicTime <- 0.0
heardUpstairs <- false
seed <- 0
exitState <- 0
radioReady <- false
holdLeft <- 60.0
fuelCount <- 0
fuelCheck <- 0.0
fuelShort <- -1.0
fuelHint <- -1
fuelRest <- {}
fuelCarried <- false
fuelLive <- 0
target <- jobs[0][1]
printed <- false
nextRush <- 0.0
nextSpawn <- 0.0
reserve <- 0
sequence <- 0
breather <- 0.0
burstEnd <- 0.0
lastLane <- null
laneUntil <- 0.0
alarmSeen <- 0.0
hudOk <- true
lastMessage <- -100.0
modes <- ["前压","侧袭","尸潮","穿插","合围","强攻"]
score <- {Fields={route={slot=2,flags=1536,dataval=" "},counter={slot=3,flags=1600,dataval=" "}}}
function Sound() { EntFire("xd_ping","PlaySound") }
function Cue(pos) {
    target=pos
    local point = Entities.FindByName(null,"xd_beacon")
    if(point!=null) point.SetOrigin(pos + Vector(0,0,41))
    EntFire("xd_hint","EndHint")
    EntFire("xd_hint","ShowHint","",0.12)
    hintTime=Time()+11.5
    hudTime=0.0
}
function CallWave(){
    if(Time()<panicTime) return
    panicTime=Time()+RandomFloat(98.0,136.0)
    alarmSeen=panicTime
    reserve=0
    breather=Time()+38.0
    EntFire("director","ForcePanicEvent")
    printl("[XD] director horde "+index)
}
function MarkGoal(){
    EntFire("xd_hint","EndHint")
    if(index>=jobs.len()) return
    local goal=jobs[index]
    local arrow=Entities.FindByName(null,"xd_hint")
    if(arrow!=null) arrow.__KeyValueFromString("hint_caption",goal[0])
    Cue(goal[1])
    local label=goal[0]
    if(goal[7]=="ht707") label+="，从北翼电梯或西侧连廊上七楼，进门左转"
    if(goal[1].z<0) label+="，沿路中间的楼梯下地道"
    if(goal[1].z>206 && goal[7]!="ht707") label+="，从楼侧上二层，再走内梯"
    if(goal[1].z==206 || goal[1].z==154) label+="，从楼侧上二层"
    if(goal[7]=="sportDeck") label+="，走球场北侧楼梯"
    ClientPrint(null,3,"前往 "+label)
    lastMessage=Time()
}
// A crossing starts once per team. The survivors can run out of it
// immediately. Never block advancement on director state or a kill feed.
function Crossing(team){
    foreach(row in fronts){
        if(row[0]!=index)continue
        local safeToCall=Time()>=breather && Time()>=panicTime
        foreach(h in team) if(h.IsIncapacitated())safeToCall=false
        local p=null
        while((p=Entities.FindByClassname(p,"player"))!=null)
            if(!p.IsSurvivor() && !p.IsDead() && p.GetZombieType()==8)safeToCall=false
        if(safeToCall)CallWave()
        ClientPrint(null,3,row[1])
        printl("[XD] crossing "+index+" "+jobs[index][7])
    }
}
function NextPlace(){
    if(index%6==0){
        local fog=[5050,4050,3450,4550]
        EntFire("mist","SetEndDist",fog[(chapter+index/6)%4].tostring())
        EntFire("mist","StartFogTransition","",0.1)
    }
    MarkGoal()
}
// The start landmark is at the room centre. The end marker is 400 HU
// east of the next room. Include the swing and shutter on the east side.
function InShelter(v){
    if(chapter>0 && (v-departure).Length2D()<510) return true
    if(chapter<3 && (v-exitPoint+Vector(400,0,0)).Length2D()<510) return true
    return false
}
function HiddenFrom(h,v){
    // A turn of the head must not reveal a common materialising in a
    // doorway. Require solid cover at knee and head height, even behind us.
    local eye=h.EyePosition()
    foreach(height in [15,61]){
        local trace={start=eye,end=v+Vector(0,0,height),ignore=h,mask=1}
        TraceLine(trace)
        if(!("hit" in trace) || !trace.hit) return false
        if(("startsolid" in trace) && trace.startsolid) return false
        if(("fraction" in trace) && trace.fraction>0.98) return false
    }
    return true
}
function Attack(now,team,focus){
    // Native car alarms set panicTime independently. Do not layer a
    // scripted group on top of the Director's response.
    if(panicTime>alarmSeen){
        alarmSeen=panicTime
        breather=now+34.0
        reserve=0
    }
    if(now<breather || now<nextSpawn) return
    local outside=false
    foreach(h in team){
        if(!IsPlayerABot(h) && !InShelter(h.GetOrigin()) &&
           (chapter!=0 || index>0 || (h.GetOrigin()-departure).Length2D()>420)) outside=true
        if(h.IsIncapacitated()){
            reserve=0
            breather=now+12.0
            return
        }
    }
    if(!outside) return
    if(now>=burstEnd) reserve=0
    if(reserve==0 && now<nextRush) return
    nextSpawn=now+1.0
    local pop=0
    local closeCount=0
    local it=null
    while((it=Entities.FindByClassname(it,"player"))!=null){
        if(!it.IsSurvivor() && !it.IsDead() && it.GetZombieType()==8){
            reserve=0
            breather=now+9.0
            return
        }
    }
    it=null
    while((it=Entities.FindByClassname(it,"infected"))!=null){
        pop++
        foreach(h in team){
            if((it.GetOrigin()-h.GetOrigin()).Length()<920){closeCount++;break}
        }
        if(closeCount>=10 || pop>=30){
            reserve=0
            breather=now+RandomFloat(10.0,17.0)
            return
        }
    }
    if(pop>=30 || (reserve==0 && now<nextRush)) return
    local mode=jobs[focus][3]
    if(reserve==0){
        // Local contacts fill lulls. Ordinary objective markers do not
        // summon mobs. Leave the native population and specials untouched.
        nextRush=now+RandomFloat(28.0,46.0)
        reserve=[5,6,9,4,7,8][mode]+RandomInt(0,2)
        burstEnd=now+8.0
        seed=RandomInt(0,15)
    }
    local candidates=lanes[focus]
    local choice=null
    local best=0.0
    local first=seed
    if(mode==4 || mode==1) first+=(sequence/3)%2*(candidates.len()/2)
    if(mode==3) first+=sequence*3
    for(local k=0;k<candidates.len();k++){
        local v=candidates[(k+first)%candidates.len()]
        if(InShelter(v)) continue
        if(lastLane!=null && (lastLane-v).Length()<120 && now<laneUntil) continue
        local nearest=5000.0
        local exposed=false
        foreach(h in team){
            local delta=v-h.GetOrigin()
            local d=delta.Length()
            if(d<nearest) nearest=d
            if(d<(v.z>200 ? 340 : 595) || !HiddenFrom(h,v)){exposed=true; break}
        }
        if(exposed || nearest>2450) continue
        local weight=1.0/(nearest+55*k)
        if(weight>best){best=weight; choice=v}
    }
    if(choice==null){
        reserve=0
        nextRush=now+RandomFloat(8.0,14.0)
        return
    }
    local name="xd_spawn"+(sequence%4)
    local spawner=Entities.FindByName(null,name)
    if(spawner==null) return
    spawner.SetOrigin(choice)
    EntFire(name,"SpawnZombie")
    lastLane=choice
    laneUntil=now+1.5
    reserve--
    nextSpawn=now+RandomFloat(0.45,0.88)
    sequence++
    if(sequence==1 || sequence%30==0) printl("[XD] flanks "+sequence+" living "+pop)
}
function OpenExit() {
    if(exitState!=0 || index!=jobs.len()) return
    exitState=1
    printl("[XD] exit open after "+index+" places")
    if(chapter<3) {
        EntFire("xd_seal","Open")
        // The shutter winds into the hood. Clear the raised slab above the roof.
        EntFire("xd_seal","Kill","",0.84)
        ClientPrint(null,3,"门开了，跟着白箭头走。最后一个进来的人关门。")
    } else {
        local radio=Entities.FindByName(null,"xd_radio")
        if(radio!=null) radio.SetOrigin(exitPoint+Vector(0,0,46))
        ClientPrint(null,3,"去北操场，用电台呼叫救援。")
    }
    local marker=Entities.FindByName(null,"xd_hint")
    if(marker!=null) marker.__KeyValueFromString("hint_caption",chapter<3?"到红门集合":"呼叫救援")
    Cue(exitPoint)
    Sound()
}
function Called(){
    if(exitState!=1) return
    exitState=2
    ClientPrint(null,3,"再按一次电台确认呼叫，守住北操场。")
    printl("[XD] finale started")
}
function FuelCue(key,pos,text){
    if(fuelHint==key && (pos-target).Length()<90 && Time()<hintTime) return
    fuelHint=key
    local marker=Entities.FindByName(null,"xd_hint")
    if(marker!=null) marker.__KeyValueFromString("hint_caption",text)
    Cue(pos)
}
function FuelDone(){
    // Only the native point_prop_use_target OnUseFinished awards a can.
    // Pickup, release, interrupted pouring and a destroyed can never count.
    if(chapter!=3 || exitState!=2 || !radioReady || fuelCount>=fuelNeed) return
    fuelCount++
    fuelCheck=Time()+0.5
    fuelShort=-1.0
    Sound()
    ClientPrint(null,3,"发电机加油 "+fuelCount+" / "+fuelNeed)
    printl("[XD] fuel poured "+fuelCount+"/"+fuelNeed)
    if(fuelCount==3){
        EntFire("xd_fuel_tank","SpawnZombie")
        ClientPrint(null,3,"南边跑道有坦克！")
        printl("[XD] tank requested")
    }
    if(fuelCount==fuelNeed){
        EntFire("xd_filler","StopGlowing")
        EntFire("xd_fuel_port","Kill")
        FuelCue(-2,exitPoint,"掩护电台")
        if(holdLeft<=0) Board()
    }
}
function CheckFuel(now,humans){
    if(now<fuelCheck || fuelCount>=fuelNeed) return
    fuelCheck=now+1.0
    local available=[]
    local cans=[]
    local carried=0
    local can=null
    local best=100000.0
    local guide=null
    // A dropped can may be recreated with a different targetname. Count
    // physical cans and carried weapons, not the number of surviving names.
    while((can=Entities.FindByClassname(can,"weapon_gascan"))!=null){
        local pos=can.GetOrigin()
        local id=can.GetEntityIndex()
        local holder=NetProps.GetPropEntity(can,"m_hOwnerEntity")
        if(holder!=null){
            carried++
            if(id in fuelRest) delete fuelRest[id]
            continue
        }
        local d=pos-exitPoint
        if(d.x < -1230 || d.x > 1230 || d.y < -3120 || d.y > 680 || pos.z < -32 || pos.z > 154){
            // A loose can outside the track is no longer a usable resource.
            can.Kill()
            printl("[XD] loose can outside track")
            continue
        }
        local nearHome=false
        foreach(home in fuelHomes) if((home-pos).Length2D()<80) nearHome=true
        if(!(id in fuelRest) || (fuelRest[id][0]-pos).Length()>48){
            fuelRest[id] <- [pos,now]
        }else if(!nearHome && now-fuelRest[id][1]>45.0){
            // Recover even a can wedged against geometry inside the field.
            delete fuelRest[id]
            can.Kill()
            continue
        }
        cans.append(pos)
        foreach(h in humans){
            local dist=(h.GetOrigin()-pos).Length()
            if(dist<best){best=dist;guide=can}
        }
    }
    fuelCarried=carried>0
    fuelLive=cans.len()+carried
    local missing=fuelNeed-fuelCount-fuelLive
    if(missing<=0) fuelShort=-1.0
    else if(fuelShort<0) fuelShort=now
    else if(now-fuelShort>=fuelDelay){
        // Reserve occupied homes, then fill exactly the outstanding deficit.
        foreach(i,home in fuelHomes){
            local clear=true
            foreach(pos in cans) if((home-pos).Length2D()<110) clear=false
            if(clear) available.append(i)
        }
        foreach(i in available){
            if(missing<=0) break
            EntFire("xd_refill"+i,"ForceSpawn")
            missing--
            printl("[XD] fuel replacement "+i)
        }
        ClientPrint(null,3,"遗失的汽油已补到跑道边。")
        fuelShort=-1.0
    }
    if(fuelCarried) FuelCue(-3,fuelPort,"对准加油口，按住鼠标左键")
    else if(guide!=null) FuelCue(guide.GetEntityIndex(),guide.GetOrigin(),"按 E 拾取汽油桶")
    else FuelCue(-4,exitPoint,"等待补充汽油")
}
function Depart(){
    if(exitState==1) Called()
    if(exitState!=2 || radioReady) return
    radioReady=true
    nextRush=Time()
    panicTime=0.0
    CallWave()
    foreach(i,home in fuelHomes) EntFire("xd_refill"+i,"ForceSpawn")
    EntFire("xd_filler","StartGlowing")
    fuelCheck=Time()+0.7
    ClientPrint(null,3,"守住电台一分钟，同时收集 "+fuelNeed+" 桶汽油。按 E 拾取，对准发电机加油口按住鼠标左键。")
    printl("[XD] hold started")
}
function Board(){
    if(exitState!=2 || !radioReady || holdLeft>0 || fuelCount<fuelNeed) return
    exitState=3
    EntFire("xd_radio","FinaleEscapeVehicleReadyForSurvivors")
    EntFire("xd_rescue","Enable","",0.1)
    local marker=Entities.FindByName(null,"xd_hint")
    if(marker!=null) marker.__KeyValueFromString("hint_caption","西北门集合")
    Cue(platform)
    ClientPrint(null,3,"车到了！快去西北门集合！")
    printl("[XD] rescue ready")
}
function Finish(){
    if(exitState!=3) return
    exitState=4
    EntFire("xd_hint","EndHint")
    EntFire("xd_black","Fade")
    EntFire("xd_radio","FinaleEscapeFinished","",2.0)
    EntFire("xd_stats","RollStatsCrawl","",3.0)
    printl("[XD] escape complete")
}
function Hud(a,b){
    if(Time()<hudTime) return
    if(Time()-lastMessage>27){
        ClientPrint(null,3,a+"  "+b)
        lastMessage=Time()
    }
    hudTime=Time()+0.9
    if(hudOk){
        try {
            score.Fields.route.dataval=a
            score.Fields.counter.dataval=b
            HUDSetLayout(score)
            HUDPlace(2,0.265,0.025,0.47,0.045)
            HUDPlace(3,0.265,0.075,0.47,0.045)
            return
        } catch(err) {
            printl("[XD] alternate HUD "+err)
            hudOk=false
        }
    }
}
function Step(){
    local now=Time()
    local elapsed=now-last
    last=now
    if(elapsed<=0 || exitState==4) return
    if(elapsed>0.5) elapsed=0.5
    local humans=[]
    local team=[]
    local p=null
    while((p=Entities.FindByClassname(p,"player"))!=null){
        if(!p.IsSurvivor()) continue
        if(!p.IsDead())team.append(p)
        if(!p.IsDead() && !IsPlayerABot(p) && !p.IsIncapacitated()) humans.append(p)
    }
    if(humans.len()==0) return
    NearbyThings(humans,now)
    if(!heardUpstairs){
        foreach(h in humans){
            local pos=h.GetOrigin()
            if(pos.z>=612 && (pos-Vector(4032,4164,622)).Length2D()<440){
                heardUpstairs=true
                EntFire("xd_upstairs","PlaySound","",0.48)
                break
            }
        }
    }
    if(!printed){
        printl("[XD] live campaign, map "+(chapter+1)+", jobs "+jobs.len())
        printed=true
        nextRush=now+RandomFloat(12.0,18.0)
        seed=RandomInt(0,15)
        NextPlace()
    }
    if(index>=jobs.len()){
        OpenExit()
        if(now-lastMessage>17.0)lastMessage=now-28.0
        if(now>=hintTime) Cue(target)
        local msg=chapter<3 ? "人齐后关上红门" : "北操场集合，呼叫救援"
        local sub=chapter<3 ? "沿白色箭头找安全门" : "在电台前按 E"
        if(exitState==2){
            msg="再按一次电台确认呼叫"
            if(radioReady){
                CheckFuel(now,humans)
                local inField=false
                foreach(h in humans) if((h.GetOrigin()-exitPoint).Length2D()<1180) inField=true
                if(inField && holdLeft>0){
                    holdLeft-=elapsed
                    if(holdLeft<0) holdLeft=0.0
                }
                Attack(now,team,jobs.len()-1)
                if(holdLeft<=0 && fuelCount>=fuelNeed) Board()
                msg="发电机  "+fuelCount+"/"+fuelNeed+" 桶    掩护 "+(holdLeft+0.99).tointeger()+" 秒"
                if(fuelCount<fuelNeed){
                    sub=fuelCarried ? "对准发电机加油口，按住鼠标左键" : "按 E 拾取跑道边的汽油桶"
                    if(fuelLive==0 && fuelShort>=0) sub="油桶补给中，守住电台"
                } else sub="燃料已满，掩护电台"
                if(!inField && holdLeft>0) sub+="  /  计时暂停，返回电台附近"
            }
        }
        if(exitState==3){msg="西北门集合撤离";sub="全队进入撤离区"}
        Hud(msg,sub)
        return
    }
    local job=jobs[index]
    local nearest=50000.0
    local hit=false
    foreach(player in humans){
        local delta=player.GetOrigin()-job[1]
        local d=delta.Length2D()
        if(d<nearest)nearest=d
        if(fabs(delta.z)<64 && d<job[4]) hit=true
    }
    if(hit){
        if(job[7]=="fm") EntFire("broadcast","Press")
        if(chapter==1 && job[7]=="sport"){
            EntFire("xd_whistle","PlaySound")
            for(local j=0;j<3;j++){
                EntFire("xd_buzzer","TurnOn","",j*1.25)
                EntFire("xd_buzzer","TurnOff","",j*1.25+0.66)
            }
        }
        Crossing(team)
        printl("[XD] passed "+index+" "+job[7])
        index++
        if(index==jobs.len()){OpenExit();return}
        NextPlace()
    }else if(now>=hintTime)Cue(target)
    if(nearest<3180)Attack(now,team,index)
    Hud("前往 "+jobs[index][0],jobs[index][5])
}
printl("[XD] script loaded "+chapter)
