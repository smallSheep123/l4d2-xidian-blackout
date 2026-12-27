"""Residential bars from the survey polygons and the southwest service yards."""
import json
from functools import lru_cache
from math import hypot,ceil,sin,cos,tau
from pathlib import Path
from source import HIDE
from .world import xy,uv,ext
from .living import Front,visual
from .south_labs import face,deck,wing
from .south_venues import prop
from .planar import shaped

# Number on the public campus map -> OSM way in survey.json. The eastern
# portion of E was mapped separately from the other residential buildings.
RESIDENTIAL=(None,
    # A 1–12
    1434612409,1434612410,1434612396,1434612389,1434612397,1434612407,
    1434612395,1434612408,1434612406,1434612403,1434612404,1434612405,
    # B 13–23
    1434612394,1434612393,1434612392,1434612391,1434612388,1434612402,
    1434612401,1434612400,1434612399,1434612398,1434612390,
    # C 24–32
    1434612417,1434612418,1434612371,1434612369,1434612370,1434612372,
    1434612375,1434612374,1434612373,
    # D 33–43
    1434612380,1434612386,1434612385,1434612381,1434612382,1434612376,
    1434612377,1434612383,1434612379,1434612378,1434612384,
    # E 44–58
    1183390326,1183390327,1183390328,1183390329,1183390333,
    1183390332,1183390331,1183390330,1183390334,1183390335,
    1183390336,1183390337,1183390340,1183390339,1183390338)

def district_name(i):
    area='A' if i<=12 else 'B' if i<=23 else 'C' if i<=32 else 'D' if i<=43 else 'E'
    return f'{area}区{i}号楼'

def residence_index():
    """Return (way, grid centre) by display name. A11 has a deeper game interior."""
    rect={o['id']:o['rect'] for o in _rows()}
    result={district_name(i):(k,tuple(rect[k][:2])) for i,k in enumerate(RESIDENTIAL) if i}
    for i,k in enumerate((1434612416,1434612415),1):
        result[f'教师公寓{i}号楼']=(k,tuple(rect[k][:2]))
    return result

def _style(i):
    # Three distinct long elevations. The C24–31 recessed stairs project
    # less than the stepped blue end bays on the outside streets.
    if 24<=i<=31:return 'courtyard'
    if i in (6,8,10,11,12,37,41,42,43,48,49,50,51,55,56,57,58) or 18<=i<=23:
        return 'corner'
    return 'recess'

@lru_cache(None)
def _rows():
    rows=json.loads(Path(__file__).resolve().parents[1].joinpath('survey.json').read_text(
        encoding='utf8'))['objects']
    return [o for o in rows if 'building' in o['tags'] and o['rect'][0]>132 and o['rect'][1]<205]

@lru_cache(None)
def polygons():
    """Open rings, counterclockwise, in raw 48-HU survey cells, by OSM way."""
    result={}
    for o in _rows():
        if o['rect'][0]<=455:continue
        ring=o['poly']
        if ring[0]==ring[-1]:ring=ring[:-1]
        area=sum(a*d-b*c for (a,b),(c,d) in zip(ring,ring[1:]+ring[:1]))
        result[o['id']]=tuple(map(tuple,ring if area>0 else ring[::-1]))
    return result

