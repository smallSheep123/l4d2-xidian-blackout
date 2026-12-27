"""Audit the two distinct room types in the built campaign sectors.

Requires the trusted local *.pkl scenes and the corresponding BSP + NAV.
Host cover is measured from the campus slabs, never from the little room's
own ceiling. Sightlines and clear footsteps use the final compiled map.
"""
import argparse
import pickle
import sys
from pathlib import Path
from math import dist, ceil

import numpy as np
from shapely import LineString, MultiPoint, Point, Polygon, box, union_all

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from xdu import chapters
from xdu import transition_check as tc
from source import collision_brush
from check_signs import World

# Fixed registration marks in the full campus frame. No route-planning import.
HOSTS=(
    ('sport',45520,19584), ('swim',43800,11636),
    ('south_1434612417',28488,6920), ('south_1434612396',13600,8360),
    ('lv_11',7416,18320), ('lv_21',6816,34756), ('b',16463,29035),
    ('e',21984,29088), ('g',37234,31750), ('xy2',40901,38400),
    ('lv_1',41012,47888), ('eng_train',29736,38879),
    ('lv_20',20905,40789), ('lv_9',7536,38624)
)


def require(flag,*why):
    if not flag:raise AssertionError(why)


def occupied(s,r,checkpoint):
    name=r['host']
    clear=r['inside' if checkpoint else 'rect']
    l,b,R,T=clear
    floor=r['z'] if checkpoint else r['entry'][2]
    height=r.get('clearance',162) if checkpoint else floor+139
    # Rescue openings have a 4-unit jamb on the inside. The existing
    # room assembly is exempt, the outer building is never exempt.
    own=r['name'] if checkpoint else 'resupply'
    footprint=box(l,b,R,T)
    probe=footprint.buffer(-.4)
    overhead=[]
    for o in s.boxes:
        x,y,z,X,Y,H=o.b
        if x>=R or y>=T or X<=l or Y<=b or H<=floor+.1:continue
        if o.owner or o.group==own or getattr(o,'base',False):continue
        poly=Polygon(o.quad) if hasattr(o,'quad') else box(x,y,X,Y)
        if z>=height:
            if o.group==name and H-z>=5:overhead.append(poly)
        elif probe.intersects(poly):
            raise AssertionError(('building intrudes',s.chapter,own,name,o.group,o.b))
    for group,tier,q,m in s.surfaces:
        if group==own or max(p[2] for p in q)<=floor+.3 or min(p[2] for p in q)>=height:continue
        x,y,_=zip(*q)
        if max(x)<=l or min(x)>=R or max(y)<=b or min(y)>=T:continue
        require(not probe.intersects(MultiPoint(q).convex_hull),
                'pane intrudes',s.chapter,own,group,m,q)
    for p in s.props:
        x,y,z=p['origin']
        if p.get('_group')!=own and floor-.1<=z<height:
            require(not probe.contains(Point(x,y)),'foreign prop',s.chapter,name,p)
    area=footprint.intersection(union_all(overhead)).area
    require(area>=footprint.area-.01,'exposed roof',s.chapter,own,name,area/footprint.area)
    if checkpoint:
        ox,oy=s.campus_origin
        x,y=r['center']
        require((name,x+ox,y+oy)==HOSTS[r['index']-1],
                'registration',s.chapter,r['index'],name,x+ox,y+oy)


def rays(world,eye,start,direction):
    x,y,z=start
    a,b=direction
    # Sample left, centre and right of the real door panel at four heights.
    target=np.array([(x+4*a-v*b,y+4*b+v*a,z+h)
                     for v in (-21,0,21) for h in (21,44,70,95)])
    return world.visible(np.asarray(eye)+(0,0,62),target,-1)


