"""Join source notes to the exact campaign goals and measured edges."""
import sys, json, html, collections
from pathlib import Path
from urllib.parse import urlparse
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
import campus,campaign

def read(file):
    return json.loads((root/file).read_text('utf-8-sig'))

notes=[r for name in ('13','2','4') for r in read(f'docs/stops{name}.json')]
assert sorted(r['id'] for r in notes)==list(range(1,73))
by={r['id']:r for r in notes}
basis=collections.Counter(r['basis'] for r in notes)
goals=[g for st in campus.make(0).route for g in st['goals']]
legs=read('dist/streets.json')['legs']
assert len(goals)==72 and len(legs)==80
esc=html.escape
header="""<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>西电 · 失联 ｜ 逐站核查</title><style>
*{box-sizing:border-box}body{font:16px/1.65 "Microsoft YaHei UI",sans-serif;color:#e5eeea;background:#101b20;max-width:1220px;padding:0 4vw 7vh;margin:auto}
header{padding:48px 0 20px}small{font:14px/1.6 Consolas,monospace;color:#97cbbe;letter-spacing:1px}h1{font-size:clamp(28px,4vw,50px);margin:.15em 0;letter-spacing:.03em}p{margin:8px 0;color:#c3d0d1}a{color:#ffc98b;text-decoration:none}a:hover{text-decoration:underline}
header a{display:inline-block;margin-right:22px}nav,article{display:flex;flex-wrap:wrap;align-items:center;gap:12px}nav{background:#101b20f8;position:sticky;top:0;padding:14px 0;z-index:2;border-bottom:1px solid #66777a}input,select{font:inherit;padding:8px 12px;border:1px solid #416164;border-radius:4px;color:inherit;background:#213237}input{flex:1;min-width:130px}
article{padding:23px 0;gap:20px;align-items:flex-start;border-bottom:1px solid #2d4247;scroll-margin-top:120px}article:target{background:#193036}section{flex:1;min-width:200px}h2{font-size:21px;margin:0;display:inline}b{font-size:13px;color:#a0ddce;border:1px solid;padding:2px 7px;border-radius:3px;white-space:nowrap;margin-left:12px;vertical-align:3px}.c{color:#efb68d}.dim{color:#9bb0b7;font-size:14px}.id{font:22px Consolas;color:#b2d9ce;width:60px;padding-top:5px}aside{width:135px;text-align:right}aside a{display:block;margin-bottom:8px}output{color:#9fc7c3;font-size:14px}summary{cursor:pointer}details{margin:14px 0;color:#b8c6cb}footer{margin:28px auto;color:#93a5aa}[hidden]{display:none!important}
@media(max-width:700px){nav{position:static;gap:6px}article{gap:8px}aside{display:flex;gap:18px;width:100%;margin-left:0}aside a{margin-bottom:0}section{min-width:100%}.id{width:auto}h2{font-size:18px}input{flex-basis:100%}}
</style><header><small>西电 · 失联　/　0.8.0　　长安校区</small><h1>四章路线，逐站核查</h1>
<p>72 个任务点和 8 段换章、撤离衔接。每个条目说明资料能确认到哪一步。进入预览后可自由查看，返回本页即可换站。</p>
<a href="逐栋核查.html">逐栋核查</a><a href="校区核对.html">叠看校区底图</a><a href="楼层核查.html">查楼层与房型</a><a href="道路阻挡.html">看街道布置</a><a href="ingame.html">游戏实拍</a><a href="visit.html">场景相册</a>
<details><summary>如何区分已查到的事实和游戏设计</summary><p>名称已证仅指场所或用途有出处。位置参考依据地图中的相对位置。实景参考表示有照片、平面图或现场描述作为部分依据。待核表示仍缺关键资料。战役虚构包括为战斗设置的桥隧、路障、任务设施。房间陈设、灾后状态、障碍物及怪物路线均有创作。</p>
<p>每段接近距离按游戏导航网格中心和边界估计，39.37 HU 折算 1 游戏米，与现实步行距离无关。可直达表示水平投影能沿相连导航边穿过，仍可能有高差或需要开门。</p></details></header>"""
out=[header,'<nav><input id="q" type="search" placeholder="搜索地点、用途或依据" aria-label="搜索"><select id="chapter" aria-label="章节"><option value="">全部章节</option>']
for c,n in enumerate(campaign.CHAPTERS,1):out.append(f'<option value="{c}">{c}　{n}</option>')
out.append('</select><select id="basis" aria-label="核查情况"><option value="">所有依据</option>')
for n,count in list(basis.items())+[('战役衔接',8)]:out.append(f'<option value="{n}">{n}　{count}</option>')
out.append('</select><output id="count" aria-live="polite"></output></nav><main>')
for i,leg in enumerate(legs):
    c,k=divmod(i,20)
    idx=c*18+k+1
    assert leg['id']==f'{c+1}.{k+1:02d}'
    dest=leg['finish']
    if k<18:
        goal=goals[idx-1]
        assert tuple(goal['pos'])==tuple(leg['finish_hu']),(goal,leg)
        r=by[idx]
        tag=r['basis']
        dest=esc(goal['label'])
        link=f'<a target="walk" href="preview.html#goal-{idx}">到此预览 ↗</a>'
        url=r.get('url')
        if url:
            assert urlparse(url).scheme in ['https','http']
            link+=f'<a target="_blank" rel="noopener" title="{esc(urlparse(url).netloc)}" href="{esc(url)}">查原始资料 ↗</a>'
        fact=esc(r['fact'])
        prefix=f"第 {idx:02d} 站　{goal['kind']}"
    else:
        tag='战役衔接'
        prefix='换章' if c<3 else '撤离'
        fact='为换章设置的避难空间和出入口。' if c<3 else '终章收集汽油、加油及接应区域，按战斗流程设置。'
        link='<a href="道路阻挡.html">查看布置 ↗</a>'
    tone='c' if tag in ('待核','战役虚构','战役衔接') else ''
    turn='可直达' if leg['direct_xy'] else '需要转向'
    length=leg['nav_hu']/39.37
    out.append(f"""<article id="leg-{leg['id']}" data-ch="{c+1}" data-tag="{tag}">
    <a class="id" href="#leg-{leg['id']}">{leg['id']}</a><section><small>{campaign.CHAPTERS[c]}　/　{prefix}</small><br>
    <h2>{dest}</h2><b class="{tone}">{tag}</b><p>{fact}</p><div class="dim">从{esc(leg['start'])}出发　·　约 {length:.0f} 游戏米　·　{turn}</div></section><aside>{link}</aside></article>""")
out.append("""</main><footer>点击编号可定位条目。网页预览使用简化模型，实机对照请看游戏截图。</footer>
<script>
const $=n=>document.getElementById(n),rows=Array.from(document.querySelectorAll('article'));
function filter(){let n=0,word=$('q').value.toLowerCase().replace(/\s+/g,'');
for(const r of rows){const show=(!$('chapter').value||r.dataset.ch===$('chapter').value)&&(!$('basis').value||r.dataset.tag===$('basis').value)&&r.textContent.toLowerCase().replace(/\s+/g,'').includes(word);r.hidden=!show;if(show)n++;}
$('count').textContent=n+' / '+rows.length+' 段';}
for(const k of ['chapter','q','basis'])$(k).addEventListener('input',filter); filter();
</script></html>""")
(root/'dist/逐站核查.html').write_text(''.join(out),'utf8')
print(basis, len({r.get('url') for r in notes if r.get('url')}),'sources')

