"""Seven-stop passenger lift for each corner of Haitang 18.

The two paired leaves slide into pockets beside the landing. All seven gates start shut, including in the
non-animated preview. A gate must report a complete closure to release the
platform. Only arrival outputs from the elevator can open another gate.
"""
from source import output as io, vec

# The surrounding residential wings are still laid out at the original
# elevations in haitang.rebuild. Only the lift is built at finished height.
STOPS = (6, 206, 414, 622, 830, 1038, 1246)
FINAL_STOPS = (6, 154, 310, 466, 622, 778, 934)
SHAFT_TOP = FINAL_STOPS[-1] + 141
BOARDING_GRACE = 1.2


def add(s,x,y,slot,side):
    box_start,entity_start,prop_start=len(s.boxes),len(s.entities),len(s.props)
    prefix='ht18_'+slot+'_'
    def bounds(l,d,z,r,t,h):
        if side<0:return (x-r,y-t,z,x-l,y-d,h)
        return (x+l,y+d,z,x+r,y+t,h)

    def wall(l,d,z,r,t,h,material,**kw):
        return s.box(*bounds(l,d,z,r,t,h),material,**kw)

    def logic(kind,name,events,**kv):
        s.ent(kind,x,y,111,targetname=name,out=events,**kv)

    floors=range(1,8)
    car=prefix+'car'
    bell=prefix+'bell'
    def gate(i):return prefix+f'gate{i}'
    def stop(i):return prefix+f'stop{i}'
    def button(i):return prefix+f'key{i}'
    def arrive(i):return prefix+f'arrive{i}'

    # Flush shaft liner. The moving deck and car ceiling stay inside the
    # jambs. The fixed landing thresholds leave no deep ledge in the shaft.
    wall(-114,-101,6,-102,101,SHAFT_TOP,'silver',structural=True)
    for d in (-101,89):
        wall(-102,d,6,114,d+12,SHAFT_TOP,'silver',structural=True,
             sides={int(side>0):'lift_return',2+int((side>0)==(d>0)):'lift_flank'}, mode='fit')
    inside=int(side<0)
    front=1-inside
    for d in (-89,44):
        # Full-height reveals in front of the sliding leaves.
        wall(97,d,6,114,d+45,SHAFT_TOP,'iron',structural=True,
             sides={front:'lift_right' if d==44 else 'lift_left'},mode='fit')
        wall(86,d,6,89,d+45,SHAFT_TOP,'iron',structural=True)
    wall(-114,-101,SHAFT_TOP,114,101,SHAFT_TOP+4,'stone')
    s.ent('ambient_generic',x+95*side,y,101,targetname=bell,parentname=car,
          message='buttons/button14.wav',health=7,radius=510,spawnflags=49)

    # Origins used by func_elevator are brush centres, four units above
    # landing level. Top and bottom have built-in events. Intermediate
    # info_elevator_floor entities each signal their own stop.
    s.control('func_elevator',bounds(-101,-88,6,85,88,14),car,'silver',[
        io('OnReachedBottom',arrive(1),'Trigger'),
        io('OnReachedTop',arrive(7),'Trigger')],
        bottom=vec((x-8*side,y,FINAL_STOPS[0]+4)),
        top=vec((x-8*side,y,FINAL_STOPS[-1]+4)),
        speed=145,acceleration=230,blockdamage=0,spawnflags=0)
    s.boxes[-1].mats[5]='xdu/lift_floor'
    def carpart(name,box,face,skin,collide=1):
        s.control('func_brush',bounds(*box),prefix+name,'iron',[],
                  parentname=car,Solidity=collide)
        s.boxes[-1].mats[face]='xdu/'+skin
    # The side and back liners, ceiling strips, rail and pushbuttons travel
    # with the floor. Avoid the impression of riding in the bare shaft.
    carpart('ceiling',(-101,-88,120,85,88,127),4,'lift_lamp',2)
    carpart('back',(-101,-87,14,-99,87,120),front,'lift_back')
    for k,d in enumerate((-87,85)):
        carpart('liner'+str(k),(-99,d,14,85,d+2,120),2+int((k==0)==(side>0)),'lift_side')
    carpart('rail',(-96,-74,50,-93,74,53),front,'lift_rail')
    carpart('handrail',(-90,-82,50,73,-79,53),2+front,'lift_rail')
    for v in (-65,65):
        carpart('bracket'+str(v),(-99,v-1,49,-96,v+1,54),front,'lift_rail')
    carpart('panel',(29,83,21,51,85,113),2+inside,'lift_panel')
    # Moving reveal and split cabin panels inside the stationary landing
    # leaves. Only the latter are solid and publish the closure interlock.
    # The inner pair has no collision, damage, use inputs or completion I/O.
    inner=prefix+'inner'
    for k,d in enumerate((-44,0)):
        s.control('func_movelinear',bounds(82,d,14,85,d+44,113),
                  inner,'iron',[],parentname=car,spawnflags=8,
                  movedir='0 '+('90' if k==front else '270')+' 0',
                  startposition=0,movedistance=44,speed=50,blockdamage=0)
        s.boxes[-1].mats[inside]='xdu/lift_inner'+str(1-k)
    for k,d in enumerate((-85,44)):
        carpart('return'+str(k),(80,d,14,81,d+41,113),inside,'lift_casing')
    carpart('brow',(80,-85,113,85,85,120),inside,'lift_track')
    # Both halves of the landing door must be completely closed for departure.
    logic('math_counter',prefix+'shut',[
        io('OnHitMax',prefix+'destination','GetValue','',.08)],min=0,max=2,startvalue=0)

    # A single stored destination also resolves two near-simultaneous calls
    # into one trip. Only close the open landing, never fire Close on a group
    # of idle gates (some engine builds emit a completion even when idle).
    for state in ('current','destination'):
        route=prefix+state+'_route'
        logic('math_counter',prefix+state,[io('OnGetValue',route,'InValue')],
              min=1,max=7,startvalue=1)
        events=[]
        for i in floors:
            event=f'OnCase{i:02}'
            if state=='current':
                events.extend([io(event,gate(i),'Close'),io(event,inner,'Close')])
            else:
                target={1:'bottom',7:'top'}.get(i,stop(i))
                events.append(io(event,car,'MoveToFloor',target))
        logic('logic_case',route,events,**{f'Case{i:02}':i for i in floors})

    # The non-solid strip travels *inside* the leading edge of the car. It
    # cannot touch a player standing outside a closed landing on another
    # floor. Touch events only update occupancy, never command either door.
    occupied=prefix+'occupied'
    s.control('trigger_multiple',bounds(81,-43,16,85,43,78),
              prefix+'threshold','tools/toolstrigger',[
                  io('OnStartTouch',occupied,'SetValue','1'),
                  io('OnEndTouchAll',occupied,'SetValue','0')],
              parentname=car,spawnflags=1,wait=.2,StartDisabled=0)
    # Sample once, after locking the keys. One short boarding grace avoids
    # a contact latch on an incapacitated player. No timer can reopen a
    # gate or move the car: only the two original close events release it.
    logic('logic_branch',occupied,[
        io('OnFalse',prefix+'current','GetValue'),
        io('OnTrue',bell,'PlaySound'),
        io('OnTrue',prefix+'current','GetValue','',BOARDING_GRACE)],
        InitialValue=0)
    logic('logic_relay',prefix+'depart',
          [io('OnTrigger',button(i),'Lock') for i in floors]+[
              io('OnTrigger',prefix+'depart','Disable'),
              io('OnTrigger',prefix+'shut','SetValueNoFire','0'),
              io('OnTrigger',occupied,'Test','',.12)])
    logic('logic_auto',prefix+'init',
          [io('OnMapSpawn',arrive(1),'Trigger','',.35)],spawnflags=0)

    for i,z in enumerate(FINAL_STOPS,1):
        if 1<i<7:
            s.ent('info_elevator_floor',x-8*side,y,z+4,targetname=stop(i),
                  out=[io('OnReachedFloor',arrive(i),'Trigger')])
        end=FINAL_STOPS[i] if i<7 else SHAFT_TOP
        if i>1:wall(86,-44,z-13,114,44,z,'stone',sides={5:'lift_sill'},mode='fit')
        wall(86,-44,z+99,114,44,end-(13 if i<7 else 0),'iron',
             sides={front:'lift_head'+str(i)},mode='fit')
        for k,d in enumerate((-44,0)):
            s.control('func_movelinear',bounds(90,d,z,96,d+44,z+99),
                      gate(i),'iron',[io('OnFullyClosed',prefix+'shut','Add','1')],
                      spawnflags=0,movedir='0 '+('90' if k==front else '270')+' 0',
                      startposition=0,movedistance=44,speed=50,blockdamage=0)
            s.boxes[-1].mats[front]='xdu/lift_leaf'+str(k)
            s.boxes[-1].mats[inside]='xdu/lift_leaf'+str(1-k)
        # Do not enable another trip until the leaves have cleared the opening.
        logic('logic_relay',arrive(i),[
            io('OnTrigger',prefix+'current','SetValueNoFire',str(i)),
            io('OnTrigger',gate(i),'Open'),
            io('OnTrigger',inner,'Open'),
            io('OnTrigger',bell,'PlaySound','',.1),
            io('OnTrigger',prefix+'depart','Enable','',1.4),
            *[io('OnTrigger',button(j),'Unlock','',1.4) for j in floors if j!=i]])
        call=[io('OnPressed',prefix+'destination','SetValueNoFire',str(i)),
              io('OnPressed',prefix+'depart','Trigger')]
        # Use activates a stationary button. Spawn locked until the initial
        # car position has been established. Identical targetnames pair the
        # exterior and interior buttons for one landing.
        # The shared lighting pass converts these untagged tuples together
        # with the rest of the hall, unlike the finished lift entities.
        s.pools.append((x+151*side,y+43*side,STOPS[i-1]+126,(92,85,69),204))
        s.ent('prop_dynamic_override',x+114*side,y+66*side,z+52,
              model='models/props_equipment/elevator_buttons.mdl',
              angles='0 0 0' if side>0 else '0 180 0',solid=0,disableshadows=1)
        s.control('func_button',bounds(114,62,z+40,118,70,z+64),
                  button(i),'lift_call',call,rendermode=10,renderamt=0,spawnflags=3073,wait=.35,sounds=14)
        # Letters and rims are printed on the face only. Keep the hit area
        # larger than the engraved number so it can be used in a hurry.
        u=35+10*((i-1)%2)
        low=49+9*((i-1)//2)
        s.control('func_button',bounds(u-4,82,low,u+4,83,low+8),
                  button(i),'iron',call,parentname=car,spawnflags=3073,
                  wait=.35,sounds=14)
        s.boxes[-1].mats[2+inside]='xdu/lift_key'+str(i)
    # Keep car headroom, door travel and the cabin's parented buttons intact.
    for o in s.boxes[box_start:]:
        o.fixed_height=True
    for e in s.entities[entity_start:]:
        e['_fixed_height']=True
    for p in s.props[prop_start:]:
        p['_fixed_height']=True
