'use strict';
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const base=path.resolve(process.argv[2]),top='方塔与盆树',root=path.join(base,top),read=s=>fs.readFileSync(path.join(root,s)),txt=s=>read(s).toString('utf8'),digest=b=>crypto.createHash('sha256').update(b).digest('hex'),hash=s=>digest(read(s));
const ctx={window:{}};
vm.runInNewContext(txt('回读.js'),ctx,{timeout:2000});
const d=JSON.parse(JSON.stringify(ctx.window.OBELISK)),m=d.mesh,r=d.route;
const html=fs.readFileSync(path.join(base,top+'.html'),'utf8'),js=txt('方塔.js');
for(const name of ['方塔','投影','光照'])new vm.Script(txt(name+'.js'));
const ids=[...html.matchAll(/\bid="([^"]+)"/g)].map(t=>t[1]);
assert.equal(ids.length,new Set(ids).size);
for(const hit of js.matchAll(/(?:\$|put|act|pair|mark|add)\('([a-zA-Z0-9]+)'[,)]/g))assert.ok(ids.includes(hit[1]),hit[1]);
for(const match of html.matchAll(/(?:src|href)="([^"]+)"/g)){
 let s=match[1];if(s.startsWith('data:'))continue;
 if(s[0]==='#')assert.ok(ids.includes(s.slice(1)),s);
 else assert.ok(!/^(?:http|file|\/|\.\.)/.test(s)&&fs.statSync(path.join(base,s.split('#')[0])).isFile(),s)
}
const raw=Buffer.from(m.data,'base64');assert.equal(digest(raw),m.sha);assert.equal(raw.length,48*m.n);
assert.equal(m.n,9452);assert.equal(d.meta.corners,8*9422);assert.ok(d.meta.error<.000006);
let parts=Array(4).fill(0),layers=Array.from({length:2},()=>Array(22).fill(0));
for(let b=0;b<raw.length;b+=48){
 let x=raw.readFloatLE(b),g=raw[b+43],k=raw.readFloatLE(b+44);
 assert.ok(g<=21&&Number.isInteger(k)&&k>=0&&k<4);
 assert.equal(x<0,k%2===0);assert.equal(g===21,k>1);parts[k]++;layers[k%2][g]++;
 let f=Array.from({length:10},(_,j)=>raw.readFloatLE(b+4*j));
 assert.ok(f.every(Number.isFinite)&&Math.min(...f.slice(3,6))>0&&Math.abs(Math.hypot(...f.slice(6))-1)<1e-5)
}
assert.deepEqual(parts,m.parts);assert.deepEqual(parts,[4711,4711,15,15]);assert.deepEqual(layers[0],layers[1]);assert.deepEqual(layers[0].map(k=>2*k),m.groups);
for(let p of [...d.plates,...d.plots])assert.equal(hash('细部/'+p.key+'.webp'),p.sha);
for(let a of d.refs)assert.equal(hash('图证/'+a.key+'.webp'),a.web);
assert.equal(new Set(d.refs.map(t=>t.book)).size,6);
assert.equal(txt('盆距试排.csv').trim().split(/\r?\n/).length,177);
let pts=0;
for(const t of d.plots){
 let a=t.angle*Math.PI/180,b=t.pitch*Math.PI/180;
 const right=[Math.cos(a),0,-Math.sin(a)],up=[-Math.sin(a)*Math.sin(b),Math.cos(b),-Math.cos(a)*Math.sin(b)];
 assert.equal(t.points.length,27);assert.equal(t.side,t.source==='east'?0:1);
 for(let p of t.points){
  let v=p.point.map((q,j)=>(q-m.origin[j])*(j===1?1:-1)-t.focus[j]);
  let dist=N=>N.reduce((s,n,i)=>s+n*v[i],0)*t.scale;
  let X=t.offset[0]+dist(right),Y=t.offset[1]-dist(up);
  assert.ok(Math.abs(p.project[0]-X)<.00051&&Math.abs(p.project[1]-Y)<.00051);
  assert.ok(Math.abs(Math.hypot(X-p.source[0],Y-p.source[1])-p.offset)<.00051);
  assert.equal(raw.readFloatLE(48*p.first+44),t.side);assert.equal(d.units[raw[48*p.first+43]],p.nearest);pts++
 }
}
let checked=new Set();
assert.equal(d.ribbon.csv,hash('花带逐段定位.csv'));assert.equal(txt('花带逐段定位.csv').trim().split(/\r?\n/).length,221);
for(let [k,arm] of d.ribbon.tours.entries()){
 assert.equal(arm.lines.length,14);assert.equal(arm.old,hash('细部/overlay48-'+k+'.webp'));
 assert.equal(arm.now,d.plots[k].sha);assert.equal(arm.anchor.offset,d.plots[k].points[26].offset);assert.ok(arm.anchor.offset<8&&arm.prev.offset>65);
 for(let l of arm.lines){
   assert.equal(l.source.length,l.entities.length+1);assert.equal(l.project.length,l.entities.length);
   for(let id of l.entities){assert.ok(!checked.has(id)&&id>=0&&id<9422);checked.add(id)}
 }
}
assert.equal(checked.size,220);assert.equal(pts,54);assert.equal(txt('方塔量读.csv').trim().split(/\r?\n/).length,55);
let count=0,shots=0;
for(let [i,t] of d.frames.entries()){
 for(let light of t.modes){assert.equal(hash('机位/'+t.key+'-'+light+'.webp'),t.files[light]);shots++}
 if(i>=24){assert.equal(t.cmd,undefined);continue}
 assert.equal(t.side,Math.floor(i/12));assert.equal(t.cmd,'/function yobel:at/'+t.key);assert.equal(t.target.part,t.name);
 assert.ok(t.target.n===25&&t.clear===27);
 assert.equal(t.title,d.frames[(i+12)%24].title);
 for(let j=0;j<3;j++)assert.ok(Math.abs(t.eye[j]-t.foot[j]-(j===1?1.62:.5))<.0001);
 count++
}
assert.equal(count,24);assert.equal(shots,54);assert.equal(r.steps,84);assert.equal(r.stations.length,10);
for(let i=1;i<r.path.length;i++)assert.equal(Math.hypot(...r.path[i].map((v,j)=>v-r.path[i-1][j])),1);
for(let [i,n] of r.index.entries())assert.deepEqual(r.path[n],d.frames.find(t=>t.key===r.stations[i]).foot);
assert.equal(r.path.length,r.steps+1);
console.log('PASS Obelisk UI',m.n,pts,count,shots,r.steps,d.plates.length,d.refs.length,hash('回读.js'));
