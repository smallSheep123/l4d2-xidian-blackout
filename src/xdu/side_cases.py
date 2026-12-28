"""Co-op behaviour tests for optional rooms and each viewer's own folded map."""
from xdu import chapters
if __package__:
    from .focus_cases import INTRO
    from .side_visits import SITES
else:
    from focus_cases import INTRO
    from side_visits import SITES

PAPER=INTRO+r"""
    local f=Vector(1.,0.,0.),north=Vector(0.,1.,0.)
    local local0=Human(40,departure),local1=Human(41,Vector(33000.,35000.,0.))
    local local2=Human(42,departure),local3=Human(43,departure)
    local readers=[local0,local1,local2,local3]
    foreach(i,v in readers)v.key=131072+8192
    local0.speed=120.0
    local0.aim=f
    local1.aim=north
    local2.aim=Vector(-1.,0.,0.)
    local3.aim=Vector(0.,-1.,0.)
    PocketMaps(readers,0.0)
    PocketMaps(readers,0.5)
    check(!paperMapBroken,"paper on first open")
    foreach(i,v in readers){
        check(paperSlots[i]==v,"other reader's sheet")
        check(paperTab[i]==ZoneFor(v.at),"wrong place slip")
        check(Fired("xd_here"+i+"_"+paperTab[i]+".Enable")==1,"missing location")
        check(Fired("xd_bearing"+i+".Enable")==1,"no bearing")
        local roll=Item("xd_bearing"+i).GetAngles().z*0.01745329252
        check(fabs(sin(roll)-v.aim.x)<0.001 && fabs(cos(roll)-v.aim.y)<0.001,"arrow rotation")
        local diff=Item("xd_bearing"+i).GetOrigin()-Item("xd_spot"+i).GetOrigin()
        local right=Vector(v.aim.y,-v.aim.x,0)
        check(fabs(diff.Dot(right)-v.aim.x*24*0.03656)<0.06,"east bearing")
        check(fabs(diff.z-v.aim.y*24*0.03656)<0.06,"north bearing")
    }
    local prev=paperTab[0]
    foreach(z in chartZones){
        if(z[6]==prev)continue
        local0.at=Vector((z[0]+z[2])*0.5,(z[1]+z[3])*0.5,(z[4]+z[5])*0.5)
        if(ZoneFor(local0.at)!=prev)break
    }
    // Turn northeast while walking into the next zone and looking down.
    // The fast follow callback must also keep the other maps untouched.
    local0.aim=Vector(0.5,0.5,-sqrt(0.5))
    PaperFrame()
    local arrow=Item("xd_bearing0").GetAngles()
    check(fabs(arrow.x-45)<0.01 && fabs(arrow.y-45)<0.01 && fabs(arrow.z-45)<0.01,"turn while moving")
    check(Fired("xd_board0.Enable")==1 && !Fired("xd_board0.Disable"),"reopened while walking")
    check(paperTab[0]!=prev && Fired("xd_here0_"+prev+".Disable")==1,"stale location")
    check(paperTab[1]==0 && paperSlots[1]==local1,"location leaked to another reader")
    wall=true
    PocketMaps(readers,1.5)
    foreach(i,v in readers)check(paperSlots[i]==null && paperTab[i]==-1 && Fired("xd_bearing"+i+".Disable")==1,"did not fold")
    wall=false
    foreach(v in readers)v.key=0
    clock+=0.04
    PaperFrame()
    check(paperSince.len()==0 && paperNext<0,"callback still armed after release")
    local0.aim=Vector(0.,-1.,0.)
    local0.key=131072+8192
    PocketMaps(readers,Time())
    check(paperSlots[0]==null,"release did not reset hold")
    clock+=0.4
    PaperFrame()
    check(paperSlots[0]==local0 && fabs(Item("xd_bearing0").GetAngles().z-180)<0.01,"stale heading on reopen")
    local0.key+=1
    clock+=0.04
    PaperFrame()
    check(paperSlots[0]==null && paperNext<0,"firing did not close paper")
    check(!paperMapBroken,"error on close")
"""

def cases():
    answer=[(n,'folded map / four different readers',PAPER) for n in chapters.IDS]
    for sector,sites in SITES.items():
        n=chapters.containing(sector).index
        for number,_ in enumerate(sites):
            start=INTRO+f"\nlocal site=roomSites[{number}]\n"+r"""
                wall=true
                local initial=progress
                local requests=site[3]+".SpawnZombie"
                local t=Time()+300.0
                reserve=0
                a.at=site[0]+Vector(0,0,150)
                VisitSideRoom(t,[a,b],roster)
                check(!Fired(requests),"different floor")
                a.at=site[0]
            """
            scenarios=[('quiet','',1),('seen','wall=false',0),('teammate','b.at=site[2]',0),
                     ('nearby','crowd.append(Human(8,site[2]))',0),('rescuing','b.down=true',0),
                     ('panic','Director.pending=10',0),('manuscript','paperRun=true',0)]
            if number>0 or n!=1:scenarios=scenarios[:2]
            for tag,setup,count in scenarios:
                body=start+setup+f"""
                    VisitSideRoom(t+2,[a,b],roster)
                    check(Fired(requests)=={count},"room encounter")
                    wall=true
                    b.at=departure
                    b.down=false
                    crowd=[]
                    Director.pending=0
                    paperRun=false
                    VisitSideRoom(t+60,[a,b],roster)
                    check(Fired(requests)=={count},"visit retrigger")
                    check(progress==initial && !Fired("director.ForcePanicEvent"),"optional room started event")
                """
                answer.append((n,f'room {number} / {tag}',body))
    return answer
