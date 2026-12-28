"""Batch fine opaque metalwork and woodwork into non-solid static props.

Joined districts exceed Source's 16-bit world vertex table. Keep collision
brushes, NAV, moving models, major surfaces, signs and glass in the BSP.
Small finishes can use the much larger per-model vertex streams. Reuse the
original glazing kit's static, one-bone mdlc layout so the build still runs
without a Source SDK installation. No game files are read.
"""
from collections import defaultdict
from functools import lru_cache
from math import floor
from struct import Struct, pack, pack_into, unpack_from
from zipfile import ZipFile
from zlib import crc32
from . import uv, window_frames


@lru_cache(maxsize=1)
def template():
    with ZipFile(window_frames.BUNDLE) as z:
        data=z.read('w_atrium_112_52_0_0_0.mdl')
    # Studio v49. Assert the bodypart, mesh and texture tables before
    # replacing the original bounds, counts, name and material reference.
    assert data[:8]==b'IDST1\0\0\0' and unpack_from('<I',data,152)[0]&16
    assert unpack_from('<2i',data,232)==(1,1296)
    assert unpack_from('<2i',data,1312+72)==(1,148)
    assert unpack_from('<2i',data,204)==(1,1576)
    assert data[1693:].startswith(b'joinery\0')
    return data[:1693]


VERTEX=Struct('<3f4B8f')
TANGENT=Struct('<4f')
INDEX=Struct('<4BH3B')


def encode(name,material,faces,origin):
    """One fixed mesh, one LOD and a clockwise, indexed triangle list."""
    verts=bytearray()
    tangents=bytearray()
    lookup=bytearray()
    triangles=[]
    for poly,n,axes in faces:
        first=len(verts)//VERTEX.size
        a,b=axes
        tangent=uv.unit(uv.sub(a,uv.mul(n,uv.dot(a,n))))
        hand=-1 if uv.dot(uv.cross(n,tangent),b)<0 else 1
        for j,p in enumerate(poly):
            x,y,z=uv.sub(p,origin)
            verts+=VERTEX.pack(1,0,0,0,0,0,1,x,y,z,*n,uv.dot(p,a)+a[3],uv.dot(p,b)+b[3])
            tangents+=TANGENT.pack(*tangent,hand)
            lookup+=INDEX.pack(0,1,2,1,first+j,0,0,0)
            if j>=2:
                # Clipping at adjacent trim can leave a collinear fan tip.
                cross=uv.cross(uv.sub(p,poly[0]),uv.sub(poly[j-1],poly[0]))
                if uv.dot(cross,n)>1e-5:triangles.extend((first,first+j-1,first+j))
    count=len(lookup)//INDEX.size
    ni=len(triangles)
    assert 0<count<32768 and 0<ni<65536,(name,count,ni)
    indices=pack(f'<{ni}H',*triangles)
    checksum=crc32(indices,crc32(verts))
    mdl=bytearray(template())
    path=name.removeprefix('models/').encode('ascii')
    assert len(path)<64
    pack_into('<I64s',mdl,8,checksum,path)
    relative=[uv.sub(p,origin) for poly,_,_ in faces for p in poly]
    bounds=[f(axis) for f in (min,max) for axis in zip(*relative)]
    for field in (104,128,900,1108):pack_into('<6f',mdl,field,*bounds)
    pack_into('<I',mdl,1312+80,count)
    pack_into('<I',mdl,1460+8,count)
    pack_into('<8I',mdl,1460+52,*([count]*8))
    mdl+=material.encode('ascii')+b'\0'
    pack_into('<I',mdl,1640,len(mdl))
    mdl+=b'models\\xdu\\trim\\\0'
    mdl+=bytes(-len(mdl)%4)
    pack_into('<I',mdl,76,len(mdl))
    vvd=pack('<4s15I',b'IDSV',4,checksum,1,*([count]*8),0,64,64,64+len(verts))
    vvd+=verts+tangents
    # Bodypart -> model -> LOD -> mesh -> strip group -> strip.
    end=125+len(lookup)+len(indices)
    vtx=pack('<2I2H6I',7,24,53,9,3,checksum,1,end+8,1,36)
    vtx+=pack('<6If2IB',1,8,1,8,1,12,0,1,9,0)
    vtx+=pack('<6IB',count,52,ni,52+len(lookup),1,25,2)
    vtx+=pack('<4IHB2I',ni,0,count,0,1,1,1,end-98)
    vtx+=lookup+indices+bytes(16)
    return mdl,vvd,vtx


