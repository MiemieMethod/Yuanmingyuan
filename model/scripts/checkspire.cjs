function testPage(html,code,data,capture){
 const ids={},seen=new Set()
 const must=(q,m='')=>{if(!q)throw Error('check '+m)}
 class Item{
  constructor(t){this.tagName=t.toUpperCase();this.children=[];this.attrs={};this.style={setProperty(k,v){this[k]=v}};this.dataSet={};this.dataset={};this.classes=new Set;this.events={};this.clientHeight=410;this.clientWidth=782;this.classList={toggle:(v,k)=>k?this.classes.add(v):this.classes.delete(v),contains:v=>this.classes.has(v)}}
  appendChild(o){this.append(o);return o}
  scrollTo(){}
  get src(){return this.attrs.src}
  set src(v){this.attrs.src=v;if(!v.startsWith('双塔/'))throw Error('src '+v);seen.add(v)}
  setAttribute(k,v){this.attrs[k]=''+v}
  getAttribute(k){return this.attrs[k]}
  removeAttribute(k){delete this.attrs[k]}
  append(...v){for(let o of v)if(typeof o!=='string'){this.children.push(o);o.parent=this}}
  getBoundingClientRect(){return {left:0,top:0,bottom:410,width:782,height:410}}
  replaceChildren(){this.children=[]}
  addEventListener(k,fn){this.events[k]=fn}
  querySelectorAll(q){
   const items=[]
   for(let o of this.children){
    if(q==='[data-id]'&&o.dataset.id!=null||q==='[aria-pressed=true]'&&o.attrs['aria-pressed']==='true'||q==='[aria-pressed="true"]'&&o.attrs['aria-pressed']==='true'||o.tagName===q.toUpperCase()||q==='[data-cmd]'&&o.dataset.cmd||
      q==='main>section'&&o.tagName==='SECTION'&&o.parent.tagName==='MAIN'||q==='#sections a'&&o.tagName==='A'&&o.parent.id==='sections'||q==='#roads button'&&o.tagName==='BUTTON'&&o.parent.id==='roads'||
      q==='a[href^="#"]'&&o.hash||q==='a[href="#paper"]'&&o.hash==='#paper'||q==='dialog[open]'&&o.open)items.push(o)
    items.push(...o.querySelectorAll(q))
   }
   return items
  }
  querySelector(q){return this.querySelectorAll(q)[0]||null}
  click(){if(this.disabled)return;const e={target:this,currentTarget:this,preventDefault(){}};if(this.onclick)this.onclick(e);if(this.events.click)this.events.click(e)}
  close(){this.open=false}
  showModal(){this.open=true}
 }
 const doc=new Item('document'),stack=[doc]
 for(let t of html.matchAll(/<(\/?)([a-z0-9]+)\b([^>]*)>/ig)){
  let [,stop,name,body]=t
  if(stop){let p=stack.pop();must(p.tagName===name.toUpperCase(),'tag '+name+' vs '+p.tagName);continue}
  let item=new Item(name)
  stack.at(-1).append(item);if(body.includes('checked'))item.checked=true
  for(let u of body.matchAll(/(?:^|\s)([\w-]+)="([^"]*)"/g)){
   let [,k,val]=u
   if(k==='class')item.classes=new Set(val.split(' '))
   if(k==='id'){must(!ids[val],val);ids[val]=item}
   if(k==='href'&&val.startsWith('#'))item.hash=val
   if(k==='data-id')item.dataset.id=val
   if(k!=='src')item[k]=val
  }
  if(!body.trim().endsWith('/')&&!/^(meta|input|link|img|br|hr)$/.test(name))stack.push(item)
 }
 doc.getElementById=k=>{must(!!ids[k],'missing id '+k);return ids[k]}
 doc.createElement=k=>new Item(k);doc.createElementNS=(s,k)=>new Item(k)
 doc.documentElement=doc.children[0]
 const win={spireData:data,scrollTo(){},addEventListener(){}}
 let states=0
 let last=null,decoded=null
 const api={window:win,document:doc,location:{hash:'#shape'},requestAnimationFrame:()=>1,atob,btoa,
   basinGL:(cv,ms)=>{decoded=ms;return s=>{must(s.span>0&&Number.isFinite(s.maxY));last=s;states++}},
   setTimeout(){},clearTimeout(){},must,console}
 const checks=`
   must(page==='shape'&&D.frames.length===26)
   let steps=0
   for(side=0;side<=1;side++){
    for(let n=0;n<6;n++){
     setPose(n)
     must(doc(currentRef()).web.length===64)
     must(D.frames.some(t=>t.actual&&t.key===currentEye()))
     for(let waterKey of Object.keys(jets)){
       chooseWater(waterKey);draw(50)
       must(cam.key===(side?'e':'w'))
       for(let g=12;g<=16;g++)must(Boolean(cam.mask&(1<<g))===jets[waterKey].includes(g))
       steps++
     }
    }
    for(port=1;port<=88;port++){
     planView()
     must($('plan').querySelectorAll('g').length===88)
     must($('plan').querySelectorAll('[aria-pressed=true]').length===1)
     lookPort(false);draw(55)
     must(cam.lit===21&&portFocus===port)
     must(Math.abs(cam.focus[0]+D.mesh.sides[side].origin[0]-D.mesh.sides[side].pipes[port-1].mouth[0])<.001)
     must(Math.abs(cam.focus[2]+D.mesh.sides[side].origin[2]-D.mesh.sides[side].pipes[port-1].mouth[2])<.001)
     must(water===(port>80?'big':'small'))
    }
   }
   side=0;port=81
   for(sheet=0;sheet<=1;sheet++)for(axis of ['ew','ns']){
     ruler();must($('ruler').querySelectorAll('circle').length===4)
     must($('derive').textContent.includes(sheet&&axis==='ew'?'参考':'换算'))
     $('unmark').checked=true;ruler();must($('ruler').querySelectorAll('circle').length===0);$('unmark').checked=false
   }
   for(paperId=0;paperId<papers.length;paperId++){
     archive()
     must($('paperImage').src.endsWith('/'+papers[paperId][0]+'.webp'))
     must(D.frames.some(q=>q.key===papers[paperId][3]))
   }
   let count=0
   for(cameraId=0;cameraId<D.frames.length;cameraId++){
     let view=D.frames[cameraId]
     for(mode of view.modes){
       shots();count++
       must($('photo').src.endsWith('/'+view.key+'-'+mode+'.webp'))
       must($('visitCode').textContent===view.cmd)
     }
   }
   must(count===124&&steps===72)
   for(const k of ['walk','papers','count','scale','shape']){
     cameraId=0;paperId=0;sheet=0;show(k);must(page===k&&!$(k).hidden)
   }
 `
 const pos=code.lastIndexOf('})();')
 must(pos>0)
 vm.runInNewContext(code.slice(0,pos)+'\n'+checks+'\n})();',api,{timeout:30000})
 for(let q of seen)capture(q)
 must(last&&states===248)
 return {states,decoded,seen:seen.size}
}
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict'),crypto=require('node:crypto')
const folder=path.resolve(process.argv[2])
const read=k=>fs.readFileSync(path.join(folder,k))
const hash=k=>crypto.createHash('sha256').update(read(k)).digest('hex')
const txt=p=>read(p).toString('utf8')
const scope={window:{}}
vm.runInNewContext(txt('双塔/回读.js'),scope)
const data=scope.window.spireData,page=txt('双塔.html'),js=txt('双塔/图解.js')
for(let n of ['图解','投影','光照'])new vm.Script(txt('双塔/'+n+'.js'))
for(let s of page.matchAll(/(?:src|href)="([^"#]+)"/g))if(!s[1].startsWith('data:'))assert(read(s[1]).length)
const r=testPage(page,js,data,k=>assert.ok(read(k).length>100,k))
assert.equal(data.refs.length,16)
for(let p of data.refs)assert.equal(p.web,hash('双塔/图证/'+p.key+'.webp'))
assert.equal(data.survey.filter(t=>t.center).length,7)
assert.equal(data.survey.filter(t=>t.clear===0).length,5)
for(let s of data.mesh.sides){
 const b=Buffer.from(s.data,'base64')
 assert.equal(crypto.createHash('sha256').update(b).digest('hex'),s.sha)
 assert.equal(b.length,s.n*48)
 assert.equal(s.n,6383)
 let gs=Array(20).fill(0),ps=Array(89).fill(0)
 for(let k=0;k<b.length;k+=48){
   const f=j=>b.readFloatLE(k+4*j)
   for(let j=0;j<10;j++)assert(Number.isFinite(f(j)))
   assert(f(3)>0&&f(4)>0&&f(5)>0)
   assert(Math.abs(Math.hypot(f(6),f(7),f(8),f(9))-1)<.0001)
   const g=b[k+43],p=b.readUInt16LE(k+44)
   assert.equal(!!p,g>=10&&g<=13)
   gs[g]++;ps[p]++
 }
 assert(gs.every((v,i)=>s.groups[i]===v))
 assert.equal(gs.slice(0,17).reduce((a,b)=>a+b),4121)
 assert.equal(gs.slice(12,17).reduce((a,b)=>a+b),576)
 assert.equal(s.tiles.length,909)
 for(let p of s.pipes){
  assert.equal(ps[p.id],p.amount)
  assert.equal(p.amount,p.ring===8?33:12)
  assert(Math.abs(p.head[1]-p.mouth[1]-(p.ring===8?8.011:3.835))<.00001)
 }
}
let pixels
const body={atob,canvas:{clientWidth:376,clientHeight:384,getContext:()=>({createImageData:(w,h)=>({data:new Uint8ClampedArray(w*h*4)}),putImageData:o=>{pixels=Buffer.from(o.data)}})},ms:r.decoded}
vm.runInNewContext(txt('双塔/投影.js')+'\nthis.render=basinSoft(canvas,ms)',body)
let tests=new Set()
for(let key of ['w','e'])for(let k of [0,12,13,14,15,16,17]){
 let mask=0x1fffffff
 if(k<17)for(let i=12;i<=16;i++)if(i!==k)mask&=~(1<<i)
 body.render({key,mask,port:0,span:45,angle:.49,pitch:.29,focus:[0,13.35,0],light:.52,maxY:41,dark:false,lit:-1,flow:-1})
 assert(pixels.length>600000)
 assert(pixels.filter((v,i)=>i%4===3&&v>0).length>8500)
 tests.add(crypto.createHash('sha256').update(pixels).digest('hex'))
}
assert.equal(tests.size,14)
console.log('PASS Spires UI',r.states,176,124,16,tests.size,r.seen,hash('双塔/回读.js'))
