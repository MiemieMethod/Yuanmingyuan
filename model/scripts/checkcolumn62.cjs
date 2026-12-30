// 回读离线展册每一条剖看记录、逐步脚位和立体实例。
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),crypto=require('node:crypto'),assert=require('node:assert/strict')
const root=path.resolve(process.argv[2]),here=path.join(root,'四华表'),a=path.join(root,'..',path.basename(root).replace('guide','audit'))
const H=b=>crypto.createHash('sha256').update(b).digest('hex')
const read=p=>fs.readFileSync(p,'utf8')
const buf=fs.readFileSync(path.join(here,'底本.js')),hash=H(buf)
const ctx=vm.createContext({})
const D=JSON.parse(JSON.stringify(vm.runInContext(String(buf)+'; columnDoc',ctx,{timeout:4500})))
const html=read(path.join(root,'四华表.html'))
assert(html.includes('第 34 站')&&html.includes('第 17 景')&&!html.toLowerCase().includes('https://'))
for(let f of ['导览.js','立体.js']){
 const src=read(path.join(here,f))
 new vm.Script(src)
 assert(!/https?:|XMLHttpRequest|fetch\(/.test(src))
 for(let m of src.matchAll(/\$\('([\w-]+)'\)/g))assert(html.includes('id="'+m[1]+'"'),m[1])
}
assert.equal(D.stops.length,14);assert.equal(D.papers.length,15);assert.equal(D.views.length,24)
assert.equal(Object.keys(D.rooms).length,9)
const names=new Set()
let count=0,items=0
for(const [f,h]of Object.entries(D.checks))assert.equal(H(fs.readFileSync(path.join(here,f))),h)
for(const q of D.views){
 assert(!names.has(q.key));names.add(q.key)
 assert(q.variants.includes('java'))
 for(const z of q.variants){count++;assert(D.checks['景/'+q.key+'-'+z+'.webp'])}
}
assert.equal(count,60);assert.equal(Object.keys(D.checks).length,75)
for(const p of D.papers){
 assert(names.has(p.pair))
 assert.equal(p.sha256,D.checks['据/'+p.file])
 if(p.points)for(const [x,y]of p.points)assert(x>=0&&y>=0&&x<p.width&&y<p.height)
}
for(const [name,r]of Object.entries(D.rooms)){
 const b=Buffer.from(r.data,'base64');assert.equal(H(b),r.digest)
 assert.equal(b.length,r.n*24);items+=r.n
 let sizes={}
 for(let i=0;i<b.length;i+=24){
  let norm=0
  for(let j=0;j<3;j++)assert(b.readUInt16LE(i+6+j*2)>0)
  for(let j=0;j<4;j++)norm+=(b.readInt16LE(i+12+j*2)/32000)**2
  assert(Math.abs(1-norm)<.00012)
  const z=b[i+23]
  sizes[z]=(sizes[z]||0)+1
 }
 assert.deepEqual(sizes,r.layers)
 if(name.length===2){assert.equal(r.n,1135);assert.equal(Object.keys(sizes).length,10)}
 if(name==='east'||name==='west'){assert.equal(r.source.red,23);assert.equal(r.source.outerPosts,8);assert.equal(r.source.opening,3);assert.equal(r.source.steps,5)}
}
const tested=JSON.parse(read(path.join(a,'walk-all.json')))
let steps=0
for(const r of D.paths){
 assert.deepEqual(r.pts,tested[r.no-1].paths[0])
 assert.deepEqual([...r.pts].reverse(),tested[r.no-1].paths[1])
 assert.equal(r.steps,r.pts.length-1);steps+=r.steps
}
for(const [i,s] of D.stops.entries()){
 let r=D.paths.find(r=>r.no===s.route);assert.deepEqual(r.pts[s.step],s.feet)
 let img=D.views.find(t=>t.key==='s'+(i+1))
 assert.deepEqual(s.eye,img.eye);assert.deepEqual(s.aim,img.aim)
}
{
 const all=read(path.join(root,'三园漫游.html')),cut=all.split('<!-- topics -->')
 assert.equal(cut.length,2)
 for (const text of [cut[0],cut[1],read(path.join(root,'atlas.js'))]) assert.equal(text.split('四华表.html').length,2)
 assert(cut[0].includes('<a class="on-foot" href="四华表.html">'))
 assert(cut[1].includes('<a href="四华表.html"><img'))
 assert(cut[1].includes('id="topicList"'))
}
console.log('PASS Anyou UI',items,'items',count,'views',D.papers.length,'papers',steps,'steps',hash)
