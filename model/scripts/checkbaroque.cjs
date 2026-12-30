'use strict';
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const base=path.resolve(process.argv[2]),top='洋门与夹道',root=path.join(base,top),read=s=>fs.readFileSync(path.join(root,s)),txt=s=>read(s).toString('utf8'),digest=b=>crypto.createHash('sha256').update(b).digest('hex'),hash=s=>digest(read(s));
const ctx={window:{}};
vm.runInNewContext(txt('回读.js'),ctx,{timeout:2000});
const d=JSON.parse(JSON.stringify(ctx.window.BAROQUE)),m=d.mesh,r=d.route;
const html=fs.readFileSync(path.join(base,top+'.html'),'utf8'),js=txt('洋门.js');
for(const name of ['洋门','投影','光照'])new vm.Script(txt(name+'.js'));
const ids=[...html.matchAll(/\bid="([^"]+)"/g)].map(t=>t[1]);
assert.equal(ids.length,new Set(ids).size);
for(const hit of js.matchAll(/(?<![.\w])(?:\$|put|act|pair|mark|add)\('([a-zA-Z0-9]+)'[,)]/g))assert.ok(ids.includes(hit[1]),hit[1]);
for(const match of html.matchAll(/(?:src|href)="([^"]+)"/g)){
 let s=match[1];if(s.startsWith('data:'))continue;
 if(s[0]==='#')assert.ok(ids.includes(s.slice(1)),s);
 else assert.ok(!/^(?:http|file|\/|\.\.)/.test(s)&&fs.statSync(path.join(base,s.split('#')[0])).isFile(),s)
}
const raw=Buffer.from(m.data,'base64');assert.equal(digest(raw),m.sha);assert.equal(raw.length,48*m.n);
assert.equal(m.n,16616);assert.equal(d.meta.corners,8*9862);assert.ok(d.meta.error<.000006);
let parts=Array(6).fill(0),layers=Array.from({length:2},()=>Array(26).fill(0));
const pigments=Buffer.from(d.pigments,'base64');
assert.equal(pigments.length,m.n);
for(let b=0;b<raw.length;b+=48){
 let x=raw.readFloatLE(b),g=raw[b+43],k=raw.readFloatLE(b+44);
 assert.ok(g<=25&&Number.isInteger(k)&&k>=0&&k<6);
 assert.equal(x<1e-10,k%2===0);assert.equal(g>=21,k>=4);parts[k]++;layers[k%2][g]++;
 let f=Array.from({length:10},(_,j)=>raw.readFloatLE(b+4*j));
 assert.ok(f.every(Number.isFinite)&&Math.min(...f.slice(3,6))>0&&Math.abs(Math.hypot(...f.slice(6))-1)<1e-5);
 assert.equal(raw.subarray(b+40,b+43).toString('hex'),d.shades[pigments[b/48]][1])
}
assert.deepEqual(parts,m.parts);assert.deepEqual(parts,[4104,4104,827,827,3351,3403]);
assert.deepEqual(layers[0].slice(0,21),layers[1].slice(0,21));assert.deepEqual(layers[0].map((k,i)=>k+layers[1][i]),m.groups);
assert.deepEqual(d.openings.map(t=>t.clear),[3.568,3.568,2.55167,2.55167]);
assert.equal(d.frames.length,42);assert.equal(d.plates.length,43);assert.equal(d.refs.length,17);
assert.equal(new Set(d.refs.map(t=>t.book)).size,6);assert.equal(new Set(d.refs.map(t=>t.book+'/'+t.page)).size,9);
assert.equal(hash('门径.webp'),d.plan.sha);assert.deepEqual(d.plan.origin,[4204.5,697.5]);assert.equal(d.plan.width,133);
for(let s of d.refs){assert.equal(s.web,hash('图证/'+s.key+'.webp'));assert.ok(/^[0-9a-f]{64}$/.test(s.rawhash));let [x,y,X,Y]=s.rect;assert.ok(x>=0&&y>=0&&X<=s.sourceSizes[0]&&Y<=s.sourceSizes[1]&&X>x&&Y>y)}
for(let s of d.plates)assert.equal(s.sha,hash('细部/'+s.key+'.webp'));
assert.equal(new Set(d.plates.map(t=>t.kind)).size,22);
const dist=(p,q)=>Math.hypot(...p.map((x,j)=>x-q[j]));
let comparisons=0,photos=0,steps=0;
for(let [k,p] of d.plots.entries()){
 assert.equal(p.side,k);assert.equal(p.points.length,40);
 for(let tag of ['','2']){
  let l=tag?p.perspective:p,offsets=[];
  assert.equal(l.sha,hash('细部/'+l.key+'.webp'));
  assert.deepEqual([l.width,l.height],d.refs[1+k].sizes);
  let A=l.angle*Math.PI/180,H=l.pitch*Math.PI/180;
  for(let [n,q]of p.points.entries()){
   assert.equal(q.id,n);
   let [x,y,z]=q.point.map((v,i)=>(v-m.origin[i])*(i===1?1:-1)-l.focus[i]);
   let nx=Math.cos(A)*x-Math.sin(A)*z,dz=Math.sin(A)*x+Math.cos(A)*z;
   let ny=Math.cos(H)*y-Math.sin(H)*dz,scale=tag?l.f/(l.eye-dz):l.scale;
   let point=[l.offset[0]+scale*nx,l.offset[1]-scale*ny],first=q['first'+tag];
   assert.ok(dist(point,q['project'+tag])<.001);assert.ok(Math.abs(dist(point,q.source)-q['offset'+tag])<.001);
   if(first>=0){assert.equal(raw.readFloatLE(48*first+44),k);assert.equal(d.units[raw[first*48+43]],q['nearest'+tag])}
   if(n>1)offsets.push(q['offset'+tag]);comparisons++
  }
  offsets.sort((a,b)=>a-b);assert.ok(Math.abs(l.median-(offsets[18]+offsets[19])*.5)<.006);assert.ok(Math.abs(l.maximum-offsets.at(-1))<.006);
 }
}
const history=d.changes.before,results=d.changes.results;
assert.equal(hash('第47至48版洋门对读.csv'),results.sha);
assert.equal(txt('第47至48版洋门对读.csv').trim().split(/\r?\n/).length,161);
assert.equal(txt('第47版洋门量读.csv').trim().split(/\r?\n/).length,73);
const med=values=>{let a=values.slice().sort((a,b)=>a-b);return(a[a.length/2-1]+a[a.length/2])/2};
for(let [k,u]of history.entries()){
 const v=d.plots[k];assert.equal(u.points.length,36);
 for(let [kind,tag]of ['','2'].entries()){
  let a=tag?u.perspective:u,b=tag?v.perspective:v;
  assert.equal(a.sha,hash('细部/'+a.key+'.webp'));
  for(let f of ['width','height','focus','offset','scale','angle','pitch','f','horizon'])assert.deepEqual(a[f],b[f]);
  let q=results.summaries[2*k+kind];
  let values=points=>points.map(t=>t['offset'+tag]);
  for(let [j,base]of [u,v].entries()){
   assert.ok(Math.abs(med(values(base.points.slice(2,36)))-q.common[j][0])<=.00051);
   assert.ok(Math.abs(med(values(base.points.slice(10,16)))-q.tabs[j][0])<=.00051)
  }
  assert.ok(Math.abs(med(values(v.points.slice(36)))-q.end[0])<=.00051);
  assert.ok(q.tabs[1][0]<q.tabs[0][0]);
  for(let [j,p]of u.points.entries()){
   let t=v.points[j];assert.deepEqual(t.source,p.source);assert.equal(t.label,p.label);
   if(j<10||j>15)assert.deepEqual(t['project'+tag],p['project'+tag]);
   assert.ok(Math.abs(dist(p.source,p['project'+tag])-p['offset'+tag])<.002)
  }
 }
}
console.log('PASS Baroque historical',results.sha);
for(let [k,t]of r.entries()){
 let q=d.supports[k];assert.equal(t.no,724+k);assert.equal(t.steps,k?148:132);assert.ok(t.path.length===t.steps+1&&t.path.length===q.solids.length);
 assert.equal(t.stops.length,10);assert.deepEqual(q.go,[1447+2*k,1448+2*k].map(i=>'/function ywalk:go/'+i));let rise=0;
 for(let [i,s]of t.path.entries()){
   let [x,y,z]=s;
   if(i){let [u,v,w]=t.path[i-1];assert.equal(Math.abs(x-u)+Math.abs(w-z),1);assert.ok(Math.abs(y-v)<=.5);if(y>v)rise++}
   assert.ok(!['air','dirt','grass_block','barrier','water'].includes(q.solids[i]));assert.ok(q.states[i].startsWith(q.solids[i]));
   if(i>97)assert.ok(['polished_andesite','polished_diorite','smooth_stone'].includes(q.solids[i]));steps++
 }
 assert.equal(rise,14);assert.equal(t.path[58][1],74);assert.equal(t.path[90][1],71);assert.deepEqual(t.path.at(-1),[k?4193:4231,69,728])
}
for(let [i,t] of d.frames.entries()){
 assert.deepEqual(t.modes,['java','plain','eve']);
 for(let md of t.modes){assert.equal(t.files[md],hash('机位/'+t.key+'-'+md+'.webp'));photos++}
 if(i<34){
  assert.equal(t.side,Number(i>=17));assert.equal(t.walk,724+t.side);assert.deepEqual(t.foot,r[t.side].path[t.station]);
  assert.equal(t.clear,27);assert.equal(t.target.n,25);assert.equal(t.target.model,'baroque');assert.equal(t.target.item,d.units[t.group]);
  assert.equal(t.cmd,'/function ygates:at/'+t.key);
  assert.equal(raw[48*t.target.idx+43],t.group);
 }else assert.ok(!t.cmd)
}
assert.deepEqual([steps,comparisons,photos],[282,160,126]);
for(let [fn,n]of [['夹道脚位',283],['洋门量读',81]])assert.equal(txt(fn+'.csv').trim().split(/\r?\n/).length,n);
let atlas=fs.readFileSync(path.join(base,'atlas.js'),'utf8');assert.equal(atlas.split('洋门与夹道.html').length,2);
console.log('PASS Baroque UI',m.n,comparisons,34,photos,steps,d.plates.length,d.refs.length,hash('回读.js'));
