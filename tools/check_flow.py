"""Read-only flow analysis. Outputs only to build/flow_review.

joints.json uses campus coordinates in HU. Each window measures equal
distances on the two courses from the shared checkpoint centre, with a
second net distance measured outwards from the two red doors. The unequal
search excludes the interior and other floors, with at least 1600 HU total.
"""
from pathlib import Path
import argparse,pickle,json,sys,math
from math import dist
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tools')]
from xdu import chapters
from xdu import missions,scenario,transition_check as tc,action_check as ac,direct
from xdu.planning import Graph

base=ROOT/'build/trial94'
out=ROOT/'build/flow_review'
ac.MAPS=base
ac.SCRIPTS=out
def scene(i):
 return pickle.loads((base/f'xd_signal{i}.pkl').read_bytes())
def prep():
 for stem in missions.DIRECTOR_SCRIPTS:
  (out/stem).write_bytes((ROOT/'src/xdu'/stem).read_bytes())
 for i in chapters.IDS:
  s=scene(i)
  (out/f'relay_xd_signal{i}.nut').write_text(missions.script(s),encoding='utf8')
def span(ps):
 return round(sum(dist(p,q) for p,q in zip(ps,ps[1:])))

WINDOWS=(800,1400,2000,2800)

def _joint_arm(s,arriving):
 """Parameterise a course outwards from the common centre, in campus HU."""
 room=s.outgoing if arriving else s.incoming
 path=np.array(s.course[::-1] if arriving else s.course,dtype=float)
 path[:,:2]+=s.campus_origin
 arc=np.r_[0,np.linalg.norm(np.diff(path,axis=0),axis=1).cumsum()]
 centre=np.array((*room['center'],room['z']),dtype=float)
 centre[:2]+=s.campus_origin
 # Separate the actual leaf crossing from the common centre used for
 # changelevel. The hinge is offset laterally from the walking centreline.
 port=room['ports'][int(not arriving)]
 v=np.subtract(room['approach' if arriving else 'departure'],port[:2])
 v=v/np.linalg.norm(v)
 hinge=np.add(room['hinge'][:2],s.campus_origin)
 proj=(path[:,:2]-hinge)@v
 crossings=np.flatnonzero((proj[:-1]<0)&(proj[1:]>=0))
 if not len(crossings):
  raise ValueError((s.chapter,'course misses door plane',room['name']))
 k=crossings[0]
 door=arc[k]-proj[k]*(arc[k+1]-arc[k])/(proj[k+1]-proj[k])
 if arc[-1]<door+max(WINDOWS):
  raise ValueError((s.chapter,'course too short for joint audit',arc[-1]))
 def sample(d):
  return np.stack([np.interp(d,arc,c) for c in path.T],axis=-1)
 foot=sample(door)
 sideways=abs((foot[:2]-np.add(port[:2],s.campus_origin))@np.array([-v[1],v[0]]))
 if abs(np.linalg.norm(hinge-np.add(port[:2],s.campus_origin))-26.56)>.03:
  raise ValueError((s.chapter,'unregistered checkpoint hinge',room['name']))
 return sample,centre,float(door),float(sideways)

