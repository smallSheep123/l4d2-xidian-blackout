"""Offline Python model of signal.nut Step(). Does not execute L4D2 or VScript."""

import hashlib
import json
import math
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'src'), str(ROOT/'tools')]
import campaign
import campus
import scavenge

SOURCE = (ROOT/'src/signal.nut').read_text(encoding='utf-8')
COMPACT = re.sub(r'\s+', '', SOURCE)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def extract(pattern, cast=float):
    match = re.search(pattern, COMPACT)
    check(match, f'Review changed VScript rule: {pattern}')
    return cast(match[1])


CAP = extract(r'if\(elapsed>[\d.]+\)elapsed=([\d.]+)')
HEIGHT = extract(r'fabs\(delta.z\)<([\d.]+)')
HOLD = extract(r'holdLeft<-([\d.]+)')
FIELD = extract(r'\(h.GetOrigin\(\)-exitPoint\).Length2D\(\)<([\d.]+)')


def rush(scene, count):
    jobs = [j for stage in scene.active for j in stage['goals']]
    index = 0
    cues = []

    def step(players):
        nonlocal index
        if index == len(jobs):
            return
        goal = jobs[index]
        x, y, z = goal['pos']
        if any(abs(p[2]-z)<HEIGHT and math.dist(p[:2], (x,y))<goal['radius'] for p in players):
            if goal['code'] in campaign.FRONTS:
                cues.append(goal['code'])
            index += 1

    step([jobs[1]['pos']]*count)
    check(index==0, 'Out-of-order arrival counted')
    for i, goal in enumerate(jobs):
        x, y, z = goal['pos']
        radius = goal['radius']
        check(radius in (105,155,290) and (radius==105)==(goal['code']=='ht707'), 'Wrong radius')
        for p in [(x,y,z+HEIGHT), (x+radius,y,z), (x,y,z-208)]:
            step([p]*count)
        step([])
        check(index==i, 'Wrong floor, boundary or empty team advanced')
        step([(x+radius-1,y,z)] + [jobs[min(i+1,17)]['pos']]*(count-1))
        check(index==i+1, 'Did not pass exactly one place on contact')
    step([jobs[-1]['pos']]*count)
    check(index==18 and len(cues)==3, 'Exit or encounter count wrong')
    return cues


