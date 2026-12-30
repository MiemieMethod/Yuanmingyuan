// 跑离线页面的实际装配函数，把显示用浮点顶点与 Java 原版复读时所用的角点一一对照。
'use strict'
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),crypto=require('node:crypto'),assert=require('node:assert/strict')
const root=path.resolve(process.argv[2]),n=path.basename(root).match(/\d+$/)[0],tmp=path.dirname(root)
const local=path.join(root,'文源阁'),proof=path.join(tmp,'audit'+n,'wen'),tab=path.join(tmp,'stage'+n,'tablets')
const read=p=>fs.readFileSync(p,'utf8'),get=p=>JSON.parse(read(p)),H=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')
const src=f=>path.join(local,f),audit=f=>get(path.join(proof,f+'.json')),world=path.join(tmp,'edition'+n,'圆明三园·复原游览','datapacks/three_gardens/data')
const lib=read(src('阅书.js')),main=read(path.join(root,'文源阁.html'))
for(let match of main.matchAll(/(?:href|src)="([^"]+)"/g)){let s=match[1].split('#')[0];if(s&&s!=='data:,')assert(fs.existsSync(path.join(root,s)),s)}
const assets=audit('assets')
assert.equal(Object.keys(assets).length,61)
for(let [k,sha] of Object.entries(assets))assert.equal(H(path.join(root,k)),sha)
const ctx={window:{},document:{}}
vm.runInNewContext(read(src('存档.js')),ctx)
const {mesh,refs,source,shots,walk,marks,maps}=structuredClone(ctx.window.wenData)
const {seats,anchors,rows,fit,colors,plans}=mesh
assert.deepEqual(mesh,audit('shape'))
assert.deepEqual(fit,audit('fit'))
assert.deepEqual(source,audit('sources'))
assert.equal(source.pair.inliers,246)
assert.equal(mesh.sha,audit('zip').detail.sha)
assert.equal(mesh.checked,42848)
assert.equal(refs.length,14);assert.equal(shots.length,34)
for(let a of refs)assert.equal(H(src(a.key+'.webp')),a.hash)
for(let a of marks.refs)assert.equal(H(src(a.key+'.png')),a.sha)
assert.deepEqual([marks.caption.tiles.length,marks.seal.tiles.length],[157,497])
function cmd(k){
 let [ns,f]=k.split(':'),p=path.join(world,ns,'functions',f+'.mcfunction')
 assert(fs.existsSync(p),k)
 return read(p)
}
for(let key of ['ymy:wen','ywalk:go/745','ywalk:go/746','ywalk:stop','ywen:read','ywen:deer'])cmd(key)
let seen=new Set()
for(let a of shots){
 assert(!seen.has(a.key));seen.add(a.key)
 assert.equal(H(src(a.key+'.webp')),H(path.join(proof,'scene',a.key+'.webp')))
 cmd(a.cmd)
}
assert.equal(maps.length,5)
for(let [i,a]of maps.entries()){
 let {command,...info}=audit('maps-zip').items[i]
 assert.deepEqual(a,info)
 assert(cmd('ywen:map/'+a.key).includes(command))
 assert.equal(H(src('map-'+a.key+'.png')),H(path.join(proof,'map-'+a.key+'.png')))
}
const trip=get(path.join(proof,'../walk-all.json'))[372]
assert.deepEqual(trip.ids,[339,1311])
for(let k of ['name','steps','tips','note'])assert.deepEqual(trip[k],walk[k])
assert.equal(seats.length,103)
assert.deepEqual([0,1,2].map(j=>seats.filter(s=>s.level===j).length),[17,43,43])
assert.deepEqual([0,1,2,3].map(j=>seats.filter(s=>s.dep===j).length),[20,33,22,28])
assert.equal(fit.trips.length,103)
const index=new Map(),num=[0,0,0,0]
let steps=0
for(let [i,s]of seats.entries()){
 assert.equal(s.no,i+1)
 let name=String(s.no).padStart(3,'0')
 for(let mode of ['look','draw','back','extend','retract'])cmd('ywen:'+mode+'/'+name)
 assert.deepEqual(s.anchor,anchors[i])
 assert.equal(s.pull.length,26)
 assert.equal(s.last-s.first,73)
 assert.equal(s.num,++num[s.dep])
 for(let a of s.pull){
  assert(a>=s.first&&a<s.last&&!index.has(a))
  index.set(a,s.face*.41)
 }
 let r=fit.trips[i]
 assert.equal(r.no,s.no);assert.deepEqual(r.trace[0],r.home);assert.deepEqual(r.trace.at(-1),s.take)
 assert.equal(r.trace.length,r.steps+1);steps+=r.steps
 for(let [k,[x,y,z]]of r.trace.entries()){
  assert.equal(y,[71,79,86][s.level])
  assert('ptgcr'.includes(plans[s.level][z-731][x-1452]))
  if(k>0){let [a,,b]=r.trace[k-1];assert.equal(Math.abs(a-x)+Math.abs(b-z),1)}
 }
}
assert.equal(steps,2138);assert.equal(index.size,2678)
const orig=get(path.join(tab,'wen.json'))
for(let k of ['anchors','groups','seats','colors','ornament','tables','tabletop'])assert.deepEqual(mesh[k],orig[k])
const tsv=f=>read(f).trim().split(/\r?\n/).map(s=>s.trim().split(/\s+/))
const base=tsv(path.join(tab,'wen-lattice.tsv')),motion=tsv(path.join(proof,'poses.tsv'))
assert.equal(base.length,9441);assert.equal(motion.length,5356)
assert.equal(rows.length,9441)
let poses=new Map(),bins=Array.from({length:120},()=>[])
for(let [j,u,...t]of motion){
 assert.equal(t.length,24)
 let key=j+' '+u
 assert(!poses.has(key));poses.set(key,t.map(Number))
}
let display=vm.runInNewContext('(model=>{let current="shelf", $=()=>({hidden:false}), canvas={clientWidth:1}, focus=[],angle=0,pitch=0,span=1,light=1,lit=-1,isolated=false,soft=true,stateOut,paint=s=>stateOut=s.buf,slide,anchor;\n'+lib.slice(lib.indexOf('const library='),lib.indexOf('let canvas='))+lib.slice(lib.indexOf('function display('),lib.indexOf('function zoom('))+';return (a,k)=>{anchor=a;slide=k;display();return stateOut}})',{})(mesh)
const rot=([x,y,z,w],[a,b,c])=>[(1-2*(y*y+z*z))*a+2*(x*y-z*w)*b+2*(x*z+y*w)*c,2*(x*y+z*w)*a+(1-2*(x*x+z*z))*b+2*(y*z-w*x)*c,2*(x*z-y*w)*a+2*(y*z+w*x)*b+(1-2*(x*x+y*y))*c]
let seenUUID=new Set(),rest=0,moved=0,err=0
for(let [i,r]of rows.entries()){
 let [a,layer,material]=orig.rows[i]
 assert.equal(r.length,14)
 assert.deepEqual(r.slice(0,3),[a,layer,material])
 assert(Math.abs(r[13]-(index.get(i)||0))<.000001)
 let [u,b,x,y,z,yaw,...t]=base[i]
 assert.equal(t.length,24);assert(!seenUUID.has(u));seenUUID.add(u)
 assert.equal(b,'minecraft:'+colors[material][0]);assert.equal(+yaw,0)
 assert.deepEqual([+x,+y,+z],anchors[a])
 bins[a].push(i)
}
for(let [a,ids]of bins.entries()){
 assert(ids.length)
 for(let k of (a<103?[0,.5,1]:[0])){
  let buf=display(a,k)
  assert.equal(buf.length,ids.length*14)
  for(let [j,i]of ids.entries()){
   let row=Array.from(buf.subarray(j*14,j*14+14)),[u,,,,,,...t]=base[i],q=row.slice(6,10)
   assert(row.every(Number.isFinite))
   assert.equal(row[13],rows[i][1])
   assert(Math.abs(Math.hypot(...q)-1)<.000001)
   let T=t.map(Number)
   if(index.has(i)&&k!==.5){
    let key=(a*2+(k?0:1))+' '+u,V=poses.get(key)
    assert(V,key);poses.delete(key)
    if(!k)V.forEach((v,z)=>assert(Math.abs(v-T[z])<.000001))
    T=V;moved+=8
   }else if(k===.5&&index.has(i))T=T.map((v,z)=>v+(z%3?0:index.get(i)*.5))
   for(let c=0;c<8;c++){
    let U=rot(q,row.slice(3,6).map((s,d)=>c>>d&1?s:-s))
    for(let d=0;d<3;d++)err=Math.max(err,Math.abs(U[d]+row[d]-T[c*3+d]))
    if(!k)rest++
   }
  }
 }
}
assert.equal(rest,75528);assert.equal(moved,42848);assert.equal(poses.size,0);assert(err<.000003,err)
console.log('PASS wen UI',rest,moved,steps,walk.steps,H(src('存档.js')),'max',err)
