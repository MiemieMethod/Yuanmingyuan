'use strict';
(()=>{
const D=window.BAROQUE,dir='洋门与夹道/',rad=Math.PI/180,svg='http://www.w3.org/2000/svg';
const $=id=>document.getElementById(id),put=(id,s)=>$(id).textContent=s,act=(id,f)=>$(id).onclick=f;
const limit=(v,a,b)=>Math.max(a,Math.min(b,v)),dec=(v,n=1)=>(+v).toFixed(n),name=k=>k?'西侧':'东侧';
const flag=(e,f)=>e.setAttribute('aria-pressed',String(!!f)),fmt=n=>n.toLocaleString('zh-CN'),pad=n=>String(n).padStart(3,'0');
function reveal(id){
 if(innerWidth>930)return;
 let area=['presets','castSide'].includes(id)?'live':id==='evidence'?'book':id==='stops'||id==='spots'||id==='roof'||id==='stepSide'||id==='modes'?'view':'';
 if(area&&$(area).getBoundingClientRect().bottom<105)$(area).scrollIntoView({block:'start',behavior:'instant'})
}
function add(id,label,go,src){
 let e=document.createElement('button');e.type='button';$(id).append(e);e.onclick=()=>{go();reveal(id)};
 if(src){let im=new Image();im.alt='';im.src=dir+src+'.webp';im.draggable=false;let s=document.createElement('span');s.textContent=label;e.append(im,s)}
 else e.textContent=label;
 return e
}
function mark(id,index){Array.from($(id).children).forEach((e,i)=>flag(e,index===i))}
function pair(id,fn){[0,1].forEach(k=>add(id,name(k),()=>fn(k)))}
function link(id,src,desc){let im=$(id);im.alt=desc;im.src=dir+src+'.webp';im.draggable=false}
function vector(parent,tag,attrs,s){
 let el=document.createElementNS(svg,tag);
 Object.keys(attrs).forEach(k=>el.setAttribute(k,String(attrs[k])));if(s!=null)el.textContent=s;parent.append(el);return el
}
let notice;
function msg(s){clearTimeout(notice);put('message',s);notice=setTimeout(()=>put('message',''),3200)}
document.querySelectorAll('[data-copy]').forEach(el=>el.onclick=async()=>{
 let c=$(el.dataset.copy);
 try{await navigator.clipboard.writeText(c.textContent);msg('指令已复制。进入游戏后按 T 粘贴。')}
 catch{let sel=getSelection(),range=document.createRange();range.selectNodeContents(c);sel.removeAllRanges();sel.addRange(range);
 try{if(document.execCommand('copy')){msg('指令已复制');sel.removeAllRanges();return}}catch{}
 msg('已选中指令，可按 Ctrl + C 复制。')}
});
function gestures(el,move,zoom,reset,end=()=>{}){
 const pt=new Map(),apply=e=>pt.set(e.pointerId,[e.clientX,e.clientY]);
 const span=()=>{let [a,b]=pt.values();return Math.hypot(a[0]-b[0],a[1]-b[1])};
 el.onpointerdown=e=>{if(e.button!==0)return;el.setPointerCapture(e.pointerId);apply(e)};
 el.onpointermove=e=>{
  if(!pt.has(e.pointerId))return;let [x,y]=pt.get(e.pointerId),r=pt.size===2?span():0;
  apply(e);if(pt.size===2){let q=span();if(r>0&&q>0)zoom(r/q,e);move((e.clientX-x)/2,(e.clientY-y)/2,true)}
  else if(pt.size===1)move(e.clientX-x,e.clientY-y,e.shiftKey)
 };
 el.onlostpointercapture=el.onpointercancel=el.onpointerup=e=>{pt.delete(e.pointerId);if(!pt.size)end()};
 el.ondblclick=reset;el.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(limit(e.deltaY,-150,150)*.0016),e)},{passive:false})
}
const notes=[
 '池后两门斜向中央。十级石阶通到门槛，玩家可以从券下穿到南墙。',
 '柱面两侧竖花穗，中央是两道相扣的长框。门券顶端的两只卷头各自折回。',
 '看石枋从柱面向前出挑，券腹向后收进。前门最窄处留出 3.568 格。',
 '图中看不到石门背面。这里简化了竖带和券线，以便辨认正面与背面的差别。',
 '石脚五层出入。窄带上的两组叶穗一上一下，分瓣贴着中线向外伸。',
 '长框之间由两对小卷相扣。内外两道线条的厚度为游戏取值。',
 '每列柱头下有小卷，往上合成一道通长的石枋。',
 '券顶相向翻卷。内边还有一条细线，向下落在两侧石枋上。',
 '尖底小龛中两枚贝壳一大一小，圆结落在它们之间。',
 '铜版四边框内有交织的斜线，这里按四列三行分格。',
 '从中间数，平缓一段有六片，两翼各六片。侧面另有短片，当前模型仍缺这部分。',
 '折角处檐线上有连续翻卷的叶片。铜版檐端与模型仍有高度差，见对读页。',
 '冠心贝壳外绕两只卷头。原图后方另有一道山花，按南墙夹门的屋顶处理。',
 '上提檐口和冠饰，下移石脚，能看到卷草、壁柱和券面怎样叠合。拆开的高度仅供观察。',
 '隔着洋门可以看到后一道门。参照地样推定为夹门，前面另起四层弧阶。',
 '铜版中山花露在洋门背后。位置和曲率均为解释，夹门背面及细部也有补配。',
 '原刻中的方心双扇近于合拢。这里把门向内打开约 84°，门扇之间保留 2.55 格以上。',
 '从洋门背后下坡，再向南登上夹门前的弧阶。只显示门、篱、南墙和附近地面。',
 '道路正中铺石，旁边配窄边。转角半径、篱脚和高低按地样及行走需要调整。',
 '按面南方向俯看，左东右西。只看两翼，石屏、御座和周围建筑请到取景图查看。'
];
const binary=Uint8Array.from(atob(D.mesh.data),x=>x.charCodeAt(0)),xyz=new Float32Array(binary.buffer);
const mat=atob(D.pigments),faces=['斜门','夹门','夹道'],best=[4,4,4,5,6,2,7,8,9,10,10,11,12,12,15,3,14,14,14,16,16,17,18,18,17,18];
const ranges=Array.from({length:6},()=>Array.from({length:26},()=>({count:0,lo:[1e6,1e6,1e6],hi:[-1e6,-1e6,-1e6]})));
function axes(i){
 let j=i*12,x=xyz[j+6],y=xyz[j+7],z=xyz[j+8],w=xyz[j+9];
 return [[1-2*(y*y+z*z),2*(x*y+z*w),2*(x*z-y*w)],[2*(x*y-z*w),1-2*(x*x+z*z),2*(x*w+y*z)],[2*(x*z+y*w),2*(y*z-x*w),1-2*(x*x+y*y)]]
}
for(let i=0;i<D.mesh.n;i++){
 let g=binary[i*48+43],k=i*12,t=ranges[xyz[k+11]][g],a=axes(i);t.count++;
 for(let j=0;j<3;j++){
  let d=Math.abs(a[0][j])*xyz[k+3]+Math.abs(a[1][j])*xyz[k+4]+Math.abs(a[2][j])*xyz[k+5];
  t.lo[j]=Math.min(t.lo[j],xyz[k+j]-d);t.hi[j]=Math.max(t.hi[j],xyz[k+j]+d)
 }
}
const dot=(p,q)=>p[0]*q[0]+p[1]*q[1]+p[2]*q[2];
let highlight=-1,touch=null;
function forget(){highlight=-1;put('item','点选门上的石件');put('location','可读出构件的存档材质、回读编号与中心坐标。');$('reader').classList.remove('selected')}
function identify(x,y){
 const rect=cv.getBoundingClientRect(),a=cam.angle,r=cam.pitch,ca=Math.cos(a),sa=Math.sin(a),cr=Math.cos(r),sr=Math.sin(r);
 let e=[ca,0,-sa],u=[-sa*sr,cr,-ca*sr],v=[sa*cr,sr,ca*cr],px=(x-rect.left-rect.width/2)*cam.span/rect.height,py=(rect.height/2+rect.top-y)*cam.span/rect.height;
 let base=cam.focus.map((q,j)=>q+px*e[j]+py*u[j]),which=-1,front=-Infinity;
 for(let i=0;i<D.mesh.n;i++){
  let k=i*12,g=binary[i*48+43];if(!(cam.units&(1<<xyz[k+11]))||!(cam.mask&(1<<g)))continue;
  let d=[xyz[k]-base[0],xyz[k+1]-base[1]+cam.unfold*(D.levels[g]-2.5),xyz[k+2]-base[2]];
  let near=-Infinity,far=Infinity,dirs=axes(i);
  for(let j=0;j<3;j++){
   let b=dot(d,dirs[j]),c=dot(v,dirs[j]),h=xyz[k+3+j];
   if(Math.abs(c)<1e-9){if(Math.abs(b)>h){far=-Infinity;break}continue}
   let m=b/c,l=Math.abs(h/c);near=Math.max(near,m-l);far=Math.min(far,m+l);if(far<near)break
  }
  if(near<=far&&far>front){front=far;which=i}
 }
 if(which<0){forget();tint=false;refresh();return}
 let k=which*12,g=binary[which*48+43],part=xyz[k+11],world=D.mesh.origin.map((q,j)=>dec(q+xyz[k+j]*(j===1?1:-1),3));
 highlight=g;tint=true;
 $('reader').classList.add('selected');put('item',D.parts[part]+' · '+D.units[g]+'  #'+which);
 put('location',D.shades[mat.charCodeAt(which)][0]+'　中心 ('+world.join(', ')+')');refresh()
}
function selectPiece(canvas){
 canvas.addEventListener('pointerdown',e=>{touch=touch?null:[e.clientX,e.clientY,e.pointerId]});
 canvas.addEventListener('pointermove',e=>{if(touch&&Math.hypot(e.clientX-touch[0],e.clientY-touch[1])>4)touch=null});
 canvas.addEventListener('pointerup',e=>{if(touch&&e.pointerId===touch[2]){stop();identify(e.clientX,e.clientY)}touch=null});
 canvas.addEventListener('pointercancel',()=>{touch=null})
}
let p,span,scope=0;
const viewFor=(index,k)=>D.plates[index===21?42:index*2+k];
let cv=$('cast'),engine,slow=false,raf=0,spin=false,then=0,moving=false,panning=false,ratio=1,pose=0,side=0,filter=-1,tint=false,part=0;
let cam={key:'art',angle:0,pitch:0,focus:[-25,6.75,0],span:15,mask:(1<<26)-1,units:5,lit:-1,maxY:99,light:-39*rad,centerY:6.75,lightRadius:28,dark:false,flow:-1,detail:.4,unfold:0};
put('edition','第 '+D.meta.edition+' 版');
let all=(1<<26)-1;
function queue(){if(!$('model').hidden&&!raf&&engine)raf=requestAnimationFrame(draw)}
function draw(now){
 raf=0;if(!engine||$('model').hidden)return;
 if(spin){cam.angle+=limit(now-then,0,70)*.000319;then=now}
 let angle=(((cam.angle/rad)%360)+540)%360-180;
 put('angle','方位 '+dec(angle,0)+'°　俯仰 '+dec(cam.pitch/rad,0)+'°');
 try{engine(cam,moving||spin)}catch{fallback();return}
 if(spin)queue()
}
function resize(){
 if(!span)return;let [w,h]=span;
 
 cam.span=Math.max(h+5*cam.unfold,w*Math.max(cv.clientHeight,1)/Math.max(cv.clientWidth,1))*ratio;
 queue()
}
function stop(){spin=false;flag($('rotate'),false);put('rotate','环看')}
function drag(x,y,shift){
 stop();moving=true;
 if(panning||shift){
  const a=cam.angle,b=cam.pitch,i=[Math.cos(a),0,-Math.sin(a)],j=[-Math.sin(a)*Math.sin(b),Math.cos(b),-Math.cos(a)*Math.sin(b)];
  cam.focus=cam.focus.map((v,t)=>v+(y*j[t]-x*i[t])*cam.span/Math.max(cv.clientHeight,1))
 }else{cam.angle-=x*.0075;cam.pitch=limit(cam.pitch+y*.0067,-1.565,1.565)}
 queue()
}
function zoom(n){ratio=limit(ratio*n,.115,3.6);resize()}
function attach(){
 selectPiece(cv);gestures(cv,drag,zoom,()=>setPose(pose,side),()=>{moving=false;queue()});
 cv.onkeydown=e=>{const p={ArrowUp:[0,-9],ArrowDown:[0,9],ArrowLeft:[-9,0],ArrowRight:[9,0]}[e.key];
 if(p){drag(...p,e.shiftKey);moving=false}else if(['+','='].includes(e.key))zoom(.83);else if(e.key==='-')zoom(1.2);else if(e.key==='Home')setPose(pose,side);else return;e.preventDefault()}
}
function fallback(){
 if(!slow){slow=true;let c=cv.cloneNode(false);cv.replaceWith(c);cv=c;attach();
  try{engine=basinSoft(cv,{art:D.mesh});cv.dataset.render='cpu';put('engine','存档回读 · 软件绘制');resize();return}catch{}
 }
 engine=null;stop();cv.hidden=true;$('still').hidden=false;put('engine','存档正射图');
 for(let n of ['tbar','castSide','filter','lift','sun','tint','night']){if($(n).tagName==='DIV')$(n).hidden=true;else $(n).disabled=true}
 put('gesture','本机未能启用画布，可用右侧或下方的缩略图换看细部。')
}
function init(){
 if(engine||cv.hidden)return;
 attach();
 try{if(location.search.includes('soft'))throw Error();engine=basinGL(cv,{art:D.mesh},fallback);cv.dataset.render='gl';put('engine','Java 存档回读')}
 catch{fallback()}
}
function refresh(){
 let k=highlight>=0?highlight:filter>=0?filter:p.group;
 cam.units=p.zone===3?63:p.zone===2?(side?42:21):(1<<(2*p.zone+side));
 cam.mask=filter<0?all:(1<<filter);cam.lit=tint?k:-1;
 cam.unfold=Number($('lift').value)/100;cam.light=Number($('sun').value)*rad;
 cam.lampOrigin=p.zone<2?D.bases[p.zone*2+side].map((q,j)=>q+(j===1?6.5:0)):p.zone===2?[side?41:-41,8,0]:[0,8,0];
 cam.lightRadius=p.zone===3?77:p.zone===2?53:21;
 put('rise',dec(cam.unfold,2)+' 格');put('degrees',$('sun').value+'°');
 put('modelTag',(p.zone===3?'双线':name(side))+'　'+(filter<0?p.title:D.units[filter]));
 put('modelName',p.title);put('modelNote',notes[pose]);mark('castSide',side);
 flag($('tint'),tint);$('tint').disabled=k<0||cv.hidden;
 $('lift').disabled=cv.hidden||filter>=0||p.zone!==0;
 flag($('night'),cam.dark);$('live').classList.toggle('dusk',cam.dark);
 let num=D.mesh.parts.reduce((a,v,i)=>a+((cam.units>>i)&1?v:0),0),n=filter<0?num:ranges.reduce((a,v,i)=>a+((cam.units>>i)&1?v[filter].count:0),0);
 put('figures',filter<0?'当前视图含 '+fmt(n)+' 件。两侧门体共 9,862 件，另有台阶、石路、树篱和南墙等 6,677 个外露方块。':'本侧「'+D.units[filter]+'」共 '+fmt(n)+' 件。选「整组」恢复。');resize()
}
const scopeOf=i=>i<4?0:i<10?1:i<14||i===19||i===20?2:i<17?3:4,deck=[[0,1,2,3],[4,5,6,7,8,9],[10,19,20,11,12,13],[14,15,16],[17,18,21]];
function tabs(t){
 scope=t;mark('scopes',t);$('presets').replaceChildren();
 deck[t].forEach(i=>{let r=viewFor(i,side),bt=add('presets',r.title,()=>setPose(i,side),'细部/'+r.key);flag(bt,pose===i);bt.dataset.index=i})
}
function setPose(i,k=side){
 stop();forget();side=k;pose=i;p=viewFor(i,side);
 ratio=1;filter=-1;tint=false;$('filter').value='-1';
 span=p.span.slice();if(i===13)span[1]=17.58;
 cam.focus=p.focus.slice();cam.angle=p.angle*rad;cam.pitch=p.pitch*rad;
 $('lift').value=Math.round(p.lift*100);link('still','细部/'+p.key,p.title);
 tabs(scopeOf(i));refresh()
}
function isolate(n,k=side){
 if(n===-1){setPose(pose,k);return}
 setPose(best[n],k);filter=n;
 let j=ranges.findIndex((q,i)=>i%2===k&&q[n].count>0);
 if(j<0)throw Error('无此层 '+n);
 let {lo,hi}=ranges[j][n];
 cam.focus=lo.map((x,i)=>(x+hi[i])/2);
 let dx=hi[0]-lo[0],dy=hi[1]-lo[1],dz=hi[2]-lo[2],a=Math.hypot(dx,dz);
 cam.pitch=rad*(j>=4?60:n===6||n===10?-5:7);cam.angle=rad*((k?-1:1)*(j<2?29:j<4?n===19||n===20?147:-17:9));
 span=[a*1.145,Math.max(1.8,1.22*dy+Math.abs(a*Math.sin(cam.pitch)))];
 $('lift').value=0;$('filter').value=n;refresh();reveal('presets')
}
$('filter').add(new Option('整组','-1'));
D.units.forEach((n,i)=>$('filter').add(new Option(n,String(i))));
$('filter').onchange=e=>isolate(+e.target.value);
['全门','柱与券','檐与冠','后夹门','两条路'].forEach((s,i)=>add('scopes',s,()=>{setPose(deck[i][0],side);reveal('presets')}));
pair('castSide',k=>{if(filter<0)setPose(pose,k);else isolate(filter,k)});
act('less',()=>zoom(1.24));act('more',()=>zoom(.79));act('fit',()=>setPose(pose,side));
act('rotate',()=>{spin=!spin;then=performance.now();flag($('rotate'),spin);put('rotate',spin?'暂停':'环看');queue()});
act('dragMode',()=>{panning=!panning;flag($('dragMode'),panning)});
act('night',()=>{cam.dark=!cam.dark;refresh()});
act('tint',()=>{tint=!tint;refresh()});
$('sun').oninput=refresh;$('lift').oninput=()=>{let h=$('lift').value;if(pose!==13){setPose(13,side);$('lift').value=h}forget();refresh()};
let hand=0,point=20,marks=true,epoch=0,oblique=false;
let historic=false,remembered=null;
const current=()=>historic?D.changes.before:D.plots;
const activePlots=()=>oblique?current().map(p=>({...p,...p.perspective,points:p.points.map(t=>({...t,project:t.project2,offset:t.offset2,nearest:t.nearest2,first:t.first2}))})):current();
const edition=()=>historic?47:48;
function version(old){
 if(old===historic)return;
 if(old&&point>35){remembered=point;point=hand?15:14}
 if(!old&&remembered!==null){point=remembered;remembered=null}
 historic=old;plotSide(hand)
}
act('prevEd',()=>version(true));act('thisEd',()=>version(false));
act('sidePoint',()=>{historic=false;remembered=null;point=36;marks=true;plotSide(hand)});
act('frontPoint',()=>{remembered=null;marks=true;pick(10)});
function compareValue(){
 const a=D.changes.results.summaries[hand*2+Number(oblique)],pair=p=>dec(p[0][0])+' → '+dec(p[1][0]),field=oblique?'offset2':'offset';
 put('commonOffset',pair(a.common));put('tabOffset',pair(a.tabs));put('endOffset','— → '+dec(a.end[0]));
 let q=point<36?D.changes.before[hand].points[point][field]:null,n=D.plots[hand].points[point][field];
 let change=q===null?'第 47 版未建此片，表中留空。四片自转角向后数，背向画面的一端依对称推定。':
   point<2?'用来确定画框，两版都不计入统计。':
   Math.abs(q-n)<.001?'这点的几何位置与上版相同。':'第 47 版 '+dec(q)+' → 第 48 版 '+dec(n)+'，偏差'+(n<q?'减小 ':'增大 ')+dec(Math.abs(q-n))+' 像素。';
 if(historic&&remembered!==null)change='旧版没有侧饰，先看转角前的第九片。切回第 48 版可回到侧饰。';
 put('changePoint',change);put('inkVersion','第 '+edition()+' 版');
 flag($('frontPoint'),point>=10&&point<16);flag($('sidePoint'),point>=36)
}
act('parallel',()=>{oblique=false;plotSide(hand)});
act('perspective',()=>{oblique=true;plotSide(hand)});
$('locate').addEventListener('click',()=>{
 let t=D.plots[hand].points[point];
 if(point<2){setPose(1,hand);return}
 setPose(point>35?19:best[t.group],hand);cam.focus=t.point.map((x,j)=>(x-D.mesh.origin[j])*(j===1?1:-1));
 span=[4.64,3.65];cam.angle=(hand?-1:1)*(point>35?-46:29)*rad;cam.pitch=point>35?-.11:.021;
 highlight=t.group;tint=true;put('item','第 '+(point+1)+' 点 · '+t.label);put('location','位置取自构件设计锚点，中心高 '+dec(t.point[1],3)+' 格。');refresh()
});
const toneA='#b33719',toneB='#006d79';
function paperSize(){
 if($('compare').hidden)return;
 let p=activePlots()[hand],wrap=$('paper'),r=Math.min((wrap.clientHeight-67)/p.height,wrap.clientWidth/p.width);
 Object.assign($('fitFrame').style,{width:r*p.width+'px',height:r*p.height+'px'})
}
function alphas(k){
 $('alpha').value=k;put('opacity',k+'%');$('tracing').style.opacity=k/100;
 for(let [id,t]of [['original',0],['projection',100],['overlay',46]])flag($(id),t===k)
}
function plotSide(n){
 hand=n;const p=activePlots()[n];mark('plotSide',n);put('plotTag',name(n)+' · 第 '+edition()+' 版');flag($('prevEd'),historic);flag($('thisEd'),!historic);
 Array.from($('points').children).forEach((el,j)=>el.hidden=historic&&j>35);$('ticks').setAttribute('viewBox','0 0 '+p.width+' '+p.height);
 link('print','图证/'+p.source,name(n)+'铜版');link('tracing','细部/'+p.key,name(n)+'模型投影');
  flag($('parallel'),!oblique);flag($('perspective'),oblique);
  put('scale',oblique?'视距 '+dec(p.eye)+' 格 · 焦距 '+dec(p.f,0)+' 像素':'每格 '+dec(p.scale)+' 像素 · 俯角 '+dec(p.pitch)+'°');
  let max=p.points.reduce((a,b)=>a.offset>b.offset?a:b);
  put('fitNote',name(n)+' · '+(oblique?'局部透视':'平行投影')+'，'+(p.points.length-2)+' 点中位距离 '+dec(p.median)+' 像素。最大为'+max.label+'，相距 '+dec(max.offset)+' 像素。第 1、2 点仅用于定框。')
 paperSize();pick(point)
}
function symbol(o,a,b,r){
 vector(o,'line',{x1:a[0],y1:a[1],x2:b[0],y2:b[1],stroke:'#fff8ed','stroke-width':3*r});
 vector(o,'line',{x1:a[0],y1:a[1],x2:b[0],y2:b[1],stroke:'#47372a','stroke-width':1.4*r});
 vector(o,'circle',{cx:a[0],cy:a[1],r:7*r,fill:'none',stroke:'#fffdf5','stroke-width':6*r});
 vector(o,'circle',{cx:a[0],cy:a[1],r:7*r,fill:'none',stroke:toneA,'stroke-width':3.4*r});
 vector(o,'rect',{x:b[0]-5*r,y:b[1]-5*r,width:10*r,height:10*r,fill:toneB,stroke:'#fff','stroke-width':1.6*r})
}
function drawPoints(){
 const p=activePlots()[hand],top=$('ticks');top.replaceChildren();flag($('marks'),marks);if(!marks)return;
 for(let t of [...p.points.filter(a=>a.id!==point),p.points[point]]){
  let hot=t.id===point,grp=vector(top,'g',{'data-id':t.id,opacity:hot?1:.87});
  vector(grp,'title',{},(t.id+1)+'　'+t.label);
  let [x,y]=t.source;
  if(hot){
   let sign=x>p.width*.58?-1:1,edge=x+sign*99;
   vector(grp,'path',{d:'M'+x+' '+(y-13)+' l'+sign*23+' -24 H'+edge,fill:'none',stroke:'#fffbec','stroke-width':5});
   vector(grp,'path',{d:'M'+x+' '+(y-13)+' l'+sign*23+' -24 H'+edge,fill:'none',stroke:'#183c35','stroke-width':2.6});
   vector(grp,'rect',{x:edge-(sign<0?138:0),y:y-60,width:138,height:46,rx:2,fill:'#143f36'});
   vector(grp,'text',{x:edge+sign*69,y:y-28,'font-size':24,fill:'#fffce9','text-anchor':'middle'},t.label);
   symbol(grp,t.source,t.project,1.37)
  }else{
   vector(grp,'circle',{cx:x,cy:y,r:5.9,fill:toneA,stroke:'#fffdf0','stroke-width':2.3})
  }
  vector(grp,'circle',{cx:x,cy:y,r:16,fill:'transparent'});
  grp.onclick=()=>pick(t.id)
 }
}
async function macro(t){
 let rev=++epoch;
 try{await Promise.all([$('print').decode(),$('tracing').decode()])}catch{if(rev===epoch)msg('图版未能载入，请保留洋门与夹道文件夹。');return}
 if(rev!==epoch)return;
 let x=(t.source[0]+t.project[0])/2,y=(t.source[1]+t.project[1])/2;
 for(let j=0;j<2;j++){
  let c=$(j?'modelInk':'ink'),a=c.getContext('2d'),w=c.width,h=c.height,r=Math.min(2.38,135/Math.max(1,Math.abs(t.project[1]-t.source[1])));
  a.fillStyle='#f1ecdf';a.fillRect(0,0,w,h);a.drawImage($(j?'tracing':'print'),x-w/(2*r),y-h/(2*r),w/r,h/r,0,0,w,h);
  let q=j?t.project:t.source,X=(q[0]-x)*r+w/2,Y=(q[1]-y)*r+h/2;
  a.lineWidth=2.2;a.beginPath();a.moveTo(X,0);a.lineTo(X,Y-14);a.moveTo(X,Y+14);a.lineTo(X,h);a.strokeStyle='#fffff4da';a.stroke();
  a.beginPath();if(j)a.rect(X-9,Y-9,18,18);else a.arc(X,Y,11,0,2*Math.PI);
  a.strokeStyle='#fffaef';a.lineWidth=7;a.stroke();a.strokeStyle=j?toneB:toneA;a.lineWidth=4;a.stroke()
 }
}
function pick(i){
 let list=activePlots()[hand].points;if(i!==point)remembered=null;point=(i+list.length)%list.length;compareValue();let t=list[point],sig=n=>(n>0?'+':'')+dec(n);
 mark('points',point);put('pointTitle',String(point+1).padStart(2,'0')+'　'+t.label);
 put('dx','横向 '+sig(t.project[0]-t.source[0]));put('dy','纵向 '+sig(t.project[1]-t.source[1]));put('delta','相距 '+dec(t.offset)+' 像素');
 put('pointNote',t.note);let q=D.plots[hand];put('sourceXY','原图 ('+(q.rect[0]+t.source[0])+', '+(q.rect[1]+t.source[1])+')　·　'+(t.first<0?'投影在轮廓边缘':'首件 '+t.nearest+' #'+t.first));drawPoints();macro(t)
}
D.plots[0].points.forEach((p,i)=>add('points',String(i+1).padStart(2,'0')+' '+p.label,()=>{marks=true;pick(i)}));
pair('plotSide',plotSide);
act('nextPoint',()=>pick(point+1));act('backPoint',()=>pick(point-1));act('marks',()=>{marks=!marks;drawPoints()});
act('original',()=>alphas(0));act('projection',()=>alphas(100));act('overlay',()=>alphas(46));
$('alpha').oninput=e=>alphas(+e.target.value);act('seeRef',()=>showRef(hand?8:7));
const routes=D.route,tags=['御道','篱前','阶下','台上','门中','坡脚','弧阶','夹门','门后','堂前'];
let slot=34,way=0,light='java',step=0,xyDot,under,probe,stepLine,chartDir=-1;
const px=(point)=>[380+(D.plan.origin[0]-point[0]-.5)*760/D.plan.width,215+(D.plan.origin[1]-point[2]-.5)*760/D.plan.width],
      profile=(idx)=>[38+idx*699/routes[way].steps,99-(routes[way].path[idx][1]-69)*15];
