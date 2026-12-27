"""Exercise the live mission marker in a local, standalone campaign preview."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright

CHECK=r"""async()=>{
 const assert=(test,...details)=>{if(!test)throw Error(JSON.stringify([mode,step,...details]));};
 const gl=view.gl,passes=[],original=ScavengeOutline.prototype.draw;
 ScavengeOutline.prototype.draw=function(camera,section,round,item){
    passes.push(item?Object.keys(section.objectives).find(k=>section.objectives[k]===item):"fuel");
    return original.call(this,camera,section,round,item);
 };
 const expectPass=key=>{
   passes.length=0;draw();
   assert(gl.getError()===0,"GL",key);
   assert(passes.length===(key?1:0)&&(!key||passes[0]===key),"pass",key,passes);
 };
 const check=(act,point,level="")=>{
   const m=mapObjective(chapter);
   assert(m?.live&&m.act===act&&m.pos===point&&(!level||m.floor===level),"wrong objective",m);
   const pass=["change","exfil"].includes(act)?null:["pour","pick"].includes(act)?"fuel":act;
   expectPass(pass);
   mini();openMap();expectPass(null);
   const marks=$("legend").querySelectorAll(".liveGoal");
   assert(marks.length===1&&marks[0].textContent===$("mini").dataset.objective&&
     $("mini").dataset.objective===$("chart").dataset.objective,"mixed legend",m);
   const saved=step;
   marks[0].click();
   assert(mapState.x===point[0]&&mapState.y===point[1]&&mapState.pins.at(-1).title===marks[0].textContent&&step===saved,"focus",m);
   if(pass&&pass!=="fuel")
     assert(view.extra.objectives[act]?.count>0,"missing contour",act);
   closeMap();expectPass(pass);
 };
 const use=()=>{logic(0);assert(interact?.key==="E","no use",player.at,interact?.label);interact.act();};
 const cannotExit=()=>{
   const current=phase();
   assert(current,"missing task");
   visitPin("door");
   player.at=chapter.end.slice();logic(0);
   assert(current===phase()&&!accessOpen&&(!interact||!interact.label.includes("进入")),
     "door bypass",current,interact?.label);
   const last=chapter.tasks.length-1;
   if(chapter.tasks[last].act==="pass"){
     visitPin("site",last);logic(0);
     assert(current===phase()&&!accessOpen,"landmark bypass",current);
   }
 };
 const blocked=()=>{
   const now=phase();
   assert(now&&!accessOpen,"missing active objective");
   player.at=chapter.access.stand.slice();clock+=180;logic(0);
   assert(phase()===now&&!accessOpen&&!interact?.label.includes("开闸"),"manual release",now);
   cannotExit();
 };
 const key=code=>window.dispatchEvent(new KeyboardEvent("keydown",{code}));
 for(const ch of db.route){
    const m=mapObjective(ch);
    if(!ch.required.length&&!ch.fuel)assert(m.pos===ch.end,"landmark mistaken for goal",ch.number);
    assert(m.live===(ch===chapter),"progress leak",ch.number);
    assert(!/应急开闸|应急按钮|二选一|冲过街角|呼叫值班室/.test(chapterGuide(ch)),"stale text",ch.number);
 }
 cannotExit();
 visitPin("site",2);
 assert(phase()?.act==="timer"&&seconds===-1,"paper bypass");
 check("timer",phase().panel);
 visitPin("timeout");expectPass(null);restart();expectPass("timer");
 visitPin("paper");
 use();
 check("confirm",phase().panel,"1F");
 player.at=phase().pos.slice();use();
 check("escape",receiptSlot);
 player.at=phase().pos.slice();logic(0);
 check("change",chapter.end);
 for(const n of [1,2]){
   await enter(n);check("switch",phase().panel,n===2?"B1":"");
   blocked();jumpTo();use();assert(accessOpen,"panel did not release");
   check("change",chapter.end);
 }
 await enter(4);check("alarm",chapter.street.pos);blocked();
 const centre=r=>[(r[0]+r[2])/2,(r[1]+r[3])/2,0];
 for(const r of [chapter.street.entry,chapter.street.bend,chapter.street.out].filter(Boolean)){
   player.at=centre(r);clock+=300;logic(0);assert(phase()?.act==="alarm"&&!accessOpen,"street bypass",r);
 }
 player.at=plus(chapter.street.pos,[0,-46,-50]);logic(0);
 assert(!interact?.label.includes("关闭联防"),"use through rear of alarm");
 jumpTo();use();assert(accessOpen,"alarm did not release");
 check("change",chapter.end);
 await enter(5);check("lock",chapter.access.pos);cannotExit();
 jumpTo();logic(0);
 const world=$("world"),aim=player.yaw;
 assert(interact?.key==="左键"&&canHitLock(),"G not facing lock",player.at,chapter.access.pos);
 key("KeyE");assert(!accessOpen,"E destroyed lock");
 const [x,y,z]=player.at;
 grids.push(new Solids({collide:[[x-30,y+30,z,x+30,y+40,z+100,"",null]]}));
 assert(!shootLock()&&!accessOpen,"lock through wall");grids.pop();
 player.yaw+=Math.PI;logic(0);
 assert(!canHitLock()&&!shootLock()&&!accessOpen,"miss destroyed lock");
 player.yaw=aim;
 world.onpointerdown({button:2});assert(!accessOpen,"right click destroyed lock");
 world.onpointerdown({button:0});
 assert(accessOpen&&view.movers.xd_lock[2]<-30000,"left click did not destroy lock");
 check("change",chapter.end);
 restart();assert(!accessOpen&&!view.movers.xd_lock,"lock restart");
 await enter(11);const aid=chapter.aidbox;
 check("aid",aid.home);blocked();
 visitPin("triage");assert(phase()?.act==="aid"&&!accessOpen,"unladen delivery");
 for(const offset of [[0,-65,0],[0,0,35],[0,32,0]]){
   player.at=plus(aid.stand,offset);logic(0);
   assert(phase()?.act==="aid","pickup outside pharmacy window",offset);
 }
 fly(true,false);player.at=aid.stand.slice();logic(0);
 assert(phase()?.act==="aid","flyover pickup");
 jumpTo();logic(0);
 assert(phase()?.act==="triage"&&!accessOpen&&view.movers.xd_aidbox[2]<-30000,"no pickup");
 check("triage",aid.drop);cannotExit();
 jumpTo();logic(0);
 assert(accessOpen&&dist(plus(view.movers.xd_aidbox,aid.home),aid.drop)<.01,"incorrect handoff");
 check("change",chapter.end);
 restart();assert(!accessOpen&&!view.movers.xd_aidbox&&phase()?.act==="aid","aid restart");
 await enter(13);check("parcel",chapter.mail,"2F");blocked();
 player.at=plus(phase().pos,[0,0,-200]);logic(0);
 assert(!interact?.label.includes("包裹"),"pickup through ceiling");
 jumpTo();logic(0);assert(!accessOpen&&!collected.mail,"auto pickup");
 use();assert(accessOpen&&collected.mail&&view.movers.xd_express[2]<-30000,"mail missing");
 check("change",chapter.end);
 restart();assert(!accessOpen&&!collected.mail&&!view.movers.xd_express,"mail restart");
 await enter(8);check("change",chapter.end);visitPin("stacks");expectPass(null);
 visitPin("optics");use();assert(bonusUsed.has("optics"),"laser");check("change",chapter.end);
 await enter(14);check("room",chapter.roo,"7F");cannotExit();
 // Looking through the east bedroom wall from the foyer must give a
 // silhouette, not a painted slab. Tab disables the entire extra pass.
 teleport(plus(chapter.roo,[-342,142,-31]),2.75-Math.PI,-.045);
 const patch=()=>{
   const w=148,pixels=new Uint8Array(w*w*4);
   gl.readPixels((gl.drawingBufferWidth-w)>>1,(gl.drawingBufferHeight-w)>>1,w,w,gl.RGBA,gl.UNSIGNED_BYTE,pixels);
   return pixels;
 };
 expectPass("room");const a=patch();$("hud").hidden=true;expectPass(null);const b=patch();$("hud").hidden=false;
 let changed=0;
 for(let i=0;i<a.length;i+=4)if(a[i]-b[i]>12)changed++;
 assert(changed>24&&changed<4000,"through-wall outline pixels",changed);
 visitPin("toy");use();check("change",chapter.end);
 restart();expectPass("room");
 await enter(15);check("call",chapter.fuel.receiver);
 visitPin("radio");use();
 const q=chapter.fuel;
 for(const id of [...gas.left].reverse()){
   player.at=gas.spots[id].slice();logic(0);
   assert(goal.id===id&&mapObjective(chapter).pos===gas.spots[id],"suggested can",id);
   if(id===12)check("pick",gas.spots[id]);
   use();assert(gas.held===id,"pickup",id);
   if(id===12){
     check("pour",q.port);
     visitPin("pour");player.yaw=Math.PI;dropCan();
     assert(gas.dropped.has(id),"drop");check("pick",gas.spots[id]);use();
   }
   jumpTo();finishPour();
   assert(!gas.left.has(id),"pour",id,player.at);
 }
 check("exfil",q.exit);
 player.at=q.exit.slice();use();assert(!mapObjective(chapter)&&!$("chart").dataset.objective,"stale exit");
 closeMap();await enter(0);expectPass(null);
 mini();openMap();assert(!$("mini").dataset.objective&&!$("chart").dataset.objective,"survey leak");
 ScavengeOutline.prototype.draw=original;
 return "15 routes, 8 gated chapters, no passive releases, lock aim, hospital transfer, parcel, timeout, 13 fuel deliveries, exit, free survey; through-wall pixels "+changed;
}"""


BOOK_CHECK=r"""()=>{
 const expected={1:["switch"],2:["switch"],4:["alarm"],5:["lock"],
   9:["timer","confirm","escape"],11:["aid","triage"],13:["parcel"],14:["room"]};
 const assert=(test,...details)=>{if(!test)throw Error(JSON.stringify(details));};
 for(const ch of db.route){
   const n=ch.number;
   selectSite(n);
   const acts=ch.required.map(i=>ch.tasks[i].act);
   assert(JSON.stringify(acts)===JSON.stringify(expected[n]||[]),"wrong mandatory tasks",n,acts);
   const guide=$("mapDesc").textContent;
   assert(!/应急开闸|二选一|冲过街角|应急按钮|呼叫值班室|选做.*707/.test(guide),"stale book",n,guide);
   for(const i of ch.required){
     const t=ch.tasks[i],q=taskPin(ch,t);
     showDetail(i);
     assert(mapState.x===q[0]&&mapState.y===q[1]&&mapState.pins.some(p=>p.q===q),"wrong pin",n,t.act);
     if(n===5)assert($("mapDesc").textContent.includes("左键"),"lock control");
     if(n===11)assert($("mapDesc").textContent.includes("自动"),"aid directions");
   }
 }
 return "15 route sheets and all mandatory pins";
}"""


def run(path,book=None):
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge",headless=True,args=["--enable-unsafe-swiftshader"])
        page=browser.new_page(viewport={"width":1152,"height":720})
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(path.resolve().as_uri()+"#9-paper",timeout=90000)
        page.wait_for_function("typeof ready!=='undefined'&&ready&&mode===9",timeout=90000)
        print(page.evaluate(CHECK))
        if book:
            page.goto(book.resolve().as_uri()+"#9",timeout=90000)
            page.wait_for_function("typeof mapOnly!=='undefined'&&mapOnly&&mapState.select===9",timeout=30000)
            print(page.evaluate(BOOK_CHECK))
        assert not errors,errors
        browser.close()


if __name__=="__main__":
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("page",type=Path)
    arg.add_argument("--book",type=Path,help="Also verify the generated standalone route chart")
    options=arg.parse_args()
    run(options.page,options.book)
