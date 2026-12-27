"""Single-file, offline campus comparison. Rebuild after editing campus.py."""
from pathlib import Path
import json
import re
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import campus, precinct, west_blocks


def uv(x,y):
    """Convert Hammer coordinates into the grid used by survey.json."""
    return [round(500+x/24,2),round(475+y/24,2)]


def bounds(l,b,r,t):
    return [*uv((l+r)/2,(b+t)/2),round((r-l)/24,2),round((t-b)/24,2)]


def data():
    survey=json.loads((ROOT/'src/survey.json').read_text(encoding='utf8'))
    scene=campus.make(0)
    entries=[]
    def site(title,rect,kind,parts=None,note='',alias='',key=''):
        entries.append(dict(name=title,rect=rect,kind=kind,parts=parts or [rect],
                            note=note,alias=alias,key=key))
    aliases={'admin':'行政楼','lib':'西安电子科技大学长安校区图书馆',
             'zc':'新综合楼','dc':'老综合楼','sport':'大金碗','mus':'博物馆 训练馆 羽毛球 副馆','xy1':'工程训练中心',
             'xy2':'信远楼','hall':'会议中心','act':'大活'}
    notes={'ht':'根据一期规划及玩家反馈，院子向东。地上八层，游戏开放七层。四角电梯和南翼 707 两室一厅按玩家反馈推演。',
           'zy':'2号楼按旧宿舍图的编号关系布置。主线五层目标位于此楼。',
           'dx':'丁香14号楼。六层，二楼分区大厅、四楼宿舍连廊。套间按公开户型推演，非整层实测。',
           'mus':'远望谷体育馆副馆。内有运动空间和校博物馆，共用一栋建筑。博物馆分层参考2021年参观记录，分隔和楼梯为战役设计。',
           'f':'五层。二楼物理实验教学中心、五楼微电子实验区有公开记录，三四层布景为推测。',
           'g':'七层。三层有讨论室，上部实验室内景为推测。',
           'hospital':'位于竹园23号楼北侧。OSM 有两处同名记录，未确认两处的现用途和门诊入口。',
           'hall':'网络安全创新研究大楼。会议中心位于楼内。地上12层、地下1层，游戏开放首层和报告厅。',
           'service':'战役虚构的南区维修站，接替早期版本误放在此处的医院。',
           'sport':'圆形轮廓取主馆外檐。侧门和看台通道为战役调整过。',
           'swim':'工程为地下一层、地上一层局部四层。游戏开放池畔、二层看台和三层侧廊，楼层用途、楼梯位置按玩法推测。与西门外场双池分开，游戏内为排空泳池。',
           'xy1':'北侧实训厅与中庭尺度有调整，早期地图标作工程训练中心。',
           'community':'此处是战役可进入的代表楼。周边住宅阵列采用简化轮廓。'}
    for k,x,y,w,d in scene.buildings:
        title=scene.styles['name_'+k][0].replace(' ','')
        title={'ht':'海棠18号楼','zy':'竹园2号楼','dx':'丁香14号楼'}.get(k,title)
        rect=[*uv(x,y),round(w/24,2),round(d/24,2)]
        if k=='sport':rect[2:]=[117.5,117.5]
        if k=='ht':
            from haitang import parts as wings18,X,Y
            site(title,bounds(X-1674,Y-495,X+974,Y+1412),'main',
                 [rect]+[bounds(X+a,Y+b,X+c,Y+d) for a,b,c,d in wings18],note=notes[k],alias='海棠研究生公寓',key=k)
        elif k=='hall':
            parts=[rect,bounds(3216,-732,3802,-420),bounds(4742,-732,5637,-420),bounds(5237,-930,5637,-732)]
            site(title,rect,'main',parts,note=notes[k],alias=aliases[k],key=k)
        else:site(title,rect,'main',note=notes.get(k,''),alias=aliases.get(k,''),key=k)
    # For a U-shaped dorm use the three constructed volumes. The rectangular
    # envelope is used only for camera framing and for raised annexes.
    wings=list(scene.wing_shapes)
    for title,x,y,w,d,kind,floors in scene.survey_blocks:
        rect=[*uv(x,y),round(w/24,2),round(d/24,2)]
        parts=[]
        for item in list(wings):
            l,b,r,t,m=item
            if x-w/2-1<=l<r<=x+w/2+1 and y-d/2-1<=b<t<=y+d/2+1:
                parts.append(bounds(l,b,r,t))
                wings.remove(item)
        if title=='网安大楼北翼':continue
        if title.startswith('南社区·住宅组团'):
            title='南社区住宅 · 索引 '+title.split()[-1]
            note='此栋仅为住宅组团中的近似体量。未核定门牌，内部编号不作地址。'
        elif kind=='research':
            note='东南科研片区。楼体按关卡边界缩放，附翼位置和层高为推定。'
        elif re.match(r'海棠(19|2[012])号楼',title):
            note='按研究生宿舍组团估排。单栋位置与编号对应关系仍待核实。'
        else:
            note='附楼或外围体量。部分端墙因战役通行和楼梯净空有所裁切。'
        site(title,rect,kind,parts,note)
    for l,b,r,t,m in wings:
        site('附属翼楼',bounds(l,b,r,t),'academic',note='由关卡的实际翼楼边界提取。')
    for title,x,y in scene.labels:
        if '竹园23' in title:
            pieces=[bounds(*[o.b[i] for i in (0,1,3,4)]) for o in scene.boxes
                    if abs((o.b[0]+o.b[3])/2-x)<860 and abs((o.b[1]+o.b[4])/2-y)<550
                    and o.b[5]==1408 and o.b[2]<=160 and o.b[3]-o.b[0]>=200]
            site('竹园23号楼',[*uv(x,y),71,46],'special',pieces,
                 '十一层双翼依据基建处效果图，门洞和院落可穿行。相对位置为关卡推定。')
        elif '门' in title or title=='礼仪广场':
            site(title.split(' · ')[0],[*uv(x,y),7,7],'plaza' if title=='礼仪广场' else 'gate')
    site('西南门',[144,21,7,7],'gate',note='动力区与南社区之间，定位采用关卡视点。通行状态未核实。')
    site('射电望远镜模型',[298,449,39,34],'landmark',note='校方记录为直径50米的六塔缩比模型。地块按公共地图估算，2026年保存状态待核。',alias='FAST 天眼 50米 500M')
    site('东门题词主雕塑',[906,580,11,13],'landmark',note='位于临街校名石西侧。广场与石阶比例为游戏估算。')
    site('东门校名石',[968,580,6,34],'landmark',note='临街横置校名石，与校内竖向题词石分开。')
    site('礼仪广场观光塔',[520,619,8,8],'landmark',note='从广场朝南看，钟塔在 D 楼四块低翼后方、中轴偏西，南格栅在塔后。塔高与屋面接法为推演。',alias='钟塔')
    site('广场叠水',[535,686,55,24],'landmark',note='观光塔前扇形叠水。场景为停水状态。')
    site('西小电喷泉',[944,458,8,8],'landmark',note='取自 OSM 编号1434552855。造型与停水状态为游戏推测，缺近期实景。')
    for title,x,y,w,d,k,*_ in west_blocks.COURTS:
        site(title,[x,y,w,d],'court',key=k)
    roads=[]
    if hasattr(precinct,'paths'):
        for poly,width,name in precinct.paths():
            if len(poly)>1:roads.append([poly,width,name])
    return dict(sites=entries,osm=survey['objects'],credit=survey['credit'],roads=roads,
                rim=[*precinct.RIM,(1000,1000),(0,1000)],lakes=west_blocks.LAKES)


