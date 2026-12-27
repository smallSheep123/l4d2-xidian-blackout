"""Generate the self-contained, searchable evidence register for the campus."""
from collections import Counter
from html import escape as esc
import json
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
import campus


GRADES = {3: '局部平面', 2: '实拍或结构', 1: '位置或用途', 0: '待核或虚构'}
GROUPS = ('教学与科研', '行政与公共服务', '体育与文化', '餐饮与商业', '住宿与社区', '道路与其他')
NAV = [('visit', '场景相册'), ('ingame', '游戏实拍'), ('逐站核查', '逐站核查'),
       ('楼层核查', '楼层核查'), ('道路阻挡', '道路阻挡'), ('校区核对', '校区核对')]

# Resolve titles at build time. An additional floor earlier in the camera
# list must not silently take over an existing link to a different building.
VIEWS = {
    'a': ['A楼·西一楼'],
    'b': ['B楼南翼·上行斜廊', 'B楼3F·阶梯教室', 'B楼南翼·沿街立面'],
    'c': ['C楼·西三楼'],
    'd': ['D楼·报告厅', 'D楼·中心大教室'],
    'e': ['E楼·东三楼'],
    'f': ['F楼2F·物理实验教学中心', 'F楼5F·微电子实验室'],
    'g': ['G楼3F·323讨论室', 'G楼7F·实验室'],
    'admin': ['办公楼'],
    'xy1': ['信远楼Ⅰ区·111教室', '信远Ⅰ区·105教室', '信远Ⅰ区·转角走廊'],
    'xy2': ['信远楼Ⅱ区'],
    'lib': ['图书馆·开架书库', '图书馆3F·西军电文库', '图书馆4F·455职工小家'],
    'hall': ['网安大楼·会议中心入口', '网安大楼·103报告厅'],
    'act': ['大学生活动中心', '大活·北湖岸'],
    'sport': ['远望谷·主馆外', '远望谷体育馆', '远望谷·南看台'],
    'mus': ['远望谷副馆·训练场', '主副馆之间·平台','远望谷·东平台向南','远望谷·西侧落客区'],
    'mus_exhibit': ['副馆博物馆·通信厅与雷达厅', '副馆博物馆·二层电子测量仪器','副馆博物馆·东入口','远望谷·副馆东梯'],
    'swim': ['终南游泳馆·西侧入口','终南游泳馆·池畔', '终南游泳馆2F·看台', '终南游泳馆3F·侧廊'],
    'pool': ['北区·露天双池', '游泳池·检票台'],
    'south': ['南操场·场边围网', '南操场'],
    'track': ['北操场·西看台', '北操场·接驳站'],
    'zy': ['竹园公寓3F·四人间', '竹园2号楼·共用客厅', '竹园2号楼3F·晾晒阳台'],
    'zy23': ['竹园23号楼·门前', '竹园23号楼·内院门厅'],
    'ht': ['海棠18号楼·东向院落', '海棠18号楼·南门', '海棠18号楼·电梯厅', '海棠18号楼·轿厢选层', '海棠18号楼·轿厢内侧',
           '海棠18号楼·北翼连廊', '海棠18号楼·707室门口', '海棠18号楼·707左室',
           '海棠18号楼·707左阳台', '海棠18号楼·共用厅', '海棠18号楼·北翼四人间',
           '海棠18号楼·双阳台', '海棠18号楼·盥洗区', '海棠公寓·宿舍套间',
           '海棠18号楼4F·晾晒阳台'],
    'dx': ['丁香公寓·宿舍套间', '丁香14号楼·公共厅', '丁香14号楼3F·晾晒阳台'],
    'zcant': ['竹园餐厅·南侧门廊', '竹园餐厅·西门与停用电梯', '竹园餐厅·取餐窗口', '竹园餐厅2F·风味档口'],
    'hc': ['海棠餐厅·东侧门廊', '海棠餐厅·门厅双梯', '海棠餐厅·取餐窗口', '海棠餐厅·二层餐区'],
    'dxc': ['丁香餐厅·南侧门廊', '丁香餐厅·门厅双梯', '丁香餐厅·连体桌', '丁香餐厅·二层餐区'],
    'zc': ['西综合楼·中段穿堂', '新综·南侧餐饮铺面'],
    'dc': ['东综合楼·中段穿堂', '老综·北二楼菜鸟驿站', '老综·北二楼黄焖鸡'],
    'community': ['南社区', '南社区·南端'],
    'service': ['南区维修站'],
    'hospital': ['校医院'],
    'plaza': ['礼仪广场·观光塔与叠水', '礼仪广场·两侧草坪', '观光塔·北步道看教学区'],
    'eastgate': ['东门内·题词石与教学楼端翼', '东门·校名石', '东门·战役起点'],
    'northgate': ['北门·两综与绿岛', '两综之间·绿地横街', '北门'],
    'westgate': ['西门内·向东看厚德路', '西门'],
    'innovation': ['网安大楼·北侧框景', '网安大楼·东翼'],
}

