"""Flight 707. The last campus shuttle takes the entire truck with it.

Keep the collision hull on the ground. Only the two visible, non-solid
vehicle meshes ride the sling, after the native escape has been awarded.
"""
from source import HIDE, output
from .clock_cut import aim

# Camera paths are relative to the parked truck, looking across the track.
# The first lens is on the same side of the fence as the mascot's case.
SHOTS = (
    (0, 56, ((-179,-277,55),(-144,-208,51)), ((-147,-259,49),(-144,-208,50))),
    (1.5, 73, ((-362,-544,108),(0,0,188)), ((106,-728,287),(0,0,732))),
    (4.2, 78, ((853,-428,864),(113,0,720)), ((1483,-712,1128),(1246,0,1134))),
    (6.5, 72, ((673,-958,838),(1260,0,1140)), ((1150,-1420,443),(2494,0,1568))),
)
RELEASE = 9.0
# Start the native stats fade while the last camera is still active.
# The client needs several seconds to bring up its escape card.
STATS = 8.35
CAMERA_OFF = 14.0


def credits():
    """Restrained lettering behind the game's white statistics crawl."""
    from materials import canvas, label
    im,d=canvas('#000000',1024,256)
    red,amber='#74241f','#965923'
    label(d,(512,100),'西 电     失 联',684,140,red)
    d.ellipse((499,94,525,120),fill=amber)
    for radius in (30,45,60):
        b=(512-radius,107-radius,512+radius,107+radius)
        for a in (-36,144):
            d.arc(b,a,a+72,fill=red,width=6)
    for x in (62,804):
        d.line((x,210,x+158,210),fill=red,width=3)
        d.ellipse((x-6,204,x+6,216),fill=amber)
        d.ellipse((x+152,204,x+164,216),fill=amber)
    label(d,(444,208),'X I D I A N   B L A C K O U T',386,30,red)
    d.rounded_rectangle((675,188,759,228),6,fill=amber)
    label(d,(717,207),'707',69,32,'#100a07')
    return im


def destination_board():
    from materials import canvas, label
    im,d=canvas('#152025',512,128)
    d.rounded_rectangle((3,3,508,124),12,outline='#8b9e97',width=5)
    d.rounded_rectangle((15,15,180,112),5,fill='#eab14f')
    label(d,(97,58),'707',146,82,'#191e1b')
    label(d,(342,59),'末班校车',282,63,'#ffd271')
    return im


