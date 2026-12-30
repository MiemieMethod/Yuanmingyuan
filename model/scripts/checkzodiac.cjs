// 从完成的导览中验回三维块、座像、动线、图证与游戏函数。
'use strict'
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),crypto=require('node:crypto'),assert=require('node:assert/strict')
const root=path.resolve(process.argv[2]),here=path.join(root,'海晏堂水钟'),n=path.basename(root).slice(5)
const adj=path.dirname(root),audit=path.join(adj,'audit'+n),stage=path.join(adj,'stage'+n)
const world=path.join(adj,'edition'+n,'圆明三园·复原游览','datapacks','three_gardens','data')
const H=b=>crypto.createHash('sha256').update(b).digest('hex'),read=p=>fs.readFileSync(p,'utf8'),json=f=>JSON.parse(read(f))
const get=s=>json(path.join(audit,'zodiac',s+'.json'))
let raw=read(path.join(here,'数据.js')),hash=H(raw)
assert(raw.startsWith('const haiData=')&&raw.trimEnd().endsWith(';'))
let d=JSON.parse(raw.trimEnd().slice('const haiData='.length,-1)),f=d.facts
for(const [entry,name]of [['facts','features'],['fit','fit'],['world','zip'],['assets','assets'],['show','show-zip'],['views','views']])assert.deepEqual(d[entry],get(name))
assert.deepEqual(d.world,get('world'));assert.deepEqual(d.show,get('show'))
let html=read(path.join(root,'海晏堂水钟.html'))
for(let key of ['十二座像','水钟推演','池畔观景','查图校尺','资料回查','三园漫游','三园步行'])assert(html.includes(key))
for(let p of ['导览.js','立体.js','兼容.js']){
 const s=read(path.join(here,p));new vm.Script(s)
 assert(!/https?:|XMLHttpRequest|fetch\(/.test(s));assert(html.includes('海晏堂水钟/'+p))
}
for(let k of ['三园漫游.html','atlas.js'])assert(read(path.join(root,k)).includes('海晏堂水钟.html'))
assert.equal(Object.keys(d.assets).length,90)
for(let [k,[w,h,sha]]of Object.entries(d.assets)){
 assert(w>=600&&h>=400&&H(fs.readFileSync(path.join(here,k)))===sha,k)
}
assert.equal(d.plates.length,18);assert.equal(f.figures.length,12);assert.equal(d.show.timeline.length,160)
assert.equal(d.fit.anchored,5394);assert.equal(d.fit.rows,5394);assert.equal(d.mesh.corners,43736)
const seats='鼠牛虎兔龙蛇马羊猴鸡狗猪',branches='子丑寅卯辰巳午未申酉戌亥',g=json(path.join(stage,'tablets','zodiac.json'))
let dec=0,groups={},angles=0,all=0
for(const [key,v]of Object.entries(d.mesh.packets)){
 const buf=Buffer.from(v.data,'base64')
 assert.equal(buf.length,v.n*48);assert.equal(v.stride,48);assert.equal(H(buf),v.sha)
 let systems=new Set()
 for(let i=0;i<v.n;i++){
  const p=i*48,code=buf[p+43],arr=Array.from({length:10},(_,j)=>buf.readFloatLE(p+j*4))
  assert(arr.slice(0,3).every(v=>Math.abs(v)<32))
  assert(arr.slice(3,6).every(v=>v>.00001&&v<4))
  assert(Math.abs(Math.hypot(...arr.slice(6))-1)<1e-6)
  const k=code>>4
  if(key==='west'){
   if(code<192){assert.deepEqual(g.rows[i].slice(0,2),[k,code&15]);all++}
   else if(code>=210){assert(code<=221);let t=buf.readFloatLE(p+44);assert(t>=0&&t<=1);angles++}
   else assert([200,201].includes(code))
  }else{assert.equal(k,+key);assert((code&15)<9);systems.add(code&15)}
 }
 if(key!=='west')assert(systems.size>=7)
 dec+=v.n
}
assert.equal(all,5467);assert.equal(angles,576)
function program(ns,key){return read(path.join(world,ns,'functions',key+'.mcfunction'))}
for(let s of ['seats','hide','ink','stop','cycle','noon','done'])program('yzodiac',s)
for(let s of ['menu','zodiac','geo/g0788'])program('ymy',s)
for(let s of ['go/603','go/604','stop'])program('ywalk',s)
for(let i=0;i<12;i++){
 let r=d.slots[i],k=String(i+1).padStart(2,'0'),v=d.show.views[i]
 assert(r.name===seats[i]&&r.branch===branches[i]&&r.indexFromAxis===1+(i>>1))
 assert(r.row===(i%2?'北':'南')&&r.plate===(i%2?'N':'S'))
 const offset=i%2?[1790,2860]:[4640,2850]
 for(let mark of ['eye','plinthCorner','panel']){
   const [x,y]=r.marks[mark];assert.deepEqual([x+offset[0],y+offset[1]],r.platePx[mark]);assert(x>0&&y>0)
 }
 let t=program('yzodiac','look/'+k).split(/\r?\n/)[0].split(' ').slice(2).map(Number)
 assert.deepEqual(t,[...v.foot,v.yaw,v.pitch])
 let pts=program('ymy','zodiac/h'+k).split(/\r?\n/).filter(l=>l.includes('minecraft:dust')).map(l=>l.split('minecraft:dust ')[1].split(' ').slice(4,7).map(Number))
 assert.deepEqual(pts,d.mesh.rays[i]);assert.equal(pts.length,d.show.counts[i])
 assert(d.fit.arcs[i].collisions.length===0)
 for(let m of ['length','height']){
  const cm=r.measuredCm[m]
  if(cm!=null)assert(Math.abs(cm-f.figures[i][m==='height'?'height':'depth']*50)<.00001)
 }
}
assert.equal(d.show.ticks,640);assert.equal(d.show.staticPieces,73)
assert.equal(d.fit.dimensions.length,10);assert.equal(d.slots.filter(r=>r.measuredCm.height).length,7)
for(let j=0;j<d.show.timeline.length;j++){
 const [p,t,l]=d.show.timeline[j]
 assert.equal(j*4,t);assert(program('yzodiac',p).includes('schedule function yzodiac:'+(d.show.timeline[j+1]?.[0]||'done')+' 4t replace'))
 assert(program('yzodiac','clear').includes('schedule clear yzodiac:'+p))
}
assert.deepEqual(d.way.points,json(path.join(audit,'walk-all.json'))[301].paths[0])
console.log('PASS Haiyan UI',dec,'instances',all,'displays',angles,'arcs',90,'views',18,'sources',d.way.steps,'steps',hash)
