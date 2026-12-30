function testPage(html,code,data,capture){
 const ids={},seen=new Set()
 const must=(q,m='')=>{if(!q)throw Error('check '+m)}
 class Item{
  constructor(t){this.tagName=t.toUpperCase();this.children=[];this.attrs={};this.style={setProperty(k,v){this[k]=v}};this.dataSet={};this.dataset={};this.classes=new Set;this.events={};this.clientHeight=410;this.clientWidth=782;this.classList={toggle:(v,k)=>k?this.classes.add(v):this.classes.delete(v),contains:v=>this.classes.has(v)}}
  appendChild(o){this.append(o);return o}
  scrollTo(){}
  scrollIntoView(){}
  get src(){return this.attrs.src}
  set src(v){this.attrs.src=v;if(!v.startsWith('观水法/'))throw Error('src '+v);seen.add(v)}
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
    if(q==='button[data-k]'&&o.dataset.k!=null||q==='button[data-key]'&&o.dataset.key!=null||q==='nav a'&&o.hash||q==='[data-id]'&&o.dataset.id!=null||q==='[aria-pressed=true]'&&o.attrs['aria-pressed']==='true'||q==='[aria-pressed="true"]'&&o.attrs['aria-pressed']==='true'||o.tagName===q.toUpperCase()||q==='[data-cmd]'&&o.dataset.cmd||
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
   if(k!=='src'||val.startsWith('观水法/'))item[k]=val
  }
  if(!body.trim().endsWith('/')&&!/^(meta|input|link|img|br|hr)$/.test(name))stack.push(item)
 }
 doc.getElementById=k=>{must(!!ids[k],'missing id '+k);return ids[k]}
 doc.createElement=k=>new Item(k);doc.createElementNS=(s,k)=>new Item(k)
 doc.documentElement=doc.children[0];doc.head=doc.querySelector('head');doc.body=doc.querySelector('body');doc.getElementById=k=>{let e=ids[k]||doc.querySelectorAll('img').find(q=>q.id===k);must(e,k);return e}
 const win={screenWork:data,scrollTo(){},addEventListener(){}}
 let states=0
 let last=null,decoded=null
 const api={window:win,document:doc,location:{hash:'#model',search:''},requestAnimationFrame:()=>1,atob,btoa,
   basinGL:(cv,ms)=>{decoded=ms;return s=>{must(s.span>0&&Number.isFinite(s.maxY));last=s;states++}},
   setTimeout(){},clearTimeout(){},addEventListener(){},must,console}

  const checks=`
   must(D.units.length===21&&engine&&!cv.hidden&&poses.length===11&&D.panels.length===5);
   for(let i=0;i<11;i++){
    $('poses').children[i].click();must(pose===i);
    draw(1000+i*100);
    $('lit').click();$('dark').click();draw(1050+i*100);
    $('dark').click();$('lit').click();$('in').click();$('out').click();$('reset').click();
   }
   for(let e of $('isolate').children){e.click();must(scope===e.dataset.k);draw(2900)}
   $('split').oninput({target:{value:100}});must(cam.unfold===4.6&&cam.units===31);draw(3110);
   $('reset').click();must(!cam.unfold);
   show('compare');
   for(let i=0;i<5;i++){
     $('panePick').children[i].click();must(pane===i);
     let t=D.panels[i];must($('pairs').children.length===3);
     must(dots().length===t.points.filter(a=>a.major).length)
      for(let a of $('pins').children)a.click();
      $('dotFilter').children[1].click();must(detailPins&&dots().length===t.points.filter(a=>!a.major).length)
      for(let a of $('pins').children){a.click();must($('pointInfo').textContent.includes(dots()[pin].label))}
      $('dotFilter').children[0].click();must(!detailPins);
      if(!former)$('former').click();must(former&&$('pairs').children.length===3);$('former').click();must(!former)
     $('blend').click();must($('pairs').children.length===1);
     $('opacity').oninput({target:{value:75}});must(Number($('topImage').style.opacity)===.75)
     for(let e of $('pairMode').children)e.click();$('showMarks').click();$('showMarks').click();
     $('triple').click();$('toSource').click();must(bookSet[bookIndex].key===t.source);
     $('toModel').click();show('model');must(cam.units===1<<i);draw(4000+i*100);
     show('compare')
   }
   show('sky');
   for(let q of $('skyOrigin').children){q.click();
     for(let b of $('directions').children){b.click();must(Number.isFinite(bearing+tilt));}
     for(let c of $('skyMode').children)c.click();
     $('zoomScope').click();$('skyReset').click()
   }
   for(let q of $('sequence').children)q.click();
   must(see==='seat'&&fov===113)
   show('album');
   for(let g of $('albumPick').children){g.click();must(indexSet.length)}
   album('all');let cnt=0;
   for(let i=0;i<D.frames.length;i++){
    openFrame(i);let f=D.frames[i];must(f.key===indexSet[albumIndex].key);
    must($('photoMode').children.length===f.modes.length);
    for(let j=0;j<f.modes.length;j++){
     $('photoMode').children[j].click();
     must($('photograph').src==='观水法/画面/'+f.key+'-'+f.modes[j]+'.webp');
     cnt++;
    }
   }
   must(cnt===130);$('next').click();must(albumIndex===0);$('prev').click();must(albumIndex===31);
   $('expand').click();must($('zoomBox').open);$('close').click();must(!$('zoomBox').open);
   show('sources');
   for(let t of $('refPick').children){t.click();must(bookSet.length)}
   catalog('all');for(let i=0;i<D.refs.length;i++){
    openPaper(i);must($('paper').src==='观水法/图证/'+D.refs[i].key+'.webp')
   }
   $('zoomPaper').click();must($('zoomBox').open);$('close').click()
  `
 const pos=code.lastIndexOf('})();');must(pos>0);
 vm.runInNewContext(code.slice(0,pos)+'\n'+checks+'\n})();',api,{timeout:30000})
 for(let q of seen)capture(q)
 must(last&&states===33,states)
 return {states,decoded,seen:seen.size}
}
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict'),crypto=require('node:crypto')
const folder=path.resolve(process.argv[2])
const read=k=>fs.readFileSync(path.join(folder,k))
const hash=k=>crypto.createHash('sha256').update(read(k)).digest('hex')
const txt=p=>read(p).toString('utf8')
const scope={window:{}}
vm.runInNewContext(txt('观水法/回读.js'),scope)
const data=scope.window.screenWork,page=txt('观水法.html'),js=txt('观水法/图解.js')
for(let n of ['图解','投影','光照'])new vm.Script(txt('观水法/'+n+'.js'))
for(let s of page.matchAll(/(?:src|href)="([^"#]+)"/g))if(!s[1].startsWith('data:'))assert(read(s[1]).length)
const r=testPage(page,js,data,k=>assert.ok(read(k).length>100,k))

const patchedCorner=+(process.env.YMY_BUILD||process.argv[2]||'').match(/[0-9]+$/)?.[0]>=70;assert.equal(data.mesh.n,patchedCorner?14303:14289);assert.equal(data.mesh.parts[13],patchedCorner?928:914)
const bytes=Buffer.from(data.mesh.data,'base64')
assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'),data.mesh.sha)
const parts=Array(14).fill(0),groups=Array(21).fill(0)
for(let i=0;i<bytes.length;i+=48){
 let group=bytes[i+43],part=bytes.readFloatLE(i+44);
 assert.ok(part>=0&&part<14&&group<=20);parts[part]++;groups[group]++;
 for(let n=0;n<10;n++)assert(Number.isFinite(bytes.readFloatLE(i+4*n)))
}
assert.deepEqual(parts,[...data.mesh.parts]);assert.deepEqual(groups,[...data.mesh.groups])
for(let x of data.refs)assert.equal(hash('观水法/图证/'+x.key+'.webp'),x.web)
for(let x of data.panels){
 assert.equal(hash('观水法/细部/ref'+x.key+'.webp'),x.sha)
 assert.equal(hash('观水法/细部/old'+x.key+'.webp'),x.historic.sha)
 assert.equal(hash('观水法/细部/prev'+x.key+'.webp'),x.prev)
 assert.equal(x.points.length,[10,13,10,13,10][x.key])
 for(let a of x.points){
   assert(a.gap<.000002&&a.projection>0&&a.delta<.006&&a.index>=0&&a.index<8033&&a.group>=6&&a.group<=8)
   assert.equal(a.group,bytes[48*a.index+43]);assert.equal(x.key,bytes.readFloatLE(48*a.index+44))
 }
}
for(let x of data.frames.filter(f=>f.actual))assert(x.clear===27&&x.target.n>=12&&x.cmd==='/function yscreen:at/'+x.key)
for(let f of data.sphere.frames){
 const k=f.name.slice(0,-5)
 let a={window:{screenSky:{}}};vm.runInNewContext(txt('观水法/环视/'+k+'.js'),a)
 const src=a.window.screenSky[k]
 assert.ok(src.startsWith('data:image/webp;base64,'))
 assert.equal(crypto.createHash('sha256').update(Buffer.from(src.split(',')[1],'base64')).digest('hex'),f.sha)
}
assert.equal(data.refs.length,22)
assert.equal(data.sphere.frames.length,6)
assert.equal(data.frames.length,32)
assert.equal(data.control.program.reduce((s,v)=>s+v.frames,0),150)
console.log('PASS Screen UI',r.states,130,data.panels.flatMap(q=>q.points).length,20,22,r.seen,hash('观水法/回读.js'))