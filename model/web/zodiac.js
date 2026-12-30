'use strict';
(()=>{
const D=haiData,F=D.facts,P=D.slots,$=id=>document.getElementById(id),rad=Math.PI/180,
root='海晏堂水钟/',pic=k=>root+'景/'+k+'.webp',doc=k=>root+'图/'+k+'.webp',
cap=(x,l,h)=>Math.max(l,Math.min(h,x)),pad=(x,n=2)=>String(x).padStart(n,'0'),
title=k=>P[k].branch+P[k].name,seq=(n,f)=>Array.from({length:n},(_,i)=>f(i)).join(''),
button=(label,data,active=false)=>'<button '+data+(active?' class="active"':'')+'>'+label+'</button>',
copy=(key,name='复制')=>'<button data-copy="/function '+key+'" class="copy">/function '+key+'<span>'+name+'</span></button>',
link=(dest,s)=>'<a href="#'+dest+'">'+s+'</a>',
thumb=(src,label,desc='')=>'<button class="showcase" data-expand="'+src+'" title="'+label+'" data-desc="'+desc+'"><img src="'+src+'" alt="'+label+'"><span class="big">放大 ↗</span></button>',
facts=rows=>'<div class="facts">'+rows.map(([label,val,unit])=>'<div><small>'+label+'</small><b>'+val+(unit?'<em> '+unit+'</em>':'')+'</b></div>').join('')+'</div>',
showcase=(k,name,desc='')=>thumb(pic(k),name,desc),
on=(name,event,cb)=>$(name).addEventListener(event,cb),
click=(selector,fn)=>document.querySelectorAll(selector).forEach(el=>el.onclick=()=>fn(el)),
pressed=(sel,key,val)=>document.querySelectorAll(sel).forEach(b=>b.setAttribute('aria-pressed',String(b.dataset[key]===String(val)))),
scope='class="shelf"';
const main=$('content'),gl=document.createElement('canvas');
gl.tabIndex=0;gl.setAttribute('aria-label','可转动的三维模型，方向键旋转，加减键缩放，按零复位。');
let softCanvas=null,toast=0,paint=null,broken=false,state={},tab='seat',scene=6,pose='all',theme=false,selection=-1,film=0,live=false,clock=0,zoom=1,retry=false;
function tip(t){clearTimeout(toast);$('toast').textContent=t;$('toast').hidden=false;toast=setTimeout(()=>$('toast').hidden=true,2600)}
async function clip(s){
 try{if(!navigator.clipboard)throw Error();await navigator.clipboard.writeText(s)}
 catch(e){const box=document.createElement('textarea');box.value=s;document.body.append(box);box.select();let ok=document.execCommand('copy');box.remove();if(!ok){prompt('请复制游戏指令',s);return}}
 tip('已复制　'+s)
}
function enlarge(src,title,details=''){
 const dialog=$('zoom'),im=$('bigimg');
 $('bigtitle').textContent=title;$('bigtext').textContent=details;$('bigtext').hidden=!details;
 im.alt=title;im.onload=()=>resizeImg('fit');
 if(!dialog.open)dialog.showModal();
 im.src=src;if(im.complete)resizeImg('fit')
}
function resizeImg(kind){
 let im=$('bigimg'),box=$('bigbox');if(!im.naturalWidth)return;
 const fit=Math.min(box.clientWidth/im.naturalWidth,box.clientHeight/im.naturalHeight),
 x=(box.scrollLeft+box.clientWidth/2)/(im.width||1),y=(box.scrollTop+box.clientHeight/2)/(im.height||1);
 zoom=cap(kind==='fit'?fit:kind==='1'?1:zoom*(kind==='plus'?1.43:1/1.43),Math.min(.1,fit),6);
 im.style.width=Math.round(zoom*im.naturalWidth)+'px';
 box.scrollLeft=cap(x,0,1)*im.width-box.clientWidth/2;box.scrollTop=cap(y,0,1)*im.height-box.clientHeight/2
}
click('[data-zoom]',b=>b.dataset.zoom==='exit'?$('zoom').close():resizeImg(b.dataset.zoom));
$('bigimg').onclick=()=>resizeImg('plus');
document.addEventListener('click',e=>{
 const a=e.target.closest('[data-copy],[data-expand],[data-go]');if(!a)return;
 if(a.dataset.copy)clip(a.dataset.copy);
 if(a.dataset.expand)enlarge(a.dataset.expand,a.title,a.dataset.desc);
 if(a.dataset.go)location.hash=a.dataset.go;
});
function strip(k){return '<div class="strip" aria-label="依地支选座">'+seq(12,i=>'<button aria-pressed="'+(i===k)+'" data-go="seat/'+(i+1)+'" title="'+title(i)+'，'+P[i].row+'列第'+P[i].indexFromAxis+'座"><img alt="" src="'+pic('h'+i)+'"><span><small>'+P[i].branch+'</small> '+P[i].name+'</span></button>')+'</div>'}
function modelPanel(pool){
 return '<div class="canvas'+(pool?' pond':'')+(theme?' dark':'')+'" id="frame">'+
 '<div class="float nw"><span class="badge" id="scope"></span></div>'+
 '<div class="float ne">'+button('复位','id="reset"')+button('−','id="out" aria-label="缩小"')+button('＋','id="in" aria-label="放大"')+'</div>'+
 '<div class="float sw">'+(pool?button('西望东','data-angle="west"')+button('鸟瞰','data-angle="high"')+button('俯视','data-angle="plan"'):button('正面','data-angle="front"')+button('侧面','data-angle="side"')+button('背面','data-angle="back"'))+'</div>'+
 '<div class="float se">'+button('转光','id="light"')+button('暗底','id="dark" aria-pressed="'+theme+'"')+'</div></div>'+
 '<div class="split caption small"><span id="hint">拖动旋转，滚轮缩放。按住 Shift 拖动可平移。</span><span id="count"></span></div>'
}
function defaultState(){
 let isPool=tab==='pool',k=scene,z=F.figures[k],head=!isPool&&pose==='head',body=!isPool&&pose==='body';
 let focus=[0,body?.947:1.371,.032],angle=-z.azimuth*rad,pitch=.115,span=body?2.63:3.43;
 if(head){
   const f=z.base.map((x,i)=>x-F.anchors[k][i]);
   focus=[f[0]+Math.sin(angle)*z.depth*.125,f[1]+z.height*.50,f[2]+Math.cos(angle)*z.depth*.125];
   span=Math.max(z.height*1.54,z.breadth*1.31,z.depth*1.31)
 }
 let w=$('frame').clientWidth,h=$('frame').clientHeight;
 if(isPool){angle=-Math.PI/2-.31;pitch=.625;span=Math.max(38,60*h/w);focus=[1.3,1.15,0]}
 else span*=Math.max(1,.91*h/w);
 return {key:isPool?'west':String(k),focus,span,angle:angle+(isPool?0:-.43),pitch,split:0,part:head?1:body?2:-1,lit:-1,light:angle-.89,maxY:99,dark:theme,detail:.37,
 centerY:isPool?1:1.45,lightRadius:isPool?39:2.14,cutX:99,cutZ:-99,rig:true,chairs:false,rise:0,waterSeat:-1,waterWindow:[0,1],flow:0,choose:-1}
}
function software(){
 if(softCanvas)return fallback();
 try{
   softCanvas=document.createElement('canvas');
   softCanvas.setAttribute('aria-hidden','true');softCanvas.style.pointerEvents='none';
   gl.style.opacity=0;gl.after(softCanvas);paint=haiSoft(softCanvas,D.mesh.packets);
   if($('hint'))$('hint').textContent='兼容显示。拖动旋转，滚轮缩放。';
   if(state.key)paint(state)
 }catch(e){fallback()}
}
function fallback(){
 broken=true;
 if(!$('frame')||$('flat'))return;
 gl.hidden=true;
 const im=document.createElement('img');im.className='fallback';im.id='flat';im.alt='无立体绘制时的存档原景';
 im.src=pic(tab==='pool'?'high':(pose==='head'?'h':'a')+scene);
 $('frame').prepend(im);$('hint').textContent='立体显示未启用，改用存档取景。可继续换座和查图。';
 document.querySelectorAll('.float button').forEach(b=>b.disabled=true)
}
function draw(fast=false){
 if(!$('frame'))return;
 if(broken){fallback();return}
 try{paint(state,fast)}catch(err){software()}
}
function mount(){
 $('frame').prepend(gl);
 if(softCanvas){gl.after(softCanvas);$('hint').textContent='兼容显示。拖动旋转，滚轮缩放。'}
 if(!paint&&!broken){
  if(new URLSearchParams(location.search).has('cpu'))software();
  else try{paint=haiGL(gl,D.mesh.packets,software)}catch(err){software()}
 }
 state=defaultState();
 draw();
 $('reset').onclick=()=>{let a=defaultState();Object.assign(state,{focus:a.focus,span:a.span,angle:a.angle,pitch:a.pitch,light:a.light});draw()};
 $('out').onclick=()=>scale(1.21);$('in').onclick=()=>scale(1/1.21);
 $('light').onclick=()=>{state.light+=Math.PI/3;draw()};
 $('dark').onclick=()=>{state.dark=theme=!theme;$('frame').classList.toggle('dark',theme);$('dark').setAttribute('aria-pressed',theme);draw()};
 click('[data-angle]',b=>{
  let ang=defaultState(),a=-F.figures[scene].azimuth*rad;
  const angles={front:[a,0],side:[a-1.57,.087],back:[a+Math.PI,.06],west:[-1.571,.295],plan:[-Math.PI/2,Math.PI/2],high:[-2.17,.907]};
  [state.angle,state.pitch]=angles[b.dataset.angle];state.focus=ang.focus;state.span=ang.span;state.light=state.angle-.79;draw()
 })
}
function scale(d){state.span=cap(state.span*d,...(tab==='pool'?[2,149]:[.21,8]));draw()}
let prev=null;
gl.addEventListener('pointerdown',e=>{prev=[e.clientX,e.clientY];gl.setPointerCapture(e.pointerId)});
gl.addEventListener('pointermove',e=>{
 if(!prev||!gl.hasPointerCapture(e.pointerId))return;
 const [x,y]=prev,dx=e.clientX-x,dy=e.clientY-y;prev=[e.clientX,e.clientY];
 if(e.shiftKey){
  let q=state.span/gl.clientHeight,c=Math.cos,s=Math.sin,a=state.angle,b=state.pitch;
  state.focus[0]-=q*(dx*c(a)+dy*s(a)*s(b));state.focus[1]+=q*dy*c(b);state.focus[2]+=q*(dx*s(a)-dy*c(a)*s(b))
 }else{state.angle-=dx*.009;state.pitch=cap(state.pitch+dy*.009,-1.55,1.57)}draw(true)
});
gl.addEventListener('lostpointercapture',()=>{prev=null;draw()});
gl.addEventListener('wheel',e=>{e.preventDefault();scale(Math.exp(cap(e.deltaY,-145,145)*.0016))},{passive:false});
gl.onkeydown=e=>{
 if(!['ArrowUp','ArrowDown','ArrowLeft','ArrowRight','+','-','=','0'].includes(e.key))return;
 e.preventDefault();
 if(e.key==='0')$('reset').click();
 if(e.key==='+'||e.key==='=')scale(.89);
 if(e.key==='-')scale(1.12);
 state.angle+=(e.key==='ArrowLeft'?-.13:e.key==='ArrowRight'?.13:0);
 state.pitch=cap(state.pitch+(e.key==='ArrowUp'?.115:e.key==='ArrowDown'?-.115:0),-1.55,1.57);draw()
};
window.addEventListener('resize',()=>{if($('zoom').open)resizeImg('fit');draw()})
function excerpt(k){
 const s=P[k],p=s.plate,[w,h]=D.assets['图/'+p+'.webp'],[x,y]=s.marks.eye;
 let dx=cap(x-258,0,w-520),dy=cap(y-96,0,h-287);
 let view=[dx,dy,520,287].join(' '),name='第十幅　·　'+s.row+'列近景',note='金色短线下方为'+title(k)+'。画中向着中轴的一侧称内侧。';
 return '<button class="paper" title="'+name+'" data-expand="'+doc(p)+'" data-desc="'+note+'"><svg role="img" aria-label="海晏堂西面局部，'+title(k)+'所在位置" viewBox="'+view+'"><image width="'+w+'" height="'+h+'" href="'+doc(p)+'"/><path stroke="#762b13" fill="#e5af49" stroke-width="1.4" d="M'+(x-7)+' '+(y-62)+'h14l-7 13z"/><path stroke="#8d3c20" stroke-width="2" d="M'+x+' '+(y-84)+'v22"/></svg><span class="action">展开全列 ↗</span></button>'
}
function seat(){
 const k=scene,s=P[k],z=F.figures[k],m=s.measuredCm,h=!!m.height,view=D.show.views[k];
 const file=[13,11,11,13,0,0,12,0,11,0,0,11][k],plate=k%2?1:2;
 const dim=(cm,t)=>cm?cm:'未见',actual=m.height?'图录校高':'比例推拟';
 const desc=m.length?'图录同时记首长与首高。':m.height?'图录可查首高，首长与宽度由轮廓推求。':'图录未见实测尺寸，首部和颈长由版画推拟。';
 main.innerHTML=strip(k)+'<div class="layout"><div class="left">'+modelPanel(false)+
 '<div class="tabs" id="modes">'+button('全像','data-pose="all"')+button('铜首','data-pose="head"')+button('衣身与持物','data-pose="body"')+button('分层看','data-pose="apart"')+'</div>'+
 '<div class="more"><div class="split"><h3>构件辨识</h3><span class="small">点选以标出位置</span></div><div class="shelf actions" id="parts"></div></div>'+
 '</div><aside class="right"><div class="kicker">西池　/　'+s.row+'列　/　自中轴起第 '+s.indexFromAxis+' 座</div>'+
 '<div class="split"><h2>'+title(k)+'</h2><span class="verdict">'+actual+'</span></div>'+
 '<p class="summary">'+s.posture+s.hand+'</p>'+excerpt(k)+
 '<div class="split small"><span>资料 200　·　文件第 13 页　·　第十幅</span>'+link('paper/'+plate,'查图上三点 ↗')+'</div>'+
 facts([['图录首高',dim(m.height),h?'厘米':''],['图录首长',dim(m.length),m.length?'厘米':''],['模型首高',+z.height.toFixed(3),'格']])+
 '<p class="small">'+desc+'每格折 50 厘米，服色与细纹为推拟。'+(file?link('paper/'+file,'核图录 ↗'):'')+'</p>'+
 '<section class="more"><div class="split"><h3>到座前看</h3>'+link('pool/'+(k+1),'试喷这一口 →')+'</div><div class="actions">'+copy('yzodiac:look/'+pad(k+1))+'</div>'+
 '<p class="small">脚下为石沿。X '+view.foot[0]+'　Y '+view.foot[1]+'　Z '+view.foot[2]+'。进入游戏后先站定。</p></section></aside></div>'+
 '<section class="more"><div class="split"><h2>同座近看</h2><span class="small">按存档渲染，点击图片放大</span></div><div class="compare">'+
 [['h','首部侧面'],['p','座前站位'],['a','Java 展示实体'],['b','总装方块稿']].map(([p,label])=>'<figure>'+showcase(p+k,title(k)+'　·　'+label)+'<figcaption>'+label+'</figcaption></figure>').join('')+'</div></section>';
 mount();
 function set(mode){
  pose=mode;selection=-1;state=defaultState();if(pose==='apart'){state.split=.87;state.span*=1.33;state.pitch=.19;state.lightRadius=2.81}
  const modes={all:'全像',head:'铜首',body:'衣身',apart:'分层示意'};
  $('scope').textContent=title(k)+'　·　'+modes[pose];
  let parts=Object.keys(z.layers).map(Number).filter(m=>m<=8&&(pose!=='head'||m>=5)&&(pose!=='body'||m<5));
  $('count').textContent=parts.reduce((sum,l)=>sum+z.layers[l],0)+' 个展示件';
  $('parts').innerHTML=button('全部','data-piece="-1"')+parts.map(i=>button(F.layers[i]+' '+z.layers[i],'data-piece="'+i+'"')).join('');
  pressed('[data-pose]','pose',mode);pressed('[data-piece]','piece',-1);
  click('[data-piece]',b=>{let v=+b.dataset.piece;state.lit=state.lit===v?-1:v;pressed('[data-piece]','piece',state.lit);draw()});
  if(broken&&$('flat'))$('flat').src=pic((pose==='head'?'h':'a')+k);
  draw()
 }
 click('[data-pose]',b=>set(b.dataset.pose));set(pose)
}
function water(){
 let k=scene,total=D.show.ticks/20,jet=-2,top=false,rate=1,origin=0,base=0,auto=false;
 main.innerHTML='<div class="layout"><div class="left">'+modelPanel(true)+
 '<div class="transport"><div class="split"><div class="line">'+button('播放轮喷','id="play"')+button('从头','id="start"')+button('正午齐喷','id="noon"')+button('1 倍','id="rate"')+'</div>'+
 '<div class="time"><b id="at">0.0</b> <span>/ '+total+' 秒</span></div></div><input id="scrub" aria-label="推演进度" type="range" value="0" min="0" max="'+total+'" step=".02"><div class="split small"><span>子鼠起　·　每座 2.4 秒</span><span>末段另演正午齐喷</span></div></div>'+
 '<div class="shelf actions">'+button('池岸与台阶','id="shore" aria-pressed="true"')+button('版画定格','id="engraving" aria-pressed="false"')+button('选中座像','id="tint" aria-pressed="true"')+'</div></div>'+
 '<section class="right"><div class="kicker">海晏堂西面　/　轮喷推演</div><div class="split"><h2 id="current"></h2><span class="verdict" id="position"></span></div>'+
 '<p id="first" class="summary"></p><div class="small more">北列　·　自外端向中轴</div><div class="poolPad" id="north"></div>'+
 '<div class="small" style="margin-top:14px">南列　·　自外端向中轴</div><div class="poolPad" id="south"></div>'+
 '<div class="split actions"><a id="openSeat" href="#seat/7">近看这座 ↗</a>'+link('paper/3','铜版原景 ↗')+'</div>'+
 '<p class="info">地支按子至亥交错轮流。后出文字也有每小时一处的说法。演示把一昼夜缩短到约 32 秒，齐喷时长与水压均为推拟。</p>'+
 '<p class="small">默认定格取黑白本可辨的马口一弧。乾隆六十年已有拆管记录，不能由此断定毁前仍按时运行。'+link('paper/16','查拆撤记录')+'</p>'+
 '<section class="more"><h3>在游戏中演示</h3><p>先到西南岸，等池边的座像加载出来。</p><div class="actions">'+copy('ymy:geo/g0788','到岸')+copy('ymy:zodiac','菜单')+copy('yzodiac:cycle','轮喷')+copy('yzodiac:stop','中止')+'</div>'+
 '<details class="details"><summary>单口、齐喷与定格开关</summary><p>游戏中的马口水弧与粒子演示各自独立。定格开关会保留。若已离开西池，先回岸再恢复。</p><div class="actions" id="morecommands"></div></details></section></section></div>';
 mount();let tint=true;
 for(let row of ['north','south'])$(row).innerHTML=seq(6,i=>{let k=(row==='north'?11:10)-2*i;return button(title(k),'data-stream="'+k+'"')});
 function display(t,steady=false){
  clock=cap(t,0,total);let j=Math.min(12,Math.floor((clock+.0001)/2.4)),time=clock-2.4*j,len=j===12?3.2:2.4;
  const end=clock>=total-.00001;
  let display=top?6:end?-1:j;
  if(jet!==display||auto===steady){
   jet=display;auto=!steady;
   let a=display<0?0:display===12?6:display,s=P[a];
   $('current').textContent=top?'马口定格':end?'演示结束':j===12?'正午同喷':title(a);
   $('scope').textContent=top?'第十幅　·　马口静景':end?'十二时已过':j===12?'十二口　·　齐喷':title(a)+'　·　'+s.row+'列';
   $('position').textContent=top?'据铜版':end?'已收水':j===12?'十二口':s.row+'列第 '+s.indexFromAxis+' 座';
   $('first').textContent=top?'常设的水弧由马口出发，末端落在独喷一侧。':end?'点选任一座，核对它的水口与落点。':j===12?'两列同向独喷出水。这段单独演示，不占某一时辰。':s.posture+' '+s.hand;
   $('openSeat').href='#seat/'+(a+1);$('openSeat').textContent='近看'+title(a)+' ↗';
   $('morecommands').innerHTML=copy('ymy:zodiac/h'+pad(a+1),'短喷')+copy('yzodiac:noon','齐喷')+copy('yzodiac:hide','收起')+copy('yzodiac:ink','恢复');
   pressed('[data-stream]','stream',display);
   $('count').textContent=end?'演示结束':top?'马口 73 个静态水件':(j===12?588:D.show.counts[j])+' 处水点';
   if(broken&&$('flat'))$('flat').src=pic(display===12?'high':display===6?'set1':display%2?'set-1':'set1')
  }
  let flight=j===12?.74:F.arcs[Math.min(j,11)].duration;
  state.waterSeat=top||end?-1:j;state.waterWindow=steady?[0,1]:[Math.max(0,(time-len+flight)/flight),Math.min(1,(time+.14)/flight)];
  state.choose=tint&&display<12?display:-1;state.chairs=top;state.flow=clock;
  $('engraving').setAttribute('aria-pressed',top);
  $('scrub').value=clock;$('at').textContent=clock.toFixed(1);
  draw(live)
 }
 function pause(){live=false;cancelAnimationFrame(film);$('play').textContent=clock>=total?'重播':'继续轮喷'}
 function frame(at){
   if(!live)return;let elapsed=(at-origin)*rate/1000;
   if(base+elapsed>=total){display(total);pause();draw();return}
   if(Math.abs(base+elapsed-clock)>.033)display(base+elapsed);
   film=requestAnimationFrame(frame)
 }
 function play(){
   top=false;origin=performance.now();base=clock>=total?0:clock;live=true;$('play').textContent='暂停';
   display(base);film=requestAnimationFrame(frame)
 }
 function start(t){pause();top=false;clock=t;play()}
 click('[data-stream]',b=>{pause();top=false;display(2.4*(+b.dataset.stream)+1.1,true);$('play').textContent='继续轮喷'});
 $('play').className='primary';
 
 $('start').onclick=()=>start(0);$('noon').onclick=()=>start(28.8);
 $('rate').onclick=()=>{let running=live;pause();rate=rate===1?2:rate===2?.5:1;$('rate').textContent=rate+' 倍';if(running)play()};
 $('scrub').oninput=e=>{pause();top=false;display(+e.target.value)};
 $('shore').onclick=()=>{state.rig=!state.rig;$('shore').setAttribute('aria-pressed',state.rig);draw()};
 $('tint').onclick=()=>{tint=!tint;$('tint').setAttribute('aria-pressed',tint);state.choose=tint&&jet<12?jet:-1;draw()};
 $('engraving').onclick=()=>{pause();top=!top;display(15.5,true)};
 display(k*2.4+1.1,true);
 $('play').onclick=()=>{if(live){pause();draw()}else if($('play').textContent==='播放轮喷')start(0);else play()}
}
const scenes=['西面正观','池与双梯','双鱼贝壳','北梯细泉','折角花板','西南岸','南列六座','北列六座'];
const blurbs=['从西向东看，中央承水，两列石座向外展开。近处的独喷会遮挡后方一部分视线。','取高位辨别大池、阶间小池与转折。铜版的透视和地盘图有差别，模型保留西侧独喷。','双鱼之间的水向下落。贝壳在两排座像的内端，花板与叠石在这里相接。','两跑石梯各以十二个半格从高处下降，中间有平段。花口向上，槽间垂水向下。','北侧花板的八段折角、内框与卷草按铜版轮廓转译。石纹与纹饰深度为推拟。','这是玩家可站的西南岸一带。马口水弧越过池面，左近为独喷。','由左向右为鼠、虎、龙、马、猴、狗。前三座的高度随身势和兽首尺寸变化。','由左向右为猪、鸡、羊、蛇、兔、牛。看猪前的弧形与交叉长物、蛇的合袖和兔扇。'];
function gallery(){
 let i=scene,[key,eye,target,angle]=D.views[i];
 const w=D.way;
 main.innerHTML='<section class="gallery"><div class="split rule"><h2>'+scenes[i]+'</h2><div class="tabs" id="versions">'+button('日景','data-v=""',true)+button('暮景','data-v="-dusk"')+button('总装方块稿','data-v="-base"')+'</div></div>'+
 '<div id="currentImage"></div><div class="split caption"><p>'+blurbs[i]+'</p><span class="small">机位 '+eye.join('　')+'　/　视角 '+angle+'°</span></div>'+
 '<div class="thumbs">'+D.views.map(([k],j)=>button('<img alt="" src="'+pic(k)+'">'+scenes[j],'data-go="view/'+(j+1)+'"',i===j)).join('')+'</div></section>'+
 '<div class="layout more"><article><div class="kicker">步道 '+w.no+'　/　'+w.steps+' 步</div><h2>'+w.name+'</h2><p class="summary">'+w.ends.join('　→　')+'</p><p>'+w.note+'</p><p class="small">取景包含高空和离水近处。沿步道游览时，实际站位与视野会有差别。</p></article>'+
 '<aside class="right"><h3>在游戏跟随路标</h3><div class="actions">'+copy('ywalk:go/603','去程')+copy('ywalk:go/604','回程')+copy('ywalk:stop','收起路标')+'</div></aside></div>';
 function select(v){document.querySelectorAll('[data-v]').forEach(b=>b.classList.toggle('active',b.dataset.v===v));$('currentImage').innerHTML=showcase(key+v,scenes[i]+'　·　'+(v===''?'日景':v==='-base'?'总装方块稿':'暮景'),blurbs[i])}
 click('[data-v]',b=>select(b.dataset.v));select('')
}
function paper(){
 const i=scene,[key,name,id,page,note]=D.plates[i],src=doc(key),[w,h]=D.assets['图/'+key+'.webp'];
 const marks=i<2,group=i===0?[11,9,7,5,3,1]:[0,2,4,6,8,10];
 const label='资料 '+pad(id,3)+'　·　文件第 '+page+' 页';
 main.innerHTML='<div class="spread"><div class="left gallery"><div class="split rule"><h2>'+name+'</h2><a href="资料回查.html#'+pad(id,3)+'">'+label+' ↗</a></div>'+
 '<div id="sheet"></div>'+(marks?'<div class="split actions"><div class="tabs" id="register">'+button('原图','data-mark="none"')+button('眼位','data-mark="eye"')+button('座唇折角','data-mark="plinthCorner"')+button('板心','data-mark="panel"')+'</div><button id="enlarge">展开原图 ↗</button></div>':'')+
 '<p class="summary">'+note+'</p><p class="small">所标为文件页序，可能与印刷页码不同。'+(marks?'眼位、折角和板心是据版画手点的近似位置，原图误差约 5 至 15 像素。':'本页供查证，不能从斜视图直接量取建筑实高。')+'</p>'+
 (marks?'<div class="actions">'+group.map(k=>button(title(k)+' ↗','data-go="seat/'+(k+1)+'"')).join('')+'</div>':'')+
 '</div><div class="right"><div class="split rule"><h3>图证与记载</h3><span class="small">'+pad(i+1)+' / '+D.plates.length+'</span></div><div class="cards">'+D.plates.map((r,k)=>button('<small>'+pad(r[2],3)+'　·　'+r[3]+' 页</small>'+r[1],'data-go="paper/'+(k+1)+'"',k===i)).join('')+'</div></div></div>'+
 '<div class="layout more"><section><h2>七首校尺</h2><table class="measures"><thead><tr><th>座像</th><th>图录高 / 厘米</th><th>图录长 / 厘米</th><th>成品高 / 格</th></tr></thead><tbody>'+P.map((s,k)=>{
   let m=s.measuredCm;
   return m.height?'<tr><td>'+link('seat/'+(k+1),title(k))+'</td><td>'+m.height+'</td><td>'+(m.length||'未见')+'</td><td>'+F.figures[k].height.toFixed(3)+'</td></tr>':''
 }).join('')+'</tbody></table></section>'+
 '<aside class="right"><h3>一格折合 50 厘米</h3><p>先按座心和花板的位置排列，再按图录所记的长度、高度调整七件铜首。以独立回读的八角点复量。所有宽度均按可见比例取形。</p><p class="info">龙、蛇、羊、鸡、狗未见同等尺寸记录，依第十幅推拟。两列摆向、颈部接缝、坐姿细节和表面颜色都有解释成分。</p><p>史料并未给出每一时段的出水时长。'+link('pool/7','对读水钟推演 →')+'</p></aside></div>';
 function overlay(which){
  let extra=which==='none'?'':group.map(k=>{
    let [x,y]=P[k].marks[which],ty=which==='eye'?y-57:y-47;
    return '<path d="M'+x+' '+(ty+7)+' V'+(y-13)+'" stroke="#792e18" stroke-width="3"/><circle cx="'+x+'" cy="'+y+'" r="11" fill="none" stroke="#fff4ca" stroke-width="7"/><circle cx="'+x+'" cy="'+y+'" r="11" fill="none" stroke="#9a3215" stroke-width="4"/><rect x="'+(x-50)+'" y="'+(ty-38)+'" width="100" height="48" rx="6" fill="#75321a"/><text x="'+x+'" y="'+(ty-3)+'" text-anchor="middle" fill="#fff9df" font-size="32">'+title(k)+'</text>'
  }).join('');
  $('sheet').innerHTML='<svg role="img" aria-label="'+name+'" viewBox="0 0 '+w+' '+h+'" style="width:100%"><image width="'+w+'" height="'+h+'" href="'+src+'"/>'+extra+'</svg>';
  pressed('[data-mark]','mark',which)
 }
 if(marks){click('[data-mark]',b=>overlay(b.dataset.mark));$('enlarge').onclick=()=>enlarge(src,name,note);overlay('eye')}
 else $('sheet').innerHTML=thumb(src,name,note)
}
function render(){
 live=false;cancelAnimationFrame(film);
 if($('zoom').open)$('zoom').close();
 const [screen,id]=location.hash.slice(1).split('/');
 tab=['seat','pool','view','paper'].includes(screen)?screen:'seat';
 let max=tab==='view'?D.views.length:tab==='paper'?D.plates.length:12;
 scene=cap(Number.isInteger(Number(id))?Number(id)-1:tab==='seat'||tab==='pool'?6:0,0,max-1);
 document.querySelectorAll('nav a').forEach(a=>{
  if(tab===a.dataset.tab){a.setAttribute('aria-current','page');a.classList.add('active')}else{a.classList.remove('active');a.removeAttribute('aria-current')}
  if(['seat','pool'].includes(tab)&&['seat','pool'].includes(a.dataset.tab))a.href='#'+a.dataset.tab+'/'+(scene+1)
 });
 ({seat,view:gallery,pool:water,paper})[tab]();
 document.title=({seat:title(scene<12?scene:0),view:scenes[scene],pool:'水钟推演',paper:D.plates[scene]?.[1]})[tab]+' · 海晏堂水钟';
 window.scrollTo(0,0)
}
window.addEventListener('hashchange',render);render()
})();