def finale(scene, dt):
    """Test the radio, physical delivery, replacement and parallel hold gates."""
    radio, = [e for e in scene.entities if e.get('targetname') == 'xd_radio']
    rescue, = [e for e in scene.entities if e.get('targetname') == 'xd_rescue']
    check(rescue['StartDisabled'] == 1, 'Rescue starts enabled')
    check(any(k == 'FinaleEscapeStarted' and 'Depart()' in v for k, v in radio['_io']),
          'Missing radio confirmation event')
    check(any(k == 'OnEntireTeamStartTouch' and 'Finish()' in v for k, v in rescue['_io']),
          'Missing team rescue event')
    cfg=scene.scavenge
    check(cfg==scavenge.config() and cfg['hold']==HOLD and cfg['radius']==FIELD,
          'Preview differs from finale')
    need=cfg['need']
    targets={e['targetname']:e for e in scene.entities if 'targetname' in e}
    port=targets['xd_fuel_port']
    check(port['classname']=='point_prop_use_target' and port['spawnflags']==1
          and targets[port['nozzle']]['model'].endswith('radio_generator_fillup.mdl'),
          'Missing native gas target or generator cap')
    check([(k,v.split(chr(27))[:3]) for k,v in port['_io']]==[
        ('OnUseFinished',['xd_story','RunScriptCode','FuelDone()'])],
          'Fuel must be credited on completed pour only')
    check(targets['xd_fuel_tank']['population']=='river_docks_trap',
          'Tank population changed')
    check(need==len(cfg['cans'])==6 and len(set(map(tuple,cfg['cans'])))==need,
          'Supply sites must be distinct')
    for i,point in enumerate(cfg['cans']):
        t=targets[f'xd_refill{i}']
        item=targets[t['Template01']]
        check(t['classname']=='point_template' and t['spawnflags']==2 and
              item['classname']=='weapon_gascan' and
              list(map(float,item['origin'].split()))==point,'Gascan template mismatch')
    x, y = scene.end
    centre = (x, y)
    boundary = (x+FIELD, y)
    times = []
    for count in (1, 4):
        remaining = HOLD
        fuel=0
        tanks=0

        def pour(confirmed=True, completed=True):
            nonlocal fuel,tanks
            if not confirmed or not completed or fuel>=need:
                return
            fuel+=1
            if fuel==3:
                tanks+=1

        def board():
            return remaining<=0 and fuel>=need

        def tick(elapsed, players, confirmed=True):
            nonlocal remaining
            if (remaining > 0 and confirmed and elapsed > 0 and
                    any(math.dist(p, centre) < FIELD for p in players)):
                remaining -= min(elapsed, CAP)

        for _ in range(int(HOLD/dt)):
            tick(dt, [centre]*count, False)
            tick(dt, [])
            tick(0, [centre]*count)
            tick(dt, [boundary]*count)
        check(remaining == HOLD, 'Inactive or unconfirmed hold advanced')
        pour(confirmed=False)
        pour(completed=False)
        check(fuel==0,'Unconfirmed or interrupted fill credited')
        # Team A finishes the clock first. Team B finishes fuel first.
        for _ in range(need-1 if count==1 else need):
            pour()
        check(not board(),'Fuel alone unlocked rescue')
        for i in range(int(HOLD/dt)):
            tick(dt, [centre]*count)
            check(board() == (count==4 and i==int(HOLD/dt)-1),'Rescue timing or fuel gate')
            if i == int(HOLD/dt)//2:
                saved = remaining
                tick(120, [boundary]*count)
                check(remaining == saved, 'Leaving the field advanced or reset the hold')
        pour()
        pour()
        check(board() and fuel==need and tanks==1,'Duplicate award, Tank or final lock')
        times.append((i+1)*dt)
    # Three delivered, one carried, two destroyed. The stock is restored
    # after the grace period and only the two empty slots are replenished.
    delivered,loose,carried=3,0,1
    short_since=5
    def replacements(t):
        if t-short_since<cfg['respawn']:return 0
        return max(0,need-delivered-loose-carried)
    check(replacements(5+cfg['respawn']-1)==0,'Early fuel respawn')
    loose+=replacements(5+cfg['respawn'])
    check(loose==2 and replacements(30)==0,'Lost or duplicate fuel')
    return dict(hold_seconds=HOLD, radius_hu=FIELD, solo_seconds=times[0],
                four_players_seconds=times[1], paused_outside_field=True,
                gascans_required=need, fuel_and_time_both_required=True,
                replacement_seconds=cfg['respawn'], replaced_missing_cans=loose,
                interrupted_pour_credit=0, tank_at=3, tank_requests=tanks,
                radio_confirmation_event='FinaleEscapeStarted')


def report():
    for rule in ('if(exitState!=0||index!=jobs.len())return','if(exitState!=3)return',
                 'if(fabs(delta.z)<64&&d<job[4])hit=true',
                 'index++if(index==jobs.len()){OpenExit();return}',
                 'if(holdLeft<=0&&fuelCount>=fuelNeed)Board()'):
        check(rule in COMPACT, 'Missing gate: '+rule)
    chapters = []
    for i, name in enumerate(campaign.MAPS):
        scene = campus.make(i)
        script = campaign.script(scene)
        for old in ('quota','kills','teamTotal','breakLeft','budget','GetZombieKillCount','progress<need'):
            check(old not in script, 'Retired gate: '+old)
        check((i==3)==hasattr(scene,'scavenge'),'Fuel stage outside chapter four')
        check(sum(e['classname']=='weapon_gascan' for e in scene.entities)==(6 if i==3 else 0),
              'Can count or chapter changed')
        timer, = [e for e in scene.entities if e.get('targetname') == 'xd_clock']
        dt = float(timer['RefireTime'])
        check(sum(len(g['goals']) for g in scene.active) == 18 and dt == .25, 'Tasks or timer changed')
        cues = rush(scene, 1)
        check(cues==rush(scene, 4), 'Different encounters for four players')
        chapters.append(dict(map=name, objectives=18, passing_encounters=cues, required_kills=0,
                             forced_wait_seconds=0, solo_and_team_passed=True))
    return dict(scope='离线模拟单人和四人连续经过路标，验证顺序、边界和楼层。不模拟路线旅行和实战耗时。',
                source_sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in
                               (ROOT/'src/signal.nut', ROOT/'src/campaign.py',ROOT/'src/scavenge.py')},
                callback_seconds=dt, trigger_height_hu=HEIGHT, chapters=chapters,
                required_kills=0, forced_route_wait_seconds=0, finale=finale(scene,dt))


if __name__ == '__main__':
    data = report()
    out = ROOT/'dist/pacing.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print("72 ordered places, 12 encounters, no kill or route timer gates, finale verified")
