'use strict'
const fs=require('node:fs'),path=require('node:path'),z=require('node:zlib'),crypto=require('node:crypto')
const root=path.resolve(__dirname,'..'),output=path.join(root,'output'),src=path.join(output,'第六轮北垣观稼'),patch=path.join(output,'三园分景增修'),target=path.join(output,process.argv[2]||'第六轮增修实装')
const rd=f=>fs.readFileSync(f,'utf8').replace(/^\ufeff/,'')
const extract=(file,end)=>{let s=rd(file).split('<script>')[1].split('</script>')[0],p=s.indexOf(end);if(p<0)throw Error('入口缺失 '+file);return s.slice(0,p)}
const check=()=>{if(fs.existsSync(path.join(root,'PAUSE')))throw Error('暂停')}
const digest=b=>crypto.createHash('sha256').update(b).digest('hex')
const env={encode:s=>new TextEncoder().encode(s),decode:b=>new TextDecoder('utf8',{fatal:true}).decode(b),digest:async b=>digest(b),
  inflate:async(b,f,limit=67108864)=>new Uint8Array(({gzip:z.gunzipSync,'deflate-raw':z.inflateRawSync,deflate:z.inflateSync})[f](b,{maxOutputLength:limit})),
  compress:async(b,f)=>new Uint8Array(f==='deflate'?z.deflateSync(b):z.deflateRawSync(b))}
const data=rd(path.join(patch,'分景清单.js'))
const step=(n,s)=>{check();if(s)console.log(n,s)}
function save(name,b,report){
 check()
 const file=path.join(target,name)
 fs.mkdirSync(path.dirname(file),{recursive:true})
 const body=Buffer.from(b)
 if(!fs.existsSync(file))fs.writeFileSync(file,body,{flag:'wx'})
 const raw=fs.readFileSync(file)
 if(digest(body)!==digest(raw))throw Error('输出冲突 '+file)
 const info={name,bytes:raw.length,sha256:digest(raw),...report}
 const audit=path.join(target,'实装校核',name+'.json')
 fs.mkdirSync(path.dirname(audit),{recursive:true})
 if(!fs.existsSync(audit))fs.writeFileSync(audit,JSON.stringify(info,null,2),{flag:'wx'})
 console.log('已写入',name,raw.length,digest(raw),report?.summary?.changed||'')
}
async function world(){
 const code=extract(path.join(patch,'装入副本.html'),'function bindInstaller')
 const u=new Function(data+'\n'+code+'\nconst io=binaryIO();return {io,read:archiveTools(io),nt:javaTags(),spec:YMY_DATA.spec,buildWorld,applyEdits,pkg:prepareFiles()}')()
 const opt={...u.spec,target:'Yuanmingyuan_1860_6B/',after:'圆明三园  ·  增修已建  06B'}
 const b=new Uint8Array(fs.readFileSync(path.join(src,u.spec.zipName)))
 const ret=await u.buildWorld(b,opt,u.pkg.all,u.io,u.read,u.nt,env,step,u.applyEdits)
 save('圆明三园·增修已建 06B.zip',ret.zip,{entries:ret.entries,summary:ret.summary,stats:ret.stats,source:u.spec.sha})
}
async function site(){
 const code=extract(path.join(patch,'另存总装.html'),'function sitePanel')
 const u=new Function(data+'\n'+code+'\nprepareFiles();return {spec:BASE_SITE,jobs:YMY_DATA.jobs,rebuildNative}')()
 const b=new Uint8Array(fs.readFileSync(path.join(src,'圆明园三园.voxelsite')))
 const ret=await u.rebuildNative(b,u.jobs,u.spec,env,step)
 save(u.spec.name,ret.bytes,{summary:ret.summary,source:u.spec.sha})
}
async function live(){
 const code=extract(path.join(output,'桌面总装续建','宫门御路.html'),'function mount18')
 const u=new Function(code+'\nreturn {MODEL,CHECK,COLORS,CUTS,WAYPOINTS,stage18,saveFront,cut18,io:binaryIO()}')()
 if(u.io.crc32(u.io.utf(JSON.stringify(u.MODEL)))!==u.CHECK)throw Error('模型缺损')
 for(let before of [false,true]){
   const v=u.stage18(u.MODEL,u.COLORS,before)
   const result=await u.saveFront(u.MODEL,v,u.WAYPOINTS,before,check,{deflate:async b=>z.deflateSync(b),inflate:async b=>z.inflateSync(b)})
   const name='宫门御路节选/'
   save(name+result.filename,result.bytes,{summary:result.report})
   if(!before)for(let area of u.CUTS)for(let flag of [false,true]){
      const r=u.cut18(v,area,false,flag)
      save(name+'结构/'+r.filename,r.bytes,{summary:r.stat,title:area.name})
   }
 }
}
async function main(){
 const jobs=process.argv.slice(3)
 for(let [key,fn] of Object.entries({world,site,live}))if(!jobs.length||jobs.includes(key)){
  check();try{await fn()}catch(e){console.error(key,e);process.exitCode=1}
 }
}
main().catch(e=>{console.error(e);process.exitCode=1})
