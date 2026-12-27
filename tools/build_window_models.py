"""Author the campaign's reusable window kits with mdlc 0.7.2, L4D2 target.

Uses only our own parametric meshes. No Source SDK content is extracted.
Normal builds use the versioned kit so the compiler is optional.
"""
import argparse, concurrent.futures, json, math, pickle, struct, subprocess, sys, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from xdu import chapters, window_frames as win
from build_focus_models import vfmt

BIND='version 1\nnodes\n0 "root" -1\nend\nskeleton\ntime 0\n0 0 0 0 0 0 0\nend\n'
EXT=('.mdl','.vvd','.dx90.vtx')


def emit(folder,compiler,s):
    key=win.key(s)
    local=folder/key
    local.mkdir(parents=True,exist_ok=True)
    (local/'bind.smd').write_text(BIND,'ascii')
    atlas,columns=('hardware',8) if s[0]=='mount' else ('joinery',4)
    smd=[BIND+'triangles']
    for points,tex in win.quads(s):
        u,v=tex%columns,tex//columns
        uv=[((u+x)/columns,1-(v+y)/4) for x,y in ((.07,.07),(.93,.07),(.93,.93),(.07,.93))]
        a,b,c=points[:3]
        U=[x-y for x,y in zip(c,a)]
        V=[x-y for x,y in zip(b,a)]
        n=[U[i-2]*V[i-1]-U[i-1]*V[i-2] for i in range(3)]
        normal=vfmt(x/math.hypot(*n) for x in n)
        for j in range(1,len(points)-1):
            # mdlc reverses SMD faces when it emits the Source triangle list.
            # Our quads already have Source winding. Reverse only the input
            # indices so front normals and each corner's UV stay unchanged.
            tri=(0,j+1,j)
            smd.append(atlas)
            for i in tri:smd.append(f'0 {vfmt(points[i])} {normal} %.6f %.6f'%uv[i])
    smd.append('end\n')
    (local/'frame.smd').write_text('\n'.join(smd),'ascii')
    qc=f'$modelname "xdu/glazing/{key}.mdl"\n$cdmaterials "models/xdu/glazing/"\n$staticprop\n$body visual "frame.smd"\n$surfaceprop "metal"\n$sequence idle "bind.smd" fps 1\n'
    (local/'frame.qc').write_text(qc,'ascii')
    r=subprocess.run([str(compiler),'build-qc','frame.qc','--target','l4d2','--out','out'],cwd=local,capture_output=True)
    if r.returncode:raise ValueError((r.stdout+r.stderr).decode('utf8','replace')[:940])
    data=[next((local/'out').rglob(key+ext)).read_bytes() for ext in EXT]
    mdl,vvd,vtx=data
    flags,=struct.unpack_from('<I',mdl,152)
    assert flags&16,(key,'missing staticprop',flags)
    assert mdl[:8]==b'IDST1\0\0\0' and mdl[8:12]==vvd[8:12]==vtx[16:20]
    count,=struct.unpack_from('<i',vvd,16)
    begin,=struct.unpack_from('<i',vvd,56)
    verts=[struct.unpack_from('<3f',vvd,begin+i*48+16) for i in range(count)]
    def bounds(seq):return [round(f(col),3) for f in [min,max] for col in zip(*seq)]
    expected=win.bounds(s)
    hull=struct.unpack_from('<6f',mdl,104)
    # mdlc includes the bind origin in MDL visibility bounds. Pulls and
    # shelves often occupy only the top half of a fitted surface. Check
    # the actual VVD separately, without padding its geometry to zero.
    hull_expected=[(min if i<3 else max)(x,0) for i,x in enumerate(expected)]
    assert max(abs(x-y) for x,y in zip(hull_expected,hull))<.02,(key,hull_expected,hull)
    assert any(max(abs(x-y) for x,y in zip(expected,bounds(seq)))<.02
               for seq in [verts,[(-y,x,z) for x,y,z in verts]]),(key,expected,bounds(verts))
    return key,data


def build(compiler,shapes,target,cache):
    work=ROOT/'build/window_models'
    material={win.key(s):win.digest(s) for s in sorted(shapes)}
    old={}
    if cache.is_file():
        with zipfile.ZipFile(cache) as z:
            manifest=json.loads(z.read('frames.json'))
            for k,d in material.items():
                if d==manifest.get(k):old[k]=[z.read(k+ext) for ext in EXT]
    new=sorted(s for s in shapes if win.key(s) not in old)
    print(len(shapes),'types,',len(new),'to compile',flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        for i,(name,blobs) in enumerate(pool.map(lambda s:emit(work,compiler,s),new)):
            old[name]=blobs
            if i%50==0:print('compiled',i+1,name,flush=True)
    with zipfile.ZipFile(target.with_suffix('.new'),'w') as z:
        def add(name,data):
            record=zipfile.ZipInfo(name)
            z.writestr(record,data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=7)
        add('frames.json',json.dumps(material,sort_keys=True,indent=1))
        for name in sorted(material):
            for ext,blob in zip(EXT,old[name]):add(name+ext,blob)
    target.with_suffix('.new').replace(target)
    print(target,target.stat().st_size)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--compiler',required=True,type=Path)
    parser.add_argument('--levels',default=ROOT/'build/trial94',type=Path)
    parser.add_argument('--types',type=Path)
    parser.add_argument('--out',default=win.BUNDLE,type=Path)
    args=parser.parse_args()
    def freeze(x):
        return tuple(map(freeze,x)) if isinstance(x,list) else x
    if args.types:shapes={freeze(s) for s in json.loads(args.types.read_text('utf8'))}
    else:
        shapes=set()
        for i in chapters.IDS:
            s=pickle.loads((args.levels/f'xd_signal{i}.pkl').read_bytes())
            from xdu import fittings
            fittings.install(s)
            shapes.update(row['frame'] for row in win.batches(s))
            shapes.update(row['frame'] for row in s.fitting_props)
    assert shapes
    build(args.compiler.resolve(),shapes,args.out,args.out)
