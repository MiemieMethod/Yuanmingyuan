// Load official Archivox modules from the temporary, version-pinned source tree.
// Run using scripts/build-archive.cjs first to bundle only the required codecs.
import fs from "node:fs";
import path from "node:path";
import zlib from "node:zlib";
import {createHash} from "node:crypto";
import {writePage,writePageDirectory} from "./tmp/ref/packages/project-file/src/pageCodec.ts";
import {RecordPool} from "./tmp/ref/packages/masterplan/src/heads.ts";
import {SiteStore} from "./tmp/ref/packages/masterplan/src/siteStore.ts";
import {writeSiteArchive,openSiteArchive} from "./tmp/ref/packages/masterplan/src/siteArchive.ts";
const [folder, target, mode='write']=process.argv.slice(2);
const readJSON=f=>JSON.parse(fs.readFileSync(path.join(folder,f),'utf8'));
const plan=readJSON('site.json'), index=readJSON('units.json');
const entities=fs.existsSync(path.join(folder,'entities.json'))?readJSON('entities.json'):{};
const check=()=>{if(fs.existsSync("PAUSE"))throw new Error("暂停建造");};
const projectName="圆明园三园";
// The live frame is reconstructed from confirmed GMV1 commit sources plus MCP reads.
// Neither the desktop database nor its edit history is read or modified.
const livePath=process.argv[5];
const live=livePath?JSON.parse(fs.readFileSync(livePath,"utf8")):null;
const priorName=live?`宫门与前湖 · 第${live.stage.siteRev}版实测重组`:"宫门与前湖 · 第16版实测重组";
const archiveAlias=(s:string)=>s.replace(/^minecraft:grass(?=$|\[)/,'minecraft:short_grass').replace(/^minecraft:chain(?=$|\[)/,'minecraft:iron_chain');
const priorById=new Map<string,any>(live?.series?.map(v=>[v.id,v])??[]);
if(live&&(live.stage.plan.id!==plan.id||live.stage.plan.units.length!==priorById.size))throw Error("Invalid MCP source site");
function openUnit(id,prior=false) {
    const item=prior?priorById.get(id):index[id];
    const rawFile=fs.readFileSync(path.join(prior?item.folder:folder,id+".gmv.gz"));
    if(createHash("sha256").update(rawFile).digest("hex")!==item.digest)throw new Error("Unverified input "+id);
    const a=zlib.gunzipSync(rawFile);
    if(a.toString('ascii',0,4)!=='GMV1')throw new Error(id);
    let p=4;
    const number=()=>{const k=a.readUInt16LE(p);p+=2;return k;};
    const table=()=>Array.from({length:number()},()=>{const n=number();p+=n;return a.toString('utf8',p-n,p);});
    const palette=table().map(archiveAlias),parts=table();
    const count=a.readUInt32LE(p);
    p+=4;
    if(a.length!==p+12*count||!parts.length)throw new Error('bad table '+id);
    const raw=a.subarray(p);
    const runs=new Uint16Array(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength));
    const pages=new Map<number,Uint16Array>();
    let cells=0;
    for(let k=0;k<runs.length;k+=6) {
        let x=runs[k], y=runs[k+1],z=runs[k+2],end=x+runs[k+3],state=runs[k+4]+1;
        cells+=end-x;
        while(x<end){
            const code=((x>>4)<<16)+((y>>4)<<8)+(z>>4);
            let page=pages.get(code);
            if(!page){page=new Uint16Array(4096);pages.set(code,page);}
            const start=(x&15)+((y&15)<<8)+((z&15)<<4);
            const n=Math.min(16-(x&15),end-x);
            page.fill(state,start,start+n);
            x+=n;
        }
    }
    if(cells!==item.cells)throw new Error('Cell count mismatch '+id);
    return {pages,palette,cells};
}
async function buildUnit(unit,pool,prior=false,revision=1){
    const {pages,palette}=openUnit(unit.id,prior);
    const local=new Map();
    for(const [x,y,z,data] of (prior?[]:entities[unit.id]??[])){
        const code=((x>>4)<<16)+((y>>4)<<8)+(z>>4);
        const index=(x&15)+((y&15)<<8)+((z&15)<<4);
        if(!pages.get(code)?.[index])throw new Error('Missing entity block at '+unit.id+' '+[x,y,z]);
        if(!local.has(code))local.set(code,[]);
        local.get(code).push({index,bytes:new Uint8Array(Buffer.from(data,'base64'))});
    }
    const entries=[];
    const remap=new Uint16Array(palette.length+1),ids=new Uint16Array(4096);
    for(const [code,page] of pages){
        const px=code>>16,py=(code>>8)&255,pz=code&255;
        const pal=[];remap.fill(0);
        for(let i=0;i<4096;i++){
            const v=page[i];
            if(v && !remap[v]){pal.push(palette[v-1]);remap[v]=pal.length;}
            ids[i]=remap[v];
        }
        const ref=await writePage({palette:pal,stateIds:ids,entities:local.get(code)??[]},pool.intern);
        if(ref)entries.push({px,py,pz,page:ref});
    }
    const root=await writePageDirectory(entries,pool.intern);
    const [width,height,length]=unit.territory[0].max.map((k,i)=>k+1-unit.origin[i]);
    return pool.withManifest({format:"VOXPROJ6",version:6,mode:"current",sourceProjectId:unit.projectId,sourceRevision:revision,
        title:unit.name,size:{width,height,length},origin:[0,0,0],expandable:false,currentRoot:root,baseRoot:root,baseId:"current:"+root.hash,
        revision:0,blockRevision:0,cursor:0,latestVersion:0,redo:0,headEditId:null,latestEditId:null});
}
async function makeFrame(layout,pool,prior) {
    const heads=Object.create(null);
    let n=0;
    for(const u of layout.units){
        check();
        const revision=prior?live.stage.units[u.id]:1+(live?.stage.units[u.id]??0);
        const project=await buildUnit(u,pool,prior,revision);
        heads[u.id]=await pool.head(project,revision);
        if(++n%8===0||n===layout.units.length)console.log("录入",n,layout.units.length,pool.count);
    }
    const incremented=live?live.stage.siteRev+1:0;
    const siteRev=prior?live.stage.siteRev:process.argv[6]?Number(process.argv[6]):incremented;
    if (!Number.isSafeInteger(siteRev)||(!prior && siteRev<incremented)) throw new Error("Archive revision precedes previous snapshot");
    return new SiteStore({plan:layout,siteRev,heads,content:Object.create(null),name:projectName},pool);
}
async function save(file) {
    const pool=new RecordPool();
    let previous=live?await makeFrame(live.stage.plan,pool,true):null;
    let site;
    if(mode==='baseline'){
        if(!previous)throw Error("缺少已验证的原工程记录");
        site=previous
    }else{
        const game=await makeFrame(plan,pool,false);
        if(previous){
            previous.snapshot(priorName);
            site=new SiteStore(game.frame,pool,previous.snapshots())
        }else site=game;
    }
    console.log('全量建档',site.frame.plan.id,pool.count,site.snapshots().size);
    const fd=fs.openSync(file,'wx');
    const receipt=await writeSiteArchive(site,{
        async write(bytes){check();let i=0;while(i<bytes.length)i+=fs.writeSync(fd,bytes,i,bytes.length-i);},
        async finish(){fs.closeSync(fd);},async abort(){fs.closeSync(fd);}
    });
    console.log('已保存',receipt);
}
function checkFrame(frame,prior){
    const layout=prior?live.stage.plan:plan;
    const layoutById=new Map<string,any>(layout.units.map(x=>[x.id,x]));
    if(frame.plan.id!==layout.id||frame.plan.units.length!==layout.units.length)throw Error("Wrong site");
    let cells=0,samples=0,compounds=0,total=0,totalPages=0;
    for(const u of frame.plan.units){
        check();
        const head=frame.heads[u.id],root=head.root;
        const info=prior?priorById.get(u.id):index[u.id];
        const expected=layoutById.get(u.id);
        const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
        if(!expected||expected.name!==u.name||expected.projectId!==u.projectId||!same(u.origin,expected.origin)||
           !same(u.territory[0].max,expected.territory[0].max)||!same(u.territory[0].min,expected.territory[0].min))throw Error("工程外框不符 "+u.id);
        if(root.blockCount!==info.cells)throw Error("核对失败 "+u.name);
        const probes=prior?info.saved.map(row=>[...row.p.map((a,k)=>a-u.origin[k]),row.state]):info.probes;
        for(const [x,y,z,state]of probes){
            const read=root.blockAt(x,y,z)?.state;
            if(read!==archiveAlias(state))throw Error("抽样位置有误 "+u.name+" "+[x,y,z,state,read]);
            samples++
        }
        const {pages,palette}=openUnit(u.id,prior);
        const expectedPages=pages.size;
        if(root.pageCount!==expectedPages)throw Error("页数不符 "+u.id);
        const hist=new Float64Array(palette.length+1);
        let nbt=0;
        for(const [code,want]of pages){
            const p=root.pageAt(code>>16,(code>>8)&255,code&255);
            if(!p)throw Error("缺页 "+u.id+" "+code);
            const ids=p.copyStateIds();
            const vals=new Uint16Array(p.paletteSize+1);
            for(let k=1;k<=p.paletteSize;k++){
                const v=palette.indexOf(p.stateForId(k));
                if(v<0)throw Error("意外材质 "+p.stateForId(k));
                vals[k]=v+1
            }
            for(let j=0;j<4096;j++){
                if(vals[ids[j]]!==want[j])throw Error("实格比对失败 "+u.id+" "+code+" "+j);
                hist[want[j]]++;
                if(p.hasEntities&&p.entityByteLengthAt(j))nbt++;
            }
        }
        totalPages+=pages.size;
        const observed=hist.reduce((a,c)=>a+c,0)-hist[0];
        if(observed!==info.cells)throw Error("读写格数不符 "+u.id);
        if(prior){
            if(head.revision!==live.stage.units[u.id])throw Error("现场修订号不符 "+u.id);
            const counts=new Map();
            for(let k=0;k<palette.length;k++)counts.set(palette[k],(counts.get(palette[k])??0)+hist[k+1]);
            if(counts.size!==Object.keys(info.materials).length)throw Error("现场用材种类不符 "+u.id);
            for(const [name,n]of counts)if(n!==info.materials[name])throw Error("现场用材数量不符 "+u.id+" "+name)
        }
        const items=prior?[]:entities[u.id]??[];
        if(nbt!==items.length)throw Error("实体数不符 "+u.id+" "+nbt+" "+items.length);
        for(const [x,y,z,data]of items){
            const bytes=root.blockAt(x,y,z)?.entity;
            if(!bytes||Buffer.from(bytes).toString("base64")!==data)throw Error("实体回读不符 "+u.name+" "+[x,y,z]);
            compounds++
        }
        cells+=root.blockCount;
        if(++total%50===0)console.log("逐格核对",total,cells);
    }
    console.log("官方解码复读通过",frame.name,frame.plan.units.length,cells,samples,compounds,totalPages);
    return {id:frame.plan.id,name:frame.name,siteRev:frame.siteRev,units:layout.units.length,cells,samples,compounds,
            comparedPages:totalPages,comparedCells:cells,comparedPagePositions:totalPages*4096};
}
async function verify(file){
    const raw=fs.readFileSync(file);
    const site=await openSiteArchive({length:BigInt(raw.length),async read(offset,length){
        return new Uint8Array(raw.subarray(Number(offset),Number(offset)+length));
    }});
    const frame=site.frame,base=mode==='baseline'||(live&&frame.plan.units.length===live.stage.plan.units.length&&frame.siteRev===live.stage.siteRev);
    const receipt=checkFrame(frame,base);
    let prior;
    if(live&&!base){
        const previous=site.branch(priorName);
        prior={title:priorName,...checkFrame(previous.frame,true)}
    }
    return {...receipt,prior,bytes:raw.length,sha256:createHash("sha256").update(raw).digest("hex")};
}
async function main(){
    let file=target;
    if(mode!=='verify'){
        if(fs.existsSync(target))throw Error('目标已存在');
        file=target+'.part';
        await save(file);
        if(global.gc)global.gc();
    }
    const receipt=await verify(file);
    if(file!==target)fs.renameSync(file,target);
    fs.writeFileSync(target+'.json',JSON.stringify(receipt,null,2));
}
main().catch(e=>{console.error(e);process.exitCode=1;});
