function testPage(html,code,data,capture){
 const ids={},seen=new Set()
 const must=(q,m='')=>{if(!q)throw Error('check '+m)}
 class Item{
  constructor(t){this.tagName=t.toUpperCase();this.children=[];this.attrs={};this.style={setProperty(k,v){this[k]=v}};this.dataSet={};this.dataset={};this.classes=new Set;this.events={};this.clientHeight=410;this.clientWidth=782;this.classList={toggle:(v,k)=>k?this.classes.add(v):this.classes.delete(v),contains:v=>this.classes.has(v)}}
  appendChild(o){this.append(o);return o}
  scrollTo(){}
  get src(){return this.attrs.src}
  set src(v){this.attrs.src=v;if(!v.startsWith('大水法/'))throw Error('src '+v);seen.add(v)}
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
   if(k==='data-cmd')item.dataset.cmd=val
   if(k!=='src')item[k]=val
  }
  if(!body.trim().endsWith('/')&&!/^(meta|input|link|img|br|hr)$/.test(name))stack.push(item)
 }
 doc.getElementById=k=>{must(!!ids[k],'missing id '+k);return ids[k]}
 doc.createElement=k=>new Item(k);doc.createElementNS=(s,k)=>new Item(k)
 doc.documentElement=doc.children[0]
 const win={huntData:data,scrollTo(){},addEventListener(){}}
 let states=0
 const api={URLSearchParams,window:win,document:doc,location:{hash:'',search:''},history:{pushState(){}},requestAnimationFrame:()=>333,performance:{now:()=>123},basinGL:(cv,ms)=>s=>{must(s.span>0&&Number.isFinite(s.maxY),'range');states++},setInterval:()=>123,clearInterval(){},capture,must}
 const checks=`
   must(document.documentElement.dataset.hunt==='ready','init')
   const buttons=k=>list('button',$(k))
   const tap=(k,i)=>{must(buttons(k)[i],k+i);buttons(k)[i].click()}
   const drawOne=()=>{draw(1000);must(state.mask!==0&&state.span>0&&state.focus.every(Number.isFinite),'camera')}
   must(list('#sections a').length===6)
   let drawn=0
   for(let g=0;g<=4;g++){
     tap('animals',g)
     let j=Math.max(1,buttons('animalDetail').length)
     for(let i=0;i<j;i++){
       if(buttons('animalDetail').length)tap('animalDetail',i)
       for(let k=0;k<4;k++){tap('poses',k);drawOne();drawn++}
       if(g>0){
        must((state.mask&32767)===(1<<id),'selected')
        $('isolate').click();drawOne();must((state.mask&32767)===32767&&state.lit===id,'show all')
        $('isolate').click();drawOne();must(state.lit===-1)
       }
     }
   }
   tap('animals',0);drawOne()
   must(state.mask===1073741823&&state.lit===-1)
   for(let h of ['ground','water','antlers','hounds']){
    $(h).checked=false;$(h).onchange();drawOne()
   }
   must(state.mask===32767,'dry')
   $('moving').click();drawOne();must(moving&&state.flow>0)
   let tests=0
   openTo('plan')
   for(let h of [0,1,2,3]){
    tap('layer',h)
    for(let i=0;i<13;i++){
     tap('bench',i);let a=R.rows[i]
     must(planId===a.key&&$('seat').textContent===a.name,'map')
     must(Math.abs(Math.hypot(...a[hKeys[h]].map((q,index)=>q-a.local[index]))-a.err[h])<2e-6,'residual')
     let pos=toPage(...a.local)
     must(Math.hypot(...pos.map((u,j)=>u-a.ink[j]))<1e-5,'round trip')
     tests++
    }
   }
   $('wash').checked=true;$('wash').onchange();$('seeAnimal').click()
   must(id===12&&tab==='pool')
   openTo('jets')
   let nv=0,positions=0
   for(let g=0;g<4;g++){
    tap('sourceGroup',g)
    for(let i=0;i<(g<2?4:5);i++){
     tap('jetNumbers',i);let u=stream
     must(u.key===spKey(g,i));nv++
     for(let k=0;k<=50;k++){
      let t=k/50,x=sample(u,t)
      jetAt(t);positions++
      must(x.every(Number.isFinite)&&x[1]<=u.peak+.000001)
      if(k===0||k===50)must(x.every((s,j)=>Math.abs(s-(k?u.end:u.start)[j])<1e-6))
     }
    }
   }
   $('jetModel').click();drawOne();must(id===10&&tab==='pool')
   openTo('archive')
   let scans=0
   for(let i=0;i<papers.length;i++){tap('books',i)
    for(let j=0;j<papers[i][1].length;j++){
     tap('paperList',j);must(sheet===papers[i][1][j]);$('recordPhoto').click();must(mode===0&&tab==='gallery')
     openTo('archive');scans++
    }
   }
   openTo('walk');let pathViews=0
   for(let h=0;h<2;h++){
    tap('roads',h)
    for(let r=0;r<2;r++){
     if(rev!==!!r)tap('roads',2)
     let items=stations()
     for(let i=0;i<items.length;i++){
      $('trail').value=i;$('trail').oninput({target:$('trail')})
      let expected=items[i][r?'reverse':'key']
      must($('roadImage').src==='大水法/路线/'+expected+'.webp',expected)
      must($('walkCmd').textContent==='/function ywalk:go/'+(H.trail.routes[h].code+r))
      pathViews++
     }
    }
   }
   openTo('gallery')
   for(let i=0;i<24;i++){
    tap('strip',i)
    for(let j=0;j<4;j++){
     tap('versions',j);must(photo===i&&mode===j)
     if(j===3){wipe(35);must(!$('splitLayer').hidden&&$('rule').style.left==='35%')}
     must($('photoCmd').textContent===('/function yhunt:at/'+H.frames[i].cmd))
    }
   }
   must([drawn,tests,nv,positions,scans,pathViews].join()==='64,52,18,918,15,102','totals')
 `
 vm.runInNewContext(code+'\n'+checks,api,{timeout:20000})
 for(let q of seen)capture(q)
 return {states,seen:seen.size}
}
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict'),crypto=require('node:crypto')
const folder=path.resolve(process.argv[2])
const read=k=>fs.readFileSync(path.join(folder,k))
const hash=k=>crypto.createHash('sha256').update(read(k)).digest('hex')
const js=read('大水法/鹿犬.js').toString('utf8')
const page=read('大水法.html').toString('utf8')
const scope={window:{}}
vm.runInNewContext(read('大水法/回读.js').toString('utf8'),scope)
const data=scope.window.huntData
for(let s of ['光影','投影','鹿犬'])new vm.Script(read('大水法/'+s+'.js').toString('utf8'))
for(let s of page.matchAll(/(?:src|href)="([^"#]+)"/g))if(!s[1].startsWith('data:'))assert(read(s[1]).length)
const r=testPage(page,js,data,k=>assert.ok(read(k).length>100,k))
assert.equal(r.seen,15+96+102)
const pool=data.scene.mesh.pool,bin=Buffer.from(pool.data,'base64')
assert.equal(bin.length,pool.n*48)
assert.equal(crypto.createHash('sha256').update(bin).digest('hex'),pool.digest)
let counts=Array(30).fill(0)
for(let i=0;i<pool.n;i++){
 const p=i*48
 const x=bin[p+43],z=x>=210?x-210:x
 assert(z>=0&&z<=29&&((x>=210)===(z>=15&&z<=25)))
 const f=j=>bin.readFloatLE(p+4*j)
 for(let j=0;j<10;j++)assert(Number.isFinite(f(j)))
 assert(f(11)>=0&&f(11)<=1)
 assert(f(3)>0&&f(4)>0&&f(5)>0)
 assert(Math.abs(Math.hypot(f(6),f(7),f(8),f(9))-1)<.0001)
 counts[z]++
}
assert(counts.every((v,i)=>v===pool.counts[i]))
assert.equal(counts.slice(0,15).reduce((a,b)=>a+b),7394)
assert.equal(counts.slice(15,26).reduce((a,b)=>a+b),904)
for(let a of data.refs)assert.equal(a.web,hash('大水法/图证/'+a.key+'.webp'))
assert.equal(data.trail.routes.length,2)
for(let w of data.trail.routes){
 assert.equal(w.steps,w.path.length-1)
 for(let k=1;k<w.path.length;k++){
  let [x,y,z]=w.path[k-1],[a,b,c]=w.path[k]
  assert.equal(Math.abs(x-a)+Math.abs(z-c),1)
  assert(Math.abs(y-b)<=.60001)
 }
}
console.log('PASS Dashuifa UI',pool.n,64,52,18,918,15,102,r.seen,r.states,hash('大水法/回读.js'))
