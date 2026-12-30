const $=id=>document.getElementById(id),viewer=$('view'),ctx=viewer.getContext('2d'),camera=boatTurntable(ship);
const planImage=$('source').getAttribute('href');
const controls={},meta={
 '-1':['合看','三篷小舟','东首西艄。前踏把人引入舱底，窄窗在前，宽窗在后。沿花栏向艄端看，三段拱顶在檐口相接。'],
 '-2':['方块底模','落脚的地方','只看有格位的方块。船体、舱柱、踏步和舵首都在这里。这一层也保留在 Archivox 总装中。'],
 '-3':['展示细件','叠放的细部','Java 版的方块展示实体在船上补出弧篷、花栏、舷线、提手与舵柄。它们不产生碰撞。'],
 '-4':['揭篷','前后两道踏步','隐去顶篷和上部横木。沿船身中线可以走通，前后踏相对。朝船尾看，横盖板分在通道两侧。'],
 '-5':['剖看','沿中线看入舱底','移开近侧整列构件及顶篷，保留过中线的整块木板。留意下沉一格的舱底和露板的高差。'],
 0:['三道浅拱','三道浅拱','短篷对着船头。三道弧线各用六段直弦衔接，浅色衬板封住篷下空隙。图面可见起拱，覆材与接缝取意。'],
 1:['檐与柱','檐与柱脚','连续横木压住舱柱。两端檐出略长，柱下另加矮座。层次取侧样轮廓，漆面和细部做法推定。'],
 2:['舷窗花栏','窗下的交叉花栏','两侧各三组窗，花栏以斜材交叉，窄扇下分三格，两道宽扇下各分四格。金色交点为艺术处理。'],
 3:['舷口','收头与起艄','从船腰向两端看，舷缘逐步收窄。船艄抬得比船首高，借细长的斜木接到船尾。'],
 4:['盖板','六处带提手的盖板','一块在前踏外，舱后两道横盖与三块小盖相接。中线留给后踏，横盖两侧分开制作。盖下用途待考。'],
 5:['中舵','艄端的横柄','由水下向上看，舵叶上缘起伏，接到船艄正中的立柱。柄伸向船头，铜箍和手柄末端为推拟。']
};
const paths=[['侧样',0,0],['前望',-56,14],['艄后',115,27],['俯看',0,90],['船底',-23,-20]];
let state={yaw:-21,tilt:18,mode:-1,zoom:1,offsetX:0,offsetY:0},queued=false,cheap=false,resetTimer=0;
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
function button(parent,label,fn){
 const b=document.createElement('button');b.textContent=label;b.type='button';b.onclick=fn;$(parent).append(b);return b;
}
function press(b,flag){b.setAttribute('aria-pressed',String(!!flag))}
const buttons=[];
function draw(){
 queued=false;
 const rect=viewer.getBoundingClientRect();
 const scale=(cheap?.68:Math.min(1.75,window.devicePixelRatio||1)),W=clamp(Math.round(rect.width*scale),220,2600),H=clamp(Math.round(rect.height*scale),140,1500);
 const pic=camera({...state,W,H,quick:cheap});
 if(viewer.width!==W)viewer.width=W;if(viewer.height!==H)viewer.height=H;
 ctx.putImageData(new ImageData(pic.rgba,W,H),0,0);$('still').style.display='none';
 const rot=Math.round((state.yaw%360+540)%360-180);
 $('bearing').textContent='转角 '+rot+'°　仰角 '+Math.round(state.tilt)+'°';
 $('extent').textContent=state.zoom.toFixed(2)+' ×';
 buttons.forEach((b,i)=>press(b,Math.abs(paths[i][1]-rot)<.5&&Math.abs(paths[i][2]-state.tilt)<.5));
}
function redraw(fast=false){
 cheap=fast;
 if(fast){clearTimeout(resetTimer);resetTimer=setTimeout(()=>redraw(),145)}
 if(!queued){queued=true;requestAnimationFrame(draw)}
}
function focusBoat(yaw,tilt) {Object.assign(state,{yaw,tilt,zoom:1,offsetX:0,offsetY:0});redraw()}
function modeBoat(id) {
 state.mode=id;
 const [,title,desc]=meta[id];
 $('part').textContent=title;$('caption').textContent=desc;$('kind').textContent=id>=0?'细部　0'+(id+1):'存档回读';
 const a=ship.info.baseCells+' 个方块',b=ship.info.displays+' 个细件';
 $('totals').textContent=id>=0?ship.pieces.filter(p=>p[0]===id).length+' 个展示实体':id===-2?a:id===-3?b:id===-1?a+'　'+b:'按整件拆开　可转动观察';
 for(const [k,e] of Object.entries(controls))press(e,+k===id);
 if(id===-4||id===4)focusBoat(0,id===4?70:63);
 else if(id===-5)focusBoat(0,16);
 else if(id===2||id===0)focusBoat(-10,14);
 else focusBoat(-21,18);
}
for(const id of [-1,-2,-3,-4,-5,0,1,2,3,4,5])controls[id]=button(id<0?'modes':'parts',meta[id][0],()=>modeBoat(id));
paths.forEach(([l,y,t])=>buttons.push(button('angles',l,()=>focusBoat(y,t))));
function enlarge(factor){state.zoom=clamp(state.zoom*factor,.55,5);redraw(true)}
$('smaller').onclick=()=>enlarge(1/1.25);$('larger').onclick=()=>enlarge(1.25);$('home').onclick=()=>modeBoat(-1);
const fingers=new Map();
function pinch(){const [[x,y],[X,Y]]=[...fingers.values()];return Math.max(1,Math.hypot(x-X,y-Y))}
viewer.addEventListener('pointerdown',e=>{viewer.setPointerCapture(e.pointerId);fingers.set(e.pointerId,[e.clientX,e.clientY])});
viewer.addEventListener('pointermove',e=>{
 if(!fingers.has(e.pointerId))return;
 const [u,v]=fingers.get(e.pointerId),dx=e.clientX-u,dy=e.clientY-v;
 const gap=fingers.size===2?pinch():0;
 fingers.set(e.pointerId,[e.clientX,e.clientY]);
 if(gap)enlarge(pinch()/gap);
 if(e.shiftKey||e.buttons===4||gap){
   const b=viewer.getBoundingClientRect(),f=gap?.5:1;
   state.offsetX=clamp(state.offsetX+f*dx/b.width,-2.3,2.3);
   state.offsetY=clamp(state.offsetY+f*dy/b.height,-2.3,2.3);
 }else{state.yaw-=.38*dx;state.tilt=clamp(state.tilt+.38*dy,-90,90)}
 redraw(true)
});
for(const ev of ['pointerup','pointercancel','lostpointercapture'])viewer.addEventListener(ev,e=>{fingers.delete(e.pointerId);redraw()});
viewer.addEventListener('wheel',e=>{e.preventDefault();enlarge(Math.exp(-clamp(e.deltaY,-125,125)*.0016))},{passive:false});
viewer.addEventListener('keydown',e=>{
 if(e.key==='ArrowRight')state.yaw+=7;
 else if(e.key==='ArrowLeft')state.yaw-=7;
 else if(e.key==='ArrowUp')state.tilt=clamp(state.tilt+6,-90,90);
 else if(e.key==='ArrowDown')state.tilt=clamp(state.tilt-6,-90,90);
 else if(e.key==='0')modeBoat(-1);
 else if(['+','='].includes(e.key))enlarge(1.25);
 else if(e.key==='-')enlarge(.8);
 else return;
 e.preventDefault();redraw()
});
window.addEventListener('resize',()=>redraw());
if(typeof ResizeObserver!=='undefined')new ResizeObserver(()=>redraw()).observe($('picture'));
function copyJourney(id,n){$(id).onclick=async()=>{
 const command='/function ywalk:go/'+n;
 try{await navigator.clipboard.writeText(command);$('copy').textContent='已复制 '+command}
 catch{$('copy').textContent='请选中复制 '+command}
}}
copyJourney('bow',217);copyJourney('stern',218);
const survey=[
 ['船身',[163,1594],[1309,1612],'从船首外缘量到艄端，避开舵叶。两端连线略斜。模型长 22 格，图上的舵叶另伸出去近三格。'],
 ['船首',[173,1514],[173,1676],'题注“头宽四尺七寸”。量最靠近端板、上缘与下缘尚能分辨的一条剖线。折算 3.008 格，底模取三格。'],
 ['船尾',[1302,1525],[1302,1703],'题注“尾宽五尺四寸”。取尾板以内、近外缘的两处墨线。折算 3.456 格，三格平板之外再加两道竖起的舷板。'],
 ['船腰',[758,1466],[758,1727],'在后舱两道隔线上方量两舷的外缘，约合五格。艇身向两头收窄。'],
 ['舱长',[456,1544],[857,1544],'由前柱量到后围。柱心之间在模型中取八格，柱身与檐出另外计入。'],
 ['舱宽',[560,1506],[560,1683],'舱宽约三格有余。底模取三格，舷窗、柱脚、檐边在外侧细做。'],
 ['后盖板',[953,1599],[1161,1603],'后方三块小盖顺船身排列。图上首块仅见一只提手，其余两块各一对。模型把三盖收在两道舷木之间。'],
 ['侧窗',[405,1105],[837,1105],'侧样中柱间宽度不一，短窗靠船首。此处暂借同页平面图的比例估读，不能认定两图尺度完全相同。',1],
 ['舵叶',[1284,1243],[1448,1243],'侧样舵叶伸到艄外。模型用三格木底近似，细件在上方勾出水下舵缘。此数仅用于对照。',1]
];
const scaleHead=4.7*.64/162,scaleTail=5.4*.64/178,ratios=[(scaleHead+scaleTail)/2,scaleHead,scaleTail];
let ratioId=0,sel=0,pins=[],startPoint=null,side=false;
const hb=[],ub=[];
function attr(el,obj){for(let [a,b]of Object.entries(obj))el.setAttribute(a,String(b))}
function showDistance(){
 const [[x1,y1],[x2,y2]]=pins;
 const len=Math.hypot(x2-x1,y2-y1),v=ratios[ratioId]*len;
 for(const tag of ['halo','span'])attr($(tag),{x1,y1,x2,y2});
 attr($('pin0'),{cx:x1,cy:y1});attr($('pin1'),{cx:x2,cy:y2});
 $('spanname').textContent=(side?'侧样':'平面')+'　'+(sel<0?'自选两点':survey[sel][0]);
 $('readout').textContent=startPoint?'再点一处，完成量距':v.toFixed(2)+' 格　约 '+(v*.5).toFixed(2)+' 米';
 $('spanraw').textContent=len.toFixed(1)+' 像素　'+x1+' / '+y1+' 至 '+x2+' / '+y2;
 $('measureBox').textContent=sel<0?'按两点直线距离折算。端部墨线、纸张和扫描的偏斜都会影响读数。可切换首尺和尾尺查看两种结果。':survey[sel][3];
 hb.forEach((e,i)=>press(e,i===sel));ub.forEach((e,i)=>press(e,i===ratioId));
}
function pickMeasure(i){
 sel=i;startPoint=null;side=!!survey[i][4];pins=survey[i].slice(1,3);
 const y=side?965:1430;
 attr($('drawing'),{viewBox:'75 '+y+' 1425 345'});
 attr($('source'),{href:side?sideImage:planImage,y});
 if(i===1||i===2)ratioId=i;else ratioId=0;
 showDistance();
}
survey.forEach((row,i)=>hb.push(button('choices',row[0],()=>pickMeasure(i))));
['两尺均值','按首宽','按尾宽'].forEach((name,i)=>ub.push(button('units',name,()=>{ratioId=i;showDistance()})));
$('drawing').addEventListener('click',e=>{
 const box=$('drawing').getBoundingClientRect(),pt=[75+Math.round(1425*(e.clientX-box.left)/box.width),(side?965:1430)+Math.round(345*(e.clientY-box.top)/box.height)];
 sel=-1;
 if(!startPoint){startPoint=pt;pins=[pt,pt]}
 else{pins=[startPoint,pt];startPoint=null}
 showDistance();
});
modeBoat(-1);pickMeasure(0);
