"use strict";
const $ = id => document.getElementById(id);
const canvas = $("scene");
const gl = canvas.getContext("webgl2", {alpha:false,antialias:true});
const {boxes,materials,points,humanZones=[],props=[],route:stages=[],scavenge=null,landmarks=[]} = JSON.parse($("world").textContent);
$("world").remove();
const rad = Math.PI / 180, clamp = (v,a,b) => Math.max(a,Math.min(v,b));
const dot = (a,b) => a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const sub = (p,q) => p.map((v,i)=>v-q[i]);
const normalize = v => v.map(x=>x / Math.hypot(...v));
function viewBasis(heading, pitch) {
  const c=Math.cos(heading), s=Math.sin(heading), a=Math.cos(pitch), b=Math.sin(pitch);
  return [[s,-c,0],[-c*b,-s*b,a],[c*a,s*a,b]];
}
function program(vs, fs) {
  const p=gl.createProgram();
  for(const [stage,source] of [[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]) {
    const s=gl.createShader(stage);
    gl.shaderSource(s,"#version 300 es\nprecision highp float;\n"+source);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s));
    gl.attachShader(p,s);
    gl.deleteShader(s);
  }
  gl.linkProgram(p);
  if (!gl.getProgramParameter(p,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p));
  return p;
}

const boxLow=[Infinity,Infinity,Infinity], boxHigh=[-Infinity,-Infinity,-Infinity];
const vertices=materials.map(()=>[]), grid=new Map();
const cell=v=>Math.floor(v/256), key=(x,y)=>x*65536+y;
const normals=[[-1,0,0],[1,0,0],[0,-1,0],[0,1,0],[0,0,-1],[0,0,1]];
// A face starts at its top left, as seen by an observer outside the brush.
// Each corner is encoded as x/y/z high bits. Vertex order gives exterior winding.
const corners=[[3,1,0,2],[5,7,6,4],[1,5,4,0],[7,3,2,6],[0,4,6,2],[3,7,5,1]];
const uv=[[0,0],[1,0],[1,1],[0,1]];
const tri=[0,3,2,2,1,0];
const moving=new Map();
let garden;
const referenceCount=points.length;
let noticeTimer,context,alarm=0,thickFog=0,broadcastAt=null;
const parts=materials.map(()=>[]);
const centerOf=b=>b.slice(0,3).map((x,i)=>(x+b[i+3])*.5);
const distance=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]);
const route=stages.flatMap((stage,index)=>stage.goals.map(({label,pos,radius=105})=>({label,pos,radius,index})));
let step=0,mapStage=0,selected=null,powered=0,reserve,radio;
const switches=[],gates=[],seals=[];
const fixtures=[],alarmCars=[];
const carPulse=new Float32Array(4);
let soundingCar=null;
const finale=points.filter(p=>/接驳站|西北门.*撤离/.test(p[0]))
  .sort((a,b)=>Number(b[0].includes("接驳站"))-Number(a[0].includes("接驳站")))
  .map(([label,x,y],order)=>({label,pos:[x,y,3],finale:true,index:stages.length-1,order}));
