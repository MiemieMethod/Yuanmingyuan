/* 直接解码 Java 原版的旋转、半长与方块近似外轮廓。正投影和独立光源可重复观察。 */
function haiGL(canvas,data,onloss){
 const g=canvas.getContext('webgl2',{antialias:true,alpha:true,premultipliedAlpha:false,preserveDrawingBuffer:true});
 if(!g)throw Error('未启用 WebGL 2');
 const vert=`#version 300 es
 precision highp float;
 precision highp int;
 layout(location=0)in vec3 center;
 layout(location=1)in vec3 size;
 layout(location=2)in vec4 quat;
 layout(location=3)in vec4 tone;
 layout(location=4)in float phase;
 uniform int waterSeat;
 uniform vec2 waterWindow;
 uniform float flow;
 uniform mat3 camera,lamp;
 uniform vec2 zoom;
 uniform float scale,biasY,ceiling,split;
 uniform vec3 focus;
 uniform float rise,cutX,cutZ;
 uniform bool chairs,rig;
 uniform int part;
 uniform bool depthOnly;
 out vec3 pos,lightXYZ;
 out vec2 edges;
 flat out vec3 tint,norm;
 flat out int level;
 vec3 rotateQ(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}
 void main(){
  level=int(tone.w+.5);
  int face=gl_VertexID/6,axis=face/2,k=gl_VertexID%6;
  vec2 corn[6]=vec2[6](vec2(-1,-1),vec2(1,-1),vec2(1,1),vec2(-1,-1),vec2(1,1),vec2(-1,1));
  vec2 p=corn[k];
  float sign1=(face%2==0)?1.:-1.;
  vec3 n=(axis==0?vec3(sign1,0,0):axis==1?vec3(0,sign1,0):vec3(0,0,sign1));
  vec3 a=axis==0?vec3(0,0,-sign1):vec3(sign1,0,0),b=cross(n,a);
  vec4 q=normalize(quat);
  vec3 c=center;
  vec3 h=size;
  int seat=level/16;
  bool model=level<192;
  bool water=level==201;
  bool jet=level>=210;
  bool arc=model&&level%16==10;
  bool headPiece=model&&level%16>=5&&level%16<=8;
  bool hidden=(!chairs&&arc)||(!rig&&!model&&!jet)||(part==1&&!headPiece)||(part==2&&headPiece);
  if(part==3&&model&&level%16==9)hidden=true;
  if(model&&level%16<9&&split>0.){
   int l=level%16;
   c.y+=split*(l==0?-.55:l<=4?0.:.58);
  }
  if(jet){
    int stream=level-210;
    if(depthOnly||waterSeat==-1||(waterSeat!=12&&waterSeat!=stream)||phase<waterWindow.x||phase>waterWindow.y)hidden=true;
    float mu=fract(phase*6.0-flow*2.4+float(stream)*.35);
    float factor=.78+.37*max(.0,cos(6.2831853*mu));
    h.xz*=factor;
  }
  if(!model&&!jet&&c.y>ceiling)hidden=true;
  vec3 off=rotateQ(q,(n+a*p.x+b*p.y)*h);
  pos=c+off;norm=rotateQ(q,n);
  tint=tone.rgb/255.;
  lightXYZ=lamp*(pos-vec3(0,biasY,0));
  lightXYZ*=vec3(scale,scale,-scale*.64);
  edges=p;
  vec3 v=camera*(pos-focus);
  gl_Position=hidden?vec4(4.,4.,4.,1.):depthOnly?vec4(lightXYZ,1.):vec4(v.xy*zoom,-v.z/72.,1.);
 }`;
 const frag=`#version 300 es
 precision highp float;
 precision highp int;
 in vec3 pos,lightXYZ;
 in vec2 edges;
 flat in vec3 norm,tint;
 flat in int level;
 uniform sampler2D shadow;
 uniform vec3 sun;
 uniform int lit,choose;
 uniform bool dark;
 uniform float detail;
 out vec4 pixel;
 float shadowMap(float lam){
   vec3 uv=lightXYZ*.5+.5;
   if(any(lessThan(uv,vec3(.002)))||any(greaterThan(uv,vec3(.998))))return 1.;
   float z=uv.z-.00034-.00036*(1.-lam);
   float cov=0.;
   for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++){
    float test=texture(shadow,uv.xy+vec2(a,b)/2048.).r;
    cov+=float(test>z);
   }
   return cov/9.;
 }
 void main(){
   vec3 N=normalize(norm);
   float lam=max(0.,dot(N,sun));
   float shade=lam>.01?shadowMap(lam):0.;
   float ao=clamp(1.+.013*pos.y,.87,1.);
   vec3 base=pow(max(vec3(.02),tint),vec3(1.7));
   float secondary=max(0.,dot(N,normalize(vec3(-.39,.26,-.49))));
   vec3 ambient=vec3(.62,.64,.68)*(.74+.21*N.y+.23*secondary)*ao;
   vec3 direct=vec3(1.06,1.01,.87)*(.12+.60*shade)*lam;
   vec3 color=base*(ambient+direct);
   if(dark)color=base*(.20+vec3(.37,.49,.64)*(.35+.15*N.y)+vec3(.96,.79,.49)*lam*(.09+.41*shade));
   float seed=fract(sin(dot(floor(pos*43.),vec3(7.932,39.982,44.13)))*9319.);
   vec2 edge=(1.-abs(edges))/max(fwidth(edges),vec2(.00005));
   float line=smoothstep(.0,.82,min(edge.x,edge.y));
   color*=mix(1.,.81+.19*line,detail)*(.985+.03*seed);
   if(level<192&&level%16>=5&&level%16<=8){
     float brass=.4+.46*shade;
     color+=vec3(.16,.119,.078)*brass*pow(lam,7.)+.017*max(0.,N.y);
   }
   if(level==201)color=mix(color,vec3(.16,.39,.44),.27);
   if(level>=210)color=vec3(.32,.765,.965)*(.78+.17*lam)+base*.38;
   bool hit=lit>=0&&level<192&&level%16==lit;
   if(hit)color=mix(color,vec3(.88,.418,.096)*(.72+lam*.39),.65);
   if(lit>=0&&!hit)color*=.77;
   if(choose>=0&&level<192&&level/16==choose&&level%16<9)color+=vec3(.24,.12,.025)*(.7+.5*lam);
   if(choose>=0&&level<192&&level/16!=choose)color*=.69;
   pixel=vec4(pow(max(color,vec3(0.)),vec3(.535)),1.);
 }`;
 function program(f){
   const p=g.createProgram();
   for(const [mode,txt]of [[g.VERTEX_SHADER,vert],[g.FRAGMENT_SHADER,f]]){
    let sh=g.createShader(mode);g.shaderSource(sh,txt);g.compileShader(sh);
    if(!g.getShaderParameter(sh,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(sh));
    g.attachShader(p,sh);g.deleteShader(sh);
   }
   g.linkProgram(p);if(!g.getProgramParameter(p,g.LINK_STATUS))throw Error(g.getProgramInfoLog(p));
   return p;
 }
 const main=program(frag),depth=program('#version 300 es\nprecision highp float;void main(){}');
 const maps=new Map();
 function bind(key){
   if(maps.has(key))return maps.get(key);
   const row=data[key],chars=atob(row.data),buf=Uint8Array.from(chars,c=>c.charCodeAt(0));
   if(buf.length!==row.n*48)throw Error('实例长度异常');
   const v=g.createVertexArray(),b=g.createBuffer();
   g.bindVertexArray(v);g.bindBuffer(g.ARRAY_BUFFER,b);g.bufferData(g.ARRAY_BUFFER,buf,g.STATIC_DRAW);
   for(const [i,n,t,k]of [[0,3,g.FLOAT,0],[1,3,g.FLOAT,12],[2,4,g.FLOAT,24],[3,4,g.UNSIGNED_BYTE,40],[4,1,g.FLOAT,44]]){
    g.enableVertexAttribArray(i);g.vertexAttribPointer(i,n,t,false,48,k);g.vertexAttribDivisor(i,1);
   }
   maps.set(key,v);return v;
 }
 const sh=g.createTexture(),fbo=g.createFramebuffer();
 g.bindTexture(g.TEXTURE_2D,sh);
 for(let k of [g.TEXTURE_MIN_FILTER,g.TEXTURE_MAG_FILTER])g.texParameteri(g.TEXTURE_2D,k,g.NEAREST);
 for(let k of [g.TEXTURE_WRAP_S,g.TEXTURE_WRAP_T])g.texParameteri(g.TEXTURE_2D,k,g.CLAMP_TO_EDGE);
 g.texImage2D(g.TEXTURE_2D,0,g.DEPTH_COMPONENT24,2048,2048,0,g.DEPTH_COMPONENT,g.UNSIGNED_INT,null);
 g.bindFramebuffer(g.FRAMEBUFFER,fbo);
 g.framebufferTexture2D(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,g.TEXTURE_2D,sh,0);g.drawBuffers([g.NONE]);g.readBuffer(g.NONE);
 if(g.checkFramebufferStatus(g.FRAMEBUFFER)!==g.FRAMEBUFFER_COMPLETE)throw Error('阴影贴图不可用');
 g.enable(g.CULL_FACE);g.enable(g.DEPTH_TEST);
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();onloss()});
 const c=Math.cos,s=Math.sin;
 const axes=(a,b)=>new Float32Array([c(a),-s(a)*s(b),s(a)*c(b),0,c(b),s(b),-s(a),-c(a)*s(b),c(a)*c(b)]);
 let cached='';
 return function paint(state,fast=false){
  const {key,angle,pitch,focus,span,split,part,lit,light,maxY,dark,detail}=state;
  let base=data[key];
  g.bindVertexArray(bind(key));
  let w=canvas.clientWidth,h=canvas.clientHeight;if(!(w>0&&h>0))return;
  let pix=Math.min(devicePixelRatio||1,fast?1:1.68,1850/w,1540/h);
  let W=Math.round(w*pix),H=Math.round(h*pix);
  if(W!==canvas.width||H!==canvas.height){canvas.width=W;canvas.height=H}
  const cam=axes(angle,pitch),lamp=axes(light,.789);
  function render(p){
    let loc=k=>g.getUniformLocation(p,k);
    g.useProgram(p);
    g.uniform1i(loc('depthOnly'),p===depth);
    g.uniform1i(loc('part'),part);
    g.uniform1i(loc('waterSeat'),state.waterSeat);
    g.uniform2fv(loc('waterWindow'),state.waterWindow);
    g.uniform1f(loc('flow'),state.flow);
    g.uniform1i(loc('choose'),state.choose);
    g.uniform1f(loc('split'),split);
    g.uniform1f(loc('rise'),state.rise);
    g.uniform1f(loc('cutX'),state.cutX);
    g.uniform1f(loc('cutZ'),state.cutZ);
    g.uniform1i(loc('chairs'),state.chairs?1:0);g.uniform1i(loc('rig'),state.rig?1:0);
    g.uniform1f(loc('ceiling'),maxY);
    g.uniform1f(loc('biasY'),state.centerY);
    g.uniform1f(loc('scale'),1/state.lightRadius);
    g.uniformMatrix3fv(loc('lamp'),false,lamp);
    if(p===main){
     g.uniformMatrix3fv(loc('camera'),false,cam);
     g.uniform3fv(loc('focus'),focus);
     g.uniform2f(loc('zoom'),2*h/(w*span),2/span);
     g.uniform3f(loc('sun'),lamp[2],lamp[5],lamp[8]);
     g.uniform1i(loc('lit'),lit);g.uniform1i(loc('shadow'),0);
     g.uniform1i(loc('dark'),dark?1:0);g.uniform1f(loc('detail'),detail);
    }
    g.drawArraysInstanced(g.TRIANGLES,0,36,base.n);
  }
  const signature=[key,state.rig,maxY,split,part,light,state.rise,state.cutX,state.cutZ,state.chairs,state.centerY,state.lightRadius].join('/');
  if(cached!==signature){
    g.bindFramebuffer(g.FRAMEBUFFER,fbo);g.viewport(0,0,2048,2048);g.clear(g.DEPTH_BUFFER_BIT);render(depth);
    g.bindFramebuffer(g.FRAMEBUFFER,null);cached=signature;
  }
  g.viewport(0,0,W,H);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
  render(main);
  if(!fast&&g.getError()!==g.NO_ERROR)throw Error('立体绘制失败');
 }
}
