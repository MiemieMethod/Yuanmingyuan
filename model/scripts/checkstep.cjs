/* exercise offline guide scripts against small DOM and drawing stubs, without a browser */
const fs=require('fs'),path=require('path'),vm=require('vm'),assert=require('assert/strict')
const dir=process.argv[2]
const read=f=>fs.readFileSync(path.join(dir,f),'utf8')
const doc=read('三园步行.html'),script=doc.split('<script>').pop().split('</script>')[0]
for(const f of fs.readdirSync(dir)){
 if(f.endsWith('.js'))new vm.Script(read(f),{filename:f})
 if(f.endsWith('.html'))for(let tag of read(f).matchAll(/<script(?: [^>]*)?>([\s\S]*?)<\/script>/g))
    if(/^<script\s[^>]*?\btype=["']application\/json["']/i.test(tag[0])) JSON.parse(tag[1])
    else if(/^<script id="binary" type="text\/plain">/.test(tag[0])){
     const raw=require('zlib').inflateSync(Buffer.from(tag[1].trim(),'base64'))
     assert.equal(raw.readUInt32LE(4),5632);assert.equal(raw.readUInt32LE(8),4096);assert(raw.readUInt32LE(0)>1000000)
    }else new vm.Script(tag[1],{filename:f})
}
const ids={},calls=[],handles={},drawing=new Proxy({},{get:(o,k)=>o[k]||((...v)=>{for(const p of v)if(typeof p=='number')assert(Number.isFinite(p),k)})})
let width=1000
class El{
 constructor(){this.children=[];this.style={};this.offsetTop=0;this.offsetHeight=40;this.scrollTop=0;this.naturalWidth=5632;this._id=''}
 set id(k){ids[k]=this;this._id=k}
 get id(){return this._id}
 get clientWidth(){return width}
 get clientHeight(){return this._id==='map'?311:97}
 setAttribute(k,v){this[k]=v}
 add(c){this.children.push(c)}
 append(...v){this.children.push(...v)}
 replaceChildren(...v){this.children=v}
 getContext(){return drawing}
 select(){}
}
for(const x of doc.matchAll(/ id="([a-zA-Z]+)"/g))new El().id=x[1]
const data=JSON.parse(read('舆图.js').trim().slice(14,-1))
const win={GARDEN:data,addEventListener:(k,fn)=>handles[k]=fn}
const document={getElementById:k=>ids[k],createElement:()=>new El(),createTextNode:s=>s}
const location={hash:'#1'}
const env=vm.createContext({window:win,document,location,devicePixelRatio:2,navigator:{clipboard:{writeText:s=>calls.push(s)}},Image:El,Option:El})
vm.runInContext(script,env)
const rows=vm.runInContext('rows',env)
let dirs=0,tested=0
for(const r of rows)for(let k of [0,1]){
 width=k?367:1118
 location.hash='#'+r.no+(k?'-back':'');handles.hashchange()
 assert.equal(ids.cmd.textContent,'/function ywalk:go/'+(2*r.no-1+k))
 assert.equal(ids.seek.href,'三园寻路图.html#g='+r.no+'&r='+k)
  assert.equal(ids.duet.children.length,2)
 for(let e of ids.duet.children)assert(fs.statSync(path.join(dir,e.children[1].href)).size>300)
 for(let t of [0,Math.floor(r.steps/2),r.steps]){
  ids.slider.value=t;ids.slider.oninput();ids.pin.onclick()
  const p=r.paths[k][t],goal='/tp @s '+(p[0]+.5)+' '+p[1]+' '+(p[2]+.5)+' '
  assert(calls.at(-1).startsWith(goal),calls.at(-1));tested++
 }
 ids.mode.onclick();ids.profile.onclick({offsetX:87});ids.map.onclick({offsetX:183,offsetY:146})
 ids.prev.onclick();ids.next.onclick();ids.copy.onclick()
 assert.equal(calls.at(-1),ids.cmd.textContent);dirs++
}
console.log('PASS route guide',rows.length,dirs,tested,ids.list.children.length)

// Exercise the exact copper plate viewer generated inside the release.
const bookdata=JSON.parse(read('舆图.js').trim().slice('window.GARDEN='.length,-1))
if(fs.existsSync(path.join(dir,'铜版展卷'))){
 const ui=read('atlas.js'),view=ui.slice(ui.indexOf('function copperShelf('),ui.indexOf('function chartDirectory('))
 assert(view.includes('function copper('))
 const ctr={},toggles=['both','print','world'].map(cuMode=>({dataset:{cuMode},setAttribute(n,v){this[n]=v}}))
 let html='',changes=0
 const box=vm.createContext({D:bookdata,G:[null,...bookdata.objects],safe:String,pad:(k,n=3)=>String(k).padStart(n,'0'),
  reference:()=>'',objectRow:o=>o.name,icon:()=>'',cmd:(s,t)=>'<button data-copy="'+s+'">'+t+'</button>',
  dialog:(t,h)=>{html=h}, $:s=>(ctr[s]??={}),$$:s=>{assert.equal(s,'.cu-mode [data-cu-mode]');return toggles}})
 vm.runInContext(view+';copper(1)',box)
 assert(box.copperButtons(71).includes('/function ymy:scroll'))
 for(let k=1;k<=20;k++){
  const title=String(k).padStart(2,'0'),plate='铜版展卷/'+title+'.png',scene='图册/'+bookdata.copper[k-1].file
  ctr['#copper-list'].onchange({target:{value:String(k)}})
  for(let f of [plate,scene]){
   assert(html.includes('src="'+f+'"')&&html.includes('href="'+f+'"'))
   assert(fs.statSync(path.join(dir,f)).size>100)
  }
  assert(html.includes('ymy:scroll/p'+title)&&html.includes('ymy:copper/n'+title))
  for(let j of [k===1?20:k-1,k===20?1:k+1])assert(html.includes('data-copper="'+j+'"'))
  for(const el of toggles){
   el.onclick()
   assert.equal(el['aria-pressed'],'true')
   assert.equal(toggles.filter(t=>t['aria-pressed']==='true').length,1)
   assert.equal(ctr['#cu-world'].hidden,el.dataset.cuMode==='print')
   assert.equal(ctr['#cu-print'].hidden,el.dataset.cuMode==='world')
   changes++
  }
 }
 console.log('PASS copper guide 20 plates',changes,'comparisons')
}
