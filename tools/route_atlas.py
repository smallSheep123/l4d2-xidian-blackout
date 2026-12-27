"""Build an optional offline route comparison from the shipping NAV and BSP."""
from pathlib import Path
import argparse,os,sys,pickle,json,base64,hashlib
import numpy as np
import scipy.sparse.csgraph as cs
root=Path(__file__).resolve().parents[1]
os.chdir(root)
sys.path.insert(0,'src')
from xdu import chapters,scenario,transition_check as tc,action_check as ac
from xdu.planning import Graph
from xdu.closures import DIVERT
from source import HIDE
import check_flow as f

cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument('dir',nargs='?',type=Path,default=Path('build/release100'))
release=cli.parse_args().dir
def scene(i):
 return pickle.loads(Path(f'build/trial94/xd_signal{i}.pkl').read_bytes())

base=Path('build/trial94')
proof=json.loads((release/'verification.json').read_text(encoding='utf8'))
manifest={m['name']:m for m in proof['maps']}
assert list(manifest)==[ch.name for ch in chapters.CHAPTERS]
def compiled(s):
 p=base/s.ch.name
 bsp=p.with_suffix('.bsp');nav=p.with_suffix('.nav')
 for x in (bsp,nav):
  assert hashlib.sha256(x.read_bytes()).hexdigest()==manifest[s.ch.name]['sha256'][x.suffix[1:]],x
 c=object.__new__(ac.Cut);c.n=s.chapter
 c.nav(nav.read_bytes(),bsp.stat().st_size)
 return Graph(dict(rects=[(q[0],q[1],q[3],q[4]) for q in c.rects],elevations=[(q[2],q[5],q[6],q[7]) for q in c.rects],retained_ground=len(c.rects),links=[[ln] for ln in c.edges]))
def paths(s,g):
 f.liftcars=set()
 m=[t['pos'] for t in s.tasks if t['act'] in scenario.REQUIRED]
 if s.chapter==15:m=[(*s.target,6)]
 if s.chapter==14:m=[*f.car(s,'se',(6,934)),*m,*f.car(s,'sw',(934,6))]
 pts=[(*s.start,5),*m,(*s.end,5)]
 return f.way(s,g,pts)[0]
def fence(o):
 return o.group=='detour' and o.b[2]==0 and o.b[5] in (128,132,138,145) and o.mats[0]==HIDE
NOTES=[
['东门 · 校史馆 · 行政楼','穿过校史馆和校友之家，在行政楼一楼南厅送电。送电后穿过林道去安全屋。','从题词石旁看柱廊。进楼后留意一层前厅的补给。'],
['远望谷主馆 · 副馆 · 终南游泳馆','经副馆往南，下到游泳馆设备层启动排水。从南侧路闸撤离。','博物馆在副馆内。留心场边的出口和泳馆值班台。'],
['网安大楼 · 会议中心','沿笃行路方向进入内庭，经过一楼 103 报告厅，从南厅撤离。','看到弧廊就接近会议中心了。院口可能遭遇尸潮，找掩护时留心沿路的敞斗皮卡。'],
['家属区 · 幼儿园 · 信报格','警报响起后沿街突围，在闸前按 E 关闭联防警报。','沿楼间路往丁香走。路边有尾板放下的皮卡和后舱打开的救护车。'],
['丁香14 · 丁香餐厅','穿过丁香14号楼中庭，打断北门左侧的挂锁。进餐厅后穿过打饭厅。','看楼号和餐厅北侧柱廊。沿路有警报车，别贴着车身开枪。'],
['南操场 · 大活','沿跑道东侧向北，出北门去大活。穿过小剧场，走东桥沿湖往北。','湖边的桥通往教学区。小剧场控制台有胆汁瓶。'],
['A 楼 · B 楼 · 图书馆 · 圆厅','沿 A、B 楼一层向东，转向南进图书馆，慢走穿过一楼阅览区。从圆厅向东走。','一层可还书、找瞄具。奔跑和开火可能引来感染者。'],
['礼仪广场 · 钟楼 · E楼穿堂','展台取稿，去 E 楼一层西穿堂接通回路。在两分半内交稿，全队越过南侧林道。','文件掉在地上可以按 E 拾回。交稿后仍有追兵，穿过东穿堂和 F 楼到安全屋。'],
['信远两区 · 竹园 23 · 校医院','穿过信远内院，经二区东廊和竹园东路去校医院。到一楼西药房取箱，在北门外雨棚交接。','校医院一楼西北侧诊室有应急柜，救护车后舱也有补给。'],
['竹园2 · 竹园餐厅','从竹园2号楼一层往西穿，向南进竹园餐厅。','餐厅有连排打饭窗口和取餐铃。宿舍公共活动室有肾上腺素。'],
['老综 · 新综','到老综北二楼取回 707 的包裹，再从穿堂往西走到新综。','在菜鸟驿站按 E 取件，带着它进入下一章，宿舍里会多一份补给。'],
['海棠18 · 七楼707 · 海棠餐厅','从东院口进楼，乘东南角电梯上七楼。进 707 左室按 E 带走肥嘟嘟，从西南角下楼。','看对面两张床之间的行李箱。出西门后沿海棠7号楼和10号楼之间的路向西走。'],
['北操场 · 西看台 · 西北门','到西看台下用电台呼叫救援。找到 13 桶汽油，回到发电机旁按住左键加油。','球场、跑道、看台上下都有油桶。等接应信号再往西北门走，图上没有规定搬运顺序。']]
ITEMS=dict(pain_pills='止痛药',adrenaline='肾上腺素',crowbar='撬棍',pistol='手枪',tonfa='警棍',
           frying_pan='平底锅',molotov='燃烧瓶',pipe_bomb='土制炸弹',vomitjar='胆汁瓶')
