// Only bots may be assisted. A call from an empty hall cannot summon
// companions from a different floor. Seal the roster before starting.
function BusyLanding(p){
    // A sphere also spans adjacent floors. Check height for every
    // candidate, including the ones after a closer upstairs infected.
    foreach(k in ["infected","witch"]){
        local foe=null
        while((foe=Entities.FindByClassnameWithin(foe,k,p,192.0))!=null){
            if(fabs(foe.GetOrigin().z-p.z)<=90 && foe.GetHealth()>0)return true
        }
    }
    local other=null
    while((other=Entities.FindByClassname(other,"player"))!=null){
        if(other.IsSurvivor() || other.IsDead())continue
        local d=other.GetOrigin()-p
        if(fabs(d.z)<=90 && d.Length()<285.0)return true
    }
    return false
}
function CabinInside(v,sign){
    return v.x*sign<=63 && v.x*sign>=-80 && fabs(v.y)<=74 && v.z>=-1 && v.z<=64
}
function CabinBoard(id){
    local slot=["ne","se","sw","nw"][id]
    local car=Entities.FindByName(null,"ht18_"+slot+"_car")
    if(car==null)return
    local pos=car.GetOrigin(),dir=id<2?-1:1
    local passengers=[],late=[],players=0,p=null
    while((p=Entities.FindByClassname(p,"player"))!=null){
        if(!p.IsSurvivor() || p.IsDead())continue
        if(p.IsIncapacitated() || p.IsDominatedBySpecialInfected())return
        local at=p.GetOrigin(),v=at-pos
        local inside=CabinInside(v,dir)
        if(!IsPlayerABot(p)){
            if(!inside)return
            players++
        }
        if(inside)passengers.append(at)
        // Only collect companions on this landing. A bot on the stairs
        // or another floor stays put without vetoing the whole group.
        else if(fabs(v.z)<=90 && v.Length2D()<=1750)late.append(p)
    }
    if(players==0 || late.len()==0 || BusyLanding(pos))return
    // Leave the panel, threshold and handrails free. Consider all
    // occupants when choosing places; never stack two survivor hulls.
    foreach(b in late)if(BusyLanding(b.GetOrigin()))return
    foreach(b in late){
        foreach(u in [-54,-9,36]){
            local chosen=false
            foreach(t in [0,-50,50]){
                local dest=pos+Vector(dir*u,t,5),free=true
                foreach(a in passengers){
                    if(fabs(dest.x-a.x)<39 && fabs(dest.y-a.y)<39){free=false;break}
                }
                if(!free)continue
                b.SetOrigin(dest)
                b.SetVelocity(Vector(0,0,0))
                passengers.append(dest)
                chosen=true
                break
            }
            if(chosen)break
        }
    }
}

