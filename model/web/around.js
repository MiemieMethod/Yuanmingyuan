/* Local 2:1 panoramas rendered at the exact Java arrival eyes. Longitudes increase clockwise from south. */
(()=>{
'use strict';
const by=name=>document.getElementById(name),dialog=by('sphere');
let canvas=by('lens');
let p,loaded=false,yaw=0,pitch=0,fov=92,active=0,scheduled=0,finalPass=0,engine,script;
const msg=by('panMessage'),label=by('panBearing'),pi=Math.PI,toRad=pi/180,hold=new Map();
const wrap=t=>(t%360+360)%360,clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const heading=t=>['南','西南','西','西北','北','东北','东','东南'][Math.floor((wrap(t)+22.5)/45)%8];
function home(){yaw=p.yaw;pitch=p.pitch||0;fov=92;schedule()}
function schedule(){
 if(!dialog.open||!loaded)return;
 if(!scheduled)scheduled=requestAnimationFrame(()=>{scheduled=0;paint(true)});
 clearTimeout(finalPass);finalPass=setTimeout(()=>paint(false),145)
}
function paint(moving){
 if(!dialog.open||!loaded)return;
 pitch=clamp(pitch,-88.8,88.8);yaw=wrap(yaw);fov=clamp(fov,35,120);
 const cw=Math.max(canvas.clientWidth,2),ch=Math.max(canvas.clientHeight,2);
 const scale=Math.min(devicePixelRatio||1,engine.cap(moving)/Math.max(cw,ch));
 const w=Math.round(cw*scale),h=Math.round(ch*scale);
 if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
 const a=yaw*toRad,b=pitch*toRad;
 const zoom=Math.min(1.3*w/h,Math.tan(fov*toRad/2));
 engine.paint(w,h,Math.sin(a),Math.cos(a),Math.sin(b),Math.cos(b),zoom);
 label.textContent=heading(yaw)+'　'+Math.round(yaw)%360+'°　'+(pitch<-.5?'仰视 '+Math.round(-pitch)+'°':pitch>.5?'俯视 '+Math.round(pitch)+'°':'平视')
}
function gpu(surface){
 const gl=surface.getContext('webgl',{antialias:false,alpha:false,depth:false,stencil:false,preserveDrawingBuffer:true});
 if(!gl)return null;
 const shader=(kind,src)=>{
   const s=gl.createShader(kind);gl.shaderSource(s,src);gl.compileShader(s);
   if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(s));
   return s
 };
 const v=shader(gl.VERTEX_SHADER,'attribute vec2 xy; void main(){gl_Position=vec4(xy,0.,1.);}');
 const f=shader(gl.FRAGMENT_SHADER,[
   'precision highp float;',
   'uniform vec4 A; uniform vec3 res; uniform sampler2D sheet;',
   'void main(){',
   ' vec2 d=(gl_FragCoord.xy*2.-res.xy)*res.z/res.x;',
   ' float forward=A.w+A.z*d.y;',
   ' vec3 dir=normalize(vec3(A.x*forward+A.y*d.x,A.w*d.y-A.z,A.y*forward-A.x*d.x));',
   ' vec2 coord=vec2(.5+atan(dir.x,dir.z)*.159154943091895,.5-asin(clamp(dir.y,-1.,1.))*.31830988618379);',
   ' gl_FragColor=texture2D(sheet,coord);',
   '}'].join('\n'));
 const program=gl.createProgram();gl.attachShader(program,v);gl.attachShader(program,f);gl.linkProgram(program);
 if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw new Error('全景着色器未能链接');
 gl.useProgram(program);gl.deleteShader(v);gl.deleteShader(f);
 gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
 const id=gl.getAttribLocation(program,'xy'),A=gl.getUniformLocation(program,'A'),res=gl.getUniformLocation(program,'res');
 gl.enableVertexAttribArray(id);gl.vertexAttribPointer(id,2,gl.FLOAT,false,0,0);
 gl.uniform1i(gl.getUniformLocation(program,'sheet'),0);
 let tex;
 return {
   cap:()=>2800,
   open(img){
     if(img.width>gl.getParameter(gl.MAX_TEXTURE_SIZE))throw new Error('全景图大于可用纹理');
     tex=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,tex);
     gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
     const pow2=x=>(x&(x-1))===0;
     gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,pow2(img.width)&&pow2(img.height)?gl.REPEAT:gl.CLAMP_TO_EDGE);
     gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
     gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,img);
     if(gl.getError()!==gl.NO_ERROR)throw new Error('无法创建全景纹理')
   },
   paint(w,h,s,c,t,u,z){
     gl.viewport(0,0,w,h);gl.uniform3f(res,w,h,z);gl.uniform4f(A,s,c,t,u);gl.drawArrays(gl.TRIANGLES,0,3)
   },close(){if(tex)gl.deleteTexture(tex);tex=null}
 }
}
function cpu(surface){
 const dest=surface.getContext('2d',{alpha:false});let map,W,H;
 return {
   cap:moving=>moving?710:1720,
   open(img){
     const buffer=document.createElement('canvas');
     W=buffer.width=img.width;H=buffer.height=img.height;
     const ctx=buffer.getContext('2d',{willReadFrequently:true});
     ctx.drawImage(img,0,0);map=new Uint32Array(ctx.getImageData(0,0,W,H).data.buffer);
     buffer.width=buffer.height=1
   },
   paint(w,h,s,c,t,u,zoom){
     const pixels=dest.createImageData(w,h),out=new Uint32Array(pixels.data.buffer);
     const sx=.5*W/pi,sy=H/pi,step=zoom/w;
     for(let j=0,n=0;j<h;j++){
       const v=(h-2*j-1)*step,y=u*v-t,front=u+t*v;
       for(let i=0;i<w;i++){
         const x=(2*i+1-w)*step;
         const az=Math.atan2(s*front+c*x,c*front-s*x);
         const el=Math.atan2(y,Math.sqrt(x*x+front*front));
         const a=((W*.5+sx*az)|0)%W,b=clamp((H*.5-sy*el)|0,0,H-1);
         out[n++]=map[b*W+a]
       }
     }
     dest.putImageData(pixels,0,0)
   },close(){map=null}
 }
}
function useCanvas(){
 if(engine)engine.close();
 const fresh=canvas.cloneNode(false);
 canvas.replaceWith(fresh);canvas=fresh;listen();engine=cpu(fresh);canvas.focus()
}
const center=(a,b)=>[(a[0]+b[0])/2,(a[1]+b[1])/2];
const span=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
function listen(){
 canvas.addEventListener('pointerdown',e=>{
    if(!loaded||e.button!==0)return;
    e.preventDefault();canvas.setPointerCapture(e.pointerId);hold.set(e.pointerId,[e.clientX,e.clientY])
 });
 canvas.addEventListener('pointermove',e=>{
   if(!hold.has(e.pointerId))return;
   const old=[...hold.values()];hold.set(e.pointerId,[e.clientX,e.clientY]);const now=[...hold.values()];
   let a=old[0],b=now[0];
   if(old.length===2){
      fov=clamp(fov*span(...old)/Math.max(4,span(...now)),35,120);
      a=center(...old);b=center(...now)
   }
   let sensitivity=fov/Math.max(canvas.clientWidth,canvas.clientHeight*.86);
   yaw-=(b[0]-a[0])*sensitivity;pitch-=(b[1]-a[1])*sensitivity;
   schedule()
 });
 for(const ev of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(ev,e=>hold.delete(e.pointerId));
 canvas.addEventListener('wheel',e=>{e.preventDefault();fov+=clamp(e.deltaY*.06,-11,11);schedule()},{passive:false})
}
listen();
dialog.addEventListener('keydown',e=>{
 if(e.altKey||e.ctrlKey||e.metaKey||!loaded)return;
 let amount=e.shiftKey?28:7;
 switch(e.key){
  case 'ArrowUp':pitch-=amount;break;
  case 'ArrowDown':pitch+=amount;break;
  case 'ArrowLeft':yaw-=amount;break;
  case 'ArrowRight':yaw+=amount;break;
  case '-':case '_':fov+=7;break;
  case '=':case '+':fov-=7;break;
  case ' ':if(e.target.tagName==='BUTTON')return;
  case 'Home':home();break;
  default:return;
 }
 e.preventDefault();e.stopPropagation();schedule()
});
by('panInc').onclick=()=>{fov-=9;schedule()};
by('panDec').onclick=()=>{fov+=9;schedule()};
by('panExit').onclick=()=>dialog.close();
by('panReset').onclick=home;
dialog.addEventListener('close',()=>{
  active++;loaded=false;hold.clear();if(script)script.remove();script=null;
  if(engine)engine.close();
  clearTimeout(finalPass);cancelAnimationFrame(scheduled);scheduled=0;label.textContent=''
});
new ResizeObserver(schedule).observe(dialog);
const failed=()=>{msg.textContent='未能打开全景。请确认“导览”文件夹完整。'};
window.ymyPanorama=(no,src)=>{
 if(!dialog.open||!p||no!==p.no||!src.startsWith('data:image/webp;base64,'))return;
 const token=active,img=new Image();
 img.onload=()=>{
   if(active!==token||!dialog.open)return;
   try{
     try{if(!engine)engine=gpu(canvas);if(!engine)throw new Error('CPU');engine.open(img)}
     catch(e){useCanvas();engine.open(img)}
     loaded=true;msg.textContent='';home()
   }catch(e){failed()}
 };
 img.onerror=failed;img.src=src
};
window.showYmyPanorama=point=>{
 if(!/^\d+\.js$/.test(point.pano))return;
 active++;p=point;loaded=false;
 by('panId').textContent=String(p.no).padStart(3,'0');
 by('panName').textContent=p.name;
 msg.textContent='正在载入全景…';
 dialog.showModal();canvas.focus();
 script=document.createElement('script');script.src='全景/'+p.pano;
 script.onerror=failed;script.onload=()=>{script?.remove()};document.head.append(script)
};
})();
