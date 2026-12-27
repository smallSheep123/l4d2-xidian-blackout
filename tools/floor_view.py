"""Build dist/楼层核查.html from the three campus survey notes. No third-party dependencies."""
import html
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SECTIONS = (
    ("entrances","入校实景","校门与广场"),
    ("network","网安大楼","网安大楼"),
    ("cafes","三处餐厅","海棠、竹园、丁香"),
    ("grounds","操场实景","两处操场"),
    ("venues", "场馆核实", "远望谷与终南"),
    ("residence", "宿舍楼核实", "学生公寓"),
    ("ht18","海棠18资料","海棠 18 号楼"),
    ("lectureplans","大教室","阶梯教室"),
    ("teaching", "教学生活楼核实", "教学与生活"),
    ("lecture","教室重做参考","教室与实拍"),
    ("shops","综合楼与餐饮","两综及取件点"),
    ("meals","食堂实景","餐厅与窗口"),
)
INLINE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)|\*\*(.+?)\*\*|\x60([^\x60]+)\x60")


def inline(line):
    """Only support the links, bold text and code spans used by the survey notes."""
    def replacement(match):
        label, url, bold, code = match.groups()
        if bold:
            return f"<strong>{bold}</strong>"
        if code:
            return f"<code>{code}</code>"
        if not url.startswith(("https://", "http://")):
            if not (DOCS / html.unescape(url).split("#",1)[0].split("?",1)[0]).is_file():
                raise ValueError(f"Missing document: {url}")
            url = url.removeprefix("../dist/") if url.startswith("../dist/") else "../docs/" + url
        return f'<a href="{url}" target="_blank" rel="noopener">{label}</a>'
    return INLINE.sub(replacement, html.escape(line))


def table(rows):
    cols = [s.strip() for s in rows[0].strip("|").split("|")]
    yield f'<table class="c{len(cols)}"><thead><tr>'
    for col in cols:
        yield f'<th scope="col">{inline(col)}</th>'
    yield "</tr></thead><tbody>"
    for row in rows[2:]:
        fields = row.strip("|").split("|")
        if len(fields) != len(cols):
            raise ValueError(f"Invalid table row: {row}")
        yield "<tr>"
        for i, field in enumerate(fields):
            if i == 0:
                yield f'<th scope="row">{inline(field.strip())}</th>'
            else:
                yield f'<td data-title="{html.escape(cols[i])}">{inline(field.strip())}</td>'
        yield "</tr>"
    yield "</tbody></table>"


def render(blocks, anchor, headings):
    for block in blocks:
        if block.startswith("## "):
            title = block[3:]
            section_id = f"{anchor}-{len(headings)+1}"
            headings.append((section_id, title))
            yield f'<h3 id="{section_id}">{inline(title)}</h3>'
        elif block.startswith("|"):
            yield from table(block.splitlines())
        elif re.match(r"^(?:- |\d+\. )", block):
            tag = "ul" if block.startswith("- ") else "ol"
            yield f"<{tag}>"
            for line in block.splitlines():
                item = re.sub(r"^(?:- |\d+\. )", "", line)
                yield f"<li>{inline(item)}</li>"
            yield f"</{tag}>"
        else:
            yield f"<p>{inline(block)}</p>"


# Draw a single footprint for the annex. The relative positions of its rooms are unknown.
DIAGRAM = """
<figure>
<svg viewBox="0 0 440 294" role="img" aria-labelledby="planTitle planDesc">
<title id="planTitle">东南场馆方位</title>
<desc id="planDesc">由北向南为远望谷主馆、含校博物馆和训练厅的远望谷副馆及终南游泳馆。副馆内部未分区。</desc>
<defs>
  <pattern id="grid" width="16" height="16" patternUnits="userSpaceOnUse">
    <path d="M0 16 V0 H16" fill="none" stroke="#456563" stroke-width="0.7"/>
  </pattern>
  <pattern id="roof" width="16" height="60" patternUnits="userSpaceOnUse">
    <rect width="16" height="60" fill="#755733"/><rect x="3" width="6" height="60" fill="#b18b55"/>
  </pattern>
</defs>
<rect width="440" height="294" fill="#183d3f"/><rect width="440" height="294" fill="url(#grid)"/>
<path d="M28 50V252 M20 49L28 27L36 49L28 43Z" stroke="#b8d3c9" fill="#e5efe5"/>
<g text-anchor="middle" font-size="13" fill="#e5efe5"><text x="28" y="20">北</text><text x="28" y="273">南</text></g>
<g stroke="#edcb87" fill="none">
  <path d="M76 97V144H194V97" fill="#795d37"/>
  <circle cx="135" cy="77" r="60" fill="#987343"/>
  <circle cx="135" cy="77" r="51"/><circle cx="135" cy="77" r="45"/>
  <circle cx="135" cy="77" r="37"/><circle cx="135" cy="77" r="12" fill="#5c4d37"/>
  <rect x="68" y="144" width="134" height="55" fill="url(#roof)"/>
</g>
<g stroke="#a6dce4">
  <rect x="68" y="220" width="134" height="56" fill="#346d80"/>
  <path d="M74 228H196 M74 238H196 M74 248H196 M74 258H196 M74 268H196" opacity=".5"/>
</g>
<path d="M195 77H229 M202 172H229 M202 248H229" stroke="#f6eacf"/>
<g fill="#fff9e9" font-size="19" font-weight="bold">
  <text x="240" y="73">远望谷主馆</text><text x="240" y="167">远望谷副馆</text><text x="240" y="255">终南游泳馆</text>
</g>
<g fill="#bcdcd4" font-size="15"><text x="240" y="95">圆形比赛馆</text><text x="240" y="190">含校博物馆和训练厅</text></g>
</svg>
<figcaption>方位示意 · 未按比例绘制，副馆内部位置待核</figcaption>
</figure>
"""

