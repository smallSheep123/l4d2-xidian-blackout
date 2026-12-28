"""Read-only street gate regression for compiled xd_signal*.bsp/.nav pairs.

Run python -B tools/check_access.py [build/trial94] [--chapter 5].
Read the physical gate and actual mission entities. Check a standing route
to every required action with the gate closed and to the exit after opening.
The lane lamps are indicators, never switches.
No generated Python scene, scripted task coordinates or game process needed.
Closed pedestrian reachability uses the NAV surface minus a 32 HU hull cut.
For bots we also exclude whole areas touched by the active NAV blocker.
This does not simulate jumping, moving cars, the Director or execute VScript.
Script-only chapters are checked for the story binding, clock and approach.
"""
import argparse
from dataclasses import dataclass
from heapq import heappop, heappush
from math import dist, cos, sin, radians, inf
from pathlib import Path
import re
import sys
from types import SimpleNamespace

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from xdu.transition_check import BSP, CHECK, CLOSET, on_nav, _Walking, check_course, navigation, one, require, walk, xyz
from xdu.action_check import line_clear, lump


@dataclass(frozen=True)
class Action:
    # The use face is measured from the BSP, with the approach given by
    # its outward unit normal. Touch / handoff anchors use the origin.
    name: str
    normal: tuple
    back: float
    above_floor: float
    callback: str = ''
    kind: str = 'func_button'


# Stand a few units inside the USE trace for a package and the 707 toy.
# The chapter 9 manuscript and chapter 11 aid box are handed over by
# proximity; neither the receiving desk nor the gate requires an extra E.
TASKS = {
    1: (Action('xd_call1', (1,0), 31, 50, 'Press(1)'),
        Action('xd_call4', (0,1), 31, 50, 'Press(4)'),),
    4: (Action('xd_street_reset', (0,1), 46, 54, 'QuietStreet()'),),
    5: (Action('xd_lock', (0,-1), 69, 57, 'BreakLock()', 'func_breakable'),),
    9: (Action('xd_call3', (0,1), 39, 50, 'Press(3)'),
        Action('xd_call4', (1,0), 39, 50, 'Press(4)'),
        Action('xd_packet', (-1,0), 68, 57, kind='func_brush')),
    11: (Action('xd_aidbox', (0,1), 50, 46, kind='func_brush'),
         Action('xd_focus_triage', (1,0), 63, 42, kind='prop_dynamic_override')),
    14: (Action('xd_express', (-1,0), 58, 53, 'TakeParcel()'),
         Action('xd_rescue_roo', (-1,0), 58, 47.5, 'RescueToy()'),),
}
NATIVE = {4,5}
STAGED = {1,14}


def bounds(data, entity):
    # The render bbox rounds half-unit heights. Collision planes do not.
    i = int(entity['model'][1:])
    rect, extra = one(data.hulls[i], entity['targetname'])
    require(not extra, 'unexpected sloped gate')
    return tuple(a+b for a,b in zip(rect, xyz(entity)*2))


def outputs(text):
    # Preserve duplicate keys, script arguments and trigger counts.
    for body in re.findall(r'\{([^{}]*)\}', text):
        kv = re.findall(r'"([^"]+)"\s*"([^"]*)"', body)
        obj = dict(kv)
        owner = obj.get('targetname', obj.get('classname'))
        for key, val in kv:
            if '\x1b' in val:
                yield (owner, key, *val.split('\x1b'))


def rect(q):
    return q[0], q[1], q[3], q[4]


def intersects(q, b, pad=0):
    l,d,z,r,t,h,ne,sw = q
    return (r>b[0]-pad and l<b[3]+pad and t>b[1]-pad and d<b[4]+pad
            and min(z,h,ne,sw)<b[5] and max(z,h,ne,sw)+72>b[2])


def overlap(a, b):
    l,d = max(a[0],b[0]), max(a[1],b[1])
    r,t = min(a[2],b[2]), min(a[3],b[3])
    if r>=l and t>=d and (r>l or t>d):
        return (l+r)/2, (d+t)/2


