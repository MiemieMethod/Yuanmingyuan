(()=>{
'use strict';
const A=window.lanData,root='兰亭/',R=A.data.rows,E=A.data.origin,S=A.sites,X=[...S.slice(3,9),{...S[2],frame:162},...S.slice(9)],total=R.at(-1)[0],D=document;
const $=id=>D.getElementById(id),all=s=>Array.from(D.querySelectorAll(s)),txt=(id,v)=>$(id).textContent=v,
 cap=(x,a,b)=>Math.min(b,Math.max(a,x)),pad=x=>String(x).padStart(2,'0');
function el(p,tag,t='',cls=''){let e=D.createElement(tag);e.textContent=t;e.className=cls;p.append(e);return e}
function svg(p,tag,attr={},t=''){let e=D.createElementNS('http://www.w3.org/2000/svg',tag);for(let k in attr)e.setAttribute(k,attr[k]);if(t)e.textContent=t;p.append(e);return e}
function selected(e,b){e.classList.toggle('on',b);if(e.matches('button'))e.setAttribute('aria-pressed',b?'true':'false')}
function active(s,fn){all(s).forEach(e=>selected(e,fn(e)))}
function event(s,fn){all(s).forEach(e=>e.onclick=()=>fn(e))}
let timer;
function message(s){clearTimeout(timer);txt('toast',s);$('toast').hidden=false;timer=setTimeout(()=>$('toast').hidden=true,4500)}
async function copy(s){
 try{await navigator.clipboard.writeText(s);message('已复制　'+s)}
 catch{
 let u=el(D.body,'textarea',s);u.style.cssText='position:fixed;left:-1000px;top:20px';u.select();let ok=false;
 try{ok=D.execCommand('copy')}catch{}u.remove();
 if(ok)message('已复制　'+s);else {message(s);let r=D.createRange();r.selectNodeContents($('toast'));D.getSelection().removeAllRanges();D.getSelection().addRange(r)}
 }}
event('[data-copy]',e=>copy(e.dataset.copy));
function see(src){$('fullPic').classList.remove('large');$('fullPic').src=src;$('viewDialog').showModal()}
$('fullPic').onclick=()=>$('fullPic').classList.toggle('large');
$('closeDialog').onclick=()=>$('viewDialog').close();
$('viewDialog').onclick=e=>{if(e.target===$('viewDialog'))$('viewDialog').close()};
const flow=$('flowMap'),cx=x=>(x-1715.5)*10+8,cy=z=>(z-1274.7)*10+14;
const route=R.map(a=>[cx(a[2]),cy(a[4])].join(',')).join(' ');
const oct=[[1721.2,1292.5],[1727.8,1292.5],[1732.5,1297.2],[1732.5,1303.8],[1727.8,1308.5],[1721.2,1308.5],[1716.5,1303.8],[1716.5,1297.2]];
svg(flow,'polygon',{points:oct.map(v=>cx(v[0])+','+cy(v[1])).join(' '),fill:'#e8e3d2',stroke:'#9b8e6b','stroke-width':1.75,'stroke-dasharray':'5 3'});
for(let [x,z] of A.data.wet)svg(flow,'rect',{x:cx(x),y:cy(z),width:10.2,height:10.2,fill:'#adcdc0'});
svg(flow,'polyline',{points:route,'stroke-width':2.6,stroke:'#507b71',fill:'none','stroke-linejoin':'round'});
for(let [x,z] of A.data.boards)svg(flow,'rect',{x:cx(x),y:cy(z),width:10.3,height:10.3,fill:'#a78a5e'});
svg(flow,'rect',{x:cx(1723),y:cy(1293),width:30,height:10,fill:'#948775'});
svg(flow,'text',{x:14,y:28,fill:'#29483e','font-size':16},'北');
const seen=svg(flow,'polyline',{fill:'none',stroke:'#b07630','stroke-width':3.25,'stroke-linecap':'round'});
let clock=R[X[8].frame][0],speed=1,mode='ride',playing=false,angle,pitch,span,focused=-1,slow=null,fast=false;
function frame(t){
 let a=0,b=R.length-1;
 while(b-a>1){let j=a+b>>1;if(R[j][0]<=t)a=j;else b=j}
 let u=cap((t-R[a][0])/(R[b][0]-R[a][0]),0,1);
 let v=k=>R[a][k]*(1-u)+R[b][k]*u;
 return {i:a,t:u,s:v(1),xyz:[v(2)-E[0],v(3)-E[1],v(4)-E[2]],yaw:v(5)}
}
function jump(j){
 preview=false;pause();let v=X[(j+X.length)%X.length];
 if(mode!=='ride')changeMode('ride',false);
 clock=R[v.frame][0];paint()
}
X.forEach((a,j)=>{
 let q=R[a.frame],c=svg(flow,'circle',{cx:cx(q[2]),cy:cy(q[4]),r:5.6,'data-t':j});svg(c,'title',{},a.name);c.onclick=()=>jump(j);
 let b=el($('quickStops'),'button');b.dataset.t=j;el(b,'span',pad(j+1));b.append(a.name);b.onclick=()=>jump(j);
 let tick=el($('marks'),'button');tick.title=a.name;tick.style.left=q[0]/total*100+'%';tick.dataset.t=j;tick.setAttribute('aria-label','跳至'+a.name);tick.onclick=()=>jump(j)
});
let marker=svg(flow,'g',{'pointer-events':'none'});
svg(marker,'circle',{r:12,fill:'#f9e2b1',stroke:'#9d442a','stroke-width':1.4});svg(marker,'circle',{r:7,fill:'#a33f2a'});
let gl=null,plain=false;
function fallback(){
 plain=true;gl=null;$('flat').hidden=false;$('channel').hidden=true;
 all('.viewkeys,.azimuth,.deck,.modes').forEach(e=>e.hidden=true);txt('viewHint','当前为平面演示');requestAnimationFrame(()=>paint())
}
function cursor(i){
 if(i===focused)return;focused=i;
 let a=X[i];txt('phase',pad(i+1)+' / '+pad(X.length));txt('where',a.name);txt('story',a.note);
 active('[data-t]',e=>+e.dataset.t===i);let fn='/function ylan:at/'+a.key;
 $('whereCmd').title=fn;$('whereCmd').onclick=()=>copy(fn)
}
function changeMode(k,repaint=true){
 mode=k;let u={ride:[-.25,1.02,2.57],pavilion:[-.59,.49,31],path:[0,Math.PI/2,44],cup:[.04,.76,.62]}[k];
 [angle,pitch,span]=u;$('world').dataset.mode=k;
 $('deckLabel').hidden=plain||!['path','ride'].includes(k);$('north').hidden=plain||k==='cup';
 active('[data-mode]',e=>e.dataset.mode===k);
 if(!plain)txt('viewHint',k==='ride'?'渠面剖视 · 拖动旋转':k==='path'?'北在上方 · 渠口剖视':k==='cup'?'漆耳杯 · 形色推拟':'拖动旋转 · 滚轮缩放');
 if(repaint)paint()
}
function plan(B){
 const C=$('flat'),w=C.clientWidth,h=C.clientHeight,ratio=Math.min(window.devicePixelRatio||1,1.75);
 if(!w||!h)return;
 C.width=w*ratio;C.height=h*ratio;
 let c=C.getContext('2d');c.scale(ratio,ratio);
 const s0=Math.min(w/5.9,h/5);
 const tr=(x,z)=>[w/2+(x-E[0]-B.xyz[0])*s0,h/2+(z-E[2]-B.xyz[2])*s0];
 c.fillStyle='#b7b39b';c.fillRect(0,0,w,h);
 for(let [x,z] of A.data.wet){let [a,b]=tr(x,z);c.fillStyle='#347069';c.fillRect(a,b,s0+.5,s0+.5)}
 c.beginPath();R.forEach((a,i)=>c[i?'lineTo':'moveTo'](...tr(a[2],a[4])));c.lineWidth=2;c.strokeStyle='#eedca358';c.setLineDash([4,9]);c.stroke();c.setLineDash([]);
 c.save();c.translate(w/2,h/2);c.rotate(B.yaw);c.scale(s0,s0);
 function disk(x,z,a,b,k){c.beginPath();c.ellipse(x,z,a,b,0,0,2*Math.PI);c.fillStyle=k;c.fill()}
 disk(.04,.04,.24,.16,'#19231d66');for(let s of [-1,1]){disk(0,s*.14,.11,.074,'#2e2724');disk(0,s*.16,.08,.035,'#a04932')}
 disk(0,0,.231,.15,'#ecc473');disk(0,0,.215,.138,'#a33421');disk(0,0,.17,.105,'#ba7036');c.restore();
 if(!$('deck').checked)for(let [x,z]of A.data.boards){let [a,b]=tr(x,z);c.fillStyle='#714b37';c.fillRect(a,b,s0+.5,s0+.5)}
}
function paint(){
 if($('flow').hidden)return;
 let b=frame(clock),j=0;for(let i=1;i<X.length;i++)if(Math.abs(clock-R[X[i].frame][0])<Math.abs(clock-R[X[j].frame][0]))j=i;
 if(!playing)txt('play',preview||clock===0||clock>=total?'放杯':'续放');
 cursor(slow?slow.j:j);$('second').value=clock;
 txt('time',(clock/20).toFixed(1)+' / '+(total/20).toFixed(1)+' 秒');txt('distance',b.s.toFixed(1)+' / '+R.at(-1)[1].toFixed(1)+' 格');
 let mx=cx(b.xyz[0]+E[0]),my=cy(b.xyz[2]+E[2]);
 marker.setAttribute('transform','translate('+mx+' '+my+')');
 seen.setAttribute('points',R.slice(0,b.i+1).map(v=>cx(v[2])+','+cy(v[4])).join(' ')+' '+mx+','+my);
 if(plain){plan(b);return}
 let vp=$('channel'),w=vp.clientWidth,h=vp.clientHeight;if(!w||!h||!gl)return;
 let c=mode==='pavilion'?[0,6.7,2.2]:mode==='path'?[1.6,-.1,-2.5]:b.xyz;
 const scale=span*Math.max(1,({ride:.95,cup:.94,pavilion:1.09,path:.68}[mode])*h/w);
 const wake=[];for(let i=0;i<10;i++){let o=frame(clock-i*1.5).xyz;wake.push(o[0],o[2])}
 $('north').querySelector('i').style.transform='rotate('+Math.atan2(Math.sin(angle),Math.cos(angle)*Math.sin(pitch))+'rad)';
 try{gl({angle,pitch,center:c,span:scale,ceiling:mode==='pavilion'?40:.2,i:b.i,t:b.t,track:b.xyz,clock,wake,mode,noDeck:$('deck').checked&&mode!=='pavilion',fast:playing||fast})}
 catch(error){console.warn(error.message);fallback();return}
 $('locator').replaceChildren();
 if(mode==='path'){
  let v=Math.sin(angle),u=Math.cos(angle),dx=b.xyz[0]-c[0],dy=b.xyz[1]-c[1],dz=b.xyz[2]-c[2];
  let x=w/2+(u*dx-v*dz)*h/scale,y=h/2+((v*dx+u*dz)*Math.sin(pitch)-dy*Math.cos(pitch))*h/scale;
  svg($('locator'),'circle',{cx:x,cy:y,r:11,fill:'none',stroke:'#ffd575','stroke-width':2})
 }
}
let raf=0,last=0,preview=true;
function pause(){playing=false;cancelAnimationFrame(raf);slow=null;active('[data-rate]',e=>+e.dataset.rate===speed);txt('play','放杯');$('play').classList.remove('playing');txt('nearStop','此处慢看')}
function spin(t){
 if(!playing)return;let step=last?Math.min(t-last,160):0;last=t;
 clock+=step*.02*(slow?.rate||speed);
 let end=slow?slow.to:total;
 if(clock>=end){clock=end;pause();paint();return}
 paint();raf=requestAnimationFrame(spin)
}
function start(){if(playing)return;playing=true;txt('play','暂歇');$('play').classList.add('playing');last=0;raf=requestAnimationFrame(spin)}
function alter(q){preview=false;pause();clock=cap(q,0,total);paint()}
$('play').onclick=()=>{if(playing){pause();paint()}else{if(preview||clock>=total)clock=0;preview=false;paint();start()}};
$('rewind').onclick=()=>alter(0);$('second').oninput=e=>alter(+e.target.value);
$('lastStop').onclick=()=>jump(focused-1);$('nextStop').onclick=()=>jump(focused+1);
$('nearStop').onclick=()=>{
 if(slow){pause();paint();return}
 preview=false;let j=focused,u=X[j];pause();changeMode('ride',false);clock=R[u.start][0];slow={j,to:R[u.end][0],rate:.25};
 active('[data-rate]',e=>+e.dataset.rate===.25);txt('nearStop','暂停慢看');paint();start()
};
function rate(n){speed=n;active('[data-rate]',e=>+e.dataset.rate===n);if(slow)slow.rate=n}
event('[data-rate]',e=>rate(+e.dataset.rate));event('[data-mode]',e=>changeMode(e.dataset.mode));
function zoom(k){span=cap(span*k,mode==='cup'?.42:1.05,mode==='cup'?1.65:66);paint()}
$('closeUp').onclick=()=>zoom(.78);$('far').onclick=()=>zoom(1.28);
$('default').onclick=()=>changeMode(mode);$('deck').onchange=paint;
function enlarge(on){$('world').parentElement.classList.toggle('big',on);D.body.classList.toggle('expanded',on);$('wide').title=on?'退出大画面':'大画面';paint()}
$('wide').onclick=()=>enlarge(!D.body.classList.contains('expanded'));
D.addEventListener('keydown',e=>{if(e.key==='Escape'&&D.body.classList.contains('expanded'))enlarge(false)});
let drag;
let box=$('channel');
box.onpointerdown=e=>{drag=[e.clientX,e.clientY,angle,pitch];box.setPointerCapture(e.pointerId);fast=true};
box.onpointermove=e=>{if(!drag)return;angle=drag[2]-(e.clientX-drag[0])*.009;pitch=cap(drag[3]+(e.clientY-drag[1])*.007,mode==='cup'?-.96:.16,Math.PI/2);
 if(mode==='path')txt('viewHint','渠口剖视 · 指针示北');paint()};
box.onlostpointercapture=()=>{drag=null;fast=false;paint()};
box.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(.0013*e.deltaY))},{passive:false});
box.onkeydown=e=>{if(e.key===' '){e.preventDefault();$('play').click()}
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();alter(clock+(e.key==='ArrowLeft'?-5:5))}};
D.addEventListener('visibilitychange',()=>{if(D.hidden&&playing){pause();paint()}});
try{gl=lantingGL(box,A,()=>paint(),fallback)}catch(e){console.warn(e.message);fallback()}
new ResizeObserver(()=>paint()).observe($('world'));
changeMode('ride',false);rate(1);

