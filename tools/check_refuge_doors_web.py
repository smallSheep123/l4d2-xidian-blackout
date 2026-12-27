"""Exercise the preview's checkpoint leaves, locks and handoffs.

Pass a trial directory for a Node run using Mesh.prepare and the live JS
collision loop, or an assembled HTML file for an in-browser release check.
The offline run has no renderer or input devices. It uses the serialized
mesh data, player movement, real interaction handlers and async enter().
"""
import argparse
import gzip
import json
from pathlib import Path
import pickle
import struct
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
JS=ROOT/'src'/'xdu'

CHECK=r"""async()=>{
 const result={leaves:0,blocked:0,transfers:0,campus:0,rescue:0,walks:0,reopened:0};
 const assert=(ok,why)=>{if(!ok)throw Error(JSON.stringify([mode,why,player.at,interact?.label]));};
 const aim=(p,q)=>{teleport(p,ang(p,q),0);logic(0);};
 const use=()=>{logic(0);assert(interact?.key==="E","no use");interact.act();};
 const tick=(d,n)=>{for(let k=0;k<n;k++){d.tick(.01);drive(.01);logic(.01);}};
 const testPort=d=>{
   const [u,v]=d.axis(0),z=d.room[4];
   return (dist,off=0)=>[d.x+u*(26.56+off)+v*dist,d.y+v*(26.56+off)-u*dist,z];
 };
 const moving=d=>{
   const m=view.movers.hinges[d.id];
   assert(m&&Math.abs(m[0]-d.x)<.01&&Math.abs(m[1]-d.y)<.01,"pivot");
   const [x,y]=d.axis(0),[a,b]=d.axis(d.angle);
   assert(Math.hypot(x*m[2]-y*m[3]-a,y*m[2]+x*m[3]-b)<.001,"hull/mesh angle");
   assert(d.meets(d.x+39*a,d.y+39*b,.1),"slab missing");
   assert(d.meets(d.x+44*a+5*b,d.y+44*b-5*a,.1),"handle missing");
 };
 await enter(1);
 for(const row of db.route){
   const n=row.index;
   paused=true;keys.clear();
   assert(mode===n,"unexpected level");
   const red=grids[0].checkpointDoors;
   result.campus+=campusDoors.length;
   result.rescue+=grids[0].rescueDoors.length;
   assert(red.length===1+(n!==1&&n!==15),"wrong number of leaves");
   for(const d of red){
     const p=testPort(d),outside=p(-88*d.side),door=p(0);
     assert(!campusDoors.includes(d)&&allHinges.includes(d),"door registration");
     assert(view.extra.info.parts.some(q=>q[7]===d.id&&q[5]>0),"missing mesh");
     assert(d.home===Math.PI/2&&ground(...door).clear,"open threshold");
     moving(d);
     // An open leaf must not retain an old closed collider. After moving
     // to the shut pose the former open-side space must be free instead.
     aim(outside,door);d.toggle();tick(d,21);moving(d);
     assert(d.angle>0&&d.angle<Math.PI/2,"no swing");
     tick(d,36);
     assert(!busy&&mode===n&&!d.pending&&d.angle===0,"exterior advance");
     assert(!ground(...door).clear,"shut threshold leaked");
     assert(!d.meets(...p(d.side*41,-26.56).slice(0,2),2),"stale open hull");
     aim(p(30*d.side),door);use();tick(d,100);
     assert(d.angle===0&&!d.pending&&!busy,"obstructed opening jammed");
     aim(outside,door);
     assert(d.usable(),"door cannot be reopened from outside");
     use();tick(d,60);
     assert(d.angle===d.home&&ground(...door).clear,"failed to reopen");
     result.reopened++;
     aim(door,outside);d.toggle();tick(d,110);
     assert(d.angle===d.home&&!busy,"crushed player");
     for(const dir of [1,-1]){
       aim(p(-85*dir),door);
       keys.add("KeyW");tick(d,76);keys.clear();
       assert(dist(player.at,p(82*dir))<11,"walking through leaf");
       result.walks++;
     }
     if(!d.entry){
       aim(p(-89),door);d.toggle();tick(d,60);
       assert(d.angle===0&&mode===n&&!busy,"reverse transfer");
       use();tick(d,60);assert(d.angle===d.home,"exit stuck");
     }
     result.leaves++;
   }
   if(n===15){assert(!refugeDoor,"finale has handoff");break;}
   const d=refugeDoor,p=testPort(d);
   assert(d&&d.entry,"missing destination red door");
   if(phase()){
     aim(p(92),p(0));d.toggle();tick(d,60);
     assert(!d.pending&&d.angle===0&&mode===n&&!busy,"objective bypass");
     use();tick(d,60);
     assert(d.angle===d.home,"pending objective trapped player");
     result.blocked++;
   }
   // Complete only the fixture's objective state; objective range and
   // input tests live in check_live_pin_web. Do not teleport a door open.
   if(n===14)collected.toy=true;
   for(let k=0;phase()&&k<8;k++)advance();
   assert(d.ready(),"completed objectives still locked");
   if(chapter.access){
     shiftItem("xd_lane_gate",false);
     assert(!d.ready(),"closed gate ignored");
     shiftItem("xd_lane_gate");
   }
   const [l,b,r,t,base,roof]=d.room;
   for(const at of [[l-2,(b+t)/2,base],[r+2,(b+t)/2,base],
                     [(l+r)/2,b-2,base],[(l+r)/2,t+2,base],
                     [(l+r)/2,(b+t)/2,roof],p(0)]){
      player.at=at;logic(0);
      assert(!d.inside()&&!interact?.label.includes("下一章"),"wall or upper floor bypass");
   }
   // A transfer is a request to close, not a flag granted by any past
   // crossing. Stepping into the swing or leaving must cancel it.
   for(const frames of [2,5]){
     aim(p(90),p(0));use();tick(d,frames);
     assert(d.pending&&d.angle>0&&mode===n,"early handoff");
     player.at=p(30);
     // First stand just ahead of the moving handle, then simulate a
     // camera placement inside its previous pose. Neither may trap us.
     assert(d.meets(...player.at.slice(0,2),bodyRadius)===(frames===5),"wrong sweep fixture");
     tick(d,90);
     assert(!d.pending&&d.angle===d.home&&mode===n&&!busy,"pinch did not cancel");
   }
   aim(p(90),p(0));use();tick(d,5);
   player.at=p(-90);tick(d,80);
   assert(!d.pending&&d.angle===d.home&&mode===n&&!busy,"left room during close");
   jumpTo();
   assert(!d.inside()&&dist(player.at,p(-136))<18,"G skipped threshold");
   player.yaw=ang(player.at,p(0));keys.add("KeyW");tick(d,103);keys.clear();
   assert(d.inside(),"cannot walk in from G");
   if(n%2===0)aim(p(96),p(0)); // An inside bookmark must also work.
   logic(0);assert(interact?.label.includes("下一章"),"missing handoff prompt");
   use();tick(d,34);
   assert(d.pending&&mode===n&&!busy&&d.angle>0,"transition before seal");
   for(let j=0;j<30&&!busy&&mode===n;j++)tick(d,1);
   assert(d.angle===0&&!d.pending,"did not close");
   for(let k=0;k<400&&busy;k++)await new Promise(resolve=>setTimeout(resolve,25));
   assert(mode===db.route[row.number].index&&!busy,"no transfer");
   result.transfers++;
 }
 assert(result.leaves===24&&result.transfers===12&&result.blocked===8,"coverage");
 return result;
}"""