# Only link sites with their own named views. A combined panorama of the
# research district is not an entrance to its individual laboratories.
SITE_VIEWS = {
    '东门': ['东门·战役起点', '东门·校名石'],
    '北门': ['北门'],
    '西门': ['西门'],
    '西北门': ['西北门·撤离'],
    '钟塔': ['钟塔·礼仪广场'],
    '礼仪广场': ['礼仪广场', '钟塔·礼仪广场'],
    '篮球公园': ['南区·篮球公园'],
    '六塔悬索模型': ['图书馆南·六塔悬索模型'],
    '射电望远镜模型': ['图书馆南·六塔悬索模型'],
    '西小电喷泉': ['银杏大道·停水的喷泉'],
    '新长征路人行地道': ['新长征路·人行地道'],
}


def category(key, name):
    if key in ('admin', 'hall', 'hospital', 'service', 'lib') or re.search('服务|校医院|办公|机关', name):
        return GROUPS[1]
    if key in ('hc', 'dxc', 'zcant', 'dc', 'zc') or re.search('餐厅|食堂|商铺', name):
        return GROUPS[3]
    if re.fullmatch(r'(?:ht|zy|dx)\d*|community|staff[NS]', key) or re.search('宿舍|公寓|社区', name):
        return GROUPS[4]
    if key in ('sport', 'mus', 'mus_exhibit', 'pool', 'swim', 'act', 'track', 'south') or re.search('展馆|校史|体育|博物馆|球场|游泳|球馆', name):
        return GROUPS[2]
    if key in (*'abcdefg', 'xy1', 'xy2') or re.search('研究|网安|教学|科研|训练中心|测试分析|实验', name):
        return GROUPS[0]
    return GROUPS[5]


def clean(text):
    return ''.join(unicodedata.normalize('NFKC', text).split())


def load(scene):
    rows, keys = [], set()
    main = {k for k, *_ in scene.buildings}
    points = {clean(label): (i, label) for i, (label, *_) in enumerate(scene.points, 1)}
    for path in sorted((ROOT/'docs').glob('accuracy_*.json')):
        data = json.loads(path.read_text(encoding='utf-8-sig'))
        if not isinstance(data, list):
            raise ValueError(f'{path} 应包含条目数组')
        for row in data:
            for field in ('key', 'name', 'shape', 'interior', 'gap'):
                if not isinstance(row.get(field), str) or not row[field].strip():
                    raise ValueError(f'{path.name} 的 {field} 缺失或为空')
            key, name, grade = row['key'], row['name'], row['grade']
            if key in keys:
                raise ValueError(f'{path.name} 重复收录 {key}')
            keys.add(key)
            if type(grade) is not int or grade not in GRADES:
                raise ValueError(f'{name} 资料等级不在 0–3 范围内')
            url = (row.get('url') or '').strip()
            if url and (urlsplit(url).scheme not in ('http', 'https') or not urlsplit(url).hostname):
                raise ValueError(f'{name} 来源链接无效')
            if grade and not url:
                raise ValueError(f'{name} 缺少资料链接')
            names = VIEWS.get(key, SITE_VIEWS.get(clean(name), [name]))
            views = [points[clean(title)] for title in names if clean(title) in points]
            if key in VIEWS and len(views) != len(names):
                raise ValueError(f'{name} 视角缺失：'+'、'.join(t for t in names if clean(t) not in points))
            rows.append(dict(row, url=url, group=category(key, name), views=views))
    missing = sorted(main-keys)
    if missing:
        raise ValueError('场景主楼清单仍缺 ' + '、'.join(missing))
    rows.sort(key=lambda r: GROUPS.index(r['group']))
    return rows, len(main)


