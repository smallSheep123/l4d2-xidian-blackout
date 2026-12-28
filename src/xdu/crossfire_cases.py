"""Required objectives, co-op recovery and pressure at unforced crossings."""
from xdu import chapters
if __package__:
    from .focus_cases import INTRO
else:
    from focus_cases import INTRO

def cases():
    result=[]
    def add(ch,name,body):
        result.append((chapters.containing(ch).index,'route / '+name,INTRO+body))

    # Walk to the far side by teleport, wait longer than any old fallback,
    # press USE and send stale callbacks. No branch may award progress.
    for ch in chapters.IDS[:-1]:
        add(ch,'no early exit',r"""
            local j=index
            a.at=gateCentre-gateInto*32;tick()
            b.at=platform;bot.at=platform;a.key=32
            tick(3.0);tick(55.0);tick(270.0)
            check(!exitState && progress==0 && index==j && !Fired("xd_gates_open.Trigger"),"timed release")
            if(chapter!=5)BreakLock()
            if(chapter!=14)TakeParcel()
            tick()
            check(!exitState && !Fired("xd_gates_open.Trigger"),"wrong chapter release")
        """)
    for ch in (1,4,5,11):
        body={1:'Press(index);a.at=jobs[index].at;Press(index)',4:'QuietStreet()',5:'BreakLock()',
              11:'tick();a.at=jobs[index].at;tick()'}[ch]
        add(ch,'actual goal then gate',r"""
            local j=index
            a.at=jobs[index].at
        """+body+r"""
            check(progress==required.len() && exitState==1,"goal incomplete")
            check(Fired("xd_cue_passage.ShowHint")==1,"missing way out")
            tick(0.25)
            b.at=gateCentre+gateInto*52
            tick(0.75)
            check(Fired("xd_cue_passage.EndHint")==1,"stale direction")
            Press(j);tick(45.0)
            check(Fired("xd_gates_open.Trigger")==1,"repeated release")
        """)
    for action in ['a.down=true','a.dead=true','roster=[b,bot]']:
        add(11,'dropped case '+action,r"""
            local stand=jobs[index].at
            bot.at=stand;tick()
            a.at=stand+Vector(0,0,155);tick()
            a.at=stand;wall=true;tick()
            a.at=aidAt-Vector(0,29,56);wall=false;tick()
            check(!aidHolder && !progress,"automatic remote, bot, wall or wrong-side pickup")
            a.at=stand;tick();check(aidHolder==a,"pickup")
            local door=jobs[index].at
            a.at=stand+Vector(0,652,0);b.at=door;tick()
            a.held=true;tick();check(aidHolder==a && !aidLost,"pinned")
            a.held=false
        """+action+r"""
            tick()
            check(aidLost && !aidHolder && !exitState && progress==1,"teleported to finish")
            lit("aid")
            b.at=aidLost+Vector(0,0,112);tick()
            check(aidLost && !aidHolder,"recovered through ceiling")
            b.at=aidLost-Vector(0,0,10.45);tick()
            check(!aidLost && aidHolder==b,"recovery")
            lit("triage")
            b.at=door;wall=true;tick()
            b.at=door+Vector(0,0,97);wall=false;tick()
            check(!aidDone && !exitState,"remote handoff")
            b.at=door;tick()
            check(aidDone && !aidHolder && exitState==1 && progress==2,"replacement courier delivery")
        """)
    for ch,pt in [(1,(4820,2800,5)),(3,(-2400,5920,5)),(6,(-2800,-2150,5)),
                  (8,(-1630,2288,6)),(11,(-7316,-5110,6))]:
        start=f"""
            local zone=patrolOffset+Vector({pt[0]},{pt[1]},{pt[2]})
            bot.at=zone;tick()
            check(!crossPhase,"bot triggered an encounter")
            a.at=zone+Vector(0,0,155);tick()
            check(!crossPhase,"wrong floor")
            a.at=zone
            wall=true
            local current=progress
        """
        if ch==8:
            add(8,'quiet reading',start+r"""
                for(local j=0;j<12;j++)tick()
                check(!crossPhase,"silence broken")
                a.key=1;tick()
                check(crossPhase==1,"shot did not alert")
            """)
            start+='a.speed=180.0\n'
        if ch==11:
            add(11,'courtyard return after pickup',r"""
                a.at=jobs[index].at;tick()
                check(aidHolder==a && progress==1,"aid pickup")
                b.at=patrolOffset+Vector(-7316,-5110,6);tick()
                check(!crossPhase && !Fired("xd_court_pa.PlaySound"),"late courtyard ambush")
            """)
        add(ch,'pressure already present',start+r"""
            b.held=true;tick()
            b.held=false;tick(30.0)
            check(crossPhase==3 && !Fired("director.ForcePanicEvent") &&
                  !Fired("xd_cue_court.ShowHint"),"late ambush")
        """)
        if ch==3:
            add(ch,'auditorium once',start+r"""
                tick();tick(155.0)
                check(Fired("director.ForcePanicEvent")==1 && progress==current,"auditorium")
            """)
        else:
            add(ch,'first crossing',start+r"""
                tick()
                check(crossPhase==1 && crossLeft>=3,"no approach")
                local count=crossLeft
                for(local i=0;i<7;i++)tick(0.4)
                check(crossLeft<count && sequence>0,"no hidden spawn opportunity")
                if(chapter==11){
                    a.at=patrolOffset+Vector(-6176,-3420,3)
                    tick(9.5)
                    check(crossPhase==2 && Fired("xd_cue_court.ShowHint")==1 && progress==current,"second wave")
                    CargoMap(a,0,a.at,Vector(1,0,0),Vector(0,-1,0),Vector(0,0,1))
                    check(cargoInk[0]==4,"courtyard map note")
                    wall=false;b.at=jobs[index].at;tick()
                    CargoMap(a,0,a.at,Vector(1,0,0),Vector(0,-1,0),Vector(0,0,1))
                    check(aidHolder==b && cargoInk[0]==3 && progress==current+1,"courtyard hid the aid carrier")
                    current++
                }
                b.down=true;tick(1.2);b.down=false
                check(crossPhase==3 && crossLeft==0,"rescue window")
                tick(31.0)
                check(crossPhase==3 && progress==current,"backtrack")
            """)
    return result
