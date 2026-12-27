// Local common-infected pacing. All the choices are map-local, with
// no changes to damage, special classes, item slots or lobby settings.
packEasy <- false
try { packEasy=Convars.GetStr("z_difficulty").tolower()=="easy" } catch(e) {}
lastRouse <- -100.0
function LocalPack(who,team,radius){
    local rows=[],total=0,nearby=0,active=0,close=0,it=null
    local origin=who.GetOrigin()
    while((it=Entities.FindByClassname(it,"infected"))!=null){
        local pt=it.GetOrigin(),d=(pt-origin).Length()
        total++
        if(d<=radius)rows.append(d)
        foreach(p in team){
            local delta=(pt-p.GetOrigin()).Length()
            if(delta>1180)continue
            nearby++
            if(delta<230)close++
            if(it.GetVelocity().Length2D()>82)active++
            break
        }
    }
    return {nearby=nearby,active=active,close=close,total=total,radii=rows}
}
function RouseLocals(now,lead,pressure,limit,radius){
    // RushVictim affects a whole sphere. Use a radius that cannot include
    // more actors than intended, even when several share the same distance.
    if(now-lastRouse<9.0 || pressure.radii.len()<3 || pressure.close>=2)return 0
    local rows=pressure.radii
    rows.sort()
    local range=rows.len()>limit ? rows[limit]-12.0 : radius
    local called=0
    foreach(r in rows)if(r<=range)called++
    if(called<3 || rows[0]<120)return 0
    try{RushVictim(lead,range)}catch(e){return 0}
    lastRouse=now
    return called
}
function RoamingPack(now,team,lead){
    // A compact burst if there has been a lull. Once underway keep the
    // same group together, rather than switching to a different runner on
    // each spawn. During a rescue Assess() has already cancelled the pack.
    // Assess() polls on a slower cadence than a running pack. A new queue
    // may be armed in between checks, including on the first road tick.
    if(nativeCrowd){
        try{
            if(Director.GetPendingMobCount()>0){PauseExtras(now,22.0);return}
        }catch(e){nativeCrowd=false}
    }
    local traffic=LocalPack(lead,team,930)
    local scaled=team.len()>=3 && !packEasy
    if(traffic.active>=(scaled?10:6) || traffic.close>=4){
        PauseExtras(now,RandomFloat(9.0,15.0))
        return
    }
    if(reserve==0 && traffic.active<=2 && traffic.nearby>=4){
        local alerted=RouseLocals(now,lead,traffic,scaled?10:5,930.0)
        if(alerted>0){
            nextRush=now+RandomFloat(13.0,21.0)
            return
        }
    }
    if(traffic.nearby>=(scaled?14:8) || traffic.total>=36){
        reserve=0
        nextRush=now+RandomFloat(6.0,11.0)
        return
    }
    if(reserve==0){
        local quiet=traffic.active<=2 && traffic.nearby<=5 && traffic.total<31
        if(scaled && quiet){
            nextRush=now+RandomFloat(15.0,24.0)
            reserve=RandomInt(9,13)
        }else{
            nextRush=now+RandomFloat(23.0,35.0)
            reserve=quiet ? RandomInt(5,8) : RandomInt(3,5)
        }
        burstEnd=now+7.0
        roadLead=lead
    }
    if(!SendCommon(now,team,lead.GetOrigin(),false,false,true)){
        reserve=0
        nextRush=now+RandomFloat(7.0,11.0)
        return
    }
    reserve--
    nextSpawn=now+(scaled?RandomFloat(0.23,0.46):RandomFloat(0.45,0.75))
}
roadLead <- null