def joint(a,b):
 """Measure the two guide routes together. Their duplicated room centre
 is a single point. No BSP inter-map teleport is counted as walking.
 """
 left,ca,da,la=_joint_arm(a,True)
 right,cb,db,lb=_joint_arm(b,False)
 def xyz(p):
  return [round(float(x),1) for x in p]
 flags=[]
 gap=dist(left(0),right(0))
 if (b.chapter!=chapters.chapter(a.chapter).following or
     any(a.outgoing[k]!=b.incoming[k] for k in ('index','landmark','yaw')) or
     max(gap,dist(ca,cb),dist(left(0),ca),dist(right(0),cb))>1):
  flags.append('misaligned checkpoint')
 # Off-centre doors on perpendicular walls have different travel lengths.
 # Measure each crossing against the actual opening and test both halves.
 if max(la,lb)>12:
  flags.append('off-centre door crossing')
 if not np.allclose(np.asarray(a.outgoing['ports'])+(*a.campus_origin,0),
                    np.asarray(b.incoming['ports'])+(*b.campus_origin,0),rtol=0,atol=.03):
  flags.append('mismatched room openings')

 # Equal-distance windows plus an unequal-distance search: a player can
 # take a longer turn around one side of the room before retracing a road.
 windows=[]
 for r in WINDOWS:
  gap_r=dist(left(r),right(r))
  windows.append(dict(each_hu=r,walked_hu=2*r,net_hu=round(gap_r),
                      net_fraction=round(gap_r/(2*r),3),
                      outside_doors_walked_hu=round(da+db+2*r),
                      outside_doors_net_hu=round(dist(left(da+r),right(db+r)))))
 step=20
 d=np.arange(0,max(WINDOWS)+1,step)
 p,q=left(d),right(d)
 delta=p[:,None,:]-q[None,:,:]
 walked=d[:,None]+d[None,:]
 near_floor=np.abs(delta[:,:,2])<60
 valid=(d[:,None]>=da)&(d[None,:]>=db)&near_floor&(walked>=2*min(WINDOWS))
 net=np.linalg.norm(delta,axis=2)
 ratio=net/np.maximum(1,walked)
 closest=None
 if valid.any():
  i,j=np.unravel_index(np.argmin(np.where(valid,ratio,np.inf)),ratio.shape)
  closest=dict(before_hu=int(d[i]),after_hu=int(d[j]),walked_hu=int(walked[i,j]),
               net_hu=round(net[i,j]),net_fraction=round(float(ratio[i,j]),3),
               before=xyz(p[i]),after=xyz(q[j]))

 # Both arrays point outwards. Aligned tangents therefore mean opposite
 # player movement, not merely two paths that happen to intersect. Require
 # a continuous ordered match, one step on *each* arm, not many samples
 # near a single point. Exclude other floors and both checkpoint interiors.
 def edges(path):
  v=np.diff(path[:,:2],axis=0)
  return v/np.maximum(1e-6,np.linalg.norm(v,axis=1,keepdims=True))
 aligned=(edges(p)@edges(q).T)>=math.cos(math.radians(35))
 close=near_floor&(np.linalg.norm(delta[:,:,:2],axis=2)<=128)
 match=aligned&close[:-1,:-1]&close[1:,1:]&(d[:-1,None]>=da)&(d[None,:-1]>=db)
 runs=np.zeros(close.shape,dtype=int)
 for i,row in enumerate(match):
  runs[i+1,1:]=(runs[i,:-1]+1)*row
 i,j=np.unravel_index(runs.argmax(),runs.shape)
 n=int(runs[i,j])
 longest=n*step
 # A short stretch outside the two doors is enough to send the player
 # back to the same yard. Regression case is the 14 -> 15 west corridor.
 if longest>=128:
  flags.append('continuous reverse track >=128 HU')
 return dict(chapters=[a.chapter,b.chapter],centre=xyz(ca),join_gap_hu=round(gap,2),
             doors=[xyz(left(da)),xyz(right(db))],windows=windows,
             lowest_net_fraction=closest,reverse_run_hu=longest,
             reverse_before=[xyz(p[i]),xyz(p[i-n])] if n else [],
             reverse_after=[xyz(q[j-n]),xyz(q[j])] if n else [],flags=flags)

def joints(load=None):
 if load is None:load=scene
 a=load(1)
 records=[]
 for i in chapters.IDS[1:]:
  b=load(i)
  item=joint(a,b)
  records.append(item)
  closest=item['lowest_net_fraction']
  # A crossing or a one-way loop may produce a small net distance without
  # backtracking. Show the location for review without failing on that alone.
  low=f"{closest['net_hu']}/{closest['walked_hu']}" if closest else 'n/a'
  print('joint',a.chapter,'->',i,'gap',item['join_gap_hu'],'net',
        [w['net_hu'] for w in item['windows']],'min net/walk',low,
        'reverse',item['reverse_run_hu'],
        *item['flags'],flush=True)
  if closest and closest['net_hu']<128:
   print('  near return',closest['before'],closest['after'],flush=True)
  a=b
 return records

