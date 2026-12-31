'use strict';
(()=>{
const D=window.GARDEN, q=s=>document.getElementById(s), tag=(name,cls,text)=>{let el=document.createElement(name); if(cls)el.className=cls;if(text!==undefined)el.textContent=text;return el};
function link(href,label,cls=''){let a=tag('a',cls,label);a.href=href;return a}
function art(src,alt){let i=tag('img');i.src=src;i.alt=alt;i.decoding='async';return i}
function action(label,fn){let a=tag('button','',label);a.type='button';a.onclick=fn;return a}
const pad=(v,n=3)=>String(v).padStart(n,'0'), ref=(i,p)=>'文献.html?i='+i+(p?'#page='+p:'');
function showRecord(){
 const m=new URLSearchParams(location.search),i=Number(m.get('i')),hit=location.hash.match(/^#page=(\d+)$/),p=hit?Number(hit[1]):0;
 if(!m.has('i')||!D.works[i]){location.replace('资料回查.html');return}
 const w=D.works[i];document.title=w.title+' · 三园图档';
 q('citation').textContent='文献 '+pad(i)+'　/　'+w.kind+(p?'　/　文件第 '+p+' 页':'');
 q('bookName').textContent=w.title;
 const info=q('summary');
 info.textContent=(w.pages?'全卷 '+w.pages+' 页。页码从文件首页起算，与书内印刷页码可能不同。':'本条按独立图件、文档或视频编目。')+(i===152?'第 227 页不全，后续至第 296 页缺失。':i===910?'文件第 96、99 页有图层缺损，相关图像只取可辨部分。':'');
 let a=q('openings');
 if(w.url){let e=link(w.url,'到'+w.provider+'查阅 ↗','chip sel');e.rel='noopener noreferrer';e.target='_blank';a.append(e)}
 a.append(link('资料回查.html#'+pad(i),'查本卷与关联版本','chip'),action('复制本页链接',async e=>{try{await navigator.clipboard.writeText(location.href);e.target.textContent='已复制'}catch{e.target.textContent='请复制地址栏链接'}}));
 const notes=[],seen=new Set;
 function add(list,title,hash){
  for(const r of list||[]){
    if(!Array.isArray(r)||r[0]!==i)continue;
    const z=[r[1],title,r[2]].join(' ');
    if(seen.has(z))continue;seen.add(z);notes.push({leaf:r[1],title,hash,note:r[2]})
  }
 }
 D.pts.forEach(v=>add(v.refs,v.name,'main-'+v.no));D.objects.forEach(v=>add(v.refs,v.name,'geo-'+v.id));D.copper.forEach(v=>add(v.refs,v.title,'main-'+v.no));
 D.pts.forEach(v=>{if(v.variant)add(v.variant.refs,v.name+' · 图咏','main-'+v.no)});
 notes.sort((a,b)=>a.leaf-b.leaf);const all=notes.filter(r=>!p||r.leaf===p);
 let index=q('readings');index.replaceChildren();
 const h=q('related');h.textContent=all.length?(p?'本页关联的景物':'本卷关联的景物')+' · '+all.length:'查阅线索';
 if(!all.length){index.append(tag('p','call',notes.length?'此页尚未单独标记景物。可查本卷其他页的引证。':'此项用于版本互校或上下文核查。请从资料回查看本卷与同题资料的关系。'))}
 let line=0;
 function more(){
  let stop=Math.min(all.length,line+28);
  for(;line<stop;line++){
   let r=all[line],row=tag('div','record'),h=link('index.html#'+r.hash,r.title+' ↗');
   row.append(r.leaf?link(ref(i,r.leaf),'第 '+r.leaf+' 页','hint'):tag('span','hint','全件'),h,tag('p','',r.note||'题名与形制'));index.append(row);
  }
  q('more').hidden=line>=all.length
 }
 q('more').onclick=more;more();
 const pages=q('pages');pages.replaceChildren();let list=[...new Set(notes.map(r=>r.leaf).concat(Object.keys(window.GardenLeafIndex?.[i]||{}).map(Number)).filter(Boolean))].sort((a,b)=>a-b);
 if(p||list.length>1){
   const N=list.indexOf(p);const slice=list.length>24?(N>=0?list.slice(Math.max(0,N-8),N+8):list.slice(0,16)):list;
   for(let l of [0,...slice]){let lk=link(ref(i,l),l?'P '+l:'全卷','chip');if(p===l)lk.setAttribute('aria-current','page');pages.append(lk)}
 }
 let plates=q('plates');plates.replaceChildren();
 let selected=D.editions[i+'-'+p]||[];
 if(!p&&!selected.length){let first=Object.keys(D.editions).find(k=>k.startsWith(i+'-'));if(first)selected=D.editions[first].slice(0,1)}
 for(let v of selected){
    let frame=tag('section','frame'),box=tag('div','books');
    frame.append(tag('h2','',v.title));
    for(let [src,name,desc] of [[v.plate,'清代图像','选景局部，点击放大'],[v.model,'方块复原',v.cap]]){
      let fig=tag('figure'),a=link(src,'');a.target='_blank';a.rel='noopener';a.append(art(src,v.title+' · '+name));fig.append(a,tag('figcaption','',name+'　'+desc));box.append(fig)
    }
    frame.append(box,link('index.html#'+v.way,'到图中景点 ↗','chip notes'));plates.append(frame)
 }
 if(!selected.length){
   const t=tag('div','call');
   const p=tag('p','',w.url?'馆藏及论文原件请在原发布机构查阅。这里保留资料编号和关联的复原记录。':'此处提供书名、卷页号和复原引用。有节选的条目可查看局部图、短引与释读，影片按时段定位。');
   t.append(p);plates.append(t)
 }
}
if(q('citation')){showRecord();window.addEventListener('hashchange',()=>location.reload());return}
if(!q('study'))return;
const V=JSON.parse(q('study').textContent),G=V.frames,root=q('rail'),special=q('elements'),old=location.hash.slice(1);
let pos=G.findIndex(v=>v.key===old.split('/').pop()),flavor='存档';
if(pos<0)pos=0;
function show(k,manual=true){
 pos=(k+G.length)%G.length;
 const f=G[pos],src=f.choices[flavor]||Object.values(f.choices)[0];
 q('title').textContent=f.title;q('note').textContent=f.note;
 const im=q('photo');im.alt=f.title;im.src=src;q('light').href=src;
 q('idx').textContent=pad(pos+1,2)+' / '+pad(G.length,2);
 q('switch').replaceChildren();
 for(let [m,path]of Object.entries(f.choices)){
   let button=action(m,()=>{flavor=m;show(pos)});button.setAttribute('aria-pressed',src===path);q('switch').append(button)
 }
 q('xyz').textContent=f.eye?'视点　'+f.eye.map(v=>Number(v.toFixed(2))).join('　'):'';
 Array.from(root.children).forEach((button,i)=>button.setAttribute('aria-current',i===pos));
 let el=root.children[pos];
 root.scrollTo({left:el.offsetLeft-root.offsetLeft-(root.clientWidth-el.clientWidth)*.5,behavior:manual?'smooth':'auto'});
 if(manual)history.replaceState(null,'','#'+encodeURIComponent(f.key))
}
G.forEach((v,k)=>{let el=action('',()=>show(k)),im=art(v.tiny||Object.values(v.choices)[0],'');im.loading='lazy';el.append(im,tag('span','',v.title));el.title=v.title;root.append(el)});
q('back').onclick=()=>show(pos-1);q('next').onclick=()=>show(pos+1);
window.addEventListener('keydown',e=>{if(e.altKey||e.ctrlKey||e.metaKey)return;if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();show(pos+(e.key==='ArrowLeft'?-1:1))}});
for(const i of V.ids){
 let r=D.objects[i-1],b=tag('details'),s=tag('summary','',r.name);
 b.append(s,tag('p','hint','G'+pad(i,4)+'　'+r.status+'　/　证据'+r.basis),tag('p','',r.note));
 let refs=tag('div','');
 for(let [i,p,n]of r.refs.slice(0,5)){
  let j=link(ref(i,p),D.works[i].title+(p?' · '+p+' 页':'')+' ↗');j.title=n||'';refs.append(j)
 }
 b.append(refs,link('index.html#geo-'+i,'总图定位与完整依据 ↗','chip notes'));
 if(i===V.ids[0])b.open=true;special.append(b)
}
show(pos,false);
})();
