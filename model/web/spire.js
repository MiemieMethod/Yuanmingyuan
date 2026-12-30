'use strict';
(()=>{
const D=window.spireData,$=id=>document.getElementById(id),all=q=>Array.from(document.querySelectorAll(q)),write=(id,v)=>$(id).textContent=v,listen=(id,f)=>$(id).addEventListener('click',f),press=(b,a)=>b.setAttribute('aria-pressed',String(a)),clamp=(x,a,b)=>Math.min(b,Math.max(a,x)),rad=Math.PI/180;
const el=(tag,t,root,cls)=>{let a=document.createElement(tag);if(t!=null)a.textContent=t;if(root)root.append(a);if(cls)a.className=cls;return a};
const btn=(root,t,f,id)=>{let a=el('button',t,root);a.type='button';if(id!=null)a.dataset.id=id;a.onclick=f;return a};
function mark(id,n){for(let child of $(id).querySelectorAll('[data-id]'))press(child,child.dataset.id==n)}
function control(id,f){$(id).onclick=e=>{let a=e.target.closest('[data-id]');if(a)f(a.dataset.id)}}
function svg(root,tag,attrs={},text=''){let e=document.createElementNS('http://www.w3.org/2000/svg',tag);for(let [k,v]of Object.entries(attrs))e.setAttribute(k,v);if(text)e.textContent=text;root.append(e);return e}
let toastTimer;
function toast(s){clearTimeout(toastTimer);write('status',s);toastTimer=setTimeout(()=>write('status',''),1950)}
for(let b of all('[data-copy]'))b.onclick=async()=>{
 const el=$(b.dataset.copy),value=el.textContent;
 try{await navigator.clipboard.writeText(value);toast('已复制到剪贴板')}
 catch{let r=document.createRange(),sel=window.getSelection();r.selectNodeContents(el);sel.removeAllRanges();sel.addRange(r);let ok=false;try{ok=document.execCommand('copy')}catch{}toast(ok?'已复制到剪贴板':'已选中，请手动复制')}
};
let zoomFactor=1;
function sizeImage(){
 const im=$('enlarged'),box=$('scroller');
 if(!(im.naturalWidth>0))return;
 let w=Math.min(box.clientWidth-10,(box.clientHeight-12)*im.naturalWidth/im.naturalHeight);
 im.style.width=Math.round(w*zoomFactor)+'px';im.style.height='auto';
}
function big(u,t){
 let im=$('enlarged');zoomFactor=1;im.onload=sizeImage;im.alt=t;im.src=u;write('vTitle',t);$('viewer').showModal();sizeImage()
}
listen('close',()=>$('viewer').close());
for(let [k,m]of [['smaller',.73],['larger',1.38],['fit',0]])listen(k,()=>{
 let box=$('scroller'),i=$('enlarged').getBoundingClientRect(),o=box.getBoundingClientRect();
 let px=(o.left+o.width/2-i.left)/i.width,py=(o.top+o.height/2-i.top)/i.height;
 zoomFactor=m?clamp(zoomFactor*m,1,10):1;sizeImage();
 box.scrollLeft=Math.max(0,px*$('enlarged').width-box.clientWidth/2);box.scrollTop=Math.max(0,py*$('enlarged').height-box.clientHeight/2);
});
for(let b of all('[data-img]'))b.onclick=()=>big(b.dataset.img,b.querySelector('img').alt);
let dragStart=null;const im=$('enlarged'),sc=$('scroller');
im.ondragstart=e=>e.preventDefault();im.onpointerdown=e=>{if(e.pointerType==='mouse'){im.setPointerCapture(e.pointerId);dragStart=[e.clientX+sc.scrollLeft,e.clientY+sc.scrollTop]}};
im.onpointermove=e=>{if(dragStart&&e.buttons===1){sc.scrollLeft=dragStart[0]-e.clientX;sc.scrollTop=dragStart[1]-e.clientY}};
im.onlostpointercapture=()=>dragStart=null;
const tabs=['shape','count','scale','papers','walk'];
let page='',side=0;
function show(k){
 k=tabs.includes(k)?k:tabs[0];page=k;
 for(let id of tabs)$(id).hidden=k!==id;
 for(let link of all('nav a')){if(link.hash==='#'+k)link.setAttribute('aria-current','page');else link.removeAttribute('aria-current')}
 if(k==='shape'){init();paintUI();request()}
 else stopMotion();
 if(k==='count')planView();
 if(k==='scale')ruler();
 if(k==='papers')archive();
 if(k==='walk')shots();
 window.scrollTo(0,0);
}
function go(k){if(location.hash.slice(1)===k)show(k);else location.hash=k}
window.addEventListener('hashchange',()=>show(location.hash.slice(1)));
const presets=[
 ['全塔','十三层方塔',24,13,[0,14.15,0],46,'west','wview','书中记十三层。铜版能数清十层斜格，底部另有石台、束腰和鱼座。模型把下部划成三段，上面接十层方身。',6,'wet'],
 ['游鱼','两鱼相向',3,6,[0,3.7,3.2],8.5,'fishW','wfish','鱼身压在波纹上，尾巴向外卷。南面游向按铜版分左右，侧面与背面沿用这组纹样。转过一个角，可以看见两面相接的石框。',2,'dry'],
 ['角兽','角沿下的兽口',43,12,[3.34,4.7,3.34],7.8,'fishW','wlip','在石座上沿找一只探出的兽首。水先随兽口朝外，到转折处垂下，落在塔脚之外。各面兽首和小口按四隅对称补足。',5,'spill'],
 ['斜格','从宽到窄的格心',27,6,[0,15.1,0],13.8,'lattice','wgrid','每上一层，格心和挑檐就略收一层。方身有四面，合计四十块斜格。铜版可辨纹路方向，格条间距按石框余量推排。',7,'dry'],
 ['顶花','花心与弧水',16,-5,[0,26.65,0],9.5,'flower','wlotus','正面花冠立起，重瓣围着花心。八股弧水向外分，落到下方水池。版画能见花顶和曲线，背面花瓣与分流数依对称推定。',9,'flower'],
 ['俯瞰','石池与管列',0,89.7,[0,0,0],46,'groundW','wlow','四正出弧，四隅留角。收起水束后更容易看出两圈小管和八处高管。水面下每个喷口都有对应的脚石。',11,'dry']
];
const modeLabel={dry:'收水',small:'八十小管',big:'八大管',flower:'顶花',spill:'逐级溢水',wet:'全开'};
const jets={dry:[],small:[12],big:[13],flower:[14],spill:[15,16],wet:[12,13,14,15,16]};
let pose=0,water='wet',spotlight=false,portFocus=0,spin=false,flow=false,raf=0,clock=0,fall=0;
let cam={key:'w',angle:24*rad,pitch:13*rad,focus:[0,14,0],span:46,mask:0,lit:-1,light:44*rad,flow:-1,maxY:40,centerY:13,lightRadius:30,dark:false,detail:.6};
let engine,canvas=$('model'),software=false,meshes={};
const poseSide=(w,e)=>side?e:w;
function changedSide(n){side=Number(n);if(portFocus){lookPort();return}setPose(pose,false)}
control('side',changedSide);
function chooseWater(k){
 water=k;
 if(k==='small'||k==='big')$('pipes').checked=true;
 if(k==='dry'){flow=false;press($('animate'),false)}
 paintUI();request()
}
function setPose(n,auto=true){
 pose=n;portFocus=0;spotlight=false;stopMotion();let p=presets[n];
 cam.angle=(side&&n!==5?-1:1)*p[2]*rad;
 cam.pitch=p[3]*rad;cam.focus=[...p[4]];if(side)cam.focus[0]*=-1;
 cam.span=p[5];if(auto){$('rim').checked=n===0||n===5;$('pipes').checked=n===0||n===5;water=p[10]}
 paintUI();request()
}
function currentRef(){
 if(portFocus)return 'pipes';
 let t=presets[pose][6];return side?({west:'east',fishW:'fishE',groundW:'groundE'}[t]||t):t
}
function currentEye(){return portFocus?(side?'epipe':portFocus>80?'wbig':'wlow'):side?['eview','efish','elip','etier','etier','erim'][pose]:presets[pose][7]}
function paintUI(){
 let t=presets[pose],s=D.mesh.sides[side],heading=t[1];
 cam.key=side?'e':'w';cam.dark=$('dark').checked;cam.light=+$('sun').value*rad;
 cam.lit=spotlight?(portFocus?21:t[9]):-1;
 let mask=(1<<10)-1;
 if($('pipes').checked)mask|=(1<<10)|(1<<11)|(1<<21);
 for(let g of jets[water])mask|=1<<g;
 if($('rim').checked)mask|=(1<<23)|(1<<24)|(1<<28);
 cam.mask=mask;
 mark('poses',portFocus?-1:pose);mark('jets',water);mark('side',side);
 cam.port=portFocus;
 let a=0;
 for(let g of jets[water])a+=s.groups[g];
 let note=t[8];
 if(portFocus){
   let r=s.pipes[portFocus-1];heading=wherePort(r);
   note='管口在 X '+r.mouth[0]+'、Z '+r.mouth[2]+'，高 Y '+r.mouth[1]+'。'+(spotlight?'红色标出这一管的管座。':'')+'水线由口心竖直升起。可去「数水管」逐一核对。'
 }
 write('total',a?'水线由 '+a.toLocaleString('zh-CN')+' 件组成':'已收水');
 write('shot',(side?'东塔':'西塔')+'　·　'+heading);
 write('piece',heading);write('about',note);
 press($('isolate'),spotlight);write('isolate',spotlight?'还原颜色':'标出部件');
 write('doCode','/function yspire:'+water);
 $('rescue').src='双塔/细部/'+(portFocus?'lotus':pose===1?(side?'efish':'wfish'):pose===2?'mouth':pose===3?'tile':pose===4?'flower':cam.key+(water==='dry'?'dry':'full'))+'.webp'
}
presets.forEach((t,i)=>btn($('poses'),t[0],()=>setPose(i),i));
for(let [k,t]of Object.entries(modeLabel))btn($('jets'),t,()=>chooseWater(k),k);
listen('lookPaper',()=>paperGo(currentRef()));
listen('lookEye',()=>viewGo(currentEye(),water==='dry'?'dry':'java'));
listen('isolate',()=>{spotlight=!spotlight;paintUI();request()});
for(let k of ['sun','dark','rim','pipes'])$(k).oninput=()=>{if(k==='pipes'&&portFocus&&!$('pipes').checked)spotlight=false;paintUI();request()};


// 两侧分别来自压缩包实体区。转成共用光照程序的水束编号，保留管号到第四个纹理分量。
function decode(){
 for(let [i,s]of D.mesh.sides.entries()){
  let t=atob(s.data),bytes=Uint8Array.from(t,v=>v.charCodeAt(0)),dv=new DataView(bytes.buffer);
  if(t.length!==s.n*48)throw Error('模型长度异常');
  for(let n=0;n<bytes.length;n+=48){
   const k=bytes[n+43],port=dv.getUint16(n+44,true),f=dv.getUint16(n+46,true)/65535;
   bytes[n+43]=(k>=12&&k<=16)?210+k:({17:23,18:24,19:28}[k]||k);
   dv.setFloat32(n+44,port*2+f,true);
  }
  let str='';for(let y=0;y<bytes.length;y+=24576)str+=String.fromCharCode(...bytes.subarray(y,y+24576));
  meshes[i?'e':'w']={n:s.n,data:btoa(str)}
 }
}
function soft(){
 if(software)return rescue();
 software=true;stopMotion();let next=canvas.cloneNode(false);
 canvas.replaceWith(next);canvas=next;gestures(canvas);canvas.dataset.render='cpu';
 try{engine=basinSoft(canvas,meshes);request()}
 catch{rescue()}
}
function rescue(){
 stopMotion();engine=null;canvas.hidden=true;$('rescue').hidden=false;
 write('how','无法启用立体绘制，当前显示存档回读图。其他四页可继续浏览。')
}
function init(){
 if(engine||canvas.hidden)return;
 if(!meshes.w)decode();
 try{engine=basinGL(canvas,meshes,soft);canvas.dataset.render='gl'}
 catch{soft()}
}
function stopMotion(){spin=flow=false;clock=0;press($('turn'),false);press($('animate'),false)}
function request(){if(page==='shape'&&!raf&&engine&&!document.hidden)raf=requestAnimationFrame(draw)}
let fingers=new Map();
function draw(now){
 raf=0;if(page!=='shape'||!engine||document.hidden)return;
 if(spin&&clock)cam.angle=(cam.angle+Math.min(.045,(now-clock)*.000268))%(2*Math.PI);
 clock=now;
 let w=canvas.clientWidth,h=canvas.clientHeight;if(!w||!h)return;
 let ratio=w/h;
 let span=cam.span*Math.max(1,(pose===0||pose===5?.905:1.02)/ratio);
 let shift=Math.max(0,Math.min(.068,33/h))*span;
 let X=Math.sin(cam.angle),Z=Math.cos(cam.angle),Y=Math.sin(cam.pitch);
 let focus=[cam.focus[0]+X*Y*shift,cam.focus[1]-Math.cos(cam.pitch)*shift,cam.focus[2]+Z*Y*shift];
 let state={...cam,focus,span,port:portFocus,flow:flow?now*.001:-1};
 try{engine(state,spin||flow||fingers.size>0)}catch{soft();return}
 let a=((cam.angle/rad)%360+360)%360;
 write('angle',['南','东南','东','东北','北','西北','西','西南'][Math.round(a/45)%8]+'　'+Math.round(a)%360+'°');
 if(spin||flow)request();
}
listen('turn',()=>{spin=!spin;clock=0;press($('turn'),spin);request()});
listen('animate',()=>{if(water==='dry')chooseWater('wet');flow=!flow;press($('animate'),flow);request()});
listen('restore',()=>{$('sun').value=44;$('dark').checked=false;setPose(0)});
function zoom(f){cam.span=clamp(cam.span*f,1.55,71);request()}
listen('plus',()=>zoom(.78));listen('minus',()=>zoom(1.28));
function move(dx,dy){
 spin=false;press($('turn'),false);
 cam.angle=(cam.angle-dx*.009)%(2*Math.PI);
 cam.pitch=clamp(cam.pitch+dy*.008,-1.36,Math.PI/2);
 request()
}
function gestures(c){
 const pair=()=>{let [a,b]=[...fingers.values()];return Math.hypot(a[0]-b[0],a[1]-b[1])};
 c.onpointerdown=e=>{c.setPointerCapture(e.pointerId);fingers.set(e.pointerId,[e.clientX,e.clientY])};
 c.onpointermove=e=>{
  let p=fingers.get(e.pointerId);if(!p)return;
  let was=fingers.size===2?pair():0;fingers.set(e.pointerId,[e.clientX,e.clientY]);
  if(fingers.size===2&&was>2)zoom(was/Math.max(3,pair()));
  if(fingers.size===1)move(e.clientX-p[0],e.clientY-p[1])
 };
 c.onlostpointercapture=c.onpointerup=c.onpointercancel=e=>{fingers.delete(e.pointerId);request()};
 c.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(clamp(e.deltaY,-160,160)*.0016))},{passive:false});
 c.ondblclick=()=>setPose(0);
 c.onkeydown=e=>{
  const x={ArrowLeft:[28,0],ArrowRight:[-28,0],ArrowUp:[0,18],ArrowDown:[0,-18]}[e.key];
  if(x){e.preventDefault();move(...x)}
  if(e.key==='+'||e.key==='=')zoom(.8);
  if(e.key==='-')zoom(1.25);
  if(e.key==='Home'){e.preventDefault();setPose(0)}
 };
}
gestures(canvas);
window.addEventListener('resize',()=>{request();sizeImage()});
document.addEventListener('visibilitychange',()=>{clock=0;request()});
// 管口位置来自原版脚石和相同轴心的展示件。
let port=81,filter=0;
const wherePort=r=>({48:'外圈小管',32:'内圈小管',8:'大管'}[r.ring])+' · '+String(r.id-(r.ring===48?0:r.ring===32?48:80)).padStart(2,'0')+' / '+r.ring;
function planView(){
 const s=D.mesh.sides[side],board=$('plan'),r=s.pipes[port-1];board.replaceChildren();
 mark('location',side);mark('filter',filter);
 const p=(u,v)=>[310+u*15,310+v*15];
 function label(x,y,text,col='#44675f',w=14){svg(board,'text',{x,y,'text-anchor':'middle','font-size':w,'font-family':'Microsoft YaHei, sans-serif',fill:col},text)}
 svg(board,'circle',{cx:310,cy:310,r:297,fill:'#faf6e6',stroke:'#aec1b6','stroke-width':1.3});
 const points=g=>g.map(([x,z])=>'M'+(302.5+x*15)+' '+(302.5+z*15)+'h15v15h-15Z').join('');
 svg(board,'path',{d:points(s.bank),fill:'#c4ad8c'});
 svg(board,'path',{d:points(s.tiles),fill:'#98c7bf'});
 for(let j=-18;j<=18;j++){
  let q=Math.sqrt(18.1**2-j*j)*15;
  svg(board,'path',{d:'M'+(310+j*15)+' '+(310-q)+'v'+(q*2)+' M'+(310-q)+' '+(310+j*15)+'h'+2*q,stroke:'#33574a','stroke-width':.45,opacity:j%5?.12:.35})
 }
 svg(board,'rect',{x:257.5,y:257.5,width:105,height:105,fill:'#f8edcf',stroke:'#466d64','stroke-width':2});
 svg(board,'rect',{x:266,y:266,width:88,height:88,fill:'none',stroke:'#ac8c59'});
 label(310,304,side?'东塔':'西塔','#1a4944',22);label(310,335,'7 × 7 格');
 label(310,2,'北','#38564f',19);label(-5,316,'西','#38564f',19);label(625,316,'东','#38564f',19);label(310,635,'南','#38564f',19);
 for(let q of s.pipes){
   let [x,y]=p(q.foot[0]-s.origin[0],q.foot[2]-s.origin[2]),sel=port===q.id;
   let node=svg(board,'g',{class:'node',role:'button','aria-label':wherePort(q),transform:'translate('+x+' '+y+')','aria-pressed':String(sel),tabindex:sel?'0':'-1',opacity:filter&&filter!==q.ring?.15:1});
   svg(node,'title',{},wherePort(q)+'　X '+q.foot[0]+'　Z '+q.foot[2]);
   if(sel)svg(node,'circle',{r:15,fill:'#fff0b3',stroke:'#973d1f','stroke-width':2});
   svg(node,'circle',{r:13,fill:'transparent'});
   if(q.ring===8)svg(node,'path',{class:'dot',d:'M0 -10L10 0L0 10L-10 0Z',fill:'#b04b2e',stroke:'#fffbe3','stroke-width':2});
   else svg(node,'circle',{class:'dot',r:7.2,fill:q.ring===32?'#e7f6ee':'#165e58',stroke:'#18514f','stroke-width':2});
   if(q.ring===32)svg(node,'circle',{r:3,fill:'#1f7971'});
   node.onclick=()=>{if(filter&&filter!==q.ring)filter=0;port=q.id;planView()};
   node.onkeydown=e=>{let step={ArrowLeft:-1,ArrowUp:-1,ArrowRight:1,ArrowDown:1}[e.key];if(step){e.preventDefault();nextPort(step);board.querySelector('[tabindex="0"]').focus()}}
 }
 write('portTitle',(side?'东池':'西池')+' · '+wherePort(r));
 let dst=$('portData');dst.replaceChildren();
 for(let [u,t]of [['池底脚心 · X, Z',r.foot[0]+'，'+r.foot[2]],['管口 · Y',r.mouth[1]],['直束净高',(r.head[1]-r.mouth[1]).toFixed(3)+' 格'],['管座及水线',r.amount+' 件']]){
  let box=el('div',null,dst);el('span',u,box);el('b',t,box)
 }
}
function nextPort(step){
 let ids=D.mesh.sides[side].pipes.filter(r=>!filter||r.ring===filter).map(r=>r.id);
 port=ids[(ids.indexOf(port)+step+ids.length)%ids.length];planView()
}
control('location',n=>{side=+n;planView();if(portFocus)lookPort(false);else setPose(pose,false)});
control('filter',n=>{filter=+n;if(filter)port=({48:1,32:49,8:81})[n];planView()});
listen('prevPort',()=>nextPort(-1));listen('nextPort',()=>nextPort(1));
function lookPort(open=true){
 stopMotion();let s=D.mesh.sides[side],r=s.pipes[port-1],x=r.foot[0]-s.origin[0],z=r.foot[2]-s.origin[2];
 pose=1;portFocus=port;spotlight=true;
 $('pipes').checked=true;$('rim').checked=true;
 cam.angle=Math.atan2(x,z)+.27;cam.pitch=.26;cam.focus=[x,r.ring===8?1.67:.83,z];cam.span=r.ring===8?6.38:4.46;
 chooseWater(r.ring===8?'big':'small');if(open)go('shape')
}
listen('portView',()=>lookPort());listen('sourceText',()=>paperGo('text1'));


