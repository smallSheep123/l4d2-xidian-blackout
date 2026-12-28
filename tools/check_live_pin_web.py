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
   const pass=["change","exfil"].includes(act)?null:["pour","pick"].includes(act)?"fuel":act==="switch"&&level==="B1"?"pump":act;
   expectPass(pass);
   mini();openMap();expectPass(null);
   const marks=$("legend").querySelectorAll(".liveGoal");
   assert(marks.length===1&&marks[0].textContent===$("mini").dataset.objective&&
     $("mini").dataset.objective===$("chart").dataset.objective,"mixed legend",m);
   const saved=step;
   marks[0].click();
   assert(mapState.x===point[0]&&mapState.y===point[1]&&mapState.pins.at(-1).title===marks[0].textContent&&step===saved,"focus",m);
   if(pass&&pass!=="fuel")
     assert(view.extra.objectives[pass]?.count>0,"missing contour",act);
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
 const groundViews=(...pins)=>{
   for(const pin of pins){
     const at=player.at;
     visitPin(pin);
     const q=ground(...player.at);
     assert(at!==player.at&&q.clear&&q.floor===player.at[2]&&Math.abs(q.floor)<40,
       "closed floor or invalid bookmark",pin,player.at,q);
   }
 };
 assert(db.route.length===7&&db.route.every((ch,i)=>ch.number===i+1),"chapter order");
 for(const ch of db.route){
    const m=mapObjective(ch);
    if(!ch.required.length&&!ch.fuel)assert(m.pos===ch.end,"landmark mistaken for goal",ch.number);
    assert(m.live===(ch===chapter),"progress leak",ch.number);
    assert(!/应急开闸|应急按钮|二选一|冲过街角|呼叫值班室/.test(chapterGuide(ch)),"stale text",ch.number);
 }
 cannotExit();
 visitPin("site",chapter.required[1]);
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
 await enter(1);check("switch",phase().panel);
 groundViews("alumni","meet","lounge");
 blocked();jumpTo();use();
 assert(!accessOpen&&view.movers.xd_first_gate[2]<-30000,"first switch opened the exit");
 check("switch",phase().panel,"B1");
 groundViews("view-stands");
 blocked();jumpTo();use();assert(accessOpen,"pump did not release");
 check("change",chapter.end);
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
 await enter(10);assert(mode===11&&chapter.number===5,"old chapter 10 link");
 groundViews("room","rig","desk","ward","kit");
 const aid=chapter.aidbox;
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
 use();assert(!accessOpen&&collected.mail&&view.movers.xd_express[2]<-30000&&view.movers.xd_first_gate[2]<-30000,"mail missing");
 check("room",chapter.roo,"7F");cannotExit();
 groundViews("meal");
 const settle=(l,dest)=>{
   assert(l.to===dest,"wrong elevator destination",l.id,l.to);
   for(let i=0;i<600;i++)l.tick(.02);
   assert(l.level===dest&&l.gap===1,"lift did not open",l.id);
 };
 visitPin("lift");
 const se=lifts.find(l=>l.id==="ht18_se_"),sw=lifts.find(l=>l.id==="ht18_sw_");
 assert(se.here()&&se.level===0,"southeast boarding",player.at);
 key("Digit7");settle(se,6);
 assert(se.here()&&Math.abs(player.at[2]-942)<.1,"southeast exit",player.at);
 visitPin("room");assert(player.at[2]===934,"707 threshold",player.at);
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
 teleport([sw.x+sw.side*152,sw.y,934],0);
 assert(sw.landing()===6,"southwest landing",player.at);
 use();settle(sw,6);
 teleport([sw.x,sw.y,942],0);
 assert(sw.here(),"southwest boarding",player.at);
 key("Digit1");settle(sw,0);
 assert(sw.here()&&Math.abs(player.at[2]-14)<.1,"southwest exit",player.at);
 restart();expectPass("parcel");
 assert(!accessOpen&&!collected.mail&&!view.movers.xd_express&&!view.movers.xd_first_gate,"mail restart");
 await enter(7);assert(mode===9&&chapter.number===4,"old chapter 7 link");
 groundViews("bclass","room","books","gallery");
 check("timer",phase().panel);visitPin("stacks");expectPass("timer");
 visitPin("optics");use();assert(bonusUsed.has("optics"),"laser");check("timer",phase().panel);
 await enter(15);check("call",chapter.fuel.receiver);
 const q=chapter.fuel;
 const call=()=>{
   const rows=view.extra.cans;
   assert(!gas.live&&!gas.complete&&gas.held===null&&!gas.dropped.size&&gas.left.size===13,"stale fuel state");
   assert(rows.length===13&&rows.every(r=>r[3]===0),"fuel visible before call");
   visitPin("radio");use();
   assert(gas.live&&rows.every(r=>r[3]===1)&&gas.spots.every((p,i)=>p===q.homes[i]),"fresh fuel set");
 };
 call();
 player.at=gas.spots[4].slice();use();visitPin("pour");player.yaw=Math.PI;dropCan();
 assert(gas.dropped.has(4),"drop before restart");
 restart();call();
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
 player.at=q.exit.slice();logic(0);
 assert(gas.finished&&!mapObjective(chapter)&&!$("chart").dataset.objective,"stale exit");
 closeMap();await enter(0);expectPass(null);
 mini();openMap();assert(!$("mini").dataset.objective&&!$("chart").dataset.objective,"survey leak");
 ScavengeOutline.prototype.draw=original;
 return "7 routes, 6 gated chapters, no passive releases, lock aim, hospital transfer, parcel, timeout, fuel reset and 13 deliveries, exit, free survey; through-wall pixels "+changed;
}"""


BOOK_CHECK=r"""()=>{
 const expected={1:["switch","switch"],4:["alarm"],5:["lock"],
   9:["timer","confirm","escape"],11:["aid","triage"],14:["parcel","room"]};
 const assert=(test,...details)=>{if(!test)throw Error(JSON.stringify(details));};
 assert(db.route.length===7,"route count");
 for(const [i,ch] of db.route.entries()){
   const n=ch.index;
   selectSite(n);
   assert(ch.number===i+1&&mapState.select===n&&$("mapName").textContent.includes(fmt(i+1)),"chapter selection",n);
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
 selectSite(6);
 for(const next of [9,11,14]){
   window.dispatchEvent(new KeyboardEvent("keydown",{key:"ArrowRight"}));
   assert(mapState.select===next,"chapter navigation",next);
 }
 selectSite(15);
 const fuel=routeByIndex.get(15).fuel;
 for(const [i,p] of fuel.homes.entries()){
   fuelFocus(routeByIndex.get(15),"can"+(i+1));
   assert(mapState.focusFuel===p,"wrong fuel pin",i+1);
 }
 return "7 route sheets, all mandatory pins and 13 fuel locations";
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
