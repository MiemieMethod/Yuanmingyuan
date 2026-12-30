/* 直接解码 Java 原版的旋转、半长与方块近似外轮廓。正投影和独立光源可重复观察。 */
function featherGL(canvas,onloss){
 const g=canvas.getContext('webgl2',{antialias:true,alpha:true,premultipliedAlpha:false,preserveDrawingBuffer:true});
 if(!g)throw Error('未启用 WebGL 2');
 const vert=`#version 300 es
 precision highp float;
 precision highp int;
 layout(location=0)in vec3 center;
 layout(location=1)in vec3 size;
 layout(location=2)in vec4 quat;
 layout(location=3)in vec4 tone;
 uniform mat3 camera,lamp;
 uniform vec2 zoom;
 uniform float scale,biasY,ceiling,split;
 uniform vec3 focus;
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
  bool hidden=false;
  vec3 off=rotateQ(q,(n+a*p.x+b*p.y)*h);
  pos=c+off;norm=rotateQ(q,n);
  tint=tone.rgb/255.;
  lightXYZ=lamp*(pos-vec3(0,biasY,0));
  lightXYZ*=vec3(scale,scale,-scale*.64);
  edges=p;
  vec3 v=camera*(pos-focus);
  gl_Position=hidden?vec4(4.,4.,4.,1.):depthOnly?vec4(lightXYZ,1.):vec4(v.xy*zoom,-v.z/10.,1.);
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
   float z=uv.z-.00065-.00054*(1.-lam);
   float cov=0.;
   for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++){
    float test=texture(shadow,uv.xy+vec2(a,b)/1024.).r;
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
   if(level>=2&&level<=10){
     float sheen=.47+.52*shade;
     color+=vec3(.112,.074,.021)*sheen*pow(lam,7.)+.021*max(0.,N.y);
   }
   if(choose>=0 && level==choose)color=mix(color,vec3(.89,.38,.063),.28);
   if(choose>=0 && level!=choose)color=mix(color,vec3(dot(color,vec3(.24,.67,.09))),.7)*.86;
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
 const vao=g.createVertexArray(),buffer=g.createBuffer();
 g.bindVertexArray(vao);g.bindBuffer(g.ARRAY_BUFFER,buffer);
 for(const [i,n,t,k]of [[0,3,g.FLOAT,0],[1,3,g.FLOAT,12],[2,4,g.FLOAT,24],[3,4,g.FLOAT,40]]){
    g.enableVertexAttribArray(i);g.vertexAttribPointer(i,n,t,false,56,k);g.vertexAttribDivisor(i,1);
 }
 const sh=g.createTexture(),fbo=g.createFramebuffer();
 g.bindTexture(g.TEXTURE_2D,sh);
 for(let k of [g.TEXTURE_MIN_FILTER,g.TEXTURE_MAG_FILTER])g.texParameteri(g.TEXTURE_2D,k,g.NEAREST);
 for(let k of [g.TEXTURE_WRAP_S,g.TEXTURE_WRAP_T])g.texParameteri(g.TEXTURE_2D,k,g.CLAMP_TO_EDGE);
 g.texImage2D(g.TEXTURE_2D,0,g.DEPTH_COMPONENT24,1024,1024,0,g.DEPTH_COMPONENT,g.UNSIGNED_INT,null);
 g.bindFramebuffer(g.FRAMEBUFFER,fbo);
 g.framebufferTexture2D(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,g.TEXTURE_2D,sh,0);g.drawBuffers([g.NONE]);g.readBuffer(g.NONE);
 if(g.checkFramebufferStatus(g.FRAMEBUFFER)!==g.FRAMEBUFFER_COMPLETE)throw Error('阴影贴图不可用');
 g.enable(g.CULL_FACE);g.enable(g.DEPTH_TEST);
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();onloss()});
 const c=Math.cos,s=Math.sin;
 const axes=(a,b)=>new Float32Array([c(a),-s(a)*s(b),s(a)*c(b),0,c(b),s(b),-s(a),-c(a)*s(b),c(a)*c(b)]);
 let cached='';
 return function paint(state,fast=false){
  const {angle,pitch,focus,span,light,detail,buf}=state;
  g.bindVertexArray(vao);g.bindBuffer(g.ARRAY_BUFFER,buffer);
  g.bufferData(g.ARRAY_BUFFER,buf,g.DYNAMIC_DRAW);
  let w=canvas.clientWidth,h=canvas.clientHeight;if(!(w>0&&h>0))return;
  let pix=Math.min(devicePixelRatio||1,fast?1.1:2,1850/w,1540/h);
  let W=Math.round(w*pix),H=Math.round(h*pix);
  if(W!==canvas.width||H!==canvas.height){canvas.width=W;canvas.height=H}
  const cam=axes(angle,pitch),lamp=axes(light,.789);
  function render(p){
    let loc=k=>g.getUniformLocation(p,k);
    g.useProgram(p);
    g.uniform1i(loc('depthOnly'),p===depth);
    g.uniform1i(loc('choose'),state.lit);
    g.uniform1f(loc('biasY'),1.64);
    g.uniform1f(loc('scale'),1/4.1);
    g.uniformMatrix3fv(loc('lamp'),false,lamp);
    if(p===main){
     g.uniformMatrix3fv(loc('camera'),false,cam);
     g.uniform3fv(loc('focus'),focus);
     g.uniform2f(loc('zoom'),2*h/(w*span),2/span);
     g.uniform3f(loc('sun'),lamp[2],lamp[5],lamp[8]);
     g.uniform1i(loc('lit'),state.lit);g.uniform1i(loc('shadow'),0);
     g.uniform1i(loc('dark'),state.dark?1:0);g.uniform1f(loc('detail'),detail);
    }
    g.drawArraysInstanced(g.TRIANGLES,0,36,buf.length/14);
  }
  const signature=[state.angleFan,state.slice,light].join('/');
  if(cached!==signature){
    g.bindFramebuffer(g.FRAMEBUFFER,fbo);g.viewport(0,0,1024,1024);g.clear(g.DEPTH_BUFFER_BIT);render(depth);
    g.bindFramebuffer(g.FRAMEBUFFER,null);cached=signature;
  }
  g.viewport(0,0,W,H);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
  render(main);
  if(!fast&&g.getError()!==g.NO_ERROR)throw Error('立体绘制失败');
 }
}
