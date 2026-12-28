r"""Offline check of chalk directions using compiled BSP texture axes and NAV.

From the project root:
    .venv\Scripts\python.exe -B tools/check_bearings.py build/trial94
    ... --only 9 14
    ... --compare              # also check the nominal landing headings
    ... --all                  # print detailed traces for any unexpected arrows

Read BSP and NAV directly, without the scene cache. Check every remaining
straight mark through the actual landing at
1 HU spacing. Also keep portal and checkpoint traversals as independent unpainted probes at
2 HU spacing. Both use a 32 x 72 HU hull and the 3.4 degree brush bias.
These tests do not simulate doors, moving models, other players or the Director.
"""
import argparse
import math
from pathlib import Path
import struct
import sys

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from xdu import chapters
from xdu.sector import SITE_ORIGINS, FRAMES
from xdu import transition_check as tc

# Landing, chapter, centre XYZ, shaft angle, required run, minimum height
# change in the intended direction. Other approaches have independent probes.
PRINTED=[
    ('pump-exit', 2, 3115, -4682, -175, -165.5, 470, 60),
    ('F-exit', 9, 4050, 1360, 5.29, 36, 900, 0),
    ('court-door', 11, -4729, -2256, 6, 88.3, 600, 0),
]

# The plaza descent stays open. check_optional.py verifies the physical
# barriers on the closed upper-floor flights, including the library.
SIDE_FLIGHTS=[
    ('plaza-dn', 8, 3493.25, 532.86, 2.18, -8.55, 540, -50),
]

# The extra straight arrows have gone. Keep their verified lines through
# checkpoint doors, vehicle lanes and around oblique obstacles as probes.
# These are fixed world-space tests, NOT claims about printed material.
PASSAGES=[
    # Camera to 50 HU inside each revised threshold. Centre the 3.4°
    # error cone on the actual reveal, including the short porches.
    ('end02',2,1934,-5068,0,88.3,230),
    ('end04',4,-10722,7404,6,268.3,350),
    ('end06',6,-1092,8100,5,88.3,230),
    ('end09',9,7160,980,5,-1.7,230),
    ('end12',12,-5388,-2420,0,268.3,230),
    ('end14',14,-5856,-3744,0,268.3,170),
    # Walk the two new through routes, away from the closed upper floors.
    ('A-hall',8,-10818,6918,6,-1.7,300),
    ('B-hall',8,-6368,5510,6,-1.7,450),
    ('B-south',8,-5826,5262,6,-91.7,270),
    ('court-in',11,-7322,-5314,6,88.3,280),
    ('court-out',11,-5026,-2258,6,-1.7,260),
    ('to-clinic',11,-3746,-1410,0,-1.7,560),
    ('museum',2,1700,-59,5.04,-103,660),
    ('track-N',6,-3300,-1920,5,75,590),
    ('lib-west',8,-2194,2270,6,-1.7,620),
    ('SE-in',14,4658,-1236,7,-90,275),
    ('SE-call',14,4658,-1522,6,0,190),
    ('707-exit',14,3926,-2018,934,90,250),
    ('NE-in',14,4304,-1122,0,90,206),
    ('SW-out',14,2580,-1410,6,180,206),
    ('lift-NW',14,2916,-1068,6,91.3,360),
    ('solar',6,2773.611,-5330.319,9,-28,465),
    ('pond',6,-2893.468,5071.893,0,150,460),
    ('D-1F',9,-6860,366,5,-1.7,390),
    ('to-clock',9,-6998.943,1568.819,1.68,37,650),
    ('market',13,3277.246,-1957.326,12,114,440),
    ('SW-1F',14,2865.193,-1995.346,6,13,660),
    ('dining',14,2126.853,1235.569,1.68,85,710),
    ('arena',15,-1422.159,1647.316,6,144,520),
    ('north-gap',15,833,-1006,2.01,155,535),
    ('clinic-exit',11,47,5816,6,86,450),
    ('lamp',2,-2188,-6532,.01,0,485),
    ('verge',3,-1984,5407,1.05,93,485),
    ('post',4,-1034,4734,5,-148,540),
    ('alley',4,-7346,3918,6,178,540),
    ('kerb',5,4526,3534,5,189,560),
    ('column',9,-2395.957,1601.108,.76,-119,550),
    ('clock-E',9,-3871,2227,204.04,87,1000),
]


