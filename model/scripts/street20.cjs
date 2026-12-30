'use strict'
// +u south, +v west. (u,v)=(0,0) is the east edge of the Fanghe quay.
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
function gate20(h){
 const {put,box,col,stage,both}=h
 const A='air',G='polished_diorite',K='cut_sandstone',S='smooth_sandstone',J='quartz_pillar',B='quartz_bricks',C='chiseled_quartz_block',R='chiseled_sandstone',Q='smooth_quartz',T='calcite',L='smooth_quartz_slab',F='cut_sandstone_slab'
 for(const side of both){
  const center=34*side
  const p=(x,y,r,t)=>put(center+x,y,-20+r,t)
  const b=(x,y,r,X,Y,V,t)=>box(center+x,y,-20+r,center+X,Y,-20+V,t)
  const line=(x,y,r,Y,t)=>b(x,y,r,x,Y,r,t)
  stage(side<0?'north arch':'south arch')
  // Remove the former roof, gable and portico only inside their envelopes.
  b(-9,84,-4,9,92,4,A)
  b(-8,69,-3,8,83,1,A)
  for(const k of both)b(8*k,76,0,9*k,80,2,A)
  b(-9,68,-4,9,68,3,G)
  for(let u=-2;u<=2;u++)for(let v=-4;v<=3;v++)p(u,68,v,(u===0||v===3||v===-4)?S:K)
  for(const j of both){
   // Three rusticated piers on each side. The centre shaft continues up.
   b(j*3,69,-3,j*8,78,0,S)
   b(j*3,69,-3,j*8,69,1,G)
   b(j*3,78,-3,j*8,78,1,Q)
   b(j*3,79,-3,j*6,84,0,K)
   b(j*4,79,-3,j*6,83,0,S)
   for(let v of [1,-4]){
    for(let x of [3,5,7]){
     for(let y=70;y<78;y++){
      p(j*x,y,v,y%2===0?G:K)
      p(j*(x+1),y,v,y%2===0?C:Q)
     }
     p(j*x,69,v,G);p(j*(x+1),69,v,G)
     for(let y=70;y<78;y++)p(j*(x+1),y,v+(v>0?1:-1),y%2===0?S:Q)
     p(j*(x+1),69,v+(v>0?1:-1),G);p(j*(x+1),78,v+(v>0?1:-1),Q)
     p(j*x,78,v,C);p(j*(x+1),78,v,Q)
    }
    for(let y=79;y<=81;y++)for(let i of [5,6])p(i*j,y,v,y%2?B:K)
    for(let i of [5,6]){
     p(j*i,82,v,Q);p(j*i,83,v,C);p(j*i,84,v,Q)
    }
    for(let i=5;i<=6;i++)p(j*i,83,v+(v>0?1:-1),C)
   }
   for(let v of [0,-3]){
    line(3*j,69,v,77,J)
    p(3*j,78,v,C)
   }
  }
  // Arch opening, spring at the upper edge of the lower cornice.
  for(let x=-4;x<=4;x++){
   const r=Math.abs(x),low=[82,81,80,78,78][r]
   b(x,low,-3,x,84,0,S)
   for(let v of [1,-4]){
    line(x,low,v,84,(r%2)?S:K)
    p(x,low,v,Q)
    p(x,low+1,v,r===0||r===3?C:J)
    if(r===0){p(x,84,v,R);p(x,83,v,C)}
    if(r===2)p(x,83,v,G)
    if(r===3){p(x,82,v,G);p(x,83,v,C)}
    if(r===4){p(x,79,v,C);p(x,81,v,G)}
    if(r<3)p(x,low,v+(v>0?1:-1),r===0?C:Q)
   }
  }
  // Heavy horizontal cornice, two triangular recesses and a trapezoidal centre panel.
  b(-8,85,-4,8,85,1,Q)
  b(-8,86,-5,8,86,2,Q)
  for(let y=87;y<=90;y++){
   const max=8-(y-87)*2+(y===90?1:0),i=y-87
   for(let x=-max;x<=max;x++){
    const a=Math.abs(x)
    b(x,y,-3,x,y,0,S)
    for(let r of [1,-4]){
     const line=a===max||i===3||a===2+Math.min(i,1)
     p(x,y,r,line?G:S)
     if(y===87&&a===0)p(x,y,r,S)
    }
   }
  }
  for(let j of both){
   p(3*j,91,-1,C);p(3*j,92,-1,F)
  }
  p(0,91,-1,'sandstone_wall');p(0,92,-1,R);p(0,93,-1,F)
  // Paired small stone beasts sit on the shoulders, with their paws over the ball.
  stage(side<0?'north beasts':'south beasts')
  for(let j of both){
   b(j*7,79,-3,j*8,79,1,G)
   b(j*7,80,-2,j*8,80,0,T)
   p(j*7,79,2,C);p(j*7,78,2,Q)
   p(j*7,80,1,Q);p(j*8,80,1,K)
   p(j*7,81,0,C);p(j*8,81,-1,T)
   p(j*7,81,1,R);p(j*7,82,0,L);p(j*7,81,2,T);p(j*7,82,1,L)
   p(j*8,81,-2,F)
   p(j*9,79,-2,G);p(j*9,80,-2,L)
  }
 }
}
function walls20(h){
 const {put,box,col,stage,both}=h
 const A='air',D='dark_oak_planks',B='warped_planks',J='quartz_pillar',G='polished_diorite',K='cut_sandstone',S='smooth_sandstone',C='chiseled_quartz_block',Q='smooth_quartz',P='polished_andesite',X='cut_sandstone_slab',L='smooth_quartz_slab',F='ochre_froglight',T='calcite'
 const slate='deepslate_tiles',tile='deepslate_tile_slab',brick='mud_bricks',red='bricks',terra='terracotta',clay='white_terracotta',cream='birch_planks',dusk='cyan_terracotta',black='polished_blackstone',roof='deepslate_bricks',light='polished_granite',wood='stripped_spruce_log',bark='stripped_dark_oak_log',ochre='yellow_terracotta'
 const sizes=[[28,33,11,11,3,15],[36,24,16,16,4,13],[50,15,17,20,4,11],[63,11,13,12,4,9],[77,8,12,16,4,7]]
 const plan=[]
 for(let k of both)for(let [i,[depth,offset,south,north,thick,H]] of sizes.entries()){
  const width=k>0?south:north,nn=i+2,N=k<0
  stage((N?'北':'南')+nn)
  const p=(u,y,r,t)=>{if(u<0||u>=width||r<0||r>=thick||y<68)throw Error([k,nn,u,y,r,t])
    put(k*(offset+u),y,-depth-r,t)}
  const c=(u,lo,hi,r,t)=>{for(let y=lo;y<=hi;y++)p(u,y,r,t)}
  const line=(a,z,y,r,t)=>{for(let u=a;u<=z;u++)p(u,y,r,t)}
  const wall=(a,z,e,m,foot=G)=>{
   for(let u=a;u<=z;u++){
    for(let r=0;r<thick;r++)c(u,68,e-1,r,m)
    p(u,68,0,foot)
    p(u,69,0,foot)
   }
  }
  const cap=(u,lo,hi,m=slate,lip=tile)=>{
   for(let r=0;r<thick;r++)c(u,lo,hi,r,m)
   p(u,hi+1,0,lip)
  }
  const gable=(a,b,y,rise,body,edge,lip=L)=>{
   for(let x=a;x<=b;x++){
    const top=y+Math.min(rise,Math.min(x-a,b-x))
    for(let r=0;r<thick;r++){
     c(x,top+1,68+H+6,r,A);c(x,y,top,r,body)
    }
    p(x,top,0,edge);p(x,top+1,0,lip)
   }
  }
  function window(u,y,z,m,trim=Q,wide=1,glow=false){
   for(let x=u;x<u+wide;x++){
    c(x,y,z,0,A)
    for(let w=y;w<=z;w++)p(x,w,1,w===z&&glow?F:w===z-1?B:m)
    p(x,y-1,0,trim);p(x,z+1,0,trim)
   }
  }
  function door(u,y,trim=K,wood=D,w=1){
   for(let x=u;x<u+w;x++){
    c(x,69,y,0,wood);p(x,y+1,0,trim)
    p(x,y,0,B);p(x,71,0,x===u?'waxed_exposed_copper':D)
   }
  }
  function dormer(u,y,m=Q){
   p(u,y,0,black);p(u,y,1,m);p(u,y+1,0,m);p(u,y+2,0,tile)
  }
  // Only remove the previous roof inside each measured wall.
  for(let u=0;u<width;u++)for(let r=0;r<thick;r++)c(u,69,68+H+6,r,A)
  if(nn===2&&N){
   // Northern portal looks through to a counter and an arched upper light.
   wall(0,10,80,clay)
   for(let u=0;u<=10;u++)cap(u,80,81+Math.min(2,Math.min(u,10-u)),slate,tile)
   line(0,10,79,0,wood);line(0,10,70,0,K)
   door(1,76,K,bark);window(3,73,76,D,S,2);window(6,73,76,D,S,2)
   for(let i=1;i<=4;i++)p(i,77,0,wood)
   line(1,4,78,0,slate)
   for(let u=1;u<=4;u++)p(u,71,0,wood)
   p(1,70,0,D);p(4,70,0,D)
   gable(0,6,80,3,S,roof,tile)
   c(3,80,81,0,dusk);p(3,82,0,B)
   dormer(8,83)
  }else if(nn===2){
   // South gate frames a low wall with polygonal stonework.
   wall(0,10,78,S)
   for(let u=0;u<=10;u++){
    cap(u,78,79+Math.min(3,Math.floor(Math.min(u,10-u)*.85)),brick,'brick_slab')
    for(let y=69;y<=72;y++)p(u,y,0,[G,'andesite',P,'tuff',T][(u*3+y*5+Math.floor(u/3)+y)%5])
    p(u,73,0,K)
   }
   line(0,10,77,0,Q)
   c(0,69,76,0,J);c(6,69,76,0,J)
   window(5,74,75,D)
   gable(5,10,79,2,clay,D,'brick_slab')
  }else if(nn===3&&N){
   // Two short rows of eaves, a yard wall and one round gable window.
   wall(0,6,79,S);wall(7,9,76,K);wall(10,15,80,clay)
   for(let a of [0,10]){
    const z=a===0?6:15,e=a===0?79:80
    for(let u=a;u<=z;u++){
     cap(u,e,e+1+Math.min(1,u-a,z-u),roof,tile)
     p(u,e-1,0,wood)
    }
    for(let x of [a+1,z-1])window(x,73,76,black,S)
    door(a+3,76,S,D)
   }
   line(7,9,76,0,P);line(7,9,77,0,'stone_slab')
   for(let u=7;u<10;u++)for(let y=69;y<=71;y++)p(u,y,0,(u+y)%2?P:G)
   gable(10,15,80,2,clay,slate,tile)
   p(13,80,0,B);p(13,81,0,dusk)
   dormer(2,81);dormer(5,81)
  }else if(nn===3){
   // Paired storeys at south, long window bays on the inner facade.
   wall(0,8,82,brick,P);wall(9,15,80,clay,G)
   for(let u=0;u<16;u++){
    const end=u<9?8:15,a=u<9?0:9,e=u<9?82:80
    cap(u,e,e+1+Math.min(2,Math.min(u-a,end-u)),u<9?roof:brick,u<9?tile:'brick_slab')
    p(u,e-1,0,K)
    p(u,74,0,u<9?D:S)
   }
   for(let u of [1,3,5,7,10,12,14]){
    window(u,75,u<9?79:78,black,u<9?K:S,1,u===1||u===12)
    if(u!==3&&u!==12)window(u,70,73,D,u<9?K:S)
    else door(u,73,Q,bark)
   }
   gable(9,15,80,3,K,Q)
   dormer(2,85);dormer(5,85);dormer(7,84)
  }else if(nn===4&&N){
   wall(0,10,80,clay);wall(11,19,79,S)
   // Near the foot of the twin gables a small bridge is pictured in relief.
   gable(0,5,80,2,S,roof,tile);gable(5,10,80,2,S,roof,tile)
   for(let u of [1,3,5,7,9]){
    window(u,76,78,D,S)
    if(u===5)door(u,73,clay)
    else window(u,72,73,B,clay)
   }
   for(let u=0;u<=10;u++){
    const ht=69+Math.min(2,Math.floor(Math.min(u,10-u)/2))
    c(u,69,ht,0,P)
    if(u>=4&&u<=6)p(u,69,0,dusk)
    p(u,ht,0,Q)
    if(u%3===1)p(u,ht+1,0,C)
   }
   for(let u=11;u<=19;u++){
     cap(u,79,80+Math.min(2,u-11,19-u),slate,tile)
     p(u,78,0,D)
   }
   door(15,74,K)
   for(let u of [12,14,16,18])window(u,75,77,D,K)
   for(let u of [13,17])window(u,70,72,D)
   // One high dormer above the near roof.
   gable(13,17,81,2,K,slate,tile);p(15,81,0,D);p(15,82,0,B)
  }else if(nn===4){
   wall(0,6,80,K);wall(7,16,81,brick)
   gable(0,6,80,3,clay,K,L)
   for(let u=7;u<=16;u++){
    cap(u,81,82+Math.min(2,u-7,16-u),roof,tile)
    p(u,80,0,D)
   }
   for(let u of [1,3,5,8,10,12,14]){
    window(u,76,78,u<7?D:B,u<7?Q:brick)
    if(u===3||u===10)door(u,73,S)
    else window(u,71,73,black,u<7?K:brick)
   }
   for(let u of [9,12,14])dormer(u,84)
   for(let u=0;u<=7;u++){
    c(u,69,70,0,u%2?G:P)
    if(u%2===0)c(u,71,73,0,J)
    p(u,74,0,Q)
   }
  }else if(nn===5&&N){
   wall(0,6,76,S);wall(7,11,79,G)
   gable(0,6,76,3,clay,brick,'brick_slab')
   for(let u=7;u<12;u++)cap(u,79,80+Math.min(1,u-7,11-u),slate,tile)
   door(3,73,Q);window(1,72,73,black);window(5,72,73,black)
   for(let u of [8,10]){window(u,71,73,D,K);window(u,75,77,black,Q,1,true)}
   p(3,77,0,B);dormer(9,81,K)
   line(0,6,75,0,K)
   for(let x of [0,3,6])p(x,76,0,C)
  }else if(nn===5){
   wall(0,5,76,clay);wall(6,12,79,K)
   gable(0,5,76,2,S,slate,tile);gable(6,12,79,3,G,brick,'brick_slab')
   door(2,73,Q,black)
   for(let u of [1,4])window(u,73,74,D,K)
   for(let u of [7,9,11]){
    window(u,75,77,black,S)
    if(u===9)door(u,73,K)
    else window(u,71,73,D)
   }
   for(let u=0;u<6;u++)p(u,75,0,wood)
   p(9,80,0,B)
  }else if(nn===6&&N){
   wall(0,7,74,clay);wall(8,15,77,K)
   gable(0,3,74,1,S,roof,tile);gable(4,7,74,1,S,roof,tile)
   for(let u of [1,5])door(u,72,G,D)
   for(let u of [2,6])window(u,71,72,black,clay)
   // A closed painted gateway with a central arched niche and side panels.
   for(let u=8;u<16;u++){
    p(u,76,0,Q);p(u,77,0,C);p(u,78,0,X)
    if(u===8||u===15||u===10||u===13)c(u,69,75,0,J)
   }
   for(let u of [11,12]){c(u,69,73,0,P);p(u,74,0,B);p(u,75,0,C)}
   for(let u of [9,14])window(u,71,73,D,K)
   for(let u of [8,11,15]){p(u,78,0,K);p(u,79,0,L)}
  }else{
   wall(0,6,74,P);wall(7,11,76,clay)
   // Stepped buttresses and three small guard houses visible in the distance.
   for(let u=0;u<7;u++){
    const top=73+Math.floor(u/3)
    for(let r=0;r<thick;r++)c(u,73,top,r,dusk)
    p(u,top,0,K);p(u,top+1,0,X)
    if(u%2===0)c(u,69,top-1,0,G)
   }
   for(let u of [1,3,5]){
    let t=74+Math.floor(u/3)
    p(u,t,0,B);p(u,t+1,0,Q);p(u,t+2,0,tile)
   }
   gable(7,11,76,2,clay,roof,tile)
   door(9,73,S,bark)
   for(let u of [8,10])window(u,73,74,B,K)
  }
  plan.push([k,nn,depth,offset,width,thick])
 }
 return {plan}
}
function horizon20(h){
 const {put,stage}=h
 stage('东尽端长墙与画中山水')
 const p=(u,y,d,t)=>put(u,y,-113-d,t)
 const A='air',S='smooth_sandstone',K='cut_sandstone',P='polished_andesite',T='tuff',M='moss_block',G='polished_diorite',C='cyan_terracotta',L='light_gray_terracotta',D='gray_terracotta',B='warped_planks'
 const profile=(x,pts)=>{
  for(let i=1;i<pts.length;i++){let [a,u]=pts[i-1],[b,v]=pts[i];if(x>=a&&x<=b)return Math.round(u+(v-u)*(x-a)/(b-a))}
  throw Error(x)
 }
 const far=[[-25,12],[-21,15],[-18,14],[-14,17],[-11,16],[-7,19],[-3,16],[0,14],[3,15],[7,19],[11,16],[14,18],[18,17],[20,14],[23,15],[25,13]]
 const mid=[[-25,9],[-18,10],[-14,11],[-10,8],[-5,14],[-2,12],[1,8],[5,10],[11,14],[15,11],[18,12],[22,10],[25,9]]
 const close=[[-25,5],[-22,9],[-15,7],[-11,6],[-8,9],[-1,4],[1,2],[4,3],[6,5],[11,9],[14,8],[17,9],[20,5],[25,7]]
 for(let u=-25;u<=25;u++){
  for(let d=0;d<3;d++){
   p(u,68,d,'polished_diorite');p(u,69,d,K);p(u,70,d,S)
   for(let y=71;y<=81;y++)p(u,y,d,A)
  }
  let a=68+profile(u,far),b=68+profile(u,mid),c=68+profile(u,close)
  for(let y=71;y<=a;y++){
   let ice=a-y<2&&a>83
   p(u,y,2,ice?G:(a-y===3&&u%4!==0?L:'clay'))
  }
  for(let y=71;y<=b;y++)p(u,y,1,y===b?P:(b-y===3||b-y===5&&u%5!==0)?L:C)
  for(let y=71;y<=c;y++)p(u,y,0,y===c?M:y===c-1?T:(u+y)%9===0?C:D)
  if(Math.abs(u)<=3){p(u,69,0,S);p(u,70,0,S)}
  if(c>=72&&c<77&&u%3===0)p(u,c+1,0,M)
 }
 // Northern tower and little houses, distant ramparts at the south horizon.
 for(let u=-20;u<=-12;u++){
  const top=u< -15?80:78
  for(let y=74;y<top;y++)p(u,y,0,y%2&&u%2===0?B:S)
  p(u,top,0,D);p(u,top+1,0,P)
 }
 for(let y=82;y<=84;y++)p(-18,y,0,y<84?K:'cut_sandstone_slab')
 for(let u=6;u<=17;u++){
  const t=72+Math.floor((u-6)/3)
  for(let y=70;y<=t;y++)p(u,y,0,(u-(t-y))%3===0?P:G)
  p(u,t+1,0,K)
  if(u%3===1){p(u,t+2,0,B);p(u,t+3,0,D)}
 }
 for(let [u,y] of [[-22,74],[-11,72],[-7,73],[-3,71],[5,71],[20,73],[23,72]]){
  for(let l=70;l<=y;l++)p(u,l,0,'dark_oak_planks')
  p(u-1,y,0,M);p(u,y,0,M);p(u+1,y,0,M);p(u,y+1,0,M)
 }
}
function plaza20(h){
 const {put,stage,both}=h
 const S='smooth_sandstone',K='cut_sandstone',G='polished_diorite',Q='smooth_quartz',P='polished_andesite'
 const plants=[[1,23,33,4,2],[-1,21,31,5,2],[1,18,40,4,2],[-1,16,45,4,2],[1,12,50,3,2],[-1,10,56,3,1],[1,9,69,3,2],[-1,7,73,2,1],[1,6,80,2,1],[-1,6,88,2,1]]
 function inside(u,d){let a=Math.abs(u)
  if(d>=16&&d<=25&&a>=25)return false
  for(let [n,i]of [[28,33],[36,24],[50,15],[63,11],[77,8]])if(d>=n&&d<n+4&&a>=i)return false
  return true
 }
 stage('湖东岸平台与收窄路心')
 for(let d=2;d<=112;d++){
  let r=d<16?44:d<26?25:Math.max(4,Math.round(32-.26*d))
  for(let u=-r;u<=r;u++){
   if(!inside(u,d))continue
   const edge=r-Math.abs(u),b=d<16
   let t=S
   if(b)t=d===2||d===15?G:d===3||d===14?Q:Math.abs(u)===44?P:d%6===2||Math.abs(u)%9===8?K:S
   else{
    if(edge===0)t=K
    if(edge===1)t=S
    if(d%13===0)t=K
    if(edge>1&&Math.cos(d*.67+u*.37)+.3*Math.cos(d*.2)-.5*Math.cos(u*.4)>1.4)t='sandstone'
   }
   put(u,68,-d,t)
  }
 }
 // The foot of each wall is kept clear. Low stone and foliage groups flank the painted road.
 stage('近墙石畔地被')
 for(let [k,x,d,ru,rd] of plants){
  for(let i=-ru;i<=ru;i++)for(let j=-rd;j<=rd;j++){
   let u=k*(x+i),v=-d+j,d2=i*i/ru**2+j*j/rd**2
   if(d2>1.05||Math.abs(u)<5||!inside(u,-v)||h.get(u,69,v))continue
   let stone=d2<.5&&i>=0
   put(u,68,v,stone?'andesite':d2<.62?'moss_block':'tuff')
   if(stone){
    put(u,69,v,(i+j)%3===0?'mossy_cobblestone':'andesite')
    if(i===1&&j===0)put(u,70,v,'oak_leaves[persistent=true]')
   }else if(d2<.62&&j!==1)put(u,69,v,'andesite_slab')
  }
 }
}
function steps20(h){
 const {stage,put}=h
 stage('方河东岸蹬道')
 // Plate XX shows a plain coping on this bank. The inscribed western rail is untouched.
 for(let k of [-1,1])for(let u=14;u<=46;u++){
   put(k*u,69,1,'smooth_quartz_slab')
   for(let y=70;y<=72;y++)put(k*u,y,1,'air')
 }
 // Dry treads only. Keep the submerged toes, water and western bottle posts.
 const radii=[8,9,10,11,12,13]
 for(let j=0;j<6;j++)for(let u=-13;u<=13;u++){
   let y=68-Math.floor(j/2),v=1+j
   let back=Math.abs(u)>radii[j]
   let top=138-j-(back?1:0)
   if(top<2*y+1){
    put(u,y,v,'air');put(u,y-1,v,'smooth_quartz')
   }else put(u,y,v,top%2?'smooth_quartz_slab':'smooth_quartz')
 }
}
function street20Plan(hewn,boxer,gate,walls,horizon,plaza,steps){
 const h=hewn()
 gate(h);const {plan}=walls(h);horizon(h);plaza(h);steps(h)
 const palette=[...new Set(h.world.values())].sort()
 const priority=t=>t==='air'?0:t.includes('leaves')?2:1
 const sections=boxer(h.world,[1,2,0]).sort((a,b)=>priority(a[6])-priority(b[6])||a[1]-b[1])
 const boxes=sections.map(([u,y,v,U,Y,V,t])=>[4962-V,y,648+u,4962-v,Y,648+U,palette.indexOf(t)])
 return {version:1,title:'湖东线法画与方河东岸',object:814,unit:'m041',origin:[4962,69,648],anchors:[[5012,68,648,"cut_sandstone"],[4981,74,619,"polished_granite"],[4981,74,677,"polished_granite"],[4978,84,614,"smooth_quartz"],[4978,84,682,"smooth_quartz"],[5075,69,648,"smooth_sandstone"],[4961,69,634,"chiseled_quartz_block"],[4961,69,662,"chiseled_quartz_block"],[4959,67,648,"smooth_quartz"]],trees:[],walls:plan,volume:h.world.size,blocks:[...h.world.values()].filter(t=>t!=='air').length,palette,boxes}
}
module.exports={hewn,boxes17,gate20,walls20,horizon20,plaza20,steps20,street20Plan}
if(require.main===module){
 const fs=require('node:fs'),path=require('node:path'),root=path.resolve(__dirname,'..')
 if(fs.existsSync(path.join(root,'PAUSE')))throw Error('暂停')
 const data=street20Plan(hewn,boxes17,gate20,walls20,horizon20,plaza20,steps20),s=JSON.parse(fs.readFileSync(path.join(root,'data','street20.json'),'utf8'))
 if(JSON.stringify(data)!==JSON.stringify(s))throw Error('湖东线法画清单有变')
 console.log(data.title,data.volume,data.blocks,data.trees.length)
}
