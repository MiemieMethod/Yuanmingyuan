'use strict';
(()=>{
const $=s=>document.getElementById(s), Q=(s,base=document)=>Array.from(base.querySelectorAll(s)),D=bambooDoc,
base='五竹亭/', fmt=n=>n.toLocaleString('zh-CN'), num=k=>String(k).padStart(2,'0'),
photo=k=>D.views.find(p=>p.key===k),source=k=>D.papers.find(p=>p.key===k),pic=(k,t='java')=>base+'景/'+k+'-'+t+'.webp',src=k=>base+'据/'+source(k).file,
go=(path,title)=>'<a class="navb" href="#'+path+'">'+title+'</a>',button=(tag,id,label,active=false)=>'<button data-'+tag+'="'+id+'" aria-pressed="'+active+'">'+label+'</button>',
code=(s,title='')=>'<button class="code" data-code="/function '+s+'" title="复制到游戏聊天框">'+(title?'<small>'+title+'</small> ':'')+'/function '+s+'</button>',
buttons=(tag,fn)=>Q('[data-'+tag+']').forEach(el=>{el.onclick=()=>fn(el.dataset[tag],el)}),
setOn=(tag,value)=>Q('[data-'+tag+']').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset[tag]===String(value)))),
top=(title,tools='',label='')=>'<div class="top"><div><div class="eyebrow">'+label+'</div><h1>'+title+'</h1></div><div class="tools">'+tools+'</div></div>',
options=(items,now)=>items.map(([key,label])=>'<option value="'+key+'"'+(now===key?' selected':'')+'>'+label+'</option>').join(''),
range=(id,label,min,max,val,step=1)=>'<div class="gap"></div><label for="'+id+'" class="label">'+label+'<output id="'+id+'N">'+val+'</output></label><input type="range" id="'+id+'" min="'+min+'" max="'+max+'" step="'+step+'" value="'+val+'">',
clamp=(v,a,b)=>Math.max(a,Math.min(v,b)),act=(k)=>{if(location.hash!=='#'+k)location.hash=k;else render()},
bar=()=>'<span class="sep"></span>',mn=(name,val)=>'<div><strong>'+val+'</strong><span>'+name+'</span></div>';
let cleanup=()=>{},oldLayer='java',selFit=2,wantFit='candidate',showRays=true,metaURL=null;
function copy(){
 buttons('code',async(tx,b)=>{
  try{await navigator.clipboard.writeText(tx)}
  catch(e){let i=document.createElement('textarea');document.body.appendChild(i);i.value=tx;i.select();let ok=document.execCommand('copy');i.remove();if(!ok){let r=document.createRange();r.selectNodeContents(b);let s=window.getSelection();s.removeAllRanges();s.addRange(r);return}}
  b.classList.add('ok');setTimeout(()=>b.classList.remove('ok'),1600)
 })
}
const fitPlaces=[
 ['东端亭','北扇居前，紧靠东侧树列。端亭后部用西端亭可辨的双扇作对称推定。','s8','terminal','endw'],
 ['东次亭','檐口略低于东端亭，左右各一枚六方。廊身从此处向东折向前。','six','second','side'],
 ['中亭','居中央而退得最深。门侧每樘三轮，挂落上收，两肩低卷。只从梁下看，腰窗的花心会被檐缘遮住。','middle','rosette','middle'],
 ['西次亭','内廊急转，外廊较长。西次亭正面也用六角镜，但门口比西端亭窄。','s4','west','court'],
 ['西端亭','画面右手的高亭。门内双扇之后还可见一列柱线，两侧窄口给人通行。','s2','terminal','endw']
];
function fit(){
 const f=D.fit;
 $('root').innerHTML=top('沿铜版找回五座亭',button('fit','candidate','本版',wantFit==='candidate')+button('fit','original','前版',wantFit==='original')+bar()+button('markers','dots','显示量点',showRays)+button('mag','ui','放大原图'), '第九幅　竹亭北面　/　图上左东右西')+
 '<div class="fitboard" id="board" title="单击放大，左右滑动"><div><img src="'+src('ten')+'" width="1940" style="height:auto" alt="铜版画五亭立面与北面柱脚"><svg viewBox="0 0 1940 445" id="pin" aria-hidden="true"></svg></div></div>'+
 '<div class="between" style="margin-top:9px"><div class="fitLegend"><span><b class="symbol" style="color:#af381e">○</b> 图上手量</span><span><b class="symbol" style="color:#096459">＋</b> 模型投影</span><span>量点取两根外柱的下端</span></div><div class="small">资料 200 · 文件页 12　/　取样幅面 1940 × 445</div></div>'+
 '<div class="fitnote"><div class="article"><div class="names">'+fitPlaces.map(([t],i)=>button('where',i,t,i===selFit)).join('')+'</div><div class="gap"></div><div class="measure" id="matrix"></div><p class="desc" id="words"></p><div class="actions" id="jump"></div><div class="note fine">按平面图 47 核对横向距离和纵深，再让两版各自拟合相同的十个柱脚。误差为二十个横、纵坐标残差的均方根，单位为这张裁图上的像素。画家取景可以变化，拟合相机也并非游戏站位。这个数只说明柱列在画面中的接近程度。</div></div><div class="fitpaper"><div class="plot"><img id="detailImage" alt=""><a id="detailOpen" href="#photo/middle">看同位对照 ↗</a></div></div></div>';
 const update=()=>{
   let table=f[wantFit], item=fitPlaces[selFit],row=table.rows[selFit],old=wantFit==='original';
   let lines='';
   f.observed.forEach(([l,r,b],i)=>{
    let q=table.rows[i],a=i===selFit,ink=a?'#fff8dd':'#fff6de';
    if(a&&showRays)lines+='<rect x="'+(l-16)+'" y="3" width="'+(r-l+32)+'" height="439" rx="3" fill="#fff9ec" fill-opacity=".09" stroke="#ffeab5" stroke-width="2.1" stroke-dasharray="10 8"/>';
    for(let t=0;t<2;t++){
     let x=t?r:l,[u,v]=q.predicted[t];
     lines+='<path d="M'+x+' '+b+'L'+u+' '+v+'" stroke="#fff" stroke-width="2"/><circle cx="'+x+'" cy="'+b+'" r="10.2" fill="none" stroke="'+ink+'" stroke-width="7"/><circle cx="'+x+'" cy="'+b+'" r="10.2" fill="none" stroke="#a43720" stroke-width="4"/>';
     for(let [col,w]of [[ink,8],['#006154',4.5]])lines+='<path d="M'+(u-13)+' '+v+'h26 M'+u+' '+(v-13)+'v26" stroke="'+col+'" stroke-width="'+w+'"/>';
    }
   });
   $('pin').innerHTML=showRays?lines:'';
   $('matrix').innerHTML=mn(old?'前版误差 / 像素':'本版误差 / 像素',table.RMS.toFixed(2))+mn('前后对照 / 像素',f.original.RMS.toFixed(2)+' → '+f.candidate.RMS.toFixed(2))+mn(item[0]+'中心 X',row.modelX)+mn('距方外观中轴 / 格',Math.abs(row.imageU));
   $('words').textContent=item[1];$('jump').innerHTML=go('paper/'+item[3],'看铜版局部')+go('model/'+item[4],selFit===0?'剖看同式西亭':'立体剖看')+go('paper/plan','读地盘图尺');
   $('detailImage').src=pic(item[2],old&&photo(item[2]).variants.includes('old')?'old':'java');
   $('detailImage').alt=item[0]+'实景';$('detailOpen').href='#photo/'+item[2];
   $('detailOpen').textContent=old&&!photo(item[2]).variants.includes('old')?'看本版近景 ↗':'打开对照 ↗';
   setOn('where',selFit);setOn('fit',wantFit);setOn('markers',showRays?'dots':'');
 };
 const position=()=>{let x=f.observed[selFit];$('board').scrollLeft=($('pin').clientWidth*(x[0]+x[1])/3880)-$('board').clientWidth/2};
 buttons('fit',s=>{wantFit=s;showRays=true;update()});buttons('where',s=>{selFit=+s;update();position()});
 buttons('markers',()=>{showRays=!showRays;update()});
 function magnify(){$('board').classList.toggle('big');document.querySelector('[data-mag]').textContent=$('board').classList.contains('big')?'适合窗口':'放大原图';position()}
 buttons('mag',magnify);$('board').onclick=magnify;update();position()
}
function railStrip(list,item,field,prefix,thumb){
 return '<div class="strip">'+list.map((v,i)=>'<button data-entry="'+prefix+'/'+v.key+'" class="'+(v.key===item.key?'active':'')+'" title="'+v.title+'"><img loading="lazy" src="'+thumb(v)+'" alt=""><span>'+num(i+1)+'　'+v.title+'</span></button>').join('')+'</div>'
}
function bindStrip(){buttons('entry',t=>act(t));let s=document.querySelector('.strip'),v=s?.querySelector('.active');if(v)s.scrollLeft=v.offsetLeft-s.offsetLeft-(s.clientWidth-v.offsetWidth)*.5}
function navi(list,t,kind,def){
 let a=list.indexOf(t);return '<div class="tools"><div class="btns"><button data-dir="-1" aria-label="上一张">←</button><button data-dir="1" aria-label="下一张">→</button></div><span class="mono">'+num(a+1)+' / '+num(list.length)+'</span></div>'
}
function arrows(list,t,kind){buttons('dir',d=>act(kind+'/'+list[(list.indexOf(t)+ +d+list.length)%list.length].key))}
function pan(el,mover){
 let scale=1,x=0,y=0,down=null;function paint(){let maxX=el.clientWidth*(scale-1)/2,maxY=el.clientHeight*(scale-1)/2;x=clamp(x,-maxX,maxX);y=clamp(y,-maxY,maxY);mover.style.transform='translate('+x+'px,'+y+'px) scale('+scale+')'}
 function zoom(k,rx=0,ry=0){let b=scale;scale=clamp(scale*k,1,7);x=(x-rx)*scale/b+rx;y=(y-ry)*scale/b+ry;paint()}
 el.onwheel=e=>{e.preventDefault();let b=el.getBoundingClientRect();zoom(Math.exp(-Math.sign(e.deltaY)*.16),e.clientX-b.left-b.width/2,e.clientY-b.top-b.height/2)};
 el.onpointerdown=e=>{if(e.target.closest('button,a'))return;down=[e.clientX-x,e.clientY-y];el.setPointerCapture(e.pointerId);mover.classList.add('grabbing')};
 el.onpointermove=e=>{if(!down)return;x=e.clientX-down[0];y=e.clientY-down[1];paint()};el.onpointercancel=el.onpointerup=()=>{down=null;mover.classList.remove('grabbing')};el.ondblclick=()=>{scale=1;x=y=0;paint()};
 buttons('zoom',k=>zoom(+k||1/scale))
}

