"""Offline ground-level street survey. Rebuild with python tools/street_view.py."""
from collections import defaultdict
from html import escape
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import campus
import campaign
import navmesh as nm
import precinct
from source import collisions


def ground(scene):
    """Reconstruct the connected ground and bridge/tunnel areas, leaving upper floors out."""
    bounds = campus.BOUNDS
    ramps = [nm._ramp(bounds, ramp) for ramp in scene.ramps]
    blocked = [b for b, _ in ramps]
    blocked.extend(nm._ramp(bounds, stair, floor)[0] for floor in scene.upper
                   if 'from_z' not in floor for stair in floor['stairs'])
    boxes = collisions(scene)
    rects = list(nm._tile(bounds, boxes + blocked))
    elevations = [(0, 0, 0, 0)] * len(rects)
    for _, areas in ramps:
        for rect, height in areas:
            rects.append(rect)
            elevations.append(height)
    nm._floor_elevations(rects, elevations, boxes)
    links = nm._edges(rects, elevations)
    start = nm._nearest(rects, elevations, scene.start, len(rects))
    connected = nm._connected(links, set(range(len(rects))), start)
    return [rects[i] for i in sorted(connected)]


def rect_path(l, b, r, t):
    return f"M{l:g} {-t:g}H{r:g}V{-b:g}H{l:g}Z"


def points(coords):
    return " ".join(f"{x:g},{-y:g}" for x, y in coords)


def span(rects, l, r, y):
    """Test whether all points on the horizontal segment lie on accessible ground."""
    reach = l
    for x, xx in sorted((x, xx) for x, b, xx, t in rects if b <= y <= t and x <= r and xx >= l):
        if x > reach:
            return False
        reach = max(reach, xx)
        if reach >= r:
            return True
    return False


