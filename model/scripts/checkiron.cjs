'use strict'
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict')
const dir=process.argv[2],read=f=>fs.readFileSync(path.join(dir,f),'utf8')
const [ui,body]=read('养雀笼铁花门.html').split('<script>')
function file(p){
 if(p.startsWith('file:///')||p==='data:,'||p.startsWith('#'))return
 assert(!p.includes('..')&&fs.existsSync(path.join(dir,p.split('#')[0])),p)
}
for(const s of ['三园漫游.html','atlas.js'])assert(read(s).includes('养雀笼铁花门.html'))
for(const s of ui.matchAll(/(?:href|src)="([^"]+)"/g))file(s[1])
assert(!body.includes('fetch('))
const els=new Map
for(const [_,id] of ui.matchAll(/\bid="([^"]+)"/g)){
 const attrs={}
 assert(!els.has(id),id)
 els.set(id,{textContent:'',innerHTML:'',hidden:false,value:'',getAttribute:k=>attrs[k],setAttribute:(k,v)=>{attrs[k]=v;if(['src','href'].includes(k))file(v)},getBoundingClientRect:()=>({width:180,height:126,left:0,top:0})})
}
function q(id){assert(els.has(id),id);return els.get(id)}
let timer=null,copy=''
const ctx={document:{getElementById:q},Image:class{set src(p){file(p)}},navigator:{clipboard:{writeText:async s=>copy=s}},setInterval:f=>{timer=f;return 5},clearInterval:i=>{assert.equal(i,5);timer=null}}
vm.createContext(ctx)
vm.runInContext(body.split('</script>')[0]+'\nthis.outputs={data,state,commands}',ctx)
const {data,state,commands}=ctx.outputs
const click=id=>q(id).onclick(),group=(id,k)=>q(id).onclick({target:{closest:()=>({dataset:{k}})}}),set=(id,value,fn='oninput')=>q(id)[fn]({target:{value:String(value)}})
const tab=k=>{click('tab'+k);for(let i=0;i<4;i++)assert.equal(q('panel'+i).hidden,k!==i)}
const on=id=>q(id).getAttribute('aria-pressed')==='true'
tab(0)
assert.equal(data.stops.length,17)
for(let i=0;i<4;i++){
 group('views',i)
 for(let j=0;j<17;j++){
    set('frame',j)
    assert.equal(q('hero').getAttribute('src'),'铁花门/'+Object.keys(data.angles)[i]+j+'.webp')
    assert.equal(q('hero').getAttribute('src'),q('large').getAttribute('href'))
    assert.equal(q('angle').textContent,data.drive.poses[j]+'°')
    assert.equal(q('gap').textContent,data.stops[j][1].toFixed(3)+' 格')
    assert(!q('plan').innerHTML.includes('NaN'))
 }
}
click('shut');click('play');for(let j=1;j<=16;j++){timer();assert.equal(state.i,j)}
assert.equal(timer,null);click('play');for(let j=15;j>=0;j--){timer();assert.equal(state.i,j)}
click('wide');assert.equal(state.i,16);click('middle');assert.equal(state.i,8)
click('play');timer();tab(1);assert.equal(timer,null)
for(let j=0;j<9;j++){
 group('parts',j);assert.equal(state.k,j)
 assert.equal(q('partCount').textContent,(j?data.layers[j-1].length:890)+' 件')
 assert(!q('drawing').innerHTML.includes('NaN'))
 assert.equal((q('drawing').innerHTML.match(/M/g)||[]).length,890)
}
click('clean');assert(on('clean'));click('ruler');assert(q('drawing').innerHTML.includes('578'));click('trace');click('ghost')
for(let j=0;j<=100;j++){set('opacity',j);assert.equal(q('alpha').textContent,j+'%')}
tab(2);click('prevPlate');assert.equal(state.plate,10);click('nextPlate');assert.equal(state.plate,0)
for(let j=0;j<11;j++){
 group('plates',j);assert.equal(state.plate,j);assert.equal(q('scan').getAttribute('src'),'铁花门/铜'+j+'.webp')
 assert.equal(q('shot').getAttribute('src'),'铁花门/景'+j+'.webp')
}
tab(3)
const stageNo=dir.match(/guide([0-9]+)$/)[1]
const tracks=JSON.parse(fs.readFileSync(path.resolve(dir,'../audit'+stageNo,'walk-all.json'),'utf8'))
const expected=[161,171,172,173,174]
assert.equal(JSON.stringify(data.ways.map(t=>t.no)),JSON.stringify(expected))
let steps=0
for(const [j,t] of data.ways.entries()){
 const route=tracks[t.no-1]
 assert.equal(route.no,t.no)
 assert.equal(route.steps,t.steps)
 assert.equal(JSON.stringify(route.paths[0]),JSON.stringify(t.paths[0]))
 group('walks',j)
 for(const d of [0,1]){
    click(d?'back':'go')
    assert.equal(q('code').textContent,'/function ywalk:go/'+(t.no*2-1+d))
    if(t.cross.length){
        click('through');assert.equal(q('xyz').textContent,'3590　69　648')
        q('routes').onclick({clientX:80.5,clientY:63.5});assert.equal(q('xyz').textContent,'3590　69　648')
    }
    for(let m=0;m<=t.steps;m++){
       set('step',m);assert.equal(q('xyz').textContent,t.paths[0][d?t.steps-m:m].join('　'))
       assert(!q('routes').innerHTML.includes('NaN'));steps++
    }
 }
}
assert.equal(steps,expected.reduce((n,k)=>n+2*tracks[k-1].paths[0].length,0))
for(let i=0;i<commands.length;i++){
 set('cmd',i,'onchange');click('copy')
 assert.equal(copy,'/function '+commands[i][1])
 const [a,b]=commands[i][1].split(':')
 const stage=dir.match(/guide([0-9]+)$/)[1]
 const f=path.resolve(dir,'../edition'+stage,'圆明三园·复原游览/datapacks/three_gardens/data',a,'functions',b+'.mcfunction')
 assert(fs.existsSync(f),f)
}
console.log('PASS Iron UI 68 poses 8 layers 11 pairs '+steps+' positions 17 commands')