const plate=$('plate'),stela=$('platezone'),stoneOuter=$('stelaBox');
let face='south',source='map',mag=1,panX=0,panY=0,ptr=new Map(),previous=null;
function plateScale(){
 if($('stone').hidden||!plate.naturalWidth)return;
 let w=stoneOuter.clientWidth,h=stoneOuter.clientHeight;
 let fit=Math.min((w-16)/plate.naturalWidth,(h-20)/plate.naturalHeight);
 let u=plate.naturalWidth*fit*mag,v=plate.naturalHeight*fit*mag;
 const x=Math.max(0,(u-w)/2+8),y=Math.max(0,(v-h)/2+10);
 panX=cap(panX,-x,x);panY=cap(panY,-y,y);
 stela.style.cssText='width:'+u+'px;height:'+v+'px;transform:translate('+panX+'px,'+panY+'px)';
 $('less').disabled=mag<=1;$('more').disabled=mag>=12;
}
function stoneZoom(f,x=0,y=0){
 let a=cap(mag*f,1,12),k=a/mag;panX=x+(panX-x)*k;panY=y+(panY-y)*k;mag=a;plateScale()
}
function resetPlate(){panX=panY=0;mag=1;plateScale()}
function showPlate(){
 let front=face==='south',map=source==='map',art=front?'兰亭修禊图':'乾隆御题四诗';
 active('[data-face]',e=>e.dataset.face===face);
 active('[data-source]',e=>e.dataset.source===source);
 txt('stoneTitle',art);
 txt('stoneNote',front?'图面向南。看右上亭榭与下方流杯人物。碑前设青白石床，尺寸和形状为推拟。八根石柱各有刻帖，原拓未配齐，柱上只示刻面。':'屏背向北。四首诗分别作于 1744、1779、1782、1785 年。现存刻面最早只能定到末一首之后，下沿如意纹参照碑照重绘。');
 const texts={map:'从 Java 存档取回 3 列 4 行、共 384 × 512 像素。碑面按原拓比例缩刻，保留图文分布，最小字迹无法逐字辨读。',rubbing:'书中右栏的拓片。对照边框和字行可辨刻面方向。污损和断笔照录，未逐字补全。',photo:'书中左栏的移存照片，仅用于复核轮廓、刻面和留白。遮挡、污痕及照片中的后建亭未移入原园。'};
 txt('stoneRef',texts[source]+' 见《谁收藏了圆明园》印页 28、29，文件页 42、43。');
 $('tileGrid').disabled=!map;$('tileGrid').parentElement.hidden=!map;$('lines').hidden=!map||!$('tileGrid').checked;
 plate.alt=art+' · '+({map:'游戏拼图',rubbing:'拓片',photo:'原碑照片'}[source]);
 plate.classList.toggle('map',map);
 plate.onload=resetPlate;plate.src=map?A[face]:root+face+'-'+source+'.webp';if(plate.complete)resetPlate();
 const fn='/function ylan:at/'+(front?'front':'back');$('stoneCmd').title=fn;$('stoneCmd').onclick=()=>copy(fn)
}
event('[data-face]',e=>{face=e.dataset.face;showPlate()});
event('[data-source]',e=>{source=e.dataset.source;showPlate()});
$('tileGrid').onchange=()=>$('lines').hidden=!$('tileGrid').checked||source!=='map';
$('more').onclick=()=>stoneZoom(1.6);$('less').onclick=()=>stoneZoom(1/1.6);$('fit').onclick=resetPlate;
stela.ondblclick=()=>mag>1?resetPlate():stoneZoom(2);
stela.addEventListener('wheel',e=>{e.preventDefault();let b=stoneOuter.getBoundingClientRect();stoneZoom(Math.exp(-e.deltaY*.0014),e.clientX-b.left-b.width/2,e.clientY-b.top-b.height/2)},{passive:false});
function group(){let [a,b]=ptr.values();if(!a)return null;if(!b)return [a[0],a[1],0];return [(a[0]+b[0])/2,(a[1]+b[1])/2,Math.hypot(a[0]-b[0],a[1]-b[1])]}
stela.onpointerdown=e=>{ptr.set(e.pointerId,[e.clientX,e.clientY]);stela.setPointerCapture(e.pointerId);previous=group()};
stela.onpointermove=e=>{
 if(!ptr.has(e.pointerId))return;ptr.set(e.pointerId,[e.clientX,e.clientY]);
 let g=group(),p=previous,b=stoneOuter.getBoundingClientRect();previous=g;if(!p)return;
 panX+=g[0]-p[0];panY+=g[1]-p[1];
 if(g[2]&&p[2])stoneZoom(g[2]/p[2],g[0]-b.left-b.width/2,g[1]-b.top-b.height/2);else plateScale()
};
stela.onlostpointercapture=stela.onpointercancel=e=>{ptr.delete(e.pointerId);previous=group()};
new ResizeObserver(plateScale).observe(stoneOuter);

