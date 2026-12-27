"""Physical scene dressing shared by the evacuation and the approach.

Models are references into the installed game, not redistributed meshes.
The game has non-solid static props. Give cover a matching solid footprint.
"""
from math import sin,cos,radians
from .planar import beam,shaped,wall
from source import HIDE

# XY centre, width, depth and solid height relative to the original MDL pivot.
MODELS={
 'sandbags':('fortifications/sandbags_line2',0,1,32,149,46),
 'sandbags2':('fortifications/sandbags_line2b',0,1,32,149,46),
 'woodstack':(None,1,0,69,63,63),
 'hurdles':(None,1,0,69,63,63),
 'waterrack':('industrial/pallet_barrels_water01',0,0,56,61,50),
 'medbed':('unique/hospital/hospital_bed',0,0,47,99,29),
 'supplyhumvee':('vehicles/hmmwv_supply',0,-10,132,228,101),
 'trauma':('misc/triage_tent',0,0,265,380,100),
 'block':('c17/concrete_barrier001a',0,0,19,110,47),
 'screen256':('urban/fence_cover001_256',-3,0,10,255,127),
 'wire256':('urban/fence001_256',0,-2,6,255,127),
 'lampbox':('urban/flood_light001_02',0,0,0,0,0),
}
def dress(s,key,x,y,z,yaw=0,*,solid=True,variant=1):
    name={'sandbags2':'sandbags','block':'barrier','lampbox':'flood'}.get(key,key)
    if key=='bodybag':
        mdl=f'misc/bodybag_0{variant}/bodybag_0{variant}'
        z+=(1,4,6,3,1)[variant-1]
        solid=False
    else:mdl,dx,dy,w,d,h=MODELS[key]
    if key=='woodstack':
        from .rigging import timber_stack
        timber_stack(s,x,y,z,yaw,variant=variant)
    elif key=='hurdles':
        s.hurdle_cart=(x,y,yaw)
    else:
        path='models/props_'+mdl+'.mdl'
        s.prop(name,path,x,y,z,yaw)
    if key=='supplyhumvee':
        s.prop('glass','models/props_vehicles/hmmwv_supply_glass.mdl',x,y,z,yaw)
    if not solid:return
    c=cos(radians(yaw));t=sin(radians(yaw))
    def p(a,b):return (x+c*a-t*b,y+t*a+c*b)
    def body(a,b,w,d,h):
        obj=shaped(s,[p(a+u*w*.5,b+v*d*.5) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],z,z+h)
        if key in ('wire256',):obj.transparent=True
        return obj
    if h:body(dx,dy,w,d,151 if key=='trauma' else h)
