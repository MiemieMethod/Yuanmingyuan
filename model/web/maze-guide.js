'use strict';
(()=>{
const $=s=>document.getElementById(s),all=s=>Array.from(document.querySelectorAll(s));
const {views,props,table,routes,tests,pairs}=MAZE,pi=Math.PI;
const gallery='万花阵/',fmt=n=>Math.round(n*100)/100,names=['北','东','南','西'];
const set=(e,v)=>e.setAttribute('aria-pressed',String(v));
function opt(el,v,name){$(el).add(new Option(name,v))}
const lineAt=()=>routes[which],pt=()=>free>=0?table[free]:path[step],slot=()=>free>=0?free:link[step];
let which=0,step=0,free=-1,path=[],link=[],rev=false,solution=false,az=0,pitch=0,mode='look',kind='',night=false;
let frame=0,flight=null,play=false,camera=0,screen=null,skipRoom=false,lock=false,tip='',tail=[],roomError='';
let cut=0,slide=0,close=false,detailTransform;
const ink='#194a45',verm='#ab3922',amber='#efb346';
const mapBox=[3429,314,143,261],plan=$('planbase'),sample=$('planpaper');
const direction=(a,b)=>Math.atan2(b[0]-a[0],a[2]-b[2]);
const fixed=(r)=>r*180/pi;
const arrow=()=>((Math.round(az/(pi/2))%4)+4)%4;
function aim(){
 let q=path[step],to=path[Math.min(step+1,path.length-1)];
 az=step+1==path.length?direction(path[step-1],q):direction(q,to);pitch=-.052;
 if(q[0]===3500&&q[2]===478&&q[1]===73){az=pi;pitch=.178;}
}
function pause(){play=false;$('tour').textContent='沿线走';flight=null;cancelAnimationFrame(frame);}
function stepTo(n,reset=true){
 if(reset)pause();free=-1;tip='';tail=[];step=Math.max(0,Math.min(n,path.length-1));aim();redraw();
}
function choose(i,back=false,j=0){
 which=i;rev=back;path=lineAt().points.slice();link=lineAt().index.slice();
 if(rev){path.reverse();link.reverse();}
 $('route').value=i;$('desc').textContent=lineAt().tip[rev?1:0];
 all('#doors button').forEach(b=>set(b,+b.dataset.index===which));
 $('seek').max=path.length-1;set($('reverse'),rev);
 stepTo(j);
}
function hint(){
 const i=slot();if(i<0)return '请先进入阵门。门外可用游线带路。';
 const node=table[i],r=node[4];if(r===4)return '已到亭心。向南看花栏，向北出亭。';
 return '先向'+names[r]+'一步　距亭心最少 '+node[3]+' 步';
}
function refresh(){
 const look=mode==='look',xyz=pt(),i=slot(),r=views[camera],map=mode==='map';
 for(const [id,visible]of Object.entries({gl:!look&&!map,poster:look,plan:map,panel:!look,looks:look,mapSmall:!map&&!look,rose:!look,night:!map,hint:!look})){
  $(id).hidden=!visible;
 }
 const trio=look&&camera===0;
 $('display').classList.toggle('trio',trio);
 $('leftImage').hidden=$('rightImage').hidden=!trio;
 if(trio){
   const im=$('rightImage').querySelector('img'),compare=kind===''?'face-coarse':'face';
   if(!im.src.endsWith(compare+'.webp'))im.src=gallery+compare+'.webp';
   im.alt=$('rightImage').querySelector('button').textContent=kind===''?'总装轮廓':'Java 细件';
 }
 $('where').textContent=look?r[1]+'　'+({'-coarse':'总装','-old':'旧稿','':night?'暮色':'Java 细件'})[kind]:
  'X '+xyz[0]+'　Y '+fmt(xyz[1])+'　Z '+xyz[2];
 $('rose').innerHTML='<b style="transform:rotate('+(-az)+'rad)">↑</b> 朝'+names[arrow()];
 $('hint').textContent=tip||(i===0?'亭心　南望花栏，北口出亭':i<0?'阵外沿线　可拖动进度条':free>=0?'自由行走　随时可问路':lineAt().ends[rev?1:0]+' → '+lineAt().ends[rev?0:1]);
 $('sceneNum').textContent=i<0?'阵门外':free<0?'第 '+(which?lineAt().id:73)+' 线':'自由走';
 $('stepLabel').textContent=look?(camera+1)+' / '+views.length+' 景':free>=0?'自由 '+Math.max(0,tail.length-1)+' 步':step+' / '+(path.length-1)+' 步';
 $('seek').max=look?views.length-1:path.length-1;$('seek').value=look?camera:step;
 $('seek').setAttribute('aria-label',look?'观察机位':'行程位置');$('tour').hidden=look;
 $('next').textContent=look?'下一景':'下一步';$('back').textContent=look?'上一景':'上一步';
 $('back').disabled=!look&&!step&&free<0;$('next').disabled=!look&&step===path.length-1&&free<0;
 $('reverse').textContent=rev?'改走去程':'反向走';
 $('answer').textContent=solution?'收走法':'显走法';set($('answer'),solution);$('restore').disabled=free<0;
 if(tip.startsWith('先向')&&mode==='walk')$('hint').textContent='↑　'+tip;
 $('copy').textContent=look?'/function ymy:maze':free>=0?'/function ymaze:hint':'/function ywalk:go/'+(2*lineAt().id-1+(rev?1:0));
 $('night').textContent=night?'日景':'暮色';set($('night'),night);
 $('night').disabled=look&&(kind!==''||!r[7].includes('d'));
 all('#tabs button').forEach(b=>set(b,b.dataset.view===mode));
}
function showCamera(j,k=''){
 pause();camera=(j+views.length)%views.length;
 const [id,name,eye,aim,fov,w,h,tags]=views[camera];
 if(!tags.includes('d')||k)night=false;
 mode='look';kind=k;
 for(let b of all('#variants button')){
   const code=b.dataset.kind;b.hidden=code==='-coarse'&&!tags.includes('c')||code==='-old'&&!tags.includes('a');set(b,k===code);
 }
 $('camera').value=camera;$('explain').textContent=props[camera];
 $('poster').src=gallery+id+k+(night?'-dusk':'')+'.webp';
 $('poster').alt=name;$('poster').onclick=()=>zoom($('poster'),name);
 $('poster').style.cursor='zoom-in';redraw();
}
function paintRoom(eye,bearing,angle,dynamic){
 if(!screen&&!skipRoom){
  try{
   if(!$('mosaic').naturalWidth)return;
   screen=mazeRoom($('gl'),MAZE.model,$('mosaic'),problem);
  }catch(e){problem(e.message);return;}
 }
 if(screen)try{screen(eye,bearing,angle,night,dynamic);}catch(e){problem(e.message);}
}
function problem(reason){
 pause();skipRoom=true;screen=null;roomError=String(reason);
 tip='立体显示不可用。可用阵图继续走。';mode='map';
 $('hint').title=roomError;$('display').dataset.problem=roomError;
 redraw();
}
function redraw(eye=null,yaw=az,angle=pitch,moving=false){
 refresh();
 if(mode==='look')return;
 if(mode==='map'){plot($('plan'),'plan');return;}
 let p=pt();paintRoom(eye||[p[0]+.5,p[1]+1.62,p[2]+.5],yaw,angle,moving);
 plot($('mini'),'mini');
}
function jump(target,el){
 pause();tip='';
 if(target==='look'){showCamera(camera);return;}
 mode=target;
 if(mode==='walk'&&skipRoom){problem(roomError);return;}
 redraw();
 if(el)$('display').focus({preventScroll:true});
}
function sweep(a,b,t){return a+Math.atan2(Math.sin(b-a),Math.cos(b-a))*t;}
function onward(){
 if(!play)return;
 if(step>=path.length-1){pause();redraw();return;}
 const a=path[step],b=path[step+1],start=performance.now(),startAz=az,face=direction(a,b);
 const next=path[Math.min(step+2,path.length-1)];
 const endAz=step+2>=path.length?face:direction(b,next);
 const duration=mode==='map'?72:210;
 function tick(now){
  if(!play)return;
  const f=Math.max(0,Math.min(1,(now-start)/duration));
  if(f===1){
   step++;az=endAz;pitch=-.052;tip='';redraw(null,az,pitch,true);
   if(step>=path.length-1){pause();aim();redraw();return;}
   frame=requestAnimationFrame(onward);return;
  }
  const viewAz=sweep(startAz,endAz,Math.max(0,(f-.47)/.53));
  if(mode==='walk')paintRoom(a.map((v,i)=>v+(b[i]-v)*f+(i===1?1.62:.5)),viewAz,pitch,true);
  frame=requestAnimationFrame(tick);
 }
 frame=requestAnimationFrame(tick);
}
function run(){
 if(play){pause();redraw();return;}
 if(free>=0||step>=path.length-1)stepTo(step>=path.length-1?0:step);
 play=true;$('tour').textContent='暂停';onward();
}
function move(action){
 pause();tip='';
 if(action==='cw'||action==='ccw'){
  az=(arrow()+(action==='cw'?1:-1))*pi/2;redraw();return;
 }
 let i=slot(),d=(arrow()+({forward:0,right:1,back:2,left:3})[action])%4;
 if(i<0){tip='阵外请用上一步或下一步。';redraw();return;}
 let j=table[i][5+d];
 if(j<0){
  tip='这边不通，换个方向试试。';redraw();return;
 }
 if(free<0)tail=[pt()];free=j;tail.push(table[j]);
 if(tail.length>2200)tail.splice(0,1100);
 redraw();
}
function ask(){
 pause();const i=slot();tip=hint();
 if(i>0)az=table[i][4]*pi/2;
 redraw();
}
const contours=new Map();
function blocked(id){
 if(contours.has(id))return contours.get(id);
 const t=tests[id],[u,y,v]=t.probe,[x,z,X,Z]=t.cut;
 const parent=new Int32Array(table.length).fill(-2);
 const start=table.findIndex(a=>a[0]===u&&a[1]===y&&a[2]===v),todo=[start];
 parent[start]=-1;
 for(let cur=0;cur<todo.length;cur++){
   const i=todo[cur];
   for(let k=5;k<=8;k++){
     const j=table[i][k];
     if(j<0||parent[j]!==-2)continue;
     const a=table[j];
     if(a[0]>=x&&a[0]<=X&&a[2]>=z&&a[2]<=Z)continue;
     parent[j]=i;todo.push(j);
   }
 }
 if(todo.length!==t.size||(parent[0]!==-2)!==!!t.links)throw Error('封口核验不一致 '+id);
 let points=[];
 if(parent[0]===-2)points=todo.map(j=>table[j]);
 else for(let v=0;v!==-1;v=parent[v])points.push(table[v]);
 contours.set(id,points);return points;
}
function renderMap(ctx,mode,w,h){
 const trial=mode==='proof',mini=mode==='mini';
 const p=pt(),t=tests[cut],x=t.probe[0]+.5,z=t.probe[2]+.5;
 const cx=trial?(close?x:3500.5):mini?p[0]+.5:3500.5,cz=trial?(close?z:455.5):mini?p[2]+.5:447;
 const k=trial?close?Math.min(w/47,h/47):Math.min((w-20)/125,(h-18)/190):mini?Math.min(w,h)/43:Math.min((w-24)/140,(h-14)/260);
 const ox=w*.5-k*cx,oz=h*.5-k*cz;
 const xy=(a,b)=>[ox+k*a,oz+k*b],where=([a,y,b])=>xy(a+.5,b+.5);
 ctx.fillStyle=trial?'#d4d9c9':'#e0dfcb';ctx.fillRect(0,0,w,h);
 ctx.imageSmoothingEnabled=false;
 if(plan.naturalWidth)ctx.drawImage(plan,...xy(3429,314),143*k,261*k);
 if(trial){
  detailTransform=[k,ox,oz];ctx.imageSmoothingEnabled=true;
  if(sample.naturalWidth){
   ctx.globalAlpha=+$('onion').value/100;
   ctx.drawImage(sample,...xy(3500.5-1275/14.58,368.5-516/14.56),k*2640/14.58,k*3296/14.56);
   ctx.globalAlpha=1;
  }
  if($('bypass').checked){
   const points=blocked(cut);
   if(t.links){
    stroke(points,'#fcf2d2',4.6);stroke(points,'#006b63',2.2);
   }else{
    ctx.fillStyle='rgba(220,88,34,.46)';
    for(let p of points)ctx.fillRect(...xy(p[0],p[2]),k+.4,k+.4);
   }
  }
  const [a,b,c,d]=t.cut;ctx.lineWidth=7;ctx.strokeStyle='#ffefcb';ctx.lineCap='round';
  ctx.beginPath();ctx.moveTo(...xy(a+.5,b+.5));ctx.lineTo(...xy(c+.5,d+.5));ctx.stroke();
  ctx.strokeStyle='#b42518';ctx.lineWidth=3.2;ctx.stroke();
  for(const j of [...tests.keys()].filter(j=>j!==cut).concat(cut)){
    let [u,v]=where(tests[j].probe);
    ctx.fillStyle=tests[j].links?'#00615f':'#a63719';
    ctx.strokeStyle=j===cut?'#ffde67':'#fcf6df';ctx.lineWidth=j===cut?4:1.6;
    ctx.beginPath();ctx.arc(u,v,j===cut?10:5.3,0,2*pi);ctx.fill();ctx.stroke();
    if(j===cut||close){
      ctx.font='bold 12px sans-serif';ctx.lineWidth=3;ctx.strokeStyle='#fff8e6';ctx.strokeText(String(j+1),u+9,v-6);
      ctx.fillStyle='#173935';ctx.fillText(String(j+1),u+9,v-6);
    }
  }
  return;
 }
 function stroke(points,c,size){
   if(points.length<2)return;
   ctx.lineJoin=ctx.lineCap='round';ctx.beginPath();ctx.moveTo(...where(points[0]));
   for(let i=1;i<points.length;i++)ctx.lineTo(...where(points[i]));
   ctx.strokeStyle=c;ctx.lineWidth=size;ctx.stroke();
 }
 if(solution){stroke(path,'#fff9e6',mini?4:5);stroke(path,'#a03922',mini?2:2.6);}
 if(free>=0)stroke(tail,'#008c91',mini?2:3);else stroke(path.slice(0,step+1),'#027474',mini?2:3);
 if(!mini){
   ctx.font='bold 14px sans-serif';ctx.textBaseline='middle';
   for(let [a,b,s]of [[3500,545,'南门'],[3500,366,'北门'],[3442,477,'西门'],[3558,477,'东门'],[3500,478,'八面亭'],[3500,423,'腰果池'],[3499,329,'冈亭']]){
     let [x,z]=xy(a+.5,b+.5);ctx.lineWidth=4;ctx.strokeStyle='#fff8e6';ctx.fillStyle='#12342d';
     let tx=a<3500?Math.max(3,x-38):Math.min(w-51,x+11);
     ctx.strokeText(s,tx,z-4);ctx.fillText(s,tx,z-4);
   }
 }
 const [u,v]=where(p);ctx.save();ctx.translate(u,v);ctx.rotate(az);ctx.beginPath();ctx.moveTo(0,-11);ctx.lineTo(8,8);ctx.lineTo(0,4);ctx.lineTo(-8,8);ctx.closePath();
 ctx.fillStyle='#a3361a';ctx.lineWidth=2;ctx.strokeStyle='#fff';ctx.fill();ctx.stroke();ctx.restore();
}
function plot(c,mode){
 let w=c.clientWidth,h=c.clientHeight;if(!w||!h)return;
 let dpr=mode==='mini'?2:Math.min(2,window.devicePixelRatio||1);
 c.width=Math.round(w*dpr);c.height=Math.round(h*dpr);let t=c.getContext('2d');t.setTransform(dpr,0,0,dpr,0,0);renderMap(t,mode,w,h);
}
function markTrial(n){
 cut=(n+tests.length)%tests.length;
 $('trial').value=cut;const t=tests[cut];$('finding').textContent=t.links?'仍能绕行':'封口后隔断';
 $('bypass').onchange=()=>markTrial(cut);
 $('verdict').textContent='探点在 X '+t.probe[0]+'、Z '+t.probe[2]+'。暂封 '+t.width+' 个脚位，从这里还能走到 '+t.size.toLocaleString('zh-CN')+' 个脚位。'+(t.links?'四门仍可到达，绕到亭心最短走 '+(blocked(cut).length-1)+' 步。':'四门和亭心均不可到达。');
 $('enlarge').textContent=close?'看全阵':'看局部';plot($('survey'),'proof');
}
function switchTrial(yes){
 for(let j=1;j<=tests.length;j++)if(Boolean(tests[(cut+j)%tests.length].links)===yes){markTrial(cut+j);return;}
}
function pair(i){
 slide=(i+pairs.length)%pairs.length;$('pair').value=slide;
 const [title,src,s1,s2,view,v1]=pairs[slide];
 const image=views.find(v=>v[0]===view);
 $('srcA').src=gallery+src+'.webp';$('srcB').src=gallery+view+'.webp';
 $('srcA').alt=$('titleA').textContent=s1;$('textA').textContent=s2;
 $('srcB').alt=$('titleB').textContent='复原 · '+image[1];$('textB').textContent=v1;
}
function zoom(img,title){
 $('paper').src=img.src;$('paper').alt=title;$('zoTitle').textContent=title;$('paper').className='';$('zoom').showModal();
}
function scroll(){
 $('field').scrollIntoView({block:'start',behavior:'auto'});
}
function reconnect(){
 if(free<0)return;
 let p=pt(),index=0,d=1e12;
 path.forEach(([x,y,z],i)=>{const s=(x-p[0])**2+(z-p[2])**2+8*(y-p[1])**2;if(s<d){d=s;index=i;}});
 stepTo(index);
}
async function copy(){
 const el=$('copy'),code=el.textContent;
 try{await navigator.clipboard.writeText(code);$('note').textContent='已复制。请粘贴到游戏聊天栏。';}
 catch{
  const sel=window.getSelection(),range=document.createRange();
  range.selectNodeContents(el);sel.removeAllRanges();sel.addRange(range);
  let ok=false;try{ok=document.execCommand('copy');}catch{}
  $('note').textContent=ok?'已复制。请粘贴到游戏聊天栏。':'已选中命令，可按 Ctrl+C 复制。';
 }
}
function checkSource(){
 if(!$('gl').hidden&&$('mosaic').complete)redraw();
 if(mode==='map')plot($('plan'),'plan');
 if(mode==='walk')plot($('mini'),'mini');
 plot($('survey'),'proof');
}
function next(dir){
 if(mode==='look')showCamera(camera+dir);else if(free>=0)move(dir>0?'forward':'back');else stepTo(step+dir);
}
function events(){
 routes.forEach((r,i)=>opt('route',i,r.title+' · '+r.length+' 步'));
 views.forEach((r,i)=>opt('camera',i,r[1]));
 tests.forEach((t,i)=>opt('trial',i,String(i+1).padStart(2,'0')+'　'+t.name));
 pairs.forEach((r,i)=>opt('pair',i,(i+1)+'　'+r[0]));
 $('nodes').textContent=table.length.toLocaleString('zh-CN');
 $('summary').textContent='32 处分别测试。7 处封口后隔断，25 处仍能绕行。图样在四种灰度阈值下与区块的分类都相符。';
 for(const k of ['mosaic','planbase','planpaper'])$(k).addEventListener('load',checkSource);
 $('trial').onchange=e=>markTrial(+e.target.value);$('onion').oninput=()=>markTrial(cut);
 $('blind').onclick=()=>switchTrial(false);$('loop').onclick=()=>switchTrial(true);
 $('enlarge').onclick=()=>{close=!close;markTrial(cut);};
 $('visit').onclick=()=>{
   pause();let t=tests[cut];free=table.findIndex(p=>t.probe.every((x,i)=>p[i]===x));
   if(free<0)return;tail=[pt()];az=table[free][4]*pi/2;pitch=-.14;tip=t.name;
   jump(skipRoom?'map':'walk');tip=t.name;redraw();scroll();
 };
 $('survey').onclick=e=>{
   const [k,x,z]=detailTransform;
   const sorted=tests.map((t,i)=>[i,Math.hypot(x+k*(t.probe[0]+.5)-e.offsetX,z+k*(t.probe[2]+.5)-e.offsetY)]).sort((a,b)=>a[1]-b[1]);
   if(sorted[0][1]<45)markTrial(sorted[0][0]);
 };
 for(let id of ['leftImage','rightImage'])$(id).onclick=()=>{let pic=$(id).querySelector('img');zoom(pic,pic.alt)};
 $('copy').onclick=copy;$('route').onchange=e=>choose(+e.target.value);
 all('#doors button').forEach(b=>b.onclick=()=>choose(+b.dataset.index));
 $('camera').onchange=e=>showCamera(+e.target.value);
 $('viewprev').onclick=()=>showCamera(camera-1);$('viewnext').onclick=()=>showCamera(camera+1);
 all('#tabs button').forEach(b=>b.onclick=()=>jump(b.dataset.view,true));
 all('#variants button').forEach(b=>b.onclick=()=>showCamera(camera,b.dataset.kind));
 $('large').onclick=async()=>{
   try{
    if(document.fullscreenElement)await document.exitFullscreen();else if(mode==='look')zoom($('poster'),views[camera][1]);
    else await $('field').requestFullscreen();
   }catch{tip='可按 F11 在全屏下查看。';redraw();}
 };
 document.onfullscreenchange=()=>{$('large').textContent=document.fullscreenElement?'退出全屏':'放大';redraw();};
 $('night').onclick=()=>{night=!night;if(mode==='look')showCamera(camera);else redraw();};
 for(const button of all('.pad button'))button.onclick=()=>move(button.dataset.do);
 $('mapSmall').onclick=()=>jump('map');
 $('reverse').onclick=()=>choose(which,!rev);
 $('restart').onclick=()=>stepTo(0);$('restore').onclick=reconnect;$('ask').onclick=ask;
 $('answer').onclick=()=>{solution=!solution;if(mode==='walk'&&solution)jump('map');else redraw();};
 $('back').onclick=()=>next(-1);$('next').onclick=()=>next(1);$('tour').onclick=run;
 $('seek').oninput=e=>mode==='look'?showCamera(+e.target.value):stepTo(+e.target.value);
 $('pair').onchange=e=>pair(+e.target.value);$('pprev').onclick=()=>pair(slide-1);$('pnext').onclick=()=>pair(slide+1);
 $('see').onclick=()=>{night=false;showCamera(views.findIndex(v=>v[0]===pairs[slide][4]));scroll();};
 for(let k of ['A','B'])$('open'+k).onclick=()=>zoom($('src'+k),$('title'+k).textContent);
 $('paper').onclick=()=>{$('paper').classList.toggle('big');};
 $('dismiss').onclick=()=>$('zoom').close();
 let start=null;
 $('gl').onpointerdown=e=>{
   pause();$('display').focus({preventScroll:true});$('gl').setPointerCapture(e.pointerId);
   start=[e.clientX,e.clientY,az,pitch];tip='';
 };
 $('gl').onpointermove=e=>{
   if(!start)return;
   az=start[2]+(start[0]-e.clientX)*.006;
   pitch=Math.max(-1.41,Math.min(1.41,start[3]+(e.clientY-start[1])*.006));
   if(!lock){lock=true;requestAnimationFrame(()=>{lock=false;redraw(null,az,pitch,!!start);});}
 };
 $('gl').onlostpointercapture=()=>{start=null;redraw();};
 window.addEventListener('keydown',e=>{
   if(e.ctrlKey||e.metaKey||e.altKey||$('zoom').open||!['BODY','DIV','CANVAS','BUTTON'].includes(document.activeElement.tagName))return;
   const box=$('display').getBoundingClientRect();
   if(box.bottom<100||box.top>innerHeight-100)return;
   if(mode==='look'){if(e.key==='ArrowRight')next(1);if(e.key==='ArrowLeft')next(-1);return;}
   const k=e.key.toLowerCase(),act=({arrowup:'forward',arrowdown:'back',arrowleft:'ccw',arrowright:'cw',w:'forward',a:'left',s:'back',d:'right'})[k];
   if(act){e.preventDefault();move(act);}
   else if(k==='h')ask();
 });
 window.addEventListener('resize',()=>{redraw();markTrial(cut);});
 document.addEventListener('visibilitychange',()=>{if(document.hidden&&play){pause();redraw();}});
}
events();choose(0);pair(0);markTrial(0);showCamera(0);
if(location.hash==='#walk'){jump('walk');scroll();}
})();
