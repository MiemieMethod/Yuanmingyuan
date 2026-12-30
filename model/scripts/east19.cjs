'use strict'
// +u south, +v west. (u,v)=(0,0) is the centre of the east gate.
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
function east19(h,options={}){
 const {world,get,parts,stage,put,box,col,both}=h
 const A='air',Q='smooth_quartz',F='smooth_quartz_slab',G='polished_diorite',J='quartz_pillar',S='smooth_sandstone',C='chiseled_quartz_block',K='cut_sandstone',T='calcite',N='sandstone',U='cut_sandstone_slab',D='chiseled_sandstone',B='waxed_exposed_copper',E='gold_block',M='polished_granite',V='ochre_froglight',H='polished_andesite'
 function urn(u,y,v,material=K){
  put(u,y,v,C);put(u,y+1,v,material);put(u,y+2,v,C);put(u,y+3,v,F)
 }
 stage('清理旧券与原六角亭')
 box(-8,69,-3,8,94,3,A)
 for(let k of both)box(k*7,69,-7,k*17,93,7,A)
 stage('中券')
 box(-8,68,-6,8,68,7,G)
 box(-8,69,-2,8,82,2,S)
 for(let y of [69,70,79,80,81,82])box(-8,y,-2,8,y,2,y===69?G:y===70||y===79?K:y===80?T:Q)
 for(let u=-8;u<=8;u++){
  let j=Math.abs(u),spring=[81,81,80,79,77][j],height=85-Math.min(4,Math.floor((j+1)/2))
  if(j<=3)box(u,69,-3,u,spring-1,3,A)
  if(height>=83)box(u,83,-2,u,height,2,S)
  for(let v of both){
   let f=3*v
   if(j===4){
    col(u,69,f,77,J);put(u,69,f,G)
    put(u,70,f,C);put(u,76,f,C);put(u,77,f,Q)
   }
   if(j<=3){
     col(u,spring,f,spring+1,j===0?C:Q)
     put(u,spring+1,4*v,j?K:C)
     put(u,spring+2,f,j===0?B:C)
     if(j===3)put(u,spring-1,f*1,Q)
   }
   if(j>=5){
    col(u,69,f,80,S)
    for(let y of [69,70,78,79,80])put(u,y,f,y===69?G:y===70?Q:y===78?C:y===79?K:Q)
   }
   for(let y=81;y<=height;y++)put(u,y,f,y===height?Q:y===height-1?K:y%2===0?C:T)
   put(u,height,4*v,Q)
   put(u,height+1,4*v,j%2?U:F)
  }
  if(j<=6)box(u,height,-2,u,height,2,Q)
 }
 for(let k of both){
   for(let v of both){
    let u=6*k
    col(u,69,v*4,81,J)
    for(let y of [69,70,71,77,78,79,80,81,82])put(u,y,4*v,y===69?G:y===70||y===80||y===82?Q:y===71||y===78?C:K)
    put(u,83,4*v,F)
    put(4*k,77,v*4,C);put(4*k,78,v*4,F)
    // Carved vases and low relief plant forms beside the central span.
    put(5*k,69,v*4,G);put(5*k,70,v*4,C);put(5*k,71,v*4,'sandstone_wall');put(5*k,72,v*4,D)
    put(5*k,73,v*4,B);put(5*k,74,v*4,F)
    for(let y=75;y<=78;y++)put(5*k,y,3*v,y%2?D:C)
    put(4*k,78,v*3,K);put(4*k,79,v*3,C)
   }
 }
 stage('中券冠饰')
 for(let u=-5;u<=5;u++){
   let a=Math.abs(u),lo=85-Math.floor((a+1)/2),hi=88-Math.floor(a*.6)
   box(u,lo,-1,u,hi,1,a%2?K:S)
   box(u,hi,-1,u,hi,1,Q)
   if(a<4){put(u,hi+1,0,C);for(let k of both)put(u,hi,k*2,C)}
 }
 for(let k of both){
   for(let i=1;i<=3;i++)put(k*i,89,0,i===2?Q:K)
   put(4*k,87,0,C);put(4*k,88,0,F)
   put(3*k,90,0,F);put(2*k,90,0,B);put(k,90,0,C)
   put(2*k,91,0,F)
   for(let j of both){put(k,89,j,C);put(0,90,j,B)}
   col(6*k,82,1,85,K);put(k*6,85,1,C);put(k*6,86,1,F)
 }
 put(0,89,0,C);put(0,90,0,E);put(0,91,0,C);put(0,92,0,F)
 for(let k of both){
   stage(k<0?'北六角亭':'南六角亭')
   let u=k*12
   const vol=(a,b,v,c,d,w,m)=>box(u+k*a,b,v,u+k*c,d,w,m)
   const set=(a,y,v,m)=>put(u+k*a,y,v,m)
   const cut=(a,r)=>r+1-Math.round(3*Math.abs(a)/r)
   function hex(y,r,m,band=false){
    for(let a=-r;a<=r;a++){
     const v=cut(a,r)
     for(let z=-v;z<=v;z++){
      if(band&&Math.abs(a)<r&&Math.abs(z)<cut(a,r-1)+1)continue
      set(a,y,z,typeof m==='function'?m(a,z):m)
     }
    }
   }
   hex(68,5,(a,v)=>Math.abs(a)+Math.abs(v)<=4?(a+v)%2?Q:G:K)
   for(let y=69;y<=82;y++){
    hex(y,5,y===69?G:y===70?Q:y===78?K:y===79?T:y===80?Q:y===81?K:y===82?Q:S)
    if(y<=79)hex(y,4,A)
   }
   for(let v of both){
    for(let a of [-5,0,5]){
     let z=v*(a===0?6:3)
     vol(a,69,z,a,82,z,J)
     for(let y of [69,70,71,77,78,79,80,81,82])set(a,y,z,y===69?G:y===70||y===79||y===82?Q:y===71||y===77?C:K)
    }
   }
   // Three real passages per pavilion. South opens out to S/SW/NE and north to N/NW/SE.
   vol(3,69,-1,5,76,1,A)
   for(let v of both){
    let m=v*3
    vol(m-1,69,v*7,m+1,76,v*2,A)
    vol(m-1,68,v*6,m+1,68,v*2,Q)
    for(let a=m-1;a<=m+1;a++){
     let z=cut(a,5)*v
     set(a,77,z,Q);set(a,78,z,C)
    }
    for(let a of [1,5]){
     let z=(a===1?6:4)*v,t=v*a
     vol(t,69,z,t,77,z,J);set(t,69,z,G);set(t,70,z,T);set(t,76,z,C);set(t,77,z,Q)
    }
    let sign=v>0?1:-1
    for(let a=1;a<=5;a++){
     let z=v*(a<=2?6:a<=4?5:4),b=a*sign
     set(b,77,z,Q);set(b,78,z,a===3?B:K)
     if(a>1&&a<5)set(b,79,z,a===3?C:Q)
    }
    // Continuous moulding follows the two facets rather than a solid rectangular front.
    for(let a=-5;a<=5;a++){
     let z=cut(a,5)*v
     for(let y of [80,82])set(a,y,z+v,Q)
     set(a,81,z+v,K)
     if(Math.abs(a)<=2)set(a,83,z+v,F)
    }
    // Vines on the unpierced facet.
    let s=-v
    for(let a=1;a<=4;a++){
     let z=cut(a,5)*v
     for(let y=70;y<=77;y++)set(a*s,y,z,a===1||a===4?K:y%2===0?(a===2?T:C):S)
     if(a===2||a===3){set(a*s,69,z+v,G);set(a*s,70,z+v,C);set(a*s,71,z+v,K)}
     if(a===2)for(let y=72;y<=75;y++)set(a*s,y,z+v,y%2?C:B)
    }
   }
   // The lighting is inferred. Keep the doors on all three sides open.
   set(0,79,0,'chain');set(0,78,0,V);set(0,77,0,'lantern[hanging=true]')
   vol(5,77,-2,5,77,2,Q);vol(6,78,-2,6,78,2,C)
   for(let j of both)set(6,77,j*2,T)
   stage('外侧收头与瓶座')
   for(let v of both){
    for(let i=6;i<=10;i++){
     let a=3+Math.floor((i-6)*.5)
     // Leave the axial side exit through the centre of this projecting end.
     vol(i,68,v*2,i,68,v*(a+1),G)
     vol(i,69,v*2,i,80,v*a,S)
     for(let y of [69,70,78,79,80])vol(i,y,v*2,i,y,v*a,y===69?G:y===70||y===79?Q:K)
     for(let y=69;y<=79;y++){
      let t=i===6||i===10?J:y===69?G:y===70?C:y===78?K:i===8?T:K
      set(i,y,v*(a+1),t)
     }
     set(i,80,v*(a+1),Q)
     set(i,81,v*a,C)
     set(i,81,v*(a+1),F)
    }
    for(let i=0;i<8;i++)set(8,71+i,v*6,i===0||i===4||i===7?C:i%2?K:D)
    vol(8,69,v*6,8,70,v*6,G)
    set(8,69,v*7,Q);set(8,70,v*7,C);set(8,71,v*7,F)
    set(7,82,4*v,F);set(8,82,4*v,K);set(8,83,4*v,F);set(9,82,4*v,F)
    set(5,82,v*3,Q);set(5,83,v*3,C);set(5,84,v*3,D);set(5,85,v*3,F)
   }
   vol(4,68,-1,10,68,1,G)
   vol(5,79,-1,10,80,1,S)
   vol(6,81,-2,10,81,2,Q)
   stage('高低两层亭盖')
   for(let [y,r,m] of [[83,5,K],[84,4,S],[85,4,K],[86,3,C],[87,3,Q],[88,2,K],[89,1,C]]){
    hex(y,r,m)
    for(let j of both){
     for(let a of [-r,r])set(a,y,j*cut(a,r),y%2?T:Q)
     set(0,y,j*cut(0,r),y%2?C:T)
    }
   }
   for(let j of both){set(j,90,0,F);set(0,90,j,F)}
   urn(u,90,0,B)
   for(let j of both){set(j,91,0,K);set(j,92,0,F)}
   set(0,92,0,E);set(0,93,0,C);set(0,94,0,U)
 }
 for(let [key,t] of world)if(t===F||t===U){
   let [u,y,v]=key.split(',').map(Number),up=get(u,y+1,v)
   if(up&&up!==A)put(u,y,v,t===U?K:Q)
 }
 return {world,parts,trees:[]}
}
function garden19(h,opt={}){
 const {world,get,parts,stage,put,box,col,both}=h,water=opt.pool19||(function pool19(u,v){
 let z=Math.abs(u)
 return (z-35)**2/5.28**2+v**2/13.28**2<=1||(z-33)**2/4.28**2+(v-6)**2/12.28**2<=1
})
 const A='air',G='polished_diorite',K='cut_sandstone',Q='smooth_quartz',S='smooth_sandstone',L='spruce_leaves[persistent=true]',R='spruce_log',D='oak_leaves[persistent=true]'
 const trees=[]
 stage('门前甬路')
 for(let v=-22;v<=42;v++){
  let w=v>=5&&v<=11?13:v>=4?6:v< -7?4:3
  for(let u=-w;u<=w;u++){
   if(v>=-7&&v<=6&&Math.abs(u)>3)continue
   const a=Math.abs(u),q=a<=3?(u+Math.floor(v/2))%2?Q:G:(a+v)%3===1?K:S
   put(u,68,v,a===w?G:q)
  }
 }
 for(let k of both){
  for(let u=7;u<=17;u++)for(let v=-9;v<=11;v++){
   if(v>=-6&&v<=6)continue
   if(Math.abs(u-(v>0?15:9))<=2||v>=7&&v<=9)put(u*k,68,v,(u+v)%2?G:Q)
  }
  for(let i=18;i<=25;i++)for(let j=-1;j<=1;j++)put(i*k,68,j,G)
  stage('叠石')
  // Original columns are behind the ponds. Keep the bed, rim and all surface water cells.
  for(let v=-22;v<=26;v+=4){
    col(44*k,69,v,79,A);col(45*k,69,v-1,81,A);col(44*k,69,v-2,79,A)
  }
  function rock(x,z,width,length,height,seed){
   for(let i=-width;i<=width;i++)for(let j=-length;j<=length;j++){
    let u=(x+i)*k,v=z+j
    if(water(u,v)||Math.abs(u)>48||Math.abs(u)<=22)continue
    let d=Math.hypot((i+.35*Math.cos(seed+j*.81))/(width+.4),j/(length+.45))
    if(d>=1)continue
    let count=Math.max(1,Math.round(height*(1-d*d)**.82+Math.sin(i*1.87+j*.42+seed)*1.2+Math.cos(j*1.41+seed)*.7))
    for(let y=69;y<69+count;y++){
      let old=get(u,y,v)
      if(old&&old!==A)continue
      let e=Math.sin(i*1.47+j*.44+seed+y*.89)+Math.cos(i*.42+j*.83-y*.33+seed)
      let t=e<-.95?'tuff':e<-.3?'stone':e<.45?'andesite':e<1.2?'cobblestone':'mossy_cobblestone'
      if(y===68+count&&Math.sin(i*9.4+j*7.1+seed)>0.64)t='moss_block'
      put(u,y,v,t)
    }
   }
  }
  for(let [u,v,a,b,y]of [[43,-21,5,5,5],[39,-18,5,5,8],[43,-11,5,8,10],[46,-2,4,5,6],[44,6,4,6,9],[44,14,4,5,7],[41,19,5,7,6],[36,23,4,4,4],[31,25,3,4,3],[26,25,3,3,3],[35,27,3,4,3],[28,-17,5,4,8],[31,-16,3,5,11],[25,-12,3,5,4]]){
   rock(u,v,a,b,y,(u+v*k)*.32)
  }
  stage('曲池驳岸')
  for(let i=28;i<=41;i++)for(let v=-15;v<=20;v++){
    let u=k*i
    if(!water(u,v)&&(!get(u,69,v)||get(u,69,v)===A)&&[[1,0],[-1,0],[0,1],[0,-1]].some(([a,b])=>water(u+a,v+b))){
      if((u+2*v)%3===0&&v!==0&&v!==1)put(u,69,v,(u*v)%2?'andesite_slab':'stone_slab')
    }
  }
  stage('池畔乔木')
  for(let [u,v,height]of [[43,26,16],[36,-22,16],[27,-19,14],[30,30,15],[40,10,17]]){
   u*=k
   if(water(u,v))continue
   let y=69
   while(get(u,y,v)&&get(u,y,v)!==A)y++
   let top=y+height
   trees.push([u,v,y,height])
   for(let j of [-1,1]){
    let a=u+j*3,b=v+(j===k?1:-1)*2
    for(let sx=-3;sx<=3;sx++)for(let sz=-3;sz<=3;sz++)for(let sy=-2;sy<=2;sy++){
     if(sx*sx+sz*sz+sy*sy*2<=10&&Math.abs(a+sx)<49)put(a+sx,top+sy-3,b+sz,D)
    }
    for(let i=0;i<=3;i++){
     let dx=u+i*j,dz=v+Math.round((j===k?1:-1)*2*i/3)
     put(dx,top-7+i,dz,'oak_log')
     put(dx,top-6+i,dz,'oak_log')
     if(i<3){
       put(dx+j,top-6+i,dz,'oak_log')
       put(dx+j,top-6+i,v+Math.round((j===k?1:-1)*2*(i+1)/3),'oak_log')
     }
    }
   }
   for(let a=-3;a<=3;a++)for(let b=-3;b<=3;b++)for(let j=-2;j<=2;j++)if(a*a+b*b+j*j*2<=11&&Math.abs(u+a)<=48)put(u+a,top+j,b+v,D)
   col(u,y,v,top,'oak_log')
  }
  stage('门外修剪树')
  for(let [u,v]of [[11,12],[18,13],[24,14],[32,21],[11,19],[11,26],[22,26]]){
   u*=k
   if(water(u,v))throw Error([u,v])
   trees.push([u,v,69,7])
   for(let [y,w]of [[70,5],[72,5],[74,4],[75,1],[76,0]]){
     for(let i=-2;i<=2;i++)for(let j=-2;j<=2;j++)if(i*i+j*j<=w)put(u+i,y,v+j,L)
   }
   col(u,69,v,75,R)
  }
 }
 return {world,parts,trees}
}
function court19Plan(hewn,boxer,gate,garden){
 const h=hewn(),portal=gate(h),land=garden(h)
 const palette=[...new Set(h.world.values())].sort()
 const priority=t=>t==='air'?0:t.startsWith('lantern')?4:t==='chain'?3:t.includes('leaves')?2:1
 const sections=boxer(h.world,[1,2,0]).sort((a,b)=>priority(a[6])-priority(b[6])||a[1]-b[1])
 const boxes=sections.map(([u,y,v,U,Y,V,t])=>[4602-V,y,648+u,4602-v,Y,648+U,palette.indexOf(t)])
 const trees=land.trees.map(([u,v,y,H])=>[4602-v,y,648+u,H])
 return {version:1,title:'线法山东门和两侧池石',object:808,unit:'m039',origin:[4602,69,648],anchors:[[4602,68,648,'polished_diorite'],[4602,74,642,'polished_granite'],[4602,74,654,'polished_granite'],[4602,90,636,'gold_block'],[4602,90,660,'gold_block']],trees,volume:h.world.size,blocks:[...h.world.values()].filter(t=>t!=='air').length,palette,boxes}
}
module.exports={hewn,boxes17,east19,garden19,court19Plan}
if(require.main===module){
 const fs=require('node:fs'),path=require('node:path'),root=path.resolve(__dirname,'..')
 if(fs.existsSync(path.join(root,'PAUSE')))throw Error('暂停')
 const data=court19Plan(hewn,boxes17,east19,garden19),s=JSON.parse(fs.readFileSync(path.join(root,'data','east19.json'),'utf8'))
 if(JSON.stringify(data)!==JSON.stringify(s))throw Error('线法山东门清单有变')
 console.log(data.title,data.volume,data.blocks,data.trees.length)
}
