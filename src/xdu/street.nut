// Only disarming the street alarm releases the exit. Passing a bend, being
// rescued, and exhausting the extra pursuit budget never count as disarming.
// The Director owns the pursuit for the lifetime of the siren. The old
// 52-second limit only bounds fallback spawns when the street is empty.
// Do not reset the native mob timer every tick or while it has a mob queued.
streetRun <- false
streetRetry <- 0.0
streetCheck <- 0.0
streetCarUntil <- 0.0
function StopStreetRun(){
    if(!streetRun)return
    streetRun=false
    EntFire("director","EndScript")
    printl("[XD] street pursuit released")
}
function StreetDirector(now,lead){
    if(now<streetCheck)return
    streetCheck=now+0.6
    local why=WavePressure(true)
    if(why=="rescue" || why=="injured" || why=="tank" || lead==null || now<streetCarUntil){
        StopStreetRun()
        streetRetry=now+7.0
        return
    }
    // Native mobs already in flight stay in charge. Nearby idlers alone
    // are not a substitute for a travelling mob.
    if(streetRun || now<streetRetry || why=="pending")return
    streetRun=true
    reserve=0
    EntFire("director","BeginScript","xd_signal4_alarm")
}
streetOn <- false
streetSpent <- false
streetPast <- false
streetUntil <- 0.0
streetNext <- 0.0
streetLeft <- 0
streetStarted <- 0.0
streetWave <- 0
streetPack <- 0
// Wake a few loitering infected before asking for any new ones. The
// native radius call is centred on the survivor, so include the whole
// circle when estimating the group, including targets behind the shops.
streetRings <- 0
streetWakeAt <- 0.0
function RouseStreet(now,lead,team){
    if(streetRings>=2 || now<streetWakeAt || streetLeft<=0)return false
    streetWakeAt=now+1.6
    local who=lead.GetOrigin(),radii=[],active=0,it=null
    while((it=Entities.FindByClassname(it,"infected"))!=null){
        local pos=it.GetOrigin()
        if(it.GetVelocity().Length2D()>82){
            foreach(h in team)if((pos-h.GetOrigin()).Length()<980){active++;break}
            if(active>=2)return false
        }
        local d=(pos-who).Length2D()
        if(d<144)return false
        if(d<765)radii.append(d)
    }
    if(radii.len()==0)return false
    radii.sort()
    local cap=team.len()>=4?5:3
    if(streetLeft<cap)cap=streetLeft
    local r=radii.len()>cap?radii[cap]-12.0:748.0
    local count=0
    foreach(d in radii)if(d<=r)count++
    if(count<=0)return false
    try{
        RushVictim(lead,r)
    }catch(err){
        streetRings=2
        printl("[XD] using hidden lanes only "+err)
        return false
    }
    streetLeft-=count
    streetRings++
    streetWakeAt=now+8.0
    streetNext=now+3.4
    printl("[XD] street alerted "+count+" within "+r)
    return true
}
function StreetZone(v,r){
    return v.z>=-34 && v.z<=84 && v.x>=r[0] && v.y>=r[1] && v.x<=r[2] && v.y<=r[3]
}
function StopStreet(why){
    if(streetSpent)return
    local active=streetOn
    StopStreetRun()
    streetSpent=true
    streetOn=false
    streetLeft=0
    if("street" in prompted)ResetGuide()
    EntFire("xd_street_reset","Lock")
    EntFire("xd_street_reset_wait","HideSprite")
    EntFire("xd_street_reset_done","ShowSprite")
    if(active){
        EntFire("xd_street_clock","Disable")
        EntFire("xd_street_flash","HideSprite")
        EntFire("xd_street_loop","FadeOut","0.5")
        EntFire("xd_street_loop","StopSound","",0.65)
        // Only our extra commons stand down. Do not shorten the recovery
        // after a car alarm, rescue, or another encounter.
        PauseExtras(Time(),14.0)
        UpdateFocus()
    }
    printl("[XD] street closed "+why)
}
function QuietStreet(){
    if(streetSpent)return
    Begin()
    if(index>=jobs.len() || jobs[index].act!="alarm")return
    EntFire("xd_street_click","PlaySound")
    StopStreet("switch")
    Advance()
}
function StreetTick(now,humans,team){
    if(streetSpent)return
    local approach=null,lead=null,passed=false,best=-1.0
    foreach(h in humans){
        if(h.IsDominatedBySpecialInfected())continue
        local v=h.GetOrigin()-siteOffset
        if(StreetZone(v,streetOut))passed=true
        if(StreetZone(v,streetEntry))approach=h
        if(StreetZone(v,streetBend))passed=true
        // Never target a teammate still at the safe room, or in a parallel street.
        if(v.x< -10880 || v.x> -330 || v.y<2050 || v.y>6000 || fabs(v.z)>84)continue
        local score=-v.x
        if(score>best){lead=h;best=score}
    }
    if(!streetOn){
        if(approach==null && lead==null && !passed)return
        streetOn=true
        streetStarted=now
        streetUntil=now+streetDuration
        streetNext=now+1.1
        streetWave=1
        streetPack=team.len()>=4?10:6
        streetLeft=streetPack
        reserve=0
        EntFire("xd_street_loop","PlaySound")
        EntFire("xd_street_flash","ShowSprite")
        EntFire("xd_street_flash","HideSprite","",0.38)
        EntFire("xd_street_clock","Enable")
        UpdateFocus()
        printl("[XD] street alarm")
    }
    Prompt(now,humans,"street",streetPanel,"按 E 关闭联防警报",210)
    StreetDirector(now,lead)
    if(now>=streetUntil){streetLeft=0;return}
    Assess(now,team)
    // Two pulses, never a queue. The second replaces any unused first
    // budget. Do not start another attack behind people past the cutoff.
    if(lead!=null && streetWave==1 && now>=streetStarted+10.0
       && (lead.GetOrigin().x-siteOffset.x< -3392 || now>=streetStarted+16.0)){
        streetWave=2
        streetLeft=team.len()>=4?streetPack:6
        streetNext=now+0.5
    }
    if(!streetRun || lead==null || now<streetNext || streetLeft<=0 || now<breather || now<panicTime)return
    streetNext=now+0.65
    local why=WavePressure(true)
    if((why==null || why=="crowd") && RouseStreet(now,lead,team))return
    if(why!=null){
        streetNext=now+3.0
        if(why!="crowd")PauseExtras(now,18.0)
        return
    }
    if(SendCommon(now,team,lead.GetOrigin(),false,true)){
        streetLeft--
        streetNext=now+RandomFloat(0.39,0.68)
    }
}