const fit=A.fit, trace=$('trace'), samples=fit.meta.trace;
const sheets={
 detail:['两道石舌','按八方亭四对边定中心和比例。图中水线按顺序手取 46 点，青色是这一版的水面和杯心线路。偏差是取点到模型线的水平距离，含读图和取整误差。','《样式房图档研究》三，第 76 页图 39，样 1081。对齐只用亭界。'],
 split:['一分一合','从上端循溪而下。西支过石洞，入亭回折，东支拓作宽水面。两支在南部汇合。图可定平面，原来各段落差和引水流速尚无定论。','样 1081，局部缩览。黄册未署年。图录据匾额档推为乾隆四十四年以后，不据此确定竣工日。'],
 old:['绢本中的方亭','留意亭顶的折角、溪上红栏和远处山石。乾隆九年画的亭形与晚期图档有别。存档采用后期八方重檐，早期方亭只留作比较。','《圆明园四十景图咏》第 115 页，坐石临流局部，1744 年。'],
 later:['环亭与穿亭','样 1704 的底图画水环亭，后来贴改为八方亭，西溪穿亭。贴改与样 1081 的分汊关系相合。旁记另有六方草亭等，位置未定，园里没有凭空添设。','《样式房图档研究》一，图 74，文件页 191 至 193。此处为第 193 页图说节选。']
};
let proof='detail';
trace.setAttribute('viewBox','117 169 770 778');
svg(trace,'image',{href:root+'detail.webp',width:950,height:1220});
let shade=svg(trace,'g'),points=svg(trace,'g');
svg(shade,'polygon',{points:fit.bank.map(q=>q.join(',')).join(' '),fill:'#0eb6ac','fill-opacity':.44,stroke:'#acead7','stroke-width':1.45});
let routeLine=fit.model.map(q=>q.join(',')).join(' ');
for(let [w,c] of [[8.6,'#0b5a5e'],[5.3,'#83fff0']])svg(shade,'polyline',{points:routeLine,stroke:c,'stroke-width':w,'stroke-linecap':'round','stroke-linejoin':'round',fill:'none'});
samples.forEach(([x,y],i)=>{
 let p=svg(points,'circle',{cx:x,cy:y,r:6.2,fill:'#ffcf65',stroke:'#52341d','stroke-width':1.8,'data-num':i+1});
 svg(p,'title',{},'第 '+(i+1)+' 点，距杯心线 '+fit.distances[i].toFixed(3)+' 格');
});
for(let [k,v] of [['在水面内',(samples.length-fit.outside)+' / '+samples.length+' 个取点'],['平均偏差',fit.mean.toFixed(3)+' 格'],['最大偏差',Math.max(...fit.distances).toFixed(3)+' 格 · 第 '+(fit.maximum+1)+' 点']]){
 el($('fitResult'),'dt',k);el($('fitResult'),'dd',v)
}
function brush(){
 shade.style.display=$('modelLine').checked?'':'none';
 points.style.display=$('rawLine').checked?'':'none';
 shade.style.opacity=points.style.opacity=+$('fade').value/100;
 $('keybox').hidden=!$('modelLine').checked&&!$('rawLine').checked;
 let a=$('keybox').querySelectorAll('span');a[0].hidden=!$('rawLine').checked;a[1].hidden=!$('modelLine').checked
}
$('modelLine').onchange=$('rawLine').onchange=$('fade').oninput=brush;

