"""Reconcile survivors before touching either landing leaf.

The landing, car and button geometry remains native. In campaign, ask the
story scope to check the sill at both edges of the real door-closing cycle.
"""
from source import HIDE,output

SLOTS=('ne','se','sw','nw')


def install(s):
    if s.chapter!=14 or getattr(s,'sill_guards',False):return
    guarded=getattr(s,'guarded_cars',False)
    names={e.get('targetname'):e for e in s.entities}
    for i,key in enumerate(SLOTS):
        f='ht18_'+key+'_'
        def call(event,fn):
            return output(event,'xd_story','RunScriptCode',fn+'('+str(i)+')')
        # The beam alone misses a player standing on the *outer* threshold.
        # Both results go to the same geometric occupancy check. Never close
        # a blocked door after a fixed countdown.
        if not guarded:
            names[f+'occupied']['_io']=[call('OnFalse','CabinRequest'),call('OnTrue','CabinRequest')]
            names[f+'shut']['_io']=[call('OnHitMax','CabinSealed')]
        # Relative to the actual centre of the moving floor, the decorative
        # cabin leaves sit at u=90..93 and the landing leaves at 98..104.
        # A 32-HU hull pressed against the latter can snag the u=94 sill.
        # Give the closed inner door a moving collision back at u=86..90.
        # Only CabinSealed can enable it, after both native close reports.
        # It is not a permanent obstruction, including in offline previews.
        guard='xd_sill_guard_'+str(i)
        x,y,z=map(float,names[f+'car']['origin'].split())
        sign=-1 if i<2 else 1
        l,r=sorted((x+sign*86,x+sign*90))
        s.control('func_brush',(l,y-84,z+5,r,y+84,z+103),guard,HIDE,[],
                  parentname=f+'car',StartDisabled=1,Solidity=0)
        s.boxes[-1].nav_skip=True
        for floor in range(1,8):
            e=names[f+'arrive'+str(floor)]
            # A native release at *every* stop, also during a cancelled
            # closure. It must not depend on another story tick.
            e['_io']=[output('OnTrigger',guard,'Disable'),*e['_io']]
            if not guarded:e['_io'].append(call('OnTrigger','CabinArrived'))
    s.guarded_cars=True
    s.sill_guards=True
