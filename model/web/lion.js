/* 直接使用交付存档中各有向方块的实数位置和姿态。 */
(()=>{
'use strict';
const {mesh:M,cal:C,spots:S,shots,refs,walk:W}=window.lionData;
const $=s=>document.getElementById(s),all=s=>Array.from(document.querySelectorAll(s)),txt=(id,x)=>$(id).textContent=x;
const root='大宫门/',limit=(v,a,b)=>Math.max(a,Math.min(b,v)),rad=Math.PI/180;
function add(node,tag,cls='',value=''){
 let el=document.createElement(tag);el.className=cls;el.textContent=value;node.appendChild(el);return el
}
function svg(el,tag,attrs,caption){
 let q=document.createElementNS('http://www.w3.org/2000/svg',tag);for(const k in attrs)q.setAttribute(k,attrs[k]);
 if(caption!=null)q.textContent=caption;el.appendChild(q);return q
}
function set(el,state){
 el.classList.toggle('on',!!state);
 if(el.tagName==='BUTTON')el.setAttribute('aria-pressed',!!state);
 if(el.tagName==='A'){if(state)el.setAttribute('aria-current','page');else el.removeAttribute('aria-current')}
}
function select(id,i){Array.from($(id).children).forEach((el,j)=>set(el,i===j))}
function buttons(id,values,fn){$(id).replaceChildren();values.forEach((s,k)=>add($(id),'button','',s).onclick=()=>fn(k))}
function events(id,fn){Array.from($(id).children).forEach((q,k)=>q.onclick=()=>fn(k))}
let tab='',side=0,pose=0,layer=-1,solo=false,light=-.52,span=6.4,base=6.4,angle=0,pitch=0,focus=[0,2.58,0],speed=0,spin=0,last=0,viewFrame=0;
let canvas=$('model'),paint=null,soft=false,moving=0,holding=new Map(),drag=null;
const color=M.colors.map(([,s])=>[0,2,4].map(i=>Math.min(253,Math.round(parseInt(s.slice(i,i+2),16)*1.1))));
const models=[M.rows.filter(t=>!t[0]),M.rows.filter(t=>t[0])];
const elements=[
 ['座与垂毯',[0,1,2,3],'垂到西、南两面的三角毯和座沿卷纹见旧照。另两面按相同形制补配。'],
 ['身与尾',[4,5],'后腿收在腰下，尾梢顺后胯向下弯。尾部多被遮挡，依侧影续作。'],
 ['爪与肘',[6],'大狮一足着地，另一肘弯起。抬爪向中路，东西分配依同类陈设推定。'],
 ['项带垂铃',[7],'在颈后高处起带，收至前胸。垂铃有旧照可辨，牌饰数量与间距推定。'],
 ['鬃卷',[8],'从颊后排至颈间，鬃根与旋心逐层相接。旧照难见冠顶和背部，卷数未定。'],
 ['耳与头',[9],'两耳外挑，耳缘翻起。额、颊和颈项按正侧向照片合看。'],
 ['眉眼',[10],'眉弓压低，眼睑下缘向两侧偏转。眉际纹饰和光泽有艺术处理。'],
 ['口鼻与牙',[11],'按侧照调整开口与鼻翼。牙用铜色和深灰高光，不另设白牙。'],
 ['绣球',[12],'爪下圆球见旧照，球面横带与交织细节为推拟。'],
 ['幼狮',[13],'左爪下有一头小狮，仰卧姿势兼参照仿铸狮。五官、短尾和足趾推拟。']
];
const groups=M.groups.map((q,i)=>elements.findIndex(t=>t[1].includes(i)));
const common='乾隆二十八年，宫前改设烧古大铜狮一对。按资料 571 的尺度试作狮身，东西分配与背部细节推拟。';
const names=['侧看','正面','背后','抬爪','面部','座毯'];
function preparePose(p=0){
 pose=p;select('poses',pose);
 const s=side?1:-1;
 let ratio=Math.max(.48,canvas.clientWidth/Math.max(1,canvas.clientHeight));
 [angle,pitch,focus,base]=[
  [s*.96,.06,[0,2.54,0],Math.max(6.63,5.62/ratio)],
  [0,.03,[0,2.52,0],Math.max(6.57,3.65/ratio)],
  [s*2.87,.21,[0,2.49,0],Math.max(6.7,4.75/ratio)],
  [s*.39,.107,[s*.625,1.83,1.14],Math.max(1.97,2.29/ratio)],
  [s*.42,-.17,[0,4.15,.71],Math.max(2.83,2.5/ratio)],
  [s*1.16,.063,[0,.89,.1],Math.max(2.5,5.66/ratio)]
 ][p];
 if(p<3){focus[1]-=ratio<1.1?.15:.075;base*=ratio<1.1?1.056:1.02}
 span=base;light=s*.57; $('light').value=String(Math.round(light/rad));draw()
}
function fallback(){
 if(soft)return;
 soft=true;let c=canvas.cloneNode(false);canvas.replaceWith(c);canvas=c;controls();paint=featherSoft(canvas);queue()
}
let cache=new Map();
function draw(fast=false){
 if(tab!=='figure'||!canvas.clientWidth)return;
 if(!paint&&new URLSearchParams(location.search).get('projection')==='cpu')fallback();
 if(!paint){try{paint=featherGL(canvas,fallback)}catch{fallback()}}
 let id=side+'-'+(solo?layer:-1);
 if(!cache.has(id)){
  let buf=[];
  for(let r of models[side]){
   const part=groups[r[1]];
   if(solo&&part!==layer)continue;
   buf.push(...r.slice(3,13),...color[r[2]],part)
  }
  cache.set(id,new Float32Array(buf))
 }
 const buf=cache.get(id);
 try{paint({angle,pitch,focus,span,light,detail:.8,buf,lit:solo?-1:layer,dark:false,angleFan:id,slice:solo?layer:-1},fast)}
 catch(e){if(soft)throw e;fallback()}
 txt('turntext',['南','西南','西','西北','北','东北','东','东南'][((Math.round(-angle/(Math.PI/4))%8)+8)%8]+'望 · '+(Math.abs(pitch/rad)<1?'平视':(pitch>0?'俯视':'仰视')+Math.round(Math.abs(pitch/rad))+'°'));
 txt('modelCount',(buf.length/14).toLocaleString('en-US')+' 件 · '+(soft?'软件投影':'三维方块'))
}
function queue(){cancelAnimationFrame(viewFrame);viewFrame=requestAnimationFrame(()=>draw())}
function stop(){
 if(spin)cancelAnimationFrame(spin);spin=0;speed=0;txt('rotate','转看');$('rotate').setAttribute('aria-pressed','false')
}
function toggle(){
 if(spin){stop();draw();return}
 speed=.47;last=performance.now();txt('rotate','停转');$('rotate').setAttribute('aria-pressed','true');
 const tick=t=>{if(!speed)return;angle+=Math.min((t-last)*.001,.09)*speed;last=t;draw(true);spin=requestAnimationFrame(tick)};
 spin=requestAnimationFrame(tick)
}
function zoom(v){span=limit(span*v,.77,11.8);queue()}
function controls(){
 const start=()=>{
   let pts=[...holding.values()],a=pts[0],b=pts[1];
   drag=a?[a[0],a[1],angle,pitch,span,b?Math.max(6,Math.hypot(b[0]-a[0],b[1]-a[1])):0]:null
 };
 canvas.onpointerdown=e=>{
  if(e.button!==0)return;stop();canvas.setPointerCapture(e.pointerId);
  holding.set(e.pointerId,[e.clientX,e.clientY]);start()
 };
 canvas.onpointermove=e=>{
  if(!holding.has(e.pointerId)||!drag)return;
  holding.set(e.pointerId,[e.clientX,e.clientY]);
  let [x,y,a,t,z,d]=drag;
  if(d){let [u,v]=[...holding.values()];span=limit(z*d/Math.max(6,Math.hypot(u[0]-v[0],u[1]-v[1])),.77,11.8)}
  else{angle=a-(e.clientX-x)*.009;pitch=limit(t+(e.clientY-y)*.008,-1.5,1.5)}
  cancelAnimationFrame(viewFrame);viewFrame=requestAnimationFrame(()=>draw(true))
 };
 canvas.onlostpointercapture=canvas.onpointercancel=canvas.onpointerup=e=>{holding.delete(e.pointerId);start();queue()};
 canvas.onwheel=e=>{e.preventDefault();zoom(Math.exp(limit(e.deltaY,-160,160)*.00165))};
 canvas.onkeydown=e=>{
  if(!['ArrowLeft','ArrowRight','ArrowDown','ArrowUp','-','=','+','0'].includes(e.key))return;
  e.preventDefault();stop();if(e.key==='0')return reset();
  if(e.key==='ArrowLeft')angle-=.13;else if(e.key==='ArrowRight')angle+=.13;
  else if(e.key==='ArrowUp'||e.key==='ArrowDown')pitch=limit(pitch+(e.key==='ArrowUp'?.11:-.11),-1.5,1.5);
  else zoom(e.key==='-'?1.18:.85);queue()
 }
}
function mark(n,focusOn=true){
 layer=n;solo=false;
 Array.from($('layers').children).forEach(el=>set(el,Number(el.dataset.n)===n));
 $('isolate').disabled=n<0;txt('isolate','只看所选');$('isolate').setAttribute('aria-pressed','false');
 const k=n<0?0:models[side].filter(t=>groups[t[1]]===n).length;
 txt('detail',n===-1?common:k+' 件　'+elements[n][2]);
 if(focusOn)preparePose([5,2,3,0,2,4,4,4,3,3][n]||0);else queue()
}
function reset(){stop();mark(-1,false);preparePose()}
function setup(s){
 side=s;txt('engrave',s?'西座':'东座');select('choose',s);
 txt('desc',s?'左爪下是一头仰面的小狮。转到朝向御路的一侧，能看见它的前足、耳廓和卷尾。':'右爪压着绣球，左爪稳稳落地。从门内朝外看，西侧座毯的尖角垂在石座上方。');
 txt('lookup',s?'到西座前':'到东座前');$('lookup').onclick=()=>go(s?'west':'east');
 buttons('poses',names,i=>{stop();mark(-1,false);preparePose(i)});
 $('layers').replaceChildren();
 elements.forEach(([name],i)=>{if(i===(s?8:9))return;let b=add($('layers'),'button','',name);b.dataset.n=i;b.onclick=()=>{stop();mark(i===layer?-1:i)}});
 reset()
}
controls();$('rotate').onclick=toggle;$('plus').onclick=()=>zoom(.8);$('minus').onclick=()=>zoom(1.25);$('reset').onclick=reset;
$('light').oninput=e=>{light=Number(e.target.value)*rad;queue()};
let memory=null;
function framePart(){
 const u=[Infinity,Infinity,Infinity],v=[-Infinity,-Infinity,-Infinity];
 for(const r of models[side]){
  if(groups[r[1]]!==layer)continue;
  const [a,g,m,X,Y,Z,w,h,d,x,y,z,q]=r,center=[X,Y,Z];
  let ext=[w*Math.abs(1-2*(y*y+z*z))+h*Math.abs(2*(x*y-z*q))+d*Math.abs(2*(x*z+y*q)),
           w*Math.abs(2*(x*y+z*q))+h*Math.abs(1-2*(x*x+z*z))+d*Math.abs(2*(y*z-x*q)),
           w*Math.abs(2*(x*z-y*q))+h*Math.abs(2*(y*z+x*q))+d*Math.abs(1-2*(x*x+y*y))];
  for(let j=0;j<3;j++){u[j]=Math.min(u[j],center[j]-ext[j]);v[j]=Math.max(v[j],center[j]+ext[j])}
 }
 const [dx,dy,dz]=v.map((x,k)=>x-u[k]),ratio=Math.max(.35,canvas.clientWidth/canvas.clientHeight),
 w=dx*Math.abs(Math.cos(angle))+dz*Math.abs(Math.sin(angle)),
 h=dy*Math.abs(Math.cos(pitch))+(dx*Math.abs(Math.sin(angle))+dz*Math.abs(Math.cos(angle)))*Math.abs(Math.sin(pitch));
 focus=v.map((x,k)=>(x+u[k])*.5);
 span=Math.max(.79,1.16*w/ratio,1.32*h);
 focus[1]-=span*(ratio<=1.1?.033:.02);
}
$('isolate').onclick=()=>{
 if(layer<0)return;stop();solo=!solo;
 if(solo){memory=[focus,span];framePart()}else if(memory){[focus,span]=memory;memory=null}
 $('isolate').setAttribute('aria-pressed',solo);txt('isolate',solo?'显示全身':'只看所选');queue()
};
function big(on){
 canvas.parentElement.classList.toggle('enlarged',on);$('big').setAttribute('aria-pressed',on);txt('big',on?'×':'⛶');
 $('big').setAttribute('aria-label',on?'还原画布':'放大画布');queue()
}
$('big').onclick=()=>big(!canvas.parentElement.classList.contains('enlarged'));

let mode=0,marks=0,part=-1;
const cnCheck=['西毯尖','南毯尖','胸铃','绣球','抬爪','眼','耳','鼻端','下颌'];
function blend(){
 const s=+$('blend').value;const bar=mode===0;
 $('overlay').style.clipPath=bar?'inset(0 '+(100-s)+'% 0 0)':'none';
 $('overlay').style.opacity=mode===2?0:bar?1:s/100;
 $('cut').hidden=!bar;$('cut').style.left=s+'%';$('blend').disabled=mode===2;
 txt('rangeL',bar?'模型':'旧照');txt('rangeR',bar?'旧照':'模型')
}
function setmarks(v,n=-1){
 marks=v;part=n;select('marks',v);
 const q=$('points'),r=C.model,box=$('checks'),tr=C.trace;
 q.replaceChildren();box.replaceChildren();
 const circle=(x,y,c,radius=6)=>svg(q,'circle',{cx:x,cy:y,r:radius,stroke:'#fff1d7','stroke-width':2,fill:c});
 const line=(a,b,c,d,col,w)=>svg(q,'line',{x1:a,y1:b,x2:c,y2:d,stroke:col,'stroke-width':w});
 const pair=(x,y,u,v)=>{line(x,y,u,v,'#fff9c3',3);circle(x,y,'#ac3824',8);circle(u,v,'#046560',5)};
 let a,b;
 if(!v){
  a='沿斜侧看爪与毯尖';b='拖动竖线，看肩背、下颌和前足的轮廓。改用叠映可调透明度。模型保留原照背景，只覆盖铜座与狮身。'
 }else if(v===1){
  a='实装投影均方根误差 '+r.rms.toFixed(2)+' 像素';
  b='红点是原照四层座沿的十二个角及冠顶，绿点是模型投影。按 1036 × 1040 像素计，最大差 '+r.worst.toFixed(2)+' 像素。尺数仍有多解。';
  r.reference.forEach(([x,y],i)=>pair(x,y,...r.uv[i]))
 }else if(v===2){
  a='左右边缘平均相差 '+tr.absolute.toFixed(1)+' 像素';
  b='横取 21 行，共 42 处读数。红点是手取边缘，绿点是铜狮投影。最大相差 '+tr.worst+' 像素。这些测线参与了塑形，只描述这一视角。';
  tr.lines.forEach(([y,l,r,u,w])=>{line(l,y,r,y,'#f4eacf80',1.6);pair(l,y,u,y);pair(r,y,w,y)})
 }else{
  a='九处细部与旧照的距离';b='这些点未用于相机求解。点选下方部位，细圈示意照片读数有多难辨认。红为手读，绿为模型标记。距离按原图像素计。';
  C.checks.forEach(([key,x,y,r,u,w,d],i)=>{
   if(n<0||n===i){
    svg(q,'circle',{cx:x,cy:y,r:r,fill:'none',stroke:'#f7d698','stroke-width':2,'stroke-dasharray':'6 3'});
    pair(x,y,u,w)
   }
   let btn=add(box,'button','',cnCheck[i]);add(btn,'span','',d.toFixed(1));set(btn,i===n);
   btn.onclick=()=>setmarks(3,i===part?-1:i)
  })
 }
 $('result').replaceChildren();add($('result'),'b','',a);add($('result'),'span','',b)
}
events('modes',i=>{mode=i;select('modes',i);blend()});events('marks',i=>setmarks(i));$('blend').oninput=blend;
const stack=$('stack');
function slide(e){if(mode===2)return;let r=stack.getBoundingClientRect();$('blend').value=String(limit(Math.round(100*(e.clientX-r.left)/r.width),0,100));blend()}
stack.onpointerdown=e=>{if(e.button===0){stack.setPointerCapture(e.pointerId);slide(e)}};
stack.onpointermove=e=>{if(stack.hasPointerCapture(e.pointerId))slide(e)};
select('modes',0);blend();setmarks(0);
function measurements(){
 if($('measures').childElementCount)return;
 const cases=[
  ['狮身参照','196 × 111 × 159 厘米','资料 571 把排云门前的一对追溯至圆明园。书中未标明测量起讫，模型暂按狮身三向外包尺寸采用。','measure','571 · 64'],
  ['另一记载','243 × 176 × 227 厘米','资料 570 将这组数字写在宫前铜狮条下。与万寿山仿铸档极近，是否含座、是否指同一对，仍待核实。','pair','570 · 17'],
  ['东宫门仿铸档','243.2 × 176 × 227.2 厘米','乾隆四十七年万寿山仿铸。以一尺 32 厘米折算。书载今测连座 244 × 176.4 × 229.2 厘米，仅作比较。','weight','569 · 42']
 ];
 for(let [title,size,note,key,link]of cases){
  let box=add($('measures'),'div','measureline');add(box,'a','',link+' ↗').href='#source/'+key;
  add(box,'em','',title);add(box,'b','',size);add(box,'p','',note)
 }
 const P=$('dim');
 for(let j=0;j<2;j++){
  const x=j?477:163,unit=44,baseline=250;
  const iso=(cx,cy,dx,dy,label,vertical=false)=>{
    svg(P,'line',{x1:cx,y1:cy,x2:dx,y2:dy,stroke:'#957657','stroke-width':1.1});
    for(let [a,b]of [[cx,cy],[dx,dy]])svg(P,'line',{x1:a-4,y1:b+4,x2:a+4,y2:b-4,stroke:'#957657'});
    let mx=cx+(dx-cx)*.5,my=cy+(dy-cy)*.5;
    svg(P,'text',{x:mx,y:my-6,'text-anchor':'middle',fill:'#863b25','font-size':15,transform:vertical?'rotate(-90 '+mx+' '+my+')':''},label)
  };
  let paths=['',''];
  for(const row of models[0]){
   const [a,g,m,X,Y,Z,w,h,d,u,v,o,e]=row;
   const vec=[[1-2*(v*v+o*o),2*(u*v+o*e),2*(u*o-v*e)],[2*(u*v-o*e),1-2*(u*u+o*o),2*(v*o+u*e)],[2*(u*o+v*e),2*(v*o-u*e),1-2*(u*u+v*v)]];
   let points=[];
   for(let k=0;k<8;k++){
    let pt=[X,Y,Z];for(let t=0;t<3;t++)for(let l=0;l<3;l++)pt[t]+=vec[l][t]*[w,h,d][l]*((k>>l)&1?1:-1);
    points.push([x+pt[j*2]*unit,baseline-pt[1]*unit])
   }
   points.sort((a,b)=>a[0]-b[0]||a[1]-b[1]);
   function hull(list){let s=[];for(let a of list){while(s.length>1){let b=s.at(-1),c=s.at(-2);
     if((b[0]-c[0])*(a[1]-c[1])>(b[1]-c[1])*(a[0]-c[0])+1e-8)break;s.pop()}s.push(a)
    }s.pop();return s}
   let points2=[...hull(points),...hull(points.reverse())];
   paths[g<4?0:1]+='M'+points2.map(([x,y])=>x.toFixed(2)+' '+y.toFixed(2)).join('L')+'Z'
  }
  paths.forEach((d,i)=>svg(P,'path',{d,fill:i?'#394d43':'#a7784b'}));
  const m=j?1.59:1.11;
  iso(x-m*unit,11,x+m*unit,11,j?'159':'111');
  iso(x-104,baseline-5.17*unit,x-104,baseline-1.25*unit,'196',true);
  iso(x-104,baseline-1.25*unit,x-104,baseline,'62.5',true);
  const w=j?1.95:1.5;
  iso(x-w*unit,274,x+w*unit,274,j?'195':'150');
  svg(P,'text',{x,y:305,'text-anchor':'middle',fill:'#5f5848','font-size':16},j?'西侧 · 厘米':'正面 · 厘米')
 }
 const trials=[['本稿拟定铜座',C.model.rms],['套用第二组座底',C.trials[1].rms],['套用第二组通高',C.trials[2].rms]];
 for(let [title,v] of trials){
  let r=add($('trials'),'div','trial');add(r,'span','',title);add(r,'i').style.width=(v/33*100)+'%';add(r,'b','',v.toFixed(2)+' px')
 }
 txt('calnote','同一幅旧照、同样十三点，柱长表示投影均方根误差。先保留狮身高 196 厘米，第二次将座底改成 176 × 227 厘米。第三次再把通高定为 243 厘米，允许狮身高度改变。模型铜座依比例试配，石座另计。')
}

const mini=$('map'),plan=M.plan;
let dir=0,run=0,started=0,spot=0,pointer,path=W.path;
function drawmap(){
 if(pointer)return;
 const shape={x:(x)=>10*(x-plan.x)+5,y:(z)=>10*(z-plan.z)+5};
 const inks={c:'#7a3026',w:'#8d7056',p:'#d6c9b0',L:'#2d483e',s:'#74837c',t:'#b49c7b',r:'#ae9263',d:'#fffaf0',a:'#cbc1aa',g:'#e8dfc9',o:'#ced1bb'};
 mini.setAttribute('viewBox','0 0 '+plan.w*10+' '+plan.h*10);
 plan.lines.forEach((row,z)=>{
  let i=0;while(i<row.length){
   let k=i+1;while(row[k]===row[i])k++;
   svg(mini,'rect',{x:i*10,y:z*10,width:(k-i)*10,height:10,fill:inks[row[i]]});i=k
  }
 });
 for(let k=0;k<Math.max(plan.w,plan.h);k+=2){
  for(let i=0;i<2;i++)svg(mini,'line',{x1:i?k*10:0,y1:i?0:k*10,x2:i?k*10:plan.w*10,y2:i?plan.h*10:k*10,stroke:'#85592826'})
 }
 svg(mini,'polyline',{points:path.map(([x,,z])=>shape.x(x)+','+shape.y(z)).join(' '),fill:'none',stroke:'#9b4629','stroke-width':4.3,'stroke-linejoin':'round','stroke-linecap':'round'});
 for(let [x,z,title]of [[1296,2669,'大 宫 门'],[1280,2683,'西狮'],[1312,2683,'东狮'],[1296,2696,'御 路']]){
  svg(mini,'text',{x:shape.x(x),y:shape.y(z),'dominant-baseline':'middle','text-anchor':'middle','font-weight':'600','font-size':16,fill:'#433521','paint-order':'stroke',stroke:'#f8f0dc','stroke-width':4},title)
 }
 svg(mini,'path',{d:'M22 536 v8 h100 v-8',fill:'none',stroke:'#362d21','stroke-width':2});
 svg(mini,'text',{x:72,y:535,'font-size':13,'text-anchor':'middle',fill:'#4c4439'},'5 米');
 pointer=svg(mini,'g',{'pointer-events':'none'});
 svg(pointer,'circle',{r:15,fill:'#c9502844',stroke:'#a84224','stroke-width':2});
 svg(pointer,'circle',{r:6,fill:'#b44519',stroke:'white','stroke-width':1.5});
 S.forEach(([cmd,name,[x,,z]],j)=>{
  const dx=[-23,27,-29,-2,-24,-20,29,-24,29,-24][j],dy=[0,18,18,27,-23,-24,-16,-5,2,-9][j];
  const g=svg(mini,'g',{class:'station',transform:'translate('+shape.x(x)+' '+shape.y(z)+')',role:'button',tabindex:0,'aria-label':name});
  svg(g,'line',{x1:0,y1:0,x2:dx,y2:dy,stroke:'#0b5f59','stroke-width':1.5});
  svg(g,'circle',{r:3,fill:'#064c44'});
  svg(g,'circle',{cx:dx,cy:dy,r:13,fill:'#166c66',stroke:'#fff6dc','stroke-width':1.7});
  svg(g,'text',{x:dx,y:dy+.5,'text-anchor':'middle','dominant-baseline':'middle',fill:'white','font-size':14},j+1);
  svg(g,'title',{},name);
  g.onclick=()=>selectSpot(j);
  g.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();selectSpot(j)}}
 });
 txt('len','单程 '+W.steps+' 步');$('place').max=path.length-1;
 buttons('spots',S.map((r,j)=>(j+1)+' '+r[1]),selectSpot);
 selectSpot(0);turnroute(0)
}
function selectSpot(j){
 spot=j;select('spots',j);
 const [cmd,name,foot,aim,note]=S[j];
 const picture=shots.find(q=>q.key===cmd)||shots.find(q=>q.cmd===cmd);
 txt('spotname',name+'　·　'+foot.join(' '));txt('spotdesc',note);
 $('spotthumb').src=root+picture.key+'.webp';$('spotimage').onclick=()=>location.hash='gallery/'+picture.key;
 $('spotcmd').onclick=()=>go(cmd);
 mini.querySelectorAll('g.station').forEach((node,i)=>{
  node.lastElementChild.previousElementSibling.previousElementSibling.setAttribute('fill',i===j?'#ac3b1b':'#166c66');
  node.setAttribute('aria-pressed',j===i)
 })
}
function place(i){
 i=limit(Math.round(i),0,path.length-1);$('place').value=i;
 const [x,y,z]=path[dir?path.length-1-i:i];
 pointer.setAttribute('transform','translate('+((x-plan.x)*10+5)+' '+((z-plan.z)*10+5)+')');
 txt('step',i+' / '+(path.length-1));txt('location','脚位　X '+x+'　 Y '+y+'　 Z '+z)
}
function pause(){if(run)cancelAnimationFrame(run);run=0;txt('walkrun','走一遍')}
function turnroute(k){
 pause();dir=k;select('directions',dir);txt('instruction',W.tips[k]);place(0)
}
events('directions',turnroute);
$('walkrun').onclick=()=>{
 if(run)return pause();
 let f=+$('place').value;if(f>=path.length-1)f=0;
 started=performance.now()-f*97;txt('walkrun','暂停');
 const move=t=>{let i=Math.floor((t-started)/97);place(i);if(i>=path.length-1)return pause();run=requestAnimationFrame(move)};
 run=requestAnimationFrame(move)
};
$('place').oninput=e=>{pause();place(Number(e.target.value))};
$('routecmd').onclick=()=>go(dir?'walkback':'walkout');
const album=['宫门','狮身','细部','版本','原书图文'];
let albumId=-1,series=[],which=0,showing=null;
function openPhoto(r){location.hash=(r.ref?'source/':'gallery/')+r.key}
buttons('albums',album,i=>openPhoto(i===4?refs[0]:shots.find(s=>s.part===album[i])));
function gallery(source,key){
 let q=source?refs:shots;
 const row=q.find(t=>t.key===key)||q[0];
 const i=source?4:album.indexOf(row.part);
 if(i!==albumId){
  albumId=i;
  select('albums',i);series=source?refs:shots.filter(r=>r.part===album[i]);
  $('thumbs').replaceChildren();
  for(let r of series){
   let b=add($('thumbs'),'button');b.title=r.title;b.onclick=()=>openPhoto(r);
   let img=add(b,'img');img.src=root+r.key+(source?'.png':'.webp');img.alt='';add(b,'span','',r.title)
  }
 }
 which=series.indexOf(row);select('thumbs',which);
 let rail=$('thumbs'),q0=rail.children[which];
 rail.scrollLeft+=q0.getBoundingClientRect().left-rail.getBoundingClientRect().left+q0.clientWidth/2-rail.clientWidth/2;
 txt('page',album[i]+'　'+(which+1)+' / '+series.length);txt('caption',row.title);txt('note',row.note);
 txt('origin',source?row.book+' · 资料 '+row.ref+'，文件页 '+row.page+'。取自本地画册。':
   '模型观察图　机位 '+row.cam[0].map(v=>Math.round(v*10)/10).join('，')+'。'+(row.key==='archivox'?'按总装方块记录绘制。':'游戏指令落在附近可站立处。'));
 const c=$('crossref');
 let target=source?(row.key==='weight'||row.key==='measure'?'measure':row.key==='plan'||row.key==='late'?'walk':'compare'):row.key==='archivox'?'gallery/portrait':'source/'+({portrait:'relic',female:'site',cub:'analogy',bell:'relic',sky:'late',road:'road',review:'entry',gate:'plan',head:'relic',mane:'relic',near:'relic'}[row.key]||'pair');
 c.href='#'+target;c.textContent=target==='measure'?'查尺数　→':target==='walk'?'走月台　→':target==='compare'?'与旧照叠看　→':target.startsWith('gallery')?'看细作　→':'看原图　→';
 $('photocmd').onclick=()=>go(row.cmd||'pair');
 $('photo').src=root+row.key+(source?'.png':'.webp');$('photo').alt=row.title;showing=row;
 if($('zoom').open)zoomPhoto()
}
function shift(s){openPhoto(series[(which+s+series.length)%series.length])}
$('prev').onclick=()=>shift(-1);$('next').onclick=()=>shift(1);
function zoomPhoto(){
 $('large').src=$('photo').src;$('large').alt=showing.title;
 if(!$('zoom').open)$('zoom').showModal();natural(false)
}
function natural(on){
 $('zoom').classList.toggle('natural',on);txt('native',on?'适应窗口':'原尺寸');
 const el=$('large').parentElement;requestAnimationFrame(()=>{el.scrollTop=0;el.scrollLeft=(el.scrollWidth-el.clientWidth)*.5})
}
$('enlarge').onclick=zoomPhoto;
$('large').onclick=$('native').onclick=()=>natural(!$('zoom').classList.contains('natural'));

