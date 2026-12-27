"""Compare the same in-world view from two saved room galleries, offline."""
from pathlib import Path
import argparse,json

def rooms(file):
    page=file.read_text('utf8')
    if page.startswith('['):return json.loads(page)
    return json.JSONDecoder().raw_decode(page.split('const rooms=',1)[1])[0]

def build(before,after,target):
    old=rooms(before)
    current=rooms(after)
    assert len(old)==len(current)==14
    data=[]
    for room,prior in zip(current,old):
        assert room['host']==prior['host']
        views=[]
        for v,u in zip(room['views'],prior['views']):
            assert v['link']==u['link']
            views.append([v['img'],u['img'],v['link']])
        data.append([room['host'],room['title'],views])
    target.write_text(HTML.replace('@@DATA@@',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')),'utf8')

HTML="""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>西电 · 失联　安全屋前后对照</title>
<style>
*{box-sizing:border-box}body{background:#101516;color:#e1ddd0;max-width:1360px;padding:22px 4vw 28px;margin:auto;font:15px/1.6 "Microsoft YaHei",sans-serif}
header,nav,footer{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
header,footer{justify-content:space-between;color:#b1b8b3;font-size:14px}header{border-bottom:1px solid #384441;padding:6px 0 14px;letter-spacing:.12em}
h1{margin:22px 0 6px;font-size:clamp(23px,3vw,34px);font-weight:500}nav{margin:12px 0 18px}
a{color:#c3cec1;text-decoration:underline;text-underline-offset:4px}
button,select{border:1px solid #505b58;border-radius:3px;background:#1b2324;color:inherit;font:inherit;padding:.4em .9em;cursor:pointer}
button[aria-pressed=true],button:hover,select:hover{background:#b8b197;color:#141b1b}
button:focus-visible,a:focus-visible,select:focus-visible{outline:3px solid #d5ab75}
figure{position:relative;margin:0;aspect-ratio:16/9;background:#181e1f;overflow:hidden;border:1px solid #48514c;--cut:34%}
img{display:block;position:absolute;width:100%;height:100%;object-fit:cover}
#old{clip-path:inset(0 calc(100% - var(--cut)) 0 0)}
#handle{position:absolute;top:0;bottom:0;left:var(--cut);width:2px;background:#f5e8c8;box-shadow:0 0 4px #000}
#handle:after{content:'‹  ›';background:#e4d8b7;color:#171a18;position:absolute;top:50%;transform:translate(-50%,-50%);width:44px;height:44px;line-height:40px;font-size:29px;text-align:center;border-radius:50%}
input{position:absolute;inset:0;margin:0;width:100%;height:100%;opacity:0;cursor:ew-resize;touch-action:pan-y}
figure:focus-within{outline:2px solid #d4bb90}
b{position:absolute;top:10px;left:12px;background:#101719db;padding:.3em .8em;font-size:13px;font-weight:500;color:#cdd1c9}
b+b{left:auto;right:12px;color:#e7dbb8}
footer{margin-top:15px}#tools{margin-left:auto;display:flex;gap:5px}#tools button{padding:.4em .65em}
@media(max-width:720px){body{padding:14px 3vw}#tools{width:100%;margin-left:0}select{max-width:100%}button{font-size:14px}b{font-size:11px}#handle:after{width:32px;height:32px;line-height:30px;font-size:22px}}
</style>
<header><span>西电 · 失联　 /　换章安全屋</span><a href="安全屋巡览.html#all">看全部入口</a></header>
<h1 id="heading"></h1>
<nav><select id="room" aria-label="选择地点"></select><span id="buttons"><button>门口</button> <button>室内</button> <button>出口</button></span>
<span id="tools"><button data-pos="100">只看旧版</button><button data-pos="50">左右对照</button><button data-pos="0">只看新版</button></span></nav>
<figure id="stage"><img id="fresh" alt="新版画面"><img id="old" alt="旧版画面"><b id="left">0.9.11</b><b id="right">0.9.12</b><div id="handle"></div>
<input type="range" min="0" max="100" value="34" aria-label="拖动调整左右两幅画面的分界"></figure>
<footer><span>拖动分界线比较同一视角。画面来自三维预览，游戏内光照会有差异。</span><a id="go">从这里走一走 ↗</a></footer>
<script>const data=@@DATA@@;
const byId=x=>document.getElementById(x),select=byId('room'),range=document.querySelector('input'),tabs=[...document.querySelectorAll('#buttons button')];
let k=0;
data.forEach(([name],i)=>select.add(new Option(String(i+1).padStart(2,'0')+'　'+name,i)));
function split(){
 const v=+range.value;
 byId('stage').style.setProperty('--cut',v+'%');
 byId('left').hidden=v<13;byId('right').hidden=v>87;byId('handle').hidden=v===0||v===100;
 for(const b of document.querySelectorAll('[data-pos]'))b.setAttribute('aria-pressed',+b.dataset.pos===v);
}
function display(){
 const [name,title,views]=data[+select.value];
 const [newSrc,oldSrc,link]=views[k];
 byId('heading').textContent=name+'　'+title;
 byId('fresh').src=newSrc;byId('old').src=oldSrc;byId('go').href=link;
 tabs.forEach((tab,i)=>tab.setAttribute('aria-pressed',i===k));split();
}
range.oninput=split;select.onchange=display;
tabs.forEach((tab,i)=>tab.onclick=()=>{k=i;display()});
document.querySelectorAll('[data-pos]').forEach(b=>b.onclick=()=>{range.value=b.dataset.pos;split()});
function jump(){const n=Number(location.hash.slice(1));if(n>0&&n<=14)select.value=n-1;display()}
window.onhashchange=jump;jump();
</script></html>"""

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('before','after','target'):p.add_argument(name,type=Path)
    args=p.parse_args()
    build(args.before,args.after,args.target)
