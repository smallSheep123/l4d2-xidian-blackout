"""Read-only fixture checks against trusted local, post-cut trial scenes.

Run from the project root with the project interpreter and -B. Only --nav
recalculates navigation, in memory. A snapshot that already contains the
patch can verify its final geometry, but cannot supply an earlier baseline.
"""
import argparse
from collections import Counter, defaultdict
import math
from pathlib import Path
import pickle
import re
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from xdu import chapters
from source import HIDE, collision_brush
from xdu import fixture_seams, wallcraft, wall_reveals


# Material names on hand-built furnishings. Exclude structural facade tiles
# (refectory_*) and props, even those with approximate invisible envelopes.
MATERIAL=re.compile(
    'xdu/(books|rack|locker|blackboard|radiator|deskoak|deskwhite|seat|mintseat|'
    'scare_(?:bank|panel|cush)|bedrail|duvet|backkitchen|trays|counter|lab__|'
    'notice|podium|exh|mealglass|deadmonitor|lounge|vending|tube|keybank|shelf|'
    'blind|drp|cupboard|hospital|med_|nr_fold|motto|clock|hallpapers|paper|sheet|'
    'hatch|keypad|ward|bed_|cafe|lab_|audi|tv|fridge|book|exhibit|cabinet)')


def material(o):
    return '/'.join(sorted(set(m.split('/')[-1] for m in o.mats if m!=HIDE)))


def cells(o,pad=0):
    l,b,z,r,t,h=o.b
    for i in range(math.floor((l-pad)/256),math.floor((r+pad)/256)+1):
        for j in range(math.floor((b-pad)/256),math.floor((t+pad)/256)+1):
            yield i,j


def survey(s,verbose=False):
    """Candidates only. A board within its casing is often intentional."""
    rows=[o for o in s.boxes if fixture_seams._allowed(o) and any(m!=HIDE for m in o.mats)]
    fixtures={i for i,o in enumerate(rows) if any(MATERIAL.match(m) for m in o.mats)}
    bins=defaultdict(list)
    for i,o in enumerate(rows):
        l,b,z,r,t,h=o.b
        if h<0 or max(r-l,t-b)>7400:continue
        for key in cells(o):bins[key].append(i)
    stats=Counter(fixtures=len(fixtures))
    for i in sorted(fixtures):
        o=rows[i]
        mount=any(m.startswith(('xdu/hallpapers','xdu/clock','xdu/motto','xdu/notice',
                                'xdu/blackboard')) for m in o.mats)
        gap=5
        for j in sorted({j for key in cells(o,4 if mount else 0) for j in bins[key]}):
            if i==j:continue
            q=rows[j]
            span=[min(o.b[a+3],q.b[a+3])-max(o.b[a],q.b[a]) for a in range(3)]
            if mount and sum(x>0 for x in span)>=2:gap=min(gap,-min(span))
            if min(span)<0 or (j<i and j in fixtures):continue
            if min(span)>=4 and math.prod(span)>1200:
                stats['deep']+=1
                if verbose:print('  depth',material(o),o.b,material(q),q.b,span)
            for side,(m,n) in enumerate(zip(o.mats,q.mats)):
                a=side//2
                p=a+3*(side%2)
                if o.b[p]!=q.b[p] or m==n or HIDE in (m,n):continue
                if span[(a+1)%3]*span[(a+2)%3]>=450:
                    stats['planes']+=1
                    if verbose:print('  same plane',m,o.b,n,q.b)
        if mount and 0<gap<=4:
            stats['gaps']+=1
            if verbose:print('  short gap',material(o),o.b,gap)
    # Infer only doorway-sized, ground-floor structural lintels. Ignore
    # door entities and controls. This is not a door animation test.
    low=defaultdict(list)
    for i in fixtures:
        o=rows[i]
        if o.b[2]<150 and not any('tube' in m for m in o.mats):low[o.group].append(o)
    for i,o in enumerate(rows):
        l,b,z,r,t,h=o.b
        if i in fixtures or not 110<=z<=150 or h-z<14:continue
        if not (70<=max(r-l,t-b)<=290 and 12<=min(r-l,t-b)<=26 and collision_brush(o)):continue
        aperture=(l+3,b-17,10,r-3,t+17,z-5) if r-l>t-b else (l-17,b+3,10,r+17,t-3,z-5)
        for p in low[o.group]:
            span=[min(p.b[a+3],aperture[a+3])-max(p.b[a],aperture[a]) for a in range(3)]
            if min(span)>=2 and span[2]>=12:
                stats['doors']+=1
                if verbose:print('  opening',material(o),o.b,material(p),p.b)
    return stats