function paper(key){
 const t=source(key)||D.papers[0],pts=t.points||[],origin=t.readSize;
 $('root').innerHTML=top(t.title,navi(D.papers,t),'原书对读　/　'+t.cite)+
 '<div class="pair"><div class="frame"><div id="mat" class="mat" style="touch-action:none"><div id="move" class="roll"><img class="paperImg" draggable="false" src="'+src(t.key)+'" alt="'+t.title+'"><svg id="label" preserveAspectRatio="xMidYMid meet" viewBox="0 0 '+origin.join(' ')+'"></svg></div><div class="corner">'+button('zoom','1.4','＋')+button('zoom','.72','−')+button('zoom','0','还原')+'</div></div></div>'+
 '<div class="rail"><div class="eyebrow">资料 '+t.id+'　·　文件页 '+t.page+'</div><h2>'+t.cite+'</h2><p>'+t.note+'</p><div class="actions">'+(pts.length?button('mark','on','标出量点',true):'')+go('photo/'+t.pair,'对照复原')+(t.key==='ten'?go('fit','看十柱量读'):'')+'</div><div class="note fine">滚轮放大，拖动看局部。<br>原稿裁切 '+(t.rect?'左上及右下坐标 '+t.rect.join(' / '):'保留全幅')+'<br>裁切前后按原比例缩放，量读依据原稿像素。<br><a class="fwd" target="_blank" href="'+src(t.key)+'">单独打开裁片 ↗</a></div><div class="rows">'+D.papers.map((p,j)=>button('row',p.key,'<span class="mono">'+num(j+1)+'</span>'+p.title,t.key===p.key)).join('')+'</div></div></div>';
 let w=origin[0]/450;
 $('label').innerHTML=pts.map(([x,y,l],j)=>{let s=j%2?1:-1;return '<g transform="translate('+x+' '+y+') scale('+w+')"><circle r="4.4" stroke="#f8ecce" stroke-width="1.55" fill="#ac3f21"/><path d="M0 0l15 -31h12" stroke="#a43f2a" fill="none"/><rect x="7" y="-54" width="'+(l.length*12+9)+'" height="18" rx="2" fill="#673524"/><text x="11" y="-41" font-size="11" fill="white">'+l+'</text></g>'}).join('');
 buttons('mark',(_,b)=>{b.setAttribute('aria-pressed',String(!$('label').classList.toggle('hide')))});buttons('row',t=>act('paper/'+t));arrows(D.papers,t,'paper');pan($('mat'),$('move'))
}
const captions={java:'Java 细部',site:'总装方块',old:'前版',dusk:'入夜'};
function view(key){
 let t=photo(key)||D.views[0],papers=D.papers.filter(q=>q.pair===t.key),idx=/^s\d+$/.test(t.key)?+t.key.slice(1):0,stop=idx?D.stops[idx-1]:null;
 let peers={plate:'court',middle:'middle',six:'side',waist:'middle',ribbon:'court','air-five':'court','air-isle':'tower','air-axis':'flow','east-plan':'east',south:'tower'};
 let gl=peers[t.key]||['','court','endw','court','court','middle','middle','middle','court','flow','flow','tower','jetty','jetty','east','east','tower','tower','east'][idx];
 let opts=t.variants.slice(1);
 let mode=opts.includes(oldLayer)?oldLayer:opts[0]||'java';
 let fraction=mode==='old'||mode==='site'?.36:mode==='dusk'?.48:0;
 $('root').innerHTML=top(t.title,navi(D.views,t),stop?'步行机位　'+num(idx)+' / 18':'细部与鸟瞰　/　同一位置取景')+
 '<div class="pair"><div><div class="mat frame" id="compare" style="touch-action:pan-y;cursor:ew-resize"><img draggable="false" src="'+pic(t.key)+'" alt="'+t.title+'"><div id="over" class="fuse"><img id="other" draggable="false" alt=""></div><div class="shutter" id="line"></div><div class="stagehead" id="legend"></div></div>'+
 '<div class="between caption"><div class="tools" id="opts">'+opts.map(k=>button('variant',k,captions[k],mode===k)).join('')+'</div><a id="full" class="fwd small" target="_blank">打开大图 ↗</a></div><div id="slide">'+range('divide','左侧为对照层，右侧为本版日景',0,100,Math.round(fraction*100))+'</div></div>'+
 '<div class="rail"><select aria-label="选择视角" id="choose">'+options(D.views.map((p,i)=>[p.key,num(i+1)+'　'+p.title]),t.key)+'</select><div class="gap"></div><p>'+t.note+'</p><div class="fine">相机　'+t.eye.map(k=>+k.toFixed(2)).join(' / ')+'<br>水平视角　'+t.deg+'°　·　'+t.width+' × '+t.height+'</div>'+
 (stop?'<div class="note"><div class="eyebrow">游戏内到访</div>'+code('ymy:bamboo/p'+idx)+'<p class="fine">脚面　'+stop.feet.join(' / ')+'<br>水平角 '+stop.yaw+'°　俯仰 '+stop.pitch+'°</p>'+go('walk/'+stop.route,'前往步道 '+stop.route)+'</div>':'')+
 '<div class="note actions">'+go('model/'+gl,'剖开模型')+papers.map(q=>go('paper/'+q.key,q.title)).join('')+'</div><div class="note fine">总装方块展示通用积木结构。Java 版还原较细的竹股与镶饰。前版对照采用第 30 版同角度的方块层。入夜效果由离线光照估算。</div></div></div>'+railStrip(D.views,t,'title','photo',v=>pic(v.key));
 $('compare').style.setProperty('--ratio',t.width/t.height);
 const set=v=>{
  fraction=clamp(v,0,1);let val=Math.round(fraction*100);
  $('divide').value=val;$('divideN').textContent=val+'%';$('over').style.clipPath='inset(0 '+(100-val)+'% 0 0)';
  $('line').style.left=val+'%';$('line').hidden=!val||val===100;
  $('legend').textContent=(val?captions[mode]+(val===100?'':'　|　'):'')+(val!==100?'本版日景':'');
  $('full').href=pic(t.key,val>50?mode:'java');$('full').textContent='打开'+(val>50?captions[mode]:'日景')+'大图 ↗';
 };
 function change(k,v){mode=k;setOn('variant',k);$('other').src=pic(t.key,k);$('other').alt=captions[k];set(v)}
 buttons('variant',(k)=>{oldLayer=k;change(k,k===mode&&fraction>0?0:.5)});
 $('divide').oninput=e=>set(+e.target.value/100);
 const mask=$('compare'),from=e=>{let a=mask.getBoundingClientRect();return (e.clientX-a.left)/a.width};
 if(opts.length){
  mask.onpointerdown=e=>{mask.setPointerCapture(e.pointerId);set(from(e))};
  mask.onpointermove=e=>{if(mask.hasPointerCapture(e.pointerId))set(from(e))};
  mask.ondblclick=()=>set(.5)
 }else{$('slide').hidden=true;mask.style.cursor='auto'}
 change(mode,fraction);$('choose').onchange=e=>act('photo/'+e.target.value);arrows(D.views,t,'photo');bindStrip()
}
function walks(key){
 const t=D.paths.find(k=>k.no===+key)||D.paths[0],n=t.no,stops=D.stops.map((a,i)=>({...a,i:i+1})).filter(p=>p.route===n);
 let xs=t.pts.map(p=>p[0]),zs=t.pts.map(p=>p[2]),ys=t.pts.map(p=>p[1]),x0=Math.min(...xs),x1=Math.max(...xs),z0=Math.min(...zs),z1=Math.max(...zs),Y=Math.min(...ys),H=Math.max(...ys),w=x1-x0,h=z1-z0;
 let scale=Math.min(830/(w||1),415/(h||1)),xy=(x,z)=>[(x-x0-w/2)*scale+490,(z-z0-h/2)*scale+263],point=p=>xy(p[0],p[2]),poly=t.pts.map(p=>point(p).join(',')).join(' ');
 let grid='';let step=scale<4?20:scale<10?10:scale<20?5:scale<40?2:1;
 for(let x=Math.ceil(x0/step)*step;x<=x1;x+=step){let u=xy(x,0)[0];grid+='<path d="M'+u+' 37V488" stroke="#cdd4c5"/><text x="'+u+'" y="509" text-anchor="middle">'+x+'</text>'}
 for(let z=Math.ceil(z0/step)*step;z<=z1;z+=step){let v=xy(0,z)[1];grid+='<path d="M61 '+v+'H937" stroke="#cdd4c5"/><text x="49" y="'+(v+5)+'" text-anchor="end">'+z+'</text>'}
 let trackH=t.pts.map(([x,y],i)=>[60+870*i/t.steps,605-58*(y-Y)/(H-Y||1)]).map(p=>p.join(',')).join(' ');
 let flags=stops.map(p=>{let [u,v]=point(p.feet);return '<a href="#photo/s'+p.i+'" aria-label="'+p.label+'"><g transform="translate('+u+' '+v+')"><circle r="14" fill="#f6f1de" stroke="#19483c" stroke-width="2.6"/><text y="5" font-size="14" text-anchor="middle">'+num(p.i)+'</text></g></a>'}).join('');
 $('root').innerHTML=top(t.name,button('dir','0','去程',true)+button('dir','1','回程'),'第 '+n+' 线　/　'+t.steps+' 步　/　'+t.ends.join('　—　'))+
 '<div class="pair"><div><div class="mat frame" id="draw"><svg viewBox="0 0 980 635" fill="#657369" style="font:14px Consolas,monospace" role="img" aria-label="从北向上看平面足迹和下方高程曲线">'+grid+
 '<text x="931" y="26" font-size="17" font-weight="bold">N ↑</text><text x="61" y="25">X →　Z ↓</text><text x="483" y="27" text-anchor="middle">每格网 '+step+' 步</text>'+
 '<g stroke-linejoin="round" stroke-linecap="round" fill="none"><polyline points="'+poly+'" stroke="#fbf8eb" stroke-width="11"/><polyline points="'+poly+'" stroke="#1c5949" stroke-width="6"/><polyline id="past" stroke="#c05b37" stroke-width="5"/></g>'+
 '<g><text x="60" y="550">Y '+H+'</text><text x="12" y="611">Y '+Y+'</text><path d="M60 605H930" stroke="#bfc7b6"/><polyline fill="none" stroke="#456655" stroke-width="3" points="'+trackH+'"/><circle r="6" fill="#bb4f2f" id="high"/></g>'+flags+'<circle id="now" r="9" fill="#c9532d" stroke="#fff" stroke-width="3" pointer-events="none"/></svg></div>'+
 '<div class="caption between"><span class="fine">正北朝上　·　曲线为脚面高程'+(stops.length?'　·　圈号可看同位图':'')+'</span><span class="mono" id="coords"></span></div>'+
 '<div class="between"><div class="btns"><button id="prev">−1</button><button id="play">逐步走</button><button id="next">＋1</button></div><output id="step"></output></div><input id="at" type="range" aria-label="前进步数" min="0" max="'+t.steps+'" value="0"></div>'+
 '<div class="rail"><select id="route" aria-label="选择路线">'+options(D.paths.map(q=>[q.no,q.no+'　'+q.name]),n)+'</select><div class="gap"></div><h2 id="heading"></h2><p id="tip"></p><div class="eyebrow">游戏内启动本方向路标</div><div id="tp"></div><div class="note fine">'+t.note+'</div><div class="actions">'+stops.map(s=>go('photo/s'+s.i,num(s.i)+' '+s.label)).join('')+'</div><div class="note"><div class="eyebrow">备选　流香渚乘舟</div><p class="fine">从渚北放船，出湾后向北。绕过长桥北侧，转向东南靠北码头。离船后走第 279 线七步上阶。面向船来处，贴西沿直行需要两次跳跃。</p>'+code('ymy:boat/b12')+code('ymy:boat/embark12')+code('ymy:boat/take')+go('walk/279','北埠七步')+'</div></div></div>'+
 '<div class="note small">往返使用同一条逐格复验的脚面轨迹。平面上重合的部分可能是不同楼层。选择序号、方向和步数后可读实际坐标。</div>';
 let rev=0,k=0,job=0;
 const move=value=>{
  k=clamp(value,0,t.steps);let idx=rev?t.steps-k:k,p=t.pts[idx],[u,v]=point(p),d=$('now'),e=$('high');
  d.setAttribute('cx',u);d.setAttribute('cy',v);e.setAttribute('cx',60+870*idx/t.steps);e.setAttribute('cy',605-58*(p[1]-Y)/(H-Y||1));
  $('past').setAttribute('points',(rev?t.pts.slice(idx):t.pts.slice(0,idx+1)).map(q=>point(q).join(',')).join(' '));
  $('coords').textContent='X '+p[0]+'　Y '+p[1]+'　Z '+p[2];$('step').textContent=k+' / '+t.steps+' 步';$('at').value=k;
 };
 function halt(){clearInterval(job);job=0;if($('play'))$('play').textContent='逐步走'}
 function change(dir){halt();rev=+dir;setOn('dir',dir);$('heading').textContent=t.ends[rev]+' → '+t.ends[1-rev];$('tip').textContent=t.tips[rev];$('tp').innerHTML=code('ywalk:go/'+(2*n-1+rev));copy();move(0)}
 $('route').onchange=e=>act('walk/'+e.target.value);$('at').oninput=e=>{halt();move(+e.target.value)};
 $('prev').onclick=()=>{halt();move(k-1)};$('next').onclick=()=>{halt();move(k+1)};
 $('play').onclick=()=>{if(job){halt();return}if(k===t.steps)move(0);$('play').textContent='暂停';job=setInterval(()=>{move(k+1);if(k===t.steps)halt()},t.steps<=24?400:140)};
 buttons('dir',change);change(0);cleanup=halt;
}
const modelNotes={
 court:[62,8,104,169,31,70,16,26,'两翼向北包拢，中亭退后。面北的竹编和檐口可以整体向前移出查看。','plate','plan'],
 middle:[23.65,7.35,22.4,169,16,23,8,19,'先从北面看两列三圆花，再旋到侧面，把竹饰向外移。降低剖切高度，可以看见重檐之间的空腔。','middle','rosette'],
 side:[23,8.6,18,167,17,22,8,20,'门侧为六方中心，横披下端有折角。西次亭相对而设。','six','second'],
 endw:[25,9.7,20,165,19,24,8,24,'西端亭南口有双扇。截去上半，可见扇后通路与木骨。','s2','terminal'],
 screen:[26,6.5,98,177,13,60,6,17,'只显示九处北向装配。空白对应原来的通口、柱间和方块支承。转动可分辨前后高差。','ribbon','west'],
 tower:[64,19,67,-27,28,58,16,56,'二、三层的脚面分别高出首层十一格和二十二格。将剖面降至座面附近，可看到主阁西梯、东梯与四面抱厦。','south','paint'],
 east:[53,6,65,76,38,47,9,36,'东西台阶相对。开启平面视角，再降低高度到台面以上，可查三间的门位和半月台碑。','east-plan','eastern'],
 jetty:[76,4,99,161,42,71,5,40,'北埠外面是来船方向。降至阶面附近，查看西岸石沿和旁边的缓阶。','s13','compare'],
 flow:[55,5,79,61,34,53,5,34,'长桥西头的岸亭。左沿石路通往渚北的放船处，转动到北侧可看到下岸的三级铺面。','s9','jetty']
};
function model(key){
 if(!D.rooms[key])key='middle';
 let b=D.rooms[key],p=modelNotes[key],rad=Math.PI/180,ready=false,dead=false,raf=0,paint,cv,s,fail=false;
 let frameHeight=key==='tower'?'首层、二楼、三楼分别为 76、87、98 格':'切去指定高度以上的构件';
 let layers=Object.keys(b.layers).map(Number).filter(k=>k<10);
 let has=b.parts>0;
 $('root').innerHTML=top(b.title,go('photo/'+p[9],'同位实景')+go('paper/'+p[10],'对读原图'),'从存档提取　/　自由旋转与剖切')+
 '<div class="pair"><div><div class="mat frame" id="room"><canvas id="plane" aria-label="可旋转与分层剖切的方块模型"></canvas><div id="tip" class="stagehead"></div><div class="corner">'+button('cam','reset','复位')+button('cam','north','北面')+button('cam','plan','平面')+button('cam','south','南面')+button('cam','minus','−')+button('cam','more','＋')+'</div></div>'+
 '<div class="caption small">拖动旋转，滚轮缩放，按住 Shift 拖动平移。双击画布复位。外观及明暗按存档材质近似着色。</div></div>'+
 '<div class="rail"><select id="space" aria-label="选择剖看范围">'+options(Object.entries(D.rooms).map(([k,v])=>[k,v.title]),key)+'</select><div class="gap"></div><div class="measure">'+mn('可见范围构件',fmt(b.n))+mn('其中竹饰',fmt(b.parts))+'</div><p>'+p[8]+'</p><div class="note">'+range('ceil','剖切高度　Y',Math.round(b.org[1])+1,Math.round(b.org[1])+p[7],Math.round(b.org[1])+p[7])+
 '<div class="label">'+frameHeight+'</div><div class="actions">'+(key==='tower'?button('level','80','首层')+button('level','90','二层')+button('level','101','三层'):button('level',has?'74':'84',has?'门洞层':'台面层'))+button('level','all','完整')+'</div></div>'+
 (has?'<div class="note">'+range('offset','北向竹饰前移 / 格',0,6,0,.25)+'<div class="actions">'+button('part','-1','合看',true)+button('part','-2','只看竹饰')+(key==='screen'?'':button('part','-3','只看方块'))+'</div><div class="gap"></div><div class="fine">选一层高亮，点第二次取消。</div><div class="layer">'+layers.map(i=>button('lit',i,D.layers[i])).join('')+'</div></div>':'')+
 '<div class="note">'+range('sun','光照方位',-180,180,142)+'<div class="actions">'+button('look','dark','夜色')+button('look','edge','方块描边',true)+'</div></div></div></div>'+
 '<div class="strip">'+Object.entries(D.rooms).map(([k,r])=>'<button data-room="'+k+'" class="'+(key===k?'active':'')+'"><img loading="lazy" src="'+pic(modelNotes[k][9])+'" alt=""><span>'+r.title+'</span></button>').join('')+'</div>';
 cv=$('plane');
 function fallback(){
  if(!dead&&!fail){fail=true;$('room').insertAdjacentHTML('afterbegin','<img style="z-index:1" src="'+pic(p[9])+'" alt="对应实景"><div class="warn">此处需要 WebGL 2。可先看同位实景和原图。</div>')}
 }
 function draw(){if(dead||fail||!ready)return;cancelAnimationFrame(raf);raf=requestAnimationFrame(()=>{if(dead)return;try{paint(s,!!drag);$('tip').textContent=b.title+'　·　Y ≤ '+Math.round(b.org[1]+s.maxY)+(s.lit>=0?'　·　'+D.layers[s.lit]:'')}catch(e){console.error(e);fallback()}})}
 let drag=null;
 function fullSpan(){return Math.max(p[0],p[2]/Math.max(.47,cv.clientWidth/cv.clientHeight))}
 function reset(){
  s={key,angle:p[3]*rad,pitch:p[4]*rad,focus:[0,p[1],0],span:fullSpan(),centerY:p[6],lightRadius:p[5],split:0,lit:-1,part:-1,light:(key==='tower'?-32:142)*rad,maxY:p[7],dark:false,detail:1};
  for(let [k,num]of [['ceil',p[7]+b.org[1]],['offset',0],['sun',key==='tower'?-32:142]])if($(k)){$(k).value=num;$(k+'N').textContent=num}
  setOn('part',-1);setOn('lit',-1);setOn('look','edge');setOn('level','all');draw()
 }
 function zoom(a){s.span=clamp(s.span*a,1.6,320);draw()}
 function pose(k){
  if(k==='reset'){reset();return}
  if(k==='minus'||k==='more'){zoom(k==='minus'?1.22:.82);return}
  s.angle=k==='north'?Math.PI:0;s.pitch=k==='plan'?Math.PI/2:0;s.focus=[0,p[1],0];s.span=k==='plan'?Math.max(fullSpan(),key==='court'?76:key==='middle'||key==='side'?16:p[0]):fullSpan();draw()
 }
 function height(y){s.maxY=+y-b.org[1];$('ceilN').textContent=y;draw()}
 buttons('level',k=>{setOn('level',k);let y=(k==='all'?p[7]+b.org[1]:+k);$('ceil').value=y;height(y);
  if(k!=='all'){s.pitch=1.2;s.angle=0;s.focus=[0,key==='tower'?Math.max(1,s.maxY-4):2,0];s.span=key==='tower'?51:Math.max(fullSpan(),p[2]*.74)}else{s.focus=[0,p[1],0];s.span=fullSpan()}draw()});
 $('ceil').oninput=e=>{setOn('level','');height(e.target.value)};
 if($('offset'))$('offset').oninput=e=>{s.split=+e.target.value;$('offsetN').textContent=s.split;if(s.split>0&&Math.abs(Math.sin(s.angle))<.2)s.angle=2.59;draw()};
 buttons('part',k=>{s.part=+k;setOn('part',k);draw()});
 buttons('lit',k=>{s.lit=s.lit===+k?-1:+k;setOn('lit',s.lit);if(s.part===-3){s.part=-1;setOn('part',-1)}draw()});
 $('sun').oninput=e=>{s.light=+e.target.value*rad;$('sunN').textContent=e.target.value+'°';draw()};
 buttons('look',(k,u)=>{let v=u.getAttribute('aria-pressed')!=='true';u.setAttribute('aria-pressed',v);if(k==='dark'){s.dark=v;$('room').classList.toggle('night',v)}else s.detail=v?1:0;draw()});
 buttons('cam',k=>{if(k==='reset')$('room').classList.remove('night');pose(k)});buttons('room',k=>act('model/'+k));
 $('space').onchange=e=>act('model/'+e.target.value);
 let strip=document.querySelector('.strip'),spot=strip.querySelector('.active');strip.scrollLeft=spot.offsetLeft-strip.offsetLeft-(strip.clientWidth-spot.offsetWidth)*.5;
 cv.ondblclick=()=>{$('room').classList.remove('night');reset()};
 cv.onpointerdown=e=>{drag=[e.clientX,e.clientY,e.shiftKey||e.button===2];cv.setPointerCapture(e.pointerId)};
 cv.oncontextmenu=e=>e.preventDefault();
 cv.onpointermove=e=>{if(!drag)return;let [x,y,pan]=drag,dx=e.clientX-x,dy=e.clientY-y;drag=[e.clientX,e.clientY,pan];
  if(pan){let a=s.angle,h=s.pitch,t=s.span/cv.clientHeight;s.focus[0]-=(Math.cos(a)*dx+Math.sin(a)*Math.sin(h)*dy)*t;s.focus[2]+=(Math.sin(a)*dx-Math.cos(a)*Math.sin(h)*dy)*t;s.focus[1]+=dy*Math.cos(h)*t}
  else{s.angle-=dx*.008;s.pitch=clamp(s.pitch+dy*.008,-1.18,Math.PI/2)}draw()};
 cv.onpointerup=cv.onpointercancel=()=>{drag=null;draw()};cv.onwheel=e=>{e.preventDefault();zoom(Math.exp(.116*Math.sign(e.deltaY)))};
 let last=fullSpan();function resize(){if(!ready||dead)return;if(s.span===last)s.span=fullSpan();last=fullSpan();draw()}
 window.addEventListener('resize',resize);
 cleanup=()=>{dead=true;cancelAnimationFrame(raf);window.removeEventListener('resize',resize);if(ready){const g=cv.getContext('webgl2');g?.getExtension('WEBGL_lose_context')?.loseContext()}};
 reset();try{paint=bambooGL(cv,D.rooms,fallback);ready=true;draw()}catch(e){console.error(e);fallback()}
}
function render(){
 cleanup();cleanup=()=>{};
 let [section,key]=location.hash.slice(1).split('/');
 if(!['fit','model','photo','paper','walk'].includes(section))section='fit';
 Q('nav a').forEach(a=>{a.classList.toggle('on',a.hash.startsWith('#'+section));if(a.classList.contains('on'))a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
 ({fit,model,photo:view,paper,walk:walks})[section](key);copy();
 window.scrollTo(0,0);
}
window.addEventListener('hashchange',render);render()
})();
