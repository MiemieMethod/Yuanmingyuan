'use strict'
// Independent 1.20.1 Anvil verifier. Never opens the files for writing.
// npm --prefix tmp/independent install --ignore-scripts prismarine-provider-anvil prismarine-registry prismarine-nbt prismarine-chunk vec3
const fs=require('node:fs'), path=require('node:path'), zlib=require('node:zlib'), assert=require('node:assert/strict')
const {Worker, isMainThread, parentPort, workerData} = require("node:worker_threads")
const load=require('node:module').createRequire(path.resolve('tmp/independent/package.json'))
const nbt=load('prismarine-nbt')
const registry=load('prismarine-registry')('1.20.1')
const Block=load('prismarine-block')(registry)
const { Vec3 }=load("vec3")
const provider=load("prismarine-provider-anvil").chunk(registry)
const edition=process.argv[2]
assert.match(edition,/^\d\d[0-9a-z]*$/,'明确指定要复读的冻结模型')
console.log('核验工程版本',edition,isMainThread?'main':'worker')
const root=path.resolve('tmp/edition'+edition)
const cache=path.resolve('tmp/stage'+edition+'/grid')
const files=path.join(root,'圆明三园·复原游览')
const read=(f)=>JSON.parse(fs.readFileSync(path.join(root,f+'.json'),'utf8'))
const points=read('visits'),signs=read('plaque'), stats=read('summary')
const coords=new Set([...points.map(r=>[r.x,r.z]),...signs.map(p=>[p[0],p[2]])].map(([x,z])=>(x>>4)+','+(z>>4)))
const inscriptions=new Map(signs.map(([x,y,z,text])=>[x+','+y+','+z,text]))
const where=path.join(files,'region')
const getByName=(n,attr={})=>Block.fromProperties(n,attr,0).stateId
const air=getByName('air'),caveAir=getByName('cave_air'),voidAir=getByName('void_air'),rock=getByName('stone'),bed=getByName('bedrock')
const known=new Map()
function state(k){
  const key=JSON.stringify(k)
  if(known.has(key))return known.get(key)
  const n=k.Name.replace(/^minecraft:/,'')
  const id=getByName(n,k.Properties)
  const r=Block.fromStateId(id)
  assert.equal(n,r.name)
  const attr=r.getProperties()
  for(let [a,v] of Object.entries(k.Properties||{}))assert.equal(String(attr[a]),String(v),'属性不符 '+key+' '+a+' '+JSON.stringify(attr))
  known.set(key,id)
  return id
}
function bits(data,k,b,p){
  const pair=data[(k/p)|0], n=(k%p)*b
  const a=(n>=32?pair[0]>>>(n-32):n+b<=32?pair[1]>>>n:(pair[1]>>>n)|(pair[0]<<(32-n)))
  return a&((1<<b)-1)
}
function check(){
  if(fs.existsSync("PAUSE"))throw Error("PAUSE")
}
function scan(filename) {
  check()
  const [_,rx,rz]=filename.split('.').map(Number)
  const raw=fs.readFileSync(path.join(where,filename))
  assert.equal(raw.byteLength%4096,0)
  const occupied=new Uint8Array(raw.length/4096)
  occupied[0]=occupied[1]=1
  const buf=zlib.inflateSync(fs.readFileSync(path.join(cache,rx+'-'+rz+'.deflate')))
  assert.equal(buf.length,512*144*512*2)
  const grid=new Uint16Array(buf.buffer,buf.byteOffset,buf.length/2)
  const spec=path.resolve(cache,'../tablets/tablets.json')
  if(fs.existsSync(spec)){
    const plan=JSON.parse(fs.readFileSync(spec,'utf8'))
    if(parseInt(edition,10)>=73&&rx===8&&(rz===2||rz===3)){
      const cards=JSON.parse(fs.readFileSync(path.resolve(cache,'../tablets/xiawei-slots63.json'),'utf8'))
      assert.equal(cards.length,192)
      assert.equal(new Set(cards.map(c=>c[6])).size,192)
      const offset=(x,y,z)=>((z%512)*144+(y-48))*512+x%512
      const shelf=plan.bookcases.images
      assert.equal(shelf.length,32)
      let seen=0
      for (const [x,y,z,uid,bx,bz,mid] of cards){
        assert([6393,6377,6361].includes(uid))
        assert.equal(x>>9,8)
        assert.equal(z>>9===2||z>>9===3,true)
        const image=shelf.find(s=>mid>=s.first&&mid<s.first+15)
        assert(image)
        const [u,v,w]=image.back
        const [dx,dz]={west:[-1,0],north:[0,-1],south:[0,1]}[image.front]
        const j=(mid-image.first)%3-1
        assert.deepEqual([bx,y,bz,x,z],[u+j*dz,v+4-Math.floor((mid-image.first)/3),w-j*dx,bx+dx,bz+dz])
        if((z>>9)!==rz)continue
        assert.equal(bz>>9,rz)
        assert.equal(grid[offset(bx,y,bz)],getByName('bookshelf'))
        assert.equal(grid[offset(x,y,z)],uid)
        grid[offset(x,y,z)]=air
        seen++
      }
      assert.equal(seen,96)
    }
    assert.equal(signs.length+plan.passed,plan.existing)
    for(const row of plan.tablets){
      const [x,y,z]=row.p
      if ((x>>9)===rx&&(z>>9)===rz){
        const at=((z%512)*144+(y-48))*512+x%512
        assert.equal(grid[at],row.sid)
        grid[at]=air
      }
    }
  }
  if(parseInt(edition,10)>=37&&rx===7&&rz===1){
    const list=JSON.parse(fs.readFileSync(path.resolve('tmp/audit'+edition,'aviary/替换清单.json'),'utf8'))
    const rest=new Set()
    for(let z of [645,651]){
      for(let x=3588;x<=3590;x++)for(let y=69;y<=76;y++)rest.add([x,y,z].join(','))
      rest.add([3588,72,z===645?646:650].join(','))
    }
    assert.equal(list.length,50)
    for(let [x,y,z,name] of list){
      assert.ok(rest.delete([x,y,z].join(',')))
      const at=((z%512)*144+(y-48))*512+x%512
      const [id,attrs]=name.replace(']','').split('[')
      assert.ok(['iron_bars','polished_blackstone_brick_wall','waxed_weathered_cut_copper','waxed_weathered_cut_copper_slab','waxed_weathered_cut_copper_stairs','stone_button'].includes(id))
      const prop=Object.fromEntries(attrs?attrs.split(',').map(s=>s.split('=')):[])
      assert.equal(state({Name:'minecraft:'+id,Properties:prop}),grid[at])
      grid[at]=air
    }
    assert.equal(rest.size,0)
  }
  if(parseInt(edition,10)>=57 && rx===8 && rz===1){
    const list=JSON.parse(fs.readFileSync(path.resolve('tmp/audit'+edition,'baroque/换格记录.json'),'utf8'))
    assert.deepEqual(list,JSON.parse(fs.readFileSync(path.resolve('data/baroque57/occupancy.json'),'utf8')))
    const fixed=JSON.parse(fs.readFileSync(path.resolve('data/baroque57/paving.json'),'utf8'))
    const at=(x,y,z)=>((z%512)*144+(y-48))*512+x%512
    const distinct=new Set()
    let phys=0
    assert.equal(fixed.length,96)
    for(const [x,y,z,name,to] of [...list,...fixed]){
      const [id,prop]=name.replace(']','').split('['),key=[x,y,z].join(',')
      assert(!distinct.has(key));distinct.add(key)
      assert(!['water','air','barrier','cave_air','sea_lantern'].includes(id))
      const turn=z<701,dx=Math.abs(x-4204)-(turn?41:49),dz=z-(turn?684:708),h=y-(turn?74:71)
      const a=turn?Math.abs(4*dx-3*dz)/5:Math.abs(dx),v=turn?Math.abs(3*dx+4*dz)/5:Math.abs(dz)
      assert(turn?a<=6.41&&v<=2.41&&h>=-1&&h<=14:a<=5&&v<=2&&h>=-1&&h<=11)
      assert.equal(grid[at(x,y,z)],state({Name:'minecraft:'+id,Properties:Object.fromEntries(prop?prop.split(',').map(t=>t.split('=')):[])}))
      if(h===-1){assert.equal(to,undefined);continue}
      const core=turn?(a>=2.7&&a<=3.89&&v<=(h<6?.69:.56)&&h<=8)||(a<=4.2&&v<=.56&&h===9):v<=1&&((a>=2&&h<=5)||(h>=6&&h<=8))
      assert.equal(to,core?'barrier':'air')
      if(core)phys++
      grid[at(x,y,z)]=core?getByName('barrier'):air
    }
    assert.equal(phys,576)
    assert.equal(distinct.size,1440)
  }
  if(parseInt(edition,10)>=56 && rx===8 && rz===1){
    const list=JSON.parse(fs.readFileSync(path.resolve('tmp/audit'+edition,'obelisk/换格记录.json'),'utf8'))
    const inset=parseInt(edition,10)>=59
    assert.deepEqual(list,JSON.parse(fs.readFileSync(path.resolve(parseInt(edition,10)>=78?'data/obelisk56/occupancy68.json':inset?'data/obelisk56/occupancy49.json':parseInt(edition,10)>=57?'data/obelisk56/occupancy47.json':'data/obelisk56/occupancy.json'),'utf8')))
    const fixed=JSON.parse(fs.readFileSync(path.resolve(inset?'data/obelisk56/paving49.json':'data/obelisk56/paving.json'),'utf8'))
    const at=(x,y,z)=>((z%512)*144+(y-48))*512+x%512
    const distinct=new Set()
    let phys=0
    assert.equal(fixed.length,30)
    for(const [x,y,z,name,to] of [...list,...fixed]){
      const [id,prop]=name.replace(']','').split('['),key=[x,y,z].join(',')
      assert(!distinct.has(key));distinct.add(key)
      assert(!['water','air','barrier','cave_air','sea_lantern'].includes(id))
      const a=Math.abs(Math.abs(x-4204)-25),v=Math.abs(z-694)
      assert(a<=(parseInt(edition,10)>=57?5:4)&&v<=4&&y>=68&&y<=82)
      assert.equal(grid[at(x,y,z)],state({Name:'minecraft:'+id,Properties:Object.fromEntries(prop?prop.split(',').map(t=>t.split('=')):[])}))
      if(y===68){assert.equal(to,undefined);continue}
      const pad=x>4204?4228:4180,u=Math.abs(x-pad)
      if(inset&&u===3&&v<=1&&y===70){
        assert.equal(id,'smooth_sandstone_stairs')
        const props={facing:x<pad?'east':'west',half:'top',shape:'straight',waterlogged:'false'}
        assert.deepEqual(Object.fromEntries(prop.split(',').map(t=>t.split('='))),props)
        assert.equal(to,'polished_diorite_stairs['+prop+']')
        grid[at(x,y,z)]=state({Name:'minecraft:polished_diorite_stairs',Properties:props})
        phys++;continue
      }
      const base=inset?u<=(y===71?3:2):a<=2
      const core=(base&&v<=1&&y<=71)||(a<=1&&v<=1&&y>=72&&y<=73)||(a+v===0&&y>=75&&y<=79)
      assert.equal(to,core?'barrier':'air')
      if(core)phys++
      grid[at(x,y,z)]=core?getByName('barrier'):air
    }
    assert.equal(phys,inset?160:136)
    assert.equal(distinct.size,parseInt(edition,10)>=78?540:inset?532:parseInt(edition,10)>=57?520:502)
  }
  if(parseInt(edition,10)>=55 && rx===8 && rz===1){
    const list=JSON.parse(fs.readFileSync(path.resolve('tmp/audit'+edition,'urn/换格记录.json'),'utf8'))
    assert.deepEqual(list,JSON.parse(fs.readFileSync(path.resolve('data/urn55/occupancy.json'),'utf8')))
    const fixed=JSON.parse(fs.readFileSync(path.resolve('data/urn55/paving.json'),'utf8'))
    const at=(x,y,z)=>((z%512)*144+(y-48))*512+x%512
    const distinct=new Set()
    let phys=0
    assert.equal(fixed.length,98)
    for(const [x,y,z,name,to] of [...list,...fixed]){
      const [id,prop]=name.replace(']','').split('['),key=[x,y,z].join(',')
      assert(!distinct.has(key));distinct.add(key)
      assert(!['water','air','barrier','cave_air','sea_lantern'].includes(id))
      const a=Math.abs(Math.abs(x-4204)-17),v=Math.abs(z-683)
      assert(a<=3&&v<=3&&y>=68&&y<=80)
      assert.equal(grid[at(x,y,z)],state({Name:'minecraft:'+id,Properties:Object.fromEntries(prop?prop.split(',').map(t=>t.split('=')):[])}))
      if(y===68){assert.equal(to,undefined);continue}
      const core=(a<=1&&v<=1&&y<=72)||(a+v===0&&[73,76,77].includes(y))
      assert.equal(to,core?'barrier':'air')
      if(core)phys++
      grid[at(x,y,z)]=core?getByName('barrier'):air
    }
    assert.equal(phys,78)
    assert.equal(distinct.size,488)
  }
  if(parseInt(edition,10)>=53 && rx===8 && rz===1){
    const list=JSON.parse(fs.readFileSync(path.resolve('tmp/audit'+edition,'screen/换格记录.json'),'utf8'))
    const known=JSON.parse(fs.readFileSync(path.resolve('data/screen53/occupancy.json'),'utf8'))
    assert.deepEqual(list,known)
    let phys=0
    const distinct=new Set()
    const at=(x,y,z)=>((z%512)*144+(y-48))*512+x%512
    for(const [x,y,z,name,to] of list){
      const [id,prop]=name.replace(']','').split('['),key=[x,y,z].join(',')
      assert(!distinct.has(key));distinct.add(key)
      assert(!['water','air','barrier','sea_lantern'].includes(id))
      const a=Math.abs(x-4204),v=696-z,h=y-71,delta=v-Math.max(.24,.24*a-.72,.48*a-3.6)
      assert(a<=22&&v>=-2&&v<=11&&h>=0&&h<=24)
      const core=(a<=20&&-.85<=delta&&delta<=.54&&h<=17)||
         (a===21&&(v===5||v===6)&&h<=17)||(a<=2&&v===5&&h<=5)||
         (a<=3&&[6,7,8].includes(v)&&h<=1)||(a===4&&[7,8,9].includes(v)&&h<=1)||
         (a===6&&v===8&&h===0)||(8<=a&&a<=14&&v===7&&h<=Number(a===8||a===14))||
         (a===8&&[4,5,6].includes(v)&&h<=Number(v===4))
      if(core)phys++
      assert.equal(to,core?'barrier':'air')
      assert.equal(grid[at(x,y,z)],state({Name:'minecraft:'+id,Properties:Object.fromEntries(prop?prop.split(',').map(t=>t.split('=')):[])}))
      grid[at(x,y,z)]=core?getByName('barrier'):air
    }
    assert.equal(phys,1142)
    assert.equal(distinct.size,3840)
  }
  if(parseInt(edition,10)>=52 && rx===8 && rz===1){
    const list=JSON.parse(fs.readFileSync(path.resolve('tmp/audit'+edition,'cascade/换格记录.json'),'utf8'))
    const known=JSON.parse(fs.readFileSync(path.resolve('data/cascade52/occupancy.json'),'utf8'))
    assert.deepEqual(list,known)
    let phys=0
    const distinct=new Set()
    const at=(x,y,z)=>((z%512)*144+(y-48))*512+x%512
    for(const [x,y,z,name,to] of list){
      const [id,prop]=name.replace(']','').split('['),key=[x,y,z].join(',')
      assert(!distinct.has(key));distinct.add(key)
      assert(!['water','air','barrier','sea_lantern'].includes(id))
      const a=Math.abs(x-4204),v=z-605
      assert(a<=18&&z>=599&&z<=619&&y>=69&&y<=109)
      const core=(v>=-6&&v<=-3&&(y<=75||(a<=6&&y<=90)||(a>=13&&a<=17&&y<=89)))||
        (a>=13&&a<=17&&v>=-2&&v<=1&&y<=89)||(a<=7&&v>=-2&&v<=0&&y<=75)||
        (a<=6&&v>=0&&v<=6&&y===69)||(a<=3&&v>=-2&&v<=4&&y<=72)
      if(core)phys++
      assert.equal(to,core?'barrier':'air')
      assert.equal(grid[at(x,y,z)],state({Name:'minecraft:'+id,Properties:Object.fromEntries(prop?prop.split(',').map(t=>t.split('=')):[])}))
      grid[at(x,y,z)]=core?getByName('barrier'):air
    }
    assert.equal(phys,3360)
    assert.equal(distinct.size,7710)
  }
  if(parseInt(edition,10)>=51 && rx===8 && rz===1){
    const list=JSON.parse(fs.readFileSync(path.resolve('tmp/audit'+edition,'spires/换格记录.json'),'utf8'))
    const known=JSON.parse(fs.readFileSync(path.resolve(parseInt(edition,10)>=78?'data/spire51/occupancy68.json':'data/spire51/occupancy.json'),'utf8'))
    assert.deepEqual(list,known)
    const distinct=new Set()
    const stats=[[0,0],[0,0]]
    const at=(x,y,z)=>((z%512)*144+(y-48))*512+x%512
    for(const [x,y,z,name,to] of list){
      const [id,prop]=name.replace(']','').split('['),key=[x,y,z].join(',')
      assert(!distinct.has(key));distinct.add(key)
      assert(!['water','air','barrier','sea_lantern'].includes(id))
      const side=Number(x>4204),dx=Math.abs(x-(side?4265:4143)),dz=Math.abs(z-644),r=Math.max(dx,dz)
      assert(dx*dx+dz*dz<=225&&y>=69&&y<=103)
      const core=(r<=2&&y<=74)||(r<=1&&y>=75&&y<=85)||(r===0&&y>=86&&y<=94)
      assert.equal(to,core?'barrier':'air')
      assert.equal(grid[at(x,y,z)],state({Name:'minecraft:'+id,Properties:Object.fromEntries(prop?prop.split(',').map(t=>t.split('=')):[])}))
      grid[at(x,y,z)]=core?getByName('barrier'):air
      stats[side][0]++
      if(core)stats[side][1]++
    }
    assert.equal(distinct.size,parseInt(edition,10)>=78?3666:3614)
    assert.deepEqual(stats,parseInt(edition,10)>=78?[[1833,258],[1833,258]]:[[1807,258],[1807,258]])
    for(const x of [4143,4265]){
      let wet=0,stone=0,bronze=0,quart=0
      for(let a=-15;a<=15;a++)for(let b=-15;b<=15;b++){
        const value=grid[at(x+a,68,644+b)]
        if(value===getByName('water',{level:0}))wet++
        if(Math.max(Math.abs(a),Math.abs(b))<=3&&value===getByName('cut_sandstone'))stone++
        if(value===getByName('waxed_exposed_copper'))bronze++
        if(a*a+b*b<=225&&value===getByName('chiseled_quartz_block'))quart++
      }
      assert.deepEqual([wet,stone,bronze,quart],[744,49,8,80])
    }
  }
  if(parseInt(edition,10)>=50 && rx===8 && rz===1){
    const list=JSON.parse(fs.readFileSync(path.resolve('tmp/audit'+edition,'hunt/换格记录.json'),'utf8'))
    const known=JSON.parse(fs.readFileSync(path.resolve('data/hunt50/occupancy.json'),'utf8'))
    assert.deepEqual(list,known)
    const distinct=new Set()
    let solid=0
    const at=(x,y,z)=>((z%512)*144+(y-48))*512+x%512
    for(const [x,y,z,name,to] of list){
      const [id,prop]=name.replace(']','').split('['),key=[x,y,z].join(',')
      assert(!distinct.has(key));distinct.add(key)
      assert(!['water','air','barrier','sea_lantern'].includes(id))
      assert(x>=4167&&x<=4241&&z>=609&&z<=639&&y>=69&&y<=96)
      const physical=(x===4204&&z>=625&&z<=628&&y>=72&&y<=74)||(y===70&&z===611&&Math.abs(x-4204)===34)
      assert.equal(to,physical?'barrier':'air')
      assert.equal(grid[at(x,y,z)],state({Name:'minecraft:'+id,Properties:Object.fromEntries(prop?prop.split(',').map(t=>t.split('=')):[])}))
      grid[at(x,y,z)]=physical?getByName('barrier'):air
      if(physical)solid++
    }
    assert.equal(distinct.size,1028)
    assert.equal(solid,14)
    let wet=0
    for(let x=4162;x<=4246;x++)for(let z=607;z<=647;z++){
      if(grid[at(x,68,z)]===getByName('water',{level:0}))wet++
    }
    assert.equal(wet,1855)
  }
  if(parseInt(edition,10)>=49 && rx===6 && rz===1){
    const list=JSON.parse(fs.readFileSync(path.resolve('tmp/audit'+edition,'fountain/换格记录.json'),'utf8'))
    const known=JSON.parse(fs.readFileSync(path.resolve('data/fountain49/occupancy.json'),'utf8'))
    assert.deepEqual(list,known)
    const distinct=new Set()
    let solid=0,north=0
    const at=(x,y,z)=>((z%512)*144+(y-48))*512+x%512
    for(const [x,y,z,name,to] of list){
      const [id,prop]=name.replace(']','').split('['),key=[x,y,z].join(',')
      const dx=Math.abs(x-3500),dz=Math.abs(z-648)
      const r=Math.max(dx,dz),s=z>=768
      assert(!distinct.has(key));distinct.add(key)
      assert(!['water','air','barrier','sea_lantern'].includes(id))
      if(!s)north++
      assert(s ? (x>=3488&&x<=3512&&z<=775&&y>=69&&y<=92) :
        ((r<=2&&y>=71&&y<=79)||(r>=6&&r<=7&&y>=69&&y<=71)))
      const physical=s ? x===3501&&(y===69||(y===70&&z===771)) :
        (r===0&&y<=72)||(y===69&&(dx===4&&dz===7||dx===7&&dz===4||dx===6&&dz===6))
      assert.equal(to,physical?'barrier':'air')
      assert.equal(grid[at(x,y,z)],state({Name:'minecraft:'+id,Properties:Object.fromEntries(prop?prop.split(',').map(t=>t.split('=')):[])}))
      grid[at(x,y,z)]=physical?getByName('barrier'):air
      if(physical)solid++
    }
    assert.equal(distinct.size,240)
    assert.equal(north,149)
    assert.equal(solid,19)
    for(let x=3500;x<3503;++x)for(let z=768;z<772;++z)assert.equal(grid[at(x,68,z)],getByName('polished_diorite'))
    let wet=0,lit=0
    for(let x=3496;x<=3504;x++)for(let z=644;z<=652;z++){
      if(grid[at(x,70,z)]===getByName('water',{level:0}))wet++
      if(grid[at(x,69,z)]===getByName('sea_lantern'))lit++
    }
    assert.equal(wet,60)
    assert.equal(lit,4)
  }
  if(parseInt(edition,10)>=48 && rx===3 && rz===2){
    const list=JSON.parse(fs.readFileSync(path.resolve('tmp/audit'+edition,'lan/换格记录.json'),'utf8'))
    const want=[[1724,74,1294,'south'],...[1723,1724,1725].map(x=>[x,71,1292,'north'])]
    const at=(x,y,z)=>((z%512)*144+(y-48))*512+x%512
    assert.equal(list.length,4)
    for(let i=0;i<4;i++){
      const [x,y,z,facing]=want[i]
      assert.deepEqual(list[i],[x,y,z,'stone_button[face=wall,facing='+facing+',powered=false]','air'])
      assert.equal(grid[at(x,y,z)],getByName('stone_button',{face:'wall',facing,powered:'false'}))
      grid[at(x,y,z)]=air
    }
    for(let x=1723;x<=1725;x++)for(let y=71;y<=74;y++){
      assert.equal(grid[at(x,y,1293)],getByName(y===71?'polished_diorite':'smooth_stone'))
      for(let z of [1292,1294])assert.equal(grid[at(x,y,z)],air)
    }
  }
  if(parseInt(edition,10)>=47 && rx===2 && rz===5){
    const list=JSON.parse(fs.readFileSync(path.resolve('tmp/audit'+edition,'lion/换格记录.json'),'utf8'))
    const want=new Map(JSON.parse(fs.readFileSync(path.resolve('data/lion47/occupancy.json'),'utf8')).map(([x,y,z,i,j])=>[[x,y,z].join(','),[i,j]]))
    assert.equal(want.size,130)
    let solid=0
    for(const [x,y,z,name,to] of list){
      const [id,prop]=name.replace(']','').split('['),key=[x,y,z].join(',')
      const dx=Math.min(Math.abs(x-1280),Math.abs(x-1312)),dz=z-2689
      assert(dx<=2&&Math.abs(dz)<=3&&y>=71&&y<=75)
      assert.deepEqual(want.get(key),[id,to])
      assert(want.delete(key))
      const physical=(y<=74&&dx<=1&&Math.abs(dz)<=1)||(y===75&&dx===0&&dz>=0&&dz<=1)
      assert.equal(to,physical?'barrier':'air')
      const at=((z%512)*144+(y-48))*512+x%512
      assert.equal(grid[at],state({Name:'minecraft:'+id,Properties:Object.fromEntries(prop?prop.split(',').map(t=>t.split('=')):[])}))
      grid[at]=physical?getByName('barrier'):air
      if(physical)solid++
    }
    assert.equal(want.size,0)
    assert.equal(solid,76)
  }
  if(parseInt(edition,10)>=46 && rx===2 && rz===1){
    const list=JSON.parse(fs.readFileSync(path.resolve('tmp/audit'+edition,'wen/换格记录.json'),'utf8'))
    const seats=JSON.parse(fs.readFileSync(path.resolve('data/wen46/shelves.json'),'utf8'))
    const expected=new Map(),tones=['cyan','red','white','gray'],totals=[0,0,0,0]
    const put=(x,y,z,from,to='air')=>{
      const k=[x,y,z].join(',');assert(!expected.has(k));expected.set(k,[from,to])
    }
    for(const {take:[ux,y,z],color} of seats){
      const d=tones.indexOf(color.split('_')[0]);assert(d>=0);totals[d]++
      const origin=[1460,1468,1486,1494][d]
      assert(ux===origin-1||ux===origin+2)
      const x=ux===origin-1?origin:origin+1
      for(let r=0;r<2;r++){
        put(x,y+2,z-1+r,r?'bookshelf':'spruce_slab','barrier')
        put(x,y+3,z-1+r,r?'smooth_sandstone':color,'barrier')
        put(x,y+4,z-1+r,'spruce_slab')
      }
    }
    assert.deepEqual(totals,[20,33,22,28])
    for(let i=0;i<4;i++)for(let j=0;j<3;j++)put([1461,1469,1487,1495][i],[72,80,87][j],j?753:750,tones[i]+'_carpet')
    put(1478,72,740,'white_carpet');put(1479,72,740,'red_carpet')
    for(let i=1476;i<=1480;i++)for(let j=740;j<=741;j++)put(i,71,j,'dark_oak_planks','barrier')
    put(1476,72,741,'lantern','light[level=13]');put(1480,72,741,'flower_pot')
    for(let x of [1468,1484]){
      for(let i=-1;i<=1;i++){
        put(x+i,72,i?764:766,'warped_fence','barrier')
        for(let j=-1;j<=1;j++)put(x+i,73,765+j,i||j?'waxed_oxidized_cut_copper':'cauldron','barrier')
        put(x,73,771+i,'waxed_weathered_cut_copper','barrier')
        put(x+i,75,772,'warped_fence')
        if(i){put(x+i,74,765,'warped_fence');put(x,72,771+i,'warped_fence','barrier');put(x+i,76,772,'lightning_rod')}
      }
      put(x,74,772,'waxed_weathered_copper');put(x,74,773,'waxed_weathered_cut_copper_slab')
    }
    assert.equal(expected.size,696);assert.equal(list.length,696)
    for(const [x,y,z,name,to] of list){
      const key=[x,y,z].join(','),[id,prop]=name.replace(']','').split('[')
      assert.deepEqual([id,to],expected.get(key));assert(expected.delete(key))
      const at=((z%512)*144+(y-48))*512+x%512
      assert.equal(grid[at],state({Name:'minecraft:'+id,Properties:Object.fromEntries(prop?prop.split(',').map(t=>t.split('=')):[])}))
      grid[at]=to==='air'?air:to==='barrier'?getByName('barrier'):getByName('light',{level:'13',waterlogged:'false'})
    }
    assert.equal(expected.size,0)
  }
  if(parseInt(edition,10)>=45 && rx===2 && rz===1){
    const list=JSON.parse(fs.readFileSync(path.resolve('tmp/audit'+edition,'fan/扇架换格.json'),'utf8'))
    const expected=new Map()
    for(let x=1506;x<1509;x++)expected.set([x,70,964].join(','),'chain')
    for(let z=963;z<966;z++){
      let blocks=z===964?['waxed_cut_copper_stairs','waxed_cut_copper_stairs','chain','waxed_cut_copper_stairs']:
        ['dark_oak_fence','bamboo_mosaic_stairs','bamboo_mosaic_slab','mangrove_trapdoor']
      for(let i=0;i<4;i++)expected.set([1509,70+i,z].join(','),blocks[i])
    }
    for(const [x,y,z,name,to] of list){
      const [id,attrs]=name.replace(']','').split('['),key=[x,y,z].join(',')
      assert.equal(id,expected.get(key))
      assert(expected.delete(key))
      assert.equal(to,x===1509&&y<=71&&z===964?'barrier':'air')
      const at=((z%512)*144+(y-48))*512+x%512
      assert.equal(grid[at],state({Name:'minecraft:'+id,Properties:Object.fromEntries(attrs?attrs.split(',').map(s=>s.split('=')):[])}))
      grid[at]=to==='air'?air:state({Name:'minecraft:barrier',Properties:{}})
    }
    assert.equal(expected.size,0)
  }
  if(parseInt(edition,10)>=43 && rx===7 && rz===1){
    const v=JSON.parse(fs.readFileSync(path.resolve('data','zodiac43.json'),'utf8'))
    const list=JSON.parse(fs.readFileSync(path.resolve('tmp/audit'+edition,'zodiac/像与水弧.json'),'utf8'))
    const expected=new Map()
    for(const animal of v.slots){
      const [X,Y,Z]=animal.seat
      for(const g of ['standingBody','replaceOnly']){
        for(const [x,y,z,name]of animal[g]){
          assert(Math.abs(X-x)<=2&&Math.abs(Z-z)<=1&&y>71&&y<78)
          expected.set([x,y,z].join(','),[name,animal.name,g])
        }
      }
      assert.equal(Y,71)
    }
    assert.equal(expected.size,299)
    for(let p of v.jet.lockedCells)expected.set(p.join(','),['light_blue_stained_glass','马','water'])
    assert.equal(expected.size,326)
    for(let [x,y,z,name,k,g]of list){
      let key=[x,y,z].join(',')
      assert.deepEqual(expected.get(key),[name,k,g])
      assert(expected.delete(key))
      let [id,attrs]=name.replace(']','').split('[')
      let at=((z%512)*144+(y-48))*512+x%512
      assert.equal(grid[at],state({Name:'minecraft:'+id,Properties:Object.fromEntries(attrs?attrs.split(',').map(s=>s.split('=')):[])}))
      grid[at]=air
    }
    assert.equal(expected.size,0)
  }
  if(parseInt(edition,10)>=38 && rx===5 && (rz===0||rz===1)){
    const list=JSON.parse(fs.readFileSync(path.resolve('tmp/audit'+edition,'moons/替换清单.json'),'utf8'))
    const toState=name=>{
      const [id,attrs]=name.replace(']','').split('[')
      return state({Name:'minecraft:'+id,Properties:Object.fromEntries(attrs?attrs.split(',').map(s=>s.split('=')):[])})
    }
    const expected=new Map()
    for(const [x,z]of [[2904,505],[2916,498],[2916,514]]){
      for(let i=-1;i<2;i++)for(let j=-1;j<2;j++){
        expected.set([x+i,66,z+j].join(','),'barrier')
        if(i&&j)expected.set([x+i,65,z+j].join(','),'polished_diorite_slab[type=bottom,waterlogged=true]')
      }
      for(let h=67;h<=70;h++)expected.set([x,h,z].join(','),'barrier')
    }
    assert.equal(list.length,51)
    for(let [x,y,z,name,change] of list){
      let key=[x,y,z].join(',')
      assert.equal(expected.get(key),change)
      assert.ok(expected.delete(key))
      if((z>>9)!==rz)continue
      const pos=((z%512)*144+(y-48))*512+x%512
      assert.equal(grid[pos],toState(name))
      grid[pos]=toState(change)
    }
    assert.equal(expected.size,0)
  }
  if(parseInt(edition,10)>=39&&rx===6&&rz===0){
    const changes=JSON.parse(fs.readFileSync(path.resolve('tmp/audit'+edition,'maze/南面替换.json'),'utf8'))
    const id=name=>{
      const [base,attrs]=name.replace(']','').split('[')
      return state({Name:'minecraft:'+base,Properties:Object.fromEntries(attrs?attrs.split(',').map(x=>x.split('=')):[])})
    }
    const sites=new Map(),add=(x,y,z,mat='air')=>sites.set([3500+x,y,z].join('/'),mat)
    for(let i=-3;i<=3;i++){
      if(Math.abs(i)===1)for(const y of [70,71])add(i,y,485,'smooth_quartz')
      if(Math.abs(i)<3){
        add(i,73,485,'barrier')
        if(i%2===0)add(i,74,485)
        add(i,80,486)
        if(i)add(i,80,485,'barrier')
      }
      if(Math.abs(i)===2)add(i,79,485,'barrier')
      if(Math.abs(i)>=2)add(i,79,486)
      add(i,81,486)
      add(i,82,486)
      add(i,82,487)
    }
    add(0,95,478,'barrier')
    assert.equal(sites.size,49)
    for(const [x,y,z,before,after]of changes){
      const k=[x,y,z].join('/'),off=(z*144+y-48)*512+x%512
      assert.equal(sites.get(k),after)
      assert.ok(sites.delete(k))
      assert.equal(grid[off],id(before))
      grid[off]=id(after)
    }
    assert.equal(sites.size,0)
  }
  if(parseInt(edition,10)>=40&&rx===0&&rz===1){
    const changes=JSON.parse(fs.readFileSync(path.resolve('tmp/audit'+edition,'columns/替换清单.json'),'utf8'))
    const occupied=new Set()
    for(const X of [303,378])for(const Z of [887,958]){
      const a=X===303?1:-1,b=Z===887?1:-1
      const cell=(x,y,z)=>occupied.add([X+(a===1?x-1:-x),y,Z+(b===1?z-1:-z)].join())
      for(let h=69;h<=84;h++){
        for(const u of [0,1])for(const v of [0,1]){
          if(h<=82||h===83&&!(u&&v)||h===84&&!v)cell(u,h,v)
        }
        if([69,70,71,82].includes(h))for(const i of [-1,2])for(const j of [0,1]){cell(i,h,j);cell(j,h,i)}
        for(const u of h===79?[-1,2,3]:h===80?[-2,-1,3]:h===81?[2,3]:[])cell(u,h,0)
      }
    }
    assert.equal(occupied.size,404)
    for(const [x,y,z,name,after] of changes){
      assert.ok(occupied.delete([x,y,z].join()))
      const [base,attrs]=name.replace(']','').split('[')
      const off=((z%512)*144+y-48)*512+x
      assert.equal(grid[off],state({Name:'minecraft:'+base,Properties:Object.fromEntries(attrs?attrs.split(',').map(x=>x.split('=')):[])}))
      assert.equal(after,'barrier')
      grid[off]=state({Name:'minecraft:barrier',Properties:{}})
    }
    assert.equal(occupied.size,0)
  }
  const count={regions:1,chunks:0,sections:0,voxels:0,external:0,entities:0,inscriptions:0,heights:0}
  for(let i=0;i<1024;i++){
    if((i%96)===0)check()
    const ref=raw.readUInt32BE(i*4)
    if(!ref)continue
    const cx=rx*32+(i&31),cz=rz*32+(i>>5)
    const offset=(ref>>>8)*4096, sectors=ref&255
    assert.ok(offset>=8192&&sectors>0&&offset+sectors*4096<=raw.length)
    for(let j=ref>>>8;j<(ref>>>8)+sectors;j++){assert.equal(occupied[j],0);occupied[j]=1}
    const length=raw.readUInt32BE(offset)
    assert.ok(length>1&&4+length<=sectors*4096)
    assert.equal(raw[offset+4],2)
    const bytes=zlib.inflateSync(raw.subarray(offset+5,offset+length+4))
    const tag=nbt.parseUncompressed(bytes)
    const c=nbt.simplify(tag)
    const detailed=coords.has(cx+','+cz)||count.chunks===0
    let chunk
    if(detailed){chunk=provider.nbtChunkToPrismarineChunk(tag);count.external++}
    assert.equal(c.DataVersion,3465)
    assert.equal(c.xPos,cx);assert.equal(c.zPos,cz)
    assert.equal(c.Status,'minecraft:full')
    assert.equal(c.yPos,-4)
    assert.equal(c.sections.length,24)
    assert.equal(c.isLightOn,0)
    const layers=new Set()
    const surface=new Uint16Array(256)
    const base=((i>>5)*16*144*512)+(i&31)*16
    for(const sec of c.sections){
      const y0=sec.Y*16
      assert.ok(y0>=-64&&y0<320&&!layers.has(y0));layers.add(y0)
      const s=sec.block_states
      const pal=s.palette.map(state)
      const b=Math.max(4,Math.ceil(Math.log2(pal.length))),p=(64/b)|0
      const single=pal.length===1
      if(!single)assert.equal(s.data.length,Math.ceil(4096/p))
      if(y0<48&&y0>-64){assert.equal(pal.length,1);assert.equal(pal[0],rock)}
      else if(y0>=192){assert.equal(pal.length,1);assert.equal(pal[0],air)}
      else for(let u=0;u<16;u++)for(let v=0;v<16;v++){
        const first=(u<<8)+(v<<4),y=y0+u
        let add=base+v*144*512+(y-48)*512
        for(let x=0;x<16;x++){
          const j=first+x
          const val=single?pal[0]:pal[bits(s.data,j,b,p)]
          const should=y<48?(y===-64?bed:rock):grid[add+x]
          if(val!==should)throw Error('方块不符 '+[cx*16+x,y,cz*16+v,val,should,JSON.stringify(s.palette[bits(s.data||[[0,0]],j,b,p)])])
          if(val!==air&&val!==caveAir&&val!==voidAir&&y+65>surface[j&255])surface[j&255]=y+65
          if(detailed&&(j%127===0||j===4095)){
            const fromProvider=chunk.getBlockStateId(new Vec3(x,y,v))
            if(fromProvider!==val)throw Error('独立库解码不符 '+[cx*16+x,y,cz*16+v,val,fromProvider])
          }
        }
      }
      count.sections++
      count.voxels+=4096
    }
    assert.equal(layers.size,24)
    for(const key of ['WORLD_SURFACE','OCEAN_FLOOR','MOTION_BLOCKING','MOTION_BLOCKING_NO_LEAVES']){
      const data=c.Heightmaps[key]
      assert.equal(data.length,37)
      for(let j=0;j<256;j++){
        const top=bits(data,j,9,7)
        if(top>surface[j]||top<118||key==='WORLD_SURFACE'&&top!==surface[j])
          throw Error('高程不符 '+[cx,cz,key,j,top,surface[j]])
        count.heights++
      }
    }
    const places=new Set()
    for(const item of c.block_entities){
      assert.ok((item.x>>4)===cx&&(item.z>>4)===cz)
      const place=[item.x,item.y,item.z].join(',')
      assert.ok(!places.has(place),'重叠方块实体 '+place);places.add(place)
      count.entities++
      if(inscriptions.has(place)){
        const lines=item.front_text.messages.map(t=>JSON.parse(t).text)
        assert.deepEqual(lines,inscriptions.get(place).concat('','','','').slice(0,4))
        assert.ok(item.is_waxed&&item.front_text.has_glowing_text)
        count.inscriptions++
      }
    }
    count.chunks++
  }
  assert.equal(occupied.indexOf(0),-1)
  return count
}
if(isMainThread){
  const level=nbt.simplify(nbt.parseUncompressed(zlib.gunzipSync(fs.readFileSync(path.join(files,'level.dat'))))).Data
  assert.equal(level.DataVersion,3465);assert.equal(level.Version.Name,"1.20.1")
  const spawn=[level.SpawnX,level.SpawnY,level.SpawnZ]
  assert.deepEqual(spawn,[points[0].x,points[0].y,points[0].z])
  assert.ok(level.DataPacks.Enabled.includes('file/three_gardens'))
  assert.equal(registry.version.dataVersion,3465)
  console.log('版本',registry.version.minecraftVersion,'出生',spawn,'方块注册表',Object.keys(registry.blocksByName).length)
  const jobs=fs.readdirSync(where).filter(n=>n.endsWith('.mca')).sort()
  const total={}
  if(process.argv[3]==='sample')console.log(scan('r.2.5.mca'))
  else {
    let pending=0
    for(let j=0;j<9;j++){
      const w=new Worker(__filename,{argv:[edition],workerData:jobs.filter((f,i)=>i%9===j)})
      pending++
      w.on("message",counts=>{
        for(const [k,v] of Object.entries(counts))total[k]=(total[k]||0)+v
        if(total.regions%8===0)console.log(total.regions,total.chunks,total.voxels)
      })
      w.on("error",e=>{console.error(e);process.exit(1)})
      w.on("exit",code=>{
        assert.equal(code,0)
        if(!--pending){
          console.log(total)
          for(const [a,b]of [['regions','regions'],['chunks','chunks'],['entities','block_entities'],['inscriptions','labels']])assert.equal(total[a],stats[b])
          fs.writeFileSync(path.join(root,"independent.json"),JSON.stringify({...total,spawn,version:'1.20.1'},null,2))
        }
      })
    }
  }
}else for(const name of workerData)parentPort.postMessage(scan(name))