const currentGoal=()=>route[step]||(route.length?finale[step-route.length]:null);
function prepareDevices() {
  for(const box of boxes) {
    const type=box.slice(6,12).map(i=>materials[i]?.[0]).find(s=>/^xdu\/(power|shutters|radio)$/.test(s));
    if(!type) continue;
    // Native lift motion is available in the game. The tour includes a cabin viewpoint.
    if(box[0]>-5400 && box[3]<-2550 && box[1]>8700 && box[4]<10520) continue;
    const device={box,type:type.slice(4),p:centerOf(box),on:false,lift:0};
    moving.set(box,device);
    if(device.type==="radio") {
      device.point=points.findIndex(([label])=>label.includes("广播台"));
      radio=device;
      continue;
    }
    (device.type==="shutters"?gates:switches).push(device);
  }
  const all=points.slice();
  for(const b of switches) {
    b.gate=gates.slice().sort((a,c)=>distance(a.p,b.p)-distance(c.p,b.p))[0];
    if(b.gate) b.gate.control=b;
    const d=p=>Math.hypot(p[1]-b.p[0],p[2]-b.p[1],(p[4]??0)*6);
    const label=all.slice().sort((p,q)=>d(p)-d(q))[0][0].split(" · ")[0];
    b.point=points.push(["配电箱 · "+label,b.p[0]-56,b.p[1]+136,-90])-1;
  }
  reserve=gates.find(g=>!g.control && g.box[3]-g.box[0]>220);
  for(const g of gates) if(!g.control && g!==reserve) seals.push(g);
  const shortcuts=gates.filter(g=>g.control);
  if(shortcuts.length) {
    const first=shortcuts[Math.floor(Math.random()*shortcuts.length)];
    first.open=true; first.lift=first.box[5]-first.box[2]-2;
  }
  if(reserve) points.push(["战备补给柜",reserve.p[0],reserve.p[1]-215,90]);
}
function indexBounds(box) {
  for(let x=cell(box[0]);x<=cell(box[3]);x++) for(let y=cell(box[1]);y<=cell(box[4]);y++) {
    const k=key(x,y);
    if(!grid.has(k)) grid.set(k,[]);
    grid.get(k).push(box);
  }
}
function arenaGallery(cx,cy) {
  const m=materials.findIndex(([n])=>n==="xdu/silver");
  if(m<0) return;
  const start=vertices[m].length;
  for(const side of [-1,1]) {
    props.push([side>0?"medicalCases":"toolCases",cx,cy+side*690,198,0,1]);
    for(const v of [-657,-527,527,657]) {
      const point=(high,i)=>[cx+side*(high?640:850),cy+v+3*Math.cos(i*Math.PI/3),
                             (high?221:61)+3*Math.sin(i*Math.PI/3)];
      for(let i=0;i<6;i++) {
        const t=(i+.5)*Math.PI/3;
        const n=normalize([side*160/210*Math.sin(t),Math.cos(t),Math.sin(t)]);
        const q=[point(0,i),point(1,i),point(1,i+1),point(0,i+1)];
        for(const index of (side>0?[0,1,2,0,2,3]:tri))
          vertices[m].push(...q[index],...uv[index],...n,100);
      }
    }
  }
  parts[m].push({count:(vertices[m].length-start)/9});
}
// Radio practice is also available independently of the ordered route.
// After the final waypoint, fuel delivery and cover unlock the exit.
const fuel=scavenge && {
  ...scavenge, phase:0, delivered:0, elapsed:0, carrying:null, pressing:false,
  poured:0, last:null, guide:null,
  cans:scavenge.cans.map((p,i)=>({type:"can",p,i,taken:false,caption:"拾取汽油桶 "+(i+1)}))
};
function installFuel() {
  if(!fuel)return;
  const [x,y]=fuel.radio, [u,v,h]=fuel.generator;
  fuel.point=points.findIndex(p=>p[0].includes("接驳站"));
  fuel.exit=points.findIndex(p=>/西北门.*撤离/.test(p[0]));
  props.push(["rescueRadio",x,y,3,0,1],["fuelGenerator",u,v,h,0,1]);
  fixtures.push([x-23,y-28,96,207],[u+7,v-95,h+79,235]);
  // Leave the landing exactly at the radio unobstructed.
  indexBounds([x-34,y+18,0,x+34,y+42,106]);
  indexBounds([u-71,v-50,h,u+71,v+49,h+98]);
  for(const c of fuel.cans) {
    const [a,b]=c.p;
    props.push(["fuelCan",a,b,3,19+c.i*29,1]);
    props.push(["fuelTick",u+19+7*c.i,v-45,h+27,0,1]);
  }
}
function showFuelMeshes() {
  if(!fuel)return;
  const cans=garden.groups.get("fuelCan.0").rows, lights=garden.groups.get("fuelTick.0").rows;
  for(const c of fuel.cans) {
    const row=cans[c.i];
    row[3]=fuel.phase===2 && !c.taken?1:0;
    lights[c.i][3]=c.i<fuel.delivered?1:0;
    if(c!==fuel.carrying || overview)continue;
    // Carry a visible can at the lower right, close enough to avoid overlaying
    // distant props as an unlit screen-space image.
    const [right,up,forward]=viewBasis(yaw,pitch);
    for(let j=0;j<3;j++) row[j]=eye[j]+34*forward[j]+12*right[j]-23*up[j];
    row[3]=.55;row[4]=Math.sin(yaw);row[5]=-Math.cos(yaw);
  }
}
function byFuelPort() {
  if(!fuel?.carrying || overview)return false;
  const v=sub(fuel.nozzle,eye);
  return v[1]>0 && Math.hypot(...v)<143 && dot(normalize(v),viewBasis(yaw,pitch)[2])>.76;
}
function fuelAction() {
  if(!fuel||overview)return null;
  if(fuel.phase<2 && distance(fuel.radio,eye)<155)
    return {type:"call",caption:fuel.phase?"再次呼叫 · 开始搬油":"接通北操场电台 · 终章演示"};
  if(fuel.phase!==2)return null;
  if(fuel.carrying)return byFuelPort()?{type:"pour",caption:"按住加油　"+Math.floor(100*fuel.poured/fuel.pour)+"%"}:null;
  return fuel.cans.find(c=>!c.taken && distance(c.p,eye)<124);
}
function useFuel(action) {
  if(action.type==="call") {
    fuel.phase++;fuel.last=null;hints();
    if(fuel.phase===1 && distance(eye,fuel.radio)<35) {
      fuel.guide={aim:fuel.radio,offset:100};
      inspectFuel();
    }
    notice(fuel.phase===1?"收到回音，再次呼叫确认救援":"找到红油桶，运回发电机南面的圆形加油口");
    chime(true);
  } else if(action.type==="can") {
    action.taken=true;fuel.carrying=action;
    notice("已取油桶　·　面向黄色加油口，按住左键 "+fuel.pour+" 秒");
    chime(false);
  }
}
function leaveFuel() {
  stopPour();
  if(step===route.length+1)step=route.length;
  Object.assign(fuel,{phase:0,delivered:0,elapsed:0,carrying:null,last:null,guide:null});
  const rows=garden.groups.get("fuelCan.0").rows;
  for(const c of fuel.cans) {
    c.taken=false;
    const a=(19+c.i*29)*rad;
    rows[c.i].splice(0,6,c.p[0],c.p[1],3,0,Math.cos(a),Math.sin(a));
  }
  notice("搬油演示已结束　·　恢复原导览进度");
  hints();
}
function stopPour() {
  if(!fuel)return;
  fuel.pressing=false;fuel.poured=0;dirty=true;
}
function startPour(e) {
  if(e.button!==0 || !byFuelPort())return false;
  e.preventDefault();
  if(!document.pointerLockElement)e.currentTarget.setPointerCapture(e.pointerId);
  fuel.pressing=true;fuel.last=performance.now();dirty=true;
  return true;
}
function insideRescueZone() {
  return Math.hypot(eye[0]-fuel.radio[0],eye[1]-fuel.radio[1])<fuel.radius;
}
function fuelTick(now) {
  if(!fuel || fuel.phase!==2)return;
  const dt=fuel.last===null?0:clamp((now-fuel.last)*.001,0,1);
  fuel.last=now;
  if(overview || document.hidden) { if(fuel.pressing)stopPour();return; }
  if(insideRescueZone()) {
    const prev=Math.floor(fuel.elapsed);
    fuel.elapsed=Math.min(fuel.hold,fuel.elapsed+dt);
    if(prev!==Math.floor(fuel.elapsed))dirty=true;
  }
  if(fuel.pressing) {
    if(!byFuelPort())stopPour();
    else {
      fuel.poured+=dt;dirty=true;
      if(fuel.poured>=fuel.pour) {
        fuel.delivered++;fuel.carrying=null;stopPour();chime(false);
        notice(fuel.delivered===3?"第 3 桶完成　·　游戏中此时触发 Tank":
          "已加油 "+fuel.delivered+" / "+fuel.need+" 桶");
      }
    }
  }
  if(fuel.delivered>=fuel.need && fuel.elapsed>=fuel.hold) {
    fuel.phase=3;dirty=true;chime(true);
    if(route.length && step===route.length)step++;
    notice("发电机已启动　·　前往西北门撤离");
  }
}
function fuelGuide() {
  if(!fuel || overview || !fuel.phase || fuel.phase===4)return false;
  let aim=fuel.radio,label="再次呼叫电台",offset=80;
  const seconds=Math.ceil(fuel.hold-fuel.elapsed);
  if(fuel.phase===2) {
    const next=fuel.cans.filter(c=>!c.taken).sort((a,b)=>distance(a.p,eye)-distance(b.p,eye))[0];
    if(fuel.carrying) { aim=fuel.nozzle;label="发电机南侧 · 加油口"; }
    else if(next && fuel.delivered<fuel.need){aim=next.p;label="汽油桶 "+(next.i+1);offset=62;}
    else label="在电台附近掩护队友";
  }
  if(fuel.phase===3) {
    if(fuel.exit<0)return false;
    aim=[...points[fuel.exit].slice(1,3),3]; label="西北门 · 撤离";offset=0;
    if(distance(aim,eye)<117){
      const onRoute=step===route.length+1;
      if(onRoute)step++;
      fuel.phase=4;hints();dirty=true;
      notice(onRoute?"已从西北门撤离　·　路线预览完成":"搬油与撤离演示完成　·　恢复原导览进度");
      return false;
    }
  }
  fuel.guide={aim,offset};
  $("objective").hidden=false;
  $("course").style.transform="rotate("+(yaw-Math.atan2(aim[1]-eye[1],aim[0]-eye[0]))+"rad)";
  $("goalLabel").textContent=label;
  $("phaseLabel").textContent="终章演示 · "+(fuel.phase===2?(seconds?"掩护剩 "+seconds+" 秒":"掩护完成"):"北操场");
  $("progress").textContent=fuel.delivered+" / "+fuel.need+" 桶";
  $("direction").textContent=Math.round(distance(aim,eye)/39.37)+" m　·　点击前往";
  if(fuel.phase===2){
    const outside=!insideRescueZone();
    const hint=fuel.carrying && distance(fuel.nozzle,eye)<195 && !byFuelPort()
      ?"到发电机南侧，面向黄色加油口":outside&&seconds?"已离开电台范围，掩护暂停":"";
    if(hint){$("contents").hidden=false;$("contents").textContent=hint;}
  }
  return true;
}
function inspectFuel() {
  if(!fuel || !fuel.phase || fuel.phase===4 || !fuel.guide)return inspectGoal();
  const {aim:[x,y,z],offset}=fuel.guide;
  for(const a of [0,Math.PI/2,-Math.PI/2,Math.PI]) {
    const spot=landing(x+offset*Math.sin(a),y-offset*Math.cos(a),0);
    if(!spot||Math.hypot(spot[0]-x,spot[1]-y)>106)continue;
    const angle=offset?Math.atan2(y-spot[1],x-spot[0])/rad:180;
    jumpTo(spot,angle,offset?Math.max(0,fuel.point):fuel.exit,offset?Math.atan2(z-spot[2]-64,offset)/rad:0);
    return;
  }
  notice("请从北操场边缘步行靠近目标");
}
function buildWorld() {
  prepareDevices();
  installFuel();
  const arena=materials.some(([name])=>name==="xdu/name_sport");
  // The original floor and doors remain walkable. Replace the six horizontal
  // collision slices above them with a continuous bronze shell for rendering.
  const arenaX=(895-500)*24,arenaY=(361-475)*24;
  for(const [q,key] of landmarks) {
    const m=materials.findIndex(([t])=>t==="xdu/"+key);
    if(m<0) continue;
    const [a,b]=[1,2].map(i=>q[i].map((v,j)=>v-q[0][j]));
    const n=normalize([b[1]*a[2]-b[2]*a[1],b[2]*a[0]-b[0]*a[2],b[0]*a[1]-b[1]*a[0]]);
    const ids=q.length===3?[0,1,2]:tri;
    for(const j of ids) vertices[m].push(...q[j],...uv[j],...n,100);
    parts[m].push({count:ids.length});
  }
  if(arena) props.push(["arena",arenaX,arenaY,0,0,1]);
  if(materials.some(([name])=>name==="xdu/arena_aid")) arenaGallery(arenaX,arenaY);
  // Non-rendered collision proxies for the props which block the game path.
  const hulls={shelf:[9,32,96],speaker:[19,17,103],trackwire512:[4,256,128],trackwire64:[4,32,128],rail:[64,2,43],curb128:[11,64,40],hedge256:[128,44,128],screen256:[6,128,132],yardbox:[64,192,127],skipbin:[192,61,94],filegroup:[13,32,62],piano:[24,43,70],washer:[17,17,51],folding:[18,44,30],workdesk:[21,52,32],chair:[11,12,28],sofa:[21,52,30],bed:[19,47,25],tree:[9,9,136],pine:[13,13,151],car:[103,41,57],alarmcar:[110,45,62],hatchback:[78,34,53],wire512:[6,256,156],bike:[31,10,42],bus:[231,53,125],ambulance:[110,48,94]};
  for(const [kind,x,y,z,a,s] of props) {
    if(kind==="alarmcar")alarmCars.push({type:kind,p:[x,y,z+31],on:false});
    if(!hulls[kind]) continue;
    const [l,w,h]=hulls[kind],sin=Math.abs(Math.sin(a*rad)),cos=Math.abs(Math.cos(a*rad));
    const u=s*(l*cos+w*sin),v=s*(l*sin+w*cos);
    indexBounds([x-u,y-v,z,x+u,y+v,z+h*s]);
  }
  for(const box of boxes) {
    for(let i=0;i<3;i++) {
      boxLow[i]=Math.min(boxLow[i],box[i]);
      boxHigh[i]=Math.max(boxHigh[i],box[i+3]);
    }
    if(!box.slice(6,12).some(i=>/^xdu\/scare_(rag|shoe|drip|drag)/.test(materials[i]?.[0]||"")))indexBounds(box);
    const supply=box.slice(6,12).map(i=>materials[i]?.[0]).find(n=>/^xdu\/supply-?1$/.test(n));
    if(supply) {
      const [x,y]=centerOf(box);
      props.push([supply.endsWith("-1")?"toolCases":"medicalCases",x-88,y,43,0,1]);
      props.push(["warning",x-152,y+28,43,0,1]);
      fixtures.push([x-152,y+28,52,-330]);
    }
    const material=materials[box[6]]?.[0];
    if(material==="xdu/grass" && box[2]===1 && box[5]>=24 && box[5]<=92) continue;
    if(box.slice(6,12).some(i=>materials[i]?.[0].startsWith("xdu/tube"))) fixtures.push([...centerOf(box),box[2]===440?585:315]);
    if(material==="xdu/signal") fixtures.push([...centerOf(box),-286]);
    if(box.slice(6,12).some(i=>materials[i]?.[0]==="xdu/strip")) {
      const [x,y]=centerOf(box);
      props.push(["warning",x,y,box[5],0,1]);
      fixtures.push([x,y,box[5]+13,-315]);
    }
    if(arena && Math.abs((box[0]+box[3])/2-arenaX)<1 &&
       Math.abs((box[1]+box[4])/2-arenaY)<1450 &&
       [224,382,562,599,629,661].includes(box[2])) continue;
    const device=moving.get(box);
    for(let i=0;i<6;i++) {
      const m=box[i+6];
      if(m<0) continue;
      const current=parts[m].at(-1);
      if(current && current.device===device) current.count+=6;
      else parts[m].push({device,count:6});
      for(const k of tri) {
        const n=corners[i][k];
        const x=box[n&4?3:0],y=box[n&2?4:1],z=box[n&1?5:2];
        // Tile in world space, matching the VMF even across adjacent brushes.
        const ground=materials[m][0]==="xdu/sitemap";
        const u=ground?(x+12000)/24000:box[12]?uv[k][0]:[ -y,y,x,-x,x,x ][i]/256;
        const v=ground?(12600-y)/28296:box[12]?uv[k][1]:(i<4?-z:i===4?y:-y)/256;
        vertices[m].push(x,y,z,u,v,...normals[i],i<4?z-box[2]:100);
      }
    }
  }
  for(const [kind,x,y,z,a] of props) {
    if(kind==="lamp") fixtures.push([x+61*Math.cos(a*rad),y+61*Math.sin(a*rad),z+236,566]);
    if(kind==="barrier") fixtures.push([x,y,z+49,-205]);
  }
}
buildWorld();
const center=boxLow.map((v,i)=>(v+boxHigh[i])*.5);
const broadcastLamp=radio?[radio.p[0],radio.p[1]+54,175]:center;
const dims=sub(boxHigh,boxLow);
const radius=Math.hypot(...dims)*.5+64;
const eye=[0,0,0], target=center.slice(), keys=new Set();
let yaw=0,pitch=0,alt=0,velocity=0,walking=false,nearest=0,overview=false;
let azimuth=Math.PI*.5,tilt=-1.09,zoom=1,dirty=true;
let joyX=0,joyY=0,drag=null;
const sun=normalize([-.94,.102,.425]);
const lightAxes=viewBasis(Math.atan2(-sun[1],-sun[0]),-Math.asin(sun[2]));
const bind=(p,name)=>gl.getUniformLocation(p,name);
const vector=(p,key,v)=>gl.uniform3fv(bind(p,key),v);
const number=(p,key,v)=>gl.uniform1f(bind(p,key),v);
const sampler=(p,key,n)=>gl.uniform1i(bind(p,key),n);
const shadowPosition=`
uniform vec3 origin,lightR,lightU,lightF;
uniform float invRadius;
vec3 shadowPoint(vec3 point) {
  vec3 d=(point-origin)*invRadius;
  return vec3(dot(d,lightR),dot(d,lightU),dot(d,lightF));
}
`;
const cameraVars=`
uniform vec3 forward,up,right;
uniform float aspect,span;
`;
const sceneVertex=shadowPosition+cameraVars+CampusProps.vertex+`
layout(location=0) in vec3 pos;
layout(location=1) in vec2 uv;
layout(location=2) in vec3 normal;
layout(location=3) in float height;
uniform vec3 eye;
uniform float aerial,lift;
out vec2 tex;
out vec3 world, n, shade;
out float distanceToEye,edge;
out vec4 tint;
void main() {
  tex=uv; world=pos+vec3(0.,0.,lift); n=normal; edge=height;
  tint=vec4(1.,1.,1.,0.);
  if(propPass>.5) {
    world=instancePosition(pos);
    n=vec3(rotateXY(normal.xy),normal.z);
    tint=vec4(pigment.rgb*rotation.z,pigment.w);
  }
  shade=shadowPoint(world)*.5+.5;
  vec3 d=world-eye;
  float z=dot(d,forward);
  vec2 xy=vec2(dot(d,right)/aspect,dot(d,up))/span;
  distanceToEye=length(d);
  float near=1.5, far=8./invRadius;
  gl_Position=aerial>.5 ? vec4(xy,z*invRadius*.25,1.)
      : vec4(xy,((far+near)*z-2.*near*far)/(far-near),z);
}
`;
const sceneFragment=`
uniform sampler2D paint,localLight,mirrorImage,fleet;
uniform vec2 viewport;
uniform float mirrorPass,reflectRoad;
uniform int category;
uniform vec4 lamps[5];
uniform vec3 lightPatch;
uniform highp sampler2DShadow shadowTex;
uniform vec3 sun;
uniform float invRadius,aerial,glow,activeSignal,alarm,thickFog;
uniform vec3 radioPos;
uniform vec4 carPulse;
in vec2 tex;
in vec3 world,n,shade;
in float distanceToEye,edge;
in vec4 tint;
uniform float propPass;
uniform vec3 eye;
out vec4 outColor;
float hash2(vec2 p) {
  vec3 p3=fract(vec3(p.xyx)*vec3(.1031,.103,.0973));
  p3+=dot(p3,p3.yzx+33.33);
  return fract((p3.x+p3.y)*p3.z);
}
float water(vec2 p) {
  vec2 a=floor(p), f=smoothstep(vec2(0.),vec2(1.),fract(p));
  return mix(mix(hash2(a),hash2(a+vec2(1,0)),f.x),
             mix(hash2(a+vec2(0,1)),hash2(a+1.),f.x),f.y);
}
void main() {
  if(mirrorPass>.5 && world.z<6.1) discard;
  int surface=int(tint.w+.5);
  if(surface==7) {
    // Diamond mesh on a single plane. Discard individual slivers once the
    // pattern would alias, retaining the actual posts, rails and barbed wire.
    vec2 wire=vec2(tex.x+tex.y,tex.x-tex.y)/11.;
    vec2 pitch=fwidth(wire);
    vec2 grid=abs(fract(wire+.5)-.5);
    if(distanceToEye>1360. || min(pitch.x,pitch.y)>.45 ||
       min(grid.x,grid.y)>.041) discard;
  }
  bool leaf=surface==1;
  vec4 albedo=vec4(tint.rgb,1.);
  if(leaf){
    vec4 sampleLeaf=texture(paint,tex);
    if(sampleLeaf.a<.4) discard;
    albedo.rgb*=.54+.46*sampleLeaf.r;
  } else if(propPass<.5) albedo*=texture(paint,tex);
  if(albedo.a<.31) discard;
  vec3 normal=normalize(n);
  if(propPass>.5 && !leaf && !gl_FrontFacing) normal=-normal;
  float facing=max(dot(normal,sun),0.);
  if(leaf) facing=.18+.82*abs(dot(normal,sun));
  vec2 stepUV=1./vec2(textureSize(shadowTex,0));
  float depth=shade.z-stepUV.x*.15;
  float light=0.;
  for(int i=0;i<4;i++) {
    vec2 o=(vec2(float(i%2),float(i/2))-.5)*stepUV;
    light+=texture(shadowTex,vec3(shade.xy+o,depth))*.25;
  }
  vec3 base=albedo.rgb;
  vec3 ambient=vec3(.253,.321,.401) * (.95+.11*normal.z+.07*normal.x-.03*normal.y);
  vec3 direct=vec3(.27,.396,.555)*sqrt(facing)*light;
  vec3 lit=base*(ambient+direct)*mix(.76,1.,smoothstep(0.,45.,edge));
  vec3 viewDir=normalize(eye-world);
  if(propPass>.5){
    if(leaf) lit=lit*vec3(.86,1.,1.1)*(.94+.1*normal.z)+base*vec3(.015,.02,.051);
    if(surface==9)lit=texture(fleet,tex).rgb*vec3(.59,.64,.69);
    if(surface==11)lit+=base*(.33+.26*pow(1.-abs(dot(normal,viewDir)),2.));
    if(surface==10){
      vec2 q=world.xy+world.zz*vec2(.83,-.34);
      float fleck=water(q*.92);
      float grime=.35*water(q*.073)+.36*water(q*.23)+.29*fleck;
      float dirt=smoothstep(.29,.82,grime)*(1.-smoothstep(9.,36.,world.z));
      lit=mix(lit*(.9+.16*fleck),vec3(.082,.073,.062),dirt);
    }
    if(surface==2 || surface==5 || surface==10) {
      vec3 r=reflect(normalize(world-eye),normal);
      vec3 skyTint=mix(vec3(.035,.064,.08),vec3(.2,.34,.48),smoothstep(-.15,.75,r.z));
      // Broken reflections through a belt of trees, roofs and lit panes.
      vec2 street=vec2(atan(r.y,r.x)*5.5,r.z*8.);
      float canopy=water(street*vec2(1.45,2.71));
      float roofline=.21*hash2(vec2(floor(street.x*.77),3.))+.27*canopy;
      skyTint*=.31+.60*smoothstep(roofline-.08,roofline+.04,r.z);
      float panes=step(.81,hash2(floor(street*vec2(6.,3.))))*step(.17,fract(street.x*6.))*step(.45,fract(street.y*3.));
      skyTint+=vec3(.37,.25,.135)*panes*step(.04,r.z)*step(r.z,roofline);
      float fresnel=pow(1.-abs(dot(normal,normalize(eye-world))),3.);
      float streak=water(vec2((world.x+world.y)*.73,world.z*.048));
      float dust=water(world.xy*.32+world.z*.07);
      float grime=clamp(.13+.17*streak+.12*dust+.46*(1.-smoothstep(7.,34.,world.z)),0.,.86);
      lit=mix(lit,skyTint,(surface==2?.47+.43*fresnel:.06+.21*fresnel)*(1.-grime*.6));
      if(surface==2 || surface==10)lit=mix(lit,vec3(.105,.093,.077),grime*grime*.72);
      lit+=pow(max(0.,dot(sun,r)),36.)*vec3(.23,.34,.42)*(1.-grime);
      if((surface==5 || surface==10) && base.r>base.b*2.) {
        lit+=base*(.06+.12*normal.y+.25*pow(1.-abs(dot(normal,normalize(eye-world))),3.));
      }
    }
    if(surface==3) lit=base*1.24;
    if(surface==4 || surface==6) {
      vec3 a=floor(world*vec3(.59,.61,surface==4 ? .13 : .55));
      lit*=.89+.22*fract(sin(dot(a,vec3(3.76,23.897,17.43)))*1677.);
    }
  } else {
    lit=mix(lit,base*1.06,glow);
    if(category==2 && base.r>.39 && base.r>base.g*1.12 && base.g>base.b*1.24){
      float unit=hash2(floor(tex*vec2(4.,2.))+normal.xy*15.);
      lit+=base*vec3(1.03,.76,.52)*smoothstep(.55,.91,unit);
    }
    if(category==3) lit+=base*vec3(.21,.23,.22);
    if(category==8 || category==9) {
      vec2 part=abs(normal.z)>.5 ? world.xy : vec2(world.x+world.y,world.z);
      float dust=water(part*.41)*.24+water(part*.095)*.30+water(part*.018)*.46;
      float h=mod(world.z+2.,156.);
      float foot=1.-smoothstep(3.,48.,h);
      float patchy=smoothstep(.23,.82,dust);
      float soil=category==8 ? foot*(.11+.51*patchy) : .12*patchy;
      lit*=.86+.25*dust;
      lit=mix(lit,lit*vec3(.53,.41,.34),soil);
    }
    if(category==4) lit=base*vec3(.94,1.12,1.10);
    if(category==5) lit=base*vec3(1.46,.72,.42);
  }
  if(carPulse.w>0.) {
    vec3 delta=abs(world-carPulse.xyz);
    vec3 offset=delta-vec3(106.,28.,0.);
    float lamp=1.-smoothstep(2.,84.,length(offset));
    float pool=smoothstep(85.,132.,delta.x)*(1.-smoothstep(120.,257.,delta.x))*
               (1.-smoothstep(33.,103.,delta.y))*(1.-smoothstep(33.,92.,delta.z));
    if(surface==8 && delta.x<145. && delta.y<62.)lit+=vec3(.96,.55,.13)*carPulse.w;
    lit+=vec3(.47,.174,.027)*carPulse.w*(.63*lamp*lamp+.85*pool);
  }
  lit+=activeSignal*vec3(.02,.29,.15);
  if(alarm>0.) lit+=vec3(.66,.09,.015)*alarm*(1.-smoothstep(25.,380.,distance(world,radioPos)));
  if(aerial<.5) {
    vec3 dl=world-lightPatch;
    vec2 xy=dl.xy/1536.+.5;
    vec3 diffuse=texture(localLight,xy).rgb-.502;
    float mask=1.-smoothstep(500.,760.,max(abs(dl.x),abs(dl.y)));
    float foot=1.-smoothstep(4.,64.,abs(dl.z));
    float ceiling=1.-smoothstep(140.,206.,abs(dl.z));
    lit+=base*mask*(min(diffuse,vec3(0.))*foot*.26+max(diffuse,vec3(0.))*ceiling*1.28);
    // The atlas packs roads, playing fields, grass and ponds together. Use
    // the unlit paint colour to separate neutral wet tarmac and blue-green water.
    float moisture=category==1?1.:0.,pond=0.;
    if(propPass<.5 && category==7 && normal.z>.9){
      float grey=distance(base,vec3(77.,81.,80.)/255.);
      float chroma=max(max(base.r,base.g),base.b)-min(min(base.r,base.g),base.b);
      float tarmac=(1.-smoothstep(.054,.133,grey))*(1.-smoothstep(.031,.067,chroma));
      pond=smoothstep(.095,.163,min(base.b,base.g)-base.r)
          *(1.-smoothstep(.104,.146,abs(base.b-base.g)));
      moisture=max(pond,tarmac);
      vec2 q=world.xy;
      float grain=.62*water(q*.39)+.38*water(q*.093);
      lit*=mix(.8+.4*grain,1.,pond);
    }
    bool reflective=propPass<.5 && moisture>.002 && normal.z>.9;
    for(int i=0;i<5;i++) {
      vec3 d=lamps[i].xyz-world;
      float falloff=max(0.,1.-length(d)/max(1.,abs(lamps[i].w)));
      vec3 lightColor=lamps[i].w<0.?vec3(1.23,.241,.063):mix(vec3(.54,.52,.38),vec3(.36,.52,.56),step(.29,hash2(floor(lamps[i].xy*.25))));
      float incidence=clamp(.49+.51*dot(normal,normalize(d)),.13,1.);
      lit+=lightColor*(base+.19)*incidence*falloff*falloff;
      if(lamps[i].w<0.) {
        float z=dot(d,viewDir);
        vec3 offset=d-viewDir*z;
        float halo=1./(1.+dot(offset,offset)*.0028);
        float visibility=smoothstep(-16.,8.,z)*(1.-smoothstep(60.,750.,length(lamps[i].xyz-eye)));
        lit+=lightColor*halo*visibility*.67;
      }
      if(reflective) {
        float highlight=pow(max(0.,dot(normalize(d),reflect(-viewDir,normal))),24.);
        lit+=lightColor*falloff*highlight*.62*moisture;
      }
    }
    if(reflective && reflectRoad>.5 && world.z<6.1) {
      vec2 q=world.xy;
      float raindrop=water(q*.56);
      float ripples=mix(water(q*.14),water(q*vec2(.042,.181)),pond)+.57*raindrop-.79;
      float wet=smoothstep(.15,.84,water(q*.011)+ripples*.19);
      vec2 uv=gl_FragCoord.xy/viewport+vec2(ripples*.012,(raindrop-.5)*.018);
      vec3 reflected=texture(mirrorImage,uv).rgb;
      float edgeDim=smoothstep(.01,.14,uv.y);
      float fresnel=pow(1.-max(0.,viewDir.z),3.);
      vec3 glossy=lit*vec3(.69,.79,.89)+reflected*(.17+.39*wet+.22*fresnel)*edgeDim;
      vec3 lake=lit*vec3(.31,.51,.55)+reflected*(.49+.39*fresnel)*edgeDim;
      lit=mix(lit,mix(glossy,lake,pond),moisture);
      lit+=vec3(.62,.78,.99)*pow(max(0.,dot(reflect(-viewDir,normal),sun)),39.)*wet*.35*moisture;
    }
  }
  float dist=length(world-eye);
  float mist=(1.-smoothstep(0.,285.,max(world.z,0.)))*(.07+.105*water(world.xy*.002));
  float fog=1.-exp(-dist*(.000184+thickFog*.00015));
  fog=clamp(fog+mist*smoothstep(230.,1800.,dist),0.,.985);
  vec3 fogColor=mix(vec3(.196,.279,.337),vec3(.121,.184,.242),smoothstep(22.,1100.,world.z));
  lit=mix(lit,fogColor,fog*(1.-aerial));
  if(aerial>.5) lit=mix(lit,base*.85,.59);
  lit=max(lit,vec3(.009,.017,.023));
  outColor=vec4(lit,1.);
}
`;
const skyVertex=`
out vec2 screen;
void main(){
  screen=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);
  gl_Position=vec4(screen,1.,1.);
}
`;
const skyFragment=cameraVars+`
uniform vec3 sun;
uniform float aerial;
in vec2 screen;
out vec4 outColor;
float noise(float x){ return fract(13.174*sin(x*41.271)); }
float smoothNoise(float x){
  return mix(noise(floor(x)),noise(floor(x)+1.),smoothstep(0.,1.,fract(x)));
}
float ridge(float a) {
  return smoothNoise(a*8.)*.060+smoothNoise(a*17.)*.032
     +smoothNoise(a*37.)*.017+smoothNoise(a*89.)*.006+smoothNoise(a*180.)*.003;
}
float cloudNoise(vec2 xy) {
  vec2 a=floor(xy), f=smoothstep(vec2(0.),vec2(1.),fract(xy));
  float n=dot(a,vec2(1.,83.));
  return mix(mix(noise(n),noise(n+1.),f.x),mix(noise(n+83.),noise(n+84.),f.x),f.y);
}
void main(){
  if(aerial>.5) {
    vec2 p=screen*vec2(aspect,1.)*15.;
    vec2 grid=abs(fract(p-.5)-.5)/fwidth(p);
    float line=1.-clamp(min(grid.x,grid.y),0.,1.);
    outColor=vec4(vec3(.09,.143,.17)+.022*line-.03*length(screen),1.);
    return;
  }
  vec3 ray=normalize(forward+span*(right*screen.x*aspect+up*screen.y));
  float h=max(0.,ray.z);
  float alignment=max(0.,dot(sun,ray));
  vec3 sky=mix(vec3(.213,.299,.368),vec3(.044,.084,.144),smoothstep(-.045,.66,h));
  sky=mix(sky,vec3(.008,.023,.057),smoothstep(.48,1.1,h));
  vec2 cloud=ray.xy*vec2(1.8,3.8)/(max(.025,h)+.093);
  float cirrus=.47*cloudNoise(cloud)+.27*cloudNoise(cloud*2.24)+.15*cloudNoise(cloud*5.13)
               +.074*cloudNoise(cloud*11.36)+.041*cloudNoise(cloud*24.);
  float vapor=smoothstep(.34,.76,cirrus)*smoothstep(.033,.265,h);
  sky+=vec3(.102,.148,.21)*pow(alignment,10.);
  sky+=vec3(.24,.32,.42)*pow(alignment,153.);
  float moon=smoothstep(.99923,.99936,alignment);
  sky+=vec3(.53,.55,.59)*moon*(.73+.3*cloudNoise(ray.xy*128.));
  sky=mix(sky,vec3(.056,.103,.149)+vec3(.148,.221,.247)*pow(alignment,38.),vapor*.74);
  float a=atan(ray.y,ray.x);
  float south=.58-.35*ray.y;
  sky=mix(sky,vec3(.174,.237,.29),1.-smoothstep(-.003,.002,ray.z-ridge(a)*south));
  sky=mix(sky,vec3(.124,.184,.227),1.-smoothstep(-.002,.002,ray.z-ridge(a+12.)*.62*south+.009));
  sky=mix(sky,vec3(.067,.098,.129),1.-smoothstep(-.002,.002,ray.z-ridge(a+30.)*.36*south+.013));
  outColor=vec4(sky,1.);
}
`;
function lighting(p) {
  vector(p,"origin",center);
  vector(p,"lightR",lightAxes[0]);
  vector(p,"lightU",lightAxes[1]);
  vector(p,"lightF",lightAxes[2]);
  number(p,"invRadius",1/radius);
}
async function loadTexture(url) {
  let im;
  if(url) {
    im=new Image();
    // Keep full-resolution data images in the document load lifecycle, so
    // the first paint and offline screenshots both see the finished atlas.
    await new Promise((resolve,reject)=>{
      im.onload=resolve;
      im.onerror=()=>reject(Error("材质载入失败"));
      im.src=url;
    });
  }
  const t=gl.createTexture();
  gl.bindTexture(gl.TEXTURE_2D,t);
  if(im) gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,im);
  else gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array([149,151,145,255]));
  gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);
  const ext=gl.getExtension("EXT_texture_filter_anisotropic");
  if(ext) gl.texParameterf(gl.TEXTURE_2D,ext.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(4,gl.getParameter(ext.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
  return t;
}
let scene, sky, textures, batches=[];
function uploadGeometry() {
  let offset=0;
  for(const [i,group] of parts.entries()) {
    for(const {device,count} of group) {
      const glow=/radio|power|tube|signal|menu|pc|score/.test(materials[i][0]) ? .68 : 0;
      const name=materials[i][0];
      const category=/\/(asphalt|stone|paint|pond|pool)$/.test(name)?1:
        /\/(windows|faculty|campus|residence|glazing)$/.test(name)?2:
        /\/(name_|side_|room_|gate|fm|entrance|evac|supply|road|strip|res$)/.test(name)?3:
        name.startsWith("xdu/tube")?4:name.endsWith("/signal")?5:name.includes("scare_casement_")?6:
        name==="xdu/sitemap"?7:/\/(inside|plaster)/.test(name)?8:/\/(iron|silver|floor|ceiling|tile|wood|desk)/.test(name)?9:0;
      batches.push({i,offset,count,device,glow,category});
      offset+=count;
    }
  }
  const data=new Float32Array(offset*9);
  let cursor=0;
  for(const v of vertices) { data.set(v,cursor); cursor+=v.length; }
  vertices.length=0;
  gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER,data,gl.STATIC_DRAW);
  for(const [attr,count,start] of [[0,3,0],[1,2,3],[2,3,5],[3,1,8]]) {
    gl.enableVertexAttribArray(attr);
    gl.vertexAttribPointer(attr,count,gl.FLOAT,false,36,start*4);
  }
  return offset;
}
function bakeShadows(count) {
  const p=program(shadowPosition+CampusProps.vertex+`
  layout(location=0) in vec3 pos;
  layout(location=1) in vec2 uv;
  out vec2 tex;
  out float leaf;
  uniform float masked;
  void main() {
    vec3 point=propPass>.5 ? instancePosition(pos) : pos;
    gl_Position=vec4(shadowPoint(point),1.);
    leaf=propPass>.5 && abs(pigment.w-1.)<.1?1.:masked;
    tex=uv;
  }
  `, "in vec2 tex; in float leaf; uniform sampler2D paint; void main(){ if(leaf>.5 && texture(paint,tex).a<.37) discard; }");
  const size=Math.min(4096,gl.getParameter(gl.MAX_TEXTURE_SIZE));
  gl.activeTexture(gl.TEXTURE1);
  gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());
  gl.texStorage2D(gl.TEXTURE_2D,1,gl.DEPTH_COMPONENT24,size,size);
  for(const [key,value] of [
    [gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],
    [gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE],
    [gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE],[gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL]])
    gl.texParameteri(gl.TEXTURE_2D,key,value);
  const fb=gl.createFramebuffer();
  gl.bindFramebuffer(gl.FRAMEBUFFER,fb);
  gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,gl.getParameter(gl.TEXTURE_BINDING_2D),0);
  gl.drawBuffers([gl.NONE]);
  gl.readBuffer(gl.NONE);
  if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE) throw Error("显卡无法创建阴影缓冲区");
  gl.useProgram(p);
  lighting(p);
  gl.enable(gl.DEPTH_TEST);
  // Slope-scaled bias keeps grazing evening light from striping the road.
  gl.enable(gl.POLYGON_OFFSET_FILL);
  gl.polygonOffset(1.75,2);
  gl.viewport(0,0,size,size);
  gl.clear(gl.DEPTH_BUFFER_BIT);
  // Chipped frames cast narrow shadows through both sides of the opening.
  gl.activeTexture(gl.TEXTURE0);
  let start=0;
  for(const b of batches) if(b.category===6) {
    if(b.offset>start)gl.drawArrays(gl.TRIANGLES,start,b.offset-start);
    gl.bindTexture(gl.TEXTURE_2D,textures[b.i]);
    number(p,"masked",1);
    gl.drawArrays(gl.TRIANGLES,b.offset,b.count);
    number(p,"masked",0);
    start=b.offset+b.count;
  }
  if(start<count)gl.drawArrays(gl.TRIANGLES,start,count-start);
  garden.draw(p,true);
  gl.disable(gl.POLYGON_OFFSET_FILL);
  gl.bindFramebuffer(gl.FRAMEBUFFER,null);
  gl.deleteFramebuffer(fb);
  gl.deleteProgram(p);
  gl.activeTexture(gl.TEXTURE0);
}
function resize() {
  const dpr=Math.min(devicePixelRatio,1.75,2100/innerWidth);
  canvas.width=Math.round(innerWidth*dpr);
  canvas.height=Math.round(innerHeight*dpr);
  dirty=true;
}
// A local, ground-aligned light map adds contact shadows and fluorescent pools
// at the player's current storey. Rebuild only after leaving a 256 HU cell.
const localCanvas=document.createElement("canvas");
localCanvas.width=localCanvas.height=768;
const patchCtx=localCanvas.getContext("2d",{alpha:false});
let patch,localTexture;
function updateLightmap() {
  const [x,y,z]=eye, ox=Math.round(x/256)*256, oy=Math.round(y/256)*256;
  const spacing=humanZones.some(([l,b,r,t])=>l<=x&&x<=r&&b<=y&&y<=t)?156:208;
  const floor=alt<-64?Math.round(alt/32)*32:alt>spacing*.72?spacing*Math.round((alt+2)/spacing)-2:0;
  if(patch && (overview || (patch[0]===ox && patch[1]===oy && patch[2]===floor))) return;
  patch=[ox,oy,floor];
  const c=patchCtx;
  c.save();
  c.fillStyle="#808080"; c.fillRect(0,0,768,768);
  c.translate(384-ox*.5,384-oy*.5);c.scale(.5,.5);
  const local=new Set();
  for(let i=cell(ox)-3;i<=cell(ox)+3;i++) for(let j=cell(oy)-3;j<=cell(oy)+3;j++)
    for(const b of grid.get(key(i,j))||[]) local.add(b);
  const lamps=[];
  c.shadowColor="rgba(0,0,0,.70)"; c.shadowBlur=10; c.fillStyle="rgba(0,0,0,.67)";
  for(const b of local) {
    const dz=b[2]-floor;
    if((dz>104 && dz<195 || dz===440) && b.slice(6,12).some(i=>materials[i]?.[0].startsWith("xdu/tube"))) lamps.push(centerOf(b));
    if(dz>40 || b[5]-floor<18 || (moving.get(b)?.lift||0)>48) continue;
    c.fillRect(b[0],b[1],b[3]-b[0],b[4]-b[1]);
  }
  c.shadowBlur=6; c.fillStyle="rgba(0,0,0,.32)";
  const footprints={curb128:[11,64],hedge256:[128,44],screen256:[6,128],yardbox:[64,192],skipbin:[192,61],bus:[231,53],filegroup:[13,32],piano:[24,43],washer:[17,17],dryer:[17,17],printer:[14,13],desklamp:[7,7],folding:[18,44],workdesk:[21,52],chair:[11,12],sofa:[21,52],bed:[19,47],bush:[32,31],pot:[17,16],
    car:[105,42],alarmcar:[108,44],bike:[31,9],hatchback:[80,36],wire512:[5,256],bench:[40,14],rock:[30,20],cone:[10,10],bin:[13,13],barrier:[47,13],luggage:[12,13],lamp:[8,8]};
  for(const [kind,X,Y,Z,a] of props) {
    if(Math.abs(Z-floor)>15||Math.abs(X-ox)>795||Math.abs(Y-oy)>795||!footprints[kind]) continue;
    c.beginPath(); c.ellipse(X,Y,...footprints[kind],a*rad,0,Math.PI*2); c.fill();
  }
  c.shadowBlur=0;c.globalCompositeOperation="lighter";
  for(const [X,Y,Z] of lamps) {
    const high=Z-floor>410,r=high?516:270;
    const g=c.createRadialGradient(X,Y,0,X,Y,r);
    g.addColorStop(0,high?"rgb(51,46,40)":"rgb(52,72,67)");
    g.addColorStop(.5,high?"rgb(27,25,22)":"rgb(26,35,34)");g.addColorStop(1,"#000");
    c.fillStyle=g;c.fillRect(X-r,Y-r,r*2,r*2);
  }
  c.restore();
  gl.activeTexture(gl.TEXTURE2);
  if(!localTexture) {
    localTexture=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,localTexture);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
  }
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,localCanvas);
  gl.activeTexture(gl.TEXTURE0);
}
let mirror;
function prepareMirror() {
  const width=Math.round(canvas.width*.43),height=Math.round(canvas.height*.43);
  if(mirror?.width===width&&mirror?.height===height) return;
  if(mirror) {
    gl.deleteFramebuffer(mirror.fb);
    gl.deleteTexture(mirror.image);
    gl.deleteRenderbuffer(mirror.depth);
  }
  const image=gl.createTexture(),fb=gl.createFramebuffer(),depth=gl.createRenderbuffer();
  gl.bindTexture(gl.TEXTURE_2D,image);
  gl.texStorage2D(gl.TEXTURE_2D,1,gl.RGBA8,width,height);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
  gl.bindFramebuffer(gl.FRAMEBUFFER,fb);
  gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,image,0);
  gl.bindRenderbuffer(gl.RENDERBUFFER,depth);
  gl.renderbufferStorage(gl.RENDERBUFFER,gl.DEPTH_COMPONENT16,width,height);
  gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,depth);
  mirror={fb,image,depth,width,height};
}
function render() {
  dirty=false;
  showFuelMeshes();
  updateLightmap();
  const aspect=canvas.width/canvas.height;
  const [right,up,forward]=viewBasis(overview?azimuth:yaw,overview?tilt:pitch);
  const half=(axis)=>.5*dims.reduce((s,d,i)=>s+Math.abs(d*axis[i]),0);
  const span=overview ? Math.max(half(right)/aspect,half(up))*1.3/zoom : Math.tan(35*rad);
  const wet=!overview&&alt>=-17&&alt<30&&pitch<.8;
  const lights=new Float32Array(20);
  fixtures.map(l=>[distance(l,eye),l]).sort((a,b)=>a[0]-b[0]).slice(0,5)
          .forEach(([,l],i)=>lights.set(l,i*4));
  if(wet) prepareMirror();
  for(let pass=wet?1:0;pass>=0;pass--) {
    const width=pass?mirror.width:canvas.width,height=pass?mirror.height:canvas.height;
    gl.bindFramebuffer(gl.FRAMEBUFFER,pass?mirror.fb:null);
    gl.viewport(0,0,width,height);
    gl.activeTexture(gl.TEXTURE3);
    gl.bindTexture(gl.TEXTURE_2D,wet&&!pass?mirror.image:null);
    gl.activeTexture(gl.TEXTURE0);
    gl.frontFace(pass?gl.CW:gl.CCW);
    const flip=v=>pass?[v[0],v[1],-v[2]]:v;
    const viewEye=pass?[eye[0],eye[1],4-eye[2]]:overview?target:eye;
    for(const p of [sky,scene]) {
    gl.useProgram(p);
    vector(p,"right",flip(right)); vector(p,"up",flip(up)); vector(p,"forward",flip(forward));
    number(p,"span",span); number(p,"aspect",aspect); number(p,"aerial",+overview);
    if(p===sky) {
      gl.disable(gl.DEPTH_TEST);
      gl.disable(gl.CULL_FACE);
      gl.drawArrays(gl.TRIANGLES,0,3);
    } else {
      gl.enable(gl.DEPTH_TEST);
      gl.enable(gl.CULL_FACE);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      vector(scene,"eye",viewEye);
      number(scene,"mirrorPass",pass);
      number(scene,"reflectRoad",wet&&!pass?1:0);
      sampler(scene,"mirrorImage",wet&&!pass?3:0);
      gl.uniform2f(bind(scene,"viewport"),width,height);
      gl.uniform4fv(bind(scene,"lamps[0]"),lights);
      vector(scene,"lightPatch",patch);
      vector(scene,"radioPos",broadcastLamp);
      number(scene,"alarm",alarm);
      gl.uniform4fv(bind(scene,"carPulse"),carPulse);
      number(scene,"thickFog",thickFog);
      for(const {i,device,offset,count,glow,category} of batches) {
        gl.bindTexture(gl.TEXTURE_2D,textures[i]);
        number(scene,"glow",glow);
        sampler(scene,"category",category);
        number(scene,"lift",device?.lift||0);
        number(scene,"activeSignal",device?.on?1:0);
        if(category===6)gl.disable(gl.CULL_FACE);
        gl.drawArrays(gl.TRIANGLES,offset,count);
        if(category===6)gl.enable(gl.CULL_FACE);
      }
      number(scene,"activeSignal",0);
      garden.draw(scene,false,{eye,forward,span,aspect,overview,zoom});
    }
    }
  }
  positionHud(right,up,aspect,span);
  usableDevice();
}

