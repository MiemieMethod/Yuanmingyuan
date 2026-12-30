// File-only regression for the delivered guide.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict')
const root=process.argv[2],at=f=>path.join(root,f),txt=f=>fs.readFileSync(at(f),'utf8')
const html=txt('双鹤斋七额.html'),[ui,logic]=html.split('<script>')
assert(!html.includes('fetch(')&&!html.includes('__CRANE__')&&!html.includes('__LOGIC__'))
for(const s of ['三园漫游.html','atlas.js'])assert(txt(s).includes('双鹤斋七额.html'))
function file(f){
 if(f==='data:,')return
 if(f.startsWith('file:')){assert(f.startsWith('file:///'));return}
 assert(!f.includes('..')&&fs.existsSync(at(f.split('#')[0])),f)
}
for(const p of ui.matchAll(/(?:src|href)="([^"]+)"/g))file(p[1])
const el=new Map
for(const q of ui.matchAll(/\bid="([^"]+)"/g)){
 const id=q[1],attrs={}
 assert(!el.has(id),id)
 el.set(id,{id,style:{},textContent:'',innerHTML:'',value:id==='split'?'44':'',setAttribute:(k,v)=>attrs[k]=v,getAttribute:k=>attrs[k],hidden:false})
}
const get=k=>{assert(el.has(k),k);return el.get(k)}
let out=''
const ctx={document:{getElementById:get},window:{scrollTo:()=>{}},navigator:{clipboard:{writeText:async s=>{out=s}}},setTimeout:f=>f()}
vm.createContext(ctx)
vm.runInContext(logic.split('</script>')[0]+'\nthis.ans={data,state}',ctx)
const {state,data}=ctx.ans
const action=(el,k)=>get(el).onclick({target:{closest:()=>({dataset:{k:String(k)}})}})
const set=(id,k,evt='onchange')=>get(id)[evt]({target:{value:String(k)}})
const click=id=>get(id).onclick()
const tab=k=>{click('tab'+k);for(let i=0;i<4;i++)assert.equal(get('panel'+i).hidden,k!==i)}
for(const d of data.plates){
 for(const id of ['planPins','selection','sourceButtons']){
  action(id,d.no)
  for(const mode of ['light','dark']){
   click(mode)
   assert.equal(get('tablet').textContent,d.text)
   assert.equal(get('dest').textContent,d.cmd)
   assert.equal(get('facade').src,'双鹤斋/'+d.no+(mode==='light'?'日':'暮')+'.webp')
   file(get('faceLink').href);file(get('entry').href);file(get('actual').src)
   assert.equal(get('facade').src,get('faceLink').href)
   click('copy0');assert.equal(out,d.cmd)
  }
 }
 click('later');click('earlier');assert.equal(state.id,d.no)
}
tab(1)
let count=0
for(const t of data.routes){
 set('route',t.no)
 for(const rev of [0,1]){
  if(rev)click('backway')
  const pts=data.stops.filter(q=>q.route===t.no)
  if(rev)pts.reverse()
  pts.forEach((s,i)=>{
   set('scrub',i,'oninput')
   assert.equal(get('stepName').textContent,s.name)
   assert.equal(get('stepImg').src,'双鹤斋/'+s.name+'.webp')
   file(get('stepLink').href);file(get('stepMap').href)
   const [x,y,z]=t.paths[0][s.step],k=rev?t.steps-s.step:s.step
   assert(get('stepTag').textContent.includes('第 '+k+' 步'))
   click('copy1');assert.equal(out,'/tp @s '+[x+.5,y,z+.5,s.yaw,s.pitch].join(' '))
   click('copy2');assert.equal(out,'/function ywalk:go/'+(2*t.no+rev-1))
   assert.equal(get('stepMap').href,'三园步行.html#'+t.no+(rev?'-back':''))
   assert.equal(get('prev').disabled,i===0);assert.equal(get('next').disabled,i===pts.length-1)
   action('plan',i);assert.equal(state.stop,i);action('stops',i);assert.equal(state.stop,i)
   assert(get('soil').innerHTML.includes('polyline')&&get('plan').innerHTML.includes('polyline'))
   count++
  })
 }
}
assert.equal(count,50)
tab(2)
for(const mode of ['air','bank']){
 click(mode)
 for(const id of ['before','after'])file(get(id).src)
 for(const v of [12,55,79,0,100]){set('split',v,'oninput');assert.equal(get('seam').style.left,v+'%')}
 click('old');assert.equal(get('split').value,'100');click('new');assert.equal(get('split').value,'0')
}
let pairs=0
for(const [key,m] of Object.entries(data.models)){
 set('model',key);assert(!m.anchors.includes(455)&&!m.anchors.includes(456))
 for(const k in data.points){
  set('point',k)
  const [x,y]=m.fit[k],[a,b]=data.now[k]
  assert(get('residual').textContent.includes(Math.hypot(a-x,b-y).toFixed(2)+' 格'))
  for(const p of ['ground','paper']){
   action(p,k)
   assert(state.zoom)
   assert(get(p).innerHTML.includes('data-k="'+k+'"'))
   const box=get(p).getAttribute('viewBox').split(' ').map(Number)
   assert.equal(box.length,4);assert(box.every(Number.isFinite))
   const [u,v]=p==='ground'?[a-2005.5,b-446.5]:data.points[k]
   assert(box[0]<=u&&box[0]+box[2]>=u&&box[1]<=v&&box[1]+box[3]>=v)
   for(const link of get(p).innerHTML.matchAll(/href="([^"]+)"/g))file(link[1])
   click('zoom');assert(!state.zoom)
  }
  pairs++
 }
}
assert.equal(pairs,102)
tab(3);click('contrast');assert.equal(get('note').className,'raw')
for(const p of get('sources').innerHTML.matchAll(/href="([^"]+)"/g))file(p[1])
assert.equal(fs.readdirSync(at('双鹤斋')).length,53)
console.log('PASS Crane UI',data.plates.length,'plates',count,'directions',pairs,'positions',data.routes.length,'tracks',el.size,'elements')