// 为避免给残幅补出一条不存在的墨线，东池缺边的量读只画保留的一半。
let sheet=0,axis='ew';
const doc=k=>D.refs.find(e=>e.key===k);
function ruler(){
 mark('sheet',sheet);mark('axis',axis);
 const vert=axis==='ns',key=sheet?'groundE':'groundW',r=doc(key),u=D.dim.spots[key],g=u[axis];
 let [l,t,m,n]=r.rect,w=m-l,h=n-t,b=$('ruler');
 b.setAttribute('viewBox','0 0 '+w+' '+h);b.replaceChildren();
 svg(b,'image',{href:'双塔/图证/'+key+'.webp',x:0,y:0,width:w,height:h});
 if(!$('unmark').checked){
  let dx=u.ew.center,dy=u.ns.center,orange='#a14023',blue='#125453';
  let pos=(a,z)=>vert?[dx+z,a]:[a,dy+z];
  function stroke(x,y,z,r,col,dashed=''){
   let [x1,y1]=pos(x,y),[x2,y2]=pos(z,r);
   svg(b,'line',{x1,y1,x2,y2,stroke:col,'stroke-width':1.45,'stroke-dasharray':dashed})
  }
  const edge=g.left===null?g.center:g.left,v=g.reflected?g.right-g.center:g.span;
  stroke(edge,0,g.right,0,blue,'4 2');
  function interval(x,y,z,ink,label){
   stroke(x,z,y,z,ink);
   for(let i of [x,y]){
    stroke(i,0,i,z,ink,'2 2');stroke(i,z-3,i,z+3,ink);
    let [cx,cy]=pos(i,0);svg(b,'circle',{cx,cy,r:2.65,fill:ink,stroke:'#fbf6df','stroke-width':.73})
   }
   let [a,c]=pos((x+y)/2,z+(z<0?-14:14));
   let width=label.length*7+14;
   svg(b,'rect',{x:a-width/2,y:c-8,width,height:16,rx:3,fill:ink});
   svg(b,'text',{x:a,y:c+4,'font-size':10.6,fill:'#fff9e4','text-anchor':'middle'},label)
  }
  interval(edge,g.right,vert?51:45,blue,(g.reflected?'半宽 ':'池 ')+v+' px');
  interval(g.dark[0],g.dark[1],vert?(xOffset(dx)): -36,orange,'心 '+g.core+' px');
  function xOffset(px){return px<80?137:-49}
 }
 let name=(sheet?'东池':'西池')+(vert?' · 南北向':' · 东西向');
 write('reading',name);
 write('derive',g.reflected?'西侧被裁。东边距中心约 '+(g.right-g.center)+' 像素，方心宽 '+g.core+' 像素。仅保留为读图参考。':'原扫描中，方心宽 '+g.core+' 像素，池口宽 '+g.span+' 像素。按 '+g.core+' ÷ '+g.span+' × 34 换算，方心约 '+g.units.toFixed(3)+' 格。');
 $('values').replaceChildren();
 for(let n=0;n<2;n++)for(let k of ['ew','ns']){
   let v=D.dim.spots[n?'groundE':'groundW'][k],b=btn($('values'),'',()=>{sheet=n;axis=k;ruler()});
   el('span',(n?'东池':'西池')+(k==='ew'?'东西':'南北'),b);el('span',v.reflected?'单侧受裁':v.core+' / '+v.span+' px',b);
   el('span',v.reflected?'不计入':v.units.toFixed(3)+' 格',b);
   press(b,n===sheet&&k===axis);
 }
}
control('sheet',q=>{sheet=+q;ruler()});control('axis',q=>{axis=q;ruler()});
$('unmark').onchange=ruler;
listen('scan',()=>paperGo(sheet?'groundE':'groundW'));
const pages=[
 ['第十五图 · 正面铜版',[['whole','全图','三座池子围成半圈。两侧方塔比中间鹿犬池更靠前，中轴上可见水法背龛和后面的远瀛观。','pan',0],
 ['west','西塔','看石座上下的三道转折，再往上逐层数斜格。铜版画有透视缩短，不能从画面中的高度直接换算塔高。','wview',0],
 ['east','东塔','两座塔的层数和花口相应。塔前可见两种管架，低管更密，高管之间的空隙较大。','eview',0],
 ['flower','顶花','西塔顶端的花心朝向观者，弧水呈扇形散开。模型里的重瓣间距、背面和分股水路都含推定。','rays',4],
 ['lattice','斜格','铜版以斜线交织表现格心。挑角下另有向外伸出的卷曲细件。上部逐层内收，不能用等宽方柱代替。','drop',3],
 ['fishW','西鱼','南面鱼首朝右，尾端卷向画面左上。鱼下有两条弯曲的水纹。两边上沿突出，水自转角跌下。','west',1],
 ['fishE','东鱼','东座的游鱼与西座相向。两座都有内收角框，侧面受透视压缩，背部没有足够细节。','east',1],
 ['pipes','直管','前排低矮的莲托与高管交错。图中射出的水近乎垂直。两层小管和八个大管在模型中按等角度取整布点。','pipe',5]]],
 ['填彩本与地样',[['tint','填彩本','填彩本帮助判断同题轮廓，着色受摹印影响。两种版本不作为两次独立测量。','pan',0],
 ['groundW','西池平面','西池的正边略向外鼓，方心两侧都有完整墨迹。可在「量池心」分别测东西、南北两条线。','ring',5],
 ['groundE','东池平面','页面接缝截去了西边，保留竖向读数。模型仍以两池共用一组直径拟合。','side',5],
 ['explain','图说','图说将两侧石塔与喷水池列入大水法。平面用于确定位置和比例，立面花纹另看正面版画。','pan',0]]],
 ['管数、层数与转引',[['text1','管数一','原文写到十三层方塔、大管八、小管八十和水六尺。采用每池各一组的解释，管数是否应在两池间分配尚无定论。','wlow',5],
 ['text2','管数二','同一段记述见于另一册。可用来交叉辨字，不能视为第二份独立证据。','wbig',5],
 ['chain','逐级溢水','记述提供了逐级溢水的线索。模型从各层挑角下引水，每层四股，具体做法由铜版外观和对称关系推定。','drop',2],
 ['attribution','转引出处','此处接回原书脚注。相关叙述转引金勋的回忆，能说明水景意象，管路尺寸仍需地样或工程档互证。','wgrid',3]]]
];
let paperId=0;
const papers=pages.flatMap(r=>r[1]);
for(let [title,items]of pages){
 let group=el('div',null,$('volumes'));el('b',title,group);let row=el('div',null,group,'row');
 for(let [key,name]of items)btn(row,name,()=>paperGo(key),key)
}
function paperGo(k){paperId=papers.findIndex(x=>x[0]===k);go('papers')}
function archive(){
 const [k,title,note,frame,at]=papers[paperId],r=doc(k);
 mark('volumes',k);write('docNo',String(paperId+1).padStart(2,'0')+'　/　16');
 write('sourceLine','资料 '+String(r.book).padStart(3,'0')+'　·　文件第 '+r.page+' 页');
 write('archiveTitle',r.title);write('archiveNote',note);
 write('bookline',r.filename.split(/[\\/]/).at(-1).replace(/\.pdf$/i,'')+'　·　页序 '+r.page);
 write('origin',r.filename+'\n原图 '+r.sourceSizes.join(' × ')+' 像素\n截取框 '+r.rect.join('，')+'\n原文件 SHA-256 '+r.filehash);
 $('paperImage').src='双塔/图证/'+k+'.webp';$('paperImage').alt=r.title;
 let links=$('archiveLinks');links.replaceChildren();
 btn(links,'对照模型',()=>{side=['fishE','east','groundE'].includes(k)?1:0;setPose(at);go('shape')});
 btn(links,'看园中画面',()=>viewGo(frame,['west','east','pipe'].includes(frame)?'dry':'java'));
 if(k.startsWith('ground'))btn(links,'量池心',()=>{sheet=Number(k==='groundE');axis='ns';go('scale')});
 if(['pipes','text1','text2'].includes(k))btn(links,'数水管',()=>go('count'));
}
for(let [b,n]of [['docPrev',-1],['docNext',1]])listen(b,()=>{paperId=(paperId+n+papers.length)%papers.length;archive()});
for(let b of ['paperZoom','zoomPaper'])listen(b,()=>big($('paperImage').src,$('paperImage').alt));