def changes(s,old,surfaces):
    """Check all revised AABBs against solid, invisible and detail boxes."""
    assert len(old)==len(s.boxes) and len(surfaces)==len(s.surfaces)
    changed=[i for i,o in enumerate(s.boxes) if old[i]!=o.b]
    panels=[p for p,q in zip(s.surfaces,surfaces) if p!=q]
    assert not panels or (s.chapter==13 and len(panels)==3 and
                          all(p[0]=='garden_edge' and p[3]=='scare_rd_park' for p in panels))
    status=Counter(changed=len(changed),panels=len(panels))
    for i in changed:
        o=s.boxes[i]
        l,b,z,r,t,h=o.b
        assert not o.owner and l<r and b<t and z<h
        status['solid']+=int(collision_brush(o))
        if hasattr(o,'quad'):
            assert s.chapter==13 and o.group=='garden_edge' and o.park==168
            continue
        assert fixture_seams._allowed(o)
        for j,p in enumerate(s.boxes):
            if i==j or getattr(p,'quad',None):continue
            box=p.b
            if box[0]>=r or box[3]<=l or box[1]>=t or box[4]<=b or box[2]>=h or box[5]<=z:continue
            def volume(a,d):
                return math.prod(max(0,min(a[q+3],d[q+3])-max(a[q],d[q])) for q in range(3))
            if volume(o.b,box)>volume(old[i],old[j]):
                status['new_overlap']+=1
                print('  increased overlap',material(o),o.b,material(p),p.b)
    if s.chapter==13:
        # Use the sloped panel polygons instead of a broad bounding rectangle.
        from shapely import Polygon,box
        x=24912-s.campus_origin[0]
        y=41152-s.campus_origin[1]
        booth=box(x-509,y+7054,x-259,y+7266)
        # The old perimeter around 168 was removed. Check the nearest
        # remaining physical barrier of any type instead of requiring it.
        meshes=[Polygon(o.quad) for o in s.boxes if o.group in
                ('garden_edge','detour','park_back','closures','transition_edge')
                and hasattr(o,'quad')]
        gap=min((p.distance(booth) for p in meshes),default=-1)
        print(f'  guardhouse / fence min clearance {gap:.2f} HU')
        if gap<15:status['new_overlap']+=1
    return status


def navigation(s):
    from scipy.sparse.csgraph import connected_components
    from xdu import scenario
    from xdu.planning import Graph
    from xdu.transition_check import _Walking
    walker=_Walking(s,None,[])
    g=Graph(scenario.nav(s))
    components=connected_components(g.graph,connection='strong')[0]
    stats=Counter(nav_fail=int(components!=1))
    if components!=1:print('  components',components)
    def check(pt):
        stats['samples']+=1
        floor,reason,obstacle=walker.foot(*pt)
        if reason:
            stats['nav_fail']+=1
            if stats['nav_fail']<=3:print('  clearance',pt,reason,obstacle and obstacle[7:])
    centers=[tuple(map(float,q)) for q in g.center]
    for q in centers:check(q)
    for i,j in g.edges:
        if i>=j:continue
        p=g.portal(i,j)
        check(p)
        for end in (centers[i],centers[j]):
            count=math.ceil(math.dist(p,end)/8)
            for n in range(1,count):
                check(tuple(a+(b-a)*n/count for a,b in zip(p,end)))
    return stats


