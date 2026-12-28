"""Read the static prop table and the custom single-mesh model streams."""
from io import BytesIO
import struct
from zipfile import ZipFile

import numpy as np

from xdu.action_check import lump
from check_model_surfaces import STATIC


def static_records(data):
    table=lump(data,35)
    tag,_,version,offset,size=struct.unpack_from('<4sHHII',table,4)
    assert tag==b'prps' and version==9
    n,=struct.unpack_from('<I',data,offset)
    pos=offset+4
    names=[data[i:i+128].split(b'\0',1)[0].decode('ascii') for i in range(pos,pos+n*128,128)]
    pos+=128*n
    leaves,=struct.unpack_from('<I',data,pos)
    pos+=4+2*leaves
    count,=struct.unpack_from('<I',data,pos)
    pos+=4
    assert count<=4096 and leaves<65536 and pos+STATIC.size*count==offset+size
    for j in range(count):
        row=STATIC.unpack_from(data,pos+j*STATIC.size)
        name=names[row[6]]
        assert row[8]>0 and row[7]+row[8]<=leaves
        yield name,row


def mesh(model,vvd,vtx):
    """Read mdlc's one-mesh, one-strip list after QC conversion.
    Source front faces are clockwise. Checking only the normals in the
    vertex stream misses a winding flip in the actual triangle index list.
    """
    at=struct.unpack_from('<I',vtx,32)[0]
    for level in range(4):
        count,offset=struct.unpack_from('<II',vtx,at)
        assert count==1,(model,'section',level,count)
        at+=offset
    nv,v,ni,j,ns,r=struct.unpack_from('<6I',vtx,at)
    assert ns==1 and ni%3==0 and ni>0 and vtx[at+r+18]&1,(model,nv,ni,ns)
    index=np.ndarray((nv,),np.uint16,buffer=vtx,offset=at+v+4,strides=(9,))
    tri=np.frombuffer(vtx,np.uint16,count=ni,offset=at+j).reshape(-1,3)
    start,=struct.unpack_from('<I',vvd,56)
    count,=struct.unpack_from('<I',vvd,16)
    vertices=np.ndarray((count,6),np.float32,buffer=vvd,offset=start+16,strides=(48,4))
    verts=vertices[index[tri]].astype(float)
    front=np.cross(verts[:,2,:3]-verts[:,0,:3],verts[:,1,:3]-verts[:,0,:3])
    area=np.linalg.norm(front,axis=1)
    cosine=np.sum(front[:,None,:]*verts[:,:,3:],axis=-1)/np.maximum(area[:,None],1e-8)
    assert cosine.min()>.98,(model,'invalid winding or normal',float(cosine.min()))
    return index[tri],vertices


def facing(model,vvd,vtx):
    return len(mesh(model,vvd,vtx)[0])


def trim(data,*,with_uv=False):
    """Yield actual faces from the BSP-local models in campus coordinates.

    Each trim polygon has a separate clockwise fan, sharing its first
    vertex. Keep polygons intact for surface and contact checks.
    """
    with ZipFile(BytesIO(lump(data,40))) as pak:
        for name,row in static_records(data):
            if not name.startswith('models/xdu/trim/'):continue
            assert row[3:6]==(0,0,0) and row[9]==0 and row[10]==18
            mdl,vvd,vtx=(pak.read(name[:-4]+ext) for ext in ('.mdl','.vvd','.dx90.vtx'))
            assert mdl[:8]==b'IDST1\0\0\0' and mdl[8:12]==vvd[8:12]==vtx[16:20]
            assert mdl[12:76].split(b'\0')[0].decode()==name[7:]
            assert len(mdl)==struct.unpack_from('<I',mdl,76)[0]
            count,off=struct.unpack_from('<2I',mdl,204)
            assert count==1
            start=off+struct.unpack_from('<I',mdl,off)[0]
            material=mdl[start:].split(b'\0',1)[0].decode('ascii')
            assert b'models\\xdu\\trim\\\0' in mdl
            tri,vertices=mesh(name,vvd,vtx)
            xyz=vertices[:,:3].astype(float)
            assert np.isfinite(vertices).all()
            bounds=np.frombuffer(mdl,'<f4',count=6,offset=128)
            assert np.allclose(bounds,np.r_[xyz.min(0),xyz.max(0)],atol=.001)
            first=np.unique(tri[:,0])
            assert first[0]==0 and np.min(np.diff(np.r_[first,len(vertices)]))>=3
            result=(name,material,xyz+row[:3],vertices[:,3:],first,len(tri))
            if with_uv:
                start,=struct.unpack_from('<I',vvd,56)
                uv=np.ndarray((len(xyz),2),np.float32,buffer=vvd,offset=start+40,strides=(48,4))
                assert np.isfinite(uv).all()
                result+=uv,
            yield result
