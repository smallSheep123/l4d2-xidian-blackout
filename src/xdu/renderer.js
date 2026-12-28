// WebGL2. Positions and angular conventions are the same as the level files.
const $=id=>document.getElementById(id);
const v3=(x,y,z)=>[x,y,z], minus=(a,b)=>a.map((v,i)=>v-b[i]), len=v=>Math.hypot(...v);
const plus=(a,b)=>a.map((v,i)=>v+b[i]), scaled=(v,n)=>v.map(x=>x*n);
const unit=v=>scaled(v,1/Math.max(.0001,len(v))), clamp=(v,l,r)=>Math.max(l,Math.min(r,v));
const rad=Math.PI/180;
// Menus display consecutive numbers. Scene files and bookmarks keep their
// authored IDs, including a redirect for each former chapter now joined.
const routeByIndex=new Map(db.route.flatMap(ch=>ch.sectors.map(id=>[id,ch])));
// The receiver is 72 HU east of the delivery trigger. Use the same point
// for the route book, the interactive map and the WebGL highlight.
const outlineKey=t=>t?.act==="switch"&&t.pos[2]<0?"pump":t?.act;
const receiptSlot=plus(routeByIndex.get(9).tasks.find(t=>t.act==="escape").pos,[72,0,57]);
function basis(yaw,pitch){
  const c=Math.cos(yaw),s=Math.sin(yaw),t=Math.cos(pitch),v=Math.sin(pitch);
  return [[c*t,s*t,v],[s,-c,0],[-c*v,-s*v,t]];
}
function bytes(id){
  const encoded=$(id).textContent;
  if(Uint8Array.fromBase64)return Uint8Array.fromBase64(encoded);
  const data=atob(encoded),a=new Uint8Array(data.length);
  for(let i=0;i<a.length;i++)a[i]=data.charCodeAt(i);
  return a;
}
async function unzip(id){
  const stream=new Blob([bytes(id)]).stream().pipeThrough(new DecompressionStream("gzip"));
  return await new Response(stream).arrayBuffer();
}
const cameras=`uniform vec3 eye,forward,right,up;
uniform float aspect, span, night;
uniform vec3 sun,shadeCentre,sx,sy;
uniform float shadeSize;
vec3 shadow(vec3 p) {
  vec3 t=p-shadeCentre;
  return vec3(dot(t,sx),dot(t,sy),-dot(t,sun)*.62)/shadeSize;
}`;
const vertex=cameras+CampusProps.vertex+`
layout(location=0) in vec3 pos;
layout(location=1) in vec2 uv;
layout(location=2) in vec3 normal;
layout(location=3) in float edge;
layout(location=7) in vec2 tag;
uniform vec3 delta;
uniform vec4 pivot;
uniform float isShadow;
out vec3 xyz,fn,sm;
out vec2 tex;
flat out vec2 style;
out vec4 ink;
out float occ;
void main(){
  tex=uv;
  xyz=pos+delta;
  fn=normal;
  if(pivot.z!=0. || pivot.w!=0.){
    mat2 yaw=mat2(pivot.z,pivot.w,-pivot.w,pivot.z);
    xyz.xy=pivot.xy+yaw*(xyz.xy-pivot.xy);
    fn.xy=yaw*fn.xy;
  }
  style=tag;
  ink=vec4(1.,1.,1.,0.);
  occ=edge;
  if(propPass>.5){
    xyz=instancePosition(pos)+delta;
    fn=vec3(rotateXY(normal.xy),normal.z);
    ink=vec4(pigment.rgb*rotation.z,pigment.w);
  }
  vec3 st=shadow(xyz);
  sm=.5+.5*st;
  if(isShadow>.5){gl_Position=vec4(st,1.);return;}
  vec3 t=xyz-eye;
  float z=dot(t,forward);
  vec2 xy=vec2(dot(t,right)/aspect,dot(t,up))/span;
  float near=1.85,far=43000.;
  gl_Position=vec4(xy,((far+near)*z-2.*near*far)/(far-near),z);
}`;
const noiseGL=`
float hash(vec2 q) {
  vec3 p=fract(vec3(q.xyx)*vec3(.1031,.11369,.13787));
  p+=dot(p,p.yzx+19.19);
  return fract((p.x+p.y)*p.z);
}
float rough(vec2 p){
  vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
  return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),mix(hash(i+vec2(0.,1.)),hash(i+vec2(1.)),f.x),f.y);
}
vec3 haze(){return mix(vec3(.57,.663,.707),vec3(.132,.19,.236),night);}
`;
const surfaceIn=`
uniform float propPass;
uniform sampler2D leaves;
uniform highp sampler2DArray t0,t1,t2,t3,t4,t5,t6,t7;
in vec3 xyz,fn,sm;
in vec2 tex;
flat in vec2 style;
in vec4 ink;
in float occ;
vec4 paper(){
  float id=style.x;
  if(id<255.5)return texture(t0,vec3(tex,id));
  if(id<511.5)return texture(t1,vec3(tex,id-256.));
  if(id<767.5)return texture(t2,vec3(tex,id-512.));
  if(id<1023.5)return texture(t3,vec3(tex,id-768.));
  if(id<1279.5)return texture(t4,vec3(tex,id-1024.));
  if(id<1535.5)return texture(t5,vec3(tex,id-1280.));
  if(id<1791.5)return texture(t6,vec3(tex,id-1536.));
  return texture(t7,vec3(tex,id-1792.));
}
`;
const depthPass=surfaceIn+`
void main(){
  if(propPass>.5){
    if(abs(ink.w-7.)<.1 || (abs(ink.w-1.)<.1 && texture(leaves,tex).a<.43))discard;
  }else if(style.y==4. && paper().a<.42) discard;
}`;
const litPass=surfaceIn+cameras+noiseGL+`
uniform sampler2D fleet,reflection;
uniform highp sampler3D volume;
uniform highp sampler2DShadow shade;
uniform vec2 viewport;
uniform float torch,reflecting,reflectAt,mirrorOn,alarm,display,waterTime;
uniform vec3 siren;
uniform vec4 lights[12];
uniform vec3 hues[12];
uniform int lampCount;
out vec4 result;
float visibility(){
  if(min(sm.x,sm.y)<=.002||max(sm.x,sm.y)>.998||sm.z<0.||sm.z>1.)return 1.;
  vec2 stepUV=1./vec2(textureSize(shade,0));
  float f=0.;
  float d=sm.z-.00066;
  for(int i=0;i<4;i++){
    vec2 q=(vec2(float(i%2),float(i/2))-.5)*stepUV;
    f+=texture(shade,vec3(sm.xy+q,d))*.25;
  }
  return mix(f,1.,smoothstep(.89,.996,max(abs(sm.x-.5),abs(sm.y-.5))*2.));
}
void main(){
  if(reflecting>.5 && xyz.z<reflectAt+1.)discard;
  bool inst=propPass>.5;
  int surface=inst?int(ink.w+.5):0;
  int kind=inst?0:int(style.y+.5);
  vec3 dir=xyz-eye;
  float d=max(1.,length(dir));
  dir/=d;
  bool leaf=surface==1;
  vec3 albedo=ink.rgb;
  if(surface==7){
    vec2 frame=vec2(tex.x+tex.y,tex.x-tex.y)/10.;
    vec2 grid=abs(fract(frame+.5)-.5);
    if(d>1400.||min(grid.x,grid.y)>.047||min(fwidth(frame.x),fwidth(frame.y))>.48)discard;
  }
  if(leaf){
    vec4 c=texture(leaves,tex);
    if(c.a<.45)discard;
    albedo*=.57+.43*c.r;
  }else if(!inst){
    vec4 c=paper(); if(c.a<.32)discard;
    albedo=c.rgb;
  }else if(surface==9)albedo=texture(fleet,tex).rgb;
  vec3 n=normalize(fn);
  if(dot(dir,n)>0.)n=-n;
  float a=visibility();
  float incidence=leaf?.14+.86*abs(dot(n,sun)):max(dot(n,sun),0.);
  vec3 ambient=mix(vec3(.555,.594,.654),vec3(.268,.326,.393),night);
  vec3 daylight=mix(vec3(.562,.533,.456),vec3(.228,.339,.467),night)*a*sqrt(incidence);
  vec3 lighting=ambient*(.9+.10*n.z+.04*n.x-.03*n.y)+daylight;
  vec3 at=vec3((xyz.xy+vec2(4096.,15360.))/128.,(xyz.z+95.)/158.+1.);
  vec3 pool=texture(volume,at/vec3(450.,540.,11.)).rgb;
  float ao=mix(.78,1.,smoothstep(0.,39.,occ));
  lighting=lighting*ao+pool*(.71+.64*night);
  for(int j=0;j<12;j++){
    if(j>=lampCount)break;
    vec3 deltaL=lights[j].xyz-xyz;
    float t=length(deltaL);
    float l=max(0.,1.-t/lights[j].w);
    lighting+=hues[j]*l*l*(.4+.6*max(dot(deltaL/max(t,1.),n),0.));
  }
  float cone=smoothstep(.913,.996,dot(dir,forward));
  float hotspot=smoothstep(.961,.999,dot(dir,forward));
  // Keep near-field labels, cloth, and the lamp-facing side of curved
  // props legible at arm's length. Let the spill reach the far corridor.
  if(torch>.5 && reflecting<.5){
    float nearFalloff=.47+.53*smoothstep(56.,345.,d);
    float beam=(.40*cone+.54*hotspot)*nearFalloff;
    lighting+=beam*vec3(.97,.96,.91)*max(.29,-dot(n,dir))*pow(1.-min(1.,d/1260.),1.6);
  }
  if(alarm>.0)lighting+=alarm*vec3(1.65,.29,.085)*max(0.,1.-length(siren-xyz)/450.);
  vec3 col=albedo*lighting;
  float edge=1.-abs(dot(n,dir));
  if(kind==2||kind==6||surface==10||surface==5||surface==2){
    vec3 r=reflect(dir,n);
    float stripe=rough(vec2(atan(r.y,r.x)*12.,r.z*9.));
    vec3 tint=mix(vec3(.04,.065,.079),haze()*1.38,smoothstep(.05,.49,r.z+stripe*.24));
    bool glass=kind==2||surface==2;
    float shine=pow(edge,2.3)*.56+.12;
    col+=tint*shine*(glass?1.1:.49);
    if(surface==10||glass)col+=.13*pow(max(0.,dot(r,sun)),65.);
  }
  if(surface==3||kind==1||surface==8)col=max(col,albedo*.97);
  if(kind==5||surface==9||surface==11)col+=albedo*.23;
  if(kind==4)col*=vec3(1.16,1.12,1.06);
  if(leaf)col*=vec3(.89,1.015,1.09);
  if(kind==3 && n.z>.76 && (xyz.z<33.||xyz.z>172.)){
    vec2 q=xyz.xy;
    float wetness=.59*rough(q*.014)+.26*rough(q*.055)+.15*rough(q*.234);
    float water=smoothstep(.4,.67,wetness);
    col*=1.-.17*water;
    if(mirrorOn>.5 && reflecting<.5 && abs(xyz.z-reflectAt)<12.){
      vec2 coord=vec2(gl_FragCoord.x/viewport.x,1.-gl_FragCoord.y/viewport.y);
      coord.y+=(rough(q*vec2(.013,.14))-.5)*.012;
      vec3 echo=texture(reflection,coord).rgb;
      col=mix(col,echo,clamp((water*.47+.11)*pow(edge,.75),0.,.68));
    }
  }
  float horizon=display>0.?display:mix(8700.,4900.,night);
  float fog=smoothstep(80.,horizon,d);
  fog*=.89+.10*rough(xyz.xy*.0006);
  col=mix(col,haze(),fog);
  col+=.017*(hash(gl_FragCoord.xy)-.5);
  // Compress the highlights of the flashlight without flattening the
  // shadows. Daylight uses the original response.
  col*=mix(1.,.92,night);
  col=col/(1.+max(col-(.82-.075*night),0.)*.89);
  if(kind==8){
    vec2 q=xyz.xy;
    vec2 wave=vec2(rough(q*vec2(.021,.074)+vec2(waterTime*.31,0.)),
                   rough(q*vec2(.068,.021)-vec2(0.,waterTime*.23)))-.5;
    float glint=pow(max(0.,dot(reflect(dir,normalize(vec3(wave*.29,1.))),normalize(vec3(-.42,.05,.84)))),36.);
    vec3 tint=vec3(.115,.29,.302)*(.62+.83*lighting);
    if(mirrorOn>.5 && reflecting<.5){
      vec2 coord=vec2(gl_FragCoord.x/viewport.x,1.-gl_FragCoord.y/viewport.y);
      tint=mix(tint,texture(reflection,clamp(coord+wave*.048,.002,.998)).rgb,.19+.48*edge);
    }
    result=vec4(mix(tint,haze(),fog)+glint*.42,.36+edge*.38);
  }else result=vec4(max(col,vec3(.001)),1.);
}`;
const skyVertex=`out vec2 screen;
void main(){
 screen=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);
 gl_Position=vec4(screen,1.,1.);
}`;
const skyPass=cameras+noiseGL+`
in vec2 screen;
out vec4 result;
float ridge(float x){
  return .064*rough(vec2(6.*x,7.))+.024*rough(vec2(19.*x,33.))+.009*rough(vec2(99.*x,122.));
}
void main(){
  vec3 ray=normalize(forward+span*(right*screen.x*aspect+up*screen.y));
  float h=max(0.,ray.z),m=max(0.,dot(ray,sun));
  vec3 sky=mix(haze(),mix(vec3(.19,.357,.53),vec3(.017,.041,.075),night),smoothstep(.01,.69,h));
  vec2 uv=ray.xy*vec2(1.7,3.2)/(max(.024,h)+.064);
  float clouds=rough(uv)*.42+.31*rough(uv*2.34)+.16*rough(uv*5.1)+.075*rough(uv*11.6)+.035*rough(uv*32.);
  float opacity=smoothstep(.23,.75,clouds)*smoothstep(.03,.24,h);
  sky+=vec3(.23,.34,.44)*pow(m,16.)+.36*pow(m,122.);
  sky+=vec3(.77,.75,.68)*smoothstep(.99926,.99936,m);
  sky=mix(sky,mix(vec3(.78,.793,.812),vec3(.081,.12,.166),night)+pow(m,44.)*.27,opacity*.89);
  float a=atan(ray.y,ray.x);
  float south=.72-.5*ray.y;
  for(float j=0.;j<3.;j+=1.){
    float mountain=1.-smoothstep(-.002,.002,ray.z-ridge(a+17.*j)*south*(1.-.26*j)+j*.011);
    sky=mix(sky,haze()*(.90-.12*j),mountain);
  }
  result=vec4(sky+.015*(hash(gl_FragCoord.xy)-.5),1.);
}`;

