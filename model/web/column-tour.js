'use strict';
(()=>{
const D=columnDoc, $=id=>document.getElementById(id), put=(id,s)=>$(id).textContent=s,show=(id,f=true)=>$(id).hidden=!f;
const tabNames={model:'立体细看',album:'同位对照',papers:'原册图证',routes:'循路入园'},keys=Object.keys(D.rooms),asset='四华表/';
const btn=(where,caption,cb)=>{let e=document.createElement('button');e.type='button';e.textContent=caption;e.onclick=cb;$(where).appendChild(e);return e};
const press=(e,value)=>e.setAttribute('aria-pressed',String(!!value)), choose=(where,index)=>Array.from($(where).children).forEach((e,i)=>press(e,i===index));
const opts=(id,entries)=>entries.forEach((v,n)=>$(id).add(new Option(v,n)));
const clamp=(n,a,b)=>Math.max(a,Math.min(b,n)),deg=Math.PI/180;
let mode='model',g=null,s,activeLayer=-1,glOK=true,vN=0,vType='java',sourceNo=0,lines=true,routeNo=0,reverse=false,zoomWidth=700;
function tab(id){
 mode=id;
 for(const name in tabNames)show(name,name===mode);
 choose('tabs',Object.keys(tabNames).indexOf(mode));
 if(mode==='model')redraw();if(mode==='papers')fitplate();
 if(mode==='routes')updateWalk();
}
for(let key in tabNames)btn('tabs',tabNames[key],()=>tab(key));
const descriptions={
 pillar:['石作　/　华表','蟠龙穿云','按通高约八米、柱围三百一十六厘米放样。四柱各有一块大云板和一块翘起的小云尾。点下方细看石座、龙首与顶兽。',[['16','通高 · 格'],['2.48','座高 · 格'],['1,135','细件 · 件']],0,'whole',1],
 west:['碑亭　/　殿前','檐下两道环路','八根外柱托起下檐，红槅向内退两格。移去上部屋顶，就能从南面看清抱柱和两圈环道。',[['15','台宽 · 格'],['8','外檐柱'],['5','踏面 · 格']],12,'s11',2],
 east:['碑亭　/　殿前','石碑与红槅','同西亭隔中轴相望。三格宽门口通向亭心的五格宽碑座。座首与灯具据画意补形，缺少能逐行核对的拓本，保留素面。',[['23','棂格 · 每层'],['3','门口 · 格'],['5','碑座 · 格']],13,'s13',2],
 court:['南坪　/　平面','四柱夹三坊','按两版平面收窄横向、加深纵向。四柱柱心距为七十五乘七十一格。南北两排中线在牌坊以南六格，留出原坡脚和路口。',[['75','横距 · 格'],['71','纵距 · 格'],['6','轴差 · 格']],5,'air-south',1],
 doors:['北院　/　券门','三券与双麒麟','三孔券门的南面有两只石麒麟。身高约一百七十四厘米，座高约九十八厘米，体量取半格。头向南，未判雌雄。',[['3','券洞'],['3.5','兽身 · 格'],['2','座高 · 格']],11,'s9',6],
 wood:['南院　/　木坊','明间与次间','南面木坊居中。东西两坊相对，柱心跨距取五、十、五格。在俯视图中可以辨出夹在两者之间的横向道路。',[['5','次间 · 格'],['10','明间 · 格'],['60','东西距 · 格']],9,'air-north',4]};
const styles={pillar:[19.86,8,12,13,7,18],west:[34,12,24,31,18,27],east:[34,12,24,-31,18,27],court:[138,4,90,19,57,38],doors:[72,8,56,18,30,34],wood:[83,7,63,21,43,31]};
const detailTips=['八角座上下枋错开，束腰内收。游戏碰撞以整格为界。','上下莲瓣夹住束腰。瓣数与转折依八面分排。','周长取六点三二格，以二十四边形近圆。数值指柱芯，不含浮出石面的龙身。','沿原址照片的柱心读三个高度，再分别绕柱。两种旋转方向分置东西排，各柱归属推拟。','卷云依柱面转折，疏密和各朵形状由石纹补足。','面、目和须从照片明暗补出。分爪、角形、吻部细节为推拟。','大端主孔上下露空，孔数取石纹意象，仍不能确定旧制。','小端上翘。配对照可见深色石面与亮起的外缘。','重叠轮盘兜住顶兽，短小的菱格点出承盘中带。','重心落在承盘。足、尾和鬣毛近看均有空隙。'];
const category=()=>s.key.length===2?'pillar':s.key, desc=()=>descriptions[category()];
function fallback(){
 glOK=false;show('view',false);show('fallback');show('actions',false);show('pivot',false);show('gltools',false);
 $('fallback').src=asset+'景/'+desc()[5]+'-java.webp';put('describe','立体绘制不可用，显示对应视图');
}
function redraw(fast=false){
 if(mode!=='model')return;
 if(!glOK){fallback();return}
 try{
 if(!g)g=columnGL($('view'),D.rooms,fallback);
 g(s,fast);$('stage').classList.toggle('night',s.dark);
 }catch(error){console.warn(error);fallback()}
}
function position(a,e,f,z){
 s.angle=a*deg;s.pitch=e*deg;s.focus=f.slice();s.span=z;redraw();
}
function reset(){
 const [span,y,,a,e]=styles[category()];
 const ratio=$('stage').clientWidth/Math.max(1,$('stage').clientHeight);
 let width={pillar:6.7,west:34,east:34,court:150,wood:114,doors:101}[category()];
 s.homeSpan=Math.max(span,width/Math.max(.46,ratio));
 position(a,e,[0,y,0],s.homeSpan)
}
function detail(){
 const on=activeLayer>=0;
 s.lit=on&&s.part<0?activeLayer:-1;
 $('only').disabled=!on;put('only',s.part>=0?'复原':'单看');press($('only'),s.part>=0);
 put('detail',on?detailTips[activeLayer]+'　'+D.rooms[s.key].layers[activeLayer]+' 件。':
 category()==='pillar'?'四柱按旧照与移存照作两种斜向。方向、云眼与顶兽细部为推拟。':'剖看按构件中心高度分层。断面用以辨认格局，拆开的状态只在本页显示。');
}
function cut(h){
 s.maxY=h;put('current','Y '+(h+69));$('height').value=h;
}
function preset(a){
 for(let b of $('pivot').children)press(b,b.textContent===a);
 if(a==='全貌'){layer(-1);cut(styles[category()][5]);reset();return}
 if(category()==='pillar'){
  const side=['ne','se'].includes(s.key)?-1:1;
  const [ya,pe,x,y,z,sz,width]={正面:[0,0,0,8,0,19.82,6.1],背面:[180,1,0,8,0,19.82,6.1],座脚:[33,14,0,1.45,0,4.7,5.6],盘龙:[-21,5,0,7.26,0,7.9,4.2],云板:[0,-1,0,11.12,0,4.35,5.95],顶兽:[-14,7,0,14.94,0,3.15,3.94]}[a];
  layer(-1);split(0);
  position(ya*side,pe,[x,y,z],Math.max(sz,width*$('view').clientHeight/$('view').clientWidth));return
 }
 const [span,y,,az,el,cap]=styles[category()];
 const cap1={台基:1,碑座:4,槅窗:7,下檐:13,俯看:cap,南面:cap,柱网:7,西望:cap,穿券:11}[a];
 cut(cap1);const top=['台基','碑座','俯看','柱网'].includes(a);
 position(top?0:a==='南面'?0:a==='西望'?-78:az,top?89.99:a==='南面'?0:37,[0,top?0:Math.min(y,cap1*.49),0],s.homeSpan*(top?.94:1))
}
function layer(v){activeLayer=v;$('layer').value=v+1;s.part=-1;detail();if(v>=0){let y=[1.23,1.23,8,7.4,8,8.65,11.48,11.15,14.1,15.2][v],a=[5,5,15,9.5,14,10,6,6,4,3.4][v];s.split=0;put('amount','0%');$('explode').value=0;s.focus=[0,y,0];s.span=Math.max(a,(v===6||v===7?6.6:4.7)*canvas.clientHeight/canvas.clientWidth)}redraw()}
function split(p){s.split=p*.02;$('explode').value=p;put('amount',p+'%');redraw()}
function pickModel(key){
 const meta=D.rooms[key];s={key,lit:-1,part:-1,split:0,light:-49*deg,dark:false,detail:1};
 let type=category(),style=styles[type],isCol=type==='pillar';
 s.centerY=style[1];s.lightRadius=style[2];s.maxY=style[5];
 choose('models',keys.indexOf(key));put('model-title',meta.title);
 put('describe',meta.n.toLocaleString('en-US')+' 件  ·  '+meta.org.join(' / '));
 let [label,title,intro,stats]=desc();put('stage-label',label);put('stage-title',title);put('intro',intro);
 $('facts').innerHTML=stats.map(([a,b])=>'<div><strong>'+a+'</strong><span>'+b+'</span></div>').join('');
 $('pivot').replaceChildren();
 let sets=isCol?['全貌','正面','背面','座脚','盘龙','云板','顶兽']:['west','east'].includes(type)?['全貌','南面','下檐','槅窗','碑座','台基','俯看']:['全貌','俯看','南面',type==='doors'?'穿券':'柱网','西望'];
 for(let n of sets)btn('pivot',n,()=>preset(n));
 choose('pivot',0);show('layerbox',isCol);show('sliceBox',!isCol);$('height').max=s.maxY;
 $('light').value=-49;press($('dusk'),false);activeLayer=-1;$('layer').value=0;$('explode').value=0;
 put('amount','0%');put('help','拖动旋转，滚轮缩放。按住 Shift 拖动平移，双击归位。');
 cut(s.maxY);detail();reset()
}
for(const name of keys)btn('models',D.rooms[name].title,()=>pickModel(name));
opts('layer',['全部叠合',...D.layers]);
$('layer').onchange=e=>layer(+e.target.value-1);
$('only').onclick=()=>{s.part=s.part===activeLayer?-1:activeLayer;detail();redraw()};
$('explode').oninput=e=>{let n=+e.target.value;if(n>0&&s.span<28){s.focus=[0,8,0];s.span=28.1;}split(n)};
$('height').oninput=e=>{cut(+e.target.value);redraw()};
$('light').oninput=e=>{s.light=e.target.value*deg;redraw()};
$('dusk').onclick=()=>{s.dark=!s.dark;press($('dusk'),s.dark);redraw()};
$('home').onclick=()=>pickModel(s.key);
function zoom(a){s.span=clamp(s.span*a,.72,360);redraw()}
$('more').onclick=()=>zoom(.77);$('less').onclick=()=>zoom(1.3);
let last=null;const canvas=$('view');
canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);last=[e.clientX,e.clientY]};
canvas.onpointermove=e=>{if(!last)return;let u=e.clientX-last[0],v=e.clientY-last[1];last=[e.clientX,e.clientY];
 if(e.shiftKey||e.buttons===2){
 let a=s.angle,b=s.pitch,k=s.span/canvas.clientHeight;
 s.focus[0]+=k*(-Math.cos(a)*u-Math.sin(a)*Math.sin(b)*v);
 s.focus[1]+=k*Math.cos(b)*v;s.focus[2]+=k*(Math.sin(a)*u-Math.cos(a)*Math.sin(b)*v)
 }else{s.angle-=u*.009;s.pitch=clamp(s.pitch+v*.009,-1.57,1.57)}
 redraw(true)};
