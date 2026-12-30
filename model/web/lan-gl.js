/* 兰亭剖面和漂流。场景取 Java 区块，逐件位姿取展示实体命令。 */
function lantingGL(el,A,ready,fail){
'use strict';
const g=el.getContext('webgl2',{alpha:true,antialias:true,preserveDrawingBuffer:true,premultipliedAlpha:false});
if(!g)throw new Error('未启用 WebGL 2');
const vertex=`#version 300 es
precision highp float;
layout(location=0) in vec3 midpoint;
layout(location=1) in vec3 extent;
layout(location=2) in vec4 tone;
layout(location=3) in vec3 offset1;
layout(location=4) in vec4 rot1;
layout(location=5) in vec3 offset2;
layout(location=6) in vec4 rot2;
uniform mat3 camera,lamp;
uniform vec2 zoom;
uniform vec3 focus,track;
uniform float timeMix,ceiling;
uniform bool cup,depthOnly,hideDeck;
out vec3 pos,lightXYZ;
out vec2 faceUV;
flat out vec3 tint,norm;
flat out int kind;
vec3 rot(vec4 q,vec3 p){return p+2.*cross(q.xyz,cross(q.xyz,p)+q.w*p);}
vec4 slerp(vec4 a,vec4 b,float t){
 float d=dot(a,b);if(d<0.){d=-d;b=-b;}
 if(d>.9995)return normalize(mix(a,b,t));
 float u=acos(min(d,1.));return normalize(a*sin((1.-t)*u)+b*sin(t*u));
}
void main(){
 int f=gl_VertexID/6,k=gl_VertexID%6,axis=f/2;
 vec2 corners[6]=vec2[6](vec2(-1,-1),vec2(1,-1),vec2(1,1),vec2(-1,-1),vec2(1,1),vec2(-1,1));
 vec2 a=corners[k];
 float flag=(f%2==0)?1.:-1.;
 vec3 n=axis==0?vec3(flag,0,0):(axis==1?vec3(0,flag,0):vec3(0,0,flag));
 vec3 u=axis==0?vec3(0,0,-flag):vec3(flag,0,0);
 vec3 mask=n+u*a.x+cross(n,u)*a.y;
 faceUV=a;kind=int(tone.w+.5);tint=tone.rgb/255.;
 bool hidden=false;
 if(cup){
    vec4 q=slerp(normalize(rot1),normalize(rot2),timeMix);
    pos=mix(offset1,offset2,timeMix)+rot(q,extent*(.5+.5*mask));
    norm=rot(q,n);
 }else{
    vec3 h=extent/8192.,c=midpoint/1024.;
    if(kind==1||kind==2){c.y=floor(c.y)+4./9.;h.y=4./9.;}
    pos=c+h*mask;norm=n;
    if((ceiling<.5&&kind!=3&&floor(c.y)>=0.)||c.y>ceiling||(kind==3&&hideDeck))hidden=true;
 }
 lightXYZ=lamp*(pos-vec3(1.,1.,-2.));
 lightXYZ*=vec3(.029,.029,-.014);
 vec3 p=camera*(pos-focus);
 gl_Position=hidden?vec4(4,4,4,1):depthOnly?vec4(lightXYZ,1.):vec4(p.xy*zoom,-p.z/112.,1.);
}`, fragment=`#version 300 es
precision highp float;
in vec3 pos,lightXYZ;
in vec2 faceUV;
flat in vec3 tint,norm;
flat in int kind;
uniform vec3 sun,track;
uniform vec2 wake[10];
uniform float now,fade,pixelScale;
uniform bool model;
uniform sampler2D shadow,front,backside;
out vec4 color;
float visibility(float d){
 vec3 uv=lightXYZ*.5+.5;
 if(any(lessThan(uv,vec3(.001)))||any(greaterThan(uv,vec3(.999))))return 1.;
 float z=uv.z-.00028-.00032*(1.-d),sum=0.;
 for(int x=-1;x<=1;x++) for(int y=-1;y<=1;y++)sum+=float(texture(shadow,uv.xy+vec2(x,y)/2048.).r>z);
 return sum/9.;
}
float rnd(vec2 c){
 vec3 a=fract(vec3(c.xyx)*vec3(.1031,.1030,.0973));a+=dot(a,a.yzx+33.33);
 return fract((a.x+a.y)*a.z);
}
float ripple(vec2 s,float v){
 return sin(s.x*12.+s.y*5.+sin(s.y*4.+v)+v*1.2)+.72*sin(s.y*21.+s.x*8.+1.9*v)+.31*cos(s.y*22.-s.x*31.+v);
}
void main(){
 vec3 n=normalize(norm);float lam=max(0.,dot(n,sun)),shade=lam>.001?visibility(lam):0.;
 vec3 paint=tint;
 bool water=kind<3;
 bool special=kind==4&&abs(n.z)>.9;
 if(special){
    vec2 st=vec2(.5+sign(n.z)*pos.x/3.,(5.-pos.y)/4.);
    paint=n.z>0.?texture(front,st).rgb:texture(backside,st).rgb;
 }
 float ambient=max(0.,dot(n,normalize(vec3(-.64,.26,-.67))));
 vec3 radiance=vec3(.59,.67,.72)*(.76+.23*n.y+.27*ambient)+vec3(1.06,1.01,.86)*lam*(.10+.61*shade);
 vec3 base=pow(max(vec3(.013),paint),vec3(1.68))*radiance;
 vec2 face=abs(n.y)>.9?pos.xz:vec2(abs(n.x)>.85?pos.z:pos.x,pos.y);
 float grain=rnd(floor(face*17.));
 vec2 edges=(1.-abs(faceUV))/max(vec2(.00001),fwidth(faceUV));
 float rims=1.-smoothstep(.1,1.25,min(edges.x,edges.y));
 if(water){
    vec2 p=pos.xz;float t=now;
    p+=.106*vec2(sin(p.y*3.3+t*.65)+sin(p.x*2.+p.y*.8),cos(p.x*3.+p.y+t*.6)*.46);
    float ripple1=ripple(p,t),ripple2=ripple(p+vec2(.14,.21),t);
    float wave=sin(ripple1*1.53+.5*t)*cos(ripple2*1.16-t);
    float glint=smoothstep(.805,1.,wave)*smoothstep(0.,1.,pixelScale*.017);
    vec3 col=mix(vec3(.012,.116,.131),vec3(.068,.297,.279),.5+.15*ripple1+.055*ripple2);
    col*=.65+.36*shade+.12*n.y;
    p=pos.xz;
    if(kind==1&&n.y>.5){
       float a=distance(track.xz,p);
       float tail=0.;
       for(int j=0;j<9;j++){
          vec2 axis=wake[j+1]-wake[j];vec2 rel=p-wake[j];
          float t=clamp(dot(rel,axis)/max(.00001,dot(axis,axis)),0.,1.);
          float u=(float(j)+t)/9.;
          float offset=length(rel-t*axis);
          float band=offset-.112-.315*u-.01*sin(5.*u+now*1.4);
          float crest=(1.-smoothstep(.0,.034,abs(band)))*(.85+.15*sin(u*18.-now*9.));
          float foam=.32*(1.-smoothstep(.0,.095,abs(offset-.19-.18*u)));
          float plume=.22*(.6+.4*wave)*exp(-18.*offset*offset);
          float front=dot(rel,axis)/max(.00001,length(axis));
          float along=smoothstep(-.092,.02,front)*(1.-smoothstep(length(axis),length(axis)+.08,front));
          float damp=smoothstep(.0,.15,u)*(1.-smoothstep(.36,1.,u));
          tail=max(tail,(crest+plume+foam)*along*damp);
       }
       col=col*(1.-.65*exp(-15.*a*a)*fade)+tail*fade*vec3(.17,.24,.17);
    }
    base=col+vec3(.12,.16,.087)*glint*(.3+.7*shade);
 }else if(kind>=20){
    base*=1.+.07*lam;base+=vec3(.02,.014,.009)*pow(max(.0,n.y),3.);
    base*=1.-.15*rims;
    if(kind==22)base+=vec3(.20,.14,.02)*max(n.y+.15,0.);
 }else{
    float variation=kind==6||kind==3?(rnd(floor(face*vec2(8.,38.)))-.5)*.13:0.;
    float pattern=kind==10||kind==9?.078:.052;
    if(!special)base*=vec3(.845,.827,.78);
    base*=1.+(grain-.5)*pattern+variation;
    if(!special)base*=1.-.2*rims;
    if(kind==7)base=mix(base,vec3(1.,.76,.31),.29);
    base*=mix(.79,1.,smoothstep(-1.32,.08,pos.y));
 }
 color=vec4(pow(max(base,vec3(.0)),vec3(.584)),1.);
}`;
function link(src){
 const p=g.createProgram();
 for(const [k,t]of [[g.VERTEX_SHADER,vertex],[g.FRAGMENT_SHADER,src]]){
   const s=g.createShader(k);g.shaderSource(s,t);g.compileShader(s);
   if(!g.getShaderParameter(s,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(s));
   g.attachShader(p,s);g.deleteShader(s)
 }
 g.linkProgram(p);if(!g.getProgramParameter(p,g.LINK_STATUS))throw Error(g.getProgramInfoLog(p));
 return p
}
const main=link(fragment),deep=link('#version 300 es\nprecision highp float;void main(){}');
function bytes(data){let s=atob(data),ret=new Uint8Array(s.length);for(let i=0;i<s.length;i++)ret[i]=s.charCodeAt(i);return ret}
const site=g.createVertexArray(),ch=g.createVertexArray(),n=A.data.parts.length,rows=A.data.rows;
const bind=(src)=>{let b=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,b);g.bufferData(g.ARRAY_BUFFER,src,g.STATIC_DRAW);return b};
function attr(id,size,type,stride,offset){g.enableVertexAttribArray(id);g.vertexAttribPointer(id,size,type,false,stride,offset);g.vertexAttribDivisor(id,1)}
g.bindVertexArray(site);bind(bytes(A.blocks));attr(0,3,g.SHORT,16,0);attr(1,3,g.UNSIGNED_SHORT,16,6);attr(2,4,g.UNSIGNED_BYTE,16,12);
g.bindVertexArray(ch);
let form=[];
for(let [m,p,s]of A.data.parts){
 let rgb=A.data.palette[m][1].slice(1).match(/../g).map(x=>parseInt(x,16));form.push(...s,...rgb,20+m)
}
bind(new Float32Array(form));attr(1,3,g.FLOAT,28,0);attr(2,4,g.FLOAT,28,12);
const positions=bind(bytes(A.poses)),stride=n*28;
function current(i){
 g.bindVertexArray(ch);g.bindBuffer(g.ARRAY_BUFFER,positions);
 for(let k=0;k<2;k++){let index=(i+k)*stride;attr(3+k*2,3,g.FLOAT,28,index);attr(4+k*2,4,g.FLOAT,28,index+12)}
}
const texture=(u,mode)=>{
 let t=g.createTexture();g.activeTexture(g.TEXTURE0+u);g.bindTexture(g.TEXTURE_2D,t);
 for(let i of [g.TEXTURE_MIN_FILTER,g.TEXTURE_MAG_FILTER])g.texParameteri(g.TEXTURE_2D,i,mode);
 for(let i of [g.TEXTURE_WRAP_T,g.TEXTURE_WRAP_S])g.texParameteri(g.TEXTURE_2D,i,g.CLAMP_TO_EDGE);
 return t
};
for(let [q,k] of [[1,'south'],[2,'north']]){
 let t=texture(q,g.NEAREST);
 g.texImage2D(g.TEXTURE_2D,0,g.RGBA,1,1,0,g.RGBA,g.UNSIGNED_BYTE,new Uint8Array([129,125,115,255]));
 let pic=new Image();
 pic.onload=()=>{g.activeTexture(g.TEXTURE0+q);g.bindTexture(g.TEXTURE_2D,t);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,pic);g.activeTexture(g.TEXTURE0);ready()};
 pic.src=A[k]
}
const shadow=texture(0,g.NEAREST),buf=g.createFramebuffer();
g.texImage2D(g.TEXTURE_2D,0,g.DEPTH_COMPONENT24,2048,2048,0,g.DEPTH_COMPONENT,g.UNSIGNED_INT,null);
g.bindFramebuffer(g.FRAMEBUFFER,buf);g.framebufferTexture2D(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,g.TEXTURE_2D,shadow,0);
g.drawBuffers([g.NONE]);g.readBuffer(g.NONE);
if(g.checkFramebufferStatus(g.FRAMEBUFFER)!==g.FRAMEBUFFER_COMPLETE)throw Error('无法采样日影');
g.enable(g.DEPTH_TEST);g.enable(g.CULL_FACE);
el.addEventListener('webglcontextlost',e=>{e.preventDefault();fail()});
const c=Math.cos,s=Math.sin,axes=(u,v)=>new Float32Array([c(u),-s(u)*s(v),s(u)*c(v),0,c(v),s(v),-s(u),-c(u)*s(v),c(u)*c(v)]);
const lamp=axes(-.91,.96),cache=new Map();
function loc(p){if(!cache.has(p))cache.set(p,new Map());const m=cache.get(p);return x=>{if(!m.has(x))m.set(x,g.getUniformLocation(p,x));return m.get(x)}}
let last='';
return function render(S){
 const w=el.clientWidth,h=el.clientHeight;if(w<1||h<1)return;
 const density=Math.min(devicePixelRatio||1,S.fast?1.1:1.9,2180/w,1650/h),W=Math.round(w*density),H=Math.round(h*density);
 if(el.width!==W||el.height!==H){el.width=W;el.height=H}
 const {angle,pitch,center,span,ceiling,i,t,track,clock,wake,mode}=S;
 current(i);
 let cam=axes(angle,pitch);
 function draw(p){
  g.useProgram(p);const L=loc(p);
  g.uniform1i(L('depthOnly'),p===deep);g.uniformMatrix3fv(L('lamp'),false,lamp);
  g.uniform1i(L('hideDeck'),!!S.noDeck);g.uniform1f(L('ceiling'),ceiling);
  if(p===main){
    g.uniform3fv(L('focus'),center);g.uniform3fv(L('track'),track);g.uniform1f(L('now'),clock*.05);
    g.uniform2fv(L('wake[0]'),wake);g.uniform1f(L('fade'),mode==='pavilion'?0:1);
    g.uniform1f(L('timeMix'),t);g.uniform1f(L('pixelScale'),h/span);
    g.uniform2f(L('zoom'),2*h/(w*span),2/span);g.uniformMatrix3fv(L('camera'),false,cam);
    g.uniform3f(L('sun'),lamp[2],lamp[5],lamp[8]);g.uniform1i(L('shadow'),0);g.uniform1i(L('front'),1);g.uniform1i(L('backside'),2)
  }
  if(mode!=='cup'){g.uniform1i(L('cup'),false);g.bindVertexArray(site);g.drawArraysInstanced(g.TRIANGLES,0,36,A.mesh.boxes)}
  if(p===main){g.uniform1i(L('cup'),true);g.bindVertexArray(ch);g.drawArraysInstanced(g.TRIANGLES,0,36,n)}
 }
 const signature=[ceiling,S.noDeck,mode==='cup'].join('/');
 if(signature!==last){
   g.bindFramebuffer(g.FRAMEBUFFER,buf);g.viewport(0,0,2048,2048);g.clear(g.DEPTH_BUFFER_BIT);draw(deep);last=signature
 }
 g.bindFramebuffer(g.FRAMEBUFFER,null);g.viewport(0,0,W,H);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
 draw(main);
 if(!S.fast&&g.getError()!==g.NO_ERROR)throw Error('兰亭绘制失败')
}
}
