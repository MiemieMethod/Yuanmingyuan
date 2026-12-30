'use strict'
const H=window.huntData,S=H.scene,R=H.reg,P=H.plan,C=H.ctrl
const $=id=>document.getElementById(id),list=(s,n=document)=>[...n.querySelectorAll(s)],txt=(id,t)=>$(id).textContent=t
const root='大水法/',plate=k=>root+'图证/'+k+'.webp',album=(k,m='java')=>root+'图册/'+k+'-'+m+'.webp'
const DEG=Math.PI/180,pi=Math.PI,clip=(a,l,h)=>Math.max(l,Math.min(h,a)),pad=k=>String(k).padStart(2,0)
const fmt=(a,n=2)=>Number(a).toFixed(n).replace(/\.?0+$/,'')||'0',vec=(a,n=2)=>a.map(q=>fmt(q,n)).join('，')
const newEl=(p,t,str,cls)=>{let x=document.createElement(t);if(cls)x.className=cls;if(str!=null)x.textContent=str;if(p)p.appendChild(x);return x}
const button=(p,t,f)=>{let x=newEl(p,'button',t);x.type='button';x.onclick=f;return x}
const svg=(p,t,props={},val)=>{let x=document.createElementNS('http://www.w3.org/2000/svg',t);for(let k in props)x.setAttribute(k,props[k]);if(val!=null)x.textContent=val;p.append(x);return x}
const on=(e,ok)=>{e.classList.toggle('active',!!ok);e.setAttribute('aria-pressed',String(!!ok))}
const as=(id,i)=>list('button',$(id)).forEach((e,k)=>on(e,i===k))
const wire=(id,f)=>list('button',$(id)).forEach((e,i)=>e.onclick=()=>f(i))
const dl=(id,rows)=>{let p=$(id);p.replaceChildren();for(let [a,b]of rows){newEl(p,'dt',a);newEl(p,'dd',b)}}
let notice
async function copy(value,el){
 let ok=false
 try{if(navigator.clipboard){await navigator.clipboard.writeText(value);ok=true}}catch{}
 if(!ok){let q=newEl(document.querySelector('dialog[open]')||document.body,'textarea');q.value=value;q.style.cssText='position:fixed;left:0;top:0;opacity:.02';q.select()
  try{ok=document.execCommand('copy')}catch{}q.remove()}
 if(!ok){window.prompt('选中并复制到游戏内',value);return}
 if($('book').open&&el){const old=el.textContent;el.textContent='已复制';setTimeout(()=>el.textContent=old,1400)}
 else{clearTimeout(notice);txt('notice','已复制　'+value);notice=setTimeout(()=>txt('notice',''),2600)}
}
for(const [label,cmd]of [['大水法总目','ymy:hunt'],['走到池边','yhunt:at/pool'],['石鱼近看','yhunt:at/eastfish'],['鹿角八束','yhunt:horn'],['十犬出水','yhunt:dog'],['收起水束','yhunt:dry'],['全开水束','yhunt:wet'],['演示 30 秒','yhunt:play'],['横穿两塔','ywalk:go/563'],['绕行寻鱼','ywalk:go/1033'],['领望远镜','yhunt:glass']]){
 let b=button($('cmdList'),null,()=>copy('/function '+cmd,n)),n=newEl(b,'span',label);newEl(b,'code','/function '+cmd)
}
$('commands').onclick=()=>$('book').showModal()
for(let e of list('dialog'))e.onclick=ev=>{if(ev.target===e||ev.target.closest('.close'))e.close()}
function big(url,label){$('big').src=url;$('big').alt=label;txt('bigTitle',label);$('big').classList.remove('large');txt('actual','原尺寸');$('glass').showModal();$('paperViewport').scrollTo(0,0)}
$('actual').onclick=()=>{const full=$('big').classList.toggle('large');txt('actual',full?'适应屏幕':'原尺寸')}
let tab='pool',panelReady=false
function selectTab(dest){
 const entries=list('main>section');if(!entries.some(e=>e.id===dest))dest='pool'
 entries.forEach(e=>e.hidden=e.id!==dest)
 for(const a of list('#sections a')){let m=a.hash==='#'+dest;a.classList.toggle('on',m);if(m)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')}
 tab=dest
 if(panelReady){
  stopWalk();stopPulse();stopOrbit()
  if(dest==='pool')queue()
  if(dest!=='pool'){moving=false;on($('moving'),false);txt('moving','水光')}
 }
}
function openTo(id){
 selectTab(id)
 if(location.hash!=='#'+id){try{history.pushState(null,'','#'+id)}catch{location.hash=id}}
 window.scrollTo(0,0)
}
for(const a of list('a[href^="#"]'))a.onclick=e=>{if(!e.ctrlKey&&!e.metaKey){e.preventDefault();openTo(a.hash.slice(1))}}
window.addEventListener('hashchange',()=>selectTab(location.hash.slice(1)))
const animals=[
 ['池心一鹿，外环十犬','先从南岸数犬。两排高低错落，最外一对长颈兽仰面卷尾。墙根另有石鱼一双，位置靠北。点上方名称，能把每一件从池中单独取出。','bronzes','铜版中的鹿犬','height'],
 ['一鹿，双角八梢','铜鹿面向南岸，四蹄前后错开。鹿嘴不喷水，水从左右角梢各出四道。先转到侧面看鹿颈，再打开「鹿角水」比较角枝和水线。','paper','地样的鹿与侧形','rack'],
 ['猎犬','每边五只。五处座心可在地样中逐一定位，伏、跃与屈足的安排据铜版和旁绘侧形推配。','bronzes','铜版的跃犬与伏犬','rush'],
 ['长颈卷尾兽','地样在两端各绘仰首一兽。长颈向池心抬起，尾蜷成环。资料 5 所说的「海猪」可能与它们相关，兽种和喷口方向待考，因此这里没有加水线。','paper','两端仰首卷尾形','curl'],
 ['栏沿的盘尾石鱼','1927 年旧影在画面右端留下了一件石鱼。实物长 126、宽 93、高 50 厘米。另一件按对称位置安放，具体朝向、鳞片和背后纹样有推拟。','tail','回归后的石鱼','scale']
]
const dogText=['前伸一足，头颈朝鹿腹抬起。','后腿蹬石，双前足一高一低，颈圈接在扬起的下颌后。','肩背压低，前掌贴近石面，水线低掠。','身子偏向池心，前足抬起一只，后腿沿着岩面收回。','在最靠后的内侧，头朝前方回转，口鼻对准鹿腹。']
const rowOf=k=>R.rows.find(r=>r.key===k),nameOf=k=>k<13?rowOf(k).name:k===13?'西石鱼':'东石鱼'
const sprites=[-1,0,2,11,14],angles=[-13,31,-23,9,57]
let group=0,id=-1,solo=false,cam=0,paint=null,backend='投影',drag=false,moving=false,orbit=0,firstAngle=0,req=0
let state={key:'pool',span:55,angle:0,pitch:0,focus:[0,4,0],mask:0,lit:-1,light:-38*DEG,maxY:99,dark:false,detail:.62,flow:-1,centerY:7,lightRadius:55,zoom:1}
function engine(){
 let c=$('model')
 function soft(){if(backend==='软件投影')return
  const q=c.cloneNode(false);c.replaceWith(q);c=q
  try{paint=basinSoft(c,S.mesh);backend='软件投影';gesture(c)}catch{paint=null;c.hidden=true;$('still').hidden=false;backend='静态图'}
  queue()
 }
 try{if(new URLSearchParams(location.search).has('software'))throw Error('software')
  paint=basinGL(c,S.mesh,soft);backend='WebGL 2';gesture(c)}catch{soft()}
}
function stopOrbit(){orbit=0;on($('orbit'),false);txt('orbit','环看一周')}
function updatePose(j=cam){
 cam=j;as('poses',j);stopOrbit();state.zoom=1
 state.angle=[angles[group],0,90,0][j]*DEG;state.pitch=[group===0||!solo?26:12,3,6,89.99][j]*DEG
 if(group===0||!solo){
  state.focus=[0,j===3?4:5.4,0];state.v=[46,26,27,45][j];state.h=[91,90,56,91][j]
  if(j===2)state.v=30
 }else{
  let [a,b]=S.limits[id];state.focus=a.map((n,k)=>(n+b[k])*.5)
  const dx=b[0]-a[0],dz=b[2]-a[2],dy=b[1]-a[1]
  let t=state.angle,p=state.pitch
  let h=Math.abs(dx*Math.cos(t))+Math.abs(dz*Math.sin(t)),f=Math.abs(dx*Math.sin(t))+Math.abs(dz*Math.cos(t))
  state.h=h*1.27;state.v=Math.max(.8,(dy*Math.cos(p)+f*Math.sin(p))*1.26)
 }
 queue()
}
function mask(){
 let m=solo&&group>0?1<<id:(1<<15)-1,liquid=0
 if($('antlers').checked&&(m&1))liquid|=1<<15
 if($('hounds').checked)for(let j=1;j<=10;j++)if(m&(1<<j))liquid|=1<<(15+j)
 if($('ground').checked)m|=(1<<26)|(1<<27)|(1<<29)
 if($('water').checked)m|=1<<28
 state.lit=group&&!solo?id:-1;state.mask=m|liquid
 const total=(a,b)=>Array.from({length:b-a},(_,j)=>j+a).reduce((s,v)=>s+(((state.mask>>v)&1)?S.mesh.pool.counts[v]:0),0)
 let s=total(0,15).toLocaleString('zh-CN')+' 件雕像构件　'+total(15,26)+' 件水束'
 if(id>=0)s+='　·　'+(solo?'':'突出显示 ')+nameOf(id)
 txt('pieces',s);queue()
}
function pick(g,k=sprites[g],waterLine=false){
 group=g;id=k;solo=g!==0
 as('animals',g)
 let [title,desc,fig,caption,frame]=animals[g]
 txt('folio',['图七十三　·　全池','中座　·　铜鹿','两侧　·　十犬','两端　·　卷尾兽','池后　·　石鱼'][g])
 $('animalDetail').replaceChildren()
 let ids=[[],[],[1,2,3,4,5,6,7,8,9,10],[11,12],[13,14]][g]
 for(let n of ids)on(button($('animalDetail'),nameOf(n).replace('犬',''),()=>pick(g,n)),n===k)
 if(g===2){title=nameOf(k);desc=dogText[(k-1)%5]+desc;frame=['wings','rush','cross','wings','height'][(k-1)%5]}
 if(g===3){title=nameOf(k)+' · 仰首';frame=k===11?'westbank':'curl'}
 if(g===4){title=nameOf(k)+' · 盘尾';frame=k===13?'westfish':'scale'}
 if(g===1&&waterLine)desc='两角各分四梢。转到侧面看水束怎样从分枝尖端离开。放回池中可看八道水各自的落水位置。'
 txt('poolTitle',title);txt('poolText',desc)
 $('figure').src=plate(fig);$('figure').alt=caption;txt('figureName',caption+' ↗')
 $('seeRef').onclick=()=>goPaper(fig)
 $('readPhoto').onclick=()=>openPhoto(frame)
 txt('readPlan',g===4?'查旧照片 →':'对照地样 →')
 $('readPlan').onclick=()=>{if(g===4)return goPaper('sill');seatView(Math.max(0,id));openTo('plan')}
 $('isolate').disabled=!group;on($('isolate'),solo);txt('isolate',solo?'放回池中':'单看雕像')
 for(let a of ['ground','water'])$(a).checked=!solo
 $('antlers').checked=!solo||g===1&&waterLine;$('hounds').checked=!solo||g===2&&waterLine
 $('antlers').disabled=solo&&g!==1;$('hounds').disabled=solo&&g!==2
 moving=false;on($('moving'),false);txt('moving','水光');updatePose(0);mask()
}
function queue(){if(tab==='pool'&&!req)req=requestAnimationFrame(draw)}
function draw(now){
 req=0;if(document.hidden||tab!=='pool')return
 const port=$('port')
 if(orbit){let f=(now-orbit)/16500;state.angle=firstAngle+clip(f,0,1)*pi*2;if(f>=1)stopOrbit()}
 state.flow=moving?now*.001:-1
 state.span=state.zoom*Math.max(state.v,state.h*port.clientHeight/Math.max(port.clientWidth,1))
 if(paint)paint(state,drag||!!orbit);else{let path=album(animals[group][4]);if($('still').getAttribute('src')!==path)$('still').src=path}
 let unit=state.span<2?.25:state.span<5?.5:state.span<12?1:state.span<26?2:state.span<60?5:10
 while(unit*port.clientHeight/state.span>port.clientWidth*.22)unit/=2
 $('bar').style.width=unit*port.clientHeight/state.span+'px';txt('lens',unit>=2?fmt(unit/2)+' 米':fmt(unit*50)+' 厘米')
 txt('viewInfo',group===0||!solo?'鹿犬池　南岸向北为正面':nameOf(id)+'　·　独立看件')
 txt('azimuth','环向 '+Math.round((state.angle/DEG%360+360)%360)%360+'°　俯角 '+Math.round(state.pitch/DEG)+'°')
 txt('backend',backend+'　·　'+fmt(state.span/2)+' 米高视野')
 if(moving||orbit)queue()
}
function zoom(k){state.zoom=clip(state.zoom*k,.09,3.1);queue()}
function gesture(c){
 const fingers=new Map()
 c.onpointerdown=e=>{c.setPointerCapture(e.pointerId);stopOrbit();fingers.set(e.pointerId,[e.clientX,e.clientY]);drag=true}
 c.onpointermove=e=>{if(!fingers.has(e.pointerId))return
  let a=fingers.get(e.pointerId),b=[e.clientX,e.clientY],x=b[0]-a[0],y=b[1]-a[1];fingers.set(e.pointerId,b)
  if(fingers.size===2){let v=[...fingers.entries()].find(q=>q[0]!==e.pointerId)[1];zoom(Math.hypot(a[0]-v[0],a[1]-v[1])/Math.max(1,Math.hypot(b[0]-v[0],b[1]-v[1])));x*=.5;y*=.5}
  if(e.shiftKey||e.buttons===2||fingers.size===2){
    let f=state.span/c.clientHeight,r=state.angle,p=state.pitch
    state.focus[0]-=(Math.cos(r)*x+Math.sin(r)*Math.sin(p)*y)*f;state.focus[1]+=Math.cos(p)*y*f;state.focus[2]+=(Math.sin(r)*x-Math.cos(r)*Math.sin(p)*y)*f
  }else{state.angle-=x*.009;state.pitch=clip(state.pitch+y*.007,-1.5,pi/2)}
  queue()
 }
 c.onpointercancel=c.onlostpointercapture=c.onpointerup=e=>{fingers.delete(e.pointerId);drag=!!fingers.size;queue()}
 c.oncontextmenu=e=>e.preventDefault()
 c.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(clip(e.deltaY*.0012,-.25,.25)))},{passive:false})
 c.onkeydown=e=>{let k=e.key;if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Enter','+','=','-'].includes(k))return;e.preventDefault();stopOrbit()
  if(k==='Enter')return updatePose()
  if(k==='-'||k==='+'||k==='=')return zoom(k==='-'?1.16:1/1.16)
  state.angle+=({ArrowLeft:-1,ArrowRight:1}[k]||0)*DEG*6
  state.pitch=clip(state.pitch+({ArrowUp:1,ArrowDown:-1}[k]||0)*DEG*6,-1.5,pi/2);queue()
 }
}
wire('animals',g=>pick(g));wire('poses',updatePose)
$('closer').onclick=()=>zoom(.8);$('farther').onclick=()=>zoom(1.25);$('home').onclick=()=>updatePose(0)
$('orbit').onclick=()=>{if(orbit)return stopOrbit();firstAngle=state.angle;orbit=performance.now();txt('orbit','停下');on($('orbit'),true);queue()}
$('tint').onclick=()=>{state.dark=!state.dark;$('port').classList.toggle('night',state.dark);on($('tint'),state.dark);queue()}
$('moving').onclick=()=>{moving=!moving
 if(moving&&!(state.mask&0x3ff8000)){if(solo&&group>2)$('isolate').click();$('antlers').checked=!solo||group===1;$('hounds').checked=!solo||group===2;mask()}
 on($('moving'),moving);txt('moving',moving?'停水光':'水光');queue()}
