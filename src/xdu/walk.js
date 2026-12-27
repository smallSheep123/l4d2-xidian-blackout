"use strict";
const paperSeconds=Number("@@PAPER_SECONDS@@");
const fmt=n=>String(n).padStart(2,"0");
const ang=(a,b)=>Math.atan2(b[1]-a[1],b[0]-a[0]);
const xyDistance=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]);
function progress(f,text){
  $("loadText").textContent=text;
  $("percent").textContent=Math.round(100*f)+"%";$("bar").value=f;
}
function fault(error){
  console.error(error);$("loadText").textContent=String(error.message||error);
  $("fault").hidden=false;
  $("onlyMap").onclick=()=>{$("loading").hidden=true;mapOnly=true;openMap();};
}
let view=null,campusGrid=null,mapOnly=false,ready=false;
const cell=512,bodyRadius=15.1;
const button=label=>{const b=document.createElement("button");b.type="button";b.textContent=label;return b;};
const bottomAt=(x,y)=>{
  for(const [l,b,r,t,z] of (mode?chapter.basement:db.basement))if(x>=l&&x<r&&y>=b&&y<t)return z;
  return 0;
};
// Each leaf uses the same hinge, inward swing, height and speed as the BSP.
// Test both box axes and the leaf's own axes so the open door never keeps
// its closed collision and the corners cannot clip through a turning player.
class StallDoor {
  constructor([id,x,y,z,side,yaw=0]){
    Object.assign(this,{id,x,y,z,side});
    this.angle=0;this.to=0;
    this.localYaw=this.yaw=yaw*Math.PI/180;this.width=56;this.height=111.62;this.home=0;this.speed=162;
  }
  axis(a) {
    const yaw=this.yaw-this.side*a;
    return [-Math.sin(yaw),Math.cos(yaw)];
  }
  transform(){
    const yaw=this.localYaw-this.side*this.angle;
    return [this.x,this.y,Math.cos(yaw),Math.sin(yaw)];
  }
  meets(x,y,r,a=this.angle,lo=.52,hi=this.width-.48,h=this.halfDepth||1.07){
    x-=this.x;y-=this.y;
    if(Math.abs(x)>this.width+r||Math.abs(y)>this.width+r)return false;
    const [sx,sy]=this.axis(a),ax=Math.abs(sx),ay=Math.abs(sy);
    const length=(hi-lo)/2,mid=length+lo;
    x-=mid*sx;y-=mid*sy;
    const span=r*(ax+ay);
    return Math.abs(x)<r+length*ax+h*ay &&
           Math.abs(y)<r+length*ay+h*ax &&
           Math.abs(x*sx+y*sy)<length+span &&
           Math.abs(x*sy-y*sx)<h+span;
  }
  usable(range=95){
    const [x,y,z]=player.at;
    if(Math.abs(x-this.x)>range+57||Math.abs(y-this.y)>range+57||Math.abs(z-this.z)>20)return false;
    const eye=z+player.height,dir=basis(player.yaw,player.pitch)[0];
    const [sx,sy]=this.axis(this.angle);
    const d=dir[0]*sy-dir[1]*sx;
    if(Math.abs(d)<.04)return false;
    const t=((this.x-x)*sy-(this.y-y)*sx)/d;
    if(t<0 || t>range || eye+t*dir[2]<this.z || eye+t*dir[2]>this.z+this.height)return false;
    const v=(x+t*dir[0]-this.x)*sx+(y+t*dir[1]-this.y)*sy;
    if(v<0 || v>this.width)return false;
    for(let i=2;i<t-2;i+=2){
      const planes=column(x+i*dir[0],y+i*dir[1],.1,this.style==="checkpoint"?this:null);
      for(let j=0;j<planes.length;j+=2)if(eye+i*dir[2]>planes[j]&&eye+i*dir[2]<planes[j+1])return false;
    }
    return true;
  }
  toggle(){this.to=this.to===0?Math.PI/2:0;}
  tick(dt){
    if(this.angle===this.to)return;
    const rate=dt*this.speed*Math.PI/180;
    const a=this.angle+clamp(this.to-this.angle,-rate,rate),[x,y,z]=player.at;
    if(!player.fly&&z<this.z+this.height&&z+72>this.z&&this.meets(x,y,bodyRadius,a)){
      // Leave the player in control. Reverse a closing leaf instead of
      // crushing the survivor or driving them through a partition.
      this.to=Math.PI/2;
      return;
    }
    this.angle=a;
    view.movers.hinges[this.id]=this.transform();
    view.shadowDirty=dirt=true;
  }
}
class CampusDoor extends StallDoor {
  constructor([id,x,y,z,yaw,sign,width,height,style,opened]){
    super([id,x,y,z,sign===1?1:-1]);
    this.yaw=yaw*Math.PI/180;this.width=width;this.height=height-.45;
    this.halfDepth=1.15;this.speed=style==="rescue"?200:186;this.style=style;
    this.angle=this.to=this.home=opened?Math.PI/2:0;
  }
}
class CheckpointDoor extends CampusDoor {
  constructor(row){
    super(row);
    this.room=row[10];this.speed=200;this.halfDepth=2.75;
    this.entry=this.id==="checkpoint_entrance";
    this.pending=false;this.notified=false;
  }
  meets(x,y,r,a=this.angle){
    // Steel plate and projecting handles, in the same pose as the mesh.
    return super.meets(x,y,r,a)||super.meets(x,y,r,a,37.5,50,6.3);
  }
  inside(){
    const [x,y,z]=player.at,[l,b,r,t,base,roof]=this.room;
    return !player.fly&&x>=l+bodyRadius&&x<=r-bodyRadius&&
      y>=b+bodyRadius&&y<=t-bodyRadius&&z>=base-.5&&z+player.height+8<=roof+.1;
  }
  ready(){
    return this.entry&&mode>0&&mode<15&&!busy&&retry<=0&&seconds<=0&&
      !phase()&&!toyPending()&&(!chapter.access||accessOpen&&view.movers.xd_lane_gate?.[2]<-1000);
  }
  usable(){
    return !this.pending&&this.angle===this.to&&super.usable(this.entry&&this.inside()?310:95);
  }
  tick(dt){
    if(this.angle===this.to)return;
    const [x,y,z]=player.at;
    // A camera reset can put the player in the previous frame's handle.
    // Recover to a clear open pose without ever pushing the player.
    if(!player.fly&&z<this.z+this.height&&z+72>this.z&&this.meets(x,y,bodyRadius)&&
       !this.meets(x,y,bodyRadius,this.home)){
      this.angle=this.to=this.home;
      this.pending=false;
      view.movers.hinges[this.id]=this.transform();
      view.shadowDirty=dirt=true;
      return;
    }
    const before=this.angle,opening=this.to>before;
    super.tick(dt);
    if(opening&&this.angle===before&&dt>0){
      this.to=0;
      prompt("向后退两步再开门",2);
    }
  }
  withinReach(){
    const [x,y,z]=player.at,[a,b]=this.axis(this.angle);
    const dx=this.x+a*42-x,dy=this.y+b*42-y;
    const distance=Math.hypot(dx,dy);
    if(distance>120)return false;
    // Do not operate a handle through a cupboard or return wall. Ignore
    // only this leaf's own thickness when tracing to its near side.
    for(let k=2;k<distance;k+=2){
      const f=k/distance,h=(z+player.height)*(1-f)+(this.z+42)*f;
      const q=column(x+dx*f,y+dy*f,.1,this);
      for(let i=0;i<q.length;i+=2)if(h>q[i]&&h<q[i+1])return false;
    }
    return true;
  }
  toggle(){
    if(this.pending||this.angle!==this.to||player.fly)return;
    this.pending=this.to!==0&&this.ready()&&this.inside()&&(this.withinReach()||this.usable());
    super.toggle();
    interact=null;
  }
  cancel(){
    if(this.pending)this.to=Math.PI/2;
    this.pending=false;
    this.notified=false;
  }
  handoff(){
    if(!this.pending)return false;
    if(!this.inside()||!this.ready()||this.to!==0){
      this.cancel();
      if(this.inside()&&this.ready()){
        this.notified=true;
        prompt("往里走两步　让开门口",2);
      }
      return false;
    }
    if(this.angle!==0)return false;
    this.pending=false;
    interact=null;
    enter(mode+1);
    return true;
  }
  offer(){
    if(!this.inside()){this.notified=false;return;}
    if(!this.ready()||this.pending||this.angle!==this.to)return;
    if(!this.notified){
      this.notified=true;
      if(this.to!==0)prompt("已进安全屋　回身按 E 关门",2);
    }
    if(this.withinReach()||this.usable()){
      useAction("E",this.to===0?"打开安全屋门":"关门进入下一章",()=>this.toggle());
    }
  }
}
let stallDoors=[],campusDoors=[],allHinges=[],refugeDoor=null;
class Solids {
  constructor(info) {
    this.tiles=new Map();this.dynamic=[];
    this.wcDoors=(info.wcDoors||[]).map(q=>new StallDoor(q));
    this.campusDoors=(info.campusDoors||[]).map(q=>new CampusDoor(q));
    this.rescueDoors=(info.rescueDoors||[]).map(q=>new CampusDoor(q));
    this.checkpointDoors=(info.checkpointDoors||[]).map(q=>new CheckpointDoor(q));
    this.localHinges=new Map();
    for(const door of this.campusDoors.concat(this.rescueDoors,this.checkpointDoors)){
      const reach=door.width+24;
      for(let i=Math.floor((door.x-reach)/cell);i<=Math.floor((door.x+reach)/cell);i++)
        for(let j=Math.floor((door.y-reach)/cell);j<=Math.floor((door.y+reach)/cell);j++){
          const key=i*8192+j;
          if(!this.localHinges.has(key))this.localHinges.set(key,[]);
          this.localHinges.get(key).push(door);
        }
    }
    for(const item of info.collide){
      const [x,y,z,X,Y,Z,name,poly]=item;
      if(name){this.dynamic.push(item);continue;}
      if(poly) {
        item[8]=poly.map(([u,v],i)=>{
          const [a,b]=poly[(i+1)%poly.length];
          const dx=b-v,dy=u-a;
          const proj=poly.map(p=>p[0]*dx+p[1]*dy);
          return [dx,dy,Math.min(...proj),Math.max(...proj),Math.abs(dx)+Math.abs(dy)];
        });
      }
      for(let i=Math.floor((x-24)/cell);i<=Math.floor((X+24)/cell);i++){
        for(let j=Math.floor((y-24)/cell);j<=Math.floor((Y+24)/cell);j++){
          const key=i*8192+j;
          if(!this.tiles.has(key))this.tiles.set(key,[]);
          this.tiles.get(key).push(item);
        }
      }
    }
  }
  column(x,y,rad,out,shifts,ignore) {
    const key=Math.floor(x/cell)*8192+Math.floor(y/cell),group=this.tiles.get(key);
    if(group)for(const q of group) {
      if(x+rad<=q[0]||x-rad>=q[3]||y+rad<=q[1]||y-rad>=q[4])continue;
      if(q[8]&&q[8].some(([dx,dy,a,b,r])=>{
        const c=dx*x+dy*y;
        return c+rad*r<=a||c-rad*r>=b;
      }))continue;
      out.push(q[2],q[5]);
    }
    for(const leaf of this.wcDoors)if(leaf.meets(x,y,rad))out.push(leaf.z,leaf.z+111.62);
    const leaves=this.localHinges.get(key);
    if(leaves)for(const leaf of leaves)if(leaf!==ignore&&leaf.meets(x,y,rad))out.push(leaf.z,leaf.z+leaf.height);
    for(const q of this.dynamic){
      const [dx,dy,dz]=shifts[q[6]]??ZERO;
      if(x+rad<=q[0]+dx||x-rad>=q[3]+dx||y+rad<=q[1]+dy||y-rad>=q[4]+dy)continue;
      out.push(q[2]+dz,q[5]+dz);
    }
  }
}
let grids=[],floors=[6,154,310,466,622,778,934];
const player={at:[0,0,0],yaw:0,pitch:0,fly:false,v:0,ground:true,height:64,last:null};
const keys=new Set();
let facing=false,dirt=true,mode=0,chapter=null,step=0,resetPoint=null;
let retry=0,seconds=-1,bump=0,signal=null,gas=null,goal=null,interact=null,fxTime=0;
let clocks=[],busy=false,clock=0,transition=0,cache=new Map(),lifts=[],paused=false;
let eyeBob=0,headEase=0,spots=[];
function prompt(message,duration=3) {
  $("note").textContent=brief(message);$("note").classList.add("visible");
  clearTimeout(prompt.handle);prompt.handle=setTimeout(()=>$("note").classList.remove("visible"),duration*1000);
}
function column(x,y,r=bodyRadius,ignore){
  const planes=[];
  for(const g of grids)g.column(x,y,r,planes,view.movers,ignore);
  return planes;
}
function ground(x,y,z,step=18,height=72,r=bodyRadius){
  let floor=bottomAt(x,y),roof=Infinity;
  const q=column(x,y,r);
  for(let i=0;i<q.length;i+=2){
    if(q[i+1]<=z+step+.01)floor=Math.max(floor,q[i+1]);
    else roof=Math.min(roof,q[i]);
  }
  return {floor,roof,clear:roof-Math.max(z,floor)>=height-.01&&floor<=z+step+.01};
}
let detailView=null;
function teleport(where,yaw,pitch=0,snap=true){
  detailView=null;
  refugeDoor?.cancel();
  interact=null;
  let [x,y,z]=where;
  if(snap){
    search:for(let radius=0;radius<180;radius+=12){
      const n=radius?Math.ceil(.55*radius):1;
      for(let i=0;i<n;i++){
        const a=i*Math.PI*2/n,A=x+radius*Math.cos(a),B=y+radius*Math.sin(a);
        const q=ground(A,B,z,18);
        if(!q.clear||z-q.floor>67)continue;
        [x,y,z]=[A,B,q.floor];break search;
      }
    }
  }
  player.at=[x,y,z];player.yaw=yaw;player.pitch=pitch;
  player.ground=true;player.v=0;player.height=64;
  headEase=eyeBob=0;
  view.shadowDirty=dirt=true;
  refreshTask();
}
function fly(set=!player.fly,desc=true){
  if(set)refugeDoor?.cancel();
  if(!set&&player.fly){
    const [x,y,z]=player.at;
    const q=ground(x,y,z,18);
    if(!q.clear){prompt("当前位置在墙体内部，飞到开阔处再落地");return;}
    if(z-q.floor>900)player.at[2]=q.floor+40;
  }
  player.fly=set;player.v=0;player.ground=!set;
  $("fly").classList.toggle("active",set);$("fly").lastElementChild.textContent=set?"落地":"飞行";
  if(desc)prompt(set?"飞行　空格升高 · Ctrl 降低 · Shift 加速":"步行　按空格跳跃");
  dirt=true;
}
function drive(dt){
  const axis=(a,b)=>+keys.has(a)-+keys.has(b);
  const turn=axis("ArrowLeft","ArrowRight"),tilt=axis("ArrowUp","ArrowDown");
  if(turn||tilt)look(-turn*dt*632,-tilt*dt*480);
  const f=axis("KeyW","KeyS"),s=axis("KeyD","KeyA"),crouch=keys.has("ControlLeft")||keys.has("ControlRight");
  const boost=keys.has("ShiftLeft")||keys.has("ShiftRight"),jump=keys.has("Space");
  const speed=player.fly?boost?3440:760:crouch?101:boost?489:220;
  const [ahead,right]=basis(player.yaw,player.fly?player.pitch:0);
  let dir=plus(scaled(ahead,f),scaled(right,s));
  if(player.fly)dir[2]+=(+jump)-(+crouch);
  let [dx,dy,dz]=scaled(unit(dir),speed*dt);
  const pos=player.at;
  if(player.fly){
    if(dx||dy||dz){
      pos[0]=clamp(pos[0]+dx,-7800,57600);
      pos[1]=clamp(pos[1]+dy,-17000,57000);
      pos[2]=clamp(pos[2]+dz,-242,23300);
      dirt=true;
    }
    return;
  }
  const [x,y,z]=pos;
  // The pool wall catches the hull just outside the rim. Only an input
  // into the rail from the water can climb, never motion along the deck.
  const water=mode?chapter:view.campus.info;
  if(z<43 && water.ladders){
    for(const [lx,ly,k,bed,deck,east] of water.ladders){
      const gap=(east?x-lx:y-ly)*k, speed=east?dx:dy, cross=east?dy:dx;
      if(z<bed-.1||z>=deck||Math.abs(east?y-ly:x-lx)>23||gap<12||gap>26||speed*k>=-.01||Math.abs(cross)>Math.abs(speed))continue;
      // Dry basin entry follows the native game. Angle up towards the
      // curved grip (or jump at the rail). A wet approach works level.
      if(east&&z<bed+1&&player.pitch<.12&&!jump)break;
      const tx=east?lx-18*k:x,ty=east?y:ly-18*k;
      if(!ground(tx,ty,deck,2).clear)break;
      pos[2]=Math.min(deck,z+dt*140);
      player.v=0;player.ground=pos[2]===deck;
      if(player.ground){pos[0]=tx;pos[1]=ty;}
      headEase=eyeBob=0;dirt=true;return;
    }
    for(const [l,b,r,t,bed,level,mover] of water.wet){
      if(x<l||x>r||y<b||y>t||z<bed-.1)continue;
      const depth=level+(view.movers[mover]?.[2]||0)-z;
      if(depth>0){const f=1-.46*clamp(depth/29,0,1);dx*=f;dy*=f;}
    }
  }
  const aim=crouch||!ground(x,y,z,0,72).clear?38:64;
  const was=player.height;
  player.height+=clamp(aim-player.height,-163*dt,163*dt);
  const h=player.height+8;
  if(jump&&player.ground){player.v=255;player.ground=false;}
  const go=(a,b)=>{
    if(a<-2290||a>49904||b<-13426||b>50673)return false;
    const q=ground(a,b,pos[2],player.ground?18:0,h);
    if(!q.clear)return false;
    if(q.floor>pos[2]||player.ground&&pos[2]-q.floor<19){
      headEase+=pos[2]-q.floor;
      pos[2]=q.floor;
    }
    pos[0]=a;pos[1]=b;
    return true;
  };
  if((dx||dy)&&!go(x+dx,y+dy)){
    if(dx)go(x+dx,y);
    if(dy)go(pos[0],y+dy);
  }
  const q=ground(pos[0],pos[1],pos[2],0,h);
  player.v=Math.max(-900,player.v-768*dt);
  const z1=pos[2]+player.v*dt;
  if(z1<=q.floor+.015){pos[2]=q.floor;player.v=0;player.ground=true;}
  else if(z1+h>q.roof){player.v=Math.min(0,player.v);player.ground=false;}
  else{pos[2]=z1;player.ground=false;}
  headEase*=Math.exp(-dt*15);
  if(Math.abs(headEase)<.035)headEase=0;
  if(player.ground&&(f||s))eyeBob=Math.sin(clock*14)*1.06;else eyeBob=0;
  if(x!==pos[0]||y!==pos[1]||z!==pos[2]||headEase||player.height!==was)dirt=true;
}
class Lift {
  constructor(row) {
    const [x,y,,X,Y,,key]=row;
    this.x=(x+X)*.5;this.y=(y+Y)*.5;
    this.id=key.slice(0,-3);this.side=this.id[6]==="w"?1:-1;
    this.level=this.to=0;this.gap=1;this.z=0;this.velocity=0;
    this.sync();
  }
  sync(){
    for(let k=0;k<floors.length;k++){
      const v=this.level===k?44*this.gap:0;
      view.movers[this.id+"gate"+(k+1)+"a"]=[0,-v,0];
      view.movers[this.id+"gate"+(k+1)+"b"]=[0,v,0];
    }
    view.movers[this.id+"innera"]=[0,-44*this.gap,this.z];
    view.movers[this.id+"innerb"]=[0,44*this.gap,this.z];
    view.movers[this.id+"car"]=[0,0,this.z];
  }
  here(){
    const [x,y,z]=player.at;
    return Math.abs(x-this.x)<87 && Math.abs(y-this.y)<84 && Math.abs(z-14-this.z)<44;
  }
  landing(){
    const [x,y,z]=player.at;
    const q=(x-this.x)*this.side;
    if(q>244||q<89||Math.abs(y-this.y)>117)return -1;
    return floors.findIndex(a=>Math.abs(z-a)<44);
  }
  select(dest){
    if(this.to!==this.level||dest<0||dest>6)return;
    if(dest===this.level){prompt("电梯已在 "+(dest+1)+" 层");return;}
    this.to=dest;
    prompt(this.here()?"前往 "+(dest+1)+" 层":"已呼叫电梯",2);
    dirt=true;
  }
  tick(dt){
    const traveling=this.level!==this.to;
    if(!traveling && this.gap===1)return;
    const carry=this.here()&&!player.fly;
    if(traveling&&this.gap>0){
      const [x,y,z]=player.at;
      if(Math.abs((x-this.x)*this.side-101)<22&&Math.abs(y-this.y)<60&&Math.abs(z-floors[this.level])<57){
        this.gap=Math.min(1,this.gap+dt);this.sync();return;
      }
      this.gap=Math.max(0,this.gap-50/44*dt);
    }else if(traveling){
      const goalZ=floors[this.to]-floors[0],d=goalZ-this.z;
      this.velocity=Math.min(145,this.velocity+230*dt,Math.max(14,Math.sqrt(2*230*Math.abs(d))));
      const delta=clamp(d,-this.velocity*dt,this.velocity*dt);
      this.z+=delta;
      if(carry)player.at[2]+=delta;
      if(Math.abs(d)<.15){this.level=this.to;this.velocity=0;this.z=goalZ;
        if(carry||this.landing()===this.to)prompt("已到 "+(this.level+1)+" 层");}
    }else this.gap=Math.min(1,this.gap+50/44*dt);
    this.sync();dirt=true;
  }
}
function initLifts(){
  view.movers={hinges:{}};
  stallDoors=grids.flatMap(g=>g.wcDoors);
  campusDoors=grids.flatMap(g=>g.campusDoors);
  const red=grids.flatMap(g=>g.checkpointDoors);
  for(const leaf of red)leaf.cancel();
  refugeDoor=red.find(leaf=>leaf.entry)??null;
  allHinges=stallDoors.concat(campusDoors,grids.flatMap(g=>g.rescueDoors),red);
  for(const leaf of allHinges){
    leaf.angle=leaf.to=leaf.home;
    view.movers.hinges[leaf.id]=leaf.transform();
  }
  view.shadowDirty=true;
  lifts=grids[0].dynamic.filter(r=>r[6].endsWith("_car")&&r[2]===6&&r[5]===14).map(q=>new Lift(q));
}
function signalLight(where,life=4) {
  signal=where;bump=life;dirt=true;
}


