"""Timeout at the clock. Source camera pairs and a map-local I/O timeline.

Only a failed evacuation runs this sequence. Leave the normal successful
escape in first person, including the view back at the burning tower.
"""
from math import atan2, hypot, degrees
from source import output

# Start, duration, field of view, first and last (eye, aim) pairs.
SHOTS=(
    (0.0,1.90,75,((-4120,418,1462),(-4591,-222,1702)),
                 ((-4448,273,1516),(-4570,-222,1686))),
    (1.90,1.87,84,((-3828,2208,923),(-4040,1080,808)),
                    ((-4124,1950,726),(-4056,1024,810))),
    (3.77,1.60,77,((-4086,6701,139),(-3944,6378,82)),
                    ((-3966,6549,68),(-3944,6378,86))),
)
BLASTS=(1.14,2.36,3.06,4.59)
# Time, centre tone and coverage. No music, text or replacement HUD.
BURN=((4.69,(255,179,98),80),(4.76,(255,218,167),151),
      (4.85,(242,209,163),186),(4.93,(179,97,54),190),
      (5.01,(91,45,28),215),(5.08,(45,20,16),238),
      (5.15,(16,9,7),250),(5.22,(2,2,2),255))
BLACK=BURN[-1][0]
RELEASE=5.40
DEFEAT=5.68

def aim(eye,point):
    x,y,z=(b-a for a,b in zip(eye,point))
    return '%.4f %.4f 0'%(degrees(atan2(-z,hypot(x,y))),degrees(atan2(y,x)))

def install(s):
    if s.chapter!=9:return
    events=[]
    def at(t,name,command):
        events.append((t,output('OnTrigger','xd_'+name,command,'',round(t,3),1)))

    # Endpoints only supply a transform. The active view is always explicitly
    # disabled before the next is enabled, and again before any death command.
    for i,(start,duration,fov,a,b) in enumerate(SHOTS):
        tag='cut'+str(i)
        for end,(eye,point) in enumerate((a,b)):
            s.ent('point_viewcontrol_multiplayer',*eye,
                  targetname='xd_'+tag+('_to' if end else ''),spawnflags=end,
                  angles=aim(eye,point),interp_time=duration,fov=fov,fov_rate=1,
                  **({} if end else dict(target_entity='xd_'+tag+'_to')))
        # Source dispatches identical OnTrigger keys in reverse order.
        # An earlier Disable must execute first, inside the same 30 Hz tick.
        at(start+(.003 if i else 0),tag,'Enable')
        at(start+.034,tag,'StartMovement')
        at(SHOTS[i+1][0] if i+1<len(SHOTS) else RELEASE,tag,'Disable')
    for i,t in enumerate(BLASTS):
        at(t,'boom'+str(i),'Explode')
        at(t,'smoulder'+str(i),'Start')
        at(t+10,'smoulder'+str(i),'Stop')
    at(1.14,'roll','PlaySound')
    at(3.06,'rumble','StartShake')
    at(4.57,'roll','PlaySound')
    pos=(-3944,6378,134)
    # env_fade is not consistently visible inside a multiplayer camera.
    # Use one finite map overlay, never a client command or a permanent view.
    keys={}
    for i,(start,tint,alpha) in enumerate(BURN,1):
        keys['OverlayName'+str(i)]='xdu/evac/burn'+str(i)
        keys['OverlayTime'+str(i)]=4.0 if i==len(BURN) else -1
        if i==1:at(start,'flare','StartOverlays')
        else:events.append((start,output('OnTrigger','xd_flare','SwitchOverlay',str(i),start,1)))
    at(9.1,'flare','StopOverlays')
    s.ent('env_screenoverlay',*pos,targetname='xd_flare',**keys)
    s.ent('logic_relay',*pos,targetname='xd_final_cut',StartDisabled=0,spawnflags=0,
          out=[ev for t,ev in sorted(events,key=lambda pair:pair[0])])

