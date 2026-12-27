// Called from the map-local timer. Each prop stays bound to its spot
// until all real survivors leave. Use the closest viewer for a split team.
dressPool <- []
dressActive <- []
dressAt <- 0.0
function NearbyThings(humans,now){
    if(now<dressAt) return
    dressAt=now+0.65
    if(dressPool.len()==0){
        local total=0
        foreach(k,r in dressRadii){
            local group=[]
            local o=null
            while((o=Entities.FindByName(o,"xd_dress_"+k))!=null)group.append(o)
            total+=group.len()
            dressPool.append(group)
            dressActive.append({})
        }
        printl("[XD] scenery slots "+total)
    }
    local dist={}
    local hits=[]
    foreach(k,r in dressRadii)hits.append([])
    foreach(player in humans){
        local eye=player.GetOrigin()
        local cx=((eye.x+16384)/1024).tointeger()
        local cy=((eye.y+16384)/1024).tointeger()
        for(local u=cx-2;u<=cx+2;u++)for(local v=cy-2;v<=cy+2;v++){
            local tile=u+64*v
            if(!(tile in dressZones))continue
            foreach(row in dressZones[tile]){
                local k=row[0]
                local q=row[1]-eye
                local d=q.x*q.x+q.y*q.y+q.z*q.z*6
                if(d>dressRadii[k]*dressRadii[k])continue
                if(!(row in dist)){
                    dist[row]<-d
                    hits[k].append(row)
                }else if(d<dist[row])dist[row]=d
            }
        }
    }
    foreach(k,spots in hits){
        local pool=dressPool[k]
        local current=dressActive[k]
        local limit=pool.len()+current.len()
        if(spots.len()>limit){
            spots.sort(function(a,b){return dist[a]<=>dist[b]})
            spots.resize(limit)
        }
        local keep={}
        foreach(row in spots)keep[row]<-true
        local old=[]
        foreach(row,o in current) if(!(row in keep))old.append(row)
        foreach(row in old){
            local o=current[row]
            delete current[row]
            if(o.IsValid()){
                o.SetOrigin(Vector(0,0,-189))
                pool.append(o)
            }
        }
        foreach(row in spots){
            if(row in current || !pool.len())continue
            local o=pool.pop()
            if(!o.IsValid())continue
            o.__KeyValueFromString("angles",row[2])
            o.SetOrigin(row[1])
            current[row]<-o
        }
    }
}