function chart(){
 chartDir=way;
 const route=routes[way],m=$('walkmap'),h=$('heights');
 m.replaceChildren();h.replaceChildren();
 put('trackHead',(way?'西':'东')+'线　·　'+route.steps+' 步');put('stepHead','第 '+route.no+' 线　/　沿路看门');
 put('trail','/function ygates:trail/'+(way?'w':'e'));
 put('walkIn',D.supports[way].go[0]);put('walkOut',D.supports[way].go[1]);
 $('distance').max=route.steps;
 vector(m,'image',{href:dir+'门径.webp',x:0,y:0,width:760,height:430});
 vector(m,'rect',{x:0,y:0,width:760,height:430,fill:'#f6edd7',opacity:.21});
 for(let d of [1-way,way]){
  let points=routes[d].path.map(p=>px(p).join(',')).join(' '),active=d===way;
  for(let j of [0,1]){
   let line=vector(m,'polyline',{points,fill:'none',stroke:j?(active?'#007367':'#443929'):'#fff9e6','stroke-width':j?(active?5:3):8,'stroke-linejoin':'round','stroke-linecap':'round',opacity:active?1:.77});
   line.style.cursor='pointer';line.onclick=()=>{if(!active)flip(d)}
  }
 }
 for(let [x,y,title,len] of [[380,25,'南 · 泽兰堂',126],[380,405,'北 · 大水法',126],[53,402,'东',42],[707,402,'西',42],[380,211,'御座',66]]){
  vector(m,'rect',{x:x-len/2,y:y-16,width:len,height:31,rx:4,fill:'#163b34','fill-opacity':.85});
  vector(m,'text',{x,y:y+6,fill:'#fff9e9','font-size':18,'text-anchor':'middle'},title)
 }
 // 相邻的转折间距只有一到两格，用引线把标记移到路径两边。
 const slope=way?-1:1,offsets=[[0,-31],[-1,34],[-31,13],[-35,-28],[32,24],[-31,-9],[-28,14],[39,0],[-29,-15],[-47,-18]];
 route.stops.forEach((v,i)=>{
  let [x,y]=px(route.path[v]),cx=x+slope*offsets[i][0],cy=y+offsets[i][1];
  let g=vector(m,'g',{'data-stop':i,role:'button',tabindex:0,'aria-label':(i+1)+' '+tags[i]});
  vector(g,'title',{},tags[i]+' · 第 '+v+' 步');
  vector(g,'path',{d:'M'+x+' '+y+' L'+cx+' '+cy,stroke:'#282719','stroke-width':2});
  vector(g,'circle',{cx:x,cy:y,r:3.8,fill:'#ffdf83',stroke:'#32342c','stroke-width':1});
  vector(g,'circle',{cx,cy,r:14.1,fill:'#fff9eb',stroke:'#87502b','stroke-width':1.8});
  vector(g,'text',{x:cx,y:cy+6,'font-size':17,fill:'#753412','font-weight':600,'text-anchor':'middle'},i+1);
  g.onclick=()=>selectStop(i);g.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();selectStop(i)}}
 });
 xyDot=vector(m,'g',{'pointer-events':'none'});vector(xyDot,'circle',{r:10,fill:'#dc4e2f',stroke:'#fffcea','stroke-width':2.8});vector(xyDot,'circle',{r:3.1,fill:'white'});
 for(let y of [69,71,74]){
  let v=99-(y-69)*15;
  vector(h,'path',{d:'M38 '+v+' H744',stroke:'#b7ad95','stroke-width':1,'stroke-dasharray':'4 4'});
  vector(h,'text',{x:5,y:v+5,'font-size':17,fill:'#664c31'},y)
 }
 let path='M38 99';
 route.path.forEach((p,i)=>{let [x,y]=profile(i);path+=' H'+x+' V'+y});
 vector(h,'path',{d:path+' V100 H38Z',fill:'#c4e4d5'});
 vector(h,'path',{d:path,fill:'none',stroke:'#14594c','stroke-width':3});
 for(let [i,l] of [[57,'洋门'],[89,'夹门']]){
  let [x,y]=profile(i);vector(h,'text',{x,y:y-9,'text-anchor':'middle',fill:'#415349','font-size':17},l)
 }
 probe=vector(h,'g',{});stepLine=vector(h,'path',{stroke:'#a74326','stroke-width':2});vector(probe,'circle',{r:7,fill:'#b3462b',stroke:'#fff','stroke-width':2});h.append(probe)
}
function cursor(i){
 if(chartDir!==way)chart();const route=routes[way];step=limit(Math.round(i),0,route.steps);
 let q=route.path[step],last=route.path[Math.max(0,step-1)],d=q[1]-last[1];
 let title=step<=34?'沿北侧弧道':step<=40?'门前坡脚':step<54?'登十级石阶':step<63?'穿洋门':step<=76?'沿门后下坡':step<83?'至南墙':step<=86?'上四级弧阶':step<=92?'穿夹门':step<=96?'下阶':step===route.steps?'泽兰堂北月台阶下':'转向泽兰堂';
 put('now','第 '+step+' 步　/　'+route.steps);put('stageName',title+(d?(d>0?' · 上半格':' · 下半格'):''));put('stepLoc','脚位 '+q.join(' · '));
 let tile=D.supports[way].solids[step],zn={cut_sandstone:'切制砂岩',polished_andesite:'磨制安山岩',smooth_quartz:'平滑石英块',cut_sandstone_slab:'切制砂岩台阶',smooth_quartz_slab:'平滑石英台阶',smooth_stone:'平滑石头',polished_diorite:'磨制闪长岩'};
 put('floorName',zn[tile]+' · '+tile);put('match',slot>=34?'上图为建筑取景':step===D.frames[slot].station?'与上图同一脚位':'上图站在第 '+D.frames[slot].station+' 步');
 $('distance').value=step;mark('stops',route.stops.indexOf(step));xyDot.setAttribute('transform','translate('+px(q).join(' ')+')');
 let [x,y]=profile(step);probe.setAttribute('transform','translate('+x+' '+y+')');stepLine.setAttribute('d','M'+x+' 9 V110');
 $('prevStep').disabled=step===0;$('nextStep').disabled=step===route.steps
}
function selectStop(i){
 let n=routes[way].stops[i],best=0;
 for(let j=1;j<17;j++)if(Math.abs(D.frames[way*17+j].station-n)<Math.abs(D.frames[way*17+best].station-n))best=j;
 station(way*17+best);cursor(n)
}
function readHeight(e){
 let box=$('heights').getBoundingClientRect();cursor(((e.clientX-box.left)*760/box.width-38)/699*routes[way].steps)
}
$('heights').onpointerdown=e=>{e.currentTarget.setPointerCapture(e.pointerId);readHeight(e)};
$('heights').onpointermove=e=>{if(e.currentTarget.hasPointerCapture(e.pointerId))readHeight(e)};
$('distance').oninput=e=>cursor(+e.target.value);
act('prevStep',()=>cursor(step-1));act('nextStep',()=>cursor(step+1));
function photo(mode){
 light=mode;let t=D.frames[slot],path='机位/'+t.key+'-'+mode;
 let label={java:'Java 日景',plain:'总装方块',eve:'Java 暮景'}[mode];link('scene',path,$('station').textContent+' · '+label);$('full').href=dir+path+'.webp';
 mark('modes',t.modes.indexOf(mode));$('view').classList.toggle('square',slot===34||slot===38);
 put('limits',(slot<34?'依据玩家眼高和朝向绘制，水平视场 '+t.fov+'°。':'此图用于观察建筑关系，游戏菜单不设此站。')+
 (mode==='plain'?'总装保留可编辑方块，这一视图关闭了 Java 展示实体。':'光影为离线模拟。'))
}
function station(j){
 slot=j;let t=D.frames[j],real=j<34;
 way=t.side;
 put('station',(real?t.name+' · ':name(way)+' · ')+t.title);put('desc',t.note);
 mark('stepSide',way);mark('spots',real?j%17:-1);mark('roof',real?-1:(j-34)%4);
 $('modes').replaceChildren();
 t.modes.forEach(k=>add('modes',{java:'日景',plain:'方块总装',eve:'暮景'}[k],()=>photo(k)));
 photo(light);$('cmd').parentNode.hidden=!real;
 put('cmd',real?t.cmd:'');put('pos',real?'脚下 '+t.foot.join(' · ')+'　水平 '+t.yaw+'°　俯仰 '+t.pitch+'°':'辅助取景　'+t.eye.map(v=>dec(v,2)).join(' · '));
 put('target',real?'第 '+t.station+' 步 · 首个命中为'+t.target.item+'　'+t.target.n+' / 25 条视线':'取景目标　'+t.aim.map(v=>dec(v)).join(' · '));
 cursor(real?t.station:[40,69,96,20][(j-34)%4])
}
function flip(k){station(slot<34?k*17+(slot%17):34+k*4+(slot-34)%4)}
tags.forEach((s,i)=>add('stops',(i+1)+' '+s,()=>selectStop(i)));
pair('stepSide',flip);
D.frames.slice(0,17).forEach((t,i)=>add('spots',i===16?'门扇方心':t.title,()=>station(way*17+i)));
D.frames.slice(34,38).forEach((t,i)=>add('roof',t.title,()=>station(34+way*4+i)));
act('last',()=>station(way*17+(slot>=34?16:(slot+16)%17)));
act('next',()=>station(way*17+(slot>=34?0:(slot+1)%17)));
let ref=0,factor=1,ox=0,oy=0;
const book=$('book'),im=$('originalArt');
function refScale(){const [w,h]=D.refs[ref].sizes;return Math.min(book.clientWidth/w,book.clientHeight/h)}
function artDraw(){
 if($('plates').hidden)return;
 let [w,h]=D.refs[ref].sizes,W=book.clientWidth,H=book.clientHeight,r=refScale()*factor,dx=Math.max(0,(w*r-W)/2),dy=Math.max(0,(h*r-H)/2);
 ox=limit(ox,-dx,dx);oy=limit(oy,-dy,dy);
 im.style.width=w+'px';im.style.height=h+'px';im.style.transform='translate('+(W/2-w*r/2+ox)+'px,'+(H/2-h*r/2+oy)+'px) scale('+r+')'
}
function reset(){ox=oy=0;factor=1;artDraw()}
function magnify(k,e){
 let r=limit(factor/k,1,13),m=r/factor,box=book.getBoundingClientRect(),x=e?e.clientX-box.left-box.width/2:0,y=e?e.clientY-box.top-box.height/2:0;
 ox=ox*m+x*(1-m);oy=oy*m+y*(1-m);factor=r;artDraw()
}
gestures(im,(x,y)=>{ox+=x;oy+=y;artDraw()},magnify,reset);
function showRef(i){
 let p=D.refs[i];ref=i;mark('evidence',i);put('title',p.title);put('paperNote',p.note);put('plateNo',(i+1)+' / '+D.refs.length);
 link('originalArt','图证/'+p.key,p.title);$('download').href=im.src;put('filename',p.filename);
 put('folio','原件 '+pad(p.book)+(p.page?'　文件第 '+p.page+' 页':'　单幅'));
 put('rect','原图 '+p.sourceSizes.join(' × ')+'　截取范围 ['+p.rect.join(', ')+']　所附图版 '+p.sizes.join(' × ')+' 像素');
 $('allPages').href='资料回查.html#'+pad(p.book);reset()
}
D.refs.forEach((p,i)=>add('evidence',p.title,()=>showRef(i),'图证/'+p.key));
act('artFit',reset);act('actual',()=>{factor=Math.max(1,1/refScale());ox=oy=0;artDraw()});act('artLess',()=>magnify(1.37));act('artMore',()=>magnify(.72));
function layout(){if(!$('model').hidden)resize();paperSize();artDraw()}
function page(){
 let key=location.hash.slice(1);if(!['model','compare','walk','plates'].includes(key))key='model';
 stop();for(let s of document.querySelectorAll('main section'))s.hidden=s.id!==key;
 for(let a of $('tabs').children){if(a.hash==='#'+key)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')}
 if(key==='model')init();layout();window.scrollTo({top:0,left:0,behavior:'instant'})
}
for(let a of document.querySelectorAll('a[href^="#"]'))a.addEventListener('click',e=>{e.preventDefault();if(location.hash!==a.hash)history.pushState({},'',a.hash);page()});
window.addEventListener('hashchange',page);window.addEventListener('resize',layout);
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
if('ResizeObserver'in window){let ro=new ResizeObserver(layout);for(let id of ['paper','live','book'])ro.observe($(id))}
window.addEventListener('load',()=>{if(location.hash)requestAnimationFrame(()=>window.scrollTo(0,0))});
setPose(0);plotSide(0);alphas(46);station(34);showRef(0);page();
})();