// Held calls use the chapter's existing 0.25 s clock. No recurring timer
// can move a cabin or release a new landing door. The actual two closed
// outputs are still required, even when a survivor crosses very late.
cabinRide <- [null,null,null,null]
cabinLanding <- [10,158,314,470,626,782,938]
cabinFloorCue <- false
cabinLobbyCue <- false
function CabinThreshold(d,sign){
    local u=sign*d.x
    // Protect the ends of the moving leaves too, including the cheeks
    // at |y|=73. No gap between boarding and the swept volume.
    return u>63 && u<=123 && fabs(d.y)<=89 && d.z>=-72 && d.z<=100
}
function CabinBlocked(r){
    local p=null,o=r.car.GetOrigin()
    while((p=Entities.FindByClassname(p,"player"))!=null){
        if(!p.IsSurvivor() || p.IsDead())continue
        if(CabinThreshold(p.GetOrigin()-o,r.sign))return true
    }
    return false
}
function CabinRequest(id){
    if(cabinRide[id]!=null)return
    local f="ht18_"+["ne","se","sw","nw"][id]+"_"
    local car=Entities.FindByName(null,f+"car")
    if(car==null)return
    local z=car.GetOrigin().z
    foreach(k,floor in cabinLanding)if(fabs(z-floor)<3.0){
        cabinRide[id]={prefix=f,car=car,sign=id<2?-1:1,floor=k+1,phase=0,
            since=Time(),clear=-1.0,notice=false,riders=[]}
        CabinBoard(id)
        printl("[XD] lift waiting "+f+(k+1))
        return
    }
}
function StayOpen(id,r){
    // Only the original, stationary floor may be re-opened. Its own
    // arrival relay resets the lockout after both leaves travel clear.
    if(fabs(r.car.GetOrigin().z-cabinLanding[r.floor-1])>=3.0)return
    cabinRide[id]=null
    EntFire(r.prefix+"arrive"+r.floor,"Trigger")
    printl("[XD] lift reopened "+r.prefix+r.floor)
}
function CabinSealed(id){
    local r=cabinRide[id]
    if(r==null || r.phase!=1)return
    // No more boarding from the hall once a leaf starts moving.
    if(CabinBlocked(r)){StayOpen(id,r);return}
    local p=null,pos=r.car.GetOrigin()
    while((p=Entities.FindByClassname(p,"player"))!=null){
        if(!p.IsSurvivor() || p.IsDead() || !IsPlayerABot(p))continue
        if(p.IsIncapacitated() || p.IsDominatedBySpecialInfected())continue
        if(CabinInside(p.GetOrigin()-pos,r.sign))r.riders.append(p)
    }
    r.phase=2
    r.since=Time()
    EntFire("xd_sill_guard_"+id,"Enable")
    EntFire(r.prefix+"destination","GetValue")
    printl("[XD] lift sealed "+r.prefix+" bots "+r.riders.len())
}
function CabinReseat(p,pos,sign){
    // Use current occupancy, never a cached starting spot. Two companions
    // can reach the same edge between ticks while somebody takes their
    // original places. Leave room around the panel and back rail.
    local occupied=[],q=null
    while((q=Entities.FindByClassname(q,"player"))!=null){
        if(q==p || q.IsDead())continue
        local v=q.GetOrigin()-pos
        if(fabs(v.z-6)<78)occupied.append(v)
    }
    foreach(y in [0,-50,50,-59,59])foreach(u in [-9,-54,36,49,-64]){
        local x=sign*u,ok=true
        foreach(v in occupied)if(fabs(v.x-x)<39 && fabs(v.y-y)<39){ok=false;break}
        if(!ok)continue
        p.SetOrigin(pos+Vector(x,y,6))
        p.SetVelocity(Vector(0,0,0))
        return
    }
}
function CabinFollow(r){
    local pos=r.car.GetOrigin()
    for(local i=r.riders.len()-1;i>=0;i--){
        local p=r.riders[i]
        if(p==null || !p.IsValid() || !IsPlayerABot(p) || !p.IsSurvivor() ||
           p.IsDead() || p.IsIncapacitated() || p.IsDominatedBySpecialInfected()){
            // A takeover, pin or incap permanently ends assistance this trip.
            r.riders.remove(i)
            continue
        }
        local d=p.GetOrigin()-pos,u=d.x*r.sign
        if(u< -97 || u>105 || fabs(d.y)>89){
            r.riders.remove(i)
            continue
        }
        // The deck ends at u=93. At the closed landing a bot can press
        // out to u=82, overlapping the next fixed sill by 4 HU. Catch
        // that approach while the feet are still on the moving deck.
        if(u>58 || u< -72 || fabs(d.y)>66 || d.z< -5 || d.z>40)
            CabinReseat(p,pos,r.sign)
    }
}
function CabinArrived(id){
    local r=cabinRide[id]
    if(r==null)return
    if(r.phase==2)CabinFollow(r)
    printl("[XD] lift arrived "+r.prefix+" z "+r.car.GetOrigin().z)
    cabinRide[id]=null
}
function CabinTick(now,humans){
    foreach(id,r in cabinRide){
        if(r==null)continue
        if(r.phase==2){CabinFollow(r);continue}
        if(r.phase==0)CabinBoard(id)
        if(CabinBlocked(r)){
            if(!r.notice && now-r.since>=0.7){
                r.notice=true
                EntFire(r.prefix+"bell","PlaySound")
            }
            if(r.phase==1 || now-r.since>6.5)StayOpen(id,r)
            else r.clear=-1.0
            continue
        }
        if(r.phase==1){
            // A jammed door cannot strand a team with locked buttons.
            if(now-r.since>2.6)StayOpen(id,r)
            continue
        }
        if(r.clear<0.0){r.clear=now;continue}
        if(now-r.clear<0.22)continue
        r.phase=1
        r.since=now
        EntFire(r.prefix+"current","GetValue")
    }
    if(keptToy){
        if(cabinFloorCue)foreach(h in humans)if(h.GetOrigin().z<110 &&
            (h.GetOrigin()-siteOffset-Vector(2760,-2001,6)).Length2D()<2000){
            EntFire("xd_lobby_down","StopGlowing")
            EntFire("xd_cue_lift","EndHint")
            cabinFloorCue=false
            break
        }
        return
    }
    if(!printed || !keptParcel || exitState!=0)return
    foreach(survivor in humans){
        local v=survivor.GetOrigin()-siteOffset
        if(v.z>887 && fabs(v.x-4110)<1810 && fabs(v.y+1710)<1610){
            if(!cabinFloorCue){
                cabinFloorCue=true
                EntFire("xd_cue_lobby","EndHint")
                EntFire("xd_lobby_up","StopGlowing")
                UpdateFocus()
            }
            return
        }
        if(!cabinLobbyCue && !cabinFloorCue && v.z<115 &&
           (v-Vector(4658,-1250,6)).Length2D()<960){
            cabinLobbyCue=true
            EntFire("xd_lobby_up","StartGlowing")
            EntFire("xd_cue_lobby","ShowHint")
        }
    }
}