// Route rehearsal and optional power panels. Combat runs in the game.
function notice(text) {
  clearTimeout(noticeTimer);
  $("notice").textContent=text;
  $("notice").hidden=false;
  noticeTimer=setTimeout(()=>$("notice").hidden=true,3650);
}
function chime(broadcast) {
  try {
    context ||= new AudioContext();
    context.resume().catch(()=>{});
    const notes=broadcast?[392,523,392,523]:[523,784];
    notes.forEach((hz,i)=>{
      const osc=context.createOscillator(), volume=context.createGain();
      const start=context.currentTime+i*(broadcast ? .29 : .105);
      osc.frequency.value=hz;
      osc.type=broadcast?"triangle":"sine";
      volume.gain.setValueAtTime(.0001,start);
      volume.gain.exponentialRampToValueAtTime(.07,start+.018);
      volume.gain.exponentialRampToValueAtTime(.0001,start+(broadcast ? .4 : .21));
      osc.connect(volume); volume.connect(context.destination);
      osc.start(start); osc.stop(start+.42);
    });
  } catch { /* Visual feedback remains usable without Web Audio. */ }
}
// A short illustrative siren, generated locally only after an explicit click
// or key press. The director and the physics triggers belong to the game.
function testAlarm(car) {
  car.on=true;
  soundingCar=car;
  car.started=performance.now();
  carPulse.set([...car.p,1]);
  notice("警报车试鸣　·　游戏中射击或撞击会引来尸潮");
  try {
    context ||= new AudioContext();
    context.resume().catch(()=>{});
    for(let i=0;i<6;i++) {
      const o=context.createOscillator(),g=context.createGain(),t=context.currentTime+i*.74;
      o.type="triangle";
      o.frequency.setValueAtTime(630,t);
      o.frequency.exponentialRampToValueAtTime(1080,t+.18);
      o.frequency.exponentialRampToValueAtTime(635,t+.51);
      g.gain.setValueAtTime(.0001,t);
      g.gain.exponentialRampToValueAtTime(.068,t+.02);
      g.gain.setValueAtTime(.056,t+.43);
      g.gain.exponentialRampToValueAtTime(.0001,t+.55);
      o.connect(g);g.connect(context.destination);o.start(t);o.stop(t+.58);
    }
  } catch { /* Audio may be disabled. Keep the warning and light cues. */ }
}
function usableDevice() {
  let goal=currentGoal();
  const nearby=!overview && switches.find(b=>!b.on && distance(b.p,eye)<164);
  const reached=goal && (!goal.finale || !fuel)
                     && Math.hypot(goal.pos[0]-eye[0],goal.pos[1]-eye[1])<(goal.radius??105)
                     && Math.abs(goal.pos[2]-alt)<64;
  if(!overview&&reached&&(!fuel?.phase || fuel.phase===4)) {
    const previous=goal;
    step++;
    goal=currentGoal();
    mapStage=goal?.index??previous.index;
    if(previous.index===2 && goal?.index!==2) seals.forEach(g=>g.open=true);
    if(goal?.finale && fuel?.phase===4)leaveFuel();
    notice(!goal?"已到达撤离点　·　路线预览完成":
      goal.finale&&fuel?"主线地点已全部经过　·　前往北操场呼叫电台":"已通过　"+previous.label);
  }
  selected=nearby||(!overview && radio && !radio.on && distance(radio.p,eye)<207 ? radio : null);
  if(!selected&&!overview&&!soundingCar)
    selected=alarmCars.find(c=>!c.on && distance(c.p,eye)<196 && Math.abs(c.p[2]-alt)<60);
  selected=fuelAction()||selected;
  $("useAction").hidden=!selected;
  $("useAction").firstElementChild.textContent=selected?.type==="pour"?"左键":"E";
  if(selected) $("useAction").lastElementChild.textContent=selected.caption|| (selected.type==="alarmcar"?"试鸣警报车 · 仅预览":selected===radio?"启动应急广播 · 可选":"接通电源 · 开启卷帘门");
  const atReserve=reserve && !overview && distance(eye,reserve.p)<295 && Math.sin(yaw)>.45;
  $("contents").hidden=!atReserve;
  if(atReserve) $("contents").textContent=reserve.open?"战备补给柜已解锁":"接通任意三处电源解锁补给柜";
  $("objective").hidden=overview||!goal;
  $("stageList").hidden=!overview||layer!==1||!stages.length;
  $("gridPower").hidden=!powered;
  $("gridPower").textContent=reserve?.open?"补给已解锁":"供电 "+powered+" / 3";
  if(fuelGuide()||!goal||goal!==currentGoal()) return;
  const [x,y]=goal.pos, angle=yaw-Math.atan2(y-eye[1],x-eye[0]);
  $("course").style.transform="rotate("+angle+"rad)";
  $("goalLabel").textContent=goal.finale&&fuel?"北操场 · 呼叫电台两次":goal.label;
  $("phaseLabel").textContent=goal.finale?"终章":stages[goal.index].title;
  $("progress").textContent=goal.finale?(fuel?fuel.need+" 桶 · 掩护 "+fuel.hold+" 秒":"撤离"):(step+1)+" / "+route.length;
  const dz=goal.pos[2]-alt;
  $("direction").textContent=(Math.abs(dz)>104?(dz>0?"上楼 · ":"下楼 · "):"")+
    Math.round(Math.hypot(x-eye[0],y-eye[1])/39.37)+" m　·　点击前往";
}
function activate() {
  if(!selected||overview) return;
  if(selected.type==="call"||selected.type==="can"||selected.type==="pour") {
    useFuel(selected);
  } else if(selected.type==="alarmcar") {
    testAlarm(selected);
  } else if(selected===radio) {
    radio.on=true;
    broadcastAt=performance.now();
    chime(true);
    notice("已启动应急广播");
  } else if(!selected.on) {
    selected.on=true;
    if(selected.gate) selected.gate.open=true;
    powered++;
    if(reserve && powered>=3 && !reserve.open) {
      reserve.open=true;
      notice("战备补给柜已解锁");
    } else notice("电源已接通　"+powered+" / "+switches.length);
    chime(false);
  }
  dirty=true;
  usableDevice();
}
function animateDevices(now,dt) {
  fuelTick(now);
  if(soundingCar) {
    const t=now-soundingCar.started;
    const pulse=t<4440&&t%740<320?1:0;
    if(carPulse[3]!==pulse) { carPulse[3]=pulse;dirty=true; }
    if(t>=4440)soundingCar=null;
  }
  if(broadcastAt!==null) {
    const t=(now-broadcastAt)*.001;
    const blink=t<11&&Math.floor(t/.72)%2===0?1:0;
    const fog=Math.round(clamp((t-6)/23,0,1)*90)/128;
    if(alarm!==blink||thickFog!==fog) { alarm=blink; thickFog=fog; dirty=true; }
  }
  for(const g of gates) if(g.open) {
    const height=g.box[5]-g.box[2]-(g===reserve?3:2);
    if(g.lift<height) {
      g.lift=Math.min(height,g.lift+dt*(g===reserve?90:125));
      dirty=true;
    }
  }
}

