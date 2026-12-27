"""Fit ordinary floors to a standing survivor while retaining authored horizontal distances.
Run after layout, before model streaming, nav, VScript export and rendering.
"""
from source import vec, decoration, shade_lip
from functools import lru_cache

# Big public assembly halls, D's raised plaza and pool have independent sections.
BLOCKS={'a','b','c','e','f','g','lib','ht','zy','dx','xy2','admin','act','hospital','community','service'}
STACKS={'b','f','g','lib','ht','zy','dx'}

def height(h):
    if h<=64:return h
    # Keep desk, seat, switch and railing heights. Compress the high wall
    # above them. All landing surfaces share the same integer datum.
    n=int((h+2)//208)
    q=h+2-n*208
    if q<=68:r=q
    elif q<=125:r=68+(q-68)*46/57
    elif q<=187:r=114+(q-125)*26/62
    else:r=140+(q-187)*16/21
    return round(n*156+r-2)

def incline(z):
    return (3*z-2)//4

def apply(s):
    zones=[]
    for key,x,y,w,d in s.buildings:
        if key not in BLOCKS:continue
        l,b,r,t=x-w//2,y-d//2,x+w//2,y+d//2
        zones.append((l-113,b-(245 if key=='b' else 145),r+113,t+145))
    zones.extend([(-5370,8700,-2640,10572),(-2980,8920,-2780,9320),
                  (6740,10790,6960,11090),(-3690,-5620,-3470,-5300)])
    stairs={}
    for f in s.upper:
        l,b,r,t=f['bounds']
        if not any(a<=(l+r)/2<=c and v<=(b+t)/2<=u for a,v,c,u in zones):continue
        if f.get('outdoor'):continue
        f['z']=height(f['z'])
        if 'from_z' in f:f['from_z']=height(f['from_z'])
        if 'gallery' in f:
            f['gallery']=[(rect,tuple(incline(z) for z in hs)) for rect,hs in f['gallery']]
        new=[]
        for x,y,dx,dy,w,n,run,rise in f['stairs']:
            assert not dy and (n,rise) in ((13,16),(17,12)),f
            new.append((x,y,dx,dy,w,n,run,12 if n==13 else 9))
            if n==17:
                a,c=sorted((x,x+dx*run*n))
                stairs[x,y]=(a,y-99,c,y+99)
                for j in range(n):stairs[x+dx*(12+24*j),y]=9*(j+1)
        f['stairs']=new
    s.human_zones=zones
    @lru_cache(None)
    def inside(x,y):
        return any(l<=x<=r and b<=y<=t for l,b,r,t in zones)
    def z_at(x,y,z):
        return height(z) if inside(x,y) else z

    for o in s.boxes:
        if getattr(o,'fixed_height',False):continue
        l,b,z,r,t,h=o.b
        x,y=(l+r)/2,(b+t)/2
        tread=stairs.get((x,y))
        outside=not inside(x,y)
        if isinstance(tread,int) and r-l==24 and t-b==164 and z==0:
            o.b=l,b,z,r,t,tread
            o.structural=True
            continue
        if (r-l,t-b)==(108,14) and z==0 and h in (88,142,196,250):
            if any(isinstance(rect,tuple) and rect[0]<=x<=rect[2] and rect[1]<=y<=rect[3] for rect in stairs.values()):
                o.b=l,b,z,r,t,round(48+(h-40)*.75)
                continue
        if outside or h<=64 or 'tools/toolsskybox' in o.mats:continue
        # Preserve explicitly authored collision classes across the height change.
        o.scale_visual=decoration(o)
        o.scale_lip=shade_lip(o)
        if hasattr(o,'tread_direction'):
            z2,h2=incline(z),incline(h)
        elif getattr(o,'slope',False):
            if r-l==52:h2=incline(h);z2=h2-18
            else:z2=incline(z+1)-1;h2=z2+55
        else:
            z2,h2=height(z),height(h)
            if h2<=z2:h2=z2+1
        o.b=l,b,z2,r,t,h2
        if o.owner:
            o.owner['origin']=vec((x,y,(z2+h2)/2))
            o.owner['_fixed_height']=True
    # Match the collision strip to each 104 HU NAV polygon on the three
    # inclined B galleries. Visible ramps stay continuous. The largest rise
    # is 12 HU, comfortably below the 18 HU step limit.
    retained=[]
    for o in s.boxes:
        a,b,z,c,d,h=o.b
        if getattr(o,'slope',False) and b==2651 and c-a==52:
            if (a+5476)%104==0:continue
            o.b=a-52,b,z,c,d,h
        retained.append(o)
    s.boxes=retained
    for e in s.entities:
        if e.get('_fixed_height') or 'origin' not in e:continue
        x,y,z=map(float,e['origin'].split())
        if inside(x,y) and z>64:e['origin']=vec((x,y,height(z)))
    for p in s.props:
        if p.get('_fixed_height'):continue
        x,y,z=p['origin']
        p['origin'][2]=z_at(x,y,z)
    for data in (s.pools,s.gallery_lights):
        data[:]=[(x,y,z_at(x,y,z),c,r) for x,y,z,c,r in data]
    for data,size in ((s.points,5),(s.waypoints,4),(s.drying_decks,4)):
        for i,p in enumerate(data):
            if len(p)!=size:continue
            h=incline(p[-1]) if p[0].startswith('B 南楼斜廊') else z_at(p[1],p[2],p[-1])
            data[i]=(*p[:-1],h)
    for stage in s.route:
        for item in stage['goals']:
            for key in ('pos','second'):
                p=item[key]
                p[2]=z_at(*p)
    assert next(q for g in s.route for q in g['goals'] if q['code']=='ht707')['pos'][2]==934