canvas.oncontextmenu=e=>e.preventDefault();canvas.onpointercancel=canvas.onpointerup=()=>{last=null;redraw()};
canvas.ondblclick=()=>pickModel(s.key);canvas.onwheel=e=>{e.preventDefault();zoom(Math.exp(Math.sign(e.deltaY)*.117))};
canvas.onkeydown=e=>{if(!['ArrowUp','ArrowDown','ArrowLeft','ArrowRight','Home','+','-','='].includes(e.key))return;e.preventDefault();
 if(e.key==='Home')return pickModel(s.key);if(e.key==='-'||e.key==='+'||e.key==='=')return zoom(e.key==='-'?1.2:.83);
 if(e.key==='ArrowUp'||e.key==='ArrowDown')s.pitch=clamp(s.pitch+(e.key==='ArrowUp'?1:-1)*.12,-1.57,1.57);
 else s.angle+=e.key==='ArrowLeft'?-.12:.12;redraw()};
const src=(r,v='java')=>asset+'景/'+r.key+'-'+v+'.webp',getView=k=>D.views.find(r=>r.key===k);
const pickView=k=>{let ix=D.views.findIndex(r=>r.key===k);if(ix<0)return;album(ix);tab('album')};
$('views').onclick=()=>pickView(desc()[5]);
$('refs').onclick=()=>{paper(desc()[4]);tab('papers')};
$('path').onclick=()=>{walk(desc()[6]);tab('routes')};
const named={java:'本版',site:'总装方块',old:'第 29 版',dusk:'暮色'};
opts('vsel',D.views.map((q,i)=>String(i+1).padStart(2,'0')+'　'+q.title));
function slide(n){
 $('compare').value=n;put('pct',n+'%');
 $('cut').style.clipPath='inset(0 '+(100-n)+'% 0 0)';$('bar').style.left=n+'%';
}
function variant(k){
 let q=D.views[vN];vType=k;
 choose('variants',q.variants.indexOf(k));
 let active=k!=='java';for(let key of ['sweep','bar','cut'])show(key,active);
 if(!active)return;
 $('cut').src=src(q,k);$('bar').dataset.left=named[k];
 put('ahelp',({site:'左为这一版的总装格网，右为带细件的 Java 世界。',old:'左为第 29 版，右为本版。观察者位置、视野和方向相同。',dusk:'左为同一取景的暮色，右为白天。照明只作游览参考。'})[k]);
 slide(48);
}
function album(i){
 vN=(i+D.views.length)%D.views.length;let q=D.views[vN];$('vsel').value=vN;
 $('mainpic').src=src(q);$('mainpic').alt=q.title;
 put('atitle',q.title);put('anum','图 '+(vN+1)+'　/　'+D.views.length);put('acap',q.note);
 let j=q.key[0]==='s'?Number(q.key.slice(1)):0,t=D.stops[j-1];
 put('aeye','眼位　'+q.eye.join(' / ')+'　水平视野 '+q.deg+'°');
 $('acmd').innerHTML=t?'第 '+t.route+' 线 · 第 '+t.step+' 步<br>脚位 '+t.feet.join(' / ')+'<br><code>/function ymy:column/p'+j+'</code>':'高处或近距离观察视点。游戏内的十四处站位均在实测步道上。<br><code>/function ymy:column</code>';
 $('variants').replaceChildren();q.variants.forEach(k=>btn('variants',named[k],()=>variant(k)));
 variant(q.variants.includes('old')?'old':q.variants.includes('site')?'site':'java');
}
$('toModel').onclick=()=>{
 let key=D.views[vN].key;
 const a={s1:'sw',s2:'se',s3:'ne',s4:'nw',s5:'nw',s6:'court',s7:'wood',s8:'wood',s9:'doors',s10:'doors',s11:'west',s12:'west',s13:'east',s14:'east',innereast:'east',turnwest:'west','air-south':'court','air-north':'wood','air-temple':'west'};
 tab('model');pickModel(a[key]||'nw')
};
$('prev').onclick=()=>album(vN-1);$('next').onclick=()=>album(vN+1);$('vsel').onchange=e=>album(+e.target.value);
$('compare').oninput=e=>slide(e.target.value);
$('picture').onpointerdown=e=>{if(vType!=='java'){$('picture').setPointerCapture(e.pointerId);sweep(e)}};
function sweep(e){const b=$('picture').getBoundingClientRect();slide(clamp(Math.round((e.clientX-b.left)*100/b.width),0,100))}
$('picture').onpointermove=e=>{if($('picture').hasPointerCapture(e.pointerId))sweep(e)};
function openImage(file,caption){
 $('full').src=file;put('bname',caption);zoomWidth=Math.min(innerWidth*.81,1150);$('full').style.width=zoomWidth+'px';
 $('big').showModal();$('full').parentNode.scrollTo(0,0)
}
$('aopen').onclick=()=>openImage(src(D.views[vN],vType),D.views[vN].title+' · '+named[vType]);
$('quit').onclick=()=>$('big').close();$('zoomout').onclick=()=>{$('full').style.width=(zoomWidth=Math.max(240,zoomWidth*.77))+'px'};
$('zoomin').onclick=()=>{$('full').style.width=(zoomWidth=Math.min(6500,zoomWidth*1.4))+'px'};
function fitplate(){
 let q=D.papers[sourceNo],box=$('source'),f=Math.min(box.clientWidth/q.width,box.clientHeight/q.height);
 $('plate').style.width=Math.floor(q.width*f)+'px';$('plate').style.height=Math.floor(q.height*f)+'px'
}
opts('psel',D.papers.map((q,i)=>String(i+1).padStart(2,'0')+'　'+q.title));
function paper(n){
 sourceNo=(n+D.papers.length)%D.papers.length;
 const q=D.papers[sourceNo],v=getView(q.pair);
 $('psel').value=sourceNo;
 put('ref-title',q.title);put('ref-note',q.note);put('cite','资料 '+q.id+(q.page?'　·　文件页 '+q.page:'　·　单幅')+'　'+q.cite);
 put('ref-id','本版复原　·　'+(q.points?'手读线位置近似，图上可复量':'同题材比对，拍摄角度不一'));
 put('modelCap',v.title);put('modelNote',v.note);
 $('book').src=asset+'据/'+q.file;$('book').alt=q.title;$('result').src=src(v);
 let svg=$('marks');svg.setAttribute('viewBox','0 0 '+q.width+' '+q.height);
 $('pin').disabled=!q.points;svg.innerHTML='';
 if(q.points){
  const col='#b63722',old=q.key==='original';
  const points=q.points.map(p=>p.slice(0,2).join(',')).join(' ');
  let path='<polyline points="'+points+(old?'':' '+q.points[0].slice(0,2).join(','))+'" stroke="'+col+'" fill="none" stroke-width="3" stroke-dasharray="7 4"/>';
  q.points.forEach(([x,y,n],i)=>{
    let px=old?x+82:x+(i===0||i===3?-93:25),py=y+(old?0:i<2?-24:24);
    path+='<circle cx="'+x+'" cy="'+y+'" r="6" fill="'+col+'" stroke="#fff7da" stroke-width="2"/>';
    if(old)path+='<path d="M '+(x-50)+' '+y+' H '+px+'" stroke="'+col+'" stroke-width="2"/>';
    path+='<rect x="'+px+'" y="'+(py-19)+'" width="69" height="37" rx="4" fill="#fef4db"/><text x="'+(px+34)+'" y="'+(py+9)+'" fill="#7c3021" text-anchor="middle" font-size="26">'+n+'</text>'
  });svg.innerHTML=path
 }
 press($('pin'),lines&&q.points);show('marks',!!q.points&&lines);fitplate()
}
$('back').onclick=()=>paper(sourceNo-1);$('forward').onclick=()=>paper(sourceNo+1);
$('pin').onclick=()=>{lines=!lines;paper(sourceNo)};$('psel').onchange=e=>paper(+e.target.value);
$('zoom').onclick=$('source').onclick=()=>openImage($('book').src,D.papers[sourceNo].title);
$('refCheck').onclick=()=>pickView(D.papers[sourceNo].pair);
const reversePts=()=>reverse?D.paths[routeNo].pts.slice().reverse():D.paths[routeNo].pts;
function updateWalk(){
 let way=D.paths[routeNo],pts=reversePts(),k=+$('steps').value,p=pts[k],xy=pts.map(p=>[p[0],p[2]]);
 if(!p)return;
 let x0=Math.min(...xy.map(p=>p[0])),x1=Math.max(...xy.map(p=>p[0])),
 z0=Math.min(...xy.map(p=>p[1])),z1=Math.max(...xy.map(p=>p[1]));
 const w=Math.max(320,$('trail').clientWidth),h=Math.max(340,$('trail').clientHeight),factor=Math.min((w-74)/Math.max(1,x1-x0),(h-78)/Math.max(1,z1-z0)),
 positions=xy.map(([x,z])=>[w/2+(x-(x1+x0)/2)*factor,h/2+(z-(z1+z0)/2)*factor].map(v=>Math.round(100*v)/100));
 const path=positions.map(pos=>pos.join(',')),dot=(i,r,c)=>'<circle cx="'+positions[i][0]+'" cy="'+positions[i][1]+'" r="'+r+'" fill="'+c+'" stroke="#fff9e7" stroke-width="2"/>';
 let svg='<defs><pattern id="graphGrid" width="24" height="24" patternUnits="userSpaceOnUse"><path fill="none" d="M24 0H0V24" stroke="#d7d2bf" stroke-width="1"/></pattern></defs><rect width="100%" height="100%" fill="url(#graphGrid)"/><text x="18" y="30" fill="#646645" font-size="15">北 ↑</text>';
 svg+='<polyline points="'+path.join(' ')+'" stroke="#9fa799" fill="none" stroke-width="4" stroke-linejoin="round"/>';
 svg+='<polyline points="'+path.slice(0,k+1).join(' ')+'" stroke="#20564b" fill="none" stroke-width="4" stroke-linejoin="round"/>';
 for(let point of D.stops)if(point.route===way.no)svg+=dot(reverse?way.steps-point.step:point.step,4,'#b1854d');
 svg+=dot(0,6,'#496667')+dot(pts.length-1,6,'#973c32')+dot(k,9,'#e49224');
 $('trail').setAttribute('viewBox','0 0 '+w+' '+h);$('trail').innerHTML=svg;
 put('progress',k+' / '+way.steps);put('coord','脚位　'+p.join(' / ')+'　·　橙点为当前步，深绿为走过的路。')
}
function walk(i,r=false){
 routeNo=i;reverse=r;choose('paths',i);
 let way=D.paths[i],idx=r?1:0;
 let ends=way.ends.slice();if(r)ends.reverse();
 put('rlabel','步道 '+way.no+'　·　'+ends.join('　→　'));put('rtitle',way.name);
 put('reverse',r?'改走去程':'反向走');press($('reverse'),r);
 $('steps').value=0;$('steps').max=way.steps;
 $('rpic').src=src(getView(['s11','s3','innereast','s13','air-north','s6','s10','s8'][i]));
 show('rpic',i!==7);$('waypoints').replaceChildren();
 put('rtip',way.tips[idx]);put('rnote',way.note);
 $('rcmd').innerHTML='游戏中从起点出发<br><code>/function ywalk:go/'+(way.no*2-1+idx)+'</code>'+(way.no===253?'<br>码头取船　<code>/function ymy:boat/d5</code>':'');
 D.stops.forEach((t,j)=>{if(t.route===way.no)btn('waypoints',t.label,()=>pickView('s'+(j+1)))});
 updateWalk()
}
D.paths.forEach((v,i)=>btn('paths',v.no+'　'+v.name,()=>walk(i)));
$('steps').oninput=updateWalk;$('reverse').onclick=()=>walk(routeNo,!reverse);
window.addEventListener('resize',()=>{if(mode==='model'){if(s.span===s.homeSpan)reset();else redraw()}if(mode==='papers')fitplate();if(mode==='routes')updateWalk()});
pickModel('nw');paper(0);album(0);walk(1);tab('model');
const q=location.hash.slice(1);
if(q in tabNames)tab(q);if(keys.includes(q))pickModel(q);
})();