$('isolate').onclick=()=>{solo=!solo;on($('isolate'),solo);txt('isolate',solo?'放回池中':'单看雕像')
 for(let a of ['ground','water','antlers','hounds'])$(a).checked=!solo
 $('antlers').disabled=solo&&group!==1;$('hounds').disabled=solo&&group!==2;mask();updatePose(0)}
for(let k of ['ground','water','antlers','hounds'])$(k).onchange=mask
$('light').oninput=e=>{state.light=+e.target.value*DEG;queue()}
window.addEventListener('resize',queue);document.addEventListener('visibilitychange',()=>{if(document.hidden){stopWalk();stopPulse();stopOrbit()}else queue()})
const toPage=(x,z)=>[P.center[0]+(x*P.matrix[0][0]+z*P.matrix[1][0])/P.scale,P.center[1]+(x*P.matrix[0][1]+z*P.matrix[1][1])/P.scale]
const hKeys=['java','grid','lower','old'],lNames=['精细锚点','整格定位','水下石基','上版位置']
let planId=0,layer=0
function line(s,a,b,col,w=2,dash=''){return svg(s,'line',{x1:a[0],y1:a[1],x2:b[0],y2:b[1],stroke:col,'stroke-width':w,'stroke-dasharray':dash})}
function cross(s,x,y,size,pen,tint='#075454'){
 for(let [a,b] of [[[x-size,y],[x+size,y]],[[x,y-size],[x,y+size]]]){
  line(s,a,b,'#fffbe7',pen+3);line(s,a,b,tint,pen)
 }
}
function mark(s,x,y,r,ink='#a83d24'){
 svg(s,'circle',{cx:x,cy:y,r,stroke:'#fff4d6','stroke-width':6,fill:'none'})
 svg(s,'circle',{cx:x,cy:y,r,stroke:ink,'stroke-width':3.2,fill:'none'})
}
function square(v,q,z,r=1){
 const [x0,y0]=toPage(v-.5,q-.5),[x1,y1]=toPage(v+z-.5,q-.5),[x2,y2]=toPage(v+z-.5,q+r-.5),[x3,y3]=toPage(v-.5,q+r-.5)
 return 'M'+[x0,y0].join(' ')+'L'+[[x1,y1],[x2,y2],[x3,y3]].map(p=>p.join(' ')).join(' ')+'Z'
}
const roundPts=p=>p.map(q=>q.map(t=>t.toFixed(2)).join(',')).join(' ')
function rimShape(a){
 let hi=[],lo=[]
 for(let i=1-a.lo.length;i<a.lo.length;i++){
  let x=Math.abs(i)
  lo.push(toPage(i-.5,a.lo[x]-.5),toPage(i+.5,a.lo[x]-.5))
  hi.push(toPage(i-.5,a.hi[x]+.5),toPage(i+.5,a.hi[x]+.5))
 }
 return roundPts([...lo,...hi.reverse()])
}
const waterpath=S.water.map(([x,z])=>square(x,z,1)).join('')
function seatView(k=planId){
 planId=k;as('layer',layer)
 let r=rowOf(k),key=hKeys[layer],s=$('overlay')
 s.replaceChildren()
 if($('wash').checked)svg(s,'path',{d:waterpath,fill:'#157b88',opacity:.34,stroke:'#fff','stroke-width':.64})
 if($('trace').checked)for(let a of R.stats)svg(s,'polygon',{points:rimShape(a),fill:'none',stroke:a.key==='inner'?'#167b88':'#955024','stroke-width':3,opacity:.82})
 if($('midline').checked)for(let [a,b]of [[[-45,0],[45,0]],[[0,-32],[0,24]]])line(s,toPage(...a),toPage(...b),'#075454',2,'10 8')
 let x,y
 for(let u of R.rows){
  let hit=k===u.key
  let [xx,yy]=toPage(...u[key]),[m,n]=u.ink
  if(hit){x=xx;y=yy}
  if(layer===2){
   let [[v,a],[w,b]]=u.box
   svg(s,'path',{d:square(v,a,1+w-v,1+b-a),fill:'#1b6d61',stroke:'#10433d','stroke-width':2,'fill-opacity':.25})
  }
  line(s,[xx,yy],[m,n],hit?'#91321a':'#466d69',hit?4:2)
  if(hit)svg(s,'circle',{cx:m,cy:n,r:43,stroke:'#ae462c','stroke-width':4,'stroke-dasharray':'7 4',fill:'#fffef6','fill-opacity':.48})
  mark(s,m,n,16);cross(s,xx,yy,hit?20:14,hit?6:4)
  let v=svg(s,'circle',{cx:m,cy:n,r:42,fill:'transparent'})
  v.onclick=e=>{e.stopPropagation();seatView(u.key)}
  svg(v,'title',{},u.name)
 }
 let scale=clip(128/Math.max(24,Math.abs(y-r.ink[1])+29,(Math.abs(x-r.ink[0])+43)/2.18),.16,2.7)
 let ox=180-(x+r.ink[0])*.5*scale,oy=79-(y+r.ink[1])*.5*scale
 let box=$('lensmap').querySelector('img')
 box.style.width=1350*scale/360*100+'%';box.style.left=ox/360*100+'%';box.style.top=oy/158*100+'%'
 const a=[ox+r.ink[0]*scale,oy+r.ink[1]*scale],b=[ox+x*scale,oy+y*scale]
 s=$('lensmarks');s.replaceChildren();line(s,a,b,'#823623',1.7);mark(s,...a,11);cross(s,...b,10,3.3)
 txt('planTag','十三座　/　'+lNames[layer]);txt('seat',r.name)
 dl('measurements',[['原图墨心 · 像素',vec(r.ink,1)],['折算位置 · 格',vec(r.local,3)],[lNames[layer]+' · 格',vec(r[key],3)],['这一座偏差',r.err[layer].toFixed(3)+' 格'],['十二座均值',R.outsideMean[layer].toFixed(3)+' 格']])
 txt('seatNote',!k?'中鹿位于全池拟合中轴。墨心偏西约 0.75 格，在小窗中可对照。它单列在外，不计入十二座均值。':[
 '精细雕像以左右成对的座心拟合。坐标相对中鹿，向东、向南取正值。这里量的是锚点，脚掌在接石处另核。',
 '整格起点用于搭出上层承足岩石。池底另有矩形石基，取中心时会出现半格差。',
 '这一座在水面层占 '+r.size+' 格磨制闪长岩。'+(r.key<11?'四格长边的中点在两格之间，向池心错开半格。':'五格长边的中点恰在整格中心。'),
 '为便于比较，上版也以鹿心为零点。只比较环列的相对距离，已扣除本次整池向南平移的五格。'
 ][layer])
 txt('legendType','＋ '+lNames[layer]);as('bench',R.rows.indexOf(r))
}
$('overlay').onclick=e=>{
 let b=$('overlay').getBoundingClientRect(),x=(e.clientX-b.left)*1350/b.width,y=(e.clientY-b.top)*804/b.height
 let found=R.rows.map(r=>[Math.min(...[r.ink,toPage(...r[hKeys[layer]])].map(v=>Math.hypot(x-v[0],y-v[1]))),r]).sort((a,b)=>a[0]-b[0])[0]
 if(found[0]<72)seatView(found[1].key)
}
for(let u of R.rows)button($('bench'),u.name,()=>seatView(u.key))
wire('layer',n=>{layer=n;seatView()})
for(let k of ['wash','midline','trace'])$(k).onchange=()=>seatView()
$('paperOnly').onclick=()=>big(plate('plan'),'图七十三 · 十三座测量区域')
$('seeAnimal').onclick=()=>{pick(!planId?1:planId>10?3:2,planId);openTo('pool')}
$('readPlate').onclick=()=>goPaper('context')
{
 let table=newEl($('plateTable'),'table')
 for(let row of [['座名','原图折格 X / Z',...lNames.map(s=>s+'偏差')],...R.rows.map(r=>[r.name,vec(r.local,3),...r.err.map(q=>q.toFixed(3))]),['两侧十二座均值','格',...R.outsideMean.map(v=>v.toFixed(3))],['两侧最大偏差','格',...R.outsideMax.map(v=>v.toFixed(3))]]){
  let line=newEl(table,'tr');for(let v of row)newEl(line,row[0]==='座名'?'th':'td',v)
 }
}
let jetGroup=0,stream=S.streams[0],ticker=0
const spKey=(g,i)=>['hornW','hornE','dogW','dogE'][g]+(i+1)
const join=(a,b,t)=>a.map((q,i)=>q+(b[i]-q)*t)
function sample(j,t){let a=join(j.start,j.end,t);a[1]+=j.power*t*(1-t);return a}
function svgText(s,x,y,t,anchor='middle',color='#24574f',size=18){
 return svg(s,'text',{x,y,'text-anchor':anchor,'font-size':size,fill:color,'paint-order':'stroke',stroke:'#fcfaf0','stroke-width':4,'stroke-linejoin':'round'},t)
}
const fp=p=>[420+15.15*(p[0]-S.origin[0]),162+15.15*(p[2]-S.origin[2])]
let pointPlan,pointSide,axis
function jetPick(g,j=0){
 stopPulse();jetGroup=g;as('sourceGroup',g)
 stream=S.streams.find(k=>k.key===spKey(g,j))
 const a=stream.start,b=stream.end,isHorn=g<2,d=Math.hypot(b[0]-a[0],b[2]-a[2])
 $('jetNumbers').replaceChildren()
 for(let n=0;n<(isHorn?4:5);n++)on(button($('jetNumbers'),(isHorn?'角':'犬')+'一二三四五'[n],()=>jetPick(g,n)),j===n)
 txt('jetTag',isHorn?'角尖出水　·　外落':'犬口出水　·　内收')
 txt('jetTitle',['西角','东角','西列犬','东列犬'][g]+' · 第'+'一二三四五'[j]+'束')
 txt('jetText',isHorn?'从这支鹿角尖向外抛出，水花落到池面的独立水格。沿剖面查看出水、最高处与落水三点。':'取犬口为起点，碰到鹿身的第一处表面即止。'+(stream.tPeak>=.99999?'这条水束触鹿时仍在上升。':'到达最高点后，水线略向下弯。'))
 dl('jetMeasure',[['起点 X / Y / Z',vec(a,2)],['终点 X / Y / Z',vec(b,2)],['水平距离',d.toFixed(2)+' 格'],['最高处 Y',stream.peak.toFixed(2)],['落点',isHorn?'池水':'铜鹿表面']])
 const v=$('jetplan');v.replaceChildren()
 const defs=svg(v,'defs')
 for(const [k,c]of [['a','#0e5d5a'],['b','#b94526']])svg(svg(defs,'marker',{id:k,viewBox:'0 0 10 10',refX:9,refY:5,markerWidth:6,markerHeight:6,orient:'auto'}),'path',{d:'M0 0L10 5 0 10 2 5Z',fill:c})
 for(let x=-24;x<=24;x+=4)line(v,fp([4204.5+x,0,616]),fp([4204.5+x,0,638]),'#d6e2da',1)
 for(let z=-10;z<=10;z+=2)line(v,fp([4179,0,626.5+z]),fp([4230,0,626.5+z]),'#d6e2da',1)
 svgText(v,45,32,'北 ↑','start')
 for(let m=0;m<11;m++){
  let [x,y]=fp(S.anchors[m]);let hs=+(!isHorn&&m===1+j+5*(g-2))
  svg(v,'rect',{x:x-(m?41:23),y:y-17,width:m?82:46,height:34,rx:6,fill:hs?'#f2c9a9':'#dfd6bd',stroke:'#a99876'})
  svgText(v,x,y+6,m?nameOf(m):'鹿')
 }
 for(let h of [...S.streams.filter(k=>k!==stream),stream]){
  let [u,w]=fp(h.start),[r,t]=fp(h.end),active=h===stream,c=active?'#b94526':'#0e5d5a'
  svg(v,'line',{x1:u,y1:w,x2:r,y2:t,stroke:c,'stroke-width':active?4:1.8,'marker-end':active?'url(#b)':'url(#a)',opacity:active?1:.66})
  svg(v,'circle',{cx:u,cy:w,r:active?5:3,fill:c})
  let q=svg(v,'line',{x1:u,y1:w,x2:r,y2:t,stroke:'transparent','stroke-width':12,cursor:'pointer'})
  q.onclick=()=>jetPick((h.group===15?0:2)+(h.key.includes('W')?0:1),h.seq)
 }
 pointPlan=svg(v,'circle',{r:6,stroke:'#8e361a',fill:'#fffce9','stroke-width':3,'pointer-events':'none'})
 const p=$('profile');p.replaceChildren()
 const base=68.88,dx=Math.min(601/d,215/(stream.peak-base)),u=420-dx*d*.5
 axis=t=>[u+t*dx*d,258-(sample(stream,t)[1]-base)*dx]
 let [sx,sy]=axis(0),[X,Y]=axis(1)
 line(p,[73,258],[769,258],'#40848b',3);svgText(p,73,284,'池面','start')
 for(const [t,x,y,name]of [[0,sx,sy,isHorn?'鹿角':'犬口'],[1,X,Y,isHorn?'落水':'触鹿']]){
  line(p,[x,y],[x,258],'#97aaa1',1.7,'5 3')
  svgText(p,t?x+15:x-15,y-2,name,t?'start':'end','#953d25',20)
 }
 let pts=Array.from({length:161},(_,i)=>axis(i/160))
 svg(p,'polyline',{points:roundPts(pts),fill:'none',stroke:'#176960','stroke-width':4,'stroke-linecap':'round'})
 for(let [t,c] of [[0,'#913b20'],[1,'#913b20'],[stream.tPeak,'#137466']]){
  let [x,y]=axis(t);svg(p,'circle',{cx:x,cy:y,r:5,fill:c})
 }
 let [m,n]=axis(stream.tPeak);svgText(p,clip(m,140,700),n-17,(stream.tPeak>=.999?'终点高 ':'最高处 ')+stream.peak.toFixed(2),'middle','#155c55',18)
 pointSide=svg(p,'circle',{r:7,stroke:'#a03724',fill:'#fff8e6','stroke-width':3})
 svgText(p,420,286,'水平 '+d.toFixed(2)+' 格')
 jetAt(+$('flight').value/1000)
}
function jetAt(t){
 const q=sample(stream,t)
 for(let [node,[x,y]]of [[pointPlan,fp(q)],[pointSide,axis(t)]]){node.setAttribute('cx',x);node.setAttribute('cy',y)}
 txt('point','Y '+q[1].toFixed(2))
}
function stopPulse(){if(ticker)cancelAnimationFrame(ticker);ticker=0;txt('pulse','沿水束走')}
$('flight').oninput=()=>{stopPulse();jetAt(+$('flight').value/1000)}
$('pulse').onclick=()=>{if(ticker)return stopPulse()
 const start=performance.now();txt('pulse','暂停')
 function frame(r){const t=clip((r-start)/5200,0,1);$('flight').value=t*1000;jetAt(t)
  if(t<1&&tab==='jets')ticker=requestAnimationFrame(frame);else stopPulse()}
 ticker=requestAnimationFrame(frame)
}
wire('sourceGroup',g=>jetPick(g))
$('jetPhoto').onclick=()=>openPhoto(jetGroup<2?'rack':jetGroup===2?'west':'jaw')
$('jetModel').onclick=()=>{pick(jetGroup<2?1:2,jetGroup<2?0:stream.seq+1+(jetGroup===3?5:0),true);openTo('pool')}
const papers=[
 ['样式房地样',['context','paper','plan','three']],
 ['铜版',['plate','bronzes','wall','pier']],
 ['石鱼旧影',['old','sill','pair','tail','lip']],
 ['遗址',['broken','front']]
]
const notes={
 context:['图七十三把远瀛观前的平台、两翼石墙和水法一并画出。图的年代未定，研究者倾向早期。外墙与池心之间的相对位置可参考，不能由此断定咸丰末的每一处做法。','plate'],
 paper:['池面内的小矩形是座位。图下另列侧形，帮助判断鹿、犬和两端卷尾兽的姿势。这组侧形不另计入池中数量。','height'],
 plan:['池中心一个长框，两翼各六个略斜的短框。北缘能辨连续七处弧口，南缘起伏较缓。点「对地样」可看原图墨心与存档座位。','height'],
 three:['图四十八采用另一种简略画法，池中只见三座。不能仅凭这处省笔，就断定其余十座已经撤去。两张地样在这里并存备考。','height'],
 plate:['第十五幅由南望北。近处两塔向外收分，中景的狮口、叠水与铜鹿前后重合。远瀛观在龛冠后方。单一游戏视角难以同时复现版画每一段透视。','plate'],
 bronzes:['池外侧用树遮去一部分兽身，近处可辨坐、伏、跃几种轮廓。十犬向中鹿喷水，鹿角喷水向外。两端长颈兽不纳入十犬之数。','wings'],
 wall:['由上至下看分瓣花冠、两侧卷纹、狮口与弧形叠水盘。池底水管的位置、材质和压力没有逐段恢复。','cas'],
 pier:['塔身逐级收小。文字记塔身十三级，每池有八大管、八十小管。塔顶弧水照铜版表现，小喷分两圈配置。开口尺寸和喷高经推拟。','fan'],
 old:['资料 571 所载 1927 年旧影。右下侧的圈注为原书标示，可辨池后石沿上的一尾石鱼。面向北方观看，画面右边是东。','eastfish'],
 sill:['旧照局部能看出鱼腹落在石沿、鱼头探出。墙脚的石鱼与鹿犬池两端的卷尾长颈兽分处两层，不重复计数。','eastfish'],
 pair:['此照可核两件石鱼同时存在。资料 571 记长 126、宽 93、高 50 厘米。原照两鱼的陈列间距不能用作池岸上的间距。','westfish'],
 tail:['一尾见背，另一尾露出盘绕的尾部。复原时以外接尺寸定长宽高，保留卷尾间的孔隙。石面鳞线依照片概括。','scale'],
 lip:['两尾石鱼在 2007 年回归后的照片。可见双眼、外卷口边和背后卷饰。只做暗口，未据此添加第三组喷水。','eastfish'],
 broken:['从斜侧看遗存，拱墙与远处石柱彼此分开。未把断裂处的高度用作原龛收头的高度。','cas'],
 front:['从南侧看，后方的残柱高过拱肩。结合铜版区分前景泉壁与远瀛观。遗址现状仅作相对位置参照。','wall']
}
let sheet='context'
function goPaper(key){showPaper(key);openTo('archive')}
function showPaper(key){
 sheet=key;let u=H.refs.find(x=>x.key===key),g=papers.findIndex(o=>o[1].includes(key))
 as('books',g);txt('recordTitle',papers[g][0]+' · '+u.title)
 txt('bookTag','资料 '+u.book+'　/　文件页 '+u.page);txt('paperTitle',u.title);txt('paperText',notes[key][0])
 txt('bookName',({3:'《深藏记忆遗产中的圆明园 · 样式房图档研究（四）》',200:'《西洋楼透视图铜版画》',571:'《谁收藏了圆明园》'})[u.book])
 $('record').src=plate(key);$('record').alt=u.title;txt('recordCaption','原图 '+u.sourceSizes.join(' × ')+' 像素　取框 '+u.rect.join('，'))
 $('paperList').replaceChildren()
 for(const k of papers[g][1]){
  let b=button($('paperList'),null,()=>showPaper(k)),r=H.refs.find(q=>q.key===k),pic=newEl(b,'img')
  pic.src=plate(k);pic.alt='';newEl(b,'span',r.title);on(b,k===key)
 }
 $('recordPhoto').onclick=()=>openPhoto(notes[key][1])
}
for(const [label,keys]of papers)button($('books'),label,()=>showPaper(keys[0]))
$('examine').onclick=$('larger').onclick=()=>big(plate(sheet),$('paperTitle').textContent)
let road=0,rev=false,station=0,march=0
function stations(){let a=H.trail.routes[road].look;return rev?[...a].reverse():a}
function stopWalk(){clearInterval(march);march=0;txt('runWalk','自动步行');on($('runWalk'),false)}
function walk(r=road,k=station,manual=true){
 if(manual)stopWalk()
 road=r;let path=H.trail.routes[r],cameras=stations();station=clip(k,0,cameras.length-1);let cam=cameras[station],i=cam.i
 let which=rev?1:0,eye=cam.eye,aim=rev?cam.reverseAim:cam.aim
 let name=cam.label||((station===0?'起步':station===cameras.length-1?'到达':'沿岸')+' · '+(rev?path.steps-i:i)+' 步')
 let p=$('trailLine'),cols=list('#roads button')
 p.replaceChildren();on(cols[0],!r);on(cols[1],r);on(cols[2],rev)
 txt('walkTitle',path.name);txt('tips',path.tips[which])
 txt('roadTag',(rev?'回程':'去程')+'　'+pad(station+1)+' / '+cameras.length+'　·　第 '+(rev?path.steps-i:i)+' 步')
 txt('roadWhere',name)
 txt('roadNote',cam.spot?C.stations.find(s=>s.key===cam.spot).note:path.note)
 txt('roadFoot','脚位 '+vec(path.path[i])+'　·　全程 '+path.steps+' 步')
 const command='/function ywalk:go/'+(path.code+which)
 txt('walkCmd',command);$('goWalk').onclick=()=>copy(command)
 const pic=root+'路线/'+(rev?cam.reverse:cam.key)+'.webp'
 $('roadImage').src=pic;$('roadImage').alt=name;$('seeFoot').onclick=()=>big(pic,name)
 $('trail').max=cameras.length-1;$('trail').value=station
 $('prev').disabled=!station;$('next').disabled=station===cameras.length-1
 const [x0,z0]=H.trail.grid
 const co=([x,y,z])=>[x+.5-x0,z+.5-z0]
 let walkLine=path.path.map(co);if(rev)walkLine.reverse()
 let passed=rev?path.path.length-i:i+1
 for(const [con,stroke,width]of [[walkLine,'#fff6df',1.48],[walkLine,'#125b75',.98],[walkLine.slice(0,passed),'#b33721',.9]]){
  svg(p,'polyline',{points:roundPts(con),fill:'none',stroke,'stroke-width':width,'stroke-linejoin':'round','stroke-linecap':'round'})
 }
 for(let j=9;j<walkLine.length;j+=14){
  const [x,y]=walkLine[j],[X,Y]=walkLine[j-1]
  svg(p,'path',{d:'M-1 -1.1 L.55 0 L-1 1.1',fill:'none',stroke:'#fcf9d2','stroke-width':.44,transform:'translate('+x+' '+y+') rotate('+Math.atan2(y-Y,x-X)/DEG+')'})
 }
 $('trailStops').replaceChildren()
 cameras.forEach((v,j)=>{
  let [cx,cy]=co(path.path[v.i])
  svg(p,'circle',{cx,cy,r:v.spot?.99:.72,stroke:'#fff6ec',fill:j<=station?'#ad351d':'#105969','stroke-width':.33})
  if(v.spot)on(button($('trailStops'),v.label,()=>walk(r,j)),j===station)
 })
 let cx=eye[0]-x0,cy=eye[2]-z0,ang=Math.atan2(aim[2]-eye[2],aim[0]-eye[0])
 let arrow=svg(p,'g',{transform:'translate('+cx+' '+cy+') rotate('+ang/DEG+')'})
 svg(arrow,'path',{d:'M0 0L9 -4A10 10 0 0 1 9 4Z',fill:'#ffda79',opacity:'.76',stroke:'#fff6e7','stroke-width':.33})
 svg(arrow,'path',{d:'M5 0L-2 -2 0 0 -2 2Z',fill:'#921f12',stroke:'#fff','stroke-width':.62})
 svg(p,'circle',{cx,cy,r:1.3,fill:'#a12a1a',stroke:'#fff','stroke-width':.36})
}
$('trailLine').onclick=e=>{
 let b=$('trailLine').getBoundingClientRect(),[x0,z0,w,h]=H.trail.grid
 let x=(e.clientX-b.left)*w/b.width+x0,z=(e.clientY-b.top)*h/b.height+z0
 let d=stations().map(c=>Math.hypot(c.eye[0]-x,c.eye[2]-z));walk(road,d.indexOf(Math.min(...d)))
}
wire('roads',n=>{if(n===2){rev=!rev;walk(road,stations().length-1-station)}else walk(n,0)})
$('prev').onclick=()=>walk(road,station-1);$('next').onclick=()=>walk(road,station+1)
$('trail').oninput=e=>walk(road,+e.target.value)
$('runWalk').onclick=()=>{
 if(march)return stopWalk()
 if(station===stations().length-1)walk(road,0)
 txt('runWalk','暂停步行');on($('runWalk'),true)
 march=setInterval(()=>{if(station<stations().length-1)walk(road,station+1,false)
  if(station===stations().length-1)stopWalk()},2600)
}
let photo=0,mode=0
function showPhoto(i=photo,m=mode){
 photo=(i+H.frames.length)%H.frames.length;mode=m
 const x=H.frames[photo],split=m===3
 txt('photoTag',pad(photo+1)+'　/　'+(x.actual?'游戏落脚点':'补充视角'));txt('galleryTitle',x.title);txt('caption',x.note)
 txt('photoCount','同一机位　·　'+pad(photo+1)+' / '+H.frames.length)
 txt('goPhoto',x.actual?'复制到访指令':'复制附近到访指令')
 let word='/function yhunt:at/'+x.cmd;txt('photoCmd',word);$('goPhoto').onclick=()=>copy(word)
 $('photo').src=album(x.key,['java','plain','eve','java'][m]);$('photo').alt=x.title
 for(const n of ['splitLayer','rule','dragBar'])$(n).hidden=!split
 if(split){$('splitLayer').src=album(x.key,'plain');$('splitLayer').alt='同机位整格';wipe(+$('wipe').value)}
 $('fullPhoto').onclick=()=>big($('photo').src,x.title+' · '+['原版细件','总装整格','暮色','原版细件'][m]);txt('fullPhoto',split?'细件大图 ↗':'大图 ↗')
 as('versions',m);as('strip',photo)
}
function openPhoto(k){showPhoto(H.frames.findIndex(s=>s.key===k),0);openTo('gallery')}
function wipe(x){$('splitLayer').style.clipPath='inset(0 '+(100-x)+'% 0 0)';$('rule').style.left=x+'%';$('wipe').value=x}
$('wipe').oninput=e=>wipe(+e.target.value)
$('photos').onpointerdown=e=>{if(mode===3){$('photos').setPointerCapture(e.pointerId);$('photos').onpointermove(e)}}
$('photos').onpointermove=e=>{if(mode===3&&$('photos').hasPointerCapture(e.pointerId)){
 let r=$('photos').getBoundingClientRect();wipe(clip((e.clientX-r.left)/r.width*100,0,100))
}}
wire('versions',n=>showPhoto(photo,n))
$('after').onclick=()=>showPhoto(photo+1);$('before').onclick=()=>showPhoto(photo-1)
H.frames.forEach((x,j)=>{
 let b=button($('strip'),null,()=>showPhoto(j)),n=newEl(b,'img')
 b.title=x.title;n.src=album(x.key,'tiny');n.alt=x.title;newEl(b,'span',pad(j+1))
})
engine();pick(0);seatView();jetPick(0);showPaper('context');walk(0,0);showPhoto(15,0);panelReady=true;selectTab(location.hash.slice(1))
window.addEventListener('load',()=>{if(location.hash)requestAnimationFrame(()=>window.scrollTo(0,0))},{once:true})
document.documentElement.dataset.hunt='ready'
