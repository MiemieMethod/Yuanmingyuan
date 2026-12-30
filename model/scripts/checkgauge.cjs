// 校对离线图版、两个存档的取样、脚位、菜单和量线坐标。
'use strict'
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),crypto=require('node:crypto'),assert=require('node:assert/strict')
const root=path.resolve(process.argv[2]),n=path.basename(root).match(/\d+$/)[0],tmp=path.dirname(root)
const study=path.basename(root).startsWith('inspect'),local=path.join(root,'戏场复尺')
const read=p=>fs.readFileSync(p,'utf8'),get=p=>JSON.parse(read(p)),H=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')
const src=f=>path.join(local,f),audit=f=>get(path.join(tmp,'audit'+n,f+'.json')),world=path.join(tmp,'edition'+n,'圆明三园·复原游览','datapacks/three_gardens/data')
const html=read(path.join(root,'戏场复尺.html')),code=read(src('图版.js'))
const D=JSON.parse(read(src('核尺.js')).slice('const GAUGE='.length).trim().slice(0,-1))
assert.equal(Object.keys(D.assets).length,32)
for(const [f,[w,h,hash]]of Object.entries(D.assets)){
 assert(!f.includes('..')&&f.endsWith('.webp')&&w>100&&h>100)
 assert.equal(H(src(f)),hash)
}
const g=audit('gauge/zip'),stops=audit('theatre/stops-zip').stops,walk=audit('walk-all')
assert.deepEqual(g,audit('gauge/world'))
assert.equal(D.prev,'70e4aabad2c4826dabbb4b6025a8e9008f60a51cd1d9c9356fc3cf53c7848969')
assert.equal(g.points,35);assert.equal(g.cells,432586);assert.equal(g.steps,457)
const line=(ns,name)=>read(path.join(world,ns,'functions',name+'.mcfunction'))
assert(line('ymy','menu').includes('/function ymy:measure'))
assert(line('ymy','theatre').includes('/function ymy:measure'))
let tested=0,visits=0
for(const [i,a]of D.areas.entries()){
 assert.deepEqual(a.read,g.areas[i].read)
 assert.equal(a.oldHash,a.before.source.sha256)
 assert.equal(a.distance,[6,16,34][i]);assert.equal(a.distance,a.z[1]-a.z[0])
 assert.equal(a.distance+a.moved,[11,28,42][i])
 assert.equal(a.old[1]-a.old[0],a.distance+a.moved)
 assert.equal(a.key,'abc'[i])
 let [x0,y,z0,x1,Y,z1]=a.bounds
 const menu=line('ymy','measure/'+a.key)
 assert(menu.includes(a.name))
 for(const ref of a.view){
   assert(menu.includes('/function ymy:theatre/p'+ref))
   assert.deepEqual(stops[ref-1],a.views[a.view.indexOf(ref)])
   assert(fs.existsSync(src('s'+ref+'-java.webp')))
   visits++
 }
 for(const d of [2*a.walk-1,2*a.walk]){
   assert(menu.includes('/function ywalk:go/'+d));assert(line('ywalk','go/'+d).length>16)
 }
 for(const key of ['before','read']){
   const rec=a[key];assert.deepEqual(a.bounds,rec.source.bounds)
   for(let floor of [rec.floor,rec.body]){
     assert.equal(floor.length,z1-z0)
     assert(floor.every(t=>t.length===x1-x0&&/^[0-7]+$/.test(t)))
   }
   for(const [x,t,z,mat] of rec.pins){
     assert(x0<=x&&x<x1&&y<=t&&t<Y&&z0<=z&&z<z1)
     if(mat==='stripped_mangrove_log')assert.equal(rec.body[z-z0][x-x0],'6')
     tested++
   }
 }
 assert.deepEqual(a.track.path,walk[a.walk-1].paths[0])
 assert.deepEqual(a.track.path.slice().reverse(),walk[a.walk-1].paths[1])
 for(const [x,t,z]of a.track.path)assert(x>=x0&&x<x1&&t>=y&&t<Y&&z>=z0&&z<z1,[x,t,z].join('/'))
 for(let j=0;j<2;j++)for(let k=0;k<2;k++){
   const nm=a.key+'-'+j+'-'+k+'.webp'
   assert.equal(H(src(nm)),H(path.join(tmp,'audit'+n,'gauge',nm)))
 }
}
assert.equal(tested,70);assert.equal(visits,6)
for(const c of D.readings){
 let avg=c.oppositePillars.reduce((t,[a,b])=>t+Math.abs(b-a),0)/c.oppositePillars.length
 let value=avg*c.units/Math.abs(c.reference[1]-c.reference[0])
 assert(Math.abs(value-c.blocks)<.001)
}
const elements={},listeners={},item=k=>elements[k]??={id:k,style:{},setAttribute(n,v){this[n]=v},addEventListener(){},getBoundingClientRect(){return{width:768,height:540}},showModal(){},close(){}}
const context=vm.createContext({GAUGE:D,location:{hash:'#a/cut'},window:{addEventListener(k,fn){listeners[k]=fn}},document:{getElementById:item},clearTimeout(){},clearInterval(){},setInterval(){return 1},setTimeout(){},navigator:{clipboard:{writeText(){}}}})
item('split').value='462'
vm.runInContext(code.replace('let showLines=true;','globalThis.figures=papers;let showLines=true;'),context)
let diagrams=0
for(const [i,a]of D.areas.entries()){
 for(const mode of ['cut','map','paper']){
  context.location.hash='#'+a.key+'/'+mode;listeners.hashchange()
  assert.equal(item('name').textContent,a.name)
  if(mode==='cut'){
    item('was').onclick();assert.equal(item('split').value,1000)
    item('is').onclick();assert.equal(item('split').value,0)
    item('both').onclick();assert.equal(item('split').value,462)
    for(const k of ['roof','floor']){item(k).onclick();assert(fs.existsSync(path.join(root,item('now').src)))}
  }
  if(mode==='map'){
    for(const k of ['prior','lo','actual','hi','pins','pins']){item(k).onclick();assert(!item('plot').innerHTML.includes('NaN'))}
    item('trace').onclick()
    assert.equal(item('travel').hidden,false)
    for(let r=0;r<2;r++){
      for(let q=0;q<=a.steps;q++){
        item('track').value=q;item('track').oninput()
        let x=a.track.path[r?a.steps-q:q]
        assert.equal(item('at').textContent,'X '+x[0]+'　Y '+x[1]+'　Z '+x[2])
      }
      item('reverse').onclick()
    }
  }
  if(mode==='paper'){
    for(const [j,plate]of context.figures[i].entries()){
      item('sheet').onchange({target:{value:String(j)}})
      const [w,h]=D.assets[plate[0]+'.webp']
      for(const [x,y,X,Y]of plate[3])assert(x>=0&&x<w&&y>=0&&y<h&&X>=0&&X<w&&Y>=0&&Y<h)
      if(plate[6])assert(D.assets[plate[6]])
      item('plus').onclick();item('reset').onclick()
      assert(!item('paper').innerHTML.includes('NaN'));diagrams++
    }
  }
 }
}
assert.equal(diagrams,13)
assert(html.includes('戏场复尺/图版.js')&&html.includes('戏场复尺/核尺.js'))
if(!study){
 for(const p of ['三园漫游.html','三园戏台.html','atlas.js'])assert(read(path.join(root,p)).includes('戏场复尺.html'))
 for(const p of ['三园步行.html','资料回查.html'])assert(fs.existsSync(path.join(root,p)))
}
console.log('PASS Gauge UI',tested,diagrams,visits,D.steps*2,H(src('核尺.js')))
