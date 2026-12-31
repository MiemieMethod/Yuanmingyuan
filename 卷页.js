/* 逐条对照。读者点到哪一卷，才载入该卷的说明。图片按条读取。 */
(()=>{
'use strict';
const D=window.GARDEN,I=window.GardenLeafIndex||{};
const documents=new Map(),requests=new Map(),pad=n=>String(n).padStart(4,'0');
const node=(t,c,text)=>{let v=document.createElement(t);if(c)v.className='ym-'+c;if(text!=null)v.textContent=text;return v};
const btn=(txt,fn,c)=>{let b=node('button',c,txt);b.type='button';b.addEventListener('click',fn);return b};
const link=(txt,target,c)=>{let a=node('a',c,txt);a.href=target;a.target='_blank';a.rel='noopener noreferrer';return a};
const exists=(i,p)=>I[i]&&Object.hasOwn(I[i],p);
const first=i=>I[i]&&Number(Object.keys(I[i])[0]);
const bookLink=(i,p,key)=>'文献.html?i='+i+(key?'&s='+encodeURIComponent(key):'')+(p?'#page='+p:'');
function request(i,p){
 const key=i+'-'+p;
 if(documents.has(key))return Promise.resolve(documents.get(key));
 if(requests.has(key))return requests.get(key);
 const task=new Promise((resolve,reject)=>{
  const t=node('script');t.src='援引/卷/'+pad(i)+'/'+p+'.js';
  t.onload=()=>{requests.delete(key);documents.has(key)?resolve(documents.get(key)):reject(Error('卷页未编入'))};
  t.onerror=()=>{requests.delete(key);reject(Error('读取失败'))};document.head.append(t)
 });
 requests.set(key,task);return task;
}
function detail(key){
 if(!D||!key)return '';
 const parts=key.match(/^(objects|pts|copper|filmG)(\d+)$/);if(!parts)return '';
 const type=parts[1],n=Number(parts[2]);
 let q=type==='pts'?D.pts.find(o=>o.no===n):type==='copper'?D.copper.find(o=>o.no===n):D.objects[n-1];
 return q&&(q.name||q.title)||''
}
const el=node('dialog');el.id='ymLeaf';el.setAttribute('aria-labelledby','ymLeafTitle');el.setAttribute('aria-modal','true');
el.innerHTML='<div class="ym-head"><div class="ym-seal" aria-hidden="true">圖證</div><div class="ym-heading"><div class="ym-kicker"></div><div class="ym-name" id="ymLeafTitle" role="heading" aria-level="2"></div></div><button type="button" class="ym-x" autofocus aria-label="关闭卷页">×</button></div><div class="ym-main"><div class="ym-visual"><div class="ym-field" tabindex="0" aria-label="图版，可滚轮缩放，拖动查看"></div><div class="ym-tools" role="group" aria-label="视图缩放"></div></div><div class="ym-text" aria-live="polite"></div></div>';
document.body.append(el);
const $=cls=>el.querySelector('.ym-'+cls),field=$('field'),tool=$('tools'),text=$('text');
let Z=null,active=null,seq=0,slides=[],pageJob=0,drag=new Map(),pinch=0,focusFrom=null;
let printZoom=()=>{};
function clearVisual(){
 pageJob++;drag.clear();pinch=0;Z=null;field.replaceChildren();tool.replaceChildren();tool.hidden=true;field.dataset.large='0'
}
function render(){
 if(!Z)return;const {pic,W,H}=Z,w=field.clientWidth,h=field.clientHeight;if(!w||!h)return;
 const margin=w<440?10:18;
 Z.fit=Math.min((w-margin*2)/W,(h-margin*2)/H);
 if(Z.follow)Z.z=Z.fit;
 const k=Z.z,dx=Math.max(0,(W*k-w)/2+6),dy=Math.max(0,(H*k-h)/2+6);
 Z.x=Math.max(-dx,Math.min(dx,Z.x));Z.y=Math.max(-dy,Math.min(dy,Z.y));
 pic.style.width=W+'px';pic.style.height=H+'px';
 pic.style.transform='translate('+(-W*k/2+Z.x)+'px,'+(-H*k/2+Z.y)+'px) scale('+k+')';
 field.dataset.large=String(+(k>Z.fit*1.001));printZoom(Math.round(k*100),k)
}
function scale(newK,cx,cy,exact=false){
 if(!Z)return;let r=field.getBoundingClientRect(),x=cx==null?0:cx-r.left-r.width/2,y=cy==null?0:cy-r.top-r.height/2;
 newK=exact?newK:Math.min(Math.max(5,Z.fit*3),Math.max(Math.min(Z.fit,1),newK));
 Z.x=x-(x-Z.x)*newK/Z.z;Z.y=y-(y-Z.y)*newK/Z.z;Z.z=newK;Z.follow=false;render()
}
function fit(){if(Z){Z.follow=true;Z.x=Z.y=0;render()}}
function showPicture(src,alt,native){
 clearVisual();const id=pageJob;
 const info=node('small','size','图版载入中…');field.append(info);
 let img=node('img');img.draggable=false;img.alt=alt;
 img.onload=()=>{
  if(id!==pageJob)return;
  const W=img.naturalWidth,H=img.naturalHeight;
  const less=btn('−',()=>Z&&scale(Z.z/1.33)),more=btn('+',()=>Z&&scale(Z.z*1.33));
  less.setAttribute('aria-label','缩小');more.setAttribute('aria-label','放大');
  const percent=node('span','size',''),actual=btn(native?'原精度':'原尺寸',()=>{if(Z){Z.x=Z.y=0;scale(1,null,null,true)}});
  actual.title=W+' × '+H+' 像素，按屏幕像素一比一显示';
  const full=btn('适合窗口',fit);tool.append(less,percent,more,actual,full);
  const separate=link('另开 ↗',src);separate.title='在单独标签页查看本条局部图';tool.append(separate);
  tool.hidden=false;
  printZoom=(value,k)=>{
   percent.textContent=value+'%';percent.title=W+' × '+H+' 像素';
   [actual,full].forEach(b=>b.classList.remove('ym-dark'));
   (Z.follow?full:Math.abs(k-1)<0.003?actual:null)?.classList.add('ym-dark');
   less.disabled=k<=Math.min(1,Z.fit)+.001;more.disabled=k>=Math.max(5,Z.fit*3)-.01
  };
  field.replaceChildren(img);Z={pic:img,W,H,z:1,follow:true,x:0,y:0};render()
 };
 img.onerror=()=>{if(pageJob!==id)return;field.replaceChildren(node('div','offline','此图暂时未能载入。'),btn('重试',()=>showPicture(src,alt,native)))};
 img.src=src;
}
new ResizeObserver(()=>{if(el.open)render()}).observe(field);
field.addEventListener('wheel',e=>{if(Z){e.preventDefault();e.stopPropagation();scale(Z.z*Math.exp(Math.max(-.75,Math.min(.75,-e.deltaY*.0019))),e.clientX,e.clientY)}},{passive:false});
function distance(){let [a,b]=drag.values();return Math.hypot(b.x-a.x,b.y-a.y)}
field.addEventListener('pointerdown',e=>{
 if(!Z||e.button!==0)return;
 field.setPointerCapture(e.pointerId);drag.set(e.pointerId,{x:e.clientX,y:e.clientY,start:e.clientX,top:e.clientY,moved:false});
 if(drag.size===2){pinch=distance();for(let d of drag.values())d.moved=true}
});
field.addEventListener('pointermove',e=>{
 const a=drag.get(e.pointerId);if(!a||!Z)return;
 const dx=e.clientX-a.x,dy=e.clientY-a.y;a.x=e.clientX;a.y=e.clientY;
 if(drag.size===2){const [l,r]=drag.values();let z=distance();if(pinch>2)scale(Z.z*z/pinch,(l.x+r.x)/2,(l.y+r.y)/2);pinch=z;return}
 if(Math.hypot(a.x-a.start,a.y-a.top)>3)a.moved=true;
 if(a.moved){Z.x+=dx;Z.y+=dy;render()}
});
for(const ev of ['pointerup','pointercancel','lostpointercapture'])field.addEventListener(ev,e=>{
 const a=drag.get(e.pointerId);drag.delete(e.pointerId);
 if(Z&&a&&!a.moved&&ev==='pointerup'){if(!Z.follow)fit();else scale(Math.max(1,Z.fit*1.9),e.clientX,e.clientY)}
});
function move(d){if(active&&slides.length>1){active.n=(active.n+d+slides.length)%slides.length;present()}}
function present(){
 if(!active)return;
 let {i,p,key,name,n,doc,desc}=active,s=slides[n],count=slides.length,m=doc.meta,isFilm=doc.kind==='film';
 $('kicker').textContent='文献 '+String(i).padStart(3,'0')+(p?'　/　文件第 '+p+' 页':'')+(name?'　/　'+name:'');
 $('name').textContent=m.title;
 clearVisual();text.replaceChildren();
 if(count>1){
  const row=node('div','nav'),prev=btn('‹ 上一条',()=>move(-1)),next=btn('下一条 ›',()=>move(1));
  row.append(prev,node('span','',String(n+1)+' / '+count),next);
  if(count>3){
   let list=node('select');list.setAttribute('aria-label','选择本页条目');
   slides.forEach((item,k)=>list.add(new Option((k+1)+'　'+(item.loc||item.note.slice(0,19)),k,false,k===n)));
   list.onchange=()=>{active.n=Number(list.value);present()};row.append(list)
  }
  text.append(row)
 }
 const header=node('div','topic',s.loc||m.title);
 text.append(header);
 if(s.img){
  const [stem,W,H,native]=s.img;
  const focus='援引/图/'+stem.slice(0,5)+'/'+stem+'.webp';
  let imgName=m.title+' · '+(s.loc||'文献插图');
  showPicture(focus,imgName,native);
  text.append(node('div','loc',(native?'原采样局部':'局部图版')+'　'+W+' × '+H+' 像素'));
  if(s.plate){
   let large=false;const swap=btn('对看画本全景',()=>{large=!large;swap.textContent=large?'回到原精度局部':'对看画本全景';showPicture(large?s.plate:focus,large?'画本对照 · '+m.title:imgName,!large&&native)},'txtlink');
   text.append(swap)
  }
  if(s.quote)text.append(node('blockquote','quote','“'+s.quote+'”'))
 }else{
  field.removeAttribute('data-large');
  let box=node('div','poem'),kind=s.quote?'原文节引':isFilm?'影像定位':'原文释义';
  box.append(node('small','',kind),node('b','',s.quote?'“'+s.quote+'”':s.note||s.loc));
  field.append(box)
 }
 if(s.note&&(s.img||s.quote)){text.append(node('div','copy',s.note))}
 if(desc&&desc!==s.note){
  const d=node('div','detail');d.append(node('div','tag','此处所据'),node('div','desc',desc));text.append(d)
 }
 const ref=node('div','detail');
 ref.append(node('div','tag','出处'));
 const credit=[m.creator,m.publisher,m.year].filter(Boolean).join(' · '),source=node('div','ref');
 if(credit)source.append(node('div','',credit));
 if(p)source.append(node('div','', '按资料文件首页起算，可能与印刷页码不同。'));
 source.append(node('div','',isFilm?'本页仅列片中参照位置。':doc.kind==='book'?'本条用于研究和比对。引文及图像权利归原权利人。':'古图用于辨认布局和形制，图像年代与复原目标可能不同。'));
 ref.append(source);
 const actions=node('div','action');
 actions.append(link('卷页与关联景物 ↗',bookLink(i,p,key)));
 if(!isFilm&&p&&D&&D.works[i]?.pages>1){
  let picker=node('input');picker.type='file';picker.accept='application/pdf,.pdf';picker.hidden=true;
  let pick=btn('本地对页',()=>picker.click());pick.title='选择自己持有的同版 PDF，仅在此设备打开';
  picker.onchange=()=>{let f=picker.files?.[0];if(!f)return;
   let where=URL.createObjectURL(f);let view=link('打开本地第 '+p+' 页 ↗',where+'#page='+p,'dark');
   view.addEventListener('click',()=>{let cleanup=()=>URL.revokeObjectURL(where);setTimeout(cleanup,90000)},{once:true});
   actions.querySelector('.ym-dark')?.remove();actions.prepend(view);view.focus()
  };
  actions.append(picker,pick)
 }
 ref.append(actions);
 if(!key&&Object.keys(I[i]).length>1){
  let pages=node('div','pages');pages.append(node('span','ref','本卷引用'));
  let go=node('select');go.setAttribute('aria-label','切换文件页序');
  for(const t of Object.keys(I[i]))go.add(new Option('第 '+t+' 页',t,false,Number(t)===p));
  go.onchange=()=>show(i,Number(go.value));pages.append(go);ref.append(pages)
 }
 text.append(ref);text.scrollTop=0
}
async function show(i,p,key='',name='',desc=''){
 if(!exists(i,p))return;
 const ticket=++seq;
 active=null;slides=[];clearVisual();text.replaceChildren();
 if(!el.open){focusFrom=document.activeElement;el.showModal()}
 $('name').textContent=D?.works[i]?.title||'卷页';$('kicker').textContent='正在取图';
 try{
  const doc=await request(i,p);
  if(ticket!==seq)return;
  let keys=[key];
  if(key.startsWith('objects'))keys.push('filmG'+pad(key.slice(7)));
  if(key.startsWith('filmG'))keys.push('objects'+Number(key.slice(5)));
  let relevant=doc.pages[p].filter(s=>!key||!s.keys||s.keys.some(v=>keys.includes(v)));
  if(key)relevant.sort((a,b)=>(+!!b.keys-+!!a.keys)*2+(+!!b.img-+!!a.img));
  if(!relevant.length)relevant=[{loc:'卷页定位',note:desc||'本条用于核对图册页序与图名。'}];
  slides=relevant;
  active={i,p,key,doc,desc,name:name||detail(key),n:0};
  present()
 }catch(e){
  if(ticket!==seq)return;
  $('kicker').textContent='卷页未载入';
  field.append(node('div','offline','无法读取本卷。请检查网络或导览目录是否完整。'));
  text.append(btn('重试',()=>show(i,p,key,name,desc)),link('回查卷页',bookLink(i,p,key)))
 }
}
$('x').onclick=()=>el.close();
el.addEventListener('click',e=>{if(e.target===el){let r=el.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)el.close()}});
el.addEventListener('close',()=>{seq++;active=null;slides=[];clearVisual();text.replaceChildren();focusFrom?.focus?.({preventScroll:true});focusFrom=null});
window.addEventListener('keydown',e=>{
 if(!el.open)return;
 e.stopImmediatePropagation();if(e.key==='Escape'){e.preventDefault();el.close();return}
 if(e.target.closest('select,input'))return;
 if(e.key==='ArrowRight')move(1);else if(e.key==='ArrowLeft')move(-1);
 else if(e.key==='0')fit();else if(Z&&e.key==='+')scale(Z.z*1.33);
 else if(Z&&e.key==='-')scale(Z.z/1.33);else return;
 e.preventDefault()
},true);
document.addEventListener('click',e=>{
 const a=e.target.closest('[data-ym-ref]');
 if(!a||e.button||e.metaKey||e.ctrlKey||e.altKey||e.shiftKey||!exists(+a.dataset.ymRef,+a.dataset.ymPage))return;
 e.preventDefault();e.stopImmediatePropagation();
 let desc=a.dataset.ymDesc||a.closest('.ref')?.querySelector('small')?.textContent||'';
 show(+a.dataset.ymRef,+a.dataset.ymPage,a.dataset.ymKey||'',a.dataset.ymName||'',desc)
},true);
window.GardenLeaf={load:(i,p,doc)=>documents.set(i+'-'+p,doc),exists,show,first};
if(document.getElementById('openings')){
 const params=new URLSearchParams(location.search),i=+params.get('i'),p=Number((location.hash.match(/^#page=(\d+)/)||[])[1]||0),key=params.get('s')||'';
 const leaf=exists(i,p)?p:p?null:first(i);
 if(leaf!=null){
  const label=(p||!leaf?'':'第 '+leaf+' 页 · ')+(I[i][leaf]===2?'查阅图版':'查看引文与释读');
  let b=btn(label,()=>show(i,leaf,p?key:''),'leafOpen');
  document.getElementById('openings').prepend(b);
  if(params.has('open'))b.click()
 }
}
})();