def road_faces(path,material=b'xdu/scare_trail_road'):
    """Take the printed horizontal scale and direction from Source texinfo."""
    with path.open('rb') as f:
        hdr=f.read(1036)
        def lump(index):
            pos,size=struct.unpack_from('<II',hdr,12+16*index)
            f.seek(pos)
            return f.read(size)
        raw=lump(43)
        names=[raw[i:raw.index(b'\0',i)] for i, in struct.iter_unpack('<i',lump(44))]
        road={j for j,(id_,) in enumerate(struct.iter_unpack('<12xi16x',lump(2)))
              if names[id_]==material}
        info={i:row for i,row in enumerate(struct.iter_unpack('<16fii',lump(6))) if row[-1] in road}
        vertices=lump(3);edges=lump(12);order=lump(13);out=[]
        for begin,count,tid in struct.iter_unpack('<4xihh44x',lump(7)):
            if tid not in info:continue
            poly=[]
            for j in range(begin,begin+count):
                link,=struct.unpack_from('<i',order,4*j)
                v,=struct.unpack_from('<H',edges,4*abs(link)+2*int(link<0))
                poly.append(struct.unpack_from('<3f',vertices,12*v))
            if count!=4 or max(t[2] for t in poly)-min(t[2] for t in poly)>.2:
                raise ValueError(('Unexpected mark',material,poly))
            x,y,z=(sum(col)/4 for col in zip(*poly))
            a,b=info[tid][:2]
            yaw=math.degrees(math.atan2(b,a))
            out.append((x,y,z-.56,yaw))
        return out

def survey(bsp,nav,mark,stairs=False):
    """Read nearby static brushes and interpolate NAV at ramp / step joins."""
    X,Y,Z,angle=mark
    reach=1010 if stairs else 920
    def local(b):
        return (b[0]<X+reach+30 and b[3]>X-reach-30 and
                b[1]<Y+reach+30 and b[4]>Y-reach-30)
    world=[item for item in bsp.hulls[0] if local(item[0])
           and item[0][2]<Z+110 and item[0][5]>(-5 if stairs else Z-12)]
    floors=[b for b,_,_ in nav.values() if local(b)
            and (-5 if stairs else Z-22)<b[2]<Z+22]
    if stairs:
        # Complete the descent on the eastern flight. A ray leaving that
        # band can be clear in the air and still fail as a walking line.
        floors=[b for b in floors if b[3]>X-42 and b[0]<X+78]
    def trace(yaw):
        u=math.cos(math.radians(yaw));v=math.sin(math.radians(yaw))
        gap=None;h=Z
        for d in range(0,reach+1,2):
            x=X+u*d;y=Y+v*d
            if stairs or d%12==0:
                height=None
                for l,b,z,r,t,H,ne,sw in floors:
                    if l-2<=x<=r+2 and b-2<=y<=t+2:
                        ax=max(0,min(1,(x-l)/(r-l)))
                        ay=max(0,min(1,(y-b)/(t-b)))
                        value=(1-ax)*(z*(1-ay)+sw*ay)+ax*(ne*(1-ay)+H*ay)-.03125
                        if abs(h-value)<19 and (height is None or abs(h-value)<abs(h-height)):
                            height=value
                if height is not None:h=height
                elif gap is None:gap=d
            if bsp.hits(x,y,h,world):
                return d,gap,(x,y,h)
        return reach,gap,(x,y,h)
    return [trace(angle),trace(angle+3.4)]

def report(code,bsp,nav,mark,need,tag):
    if code=='lib-west':
        # The new eastbound lane passes the sealed staircase at grade.
        return landing(code,tc._Walking(None,bsp,[]),mark,need,0,tag)
    stairs=code=='clock-E'
    q=survey(bsp,nav,mark,stairs)
    ok=all(d>=need for d,_,_ in q)
    extra=''
    if code.startswith('end'):
        # The proof is crossing the entrance, not travelling the same
        # distance along a street beside it. The retail hinge is 26.56
        # HU off centre in a nominal 70 HU opening (xdu.shelter).
        x,y,z,yaw=bsp.frames['models/props_doors/checkpoint_doorframe_02.mdl']
        a=math.radians(yaw)
        nx,ny=math.cos(a),math.sin(a)
        gap=(x-mark[0])*nx+(y-mark[1])*ny
        side=(mark[0]-x)*(-ny)+(mark[1]-y)*nx-26.56
        offsets=[]
        for e in (0,3.4):
            turn=math.radians(mark[3]+e-yaw)
            offsets.append(side+gap*math.tan(turn) if math.cos(turn)>0 else math.inf)
        ok=ok and gap>0 and max(map(abs,offsets))<=19
        extra='  door err=%+.1f/%+.1f'%tuple(offsets)
    if stairs:
        # Even at 1,010 HU, a steep off-axis ray can be short of the apron.
        xs=[987/math.tan(math.radians(mark[3]+e))
            for e in (0,3.4)]
        ok=ok and all(-41<=x<=77 for x in xs) and all(
            gap is None and p[2]<10 and p[1]>=mark[1]+973 for _,gap,p in q)
        extra='  foot x=%d/%d z=%d/%d'%(*[round(x+mark[0]) for x in xs],*(round(p[2])for _,_,p in q))
    clear='/'.join(str(r[0]) for r in q)
    gap='/'.join(str(r[1]) if r[1]!=None else '-' for r in q)
    state=('OK' if ok else 'CHECK') if need else 'other'
    print(f'{tag:5s} {code:10s} {state:5s} ({mark[0]:7.1f},{mark[1]:7.1f},{mark[2]:5.1f}) '
          f'{mark[3]:7.2f}deg  clear={clear:>9s}  nav_gap={gap:>8s}{extra}')
    return ok

