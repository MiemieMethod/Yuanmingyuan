/* 文源阁。所有展示部件来自导出存档，抽函位移从该架的游戏指令逐件读回。 */
(()=>{
'use strict';
const data=window.wenData, model=data.mesh, fit=model.fit, shelves=model.seats, $=id=>document.getElementById(id);
const levels=['底层','夹层','上层'],deps=['经','史','子','集'],tints=['青','赤','月白','灰黑'],tones=['#246968','#ac4131','#fffdf5','#403e40'];
const src=s=>'文源阁/'+s, mod=(x,n)=>((x%n)+n)%n, limit=(v,a,b)=>Math.min(b,Math.max(a,v)),pad=n=>String(n).padStart(3,'0');
const text=(a,t)=>{$(a).textContent=t},show=(a,v)=>$(a).hidden=!v,action=(a,f)=>$(a).onclick=f;
const reduced=matchMedia('(prefers-reduced-motion:reduce)').matches;
function buttons(el,values,index,callback){
 let frag=document.createDocumentFragment();
 values.forEach((value,i)=>{let b=document.createElement('button');b.textContent=value;b.type='button';
  b.setAttribute('aria-pressed',index===i);b.onclick=()=>callback(i);frag.appendChild(b)});
 $(el).replaceChildren(frag);
}
function activate(el,j){[...$(el).children].forEach((b,i)=>b.setAttribute('aria-pressed',i===j))}
const bind=(el,fn)=>[...$(el).children].forEach((b,i)=>b.onclick=()=>fn(i));
let current='shelf',seat=shelves[4],obj=0,viewNo=0,book=0,mapNo=3,ref=0,mode=0,scene=0,direction=0;
let inside=false,resizeFlag=0,sceneGroup='序';
const go=(tab,index='')=>{
 let hash='#'+tab+(index!==''?'/'+index:'');
 if(hash===location.hash)enter();else location.hash=hash;
};
function commands(title,lines){
 text('cmdHead',title);text('copied','');
 $('list').replaceChildren();
 for(let [k,n]of lines){
  let label=document.createElement('label'),cap=document.createElement('small'),input=document.createElement('input'),btn=document.createElement('button');
  cap.textContent=k;input.readOnly=true;input.value='/function '+n;input.spellcheck=false;input.onfocus=()=>input.select();
  btn.textContent='复制';btn.type='button';btn.onclick=async()=>{
    input.select();let ok=false;
    try{await navigator.clipboard.writeText(input.value);ok=true}catch(e){try{input.focus();input.select();ok=document.execCommand('copy')}catch(_e){}}
    text('copied',ok?'已复制「'+k+'」':'已选中指令，请按 Ctrl + C 复制。');
  };
  label.append(cap,input,btn);$('list').appendChild(label)
 }
 $('command').showModal();
}
const vol=s=>deps[s.dep]+'部 '+String(s.num).padStart(2,'0'),which=s=>levels[s.level]+' · '+vol(s);
action('game',()=>commands('游文源阁',[['四部架位、陈设与手持图','ymy:wen'],['从碑亭上楼','ywalk:go/745'],['由上层回到碑亭','ywalk:go/746'],['到明间阅书案','ywen:read'],['到月台看铜鹿','ywen:deer']]));
action('locate',()=>commands(which(seat),[['先到架前，等书架显出','ywen:look/'+pad(seat.no)],['抽函，约 3.6 秒后收回','ywen:draw/'+pad(seat.no)],['手动收回','ywen:back/'+pad(seat.no)],['领取本层排架手持图','ywen:map/'+data.maps[seat.level].key]]));
for(let id of ['lightbox','command'])$(id).addEventListener('click',e=>{if(e.target===$(id))$(id).close()});
const library=[];
for(let r of model.rows)(library[r[0]]??=[]).push(r);
const palette=model.colors.map(([,s])=>[0,2,4].map(i=>parseInt(s.slice(i,i+2),16)));
let canvas=$('view3d'),paint=null,soft=false,spin=false,spinFrame=0,lastTime=0,moving=0,routeFrame=0,isolated=false;
let angle,pitch,focus,span,baseSpan,slide=.25,light=.8,lit=-1,anchor=seat.no-1;
const story=[
 '每架八只合匣，中间下格露一函。束数、放法与抽出动作均为演示。',
 '案上的签条与钤印由原书影量取。拖动看笔搁、卷册与案枨。',
 '台前两鹿微微相向。蹄、枝角与肩背的星点均为推拟。',
 '双耳、空腹、三足分层制作。器物数量有记载，器形与陈列次序推拟。'
];
function fallback(){
 if(soft)return;soft=true;
 let c=canvas.cloneNode(false);canvas.replaceWith(c);canvas=c;motionKeys();
 paint=featherSoft(canvas);requestAnimationFrame(()=>display())
}
function display(fast=false){
 if(current!=='shelf'||$('shelf').hidden||!canvas.clientWidth||!focus)return;
 if(!paint){try{paint=featherGL(canvas,fallback)}catch(_){fallback()}}
 const batch=[];
 for(let r of library[anchor]){
  if(isolated&&lit!==-1&&r[1]!==lit)continue;
  batch.push(r[3]+slide*r[13],r[4],r[5],...r.slice(6,13),...palette[r[2]],r[1]);
 }
 const state={angle,pitch,focus,span,light,detail:.8,buf:new Float32Array(batch),lit,dark:false,angleFan:anchor+'-'+slide,slice:(isolated?lit:-1)};
 try{paint(state,fast)}catch(e){if(soft)throw e;fallback()}
}
function zoom(v){span=limit(span*v,baseSpan*.138,baseSpan*2.2);display()}
function setView(n=0){
 viewNo=n;const ratio=Math.max(.43,canvas.clientWidth/Math.max(1,canvas.clientHeight)),left=seat.face;
 let poses=[
  [[left*1.18,.27,[0,3.25,0],Math.max(3.44,3.61/ratio)],[left*1.53,.22,[.32*left,2.45,0],1.55]],
  [[2.89,.62,[0,-.15,0],Math.max(3.75,6.6/ratio)],[Math.PI,1.34,[.2,.02,-.12],Math.max(2.5,4.75/ratio)],[3.01,1.405,[.92,.137,-.2],1.19],[3.14,1.45,[.07,.117,.107],.51],[-1.86,.17,[0,-.29,0],3.3]],
  [[1.04,.19,[0,2.2,.18],5.8],[.18,.13,[0,2.2,.1],5.58],[.7,.11,[.035,3.55,1.25],2.5],[-1.36,.06,[0,.99,.06],Math.max(2.39,3.84/ratio)]],
  [[.56,.28,[0,1.25,0],Math.max(3.53,3.6/ratio)],[.04,.05,[0,1.23,0],Math.max(3.22,3.55/ratio)],[.72,1.2,[0,1.58,0],Math.max(3.95,3.85/ratio)],[.74,-.42,[0,.72,0],Math.max(3.4,3.32/ratio)]]
 ];
 [angle,pitch,focus,span]=poses[obj][n]||poses[obj][0];
 baseSpan=span;light=obj===1?2.26:obj===0?1.25*left:.9;
 if(obj)activate('views',n);
 display()
}
function stopSpin(){
 cancelAnimationFrame(spinFrame);spin=false;text('turn','转看');$('turn').setAttribute('aria-pressed',false)
}
action('turn',()=>{
 if(spin){stopSpin();display();return}
 spin=true;lastTime=performance.now();text('turn','停转');$('turn').setAttribute('aria-pressed',true);
 function tick(t){if(!spin)return;angle+=Math.min(.12,(t-lastTime)/1000)*.49;lastTime=t;display(true);spinFrame=requestAnimationFrame(tick)}
 spinFrame=requestAnimationFrame(tick)
});
function motionKeys(){
 let hold=null;
 canvas.onpointerdown=e=>{if(e.button!==0)return;stopSpin();canvas.setPointerCapture(e.pointerId);hold=[e.clientX,e.clientY,angle,pitch]};
 canvas.onpointermove=e=>{
   if(!hold||!canvas.hasPointerCapture(e.pointerId))return;
   angle=hold[2]-(e.clientX-hold[0])*.009;pitch=limit(hold[3]+(e.clientY-hold[1])*.009,-1.55,1.55);display(true)
 };
 canvas.onlostpointercapture=()=>{hold=null;display()};
 canvas.onwheel=e=>{e.preventDefault();zoom(e.deltaY>0?1.13:1/1.13)};
 canvas.onkeydown=e=>{
   let delta={ArrowLeft:[-.13,0],ArrowRight:[.13,0],ArrowUp:[0,.13],ArrowDown:[0,-.13]}[e.key];
   if(delta){e.preventDefault();stopSpin();angle+=delta[0];pitch=limit(pitch+delta[1],-1.55,1.55);display()}
   if(e.key==='Home')setView(0)
 }
}
action('home',()=>{stopSpin();setView(0)});
action('zoomUp',()=>zoom(.8));action('zoomDown',()=>zoom(1.25));
motionKeys();
function slideTo(n){
 slide=n;$('advance').value=Math.round(n*100);
 text('slideReading',(n*.41).toFixed(2)+' 格');text('draw',n>.5?'收　回':'抽　函');
 display(n>0&&n<1)
}
$('advance').oninput=e=>{cancelAnimationFrame(moving);slideTo(Number(e.target.value)/100)};
action('draw',()=>{
 cancelAnimationFrame(moving);
 const target=slide>.5?0:1,start=performance.now(),from=slide;
 function progress(t){
  let n=reduced?1:limit((t-start)/500,0,1);
  slideTo(from*(1-n)+target*n);if(n<1)moving=requestAnimationFrame(progress)
 }
 moving=requestAnimationFrame(progress)
});
function choosePart(){
 lit=Number($('groups').value);
 if(lit<0)isolated=false;
 $('only').disabled=lit<0;$('only').setAttribute('aria-pressed',isolated);text('only',isolated?'看全':'单看');
 let n=library[anchor].filter(r=>lit===r[1]).length;
 text('modelLabel',lit>=0?model.groups[lit]+'　'+n+' 件':library[anchor].length+' 个展示部件');
 display()
}
action('only',()=>{isolated=!isolated;choosePart()});
$('groups').onchange=choosePart;
function pickObject(which,view=0){
 stopSpin();cancelAnimationFrame(moving);obj=which;
 anchor=[seat.no-1,115,118,116][obj];lit=-1;isolated=false;
 activate('objects',obj);show('motion',!obj);show('views',!!obj);
 let labels=[[],['全案','俯看','红封','印面','案脚'],['全身','正面','鹿角','蹄足'],['双耳','正面','鼎口','三足']][obj];
 buttons('views',labels,view,i=>{stopSpin();setView(i)});
 text('modelTag',[levels[seat.level]+' · '+deps[seat.dep]+'部 · '+tints[seat.dep]+'衣','明间 · 朝南展读','西鹿 · 拟制','西鼎 · 拟制'][obj]);
 let visibleGroups=[...new Set(library[anchor].map(r=>r[1]))].sort((a,b)=>a-b);
 $('groups').replaceChildren(new Option('各部件','-1'),...visibleGroups.map(i=>new Option(model.groups[i],i)));
 text('describe',story[obj]);
 setView(view);choosePart();slideTo(0);
}
bind('objects',i=>pickObject(i));
const seq=(v,k)=>shelves.filter(t=>t.level===v&&(k==null||t.dep===k));
function choose(s){
 seat=s;let f=s.level,d=s.dep;
 let counts=deps.map((a,i)=>seq(f,i).length),all=seq(f,d);
 text('floorTitle',levels[f]+'架位');text('floorSum',seq(f).length+' 架　/　脚面 Y '+s.take[1]);
 buttons('levels',levels,f,i=>choose(seq(i,seat.dep)[0]));
 buttons('departments',deps.map((a,k)=>a+' '+counts[k]),d,i=>choose(seq(seat.level,i)[0]));
 [...$('departments').children].forEach((b,i)=>b.style.setProperty('--dep',tones[i]));
 $('which').replaceChildren(...all.map(q=>new Option(vol(q)+' · '+(q.face<0?'朝西':'朝东'),q.no,false,q.no===s.no)));
 text('evidence','经二十、史三十三、子二十二、集二十八架。总数与书衣取资料 571 第 129 页，楼层、次序、架号与动作推拟。');
 drawPlan();pickObject(0)
}
$('which').onchange=e=>choose(shelves[Number(e.target.value)-1]);
action('prev',()=>choose(shelves[mod(seat.no-2,103)]));action('next',()=>choose(shelves[seat.no%103]));
const mx=x=>10+10*(x-1452),mz=z=>4+10*(z-731);
function drawPlan(){
 cancelAnimationFrame(routeFrame);text('walk','循路');let a=seat,trip=fit.trips[a.no-1],floor=a.level;
 const floorColor={t:'#c59350',o:'#a89a81',d:'#824529',c:'#6a4630',g:'#a88a60',r:'#af8460',w:'#836b4d',p:'#f9f1d9',v:'#e1d5b8',b:'#bc9b71'};
 let el=$('plan'),shapes='';
 function rect(x,z,w,h,color,c=''){
   shapes+='<rect x="'+x+'" y="'+z+'" width="'+w+'" height="'+h+'" fill="'+color+'" '+c+'/>'
 }
 function label(x,y,t,color,size=12){shapes+='<text x="'+x+'" y="'+y+'" font-size="'+size+'" fill="'+color+'" text-anchor="middle">'+t+'</text>'}
 model.plans[floor].forEach((row,j)=>{
   for(let i=0;i<row.length;){
     let last=i+1;
     while(row[i]===row[last])last++;
     rect(10+i*10,4+j*10,(last-i)*10,10,floorColor[row[i]]);i=last
   }
 });
 for(let j=0;j<8;j++)rect(mx(1455),mz(745+j),20,9,j%2?'#c79856':'#d9af6f');
 label(mx(1456),mz(749),'梯','#3c2714',15);
 if(floor===1)label(mx(1478.5),mz(746),'挑空','#fff8df',14);
 for(let t of model.tables.filter(q=>q.level===floor)){
  let [x,,z]=t.center;rect(mx(x)-6,mz(z)-4,12,8,tones[t.dep],'stroke="#7c6647"')
 }
 let path=trip.trace.map(([x,y,z])=>[mx(x+.5),mz(z+.5)]),d=path.map(p=>p.join(',')).join(' ');
 shapes+='<polyline id="footTrace" points="'+d+'" fill="none" stroke="#964321" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>';
 for(let s of seq(floor)){
   let [x,,z]=s.anchor,u=mx(x),v=mz(z);
   shapes+='<g role="button" tabindex="0" data-no="'+s.no+'" aria-label="'+which(s)+'"><title>'+which(s)+'</title>';
   rect(u-5,v-10,10,20,tones[s.dep],'class="keymark" stroke="#857459" stroke-width=".85"');
   rect(u+(s.face<0?-4:2),v-6,2,12,s.dep===2?'#9a927d':'#f6e2b4');
   shapes+='</g>'
 }
 const [ax,,az]=a.anchor,[x0,y0]=path[0],[xf,yf]=path.at(-1);
 shapes+='<g pointer-events="none"><rect x="'+(mx(ax)-5.1)+'" y="'+(mz(az)-10.5)+'" width="10.2" height="21" fill="none" stroke="#e18023" stroke-width="3"/>';
 shapes+='<circle cx="'+x0+'" cy="'+y0+'" r="5" fill="#fff7e6" stroke="#963a20" stroke-width="2"/><circle id="stepDot" cx="'+xf+'" cy="'+yf+'" r="4.8" fill="#982909" stroke="#fffbdf" stroke-width="1.5"/></g>';
 label(499,22,'北','#56412c',13);shapes+='<path d="M499 25l-6 21 6-5 6 5z" fill="#774930"/>';
 el.innerHTML=shapes;
 for(let node of el.querySelectorAll('[data-no]')){
   node.onclick=()=>choose(shelves[Number(node.dataset.no)-1]);
   node.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();node.onclick()}}
 }
 text('meters','层内起点 → 取书位　'+trip.steps+' 步 · '+a.take.join(' / '));
}
action('walk',()=>{
 cancelAnimationFrame(routeFrame);let t=performance.now(),path=$('footTrace'),dot=$('stepDot'),length=path.getTotalLength();
 text('walk','再走');
 function walk(now){
   let n=reduced?1:limit((now-t)/Math.min(5500,Math.max(1500,length*11)),0,1),p=path.getPointAtLength(n*length);
   dot.setAttribute('cx',p.x);dot.setAttribute('cy',p.y);
   path.style.strokeDasharray=n===1?'none':(n*length)+' '+length;
   if(n<1)routeFrame=requestAnimationFrame(walk)
 }
 routeFrame=requestAnimationFrame(walk)
});
const images=new Map();
function load(k){
 if(!images.has(k)){
  let im=new Image();im.src=src(k);
  images.set(k,im);im.addEventListener('load',()=>{if(current==='measure')sheetDraw();if(current==='book')bookDraw()});
 }
 return images.get(k)
}
function openCanvas(id){
 const canvas=$(id),w=canvas.clientWidth,h=canvas.clientHeight;
 if(!w||!h)return null;
 const d=Math.min(2500/w,1800/h,devicePixelRatio||1);
 canvas.width=Math.floor(w*d);canvas.height=Math.floor(h*d);
 const ctx=canvas.getContext('2d');ctx.scale(d,d);
 return {ctx,w,h}
}
function slideMix(ctx,x,w,h){
 ctx.fillStyle='#fff8dd';ctx.fillRect(x-1,0,2,h);
 ctx.strokeStyle='#826739';ctx.lineWidth=1;ctx.strokeRect(x-1,0,2,h);
 ctx.beginPath();ctx.arc(x,h/2,14,0,2*Math.PI);ctx.fillStyle='#943529';ctx.fill();ctx.fillStyle='#fff9ea';ctx.font='16px sans-serif';ctx.textAlign='center';ctx.fillText('↔',x,h/2+5)
}
function bookDraw(){
 let c=openCanvas('folioDraw');if(!c)return;
 let {ctx,w,h}=c,k=book===2?'map-'+data.maps[mapNo].key:['cover','stamp'][book],im=load(k+'.png');
 if(!im.complete||!im.naturalWidth)return;
 let W=im.naturalWidth,H=im.naturalHeight;
 if(book===2){
  let a=Math.min(w-24,h-20);ctx.imageSmoothingEnabled=false;
  ctx.drawImage(im,(w-a)/2,(h-a)/2,a,a);return
 }
 const m=data.marks[book?'seal':'caption'],[ny,nx]=m.shape;
 // 把签面上的 29 × 137 小格沿四角投回原照片，印面取原图上的方框。
 let [ox,oy]=data.marks.refs[book].rect;
 const [A,B,C,D]=data.marks.corners;
 const [dx,dy]=[A[0]-B[0]+C[0]-D[0],A[1]-B[1]+C[1]-D[1]];
 const [ax,ay,bx,by]=[B[0]-C[0],B[1]-C[1],D[0]-C[0],D[1]-C[1]],den=ax*by-ay*bx;
 const g=(dx*by-bx*dy)/den,hp=(ax*dy-dx*ay)/den;
 function coords(i,j){
  let [x,y,r,q]=book?data.marks.imprint:data.marks.section;
  let u=x+i*(r-x)/nx,v=y+j*(q-y)/ny;
  if(book)return [u-ox,v-oy];
  u/=479;v/=749;
  return A.map((a,n)=>(a+(B[n]*(1+g)-a)*u+(D[n]*(1+hp)-a)*v)/(1+g*u+hp*v)-(n?oy:ox))
 }
 let box=[coords(0,0),coords(nx,0),coords(nx,ny),coords(0,ny)];
 let xMin=Math.min(...box.map(p=>p[0])),xMax=Math.max(...box.map(p=>p[0])),yMin=Math.min(...box.map(p=>p[1])),yMax=Math.max(...box.map(p=>p[1]));
 let iw=inside?xMax-xMin+12:W,ih=inside?yMax-yMin+12:H,ratio=Math.min((w-26)/iw,(h-22)/ih);
 let px=w/2-(inside?(xMin+xMax):W)*ratio/2,py=h/2-(inside?(yMin+yMax):H)*ratio/2;
 const low=Math.max(0,px+(xMin-5)*ratio),high=Math.min(w,px+(xMax+5)*ratio);
 const divider=low+(high-low)*Number($('inkMix').value)/100;
 $('folioDraw').dataset.limits=low+' '+high;
 ctx.drawImage(im,px,py,W*ratio,H*ratio);
 ctx.save();ctx.beginPath();ctx.rect(divider,0,w-divider,h);ctx.clip();
 function fill(points,tone,overlap){
  ctx.fillStyle=tone;ctx.beginPath();
  points.forEach(([x,y],i)=>ctx[i?'lineTo':'moveTo'](px+ratio*x,py+ratio*y));
  ctx.closePath();ctx.fill();
  if(overlap){ctx.strokeStyle=tone;ctx.lineWidth=.36;ctx.stroke()}
 }
 fill(box,book?'#f0e3c5':'#9e251e',false);
 for(let [u,v,U,V,d]of m.tiles){
  fill([coords(u,v),coords(U,v),coords(U,V),coords(u,V)],book&&d===1?'#b82e26':'#211a16',true)
 }
 ctx.restore();slideMix(ctx,divider,w,h)
}
function wipe(e){
 if(book===2)return;
 const r=$('folioDraw').getBoundingClientRect(), [lo,hi]=$('folioDraw').dataset.limits.split(' ').map(Number);
 $('inkMix').value=limit((e.clientX-r.x-lo)*100/(hi-lo),0,100);bookDraw()
}
$('folioDraw').onpointerdown=e=>{if(book!==2&&e.target.dataset.limits){e.target.setPointerCapture(e.pointerId);wipe(e)}};
$('folioDraw').onpointermove=e=>{if(e.target.hasPointerCapture(e.pointerId))wipe(e)};
$('inkMix').oninput=bookDraw;
action('local',()=>{inside=!inside;text('local',inside?'看全图':'看局部');bookDraw()});
function setBook(which,ix=null){
 book=which;
 inside=book===1;
 mapNo=ix??(book===1?4:3);
 const item=data.maps[mapNo];
 activate('folio',which);show('mix',book!==2);show('mapPages',book===2);text('local',inside?'看全图':'看局部');
 $('inkMix').value=50;
 $('folioDraw').style.cursor=book===2?'default':'ew-resize';
 text('folioTag',['史部红衣 · 签面','钤印 · 局部','原版色板 · 128 × 128'][book]);
 text('bookTitle',['红封上的残签','印边与墨迹',item.title][book]);
 text('bookInfo',[
  '《南巡盛典》残本的红封为史部书衣提供了直接参照。拖动分界，比较签条的磨损、缺笔与模型里保留的墨色。',
  '用左边的书影核对“圆明园宝”印文。印色斑驳处，部分黑色墨痕与朱印相叠。空白处没有补刻。',
  item.note+(mapNo<3?' 四色架位图从实际楼板、墙柱和器物位置取样。箭头朝北。':' 限色减弱了暗部层次，核字请看书影。')
 ][book]);
 text('bookStats',book===2?'锁定地图 · 编号 '+item.id+'。点下方按钮取游戏领取指令。':
   (book?'64 × 64':'29 × 137')+' 格取样，合为 '+(book?data.marks.seal:data.marks.caption).tiles.length+' 个色块。右侧为墨色或朱色在书影原位置的投影。');
 $('book').querySelector('.pre').textContent=book===2&&mapNo<3?'三层排架　/　楼面与通路':'资料 571　/　文件第 129 页';
 text('getMap','领手持图 ↗');text('bookPage',book===2?'看书影':'读原页');
 buttons('mapPages',['底层','夹层','上层','红封','印面'],mapNo,j=>setBook(2,j));bookDraw()
}
bind('folio',i=>setBook(i));
action('toDesk',()=>go('shelf',book===1?'stamp':book===0?'cover':'desk'));
action('bookPage',()=>book===2?setBook(mapNo===4?1:0):go('measure','cut'));
action('getMap',()=>commands(data.maps[mapNo].title,[[data.maps[mapNo].note,'ywen:map/'+data.maps[mapNo].key],['到明间阅书案','ywen:read']]));
let mag=1,sx=0,sy=0,lines=true,points=false,cropped=false;
const lookup=key=>data.refs.findIndex(r=>r.key===key);
const dates=['咸丰末年','乾隆旧图','旧样底','后期查样','同图异印'];
function sheetDraw(){
 const c=openCanvas('sheet');if(!c)return;
 const {ctx,w,h}=c,a=data.refs[ref];
 if(mode===1){
  let A=load('room.webp'),B=load('other.webp');
  if(!A.naturalWidth||!B.naturalWidth)return;
  const pair=data.source.pair,[,,dx,dy]=pair.two;
  let s=Math.min((w-26)/dx,(h-24)/dy)*mag;
  ctx.translate(w/2+sx,h/2+sy);ctx.scale(s,s);ctx.translate(-dx/2,-dy/2);
  ctx.beginPath();ctx.rect(0,0,dx,dy);ctx.clip();
  ctx.drawImage(B,...pair.two,0,0,dx,dy);
  const [[u,v,p],[t,l,q]]=pair.matrix,[,,a1,b1]=pair.one;
  ctx.save();ctx.globalAlpha=1-Number($('fade').value)/100;
  ctx.transform(u,t,v,l,p,q);ctx.drawImage(A,...pair.one,0,0,a1*2,b1*2);ctx.restore();
  if(points)for(let [x,y,X,Y,err]of pair.points){
   ctx.beginPath();ctx.arc(X,Y,2.3/s,0,Math.PI*2);ctx.fillStyle=err>2?'#e79557':'#7be3cb';ctx.fill();
   ctx.strokeStyle='#123631';ctx.lineWidth=.55/s;ctx.stroke()
  }
  return
 }
 const im=load(a.key+'.webp');if(!im.naturalWidth)return;
 let [W,H]=a.size,cx=W/2,cy=H/2;
 if(cropped&&a.rect){
   let [x,y,X,Y]=a.rect;cx=(x+X)/2;cy=(y+Y)/2;
   W=(X-x)*1.27;H=(Y-y)*1.45
 }
 const sc=Math.min((w-18)/W,(h-18)/H)*mag;
 ctx.translate(w/2+sx,h/2+sy);ctx.scale(sc,sc);ctx.translate(-cx,-cy);
 ctx.drawImage(im,0,0);
 if(!lines||!a.rect)return;
 let [x,y,X,Y]=a.rect,match=data.source.plans.find(p=>p.key===a.key),wide='#962618',dep='#12564a';
 function mark(x1,y1,x2,y2,color){
   ctx.beginPath();ctx.moveTo(x1,y1);ctx.lineTo(x2,y2);
   ctx.strokeStyle='#fff9e9cc';ctx.lineWidth=4/sc;ctx.stroke();ctx.strokeStyle=color;ctx.lineWidth=2/sc;ctx.stroke()
 }
 function chip(x,y,string,color){
   ctx.save();ctx.translate(x,y);ctx.scale(1/sc,1/sc);
   ctx.font='600 13px "Microsoft YaHei",sans-serif';
   const len=ctx.measureText(string).width;
   ctx.fillStyle=color;ctx.fillRect(-len/2-6,-12,len+12,24);
   ctx.fillStyle='#fff8e1';ctx.textAlign='center';ctx.fillText(string,0,4);ctx.restore()
 }
 const hColor=a.right?dep:wide,vColor=a.right?wide:dep;
 ctx.fillStyle='#b76a3510';ctx.fillRect(x,y,X-x,Y-y);
 mark(x,y,X,y,hColor);mark(x,Y,X,Y,hColor);mark(x,y,x,Y,vColor);mark(X,y,X,Y,vColor);
 for(let [u,t]of [[x,y],[x,Y],[X,y],[X,Y]]){
  ctx.fillStyle='#fdf9e3';ctx.strokeStyle='#7d2919';ctx.lineWidth=1.5/sc;ctx.beginPath();ctx.arc(u,t,4/sc,0,Math.PI*2);ctx.fill();ctx.stroke()
 }
 let units=[['面阔 '+match.wide+' px',wide],['进深 '+match.deep+' px',dep]];
 chip((x+X)/2,y,...units[+!!a.right]);chip(X,(y+Y)/2,...units[+!a.right])
}
let sheetHold=null;
$('sheet').onpointerdown=e=>{if(e.button!==0)return;e.target.setPointerCapture(e.pointerId);sheetHold=[e.clientX,e.clientY,sx,sy]};
$('sheet').onlostpointercapture=()=>sheetHold=null;
$('sheet').onpointermove=e=>{if(!sheetHold||!e.target.hasPointerCapture(e.pointerId))return;sx=sheetHold[2]+e.clientX-sheetHold[0];sy=sheetHold[3]+e.clientY-sheetHold[1];sheetDraw()};
function magnify(m,x=0,y=0){
 const next=limit(mag*m,.55,7);
 sx=(sx-x)*next/mag+x;sy=(sy-y)*next/mag+y;mag=next;sheetDraw()
}
$('sheet').onwheel=e=>{e.preventDefault();let r=e.target.getBoundingClientRect();magnify(e.deltaY>0?.875:1/.875,e.clientX-r.left-r.width/2,e.clientY-r.top-r.height/2)};
$('sheet').onkeydown=e=>{
 const p={ArrowLeft:[-28,0],ArrowRight:[28,0],ArrowUp:[0,-28],ArrowDown:[0,28]}[e.key];
 if(p){e.preventDefault();sx+=p[0];sy+=p[1];sheetDraw()}
};
function whole(){sx=sy=0;mag=1;sheetDraw()}
action('big',()=>magnify(1.24));action('small',()=>magnify(1/1.24));action('fit',()=>{cropped=false;text('crop','只看阁身');whole()});
action('ruler',()=>{lines=!lines;text('ruler',lines?'隐藏量线':'显示量线');sheetDraw()});
action('crop',()=>{cropped=!cropped;text('crop',cropped?'看全图':'只看阁身');whole()});
action('dots',()=>{points=!points;text('dots',points?'藏重合点':'示重合点');sheetDraw()});
$('fade').oninput=sheetDraw;
function measure(k,compare=false){
 ref=k;let a=data.refs[k];
 mode=compare?1:a.rect?0:2;
 activate('mode',mode);show('underSheet',mode!==1);show('compare',mode===1);show('ruler',!!a.rect);show('crop',!!a.rect);
 lines=true;cropped=false;points=false;
 text('crop','只看阁身');text('ruler','隐藏量线');text('dots','示重合点');$('fade').value=50;
 text('sourceBook',compare?'资料 2 与 5　/　同照异题':a.book+'　·　资料 '+a.ref);
 text('pageNo','文件第 '+a.page+' 页　·　'+a.size.join(' × '));
 text('sourceTitle',compare?'同一张照片，两处阁名':a.title);
 text('sourceNote',compare?'图42的题注作“文津阁”，图178作“文溯阁”。推动滑杆比较案上摆件、窗格和楼栏。两者只作异阁陈设参考。':a.note);
 let html='',set=[];
 if(!mode){
  const list=data.source.plans;
  let k=list.findIndex(t=>t.key===a.key),p=list[k];
  html='<strong>'+p.deep+' ÷ '+p.wide+' × 71 ≈ '+p.result.toFixed(1)+' 尺</strong><table><thead><tr><th>原图</th><th>宽 / 像素</th><th>深 / 像素</th><th>深 / 尺</th></tr></thead><tbody>';
  html+=list.map((t,j)=>'<tr'+(j===k?' aria-current="true"':'')+'><td>'+dates[lookup(t.key)]+'</td><td>'+t.wide+'</td><td>'+t.deep+'</td><td>'+t.result.toFixed(1)+'</td></tr>').join('')+'</tbody></table>';
  html+='<p>一尺按 0.32 米、每米两格。西梢五尺，明间十六尺，四次间各十二尺五寸。柱距取 3、8、8、10、8、8 格。通深用丈尺册的 38.5 尺，折 25 格。末两图同源，粗墨和纸张伸缩影响读数。</p>';
  set=list.map(r=>lookup(r.key))
 }else if(mode===1){
  let {matches,inliers,median}=data.source.pair;
  html='<strong>'+inliers+' 处特征重合</strong><p>从两张室内图取得 '+matches+' 对近邻特征，用平移、旋转和等比缩放配准。四像素容差内的点偏差中位数为 '+median.toFixed(2)+' 像素。此处只比较照片，不据此断定阁名。</p>';
  set=[lookup('room'),lookup('other')]
 }else{
  html='<p>文件页从第一页起算，未必与书页所印页码相同。可拖动查看原图细部。</p>';
  set=data.refs.map((r,i)=>r.rect?-1:i).filter(t=>t>=0)
 }
 $('measureData').innerHTML=html;
 buttons('sources',set.map(i=>data.refs[i].short),compare?-1:set.indexOf(ref),i=>measure(set[i]));whole()
}
bind('mode',i=>measure([0,lookup('room'),lookup('record')][i],i===1));
const photos=data.shots,parts=['序','台','阁','架','案'],names=['院落','月台','阁内','书架','阅书案'];
function shot(index){
 scene=mod(index,photos.length);
 const p=photos[scene];sceneGroup=p.part;
 $('photo').src=src(p.key+'.webp');$('photo').alt=p.title;
 text('sceneTitle',String(scene+1).padStart(2,'0')+'　'+p.title);text('sceneText',p.note);
 let ix=parts.indexOf(p.part);buttons('bookmarks',names,ix,i=>shot(photos.findIndex(t=>t.part===parts[i])));
 $('plates').replaceChildren();
 photos.forEach((q,j)=>{
  if(q.part!==p.part)return;
  const b=document.createElement('button'),pic=document.createElement('img'),desc=document.createElement('span');
  b.setAttribute('aria-pressed',scene===j);pic.src=src(q.key+'.webp');pic.alt='';desc.textContent=q.title;b.title=q.title;
  b.append(pic,desc);b.onclick=()=>shot(j);$('plates').appendChild(b)
 });
}
function changePath(i){
 direction=i;
 for(let [j,k]of ['forw','rev'].entries())$(k).setAttribute('aria-pressed',i===j);
 text('hint',data.walk.steps+' 步　'+data.walk.tips[i])
}
action('forw',()=>changePath(0));action('rev',()=>changePath(1));
action('backShot',()=>shot(scene-1));action('foreShot',()=>shot(scene+1));
action('toLoc',()=>commands(photos[scene].title,[['到附近看景。俯视与特写另选了取景位。',photos[scene].cmd]]));
action('walkCmd',()=>commands(direction?'从书楼下到碑亭':'从碑亭登阁',[['点亮行路标记','ywalk:go/'+(745+direction)],['停止指路','ywalk:stop']]));
action('enlarge',()=>{$('full').src=$('photo').src;$('full').alt=photos[scene].title;$('lightbox').showModal()});
document.addEventListener('keydown',e=>{
 if(current!=='gallery'||document.querySelector('dialog[open]'))return;
 if(e.key==='ArrowLeft')shot(scene-1);
 if(e.key==='ArrowRight')shot(scene+1)
});
const leads={
 shelf:'选一架，沿着本层的红线去取书。把下格的一函抽出，看上下两片楠木怎样夹住书册。',
 book:'左看史部残本，右看游戏中的方块投影。推移分界线，比较签面和钤印上留下的笔画。',
 measure:'从西梢五尺的暗梯，到明间十六尺的柱距。对照地盘画样和丈尺记载，查清复原依据。',
 gallery:'由《文源阁记》碑亭上台，穿东山墙拱口入阁，从西梢暗梯登楼。共 34 幅离线取景。'
};
function enter(){
 stopSpin();cancelAnimationFrame(moving);cancelAnimationFrame(routeFrame);
 let [key,arg]=location.hash.substring(1).split('/');
 current=Object.hasOwn(leads,key)?key:'shelf';
 for(let k in leads)show(k,k===current);
 document.querySelectorAll('nav a').forEach(a=>{if(a.hash==='#'+current)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
 text('lead',leads[current]);
 if(current==='shelf'){
   if(arg&&/^\d+$/.test(arg)&&shelves[Number(arg)-1])seat=shelves[Number(arg)-1];
   choose(seat);
   if(['cover','stamp','desk'].includes(arg))pickObject(1,{cover:2,stamp:3,desk:0}[arg]);
   if(arg==='deer'||arg==='ding')pickObject(arg==='deer'?2:3)
 }else if(current==='measure'){
   measure(arg==='pair'?lookup('room'):Math.max(0,lookup(arg)),arg==='pair')
 }else if(current==='book')setBook(arg==='stamp'?1:arg==='maps'?2:book);
 else{shot(arg?Math.max(0,photos.findIndex(t=>t.key===arg)):scene);changePath(direction)}
 window.scrollTo(0,0)
}
function layout(){
 cancelAnimationFrame(resizeFlag);
 resizeFlag=requestAnimationFrame(()=>{
   if(current==='shelf')display();
   else if(current==='measure')sheetDraw();
   else if(current==='book')bookDraw()
 })
}
window.addEventListener('hashchange',enter);
window.addEventListener('resize',layout);
document.addEventListener('visibilitychange',()=>{if(document.hidden)stopSpin()});
enter();
})();
