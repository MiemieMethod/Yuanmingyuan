// 泽兰堂山庭 · Java 1.20.1 分区试排。独立编译，不读取或覆盖整园存档。
// 在工程目录执行 node scripts/shanting31.mjs。校验后只新建试验 ZIP 及报告。
// 题跋、字形和东壁花卉按文字材料推拟。北院、北梯、门廊和双梯来自同批放线。
// 参考文件页见 output/校勘工作台/泽兰堂图纸量距.html。
import {readFileSync,writeFileSync,mkdirSync,existsSync} from 'node:fs';
import {createHash} from 'node:crypto';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const top=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const target=path.join(top,'output','校勘工作台');
if (existsSync(path.join(top,'PAUSE'))) throw Error('任务已暂停');
if (!Uint8Array.fromBase64) Uint8Array.fromBase64=s=>Uint8Array.from(Buffer.from(s,'base64'));
if (!Uint8Array.prototype.toBase64) Object.defineProperty(Uint8Array.prototype,'toBase64',{value(){return Buffer.from(this).toString('base64')}});
const bytes31 = ()=>{
function cat(...s){let len=0;for(let part of s)len+=part.length;let v=new Uint8Array(len),i=0;for(let part of s){v.set(part,i);i+=part.length}return v}
function utf(s){let a=[];for(let c of s){let n=c.codePointAt(0);if(n<128)a.push(n);else if(n<2048)a.push(192|(n>>6),128|(n&63));else if(n<=65535)a.push(224|(n>>12),128|(n>>6&63),128|(n&63));else a.push(240|(n>>18),128|(n>>12&63),128|(n>>6&63),128|(n&63))}return Uint8Array.from(a)}
function u8(...values){return Uint8Array.from(values)}
let b2=x=>u8(x>>>8,x),b4=x=>u8(x>>>24,x>>>16,x>>>8,x),l2=x=>u8(x,x>>>8),l4=x=>u8(x,x>>>8,x>>>16,x>>>24);
const table=Uint32Array.from({length:256},(_,k)=>{for(let i=0;i<8;i++)k=k&1?0xedb88320^(k>>>1):k>>>1;return k>>>0});
function crc(data){let r=0xffffffff;for(let k=0;k<data.length;k++)r=(r>>>8)^table[(r^data[k])&255];return (r^-1)>>>0}
function adler(data){let a=1,b=0;for(let i=0;i<data.length;i++){a=(a+data[i])%65521;b=(b+a)%65521}return (b*65536+a)>>>0}
const rev=(v,n)=>{let a=0;for(let k=0;k<n;k++){a=2*a+(v&1);v>>>=1}return a};
const fixed=Array.from({length:288},(_,i)=>{let [v,n]=i<=143?[48+i,8]:i<=255?[400+(i-144),9]:i<=279?[i-256,7]:[192+(i-280),8];return [rev(v,n),n]}),
 L=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258],D=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577];
const LB=L.map((v,i)=>i<=7||i==28?0:Math.floor(i/4)-1),DB=D.map((v,i)=>i<4?0:(i>>1)-1);
function deflate(a,level=16){
 let n=a.length,o=new Uint8Array(n+Math.ceil(n*.25)+100),off=0,bits=0,pending=0;
 let put=(v,k)=>{pending|=v<<bits;bits+=k;while(bits>=8){o[off++]=pending&255;pending>>>=8;bits-=8}},code=i=>{let [v,k]=fixed[i];put(v,k)};
 let first=new Int32Array(32768),prior=new Int32Array(Math.min(n,32768));
 first.fill(-1);prior.fill(-1);
 function add(i){let h=((a[i]*677+a[i+1])*419+a[i+2])&32767,k=first[h];prior[i&32767]=k;first[h]=i;return k}
 put(3,3);
 let i=0;
 while(i<n){
 let m=2,t=-1,bound=Math.min(258,n-i);
 if(bound>=3){
 let k=add(i),lim=Math.max(0,i-32767);
 for(let j=0;j<level&&k>=lim;j++,k=prior[k&32767]){
 if(a[k+m]!=a[i+m]||a[k]!=a[i]||a[k+1]!=a[i+1])continue;
 let q=2;while(q<bound&&a[k+q]==a[i+q])q++;
 if(q>m){m=q;t=i-k;if(m>=bound)break}
 }}
 if(m>=3&&t>0){
 let j=0;while(j<28&&L[j+1]<=m)j++;code(257+j);put(m-L[j],LB[j]);
 let d=0;while(d<29&&D[d+1]<=t)d++;put(rev(d,5),5);put(t-D[d],DB[d]);
 for(let q=i+1;q<i+m&&q+2<n;q++)add(q);
 i+=m
 }else{code(a[i]);i++}
 }
 code(256);if(bits)o[off++]=pending;return o.slice(0,off)
}
function inflate(a){
 let dl=new Map();for(let k=0;k<fixed.length;k++)dl.set(fixed[k][0]+(1<<fixed[k][1]),k);
 let i=0,o=[],take=n=>{let v=0;for(let j=0;j<n;j++,i++)v|=((a[i>>3]>>(i&7))&1)<<j;return v};
 if(take(3)!==3)throw Error('block');
 for(;;){
 let v=0,j=0,c;
 for(;j<9;j++){v+=take(1)<<j;c=dl.get(v+(2<<j));if(c!=null)break}
 if(c==null)throw Error('bad fixed code');
 if(c<256){o.push(c);continue}
 if(c===256)break;
 let m=L[c-257]+take(LB[c-257]),k=rev(take(5),5),d=D[k]+take(DB[k]);if(d>o.length)throw Error('distance');
 while(m-->0)o.push(o[o.length-d]);
 }return Uint8Array.from(o)
}
function zlib(a,level){return cat(u8(120,1),deflate(a,level),b4(adler(a)))}
function gzip(a){return cat(u8(31,139,8,0,0,0,0,0,0,255),deflate(a),l4(crc(a)),l4(a.length))}
function png(w,h,data,rgba=false){
 let nch=rgba?4:3,n=w*nch,t=new Uint8Array((n+1)*h);
 for(let y=0;y<h;y++){t[y*(n+1)]=1;for(let i=0;i<n;i++)t[y*(n+1)+1+i]=data[n*y+i]-(i<nch?0:data[n*y+i-nch])}
 function chunk(k,a){let s=cat(utf(k),a);return cat(b4(a.length),s,b4(crc(s)))}
 return cat(u8(137,80,78,71,13,10,26,10),chunk('IHDR',cat(b4(w),b4(h),u8(8,rgba?6:2,0,0,0))),chunk('IDAT',zlib(t,9)),chunk('IEND',u8()))
}
function zip(files){
 let rows=[],table=[],off=0,day=26+(12<<5)+(46<<9);
 for(let [k,a]of files){
 let name=utf(k),d=deflate(a),item=cat(l2(20),l2(2048),l2(8),l2(0),l2(day),l4(crc(a)),l4(d.length),l4(a.length),l2(name.length),l2(0)),entry=cat(l4(0x04034b50),item,name,d);
 rows.push(entry);table.push(cat(l4(0x02014b50),l2(20),item,l2(0),l2(0),l2(0),l4(0),l4(off),name));off+=entry.length
 }
 let tab=cat(...table);return cat(...rows,tab,l4(0x06054b50),l4(0),l2(files.length),l2(files.length),l4(tab.length),l4(off),l2(0))
}
return {cat,utf,u8,b2,b4,l2,l4,crc,deflate,inflate,zlib,gzip,adler,png,zip}
};

const codec31 = (io=bytes31())=>{
 const {cat,u8,utf,b2,b4,l2,l4,zlib,gzip,crc}=io;
 const T=(t,a)=>({t,a}),byte=v=>T(1,u8(v)),short=v=>T(2,b2(v)),int=v=>T(3,b4(v)),long=v=>{let a=new Uint8Array(8);new DataView(a.buffer).setBigInt64(0,BigInt(v));return T(4,a)},float=v=>{let a=new Uint8Array(4);new DataView(a.buffer).setFloat32(0,v);return T(5,a)},double=v=>{let a=new Uint8Array(8);new DataView(a.buffer).setFloat64(0,v);return T(6,a)},bytes=v=>T(7,cat(b4(v.length),v)),text=v=>{let s=utf(v);if(s.length>65535)throw Error("string too long");return T(8,cat(b2(s.length),s))},list=(type,v)=>{if(v.some(q=>q.t!==type))throw Error('NBT list mismatch');return T(9,cat(u8(type),b4(v.length),...v.map(q=>q.a)))};
 function field(k,v){if(typeof v=='string')v=text(v);else if(typeof v=='boolean')v=byte(+v);else if(typeof v=='number')v=int(v);else if(v.t===undefined)v=compound(v);return cat(u8(v.t),text(k).a,v.a)}
 function compound(d){return T(10,cat(...Object.entries(d).map(([k,v])=>field(k,v)),u8(0)))}
 function root(d){return field('',compound(d))}
 function ints(v){return T(11,cat(b4(v.length),...v.map(b4)))}
 function longs(v){return T(12,cat(b4(v.length),...v.map(q=>long(q).a)))}
 function packed(a,bits){
 let per=Math.floor(64/bits),n=Math.ceil(a.length/per),d=new Uint8Array(n*8+4),v=new DataView(d.buffer);
 v.setUint32(0,n);
 for(let j=0;j<n;j++){
 let lo=0,hi=0;
 for(let k=0;k<per&&j*per+k<a.length;k++){
 let w=a[j*per+k],at=k*bits;
 if(w<0||w>=1<<bits)throw Error('nbt bit width: '+w+'/'+bits);
 if(at>=32)hi|=w<<(at-32);else{lo|=w<<at;if(at+bits>32)hi|=w>>>(32-at)}
 }
 v.setUint32(4+8*j,hi);v.setUint32(8+8*j,lo)
 }
 return T(12,d)
 }
 function region(rows){
 let header=new Uint8Array(8192),data=[header],used=new Set(),off=2;
 for(let [cx,cz,raw] of rows){
 let i=((cx&31)+32*(cz&31))*4;if(used.has(i))throw Error("chunk twice");used.add(i);
 let payload=zlib(raw),size=payload.length+1,pads=Math.ceil((size+4)/4096);if(pads>255)throw Error('excessive sectors');
 let out=new Uint8Array(4096*pads);out.set(b4(size));out[4]=2;out.set(payload,5);data.push(out);
 header.set(b4(off*256+pads),i);header.set(b4(1798272000),i+4096);off+=pads
 }
 return cat(...data)
 }
 return {T,byte,short,int,long,float,double,bytes,text,list,field,compound,root,ints,longs,packed,region}
};

const parseNBT31 = (raw)=>{
 let at=0,d=new DataView(raw.buffer,raw.byteOffset,raw.byteLength),b=()=>raw[at++],s=()=>{at+=2;return d.getUint16(at-2)},i=()=>{at+=4;return d.getInt32(at-4)},l=()=>{at+=8;return d.getBigUint64(at-8)};
 function text(){
 let L=s(),end=at+L,t='';while(at<end){let a=b();if(a<128)t+=String.fromCharCode(a);else if(a<224)t+=String.fromCharCode(((a&31)<<6)|(b()&63));else if(a<240)t+=String.fromCharCode(((a&15)<<12)|((b()&63)<<6)|(b()&63));else t+=String.fromCodePoint(((a&7)<<18)|((b()&63)<<12)|((b()&63)<<6)|(b()&63))}if(at!=end)throw Error("UTF length");return t
 }
 function read(t){
 switch(t){case 1:return (b()<<24)>>24;case 2:return s()<<16>>16;case 3:return i();case 4:return l();case 5:at+=4;return d.getFloat32(at-4);case 6:at+=8;return d.getFloat64(at-8);
 case 7:{let n=i();at+=n;return raw.subarray(at-n,at)}
 case 8:return text();
 case 9:{let k=b(),n=i();if(n<0||n>2e6)throw Error("list length");return Array.from({length:n},()=>read(k))}
 case 10:{let o={},j;while(j=b()){let name=text();if(o[name]!==undefined)throw Error("duplicate name");o[name]=read(j)}return o}
 case 11:return Array.from({length:i()},i);
 case 12:return Array.from({length:i()},l);
 default:throw Error("unknown NBT "+[t,at])}
 }
 if(b()!=10||text()!=='')throw Error('compound');let obj=read(10);if(at!=raw.length)throw Error('trailing '+[at,raw.length]);return obj
};

const readZip31 = (a)=>{
 const {inflate,crc}=bytes31(),d=new DataView(a.buffer,a.byteOffset,a.byteLength),L=(i,n=4)=>n==4?d.getUint32(i,true):d.getUint16(i,true),V=(i)=>L(i,2),assert=(q,label)=>{if(!q)throw Error('ZIP '+label)};
 let p=a.length-22;assert(L(p)===0x06054b50,'end');let size=L(p+12),off=L(p+16),count=V(p+10),pos=off,ret=new Map();
 for(let i=0;i<count;i++){
 assert(L(pos)==0x02014b50,'cd');let nm=V(pos+28),ex=V(pos+30),cm=V(pos+32),k=L(pos+42),len=L(pos+20),raw=L(pos+24),cr=L(pos+16);
 let name=String.fromCharCode(...a.subarray(pos+46,pos+46+nm));
 assert(!name.includes('..')&&!name.startsWith('/')&&name.startsWith('YMY_Zelan_Trial31/')&&!ret.has(name),'path '+name);
 assert(L(k)==0x04034b50&&L(k+14)==cr&&L(k+18)==len&&L(k+22)==raw&&V(k+8)===8,'local '+name);
 assert(String.fromCharCode(...a.subarray(k+30,k+30+V(k+26)))===name,'cd names');let f=k+30+V(k+26)+V(k+28);
 let b=inflate(a.subarray(f,f+len));assert(b.length===raw&&crc(b)===cr,'payload '+name);ret.set(name.split('/').slice(1).join('/'),b);
 pos+=46+nm+ex+cm
 }
 assert(pos===off+size&&pos===p&&ret.size===count,'index');return ret
};

const sim31 = (p=z31trial,option={})=>{
const X=4212,C=859,{round,sin,cos,exp,abs,min,max,floor,sqrt}=Math;
const rn=x=>x%1!==.5&&x%1!==-.5?round(x):2*round(x/2),mod=(i,n)=>(n+i%n)%n;
let key=(x,y,z)=>x*2**18+z*2**8+y,xyz=k=>[floor(k/2**18),k%256,floor(k%2**18/256)],A=new Map(),put=(x,y,z,v)=>{if((x|0)!=x||(y|0)!=y||(z|0)!=z)throw Error([x,y,z,v]);A.set(key(x,y,z),v)},get=(x,y,z)=>A.get(key(x,y,z)),fill=(x0,y0,z0,x1,y1,z1,v)=>{for(let x=min(x0,x1);x<=max(x0,x1);x++)for(let y=min(y0,y1);y<=max(y0,y1);y++)for(let z=min(z0,z1);z<=max(z0,z1);z++)put(x,y,z,v)};
const ROCK=['stone','tuff','andesite','stone','tuff','andesite','cobblestone','stone'],st=(x,y,z)=>ROCK[mod(x*199+z*133+y*61+floor((x*z+y*y)/8),ROCK.length)],AIR='air',PL='polished_andesite',WH='smooth_stone',PD='polished_diorite',S='stone_bricks',G='grass_block',SIG=[-1,1],sgn=v=>v<0?'north':'south',slab='andesite_slab',rail='dark_oak_fence';
function tuples(s,...keys){for(let k of keys)s=s.split(k)[1]??'';return Array.from(s.matchAll(/\(([-\d,]+)\)/g),m=>m[1].split(',').map(Number))}
const rock=(x,z,rx,rz,h,t=0)=>{for(let i=-rx;i<=rx;i++)for(let j=-rz;j<=rz;j++){
 let f=1-(i/rx)**2-(j/rz)**2+.12*sin(i*1.71-t*.9)*sin(j*1.42+.6*t);
 if(f<=0)continue;
 let k=rn(sqrt(f)*f**.01*h+.55*cos(i*1.13+j*.34+t)+.73*sin(j*1.4+t)),a=x+i,c=z+j;
 if(k<1||![undefined,AIR,'fern','grass'].includes(get(a,68+k,c)))continue;
 for(let y=68;y<=68+k;y++){if(y>68&&[S,'dirt'].includes(get(a,y,c)))continue;put(a,y,c,st(a,floor(y/2),c))}
 if(k>1&&mod(i*11+j*3+t,5)==2)put(a,69+k,c,slab);
}};
function path(pts,r=1,v=PL,top=71){for(let k=1;k<pts.length;k++){
 let [x,z]=pts[k-1],[a,c]=pts[k],n=max(1,abs(x-a),abs(z-c));for(let i=0;i<=n;i++){let u=rn(x+(a-x)*i/n),w=rn(z+(c-z)*i/n);fill(u-r,68,w-r,u+r,68,w+r,v);fill(u-r,69,w-r,u+r,top,w+r,AIR)}
}}
let foot=footprint31(p);
let bank=new Set();for(let [z,l,r] of foot.lines){for(let u=l;u<=r;u++)bank.add(key(X+u,68,z));if(z>=838)fill(X+l,68,z,X+r,68,z,G)}
fill(X-34,68,803,X+34,68,828,G);
path([[X,800],[X,832]],2);
let s=p.split('def southland(b):')[1].split('def cuijiao')[0];
for(let i of SIG){
 path([[X,803],[X+5*i,803],[X+10*i,805],[X+14*i,809],[X+17*i,816],[X+17*i,828]],1,'andesite');
 let t=tuples(s.split('for j,(a,c,rx,rz,h) in enumerate(')[1].split(')):\n')[0]+')');
 if(t.length!=7)throw Error('fore '+t.length);
 t.forEach(([a,c,rx,rz,h],j)=>rock(X+i*a,c+(i>0?0:2),rx,rz,h,3*j+i))
}
function knoll(x,z,rx,rz,h,t){
 for(let i=-rx;i<=rx;i++)for(let j=-rz;j<=rz;j++){
 let v=1-(i/rx)**2-(j/rz)**2;if(v<=0)continue;
 let k=rn(v**.8*h+.76*sin(i*.75+t)+.49*cos(j*1.13+i*.46)),a=x+i,c=z+j;
 if(k<1||![undefined,AIR].includes(get(a,k+68,c)))continue;
 fill(a,68,c,a,67+k,c,'dirt');put(a,68+k,c,mod(a*3+c,7)?G:'moss_block');if((a*11+c*3)%23==1)put(a,69+k,c,'fern')
 }}
for(let k of [2,3]){
 let t=tuples(s.split('for j,(a,c,rx,rz,h) in enumerate(')[k].split(')):\n')[0]+')');
 if(t.length!=17)throw Error([k,t.length]);
 t.forEach(([a,c,rx,rz,h],j)=>(k==2?knoll:rock)(X+a,c,rx,rz,h,k==2?3*j:5*j))
}
for(let u=-5;u<9;u++){
 let z=922-floor(abs(u)/3),h=3+ +(mod(u,4)<2);
 for(let r=0;r<4;r++){let a=X+u;for(let y=68;y<69+h+r;y++){if(!r&&y==70&&-3<u&&u<4)continue;put(a,y,z-r,st(a,floor(y/2),z-r))}if(abs(u)<3)put(a,68,z,'mossy_cobblestone')}
}
let contours=Array.from(s.matchAll(/\(X([+-]\d+)?,(\d+)\)/g),m=>[X+(Number(m[1])||0),+m[2]]).filter(v=>v[1]>=893);
if(contours.length!=25)throw Error('cuts '+JSON.stringify(contours));
path(contours.slice(0,15),1,'andesite',78);path(contours.slice(15),1,'andesite',78);
fill(4178,68,828,4246,68,885,G);path([[X,825],[X,849],[X,876]],2);
tuples(p.split('def south(g):')[1].split('massif(b)')[0]).filter(v=>v.length==5).forEach(t=>rock(...t));

for(let u=-25;u<26;u++)for(let v=-28;v<27;v++){
 let x=X+u,z=C+v,r=max(0,1-((u-2*sin(.31*v))/23)**2-(v/25)**2);
 if(r<=0)continue;
 let k=r**.66*18.5+1.45*sin(v*.64+u*.25)+1.10*cos(u*.8+v*.23)+.32*sin(v*1.7-u*1.4),h=min(rn(k+1.4*exp(-((u+17)**2+(v-2)**2)/20)),19);if(h<=0)continue;
 for(let y=68;y<=68+h;y++)put(x,y,z,st(x+ +(y%8>4&&u>0),floor(y/2),z));
 if((x*3+z*7)%13==0&&h<16)put(x,69+h,z,slab)
}
let outcrops=tuples(p.split('def massif(b):')[1].split('rock(b,X+u,C+v')[0]).filter(t=>t.length===5);
if(outcrops.length!=20)throw Error(outcrops.length);
outcrops.forEach(([u,v,rx,rz,h],j)=>rock(X+u,C+v,rx,rz,h,j+4));
fill(X-14,68,C-9,X+14,86,C+9,'tuff');
fill(X-14,87,C-9,X+14,87,C+9,PL);
fill(X-4,84,C+10,X+4,86,C+11,'stone');fill(X-4,87,C+10,X+4,87,C+11,PL);fill(X-4,88,C+11,X+4,88,C+11,rail);
for(let i of SIG){
 fill(X+4*i,88,C+10,X+4*i,88,C+11,rail);
 for(let j of [-7,1,9])for(let k=0;k<5;k++)for(let v=-1;v<=1;v++){
 let x=X+i*(15+k),z=C+j+floor(k/2),y=77+floor(mod(k+j,4)/2);fill(x,75+abs(v),z+v,x,y,z+v,AIR)
 }
 for(let [u,v,r,h] of [[19,-5,2,82],[18,6,2,81],[10,17,2,81],[7,-17,3,77]])for(let k=-r;k<=r;k++)for(let m=-1;m<2;m++){
 let a=X+i*u+k,z=C+v+m,y=h- +(abs(k)+abs(m)>2);fill(a,y-1,z,a,y,z,st(a,y,z))
 }
}
let water=flow31(true);
for(let [u,z]of water.pts){let x=X+u;fill(x,63,z,x,65,z,'water');fill(x,66,z,x,73,z,AIR)}
for(let i of SIG){
 for(let v=-5;v<6;v++){
 let a=X+i*(23-v);
 fill(a,69,874,a,69,878,PD);
 if(abs(v)==3)fill(a,68,874,a,68,878,S);
 if(abs(v)==2)fill(a,68,874,a,68,878,'stone_brick_stairs[facing='+(i*v>0?'west':'east')+',half=top]');
 for(let u of [-2,2])if(abs(v)<4)put(a,70,876+u,abs(v)==3?'chiseled_stone_bricks':'polished_diorite_slab')
 }
 fill(X+i*28,70,875,X+i*17,73,877,AIR)
}
fill(X-2,69,885,X+2,69,891,PL);
for(let x of [-2,2])fill(X+x,70,885,X+x,70,891,'stone_brick_slab');
for(let z of [884,892])fill(X-2,69,z,X+2,69,z,'polished_andesite_stairs[facing='+(z==884?'south':'north')+']');
path([[X,895],[X,899]],2,'andesite');
function run(u,v,feet,n,dir){
 for(let k=0;k<n;k++){
 let x=X+u,z=v+k*dir,y=feet+k;
 fill(x-1,68,z,x+1,y-1,z,'tuff');fill(x-1,y,z,x+1,y,z,'andesite_stairs[facing='+sgn(dir)+']');fill(x-1,y+1,z,x+1,y+6,z,AIR)
 }}
for(let i of SIG){
 let side=(x,y,z,a,c,d,w)=>fill(X+i*x,y,z,X+i*a,c,d,w);
 side(17,68,875,20,69,878,'tuff');side(17,69,875,20,69,878,PL);side(17,70,875,20,78,878,AIR);
 run(18*i,874,70,6,-1);side(15,68,868,19,75,868,PL);side(15,76,868,19,81,868,AIR);
 run(16*i,867,76,6,-1);side(15,68,861,18,81,861,'tuff');side(15,82,861,18,87,861,AIR);
 run(17*i,860,82,6,-1);side(13,68,853,18,87,854,'tuff');side(13,87,853,18,87,854,WH);side(14,88,853,18,92,854,AIR);
 path([[X+17*i,825],[X+17*i,828]],1,'andesite');
 run(17*i,829,69,6,1);side(14,68,835,18,74,835,'tuff');side(14,75,835,18,80,835,AIR);
 run(15*i,836,75,7,1);side(10,68,843,16,81,843,'andesite');side(10,82,843,16,88,843,AIR);
 run(11*i,844,82,6,1);side(9,87,850,13,87,851,WH);side(10,88,850,12,92,851,AIR);
 side(20,68,864,20,68,873,'gravel');side(20,69,864,20,74,873,AIR);
 put(X+20*i,69,874,'stone_brick_stairs[facing=south]');fill(X+20*i,70,874,X+20*i,74,874,AIR)
}

const way=z=>X+((841<z&&z<872)?rn(1.9*sin((z-841)*.257)):0);
for(let z=829;z<884;z++){
 let x=way(z),r=(z>=874&&z<880)?3:2;
 for(let i=-r;i<=r;i++){
 let a=x+i;put(a,68,z,i?'andesite':PL);let h=rn(6.4+sin(z*.73)*.6)- +(abs(i)==r);
 if(z>877)h=7-[0,0,1,2][abs(i)];
 fill(a,69,z,a,h+68,z,AIR);if(z>=841&&z<=880&&abs(i)==r&&z%3)put(a,h+68,z,'andesite_stairs[facing='+(i>0?'east':'west')+',half=top]')
 }}
for(let i of SIG){
 for(let d=0;d<=20;d++){
 let x=X+i*d,z=864+rn(sin(d*.35)*1.5)+i;
 for(let j=-1;j<=1;j++){put(x,68,z+j,j?PL:'andesite');fill(x,69,z+j,x,72+ +(j==0),z+j,AIR)}
 }
 for(let z of [842,874]){
 let a=X+i*5;
 fill(a,70,z-1,a+i*3,74,z+1,AIR);fill(a,72,z,a-i*4,73,z,AIR);
 if(i<0&&z==842||i>0&&z==874)fill(a+i*2,73,z,a+i*3,91,z+1,AIR)
 }}
for(let x=-5;x<=5;x++)for(let z of [879,880,881]){
 let y=76-min(2,floor((abs(x)+1)/2));
 fill(X+x,y,z,X+x,78,z,st(X+x,77,z));if(abs(x)==2||abs(x)==3)put(X+x,y-1,z,'andesite_stairs[facing='+(x>0?'east':'west')+',half=top]')
}
for(let i of SIG){
 fill(X+4*i,68,880,X+5*i,77,881,'tuff');
 fill(X+4*i,70,882,X+6*i,75,882,'stone');fill(X+4*i,68,882,X+6*i,69,882,'andesite')
}
fill(X-3,78,882,X+4,78,882,slab);
fill(X-2,77,881,X+2,77,881,PD);
for(let [u,z] of [[-2,851],[2,867]]){let x=way(z)+u;put(x,74,z,'ochre_froglight');put(x,73,z,'andesite_slab[type=top]')}
for(let i of SIG){
 fill(X+26*i,68,866,X+38*i,68,886,S);
 fill(X+26*i,69,866,X+38*i,69,886,WH);
 fill(X+25*i,69,875,X+26*i,69,877,PD);
 for(let k of SIG){
 fill(X+27*i,70,876+3*k,X+27*i,70,876+9*k,rail);
 fill(X+25*i,69,876+6*k,X+25*i,69,876+8*k,'stone_brick_stairs[facing='+(i>0?'east':'west')+']')
 }
}
fill(X-3,70,883,X+3,83,885,AIR);fill(X-4,78,883,X+4,91,885,AIR);
fill(X-3,71,886,X+3,89,894,AIR);
for(let i of SIG){
 for(let dx=2;dx<=4;dx++)fill(X+i*dx,77-dx,882,X+i*dx,76,882,'andesite');
 for(let a=5;a<8;a++)fill(X+a*i,69,882,X+a*i,77-(a-5)*2,883,st(X+a*i,70,882))
}
fill(X-2,76,882,X+2,76,882,AIR);
for(let i of SIG){
 for(let v=-9;v<=9;v++)for(let a of [13,14])for(let y=77;y<=86;y++){
 let x=X+i*a,z=C+v;if(get(x,y,z)=='tuff')put(x,y,z,st(x,floor(y/3),floor(z/2)))}
 for(let v=-8;v<=9;v++){
 if(v>=-7&&v<=-4)continue;
 let x=X+i*15,z=C+v,y=84+rn(1.8*sin(v*.61+i));if(v>=2)y=min(y,78+mod(v,3));
 fill(x,y-1,z,x,y,z,st(x,y,z));
 if((v-i)%5==0)put(x,y+1,z,'moss_carpet')
 }
 for(let v of [11,12])for(let a=6;a<14;a++){let x=X+i*a,z=C+v,k=rn(85+sin(v+a*.64));fill(x,k-1,C+9,x,k,z,st(x,k,z))}
 for(let [u,v]of [[7,15],[12,11],[15,-1],[19,10],[10,-18],[16,-8],[7,19]]){
 let x=X+i*u,z=C+v;
 for(let y=87;y>71;y--)if(ROCK.includes(get(x,y,z))){
 if([AIR,undefined].includes(get(x,y+1,z))){put(x,y,z,'moss_block');put(x,y+1,z,u%2?'azalea':'flowering_azalea')}break
 }}
}
if(option.patch)option.patch({A,fill,put,get,key,xyz,water,bank});
return {A,fill,put,get,key,xyz,water,bank,foot,X,C,contours,rock,st,rn,path,knoll}
};

