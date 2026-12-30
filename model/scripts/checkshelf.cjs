/* Exercise offline archive navigation and every source entry without desktop access. */
const fs=require('fs'),vm=require('vm'),assert=require('assert/strict'),path=require('path')
const base=path.resolve(process.argv[2])
const html=fs.readFileSync(path.join(base,'资料回查.html'),'utf8'), data=fs.readFileSync(path.join(base,'舆图.js'),'utf8').trim()
const u=JSON.parse(data.slice('window.GARDEN='.length,-1))
const script=html.split('<script>').pop().split('</script>')[0],cat=html.split('id="catalog">')[1].split('</script>')[0]
const obj={},els=id=>obj[id]??=( {id,value:'',innerHTML:'',textContent:'',querySelector(){return null},scrollIntoView(){},getBoundingClientRect(){return {top:0}}} )
els('catalog').textContent=cat
const env=vm.createContext({document:{getElementById:els},location:{hash:''},window:{addEventListener(){}},matchMedia:()=>({matches:false})})
vm.runInContext(script,env)
const run=cmd=>vm.runInContext(cmd,env)
assert.equal(run('C.length'),1441)
assert.equal(els('result').textContent,'找到 1441 件')
assert.equal(run('chosen'),3)
let links=0,total=0,others=0
const rows=JSON.parse(cat)
for(let i=0;i<rows.length;i++){
 const r=rows[i]
 assert.equal(r.i,i)
 assert.equal(r.href,u.works[i].href)
 assert.equal(r.sha,u.works[i].sha)
 els('find').value='#'+i
 assert.equal(run('find().map(q=>q.i).join()'),String(i))
 run('view('+i+')')
 const here=els('record').innerHTML
 assert(here.includes(r.sha)&&here.includes('打开原件'))
 total+=r.vis.length
 others+=r.alt.length
 for(let [page,key,word] of r.vis.concat(r.alt)){
  let [kind,n]=key.split('-')
  const m=(kind==='main'?u.pts:u.objects)[Number(n)-1]
  assert(m&&(+n===(m.no??m.id)),key)
  assert(m.name===word||u.copper.some(q=>q.title===word&&q.no===m.no)||r.alt.some(q=>q[1]===key&&q[2]===word),word)
  assert(here.includes('三园漫游.html#'+key))
  assert(page===0||page<=r.pages&&here.includes('#page='+page+'"'),page)
 }
 for(let [j,k,p]of r.pairs){
  assert(rows[k].pairs.some(v=>v[0]===p&&v[1]===i&&v[2]===j))
  assert(here.includes('href="#'+String(k).padStart(3,'0')+'"'))
  links++
 }
}
assert.equal(links,1348)
assert.deepEqual(rows[589].group,[794])
assert(rows[910].note.includes('第 96、99 文件页'))
for(let i=898;i<1441;i++){
 const r=rows[i]
 assert(r.title.startsWith('园')&&r.file.includes('圆明园遗址公园·学术资料'))
 for(const v of r.group)assert(rows[v].group.includes(i)&&rows[v].title.slice(0,4)===r.title.slice(0,4))
}
for(let i=589;i<=897;i++){
 const r=rows[i]
 assert(r.title.startsWith('Y')&&r.file.includes('故宫博物院公开资料·三园'))
 for(const v of r.group)assert(rows[v].group.includes(i))
}
for(const q of ['Y001','Y010','Y054','书00004168']){
 els('find').value=q
 assert(run('find().length')>0,q)
}
run('clearAll()')
for(const q of ['泽兰堂','熙春洞','铜版','万花阵','爱山楼','四十景','清音阁']){
 els('find').value=q
 assert(run('find().length')>0,q)
}
run('clearAll()')
for(const key of ['how','kind']){
 let tag=key==='how'?'use':'group'
 for(let type of new Set(rows.map(r=>r[key]))){
  els(tag).value=type
  assert.equal(run('find().length'),rows.filter(t=>t[key]===type).length)
 }
 els(tag).value=''
}
console.log('PASS sources',rows.length,'direct',total,'linked',others,'page links',links)
