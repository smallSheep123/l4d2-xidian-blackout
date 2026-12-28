// Non-solid sheets follow WALK + USE (or RELOAD, safe while carrying).
// Leave movement and camera control with the player.
// Placement uses normal depth testing and is cancelled by nearby walls.
paperSlots <- []
paperSince <- {}
paperMapBroken <- false
paperNext <- -1.0
paperTick <- -1.0
// Bit i belongs to this viewer's individual fold pin i, even with gaps.
pinsOn <- [0,0,0,0]
function HideFuelPins(slot,keep=0){
    local gone=pinsOn[slot] & (~keep)
    for(local i=0;gone && i<fuelNeed;i++){
        if((gone & (1<<i))!=0)EntFire("xd_fold"+slot+"_"+i,"Disable")
    }
    pinsOn[slot]=keep
}
function MapFuel(slot,center,forward,right,up){
    // Mark the home shelves only until the radio starts the collection.
    // Thereafter take a live snapshot. No marks remain on empty shelves.
    local points=[]
    if(!radioReady){
        points=fuelHomes
    }else if(fuelCount<fuelNeed){
        TrackLooseFuel()
        foreach(item in mapFuelTargets)points.append(item==null ? null : item.GetOrigin())
    }
    local keep=0
    foreach(i,p in points){
        if(p==null)continue
        local x=chartOrigin[0]+p.x*chartScale
        local y=chartOrigin[1]-p.y*chartScale
        if(x<chartFrame[0]+13)x=chartFrame[0]+13
        if(x>chartFrame[2]-13)x=chartFrame[2]-13
        if(y<chartFrame[1]+13)y=chartFrame[1]+13
        if(y>chartFrame[3]-13)y=chartFrame[3]-13
        local name="xd_fold"+slot+"_"+i,sign=Item(name)
        if(sign==null)continue
        sign.SetOrigin(center-forward*(0.24+i*0.007)+right*((x-512)*0.03683)+up*((512-y)*0.03683))
        sign.SetForwardVector(forward)
        local bit=1<<i
        if((pinsOn[slot] & bit)==0)EntFire(name,"Enable")
        keep=keep | bit
    }
    HideFuelPins(slot,keep)
}
// Update the instruction strip on an open paper map. A live marker is
// needed only for somebody else's cargo or a dropped manuscript.
cargoInk <- [0,0,0,0]
cargoMark <- [false,false,false,false]
function HideNote(slot){
    if(cargoInk[slot]){
        EntFire("xd_slip"+slot+"_"+cargoInk[slot],"Disable")
        cargoInk[slot]=0
    }
    if(cargoMark[slot]){
        EntFire("xd_cargo"+slot,"Disable")
        cargoMark[slot]=false
    }
}
function CargoMap(h,slot,center,forward,right,up){
    local ink=0,tracked=null
    if(chapter==9){
        if(manuscriptSafe)ink=exitState==0?6:7
        else if(manuscriptDrop!=null){ink=5;tracked=manuscriptDrop}
        else if(manuscriptHolder!=null && manuscriptHolder.IsValid()){
            ink=manuscriptHolder==h?1:2
            if(index<jobs.len() && jobs[index].act=="escape")ink+=2
            if(manuscriptHolder!=h)tracked=manuscriptHolder.GetOrigin()
        }
    }else if(chapter==14 && keptToy && toyHolder!=null && toyHolder.IsValid()){
        ink=toyHolder==h?1:2
        if(toyHolder!=h)tracked=toyHolder.GetOrigin()
    }
    if(chapter==14 && keptParcel && !keptToy)ink=3
    if(chapter==1)ink=progress
    if((chapter==5 || chapter==11) && exitState==1)ink=1
    if(chapter==11 && aidHolder!=null && aidHolder.IsValid() && !aidDone){
        ink=aidHolder==h?2:3
        if(aidHolder!=h)tracked=aidHolder.GetOrigin()
    }
    if(chapter==4)ink=streetSpent?2:(streetOn?1:0)
    // A teammate may already be at the hospital when the courtyard fires.
    if(chapter==11 && !ink && aidLost==null && (crossPhase==1 || crossPhase==2))ink=4
    if(chapter==15 && radioReady)ink=fuelCount>=fuelNeed?2:1
    if(ink!=cargoInk[slot])HideNote(slot)
    if(!ink)return
    local name="xd_slip"+slot+"_"+ink,slip=Item(name)
    if(slip!=null){
        slip.SetForwardVector(forward)
        slip.SetOrigin(center-forward*0.18-up*15.08)
        if(cargoInk[slot]!=ink){
            cargoInk[slot]=ink
            EntFire(name,"Enable")
            printl("[XD] chart note "+chapter+" "+slot+" "+ink)
        }
    }
    local pin="xd_cargo"+slot
    // A dropped folder can still be out of reach on the floor below.
    local dropped=chapter==9 && ink==5
    if(tracked!=null && (dropped || (tracked-h.GetOrigin()).Length2D()>225)){
        local tag=Item(pin)
        if(tag==null)return
        local x=chartOrigin[0]+tracked.x*chartScale
        local y=chartOrigin[1]-tracked.y*chartScale
        if(x<chartFrame[0]+14)x=chartFrame[0]+14
        if(x>chartFrame[2]-14)x=chartFrame[2]-14
        if(y<chartFrame[1]+14)y=chartFrame[1]+14
        if(y>chartFrame[3]-14)y=chartFrame[3]-14
        // Keep the paper symbol in front of the player dot at 0.46.
        tag.SetOrigin(center-forward*(dropped?0.62:0.31)+right*((x-512)*0.03676)+up*((512-y)*0.03676))
        tag.SetForwardVector(forward)
        if(!cargoMark[slot]){
            EntFire(pin,"Enable")
            cargoMark[slot]=true
        }
    }else if(cargoMark[slot]){
        EntFire(pin,"Disable")
        cargoMark[slot]=false
    }
}
// One ring on each open map. Use the displaced *printed* icon for fixed
// tasks, and the real floor position for the moving/drop marker.
function MapGoal(slot,center,forward,right,up){
    local pin=Item("xd_goal"+slot)
    if(pin==null)return
    local stage=chapter==15?(fuelCount==fuelNeed?1:0):progress
    local xy=chartGoals[stage],x=xy[0],y=xy[1]
    local actual=chapter==9?manuscriptDrop:null
    if(chapter==4 && streetOn && !streetSpent)actual=streetPanel
    if(chapter==11 && aidLost!=null)actual=aidLost
    if(actual!=null){
        x=chartOrigin[0]+actual.x*chartScale
        y=chartOrigin[1]-actual.y*chartScale
        if(x<chartFrame[0]+14)x=chartFrame[0]+14
        if(x>chartFrame[2]-14)x=chartFrame[2]-14
        if(y<chartFrame[1]+14)y=chartFrame[1]+14
        if(y>chartFrame[3]-14)y=chartFrame[3]-14
    }
    pin.SetForwardVector(forward)
    pin.SetOrigin(center-forward*0.34+right*((x-512)*0.03678)+up*((512-y)*0.03678))
}
paperTab <- [-1,-1,-1,-1]
function ZoneFor(p){
    foreach(z in chartZones){
        if(p.z>=z[4] && p.z<=z[5] && p.x>=z[0] && p.x<=z[2] && p.y>=z[1] && p.y<=z[3])return z[6]
    }
    return 0
}
function FoldTab(slot){
    if(paperTab[slot]<0)return
    EntFire("xd_here"+slot+"_"+paperTab[slot],"Disable")
    paperTab[slot]=-1
}
function FieldTab(p,slot,center,forward,right,up){
    local i=ZoneFor(p)
    if(i!=paperTab[slot])FoldTab(slot)
    local which="xd_here"+slot+"_"+i,tab=Item(which)
    if(tab==null)return
    // Area x=274..600. Leave chapter number and door legend uncovered.
    tab.SetForwardVector(forward)
    tab.SetOrigin(center-forward*0.19-right*2.76+up*16.21)
    if(paperTab[slot]<0){
        paperTab[slot]=i
        EntFire(which,"Enable")
    }
}
function HideSheet(i){
    FoldTab(i)
    HideNote(i)
    if(chapter==15)HideFuelPins(i)
    if(paperSlots[i]==null)return
    EntFire("xd_board"+i,"Disable")
    EntFire("xd_spot"+i,"Disable")
    EntFire("xd_bearing"+i,"Disable")
    EntFire("xd_goal"+i,"Disable")
    paperSlots[i]=null
}
// The mission timer discovers readers at 4 Hz. Follow only those readers
// at server tick rate, even when the map is briefly hidden by a wall.
// One callback serves all four slots and stops on the last key release.
function PaperFrame(){
    local now=Time()
    if(paperTick==now)return
    paperTick=now
    paperNext=-1.0
    local readers=[]
    if(exitState!=4 && lostAt<0.0){
        foreach(code,entry in paperSince){
            local h=entry.player
            if(h==null || !h.IsValid() || !h.IsSurvivor() || h.IsDead() ||
               h.IsIncapacitated() || IsPlayerABot(h))continue
            readers.append(h)
        }
    }
    PocketMaps(readers,now)
}
function PocketMaps(humans,now){
    if(paperMapBroken)return
    if(paperSlots.len()==0)for(local i=0;i<4;i++)paperSlots.append(null)
    try {
        local open={},held={}
        foreach(h in humans){
            local code=h.GetEntityIndex()
            local buttons=h.GetButtonMask()
            if((buttons & 393216)==0 || (buttons & 8224)==0 || (buttons & 1)!=0)continue
            held[code]<-(code in paperSince && paperSince[code].player==h) ?
                paperSince[code] : {player=h,since=now}
            if(now<held[code].since+0.34)continue
            local slot=-1
            for(local i=0;i<4;i++){
                if(paperSlots[i]==h){slot=i;break}
                if(paperSlots[i]==null && slot<0)slot=i
            }
            if(slot<0)continue
            local map=Item("xd_board"+slot),dot=Item("xd_spot"+slot)
            if(map==null || dot==null)continue
            local eye=h.EyePosition()
            local view=h.EyeAngles()
            local forward=view.Forward()
            local d=forward.Length2D()
            if(d<0.001)continue
            local right=Vector(forward.y/d,-forward.x/d,0)
            local up=Vector(-forward.z*forward.x/d,-forward.z*forward.y/d,d)
            local center=eye+forward*38.0+up*2.5-right*6.5
            // Check the edges too. A jamb can clip a sheet whose centre is clear.
            local readAt=center+forward*2.0
            if(!ClearSight(h,readAt))continue
            local visible=true
            foreach(edge in [right*19.0,right*(-19.0)]){
                if(!ClearSight(h,readAt+edge) || !ClearSight(h,readAt+edge+up*19.0) || !ClearSight(h,readAt+edge-up*19.0)){
                    visible=false
                    break
                }
            }
            if(!visible || !ClearSight(h,readAt+up*19.0) || !ClearSight(h,readAt-up*19.0))continue
            local p=h.GetOrigin()
            local x=chartOrigin[0]+p.x*chartScale
            local y=chartOrigin[1]-p.y*chartScale
            if(x<chartFrame[0])x=chartFrame[0]
            if(y<chartFrame[1])y=chartFrame[1]
            if(x>chartFrame[2])x=chartFrame[2]
            if(y>chartFrame[3])y=chartFrame[3]
            local pin=center-forward*0.46+right*((x-512)*0.03665)+up*((512-y)*0.03665)
            map.SetOrigin(center)
            map.SetForwardVector(forward)
            dot.SetOrigin(pin)
            dot.SetForwardVector(forward)
            // The tip is drawn up (+Z). Positive roll turns it to screen
            // right, so yaw 0 points east and yaw 90 points north. Normalise
            // the offset separately so looking up never shrinks the arrow.
            local nib=Item("xd_bearing"+slot)
            if(nib!=null){
                local plane=center-forward*0.55
                nib.SetOrigin(plane+right*((x-512+24*forward.x/d)*0.03656)+up*((512-y+24*forward.y/d)*0.03656))
                nib.SetAngles(QAngle(view.x,view.y,90.0-view.y))
            }
            FieldTab(p,slot,center,forward,right,up)
            MapGoal(slot,center,forward,right,up)
            if(chapter==15)MapFuel(slot,center,forward,right,up)
            CargoMap(h,slot,center,forward,right,up)
            open[slot]<-true
            if(paperSlots[slot]==null){
                paperSlots[slot]=h
                EntFire("xd_board"+slot,"Enable")
                EntFire("xd_spot"+slot,"Enable")
                EntFire("xd_bearing"+slot,"Enable")
                EntFire("xd_goal"+slot,"Enable")
                printl("[XD] read map "+slot)
            }
        }
        for(local i=0;i<4;i++)if(!(i in open))HideSheet(i)
        paperSince=held
        if(held.len() && paperNext<=now){
            // The slow timer also recovers a dropped callback after lag.
            paperNext=now+0.16
            EntFire("xd_story","RunScriptCode","PaperFrame()",0.031)
        }
    }catch(error){
        for(local i=0;i<4;i++)HideSheet(i)
        paperMapBroken=true
        printl("[XD] pocket disabled "+error)
    }
}

