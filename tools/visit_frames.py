"""Render the images of visit.html with the offline viewer in a single tab."""
import os,base64,re,subprocess,json,sys
from pathlib import Path
from tempfile import TemporaryDirectory

out=Path('build/preview-tests')
out.mkdir(parents=True,exist_ok=True)
want=sorted({int(k) for k in re.findall(r"^\((\d+),'",Path('tools/visit.py').read_text('utf8'),re.M)})
if len(sys.argv)>1:want=[int(k) for k in sys.argv[1:]]
p=Path('dist/preview.html')
src=p.read_text('utf8')
pat='  render();\n  $("load").hidden=true;'
assert pat in src
code="""
    canvas.width=840;canvas.height=478;
    for(const id of """+json.dumps(want)+"""){
      teleport(id-1);
      render();
      const data=canvas.toDataURL('image/png').split(',')[1];
      for(let i=0;i<data.length;i+=24576)console.log("CAPTUREIMG "+id+" "+data.slice(i,i+24576));
    }
"""
chrome=next((Path(os.environ['LOCALAPPDATA'])/'ms-playwright').glob('chromium_headless_shell-*/chrome-headless-shell-win64/chrome-headless-shell.exe'))
with TemporaryDirectory(dir=out) as name:
    html=Path(name).resolve()/'views.html'
    html.write_text(src.replace(pat,code+pat),'utf8')
    check=subprocess.run([chrome,'--headless','--enable-unsafe-swiftshader','--use-angle=swiftshader','--window-size=840,478',
          '--virtual-time-budget=30000',f'--screenshot={html.parent}/check.png',html.as_uri()+'?campus=1'],creationflags=subprocess.CREATE_NO_WINDOW,capture_output=True,timeout=420)
    check.check_returncode()
    frames={}
    for match in re.finditer(rb'CAPTUREIMG (\d+) ([A-Za-z0-9+/=]+)',check.stderr):
        frames.setdefault(int(match[1]),[]).append(match[2])
    assert len(want)==len(frames),(len(frames),check.stderr[-320:])
    for n,chunks in frames.items():
        pic=base64.b64decode(b''.join(chunks))
        assert pic[:4]==b'\x89PNG' and pic[-8:-4]==b'IEND',(n,len(pic))
        (out/('spawn.png' if n==1 else f'{n}.png')).write_bytes(pic)
    print('Saved',len(want),'offline previews')
