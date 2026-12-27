// WebGL recreation of the in-map timeout using the compiled camera marks.
// Particles share the depth buffer with the chapter. No captured frames.
class ClockSmoke {
  constructor(gl){
    this.gl=gl;
    this.program=compile(gl,cameras+`
uniform float age,extent;
uniform vec3 centre;
out vec2 tex;
out vec4 tone;
out float serial;
float seed(float i){return fract(sin(.83+34.1*i)*43758.47);}
void main(){
  float id=float(gl_InstanceID);
  serial=id;
  bool spark=id>41.5;
  bool fire=id>22.5 && !spark;
  float a=seed(id)*6.28318,b=2.*seed(id+78.)-1.,s=seed(id+191.);
  vec3 d=vec3(cos(a)*sqrt(1.-b*b),sin(a)*sqrt(1.-b*b),b);
  float t=max(0.,age-(spark?.037:.10)*s);
  vec3 drift;
  float radius;
  if(spark){
    // Jets of hot particles stream out first.  Shorten streaks as
    // drag slows them, then let gravity turn the cooler fragments down.
    bool jet=id<60.;
    vec3 velocity=d*(jet?10.4+5.2*s:4.6+6.8*s);
    velocity.z+=1.35;
    drift=velocity*(1.-exp(-2.65*t))*.378;
    drift.z-=3.3*t*t;
    radius=jet?.027+.024*s:.008+.013*s;
    tone=vec4(1.,.45+.49*s,.07+.57*s,(1.-smoothstep(.10,jet?.25+.13*s:.39+.39*s,t))*(jet?1.:.96));
  }else if(fire){
    drift=d*(.49+.54*s)*(1.-exp(-12.*t));
    drift.z+=.70*t;
    radius=(.24+.49*s)*(.27+.81*(1.-exp(-18.*t)));
    tone=vec4(mix(vec3(1.,.98,.83),vec3(.93,.19,.036),smoothstep(.055,.345,t)),
      .92*(1.-smoothstep(.095,.21+.39*s,t)));
  }else{
    drift=d*(.31+.55*s)*(1.-exp(-3.7*t));
    drift.z+=.94*t;drift.x+=.46*t;
    radius=(.30+.68*s)*(.36+1.36*(1.-exp(-2.4*t)));
    tone=vec4(mix(vec3(.082,.064,.053),vec3(.232,.207,.195),clamp(.45+.47*b,0.,1.)),
      (.27+.28*s)*smoothstep(.02,.27,t)*(1.-smoothstep(.58,2.22,t)));
  }
  tex=vec2(float(gl_VertexID&1),float(gl_VertexID>>1))*2.-1.;
  if(t<=0.||tone.a<.001){gl_Position=vec4(2.,2.,2.,1.);return;}
  vec3 v=centre-eye+drift*extent;
  float z=dot(v,forward);
  vec2 xy=vec2(dot(v,right),dot(v,up));
  if(spark){
    vec3 travel=d+vec3(0,0,.14-1.7*t*t);
    vec2 ray=vec2(dot(travel,right),dot(travel,up));
    vec2 u=normalize(ray+.001);
    xy+=radius*extent*(u*tex.x*length(ray)*(id<60.?18.:6.)*exp(-4.6*t)+vec2(-u.y,u.x)*tex.y*1.11);
  }else xy+=radius*extent*tex;
  const float front=1.85,back=43000.;
  gl_Position=vec4(xy/(span*vec2(aspect,1.)),((back+front)*z-2.*front*back)/(back-front),z);
}`,cameras+noiseGL+`
in vec2 tex;
in vec4 tone;
in float serial;
uniform float age;
out vec4 result;
void main(){
  float r=length(tex);
  if(r>1.)discard;
  vec4 c=tone;
  if(serial<41.5){
    vec2 p=tex*2.3+vec2(serial*6.,-age*2.2);
    float v=.46*rough(p)+.26*rough(p*2.3)+.17*rough(p*5.29)+.11*rough(p*12.);
    float rim=r+(serial>22.5?1.29:.72)*(.51-v);
    c.a*=1.-smoothstep(.27,1.03,rim);
    if(serial>22.5){
      float core=clamp(1.23-.85*rim-.8*age,0.,1.);
      c.rgb=mix(vec3(1.,.22,.037),tone.rgb,core);
      c.rgb=mix(c.rgb,vec3(1.,.98,.84),smoothstep(.48,.87,core));
      c.a*=.47+.53*core;
    }else c.rgb*=.55+.89*v;
  }else{
    float side=abs(tex.y);
    c.a*=1.-smoothstep(.21,1.,r);
    if(serial<60.){
      c.rgb=mix(vec3(1.,.97,.81),vec3(1.,.28,.035),smoothstep(.08,.90,side));
      c.a*=1.-smoothstep(.13,.98,side+.22*tex.x);
    }
  }
  result=c;
}`);
  }
  draw(camera,bursts){
    const gl=this.gl;
    gl.enable(gl.BLEND);gl.depthMask(false);
    gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
    gl.bindVertexArray(null);
    for(const q of bursts){
      this.program.set({...camera,...q});
      gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,136);
    }
    gl.disable(gl.BLEND);gl.depthMask(true);
  }
}

// The preview may be inspected from arbitrary camera positions. Do not
// mutate the player, access panels, keys or chapter while showing a shot.
function cutPose(data,t){
  const [at,seconds,fov,eye0,aim0,eye1,aim1]=data.shots.filter(k=>k[0]<=t).pop();
  const k=clamp((t-at-.034)/seconds,0,1);
  const blend=(a,b)=>plus(a,scaled(minus(b,a),k));
  const eye=blend(eye0,eye1),target=minus(blend(aim0,aim1),eye);
  const yaw=Math.atan2(target[1],target[0]),pitch=Math.atan2(target[2],Math.hypot(...target.slice(0,2)));
  const bursts=data.blasts.map(([start,centre,extent])=>({centre,extent,age:t-start})).filter(q=>q.age>0&&q.age<2.22);
  let flash=0,siren=ZERO,kick=0;
  for(const b of bursts){
    const s=Math.exp(-5.7*b.age);
    if(s>flash){siren=b.centre;flash=s;kick=.008*s*Math.sin(b.age*67);}
  }
  const burn=data.burn.filter(row=>row[0]<=t).pop();
  return {eye,yaw:yaw+.46*kick,pitch:pitch+kick,span:Math.max(Math.tan(fov*rad/2)*.75,.74*innerHeight/innerWidth),bursts,
          tint:burn?'rgba('+burn[1].join(',')+','+burn[2]/255+')':'transparent',siren,flash};
}
let calmCut=false;
function beginCut(){
  if(mode!==9||!chapter.cut)return;
  seconds=-1;interact=null;
  calmCut=matchMedia("(prefers-reduced-motion: reduce)").matches;
  retry=calmCut?.35:chapter.cut.duration;
  clearTimeout(prompt.handle);$("note").classList.remove("visible");
  keys.clear();drag=null;
  document.body.classList.add("cut");
  $("action").hidden=true;
  missionReadout();dirt=true;
}
function endCut(){
  document.body.classList.remove("cut");
  $("shade").style.removeProperty("background-color");
  view.shadowDirty=true;
}
function paintCut(){
  if(calmCut){$("shade").style.backgroundColor="#030303";return;}
  const q=cutPose(chapter.cut,Math.max(0,chapter.cut.duration-retry));
  view.frame(q.eye,q.yaw,q.pitch,q.flash,q.siren,null,q);
  $("shade").style.backgroundColor=q.tint;
}
