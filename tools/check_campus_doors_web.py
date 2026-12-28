"""Read the packaged WebGL chapters. Exercise each interactive campus leaf
at its own position, with the preview's collision and occlusion functions.
This is not a test of Steam or Source AI.
"""
import argparse,json
from pathlib import Path
from playwright.sync_api import sync_playwright

CHECK=r"""async(n)=>{
 if(mode!==n)await enter(n);
 paused=true;player.fly=false;
 let failures=[],open=0,closed=0,visible=0,moved=0;
 const fail=(door,reason)=>failures.push([door.id,reason]);
 const state=(d,a)=>{
   d.angle=d.to=a;
   view.movers.hinges[d.id]=d.transform();
 };
 for(const d of campusDoors){
    const orig=d.home;
    if(orig)open++;else closed++;
    if(!view.extra.info.parts.some(p=>p[7]===d.id && p[5]>0))fail(d,'unrendered');
    const [u,v]=d.axis(0),t=d.width*.52;
    const x=d.x+u*t,y=d.y+v*t;
    state(d,0);
    if(ground(x,y,d.z,18,72,16).clear)fail(d,'absent closed slab');
    let stand=null;
    for(const dir of [-d.side,d.side]){
       for(const dist of [66,52,34,24]){
          const tries=[0,-6,6,-10,10,16];
          for(const du of tries){
             const X=x+dir*dist*v+u*du,Y=y-dir*dist*u+v*du;
             const a=ground(X,Y,d.z,18,72,16);
             if(!a.clear||Math.abs(a.floor-d.z)>18)continue;
             player.at=[X,Y,a.floor];player.yaw=Math.atan2(y-Y,x-X);player.pitch=0;
             if(d.usable()){
                stand=player.at;
                break;
             }
          }
          if(stand)break;
       }
       if(stand)break;
    }
    if(!stand)fail(d,'no handle in reach');else visible++;
    // Clear the swept side if the room only allows a pull, then close
    // through an occupied threshold to check the anti-crush behaviour.
    player.at=[x-v*90*d.side,y+u*90*d.side,d.z];
    d.toggle();
    for(let k=0;k<60;k++)d.tick(.01);
    const m=view.movers.hinges[d.id];
    if(d.angle!==Math.PI/2 || Math.abs(m[3]+d.side)>.01)fail(d,'wrong swing');
    else moved++;
    if(!ground(x,y,d.z,18,72,16).clear)fail(d,'threshold still blocked');
    player.at=[x,y,d.z];
    d.toggle();
    for(let k=0;k<120;k++)d.tick(.01);
    if(d.angle!==Math.PI/2)fail(d,'crush');
    state(d,orig);
 }
 return {n,open,closed,visible,moved,failures};
}"""

def run(path):
    errors=[]
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='msedge',headless=True,args=['--enable-unsafe-swiftshader'])
        page=b.new_page(viewport={'width':768,'height':484})
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(path.resolve().as_uri()+'#1',timeout=85000)
        page.wait_for_function("typeof ready!=='undefined'&&ready&&mode===1",timeout=85000)
        rows=[]
        for n in page.evaluate("db.route.map(ch=>ch.index)"):
            row=page.evaluate(CHECK,n)
            rows.append(row)
            print(json.dumps(row),flush=True)
        assert not errors,errors
        b.close()
    assert not any(r['failures'] for r in rows)
    print('Campus doors',sum(r['moved'] for r in rows),'OK')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('page',type=Path)
    run(cli.parse_args().page)

