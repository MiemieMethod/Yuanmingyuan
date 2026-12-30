'use strict';
(()=>{
const D=window.screenWork,$=s=>document.getElementById(s),txt=(s,v)=>$(s).textContent=v,rad=Math.PI/180;
const on=(s,f)=>$(s).onclick=f,flag=(e,v)=>$(e).setAttribute('aria-pressed',String(!!v)),clamp=(x,a,b)=>Math.min(b,Math.max(a,x)),wrap=(x,n)=>(x%n+n)%n;
const note=(x,n=1)=>Number(x.toFixed(n)),fmt=x=>x.toLocaleString('zh-CN'),prefix='观水法/';
let tab='',timer;
function make(tag,root,t=''){let e=document.createElement(tag);e.textContent=t;(typeof root==='string'?$(root):root).append(e);return e}
function picture(root,url,alt){let e=make('img',root);e.alt=alt;e.draggable=false;e.src=prefix+url+'.webp';return e}
function add(root,name,k,fn){let e=make('button',root,name);e.dataset.k=k;e.onclick=()=>fn(k);return e}
function fill(root,rows,fn){$(root).replaceChildren();rows.forEach(([k,n])=>add(root,n,k,fn))}
function mark(root,k,reveal=false){
 for(let e of $(root).querySelectorAll('button[data-k]')){
   let active=e.dataset.k===String(k);e.setAttribute('aria-pressed',String(active));
   if(active&&reveal){let a=$(root).getBoundingClientRect(),b=e.getBoundingClientRect();
     if(b.left<a.left||b.right>a.right)$(root).scrollLeft+=b.left-a.left+(b.width-a.width)/2}
 }
}
function facts(root,rows){$(root).replaceChildren();for(let [k,v]of rows){make('dt',root,k);make('dd',root,v)}}
function toast(s){clearTimeout(timer);txt('toast',s);$('toast').hidden=false;timer=setTimeout(()=>$('toast').hidden=true,3600)}
async function copy(text){
 try{await navigator.clipboard.writeText(text);toast('已复制 '+text);return}catch{}
 let e=make('textarea',document.body,text);e.style.cssText='position:fixed;top:0;opacity:0;';e.select();
 let ok=false;try{ok=document.execCommand('copy')}catch{}e.remove();
 if(ok)toast('已复制 '+text);else prompt('在游戏聊天框中输入这条指令',text)
}
on('menuCmd',()=>copy('/function ymy:screen'));on('openWater',()=>copy('/function yscreen:play'));
const box=$('zoomBox'),body=$('zoomBody'),enlarge=$('zoomed');let magnify=1;
function fit(){if(enlarge.naturalWidth)change(Math.min(body.clientWidth/enlarge.naturalWidth,body.clientHeight/enlarge.naturalHeight),false)}
function change(next,keep=true){
 if(!enlarge.naturalWidth)return;
 let u=(body.scrollLeft+body.clientWidth*.5)/Math.max(enlarge.width,body.clientWidth),v=(body.scrollTop+body.clientHeight*.5)/Math.max(enlarge.height,body.clientHeight);
 magnify=clamp(next,.015,8);enlarge.style.width=Math.round(enlarge.naturalWidth*magnify)+'px';
 enlarge.style.height='auto';if(keep){body.scrollLeft=u*enlarge.width-body.clientWidth*.5;body.scrollTop=v*enlarge.height-body.clientHeight*.5}
}
function big(image,title){txt('zoomTitle',title);enlarge.onload=fit;enlarge.src=image.src;box.showModal();if(enlarge.complete)fit()}
on('smaller',()=>change(magnify/1.31));on('larger',()=>change(magnify*1.31));on('fit',fit);on('natural',()=>change(1));on('close',()=>box.close());
function drag(el,move,wheel,home){
 let ps=new Map(),dist=()=>{let [a,b]=ps.values();return Math.max(4,Math.hypot(a[0]-b[0],a[1]-b[1]))};
 el.onpointerdown=e=>{if(e.button>0)return;el.setPointerCapture(e.pointerId);ps.set(e.pointerId,[e.clientX,e.clientY])};
 el.onpointermove=e=>{if(!ps.has(e.pointerId))return;let [x,y]=ps.get(e.pointerId),r=ps.size===2?dist():0;
   ps.set(e.pointerId,[e.clientX,e.clientY]);
   if(r)wheel(r/dist());else move(e.clientX-x,e.clientY-y,e.shiftKey,true)
 };
 el.onlostpointercapture=el.onpointerup=el.onpointercancel=e=>{ps.delete(e.pointerId);if(!ps.size)move(0,0,false,false)};
 el.addEventListener('wheel',e=>{e.preventDefault();wheel(Math.exp(clamp(e.deltaY,-135,135)*.0022))},{passive:false});
 el.onkeydown=e=>{let k=e.key;let a={ArrowUp:[0,18],ArrowDown:[0,-18],ArrowLeft:[18,0],ArrowRight:[-18,0]}[k];
   if(a){move(...a,e.shiftKey,false);e.preventDefault()}else if(k==='Home'){home();e.preventDefault()}else if(k==='+'||k==='=')wheel(.79);else if(k==='-')wheel(1.24)}
}
drag(body,(x,y)=>{body.scrollLeft-=x;body.scrollTop-=y},v=>change(magnify/v),fit);
const poses=[
 ['all','五扇回抱','面南看，东在左。五扇屏心在石座背后逐次回折，八个瓶头立在檐花之间。先看全景，再拉开各扇看接缝。',0,4,[0,10.78,2.3],49.4,28,4,'all'],
 ['sides','只看五屏','每扇分外框、垂花、屏心和檐饰。中央圆饰在铜版里被靠背挡住，取 1919 年旧影补出。',0,0,[0,11.65,2.3],48.3,26,8,'wall'],
 ['seat','铜鹤御座','两只铜鹤在扶手之上，鹤喙相向。座面中间的黄毯可以站立。正中的窄踏步为游戏登座所留。',-6,7,[0,6.51,7.8],14,15.7,14,'chair'],
 ['arm','扶手兽首','从侧面看，鹤足落在扶手后方。卷叶向前翻出兽首，兽吻、趾形和背面结构据正面图推拟。',-28,9,[-4.42,3.21,9.91],8.31,6.92,13,'bare'],
 ['leaf','垂尖与座足','贝叶夹在两足之间，下沿收出一枚垂尖。正视看这道花带时，留意前方露出的实际踏面。',7,5,[0,1.43,10.5],10.6,4.53,11,'bare'],
 ['rail','花叶折栏','中段花叶取自栏板近照。栏板置于花球柱之间，靠座的一端向屏心回折。背面和角部依对称关系补齐。',-11,13,[-11.21,2.59,6.6],12.7,7.1,9,'eastRail'],
 ['bird','展翅铜鹤','沿鹤颈从上向下看，长翼向外抬起，短羽叠在近肩处。足、喙各有支点。铜绿深浅为艺术处理。',-19,7,[-4.689,7.802,7.1],6.18,11.69,15,'crane'],
 ['silk','一尺五的小凉棚','文献说黄绸从靠背拉到鹤喙间的铜杆。杆下垂饰按图数作十一件，六棱取自文字，五色次序为推拟。',16,21,[0,11.327,6.57],10.4,5.43,18,'cloth'],
 ['roof','瓶头与卷花','每组顶花在反卷之间透出空隙。八个瓶头随折面排开，前后进深和背纹按承托关系推拟。',-6,7,[0,19.731,1.5],16.53,8.85,5,'wall'],
 ['profile','从东侧看','转到侧面才容易分出椅背和中扇屏心。二者之间留有窄道，可在游戏中从西折栏后方绕入。',-78,11,[1,10.25,4.6],26.2,29.8,14,'all'],
 ['plan','从上往下看','上方为南，下方为北。正面所见的曲面在平面上分成五段，座前细小的阶级接到月台。',0,89.9,[0,0,6.03],50.3,26.7,10,'all']
];
const BITS=a=>a.reduce((n,k)=>n|(1<<k),0),allbits=n=>(1<<n)-1;
const units={all:allbits(14),wall:31,chair:BITS([7,8,9,10,11,12]),bare:BITS([9,10,12]),rails:96,eastRail:32,crane:128,cloth:BITS([7,8,10,11])};
const modeLabels={all:'全景',wall:'石屏',chair:'座与鹤',bare:'石座',rails:'两栏',eastRail:'东栏',crane:'东鹤',cloth:'凉棚'};
let cv=$('scene'),engine=null,pose=0,scope='all',tint=false,spin=false,slow=false,moving=false,frame=0,last=0,ratio=1,span=[50,27];
let cam={key:'art',angle:0,pitch:0,focus:[0,11,1],mask:allbits(21),units:units.all,lit:-1,maxY:99,light:-47*rad,centerY:10,lightRadius:37,dark:false,flow:-1,detail:.37,unfold:0};
function size(){cam.span=Math.max(span[1],(span[0]+(cam.units&31?cam.unfold*4:0))*Math.max(1,cv.clientHeight)/Math.max(1,cv.clientWidth))*ratio}
function focusPose(i){
 pose=i;let [key,n,c,a,b,f,w,h,u,sc]=poses[i];span=[w,h];scope=sc;ratio=1;spin=false;
 cam.angle=a*rad;cam.pitch=b*rad;cam.focus=f.slice();cam.unfold=0;$('split').value=0;
 txt('poseN','存档拆看　／　'+String(i+1).padStart(2,'0')+'　·　11');txt('poseTitle',n);txt('poseCopy',c);
 $('still').src=prefix+'细部/'+key+'.webp';mark('poses',i,true);refresh()
}
function refresh(){
 cam.units=units[scope]??(1<<pane);cam.lit=tint?(scope==='single'?[6,7,8,7,6][pane]:poses[pose][7]):-1;
 txt('blocks',fmt(D.mesh.parts.reduce((s,v,i)=>s+(cam.units&(1<<i)?v:0),0))+' 件');txt('splitNum',note(cam.unfold)+' 格');txt('sunNum',Math.round(cam.light/rad)+'°');
 flag('lit',tint);flag('dark',cam.dark);flag('spin',spin);txt('spin',spin?'停转':'环看');
 mark('isolate',scope);$('stage').classList.toggle('dark',cam.dark);size();request()
}
function setMode(k){focusPose(({all:0,wall:1,chair:2,bare:2,rails:5,eastRail:5,crane:6,cloth:7})[k]);scope=k;
 if(k==='bare'){txt('poseTitle','石座与靠背');txt('poseCopy','暂时收起鹤、凉棚和石屏，便能看清椅背和两侧扶手如何接入座面。')}if(k==='rails'){cam.focus=[0,2.48,6.1];cam.angle=0;span=[33,9]}refresh()}
function request(){if(tab==='model'&&engine&&!frame&&!document.hidden)frame=requestAnimationFrame(draw)}
function draw(t){
 frame=0;if(tab!=='model'||!engine||document.hidden)return;
 if(spin&&last&&t-last<(slow?86:39)){request();return}
 if(spin)cam.angle+=Math.min(100,t-last)*.000318;last=t;
 txt('angle','转角 '+Math.round(wrap(cam.angle/rad+180,360)-180)+'°　俯角 '+Math.round(cam.pitch/rad)+'°');
 try{engine(cam,spin||moving)}catch{cpu();return}if(spin)request()
}
function zoom(t){ratio=clamp(ratio*t,.1,3.5);size();request()}
function pan(x,y,shift,action){
 if(spin){spin=false;flag('spin',false);txt('spin','环看')}moving=action;
 if(shift){
  let a=cam.angle,b=cam.pitch,o=[Math.cos(a),0,-Math.sin(a)],v=[-Math.sin(a)*Math.sin(b),Math.cos(b),-Math.cos(a)*Math.sin(b)];
  cam.focus=cam.focus.map((q,i)=>q+(y*v[i]-x*o[i])*cam.span/Math.max(1,cv.clientHeight))
 }else{cam.angle-=x*.007;cam.pitch=clamp(cam.pitch+y*.006,-1.5707,1.5707)}request()
}
function init(){
 if(engine||cv.hidden)return;
 drag(cv,pan,zoom,()=>focusPose(pose));
 try{if(location.search.includes('soft'))throw Error();engine=basinGL(cv,{art:D.mesh},cpu);cv.dataset.render='gl';txt('engine','Java 1.20.1　存档回读')}catch{cpu()}
}
function cpu(){
 if(!slow){slow=true;let e=cv.cloneNode(false);cv.replaceWith(e);cv=e;drag(cv,pan,zoom,()=>focusPose(pose));
  try{engine=basinSoft(cv,{art:D.mesh});cv.dataset.render='cpu';txt('engine','存档回读　软件绘制');request();return}catch{}}
 engine=null;spin=false;cv.hidden=true;$('still').hidden=false;txt('engine','存档正射图');txt('how','本机暂不支持交互绘制。可从下方切换正射图，仍可使用五屏对读、机位簿和图证。');
 for(let k of ['in','out','spin','sun','split','lit','dark'])$(k).disabled=true
}
poses.forEach(([k,n],i)=>{let e=add('poses','',i,focusPose);picture(e,'细部/'+k,'');make('span',e,n)});
fill('isolate',['all','wall','chair','bare','rails'].map(k=>[k,modeLabels[k]]),setMode);
on('in',()=>zoom(.81));on('out',()=>zoom(1.24));on('reset',()=>focusPose(pose));
on('dark',()=>{cam.dark=!cam.dark;refresh()});on('lit',()=>{tint=!tint;refresh()});
on('spin',()=>{spin=!spin;refresh()});$('sun').oninput=e=>{cam.light=Number(e.target.value)*rad;refresh()};
$('split').oninput=e=>{let n=Number(e.target.value);if(pose!==1||scope!=='wall'){focusPose(1);$('split').value=n}cam.unfold=n*.046;refresh()};


let pane=0,pin=0,overlay=false,pair='old',marks=true,detailPins=false,former=false;
const stories=[
 '这扇的鼓面向右下倾。旧影中，悬在弧口下的大鼓盖住了背后两支细杆。下方一粗一细的斜管交在束带上方。',
 '左鼓低，右鼓高。两鼓之间有短小的折角从后面露出。盔缘下方的斜杆在旧影里很深，右下还能看见一道束箍。',
 '御座挡住了铜版中的石刻。对读时左图改用旧影的另一处取框，两张照片出自同一底片。圆饰之下两根粗管相交，最下露出五层圆粒。',
 '这扇的左鼓略高。两鼓下方的垂片偏右，折角较缓。试切到上版，观察过去按东次扇翻转比补的形制。',
 '鼓面向左下倾，粗管由左上伸向右下。把西边扇和东边扇分别叠在各自的旧影上，能看出绳结高低和管口落点的差别。'
];
function dots(){return D.panels[pane].points.filter(p=>p.major!==detailPins)}
function pins(){
 let pts=dots();if(pin>=pts.length)pin=0;
 fill('pins',pts.map((q,i)=>[i,(i+1)+' '+q.label]),k=>{pin=k;marks=true;plates()});
 mark('dotFilter',detailPins?'detail':'main');
}
function plates(){
 let t=D.panels[pane],set=dots(),p=set[pin];mark('panePick',pane);mark('pins',pin);mark('pairMode',pair);
 flag('triple',!overlay);flag('blend',overlay);flag('showMarks',marks);flag('former',former);$('overlayCtl').hidden=!overlay;
 txt('partN',fmt(t.sourceCount)+' 件　／　浮雕 '+fmt(t.relief)+' 件');txt('partName',t.title);txt('partStory',stories[pane]);
 txt('pointInfo','「'+p.label+'」在旧影中的位置按石框取定。存档射线在第 '+fmt(p.index+1)+' 件上落点，较衬板凸出 '+p.projection.toFixed(2)+' 格。凸出高度属推拟。');
 $('pairs').replaceChildren();let refTitle=pane===2?'旧影 · 另一取框':'铜版 · 第十六图';
 let names={old:'旧影 · 1919',ref:refTitle,prev:'第43版 · 正射',stone:'第44版 · 正射'};
 let keys=overlay?[pair]:[former?'prev':'ref','old','stone'];
 for(let type of keys){
   let name=names[type]+(overlay?' 与第44版':'');
   let fig=make('figure','pairs'),slab=make('div',fig);slab.className='slab';let img=picture(slab,'细部/'+type+pane,t.title+name);
   img.onclick=()=>big(img,t.title+'　'+names[type]);
   if(overlay){
     let top=picture(slab,'细部/stone'+pane,t.title+'　存档');top.id='topImage';top.style.opacity=Number($('opacity').value)/100;top.style.pointerEvents='none'
   }
   if(marks&&(overlay||type==='stone'||type==='old'))set.forEach((s,j)=>{
     let [x,y]=type==='old'?s.ref:s.model,e=add(slab,''+(j+1),j,k=>{pin=k;plates()});e.className='mark';e.title=s.label;e.setAttribute('aria-label',s.label);e.setAttribute('aria-pressed',String(j===pin));
     e.style.left=x/t.size[0]*100+'%';e.style.top=y/t.size[1]*100+'%'
   });
   make('figcaption',fig,name)
 }
}
function selectPane(j){pane=j;pin=0;pins();
 fill('pairMode',[['old','旧影'],['ref',j===2?'另一取框':'铜版'],['prev','第43版']],k=>{pair=k;former=k==='prev';plates()});plates()}
fill('dotFilter',[['main','主点'],['detail','细部']],k=>{detailPins=k==='detail';pin=0;marks=true;pins();plates()});
on('former',()=>{former=!former;pair=former?'prev':'old';plates()});
fill('panePick',D.panels.map((t,j)=>[j,t.title]),selectPane);
on('triple',()=>{overlay=false;plates()});on('blend',()=>{overlay=true;plates()});on('showMarks',()=>{marks=!marks;plates()});
$('opacity').oninput=e=>{if($('topImage'))$('topImage').style.opacity=Number(e.target.value)/100;txt('percent',e.target.value+'%')};
on('toPanel',()=>{route('compare');selectPane(pane)});on('returnPanel',()=>route('compare'));
on('toSource',()=>{route('sources');catalog('all',D.panels[pane].source)});
on('toModel',()=>{route('model');focusPose(1);let t=D.panels[pane];cam.focus=t.focus.slice();cam.angle=(t.az-90)*rad;cam.pitch=0;span=[6,12.4];scope='single';cam.lit=-1;tint=false;refresh();
 txt('poseN','单扇正视　／　'+(pane+1)+' · 5');txt('poseTitle',t.title);txt('poseCopy',stories[pane]);$('still').src=prefix+'细部/stone'+pane+'.webp'});
let albumIndex=0,photoMode='java',indexSet=[],albumFilter='all';
const frameModes={java:'存档',eve:'暮色',plain:'方块底稿',wall:'只留石屏与栏',chair:'座与鹤',cloth:'去凉棚',bare:'去鹤与凉棚'};
function openFrame(i){
 albumIndex=wrap(i,indexSet.length);let f=indexSet[albumIndex],base=D.frames.find(k=>k.key===f.near);
 if(!f.modes.includes(photoMode))photoMode='java';
 $('photograph').src=prefix+'画面/'+f.key+'-'+photoMode+'.webp';$('photograph').alt=f.title+'　'+frameModes[photoMode];
 txt('frameNo',(f.actual?'游戏机位':'观察视角')+'　'+(albumIndex+1)+' / '+indexSet.length);
 txt('frameTitle',f.title);txt('frameNote',f.note);
 let lens=f.ortho?'正射宽 '+f.ortho+' 格':f.fov+'° 横向视野';
 facts('frameFacts',f.actual?[['脚位',[f.eye[0],f.foot[1],f.eye[2]].join('　')],['朝向角',f.yaw+'°　俯仰 '+f.pitch+'°'],['首见细部',f.target.part+' · '+f.target.item],['视图',lens]]:[['观察点',f.eye.map(a=>note(a,2)).join('　')],['视图',lens],['邻近机位',base.title]]);
 txt('frameCmd','复制'+(f.actual?'机位':'附近机位')+'指令');on('frameCmd',()=>copy(f.cmd));
 txt('frameCopy',f.actual?'游戏命令只设脚位和朝向。图中的取景角度按细节调节，游戏视野仍用客户端设置。':'此视角用于观察构造。命令会把玩家送到「'+base.title+'」的安全脚位。');
 fill('photoMode',f.modes.map(k=>[k,frameModes[k]]),k=>{photoMode=k;openFrame(albumIndex)});mark('photoMode',photoMode);mark('frames',albumIndex,true)
}
function album(group){
 albumFilter=group;indexSet=D.frames.filter(q=>group==='all'||q.group===group);
 mark('albumPick',group);$('frames').replaceChildren();
 indexSet.forEach((q,i)=>{let e=add('frames','',i,openFrame);picture(e,'画面/'+q.key+'-tiny','');make('span',e,q.title)});
 photoMode='java';openFrame(0)
}
fill('albumPick',[['all','全部'],['wall','石屏'],['seat','御座'],['crane','铜鹤'],['water','向北看'],['detail','近拍与测绘']],album);
on('expand',()=>big($('photograph'),indexSet[albumIndex].title+'　'+frameModes[photoMode]));
on('prev',()=>openFrame(albumIndex-1));on('next',()=>openFrame(albumIndex+1));
let bookIndex=0,bookSet=[];
function openPaper(i){
 bookIndex=wrap(i,bookSet.length);let d=bookSet[bookIndex];mark('paperStrip',bookIndex,true);
 $('paper').src=prefix+'图证/'+d.key+'.webp';$('paper').alt=d.title;
 txt('sourceID','资料 '+d.book+(d.page?'　文件页 '+d.page:'　单幅')+'　／　'+(bookIndex+1)+' · '+bookSet.length);
 txt('refTitle',d.title);txt('refNote',d.note);
 facts('refFacts',[['原卷',d.filename.split(/[\\/]/).at(-1)],['原图像素',d.sourceSizes.join(' × ')],['取景像素',d.sizes.join(' × ')]]);
 $('hashes').replaceChildren();
 for(let line of ['裁口左上与右下 '+d.rect.join('，'),'图像对象号 '+(d.image||'单幅'),'原卷 SHA-256　'+d.filehash,'原图 SHA-256　'+d.rawhash])make('p','hashes',line)
}
function catalog(group,key=''){
 let match=d=>[170,199,200,201,202].includes(d.book)?'engrave':d.book===571||d.book<10?'photo':'record';
 bookSet=D.refs.filter(d=>group==='all'||match(d)===group);
 mark('refPick',group);$('paperStrip').replaceChildren();
 bookSet.forEach((d,i)=>{let e=add('paperStrip','',i,openPaper);picture(e,'图证/'+d.key,'');make('span',e,d.title);e.title=d.title});openPaper(Math.max(0,bookSet.findIndex(t=>t.key===key)))
}
fill('refPick',[['all','全部'],['engrave','铜版'],['photo','照片与栏板'],['record','记述与示意']],g=>catalog(g));
on('prevRef',()=>openPaper(bookIndex-1));on('nextRef',()=>openPaper(bookIndex+1));on('zoomPaper',()=>big($('paper'),bookSet[bookIndex].title));


// 经纬全景以正北为中心。相机方向采用顺时针方位角，仰角向上为正。
const sphere=$('skyView');window.screenSky={};
let see='seat',skyMode='day',bearing=0,tilt=0,fov=79,goal='seat',paintSky=null,texKey='',loadKey='',turnFrame=0;
let skyOrigin=()=>D.frames.find(t=>t.key===see),dest=k=>D.frames.find(t=>t.key===k);
const skyNames={day:'白天',dry:'收水',dusk:'暮色'},destNames={seat:'鹿首',etower:'东塔',wtower:'西塔',crest:'贝冠',front:'石屏',falls:'叠盘',eye:'铜鹤',glasswork:'黄绸'};
function sphereEngine(canvas){
 let g=canvas.getContext('webgl2',{antialias:false,alpha:false,preserveDrawingBuffer:true});
 if(!g)throw Error('3D');
 let pr=g.createProgram();
 function addS(kind,src){
   let s=g.createShader(kind);g.shaderSource(s,'#version 300 es\nprecision highp float;\n'+src);g.compileShader(s);
   if(!g.getShaderParameter(s,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(s));g.attachShader(pr,s);g.deleteShader(s)
 }
 addS(g.VERTEX_SHADER,'out vec2 p;void main(){p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);gl_Position=vec4(p,0.,1.);}');
 addS(g.FRAGMENT_SHADER,'in vec2 p;uniform sampler2D img;uniform mat3 view;uniform vec2 zoom;out vec4 frag;void main(){vec3 r=normalize(view*vec3(zoom*p,1.));vec2 uv=vec2(atan(r.x,-r.z)*.1591549430919+.5,.5-asin(clamp(r.y,-1.,1.))*.31830988618379);frag=textureLod(img,uv,0.);}');
 g.linkProgram(pr);if(!g.getProgramParameter(pr,g.LINK_STATUS))throw Error('link');
 g.useProgram(pr);const v=g.getUniformLocation(pr,'view'),z=g.getUniformLocation(pr,'zoom');
 const tex=g.createTexture();g.bindTexture(g.TEXTURE_2D,tex);
 g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_S,g.REPEAT);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE);
 g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.LINEAR);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.LINEAR);
 return (img=null)=>{
   if(img){
     let m=g.getParameter(g.MAX_TEXTURE_SIZE);
     if(img.width>m){let buf=document.createElement('canvas');buf.width=m;buf.height=m/2;buf.getContext('2d').drawImage(img,0,0,m,m/2);img=buf}
     g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,img)
   }
   let w=canvas.clientWidth,h=canvas.clientHeight;if(!(w&&h))return;
   let s=Math.min(devicePixelRatio||1,1.8,2048/w,1400/h);
   if(canvas.width!==Math.round(w*s)||canvas.height!==Math.round(h*s)){canvas.width=Math.round(w*s);canvas.height=Math.round(h*s)}
   g.viewport(0,0,canvas.width,canvas.height);
   let a=bearing*rad,b=tilt*rad,c=Math.cos(a),d=Math.sin(a),e=Math.cos(b),f=Math.sin(b),t=Math.tan(rad*fov*.5);
   g.uniformMatrix3fv(v,false,[c,0,d,-d*f,e,c*f,d*e,f,-c*e]);g.uniform2f(z,t,t*h/w);
   g.drawArrays(g.TRIANGLES,0,3);if(g.getError()!==0)throw Error('texture')
 }
}
function skySoftware(canvas){
 let ctx=canvas.getContext('2d',{alpha:false}),im,H,W;
 return img=>{
  if(img){
    let tmp=document.createElement('canvas');W=Math.min(img.width,4608);H=W/2;tmp.width=W;tmp.height=H;
    let t=tmp.getContext('2d');t.drawImage(img,0,0,W,H);im=new Uint32Array(t.getImageData(0,0,W,H).data.buffer)
  }
  let w=canvas.clientWidth,h=canvas.clientHeight;if(!w||!h||!im)return;
  let s=Math.min(1.2,(moving?560:1080)/w,850/h);w=Math.round(w*s);h=Math.round(h*s);
  if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
  let buffer=ctx.createImageData(w,h),raw=new Uint32Array(buffer.data.buffer);
  let b=tilt*rad,c=Math.cos(b),d=Math.sin(b),t=2*Math.tan(fov*rad*.5)/w,step=W/(2*Math.PI),start=W*(.5+bearing/360);
  for(let j=0,k=0;j<h;j++){
    let v=(h*.5-j-.5)*t,l=c-v*d,y=d+v*c;
    for(let i=0;i<w;i++,k++){
      let u=(i+.5-w*.5)*t,xx=Math.floor(start+Math.atan2(u,l)*step),yy=Math.floor(H*.5-Math.atan2(y,Math.hypot(l,u))*step);
      raw[k]=im[clamp(yy,0,H-1)*W+wrap(xx,W)]
    }
  }
  ctx.putImageData(buffer,0,0)
 }
}
function bindSky(can){
 drag(can,(dx,dy,shift,act)=>{
    moving=act;bearing=wrap(bearing-dx*fov/Math.max(1,can.clientWidth),360);tilt=clamp(tilt+dy*fov/Math.max(1,can.clientWidth),-88.9,88.9);
    if(act||dx||dy){goal='';mark('directions',goal)}skyRequest()
 },r=>scopeZoom(fov*r),skyReset);
}
function scopeZoom(n){fov=clamp(n,14,115);skyRequest()}
function skyRequest(){
 if(tab!=='sky'||turnFrame)return;
 turnFrame=requestAnimationFrame(()=>{
   turnFrame=0;if(tab!=='sky')return;
   if(paintSky&&texKey)paintSky();
   let a=wrap(Math.round(bearing),360),d=['北','东北','东','东南','南','西南','西','西北'][Math.round(a/45)%8];
   txt('skyDir',d+' '+a+'°　'+(tilt<0?'俯':'仰')+Math.round(Math.abs(tilt))+'°');
   flag('zoomScope',fov<35);txt('zoomScope',fov<35?'广角':'望远');
   let y=see==='seat'?139:103,f=j=>142+160*Math.sin(rad*j)+' '+(y-160*Math.cos(rad*j));
   $('spot').setAttribute('cx',142);$('spot').setAttribute('cy',y);
   $('cone').setAttribute('d','M142 '+y+' L'+f(bearing-fov/2)+' A160 160 0 0 1 '+f(bearing+fov/2)+' Z')
 })
}
function skyLoad(){
 if(tab!=='sky')return;
 let k=see+'-'+skyMode;
 if(texKey===k&&loadKey===k){skyRequest();return}
 loadKey=k;txt('skyStatus','正在读取全景…');
 function ready(){
   if(loadKey!==k)return;
   let img=new Image();
   img.onload=()=>{
    if(loadKey!==k)return;
    try{
      if(!paintSky){if(location.search.includes('soft'))throw Error();paintSky=sphereEngine(sphere);sphere.dataset.render='gl'}
      paintSky(img)
    }catch{
      try{
        let o=$('skyView'),c=o.cloneNode(false);o.replaceWith(c);bindSky(c);paintSky=skySoftware(c);c.dataset.render='cpu';paintSky(img)
      }catch{
        paintSky=null;$('skyView').hidden=true;$('fallback').hidden=false;$('equi').src=img.src
      }
    }
    texKey=k;txt('skyStatus',(see==='seat'?'御座':'御道')+' · '+skyNames[skyMode]+'　'+img.width+' px');skyRequest()
   };
   img.onerror=()=>txt('skyStatus','全景图像未能载入');img.src=window.screenSky[k]
 }
 if(window.screenSky[k])ready();
 else{let script=document.createElement('script');script.src=prefix+'环视/'+k+'.js';script.onload=ready;script.onerror=()=>txt('skyStatus','未读到全景文件');document.head.append(script)}
}
function look(k){
 let o=skyOrigin(),t=dest(k);goal=k;
 let [x,y,z]=t.aim.map((v,i)=>v-o.eye[i]);bearing=wrap(Math.atan2(x,-z)/rad,360);tilt=Math.atan2(y,Math.hypot(x,z))/rad;
 fov=k==='front'||k==='seat'?78:k==='eye'?48:40;
 mark('directions',k);
 let message=see==='seat'?(k==='wtower'?'向西北看。西塔的弧水高过座前树影，塔脚却被近景遮住。':t.note):({front:o.note,glasswork:'抬眼看黄绸、铜鹤和两侧檐饰。御道距离御座约 26 格。',seat:'面北看鹿首，再试着升到黄毯上，比较哪个位置更容易看清水帘。',wtower:'面北向左看西塔。两塔相距 122 格，位置在观水法的西北与东北。',etower:'从御道向东北看东塔。用望远查看塔顶弧水与直水的交点。',crest:'从御道低处举目看贝冠。转向正南，石座在身后。',falls:'沿中轴向北看狮口与叠盘。'}[k]||o.note);
 txt('skyNote',message);txt('skyTitle',see==='seat'?'站在座面上':'回到御道');
 txt('skyCmd','复制'+(see==='seat'?'御座':'御道')+'机位指令');
 skyRequest()
}
function setOrigin(s){
 see=s;mark('skyOrigin',s);
 let choices=s==='seat'?['seat','wtower','etower','falls','crest','eye']:['front','glasswork','seat','wtower','etower','crest'];
 fill('directions',choices.map(k=>[k,destNames[k]]),look);look(s);skyLoad()
}
function skyReset(){look(see)}
function skyLight(s){skyMode=s;mark('skyMode',s);skyLoad()}
fill('skyMode',Object.entries(skyNames),skyLight);
fill('skyOrigin',[['seat','御座'],['front','御道']],setOrigin);
on('skyIn',()=>scopeZoom(fov*.8));on('skyOut',()=>scopeZoom(fov*1.25));on('zoomScope',()=>scopeZoom(fov<35?78:21));on('skyReset',skyReset);
on('skyCmd',()=>copy(skyOrigin().cmd));bindSky(sphere);
const svg=(p,tag,obj,t='')=>{let s=document.createElementNS('http://www.w3.org/2000/svg',tag);for(let name in obj)s.setAttribute(name,obj[name]);p.append(s);s.textContent=t;return s};
for(let [k,n,x,y,dx,dy] of [['seat','鹿犬池',142,53,8,3],['falls','七级水帘',142,26,8,4],['etower','东塔',228,76,8,4],['wtower','西塔',56,76,-32,4],['road','御道',142,103,9,4],['chair','御座',142,139,9,4]]){
 let e=svg($('targets'),'g',{tabindex:0,role:'button','aria-label':n});
 svg(e,'circle',{cx:x,cy:y,r:4});svg(e,'text',{x:x+dx,y:y+dy},n);
 svg(e,'circle',{cx:x,cy:y,r:12,fill:'transparent'});e.onclick=()=>k==='chair'?setOrigin('seat'):k==='road'?setOrigin('front'):look(k);
 e.onkeydown=evt=>{if(['Enter',' '].includes(evt.key)){evt.preventDefault();e.onclick()}}
}
D.control.program.forEach((q,j)=>{
 let e=add('sequence',q.name,j,i=>{if(see!=='seat')setOrigin('seat');skyLight('day');look(['seat','falls','etower','wtower','seat'][i]);if(i===4)scopeZoom(113);$('skyStage').scrollIntoView({block:'nearest'})});
 e.style.flexGrow=q.end-q.start;make('small',e,q.start+'–'+q.end+' 秒')
});
function route(page){if(location.hash==='#'+page)show(page);else location.hash=page}
function show(page){
 if(!['model','compare','sky','album','sources'].includes(page))page='model';
 tab=page;
 for(let e of document.querySelectorAll('main>section'))e.hidden=e.id!=="zone-"+page;
 for(let e of $('nav').querySelectorAll('a'))e.setAttribute('aria-current',e.hash==='#'+page?'page':'false');
 if(page==='model'){init();if(!cv.hidden){size();request()}mark('poses',pose,true)}
 if(page==='compare')plates();
 if(page==='sky')skyLoad();
 if(page==='album'){if(!indexSet.length)album('all');else openFrame(albumIndex)}
 if(page==='sources'){if(!bookSet.length)catalog('all');else openPaper(bookIndex)}
 window.scrollTo(0,0)
}
window.addEventListener('hashchange',()=>show(location.hash.slice(1)));
window.addEventListener('resize',()=>{if(tab==='model'){size();request()}if(tab==='sky')skyRequest();if(box.open)fit()});
window.addEventListener('keydown',e=>{
 if(box.open||e.target.closest('input,canvas,select,textarea,dialog'))return;
 let n=e.key==='ArrowLeft'?-1:e.key==='ArrowRight'?1:0;if(!n)return;
 if(tab==='album')openFrame(albumIndex+n);else if(tab==='sources')openPaper(bookIndex+n);else if(tab==='compare')selectPane(wrap(pane+n,5))
});
document.addEventListener('visibilitychange',()=>{if(!document.hidden){request();skyRequest()}});
focusPose(0);selectPane(0);setOrigin('seat');skyLight('day');show(location.hash.slice(1))
})();