const ZERO=[0,0,0];
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
function compile(gl,v,f) {
  const program=gl.createProgram();
  for(const [type,src] of [[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]) {
    const sh=gl.createShader(type);
    gl.shaderSource(sh,"#version 300 es\nprecision highp float;\nprecision highp int;\n"+src);
    gl.compileShader(sh);
    if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(sh));
    gl.attachShader(program,sh);gl.deleteShader(sh);
  }
  gl.linkProgram(program);
  if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
  const vars={};
  for(let k=0;k<gl.getProgramParameter(program,gl.ACTIVE_UNIFORMS);k++){
    const entry=gl.getActiveUniform(program,k),key=entry.name.replace(/\[0\]$/,"");
    const loc=gl.getUniformLocation(program,entry.name);
    vars[key]=entry.type==gl.FLOAT?t=>gl.uniform1f(loc,t):
       entry.type==gl.FLOAT_VEC2?t=>gl.uniform2fv(loc,t):
       entry.type==gl.FLOAT_VEC3?t=>gl.uniform3fv(loc,t):
       entry.type==gl.FLOAT_VEC4?t=>gl.uniform4fv(loc,t):
       t=>gl.uniform1i(loc,t);
  }
  return {program,vars,set(obj={}){
    gl.useProgram(program);
    for(const name in obj)if(vars[name])vars[name](obj[name]);
  }};
}
function settings(gl,type,wrap,mips=false){
  gl.texParameteri(type,gl.TEXTURE_WRAP_S,wrap);gl.texParameteri(type,gl.TEXTURE_WRAP_T,wrap);
  gl.texParameteri(type,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
  gl.texParameteri(type,gl.TEXTURE_MIN_FILTER,mips?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR);
}
const gpuBind=(gl,i,handle,type=gl.TEXTURE_2D)=>{
  gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(type,handle);
};
async function art(gl,update){
  let raw=bytes("art"),at=0,out=[];
  const ext=gl.getExtension("EXT_texture_filter_anisotropic");
  const type=gl.TEXTURE_2D_ARRAY;
  gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);
  for(const [w,h,sizes] of db.tex){
    const texture=gl.createTexture();
    const channel=out.length+5;
    gpuBind(gl,channel,texture,type);
    gl.texStorage3D(type,1+Math.floor(Math.log2(Math.max(w,h))),gl.RGBA8,w,h,sizes.length);
    settings(gl,type,gl.REPEAT,true);
    if(ext)gl.texParameterf(type,ext.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(gl.getParameter(ext.MAX_TEXTURE_MAX_ANISOTROPY_EXT),4));
    for(let i=0;i<sizes.length;i+=16){
      const jobs=[];
      for(let j=i;j<Math.min(sizes.length,i+16);j++){
        const blob=new Blob([raw.subarray(at,at+=sizes[j])],{type:"image/webp"});
        jobs.push(createImageBitmap(blob,{resizeWidth:w,resizeHeight:h,resizeQuality:"high",premultiplyAlpha:"none"}));
      }
      const slices=await Promise.all(jobs);
      gpuBind(gl,channel,texture,type);
      slices.forEach((img,n)=>{
        gl.texSubImage3D(type,0,0,0,i+n,w,h,1,gl.RGBA,gl.UNSIGNED_BYTE,img);
        img.close();
      });
      update(at/raw.byteLength);
    }
    gl.generateMipmap(type);out.push(texture);
  }
  const volume=gl.createTexture(),data=new Uint8Array(await unzip("light"));
  gpuBind(gl,2,volume,gl.TEXTURE_3D);
  gl.texImage3D(gl.TEXTURE_3D,0,gl.RGB8,450,540,11,0,gl.RGB,gl.UNSIGNED_BYTE,data);
  settings(gl,gl.TEXTURE_3D,gl.CLAMP_TO_EDGE);
  gl.texParameteri(gl.TEXTURE_3D,gl.TEXTURE_WRAP_R,gl.CLAMP_TO_EDGE);
  return {atlases:out,volume};
}
class Section {
  static async from(n,gl,base=null){
    const blob=await unzip("scene"+n);
    const [nv,ni,sz]=new Uint32Array(blob,0,3);
    const info=JSON.parse(new TextDecoder().decode(new Uint8Array(blob,12+nv*4+ni*4,sz)));
    if(n===0){
      const alarmSlots=new Set(db.route.flatMap(c=>c.alarms.map(([x,y])=>x+","+y)));
      for(const obj of info.props)if(obj[0]==="car"&&alarmSlots.has(obj[1]+","+obj[2]))obj[0]="alarmcar";
    }
    const ch=routeByIndex.get(n),homes=ch?.fuel?.homes??[];
    homes.forEach((p,j)=>info.props.push(["fuelCan",p[0],p[1],p[2]-5,j*147,1]));
    const vertices=new Float32Array(blob,12,nv),indices=new Uint32Array(blob,12+nv*4,ni);
    const section=new Section(gl,info,base,vertices,indices);
    if(ch)section.bindObjectives(ch,vertices,indices);
    if(homes.length){
      // Only the instances just appended for this round, in mission order.
      // Props on shelves or in other chapters must never become objectives.
      const group=section.garden.groups.get("fuelCan.0");
      section.cans=group.rows.slice(-homes.length);
      section.canMesh=group.models[0];
      section.port=ch.fuel.port;
    }
    return section;
  }
  constructor(gl,info,base,vertices,indices){
    this.gl=gl;this.info=info;
    this.array=gl.createVertexArray();
    gl.bindVertexArray(this.array);
    this.vertex=gl.createBuffer();this.index=gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER,this.vertex);gl.bufferData(gl.ARRAY_BUFFER,vertices,gl.STATIC_DRAW);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,this.index);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,indices,gl.STATIC_DRAW);
    for(const [i,size,off] of [[0,3,0],[1,2,3],[2,3,5],[3,1,8],[7,2,9]]){
      gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,size,gl.FLOAT,false,44,4*off);
    }
    gl.bindVertexArray(null);
    gl.activeTexture(gl.TEXTURE0);
    this.garden=new CampusProps(gl,info.props,{shared:base?.garden});
    this.cans=[];
  }
  dispose(){
    const gl=this.gl;
    for(const {vao,element} of Object.values(this.objectives||{})){
      if(element){gl.deleteBuffer(element);gl.deleteVertexArray(vao);}
    }
    gl.deleteBuffer(this.index);gl.deleteBuffer(this.vertex);gl.deleteVertexArray(this.array);this.garden.dispose();
  }
  // Reuse the actual object triangles. The static switch housings and
  // receipt box are baked into the wall/street batches; select their
  // triangles once on entry, never the wall or the hidden cargo model.
  bindObjectives(ch,v,idx){
    const gl=this.gl,items=this.objectives={};
    const bind=(act,centre,radius,name,inside)=>{
      const ids=[];
      for(const [x,y,z,r,offset,count,,key] of this.info.parts){
        if(key!==name||Math.hypot(x-centre[0],y-centre[1],z-centre[2])>radius+r)continue;
        for(let k=offset;k<offset+count;k+=3){
          if(inside&&(!inside(idx[k]*11)||!inside(idx[k+1]*11)||!inside(idx[k+2]*11)))continue;
          ids.push(idx[k],idx[k+1],idx[k+2]);
        }
      }
      if(!ids.length)return;
      const vao=gl.createVertexArray(),element=gl.createBuffer();
      gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,this.vertex);
      gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.FLOAT,false,44,0);
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,element);
      gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint32Array(ids),gl.STATIC_DRAW);
      gl.bindVertexArray(null);
      items[act]={vao,element,count:ids.length,centre,radius};
    };
    const outlines=ch.required.map(i=>ch.tasks[i]);
    if(ch.street)outlines.push({act:"alarm",pos:ch.street.stand,panel:ch.street.pos});
    for(const t of outlines){
      if(t.act==="room"&&ch.roo)bind(t.act,plus(ch.roo,[0,0,17]),23,"xd_plush");
      else if(t.act==="timer")bind(t.act,ch.paper,23,"xd_paper");
      else if(t.act==="lock"&&ch.access)bind(t.act,ch.access.pos,21,"xd_lock");
      else if(t.act==="parcel"&&ch.mail)bind(t.act,ch.mail,28,"xd_express");
      else if(t.act==="aid"&&ch.aidbox)bind(t.act,ch.aidbox.home,22,"xd_aidbox");
      else if(t.act==="triage"&&ch.aidbox){
        const [x,y,z]=ch.aidbox.drop;
        bind(t.act,[x,y,z-24],65,"",j=>Math.abs(v[j]-x)<31&&Math.abs(v[j+1]-y)<60&&
          v[j+2]>z-51&&v[j+2]<z+25);
      }
      else if(t.act==="escape"){
        const [x,y,z]=plus(receiptSlot,[0,0,-57]);
        bind(t.act,[x+10,y,z+42],54,"",j=>v[j]>=x-8&&v[j]<=x+30&&
          Math.abs(v[j+1]-y)<=31&&v[j+2]>=z+5&&v[j+2]<=z+80);
      }else if(t.panel){
        // switchgear.mount uses the front USE point 8 HU off the plate.
        const [x,y,z]=t.panel,[nx,ny]=unit([t.pos[0]-x,t.pos[1]-y]);
        bind(outlineKey(t),[x-6*nx,y-6*ny,z],26,"",j=>{
          const dx=v[j]-x,dy=v[j+1]-y,d=dx*nx+dy*ny;
          return d>=-12.01&&d<=.01&&Math.abs(dy*nx-dx*ny)<=18.01&&Math.abs(v[j+2]-z)<=16.01;
        });
      }
    }
    if(ch.fuel){
      const radio=this.garden.groups.get("fieldRelay.0"),mesh=radio?.models[0];
      const row=radio?.rows.find(row=>Math.hypot(...minus(row.slice(0,3),ch.fuel.receiver))<1);
      if(mesh&&row)items.call={vao:mesh.vao,count:mesh.count,centre:row.slice(0,3),turn:row.slice(4,6),radius:37};
    }
  }
  draw(p,camera,shadow,delta,water=false){
    const gl=this.gl;
    const {eye,forward,right,up,span,aspect,maxDistance}=camera;
    // Test the bounding sphere against the actual four frustum planes.
    // Comparing its centre to a forward cone drops near corners of long
    // floors and walls while the eye is still inside their bounding sphere.
    const horizontal=span*aspect, ax=Math.hypot(1,horizontal), ay=Math.hypot(1,span);
    gl.bindVertexArray(this.array);
    p.vars.delta(ZERO);
    const fixed=[0,0,0,0];
    p.vars.pivot(fixed);
    let prev="";
    for(const [x,y,z,r,offset,count,tiny,name] of this.info.parts){
      if(name.startsWith("xd_pool_")!==water)continue;
      const shift=delta[name]??ZERO,hinge=delta.hinges?.[name];
      const radius=hinge?r+80:r;
      const dx=x+shift[0]-eye[0],dy=y+shift[1]-eye[1],dz=z+shift[2]-eye[2];
      const limit=(tiny?Math.min(maxDistance,2570):maxDistance)+radius;
      const d=dx*dx+dy*dy+dz*dz;
      if(d>limit*limit)continue;
      if(!shadow && d>radius*radius) {
        const zView=forward[0]*dx+forward[1]*dy+forward[2]*dz;
        if(zView < -radius ||
           Math.abs(right[0]*dx+right[1]*dy+right[2]*dz)>zView*horizontal+radius*ax ||
           Math.abs(up[0]*dx+up[1]*dy+up[2]*dz)>zView*span+radius*ay)continue;
      }
      if(name!==prev){p.vars.delta(shift);p.vars.pivot(hinge??fixed);prev=name;}
      gl.drawElements(gl.TRIANGLES,count,gl.UNSIGNED_INT,4*offset);
    }
    gl.bindVertexArray(null);
    p.vars.delta(ZERO);p.vars.pivot(fixed);
    if(!water)this.garden.draw(p.program,shadow,camera);
  }
}
// Draw the same cans into an isolated, depth-free mask. No prop-distance
// culling or wall tests here. The second pass touches only their projected
// footprints. In particular, the real cans stay shaded and depth-tested.
class ScavengeOutline {
  constructor(gl){
    this.gl=gl;
    this.texture=gl.createTexture();
    this.target=gl.createFramebuffer();
    this.mask=compile(gl,cameras+`
      layout(location=0) in vec3 pos;
      uniform vec3 centre;
      uniform vec2 turn;
      uniform int nozzle;
      uniform int objectKind;
      void main(){
        vec3 p=pos;
        if(objectKind==1)p-=centre;
        else if(nozzle==0){
          p.xy=vec2(pos.x*turn.x-pos.y*turn.y,pos.x*turn.y+pos.y*turn.x);
          if(objectKind==0)p.z-=10.;
        }else{
          // Front lip, flared collar and side of the trailer's filler.
          float a=float(gl_VertexID/2)*6.2831853/24.;
          bool top=(gl_VertexID%2)==0;
          float radius=top?6.06:7.3;
          p=vec3(radius*cos(a),top?0.:3.9,radius*sin(a));
          if(nozzle==2&&!top)p=vec3(0.);
        }
        vec3 q=centre-eye+p;
        float z=dot(q,forward);
        gl_Position=vec4(vec2(dot(q,right)/aspect,dot(q,up))/span,z-3.7,z);
      }`,`
      uniform int nozzle;
      uniform int dropped;
      out vec4 result;
      void main(){
        result=nozzle!=0?vec4(0,1,0,1):dropped!=0?vec4(0,0,1,1):vec4(1,0,0,1);
      }`);
    this.halo=compile(gl,skyVertex,`
      uniform sampler2D silhouette;
      uniform vec2 pixel;
      uniform int single;
      out vec4 result;
      void main(){
        vec2 uv=gl_FragCoord.xy/vec2(textureSize(silhouette,0));
        vec3 ink=texture(silhouette,uv).rgb;
        vec3 core=vec3(0.),penumbra=vec3(0.);
        for(int i=0;i<12;i++){
          float a=float(i)*.523598776;
          vec2 d=vec2(cos(a),sin(a))*pixel;
          vec3 edge=texture(silhouette,uv+d*1.35).rgb;
          core=max(core,edge);
          penumbra+=texture(silhouette,uv+d*2.8).rgb*.055+
                    texture(silhouette,uv+d*4.45).rgb*.025;
        }
        vec3 rim=(.74*core+penumbra)*(1.-max(max(ink.r,ink.g),ink.b));
        float alpha=max(max(rim.r,rim.g),rim.b);
        if(alpha<.012)discard;
        vec3 tint=rim.b==alpha?vec3(1.,.48,.10):rim.g>rim.r?vec3(1.,.877,.59):vec3(.97,.98,1.);
        result=single!=0?vec4(.96,.88,.69,min(.78,alpha*.84)):vec4(tint,min(.94,alpha));
      }`);
  }
  dispose(){
    const g=this.gl;
    g.deleteFramebuffer(this.target);g.deleteTexture(this.texture);
    g.deleteProgram(this.mask.program);g.deleteProgram(this.halo.program);
  }
  draw(camera,section,round,item=null){
    const gl=this.gl,{eye,right,up,forward,span,viewport:[w,h]}=camera;
    const pixels=Math.max(.9,w/innerWidth),focus=h/(2*span);
    const visible=[],patches=[];
    const project=(centre,turn,nozzle,dropped=0)=>{
      const q=minus(centre,eye),z=dot(q,forward);
      // As in the VPK, never scale the mission prop or the weapon. Only
      // the halo filter has a constant pixel width on screen.
      const r=item?.radius??(nozzle?9:15);
      if(z+r<=1.85)return;
      const dx=dot(q,right),dy=dot(q,up),horizontal=span*w/h;
      if(Math.abs(dx)>z*horizontal+r*Math.hypot(1,horizontal)||
         Math.abs(dy)>z*span+r*Math.hypot(1,span))return;
      const d=Math.max(1.85,z),x=dx/d,y=dy/d;
      const margin=focus*r/Math.max(1.85,z-r)*(1+Math.max(Math.abs(x),Math.abs(y)))+6*pixels;
      const cx=w*.5+x*focus,cy=h*.5+y*focus;
      const l=Math.max(0,Math.floor(cx-margin)),b=Math.max(0,Math.floor(cy-margin));
      const R=Math.min(w,Math.ceil(cx+margin)),T=Math.min(h,Math.ceil(cy+margin));
      if(l>=R||b>=T)return;
      visible.push({centre,turn,nozzle,dropped,objectKind:item?(item.element?1:2):0});
      // Paint each screen pixel at most once, even for overlapping cans.
      let box=[l,b,R,T];
      for(let i=patches.length-1;i>=0;i--){
        const [a,c,A,C]=patches[i];
        if(box[0]>=A||box[1]>=C||box[2]<=a||box[3]<=c)continue;
        patches.splice(i,1);
        box=[Math.min(a,box[0]),Math.min(c,box[1]),Math.max(A,box[2]),Math.max(C,box[3])];
        i=patches.length;
      }
      patches.push(box);
    };
    if(item)project(item.centre,item.turn??[1,0],0);
    else for(const id of round.left){
      const row=section.cans[id];
      if(!row?.[3]||id===round.held)continue;
      project([row[0],row[1],row[2]+10],[row[4],row[5]],0,round.dropped.has(id)?1:0);
    }
    // Mesh.fit scales the close-view lip centre to (5.05,-57.76,55.21)
    // relative to the trailer. Keep the original USE point unchanged.
    if(!item&&round.held!==null)project(plus(section.port,[1.05,2.24,.21]),[1,0],1);
    if(!visible.length)return;
    gl.bindFramebuffer(gl.FRAMEBUFFER,this.target);
    if(this.w!==w||this.h!==h){
      gpuBind(gl,11,this.texture);
      gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
      settings(gl,gl.TEXTURE_2D,gl.CLAMP_TO_EDGE);
      gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,this.texture,0);
      this.w=w;this.h=h;
    }
    gl.disable(gl.DEPTH_TEST);gl.depthMask(false);
    gl.clearBufferfv(gl.COLOR,0,[0,0,0,0]);
    gl.enable(gl.BLEND);gl.blendEquation(gl.MAX);
    this.mask.set(camera);
    gl.bindVertexArray(item?.vao??section.canMesh.vao);
    for(const target of visible){
      this.mask.set(target);
      if(item?.element)gl.drawElements(gl.TRIANGLES,item.count,gl.UNSIGNED_INT,0);
      else if(!target.nozzle)gl.drawArrays(gl.TRIANGLES,0,item?.count??section.canMesh.count);
      else{
        gl.bindVertexArray(null);
        gl.drawArrays(gl.TRIANGLE_STRIP,0,50);
        this.mask.vars.nozzle(2);
        gl.drawArrays(gl.TRIANGLE_STRIP,0,50);
      }
    }
    gl.bindVertexArray(null);
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);
    gl.blendEquation(gl.FUNC_ADD);
    gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
    gpuBind(gl,11,this.texture);
    const weight=pixels*(item ? .78 : 1);
    this.halo.set({silhouette:11,pixel:[weight/w,weight/h],single:+!!item});
    gl.enable(gl.SCISSOR_TEST);
    for(const [l,b,r,t] of patches){
      gl.scissor(l,b,r-l,t-b);
      gl.drawArrays(gl.TRIANGLES,0,3);
    }
    gl.disable(gl.SCISSOR_TEST);gl.disable(gl.BLEND);
    gl.depthMask(true);gl.enable(gl.DEPTH_TEST);gl.activeTexture(gl.TEXTURE0);
  }
}
class View {
  constructor(canvas){
    this.canvas=canvas;
    this.gl=canvas.getContext("webgl2",{alpha:false,antialias:true,depth:true,powerPreference:"high-performance"});
    if(!this.gl)throw Error("当前浏览器没有启用 WebGL 2，请在新版 Edge 或 Chrome 启用图形加速。你还可以直接打开校区导览图。");
    const g=this.gl;
    this.lit=compile(g,vertex,litPass);this.sky=compile(g,skyVertex,skyPass);
    this.depth=compile(g,vertex,depthPass);
    const fixed={t0:5,t1:6,t2:7,t3:8,t4:9,t5:10,t6:11,t7:12,shade:1,volume:2,reflection:3,leaves:0,fleet:4};
    this.lit.set(fixed);this.depth.set(fixed);
    this.quality=1;this.sun=unit([-.94,.12,.62]);this.torch=true;this.night=1;
    const [,sx,sy]=basis(Math.atan2(this.sun[1],this.sun[0]),Math.asin(this.sun[2]));
    this.sunBasis={sx,sy,sun:this.sun,shadeSize:3000,shadeCentre:[0,0,0]};
    this.shadowDirty=true;this.movers={};
    this.setupDepth();
    g.enable(g.DEPTH_TEST);g.depthFunc(g.LEQUAL);
    g.disable(g.BLEND);g.disable(g.CULL_FACE);
  }
  setupDepth(){
    const gl=this.gl,tex=gl.createTexture(),type=gl.TEXTURE_2D;
    this.shadows=tex;this.size=gl.getParameter(gl.MAX_TEXTURE_SIZE)>=3072?3072:2048;
    gpuBind(gl,1,tex);
    gl.texImage2D(type,0,gl.DEPTH_COMPONENT24,this.size,this.size,0,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,null);
    settings(gl,type,gl.CLAMP_TO_EDGE);
    gl.texParameteri(type,gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE);
    gl.texParameteri(type,gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL);
    this.shadowMap=gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER,this.shadowMap);
    gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,type,tex,0);
    gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE);
    if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error("无法建立阴影缓存");
    this.floor=gl.createFramebuffer();this.color=gl.createTexture();
    this.depthBuffer=gl.createRenderbuffer();
    this.blank=gl.createTexture();gpuBind(gl,3,this.blank);
    gl.texImage2D(type,0,gl.RGBA8,1,1,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
    settings(gl,type,gl.CLAMP_TO_EDGE);
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);
  }
  fit(){
    const gl=this.gl,{canvas:c}=this;
    const limit=this.quality===0?1040:this.quality===1?1760:3000;
    const density=Math.min(devicePixelRatio*(this.quality===2?1.23:1),limit/innerWidth,limit*.78/innerHeight);
    const w=Math.ceil(innerWidth*density),h=Math.ceil(innerHeight*density);
    if(c.width===w&&c.height===h&&this.halfW)return;
    c.width=w;c.height=h;
    this.halfW=Math.ceil(w*.5);this.halfH=Math.ceil(h*.5);
    gl.bindFramebuffer(gl.FRAMEBUFFER,this.floor);
    gpuBind(gl,3,this.color);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,this.halfW,this.halfH,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
    settings(gl,gl.TEXTURE_2D,gl.CLAMP_TO_EDGE);
    gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,this.color,0);
    gl.bindRenderbuffer(gl.RENDERBUFFER,this.depthBuffer);
    gl.renderbufferStorage(gl.RENDERBUFFER,gl.DEPTH_COMPONENT24,this.halfW,this.halfH);
    gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,this.depthBuffer);
    if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error("反射缓冲区初始化失败");
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);
  }
  async load(progress){
    const gl=this.gl;
    this.library=await art(gl,a=>progress(.04+a*.76,"装入建筑、道路和标识"));
    progress(.82,"铺设地面、绿化和楼层");
    this.campus=await Section.from(0,gl);
    this.layers=[this.campus];
    progress(.92,"校对路口和营救室");
    this.fit();
    for(let i=0;i<8;i++)gpuBind(gl,5+i,this.library.atlases[i]||this.library.atlases[0],gl.TEXTURE_2D_ARRAY);
    gpuBind(gl,2,this.library.volume,gl.TEXTURE_3D);
    gpuBind(gl,0,this.campus.garden.atlas);gpuBind(gl,4,this.campus.garden.fleet);
  }
  async overlay(n){
    const tick=performance.now();this.ticket=tick;
    const scene=n?await Section.from(n,this.gl,this.campus):null;
    if(this.ticket!==tick){scene?.dispose();return false;}
    this.extra?.dispose();this.extra=scene;
    if(!scene?.canMesh&&this.outline){this.outline.dispose();this.outline=null;}
    this.layers=scene?[scene]:[this.campus];
    this.shadowDirty=true;
    this.lamps=routeByIndex.get(n)?.lights??[];
    return true;
  }
  frame(eye,yaw,pitch,flash=0,siren=ZERO,round=null,cut=null,objective=null){
    const gl=this.gl,shadow=this.sunBasis;
    const w=this.canvas.width,h=this.canvas.height;
    const [forward,right,up]=basis(yaw,pitch);
    const high=clamp((eye[2]-1800)/14000,0,1);
    const span=cut?.span??Math.max(.596,1.01*h/w);
    const upperView=eye[2]>901&&eye[2]<1100&&eye[0]>16930&&eye[0]<18260&&eye[1]>40270&&eye[1]<41140;
    const horizon=upperView?18800:high?Math.max(5000,eye[2]*2.5+5800):0;
    const maxDistance=horizon||(this.night>.86?5400:9000);
    const camera={eye,forward,right,up,aspect:w/h,span,maxDistance,night:this.night,
                 torch:cut?0:+this.torch,viewport:[w,h],alarm:flash,siren,display:horizon};
    if(this.shadowDirty||!this.shadowFrom||len(minus(eye,this.shadowFrom))>146){
      this.shadowDirty=false;
      this.shadowFrom=eye.slice();
      shadow.shadeCentre=[eye[0],eye[1],Math.min(740,eye[2])];
      gl.bindFramebuffer(gl.FRAMEBUFFER,this.shadowMap);
      gl.viewport(0,0,this.size,this.size);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      this.depth.set({...shadow,isShadow:1});
      gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1.1,1.8);
      for(const batch of this.layers)batch.draw(this.depth,{...camera,eye:shadow.shadeCentre,maxDistance:4400},true,this.movers);
      gl.disable(gl.POLYGON_OFFSET_FILL);
    }
    gpuBind(gl,1,this.shadows);
    const close=(this.lamps||[]).filter(v=>Math.hypot(v[0]-eye[0],v[1]-eye[1],v[2]-eye[2])<2600).slice(0,12);
    const pool=eye[0]>41100&&eye[0]<45600&&eye[1]>11400&&eye[1]<14100;
    const wet=eye[0]<44100?"xd_pool_main":"xd_pool_practice";
    const reflectAt=pool?(wet==="xd_pool_main"?-18:-9)+(this.movers[wet]?.[2]||0):3;
    const params={...shadow,isShadow:0,lampCount:close.length,reflectAt,waterTime:performance.now()/1000};
    if(close.length){
      params.lights=close.flatMap(p=>[...p.slice(0,3),p[6]]);
      params.hues=close.flatMap(p=>p.slice(3,6).map(c=>c/150));
    }
    const reflect=this.quality>0&&eye[2]>16&&eye[2]<710&&pitch<.58;
    const draw=(view,pass)=>{
      gl.bindFramebuffer(gl.FRAMEBUFFER,pass?this.floor:null);
      gl.viewport(0,0,pass?this.halfW:w,pass?this.halfH:h);
      gpuBind(gl,3,pass||!reflect?this.blank:this.color);
      gl.clear(gl.DEPTH_BUFFER_BIT);
      gl.bindVertexArray(null);
      this.sky.set({...shadow,...view});
      gl.drawArrays(gl.TRIANGLES,0,3);
      this.lit.set({...params,...view,reflecting:+pass,mirrorOn:+reflect});
      for(const batch of this.layers)batch.draw(this.lit,view,false,this.movers);
      if(!pass && eye[0]>36600&&eye[0]<49700&&eye[1]>7300&&eye[1]<18900){
        gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);
        for(const batch of this.layers)batch.draw(this.lit,view,false,this.movers,true);
        gl.depthMask(true);gl.disable(gl.BLEND);
      }
    };
    if(reflect){
      const flip=([x,y,z])=>[x,y,-z];
      draw({...camera,eye:plus(flip(eye),[0,0,2*reflectAt]),forward:flip(forward),up:scaled(flip(up),-1),maxDistance:Math.min(4150,maxDistance)},true);
    }
    draw(camera,false);
    if(cut?.bursts.length){
      this.debris??=new ClockSmoke(gl);
      this.debris.draw(camera,cut.bursts);
    }
    const item=objective&&this.extra?.objectives[objective];
    if(item||(round?.live&&!round.complete&&this.extra?.canMesh)){
      this.outline??=new ScavengeOutline(gl);
      this.outline.draw(camera,this.extra,round,item);
    }
  }
}
