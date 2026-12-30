// Offline UI regression for every recorded pose. Only the generated HTML and its local assets are read.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict')
const root=process.argv[2],at=f=>path.join(root,f),txt=f=>fs.readFileSync(at(f),'utf8')
const html=txt('湖东线法画.html')
assert(txt('三园漫游.html').includes('湖东线法画.html')&&txt('atlas.js').includes('湖东线法画.html'))
assert(!html.includes('src="http')&&!html.includes('fetch(')&&!html.includes('__LOGIC__'))
const code=html.split('<script>')[1].split('</script>')[0]
for(const p of html.split('<script>')[0].matchAll(/(?:src|href)="([^"]+)"/g)){
 const f=p[1]
 if(f.startsWith('file:')){assert(f.startsWith('file:///'));continue}
 if(f==='data:,')continue
 if(f.startsWith('#')){assert(html.includes('id="'+f.slice(1)+'"'));continue}
 assert(!f.includes('..')&&fs.existsSync(at(f)),f)
}
const el=new Map,events={}
let copied='',playing
function add(id){
 assert(!el.has(id),id)
 const attrs={}
 const e={id,style:{},setAttribute:(k,v)=>attrs[k]=v,getAttribute:k=>attrs[k],textContent:'',innerHTML:'',value:id==='cut'?'126':id==='edge'?'50':'0',disabled:false}
 el.set(id,e)
}
for(const m of html.split('<script>')[0].matchAll(/\bid="([^"]+)"/g))add(m[1])
for(const v of JSON.parse(code.match(/const stops=(\[\[.+\]\])\r?\n/)[1].replaceAll("'",'"')))add('stop'+v[0])
const get=k=>{assert(el.has(k),k);return el.get(k)}
const ctx={document:{getElementById:get,addEventListener:(k,f)=>events[k]=f},navigator:{clipboard:{writeText:async v=>{copied=v}}},setInterval:f=>{playing=f;return 1},clearInterval:()=>{playing=null}}
vm.createContext(ctx)
vm.runInContext(code+'\nthis.ans={timeline,holes,stops,first}',ctx)
const {timeline,holes,stops,first}=ctx.ans
assert.equal(timeline.length,112)
assert.equal(holes.length,48)
assert.equal(holes.filter(e=>e[4]===1).length,2)
const point=i=>get('walk').oninput({target:{value:String(i)}})
for(const mode of ['dusk','wall','split','day']){
 get(mode).onclick()
 for(let i=0;i<112;i++){
   point(i)
   const q=timeline[i],[x,y,z]=q.foot
   assert.equal(q.unblocked.length,184)
   assert.equal(q.hits.length,48)
   let count=0,inview=0
   holes.forEach((h,j)=>{
      assert.equal(q.hits[j]===null,q.unblocked[136+j]==='1')
      const [u,v]=q.xy[j]
      if(!h[4]&&!q.hits[j]){
         count++
         if(u>=0&&u<1280&&v>=0&&v<720)inview++
      }
   })
   assert.equal(q.windows,count);assert.equal(q.inview,inview)
   assert.equal(get('total').textContent,String(count))
   assert.equal(get('tp').textContent,'/tp @s '+(x+.5)+' '+y+' '+(z+.5)+' '+q.yaw+' '+q.pitch)
   assert(get('inframe').textContent.includes(' '+q.inview+' '))
   assert(get('picture').src.endsWith('/'+String(i).padStart(3,'0')+'.webp'))
   assert(fs.existsSync(at(get('picture').src)))
   assert.equal(get('other').hidden,mode!=='split')
   if(mode==='split'){assert(fs.existsSync(at(get('other').src)));assert(Number(get('edge').value)>10&&Number(get('edge').value)<90);assert(get('other').style.clipPath.includes(String(100-Number(get('edge').value))+'%'))}
   if(i)assert.equal(q.foot.reduce((s,k,j)=>s+Math.abs(k-timeline[i-1].foot[j]),0),1)
 }
}
assert.deepEqual([0,2,59,60,111].map(i=>timeline[i].windows),[27,24,43,46,46])
get('split').onclick();get('edge').value='17';get('edge').oninput();point(60);assert.equal(get('edge').value,'17');get('fitEdge').onclick();assert(Number(get('edge').value)<50);get('day').onclick()
get('mark').onclick()
assert(get('markers').innerHTML.includes('circle'))
for(let j=0;j<48;j++){
 point(0)
 get('inspect').onchange({target:{value:String(j)}})
 assert(get('answer').textContent.includes('第 '+first(j)+' 步'))
 get('reveal').onclick()
 assert.equal(get('here').textContent,String(first(j)))
 get('clear').onclick()
 assert(get('reveal').disabled)
}
get('dots').onclick({target:{hasAttribute:()=>true,getAttribute:()=> '1'}})
assert.equal(get('inspect').value,'1')
for(const step of stops){
 get('stop'+step[0]).onclick()
 assert.equal(get('here').textContent,String(step[0]))
 assert.equal(get('cue').textContent,step[2])
}
get('play').onclick()
for(let i=0;i<111;i++)playing()
assert(!playing&&get('here').textContent==='111')
events.keydown({key:'ArrowLeft',preventDefault(){},target:{tagName:'BODY'}})
assert.equal(get('here').textContent,'110')
get('prev').onclick();get('next').onclick()
assert.equal(get('here').textContent,'110')
for(let v of [106,116,126,136,146]){
 get('cut').value=String(v);get('cut').onchange()
 assert.equal(get('rows').innerHTML.split('<tr>').length,3)
 assert(get('ink').innerHTML.includes('八丈'))
 assert(get('residual').textContent.includes('0.09'))
}
get('traces').onclick();assert(!get('ink').innerHTML)
get('zoom').onclick();assert(get('scaleview').getAttribute('viewBox').endsWith('598'))
for(const i of [253,255,273])assert(html.includes('/function ywalk:go/'+i))
get('copy').onclick().then(()=>{
 assert.equal(copied,get('tp').textContent)
 console.log('PASS Street UI 112 steps 4 modes 48 openings 5 thresholds 3 commands',stops.length)
})
