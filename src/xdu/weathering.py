"""A few locally broken, still walkable surfaces on each playable street."""
from math import cos,sin,pi,hypot
from random import Random
import numpy as np

def paints():
    from PIL import Image,ImageDraw
    from scipy.ndimage import gaussian_filter
    for index in range(6):
        rng=np.random.default_rng(9753+index)
        r=Random(8067+index)
        def noise(k):
            a=gaussian_filter(rng.normal(size=(512,512)),k)
            return a/a.std()
        y,x=np.ogrid[:512,:512]
        grain=rng.normal(size=(512,512))
        low,mid,salt=noise(18),noise(4),noise(1.3)
        xi,yi=x-259,y-260
        # Plaster flakes curl out from the irregular perimeter. A dusty
        # mortar line and shadow separate the render from the substrate.
        d=np.hypot(xi*.83,yi*(1.3 if index%2 else 1.02))+low*19+mid*8+salt*3+grain*2
        dx=(x+44*(y//40)+3*mid+grain*.8)%88
        dy=(y+2*low+salt*.55)%40
        grout=(dy<5)|(dx<5)
        if index%2:
            color=np.where(grout[...,None],(87,83,71),(117,76,55)).astype(float)
            color+=(np.where((dy<1)|(dx<1),16,0)-np.where((dy>=5)&(dy<8),29,0))[...,None]
        else:
            color=np.array([103,102,92])+(np.maximum(salt-1,0)*29+low*7)[...,None]
        color+=((27*np.exp(-abs(d-154)/5)-47*np.exp(-abs(d-137)/7))+grain*12+mid*6)[...,None]
        color=np.where((d>146)[...,None],np.array([167,156,136])+(grain*15+mid*8)[...,None],color)
        a=np.clip(165-d,0,1)*255.
        wear=Image.fromarray(np.dstack((color.clip(0,255),a)).astype('uint8'))
        draw=ImageDraw.Draw(wear)
        def crack(cx,cy,a,n,wide):
            for j in range(n):
                ang=a+r.uniform(-.55,.55)
                X=cx+r.uniform(4,12)*cos(ang)
                Y=cy+r.uniform(5,11)*sin(ang)
                if not (5<X<506 and 5<Y<505):break
                w=max(1,round((1-j/n)*wide))
                draw.line((cx+1,cy+2,X+1,Y+2),(177,167,141,211),w+1)
                draw.line((cx,cy,X,Y),(39,36,31,246),w)
                if w>2 and j%6==3:crack(X,Y,a+r.choice((-1,1))*.97,11,2)
                cx,cy=X,Y
        for j in range(6):crack(241,249,j*pi/3+index*.8,38,r.randint(4,10))
        for _ in range(46):
            a=r.randint(103,391); b=r.randint(299,348)
            length=r.randint(27,152)
            draw.line((a,b,a-3,b+length),(61,49,38,106),r.randint(1,3))
        # Never reveal the edges of a rectangular image.
        edge=np.minimum(np.minimum(x,511-x),np.minimum(y,511-y))
        wear.putalpha(Image.fromarray((np.asarray(wear)[:,:,3]*np.clip(edge/27,0,1)).astype('uint8')))
        yield f'scare_spall{index}',wear
        # Broken aggregate, taken from the same batch as the wall grit.
        if index<3:
            gravel=(grain*12+mid*6+low*4+np.maximum(salt-1.16,0)*45)[...,None]
            aggregate=np.asarray(((40,39,36),(74,71,62),(106,101,90))[index])+gravel
            yield ('rift_bed','rift_edge','rift_lip')[index],Image.fromarray(aggregate.clip(0,255).astype('uint8'))

def damage_walls(s):
    from .mural import walls,free_probe,attach
    from scipy.spatial import cKDTree
    rnd=Random(s.chapter*663)
    points=np.asarray(s.course)
    steps=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
    path=np.asarray([np.interp(np.arange(0,steps[-1],77),steps,axis) for axis in points.T]).T
    tree=cKDTree(path)
    test=free_probe(s)
    placed=[]
    candidates=[]
    for f,sign,a,l,r,z,h,m,k in walls(s,('ei_read_','ei_dorm_','ei_mess_','em_limestone','em_bamboo','em_haitang','em_ding')):
        if r-l<83 or h-z<58 or m in ('silver','iron','lv_stair','shutters','tile','wr_zinc','wr_pool'):continue
        p=(a,(l+r)/2,z+9) if f<2 else ((l+r)/2,a,z+9)
        for j in tree.query_ball_point(p,376+(r-l)/2):
            x,y,H=path[j]
            d,u=(x,y) if f<2 else (y,x)
            if not 62<(d-a)*sign<408 or not H-70<z<H+49:continue
            width=min(rnd.randrange(38,73),int((r-l-5)*.5))
            mid=max(l+width+2,min(r-width-2,round(u)+rnd.randrange(-68,68)))
            if abs(mid-u)>91:continue
            X,Y=(a,mid) if f<2 else (mid,a)
            height=min((h-z)//2-3,rnd.randrange(29,48))
            Z=round(min(h-height-2,z+height+rnd.randint(3,30)))
            candidates.append((rnd.random(),X,Y,Z,f,width,height,(x,y,H),m))
    for _,x,y,z,f,w,h,eye,key in sorted(candidates):
        if any(hypot(x-a,y-b)<1140 for a,b,_,_,_ in placed):continue
        if any(hypot(x-a,y-b)<420 for a,b in (s.start,s.end)):continue
        if any(hypot(x-t['pos'][0],y-t['pos'][1])<213 for t in s.tasks):continue
        if not test(x,y,w+1,f,z,h+1,28):
            w=min(w,33);h=min(h,23)
            if not test(x,y,w+1,f,z,h+1,20):continue
        k=(2*(len(placed)+s.chapter)+int(key in ('lv_clay','ws_brick','brick','inside','plaster')))%6
        attach(s,x,y,z,f,w,h,'scare_spall%d'%k)
        placed.append((x,y,z,f,tuple(map(float,eye))))
        if len(placed)==7:break
    return placed

def damage_road(s):
    # Excise an asymmetric patch of the existing walkable finish and rebuild
    # it as an inclined broken rim over a shallow, darker depression. The
    # invisible walking slab stays continuous, including under bot feet.
    import shapely as sh
    from .planar import positive
    rng=Random(37002+s.chapter)
    allowed={'rd_walk','rd_path','rd_tile','rd_slab','rd_granite','rd_asphalt','rd_lane','rd_court'}
    bases=[];indexes=[];avoid=[]
    for i,(group,t,q,key) in enumerate(s.surfaces):
        if len(q)<3 or not -1<q[0][2]<8:continue
        if group=='streets' and key in allowed:
            obj=sh.Polygon([p[:2] for p in q])
            if obj.is_valid and obj.area>4800:
                bases.append(obj);indexes.append(i)
        elif key.startswith(('scare_rd_','scare_trail_','scare_cp_','scare_worn_')):
            avoid.append(sh.Polygon([p[:2] for p in q]))
    if not bases:return []
    index=sh.STRtree(bases)
    decor=sh.STRtree(avoid)
    blockers=np.array([o.b for o in s.boxes if not o.owner and o.b[2]<42 and o.b[5]>5.7])
    cuts={}; result=[]
    pts=np.asarray(s.course)
    distance=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    for n in np.arange(735,distance[-1]-650,rng.randint(1260,1780)):
        for _ in range(24):
            t=n+rng.uniform(-335,335)
            x,y,z=[np.interp(t,distance,d) for d in pts.T]
            if abs(z)>6:continue
            x=round(x+rng.uniform(-77,77));y=round(y+rng.uniform(-77,77))
            if any(hypot(x-a,y-b)<914 for a,b,c in result):continue
            if any(hypot(x-q['pos'][0],y-q['pos'][1])<233 for q in s.tasks):continue
            if len(blockers):
                l,b,g,r,v,h=blockers.T
                if np.any((l<x+63)&(r>x-63)&(b<y+63)&(v>y-63)):continue
            at=sh.Point(x,y)
            ids=list(index.query(at,predicate='within'))
            if not ids:continue
            j=max(ids,key=lambda j:s.surfaces[indexes[j]][2][0][2])
            i=indexes[j];level=s.surfaces[i][2][0][2]
            if i in cuts or abs(level-z)>2.8:continue
            a=rng.uniform(-pi,pi)
            u,v=cos(a),sin(a)
            length=rng.randint(32,76);width=rng.randint(13,31)
            outline=[]
            for k in range(15):
                th=-2*pi*k/15
                U=length*cos(th)*rng.uniform(.77,1.23)
                V=width*sin(th)*rng.uniform(.73,1.21)
                outline.append((round(x+U*u-V*v,3),round(y+U*v+V*u,3)))
            patch=sh.Polygon(outline)
            if not patch.is_valid or not bases[j].contains(patch.buffer(4)):continue
            if len(decor.query(patch,predicate='intersects')):continue
            floor=level-rng.uniform(2.7,4.2)
            lip=[];middle=[];hole=[]
            for U,V in outline:
                def pt(a,z):return round(x+(U-x)*a,3),round(y+(V-y)*a,3),round(z,3)
                lip.append(pt(1,level))
                middle.append(pt(.79,level+rng.uniform(.65,3.65)))
                hole.append(pt(.61,floor))
            s.group='weathering_walk' if s.surfaces[i][3]=='rd_walk' else 'weathering'
            for k in range(len(lip)):
                for A,B,key in ((lip,middle,'rift_lip'),(middle,hole,'rift_edge')):
                    s.facet([A[k-1],A[k],B[k]],key)
                    s.facet([A[k-1],B[k],B[k-1]],key)
                s.facet([hole[k-1],hole[k],(x,y,round(floor,3))],'rift_bed')
            body=bases[j].difference(patch)
            triangles=sh.constrained_delaunay_triangles(body).geoms
            group,t,_,key=s.surfaces[i]
            extra=[]
            for tri in triangles:
                q=list(tri.exterior.coords)[:-1]
                if positive(q):q.reverse()
                extra.append((group,t,tuple((*xy,level) for xy in q),key))
            assert abs(sum(q.area for q in triangles)+patch.area-bases[j].area)<.1
            cuts[i]=extra
            result.append((x,y,level))
            break
        if len(result)>={3:2,14:4}.get(s.chapter,7):break
    for i,extra in cuts.items():
        s.surfaces[i]=extra[0]
        s.surfaces.extend(extra[1:])
    return result

def install(s):
    was=s.group,s.tier
    s.group='weathering';s.tier=0
    s.spalling=damage_walls(s)
    s.breaks=damage_road(s)
    s.group,s.tier=was
