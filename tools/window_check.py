"""Validate a clear sight/fire line through the generated window reveals."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from campus import make
from source import HIDE,decoration
from collections import Counter

def check(s):
    walls=[o.b for o in s.boxes if not decoration(o)]
    assert not any(any('innerpane' in m for m in o.mats) for o in s.boxes)
    views=Counter()
    partial=[]
    failures=[]
    for o in s.boxes:
        face=next((i for i,m in enumerate(o.mats) if 'scare_casement_' in m),None)
        if face is None:continue
        assert decoration(o)
        b=o.b
        u,v=face//2,1-face//2
        p=[(b[i]+b[i+3])//2 for i in range(3)]
        key=min(s.buildings,key=lambda z:abs(p[0]-z[1])+abs(p[1]-z[2]))[0]
        views[key]+=1
        overlaps=[a for a in walls if a[u]<p[u]+37 and a[u+3]>p[u]-37 and a[v]<p[v]+120 and a[v+3]>p[v]-120 and a[2]<b[5] and a[5]>b[2]]
        # Shoot across the full thickness, including the clearance inside and out.
        misses=0
        for lateral in (-95,-59,0,59,95):
            for high in (11,34,60):
                if any(a[v]<p[v]+lateral<a[v+3] and a[2]<b[2]+high<a[5] for a in overlaps):
                    misses+=1
        if misses:
            record={'key':key,'p':p,'blocked_samples':misses,'obstacles':overlaps}
            (failures if misses==15 else partial).append(record)
    assert sum(views.values())==s.open_windows
    return dict(chapter=s.chapter+1,windows=s.open_windows,buildings=views,partial=partial,blocked=failures)
if __name__=='__main__':
    checks=[check(make(i)) for i in range(4)]
    for row in checks:
        print(row['chapter'],row['windows'],'partially obstructed',len(row['partial']),'blocked',len(row['blocked']),row['blocked'][:1])
    Path('dist/windows.json').write_text(json.dumps(checks,indent=2),encoding='utf8')
    assert all(not row['blocked'] for row in checks)

