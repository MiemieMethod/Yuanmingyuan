'use strict';
let L=0,W=0,H=0,tiles,y,mat,zone,ew,ns,we,sn,dist,prev,active,gaps;
function guard(ok,word){if(!ok)throw new Error(word);}
function readraw(buffer){
 const raw=new Uint8Array(buffer),v=new DataView(buffer),read=i=>v.getUint32(i*4,true);
 L=read(0);W=read(1);H=read(2);
 guard(L>0&&L<25000000&&W===5632&&H===4096,'路网尺寸不符');
 let at=24;
 function next(){let x=raw.subarray(at,at+L);at+=L;return x}
 function plane(base=0){let a=next(),b=next(),p=new Uint16Array(L);for(let i=0;i<L;i++)p[i]=base+a[i]+(b[i]<<8);return p}
 y=plane(read(4));ns=plane();sn=plane();
 ew=next().slice();we=next().slice();mat=next().slice();zone=next().slice();
 let diff=next(),q=read(3);tiles=new Uint32Array(L);
 for(let i=0;i<L;i++){if(diff[i]<255)q+=diff[i];else{q+=v.getUint32(at,true);at+=4}tiles[i]=q;}
 guard(at===raw.length&&q<W*H,'图块读取不完整');
 dist=new Uint32Array(L);prev=new Uint8Array(L);
 // Integer priority queue with monotonically increasing f. All edge costs are positive.
 active=Array.from({length:128},()=>[]);
}
function point(i){return [tiles[i]%W,y[i]/32,Math.floor(tiles[i]/W),i,zone[i]]}
function step(i,k){return k===0?i+ew[i]:k===1?i+ns[i]:k===2?i-we[i]:i-sn[i]}
function shortest(a,b,plain){
 if(zone[a]!==zone[b]){
   const group=zone[a],target=zone[b],key=Math.min(group,target)+'-'+Math.max(group,target),near=gaps[key];
   guard(near,'缺少断点信息');
   const short=group<target?near:near.slice().reverse();
   return {gap:short.map(point),ab:[point(a),point(b)]};
 }
 if(a===b)return {points:[point(a)],cost:0,visited:1};
 const goal=tiles[b],X=goal%W,Z=Math.floor(goal/W),unit=plain?1:12;
 const h=i=>{let s=tiles[i];return (Math.abs(s%W-X)+Math.abs(Math.floor(s/W)-Z))*unit;};
 let ring=active,count=1,key=h(a),seen=0;
 for(let r of ring)r.length=0;
 dist.fill(4294967295);dist[a]=0;prev[a]=7;ring[key&127].push(a);
 function visit(from,to,d){
    if(to===from)return;
    let old=dist[to],du=dist[from]+(plain?1:mat[from]+mat[to]+(y[from]===y[to]?0:3));
    if(du>=old)return;
    dist[to]=du;prev[to]=d;
    let target=du+h(to);
    if(target<key||target-key>=128)throw new Error('队列超界');
    ring[target&127].push(to);count++;
 }
 while(count){
   while(!ring[key&127].length)key++;
   let i=ring[key&127].pop();count--;
   if(dist[i]+h(i)!==key)continue;
   if(i===b)break;
   seen++;
   visit(i,i+ew[i],2);visit(i,i+ns[i],3);visit(i,i-we[i],0);visit(i,i-sn[i],1);
 }
 guard(dist[b]!==4294967295,'路网资料不完整');
 const p=[point(b)];let t=b;
 while(t!==a){let j=step(t,prev[t]);guard(j!==t&&dist[j]<dist[t]&&p.length<=L,'反向寻路失败');p.push(point(j));t=j}
 return {points:p.reverse(),cost:dist[b],visited:seen};
}
function guided(a,b,code,back){
 const out=[point(a)];let u=a;
 for(let j=0;j<code.length;j++){
  const d=+code[j],p=step(u,d);guard(p!==u&&step(p,(d+2)%4)===u,'导览线路已变动');out.push(point(p));u=p;
 }
 guard(u===b,'导览终点已变动');
 if(back)out.reverse();
 return {points:out};
}

function pick(x,z,alt){
 let best=-1,score=1e12,r=12;
 x=Math.round(x);z=Math.round(z);
 let start=Math.max(0,(z-r)*W+x-r),end=(z+r)*W+x+r;
 let l=0,h=L;
 while(l<h){let m=(l+h)>>>1;if(tiles[m]<start)l=m+1;else h=m}
 for(let i=l;i<L&&tiles[i]<=end;i++){
  let s=tiles[i],u=s%W-x,v=Math.floor(s/W)-z;
  let d=u*u+v*v;if(d>r*r)continue;
  let rank=d*128+(alt==null?Math.abs(y[i]/32-69)*.05:Math.abs(y[i]/32-alt)*128)+mat[i]/60;
  if(rank<score){score=rank;best=i}
 }
 return best>=0?point(best):null;
}
function audit(){
 let count=0;
 for(let i=0;i<L;i++){
   let x=tiles[i];
   if(ew[i]){let u=i+ew[i];guard(u-we[u]===i&&x+1===tiles[u]&&zone[i]===zone[u],'东西相邻验证未通过');count++}
   if(ns[i]){let u=i+ns[i];guard(u-sn[u]===i&&x+W===tiles[u]&&zone[i]===zone[u],'南北相邻验证未通过');count++}
 }
 return count*2;
}
self.onmessage=async e=>{
 const {type,id,pack,tags,sides,a,b,plain,code,back,x,z,alt}=e.data;
 try{
   if(type==='boot'){
     const stream=new Blob([pack]).stream().pipeThrough(new DecompressionStream('deflate'));
     readraw(await new Response(stream).arrayBuffer());
     gaps={};for(const [i,j,r,t] of sides)gaps[i+'-'+j]=[r,t];
     self.postMessage({id,type,pts:tags.map(point),size:L});
   }else if(type==='pick'){self.postMessage({id,type,pt:pick(x,z,alt)})}
   else if(type==='audit'){self.postMessage({id,type,edges:audit()})}
   else {let info=type==='guide'?guided(a,b,code,back):shortest(a,b,plain);self.postMessage({type,id,...info});}
 }catch(e){self.postMessage({type:'error',id,error:String(e.message||e)})}
};