def way(s,g,targets):
 # Dijkstra on compiled NAV centres; draw midpoint of every common portal.
 # Before powered gates all paths must stay clear of closed grilles.
 full=[]; legs=[]; bad=[]; locks=[]
 for u,v in zip(targets,targets[1:]):
  if u[:2]==v[:2] and abs(u[2]-v[2])>800 and s.chapter==14:
   path=[u,v]
  elif s.chapter==14 and (u[0],u[1]) in liftcars or s.chapter==14 and (v[0],v[1]) in liftcars:
   path=[u,v]
  else:
   path,_,_,near=g.walk([u,v])
  if not full:full.append(path[0])
  full.extend(path[1:])
  legs.append(span(path))
 return full,legs
def car(s,tag,way):
 x,y,m=direct.cabin(s,tag)
 liftcars.add((x,y))
 return [(x+152*m,y,way[0]),(x,y,way[0]+8),(x,y,way[1]+8),(x+152*m,y,way[1])]
def distance(path,points):
 # Sample only near-same floor positions, no inference about visibility.
 xyz=np.asarray(path)
 D=np.r_[0,np.linalg.norm(np.diff(xyz,axis=0),axis=1).cumsum()]
 steps=np.arange(0,int(D[-1]),32)
 cloud=np.array([np.interp(steps,D,c)for c in xyz.T]).T
 out=[]
 for point in points:
  dx,dy,dz=(cloud-np.asarray(point)).T
  d=np.hypot(dx,dy)
  d[abs(dz)>64]=1e8
  out.append((round(float(d.min())),int(steps[int(np.argmin(d))])))
 return out
def opportunities(c,s,path):
 import shapely as geo
 from scipy.spatial import cKDTree
 world=c.world
 boxes=geo.STRtree([geo.box(a,b,A,B)for a,b,z,A,B,h in world])
 lanes=cKDTree(s.lanes)
 xyz=np.asarray(path)
 D=np.r_[0,np.linalg.norm(np.diff(xyz,axis=0),axis=1).cumsum()]
 steps=np.arange(0,int(D[-1]),160)
 cloud=np.array([np.interp(steps,D,c) for c in xyz.T]).T
 hits=[];barren=[]
 for k,at in zip(steps,cloud):
  if min(math.dist(at[:2],x)for x in (s.start,s.end))<510:continue
  x,y,z=map(float,at)
  h=(x,y,z+64)
  for i in lanes.query_ball_point(at,1720):
   q=s.lanes[i]
   if dist(q,at)<581 or not -260<=q[2]-z<=244:continue
   local=[world[idx]for idx in boxes.query(geo.box(min(x,q[0]),min(y,q[1]),max(x,q[0]),max(y,q[1])))]
   if len(local)==0:continue
   if all(not ac.line_clear(local,h,tuple(h[u]+.98*(q[u]+(d if u==2 else 0)-h[u])for u in range(3)),c.bevels) for d in (12,60)):
    hits.append(int(k))
    break
  else:barren.append(int(k))
 points=[0,*hits,span(path)]
 return (len(hits),len(barren),max(b-a for a,b in zip(points,points[1:])))