const proximity=(p,r,h=75)=>Math.abs(player.at[2]-p[2])<=h&&xyDistance(player.at,p)<=r;
const nearest=(points,where)=>points.reduce((best,p,i)=>dist(where,p)<best.d?{i,d:dist(where,p)}:best,{i:-1,d:Infinity}).i;
const phase=()=>mode?chapter.tasks[step]:null;
// Keep the measured room centre for floor and doorway tests. Its map pin
// and the G shortcut point at the actual mascot on the case.
const mascotTask=(ch,t)=>ch.number===14&&ch.roo&&t===ch.tasks[0];
// The map-only edition skips the WebGL renderer where receiptSlot lives.
// Keep one stable object for chart hit testing in both editions.
const casePin=typeof receiptSlot==="undefined"?plus(db.route[8].tasks.find(t=>t.act==="escape").pos,[72,0,57]):receiptSlot;
// Marks are the actual interactables. G and the gallery put the viewer
// on the use side, never inside the counter, lock or receiving trolley.
function taskPin(ch,t){
  if(mascotTask(ch,t))return ch.roo;
  if(t.act==="escape"&&ch.number===9)return casePin;
  return ({alarm:ch.street?.pos,lock:ch.access?.pos,aid:ch.aidbox?.home,
    triage:ch.aidbox?.drop,parcel:ch.mail})[t.act]??t.panel??t.pos;
}
const taskNames={alarm:"街角联防开关",lock:"丁香14号楼北门左侧黄铜锁",
  aid:"西药房配药台的救援药箱",triage:"北门外雨棚下的推床",parcel:"老综北二楼取 707 包裹"};
const taskKeys={alarm:"按 E 消音",lock:"瞄准后单击左键",aid:"靠近自动背上",triage:"靠近自动交接",parcel:"按 E 取件"};
function taskHint(ch,t){
  if(t.act==="switch")return t.hint;
  if(t.act==="lock")return "穿过中庭　对准北门左侧的黄铜挂锁　单击鼠标左键打断";
  if(t.act==="parcel")return "到老综北二楼快递站　靠近柜台按 E 取回 707 的包裹";
  if(t.act==="aid")return "从南门进大厅右转　靠近西药房配药台自动背上药箱";
  if(t.act==="triage")return "带药箱出北门　靠近雨棚下的推床自动交接";
  const key=({timer:"paper",confirm:"switch",escape:"case",room:"toy",call:"radio"})[t.act]??t.act;
  return ch.objectives?.[key]||t.hint||t.text;
}
const gateNotice={1:"到行政楼南厅按 E 送电",2:"到终南游泳馆地下按 E 排水",
  4:"到街角联防开关按 E 消音",5:"瞄准北门左侧的黄铜锁并单击左键",
  9:"完成论文护送",11:"把西药房的药箱送到北门外推床",13:"到老综北二楼按 E 取包裹",14:"在 707 左室按 E 带走袋鼠"};
