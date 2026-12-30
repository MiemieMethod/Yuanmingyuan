const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path')
const folder=process.argv[2],page=fs.readFileSync(path.join(folder,'四部归架.html'),'utf8'),cache={},events={}
class C {
 constructor(tag='div'){this.tagName=tag.toUpperCase();this.style={};this.children=[];this.attr={};this.selectedIndex=0}
 setAttribute(k,v){this.attr[k]=v}
 append(...nodes){this.children.push(...nodes)}
 replaceChildren(...nodes){this.children=[...nodes]}
 click(){if(!this.disabled)this.onclick({})}
 select(){}
 focus(){}
}
for(const el of page.matchAll(/ id="([^"]+)"/g)){assert(!cache[el[1]]);cache[el[1]]=new C}
const document={getElementById:id=>cache[id],createElement:t=>new C(t),addEventListener:(k,cb)=>events[k]=cb}
let clip
const context=vm.createContext({document,navigator:{clipboard:{writeText:s=>{clip=s}}}})
const run=s=>vm.runInContext(s,context,{timeout:3000})
run(page.split('<script>')[1].split('</script>')[0])
const library=JSON.parse(run('JSON.stringify(LIB)'))
assert.equal(library.length,32);assert.equal(cache.depts.children.length,4)
const images=new Set,ids=new Set,commands=new Set
function verify(file){const p=path.join(folder,file);assert(fs.statSync(p).size>1500,p);images.add(p)}
for (const [i,r] of library.entries()){
 run('buttons['+i+'].click()')
 assert.equal(cache.title.textContent,r.name)
 assert.equal(cache.pins.children.length,16)
 assert.equal(cache.pins.children.filter(t=>t.attr['aria-pressed']==='true').length,1)
 assert(run('Number(level)')===r.back[1]&&run('selected')===i)
 const [x,y,z,yaw,pitch]=r.pose
 const cmd='/tp @s '+[x+.5,y,z+.5,yaw,pitch].join(' ')
 assert.equal(cmd,cache.command.value);commands.add(cmd);cache.copy.click();assert.equal(clip,cmd)
 assert.equal(r.steps+1,r.path.length)
 assert(r.minFov<70)
 assert.deepEqual(r.path[0],[4310,70,1532]);assert.deepEqual(r.path.at(-1),r.pose.slice(0,3))
 for(let a=1;a<r.path.length;a++){
  let p=r.path[a-1],q=r.path[a]
  assert.equal(Math.abs(p[0]-q[0])+Math.abs(p[2]-q[2]),1)
  const t=r.levels[a-1]
  assert.equal(t[0],p[1]);assert.equal(t.at(-1),q[1])
  for(let j=1;j<t.length;j++)assert(Math.abs(t[j-1]-t[j])<=.6)
 }
 for(let v=0;v<3;v++){
  cache.mode.selectedIndex=v;cache.mode.onchange()
  assert.equal(cache.preview.hidden,v>0)
  verify(cache.original.href)
  assert.equal(cache.original.href,v===0?cache.preview.src:cache.full.src)
 }
 assert.equal(cache.tiles.children.length,15)
 for(let t=0;t<15;t++){
  const el=cache.tiles.children[t]
  el.click();assert.equal(el.attr['aria-pressed'],'true')
  assert.equal(run('tile'),t)
  const id=t+r.first
  assert(cache.desc.textContent.startsWith('图 '+id+'　'));ids.add(id)
  const [x,y,z]=r.back,c=t%3-1
  const test={west:[x-1,z+c],north:[x-c,z-1],south:[x+c,z+1]}[r.front]
  assert(cache.desc.textContent.endsWith([test[0],y+4-Math.floor(t/3),test[1]].join(' / ')))
 }
 for(const b of [cache.lower,cache.upper]){
  b.click();verify(cache.plan.src)
  assert.equal(cache.pins.children.length,16)
  if((b===cache.upper)===(y===78))assert(cache.track.innerHTML.includes('<circle'))
  cache.pins.children[0].click();assert.equal(run('level'),b===cache.upper?78:70);run('choose('+i+')')
 }
}
assert.equal(ids.size,480);assert.equal(images.size,66);assert.equal(commands.size,32)
run('choose(0)');cache.prev.click();assert.equal(run('selected'),0)
for(let i=0;i<32;i++)cache.next.click()
assert.equal(run('selected'),31)
events.keydown({target:new C('div'),key:'ArrowLeft',preventDefault(){}})
assert.equal(run('selected'),30)
events.keydown({target:new C('input'),key:'ArrowLeft',preventDefault(){}})
assert.equal(run('selected'),30)
console.log('PASS books 32 stands 480 tiles 66 images 32 unique commands')
