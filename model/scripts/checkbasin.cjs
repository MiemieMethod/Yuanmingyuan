function testPage(html,code,data,capture){
 const ids={},seen=new Set()
 const must=(q,m='')=>{if(!q)throw Error('check '+m)}
 class Item{
  constructor(t){this.tagName=t.toUpperCase();this.children=[];this.attrs={};this.style={setProperty(k,v){this[k]=v}};this.dataSet={};this.dataset={};this.classes=new Set;this.events={};this.clientHeight=410;this.clientWidth=782;this.classList={toggle:(v,k)=>k?this.classes.add(v):this.classes.delete(v),contains:v=>this.classes.has(v)}}
  get src(){return this.attrs.src}
  set src(v){this.attrs.src=v;if(!v.startsWith('谐奇趣/'))throw Error('src '+v);seen.add(v)}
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
    if(o.tagName===q.toUpperCase()||q==='[data-cmd]'&&o.dataset.cmd||
      q==='main>.view'&&o.classes.has('view')||q==='#tabs a'&&o.tagName==='A'&&o.parent.id==='tabs'||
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
  stack.at(-1).append(item)
  for(let u of body.matchAll(/(?:^|\s)([\w-]+)="([^"]*)"/g)){
   let [,k,val]=u
   if(k==='class')item.classes=new Set(val.split(' '))
   if(k==='id'){must(!ids[val],val);ids[val]=item}
   if(k==='href'&&val.startsWith('#'))item.hash=val
   if(k==='data-cmd')item.dataset.cmd=val
   if(k!=='src')item[k]=val
  }
  if(!body.trim().endsWith('/')&&!/^(meta|input|link|img|br|hr)$/.test(name))stack.push(item)
 }
 doc.getElementById=k=>{must(!!ids[k],'missing id '+k);return ids[k]}
 doc.createElement=k=>new Item(k);doc.createElementNS=(s,k)=>new Item(k)
 const win={basinData:data,scrollTo(){},addEventListener(){}}
 let states=0
 const api={window:win,document:doc,location:{hash:'',search:''},history:{pushState(){}},requestAnimationFrame:()=>333,performance:{now:()=>123},basinGL:(cv,ms)=>s=>{must(s.span>0&&Number.isFinite(s.maxY),'range');states++},setInterval:()=>123,clearInterval(){},capture,must}
 const checks=`
  const findButtons=k=>all('button',$(k))
  const activate=(k,i)=>findButtons(k)[i].click()
  must(!isNaN(D.scene.mesh.south.n)&&!isNaN(D.scene.mesh.north.n),'mesh')
  must(all('#tabs a').length===5,'tabs')
  let parts=0,places=0,drawn=0
  for(let key of ['south','north']){
   basin(key)
   for(let j=0;j<spec[key].poses.length;j++){
    activate('snap',j);draw()
    for(let id of ['night','wet','base','flow','closer','farther']){$(id).click();draw();$(id).click();draw()}
   }
   for(let g of spec[key].groups){
    piece(g);must(show===g&&(state.mask&(1<<g))!==0,'layer '+g)
    must(!/undefined|NaN/.test($('counts').textContent)&&$('partText').textContent,'part')
    $('isolate').click();must(state.mask===(1<<g),'isolation');draw()
    $('cut').value=25;$('cut').oninput();draw();$('cut').value=100;$('cut').oninput()
    $('isolate').click();piece(-1);parts++
   }
   $('reset').click();$('checkImage').click();must(tab==='evidence')
   $('toMesh').click();must(tab==='model'&&state.key===key,'switch')
  }
  go('evidence')
  for(let i=0;i<3;i++){
   activate('alignTabs',i);must(refIdx===i)
   must(!/undefined|NaN/.test($('srcCap').textContent+$('alignNote').textContent),'captions')
   for(let k=0;k<D.align[i].points.length;k++){activate('cal',k);must($('marks').children.length>=D.align[i].points.length,'point '+k)}
   $('reveal').click();$('opacity').value=76;$('opacity').oninput();$('reveal').click()
   $('evidence').querySelector('a[href="#paper"]').click()
   must(D.align[i].key===D.refs[paperIdx].key,'paired evidence')
  }
  for(let i=0;i<D.refs.length;i++){
   go('paper');activate('paperItems',i);must(paperIdx===i);$('paperLook').click();must(tab==='album'||tab==='evidence','jump')
   go('paper');$('paperPair').click();must(paperIdx!==i&&!!D.refs[paperIdx],'pair')
  }
  for(let i=0;i<D.frames.length;i++){
   go('album');viewFrame(i);for(let m=0;m<4;m++){activate('modes',m);must(sceneIdx===i&&sceneMode===m);must($('plainPhoto').hidden===(m!==3));drawn++}
   $('prevScene').click();$('nextScene').click();must(sceneIdx===i)
  }
  for(let j=0;j<4;j++){activate('abTabs',j);must(valid.length>=1,'filter '+j)}
  go('trail')
  for(let j=0;j<2;j++){
   walkDraw(j)
   for(let d=0;d<2;d++){
    for(let i=0;i<=routes[j].steps;i++){
     walkTo(i);must(progress===i,'walk')
     let xyz=routes[j].path[d?routes[j].steps-i:i]
     must(seq[i].every((u,k)=>u===xyz[k]),'position')
     for(let t=0;t<2;t++)must(!tracks[t][0].attrs.transform.includes('NaN'),'digits')
     places++
    }
    must($('walkCmd').textContent.endsWith('/'+(977+j*2+d)),'command')
    $('reverse').click();must(progress===0,'return')
   }
   for(let m=0;m<=3;m++)activate('mapLayer',m)
   $('trailPlay').click();must(walkTimer);go('model');must(!walkTimer)
  }
  return {parts,places,drawn}
 `
 let result=new Function(...Object.keys(api),code+'\n'+checks)(...Object.values(api))
 must(result.parts===26&&result.drawn===88&&result.places===1116&&states>100,JSON.stringify(result))
 for(let src of seen)capture(src)
 return {...result,states,seen:seen.size}
}
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict'),crypto=require('node:crypto')
const folder=path.resolve(process.argv[2])
const read=k=>fs.readFileSync(path.join(folder,k))
const hash=k=>crypto.createHash('sha256').update(read(k)).digest('hex')
const js=read('谐奇趣/两池.js').toString('utf8')
const html=read('谐奇趣.html').toString('utf8')
const scope={window:{}}
vm.runInNewContext(read('谐奇趣/回读.js').toString('utf8'),scope)
const data=scope.window.basinData
for(let k of ['光影','投影','两池'])new vm.Script(read('谐奇趣/'+k+'.js').toString('utf8'))
for(let s of html.matchAll(/(?:src|href)="([^"#]+)"/g))if(!s[1].startsWith('data:'))assert(read(s[1]).length)
const r=testPage(html,js,data,k=>assert.ok(read(k).length>80,k))
const total=data.scene.mesh.south.n+data.scene.mesh.north.n
const ct=data.trail.routes.map(w=>w.look.length)
assert.equal(ct[0]+ct[1],44)
let extra=data.trail.routes.flatMap(w=>w.look).filter(c=>c.reverse).length
assert.equal(r.seen,151+extra)
for(let a of data.refs)assert.equal(a.web,hash('谐奇趣/图证/'+a.key+'.webp'))
for(let a of data.align)for(let p of a.points){
 assert.equal(typeof p.k,'string')
 let d=Math.hypot(p.actual[0]-p.found[0],p.actual[1]-p.found[1])
 assert(Math.abs(d-p.distance)<.05,p.k+' '+d+' '+p.distance)
}
for(let t of data.trail.routes){
 for(let k=0;k<t.path.length;k++){
  const [x,y,z]=t.path[k]
  assert(x>=3446&&x<3555&&z>=622&&z<810)
  if(!k)continue
  const [X,Y,Z]=t.path[k-1]
  assert.equal(Math.abs(x-X)+Math.abs(z-Z),1)
  assert(Math.abs(y-Y)<=1)
 }
}
console.log('PASS Xieqiqu UI',total,r.parts,r.places,r.drawn,r.states,r.seen,extra,hash('谐奇趣/回读.js'))
