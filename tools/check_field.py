"""Read compiled chapter entities, L4D2 PVS, on-screen text and countdown tiles.

This test uses shipped files only. It does not imply a runtime brightness test.
"""
import argparse
from pathlib import Path
import re
import struct
import sys

from srctools.vtf import VTF, VTFFlags

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from xdu import chapters
from xdu.action_check import lump, vec


def check_text(n, entities, script):
    # Untranslated question marks in the chat and the BSP are regressions.
    # Squirrel's ternary operator, of course, is not a string.
    assert not any(c in entities for c in ('?', '\ufffd')), n
    assert not re.search(r'ClientPrint\([^,\n]+,\s*4\s*,', script), n
    assert 'QAwalk' not in script and 'SendToConsole(' not in script, n
    messages = re.findall(r'"([^"\n]*[\u4e00-\u9fff][^"\n]*)"', script)
    assert messages and '\ufffd' not in script
    for t in messages:
        assert not any(c in t for c in '？。，！：；·?.,;!'), (n, t)
        assert '红门' not in t
        # Most game fonts use glyphs from the simplified Chinese base set.
        t.encode('gb2312', 'strict')
    return len(messages)


def check_alarm_supports(path, by_name):
    """Every fire/smoke source sits over a rendered upper lip in the shipped BSP."""
    from check_finishes import Patches
    f = Patches(path)
    points = []
    for j, material in enumerate(('silver','stone','silver','silver')):
        fx = by_name[f'xd_boom{j}']
        particle = by_name[f'xd_smoulder{j}']
        assert fx['classname']=='env_explosion' and int(fx['spawnflags']) & 1
        assert particle['classname']=='info_particle_system'
        x,y,z = vec(fx['origin'])
        assert (x,y,z) == vec(particle['origin'])
        f.plane(3, z-3, (x-4,y-3,x+4,y+3), material)
        points.append((x,y,z))
    assert len(set(points))==4
    assert points[0][2]>max(points[1][2],points[2][2])>points[3][2]
    print('Clock tower, two parapets and console', f.patches, 'anchors', f.points,'support samples')


def check_clock(materials, by_name):
    ids = []
    assert {k for k in by_name if k.startswith('xd_seconds_')} == {'xd_seconds_'+str(i) for i in range(15)}
    for j in range(15):
        ent = by_name['xd_seconds_' + str(j)]
        assert ent['classname'] == 'env_screenoverlay'
        for i in range(1, 11):
            material = ent['OverlayName' + str(i)]
            assert ent['OverlayTime' + str(i)] == '-1'
            ids.append(material)
            desc = (materials / (material + '.vmt')).read_text('ascii')
            assert '"$basetexture" "' + material + '"' in desc
            # With the screen centre at (0.5,0.5), V is clamped outside
            # the texture. Pixels bordering the frame must stay clear.
            assert 'scale 8 9 rotate 0 translate -3.5 -0.195' in desc
            with (materials / (material + '.vtf')).open('rb') as handle:
                tile = VTF.read(handle)
                for bit in (VTFFlags.CLAMP_T, VTFFlags.CLAMP_S, VTFFlags.NO_MIP):
                    assert bit in tile.flags
                img = tile.get().to_PIL().getchannel('A')
                x0,y0,x1,y1 = img.getbbox()
                assert 0 < x0 < x1 < img.width and 0 < y0 < y1 < img.height
    assert ids == ['xdu/evac/t%03d' % t for t in range(150,0,-1)]
    print('Countdown', len(ids), 'ordered, edge-clamped tiles with clear crosshair')


def pvs_row(vis, i, count):
    off, = struct.unpack_from('<I', vis, 4 + i*8)
    data = bytearray()
    while len(data) < (count+7)//8:
        token = vis[off]
        off += 1
        if token:
            data.append(token)
        else:
            assert 0 < vis[off] <= 255
            data += bytes(vis[off])
            off += 1
    assert len(data) == (count+7)//8
    return int.from_bytes(data, 'little')


