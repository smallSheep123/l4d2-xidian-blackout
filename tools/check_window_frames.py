"""Read each shipping window instance and confirm its backing in the compiled world."""
from pathlib import Path
import argparse, collections, math, pickle, struct, sys
import numpy as np
import shapely as geo
from srctools.vpk import VPK
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from xdu import chapters
from check_signs import World,lump
from check_model_surfaces import STATIC
from xdu import window_frames as win,trail
from source import normal

# Known lines of sight, from the route not an overhead camera.
STREET={
    14:[((-6890,-988),(-6785,-1021,85)),((-6744,-2962),(-6697,-2849,85)),
        ((2344,-1341),(2460,-1303,96))],
    11:[((-1515,798),(-1494,673,85))],8:[((-13180,10277),(-13174,10399,252))],
    12:[((3176,5406),(2962,5759,85))],5:[((4235,3568),(4087,3137,85))],
    4:[((-9250,6446),(-9621,6655,89)),((-5920,3168),(-5900,3679,76))]
}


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


def instances(data):
    for name,row in static_records(data):
        if name.startswith(win.DIR) and not name.startswith(win.DIR+'h_'):
            assert row[9]==0 and row[10]==win.FLAGS
            assert row[12:14]==win.FADE and 0<row[12]<row[13]<=1850
            yield name,row[:3],row[4],row[14:17]


def facing(model,vvd,vtx):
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
    return ni//3


def dimensions(pack,model,shape):
    base=model[:-4]
    mdl,vvd,vtx=(pack[base+e].read() for e in ('.mdl','.vvd','.dx90.vtx'))
    assert mdl[:8]==b'IDST1\0\0\0' and mdl[8:12]==vvd[8:12]==vtx[16:20]
    assert struct.unpack_from('<I',mdl,152)[0]&16
    facing(model,vvd,vtx)
    n,=struct.unpack_from('<i',vvd,16)
    start,=struct.unpack_from('<i',vvd,56)
    pts=np.ndarray((n,3),np.float32,buffer=vvd,offset=start+16,strides=(48,4)).astype(float)
    outline=win.bounds(shape)
    assert np.allclose(np.r_[pts.min(0),pts.max(0)],outline,atol=.01),model
    assert np.allclose(struct.unpack_from('<6f',mdl,104),outline,atol=.01)
    assert len(np.unique(pts[:,1].round(1)))>=5 and outline[1]<=-8 and 0<outline[4]<1
    # Every part in the shipped mesh must have width and depth. Static
    # meshes are already baked in world orientation by the QC compiler.
    assert abs(pts[:,:2]).max()<=180 and np.isfinite(pts).all()
    if shape[0]=='stack':
        # Measure each part independently. A missing storey can leave
        # identical whole-model bounds, especially on a symmetric stack.
        used=np.zeros(n,dtype=np.uint8)
        for dz,frame in shape[1]:
            low,_,bottom,hi,_,top=win.bounds(frame)
            selected=(pts[:,2]>=bottom+dz-.01)&(pts[:,2]<=top+dz+.01)
            out=pts[selected]-[0,0,dz]
            assert np.allclose(np.r_[out.min(0),out.max(0)],win.bounds(frame),atol=.01),model
            used+=selected
        assert (used==1).all(),model
    else:assert abs(pts).max()<=180
    return outline


