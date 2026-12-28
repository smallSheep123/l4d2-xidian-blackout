// Local pressure for long outdoor gaps, the library and Xinyuan.
// These reactions never advance progress, close an exit or count kills.
crossPhase <- 0
crossStart <- -1.0
crossEnd <- -1.0
crossNext <- 0.0
crossLeft <- 0
crossLead <- null
crossKind <- ""
function CrossZone(p){
    if(p.z< -34 || p.z>84 || Shelter(p))return false
    p=p-patrolOffset
    if(patrolSector==1)return p.x<=5060 && p.x>=3590 && p.y>700 && p.y<3680
    if(patrolSector==3)return p.x>=-3200 && p.x<=-1920 && p.y>=5240 && p.y<=6450
    if(patrolSector==6)return p.y>=-2400 && p.y<=-1810 && p.x>=-7906 && p.x<=-1720
    if(patrolSector==8)return p.x>=-2580 && p.x<=-520 && p.y>=2010 && p.y<=2580
    // Xinyuan now shares the hospital's local frame. Don't start a new
    // ambush on a return trip after someone has collected the aid case.
    if(patrolSector==11)return progress==0 && p.y>=-5220 && p.y<=-4680 && p.x>=-10178 && p.x<=-3074
    return false
}
function PatrolReady(now,team){
    if(now<panicTime || now<breather || clockEnd>0.0 || paperRun)return false
    Assess(now,team)
    return now>=breather && WavePressure(true)==null
}
function QuietEnd(now){
    crossLeft=0
    crossPhase=3
    crossLead=null
    if(nextRush<now+13.0)nextRush=now+13.0
}
function PatrolTick(now,humans,team){
    if(crossPhase==3 || (patrolSector!=1 && patrolSector!=3 && patrolSector!=6 && patrolSector!=8 && patrolSector!=11))return
    if(crossPhase==0){
        foreach(h in humans){
            if(h.IsDominatedBySpecialInfected() || !CrossZone(h.GetOrigin()))continue
            // A running survivor, a shot or a shove can wake the ground
            // floor. Slow movement lets the entire team get through unseen.
            if(patrolSector==8 && h.GetVelocity().Length2D()<151 && (h.GetButtonMask() & 2049)==0)continue
            crossLead=h
            break
        }
        if(crossLead==null)return
        if(patrolSector==3){
            // Only one auditorium event. Respect a Tank or rescue in progress.
            crossPhase=3
            crossLead=null
            if(PatrolReady(now,team))CallWave(true)
            return
        }
        if(!PatrolReady(now,team)){QuietEnd(now);return}
        reserve=0
        crossKind=patrolSector==11?"court":(patrolSector==8?"stacks":(patrolSector==6?"track":"east"))
        crossStart=now
        crossPhase=1
        crossEnd=now+(patrolSector==11?24.0:8.0)
        crossNext=now+0.65
        crossLeft=patrolSector==1?5:(patrolSector==11?10:7)
        if(team.len()<4)crossLeft-=2
        if(patrolSector==11){
            EntFire("xd_cue_court","ShowHint")
            EntFire("xd_court_pa","PlaySound")
            EntFire("xd_court_pa","StopSound","",2.1)
        }
        printl("[XD] approach "+crossKind+" "+crossLeft)
        return
    }
    if(now>=crossEnd || exitState>=2 || humans.len()==0 || now<panicTime ||
       now<breather){QuietEnd(now);return}
    if(now<crossNext)return
    crossNext=now+0.6
    // Use a living human near the encounter. Never chase a disconnected
    // handle, an incapacitated survivor or a player back at the entrance.
    local active=null
    foreach(h in humans){
        local at=h.GetOrigin()
        if(Shelter(at) || h.IsDominatedBySpecialInfected())continue
        if(patrolSector==11 && (at.y-patrolOffset.y< -5580 || at.y-patrolOffset.y> -1770 || at.x-patrolOffset.x> -3636 || fabs(at.z)>88))continue
        if(h==crossLead){active=h;break}
        if(patrolSector==11 || CrossZone(at))active=h
    }
    if(active==null || !PatrolReady(now,team)){QuietEnd(now);return}
    crossLead=active
    if(patrolSector==11 && crossPhase==1 && now>=crossStart+11.0){
        crossPhase=2
        crossLeft=team.len()==4?8:5
        printl("[XD] court second flank")
    }
    if(crossLeft<=0){
        if(patrolSector!=11 || crossPhase==2)QuietEnd(now)
        return
    }
    if(SendCommon(now,team,active.GetOrigin(),false,false,true))crossLeft--
}
