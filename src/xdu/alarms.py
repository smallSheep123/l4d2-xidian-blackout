"""One native physics car per selected, chapter-local parking slot.

Call install after filtering the parked body, window prop and all its static
hulls. The car alone requests a director response. The only story callback
postpones unrelated scripted encounters.
"""
from math import ceil,cos,floor,radians,sin
from types import SimpleNamespace

from source import output,quad_slices,vec

SEDAN='models/props_vehicles/cara_95sedan'
PAINT=('177 120 61','142 54 33','168 88 57','139 98 68')


def _transform(x,y,yaw):
    a=radians(yaw)
    c,d=cos(a),sin(a)
    def point(u,v):
        return round(x+u*c-v*d,4),round(y+u*d+v*c,4)
    return point


def _footprint(point,z):
    # Only the NAV raster and visibility checks consume these six-tuples.
    # A single axis-aligned hull on a diagonal road blocks part of both
    # walking lanes. Reuse the conservative strips from the campus nav pass.
    poly=[point(u,v) for u,v in ((-114,-48),(110,-48),(110,47),(-114,47))]
    xs,ys=zip(*poly)
    bounds=(floor(min(xs)),floor(min(ys)),z,ceil(max(xs)),ceil(max(ys)),z+66)
    if len(set(xs))==2 and len(set(ys))==2:
        yield bounds
    else:
        yield from quad_slices(SimpleNamespace(b=bounds,quad=poly))