def offline(trials):
    sys.path.insert(0,str(ROOT/'src'))
    from xdu import chapters,visit
    keys,_=visit.textures()
    data=[]
    for i in chapters.IDS:
        s=pickle.loads((trials/f'xd_signal{i}.pkl').read_bytes())
        stream=gzip.decompress(visit.Mesh(keys).prepare(s,True).bytes())
        vf,ni,n=struct.unpack_from('<III',stream)
        ptr=12+4*(vf+ni)
        meta=json.loads(stream[ptr:ptr+n])
        data.append([visit.overlay(s),{k:meta[k] for k in
                     ('parts','collide','wcDoors','campusDoors','rescueDoors','checkpointDoors')}])
    # Stub DOM and overlay transport only. The original JS supplies movement,
    # hinge animation, hit testing, mission state, prompts and transition.
    code="""
    const ui=new Map();
    function el(){return {dataset:{},style:{removeProperty(){}},setAttribute(){},
      classList:{add(){},contains(){return false},remove(){},toggle(){}},replaceChildren(){}};}
    const document={body:el(),createElement:el,createTextNode:el,
      getElementById(id){if(!ui.has(id))ui.set(id,el());return ui.get(id);}};
    const ZERO=[0,0,0];
    const data="""+visit.compact(data)+""";
    const db={route:data.map(q=>q[0])};
    """
    code+=(JS/'renderer.js').read_text('utf8').split('function bytes(')[0]
    code+=(JS/'walk.js').read_text('utf8').split('const amber=')[0]
    code+="""
    view={async overlay(n){this.extra={info:data[routeByIndex.get(n).number-1][1],cans:Array.from({length:13},()=>[])};return true;}};
    ("""+CHECK+""")().then(result=>{clearTimeout(prompt.handle);console.log(JSON.stringify(result));})
    .catch(error=>{console.error(error);process.exit(1);});
    """
    subprocess.run(['node','-'],input=code,encoding='utf8',check=True)


def browser(page):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='msedge',headless=True,args=['--enable-unsafe-swiftshader'])
        tab=b.new_page(viewport={'width':760,'height':490})
        errors=[]
        tab.on('pageerror',lambda e:errors.append(str(e)))
        tab.goto(page.resolve().as_uri()+'#1',timeout=85000)
        tab.wait_for_function('typeof ready!=="undefined" && ready&&!busy',timeout=85000)
        print(tab.evaluate(CHECK))
        assert not errors,errors
        b.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path,nargs='?',default=ROOT/'build'/'trial94')
    source=parser.parse_args().source
    (offline if source.is_dir() else browser)(source)
