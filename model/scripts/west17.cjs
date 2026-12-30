// Local axes at the west gate: +u south, +v west, elevations are absolute. Java Edition 1.20.1.
'use strict'
function gate17(options={}){
 const Q='smooth_quartz',C='chiseled_quartz_block',J='quartz_pillar',K='cut_sandstone',S='smooth_sandstone',G='polished_diorite',T='calcite',A='air',B='waxed_exposed_copper',H='quartz_bricks',D='chiseled_sandstone',N='sandstone',F='smooth_quartz_slab',U='cut_sandstone_slab',R='spruce_log',L='spruce_leaves[persistent=true]',Y='yellow_terracotta',P=[-1,1],world=new Map(),ops=[]
 const set=(x,y,z,t)=>{world.set(x+','+y+','+z,t)}
 const box=(a,b,c,d,e,f,t)=>{
   let x0=Math.min(a,d),x1=Math.max(a,d),y0=Math.min(b,e),y1=Math.max(b,e),z0=Math.min(c,f),z1=Math.max(c,f)
   ops.push([x0,y0,z0,x1,y1,z1,t])
   for(let x=x0;x<=x1;x++)for(let y=y0;y<=y1;y++)for(let z=z0;z<=z1;z++)set(x,y,z,t)
 }
 const put=(x,y,z,t)=>box(x,y,z,x,y,z,t),col=(x,y,z,h,t)=>box(x,y,z,x,h,z,t)
 const zr=(x,y,x2,z,t)=>box(x,y,z,x2,y,z,t)
 const material=(u,v)=>Math.abs(u)===3?((u+v)%2?K:N):Math.abs(u)===2?G:(u+Math.floor(v/2))%2?Q:T
 box(-17,69,-3,17,94,2,A)
 box(-17,69,-2,17,85,1,S)
 for(let y of [69,70,82,83,84,85])box(-17,y,-2,17,y,1,y===69?G:y===85||y===82?Q:y===84?K:T)
 for(const [v,v2] of [[2,3],[-3,-4]]){
  for(let y of [69,82,85])zr(-17,y,17,v,y===69?G:Q)
  zr(-17,83,17,v,K)
  for(let x=-17;x<=17;x++){
   if(Math.abs(x)%2===0)put(x,84,v,C)
   put(x,85,v2,Math.abs(x)===16||Math.abs(x)===6?C:F)
  }
  for(let k of P){
   for(let x of [6,16]){
    const u=k*x
    col(u,69,v,85,J)
    for(let y of [69,70,71,76,80,81,82,83,84,85])put(u,y,v,({69:G,70:C,71:Q,76:T,80:K,81:C,82:Q,83:J,84:C,85:Q})[y])
    for(let y of [69,70,81,82,85])zr(u-1,y,u+1,v2,y===69?G:y===81?K:Q)
    col(u,71,v2,80,J);for(let y of [71,78,80])put(u,y,v2,C)
   }
   for(let x of [4,14])col(k*x,71,v,80,K)
   const u=k*11
   for(let j of P){
    col(u+j*2,69,v,77,J);put(u+j*2,69,v,G)
    put(u+j*2,77,v2,C);put(u+j*3,78,v2,Q)
    put(u+j,79,v2,K);put(u+j,80,v,Q)
    put(u+j*2,80,v,K);put(u+j*2,80,v2,C)
    put(u+j,81,v,Q);put(u+j,81,v2,T)
   }
   zr(u-2,77,u+2,v,Q);zr(u-3,78,u+3,v,K)
   zr(u-2,78,u+2,v2,Q)
   put(u,79,v,C);col(u,80,v,81,K);put(u,80,v2,C);put(u,81,v2,Q)
  }
 }
 // Three clear ways. Keep each jamb inside the established 35-block section.
 for(let k of P)box(10*k,69,-3,12*k,76,2,A)
 for(let u=-4;u<=4;u++){
  const a=Math.abs(u),top=([81,81,80,79,77])[a]
  if(a<4)box(u,69,-3,u,top-1,2,A)
  for(const [v,f] of [[2,3],[-3,-4]]){
   if(a===4){col(u,69,v,77,Q);put(u,69,v,G);put(u,70,v,C);put(u,77,f,C);put(u,76,f,K)}
   col(u,top,v,top+1,a?Q:C)
   if(a<4){put(u,top+1,f,a===2?C:Q);put(u,top+2,v,a?K:C)}
   if(a===4)put(u,79,f,K)
   if(a===3)put(u,81,f,T)
   if(a===2)put(u,82,f,T)
   if(a===1)put(u,83,f,C)
   if(!a){put(u,83,f,Q);put(u,84,f,C)}
  }
 }
 // Silhouette of the stone cornice and the three openwork crests.
 for(let k of P){
  for(let x of [6,16]){
    let u=k*x
    box(u-1,86,-1,u+1,86,1,K)
    col(u,87,0,89,C);put(u,89,0,F)
    for(let j of P){put(u+j,87,0,T);put(u+j,88,0,F);put(u,87,j,C)}
  }
  let u=k*11
  for(let j=-4;j<=4;j++){
    const a=Math.abs(j),h=[88,88,87,87,86][a]
    box(u+j,86,-1,u+j,h,1,a===0?C:K)
    box(u+j,h,-1,u+j,h,1,a%2?Q:C)
    put(u+j,h+1,0,a===4?Q:a>1?F:T)
  }
  for(let j of P){col(u+j,89,0,90,T);put(u+j,91,0,F)}
  box(u-1,89,0,u+1,89,0,A);put(u,90,0,C);for(let k of P){col(u+2*k,88,0,89,T);put(u+2*k,90,0,F)}
  put(17*k,86,0,Q)
 }
 for(let u=-5;u<=5;u++){
   const a=Math.abs(u),h=[89,89,88,88,87,86][a]
   box(u,86,-2,u,h,1,a%2?K:S)
   for(let z of [-2,1]){
    put(u,86,z,a%3?Q:C)
    put(u,h,z,Q)
    put(u,h+1,z,a>1?F:C)
   }
   put(u,h,0,C)
 }
 for(let k of P){
   col(2*k,89,0,92,T)
   put(k,90,0,T)
   put(k,92,0,C)
   put(k,93,0,F)
 }
 box(-1,91,-2,1,92,1,A);for(let k of P){put(2*k,93,0,Q);put(k,93,0,C);put(k,94,0,F)}put(0,93,0,Q)
 put(0,90,0,C)
 for(let k of P){
   // Front-only S scroll. Do not touch the existing return walls starting at +/-18.
   box(17*k,69,2,19*k,70,2,G)
   col(17*k,71,2,77,Q)
   col(18*k,72,2,74,K)
   put(19*k,71,2,C);put(19*k,72,2,Q)
   put(18*k,71,2,C);put(18*k,75,2,F)
 }
 // Rescale the projected upper band to align with the measured engraving.
 let face=new Map(world)
 for(let u=-17;u<=17;u++)for(let v=-4;v<=3;v++)for(let y=83;y<=94;y++){
   const src=face.get(u+','+(y+1)+','+v),here=face.get(u+','+y+','+v)
   if(src!=null||here!=null)set(u,y,v,src||A)
 }
 {
   for(let j=-2;j<=2;j++){
    const p=world.get(j+',92,0')
    if(p&&p!==A)set(j,92,0,Math.abs(j)===2?F:C)
    set(j,93,0,A)
   }
 }
 // Keep the previously measured pair of stone scrolls, including their plinths. 
 for(let k of P)for(let i=-1;i<=1;i++)for(let y=68;y<=74;y++)world.delete([k*6+i,y,3].join(','))
 const split1=ops.length
 for(let v=3;v<=60;v++)for(let u=-3;u<=3;u++)put(u,68,v,material(u,v))
 for(let v=3;v<=13;v++)for(let u=-5;u<=5;u++){
   const d=Math.hypot(u,v-8)
   if(d<5.24)put(u,68,v,d>=4.46?G:Math.abs(u)>2?(u+v)%2?K:Q:material(u,v))
 }
 const split2=ops.length
 let trees=[]
 function tree(u,v){
   trees.push([u,v])
   col(u,69,v,75,R)
   for(let y of [70,72,74,75,76]){
    for(let x=-2;x<=2;x++)for(let z=-2;z<=2;z++){
     if(!x&&!z&&y<=75)continue
     if(x*x+z*z<={70:5,72:4,74:2,75:1,76:0}[y])put(u+x,y,v+z,L)
    }
   }
 }
 if(options.trees!==false)for(let k of P)for(let u of [7,15,22,29,36])for(let v of [16,22,28,34,40])tree(k*u,v)
 for(let k of P)for(let i=-1;i<=1;i++)for(let y=68;y<=74;y++)world.delete([k*6+i,y,3].join(','))
 // Plate 17: plain return by each scroll, then four alternating pairs of recessed panels.
 // Keep u=60 untouched for both existing wall joints.
 for(let k of P){
  const setW=(u,y,v,t)=>put(k*u,y,v,t)
  for(let u=18;u<60;u++){
   for(let y=69;y<=80;y++){
    setW(u,y,0,y===69?G:y===79?Q:y===80?U:S)
    setW(u,y,1,y===69?G:y===70?K:y===78?K:y===79?Q:y===80?U:A)
   }
  }
  for(let pair=0;pair<4;pair++){
   for(let form of [0,1]){
    const a=24+pair*9+(form?4:0),b=a+(form?5:4)
    for(let y=70;y<=78;y++)setW(a,y,1,y===70||y===77?C:y===78?Q:J)
    for(let u=a+1;u<b;u++){
      let edge=u===a+1||u===b-1
      for(let y=71;y<=77;y++){
       let end=y===71||y===77
       if(edge&&end)setW(u,y,1,Q)
       setW(u,y,0,!form?N:edge||end?K:y===72||y===76?T:S)
      }
    }
   }
  }
  // Short vase piers on the transition between the plain wing and the patterned wall.
  for(let y=69;y<=76;y++)setW(23,y,2,({69:G,70:Q,71:J,72:C,73:Q,74:K,75:C,76:F})[y])
  for(let y=69;y<=73;y++)setW(23,y,1,S)
  for(let j of P){setW(23+j,69,2,G);setW(23+j,70,2,F)}
 }
 return {world,ops,split1,split2,trees}
}
function boxes17(world,axes=[2,0,1]){
 const pending=new Set(world.keys()),arr=[...pending].map(k=>k.split(',').map(Number))
 const key=(x,y,z)=>x+','+y+','+z
 const plan=[]
 arr.sort((p,q)=>p[1]-q[1]||p[0]-q[0]||p[2]-q[2])
 const block=(a,b,fn)=>{
   for(let i=a[0];i<=b[0];i++)for(let j=a[1];j<=b[1];j++)for(let k=a[2];k<=b[2];k++)if(!fn(key(i,j,k)))return false
   return true
 }
 for(let m of arr){
  const s=key(...m)
  if(!pending.has(s))continue
  const mat=world.get(s),end=m.slice()
  for(let v of axes)for(;;){
    let a=m.slice(),c=end.slice()
    a[v]=++c[v]
    if(!block(a,c,k=>pending.has(k)&&world.get(k)===mat))break
    end[v]++
  }
  block(m,end,k=>pending.delete(k))
  plan.push([...m,...end,mat])
 }
 if(pending.size)throw Error('Missing cells')
 return plan
}
function op17meta(builder,packer){
 const {world,trees}=builder(),ops=packer(world,[0,1,2]),palette=[...new Set(world.values())].sort()
 const boxes=ops.map(([x,y,z,X,Y,Z,t])=>[4358-Z,y,648+x,4358-z,Y,648+X,palette.indexOf(t)])
 return {version:1,title:'线法山西门',object:807,unit:'m039',origin:[4358,69,648],anchors:[[4358,74,654,'cut_sandstone'],[4358,74,642,'cut_sandstone'],[4358,74,664,'smooth_sandstone'],[4358,74,632,'smooth_sandstone'],[4358,68,648,'polished_diorite']],trees:trees.map(([u,v])=>[4358-v,648+u]),volume:world.size,blocks:[...world.values()].filter(t=>t!=='air').length,palette,boxes}
}
module.exports={gate17,boxes17,op17meta}
if(require.main===module){
 const fs=require("node:fs"),path=require("node:path")
 const root=path.resolve(__dirname,"..")
 if(fs.existsSync(path.join(root,"PAUSE")))throw Error("暂停")
 const data=op17meta(gate17,boxes17)
 const expected=JSON.parse(fs.readFileSync(path.join(root,'data','west17.json'),'utf8'))
 if(JSON.stringify(data)!==JSON.stringify(expected))throw Error("西门方块清单与生成式不符")
 console.log(data.title,data.boxes.length,data.volume,data.blocks,data.trees.length)
}