def check(folder,pack,n,cache):
    name=f'xd_signal{n}'
    s=pickle.loads((folder/(name+'.pkl')).read_bytes())
    data=pack['maps/'+name+'.bsp'].read()
    world=World(data,ROOT/'build/artwork')
    rows=list(instances(data))
    batches=list(win.batches(s))
    count=len(s.bay_props)
    assert len(rows)==len(batches) and count==s.bay_report['built']>0
    origins=np.full((count,3),np.nan)
    extents=[None]*count
    for (model,xyz,yaw,light),p in zip(rows,batches):
        assert model==p['model'] and math.dist(p['origin'],xyz)<.002
        phi=math.radians(yaw)
        u,v=round(math.cos(phi)),round(math.sin(phi))
        assert (v,-u,0)==normal(p['side'])
        assert math.dist(light,(xyz[0]+25*v,xyz[1]-25*u,xyz[2]))<.002
        if model not in cache:cache[model]=dimensions(pack,model,p['frame'])
        stack=p['frame']
        sections=stack[1] if stack[0]=='stack' else [(0,stack)]
        assert len(p['cells'])==len(sections)
        for idx,(dz,section) in zip(p['cells'],sections):
            orig=s.bay_props[idx]
            assert orig['frame']==section and extents[idx] is None
            origins[idx]=np.asarray(xyz)+(0,0,dz)
            assert math.dist(origins[idx],orig['origin'])<.002
            a,b,c,d,e,f=win.bounds(section)
            if origins[idx,2]+c<130:assert -b<=12.5
            extents[idx]=(abs(u)*d,abs(v)*d,-c)
    assert np.isfinite(origins).all()
    # Regression envelope measured from the busiest dorm and teaching
    # streets. Count every direction even behind walls. This is a guard
    # against reintroducing per-light submission, not an engine limit.
    arc,at=trail.path_samples(s.course)
    eyes=at(np.arange(0,arc[-1]+64,64)).T
    eyes[:,2]+=65
    centres=np.asarray([q[1] for q in rows])
    from scipy.spatial import cKDTree
    near=cKDTree(centres).query_ball_point(eyes,win.FADE[1]+80,return_length=True)
    assert near.max()<=300,(name,'dense window groups',near.max(),eyes[near.argmax()])

    # Check all four corners of the reveal as well as its centre. Only a
    # real rendered face with the expected material and plane can support it.
    dims=np.asarray(extents)
    boxes=geo.box(origins[:,0]-.03,origins[:,1]-.03,origins[:,0]+.03,origins[:,1]+.03)
    i,j=world.tree.query(boxes)
    inside=((world.low[j]<=origins[i]-dims[i]+.04)&(world.high[j]>=origins[i]+dims[i]-.04)).all(axis=1)
    support={}
    for k,fi in zip(i[inside],j[inside]):
        p=s.bay_props[k]
        if world.tex[world.faces[fi][1]][0]==s.boxes[p['wall']].mats[p['side']]:
            support[k]=int(fi)
    if len(support)<count:
        missing=[(k,p['origin'],s.boxes[p['wall']].group,p['frame']) for k,p in enumerate(s.bay_props) if k not in support]
        raise AssertionError((n,'unsupported windows',len(missing),missing[:6]))
    for eye,goal in STREET.get(n,()):
        k=np.linalg.norm(origins-goal,axis=1).argmin()
        assert math.dist(origins[k],goal)<2,(n,goal,origins[k])
        front=np.array(normal(s.bay_props[k]['side']))
        targets=np.array([origins[k]+front*.9+dims[k]*[u,u,z] for u in (-.8,0,.8) for z in (-.8,0,.8)])
        ratio=world.visible(np.r_[eye,66.],targets,support[k])
        assert ratio>=.88,(n,goal,ratio)
    print(n,len(rows),'batches,',count,'supported, peak neighbourhood',near.max(),len(STREET.get(n,())),'street views',flush=True)
    return collections.Counter((p['frame'][0],p['frame'][4]) for p in s.bay_props)


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('levels',type=Path)
    ap.add_argument('release',type=Path)
    args=ap.parse_args()
    vpk=VPK(str(args.release/'xd_signal.vpk'))
    assert 'materials/'+win.DIR+'joinery.vmt' in vpk
    assert 'materials/'+win.DIR+'joinery.vtf' in vpk
    assert 'materials/'+win.DIR+'reflect.vtf' in vpk
    cache={};total=collections.Counter()
    for n in chapters.IDS:total.update(check(args.levels,vpk,n,cache))
    kinds={k for k,i in total}
    assert {'dorm','highrise','wash','bay','flat','pair','lab','curtain','bronze','band'}<=kinds
    opened=sum(v for (_,i),v in total.items() if i)
    assert opened and sum(total.values())>15000
    print('PASS',sum(total.values()),'windows,',len(cache),'meshes,',len(kinds),'profiles,',opened,'tilted lights')
if __name__=='__main__':main()
