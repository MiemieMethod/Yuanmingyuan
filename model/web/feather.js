(()=>{
'use strict';
const data=window.featherData,doc=document,$=id=>doc.getElementById(id),qs=(s,node=doc)=>[...node.querySelectorAll(s)];
const M=Math,C=M.cos,S=M.sin,D=M.PI/180,lim=(v,a,b)=>M.min(b,M.max(a,v)),pad=n=>String(n).padStart(2,'0');
const {rows,frames,palette}=data.model;
const themes=palette.map(([,v])=>v.match(/../g).map(x=>parseInt(x,16)));
function pose(angle){
 const f=((angle%360)+360)%360/15,j=M.floor(f),a=frames[j],b=frames[(j+1)%24],t=f-j;
 const o=new Float32Array(rows.length*14);
 let k=0,i=0;
 for(const r of rows){
   let x=r[2],y=r[3],z=r[4],u=r[8],v=r[9],w=r[10],l=r[11],h=r[5]*.5,d=r[6]*.5,g=r[7]*.5;
   if(r[12]){
     x=a[k]+t*(b[k]-a[k]);y=a[k+1]+t*(b[k+1]-a[k+1]);z=a[k+2]+t*(b[k+2]-a[k+2]);k+=3;
     let val=a[k]*b[k]+a[k+1]*b[k+1]+a[k+2]*b[k+2]+a[k+3]*b[k+3],flip=val<0?-1:1;
     let s=1-t,q=t;
     if(M.abs(val)<.9999){
       let theta=M.acos(val*flip),cs=1/S(theta);s=S((1-t)*theta)*cs;q=S(t*theta)*cs;
     }
     q*=flip;u=a[k]*s+b[k]*q;v=a[k+1]*s+b[k+1]*q;w=a[k+2]*s+b[k+2]*q;l=a[k+3]*s+b[k+3]*q;k+=4;
   }
   let norm=1/M.hypot(u,v,w,l);
   u*=norm;v*=norm;w*=norm;l*=norm;
   let t0=2*(v*g-w*d),t1=2*(w*h-u*g),t2=2*(u*d-v*h);
   o[i++]=x+h+l*t0+v*t2-w*t1;
   o[i++]=y+d+l*t1+w*t0-u*t2;
   o[i++]=z+g+l*t2+u*t1-v*t0;
   o[i++]=h;o[i++]=d;o[i++]=g;o[i++]=u;o[i++]=v;o[i++]=w;o[i++]=l;
   for(let col of themes[r[1]])o[i++]=col;
   o[i++]=r[0];
 }
 if(k!==a.length||i!==o.length)throw Error('活动件计数不符');
 return o;
}
const parts=[
 ['全器','溪上转黄羽','三块盖板上，十字座托住一架立扇。拨动下方转角，注意长杆回推时，左右双翼怎样从正面转成一条细边。','front','draft',1,-72,10,4.95,[0,1.7,0],-1,[['2.04','轴高 · 格'],['2.83','翼展 · 格'],['3.56','通高 · 格']]],
 ['曲拐','杆端的小孔','长杆端头套住偏离立轴的短销。杆向内送，短销带着上轴转动。这里把下架放大，方便追踪销与孔的关系。轴销垫片、偏心距和外端行程为推拟。','base','whole',3,-46,11,1.67,[-.17,.63,0],2,[['0.64','杆高 · 格'],['0.088','偏心距 · 格'],['3.02','杆长 · 格']]],
 ['双翼','一双翎毛扇','文字称翎羽染黄，扇面宽约五十八厘米。立面有放射骨线，两道弧束。模型据此分区着色，实际用了多少根羽毛，图上读不出来。','yellow','note',2,-88,3,2.56,[0,2.035,0],-1,[['58','扇宽 · 厘米'],['55','扇长 · 厘米'],['2.83','总展 · 格']]],
 ['旗枨','珠下垂饰与两旗','两根小旗杆立在横枨上，枨的两端略微上卷。顶端珠下另有垂饰。图中未注明旗色，也无法确定上枨是否随轴同转，这里取同转演示。','flag','draft',2,-70,8,1.54,[0,3.08,0],-1,[['2.83','枨高 · 格'],['3.56','珠顶 · 格'],['2','旗杆 · 根']]],
 ['俯看','从上面看十字座','从上方看十字形底座和横杆。移去旗枨、双扇与上层架，显出杆端绕轴的细小圆周。水下铜轮和连杆缺少剖面，留在图外。','frame','plan',3,-90,88,4.52,[-1.21,.58,0],-1,[['1.34','座宽 · 格'],['0.18','往复 · 格'],['3','盖板 · 块']]]
];
const state={angle:-72*D,pitch:10*D,angleFan:0,focus:[0,1.7,0],span:4.95,detail:.68,lit:-1,dark:false,light:-.77,slice:0,buf:pose(0)};
let mode='fan',part=0,scene=0,source=0,mag=1,compare=false,play=false,slow=false,start=0,total=0,raf,mouse=null,lastPos=-1;
let board=$('board'),renderer=null,pending=false;
function fallback(){
 const fresh=board.cloneNode(false);board.replaceWith(fresh);board=fresh;
 renderer=featherSoft(board);board.dataset.render='2d';redraw();
}
function init(){
 if(new URLSearchParams(location.search).has('flat'))return fallback();
 try{renderer=featherGL(board,fallback);board.dataset.render='webgl2'}
 catch(e){fallback()}
}
function redraw(){
 if(mode!=='fan'||!renderer||!$('window').clientWidth)return;
 let w=$('window').clientWidth,h=$('window').clientHeight,ratio=w/h;
 let top=part===4?3.08:part===2?3.24:part===3?1.55:part===1?1.76:3.53;
 state.span=compare?Math.max(4.47,3.3/ratio):Math.max(parts[part][8],top/ratio)/mag;
 let stamp=state.angleFan+state.slice*4096;
 if(stamp!==lastPos){
   let b=pose(state.angleFan);
   if(state.slice){
     const v=new Float32Array(b.length);let p=0;
     for(let i=0;i<b.length;i+=14){
       let kind=b[i+13],y=b[i+1];
       if((kind===1&&y<1.04)||kind===0||kind===2||kind===3){
         v.set(b.subarray(i,i+14),p);p+=14;
       }
     }
     b=v.subarray(0,p);
   }
   state.buf=b;lastPos=stamp;
 }
 try{renderer(state,play||mouse!==null)}catch(e){if(board.dataset.render==='2d')throw e;fallback();return}
 if(!compare)$('hint').textContent=innerWidth<600?'拖动转看':'拖动转看 · 滚轮缩放';
 let px=h/state.span;
 const r=px>w*.29?.25:px>w*.2?.5:1;
 $('ruler').querySelector('i').style.width=px*r+'px';
 $('ruler').querySelector('span').textContent=r===1?'一格约半米':r+' 格';
 $('handle').value=M.round(state.angleFan);$('deg').textContent=M.round(state.angleFan)+'°';
 if(compare){
   drawMeasure(w,h,px);
   let s=2.0352/800*px;
   let pic=$('tracing');
   pic.style.width=(pic.naturalWidth||1752)*s+'px';
   pic.style.left=w/2-894*s+'px';pic.style.top=h/2+state.focus[1]*px-1449*s+'px';
 }
}
function later(){if(!pending){pending=true;requestAnimationFrame(()=>{pending=false;redraw()})}}
function stop(){
 play=false;cancelAnimationFrame(raf);
 $('play').setAttribute('aria-pressed','false');$('play').textContent=total>0&&total<1440?'▶　继续':'▶　演四转';
}
function jump(a){
 if(compare)setCompare(false);
 stop();total=0;state.angleFan=a;$('play').textContent='▶　演四转';redraw();
}
function step(time){
 if(!play)return;
 total+=M.max(0,time-start)*(slow?.025:.1);
 start=time;
 if(total>=1440){total=0;stop();state.angleFan=0;redraw();return}
 state.angleFan=total%360;redraw();
 raf=requestAnimationFrame(step);
}
$('play').onclick=()=>{
 if(play){stop();redraw();return}
 if(compare)setCompare(false);
 if(!total)state.angleFan=0;
 play=true;start=performance.now();
 $('play').textContent='Ⅱ　暂停';$('play').setAttribute('aria-pressed','true');
 raf=requestAnimationFrame(step);
};
$('handle').oninput=e=>jump(Number(e.target.value));
qs('[data-angle]').forEach(b=>b.onclick=()=>jump(Number(b.dataset.angle)));
$('slow').onclick=()=>{slow=!slow;$('slow').setAttribute('aria-pressed',slow);$('slow').textContent=slow?'¼ 速':'慢放'};
function wipe(){
 let p=$('wipe').value+'%';$('compare').style.setProperty('--wipe',p);
 $('under').style.clipPath='inset(0 calc(100% - '+p+') 0 0)';
}
$('wipe').oninput=wipe;
$('tracing').onload=later;
function select(k,reset=false){
 part=k;
 if(compare&&location.hash==='#fan/match')history.replaceState(null,'','#fan');
 $('measurements').hidden=true;$('belt').hidden=false;$('instrument').classList.remove('measured');
 compare=false;$('compare').hidden=$('under').hidden=true;$('match').setAttribute('aria-pressed','false');
 $('match').textContent='叠原样';$('hint').textContent=innerWidth<600?'拖动转看':'拖动转看 · 滚轮缩放';
 if(reset){total=0;stop();state.angleFan=0}
 let a=parts[k];mag=1;
 Object.assign(state,{angle:a[6]*D,pitch:a[7]*D,focus:a[9].slice(),lit:a[10],slice:k===4?1:0});
 if(k===4)state.angle=0;
 setPart(a);
 qs('button',$('partList')).forEach((b,i)=>b.setAttribute('aria-pressed',i===k));
 redraw()
}
function setPart(a){
 $('partText').innerHTML='<h2>'+a[1]+'</h2><p>'+a[2]+'</p><div class="stats">'+a[11].map(([z,name])=>'<div><strong>'+z+'</strong><span>'+name+'</span></div>').join('')+'</div>';
 let pic=$('oneShot').querySelector('img');
 pic.src=uri(a[3]);pic.alt=data.shots.find(v=>v.key===a[3]).title;
 $('oneShot').onclick=()=>location.hash='visit/'+a[3];
 $('tele').onclick=()=>copy('/function yfan:look/'+a[5]);
 $('reading').onclick=()=>location.hash='paper/'+a[4];
}

let metric=0;
data.measures.forEach((a,i)=>buttonIn('measurements',a.key,()=>showMeasure(i)));
function showMeasure(i){
 metric=i;let v=data.measures[i];
 const f=x=>Math.abs(x)<.0005?'0':(Math.round((Math.abs(x)+1e-10)*1000)/1000*Math.sign(x)).toFixed(3);
 setPart(['量线',v.title,v.note,v.pic,v.ref,v.stand,0,0,0,[],0,[[f(v.units),'读图 · 格'],[f(v.size),'模型 · 格'],[(v.delta>0?'+':'')+f(v.delta),'差 · 格']]]);
 pressed('measurements',i);
 redraw()
}
function drawMeasure(w,h,px){
 const m=data.measures[metric],svg=$('caliper'),c=w/2,Y=h/2+1.777*px,p=px*2.0352/800;
 svg.setAttribute('viewBox','0 0 '+w+' '+h);
 function path(d,ink,dash=false){
   return '<path fill="none" stroke-width="'+(dash?'1':'1.65')+'" stroke="'+ink+'" d="'+d+'" '+(dash?'stroke-dasharray="4 3"':'')+'/>'
 }
 const col1='#8e3c27',col2='#075a4e',t=5;
 function rod(x,y,u,v,ink){
   return path('M'+x+' '+y+'L'+u+' '+v,ink)+[[x,y],[u,v]].map(([a,b])=>'<circle cx="'+a+'" cy="'+b+'" r="3" fill="'+ink+'" stroke="#fff9ea" stroke-width="1"/>').join('')
 }
 function vertical(z,s,ink){
    let a=c+z*px,top=Y-px*s,b=c+Math.sign(z)*px*.06;
    return path('M'+b+' '+top+'H'+a+'M'+b+' '+Y+'H'+a,ink,true)+rod(a,top,a,Y,ink)
 }
 function horizontal(x,u,y,v,ink){
   return path('M'+x+' '+y+'V'+v+'M'+u+' '+y+'V'+v,ink,true)+rod(x,v,u,v,ink)
 }
 if(m.way==='v'){
    const z=Math.min(1.584,w*.455/px);
    svg.innerHTML=vertical(-z,m.units,col1)+vertical(z,m.size,col2)
 }else{
    const [a,b,d]=m.xy,y=Y+(d-1449)*p,dz=m.size*px*.5,space=px*(metric===1?.72:metric===2?.28:.3);
    svg.innerHTML=horizontal(c+(a-894)*p,c+(b-894)*p,y,y-space,col1)+horizontal(c-dz,c+dz,y,y+space,col2)
 }
 $('calPx').textContent=m.px+' px'
}

function setCompare(v){
 if(!v)return select(part);
 select(0,true);compare=true;
 $('measurements').hidden=false;$('belt').hidden=true;$('instrument').classList.add('measured');
 Object.assign(state,{angle:-90*D,pitch:0,focus:[0,1.777,0],lit:-1});
 $('match').textContent='退出叠图';$('match').setAttribute('aria-pressed','true');
 $('compare').hidden=$('under').hidden=false;$('hint').textContent='拖分界线比对';
 $('wipe').value=48;wipe();
 showMeasure(metric);
 redraw()
}
$('match').onclick=()=>setCompare(!compare);
$('reset').onclick=()=>select(0,true);
function zoom(z){if(compare)select(0);mag=lim(mag*z,.64,3.9);redraw()}
$('plus').onclick=()=>zoom(1.25);$('minus').onclick=()=>zoom(.8);
$('window').addEventListener('wheel',e=>{if(compare||doc.activeElement!==board)return;e.preventDefault();zoom(e.deltaY>0?.92:1.08)},{passive:false});
$('window').addEventListener('pointerdown',e=>{
 if(e.target!==board||compare||e.button!==0)return;
 mouse=[e.clientX,e.clientY];board.setPointerCapture(e.pointerId);board.focus({preventScroll:true})
});
$('window').addEventListener('pointermove',e=>{
 if(!mouse)return;
 state.angle-=(e.clientX-mouse[0])*.01;state.pitch=lim(state.pitch+(e.clientY-mouse[1])*.009,-1.54,1.57);mouse=[e.clientX,e.clientY];later()
});
for(let name of ['pointerup','pointercancel','lostpointercapture'])$('window').addEventListener(name,()=>{if(mouse){mouse=null;later()}});
$('window').addEventListener('keydown',e=>{
 if(e.target!==board||compare)return;
 if(e.key===' '){e.preventDefault();$('play').click();return}
 if(!e.key.startsWith('Arrow'))return;
 e.preventDefault();
 state.angle+=e.key==='ArrowLeft'?.15:e.key==='ArrowRight'?-.15:0;
 state.pitch=lim(state.pitch+(e.key==='ArrowUp'?.13:e.key==='ArrowDown'?-.13:0),-1.54,1.57);later()
});

function uri(key){return '水木明瑟/'+key+'.webp'}
let toastTime;
async function copy(s){
 let target=$('commands').open?$('commands'):doc.body,ok=false;
 try{await navigator.clipboard.writeText(s);ok=true}catch(_){}
 if(!ok){
   const field=doc.createElement('textarea');field.value=s;
   field.style.cssText='position:fixed;top:0;left:0;opacity:.001';
   let before=doc.activeElement;
   target.append(field);field.focus();field.select();
   try{ok=doc.execCommand('copy')}catch(_){}
   field.remove();before?.focus({preventScroll:true})
 }
 if(!ok){prompt('请选中并复制以下游戏指令',s);return}
 clearTimeout(toastTime);
 const t=$('toast');target.append(t);t.textContent='已复制　'+s;t.hidden=false;
 toastTime=setTimeout(()=>{t.hidden=true},2300)
}
const commands=[
 ['水榭菜单','ymy:fan'],['明间望扇','yfan:look/1'],['双弧束翎','yfan:look/2'],
 ['低杆曲拐','yfan:look/3'],['板后看座','yfan:look/4'],['西座前','yfan:look/5'],
 ['演四转','yfan:play'],['停并回正','yfan:stop'],['由丰乐轩入榭','ywalk:go/685'],['由双峰回轩','ywalk:go/686']
];
for(const [label,code] of commands){
 let b=doc.createElement('button');
 b.innerHTML='<span>'+label+'</span><code>/function '+code+'</code><small>复制</small>';
 b.onclick=()=>copy('/function '+code);$('cmdList').append(b)
}
function openCommands(){stop();$('commands').showModal();$('commands').scrollTop=0}
$('game').onclick=openCommands;
for(let b of qs('[data-close]'))b.onclick=()=>b.closest('dialog').close();
for(let d of qs('dialog'))d.addEventListener('click',e=>{
 if(e.target!==d)return;
 const a=d.getBoundingClientRect();if(e.clientX<a.left||e.clientX>a.right||e.clientY<a.top||e.clientY>a.bottom)d.close()
});
function full(v){
 $('magnify').classList.toggle('full',v);
 $('actual').textContent=v?'适应窗口':'原大';
 let wrap=$('magnify');wrap.scrollTo((wrap.scrollWidth-wrap.clientWidth)/2,0)
}
function expand(){
 if(mode==='fan')return;
 let a=mode==='paper'?data.refs[source]:data.shots[scene],im=$('magnify').firstElementChild;
 $('zoomTitle').textContent=im.alt=a.label||a.title;im.src=uri(a.key);
 if(!$('zoom').open)$('zoom').showModal();
 full(false)
}
$('actual').onclick=$('magnify').firstElementChild.onclick=()=>full(!$('magnify').classList.contains('full'));
for(let b of qs('.zoomPic'))b.onclick=expand;
function buttonIn(id,html,fn){
 let b=doc.createElement('button');b.innerHTML=html;b.onclick=fn;$(id).append(b);return b
}
parts.forEach((a,i)=>buttonIn('partList',a[0],()=>{if(location.hash==='#fan/match')history.replaceState(null,'','#fan');select(i)}));
data.shots.forEach((a,i)=>{
 const b=buttonIn('film','<img alt="" loading="lazy" src="'+uri(a.key)+'"><span>'+a.title+'</span>',()=>goto('visit/'+a.key));
 b.dataset.scene=i
});
data.refs.forEach((a,i)=>buttonIn('refs','<span>'+pad(i+1)+'</span>'+a.short,()=>goto('paper/'+a.key)));
$('trip').textContent=data.walk.tips[0];
function pressed(id,j){qs('button',$(id)).forEach((b,k)=>b.setAttribute('aria-pressed',k===j))}
function enter(a){
 $('bigscene').src=uri(a.key);$('bigscene').alt=a.title;
 $('num').textContent=pad(scene+1)+' / '+data.shots.length;
 $('viewText').innerHTML='<small>存档取景　 /　'+pad(scene+1)+'</small><h2>'+a.title+'</h2><p>'+a.note+'</p>';
 $('controlsVisit').innerHTML='<a href="三园漫游.html#geo-'+a.geo+'">到图册　↗</a>';
 const b=buttonIn('controlsVisit',a.cmd.startsWith('ywalk')?'复制路线起点':'复制附近站位',()=>copy('/function '+a.cmd));b.className='primary';
 pressed('film',scene)
}
function page(a){
 $('bigpaper').src=uri(a.key);$('bigpaper').alt=a.label;
 $('pn').textContent=pad(source+1)+' / '+data.refs.length;
 $('page').innerHTML='<small>原件 '+String(a.ref).padStart(3,'0')+'　 /　PDF 第 '+a.p+' 页</small><h2>'+a.label+'</h2><p>'+a.body+'</p><p class="book">'+a.book+'</p>'+(a.key==='draft'||a.key==='whole'?'<a href="#fan/match">叠看立面　→</a>':'');
 pressed('refs',source)
}
let intro=$('subtitle').textContent;
function route(){
 let [tab,key]=location.hash.slice(1).split('/');
 if(!['fan','paper','visit'].includes(tab))tab='fan';
 let changed=mode!==tab;
 if(changed)stop();
 mode=tab;
 for(let a of qs('nav a')){
   let hit=a.hash==='#'+mode;
   if(hit)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');
   $(a.hash.slice(1)).hidden=!hit;
 }
 if(mode==='fan'){
   $('subtitle').textContent=intro;
   if(key==='match')setCompare(true);
   else if(changed&&compare)setCompare(false);
   later()
 }else if(mode==='visit'){
   $('subtitle').textContent='从丰乐轩入水榭，到溪东回看双峰。点图可放大。';
   if(key)scene=M.max(0,data.shots.findIndex(a=>a.key===key));
   enter(data.shots[scene])
 }else{
   $('subtitle').textContent='十幅节图可放大对读。页数依本地 PDF 文件顺序。';
   if(key)source=M.max(0,data.refs.findIndex(a=>a.key===key));
   page(data.refs[source])
 }
 if($('zoom').open){if(changed)$('zoom').close();else expand()}
 if(changed||(!key&&mode==='fan')||key==='match'||!$('zoom').open&&scrollY>170)scrollTo(0,0);
}
function goto(s){
 if(location.hash==='#'+s)route();else location.hash=s
}
function move(v){
 let list=mode==='visit'?data.shots:data.refs,n=list.length;
 goto(mode+'/'+list[((mode==='visit'?scene:source)+v+n)%n].key)
}
for(let b of qs('.next'))b.onclick=()=>move(1);
for(let b of qs('.prev'))b.onclick=()=>move(-1);
doc.addEventListener('keydown',e=>{
 if(e.ctrlKey||e.altKey||e.metaKey||$('commands').open||mode==='fan'||$('magnify').classList.contains('full')&&$('zoom').open)return;
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();move(e.key==='ArrowLeft'?-1:1)}
});
doc.addEventListener('visibilitychange',()=>{if(doc.hidden)stop()});
addEventListener('hashchange',route);
addEventListener('load',()=>{if(scrollY&&/^#(fan|paper|visit)$/.test(location.hash))scrollTo(0,0)});
init();select(0,true);route();
new ResizeObserver(later).observe($('window'));
})();