// Ground, head room and horizontal movement are tested against a local bucket
// of the same brush bounds that produced the visible triangles.
function clearance(x,y,z,step) {
  const r=14;
  let floor=-Infinity, ceiling=Infinity;
  for(let i=cell(x-r);i<=cell(x+r);i++) for(let j=cell(y-r);j<=cell(y+r);j++) {
    const bucket=grid.get(key(i,j));
    if(!bucket) continue;
    for(const b of bucket) {
      if(x+r<=b[0] || x-r>=b[3] || y+r<=b[1] || y-r>=b[4]) continue;
      const lift=moving.get(b)?.lift||0;
      if(b[5]+lift<=z+step) floor=Math.max(floor,b[5]+lift);
      else if(b[2]+lift>=z+72) ceiling=Math.min(ceiling,b[2]+lift);
      else return null;
    }
  }
  if(!isFinite(floor) || floor>ceiling-72) return null;
  return [floor,ceiling];
}
function landing(x,y,floorZ) {
  let fit;
  // Some viewpoint markers lie on curbs. Look nearby if furniture covers one.
  for(let r=0;r<=256;r+=16) {
    for(let a=0;a<Math.PI*2;a+=r?16/r:7) {
      const xx=x+r*Math.cos(a),yy=y+r*Math.sin(a);
      fit=clearance(xx,yy,floorZ,18);
      // A marker over a stair opening should search the landing, not drop a floor.
      if(fit && floorZ!==0 && fit[0]<floorZ-18) fit=null;
      if(fit) return [xx,yy,fit[0]];
    }
  }
  return null;
}
function jumpTo(spot,degrees,i,pitchAngle=4) {
  closePlaces();
  if(fuel?.phase && fuel.phase<4 && distance(spot,fuel.radio)>4300)leaveFuel();
  if(overview) toggleMap();
  eye[0]=spot[0]; eye[1]=spot[1]; alt=spot[2]; eye[2]=alt+62;
  velocity=0; walking=true;
  yaw=degrees*rad; pitch=pitchAngle*rad;
  keys.clear();
  nearest=i;
  dirty=true;
}
function teleport(i) {
  const [,x,y,degrees,floorZ=0]=points[i];
  const spot=landing(x,y,floorZ);
  if(!spot) throw Error("未找到可站立的位置 · "+points[i][0]);
  const start=i===0&&route.length;
  const facade=/竹园23号楼 · 门前|海棠18号楼 · 南门/.test(points[i][0]);
  jumpTo(spot,degrees,i,/轿厢选层/.test(points[i][0])?-12:/轿厢内侧/.test(points[i][0])?-7:/观光塔与叠水/.test(points[i][0])?23:/北步道看教学区/.test(points[i][0])?16:/东向院落/.test(points[i][0])?25:/竹园餐厅 · 南侧门廊/.test(points[i][0])?22:/南侧门廊|东侧门廊|钟塔|西侧落客区|西侧入口|副馆东梯|副馆博物馆 · 东入口/.test(points[i][0])?15:/题词石/.test(points[i][0])?10:/北侧框景|网安大楼 · 东翼/.test(points[i][0])?37:/网安大楼 · 会议中心入口/.test(points[i][0])?17:facade?24:/共用客厅|公共厅|连体桌/.test(points[i][0])?-9:start?8.5:reserve && i===points.length-1?12:4);
}
function inspectGoal(goal=currentGoal()) {
  if(!goal) return;
  const [x,y,z]=goal.pos;
  const floorZ=Math.abs(z)>10?z:0;
  const spot=landing(x,y,floorZ);
  if(!spot) { notice("该目标周围没有落脚处，请从附近地标步行前往"); return; }
  const next=(goal.finale?finale[goal.order+1]:route[route.indexOf(goal)+1])||goal;
  const angle=Math.atan2(next.pos[1]-y,next.pos[0]-x)/rad;
  const nearestPoint=points.reduce((best,p,i)=>{
    const d=v=>Math.hypot(x-v[1],y-v[2],(floorZ-(v[4]||0))*5);
    return d(p)<d(points[best])?i:best;
  },0);
  jumpTo(spot,angle,nearestPoint);
  if(goal!==currentGoal()) notice("查看位置　"+goal.label+"　·　进度保留");
}
function move(dt) {
  const axis=(a,b)=>Number(keys.has(a))-Number(keys.has(b));
  let horizontal=axis("KeyD","KeyA")+joyX, vertical=axis("KeyW","KeyS")+joyY;
  const turn=axis("ArrowRight","ArrowLeft"), look=axis("ArrowUp","ArrowDown");
  if(look||turn) orbit(turn*dt*1.8,-look*dt*1.3);
  if(!horizontal && !vertical && (walking||overview)) return;
  dirty=true;
  const [right,,forward]=viewBasis(overview?azimuth:yaw,0);
  const distance=dt*(overview?radius*.8/zoom:(keys.has("ShiftLeft")||keys.has("ShiftRight"))?465:220) /
    Math.max(1, Math.hypot(horizontal,vertical));
  const delta=right.map((v,i)=>(horizontal*v+vertical*forward[i])*distance);
  if(overview) {
    for(let k=0;k<2;k++) target[k]=clamp(target[k]+delta[k],boxLow[k],boxHigh[k]);
    return;
  }
  // Keep substeps shorter than a narrow brush and allow sliding along walls.
  const n=Math.max(1,Math.ceil(distance/6));
  for(let j=0;j<n;j++) {
    for(let i=0;i<2;i++) {
      if(!delta[i]) continue;
      const probe=[eye[0],eye[1]];
      probe[i]+=delta[i]/n;
      const fit=clearance(probe[0],probe[1],alt,walking?18:0);
      if(fit) { eye[i]=probe[i]; alt=Math.max(alt,fit[0]); }
    }
    const fit=clearance(eye[0],eye[1],alt,.01);
    if(!fit) { teleport(nearest);return; }
    velocity-=840*dt/n;
    alt=clamp(alt+velocity*dt/n,fit[0],fit[1]-72);
    walking=alt<=fit[0];
    if(walking||alt>=fit[1]-72) velocity=0;
  }
  eye[2]=alt+62;
  let best=Infinity;
  points.forEach(([,x,y,,floorZ=0],i)=>{
    // Prefer labels on the current storey. A normal jump or curb should never
    // switch places, and outdoor bridges can still use ground-level names.
    const dz=Math.abs(alt-floorZ);
    if(floorZ!==0 && dz>100) return;
    const d=Math.hypot(x-eye[0],y-eye[1],Math.max(0,dz-64)*8);
    if(i>=referenceCount && i!==nearest && d>76) return;
    if(d<best) { nearest=i; best=d; }
  });
}
function orbit(dx,dy) {
  if(overview) { azimuth-=dx; tilt=clamp(tilt+dy,-Math.PI/2,-.29); }
  else { yaw-=dx; pitch=clamp(pitch-dy,-1.49,1.49); }
  dirty=true;
}

