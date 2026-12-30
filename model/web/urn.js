'use strict';
(()=>{
const D=window.URN,dir='阶前双器/',rad=Math.PI/180,svg='http://www.w3.org/2000/svg';
const $=id=>document.getElementById(id),put=(id,s)=>$(id).textContent=s,act=(id,f)=>$(id).onclick=f;
const limit=(v,a,b)=>Math.max(a,Math.min(b,v)),dec=(v,n=1)=>(+v).toFixed(n),name=k=>k?'西器':'东器';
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
'沿御道面南，左手是东器。白石方座上托着圆盘，三足折向器腹。朝向和位置依铜版与园中原有铺方，铜色为复原配色。',
'右手是西器。转到朝向御道的内侧，可见石座窄面改用垂花。西器与东器暂取同尺度，图上两者收分略有区别。',
'正面花叶从中间的结向两侧舒展。上枋下有密排短齿，下枋往外舒开。叶脉、背面和细齿数按游戏尺度补做。',
'转过座角，横展的花叶换成长垂的花串。版画只清楚画出向着御道的一面，外侧纹样借内侧补足。',
'盘面微凸，口沿向外挑出，珠串在盘沿下方连成弧线。图上可以辨出弧线和节点，颗数为推拟。',
'看足尖如何接住盘面。版画可见前蹄和两侧足影，暂按三足排布。可上下拆开，再从底面核对落足。',
'垂球从腹底凹处探出，下缘略高于承盘。球下和背面都缺少直接图证。',
'卷角下的长吻突出器腹，下颌旁伸出垂璎。这一层与盖沿的小面形相互错开。原图不足以判定兽种。',
'束花居高，弧形垂璎向两侧延伸。两圈纹饰的位置分别推定。切到铜版对读第 3 点可看前一次排法。',
'盖沿短面下承三瓣形饰物。与腹上的长吻相比，这里的眉棱平缓，两颊更宽。背面随前部补齐。',
'沿肩颈向上看莲瓣的起伏，盖顶用圆珠收束。画中顶珠外缘清晰，背面和仿铜色依形推拟。',
'由下到上为石座、承盘、屈足、鼓腹和盖钮。分层间距仅为观察所设，滑回零点可查看合拢状态。'
];
let cv=$('cast'),engine,slow=false,raf=0,spin=false,then=0,moving=false,panning=false,ratio=1,pose=0,side=0,filter=-1,tint=false,part=0;
let cam={key:'art',angle:0,pitch:0,focus:[-17,5.5,0],span:15,mask:(1<<19)-1,units:5,lit:-1,maxY:99,light:-39*rad,centerY:5.7,lightRadius:28,dark:false,flow:-1,detail:.4,unfold:0};
put('edition','第 '+D.meta.edition+' 版');
let all=(1<<19)-1;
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
 put('figures',filter<0?'单器由 '+fmt(D.mesh.parts[side])+' 个展示实体和 49 格铺方组成。两器共核对 '+fmt(D.meta.corners)+' 个角点。':'单侧「'+D.units[filter]+'」共有 '+fmt(D.mesh.groups[filter]/2)+(filter===18?' 个铺地方块。':' 个展示实体。')+' 选「整器」恢复其余部位。');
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
$('filter').add(new Option('整器','-1'));
const best=[2,2,2,3,2,4,4,5,5,6,0,7,8,8,9,9,10,10,0];
D.units.forEach((n,i)=>$('filter').add(new Option(n,String(i))));
$('filter').onchange=e=>{let n=+e.target.value;
 if(n===-1){setPose(side);return}
 setPose(best[n],side);filter=n;cam.focus[1]=[.56,2,2.3,2.3,3.96,5.06,5.07,5.92,6.67,6.3,7.94,7.99,8.55,7.61,9,9.71,10.44,11.12,-.5][n];cam.focus[0]=(side?1:-1)*17;cam.focus[2]=0;
 if(n===18)cam.pitch=rad*54;
 let [w,h]=D.plates[pose].span,wh=Math.max(1,cv.clientHeight)/Math.max(1,cv.clientWidth);
 ratio=Math.max([7,7,5.3,5.7,7,5.1,5,5,5,2.1,5.8,5.9,5.5,5.3,5.3,5.4,4.6,1.6,11][n]*Math.max(.71,wh)/Math.max(h,w*wh),.115);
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
let hand=0,point=2,marks=true,epoch=0,historic=false;
const activePlots=()=>historic?D.prior:D.plots;
['本版投影','第 45 版投影'].forEach((s,i)=>add('editions',s,()=>{historic=!!i;plotSide(hand)}));
for(let v of D.trials){
 let tr=document.createElement('tr');$('scores').append(tr);
 for(let item of [v.paired?'5 与双对':v.body+' 与 '+v.lid,...v.rms.map(q=>dec(q,2))]){
  let td=document.createElement('td');td.textContent=item;tr.append(td)
 }
}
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
 hand=n;mark("editions",+historic);const p=activePlots()[n];mark('plotSide',n);put('plotTag',name(n)+(historic?' · 第 45 版':''));$('ticks').setAttribute('viewBox','0 0 '+p.width+' '+p.height);
 link('print','图证/'+p.source,name(n)+'铜版');link('tracing','细部/'+p.key,name(n)+'模型投影');
 put('scale','每格约 '+dec(p.scale)+' 像素 · 方位 '+dec(p.angle)+'° · 俯角 '+dec(p.pitch)+'°');
 let max=p.points.reduce((a,b)=>a.offset>b.offset?a:b);
 put('fitNote','按座脚和顶珠定位。偏差以原图像素计，向右、向下为正。'+name(n)+'差距最大处在'+max.label+'，约 '+dec(max.offset)+' 像素。版画有透视，模型用正投影，图上偏差不能直接折成实物尺寸。');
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
 try{await Promise.all([$('print').decode(),$('tracing').decode()])}catch{if(rev===epoch)msg('图版未能载入，请保留阶前双器文件夹。');return}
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
 point=(i+17)%17;let t=activePlots()[hand].points[point],sig=n=>(n>0?'+':'')+dec(n);
 mark('points',point);put('pointTitle',String(point+1).padStart(2,'0')+'　'+t.label);
 put('dx','横向 '+sig(t.project[0]-t.source[0]));put('dy','纵向 '+sig(t.project[1]-t.source[1]));put('delta','相距 '+dec(t.offset)+' 像素');
 let u=D.prior[hand].points[point],v=D.plots[hand].points[point];put('pointNote',v.note+' 第 45 版相距 '+dec(u.offset)+' 像素，本版 '+dec(v.offset)+' 像素。');drawPoints();macro(t)
}
D.plots[0].points.forEach((p,i)=>add('points',String(i+1).padStart(2,'0')+' '+p.label,()=>{marks=true;pick(i)}));
pair('plotSide',plotSide);
act('nextPoint',()=>pick(point+1));act('backPoint',()=>pick(point-1));act('marks',()=>{marks=!marks;drawPoints()});
act('original',()=>alphas(0));act('projection',()=>alphas(100));act('overlay',()=>alphas(46));
$('alpha').oninput=e=>alphas(+e.target.value);act('seeRef',()=>showRef(hand?6:5));
const R=D.route,find=(k)=>D.frames.findIndex(t=>t.key===k);let slot=0,way=0,light='java';
function map(){
 const g=$('walkmap'),key=D.frames[slot].key;g.replaceChildren();
 const xy=([x,y,z])=>[360+(4204-x)*13.7,292-(z-666)*13.7];
 vector(g,'rect',{x:0,y:0,width:720,height:330,fill:'#f4efdf'});
 for(let i=0;i<4;i++)vector(g,'rect',{x:230+i*6,y:-1,width:260-i*12,height:68-i*15,stroke:'#baae96',fill:'#e2dcca'});
 vector(g,'text',{x:360,y:17,'font-size':17,'text-anchor':'middle',fill:'#665836'},'御座方向　南');
 vector(g,'path',{d:'M360 69V297',stroke:'#c9b79a','stroke-width':2,'stroke-dasharray':'5 8'});
 vector(g,'text',{x:360,y:317,'font-size':16,'text-anchor':'middle',fill:'#665836'},'北　大水法方向');
 for(let [x,s] of [[4221,'东'],[4187,'西']]){
  let [a,b]=xy([x,69,683]);
  vector(g,'rect',{x:a-48,y:b-48,width:96,height:96,fill:'#ddd7c7',stroke:'#a69579','stroke-width':1.2});
  vector(g,'rect',{x:a-34,y:b-34,width:68,height:68,fill:'#efebe1',stroke:'#a69579'});
  vector(g,'circle',{cx:a,cy:b,r:24,fill:'#845539',stroke:'#b7875c','stroke-width':4});
  vector(g,'text',{x:a,y:b+7,'font-size':21,'text-anchor':'middle',fill:'white'},s)
 }
 vector(g,'polyline',{points:R.corners.map(p=>xy(p).join(',')).join(' '),fill:'none',stroke:'#15736a','stroke-width':5,'stroke-linejoin':'round'});
 for(let i=0;i<R.path.length;i+=4){let [x,y]=xy(R.path[i]);vector(g,'circle',{cx:x,cy:y,r:2.3,fill:'#feedd0'})}
 let a=R.stations.indexOf(key);
 R.stations.forEach((k,i)=>{
  let [x,y]=xy(R.path[R.index[i]]),e=vector(g,'g',{'data-stop':i});
  vector(e,'title',{},(i+1)+'　'+D.frames[find(k)].name+D.frames[find(k)].title);
  vector(e,'circle',{cx:x,cy:y,r:a===i?22:17,fill:i===a?'#9a4027':'#204d45',stroke:'#fff9ec','stroke-width':3});
  vector(e,'text',{x,y:y+7,fill:'white','text-anchor':'middle','font-size':21},i+1);e.onclick=()=>{station(find(k));reveal('spots')}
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
setPose(0);plotSide(0);alphas(46);station(0);showRef(0);page();
})();
