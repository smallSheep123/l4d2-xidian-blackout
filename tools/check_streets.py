"""Guard the southern streets and solar mast against regressions after sector cuts."""
import argparse
from math import cos, sin, radians, hypot
from pathlib import Path
import pickle
import sys

import shapely as geo

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from xdu import chapters
from xdu import sideyards, transition_check as tc, micro


def yards(s,bsp):
    surfaces=[geo.MultiPoint([p[:2] for p in q]).convex_hull
              for g,t,q,m in s.surfaces if g=='sideyards' and min(p[2] for p in q)<153]
    spatial=geo.STRtree(surfaces)
    # Low yard furniture must stay clear of the cooperative path, roadblocks,
    # existing props and tree trunks. Sills and door jambs touch their own wall.
    path=geo.LineString([p[:2] for p in s.course])
    # Check head clearance at ground level. Lamps hanging above the path
    # are included in the prop tests but leave an unobstructed walking hull.
    low=geo.STRtree([geo.MultiPoint([p[:2] for p in q]).convex_hull
                     for g,t,q,m in s.surfaces if g=='sideyards' and min(p[2] for p in q)<93])
    d=min(low.query_nearest(path,return_distance=True)[1])
    assert d>23,(s.chapter,d)
    for b in s.boxes:
        l,v,z,r,t,h=b.b
        if b.group in ('garden_edge','site','sideyards') or b.group.startswith('south_'):continue
        if h<=12 or z>=153:continue
        polygon=geo.Polygon(b.quad) if hasattr(b,'quad') else geo.box(l,v,r,t)
        assert not len(spatial.query(polygon,predicate='intersects')),(s.chapter,b.group,b.b)
    for p in s.props:
        x,y,z=p['origin']
        if z>153:continue
        radius=42 if p['kind'] in ('tree','cherry') else (3 if p['kind'] in
            ('papers','rubble','understory','glass') else 16)
        assert not len(spatial.query(geo.Point(x,y),predicate='dwithin',distance=radius)),p
    expected=sideyards.PERIMETER[s.chapter]
    verified=set()
    hits=0
    for g,t,q,m in s.surfaces:
        if g!='garden_edge' or m!='scare_rd_wire':continue
        x,y,_=q[0]
        pin=round(x+s.campus_origin[0]),round(y+s.campus_origin[1])
        if pin not in expected:continue
        length,c,width,k,_=expected[pin]
        u,v=q[2][0]-x,q[2][1]-y
        size=hypot(u,v)
        assert abs(c-width/2-size)<.05,(pin,size)
        for i in range(11):
            a=(c+width*(i/10-.5))/size
            assert bsp.hits(x+a*u,y+a*v,4),(s.chapter,pin,i)
            hits+=1
        verified.add(pin)
    assert set(expected)==verified
    print(s.chapter,'yards',len(verified),'fence contacts',hits,'route clearance',round(d,2),
          'HU, housing entries',len(getattr(s,'side_entries',())))


def tower(s,bsp):
    assert s.open_towers==3
    origin=s.campus_origin
    entries=[o for o in s.boxes if o.group=='solar' and 'xdu/ws_hangar' in o.mats]
    assert len(entries)==2
    for o in entries:
        x,y,z,r,t,h=o.b
        assert bsp.hits((x+r)/2,(y+t)/2,12)
    assert not any(m=='scare_tower' for g,t,q,m in s.surfaces)
    assert not any('xdu/scare_tower' in o.mats for o in s.boxes)
    for x,y in ((10823,20736),(10212,21088),(10212,20384)):
        x-=origin[0]
        y-=origin[1]
        assert bsp.hits(x,y,60)
        for h in (256,710,1370,1810,2230):
            assert not bsp.hits(x,y,h),(x,y,h)
            for a in (-63,63):
                for b in (-63,63):assert bsp.hits(x+a,y+b,h),(x,y,a,b,h)
    print(s.chapter,'solar supports 3, solid workshop shutters 2, clear centres 15, upright contacts 60')


def check(maps):
    # The road beside the former Xinyuan safe room is outside every
    # playable cut. Check the lamp on the new link to the clinic instead.
    former=(35199,37954)
    link=(42191,39829)
    expected=(micro.RESTORED_LAMPS-{former})|{link}
    checked=set()
    for k in chapters.IDS:
        p=maps/f'xd_signal{k}.bsp'
        s=pickle.loads(p.with_suffix('.pkl').read_bytes())
        if k in (3,4):yards(s,tc.BSP(p))
        if k in (5,6):tower(s,tc.BSP(p))
        ox,oy=s.campus_origin
        assert not s.bands[1].covers(geo.Point(former[0]-ox,former[1]-oy)),(k,former)
        for o in s.props:
            if 'lamppost03a_' not in o['model']:continue
            x,y,z=o['origin']
            pin=(x+s.campus_origin[0],y+s.campus_origin[1])
            # This base and its high lamp both move off the kerb in chapter 4.
            if k==4 and pin==(29521,1257):pin=(29471,1266)
            if pin not in expected:continue
            assert o['model'].endswith('_on.mdl')
            if not s.bands[1].contains(geo.Point(x,y)):continue
            a=radians(o['yaw'])
            if pin==link:
                path=geo.LineString([q[:2] for q in s.course])
                assert k==11 and path.distance(geo.Point(x-99*sin(a),y+99*cos(a)))<180,pin
            assert any(hypot(x-99*sin(a)-u,y+99*cos(a)-v)<2 and z0<143 and r>500
                       for u,v,z0,c,r in s.pools),pin
            checked.add(pin)
    assert checked==expected,expected-checked
    print('Working roadside lamps',len(checked))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('maps',type=Path,nargs='?',default=ROOT/'build/trial94')
    check(ap.parse_args().maps)