def checkpoint(s,r,world,walking,nav):
    occupied(s,r,True)
    entering=s.chapter==r['index']
    x,y,yaw=r['ports'][int(not entering)]
    z=r['z']
    a,b=tc.DIRS[((yaw//90)+2*int(entering))%4]
    route=LineString(s.course[::-1] if entering else s.course)
    station=route.project(Point(x,y))
    for d in (28,58,92):
        u,v=x+d*a,y+d*b
        require(walking.foot(u,v,z)[0] is not None and tc.on_nav(nav,u,v,z+5),
                'approach',s.chapter,r['index'],d)
    for d in (65,115,180,250):
        eye=route.interpolate(station+d).coords[0]
        frac=rays(world,eye,(x,y,z),(a,b))
        require(frac>=.99,'door obscured',s.chapter,r['index'],d,frac)
    X,Y,_=r['ports'][int(entering)]
    require(any(not o.owner and collision_brush(o) and tc.inside(o.b,X,Y,z+62)
                and 'xdu/sh_roller' in o.mats for o in s.boxes),
            'far leaf not sealed',s.chapter,r['index'])


def closet(s,r,world,walking,nav):
    occupied(s,r,False)
    x,y,z=r['entry']
    a,b=tc.DIRS[r['yaw']//90]
    start=x+67*a,y+67*b,z
    # Recessed bays register their approach from 88 HU outside the door.
    # Match that station to the finished route. Projecting the nearer
    # threshold instead can select the far side of a porch column at a
    # bend. Still check the entire walk from the same 67 HU threshold.
    reference=r.get('approach',start)
    # Find the real approach on this storey. A nearer XY point may be
    # on the pump room stair below or the stadium grandstand above.
    pts=[]
    for p,q in zip(s.course,s.course[1:]):
        if max(abs(p[2]-z),abs(q[2]-z))>20:continue
        line=LineString([p,q])
        if line.distance(Point(*start[:2]))>900:continue
        v=line.interpolate(line.project(Point(*reference[:2]))).coords[0]
        pts.append((dist(v,reference),v))
    _,eye=min(pts)
    length=dist(eye,start)
    require(length<=800,'distant rescue door',s.chapter,length)
    frac=rays(world,eye,(x,y,z),(a,b))
    require(frac>.7,'hidden rescue door',s.chapter,r['host'],eye,r['entry'],frac)
    prev=None
    for p in np.linspace(start,eye,ceil(length/5)+2):
        prev,why,_=walking.foot(*p,previous=prev)
        require(prev is not None,'blocked branch',s.chapter,r['host'],why,p)
        require(tc.on_nav(nav,*p[:2],p[2]+8),'branch off mesh',s.chapter,r['host'],p)
    live=tc.on_nav(nav,*eye[:2],eye[2]+8)
    reach=tc.walk(nav,live,set(nav))
    require(len(r['points'])==3,'three rescue points',s.chapter)
    for v in r['points']:
        seeds={k for k in tc.on_nav(nav,*v) if nav[k][1]&tc.CLOSET}
        require(seeds & reach and live & tc.walk(nav,seeds,set(nav)),
                'rescue point unreachable',s.chapter,v)
    return round(length),round(frac*100)


def matching(before,after):
    # A player can leave the previous chapter in an arbitrary corner,
    # crouched by the shelf or standing on a low platform. Compare full
    # standing hulls on a 4 HU grid after translating the room landmark.
    s0,w0=before
    s1,w1=after
    a,b=s0.outgoing,s1.incoming
    k=s0.chapter
    require((a['landmark'],a['inside'][2]-a['inside'][0],a['inside'][3]-a['inside'][1],a['z'])==
            (b['landmark'],b['inside'][2]-b['inside'][0],b['inside'][3]-b['inside'][1],b['z']),
            'transition volume mismatch',k)
    def furnishings(s,r):
        cx,cy=r['center']
        return sorted((p['model'],p['yaw'],round(p['origin'][0]-cx,2),
                       round(p['origin'][1]-cy,2),p['origin'][2])
                      for p in s.props if p.get('_group')==r['name'] and p['kind']!='checkpoint')
    require(furnishings(s0,a)==furnishings(s1,b),'prop moved at transition',k)
    require(a['furnishing'][0]==b['furnishing'][0] and a['guns']==b['guns'],'use changed',k)
    for s,r in ((s0,a),(s1,b)):
        deck=f'xdu/shift_deck{k:02}'
        require(sum(o.mats[5]==deck and o.group==r['name'] and o.mode=='fit' for o in s.boxes)==1,
                'floor projection',k)
    dx,dy=[j-i for i,j in zip(a['center'],b['center'])]
    l,d,r,t=a['inside']
    count=0
    for x in range(l+16,r-15,4):
        for y in range(d+16,t-15,4):
            z=w0.foot(x,y,a['z'])[0]
            if z is None:continue
            h=w1.foot(x+dx,y+dy,z)[0]
            require(h is not None and abs(h-z)<=1,'unsafe standing spot after change',k,x,y,z,h)
            count+=1
    require(count>0,'empty valid area',k)
    return count


def west_walk(s,walking,nav):
    # The opening begins offset from the hinge. Three parallel hulls must
    # fit from the lobby right up to the field-side walking surface.
    x,y=s.incoming['center']
    for line in (-81,-49,-17):
        prev=6
        for d in range(300,997,4):
            a,b=x-d,y+line
            z,why,_=walking.foot(a,b,prev,prev)
            require(z is not None and tc.on_nav(nav,a,b,z+6),
                    'west passage',line,d,why)
            prev=z
    end=LineString(s.course).interpolate(938)
    require(end.x<x-860 and y-128<end.y<y+48,'old yard backtrack',end)
    print('West passage to the track, three straight hull walks on NAV')


def check(folder,n):
    path=folder/f'xd_signal{n}.bsp'
    s=pickle.loads(path.with_suffix('.pkl').read_bytes())
    world=World(path.read_bytes(),ROOT/'build/artwork')
    walking=tc._Walking(s,tc.BSP(path),[])
    nav=tc.navigation(path.with_suffix('.nav'),path.stat().st_size)
    require(set(s.rooms)=={k for k in (chapters.chapter(n).previous,n) if k in chapters.IDS[:-1]},'checkpoint count',n)
    for r in s.rooms.values():checkpoint(s,r,world,walking,nav)
    if n==15:west_walk(s,walking,nav)
    require(len(s.rescues)==(2 if n in (3,9) else int(n!=15)),'rescue count',n)
    result=[(r['host'],*closet(s,r,world,walking,nav)) for r in s.rescues]
    print(f'{n:02d} rooms {[r["host"] for r in s.rooms.values()]} '
          f'rescue (building, branch HU, visible %) {result}',flush=True)
    return s,walking


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path,nargs='?',default=ROOT/'build/trial94')
    args=p.parse_args()
    failed=[]
    prev=None
    count=0
    for n in chapters.IDS:
        try:
            current=check(args.folder,n)
            if prev is not None:count+=matching(prev,current)
            prev=current
        except (AssertionError,ValueError) as error:
            print('FAIL',n,error,flush=True)
            prev=None
            failed.append(n)
    require(not failed,'host and approach checks',failed)
    transitions=len(chapters.IDS)-1
    print(count,'standing positions and all fixed props preserved across',transitions,'transitions')
    print(2*transitions,'checkpoint sides, all native rescue rooms and their three starts checked')


if __name__=='__main__':main()
