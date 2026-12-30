/* 离线导览。模型由本版 Java 存档压缩包回读。 */
'use strict'
const $=id=>document.getElementById(id),all=(sel,n=document)=>Array.from(n.querySelectorAll(sel))
const D=window.basinData,folder='谐奇趣/',clamp=(n,l,h)=>Math.max(l,Math.min(n,h)),turn=Math.PI/180
let toastTimer=0,tab='model'
const create=(tag,p,msg,c)=>{let e=document.createElement(tag);if(msg!=null)e.textContent=msg;if(c)e.className=c;if(p)p.append(e);return e}
const el=(tag,parent,attrs={},msg)=>{let e=document.createElementNS('http://www.w3.org/2000/svg',tag);for(let k in attrs)e.setAttribute(k,attrs[k]);if(msg!=null)e.textContent=msg;parent.append(e);return e}
const set=(k,t)=>$(k).textContent=t
const btn=(p,label,f)=>{let b=create('button',p,label);b.type='button';b.onclick=f;return b}
const active=(b,k)=>{b.classList.toggle('active',!!k);b.setAttribute('aria-pressed',k?'true':'false')}
function sel(root,j){all('button',$(root)).forEach((b,k)=>active(b,j===k))}
function hook(root,fn){all('button',$(root)).forEach((b,i)=>b.onclick=()=>fn(i))}
function notify(t){set('toast',t);clearTimeout(toastTimer);toastTimer=setTimeout(()=>set('toast',''),3000)}
async function copy(cmd,b){
 let ok=false
 try{if(navigator.clipboard){await navigator.clipboard.writeText(cmd);ok=true}}catch(e){}
 if(!ok){let t=create('textarea',document.querySelector('dialog[open]')||document.body);t.value=cmd;t.style.cssText='position:fixed;top:1px;left:1px;opacity:0';t.select();try{ok=document.execCommand('copy')}catch(e){}t.remove()}
 if(!ok){window.prompt('选中复制指令',cmd);return}
 if($('game').open){let c=b.querySelector('span'),orig=c.textContent;c.textContent='已复制';setTimeout(()=>c.textContent=orig,1300)}
 else notify('已复制　'+cmd)
}
for(const b of all('[data-cmd]'))b.onclick=()=>copy(b.dataset.cmd,b)
for(let [name,cmd]of [['两池总目','ymy:xie'],['正看石鱼','yxie:at/fish'],['北池三盘','yxie:at/inner'],['南池试喷','yxie:s/play'],['北池试喷','yxie:n/play'],['西岸上楼','ywalk:go/977'],['阶下穿门','ywalk:go/979']]){
 let b=btn($('quickCmd'),'',()=>copy('/function '+cmd,b))
 create('span',b,name);create('code',b,'/function '+cmd)
}
$('openGame').onclick=()=>$('game').showModal()
for(let k of ['zoom','game'])$(k).onclick=e=>{if(e.target===$(k)||e.target.closest('button.close'))$(k).close()}
function enlarge(src,label){$('large').src=src;$('large').alt=label;set('bigLabel',label);$('zoom').showModal()}
const spec={
 south:{
  h:'翻尾向天',over:'南池　/　黄褐色细石',desc:'鱼身向北伸去，尾尖绕回背上，口却朝天。先转到正面望进鱼口，再从侧面看胸鳍如何接到腹线。尺寸据资料 571 文件页 24。',stats:[['长',165],['下腹宽',90],['高',87],['口宽',42]],
  poses:[['近照方向',94,10,[0,.89,-1.17],2.56,4.05],['迎面',0,14,[0,.85,-.74],2.65,2.61],['鱼口',28,56,[0,1.39,-.09],1.31,1.57],['背鳞',91,62,[0,.9,-1.196],2.98,3.94],['卷尾',124,9,[0,1.023,-1.88],1.92,2.41],['看主喷',10,14,[0,11.41,1.49],28.4,32.]],
  groups:[0,1,2,3,4,5,6,7,8,9,10],wet:[9,10],base:[26],top:23.7,limit:3.1,
  hints:['外包络按长、下腹宽、高三项缩合。宽度取下腹连近侧鳍的最宽处。','口宽按外沿解释。环唇围出中孔，口内深度和衔接方式为推拟。','近照中眼下有三道起伏，曲线在鳃尖处向上收。','原图可辨圆眼和绕眼的眉线。远照过亮，未拿它定眼位。','鱼背的斜列大鳞从鳃后延到尾根，排数和间距为读图近似。','近侧鳍的起点可见，底缘被水遮住。另一面按可见一面推补。','尾柄向背部旋回，尾内侧留一道可见的暗缝。','尾部细鳞随曲面收小。没有记录可核每片鳞的数量。','几道刻线穿过下颌和鱼腹。石材色差只用来让凹凸可辨。','文献对喷高说法有别。模型从鱼口升至约十一米。','沿用总装的两道回落线。飞行轨迹按重力抛物线推拟。']
 },
 north:{
  h:'三盘叠水',over:'北池　/　四鱼、四塔与顶花',desc:'沿池边数一圈。十二根望柱在四个方向留出入口，四鱼在下盘外缘，小塔则在中盘。四点五米暂作净水面直径，若原书指外径，砌体会多出一米。',stats:[['铜鱼',4],['小塔',4],['望柱',12],['垂花',8]],
  poses:[['铜版方向',180,12,[0,5.07,0],15.,19.5],['四瓣池',149,29,[0,3.95,0],14.8,20.2],['四鱼',203,3,[0,4.54,0],2.94,4.16],['中盘',215,20,[0,6.056,0],1.78,2.5],['顶花',110,9,[0,7.0,0],1.98,2.18],['望柱',212,9,[-5,1.21,-6.5],2.88,4.06],['俯看',180,89,[0,2.55,0],18.34,18.34]],
  groups:[11,12,13,14,15,16,17,18,19,20,21,22,23,24,25],wet:[19,20,21],base:[26,27,28],top:11.116,limit:7.95,
  hints:['托柱石座位于水池正中。立面外露宽度参照铜版，背面按四向收合。','叠叶从石脚卷出，向上承住下盘。叶脉和石色取意。','最宽一层，盘底两道线脚之间夹着齿形浅纹。','四鱼按轴向外仰口。两侧和近鱼据画，背后数量由文字补证。','尾卷向中柱一边。鳃线、鳞尖和胸鳍只取大致形状。','卷托从下盘向内弯，盘身向外展开，托起四座小塔。','铜版画出四塔。本版按四角等距布置，前后塔在正投影下几乎重叠。','卷叶、短颈上方是最小的覆盘，顶花向上敞开。','四鱼水弧向外落在四轴。水线以抛物线连接鱼口和落点。','四束水掠过冠盘外沿，塔心已经为避开盘沿稍向外放。','上升和回落的四缕水仅表现画里的水柱。具体喷头数量未见实测。','方肩之间出四圆瓣，砌体外另有细线脚。','近处池腰可见卷草，石面转折和细纹为推补。','每段三根望柱，中间一根在转角处。四个主方向均为开口。','近处能够看清栏杆之间的下垂花饰，背后按四面旋转补齐。']
 }
}
const mesh=D.scene.mesh
let state={},paint,backend='形体',water=false,glow=false,isolate=false,support=false,show=-1,which=0,angleStart=0,spin=false,stageReq=0,drag=false
const timer=()=>performance.now()/1000
function engine(){
 let el=$('objectView')
 function fallback(){if(backend==='软件投影')return
  const c=el.cloneNode(false);el.replaceWith(c);el=c
  try{paint=basinSoft(el,mesh);backend='软件投影';gestures(el)}catch(e){backend='预绘图';paint=null;el.hidden=true;$('still').hidden=false}
  queue()
 }
 try{if(location.search.includes('software'))throw Error();paint=basinGL(el,mesh,fallback);backend='WebGL 2';gestures(el)}catch(e){fallback()}
}
function resize(){if(!state.key)return
 const el=$('port');state.span=state.zoom*Math.max(state.v,state.h*el.clientHeight/Math.max(1,el.clientWidth))
}
function queue(){
 if(!stageReq&&tab==='model')stageReq=requestAnimationFrame(draw)
}
function draw(){
 stageReq=0;if(tab!=='model'||document.hidden||!state.key)return
 if(spin){let t=timer()-angleStart;state.angle=state.prev+Math.min(t/16,1)*Math.PI*2;if(t>=16)turnOn(false)}
 state.flow=glow?timer():-1
 resize()
 if(paint){paint(state,drag||spin)}else {let q=folder+'图册/'+(state.key==='south'?'body':'noble')+'-java.webp';if($('still').getAttribute('src')!==q)$('still').src=q}
 let unit=state.span<2?0.25:state.span<4?.5:state.span<10?1:state.span<24?2:4
 while($('port').clientHeight*unit/state.span>$('port').clientWidth*.32)unit/=2
 $('ruler').style.width=$('port').clientHeight*unit/state.span+'px'
 set('scaleInfo',unit>=2?(unit/2)+' 米':+(unit*50).toFixed(2)+' 厘米')
 set('ang',Math.round((state.angle/turn%360+360)%360)%360+'°　'+Math.round(state.pitch/turn)+'°')
 set('engine',backend+'　·　'+Math.round(state.span*50)/100+' 米高视野')
 if(glow||spin)queue()
}
function turnOn(k){spin=k;angleStart=timer();state.prev=state.angle;active($('rotate'),spin);set('rotate',spin?'停下':'转一周');queue()}
function magnify(n){state.zoom=clamp(state.zoom*n,.18,6);queue()}
function gestures(c){
 const down=new Map()
 let span=0
 const distance=()=>{let v=[...down.values()];return Math.hypot(v[0].x-v[1].x,v[0].y-v[1].y)}
 c.onpointerdown=e=>{if(e.button!==0)return;e.preventDefault();c.focus({preventScroll:true});turnOn(false);drag=true;c.setPointerCapture(e.pointerId);down.set(e.pointerId,e);if(down.size===2)span=distance()}
 c.onpointermove=e=>{
  if(!down.has(e.pointerId))return
  let old=down.get(e.pointerId);down.set(e.pointerId,e)
  if(down.size===2){let d=distance();if(d>3&&span>3)magnify(span/d);span=d;return}
  state.angle-=(e.x-old.x)*.009
  state.pitch=clamp(state.pitch+(e.y-old.y)*.009,-1.56,1.56);queue()
 }
 c.onlostpointercapture=c.onpointercancel=c.onpointerup=e=>{down.delete(e.pointerId);drag=down.size>0;queue()}
 c.addEventListener('wheel',e=>{if(e.ctrlKey||c===document.activeElement){e.preventDefault();magnify(Math.exp(clamp(e.deltaY,-150,150)*.002))}},{passive:false})
 c.ondblclick=()=>pose(which)
 c.onkeydown=e=>{
  if(!['ArrowDown','ArrowUp','ArrowLeft','ArrowRight','+','-','='].includes(e.key))return
  e.preventDefault();turnOn(false)
  if(e.key==='ArrowDown')state.pitch-=.09
  if(e.key==='ArrowUp')state.pitch+=.09
  if(e.key==='ArrowLeft')state.angle-=.14
  if(e.key==='ArrowRight')state.angle+=.14
  if('+-='.includes(e.key))magnify(e.key==='-'?1.2:1/1.2)
  state.pitch=clamp(state.pitch,-1.56,1.56);queue()
 }
}
function layers(){
 const S=spec[state.key],M=mesh[state.key]
 let ids=[]
 if(isolate&&show>=0)ids=[show]
 else ids=S.groups.filter(j=>water||!S.wet.includes(j)).concat(support?S.base:[])
 state.mask=ids.reduce((a,i)=>a|(1<<i),0)
 const count=ids.reduce((a,j)=>a+(M.counts[j]||0),0)
 set('counts',count.toLocaleString('zh-CN')+' 件')
 state.lit=isolate?-1:show
 active($('wet'),water);active($('base'),support);active($('flow'),glow)
 active($('isolate'),isolate);$('isolate').disabled=show<0
 set('wet',water?'收起水束':'显水束');set('flow',glow?'停水花':'看水花')
 set('base',support?'隐底座':'显底座');set('isolate',isolate?'看全件':'单看此件')
 sel('parts',show<0?0:1+S.groups.indexOf(show))
 let pct=+$('cut').value
 state.maxY=pct===100?100:pct/100*(water?S.top:S.limit)
 set('height',pct===100?'全部':(state.maxY*.5).toFixed(2)+' 米')
 set('partText',show>=0?S.hints[S.groups.indexOf(show)]:(state.key==='south'?'下腹宽取含胸鳍的最大外包。按件挑出纹饰，转到背侧核对哪些地方是镜像补全。':'点一组细件高亮。转到斜上方看四座塔，收起水束可见三层承盘之间的连接。'))
 set('footprint','此池共 '+(M.n-S.base.reduce((s,i)=>s+M.counts[i],0)).toLocaleString('zh-CN')+' 件 · 另附砌体与底座')
 queue()
}
function pose(i){
 const S=spec[state.key],s=S.poses[i]
 which=i;turnOn(false)
 Object.assign(state,{angle:s[1]*turn,pitch:s[2]*turn,focus:s[3],v:s[4],h:s[5],zoom:1,light:(s[1]+39)*turn})
 if(state.key==='south'){water=i===5;support=false;state.centerY=water?10:.85;state.lightRadius=water?19:3.18}
 else{state.centerY=3.7;state.lightRadius=i===0||i===1||i>=5?11.1:5.3;water=i===0||i===1;support=i===0||i===1||i>=5}
 isolate=glow=false;show=-1;$('cut').value=100
 sel('snap',i);layers()
}
function piece(j){
 if(j===show)j=-1
 if(j>=0&&spec[state.key].wet.includes(j)){water=true;if(state.key==='south'&&which!==5)pose(5)}
 show=j
 if(j<0)isolate=false
 layers()
}
function basin(key){
 state={key,dark:false,detail:.74}
 const S=spec[key]
 $('stage').dataset.key=key;$('stage').dataset.dark='false';sel('pondTabs',key==='south'?0:1)
 active($('night'),false);set('workName',S.h);set('over',S.over);set('desc',S.desc)
 for(let k of ['snap','parts','numbers'])$(k).replaceChildren()
 for(let [name,n] of S.stats){let s=create('div',$('numbers')),v=create('strong',s,n);if(key==='south')create('small',v,'厘米');s.append(name)}
 S.poses.forEach((v,i)=>btn($('snap'),v[0],()=>pose(i)))
 btn($('parts'),'全看',()=>piece(-1))
 S.groups.forEach(n=>btn($('parts'),D.scene.labels[n],()=>piece(n)))
 pose(0)
}
hook('pondTabs',i=>basin(i?'north':'south'))
$('cut').oninput=layers
$('reset').onclick=()=>basin(state.key)
$('rotate').onclick=()=>turnOn(!spin)
$('closer').onclick=()=>magnify(.81);$('farther').onclick=()=>magnify(1.23)
$('isolate').onclick=()=>{isolate=!isolate;layers()}
$('night').onclick=()=>{state.dark=!state.dark;active($('night'),state.dark);$('stage').dataset.dark=state.dark;queue()}
$('wet').onclick=()=>{isolate=false;water=!water;if(!water){glow=false;if(spec[state.key].wet.includes(show))show=-1}layers()}
$('flow').onclick=()=>{if(state.key==='south'&&!glow&&which!==5)pose(5);glow=!glow;if(glow){water=true;isolate=false;show=-1}layers()}
$('base').onclick=()=>{isolate=false;support=!support;layers()}
$('checkImage').onclick=()=>align(state.key==='south'?0:2)

