"""Four independent native alarm cars at the edge of the campaign routes.

The game owns the car, its glass collision, chirp detection and director panic.
Keep the preview and navigation hull out of the compiled solid world.
"""
from math import hypot

from source import output


SEDAN='models/props_vehicles/cara_95sedan'
# Nominal road centre, preferred kerb and forward direction.
STREETS=(
    (9958,2520,-1,180),
    (3552,-4920,-1,0),
    (-5784,-2472,1,180),
    (-3936,8112,-1,0),
)


def _position(s,slot):
    X,Y,side,yaw=slot
    obstacles=[o.b for o in s.boxes if o.b[5]>7 and o.b[2]<86]
    roads=[o.b for o in s.boxes if o.mats[0]=='xdu/asphalt' and o.b[2]==0]
    seats=[p['origin'][:2] for p in s.props if p['origin'][2]<70 and
           p['kind'] not in ('grass','litter','glass')]
    clear=[(x,y) for name,x,y,*_ in (*s.points,*s.waypoints)]
    clear.extend(goal['pos'][:2] for stage in s.route for goal in stage['goals'])
    clear.extend((s.start,s.end,s.escape))
    for distance in range(0,1201,48):
        for dx in ((0,) if not distance else (distance,-distance)):
            x=X+dx
            for curb in (side,-side):
                y=Y+(182 if X==9958 else 144)*curb
                if min(hypot(x-u,y-v) for u,v in clear)<240:continue
                if hypot(x-s.start[0],y-s.start[1])<790:continue
                if X==9958 and x<9958:continue
                if any(x-136<r and x+136>l and y-78<t and y+78>b for l,b,_,r,t,_ in obstacles):continue
                if any(abs(x-u)<163 and abs(y-v)<96 for u,v in seats):continue
                if not any(l<=x-116 and r>=x+116 and b<=y-50 and t>=y+50 for l,b,_,r,t,_ in roads):continue
                z=max(o.b[5] for o in s.boxes if o.b[0]<x+114 and o.b[3]>x-114
                      and o.b[1]<y+48 and o.b[4]>y-48 and o.b[5]<=7)
                return x,y,z,yaw if curb==side else 180-yaw
    return None


def _alarm(s,i,x,y,z,yaw):
    name=f'xd_alarm_{i}'
    flash=name+'_flash'
    lamp=name+'_bulb'
    beam=name+'_beam'
    noise=name+'_ring'
    chirp=name+'_chirp'
    armed=name+'_armed'
    spent=name+'_spent'
    angles=f'0 {yaw} 0'
    direction=1 if yaw==0 else -1
    s.car_hulls.append((x-114,y-48,z,x+114,y+48,z+66))
    s.alarm_props.append(dict(kind='alarmcar',model=SEDAN+'.mdl',origin=[x,y,z],yaw=yaw,scale=1))
    # Unlike the scenery cars this is a physics body. Do not place a world
    # brush or a prop_static inside it. A Tank can push the whole assembly.
    s.ent('prop_car_alarm',x,y,z+3,targetname=name,model=SEDAN+'.mdl',
          angles=angles,spawnflags=256,physdamagescale=.1,rendercolor='197 145 59',
          renderamt=255,skin=0,ExplodeRadius=0,ExplodeDamage=0,
          out=[
              output('OnCarAlarmChirpStart',chirp,'PlaySound','',.12),
              output('OnCarAlarmChirpStart',lamp,'ShowSprite','',.12),
              output('OnCarAlarmChirpEnd',lamp,'HideSprite','',.54),
              output('OnCarAlarmStart',noise,'PlaySound','',0,1),
              output('OnCarAlarmStart',flash,'Enable','',0,1),
              output('OnCarAlarmStart',lamp,'ShowSprite','',0,1),
              output('OnCarAlarmStart',beam,'LightOn','',0,1),
              output('OnCarAlarmStart',lamp,'HideSprite','',.28,1),
              output('OnCarAlarmStart',beam,'LightOff','',.28,1),
              output('OnCarAlarmStart',armed,'Disable','',0,1),
              output('OnCarAlarmStart',spent,'Enable','',0,1),
              # The native car already informs the director. Hold the regular
              # route panic briefly so it cannot double up with the car horde.
              output('OnCarAlarmStart','xd_story','RunScriptCode',
                     'if(panicTime<Time()+45.0) panicTime=Time()+45.0',0,1),
              output('OnCarAlarmEnd',flash,'Disable','',0,1),
              output('OnCarAlarmEnd',lamp,'HideSprite','',0,1),
              output('OnCarAlarmEnd',beam,'LightOff','',0,1),
              output('OnCarAlarmEnd',noise,'StopSound','',0,1),
          ])
    for target,disabled,suffix in ((armed,0,'_glass_alarm'),(spent,1,'_glass')):
        s.ent('prop_car_glass',x,y,z+3,targetname=target,parentname=name,
              model=SEDAN+suffix+'.mdl',angles=angles,StartDisabled=disabled,
              solid=6,spawnflags=0,skin=0,renderamt=255,disableshadows=1)
    for target,message,flags,radius,health in [(noise,'Car.Alarm',16,3300,10),
                                               (chirp,'Car.Alarm.Chirp2',48,810,8)]:
        s.ent('ambient_generic',x,y,z+45,targetname=target,SourceEntityName=name,
              message=message,spawnflags=flags,radius=radius,health=health,pitch=100,pitchstart=100)
    for sign in (-1,1):
        for u,v,h,col in [(98,38,29,'255 172 56'),(-107,28,31,'247 41 18')]:
            s.ent('env_sprite',x+direction*u,y+sign*v,z+3+h,targetname=lamp,parentname=name,
                  spawnflags=0,model='sprites/glow.vmt',scale=.43,rendermode=9,
                  rendercolor=col,renderamt=236,framerate=10)
        s.ent('beam_spotlight',x+direction*101,y+sign*29,z+33,targetname=beam,parentname=name,
              angles=f'4 {yaw} 0',spawnflags=2,spotlightlength=228,spotlightwidth=37,
              HDRColorScale=.64,rendercolor='245 216 154',renderamt=123,rendermode=5)
    s.ent('logic_timer',x,y,z+81,targetname=flash,StartDisabled=1,UseRandomTime=0,
          RefireTime=.74,out=[output('OnTimer',lamp,'ShowSprite'),
                              output('OnTimer',beam,'LightOn'),
                              output('OnTimer',lamp,'HideSprite','',.32),
                              output('OnTimer',beam,'LightOff','',.32)])