def draw(scene):
    rects = ground(scene)
    walkway = "".join(rect_path(*r) for r in rects)
    layers = defaultdict(list)
    labels = []
    markers = []
    def name(title, x, y, minor=False):
        labels.append(f'<text class="{"small" if minor else "major"}" x="{x:g}" y="{-y:g}">{escape(title)}</text>')
    def marker(title, x, y):
        markers.append((title, x, y))
        layers["crossings"].append(f'<use href="#pin" x="{x:g}" y="{-y:g}"><title>{escape(title)}</title></use>')
    for line, width, title in precinct.paths():
        if len(line) > 1:
            path = points([campus.xy(x, y) for x, y in line])
            layers["roads"].append(f'<polyline points="{path}" stroke-width="{width*24:g}"><title>{escape(title)}</title></polyline>')
    for line in precinct.LAKES:
        path = points([campus.xy(x, y) for x, y in line])
        layers["lakes"].append(f'<polygon points="{path}"/>')

    for key, x, y, w, d in scene.buildings:
        title = scene.styles["name_"+key][0].split(" · ")[0]
        if key == "sport":
            layers["indoor"].append(f'<ellipse cx="{x}" cy="{-y}" rx="{w/2:g}" ry="{d/2:g}"/>')
        else:
            layers["indoor"].append(f'<rect x="{x-w/2:g}" y="{-y-d/2:g}" width="{w}" height="{d}"/>')
        name(title, x, y+d*.32)
        if key in ("zc", "dc"):
            # Locate the actual continuous corridor, not a presumed passage at the centre.
            l, r = x-w/2-22, x+w/2+22
            for dy in sorted(range(-528, 529, 8), key=abs):
                if all(span(rects, l, r, y+dy+k) for k in (-16, 0, 16)):
                    layers["crossings"].append(f'<path class="connection" d="M{l:g} {-y-dy:g}H{r:g}"/>')
                    marker(title+"横穿口", x, y+dy)
                    break
    for title, x, y, w, h, kind, floors in scene.survey_blocks:
        if min(w, h) > 210 and not title.startswith("南社区"):
            name(title, x, y, True)
    for title, x, y in scene.labels:
        if title.endswith("门") or title in ("北操场", "南操场", "游泳池", "礼仪广场", "竹园23号楼"):
            name(title, x, y)
    for x, y, dx, dy, width, n, run, rise in scene.ramps:
        length = 2*n*run+(1344 if rise < 0 else 360)
        a, b = x+dx*length, y+dy*length
        layers["ramps"].append(f'<path class="{"under" if rise < 0 else "over"}" d="M{x} {-y}L{a} {-b}" stroke-width="{width-40}"/>')
        for x1, y1 in ((x, y), (a, b)):
            if any(l <= x1 <= r and btm <= y1 <= t for l, btm, r, t in rects):
                marker("地道口" if rise < 0 else "桥头", x1, y1)
    for title, gx, gy, *extra in campaign.PATHS.values():
        if extra or not any(word in title for word in ("路口", "街口", "门外", "门前", "之间", "广场")):
            continue
        x, y = campus.xy(gx, gy)
        if any(l <= x <= r and b <= y <= t for l, b, r, t in rects):
            marker(title, x, y)
    street = set()
    kinds = {"screen256": ("fences", "围挡"), "curb128": ("fences", "混凝土路障"),
             "yardbox": ("cargo", "集装箱"), "skipbin": ("cargo", "废料箱"),
             "hedge256": ("hedges", "绿篱")}
    cars = {"suv":"越野车", "wreck":"事故车", "small":"小车", "bus":"巴士",
            "med":"救护车", "pickup":"皮卡", "van":"客车"}
    for k, count, l, b, z, r, t, h in scene.street_details:
        street.add((l, b, z, r, t, h))
        group, title = kinds.get(k, ("cars", cars.get(k, k)))
        layers[group].append(f'<rect x="{l}" y="{-t}" width="{r-l}" height="{t-b}">'
                             f'<title>{escape(title)} × {count} · {int((l+r)/2)}, {int((b+t)/2)}</title></rect>')
    for l, b, z, r, t, h in scene.car_hulls:
        layers["cars"].append(f'<path d="{rect_path(l,b,r,t)}"><title>警报车</title></path>')
    for p in scene.props:
        kind = p["kind"]
        x, y, z = p["origin"]
        if z > 75 or z < -20:
            continue
        if kind in ("tree", "pine", "cherry"):
            radius = {"pine":53, "tree":63, "cherry":54}[kind]
            layers["trees"].append(f'<circle cx="{x:g}" cy="{-y:g}" r="{radius}"/>')
        elif not p.get("street"):
            icons = {"car":("cars",190,78), "hatchback":("cars",156,68), "van":("cars",275,96),
                     "wire512":("fences",12,512), "barrier":("fences",20,128)}
            if kind not in icons:
                continue
            group, w, h = icons[kind]
            if group == "cars" and any(l <= x <= r and b <= y <= t for l,b,_,r,t,_ in scene.car_hulls):
                continue
            if "ambulance" in p["model"]:
                w, h = 104, 222
            layers[group].append(f'<rect x="{-w/2:g}" y="{-h/2:g}" width="{w}" height="{h}" '
                                 f'transform="translate({x:g} {-y:g})rotate({-p["yaw"]:g})"><title>模型位置</title></rect>')
    solids = "".join(rect_path(l,b,r,t) for l,b,z,r,t,h in collisions(scene)
                     if z < 90 and h >= 18 and (l,b,z,r,t,h) not in street)
    shell = [f'<defs><clipPath id="walk"><path d="{walkway}"/></clipPath>'
             '<g id="pin"><circle r="66" fill="#fff" stroke="#006969" stroke-width="22"/>'
             '<circle r="25" fill="#006969"/></g></defs>',
             '<rect x="-12000" y="-12600" width="24000" height="28296" fill="#c8d1c7"/>',
             '<g clip-path="url(#walk)"><rect x="-12000" y="-12600" width="24000" height="28296" fill="#edf1dd"/>']
    def layer(k):
        shell.append(f'<g id="{k}">'+"".join(layers[k])+"</g>")
    for k in ("lakes", "roads", "indoor"):
        layer(k)
    shell.append("</g>")
    shell.append(f'<path fill="#566669" d="{solids}"/>')
    # Render the connected deck above its supports and across water.
    shell.append('<g clip-path="url(#walk)">')
    layer("ramps")
    shell.append("</g>")
    for k in ("trees", "hedges", "cargo", "cars", "fences", "crossings"):
        layer(k)
    shell.append('<g id="labels">'+"".join(labels)+'</g>')
    return "".join(shell), markers