function go(cmd){
 const q=S.find(s=>s[0]===cmd),walk=cmd==='walkout'||cmd==='walkback';
 txt('where',q?q[1]:walk?'步道 426 · '+(cmd==='walkout'?'西进东出':'东进西出'):'大宫门双狮');
 txt('reason',q?q[4]:walk?W.note:'置身门前，分十处查看双狮、铺地与门道。各处均按实际方块核过落脚面。');
 $('codes').replaceChildren();
 let rows=[];
 if(q)rows.push(['落脚于　'+q[2].join('  '),'ylion:'+cmd]);
 if(walk)rows.push(['由起点步行','ywalk:go/'+(cmd==='walkout'?851:852)]);
 rows.push(['打开双狮总目','ymy:lion'],['查宫台与铜狮的依据','ymy:geo/r0002']);
 if(!q&&!walk)rows.push(['从西狮开始走完整条路','ywalk:go/851']);
 for(let [title,key]of rows){
  add($('codes'),'small','',title);let div=add($('codes'),'div','code'),inp=add(div,'input');inp.value='/function '+key;inp.readOnly=true;inp.setAttribute('aria-label',title);inp.onclick=()=>inp.select();
  let b=add(div,'button','','复制');b.onclick=async()=>{
    inp.focus();inp.select();let ok=false;
    try{await navigator.clipboard.writeText(inp.value);ok=true}catch{try{ok=document.execCommand('copy')}catch{}}
    txt('copymsg',ok?'已复制。进入本版世界，在聊天栏粘贴。':'指令已选中。请按 Ctrl+C 或长按复制。')
  }
 }
 txt('copymsg','打开本版 Java 存档，在聊天栏输入指令。');$('commands').showModal()
}
$('game').onclick=()=>go();all('[data-go]').forEach(e=>e.onclick=()=>go(e.dataset.go));
for(let d of all('dialog')){
 d.querySelector('.close').onclick=()=>d.close();
 d.addEventListener('click',e=>{if(e.target!==d)return;let r=d.getBoundingClientRect();if(e.clientX<r.left||e.clientY<r.top||e.clientX>r.right||e.clientY>r.bottom)d.close()})
}
function enter(){
 const [id,key]=location.hash.slice(1).split('/');
 let cur=id==='source'?'gallery':['compare','measure','walk','gallery'].includes(id)?id:'figure';
 stop();pause();big(false);
 if(cur!=='gallery'&&$('zoom').open)$('zoom').close();
 const changed=tab!==cur;tab=cur;
 all('main>section').forEach(s=>s.hidden=s.id!==tab);
 all('nav a').forEach(t=>set(t,t.dataset.tab===tab));
 if(tab==='figure')setup(id==='west'?1:0);
 if(tab==='measure')measurements();
 if(tab==='walk'){drawmap();if(key&&S.some(t=>t[0]===key))selectSpot(S.findIndex(t=>t[0]===key))}
 if(tab==='gallery')gallery(id==='source',key);
 if(changed)window.scrollTo(0,0)
}
window.addEventListener('keydown',e=>{
 if($('commands').open)return;
 if(e.key==='Escape'&&canvas.parentElement.classList.contains('enlarged'))big(false);
 if(tab==='gallery'&&(e.key==='ArrowRight'||e.key==='ArrowLeft')){
   e.preventDefault();shift(e.key==='ArrowLeft'?-1:1)
 }
});
document.addEventListener('visibilitychange',()=>{if(document.hidden){pause();stop()}});
window.addEventListener('resize',queue);window.addEventListener('hashchange',enter);enter()
})();