def landing(code, world, mark, need, rise, tag):
    # A NAV area can span one whole flight, starting far above or below a
    # landing. Trace the actual BSP treads rather than a flat NAV slice.
    x,y,z,yaw=mark
    results=[]
    for bias in (0.,3.4):
        a=math.radians(yaw+bias)
        u,v=math.cos(a),math.sin(a)
        prev=None
        for d in range(need+1):
            foot,_,_=world.foot(x+d*u,y+d*v,z if prev is None else prev,prev)
            if foot is None:
                d-=1
                break
            prev=foot
        results.append((d,prev-z if prev is not None else 0))
    good=all(d>=need and (abs(h)<=16 if rise==0 else
                          h>=rise if rise>0 else h<=rise) for d,h in results)
    traces='/'.join(f'{d}HU {h:+.0f}z' for d,h in results)
    print(f'{tag:5s} {code:10s} {"OK" if good else "CHECK":5s} '
          f'({x:7.1f},{y:7.1f},{z:5.1f}) {yaw:7.2f}deg  {traces}')
    return good


def station(chapter, probes):
    # Fixture locations are in the original survey frames. Read all of
    # their geometry and navigation from the joined BSP and NAV pair.
    ch=chapters.chapter(chapter)
    ox,oy=FRAMES.get(chapter,SITE_ORIGINS[chapter])[:2]
    for code,n,x,y,*more in probes:
        if n in ch.sectors:
            a,b=SITE_ORIGINS[n]
            yield code,x+a-ox,y+b-oy,*more


def main():
    assert [row[1] for row in PASSAGES if row[0].startswith('end')]==[ch.outlet for ch in chapters.CHAPTERS[:-1]]
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path,nargs='?',default=ROOT/'build/trial94')
    p.add_argument('--only',type=int,nargs='+',choices=chapters.IDS)
    p.add_argument('--compare',action='store_true')
    p.add_argument('--all',action='store_true')
    opts=p.parse_args()
    nmarks=cases=passed=missing=extra=lines=walked=0
    for chapter in opts.only or chapters.IDS:
        path=opts.folder/f'xd_signal{chapter}.bsp'
        bsp=tc.BSP(path)
        nav=tc.navigation(path.with_suffix('.nav'),path.stat().st_size)
        marks=road_faces(path)
        nmarks+=len(marks)
        world=tc._Walking(None,bsp,[]) if marks or any(station(chapter, SIDE_FLIGHTS)) else None
        for code,x,y,z,yaw,need,rise in station(chapter, SIDE_FLIGHTS):
            lines+=1
            walked+=int(landing(code,world,(x,y,z,yaw),need,rise,'side'))
        for code,x,y,z,yaw,need,rise in station(chapter, PRINTED):
            cases+=1
            pool=marks
            near=[o for o in pool if math.dist(o[:3],(x,y,z))<24 and abs(o[2]-z)<4]
            if len(near)!=1:
                print(f'BSP   {code:10s} MISSING near ({x},{y},{z}), matches={len(near)}')
                missing+=1
                continue
            mark=near[0]
            pool.remove(mark)
            diff=abs((mark[3]-yaw+180)%360-180)
            if diff>2:
                print(f'BSP   {code:10s} altered yaw ({diff:.2f} degrees)')
            passed+=int(landing(code,world,mark,need,rise,'BSP') and diff<=2)
            if opts.compare:landing(code,world,(x,y,z,yaw),need,rise,'plan')
        for i,mark in enumerate(marks):
            extra+=1
            print(f'BSP   {chapter:02d} unexpected straight mark {mark}')
            if opts.all:report(f'{chapter:02d}alt{i}',bsp,nav,mark,0,'BSP')
        for code,x,y,z,yaw,need in station(chapter, PASSAGES):
            lines+=1
            walked+=int(report(code,bsp,nav,(x,y,z,yaw),need,'walk'))
    print(f'Landing marks {passed}/{cases}, missing {missing}, extra {extra}, '
          f'total read {nmarks}. Independent passage probes {walked}/{lines}.')
    print('walk: clear = HU before static hit. nav_gap = first off-NAV sample.')
    return int(passed!=cases or extra or walked!=lines)

if __name__=='__main__':raise SystemExit(main())
