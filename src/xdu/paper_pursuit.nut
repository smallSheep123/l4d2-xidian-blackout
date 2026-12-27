// Only included in chapter 9. The uninterrupted onslaught stays with
// info_director. A local pack covers gaps when flow sends the native mob
// towards the previous leg or there is a long wait for a spawn.
paperLeg <- 0
paperLeft <- 0
paperRest <- 0.0
paperNext <- 0.0
paperQuiet <- 0.0
paperClose <- 0.0
paperNextPack <- 0.0
paperHeadCount <- 0
paperRecent <- {}
function SetPaperLeg(leg){
    paperLeg=leg
    paperLeft=0
    paperNext=Time()+0.65
    paperQuiet=Time()
    paperNextPack=Time()+2.75
    // A bell is an opportunity to attract nearby commons. Neither a
    // teammate in trouble nor a live car alarm loses its protection here.
}
function BackOffPaper(now,delay){
    paperLeft=0
    paperQuiet=now
    if(paperRest<now+delay)paperRest=now+delay
}
function ChaseMouth(at){
    local best=null,score=1.0e8
    foreach(anchor in paperLanes[paperLeg]){
        local d=(anchor[0]-at).Length()
        if(d<score){score=d;best=anchor[1]}
    }
    if(score>980.0)return null
    return best
}
function ChaseOne(now,lead,team){
    local at=lead.GetOrigin(),pool=ChaseMouth(at)
    if(pool==null || pool.len()==0)return false
    local first=RandomInt(0,2)
    for(local i=0;i<pool.len();i++){
        local id=pool[(i+first)%pool.len()]
        if(id in paperRecent && paperRecent[id]>now)continue
        local v=coves[id],d=(v-at).Length()
        if(d<595 || d>1570 || fabs(v.z-at.z)>86 || Shelter(v))continue
        local clear=true
        foreach(h in team){
            if((v-h.GetOrigin()).Length()<580 || !Hidden(h,v)){clear=false;break}
        }
        if(!clear || Entities.FindByClassnameWithin(null,"infected",v,46)!=null)continue
        local name="xd_spawn"+(sequence%4),node=Entities.FindByName(null,name)
        if(node==null)return false
        node.SetOrigin(v)
        EntFire(name,"SpawnZombie")
        paperRecent[id] <- now+0.92
        sequence++
        return true
    }
    return false
}
function PressPursuit(now,humans,team){
    if(now<paperNext)return
    paperNext=now+0.48
    local lost=team.len()<paperHeadCount
    paperHeadCount=team.len()
    if(lost || humans.len()==0 || team.len()<2){
        BackOffPaper(now,12.0);return
    }
    local weak=0,lead=null
    foreach(h in team){
        if(h.IsIncapacitated() || h.IsDominatedBySpecialInfected()){
            BackOffPaper(now,9.0);return
        }
        if(h.GetHealth()+h.GetHealthBuffer()<=28)weak++
        local at=h.GetOrigin()
        if(IsPlayerABot(h) || Shelter(at) || (at-platform).Length2D()<885)continue
        if(lead==null || h==manuscriptHolder)lead=h
    }
    if(lead==null || weak>=2 || (team.len()==2 && weak>0) || TankAlive()){
        BackOffPaper(now,7.0);return
    }
    if(now<paperRest || manuscriptDrop!=null){
        paperLeft=0
        return
    }
    local small=packEasy || team.len()<3
    local traffic=LocalPack(lead,team,1200)
    local pending=0
    if(nativeCrowd){
        try{pending=Director.GetPendingMobCount()}catch(ex){nativeCrowd=false}
    }
    // Count actual movement, not every idler on the far side of campus.
    // Even the fallback is cancelled if a genuine mob closes the distance.
    if(traffic.active>=(small?7:14) || traffic.close>=(small?4:6)){
        BackOffPaper(now,3.0);return
    }
    if(traffic.active>=(small?3:5)){
        paperQuiet=now
        if(pending>0 || paperLeft==0){paperLeft=0;return}
    }
    if(paperLeft==0 && traffic.active<=2 && now-paperQuiet>0.55){
        local called=RouseLocals(now,lead,traffic,small?6:12,1200.0)
        if(called>0){
            printl("[XD] paper roused "+paperLeg+" "+called)
            paperQuiet=now
            paperNext=now+1.5
            return
        }
    }
    if(traffic.total>=(small?24:36) || traffic.nearby>=(small?12:20)){
        paperLeft=0
        return
    }
    if(pending>0){
        // Give the Director first choice. Never pile another group on a
        // nearby or still-queued mob. Reconsider the moment its queue drains.
        paperLeft=0
        return
    }
    if(paperLeft>0 && now>paperClose)paperLeft=0
    if(paperLeft==0){
        if(now<paperNextPack || now-paperQuiet<(small?4.0:2.45))return
        paperLeft=small?6:(team.len()==4?13:10)
        paperClose=now+6.25
        paperNextPack=now+(small?15.0:10.5)
    }
    if(!ChaseOne(now,lead,team)){
        paperNext=now+0.74
        return
    }
    if(paperLeft==(small?6:(team.len()==4?13:10)))
        printl("[XD] paper flank "+paperLeg+" from cover")
    paperLeft--
    paperNext=now+(small?0.45:0.24)
}
