"""Read the shipped world faces and check the view from both 707 balconies.

Run against trusted local build files. The distance tests use the triangles
in the compiled BSP, not the conceptual campus floor-plan or a thumbnail.
"""
import math, pickle, struct, sys
from pathlib import Path
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from source import collision_brush

def planes(path):
    data=path.read_bytes()
    def lump(i):
        start,n=struct.unpack_from('<2i',data,12+16*i)
        return memoryview(data)[start:start+n]
    verts=np.frombuffer(lump(3),'<f4').reshape(-1,3)
    edge=np.frombuffer(lump(12),'<u2').reshape(-1,2)
    steps=np.frombuffer(lump(13),'<i4')
    v=verts[edge[abs(steps),(steps<0).astype(int)]]
    faces=lump(7)
    xyz=[];names=[]
    strings=lump(43).tobytes()
    offsets=np.frombuffer(lump(44),'<i4')
    tex=[strings[i:strings.index(b'\0',i)].decode('ascii') for i in offsets]
    tables=np.frombuffer(lump(2),'<i4').reshape(-1,8)[:,3]
    materials=[tex[tables[i]] for i in np.frombuffer(lump(6),'<i4').reshape(-1,18)[:,17]]
    first,count=struct.unpack_from('<2i',lump(14),40)
    for n in range(first,first+count):
        j,num,t=struct.unpack_from('<ihh',faces,n*56+4)
        q=v[j:j+num]
        if q[:,1].min()>-2250 or q[:,2].min()>1720:continue
        for a in range(1,num-1):
            xyz.append([q[0],q[a],q[a+1]])
            names.append(materials[t])
    a,b,c=np.array(xyz,dtype=float).transpose(1,0,2)
    return a,b-a,c-a,names

def first_hit(mesh,eye,p):
    a,u,v,names=mesh
    d=np.asarray(p)-eye
    h=np.cross(d,v)
    dot=lambda p,q:np.sum(p*q,axis=1)
    det=dot(u,h)
    inv=np.divide(1,det,where=abs(det)>1e-8,out=np.zeros_like(det))
    s=eye-a
    r=dot(s,h)*inv
    q=np.cross(s,u)
    w=dot(q,d)*inv
    t=dot(v,q)*inv
    hits=np.flatnonzero((r>=-1e-6)&(w>=-1e-6)&(r+w<=1.000001)&(t>1e-6)&(t<1.0001))
    if not len(hits):return None
    i=hits[np.argmin(t[hits])]
    return names[i],round(t[i],6)

def main(base):
    path=base/'xd_signal14.bsp'
    s=pickle.loads(path.with_suffix('.pkl').read_bytes())
    mesh=planes(path)
    dial=s.tower_view['dial']
    for x in (s.south_707['left'][0],s.south_707['right'][0]):
        eye=np.array((x,-2290,996.))
        offset=dial-eye
        left=math.degrees(math.atan2(offset[0],-offset[1]))
        assert 31<left<45,left
        for dx in (-55,0,55):
            for dz in (-55,0,55):
                hit=first_hit(mesh,eye,np.add(dial,(dx,0,dz)))
                assert hit and hit[0]=='xdu/rd_ice__dial',hit
        assert any(collision_brush(o) and o.b[0]<=x<=o.b[3] and -2320<=o.b[1]<o.b[4]<=-2305 and
                   o.b[2]<=942 and o.b[5]>=1063 for o in s.boxes)
        visible=sum(first_hit(mesh,eye,(a,b,60)) is None for a,b,_,_ in s.south_court['cars'])
        assert visible>=12,visible
        print('707',int(x),'dial',round(left,1),'deg left of south, 9 clear rays, visible bays',visible,
              'of',len(s.south_court['cars']),'guard OK')

if __name__=='__main__':main(Path(sys.argv[1] if len(sys.argv)>1 else 'build/trial94'))
