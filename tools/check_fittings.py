"""Check the shipped mounting planes, dimensions, locks and roll-up closures.

Measure the original wall's U/V basis from compiled polygons. Do not infer a
match from the kit generator, or assume every closure faces the same way.
"""
import argparse, math, pickle, struct, sys
from collections import Counter
from pathlib import Path
import numpy as np
from srctools.vpk import VPK
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from xdu import chapters
from check_signs import World
from check_window_frames import static_records,facing
from xdu import uv,ironwork,window_frames as frame


def model_test(vpk,p):
    spec=p['frame']
    name=p['model'][:-4]
    assert name==frame.DIR+frame.key(spec)
    mdl,vvd,vtx=(vpk[name+e].read() for e in ('.mdl','.vvd','.dx90.vtx'))
    assert mdl[:8]==b'IDST1\0\0\0' and mdl[8:12]==vvd[8:12]==vtx[16:20]
    assert struct.unpack_from('<I',mdl,152)[0]&16 and b'hardware\0' in mdl
    facing(name,vvd,vtx)
    count,=struct.unpack_from('<i',vvd,16)
    start,=struct.unpack_from('<i',vvd,56)
    ab=np.ndarray((count,6),np.float32,buffer=vvd,offset=start+16,strides=(48,4)).astype(float)
    assert np.isfinite(ab).all() and np.allclose(np.linalg.norm(ab[:,3:],axis=1),1,atol=.002)
    bounds=ironwork.bounds(spec)
    assert np.allclose(np.r_[ab[:,:3].min(0),ab[:,:3].max(0)],bounds,atol=.002)
    assert bounds[1]<-.1 and bounds[4]>=0 and bounds[1]>-13,(name,bounds)
    # Lock has a bow, two legs, a strap and a protruding cylinder. An
    # unmounted storefront has a shorter pull with no second brass lock.
    if spec[1]=='sh_roller':
        dep=np.unique(np.round(-ab[:,1],2))
        if spec[-1]:
            assert dep.max()>10 and len(dep)>23 and (ab[:,4]<-.99).sum()>60
        else:assert 4.7<dep.max()<5.4
    return len(ab)


def mounted(world,c,n,u,key,w,h):
    span=np.array([w/2+1,w/2+1,h/2+1])
    for k in world.nearby(c-span,c+span):
        q,tx=world.faces[k]
        mat,_=world.tex[tx]
        if mat!='xdu/'+key or abs((q[0]-c)@n)>.035:continue
        if n@np.asarray(uv.frame(q)[0])<.99:continue
        # Upper-right jamb must not land on a neighbouring UV repeat.
        left,right=(q-c)@u,(q-c)[:,2]
        if abs(left.min())>w or abs(left.max())>w:
            if not (left.min()<=0<=left.max()):continue
        if right.min()>.1 or right.max()<-.1:continue
        axes=world.axes(k)
        origin=c@axes[:3]+axes[3]
        tex=np.array([u*w,[0,0,-h]])@axes[:3]
        if np.abs(origin%1-.5).max()+np.abs(tex-np.eye(2)).max()<.005:return True
    return False


def check(folder,vpk,num,cache):
    stem=f'xd_signal{num}'
    s=pickle.loads((folder/(stem+'.pkl')).read_bytes())
    data=vpk['maps/'+stem+'.bsp'].read()
    world=World(data,ROOT/'build/artwork')
    marks=[(m,a)for m,a in static_records(data)if m.startswith(frame.DIR+'h_')]
    assert len(marks)==len(s.fitting_props)==s.fitting_report['placed']
    sealed=set()
    stats=Counter()
    for (mdl,raw),p in zip(marks,s.fitting_props):
        assert mdl==p['model'] and raw[9]==0 and raw[10]==frame.FLAGS
        assert 0<raw[12]<raw[13]<=1560
        if mdl not in cache:cache[mdl]=model_test(vpk,p)
        c=np.asarray(raw[:3]);theta=math.radians(raw[4])
        assert math.dist(c,p['origin'])<.003
        u=np.array([math.cos(theta),math.sin(theta),0.])
        n=np.array([u[1],-u[0],0.])
        assert np.allclose(c+12*n,raw[14:17],atol=.003)
        _,key,w,h,variant=p['frame']
        assert mounted(world,c,n,u,key,w,h),(num,key,p['origin'],'backing')
        if p['wall']>=0:
            o=s.boxes[p['wall']]
            assert not o.owner and o.mode=='fit'
            if key=='sh_roller' and variant:
                idx=int(o.group.split('_')[-1])
                room=s.rooms[idx]
                assert idx not in sealed and (room['center']-c[:2])@n[:2]>0
                port=room['ports'][int(room['entering'])]
                assert math.dist(c[:2],port[:2])<5
                assert math.dist(c[:2],room['ports'][int(not room['entering'])][:2])>72
                sealed.add(idx)
        stats[key]+=1
    assert sealed==set(s.rooms)
    print(num,'mounted',len(marks),'inside locks',len(sealed),flush=True)
    return stats,len(sealed)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('trials',type=Path)
    ap.add_argument('vpk',type=Path)
    args=ap.parse_args()
    vpk=VPK(str(args.vpk))
    for suffix in ('hardware.vtf','hardware.vmt','worn.vtf'):
        assert 'materials/'+frame.DIR+suffix in vpk
    from xdu import mission_focus
    for key in mission_focus.MODELS:
        base=mission_focus.MESH+key
        facing(base,vpk[base+'.vvd'].read(),vpk[base+'.dx90.vtx'].read())
    cache={};total=Counter();locks=0
    for n in chapters.IDS:
        stats,k=check(args.trials,vpk,n,cache)
        total.update(stats)
        locks+=k
    assert locks==2*(len(chapters.IDS)-1) and total['sh_roller']>=locks+18
    assert {'xydoor_0','xydoor_1','xydoor_2','sh_breaker','hl_fire','ep_bell',
            'lv_firedoor','lv_wardrobe','nt_keys0','rs_lobby','locker'}<=set(total)
    print('PASS',sum(total.values()),'mounted fittings,',len(total),'surfaces,',len(cache),
          'meshes,',locks,'inside locks,',total['sh_roller']-locks,'other shutter faces')


if __name__=='__main__':main()
