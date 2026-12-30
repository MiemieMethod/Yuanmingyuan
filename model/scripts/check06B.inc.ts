// Build together with the local pinned Archivox codec and the base verification helpers.
async function inspectRefit(){
    const bytes=fs.readFileSync(target);
    const site=await openSiteArchive({length:BigInt(bytes.length),async read(offset,length){return new Uint8Array(bytes.subarray(Number(offset),Number(offset)+length))}});
    const current=site.frame,source=site.branch('北垣观稼 · 第六版全园').frame,early=site.branch(priorName).frame;
    const a=checkFrame(source,false),b=checkFrame(early,true);
    const jobs=JSON.parse(fs.readFileSync('tmp/targets06B.json','utf8'));
    const planById=new Map<string,any>(source.plan.units.map(u=>[u.id,u]));
    let sum=0,writes=0,unmodified=0,entitiesChecked=0,verifiedPages=0,probes=0;
    if(a.siteRev!==17||b.siteRev!==16||current.siteRev!==19||current.plan.id!==source.plan.id||JSON.stringify(source.plan)!==JSON.stringify(current.plan))throw Error('总装边界或快照不符');
    for(const unit of current.plan.units){
        check();
        const id=unit.id,pre=source.heads[id],post=current.heads[id],root=post.root;
        sum+=root.blockCount;
        const count=jobs[id]?.length||0;
        if(!count){
            if(pre.project.manifestRef.hash!==post.project.manifestRef.hash||pre.revision!==post.revision)throw Error('其他单元更改 '+id);
            unmodified++;
            continue;
        }
        if(post.revision!==pre.revision+1||post.project.manifest.sourceRevision!==pre.project.manifest.sourceRevision+1)throw Error('修订号不符 '+id);
        const {pages,palette}=openUnit(id);
        const tested=new Set<string>();
        for(const [x,y,z,s] of jobs[id]){
            const p=[x,y,z].map((v,i)=>v-unit.origin[i]);
            if(p.some((v,i)=>v<0||v+unit.origin[i]>unit.territory[0].max[i])||tested.has(p.join()))throw Error('越界或重复 '+p);
            tested.add(p.join());
            const k=(p[0]>>4)*65536+(p[1]>>4)*256+(p[2]>>4);
            const j=(p[0]&15)+16*(p[2]&15)+256*(p[1]&15);
            if(!pages.has(k))pages.set(k,new Uint16Array(4096));
            const page=pages.get(k)!;
            const actual=root.blockAt(p[0],p[1],p[2])?.state;
            const same=actual===(page[j]?palette[page[j]-1]:undefined)
            if(!same)writes++;
            if(!s){
               if(actual&&actual!=='minecraft:cave_air')throw Error('空气未清 '+id+' '+[x,y,z]);
            }else{
               if(!actual||!same&&actual!==s||actual?.split('[')[0]!==s.split('[')[0])throw Error('方块不符 '+[x,y,z,s,actual]);
            }
            if(!actual)page[j]=0;
            else {
              let v=palette.indexOf(actual);
              if(v===-1){v=palette.length;palette.push(actual)}
              page[j]=v+1;
            }
            probes++;
        }
        let populated=0,nonair=0;
        for(const [key,value] of pages){
          const p=root.pageAt(key>>16,key>>8&255,key&255);
          if(!value.some(x=>x)){if(p)throw Error('多余空页 '+id);continue}
          if(!p)throw Error('缺页 '+id);
          let ids=p.copyStateIds(),values=[null];
          for(let i=1;i<=p.paletteSize;i++){let t=palette.indexOf(p.stateForId(i));if(t<0)throw Error(id+' 材料不符');values.push(t+1)}
          for(let j=0;j<4096;j++){
             let q=ids[j]?values[ids[j]]:0;
             if(q!==value[j])throw Error('目标范围外有差异 '+id+' '+[key,j]);
             if(q)nonair++
          }
          populated++;
        }
        if(populated!==root.pageCount||nonair!==root.blockCount)throw Error('页或格总数不符 '+id);
        verifiedPages+=populated;
        for(const [x,y,z,data]of entities[id]||[]){
           let raw=root.blockAt(x,y,z)?.entity;
           if(!raw||Buffer.from(raw).toString('base64')!==data)throw Error('实体改变 '+id+' '+[x,y,z]);
           entitiesChecked++;
        }
    }
    if(sum!==105658963||unmodified!==294||writes!==53412||probes!==80547)throw Error('合计不符 '+[sum,unmodified,writes,probes]);
    const result={reader:'Archivox openSiteArchive',id:current.plan.id,revision:current.siteRev,units:current.plan.units.length,unchanged:unmodified,total:sum,writes,probes,verifiedPages,entitiesChecked,base:a,prior:b,sha256:createHash('sha256').update(bytes).digest('hex')};
    console.log('PASS',JSON.stringify(result));
    fs.writeFileSync(path.join(path.dirname(target),'实装校核','Archivox官方复读.json'),JSON.stringify(result,null,2));
}
inspectRefit().catch(e=>{console.error(e);process.exitCode=1});
