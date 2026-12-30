/* 硬件加速立体复核。每个实例的旋转和半长都由附带的区块与细件清单确定。 */
function mazeRoom(canvas,bytes,art,fail){
  const g=canvas.getContext('webgl2',{alpha:true,antialias:true,premultipliedAlpha:false,preserveDrawingBuffer:true});
  if(!g)throw Error('没有启用 WebGL 2');
  const vert=`#version 300 es
  precision highp float;
  precision highp int;
  layout(location=0) in vec3 shift;
  layout(location=1) in vec3 halfSize;
  layout(location=2) in vec4 attitude;
  layout(location=3) in vec4 tint;
  uniform vec3 eye,across,above,ahead;
  uniform vec2 ratio;
  uniform bool shadowPass;
  flat out vec3 norm,albedo;
  flat out int effect;
  out vec3 pos,shadepos;
  out vec2 uv;
  out float depth;
  vec3 rot(vec4 q,vec3 a){return a+2.*cross(q.xyz,cross(q.xyz,a)+q.w*a);}
  void main(){
    int face=gl_VertexID/6,axis=face/2,ci=gl_VertexID%6;
    float side=face%2==0?1.:-1.;
    vec2 corners[6]=vec2[6](vec2(-1,-1),vec2(1,-1),vec2(1,1),vec2(1,1),vec2(-1,1),vec2(-1,-1));
    vec2 t=corners[ci];
    vec3 u,v,w;
    if(axis==0){u=vec3(0,0,-side);v=vec3(0,1,0);w=vec3(side,0,0);}
    else if(axis==1){u=vec3(side,0,0);v=vec3(0,0,-1);w=vec3(0,side,0);}
    else{u=vec3(side,0,0);v=vec3(0,1,0);w=vec3(0,0,side);}
    vec4 q=normalize(attitude);
    norm=rot(q,w);
    pos=shift*(1./128.)+rot(q,(u*t.x+v*t.y+w)*halfSize*(1./4096.));
    albedo=tint.rgb/255.;effect=int(tint.a);
    uv=vec2(t.x,-t.y)*.5+.5;
    vec3 solar=normalize(vec3(.49,.89,.57));
    vec3 sx=normalize(cross(vec3(0,1,0),solar)),sy=cross(solar,sx);
    shadepos=vec3(dot(pos,sx)/150.,dot(pos,sy)/150.,-dot(pos,solar)/172.);
    if(shadowPass){gl_Position=vec4(shadepos,1);depth=1.;return;}
    vec3 vector=pos-eye;
    depth=dot(ahead,vector);
    gl_Position=vec4(vec2(dot(vector,across),dot(vector,above))*ratio,1.00033*depth-.081,depth);
  }`;
  const frag=`#version 300 es
  precision highp float;
  precision highp int;
  flat in vec3 norm,albedo;
  flat in int effect;
  in vec3 pos,shadepos;
  in vec2 uv;
  in float depth;
  uniform highp sampler2D shadows;
  uniform sampler2D board;
  uniform float dusk;
  out vec4 color;
  float grain(vec2 p){vec3 q=fract(p.xyx*vec3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
  void main(){
    vec3 sun=normalize(vec3(.49,.89,.57));
    float lam=max(dot(sun,norm),0.);
    float light=.0;
    vec3 sm=shadepos*.5+.5;
    vec3 sx=normalize(cross(vec3(0,1,0),sun)),sy=cross(sun,sx);
    if(lam>.001){
      // 在每个采样格心将受光面投影回光深度，防止地面自投影条纹。
      vec2 center=(floor(sm.xy*3072.)+.5)/3072.;
      for(int u=-1;u<=1;u++)for(int v=-1;v<=1;v++){
        vec2 tap=center+vec2(u,v)/3072.;
        vec2 delta=300.*(tap-sm.xy);
        float depthAt=sm.z+dot(norm,delta.x*sx+delta.y*sy)/(max(.06,lam)*344.);
        light+=step(depthAt-.000062,texture(shadows,tap).r)/9.;
      }
    }
    vec3 c=albedo;
    vec2 uv0=abs(norm.z)>.9?pos.xy:(abs(norm.y)>.9?pos.xz:pos.zy);
    float amt=1.-smoothstep(12.,48.,depth);
    if(effect==8)c=texture(board,uv).rgb;
    else{
      c*=1.+.07*(grain(floor(uv0*12.))-.5)*amt;
      if(effect<6&&effect!=4){
        vec2 f=fract(uv0);f=min(f,1.-f);
        float width=clamp(fwidth(uv0.x)+fwidth(uv0.y),.005,.12);
        float trim=1.-smoothstep(.0,.007+width,min(f.x,f.y));
        c*=1.-trim*amt*(effect==1?.117:.071);
      }
      if(effect==3)c=mix(c,c*vec3(.67,.74,.61),step(.73,grain(floor(uv0*9.))));
      if(effect==4)c=mix(vec3(.26,.56,.55),vec3(.6,.81,.88),.54+.22*sin(pos.z*7.4+sin(1.9*pos.x)));
    }
    vec3 fill=mix(vec3(.68,.704,.744),vec3(.325,.362,.498),dusk);
    c*=fill+vec3(.11,.12,.114)*norm.y+.039*norm.x+vec3(.45,.367,.235)*light*lam*(1.-dusk*.38);
    if(effect==5)c=vec3(1.,.842,.506);
    float lantern=1.-smoothstep(1.8,12.,distance(pos,vec3(.5,10.5,30.5)));
    c+=lantern*vec3(.43,.223,.075)*(.13+dusk);
    c=mix(c,mix(vec3(.846,.899,.896),vec3(.33,.44,.535),dusk),smoothstep(4.,210.,depth)*.63);
    color=vec4(c,1);
  }`;
  function shader(type,src){
    const s=g.createShader(type);g.shaderSource(s,src);g.compileShader(s);
    if(!g.getShaderParameter(s,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(s));
    return s;
  }
  const vs=shader(g.VERTEX_SHADER,vert);
  function prog(src){
    const a=g.createProgram();g.attachShader(a,vs);g.attachShader(a,shader(g.FRAGMENT_SHADER,src));g.linkProgram(a);
    if(!g.getProgramParameter(a,g.LINK_STATUS))throw Error(g.getProgramInfoLog(a));return a;
  }
  const main=prog(frag),shadowPass=prog('#version 300 es\nprecision highp float;void main(){}');
  const loc=(p,name)=>g.getUniformLocation(p,name);
  const data=Uint8Array.from(atob(bytes),c=>c.charCodeAt(0)),raw=new DataView(data.buffer);
  // 分区剔除视野后方的小块，平视时不绘制整片场地。
  const bins=new Map();
  for(let off=0;off<data.length;off+=24){
    const x=raw.getInt16(off,true)/128,z=raw.getInt16(off+4,true)/128;
    const a=Math.floor(x/19),b=Math.floor(z/19),k=a*100+b;
    if(!bins.has(k))bins.set(k,{x:19*a+9.5,z:19*b+9.5,items:[]});
    bins.get(k).items.push(off);
  }
  const sorted=new Uint8Array(data.length);
  let p=0;
  for(const b of bins.values()){
    b.start=p;b.n=b.items.length;
    for(let k of b.items){sorted.set(data.subarray(k,k+24),p);p+=24;}
    delete b.items;
  }
  const buf=g.createBuffer();g.bindBuffer(g.ARRAY_BUFFER,buf);g.bufferData(g.ARRAY_BUFFER,sorted,g.STATIC_DRAW);
  function vao(start){
    const a=g.createVertexArray();g.bindVertexArray(a);
    [[3,g.SHORT,0],[3,g.UNSIGNED_SHORT,6],[4,g.SHORT,12],[4,g.UNSIGNED_BYTE,20]].forEach(([n,t,off],k)=>{
      g.enableVertexAttribArray(k);g.vertexAttribPointer(k,n,t,false,24,start+off);g.vertexAttribDivisor(k,1);
    });return a;
  }
  const all=vao(0);for(const b of bins.values())b.vao=vao(b.start);
  function texture(i,filter){
    g.activeTexture(g.TEXTURE0+i);const t=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);
    g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,filter);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,filter);
    for(let k of [g.TEXTURE_WRAP_S,g.TEXTURE_WRAP_T])g.texParameteri(g.TEXTURE_2D,k,g.CLAMP_TO_EDGE);
    return t;
  }
  const depth=texture(0,g.NEAREST);
  g.texImage2D(g.TEXTURE_2D,0,g.DEPTH_COMPONENT24,3072,3072,0,g.DEPTH_COMPONENT,g.UNSIGNED_INT,null);
  const buf2=g.createFramebuffer();g.bindFramebuffer(g.FRAMEBUFFER,buf2);
  g.framebufferTexture2D(g.FRAMEBUFFER,g.DEPTH_ATTACHMENT,g.TEXTURE_2D,depth,0);g.drawBuffers([g.NONE]);g.readBuffer(g.NONE);
  if(g.checkFramebufferStatus(g.FRAMEBUFFER)!==g.FRAMEBUFFER_COMPLETE)throw Error('深度纹理不可用');
  g.enable(g.DEPTH_TEST);g.enable(g.CULL_FACE);g.clearDepth(1);g.clear(g.DEPTH_BUFFER_BIT);
  g.viewport(0,0,3072,3072);g.useProgram(shadowPass);g.uniform1i(loc(shadowPass,'shadowPass'),1);g.bindVertexArray(all);
  g.drawArraysInstanced(g.TRIANGLES,0,36,sorted.length/24);
  g.bindFramebuffer(g.FRAMEBUFFER,null);
  texture(1,g.LINEAR);
  g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,art);
  g.useProgram(main);g.uniform1i(loc(main,'board'),1);g.uniform1i(loc(main,'shadows'),0);g.uniform1i(loc(main,'shadowPass'),0);
  const s=Math.sin,c=Math.cos;
  let first=true;
  canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();fail('立体显示暂不可用，仍可看平面和实景。')});
  return (eye,heading,tilt,dusk,moving=false)=>{
    const ratio=canvas.clientWidth/canvas.clientHeight;
    if(!(ratio>0))return;
    const scale=Math.min(moving?1:1.6,devicePixelRatio||1,1580/canvas.clientWidth,1050/canvas.clientHeight);
    const w=Math.round(canvas.clientWidth*scale),h=Math.round(canvas.clientHeight*scale);
    if(w!==canvas.width||h!==canvas.height){canvas.width=w;canvas.height=h;}
    canvas.style.background=dusk?'linear-gradient(#274564,#879db0 64%,#dbbd88)':'linear-gradient(#7fb8d6,#d1e7ee 70%,#ebe0c0)';
    const right=[c(heading),0,s(heading)],upper=[-s(heading)*s(tilt),c(tilt),c(heading)*s(tilt)],front=[s(heading)*c(tilt),s(tilt),-c(heading)*c(tilt)];
    const at=[eye[0]-3500,eye[1]-69,eye[2]-448],k=1/Math.tan((ratio>1.1?66:78)*Math.PI/360);
    g.viewport(0,0,w,h);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);
    for(const [t,v]of [['eye',at],['across',right],['above',upper],['ahead',front]])g.uniform3fv(loc(main,t),v);
    g.uniform1f(loc(main,'dusk'),dusk?.87:0);g.uniform2f(loc(main,'ratio'),k/ratio,k);
    for(const part of bins.values()){
      let x=part.x-at[0],z=part.z-at[2],d=front[0]*x+front[1]*(10-at[1])+front[2]*z;
      if(d< -38||Math.abs(right[0]*x+right[2]*z)>(d+40)*ratio/k+26)continue;
      g.bindVertexArray(part.vao);g.drawArraysInstanced(g.TRIANGLES,0,36,part.n);
    }
    if(first){first=false;const e=g.getError();if(e!==g.NO_ERROR)throw Error('着色器绘制异常 '+e);}
  };
}
