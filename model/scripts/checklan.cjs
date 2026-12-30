// 用独立的欧拉旋转检查浏览器收到的原版实体平移和四元数，校核每一个角点。
'use strict'
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict')
const G=path.resolve(process.argv[2]),n=path.basename(G).match(/\d+$/)[0],tmp=path.dirname(G),D=path.join(tmp,'audit'+n,'lan'),J=path.join(G,'兰亭')
const read=(root,p)=>fs.readFileSync(path.join(root,p)),H=b=>crypto.createHash('sha256').update(b).digest('hex')
const get=k=>JSON.parse(read(D,k+'.json')),st=read(J,'存档.js').toString().trim()
assert(st.startsWith('window.lanData=')&&st.endsWith(';'))
const A=JSON.parse(st.slice('window.lanData='.length,-1))
for(let [k,l] of [['data','anim'],['sites','stations'],['fit','register-section'],['takes','takes'],['mesh','mesh'],['plans','plans'],['album','album']])assert.deepEqual(A[k],get(l))
const page=read(G,'兰亭.html').toString()
for (const id of ['wings','trace','walkMap']) { const a=page.match(new RegExp('<svg id="'+id+'"[^>]*>'));assert(a&&!a[0].includes('hidden')) }
const assets=get('assets')
for(let [k,h]of Object.entries(assets))assert.equal(H(read(G,k)),h,k)
assert.equal(Object.keys(assets).length,105)
for(let side of ['south','north'])assert.deepEqual(Buffer.from(A[side].split(',')[1],'base64'),read(D,side+'-read.png'))
const B=Buffer.from(A.blocks,'base64'),P=Buffer.from(A.poses,'base64'),M=A.mesh,E=M.origin,R=A.data.rows
assert.equal(H(B),M.sha);assert.equal(H(P),M.motion);assert.equal(B.length,16*M.boxes)
assert.equal(H(P),get('playzip').geometry.positions)
assert.equal(P.length,28*R.length*63);assert.deepEqual(E,A.data.origin)
let counts={},wet=[],bridges=[],sides=[]
for(let p=0;p<B.length;p+=16){
 const k=B[p+15],xyz=[0,1,2].map(i=>B.readInt16LE(p+2*i)/1024+E[i]),dims=[0,1,2].map(i=>B.readUInt16LE(p+2*i+6)/4096)
 const [x,y,z]=xyz.map(Math.floor)
 assert(dims.every(v=>v>0&&v<=2));counts[k]=(counts[k]||0)+1
 if(k===1){wet.push([x,z]);assert.equal(y,69)}
 if(k===3){bridges.push([x,z]);assert.equal(y,70);assert.equal(dims[1],3/16)}
 if(k===4){sides.push([x,y,z]);assert.equal(z,1293);assert(y>=71&&y<=74&&x>=1723&&x<=1725)}
}
assert.deepEqual(counts,M.keys);assert.equal(new Set(sides.map(v=>v.join())).size,12)
assert.deepEqual(wet.sort(),A.data.wet.slice().sort());assert.deepEqual(bridges.sort(),A.data.boards.slice().sort())
assert.equal(wet.length,155);assert.equal(bridges.length,5)
const {sin,cos,hypot,abs,max}=Math,plus=(v,t)=>v.map((q,i)=>q+t[i])
const ry=([x,y,z],a)=>[x*cos(a)+z*sin(a),y,z*cos(a)-x*sin(a)]
const rz=([x,y,z],a)=>[x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z]
const rx=([x,y,z],a)=>[x,y*cos(a)-z*sin(a),z*cos(a)+y*sin(a)]
function rotate([a,b,c],[x,y,z,w]){
 let u=2*(y*c-z*b),v=2*(z*a-x*c),r=2*(x*b-y*a)
 return [a+w*u+y*r-z*v,b+w*v+z*u-x*r,c+w*r+x*v-y*u]
}
let err=0,found=0
for(let i=0;i<R.length;i++){
 const row=R[i],pos=E.map((q,j)=>row[2+j]-q)
 assert(i===0||row[0]>R[i-1][0]&&row[1]>R[i-1][1])
 for(let j=0;j<63;j++){
   const [m,mid,size,turn]=A.data.parts[j],p=(i*63+j)*28
   const offset=[0,4,8].map(k=>P.readFloatLE(p+k)),raw=[12,16,20,24].map(k=>P.readFloatLE(p+k))
   let len=hypot(...raw);assert(abs(len-1)<.000001)
   let quat=raw.map(x=>x/len)
   for(let h=0;h<8;h++){
     let at=size.map((s,k)=>(h>>k&1)*Math.fround(s))
     let actual=plus(offset,rotate(at,quat))
     let pt=plus(mid,ry(size.map((s,k)=>s*((h>>k&1)-.5)),-turn))
     let dest=plus(pos,ry(rx(rz(pt,row[7]),row[6]),-row[5]))
     err=max(err,...dest.map((v,k)=>abs(v-actual[k])));found++
   }
 }
}
assert.equal(found,124488);assert(err<.000003,String(err))
assert.equal(R.at(-1)[0],960)
const src=read(J,'兰亭.js').toString()
const frame=Function('R','E','cap','return '+src.slice(src.indexOf('function frame(t)'),src.indexOf('function jump(')))(R,E,(x,a,b)=>max(a,Math.min(b,x)))
for(let k=0;k<=960*4;k++){
 const t=k*.25,{i,t:u,s,xyz}=frame(t)
 assert(i>=0&&i+1<R.length&&u>=0&&u<=1&&s>=0&&s<=A.data.length+1e-7)
 assert(abs(t-((1-u)*R[i][0]+u*R[i+1][0]))<.000001)
 assert(xyz.every((v,j)=>abs(v+E[j]-(R[i][2+j]+u*(R[i+1][2+j]-R[i][2+j])))<1e-8))
}
const all=JSON.parse(read(path.dirname(D),'walk-all.json'))
assert.deepEqual(A.walks,[all[442],all[91]])
assert.deepEqual(A.walks[0].paths[0].at(-1),A.walks[1].paths[0][0])
assert.equal(A.walks.reduce((s,r)=>s+r.steps,0),292)
for(let i=0;i<2;i++){
 const w=A.walks[i],s=A.labels[i],p=w.paths[0]
 assert.deepEqual(p.slice().reverse(),w.paths[1]);assert.equal(s.at(-1)[0],w.steps);assert.equal(s[0][0],0)
 assert(s.every(([q,k],j)=>k&&q>=0&&q<p.length&&(!j||q>s[j-1][0])))
 for(let j=1;j<p.length;j++){let [x,y,z]=p[j],a=p[j-1];assert(abs(a[0]-x)+abs(a[2]-z)===1)
 const row=A.risers[i][0][j-1];assert.equal(row[0],a[1]);assert.equal(row.at(-1),y)
 assert.deepEqual(row,A.risers[i][1][p.length-1-j].slice().reverse())
 for(let h=1;h<row.length;h++)assert(abs(row[h]-row[h-1])<=.5)}
}
assert.deepEqual(A.risers,get('risers').paths);assert.equal(A.risers.flat(2).filter(r=>r.length===3).length,26)
assert.deepEqual(A.yard,get('yard'));assert.equal(A.yard.span,32)
for(const p of A.yard.plates){
 let [a,b]=p.points
 assert.equal(p.sha,H(read(J,p.image)))
 let ratio=10*(b[2]+b[3]-b[0]-b[1])/(a[3]-a[0]);assert(abs(ratio-p.span)<.000001)
}
const q=A.fit
assert(q.outside===0&&q.distances.length===46)
for(let k=0;k<46;k++){
 let p=q.meta.trace[k].map((z,i)=>(z-q.center[i])/q.scale[i]+q.meta.center[i])
 let d=Infinity
 for(let i=1;i<R.length;i++){
  let x=R[i-1][2],z=R[i-1][4],u=R[i][2]-x,v=R[i][4]-z
  let t=max(0,Math.min(1,((p[0]-x)*u+(p[1]-z)*v)/(u*u+v*v)))
  d=Math.min(d,hypot(p[0]-x-u*t,p[1]-z-v*t))
 }
 assert(abs(d-q.distances[k])<.000001)
}
assert.equal(Object.keys(A.takes).length,13)
for(let site of A.sites.filter(t=>'frame'in t)){
 let take=A.takes[site.key]
 assert.equal(take.hold,site.frame);assert.equal(take.start,site.start);assert.equal(take.end,site.end)
 for(let [j,t]of take.steps)assert.equal(t,4*(R[j][0]-R[j-1][0]))
}
console.log('PASS Lanting UI',M.boxes,found,err,'3841 46 292 105',H(read(J,'存档.js')))
