'use strict';
(()=>{
const D=window.OBELISK,dir='方塔与盆树/',rad=Math.PI/180,svg='http://www.w3.org/2000/svg';
const $=id=>document.getElementById(id),put=(id,s)=>$(id).textContent=s,act=(id,f)=>$(id).onclick=f;
const limit=(v,a,b)=>Math.max(a,Math.min(b,v)),dec=(v,n=1)=>(+v).toFixed(n),name=k=>k?'西塔':'东塔';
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
const notes=["面南时在左边。下部是通长的石台，卷座上各置一盆。塔身从爪足以上往上收，到顶珠处最细。","面南时在右边。原刻可以看到向东的侧圈和前爪。宜先正视，再转身从角门方向看。","台脚比上沿窄，正面有连贯的花带。图中间段被遮挡，模型补齐了重复纹样。","上下石枋之间收进一层。正面卷叶在中间相遇，下面是一枚小结。相背一面据此补出。","两只前爪分别朝外，趾端贴着座面。后足的位置由铜版侧面和前足间隙推定。","下口到圈底，几条边线套在一起。下段交带照可见的影线刻出，交错的压叠顺序待考。","旋转到塔角，正面和侧面的素圈会同时进入视野。中央未见可辨字画。","上部是倒置的一对卷纹。框顶收窄，最细处仍能看到珠座下垂的叶片。","球钮下有一圈卷叶。归位后的照片中塔尖已有残缺，顶部取形依乾隆朝版画。","盆足下的座向两端卷出，花盆有腰，口沿向外放。外盆正面最清晰，内盆下段按它补配。","从下到上分别是横伸的大叶、较小的短叶、向下垂的长叶和梢顶。树种和设色是园景推拟。","拆分只为观察连接关系。自长台、塔座、爪足、塔身到顶珠分五层，两个花盆随塔座，枝干随足层。"];
let cv=$('cast'),engine,slow=false,raf=0,spin=false,then=0,moving=false,panning=false,ratio=1,pose=0,side=0,filter=-1,tint=false,part=0;
let cam={key:'art',angle:0,pitch:0,focus:[-25,6.75,0],span:15,mask:(1<<22)-1,units:5,lit:-1,maxY:99,light:-39*rad,centerY:6.75,lightRadius:28,dark:false,flow:-1,detail:.4,unfold:0};
put('edition','第 '+D.meta.edition+' 版');
let all=(1<<22)-1;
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
 let [w,h]=D.plates[pose].span;
 if(pose===11)h=14.74;
 cam.span=Math.max(h+4*cam.unfold,w*Math.max(cv.clientHeight,1)/Math.max(cv.clientWidth,1))*ratio;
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
 gestures(cv,drag,zoom,()=>setPose(pose,side),()=>{moving=false;queue()});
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
 let p=D.plates[pose],k=+filter>=0?+filter:p.group;
 cam.units=side?10:5;
 cam.mask=filter<0?all:(1<<filter);
 cam.lit=tint?k:-1;
 cam.unfold=Number($('lift').value)/100;cam.light=Number($('sun').value)*rad;
 put('rise',dec(cam.unfold,2)+' 格');put('degrees',$('sun').value+'°');
 put('modelTag',name(side)+'　'+(filter<0?(pose<=1?'全貌':p.title):D.units[filter]));
 put('modelName',pose<=1?name(side)+'全貌':p.title);
 put('modelNote',notes[pose]);mark('castSide',side);mark('presets',pose);
 flag($('tint'),tint);$('tint').disabled=k<0||cv.hidden;
 flag($('night'),cam.dark);$('live').classList.toggle('dusk',cam.dark);
 put('figures',filter<0?'每座长台和塔、盆共用  '+fmt(D.mesh.parts[side])+' 个展示实体和 15 格地表组成。两组共核对 '+fmt(D.meta.corners)+' 个角点。':'单侧「'+D.units[filter]+'」共有 '+fmt(D.mesh.groups[filter]/2)+(filter===21?' 个地表方块。':' 个展示实体。')+' 选「全台」恢复其余部位。');
 resize()
}
function setPose(i,k){
 stop();let p=D.plates[i];side=k??p.side;pose=i<2?side:i;p=D.plates[pose];
 ratio=1;filter=-1;tint=false;$('filter').value='-1';
 let sign=side===p.side?1:-1;cam.focus=[p.focus[0]*sign,...p.focus.slice(1)];
 cam.angle=p.angle*rad*sign;cam.pitch=p.pitch*rad;
 $('lift').value=p.lift*100;link('still','细部/'+p.key,p.title);
 refresh()
}
$('filter').add(new Option('全台','-1'));
const best=[2,2,2,3,3,4,0,5,6,5,7,8,8,9,9,9,10,10,10,10,10,0];
D.units.forEach((n,i)=>$('filter').add(new Option(n,String(i))));
$('filter').onchange=e=>{let n=+e.target.value;
 if(n===-1){setPose(side);return}
 setPose(best[n],side);filter=n;cam.focus[1]=[1,2.54,1.25,4,4,5.3,8.96,8.96,9,7.2,10.9,12.28,13.03,3.4,4.45,4.5,7.1,6.1,7,8.3,9,-.5][n];cam.focus[0]=(side?1:-1)*25;cam.focus[2]=0;
 if(n===21)cam.pitch=rad*54;
 let [w,h]=D.plates[pose].span,wh=Math.max(1,cv.clientHeight)/Math.max(1,cv.clientWidth);
 ratio=Math.max([7,12.4,6,5.8,5.7,5.6,10,10,4.21,3.96,5.1,3,1.6,12.4,12.4,12.4,12.4,12.4,12.4,12.4,12.4,7][n]*Math.max(.71,wh)/Math.max(h,w*wh),.115);
 $('filter').value=n;refresh();reveal('presets')
};
D.plates.forEach((p,i)=>add('presets',p.title,()=>setPose(i,i<2?i:side),'细部/'+p.key));
pair('castSide',k=>setPose(pose,k));
act('less',()=>zoom(1.24));act('more',()=>zoom(.79));act('fit',()=>setPose(pose,side));
act('rotate',()=>{spin=!spin;then=performance.now();flag($('rotate'),spin);put('rotate',spin?'暂停':'环看');queue()});
act('dragMode',()=>{panning=!panning;flag($('dragMode'),panning)});
act('night',()=>{cam.dark=!cam.dark;refresh()});
act('tint',()=>{tint=!tint;refresh()});
$('sun').oninput=refresh;$('lift').oninput=()=>{let h=$('lift').value;if(pose>1&&pose!==11||filter!==-1){setPose(11,side);$('lift').value=h}refresh()};
let hand=0,point=5,marks=true,epoch=0;
const activePlots=()=>D.plots;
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
 hand=n;const p=activePlots()[n];mark('plotSide',n);put('plotTag',name(n));$('ticks').setAttribute('viewBox','0 0 '+p.width+' '+p.height);
 link('print','图证/'+p.source,name(n)+'铜版');link('tracing','细部/'+p.key,name(n)+'模型投影');
 put('scale','每格约 '+dec(p.scale)+' 像素 · 方位 '+dec(p.angle)+'° · 俯角 '+dec(p.pitch)+'°');
 let max=p.points.reduce((a,b)=>a.offset>b.offset?a:b);
 put('fitNote','取顶珠和座下长台定位。偏差以原图像素计，向右、向下为正。'+name(n)+'差距最大处在'+max.label+'，约 '+dec(max.offset)+' 像素。版画有透视，模型用正投影，图上偏差不能直接折成实物尺寸。');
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
 try{await Promise.all([$('print').decode(),$('tracing').decode()])}catch{if(rev===epoch)msg('图版未能载入，请保留方塔与盆树文件夹。');return}
 if(rev!==epoch)return;
 let x=(t.source[0]+t.project[0])/2,y=(t.source[1]+t.project[1])/2;
 for(let j=0;j<2;j++){
  let c=$(j?'modelInk':'ink'),a=c.getContext('2d'),w=c.width,h=c.height,r=2.45;
  a.fillStyle='#f1ecdf';a.fillRect(0,0,w,h);a.drawImage($(j?'tracing':'print'),x-w/(2*r),y-h/(2*r),w/r,h/r,0,0,w,h);
  let q=j?t.project:t.source,X=(q[0]-x)*r+w/2,Y=(q[1]-y)*r+h/2;
  a.lineWidth=2.2;a.beginPath();a.moveTo(X,0);a.lineTo(X,Y-14);a.moveTo(X,Y+14);a.lineTo(X,h);a.strokeStyle='#fffff4da';a.stroke();
  a.beginPath();if(j)a.rect(X-9,Y-9,18,18);else a.arc(X,Y,11,0,2*Math.PI);
  a.strokeStyle='#fffaef';a.lineWidth=7;a.stroke();a.strokeStyle=j?toneB:toneA;a.lineWidth=4;a.stroke()
 }
}
function pick(i){
 point=(i+27)%27;let t=activePlots()[hand].points[point],sig=n=>(n>0?'+':'')+dec(n);
 mark('points',point);put('pointTitle',String(point+1).padStart(2,'0')+'　'+t.label);
 put('dx','横向 '+sig(t.project[0]-t.source[0]));put('dy','纵向 '+sig(t.project[1]-t.source[1]));put('delta','相距 '+dec(t.offset)+' 像素');
 put('pointNote',t.note);drawPoints();macro(t)
}
D.plots[0].points.forEach((p,i)=>add('points',String(i+1).padStart(2,'0')+' '+p.label,()=>{marks=true;pick(i)}));
pair('plotSide',plotSide);
act('nextPoint',()=>pick(point+1));act('backPoint',()=>pick(point-1));act('marks',()=>{marks=!marks;drawPoints()});
act('original',()=>alphas(0));act('projection',()=>alphas(100));act('overlay',()=>alphas(46));
$('alpha').oninput=e=>alphas(+e.target.value);act('seeRef',()=>showRef(hand?7:6));
const R=D.route,find=(k)=>D.frames.findIndex(t=>t.key===k);let slot=0,way=0,light='java';
function map(){
 const g=$('walkmap'),key=D.frames[slot].key;g.replaceChildren();
 const xy=([x,y,z])=>[360+(4204-x)*10.55,259-(z-674)*10.55];
 vector(g,'rect',{x:0,y:0,width:720,height:330,fill:'#f4efdf'});
 vector(g,'path',{d:'M138 84 L270 27 H450 L582 84',stroke:'#9a8566',fill:'none','stroke-width':13,'stroke-linejoin':'round'});
 for(let i=0;i<4;i++)vector(g,'rect',{x:225+i*7,y:40,width:270-i*14,height:157-i*14,stroke:'#baae96',fill:'#e2dcca'});
 vector(g,'text',{x:360,y:68,'font-size':19,'text-anchor':'middle',fill:'#665836'},'石屏御座　南');
 vector(g,'path',{d:'M360 85V291',stroke:'#c9b79a','stroke-width':2,'stroke-dasharray':'5 8'});
 vector(g,'text',{x:360,y:316,'font-size':17,'text-anchor':'middle',fill:'#665836'},'北　大水法方向');
 for(let [x,s] of [[4229,'东'],[4179,'西']]){
  let [a,b]=xy([x,69,694]);
  vector(g,'rect',{x:a-55.39,y:b-19,width:110.78,height:38,fill:'#ddd7c7',stroke:'#958162','stroke-width':1.6});
  for(let j of [-1,1])vector(g,'circle',{cx:a+j*((x===4229?j<0:j>0)?42.73:40.62),cy:b,r:10,fill:'#547953'});
  vector(g,'rect',{x:a-16,y:b-16,width:32,height:32,fill:'#68665b'});
  vector(g,'text',{x:a,y:b+7,'font-size':20,'text-anchor':'middle',fill:'white'},s);
  let [cx,cy]=xy([x===4229?4221:4187,69,683]);vector(g,'circle',{cx,cy,r:18,fill:'#a06c4d',stroke:'#c3a382','stroke-width':5});
  vector(g,'text',{x:cx,y:cy+6,'font-size':16,'text-anchor':'middle',fill:'white'},'器')
 }
 vector(g,'polyline',{points:R.corners.map(p=>xy(p).join(',')).join(' '),fill:'none',stroke:'#15736a','stroke-width':5,'stroke-linejoin':'round'});
 for(let i=0;i<R.path.length;i+=4){let [x,y]=xy(R.path[i]);vector(g,'circle',{cx:x,cy:y,r:2.3,fill:'#feedd0'})}
 let a=R.stations.indexOf(key);
 R.stations.forEach((k,i)=>{
  let [x,y]=xy(R.path[R.index[i]]),e=vector(g,'g',{'data-stop':i});
  vector(e,'title',{},(i+1)+'　'+D.frames[find(k)].name+D.frames[find(k)].title);
  vector(e,'circle',{cx:x,cy:y,r:a===i?15:13,fill:i===a?'#9a4027':'#204d45',stroke:'#fff9ec','stroke-width':3});
  vector(e,'text',{x,y:y+6,fill:'white','text-anchor':'middle','font-size':16},i+1);e.onclick=()=>{station(find(k));reveal('spots')}
 });
 if(a<0&&slot<24){let [x,y]=xy(D.frames[slot].foot);vector(g,'circle',{cx:x,cy:y,r:10,fill:'#9a4027',stroke:'#fff9ec','stroke-width':3})}
 mark('stops',a);
 put('now',a<0?(slot<24?'红点为另选站位':'上南下北 · 方位示意'):'第 '+(a+1)+' 站　'+R.index[a]+' / 84 格')
}
function photo(mode){
 light=mode;let t=D.frames[slot],path='机位/'+t.key+'-'+mode;
 let label={java:'Java 日景',plain:'总装方块',eve:'Java 暮景'}[mode];link('scene',path,$('station').textContent+' · '+label);$('full').href=dir+path+'.webp';
 mark('modes',t.modes.indexOf(mode));
 put('limits',(slot<24?'画面依存档的玩家眼高、朝向和目标绘制，取景水平视场为 '+t.fov+'°。':'这是辅助取景，玩家目录中不设这处空中站位。')+
 (mode==='plain'?'总装保留可编辑方块。此图关闭了 Java 展示实体。':'日光、暮色和材质由离线程序模拟，游戏内效果取决于客户端设置。'))
}
function station(j){
 slot=j;let t=D.frames[j],real=j<24;
 if(real)way=t.side;
 put('station',(real?t.name+' · ':'')+t.title);put('desc',t.note);
 mark('stepSide',way);mark('spots',real?j%12:-1);mark('roof',real?-1:j-24);
 $('modes').replaceChildren();
 t.modes.forEach(k=>add('modes',{java:'日景',eve:'暮景',plain:'方块总装'}[k],()=>photo(k)));
 photo(t.modes.includes(light)?light:'java');$('cmd').parentNode.hidden=!real;
 put('cmd',real?t.cmd:'');put('pos',real?'脚下 '+t.foot.join(' · ')+'　水平 '+t.yaw+'°　俯仰 '+t.pitch+'°':'空中辅助取景　'+t.eye.join(' · '));
 put('target',real?'首个命中为'+t.target.item+'　'+t.target.n+' / 25 条视线':'面向南侧石屏');map()
}
R.stations.forEach((k,i)=>{let t=D.frames[find(k)];add('stops',i+1+' '+t.name[0]+t.title,()=>station(find(k)))});
pair('stepSide',k=>station(k*12+(slot>=24?0:slot%12)));
D.frames.slice(0,12).forEach((t,i)=>add('spots',t.title,()=>station(way*12+i)));
D.frames.slice(24).forEach((t,i)=>add('roof',t.title,()=>station(i+24)));
act('last',()=>station(way*12+(slot>=24?11:(slot+11)%12)));
act('next',()=>station(way*12+(slot>=24?0:(slot+1)%12)));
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
let rbSide=0,rbPick=7,rbShow=true,rbPoint=true,rbZoom=false;
function ribDisplay(){
 const art=D.ribbon.tours[rbSide],row=art.lines[rbPick],axis=art.anchor.source;
 let w=714,h=202,x=133,y=848;
 if(rbZoom){
  const px=row.source.map(p=>p[0]),py=row.source.map(p=>p[1]);
  w=Math.min(714,Math.max(340,Math.max(...px)-Math.min(...px)+80,(Math.max(...py)-Math.min(...py)+53)*714/202));
  h=w*202/714;x=limit((Math.max(...px)+Math.min(...px)-w)*.5,0,1030-w);y=limit((Math.max(...py)+Math.min(...py)-h)*.5,0,1210-h)
 }
 const rel=w/714;
 for(let [ix,id] of ['ribA','ribB','ribC'].entries()){
  let host=$(id);host.setAttribute('viewBox',[x,y,w,h].join(' '));host.replaceChildren();
  let f=ix===0?'图证/'+(rbSide?'west':'east'):ix===1?'细部/overlay48-'+rbSide:'细部/overlay'+rbSide;
  vector(host,'image',{href:dir+f+'.webp',x:0,y:0,width:1030,height:1210,preserveAspectRatio:'none'});
  const path=row.source.map(p=>p.join(',')).join(' ');
  if(rbShow){
   vector(host,'polyline',{fill:'none',points:path,stroke:'#fff2d9','stroke-width':4.6*rel,opacity:.89,'stroke-linejoin':'round'});
   vector(host,'polyline',{fill:'none',points:path,stroke:'#ac331e','stroke-width':2*rel,'stroke-linejoin':'round'});
   if(ix===0)for(let [u,v] of row.source)vector(host,'circle',{cx:u,cy:v,r:2.35*rel,stroke:'#fff4d9','stroke-width':.94*rel,fill:'#8d2516'});
   if(ix===2)for(let [j,[u,v]]of row.project.entries()){
     let dot=vector(host,'circle',{cx:u,cy:v,r:2.9*rel,stroke:'#f7f0d7','stroke-width':1.15*rel,fill:'#006257'});
     vector(dot,'title',{},'第 '+(j+1)+' 段 · 展示实体 '+row.entities[j])
   }
  }
  if(rbPoint){
   const box=ix===1?art.prev:art.anchor, [u,v]=box.project;
   if(ix){
    vector(host,'line',{x1:axis[0],y1:axis[1],x2:u,y2:v,stroke:'#184b40','stroke-width':1.2*rel,'stroke-dasharray':(4*rel)+' '+(2*rel)});
    vector(host,'rect',{x:u-4.4*rel,y:v-4.4*rel,width:8.8*rel,height:8.8*rel,stroke:'#fffbea',fill:'#105f56','stroke-width':1.2*rel});
   }
   vector(host,'circle',{cx:axis[0],cy:axis[1],r:6.5*rel,stroke:'#fff4df','stroke-width':4.3*rel,fill:'none'});
   vector(host,'circle',{cx:axis[0],cy:axis[1],r:6.5*rel,stroke:'#9f3623','stroke-width':2*rel,fill:'none'})
  }
 }
 put('ribScale','三幅同框　·　宽 '+Math.round(w)+' 原图像素');
 put('ribName',name(rbSide)+'台前卷草');put('ribTitle',String(rbPick+1).padStart(2,'0')+'　'+row.label);
 put('ribSums',row.source.length+' 读点　'+row.entities.length+' 段');
 put('ribDetail','所选各段中心离原刻描线平均 '+dec(row.mean,2)+' 像素，最远 '+dec(row.high,2)+' 像素。');
 put('ribOld',dec(art.prev.offset,2)+' 像素');put('ribNow',dec(art.anchor.offset,2)+' 像素');
 put('ribPos','局部坐标自左上起。中结按轮廓取 ('+art.anchor.source.join(', ')+')，交点取 ('+art.center.join(', ')+')。本稿中结投到 ('+art.anchor.project.map(t=>dec(t,2)).join(', ')+')。');
 flag($('ribEast'),!rbSide);flag($('ribWest'),!!rbSide);
 flag($('ribInk'),rbShow);flag($('ribZoom'),rbZoom);flag($('ribPoint'),rbPoint);
 [...$('ribList').children].forEach((b,i)=>flag(b,i===rbPick))
}
for(let [i,item] of D.ribbon.tours[0].lines.entries()){
 let button=document.createElement('button');button.type='button';button.textContent=item.label;
 button.onclick=()=>{rbPick=i;rbShow=true;ribDisplay()};$('ribList').append(button)
}
act('ribEast',()=>{rbSide=0;ribDisplay()});act('ribWest',()=>{rbSide=1;ribDisplay()});
act('ribPrev',()=>{rbPick=(rbPick+13)%14;ribDisplay()});act('ribNext',()=>{rbPick=(rbPick+1)%14;ribDisplay()});
act('ribInk',()=>{rbShow=!rbShow;ribDisplay()});act('ribPoint',()=>{rbPoint=!rbPoint;ribDisplay()});act('ribZoom',()=>{rbZoom=!rbZoom;ribDisplay()});
act('ribToMark',()=>{plotSide(rbSide);pick(26)});
function page(){
 let key=location.hash.slice(1);if(!['model','compare','ribbon','walk','plates'].includes(key))key='model';
 stop();for(let s of document.querySelectorAll('main section'))s.hidden=s.id!==key;
 for(let a of $('tabs').children){if(a.hash==='#'+key)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')}
 if(key==='model')init();if(key==='ribbon')ribDisplay();layout();window.scrollTo({top:0,left:0,behavior:'instant'})
}
for(let a of document.querySelectorAll('a[href^="#"]'))a.addEventListener('click',e=>{e.preventDefault();if(location.hash!==a.hash)history.pushState({},'',a.hash);page()});
window.addEventListener('hashchange',page);window.addEventListener('resize',layout);
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
if('ResizeObserver'in window){let ro=new ResizeObserver(layout);for(let id of ['paper','live','book'])ro.observe($(id))}
window.addEventListener('load',()=>{if(location.hash)requestAnimationFrame(()=>window.scrollTo(0,0))});
setPose(0);plotSide(0);alphas(46);station(0);showRef(0);page();
})();