FINISHES=frozenset('iron silver wr_zinc wood black blue wc_metal wc_sill wc_return '
                   'rb_gasket rb_lip rb_rim rd_nose lv_clay lv_limestone stone'.split())


# Seven furnished floors occupy the same horizontal visibility cells.
# Keep the opaque cupboard panels, bed frames and stair trim in static
# meshes to avoid a world-render overflow when looking down the shafts.
DORM=frozenset('paper birch sage d7_oak d7_tread d7_canvas wr_oak lv_vent '
               'lv_wardrobe lv_drawers lv_tick bedrail wc_flat wc_plinth '
               'em_haitang ei_home_154 ei_home_310 ei_home_466 ei_home_622 '
               'ei_home_778 ei_home_934'.split())


# The B and C classroom wings and both library stacks can share a PVS.
# In the same frame the outdoor courier markers must still be rendered.
ACADEMIC=frozenset('sage deskoak wr_oak birch dw_alu red deck em_terracotta '
                   'em_limestone em_chalk inside'.split())


class Batches:
    def __init__(self,s,dims):
        self.number=s.chapter
        self.home=s.cores.get('ht') if getattr(s,'south_707',None) else None
        self.finishes=FINISHES|DORM if self.home else FINISHES
        if self.number==9:self.finishes|=ACADEMIC
        self.dims=dims
        self.groups=defaultdict(list)
        self.files={}
        self.tile=2048

    def submit(self,key,poly,normal,uvs):
        bounds=[(min(a),max(a)) for a in zip(*poly)]
        sizes=sorted(b-a for a,b in bounds)
        if sizes[-1]>560 or sizes[-2]>112:return False
        if self.home and key in DORM:
            x,y,_,_=self.home
            (l,r),(b,t)=bounds[:2]
            if not (x-1800<(l+r)/2<x+1200 and y-720<(t+b)/2<y+1550):return False
        # UVs are in world texture pixels, exactly as on the brush.
        axes=[tuple(v/d for v in a) for a,d in zip(uvs,self.dims['xdu/'+key])]
        tile=tuple(floor((a+b)*.5/self.tile) for a,b in bounds[:2])
        self.groups[key,tile].append((poly,normal,axes))
        return True

    def models(self):
        serial=0
        for (material,_),faces in sorted(self.groups.items()):
            for start in range(0,len(faces),3800):
                batch=faces[start:start+3800]
                coords=[p for q,_,_ in batch for p in q]
                limits=[(min(a),max(a)) for a in zip(*coords)]
                origin=tuple(round((a+b)*.5) for a,b in limits)
                radius=max(b-a for a,b in limits[:2])*.5+8
                stem=f'models/xdu/trim/c{self.number}_{serial:04d}'
                serial+=1
                model=stem+'.mdl'
                for ext,blob in zip(('.mdl','.vvd','.dx90.vtx'),encode(model,material,batch,origin)):
                    self.files[stem+ext]=blob
                yield dict(kind='trim',model=model,origin=origin,yaw=0,radius=radius)


def materials(root,keys):
    """Keep the VMTs mounted on changelevel, including the outdoor finale.

    Materials from a previous level can remain in the renderer's cache
    after Source has unmounted that BSP's local model pack.
    """
    for name in sorted(FINISHES|DORM|ACADEMIC):
        if 'xdu/'+name not in keys:continue
        path=root/f'materials/models/xdu/trim/{name}.vmt'
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text('VertexLitGeneric\n{\n'
                        f' "$basetexture" "xdu/{name}"\n'
                        ' "$halflambert" "1"\n "$nodecal" "1"\n}\n',
                        'ascii',newline='\n')
        yield path
