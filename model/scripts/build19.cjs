// Rebuild the independent field excerpt from the published interactive model.
const fs=require('node:fs'),path=require('node:path'),z=require('node:zlib'),{createHash}=require('node:crypto')
const out=path.resolve(__dirname,'../output/桌面总装续建'),guard=path.resolve(__dirname,'../PAUSE')
const check=()=>{if(fs.existsSync(guard))throw Error('暂停')}
const save=(name,bytes)=>{
 check()
 let target=path.join(out,name)
 if(fs.existsSync(target)){
   if(!Buffer.from(bytes).equals(fs.readFileSync(target)))throw Error('同名文件不一致 '+name)
 }else fs.writeFileSync(target,bytes,{flag:'wx'})
 return {path:name,bytes:bytes.length,sha256:createHash('sha256').update(bytes).digest('hex')}
}
async function build(){
 check()
 const src=fs.readFileSync(path.join(out,'宫门御路19.html'),'utf8')
 const code=src.split('<script>')[1].split('function mount18')[0]
 const u=new Function(code+'\nreturn {MODEL,CHECK,COLORS,CUTS,WAYPOINTS,stage18,saveFront,cut18,io:binaryIO()}')()
 if(u.io.crc32(u.io.utf(JSON.stringify(u.MODEL)))!==u.CHECK||u.MODEL.changes.length!==3372)throw Error('现场校验失败')
 const current=u.stage18(u.MODEL,u.COLORS,false),past=u.stage18(u.MODEL,u.COLORS,true)
 const all={rev:19,rows:[],model:{crc32:u.CHECK,changes:u.MODEL.changes.length}}
 for(let before of [false,true]){
    const scene=before?past:current
    const p=await u.saveFront(u.MODEL,scene,u.WAYPOINTS,before,check,{deflate:async b=>z.deflateSync(b),inflate:async b=>z.inflateSync(b)})
    all.rows.push({...save(p.filename,p.bytes),...p.report})
    console.log(p.report)
 }
 fs.mkdirSync(path.join(out,'御路分件19'),{recursive:true})
 for(const q of u.CUTS)for(let tiles of [false,true]){
    const r=u.cut18(current,q,false,tiles)
    all.rows.push({...save('御路分件19/'+r.filename,r.bytes),title:q.name,tiles,details:r.stat})
 }
 save('御路校验19.json',Buffer.from(JSON.stringify(all,null,2)+'\n'))
 console.log('checked',all.rows.length)
}
build().catch(e=>{console.error(e);process.exitCode=1})