const z31trial = "\"\"\"泽兰堂、爱山楼、环碧亭与南山四座。以样071-1、076-3及长春园总平面放线。\"\"\"\nfrom math import sin,cos,hypot,ceil,exp,sqrt\nfrom timber import _Frame, _roof, pavilion, hall\nfrom voxel import P\nfrom zones.fahui import _panel\n\nX,Z,A,C=4212,742,781,859\nCOL=(-19,-11,-4,4,11,19)\nLOU=(-16,-10,-4,4,10,16)\nSIG=(-1,1)\nAIR='air'\nS='stone_bricks'\nPL='polished_andesite'\nTR='polished_andesite_slab'\nWH='smooth_stone'\nPD='polished_diorite'\nG='grass_block'\nRAIL='dark_oak_fence'\nDARK='dark_oak_planks'\nWOOD='spruce_planks'\nWALL='white_terracotta'\nRED='stripped_mangrove_log'\nNAN='stripped_spruce_log'\nLAC='mangrove_planks'\nGLASS='white_stained_glass_pane'\nBLUE='light_blue_stained_glass_pane'\nST='spruce_stairs'\nROCK=('stone','tuff','andesite','stone','tuff','andesite','cobblestone','stone')\ndef stone(x,y,z):\n    return ROCK[(x*199+z*133+y*61+((x*z+y*y)//8))%len(ROCK)]\n\ndef path(b,pts,r=1,mat=PL,y=68):\n    for (x,z),(a,c) in zip(pts,pts[1:]):\n        n=max(1,abs(x-a),abs(z-c))\n        for k in range(n+1):\n            i=round(x+(a-x)*k/n)\n            j=round(z+(c-z)*k/n)\n            b.fill(i-r,y,j-r,i+r,y,j+r,mat)\n            b.fill(i-r,y+1,j-r,i+r,y+3,j+r,AIR)\n\ndef base(t,l,r,u,v,f,material=WH):\n    t.f(l,68,u,r,f-2,v,S)\n    t.f(l,f-1,u,r,f-1,v,material)\n    if material!=WH:\n        for a in (l,r):t.f(a,f-1,u,a,f-1,v,WH)\n        for b in (u,v):t.f(l,f-1,b,r,f-1,b,WH)\n\ndef stair(t,u,v,top,h,dir,width,lower=69,edge=True):\n    \"\"\"从近台第一格下行。每级降半格，dir 为局部下行方向。\"\"\"\n    x,z=((0,1),(-1,0),(0,-1),(1,0))[dir]\n    for n in range(h*2):\n        a=u+n*x;c=v+n*z\n        y=top-1-(n+1)//2\n        if y>lower:t.f(a-z*width,lower,c+x*width,a+z*width,y-1,c-x*width,S)\n        t.f(a-z*width,y,c+x*width,a+z*width,y,c-x*width,TR if n%2==0 else PL)\n        if edge:\n            for i in SIG:\n                l=a+i*z*(width+1);k=c-i*x*(width+1)\n                t.f(l,min(y,lower),k,l,y,k,PD)\n                if n%2:t.s(l,y+1,k,'polished_diorite_slab')\n\ndef lit(t,u,y,v):\n    t.s(u,y,v,'chain')\n    t.s(u,y-1,v,'lantern[hanging=true]')\n\ndef post(t,u,v,f,e,nan=False,up=False):\n    t.s(u,f,v,DARK if up else PD)\n    t.f(u,f+1,v,u,e-1,v,NAN if nan else RED)\n\ndef grid(t,cols,r,f,e,nan=False):\n    for u in cols:t.f(u,e-1,-r,u,e-1,r,t.beam(NAN if nan else 'dark_oak_log',1))\n    for s in SIG:\n        t.f(cols[0],e-1,s*r,cols[-1],e-1,s*r,t.beam(NAN if nan else RED))\n        for u in cols:\n            t.s(u,e-1,s*(r+1),t.stairs('spruce' if nan else 'dark_oak',0 if s>0 else 2,True))\n        for l,h in zip(cols,cols[1:]):\n            m=(l+h)//2\n            if h-l>4:\n                t.f(l+1,e-2,s*r,h-1,e-2,s*r,WOOD if nan else DARK)\n                t.s(m,e-2,s*r,'stripped_oak_wood'if nan else 'chiseled_sandstone')\n    # 短椽和梁底油饰止于两山以内。\n    for v in (-r+2,0,r-2):\n        t.f(cols[0]+1,e,v,cols[-1]-1,e,v,t.beam(NAN if nan else 'dark_oak_log'))\n    for a,c in zip(cols,cols[1:]):\n        if c-a>=5 and a<0<c:lit(t,0,e-1,0)\n\ndef facade(t,cols,v,f,e,door,nan=False,up=False):\n    wood='spruce' if nan else 'mangrove'\n    timber=WOOD if nan else LAC\n    for n,(a,c)in enumerate(zip(cols,cols[1:])):\n        if n in door:\n            t.f(a+1,f,v,c-1,e-2,v,AIR)\n            t.f(a+1,e-2,v,c-1,e-2,v,timber)\n            for k in (a+1,c-1):\n                t.f(k,f,v,k,e-2,v,timber)\n                t.f(k,f+2,v,k,e-4,v,wood+'_fence')\n            t.f(a+2,e-3,v,c-2,e-3,v,wood+'_fence')\n        else:\n            t.f(a+1,f,v,c-1,f+1,v,DARK if up else 'polished_basalt')\n            t.f(a+1,f+2,v,c-1,e-2,v,GLASS)\n            t.f(a+1,f+2,v,c-1,f+2,v,timber)\n            t.f(a+1,e-2,v,c-1,e-2,v,timber)\n            for u in range(a+2,c,2):\n                t.f(u,f+3,v,u,e-3,v,wood+'_fence')\n            if e-f>=8:\n                t.f(a+1,e-4,v,c-1,e-4,v,wood+'_fence')\n    for u in cols:post(t,u,v,f,e,nan,up)\n\ndef chair(t,u,f,v,side=0):\n    t.s(u,f,v,t.stairs('dark_oak',side))\n    for a in SIG:\n        if side%2:t.s(u,f,v+a,'dark_oak_slab')\n        else:t.s(u+a,f,v,'dark_oak_slab')\n\ndef screen(t,u,f,v,w=3):\n    \"\"\"侧向碧纱橱，中间三格通行。\"\"\"\n    for i in SIG:\n        t.f(u,f,v+2*i,u,f+5,v+w*i,'lime_stained_glass_pane')\n        t.f(u,f,v+2*i,u,f+5,v+2*i,NAN)\n        t.f(u,f,v+w*i,u,f+5,v+w*i,NAN)\n        t.f(u,f+1,v+2*i,u,f+1,v+w*i,'spruce_fence')\n    t.f(u,f+5,v-w,u,f+5,v+w,t.beam(NAN,1))\n    t.f(u,f+4,v-1,u,f+4,v+1,'spruce_fence')\n\ndef zuo(t,u,f,v,m=0):\n    # 明黄褥、靠背和扶手。两侧有低几。\n    dx,dz=((0,1),(-1,0),(0,-1),(1,0))[m]\n    for i in range(-3,4):\n        for j in (0,1,2):\n            a=u+i*dz+j*dx;c=v-i*dx+j*dz\n            t.s(a,f,c,DARK)\n            if abs(i)<3:t.s(a,f+1,c,'yellow_carpet')\n            else:t.s(a,f+1,c,'dark_oak_slab')\n        t.f(u+i*dz,f+1,v-i*dx,u+i*dz,f+2,v-i*dx,'stripped_dark_oak_log')\n        if abs(i)<3:t.s(u+i*dz,f+3,v-i*dx,'chiseled_sandstone')\n    t.s(u,f+4,v,'cut_sandstone_slab')\n\ndef tea(t,u,v,f):\n    # 紫檀茶架。书中照片为清代茶具参照，原物在屋内的具体位置无从复核。\n    for i in (-2,2):t.f(u+i,f,v,u+i,f+3,v,RAIL)\n    for y in (f,f+2):\n        t.f(u-1,y,v,u+1,y,v,'dark_oak_slab[type=top]')\n        for i in (-1,1):t.s(u+i,y+1,v,'flower_pot')\n    t.f(u-2,f+4,v,u+2,f+4,v,'dark_oak_slab')\n    t.s(u,f+3,v,'potted_crimson_fungus')\n    t.s(u,f+1,v,'potted_brown_mushroom')\n\ndef outside(b):\n    # 北月台出西洋楼，两跑石阶东西分降。中轴北端留内弧。\n    t=_Frame(b,X,Z,'s')\n    base(t,-5,5,-16,-10,74,PL)\n    for i in SIG:\n        base(t,i*4,i*20,-11,-9,74)\n        stair(t,6*i,-14,74,5,3 if i>0 else 1,2)\n        t.f(16*i,68,-18,21*i,68,-10,PL)\n        for u in range(6,16):\n            row=16-(u-6)//2\n            t.s(u*i,58+row,-17,'diorite_wall')\n            t.s(u*i,57+row,-17,PD)\n        # 北阶落地，先在内侧分流，再从东西两路出园墙豁口。\n        path(b,[(X+18*i,728),(X+18*i,720),(X+25*i,714),(X+25*i,710)],1)\n        for v in (-11,-10):t.f(6*i,74,v,19*i,74,v,'spruce_fence')\n    for k in range(-6,7):\n        v=-17-int(abs(k)>=4)-int(abs(k)>=6)\n        t.f(k,68,v,k,73,-16,PD)\n        t.s(k,74,v,'diorite_wall')\n        if k%3==0:t.s(k,75,v,'polished_diorite_slab')\n    # 前月台，宽约三间，四级下院。巡杖栏杆只在落差边。\n    base(t,-11,11,10,15,74)\n    for i in SIG:\n        t.f(11*i,74,10,11*i,74,15,RAIL)\n        t.f(5*i,74,15,11*i,74,15,RAIL)\n        t.f(12*i,74,10,19*i,74,10,RAIL)\n        for k in [5,8,11]:\n            t.s(k*i,74,15,DARK)\n            t.s(k*i,75,15,'dark_oak_slab')\n        for v in (10,12):\n            t.s(11*i,74,v,DARK)\n    stair(t,0,16,74,2,0,3,72)\n\ndef ancillary(b):\n    # 西耳房两间，东间竹室内一方架，身后另有可用门户。\n    for i in SIG:\n        t=_Frame(b,X+i*26,Z-1,'s')\n        base(t,-7,7,-8,8,74)\n        t.f(-6,74,-7,6,80,7,WALL)\n        t.f(-5,74,-6,5,80,6,AIR)\n        t.f(-5,73,-6,5,73,6,WOOD)\n        for v in (-7,7):facade(t,(-6,0,6),v,74,81,[0,1]if v>0 else [],True)\n        for v in (-5,0,5):\n            post(t,i*6,v,74,81,True)\n        t.f(i*6,76,-4,i*6,79,-1,BLUE)\n        t.f(i*6,76,1,i*6,79,4,GLASS)\n        t.f(-6*i,74,-3,-6*i,79,-1,AIR)\n        for v in (-4,0):t.f(-6*i,74,v,-6*i,79,v,NAN)\n        grid(t,(-6,0,6),7,74,81,True)\n        _roof(t,81,13,15,1,'juan','gray','garden',(-6,0,6))\n        if i==1:\n            # 平面内方形围合。两小方格在东，不假定床或座的确切用途。\n            for d in SIG:\n                t.f(d*3,74,-3,d*3,78,-3,'bamboo_block')\n                t.f(d*3,74,3,d*3,78,3,'bamboo_block')\n                t.f(d*3,79,-3,d*3,79,3,'bamboo_planks')\n                t.f(-3,79,d*3,3,79,d*3,'bamboo_planks')\n                t.s(4,74,2*d,'bamboo_mosaic')\n                t.s(4,75,2*d,'potted_bamboo')\n            t.f(-2,74,-1,2,74,1,'green_carpet')\n            t.f(-1,74,-2,1,74,-2,'bamboo_slab')\n        else:\n            # 木架与书匣留在西耳房，供检索两套藏本。小架和匣位推定。\n            t.f(-5,74,-5,-5,79,5,DARK)\n            t.f(-4,75,-4,-4,79,4,AIR)\n            for v in (-5,5):\n                t.f(-4,74,v,-4,79,v,NAN)\n                t.f(-3,74,v,-2,77,v,'bookshelf')\n                t.f(-3,78,v,-2,78,v,WOOD)\n                t.s(-3,79,v,'lantern')\n            t.f(-3,80,-6,-3,80,6,t.beam(NAN,1))\n            for v in (-3,0,3):\n                t.s(-3,80,v,'ochre_froglight')\n                t.s(-3,79,v,'dark_oak_trapdoor[half=top]')\n            t.f(-4,74,-4,-4,74,4,'dark_oak_slab[type=top]')\n            t.f(1,74,-5,4,75,-5,DARK)\n            t.s(2,76,-5,'lectern[facing=south]')\n            t.s(4,76,-5,'spruce_slab')\n            t.f(1,74,4,4,74,4,'dark_oak_slab[type=top]')\n            t.s(1,75,4,'flower_pot')\n            t.s(3,75,4,'lectern[facing=north]')\n\ndef zelan(b):\n    # 五间各十二尺，柱高十一尺五。柱心通宽取三十八格，前后檐廊各约三格。\n    t=_Frame(b,X,Z,'s')\n    base(t,-20,20,-10,10,74)\n    t.f(-18,73,-5,18,73,5,WOOD)\n    for i in SIG:\n        t.f(19*i,74,-6,19*i,81,6,WALL)\n        t.f(19*i,74,-4,20*i,78,-2,AIR)\n        t.f(19*i,73,-4,20*i,73,-2,WOOD)\n        # 西山宝座在墙内，侧门贴北，东间穿过开关床罩到竹室。\n        if i==-1:\n            t.f(19*i,74,-4,20*i,78,-2,WALL)\n            t.f(20*i,74,-4,20*i,78,-2,NAN)\n    for v in (-6,6):facade(t,COL,v,74,82,[2],True)\n    for i in SIG:\n        for u in COL:\n            post(t,u,9*i,74,82,True)\n        for u in (-15,15):lit(t,u,80,i*8)\n    grid(t,COL,9,74,82,True)\n    _roof(t,82,39,19,2,'xie','gray','garden',COL)\n    # 明间前天然罩，后圆光门。两侧碧纱橱呈不同开口。\n    for i in SIG:\n        screen(t,4*i,74,0,5)\n        t.f(i*3,74,4,i*3,79,4,'stripped_dark_oak_log')\n        t.s(i*2,78,4,RAIL)\n        t.s(i*2,79,4,DARK)\n        t.f(i,79,4,0,79,4,'dark_oak_fence')\n        t.f(i*3,80,4,0,80,4,'dark_oak_log[axis=x]')\n    for h,k in enumerate((1,2,2,2,1,0)):\n        for a in range(-3,4):\n            if abs(a)>k or not k:t.s(a,74+h,-4,DARK if abs(a)<=k+1 else 'spruce_fence')\n    # 西次间和梢间相通，落地罩临近外墙宝座。\n    for i in SIG:\n        t.f(-11,74,3*i,-11,79,5*i,DARK)\n        t.f(-11,75,4*i,-11,78,4*i,'spruce_fence')\n    t.f(-11,79,-4,-11,79,4,t.beam('dark_oak_log',1))\n    t.s(-11,78,2,RAIL);t.s(-11,78,-2,RAIL)\n    zuo(t,-18,74,0,3)\n    # 东次间前、后金柱内各一槽隔扇，东梢间两架宝座床。\n    for v in (-3,3):\n        t.f(5,74,v,10,78,v,'lime_stained_glass_pane')\n        for a in (5,10):t.f(a,74,v,a,79,v,NAN)\n        t.f(5,79,v,10,79,v,t.beam(NAN))\n        t.f(5,75,v,10,75,v,'spruce_fence')\n    for i in SIG:\n        t.f(11,74,3*i,11,79,5*i,NAN)\n        t.f(12,74,4*i,17,74,5*i,DARK)\n        t.f(13,75,4*i,16,75,5*i,'light_blue_carpet')\n        if i>0:\n            t.f(13,74,3,16,74,3,DARK)\n            t.f(13,75,3,16,75,3,'light_blue_carpet')\n        for a in (12,17):t.f(a,75,4*i,a,77,4*i,RAIL)\n        t.f(12,78,4*i,17,78,4*i,t.beam('dark_oak_log'))\n        t.s(12,75,5*i,'dark_oak_slab')\n        t.f(11,81,3*i,18,81,3*i,t.beam(NAN))\n        lit(t,14,80,3*i)\n    t.f(17,74,-3,20,78,-2,AIR)\n    t.f(18,74,-4,18,79,-4,NAN)\n    t.f(18,74,-1,18,79,-1,NAN)\n    t.f(18,79,-4,18,79,-1,t.beam(NAN,1))\n    tea(t,-8,4,74)\n    t.s(-8,74,3,'bamboo_mosaic')\n    t.s(-8,75,3,'flower_pot')\n    t.s(-7,74,3,'bamboo_slab')\n    t.f(-9,74,-5,-6,76,-5,'bookshelf')\n    t.f(-9,77,-5,-6,77,-5,'dark_oak_slab')\n    for u in (-14,8):\n        t.f(u-1,74,-1,u+1,74,-1,'dark_oak_slab[type=top]')\n        t.s(u,75,-1,'flower_pot')\n    # 楠木本色，不施丹青。旧牌号228保留。\n    _panel(b,X,80,Z+9,'澤蘭堂','south',DARK)\n    outside(b)\n\ndef court(b):\n    t=_Frame(b,X,Z,'s')\n    base(t,-26,26,10,32,72,'grass_block')\n    t.f(-20,71,16,20,71,20,'smooth_stone')\n    for i in SIG:\n        t.f(18*i,71,11,22*i,71,31,PL)\n        for v in (12,18,24,29):\n            x=24*i\n            if v!=29:\n                for k in (-2,2):\n                    base(t,x+k, x+k, v, v,74)\n            else:\n                t.f(x-2,72,v,x+2,73,v,DARK)\n        # 游廊由耳房旁柱下起，西侧按道光十五年改图回入，兼在北端留通室口。\n        base(t,22*i,26*i,8,32,74,WOOD)\n        t.f(19*i,73,8,26*i,73,10,WOOD)\n        t.f(17*i,74,8,25*i,78,9,AIR)\n        post(t,19*i,9,74,82,True)\n        t.f(17*i,74,10,24*i,78,10,AIR)\n        for k in (22,26):\n            x=k*i\n            t.f(x,74,11,x,74,31,'spruce_fence')\n            t.f(x,79,8,x,79,32,t.beam(NAN,1))\n            for v in (11,16,21,26,31):\n                post(t,x,v,74,80,True)\n                t.f(22*i,79,v,26*i,79,v,t.beam(NAN))\n            if k==22:\n                t.f(x,74,17,x,77,19,AIR)\n                for j in range(2):\n                    a=x-i*(j+1)\n                    t.f(a,72,17,a,73-j,19,PD)\n                    t.f(a,73-j,17,a,73-j,19,t.stairs('polished_diorite',3 if i>0 else 1))\n        for v in (13,23):lit(t,24*i,79,v)\n        _roof(_Frame(b,X+24*i,Z+20,'e'),80,25,5,1,'juan','gray','garden',(-12,-6,0,6,12))\n        l,h=sorted((12*i,24*i))\n        base(t,l-2,h+2,29,33,74,WOOD)\n        for v in (29,33):\n            t.f(l,74,v,h,74,v,'spruce_fence')\n            for x in range(l,h+1,6):post(t,x,v,74,80,True)\n            t.f(l,79,v,h,79,v,t.beam(NAN))\n        _roof(_Frame(b,X+18*i,Z+31,'s'),80,17,5,1,'juan','gray','garden',(-8,0,8))\n        t.f(23*i,74,29,25*i,78,29,AIR)\n        t.f(22*i,74,30,22*i,78,32,AIR)\n        # 游廊外墙与屏门。\n        t.f(27*i,69,10,27*i,78,33,WALL)\n        t.f(27*i,69,10,27*i,72,33,S)\n        t.f(14*i,69,34,27*i,78,34,WALL)\n        t.f(14*i,69,34,27*i,72,34,S)\n        t.f(27*i,79,10,27*i,79,34,'deepslate_tile_slab')\n        t.f(14*i,79,34,27*i,79,34,'deepslate_tile_slab')\n        t.f(13*i,74,31,16*i,78,34,AIR)\n        t.f(13*i,73,31,16*i,73,34,WOOD)\n        t.f(13*i,79,33,16*i,79,33,t.beam('dark_oak_log'))\n        # 山墙外，以青石掩去齐直的台明脚。\n        for z in range(10,34):\n            for x in range(28,33):\n                h=round(3.7-(x-28)*.86+.98*cos((z+i*7)*.61)+.53*sin(x+z))\n                if h>0:t.f(x*i,69,z,x*i,68+h,z,stone(x,h,z))\n    # 爱山楼北侧山靠廊而不触前台，绕廊能到达，院心留空。\n    for x in range(-17,16):\n        for v in range(22,30):\n            h=round(4.2-(29-v)*.52-((x+1)/13)**2+sin(x*.75)*1.8+.67*sin(3*v+x*.8))\n            if h<=0 or (x<-10 and v>26) or x>12:continue\n            t.f(x,72,v,x,71+h,v,stone(x,h,v))\n            if (x*7+v)%9==2:t.s(x,72+h,v,'andesite_slab')\n    for x,v in [(-15,14),(-12,22),(15,22),(12,12),(-14,24),(13,11)]:\n        if t.b.get(*_coord(t,x,72,v)) not in (None,AIR):continue\n        t.s(x,72,v,'flowering_azalea_leaves[persistent=true]')\n        t.s(x,73,v,'azalea_leaves[persistent=true]')\n\ndef _coord(t,u,y,v):\n    x,z=t.pt(u,v)\n    return x,y,z\n\ndef upstairs(t):\n    # 西梢间的室内转梯，先西折后上北。最西段两格宽。\n    for k in range(3):\n        a=-12-k\n        t.f(a,74,2,a,74+k,3,WOOD)\n        t.f(a,74+k,2,a,74+k,3,t.stairs('spruce',1))\n    t.f(-15,74,2,-15,76,3,WOOD)\n    # 顶面在西侧留二格平台。\n    for k in range(5):\n        v=1-k\n        t.f(-15,76+k,v,-14,76+k,v,t.stairs('dark_oak',0,True))\n        t.f(-15,77+k,v,-14,77+k,v,t.stairs('spruce',2))\n        t.f(-15,78+k,v,-14,80+k,v,AIR)\n    t.f(-15,82,1,-14,82,1,RAIL)\n    t.f(-13,82,-3,-13,82,1,RAIL)\n    t.f(-15,82,-4,-12,85,-4,AIR)\n    # 图35北廊东侧单跑，从室外廊向西上行，落在上层北廊。\n    for k in range(8):\n        a=11-k\n        if k:t.f(a,73+k,-8,a,73+k,-7,t.stairs('dark_oak',3,True))\n        t.f(a,74+k,-8,a,74+k,-7,t.stairs('spruce',1))\n        t.f(a,75+k,-8,a,77+k,-7,AIR)\n        t.s(a,75+k,-9,RAIL)\n        t.s(a,74+k,-9,DARK)\n        t.s(a,73+k,-9,t.stairs('dark_oak',3,True))\n        if k%3==0:t.f(a,74,-9,a,74+k,-9,NAN)\n    t.f(3,82,-8,3,85,-7,AIR)\n    t.f(8,82,-8,8,82,-7,RAIL)\n    t.f(2,82,-8,2,85,-4,AIR)\n    t.f(12,74,-8,15,78,-7,AIR)\n    t.f(12,73,-8,15,73,-7,WOOD)\n\ndef aishan(b):\n    t=_Frame(b,X,A,'s')\n    base(t,-17,17,-9,8,74,PL)\n    for f in (74,82):\n        e=f+8\n        up=f>74\n        t.f(-16,f-1,-9,16,f-1,7,WOOD)\n        for i in SIG:\n            t.f(i*16,f,-5,i*16,e-1,5,WALL)\n            t.f(i*16,f+2,-3,i*16,f+5,3,GLASS)\n            t.f(i*16,f+4,-3,i*16,f+4,3,RAIL)\n            facade(t,LOU,5*i,f,e,[2]if i==1 else ([0,2]if up else [0,4]),False,up)\n            v=7 if i>0 else -9\n            for u in LOU:post(t,u,v,f,e,False,up)\n            if up:\n                t.f(-15,f,v,15,f,v,'mangrove_fence')\n                for u in LOU:t.s(u,f,v,DARK)\n            for u in (-13,13):lit(t,u,e-1,4*i)\n        grid(t,LOU,7,f,e)\n        t.f(-16,e-1,-9,16,e-1,-9,t.beam('dark_oak_log'))\n        for u in LOU:t.f(u,e-1,-9,u,e-1,-7,t.beam('dark_oak_log',1))\n        t.f(4,f,-2,4,e-2,-1,LAC)\n        t.f(4,f,3,4,e-2,4,LAC)\n        t.f(4,e-2,-4,4,e-2,4,t.beam('dark_oak_log',1))\n        for v in (-3,3):\n            t.f(6,f,v,9,f,v,'dark_oak_slab[type=top]')\n            t.s(8,f+1,v,'flower_pot')\n        if up:\n            for i in SIG:\n                chair(t,0,f,i*2,0 if i<0 else 2)\n                t.f(-8,f,i*3,-6,f+1,i*3,'bookshelf')\n            t.f(-2,f,0,2,f,0,'dark_oak_slab[type=top]')\n            t.s(1,f+1,0,'potted_azalea_bush')\n        else:\n            # 下层当心间北侧设靠背。后墙留实，外面贴山。\n            zuo(t,0,f,-4,0)\n            t.f(-16,f,-6,-16,e-2,-5,WALL)\n            t.f(-16,f,-9,-13,f+4,-7,AIR)\n            t.f(13,f,-9,15,f+4,-9,AIR)\n            t.f(-15,f,-4,-11,f+4,-4,AIR)\n    _roof(_Frame(b,X,A-1,'s'),90,33,17,2,'xie','gray','garden',LOU)\n    stair(t,0,9,74,5,0,3)\n    for i in SIG:\n        t.f(5*i,74,8,16*i,74,8,RAIL)\n        for a in (5,10,16):\n            t.s(a*i,74,8,DARK);t.s(a*i,75,8,'dark_oak_slab')\n        # 檐下窄出披。\n        t.f(16*i,80,-5,17*i,80,5,t.stairs('dark_oak',1 if i>0 else 3,True))\n    for k in (7,8):t.f(-17,81,k,17,81,k,'polished_deepslate_slab[type=top]')\n    upstairs(t)\n    _panel(b,X,87,A+7,'愛山樓','south','black_terracotta')\n\ndef knoll(b,x,z,rx,rz,h,tag=0,limit=68):\n    for i in range(-rx,rx+1):\n        for j in range(-rz,rz+1):\n            v=1-(i/rx)**2-(j/rz)**2\n            if v<=0:continue\n            k=round((v**.8)*h+.76*sin(i*.75+tag)+.49*cos(j*1.13+i*.46))\n            if k<1:continue\n            a=x+i;c=z+j\n            if b.get(a,limit+k,c) not in (None,AIR):continue\n            b.fill(a,limit,c,a,limit+k-1,c,'dirt')\n            b.set(a,limit+k,c,'grass_block' if (a*3+c)%7 else 'moss_block')\n            if (a*11+c*3)%23==1:b.set(a,limit+k+1,c,'fern')\n\ndef rock(b,x,z,rx,rz,h,tag=0,base=68):\n    for i in range(-rx,rx+1):\n        for j in range(-rz,rz+1):\n            f=1-(i/rx)**2-(j/rz)**2+.12*sin(i*1.71-tag*.9)*sin(j*1.42+.6*tag)\n            if f<=0:continue\n            k=round((f**.51)*h+.55*cos(i*1.13+j*.34+tag)+.73*sin(j*1.4+tag))\n            a=x+i;c=z+j\n            if k<1 or b.get(a,base+k,c)not in (None,AIR,'fern','grass'):continue\n            for y in range(base,base+k+1):\n                if y>base and b.get(a,y,c)in ('dirt',S):continue\n                b.set(a,y,c,stone(a,y//2,c))\n            if k>1 and (i*11+j*3+tag)%5==2:b.set(a,base+k+1,c,'andesite_slab')\n\ndef pine(b,x,z,k,tag=0):\n    from grove import tree\n    from blockstates import string\n    y=68\n    while b.get(x,y+1,z)not in (None,AIR,'fern','grass'):y+=1\n    if y>79:return\n    b.land(x-1,z-1,x+1,z+1)\n    b.set(x,y,z,'podzol')\n    for dx,dy,dz,t in zip(*tree(tag%3,k%12)):\n        p=(x+int(dx),y+int(dy),z+int(dz))\n        if b.get(*p)in (None,AIR,'fern','grass'):\n            b.set(*p,string(int(t),compact=True))\n\ndef passgate(b):\n    # 泽兰堂总平面图33把石关放在自西而东的狭道上。邻近宫墙无足够证据，山脊止于两肩。\n    u,z=4132,800\n    for n,(x,c,rx,rz,h)in enumerate(((4083,792,16,11,6),(4097,784,17,11,8),(4116,783,19,13,10),\n                                     (4126,782,12,16,10),(4147,777,17,14,7),(4162,770,11,9,5),\n                                     (4081,825,13,10,4),(4102,818,15,10,7),(4118,816,11,10,7),\n                                     (4131,816,10,13,10),(4148,821,11,9,7),(4161,819,10,8,6),\n                                     (4275,789,15,11,7),(4263,763,10,13,5))):\n        knoll(b,x,c,rx,rz,h,n)\n    for n,(x,c,rx,rz,h)in enumerate(((4122,789,8,5,7),(4135,788,8,7,11),(4138,810,7,6,10),\n                (4120,810,7,4,8),(4105,789,6,4,8),(4131,818,5,6,7),(4147,791,4,4,5),\n                (4155,810,4,4,6),(4161,811,3,2,3),(4170,788,4,5,5),(4180,790,3,3,3),\n                (4238,806,3,3,7),(4242,804,2,3,4),(4280,795,6,6,8))):\n        rock(b,x,c,rx,rz,h,n+2)\n    # 保持宝相寺南山门原踏道。向东绕过寺东松，再趋北入两冈之间。\n    path(b,[(4024,838),(4054,838),(4062,835),(4070,826),(4070,813),(4077,807),\n            (4085,806),(4094,801),(4104,799),(4116,800),(4149,800),(4157,804),(4170,804),\n            (4180,800),(4190,795),(4197,795),(4203,800),(4212,801)],2)\n    path(b,[(4212,801),(4226,798),(4240,798),(4252,804),(4264,809),(4281,805),\n            (4296,796),(4304,784),(4310,770),(4322,770)],1)\n    path(b,[(4157,804),(4157,797),(4165,794),(4170,797),(4170,804)],1,WH)\n    b.land(4126,791,4138,809)\n    b.fill(u-4,68,z-7,u+4,77,z+7,S)\n    b.fill(u-4,78,z-7,u+4,78,z+7,PL)\n    for i in SIG:\n        # 券脸和牙子，垛墙按身高推拟，顶上不增关楼。\n        b.fill(u+i*4,69,z-7,u+i*4,69,z+7,'polished_basalt')\n        for v in (-6,-3,3,6):\n            b.fill(u+i*4,70,z+v,u+i*4,76,z+v,'andesite')\n        for v in range(-7,8):\n            a=u+i*4\n            b.set(a,77,z+v,'stone_bricks')\n            b.set(u+5*i,78,z+v,'polished_andesite_slab[type=top]')\n            b.set(a,79,z+v,S)\n            if (v+1)%4<2:\n                b.set(a,80,z+v,S);b.set(a,81,z+v,'stone_brick_slab')\n        for k in range(-4,5):\n            b.set(u+k,79,z+7*i,S)\n            if k%4<2:b.set(u+k,80,z+7*i,S)\n    for j in range(-2,3):\n        top=75-(0,1,2)[abs(j)]\n        b.fill(u-4,69,z+j,u+4,top-1,z+j,AIR)\n        b.fill(u-4,top,z+j,u+4,top,z+j,PL)\n        b.fill(u-4,68,z+j,u+4,68,z+j,WH)\n        if j!=0:\n            b.fill(u-4,top-1,z+j,u+4,top-1,z+j,'polished_andesite_stairs[facing='+('south'if j>0 else'north')+',half=top]')\n    b.fill(u-4,75,z-1,u+4,75,z+1,PD)\n    for i in SIG:\n        for j in SIG:\n            b.fill(u+4*i,69,z+j*3,u+4*i,73,z+j*3,PD)\n            b.set(u+4*i,74,z+j*3,'chiseled_stone_bricks')\n        b.set(u+4*i,75,z,'chiseled_stone_bricks')\n    _panel(b,4128,76,800,'天關','west',PD)\n    # 环碧亭是单独的方亭。亭东出径去爱山楼。\n    pavilion(b,4157,69,800,11,sides=4,h=8,base=1)\n    for i in SIG:\n        a=4157+5*i\n        b.fill(a-i,70,799,a,72,801,AIR)\n        b.fill(a+i,69,799,a+i,69,801,'polished_andesite_stairs[facing='+('west'if i>0 else'east')+']')\n        b.fill(a+2*i,68,799,a+2*i,68,801,PL)\n        b.fill(a+2*i,69,799,a+2*i,71,801,AIR)\n    # 其余小路分流到山腰。松石间意据晚图保留三间，题额挂法无据。\n    b.land(4243,787,4266,802)\n    hall(b,4255,69,794,19,11,bays=3,levels=1,roof='juan_xie',tile='gray',style='garden',base=1,h=7)\n    for j,(x,z) in enumerate(((4077,797),(4096,777),(4115,786),(4119,823),(4129,781),(4141,819),\n                    (4148,782),(4168,779),(4171,815),(4107,822),(4264,774),(4274,792),(4290,813),\n                    (4171,740),(4183,719),(4254,730),(4258,758),(4179,804))):\n        pine(b,x,z,3*j+1,0 if j%4 else 1)\n\ndef massif(b):\n    # 资料3第71页图33的山腰石路和正中洞。资料152第186页约十米取十九格落差。\n    for u in range(-25,26):\n        for v in range(-28,27):\n            x=X+u;z=C+v\n            # 以六片斜向峰体围住台地，朝南裂成两肩。洞门由山腹开出。\n            r=max(0,1-((u-2*sin(.31*v))/23.)**2-(v/25.)**2)\n            if r<=0:continue\n            k=(r**.66)*18.5+1.45*sin(v*.64+u*.25)+1.10*cos(u*.80+v*.23)+.32*sin(v*1.7-u*1.4)\n            h=round(k+1.4*exp(-((u+17)**2+(v-2)**2)/20))\n            h=min(h,19)\n            if h<=0:continue\n            for y in range(68,68+h+1):\n                a=x+(1 if (y%8>4 and u>0)else 0)\n                b.set(x,y,z,stone(a,y//2,z))\n            if (x*3+z*7)%13==0 and h<16:b.set(x,69+h,z,'andesite_slab')\n    # 青石山口的外峰与斜叠的板状挑石。\n    for j,(u,v,rx,rz,h)in enumerate(((-8,17,9,8,14),(9,17,9,8,13),(-5,19,7,7,12),(5,20,7,6,12),\n            (-12,13,7,7,16),(13,11,6,8,17),(-6,-16,7,8,13),(6,-15,7,9,14),\n            (11,-11,6,6,18),(-17,-6,6,6,15),(-20,6,5,6,14),(21,2,4,6,15),\n            (21,-13,5,6,9),(-22,-9,5,9,9),(-11,21,6,4,9),(9,24,5,4,8),\n            (-19,18,4,5,5),(17,20,6,4,6),(-8,-23,6,5,5),(5,-22,6,4,7))):\n        rock(b,X+u,C+v,rx,rz,h,j+4)\n    # 上部四面围廊必须落在连续基岩上。\n    b.fill(X-14,68,C-9,X+14,86,C+9,'tuff')\n    b.fill(X-14,87,C-9,X+14,87,C+9,PL)\n    b.fill(X-4,84,C+10,X+4,86,C+11,'stone')\n    b.fill(X-4,87,C+10,X+4,87,C+11,PL)\n    b.fill(X-4,88,C+11,X+4,88,C+11,RAIL)\n    for i in SIG:\n        b.fill(X+4*i,88,C+10,X+4*i,88,C+11,RAIL)\n        # 两侧陡岩留露缝。石缝与岩台只在墙外作浅眼。\n        for j in (-7,1,9):\n            for k in range(5):\n                x=X+i*(15+k)\n                z=C+j+(k//2)\n                for v in (-1,0,1):\n                    y=77+((k+j)%4)//2\n                    b.fill(x,75+abs(v),z+v,x,y,z+v,AIR)\n        for u,v,r,h in ((19,-5,2,82),(18,6,2,81),(10,17,2,81),(7,-17,3,77)):\n            x=X+i*u;z=C+v\n            for k in range(-r,r+1):\n                a=x+k\n                for m in (-1,0,1):\n                    y=h-int(abs(k)+abs(m)>2)\n                    # 每片挑石的后段都嵌入山体。\n                    b.fill(a,y-1,z+m,a,y,z+m,stone(a,y,z))\n    # 南部桥在洞前，东西两桥从西浮玉、东素怀檐下对接山径。\n    water=set()\n    for i in SIG:\n        for z in range(858,888):\n            m=(z-858)/29\n            a=X+i*(23+round(1.4*sin(.34*(z-876))))\n            half=1+int(.13<m<.94)\n            for x in range(a-half,a+half+1):\n                if abs(x-X)<=20 or abs(x-X)>=26:continue\n                water.add((x,z))\n        for n in range(2,24):\n            c=888-round(1.25*sin((n-2)*.31))\n            for z in range(c-2,c+3):\n                if n<21 or z>=885:water.add((X+i*n,z))\n    for z in range(886,891):\n        for x in range(X-2,X+3):water.add((x,z))\n    for x,z in water:\n        b.water(x,z,x,z)\n        # 河面以下交由地形生成湿泥、砂砾床及水层。桥下只留水上净空。\n        for h in range(62,66):b.blocks.pop((x,h,z),None)\n        b.fill(x,66,z,x,68,z,AIR)\n        # 低近沟脚保留岩壁的浅挑檐，沟心露水。\n        if z>884 or abs(x-X)>20:\n            b.fill(x,69,z,x,73,z,AIR)\n    for i in SIG:\n        t=_Frame(b,X+23*i,876,'w' if i>0 else 'e')\n        for v in range(-5,6):\n            # 独石短桥，端头压在沟岸。\n            t.f(-2,69,v,2,69,v,PD)\n            if abs(v)==3:t.f(-2,68,v,2,68,v,S)\n            if abs(v)==2:t.f(-2,68,v,2,68,v,t.stairs('stone_brick',0 if v>0 else 2,True))\n            for u in (-2,2):\n                if abs(v)<4:t.s(u,70,v,'polished_diorite_slab')\n                if abs(v)==3:t.s(u,70,v,'chiseled_stone_bricks')\n        t.f(-1,70,-5,1,73,6,AIR)\n    # 洞门前一跨。两端起半格，上有青石抹边。洞内板石从近端通到北口。\n    b.fill(X-2,69,885,X+2,69,891,PL)\n    for x in (-2,2):b.fill(X+x,70,885,X+x,70,891,'stone_brick_slab')\n    for z,side in [(884,'south'),(892,'north')]:\n        b.fill(X-2,69,z,X+2,69,z,'polished_andesite_stairs[facing='+side+']')\n    path(b,[(X,895),(X,899)],2,'andesite')\n\ndef grotto(b):\n    def way(a,c,r=2):\n        ux=round(1.9*sin((c-841)*.257)) if 841<c<872 else 0\n        return (X+ux,c,r)\n    # 视线略偏而不断。两处窄天井在石台以外导入日光。\n    for z in range(829,884):\n        x,z,r=way(X,z)\n        if z in range(874,880):r=3\n        for i in range(-r,r+1):\n            a=x+i\n            b.set(a,68,z,PL if i==0 else 'andesite')\n            h=round(6.4+sin(z*.73)*.6)-int(abs(i)==r)\n            if z>877:h=7-(0,0,1,2)[abs(i)]\n            b.fill(a,69,z,a,h+68,z,AIR)\n            if z>=841 and z<=880 and abs(i)==r and z%3:\n                b.set(a,h+68,z,'andesite_stairs[facing='+('east'if i>0 else'west')+',half=top]')\n    # 东西支洞与谷地相接，两口略错开。\n    for i in SIG:\n        for d in range(0,21):\n            x=X+i*d;z=864+round(sin(d*.35)*1.5)+i\n            for j in range(-1,2):\n                b.set(x,68,z,'andesite')\n                b.fill(x,69,z+j,x,72+(j==0),z+j,AIR)\n                if j:b.set(x,68,z+j,PL)\n        for z in (842,874):\n            a=X+i*5\n            b.fill(a,70,z-1,a+i*3,74,z+1,AIR)\n            b.fill(a,72,z,a-i*4,73,z,AIR)\n            if i<0 and z==842 or i>0 and z==874:\n                b.fill(a+i*2,73,z,a+i*3,91,z+1,AIR)\n    # 资料570第130页。额上叠石，额下各退半格。书迹残缺，不添印章。\n    for x in range(-5,6):\n        for z in (879,880,881):\n            y=76-min(2,(abs(x)+1)//2)\n            b.fill(X+x,y,z,X+x,78,z,stone(X+x,77,z))\n            if abs(x)in (2,3):b.set(X+x,y-1,z,'andesite_stairs[facing='+('east'if x>0 else'west')+',half=top]')\n    for d in SIG:\n        b.fill(X+4*d,68,880,X+5*d,77,881,'tuff')\n        b.fill(X+4*d,70,882,X+6*d,75,882,'stone')\n        b.fill(X+4*d,68,882,X+6*d,69,882,'andesite')\n    b.fill(X-3,78,882,X+4,78,882,'andesite_slab')\n    _panel(b,X,77,881,'熙春洞','south',PD)\n    # 洞中暗处嵌少量暖光，避免指示灯露在洞外。\n    for dist,z in ((-2,851),(2,867)):\n        u=way(X,z)[0]+dist\n        b.set(u,74,z,'ochre_froglight')\n        b.set(u,73,z,'andesite_slab[type=top]')\n\ndef flats(b,y,u,v,r=1):\n    x=X+u\n    b.fill(x-r,68,v-r,x+r,y-2,v+r,'tuff')\n    b.fill(x-r,y-1,v-r,x+r,y-1,v+r,PL)\n    b.fill(x-r,y,v-r,x+r,y+3,v+r,AIR)\n\ndef run(b,u,v,feet,n,dir,width=1):\n    for k in range(n):\n        x=X+u;z=v+k*dir\n        y=feet+k\n        if y>68:b.fill(x-width,68,z,x+width,y-1,z,'tuff')\n        b.fill(x-width,y,z,x+width,y,z,'andesite_stairs[facing='+('north' if dir<0 else 'south')+']')\n        b.fill(x-width,y+1,z,x+width,y+6,z,AIR)\n\ndef ridge(b):\n    for i in SIG:\n        # 过侧桥，向北沿山腰两折登轩。南侧共十八格。\n        b.fill(X+17*i,68,875,X+20*i,69,878,'tuff')\n        b.fill(X+17*i,69,875,X+20*i,69,878,PL)\n        b.fill(X+17*i,70,875,X+20*i,78,878,AIR)\n        run(b,18*i,874,70,6,-1)\n        b.fill(X+15*i,68,868,X+19*i,75,868,PL)\n        b.fill(X+15*i,76,868,X+19*i,81,868,AIR)\n        run(b,16*i,867,76,6,-1)\n        b.fill(X+15*i,68,861,X+18*i,81,861,'tuff')\n        b.fill(X+15*i,82,861,X+18*i,87,861,AIR)\n        run(b,17*i,860,82,6,-1)\n        b.fill(X+13*i,68,853,X+18*i,87,854,'tuff')\n        b.fill(X+13*i,87,853,X+18*i,87,854,WH)\n        b.fill(X+14*i,88,853,X+18*i,92,854,AIR)\n        # 背面由山脚分头登北廊。两线绕开中部熙春洞。\n        path(b,[(X+17*i,825),(X+17*i,828)],1,'andesite')\n        run(b,17*i,829,69,6,1)\n        b.fill(X+14*i,68,835,X+18*i,74,835,'tuff')\n        b.fill(X+14*i,75,835,X+18*i,80,835,AIR)\n        run(b,15*i,836,75,7,1)\n        b.fill(X+10*i,68,843,X+16*i,81,843,'andesite')\n        b.fill(X+10*i,82,843,X+16*i,88,843,AIR)\n        run(b,11*i,844,82,6,1)\n        b.fill(X+9*i,87,850,X+13*i,87,851,WH)\n        b.fill(X+10*i,88,850,X+12*i,92,851,AIR)\n        # 山侧支洞绕出水石之间。\n        for z in range(864,876):\n            x=X+i*20\n            if z<874:\n                b.fill(x,68,z,x,68,z,'gravel')\n                b.fill(x,69,z,x,74,z,AIR)\n        # 支洞出山落在石桥山侧的北角。上步处不再砌望柱。\n        b.set(X+20*i,69,874,'stone_brick_stairs[facing=south]')\n        b.fill(X+20*i,70,874,X+20*i,74,874,AIR)\ndef banksouth(z):\n    # 以《长春园全图准底》北轴外轮廓折算。半岛横宽的取点是左右岸距中轴的格数。\n    samples=((819,65,68),(840,73,75),(850,78,78),(862,75,73),(877,70,67),\n             (894,62,60),(906,54,50),(923,41,39),(938,34,32),(949,23,21),\n             (954,15,15),(957,6,7),(958,2,3))\n    for (c,a,b),(d,e,f) in zip(samples,samples[1:]):\n        if c<=z<=d:\n            w=(z-c)/(d-c)\n            t=min(1,(958-z)/10)\n            return X-round(a+w*(e-a)+t*(1.5*sin(z*.32)+sin(z*.83))), X+round(b+w*(f-b)+t*(sin(z*.49)+1.5*cos(z*.28)))\n    raise ValueError(z)\n\ndef southland(b):\n    # 以堂正心为零，南崖最低一叠下抵180格处。岸边约在216格，保留坡脚至水线的余地。\n    for z in range(819,959):\n        a,c=banksouth(z)\n        b.land(a,z,c,z)\n        if z>=838:b.fill(a,68,z,c,68,z,G)\n    # 正路空敞。石峰错开，不遮爱山楼楼下望向南山的视线。\n    b.land(4176,799,4248,829)\n    b.fill(4178,68,803,4246,68,828,G)\n    path(b,[(X,800),(X,832)],2)\n    for i in SIG:\n        # 爱山楼台阶前分开的两条登山路，分别切入石脊北面。\n        path(b,[(X,803),(X+5*i,803),(X+10*i,805),(X+14*i,809),\n                (X+17*i,816),(X+17*i,828)],1,'andesite')\n        for j,(a,c,rx,rz,h) in enumerate(((8,814,4,3,3),(10,821,4,5,4),\n                            (23,814,4,5,3),(29,811,4,2,3),(24,823,7,3,4),\n                            (36,820,6,3,4),(43,832,8,3,5))):\n            rock(b,X+i*a,c+(0 if i>0 else 2),rx,rz,h,3*j+i)\n    # 隔南沟再出石梁。三组岩石与左右碎石坡之间围出一条曲径，南行可以回望上、下两层。\n    for j,(a,c,rx,rz,h) in enumerate(((-52,865,10,12,6),(-56,881,7,8,5),(55,867,7,14,7),\n                   (53,884,6,9,5),(-45,895,10,7,6),(-38,904,9,9,6),(-29,913,11,8,5),\n                   (43,896,10,9,7),(34,904,10,8,6),(26,912,11,7,5),\n                   (-16,913,11,7,5),(1,913,13,9,5),(15,914,9,6,4),\n                   (-26,926,8,6,3),(24,927,8,5,3),(-11,942,10,7,3),(7,945,11,6,3))):\n        knoll(b,X+a,c,rx,rz,h,3*j)\n    for j,(a,c,rx,rz,h) in enumerate(((-48,893,7,9,5),(-39,899,8,5,7),(-23,904,9,5,6),\n                  (48,891,5,8,7),(40,901,6,7,6),(25,902,9,4,5),\n                  (-16,911,7,5,6),(-3,912,5,6,8),(6,913,9,6,7),(2,918,7,5,5),\n                  (14,918,5,3,3),(23,911,8,4,5),(24,930,6,4,4),\n                  (-20,927,8,5,5),(-6,942,8,4,4),(4,943,6,3,3),(12,946,5,3,3))):\n        rock(b,X+a,c,rx,rz,h,5*j)\n    # 末级岩脚的剖面，以内收两格的腰线和几处探出的板石压住坡面。\n    for u in range(-5,9):\n        z=922-abs(u)//3\n        h=3+(1 if u%4<2 else 0)\n        for r in range(4):\n            a=X+u\n            for y in range(68,69+h+r):\n                if r==0 and y==70 and -3<u<4:continue\n                b.set(a,y,z-r,stone(a,y//2,z-r))\n        if abs(u)<3:b.set(a,68,z,'mossy_cobblestone')\n    # 沿坡脚偏西折入山峡。保持两条微弯的南北视廊，可在石缝中窥见远处水面。\n    way=[(X,899),(X-3,902),(X-9,905),(X-10,910),(X-10,918),\n         (X-8,922),(X-3,925),(X+5,925),(X+10,928),(X+14,932),(X+17,938),\n         (X+17,942),(X+11,949),(X+6,951),(X,951)]\n    def contour(pts):\n        path(b,pts,1,'andesite')\n        for (u,v),(a,c) in zip(pts,pts[1:]):\n            n=max(1,abs(u-a),abs(v-c))\n            for k in range(n+1):\n                x=round(u+k*(a-u)/n);z=round(v+k*(c-v)/n)\n                b.fill(x-1,69,z-1,x+1,78,z+1,AIR)\n    contour(way)\n    # 散石小路保留通往两侧的分岔，避免把南崖石排切成一条笔直的堑道。\n    contour([(X-8,922),(X-13,921),(X-17,919),(X-22,919),(X-26,921),\n            (X-31,921),(X-36,917),(X-40,912),(X-45,907),(X-50,903)])\n    for j,(u,v) in enumerate(((-42,817),(34,822),(58,835),(-48,846),\n                 (65,857),(-63,868),(53,878),(-54,887),(46,896),(-33,904),\n                 (18,914),(-22,915),(-5,915),(7,916),(-23,929),(27,927),\n                 (-12,939),(1,943),(7,941))):\n        pine(b,X+u,v,7*j+3,1 if j%5==3 else 0)\n\n\ndef cuijiao(b):\n    t=_Frame(b,X,C,'s')\n    cols=(-10,-4,4,10)\n    t.f(-10,87,-5,10,87,5,WOOD)\n    for i in SIG:\n        t.f(i*10,88,-5,i*10,95,5,WALL)\n        facade(t,cols,i*5,88,96,[1])\n        for u in cols:post(t,u,8*i,88,96)\n        for v in (-8,-5,0,5,8):\n            post(t,13*i,v,88,96)\n            t.f(i*10,95,v,i*13,95,v,t.beam('dark_oak_log'))\n        # 四围廊。两侧山道从北半段入廊。\n        t.f(13*i,88,-3,13*i,88,7,RAIL)\n        t.f(13*i,95,-8,13*i,95,8,t.beam(RED,1))\n        t.f(i*5,88,8,i*13,88,8,RAIL)\n        t.f(i*13,88,-6,i*13,91,-4,AIR)\n        t.f(i*11,87,-6,i*14,87,-4,WH)\n        t.f(i*10,88,-8,i*12,91,-8,AIR)\n        post(t,10*i,-8,88,96)\n        t.f(10*i,95,6,13*i,95,6,t.beam(RED))\n        lit(t,11*i,94,6)\n        # 东壁预留挂画，西壁置靠屏。供案和座次依游戏尺度布置。\n        t.f(6*i,88,-3,8*i,88,-3,'dark_oak_slab[type=top]')\n        t.s(7*i,89,-3,'potted_blue_orchid' if i>0 else 'potted_bamboo')\n        chair(t,6*i,88,1,2)\n    grid(t,(-13,*cols,13),8,88,96)\n    _roof(t,96,27,17,2,'xie','gray','garden',(-13,*cols,13))\n    for v in (-3,3):\n        t.f(-9,88,v,-9,92,v,RAIL)\n        t.f(10,89,v,10,93,v,'dark_oak_log')\n    t.f(-9,93,-3,-9,93,3,t.beam('dark_oak_log',1))\n    t.f(-10,89,-2,-10,93,2,'birch_planks')\n    t.f(-10,90,-1,-10,92,1,'bamboo_mosaic')\n    # 资料152页186记东壁有徐扬《老少年》。横向尺寸参照中贸圣佳二〇二三年秋拍第682号。\n    t.f(10,89,-2,10,93,2,'birch_planks')\n    t.f(10,88,-3,10,88,3,t.beam('dark_oak_log',1))\n    t.f(10,94,-3,10,94,3,t.beam('dark_oak_log',1))\n    t.f(10,89,-2,10,93,-2,'stripped_birch_log')\n    t.f(10,89,2,10,93,2,'stripped_birch_log')\n    t.f(10,89,-1,10,93,1,'birch_planks')\n    t.f(10,90,-1,10,91,1,'smooth_sandstone')\n    t.f(9,90,-1,9,91,1,AIR)\n    _panel(b,X,94,C+8,'翠交軒','south','polished_blackstone')\n    _panel(b,X,93,C-5,'履信思順','south','blue_terracotta')\n\ndef flanks(b):\n    # 西浮玉和东素怀，各明间十尺，两次间九尺，折为三间各六格。\n    for i in SIG:\n        x=X+i*32\n        f='e'if i<0 else'w'\n        t=_Frame(b,x,876,f)\n        col=(-9,-3,3,9)\n        base(t,-10,10,-6,6,70)\n        t.f(-9,69,-4,9,69,3,WOOD)\n        for s in SIG:\n            t.f(9*s,70,-5,9*s,77,5,WALL)\n            t.f(9*s,72,-3,9*s,75,1,GLASS)\n            t.f(9*s,74,-3,9*s,74,1,RAIL)\n            t.f(5*s,70,-3,8*s,70,-2,DARK)\n            t.f(5*s,71,-3,8*s,71,-2,'cyan_carpet')\n            t.f(7*s,70,0,7*s,72,0,'bookshelf')\n            t.s(7*s,73,0,'potted_fern')\n        facade(t,col,-5,70,78,[])\n        facade(t,col,2,70,78,[1])\n        for u in col:post(t,u,5,70,78)\n        grid(t,col,5,70,78)\n        _roof(t,78,19,11,2,'juan_xie','gray','garden',col)\n        t.f(-2,70,-3,2,70,-2,'dark_oak_slab[type=top]')\n        t.s(-1,71,-3,'flower_pot')\n        t.s(2,71,-3,'potted_bamboo')\n        for k in SIG:\n            t.f(3*k,70,6,9*k,70,6,RAIL)\n            t.f(6*k,69,7,8*k,69,7,t.stairs('stone_brick',2))\n        t.f(-1,69,6,1,69,7,PD)\n        _panel(b,*_coord(t,0,76,5),'浮玉'if i<0 else'素懷','east'if i<0 else 'west','blue_terracotta')\n\ndef south(g):\n    b=g.b\n    southland(b)\n    b.land(4177,827,4247,855)\n    b.land(4164,862,4228,886)\n    b.land(4228,862,4260,886)\n    b.land(4203,880,4221,900)\n    b.fill(4178,68,828,4246,68,885,G)\n    path(b,[(X,825),(X,849),(X,876)],2)\n    for x,z,rx,rz,h in ((4183,838,8,8,5),(4178,852,8,8,7),(4249,850,7,11,6),\n                        (4196,882,4,4,4),(4228,881,4,4,5),(4185,828,3,4,3)):\n        rock(b,x,z,rx,rz,h)\n    massif(b)\n    ridge(b)\n    grotto(b)\n    cuijiao(b)\n    flanks(b)\n    for j,(x,z) in enumerate(((4167,848),(4172,859),(4180,842),(4174,830),(4256,836),(4268,853),\n            (4254,859),(4259,884),(4200,893),(4223,896),(4181,832),(4245,841),(4246,860))):\n        pine(b,x,z,7*j,0 if j%2 else 1)\n    b.fill(X-3,70,883,X+3,83,885,AIR)\n    b.fill(X-4,78,883,X+4,91,885,AIR)\n    b.fill(X-3,71,886,X+3,89,894,AIR)\n    # 南沟桥东、西的挑石收在券口两翼。\n    for i in SIG:\n        for dx in range(2,5):\n            top=77-dx\n            b.fill(X+i*dx,top,882,X+i*dx,76,882,'andesite')\n        for a in range(5,8):\n            b.fill(X+a*i,69,882,X+a*i,77-(a-5)*2,883,stone(X+a*i,70,882))\n    b.fill(X-2,76,882,X+2,76,882,AIR)\n    # 收合山壁。石根向沟内踏出，腰部留多层嵌石与蔓草。\n    for i in SIG:\n        for v in range(-9,10):\n            for a in (13,14):\n                for y in range(77,87):\n                    x=X+i*a;z=C+v\n                    if b.get(x,y,z)=='tuff':b.set(x,y,z,stone(x,y//3,z//2))\n        for v in range(-8,10):\n            if -7<=v<=-4:continue\n            x=X+i*15;z=C+v\n            y=84+round(1.8*sin(v*.61+i))\n            if v>=2:y=min(y,78+v%3)\n            b.fill(x,y-1,z,x,y,z,stone(x,y,z))\n            if (v-i)%5==0:b.set(x,y+1,z,'moss_carpet')\n        for v in (11,12):\n            for a in range(6,14):\n                x=X+i*a;z=C+v\n                k=round(85+sin(v+a*.64))\n                b.fill(x,k-1,C+9,x,k,z,stone(x,k,z))\n        for u,v in [(7,15),(12,11),(15,-1),(19,10),(10,-18),(16,-8),(7,19)]:\n            x=X+i*u;z=C+v\n            y=next((a for a in range(87,71,-1) if b.get(x,a,z)in ROCK),None)\n            if y and b.get(x,y+1,z)in (None,AIR):\n                b.set(x,y,z,'moss_block')\n                b.set(x,y+1,z,'azalea'if u%2 else 'flowering_azalea')\n    g.visit('翠交轩',1117,505,87)\n\ndef apply(g):\n    b=g.b\n    b.land(4176,724,4248,800)\n    b.fill(4176,68,724,4248,68,800,G)\n    path(b,[(X,793),(X,801)],2)\n    passgate(b)\n    ancillary(b)\n    zelan(b)\n    court(b)\n    aishan(b)\n    south(g)\n    g.visit('泽兰堂',1117,477,73)\n";