def _car(s,slot,x,y,z,yaw):
    name='xd_alarm_'+str(slot)
    lamp,beam,clock,reset=[name+k for k in ('_lens','_beams','_flash','_off')]
    noise,chirp,armed,spent=[name+k for k in ('_siren','_chirp','_armed','_plain')]
    warn,remark=name+'_warning',name+'_remark'
    yaw=round(yaw%360,5)
    angles=vec((0,yaw,0))
    pt=_transform(x,y,yaw)
    s.car_hulls.extend(_footprint(pt,z))
    # Let VPhysics settle the tyres onto the deck. All dependent effects
    # use this same spawn transform, including the initially disabled pane.
    z0=z+1
    colour=PAINT[(slot-1)%len(PAINT)]
    body=SEDAN+'.mdl'
    s.ent('prop_car_alarm',x,y,z0,targetname=name,model=body,angles=angles,
          spawnflags=256,skin=0,nodamageforces=0,physdamagescale=.1,
          ExplodeDamage=0,ExplodeRadius=0,inertiaScale=1,rendercolor=colour,
          renderamt=255,out=[
              output('OnCarAlarmChirpStart',chirp,'PlaySound','',.2),
              output('OnCarAlarmChirpStart',lamp,'ShowSprite','',.2),
              output('OnCarAlarmChirpEnd',lamp,'HideSprite','',.7),
              output('OnCarAlarmStart',armed,'Disable','',0,1),
              output('OnCarAlarmStart',spent,'Enable','',0,1),
              output('OnCarAlarmStart',noise,'PlaySound','',0,1),
              output('OnCarAlarmStart',clock,'Enable','',0,1),
              output('OnCarAlarmStart',lamp,'ShowSprite','',0,1),
              output('OnCarAlarmStart',beam,'LightOn','',0,1),
              output('OnCarAlarmStart',lamp,'HideSprite','',.5,1),
              output('OnCarAlarmStart',beam,'LightOff','',.5,1),
              output('OnCarAlarmStart','xd_story','RunScriptCode','CarAlarm()',0,1),
              output('OnCarAlarmEnd',reset,'Trigger','',0,1),
              output('OnBreak',reset,'Trigger','',0,1),
          ])
    # Keep preview metadata separate from the static prop list and the
    # world. The spent pane and the armed pane are mutually exclusive.
    for target,disabled,suffix in ((armed,0,'_glass_alarm'),(spent,1,'_glass')):
        s.ent('prop_car_glass',x,y,z0,model=SEDAN+suffix+'.mdl',parentname=name,
              angles=angles,targetname=target,StartDisabled=disabled,solid=6,
              skin=0,spawnflags=0,renderamt=255,disableshadows=1)
    s.alarm_props.extend([
        dict(kind='alarmcar',model=body,origin=[x,y,z],yaw=yaw,scale=1,
             tint=tuple(map(int,colour.split()))),
        dict(kind='glass',model=SEDAN+'_glass_alarm.mdl',origin=[x,y,z],yaw=yaw,scale=1),
    ])

    for tag,msg,flags in ((noise,'Car.Alarm',16),(chirp,'Car.Alarm.Chirp2',48)):
        s.ent('ambient_generic',x,y,z0+43,targetname=tag,SourceEntityName=name,
              message=msg,spawnflags=flags,radius=4000,health=10,pitch=100,pitchstart=100)
    for side in (-1,1):
        # Local +X is forward on the 95 sedan. The two front beams are
        # inboard of the amber lenses, including on reverse-parked vehicles.
        for u,v,h,rgb in ((97,38,29,'224 162 44'),(-106,28.5,31,'255 13 19')):
            s.ent('env_sprite',*pt(u,v*side),z0+h,targetname=lamp,parentname=name,
                  model='sprites/glow.vmt',scale=.5,HDRColorScale=.7,spawnflags=0,
                  rendermode=9,rendercolor=rgb,renderamt=255,framerate=10)
        s.ent('beam_spotlight',*pt(101,side*29),z0+30,targetname=beam,parentname=name,
              angles=angles,spawnflags=2,spotlightlength=256,spotlightwidth=32,
              HDRColorScale=.5,rendercolor='252 243 226',renderamt=150,rendermode=5)
    s.ent('logic_timer',x,y,z0+75,targetname=clock,StartDisabled=1,
          RefireTime=.75,UseRandomTime=0,out=[
              output('OnTimer',lamp,'ShowSprite'),output('OnTimer',beam,'LightOn'),
              output('OnTimer',lamp,'HideSprite','',.5),output('OnTimer',beam,'LightOff','',.5)])
    # Use stock instructor/character contexts instead of permanent floating
    # signage. An individual alarm is not rearmed during the same round.
    s.ent('info_game_event_proxy',x,y,z0+81,targetname=warn,parentname=name,
          event_name='explain_disturbance',range=100,spawnflags=1)
    s.ent('info_remarkable',x,y,z0+86,targetname=remark,parentname=name,
          contextsubject='remark_caralarm')
    s.ent('logic_relay',x,y,z0+96,targetname=reset,StartDisabled=0,spawnflags=1,
          out=[output('OnTrigger',clock,'Disable'),output('OnTrigger',noise,'StopSound'),
               output('OnTrigger',lamp,'HideSprite'),output('OnTrigger',beam,'LightOff'),
               output('OnTrigger',warn,'Kill'),output('OnTrigger',remark,'Kill'),
               output('OnTrigger',name,'Disable')])
    return name


def install(s):
    """Use local coordinates only. No additional VScript name table needed."""
    slots=getattr(s,'alarm_slots',{})
    if not slots:return []
    if any(getattr(o,'alarm_slot',None) in slots for o in s.boxes) or any(
            p.get('_alarm_slot') in slots for p in s.props):
        raise ValueError('Remove the selected static car, glass and hulls before alarms.install')
    targets={'xd_alarm_'+str(k) for k in slots}
    if any(e.get('targetname') in targets for e in s.entities):
        raise ValueError('A selected alarm is already installed')
    if not hasattr(s,'car_hulls'):s.car_hulls=[]
    if not hasattr(s,'alarm_props'):s.alarm_props=[]
    arm=[]
    for slot,(x,y,z,yaw) in sorted(slots.items()):
        name=_car(s,slot,x,y,z,yaw)
        arm.append(output('OnMapSpawn',name,'Enable','',.05,1))
    s.ent('logic_auto',x,y,z+82,out=arm)
    return []