HEAD = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>西电 · 失联 ｜ 逐栋核查</title>
<style>
:root{color-scheme:dark;--bg:#101b20;--line:#31484e;--ink:#e9f0eb;--muted:#abc1c3;--aqua:#9bddcc;--warm:#ffc98b}
*{box-sizing:border-box}body{margin:auto;max-width:1240px;padding:0 4vw 64px;background:var(--bg);color:var(--ink);font:16px/1.7 "Microsoft YaHei UI","PingFang SC",sans-serif}
header{padding:42px 0 22px}small,.index{color:var(--aqua);letter-spacing:1px;font-size:14px}
h1{font-size:clamp(29px,4vw,50px);letter-spacing:.04em;line-height:1.28;margin:.25em 0}p{color:#c5d4d5;margin:8px 0}
a{color:var(--warm);text-decoration:none}a:hover{text-decoration:underline}a:focus-visible,input:focus-visible,select:focus-visible,button:focus-visible{outline:2px solid var(--warm);outline-offset:3px}
nav,.toolbar,.gradebar,.heading,.views{display:flex;gap:10px 20px;align-items:center;flex-wrap:wrap}nav{margin-top:16px}
.gradebar{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:24px}
button,input,select{font:inherit;color:var(--ink);border:1px solid #446065;border-radius:5px;background:#1d3137;padding:8px 11px}
button{cursor:pointer}button:hover,button[aria-pressed="true"]{border-color:var(--aqua);background:#25464a}
.gradebar button{display:flex;align-items:center;justify-content:space-between;background-color:#16272c;font-size:14px;gap:8px}
.gradebar button[aria-pressed="true"]{background-color:#25464a}.gradebar strong{color:var(--aqua);font:24px Consolas,monospace}
.note,footer,output,.host,.empty{font-size:14px;color:var(--muted)}.note{margin:10px 0 0}
.toolbar{position:sticky;top:0;padding:12px 0;gap:8px;background:var(--bg);border-bottom:1px solid #577176;z-index:2}
input{flex:1;min-width:150px}input::placeholder{color:#a3b8ba}output{min-width:82px;text-align:right}
article{padding:26px 0;border-bottom:1px solid var(--line);scroll-margin-top:92px}
article:target{box-shadow:-4px 0 var(--aqua);padding-left:16px;background:#162a30}
.heading{gap:7px 14px}.index{font:18px Consolas,monospace}.group{font-size:14px;color:var(--muted)}
h2{font-size:22px;line-height:1.45;margin:0}b{border:1px solid currentColor;border-radius:4px;font-size:13px;color:var(--aqua);font-weight:400;padding:1px 7px;white-space:nowrap}
[data-grade="1"] b,[data-grade="0"] b{color:#ffc28e}
.detail{display:grid;grid-template-columns:1fr 1fr .85fr;gap:22px;margin:17px 0 13px}
h3{font-size:14px;letter-spacing:.04em;color:var(--aqua);margin:0 0 4px;font-weight:500}
.gap h3{color:#eab88c}.detail p{margin:0;overflow-wrap:anywhere}
.links{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;font-size:14px}.views{gap:6px 16px}
.views a{color:#b1dfd4}.views span{color:var(--muted)}.host{font-size:12px;margin-left:6px;overflow-wrap:anywhere}
#zero{padding:38px 0}footer{padding-top:28px}[hidden]{display:none!important}
@media(max-width:850px){.toolbar{position:static}.detail{grid-template-columns:1fr;gap:12px}.gradebar{grid-template-columns:1fr 1fr}article{scroll-margin-top:10px}input{flex-basis:100%}nav{gap:8px 16px}}
@media(max-width:540px){body{font-size:15px}header{padding-top:24px}.gradebar button{font-size:13px;padding:8px}.gradebar strong{font-size:20px}.toolbar select{width:calc(50% - 4px);min-width:0;padding:8px 5px}button{padding:5px 10px}output{margin-left:auto}.group{order:5;width:100%}h2{font-size:19px}.views{width:100%;gap:7px 12px}.links{flex-direction:column;align-items:flex-start}.heading{gap:5px 8px}}
</style></head><body><header><small>西电 · 失联　/　长安校区</small>
<h1>逐栋核查</h1>"""

TAIL = r"""</main><p id="zero" hidden>没有符合条件的条目。可缩短关键词，或清空筛选。</p>
<footer>点击编号可定位并分享该条记录。网页预览采用简化模型，场地的实际开放范围以当前战役为准。核查资料的拍摄或发布年份可能早于最近一次改造。</footer>
<script>
const id=s=>document.getElementById(s), items=Array.from(document.querySelectorAll("article"));
const q=id("query"), grade=id("grade"), type=id("type"), bars=document.querySelectorAll("[data-filter]");
const norm=s=>s.normalize("NFKC").toLowerCase().replace(/[\s·（）()\-]/g,"").replace(/信远楼?/g,"信远").replace(/信远(?:ii|二)/g,"信远2").replace(/信远(?:i|一)/g,"信远1");
const text=items.map(row=>norm(row.textContent+row.dataset.key));
function filter(){
  const words=q.value.trim().split(/\s+/).map(norm);let n=0;
  items.forEach((r,i)=>{
    r.hidden=Boolean((grade.value&&r.dataset.grade!==grade.value)||(type.value&&r.dataset.group!==type.value)||!words.every(w=>text[i].includes(w)));
    if(!r.hidden)n++;
  });
  bars.forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.filter===grade.value)));
  id("count").textContent=n+" / "+items.length+" 项";
  id("zero").hidden=n!==0;
}
function clearAll(){q.value=type.value=grade.value="";filter()}
for(const field of [q,grade,type])field.addEventListener("input",filter);
bars.forEach(b=>b.addEventListener("click",()=>{grade.value=grade.value===b.dataset.filter?"":b.dataset.filter;filter()}));
id("reset").addEventListener("click",()=>{clearAll();q.focus()});
function jump(){
  const target=id(decodeURIComponent(location.hash.slice(1)));
  if(target&&target.tagName==="ARTICLE"&&target.hidden){clearAll();target.scrollIntoView()}
}
addEventListener("hashchange",jump);filter();jump();
</script></body></html>"""


def render(rows, main_count):
    counts = Counter(r['grade'] for r in rows)
    groups = Counter(r['group'] for r in rows)
    parts = [HEAD, f'<p>共 {len(rows)} 项，涵盖场景主楼清单中的 {main_count} 项，另列宿舍楼、场地和馆内展区。按外形、内部和待核内容对照实景与战役。</p><nav aria-label="相关页面">']
    for target, title in NAV:
        parts.append(f'<a href="{target}.html">{title} ↗</a>')
    parts.append('</nav><div class="gradebar" aria-label="按资料等级筛选">')
    for g,title in GRADES.items():
        parts.append(f'<button data-filter="{g}" aria-pressed="false">{g} 级 · {title}<strong>{counts[g]}</strong></button>')
    parts.append('''</div><p class="note">等级只说明公开资料能核实的范围。3 级可指一张总平图、局部导视或同型户型图，不能证明全楼逐室还原。0 级包括尚缺资料的地点与为战役增设的场景。</p></header>
    <div class="toolbar" role="search"><input id="query" type="search" placeholder="搜索楼名、房号或场景，例如 B 楼 斜廊" aria-label="搜索地点和内容">
    <select id="type" aria-label="场所类型"><option value="">全部类型</option>''')
    for name in GROUPS:
        if groups[name]:
            parts.append(f'<option value="{name}">{name} · {groups[name]}</option>')
    parts.append('</select><select id="grade" aria-label="资料等级"><option value="">全部资料等级</option>')
    for g,title in GRADES.items():
        parts.append(f'<option value="{g}">{g} 级 · {title}</option>')
    parts.append('</select><button id="reset">清空筛选</button><output id="count" aria-live="polite"></output></div><main>')
    for i,r in enumerate(rows,1):
        g,group,key = r['grade'],r['group'],esc(r['key'])
        anchor='place-'+key
        parts.append(f'''<article id="{anchor}" data-grade="{g}" data-group="{group}" data-key="{key}">
          <div class="heading"><a class="index" href="#{anchor}" aria-label="定位第 {i} 项">{i:02}</a>
          <h2>{esc(r['name'])}</h2><b>{g} 级 · {GRADES[g]}</b><span class="group">{group}</span></div>
          <div class="detail">''')
        for field,label in [('shape','外形与布局'),('interior','内部与用途'),('gap','仍待核实')]:
            parts.append(f'<section class="{field}"><h3>{label}</h3><p>{esc(r[field])}</p></section>')
        parts.append('</div><div class="links">')
        if r['url']:
            host = esc(urlsplit(r['url']).hostname)
            parts.append(f'<span><a href="{esc(r["url"])}" target="_blank" rel="noopener">查看资料 ↗</a><span class="host">{host}</span></span>')
        else:
            parts.append('<span class="empty">暂无公开资料链接</span>')
        if r['views']:
            parts.append('<div class="views"><span>预览</span>')
            for idx,label in r['views']:
                floor=re.search(r'\b(\d+)F\b', label)
                short=label.split('·',1)[-1].strip()
                if floor:
                    short=f'{floor[1]}F · {short}'
                parts.append(f'<a href="preview.html?campus=1#view-{idx}" title="{esc(label)}" target="walk">{esc(short)} ↗</a>')
            parts.append('</div>')
        else:
            parts.append('<span class="empty">未设独立预览视角</span>')
        parts.append('</div></article>')
    return ''.join(parts+[TAIL])


if __name__=='__main__':
    entries, covered = load(campus.make(0))
    page = ROOT / 'dist' / '逐栋核查.html'
    page.parent.mkdir(exist_ok=True)
    page.write_text(render(entries,covered), encoding='utf-8')
    print(page.name, len(entries), 'records,', covered, 'main entries,',
          sum(len(r['views']) for r in entries), 'views,', dict(Counter(r['grade'] for r in entries)))