def route(i):
 s=scene(i);c=ac.Cut(i)
 global liftcars
 liftcars=set()
 g=Graph(dict(rects=[(q[0],q[1],q[3],q[4]) for q in c.rects],elevations=[(q[2],q[5],q[6],q[7]) for q in c.rects],retained_ground=len(c.rects),links=[[ln] for ln in c.edges]))
 routeBSP=tc.BSP(base/(s.ch.name+'.bsp'))
 start=(*s.start,5)
 end=(*s.end,5)
 tasks=[t['pos'] for t in s.tasks]
 mandatory=[t['pos'] for t in s.tasks if t['act'] in scenario.REQUIRED]
 after=[]; choices=[]
 extra={}
 if i==15:
  a,b,h=s.scavenge['nozzle']; port=(a,b-44,6)
  before=[start,(*s.target,6),end]
  fills=[]
  for x,y,z in s.scavenge['cans']:
   home=(x,y,z-22)
   theta=[2*math.pi*j/16 for j in range(16)]
   pros=[(x+32*math.cos(aa),y+32*math.sin(aa),z-22)for aa in theta]
   near=next(pt for pt in pros if c.visible(pt,(x,y,z)) and c.visible(pt,(x,y,z-11.6)))
   fills.append([c.length(port,near),c.length(near,port)])
  extra.update(fills=fills,via_port=span(way(s,g,[start,(*s.target,6),port,end])[0]))
 elif i in (1,4,5,9,11):
  assert mandatory and hasattr(s,'access'),(i,mandatory)
  before=[start,*mandatory]
  after=[mandatory[-1],end]
 elif i==14:
  parcel,toy=mandatory
  before=[start,parcel,*car(s,'se',(6,934)),toy]
  after=[mandatory[-1],*car(s,'sw',(934,6)),end]
  extra['stairs']=span(way(s,g,[start,*mandatory,end])[0])
 else:before=[start,end]
 w,l=way(s,g,before)
 seq=w[:];legs=l[:]
 flags=[]
 def check(path):
  return tc.check_course(s,path,bsp=routeBSP,step=4)['segments']
 if after:
  saved=routeBSP.hulls[0]
  routeBSP.hulls[0]=saved+[(s.access['leaf'],())]
  flags+=check(w)
  routeBSP.hulls[0]=saved
  w,l=way(s,g,after)
  seq+=w[1:];legs+=l
 flags+=check(w)
 if flags:extra['flags']=flags
 if i==14:
  trials={}
  for tag in ('ne','nw','se','sw'):
   up=way(s,g,[start,parcel,*car(s,tag,(6,934)),toy])[0]
   down=way(s,g,[toy,*car(s,tag,(934,6)),end])[0]
   assert not (check(up) or check(down))
   trials[tag]=(span(up),span(down))
  extra['lift_probes']=trials
 if i==9:
  x,y,z=mandatory[-1]
  sample=way(s,g,[start,*mandatory[:-1],(x,y+538,z),end])[0]
  assert not check(sample)
  extra["early"]=span(sample)
 cr=[q['entry'] for q in s.rescues]
 st=[q['pos']for q in s.stores]
 def cl(path):
  return distance(path,cr),distance(path,st)
 def ctr(path,pts):
  t=[p for d,p in distance(path,pts) if d<=500]
  t=sorted([0,*t,span(path)])
  return len(t)-2,max(b-a for a,b in zip(t,t[1:]))
 dl=direct.audit(s.course)
 result=dict(k=i,title=s.ch.title,guide=span(s.course),short=span(seq),legs=legs,
    repeat=dl['percent'],lanes=len(s.lanes),alarms=len(s.alarm_slots),
    rescues=len(cr),equipment=len(st),guide_near=cl(s.course),short_near=cl(seq),
    gclose=ctr(s.course,cr),sclose=ctr(seq,cr),gsupply=ctr(s.course,st),ssupply=ctr(seq,st),
    activities=[(a['label'],a['act'],*v)for a,v in zip(s.tasks,distance(seq,tasks))],**extra)
 result.update(opp=opportunities(c,s,s.course),oppfast=opportunities(c,s,seq))
 print(i,result['opp'],result['oppfast'],result['title'],result['guide'],result['short'],result['repeat'],result['gclose'],result['sclose'],len(flags),legs,flush=True)
 return result
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--build',type=Path,default=ROOT/'build')
 parser.add_argument('--joints-only',action='store_true',help='Read only the playable trial94 scene pickles')
 args=parser.parse_args()
 b=args.build.resolve()
 base=b/'trial94'
 out=b/'flow_review'
 out.mkdir(exist_ok=True,parents=True)
 ac.MAPS=base
 ac.SCRIPTS=out
 pairs=joints()
 (out/'joints.json').write_text(json.dumps(pairs,ensure_ascii=False,indent=2),encoding='utf8')
 if not args.joints_only:
  prep()
  res=[route(i)for i in chapters.IDS]
  (out/'flow.json').write_text(json.dumps(res,ensure_ascii=False,indent=2,default=float),encoding='utf8')
  if any(a.get("flags") for a in res):raise SystemExit("A sample route failed")
  # Check the direct NAV route via mandatory tasks as well as the guided
  # line. A merged map can still have a shortcut between checkpoints.
  # Even at 220 HU/s, allow at least two minutes before the next load.
  for a in res[:-1]:
   if min(a['guide'],a['short'])<120*220:
    raise SystemExit(f"{a['title']} has a sub-two-minute checkpoint route")
 if any(p['flags'] for p in pairs):raise SystemExit("Check chapter joins in flow_review/joints.json")
