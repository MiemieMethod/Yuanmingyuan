/* 无 WebGL2 时，直接将同一组正交方块投影到带深度缓存的画布。 */
function featherSoft(canvas){
 const ctx=canvas.getContext('2d',{alpha:true});
 if(!ctx)throw Error('无可用画布');
 let image,Z;
 const sin=Math.sin,cos=Math.cos;
 function read(f){
  let rows=[];
  for(let j=0;j<f.length;j+=14){
   const x=f[j+6],y=f[j+7],z=f[j+8],w=f[j+9],code=f[j+13];
   const axes=[[1-2*(y*y+z*z),2*(x*y+z*w),2*(z*x-y*w)],[2*(x*y-z*w),1-2*(x*x+z*z),2*(y*z+x*w)],[2*(x*z+y*w),2*(y*z-x*w),1-2*(x*x+y*y)]];
   rows.push({p:[f[j],f[j+1],f[j+2]],h:[f[j+3],f[j+4],f[j+5]],axes,c:[f[j+10],f[j+11],f[j+12]],code});
  }
  return rows
 }
 return function draw(state,fast){
  const w=canvas.clientWidth,h=canvas.clientHeight;
  if(!w||!h)return;
  const rows=read(state.buf),s=Math.min(fast?1.05:1.78,1490/w,1200/h);
  const W=Math.round(w*s),H=Math.round(h*s),size=W*H;
  if(canvas.width!==W||canvas.height!==H||!image){
    canvas.width=W;canvas.height=H;image=ctx.createImageData(W,H);Z=new Float32Array(size);
  }
  const pix=image.data,ka=state.angle,kb=state.pitch,t=H/state.span,
   right=[cos(ka),0,-sin(ka)],up=[-sin(ka)*sin(kb),cos(kb),-cos(ka)*sin(kb)],front=[sin(ka)*cos(kb),sin(kb),cos(ka)*cos(kb)],
   l=[sin(state.light)*.705,.709,cos(state.light)*.705],dot=(p,q)=>p[0]*q[0]+p[1]*q[1]+p[2]*q[2];
  const fx=W*.5-t*dot(right,state.focus),fy=H*.5+t*dot(up,state.focus);
  function quad(x,y,z,u,v,col){
   let det=u[0]*v[1]-v[0]*u[1];if(Math.abs(det)<.002)return;
   let dx=Math.abs(u[0])+Math.abs(v[0]),dy=Math.abs(u[1])+Math.abs(v[1]);
   let x0=Math.max(0,Math.ceil(x-dx)),x1=Math.min(W-1,Math.floor(x+dx)),y0=Math.max(0,Math.ceil(y-dy)),y1=Math.min(H-1,Math.floor(y+dy));
   if(x1<x0||y1<y0)return;
   let ua=v[1]/det,ub=-v[0]/det,va=-u[1]/det,vb=u[0]/det;
   for(let r=y0;r<=y1;r++){
    let a=(x0-x)*ua+(r-y)*ub,b=(x0-x)*va+(r-y)*vb;
    for(let q=x0,idx=r*W+x0;q<=x1;q++,idx++,a+=ua,b+=va){
     if(Math.abs(a)>1.0001||Math.abs(b)>1.0001)continue;
     let d=z+u[2]*a+v[2]*b;
     if(d<Z[idx])continue;
     Z[idx]=d;
     let i=idx*4,edge=Math.abs(a)>.963||Math.abs(b)>.963?.955:1;
     pix[i]=edge*col[0];pix[i+1]=edge*col[1];pix[i+2]=edge*col[2];pix[i+3]=255
    }
   }
  }
  function object(e){
   const g=e.code,p=e.p;
   let x=fx+t*dot(p,right),y=fy-t*dot(p,up),z=dot(p,front);
   const vectors=[];
   for(let i=0;i<3;i++){
    const a=e.axes[i],r=e.h[i];
    vectors.push([dot(a,right)*r*t,-dot(a,up)*r*t,dot(a,front)*r])
   }
   for(let i=0;i<3;i++){
    let axis=e.axes[i],v=vectors[i],s=v[2]<0?-1:1;
    const lam=Math.max(0,dot(axis,l)*s),sky=.09*axis[1]*s;
    let bright=(state.dark?.51:.754)+lam*(state.dark?.42:.349)+sky;
    let col=e.c.map((v,j)=>{
      let value=v*bright;
      if(state.lit===g)value=value*.65+.35*[235,128,44][j];
      else if(state.lit>=0)value=.46*value+.37*e.c[0]*bright;
      return value
    });
    quad(x+s*v[0],y+s*v[1],z+s*v[2],vectors[(i+1)%3],vectors[(i+2)%3],col)
   }
  }
  Z.fill(-1e7);pix.fill(0);
  for(const e of rows)object(e);
  ctx.putImageData(image,0,0)
 }
}
