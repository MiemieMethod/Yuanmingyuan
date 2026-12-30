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
for(let [a,b]of [[368,358],[232,189],[357,358],[1457,1458],[194,1457],[880,890],[61,1134],[335,346],[1,780],[1,906],[1460,1460],[353,273],[353,269],[1459,269],[61,63],[421,1386],[181,169],[828,825],[335,338],[1461,1463],[1462,1464],[1463,284],[1463,1471],[1464,314],[1465,1466],[1468,190],[1469,1470],[1469,235],[1471,320],[273,317],[441,502],[230,235],[357,321],[725,1254],[1039,1039],[120,212],[110,1481],[1477,1480],[1478,1479],[1165,1473],[1485,554],[554,998],[1488,598],[1490,1491],[1492,1493],[1494,1495],[1494,1496],[1496,1498],[1497,1498],[1499,1500],[1500,1501],[1502,1503],[1502,1505],[1505,1506],[1506,1508],[1509,880],[1511,1510],[1512,1513],[1512,999],[1513,1501]]){
 for(let plain of [false,true]){
 let ts=Date.now(),p=g.shortest(r.get(a),r.get(b),plain),L=Date.now()-ts;
 console.log([a,b].join('-'),plain,p.points?.length-1||p.gap?.map(t=>t.slice(0,3))||0,p.visited??0,L);
 if(p.points){let pp=p.points.map(t=>t.slice(0,3));routes.push({a,b,plain,points:pp});}
 }
}
fs.writeFileSync(path.join(base,'样本.json'),JSON.stringify(routes));

for(const [id,num,endX,endY,endZ,x,y,zz] of [[1001,1912,1860,71,1205,824,69,1143],[1043,806,2300,70,2646,2104,69,2144],[1053,475,3308,69,2745,2984,69,2716],[1054,304,3190,70,3011,3316,69,3095],[1059,230,4263,70,3249,4158,70,3146]]){
const pair=q.tracks.find(x=>x[0]===id)
if(!pair||pair[6].length!==num)throw Error('track '+id+' missing')
const lines=g.guided(pair[4],pair[5],pair[6]).points.reverse();
const html=fs.readFileSync(path.join(__dirname,'..','web','seekwalk.html'),'utf8')
const n=html.slice(html.indexOf('function nudge('),html.indexOf('function details('));
const body=html.slice(html.indexOf('const body=',html.indexOf('function download(')),html.indexOf('let uri=',html.indexOf('function download(')))
if(!n.includes("return '到达'")||!body.includes('下一步'))throw Error('changed exporter')
const csv=vm.runInNewContext(n+'\n'+body+'\nbody',{lines})
if(csv.split('\r\n').length!==num+2||!csv.endsWith([num,x,y,zz,'到达'].join(',')))throw Error('length')
fs.writeFileSync(path.join('tmp','field66','check'+id+'.csv'),csv)
console.log('PASS CSV',id,lines.length)

}
