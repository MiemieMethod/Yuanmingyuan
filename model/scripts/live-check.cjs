// Compare documented MCP site.sample observations with the GMV1 volumes used for the commits.
const fs=require("node:fs"),zlib=require("node:zlib"),path=require("node:path"),crypto=require('node:crypto');
const cwd=path.resolve(__dirname,"..");process.chdir(cwd);
const {stage,series}=JSON.parse(fs.readFileSync(process.argv[2]||"tmp/live/studio16.json","utf8"));
const by=new Map(stage.plan.units.map(s=>[s.id,s]));
const alias=state=>state==="minecraft:grass"?"minecraft:short_grass":state.replace(/^minecraft:chain(?=$|\[)/,"minecraft:iron_chain");
let mismatches=0,count=0,all=0;
for(const u of series) {
 if(fs.existsSync("PAUSE"))throw Error("暂停");
 const raw=fs.readFileSync(u.folder+'/'+u.id+'.gmv.gz');
 if(crypto.createHash("sha256").update(raw).digest("hex")!==u.digest)throw Error("校验不符 "+u.id);
 const bf=zlib.gunzipSync(raw);
 let j=4;
 const number=()=>{j+=2;return bf.readUInt16LE(j-2)};
 const table=()=>Array.from({length:number()},()=>{const n=number();j+=n;return bf.toString("utf8",j-n,j)});
 const pal=table().map(alias),parts=table(),sz=bf.readUInt32LE(j);j+=4;
 const runs=new Uint16Array(bf.buffer.slice(bf.byteOffset+j,bf.byteOffset+bf.byteLength));
 if(sz*6!==runs.length)throw Error("bad runs");
 const hist={};
 const todo=new Map(u.saved.map(r=>[r.p.map((x,k)=>x-by.get(u.id).origin[k]).join(),r]));
 for(let t=0;t<runs.length;t+=6) {
  const s=pal[runs[t+4]];hist[s]=(hist[s]||0)+runs[t+3];all+=runs[t+3];
  if(todo.size){
   const k=[runs[t],runs[t+1],runs[t+2]].join();
   const q=todo.get(k);if(q){
    if(q.state!==s||q.unitId!==u.id)throw Error("sample "+u.id+" "+k+" "+s+" "+q.state);
    todo.delete(k);count++;
   }
  }
 }
 if(todo.size)throw Error("未找到 "+u.id);
 const diff=[...new Set(Object.keys(u.materials).concat(Object.keys(hist)))].filter(s=>hist[s]!==u.materials[s]);
 mismatches+=diff.length;
 console.log(u.id,u.cells,Object.keys(hist).length,diff.length,diff.slice(0,8).map(s=>[s,hist[s],u.materials[s]]))
}
console.log("计数",all,"采样",count,"材质偏差",mismatches);
if(mismatches||series.length!==by.size)process.exitCode=1;