const flow31 = (narrow=true,extra=[])=>{let body=z31trial,s=body.split('    # 南部桥在洞前')[1].split('    for x,z in water')[0];let m=s.match(/\((\d+)\+round/),center=+m[1],upper=+s.match(/abs\(x-X\)>=(\d+)/)[1],lower=+s.match(/abs\(x-X\)<=(\d+)/)[1],h=+s.match(/n in range\(2,(\d+)/)[1],sp=+s.match(/n<(\d+)/)[1];let river=new Set(),key=(x,z)=>1000*x+z,un=n=>[Math.floor(n/1e3),n-1e3*Math.floor(n/1e3)],put=(x,z)=>river.add(key(x,z)),exists=(x,z)=>river.has(key(x,z)),I=Math.round,r=Math.sin;for(let i of [-1,1]){for(let z=858;z<888;z++){let m=(z-858)/29,a=i*(center+I(1.4*r(.34*(z-876)))),dz=1+(m>.13&&m<.94);for(let x=a-dz;x<=a+dz;x++){if(Math.abs(x)<=lower||Math.abs(x)>=upper)continue;put(x,z)}}
for(let n=2;n<h;n++){let c=888-I(1.25*r((n-2)*.31));for(let z=c-2;z<c+3;z++)if(n<sp||z>=885)put(i*n,z)}}
for(let z=886;z<891;z++)for(let x=-2;x<3;x++)put(x,z);
for(let [x,z] of extra)put(x,z);
let todo=new Set(river),l=[];
while(todo.size>0){let q=[todo.values().next().value];todo.delete(q[0]);for(let k=0;k<q.length;k++)for(let n of [1,-1,1e3,-1e3])if(todo.delete(q[k]+n))q.push(q[k]+n);l.push(q.length)}
let pts=Array.from(river,un),ns=[[0,888],[center,876],[-center,876]].map(([x,z],i)=>pts.filter(([u,v])=>i?v===z&&Math.sign(u)===Math.sign(x):x===u));
let heights=Array.from({length:34},(_,k)=>[k+858,...pts.filter(([x,z])=>z===k+858&&x>0).map(([x])=>x).sort((a,b)=>a-b)]);return {pts,l,ns,heights}};

const footprint31 = (prog=z31trial)=>{let m=prog.split("    samples=((")[1].split("))\n    for ")[0],coords=JSON.parse("[["+m.replace(/\),\s*\(/g,"],[")+"]]");let lines=[];
function bound(z){if(z<819)return[-63,63];for(let k=0;k<coords.length-1;k++){let[c,a,b]=coords[k],[d,e,f]=coords[k+1];if(c<=z&&z<=d){let w=(z-c)/(d-c),t=Math.min(1,(958-z)/10);return [-Math.round(a+w*(e-a)+t*(1.5*Math.sin(z*.32)+Math.sin(z*.83))),Math.round(b+w*(f-b)+t*(Math.sin(z*.49)+1.5*Math.cos(z*.28)))]}}}
for(let z=819;z<=958;z++)lines.push([z,...bound(z)]);
let a=prog.split("def southland(b):")[1].split("def cuijiao(b):")[0];
let ellipses=Array.from(a.matchAll(/\((-?\d+),(\d+),(\d+),(\d+),(\d+)\)/g),m=>m.slice(1).map(Number)).filter(p=>p[1]>819&&Math.abs(p[0])<=80&&p[1]<959);
let missed=[],touch=[];for(let [x,z,rx,rz,h]of ellipses){let low=999;for(let j=-rz;j<=rz;j++)for(let i=-rx;i<=rx;i++){
 if((i/rx)**2+(j/rz)**2>1.12)continue;
 let [l,r]=bound(z+j);let d=Math.min(x+i-l,r-x-i);low=Math.min(low,d);if(d<0)missed.push([x+i,z+j,d]);
}if(low<3)touch.push([x,z,low])}
let ps=Array.from(a.split("for j,(u,v) in enumerate(")[1].matchAll(/\((-?\d+),(\d+)\)/g),m=>m.slice(1).map(Number)).filter(([x,z])=>z>=819);
for(let [x,z]of ps){let [l,r]=bound(z),d=Math.min(x-l,r-x);if(d<3)touch.push([x,z,d])}
return {lines,ellipses,ps,missed,touch}};

const twin31 = (terrain=sim31(),options={})=>{
const {A,key,xyz,get,put,fill,water,bank,foot,X,C,contours,rn}=terrain;
const {abs,cos,sin,max,min,ceil,floor,sqrt}=Math;
const G='grass_block',SIG=[-1,1],DARK='dark_oak_planks',WOOD='spruce_planks',LAC='mangrove_planks',WALL='white_terracotta',RED='stripped_mangrove_log',RAIL='dark_oak_fence',GLASS='white_stained_glass_pane',AIR='air',PD='polished_diorite',WH='smooth_stone',S='stone_bricks',PL='polished_andesite',T='deepslate_tiles',B='deepslate_tile',J='polished_blackstone_brick';
const SE=['south','west','north','east'],P=[],coords=[];
function frame(x,z,d=0){
 const [a,c]=[[1,0],[0,1],[-1,0],[0,-1]][d],point=(u,y,v)=>[x+u*a-v*c,y,z+v*a+u*c],s=(u,y,v,k)=>put(...point(u,y,v),k),f=(u,y,v,U,Y,V,k)=>fill(...point(u,y,v),...point(U,Y,V),k);
 let stairs=(wood,k=0,inv=false)=>wood+'_stairs[facing='+SE[(k+d+4)%4]+(inv?',half=top':'')+']';
 let beam=(m,j=0)=>m+'[axis='+((d+j)%2?'z':'x')+']';
 let panel=(u,y,v,w,name,base,front=0,h=1)=>{
  let n=(w-1)/2,l=(d+front)%4,face=SE[l];
  const di=[0,-1,0,1][l],dk=[1,0,-1,0][l],cx=point(u,y,v);
  for(let du=-n;du<=n;du++)for(let j=0;j<h;j++){
    let [A,Y,Z]=point(u+du,y-j,v);
    put(A,Y,Z,base);put(A+di,Y,Z+dk,AIR);
  }
  P.push({name,w,h,face,c:cx})
 };
 return {x,z,d,point,s,f,stairs,beam,panel}
}
function post(t,u,v,f,e,nan=false,up=false){t.s(u,f,v,up?DARK:PD);t.f(u,f+1,v,u,e-1,v,nan?"stripped_spruce_log":RED)}
function lit(t,u,y,v){t.s(u,y,v,'chain');t.s(u,y-1,v,'lantern[hanging=true]')}
function grid(t,cols,r,f,e,nan=false){let RED=nan?'stripped_spruce_log':'stripped_mangrove_log';
 for(let u of cols)t.f(u,e-1,-r,u,e-1,r,t.beam('dark_oak_log',1));
 for(let i of SIG){
 t.f(cols[0],e-1,i*r,cols.at(-1),e-1,i*r,t.beam(RED));
 for(let u of cols)t.s(u,e-1,i*(r+1),t.stairs('dark_oak',i>0?0:2,true));
 for(let j=1;j<cols.length;j++){let a=cols[j-1],b=cols[j],m=floor((a+b)/2);if(b-a>4){t.f(a+1,e-2,i*r,b-1,e-2,i*r,DARK);t.s(m,e-2,i*r,'chiseled_sandstone')}}
 }
 for(let v of [-r+2,0,r-2])t.f(cols[0]+1,e,v,cols.at(-1)-1,e,v,t.beam('dark_oak_log'));
 lit(t,0,e-1,0)
}
function facade(t,cols,v,f,e,door,nan=false,up=false){let LAC=nan?'spruce_planks':'mangrove_planks',grille=nan?'spruce_fence':'mangrove_fence';
 for(let j=1;j<cols.length;j++){let a=cols[j-1],b=cols[j];
 if(door.includes(j-1)){
 t.f(a+1,f,v,b-1,e-2,v,AIR);t.f(a+1,e-2,v,b-1,e-2,v,LAC);
 for(let k of [a+1,b-1]){t.f(k,f,v,k,e-2,v,LAC);t.f(k,f+2,v,k,e-4,v,grille)}
 t.f(a+2,e-3,v,b-2,e-3,v,grille);
 }else{
 t.f(a+1,f,v,b-1,f+1,v,up?DARK:'polished_basalt');t.f(a+1,f+2,v,b-1,e-2,v,GLASS);
 for(let y of [f+2,e-2])t.f(a+1,y,v,b-1,y,v,LAC);
 for(let u=a+2;u<b;u+=2)t.f(u,f+3,v,u,e-3,v,grille);
 if(e-f>=8)t.f(a+1,e-4,v,b-1,e-4,v,grille);
 }}
 for(let u of cols)post(t,u,v,f,e,nan,up)
}
function chair(t,u,f,v,side=0){t.s(u,f,v,t.stairs('dark_oak',side));for(let i of SIG)t.s(u+(!(side%2)?i:0),f,v+(side%2?i:0),'dark_oak_slab')}
function roof(t,base,U,V,cols,juan=false,over=2,nan=false){
 let width=U+over,deep=V+over,peak=juan?4:6,band=juan?3:4,cap=width-band;
 // 檐口向两侧放平，脊部陡起。前后坡有正脊，卷棚的顶部作连弧。
 for(let i of SIG){
 for(let u=-U;u<=U;u++){
 t.s(u,base,i*V,t.beam('stripped_dark_oak_log'));
 if(u%2==0)t.s(u,base,i*(V+1),t.stairs('spruce',i>0?0:2,true))
 }
 for(let v=-V;v<=V;v++){t.s(i*U,base,v,t.beam('dark_oak_log',1));if(v%2==0)t.s(i*(U+1),base,v,t.stairs('spruce',i<0?1:3,true))}
 for(let u of cols){
 for(let j of SIG){
 t.s(u+j,base-1,i*V,t.stairs('dark_oak',j<0?3:1,true));
 t.s(u+j,base,i*(V+1),t.beam(nan?'stripped_spruce_log':'stripped_mangrove_log',1));
 }
 t.s(u,base,i*(V+1),'warped_planks')
 }}
 for(let u=-U+1;u<U;u++)for(let v=-V+1;v<V;v++){
 if((u==0||abs(u)==min(6,U-2))&&(v==0||abs(v)==V-2))t.s(u,base,v,'ochre_froglight');
 else if(!cols.includes(u)&&abs(v)!=V-2&&v!=0)t.s(u,base,v,'spruce_planks')
 }
 let range=juan?[4,4,3,2,2,1,1,0]:[6,5,4,3,2,2,1,1,1,0,0];
 if(deep>10)range=[7,6,5,4,3,2,2,1,1,1,0,0],peak=7;if(juan&&deep==8)range=[4,4,3,2,2,1,1,0,0];if(deep<=4){range=[2,2,1,0,0];peak=2;band=2;cap=width-2}
 let h=(u,v)=>{
 let a=abs(u),b=abs(v),side=a-(width-deep);
 
 let dy=range[b]||0;
 if(a>cap)dy=min(dy,range[max(0,side)]??0);
 let ox=max(0,a-width+3),oz=max(0,b-deep+3);
 let horn=(ox+oz>=6)?2:(ox&&oz&&ox+oz>=4)?1:0;
 return base+1+dy+horn
 };
 for(let u=-width;u<=width;u++)for(let v=-deep;v<=deep;v++){
 let a=abs(u),b=abs(v),side=a-(width-deep),y=h(u,v);
 let edge=(a===width||b===deep),hip=(side===b&&side>=deep-band);
 let dir=side>b&&side>=deep-band?(u>0?1:3):(v>0?2:0),rise=!edge&&((side>b&&side>=deep-band)?h(u-Math.sign(u),v)>y:h(u,v-Math.sign(v))>y);
 let yy=y-1;
 if((a<=U&&b<=V)&&yy>base)t.f(u,base+1,v,u,yy,v,(a==cap&&b<band)?'white_terracotta':WOOD);
 if(a>U||b>V){
 let inU=a>U?u-Math.sign(u):u,inV=b>V?v-Math.sign(v):v;
 let foot=max(base+1,min(h(inU,inV),y));
 if(y>foot)t.f(u,foot,v,u,y-1,v,'dark_oak_planks');
 }
 t.s(u,y,v,rise&&!hip?t.stairs(B,dir):T);
 if(hip)t.s(u,y+1,v,B+'_slab');
 if(edge&&!hip&&((a==width?b:a)%2)==0)t.s(u,y+1,v,'polished_deepslate_slab')
 }
 let top=base+1+peak;
 if(!juan){
 t.f(-cap,top,0,cap,top,0,'polished_blackstone_bricks');t.f(-cap,top+1,0,cap,top+1,0,B+'_slab');
 for(let i of SIG){
 t.s(i*cap,top+1,0,'polished_deepslate');t.s(i*cap,top+2,0,t.stairs(B,i>0?3:1));
 t.s(i*(cap+1),top+1,0,B+'_slab[type=top]');
 for(let k of SIG)for(let n=1;n<=deep-band;n++){
 let v=k*n,hh=h(i*cap,v);
 t.s(i*cap,hh+1,v,n%3?'polished_deepslate_slab':T)
 }}
 }
 for(let i of SIG)for(let j of SIG){
 let u=i*width,v=j*deep,y=h(u,v);
 t.s(u,y+1,v,'polished_blackstone_brick_wall');t.s(u,y+2,v,t.stairs('polished_deepslate',i>0?3:1));
 t.s(u-i,y,v-j,'polished_deepslate_wall')
 }
}
{
 let t=frame(X,C),cols=[-10,-4,4,10],{s,f,stairs,beam,panel}=t;
 f(-10,87,-5,10,87,5,WOOD);
 for(let i of SIG){
 f(10*i,88,-5,10*i,95,5,WALL);facade(t,cols,5*i,88,96,[1]);
 for(let u of cols)post(t,u,8*i,88,96);
 for(let v of [-8,-5,0,5,8]){post(t,13*i,v,88,96);f(10*i,95,v,13*i,95,v,beam('dark_oak_log'))}
 f(13*i,88,-3,13*i,88,7,RAIL);f(13*i,95,-8,13*i,95,8,beam(RED,1));
 f(5*i,88,8,13*i,88,8,RAIL);f(13*i,88,-6,13*i,91,-4,AIR);
 f(11*i,87,-6,14*i,87,-4,WH);f(10*i,88,-8,12*i,91,-8,AIR);post(t,10*i,-8,88,96);
 f(10*i,95,6,13*i,95,6,beam(RED));lit(t,11*i,94,6);
 f(6*i,88,-3,8*i,88,-3,'dark_oak_slab[type=top]');s(7*i,89,-3,i>0?'potted_blue_orchid':'potted_bamboo');
 chair(t,6*i,88,1,2)
 }
 grid(t,[-13,...cols,13],8,88,96);roof(t,96,13,8,[-13,...cols,13]);
 for(let v of [-3,3]){f(-9,88,v,-9,92,v,RAIL);f(10,89,v,10,93,v,'dark_oak_log')}
 f(-9,93,-3,-9,93,3,beam('dark_oak_log',1));
 f(-10,89,-2,-10,93,2,'birch_planks');f(-10,90,-1,-10,92,1,'bamboo_mosaic');
 f(10,89,-2,10,93,2,'birch_planks');f(10,88,-3,10,88,3,beam('dark_oak_log',1));f(10,94,-3,10,94,3,beam('dark_oak_log',1));
 for(let v of [-2,2])f(10,89,v,10,93,v,'stripped_birch_log');
 f(10,90,-1,10,91,1,'smooth_sandstone');f(9,90,-1,9,91,1,AIR);
 panel(0,94,8,5,'翠交軒','polished_blackstone');
 panel(0,93,-5,5,'履信思順','blue_terracotta');
 P.push({name:'老少年',w:3,h:2,face:'west',c:[X+10,91,C]})
}
for(let i of SIG){
 let x=X+i*32,z=876,t=frame(x,z,i<0?3:1),{s,f,stairs,beam,panel}=t,cols=[-9,-3,3,9];
 f(-10,68,-6,10,68,6,S);f(-10,69,-6,10,69,6,WH);f(-9,69,-4,9,69,3,WOOD);
 for(let a of SIG){
 f(9*a,70,-5,9*a,77,5,WALL);f(9*a,72,-3,9*a,75,1,GLASS);f(9*a,74,-3,9*a,74,1,RAIL);
 f(5*a,70,-3,8*a,70,-2,DARK);f(5*a,71,-3,8*a,71,-2,'cyan_carpet');
 f(7*a,70,0,7*a,72,0,'bookshelf');s(7*a,73,0,'potted_fern')
 }
 facade(t,cols,-5,70,78,[]);facade(t,cols,2,70,78,[1]);for(let u of cols)post(t,u,5,70,78);
 grid(t,cols,5,70,78);roof(t,78,9,5,cols,true);
 f(-2,70,-3,2,70,-2,'dark_oak_slab[type=top]');s(-1,71,-3,'flower_pot');s(2,71,-3,'potted_bamboo');
 for(let a of SIG){f(3*a,70,6,9*a,70,6,RAIL);f(6*a,69,7,8*a,69,7,stairs('stone_brick',2))}
 f(-1,69,6,1,69,7,PD);panel(0,76,5,5,i<0?'浮玉':'素懷','blue_terracotta')
}
let cave=frame(X,881);cave.panel(0,77,0,5,'熙春洞',PD);

if(options.north!==false){
 const Z=742,A0=781,COL=[-19,-11,-4,4,11,19],LOU=[-16,-10,-4,4,10,16],NAN='stripped_spruce_log',TR='polished_andesite_slab',BLUE='light_blue_stained_glass_pane',dirs=[[0,1],[-1,0],[0,-1],[1,0]];
 const stone=terrain.st,range=(a,b,step=1)=>b===undefined?Array.from({length:a},(_,i)=>i):Array.from({length:max(0,ceil((b-a)/step))},(_,i)=>a+i*step),path=(b,...v)=>terrain.path(...v);
 const _Frame=(_,x,z,k)=>frame(x,z,({s:0,w:1,n:2,e:3})[k]);
 const _roof=(t,y,w,h,k,style,mat,room,cols)=>roof(t,y,(w-1)/2,(h-1)/2,cols,style=='juan',k,y<=82);
 const _panel=(_,x,y,z,text,face,base)=>frame(x,z).panel(0,y,0,5,text,base);
 function base(t,l,r,u,v,f,material=WH){
t.f(l,68,u,r,f-2,v,S);
t.f(l,f-1,u,r,f-1,v,material);
if(material!=WH){
for(var a of [l,r]){
t.f(a,f-1,u,a,f-1,v,WH);}
for(var b of [u,v]){
t.f(l,f-1,b,r,f-1,b,WH);}
}
}
function stair(t,u,v,top,h,dir,width,lower=69,edge=true){
var [x,z]=dirs[dir];
for(var n of range(h*2)){
var a=u+n*x;var c=v+n*z;
var y=top-1-floor((n+1)/2);
if(y>lower){
t.f(a-z*width,lower,c+x*width,a+z*width,y-1,c-x*width,S);}
t.f(a-z*width,y,c+x*width,a+z*width,y,c-x*width,(n%2==0?TR:PL));
if(edge){
for(var i of SIG){
var l=a+i*z*(width+1);var k=c-i*x*(width+1);
t.f(l,min(y,lower),k,l,y,k,PD);
if(n%2){
t.s(l,y+1,k,'polished_diorite_slab');}
}
}
}
}
function screen(t,u,f,v,w=3){
for(var i of SIG){
t.f(u,f,v+2*i,u,f+5,v+w*i,'lime_stained_glass_pane');
t.f(u,f,v+2*i,u,f+5,v+2*i,NAN);
t.f(u,f,v+w*i,u,f+5,v+w*i,NAN);
t.f(u,f+1,v+2*i,u,f+1,v+w*i,'spruce_fence');
}
t.f(u,f+5,v-w,u,f+5,v+w,t.beam(NAN,1));
t.f(u,f+4,v-1,u,f+4,v+1,'spruce_fence');
}
function zuo(t,u,f,v,m=0){
var [dx,dz]=dirs[m];
for(var i of range(-3,4)){
for(var j of [0,1,2]){
var a=u+i*dz+j*dx;var c=v-i*dx+j*dz;
t.s(a,f,c,DARK);
if(abs(i)<3){
t.s(a,f+1,c,'yellow_carpet');}
else{
t.s(a,f+1,c,'dark_oak_slab');}
}
t.f(u+i*dz,f+1,v-i*dx,u+i*dz,f+2,v-i*dx,'stripped_dark_oak_log');
if(abs(i)<3){
t.s(u+i*dz,f+3,v-i*dx,'chiseled_sandstone');}
}
t.s(u,f+4,v,'cut_sandstone_slab');
}
function tea(t,u,v,f){
for(var i of [-2,2]){
t.f(u+i,f,v,u+i,f+3,v,RAIL);}
for(var y of [f,f+2]){
t.f(u-1,y,v,u+1,y,v,'dark_oak_slab[type=top]');
for(var i of [-1,1]){
t.s(u+i,y+1,v,'flower_pot');}
}
t.f(u-2,f+4,v,u+2,f+4,v,'dark_oak_slab');
t.s(u,f+3,v,'potted_crimson_fungus');
t.s(u,f+1,v,'potted_brown_mushroom');
}
function outside(b){
var t=_Frame(b,X,Z,'s');
base(t,-5,5,-16,-10,74,PL);
for(var i of SIG){
base(t,i*4,i*20,-11,-9,74);
stair(t,6*i,-14,74,5,(i>0?3:1),2);
t.f(16*i,68,-18,21*i,68,-10,PL);
for(var u of range(6,16)){
var row=16-floor((u-6)/2);
t.s(u*i,58+row,-17,'diorite_wall');
t.s(u*i,57+row,-17,PD);
}
path(b,[[X+18*i,728],[X+18*i,720],[X+25*i,714],[X+25*i,710]],1);
for(var v of [-11,-10]){
t.f(6*i,74,v,19*i,74,v,'spruce_fence');}
}
for(var k of range(-6,7)){
var v=-17-Number(abs(k)>=4)-Number(abs(k)>=6);
t.f(k,68,v,k,73,-16,PD);
t.s(k,74,v,'diorite_wall');
if(k%3==0){
t.s(k,75,v,'polished_diorite_slab');}
}
base(t,-11,11,10,15,74);
for(var i of SIG){
t.f(11*i,74,10,11*i,74,15,RAIL);
t.f(5*i,74,15,11*i,74,15,RAIL);
t.f(12*i,74,10,19*i,74,10,RAIL);
for(var k of [5,8,11]){
t.s(k*i,74,15,DARK);
t.s(k*i,75,15,'dark_oak_slab');
}
for(var v of [10,12]){
t.s(11*i,74,v,DARK);
}
}
stair(t,0,16,74,2,0,3,72);
}
function ancillary(b){
for(var i of SIG){
var t=_Frame(b,X+i*26,Z-1,'s');
base(t,-7,7,-8,8,74);
t.f(-6,74,-7,6,80,7,WALL);
t.f(-5,74,-6,5,80,6,AIR);
t.f(-5,73,-6,5,73,6,WOOD);
for(var v of [-7,7]){
facade(t,[-6,0,6],v,74,81,(v>0?[0,1]:[]),true);}
for(var v of [-5,0,5]){
post(t,i*6,v,74,81,true);
}
t.f(i*6,76,-4,i*6,79,-1,BLUE);
t.f(i*6,76,1,i*6,79,4,GLASS);
t.f(-6*i,74,-3,-6*i,79,-1,AIR);
for(var v of [-4,0]){
t.f(-6*i,74,v,-6*i,79,v,NAN);}
grid(t,[-6,0,6],7,74,81,true);
_roof(t,81,13,15,1,'juan','gray','garden',[-6,0,6]);
if(i==1){
for(var d of SIG){
t.f(d*3,74,-3,d*3,78,-3,'bamboo_block');
t.f(d*3,74,3,d*3,78,3,'bamboo_block');
t.f(d*3,79,-3,d*3,79,3,'bamboo_planks');
t.f(-3,79,d*3,3,79,d*3,'bamboo_planks');
t.s(4,74,2*d,'bamboo_mosaic');
t.s(4,75,2*d,'potted_bamboo');
}
t.f(-2,74,-1,2,74,1,'green_carpet');
t.f(-1,74,-2,1,74,-2,'bamboo_slab');
}
else{
t.f(-5,74,-5,-5,79,5,DARK);
t.f(-4,75,-4,-4,79,4,AIR);
for(var v of [-5,5]){
t.f(-4,74,v,-4,79,v,NAN);
t.f(-3,74,v,-2,77,v,'bookshelf');
t.f(-3,78,v,-2,78,v,WOOD);
t.s(-3,79,v,'lantern');
}
t.f(-3,80,-6,-3,80,6,t.beam(NAN,1));
for(var v of [-3,0,3]){
t.s(-3,80,v,'ochre_froglight');
t.s(-3,79,v,'dark_oak_trapdoor[half=top]');
}
t.f(-4,74,-4,-4,74,4,'dark_oak_slab[type=top]');
t.f(1,74,-5,4,75,-5,DARK);
t.s(2,76,-5,'lectern[facing=south]');
t.s(4,76,-5,'spruce_slab');
t.f(1,74,4,4,74,4,'dark_oak_slab[type=top]');
t.s(1,75,4,'flower_pot');
t.s(3,75,4,'lectern[facing=north]');
}
}
}
function zelan(b){
var t=_Frame(b,X,Z,'s');
base(t,-20,20,-10,10,74);
t.f(-18,73,-5,18,73,5,WOOD);
for(var i of SIG){
t.f(19*i,74,-6,19*i,81,6,WALL);
t.f(19*i,74,-4,20*i,78,-2,AIR);
t.f(19*i,73,-4,20*i,73,-2,WOOD);
if(i==-1){
t.f(19*i,74,-4,20*i,78,-2,WALL);
t.f(20*i,74,-4,20*i,78,-2,NAN);
}
}
for(var v of [-6,6]){
facade(t,COL,v,74,82,[2],true);}
for(var i of SIG){
for(var u of COL){
post(t,u,9*i,74,82,true);
}
for(var u of [-15,15]){
lit(t,u,80,i*8);}
}
grid(t,COL,9,74,82,true);
_roof(t,82,39,19,2,'xie','gray','garden',COL);
for(var i of SIG){
screen(t,4*i,74,0,5);
t.f(i*3,74,4,i*3,79,4,'stripped_dark_oak_log');
t.s(i*2,78,4,RAIL);
t.s(i*2,79,4,DARK);
t.f(i,79,4,0,79,4,'dark_oak_fence');
t.f(i*3,80,4,0,80,4,'dark_oak_log[axis=x]');
}
for(var [h,k] of [1,2,2,2,1,0].entries()){
for(var a of range(-3,4)){
if(abs(a)>k || !k){
t.s(a,74+h,-4,abs(a)<=k+1?DARK:'spruce_fence');}
}
}
for(var i of SIG){
t.f(-11,74,3*i,-11,79,5*i,DARK);
t.f(-11,75,4*i,-11,78,4*i,'spruce_fence');
}
t.f(-11,79,-4,-11,79,4,t.beam('dark_oak_log',1));
t.s(-11,78,2,RAIL);t.s(-11,78,-2,RAIL);
zuo(t,-18,74,0,3);
for(var v of [-3,3]){
t.f(5,74,v,10,78,v,'lime_stained_glass_pane');
for(var a of [5,10]){
t.f(a,74,v,a,79,v,NAN);}
t.f(5,79,v,10,79,v,t.beam(NAN));
t.f(5,75,v,10,75,v,'spruce_fence');
}
for(var i of SIG){
t.f(11,74,3*i,11,79,5*i,NAN);
t.f(12,74,4*i,17,74,5*i,DARK);
t.f(13,75,4*i,16,75,5*i,'light_blue_carpet');
if(i>0){
t.f(13,74,3,16,74,3,DARK);
t.f(13,75,3,16,75,3,'light_blue_carpet');
}
for(var a of [12,17]){
t.f(a,75,4*i,a,77,4*i,RAIL);}
t.f(12,78,4*i,17,78,4*i,t.beam('dark_oak_log'));
t.s(12,75,5*i,'dark_oak_slab');
t.f(11,81,3*i,18,81,3*i,t.beam(NAN));
lit(t,14,80,3*i);
}
t.f(17,74,-3,20,78,-2,AIR);
t.f(18,74,-4,18,79,-4,NAN);
t.f(18,74,-1,18,79,-1,NAN);
t.f(18,79,-4,18,79,-1,t.beam(NAN,1));
tea(t,-8,4,74);
t.s(-8,74,3,'bamboo_mosaic');
t.s(-8,75,3,'flower_pot');
t.s(-7,74,3,'bamboo_slab');
t.f(-9,74,-5,-6,76,-5,'bookshelf');
t.f(-9,77,-5,-6,77,-5,'dark_oak_slab');
for(var u of [-14,8]){
t.f(u-1,74,-1,u+1,74,-1,'dark_oak_slab[type=top]');
t.s(u,75,-1,'flower_pot');
}
_panel(b,X,80,Z+9,'澤蘭堂','south',DARK);
outside(b);
}
function court(b){
var t=_Frame(b,X,Z,'s');
base(t,-26,26,10,32,72,'grass_block');
t.f(-20,71,16,20,71,20,'smooth_stone');
for(var i of SIG){
t.f(18*i,71,11,22*i,71,31,PL);
for(var v of [12,18,24,29]){
var x=24*i;
if(v!=29){
for(var k of [-2,2]){
base(t,x+k, x+k, v, v,74);
}
}
else{
t.f(x-2,72,v,x+2,73,v,DARK);
}
}
base(t,22*i,26*i,8,32,74,WOOD);
t.f(19*i,73,8,26*i,73,10,WOOD);
t.f(17*i,74,8,25*i,78,9,AIR);
post(t,19*i,9,74,82,true);
t.f(17*i,74,10,24*i,78,10,AIR);
for(var k of [22,26]){
var x=k*i;
t.f(x,74,11,x,74,31,'spruce_fence');
t.f(x,79,8,x,79,32,t.beam(NAN,1));
for(var v of [11,16,21,26,31]){
post(t,x,v,74,80,true);
t.f(22*i,79,v,26*i,79,v,t.beam(NAN));
}
if(k==22){
t.f(x,74,17,x,77,19,AIR);
for(var j of range(2)){
var a=x-i*(j+1);
t.f(a,72,17,a,73-j,19,PD);
t.f(a,73-j,17,a,73-j,19,t.stairs('polished_diorite',(i>0?3:1)));
}
}
}
for(var v of [13,23]){
lit(t,24*i,79,v);}
_roof(_Frame(b,X+24*i,Z+20,'e'),80,25,5,1,'juan','gray','garden',[-12,-6,0,6,12]);
var [l,h]=[12*i,24*i].sort((a,b)=>a-b);
base(t,l-2,h+2,29,33,74,WOOD);
for(var v of [29,33]){
t.f(l,74,v,h,74,v,'spruce_fence');
for(var x of range(l,h+1,6)){
post(t,x,v,74,80,true);}
t.f(l,79,v,h,79,v,t.beam(NAN));
}
_roof(_Frame(b,X+18*i,Z+31,'s'),80,17,5,1,'juan','gray','garden',[-8,0,8]);
t.f(23*i,74,29,25*i,78,29,AIR);
t.f(22*i,74,30,22*i,78,32,AIR);
t.f(27*i,69,10,27*i,78,33,WALL);
t.f(27*i,69,10,27*i,72,33,S);
t.f(14*i,69,34,27*i,78,34,WALL);
t.f(14*i,69,34,27*i,72,34,S);
t.f(27*i,79,10,27*i,79,34,'deepslate_tile_slab');
t.f(14*i,79,34,27*i,79,34,'deepslate_tile_slab');
t.f(13*i,74,31,16*i,78,34,AIR);
t.f(13*i,73,31,16*i,73,34,WOOD);
t.f(13*i,79,33,16*i,79,33,t.beam('dark_oak_log'));
for(var z of range(10,34)){
for(var x of range(28,33)){
var h=rn(3.7-(x-28)*.86+.98*cos((z+i*7)*.61)+.53*sin(x+z));
if(h>0){
t.f(x*i,69,z,x*i,68+h,z,stone(x,h,z));}
}
}
}
for(var x of range(-17,16)){
for(var v of range(22,30)){
var h=rn(4.2-(29-v)*.52-((x+1)/13)**2+sin(x*.75)*1.8+.67*sin(3*v+x*.8));
if(h<=0 || (x<-10 && v>26) || x>12){
continue;}
t.f(x,72,v,x,71+h,v,stone(x,h,v));
if(((x*7+v)%9+9)%9==2){
t.s(x,72+h,v,'andesite_slab');}
}
}
for(var [x,v] of [[-15,14],[-12,22],[15,22],[12,12],[-14,24],[13,11]]){
if(![undefined,AIR].includes(get(...t.point(x,72,v)))){
continue;}
t.s(x,72,v,'flowering_azalea_leaves[persistent=true]');
t.s(x,73,v,'azalea_leaves[persistent=true]');
}
}
function upstairs(t){
for(var k of range(3)){
var a=-12-k;
t.f(a,74,2,a,74+k,3,WOOD);
t.f(a,74+k,2,a,74+k,3,t.stairs('spruce',1));
}
t.f(-15,74,2,-15,76,3,WOOD);
for(var k of range(5)){
var v=1-k;
t.f(-15,76+k,v,-14,76+k,v,t.stairs('dark_oak',0,true));
t.f(-15,77+k,v,-14,77+k,v,t.stairs('spruce',2));
t.f(-15,78+k,v,-14,80+k,v,AIR);
}
t.f(-15,82,1,-14,82,1,RAIL);
t.f(-13,82,-3,-13,82,1,RAIL);
t.f(-15,82,-4,-12,85,-4,AIR);
for(var k of range(8)){
var a=11-k;
if(k){
t.f(a,73+k,-8,a,73+k,-7,t.stairs('dark_oak',3,true));}
t.f(a,74+k,-8,a,74+k,-7,t.stairs('spruce',1));
t.f(a,75+k,-8,a,77+k,-7,AIR);
t.s(a,75+k,-9,RAIL);
t.s(a,74+k,-9,DARK);
t.s(a,73+k,-9,t.stairs('dark_oak',3,true));
if(k%3==0){
t.f(a,74,-9,a,74+k,-9,NAN);}
}
t.f(3,82,-8,3,85,-7,AIR);
t.f(8,82,-8,8,82,-7,RAIL);
t.f(2,82,-8,2,85,-4,AIR);
t.f(12,74,-8,15,78,-7,AIR);
t.f(12,73,-8,15,73,-7,WOOD);
}
function aishan(b){
var t=_Frame(b,X,A0,'s');
base(t,-17,17,-9,8,74,PL);
for(var f of [74,82]){
var e=f+8;
var up=f>74;
t.f(-16,f-1,-9,16,f-1,7,WOOD);
for(var i of SIG){
t.f(i*16,f,-5,i*16,e-1,5,WALL);
t.f(i*16,f+2,-3,i*16,f+5,3,GLASS);
t.f(i*16,f+4,-3,i*16,f+4,3,RAIL);
facade(t,LOU,5*i,f,e,i==1?[2]:(up?[0,2]:[0,4]),false,up);
var v=i>0?7:-9;
for(var u of LOU){
post(t,u,v,f,e,false,up);}
if(up){
t.f(-15,f,v,15,f,v,'mangrove_fence');
for(var u of LOU){
t.s(u,f,v,DARK);}
}
for(var u of [-13,13]){
lit(t,u,e-1,4*i);}
}
grid(t,LOU,7,f,e);
t.f(-16,e-1,-9,16,e-1,-9,t.beam('dark_oak_log'));
for(var u of LOU){
t.f(u,e-1,-9,u,e-1,-7,t.beam('dark_oak_log',1));}
t.f(4,f,-2,4,e-2,-1,LAC);
t.f(4,f,3,4,e-2,4,LAC);
t.f(4,e-2,-4,4,e-2,4,t.beam('dark_oak_log',1));
for(var v of [-3,3]){
t.f(6,f,v,9,f,v,'dark_oak_slab[type=top]');
t.s(8,f+1,v,'flower_pot');
}
if(up){
for(var i of SIG){
chair(t,0,f,i*2,(i<0?0:2));
t.f(-8,f,i*3,-6,f+1,i*3,'bookshelf');
}
t.f(-2,f,0,2,f,0,'dark_oak_slab[type=top]');
t.s(1,f+1,0,'potted_azalea_bush');
}
else{
zuo(t,0,f,-4,0);
t.f(-16,f,-6,-16,e-2,-5,WALL);
t.f(-16,f,-9,-13,f+4,-7,AIR);
t.f(13,f,-9,15,f+4,-9,AIR);
t.f(-15,f,-4,-11,f+4,-4,AIR);
}
}
_roof(_Frame(b,X,A0-1,'s'),90,33,17,2,'xie','gray','garden',LOU);
stair(t,0,9,74,5,0,3);
for(var i of SIG){
t.f(5*i,74,8,16*i,74,8,RAIL);
for(var a of [5,10,16]){
t.s(a*i,74,8,DARK);t.s(a*i,75,8,'dark_oak_slab');
}
t.f(16*i,80,-5,17*i,80,5,t.stairs('dark_oak',(i>0?1:3),true));
}
for(var k of [7,8]){
t.f(-17,81,k,17,81,k,'polished_deepslate_slab[type=top]');}
upstairs(t);
_panel(b,X,87,A0+7,'愛山樓','south','black_terracotta');
}
 fill(4176,68,724,4248,68,800,G);
 path(null,[[X,793],[X,801]],2);
 ancillary(null);zelan(null);court(null);aishan(null)
}

for(let [k,v]of A)if(v==='chain'&&(!A.get(k+1)||A.get(k+1)==AIR)){
 let [x,y,z]=xyz(k);
 let high=1;
 while(high<6&&(!A.get(k+high)||A.get(k+high)==AIR))high++;
 fill(x,y+1,z,x,y+high-1,z,(z<752?'stripped_spruce_log':'dark_oak_log'))
}
if(options.north!==false){
 // 山间两道小路接向楼前，北曲阶延至台外。试验世界的四周从真景裁断。
 terrain.path([[4135,800],[4168,801],[4181,800],[4191,795],[4197,795],[4203,800],[4212,801]],2);
 terrain.path([[4212,801],[4226,798],[4240,798],[4252,804],[4264,809],[4281,805]],1);
 for(let [x,z,rx,rz,h]of [[4170,788,4,5,5],[4180,790,3,3,3],[4238,806,3,3,7],[4242,804,2,3,4],[4280,795,6,6,8],[4161,811,3,2,3],[4155,810,4,4,6],[4147,791,4,4,5]])
    terrain.rock(x,z,rx,rz,h,x+z);
}
const seedpoints=Array.from(z31trial.split("def south(g):")[1].split("pine(b,x,z,7*j")[0].split('for j,(x,z)')[1].matchAll(/\((\d+),(\d+)\)/g),m=>m.slice(1).map(Number));
let treelist=[...foot.ps.map(([u,z])=>[X+u,z]),[X-42,817],...seedpoints];
if(options.north!==false)treelist.push([4171,740],[4183,719],[4254,730],[4258,758],[4179,804],[4168,779],[4171,815],[4264,774],[4274,792],[4251,782],[4250,712],[4151,759],[4156,727],[4284,739],[4160,766],[4273,765],[4161,742],[4146,782],[4264,724],[4163,704],[4271,718]);
const free=v=>!v||v===AIR||v==='grass'||v==='fern'||v.includes('leaves[');
let nseed=33122,rand=()=>((nseed=(Math.imul(nseed,1664525)+1013904223)>>>0)/4294967296);
function pine(x,z,j){
 let y=68;while(!free(get(x,y+1,z)))y++;
 if(y>79||get(x,65,z)=='water')return;
 let tall=j%5==2,md=tall?13:9,h=md+floor(rand()*6),a=rand()*6.28;
 for(let k=1;k<h;k++)if(!free(get(x,y+k,z)))return;
 put(x,y,z,'podzol');let log=tall?'spruce_log':'dark_oak_log',leaf=(j%4!==1?'spruce':'oak')+'_leaves[distance=2,persistent=true]';
 let top=[x,z],clouds=[];
 for(let i=1;i<=h;i++){
 let [u,v]=top;
 if(!tall&&i>4&&(i==6||i==9||i==11)){
 top=[u+Math.round(cos(a)),v+Math.round(sin(a))];a+=.36
 }
 for(let [m,n]of [[u,v],[u,top[1]],top])if(free(get(m,y+i,n)))put(m,y+i,n,log)
 if(i>=4&&i<h-1&&rand()<.89){
 let r=i*2.44+j,dx=cos(r),dz=sin(r),len=rn(1+rand()*2.6+(h-i)*.12),l=u,k=v;
 for(let t=1;t<=len;t++){
 let mx=rn(u+dx*t),mz=rn(v+dz*t),axis=abs(dx)>abs(dz)?'x':'z';
 if(!free(get(mx,y+i,mz)))break;
 if(free(get(mx,y+i,k)))put(mx,y+i,k,log+'[axis=x]');
 put(mx,y+i,mz,log+'[axis='+axis+']');l=mx;k=mz
 }
 clouds.push([l,y+i,k,2+floor(rand()*2),1+floor(rand()*1.6)])
 }
 }
 clouds.push([top[0],y+h,top[1],3,2]);
 for(let [u,v,w,r,d]of clouds)for(let du=-r;du<=r;du++)for(let dz=-r;dz<=r;dz++)for(let dy=-1;dy<=d;dy++){
 let m=du*du/(r*r)+dz*dz/(r*r)+((dy-.4)/d)**2;
 if(m>.81+.33*rand())continue;
 let p=u+du,q=v+dy,l=w+dz;
 if(free(get(p,q,l)))put(p,q,l,leaf)
 }
 coords.push([x,y,z])
}
if(options.trees!==false)treelist.forEach(([x,z],i)=>pine(x,z,i));

let line=new Map(foot.lines.map(([z,l,r])=>[z,[X+l,X+r]]));
let ground=(x,z)=>{
 if(z>=819){let b=line.get(z);return b&&x>=b[0]&&x<=b[1]?68:65}
 if(z<691)return 65;
 let z0=Math.max(0,(700-z)*2),w=z<710?max(0,Math.sqrt(max(0,1-((z-710)/20)**2))):1;
 let w0=z>=804?min(1,(819-z)/15):1;
 let l=65+rn((16+4*cos(z*.12)+3*sin(z*.34))*w0),r=68+rn((12+4*cos(z*.09)+3*sin(z*.29))*w0);
 return x>=X-rn(w*l)&&x<=X+rn(w*r)?68:65
};
for(let [k,v]of A){
 if(v==AIR||v=='water'||v.includes('leaves')||k%256!==68)continue;
 let [x,y,z]=xyz(k);if(ground(x,z)==65&&get(x,65,z)!=='water')throw Error('unbacked '+[x,y,z,v])
}
let surface=(x,y,z)=>{
 let explicit=get(x,y,z);if(explicit!==undefined)return explicit;
 if(y>68)return AIR;
 if(y<-64)return AIR;
 if(y==-64)return 'bedrock';
 if(y<59)return 'stone';
 let g=ground(x,z);
 if(get(x,65,z)==='water'||g==65){if(y>65)return AIR;if(y>62)return 'water';if(y===62)return ((x*1031+z*4427)%6<3?'clay':'gravel');return 'stone'}
 if(y<67)return 'dirt';
 if(y==67)return 'dirt';
 return G
};
if(options.plants!==false){
 for(let z=695;z<=958;z++)for(let x=X-84;x<=X+84;x++){
 if(get(x,69,z)!==undefined||surface(x,68,z)!==G)continue;
 if(abs(x-X)<35&&z<=888&&z>=718)continue;
 let wet=Math.min(...[[-1,0],[1,0],[0,-1],[0,1]].map(([u,v])=>ground(x+u,z+v)));
 let m=rand();
 if(wet<68){if(m<.19)put(x,68,z,'gravel');else if(m<.41)put(x,68,z,'mossy_cobblestone');else if(m<.61)put(x,69,z,'fern')}
 else if(m<.008)put(x,69,z,'azure_bluet');else if(m<.013)put(x,69,z,'blue_orchid');else if(m<.052)put(x,69,z,'fern')
 }
}
terrain.ground=ground;terrain.surface=surface;
return {...terrain,P,frame,post,lit,grid,facade,chair,roof,coords}};

const routeV31 = [["过桥穿洞",[[4212,69,898],[4212,69,879],[4212,69,800],[4212,74,781]],[4205,775,4219,901]],["西桥",[[4180,70,876],[4194,70,876],[4194,76,868],[4196,76,868],[4196,82,861],[4195,82,861],[4195,88,854],[4200,88,854],[4212,88,859],[4212,88,868]],[4178,848,4217,883]],["东桥",[[4244,70,876],[4230,70,876],[4230,76,868],[4228,76,868],[4228,82,861],[4229,82,861],[4229,88,854],[4224,88,854],[4212,88,859],[4212,88,868]],[4208,848,4249,883]],["登北岭",[[4212,69,800],[4195,69,827],[4195,75,835],[4197,75,835],[4197,82,843],[4201,82,843],[4201,88,851],[4212,88,859],[4223,88,851],[4223,82,843],[4227,82,843],[4227,75,835],[4229,75,835],[4229,69,827]],[4190,796,4233,865]],["穿山出桥",[[4180,70,876],[4192,69,870],[4212,69,865],[4232,69,870],[4244,70,876]],[4178,858,4246,882]],["两梯",[[4212,74,781],[4201,74,783],[4197,77,783],[4197,82,777],[4214,82,777],[4214,82,773],[4226,74,773]],[4192,769,4232,788]],["东廊",[[4226,74,773],[4236,74,771],[4236,74,753],[4212,74,756]],[4208,744,4241,779]],["穿堂",[[4212,72,763],[4212,74,728],[4194,69,728],[4187,69,710]],[4180,706,4218,768]],["西耳至东室",[[4189,74,741],[4191,74,750],[4212,74,750],[4212,74,742],[4226,74,742],[4238,74.0625,741]],[4175,730,4250,757]],["西廊",[[4212,74,781],[4198,74,773],[4188,74,771],[4188,74,753],[4189,74,741]],[4176,730,4216,788]],["西座",[[4212,74,756],[4212,74,742],[4199,74,742]],[4191,737,4218,760]],["东阶",[[4212,74,728],[4230,69,728],[4237,69,710]],[4207,706,4246,737]],["南岸",[[4212,69,951],[4209,69,925],[4212,69,898]],[4197,893,4235,953]]];

const rockCheck31 = (o=sim31())=>{
 let {A,key,xyz,water,bank,foot,X,C,contours}=o;
 const pass=t=>!t||['fern','grass','air','water'].includes(t);
 let steps=[1,-1,256,-256,262144,-262144],solid=new Set(),traces=[],over=[],wetErr=[],rafts=[];
 for(let [u,z] of water.pts){let k=key(X+u,65,z);
  if(![k,k-1,k-2].every(i=>A.get(i)==='water'))wetErr.push(xyz(k));
  if(A.get(k+2)!=='air'||A.get(k+1)!=='air')rafts.push(xyz(k));
 }
 for(let [k,v]of A){if(pass(v))continue;solid.add(k);let [x,y,z]=xyz(k);
 if(z>=819&&!bank.has(key(x,68,z)))over.push([x,y,z,v]);
 }
 let groups=[];while(solid.size){let p=solid.values().next().value;solid.delete(p);let t=[p],low=p%256;for(let i=0;i<t.length;i++)for(let k of steps)if(solid.delete(t[i]+k)){t.push(t[i]+k);low=Math.min(low,(t[i]+k)%256)}if(low>68&&!t.some(j=>{let [x,y,z]=xyz(j);return y==69&&o.surface&&!pass(o.surface(x,68,z))}))groups.push(t.map(k=>[...xyz(k),A.get(k)]))}
 let tenuous=[];for(let [k,v]of A)if(!pass(v)&&['moss_carpet','azalea','flowering_azalea'].includes(v)&&pass(A.get(k-1)))tenuous.push([...xyz(k),v]);
 return {over:over.slice(0,8),wetErr,rafts,groups,tenuous,count:groups.flat().length}
};

const walkV31 = (data, points=[],enabled=true)=>{
 const {surface,X,C,xyz,A,key}=data,{abs,min,max,floor,round,ceil}=Math;
 let cache=new Map(),prefix=t=>t.split('[')[0],states=0;
 function shapes(x,z){
 let k=x*2048+z;if(cache.has(k))return cache.get(k);let out=[];
 let box=(y,h=1,u=0,v=0,a=1,c=1)=>out.push([y,y+h,x+u,z+v,x+a,z+c]);
 for(let y=65;y<=109;y++){
 let t=surface(x,y,z),s=prefix(t);
 if(['air','water','fern','grass','blue_orchid','azure_bluet'].includes(s))continue;
 if(s.endsWith('_slab'))box(y+(t.includes('top')?.5:0),.5);
 else if(s.endsWith('_stairs')){
 let top=t.includes('half=top')?1:0;box(y+top*.5,.5);
 let u=t.includes('east')?.5:0,a=t.includes('west')?.5:1,v=t.includes('south')?.5:0,c=t.includes('north')?.5:1;
 box(y+(1-top)*.5,.5,u,v,a,c)
 }else if(s.endsWith('_fence')||s.endsWith('_wall'))box(y,1.5);
 else if(s.endsWith('_carpet'))box(y,1/16);
 else if(s.endsWith('_trapdoor'))box(y+(t.includes('top')?.8125:0),.1875);
 else if(s.startsWith('potted_')||s=='flower_pot')box(y,.375,.3125,.3125,.6875,.6875);
 else if(s=='chain')box(y,1,.425,.425,.575,.575);
 else box(y)
 }cache.set(k,out);return out
 }
 let query=(x,z,y)=>{
 let l=x-.300001,r=x+.300001,a=z-.300001,c=z+.300001,low=-10,high=201;
 for(let bx=floor(l);bx<=floor(r);bx++)for(let bz=floor(a);bz<=floor(c);bz++){
 let o=shapes(bx,bz);
 for(let p of o){
 if(p[2]>=r||p[3]>=c||p[4]<=l||p[5]<=a)continue;
 if(p[1]<=y+.600001)low=max(low,p[1]);else high=min(high,p[0])
 }}
 if(high-low<1.800001||y-low>.600001)return null;
 return low
 };
 let trans=new Map();
 function step(p,dx,dz){
 let [x,y,z]=p;if(query(x+.5,z+.5,y)!==y)return null;
 let k=((x*2048+z)*2048+y*16)*5+(dx?dx<0?0:1:dz<0?2:3);if(trans.has(k))return trans.get(k);
 let h=y;
 for(let j=1;j<=16;j++){let a=x+.5+dx*j/16,b=z+.5+dz*j/16,n=query(a,b,h);
 if(n===null){trans.set(k,null);return null}h=n}
 let r=[x+dx,h,z+dz];trans.set(k,r);return r
 }
 function route(from,to,limits,only=true){
 let [l,a,r,c]=limits;
 if(query(from[0]+.5,from[2]+.5,from[1])!==from[1]||query(to[0]+.5,to[2]+.5,to[1])!==to[1])return [false,'end',from,to];
 let mark=v=>v.join(','),trail=[from],back=[-1],seen=new Set([mark(from)]);
 for(let k=0;k<trail.length;k++){
 let p=trail[k];if(mark(p)==mark(to)){
 let path=[];for(let j=k;j!=-1;j=back[j])path.push(trail[j]);
 let before=path.reverse();return [true,before]
 }
 for(let [u,v]of [[1,0],[-1,0],[0,1],[0,-1]]){
 if(p[0]+u<l||p[0]+u>r||p[2]+v<a||p[2]+v>c)continue;
 let next=step(p,u,v);if(!next||seen.has(mark(next)))continue;
 if(only){let prev=step(next,-u,-v);if(!prev||prev[1]!==p[1])continue}
 seen.add(mark(next));trail.push(next);back.push(k)
 }}
 return [false,seen.size,from,to]
 }
 let res=[],total=0,pathSet={};
 for(let [name,stops,limits]of points){
 let path=[stops[0]],g=null;
 for(let i=1;i<stops.length;i++){
 let r=route(stops[i-1],stops[i],limits);
 if(!r[0]){g=r.slice(1);break}
 path.push(...r[1].slice(1))
 }
 if(!g)total+=path.length-1;
 if(!g)pathSet[name]=path;
 res.push([name,g?g:path.length-1])
 }
 return {res,total,pathSet,query,step,route,cache,trials:trans.size}
};

const iso31 = (o={})=>{
 const {cos,sin,abs,max,min,floor,ceil,round,sqrt}=Math,R=Math.PI/180,w=o.w||1050,h=o.h||630,sc=o.s||4.2,cx=o.x||4212,cy=o.y||74,cz=o.z||831,rad=o.r||168;
 let t=o.data||twin31(),{A,get,xyz,ground,surface,X,C}=t;
 let a=(o.az??-29)*R,l=cos(a),r=sin(a),b=(o.el||33)*R,u=sin(b),v=cos(b);
 let rgb=rgb31, D=new Float32Array(w*h).fill(-5000), img=new Uint8ClampedArray(w*h*3),bg=o.bg||[226,230,218];
 for(let k=0;k<img.length;k+=3){img[k]=bg[0];img[k+1]=bg[1];img[k+2]=bg[2]}
 let right=r>=0?1:-1,front=l>=0?1:-1,material=new Map();
 let points=[];
 for(let [k,f] of A){
 if(f==='air'||f==='water')continue;
 let [x,y,z]=xyz(k);if(abs(x-cx)>rad||abs(z-cz)>rad||y>(o.cut??130))continue;
 points.push([x,y,z,f])
 }
 if(o.land!==false){
 for(let z=floor(cz-rad);z<=ceil(cz+rad);z++)for(let x=floor(cx-rad);x<=ceil(cx+rad);x++){
 let g=surface(x,65,z)==='water'?65:68;
 if(g==65)points.push([x,65,z,'water']);else{
 if(!get(x,68,z))points.push([x,68,z,'grass_block']);
 if(surface(x+right,65,z)==='water'||surface(x,65,z+front)==='water'){
 points.push([x,67,z,'dirt']);points.push([x,66,z,'dirt'])
 }}
 }}
 const shade=(x,y,z)=>((Math.imul(x,1377127)^Math.imul(z,67911)^Math.imul(y,78553))&255)/255;
 const axes=[[l*sc,r*u*sc,r*v],[-r*sc,l*u*sc,l*v],[0,-v*sc,u]];
 function pane(x,y,d,p,q,c,f){
 let [u,v,z]=p,[s,t,k]=q,Dn=u*t-v*s;if(abs(Dn)<.001)return;
 let x0=max(0,ceil(x+min(0,u)+min(0,s))),x1=min(w-1,floor(x+max(0,u)+max(0,s)));
 let y0=max(0,ceil(y+min(0,v)+min(0,t))),y1=min(h-1,floor(y+max(0,v)+max(0,t)));
 let ix=t/Dn,iy=-s/Dn,kx=-v/Dn,ky=u/Dn,
  red=c[0]*f,green=c[1]*f,blue=c[2]*f;
 for(let j=y0;j<=y1;j++){
 let a=(x0-x)*ix+(j-y)*iy,b=(x0-x)*kx+(j-y)*ky;
 for(let i=x0;i<=x1;i++,a+=ix,b+=kx){
 if(a<-.001||b<-.001||a>1.001||b>1.001)continue;
 let m=j*w+i,tz=d+z*a+k*b;if(tz+1e-6<D[m])continue;
 D[m]=tz;
 let edge=min(a,1-a,b,1-b)<.035?.94:1,fog=min(.38,max(0,-tz-14)*.0017);
 img[m*3]=red*edge*(1-fog)+bg[0]*fog;img[m*3+1]=green*edge*(1-fog)+bg[1]*fog;img[m*3+2]=blue*edge*(1-fog)+bg[2]*fog
 }}
 }
 let scale=(a,n)=>a.map(k=>k*n);
 function box(x,y,z,W,H,T,c,k){
 let dx=x-cx,dz=z-cz,P=dx*r+dz*l;
 let X=w*.5+(dx*l-dz*r)*sc,Y=h*.5+(P*u-(y-cy)*v)*sc,Z=P*v+(y-cy)*u;
 if(X< -sc*2||X>w+sc*2||Y< -sc*2||Y>h+sc*2)return;
 let xx=W==1?axes[0]:scale(axes[0],W),zz=T==1?axes[1]:scale(axes[1],T),yy=H==1?axes[2]:scale(axes[2],H);
 pane(X+yy[0],Y+yy[1],Z+yy[2],xx,zz,c,1.16*k);
 let i=right>0?1:0,j=front>0?1:0;
 pane(X+i*xx[0],Y+i*xx[1],Z+i*xx[2],zz,yy,c,(right>0?.69:.9)*k);
 pane(X+j*zz[0],Y+j*zz[1],Z+j*zz[2],xx,yy,c,(front>0?.94:.8)*k);
 }
 let cache=new Map();
 function parse(t){if(cache.has(t))return cache.get(t);let c=rgb(t),v=[c>>16&255,c>>8&255,c&255];cache.set(t,v);return v}
 let occupy=(x,y,z)=>{if(y>(o.cut??130))return false;let s=get(x,y,z);return s&&s!='air'&&!s.includes('water')&&!s.includes('fern')};
 for(let [x,y,z,f]of points){
 if(occupy(x,y+1,z)&&occupy(x+right,y,z)&&occupy(x,y,z+front)&&y>68)continue;
 let c=parse(f),m=.922+shade(x,y,z)*.156;
 if(o.shadow!==false&&f!='water'){
 for(let h=1;h<=18;h++){let a=x-floor(.65*h+.5),b=z+floor(.5*h+.5);if(occupy(a,y+h,b)){m*=h<4?.66:.79;break}}
 }
 let H=1,dx=0,dz=0,dy=0,W=1,U=1;
 if(f.includes('_slab')||f.includes('trapdoor')){H=.5;dy=f.includes('top')?.5:0}
 else if(f.includes('carpet'))H=.08;
 else if(f.includes('stairs')){let inv=f.includes('half=top'),north=f.includes('north'),east=f.includes('east'),south=f.includes('south');let xw=north||south;box(x+(east?.5:0),y+(inv?0:.5),z+(south?.5:0),xw?1:.5,.5,xw?.5:1,c,m);H=.5;dy=inv?.5:0}
 else if(f.includes('_fence')||f.includes('wall')||f=='chain'||f.includes('lantern')){
 let wt=f.includes('wall')?.61:(f=='chain'?.13:.36);W=U=wt;dx=dz=(1-wt)/2;
 if(f.includes('fence')){
 let xN=occupy(x+1,y,z),zN=occupy(x,y,z+1);
 for(let up of [.37,.77]){if(xN)box(x+.5,y+up,z+.42,1,.15,.16,c,m);if(zN)box(x+.42,y+up,z+.5,.16,.15,1,c,m)}
 }}
 else if(f.includes('fern')||f.includes('bluet')||f.includes('orchid')){W=U=.45;dx=dz=.28;H=.56}
 box(x+dx,y+dy,z+dz,W,H,U,c,m)
 }
 let blob=bytes31().png(w,h,img);
 return 'data:image/png;base64,'+blob.toBase64()
};

const rgb31 = (v)=>{
 let t=v.split('[')[0];
 if(t=='air')return 0;
 if(t=='water')return 0x43878b;
 if(t=='grass_block')return 0x899b54;
 if(t=='dirt'||t=='podzol')return 0x856843;
 if(t.indexOf('spruce_leav')==0)return 0x315F45;
 if(t.includes('leaves'))return 0x496931;
 if(/fern|blue_orchid|azalea|azure_bluet|green_carpet/.test(t))return 0x629345;
 if(t.includes('moss'))return 0x697646;
 if(t.includes('mangrove'))return t.includes('log')?0xa74431:0x8A3625;
 if(/blackstone|deepslate|black_terra/.test(t))return t.includes('slab')?0x585759:t.includes('polished')?0x555658:0x44474b;
 if(t.includes('birch')||t.includes('sandstone'))return 0xdbc897;
 if(t.includes('blue_terracotta'))return 0x2b4856;
 if(t.includes('white_terracotta'))return 0xe2d4b4;
 if(/glass/.test(t))return 0xcabda8;
 if(/polished_basalt/.test(t))return 0x595959;
 if(t.startsWith('stripped_spruce_log'))return 0x98623d;
 if(t.includes('spruce'))return t.includes("log")?0x543222:0xA27546;
 if(t.includes('dark_oak'))return t.includes("log")?0x513827:0x6F4329;
 if(t.includes('warped'))return 0x176960;
 if(t.includes('diorite')||t=='smooth_stone')return 0xc8c4b5;
 if(t.includes('bamboo'))return 0xAF9848;
 if(t.includes('lantern')||t.includes('froglight')||t.includes('yellow'))return 0xffbd4e;
 if(t.includes('carpet'))return 0x6a9da8;
 if(t.includes('tuff'))return 0x64695d;
 if(t=='stone')return 0x777974;
 if(t=='andesite')return 0x86867f;
 if(t=='cobblestone')return 0x6d6c63;
 if(t.includes('brick')||t.includes('polished_andesite'))return 0x999b91;
 return 0x928e83
};

const mapRaster31 = (w=640,h=128)=>{
 const {round,floor,max,min,abs,cos,sin,sqrt,ceil,hypot}=Math;
 let A=new Uint8Array(w*h).fill(119),C=[0,0x7fb238,0xf7e9a3,0xc7c7c7,0xff0000,0xa0a0ff,0xa7a7a7,0x007c00,0xffffff,0xa4a8b8,0x976d4d,0x707070,0x4040ff,0x8f7748,0xfffcf5,0xd87f33,0xb24cd8,0x6699d8,0xe5e533,0x7fcc19,0xf27fa5,0x4c4c4c,0x999999,0x4c7f99,0x7f3fb2,0x334cb2,0x664c33,0x667f33,0x993333,0x191919,0xfaee4d,0x5cdbd5,0x4a80ff,0x00d93a,0x815631,0x700200,0xd1b1a1,0x9f5224,0x95576c,0x706c8a,0xba8524,0x677535,0xa04d4e,0x392923,0x876b62,0x575c5c,0x7a4958,0x4c3e5c,0x4c3223,0x4c522a,0x8e3c2e,0x251610,0xbd3031];
 let pal=Array.from({length:C.length*4},(_,k)=>[16,8,0].map(i=>(C[k>>2]>>i&255)*[180,220,255,135][k&3]/255|0));
 let set=(x,y,c)=>{x=round(x);y=round(y);if(x>=0&&x<w&&y>=0&&y<h)A[x+y*w]=c};
 function rect(x,y,l,d,c){for(let v=y;v<y+d;v++)for(let u=x;u<x+l;u++)set(u,v,c)}
 function oval(x,y,rx,ry,c,skew=0){
 for(let i=ceil(y-ry);i<=y+ry;i++){
 let r=rx*sqrt(max(0,1-((i-y)/ry)**2));
 for(let j=ceil(x-r+(i-y)*skew);j<=x+r+(i-y)*skew;j++)set(j,i,typeof c=='function'?c(j,i):c)
 }}
 function stroke(x,y,a,b,width,c){
 let n=max(1,ceil(hypot(x-a,y-b)*1.15));for(let i=0;i<=n;i++){let s=i/n,r=typeof width=='function'?width(s):width;
 let u=x*(1-s)+a*s,v=y*(1-s)+b*s;if(r<.66)set(u,v,c);else oval(u,v,r,r*.93,c,-.2)
 }}
 function outline(x,y,l,d,c){rect(x,y,l,1,c);rect(x,y,1,d,c);rect(x+l-1,y,1,d,c);rect(x,y+d-1,l,1,c)}
 let rgb=()=>{let a=new Uint8Array(w*h*3);for(let j=0;j<A.length;j++){if(!pal[A[j]])throw Error('bad color '+A[j]);a.set(pal[A[j]],j*3)}return a};
 let pic=()=>'data:image/png;base64,'+bytes31().png(w,h,rgb()).toBase64();
 let seed=875076,rand=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
 return {w,h,A,set,rect,oval,stroke,outline,rgb,pic,rand,pal}
};

const ink31 = {"翠":"2 2 9 1.6 8.6 7.7 7 7/3 3 5 4/2 6.6 7 4.8/11 2 17.8 1.5 17.7 7.5 16 7/12 3 14 4/11 6.6 16.4 4.6/9 8 10.4 9.1/3 10.2 17.2 9.5/7 10.4 5.5 12.8 3 14.3/6 11.7 8 13/14 10.2 12.4 12.8 11.7 13.6/13 11.7 16 13.4/1 15.9 19 15/9.7 13.2 10 19.4","交":"8 1 10.4 3.2/2 5.3 17.8 4.6/7.3 6.4 5 8.6 1.5 11/12.2 6.4 15.5 8 17.4 10/13.3 9.4 11.5 12.6 9 15.7 5.5 17.6 1.6 19/6.2 10 9 13.2 13 16.1 16.4 17.7 19.2 17.9","軒":"1 4.1 9.4 3.6/2 6.6 2.5 13/2.1 6.7 8.5 6.1 8.1 12.2/3.3 9.3 7.6 9/2.5 12.1 8 11.7/1.3 15.6 9.8 14.5/5.3 1.2 5.2 19.2/11 3.4 17.5 2.8/10 9.1 19 8.7/14 3.2 14.3 18.7","履":"4 1.8 4 9 3.2 14.6 1.2 19/4 1.8 17 1.2 16.8 4.3/4 4.6 16.8 4/8.6 5.6 5.3 8.4/9 8.7 6.6 11.4 4.6 13/7.3 11.2 7.5 19.2/12.7 5.3 10 8.3/12 6.6 18 6.2/11.2 8.5 11.4 12.4/11.4 8.5 17 8 16.8 12/12 10.4 16.4 10/11.7 12.3 16.9 11.8/13 12.5 10 15.6/12.3 14 16.6 13.7 14.4 16.1 11.9 18 9.2 19.1/11.6 15.4 14.4 17.3 18.8 18.6","信":"6 1.5 4.2 5.4 1 10.3/4.5 6.1 4.6 18.9/11.5 1.4 13.3 3.2/7.1 5.2 18.8 4.5/9 8 16.8 7.5/9.1 10.9 16.4 10.4/8.8 13.5 9.2 18.6/9 13.5 16.9 12.9 16.6 18.2/9 17.7 16.5 17.2","思":"4.5 2.3 5 10.4/4.5 2.3 15.6 1.5 15 10.1/5.6 6.1 14.8 5.7/9.9 2.4 9.8 9.5/5 10 15 9.4/3.8 12.9 2.9 15.7 1 17.1/6.7 12.6 6.8 16.9 7.7 18.2 13.5 18.3 14.9 17.3 14.3 14.2/9.6 11.8 11.7 14.5/15.7 12.5 18.5 15.3","順":"2.4 2.8 2.6 9.8 2.3 14.4 1.1 17.6/5 3.8 5 14.8/7.7 2 7.5 17.9/9.7 2.8 18.6 2.1/14 2.6 12.4 5.6/10.3 6 10.4 14.8/10.5 5.9 17.4 5.4 17.3 14.6/11.1 8.8 16.7 8.4/11.1 11.6 16.7 11.2/10.6 14.5 17.3 14.1/12.4 15.2 11.3 17 8.6 19/15.3 15.9 18.6 18.5","浮":"2.6 2.3 5.6 4.4/1.3 7.8 4.3 9.2/1.4 14.4 3.2 15 5.5 10.4/3.2 15 3.8 18.7/16.3 1.4 12 2.5 7.3 3.2/7.8 4.7 9.3 7.1/11.5 4 12.4 6.5/17.6 3.5 14.6 7/8.2 8.6 16.5 8 12.1 11.7/11.5 11 12.8 12.9 13 16.6 12.4 18.8 9.7 17/6.1 13.4 18.7 12.7","玉":"3.9 3.2 16.2 2.4/5.2 9.9 15.2 9.2/9.9 3.3 9.7 17.1/13.3 12.1 16.4 14.4/1.4 17.9 18.7 17","素":"4 3.5 16 3/5.8 6 14.8 5.6/2 8.6 18.4 8.1/10 1 10 8.1/9.2 8.6 5.8 11.3 11 10.8/13 9.4 6.3 13.7 14.9 12.7/13.5 11.7 16.2 14/10.2 13.8 10.4 18.1 9.7 19.1 7.8 17.8/6.5 15.2 3 18/13.5 15.3 17.8 17.8","懷":"1.8 6 1.1 9.6/3.8 1.8 3.6 19/5 5.1 6 7.6/11.3 1 12.6 2.6/6.3 4.1 18.7 3.4/7.5 5.8 7.9 9/7.7 5.7 17.5 5.1 17.4 8.5/10.7 5.6 10.7 8.7/14 5.5 13.7 8.4/7.8 8.8 17.4 8.4/12.7 9.3 12.4 12.3/8.3 9.9 10 10.7/7.3 12.9 10.3 11.6/17.1 9.3 15.1 10.8/14.8 11.6 17.8 12.6/12.9 12.4 9.8 14.5 6.2 16/9.6 14.8 9.3 18.9 13.7 16.8/17.3 13.1 15.4 15/12.9 13.5 15.2 16 19 18.4","熙":"3.1 1.7 3.5 12.9/3.3 2.3 10.2 1.9/6.4 2.7 6.6 5.1/3.7 5.2 9.5 4.8 9.4 8/3.7 8.4 9.4 8/6.5 8.7 6.3 11.6/3.6 12.3 10.6 11.5/12.1 2.6 16.7 2.2 16.3 7/11.6 7.1 16.4 6.7/11.7 6.3 11.7 10.6 12.5 12 17 12 18.1 10.9 17.9 8.8/4 14.2 3 16.4 1.4 18.6/7.1 14.3 8.1 17.5/11.1 14 13 17.8/15.4 13.9 18.7 17.9","春":"4.1 3.4 16.3 3/5.1 6 15.1 5.7/1.6 8.9 18.8 8.4/10.3 1.2 9.3 5.9 7.4 9.3 4.6 12.1 1.2 14.6/11.7 8.3 15 11.8 19.1 13.3/6.3 11.9 6.6 19/6.9 12.1 13.9 11.6 13.9 18.6/7.1 15.3 13.4 14.9/6.8 18.2 13.8 17.8","洞":"2 2.1 5 4.6/1.2 7.4 4.1 9/1.3 14.6 3.1 15 5.7 9.7/3 15.2 3.8 18.3/7 2.5 7.1 18.4/7.2 2.9 17.6 2 17.6 16.8 17.1 18.6 14.6 17/8.9 6.5 15.8 5.9/9.7 9 10.1 14.6/10 9.4 14.6 8.9 14.2 14.2/10 13.9 14.3 13.3","澤":"2.1 2.6 4.8 4.8/1 7.6 3.8 9.3/1.6 14.4 3.2 15.2 5.4 10.7/3 15.1 4 18.4/7.3 2.1 7.7 5.9/7.3 2.1 17.7 1.6 17.6 5.7/10.7 2.1 10.8 5.3/14 2.1 13.9 5.2/7.9 5.7 17.6 5.3/8.7 8.1 16.3 7.7/12.4 6 12.3 10/6.4 10.4 18.6 10/9 10.8 10.3 12.8/15.8 10.4 14.1 12.6/7.9 13.1 17.1 12.8/6.5 15.9 18.5 15.4/12.3 13.2 12.1 19.2","蘭":"1.5 3.2 6.7 2.8/6.6 1 6.8 4.3/13.1 1.2 12.9 4.1/12.9 3 18.4 2.5/3.1 5.1 3.4 19/3.5 5.2 8.4 4.9 8.1 8.6/3.6 7 7.8 6.7/3.9 8.8 8 8.5/11.3 4.9 11.6 8.7/11.9 5.2 17 4.6 17 17.1 16.5 19 14.8 18/11.9 6.9 16.6 6.5/11.9 8.5 16.6 8.1/5.2 10.6 14.9 10.3/6.3 12.1 6.5 15.1/6.6 12 13.9 11.7 13.6 14.7/6.8 13.6 13.4 13.3/6.7 15 13.3 14.7/10.2 9.2 10 18.9/9.3 15 7.7 16.4 5.1 17.9/11 14.9 12.7 16.1 15.2 16.9","堂":"4 2.2 6.3 4.3/10 1 10.1 5.4/16.1 1.6 13.2 4.7/2.9 5.1 1.6 9.1/3.1 5.9 18 5.4 16.4 8.5/6.6 8 6.9 12/7 8 13.7 7.7 13.5 11.5/7 11.4 13.6 11.1/10 11.7 9.9 17.9/4.9 14.7 15.2 14.2/1.7 18.5 18.3 17.9","愛":"15.7 1 11.5 1.9 4.1 2.8/5.4 3.7 7 5.4/9.3 3.1 10.4 5.3/15.7 2.6 13.5 5.4/3.1 5.4 1.7 9/3 6.1 18 5.6 16.6 8.1/5.2 7.9 3.9 10.5/7.3 7.5 7.4 9.8 8.1 10.5 12.4 10.4 13.1 9.9 12.8 8.3/9.4 7 10.7 8.3/14.7 8.4 16.5 10.4/8.9 11 6.7 13.4 3 15.5/7.9 12.6 14.3 12.1 11.6 15.1 8.2 17.1 2 19.1/7 13.6 10 15.8 14.2 17.6 18.9 18.3","山":"2.7 8.4 2.9 17.5 16.9 16.5/10 1 9.8 16.7/17.4 7 17 18.6","樓":"1 6.2 7.2 5.5/4.2 1.4 4.3 19.1/4 6.8 2.7 10.6 1 13.2/4.8 7.9 6.8 10.2/8 2.9 16.9 2.4 16.7 7.4/6.9 5.3 18.8 4.9/8.7 4.3 8.6 7.5/8.8 7.4 16.4 7/8.5 9 8.8 11.4/8.7 9.1 16.3 8.8 16.1 11.2/8.8 11.7 16.1 11.2/12.6 1.1 12.2 11.6/11.5 12.2 9.1 15.6 13.9 16.7 17.8 18.9/15.6 13.6 13.3 16.3 11.4 17.5 6.4 19.1/6.4 14.2 18.9 13.5"};

const letter31 = (name)=>{
 let ink=ink31,p=mapRaster31(),{w,h,A,set,rect,oval,stroke,outline,rgb,rand}=p;
 const rock=name==='熙春洞',blue=['浮玉','履信思順','素懷'].includes(name);
 let bg=blue?103:rock?25:119,br=rock?45:161,gold=rock?118:121,hl=rock?86:10;
 rect(0,0,w,h,bg);
 if(!rock){
 rect(0,0,w,5,175);rect(0,h-5,w,5,175);rect(0,5,5,h-10,175);rect(w-5,5,5,h-10,175);
 outline(4,4,w-8,h-8,br);outline(7,7,w-14,h-14,9);
 for(let i of [0,1])for(let j of [0,1]){
 let way=(a,b,c,d,color)=>{let x=i?w-1-a:a,y=j?h-1-b:b;stroke(x,y,i?w-1-c:c,j?h-1-d:d,.7,color)};
 for(let [l,z]of [[11,31],[37,11]]){
 let ctl=[[l+2,z+1],[l+6,z+1],[l+6,z+6],[l,z+6],[l,z],[l,z-4],[l+10,z-4],[l+10,z+4],[l+16,z+4]];
 for(let k=1;k<ctl.length;k++)way(...ctl[k-1],...ctl[k],9)
 }
 for(let a of [14,18,22]){way(a,10,a,22,br);way(10,a,22,a,br)}
 way(22,22,37,22,br);way(37,22,37,17,br);way(22,22,22,37,br);way(22,37,20,37,br)
 }
 }else{
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){let k=rand();if(k<.13)set(x,y,24);else if(k<.15)set(x,y,26)}
 outline(7,6,w-14,h-12,24);outline(9,8,w-18,h-16,26);
 for(let i of [0,1])for(let j of [0,1])for(let r=0;r<44;r+=.5){let x=22+Math.cos(r*.21)*r*.31,y=20+Math.sin(r*.21)*r*.21;set(i?w-1-x:x,j?h-1-y:y,45)}
 }
 let gap=name.length==2?157:name.length==3?139:123,n=0;
 for(let ch of [...name].reverse()){
 let x0=(w-1)/2+(n-(name.length-1)/2)*gap,y0=(h-1)/2;n++;
 if(!ink[ch])throw Error(ch);
 let arr=ink[ch].split('/').map(s=>s.split(' ').map(Number));
 let wide=arr.length>16?1.85:arr.length>12?2.01:arr.length>8?2.44:3.08;
 for(let step of [0,1])for(let a of arr){
 let last=null;
 for(let k=0;k<a.length;k+=2){
 let x=x0+4.92*(a[k]-10)-(a[k+1]-10)*.11+(step?0:1),y=y0+4.96*(a[k+1]-10)+(step?0:2);
 if(last){
 let [u,v]=last,down=y>v&&x<u-3,slope=Math.abs(y-v)>Math.abs(x-u),wgt=wide*(slope?1.13:.87);
 stroke(u,v,x,y,q=>wgt*(down&&k===a.length-2?1.25-q*.9:.97+.18*Math.cos(q*5.8)+(q>.82?.14:0)),step?gold:rock?26:163);
 if(step&&!rock)stroke(u-.65,v-.85,x-.65,y-.85,q=>q<.88?.67:.89,hl);
 if(!down&&k===a.length-2&&step)oval(x-.4,y-.2,1.06*wgt,1.17*wgt,gold,.5)
 }
 last=[x,y]
 }
 }
 }
 return p
};

const amaranth31 = ()=>{
 let p=mapRaster31(384,256),{w,h,A,set,rect,oval,stroke,outline,rgb,rand}=p,{abs,round,floor,ceil,cos,sin,max,min,hypot}=Math;
 rect(0,0,w,h,175);
 for(let i=0;i<10;i++){let v=i%4==2?192:i%3==1?172:195;outline(i,i,w-2*i,h-2*i,v)}
 rect(10,10,364,236,197);
 for(let i=10;i<374;i++)for(let j=10;j<246;j++){let n=(i+j)%6,k=((i-j)%6+6)%6;if(n<1||k<1)set(i,j,196);if(n==k&&n===3)set(i,j,165)}
 for(let i of [10,13,17])outline(i,i+1,w-2*i,h-2*i-2,161);
 rect(18,27,348,202,195);outline(19,28,346,200,10);outline(20,29,344,198,176);
 let start=21,top=30,ww=343,hh=196;
 for(let y=top;y<top+hh;y++)for(let x=start;x<start+ww;x++){
 let r=rand();set(x,y,r<.005?145:r<.014?10:r<.018?146:9)
 }
 function curve(P,w,v){for(let i=1;i<P.length;i++)stroke(...P[i-1],...P[i],w,v)}
 function arch(x,y,b,h,v,k){let s=rand()*6;for(let j=-h;j<=0;j++)for(let i=-b;i<=b;i++){
 let a=i/b+.12*sin(.3*j+s),q=j/h;
 if((q+.27)**2*1.9+a*a+sin(i*.14+j*.13)*.22+cos(.48*i+.11*j)*.09>1)continue;
 if(x+i<=21||x+i>=363||y+j>223)continue;
 let r=rand(),c=r<.05?144:r<.25?145:r<.92?v:k;
 if(a>.47||a<-.69)c=r<.31?177:v;else if(cos(j*.38+i*.06)+a*.4>.9)c=176;
 set(x+i,y+j,c)
 }}
 for(let j=0;j<39;j++){
 let x=70+rand()*241,y=198+rand()*20;
 oval(x,y,rand()*18+3,.5+rand(),rand()>.45?145:144)
 }
 arch(95,205,35,44,145,36);arch(78,204,24,28,36,177);arch(121,212,27,23,36,178);
 for(let i=0;i<65;i++){let x=71+rand()*53,y=200-rand()*32;if(A[round(y)*384+round(x)]===9)continue;stroke(x,y,x-1-rand()*4,y+2+rand()*7,.52,rand()<.65?196:176)}
 for(let j of [44,61,111,128,140,268,287,293,318])for(let i=0;i<8;i++){
 let y=208+rand()*11,x=j+rand()*11,h=5+rand()*18,a=(rand()-.52)*27;
 curve([[x,y],[x+a*.35,y-h*.7],[x+a,y-h]],.51,[167,196,165,164][(rand()*4)|0])
 }
 function leaf(x,y,theta,l,r,mode,flip=1){
 let dx=cos(theta),dy=sin(theta),curve=(u)=>.09*sin(u*3.6)*l*flip,maxw=r*(.85+rand()*.32);
 let face=[[196,164,109,167,108],[176,165,164,196,165],[140,200,113,112,201],[200,113,114,113,168],[148,149,61,160,201],[162,161,160,148,159]][mode],n=Math.ceil(l*1.25);
 let pt=(u,b)=>[x+dx*l*u-dy*(curve(u)+b),y+dy*l*u+dx*(curve(u)+b)];
 for(let i=0;i<=n;i++){
 let u=i/n,L=Math.pow(sin(Math.PI*u),.80)*maxw*(1.24-u*.56);
 for(let j=-L;j<=L;j+=.57){
 let [sx,sy]=pt(u,j);
 let v=abs(j)>L-.75?face[0]:j>.15?face[1]:face[2];if(rand()<.036)v=face[3];
 if(sx>23&&sx<362&&sy>32&&sy<223)set(sx,sy,v)
 }}
 for(let i=0;i<=n;i++){
 let u=i/n,[a,b]=pt(u,0);
 if(a>23&&a<362&&b>32&&b<223)set(a,b,mode<2?166:mode===4?161:mode===5?9:149);
 }
 for(let a of [.18,.35,.55,.72])for(let d of [-1,1]){
 let [x,y]=pt(a,0),[s,t]=pt(a+.14,d*maxw*sin((a+.14)*Math.PI)*.78);
 if(min(x,s)>23&&max(x,s)<362&&min(y,t)>32&&max(y,t)<223)stroke(x,y,s,t,.45,face[4])
 }
 }
 function shoot(P,kind,sz){
 let col=kind==0?197:200;
 for(let i=1;i<P.length;i++){
 let [x,y]=P[i-1],[a,b]=P[i];stroke(x,y,a,b,max(.78,1.94-1.33*i/P.length)*sz,col);stroke(x+.72,y,a+.72,b,.44,kind===0?166:149)
 }
 let [x,y]=P.at(-1);
 for(let k=1;k<P.length;k++){
 let [x,y]=P[k],f=k/P.length;
 for(let d of [-1,1]){
 let th=d>0?.1+rand()*1.3-.94*f:Math.PI-.93+rand()*.92+1.05*f;
 if(f>.63)th+=d*(-.23);
 let m=f<.43?(rand()<.5?0:1):f<.65?(rand()<.75?2:1):kind==1?(rand()<.68?3:2):kind==2?4:(rand()<.45?5:4);
 let x2=x+d*(2+rand()*7),y2=y-1-rand()*8;
 stroke(x,y,x2,y2,.7,col);leaf(x2,y2,th,(24+rand()*27)*(1.2-f*.47)*sz,(4.9+rand()*4.2)*sz,m,d)
 }}
 for(let k=0;k<7;k++)leaf(x,y,-2.8+k*.405,sz*(14+rand()*21),sz*(3.2+rand()*2.2),kind==1?(k%3?3:2):kind==2?4:5,k%2?-1:1)
 }
 shoot([[210,211],[231,180],[263,162],[272,143],[288,130],[303,110]],0,.88);
 shoot([[204,212],[218,188],[227,161],[253,145],[250,122],[247,107],[239,98]],2,.85);
 shoot([[205,210],[189,185],[181,165],[166,142],[158,130],[138,116],[130,97]],1,.83);
 shoot([[201,213],[199,176],[212,141],[203,114],[197,98],[208,78],[211,68]],1,1);
 shoot([[197,212],[179,193],[161,181],[144,172],[133,160]],2,.67);
 for(let u=0;u<63;u++){let x=152+rand()*117,y=203+rand()*17;stroke(x,y,x+3,y+.7,.44,rand()>.5?164:176)}
 // 不加拟造的作者落款、鉴藏印和御题。
 return p
};

const vWorld31 = (o={})=>{
const io=bytes31(),{cat,utf,u8,crc,gzip,zlib,zip}=io,{byte,short,int,long,float,double,bytes,text:str,list,compound,field,root,ints,longs,packed,region}=codec31(io),read=parseNBT31;
let m=o.data||twin31(),{surface,xyz,key,ground,A,X,C,P}=m,files=[],DV=3465,path='YMY_Zelan_Trial31',cx0=257,cx1=269,cz0=42,cz1=60,game=s=>'minecraft:'+s;
const assert=(cond,...k)=>{if(!cond)throw Error(k.join(' / '))},put=(name,a)=>files.push([path+'/'+name,a]),save=(name,obj)=>put(name,gzip(root({DataVersion:DV,...obj})));
const seq=(type,f,arr)=>list(type,arr.map(f)),C10=arr=>seq(10,compound,arr),F5=arr=>seq(5,float,arr),D6=arr=>seq(6,double,arr),S8=arr=>seq(8,str,arr);
const AIR='air',sea='water',dirs=[['north',0,-1],['east',1,0],['south',0,1],['west',-1,0]];
let seen=new Set(),parsed=new Map(),named=new Map();
function info(t){
 if(parsed.has(t))return parsed.get(t);
 let split=t.match(/^([a-z_]+)(?:\[([^\]]+)\])?$/);if(!split)throw Error('bad block '+t);
 let name=split[1],prop=split[2]?Object.fromEntries(split[2].split(',').map(k=>k.split('='))):{};
 let block={name,prop,wet:name==sea,empty:name==AIR,glass:name.endsWith('_pane'),fence:name.endsWith('_fence'),wall:name.endsWith('_wall'),stair:name.endsWith('_stairs'),leaf:name.endsWith('_leaves'),plant:['grass','fern','azalea','flowering_azalea','azure_bluet','blue_orchid'].includes(name)};
 block.full=!block.plant&&!block.empty&&!block.wet&&!block.fence&&!block.glass&&!block.wall&&!block.leaf&&!block.stair&&!/slab$|trapdoor$|chain$|lantern$|pot$|carpet$|^potted_/.test(name);
 parsed.set(t,block);return block
}
const near=(x,y,z,j)=>info(surface(x+dirs[j][1],y,z+dirs[j][2]));
function state(x,y,z,t){
 let b=info(t),s=b.name,props={...b.prop};
 if(b.glass||b.fence||b.wall){
 let links=0;
 for(let j=0;j<4;j++){
 let n=near(x,y,z,j),solid=n.full||(n.stair&&n.prop.facing===dirs[(j+2)%4][0])||(n.name.endsWith('_slab')&&n.prop.type=='double');
 let can=solid||b.glass&&(n.glass||n.wall)||b.fence&&n.fence||b.wall&&(n.wall||n.glass);
 if(can)links|=1<<j;
 props[dirs[j][0]]=b.wall?(can?'low':'none'):(can?'true':'false')
 }
 if(b.wall)props.up=(links==5||links==10)&&!info(surface(x,y+1,z)).full?'false':'true'
 }
 if(b.stair){
 let j=dirs.findIndex(([dir])=>dir===props.facing),h=props.half||'bottom';props.shape='straight';
 let m=near(x,y,z,j),n=near(x,y,z,(j+2)%4);
 let match=(d)=>d.stair&&(d.prop.half||'bottom')==h;
 let dirOf=a=>dirs.findIndex(v=>v[0]===a.prop.facing);
 let normal=k=>{let v=near(x,y,z,k);return !match(v)||dirOf(v)!==j};
 if(match(m)&&dirOf(m)%2!=j%2&&normal((dirOf(m)+2)%4))props.shape=dirOf(m)==(j+3)%4?'outer_left':'outer_right';
 else if(match(n)&&dirOf(n)%2!=j%2&&normal(dirOf(n)))props.shape=dirOf(n)==(j+3)%4?'inner_left':'inner_right';
 }
 let entries=Object.entries(props);
 s+=entries.length?'['+entries.map(k=>k.join('=')).join(',')+']':'';
 if(!named.has(s)){let rec={Name:game(b.name)};if(entries.length)rec.Properties=props;named.set(s,compound(rec))}
 seen.add(b.name);return s
}
function cmpPal(t){if(!named.has(t))named.set(t,compound({Name:game(t)}));return named.get(t)}
let stat={chunks:0,sections:0,vox:0,entities:0,plates:0,logic:0,blockEntities:0,wet:0},regions=[];
function section(Y,biome,pat,dat){
 let blocks={palette:list(10,pat.map(cmpPal))};
 if(pat.length>1)blocks.data=packed(dat,Math.max(4,Math.ceil(Math.log2(pat.length))));
 return compound({Y:byte(Y),biomes:{palette:S8([game(biome)])},block_states:blocks})
}
let templates=new Map(),post=list(9,Array.from({length:24},()=>list(2,[])));
function getEmpty(y){
 let name=y<0?'stone':AIR;
 if(!templates.has(y)){
 let ids=new Uint8Array(4096);
 if(y==-4){ids.fill(1,0,256);templates.set(y,section(y,'plains',['stone','bedrock'],ids))}
 else templates.set(y,section(y,'plains',[y<3?'stone':AIR],null))
 }return templates.get(y)
}
function chunk(cx,cz){
 let x0=cx*16,z0=cz*16,sections=[],be=[],high=new Uint16Array(256),motion=new Uint16Array(256),motionNL=new Uint16Array(256),floor=new Uint16Array(256);
 for(let y=-4;y<20;y++){
 stat.sections++;
 if(y<3||y>6){sections.push(getEmpty(y));continue}
 let palette=[],indices=new Map(),v=new Uint16Array(4096);
 for(let i=0;i<4096;i++){
 let x=x0+(i&15),z=z0+(i>>4&15),h=y*16+(i>>8),col=i&255;
 let a=surface(x,h,z),b=info(a),t=b.full||b.empty||b.wet||b.plant||b.leaf||(!b.fence&&!b.wall&&!b.glass&&!b.stair)?a:state(x,h,z,a);
 if(t===a&&a.includes('[')&&!named.has(a))t=state(x,h,z,a);
 if(!indices.has(t)){indices.set(t,palette.length);palette.push(t)}
 v[i]=indices.get(t);
 if(!b.empty){
 stat.vox++;seen.add(b.name);high[col]=h+65;if(b.wet)stat.wet++;
 if(!b.plant&&!b.wet)floor[col]=h+65;
 if(!b.plant){motion[col]=h+65;if(!b.leaf)motionNL[col]=h+65}
 }
 if(b.name==='lectern')be.push({id:game('lectern'),x,y:h,z,Page:0,keepPacked:byte(0)})
 }
 sections.push(section(y,'plains',palette,v))
 }
 stat.chunks++;stat.blockEntities+=be.length;
 return root({DataVersion:DV,xPos:cx,yPos:-4,zPos:cz,Status:game('full'),LastUpdate:long(6000),InhabitedTime:long(0),isLightOn:byte(0),sections:list(10,sections),block_entities:C10(be),fluid_ticks:C10([]),block_ticks:C10([]),PostProcessing:post,structures:{starts:{},References:{}},Heightmaps:{WORLD_SURFACE:packed(high,9),OCEAN_FLOOR:packed(floor,9),MOTION_BLOCKING:packed(motion,9),MOTION_BLOCKING_NO_LEAVES:packed(motionNL,9)}})
}
function writeChunk(){
 for(let z=cz0;z<=cz1;z++)for(let x=cx0;x<=cx1;x++){assert((x>>5)==8&&(z>>5)==1,'region');regions.push([x,z,chunk(x,z)])}
 put('region/r.8.1.mca',region(regions));stat.blockTypes=seen.size;stat.states=named.size
}

function writeMaps(){
 let cells=new Map(),num=0,used=new Set();
 const facing={south:[3,0,0,1],east:[5,270,1,0],north:[2,180,0,-1],west:[4,90,-1,0]};
 for(let {name,w,h,face,c:[x0,y0,z0]} of P){
 let {A:pixels,w:wid,h:hei}=name=='老少年'?amaranth31():letter31(name);
 assert(wid==128*w&&hei==128*h,name);
 let [faceID,yaw,dx,dz]=facing[face];
 for(let v=0;v<h;v++)for(let i=0;i<w;i++){
 let u=i-(w-1)/2,x=x0+dx+u*dz,y=y0-v,z=z0+dz-u*dx,bx=x-dx,bz=z-dz;
 let region=(x>>4)+','+(z>>4);
 if(!cells.has(region))cells.set(region,[]);
 let data=new Uint8Array(128*128);
 for(let k=0;k<128;k++){let start=(128*v+k)*wid+128*i;data.set(pixels.subarray(start,start+128),k*128)}
 assert(data.length==16384&&!data.includes(0),'map fill',name);
 assert(info(surface(bx,y,bz)).full,'backing',name,bx,y,bz,surface(bx,y,bz));
 assert(surface(x,y,z)=='air','overlap',name,x,y,z,surface(x,y,z));assert(!used.has(key(x,y,z)),'duplicate plaque');used.add(key(x,y,z));
 save('data/map_'+num+'.dat',{data:{dimension:game('overworld'),scale:byte(0),xCenter:0,zCenter:0,trackingPosition:false,unlimitedTracking:false,locked:true,colors:bytes(data),banners:C10([]),frames:C10([])}});
 let tag=compound({map:num,display:{Name:JSON.stringify({text:name,italic:false})}});
 let pos=[x+.5-dx*.46875,y+.5,z+.5-dz*.46875];
 cells.get(region).push({id:game('item_frame'),Pos:D6(pos),Motion:D6([0,0,0]),Rotation:F5([yaw,0]),UUID:ints([0x596d7931,0x64274000+num,0x99430000+num,0x1abc4000+num]),Facing:byte(faceID),TileX:x,TileY:y,TileZ:z,Fixed:true,Invisible:true,Invulnerable:true,Silent:true,OnGround:false,Air:short(300),Fire:short(-1),PortalCooldown:0,FallDistance:float(0),Item:{id:game('filled_map'),Count:byte(1),tag},ItemDropChance:float(0),ItemRotation:byte(0)});
 num++
 }
 }
 let rows=[];for(let [s,es]of cells){let [x,z]=s.split(',').map(Number);rows.push([x,z,root({DataVersion:DV,Position:ints([x,z]),Entities:C10(es)})])}
 put('entities/r.8.1.mca',region(rows));stat.entities=num;stat.plates=P.length;
 save('data/idcounts.dat',{data:{map:num-1}})
}
const flat={type:game('flat'),settings:{biome:game('plains'),features:false,lakes:false,layers:C10([[1,'bedrock'],[122,'stone'],[4,'clay'],[3,'water']].map(([height,block])=>({height,block:game(block)}))),structure_overrides:S8([])}};
const nz=(name,preset)=>({type:game(name),generator:{type:game('noise'),settings:game(preset),biome_source:preset==='end'?{type:game('the_end')}:{type:game('multi_noise'),preset:game(preset)}}});
let worlds={[game('overworld')]:{type:game('overworld'),generator:flat},[game('the_nether')]:nz('the_nether','nether'),[game('the_end')]:nz('the_end','end')};
let points=[
 ['南沟望熙春洞',4212,69,898,180,-18],['翠交轩内额',4212,88,868,180,-10],['轩内东壁横幅',4216,88,859,-90,-4],['浮玉过西桥',4180,70,876,-90,-2],['素怀过东桥',4244,70,876,90,-2],
 ['爱山楼楼前',4212,69,805,180,-23],['上层南廊',4212,82,786,0,0],['泽兰堂南月台',4212,72,763,180,-17],['堂中望西座',4199,74,742,90,5],['东榻旁看竹室',4226,74,741,-90,5],['北台西望',4212,74,728,90,14],['南崖脚',4209,69,925,160,-11]
];
function writeLevel(){
 let [name,x,y,z,yaw,pitch]=points[0];
 assert(surface(x,y,z)=='air'&&surface(x,y+1,z)=='air'&&surface(x,y-1,z)!='air','spawn');
 let level={Data:{version:19133,DataVersion:DV,Version:{Name:'1.20.1',Id:DV,Snapshot:false,Series:'main'},LevelName:'长春园 · 泽兰堂山庭试排',Difficulty:byte(0),DifficultyLocked:false,GameType:1,hardcore:false,allowCommands:true,initialized:true,WasModded:false,ServerBrands:S8(['vanilla']),Time:long(3400),DayTime:long(3400),LastPlayed:long(1798272000000),SpawnX:x,SpawnY:y,SpawnZ:z,SpawnAngle:float(yaw),WorldGenSettings:{seed:long(186009),generate_features:false,bonus_chest:false,dimensions:worlds},raining:false,thundering:false,clearWeatherTime:300000,GameRules:{doDaylightCycle:'false',doWeatherCycle:'false',doMobSpawning:'false',doFireTick:'false',doInsomnia:'false',mobGriefing:'false',randomTickSpeed:'0',spawnRadius:'0',doPatrolSpawning:'false',doTraderSpawning:'false'},BorderCenterX:double(0),BorderCenterZ:double(0),BorderSize:double(59999968),BorderSizeLerpTime:long(0),BorderSizeLerpTarget:double(59999968),BorderSafeZone:double(5),BorderDamagePerBlock:double(.2),BorderWarningBlocks:double(5),BorderWarningTime:double(15),DataPacks:{Enabled:S8(['vanilla','file/YMY_Shan']),Disabled:S8([])},enabled_features:S8([game('vanilla')])}};
 put('level.dat',gzip(root(level)));
 let dir='datapacks/YMY_Shan/';
 put(dir+'pack.mcmeta',utf(JSON.stringify({pack:{pack_format:15,description:'泽兰堂山庭试排 · 观景位置与校勘记'}})));
 let path='data/ymytrial/functions/',script=(k,commands)=>{put(dir+path+k+'.mcfunction',utf(commands.join('\n')+'\n'));stat.logic+=commands.length};
 let intro=['tellraw @s '+JSON.stringify({text:'长春园 · 泽兰堂山庭　试排',color:'gold',bold:true}),'tellraw @s '+JSON.stringify({text:'点景名移步。这里截取一处山庭，外水与周边地形为试验边界。',color:'gray'})];
 for(let i=0;i<points.length;i++){
 let [title,x,y,z,yaw,pitch]=points[i],key='p'+String(i+1).padStart(2,'0');
 intro.push('tellraw @s '+JSON.stringify({text:'　'+(i+1)+'　'+title,color:i%2?'aqua':'yellow',clickEvent:{action:'run_command',value:'/function ymytrial:'+key}}));
 script(key,['function ymytrial:stop','tp @s '+[x+.5,y,z+.5,yaw,pitch].join(' '),'title @s actionbar '+JSON.stringify({text:title,color:'gold'})])
 }
 intro.push('tellraw @s '+JSON.stringify({text:'《老少年》为新作，匾字按释文拟写。原画构图与书法未考定。',color:'gray'}));
 intro.push('tellraw @s '+JSON.stringify({text:'▶ 进入步行菜单　十三条线路可往返',color:'green',clickEvent:{action:'run_command',value:'/function ymytrial:walk'}}));script('menu',intro);
 script('enter',['function ymytrial:p01','function ymytrial:menu']);
 // 一次性进园，用 advancement 触发，退出重进不会把人送回。
 put(dir+'data/ymytrial/advancements/arrive.json',utf(JSON.stringify({criteria:{in_garden:{trigger:'minecraft:location'}},rewards:{function:'ymytrial:enter'}})))
}

function writeTour(){
 let dir='datapacks/YMY_Shan/data/',sdir=dir+'ymytrial/functions/',p=walkV31(m,routeV31);
 assert(p.total===1001&&Object.keys(p.pathSet).length===13,'route fail',p.total);
 const fn=(name,lines)=>{put(sdir+name+'.mcfunction',utf(lines.join('\n')+'\n'));stat.logic+=lines.length};
 const line=(v,color,command)=>({text:v,color,...(command?{clickEvent:{action:'run_command',value:'/function ymytrial:'+command}}:{})});
 const say=(...args)=>'tellraw @s '+JSON.stringify(args);
 let menus=[say(line('山庭步行　','gold'),line('选正向或返回，贴地金点只对自己可见。','gray'))];
 let trailhead=[],glow=[],stop=['tag @s remove ymy31walk','scoreboard players reset @s ymy31path','scoreboard players reset @s ymy31time'];
 const legs=[
 ['南桥','爱山楼','横过小石桥，穿熙春洞后沿中路上楼前台。'],
 ['浮玉','轩前','自西向东过涧，沿山腰登磴道。'],
 ['素怀','轩前','自东向西过涧，循三段石阶上轩。'],
 ['山庭','东麓','西侧登山，穿北廊，经东坡下山。'],
 ['浮玉','素怀','从桥头下至侧洞，穿过山腹，再由另一桥出山。'],
 ['楼下','北廊','由西梢间内梯上楼，沿北廊室外梯下。'],
 ['北廊','堂前','顺东游廊北行至泽兰堂月台。'],
 ['前院','西阶','从明间穿过天然罩和圆光门，向西下北月台。'],
 ['西耳房','竹室','穿过檐廊和东梢间的床罩门。'],
 ['楼下','西耳房','从爱山楼折入西侧游廊。'],
 ['堂前','西座','过碧纱橱看正堂内西山墙一侧的宝座。'],
 ['后月台','东阶','分出东阶，再向北走到石径尽头。'],
 ['南岸','洞前石桥','穿过南坡碎石，轩崖脚在泽兰堂南约九十米。']
 ];
 let i=0;stat.paths=[];
 for(let [label,path]of Object.entries(p.pathSet)){
 let [l,r,brief]=legs[i],aa='walk/r'+(2*i+1),bb='walk/r'+(2*i+2);
 menus.push(say(line((i+1)+'　'+l+' → '+r,'yellow',aa),line('　逆行','aqua',bb),line('　'+(path.length-1)+' 步','gray')));
 stat.paths.push([l,r,label,path.length-1]);assert(new Set(path.map(q=>q.join(','))).size===path.length,'loop',label);
 let g=i+1;
 for(let j=0;j<2;j++){
 let seq=j?[...path].reverse():path,key=2*i+j+1,where=j?l:r,head=seq[0],last=seq.at(-1),yaw=Math.round(-Math.atan2(seq[1][0]-head[0],seq[1][2]-head[2])*180/Math.PI);
 fn(j?bb:aa,['tag @s add ymy31walk','scoreboard players set @s ymy31path '+key,'scoreboard players set @s ymy31time 15','tp @s '+[head[0]+.5,head[1],head[2]+.5,yaw,6].join(' '),say(line((j?r:l)+' → '+where+'　','gold'),line(j?'循金点返回。':brief,'white'),line('　结束提示','aqua','stop'))]);
 trailhead.push('execute if score @s ymy31path matches '+key+' positioned '+[last[0]+.5,last[1],last[2]+.5].join(' ')+' if entity @s[distance=..1.15] run function ymytrial:arrive')
 }
 glow.push('execute if score @s ymy31path matches '+(2*i+1)+'..'+(2*i+2)+' run function ymytrial:walk/l'+g);
 let body=path.map(([x,y,z],j)=>'execute positioned '+(x+.5)+' '+(y+.135).toFixed(4)+' '+(z+.5)+' if entity @s[distance=..11] run particle minecraft:dust 1 0.78 0.28 0.88 ~ ~ ~ 0 0 0 0 1 normal @s');
 fn('walk/l'+g,body);
 i++
 }
 let back=say(line('　停止提示','red','stop'),line('　返回观景菜单','gold','menu'));menus.push(back);
 fn('walk',menus);fn('stop',stop);fn('arrive',['function ymytrial:stop','title @s actionbar '+JSON.stringify({text:'已到达，可打开步行菜单选择其他路线。',color:'yellow'}),say(line('再选一条步道','gold','walk'))]);
 fn('setup',['scoreboard objectives add ymy31path dummy','scoreboard objectives add ymy31time dummy']);
 fn('heartbeat',['execute as @a[tag=ymy31walk] at @s run function ymytrial:signal']);
 fn('signal',['scoreboard players add @s ymy31time 1',...trailhead,'execute if score @s ymy31time matches 12.. run function ymytrial:glow']);
 fn('glow',['scoreboard players set @s ymy31time 0',...glow]);
 for(let [tag,id]of [['load','setup'],['tick','heartbeat']])put(dir+'minecraft/tags/functions/'+tag+'.json',utf(JSON.stringify({values:['ymytrial:'+id]})));
 stat.trails=p.total;
}
function icon(){let pic=iso31({data:m,w:64,h:64,s:1.36,x:4212,y:81,z:864,az:-19,el:33,r:63});put('icon.png',Uint8Array.fromBase64(pic.split(',')[1]))}writeChunk();writeLevel();writeMaps();writeTour();if(typeof icon==='function')icon();let out=zip(files);return {out,files,stat,m,points}};