def _inside_strips(poly):
    """Inscribe solid strips in a convex tilted footprint. Evaluate both
    ends of every interval; a centre sample would put corners into the lane.
    Narrower pieces at the ends keep the short faces from becoming leaky."""
    edges=list(zip(poly,poly[1:]+poly[:1]))
    cuts=sorted({a for a,b in poly})
    def span(x):
        hits=[b+(d-b)*(x-a)/(c-a) for (a,b),(c,d) in edges
              if a!=c and min(a,c)<=x<=max(a,c)]
        return min(hits),max(hits)
    for k,(a,A) in enumerate(zip(cuts,cuts[1:])):
        n=ceil((A-a)/(78 if k==1 else 29))
        for i in range(n):
            u=round(a+i*(A-a)/n)
            v=round(a+(i+1)*(A-a)/n)
            lo,hi=span(u)
            l,h=span(v)
            b=ceil(max(l,lo))
            t=int(min(h,hi)//1)
            if t>b:yield u,b,v,t

def _crown(s,pt,u,z,style):
    """Roof housing aligned with the long axis, with a narrow perimeter lip."""
    w,d,h={'corner':(83,108,134),'recess':(102,133,154),'courtyard':(53,201,44)}[style]
    c=-222 if style=='courtyard' else -131
    def corners(w,d,Z):
        return [pt(u+a,c+b,Z) for a,b in ((-w,-d),(w,-d),(w,d),(-w,d))]
    # The local frame is left-handed. The top face follows this winding.
    a,b=corners(w,d,z),corners(w,d,z+h)
    for j in range(4):
        k=(j+1)%4
        s.facet((b[k],b[j],a[j],a[k]),'nic_screen' if j==2 and style!='courtyard' else 'so_pier')
    s.facet(corners(w+3,d+3,z+h),'so_rib')

def _bay(s,pt,u,width,depth,H,m):
    for a,v,b,V,key in ((u,0,u,depth,'so_pier'),(u,depth,u+width,depth,m),
                        (u+width,depth,u+width,0,'so_pier')):
        s.facet((pt(a,v,H),pt(b,V,H),pt(b,V,146),pt(a,v,146)),key)
    s.facet((pt(u,0,H),pt(u+width,0,H),pt(u+width,depth,H),pt(u,depth,H)),'roof')
    s.facet((pt(u,depth,146),pt(u+width,depth,146),pt(u+width,0,146),pt(u,0,146)),'so_pier')

def _tilted(s,number,grid):
    s.group='south_'+str(number)
    i=RESIDENTIAL.index(number)
    title=district_name(i)
    profile=_style(i)
    p=[xy(*pt) for pt in grid]
    H=1609
    # Seven 146.3 HU floors per 1024 texels. Both long sides face outwards.
    for a,b in zip(p,p[1:]+p[:1]):
        x,y=a
        X,Y=b
        length=hypot(X-x,Y-y)
        side='bookend' if length<713 else 'south' if X>x else 'north'
        s.facet(((*a,H),(*b,H),(*b,0),(*a,0)),'so_diag_'+side)
        s.facet(((*a,H+19),(*b,H+19),(*b,H),(*a,H)),'so_pier')
        dx,dy=(X-x)/length,(Y-y)/length
        def pt(u,v,z):
            return round(x+u*dx+v*dy,4),round(y+u*dy-v*dx,4),z
        units=max(1,round(length/938))
        if side=='south':
            pitch=length/units
            for j in range(units):
                mid=(j+.5)*pitch
                if profile=='corner':
                    for x0 in (j*pitch+13,(j+1)*pitch-141):
                        _bay(s,pt,x0,128,48,H,'so_bay')
                    if pitch>700:_bay(s,pt,mid-64,128,39,H,'so_bay')
                elif profile=='recess':
                    for side0 in (-1,1):
                        _bay(s,pt,mid+side0*(pitch*.5-103)-82,164,32,H,'so_recess')
                    # Leave an inset under a small canopy on the footpath.
                    s.tier=1
                    s.facet((pt(mid-62,4,109),pt(mid+62,4,109),
                             pt(mid+62,4,0),pt(mid-62,4,0)),'so_foyer')
                    for zz,m in ((111,'ceiling'),(121,'so_pier')):
                        q=(pt(mid-78,0,zz),pt(mid+78,0,zz),pt(mid+78,94,zz),pt(mid-78,94,zz))
                        s.facet(q if zz>111 else q[::-1],m)
                    s.facet((pt(mid-78,94,121),pt(mid+78,94,121),
                             pt(mid+78,94,111),pt(mid-78,94,111)),'silver')
                    s.tier=0
                else:
                    for a0 in (-119,119):
                        _bay(s,pt,mid+a0-62,124,34,H,'so_slot')
                    # The two full-height screen walls at the stair return.
                    s.tier=1
                    for off in (-190,175):
                        _bay(s,pt,mid+off,15,61,H,'so_pier')
                    s.tier=0
        if side!='north':continue
        # Low cantilever canopies, sheltered switchgear and roof overruns.
        for j in range(units):
            A=length/units
            u=(j+.5)*A
            s.tier=1
            s.facet((pt(u-60,4,115),pt(u+60,4,115),pt(u+60,4,0),pt(u-60,4,0)),'so_foyer')
            s.facet((pt(u-95,0,118),pt(u+95,0,118),pt(u+95,85,118),pt(u-95,85,118)),'so_pier')
            s.facet((pt(u-95,0,107),pt(u-95,85,107),pt(u+95,85,107),pt(u+95,0,107)),'ceiling')
            s.facet((pt(u-95,85,118),pt(u+95,85,118),pt(u+95,85,107),pt(u-95,85,107)),'silver')
            for k in (-1,1):
                a=u+k*95
                q=(pt(a,85,118),pt(a,0,118),pt(a,0,107),pt(a,85,107))
                s.facet(q if k>0 else q[::-1],'so_pier')
            # Sloped reveal into the dark glass, inside the width of the hood.
            for k in (-1,1):
                a,b=sorted((u+k*56,u+k*73))
                q=tuple(pt(t,14 if abs(t-u)>64 else 4,z) for t,z in
                        ((a,107),(b,107),(b,0),(a,0)))
                s.facet(q,'so_stack')
            if not j:
                s.pools.append((*pt(u,31,99),(84,81,64),189))
            s.tier=0
            _crown(s,pt,u,H+19,profile)
            s.tier=1
            # Doorstep only. The independent path generator handles walkways.
            s.facet((pt(u-94,0,6),pt(u+94,0,6),pt(u+94,114,6),pt(u-94,114,6)),'so_walk')
            s.tier=0
    s.facet([(*a,H+19) for a in p[::-1]],'roof')
    shaped(s,p,0,H+19)
    for a,b,c,d in _inside_strips(p):
        s.site(title,*uv(a,b),*uv(c,d),H+19)

def _gables(s,L,B,R,T,z,h,levels):
    """Side elevations have a single narrow column of windows near the
    stair, as seen in the south-facing site view. Preserve the solid ends."""
    for j in (0,1):
        f=Front(s,R if j else L,(B+T)//2,j)
        u=round((j-.5)*(T-B)*.43)
        f.box(u-61,-12,z,u+62,1,h,'so_pier',f'so_end{levels}',decor=True)
        s.tier=1
        f.box(u-76,-17,z,u-55,-4,h+26,'so_stack',decor=True)
        f.box(u-79,-21,h+24,u+72,56,h+32,'so_pier',decor=True)
        s.tier=0

def _flat(s,o):
    u,v,w,d=o['rect']
    i=RESIDENTIAL.index(o['id'])
    name=district_name(i)
    profile=_style(i)
    s.group='south_'+str(o['id'])
    rect=u-w/2,v-d/2,u+w/2,v+d/2
    L,B,R,T=ext(*rect)
    H=1609
    s.block(name,*rect,H,'so_pier')
    _gables(s,L,B,R,T,0,H,11)
    for side in (2,3):
        f=Front(s,L if side==2 else R,B if side==2 else T,side)
        face(f,R-L,0,H,'so_flat' if side==2 else 'so_corridor')
        if side==2:
            # A few paired projecting bays break the south frontage. Match
            # the two outside bays of each seven-window panel beneath them.
            parts=max(1,round((R-L)/921))
            pitch=(R-L)/parts/7
            for i in range(parts):
                for j in (0,6):
                    a=(i*7+j)*pitch
                    depth=42 if profile=='corner' else 25
                    f.box(a+5,-depth,0,a+pitch-5,0,H,'so_pier',
                          'so_projecting' if profile=='corner' else 'so_recess_bay')
                    s.tier=1
                    f.box(a,-41,H,a+pitch,0,H+21,'so_stack',decor=True,top='so_pier')
                    s.tier=0
                if profile=='corner':
                    a=(i*7+3)*pitch
                    f.box(a+6,-34,0,a+pitch-6,0,H,'so_pier','so_projecting')
    deck(s,rect,H)
    n=max(1,round(w/19))
    for j in range(n):
        a=(R-L)*(j+.5)/n
        f.box(a-89,-97,111,a+89,-1,128,'so_pier')
        s.tier=1
        f.skin(a-56,-4,1,a+56,111,'so_unit')
        f.box(a-64,-22,0,a-53,-2,111,'so_stack',decor=True)
        f.box(a+53,-22,0,a+64,-2,111,'so_stack',decor=True)
        f.box(a-96,-103,122,a+96,0,129,'iron',decor=True)
        f.light(a,-55,111,not j)
        s.tier=0
        f.box(a-76,48,H+15,a+76,211,H+166,'so_pier','nic_screen',decor=True,top='roof')
        # Shallow air shaft breaks the flat face at each stair column.
        f.box(a+79,-22,0,a+108,-1,H+36,'so_pier')
        if j==0:
            prop(s,'bin','street/trashbin01',*f.pt(a-146,-42),0)
    s.tier=1
    for j in (-1,1):
        a=(L+R)//2+j*(R-L)//4
        visual(s,a-19,B-24,0,a+19,B-1,H+22,'so_pier')
    s.tier=0

def _tower(s,o):
    u,v,w,d=o['rect']
    s.group='south_'+str(o['id'])
    title='教师公寓'+('1号楼' if v>80 else '2号楼')
    # Two near-square shafts, each with a roof headhouse, flank the
    # recessed middle link in both GIS towers. The east/west stair slots
    # are visible from the nearby maintenance street.
    h=17*148
    middle=(u-3,v-4,u+3,v+4)
    s.block(title,*middle,h-19,'so_foyer')
    deck(s,middle,h-19)
    for j,(a,b) in enumerate(((u-w/2,u-3),(u+3,u+w/2))):
        rect=a,v-6.5,b,v+6.5
        L,B,R,T=ext(*rect)
        s.block(title,*rect,h,'so_pier')
        for side in (2,3):
            f=Front(s,L if side==2 else R,B if side==2 else T,side)
            face(f,R-L,0,h,'so_teacher',776)
            for i in range(4):
                c=(R-L)*i/3
                f.box(c-18,-24,0,c+18,0,h+25,'so_pier')
        f=Front(s,R if j else L,(B+T)//2,j)
        f.box(-157,-16,0,157,-1,h,'so_pier','so_tower_slot')
        for c in (-181,181):
            f.box(c-27,-28,0,c+27,0,h+21,'so_pier')
        deck(s,rect,h)
        x=(L+R)//2
        s.box(x-177,T-359,h+15,x+162,T-83,h+212,'so_pier',sides={2:'nic_screen',5:'roof'})
        visual(s,x-185,T-368,h+207,x+169,T-77,h+218,'so_pier',sides={5:'roof'})
        s.tier=1
        for c in (-102,-31,41,109):
            f.box(c-5,-26,4,c+5,-16,h,'silver',decor=True)
        for a0 in (L+36,R-97):
            visual(s,a0,B+77,h+15,a0+63,T-123,h+38,'iron')
        s.tier=0
    front=Front(s,*xy(u,v+4),3)
    front.pavement(-143,-277,143,0,'stone',6)
    front.box(-144,-117,117,144,0,130,'so_pier')
    front.skin(-98,-4,0,98,117,'so_unit')
    front.light(0,-68,117)
    for a in (-126,126):front.post(a,-93,5,117,15,'silver')
    s.look(title+' · 北立面',u+15,v+21,-131)

def _school(s):
    s.group='south_kindergarten'
    title='南社区幼儿园'
    for rect in ((410,150,443,160),(410,126,432,150),(432,126,443,139)):
        wing(s,title,rect,0,458,'so_school')
        deck(s,rect,458)
    for rect in ((432,139,443,150),(414,117,441,126)):
        a,b,r,t=ext(*rect)
        s.pave(a,b,0,r,t,4,'so_court_base')
    for m,rect in [('nic_siding',(418,118,437,124)),('gold',(419,119,435,123))]:
        a,b,r,t=ext(*rect)
        s.skin(a,b,4,r,t,6 if m=='gold' else 5,m,(5,))
    for u in (416,429,438):
        prop(s,'tree','foliage/urban_tree01',*xy(u,116),0)
    for u in (434,439):
        prop(s,'bench','urban/bench001',*xy(u,148),4,-90)
    a,b,r,t=ext(422,144,433,147)
    visual(s,a,b,474,r,t,495,'so_pier',sides={5:'so_foyer'})
    f=Front(s,*xy(443,132),1)
    f.box(-257,-18,9,223,0,443,'so_stack','so_school_art',decor=True)
    for a in (-135,73):
        f.box(a-21,-26,18,a+21,-16,404,'so_foyer',decor=True)
    # The eastern entrance in the model returns to a small sheltered court.
    f=Front(s,*xy(432,144),1)
    f.box(-205,-39,89,205,0,134,'so_stack',decor=True)
    f.skin(-109,-4,3,109,90,'so_foyer')
    for a in (-126,126):f.post(a,-31,0,92,10,'silver')
    s.block('幼儿园值班房',442,153,446,160,131,'so_utility',roof='so_pier')
    for i in range(3):
        f=Front(s,*xy(443,133),1)
        f.box(-271,-21,443+i*8,211,-14,447+i*8,'silver',decor=True)

def homes(s,x,y,w,d):
    # One occupied commercial ground floor on the parcel of OSM 1434612404.
    # Its deeper interior is preserved. The upper floors join the other bars.
    l,b,r,t=x-w//2,y-d//2,x+w//2,y+d//2
    title='南社区'
    s.shell(title,*uv(l,b),*uv(r,t),535,'so_foyer')
    s.box(l,b,530,r,t,1609,'so_pier')
    _gables(s,l,b,r,t,531,1609,7)
    # Distinct shopfronts along the deeper playable block. Both short
    # elevations also have an open doorway in the retained interior.
    for i in (0,1):
        f=Front(s,r if i else l,y,i)
        f.skin(-d//2+8,-2,154,d//2-8,531,'so_semi')
        for j in (-1,1):
            a=j*271
            f.box(a-156,-24,13,a+156,-9,116,'so_foyer',decor=True)
            f.box(a-164,-40,104,a+164,-9,124,'nic_bronze',decor=True)
            f.box(a-164,-30,0,a+164,-9,17,'so_stack',decor=True)
            for k in (-1,1):
                u=a+154*k
                f.box(u-9,-31,0,u+9,-8,114,'so_pier',decor=True)
        f.box(-105,-109,136,105,-8,151,'so_pier',decor=True)
        f.light(0,-56,136)
    for side in (2,3):
        f=Front(s,l if side==2 else r,b if side==2 else t,side)
        face(f,w,530,1609,'so_upper_n' if side==3 else 'so_upper_s')
        f.pavement(-44,-149,w+44,0,'stone',5)
        f.entrance(title+('北口' if side==3 else '南口'),w//2,-176)
    deck(s,(*uv(l,b),*uv(r,t)),1609)
    for o in _rows():
        i=o['id']
        if i==1434612404:continue
        if i in polygons():_tilted(s,i,polygons()[i])
        elif i in (1434612415,1434612416):_tower(s,o)
        elif i==1434612411:_school(s)
        else:_flat(s,o)
    s.group='south_parking'
    for a,b,r,t in ((148,61,170,65),(150,156,173,160),(152,169,173,173)):
        L,B,R,T=ext(a,b,r,t)
        s.pave(L,B,0,R,T,4,'stone')
        s.box(L,B,119,R,T,129,'so_rib')
        for c in range(L+52,R-46,216):
            s.box(c-5,B+8,4,c+5,B+18,119,'iron',structural=True)
            s.box(c-6,T-27,4,c+6,T-17,119,'iron',structural=True)
    s.look('南社区 · 东侧斜楼',543,50,32)
    s.look('南社区 · 北侧街面',318,189,-11)
    _rim(s)
    _short_wings(s)

def _short_wings(s):
    """Two small curved red buildings in HousingC, along the lab approach.
    Functions and door locations are unknown, so there is no address sign."""
    for i,(a,b,c,d) in enumerate(((806,148,798,162),(858,44,852,55))):
        s.group='south_red_'+str(i)
        title=('C区' if not i else 'E区')+'路边附房'
        x,y=xy(a,b)
        A,B=xy(c,d)
        length=hypot(A-x,B-y)
        dx,dy=(A-x)/length,(B-y)/length
        def pt(j,v):
            u=j*length/5
            w=v+37*(1-((j-2.5)/2.5)**2)
            return round(x+u*dx+w*dy),round(y+u*dy-w*dx)
        for j in range(5):
            p=[pt(j,74),pt(j+1,74),pt(j+1,-74),pt(j,-74)]
            shaped(s,p,0,216)
            s.facet([(*q,216) for q in p[::-1]],'so_pier')
            for a0,b0 in [(0,1),(2,3)]+([(3,0)] if j==0 else [(1,2)] if j==4 else []):
                for z,h,m in ((0,113,'so_stack'),(113,183,'so_foyer'),(183,218,'so_stack')):
                    s.facet(((*p[a0],h),(*p[b0],h),(*p[b0],z),(*p[a0],z)),m)
            left,right=zip(*p)
            s.site(title,*uv(min(left),min(right)),*uv(max(left),max(right)),218)

def _pitch(s,rect,h):
    """A low ridge along the longer wall of a work shed."""
    l,b,r,t=ext(*rect)
    f=Front(s,l,b,2) if r-l>=t-b else Front(s,r,b,1)
    w,d=max(r-l,t-b),min(r-l,t-b)
    p=lambda x,y,z:(*f.pt(x,y),z)
    peak=h+min(103,max(28,round(d*.14)))
    for a,A,Z,H in ((0,d//2,h,peak),(d//2,d,peak,h)):
        s.facet((p(-8,a,Z),p(-8,A,H),p(w+8,A,H),p(w+8,a,Z)),'so_blue_roof')
    for u in (0,w):
        q=(p(u,0,h),p(u,d//2,peak),p(u,d,h))
        s.facet(q if u==0 else q[::-1],'so_stack')
    f.box(-9,d//2-5,peak-4,w+9,d//2+5,peak+5,'iron',decor=True)

def yards(s,x,y,w,d):
    s.shell('后勤维修站',*uv(x-w//2,y-d//2),*uv(x+w//2,y+d//2),318,'brick')
    for i in (-1,1):
        f=Front(s,x,y+i*d//2,3 if i==1 else 2)
        f.entrance('维修站'+('北门' if i>0 else '南门'),0,-190)
        f.pavement(-433,-177,433,0,'stone',5)
    s.group='south_plant'
    # The red boiler hall, chimney and yard are separate from the brick
    # courtyard beside the maintenance core. Roof pitches follow GIS views.
    _heating(s)
    for name,rect,h,roof in [
            ('后勤基地北翼',(86,179,117,188),312,'roof'),
            ('后勤基地北翼',(108,170,117,179),312,'roof'),
            ('后勤基地西翼',(81,131,90,145),438,'roof'),
            ('后勤基地西翼',(81,167,90,174),438,'roof'),
            ('后勤基地东铺',(110,130,119,144),166,'roof'),
            ('南库房',(86,116,117,123),174,'so_blue_roof'),
            ('南库房',(86,104,92,116),169,'so_blue_roof'),
            ('南库房',(82,83,119,89),177,'so_blue_roof'),
            ('南库房',(82,55,88,83),177,'so_blue_roof'),
            ('南库房',(111,60,119,83),177,'so_blue_roof'),
            ('南库房',(98,62,103,77),153,'so_blue_roof'),
            ('南库房',(78,28,118,51),318,'so_blue_roof'),
            ('南侧棚房',(19,6,64,13),164,'so_blue_roof'),
            ('南侧棚房',(76,5,121,13),297,'so_blue_roof'),
            ('污水处理机房',(19,35,43,43),287,'so_rib'),
            ('污水处理机房',(19,46,39,82),221,'so_rib'),
            ('污水处理机房',(49,43,67,60),301,'so_blue_roof'),
            ('污水处理机房',(52,66,64,79),145,'so_blue_roof')]:
        a,b,c,t=rect
        if name in ('后勤基地北翼','后勤基地西翼'):
            wing(s,name,rect,0,h,'so_school' if h>400 else 'so_lab_base')
            deck(s,rect,h)
        else:
            s.block(name,*rect,h,'brick' if name.startswith('后勤') else 'so_utility',roof=roof)
        if roof=='so_blue_roof':_pitch(s,rect,h)
        f=Front(s,*xy(c,(b+t)/2),1)
        if t-b>=9:
            f.box(-97,-8,0,97,0,111,'shutters',decor=True)
            f.box(-109,-47,111,109,-5,122,'silver',decor=True)
        if name=='后勤基地东铺':
            f.box(-221,-7,0,221,0,104,'so_foyer',decor=True)
            f.box(-214,-16,96,214,-7,116,'nic_siding','so_fascia',decor=True)
            f.box(-85,-82,112,85,-18,122,'silver',decor=True)
            for u in (-186,-65,65,186):
                f.box(u-3,-16,0,u+3,0,94,'silver',decor=True)
            f.light(0,-57,112)
            for j in (-1,1):prop(s,'bin','street/trashbin01',*f.pt(152*j,-26),0)
        if h>200 and t-b>9:f.light(0,-32,111)
    # Place treatment equipment only in the gaps between marked halls.
    for a in (43,69):
        for b in (48,65):
            s.block('污水处理',a,b,a+5,b+12,53,'stone',roof='pond')
            L,B,R,T=ext(a,b,a+5,b+12)
            for X in (L+6,R-6):
                visual(s,X-6,B,53,X+6,T,79,'silver')
            visual(s,L,B+248,54,R,B+288,71,'iron')
    for u,v in ((31,122),(44,139),(79,95),(94,95),(106,96),(92,113),(119,144)):
        prop(s,'barrier','c17/concrete_barrier001a',*xy(u,v),0,12)
        prop(s,'cone','fortifications/orange_cone001_reference',*xy(u+1.7,v+.5),0)
        prop(s,'litter','fairgrounds/garbage_pile03',*xy(u-1,v+.6),0,54)
    s.look('后勤基地 · 暖气中心',23,121,57)

def _rim(s):
    """The GIS distinguishes the central kitchen and the faculty shops.
    A gable, curved hangar sheet and plain slab are three different roofs."""
    s.group='south_rim'
    def shed(title,a,b,c,d,width,h,style):
        x,y=xy(a,b)
        X,Y=xy(c,d)
        length=hypot(X-x,Y-y)
        dx,dy=(X-x)/length,(Y-y)/length
        W=24*width
        def pt(u,v):return round(x+u*dx-v*dy),round(y+u*dy+v*dx)
        q=[pt(0,-W),pt(length,-W),pt(length,W),pt(0,W)]
        for i in range(4):
            A,B=q[i],q[(i+1)%4]
            mat={'kitchen':'so_kitchen','store':'so_shops','arched':'so_utility','flat':'so_utility'}[style]
            if i%2:mat='so_stack' if style=='kitchen' else 'so_pier'
            s.facet(((*A,h),(*B,h),(*B,0),(*A,0)),mat)
        shaped(s,q,0,h)
        for l,b,r,t in _inside_strips(q):
            s.site(title,*uv(l,b),*uv(r,t),h)
        if style=='flat':
            s.facet([(*p,h) for p in q[::-1]],'so_pier')
            return
        if style=='arched':
            profile=[(W*(i/4),h+round(84*(1-(i/4)**2)**.5)) for i in range(-4,5)]
        else:profile=[(-W,h),(0,h+89 if style=='store' else h+113),(W,h)]
        for (v,z),(V,Z) in zip(profile,profile[1:]):
            A,B,C,D=(*pt(0,v),z),(*pt(0,V),Z),(*pt(length,V),Z),(*pt(length,v),z)
            s.facet((A,B,C),'so_blue_roof')
            s.facet((A,C,D),'so_blue_roof')
            for i,u in enumerate((0,length)):
                p=[(*pt(u,v),z),(*pt(u,V),Z),(*pt(u,0),h)]
                s.facet(p if not i else p[::-1],'so_stack' if style=='kitchen' else 'so_pier')
        if style=='store':
            # Distinct shutter bays under a narrow apron, with faded colour
            # blocks instead of made-up tenant names.
            for side in (-1,1):
                def p(u,v,z):return *pt(u,(W+v)*side),z
                for z,H,m in ((107,122,'iron'),(122,135,'so_fascia')):
                    q=(p(0,3,H),p(length,3,H),p(length,3,z),p(0,3,z))
                    s.facet(q[::-1] if side>0 else q,m)
                s.tier=1
                for z,mat in ((136,'silver'),(132,'ceiling')):
                    q=(p(0,0,z),p(length,0,z),p(length,54,z),p(0,54,z))
                    s.facet(q[::-1] if (side>0)==(z>133) else q,mat)
                for u in range(120,round(length)-67,413):
                    s.pools.append((*p(u,28,108),(65,74,81),192))
                s.tier=0
    rows=[
          (633,-234,612,-195,17,292,'kitchen'),
          (603,-196,618,-188,6,391,'kitchen'),
          (644,-213,632,-190,8,139,'arched'),
          (648,-215,651,-214,5,130,'flat'),
          (653,-225,675,-212,4,134,'flat'),
          (655,-229,677,-217,3,118,'flat'),
          (699,-189,684,-162,12,202,'arched'),
          (699,-164,757,-133,11,295,'store'),
          (715,-183,762,-157,13,154,'store'),
          (776,-151,762,-125,6,155,'flat'),
          (700,-196,706,-193,4,134,'flat'),
          (782,-155,786,-153,5,129,'flat')]
    for j,row in enumerate(rows):
        title='中心厨房' if j<6 else '教苑服务中心'
        shed(title,*row)
    s.look('教苑服务中心 · 蓝顶沿街商铺',745,-152,-167)
    s.look('中心厨房 · 红砖厂房和拱棚',630,-184,-129)

def _heating(s):
    title='暖气中心'
    for rect,h in [((16,128,33,166),633),((33,122,54,131),552),
                   ((54,118,74,164),757),((34,102,52,120),438)]:
        a,b,c,d=rect
        L,B,R,T=ext(*rect)
        if a==34:
            # The GIS logistics marker is on or immediately outside this
            # grey pitched building. Leave its unit allocation unlabelled.
            wing(s,'后勤基地灰顶楼',rect,0,h,'so_semi',roof='so_rib')
            f=Front(s,R,(B+T)//2,1)
            f.box(-98,-18,2,98,0,111,'so_foyer',decor=True)
            f.box(-133,-112,111,133,0,127,'so_pier',decor=True)
            f.light(0,-67,111)
        else:s.block(title,*rect,h,'so_plant',roof='so_rib')
        for z in range(139,h-19,146):
            visual(s,L-6,B-6,z,R+6,T+6,z+11,'silver')
        if a in (16,34):
            l,r=(L+R)/2-44,(L+R)/2+44
            # Raised ridge ventilator.
            for X,U in ((L,l),(l,r),(r,R)):
                z=h+112 if X!=L else h
                Z=h+112 if U!=R else h
                s.facet(((X,B,z),(X,T,z),(U,T,Z),(U,B,Z)),'so_rib')
            for Y in (B,T):
                p=((L,Y,h),(l,Y,h+112),(r,Y,h+112),(R,Y,h))
                s.facet(p if Y==B else p[::-1],'so_pier' if a==34 else 'so_stack')
        elif a==54:
            for v in (B+78,T-78):
                s.box(L-3,v-78,0,R+38,v+78,h+104,'so_stack',sides={5:'so_pier'})
            for v in range(B+330,T-213,376):
                s.box(L-199,v,0,L,v+102,232,'so_utility',sides={5:'so_blue_roof'})
            s.box(L+52,B+86,h,R-226,T-101,h+118,'so_stack',sides={5:'so_rib'})
        if a==33:
            for u in (L+79,R-78):
                visual(s,u-77,B-23,0,u+77,T+6,h+72,'so_stack',sides={5:'stone'})
    X,Y=xy(39,140)
    s.site(title,37,138,41,142,1679)
    s.box(X-57,Y-57,0,X+57,Y+57,173,'so_stack')
    def p(i,r,z):
        return round(X+r*cos(tau*i/12),4),round(Y+r*sin(tau*i/12),4),z
    bands=((0,75,'so_stack'),(208,72,'plaster'),(1180,44,'red'),(1281,42,'plaster'),
           (1382,42,'red'),(1482,41,'plaster'),(1581,40,'red'),(1679,40,'iron'))
    for i in range(12):
        for (z,r,m),(Z,R,_) in zip(bands,bands[1:]):
            s.facet((p(i,R,Z),p(i+1,R,Z),p(i+1,r,z),p(i,r,z)),m)
        s.facet((p(i,33,1679),p(i+1,33,1679),p(i+1,40,1679),p(i,40,1679)),'iron')
    s.look('暖气中心 · 红色厂房',83,175,-134)
