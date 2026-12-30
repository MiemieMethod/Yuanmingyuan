// Exercise the offline viewer without any network calls or access to the player's window.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path')
const root=process.argv[2],read=f=>fs.readFileSync(path.join(root,f),'utf8'),page=read('福海舟样.html')
const nodes=new Map,marks=[]
for (const title of ['福海舟样.png','揭篷看甲板.png','福海侧样.png']) {
 const a=fs.readFileSync(path.join(root,title))
 assert(a.readUInt32BE(16)>=1600&&a.readUInt32BE(20)>=450)
}
for(const f of ['三园步行.html','三园漫游.html'])assert(page.includes('href="'+f+'"')&&fs.existsSync(path.join(root,f)))
assert(read('三园漫游.html').includes('福海舟样.html')&&read('atlas.js').includes('福海舟样.html'))
assert(!page.includes('src="http'))
let last,clip='',w=840
const draw={putImageData(v){last=v}}
class Item{
 constructor(){this.attr={};this.style={};this.children=[];this.events={}}
 append(v){this.children.push(v)}
 click(){this.onclick({})}
 addEventListener(k,fn){this.events[k]=fn}
 getContext(type){assert.equal(type,'2d');return draw}
 setAttribute(k,v){this.attr[k]=String(v)}
 getAttribute(k){return this.attr[k]}
 getBoundingClientRect(){return this===nodes.get('drawing')?{width:1425,height:345,top:0,left:0}:{width:w,height:w>500?345:199,top:0,left:0}}
 setPointerCapture(){}
}
for(const m of page.matchAll(/ id="([^"]+)"/g)){assert(!nodes.has(m[1]));nodes.set(m[1],new Item)}
const $=id=>nodes.get(id),source=page.match(/id="source"[^>]*href="(data:image\/jpeg;[^"]+)"/)[1]
$('source').setAttribute('href',source)
const document={getElementById:$,createElement:()=>new Item}
class ImageData{constructor(r,W,H){this.r=r;this.W=W;this.H=H;assert(r.length===W*H*4)}}
const window={devicePixelRatio:1,addEventListener(){}}
const env=vm.createContext({document,window,ImageData,navigator:{clipboard:{writeText(s){clip=s}}},requestAnimationFrame:cb=>cb(),setTimeout:()=>0,clearTimeout(){}})
const run=(code)=>vm.runInContext(code,env,{timeout:14000})
run(page.split('<script>')[1].split('</script>')[0])
const readScene=run('ship.info'),pixels=()=>last.r.reduce((k,val,i)=>k+(i%4===3&&val!==0),0)
assert(readScene.baseCells>300&&readScene.displays>=250)
for(const [section,num] of [['modes',5],['parts',6],['angles',5],['units',3],['choices',9]])assert.equal($(section).children.length,num)
for(const width of [840,345]){
 w=width
 $('home').click()
 for(const id of ['modes','parts']){
  for(const control of $(id).children){
   control.click()
   assert.equal(control.getAttribute('aria-pressed'),'true')
   assert(pixels()>350,control.textContent)
   marks.push($(id).textContent)
  }
 }
 $('home').click()
 for(const control of $('angles').children){control.click();assert(pixels()>300);assert.equal(control.getAttribute('aria-pressed'),'true')}
}
$('home').click()
$('larger').click();assert.equal(run('state.zoom'),1.25)
$('smaller').click();assert.equal(run('state.zoom'),1)
$('view').events.keydown({key:'ArrowRight',preventDefault(){}});assert.equal(run('state.yaw'),-14)
const pt=(x,y,pointerId=1)=>({clientX:x,clientY:y,pointerId})
const mouse=$('view').events
mouse.pointerdown(pt(33,45));mouse.pointermove(pt(93,95));assert(run('state.yaw')<-30)
mouse.pointerdown(pt(130,115,2));mouse.pointermove(pt(210,180,2));assert(run('state.zoom')>1.2)
for(const pointerId of [2,1])mouse.pointerup({pointerId})
$('home').click()
for(let i=0;i<9;i++){
 const b=$('choices').children[i];b.click();assert.equal(b.getAttribute('aria-pressed'),'true')
 for(const u of $('units').children){u.click();assert.equal(u.getAttribute('aria-pressed'),'true');assert(!/NaN/.test($('readout').textContent))}
 assert.equal($('source').getAttribute('href')===source,i<7)
}
$('choices').children[0].click()
for(let [i,target] of [[1,'21.28'],[2,'22.25']]){
 $('units').children[i].click()
 assert($('readout').textContent.startsWith(target),$('readout').textContent)
}
$('choices').children[1].click()
$('drawing').events.click(pt(98,84));assert($('readout').textContent.includes('再点'))
$('drawing').events.click(pt(98,246));assert($('readout').textContent.startsWith('3.01'))
for(const [id,code] of [['bow',217],['stern',218]]){$(id).click();assert.equal(clip,'/function ywalk:go/'+code)}
console.log('PASS boat UI 11 layers 5 angles 9 rulers 3 calibrations 2 sizes 2 commands',marks.length)
