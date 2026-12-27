"""Small-scale FAST cable demonstrator and dry fountain. Facets for both renderers."""
import math

def polar(x,y,r,t,z):
    return (round(x+r*math.cos(t),3),round(y+r*math.sin(t),3),z)

def fit(s,xy):
    x,y=xy(919,856)
    # Recessed foyer, piers and strip lighting at both ends of the passage.
    s.box(x-132,y-644,0,x+132,y+644,6,'tile',structural=True)
    for j in (-1,1):
        v=y+351*j
        for k in (-1,1):
            a=x+122*k
            s.box(a-10,v-168,6,a+10,v-139,128,'stone')
            s.box(a-10,v+139,6,a+10,v+168,128,'stone')
            s.box(a-9,v-139,6,a+9,v+139,19,'iron')
        s.box(x-10,v-79,122,x+10,v+79,128,'tube')
        s.pools.append((x,v,96,(76,93,92) if j<0 else (49,47,31),235))
    def item(k,a,b,z,yaw):
        m=next(p['model'] for p in s.props if p['kind']==k)
        s.prop(k,m,x+a,y+b,z,yaw)
    for k,a,b,z,yaw in [('bin',-94,-247,6,11),('luggage',90,-386,6,151),
                        ('luggage',82,-420,6,81),('cone',76,-561,6,28),('cone',86,-625,6,0),
                        ('bench',-295,-123,3,90),('bench',304,121,3,270),
                        ('bin',403,119,3,228),('luggage',-233,-98,3,17)]:
        item(k,a,b,z,yaw)
    s.points.append(('竹园23号楼 · 内院门厅',x,y-595,90,6))
    x,y=xy(298,449)
    # Six tripod bearings. Keep the grass and path between the masts accessible.
    for i in range(6):
        u,v,_=polar(x,y,452,math.tau*i/6,0)
        s.box(u-30,v-30,0,u+30,v+30,26,'stone',structural=True)
        s.box(u-11,v-11,26,u+11,v+11,394,'silver',structural=True)
        s.box(u-14,v-14,394,u+14,v+14,410,'red',structural=True)
    s.labels.append(('射电望远镜模型',x,y))
    s.points.append(('图书馆南 · 六塔悬索模型',*xy(289,407),78))
    u,v=xy(944,458)
    s.box(u-35,v-35,0,u+35,v+35,31,'stone',structural=True)
    s.box(u-12,v-12,31,u+12,v+12,68,'iron')
    s.labels.append(('西小电喷泉',u,v))
    s.points.append(('银杏大道 · 停水的喷泉',*xy(951,445),119))
    if s.chapter==0:
        s.points.extend([('值班室 · 从东侧靠近',9920,-803,159),
                         ('值班室 · 侧墙',9510,-1117,121),
                         ('竹园2号楼 · 共用客厅',6072,10841,90,414),
                         ('丁香14号楼 · 公共厅',-4368,-5535,90,414),
                         ('丁香餐厅 · 连体桌',-4930,-3258,50,6)])
    for p in s.props:
        a,b,c=p['origin']
        if p['kind']=='bush' and math.hypot(a-x,b-y)<325:
            p['origin']=[x-496,b,0]

def facets():
    # A pair of perpendicular ribbons keeps the suspended cables visible from
    # either bank. They are above player height throughout.
    x,y=-4848,-624
    def strap(p,q,width,key):
        dx,dy,dz=[a-b for a,b in zip(p,q)]
        L=math.hypot(dx,dy)
        for a,b,c in [(width*dy/L,-width*dx/L,0),(0,0,width)]:
            def edge(r,k):return tuple(round(u+k*v,3) for u,v in zip(r,[a,b,c]))
            side=(edge(p,1),edge(q,1),edge(q,-1),edge(p,-1))
            yield side,key
            yield side[::-1],key
    def ring(x,y,n,section):
        for i in range(n):
            a,b=math.tau*i/n,math.tau*(i+1)/n
            for (r,z,m),(R,Z,_) in zip(section,section[1:]):
                yield (polar(x,y,r,a,z),polar(x,y,R,a,Z),polar(x,y,R,b,Z),polar(x,y,r,b,z)),m
    for i in range(6):
        a=math.tau*i/6
        high=polar(x,y,452,a,403)
        yield from strap(high,polar(x,y,43,a,231),2.2,'iron')
        yield from strap(high,polar(x,y,472,a,16),2.8,'silver')
    yield from ring(x,y,12,[(3,167,'iron'),(29,182,'silver'),(49,218,'iron'),(49,231,'red'),(40,235,'silver'),(3,246,'silver')])
    # Dry, slightly recessed stone coping. The middle contains only the pipe.
    yield from ring(10656,-408,20,[(93,0,'stone'),(93,15,'silver'),(78,15,'stone'),(78,8,'glazing'),(12,8,'glazing')])