def install(s):
    x,y,z=s.scavenge['truck']
    def at(a,b,c):return x+a,y+b,z+c
    def bounds(l,b,h,r,t,H):return (*at(l,b,h),*at(r,t,H))
    events=[]
    def cue(t,name,action,value=''):
        events.append((t,output('OnTrigger','xd_'+name,action,value,round(t,3),1)))

    # Translation of the hoist composes with the climb out over the field.
    for name,ang,span,speed,parent in (
        ('flight','-19 0 0',2720,560,{}),
        ('winch','-90 0 0',480,210,{'parentname':'xd_flight'})):
        s.control('func_movelinear',bounds(-3,-3,54,3,3,60),'xd_'+name,HIDE,[],
                  movedir=ang,movedistance=span,speed=speed,spawnflags=8,
                  startposition=0,blockdamage=0,**parent)
        s.boxes[-1].nav_skip=True
    cue(1.63,'winch','Open')
    cue(3.98,'flight','Open')

    # Keep the authored position, pivot, shadow and glass registration.
    parts=[p for p in s.props if tuple(p['origin'])==(x,y,z) and 'hmmwv_supply' in p['model']]
    assert len(parts)==2
    for p in parts:
        s.props.remove(p)
        s.ent('prop_dynamic_override',x,y,z,model=p['model'],angles=f"0 {p['yaw']} 0",
              targetname='xd_shuttle_'+p['kind'],parentname='xd_winch',
              solid=0,disableshadows=1,fademindist=-1)
    s.ent('prop_dynamic_override',*at(12,0,300),targetname='xd_pilot',parentname='xd_winch',
          model='models/props_vehicles/chopper_generic.mdl',DefaultAnim='hover',
          angles='0 0 0',StartDisabled=1,solid=0,disableshadows=1,fademindist=-1)
    cue(.04,'pilot','Enable')
    cue(.1,'pilot','SetAnimation','hover')
    for a in (-61,61):
        for b in (-37,37):
            s.control('func_brush',bounds(a-2,b-2,59,a+2,b+2,349),
                      'xd_sling','silver',[],parentname='xd_winch',StartDisabled=1,Solidity=1)
            s.boxes[-1].nav_skip=True
    cue(.04,'sling','Enable')
    s.control('func_brush',bounds(-56,-41,101,56,-36,129),'xd_bus_board',
              'iron',[],parentname='xd_winch',StartDisabled=1,Solidity=1)
    plate=s.boxes[-1]
    plate.nav_skip=True
    plate.mats[2]=plate.mats[3]='xdu/signal__707'
    cue(.04,'bus_board','Enable')
    for off,color,tag in [((121,-52,352),'242 243 215','nose'),
                          ((-321,-13,402),'255 57 26','tail')]:
        s.ent('env_sprite',*at(*off),parentname='xd_winch',targetname='xd_'+tag,
              model='sprites/glow01.vmt',rendercolor=color,rendermode=9,scale=.8,
              renderamt=232,spawnflags=0)
    # Rim lights travel with the sling. Keep them off during play.
    for pos,rgb,radius in [((70,-128,403),'156 208 255',285),
                           ((-62,-123,126),'255 185 98',220)]:
        s.ent('light_dynamic',*at(*pos),targetname='xd_rim',parentname='xd_winch',
              _light=rgb+' 155',rendercolor=rgb,brightness=3,distance=radius,
              angles='0 0 0',_inner_cone=0,_cone=0,style=0,spawnflags=2)
    s.ent('logic_auto',*at(0,0,135),spawnflags=0,out=[output('OnMapSpawn','xd_rim','TurnOff')])
    cue(.1,'rim','TurnOn')
    cue(RELEASE,'rim','TurnOff')
    cue(.1,'nose','ShowSprite')
    for i in range(10):
        cue(.2+i*.88,'tail','ShowSprite')
        cue(.36+i*.88,'tail','HideSprite')
    s.ent('beam_spotlight',*at(111,-21,340),angles='61 -36 0',spawnflags=2,
          parentname='xd_winch',targetname='xd_search',spotlightlength=900,
          spotlightwidth=100,rendercolor='210 235 255',renderamt=136,rendermode=5)
    cue(0,'search','LightOn')
    cue(6.4,'search','LightOff')
    s.ent('ambient_generic',*at(0,0,138),targetname='xd_rotor',spawnflags=17,
          message='vehicles/helicopter/helicopter_loop09louder.wav',health=7,radius=3200)
    cue(0,'rotor','PlaySound')
    cue(7.15,'rotor','FadeOut','1.6')
    cue(RELEASE,'rotor','StopSound')
    # The mascot is visible even when the chapter was started from the menu.
    cue(0,'plush','Enable')
    cue(0,'stitch*','Enable')
    for i,(start,fov,first,last) in enumerate(SHOTS):
        stop=SHOTS[i+1][0] if i+1<len(SHOTS) else RELEASE
        name='aircam'+str(i)
        for end,(eye,point) in enumerate((first,last)):
            s.ent('point_viewcontrol_multiplayer',*at(*eye),
                  targetname='xd_'+name+('_to' if end else ''),spawnflags=end,
                  angles=aim(eye,point),interp_time=stop-start,fov=fov,fov_rate=1,
                  **({} if end else dict(target_entity='xd_'+name+'_to')))
        cue(start+.003,name,'Enable')
        cue(start+.04,name,'StartMovement')
        cue(stop if i+1<len(SHOTS) else CAMERA_OFF,name,'Disable')
    s.ent('logic_relay',*at(0,0,135),targetname='xd_last_bus',spawnflags=0,
          out=[event for _,event in sorted(events,key=lambda pair:pair[0])])