def contains(a, x, y):
    return a[0]<=x<=a[2] and a[1]<=y<=a[3]


def height(q, x, y):
    l,d,z,r,t,_,ne,sw = q
    return z+(ne-z)*(x-l)/(r-l)+(sw-z)*(y-d)/(t-d)


def ground(nav, x, y, z):
    return {i for i,(q,_,_) in nav.items()
            if contains(rect(q),x,y) and abs(height(q,x,y)-z)<=18}


def closed_walk(nav, leaf, starts, origin):
    # A single area can straddle the moving grille. Discarding that area
    # wholesale would conflate missing bot links with physical walls.
    fragments = {}
    for i,(q,_,_) in nav.items():
        l,d,r,t = rect(q)
        if not intersects(q,leaf,16):
            fragments[i] = [(l,d,r,t)]
            continue
        a,b = max(l,leaf[0]-16), max(d,leaf[1]-16)
        c,e = min(r,leaf[3]+16), min(t,leaf[4]+16)
        parts = [(l,d,a,t),(c,d,r,t),(a,d,c,b),(a,e,c,t)]
        fragments[i] = [p for p in parts if p[2]>p[0] and p[3]>p[1]]
    seen = {(i,p) for i in starts for p in fragments[i] if contains(p,*origin[:2])}
    pending = list(seen)
    while pending:
        i,p = pending.pop()
        for j in [i,*nav[i][2]]:
            for v in fragments[j]:
                if (j,v) not in seen and overlap(p,v):
                    seen.add((j,v))
                    pending.append((j,v))
    return seen


def route(nav, starts, where, goal, allowed, origin):
    def centre(q):
        return (q[0]+q[3])/2, (q[1]+q[4])/2, (q[2]+q[5])/2
    centres = {i:centre(nav[i][0]) for i in allowed}
    prev = {i:None for i in starts & allowed}
    costs = dict.fromkeys(prev, 0)
    todo = [(0,i) for i in sorted(prev)]
    while todo:
        d,i = heappop(todo)
        if d>costs[i]:
            continue
        if i in where:
            path = [goal]
            while prev[i] is not None:
                j = prev[i]
                q = nav[j][0]
                x,y = overlap(rect(q),rect(nav[i][0]))
                path.append((x,y,height(q,x,y)))
                i = j
            path.append((*origin[:2],height(nav[i][0],*origin[:2])))
            return path[::-1]
        for j in nav[i][2]:
            if j not in allowed:
                continue
            v = d+dist(centres[i],centres[j])
            if v<costs.get(j,inf):
                costs[j],prev[j] = v,i
                heappush(todo,(v,j))
    raise ValueError('no route')


def test_path(data, path, extra=()):
    # Add transient hulls in memory only, never write to the BSP.
    saved = data.hulls[0]
    data.hulls[0] = saved+[(b,()) for b in extra]
    try:
        report = check_course(SimpleNamespace(),path,bsp=data,step=4)
    finally:
        data.hulls[0] = saved
    bad = [q for q in report['segments'] if q['severity'] in ('blocked','review')]
    require(not bad,'BSP sweep',bad[:1])
    return round(report['length']),len(report['segments'])


