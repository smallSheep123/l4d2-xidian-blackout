"""Source-independent regressions for cabin occupancy, handover and door I/O."""
if __package__:
    from .focus_cases import INTRO
else:
    from focus_cases import INTRO

def cases():
    results=[]
    for rid,slot in enumerate(('ne','se','sw','nw')):
        intro=INTRO+f"""
        local id={rid}, f="ht18_{slot}_",dir=id<2?-1:1
        local floor=id<2?1:7
        local car=Entities.FindByName(null,f+"car")
        local at=Vector(5100,-950,cabinLanding[floor-1])
        car.SetOrigin(at)
        a.at=at+Vector(0,2,4)
        b.at=at+Vector(-52*dir,-48,4)
        bot.at=at+Vector(103*dir,0,-4)
        local saved=a.at
        """
        def add(name,body):
            results.append((14,'lift '+slot+' '+name,intro+body))
        add('doorway bot',r"""
          CabinRequest(id);CabinRequest(id)
          check(!CabinThreshold(bot.at-at,dir),"doorway bot not seated before closing")
          check(a.at==saved && !Fired(f+"current.GetValue"),"moved a player or rushed close")
          tick();tick();tick()
          check(Fired(f+"current.GetValue")==1,"single close")
          check(!Fired(f+"destination.GetValue"),"motor started early")
          CabinSealed(id);CabinSealed(id)
          check(Fired(f+"destination.GetValue")==1,"only depart once")
          local dest=at+Vector(0,0,dir<0?540:-540)
          car.SetOrigin(dest)
          bot.at=dest-Vector(0,0,42)
          tick()
          check(fabs(bot.at.z-dest.z-6)<0.1 && a.at==saved,"recover fallen bot only")
          CabinArrived(id)
          check(cabinRide[id]==null,"arrival cleanup")
        """)
        add('human in opening',r"""
          b.at=at+Vector(dir*99,15,-4)
          local where=b.at
          CabinRequest(id)
          for(local j=0;j<14;j++)tick()
          check(!Fired(f+"current.GetValue") && !Fired(f+"destination.GetValue"),"closed on human")
          check(b.at==where && a.at==saved,"moved a human")
          b.at=at+Vector(51*dir,44,4)
          tick();tick();tick()
          check(Fired(f+"current.GetValue")==1 && !Fired(f+"destination.GetValue"),"resume after clear")
          CabinSealed(id)
          check(Fired(f+"destination.GetValue")==1,"departure")
        """)
        add('entry during closing',r"""
          CabinRequest(id);tick();tick();tick()
          b.at=at+Vector(dir*84,1,4)
          tick();CabinSealed(id)
          check(!Fired(f+"destination.GetValue") && Fired(f+"arrive"+floor+".Trigger")==1,"unsafe close")
          check(cabinRide[id]==null,"stale call")
        """)
        add('occupied on final tick',r"""
          CabinRequest(id);tick();tick()
          b.at=at+Vector(dir*109,10,-4)
          CabinSealed(id)
          check(Fired(f+"arrive"+floor+".Trigger")==1 && !Fired(f+"destination.GetValue"),"failed interlock")
        """)
        add('down at sill',r"""
          bot.down=true
          local pos=bot.at
          CabinRequest(id)
          for(local j=0;j<34;j++)tick()
          check(!Fired(f+"current.GetValue") && !Fired(f+"destination.GetValue"),"left a casualty")
          check(bot.at==pos && Fired(f+"arrive"+floor+".Trigger")==1,"cancel and unlock")
        """)
        add('call empty car',r"""
          a.at=departure;b.at=a.at;bot.at=a.at
          CabinRequest(id);tick();tick();tick()
          CabinSealed(id)
          check(Fired(f+"destination.GetValue")==1 && bot.at==departure,"stolen passenger")
          CabinArrived(id)
          check(cabinRide[id]==null,"empty arrival")
        """)
    return results
