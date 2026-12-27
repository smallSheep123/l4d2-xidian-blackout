"""Chapter four only. Positions and prompts are shared with the preview."""
from source import HIDE, output


def config():
    from campus import FINALE
    x,y=FINALE
    def p(dx,dy,z):
        return [x+dx,y+dy,z]
    return dict(radio=p(0,0,52), generator=p(270,24,4), nozzle=p(274,-36,59),
                cans=[p(u,v,24) for u,v in ((-762,-342),(871,-573),
                    (-855,-1178),(643,-1493),(-496,-2050),(294,-2486))],
                tank=p(-210,-2912,12),need=6,hold=60,radius=1180,pour=2.0,respawn=12)


def add(s):
    assert s.chapter==3
    cfg=s.scavenge=config()
    e=s.ent
    # Same generator, filler and relative position as the stock generator
    # on c4m2. The use point is on the south face, not at the model origin.
    x,y,z=cfg['generator']
    # Keep the Director and survivors away from the body, but allow the
    # point on the south face to be used at arm's length.
    s.box(x-36,y-54,0,x+39,y+85,84,HIDE)
    for name,suffix,solid in (('xd_generator','',0),('xd_filler','_fillup',0)):
        e('prop_dynamic',*cfg['generator'],model='models/props_vehicles/radio_generator'+suffix+'.mdl',
          targetname=name,angles='0 0 0',solid=solid,spawnflags=0,glowstate=0,
          glowrange=2400,glowcolor='255 157 43',disableshadows=1)
    e('point_prop_use_target',*cfg['nozzle'],targetname='xd_fuel_port',nozzle='xd_filler',
      spawnflags=1,angles='0 0 0',out=[output('OnUseFinished','xd_story','RunScriptCode','FuelDone()')])
    # Valve's river_docks_trap population is a forced Tank in c13m2.
    e('info_zombie_spawn',*cfg['tank'],population='river_docks_trap',offer_tank=1,
      angles='0 90 0',targetname='xd_fuel_tank')
    for i,(x,y,z) in enumerate(cfg['cans']):
        s.waypoints.append((f'北操场汽油桶{i+1}',x,y))
        # No loose cans during the approach. Preserve names on each separate
        # template so a destroyed or lost can can be restored independently.
        e('weapon_gascan',x,y,z,targetname=f'xd_can{i}',angles=f'0 {i*47} 0',
          model='models/props_junk/gascan001a.mdl',skin=1,spawnflags=0,
          glowstate=3,glowrange=4096,glowcolor='246 184 43')
        e('point_template',x,y,z,targetname=f'xd_refill{i}',Template01=f'xd_can{i}',spawnflags=2)
    x,y,z=cfg['nozzle']
    s.waypoints.append(('北操场发电机加油口',x,y-48))


def script(s,v):
    cfg=config()
    homes=','.join(v(p) for p in cfg['cans']) if s.chapter==3 else ''
    return [f'fuelHomes <- [{homes}]',f'fuelNeed <- {cfg["need"]}',
            f'fuelPort <- {v(cfg["nozzle"])}', f'fuelDelay <- {cfg["respawn"]}.0']