function slide(e){
 return clamp((e.clientX-e.currentTarget.getBoundingClientRect().left)/Math.max(1,e.currentTarget.clientWidth),0,1)
}
function scrub(node,fn){
 let held=-1
 node.addEventListener('pointerdown',e=>{if(e.button!==0||!fn(slide(e),e))return;held=e.pointerId;node.setPointerCapture(held)})
 node.addEventListener('pointermove',e=>{if(e.pointerId===held)fn(slide(e),e)})
 node.addEventListener('lostpointercapture',()=>held=-1)
}
let refIdx=0,markIdx=-1,wipe=false,annot=false
function comparison(){
 const n=+$('opacity').value
 $('projection').style.opacity=wipe?1:n/100
 $('projection').style.clipPath=wipe?'inset(0 0 0 '+(100-n)+'%)':'none'
 $('divider').style.left=(100-n)+'%';$('divider').hidden=!wipe;active($('reveal'),wipe)
 set('alpha',n+'%');set('reveal',wipe?'叠在一起':'左右分看')
}
function marks(){
 const s=$('marks'),a=D.align[refIdx],r=a.w/198
 s.setAttribute('viewBox','0 0 '+a.w+' '+a.h);s.replaceChildren()
 active($('labels'),annot);set('labels',annot?'收起量点':'标出量点')
 sel('cal',markIdx)
 if(!annot)return
 if(a.outline?.length)el('polygon',s,{points:a.outline.map(t=>t.join(',')).join(' '),fill:'none',stroke:'#ffeca1','stroke-width':r*.5,'stroke-dasharray':r*1.5+' '+r})
 a.points.forEach((p,i)=>{
  const [x,y]=p.actual,[u,v]=p.found,hit=markIdx===i
  const g=el('g',s,{opacity:hit||markIdx<0?1:.48})
  el('line',g,{x1:x,y1:y,x2:u,y2:v,stroke:'#1e2629','stroke-width':r})
  el('circle',g,{cx:x,cy:y,r:r*1.27,stroke:'#352720',fill:'#fbdb70','stroke-width':.38*r})
  el('circle',g,{cx:u,cy:v,r:r*1.74,stroke:'#0b3537',fill:'none','stroke-width':.78*r})
  el('circle',g,{cx:u,cy:v,r:r*1.74,stroke:'#a4fff3',fill:'none','stroke-width':.48*r})
  if(hit){
   let width=r*4.5*(1+p.k.length),cx=clamp((x+u)/2,width/2+2,a.w-width/2-2),cy=y>13*r?Math.min(y,v)-7*r:Math.max(y,v)+7*r
   let label=el('g',g,{transform:'translate('+cx+' '+clamp(cy,r*4,a.h-4*r)+')'})
   el('rect',label,{x:-width/2,y:-3.48*r,width,height:r*6.55,fill:'#103939',rx:r})
   el('text',label,{x:0,y:r*1.38,fill:'#fff5d9','font-size':3.95*r,'text-anchor':'middle'},p.k)
  }
 })
}
$('opacity').oninput=comparison
$('reveal').onclick=()=>{wipe=!wipe;comparison()}
$('labels').onclick=()=>{annot=!annot;markIdx=-1;marks()}
scrub($('comparison'),(v,e)=>{
 if(e.type==='pointerdown'&&annot){
  let a=D.align[refIdx],h=$('comparison').getBoundingClientRect(),y=(e.clientY-h.top)/h.height*a.h
  let m=a.points.map(p=>Math.min(...[p.actual,p.found].map(([x,j])=>Math.hypot(x-a.w*v,j-y))))
  let best=Math.min(...m)
  if(best<Math.max(8/h.width,.021)*a.w){let i=m.indexOf(best);markIdx=i===markIdx?-1:i;marks();return false}
 }
 $('opacity').value=Math.round((wipe?1-v:v)*100);comparison();return true
})
function cap(o){return '资料 '+o.book+' · 文件页 '+o.page}
function align(i){
 refIdx=i;markIdx=-1
 const a=D.align[i],o=D.refs.find(o=>o.key===a.key)
 $('original').style.setProperty('--ratio',a.w+' / '+a.h)
 $('original').src=folder+'图证/'+a.key+'.webp';$('original').alt=a.title
 $('projection').src=folder+'图证/'+a.key+'-model.webp'
 set('alignment',a.title);set('srcCap',cap(o)+'　·　对照图 '+a.w+' × '+a.h+' 像素')
 sel('alignTabs',i)
 let iou=Number(a.silhouetteIoU)
 set('alignNote',i===2?'铜版画从北向南看，画面左边是东。按池沿的宽度、远近两边高差与画面中线确定视角。小塔的转向、上盘的高度仍有疑问。':'鱼身与照片手描轮廓的交并比为 '+(iou>1?iou:iou*100).toFixed(1)+'%。'+(i?'远处水面遮住了下腹。留意尾尖和卷尾外缘之间的空隙。':'从口心、鱼目定位。下唇、鳃、鳞片和回卷的尾梢可分别对照。'))
 const cal=$('cal');cal.replaceChildren()
 for(let [j,p]of a.points.entries()){
  let b=btn(cal,(p.control?'＊':'')+p.k,()=>{annot=true;markIdx=markIdx===j?-1:j;marks()})
  create('small',b,Number(p.distance).toFixed(1)+' px')
  b.title=(p.control?'定位参照':'对照')+'　原图 '+p.actual.join('，')+'　投影 '+p.found.join('，')
 }
 set('calNote','黄点在原图，青圈在投影。'+(a.outline?.length?'虚线描出照片上的轮廓。':'')+(a.points.some(o=>o.control)?'＊表示参与定位的点。':'')+'偏差按这幅图的像素计算，不能直接当作实物尺寸误差。')
 $('toMesh').onclick=()=>{basin(i===2?'north':'south');go('model')}
 $('evidence').querySelector('a[href="#paper"]').onclick=()=>paper(D.refs.indexOf(o))
 marks();comparison()
}
;['石鱼近照','石鱼远照','北池铜版'].forEach((n,i)=>btn($('alignTabs'),n,()=>align(i)))

