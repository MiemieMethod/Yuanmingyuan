'use strict';
(()=>{
const D=window.cascadeData,$=id=>document.getElementById(id),q=s=>[...document.querySelectorAll(s)],txt=(id,s)=>{$(id).textContent=s},on=(id,f)=>$(id).onclick=f;
const pressed=(e,x)=>e.setAttribute('aria-pressed',String(!!x)),flag=(id,x)=>pressed($(id),x),hidden=(id,x)=>$(id).hidden=!!x;
const make=(tag,p,label)=>{const e=document.createElement(tag);if(label!=null)e.textContent=label;p.append(e);return e};
function add(id,label,k,fn){let a=make('button',$(id),label);a.dataset.key=String(k);a.onclick=()=>fn(k);return a}
function mark(id,k,reveal=false){
 const root=$(id);
 for(const b of root.querySelectorAll('button[data-key]')){
  let same=b.dataset.key===String(k);pressed(b,same);
  if(same&&reveal){
    let x=b.getBoundingClientRect(),y=root.getBoundingClientRect();
    if(x.left<y.left||x.right>y.right)root.scrollLeft+=x.left-y.left+(x.width-y.width)/2;
  }
 }
}
function values(id,list){
 const d=$(id);d.replaceChildren();
 for(let [name,s]of list){make('dt',d,name);make('dd',d,s)}
}
let noteTimer;
function toast(s){clearTimeout(noteTimer);txt('toast',s);noteTimer=setTimeout(()=>txt('toast',''),2900)}
async function copy(s){
 try{await navigator.clipboard.writeText(s);toast('命令已复制，按 T 粘贴即可使用')}
 catch{const a=document.createElement('textarea');a.style='position:fixed;left:0;bottom:0';a.value=s;document.body.append(a);a.select();let ok=false;try{ok=document.execCommand('copy')}catch{}a.remove();if(ok)toast('命令已复制');else prompt('复制游戏命令',s)}
}
function fill(id,label,src){let e=$(id);e.alt=label;e.src=src}
const near=k=>'水帘/细部/'+k+'.webp',paper=k=>'水帘/图证/'+k+'.webp',photo=(k,m='java')=>'水帘/画面/'+k+'-'+m+'.webp';
const rad=Math.PI/180,clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),CH='一二三四五六七';
let boxScale=1,focusPoint=[.5,.5];
function resizeBox(){
 const a=$('full'),b=$('scroll');if(!a.naturalWidth||!b.clientWidth)return;
 const w=Math.min(b.clientWidth,a.naturalWidth*b.clientHeight/a.naturalHeight)*boxScale;
 a.parentElement.style.width=w+'px';a.style.width='100%';a.style.height='auto';
 b.scrollLeft=focusPoint[0]*b.scrollWidth-b.clientWidth/2;b.scrollTop=focusPoint[1]*b.scrollHeight-b.clientHeight/2
}
function openBox(src,title,point){
 const a=$('full');$('twin').hidden=true;txt('boxTitle',title);a.alt=title;
 focusPoint=point||[.5,.5];boxScale=point?3.2:1;
 $('lightbox').showModal();a.onload=resizeBox;a.src=src;if(a.complete)resizeBox()
}
function zbox(s){const b=$('scroll');focusPoint=[(b.scrollLeft+b.clientWidth/2)/b.scrollWidth,(b.scrollTop+b.clientHeight/2)/b.scrollHeight];boxScale=clamp(s,1,9);resizeBox()}
on('less',()=>zbox(boxScale/1.51));on('more',()=>zbox(boxScale*1.51));on('fit',()=>zbox(1));on('close',()=>$('lightbox').close());
let drag=false;const big=$('full'),scroll=$('scroll');
big.onclick=e=>{if(drag)return;let a=big.getBoundingClientRect();focusPoint=[(e.clientX-a.left)/a.width,(e.clientY-a.top)/a.height];boxScale=boxScale!==1?1:2.35;resizeBox()};
big.onpointerdown=e=>{drag=false;if(e.pointerType!=='mouse')return;let x=e.clientX,y=e.clientY,a=scroll.scrollLeft,b=scroll.scrollTop;big.setPointerCapture(e.pointerId);big.onpointermove=q=>{if(!(q.buttons&1))return;if(Math.hypot(q.clientX-x,q.clientY-y)>3)drag=true;scroll.scrollLeft=a+x-q.clientX;scroll.scrollTop=b+y-q.clientY};big.onpointerup=()=>big.onpointermove=null};
let page='',pose=0,level=4,solo=false,tint=false,night=false,flow=false,spin=false;
const poses=[
 ['全壁','大水法七级水帘',-16,7,[0,18.75,2.16],45.7,41,0,'whole','court','wall','沿池向北，水从狮口经七道石盘落下。先认两根高柱，再找龛内的狮首、上方的双重涡卷和扇形冠。','wet'],
 ['狮首','狮口吐水',-23,7,[0,20.385,.4],4.39,4.9,10,'mask','mouth','head','随龛口抬头看狮首，鬣毛在两颊向内回卷。选「狮口」可单看最初一股水。耳窝、齿和吐水管的细部为推拟。','mouth'],
 ['双卷','卷端含花',8,1,[0,27.833,.7],17,19.3,6,'pendant','petal','top','大卷在下，卷首包住一朵花。往上还有一对较小的卷叶，中间悬着一串渐细的饰物。两道卷形见于资料 005。','dry'],
 ['贝冠','七扇与三瓣',-4,-5,[0,34.74,.35],9.15,11.2,8,'pendant','crest','top','冠顶的七扇大叶依次向外铺开，下面三枚直瓣被一对小卷托住。这里按图上纹样分瓣，与叠盘级数分别考察。','dry'],
 ['瓶花','柱上与柱间',-24,8,[-12.74,23.12,.65],26.2,16.5,4,'west','west','leg','长颈瓶立在大柱上，矮盆树置于侧墙顶。长瓶下方有方托，颈口束一圈垂叶。花木品种和石色未定。','dry'],
 ['反卷','反卷抱蕊',28,10,[10.1,7.96,3.53],10.3,12.6,2,'fan','low','leg','低处的反卷向内，卷尖之间嵌花蕊，扇瓣展开在下方。转到斜侧可看见它们伸出壁面的深浅。','dry'],
 ['水帘','一水七叠',36,9,[0,10.431,7.82],26.7,19,11,'seven','profile','seven','收水后从上数到下，最末一道临池。水幕遮蔽的两道级线按七级记载推分，各盘出挑和间距是本版选择。','wet'],
 ['背面','背后的石墙',158,8,[0,18.49,-1.849],46,43.5,0,'whole','rear','remain','从北向南看壁龛背面。后部未见同尺度立面，采用素石和少量收口线。转回正面可与有图证的雕饰比较。','dry']
];
let cam={key:'wall',angle:0,pitch:0,focus:[0,18,1],span:46,mask:0,lit:-1,light:-42*rad,flow:-1,maxY:43,centerY:16,lightRadius:33,dark:false,detail:.66,level:0,only:false};
const water={dry:[],mouth:[12],lip:[13],falls:[14,15],wet:[12,13,14,15]},waterLabels={dry:'收水',mouth:'狮口',lip:'盘沿',falls:'水帘',wet:'全开'};
let mode='wet',engine=null,cv=$('model'),frame=0,clock=0,ratio=1,core=[46,41],slow=false,axis=false;
function updateSpan(){
 let a=cv.clientWidth/Math.max(1,cv.clientHeight),margin=a<.88?1.18:1.0;
 cam.span=clamp(Math.max(core[0],core[1]/Math.max(a,.18))*margin*ratio,1.13,157)
}
function choosePose(i,initial=true){
 pose=i;tint=false;solo=false;spin=false;flow=false;
 const t=poses[i];
 cam.angle=t[2]*rad;cam.pitch=t[3]*rad;cam.focus=t[4].slice();core=t.slice(5,7);ratio=1;
 if(initial)mode=t[12];
 txt('seal','西洋楼 · 第十五图');txt('mainTitle',i?t[1]:'七级水帘');txt('kicker','长春园   /   大水法    '+String(i+1).padStart(2,'0')+'  ·  08');txt('part',t[1]);txt('partNote',t[11]);
 fill('mini',t[1],near(t[8]));txt('miniLabel','存档细部  ·  点图放大');
 on('openPhoto',()=>openBox(near(t[8]),t[1]));refresh()
}
function chooseMode(k){
 mode=k;if(k==='dry')flow=false;
 if(solo&&k==='mouth')solo=false;
 refresh()
}
const modesD=Object.entries(waterLabels);
poses.forEach((t,i)=>add('poses',t[0],i,choosePose));
for(let [k,n] of modesD)add('waterModes',n,k,chooseMode);
const maxZ=D.levels.at(-1).lip[2]-605.5;
function pickLevel(i,move=true){
 level=i;spin=false;
 const t=D.levels[i-1],uncertain=i===2||i===4;
 txt('tierStatus',uncertain?'遮处推分  /  铜版有水线遮挡':'图上转折  /  高差为拟');
 txt('tierName','第'+CH[i-1]+'级 · '+(i===1?'承接狮口':i===7?'水入原池':'向前一折'));
 txt('seal','盘体剖视 · 隐去壁架');txt('mainTitle','第'+CH[i-1]+'级');
 let y=t.top-69,z=t.lip[2]-605.5;
 values('values',[['盘口宽',t.width.toFixed(2)+' 格'],['盘心标高','Y '+t.top.toFixed(2)],['距龛壁定位轴',z.toFixed(2)+' 格'],[i===7?'至静水面':'至下一盘',(t.fall+(i===7?.125:0)).toFixed(2)+' 格']]);
 txt('levelNote',(uncertain?'水帘遮住这一档，位置按上下两处的转折推分。':'盘口轮廓依铜版取形。')+'本档以 '+t.threads+' 股水线表现。股数、进深和级差属模型参数。');
 mark('sectionPlot',i);mark('tierDock',i,true);
 if(move){
  cam.angle=65*rad;cam.pitch=9*rad;ratio=1;
  if(solo){
   let [x,h,r,w,b,d]=D.mesh.box[i-1],s=Math.sin(cam.angle),c=Math.cos(cam.angle);
   cam.focus=[x,h,r];core=[(b*Math.cos(cam.pitch)+(d*c+w*s)*Math.sin(cam.pitch))*1.42,(w*c+d*s)*1.17]
  }else{
   cam.focus=[0,y-(t.fall*.39),z-1.88];core=[Math.max(7,t.fall+4.796),Math.max(10,t.width+3.2)]
  }
  tint=true
 }
 refresh()
}
D.levels.forEach(t=>{
 const it=add('sectionPlot','',t.level,pickLevel);it.style.flexWrap='nowrap';
 make('span',it,CH[t.level-1]+(t.level===2||t.level===4?'*':''));
 const a=make('span',it);a.style.flex=1;let bar=make('i',a);bar.style.width=(t.lip[2]-605.5)/maxZ*100+'%';
 make('span',it,t.top.toFixed(2));
 add('tierDock','第'+CH[t.level-1]+'级',t.level,pickLevel)
});
function cross(){
 core=[25.6,20.4];cam.angle=75*rad;cam.pitch=5*rad;ratio=1;cam.focus=[0,10.343,5.406];spin=false;tint=true;solo=false;flow=false;pickLevel(level,false)
}
function refresh(){
 const sect=page==='levels',lit=poses[pose][7];updateSpan();
 let mask=sect?((1<<10)|(1<<11)):((1<<12)-1);
 for(let k of water[mode])mask|=1<<k;
 if(!sect&&[0,5,6,7].includes(pose))mask|=(1<<16)|(1<<17);
 cam.dark=night;cam.mask=mask;cam.level=sect&&(tint||solo)?level:0;cam.only=sect&&solo;cam.lit=tint?(sect?20:lit):-1;
 mark('poses',pose,true);mark('waterModes',mode);
 flag('spin',spin);flag('twilight',night);flag('flow',flow);flag('highlight',tint);flag('isolate',solo);
 $('stage').classList.toggle('dark',night);
 $('flow').textContent=flow?'停止水光':'水光演示';$('spin').textContent=spin?'停转':'环看';
 txt('highlight',sect?'标出本级':'标出构件');
 txt('counts',sect?'剖视图保留盘下承石':D.mesh.n.toLocaleString('zh-CN')+' 个构件和方块 · '+waterLabels[mode]);
 if(cv.hidden)fill('still','静态回读图',near(sect?'slice':poses[pose][8]));
 request()
}
function zoom(r){ratio=clamp(ratio*r,.085,4.75);updateSpan();request()}
function shift(dx,dy){
 const k=cam.span/Math.max(cv.clientHeight,1),a=cam.angle,b=cam.pitch,s=Math.sin,c=Math.cos;
 let right=[c(a),0,-s(a)],top=[-s(a)*s(b),c(b),-c(a)*s(b)];
 cam.focus=cam.focus.map((v,i)=>clamp(v+k*(dy*top[i]-dx*right[i]),[-32,-5,-17][i],[32,45,20][i]))
}
function rotate(dx,dy){cam.angle-=dx*.009;cam.pitch=clamp(cam.pitch+dy*.0085,-1.49,1.563)}
function pauseSpin(){spin=false;flag('spin',false);txt('spin','环看')}
const ptr=new Map(),dist=()=>{let a=Array.from(ptr.values());return Math.max(5,Math.hypot(a[0][0]-a[1][0],a[0][1]-a[1][1]))};
function bindCanvas(){
 cv.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(clamp(e.deltaY,-150,150)*.0019))},{passive:false});
 cv.onpointerdown=e=>{if(e.button>0)return;pauseSpin();cv.setPointerCapture(e.pointerId);ptr.set(e.pointerId,[e.clientX,e.clientY]);axis=true};
 cv.onpointermove=e=>{
    if(!ptr.has(e.pointerId))return;
    let [x,y]=ptr.get(e.pointerId),d0=ptr.size===2?dist():0,dx=e.clientX-x,dy=e.clientY-y;
    ptr.set(e.pointerId,[e.clientX,e.clientY]);
    if(ptr.size===2){zoom(d0/dist());shift(dx*.5,dy*.5)}
    else if(e.shiftKey)shift(dx,dy);
    else rotate(dx,dy);
    request()
 };
 cv.onpointercancel=cv.onlostpointercapture=cv.onpointerup=e=>{ptr.delete(e.pointerId);axis=ptr.size>0;request()};
 cv.onkeydown=e=>{
  let k=e.key;
  if(k.startsWith('Arrow')){e.preventDefault();pauseSpin();(e.shiftKey?shift:rotate)(k==='ArrowLeft'?20:k==='ArrowRight'?-20:0,k==='ArrowUp'?16:k==='ArrowDown'?-16:0);request()}
  else if(k==='+'||k==='=')zoom(.77);else if(k==='-')zoom(1.3);else if(k==='Home'){e.preventDefault();$('reset').click()}
 }
}
function flat(){
 engine=null;pauseSpin();cv.hidden=true;$('still').hidden=false;txt('engine','静态回读图');
 txt('how','当前设备无法绘成立体图，已改用存档的正射图。铜版叠合、原图与游戏机位仍可查看。');
 for(let k of ['zoomDown','zoomUp','spin','flow','highlight','twilight','sun','isolate'])$(k).disabled=true;
 refresh()
}
function cpu(){
 if(slow)return flat();slow=true;
 const b=cv.cloneNode(false);cv.replaceWith(b);cv=b;bindCanvas();engine=null;
 try{engine=basinSoft(cv,{wall:D.mesh});cv.dataset.render='cpu';txt('engine','本机绘制 · 软件投影');request()}catch{flat()}
}
function init(){if(engine||cv.hidden)return;bindCanvas();try{engine=basinGL(cv,{wall:D.mesh},cpu);cv.dataset.render='gl';txt('engine','Java 1.20.1 · 存档回读')}catch{cpu()}}
function request(){if(engine&&!frame&&(page==='shape'||page==='levels')&&!document.hidden)frame=requestAnimationFrame(draw)}
function draw(t){
 frame=0;if(!engine||!(page==='shape'||page==='levels')||document.hidden)return;
 if((spin||flow)&&clock&&t-clock<(slow?77:36)){request();return}
 if(spin)cam.angle+=Math.min(100,t-clock)*.000232;
 clock=t;cam.flow=flow?t*.00066:-1;
 try{engine(cam,axis||spin||flow)}catch{cpu();return}
 if(spin||flow)request()
}
on('zoomUp',()=>zoom(.78));on('zoomDown',()=>zoom(1.28));
on('spin',()=>{spin=!spin;refresh()});on('reset',()=>page==='levels'?cross():choosePose(pose,false));
on('twilight',()=>{night=!night;refresh()});on('highlight',()=>{tint=!tint;refresh()});
on('flow',()=>{flow=!flow;if(flow&&mode==='dry')mode='wet';refresh()});
$('sun').oninput=e=>{cam.light=Number(e.target.value)*rad;request()};
on('isolate',()=>{solo=!solo;if(solo){if(mode==='mouth')mode='wet';pickLevel(level)}else refresh()});
on('allTiers',cross);
window.addEventListener('resize',()=>{updateSpan();request();if($('lightbox').open)resizeBox()});
document.addEventListener('visibilitychange',request);
let selected=0,mix=false,dry=false,dots=true;
const NS='http://www.w3.org/2000/svg',svg=(node,attrs)=>{let e=document.createElementNS(NS,node);for(let [k,v]of Object.entries(attrs))e.setAttribute(k,v);$('marks').append(e);return e};
function wipe(){
 let a=Number($('wipe').value);
 $('over').style.clipPath=mix?'none':'inset(0 '+(100-a)+'% 0 0)';$('over').style.opacity=mix?String(a/100):'1';
 $('handle').style.left=a+'%';hidden('handle',mix);$('wipe').setAttribute('aria-label',mix?'铜版不透明度':'左侧铜版比例')
}
function calib(i=selected){
 let list=D.fit.marks;selected=(i+list.length)%list.length;let p=list[selected];
 $('point').value=selected;
 fill('under','存档回读正射图',near(dry?'alignDry':'align'));flag('blend',mix);flag('unwet',dry);flag('dots',dots);
 $('marks').replaceChildren();
 if(dots)list.forEach((a,j)=>{
   let [x,y]=a.source;
   if(j===selected){svg('line',{x1:x-40,x2:x+40,y1:y,y2:y});svg('line',{x1:x,x2:x,y1:y-40,y2:y+40})}
   let b=svg('circle',{cx:x,cy:y,r:j===selected?16:9,class:j===selected?'active':''});
   let title=document.createElementNS(NS,'title');title.textContent=a.label;b.append(title);b.onclick=()=>calib(j)
 });
 let f=D.features[p.label],pair=a=>a.map(i=>Number(i).toFixed(1)).join('，');
 values('measure',[['铜版取景',pair(p.source)],['模型正射',pair(p.model)],['相差',p.px.toFixed(2)+' 像素'],['游戏高度',f[1].toFixed(3)+' 格']]);
 let k=Number((p.label.match(/第(\d+)级/)||[])[1]);
 txt('markNote',k?([2,4].includes(k)?'水线相叠处的推定级线。可以收水对照盘心，再与相邻两级比较。':'较清楚的一道翻水。这里只量正面高低，前后深度另作推演。'):p.label.includes('大柱')?'用西、东两柱的中心先定宽度，再向内排石龛。图上两轴相距 1,049 像素。':p.label.includes('瓶花')?'瓶口团花与大柱上缘之间可见长颈、花瓶和方托。':'选中点标在铜版取景框内。两组坐标都从左上角起算，先横后纵。');wipe()
}
D.fit.marks.forEach((p,i)=>make('option',$('point'),String(i+1).padStart(2,'0')+'   '+p.label).value=i);
$('point').onchange=e=>calib(+e.target.value);$('wipe').oninput=wipe;
on('lastMark',()=>calib(selected-1));on('nextMark',()=>calib(selected+1));
on('blend',()=>{mix=!mix;calib()});on('unwet',()=>{dry=!dry;calib()});on('dots',()=>{dots=!dots;calib()});
on('inspectMark',()=>{
 const p=D.fit.marks[selected],a=$('twin');
 openBox($('under').src,p.label+' · 叠合细节',[p.source[0]/1310,p.source[1]/1404]);
 a.src=$('over').src;a.style.clipPath=$('over').style.clipPath;a.style.opacity=$('over').style.opacity;a.hidden=false
});
function swipe(e){let b=$('split').getBoundingClientRect();$('wipe').value=clamp(100*(e.clientX-b.left)/b.width,0,100);wipe()}
$('split').onpointerdown=e=>{if(e.target.tagName.toLowerCase()==='circle')return;e.preventDefault();$('split').setPointerCapture(e.pointerId);swipe(e)};
$('split').onpointermove=e=>{if($('split').hasPointerCapture(e.pointerId))swipe(e)};
let folio=0,scene=0,variant='java';
function choosePaper(j){
 const all=D.refs;folio=(j+all.length)%all.length;
 const a=all[folio];$('source').value=folio;
 fill('paper',a.title,paper(a.key));
 txt('folio','资料 '+String(a.book).padStart(3,'0')+'    /    '+(a.page?'文件第 '+a.page+' 页':'单幅铜版'));
 txt('refTitle',a.title);txt('refNote',a.note);txt('sourceName',a.filename);
 values('record',[['原图像素',a.sourceSizes.join(' × ')],['取景范围',a.rect.join('，')],['显示像素',a.sizes.join(' × ')],['原图校验值前缀',a.rawhash.slice(0,14)]]);
 $('record').title=a.rawhash;
 mark('paperRibbon',folio,true)
}
const versions={java:'Java',dry:'收水',plain:'整格',eve:'傍晚',mouth:'狮口',lip:'盘沿',falls:'水帘'};
const versNote={java:'由本地读回的方块与精细模型渲染。光影为导览模拟。',dry:'仅收起中央水帘。两侧塔水和前方鹿犬池仍开。',plain:'总装的整格形态，保留原方块。关闭了 Java 展示件。',eve:'模拟临暮侧光以检查石件轮廓。',mouth:'只留下从狮口到首盘的短流。',lip:'只显示盘口的蓄水和翻水。',falls:'只显示垂下的水束及落点。'};
function chooseScene(j,m=variant){
 scene=(j+D.frames.length)%D.frames.length;const a=D.frames[scene];variant=a.modes.includes(m)?m:'java';
 fill('photo',a.title,photo(a.key,variant));$('shot').value=scene;
 txt('place',(a.actual?'玩家落脚点':'辅助近摄')+'   /   '+String(a.actual?scene+1:scene-14).padStart(2,'0')+'  ·  '+(a.actual?15:12));
 txt('viewName',a.title);txt('viewNote',a.note);txt('cmd',a.cmd);txt('modeNote',versNote[variant]);
 txt('goText',a.actual?'点击命令复制。玩家脚位以实际地面为准，图册按局部选景缩放。':'此幅为辅助镜头，点击命令可到最近的可站立位置。');
 let p=D.visibility.views.find(v=>v.key===a.key);
 txt('sight',a.actual?'脚位  '+a.foot.join('  /  ')+'。'+(p.nearest[2]>10?'铜鹿在视野中央，向左右可看清盘口。':p.blocked?'局部视线经过鹿角喷泉。':''):'对应站位为「'+D.frames.find(v=>v.key===a.near).title+'」。');
 $('modes').replaceChildren();for(let k of a.modes)add('modes',versions[k],k,mode=>chooseScene(scene,mode));
 mark('modes',variant);mark('strip',scene,true)
}
function thumb(id,text,src,i,fn){
 let b=add(id,null,i,fn);b.title=text;let a=make('img',b);a.alt='';a.src=src;make('span',b,String(i+1).padStart(2,'0')+' '+text)
}
D.refs.forEach((a,i)=>{thumb('paperRibbon',a.title,paper(a.key),i,choosePaper);make('option',$('source'),(i+1)+'   '+a.title).value=i});
D.frames.forEach((a,i)=>{thumb('strip',a.title,photo(a.key,'tiny'),i,chooseScene);make('option',$('shot'),(a.actual?'实地':'近摄')+'  '+a.title).value=i});
$('source').onchange=e=>choosePaper(+e.target.value);$('shot').onchange=e=>chooseScene(+e.target.value);
on('paperPrev',()=>choosePaper(folio-1));on('paperNext',()=>choosePaper(folio+1));
on('prevView',()=>chooseScene(scene-1));on('nextView',()=>chooseScene(scene+1));
for(let k of ['showPaper','paperLarge'])on(k,()=>openBox($('paper').src,D.refs[folio].title));
for(let k of ['detail','zoomView'])on(k,()=>openBox($('photo').src,D.frames[scene].title+' · '+versions[variant]));
for(let k of ['cmd','demo'])on(k,()=>copy($(k).textContent));
function show(id){
 page=['shape','levels','compare','papers','walk'].includes(id)?id:'shape';
 const levelTab=page==='levels',modelTab=page==='shape'||levelTab;
 hidden('viewer',!modelTab);
 for(let k of ['compare','papers','walk'])hidden(k,k!==page);
 for(let k of ['shapeText','poses'])hidden(k,levelTab);
 for(let k of ['levelText','tierDock'])hidden(k,!levelTab);
 q('nav a').forEach(a=>a.hash==='#'+page?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));
 if(modelTab){init();if(levelTab)cross();else choosePose(pose)}
 if(page==='compare')calib();
 if(page==='papers')choosePaper(folio);
 if(page==='walk')chooseScene(scene);
 q('aside').forEach(a=>a.scrollTop=0);window.scrollTo(0,0)
}
function go(k){if(location.hash==='#'+k)show(k);else location.hash=k}
on('toSight',()=>{scene=D.frames.findIndex(a=>a.key===(page==='levels'?level===7?'water':level<=3?'lip':'middle':poses[pose][9]));variant='java';go('walk')});
on('toBook',()=>{folio=D.refs.findIndex(a=>a.key===(page==='levels'?'seven':poses[pose][10]));go('papers')});
on('toOriginal',()=>{folio=0;go('papers')});
addEventListener('hashchange',()=>show(location.hash.slice(1)));
document.addEventListener('keydown',e=>{
 if($('lightbox').open||/INPUT|SELECT|CANVAS|BUTTON/.test(e.target.tagName))return;
 if(!['ArrowLeft','ArrowRight'].includes(e.key))return;
 e.preventDefault();let n=e.key==='ArrowRight'?1:-1;
 if(page==='walk')chooseScene(scene+n);
 if(page==='papers')choosePaper(folio+n);
 if(page==='compare')calib(selected+n);
 if(page==='shape')choosePose((pose+n+poses.length)%poses.length);
 if(page==='levels')pickLevel((level+6+n)%7+1)
});
show(location.hash.slice(1));
})();
