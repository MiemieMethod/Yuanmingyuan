const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path')
let folder=process.argv[2], src=path.join(folder,'西水车房.html')
let html=fs.readFileSync(src,'utf8')
let code=html.split('<script>')[1].split('</script>')[0]
const cache={},items=[];
class Control{
  constructor(){this.style={};this.attr={};this.children=[];this.disabled=false;this.classList={toggle:()=>true}}
  getAttribute(k){return this.attr[k]}
  setAttribute(k,v){this.attr[k]=v}
  getBoundingClientRect(){return {left:0,top:0,width:990,height:990}}
  append(...nodes){this.children.push(...nodes)}
  prepend(...nodes){this.children.unshift(...nodes)}
  replaceChildren(...nodes){this.children=nodes}
  click(){if(!this.disabled)this.onclick({})}
}
let ids=Array.from(html.matchAll(/ id="([^"]+)"/g),x=>x[1])
for(let id of ids)cache[id]=new Control()
const document={getElementById:id=>cache[id],createElement:()=>new Control(),querySelectorAll:s=>s==='#chapters button'?cache.chapters.children.map(x=>x.children[0]):[]};
let context=vm.createContext({document,atob})
let evalcode=x=>vm.runInContext(x,context,{timeout:3000})
evalcode(code)
assert.equal(cache.chapters.children.length,8)
let dims=new Set()
for(let el of document.querySelectorAll('#chapters button')){
 el.click();assert.equal(el.getAttribute('aria-pressed'),'true')
 assert(cache.title.textContent.length>2);assert(cache.note.textContent.length>24)
 assert(fs.existsSync(path.join(folder,cache.pic.attr.src)))
 if(!cache.pair.disabled){
 let a=evalcode('JSON.stringify(vec)')
 cache.pair.click();cache.pair.click()
 assert.equal(evalcode('JSON.stringify(vec)'),a)
 }
}
for(let axis of ['y','z']){
 cache[axis].click()
 for(let i=+cache.slice.min;i<=+cache.slice.max;i++){
  cache.slice.oninput({target:{value:i}})
  assert.equal(cache.pic.attr.src,'剖面/'+axis+i+'.webp')
  const filename=path.join(folder,cache.pic.attr.src)
  assert(fs.statSync(filename).size>200)
  for(let x of [0,22,44])for(let y of [0,17,44]){
   cache.frame.onclick({clientX:x*22+11,clientY:y*22+11})
   let v=JSON.parse(evalcode('JSON.stringify(vec)'))
   assert.equal(v.x,3954+x)
   assert.equal(v[axis],i)
   assert.equal(v[axis==='z'?'y':'z'],axis==='z'?106-y:626+y)
  }
  dims.add(filename)
 }
}
assert.equal(dims.size,80)
for(const [spec,key]of [[ [3976,87,642],'barrel'],[[3976,81,641],'stripped_spruce_log'],[[3990,84,648],'water'],[[3979,67,641],'polished_diorite_stairs'],[[3973,68,643],'cave_air']]){
 assert.equal(evalcode('at('+spec.join(',')+')').split('[')[0],key)
}
assert(evalcode('Array.from(raw,c=>c.charCodeAt(0)).every(n=>n<D.keys.length)'))
console.log('PASS sections 80 positions 720 cells 91125 links 8')