const toyPending=()=>mode===14&&!collected.toy;
const brief=text=>text.replace(/[“”‘’]/g,"").replace(/[。！，、？?·]+/g,"　").trim();
const canLabel=(f,i)=>f.labels[i].replace(/\s*·\s*/g,"").replace(/[?？]/g,"");
const fuelSpots=f=>mode===15&&gas&&chapter.fuel===f?gas.spots:f.homes;
let placeIndex=-1;
function useAction(key,label,act){
  interact={key,label:brief(label),act};
}
function fuelTarget(){
  const q=chapter.fuel;
  if(!gas.live)return {text:"西看台下的电台",hint:"按 E 呼叫接应　到操场和球场找油桶",pos:q.receiver,act:"call"};
  if(gas.complete)return {text:"到西北门军车旁集合",hint:"沿西看台向北走　到军车旁自动撤离",pos:q.exit,act:"exfil"};
  if(gas.held!==null)return {text:"回发电机旁加油",hint:"对准加注口按住鼠标左键　途中按 E 放下",pos:q.port,act:"pour"};
  let id=0,best=Infinity;
  gas.spots.forEach((p,i)=>{
    if(!gas.left.has(i))return;
    const d=dist(p,player.at);
    if(d<best){best=d;id=i;}
  });
  return {text:gas.dropped.has(id)?"放下的油桶 "+(id+1):canLabel(q,id),hint:"按 E 提起任意一桶　送回西看台的发电机",pos:gas.spots[id],act:"pick",id};
}
let collected={mail:false,toy:false},bonusUsed=new Set(),accessOpen=false;
let escortFinished=false;
let routePicked=null,drainAt=-1,cabinetAt=-1,receiptAt=-1;
const nextHard=i=>chapter.required.find(q=>q>=i)??chapter.tasks.length;
const shiftItem=(id,hide=true)=>{view.movers[id]=hide?[0,0,-40000]:[0,0,0];view.shadowDirty=dirt=true;};
function opengate(){
  if(phase()||toyPending())return;
  if(mode===2 && !accessOpen)drainAt=clock;
  accessOpen=true;
  shiftItem("xd_lane_gate");
}
// Share the compass position with mission feedback. Pickup hides a can
// immediately, while only a completed pour advances the count.
function missionReadout(){
  const el=$("timer"),timed=mode===9&&seconds>0;
  const fueling=mode===15&&gas?.live&&!gas.complete;
  el.hidden=!(timed||fueling);
  $("compass").hidden=!el.hidden;
  $("hud").classList.toggle("metered",!el.hidden);
  if(el.hidden){el.textContent="";return;}
  const whole=Math.ceil(seconds),total=chapter.fuel?.need;
  el.dataset.display=timed?"time":"fuel";
  el.setAttribute("role",timed?"timer":"status");
  el.setAttribute("aria-label",timed?"护送剩余时间":"已加注油桶数");
  el.textContent=timed?Math.floor(whole/60)+":"+fmt(whole%60):(total-gas.left.size)+" / "+total;
}
function refreshTask(){
  if(!chapter)return;
  missionReadout();
  if(!mode){
    $("chapter").textContent="校园漫游";
    $("kind").textContent="长安校区　/　自由查看";
    $("task").textContent=db.places[placeIndex]?.[0]??resetPoint?.title??"长安校区";
    $("hint").textContent="按 M 搜索地点或切换战役章节";
    $("progress").replaceChildren();
    goal=null;
    return;
  }
  if(toyPending()){
    goal={text:"707 左室的袋鼠肥嘟嘟",hint:"海棠18号楼七层　靠近袋鼠按 E 带走",pos:chapter.roo,act:"room"};
  }else goal=phase()??(gas?fuelTarget():{text:"进安全屋集合",hint:mode===14?"出门左转沿南廊向西　从西南角下楼，沿海棠7号楼和10号楼之间的路往西走":"走进安全屋　回身按 E 关门",pos:chapter.end,act:"change"});
  const title=fmt(mode)+"　"+chapter.name;
  $("chapter").textContent=title;
  if(detailView && detailView.mode===mode){
    $("kind").textContent="建筑近景";
    $("task").textContent=detailView.name;
    $("hint").textContent=detailView.note;
    $("progress").replaceChildren();
    return;
  }
  const n=chapter.required.length;
  if(gas?.live)$("kind").textContent="北操场　"+(gas.complete?"撤离":gas.held===null?"收集汽油":"携带油桶");
  else $("kind").textContent=seconds>0?"取回论文　护送中":mode===14&&collected.toy?"707　已带上肥嘟嘟":mode===13&&collected.mail?"驿站　携带 707 包裹":goal.act==="triage"?"校医院　携带救援药箱":"战役预览　"+(phase()?"当前任务":gas?"呼叫救援":"安全屋");
  $("task").textContent=brief(taskNames[goal.act]||goal.text);
  $("hint").textContent=brief(taskHint(chapter,goal));
  const parts=gas?.live?0:n+1,done=chapter.required.filter(i=>i<step).length;
  $("progress").replaceChildren(...Array.from({length:parts},(_,i)=>{
    const bar=document.createElement("i");bar.className=i<done?"done":i===done?"now":"";return bar;
  }));
}
function advance(){
  if(toyPending())return;
  const t=phase();if(!t)return;
  interact=null;
  if(t.act==="timer"){
    seconds=paperSeconds;shiftItem("xd_paper");shiftItem("xd_packet");signalLight(t.pos);
  }else if(t.act==="escape"){
    escortFinished=true;
    seconds=-1;shiftItem("xd_packet",false);signalLight(t.pos,1.5);prompt("论文已交　从东穿堂向北撤离");
  }else if(t.act==="confirm")prompt("回路已接通　把论文送到南侧林道收件箱");
  else if(t.act==="switch"){
    signalLight(t.panel);
    prompt(mode===2?"排水泵已启动　从设备层南口上楼撤离":"路闸已开　去远望谷东北平台下的安全屋");
  }else if(t.act==="alarm"){
    bump=0;signal=null;prompt("联防警报已关闭　从小区出口撤离");
  }else if(t.act==="lock"){
    shiftItem("xd_lock");prompt("挂锁已断　穿过北门去丁香餐厅");
  }else if(t.act==="aid"){
    shiftItem("xd_aidbox");prompt("已背上救援药箱　从北门出去找雨棚下的推床");
  }else if(t.act==="triage"){
    const {home,drop}=chapter.aidbox;
    view.movers.xd_aidbox=minus(drop,home);view.shadowDirty=true;
    prompt("药箱已交接　路闸已开");
  }else if(t.act==="parcel"){
    collected.mail=true;shiftItem("xd_express");prompt("已取回 707 的包裹　往西穿过新综");
  }
  step=nextHard(step+1);
  if(!phase()&&chapter.access)opengate();
  dirt=true;refreshTask();
}
function extras(){
  if(!mode||interact)return;
  if(chapter.stacks&&!bonusUsed.has("optics")&&proximity(chapter.stacks.cache,76,64)&&player.at[0]>chapter.stacks.cache[0]){
    useAction("E","安装激光瞄具",()=>{
      bonusUsed.add("optics");signalLight(chapter.stacks.cache,.68);
      prompt("实机可为主武器安装激光瞄具　当心隔墙另一侧");
    });return;
  }
  if(chapter.printer&&!bonusUsed.has("reprint")&&player.at[1]>chapter.printer.pos[1]+8&&proximity(chapter.printer.pos,73,57)){
    useAction("E","补打回执",()=>{
      bonusUsed.add("reprint");receiptAt=clock;
    });return;
  }
  if(chapter.cabinet&&!bonusUsed.has("xd_reserve")&&proximity(chapter.cabinet.pos,79,66)){
    useAction("E","拉下应急柜开关",()=>{
      bonusUsed.add("xd_reserve");cabinetAt=clock;signalLight(chapter.cabinet.pos,2.6);
      prompt(mode===11?"实机里柜中有两个急救包和一台除颤器。":"实机里柜中有急救包、土制炸弹和止痛药。");
    });return;
  }
  if(canTakeToy()){
    useAction("E","带上袋鼠肥嘟嘟",()=>{
      if(!canTakeToy())return;
      collected.toy=true;shiftItem("xd_plush");shiftItem("xd_rescue_roo");
      advance();
      prompt(collected.mail?"707 已签收　实机中小行李箱上有肾上腺素":"已带上肥嘟嘟　前往安全屋");
    });return;
  }
  for(const q of chapter.bonus){
    if(bonusUsed.has(q.tag)||!proximity(q.pos,92,84))continue;
    const book=q.tag==="egg_reader";
    useAction("E",book?"归还借书":"按取餐铃",()=>{
      bonusUsed.add(q.tag);
      signalLight(q.pos,2.4);
      if(book){
        shiftItem("egg_reader");shiftItem("egg_slip",false);
        prompt("书架尽头的灯亮了，露出一张借阅卡。");
      }else prompt("隔窗传来一声轻响。游戏中窗口会送出一瓶止痛药。");
    });
    return;
  }
  for(const b of chapter.boards)if(proximity(b.at,100,138)){
    useAction("M","展开疏散图",openMap);return;
  }
}
function inside707(pos){
  const [x,y,z]=player.at.map((v,i)=>v-pos[i]);
  return Math.abs(z)<90 && Math.abs(x)<100 && y<=140 && y> -161;
}
function canTakeToy(){
  if(!toyPending()||player.fly||!inside707(chapter.tasks[0].pos))return false;
  const eye=plus(player.at,[0,0,player.height]),target=plus(chapter.roo,[0,0,18]);
  const look=basis(player.yaw,player.pitch)[0],line=target.map((v,i)=>v-eye[i]);
  const d=Math.hypot(...line);
  if(d>104||d<.05||Math.abs(line[2])>47||line.reduce((s,x,i)=>s+x*look[i],0)<=.94*d)return false;
  // Mirror the in-game USE test, ending just before the physical button.
  for(let t=0;t<d-17;t+=2){
    const [x,y,z]=eye.map((v,i)=>v+t*line[i]/d),planes=column(x,y,.15);
    for(let i=0;i<planes.length;i+=2)if(z>planes[i]&&z<planes[i+1])return false;
  }
  return true;
}
function clearApproach(eye,ray,limit){
  for(let t=1;t<limit;t+=2){
    const z=eye[2]+ray[2]*t,planes=column(eye[0]+ray[0]*t,eye[1]+ray[1]*t,.12);
    for(let i=0;i<planes.length;i+=2)if(z>planes[i]&&z<planes[i+1])return false;
  }
  return true;
}
function withinAid(q,pickup){
  // transit.nut uses the case itself for range and visibility. The marked
  // standing spot supplies the walkable height, not an alternate pickup.
  const floor=pickup?chapter.aidbox.stand:chapter.aidbox.finish;
  if(pickup&&player.at[1]<q[1]+8)return false;
  if(Math.abs(player.at[2]-floor[2])>(pickup?27:28)||xyDistance(player.at,q)>(pickup?78:98))return false;
  const eye=plus(player.at,[0,0,player.height]);
  const line=minus(q,eye),d=Math.hypot(...line);
  return Math.abs(line[2])<=71&&(d<16||clearApproach(eye,unit(line),d-7));
}
function canHitLock(){
  if(mode!==5||phase()?.act!=="lock"||player.fly||paused||busy)return false;
  const pin=chapter.access.pos;
  const eye=plus(player.at,[0,0,player.height+eyeBob+headEase]);
  const ray=basis(player.yaw,player.pitch)[0];
  if(eye[1]>=pin[1]-5||ray[1]<=0)return false;
  // Intersect the same brass lock volume as padlock.install, from inside
  // the courtyard. A click beside the shackle or through a wall is a miss.
  let near=0,far=Infinity;
  const half=[10,5,14];
  for(let i=0;i<3;i++){
    const d=pin[i]-eye[i],r=half[i],v=ray[i];
    if(Math.abs(v)<1e-7){if(Math.abs(d)>r)return false;continue;}
    const a=(d-r)/v,b=(d+r)/v;
    near=Math.max(near,Math.min(a,b));far=Math.min(far,Math.max(a,b));
    if(near>far)return false;
  }
  return clearApproach(eye,ray,near-.35);
}
function shootLock(){
  if(canHitLock()){advance();return true;}
  return false;
}
function objectiveAction(t){
  const q=taskPin(chapter,t);
  if(t.act==="lock"){
    if(canHitLock())useAction("左键","打断黄铜挂锁",shootLock);
  }else if(t.act==="alarm"){
    if(bump<=0&&xyDistance(q,player.at)<564)signalLight(plus(q,[0,-9,36]),.52);
    if(player.at[1]>q[1]&&proximity(q,82,76))useAction("E","关闭联防警报",advance);
  }else if(t.act==="aid"||t.act==="triage"){
    if(withinAid(q,t.act==="aid"))advance();
  }else if(t.act==="parcel"){
    if(player.at[0]<q[0]&&proximity(q,90,82))useAction("E","取回 707 的包裹",advance);
  }else if(t.panel){
    if(proximity(q,110,100))useAction("E",t.act==="timer"?"带走论文并触发限时警报":
      t.act==="confirm"?"确认回路":mode===2?"启动排水泵打开南闸":"送电打开路闸",advance);
  }else if(t.act==="escape"&&proximity(t.pos,t.radius,69))advance();
}
// f.homes never moves. The map, pickup radius and outline use the same
// live point. Store points 5 HU above the model origin, as in Section.from.
function placeCan(id,p){
  gas.spots[id]=p;
  const row=view.extra.cans[id];
  row[0]=p[0];row[1]=p[1];row[2]=p[2]-5;row[3]=1;
}
function dropCan(){
  if(!gas||gas.held===null||player.fly)return;
  const [x,y,z]=player.at,dx=Math.cos(player.yaw),dy=Math.sin(player.yaw);
  // Sweep the footprint outwards. Stop at railings, walls and steep drops
  // instead of snapping through them or placing a can in mid-air.
  let spot=null;
  for(let d=0;d<=48;d+=6){
    const a=x+dx*d,b=y+dy*d,q=ground(a,b,z,12,30,12);
    if(!q.clear||z-q.floor>14)break;
    if(d<18||gas.spots.some((v,i)=>gas.left.has(i)&&i!==gas.held&&Math.abs(q.floor-v[2])<30&&xyDistance(v,[a,b])<26))continue;
    const flat=ground(a,b,q.floor,.1,30,1);
    if(flat.clear&&Math.abs(flat.floor-q.floor)<1)spot=[a,b,q.floor+5];
  }
  if(!spot){prompt("面向空地再放下油桶");return;}
  const id=gas.held;
  placeCan(id,spot);gas.dropped.add(id);gas.held=null;
  refreshTask();dirt=true;
}
// Same-side use as the generator. Reject a press from the far side
// or outside the mat and cancel an interrupted pour without using a can.
let holdPour=null;
function pouringAtPort(){
  if(paused||player.fly||mode!==15||!gas?.live||gas.held===null||gas.complete||busy)return false;
  const p=chapter.fuel.port;
  if(player.at[1]>=p[1]-9||!proximity(p,63,76))return false;
  const line=minus(p,plus(player.at,[0,0,player.height]));
  return dot(line,basis(player.yaw,player.pitch)[0])>.86*Math.hypot(...line);
}
function endPour(){
  if(!holdPour)return;
  holdPour=null;
  $("action").style.removeProperty("--fill");
}
function finishPour(){
  if(!pouringAtPort())return;
  endPour();
  gas.left.delete(gas.held);gas.dropped.delete(gas.held);gas.held=null;gas.complete=!gas.left.size;
  interact=null;refreshTask();dirt=true;
}
function startPour(){
  if(!holdPour&&pouringAtPort())holdPour={can:gas.held,elapsed:0};
}
function tickPour(dt){
  if(!holdPour)return;
  if(!pouringAtPort()||gas.held!==holdPour.can){endPour();return;}
  holdPour.elapsed+=dt;
  if(holdPour.elapsed+1e-6>=chapter.fuel.pour){finishPour();return;}
  $("action").style.setProperty("--fill",Math.floor(100*holdPour.elapsed/chapter.fuel.pour)+"%");
}
function updateGas(){
  const f=chapter.fuel;
  if(!gas.live){
    if(proximity(f.receiver,112,123))useAction("E","使用电台",()=>{
      gas.live=true;dirt=true;refreshTask();
    });
  }else if(gas.complete){
    if(!gas.finished&&!player.fly&&f.boarding.some(b=>player.at.every((v,i)=>v>=b[i]&&v<=b[i+3]))){
      prompt("已完成 15 章路线演练　联机时请等队友到军车旁集合",6);
      gas.finished=true;openMap();
    }
  }else if(gas.held!==null){
    if(pouringAtPort())useAction(holdPour?"左键":"E",holdPour?"正在加注　松开可中止":"快捷演练　按住鼠标左键两秒加注",holdPour?()=>{}:finishPour);
    else if(proximity(f.port,63,76)&&player.at[1]<f.port[1]-9)useAction("E","放下油桶　看向加注口可加油",dropCan);
    else useAction("E","放下油桶",dropCan);
  }else{
    let target=null;
    for(const i of gas.left){
      const p=gas.spots[i];
      if(proximity(p,105,96)&&(target===null||dist(player.at,p)<dist(player.at,gas.spots[target])))target=i;
    }
    if(target!==null)useAction("E","提起油桶",()=>{
      gas.held=target;const row=view.extra.cans[target];if(row)row[3]=0;dirt=true;
      refreshTask();
    });
  }
}
function logic(dt){
  if(detailView&&(detailView.mode!==mode||xyDistance(player.at,detailView.at)>76)){
    detailView=null;refreshTask();
  }
  interact=null;
  if(refugeDoor?.handoff())return;
  tickPour(dt);
  if(seconds>0){
    const before=Math.ceil(seconds);
    seconds-=dt;
    if(seconds<=0){
      beginCut();
    }
    if(before!==Math.ceil(seconds))missionReadout();
  }
  if(retry>0){
    retry-=dt;dirt=true;
    if(retry<=0)restart();
    return;
  }else if(!player.fly){
    const now=phase();
    if(now)objectiveAction(now);
    else if(gas){
      // Use one suggested can for the HUD, the map and G. It is a choice,
      // not an ordered checkpoint. Crossing the field changes the nearest.
      if(goal?.act==="pick"&&fuelTarget().id!==goal.id)refreshTask();
      updateGas();
    }
    else refugeDoor?.offer();
    extras();
    if(!interact)for(const leaf of allHinges)if(leaf.usable()){
      useAction("E",leaf.to===0?"开门":"关门",()=>leaf.toggle());break;
    }
    if(!interact){
      for(const elevator of lifts){
        if(elevator.here()){
          if(elevator.level===elevator.to)useAction("1–7","选层　·　按 E 去"+(elevator.level===6?"一":"七")+"楼",()=>elevator.select(elevator.level===6?0:6));
          break;
        }
        const near=elevator.landing();
        if(near!==-1&&near!==elevator.level&&elevator.level===elevator.to){
          useAction("E","呼叫电梯",()=>elevator.select(near));break;
        }
      }
    }
    if(mode&&!interact) {
      for(const a of chapter.alarms)if(proximity(a,162)&&!clocks.includes(a)){
        useAction("E","试响车辆警报",()=>{
          clocks.push(a);signalLight(plus(a,[0,0,60]),7);
          prompt("游戏中碰响警报会引来尸潮");
        });break;
      }
      if(!interact)for(const p of chapter.rescues)if(proximity(p,123)){
        useAction("E","查看营救室说明",()=>prompt("队友阵亡后，导演会选择合适的营救室。听到呼救再开门。",5));break;
      }
    }
  }
  const el=$("action");
  $("cross").classList.toggle("onLock",interact?.act===shootLock);
  el.hidden=!interact;
  if(interact&&interact.label!==el.dataset.prompt){
    el.dataset.prompt=interact.label;
    const k=document.createElement("kbd");k.textContent=interact.key;
    el.replaceChildren(k,document.createTextNode(interact.label));
  }
  if(bump>0){
    bump=Math.max(0,bump-dt);dirt=true;
  }
}
function resetRun(){
  if(document.body.classList.contains("cut"))endCut();
  endPour();
  const active=!!mode;
  step=active?nextHard(0):0;seconds=-1;retry=0;bump=0;clocks=[];interact=null;
  escortFinished=false;
  $("cross").classList.remove("onLock");
  accessOpen=false;drainAt=-1;cabinetAt=-1;receiptAt=-1;bonusUsed=new Set();
  if(mode<14)collected.mail=false;
  if(mode<15)collected.toy=false;
  gas=mode===15?{live:false,left:new Set(chapter.fuel.homes.keys()),spots:[],dropped:new Set(),held:null,complete:false}:null;
  missionReadout();
  if(gas)chapter.fuel.homes.forEach((p,i)=>placeCan(i,p));
  initLifts();
  if(mode===15)shiftItem("xd_plush",!collected.toy);
  if(mode===9)shiftItem("xd_packet");
  if(mode===8)shiftItem("egg_slip");
  keys.clear();
  if(player.fly){player.fly=false;fly(false,false);}
}
function restart(){
  clearTimeout(prompt.handle);$("note").classList.remove("visible");$("note").textContent="";
  resetRun();
  if(mode){
    const target=chapter.start;
    teleport(target,chapter.angle*rad,mode===1?.028:0);
  }else if(placeIndex>=0)spot(placeIndex);
  else if(resetPoint?.survey){
    fly(true,false);
    teleport(resetPoint.at,resetPoint.yaw,resetPoint.pitch,false);
  }else teleport(resetPoint.at,resetPoint.yaw);
}
function spot(i){
  placeIndex=i;
  // Legacy entry bookmarks contain only x, y and yaw. Snap from grade,
  // otherwise an undefined height poisons the camera and hull query.
  const [title,x,y,yaw,z=0]=db.places[i];
  teleport([x,y,z],yaw*rad,0,true);
  resetPoint={at:[x,y,z],yaw:yaw*rad};
}
// Look along the projection used by the campus website. A free camera
// starts above the roofs and looks straight at the named site, even when
// the nearest walking entrance is in a different block.
async function surveySpot(i){
  const [title,x,y]=db.survey[i],yaw=2.856;
  // Frame the courts as pairs and include the top of the observation tower.
  // The very long E wing is best seen in context with D and F.
  const plaza=[34,35,36,38,50,52,57,60,61,129,131,133].includes(i);
  const compound=[15,20,24,25,31,32,33,37,41,42,43,45,49,55,126,127,130,132].includes(i);
  const tower=i===55||i===34, pitch=tower?-.91:-1.025;
  const height=plaza?6850:compound?5240:4020;
  const reach=(height+64-(tower?1220:i===133?840:370))/-Math.tan(pitch);
  const at=[x-reach*Math.cos(yaw),y-reach*Math.sin(yaw),height];
  await enter(0,-1,at);
  resetPoint={survey:true,at,yaw,pitch,title};
  light(0);view.torch=false;
  teleport(at,yaw,pitch,false);
}
async function enter(n,place=-1,pt=null){
  const current=++transition;busy=true;
  const changed=!chapter||n!==mode;
  try{
    if(changed&&!await view.overlay(n))return;
    if(current!==transition)return;
    mode=n;chapter=db.route[Math.max(mode-1,0)];
    grids.length=0;
    grids.push(mode?new Solids(view.extra.info):campusGrid);
    placeIndex=place;
    if(!mode&&place<0)resetPoint={at:pt||db.route[0].start,yaw:Math.PI};
    restart();
    if(mode&&pt)teleport(pt,player.yaw);
    if(!mode&&pt&&place>=0)teleport(pt,player.yaw);
    if(!mode&&pt&&place<0){
      player.fly=true;fly(true,false);teleport([pt[0],pt[1],Math.max(1230,pt[2])],-Math.PI*.5,-.8,false);
    }
    if(ready)closeMap();
    // The chapter strip already identifies the current map.
    dirt=true;
  }finally{if(current===transition)busy=false;}
}
// Chapter bookmarks represent a complete scene, including its quest state.
// Switching between the desk, circuit, drop box and exit must be reversible.
function previewEscort(next){
  const taken=chapter.tasks.findIndex(t=>t.act==="timer")<next;
  const delivered=chapter.tasks.findIndex(t=>t.act==="escape")<next;
  seconds=taken&&!delivered?paperSeconds:-1;
  shiftItem("xd_paper",taken);
  shiftItem("xd_packet",!delivered);
  shiftItem("xd_lane_gate",delivered);
  accessOpen=delivered;
  bump=0;signal=null;
}
// These human-height bookmarks use world coordinates from the chapter mesh.
// Entering from the gallery restores only the relevant optional interaction.
function visitVista(v,matchLight=false){
  if(!v||v.ch!==mode)return;
  if(v.pin==="door"||v.pin==="alarm")visitPin(v.pin);
  const [x,y,z,a,b]=v.pos;
  teleport([x,y,z],a*rad,-b*rad,true);
  if(matchLight){light(v.night);view.torch=!!v.torch;}
  refreshTask();logic(.01);dirt=true;
}
function faceTask(t){
  const q=taskPin(chapter,t),box=chapter.aidbox;
  const p=({alarm:chapter.street?.stand,aid:box?.stand,triage:box?.finish})[t.act]??t.pos;
  teleport(p,ang(p,q),Math.atan2(q[2]-p[2]-64,Math.max(1,xyDistance(p,q))));
  logic(0);dirt=true;
}
function visitPin(key,i=0){
  if(key.startsWith("view-")){
    visitVista(db.vistas?.find(s=>s.ch===mode&&s.id===key.slice(5)));
    return;
  }
  const ch=chapter;
  if(!mode)return;
  let p,q,down=.0;
  const fixtures={
    "5-shutter":[13668,8499,6,55,-9],
    "5-breaker":[7256,18355,6,150,3],
    "10-handle":[37900,35738,6,135,-10]
  };
  const pose=fixtures[mode+"-"+key];
  if(pose){
    teleport(pose.slice(0,3),pose[3]*rad,pose[4]*rad,true);
    const [name,note]={
      shutter:["安全屋内侧卷帘","这扇门已封闭　任务挂锁在丁香北门"],
      breaker:["配电箱","查看六个拨片和箱门锁芯"],
      handle:["信远教室","侧看门把、锁芯和合页"]
    }[key];
    detailView={name,note,mode,at:player.at.slice()};
    light(.51);view.torch=true;refreshTask();logic(.01);dirt=true;return;
  }
  if(ch.roomViews&&Object.hasOwn(ch.roomViews,key)){
    const [x,y,z,a,b,t]=ch.roomViews[key];
    teleport([x,y,z],a*rad,b*rad,true);
    light(t);view.torch=false;
    refreshTask();logic(.01);dirt=true;return;
  }
  if(key==="timeout"&&mode===9){beginCut();return;}
  if(key==="site"){
    const t=ch.tasks[i];if(!t)return;
    if(mascotTask(ch,t))return visitPin("toy");
    // Browsing a later landmark never completes an objective. Allow the
    // three escort scenes to be replayed only after an actual handoff.
    if(mode===9&&escortFinished){step=nextHard(i);previewEscort(step);}
    if(taskNames[t.act])return faceTask(t);
    refreshTask();inspectStation(t);return;
  }
  const action=key==="pack"?"parcel":key==="access"&&mode===5?"lock":key;
  if(taskNames[action]){
    const t=ch.tasks.find(row=>row.act===action);
    if(t)return faceTask(t);
  }
  if(key==="access"&&ch.access){
    q=ch.access.pos;p=ch.access.stand;down=-.28;
  }else if(key==="door"){
    const r=ch.shelters.find(b=>b[3]);if(!r)return;
    const a=r[2]*rad;
    p=[r[0]-Math.cos(a)*136,r[1]-Math.sin(a)*136,6];
    q=[r[0],r[1],60];
    if(mode===9&&escortFinished){step=ch.tasks.length;previewEscort(step);}
    else if(phase())prompt("还有任务未完成　按 G 到当前目标附近");
  }else if(key==="printer"&&ch.printer){
    p=ch.printer.at;q=ch.printer.pos;down=-.393;
  }else if(key==="meet"&&mode===1){
    p=[40686,25417,778];q=[41175,25527,838];down=-.09;
  }else if(key==="lounge"&&mode===1){
    p=[40966,25633,934];q=[41213,25440,982];down=-.111;
  }else if(key==="alumni"&&mode===1){
    p=[40929,27582,310];q=[40921,26755,366];down=-.094;
  }else if(key==="kit"&&ch.cabinet){
    p=plus(ch.cabinet.at,mode===10?[0,30,0]:[-30,0,0]);
    q=ch.cabinet.pos;down=.004;
  }else if(key==="rig"&&mode===10){
    p=[41225,31427,778];q=[41032,31375,838];down=-.1745;
  }else if(key==="ward"&&mode===11){
    p=[43932,46380,466];q=[43772,46380,520];down=-.127;
  }else if(key==="gallery"&&mode===8){
    p=[17838,26436,9];q=plus(p,[290,0,64]);down=0;
  }else if(key==="atrium"&&mode===8){
    p=[21177,26400,8];q=plus(p,[290,168,230]);down=.66;
  }else if(key==="desk"&&mode===11){
    p=[44643,45732,154];q=[44585,45579,198];down=-.105;
  }else if(key==="west"&&mode===2){
    p=[40590,11592,6];q=[40994,11886,115];down=.208;
  }else if(key==="plant"&&mode===2){
    p=[44936,11728,-175];q=[44822,11962,-135];down=-.105;
  }else if(key==="pool"&&mode===2){
    p=[43896,12423,17];q=[42760,12996,4];down=-.13;
  }else if(key==="train"&&mode===2){
    p=[45218,12392,6];q=[44688,12720,-15];down=-.21;
  }else if(key==="openpool"&&ch.ladders?.[0]?.[5]){
    p=[2734,35044,2];q=[3193,36125,8];down=-.052;
  }else if(key==="lift"&&mode===14){
    const l=lifts.find(car=>car.id==="ht18_se_");if(!l)return;
    p=[l.x-l.side*43,l.y+l.side*6,14+l.z];
    q=[l.x+l.side*92,l.y+l.side*54,p[2]+56];down=-.065;
  }else if(key==="rail"&&mode===2&&ch.ladders?.length){
    const [x,y,k,z,deck,east]=ch.ladders[0];
    p=[x+(east?1:0)*135*k,y+(east?0:1)*135*k,z+1];
    q=[x,y,deck];down=.047;
  }else if(key==="pour"&&ch.fuel){
    q=ch.fuel.port;p=plus(q,[16,-146,-56]);down=-.25;
  }else if(key==="radio"&&ch.fuel){
    q=ch.fuel.receiver;p=plus(q,[15,-80,-55]);down=-.12;
  }else if(key==="field"&&ch.fuel){
    p=[278,44150,192];q=[1750,43643,26];down=-.14;
  }else if(key==="meal"&&[5,12,14].includes(mode)){
    const meal={
      5:[[12334,17152,6],129,0],
      12:[[31924,41924,6],112,-3],
      14:[[14144,45668,206],152,-3]
    }[mode];
    p=meal[0];q=plus(p,[190*Math.cos(meal[1]*rad),190*Math.sin(meal[1]*rad),0]);down=meal[2]*rad;
  }else if(key==="room"&&[7,8,10].includes(mode)){
    let yaw=0;
    if(mode===7){p=[14688,29664,310];yaw=0;down=.025;}
    if(mode===8){p=[18452,26355,310];yaw=-35;down=-.065;}
    if(mode===10){p=[40223,31204,310];yaw=124;down=-.14;}
    q=plus(p,[170*Math.cos(yaw*rad),170*Math.sin(yaw*rad),0]);
  }else if(key==="mural"&&ch.mural){
    p=ch.mural.view;q=ch.mural.wall;down=Math.atan2(q[2]-p[2]-64,xyDistance(p,q));
  }else if(mode===14&&["room","twin","balcony","clockview","foyer","vanity","stalls","wc","window","leftwc","rightwc"].includes(key)){
    // A side door in each long wall. A turn inside the room faces daylight.
    const [x,y,h]=ch.tasks[0].pos;
    const [dx,dy,a,tilt]={
      room:[116,0,180,-5],twin:[428,0,0,-6],balcony:[0,-102,90,-3],clockview:[0,239,108,-17],
      foyer:[272,-222,90,-4],vanity:[286,36,138,-13],
      stalls:[227,86,12,-9],wc:[272,96,90,-2],window:[272,158,90,-1],
      leftwc:[272,213,180,-10],rightwc:[272,213,0,-10]
    }[key];
    p=[x-dx,y-dy,h];q=plus(p,[-210*Math.cos(a*rad),-210*Math.sin(a*rad),62]);down=tilt*rad;
  }else if(key==="toy"&&ch.roo){
    q=ch.roo;
    p=plus(q,[0,-79,-28]);down=-.26;
    if(mode===14){p=[q[0]-78,q[1],ch.tasks[0].pos[2]];down=-.206;}
    if(mode===15)p[2]=0;
  }else if(key==="board"){
    const b=ch.boards[i];if(!b)return;
    q=b.at;
    const a=b.face<2?[b.face?1:-1,0]:[0,b.face===2?-1:1];
    p=plus(q,[a[0]*96,a[1]*96,-75]);
    down=Math.atan2(q[2]-p[2]-64,96);
  }else if(key==="stacks"&&ch.stacks){
    q=ch.stacks.note;p=plus(q,[55,-120,310-q[2]]);down=-.06;
  }else if(key==="optics"&&ch.stacks){
    q=ch.stacks.cache;p=plus(q,[51,6,310-q[2]]);down=-.33;
  }else if(key==="books"||key==="bell"){
    if(!ch.bonus.length)return;
    q=ch.bonus[0].pos;
    p=mode===8?plus(q,[63,0,309-q[2]]):plus(q,[0,-61,6-q[2]]);
    down=-.15;
  }else if(key==="dial"&&mode===9){
    p=[26370,29760,0];q=[25642,30131,2160];down=58*rad;
  }else if(key==="paper"&&mode===9){
    step=nextHard(0);previewEscort(step);
    q=ch.tasks[1].panel;p=ch.tasks[1].pos;down=-.29;
  }else return;
  teleport(p,ang(p,q),down,true);
  refreshTask();logic(.01);dirt=true;
}
function inspectStation(t=phase()){
  if(!t)return;
  const target=t.panel??t.pos;
  let i=t.step;
  while(i>0){
    const q=chapter.route[--i];
    if(xyDistance(q,target)>400||Math.abs(q[2]-t.pos[2])>44){i++;break;}
    if(xyDistance(q,target)>Math.max(139,t.radius+18))break;
  }
  const land=chapter.route[i];
  const p=land&&xyDistance(land,t.pos)<445&&Math.abs(land[2]-t.pos[2])<48?land:t.pos;
  teleport(p,ang(p,target),Math.atan2((t.panel?-14:-28),Math.max(72,xyDistance(p,target))));
  prompt(t.text+(t.hint?"　·　"+t.hint:""),3);
}
function jumpTo(){
  endPour();
  if(!mode||!goal){openMap();return;}
  if(player.fly){player.fly=false;fly(false,false);}
  if(toyPending()){visitPin("toy");return;}
  if(goal.act==="change"){visitPin("door");return;}
  const t=phase(),q=goal.pos;
  if(t&&taskNames[t.act])return faceTask(t);
  let p=chapter.route[Math.max(0,(t?.step??chapter.route.length-1)-1)];
  if(gas&&!t){
    const z=q[2]-(goal.act==="pick"?(gas.dropped.has(goal.id)?5:23):goal.act==="exfil"?0:56);
    p=goal.act==="pour"?[q[0],q[1]-40,z]:[q[0]+64,q[1],z];
  }else if(t?.panel)p=t.pos;
  else if(dist(p,q)>Math.min(112,t?.radius??105)||Math.abs(p[2]-q[2])>53)p=q;
  teleport(p,ang(p,t?.panel??q),goal.act==="pick"?-.44:-.06);
  dirt=true;
}


