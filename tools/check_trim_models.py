"""Verify the compiled trim meshes and their mounted material dependencies."""
from pathlib import Path
import sys

from srctools.vpk import VPK

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from xdu import chapters
from compiled_props import trim


def check(path):
    pack=VPK(str(path))
    materials=set()
    for ch in chapters.CHAPTERS:
        data=pack['maps/'+ch.name+'.bsp'].read()
        names=set()
        tris=0
        for model,material,_,_,_,count in trim(data):
            assert model not in names and model.startswith(f'models/xdu/trim/c{ch.index}_')
            names.add(model)
            materials.add(material)
            tris+=count
        assert bool(names)==(ch.index!=15),ch.name
        print(ch.name,len(names),'static trim meshes,',tris,'triangles')
    for name in sorted(materials):
        spec=pack[f'materials/models/xdu/trim/{name}.vmt'].read().decode('ascii').lower()
        assert spec.startswith('vertexlitgeneric') and f'"$basetexture" "xdu/{name}"' in spec
        assert f'materials/xdu/{name}.vtf' in pack,name
    print(len(materials),'shared materials')


if __name__=='__main__':
    check(Path(sys.argv[1]))
