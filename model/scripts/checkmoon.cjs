'use strict'
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict')
const dir=process.argv[2],read=f=>fs.readFileSync(path.join(dir,f),'utf8'),N=dir.match(/\d+$/)[0]
const [html,rest]=read('三潭印月.html').split('<script>'),body=rest.split('</script>')[0]
const els=new Map,commands=new Set,images=new Set
function file(p){
 if(p.startsWith('file:///')||p==='data:,'||p.startsWith('#'))return
 assert(!p.includes('..')&&fs.existsSync(path.join(dir,p.split('#')[0])),p)
 if(p.startsWith('三潭印月/'))images.add(p)
}
for(const s of ['三园漫游.html','atlas.js'])assert(read(s).includes('三潭印月.html'))
for(const s of html.matchAll(/(?:href|src)="([^"]+)"/g))file(s[1])
assert(!body.includes('fetch(')&&!body.includes('https://'))
function element(){
 let attrs={},val='',buttons=[]
 return {textContent:'',hidden:false,value:'',style:{},classList:{toggle(){}},getAttribute:k=>attrs[k],setAttribute:(k,v)=>attrs[k]=v,
    get innerHTML(){return val},set innerHTML(v){val=v;buttons=Array.from(v.matchAll(/<button[^>]*>/g),element);for(const t of v.matchAll(/(?:href|src)="([^"]+)"/g))file(t[1])},
    get src(){return attrs.src},set src(v){file(v);attrs.src=v},
    get href(){return attrs.href},set href(v){file(v);attrs.href=v},
    querySelectorAll:k=>{assert.equal(k,'button');return buttons},
    getBoundingClientRect:()=>({width:320,height:260,left:0,top:0})}
}
for(const m of html.matchAll(/\bid="([^"]+)"/g)){
 let id=m[1];assert(!els.has(id),id)
 let node=element()
 node.innerHTML=html.slice(m.index+m[0].length).split('>').slice(1).join('>').split('</div>')[0]
 els.set(id,node)
}
function el(k){assert(els.has(k),k);return els.get(k)}
let cb=null,copied=''
const ctx={navigator:{clipboard:{writeText:async t=>{copied=t}}},Image:class{set src(v){file(v)}},location:{hash:''},history:{replaceState(a,b,s){this.hash=s}},window:{addEventListener(){}},document:{getElementById:el,addEventListener(){}},setTimeout:f=>{cb=f;return 1},clearTimeout:()=>{cb=null}}
vm.createContext(ctx)
vm.runInContext(body+'\nthis.api={tracks,glides,manual,selectRoute,choose,refresh,fromHash,status,disable}',ctx)
const {glides,manual,refresh,status,disable,fromHash}=ctx.api
const buttons=k=>el(k).querySelectorAll('button'),press=(k,i)=>buttons(k)[i].onclick(),on=(k,i)=>assert.equal(buttons(k)[i].getAttribute('aria-pressed'),'true')
const tab=k=>{press('sections',k);on('sections',k);['sail','profile','plates','compare'].forEach((name,j)=>assert.equal(el(name).hidden,j!==k))}
const inp=(id,n)=>el(id).oninput({target:{value:n}})
assert.equal(status().label,'三塔东')
let cnt=0,back=0,turn=0
for(let t=0;t<3;t++){
 press('choices',t);on('choices',t)
 const r=glides[t]
 for(let mood=0;mood<2;mood++){
  press('lighting',mood);on('lighting',mood)
  for(let z=0;z<2;z++){
   press('maptype',z);on('maptype',z)
   for(let k=0;k<r.length;k++){
    inp('seek',k)
    const p=r[k]
    assert.equal(status(),p)
    assert.equal(el('eye').src,'三潭印月/'+(mood?'night/':'day/')+p.file)
    const [x,y,w,h]=el('tracemap').getAttribute('viewBox').split(' ').map(Number)
    if(!z)assert(x>=2850&&x+w<=3110&&y>=468&&y+h<=624)
    assert(p.eye[0]>x&&p.eye[0]<x+w&&p.eye[2]>y&&p.eye[2]<y+h)
    assert(el('tracemap').innerHTML.includes('rotate('+p.move+')'))
    assert.equal(el('prev').disabled,k===0)
    assert.equal(el('next').disabled,k===r.length-1)
    if(p.turn){turn++;assert(el('cue').textContent.includes('停船'))}
    if(p.back){back++;assert.equal(el('bearing').textContent,'倒划向东')}
    cnt++
   }
   el('tracemap').onclick({clientX:114,clientY:139})
  }
 }
 for(const b of buttons('stops')){b.onclick();assert(status().label)}
 for(const b of buttons('cmd')){
  b.onclick();assert(copied.startsWith('/function '))
  const [ns,name]=copied.split(' ')[1].split(':')
  assert(fs.existsSync('tmp/edition'+N+'/圆明三园·复原游览/datapacks/three_gardens/data/'+ns+'/functions/'+name+'.mcfunction'),copied)
  commands.add(copied)
 }
 manual(0)
 let tasks=[]
 do{
  el('play').onclick();let n=0
  while(cb){assert(n++<r.length);cb()}
  tasks.push(status().label)
 }while(status().turn)
 assert.deepEqual(tasks,t===1?['南洞折返','北洞折返','靠岸']:['靠岸'])
 disable()
}
assert.equal(commands.size,18)
assert.equal(turn,8)
tab(1)
for(let i=0;i<3;i++)for(let j=0;j<2;j++)for(let k=0;k<7;k++){
 press('subjects',i);press('versions',j);press('layers',k)
 assert(el('projection').innerHTML.includes((j?'site/':'')+'elevation.webp'))
 assert(el('source').innerHTML.includes('<rect'))
 assert(el('partNote').textContent)
}
el('ruler').onclick()
assert(!el('source').innerHTML.includes('<rect'))
el('seeSilk').onclick();on('papers',4)
tab(2)
for(let j=0;j<8;j++){
 press('papers',j)
 assert(el('original').href.startsWith('file:///'))
 assert.equal(el('guideLine').hidden,j>=3)
 assert(el('reading').textContent.length>20)
 if(j<3){
  assert(el('paper').innerHTML.includes('<circle'))
  el('guideLine').onclick()
  assert(!el('paper').innerHTML.includes('<circle'))
  el('guideLine').onclick()
 }
}
tab(3)
for(let j=0;j<2;j++){
 press('compareType',j)
 assert.equal(buttons('compareSet').length,j?5:9)
 for(let b of buttons('compareSet')){
  b.onclick();assert.notEqual(el('before').src,el('after').src)
  for(let v of [0,25,50,75,100]){
   inp('wipe',v)
   assert.equal(el('divider').style.left,v+'%')
  }
 }
}
for(const key of [Number(N)>=63?'#sail-2-44':'#sail-2-43','#profile-7','#plates-6','#compare-2-5']){ctx.location.hash=key;fromHash();if(key.includes('sail'))assert.equal(status().label,'北洞折返')}
assert.deepEqual(Array.from(glides,x=>x.length),[62,Number(N)>=63?108:107,91])
const frames=Number(N)>=63?261:260
assert.equal(cnt,4*frames)
assert.equal(images.size,44+2*frames)
console.log('PASS Moon UI',cnt,'views',turn,'stops',back,'reverse',commands.size,'commands',images.size,'assets',42,'layers',8,'sheets',14,'pairs')