let yardIdx=0;
const wings=$('wings');
const gardenTitle=['图档中的南院','末期两厢','存档里的柱线'];
function drawWings(){
 let Y=A.yard,k=yardIdx,plan=k===2,q=Y.plates[k],dims=plan?[1690,1382,60,52]:k===0?[410,135,370,480]:[414,153,458,475];
 let [x,z,w,h]=plan?A.plans[1]:[0,0,q.box[2]-q.box[0],q.box[3]-q.box[1]],unit=dims[2]/480;
 let url=root+(plan?'walk1.webp':q.image);
 wings.replaceChildren();wings.setAttribute('viewBox',dims.join(' '));wings.style.background=plan?'#1a312c':'#e5e0cf';
 let ctx=svg(wings,'svg',{x:dims[0],y:dims[1],width:dims[2],height:dims[3],viewBox:dims.join(' '),overflow:'hidden'});
 svg(ctx,'image',{href:url,x,y:z,width:w,height:h});
 if(plan)svg(ctx,'rect',{x,y:z,width:w,height:h,fill:'#192e2a','fill-opacity':.31});
 const overlay=svg(ctx,'g',{opacity:$('showStems').checked?1:0});
 function line(x,y,X,Y,color,sz,dash='none'){svg(overlay,'line',{x1:x,y1:y,x2:X,y2:Y,stroke:color,'stroke-width':sz*unit,'stroke-dasharray':dash})}
 const gold='#ffd57a',teal='#8ef1df',ink='#1b3734';
 function spot(x,y,color,r=4.8){svg(overlay,'circle',{cx:x,cy:y,r:r*unit,fill:color,stroke:ink,'stroke-width':1.4*unit})}
 function rule(a,b,y,text,c){
    line(a,y,b,y,ink,4.9);line(a,y,b,y,c,2.5);spot(a,y,c);spot(b,y,c);
    let cx=(a+b)/2;
    svg(overlay,'rect',{x:cx-62*unit,y:y-16*unit,width:124*unit,height:32*unit,rx:3*unit,fill:ink});
    svg(overlay,'text',{x:cx,y:y+6.1*unit,'text-anchor':'middle',fill:c,'font-family':'sans-serif','font-size':16*unit},text)
 }
 let [N,W]=plan?[Y.north.map(v=>v+.5),Y.sides.map(v=>v+.5)]:q.points;
 let m=[(W[0]+W[1])/2,(W[2]+W[3])/2],b=plan?[1395.5,1405.5]:q.parameters[0].slice(0,2),f=plan?[1408.5,1424.5]:q.parameters[1].slice(0,2);
 let upper=b[0]-34*unit,lower=f[1]+36*unit;
 function axis(x,y,Y,c){
   line(x,y,x,Y,ink,3.35);line(x,y,x,Y,c,1.5)
 }
 for(let [pts,[u,v]]of [[N,b],[W,f]])for(let r of pts){
   axis(r,u,v,teal);spot(r,u,teal,3.9);spot(r,v,teal,3.9)
 }
 if(plan)for(let r of W)for(let a of Y.step.slice(1,-1))spot(r,a+.5,teal,3.9);
 for(let x of [N[0],N[3]])axis(x,upper,b[0],teal);
 for(let x of m)axis(x,f[0],lower,gold);
 rule(N[0],N[3],upper,'北房 20 格',teal);
 rule(...m,lower,'两厢 '+(plan?32:q.span.toFixed(2))+' 格',gold);
 txt('sheetTitle',gardenTitle[k]);
 txt('sheetDesc',plan?'绿线是从存档柱脚和柱身读出的两列外缘，黄线取厢房中线。东西两厢向院内各移八格。':'以北房两端柱心为准，把三间总宽折成 20 格。下方分别取东西两厢两条边线的中点，比较两条黄线间的距离。');
 let info=$('wingResult');info.replaceChildren();
 for(let [a,b]of (plan?[['西厢 / 东厢','X 1704 / X 1736'],['轴距','32 格，旧版 48 格'],['三间面宽','5、6、5 格']]:[['北房总宽',N[3]-N[0]+' 像素'],['厢房中心距',m[1]-m[0]+' 像素'],['折算',q.span.toFixed(2)+' 格'],['变换取样范围',q.sensitivity.map(v=>v.toFixed(2)).join(' – ')+' 格']])){
   el(info,'dt',a);el(info,'dd',b)
 }
 txt('sheetRef',plan?'北为上。底图为存档格网正射，柱线从檐下读回。两幅地盘的间距并不一致，32 格为折中。':'《样式房图档研究》一，第 '+q.num+' 页，'+q.title+'。改变读图条带位置及宽度得到上列范围，未计原图线宽和变形造成的全部误差。');
 active('[data-yard]',e=>+e.dataset.yard===k);
 txt('zoomProof',plan?'放大存档底图':'放大原图');$('zoomProof').onclick=wings.onclick=()=>see(url)
}
event('[data-yard]',e=>{yardIdx=+e.dataset.yard;drawWings()});$('showStems').onchange=drawWings;
function showProof(){
 let detail=proof==='detail',p=sheets[proof];active('[data-proof]',e=>e.dataset.proof===proof);
 trace.hidden=!detail;trace.style.display=detail?'':'none';$('sourcePic').hidden=detail;
 $('adjustView').hidden=!detail;$('keybox').hidden=!detail;
 const yard=proof==='wings';wings.hidden=!yard;wings.style.display=yard?'':'none';$('yardTab').hidden=!yard;
 if(yard){$('sourcePic').hidden=true;drawWings();return}
 txt('zoomProof','放大原图');$('zoomProof').onclick=()=>see(root+proof+'.webp');
 if(detail)brush();else $('sourcePic').src=root+proof+'.webp';
 txt('sheetTitle',p[0]);txt('sheetDesc',p[1]);txt('sheetRef',p[2])
}
event('[data-proof]',e=>{proof=e.dataset.proof;showProof()});
$('zoomProof').onclick=$('sourcePic').onclick=trace.onclick=()=>see(root+proof+'.webp');