def check_fuel(blob, by_name, script):
    assert 'fuelNeed <- 13' in script
    assert 'fuelDelay <- 26' in script
    assert by_name['xd_progress']['classname'] == 'game_scavenge_progress_display'
    assert sum(e['classname'] == 'weapon_scavenge_item_spawn' for e in by_name.values()) == 13
    for i in range(13):
        emitter = by_name[f'xd_can_{i}']
        assert emitter['classname'] == 'weapon_scavenge_item_spawn'
        assert by_name[f'xd_refill{i}']['Template01'] == emitter['targetname']
        assert emitter['model']=='models/props_junk/gascan001a.mdl'
        assert float(emitter.get('modelscale',1))==1
        for slot in range(4):
            pin = by_name[f'xd_fold{slot}_{i}']
            assert pin['Solidity'] == '1' and pin['StartDisabled'] == '1'
    assert not any(k.startswith('xd_halo_') for k in by_name)
    assert 'm_flModelScale' not in script and 'xd_halo_' not in script
    a,b,c,d = vec(re.search(r'fuelLimits <- \[([^\]]+)\]', script)[1])
    vis = lump(blob, 4)
    clusters, = struct.unpack_from('<I', vis)
    relevant = set()
    all_leaves = set()
    for _,j,_,x0,y0,z0,x1,y1,z1,*_ in struct.iter_unpack('<ihH6h4Hhh',lump(blob,10)):
        if j < 0: continue
        all_leaves.add(j)
        if x0 <= c+48 and x1 >= a-48 and y0 <= d+48 and y1 >= b-48:
            relevant.add(j)
    assert all_leaves == set(range(clusters)) and relevant and len(relevant) < clusters
    needed = sum(1 << j for j in relevant)
    for j in range(clusters):
        present = pvs_row(vis,j,clusters)
        assert present & needed == needed and present & (1<<j), j
    print('Fuel 13 emitters, native weapon outlines at all ranges, 52 folded-map pins')
    print('Compiled PVS',clusters,'view clusters x',len(relevant),'fuel clusters checked')


def check_focus(n,blob,by_name,script):
    """Use the actual BSP and deployed script. A named but hidden-by-PVS
    target or a disabled prop accidentally casting a shadow fails this test.
    """
    import json
    spec=re.search(r'^focusSet <- (.*)$',script,re.M)[1]
    grouped=json.loads(re.sub(r'\[("[a-z]+")\]=',r'\1:',spec))
    chart=json.loads(re.search(r'^chartGoals <- (.*)$',script,re.M)[1])
    actions={1,2}
    expected={4:{'alarm'},5:{'lock'},11:{'aid','triage'},13:{'parcel'},9:{'paper','switch','drop','case'},14:{'toy'},15:{'radio','truck'}}
    assert set(grouped)==expected.get(n,{'switch'} if n in actions else set())
    assert len(chart)==(4 if n==9 else 3 if n==11 else 2 if n in actions|{4,5,13,14,15} else 1)
    assert len(set(map(tuple,chart)))==len(chart)
    assert all(0<x<1024 and 0<y<1024 for x,y in chart)
    for slot in range(4):
        for prefix in ('board','spot','bearing','goal'):
            pin=by_name[f'xd_{prefix}{slot}']
            assert pin['classname']=='func_brush'
            assert pin['StartDisabled']=='1' and pin['Solidity']=='1'
    actual={key for key in by_name if key.startswith('xd_focus_')}
    wanted=set()
    centres=[]
    for role,models in grouped.items():
        assert models==[['xd_focus_'+role,0,0,1]],(n,role,models)
        assert 'm_flModelScale' not in script
        for key,minimum,limit,scale in models:
            ent=by_name[key]
            if scale:
                wanted.add(key)
                assert ent['classname']=='prop_dynamic_override'
                for field in ('glowstate','solid','renderamt'):
                    assert ent[field]=='0'
                assert ent['disableshadows']=='1' and ent['rendermode'] in ('1','2')
                assert int(ent['glowrange'])==limit and int(ent['glowrangemin'])==minimum
                assert abs(float(ent['modelscale'])-scale)<.0001
                assert role!='release'
            else:
                assert ent['classname']=='func_brush' and ent['Solidity']=='1'
                assert not limit and not minimum
            centres.append(vec(ent['origin']))
    assert actual==wanted,(n,actual^wanted)
    if not centres:return
    vis=lump(blob,4)
    clusters,=struct.unpack_from('<I',vis)
    seen=set()
    leaves=[(j,x0,y0,x1,y1) for _,j,_,x0,y0,z0,x1,y1,z1,*_ in
            struct.iter_unpack('<ihH6h4Hhh',lump(blob,10)) if j>=0]
    for x,y,z in centres:
        inside={j for j,l,b,r,t in leaves if l<=x<=r and b<=y<=t}
        assert inside,(n,x,y)
        seen.update(inside)
    needed=sum(1<<j for j in seen)
    for j in range(clusters):
        present=pvs_row(vis,j,clusters)
        assert present&needed==needed,(n,j)
    print('Objectives',n,sorted(grouped),'PVS',clusters,'x',len(seen))