def _ambulance(s):
    # The ambulance model has an offset rear step. Keep its tail out of the
    # doorway and move the original collision plus all three cones with it.
    hospital=next(((x,y,d) for key,x,y,w,d in s.buildings if key=='hospital'),None)
    vehicle=next((p for p in s.props if p['model'].endswith('/ambulance.mdl')),None)
    if not hospital:return
    X,Y,D=hospital
    cones=[]
    hull=None
    if vehicle:
        ox,oy,_=vehicle['origin']
        if hypot(X-ox,Y-oy)<1800:return
        hull=next((o for o in s.boxes if o.b[0]+o.b[3]==2*ox and o.b[1]+o.b[4]==2*oy
                   and o.mats==['tools/toolsnodraw']*6),None)
        if not hull:return
        cones=[p for p in s.props if p['kind']=='cone' and abs(p['origin'][0]-ox)<83 and p['origin'][1]==oy-207]
    y=Y-D//2-230
    for offset in (456,540,372,612,680,-664,-730):
        x=X+offset
        if any(l<x+150 and r>x-81 and b<y+126 and t>y-188 and z<110 and h>7
               for l,b,z,r,t,h in (o.b for o in s.boxes)):continue
        if any(abs(px-x)<146 and abs(py-y+33)<176 for _,px,py,*_ in s.waypoints):continue
        if any(abs(p['origin'][0]-x)<172 and abs(p['origin'][1]-y+33)<236 and
               p['origin'][2]<80 and p['kind'] not in ('grass','litter') for p in s.props):continue
        h=max((o.b[5] for o in s.boxes if o.b[0]<=x<=o.b[3] and o.b[1]<=y<=o.b[4] and o.b[5]<=7),default=0)
        bounds=(x-55,y-161,h,x+64,y+107,h+98)
        # A redesigned street may have filtered the old parking bay entirely.
        # Place one complete vehicle assembly even when there is none to move.
        from dressing import MODELS
        if vehicle:
            vehicle.update(origin=[x,y,h],yaw=0)
            hull.b=bounds
        else:
            s.prop('car',MODELS['car'][2],x,y,h,0)
            s.box(*bounds,'tools/toolsnodraw')
        for i in range(3):
            pt=[x+119,y-130+i*96,h]
            if i<len(cones):cones[i]['origin']=pt
            else:s.prop('cone',MODELS['cone'][0],*pt,77*i)
        return


def dress(s):
    _ambulance(s)
    s.alarm_props=[]
    s.car_hulls=[]
    for p in s.props:
        if p['kind']=='car' and '82hatchback' in p['model']:
            p['kind']='hatchback'
    for i,slot in enumerate(STREETS,1):
        point=_position(s,slot)
        if point is not None:_alarm(s,i,*point)
    return s.alarm_props

