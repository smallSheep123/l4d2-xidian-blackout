"""Build a local contact sheet from the selected unmodified playtest stills."""
import json
import argparse
from base64 import b64encode
from pathlib import Path
from urllib.parse import quote

base=Path(__file__).resolve().parents[1]
source=base/'docs'/'验证画面'
output=base/'dist'
template=Path(__file__).with_name("gamestills.html").read_text('utf8')
groups=json.loads((source/'chapters.json').read_text('utf8'))
assert len(groups)==15
cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument('--inline-clips',type=Path,
                 help='Optionally include compact MP4s in the local index for older preview servers.')
args=cli.parse_args()
links={}
images={}
for _,_,_,names in groups:
    for k in names:
        f=source/(k+'.jpg')
        raw=f.read_bytes()
        assert raw.startswith(b'\xff\xd8') and k not in links,k
        links[k]=quote(f.name)
        images[k]='data:image/jpeg;base64,'+b64encode(raw).decode('ascii')
output.mkdir(exist_ok=True,parents=True)
stock=(base/'docs'/'安全屋近景.md').read_text('utf8').split('## 安全屋的武器怎么选')[-1]
stock=[[p.strip() for p in s.strip('|').split('|')[1:]] for s in stock.splitlines() if s.startswith('| ') and s[2:3].isdigit()]
assert len(stock)==14 and all(len(row)==5 for row in stock)
def write(p,root,photos,clips=None):
    def render(data):
        return json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    body=template.replace('@ROOT@',root).replace('@LOADOUT@',render(stock)).replace('@GROUPS@',render(groups)).replace('@IMAGES@',render(photos))
    plan=(base/'docs'/'707套间.svg').read_text('utf8').replace('../dist/preview.html',root+'preview.html')
    body=body.replace('@SUITE@',render(plan))
    for token,filename in [('@MOVIE@','终南馆实录.mp4'),('@DORM@','707实录.mp4'),('@CUT@','钟下实录.mp4')]:
        film=output/filename
        movie=None
        if film.is_file():
            movie=(root+quote(film.name) if root else
                   'data:video/mp4;base64,'+b64encode(film.read_bytes()).decode('ascii'))
        if clips and (clips/filename).is_file():
            raw=(clips/filename).read_bytes()
            assert raw[4:8]==b'ftyp' and len(raw)<12000000,filename
            movie='data:video/mp4;base64,'+b64encode(raw).decode('ascii')
        body=body.replace(token,render(movie))
    q=p.with_suffix('.new')
    q.write_text(body,'utf8')
    q.replace(p)
    print(p.name,len(links),p.stat().st_size)
write(source/'stream.html','../../dist/',links)
write(source/'index.html','../../dist/',links,args.inline_clips)
write(output/'实机巡览.html','',images)

