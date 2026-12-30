'use strict';
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict'),hash=require('node:crypto');
const root=process.argv[2],read=f=>fs.readFileSync(path.join(root,f),'utf8'),directory='万花阵/';
let data=read(directory+'底本.js');
const M=JSON.parse(data.slice(data.indexOf('=')+1,data.indexOf(';\n')>=0?data.indexOf(';\n'):data.lastIndexOf(';')));
const {table,tests,routes,views,pairs}=M;
const room=Buffer.from(M.model,'base64');
assert.equal(room.length%24,0);
let detailed=0,sheet=0;
for(let p=0;p<room.length;p+=24){
 const s=room[p+23];if(s===7)detailed++;if(s===8)sheet++;
 assert.ok(room.readUInt16LE(p+6)>0&&room.readUInt16LE(p+8)>0&&room.readUInt16LE(p+10)>0);
 const q=Math.hypot(...[12,14,16,18].map(k=>room.readInt16LE(p+k)));
 assert.ok(Math.abs(q-32000)<1.2);
}
assert.equal(detailed,1086);assert.equal(sheet,1);
const html=read('万花阵.html'),assets=fs.readdirSync(path.join(root,directory));
assert.ok(read('三园漫游.html').includes('href="万花阵.html"'));
assert.ok(read('atlas.js').includes('href="万花阵.html"'));
for(let v of views){
 for(const [flag,suffix] of [['',''],['a','-old'],['c','-coarse'],['d','-dusk']]){
  if(!v[7].includes(flag))continue;
  assert.ok(assets.includes(v[0]+suffix+'.webp'));
 }
}
for(const r of pairs)assert.ok(assets.includes(r[1]+'.webp')&&views.some(v=>v[0]===r[4]));
const idTags=Array.from(html.matchAll(/\sid="([^"]+)"/g),m=>m[1]);
assert.equal(idTags.length,new Set(idTags).size);
const ctxt=new Proxy({},{get:(o,p)=>o[p]||(()=>{})});
function element(k){return {id:k,add(){},addEventListener(){},setAttribute(k,v){this[k]=v},getContext(){return ctxt},classList:{toggle(){}},
 querySelector(){return this},src:'',add(){},naturalWidth:400,clientHeight:600,clientWidth:700,hidden:false,style:{},dataset:{},checked:true,
 scrollIntoView(){},focus(){},value:k==='onion'?60:0};}
let elements=Object.fromEntries(idTags.map(i=>[i,element(i)]));
const document={getElementById:k=>{assert.ok(k in elements,k);return elements[k]},querySelectorAll:()=>[],addEventListener(){}};
const ctx={MAZE:M,location:{hash:''},document,window:{addEventListener(){}},Option:class{},mazeRoom:()=>()=>{},cancelAnimationFrame(){},requestAnimationFrame(){},test:null};
const code=read(directory+'导览.js').replace(/\}\)\(\);\s*$/,`test={choose,stepTo,pair,showCamera,markTrial,blocked,slot,pt,hint,ask,move,jump,view:()=>({mode,camera,step,rev,free,kind})};})();`);
vm.runInNewContext(code,ctx);const app=ctx.test;
assert.ok(app);
app.jump('map');let lines=0;
for(let k=0;k<routes.length;k++)for(let rev of [false,true]){
 let r=routes[k];app.choose(k,rev);
 for(let j=0;j<=r.length;j++){
  app.stepTo(j);
  const idx=rev?r.length-j:j;
  assert.equal(String(app.pt()),String(r.points[idx]));
  assert.equal(app.slot(),r.index[idx]);
  assert.equal(elements.copy.textContent,'/function ywalk:go/'+(r.id*2-1+Number(rev)));
  if(r.index[idx]>=0)assert.equal(String(table[r.index[idx]].slice(0,3)),String(app.pt()));
  if(j)lines++;
 }
}
let walks=0;
for(let k=0;k<4;k++){
 app.choose(k);const count=routes[k].length;
 for(let j=0;j<count;j++){
   assert.equal(table[app.slot()][3],count-j);
   app.ask();app.move('forward');walks++;
 }
 assert.equal(app.slot(),0);assert.ok(app.hint().includes('亭心'));
}
let dead=0;
for(let i=0;i<tests.length;i++){
 let t=tests[i];app.markTrial(i);
 let v=app.blocked(i);
 if(t.links){
  assert.equal(v[0],table[0]);
  assert.equal(String(v.at(-1).slice(0,3)),String(t.probe));
  const [x,z,X,Z]=t.cut;
  for(const [u,h,q] of v)assert.ok(u<x||u>X||q<z||q>Z);
 }else{dead++;assert.equal(v.length,t.size);}
 elements.visit.onclick();assert.equal(String(app.pt().slice(0,3)),String(t.probe));
}
assert.equal(dead,7);
for(let i=0;i<pairs.length;i++){app.pair(i);elements.see.onclick();assert.ok(elements.poster.src.includes('/'+pairs[i][4]+'.webp'));}
let snaps=0;
for(let j=0;j<views.length;j++){
 app.showCamera(j);snaps++;
 for(const [flag,k]of [['a','-old'],['c','-coarse']])if(views[j][7].includes(flag)){app.showCamera(j,k);assert.ok(elements.poster.src.endsWith(k+'.webp'));snaps++;}
 if(views[j][7].includes('d')){app.showCamera(j);elements.night.onclick();assert.ok(elements.poster.src.endsWith('-dusk.webp'));snaps++;elements.night.onclick();}
}
let steps=0,pairings=0,map=new Map();
for(let [i,r]of table.entries()){
 const k=r[0]+','+r[2];if(map.has(k)){assert.notEqual(map.get(k),r[1]);pairings++;}
 map.set(k,r[1]);
 if(!i)continue;
 let v=r[5+r[4]];assert.ok(v>=0&&v<i&&table[v][3]===r[3]-1);
 for(let k=0;k<4;k++){let u=r[5+k];if(u>=0){assert.equal(table[u][5+(k+2)%4],i);steps++;}}
}
assert.equal(pairings,202);
console.log('PASS Maze UI',table.length,'feet',pairings,'levels',lines,'steps',walks,'hints',dead,'blind',snaps,'photos',pairs.length,'pairs',room.length/24,'instances',hash.createHash('sha256').update(room).digest('hex'));