const walkSvg=$('walkMap'),step=$('step'),scenes=A.album;
let wNo=0,reverse=0,pen,walkLine,stops=[];
function trail(q){return q.map(p=>[p[0]+.5,p[2]+.5].join(',')).join(' ')}
function go(i){
 let t=A.walks[wNo],r=t.paths[reverse];
 i=cap(Math.round(i),0,t.steps);step.value=i;
 let [x,y,z]=r[i],prev=r[i===t.steps?i-1:i],next=r[i===t.steps?i:i+1];
 let theta=90+Math.atan2(next[2]-prev[2],next[0]-prev[0])*180/Math.PI;
 pen.setAttribute('transform','translate('+(x+.5)+' '+(z+.5)+') rotate('+theta+')');
 walkLine.setAttribute('points',trail(r.slice(0,i+1)));
 let close=0;for(let h=1;h<stops.length;h++)if(stops[h][0]<=i)close=h;
 active('#steps button',b=>+b.dataset.i===close);
 txt('spotName',stops[close][1]);txt('stepNumber',(i===0?'起步':i===t.steps?'抵达':'第 '+i+' 步')+'　·　全程 '+t.steps+' 步');
 let way=next[0]===prev[0]?(next[2]>prev[2]?'南':'北'):(next[0]>prev[0]?'东':'西');
 let line=A.risers[wNo][reverse][i],notice=$('tread');notice.hidden=!(line&&line.length===3);
 if(!notice.hidden)txt('tread','下一格分两级'+(line[2]>line[0]?'上':'下')+'阶　'+line.join(' → '));
 active('#feet button',b=>+b.dataset.pos===i);
 let place=[x,y,z].join('　');
 txt('at',(i===t.steps?'抵达':'向'+way)+'　·　脚位 X Y Z　'+place);
}
function showWalk(){
 let t=A.walks[wNo],path=t.paths[reverse],[x,z,w,h]=A.plans[wNo];
 walkSvg.replaceChildren();walkSvg.setAttribute('viewBox',[x,z,w,h].join(' '));
 svg(walkSvg,'image',{x,y:z,width:w,height:h,href:root+'walk'+wNo+'.webp'});
 svg(walkSvg,'rect',{x,y:z,width:w,height:h,fill:'#1f3429','fill-opacity':.19});
 const addLine=(stroke,width,opacity=1)=>svg(walkSvg,'polyline',{points:trail(path),fill:'none',stroke,'stroke-width':width,opacity,'stroke-linecap':'round','stroke-linejoin':'round'});
 $('feet').replaceChildren();let shifts=A.risers[wNo][reverse];
 shifts.forEach((p,n)=>{if(p.length===3){let e=el($('feet'),'button',(p[2]>p[0]?'↑ ':'↓ ')+(n+1));e.dataset.pos=n;e.title='第 '+(n+1)+' 步，脚高 '+p.join(' → ');e.onclick=()=>go(n)}});
 const d=w/62;
 addLine('#0e2b26',1.24*d,.95);addLine('#fdf3d5',.72*d);
 walkLine=addLine('#f1af42',.78*d);
 stops=A.labels[wNo].map(([n,s])=>[reverse?t.steps-n:n,s]).sort((a,b)=>a[0]-b[0]);
 if(reverse)stops.forEach(a=>{a[1]=({'下阶':'上阶','折南':'折东','第一板':'东侧板','第一桥':'北桥','第二桥':'南桥'}[a[1]]||a[1])});
 $('steps').replaceChildren();
 stops.forEach(([n,s],i)=>{
    let b=el($('steps'),'button',s);b.dataset.i=i;b.onclick=()=>go(n);
    let [xx,,zz]=path[n],q=svg(walkSvg,'circle',{cx:xx+.5,cy:zz+.5,r:1.05*d,fill:'#fff9e5',stroke:'#0c463e','stroke-width':.47*d});
    q.style.cursor='pointer';q.onclick=()=>go(n);svg(q,'title',{},s)
 });
 let compass=svg(walkSvg,'g',{transform:'translate('+(x+w-4.6*d)+' '+(z+5.6*d)+') scale('+d+')'});
 svg(compass,'path',{d:'M-2 1L0 -3L2 1L0 .3Z',fill:'#fff4d4',stroke:'#193630','stroke-width':.35});
 svg(compass,'text',{x:0,y:4,'text-anchor':'middle',fill:'#fffaf0',stroke:'#153932','stroke-width':.6,'paint-order':'stroke','font-size':2.45},'北');
 pen=svg(walkSvg,'g',{'pointer-events':'none'});
 let icon=svg(pen,'g',{transform:'scale('+d+')'});
 svg(icon,'circle',{cx:0,cy:0,r:2.4,fill:'#993b21',stroke:'#fff7db','stroke-width':.45});
 svg(icon,'path',{d:'M0 -1.65 L1.12 .97 L0 .55 L-1.12 .97Z',fill:'#fff7db'});
 let fn='/function ywalk:go/'+(t.no*2-1+reverse);
 $('walkCmd').title=fn;$('walkCmd').onclick=()=>copy(fn);
 active('[data-walk]',e=>+e.dataset.walk===wNo);
 step.max=t.steps;txt('reverse',reverse?'正向走':'反向走');
 txt('pathName',t.ends[reverse]+'到'+t.ends[1-reverse]);txt('instructions',t.tips[reverse]);
 txt('limit',t.note+'　上北下南。线从存档逐格读回，经过屋面的部分在屋内或廊下。');go(0)
}
step.oninput=()=>go(+step.value);
event('[data-walk]',e=>{wNo=+e.dataset.walk;showWalk()});
$('reverse').onclick=()=>{let i=+step.value===0?0:+step.max-Number(step.value);reverse=1-reverse;showWalk();go(i)};
walkSvg.addEventListener('pointerdown',e=>{
 if(e.target.localName==='circle')return;
 let pt=new DOMPoint(e.clientX,e.clientY).matrixTransform(walkSvg.getScreenCTM().inverse()),r=A.walks[wNo].paths[reverse];
 let j=0,best=Infinity;for(let i=0;i<r.length;i++){let d=Math.hypot(pt.x-r[i][0]-.5,pt.y-r[i][2]-.5);if(d<best){best=d;j=i}}
 if(best<6)go(j)
});
let pic=0,tone='day';
function showScene(){
 let f=scenes[pic];txt('figureNo','第 '+pad(pic+1)+' 幅　／　'+scenes.length);
 txt('albumTitle',f.title);txt('albumNote',f.note);
 let fn=f.cmd;$('picCmd').onclick=()=>copy(fn);$('picCmd').title=fn;
 txt('picCmd',fn.includes('ylan:at/')?'复制站位':'复制附近入口');
 $('scene').src=root+'图册/'+f.key+'-'+tone+'.webp';$('scene').alt=f.title;
 active('#variants button',b=>b.dataset.tone===tone);active('#thumbs button',b=>+b.dataset.j===pic);
 let q=$('thumbs').children[pic],list=$('thumbs');if(q&&list.offsetHeight){
 let top=q.getBoundingClientRect().top-list.getBoundingClientRect().top;
 if(top<0||top+q.offsetHeight>list.clientHeight)list.scrollTop+=top-(list.clientHeight-q.offsetHeight)/2}
}
function shiftPic(d){pic=(pic+d+scenes.length)%scenes.length;showScene()}
for(let [k,t]of [['day','日景'],['eve','暮色'],['block','方块版']]){
 let b=el($('variants'),'button',t);b.dataset.tone=k;b.onclick=()=>{tone=k;showScene()}
}
scenes.forEach((f,j)=>{
 let b=el($('thumbs'),'button');b.dataset.j=j;b.title=f.title;b.onclick=()=>{pic=j;showScene()};
 let i=el(b,'img');i.loading='lazy';i.alt=f.title;i.src=root+'图册/'+f.key+'-tiny.webp'
});
$('nextPic').onclick=()=>shiftPic(1);$('prevPic').onclick=()=>shiftPic(-1);$('scene').onclick=()=>see($('scene').src);
D.addEventListener('keydown',e=>{
 if($('album').hidden||$('viewDialog').open)return;
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();shiftPic(e.key==='ArrowRight'?1:-1)}
});
const subtitles={
 flow:'从水头到东南出口，沿西溪漂过五块踏板。',
 stone:'转到北面读诗，回到南面看图。拖移或缩放可辨原拓。',
 plan:'从四十景方亭到样式房八方亭，对照溪流如何改道。',
 journey:'绕屏 125 步，过桥穿院 167 步。点图或拖动滑块看脚位。',
 album:'同一机位切换日、暮和方块版。画面由总装格网离线绘制。'
};
function page(){
 let key=location.hash.slice(1);if(!Object.hasOwn(subtitles,key))key='flow';
 if(key!=='flow'){pause();if(D.body.classList.contains('expanded'))enlarge(false)}
 all('.page').forEach(e=>e.hidden=e.id!==key);
 active('nav a',e=>e.hash==='#'+key);
 all('nav a').forEach(e=>{if(e.hash==='#'+key)e.setAttribute('aria-current','page');else e.removeAttribute('aria-current')});
 txt('subtitle',subtitles[key]);window.scrollTo(0,0);
 ({flow:paint,stone:showPlate,plan:showProof,journey:showWalk,album:showScene})[key]()
}
window.addEventListener('hashchange',page);page();
})();
