"""Exercise the 707 floor using the preview's own hull, movement and E handler.

Run with Python Playwright and Edge, no server or network required.
"""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
WALK = r"""()=>{
 const [a,b,z]=routeByIndex.get(14).tasks.find(t=>t.act==="room").pos;
 // The south-wing suite faces south. Looking down the shared passage,
 // the left bedroom and its WC are east of the suite's centre line.
 const mid=a-272;
 let tested=0,ops=0;
 const check=(ok,...detail)=>{if(!ok)throw new Error(JSON.stringify([detail,player.at,interact?.label]));};
 const sample=(x,y)=>{
   const q=ground(x,y,z,18,72,16);
   check(q.clear&&Math.abs(q.floor-z)<=3,'standing',x-a,y-b,q);
   tested++;
 };
 const walk=(yaw,n)=>{
   player.yaw=yaw;player.pitch=0;keys.add("KeyW");
   for(let i=0;i<n;i++)drive(1/220);
   keys.delete("KeyW");
 };
 const use=(leaf,open,yaw)=>{
   player.yaw=yaw;player.pitch=-.18;logic(0);
   check(interact?.label===(open?"开门":"关门"),'use',leaf.id,open,yaw);
   for(const e of ["keydown","keyup"])window.dispatchEvent(new KeyboardEvent(e,{key:"e",code:"KeyE"}));
   for(let i=0;i<68;i++)leaf.tick(1/100);
   const m=view.movers.hinges[leaf.id];
   const angle=open?Math.PI/2:0, yaw0=stallDoors.includes(leaf)?Math.PI:0;
   const rotation=yaw0-leaf.side*angle;
   check(Math.abs(leaf.angle-angle)<1e-5&&Math.abs(m[2]-Math.cos(rotation))<1e-5&&
         Math.abs(m[3]-Math.sin(rotation))<1e-5,'angle',leaf.angle,m);
   ops++;
 };
 check(stallDoors.length===2,'missing doors');
 const left=campusDoors.find(d=>d.z===z && d.x===a-108 && d.y===b-29 && d.width===56);
 const right=campusDoors.find(d=>d.z===z && d.x===a-438 && d.y===b-29 && d.width===56);
 check(left?.angle===Math.PI/2 && right?.angle===Math.PI/2,'bedroom leaves');
 teleport([right.x+32,b,z],Math.PI);
 use(right,false,Math.atan2(right.y-b,-71));
 teleport([right.x+59,b,z],Math.PI);
 check(!ground(right.x,b,z,18,72,16).clear,'right door closed');
 use(right,true,Math.PI);
 check(ground(right.x,b,z,18,72,16).clear,'right door opened');
 for(const x of [a,a-544])for(const dx of [-14,0,14])
   for(let y=-111;y<228;y+=3)sample(x-dx,b-y);
 for(const dy of [-10,0,10])for(let x=0;x<=544;x+=2)sample(a-x,b-dy);
 for(const dx of [-8,0,8])for(let y=-235;y<239;y+=2)sample(mid-dx,b-y);
 for(const y of [68,132])for(let x=0;x<=125;x++)sample(mid-x,b-y);
 teleport([mid,b,z],-Math.PI/2);
 walk(-Math.PI/2,320);
 check(b-player.at[1]>=231&&b-player.at[1]<246,'solid sill');
 for(const d of stallDoors){
    const sign=d.id==='xd_wc_left'?1:-1,front=sign===1?0:Math.PI;
    check(d.id===(sign===1?'xd_wc_left':'xd_wc_right') && d.side===-sign &&
          d.x===mid+32*sign && d.y===b-185 && d.z===z+2.25 &&
          Math.abs(d.yaw-Math.PI)<1e-5,'closed WC hinge',d.id);
    teleport([mid,b-213,z],front);
    walk(front,48);
    check((player.at[0]-mid)*sign<=17,'closed leaf');
    walk(front+Math.PI,15);
    use(d,true,front);
    for(const y of [207,213,219])for(let x=0;x<=97;x++)sample(mid+x*sign,b-y);
    walk(front,96);
    walk(-Math.PI/2,34);
    check((player.at[0]-mid)*sign>=94 && b-player.at[1]>=245,'inside',d.id);
    use(d,false,Math.atan2(d.y-player.at[1],d.x+sign*39-player.at[0]));
    use(d,true,Math.atan2(d.y-28-player.at[1],d.x-player.at[0]));
    walk(Math.PI/2,34);walk(front+Math.PI,96);
    check(Math.abs(player.at[0]-mid)<5,'returned',d.id);
    // A closing door must yield to a survivor in the threshold.
    walk(front,32);
    d.toggle();for(let i=0;i<125;i++)d.tick(.01);
    check(d.angle===Math.PI/2 && ground(...player.at).clear,'obstruction',d.id);
    walk(front+Math.PI,32);
    use(d,false,Math.atan2(d.y-player.at[1],d.x+sign*39-player.at[0]));
    walk(Math.PI/2,211);
    check(Math.abs(player.at[1]-b)<6,'returned to foyer');
 }
 return {mode,samples:tested,uses:ops};
}"""


def run(path):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='msedge',headless=True,args=['--enable-unsafe-swiftshader'])
        p = browser.new_page(viewport=dict(width=992,height=620))
        errors=[]
        p.on("pageerror",lambda e:errors.append(str(e)))
        p.goto(path.resolve().as_uri()+'#14-leftwc')
        p.wait_for_function('typeof ready!=="undefined" && ready && interact?.label==="开门"', timeout=75000)
        p.keyboard.press("e")
        p.wait_for_function('stallDoors[0].angle===Math.PI/2 && stallDoors[1].angle===0')
        p.keyboard.press("r")
        p.wait_for_function("stallDoors.every(d=>d.angle===0)")
        print(json.dumps(p.evaluate(WALK)))
        p.evaluate("async()=>{await enter(0);player.fly=false;}")
        print(json.dumps(p.evaluate(WALK)))
        p.evaluate("async()=>{await enter(14);visitPin('toy');}")
        assert not p.evaluate("canTakeToy()")
        p.evaluate("visitPin('pack')")
        p.keyboard.press("e")
        p.wait_for_function("collected.mail && toyPending()")
        p.evaluate("visitPin('toy')")
        p.wait_for_function("canTakeToy() && interact?.key==='E'")
        p.keyboard.press("e")
        p.wait_for_function("!toyPending() && step>0")
        assert not errors,errors
        print('707 pickup and door reset OK')
        browser.close()


if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('page',type=Path,nargs='?',default=ROOT/'dist/preview.html')
    run(arg.parse_args().page)
