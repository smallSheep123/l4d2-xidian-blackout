"""Scattered obstructions on surveyed carriageways, plus the residential street.

All placement is in local Source units. The public path and the pedestrian
brick walks stay open. The stock alarm body owns its own physics and glass,
never combine that one with a solid brush or a static vehicle.
"""
from . import traffic as fleet
from .planar import shaped
from . import vehicle_finds

# Park on the surveyed road in alternating groups. Keep one side open for
# the response to the street alarm. A separate alarm car is after the bend.
PARKED=(
    ('van',2622,4450,1,151),
    ('wreck',1652,4840,1,14),
    ('bus',246,5130,1,-10),
    ('small',-1258,4742,1,-153),
    ('pickup',-2080,4093,1,26),
    ('box',-3430,3593,1,-155),
    ('dented',-3904,3325,1,9),
    ('rescue',-5310,3020,1,-174),
    ('saloon',-7040,2841,1,7),
    ('van',-9076,7562,1,3))
ALERT={401:(-9728,7715,1,177)}

# Deliberately leave courtyards, footbridges and pedestrian crossings clear.
# The Haitang wreck and the intact car share a single collision scene.
SITES={
    2:(('small',4229,3181,1,91.66),),
    3:(('small',2750,-3493,1,358.26),('pickup',-702,-956,1,140.86),
       ('wreck',-8668,1151,1,270.65)),
    4:PARKED,
    5:(('small',4926,3639,1,182.39),),
    7:(('pickup',-5816,3110,1,200.56),),
    9:(('van',-554,-2864,1,90),),
    12:(('small',77,4145,1,270),('pickup',3578,6533,1,0.84)),
    14:(('saloon',-2338,451,1,180.88),('wreck',-2042,445,1,190.88)),
}
CARGO={3:('adrenaline',1),7:('pain_pills',-1),12:('pipe_bomb',-1)}
EXTRA_ALARMS={3:{301:(-8485,3508,1,90.67)},5:{501:(2587,-1201,1,181.05)}}

def vehicles(s):
    from .sector import site
    old=s.group,s.tier
    s.group='traffic';s.tier=0
    for n in s.ch.sectors:
        alarms=ALERT if n==4 else EXTRA_ALARMS.get(n,{})
        s.alarm_slots.update({k:site(s,n,*v) for k,v in alarms.items()})
        for i,(key,x,y,z,yaw) in enumerate(SITES.get(n,())):
            x,y=site(s,n,x,y)
            body=fleet.CARS[key]
            for glass in range(1+int(body.glass)):
                name=fleet.VEHICLE+body.name+('_glass' if glass else '')+'.mdl'
                s.prop('glass' if glass else 'car',name,x,y,z,(yaw-body.axis)%360)
                if not glass and key not in ('rescue','taxi','bus'):
                    shade=i*3+7+(0 if n==4 else n)
                    s.props[-1]['tint']=fleet.PAINTS[shade%len(fleet.PAINTS)]
                if not glass and key=='pickup' and n in CARGO:
                    vehicle_finds.register(s,s.props[-1],*CARGO[n])
            for a,b,w,h in body.pieces:
                shaped(s,fleet.frame(x,y,yaw,a,b,-w,w),z,z+h)
            if key in ('wreck','dented'):
                # Thin oil leaks, with the long axis following the engine.
                q=fleet.frame(x,y,yaw,10,121,-38,33)
                s.facet([(u,v,z+.74)for u,v in q],'scare_rd_tar')
            if key in ('bus','rescue'):
                s.pools.append((x,y,151,(78,65,52) if key=='bus' else (58,79,86),405))
    s.group,s.tier=old

