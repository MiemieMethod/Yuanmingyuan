// 跑离线页面的实际装配函数，把显示用浮点顶点与 Java 原版复读时所用的角点一一对照。
'use strict'
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),crypto=require('node:crypto'),assert=require('node:assert/strict')
const root=path.resolve(process.argv[2]),n=path.basename(root).match(/\d+$/)[0],tmp=path.dirname(root)
const local=path.join(root,'大宫门'),proof=path.join(tmp,'audit'+n,'lion'),tab=path.join(tmp,'stage'+n,'tablets')
const read=p=>fs.readFileSync(p,'utf8'),get=p=>JSON.parse(read(p)),H=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')
const src=f=>path.join(local,f),audit=f=>get(path.join(proof,f+'.json')),world=path.join(tmp,'edition'+n,'圆明三园·复原游览','datapacks/three_gardens/data')
const lib=read(src('双狮.js')),main=read(path.join(root,'大宫门.html'))
for(let match of main.matchAll(/(?:href|src)="([^"]+)"/g)){let s=match[1].split('#')[0];if(s&&s!=='data:,'&&!(n==='470'&&s==='三园漫游.html'))assert(fs.existsSync(path.join(root,s)),s)}
const assets=audit('assets')
assert.equal(Object.keys(assets).length,45)
for(let [k,sha] of Object.entries(assets))assert.equal(H(path.join(root,k)),sha)
const ctx={window:{},document:{}}
vm.runInNewContext(read(src('存档.js')),ctx)
const rot=([x,y,z,w],[a,b,c])=>[(1-2*(y*y+z*z))*a+2*(x*y-z*w)*b+2*(x*z+y*w)*c,2*(x*y+z*w)*a+(1-2*(x*x+z*z))*b+2*(y*z-w*x)*c,2*(x*z-y*w)*a+2*(y*z+w*x)*b+(1-2*(x*x+y*y))*c]
const {mesh:M,spots,refs,shots,walk,cal}=structuredClone(ctx.window.lionData)
const {rows,fit,anchors,colors}=M
assert.deepEqual(M,audit('shape'))
assert.deepEqual(fit,audit('fit'))
assert.deepEqual(cal,audit('compare'))
assert.equal(M.checked,58840)
assert.equal(refs.length,12);assert.equal(shots.length,26)
assert.equal(H(src('overlay.webp')),H(path.join(proof,'east.webp')))
assert.equal(fit.parts,7355)
assert.deepEqual(fit.connected,[1,1])
assert.equal(cal.proof.length,7)
assert.equal(cal.raw-cal.count,276)
assert.equal(cal.trace.lines.length,21)
assert.equal(cal.trace.absolute,4)
assert.equal(cal.checks.length,9)
assert.equal(cal.model.error.length,13)
const testing=n==='470'
if(!testing){
 assert.equal(M.sha,audit('zip').detail.sha)
 assert.deepEqual(audit('program'),audit('playzip'))
 const t=get(path.join(proof,'../walk-all.json'))[425]
 assert.deepEqual(t.ids,[2,1])
 for(let key of ['name','note','steps','tips'])assert.deepEqual(walk[key],t[key])
 assert.deepEqual(walk.path,t.paths[0])
}
assert.equal(walk.path.length,1+walk.steps)
const spotSet=new Set(spots.map(s=>s[0]))
assert.equal(spotSet.size,10)
for(let s of refs)assert.equal(H(src(s.key+'.png')),s.hash)
for(let s of shots){
 assert(spotSet.has(s.cmd))
 assert.equal(H(src(s.key+'.webp')),H(path.join(proof,testing?'quick':'scene',s.key+'.webp')))
}
function cmd(k){
 let [ns,f]=k.split(':'),p=path.join(world,ns,'functions',f+'.mcfunction')
 assert(fs.existsSync(p),k)
 return read(p)
}
if(!testing){
 for(let k of ['ymy:lion','ymy:geo/r0002','ywalk:go/851','ywalk:go/852'])cmd(k)
 for(let [id,title,[x,y,z]]of spots){
   let info=cmd('ylion:'+id)
   assert(info.startsWith('tp @s '+(x+.5)+' '+y+' '+(z+.5)+' '))
   assert(info.includes(title))
 }
 for(let q of ['menu','s001','geo/g0001','geo/g0002','geo/g0008','geo/g0010'])assert(cmd('ymy:'+q).includes('/function ymy:lion"'))
}
const orig=get(path.join(tab,'lion.json'))
for(let k of ['anchors','colors','groups','features'])assert.deepEqual(M[k],orig[k])
const spec=read(path.join(tab,'lion-lattice.tsv')).trim().split(/\r?\n/).map(s=>s.trim().split(/\s+/))
let seenUUID=new Set(),count=0,offset=0,err=0
const display=vm.runInNewContext('(M=>{const txt=()=>{},tab="figure",rad=1;let angle=0,pitch=0,focus=[],span=6,light=0,side,layer,solo;let canvas={clientWidth:720},soft=false,buffer=null,paint=s=>{buffer=s.buf};'+lib.slice(lib.indexOf('const color='),lib.indexOf('function preparePose'))+lib.slice(lib.indexOf('let cache='),lib.indexOf('function queue('))+';return (a,g)=>{side=a;layer=g;solo=g>=0;draw();return buffer}})',{})(M)
assert.equal(rows.length,7355)
assert.equal(spec.length,7355)
for(let a=0;a<2;a++){
 const buf=display(a,-1)
 assert.equal(buf.length,fit.bodies[a].parts*14)
 let reduced=0
 for(let g=0;g<10;g++){
   let isolate=display(a,g);assert.equal(isolate.length%14,0)
   for(let k=13;k<isolate.length;k+=14)assert.equal(isolate[k],g)
   reduced+=isolate.length
 }
 assert.equal(reduced,buf.length)
 for(let j=0;j<buf.length;j+=14){
   const i=offset++,r=rows[i],v=Array.from(buf.slice(j,j+14))
   const [id,mat,x,y,z,yaw,...t]=spec[i]
   assert.deepEqual(r.slice(0,3),orig.rows[i].slice(0,3))
   assert.equal(r[0],a);assert.equal(r.length,13)
   assert.equal(mat,'minecraft:'+colors[r[2]][0])
   assert.deepEqual([+x,+y,+z],anchors[a])
   assert(t.length===24 && v.every(Number.isFinite) && !seenUUID.has(id) && +yaw===0)
   seenUUID.add(id)
   const q=v.slice(6,10)
   assert(Math.abs(Math.hypot(...q)-1)<1e-6)
   for(let c=0;c<8;c++){
     let point=rot(q,[0,1,2].map(k=>v[k+3]*((c>>k)&1?1:-1)))
     for(let k=0;k<3;k++)err=Math.max(err,Math.abs(point[k]+v[k]-Number(t[c*3+k])))
     count++
   }
 }
}
assert.equal(count,58840);assert.equal(offset,7355);assert(err<.000002)
console.log('PASS lions UI',count,err,walk.steps,H(src('存档.js')))
