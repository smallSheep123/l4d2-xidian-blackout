"""Verify dimensions in the exported campus coordinate system with a standing survivor."""
import json, sys
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from campus import make
from source import decoration
from htlift import FINAL_STOPS
from human_scale import BLOCKS, STACKS

def measure(s):
    centres={((o.b[0]+o.b[3])*.5,(o.b[1]+o.b[4])*.5,o.b[5])
             for o in s.boxes if not decoration(o)}
    steps=[o for o in s.boxes if hasattr(o,'tread_direction')]
    assert len(steps)==780 and all(not decoration(o) for o in steps)
    tallies={}
    for name,x,y,w,d in s.buildings:
        if name not in STACKS:continue
        floors=sorted((a for a in s.upper if a['stairs'] and a['bounds'][0]<x<a['bounds'][2]
                      and a['bounds'][1]<y<a['bounds'][3]),key=lambda f:f['z'])
        heights=[6]+[f['z'] for f in floors]
        assert len(floors)>=2 and tuple(heights)==FINAL_STOPS[:len(heights)]
        for i,f in enumerate(floors):
            if i:assert f['from_z']==heights[i]
            for a,b,dx,dy,width,n,run,rise in f['stairs']:
                assert (n,rise)==((13,12) if i else (17,9))
                for j in range(n):
                    u,v=a+dx*(j+.5)*run,b+dy*(j+.5)*run
                    z=f.get('from_z',0)+(j+1)*rise
                    assert (u,v,z) in centres,(name,u,v,z)
        tallies[name]=heights
    assert set(tallies)==STACKS
    doors=Counter()
    for o in s.boxes:
        a,b,z,c,d,h=o.b
        if z==112 and h==138 and d-b==14 and c-a in (80,100):
            centre=((a+c)*.5,(b+d)*.5)
            # Measure the gap between both adjacent wall returns at eye level.
            parts=[p.b for p in s.boxes if p.b[1]==b and p.b[4]==d and p.b[2]<70<p.b[5]
                   and any('inside' in m for m in p.mats)]
            # Two east library aisles have free-standing stacks instead of walls.
            if centre in ((-1974,1217),(-1974,1423)):continue
            assert parts,centre
            left=max((p[3] for p in parts if p[3]<centre[0]),default=-50000)
            right=min((p[0] for p in parts if p[0]>centre[0]),default=50000)
            assert abs((right-left)-(c-a-4))<=2,(centre,left,right)
            doors[right-left,z-6]+=1
    assert doors==Counter({(96,106):30,(76,106):28}),doors
    assert len([e for e in s.entities if e['classname']=='func_elevator'])==4
    for e in s.entities:
        if e['classname']=='func_elevator':
            assert float(e['top'].split()[2])==938 and float(e['bottom'].split()[2])==10
    for i,z in enumerate(FINAL_STOPS,1):
        gates=[o for o in s.boxes if (o.owner or {}).get('targetname','').endswith('_gate'+str(i))]
        assert len(gates)==8 and all((o.b[2],o.b[5])==(z,z+99) for o in gates)
    return dict(chapter=s.chapter+1,heights_hu=tallies,solid_internal_treads=len(steps),
                floor_1_doorways={f'{k[0]}x{k[1]}':v for k,v in sorted(doors.items())},
                elevator_floors=FINAL_STOPS,car_clearance_at_door=91)

if __name__=='__main__':
    reports=[]
    for i in range(4):
        reports.append(measure(make(i)))
    print(reports[0])
    (ROOT/'dist/body.json').write_text(json.dumps(reports,indent=2)+'\n','utf8')