PAGE = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>长安校区楼层核查 · 西电失联</title>
<style>
*{box-sizing:border-box}
:root{--ink:#183638;--dim:#506967;--accent:#006e6d;--rule:#c8d5cd;--paper:#f8f8f2}
body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.85 "Microsoft YaHei UI","PingFang SC",sans-serif}
a{color:var(--accent);text-decoration-color:#91b8af;text-underline-offset:.21em;text-decoration-thickness:1px}
a:hover,a:focus-visible{color:#984b17;text-decoration-color:currentColor}
a:focus-visible{outline:2px solid #cf8936;outline-offset:4px}
header{background:#102f32;color:#faf6e8}
.frame{max-width:1310px;padding:0 clamp(18px,4vw,54px);margin:auto}
.top,.lead,.links{display:flex;align-items:center}
.top{justify-content:space-between;gap:10px;padding:18px 0;border-bottom:1px solid #3a5556}
.top b{font-size:18px;letter-spacing:.24em}
.top span{margin-left:16px;color:#a4c6bf;letter-spacing:.14em;font:13px Consolas,monospace}
.links{gap:20px}
header a{color:#d3eee8;font-size:14px;text-decoration:none}
header a:hover,header a:focus-visible{color:white;text-decoration:underline}
header .preview{background:#f2c477;color:#172f32;font-weight:700;padding:6px 14px;border-radius:3px}
header .preview:hover,header .preview:focus-visible{color:#183638;background:#ffe1a8}
.lead{gap:6%;padding:34px 0 30px}
h1{font-size:clamp(27px,3.6vw,46px);line-height:1.28;margin:8px 0 17px;letter-spacing:.035em}
.kicker{color:#f2c477;font-size:14px;letter-spacing:.15em}
.lead p{line-height:1.9;color:#c5dbd5;max-width:32em;margin:0}
figure{margin:0 0 0 auto;flex:0 0 37%;max-width:440px}
svg{width:100%;display:block;border:1px solid #466364}
figcaption{font-size:13px;color:#bbd1c8;text-align:center;margin-top:7px}
.layout{display:grid;grid-template-columns:205px minmax(0,1fr);gap:clamp(26px,4vw,60px);align-items:start}
nav{position:sticky;top:0;padding:32px 0;max-height:100vh;overflow:auto;font-size:14px}
nav a{color:var(--dim);text-decoration:none;display:block;line-height:1.6;padding:4px 0}
nav .group{border-top:1px solid var(--rule);padding:11px 0 4px;color:var(--ink);font-weight:700;font-size:16px}
nav .group:not(:first-child){margin-top:18px}
nav span,.index{font-family:Consolas,monospace;color:#95632e;margin-right:11px}
article{padding:34px 0;border-bottom:1px solid var(--rule)}
h2,h3{line-height:1.45;text-wrap:pretty}
h2{margin:0 0 18px;font-size:clamp(21px,2.3vw,29px)}
h3{margin:34px 0 12px;font-size:20px;scroll-margin-top:16px;border-left:4px solid #ce9447;padding-left:12px}
p,ol,ul{margin:12px 0}
ol,ul{padding-left:1.6em}
li{margin-bottom:.6em}li::marker{color:#986522;font-weight:bold}
code{font-size:.93em;background:#e4ece8;padding:2px 4px;border-radius:3px}
table{border-spacing:0;font-size:15px;width:100%;line-height:1.78;margin:20px 0;table-layout:fixed}
td,th{text-align:left;vertical-align:top;padding:14px 12px;overflow-wrap:anywhere;border-bottom:1px solid var(--rule)}
thead th{background:#244b4b;color:#f8f8f2;vertical-align:middle;font-weight:600;padding:10px 12px}
thead th:first-child{width:17%}
.c2 thead th:first-child{width:13%}
.c4 thead th:first-child{width:13%}
.c4 thead th:nth-child(2){width:20%}
.c4 thead th:nth-child(3){width:44%}
tr:nth-child(odd){background:#fff}tr:nth-child(even){background:#edf2ed}
footer{font-size:14px;padding:26px 0 42px;color:var(--dim);display:flex;justify-content:space-between;gap:15px}
@media (max-width:1040px){
 .layout{display:block}
 nav{display:flex;flex-wrap:wrap;gap:12px 26px;position:static;padding:15px 0;border-bottom:1px solid var(--rule)}
 nav a:not(.group){display:none}
 nav .group,nav .group:not(:first-child){padding:0;margin:0;border:none;font-size:15px}
 .lead{gap:4%}figure{flex-basis:43%}
}
@media (max-width:760px){
 .lead{display:block;padding:25px 0 20px}figure{margin:20px auto 0}
 .lead p{font-size:15px}.top span{display:none}.top b{font-size:16px;letter-spacing:.08em}
 .links{gap:12px}header a{font-size:13px}header .preview{padding:6px 9px}
 nav{gap:7px 14px}nav span{margin-right:4px}nav .group,nav .group:not(:first-child){font-size:14px}
 article{padding:24px 0}h3{margin:28px 0 13px;font-size:18px}
 table,tbody,tr,th,td{display:block}
 thead{position:absolute;clip-path:inset(50%);height:1px;width:1px;overflow:hidden}
 tr{margin-bottom:14px;border:1px solid var(--rule)}
 tbody th{background:#dce7df;font-size:16px}
 th,td{padding:9px 13px;border:0}
 td:last-child{padding-bottom:14px}
 td:before{display:block;content:attr(data-title);color:#526b63;font-size:13px;font-weight:700}
}
@media print{
 .layout{display:block}.top,nav,footer{display:none}header{background:white}
 h1,.kicker,.lead p,figcaption{color:#183638}body{font-size:11pt}
 h2,h3{break-after:avoid}tr,figure{break-inside:avoid}table{font-size:10pt}
 thead th{color:var(--ink)}
}
</style>
</head>
<body>
<header id="top"><div class="frame">
<div class="top"><b>西电失联<span>XD SIGNAL</span></b>
<div class="links"><a href="校区核对.html">校区核对图</a><a class="preview" href="preview.html#view-66">进入场馆预览 ↗</a></div></div>
<div class="lead"><div><div class="kicker">西安电子科技大学 · 长安校区</div>
<h1>楼层与空间核查</h1>
<p>校博物馆在远望谷副馆内，往南是终南游泳馆。</p>
<p>下文分开记录实楼层数、已知用途与游戏开放范围。点开资料链接可查看铭牌、航拍和校方说明。</p>
</div>__PLAN__</div>
</div></header>
<div class="frame layout"><nav aria-label="楼栋目录">__NAV__</nav>
<main>__NOTES__<footer><span>西电失联 · 建筑核查记录</span><a href="#top">回到页首 ↑</a></footer></main></div>
</body></html>
"""


def write():
    nav, notes = [], []
    for n, (anchor, filename, label) in enumerate(SECTIONS, 1):
        text = (DOCS / f"{filename}.md").read_text(encoding="utf-8-sig")
        title, *blocks = re.split(r"\n\s*\n", text.strip())
        headings = []
        content = "\n".join(render(blocks, anchor, headings))
        nav.append(f'<a class="group" href="#{anchor}"><span>{n:02}</span>{label}</a>')
        nav.extend(f'<a href="#{key}">{inline(heading)}</a>' for key, heading in headings)
        notes.append(f'<article id="{anchor}"><h2><span class="index">{n:02}</span>'
                     f'{inline(title.removeprefix("# "))}</h2>{content}</article>')
    page = (PAGE.replace("__PLAN__", DIAGRAM).replace("__NAV__", "\n".join(nav))
            .replace("__NOTES__", "\n".join(notes)))
    path = ROOT / "dist" / "楼层核查.html"
    path.parent.mkdir(exist_ok=True)
    path.write_text(page, encoding="utf-8")
    print(path.name, len(notes), "sections,", page.count("<table"), "tables,",
          page.count('target="_blank"'), "references")


if __name__ == "__main__":
    write()