PAGE=r'''<!doctype html>
<html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>长安校区核对图 · 西电失联</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#193c3b;font:14px/1.55 "Microsoft YaHei UI","PingFang SC",sans-serif;background:#f9f9f2}
header{height:66px;background:#102f32;color:white;display:flex;align-items:center;padding:0 25px;gap:14px}
h1{font-size:19px;letter-spacing:1px;margin:0;font-weight:650}header small{letter-spacing:2px;color:#a8cfc4}
header b{font-family:Consolas,monospace;font-size:14px;color:#f2c073;margin-left:auto;letter-spacing:2px}
main{height:calc(100dvh - 66px);display:grid;grid-template-columns:326px minmax(0,1fr)}
aside{overflow:auto;border-right:1px solid #b9c8be;position:relative;background:#fcfcf7;z-index:2}
section{margin:0 22px;padding:18px 0;border-bottom:1px solid #d8dfd7}h2{font-size:14px;letter-spacing:1px;margin:0 0 10px}
h3{font-size:21px;line-height:1.3;margin:7px 0;color:#113637}p{margin:7px 0 0}small,.muted{color:#58716d;font-size:12px}
input,button,select{font:inherit;color:inherit;accent-color:#14776d}
button,select,.file{background:#fff;border:1px solid #c3d2c9;border-radius:6px;cursor:pointer;padding:7px 10px}
button:hover,.file:hover{background:#e8eee7}button.on{background:#19685f;border-color:#19685f;color:white}
.modes{display:grid;grid-template-columns:repeat(3,1fr);gap:4px;margin:0 0 10px}.modes button{font-size:13px;padding:8px 0}
label{display:flex;gap:4px;align-items:center}input[type=checkbox]{width:15px;height:15px;margin:0 4px 0 0}
input[type=range]{flex:1;min-width:0}input[type=search]{width:100%;padding:11px;border-radius:7px;border:1px solid #b1c6bc;background:#fff}
a{color:#17695f;text-underline-offset:3px}summary{cursor:pointer;font-weight:600}
#suggest{max-height:245px;overflow:auto;position:absolute;width:calc(100% - 44px);z-index:5;background:white;box-shadow:0 6px 22px #12313225}
#suggest button{width:100%;display:flex;justify-content:space-between;border:none;border-radius:0;padding:9px 10px;border-bottom:1px solid #e4e9e1}
.flex{display:flex;align-items:center;gap:8px}.between{justify-content:space-between}.tag{font-size:11px;font-weight:700;background:#e0eee5;padding:3px 7px;color:#295c50;border-radius:4px}
.warn{background:#fff1d9;color:#925514}.num{font:13px/1.6 Consolas,monospace}
#card{background:#eaf0e9;padding:15px 20px;margin:0;border:0}.quick{display:flex;flex-wrap:wrap;gap:5px;margin-top:10px}
.quick button{font-size:12px;padding:4px 9px}.swatch{width:15px;height:11px;border:1.5px solid #10554f;background:#438a80;display:inline-block;margin-right:5px}
.out{background:#f4a12d22;border:1.5px dashed #bd5623}.gray{background:#a4b7b1;border:1px solid #5b7770}
.key{display:flex;gap:14px;flex-wrap:wrap;font-size:12px}.key span{display:flex;align-items:center}
#stage{position:relative;overflow:hidden;isolation:isolate;background:#e4ebe3}
#map{width:100%;height:100%;touch-action:none;cursor:grab;display:block}
.float{position:absolute;background:#fffffbef;border:1px solid #bacbc3;box-shadow:0 3px 14px #29423915;border-radius:8px}
#controls{right:17px;top:18px;display:grid;text-align:center;padding:4px}
#controls button{border:none;border-radius:3px;padding:4px;width:40px;height:38px;font-size:22px;background:none;line-height:25px}
#controls button:hover{background:#dfebe3}#controls .reset{font-size:13px}
#compass{margin:5px auto 6px;width:30px;height:57px}
#readout{position:absolute;left:17px;top:18px;background:#fffffbdc;padding:8px 11px;border-left:3px solid #2e786e;border-radius:3px;pointer-events:none}
#readout strong{display:block;font-size:14px}#pos{font:12px Consolas,monospace}
#legend{left:15px;bottom:40px;padding:10px 13px;pointer-events:none}
#credit{position:absolute;bottom:0;left:0;right:0;padding:5px 11px;background:#fcfcf2e6;font-size:11px;text-align:right}
#detail{font-size:13px}#official{font-size:12px}#official select{padding:6px 4px;flex:1;min-width:0}
.file{display:inline-block}#photoStatus{color:#83552c;line-height:1.5}
.shape{cursor:pointer;stroke-linejoin:round;vector-effect:non-scaling-stroke}
.game{fill:#25786e;stroke:#144741;stroke-width:1.3}.game.dorm{fill:#84a29d;stroke:#426c66}
.game.special{fill:#527e77}.game.court{fill:#b4cdb1;stroke:#809e83;stroke-width:1}
.game.service,.game.sports,.game.academic,.game.research{fill:#a2b5ae;stroke:#62796f;stroke-width:.9}
.game.landmark{fill:#d7a16e;stroke:#9b553d}.game.gate,.game.plaza{fill:#172e33;stroke:white;stroke-width:2}
.osm{fill:#e9893622;stroke:#b85c28;stroke-width:1.3;stroke-dasharray:4 2;pointer-events:visibleStroke}
.osm.solo{fill:#e4a873;stroke:#88471e;stroke-dasharray:none;pointer-events:auto}
.shape:hover,.shape.chosen{stroke:#0e262f;stroke-width:2.5;fill:#fbd578}
.osm.chosen{fill:#fc933f35;stroke:#b23612;stroke-width:2.3}
.lbl{pointer-events:none;fill:#102f31;paint-order:stroke;stroke:#fcfcf6;stroke-linejoin:round;font-weight:600}
.lbl.hot{fill:#78350c;stroke:#fff1b0;font-weight:700}
#mobile{display:none}
@media(max-width:780px){
 header{height:52px;padding:0 13px;gap:9px}h1{font-size:16px}header b,header small{display:none}
 main{height:calc(100dvh - 52px);display:flex;flex-direction:column-reverse}
 aside{max-height:39dvh;border-top:1px solid #b9c8be;flex:0 0 auto}
 #stage{flex:1}section{margin:0 14px;padding:10px 0}#controls{right:5px;top:6px}
 #readout{left:7px;top:8px;font-size:11px;padding:5px}#readout strong{font-size:11px}
 #legend{left:5px;bottom:26px;padding:5px}.key{font-size:10px;gap:7px}#credit{font-size:9px}
 #mobile{display:block;margin-left:auto;font-size:12px;color:#163633;padding:4px 9px}
 .hide{display:none}#suggest{width:calc(100% - 28px);max-height:170px}#card{padding:12px 14px}
 }
</style>
<header><svg width="30" height="32" viewBox="0 0 32 32" aria-hidden="true"><path fill="#72b7a1" d="M0 6l9-4v24l-9 4zM22 6l9-4v24l-9 4z"/><path fill="#f6cb84" d="M11 2l9 4v24l-9-4z"/></svg>
<h1>长安校区核对图</h1><small>西电 · 失联　/　合作战役</small><b>XIDIAN　031</b><button id="mobile">收起面板</button></header>
<main><aside id="panel">
<section><div class="flex between"><h2>定位建筑</h2><small id="total"></small></div>
<input id="query" type="search" autocomplete="off" placeholder="搜索楼名、宿舍号、道路或场地" aria-label="定位建筑"><div id="suggest"></div>
<div class="quick" id="pins"></div></section>
<section id="card" aria-live="polite"></section>
<section><h2>轮廓对照</h2><p><a href="校区索引.csv" download>下载点位表</a>　<a href="visit.html">走进场景</a>　<a href="ingame.html">实机画面</a></p><div class="modes"><button data-mode="both" class="on">叠加</button><button data-mode="game">仅关卡</button><button data-mode="osm">仅 OSM</button></div>
<div class="flex between"><label><input type="checkbox" id="labels" checked>标注</label><label><input type="checkbox" id="roads" checked>道路</label><label><input type="checkbox" id="fields" checked>场地</label></div>
<label style="margin-top:13px">OSM 线条<input id="opacity" type="range" min="10" max="100" value="82"><small id="opacityText">82%</small></label>
<p class="muted" id="roadNote"></p></section>
<section id="official"><h2>校方交通图</h2>
<div class="flex"><select id="sheet" aria-label="校方参考图"><option value="0">2025 全校鸟瞰</option><option value="1">2026 南区平面</option></select><button id="load">联网叠图</button></div>
<div class="flex" style="margin-top:9px"><label for="import" class="file">选本地原图</label><input type="file" id="import" accept="image/jpeg,image/png" hidden><a id="original" target="_blank" rel="noreferrer">原图</a><a id="article" target="_blank" rel="noreferrer">校方公告</a><button id="clear" hidden>移除</button></div>
<label id="blend" style="margin-top:8px">底图透明度<input id="reveal" type="range" min="0" max="100" value="32"></label>
<p id="photoStatus">默认离线。选用原图后按道路和地标近似配准，鸟瞰图存在透视偏差。</p></section>
<section><details><summary>来源和读图方法</summary>
<p>上方为校园北侧，东门在右。数字采用校园网格，西南原点为 (0, 0)，南社区延伸到负数。宽度和深度均以格为单位。</p>
<p>关卡图层由本版生成器导出，包括可进入建筑的主体、侧翼和外围楼栋。楼名与轮廓不能代表整栋可进入。道路和楼间距有战役调整。</p>
<p>橙色线条取自 <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer">OpenStreetMap 贡献者</a>，采用 <a href="https://opendatacommons.org/licenses/odbl/1-0/" target="_blank" rel="noreferrer">ODbL 1.0</a>。独立于学校发布的交通图。数据年份、名称和覆盖范围有差异，缺线不代表建筑不存在。</p>
<p>两张校方原图均为后勤保障部交通公告附件。红绿线表示当时的施工管制。点击“联网叠图”后才会请求校方图片，也可选择对应原始文件。</p>
<button id="export">导出 OSM 投影数据</button></details></section></aside>
<div id="stage"><svg id="map" tabindex="0" aria-label="校区叠图，使用方向键平移，加减号缩放，Home 全景">
<defs><pattern id="paper" width="50" height="50" patternUnits="userSpaceOnUse"><path d="M0 50V0H50" fill="none" stroke="#9cb2a8" stroke-width=".45" opacity=".42"/></pattern>
<clipPath id="crop"><rect width="1454" height="555"/></clipPath></defs>
<rect x="-3000" y="-3000" width="7000" height="7000" fill="url(#paper)"/>
<path id="rim" fill="#f4f3e6" stroke="#8ba89a" stroke-width="1.6"/><g id="photo"></g>
<g id="terrain"></g><g id="gameRoads"></g><g id="osmRoads"></g><g id="built"></g><g id="base"></g><g id="caption"></g>
</svg>
<div id="readout"><strong>校园北 ↑　东门 →</strong><span id="pos">滚轮缩放 · 拖动平移</span></div>
<div id="controls" class="float"><svg id="compass" viewBox="0 0 30 57"><text x="15" y="12" text-anchor="middle" fill="#173331" font-size="13">北</text><path d="M15 16L3 51 15 42 27 51Z" fill="#1e635e"/><path d="M15 16V42L27 51Z" fill="#e19547"/></svg><button id="plus" aria-label="放大">+</button><button id="minus" aria-label="缩小">−</button><button id="home" class="reset">全图</button></div>
<div id="legend" class="float key"><span><i class="swatch"></i>关卡主体</span><span><i class="swatch gray"></i>附楼及住宅</span><span><i class="swatch out"></i>OSM 轮廓</span></div>
<div id="credit">© <a href="https://www.openstreetmap.org/copyright" rel="noreferrer" target="_blank">OpenStreetMap contributors</a> · ODbL 1.0　|　游戏内位置示意</div>
</div></main>
<script id="data" type="application/json">__DATA__</script>
<script>
__SCRIPT__
</script></html>'''

