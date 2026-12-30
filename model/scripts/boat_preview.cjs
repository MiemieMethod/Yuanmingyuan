// Make a static view and check rotation, all nine parts and compact layout with the same software renderer.
const fs=require('node:fs'),path=require('node:path'),zlib=require('node:zlib'),assert=require('node:assert/strict')
const dir='tmp/audit'+process.argv[2]+'/ship/',data=JSON.parse(fs.readFileSync(dir+'viewer.json','utf8'))
const camera=require('../web/boatmesh.js')(data)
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

const views=[
  ['舟样',-21,18,-1,1670,615],['侧面',0,0,-1,1680,550],['甲板',0,90,-4,1680,460],
  ['舷窗',4,9,2,1152,445],['回望',140,20,-1,1360,555],['船底',-38,-22,-1,1250,520]
];
for(const [name,yaw,tilt,mode,W,H] of views){
  if(fs.existsSync('PAUSE'))process.exit(9);
  const pic=camera({W,H,yaw,tilt,mode});
  save(dir+name+'.png',pic);
  console.log(name,Array.from(new Set(pic.hit)).sort());
}
let shots=0;
for(let mode=-5;mode<9;mode++) {
  if(fs.existsSync('PAUSE'))process.exit(9);
  const visible=new Set();
  for(let [yaw,tilt]of [[0,0],[-25,19],[169,55],[80,-17],[143,28]]){
    const {hit,rgba,zbuf}=camera({W:500,H:250,yaw,tilt,mode});
    for(let i=0;i<hit.length;i++)if(hit[i]>=0){
      visible.add(hit[i]);assert(Number.isFinite(zbuf[i])&&rgba[i*4+3]>0);
    }
    shots++;
  }
  if(mode>=0)assert.deepEqual(Array.from(visible),[mode]);
  else if(mode>=-3)assert.deepEqual(Array.from(visible).sort(),data.groups.map((s,i)=>i).filter(i=>mode===-1||(mode===-2?i>=6:i<6)));
  else assert(visible.size>4);
}
console.log('PASS ship turntable',shots, data.info.baseCells,data.info.displays)