const verifyV31 = (world=vWorld31())=>{
 const {out,m,points,stat}=world,{crc,adler,inflate,utf}=bytes31(),read=parseNBT31,f=readZip31(out);
 function assert(ok,...msg){if(!ok)throw Error('anvil check '+msg.join(' '))}
 let stats={files:f.size,bytes:out.length,crc:crc(out).toString(16).padStart(8,'0'),sections:0,blocks:0,wet:0,tiles:0,functions:0,commands:0,motions:0,reads:0},versions=new Set();
 function gunzip(b){
 assert(b[0]==31&&b[1]==139&&b[2]==8,'gzip');let a=inflate(b.subarray(10,b.length-8)),d=new DataView(b.buffer,b.byteOffset);assert(a.length===d.getUint32(b.length-4,true)&&crc(a)===d.getUint32(b.length-8,true),'crc gzip');return read(a)
 }
 let info=gunzip(f.get('level.dat')).Data;
 assert(info.DataVersion===3465&&Object.keys(info.WorldGenSettings.dimensions).length==3,'world');
 function region(d){
 let chunks=new Map(),slots=new Set([0,1]),dv=new DataView(d.buffer,d.byteOffset,d.byteLength);assert(!(d.length%4096),'sector');
 for(let j=0;j<1024;j++){
 let v=dv.getUint32(j*4);if(!v)continue;
 let slot=v>>>8,n=v&255,o=slot*4096,len=dv.getUint32(o);
 for(let k=slot;k<slot+n;k++){assert(k*4096<d.length&&!slots.has(k),'overlap');slots.add(k)}
 assert(len+4<=n*4096&&d[o+4]===2,'codec',j);
 let raw=inflate(d.subarray(o+7,o+len));assert(adler(raw)===dv.getUint32(o+len),'adler');
 let r=read(raw),[x,z]=r.Position??[r.xPos,r.zPos];assert(x==256+(j&31)&&z==32+(j>>5),'chunk coords',x,z);versions.add(r.DataVersion);chunks.set(x+','+z,r)
 }
 assert(slots.size===d.length/4096,'unused sectors');return chunks
 }
 let chunks=region(f.get('region/r.8.1.mca')),ents=region(f.get('entities/r.8.1.mca'));let maps=new Set(),entities=new Set();
 const unpack=(arr,k,n)=>{let count=Math.floor(64/n);return Number((arr[Math.floor(k/count)]>>BigInt(n*(k%count)))&BigInt((1<<n)-1))};
 const sectionArray=new Map(),full=(s)=>s.Name.slice(10)+(s.Properties?'['+Object.entries(s.Properties).map(row=>row.join('=')).join(',')+']':'');
 let tally=0;
 for(let [id,row]of chunks){
 assert(row.sections.length===24&&row.Status==='minecraft:full'&&row.yPos==-4,'state',id);
 let idxs=new Map();sectionArray.set(id,idxs);
 for(let section of row.sections){
 let y=section.Y,state=section.block_states,arr=state.palette.map(full),bits=Math.max(4,Math.ceil(Math.log2(arr.length)));
 assert(!idxs.has(y)&&y>=-4&&y<=19&&arr.length,'sec');
 stats.sections++;
 if(arr.length>1)assert(state.data.length===Math.ceil(4096/Math.floor(64/bits)),'words');
 let pal=arr.map(t=>t.split('[')[0]),d=new Uint8Array(arr.length===1?0:4096);idxs.set(y,[d,arr]);
 if(arr.length>1){
 for(let i=0;i<4096;i++){let code=unpack(state.data,i,bits);assert(code<arr.length,'bad index');d[i]=code}
 }
 stats.blocks+=4096;
 if(y>=3&&y<=6){
 for(let i=0;i<4096;i++){
 let t=arr[d[i]||0],v=pal[d[i]||0],x=(row.xPos<<4)+(i&15),z=(row.zPos<<4)+((i>>4)&15),h=(y<<4)+(i>>8);
 assert(v===m.surface(x,h,z).split('[')[0],'diff',x,h,z,t,m.surface(x,h,z));stats.reads++;
 if(v=='water')stats.wet++;
 if(v!='air')tally++;
 }}
 }
 for(let k=0;k<256;k++){
 let surf=unpack(row.Heightmaps.WORLD_SURFACE,k,9),a=(row.xPos<<4)+(k&15),b=(row.zPos<<4)+(k>>4);
 assert(m.surface(a,surf-65,b)!='air'&&m.surface(a,surf-64,b)=='air','height');
 }
 }
 function surface(x,y,z){let col=sectionArray.get((x>>4)+','+(z>>4));if(!col)throw Error([x,y,z].join());let [d,p]=col.get(y>>4);let pos=(y&15)*256+(z&15)*16+(x&15);return p[d[pos]||0]}
 for(let {Entities}of ents.values())for(let ent of Entities){
 let {Item,TileX:x,TileY:y,TileZ:z,Facing}=ent,idx=Item.tag.map,[dx,dz]=[,,[0,-1],[0,1],[-1,0],[1,0]][Facing];
 assert(Item.id==='minecraft:filled_map'&&!maps.has(idx)&&!entities.has([x,y,z].join()),'mapId');
 maps.add(idx);entities.add([x,y,z].join());assert(surface(x,y,z)==='air'&&surface(x-dx,y,z-dz)!=='air','behind map',idx);
 let v=gunzip(f.get('data/map_'+idx+'.dat'));assert(v.data.colors.length==16384&&!v.data.colors.includes(0)&&v.data.locked===1,'map');
 assert(ent.Pos.every((v,k)=>Math.floor(v)===[x,y,z][k]),'hanging',idx);stats.tiles++
 }
 assert(gunzip(f.get('data/idcounts.dat')).data.map===stats.tiles-1,'counter');
 for(let [n,x,y,z]of points)assert(surface(x,y,z)=='air'&&surface(x,y+1,z)=='air'&&surface(x,y-1,z)!='air',n);
 let trial=walkV31({surface},routeV31);
 assert(trial.total===1001&&Object.keys(trial.pathSet).length===13,'walking paths',JSON.stringify(trial.res));
 stats.motions=trial.total;
 let decode=t=>decodeURIComponent(Array.from(t,k=>'%'+k.toString(16).padStart(2,'0')).join(''));
 for(let [k,a]of f){
 let lookup=q=>{let v=q.split(':')[1];assert(f.has('datapacks/YMY_Shan/data/ymytrial/functions/'+v+'.mcfunction'),'missing function',q)};
 if(k.endsWith('.json')||k.endsWith('mcmeta')){
 let j=JSON.parse(decode(a));if(j.values)j.values.forEach(lookup);if(j.rewards)lookup(j.rewards.function)
 }
 if(!k.endsWith('.mcfunction'))continue;
 stats.functions++;
 let cmds=decode(a).trim().split('\n');
 for(let cmd of cmds){
 assert(cmd.length<32000&&!cmd.startsWith('/')&&!cmd.includes('\r'),'cmd');
 if(cmd.startsWith('tellraw'))JSON.parse(cmd.slice(11));
 for(let q of cmd.matchAll(/function (ymytrial:[a-z0-9/]+)/g))lookup(q[1]);
 stats.commands++
 }
 }
 assert(stats.commands==stat.logic&&chunks.size==247&&stat.vox==tally&&stats.wet===stat.wet&&stats.tiles===stat.entities&&versions.size===1&&versions.has(3465),'counts');
 stats.floor=info.LevelName;stats.chunks=chunks.size;stats.logicRoutes=Object.keys(trial.pathSet).length;
 return stats
};
const world=vWorld31(), stats=verifyV31(world), audit=rockCheck31(world.m);
if (stats.motions!==1001 || stats.tiles!==41 || audit.groups.length || audit.wetErr.length || audit.rafts.length) throw Error('未通过逐格复核');
if (existsSync(path.join(top,'PAUSE'))) throw Error('任务已暂停');
mkdirSync(target,{recursive:true});
function keep(file,bytes){
 const p=path.join(target,file);
 if(!existsSync(p)) writeFileSync(p,bytes,{flag:'wx'});
 if(!Buffer.from(bytes).equals(readFileSync(p))) throw Error('同名文件内容不同，已保留现状 '+p);
}
const packed=world.out;
const web=readFileSync(path.join(target,'泽兰堂山庭·试验存档.html'),'utf8');
const match=web.match(/href="data:application\/zip;base64,([a-zA-Z0-9+/=]+)"/);
if(!match||!Buffer.from(match[1],'base64').equals(Buffer.from(packed)))throw Error('独立编译与离线页存档不一致');
keep('YMY_Zelan_Trial31.zip',packed);
stats.sha256=createHash('sha256').update(packed).digest('hex');
keep('泽兰堂山庭·复读核验.json',JSON.stringify(stats,null,2)+'\n');
console.log(stats);