const gloss={
 detail:['鱼眼和鳃盖','同一页的两张照片里，近影能分清眼眶、鳃盖和胸鳍，鱼唇围着出水孔。照中水面以下的轮廓不全。','长 165、下腹宽 90、高 87、口宽 42 厘米。下腹宽度暂计入两侧鳍，口宽按外沿解释。背面纹样与底部接合属推补。','far',0],
 far:['远影中的尾','远处见石鱼昂首、尾部弯回。照片拍的是迁放后的实物，水岸与水线都已变过。','用远影检查回卷的弧度。鱼身长宽与仰口沿用同件实物，原园池面另据图档。','detail',1],
 site:['南池的遗迹','这张照片记录遗址的存留情况。图上看不到的陈设不能据此断定从未存在。','把池岸与二层平面、乾隆铜版对读。原来的水位、池耳表面色彩和局部修补难以核定。','bank','floral'],
 south:['楼前全景','向北看正面。楼下两道弧廊翼展开，南池处在楼台和水岸之间，主喷显著高出前景。','南岸设临河栏视点。喷柱高度取一种工作状态，不能由铜版画反推出恒定的压力或流量。','north','court'],
 fishes:['南池众喷','中央的喷柱和两边的水弧可分开读。文字记载中的动物种类、方位和数量有出入，画中遮挡也多。','中央主喷与两侧弧线可分别拆看。小动物没有把各书所列数字相加，关于喷子全套配置仍存疑。','pipes','body'],
 north:['从北望楼','朝南时画面左方是东。中线由水盘、阶下门、楼身贯穿，两边阶梯夹住通门。','按这个方向安排北望台的反向取景，沿阶梯可以从正楼走到北池。栏柱细部另看局部。','arch','north-high'],
 bowl:['池沿定视角','铜版中的近沿低、后沿高，池口外缘出瓣。图上池宽与前后沿高差用于找视角，四周望柱另作对照。','资料 152 文件页 207 与资料 570 文件页 147 的尺寸口径未明。暂将约四米半理解成净水面，九格净宽之外另加砌岸。','spires',2],
 spires:['盘上四塔','文字可与铜版对读。下层置四鱼，其上有四座带喷口的小塔。正视图中前后物件相叠，不能唯一确定平面转角。','暂按四角对称安排。出水口与上盘唇缘间留缝，让四股水从盘外越过。塔体装饰和背面细节据对称补齐。','spout','stack'],
 spout:['花顶出水','从顶端到池口连续看，能分清顶喷与中盘旁出的细流。铜版中的阴影不代表石材或金属的颜色。','花顶主喷向上开散，四缕回落收于冠盘，余流沿盘边下落。水花的节奏为展示设计。','bowl','petal'],
 pipes:['地盘与红线','样 986 所示图上有红线。与同册样 985 及相邻文字互看，不能把每条线都认作某种管径和材质的实测水管。','保留南池原有接管位置。鱼口略偏主楼中线以东。管线的埋深和接头形制没有按此图定案。','fishes','floral'],
 bank:['南在上','图 64 把楼前的水池画在上方。与本页其他图对读时，先看正楼和南池的位置关系，再判断左右。','按楼身、水池、弧廊的相互位置控制构图。游线图统一用北朝上，与这张平面方向相反。','south','floral'],
 arch:['残门与台阶','约 1879 年的残迹照晚于劫火。门洞、阶梯和残存墙体可核对。散失的栏饰、上层木作须另寻证据。','下层回程从门下穿行，上层去程走楼梯。室内行走路线为本次安排。','north','arc'],
 late:['西段的年代','图 91 记录较晚时期的西洋楼西段，与乾隆铜版并非同一时相。看楼与院落的关系时需要保留这个差别。','用于复核晚期总体关系。没有足够证据把铜版所画水法认作 1860 年当天的实际开喷状态。','bank','landing']
}
let paperIdx=0
function sizePaper(full,x=.5,y=.5){
 let d=$('desk'),img=$('paperImg')
 d.classList.toggle('full',full)
 requestAnimationFrame(()=>{d.scrollLeft=full?img.offsetWidth*x-d.clientWidth/2:0;d.scrollTop=full?img.offsetHeight*y-d.clientHeight/2:0})
 set('paperScale',full?'再放大':'看大图')
}
function paper(i){
 paperIdx=(i+D.refs.length)%D.refs.length
 const o=D.refs[paperIdx],[n,note,effect,pair,to]=gloss[o.key]
 sel('paperItems',paperIdx)
 $('paperImg').src=folder+'图证/'+o.key+'.webp';$('paperImg').alt=o.title
 $('desk').style.setProperty('--natural',o.sizes[0]+'px')
 sizePaper(false)
 set('paperSize',o.sizes.join(' × ')+'　·　点图放大，拖动滚动条细看')
 set('paperN',(paperIdx+1)+' / '+D.refs.length);set('paperSource',cap(o));set('paperTitle',o.title)
 set('paperNote',note);set('paperEffect',effect)
 $('trace').replaceChildren()
 for(let t of [o.filename,'原图 '+o.sourceSizes.join(' × ')+' 像素，图像对象 '+o.image,'左上和右下边界 '+o.rect.join('，'),'卷册 SHA-256',o.filehash,'原始图像 SHA-256',o.rawhash])create(t.length===64?'code':'div',$('trace'),t)
 $('paperPair').onclick=()=>paper(D.refs.findIndex(t=>t.key===pair))
 $('paperLook').onclick=()=>{
  if(typeof to==='number'){align(to);go('evidence')}
  else{viewFilter('');viewFrame(D.frames.findIndex(t=>t.key===to),0);go('album')}
 }
}
D.refs.forEach((r,i)=>btn($('paperItems'),gloss[r.key][0],()=>paper(i)))
$('prevPaper').onclick=()=>paper(paperIdx-1);$('nextPaper').onclick=()=>paper(paperIdx+1)
$('paperImg').onclick=e=>{let d=e.currentTarget.getBoundingClientRect();sizePaper(!$('desk').classList.contains('full'),(e.clientX-d.left)/d.width,(e.clientY-d.top)/d.height)}
$('paperImg').onkeydown=e=>{if(e.key==='Enter')sizePaper(!$('desk').classList.contains('full'))}
$('paperReset').onclick=()=>sizePaper(false)
$('paperScale').onclick=()=>{if($('desk').classList.contains('full')){let k=$('desk'),w=$('paperImg').offsetWidth;let h=$('paperImg').offsetHeight;let x=(k.scrollLeft+k.clientWidth/2)/w,y=(k.scrollTop+k.clientHeight/2)/h;k.style.setProperty('--natural',Math.min(6500,w*1.6)+'px');sizePaper(true,x,y)}else sizePaper(true)}

