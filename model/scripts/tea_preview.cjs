// Make a static view and check rotation, all nine parts and compact layout with the same software renderer.
const fs=require('node:fs'),path=require('node:path'),zlib=require('node:zlib'),assert=require('node:assert/strict')
const dir='tmp/audit'+process.argv[2]+'/tea/',data=JSON.parse(fs.readFileSync(dir+'scene.json','utf8'))
const camera=require('../web/teamesh.js')(data)
const b4=i=>{const q=Buffer.alloc(4);q.writeUInt32BE(i>>>0);return q}
const crc32=bytes=>{let a=-1;for(const v of bytes){a^=v;for(let j=0;j<8;j++)a=(a>>>1)^((a&1)?0xedb88320:0)}return ~a}
function chunk(tag,data){let b=Buffer.concat([Buffer.from(tag),data]);return Buffer.concat([b4(data.length),b,b4(crc32(b))])}
function save(target,{W,H,rgba}){
  const a=Buffer.alloc((W*3+1)*H)
  for(let i=0;i<W*H;i++){
    let j=Math.floor(i/W),k=i*3+j+1
    for(let p=0;p<3;p++)a[k+p]=rgba[i*4+3]?rgba[i*4+p]:[245,240,225][p]-Math.round(j/H*12)
  }
  const hdr=Buffer.concat([b4(W),b4(H),Buffer.from([8,2,0,0,0])])
  const out=Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',hdr),chunk('IDAT',zlib.deflateSync(a)),chunk('IEND',Buffer.alloc(0))])
  fs.writeFileSync(target,out)
}
let teastill=camera({W:1240,H:960,tilt:24,yaw:-19})
save(dir+'茶案.png',teastill)
let raw={};for(let id=-2;id<9;id++){
  if(fs.existsSync('PAUSE'))process.exit(9)
  const modes=id===-1?data.groups.map((q,i)=>i):id===-2?[0,3,6]:[id]
  const seen=new Set()
  for(const yaw of [-24,43,145,223]){
    const {W,H,rgba,hit}=camera({mode:id,W:530,H:400,yaw,tilt:yaw===43?61:32})
    for(const i of new Set(hit))if(i>=0)seen.add(i)
    assert(hit.reduce((v,h)=>v+(h>=0),0)>1400)
    assert.equal(rgba.length,W*H*4)
  }
  assert.deepEqual([...seen].sort(),modes)
  raw[id]=[...seen].sort()
}
console.log('PASS turntable 11 views 44 orientations',JSON.stringify(raw))