def gate_signals(number, raw, named, gate):
    require('xd_release' not in raw,'obsolete release control or signal')
    relay = named('logic_relay','xd_gates_open')
    require(int(relay.get('spawnflags',0))&1 and not int(relay.get('StartDisabled',0)),
            'gate relay must start enabled and fire only once')
    require(named('logic_script','xd_story')['vscripts']==f'relay_xd_signal{number}.nut',
            'story not bound')
    clock = named('logic_timer','xd_clock')
    require(not int(clock.get('StartDisabled',0)) and float(clock['RefireTime'])>0,
            'inactive story timer')
    links = list(outputs(raw))
    needed = {('logic_auto','OnMapSpawn','xd_lane_nav','BlockNav'),
              ('xd_gates_open','OnTrigger','xd_lane_nav','UnblockNav'),
              ('xd_gates_open','OnTrigger','xd_lane_gate','Open'),
              ('xd_gates_open','OnTrigger','xd_lane_lamp','HideSprite')}
    missing = needed-{v[:4] for v in links}
    require(not missing,'missing gate I/O',missing)
    require(any(v[:5]==('xd_clock','OnTimer','xd_story','RunScriptCode','Step()')
                for v in links), 'story Step not bound')
    direct = []
    for action in TASKS[number]:
        if not action.callback:
            continue
        event = 'OnBreak' if action.kind=='func_breakable' else 'OnPressed'
        expected = action.name,event,'xd_story','RunScriptCode',action.callback
        require(any(v[:5]==expected for v in links),'missing mission callback',expected)
        if number in NATIVE:
            direct.append((action.name,event,'xd_gates_open','Trigger','','0','1'))
    # Power and parcel both have a native one-shot release for the
    # intermediate grille, never the route out of this chapter.
    pre=[v for v in links if v[2:4]==('xd_first_open','Trigger')]
    expected=[(TASKS[number][0].name,'OnPressed','xd_first_open','Trigger','','0','1')] if number in STAGED else []
    require(pre==expected,'wrong first relay',pre,expected)
    if pre:
        require(int(named('logic_relay','xd_first_open')['spawnflags'])&1,'first gate not single-use')
        for item in needed:
            first=tuple(v.replace('xd_lane_','xd_first_').replace('xd_gates_open','xd_first_open') for v in item)
            require(any(v[:4]==first for v in links),'missing first gate I/O',first)
    actual = [v for v in links if v[2:4]==('xd_gates_open','Trigger')]
    require(actual==direct,'wrong native release source or count',actual,direct)

    # The blocker cannot release the AI into a still-closed physical grille.
    def delay(name, op):
        row = one([v for v in links if v[2:4]==(name,op)],(name,op))
        require(row[:2]==('xd_gates_open','OnTrigger'),'unexpected direct gate command',row)
        return float(row[5])
    released = delay('xd_lane_nav','UnblockNav')
    require((released-delay('xd_lane_gate','Open'))*float(gate['speed'])>=96 and
            released<delay('xd_lane_gate','Kill')<delay('xd_lane_nav','Kill'),
            'navigation timing',released)


def interaction(action, entity, data):
    target = list(xyz(entity))
    solid = None
    if action.callback:
        solid = bounds(data,entity)
        axis = int(bool(action.normal[1]))
        target[axis] = solid[axis+(3 if action.normal[axis]>0 else 0)]
        flags = int(entity.get('spawnflags',0))
        if action.kind=='func_button':
            require(flags&1024 and not int(entity.get('locked',0)),action.name,'not usable')
            if 'movedir' in entity:
                yaw = radians(xyz(entity,'movedir')[1])
                require((round(cos(yaw)),round(sin(yaw)))==tuple(-a for a in action.normal),
                        action.name,'plunger faces away from approach')
            else:
                require(flags&1,action.name,'missing button travel')
        else:
            require(float(entity['health'])>0 and not flags&1,action.name,'unbreakable lock')
    elif action.name=='xd_aidbox':
        require(entity.get('Solidity')=='1' and not int(entity.get('StartDisabled',0)),
                'aid box must be visible and non-solid')
    elif action.name=='xd_packet':
        # The manuscript trace stops just outside its slot.
        target[0] -= 4
    return target,solid


def check_leaf(leaf, hulls):
    # Check the static jambs against the actual grille. Allow raised
    # sidewalks below the threshold. In chapter 11 the AABB of a long
    # sloped boundary covers the gate, but its oblique face does not.
    l,d,z,r,t,h = leaf
    for b,planes in hulls:
        if b[0]>=r or b[1]>=t or b[2]>=h or b[3]<=l or b[4]<=d or b[5]<=z+8:
            continue
        if any(min(a*l,a*r)+min(c*d,c*t)+min(w*(z+8),w*h)>=limit-.01
               for a,c,w,limit in planes):
            continue
        raise ValueError('closed grille intersects wall or jamb',leaf,b)