def landing_checks(s):
    """Verify finished lift lobbies and the cabinet at the door of 707."""
    from source import collision_brush
    from htlift import FINAL_STOPS
    from shapely import STRtree,box
    parts=[p for p in s.boxes if getattr(p,'landing_fit',False)]
    assert parts and s.landing_finish==dict(indices=28,cases=2,number=707)
    spatial=STRtree([box(o.b[0],o.b[1],o.b[3],o.b[4]) for o in s.boxes])
    indices=Counter()
    for p in parts:
        assert not p.owner and not collision_brush(p)
        x,y,z,u,v,h=p.b
        for j in spatial.query(box(x,y,u,v)):
            q=s.boxes[j]
            if q is p:continue
            assert any(p.b[d]>=q.b[d+3] or p.b[d+3]<=q.b[d] for d in range(3)),(
                'landing overlap',p.b,q.b,q.mats)
        if re.fullmatch('xdu/hl_[ns][1-7]',p.mats[0]):
            assert p.mats[0]==p.mats[1]
            key=p.mats[0][-2:]
            assert z-FINAL_STOPS[int(key[1])-1]>=101 and h-z==16
            indices[key]+=1
    assert indices==Counter({w+str(i):2 for w in 'ns' for i in range(1,8)})
    assert sum('xdu/hl_scrap' in p.mats for p in parts)==1
    ox,oy=s.cores['ht'][:2]
    cylinders=[p for p in s.props if p['kind']=='extinguisher' and
               abs(p['origin'][0]-ox-490)<28 and 934<=p['origin'][2]<1020]
    assert len(cylinders)==2
    for p in cylinders:
        x,y,z=p['origin']
        assert p['yaw']==90 and p['model'].endswith('/cs_office/fire_extinguisher.mdl')
        assert abs(x-ox-490)==10 and .0<=y-oy-837-.0845<.02
        assert z-1==934+14 and z+24.193<934+50
    return Counter(landing_details=len(parts),landing_indices=sum(indices.values()),cabinet_fit=2)


def check(path,options):
    with path.open('rb') as f:s=pickle.load(f)
    wallcraft.install(s)
    wall_reveals.install(s)
    baked=getattr(s,'fixture_seams_fixed',False)
    before=survey(s) if not baked else None
    old=[o.b for o in s.boxes]
    surfaces=list(s.surfaces)
    models=repr(s.props)
    fixture_seams.install(s)
    result=changes(s,old,surfaces)
    assert models==repr(s.props)
    boxes=[o.b for o in s.boxes]
    fixture_seams.install(s)
    assert boxes==[o.b for o in s.boxes]
    after=survey(s,options.details)
    result.update(after)
    if before is not None:
        for name in ('deep','planes','doors','gaps'):result['old_'+name]=before[name]
    else:result['baked']=1
    if s.chapter==14:result.update(landing_checks(s))
    if options.nav:result.update(navigation(s))
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--trials',type=Path,default=ROOT/'build/trial94')
    parser.add_argument('--nav',action='store_true')
    parser.add_argument('--details',action='store_true')
    parser.add_argument('chapters',nargs='*',type=int)
    opts=parser.parse_args()
    totals=Counter()
    print('chapter fixtures changed solid panels deep planes openings sign_gaps added_overlap nav_samples nav_fail')
    for k in opts.chapters or chapters.IDS:
        if k not in chapters.IDS:parser.error(f'expected one of the playable map IDs {chapters.IDS}')
        n=check(opts.trials/f'xd_signal{k}.pkl',opts)
        totals.update(n)
        def pair(name):
            return ('baked' if n['baked'] else str(n['old_'+name]))+'->'+str(n[name])
        print(k,n['fixtures'],n['changed'],n['solid'],n['panels'],pair('deep'),pair('planes'),pair('doors'),pair('gaps'),
              n['new_overlap'],n['samples'],n['nav_fail'],flush=True)
    print('total',dict(totals))
    # A fresh build already has the seam corrections baked in. In that
    # case idempotence alone cannot catch a skipped district in a long cut.
    return int(any(totals[k] for k in ('new_overlap','nav_fail','deep','planes','doors','gaps')))


if __name__=='__main__':raise SystemExit(main())
