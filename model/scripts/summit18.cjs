'use strict'
// +u south, +v west. (u,v)=(0,0) is the centre of the summit pavilion.
function hewn(target=new Map()){
 const world=target,parts=new Map(),pi=Math.PI,both=[-1,1]
 let group='main'
 const stage=name=>{group=name}
 const key=(u,y,v)=>u+','+y+','+v
 function get(u,y,v){return world.get(key(u,y,v))}
 function put(u,y,v,t){
  if(!Number.isInteger(u)||!Number.isInteger(y)||!Number.isInteger(v)||!t)throw Error([u,y,v,t])
  const k=key(u,y,v);world.set(k,t);parts.set(k,group)
 }
 function box(a,b,c,d,e,f,t){for(let x=Math.min(a,d);x<=Math.max(a,d);x++)for(let y=Math.min(b,e);y<=Math.max(b,e);y++)for(let z=Math.min(c,f);z<=Math.max(c,f);z++)put(x,y,z,t)}
 function col(u,y,v,h,t){box(u,y,v,u,h,v,t)}
 function r4(u,y,v,t){put(u,y,v,t);put(-v,y,u,t);put(-u,y,-v,t);put(v,y,-u,t)}
 function r8(u,y,v,t){r4(u,y,v,t);if(u!==v)r4(v,y,u,t)}
 function band(u,y,v,U,Y,V,t){for(let i=Math.min(u,U);i<=Math.max(u,U);i++)for(let j=Math.min(y,Y);j<=Math.max(y,Y);j++)for(let k=Math.min(v,V);k<=Math.max(v,V);k++)r4(i,j,k,t)}
 function oct(r,y,q,t,border=0){
  for(let x=-r;x<=r;x++)for(let z=-r;z<=r;z++){
   const d=Math.min(r-Math.max(Math.abs(x),Math.abs(z)),r+q-Math.abs(x)-Math.abs(z))
   if(d<0||border&&d>=border)continue
   let m=typeof t==='string'?t:t(x,z,d)
   if(m!=null)put(x,y,z,m)
  }
 }
 function disc(x,y,z,r,t){
  for(let i=-r;i<=r;i++)for(let j=-r;j<=r;j++)if(Math.hypot(i,j)<r+.28)put(x+i,y,z+j,t)
 }
 return {get,put,stage,key,world,parts,box,col,both,r4,r8,band,oct,disc,pi}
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
function summit18(h,options={}){
 const {put,get,world,parts,stage,box,col,both,r4,r8,band,oct,disc}=h
 const A='air',Q='smooth_quartz',C='chiseled_quartz_block',K='cut_sandstone',S='smooth_sandstone',J='quartz_pillar',G='polished_diorite',F='smooth_quartz_slab',U='cut_sandstone_slab',T='calcite',B='waxed_exposed_copper',W='warped_planks',D='dark_prismarine',P='prismarine_bricks',M='waxed_weathered_cut_copper',H='polished_andesite',E='gold_block',V='ochre_froglight',R='red_nether_bricks',Y='yellow_terracotta'
 stage('撤旧顶')
 for(let y=92;y<=118;y++)oct(10,y,5,A)
 stage('八角须弥座')
 // The terminal turn of the ascent comes in from the east. Do not change its last three blocks.
 for(let y of [89,90]){
   oct(y===89?12:11,y,5,(u,v,d)=>v<=-10&&Math.abs(u)<=3?null:d===0?(y===89?G:T):d===1?S:G)
 }
 oct(11,91,5,(u,v,d)=>v<=-10&&Math.abs(u)<=3?null:Math.max(Math.abs(u),Math.abs(v))>10||Math.abs(u)+Math.abs(v)>14?F:Q)
 oct(10,91,4,(u,v,d)=>d===0?Q:d===1?K:d===2?G:(u+v)%2?Q:H)
 // The four square entrances, with folded jambs, stepped lintels and carved imposts.
 stage('方门与抱柱')
 for(let y=92;y<=102;y++){
  for(let k of both){
   band(k*4,y,8,k*4,y,9,y===92?G:y===93?C:y===100?T:y>=101?Q:K)
   r4(k*4,y,10,y===92?G:y===93?Q:y===99||y===100?C:y===101?Q:y===102?T:J)
   for(let i=5;i<=8;i++){
    let j=13-i
    r4(k*i,y,j-1,y===92?G:y===101?C:y===102?T:S)
    let field=i===6||i===7
    let t=y===92?G:y===93||y===99?Q:y===100?C:y>=101?K:field?(y===96?C:y===95||y===97?B:D):J
    r4(k*i,y,j,t)
    if(y===92||y===100||y===101)r4(k*i,y,j+1,y===92?G:y===100?K:Q)
    if((y===94||y===98)&&field)r4(k*i,y,j,C)
   }
  }
  if(y===100)band(-3,y,8,3,y,9,Q)
  if(y===101)band(-4,y,8,4,y,10,K)
  if(y===102)band(-4,y,8,4,y,10,C)
 }
 for(let k of both){
   band(k*3,92,9,k*3,99,9,K)
   r4(k*3,92,9,G);r4(k*3,93,9,C);r4(k*3,99,9,C)
   r4(k*4,101,11,F);r4(k*4,100,11,C)
 }
 band(-3,99,9,3,99,9,Q)
 band(-3,100,10,3,100,10,T)
 r4(0,100,10,C)
 // The portal opening is five clear blocks across below the stepped surround. 
 stage('藻井与灯')
 oct(9,102,4,(u,v,d)=>d<=1?K:d===2?Q:d===3?B:Math.max(Math.abs(u),Math.abs(v))===2?C:T)
 for(let i of [-5,5])for(let k=-5;k<=5;k++){r4(i,102,k,Q);if(k%2===0)r4(i,101,k,F)}
 oct(3,101,1,(u,v,d)=>d===0?C:d===1?K:Q)
 for(let k of both){r4(2*k,100,1,F);r4(k,100,0,C)}
 put(0,100,0,B);put(0,99,0,'chain');put(0,98,0,V)
 r4(1,98,0,B);r4(1,97,0,'lantern[hanging=true]')
 put(0,97,0,'lantern[hanging=true]')
 stage('八面山花')
 // The west image shows the triangular gable stretching between the corner posts.
 for(let y=103;y<=105;y++)oct(9,y,4,(u,v,d)=>d===0?S:d===1?K:Q)
 for(let i=-5;i<=5;i++){
   let k=Math.abs(i),cap=105-Math.round(k*.76)
   r4(i,101,11,Q)
   for(let y=102;y<=105;y++){
    r4(i,y,10,y>cap?S:y===cap?Q:k===0?C:y===102?H:K)
    if(y<=cap)r4(i,y,11,y===cap?Q:k===0&&y===103?E:k===0||y===102&&k>1?C:H)
   }
   if(k===1||k===3||k===4)r4(i,cap+1,11,F)
   if(k===0)r4(i,105,11,C)
 }
 for(let k of both){
  for(let i=5;i<=9;i++){
   const y=104-Math.abs(i-7)
   for(let j=102;j<=y;j++)r4(k*i,j,14-i,j===y?Q:j===103?C:K)
   r4(k*i,y+1,14-i,F)
  }
  r4(k*4,104,10,J);r4(k*4,105,10,C)
  for(let h of [94,95,96,97,98]){
   for(let j of [6,7]){
    let i=13-j
    r4(k*i,h,j,h===96?C:h===94||h===98?K:H)
    if(h===96)r4(k*i,h,j+1,B)
    r4(k*i,h,j-2,h===96?C:h===94||h===98?K:H)
   }
  }
  r4(k*6,95,6,C);r4(k*6,97,6,C)
  r4(k*6,96,6,B)
  r4(k*5,96,6,C)
  for(let h of [94,98])r4(k*6,h,6,K)
 }
 stage('肋瓦与角脊')
 // A low sweeping roof over a projecting octagonal eave. Ribs follow the eight hips.
 oct(10,105,5,(u,v,d)=>d===0?Q:K)
 oct(11,106,5,(u,v,d)=>d===0?T:Q)
 oct(11,107,5,(u,v,d)=>d===0?(u+v)%2?B:K:R)
 for(let [y,r,q] of [[108,9,4],[109,7,3],[110,6,2],[111,5,2],[112,4,2],[113,4,2]]){
  oct(r,y,q,(u,v,d)=>d===0&&(u===0||v===0||Math.abs(u)===Math.abs(v))?B:R)
  for(let j of both){
   r4(j*q,y+1,r,B);r4(j*q,y,r,B)
   if(y===108||y===109)r4(j*q,y,r+1,K)
  }
 }
 for(let k of both){
   r4(k*5,107,12,Q);r4(k*5,108,12,C)
   r4(k*5,108,11,K);r4(k*5,109,11,B)
   r4(k*5,108,10,B);r4(k*5,109,12,E)
   r4(k*5,110,12,U)
 }
 stage('上层檐口与宝顶')
 for(let [y,r,q,m]of [[113,5,2,K],[114,5,2,Q],[115,4,2,C],[116,3,1,B],[117,3,1,R],[118,2,1,R],[119,2,1,R],[120,1,1,B],[121,1,1,C]]){
  oct(r,y,q,(u,v,d)=>y>=117&&y<=119&&d===0&&(u===0||v===0)?B:m)
  if(y===114||y===115)for(let k of both)r4(k*q,y,r+(y===115?1:0),C)
 }
 r4(2,121,0,C);r4(2,122,0,U)
 col(0,122,0,123,B);put(0,124,0,E);put(0,125,0,F)
 for(let [key,t] of world)if(t===F||t===U){let [u,y,v]=key.split(',').map(Number),up=get(u,y+1,v);if(up&&up!==A)put(u,y,v,y<102?t+'[type=top]':t===U?K:Q)}
 return {world,parts,trees:[]}
}
function court18(h,opt={}){
 const {get,put,stage,box,col,both,world,parts}=h
 const A='air',G='polished_diorite',Q='smooth_quartz',J='quartz_pillar',K='cut_sandstone',C='chiseled_quartz_block',N='sandstone',T='calcite',S='smooth_sandstone',B='waxed_exposed_copper',F='smooth_quartz_slab',H='polished_andesite',L='spruce_leaves[persistent=true]',Y='oak_leaves[persistent=true]',R='spruce_log',U='cut_sandstone_slab'
 const trees=[]
 stage('山脚瓶柱')
 for(let k of both){
  let p=4*k
  box(p-1,69,70,p+1,80,74,A)
  for(let y=69;y<=76;y++)box(5*k,y,69,7*k,y,73,L)
  box(p-1,69,71,p+1,69,74,G)
  box(p-1,70,71,p+1,70,74,Q)
  for(let v of [71,72,73]){
   for(let y=71;y<=76;y++)put(p,y,v,y===71?C:y===76?Q:J)
  }
  col(p,71,74,76,J)
  for(let y of [71,73,75])put(p,y,74,C)
  for(let j of both){
   put(p+j,71,73,C)
   put(p+j,71,74,F)
   put(p+j,76,73,K);put(p+j,77,73,F)
  }
  box(p,77,72,p,77,74,Q)
  put(p,78,73,B);put(p,79,73,F)
  for(let u=5;u<=53;u++){
   let x=k*u
   for(let v of [69,70,72,73])put(x,77,v,A)
   put(x,77,71,L)
  }
 }
 stage('铺地与甬道')
 for(let v=46;v<=111;v++){
   let width=v<63?3:v<68?4:v<78?5:v<85?6:5
   for(let u=-width;u<=width;u++){
    let j=Math.abs(u),m=j===width?G:j===width-1?K:j<=1?(v+u)%2?Q:T:(v+j)%3?S:K
    put(u,68,v,m)
   }
 }
 stage('退旧树')
 for(let k of both)for(let v of [89,108])for(let n of [13,26]){
   let u=k*n,H=10+((n-v)%3+3)%3
   for(let j=0;j<=H;j++){
    let r=j<2||j===H?0:Math.min(3,Math.round((H-j)*.42)+1-Number(j%4===1))
    for(let a=-r;a<=r;a++){
     let w=Math.min(Math.round(r*Math.sqrt(1-(a/(r+.28))**2)),2*r-Math.abs(a))
     box(u+a,69+j,v-w,u+a,69+j,v+w,A)
    }
   }
 }
 stage('三层修剪树')
 for(let k of both)for(let v of [83,90,97,104,110])for(let n of [9,16,23,30]){
   let u=n*k
   trees.push([u,v,69,6])
   for(let [y,r2] of [[70,4],[72,5],[73,2],[74,1],[75,0]]){
    for(let i=-2;i<=2;i++)for(let j=-2;j<=2;j++)if(i*i+j*j<=r2)put(u+i,y,v+j,Y)
   }
   col(u,69,v,74,R)
 }
 if(opt.sentinel!==false){
   stage('坡脚轴树')
   // Keep two three-block shoulder paths clear on either side of the single tree.
   const v=52
   for(let z=v-4;z<=v+4;z++)for(let u=-5;u<=5;u++)if(Math.hypot(u,z-v)<=5.3){
    let d=Math.hypot(u,z-v)
    put(u,68,z,d<=1?'grass_block':d<2.2?G:Math.abs(u)===5?K:Q)
   }
   trees.push([0,v,69,11])
   col(0,69,v,78,R)
   for(let [y,r2]of [[72,4],[74,5],[76,4],[78,2],[79,1],[80,0]]){
     for(let a=-2;a<=2;a++)for(let j=-2;j<=2;j++)if((a||j||y>=79)&&a*a+j*j<=r2)put(a,y,v+j,L)
   }
 }
 return {world,parts,trees}
}
function pine18(h){
 const {put,col,world,parts,stage}=h
 stage('盘道两侧的树丛')
 const trees=[[5,34,75,14],[-5,34,75,14],[8,20,84,12],[-7,19,85,12],[15,23,80,16],[-13,21,81,16],[14,1,89,16],[-17,7,86,20],[24,1,82,21],[-23,2,83,19],[27,9,79,20],[-29,16,76,17],[33,18,72,16],[-36,5,73,15],[38,4,72,15],[-17,-8,86,19],[15,-8,87,20]]
 for(let [u,v,y,h] of trees){
   y++
   const spacing=h>=15?3:2
   for(let j=h-1;j>=4;j-=spacing){
    let step=(h-1-j)/spacing
    let r=step===0?0:step<=2?1:2
    let q=(v+step*5)*2.4,dx=Math.round(Math.cos(q)),dz=Math.round(Math.sin(q))
    if(step>1){
     for(let a=-r;a<=r;a++)for(let b=-r;b<=r;b++){
      if(a*a+b*b<=r*r+.6)put(u+dx+a,y+j,v+dz+b,'spruce_leaves[persistent=true]')
      if(a*a+b*b<=r)put(u+dx+a,y+j+1,v+dz+b,'spruce_leaves[persistent=true]')
     }
    }
    let d=step===0?1:step===1?2:step>2?3:2
    for(let a=-1;a<=1;a++)for(let b=-1;b<=1;b++)if(a*a+b*b<=d)put(u+a,y+j,v+b,'spruce_leaves[persistent=true]')
   }
   col(u,y,v,y+h-2,'spruce_log')
   put(u,y+h,v,'spruce_leaves[persistent=true]')
 }
 // Keep each cell of the three-block clearance reserved for the helical walk.
 for(let k of ["-15,91,8","-27,81,15","-6,81,31","30,79,17","31,79,16","31,79,17","32,79,15","32,79,16"]){world.delete(k);parts.delete(k)}
 return {world,trees,parts}
}
function hill18(hewn,boxer,tower,court,pines){
 const h=hewn(),t=tower(h),fore=court(h),slope=pines(h)
 const origin=[4476,92,648]
 const palette=[...new Set(h.world.values())].sort()
 const matorder=t=>t==='air'?0:t.startsWith('lantern')?4:t==='chain'?3:t.includes('leaves')?2:1
 const cells=boxer(h.world,[1,2,0]).sort((a,b)=>matorder(a[6])-matorder(b[6])||a[1]-b[1])
 const boxes=cells.map(([u,y,v,U,Y,V,t])=>[4476-V,y,648+u,4476-v,Y,648+U,palette.indexOf(t)])
 const trees=[...fore.trees.map(([u,v,y,h])=>[4476-v,y,648+u,h]),...slope.trees.map(([u,v,y,h])=>[4476-v,y+1,648+u,h])]
 return {version:1,title:'线法山八角亭与夹道',object:806,unit:'m039',origin,anchors:[[4476,91,648,'polished_diorite'],[4476,114,648,'waxed_exposed_copper'],[4476,116,648,'gold_block'],[4466,96,652,'smooth_quartz'],[4486,96,644,'smooth_quartz'],[4380,68,648,'polished_diorite']],trees,volume:h.world.size,blocks:[...h.world.values()].filter(t=>t!=='air').length,palette,boxes}
}
module.exports={hewn,boxes17,summit18,court18,pine18,hill18}
if(require.main===module){
 const fs=require('node:fs'),path=require('node:path'),root=path.resolve(__dirname,'..')
 if(fs.existsSync(path.join(root,'PAUSE')))throw Error('暂停')
 const data=hill18(hewn,boxes17,summit18,court18,pine18),s=JSON.parse(fs.readFileSync(path.join(root,'data','summit18.json'),'utf8'))
 if(JSON.stringify(data)!==JSON.stringify(s))throw Error('线法山八角亭与夹道清单有变')
 console.log(data.title,data.volume,data.blocks,data.trees.length)
}
