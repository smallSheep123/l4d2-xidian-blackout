// The gate follows the objective, never the other way round. The placard
// points to the old control only when the team is still on the approach.
gateMessageAt <- -1.0
function GateTick(now,humans){
    if(gateMessageAt<0.0 || gateCentre==null || now<gateMessageAt+0.39)return
    if(now>gateMessageAt+9.0){gateMessageAt=-1.0;return}
    foreach(h in humans){
        local p=h.GetOrigin(),u=p-gateCentre
        if((p-platform).Length2D()<356.0 ||
           (fabs(u.z)<90 && u.Length2D()<620.0 && u.Dot(gateInto)>4.0)){
            EntFire("xd_cue_passage","EndHint")
            gateMessageAt=-1.0
            return
        }
    }
}
function BreakLock(){
    if(chapter!=5 || exitState!=0)return
    Begin()
    if(index>=jobs.len() || jobs[index].act!="lock")return
    Advance()
}

aidDone <- false
aidHolder <- null
aidLost <- null
aidFoot <- null
function CarryPack(h,parcel=false){
    local box=Item(parcel?"xd_carried_mail":"xd_aidbox")
    if(box==null)return
    local f=h.GetForwardVector()
    f.z=0.0
    if(f.Length2D()<0.001)return
    f=f*(1.0/f.Length2D())
    local axis=Vector(f.y,-f.x,0)
    local at=h.GetOrigin(),centre=at+Vector(0,0,(h.EyePosition().z-at.z<49)?23:40)
    local gap=parcel?14.5:13.2
    local tail=parcel?9.5:8.0
    foreach(x in [-12,0,12]){
        local mid=centre+axis*x
        gap=RoomBehind(h,mid+Vector(0,0,7),f,gap,tail)
        gap=RoomBehind(h,mid-Vector(0,0,7),f,gap,tail)
    }
    box.SetForwardVector(parcel?axis*(-1.0):axis)
    box.SetOrigin(centre-f*gap)
}
function WithinAid(h,at,range){
    if(!ActiveCarrier(h))return false
    local p=h.GetOrigin()
    if((p-at).Length2D()>range || fabs(h.EyePosition().z-at.z)>71)return false
    local u=at-h.EyePosition(),d=u.Length()
    return d<16 || ClearSight(h,h.EyePosition()+u*(1.0-7.0/d))
}
function AidSetDown(){
    local box=Item("xd_aidbox")
    aidLost=aidFoot+Vector(0,0,10.45)
    aidHolder=null
    if(box!=null){
        box.SetOrigin(aidLost)
        box.SetForwardVector(Vector(1,0,0))
    }
    local point=Item("xd_cue_at_aidrecover")
    if(point!=null)point.SetOrigin(aidLost+Vector(0,0,22))
    UpdateFocus()
    EntFire("xd_cue_aidrecover","ShowHint")
    printl("[XD] aid dropped")
}
function TakeAid(h){
    local first=index<jobs.len() && jobs[index].act=="aid"
    aidHolder=h
    aidLost=null
    if(first)aidFoot=jobs[index].at
    else EntFire("xd_cue_aidrecover","EndHint")
    if(first)Advance()
    else UpdateFocus()
    TellCarrier(h,"你背上了药箱","背上了药箱")
    CarryPack(h)
    if(cargoNext<=Time())CargoFrame()
    printl("[XD] aid carried")
}
function AidTick(humans){
    if(chapter!=11 || aidDone || exitState!=0 || index>=jobs.len() || !printed)return
    if(aidHolder!=null){
        // A replacement cannot receive the case remotely from the exit.
        // A pinned courier keeps it until rescued or incapacitated.
        if(!Present(humans,aidHolder) || !CarrierBody(aidHolder))AidSetDown()
        else if(aidHolder.IsDominatedBySpecialInfected())return
    }
    if(aidHolder==null){
        local here=aidLost==null?aidAt:aidLost
        foreach(h in humans){
            local p=h.GetOrigin()
            if(aidLost==null && (p.y<aidAt.y+8 || fabs(p.z-jobs[index].at.z)>27))continue
            if(aidLost!=null && fabs(p.z+10.45-here.z)>32)continue
            if(WithinAid(h,here,aidLost==null?78:86)){TakeAid(h);break}
        }
        return
    }
    local v=aidHolder.GetOrigin()
    if((NetProps.GetPropInt(aidHolder,"m_fFlags") & 1)!=0)aidFoot=v
    if(cargoNext<=Time())CargoFrame()
    if(jobs[index].act!="triage" || fabs(v.z-jobs[index].at.z)>28 ||
       !WithinAid(aidHolder,aidEnd,98))return
    aidDone=true
    aidHolder=null
    local box=Item("xd_aidbox")
    if(box!=null){
        box.SetOrigin(aidEnd)
        box.SetForwardVector(Vector(1,0,0))
    }
    Advance()
    printl("[XD] aid delivered")
}