const fmt=n=>String(n).padStart(2,"0");
let displayed=-1;
let layer=0;
const labels=[],choices=[];
const ticks=Array.from({length:25},()=>{
  const tick=document.createElement("span");
  $("scale").append(tick);
  return tick;
});
function positionHud(right,up,aspect,span) {
  const bearing=((90-(overview?azimuth:yaw)/rad)%360+360)%360;
  $("bearing").textContent=String(Math.round(bearing)%360).padStart(3,"0")+"°";
  ticks.forEach((el,i)=>{
    const angle=(Math.round(bearing/15)+i-12)*15;
    el.style.left=(122+(angle-bearing)*1.43)+"px";
    el.className=angle%45?"":"major";
    el.textContent=angle%45?"":["N","NE","E","SE","S","SW","W","NW"][((angle%360+360)%360)/45];
  });
  if(displayed!==nearest) {
    displayed=nearest;
    $("index").textContent="长安校区   /   "+fmt(nearest+1)+" — "+fmt(points.length);
    $("location").firstElementChild.textContent=points[nearest][0];
    choices.forEach((el,i)=>{
      el.setAttribute("aria-current",String(i===nearest));
      labels[i].setAttribute("aria-current",String(i===nearest));
    });
  }
  if(!overview) return;
  const project=p=>{
    const rel=sub(p,target);
    return [(.5+.5*dot(rel,right)/(span*aspect))*innerWidth,(.5-.5*dot(rel,up)/span)*innerHeight];
  };
  const [playerX,playerY]=project(eye);
  const heading=viewBasis(yaw,0)[2];
  $("you").style.left=playerX+"px"; $("you").style.top=playerY+"px";
  $("you").style.transform="rotate("+Math.atan2(dot(heading,right),dot(heading,up))+"rad)";
  $("you").hidden=layer===3;
  $("you").style.display=layer===3?"none":"";
  const compact=innerHeight<520 || innerWidth<660;
  const row=compact?29:34;
  const placed=[[playerX,playerY,18]];
  if(innerWidth<880) placed.push([innerWidth*.5,89,innerWidth]);
  const lines=[];
  drawRoute(project,lines);
  labels.forEach((el,i)=>{
    const [name,x,y,,floorZ=0]=points[i], [px,py]=project([x,y,floorZ+22]);
    const primary=/出生点|东门|报告厅|电路实验室|通信机房|阅览室|大学生活动中心|信远楼 Ⅱ|公寓|远望谷体育馆|博物馆|校医院|南社区|操场|北门|终南游泳馆|竹园23|海棠18|综合楼|维修站|地道|地下卸货|检票台|栈桥|窗边/.test(name);
    const visible=layer===0?(i===nearest||primary||referenceCount<14):layer===2;
    el.hidden=!visible||px<0||px>innerWidth||py<0||py>innerHeight;
    if(el.hidden) return;
    const live=switches.some(b=>b.on&&b.point===i) || (reserve?.open&&i===points.length-1) ||
               (radio?.on&&radio.point===i);
    el.classList.toggle("live",!!live);
    const longWidth=40+el.lastElementChild.textContent.length*13;
    const widths=(!compact && (layer!==2 || i<5 || i%2===0 || zoom>=1.45)) ? [longWidth,row] : [row];
    let chosen;
    const top=compact?108:116, bottom=innerHeight-(compact?62:92);
    tryWidths: for(const width of widths) {
      const tight=width===row;
      const limit=tight?5:1;
      for(let r=0;r<=limit;r++) for(let j=0;j<(r?8:1);j++) {
        const a=-Math.PI/2+j*Math.PI/4;
        const lx=clamp(px+Math.cos(a)*row*r,width*.5+5,innerWidth-width*.5-5);
        const ly=clamp(py-(tight?0:24)+Math.sin(a)*row*r,top,bottom);
        if(!placed.some(([x,y,w])=>Math.abs(x-lx)<(width+w)/2+2 && Math.abs(y-ly)<row-.1)) {
          chosen=[lx,ly,width];
          break tryWidths;
        }
      }
    }
    if(!chosen) { el.hidden=true; return; }
    placed.push(chosen);
    const [lx,ly,width]=chosen;
    el.classList.toggle("tight",width===row);
    el.style.left=lx+"px"; el.style.top=ly+"px";
    if(Math.hypot(lx-px,ly-py)>16 && (Math.hypot(playerX-px,playerY-py)>12 || i!==nearest))
      lines.push('<line x1="'+px+'" y1="'+py+'" x2="'+lx+'" y2="'+ly+'"/><circle cx="'+px+'" cy="'+py+'" r="3"/>');
  });
  $("leaders").innerHTML=lines.join("");
}
const routePins=[];
function drawRoute(project,lines) {
  const active=layer===1&&stages.length;
  const stage=stages[mapStage];
  if(active) {
    const coords=goals=>goals.map(g=>project(g.pos).join(",")).join(" ");
    lines.push('<polyline points="'+coords([...route,...finale])+'" stroke="#c0ced1" opacity=".61" stroke-dasharray="3 6" />');
    lines.push('<polyline points="'+coords(mapStage===stages.length-1?[...stage.goals,...finale]:stage.goals)+'" stroke="#ff975e" stroke-width="3" />');
    $("stageName").textContent=stage.title;
    $("stageIndex").textContent=(stage.chapter?"第 "+stage.chapter+" 章　":"")+"阶段 "+fmt(mapStage+1)+" / "+fmt(stages.length);
    $("stageStory").textContent="东门 → 西北门　·　已通过 "+Math.min(step,route.length)+" / "+route.length+" 个地点";
    $("previousStage").disabled=mapStage===0;
    $("nextStage").disabled=mapStage===stages.length-1;
  }
  const placed=[];
  routePins.forEach(({pin,row,goal},i)=>{
    const visible=active && goal.index===mapStage;
    pin.hidden=row.hidden=!visible;
    if(!visible) return;
    const [x,y]=project(goal.pos);
    pin.hidden=x<15||x>innerWidth-15||y<15||y>innerHeight-15;
    let u=x,v=y;
    for(let j=0;j<28 && placed.some(([l,t])=>Math.hypot(l-u,t-v)<33);j++) {
      const a=j*2.4,d=23*Math.sqrt(j+1);
      u=x+d*Math.cos(a); v=y+d*Math.sin(a);
    }
    if(Math.hypot(x-u,y-v)>5)
      lines.push('<line x1="'+x+'" y1="'+y+'" x2="'+u+'" y2="'+v+'"/>');
    placed.push([u,v]);
    pin.style.left=u+"px";pin.style.top=v+"px";
    for(const el of [pin,row]) {
      el.setAttribute("aria-current",String(i===step));
      el.classList.toggle("done",i<step);
    }
  });
}
function hints() {
  const opts=overview?[["拖动","旋转"],["滚轮","缩放"],["WASD","平移"],["点击地标","前往"],["M","返回"]]:
    [["WASD","移动"],[document.pointerLockElement?"ESC":"点击画面",document.pointerLockElement?"释放鼠标":"锁定视角"],["Shift","快跑"],["空格","跳跃"],["M","俯瞰"]];
  if(!overview && fuel?.phase && fuel.phase<4 && !document.pointerLockElement)
    opts.splice(3,1,["ESC","退出搬油"]);
  $("hints").innerHTML=opts.map(([k,v])=>"<span><kbd>"+k+"</kbd>"+v+"</span>").join("");
}
function closePlaces() {
  $("places").hidden=true;
  $("location").setAttribute("aria-expanded","false");
}
function toggleMap() {
  if(document.pointerLockElement) document.exitPointerLock();
  closePlaces();
  keys.clear();
  overview=!overview;
  $("overview").setAttribute("aria-pressed",String(overview));
  $("overview").lastElementChild.textContent=overview?"返回漫游":"俯瞰校园";
  $("markers").hidden=!overview;
  $("layers").hidden=!overview;
  document.body.classList.toggle("map",overview);
  if(overview) {
    azimuth=Math.PI*.5; tilt=-1.09; zoom=1;
    center.forEach((n,i)=>target[i]=n);
  }
  hints();
  dirty=true;
}
function controls() {
  points.forEach(([name],i)=>{
    for(const [id,list] of [["places",choices],["markers",labels]]) {
      const b=document.createElement("button"),num=document.createElement("span");
      num.className="num"; num.textContent=fmt(i+1);
      const caption=document.createElement(id==="markers"?"b":"span");
      caption.textContent=name;
      b.append(num,caption);
      b.setAttribute("aria-label",name);
      if(i>=referenceCount) b.className="station";
      b.onclick=()=>teleport(i);
      list.push(b);
      $(id).append(b);
    }
  });
  hints();
  $("location").onclick=()=>{
    $("places").hidden=!$("places").hidden;
    $("location").setAttribute("aria-expanded",String(!$("places").hidden));
    if(!$("places").hidden) choices[nearest].scrollIntoView({block:"nearest"});
  };
  $("overview").onclick=toggleMap;
  $("objective").onclick=inspectFuel;
  $("previousStage").onclick=()=>{ mapStage=Math.max(0,mapStage-1); dirty=true; };
  $("nextStage").onclick=()=>{ mapStage=Math.min(stages.length-1,mapStage+1); dirty=true; };
  for(const goal of [...route,...finale]) {
    const pin=document.createElement("button"), row=document.createElement("button");
    pin.className="goalPin"; pin.title=goal.label;
    pin.textContent=goal.finale?["呼","撤"][goal.order]:fmt(routePins.length+1);
    const number=document.createElement("span");
    number.textContent=goal.finale?["电台","撤离"][goal.order]:pin.textContent;
    row.append(number,document.createTextNode(goal.label));
    pin.onclick=row.onclick=()=>inspectGoal(goal);
    $("markers").append(pin);
    $("goals").append(row);
    routePins.push({pin,row,goal});
  }
  const options=Array.from($("layers").children);
  options[1].hidden=!route.length;
  options.forEach((el,i)=>{
    el.onclick=()=>{
      layer=i;
      options.forEach((button,k)=>button.setAttribute("aria-pressed",String(i===k)));
      dirty=true;
    };
  });
  $("useAction").onclick=activate;
  $("useAction").addEventListener("pointerdown",startPour);
  for(const event of ["pointerup","pointercancel","blur"])window.addEventListener(event,stopPour);
  $("full").hidden=!document.fullscreenEnabled;
  $("full").onclick=async()=>{
    if(document.fullscreenElement) await document.exitFullscreen();
    else await document.documentElement.requestFullscreen();
  };
  window.addEventListener("resize",resize);
  window.addEventListener("keydown",e=>{
    if(e.ctrlKey||e.metaKey||e.altKey) return;
    if(e.code==="Escape") {
      if(!$("places").hidden) closePlaces();
      else if(overview) toggleMap();
      else if(fuel?.phase && fuel.phase<4 && !document.pointerLockElement)leaveFuel();
      return;
    }
    if(e.code==="Space" && e.target.tagName==="BUTTON" && e.target.matches(":focus-visible")) return;
    if(e.code==="Space"||e.code.startsWith("Arrow")) e.preventDefault();
    if(e.repeat) return;
    keys.add(e.code);
    if(e.code==="KeyE") activate();
    if(e.code==="Space" && walking && !overview) { walking=false; velocity=265; }
    if(e.code==="KeyM") toggleMap();
    if(/^Digit[1-9]$/.test(e.code) && Number(e.key)<=points.length && Number(e.key)>0) teleport(Number(e.key)-1);
    if(overview && (e.code==="Equal"||e.code==="Minus")) {
      zoom=clamp(zoom*(e.code==="Equal"?1.3:1/1.3),.64,9);
      dirty=true;
    }
  });
  window.addEventListener("keyup",e=>keys.delete(e.code));
  window.addEventListener("blur",()=>{ keys.clear(); drag=null; releaseStick(); });
  canvas.addEventListener("wheel",e=>{
    if(overview) { zoom=clamp(zoom*Math.exp(-e.deltaY*.0013),.64,9); dirty=true; }
    e.preventDefault();
  },{passive:false});
  document.addEventListener("pointerlockchange",()=>{
    document.body.classList.toggle("locked",!!document.pointerLockElement);
    drag=null;
    hints();
  });
  document.addEventListener("mousemove",e=>{
    if(document.pointerLockElement===canvas) orbit(e.movementX*.0024,e.movementY*.0024);
  });
  canvas.addEventListener("pointerdown",e=>{
    closePlaces();
    canvas.focus();
    if(startPour(e) || document.pointerLockElement || e.button!==0) return;
    canvas.setPointerCapture(e.pointerId);
    drag={x:e.clientX,y:e.clientY,startX:e.clientX,startY:e.clientY,id:e.pointerId};
  });
  canvas.addEventListener("pointermove",e=>{
    if(!drag||e.pointerId!==drag.id) return;
    const scale=e.pointerType==="touch" ? .0058 : .0042;
    orbit((e.clientX-drag.x)*scale,(e.clientY-drag.y)*scale);
    drag.x=e.clientX; drag.y=e.clientY;
  });
  canvas.addEventListener("pointerup",e=>{
    if(!drag||e.pointerId!==drag.id) return;
    if(!overview && e.pointerType==="mouse" && Math.hypot(e.clientX-drag.startX,e.clientY-drag.startY)<4) {
      // Embedded browsers may not support pointer lock. Dragging still works.
      try { canvas.requestPointerLock?.()?.catch(()=>{}); } catch {}
    }
    drag=null;
  });
  canvas.addEventListener("pointercancel",()=>{ drag=null; });
  function releaseStick() {
    joyX=joyY=0;
    $("stick").firstElementChild.style.transform="";
  }
  $("stick").onpointerdown=e=>{ $("stick").setPointerCapture(e.pointerId); updateStick(e); };
  function updateStick(e) {
    if(!$("stick").hasPointerCapture(e.pointerId)) return;
    const r=$("stick").getBoundingClientRect();
    const x=e.clientX-r.left-r.width/2,y=e.clientY-r.top-r.height/2;
    const scale=Math.max(32,Math.hypot(x,y));
    joyX=x/scale; joyY=-y/scale;
    $("stick").firstElementChild.style.transform="translate("+joyX*33+"px,"+(-joyY*33)+"px)";
  }
  $("stick").onpointermove=updateStick;
  $("stick").onlostpointercapture=releaseStick;
}
function error(e) {
  $("load").hidden=false;
  $("load").textContent="无法预览校园　"+e.message;
  console.error(e);
}
async function start() {
  if(!gl) throw Error("请在支持 WebGL 2 的浏览器中打开，并开启图形加速。");
  canvas.addEventListener("webglcontextlost",e=>{
    e.preventDefault();
    error(new Error("图形设备连接中断，请刷新重试。"));
  });
  scene=program(sceneVertex,sceneFragment);
  sky=program(skyVertex,skyFragment);
  textures=await Promise.all(materials.map(([,url])=>loadTexture(url)));
  const count=uploadGeometry();
  garden=new CampusProps(gl,props);
  bakeShadows(count);
  gl.useProgram(scene); lighting(scene);
  sampler(scene,"paint",0); sampler(scene,"shadowTex",1); sampler(scene,"localLight",2); vector(scene,"sun",sun);
  gl.useProgram(sky); vector(sky,"sun",sun);
  controls(); resize();
  const openStop=()=>{
    const link=/^#goal-([0-9]+)$/.exec(window.location.hash);
    if(link && route[Number(link[1])-1]){
      inspectGoal(route[Number(link[1])-1]);
      return;
    }
    const match=/^#view-([0-9]+)$/.exec(window.location.hash);
    const index=match?Number(match[1])-1:0;
    teleport(index>=0 && index<points.length?index:0);
  };
  window.addEventListener("hashchange",openStop);
  openStop();
  render();
  $("load").hidden=true;
  let last=performance.now();
  function frame(now) {
    const dt=clamp((now-last)/1000,0,.065);
    animateDevices(now,dt);
    move(dt);
    last=now;
    if(dirty) render();
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}
start().catch(error);
