"""Verify referenced stock assets by name. Never extract Valve assets."""
from pathlib import Path
from srctools.vpk import VPK
from collections import Counter
import sys,re,json,struct

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from campus import make
def audit(game):
    tables=list(game.glob('*/pak01_dir.vpk'))
    if not tables:raise FileNotFoundError("Pass the Left 4 Dead 2 installation folder")
    used=set()
    for p in tables:used.update(f.lower().replace(chr(92),'/') for f in VPK(str(p)).filenames())
    models=set()
    from source import prop_stream
    sizes=[];required=set()
    for i in range(4):
        s=make(i)
        models.update(p['model'].lower() for p in s.props)
        models.update(e['model'].lower() for e in s.entities if str(e.get('model','')).endswith('.mdl'))
        layers=Counter(map(prop_stream,s.props))
        assert layers['prop_static']<=4096
        required.update(p['model'].lower() for p in s.props if prop_stream(p)!='prop_dynamic_override')
        sizes.append(dict(layers))
    mod=VPK(str(root/'dist/xd_signal.vpk'))
    bundled=set(mod.filenames())
    tex=set()
    for n in bundled:
        if not n.endswith('.vmt'):continue
        for resource in re.findall(r'"\$(?:basetexture|detail|bumpmap)"\s*"([^"]+)"',mod[n].read().decode('utf8'),re.I):
            fn='materials/'+resource.lower()+'.vtf'
            if fn not in bundled:tex.add(fn)
    missing=(models|tex)-used-bundled
    invalid=[]
    for p in tables:
        package=VPK(str(p))
        for name in required:
            if name in package and not struct.unpack_from('<I',package[name].read(),152)[0]&16:
                invalid.append(name)
    report=dict(mounts=len(tables),static_instances=[r['prop_static'] for r in sizes],streams=sizes,invalid_static_flags=invalid,models=sorted(models),textures=sorted(tex),missing=sorted(missing))
    print(len(models),'model paths',len(tex),'stock texture paths, missing',sorted(missing))
    (root/'dist/stock.json').write_text(json.dumps(report,indent=2),'utf8')
    print(sizes,"invalid static flags",invalid)
    if missing or invalid:raise SystemExit(1)
if __name__=='__main__':audit(Path(sys.argv[1]))

