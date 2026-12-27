"""Local south-district geometry checks. Run in src with python -m xdu.south_checks.

No game files or packaged NAVs are involved. The flat-ground test ignores
standalone props, high walkways, the outdoor plot boundary and chapter cuts.
The conference gallery is tested separately with the NAV construction helpers.
"""
from math import cos,radians,sin
import numpy as np
from source import decoration,quad_slices
from .world import campus,xy,ext
from .south_homes import polygons,residence_index

AXES=(
    ((671,492),(671,471),(673.5,459),(674,443)),
    ((733.75,428),(704,428)),
    ((673,363.25),(673,409)),
    ((615.25,432),(641,428.5),(641,434)),
    ((705.5,428.5),(705.5,434)),
    ((947.5,331.54),(944,329),(935,329)),
    ((903,295.46),(892,295.5),(892,288)),
    ((911,345),(911,366)),
    ((954,392),(931.5,392)),
    ((873.35,392),(890,392)),
    ((858.46,259),(864,259)),
    ((892,235.46),(892,244)),
    ((947.54,265),(942,265)),
    ((905,295.5),(938,295.5),(951,296.5),(960,301)),
    ((795.5,473),(767,473)),
    ((939,87),(930,87)),
)

def playable(s):
    return [o for o in s.boxes if o.tier!=-1 and not decoration(o)]

def facets(s):
    for key,tier,p,m in s.surfaces:
        q=np.array(p,dtype=float)
        assert 3<=len(q)<=8
        n=np.cross(q[2]-q[0],q[1]-q[0])
        size=np.linalg.norm(n)
        assert size>1,(key,m,p)
        n/=size
        assert np.max(abs((q-q[0])@n))<.002,(key,'warped',m,p)
        for i in range(len(q)):
            assert np.cross(q[i]-q[i-2],q[i-1]-q[i-2])@n>0,(key,'concave',m,p)

def diagonals(s):
    homes=residence_index()
    assert len(homes)==len(set(k for k,p in homes.values()))==60
    assert len({p for k,p in homes.values()})==60
    assert set(homes)-{o.name for o in s.footprints}=={'A区11号楼'}
    rings={'south_'+str(k):[xy(*p) for p in poly] for k,poly in polygons().items()}
    seen=set()
    for o in playable(s):
        if o.group not in rings:continue
        seen.add(o.group)
        pts=rings[o.group]
        assert list(o.quad)==pts,(o.group,'misaligned')
    assert seen==rings.keys()

def clear(s,obs):
    def blockers(x,y,z,half):
        return [o.group for o in obs if o.b[0]-half<x<o.b[3]+half
                and o.b[1]-half<y<o.b[4]+half and o.b[2]<z+78 and o.b[5]>z+16
                and (not hasattr(o,'quad') or any(
                    a-half<x<c+half and b-half<y<d+half for a,b,_,c,d,_ in quad_slices(o)))]
    for e in s.entrances:
        a=radians(e.yaw)
        assert not blockers(e.x,e.y,0,49),e.name
        stair=e.name in ('远望谷东北宽阶','远望谷东南侧阶','终南游泳馆东阶')
        z=0
        for d in range(0,801 if stair else 241,8):
            x,y=e.x+d*cos(a),e.y+d*sin(a)
            if stair:
                next_z=max((o.b[5] for o in obs if (getattr(o,'pave',False)
                            or (o.b[2]==169 and o.b[5]==196))
                            and o.b[0]-17<x<o.b[3]+17 and o.b[1]-17<y<o.b[4]+17),default=0)
                assert abs(next_z-z)<=16,(e.name,d,z,next_z)
                z=next_z
            assert not blockers(x,y,z,17),(e.name,d)
        if stair:assert z==196
    for y in range(347*48,424*48,12):
        assert not blockers(947*48,y,196,17)
    for p,q in zip(((952,283),(946.5,283),(946.5,290),(940.5,300),(940.5,349.5)),
                   ((946.5,283),(946.5,290),(940.5,300),(940.5,349.5),(947,349.5))):
        for j in range(250):
            x,y=xy(*(u+(v-u)*j/249 for u,v in zip(p,q)))
            assert not blockers(x,y,196,17),(p,q,x,y)
    for route in AXES:
        for p,q in zip(route,route[1:]):
            steps=max(1,round(max(abs(v-u) for u,v in zip(p,q))*8))
            for j in range(steps+1):
                x,y=xy(*(u+(v-u)*j/steps for u,v in zip(p,q)))
                assert not blockers(x,y,0,17),(route,x,y)
    for name,x,y,yaw,*z in s.points:
        assert not blockers(x,y,z[0] if z else 0,17),name
    for k,p in s.original_goals.values():
        for field in ('pos','second'):
            assert not blockers(*p[field],17),(p['code'],field)