// 游戏站位与离线研究视点分列。近景跳到对应池岸，不将空中视点当作玩家落脚点。
let cameraId=0,mode='java';
const captions={java:'开水',dry:'收水',plain:'方块',eve:'暮色',small:'小管',big:'大管',flower:'顶花',spill:'逐层'};
function viewGo(k,m){cameraId=D.frames.findIndex(r=>r.key===k);mode=m;go('walk')}
function shots(){
 let r=D.frames[cameraId];if(!r.modes.includes(mode))mode='java';
 let tabs=$('season');tabs.replaceChildren();
 for(let k of r.modes)btn(tabs,captions[k],()=>{mode=k;shots()},k);
 mark('season',mode);mark('album',r.key);
 let th=$('album').querySelector('[aria-pressed=true]');
 $('album').scrollLeft+=th.getBoundingClientRect().left+th.clientWidth/2-$('album').getBoundingClientRect().left-$('album').clientWidth/2;
 write('cameraType',(r.actual?'池岸站位':'研究近景')+'　·　'+String(cameraId+1).padStart(2,'0')+' / '+D.frames.length);
 write('viewTitle',r.title);write('note',r.note);
 let f=$('photo');f.src='双塔/画面/'+r.key+'-'+mode+'.webp';f.alt=r.title+' · '+captions[mode];
 write('visitCode',r.cmd);
 const info=$('mInfo');info.replaceChildren();
 if(r.actual){
  el('div','脚面　'+r.foot.join('，')+'　·　水平 '+r.yaw+'°　仰俯 '+r.pitch+'°',info);
  const test=D.survey[cameraId],warn=test.center?'正中视线穿过水束。收水后再看石刻。':'视线正中没有水束。';
  el('div',warn+' 开水时，瞄准点附近 27 条视线有 '+test.clear+' 条避开水束。',info,'band');
 }else{
   el('div','镜头　'+r.eye.map(v=>v.toFixed(2)).join('，'),info);
   el('div','此图从近处或空中取景。指令落在附近的「'+D.frames.find(k=>k.key===r.near).title+'」，可安全站立。',info,'band')
 }
 const links=$('viewPairs');links.replaceChildren();
 btn(links,'对照塔身',()=>{
  side=+(r.group==='e');let k=r.key;setPose(/fish|^west$|^east$/.test(k)?1:/lip|crest/.test(k)?2:/grid|drop/.test(k)?3:/lotus|tier|rays/.test(k)?4:/low|big|pipe|ring|rim/.test(k)?5:0);
  if(mode==='dry')chooseWater('dry');go('shape')
 });
 if(r.actual&&D.survey[cameraId].center)btn(links,mode==='dry'?'开水对照':'收水辨纹',()=>{mode=mode==='dry'?'java':'dry';shots()});
 btn(links,'看铜版',()=>paperGo(/fish|^west$|^east$/.test(r.key)?(r.group==='w'?'fishW':'fishE'):/grid|drop/.test(r.key)?'lattice':/lotus|rays|tier/.test(r.key)?'flower':/pipe|low|big/.test(r.key)?'pipes':'whole'));
}
for(let [i,r]of D.frames.entries()){
 let button=btn($('album'),'',()=>{cameraId=i;shots()},r.key);
 button.title=r.title;
 let img=el('img',null,button);img.alt=r.title;img.loading='lazy';img.src='双塔/画面/'+r.key+'-tiny.webp';
}
function nextView(n){cameraId=(cameraId+n+D.frames.length)%D.frames.length;shots()}
listen('eyePrev',()=>nextView(-1));listen('eyeNext',()=>nextView(1));
for(let id of ['largeView','photoZoom'])listen(id,()=>big($('photo').src,$('photo').alt));
document.addEventListener('keydown',ev=>{
 if(ev.defaultPrevented||$('viewer').open||ev.target.closest('input,canvas')||ev.altKey||ev.metaKey||ev.ctrlKey)return;
 if(page==='papers'||page==='walk'){
   let d=ev.key==='ArrowLeft'?-1:ev.key==='ArrowRight'?1:0;
   if(!d)return;
   ev.preventDefault();
   if(page==='papers'){paperId=(paperId+d+papers.length)%papers.length;archive()}
   if(page==='walk')nextView(d)
 }
});
setPose(0);
show(location.hash.slice(1));
})();
