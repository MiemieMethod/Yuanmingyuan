/* 福海舟样，存档方块与展示构件采用同一坐标，平行投影。 */
function boatTurntable(scene) {
  const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2], plus=(p,d)=>[p[0]+d[0],p[1]+d[1],p[2]+d[2]], minus=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]], times=(a,k)=>a.map(v=>v*k);
  const boxes=scene.pieces.map(([group,material,p,size,[x,y,z,w]],j)=>{
    const basis=[[1-2*(y*y+z*z),2*(x*y+z*w),2*(x*z-y*w)],
        [2*(x*y-z*w),1-2*(x*x+z*z),2*(y*z+x*w)],
        [2*(x*z+y*w),2*(y*z-x*w),1-2*(x*x+y*y)]];
    const vertex=Array.from({length:8},(_,i)=>basis.reduce((v,u,k)=>i&(1<<k)?plus(v,times(u,size[k])):v,p));
    const color=scene.materials[material][1].match(/../g).map(n=>parseInt(n,16));
    return {group,j,material,vertex,basis,size,color};
  });
  const r=Math.PI/180;
  function axes(yaw,tilt) {
    const a=yaw*r,b=tilt*r,C=Math.cos(a),S=Math.sin(a),s=Math.sin(b),c=Math.cos(b);
    return [[-C,0,S],[s*S,c,s*C],[-c*S,s,-c*C]];
  }
  // Parallel optical projection, with z buffering on every visible face.
  function camera(model,yaw,tilt,width,height,zoom=1) {
    let b=axes(yaw,tilt),X0=1e8,X1=-1e8,Y0=X0,Y1=X1;
    for(const item of model) for(const v of item.vertex) {
      let x=dot(b[0],v),y=dot(b[1],v);
      X0=Math.min(X0,x); X1=Math.max(X1,x); Y0=Math.min(Y0,y); Y1=Math.max(Y1,y);
    }
    const unit=Math.min(width/(X1-X0),height/(Y1-Y0))*.9*zoom;
    const u0=(width-(X1+X0)*unit)*.5,v0=(height+(Y1+Y0)*unit)*.5;
    return {b,unit,project(v){return [u0+unit*dot(b[0],v),v0-unit*dot(b[1],v),dot(b[2],v)]}};
  }
  boxes.sort((a,b)=>Number(a.material.includes('glass'))-Number(b.material.includes('glass')));
  let lastLight;
  function paint(model,cam,W,H,shadow,cheap) {
    let zbuf=new Float32Array(W*H).fill(-1e8),rgba,hit;
    const fill=!!shadow,lit=fill?shadow.cam.b[2]:null,LS=fill?shadow.W:1;
    if(fill){rgba=new Uint8ClampedArray(W*H*4);hit=new Int16Array(W*H).fill(-1)}
    for(const {group,j,vertex,basis,size,color,material} of model) {
      const glass=material.includes('glass');
      if (glass&&!shadow) continue;
      const pts=vertex.map(cam.project),lp=fill?vertex.map(shadow.cam.project):null;
      for(let face=0;face<3;face++){
        let side=dot(basis[face],cam.b[2])>0, q=side?(1<<face):0, f=(face+1)%3,h=(face+2)%3;
        let i=q|(1<<f),k=q|(1<<h),l=i|k,a=pts[q],b=pts[i],c=pts[k],d=pts[l];
        let [u,v,m]=minus(b,a),[j0,j1,m1]=minus(c,a),D=u*j1-j0*v;
        if(Math.abs(D)<.00001)continue;
        const x0=Math.max(0,Math.floor(Math.min(a[0],b[0],c[0],d[0]))),
          x1=Math.min(W,Math.ceil(Math.max(a[0],b[0],c[0],d[0]))),
          y0=Math.max(0,Math.floor(Math.min(a[1],b[1],c[1],d[1]))),
          y1=Math.min(H,Math.ceil(Math.max(a[1],b[1],c[1],d[1])));
        let A=fill?lp[q]:null,B=fill?minus(lp[i],A):null,C=fill?minus(lp[k],A):null;
        const normal=times(basis[face],side?1:-1), ambient=0.75+normal[1]*.16+.07*normal[0],
          lambert=fill?Math.max(0,dot(normal,lit)):0,gloss=['g','h','i','cut_copper'].includes(material);
        const aa=j1/D,ab=-j0/D,ba=-v/D,bb=u/D;
        const sf=size[f],sh=size[h],spec=gloss?.18*Math.pow(Math.max(0,dot(cam.b[2],minus(times(normal,2*lambert),lit||[0,0,0]))),5):0;
        for(let yy=y0;yy<y1;yy++){
          let yf=yy+.5-a[1],ix=x0+.5-a[0],t=aa*ix+ab*yf,s=ba*ix+bb*yf;
          for(let xx=x0;xx<x1;xx++,t+=aa,s+=ba) {
            if(t<-.0000002||t>1.0000002||s<-.0000002||s>1.0000002)continue;
            let n=yy*W+xx,z=a[2]+m*t+m1*s;
            if(z<=zbuf[n])continue;
            zbuf[n]=z;
            if(!fill)continue;
            let lc=1;
            if(lambert>0){
              const x=Math.floor(A[0]+B[0]*t+C[0]*s),y=Math.floor(A[1]+B[1]*t+C[1]*s),v=A[2]+B[2]*t+C[2]*s,
                target=v+.005+.003/(.09+lambert),source=shadow.zbuf;
              if(cheap)lc=source[y*LS+x]>target?.14:1;
              else {
                let cnt=0;
                for(let m=-1;m<=1;m++){let idx=(y+m)*LS+x;cnt+=(source[idx-1]>target)+(source[idx]>target)+(source[idx+1]>target)}
                lc=1-cnt*.095;
              }
            }
            let edge=Math.min(Math.min(t,1-t)*sf,Math.min(s,1-s)*sh)*cam.unit;
            const stroke=Math.max(0,1-edge/1.18), grain=gloss?0:.019*Math.sin(j*8.12+27*(t*sf+2*s*sh))+.024*(((Math.floor(t*15.99)*91+Math.floor(s*15.99)*43+j*5)%13)/6-1);
            const dlight=(.63*lambert+spec)*lc,shin=gloss?7:1.8;
            const k0=ambient+grain+.15*stroke,shine=shin*stroke+.9;
            if(glass) {
              let fade=.24+.35*stroke;
              for(let i=0;i<3;i++)rgba[n*4+i]=color[i]*(.96+dlight*.5)*fade+(1-fade)*(rgba[n*4+3]?rgba[n*4+i]:[189,204,195][i]);
              rgba[n*4+3]=255;
              if(hit[n]<0)hit[n]=group;
              continue;
            }
            hit[n]=group;
            rgba[n*4]=color[0]*(k0+dlight*1.08)+shine;
            rgba[n*4+1]=color[1]*(k0+dlight*.98)+shine;
            rgba[n*4+2]=color[2]*(k0+dlight*.84)+shine;
            rgba[n*4+3]=255;
          }
        }
      }
    }
    return {W,H,zbuf,rgba,hit,cam};
  }
  function frame({W=1024,H=768,yaw=-17,tilt=23,mode=-1,zoom=1,quick=false,offsetX=0,offsetY=0}={}) {
    let model=boxes.filter(b=>{
      const p=b.vertex[0],c=b.group;
      if(mode===-1)return true;
      if(mode===-2)return c>=6;
      if(mode===-3)return c<6;
      if(mode===-4)return c!==0 && !(c===1&&p[1]>3.45) && !(c===7&&p[1]>=3);
      if(mode===-5)return (p[2]+b.vertex[7][2])>=-.001 && c!==0 && !(c===1&&p[1]>3.45);
      return c===mode;
    });
    if(lastLight?.mode!==mode){
      let S=1450,cameraL=camera(model,-42,58,S,S,1.055);
      lastLight={mode,...paint(model,cameraL,S,S)};
    }
    const cam=camera(model,yaw,tilt,W,H,zoom);
    const old=cam.project;
    if(offsetX||offsetY) cam.project=v=>{const p=old(v);p[0]+=offsetX*W;p[1]+=offsetY*H;return p};
    return paint(model,cam,W,H,lastLight,quick);
  }
  return frame;
}
if(typeof module!=='undefined') module.exports=boatTurntable;