def audit(path, number):
    data = BSP(path)
    nav = navigation(path.with_suffix('.nav'),path.stat().st_size)
    def named(tag, name):
        return one([e for e in data.entities[tag] if e.get('targetname')==name],name)
    gate = named('func_door','xd_lane_gate')
    block = named('func_nav_blocker','xd_lane_nav')
    leaf, barrier = bounds(data,gate), bounds(data,block)
    named('env_sprite','xd_lane_lamp')
    require(block['teamToBlock']=='-1' and block['affectsFlow']=='0'
            and not int(gate['spawnflags'])&1 and xyz(gate,'movedir')==(-90,0,0)
            and float(gate['wait'])<0 and leaf[5]-leaf[2]-float(gate['lip'])>=96,
            'gate initial state or lift height')
    require(all(barrier[k]<=leaf[k] and barrier[k+3]>=leaf[k+3] for k in (0,1))
            and barrier[2]<=leaf[2] and barrier[5]>=leaf[2]+72,'undersized blocker')
    gate_signals(number,lump(path.read_bytes(),0).decode('utf8'),named,gate)
    check_leaf(leaf,data.hulls[0])

    origin = xyz(one(data.entities['info_player_start'],'spawn'))
    end = one([e for e in data.entities['info_changelevel'] if not int(e['spawnflags'])&2],'exit')
    x,y,_ = xyz(end)
    starts = ground(nav,*origin)
    goals = {i for i,(q,f,_) in nav.items() if f&CHECK and contains(rect(q),x,y)}
    require(starts and goals,'NAV endpoints')
    denied = {i for i,(q,_,_) in nav.items() if intersects(q,barrier)}
    bot = walk(nav,starts,set(nav)-denied)
    player = closed_walk(nav,leaf,starts,origin)
    require(denied and not goals&bot and not any(i in goals for i,p in player),
            'exit reachable with gate closed or inactive blocker')
    # A closet is useful while the team is on the long side of the gate.
    # At Dingxiang the padlock is just before half way and opening it
    # brings the waiting team-mate within reach. At the two shopping
    # buildings a former branch was only available just before the exit.
    rescue=data.entities['info_survivor_rescue']
    before=0
    for e in rescue:
        v=xyz(e)
        ids={k for k in on_nav(nav,*v) if nav[k][1]&CLOSET}
        require(ids and ids&walk(nav,starts,set(nav)),'unreachable rescue after opening',v)
        if ids&bot and any(k in ids and contains(piece,*v[:2]) for k,piece in player):
            before+=1
    require(len(rescue)>=3,'missing rescue set')
    require(before>=3 or number==5,'no rescue while the task gate is shut',number,before)
    dest = x,y,height(nav[min(goals)][0],x,y)
    axis = int(leaf[3]-leaf[0]>leaf[4]-leaf[1])
    # Check both edges as well as the centre. A floating indicator used
    # to catch the survivor's head near the west jamb in chapter 13.
    # Reserve 16 HU for the standing hull and 8 more for the jamb trim.
    world = _Walking(SimpleNamespace(),data,())
    lo,hi = leaf[1-axis]+24,leaf[4-axis]-24
    require(hi-lo>=64,'narrow gate',leaf)
    for lateral in [*range(int(lo),int(hi)+1,4),hi,(lo+hi)/2]:
        floor = leaf[2]
        for along in range(-48,49,4):
            p = list(xyz(gate)[:2])
            p[axis] += along
            p[1-axis] = lateral
            floor, reason, _ = world.foot(*p,leaf[2],floor)
            require(floor is not None,'raised gate clearance',p,reason)

    tasks = [(a,*interaction(a,named(a.kind,a.name),data)) for a in TASKS[number]]
    solid = [cap for a,_,cap in tasks if cap]
    after = [cap for a,_,cap in tasks if cap and a.kind!='func_breakable']
    opened = test_path(data,route(nav,starts,goals,dest,set(nav),origin),after)
    walls = [b for b,_ in data.hulls[0]]+[leaf]
    planes = {id(b):p for b,p in data.hulls[0] if p}
    for b in [leaf,*solid]:
        world.add(b,(),'access')
    approach = detours = 0
    notes = []
    for j,(action,target,cap) in enumerate(tasks):
        # The first stop in a two-shutter map must be accessible with
        # both shutters closed. Repeat the BSP sweep with the first leaf
        # in place and subtract its blocker from the AI graph as well.
        obstacles=[leaf,*solid]
        allowed=bot
        reach=player
        if number in STAGED and j==0:
            earlier=bounds(data,named('func_door','xd_first_gate'))
            first_nav=bounds(data,named('func_nav_blocker','xd_first_nav'))
            check_leaf(earlier,data.hulls[0])
            forbidden={i for i,(q,_,_) in nav.items() if intersects(q,first_nav)}
            require(forbidden,'empty first blocker')
            allowed=walk(nav,starts,bot-forbidden)
            reach=closed_walk(nav,earlier,starts,origin)
            obstacles.append(earlier)
        issues = set()
        nx,ny = action.normal
        base = target[2]-action.above_floor
        limit = 64 if action.kind=='func_button' else 88
        for offset in (0,-8,8,-16,16):
            point = (target[0]+nx*action.back-ny*offset,
                     target[1]+ny*action.back+nx*offset)
            z = world.foot(*point,base,base)[0]
            if z is None:
                issues.add('standing hull blocked')
                continue
            stand = *point,z
            ids = ground(nav,*stand)
            human = any(i in ids and contains(p,*point) for i,p in reach)
            if not human or not ids&allowed:
                issues.add('closed reach player=%s bot=%s'%(human,bool(ids&allowed)))
                continue
            eyes = *point,z+64
            sight = walls+[b for b in solid if b is not cap]
            if dist(eyes,target)>limit or not line_clear(sight,eyes,target,planes):
                issues.add('range or line of sight')
                continue
            try:
                length,grazes = test_path(data,route(nav,starts,ids,stand,allowed,origin),
                                          obstacles)
            except ValueError as error:
                issues.add(str(error))
                continue
            notes.append('%s@%s eye=%.1f'%(action.name,stand,dist(eyes,target)))
            starts,origin = ids&bot,stand
            approach += length
            detours += grazes
            break
        else:
            raise ValueError('unreachable action',action.name,tuple(target),sorted(issues))
    outgoing = test_path(data,route(nav,starts,goals,dest,set(nav),origin),after)
    return ('%s %s blocked_areas=%d closed=isolated approach=%d HU '
            'stand_to_exit=%d HU open=%d HU local_detours=%d rescue_before_gate=%d/%d' %
            ('native' if number in NATIVE else 'script', ' '.join(notes),len(denied),
             approach,outgoing[0],opened[0],detours+outgoing[1]+opened[1],before,len(rescue)))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('directory',nargs='?',type=Path)
    ap.add_argument('--trials',type=Path)
    ap.add_argument('--chapter',type=int,action='append')
    args = ap.parse_args()
    folder = args.trials or args.directory or ROOT/'build'/'trial94'
    files = {int(m[1]):p for p in folder.glob('xd_signal*.bsp')
             if (m:=re.fullmatch(r'xd_signal(\d+)\.bsp',p.name))}
    chapters = set(args.chapter) if args.chapter else set(files).intersection(TASKS)
    if not chapters:
        ap.error(f'no gate chapters in {folder}')
    failures = 0
    for n in sorted(chapters):
        try:
            require(n in TASKS,'no gate for this chapter')
            require(n in files,'missing BSP')
            print(f'{n:02} OK',audit(files[n],n))
        except (OSError,ValueError,KeyError,AssertionError) as exc:
            failures += 1
            print(f'{n:02} FAIL',exc)
    print(f'{len(chapters)-failures}/{len(chapters)} passed')
    return int(bool(failures))


if __name__=='__main__':
    raise SystemExit(main())