def check_cut(build, by_name, raw):
    import math
    # Repeated output keys must all survive BSP serialization.
    relays = [r for r in re.findall(r'\{(.*?)\}',raw,re.S) if '"targetname" "xd_final_cut"' in r]
    assert len(relays)==1
    events = [v.split('\x1b') for v in re.findall(r'"OnTrigger" "([^"]*)"',relays[0])]
    def when(name, action):
        return [float(t) for n,a,_,t,k in events if n==name and a==action and k=='1']
    for i,(start,stop) in enumerate(((0.,1.90),(1.903,3.77),(3.773,5.40))):
        tag='xd_cut'+str(i)
        shot=by_name[tag]
        assert shot['target_entity']==tag+'_to'
        end=by_name[shot['target_entity']]
        assert shot['classname']==end['classname']=='point_viewcontrol_multiplayer'
        assert shot['spawnflags']=='0' and end['spawnflags']=='1'
        assert 65<float(shot['fov'])<90
        assert math.dist(vec(shot['origin']),vec(end['origin']))>120
        assert when(tag,'Enable')==[start] and when(tag,'Disable')==[stop]
        move,=when(tag,'StartMovement')
        assert start<move<start+.05 and abs(move+float(shot['interp_time'])-stop)<.05
    for i,t in enumerate((1.14,2.36,3.06,4.59)):
        assert when('xd_boom'+str(i),'Explode')==[t]
        assert when('xd_smoulder'+str(i),'Start')==[t]
    assert when('xd_flare','StartOverlays')==[4.69]
    assert when('xd_flare','SwitchOverlay')==[4.76,4.85,4.93,5.01,5.08,5.15,5.22]
    assert when('xd_flare','StopOverlays')==[9.1]
    for n in range(1,9):
        key=by_name['xd_flare']['OverlayName'+str(n)]
        assert key=='xdu/evac/burn'+str(n)
        for ext in ('.vmt','.vtf'):
            assert (build/'addon/materials'/(key+ext)).is_file()
    print('Compiled timeout: 3 moving camera pairs, 4 bursts, 8 finite overlay steps')


def check_carrier(n,by_name):
    parent,band,count=('xd_packet','xd_folio_straps',7) if n==9 else ('xd_plush','xd_mascot_straps',2)
    obj=by_name[parent]
    straps=by_name[band]
    assert straps['parentname']==parent and straps['origin']==obj['origin']
    assert straps['StartDisabled']=='1'
    assert obj['Solidity']==straps['Solidity']=='1'
    for slot in range(4):
        for state in range(1,count+1):
            ent=by_name[f'xd_slip{slot}_{state}']
            assert ent['Solidity']==ent['StartDisabled']=='1'
    print(n,'portable item, non-solid straps, per-player map states',count*4)


def main(build):
    labels = 0
    for n in chapters.IDS:
        name = f'xd_signal{n}'
        blob = (build/'trial94'/(name+'.bsp')).read_bytes()
        script = (build/'addon/scripts/vscripts'/('relay_'+name+'.nut')).read_text('utf8')
        raw = lump(blob,0).decode('utf8')
        labels += check_text(n, raw, script)
        by_name = {}
        for record in re.findall(r'\{(.*?)\}', raw, re.S):
            ent = dict(re.findall(r'"([^"]+)" "([^"]*)"',record))
            if 'targetname' in ent:
                by_name[ent['targetname']] = ent
        check_focus(n,blob,by_name,script)
        if n==11:
            assert vec(by_name['xd_court_pa']['origin'])==(-7326,-5160,90)
            assert by_name['xd_cue_court']['hint_target']=='xd_cue_at_court'
            assert vec(by_name['xd_cue_at_court']['origin'])==(-5054,-2257,86)
            for slot in range(4):
                assert by_name[f'xd_slip{slot}_4']['StartDisabled']=='1'
        if n not in (9,14,15):continue
        if n in (9,14):check_carrier(n,by_name)
        if n == 9:
            check_cut(build,by_name,raw)
            check_clock(build/'addon/materials', by_name)
            check_alarm_supports(build/'trial94'/(name+'.bsp'),by_name)
        elif n == 14:
            t = by_name['xd_rescue_roo']
            assert t['classname'] == 'func_button' and 'RescueToy()' in t['OnPressed']
            assert vec(by_name['xd_plush']['origin']) == (4276,-2051,965)
            assert vec(t['origin']) == (4276,-2051,981.5)
            assert 'toyAt <- Vector(4276,-2051,965)' in script
            assert '按 E 带上肥嘟嘟' in script
        else:
            check_fuel(blob, by_name, script)
    print('Chinese literals',labels,'in',len(chapters.IDS),'chapters checked')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build', type=Path, default=ROOT/'build')
    main(parser.parse_args().build)

