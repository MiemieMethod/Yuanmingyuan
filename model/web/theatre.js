'use strict';
(()=>{
const D=playhouseData,B=D.book,S=D.chair,A='三园戏台/',R=document.getElementById('root'),$=s=>document.getElementById(s),
 Q=s=>Array.from(document.querySelectorAll(s)),on=(k,f)=>Q('[data-'+k+']').forEach(el=>el.onclick=()=>f(el.dataset[k],el)),
 set=(k,x)=>Q('[data-'+k+']').forEach(b=>b.setAttribute('aria-pressed',b.dataset[k]===String(x))),
 clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),rad=Math.PI/180,n2=n=>String(n).padStart(2,'0'),fnum=n=>n.toLocaleString('zh-CN'),
 image=(id,v='java')=>A+'景/'+id+'-'+v+'.webp',plate=id=>D.papers.find(p=>p.key===id),scene=id=>D.views.find(v=>v.key===id),
 src=id=>A+'据/'+plate(id).file,nav=(url,text,cls='boxlink')=>'<a class="'+cls+'" href="#'+url+'">'+text+'</a>',
 btn=(k,id,title,pressed=false)=>'<button data-'+k+'="'+id+'" aria-pressed="'+pressed+'">'+title+'</button>',
 code=(cmd,text='复制')=>'<button class="copy" data-cmd="/function '+cmd+'">/function '+cmd+'<span>'+text+'</span></button>',
 top=(ch,label,title,tools)=>'<div class="between topline"><div><div class="eyebrow">'+n2(ch+1)+'　'+['圆明园','长春园','绮春园','圆明园'][ch]+'　/　'+B.names[ch]+'　·　'+label+'</div><h1>'+title+'</h1></div><div class="tools">'+tools+'</div></div>',
 sel=(k,entries,id,label)=>'<select aria-label="'+label+'" id="'+k+'">'+entries.map(([a,b])=>'<option value="'+a+'"'+(a==id?' selected':'')+'>'+b+'</option>').join('')+'</select>',
 slider=(k,name,lo,hi,v,step=1)=>'<div class="range"><div class="between"><label for="'+k+'">'+name+'</label><output for="'+k+'" id="'+k+'N"></output></div><input type="range" id="'+k+'" min="'+lo+'" max="'+hi+'" step="'+step+'" value="'+v+'"></div>',
 measure=(name,value)=>'<div><strong>'+value+'</strong>'+name+'</div>',
 go=x=>{if(location.hash!=='#'+x)location.hash=x;else render()},
 jump=(url,label)=>nav(url,label+'<em>↗</em>','dash'),
 strip=(list,key,base)=>'<div class="strip">'+list.map(([a,b,c])=>'<button data-tile="'+base+'/'+a+'" aria-pressed="'+(key==a)+'"><img loading="lazy" src="'+c+'" alt=""><span>'+b+'</span></button>').join('')+'</div>';
let clean=()=>{},keyact=()=>{},active='stage',here='shaft',lastMode='java',peek='old',raf=0,loop=0,next=null;
function copy(){
 on('cmd',async (tx,b)=>{
  let s=b.querySelector('span'),t=s.innerText;
  try{await navigator.clipboard.writeText(tx)}catch(e){
   let i=document.createElement('textarea');i.value=tx;document.body.appendChild(i);i.select();
   let ok=document.execCommand('copy');i.remove();
   if(!ok){let r=document.createRange();r.selectNodeContents(b.firstChild);let p=window.getSelection();p.removeAllRanges();p.addRange(r);s.innerText='请按 Ctrl+C';return}
  }
  b.classList.add('ok');s.innerText='已复制';setTimeout(()=>{s.innerText=t;b.classList.remove('ok')},1300)
 })
}
const design={
 shaft:[0,'从中井看三层戏台','禄台、福台各留通井。云椅经两井降到寿台，停在盖板上方。拖动时间条，看四股细绳如何跟着椅身移动。','s1','rope',299,167,7,38.9,29,[0,0,0]],
 whole:[0,'清音阁正面','正中福、禄、寿三台朝北。拉开各层，能从地井读到井架。分层只为拆看，上下层之间的空隙不计入原高。','entire','scale',78,161,26,64,61,[0,3,0]],
 gear:[0,'辘轳、绳索和云椅','图和文字提到井、铜芯滑车、扶栏和四角悬绳。演示用空椅，椅身、轮径、绳饰和升降速度均属推定。','seat','well',299,154,16,4.15,5,[0,0,0]],
 both:[0,'两座扮戏楼之间','五间楼与九间倒座相向，以石路和天沟相连。试向下切到楼面，再从正上方读两排檐柱。','fly','channel',283,211,35,75,100,[0,8,0]],
 court:[1,'乐奏均天与扮戏房','扮戏房两卷与戏台相接，南面是月台。向下切到台基，再看台下的地井和石隧道。','tray','dig',289,205,34,70,79,[0,8,4]],
 double:[1,'从神心妙达到乐奏均天','由北向南是看戏殿、台口和两卷扮戏房。前檐至台口取十六格。用原图标尺复核，可见台口双线与台沿并不重合。','s11','trace',294,126,44,100,151,[0,6,0]],
 opera:[2,'庆乐升平的切角','台面连收边取十五格见方。向下切去屋顶，能看清北面两角如何从九格逐步向外展开。','s17','platform',296,151,31,48,61,[0,8,0]],
 window:[2,'正殿西窗与东套殿','西次间开窗看戏，明间座后留真门。东侧另有套殿和吟玉轩，向东走能从北山门出入。','s19','screen',295,21,33,71,120,[0,8,0]],
 front:[3,'慎德堂前卷','西梢作为戏场，东次设床与足踏。由西山窗间出入，前卷没有另立一座固定戏楼。','s20','four',298,-29,33,44,70,[0,5,0]],
 house:[3,'从慎德堂到履信书屋','切去前廊屋面，在内柱间找两处额位。西梢的旋梯和后廊两端隔断依晚图处理。','garden','last',288,29,37,76,100,[0,7,0]]
};
const chapterRooms=['whole','double','opera','house'],all=Object.keys(design),walks=B.walks.map(p=>p[0]),
 gallery=D.views.map(p=>p.key),proofs=D.papers.map(p=>p.key),available={stage:all,photo:gallery,paper:proofs,walk:walks.map(String)},
 seq=(vals,k,dir)=>vals[(vals.indexOf(k)+dir+vals.length)%vals.length],
 previous=(name='上一幅',next='下一幅')=>'<button data-skip="-1">← '+name+'</button><button data-skip="1">'+next+' →</button>',
 label=(sec,id)=>sec==='stage'?design[id][1]:sec==='walk'?D.ways[id].short:sec==='photo'?scene(id).title:plate(id).title,
 select=(sec,id)=>sel('chooser',available[sec].map((x,i)=>[x,n2(i+1)+'　'+label(sec,x)]),id,'选择'+({stage:'视角',photo:'场景',paper:'底本',walk:'路径'})[sec]);
function position(t){
 let y=S.high,t0=25;if(t<t0)return y;
 for(let [end,d,hold] of S.clock){
  if(t<=t0+d)return y+(end-y)*(t-t0)/d;
  if(t<t0+d+hold)return end;
  t0+=d+hold;y=end;
 }return y
}
function timeline(max,val,desc){
 return '<div class="timeline"><div class="bar"><button class="play" id="play">▶ 试演</button><input id="timer" type="range" min="0" max="'+max+'" step="1" value="'+val+'" aria-label="进度"><span class="tracknum" id="stamp"></span></div><small id="desc">'+desc+'</small></div>'
}
function clock(max,start,rate,act,title='试演'){
 let fresh=true,field=$('timer'),play=$('play'),running=false,present=start,origin,at;
 const show=(t,fast=false)=>{present=clamp(t,0,max);field.value=Math.round(present);act(present,fast)},
 stop=()=>{running=false;cancelAnimationFrame(loop);play.innerText='▶ '+(present>=max?'重播':present>0?'继续':title)},
 seek=t=>{fresh=false;show(t);stop()},
 spin=t=>{if(!running)return;show(origin+(t-at)*rate/1000,true);if(present>=max){seek(max);return}loop=requestAnimationFrame(spin)},
 toggle=()=>{if(running){seek(present);return}origin=fresh||present>=max?0:present;fresh=false;running=true;at=performance.now();play.innerText='Ⅱ 暂停';loop=requestAnimationFrame(spin)};
 field.oninput=()=>seek(+field.value);play.onclick=toggle;
 keyact=e=>{if(e.key===' '){e.preventDefault();toggle()}};
 return {seek,stop,toggle,show,now:()=>present,playing:()=>running}
}
function model(id){
 const [ch,title,note,pic,pg,way,yaw,tilt,scale,width,target]=design[id],data=D.rooms[id],
 [X,Y,Z]=data.org,bb=data.source.bounds,gear=id==='gear',cut=id==='shaft',show=gear||cut||id==='whole',
 [lx,ly,lz,rx,ry,rz]=bb||[],cY=id==='front'?76:ry+1,cZ=cut?1332:lz,cX=rx,fn=show?'ymy:theatre/p1':'ymy:theatre/c'+(ch+1),
 controls=gear?'<div class="tools" id="quick">'+[['seat','追随云椅'],['rope','看全索'],['gear','铜轴滑车'],['handle','转柄']].map(([k,s])=>btn('gear',k,s,k==='seat')).join('')+'</div>':
 slider('up','自上切去',ly+1,ry+1,cY)+slider('back','自北切去',lz,rz-1,cZ)+slider('left','自东切去',lx+1,rx,cX)+
 (show?slider('split','拉开四层',0,8,0,.5):'');
 R.innerHTML=top(ch,'立体剖看',title,select('stage',id)+previous('上处','下处'))+
 '<div class="pair"><section><div class="mat" id="model"><canvas id="plane" aria-label="'+title+'。拖动旋转，滚轮缩放，按住 Shift 拖动平移。" tabindex="0"></canvas><div class="tag" id="part"></div><div id="angle"></div><div class="hud">拖动旋转　·　滚轮缩放　·　按住 Shift 平移</div><div class="dock">'+
 '<button id="night" aria-pressed="false">暮色</button><button id="plan">俯视</button><button id="minus" aria-label="缩小">−</button><button id="plus" aria-label="放大">＋</button><button id="reset">复位</button></div></div>'+
 (show?timeline(D.motion.ticks,0,''):'')+
 '<div class="between caption"><span class="note">取自 Java 版　·　'+fnum(data.n)+' 件　·　'+(show?'悬绳与漆饰按文字推拟':'屋顶和地面可分层剖看')+'</span><div class="tools">'+nav('photo/'+pic,'看同位图')+nav('walk/'+way,'到现场走一趟')+'</div></div></section>'+
 '<aside><h2>'+(gear?'铜芯、细绳与长索':'拆看'+B.names[ch])+'</h2><p>'+note+'</p><hr>'+controls+
 (show?'<div class="tools">'+sel('lit',[[-1,'全部原色'],...S.layers.map((x,i)=>[i,'标亮 · '+x])],-1,'标亮机关部件')+(gear?'':'<button id="hide" aria-pressed="false">收起机关</button>')+'</div>':'')+
 '<div class="linkside">'+jump('paper/'+pg,'读图　'+plate(pg).title)+(show?jump('stage/'+(gear?'shaft':'gear'),gear?'回到中井剖面':'放大看轮轴与空椅'):'')+'</div>'+
 '<div class="tools">'+code(fn,show?'到寿台':'选站位')+(show?code('ystage:show','试演')+code('ystage:stop','撤下'):'')+'</div></aside></div>'+
 strip(all.map((x,i)=>[x,n2(i+1)+'　'+design[x][1],image(design[x][3])]),id,'stage');
 const plane=$('plane'),outer=$('model'),track=$('angle'),part=$('part');
 let az=yaw,el=tilt,span=scale,wide=width,zoom=1,pan=[0,0,0],focus=[...target],split=0,height=S.high,chairs=show,partID=-1,lit=-1,dark=false,
 maxY=gear?99:cY-Y,cutX=gear?99:cX-X,cutZ=gear?-99:cZ-Z,follow=gear,gmode='seat',anim=null,draw,live=true,fail=false,obs,disposed=false,timer=0;
 function loss(){
  if(disposed||fail)return;fail=true;live=false;if(anim)anim.stop();
  let image1=document.createElement('img');image1.src=image(pic);image1.alt=title;outer.prepend(image1);
  outer.insertAdjacentHTML('beforeend','<span class="fallback">当前环境无法绘制立体模型。可看同位对照和原图。</span>');plane.hidden=true;
  Q('#model button,aside select,aside input,#quick button,.timeline button,.timeline input,#hide').forEach(b=>b.disabled=true);
 }
 try{draw=stageGL(plane,D.rooms,loss)}catch(err){loss()}
 function paint(fast=false){
  if(!live)return;
  let ratio=plane.clientWidth/(plane.clientHeight||1),compass=(az%360+360)%360,aim=follow?[0,height-Y+1.49,0]:focus;
  track.innerText=['南','东南','东','东北','北','西北','西','西南'][Math.round(compass/45)%8]+'面　俯角 '+Math.round(el)+'°';
  let vspan=(Math.max(span,wide/Math.max(.1,ratio))+3*split)*zoom;
  let support=gear&&gmode!=='seat'; if(ratio<1.05)vspan*=1.135;
  try{draw({key:support?'shaft':id,rig:support,angle:az*rad,pitch:el*rad,focus:aim.map((v,i)=>v+pan[i]),span:vspan,part:partID,lit,light:2.45,
   maxY,dark,detail:1,split,centerY:gear?aim[1]:target[1],lightRadius:gear?Math.max(6,span):Math.hypot(scale,width)*.69+split,
   rise:height-S.high,cutX,cutZ,chairs:chairs&&!split},fast)}catch(e){loss()}
 }
 function repaint(fast=false){
  cancelAnimationFrame(raf);raf=requestAnimationFrame(()=>paint(fast));
  clearTimeout(timer);if(fast)timer=setTimeout(()=>paint(),180)
 }
 function toZoom(v){zoom=clamp(v,.08,4.6);repaint(true)}
 function display(t,fast){
  height=position(t);
  let p=t<25?'高悬':t<91?'下降至禄台':t<110?'在禄台停留':t<212?'下降至寿台':t<268?'在寿台停留':t<370?'上升至禄台':t<389?'在禄台停留':t<455?'升回井架':'归位';
  $('stamp').innerText=(t/20).toFixed(2)+' s';
  $('desc').innerText=(split?'分层时自动收起机关。合拢后可试演。':!chairs?'机关已收起。点“展开机关”查看试演。':p+'　·　椅底 Y '+height.toFixed(2)+'　·　全程 22.75 秒　·　按空格播放或暂停');
  part.innerText=gear?({seat:'空椅',rope:'悬绳全长',gear:'井架北面',handle:'北轴东端'})[gmode]:split?'地井、寿台、禄台、福台':cut?'清音阁　/　纵剖':'清音阁　/　全楼';
  if(fast)paint(true);else repaint()
 }
 if(show){anim=clock(D.motion.ticks,0,20,display);anim.show(gear?233:101);$('lit').onchange=e=>{lit=+e.target.value;repaint()}}
 const defaults=()=>{az=yaw;el=tilt;span=scale;wide=width;zoom=1;pan=[0,0,0];focus=[...target];follow=gear};
 function switchGear(v){
  gmode=v;defaults();set('gear',v);follow=v==='seat';
  if(v==='rope'){span=27;wide=20;az=163;el=6;focus=[0,1,-1]}
  if(v==='gear'){span=13.45;wide=19;az=152;el=35;focus=[0,9.7,-2.7]}
  if(v==='handle'){span=5.3;wide=7;az=117;el=18;focus=[5.8,9.56,-6]}
  display(anim.now())
 }
 on('gear',switchGear);
 function change(e){
  if(gear)return;
  maxY=+$('up').value-Y;cutX=+$('left').value-X;cutZ=+$('back').value-Z;
  $('upN').innerText=+$('up').value>ry?'全高':'Y < '+$('up').value;
  $('leftN').innerText=+$('left').value===rx?'全宽':'X < '+$('left').value;
  $('backN').innerText=+$('back').value===lz?'全深':'Z ≥ '+$('back').value;
  if(show){
   split=+$('split').value;$('splitN').innerText=split?split+' 格':'合拢';
   let on=chairs&&!split;if(!on)anim.stop();
   $('play').disabled=!on;$('lit').disabled=!on;$('timer').disabled=!on;$('hide').disabled=!!split;
   $('hide').innerText=chairs?'收起机关':'展开机关';$('hide').setAttribute('aria-pressed',!chairs);
   display(anim.now())
  }else part.innerText=+$('up').value<=ry?'剖面　Y '+$('up').value:B.names[ch]+'　/　全高';
  repaint(!!e)
 }
 if(!gear){Q('aside input').forEach(input=>input.oninput=change);if(show)$('hide').onclick=()=>{chairs=!chairs;change()};change()}
 $('plan').onclick=()=>{el=89.98;az=0;pan=[0,0,0];repaint()};
 $('night').onclick=()=>{dark=!dark;outer.classList.toggle('night',dark);$('night').setAttribute('aria-pressed',dark);$('night').innerText=dark?'日照':'暮色';repaint()};
 $('minus').onclick=()=>toZoom(zoom*1.21);$('plus').onclick=()=>toZoom(zoom/1.21);
 $('reset').onclick=()=>{
  defaults();chairs=show;
  if(show){lit=-1;$('lit').value=-1;anim.seek(gear?233:101)}
  if(gear)switchGear('seat');else{Q('aside input').forEach(i=>i.value=i.defaultValue);change()}
  if(dark)$('night').click();repaint()
 };
 plane.onwheel=e=>{e.preventDefault();toZoom(zoom*Math.exp(clamp(e.deltaY,-170,170)*.0019))};
 plane.ondblclick=()=>$('reset').click();
 let down=new Map(),dist=()=>{let [a,b]=[...down.values()];return Math.max(1,Math.hypot(a.x-b.x,a.y-b.y))};
 plane.onpointerdown=e=>{plane.setPointerCapture(e.pointerId);down.set(e.pointerId,{x:e.clientX,y:e.clientY})};
 plane.onpointermove=e=>{
  if(!down.has(e.pointerId))return;
  let last=down.get(e.pointerId),dx=e.clientX-last.x,dy=e.clientY-last.y,scale=down.size>1?dist():0;down.set(e.pointerId,{x:e.clientX,y:e.clientY});
  if(scale){toZoom(zoom*scale/dist());return}
  if(e.shiftKey||e.buttons===2){
   let u=zoom*(Math.max(span,wide*plane.clientHeight/plane.clientWidth)+split*3)/plane.clientHeight,a=az*rad,b=el*rad,c=Math.cos,s=Math.sin;
   pan[0]+=(-dx*c(a)-dy*s(a)*s(b))*u;pan[1]+=dy*c(b)*u;pan[2]+=(dx*s(a)-dy*c(a)*s(b))*u
  }else{az-=dx*.39;el=clamp(el+dy*.31,-42,89.98)}
  repaint(true)
 };
 plane.oncontextmenu=e=>e.preventDefault();
 plane.onpointercancel=plane.onlostpointercapture=plane.onpointerup=e=>{down.delete(e.pointerId);repaint()};
 obs=new ResizeObserver(()=>repaint());obs.observe(plane);
 let ke=keyact;
 keyact=e=>{if(e.key===' '&&$('play')?.disabled)return;if(e.key==='+'||e.key==='=')toZoom(zoom/1.21);else if(e.key==='-')toZoom(zoom*1.21);else ke(e)};
 clean=()=>{disposed=true;live=false;cancelAnimationFrame(raf);cancelAnimationFrame(loop);clearTimeout(timer);obs.disconnect();plane.getContext('webgl2')?.getExtension('WEBGL_lose_context')?.loseContext()};
 repaint()
}
const ties={
 s1:'rope',s2:'scale',s3:'scale',s4:'pit',s5:'rope',s6:'well',s7:'lower',s8:'channel',s9:'lower',s10:'pair',s11:'trace',s12:'spans',s13:'size',s14:'dig',s15:'south',s16:'side',s17:'platform',s18:'screen',s19:'screen',s20:'bed',s21:'foot',s22:'four',s23:'words',s24:'list',s25:'scale',s26:'channel',s27:'south',s28:'words',
 entire:'scale',seat:'rope',brass:'well',bar:'well',fly:'channel',tray:'pair',lake:'south',garden:'last'
};
const variants={java:'现稿',dusk:'暮色',bare:'撤下空椅',second:'在禄台',third:'两台之间',old:'修订前'};
function photo(k){
 let v=scene(k),c=v.ch,pg=plate(ties[k]),station=+k.slice(1),s=B.stops[station-1],
 room=['bar','seat','brass'].includes(k)?'gear':pg.room,id=s?s.route:design[room][5],
 options=v.variants,main=options.includes(lastMode)?lastMode:'java',ratio=50,compare=false,get=o=>variants[o],
 extra=options.includes(peek)&&peek!==main?peek:options.find(x=>x!==main),
 group=D.views.filter(p=>p.ch===c),show=options.length>1;
 R.innerHTML=top(c,'同位对照',v.title,select('photo',k)+previous())+
 '<div class="pair"><section><div class="mat" id="photos" style="--ratio:'+v.width+'/'+v.height+'"><img id="base" alt="'+v.title+'">'+
 '<div class="overlay" id="overlay" hidden><img id="over" alt=""></div><div class="compare" id="line" hidden></div><div class="tag" id="leg"></div></div>'+
 (show?'<div class="timeline"><div class="between"><div class="tools">'+options.map(x=>btn('var',x,get(x),main===x)).join('')+'</div><button id="compare" aria-pressed="false">左右对照</button></div><div id="pane" hidden><div class="bar"><span id="legend"></span><input id="edge" type="range" value="50" min="0" max="100" aria-label="分界位置">'+sel('right',options.map(t=>[t,get(t)]),extra,'右侧图像')+'</div></div></div>':'')+
 '<div class="between caption"><span class="note">视场角 '+v.deg+'°　·　画幅 '+v.width+' × '+v.height+'</span><a id="full" target="_blank" rel="noopener">另开大图 ↗</a></div></section>'+
 '<aside><div class="tools">'+B.names.map((x,i)=>btn('ch',i,x,c===i)).join('')+'</div><hr><h2>'+(s?'第 '+n2(station)+' 处站位':'补充视角')+'</h2><p>'+v.note+'</p>'+
 '<p class="note" id="mode"></p><div class="card">'+(s?'<div class="tiny">站位　X　Y　Z</div><div class="numeral">'+s.feet.join('　')+'</div>':'<div class="tiny">离线取景　X　Y　Z</div><div class="numeral">'+v.eye.join('　')+'</div>')+
 '<div class="tools" style="margin-top:10px">'+code('ymy:theatre/'+(s?'p'+station:'c'+(c+1)),s?'到此处':'选站位')+
 (v.phase===null?'':code('ystage:show','试演'))+'</div></div><div class="linkside">'+jump('stage/'+room,design[room][1])+jump('paper/'+pg.key,'原图　'+pg.title)+jump('walk/'+id,'步行　'+D.ways[id].short)+'</div></aside></div>'+
 strip(group.map(x=>[x.key,x.title,image(x.key)]),k,'photo');
 function slide(){
  $('overlay').style.clipPath='inset(0 0 0 '+ratio+'%)';$('line').style.left=ratio+'%';$('edge').value=ratio
 }
 function loadView(){
  if(main===extra)extra=options.find(x=>x!==main);
  let d=compare?[main,extra]:[main];
  $('base').src=image(k,main);$('full').href=image(k,main);$('leg').innerText=d.map(get).join('　/　');
  $('photos').style.cursor=compare?'ew-resize':'default';
  $('mode').innerText=d.includes('old')?'修订前取自第三十一轮总装，同眼位、同视角。装裱和光色可能有差异。':
   d.includes('dusk')?'暮色为离线光照模拟。':v.phase!==null?'悬挂位置按试演中的瞬间取样。到寿台后运行试演指令可从头观看。':'取景按最终存档的方块分布。';
  if(!show)return;
  $('compare').setAttribute('aria-pressed',compare);$('compare').innerText=compare?'结束对照':'左右对照';
  for(let n of ['overlay','line','pane'])$(n).hidden=!compare;
  $('right').value=extra;Array.from($('right').options).forEach(o=>o.disabled=o.value===main);
  set('var',main);if(compare){$('over').src=image(k,extra);$('legend').innerText=get(main);slide()}
 }
 on('ch',x=>go('photo/s'+B.chapters[x][0]));
 if(show){
  on('var',x=>{main=lastMode=x;loadView()});
  $('right').onchange=e=>{extra=peek=e.target.value;loadView()};
  $('edge').oninput=e=>{ratio=+e.target.value;slide()};
  $('compare').onclick=()=>{compare=!compare;loadView()};
  let pointer=e=>{let r=$('photos').getBoundingClientRect();ratio=clamp(100*(e.clientX-r.left)/r.width,0,100);slide()};
  $('photos').onpointerdown=e=>{if(compare){e.preventDefault();$('photos').setPointerCapture(e.pointerId);pointer(e)}};
  $('photos').onpointermove=e=>{if(compare&&$('photos').hasPointerCapture(e.pointerId))pointer(e)};
  keyact=e=>{if(e.key===' '){e.preventDefault();$('compare').click()}}
 }
 loadView()
}
function paper(k){
 let p=plate(k),c=p.ch,view=scene(p.pair),list=D.papers.filter(r=>r.ch===c);
 R.innerHTML=top(c,'原图与尺度',p.title,select('paper',k)+previous())+
 '<div class="pair"><section><div class="mat" id="paper"><img id="paperImage" src="'+src(k)+'" alt="'+p.title+'" draggable="false">'+
 '<div class="tag" id="mag"></div><div class="dock"><button id="smaller" aria-label="缩小">−</button><button id="bigger" aria-label="放大">＋</button><button id="actual">原像素</button><button id="fit">适配</button></div></div>'+
 '<div class="between caption"><span class="note">拖动平移　·　滚轮或双指缩放　·　双击放大</span><a href="'+src(k)+'" target="_blank" rel="noopener">原裁图 ↗</a></div></section><aside><div class="tools">'+
 B.names.map((x,i)=>btn('chapter',i,x,c===i)).join('')+'</div><hr><div class="eyebrow">资料 '+p.id+'　/　文件第 '+p.page+' 页</div><h2>'+p.cite+'</h2><p>'+p.note+'</p>'+
 '<p class="note">原页 '+p.original.join(' × ')+' 像素。截取自左上坐标 '+p.rect[0]+'、'+p.rect[1]+' 起的图文'+(p.turn?'，转向后阅读':'')+'。<a href="资料回查.html#'+String(p.id).padStart(3,'0')+'">查原书 ↗</a></p><hr>'+
 '<a href="#photo/'+p.pair+'"><img class="thumb" src="'+image(p.pair)+'" alt="">对照实景　'+view.title+' ↗</a>'+jump('stage/'+p.room,'立体剖看　'+design[p.room][1])+'</aside></div>'+
 strip(list.map(x=>[x.key,x.title,src(x.key)]),k,'paper');
 const frame=$('paper'),img=$('paperImage'),fit=()=>Math.min(frame.clientWidth/p.width,frame.clientHeight/p.height);
 let z=1,x=0,y=0,points=new Map();
 function apply(){
  let s=fit()*z;
  x=clamp(x,-Math.max(0,(s*p.width-frame.clientWidth)/2),Math.max(0,(s*p.width-frame.clientWidth)/2));
  y=clamp(y,-Math.max(0,(s*p.height-frame.clientHeight)/2),Math.max(0,(s*p.height-frame.clientHeight)/2));
  img.style.transform='translate('+x+'px,'+y+'px) scale('+z+')';
  $('mag').innerText=Math.round(s*100)+'%　·　'+p.width+' × '+p.height
 }
 function zoom(q,e){
  let a=clamp(q,1,Math.max(12,2/fit())),b=frame.getBoundingClientRect(),dx=e?e.clientX-b.left-b.width/2:0,dy=e?e.clientY-b.top-b.height/2:0;
  x=dx+(x-dx)*a/z;y=dy+(y-dy)*a/z;z=a;apply()
 }
 $('smaller').onclick=()=>zoom(z/1.42);$('bigger').onclick=()=>zoom(z*1.42);
 $('fit').onclick=()=>zoom(1);$('actual').onclick=()=>zoom(1/fit());
 img.onwheel=e=>{e.preventDefault();zoom(z*Math.exp(clamp(-e.deltaY,-210,210)*.00192),e)};
 img.ondblclick=e=>zoom(z>=3?1:3,e);
 img.onpointerdown=e=>{points.set(e.pointerId,e);img.setPointerCapture(e.pointerId)};
 const dist=()=>{let [u,v]=[...points.values()];return Math.max(2,Math.hypot(u.clientX-v.clientX,u.clientY-v.clientY))};
 img.onpointermove=e=>{
  let b=points.get(e.pointerId);if(!b)return;
  let d=points.size>1?dist():0;points.set(e.pointerId,e);
  if(d){let [u,v]=[...points.values()];zoom(z*dist()/d,{clientX:(u.clientX+v.clientX)/2,clientY:(u.clientY+v.clientY)/2})}
  else{x+=e.clientX-b.clientX;y+=e.clientY-b.clientY;apply()}
 };
 img.onlostpointercapture=img.onpointercancel=img.onpointerup=e=>points.delete(e.pointerId);
 on('chapter',n=>go('paper/'+D.papers.find(q=>q.ch==n).key));
 keyact=e=>{if(e.key==='+'||e.key==='=')zoom(z*1.42);if(e.key==='-')zoom(z/1.42);if(e.key==='0')zoom(1)};
 let o=new ResizeObserver(apply);o.observe(frame);apply();clean=()=>o.disconnect()
}
function walk(key){
 const n=+key,q=D.ways[key],c=B.paths.findIndex(s=>s.includes(n)),P=q.pts,N=q.steps,
 stations=B.stops.map((p,i)=>({...p,id:i+1})).filter(p=>p.route===n).sort((a,b)=>a.step-b.step),
 [xmin,zmin,xmax,zmax]=[Math.min(...P.map(p=>p[0])),Math.min(...P.map(p=>p[2])),Math.max(...P.map(p=>p[0])),Math.max(...P.map(p=>p[2]))],
 w=xmax-xmin,h=zmax-zmin,m=Math.min(793/(w+6),324/(h+5)),
 [a,b]=q.ys,mid=(a+b)*.5,x=i=>474+(P[i][0]-(xmin+xmax)*.5)*m,y=i=>226+(P[i][2]-(zmin+zmax)*.5)*m,
 xx=i=>83+808*i/N,yy=i=>518-94*(P[i][1]-mid)/Math.max(1,b-a),
 path=(l,r)=>P.map((v,i)=>l(i).toFixed(1)+','+r(i).toFixed(1)),
 xy=path(x,y),uv=path(xx,yy),
 pl=(points,col,width,extra='')=>'<polyline points="'+points+'" stroke="'+col+'" stroke-width="'+width+'" stroke-linecap="round" stroke-linejoin="round" fill="none" '+extra+'/>',
 dot=(u,v,r,color,extra='')=>'<circle cx="'+u+'" cy="'+v+'" r="'+r+'" fill="'+color+'" stroke="#fffcf2" stroke-width="3" '+extra+'/>',
 markers=stations.map((s,i)=>'<a href="#photo/s'+s.id+'"><title>'+s.label+'</title>'+dot(x(s.step),y(s.step),9,'#ba965a')+dot(xx(s.step),yy(s.step),6,'#ba965a')+'</a>').join('');
 let reverse=0,values=xy,slope=uv,ani,steps=[],elev=[];
 R.innerHTML=top(c,'台前台后　/　第 '+key+' 路',q.name,select('walk',key)+previous('上路','下路'))+
 '<div class="pair"><section><div class="mat" id="route"><svg viewBox="0 0 948 620" aria-label="行走路线和高度剖面图"><defs><clipPath id="window"><rect x="0" y="0" width="948" height="435"/></clipPath></defs><g clip-path="url(#window)"><image id="basegrid" style="image-rendering:pixelated" opacity=".79" preserveAspectRatio="none"/></g><g font-size="18" fill="#595949">'+
 '<path d="M890 82v-38l-7 14 7-5 7 5-7-14" stroke="#23564b" fill="#23564b" stroke-width="2"/><text x="890" y="34" text-anchor="middle">北</text>'+
 '<rect x="9" y="10" width="133" height="39" rx="1" fill="#fffdf4" opacity=".93"/><text id="floor" x="22" y="36">平面</text><rect x="0" y="435" width="948" height="185" fill="#f8f4e9"/><text x="28" y="466">脚底高度　Y</text>'+
 '<path d="M83 471h808M83 565h808" stroke="#aba998" stroke-dasharray="6 5"/><text x="72" y="494" text-anchor="end">'+b+'</text><text x="72" y="570" text-anchor="end">'+a+'</text>'+
 '<text id="e0" x="83" y="598"></text><text id="e1" x="890" y="598" text-anchor="end"></text></g>'+
 pl(xy.join(' '),'#fffaf1',11)+pl(xy.join(' '),'#21645b',6.5)+pl(uv.join(' '),'#608578',4)+pl('','#a8442d',7,'id="trace"')+pl('','#a8442d',4,'id="rise"')+
 dot(x(0),y(0),9,'#18483d')+dot(x(N),y(N),9,'#18483d')+markers+
 '<g pointer-events="none">'+dot(0,0,10,'#9b3020','id="xy"')+dot(0,0,8,'#9b3020','id="uv"')+'</g></svg></div>'+
 timeline(N,0,'')+'<div class="between caption"><div class="tools">'+btn('dir',0,'正走',true)+btn('dir',1,'回程')+'</div><span id="tp"></span></div>'+
 '<div class="note">北朝上。底图跟随脚位换层，深色为身侧构件，横纹为梯级，蓝色为水。红线标出已走的路，点金色站位看实景。'+q.note+'</div></section>'+
 '<aside><h2 id="heading"></h2><p id="tip"></p><div class="metres">'+measure('步',N)+measure('最低点',a)+measure('最高点',b)+'</div><hr><div class="eyebrow">沿途看点</div>'+
 '<div id="stops" class="linkside"></div><hr><h3>'+B.names[c]+'　·　'+B.paths[c].length+' 条路线</h3>'+
 '<div class="legs">'+B.paths[c].map(r=>btn('walk',r,D.ways[r].short,r===n)).join('')+'</div>'+
 '<div class="tools">'+B.names.map((x,i)=>btn('route',i,x,c===i)).join('')+'</div></aside></div>';
 const plan=D.plans[n],[X,Y,Z,E,T,F]=plan.source.bounds,W=E-X,H=F-Z,
  background=$('basegrid'),colors=[
    '#e3ded2','#85b7b7','#8eab81','#ba7a52','#b8955c','#796e5d','#664131','#815a45','#8d8377','#6f746f',
    '#f2ecdf','#9dc3bd','#adc49c','#c68e58','#d1ad6c','#bba591','#916a52','#b9895d','#aaa394','#b8afa3',
    '#f1eedf','#a5c9c6','#c5d1a6','#dbc7ac','#dcc69a','#d9ceba','#ddcdae','#e0c6a0','#d4cdb9','#dfdfd3',
    '#d1cbb9','#c1c3b4'
  ];
 let layer=-1,cache={};
 const canvas=document.createElement('canvas');canvas.width=W*5;canvas.height=H*5;
 let pen=canvas.getContext('2d');
 const pixel=(X-(xmin+xmax)*.5-.5)*m+474,line=(Z-(zmin+zmax)*.5-.5)*m+226;
 for(let [k,v]of Object.entries({x:pixel,y:line,width:W*m,height:H*m}))background.setAttribute(k,v);
 function floorAt(h){
  h=Math.floor(h);
  if(h===layer)return;layer=h;
  if(!cache[h]){
   let buf=atob(plan.levels[h]);
   for(let i=0;i<buf.length;i++){
    let v=buf.charCodeAt(i),x=(i%W)*5,y=Math.floor(i/W)*5;
    pen.fillStyle=colors[v];pen.fillRect(x,y,5,5);
    if(v<10){pen.strokeStyle='rgba(67,46,19,.27)';pen.lineWidth=.44;pen.strokeRect(x+.25,y+.25,4.5,4.5)}
    if(v===4||v===14||v===24){pen.fillStyle='rgba(80,58,37,.38)';pen.fillRect(x,y+1,5,.69);pen.fillRect(x,y+3,5,.69)}
    if(v===3||v===13){pen.fillStyle='#7e331f';pen.fillRect(x+1.2,y+1.2,2.6,2.6)}
   }
   cache[h]=canvas.toDataURL('image/png')
  }
  background.setAttribute('href',cache[h]);$('floor').textContent='平面　Y '+h;
 }
 function move(t){
  let i=Math.round(t),j=reverse?N-i:i;
  floorAt(P[j][1]);
  $('stamp').innerText=i+' / '+N;$('desc').innerText='脚位　X '+P[j][0]+'　Y '+P[j][1]+'　Z '+P[j][2];
  $('trace').setAttribute('points',steps.slice(0,i+1).join(' '));$('rise').setAttribute('points',elev.slice(0,i+1).join(' '));
  for(let [k,u,v]of [['xy',x,y],['uv',xx,yy]]){$(k).setAttribute('cx',u(j));$(k).setAttribute('cy',v(j))}
  set('step',j)
 }
 function change(d){
  reverse=+d;set('dir',d);steps=reverse?[...values].reverse():values;elev=reverse?[...slope].reverse():slope;
  $('e0').textContent=q.ends[reverse];$('e1').textContent=q.ends[1-reverse];
  $('heading').innerText=q.ends[reverse]+' → '+q.ends[1-reverse];$('tip').innerText=q.tips[reverse];
  $('tp').innerHTML=code('ywalk:go/'+(2*n-1+reverse),'跟路标走');
  $('stops').innerHTML=(reverse?[...stations].reverse():stations).map(s=>'<div class="between">'+btn('step',s.step,'第 '+(reverse?N-s.step:s.step)+' 步')+nav('photo/s'+s.id,s.label+' ↗','')+'</div>').join('');
  on('step',v=>ani.seek(reverse?N-v:+v));copy();ani.seek(0)
 }
 on('walk',x=>go('walk/'+x));on('dir',change);on('route',x=>go('walk/'+B.paths[x][0]));
 ani=clock(N,0,5,move,'循路');change(0);clean=()=>ani.stop()
}
function turn(d){go(active+'/'+seq(available[active],here,+d))}
function render(){
 clean();clean=()=>{};keyact=()=>{};cancelAnimationFrame(loop);
 let [f,k]=location.hash.slice(1).split('/');
 if(!Object.hasOwn(available,f))f='stage';
 if(!available[f].includes(k))k=available[f][0];
 active=f;here=k;
 Q('[data-nav]').forEach(a=>{let current=a.dataset.nav===f;a.classList.toggle('on',current);if(current)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
 ({stage:model,photo,paper,walk})[f](k);
 $('chooser').onchange=e=>go(f+'/'+e.target.value);
 on('skip',turn);on('tile',go);copy();
 let tile=document.querySelector('[data-tile][aria-pressed=true]');
 if(tile)tile.parentElement.scrollLeft=tile.offsetLeft-tile.parentElement.clientWidth/2;
 document.title=label(f,k)+'　·　三园戏台';window.scrollTo(0,0)
}
window.addEventListener('keydown',e=>{
 if(e.altKey||e.ctrlKey||e.metaKey||e.target.matches('select, input, textarea')||e.target.closest('a,button')&&(e.key===' '||e.key==='Enter'))return;
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();turn(e.key==='ArrowRight'?1:-1)}else keyact(e)
});
window.addEventListener('hashchange',render);render()
})();
