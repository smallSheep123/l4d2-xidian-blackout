"""Recreate the original mission outline models. Optional when rebuilding the VPK.

Use mdlc v0.7.2 (https://github.com/MoRanYue/mdlc/releases/tag/v0.7.2)
with --compiler path/to/mdlc. No installed game art is read.
"""
from pathlib import Path
import argparse, math, shutil, struct, subprocess, sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from source import Scene
from xdu import handgoods, plush, courier, scenario, switchgear

def geometry():
    yield 'paper',handgoods.pages(),(0,0,0)
    yield 'drop',handgoods.faces('xd_packet'),(0,0,0)
    yield 'toy',plush.faces(east=True),(0,0,17)
    s=Scene()
    s.group='scenario'
    s.tier=0
    s.chapter=9
    s.pools=[]
    x,y,_=courier.RECEIPT
    s.course=[(x-72,y,5)]
    courier.station(s)
    def boxes(objects):
        for o in objects:
            if not o.owner:yield from handgoods.block(*o.b,'ink')
    yield 'case',boxes(s.boxes),(x+11,y,42.5)
    s=Scene()
    s.pools=[]
    s.chapter=9
    details=[]
    s.facet=lambda q,m:details.append((q,m))
    task={'pos':(284,48,-50),'i':12}
    scenario.panel(s,task,2)
    o=next(b for b in s.boxes if b.owner)
    assert switchgear.mount(s,o,1,1,task['panel'])==(17,0,0)
    g=list(boxes(s.boxes[2:]))+details
    for pts,m in switchgear.moving(o.owner):
        g.append(([(x+14,y,z) for x,y,z in pts],m))
    yield 'switch',g,(8.5,0,3)
    from xdu import padlock,pharmacy
    yield 'lock',padlock.faces(),(0,0,0)
    yield 'aidbox',pharmacy.faces(),(0,0,0)
    yield 'parcel',handgoods.west_parcel(),(0,0,0)
    from xdu.world import Atlas
    trolley=Atlas()
    pharmacy._trolley(trolley)
    yield 'trolley',((q,m) for _,_,q,m in trolley.surfaces),pharmacy.TROLLEY

def vfmt(v):
    # QC rotates the root animation by +90 degrees. Pre-rotate authored
    # world vectors so that the in-engine bind pose matches the BSP.
    x,y,z=v
    return ' '.join('%.6f'%a for a in (y,-x,z))

def model(compiler,out,key,faces,origin):
    bind='version 1\nnodes\n0 "root" -1\nend\nskeleton\ntime 0\n0 0 0 0 0 0 0\nend\n'
    (out/'bind.smd').write_text(bind,'ascii')
    body=[bind+'triangles']
    points=[]
    for vs,_ in faces:
        q=[tuple(x-y for x,y in zip(v,origin)) for v in vs]
        for j in range(1,len(q)-1):
            a,b,c=q[0],q[j],q[j+1]
            u=[v-w for v,w in zip(c,a)]
            v=[v-w for v,w in zip(b,a)]
            n=[u[i-2]*v[i-1]-u[i-1]*v[i-2] for i in range(3)]
            scale=math.hypot(*n)
            if scale<.00001:continue
            body.append('xd_matte')
            # mdlc reverses the triangle list. Feed SMD order and preserve
            # the world-space normals and source UV paired with each vertex.
            for p,uv in zip((a,c,b),('0 0','0 1','1 0')):
                points.append(p)
                body.append('0 '+vfmt(p)+' '+vfmt(t/scale for t in n)+' '+uv)
    body.append('end\n')
    (out/(key+'.smd')).write_text('\n'.join(body),'ascii')
    qc='$modelname "xdu/focus/'+key+'.mdl"\n$cdmaterials "models/xdu/focus/"\n$body visual "'+key+'.smd"\n$surfaceprop "plastic"\n$sequence idle "bind.smd" fps 1\n'
    (out/(key+'.qc')).write_text(qc,'ascii')
    result=subprocess.run([str(compiler),'build-qc',key+'.qc','--target','l4d2','--out','out'],cwd=out,capture_output=True)
    if result.returncode:
        raise RuntimeError(result.stderr.decode('utf8','replace')[:650])
    paths=[next((out/'out').rglob(key+ext)) for ext in ('.mdl','.vvd','.dx90.vtx')]
    data=paths[1].read_bytes()
    begin,=struct.unpack_from('<i',data,56)
    count,=struct.unpack_from('<i',data,16)
    verts=[struct.unpack_from('<3f',data,begin+i*48+16) for i in range(count)]
    def bounds(seq):return [round(f(col),3) for f in [min,max] for col in zip(*seq)]
    hull=struct.unpack_from('<6f',paths[0].read_bytes(),104)
    print(key,len(points)//3,'triangles',count,'vertices',bounds(points),[round(a,3) for a in hull])
    for check in [bounds([(-y,x,z) for x,y,z in verts]),hull]:
        assert max(abs(a-b) for a,b in zip(bounds(points),check))<.015
    return paths

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--compiler',type=Path,required=True)
    ap.add_argument('--install',action='store_true')
    args=ap.parse_args()
    out=ROOT/'build/focus_mesh'
    out.mkdir(exist_ok=True,parents=True)
    paths=[]
    for key,faces,c in geometry():
        paths.extend(model(args.compiler.resolve(),out,key,faces,c))
    if args.install:
        folder=ROOT/'src/xdu/focus_assets'
        folder.mkdir(exist_ok=True)
        for p in paths:shutil.copy2(p,folder/p.name)

if __name__=='__main__':main()