views=json.loads(Path('src/xdu/vistas.json').read_text('utf-8'))
assert json.loads(Path('build/campus-tour/poses.json').read_text('utf8'))==views,'Run tools/campus_tour.py first'
records=[]
for i in chapters.IDS:
 s=scene(i);g=compiled(s);path=paths(s,g);z=s.campus_origin
 chk=tc.check_course(s,path,bsp=tc.BSP(base/(s.ch.name+'.bsp')),step=4)['segments']
 assert not chk, (i,str(chk)[:300])
 def xy(p):return [round(float(a+b),1) for a,b in zip(p[:2],z)]
 d=s.chart; r=d['rect']; o=d['origin'];sc=d['scale']
 frame=[xy([(r[0]-o[0])/sc,(o[1]-r[1])/sc]),xy([(r[2]-o[0])/sc,(o[1]-r[3])/sc])]
 def outof(arr):
  pr=np.array(arr)[:,:2]*[sc,-sc]+o
  return np.linalg.norm(pr-np.clip(pr,r[:2],r[2:]),axis=1)
 assert max(outof(path))<.5 and max(outof(s.course))<.5
 costs=cs.dijkstra(g.graph,directed=True,indices=g.snap((*s.start,5))[0])
 hits=outof(g.center)[np.isfinite(costs)]
 fs=[]
 for a,b,k in s.shuts:
  fs.append([xy(a),xy(b),DIVERT[i][k][0]])
 for p in s.boxes:
  if fence(p) and p.b[5] in (132,138):
   x,y,_,X,Y,_=p.b
   fs.append([xy((x,(y+Y)/2)),xy((X,(y+Y)/2)),'mesh'])
 shots=[]
 for v in views:
  if v['ch'] not in s.ch.sectors: continue
  u=v['id'];uri=Path('build/campus-tour/'+u+'.webp.txt').read_text(encoding='utf-8').strip()
  assert uri.startswith('data:image/webp;base64,')
  shots.append(dict(id=u,pt=v['pos'][:2],title=v['title'],uri=uri,yaw=v['pos'][3],z=v['pos'][2]))
 obj=[]
 for t in s.tasks:
  if t['act'] in scenario.REQUIRED:
   obj.append([xy(t['pos']),t['label'],t['pos'][2]])
 if i==15:obj=[[xy(s.scavenge[k]),title] for k,title in [('radio','电台'),('nozzle','注油口')]]
 cans=[[xy(pt),name,pt[2]] for pt,name in zip(s.scavenge['cans'],s.scavenge['labels'])] if i==15 else []
 finds=[[xy(row['pos']),('车内' if row['kind']=='vehicle' else '室内')+' · '+ITEMS[row['items'][0]],row['pos'][2]] for row in s.stores if row.get('discovery')]
 record=dict(finds=finds,n=i,number=s.ch.number,sectors=list(s.ch.sectors),name=s.ch.title,notes=NOTES[s.ch.number-1],draw=[xy(q)+[round(q[2])]for q in s.course],fast=[xy(q)+[round(q[2])]for q in path],
             lengths=[f.span(s.course),f.span(path)],frame=frame,barriers=fs,sights=shots,goals=obj,cans=cans,
             clipped=int((hits>5).sum()),severity=round(float(max(hits)),1))
 records.append(record)
 print(i,record['name'],record['lengths'],record['severity'],flush=True)
data=dict(ch=records,version=proof['version'],base='data:image/webp;base64,'+base64.b64encode(Path('build/walk/chart.webp').read_bytes()).decode('ascii'),bounds=json.loads(Path('build/walk/chart_info').read_text(encoding='utf8'))['bounds'])
output=release/'路线与地标对照.html'
template=Path(__file__).with_name('route_atlas.html').read_text('utf8')
if 'CAMPUS_JSON' in template:
 output.write_text(template.replace('CAMPUS_JSON',json.dumps(data,separators=(',',':'),ensure_ascii=False).replace('</','<\\/')),encoding='utf8')
 print(output,output.stat().st_size)