PAGE = """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>道路阻挡 · 西电失联</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f9f9f3;color:#203c3e;font:14px/1.6 "Microsoft YaHei UI",sans-serif}
header{background:#103135;color:#f4f5e9;display:flex;align-items:center;gap:18px;padding:0 20px;height:58px}
h1{font-size:19px;letter-spacing:1px}header small{color:#abccc0;letter-spacing:2px}header a{color:#f4cc83;text-decoration:none;margin-left:auto}
main{display:grid;height:calc(100dvh - 58px);grid-template-columns:296px minmax(0,1fr)}
aside{padding:20px;overflow:auto;border-right:1px solid #bbcdc3}h2{font-size:14px;margin:14px 0 8px;border-top:1px solid #c8d6cb;padding-top:12px}
h2:first-child{margin-top:0;border:none;padding-top:0}a{color:#06706d}p{margin:8px 0;color:#4e6761;font-size:13px}
button,select{background:#fff;color:#204442;border:1px solid #b6c7be;padding:8px 10px;border-radius:4px;cursor:pointer;font:inherit}
button:hover,button:focus-visible,button.on{background:#1b5556;color:white}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:6px}select{width:100%;margin-top:9px}
.key{display:grid;grid-template-columns:1fr 1fr;gap:8px 4px;font-size:13px}
.key label,.key span{display:flex;align-items:center;gap:5px}.key label{cursor:pointer}.key i{height:12px;width:14px;display:inline-block;border:1px solid #2334;border-radius:2px}
input{accent-color:#0f6461;margin:0}section{position:relative;min-width:0;min-height:0;overflow:hidden;background:#dae2d9}
svg{display:block;width:100%;height:100%;cursor:grab;touch-action:none;user-select:none}svg:active{cursor:grabbing}
#roads{stroke:#fffdfa;stroke-linejoin:round;stroke-linecap:round;fill:none}#lakes{fill:#9abdc2}
#indoor{fill:#c7e5df}#trees{fill:#839f77;fill-opacity:.8;stroke:#557458;stroke-width:7}
#hedges{fill:#407347}#cars{fill:#496a97;stroke:#2c466e;stroke-width:9}#fences{fill:#be4e30;stroke:#be4e30;stroke-width:21}
#cargo{fill:#b88732;stroke:#896527;stroke-width:9}#ramps{fill:none}.over{stroke:#d9cdad}.under{stroke:#94b5b0}
.connection{stroke:#057473;stroke-width:21;stroke-dasharray:45 23;fill:none}
text{font-size:170px;text-anchor:middle;dominant-baseline:middle;font-weight:650;fill:#1b3436;stroke:#faf9ed;paint-order:stroke;stroke-width:40px;stroke-linejoin:round;pointer-events:none}
.major{font-size:var(--major,170px);stroke-width:.2em}.small{font-size:calc(var(--major,170px)*.77);stroke-width:.21em}.far .small{display:none}
.tools,.status,.north{position:absolute;display:flex;gap:5px}.tools{top:14px;right:12px}.tools button{min-width:38px;font-size:17px;padding:6px}
.status,.north{background:#103135e8;color:#fff;padding:6px 12px;border-radius:3px;pointer-events:none}.status{left:12px;bottom:12px;font:13px/1.7 Consolas,monospace}.north{top:14px;left:12px}
@media(max-width:760px){header{height:46px;padding:0 12px}header small{display:none}h1{font-size:16px}main{height:calc(100dvh - 46px);grid-template-columns:1fr;grid-template-rows:60% 40%}
aside{grid-row:2;padding:10px 14px;border-top:1px solid #bccabe}.grid,.key{grid-template-columns:repeat(3,1fr)}.grid button{padding:5px}.tools{top:8px;right:8px}.north{top:8px;left:8px}}
</style></head><body>
<header><h1>道路与阻挡</h1><small>西电失联 · 首层通行图</small><a href="preview.html">返回地图预览 ↗</a></header>
<main><aside>
<h2>查看区域</h2><div class="grid" id="regions"></div>
<select aria-label="定位过路点" id="goto"><option value="">定位过路点 · __N__ 处</option>__OPTIONS__</select>
<h2>地面与障碍</h2><div class="key" id="key"></div>
<h2>读图说明</h2>
<p>浅绿和白色分别表示连通的地面与道路，浅青是主建筑范围内的可走区域。灰色表示未连通或未计算的地面。深灰是首层实体。</p>
<p>绿圈为可达的桥头、地道口和路口。综合楼内的虚线仅在横向连续可走时显示。按住拖动，滚轮或双指缩放。</p>
<p>地形按第一章场景的碰撞体和导航网格推算，包含桥隧，省略上层。未模拟活动门、章节变化和实机跳跃。树冠及旧模型符号为示意。关闭图层只隐藏符号。</p>
<p>道路参考 <a href="https://www.openstreetmap.org/copyright">© OpenStreetMap 贡献者</a>，按游戏坐标调整。</p>
</aside><section><svg id="map" xmlns="http://www.w3.org/2000/svg" aria-label="长安校区战役地面通行及障碍物分布">__SVG__</svg>
<div class="north">↑ 北</div><div class="tools"><button aria-label="放大" id="plus">＋</button><button aria-label="缩小" id="minus">−</button><button id="reset">全图</button></div><div id="status" class="status"></div>
</section></main>
<script>
const el=id=>document.getElementById(id), map=el("map"), pointers=new Map();
const zones=[["综合楼",756,-10152,5100],["东门",9130,-2420,5900],["B 楼",-4800,-3340,4600],["场馆东区",8880,4570,6500],["南区地道",900,4920,7600],["西门泳池",-9740,-6040,5600],["丁香路口",-4580,3180,7200],["校医院",9480,-10010,5100],["北操场",-9850,-9850,5600],["礼仪广场",660,-5520,6600],["湖畔廊桥",-9250,-3150,5100],["南社区",-5480,9160,7200]];
const keys=[["连通空地","#edf1dd"],["道路","#fffdfa","roads"],["首层实体","#566669"],["室内通行","#c7e5df","indoor"],["行道树","#839f77","trees"],["绿篱","#407347","hedges"],["车辆","#496a97","cars"],["围挡路障","#be4e30","fences"],["货箱料斗","#b88732","cargo"],["过路点","#006969","crossings"],["桥梁地道","#d9cdad","ramps"],["楼名","#1b3436","labels"]];
let x=0,y=0,scale=1,fit=1,W=0,H=0,active=null;
function render(){
 scale=Math.min(fit*32,Math.max(fit,scale));
 map.setAttribute("viewBox",[x-W/scale/2,y-H/scale/2,W/scale,H/scale].join(" "));
 map.classList.toggle("far",scale<.073);
 el("pin").setAttribute("transform","scale("+Math.max(.38,Math.min(2.5,.09/scale))+")");
 map.style.setProperty("--major",Math.min(320,Math.max(70,15/scale))+"px");
 el("status").textContent=(scale/fit).toFixed(1)+"×  ·  中心 "+Math.round(x)+", "+Math.round(-y)+" HU";
}
function focusAt(a,b,width,btn=null){
 if(active)active.classList.remove("on");active=btn;if(btn)btn.classList.add("on");
 x=a;y=b;scale=Math.min(W,H*1.23)/width;render();
}
function reset(){el("goto").value="";focusAt(0,1548,100000)}
function resize(){let ratio=scale/fit;W=map.clientWidth;H=map.clientHeight;fit=Math.min(W/25000,H/29200);scale=fit*ratio;render()}
function zoom(f,px=W/2,py=H/2){
 let next=Math.max(fit,Math.min(fit*32,scale*f));
 x+=(px-W/2)*(1/scale-1/next);y+=(py-H/2)*(1/scale-1/next);scale=next;render();
}
for(const [title,a,b,w] of zones){let btn=document.createElement("button");btn.textContent=title;btn.onclick=()=>{el("goto").value="";focusAt(a,b,w,btn)};el("regions").append(btn)}
for(const [title,c,k] of keys){
 let node=document.createElement(k?"label":"span");
 if(k){let input=document.createElement("input");input.type="checkbox";input.checked=true;input.onchange=()=>{el(k).style.display=input.checked?"":"none"};node.append(input)}
 let chip=document.createElement("i");chip.style.background=c;node.append(chip,title);el("key").append(node);
}
el("goto").onchange=e=>{if(e.target.value){let [a,b]=e.target.value.split(",").map(Number);focusAt(a,-b,2900)}};
el("reset").onclick=reset;el("plus").onclick=()=>zoom(1.5);el("minus").onclick=()=>zoom(1/1.5);
map.addEventListener("wheel",e=>{e.preventDefault();let r=map.getBoundingClientRect();zoom(Math.exp(-e.deltaY*.0016),e.clientX-r.left,e.clientY-r.top)},{passive:false});
function pos(e){let r=map.getBoundingClientRect();return [e.clientX-r.left,e.clientY-r.top]}
function mid(){let [a,b]=pointers.values();if(!b)return [...a,0];return [(a[0]+b[0])/2,(a[1]+b[1])/2,Math.hypot(a[0]-b[0],a[1]-b[1])]}
map.onpointerdown=e=>{map.setPointerCapture(e.pointerId);pointers.set(e.pointerId,pos(e))};
map.onpointermove=e=>{if(!pointers.has(e.pointerId)){
 let [u,v]=pos(e);el("status").textContent=(scale/fit).toFixed(1)+"×  ·  指针 "+Math.round(x+(u-W/2)/scale)+", "+Math.round(-y-(v-H/2)/scale)+" HU";return}
 let [a,b,d]=mid();pointers.set(e.pointerId,pos(e));let [u,v,f]=mid();
 x+=(a-u)/scale;y+=(b-v)/scale;if(d&&f)zoom(f/d,u,v);else render()};
map.onlostpointercapture=map.onpointerup=map.onpointercancel=e=>pointers.delete(e.pointerId);
window.addEventListener("resize",resize);resize();focusAt(...zones[0].slice(1),el("regions").firstChild);
</script></body></html>"""


def write():
    svg, markers = draw(campus.make(0))
    options = "".join(f'<option value="{x},{y}">{escape(title)} · {x}, {y}</option>'
                      for title, x, y in markers)
    output = ROOT / "dist/道路阻挡.html"
    output.parent.mkdir(exist_ok=True)
    output.write_text(PAGE.replace("__SVG__", svg).replace("__OPTIONS__", options)
                      .replace("__N__", str(len(markers))), encoding="utf-8")
    print(output.name, len(markers), "crossings", output.stat().st_size, "bytes")


if __name__ == "__main__":
    write()
