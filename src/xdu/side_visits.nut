// No trigger on the main walk. A quiet room gets one opportunity on the
// first approach from the correct floor, shared by the whole team.
visitedDoor <- {}
roomRest <- 0.0
function VisitSideRoom(now,humans,team){
    if(roomSites.len()==0 || exitState>=2 || lostAt>=0.0)return
    foreach(i,place in roomSites){
        if(i in visitedDoor)continue
        local approach=place[0],nearby=false
        foreach(h in humans){
            local delta=h.GetOrigin()-approach
            if(fabs(delta.z)<=28.0 && delta.Length2D()<=place[1]){nearby=true;break}
        }
        if(!nearby)continue
        // Never retry in a cleared room on a return visit, after a player
        // has moved their camera or another teammate arrives.
        visitedDoor[i]<-true
        if(roomRest>now || reserve>0 || clockEnd>0.0 || paperRun || now<panicTime || now<pursueUntil)return
        Assess(now,team)
        if(team.len()<2 || now<breather || TankAlive())return
        local at=place[2]
        if(Shelter(at))return
        foreach(h in team){
            if(h.IsIncapacitated() || h.IsDominatedBySpecialInfected())return
            if((h.GetOrigin()-at).Length()<210.0 || !Hidden(h,at) ||
               ClearSight(h,at+Vector(0,0,41)))return
        }
        local count=0,near=0,it=null
        while((it=Entities.FindByClassname(it,"infected"))!=null){
            local dist=(it.GetOrigin()-at).Length()
            if(dist<535 || ++count>=32)return
            if(dist<1150 && ++near>=4)return
        }
        if(Entities.FindByClassnameWithin(null,"witch",at,850)!=null)return
        EntFire(place[3],"SpawnZombie")
        roomRest=now+28.0
        if(nextRush<now+9.0)nextRush=now+9.0
        return
    }
}