const routes=D.trail.routes,grid=D.trail.grid
let ridge=0,back=false,progress=0,walkTimer=0,layer=0
const line=$('lineMap'),section=$('profile')
let seq=[],cams=[],nodes=[],tracks=[],routeHeight=[],topStep=0
function walkStop(){clearInterval(walkTimer);walkTimer=0;set('trailPlay','开始走');active($('trailPlay'),false)}
function walkStart(){
 if(walkTimer){walkStop();return}
 if(progress===topStep)walkTo(0)
 active($('trailPlay'),true);set('trailPlay','暂停')
 walkTimer=setInterval(()=>{if(progress<topStep)walkTo(progress+1);if(progress>=topStep)walkStop()},157)
}
function walkTo(i){
 progress=clamp(Math.round(i),0,topStep);$('track').value=progress
 let [x,y,z]=seq[progress]
 const level=layer?[0,0,82,72][layer]:(z<=744&&z>=684?(ridge&&y<71.5?72:82):0)
 let src=folder+'路线/plan'+level+'.webp'
 if($('pathMap').getAttribute('src')!==src)$('pathMap').src=src
 let code=routes[ridge].code+(back?1:0),closest=cams.reduce((a,b)=>Math.abs(progress-b.at)<Math.abs(progress-a.at)?b:a,cams[0])
 if($('walker').dataset.file!==closest.key){
  $('walker').src=folder+'路线/'+closest.key+'.webp';$('walker').dataset.file=closest.key
  $('walker').alt='第 '+closest.at+' 步的固定取景'
  sel('trailPlaces',cams.indexOf(closest))
 }
 set('shotCaption','定点图 '+closest.at+' 步　·　'+(level?'剖至 Y '+level:'完整屋面')+(back&&!closest.reversed?'　·　原线取景':''))
 set('stepInfo',progress+' / '+topStep+'　·　'+x+'　'+y+'　'+z)
 set('walkCmd','复制 /function ywalk:go/'+code)
 for(let j=0;j<2;j++){
  const [p,l]=tracks[j],[u,v]=nodes[j][progress]
  p.setAttribute('transform','translate('+u+' '+v+')')
  l.setAttribute('points',nodes[j].slice(0,progress+1).map(t=>t.join(',')).join(' '))
 }
 let start=routes[ridge].name
 set('titleWalk',(back?'反走 · ':'')+start)
}
function walkDraw(which=0,isBack=false,step=0){
 walkStop();ridge=which;back=isBack
 const r=routes[ridge]
 topStep=r.steps;seq=back?[...r.path].reverse():r.path
 cams=r.look.map(c=>({key:back&&c.reverse?c.reverse:c.key,at:back?r.steps-c.i:c.i,reversed:back&&!!c.reverse})).sort((a,b)=>a.at-b.at)
 $('track').max=topStep;$('trailPlaces').replaceChildren()
 let y0=Math.min(...seq.map(t=>t[1]))-1,y1=Math.max(...seq.map(t=>t[1]))+1
 nodes=[seq.map(([x,,z])=>[x+.5-grid[0],z+.5-grid[1]]),seq.map(([,y],i)=>[8+i*584/topStep,65-58*(y-y0)/Math.max(6,y1-y0)])]
 tracks=[]
 for(let j=0;j<2;j++){
  const pane=[line,section][j],s=j?2.4:1,path=nodes[j].map(p=>p.join(',')).join(' ')
  pane.replaceChildren()
  if(j)el('polygon',pane,{points:'8,72 '+path+' 592,72',fill:'#d2dfd6'})
  else el('polyline',pane,{points:path,stroke:'#392d26','stroke-width':1.8,'stroke-linecap':'round','stroke-linejoin':'round',fill:'none'})
  el('polyline',pane,{points:path,fill:'none',stroke:j?'#396962':'#fcdb90','stroke-width':s,'stroke-linecap':'round','stroke-linejoin':'round'})
  let l=el('polyline',pane,{fill:'none',stroke:j?'#bf5132':'#62ebd2','stroke-width':s,'stroke-linecap':'round','stroke-linejoin':'round'})
  cams.forEach(c=>{
   const [x,y]=nodes[j][c.at]
   el('circle',pane,{cx:x,cy:y,r:s*.89,fill:'#193f41',stroke:'#fff8e8','stroke-width':s*.36})
  })
  const p=el('g',pane,{})
  el('circle',p,{r:s*2.66,fill:'#bc4428',stroke:'#fff8e8','stroke-width':s*.68})
  el('circle',p,{r:s*.68,fill:'#fff8e8'})
  tracks.push([p,l])
 }
 for(let c of cams){
  let btnAt=btn($('trailPlaces'),c.at+'',()=>{walkStop();walkTo(c.at)})
  btnAt.title='去第 '+c.at+' 步';btnAt.setAttribute('aria-label',btnAt.title)
 }
 sel('trailTabs',ridge);sel('mapLayer',layer)
 active($('reverse'),back);set('reverse',back?'正向':'反向')
 let labels=back?['上层回南池','下层去北池']:['上层去北池','下层回南池']
 all('button',$('trailTabs')).forEach((b,k)=>b.textContent=labels[k])
 let tip=Array.isArray(r.tips)?r.tips[back?1:0]:''
 set('walkNote',(typeof tip==='string'?tip+'　':'')+(typeof r.note==='string'?r.note:''))
 walkTo(step)
}
scrub(section,v=>{walkStop();walkTo((v*600-8)*topStep/584);return true})
scrub(line,(v,e)=>{
 const r=line.getBoundingClientRect(),x=v*grid[2],y=(e.clientY-r.top)*grid[3]/r.height
 let k=0,d=Infinity
 nodes[0].forEach(([a,b],i)=>{let p=(a-x)**2+(b-y)**2;if(p<d){k=i;d=p}})
 walkStop();walkTo(k);return true
})
hook('trailTabs',i=>walkDraw(i,back))
hook('mapLayer',i=>{layer=i;sel('mapLayer',i);walkTo(progress)})
$('track').oninput=()=>{walkStop();walkTo(+$('track').value)}
$('trailPlay').onclick=walkStart
$('prevStep').onclick=()=>{walkStop();walkTo(progress-1)}
$('nextStep').onclick=()=>{walkStop();walkTo(progress+1)}
$('reverse').onclick=()=>walkDraw(ridge,!back,topStep-progress)
$('continue').onclick=()=>walkDraw(1-ridge,back)
$('walkCmd').onclick=()=>copy('/function ywalk:go/'+(routes[ridge].code+(back?1:0)),$('walkCmd'))
$('walker').onclick=()=>enlarge($('walker').src,$('walker').alt)

