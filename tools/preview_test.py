"""Local smoke checks for flattened offline preview; run from repository root."""
import os,subprocess,argparse,re,json,math
from pathlib import Path
ap=argparse.ArgumentParser()
ap.add_argument("name",nargs="?",default="sheet",help="sheet, map, spawn, door, route or 1-based location number")
ap.add_argument("page",nargs="?",default="dist/preview.html")
ap.add_argument("--size",default="1344,756")
args=ap.parse_args()
out=Path('build/preview-tests').absolute()
out.mkdir(exist_ok=True)
name=args.name
html=Path(args.page).read_text(encoding="utf8")
data=json.loads(re.search('<script type="application/json" id="world">(.+?)</script>',html)[1])
# The browser also adds one location per power panel and the reserve cabinet.
n=len(data['points'])+7
w,h=map(int,args.size.split(','))
if name=='sheet':
    w,h=1280,212*math.ceil(n/4)
    code="""const c=document.createElement('canvas');
    c.width=1280; c.height=212*Math.ceil(points.length/4);
    c.style='z-index:999;width:1280px;height:'+c.height+'px';
    document.body.append(c); const a=c.getContext('2d');
    canvas.width=640; canvas.height=380;
    a.fillStyle='#14232d'; a.fillRect(0,0,c.width,c.height);
    for(let i=0;i<points.length;i++) {
      teleport(i);render();
      let x=i%4*320, y=Math.floor(i/4)*212;
      a.drawImage(canvas,x,y,320,190); a.font="16px monospace";
      a.fillStyle="white"; a.fillText((i+1)+" "+points[i][0],x+4,y+206);
      if(Math.hypot(eye[0]-points[i][1],eye[1]-points[i][2])>1)
        console.log('offset',i+1,eye[0]-points[i][1],eye[1]-points[i][2]);
    }"""
elif name=='map':
    code='toggleMap();'
elif name=='spawn':
    code=''
elif name=='route':
    code="""if(points.length!==185)throw Error("viewpoint count "+points.length);
    for(let i=0;i<points.length;i++){
      teleport(i);
      const [,x,y,,z=0]=points[i];
      if(Math.hypot(eye[0]-x,eye[1]-y)>5||Math.abs(alt-z)>18) throw Error("offset "+(i+1));
    }
    if(route.length!==72||finale.length!==2)throw Error("expected 72 stops, radio and exit");
    if(!fuel||fuel.need!==6||fuel.hold!==60)throw Error("finale settings");
    if(route.find(g=>g.label.includes("707"))?.radius!==105 ||
       !route.some(g=>g.radius===155) || !route.some(g=>g.radius===290))throw Error("route radii");
    inspectGoal(route[1]);usableDevice();
    if(step!==0)throw Error("visited out of order");
    for(let i=0;i<route.length;i++) {
      const g=currentGoal();
      inspectGoal(g);
      if(Math.hypot(eye[0]-g.pos[0],eye[1]-g.pos[1])>=g.radius||Math.abs(alt-g.pos[2])>=64)
        throw Error("cannot reach stop "+(i+1));
      const savedX=eye[0],savedZ=alt;
      eye[0]=g.pos[0]+g.radius+1;usableDevice();
      if(step!==i)throw Error("outside radius "+(i+1));
      eye[0]=savedX;alt=g.pos[2]+64;usableDevice();
      if(step!==i)throw Error("wrong floor "+(i+1));
      alt=savedZ;usableDevice();
      if(step!==i+1)throw Error("stop did not advance immediately "+(i+1));
    }
    inspectGoal(finale[0]);usableDevice();
    if(selected?.type!=="call"||step!==72)throw Error("radio not ready");
    inspectGoal(finale[1]);usableDevice();
    if(step!==72)throw Error("skipped fuel finale");
    if(gl.getError()!==gl.NO_ERROR) throw Error("webgl");
    console.log("verified",points.length,"viewpoints",route.length,"stops",finale.length,"finale");
    step=0;mapStage=0;teleport(0);
    toggleMap(); $("layers").children[1].click();
    """
elif name=='door':
    code="""if(gates.filter(g=>g.open).length!==1) throw Error("random gate");
    chime=()=>{};
    if(radio){
      teleport(radio.point); usableDevice(); if(selected!==radio) throw Error("optional radio"); activate();
      if(!radio.on || powered || step) throw Error("radio state");
    }
    for(const b of switches.filter(b=>b.type==="power")) {
      teleport(b.point); usableDevice(); if(selected!==b) throw Error("panel "+b.point); activate();
      animateDevices(performance.now(),1); if(b.gate.lift<80) throw Error("gate");
      if(Boolean(reserve.open)!==(powered>=3)) throw Error("reserve trigger "+powered);
    }
    animateDevices(performance.now(),2);
    if(!reserve.open || reserve.lift<85) throw Error("reserve "+reserve.lift);
    console.log("check signals OK", powered, gates.length); teleport(points.length-1);"""
else:
    code='teleport('+str(int(name)-1)+');'
target=out/(name+".html")
pat='  render();\n  $("load").hidden=true;'
assert pat in html
target.write_text(html.replace(pat,'  render();\n  '+code+'\n  render();\n  $("load").hidden=true;'),encoding="utf8")
chrome=next((Path(os.environ['LOCALAPPDATA'])/'ms-playwright').glob('chromium_headless_shell-*/chrome-headless-shell-win64/chrome-headless-shell.exe'))
output=out/(name+".png")
r=subprocess.run([chrome,'--headless','--enable-unsafe-swiftshader','--use-angle=swiftshader',f'--window-size={w},{h}','--virtual-time-budget=30000',f'--screenshot={output}',target.as_uri()],creationflags=subprocess.CREATE_NO_WINDOW,capture_output=True,timeout=180)
print(r.stderr.decode('utf8','replace'))
r.check_returncode()
assert b'Error:' not in r.stderr
if name=='route': assert b'verified' in r.stderr
if name=='door': assert b'check signals OK' in r.stderr
target.unlink()
