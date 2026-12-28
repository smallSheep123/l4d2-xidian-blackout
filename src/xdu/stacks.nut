// One optional encounter, decided before the team can see the east bay.
// No re-roll if the library is already busy or the party arrives late.
readingChecked <- false
function CheckStacks(now,humans,team){
    if(readingChecked)return
    local entered=false
    foreach(h in humans){
        local p=h.GetOrigin()-patrolOffset
        if(p.x>=-2680 && p.x<=-1750 && p.y>=1540 && p.y<=2180 && fabs(p.z-6)<=28)
            entered=true
    }
    if(!entered)return
    readingChecked=true
    local why=WavePressure(true)
    if(why!=null || now<panicTime || Entities.FindByClassnameWithin(null,"witch",readingGuest,1850)!=null){
        printl("[XD] reading room already busy")
        return
    }
    foreach(h in team){
        if((h.GetOrigin()-readingGuest).Length()<670 || !Hidden(h,readingGuest))return
    }
    EntFire("xd_reading_guest","SpawnZombie")
    PauseExtras(now,32.0)
    printl("[XD] stacks quiet approach")
}
