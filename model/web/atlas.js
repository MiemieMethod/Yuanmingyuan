(() => {
'use strict';
const D=window.GARDEN, $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const el=(s,cl)=>{const x=document.createElement(s);if(cl)x.className=cl;return x};
const safe=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const pad=(n,i=3)=>String(n).padStart(i,'0'), icon=(name,cl='')=>`<svg aria-hidden="true" class="${cl}"><use href="#${name}"/></svg>`;
const P=[null,...D.pts],R=[null,...D.routes],V=$('#view'),surface=$('#surface'),box=$('#dialog'),card=$('#card'),lightbox=$('#lightbox');
const centerIds=[1,3,11,20,26,27,30,34,41,45,49,54,57,65,66,69,74,78,83,84,87,95,103];
const priority=[57,11,45,74,3,65,84,34,87,41,20,30,69,78,54,27,49,66,95,1,83,26,103];
const borders=[0,0,D.w,D.h], floor=(v,a,b)=>Math.max(a,Math.min(v,b));
let mode='main',sel=3,sight=3,boat=1,photo=0,showNames=true,showTrees=true;
let width=0,height=0,k=1,fit=1,x0=0,y0=0,frame=0,toastTimer;
let pins=[],pointers=new Map(),gesture=null,down=null,suppressClick=false,isFit=true;
let series=D.pts.map(p=>p.no);

const G=[null,...D.objects];
const geoList=D.objects.map(q=>q.id),geoGroups=new Map();
for(const q of D.objects){
 q.x=q.xz?.[0]??P[q.parent].x;q.z=q.xz?.[1]??P[q.parent].z;
 if(q.photo)q.photos=[{caption:'到访位置的方块视野',file:q.photo}];
 if(!geoGroups.has(q.parent))geoGroups.set(q.parent,[]);
 geoGroups.get(q.parent).push(q)
}
const isGeo=()=>mode==='geo';
function geoImage(q){
 const [x,y,z]=q.place;
 return `地物/${q.photo}`
}
function geoLocate(q){
 // The selected location is the feature, not necessarily the place where the visitor stands.
 if(!q.place){const p=P[q.parent];focusPoint(p.x,p.z,Math.min(1.3,width/480,height/370));return}
 const [x,,z]=q.place;
 const dx=Math.abs(x-q.x),dz=Math.abs(z-q.z);
 const s=Math.min(3.9,width/(dx+126),height/(dz+102));
 const scale=Math.min(Math.max(s,37/Math.max(1,Math.hypot(dx,dz))),width/(dx+40),height/(dz+45),5.8);
 focusPoint((x+q.x)/2,(z+q.z)/2,scale)
}
function geoPins(){
 const q=G[sel];
 const rank=a=>a.id===sel?-2:a.parent===q.parent?-1:Math.hypot(a.x-q.x,a.z-q.z);
 const candidates=D.objects.filter(o=>o.place).sort((a,b)=>rank(a)-rank(b));
 for(const v of candidates){
   pins.push(marker({n:v.id===sel?'◆':'',name:v.name,x:v.x,z:v.z,type:'subject',priority:v.parent===q.parent,extra:v.parent!==q.parent,active:v.id===sel,action:()=>choose('geo',v.id,v.id===sel)}))
 }
 if(q.place){
   const [x,,z]=q.place;
   const site=`${q.x+.5},${q.z+.5}`,eye=`${x+.5},${z+.5}`;
   $('#river').innerHTML=`<polyline points="${site} ${eye}" stroke="#fff2c8" stroke-width="5" vector-effect="non-scaling-stroke" fill="none"/><polyline points="${site} ${eye}" stroke="#9c3924" stroke-width="2.3" vector-effect="non-scaling-stroke" fill="none" stroke-dasharray="5 4"/>`;
   const dot=marker({n:'',name:'到访点',x,z,type:'camera',priority:true,action:()=>{focusPoint(x,z,5.2);toast('人物站位　X '+x+'　Z '+z)}});
   pins.splice(1,0,dot)
 }else{
   const p=P[q.parent];
   pins.unshift(marker({n:p.no,name:'相关主景 · '+p.name,x:p.x,z:p.z,type:'place',active:true,action:()=>choose('main',p.no,true)}))
 }
}
function geoLinks(n,active=0,open=false){
 const a=geoGroups.get(n);
 if(!a)return '';
 return `<details class="geo-links" ${open?'open':''}><summary>${active?'同景地物':'建筑与地物'} <span class="num">${pad(a.length,2)}</span></summary>
 <div class="geo-small">${a.map(q=>`<button data-object="${q.id}" ${q.id===active?'aria-current="true"':''}><span class="num">${pad(q.id,4)}</span><span>${safe(q.name)}</span><small class="${q.place?'':'pale'}">${q.status}</small></button>`).join('')}</div></details>`
}
function objectCard(){
 const q=G[sel],p=P[q.parent];
 const labels={'已建':'此处已呈现在存档中。尺度服从游戏格网，仍有推定细节。','概括':'保留能核定的形制或位置，局部只示意。','异期':'见于其他时期的记录。本次采用焚毁前的格局，不另设到访点。','留白':'现有材料还不能确定其位置或形制，未单独建造。'};
 const sameSite=q.place&&q.x===q.place[0]&&q.z===q.place[2];
 const message=sameSite?'站位与本体在平面上重合，图中合并为一处。':'虚线连接本体和站位，两点之间的步行路线请按实际地形选择。';
 const explanation=q.place?'':`<div class="note">${labels[q.status]}地图标示相关主景。</div>`;
 const position=q.place?`<div class="geo-coords"><div class="placecoords"><span><b class="geored">◆</b> 本体　X ${q.x}　Z ${q.z}</span><button data-locate>${icon('locate')} 定位</button></div><div class="placecoords"><span><b class="geogreen">●</b> 站位　X ${q.place[0]}　Y ${q.place[1]}　Z ${q.place[2]}</span></div></div>
 <div class="actionline">${cmd(q.cmd,'复制到访指令','primary')}${cmd(q.tp,'复制坐标指令')}</div>`:
 `<div class="actionline">${cmd(q.info,'复制查阅指令')}<button class="primary" data-place="${p.no}">查看主景 ${icon('next')}</button></div>`;
 card.innerHTML=slide()+`<div class="wrap">
 <div class="kicker"><span class="num">地物 ${pad(q.id,4)}</span><button class="label" data-place="${p.no}">${pad(p.no)} · ${safe(p.name)} ${icon('next')}</button></div>
 <h2>${safe(q.name)}</h2>
 <div class="facts"><span>${safe(q.kind)}</span><span class="${q.place?'':'pale'}">${q.status}</span><span>依据${q.basis}</span></div>
 ${position}${explanation}
 ${q.id===1216||q.id===744?copperShelf():''}
 ${D.mural&&(q.id===D.mural.obj||D.mural.anchors.some(k=>k.id===q.id))?muralLink(q.id):''}
 ${q.detached?'<div class="note">此处为独立岛岸或离岸建筑。游毕可用游戏内的「回主景」离开。</div>':''}
 <p class="lead">${safe(q.note)}</p>${figNote(q.id)}
 <details open><summary>原卷定位 <span class="num">${pad(q.refs.length,2)}</span></summary>${refList(q.refs)}</details>
 ${geoLinks(q.parent,q.id)}
 <p class="minor">${q.place?labels[q.status]+message:''} 书名链接由原资料盘打开，页数从文件第 1 页算起。</p></div>`
}
function objectRow(q){
 return `<button class="listrow geo-item ${isGeo()&&sel===q.id?'current':''}" data-object="${q.id}"><span class="num">${pad(q.id,4)}</span><span>${safe(q.name)}</span><small>${safe(P[q.parent].name)} · ${q.status}</small></button>`
}

const plateNum=t=>{const m=/^(?:总图|總圖|图|圖)\s*第?\s*0*(\d{1,3})\s*[号號]?$/.exec(t.trim());return m?+m[1]:-1};
const figByObject=new Map(),figByStation=new Map();
for(const f of D.plate){
 for(const id of f.ids)figByObject.set(id,[...(figByObject.get(id)||[]),f]);
 figByStation.set(f.station,[...(figByStation.get(f.station)||[]),f])
}
const figMatch=(f,t)=>matched(f.name,t)||!!f.alias&&matched(f.alias,t);
const figText=f=>`图 ${f.key}　${safe(f.name)} · ${f.zone}`;
const figSearch=(set,id,t)=>{
 const num=plateNum(t),items=set.get(id)||[];
 return num<0?items.some(f=>figMatch(f,t)):items.some(f=>f.key===num)
};
function figNote(id){
 return (figByObject.get(id)||[]).map(f=>`<button class="plate-ref" data-chart="${f.key}">${figText(f)} ${icon('next')}</button>`).join('')
}

function muralLink(n=0) {
 if(!D.mural)return '';
 return '<button class="wall-open" data-daguan="'+n+'"><span>西壁《大观图》</span><b>看画中十二处</b>'+icon('next')+'</button>'
}
function openMural(id=0) {
 const m=D.mural;
 if(!m)return;
 const records=m.anchors,find=x=>records.find(q=>q.id===+x);
 let spot=find(id)||find(116),zoom=3,selected=spot.id,px=spot.u,py=spot.v,tab=0;
 const options=['放大画心','殿内全幅','近看九洲','近看福海','方块底画'];
 const buttons=options.map((s,i)=>'<button type="button" data-wall-tab="'+i+'" aria-pressed="'+(i===0)+'">'+s+'</button>').join('');
 const entries=records.map(q=>'<option value="'+q.id+'">'+safe(G[q.id].name)+'</option>').join('');
 dialog('正大光明殿 · 西壁《大观图》',`<section class="wall">
   <div class="wall-tabs">${buttons}</div>
   <div id="wall-look">
     <div id="wall-field" tabindex="0" role="group" aria-label="移动局部框，可点击、拖动或用方向键">
       <img draggable="false" src="${m.views[0]}" alt="从 Java 版地图重拼的推演园景，左为九洲，右为福海">
       <i id="wall-glass"></i><span id="wall-mark"></span>
     </div>
     <div class="wall-line"><span>点选或拖动画面看细部</span><div class="wall-scale"><button data-dzoom="-1" aria-label="缩小局部">−</button><output id="wall-ratio"></output><button data-dzoom="1" aria-label="放大局部">＋</button></div></div>
     <div class="wall-cut"><img draggable="false" src="${m.views[0]}" alt="所选画心局部"><i aria-hidden="true"></i></div>
     <div id="wall-select"><button data-dmove="-1" aria-label="上一个画中景物">${icon('next','reverse')}</button><select id="wall-pick" aria-label="画中十二处">${entries}</select><button data-dmove="1" aria-label="下一个画中景物">${icon('next')}</button></div>
     <p class="wall-caption" id="wall-read" aria-live="polite"></p>
     <div id="wall-go" class="actionline"></div>
   </div>
   <div id="wall-room" hidden>
     <img id="wall-photo" alt="">
     <p class="wall-caption" id="wall-msg"></p>
     <div id="wall-use" class="actionline"></div>
   </div>
   <div class="wall-source"><h3>画框有据，画心推演</h3>
   <p>道光十年拆清晖阁后，园景鸟瞰图移挂到正大光明殿西壁。样003-13 的转述记下了十八樘、红木边柏木心和一丈四尺通高。这里按九格做框，分樘的宽度取等分。</p>
   <p>画心用复建园林从南向北投影，画内北在上。Java 版以 108 幅地图连成一幅，离线查看的画心从存档按悬挂位置读回。屋顶和岸线来自本版模型，色彩、角度与取景均属推演。Archivox 中保留方块底画。</p>
   <div class="actionline">${cmd('/function ymy:daguan','复制观画指令','primary')}<button class="soft" data-object="30">查西壁地物</button></div>
   <details><summary>查图框与园景依据</summary>${refList(G[m.obj].refs)}</details></div>
 </section>`);
 const field=$('#wall-field'),glass=$('#wall-glass'),mark=$('#wall-mark'),detail=$('.wall-cut img'),pin=$('.wall-cut i'),picker=$('#wall-pick');
 const draw=()=>{
    const edge=.5/zoom, x=floor(px,edge,1-edge),y=floor(py,edge,1-edge);
    glass.style.cssText='left:'+((x-edge)*100)+'%;top:'+((y-edge)*100)+'%;width:'+(100/zoom)+'%;height:'+(100/zoom)+'%';
    mark.style.cssText='left:'+px*100+'%;top:'+py*100+'%';
    detail.style.cssText='width:'+(100*zoom)+'%;left:'+(50-x*100*zoom)+'%;top:'+(50-y*100*zoom)+'%';
    pin.style.cssText='left:'+(50+(px-x)*100*zoom)+'%;top:'+(50+(py-y)*100*zoom)+'%';
    $('#wall-ratio').textContent=zoom+'×';
    for(const b of $$('[data-dzoom]'))b.disabled=zoom+(+b.dataset.dzoom)<2||zoom+(+b.dataset.dzoom)>5;
 };
 const selectSpot=i=>{
    spot=find(i)||spot;selected=spot.id;px=spot.u;py=spot.v;
    const obj=G[selected];picker.value=String(selected);
    $('#wall-read').textContent='图中第 '+(Math.floor(px*18)+1)+' 樘　·　'+obj.name+'　｜　'+obj.status+'，依据'+obj.basis;
    $('#wall-go').innerHTML='<button class="primary" data-object="'+selected+'">近看'+safe(obj.name)+' '+icon('next')+'</button>'+cmd(obj.cmd,'复制入园指令');
    draw();
 };
 const moveTo=(x,y)=>{
    px=floor(x,0,1);py=floor(y,0,1);
    if(selected!==0){
       picker.value='';
       $('#wall-go').innerHTML='<button class="soft" id="wall-return">回到 '+safe(G[spot.id].name)+'</button>'+cmd(m.stops[0].cmd,'复制观画指令');
       $('#wall-return').onclick=()=>selectSpot(spot.id);selected=0
    }
    const col=Math.min(17,Math.floor(px*18)),row=Math.min(5,Math.floor(py*6));
    $('#wall-read').textContent='自由取景　｜　自左第 '+(col+1)+' 樘　·　自上第 '+(row+1)+' 行　·　地图 '+(138+18*row+col);
    draw()
 };
 picker.insertAdjacentHTML('afterbegin','<option disabled value="">自由取景 · 选一处回到标记</option>');
 picker.onchange=()=>selectSpot(+picker.value);
 for(const b of $$('[data-dmove]'))b.onclick=()=>selectSpot(records[(records.indexOf(spot)+(+b.dataset.dmove)+records.length)%records.length].id);
 for(const b of $$('[data-dzoom]'))b.onclick=()=>{zoom=floor(zoom+Number(b.dataset.dzoom),2,5);draw()};
 const locate=e=>{
    const r=field.getBoundingClientRect();
    moveTo((e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height)
 };
 field.onpointerdown=e=>{if(e.button!==0)return;field.setPointerCapture(e.pointerId);field.focus({preventScroll:true});locate(e)};
 field.onpointermove=e=>{if(field.hasPointerCapture(e.pointerId))locate(e)};
 field.onkeydown=e=>{
    const d={ArrowUp:[0,-1],ArrowDown:[0,1],ArrowLeft:[-1,0],ArrowRight:[1,0]}[e.key];if(!d)return;
    e.preventDefault();e.stopPropagation();const step=e.shiftKey?1:0.14;
    moveTo(px+d[0]*step/18,py+d[1]*step/6)
 };
 const room=i=>{
   tab=i;
   for(const b of $$('[data-wall-tab]'))b.setAttribute('aria-pressed',String(+b.dataset.wallTab===i));
   $('#wall-look').hidden=i!==0;$('#wall-room').hidden=i===0;
   if(i===0)return;
   const wood=i===4,t=m.stops[wood?0:i-1],a=$('#wall-photo');
   a.src=m.views[i];a.alt=options[i];
   $('#wall-msg').textContent=wood?'关闭展示框图层，查看 Archivox 全园档中的方块底画。上缘以木色明暗表示分樘。':t.note+' 此视图由本版方块与地图数据离线绘制。';
   $('#wall-use').innerHTML=wood?'<button class="soft" data-pair>对照 Java 版</button>':cmd(t.cmd,'复制此处指令','primary')+cmd(t.tp,'复制坐标指令')+(i===1?'<button class="soft" data-pair>对照方块底画</button>':'');
   const pair=$('[data-pair]');if(pair)pair.onclick=()=>room(wood?1:4)
 };
 for(const b of $$('[data-wall-tab]'))b.onclick=()=>room(+b.dataset.wallTab);
 selectSpot(selected)
}

function waterHours(){
 const hs=Array.from('子丑寅卯辰巳午未申酉戌亥'),names=Array.from('鼠牛虎兔龙蛇马羊猴鸡狗猪');
 const pic=D.copper[9],eye=pic.eye,to=pic.target;
 const proj=720/Math.tan(pic.fov*Math.PI/360),pitch=Math.atan2(to[1]-eye[1],to[0]-eye[0]),ct=Math.cos(pitch),st=Math.sin(pitch);
 const screen=([x,y,z])=>{
  const dx=x-eye[0],dy=y-eye[1],depth=dx*ct+dy*st;
  return [720+(z-eye[2])*proj/depth,450-(dy*ct-dx*st)*proj/depth].map(n=>+n.toFixed(2))
 };
 const lines=D.jets.map(row=>row.map(screen));
 const svg=lines.map((row,i)=>{
  let points=row.map(a=>a.join(',')).join(' '),[cx,cy]=row[0];
  return `<g data-flow="${i}"><polyline class="outline" points="${points}"/><polyline class="thread" points="${points}"/><circle r="17" cx="${cx}" cy="${cy}"/><circle class="mark-head" r="6" cx="${cx}" cy="${cy}"/></g>`
 }).join('');
 const choice=(i,title)=>`<button type="button" data-showjet="${i}" aria-pressed="false">${title}</button>`;
 const row=arr=>arr.map(i=>choice(i,hs[i]+names[i])).join('');
 dialog('海晏堂 · 十二生肖水法',`<section class="zodiac">
 <div class="zod-focus">
 <div class="water-plate"><img src="图册/${safe(pic.file)}" alt="从西向东望海晏堂西楼和两列生肖石台"><svg class="water-svg" aria-hidden="true" viewBox="0 0 1440 900">${svg}</svg></div>
 <div class="water-option"><span id="jet-now" aria-live="polite"></span>${choice(12,'齐喷推演')}${choice(-1,'看原景')}</div>
 </div>
 <div class="zod-grid"><div><h3>北列　画面左侧</h3><div class="zod-row">${row([11,9,7,5,3,1])}</div></div>
 <div><h3>南列　画面右侧</h3><div class="zod-row">${row([0,2,4,6,8,10])}</div></div></div>
 <div class="cu-actions"><span id="jet-cmd"></span>${cmd('/function ymy:geo/g0788','到西南岸')}${cmd('/function ymy:zodiac','游戏内选时辰')}</div>
 <p class="minor">点生肖，圈记对应兽首。蓝线按游戏中的水点投影，穿过前景时也画出全线。复制到访指令，回到游戏站上西南岸石槛，再用水法指令看短暂喷水。点击只影响本页预览。</p>
 <div class="actionline"><button class="soft" data-copper="10">对读第十幅</button><button class="soft" data-place="78">去第 078 站</button></div>
 <p class="minor">黑白铜版第十幅可辨马口出水，存档常设此线。填彩本两边都有水线。后出的记述有每小时和每个时辰之别。每股的弧度、落点与齐喷效果为游览推演，游戏没有自动报时。</p>
 ${reference(570,152,'水法记述')}${reference(571,373,'生肖与时辰')}${reference(5,258,'池与喷泉')}</section>`);
 function display(i){
  const all=i===12,none=i<0,name=all?'十二口齐喷':none?'原景':hs[i]+names[i];
  for(let el of $$('.water-svg [data-flow]'))el.classList.toggle('active',all||+el.dataset.flow===i);
  for(let el of $$('.zodiac [data-showjet]'))el.setAttribute('aria-pressed',String(+el.dataset.showjet===i));
  $('#jet-now').textContent=name+((none||all)?'':'　'+(i%2?'北':'南')+'列第'+(Math.floor(i/2)+1)+'座');
  $('#jet-cmd').innerHTML=none?cmd('/function ymy:copper/n10','第十幅查图指令','primary'):cmd('/function ymy:zodiac/'+(all?'all':'h'+pad(i+1,2)),'复制'+name+'指令','primary')
 }
 for(let el of $$('.zodiac [data-showjet]'))el.onclick=()=>display(+el.dataset.showjet);
 display(6)
}
function copperShelf(){
 return '<section class="cu-links"><h3>泽兰堂西耳房 · 展卷</h3><p class="minor">堂中曾藏西洋楼铜版一套。二十幅可在此对读，也能在存档的西耳房展架上翻页。</p><div class="extra-links"><button data-copper="1">展开第一幅 · 谐奇趣南面 '+icon('next')+'</button>'+cmd('/function ymy:scroll','游戏内展卷目录')+'</div></section>'
}
function copperButtons(n){
 if(n===71)return copperShelf();
 const rows=D.copper.filter(q=>q.no===n);
 if(!rows.length)return '';
 return `<section class="cu-links"><h3>按铜版看西洋楼</h3><div class="extra-links">${n===78?'<button data-hours="1">十二生肖 · 点选水法</button>':''}${rows.map(q=>`<button data-copper="${q.key}">${pad(q.key,2)}　${safe(q.title)} ${icon('next')}</button>`).join('')}</div></section>`
}
let copperMode='both';
function copper(k=1){
 const a=D.copper[k-1];if(!a)return;
 const next=k===20?1:k+1,prev=k===1?20:k-1;
 const select=`<select id="copper-list" aria-label="选择铜版题面">${D.copper.map(q=>`<option value="${q.key}" ${q.key===k?'selected':''}>第 ${pad(q.key,2)} 幅　${safe(q.title)}</option>`).join('')}</select>`;
 const by=G[a.ids[0]],alternate=a.refs.map(r=>reference(...r)).join('');
 dialog('西洋楼 · 二十幅铜版画',`<section class="copper-map">
 <div class="cu-turn"><button data-copper="${prev}" aria-label="上一幅">${icon('next','reverse')}</button>${select}<button data-copper="${next}" aria-label="下一幅">${icon('next')}</button></div>
 <div class="cu-mode" role="group" aria-label="对照方式"><button data-cu-mode="both">上下对读</button><button data-cu-mode="print">铜版</button><button data-cu-mode="world">三园存档</button></div>
 <div class="cu-match">
 <figure id="cu-print"><a href="铜版展卷/${pad(k,2)}.png" target="_blank" rel="noopener"><img alt="${safe(a.title)}铜版在展架上的拼合图" src="铜版展卷/${pad(k,2)}.png"></a><figcaption>铜版第 ${k} 幅　${safe(a.title)} <small>资料 200 文件页 ${k+3} · 游戏色表转制</small></figcaption></figure>
 <figure id="cu-world"><a href="图册/${safe(a.file)}" target="_blank" rel="noopener"><img alt="${safe(a.title)}的存档视图" src="图册/${safe(a.file)}"></a><figcaption>存档视图　${safe(a.caption)}</figcaption></figure>
 </div>
 <div class="cu-actions">${cmd("/function ymy:scroll/p"+pad(k,2),"到西耳房展开第 "+k+" 幅","primary")}${cmd("/function ymy:scroll","游戏展卷目录")}</div>
 <p class="minor">点图可在新页看大图。入存档后等展架出现，再点聊天栏的「展开第${k}幅」。展架是游览设施，同一世界的游客共看一幅。</p>
 <div class="cu-actions">${cmd(by.cmd,'到附近 · '+by.name,'primary')}<button class="soft" data-place="${a.no}">去第 ${pad(a.no)} 站</button>${cmd('/function ymy:copper/n'+pad(k,2),'复制查图指令')}</div>
 ${k>=10&&k<=13?'<button class="soft" data-hours="1">看十二生肖的时辰和喷水位置</button>':''}
 <p class="minor">存档视图按题面方向渲染。画家对建筑、水面和树木有所取舍，视点和透视关系为推拟。到访指令选用附近稳固的落脚处。</p>
 <details open><summary>原册对照 · 第 ${k} 幅</summary>${alternate}<p class="minor">前两册的文件页序比画幅编号多三页。填彩只作配色参考。同幅散图、合订本和填彩本的重复出现不增加考据权重。</p></details>
 <details open><summary>画中地物 · ${a.ids.length} 处</summary>${a.ids.map(id=>objectRow(G[id])).join('')}</details></section>`);
 function applyMode(mode){
  copperMode=mode;
  $('#cu-print').hidden=mode==='world';
  $('#cu-world').hidden=mode==='print';
  for(let el of $$('.cu-mode [data-cu-mode]'))el.setAttribute('aria-pressed',String(el.dataset.cuMode===mode))
 }
 for(let el of $$('.cu-mode [data-cu-mode]'))el.onclick=()=>applyMode(el.dataset.cuMode);
 applyMode(copperMode);
 $('#copper-list').onchange=e=>copper(+e.target.value)
}
function chartDirectory(key=''){
 const title='圆明三园总平面图 · 129 项';
 dialog(title,filters('图号、旧名、别称或地物号',['圆明园','长春园','绮春园'])+
 `<div class="plate-intro"><button class="soft" data-copper="1">西洋楼 · 对读二十幅铜版画 ${icon('next')}</button>${reference(4,170,'图 2-2B-1 · 印页 156')}${cmd('/function ymy:chart','游戏内图号表')}<p class="minor">本表沿用图中分区和题名。点选地物看本体与站位，按游览站看周边。总图综合多期材料，部分题名对应旧址。</p></div><div id="series"></div>`);
 const needle=$('#needle'),group=$('#group'),list=$('#series');
 needle.value=key;
 const update=()=>{
   const term=needle.value.trim(),zone=group.value,num=/^\d+$/.test(term)?Number(term):plateNum(term);
   let html='',area='';
   for(const f of D.plate){
     if(zone&&zone!==f.zone)continue;
     const s=P[f.station];
     if(num>=0?num!==f.key:term&&!(figMatch(f,term)||matched(s.name,term)||f.ids.some(i=>matched(G[i]?.name||'',term)||/^g\d+$/i.test(term)&&i===+term.slice(1))))continue;
     if(area!==f.zone){area=f.zone;html+=`<h3>${area}</h3>`}
     html+=`<section class="plate-box"><div class="plate-head"><b><span class="num">${pad(f.key)}</span>　${safe(f.name)}</b><button data-place="${s.no}">${pad(s.no)} 站 · ${safe(s.name)} ${icon('next')}</button></div>`;
     if(f.alias)html+=`<p class="minor">另检　${safe(f.alias)}</p>`;
     if(f.notice)html+=`<p>${safe(f.notice)}</p>`;
     html+=`<div class="chart-cmd">${cmd('/function ymy:chart/n'+pad(f.key),'复制图号指令')}</div>`;
     html+=f.ids.map(id=>G[id]?objectRow(G[id]):'').join('')+'</section>'
   }
   list.innerHTML=html||'<p>没有对应的图号或题名。</p>'
 };
 update();needle.oninput=update;group.onchange=update;
 if(key)needle.select();else needle.focus()
}
function hasGeo(q,term,deep=false){
 if(!term)return true;
 if(plateNum(term)>=0)return figSearch(figByObject,q.id,term);
 const digits=/^(?:g|地物)?(\d+)$/i.exec(term.trim());
 if(digits)return q.id===Number(digits[1]);
 return figSearch(figByObject,q.id,term)||matched([q.name,q.kind,deep?P[q.parent].name:'',deep?q.note:''].join(' '),term)
}
function geoDirectory(){
 const tally=v=>D.objects.filter(q=>q.status===v).length;
 dialog('建筑与地物 · '+D.objects.length+' 项',`<div class="filterrow geo-filter">
   <input id="needle" type="search" placeholder="名称、所属景、编号或原文" autocomplete="off" aria-label="搜索地物索引">
   <select id="genre" aria-label="地物类别"><option value="">全部类别</option>${distinct(D.objects.map(q=>q.kind)).map(s=>`<option>${safe(s)}</option>`).join('')}</select>
   <select id="built" aria-label="表现形式"><option value="">全部状态</option>${['已建','概括','留白','异期'].map(t=>`<option value="${t}">${t} ${tally(t)}</option>`).join('')}</select>
 </div><div class="minor" id="geoCount"></div><div id="series"></div>`);
 const refresh=()=>{
   const term=$('#needle').value.trim(),genre=$('#genre').value,status=$('#built').value;
   const results=D.objects.filter(q=>(!status||q.status===status)&&(!genre||q.kind===genre)&&hasGeo(q,term,true));
   let prev=-1,content=[];
   for(const q of results){
     if(prev!==q.parent){prev=q.parent;content.push(`<h3>${pad(prev)}　${safe(P[prev].name)}</h3>`)}
     content.push(objectRow(q))
   }
   $('#series').innerHTML=content.join('')||'<p>未找到对应的地物。</p>';
   $('#geoCount').textContent='合计 '+results.length+' 项，'+results.filter(q=>q.place).length+' 项有可用到访点。留白和异期只列原卷和说明。'
 };
 $('#needle').oninput=refresh;
 $('#genre').onchange=$('#built').onchange=refresh;
 refresh();
 $('#needle').focus({preventScroll:true});
 const spot=$('#series .current');if(spot)spot.scrollIntoView({block:'center'})
}

const lastSeen={main:3,forty:D.forty[0],water:1,geo:1};
const current=()=>isGeo()?G[sel]:mode==='water'?R[sel]:P[sel], arrows=()=>isGeo()?geoList:mode==='water'?D.routes.map(x=>x.no):mode==='forty'?D.forty:series;
$('#river').setAttribute('viewBox',`0 0 ${D.w} ${D.h}`);
function toast(t){
 const m=$('#toast');m.textContent=t;m.classList.add('up');clearTimeout(toastTimer);
 toastTimer=setTimeout(()=>m.classList.remove('up'),2400)
}
async function copy(t){
 let ok=false;
 try{if(navigator.clipboard){await navigator.clipboard.writeText(t);ok=true}}catch(e){}
 if(!ok){
  const dest=box.open?$('#content'):document.body;
  const temp=el('textarea');temp.value=t;temp.style.cssText='position:fixed;top:0;left:0;width:1px;height:1px;opacity:0';
  dest.append(temp);temp.select();
  try{ok=document.execCommand('copy')}catch(e){} temp.remove()
 }
 if(ok){
  if(!box.open)toast(t.startsWith('/')?'指令已复制，可在游戏聊天栏粘贴':'文件路径已复制');
  else {const h=$('#diatitle'),old=h.textContent;h.textContent='已复制';setTimeout(()=>{if(h.textContent==='已复制')h.textContent=old},1400)}
 }else window.prompt('请复制这行文字',t);
}
const cmd=(t,title,cl='soft')=>`<button data-copy="${safe(t)}" class="${cl}" title="${safe(t)}">${icon('copy')}${safe(title)}</button>`;
function reference(i,p,desc,full=false){
 const w=D.works[i],file=decodeURIComponent(w.href.slice(8)).replaceAll('/','\\');
 const link=w.href+(p?'#page='+p:'');
 return `<div class="ref"><div><a target="_blank" rel="noopener noreferrer" title="${safe(w.file)}" href="${safe(link)}">${safe(w.title)}${p?' · 第 '+p+' 页':''} ${icon('open')}</a>
 <small>${full?'文献 '+pad(i)+'　'+safe(w.kind)+(w.pages?'　'+w.pages+' 页':'')+'<br>'+safe(w.file):safe(desc)}${i===152?'　此文件第 227 页起损坏':''}</small></div>
 <button data-copy="${safe(file)}" aria-label="复制原件路径" title="复制原件路径">${icon('copy')}</button></div>`
}
function constrain(){
 if(!height||!width)return;
 k=floor(k,fit,Math.max(fit*4,5.8));
 const edge=32;
 x0=D.w*k<=width?(width-D.w*k)/2:floor(x0,width-edge-D.w*k,edge);
 y0=D.h*k<=height?(height-D.h*k)/2:floor(y0,height-edge-D.h*k,edge);
 if(Math.abs(k/fit-1)<1e-6){x0=(width-D.w*k)/2;y0=(height-D.h*k)/2;isFit=true}
}
function showMap(){constrain();if(!frame)frame=requestAnimationFrame(draw)}
function fitIn(bounds=borders,padX=0,padY=0){
 let [l,t,r,b]=bounds;
 isFit=bounds===borders;
 k=floor(Math.min(Math.max(120,width-2*padX)/Math.max(1,r-l),Math.max(100,height-2*padY)/Math.max(1,b-t)),fit,5.8);
 x0=(width-(l+r)*k)*.5;y0=(height-(t+b)*k)*.5;
 showMap()
}
function focusPoint(x,z,scale=k){isFit=false;k=floor(scale,fit,5.8);x0=width/2-(x+.5)*k;y0=height/2-(z+.5)*k;showMap()}
const waterSet=p=>p.branch?3:p.transit?2:1,waterNumber=p=>p.leg||p.no;
const sailShift=p=>p.land?0:-.5;
function routeBounds(r){
 let coords=r.land?[r.land.feet,...r.points]:r.branch?[...r.points,...(r.launch?.run||[]),...r.landing.approach,...r.landing.walk]:r.points,a=coords.map(q=>q[0]),b=coords.map(q=>q[2]);
 return [Math.min(...a)-51,Math.min(...b)-51,Math.max(...a)+51,Math.max(...b)+51]
}
function locate(zoom=true){
 const p=current();
 if(isGeo())geoLocate(p);
 else if(mode==='water')fitIn(routeBounds(p),Math.min(67,width*.12),Math.min(97,height*.22));
 else focusPoint(p.x,p.z,zoom?Math.max(k,Math.min(width/610,height/470,1.65)):k)
}
function dims(){
 let was=isFit, cx=(width/2-x0)/k-.5,cz=(height/2-y0)/k-.5,old=fit;
 width=V.clientWidth;height=V.clientHeight;fit=Math.min(width/D.w,height/D.h);
 if(was||!Number.isFinite(cx))fitIn();else if(mode==='water'||isGeo())locate();else focusPoint(cx,cz,k*fit/old)
}
function zoom(ratio,x=width/2,y=height/2){
 let nk=floor(k*ratio,fit,5.8);isFit=false;
 x0=x-(x-x0)*(nk/k);y0=y-(y-y0)*(nk/k);k=nk;
 showMap()
}
function draw(){
 frame=0;
 const src='底图/'+(showTrees?'林木':'形胜')+(D.w*k*devicePixelRatio<1250?'.jpg':'.webp');
 if($('#plan').getAttribute('src')!==src)$('#plan').src=src;
 $('#plan').style.imageRendering=k>3.5?'pixelated':'auto';
 // Size the map at the visible scale. Avoid resampling a 5632px composited layer at phone width.
 surface.style.left=x0+'px';surface.style.top=y0+'px';
 surface.style.width=(D.w*k)+'px';surface.style.height=(D.h*k)+'px';
 const s=[.5,1,2,5,10,20,50,100,200,500,1000].filter(m=>m*2*k<=116).pop()||.5;
 $('#scale b').style.width=(2*s*k)+'px';$('#scale span').textContent='约 '+s+' 米';
 const collision=[],clear=(xa,ya,xb,yb)=>!collision.some(b=>xa<b[2]&&xb>b[0]&&ya<b[3]&&yb>b[1]);
 const R=k/fit;
 if(!showNames){$('#pins').hidden=true;return}$('#pins').hidden=false;
 const rect=V.getBoundingClientRect();
 for(const overlay of [$('#zoom'),$('#compass'),$('#directions'),$('#bar')]){
   if(!overlay||!overlay.offsetWidth||!overlay.offsetHeight)continue;
   const r=overlay.getBoundingClientRect();
   collision.push([r.left-rect.left-4,r.top-rect.top-4,r.right-rect.left+4,r.bottom-rect.top+4])
 }
 const arrival=isGeo()&&G[sel].place;
 const deltaX=arrival?(arrival[0]-G[sel].x)*k:0;
 const deltaY=arrival?(arrival[2]-G[sel].z)*k:0;
 const together=arrival&&Math.hypot(deltaX,deltaY)<19;
 for(const v of pins){
  const x=Math.round(x0+(v.x+.5)*k),y=Math.round(y0+(v.z+.5)*k),node=v.el;
  node.hidden=x<-12||y<-12||x>width+11||y>height+11||Boolean(together&&v.type==='camera');
  if(v.type==='subject'&&v.active)node.classList.toggle('arrived',Boolean(together));
  if(node.hidden)continue;
  let active=v.active, main=v.priority||active||v.type==='dock', wide=Math.min(190,v.name.length*14+17);
  let detailed=R>2.9||k>=.8;
  let dot=!main&&!detailed&&(R<1.6||v.extra);
  if(v.type==='subject'&&!v.active&&!v.priority&&k<.5){node.hidden=true;continue}
  let label=active||v.type==='stop'||(main||detailed||R>1.9||mode==='forty');
  let flip=x+wide+15>width-6;
  let a=x-13,b=x+13;
  if(active){
    const canLeft=x>wide+21&&clear(a-wide-5,y-15,b,y+15);
    if(canLeft&&(flip||!clear(a,y-15,b+wide+5,y+15)||(arrival&&deltaX>0&&Math.abs(deltaY)<33)))flip=true;
    else if(x+wide+21<width)flip=false
  }
  if(label&&!active){
    if(y<15||y>height-15)label=false;
    else if(!flip&&clear(a,y-15,b+wide+5,y+15))flip=false;
    else if(x>wide+21&&clear(a-wide-5,y-15,b,y+15))flip=true;
    else label=false
  }
  if(!label&&isGeo()&&v.type!=='camera')dot=true;
  if(v.type==='camera'&&!label){
    if(x+wide+21<width&&clear(x+14,y-13,b+wide+4,y+13)){label=true;flip=false}
    else if(x>wide+21&&clear(a-wide-4,y-13,x-14,y+13)){label=true;flip=true}
  }
  if(!label&&!active&&v.type!=='camera'&&!clear(a+4,y-9,b-4,y+9))dot=true;
  if(dot&&!active&&!clear(x-4,y-4,x+4,y+4)){node.hidden=true;continue}
  if(label)dot=false;
  if(!dot)collision.push([a-(label&&flip?wide+4:0),y-14,b+(label&&!flip?wide+4:0),y+14]);
  node.style.left=x+'px';node.style.top=y+'px';
  node.classList.toggle('dot',dot);node.classList.toggle('named',label);node.classList.toggle('flipped',flip);
  node.querySelector('i').textContent=dot||v.type==='stop'?'':v.n;
 }
}
function marker(v){
 const elmt=el('button','pin '+v.type+(v.active?' active':'')+(v.extra?' extra':''));
 const i=el('i'),t=el('strong');
 t.textContent=v.name;elmt.append(i,t);elmt.setAttribute('aria-label',v.n+' '+v.name);
 elmt.title=v.name;elmt.type='button';
 elmt.addEventListener('click',e=>{e.stopPropagation();if(!suppressClick)v.action()});
 v.el=elmt;return v
}
function makePins(){
 pins=[];const river=$('#river');river.innerHTML='';
 if(isGeo())geoPins();
 else if(mode==='water'){
   const lines=D.routes.filter(r=>r.no!==sel).concat(R[sel]);
   for(const r of lines){
    const active=r.no===sel;
    const delta=r.land ? .5 : 0;
    const shape=points=>points.map(([x,y,z])=>[x+delta,z+delta].join(',')).join(' ');
    const poly=(points,color,weight,opacity,dash='')=>`<polyline points="${shape(points)}" stroke="${color}" stroke-opacity="${opacity}" vector-effect="non-scaling-stroke" fill="none" stroke-linejoin="round" stroke-linecap="round" stroke-width="${weight}" ${dash?'stroke-dasharray="'+dash+'"':''}/>`;
    if(active){
     river.innerHTML+=poly(r.points,'#ffefbd',6,.97)+poly(r.points,'#ad4029',2.3,.99);
     if(r.land)river.innerHTML+=poly([r.land.feet,r.land.water,r.points[0]],'#fffbd8',3.5,1,'4 6')
     if(r.branch){
      const foot=([x,y,z])=>[x+.5,y,z+.5];
      if(r.launch)river.innerHTML+=poly([foot(r.launch.feet),...r.launch.run],'#fffbd8',4,1,'3 5');
      if(r.landing.canLand)river.innerHTML+=poly([...r.landing.approach,...r.landing.walk.map(foot)],'#fff3ad',4,1,'3 4')
     }
    }else river.innerHTML+=poly(r.points,'#fef8ca',2,.84);
    const xy=r.land?r.land.feet:r.points[0],offset=sailShift(r);
    if(waterSet(R[sel])===waterSet(r))pins.push(marker({n:waterNumber(r),name:r.name,x:xy[0]+offset,z:xy[2]+offset,active,type:'dock',action:()=>choose('water',r.no,true)}))
   }
   const shift=sailShift(R[sel]);
   R[sel].stops.forEach(([name,x,y,z],j)=>{if(j||R[sel].land)pins.push(marker({n:j+1,name,x:x+shift,z:z+shift,type:'stop',action:()=>stop(j)}))});
   pins.sort((a,b)=>Number(!!b.active)-Number(!!a.active))
 }else{
   const weight=id=>id===sel?-50:priority.includes(id)?priority.indexOf(id):40+id;
   for(const id of [...arrows()].sort((a,b)=>weight(a)-weight(b))){
     const p=P[id],v=mode==='forty'?p.variant:null;
     pins.push(marker({n:v?v.view:id,name:v?v.title:p.name,x:p.x,z:p.z,type:'place',extra:id>105&&!v,priority:centerIds.includes(id),active:id===sel,action:()=>choose(mode,id,id===sel)}))
   }
 }
 $('#pins').replaceChildren(...pins.map(v=>v.el));showMap()
}
function readyNav(){
 for(const b of $$('button[data-mode]'))b.setAttribute('aria-pressed',b.dataset.mode===mode);
 const p=current();
 const tag=isGeo()?p.kind+'　'+pad(sel,4)+' / '+D.objects.length:mode==='water'?(p.branch?'近岸　'+pad(p.leg,2)+' / '+pad(D.routes.filter(r=>r.branch).length,2):p.transit?'接航　'+pad(p.leg,2)+' / 08':'园内水路　'+pad(sel,2)+' / 06'):mode==='forty'?'绢本图咏　'+pad(p.variant.view,2)+' / 40':p.group+'　'+pad(sel)+' / '+D.pts.length;
 $('#where').textContent=tag;
 const slip=$('#directions');
 slip.innerHTML='';
 if(mode==='water'){
  for(const [n,name] of [[1,'园内六线'],[7,'接航八段'],[15,'近岸水路 · '+(D.routes.length-14)+' 线']]){
   if(waterSet(p)===waterSet(R[n]))continue;
   const swap=el('button','swap');swap.dataset.sail=n;swap.textContent=name;slip.append(swap)
  }
  D.routes.filter(r=>waterSet(r)===waterSet(p)).forEach(q=>{
   const b=el('button',sel===q.no?'on':'');b.dataset.sail=q.no;b.title=q.name;b.setAttribute('aria-label',q.name);
   b.textContent=p.leg?pad(q.leg,2):['后湖','曲院','福海','海岳','东湖','绮春'][q.no-1];slip.append(b)
  })
 }
 document.title=p.name+' · 圆明三园'
}
function photos(p){return isGeo()?(p.photos||[]):p.photos||P[p.parent]?.photos||[]}
function slide(large=false){
 const p=current(),all=photos(p),q=all[photo];
 if(!q)return '';
 const label=`${!p.photos?'所在片区 · ':''}${safe(q.caption)}`;
 const image=`<img alt="${label}" src="${isGeo()?geoImage(p):'图册/'+q.file}">`;
 const prev=`<button data-slide="-1" title="上一幅" aria-label="上一幅">${icon('next','reverse')}</button>`;
 const next=`<button data-slide="1" title="下一幅" aria-label="下一幅">${icon('next')}</button>`;
 return `<figure>${large?image:`<button class="hero" aria-label="放大模型预览">${image}<span class="count">${all.length>1?(photo+1)+' / '+all.length+' · ':''}方块预览</span><span class="expand">${icon('frame')}</span></button>`}
 <figcaption>${all.length>1?prev:''}<span>${large?`<small>${pad(sel,isGeo()?4:3)}　${safe(p.name)}　·　${photo+1} / ${all.length}　·　方块模型渲染</small>`:''}${label}</span>${all.length>1?next:''}</figcaption></figure>`
}
function slideBy(delta){
 const n=photos(current()).length;
 if(n<2)return;
 photo=(photo+delta+n)%n;
 const y=card.scrollTop;$('#card>figure').outerHTML=slide();card.scrollTop=y;
 if(lightbox.open)$('#light').innerHTML=slide(true)
}
function refList(refs){return refs.map(t=>reference(...t)).join('')}
function pictureCard(){
 const p=P[sel],v=p.variant;
 const extra=p.parent?P[p.parent]:null;
 const loc=extra?`<button class="label" data-place="${extra.no}">${pad(extra.no)} · ${safe(extra.name)} ${icon('next')}</button>`:safe(p.group);
 const design=p.choice?`<details open><summary>复原取舍 <span class="strength">依据${p.strength}</span></summary>
 <p>${safe(p.choice)}</p></details>
 <details><summary>原卷定位 <span class="num">${pad(p.refs.length,2)}</span></summary>
 <p class="minor">页数按文件顺序。点击书名从原资料盘打开，右侧按钮复制文件路径。</p>
 ${refList(p.refs)}</details>`:'';
 const cross=v?`<details ${mode==='forty'?'open':''}><summary>图咏对读　${pad(v.view,2)}　${safe(v.title)}</summary>
 ${v.remark?`<p>${safe(v.remark)}</p>`:''}
 <p class="minor">绢本、画谱和后印图咏可互相比读。图中早期建筑与焚前形制可能有别。</p>${refList(v.refs)}</details>`:'';
 const related=p.extras?.length?`<details open><summary>同区细看</summary><div class="extra-links">${p.extras.map(t=>`<button data-place="${t}">${safe(P[t].name)}</button>`).join('')}</div></details>`:'';
 card.innerHTML=slide()+`<div class="wrap">
 <div class="kicker"><span class="num">${pad(p.no)}</span> ${loc}</div>
 <h2>${safe(p.name)}</h2>
 <div class="placecoords"><span>X ${p.x}　Y ${p.y}　Z ${p.z}</span><button data-locate>${icon('locate')} 圈定位置</button></div>
 <div class="actionline">${cmd(p.cmd,'复制到访指令','primary')}${cmd(p.tp,'复制坐标指令')}</div>
 ${p.pano?`<button class="pano-open" data-panorama="${p.no}" aria-label="打开${safe(p.name)}的全景"><span class="lens">360°</span> 站在这里看四周 ${icon('next')}</button>`:''}
 ${D.mural&&[1,3,11,20,45,57].includes(p.no)?muralLink(p.no===3?0:(D.mural.anchors.find(t=>G[t.id].parent===p.no)?.id||0)):''}
 ${p.island?'<div class="note">此点与主陆之间没有连续步道。可乘舟、飞行或使用到访指令。</div>':''}
 ${p.look?`<p class="lead">${safe(p.look)}</p>`:''}
 ${mode==='forty'?cross+design:design+cross}${copperButtons(p.no)}${geoLinks(p.parent||p.no)}${related}
 <p class="minor">界面图像由存档方块重绘，光线与材质是近似表现。实际游览请用 Java 版 1.20.1。</p>
 </div>`
}
function stop(j){
 const [name,x,y,z]=R[sel].stops[j];
 const offset=sailShift(R[sel]);focusPoint(x+offset,z+offset,Math.max(k,1.05));toast(name+'　X '+x+'　Z '+z)
}
function transitCard(p){
 const v=p.bottleneck, position=v.xyz;
 const adjacent=D.routes.filter(q=>!q.transit&&q.points.some(a=>p.points.some(b=>a[0]===b[0]&&a[2]===b[2])));
 const group=adjacent.length?'可与下列水路衔接':'沿外河接续';
 card.innerHTML=`<div class="wrap"><div class="kicker">三园接航 · 第 ${p.leg} 段</div><h2>${safe(p.name)}</h2>
 <div class="waterstats"><div><b>${p.length}</b><br><span>航线长度 · 格</span></div><div><b>${p.points.length}</b><br><span>折线坐标数</span></div>
 <div><b>${(Math.floor(p.reserve*100)/100).toFixed(2)}</b><br><span>最小余量 · 格</span></div></div>
 <p class="lead">${safe(p.intro)}</p>
 <div class="actionline">${cmd(p.map,'复制领图指令','primary')}${cmd(p.cmd,'分段说明')}${cmd(p.light,'显示航标')}</div>
 <h3>沿途停望</h3><ol class="steps">${p.stops.map(([name,x,y,z],j)=>`<li><button data-stop="${j}">${safe(name)}<small>X ${x}　Z ${z}　›</small></button></li>`).join('')}</ol>
 <div class="note">窄处请减速。${safe(v.cause)}限制船身可偏移的距离，最近的限制格在 X ${position[0]}，Z ${position[2]}。停转处请先停稳，原地转向后再划。
 <div class="actionline"><button data-narrow class="soft">${icon('locate')} 看窄处</button><button data-locate class="soft">${icon('frame')} 本段全图</button></div></div>
 <details><summary>逐点航向 · X 和 Z</summary><p class="minor">首尾相连，按船心的实际坐标读数，勿额外加半格。点击任一对坐标定位。</p>
 <div class="extra-links">${p.points.map(([x,y,z],i)=>`<button data-via="${i}"><b class="num">${i+1}</b> ${x}　${z}</button>`).join('')}</div></details>
 <h3>${group}</h3><div class="extra-links">${adjacent.map(q=>`<button data-sail="${q.no}">${q.name}</button>`).join('')}
 ${p.leg!==1?`<button data-sail="${sel-1}">‹ 前段</button>`:''}${p.leg!==8?`<button data-sail="${sel+1}">下段 ›</button>`:''}</div>
 <p class="minor">接航按冻结水域实际净空选路。船体按宽 1.38 格核算，余量取两侧最窄处。淡线接续邻段，朱线标出本段。手动航标只短暂显示身边 72 格以内的标记。古代水位与御舟尺度难以确证，这条水程仅供游戏游览。</p></div>`
}
function nearCard(p){
 const a=p.launch,b=p.landing,fmt=xyz=>xyz.join('　');
 const pp=p.parentPoint;
 const handOff=p.fork?`<h3>途中转入</h3><div class="extra-links"><button data-sail="${p.fork}">${safe(p.parent)}　›</button><button data-via="${p.points.findIndex(([x,y,z])=>x===pp[0]&&z===pp[2])}">交会处　X ${pp[0]}　Z ${pp[2]}</button></div>`:'';
 const onward=D.routes.filter(r=>r.fork===p.no);
 const branch=onward.length?`<h3>接续水路</h3><div class="extra-links">${onward.map(q=>`<button data-sail="${q.no}">${safe(q.name)}　›</button>`).join('')}</div>`:'';
 card.innerHTML=`<div class="wrap"><div class="kicker">近岸 · 第 ${p.leg} 线</div><h2>${safe(p.name)}</h2>
 <div class="waterstats"><div><b>${p.length}</b><br><span>航线长度 · 格</span></div>
 <div><b>${(Math.floor(p.width*100)/100).toFixed(2)}</b><br><span>最窄净宽 · 格</span></div>
 <div><b>${p.height===26?'≥':''}${p.height}</b><br><span>最低净空 · 格</span></div></div>
 <p class="lead">${safe(p.intro)}</p>
 <div class="actionline">${cmd(p.map,'复制领图指令','primary')}${cmd(p.light,'显示航标')}${cmd(p.cmd,'水程说明')}<button class="soft" data-locate>${icon('frame')}全线</button></div>
 ${a?`<h3>${a.at==='end'?'返程放船':'起点放船'}</h3><p>${safe(a.note)}</p>
 <div class="note">站脚　${fmt(a.feet)}<br>放船　${fmt(a.water)}<div class="actionline">${cmd(p.launchCmd,'前往放船点')}<button class="soft" data-berth="launch">地图定位</button>${cmd('/function ymy:boat/take','取木船')}</div></div>`:''}
 ${handOff}
 <h3>沿途停望</h3><ol class="steps">${p.stops.map(([name,x,y,z],j)=>`<li><button data-stop="${j}">${safe(name)}<small>X ${x}　Z ${z}　›</small></button></li>`).join('')}</ol>
 <h3>${b.canLand?'慢靠登岸':'水上停望'}</h3><p>${safe(b.note)}</p>
 ${b.canLand?`<div class="note">停船船心　${fmt(b.water)}<br>岸上站脚　${fmt(b.feet)}<div class="actionline">${cmd(p.landingCmd,'前往靠岸处')}<button class="soft" data-berth="landing">地图定位</button></div></div>`:''}
 <details><summary>逐点航向 · X 和 Z</summary><p class="minor">以船心为准。临岸请停稳再离船，可能需要游至首级。</p>
 <div class="extra-links">${p.points.map(([x,y,z],i)=>`<button data-via="${i}"><b class="num">${i+1}</b> ${x}　${z}</button>`).join('')}</div>
 <div class="actionline"><button data-narrow class="soft">${icon('locate')} 看窄处</button></div></details>
 ${branch}
 <h3>卷册与取舍</h3>${p.refs.map(q=>`<p class="minor">${safe(q)}</p>`).join('')}
 <p class="minor">朱线为游览折线，虚线表示放船或登岸的短距离接续。净宽与净空只计朱线。折点依存档里的水位、船宽和桥下净空选择，古时舟路的细节仍待考。</p></div>`
}
function boatCard(){
 const p=R[sel],q=p.land,fmt=a=>a.join('　');
 if(p.branch)return nearCard(p);
 if(p.transit)return transitCard(p);
 card.innerHTML=`<div class="wrap"><div class="kicker">水路 · ${pad(sel,2)}</div><h2>${safe(p.name)}</h2>
 <div class="waterstats">
 <div><b>${p.length}</b><br><span>航线长度 · 格</span></div>
 <div><b>${p.width.toFixed(1)}</b><br><span>保守净宽 · 格</span></div>
 <div><b>${p.depth}</b><br><span>最浅水深 · 格</span></div></div>
 <p class="lead">${safe(p.intro)}</p>
 <div class="actionline">${cmd(p.cmd,'复制登岸指令','primary')}${cmd(p.map,'复制领图指令')}</div>
 <div class="note">${safe(q.note)}<br>站立处　${fmt(q.feet)}<br>放船处　${fmt(q.water)}</div>
 <h3>沿途停望</h3><ol class="steps">${p.stops.map(([name,x,y,z],j)=>`<li><button data-stop="${j}">${safe(name)}<small>X ${x}　Z ${z}　›</small></button></li>`).join('')}</ol>
 <div class="actionline"><button class="soft" data-locate>${icon('frame')} 全线</button>${cmd('/function ymy:boat/take','取一艘木船')}${cmd(p.light,'显示航标')}${cmd('/function ymy:boat','舟游目录')}<button class="soft" data-sail="7">三园接航</button><button class="soft" data-sail="15">近岸水路</button></div>
 <p class="minor">航标只向自己短暂显示近处 72 格的水程。虚线为放船点至起点，朱线为按实际水域核过的行舟折线。各线供游戏游览，无法据此推定清代御舟的完整行程。净宽按居中行驶、三格净高和一层水深测得。行进请自行掌舵。</p></div>`
}
function closeSearch(){$('#matches').hidden=true;$('#search').setAttribute('aria-expanded','false');$('#search').removeAttribute('aria-activedescendant')}
function choose(tab,id,center=false,historyFlag=true){
 if(!['main','forty','water','geo'].includes(tab)||!(tab==='geo'?G[id]:tab==='water'?R[id]:P[id]))return;
 if(tab==='forty'&&!D.forty.includes(id))tab='main';
 if(box.open)box.close();if(lightbox.open)lightbox.close();
 closeSearch();$('#search').value='';$('#search').blur();
 const before=mode;
 mode=tab;sel=id;photo=0;lastSeen[tab]=sel;
 if(mode==='water')boat=sel;else if(!isGeo())sight=sel;
 $('#search').placeholder=isGeo()?'搜地物、G号或图55':'搜景名、G号或图55';
 readyNav();makePins();if(tab==='water')boatCard();else if(isGeo())objectCard();else pictureCard();
 card.scrollTop=0;
 if(center||mode==='water'||isGeo())locate();
 else if(before==='water')fitIn();
 else if(!isFit){
  const p=current(),x=x0+(p.x+.5)*k,y=y0+(p.z+.5)*k;
  if(x<60||x>width-95||y<45||y>height-50)locate(false)
 }
 const hash='#'+tab+'-'+id;
 if(historyFlag&&location.hash!==hash){
  try{history.pushState(null,'',hash)}catch(e){location.hash=hash}
 }
}
function step(by){
 const seq=arrows(),pos=seq.indexOf(sel);
 choose(mode,seq[(pos+by+seq.length)%seq.length])
}
function fromURL(){
 const m=location.hash.match(/^#(main|forty|water|geo)-(\d+)$/);
 if(m&&(m[1]==='geo'?G[+m[2]]:m[1]==='water'?R[+m[2]]:P[+m[2]]))choose(m[1],+m[2],false,false);
 else choose('main',3,false,false)
}
function dialog(title,html){
 $('#diatitle').textContent=title;
 $('#content').innerHTML=html;
 if(!box.open)box.showModal();$('#content').scrollTop=0
}
function explain(){
 const c=D.pts.filter(p=>p.no<=105);
 dialog('入园须知',`<section class="prose"><h3>先从大宫门进园</h3>
 <p>打开配套的 Minecraft Java 版 1.20.1 存档。进入游戏后，按 T 打开聊天栏，再粘贴下方指令。到访指令会传送到已核过的落脚处，坐标指令只调整位置和朝向。使用指令需有相应权限。</p>
 ${cmd('/function ymy:menu','打开游戏总目','primary')} ${cmd(P[1].cmd,'前往大宫门')} ${cmd('/function ymy:book','领书')} ${cmd('/function ymy:atlas','领地图')} ${cmd('/function ymy:time','选择时刻')}
 ${muralLink(0)}
 <h3>从旧图查找</h3>
 <p>输入「图55」查看安澜园的四宜书屋，「图117」则到绮春园。单输数字按游览站号与地物号查找。「图」字后面的号码来自《中国皇家园林》图 2-2B-1。</p>
 <button class="soft" data-copper="1">西洋楼二十幅 ${icon('next')}</button> <button class="soft" data-chart="">对读 129 个图号 ${icon('next')}</button> ${cmd('/function ymy:chart','游戏内图号表')}
 <h3>按建筑和地物查找</h3>
 <p>在「地物」中打开目录，可按殿堂、园门、桥梁等类别和建造状态筛选。搜索框输入名称或地物号，如 G0001。红色菱形标示本体，青色圆点是到访站位。少数地物同处一地时，可从目录分别选择。</p>
 <p>「已建」有实体，「概括」保留主要轮廓或空间关系。「留白」表示缺少可信的定位或形制证据，「异期」说明其他年代的建筑和改造设计。后两类只附查阅指令。</p>
 ${cmd('/function ymy:geo','打开游戏内地物目录')}
 <h3>站在这里看四周</h3>
 <p>在各站说明中打开 360° 全景，可拖动、用方向键转身或用滚轮缩放。按空格回到初始朝向，按 Esc 退出。全景从存档方块按玩家视高渲染。</p>
 <h3>循水访园</h3>
 <p>六条园内游线设有登船处。接航八段从后湖的天然图画西北起，经福海、长春园及外河到绮春园。近岸水路可到蓬岛、御舟、绣漪轩和若帆之阁等处，也能穿过武陵春色的桃花洞，独立游览或由途中转入。领图后对照坐标划行。点击「显航标」只会为你标出当前航线的近处数秒。转弯前先停稳。</p>
 ${cmd('/function ymy:boat','园内六线')} ${cmd('/function ymy:boat/across','接航八段')} ${cmd('/function ymy:boat/near','近岸水路')}
 <h3>读图与查证</h3>
 <p>总图上北下南，向东 X 增大，向南 Z 增大。按《圆明园平面图》图 7.43 的比例尺定为约两格一米。两层地图都从存档读取，切到形胜图可看树冠下的建筑、道路与水岸。</p>
 <p>点击图签选景。滚轮、双击或双指缩放，拖动移图。按 <kbd>/</kbd> 检索，<kbd>←</kbd> <kbd>→</kbd> 换景，<kbd>0</kbd> 看全园。点击预览图可放大，左右键换图。按 <kbd>Esc</kbd> 退出大图或目录。</p>
 <h3>焚前格局与年代</h3>
 <p>以 1860 年焚毁前为目标。乾嘉总图控制总体关系，已知改建优先参考较晚的地盘图、清档和可核记录。没有把未实施的改建图直接当作实景。四十景按乾隆九年绢本编次，抵达的是本存档的相应位置。</p>
 <p>一百零五处主景之外，另有 ${D.pts.length-105} 处细看位置。证据强度描述各景所据资料的范围，不能代表每一扇门窗都有测图。原件和存档可互相核对。</p>
 <div class="note">${['强','中','弱'].map((v,i)=>`<b>${v} · ${c.filter(p=>p.strength===v).length} 景</b>　${['可由详图、尺度或多项记录互核主要形制。','可核主要位置或轮廓，若干构件须推拟。','证据有限，主要供理解场所和空间关系。'][i]}`).join('<br>')}</div>
 <p>采用方块近似曲线、斗栱、彩画及雕饰。陈设、树木、水色、喷束、船只与照明有艺术补配。图册的 ${D.images} 张预览依同一模型的方块数据绘制。</p>
 <h3>资料位置</h3>
 <p>目录含 ${D.sources} 份文件，含同版合册和单页。各景文献采用从 1 起算的文件页序。链接指向原 R 盘，资料没有复制进导览。若浏览器无法直达，复制路径后在文件资源管理器打开。第 152 号《圆明园的故事》第 227 页不全，后续至第 296 页缺失，缺损处未用作依据。</p>
 ${reference(151,0,'三园的坐标底图和主要景点编号')}${reference(0,187,'大墙丈尺及拟改方案的辨别')}</section>`)
}
const distinct=a=>[...new Set(a)];
function filters(ph,items){
 return `<div class="filterrow"><input type="search" id="needle" autocomplete="off" aria-label="${ph}" placeholder="${ph}"><select id="group" aria-label="分组"><option value="">全部</option>${items.map(t=>`<option>${safe(t)}</option>`).join('')}</select></div>`
}
const normalize=t=>String(t).toLowerCase().replace(/[ 　·，、/（）]/g,'').replaceAll('圓','圆').replaceAll('園','园').replaceAll('晏','宴').replaceAll('洲','州').replaceAll('蒨','茜').replaceAll('廓','廓').replaceAll('萬','万').replaceAll('暎','映').replaceAll('鑑','鉴').replaceAll('雲','云').replaceAll('臺','台');
function matched(a,t){return !t||normalize(a).includes(normalize(t))}
function matches(s,q){
 const test=q.trim();
 if(plateNum(test)>=0)return figSearch(figByStation,s.no,test);
 if(/^\d+$/.test(test))return Number(test)===s.no;
 const alias={11:'九州清晏',20:'万芳安和',26:'清音阁',27:'曲院风荷 九孔桥',28:'商铺',34:'安佑宫',42:'双鹤斋',47:'安澜园',49:'西湖',57:'蓬莱岛 蓬岛瑶台 福海',60:'茜园',61:'瞻园',65:'海岳开襟',66:'含经堂',68:'玉玲珑馆',74:'谐奇趣 西洋楼',76:'迷宫 黄花阵 黄花城',78:'十二兽首 水钟 铜像',79:'大水法 石屏',80:'远瀛观 大水法',82:'方河 透视画',87:'正觉寺 万文殊阁',94:'云漪馆',103:'凤凰麒麟'};
 return figSearch(figByStation,s.no,test)||matched([s.name,s.group,alias[s.no],s.variant?.title].join(' '),test)
}
const row=(s,attr='data-place',no=s.no,group=s.group,name=s.name,clazz='')=>`<button class="listrow ${clazz}" ${attr}="${s.no}"><span class="num">${pad(no,no===s.no?3:2)}</span>${safe(name)}<small>${safe(group)}</small></button>`;
function directory(){
 if(isGeo()){geoDirectory();return}
 const water=mode==='water',forty=mode==='forty',title=water?'舟游 · 园内、接航与近岸':forty?'四十景 · 按绢本次序':'游览目录 · '+D.pts.length+' 处';
 const seq=arrows().map(i=>water?R[i]:P[i]);
 dialog(title,(water||forty?'':filters('搜景名、站号或图55',distinct(seq.map(p=>p.group)))+`<button class="chart-link" data-chart="">对读《圆明三园总平面图》129 个图号 ${icon('next')}</button>`)+'<div id="series"></div>');
 const update=()=>{
   const q=$('#needle')?.value||'',g=$('#group')?.value||'';
   let h='',group='';
   for(let p of seq){
     let chosen=p.no===sel?'current':'';
     if(water){if([1,7,15].includes(p.no))h+='<h3>'+(p.no===1?'园内六线':p.no===7?'跨园接航八段':'近岸水路')+'</h3>';h+=row(p,'data-sail',waterNumber(p),p.length+' 格',p.name,chosen);continue}
     if(forty){h+=row(p,'data-forty',p.variant.view,'总图 '+pad(p.no),p.variant.title+(p.variant.view===28?'（北）':''),chosen);continue}
     if((g&&p.group!==g)||!matches(p,q))continue;
     if(group!==p.group){group=p.group;h+=`<h3>${safe(group)}</h3>`}
     h+=row(p,'data-place',p.no,p.island?'水上 · '+p.group:p.group,p.name,chosen)
   }
   $('#series').innerHTML=h||'<p>未找到相符景点。</p>'
 };
 update();
 if($('#needle')){$('#needle').oninput=update;$('#group').onchange=update;$('#needle').focus()}
 const matched=$('#series .current');if(matched)matched.scrollIntoView({block:'center'})
}
function catalogue(){
 const groups=distinct(D.works.map(w=>w.kind));
 dialog('资料目录 · '+D.sources+' 份',filters('原件名、文献编号或景名',groups)+'<p id="libcount" class="minor"></p><div id="libbody"></div>');
 const update=()=>{
   const q=$('#needle').value.trim(),g=$('#group').value,list=$('#libbody');
   const cited=new Set();
   if(q&&!/^\d+$/.test(q))for(const p of D.pts)if(matches(p,q))for(const [i] of [...(p.refs||[]),...(p.variant?.refs||[])])cited.add(i);
   const hits=D.works.filter(w=>(!g||g===w.kind)&&(!q||(/^\d+$/.test(q)?w.no===+q:cited.has(w.no)||matched(w.title+w.file,q))));
   $('#libcount').textContent='共 '+hits.length+' 份。书名打开原件，右侧复制路径。景名检索同时列出引用的文献。';
   let shown=0;list.replaceChildren();
   function append(){
    $('#more')?.remove();
    list.insertAdjacentHTML('beforeend',hits.slice(shown,shown+45).map(w=>reference(w.no,0,'',true)).join(''));
    shown+=45;
    if(shown<hits.length){
     const b=el('button','soft');b.id='more';b.textContent='继续加载 · 余 '+(hits.length-shown)+' 份';b.onclick=append;list.append(b)
    }
   }
   append();$('#content').scrollTop=0
 };
 $('#needle').oninput=update;$('#group').onchange=update;update();$('#needle').focus()
}
let result=[];let at=0;
function search(){
 const term=$('#search').value.trim(),menu=$('#matches');
 if(!term){closeSearch();return}
 const high=p=>p.name===term?1:p.name.startsWith(term)?2:p.name.includes(term)?3:4;
 const sights=D.pts.filter(s=>matches(s,term)).sort((a,b)=>high(a)-high(b)||a.no-b.no);
 const things=D.objects.filter(q=>hasGeo(q,term,isGeo())).sort((a,b)=>high(a)-high(b)||a.id-b.id);
 const figure=D.plate[plateNum(term)-1];
 result=figure||isGeo()?things.concat(sights):sights.concat(things);
 at=0;
 const label=figure?`<p class="hit-fig"><strong>${figText(figure)}</strong>${figure.notice?'<br>'+safe(figure.notice):''}</p>`:'';
 menu.innerHTML=result.length?label+result.map(s=>s.id?objectRow(s):row(s)).join(''):'<p>未找到对应记录。可试「图55」、站号或 G 加地物号。</p>';
 menu.hidden=false;$('#search').setAttribute('aria-expanded','true');focusRow()
}
function focusRow(){
 $$('#matches button').forEach((r,j)=>{r.id='hit'+j;r.classList.toggle('focus',at===j);if(j===at){$('#search').setAttribute('aria-activedescendant',r.id);r.scrollIntoView({block:'nearest'})}})
}
$('#search').addEventListener('input',search);
$('#search').addEventListener('focus',search);
$('#search').addEventListener('keydown',e=>{
 if(e.isComposing)return;
 if(e.key==='Escape'){closeSearch();$('#search').blur()}
 if(!result.length||$('#matches').hidden)return;
 if(e.key==='Enter'){e.preventDefault();const h=result[at];if(h.id)choose('geo',h.id,true);else choose('main',h.no,true)}
 if(e.key==='ArrowUp'||e.key==='ArrowDown'){e.preventDefault();at=(at+(e.key==='ArrowUp'?-1:1)+result.length)%result.length;focusRow()}
});
document.addEventListener('pointerdown',e=>{if(!e.target.closest('#matches,.finder'))closeSearch()});
document.addEventListener('click',e=>{
 const b=e.target.closest('button');if(!b)return;
 const d=b.dataset;
 if(d.copy!=null){copy(d.copy);return}
 if(d.mode==='geo'){
    if(isGeo()){geoDirectory();return}
    const key=mode==='water'?sight:sel,group=P[key]?.parent||key;
    const first=geoGroups.get(group)?.find(q=>q.place);
    choose('geo',first?.id||lastSeen.geo,true);return
 }
 if(d.mode){
    if(d.mode==='main'&&isGeo()){choose('main',G[sel].parent,true);return}
    choose(d.mode,lastSeen[d.mode]);if(d.mode!=='water')fitIn();return
 }
 if(d.daguan!=null){openMural(+d.daguan);return}
 if(d.hours){waterHours();return}
 if(d.copper){copper(+d.copper);return}
 if(d.chart!=null){chartDirectory(d.chart);return}
 if(d.object){choose('geo',+d.object,true);return}
 if(d.panorama){window.showYmyPanorama(P[+d.panorama]);return}
 if(d.place){choose('main',+d.place,true);return}
 if(d.forty){choose('forty',+d.forty,true);return}
 if(d.sail){choose('water',+d.sail,true);return}
 if(d.stop!=null){stop(+d.stop);return}
 if(d.narrow!=null){const [x,y,z]=R[sel].bottleneck.xyz;focusPoint(x,z,5);toast('限制格　X '+x+'　Z '+z);return}
 if(d.berth){const r=R[sel],pt=d.berth==='launch'?r.launch.feet:r.landing.feet;focusPoint(pt[0],pt[2],5.6);toast('岸上位置　'+pt.join('　'));return}
 if(d.via!=null){const [x,y,z]=R[sel].points[+d.via];focusPoint(x-.5,z-.5,Math.max(2.4,k));toast('航向点 '+(+d.via+1)+'　X '+x+'　Z '+z);return}
 if(d.slide){slideBy(+d.slide);return}
 if(b.classList.contains('dismiss')){b.closest('dialog').close();return}
 if(b.classList.contains('hero')){$('#light').innerHTML=slide(true);lightbox.showModal();return}
 if('locate'in d){locate();return}
 switch(b.id){
  case 'index':case 'where':directory();break;
  case 'prev':step(-1);break;
  case 'nextBtn':step(1);break;
  case 'manual':explain();break;
  case 'catalog':catalogue();break;
  case 'home':fitIn();break;
  case 'loc':locate();break;
  case 'plus':zoom(1.5);break;
  case 'minus':zoom(1/1.5);break;
  case 'names':showNames=!showNames;b.setAttribute('aria-pressed',showNames);showMap();break;
  case 'layer':
    showTrees=!showTrees;
    const layer=showTrees?'林木':'形胜';b.setAttribute('aria-pressed',!showTrees);
    showMap();$('#layer span').textContent=layer;toast(showTrees?'林木图 · 可见树冠':'形胜图 · 显示建筑与水岸');break
 }
});
for(const d of [box,lightbox])d.addEventListener('click',e=>{
 if(e.target!==d)return;
 const r=d.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)d.close()
});
document.addEventListener('keydown',e=>{
 if(e.isComposing||e.altKey||e.ctrlKey||e.metaKey||e.shiftKey||box.open||$('#sphere')?.open||e.target.matches('input,textarea,select'))return;
 if(lightbox.open){
   if(e.key==='ArrowRight')slideBy(1);if(e.key==='ArrowLeft')slideBy(-1);return
 }
 switch(e.key){
  case '/':e.preventDefault();$('#search').focus();break;
  case 'ArrowLeft':e.preventDefault();step(-1);break;
  case 'ArrowRight':e.preventDefault();step(1);break;
  case '+':case '=':zoom(1.5);break;
  case '-':zoom(1/1.5);break;
  case '0':fitIn();break
 }
});
const local=e=>{const r=V.getBoundingClientRect();return [e.clientX-r.left,e.clientY-r.top]};
V.addEventListener('wheel',e=>{
 e.preventDefault();if(e.deltaY)zoom(Math.exp(-floor(e.deltaY*(e.deltaMode===1?17:1),-300,300)*.00195),...local(e))
},{passive:false});
V.addEventListener('dblclick',e=>{if(!e.target.closest('button'))zoom(1.9,...local(e))});
function initGesture(){
 if(!pointers.size){gesture=null;return}
 const [p,q]=[...pointers.values()];
 gesture=q?{p:[(p[0]+q[0])/2,(p[1]+q[1])/2],d:Math.hypot(p[0]-q[0],p[1]-q[1])}:{p,d:0}
}
V.addEventListener('pointerdown',e=>{
 if(e.button!==0)return;
 const p=local(e);pointers.set(e.pointerId,p);
 if(pointers.size===1){suppressClick=false;down=p}
 if(!e.target.closest('button'))V.setPointerCapture(e.pointerId);
 if(pointers.size>1)suppressClick=true;initGesture()
});
V.addEventListener('pointermove',e=>{
 const p=local(e),x=Math.floor((p[0]-x0)/k),z=Math.floor((p[1]-y0)/k);
 $('#coords').textContent=x>=0&&z>=0&&x<D.w&&z<D.h?'X '+x+'　Z '+z:'X　·　Z';
 if(!pointers.has(e.pointerId)||!gesture)return;
 if(!suppressClick&&Math.hypot(p[0]-down[0],p[1]-down[1])<4)return;
 if(!V.hasPointerCapture(e.pointerId))V.setPointerCapture(e.pointerId);
 V.classList.add('dragging');suppressClick=true;
 const before=gesture;pointers.set(e.pointerId,p);initGesture();
 x0+=gesture.p[0]-before.p[0];y0+=gesture.p[1]-before.p[1];isFit=false;
 if(gesture.d&&before.d)zoom(gesture.d/before.d,...gesture.p);else showMap()
});
function end(e){
 if(!pointers.has(e.pointerId))return;
 pointers.delete(e.pointerId);initGesture();
 if(!pointers.size){V.classList.remove('dragging');setTimeout(()=>{if(!pointers.size)suppressClick=false},50)}
}
for(const type of ['pointerup','pointercancel','lostpointercapture'])V.addEventListener(type,end);
V.addEventListener('pointerleave',()=>$('#coords').textContent='X　·　Z');
window.addEventListener('popstate',fromURL);
window.addEventListener('hashchange',()=>{if(location.hash!=='#'+mode+'-'+sel)fromURL()});
new ResizeObserver(dims).observe(V);
dims();fromURL()
})();