SCRIPT=r'''
'use strict';
const $=id=>document.getElementById(id),data=JSON.parse($('data').textContent),svg=$('map');
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const norm=s=>String(s).normalize('NFKC').toLowerCase().replace(/[\s·号公寓]/g,'');
const type={main:'关卡主体',dorm:'公寓及住宅',academic:'教学及配楼',service:'配套设施',sports:'体育建筑',gate:'校门',plaza:'广场',landmark:'校园景观',court:'运动场地',special:'宿舍组团',research:'科研建筑',road:'关卡道路',osm:'OSM 建筑'};
const point=(x,y)=>x+','+(1000-y), path=(ps,close=false)=>'M'+ps.map(p=>point(...p)).join('L')+(close?'Z':'');
const buildings=data.osm.filter(o=>o.tags.building&&o.poly.length>2);
const entries=[...data.sites,...buildings.map(o=>({kind:'osm',name:o.tags.name||'未命名轮廓',rect:o.rect,poly:o.poly,way:o.id}))];
const newRoadNames={'内环北路':'求真路','外环北路':'厚德路','教学区主轴':'新长征路','外环南路':'笃行路','内环南路':'砺学路'};
for(const title of new Set(data.roads.map(r=>r[2]).filter(Boolean))){
 const segments=data.roads.filter(r=>r[2]===title);
 const points=segments.flatMap(r=>r[0]),xs=points.map(p=>p[0]),ys=points.map(p=>p[1]);
 const box=[Math.min(...xs),Math.min(...ys),Math.max(...xs),Math.max(...ys)];
 entries.push({kind:'road',name:newRoadNames[title]||title,alias:title,segments,
  rect:[(box[0]+box[2])/2,(box[1]+box[3])/2,box[2]-box[0],box[3]-box[1]],
  note:(newRoadNames[title]?'底图用名为“'+title+'”。':'')+'选中线段按游戏道路绘制。数字为道路外包框中心和跨度。'});
}
const current=entries.filter(s=>s.kind!=='osm'),osm=entries.filter(s=>s.kind==='osm');
const numerals='零一二三四五六七八九十'.split('').concat(['十一','十二','十三','十四','十五']);
for(const [i,s] of entries.entries()){
  s.i=i;s.nodes=[];
  const m=s.name.match(/^(海棠|竹园|丁香)(\d+)号楼/);
  if(m && numerals[+m[2]])s.alias=numerals[+m[2]]+'号楼';
  s.short=s.name.split('·')[0];
  if(/^信远楼/.test(s.name))s.short=s.name.replace('楼','').replace('区','');
  const key=s.key||'';
  s.short=({ht:'海棠18',zy:'竹园2',dx:'丁香14',sport:'远望谷',swim:'终南游泳馆',dc:'东综',zc:'西综',act:'大活',service:'维修站'})[key]||s.short;
  if(s.kind==='special')s.short='竹园23';
  if(s.kind==='research')s.short=s.name.startsWith('半导体')?'半导体中心':s.name.startsWith('未来')?'未来信息楼':'测试分析中心';
  s.priority=s.kind==='special'?2:['gate','plaza'].includes(s.kind)?3:s.kind==='main'?4:s.key==='track'?5:s.kind==='research'?6:s.kind==='osm'?7:12;
}
const paired=s=>{
  const match=(a,b)=>a.name===b.name||norm(a.short)===norm(b.name)||norm(a.alias||'')===norm(b.name);
  return s.kind==='osm'?current.filter(a=>match(a,s)):osm.filter(b=>match(s,b));
};
const ns='http://www.w3.org/2000/svg';
function node(parent,name,opt={}){
 const el=document.createElementNS(ns,name);for(const [k,v] of Object.entries(opt))el.setAttribute(k,v);
 if(parent)parent.appendChild(el);return el;
}
const rect=([x,y,w,h])=>({x:x-w/2,y:1000-y-h/2,width:w,height:h});
$('rim').setAttribute('d',path(data.rim,true));
for(const ps of data.lakes)node($('terrain'),'path',{d:path(ps,true),fill:'#a3cfd1',stroke:'#6fadae'});
for(const [ps,w,name] of data.roads){
 const d=path(ps);
 for(const [col,width] of [['#cbd2c3',w+1.6],['#fffef9',w]])node($('gameRoads'),'path',{d,fill:'none',stroke:col,'stroke-width':width,'stroke-linejoin':'round'});
}
for(const o of data.osm){
 if(o.tags.building||o.poly.length<2)continue;
 if(o.tags.highway)node($('osmRoads'),'path',{d:path(o.poly),fill:'none',stroke:'#a96035','stroke-width':o.tags.name?2:1.2,'stroke-dasharray':'5 3'});
 else if(o.tags.leisure||o.tags.natural==='water')node($('osmRoads'),'path',{d:path(o.poly,true),fill:'none',stroke:'#ba8854','stroke-width':1,'stroke-dasharray':'3 2'});
}
function draw(s){
 const layer=$(s.kind==='osm'?'base':'built');
 const make=(name,a)=>{
  const b=node(layer,name,{...a,class:'shape '+(s.kind==='osm'?'osm':'game '+s.kind),'data-id':s.i});
  node(b,'title').textContent=s.name+' · '+type[s.kind];s.nodes.push(b);return b;
 };
 const [x,y,w,h]=s.rect;
 if(s.kind==='osm'){make('path',{d:path(s.poly,true)});return}
 if(s.kind==='road'){
   for(const [poly,w] of s.segments)s.nodes.push(node($('gameRoads'),'path',{d:path(poly),stroke:'#0e6464',fill:'none','stroke-linecap':'round','stroke-linejoin':'round','stroke-width':Math.max(5,w)}));
   return;
 }
 if(s.key==='hall'){
   for(const box of s.parts){
     make('rect',{...rect(box),rx:1});
   }
   make('ellipse',{cx:x,cy:1000-y-23,rx:22,ry:13});
   return;
 }
 if(s.name==='广场叠水'){
   make('path',{d:path([[x-26,y+12],[x+26,y+12],[x+17,y-12],[x-17,y-12]],true)});
   return;
 }
 if(s.key==='sport'||['gate','plaza'].includes(s.kind)){
   make('circle',{cx:x,cy:1000-y,r:['gate','plaza'].includes(s.kind)?7:w/2});
   if(s.key==='sport')for(const r of [46,30])node(layer,'circle',{cx:x,cy:1000-y,r,fill:'none',stroke:'#a5d3c2','stroke-width':2,'pointer-events':'none'});
 }else for(const box of s.parts){
   const b=make('rect',{...rect(box),rx:s.key==='track'?w/2:1.2});
   if(s.kind==='court')b.style.fill=({court:'#d7b097',tennis:'#98b7bd',pool:'#75bbc7',track:'#9abd9d'})[s.key]||'#b7caa2';
 }
}
entries.slice().sort((a,b)=>b.priority-a.priority).forEach(draw);
$('total').textContent=current.filter(s=>s.kind==='main').length+' 个主体建筑';
$('roadNote').textContent=data.roads.length?'细橙线为 OSM 道路，浅色路面为关卡道路。':'本版未提供关卡道路，细橙线为 OSM 道路。';
const stage=$('stage'),ctx=document.createElement('canvas').getContext('2d');
let selected=null,mode='both',related=[],photoOn=false,zoom=1,cx=500,cy=612,scale=1,W=0,H=0,raf=0;
function render(){
 raf=0;W=stage.clientWidth;H=stage.clientHeight;if(W<5||H<5)return;
 scale=Math.min(W/1130,H/1360)*zoom;
 const L=cx-W/(2*scale),T=cy-H/(2*scale);
 svg.setAttribute('viewBox',[L,T,W/scale,H/scale].join(' '));
 const labels=$('caption');labels.replaceChildren();
 if(!$('labels').checked)return;
 const used=[],order=entries.slice().sort((a,b)=>(a===selected?-1:b===selected?1:a.priority-b.priority));
 const n=W<610?11:13;ctx.font='600 '+n+'px Microsoft YaHei UI, sans-serif';
 for(const s of order){
   if(!shown(s))continue;
   const active=selected===s,isOSM=s.kind==='osm';
   if(!active&&(s.kind==='road'||isOSM&&(mode!=='osm'||s.name==='未命名轮廓')||s.priority>7&&zoom<2.15||s.name==='南社区住宅'&&zoom<5))continue;
   const [x,y]=s.rect,px=(x-L)*scale,py=(1000-y-T)*scale;
   if(px<0||py<0||px>W||py>H)continue;
   const text=(active||zoom>2.5)&&s.name!=='未命名轮廓'?s.name:s.short;
   const tw=ctx.measureText(text).width+8,th=n+7;
   let ax=px,ay=py,chosen=false;
   for(const [u,v] of [[0,0],[0,-th],[0,th],[tw*.52,0],[-tw*.52,0]]){
    ax=px+u;ay=py+v;
    if(ax<tw/2+2||ax>W-tw/2-2||ay<th/2||ay>H-th/2-23)continue;
    if(used.some(([a,b,w])=>Math.abs(a-ax)<(w+tw)/2&&Math.abs(b-ay)<th))continue;
    chosen=true;break;
   }
   if(!chosen)continue;
   used.push([ax,ay,tw]);
   if(ax!==px||ay!==py)node(labels,'line',{x1:x,y1:1000-y,x2:L+ax/scale,y2:T+ay/scale,stroke:'#4e665c','stroke-width':1/scale,'pointer-events':'none'});
   node(labels,'text',{x:L+ax/scale,y:T+(ay+4)/scale,'text-anchor':'middle','font-size':n/scale,'stroke-width':3.4/scale,class:'lbl'+(active?' hot':'')}).textContent=text;
 }
}
function repaint(){if(!raf)raf=requestAnimationFrame(render)}
function shown(s){return s.kind==='osm'?mode!=='game':mode!=='osm'&&(s.kind!=='court'||$('fields').checked)}
function update(){
 const alpha=Number($('opacity').value)/100;
 $('opacityText').textContent=Math.round(alpha*100)+'%';
 for(const b of document.querySelectorAll('[data-mode]')){b.classList.toggle('on',mode===b.dataset.mode);b.setAttribute('aria-pressed',String(mode===b.dataset.mode))}
 for(const s of entries)for(const b of s.nodes){
   b.style.display=shown(s)&&(s.kind!=='road'||s===selected)?'':'none';
   b.classList.toggle('chosen',s===selected||related.includes(s));b.classList.toggle('solo',mode==='osm');
 }
 $('terrain').style.display=mode==='osm'||!$('fields').checked?'none':'';
 $('built').style.opacity=photoOn?.63:1;
 $('base').style.opacity=alpha;
 $('osmRoads').style.opacity=alpha*.64;
 $('osmRoads').style.display=mode==='game'||!$('roads').checked?'none':'';
 $('gameRoads').style.display=mode==='osm'||!$('roads').checked?'none':'';
 $('gameRoads').style.opacity=photoOn?.4:1;
 repaint();
}
const pair=(x,y)=>'('+Math.round(x)+', '+Math.round(y)+')';
function card(){
 const box=$('card');
 if(!selected){
   box.innerHTML='<span class="tag">全校对照</span><h3>长安校区</h3><div id="detail">选中楼栋，核对位置与原始轮廓。橙色虚线来自 OpenStreetMap。</div><p class="muted">住宅组团为估排，未按内部编号标注门牌。</p>';return;
 }
 const s=selected,[x,y,w,d]=s.rect;
 const tag=/(待核|推定|差异|虚构|同名|近似|未核|缺近期|推测|估排|估算)/.test(s.note||'');
 const info=related.length?related.map(o=>esc(o.name)+' '+pair(...o.rect)).join('、'):'暂无可确认的同名轮廓';
 box.innerHTML='<span class="tag">'+type[s.kind]+'</span> '+(tag?'<span class="tag warn">待核对</span>':'')+'<h3>'+esc(s.name)+'</h3>'+
 '<div class="num">'+pair(x,y)+(!['gate','plaza'].includes(s.kind)?'　'+Math.round(w)+' × '+Math.round(d)+' 格':'')+'</div>'+
 '<p id="detail">'+esc(s.note||'点击“全图”可返回全校视图。')+'</p>'+
 (s.kind==='road'?'':'<p class="muted">'+(s.kind==='osm'?'游戏关联　':'OSM 对照　')+info+'</p>')+
 (s.way?'<a target="_blank" rel="noreferrer" href="https://www.openstreetmap.org/way/'+encodeURIComponent(s.way)+'">查看原始记录 ↗</a>':'');
}
function focusSite(s,center=true){
 selected=s;related=paired(s);
 if(s.kind==='court')$('fields').checked=true;
 if(s.kind==='road')$('roads').checked=true;
 if(!shown(s))mode='both';
 if(center){cx=s.rect[0];cy=1000-s.rect[1];zoom=s.kind==='road'?Math.min(5,.84/Math.min(W/1130,H/1360)*Math.min(W/Math.max(1,s.rect[2]),H/Math.max(1,s.rect[3]))):Math.max(2.7,Math.min(7.8,440/Math.max(...s.rect.slice(2))))}
 $('suggest').replaceChildren();$('query').value='';card();update();
}
const result=$('suggest');
function search(){
 result.replaceChildren();const q=norm($('query').value.trim());if(!q)return;
 const hits=entries.filter(s=>norm(s.name+' '+s.short+' '+(s.alias||'')).includes(q))
    .sort((a,b)=>Number(norm(b.name)===q)-Number(norm(a.name)===q)||a.priority-b.priority);
 const seen=new Set();
 for(const s of hits){
    const id=s.kind+s.name;if(seen.has(id))continue;seen.add(id);
    const b=document.createElement('button');b.innerHTML=esc(s.name)+' <small>'+type[s.kind]+'</small>';b.onclick=()=>focusSite(s);result.appendChild(b);
 }
 if(!hits.length)result.innerHTML='<div style="padding:10px">未找到匹配地标</div>';
}
$('query').oninput=search;
$('query').onkeydown=e=>{if(e.key==='Enter')result.querySelector('button')?.click();if(e.key==='Escape')result.replaceChildren()};
document.addEventListener('pointerdown',e=>{if(!result.contains(e.target)&&e.target!==$('query'))result.replaceChildren()});
for(const name of ['海棠18','竹园23','校医院','远望谷','终南','东综']){
 const s=current.find(o=>o.short.includes(name));if(!s)continue;
 const b=document.createElement('button');b.textContent=name;b.onclick=()=>focusSite(s);$('pins').appendChild(b);
}
for(const b of document.querySelectorAll('[data-mode]'))b.onclick=()=>{mode=b.dataset.mode;update()};
for(const id of ['opacity','labels','roads','fields'])$(id).oninput=update;
function home(){zoom=1;cx=500;cy=612;selected=null;related=[];card();update()}
function zoomBy(f,x=0,y=0){
 const next=Math.max(.75,Math.min(15,zoom*f));cx+=x/scale*(1-zoom/next);cy+=y/scale*(1-zoom/next);zoom=next;repaint();
}
$('plus').onclick=()=>zoomBy(1.45);$('minus').onclick=()=>zoomBy(1/1.45);$('home').onclick=home;
$('mobile').onclick=()=>{$('panel').classList.toggle('hide');$('mobile').textContent=$('panel').classList.contains('hide')?'打开面板':'收起面板'};
svg.onwheel=e=>{e.preventDefault();const r=svg.getBoundingClientRect();zoomBy(Math.exp(-Math.sign(e.deltaY)*.21),e.clientX-r.left-W/2,e.clientY-r.top-H/2)};
svg.onkeydown=e=>{
 if(e.key==='Home')home();else if(['+','='].includes(e.key))zoomBy(1.35);else if(e.key==='-')zoomBy(.75);
 else if(e.key.startsWith('Arrow')){cx+=(e.key==='ArrowLeft'?-1:e.key==='ArrowRight'?1:0)*60/scale;cy+=(e.key==='ArrowUp'?-1:e.key==='ArrowDown'?1:0)*60/scale;repaint()}
 else return;e.preventDefault();
};
const pointers=new Map();let clicked=null;
function dist(){const [a,b]=pointers.values();return Math.hypot(a.x-b.x,a.y-b.y)}
svg.onpointerdown=e=>{
 if(e.button!==0)return;pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});svg.setPointerCapture(e.pointerId);
 clicked=pointers.size===1?{el:e.target,x:e.clientX,y:e.clientY}:null;svg.style.cursor='grabbing';
};
svg.onpointermove=e=>{
 const r=svg.getBoundingClientRect(),x=e.clientX,y=e.clientY,p=pointers.get(e.pointerId);
 $('pos').textContent=pair(cx+(x-r.left-W/2)/scale,1000-cy-(y-r.top-H/2)/scale)+'　'+zoom.toFixed(1)+'×';
 if(!p)return;if(clicked&&Math.hypot(x-clicked.x,y-clicked.y)>4)clicked=null;
 if(pointers.size===2){const old=dist();p.x=x;p.y=y;zoomBy(dist()/Math.max(1,old))}
 else{cx-=(x-p.x)/scale;cy-=(y-p.y)/scale;p.x=x;p.y=y;repaint()}
};
svg.onpointerup=e=>{
 pointers.delete(e.pointerId);if(!pointers.size)svg.style.cursor='grab';
 if(clicked?.el.dataset?.id!==undefined)focusSite(entries[Number(clicked.el.dataset.id)],false);clicked=null;
};
svg.onpointercancel=e=>{pointers.delete(e.pointerId);clicked=null;svg.style.cursor='grab'};
const sheets=[
 {id:6676,url:'https://hqbzb.xidian.edu.cn/__local/3/78/A8/884D6E8A883076CBE5641E6FD39_3956CC6C_139652.jpeg',w:2350,h:1506,
  matrix:'.177209 -.527449 .726698 .237871 -279.896 967.104'},
 {id:8276,url:'https://hqbzb.xidian.edu.cn/__local/2/9D/FC/27980703F199D2507AFE7AEDF09_A1835F03_46DD9.jpeg',w:1454,h:719,
  matrix:'.7107 0 0 .792 -21.32 458.39'}];
let objectURL=null,generation=0;
function resetPhoto(){
 generation++;$('photo').replaceChildren();if(objectURL)URL.revokeObjectURL(objectURL);objectURL=null;
 photoOn=false;$('clear').hidden=true;
 const m=sheets[+$('sheet').value];
 $('original').href=m.url;$('article').href='https://hqbzb.xidian.edu.cn/info/1029/'+m.id+'.htm';
 $('photoStatus').textContent='默认离线。选择对应原图后按道路和地标近似配准，鸟瞰图存在透视偏差。';update();
}
function load(file){
 resetPhoto();const stamp=generation,i=+$('sheet').value,t=sheets[i];
 const src=file?(objectURL=URL.createObjectURL(file)):t.url;
 const g=node($('photo'),'g',{transform:'matrix('+t.matrix+')'});
 const el=node(g,'image',{width:t.w,height:t.h,preserveAspectRatio:'none',referrerpolicy:'no-referrer'});
 if(i)el.setAttribute('clip-path','url(#crop)');
 el.onload=()=>{
   if(stamp!==generation)return;
   photoOn=true;$('clear').hidden=false;
   $('photoStatus').textContent=i?'已叠加南区局部平面图。红绿施工线沿用校方公告。':'已叠加学校鸟瞰图，透视和道路改线会造成偏移。';
   if(i){cx=500;cy=681;zoom=Math.min(2.1,Math.max(1,W/H*1.13))}else{cx=500;cy=612;zoom=1}
   update();
 };
 el.onerror=()=>{if(stamp!==generation)return;$('photoStatus').textContent='图片未能载入。可用“原图”保存校方图片，再选择本地原图。';$('clear').hidden=false};
 $('photoStatus').textContent='正在载入参考图…';el.setAttribute('href',src);
}
$('load').onclick=()=>load();$('sheet').onchange=resetPhoto;$('clear').onclick=resetPhoto;
$('import').onchange=e=>{if(e.target.files[0])load(e.target.files[0]);e.target.value=''};
$('reveal').oninput=()=>$('photo').style.opacity=1-Number($('reveal').value)/100;
$('export').onclick=()=>{
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify({credit:data.credit,objects:data.osm})],{type:'application/json'}));
 a.download='xidian-osm-ODbL.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000);
};
new ResizeObserver(repaint).observe(stage);$('reveal').oninput();resetPhoto();card();render();
'''


def write(path=ROOT/'dist'/'校区核对.html'):
    data_set=data()
    payload=json.dumps(data_set,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<',r'\u003c')
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(PAGE.replace('__SCRIPT__',SCRIPT).replace('__DATA__',payload),encoding='utf8')
    print(path.name, len(data_set['sites']), 'sites,',len(data_set['roads']),'game paths,',len(data_set['osm']),'OSM features')


if __name__=='__main__':
    write()
