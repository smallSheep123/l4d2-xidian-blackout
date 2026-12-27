"""Read-only audit of campus shells. Run from repo with .venv/Scripts/python tools/spacing_check.py.

Reports are in Source Hammer units. Positive gaps are horizontal clearances
between the nearest pair of boxes. Negative gaps give the least horizontal
translation to separate those two boxes. This is not a walkability proof.
"""
import sys
from pathlib import Path
import math
import json
import itertools
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
sys.dont_write_bytecode = True
import campus
import source
import precinct
WING_NAMES={r[0] for r in precinct.WINGS}


def scene():
    # Tag the creating building during scene generation. Keep only boxes still
    # present at the end, since some placeholder wings are replaced later.
    original = source.Scene.box
    def traced(self, *args, **kw):
        obj = original(self,*args,**kw)
        f = sys._getframe(1)
        while f:
            module, func = f.f_globals.get('__name__'), f.f_code.co_name
            if module == 'campus' and func == 'build':
                obj.audit = f.f_locals['key']
                break
            if module == 'precinct' and func == 'construct':
                # After the footprint loop, 'title' names a court, which
                # never matches the building inventory in main().
                obj.audit = f.f_locals.get('title')
                break
            if module == 'districts' and func == 'residences':
                obj.audit = '竹园23号楼'
                break
            if module == 'facades' and func == 'secondary':
                obj.audit = f.f_locals['self'].key
                break
            if module == 'facades' and func == 'box':
                obj.audit = f.f_locals['self'].key
                break
            if module in ('innovation','arena','annex','xinyuan'):
                obj.audit = dict(innovation='hall',arena='sport',annex='mus',xinyuan='xy1')[module]
                break
            if module == 'approach' and func == 'dress':
                if obj.b[2]>=221:
                    obj.audit = f.f_locals.get('title')
                break
            if module == 'dining' and func == 'details':
                obj.audit = f.f_locals['key']
                break
            if module == 'campus' and func == 'make':
                break
            f = f.f_back
        return obj
    source.Scene.box = traced
    try:
        return campus.make(0)
    finally:
        source.Scene.box = original


def family(name):
    if name in WING_NAMES:
        return {'图':'lib','办':'admin'}.get(name[0],name[0].lower())
    if name.startswith('信远Ⅱ区'):
        return 'xy2'
    if name.startswith('网安大楼'):
        return 'hall'
    return name


def measure(a,b):
    dx = max(a[0]-b[3], b[0]-a[3])
    dy = max(a[1]-b[4], b[1]-a[4])
    return round(math.hypot(max(dx,0),max(dy,0)),1) if min(dx,dy)>0 else max(dx,dy)


def scan(groups,limit):
    result={}
    for a,b in itertools.combinations(sorted(groups),2):
        if measure(groups[a],groups[b]) > limit:
            continue
        result[a,b]={'a':a,'b':b,'same_building':family(a)==family(b),
                     'envelope':measure(groups[a],groups[b])}
    return result


def main():
    s = scene()
    bounds = {}
    for name,x,y,w,d,*rest in [*s.buildings,*s.survey_blocks,('竹园23号楼',*campus.xy(919,856),1700,1094)]:
        bounds[name]=(x-w//2,y-d//2,0,x+(w+1)//2,y+(d+1)//2,2500)
    boxes=defaultdict(list)
    for o in s.boxes:
        n = getattr(o,'audit',None)
        if n in bounds and not o.owner and o.b[5]>18 and not source.decoration(o):
            boxes[n].append(o.b)
    # Broad phase uses actual geometry, including nonrectangular wings,
    # projections, and exterior stair runs beyond the design envelopes.
    extent={n:tuple((min if i<3 else max)(b[i] for b in group)
                    for i in range(6)) for n,group in boxes.items()}
    pairs = scan(extent,420)
    for k,rec in pairs.items():
        rec['envelope']=measure(bounds[k[0]],bounds[k[1]])
        for a in boxes[k[0]]:
            if measure(a,extent[k[1]])>420:
                continue
            for b in boxes[k[1]]:
                z=max(a[2],b[2])
                if min(a[5],b[5])<=z:
                    continue
                dist=measure(a,b)
                if dist>420:continue
                levels=['ground' if z<80 else 'upper']
                if z<80 and min(a[5],b[5])>=130:
                    levels.append('tall_ground')
                for level in levels:
                    if dist<rec.get(level,9999):
                        rec[level]=dist
                        rec[level+'_boxes']=(a,b)
                        rec[level+'_point']=[round((max(a[i],b[i])+min(a[i+3],b[i+3]))/2) for i in range(2)]
    rows=sorted([r for r in pairs.values() if min(r.get('ground',999),r.get('upper',999),r['envelope'])<=420],
                key=lambda r:r.get('ground',999))
    data={'design_bounds':bounds,'shell_bounds':extent,
          'no_remaining_boxes':[k for k in bounds if not boxes[k]],'pairs':rows}
    (ROOT/'build').mkdir(exist_ok=True)
    (ROOT/'build/spacing.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    print(len(bounds),'shells. Removed or untracked:',data['no_remaining_boxes'])
    for r in rows:
        if min(r.get('ground',999),r.get('upper',999),r['envelope'])<158:
            print('*' if r['same_building'] else ' ',r['a'],r['b'],'ground',r.get('ground'),'tall',r.get('tall_ground'),
                  'upper',r.get('upper'),'nominal',r['envelope'],r.get('ground_point'))


if __name__ == '__main__':
    main()
