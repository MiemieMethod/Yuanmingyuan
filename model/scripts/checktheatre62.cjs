// 回读离线展册每一条剖看记录、逐步脚位和立体实例。
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),crypto=require('node:crypto'),assert=require('node:assert/strict')
const root=path.resolve(process.argv[2]),here=path.join(root,'三园戏台'),a=path.join(root,'..',path.basename(root).replace('guide','audit'))
const H=b=>crypto.createHash('sha256').update(b).digest('hex')
const read=p=>fs.readFileSync(p,'utf8')
const buf=fs.readFileSync(path.join(here,'底本.js')),hash=H(buf)
const ctx=vm.createContext({})
const D=JSON.parse(JSON.stringify(vm.runInContext(String(buf)+'; playhouseData',ctx,{timeout:4500})))
const html=read(path.join(root,'三园戏台.html'))
assert(html.includes('台前台后')&&html.includes('立体剖看')&&!html.toLowerCase().includes('https://'))
for(let f of ['导览.js','立体.js']){
 const src=read(path.join(here,f))
 new vm.Script(src)
 assert(!/https?:|XMLHttpRequest|fetch\(/.test(src))

}
assert.equal(D.book.stops.length,28);assert.equal(D.papers.length,23);assert.equal(D.views.length,36)
assert.equal(Object.keys(D.rooms).length,10)
const names=new Set()
let count=0,items=0
for(const [f,h]of Object.entries(D.checks))assert.equal(H(fs.readFileSync(path.join(here,f))),h)
for(const q of D.views){
 assert(!names.has(q.key));names.add(q.key)
 assert(q.variants.includes('java'))
 for(const z of q.variants){count++;assert(D.checks['景/'+q.key+'-'+z+'.webp'])}
}

for(const p of D.papers){
 assert(names.has(p.pair))
 assert.equal(p.sha256,D.checks['据/'+p.file])
 if(p.points)for(const [x,y]of p.points)assert(x>=0&&y>=0&&x<p.readSize[0]&&y<p.readSize[1])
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
 assert.deepEqual(sizes,r.levels)
 if(['gear','shaft','whole'].includes(name))assert.equal(r.parts,282)
 if(name==='shaft'){
  assert.deepEqual(r.source.upper,[80,88])
  assert.deepEqual(r.source.spans,[8,8])
  assert.equal(r.source.low,71)
 }
}
assert.equal(count,85)
assert.equal(Object.keys(D.checks).length,108)
assert.equal(D.motion.ticks,455);assert.equal(D.motion.parts,282)
assert.deepEqual(D.motion.groups,D.rooms.gear.levels)
assert.equal(D.motion.chair.length,D.chair.clock.length+1)
assert.equal(D.chair.clock.reduce((s,[y,d,p])=>s+d+p,25),455)
assert.equal(D.chair.clock.length,56)
for(const [i,[y,d,p]] of D.chair.clock.entries()){
 const [bottom,top,rope]=D.motion.chair[i+1]
 assert(Math.abs(bottom[1]-y)<1e-5)
 assert(bottom[1]>=71.05&&top[1]<89&&rope>.68)
 assert.equal(d,6)
}
assert.equal(D.chair.clock.at(-1)[0],D.chair.high)
assert.equal(Math.min(...D.chair.clock.map(t=>t[0])),D.chair.low)
for(const p of D.papers)assert(D.rooms[p.room])
const tested=JSON.parse(read(path.join(a,'walk-all.json')))
assert.equal(Object.keys(D.ways).length,16)
assert.deepEqual(D.book.paths.flat(),D.book.walks.map(a=>a[0]))
assert.deepEqual(D.book.chapters.flat().sort((a,b)=>a-b),D.book.stops.map((x,i)=>i+1))
const data=path.join(a,'..',path.basename(a).replace('audit','edition'),'圆明三园·复原游览/datapacks/three_gardens/data')
let steps=0,slices=0
for(let [num,plan]of Object.entries(D.plans)){
 const [x,y,z,X,Y,Z]=plan.source.bounds
 assert.deepEqual(Object.keys(plan.levels).map(Number),[...new Set(D.ways[num].pts.map(p=>Math.floor(p[1])))].sort((a,b)=>a-b))
 for(let [key,str]of Object.entries(plan.levels)){
  let b=Buffer.from(str,'base64')
  assert.equal(H(b),plan.shades[key])
  assert.equal(b.length,(X-x)*(Z-z))
  assert(!b.some(q=>q>=32))
  slices++
 }
 for(const [a,h,c] of D.ways[num].pts)assert(x<=a&&a<X&&y<=h&&h<Y&&z<=c&&c<Z)
}
assert.equal(Object.keys(D.plans).length,16)
for(const r of Object.values(D.ways)){
 assert.deepEqual(r.pts,tested[r.no-1].paths[0])
 assert.deepEqual([...r.pts].reverse(),tested[r.no-1].paths[1])
 for(let j of [2*r.no-1,2*r.no])assert(fs.existsSync(path.join(data,'ywalk/functions/go/'+j+'.mcfunction')))
 assert.equal(r.steps,r.pts.length-1);steps+=r.steps
}
for(const [i,s] of D.book.stops.entries()){
 let r=Object.values(D.ways).find(r=>r.no===s.route);assert.deepEqual(r.pts[s.step],s.feet)
 let img=D.views.find(t=>t.key==='s'+(i+1))
 let tp=read(path.join(data,'ymy/functions/theatre/p'+(i+1)+'.mcfunction')).split(/\r?\n/)[0]
 assert.deepEqual(tp.split(' ').slice(2).map(q=>Number(q)+0),[s.feet[0]+.5,s.feet[1],s.feet[2]+.5,s.yaw,s.pitch])
 assert.deepEqual(s.eye,img.eye);assert.deepEqual(s.aim,img.aim)
}
{
 const all=read(path.join(root,'三园漫游.html')),cut=all.split('<!-- topics -->')
 assert.equal(cut.length,2)
 for (const text of [cut[0],cut[1],read(path.join(root,'atlas.js'))]) assert.equal(text.split('三园戏台.html').length,2)
 assert(cut[0].includes('<a class="on-foot" href="三园戏台.html">'))
 assert(cut[1].includes('<a href="三园戏台.html"><img'))
 assert(cut[1].includes('id="topicList"'))
}
for(const key of ['show','stop','about'])assert(fs.existsSync(path.join(data,'ystage/functions/'+key+'.mcfunction')))
assert.equal(D.book.steps,steps)
console.log('PASS Theatre UI',items,'items',count,'views',D.papers.length,'papers',steps,'steps',slices,'plans',hash)