def connected(s,obs,step=8):
    """Rasterize the walkable ground into horizontal runs. Merge runs on
    adjacent rows only across nonzero overlap, without diagonal corner cuts."""
    x0,y0=xy(-1,-260)
    R,T=xy(1000,542)
    free=np.ones(((T-y0)//step+1,(R-x0)//step+1),dtype=bool)
    def pt(x,y):return round((x-x0)/step),round((y-y0)/step)
    for o in obs:
        if o.b[2]>=78 or o.b[5]<=18:continue
        for l,b,z,r,t,h in quad_slices(o):
            i,j=pt(l-17,b-17)
            I,J=pt(r+17,t+17)
            free[max(0,j):J+1,max(0,i):I+1]=False
    queries=[]
    for e in s.entrances:queries.append((e.name,e.x,e.y))
    for name,x,y,yaw,*z in s.points:
        if not z or z[0]<18:queries.append((name,x,y))
    for key,p in s.original_goals.values():
        for field in ('pos','second'):
            x,y,z=p[field]
            if z<=17:queries.append((p['code'],x,y))
    # Check the playable side of each doorway, including the off-axis east
    # gallery. There is no west door in the exhibition building.
    for k,(x,y,w,d) in s.cores.items():
        for j in (-1,1):
            if k!='mus' or j>0:queries.append((k,x+j*(w//2-63),y-(120 if k=='mus' else 0)))
            queries.append((k,x,y+j*(d//2-63)))
    grouped={}
    for name,x,y in queries:
        i,j=pt(x,y)
        grouped.setdefault(j,[]).append((i,name))
    parents=[]
    def root(r):
        while r!=parents[r]:
            parents[r]=parents[parents[r]]
            r=parents[r]
        return r
    old=[]
    regions=[]
    for y,row in enumerate(free):
        cuts=np.flatnonzero(np.diff(row,prepend=False,append=False)).reshape(-1,2)
        current=[]
        i=0
        for a,b in cuts:
            k=len(parents)
            parents.append(k)
            current.append((a,b,k))
            while i<len(old) and old[i][1]<=a:i+=1
            j=i
            while j<len(old) and old[j][0]<b:
                p=root(old[j][2])
                if root(k)!=p:parents[p]=root(k)
                j+=1
        for x,name in grouped.get(y,()):
            v=next((r for a,b,r in current if a<=x<b),None)
            assert v is not None,(name,'blocked')
            regions.append((name,v))
        old=current
    assert len(regions)==len(queries)
    for name,v in regions:
        assert root(v)==root(regions[0][1]),(name,'isolated')
    return len(queries)

def check_raised(s,obs,group):
    """Check new stairs from the approach to the end of each raised span.
    The seam to the older main arena platform is a separate physical check."""
    import navmesh as nav
    f=next(f for f in s.upper if f['_group']==group and f['_tier']==0)
    groups=('hall',) if group=='hall' else ('sport','mus','swim')
    boxes=[b for o in obs if o.group in groups for b in quad_slices(o)]
    bounds=ext(598,358,740,502) if group=='hall' else ext(852,227,969,448)
    start=xy(673,489) if group=='hall' else xy(952,267.5)
    shapes=[nav._ramp(bounds,stair,f) for stair in f['stairs']]
    assert all(nav._stair_clear(stair,boxes) for stair in f['stairs'])
    rects=list(nav._tile(bounds,boxes+[b for b,_ in shapes]))
    elev=[(0,0,0,0)]*len(rects)
    indexes=[]
    for _,areas in shapes:
        indexes.append((len(rects),len(rects)+len(areas)-1))
        for r,z in areas:
            rects.append(r);elev.append(z)
    nav._floor_elevations(rects,elev,boxes)
    Z=f['z']
    local=[(l,b,z-Z,r,t,h-Z) for l,b,z,r,t,h in boxes if z<Z+90 and h>Z]
    upper=list(nav._tile(f['bounds'],local+[(l,b,0,r,t,120) for l,b,r,t in f['voids']]))
    n=len(rects)
    rects.extend(upper);elev.extend([(Z,)*4]*len(upper))
    links=nav._edges(rects,elev)
    root=nav._nearest(rects,elev,start,n)
    seen=nav._distances(rects,links,root,elev)
    assert all(i in seen and j in seen for i,j in indexes)
    assert len(upper)>0 and all(k in seen for k in range(n,len(rects)))
    l,b,r,t=f['bounds']
    for name,x,y,yaw,*z in s.points:
        if z==[Z] and l<x<r and b<y<t:
            q=nav._nearest(rects,elev,(x,y,Z),n)
            assert q in seen and not nav._offset(rects[q],(x,y,Z),elev[q]),name
    return len(upper)

def main():
    s=campus(('south',))
    obs=playable(s)
    from .south_art import paints
    made=set()
    for name,im in paints():
        assert name not in made
        assert im.mode==('RGBA' if name.startswith('scare_') else 'RGB'),name
        assert all(n>0 and n&(n-1)==0 for n in im.size),name
        made.add(name)
    used={m.split('/')[-1] for o in s.boxes for m in o.mats}
    used.update(m for _,_,_,m in s.surfaces)
    assert {m for m in used if m.startswith(('so_','scare_so_'))}==made
    for f in s.footprints:
        x,y,r,t=f.rect
        assert 0<=x<r<1000*48 and -250*48<y<t<510*48,f
        if f.key=='sport':assert x>860*48 and t<440*48,f
    facets(s)
    diagonals(s)
    clear(s,obs)
    n=connected(s,obs)
    m=check_raised(s,obs,'hall')
    k=check_raised(s,obs,'swim')
    print(f'{len(s.cores)} cores, {len(s.entrances)} entrances, {len(s.points)} views, '
          f'{len(s.original_goals)} legacy goals, {len(s.surfaces)} facets, '
          f'{len(polygons())} diagonal buildings, {n} connected ground checks, '
          f'{m} upper conference areas, {k} elevated pool walk areas, '
          f'{len(AXES)} clear approach routes, {len(residence_index())} identified residences')

if __name__=='__main__':main()
