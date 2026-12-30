const fs=require('node:fs'),z=require('node:zlib'),vm=require('node:vm'),path=require('node:path');
const base=path.join('tmp','audit'+process.argv[2],'步行网络',process.argv.includes('java')?'Java':'');
const file=f=>fs.readFileSync(path.join(base,f));
const read=f=>JSON.parse(file(f));
const raw=z.inflateSync(file('线路网.deflate'));
const q=read('路签.json'),xy=read('近邻.json');
const c={self:{},console};vm.createContext(c);vm.runInContext(fs.readFileSync(path.join(__dirname,'..','web','walkfind.js'),'utf8')+'\nself.engine={readraw,shortest,point,step,pick,audit,guided,gap:q=>{gaps=q}}',c);
const g=c.self.engine;let gaps=Object.fromEntries(xy.map(([i,j,a,b,d])=>[i+'-'+j,[a,b]]));g.gap(gaps);
g.readraw(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.length));
let edges=g.audit();if(edges!==read('网格验证.json').edges)throw Error('edges');console.log('symmetric',edges);
let count=0;
for(let [n,title,ends,ids,u,v,d]of q.tracks){
 let p=g.guided(u,v,d).points;if(p[0][3]!==u||p.at(-1)[3]!==v||p.length!==d.length+1)throw Error(String(n));count+=d.length;
}
console.log('walks',q.tracks.length,count);
let routes=[],r=new Map(q.rows.map(t=>[t[0],t[4]]));
for(let [a,b]of [[368,358],[232,189],[357,358],[1457,1458],[194,1457],[880,890],[61,1134],[335,346],[1,780],[1,906],[1460,1460]]){
 for(let plain of [false,true]){
 let ts=Date.now(),p=g.shortest(r.get(a),r.get(b),plain),L=Date.now()-ts;
 console.log([a,b].join('-'),plain,p.points?.length-1||p.gap?.map(t=>t.slice(0,3))||0,p.visited??0,L);
 if(p.points){let pp=p.points.map(t=>t.slice(0,3));routes.push({a,b,plain,points:pp});}
 }
}
fs.writeFileSync(path.join(base,'样本.json'),JSON.stringify(routes));
