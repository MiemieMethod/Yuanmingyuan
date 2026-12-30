function testPage(html,code,data,capture){
 const ids={},seen=new Set()
 const must=(q,m='')=>{if(!q)throw Error('check '+m)}
 class Item{
  constructor(t){this.tagName=t.toUpperCase();this.children=[];this.attrs={};this.style={setProperty(k,v){this[k]=v}};this.dataSet={};this.dataset={};this.classes=new Set;this.events={};this.clientHeight=410;this.clientWidth=782;this.classList={toggle:(v,k)=>k?this.classes.add(v):this.classes.delete(v),contains:v=>this.classes.has(v)}}
  appendChild(o){this.append(o);return o}
  scrollTo(){}
  get src(){return this.attrs.src}
  set src(v){this.attrs.src=v;if(!v.startsWith('水帘/'))throw Error('src '+v);seen.add(v)}
  setAttribute(k,v){this.attrs[k]=''+v}
  getAttribute(k){return this.attrs[k]}
  removeAttribute(k){delete this.attrs[k]}
  append(...v){for(let o of v)if(typeof o!=='string'){this.children.push(o);o.parent=o.parentElement=this}}
  getBoundingClientRect(){return {left:0,top:0,bottom:410,width:782,height:410}}
  replaceChildren(){this.children=[]}
  addEventListener(k,fn){this.events[k]=fn}
  querySelectorAll(q){
   const items=[]
   for(let o of this.children){
    if(q==='button[data-key]'&&o.dataset.key!=null||q==='nav a'&&o.hash||q==='[data-id]'&&o.dataset.id!=null||q==='[aria-pressed=true]'&&o.attrs['aria-pressed']==='true'||q==='[aria-pressed="true"]'&&o.attrs['aria-pressed']==='true'||o.tagName===q.toUpperCase()||q==='[data-cmd]'&&o.dataset.cmd||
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
   if(k!=='src'||val.startsWith('水帘/'))item[k]=val
  }
  if(!body.trim().endsWith('/')&&!/^(meta|input|link|img|br|hr)$/.test(name))stack.push(item)
 }
 doc.getElementById=k=>{must(!!ids[k],'missing id '+k);return ids[k]}
 doc.createElement=k=>new Item(k);doc.createElementNS=(s,k)=>new Item(k)
 doc.documentElement=doc.children[0]
 const win={cascadeData:data,scrollTo(){},addEventListener(){}}
 let states=0
 let last=null,decoded=null
 const api={window:win,document:doc,location:{hash:'#shape'},requestAnimationFrame:()=>1,atob,btoa,
   basinGL:(cv,ms)=>{decoded=ms;return s=>{must(s.span>0&&Number.isFinite(s.maxY));last=s;states++}},
   setTimeout(){},clearTimeout(){},addEventListener(){},must,console}
  const checks=`
   must(D.levels.length===7&&engine&&!cv.hidden&&poses.length===8&&modesD.length===5)
   for(let i=0;i<8;i++){
     $('poses').children[i].click();must(pose===i)
     $('toBook').click();must(folio>=0,'article '+i)
     $('toSight').click();must(scene>=0,'scene '+i)
     for(let j=0;j<5;j++){
       $('waterModes').children[j].click();must(mode===modesD[j][0]);draw(i*1000+120*j+100)
       must((cam.mask&61440)===water[mode].reduce((s,v)=>s|1<<v,0))
     }
     $('openPhoto').click();must($('lightbox').open);$('lightbox').close()
   }
   show('levels')
   for(let i=1;i<=7;i++){
     $('tierDock').children[i-1].click();must(level===i&&!solo);draw(11000+500*i)
     $('isolate').click();must(solo&&cam.only&&cam.level===i);draw(11200+500*i)
     $('toSight').click();must(scene>=0);$('toBook').click();must(folio>=0)
     $('isolate').click()
   }
   show('compare');must(D.fit.marks.length===19)
   for(let i=0;i<19;i++){
     calib(i);must(selected===i&&$('marks').children.length===21)
     $('blend').click();$('unwet').click()
     $('inspectMark').click();must($('lightbox').open&&!$('twin').hidden);$('lightbox').close()
     $('nextMark').click();must(selected===(i+1)%19)
   }
   show('papers');must(D.refs.length===15)
   for(let i=0;i<15;i++){
     $('paperRibbon').children[i].click();must(folio===i&&$('paper').src===paper(D.refs[i].key))
   }
   show('walk');must(D.frames.length===27)
   let images=0
   for(let i=0;i<27;i++){
     $('strip').children[i].click();must(scene===i)
     let a=D.frames[i];must($('cmd').textContent===a.cmd&&a.cmd.startsWith('/function ycascade:at/'))
     for(let [j,v]of a.modes.entries()){
       $('modes').children[j].click();must(variant===v&&$('photo').src===photo(a.key,v));images++
     }
   }
   must(images===132,images)
  `
 const pos=code.lastIndexOf('})();')
 must(pos>0)
 vm.runInNewContext(code.slice(0,pos)+'\n'+checks+'\n})();',api,{timeout:30000})
 for(let q of seen)capture(q)
 must(last&&states===54)
 return {states,decoded,seen:seen.size}
}
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict'),crypto=require('node:crypto')
const folder=path.resolve(process.argv[2])
const read=k=>fs.readFileSync(path.join(folder,k))
const hash=k=>crypto.createHash('sha256').update(read(k)).digest('hex')
const txt=p=>read(p).toString('utf8')
const scope={window:{}}
vm.runInNewContext(txt('水帘/回读.js'),scope)
const data=scope.window.cascadeData,page=txt('水帘.html'),js=txt('水帘/图解.js')
for(let n of ['图解','投影','光照'])new vm.Script(txt('水帘/'+n+'.js'))
for(let s of page.matchAll(/(?:src|href)="([^"#]+)"/g))if(!s[1].startsWith('data:'))assert(read(s[1]).length)
const r=testPage(page,js,data,k=>assert.ok(read(k).length>100,k))
assert.equal(data.mesh.n,8731)
const b=Buffer.from(data.mesh.data,'base64')
assert.equal(b.length,48*8731)
assert.equal(crypto.createHash('sha256').update(b).digest('hex'),data.mesh.sha)
assert.equal(data.mesh.box.length,7)
assert.equal(data.frames.filter(v=>v.actual).length,15)
assert.equal(data.visibility.views.length,15)
assert.ok(data.fit.marks.every(p=>p.px<=6.08))
assert.ok(data.frames.every(v=>data.frames.some(w=>w.actual&&w.cmd===v.cmd)))
let pixels
const body={atob,canvas:{clientWidth:376,clientHeight:384,getContext:()=>({createImageData:(w,h)=>({data:new Uint8ClampedArray(w*h*4)}),putImageData:o=>{pixels=Buffer.from(o.data)}})},ms:r.decoded}
vm.runInNewContext(txt('水帘/投影.js')+'\nthis.render=basinSoft(canvas,ms)',body)

let tests=new Set()
const base={key:'wall',angle:.3,pitch:.05,span:45,focus:[0,19,3],mask:(1<<18)-1,lit:-1,light:-.7,dark:false,maxY:50,flow:-1,level:0,only:false}
function render(opts,solo=false){
 body.render({...base,...opts})
 assert(pixels.length>600000)
 let count=0
 for(let i=3;i<pixels.length;i+=4)if(pixels[i]){
    count++
    if(solo){const x=(i>>2)%body.canvas.width;assert(x>5&&x<body.canvas.width-6)}
 }
 assert(count>3500,count)
 tests.add(crypto.createHash('sha256').update(pixels).digest('hex'))
}
for(let level=1;level<=7;level++){
 const [x,h,r,w,b,d]=data.mesh.box[level-1],angle=65*Math.PI/180,pitch=9*Math.PI/180,s=Math.sin(angle),c=Math.cos(angle)
 const span=Math.max((b*Math.cos(pitch)+(d*c+w*s)*Math.sin(pitch))*1.42,(w*c+d*s)*1.17*384/376)
 render({level,only:true,focus:[x,h,r],angle,pitch,span,lit:20},true)
}
for(let k of [0,1,2,12,15])render({mask:(base.mask&~61440)|(k<<12)})
render({flow:.15})
render({dark:true})
assert.equal(tests.size,14)
console.log('PASS Cascade UI',r.states,132,19,15,tests.size,r.seen,hash('水帘/回读.js'))