let sceneIdx=0,sceneMode=0,filter='',valid=[]
const keys=['','s','n','w'],abNames=['全部','南池','北池','楼与阶']
const addr=(f,m)=>folder+'图册/'+f.key+'-'+m+'.webp'
function viewFilter(which){
 filter=which;valid=[];sel('abTabs',keys.indexOf(which))
 $('thumbs').replaceChildren()
 D.frames.forEach((f,i)=>{
  if(which&&f.kind!==which)return
  valid.push(i)
  let b=btn($('thumbs'),'',()=>viewFrame(i))
  let im=create('img',b);im.src=addr(f,'tiny');im.alt='';b.append(f.title)
 })
 viewFrame(valid.includes(sceneIdx)?sceneIdx:valid[0])
}
function pair(){
 let pct=+$('pairPos').value
 $('plainPhoto').style.clipPath='inset(0 '+(100-pct)+'% 0 0)';$('curtain').style.left=pct+'%'
}
function viewFrame(i,m=sceneMode){
 const f=D.frames[i]
 sceneIdx=i;sceneMode=m
 if(!f)return
 sel('thumbs',valid.indexOf(i));sel('modes',m)
 let small=all('button',$('thumbs'))[valid.indexOf(i)]
 if(small){
  const b=small.getBoundingClientRect(),c=$('thumbs').getBoundingClientRect()
  if(b.top<c.top||b.bottom>c.bottom)$('thumbs').scrollTop+=b.top-c.top-1
 }
 const src=addr(f,['java','eve','plain','java'][m])
 $('viewImg').src=src;$('viewImg').alt=f.title
 $('gallery').classList.toggle('pair',m===3)
 for(let k of ['plainPhoto','curtain','pairPos'])$(k).hidden=m!==3
 if(m===3){$('plainPhoto').src=addr(f,'plain');pair()}
 set('sceneTitle',f.title)
 set('serial',String(valid.indexOf(i)+1).padStart(2,'0')+' / '+valid.length+'　·　'+(f.actual?'入园站位':'另设取景'))
 set('viewNote',f.note)
 set('lens',m===3?'左 · 整格  |  右 · Java':'视野角 '+f.fov+'°　·　'+f.eye.map(t=>+t.toFixed(2)).join('  '))
 $('lens').title='相机 '+f.eye.join('，')+'　朝向 '+f.aim.join('，')
 set('copyView',f.actual?'复制此处指令':'复制邻近站位')
 $('copyView').title='/function yxie:at/'+f.cmd
 $('copyView').onclick=()=>copy('/function yxie:at/'+f.cmd,$('copyView'))
 set('magnify',m===3?'放大 Java 版':'看大图');$('magnify').onclick=()=>enlarge(src,f.title)
}
function sceneStep(s){viewFrame(valid[(valid.indexOf(sceneIdx)+valid.length+s)%valid.length])}
hook('modes',i=>viewFrame(sceneIdx,i))
abNames.forEach((v,i)=>btn($('abTabs'),v,()=>viewFilter(keys[i])))
$('prevScene').onclick=()=>sceneStep(-1);$('nextScene').onclick=()=>sceneStep(1)
$('pairPos').oninput=pair
scrub($('gallery'),v=>{if(sceneMode!==3)return false;$('pairPos').value=Math.round(100*v);pair();return true})
$('gallery').onclick=()=>{if(sceneMode!==3)$('magnify').click()}
function go(k,sync=true){
 if(!all('main>.view').some(e=>e.id===k))k='model'
 for(let e of all('main>.view'))e.hidden=e.id!==k
 tab=k
 if(tab!=='model')turnOn(false)
 if(tab!=='trail')walkStop()
 for(let a of all('#tabs a')){
  let selected=a.hash==='#'+k
  a.classList.toggle('active',selected)
  if(selected)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')
 }
 if(sync&&location.hash!=='#'+k)try{history.pushState(null,'','#'+k)}catch(e){location.hash=k}
 window.scrollTo(0,0)
 if(tab==='model')queue()
}
for(let a of all('a[href^="#"]'))a.addEventListener('click',e=>{if(e.metaKey||e.altKey||e.shiftKey||e.ctrlKey)return;e.preventDefault();go(a.hash.slice(1))})
window.addEventListener('hashchange',()=>go(location.hash.slice(1),false))
window.addEventListener('keydown',e=>{
 if(e.defaultPrevented||e.altKey||e.ctrlKey||e.metaKey||e.shiftKey||document.querySelector('dialog[open]')||e.target.tagName==='INPUT')return
 if(!['ArrowLeft','ArrowRight'].includes(e.key))return
 const n=e.key==='ArrowLeft'?-1:1
 if(tab==='album')sceneStep(n)
 if(tab==='paper')paper(paperIdx+n)
 if(tab==='evidence')align((refIdx+3+n)%3)
 if(tab==='trail'){walkStop();walkTo(progress+n)}
})
window.addEventListener('resize',queue)
if('ResizeObserver'in window)new ResizeObserver(queue).observe($('port'))
document.addEventListener('visibilitychange',()=>{if(document.hidden){walkStop();turnOn(false)}else queue()})
engine()
basin('south')
align(0)
paper(0)
walkDraw()
viewFilter('')
go(location.hash.slice(1),false)