const amber="#c6b18a",mist="#91b2b0",alert="#bd8278",green="#a4b190",paper="#ece3cd",violet="#b7a3b0";
// Only mandatory actions lead the run. Browsing a different chapter shows
// its first objective, with no progress or height inherited from this one.
function mapObjective(ch){
  if(!ch)return null;
  const live=!mapOnly&&ch===chapter&&mode===ch.number;
  const i=live?step:ch.required[0],t=ch.tasks[i];
  let q=ch.end,act="change",label="进安全屋",floor="";
  if(ch.fuel){
    if(live&&gas.finished)return null;
    const next=live?fuelTarget():{act:"call",pos:ch.fuel.receiver};
    act=next.act;q=next.pos;
    label=act==="call"?"西看台呼叫救援":act==="pour"?"回发电机加油":
      act==="pick"?"可取 "+(next.id+1)+" 号桶":"到西北门撤离";
  }else if(t){
    act=t.act;q=taskPin(ch,t);
    label=taskNames[act]||({timer:"礼仪广场取稿",confirm:"E 楼一层西穿堂通电",escape:"南侧林道交稿",
      room:"七层 707 左室带走肥嘟嘟",switch:ch.number===2?"终南游泳馆地下设备层排水":"行政楼一层南厅送电"})[act]||t.text;
    // The plaza is almost level with the building. Explicitly indicate the
    // through-passage floor even before the player reaches the E wing.
    if(live&&!player.fly&&(act==="confirm"||Math.abs(t.pos[2]-player.at[2])>90))
      floor=act==="room"?"7F":act==="parcel"?"2F":t.pos[2]<0?"B1":act==="timer"?"平台":"1F";
  }
  return {live,act,q:act==="exfil"?ch.end:q,pos:q,label,floor};
}
const bounds=db.chart_info.bounds;
const mapState={x:0,y:0,unit:1,tab:1,select:1,at:null,w:0,h:0,pins:[],drag:null,search:[]};
const atlasShown=()=>!$("atlas").hidden;
const sleepControl=()=>{
  paused=atlasShown()||!$("dialog").hidden;
  if(paused){endPour();keys.clear();document.exitPointerLock?.();drag=null;}
  if(!paused&&ready){$("world").focus({preventScroll:true});dirt=true;}
};
function closeMap(){
  if(mapOnly)return;
  $("atlas").hidden=true;sleepControl();
}
function openMap(){
  if(!ready&&!mapOnly)return;
  $("dialog").hidden=true;
  $("atlas").hidden=false;
  sleepControl();
  const a=mapState;
  a.select=mode||Math.max(0,placeIndex);a.tab=mode?1:0;
  if(mapOnly){a.tab=1;a.select=1;$("closeMap").hidden=$("go").hidden=true;}
  $("query").value="";a.at=null;
  mapSize();catalog();
  selectSite(a.select);
  if(!a.tab&&placeIndex===-1)fitAll();
  if(mapOnly)$('centre').hidden=true;
  $("choices").querySelector(".active")?.scrollIntoView({block:"nearest"});
}
const normalize=s=>s.normalize("NFKC").toLowerCase().replace(/[\s·，#／\-/号]/g,"").replaceAll("棠十八","棠18").replaceAll("f楼层","f").replaceAll("钟楼","钟塔").replaceAll("教学楼","楼").replace(/远望谷体育馆/g,"远望谷").replaceAll("体育馆","远望谷").replaceAll("老综楼","老综合楼");
function catalog(){
  const a=mapState,list=$("choices");
  list.replaceChildren();
  $("places").classList.toggle("active",!a.tab);$("chapters").classList.toggle("active",!!a.tab);
  $("find").hidden=!!a.tab;
  const phrase=normalize($("query").value);
  const labels=(db.aliases||[]).map(row=>row.map(normalize));
  function contains(key,part){
    if(!part)return true;
    for(let start=key.indexOf(part);start>=0;start=key.indexOf(part,start+1)){
      if(/^\d/.test(part) && /\d/.test(key[start-1]||""))continue;
      if(/\d$/.test(part) && /\d/.test(key[start+part.length]||""))continue;
      return true;
    }
    return false;
  }
  function match(name){
    const key=normalize(name);
    if(contains(key,phrase))return true;
    return labels.some(row=>row.some(x=>contains(key,x))&&row.some(x=>contains(x,phrase)));
  }
  const choices=(a.tab?db.route:db.places).map((p,k)=>({id:k+a.tab,title:a.tab?p.name:p[0],p}))
    .filter(({title})=>a.tab||match(title));
  a.search=choices;
  for(const {id,title,p} of choices){
    const b=button("");b.dataset.idx=id;
    const n=document.createElement("span");n.textContent=fmt(a.tab?id:id+1);
    b.append(n,document.createTextNode(title));b.classList.toggle("active",id===a.select);
    b.onclick=()=>selectSite(id);
    b.ondblclick=()=>goSelected();
    if(a.tab){
      const m=document.createElement("em");
      m.textContent=id===9?"限时":id===15?"13 桶":id===14?"707":id===mode?"当前":p.required.length?p.required.length+" 项":"通行";
      b.append(m);
    }
    list.append(b);
  }
  if(!choices.length){
    const t=document.createElement("p");t.textContent="没有找到匹配的地点";list.append(t);
    $("mapName").textContent="试试更短的关键词";
    $("mapDesc").textContent="例如钟塔、餐厅、阳台或穿堂。";
    $("go").disabled=true;
  }
}
function fitBox(l,b,r,t,space=74){
  const a=mapState;
  a.x=(l+r)/2;a.y=(t+b)/2;
  a.unit=Math.min(Math.max(50,a.w-space*2)/(r-l),Math.max(50,a.h-space*2)/(t-b));
  mapDraw();
}
function fitAll(){
  fitBox(...bounds,10);
}
function centerAt(p,span=7700){
  const a=mapState;
  a.x=p[0];a.y=p[1];a.unit=Math.min(a.w,a.h)/span;mapDraw();
}
const closeups={
  1:[["board","导览图"],["mural","留言墙"],["printer","补打回执"],["alumni","校友之家"],["meet","602 会议室"],["lounge","职工之家"],["door","安全屋"]],
  2:[["west","终南馆外"],["pool","比赛池"],["train","训练池"],["rail","池底扶梯"],["plant","泵房"],["access","路闸"]],
  5:[["lock","北门黄铜锁"],["meal","丁香餐厅"],["shutter","卷帘锁闩"],["breaker","值班室配电箱"]],
  4:[["alarm","联防消音箱"]],
  7:[["room","B 楼大教室"]],
  8:[["gallery","一层展廊"],["atrium","圆厅"],["books","还书口"],["room","借阅区"]],
  9:[["dial","钟楼"],["paper","取稿处"],["timeout","超时过场（含闪光）"]],
  10:[["room","G 楼教室"],["rig","天线实验台"],["kit","七楼应急柜"],["handle","信远教室门锁"]],
  11:[["aid","西药房"],["triage","雨棚推床"],["desk","二楼门诊"],["ward","四楼护士站"],["kit","四楼应急柜"]],
  12:[["bell","取餐铃"],["meal","竹园餐厅"]],
  13:[["pack","驿站包裹"]],
  14:[["lift","东南电梯"],["foyer","套间入口"],["room","左室门口"],["toy","肥嘟嘟"],["balcony","朝向阳台"],["clockview","阳台看钟楼"],["twin","右室"],["vanity","共用洗漱台"],["stalls","两间淋浴"],["wc","尽头窗户"],["leftwc","左侧厕所门"],["rightwc","右侧厕所门"],["meal","海棠餐厅"]],
  15:[["openpool","西门旧泳池"],["field","西看台计时台"],["radio","电台"],["pour","加注口"]],
};
for(const point of db.vistas??[]){
  if(point.pin||["community","lane","wc"].includes(point.id))continue;
  (closeups[point.ch]??=[]).push(["view-"+point.id,point.title]);
}
function renderCloseups(id){
  const el=$("views");el.replaceChildren();
  el.hidden=mapOnly||!id||!closeups[id];
  if(el.hidden)return;
  for(const [key,label] of closeups[id]){
    const b=button(label);b.dataset.pin=key;b.title="进入预览，近看"+label;
    b.onclick=()=>inspectPin(id,key);
    el.append(b);
  }
}
function chapterGuide(ch){
  if(ch.fuel)return "西看台呼叫救援　白色轮廓是未动过的油桶　橘色是放下的油桶　加满 13 桶后去西北门";
  const live=!mapOnly&&mode===ch.number;
  if(live&&accessOpen&&ch.number!==14)return ch.number===13?"已取回 707 的包裹　往西穿过新综去安全屋":"路闸已打开　前往安全屋集合";
  if(ch.number===1)return "穿过校友之家　到行政楼一楼南厅按 E 送电开闸";
  if(ch.number===2)return "从终南游泳馆下到地下设备层　按 E 启动排水泵　从南口上楼";
  if(ch.number===4)return "赶到家属区街角　按 E 关闭联防警报后从小区出口撤离";
  if(ch.number===5)return "穿过丁香14号楼中庭　对准北门左侧黄铜锁单击鼠标左键　再去丁香餐厅";
  if(ch.number===11)return live&&phase()?.act==="triage"?taskHint(ch,phase()):"进校医院一楼西药房自动背上药箱　穿过侧门从北门出去　靠近雨棚下的推床交接开闸";
  if(ch.number===13)return "到老综北二楼快递站按 E 取回 707 的包裹　再往西穿过新综";
  if(ch.number===9)return "取稿后限时 @@PAPER_TIME@@　到 E 楼西穿堂送电、交稿，全队撤过南线　尸潮持续到安全屋";
  if(ch.number===14)return mode===14&&collected.toy?"已带上肥嘟嘟　出门左转沿南廊往西走　从西南角下楼，沿海棠7号楼和10号楼之间的路往西走":"从东院口进海棠18号楼　东南角乘梯到七层　进 707 左室按 E 带走袋鼠肥嘟嘟　从西南角下楼";
  return ch.guidance||"跟随主路前往安全屋，沿线房间可自由探索";
}
function selectSite(id,fit=true){
  const a=mapState;a.select=id;a.at=null;a.focusFuel=null;
  $("mapDesc").dataset.chapter=a.tab?id:0;
  $("go").disabled=mapOnly;renderCloseups(a.tab?id:0);
  for(const el of $("choices").children)el.classList.toggle("active",Number(el.dataset.idx)===id);
  if(a.tab){
    const ch=db.route[id-1],line=ch.route.concat(ch.fuel?fuelSpots(ch.fuel):[],ch.tasks.map(t=>t.pos));
    if(!mapOnly&&mode===id)line.push(player.at);
    const xs=line.map(p=>p[0]),ys=line.map(p=>p[1]);
    $("mapName").textContent="第 "+fmt(id)+" 章　"+ch.name;
    routePicked=null;
    $("mapDesc").textContent=chapterGuide(ch);
    $("go").textContent=mode===id?"从本章起点重走":"从本章起点进入";
    if(mapOnly)bookList(ch);
    if(fit)fitBox(Math.min(...xs),Math.min(...ys),Math.max(...xs),Math.max(...ys),Math.min(105,a.h*.18,a.w*.18));
  }else{
    const [title,x,y,yaw,z=0]=db.places[id];
    $("mapName").textContent=title;
    $("mapDesc").className="";$("mapDesc").textContent=mapOnly?"拖动查看周边，点战役路线换章":"自由查看　·　移除战役临时路障　·　关闭任务计时";
    $("go").textContent="走到这里";
    if(fit)centerAt([x,y],5900);
  }
  mapDraw();
}
function showDetail(i){
  const a=mapState;if(!a.tab)return;
  a.focusFuel=null;
  const ch=db.route[a.select-1],t=ch.tasks[i];
  const p=t?taskPin(ch,t):ch.end;
  $("mapName").textContent=t?(ch.required.includes(i)?ch.required.indexOf(i)+1:ch.optional?.includes(i)?"探索":"地标")+"　"+(mascotTask(ch,t)?"707 左室的袋鼠肥嘟嘟":t.text):ch.fuel?"西北出口":"安全屋";
  const desc=t?(mascotTask(ch,t)?chapterGuide(ch):(ch.required.includes(i)?"任务　":ch.optional?.includes(i)?"自由探索　":"沿途地标　")+brief(taskHint(ch,t))):(ch.fuel?"等队伍抵达撤离区":"完成本章任务后进安全屋关门换章");
  if(mapOnly)bookList(ch,i,desc);
  else {$("mapDesc").textContent=desc;routePicked={key:"site",id:i};$("go").textContent="查看这个位置";}
  centerAt(p,Math.max(2850,Math.min(5700,Math.min(a.w,a.h)/a.unit)));
}
// The radio and nozzle are only a few paces apart. Let people on a
// phone find either one without hunting for a pixel under the other.
function fuelPoint(f,q) {
  if(q===f.receiver)return "radio";
  if(q===f.port)return "pour";
  const i=fuelSpots(f).indexOf(q);
  return i<0?null:"can"+(i+1);
}
function fuelInfo(ch,key) {
  const f=ch.fuel;
  if(key==="radio")return [f.receiver,"西看台电台","沿西直道找设备柜　按 E 呼叫救援"];
  if(key==="pour")return [f.port,"发电机南侧","站在两道黄线间的防滑垫上　"+(mapOnly?"对准加注口按住鼠标左键":"对准加注口按住鼠标左键两秒")];
  if(key==="out")return [ch.end,"西北出口","交满 13 桶后沿西看台向北走　在西北门集合"];
  const i=Number(key?.slice(3))-1;
  if(!Number.isInteger(i)||!f.homes[i])return;
  if(ch===chapter&&gas?.dropped.has(i))return [gas.spots[i],"油桶 "+(i+1)+"　已放下","找橘色轮廓　按 E 重新提起"];
  const note=[
    "沿跑道西边找沙袋",
    "到南侧分诊篷北边找沙袋　沿草场边缘返回",
    "上主席台后绕到长桌背后",
    "从南看台第二组台阶上去",
    "上北看台往最后一排走",
    "从草场北半边进入医疗通道",
    "上东直道的计时台取桶",
    "沿东门外勤通道进入主场",
    "沿北弯道找转运车　从西侧返回较近",
    "在南侧弯道内找器材架",
    "进网球场北门找桶　沿球场围网返回",
    "进篮球场北门找桶架　沿路返回西直道",
    "从围网开口进入东侧器械区"
  ][i];
  return [f.homes[i],"油桶 "+(i+1)+"　"+canLabel(f,i),note];
}
function fuelFocus(ch,key,refocus=false){
  const info=fuelInfo(ch,key);if(!info)return;
  const [p,name,text]=info;
  $("mapName").textContent=name;
  mapState.focusFuel=p;
  if(mapOnly){
    bookList(ch,-1,text,key);
    if(refocus)$("mapDesc").querySelector('[data-fuel="'+key+'"]')?.focus({preventScroll:true});
  }else{
    routePicked=key==="radio"||key==="pour"?{key,id:0}:null;
    $("mapDesc").textContent=text;
    $("go").textContent=routePicked?"查看这个位置":"从本章起点进入";
    mapState.at=null;
  }
  centerAt(p,key==="pour"||key==="radio"?1540:3170);
}
function fuelList(ch,el,selected){
  const row=document.createElement("div");
  row.className="fuelKeys";
  const add=(key,label,wrap)=>{
    const item=button(label);
    item.dataset.fuel=key;
    item.title=fuelInfo(ch,key)[1];
    item.setAttribute("aria-label",item.title);
    item.setAttribute("aria-pressed",String(key===selected));
    item.onclick=e=>fuelFocus(ch,key,e.detail===0);
    wrap.append(item);
  };
  for(const [key,name] of [["radio","电台呼叫"],["pour","加注位置"],["out","西北撤离"]])add(key,name,row);
  el.append(row);
  const c=document.createElement("div");
  c.className="fuelIndex";
  ch.fuel.homes.forEach((v,i)=>add("can"+(i+1),String(i+1),c));
  const back=button("全图");
  back.title="看本章全程";back.className="wide";
  back.onclick=()=>selectSite(15);c.append(back);el.append(c);
}
function bookList(ch,sel=-1,desc="",key=null){
  const el=$("mapDesc");el.replaceChildren();
  el.className=ch.fuel?"steps fuelSteps":"steps";
  const summary=document.createElement("p");summary.textContent=desc||chapterGuide(ch);el.append(summary);
  if(ch.fuel){fuelList(ch,el,key);return;}
  const side=ch.tasks.map((_,i)=>i).filter(i=>!ch.required.includes(i));
  for(const i of [...ch.required,ch.tasks.length,...side]){
    const t=ch.tasks[i],n=ch.required.indexOf(i);
    const text=!t?"终　进安全屋集合":n>=0?(n+1)+"　"+(mascotTask(ch,t)?"707 左室带走肥嘟嘟":
      (taskNames[t.act]||t.text)+(taskKeys[t.act]?"　"+taskKeys[t.act]:t.panel?"　按 E":"")):
      (ch.optional?.includes(i)?"探索　":"地标　")+t.text;
    const b=button(text);b.classList.toggle("aside",!!t&&n<0);
    b.classList.toggle("active",sel===i);
    b.onclick=()=>showDetail(i);el.append(b);
  }
  const reset=button("看本章全程");reset.onclick=()=>selectSite(ch.number);reset.className="reset";el.append(reset);
}
function goSelected(){
  const a=mapState;
  if(mapOnly||$("go").disabled)return;
  if(a.at)enter(0,-1,a.at);
  else if(a.tab&&routePicked)inspectPin(a.select,routePicked.key,routePicked.id);
  else if(a.tab)enter(a.select);
  else enter(0,a.select);
}
async function inspectPin(id,key,index=0){
  if(busy)return;
  // Visiting the gate or generator from M must not restart the current
  // collection. Only "从本章起点重走" or R deliberately resets the run.
  if(mode===id)closeMap();
  else await enter(id);
  if(mode!==id)return;
  if(player.fly){player.fly=false;fly(false,false);}
  visitPin(key,index);
}
function mapSize(){
  const el=$("chart"),box=el.getBoundingClientRect(),a=mapState;
  a.w=box.width;a.h=box.height;
  const ratio=Math.min(2,devicePixelRatio);
  el.width=a.w*ratio;el.height=a.h*ratio;
  el.getContext("2d").setTransform(ratio,0,0,ratio,0,0);
  const mini=$("mini");const size=mini.getBoundingClientRect().width||226;
  const r=Math.max(1.5,ratio);
  mini.width=Math.round(size*r);mini.height=Math.round(size*r/1.45);
}
function zoom(delta,cx=mapState.w/2,cy=mapState.h/2){
  const a=mapState;
  const n=clamp(a.unit*delta,Math.min(a.w/55000,a.h/70000)*.82,1.7);
  a.x+=(cx-a.w/2)*(1/a.unit-1/n);a.y-=(cy-a.h/2)*(1/a.unit-1/n);
  a.unit=n;mapDraw();
}
function localArea(ch,p){
  if(!ch?.zones||!ch.areas||!p)return "";
  const [x,y,z]=p;
  const zone=ch.zones.find(([l,b,r,t,h,u])=>x>=l&&x<=r&&y>=b&&y<=t&&z>=h&&z<=u);
  return ch.areas[zone?.[6]??0]||"";
}
function compass(){
  const n=(450-player.yaw/rad%360)%360;
  const area=mode&&!player.fly?localArea(chapter,player.at):"";
  $("compass").textContent=(area?area+"　·　":"")+["北","东北","东","东南","南","西南","西","西北"][Math.round(n/45)%8]+" "+String(Math.floor(n)).padStart(3,"0")+"°";
}

// A single broken pencil circle, with the player arrow still legible in it.
// The chapter legend remains clickable when the target is outside the view.
function pencilMark(ctx,mark,x,y,w,h,small,ui){
  const el=ctx.canvas;
  if(!mark){delete el.dataset.objective;return;}
  const title=(mark.live?"当前　":"首项　")+mark.label;
  el.dataset.objective=title;
  const r=small?10*ui:17;
  if(x< -r||x>w+r||y< -r||y>h+r)return;
  if(!small)mapState.pins.push({x,y,q:mark.q,title,hit:null});
  ctx.save();ctx.lineCap="round";
  ctx.beginPath();ctx.ellipse(x,y,r,r*.94,-.31,.8,7.24);
  ctx.strokeStyle="#131c1fe8";ctx.lineWidth=4.8*ui;ctx.stroke();
  ctx.strokeStyle="#d68b72";ctx.lineWidth=2.35*ui;ctx.stroke();
  if(!small){
    ctx.beginPath();ctx.ellipse(x-1,y-.6,r+2.1,r+1,-.45,1.45,5.85);
    ctx.lineWidth=1.1;ctx.strokeStyle="#d68b72bc";ctx.stroke();
  }else if(mark.floor){
    ctx.textAlign=x>w/2?"right":"left";ctx.textBaseline="middle";
    ctx.font="bold "+14*ui+"px Consolas, Microsoft YaHei, sans-serif";
    const xx=x+(x>w/2?-1:1)*(r+4*ui),yy=clamp(y,14*ui,h-12*ui);
    ctx.strokeStyle="#0d1a1c";ctx.lineWidth=3.4*ui;ctx.strokeText(mark.floor,xx,yy);
    ctx.fillStyle="#e4c5a3";ctx.fillText(mark.floor,xx,yy);
  }
  ctx.restore();
}
function renderMap(ctx,w,h,cx,cy,scale,ch,small=false,mark=mapObjective(ch)) {
  const px=v=>(v-cx)*scale+w/2,py=v=>(cy-v)*scale+h/2;
  let markX=mark&&px(mark.pos[0]);
  const a=mapState;
  const ui=small?Math.max(1,w/278):1;
  ctx.fillStyle="#0a161c";ctx.fillRect(0,0,w,h);
  const [l,b,r,t]=bounds;
  ctx.drawImage($("guideImage"),px(l),py(t),(r-l)*scale,(t-b)*scale);
  ctx.fillStyle=small?"rgba(8,17,22,.19)":"rgba(3,13,20,.10)";ctx.fillRect(0,0,w,h);
  const line=(pts,color,width,outline=false)=>{
    if(!pts.length)return;
    ctx.beginPath();ctx.lineJoin="round";ctx.lineCap="round";
    for(const q of pts)ctx.lineTo(px(q[0]),py(q[1]));
    if(outline){ctx.strokeStyle="#031016c2";ctx.lineWidth=(width+3)*ui;ctx.stroke();}
    ctx.strokeStyle=color;ctx.lineWidth=width*ui;ctx.stroke();
  };
  const dotAt=(q,color,size,text="",title="",hit=null,dx=0)=>{
    const x=px(q[0])+dx,y=py(q[1]);
    if(dx){
      ctx.strokeStyle="#07181c";ctx.lineWidth=4;
      ctx.beginPath();ctx.moveTo(x-dx,y);ctx.lineTo(x,y);ctx.stroke();
      ctx.lineWidth=1.4;ctx.strokeStyle=color;ctx.stroke();
    }
    if(x< -21||x>w+21||y< -21||y>h+21)return;
    if(!small&&title)a.pins.push({title,x,y,q,hit});
    const r=ui*size;
    if(!small && q===a.focusFuel){
      ctx.beginPath();ctx.arc(x,y,r+4.1,0,Math.PI*2);
      ctx.strokeStyle="#102329";ctx.lineWidth=4;ctx.stroke();
      ctx.strokeStyle="#f2e0b9";ctx.lineWidth=1.9;ctx.stroke();
    }
    ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);
    ctx.fillStyle=color;ctx.fill();
    ctx.lineWidth=1.65*ui;ctx.strokeStyle="#051219";ctx.stroke();
    if(text&&!small){
      ctx.font="bold 11px Microsoft YaHei, sans-serif";
      ctx.textAlign="center";ctx.textBaseline="middle";
      ctx.fillStyle="#101d24";ctx.fillText(text,x,y+.5);
    }
  };
  if(ch){
    const here=!mapOnly&&chapter===ch&&mode===ch.number;
    const latest=here?ch.required.filter(i=>i<step).at(-1):undefined;
    const k=latest===undefined?0:ch.anchors[latest+1]??0;
    const route=ch.route.slice();
    const target=here?ch.tasks[step]:ch.tasks[ch.required[0]];
    let stop=target?.step??route.length-1;
    if(target&&mascotTask(ch,target)){
      // Leave the approach through the centre of the left doorway intact.
      // On a close zoom also show the short reach from the aisle to the toy.
      const room=ch.tasks[0],at=room.step;
      if(at>=0&&at<route.length){route.splice(at+1,0,ch.roo,route[at]);stop=at+1;}
    }
    if(k>0)line(route.slice(0,k+1),"#aec8cb96",2.1,true);
    const collecting=here&&ch.fuel&&gas.live&&!gas.complete;
    if(stop<route.length-1||collecting)line(route.slice(collecting?0:stop),"#aa997b86",1.9);
    const active=collecting?[]:route.slice(k,stop+1);
    line(active,amber,small?2.4:3.3,true);
    if(!small||scale>.04){
      ch.rescues.forEach(p=>dotAt(p,violet,small?3.4:6,"","营救室"));
      ch.stores.forEach(p=>dotAt(p,green,small?3.2:6,"","补给点"));
      ch.alarms.forEach(p=>dotAt(p,alert,small?3.2:5,"","警报车"));
    }
    if(ch.fuel){
      fuelSpots(ch.fuel).forEach((v,i)=>{
        if(here&&(!gas.left.has(i)||gas.held===i))return;
        const dropped=here&&gas.dropped.has(i);
        dotAt(v,dropped?"#f99a52":alert,small?4.2:9,String(i+1),"油桶 "+(i+1)+"　"+(dropped?"已放下":canLabel(ch.fuel,i)));
      });
      const separation=Math.max(0,((small?13*ui:34)-Math.abs(ch.fuel.port[0]-ch.fuel.receiver[0])*scale)/2);
      if(mark?.act==="call")markX-=separation;
      if(mark?.act==="pour")markX+=separation;
      dotAt(ch.fuel.receiver,green,small?4.8:11,"电","西看台电台",null,-separation);
      dotAt(ch.fuel.port,paper,small?5.2:11,"油","发电机",null,separation);
    }
    ch.tasks.forEach((v,i)=>{
      const p=taskPin(ch,v);
      const hard=ch.required.includes(i);
      const label=mascotTask(ch,v)?(here&&collected.toy?"707 已带上肥嘟嘟":"707 左室按 E 带走袋鼠肥嘟嘟"):taskNames[v.act]||v.text;
      if(!hard&&(small||ch.fuel))return;
      const side=ch.optional?.includes(i);
      dotAt(p,hard?(here&&step>i?"#adbec0":paper):side?mist:amber,small?5.3:hard?12:6,
        hard?String(ch.required.indexOf(i)+1):"",(hard?"任务　":side?"自由探索　":"沿途地标　")+label);
    });
    if(ch.access&&ch.number!==5&&(!here||!accessOpen))
      dotAt(ch.access.pos,alert,small?4.2:10,"闸","联动路闸　"+gateNotice[ch.number]);
    if(!small){
      if(ch.cabinet)dotAt(ch.cabinet.pos,mist,8,"柜",ch.number===10?"补给　七楼应急柜":"补给　四楼应急柜");
      if(ch.stacks)dotAt(ch.stacks.cache,mist,8,"镜","三楼东窗　激光瞄具");
      for(const e of ch.bonus)dotAt(e.pos,mist,8,e.tag==="egg_reader"?"书":"铃",e.tag==="egg_reader"?"场景互动　还书口":"场景互动　取餐铃");
    }
    dotAt(ch.start,green,small?3:11,"起","集合点");
    dotAt(ch.end,paper,small?3:11,"终",ch.fuel?"西北出口":"安全屋");
  }else if(!small){
    for(const {id,title,p} of a.search){
      if(id===a.select)continue;
      dotAt(p.slice(1),mist,scale>.075?4:2.9,"",title,id);
    }
    const picked=db.places[a.select];if(picked)dotAt(picked.slice(1),amber,9,"",picked[0],a.select);
  }
  if(!small&&a.at)dotAt(a.at,paper,9,"","飞行起点");
  if(!mapOnly){
    ctx.save();ctx.translate(px(player.at[0]),py(player.at[1]));ctx.rotate(-player.yaw);ctx.scale(ui,ui);
    ctx.beginPath();ctx.moveTo(0,0);ctx.arc(0,0,small?42:72,-.82,.82);ctx.closePath();
    ctx.fillStyle="#97b0ac41";ctx.fill();
    ctx.beginPath();ctx.moveTo(12,0);ctx.lineTo(-7,-7);ctx.lineTo(-4,0);ctx.lineTo(-7,7);ctx.closePath();
    ctx.fillStyle="#b9d3d1";ctx.strokeStyle="#061622";ctx.lineWidth=2.4;ctx.stroke();ctx.fill();ctx.restore();
  }
  if(!small){
    const limit=128/scale*1.322/48;
    const m=[1,2,5,10,20,30,50,100,200,500].filter(c=>c<=limit).pop()||1;
    const cap=m*48/1.322*scale;
    ctx.save();ctx.translate(w-43,h-222);ctx.strokeStyle="#ddd9c6";ctx.lineWidth=1;
    ctx.beginPath();ctx.moveTo(-cap,-4);ctx.lineTo(-cap,0);ctx.lineTo(0,0);ctx.lineTo(0,-4);ctx.stroke();
    ctx.textAlign="right";ctx.font="12px Microsoft YaHei";ctx.fillStyle=paper;
    ctx.fillText("约 "+m+" 米",0,-13);ctx.restore();
  }
  pencilMark(ctx,mark,markX,mark&&py(mark.pos[1]),w,h,small,ui);
}
function mapDraw(){
  if(!atlasShown())return;
  const a=mapState;a.pins=[];
  const ch=a.tab?db.route[a.select-1]:null;
  const mark=mapObjective(ch);
  const title=mark?(mark.live?"当前　":"首项　")+mark.label:"";
  const where=mark?.live&&!player.fly?localArea(ch,player.at):"";
  const key=a.tab?"c"+a.select+title+where:"p";
  const legend=$("legend");
  if(legend.dataset.state!==key){
    legend.dataset.state=key;
    const vals=ch?[[amber,"建议路线和地标"],[paper,ch.fuel?"撤离点":"任务和安全屋"],[mist,"场景互动"],[green,"补给"],[violet,"营救室"],[alert,ch.fuel?"油桶":ch.access?"路闸和警报车":"警报车"]]:[[mist,"观察点"],[amber,"选中地点"]];
    legend.replaceChildren(...vals.map(([color,label])=>{
      const b=document.createElement("span"),dot=document.createElement("i");dot.style.setProperty("--c",color);b.append(dot,label);return b;
    }));
    if(where){
      const label=document.createElement("span");label.className="hereLabel";label.textContent="所在位置　"+where;legend.prepend(label);
    }
    if(mark){
      const focus=button(title);focus.className="liveGoal";focus.title="定位"+title;
      focus.onclick=()=>centerAt(mapObjective(ch).pos,2850);
      legend.prepend(focus);
    }
  }
  const ctx=$("chart").getContext("2d");
  renderMap(ctx,a.w,a.h,a.x,a.y,a.unit,ch,false,mark);
}
function mini(){
  if($("hud").hidden)return;
  const el=$("mini");
  const m=el.width/(player.fly?Math.max(5300,player.at[2]*2.4):3350);
  renderMap(el.getContext("2d"),el.width,el.height,player.at[0],player.at[1],m,mode?chapter:null,true);
  compass();
}


function mapControls(){
  const chart=$("chart"),a=mapState;
  $("title").onclick=$("browse").onclick=$("miniBtn").onclick=openMap;
  $("closeMap").onclick=closeMap;
  $("go").onclick=goSelected;
  $("widen").onclick=fitAll;$("centre").onclick=()=>mapOnly?fitAll():centerAt(player.at,4150);
  $("grow").onclick=()=>zoom(1.42);$("shrink").onclick=()=>zoom(.70);
  $("places").onclick=()=>{
    a.tab=0;$("query").value="";catalog();selectSite(placeIndex>=0?placeIndex:nearest(db.places.map(p=>[p[1],p[2],p[4]??0]),player.at));
    $("query").focus();$("query").select();
    $("choices").querySelector(".active")?.scrollIntoView({block:"nearest"});
  };
  $("chapters").onclick=()=>{
    a.tab=1;catalog();selectSite(mode||1);$("choices").querySelector(".active")?.scrollIntoView({block:"nearest"});
  };
  $("query").oninput=()=>{
    catalog();if(a.search.length)selectSite(a.search[0].id);else mapDraw();
    $("choices").scrollTop=0;
  };
  $("query").onkeydown=e=>{
    if(e.key==="Enter"&&a.search.length){e.preventDefault();goSelected();}
  };
  const coordinate=e=>{
    const r=chart.getBoundingClientRect();return [e.clientX-r.left,e.clientY-r.top];
  };
  const pin=(x,y)=>a.pins.reduce((b,p)=>{
    const d=Math.hypot(p.x-x,p.y-y);return d<=b.d?{d,p}:b;
  },{d:16,p:null}).p;
  chart.onwheel=e=>{
    e.preventDefault();
    const [x,y]=coordinate(e);zoom(Math.exp(clamp(-e.deltaY,-400,400)*.00167),x,y);
  };
  chart.onpointerdown=e=>{
    chart.setPointerCapture(e.pointerId);
    a.drag={at:coordinate(e),x:a.x,y:a.y};
    $("picker").style.display="none";
  };
  chart.onpointermove=e=>{
    const [x,y]=coordinate(e);
    if(a.drag){
      a.x=a.drag.x-(x-a.drag.at[0])/a.unit;
      a.y=a.drag.y+(y-a.drag.at[1])/a.unit;
      mapDraw();
    }else{
      const m=pin(x,y);
      $("picker").style.display=m?"flex":"none";
      $("picker").textContent=m?.title??"";
      chart.style.cursor=m?"pointer":"grab";
    }
  };
  chart.onpointerup=e=>{
    const [x,y]=coordinate(e);
    if(a.drag&&xyDistance(a.drag.at,[x,y])<5){
      const m=pin(x,y);
      if(m&&m.hit!==null&&!a.tab){
        selectSite(m.hit,false);$("choices").querySelector(".active")?.scrollIntoView({block:"nearest"});
      }else if(m&&a.tab){
        const focus=db.route[a.select-1],idFuel=focus.fuel&&(m.q===focus.end?"out":fuelPoint(focus.fuel,m.q));
        if(idFuel){fuelFocus(focus,idFuel);a.drag=null;return;}
        if(mapOnly){
          const ch=db.route[a.select-1],id=ch.tasks.findIndex(t=>taskPin(ch,t)===m.q);
          if(id>=0)showDetail(id);
          else{bookList(ch,-1,m.title);centerAt(m.q,3700);}
          a.drag=null;return;
        }
        const ch=db.route[a.select-1],id=ch.tasks.findIndex(t=>taskPin(ch,t)===m.q);
        if(id>=0){showDetail(id);a.drag=null;return;}
        const k=ch.stacks?.cache===m.q?"optics":ch.street?.pos===m.q?"alarm":ch.access?.pos===m.q?"access":ch.mail===m.q?"pack":ch.roo===m.q?"toy":ch.bonus.some(q=>q.pos===m.q)?(ch.number===8?"books":"bell"):ch.end===m.q&&!ch.fuel?"door":null;
        routePicked=k?{key:k,id:0}:null;
        $("mapDesc").textContent=m.title;
        a.at=null;$("go").textContent=k?"查看这个位置":"从本章起点进入";
        centerAt(m.q,Math.min(5100,Math.min(a.w,a.h)/a.unit));
      }else{
        const pt=[a.x+(x-a.w/2)/a.unit,a.y-(y-a.h/2)/a.unit,1280];
        if(pt[0]>=bounds[0]&&pt[0]<=bounds[2]&&pt[1]>=bounds[1]&&pt[1]<=bounds[3]){
          if(mapOnly){a.drag=null;centerAt(pt,Math.min(9400,Math.min(a.w,a.h)/a.unit));return;}
          a.at=pt;
          $("mapName").textContent="自由飞行";
          $("mapDesc").textContent="从所选位置上空查看建筑，按 F 可以落地。";
          $("go").textContent="飞到这里";$("go").disabled=mapOnly;mapDraw();
        }
      }
    }
    a.drag=null;
  };
  chart.onpointercancel=()=>{a.drag=null;};
  chart.onpointerleave=()=>{$("picker").style.display="none";};
}
function light(next=view.night>.5?0:1){
  view.night=next;
  $("lightIcon").setAttribute("href",next>.5?"#sun-icon":"#moon-icon");
  $("day").lastElementChild.textContent=next>.5?"白天":"夜晚";
  dirt=true;
}
function help(){
  if(!ready||atlasShown())return;
  $("dialog").hidden=!$("dialog").hidden;sleepControl();
}
function look(dx,dy){
  if(retry>0)return;
  player.yaw-=dx*.003;player.pitch=clamp(player.pitch-.003*dy,-1.54,1.54);dirt=true;
}
let drag=null;
function controls(){
  mapControls();
  $("helpBtn").onclick=$("closeHelp").onclick=$("back").onclick=help;
  $("dialog").onclick=e=>{if(e.target===$("dialog"))help();};
  $("day").onclick=()=>light();$("fly").onclick=()=>fly();$("action").onclick=()=>interact?.act();
  $("quality").onchange=()=>{view.quality=$("quality").selectedIndex;view.fit();dirt=true;};
  const el=$("world");
  el.onpointerdown=e=>{
    if(retry>0){restart();return;}
    if(e.button||!ready||paused||busy)return;
    el.focus();
    if(shootLock())return;
    if(!document.pointerLockElement)el.setPointerCapture(e.pointerId);
    startPour();drag=[e.clientX,e.clientY];
  };
  el.onpointerup=el.onpointercancel=el.onlostpointercapture=()=>{endPour();drag=null;};
  window.addEventListener('mouseup',e=>{if(!e.button)endPour();});
  el.onpointermove=e=>{
    if(!drag||document.pointerLockElement||paused)return;
    look(e.clientX-drag[0],e.clientY-drag[1]);drag=[e.clientX,e.clientY];
  };
  document.addEventListener("mousemove",e=>{if(!paused&&document.pointerLockElement===el)look(e.movementX,e.movementY);});
  el.ondblclick=async()=>{
    drag=null;
    try{await el.requestPointerLock();prompt("鼠标已锁定，按 Esc 释放",2);}
    catch{prompt("可以按住鼠标拖动环视");}
  };
  document.addEventListener("pointerlockchange",()=>{endPour();drag=null;});
  window.addEventListener("resize",()=>{if(view?.library)view.fit();mapSize();mapDraw();dirt=true;});
  window.addEventListener("blur",()=>{endPour();keys.clear();drag=null;});
  document.addEventListener("visibilitychange",()=>{endPour();keys.clear();drag=null;lastTime=performance.now();});
  window.addEventListener("keydown",e=>{
    const c=e.code;
    if(retry>0){
      if(["Escape","Space","KeyR","Enter"].includes(c)){e.preventDefault();restart();}
      return;
    }
    if(c==="Escape"){
      if(atlasShown())closeMap();else if(!$("dialog").hidden)help();return;
    }
    if(e.metaKey||e.altKey||e.target===$("query")||(!ready&&!mapOnly)||busy)return;
    // In-game pocket-map bindings also work here. While the map opens,
    // a key must not pass through to E (take) or R (restart this chapter).
    if(!e.ctrlKey&&(c==="KeyM"||(e.shiftKey&&(c==="KeyR"||c==="KeyE")))){
      if(!e.repeat){if(atlasShown())closeMap();else openMap();}
      return;
    }
    if(c==="KeyH"&&!e.repeat){help();return;}
    if(paused||mapOnly)return;
    if(e.ctrlKey&&["KeyT","KeyW","KeyS","KeyR","KeyD","KeyF","KeyG","KeyL","KeyA","KeyE"].includes(c))e.preventDefault();
    if(["Tab","Space","ControlLeft","ControlRight","ArrowLeft","ArrowUp","ArrowDown","ArrowRight"].includes(c))e.preventDefault();
    keys.add(c);if(e.repeat)return;
    if(c==="KeyF")fly();
    else if(c==="KeyL")light();
    else if(c==="KeyT"){view.torch=!view.torch;dirt=true;prompt(view.torch?"手电已开":"手电已关",1.25);}
    else if(c==="KeyE"&&interact?.key!=="左键")interact?.act();
    else if(c==="KeyR")restart();
    else if(c==="KeyG")jumpTo();
    else if(c==="Tab"){
      $("hud").hidden=!$("hud").hidden;
      $("shade").hidden=$("hud").hidden;
      if(!$("hud").hidden)mapSize();dirt=true;
    }else if(/^(Digit|Numpad)[1-7]$/.test(c)&&!player.fly){
      const l=lifts.find(o=>o.here());if(l)l.select(parseInt(c.slice(-1))-1);
    }
  });
  window.addEventListener("keyup",e=>keys.delete(e.code));
}
let lastTime=0,lastMini=-500;
function draw(){
  if(retry>0){paintCut();return;}
  const at=plus(player.at,[0,0,player.height+eyeBob+headEase]);
  const playing=mode&&!$("hud").hidden&&!paused&&!busy;
  view.frame(at,player.yaw,player.pitch,bump>0?Math.max(0,Math.sin(14*clock)):0,signal||ZERO,
             mode===15&&playing?gas:null,null,playing&&!player.fly?goal?.act:null);
  if(clock-lastMini>.11||!keys.size){mini();lastMini=clock;}
}
function frame(now){
  let elapsed=Math.max(0,Math.min((now-lastTime)/1000,.16));
  lastTime=now;
  if(ready&&!busy&&!paused&&!document.hidden){
    while(elapsed>.00001){
      const dt=Math.min(1/95,elapsed);
      clock+=dt;elapsed-=dt;
      for(const l of lifts)l.tick(dt);
      for(const leaf of allHinges)leaf.tick(dt);
      if(retry<=0)drive(dt);
      logic(dt);
    }
    if((mode===2||mode===0)&&player.at[0]>40800&&player.at[0]<45700&&player.at[1]>11100&&player.at[1]<14200)dirt=true;
    if(receiptAt>=0){
      const t=clamp((clock-receiptAt-.45)*14/31,0,1);
      view.movers.xd_print_stub=[0,0,-31*t];dirt=true;if(t===1)receiptAt=-1;
    }
    if(cabinetAt>=0){
      const t=clamp((clock-cabinetAt)/3.5,0,1);
      view.movers.xd_reserve_door=[0,0,35*t];dirt=true;if(t===1)cabinetAt=-1;
    }
    if(mode===2&&drainAt>=0){
      const t=clamp((clock-drainAt)/9,0,1);
      view.movers.xd_pool_main=view.movers.lane_main=[0,0,-36*t];
      view.movers.xd_pool_practice=view.movers.lane_practice=[0,0,-24*t];
      dirt=true;if(t===1)drainAt=-1;
    }
    if(dirt){draw();dirt=false;}
  }
  requestAnimationFrame(frame);
}
async function start(){
  controls();
  try{
    progress(.02,"展开校区导览图");
    view=new View($("world"));
    await view.load(progress);
    campusGrid=new Solids(view.campus.info);grids.push(campusGrid);
    await $("guideImage").decode();
    // Following another room link in this tab must not require a reload
    // of the full campus. Serialize changes because overlays load async.
    let following=false,lastHash=null;
    async function followBookmark(){
      if(following)return;
      following=true;
      try{
        while(location.hash!==lastHash){
          lastHash=location.hash;
          let hash=lastHash.slice(1);
          try{hash=decodeURIComponent(hash);}catch(e){hash="";}
          $("dialog").hidden=true;
          keys.clear();drag=null;
          const k=Number(hash);
          const vista=db.vistas?.find(v=>hash===v.ch+"-view-"+v.id);
          if(vista){
            await enter(vista.ch);
            visitVista(vista,true);
          }else if(hash==="6-openpool"){
            // Old bookmarks pointed to a pool outside the playable chapter.
            await enter(15);visitPin("openpool");
          }else if(/^(?:[1-9]|1[0-5])-\d+$/.test(hash)){
            const [ch,id]=hash.split("-").map(Number);
            await enter(ch);
            visitPin("site",clamp(id-1,0,chapter.tasks.length-1));
          }else if(/^(?:[1-9]|1[0-5])-(?:porch|inside|landing|shutter|breaker|handle|pack|books|bell|alarm|lock|aid|triage|optics|stacks|toy|access|paper|door|board|west|pool|train|plant|mural|dial|timeout|openpool|field|radio|meal|room|lift|rail|pour|rig|ward|desk|kit|meet|lounge|alumni|printer|twin|gallery|atrium|balcony|clockview|foyer|vanity|stalls|wc|window|leftwc|rightwc)$/.test(hash)){
            const [ch,id]=hash.split("-");await enter(Number(ch));visitPin(id);
          }else if(/^(?:0|[1-9]|1[0-5])$/.test(hash))await enter(k);
          else if(/^geo\d+$/.test(hash)&&db.survey?.[+hash.slice(3)])await surveySpot(+hash.slice(3));
          else if(/^p\d+$/.test(hash)&&db.places[+hash.slice(1)])await enter(0,+hash.slice(1));
          else await enter(1);
          if(location.hash!==lastHash)continue;
          mapSize();
          if(!ready){
            progress(1,"长安校区");
            $("loading").hidden=true;ready=true;
          }
          if(hash==="map")openMap();else $("world").focus();
          draw();
          lastTime=performance.now();
        }
      }finally{following=false;}
    }
    window.addEventListener("hashchange",()=>followBookmark().catch(fault));
    await followBookmark();
    lastTime=performance.now();requestAnimationFrame(frame);
  }catch(e){fault(e);}
}
start();
