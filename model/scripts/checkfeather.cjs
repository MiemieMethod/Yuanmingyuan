// 用离线导览实际执行的插值函数逐个角点和存档解码值核对。
'use strict'
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),crypto=require('node:crypto'),assert=require('node:assert/strict')
const root=path.resolve(process.argv[2]),n=path.basename(root).match(/\d+$/)[0],tmp=path.dirname(root)
const local=path.join(root,'水木明瑟'),proof=path.join(tmp,'audit'+n,'fan')
const read=p=>fs.readFileSync(p,'utf8'),get=p=>JSON.parse(read(p)),H=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')
const src=f=>path.join(local,f),audit=f=>get(path.join(proof,f+'.json')),world=path.join(tmp,'edition'+n,'圆明三园·复原游览','datapacks/three_gardens/data')
const lib=read(src('观扇.js')),main=read(path.join(root,'水木明瑟.html'))
for(let match of main.matchAll(/(?:href|src)="([^"]+)"/g)){let s=match[1].split('#')[0];if(s&&s!=='data:,')assert(fs.existsSync(path.join(root,s)),s)}
const assets=audit('assets')
assert.equal(Object.keys(assets).length,32)
for(let [k,sha] of Object.entries(assets))assert.equal(H(path.join(root,k)),sha)
const sandbox={window:{},document:{}}
vm.runInNewContext(read(src('存档.js')),sandbox)
const data=structuredClone(sandbox.window.featherData)
const {model,refs,shots,walk}=data
assert.deepEqual(model,audit('shape'))
assert.deepEqual(model.program,audit('playzip'))
assert.equal(refs.length,10);assert.equal(shots.length,16)
for(let a of refs)assert.equal(H(src(a.key+'.webp')),a.hash)
function cmd(k){
 let [ns,f]=k.split(':')
 assert(fs.existsSync(path.join(world,ns,'functions',f+'.mcfunction')),k)
}
let ids=new Set()
for(let a of shots){
 assert(!ids.has(a.key));ids.add(a.key)
 assert.equal(H(src(a.key+'.webp')),H(path.join(proof,'scene',a.key+'.webp')))
 assert(fs.existsSync(path.join(root,'地物',String(a.geo).padStart(4,'0')+'.webp')))
 cmd(a.cmd)
}
for(let [_,k] of lib.slice(lib.indexOf('const commands='),lib.indexOf('for(const [label,code]')).matchAll(/'((?:ymy|yfan|ywalk):[\w/]+)'/g))cmd(k)
const r=get(path.join(proof,'../walk-all.json'))[342]
assert.deepEqual(walk.tips,r.tips);assert.equal(walk.steps,r.steps);assert(main.includes(walk.steps+' 步'))
vm.runInNewContext(lib.slice(0,lib.indexOf('const state='))+'\nwindow.pose=pose;window.parts=parts;})();',sandbox)
let {rows,frames}=model,{pose,parts}=sandbox.window
assert.equal(data.measures.length,7)
assert.deepEqual(data.measures,audit('measurements'))
for(const m of data.measures){
 assert(roomsOK(m))
 function roomsOK(m){return refs.some(a=>a.key===m.ref)&&ids.has(m.pic)&&m.stand>=1&&m.stand<=5}
 assert(Math.abs(m.px*2.0352/800-m.units)<.000001)
 assert(Math.abs(m.size-m.units-m.delta)<.000001)
}
assert.equal(parts.length,5)
for(let a of parts){
 assert(ids.has(a[3])&&refs.some(k=>k.key===a[4]))
 cmd('yfan:look/'+a[5])
}
assert.equal(rows.length,314);assert.equal(frames.length,24)
assert.deepEqual([0,1,2].map(z=>rows.filter(a=>a[12]===z).length),[80,226,8])
const rot=([x,y,z,w],[a,b,c])=>[(1-2*(y*y+z*z))*a+2*(x*y-z*w)*b+2*(x*z+y*w)*c,2*(x*y+z*w)*a+(1-2*(x*x+z*z))*b+2*(y*z-w*x)*c,2*(x*z-y*w)*a+2*(x*w+y*z)*b+(1-2*(x*x+y*y))*c]
let loss=0,ncorners=0,cont=0,last=pose(-1)
for(let j=0;j<=360;j++){
 const v=pose(j)
 assert.equal(v.length,314*14);assert(v.every(Number.isFinite))
 let f=frames[j/15%24],k=0
 for(let i=0;i<314;i++){
  const a=rows[i],t=14*i,b=Array.from(v.subarray(t,t+14)),q=b.slice(6,10)
  assert(Math.abs(Math.hypot(...q)-1)<2e-7)
  assert.equal(b[13],a[0])
  for(let d=0;d<3;d++){
   let diff=Math.abs(v[t+d]-last[t+d]);cont=Math.max(diff,cont);assert(diff<.03)
   if(!a[12])assert.equal(diff,0)
  }
  if(!f||j===360)continue
  const T=a[12]?f.slice(k,k+3):a.slice(2,5),Q=a[12]?f.slice(k+3,k+7):a.slice(8,12)
  if(a[12])k+=7
  for(let c=0;c<8;c++){
   const P=rot(Q,a.slice(5,8).map((s,d)=>c>>d&1?s:0)),U=rot(q,b.slice(3,6).map((s,d)=>c>>d&1?s:-s))
   for(let d=0;d<3;d++)loss=Math.max(loss,Math.abs(T[d]+P[d]-b[d]-U[d]))
   ncorners++
  }
 }
 if(f&&j!==360)assert.equal(k,f.length)
 last=v
}
assert.equal(ncorners,60288);assert(loss<.000002)
assert.deepEqual(Array.from(pose(0)),Array.from(last))
console.log('PASS feather UI',rows.length,frames.length,ncorners,shots.length,refs.length,walk.steps,H(src('存档.js')),'err',loss,'step',cont)
