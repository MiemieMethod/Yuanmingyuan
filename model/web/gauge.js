'use strict';
(() => {
const D=GAUGE, A=D.areas, P='戏场复尺/', $=id=>document.getElementById(id);
const G=['a','b','c'], modes=['同位比较','逐格平面','原图校读'], keys=['cut','map','paper'];
const press=(v)=>' aria-pressed="'+v+'"',button=(s,id,v,h='')=>'<button id="'+id+'"'+(v===undefined?'':press(v))+(h?' title="'+h+'"':'')+'>'+s+'</button>';
const labels=['两座扮戏楼','从前檐望台口','殿心与台心'],cnames=['九间楼','看戏殿','方台和扮戏房'];
const mapTitles=[['五间楼南檐','九间楼北檐'],['看戏殿前檐','戏台台口'],['正殿中心','方台中心']];
let a=A[0],idx=0,mode=0,shot=0,cap=0,layer=1,prior=false,pins=true,arrows=false,march=false,step=0,reverse=false,pace,toast;
let plate=0,scale=1,dx=0,dy=0,drag=null;
const on=(id,fn)=>{$(id).onclick=fn},attr=(id,s,t)=>$(id).setAttribute(s,t);
const set=(id,str)=>{$(id).textContent=str},put=(id,str)=>{$(id).innerHTML=str};
function link(id,href,t){$(id).href=href;if(t)set(id,t)}
function show(msg){clearTimeout(toast);set('flash',msg);$('flash').hidden=false;toast=setTimeout(()=>$('flash').hidden=true,3500)}
async function copy(t){
 let ok=false;
 try{await navigator.clipboard.writeText(t);ok=true}catch{}
 if(!ok){const r=document.createElement('textarea');r.style.cssText='position:fixed;left:0;bottom:0;opacity:0';document.body.append(r);r.value=t;r.select();try{ok=document.execCommand('copy')}catch{} r.remove()}
 if(ok)show('已复制　'+t);else window.prompt('选中并复制这行游戏指令',t)
}
function go(i,j=mode){
 const u='#'+G[i]+'/'+keys[j];
 if(location.hash!==u)location.hash=u;else render()
}
function buttons(){
 put('gardens',A.map((s,k)=>'<a href="#'+s.key+'/'+keys[mode]+'" '+(k===idx?'aria-current="page"':'')+'><em>0'+(k+1)+'</em><span class="park">'+s.garden+'</span><b>'+s.name+'</b><span>'+(s.distance+s.moved)+' → '+s.distance+' 格</span></a>').join(''));
 put('modes',modes.map((s,k)=>button(s,'tab'+k,mode===k)).join(''));
 modes.forEach((_,k)=>on('tab'+k,()=>go(idx,k)));
}
function photo(j){
 shot=j;
 let s=a.views[j], file=P+'s'+a.view[j]+'-java.webp';
 put('ang',a.views.map((p,k)=>button(p.label,'photo'+k,k===j)).join(''));
 on('photo0',()=>photo(0));on('photo1',()=>photo(1));
 $('view').src=file;$('view').alt=s.label;
 set('viewNote',s.caption);
 link('full',file);
 on('full',e=>{e.preventDefault();pop(file,s.label+'　·　'+s.feet.join(' / '))});
 put('command',button('复制到此处的指令','copyPos')+button('复制复尺菜单','copyMenu'));
 $('copyPos').className='hot';
 on('copyPos',()=>copy('/function ymy:theatre/p'+a.view[j]));
 on('copyMenu',()=>copy('/function ymy:measure/'+a.key))
}
function pop(f,t){
 $('big').src=f;$('big').alt=t;set('popLabel',t);
 $('zoom').showModal()
}
function sidebar(){
 set('area',a.garden+'　/　'+labels[idx]);
 set('name',a.name);set('what',a.loc);
 put('span','<del>'+(a.distance+a.moved)+'</del><em>→</em><strong>'+a.distance+'</strong><span class="unit">格</span><span>约 '+(a.distance/2)+' 米</span>');
 set('axis','中线 X '+a.x+'　·　北 Z '+a.z[0]+'　·　南 Z '+a.z[1]);
 set('why',a.why);photo(shot);
 link('cut','三园戏台.html#stage/'+['both','double','opera'][idx]);
 link('walk','三园步行.html#'+a.walk,a.walk+'　'+a.track.name+' ↗');
 set('len',a.steps+' 步');
 link('chain','#'+a.key+(mode===2?'/cut':'/paper'),mode===2?'回到版本比较':'对照原件');
 link('route','#'+a.key+'/map','沿路看脚位');
 on('route',e=>{e.preventDefault();prior=false;arrows=true;go(idx,1)})
}
function explain(title,words,math='',img=''){
 put('evidence','<h3>'+title+'</h3><p>'+words+'</p>'+(math?'<code>'+math+'</code>':'')+(img?'<a target="_blank" rel="noopener" href="'+P+img+'"><img alt="量距所据图尺，点开看大图" src="'+P+img+'"></a>':''))
}
function layout(){
 const old=$('split').value/10;
 $('prev').style.clipPath='inset(0 '+(100-old)+'% 0 0)';
 $('bar').style.left=old+'%';$('bar').hidden=old===0||old===100;
 $('oldTag').hidden=old<22;$('nowTag').hidden=old>78;
 attr('split','aria-valuetext','旧图占 '+Math.round(old)+'%，本版占 '+Math.round(100-old)+'%')
}
function compare(){
 const photo=k=>P+a.key+'-'+k+'-'+cap+'.webp';
 $('now').src=photo(1);$('prev').src=photo(0);
 set('oldTag','第 33 版　'+(a.distance+a.moved)+' 格');set('nowTag','本版　'+a.distance+' 格');
 layout();
 put('options','<div class="group">'+button('檐下剖切','floor',!cap)+button('上层剖切','roof',!!cap)+'</div><div class="group">'+button('只看旧位','was')+button('对比','both')+button('只看本版','is')+'</div>'+button('放大本版','large'));
 on('floor',()=>{cap=0;compare()});on('roof',()=>{cap=1;compare()});
 for(const [k,p] of [['was',1000],['both',462],['is',0]])on(k,()=>{$('split').value=p;layout()});
 on('large',()=>pop(photo(1),a.name+'　·　截面上界 Y '+(cap?88:[75,76,77][idx])));
 set('caption','左右拖动比较同一位置。图左偏上为北，右下为南。保留到 Y '+(cap?88:[75,76,77][idx])+'，局部切口会露出梁架。');
 link('more',$('cut').href,'转动立体模型 ↗');
 const info=[
 ['六格中能走几格','两根檐柱相隔六格，柱间有五列空位。南北两侧各有一格台沿，正中留下三列石路。明间向南下一级，九间楼的地坪较低。','南檐 1367　／　石路 1369–1371　／　北檐 1373'],
 ['沿同一条轴量','看戏殿台基伸出柱外。如果从台明的南缘起量，到台口约十四格。以檐柱为准，则应再加约两格。两道细线之间取中值，保留近似读数。','前檐 1368　／　台口 1384　／　看戏殿南移 12 格'],
 ['把尺放在明间','这次只改南北关系。东西两翼在旧模型中拉得较开，正殿进深也有压缩。把整座院子按一条横距等比放大，方台会偏南。','殿心 2440　／　台心 2474　／　扮戏房心 2488']
 ][idx];explain(...info)
}
const hue=['','#cfcbbe','#c6ad8b','#726557','#81afa6','#826044','#a63c26','#91b6bd'];
function draw(){
 const [x0,,z0,x1,,z1]=a.bounds,r=a.track.path;
 let X=Math.min(x0,...r.map(t=>t[0])), Z=Math.min(z0,...r.map(t=>t[2])),w=Math.max(x1,...r.map(t=>t[0]+1))-X,h=Math.max(z1,...r.map(t=>t[2]+1))-Z;
 const b=prior?a.before:a.read;
 const v=prior?a.old:a.z,other=prior?a.z:a.old;
 const m=idx===0?23:22;
 const width=w+m+8,H=h+8,fs=width/31;
 const bars=b[layer?'body':'floor'],cx=a.x-X+.5;
 let s='<svg role="img" aria-label="北向在上的方块截面，间距 '+(v[1]-v[0])+' 格" viewBox="-4 -4 '+width+' '+H+'" xmlns="http://www.w3.org/2000/svg">';
 s+='<defs><pattern id="net" width="1" height="1" patternUnits="userSpaceOnUse"><path d="M0 1V0H1" fill="none" stroke="#9e9a83" stroke-width=".055"/></pattern></defs>';
 s+='<rect width="'+w+'" height="'+h+'" fill="#f9f6eb"/>';
 let paths=Array(8).fill('');
 bars.forEach((t,k)=>{
   let j=0;
   while(j<t.length){let i=j,v=+t[j++];while(t[j]===t[i])j++;
     if(v)paths[v]+='M'+(i+x0-X)+' '+(k+z0-Z)+'h'+(j-i)+'v1h-'+(j-i)+'Z'
   }
 });
 paths.forEach((p,k)=>{if(p)s+='<path d="'+p+'" fill="'+hue[k]+'"/>'});
 s+='<rect width="'+w+'" height="'+h+'" fill="url(#net)"/>';
 function line(x,y,u,v,c,d=0,k=.23){s+='<path d="M'+x+' '+y+'L'+u+' '+v+'" stroke="'+c+'" stroke-width="'+k+'" '+(d?'stroke-dasharray="'+d+' '+d+'"':'')+'/>'}
 function label(x,y,t,col='#154639',size=fs){s+='<text font-size="'+size+'" x="'+x+'" y="'+y+'" fill="'+col+'">'+t+'</text>'}
 line(cx,0,cx,h,'#265845',.7);
 const y=v[0]-Z+.5,Y=v[1]-Z+.5,tx=w+2;
 const moved=idx===1?0:1;
 const past=other[moved]-Z+.5;
 if(pins){
   line(0,past,w+.6,past,'#315849',.8,.47);
   line(tx,y,tx,Y,'#a63722',0,.42);
   [y,Y].forEach((n,j)=>{
     line(0,n,tx+1,n,'#963622',0,.34);
     label(tx+2,n+.85,'Z '+v[j],'#8a3324',fs*.94);
   });
   for(const [x,,z]of b.pins)s+='<circle cx="'+(x-X+.5)+'" cy="'+(z-Z+.5)+'" r=".71" fill="#ae3821" stroke="#fff9ec" stroke-width=".22"/>';
 }
 label(w+2.8,3,'北 ↑','#244b3a',fs*1.05);
 label(w+2,h-5,(Y-y)+' 格','#8b3725',fs*1.32);label(w+2,h-.4,'约 '+(Y-y)/2+' 米','#264f44',fs*.86);
 s+='<g id="onward"></g></svg>';put('plot',s);
 $('travel').hidden=!arrows;$('track').max=a.steps;$('track').value=step;
 function redraw(){
   let t=reverse?r.slice().reverse():r;
   const p=p=>(p[0]-X+.5)+','+(p[2]-Z+.5);
   const at=t[step];
   if(arrows)put('onward','<polyline points="'+t.map(p).join(' ')+'" fill="none" stroke="#fffafe" stroke-width="1.32"/><polyline points="'+t.map(p).join(' ')+'" fill="none" stroke="#25595b" stroke-dasharray=".79 .62" stroke-width=".72"/><polyline points="'+t.slice(0,step+1).map(p).join(' ')+'" fill="none" stroke="#006a78" stroke-width=".75"/><circle cx="'+(at[0]-X+.5)+'" cy="'+(at[2]-Z+.5)+'" r="1.25" fill="#f1b53c" stroke="#342818" stroke-width=".32"/>');
   set('at','X '+at[0]+'　Y '+at[1]+'　Z '+at[2]);
   set('progress',step+' / '+a.steps+' 步');$('track').value=step;
   set('reverse',reverse?'切到去程':'切到回程');
   set('play',march?'暂停':step===a.steps?'从头走':'走一遍');
   if(arrows)set('caption',a.track.tips[reverse?1:0]);
   link('more','三园步行.html#'+a.walk+(reverse?'-back':''),'完整路线 ↗')
 }
 $('track').oninput=()=>{stop();step=+$('track').value;redraw()};
 on('reverse',()=>{stop();reverse=!reverse;step=0;redraw()});
 on('play',()=>{
  if(march){stop();redraw();return}
  if(step===a.steps)step=0;
  march=true;redraw();
  pace=setInterval(()=>{step++;if(step>=a.steps)stop();redraw()},85)
 });
 redraw()
}
function stop(){clearInterval(pace);march=false}
function plan(){
 stop();put('options','<div class="group">'+button('旧位','prior',prior)+button('本版','actual',!prior)+'</div><div class="group">'+button('柱身','hi',!!layer)+button('地面','lo',!layer)+'</div>'+button('量线','pins',pins)+button('走路线','trace',arrows));
 on('prior',()=>{prior=true;arrows=false;plan()});on('actual',()=>{prior=false;plan()});
 on('hi',()=>{layer=1;plan()});on('lo',()=>{layer=0;plan()});
 on('pins',()=>{pins=!pins;plan()});on('trace',()=>{prior=false;arrows=!arrows;step=0;plan()});
 const ys=prior?a.old:a.z,moved=idx===1?0:1;
 set('caption',(layer?'檐下 Y 72–74':'脚下 Y 68–71')+'，一小格对应一方块。'+(pins?'红线标当页距离，绿虚线标另一版的'+cnames[idx]+'位置。':'木料用棕色，玻璃用青色，红柱用朱色。'));
 const pts=(prior?a.before:a.read).pins;
 explain((prior?'旧位':'本版')+'的量法',[
  '数五间楼南面六根柱和九间楼北面十根柱。两条轴线分别穿过相向的两排檐柱，方向与天沟平行。',
  '从看戏殿明间两侧的柱心向南量至戏台前檐两根大柱。图上红点为从存档读取的柱位。',
  '取殿前后廊柱线的中点，再取方台南北边的中点。以屋顶正中的顶石和下层台板交叉检查。'
 ][idx],mapTitles[idx][0]+' '+ys[0]+'　→　'+mapTitles[idx][1]+' '+ys[1]+'　·　'+pts.length+' 处校核点');
 draw()
}

// 原件图层保留裁片本身像素。量线可关掉，拖动、缩放只作用于视口。
const papers=[
 D.readings.map((r,j)=>{
   const pair=r.oppositePillars, fig=r.figure, sec=fig===168;
   const mid=v=>pair.reduce((acc,q)=>acc+q[v],0)/pair.length;
   let guides=[],x=[762,286,651,536,615,0][j];
   const from=r.reference[0],to=r.reference[1];
   if(sec)guides=[[mid(0),706,mid(1),706,0]];
   else{
     for(let i=0;i<2;i++)guides.push([x-137,mid(i),x+137,mid(i),2]);
     guides.push([x,mid(0),x,mid(1),0]);
     guides.push(j===1?[407,from,407,to,1]:[from,[565,0,198,183,152][j],to,[565,0,198,183,152][j],1])
   }
   const names=['道光十八年准样','九间扮戏楼底样','第一层排架','天沟与横架','上层柱列','纵向复原剖面'];
   const why=['五间楼的南门正对九间楼，台沿间画出东西蹬踏。三处的墨线间距并不相同。','图纸方向与准样相反。九间楼在上，取其进深作参照。','两个楼面的楼梯各自布置。四处读线有别，右段偏窄，沿多列取平均。','槽身横贯两道檐口。天沟架在楼板高度附近，模型用九道横架承托。','上层平面可比对两条柱列。相邻楼板各自止住，不能从天沟上穿行。','本图为后出复原，左南右北。用同图三米尺复算，两楼底层高差也可在剖面上看到。'];
   return ['a'+fig,'图 '+fig+'　'+names[j],'资料 '+r.file+' · 文件第 '+r.page+' 页',guides,
     why[j]+' '+(sec?'三米标尺折六格。':'朱线示檐柱间距，青线示'+(j===1?'九间楼进深十二格。':'九间楼全宽六十四格。')+'同组样图有沿袭关系。'),
     (sec?'相距 ':'各处 '+pair.map(q=>Math.abs(q[1]-q[0])).join('、')+' 像素。平均 ')+r.meanPx+' × '+r.units+' ÷ '+(to-from)+' ≈ '+r.blocks.toFixed(2)+' 格',
     sec?'ascale.webp':'']
 }),
 [
 ['b196','含经堂遗址平面图','资料 4 · 文件第 196 页 · 图 2-2B-54',[[85,190,229,190,2],[85,260,229,260,2],[190,190,190,260,0],[107,121,203,121,1]],
 '红线起于南檐柱位，止于台口两道细线的中间。裁片左上角对应原图 (1040, 500)。同页二十米尺长约 180 像素，每格 4.5 像素。青线连接中三间四列柱迹，作横向比对。',
 '(760 − 690) ÷ 4.5 ≈ 15.56 格，取 16 格。','bscale.webp'],
 ['b196','台口双线与台基外缘','资料 4 · 文件第 196 页',[[94,198,218,198,2],[96,258,215,258,0],[96,262,215,262,0],[132,198,132,260,1]],
 '朱色两线落在原图纵坐标 758 和 762 附近。台明南缘约在 698，若量台沿到台口，所得比柱轴距短。把前檐和台口分别上下移两像素，估读区间约为 14.7 至 16.4 格。',
 '台沿至双线中点　(760 − 698) ÷ 4.5 ≈ 13.78 格。','bscale.webp'],
 ['bscale','同页二十米图尺','资料 4 · 文件第 196 页 · 图下标尺',[[62,61,242,61,1]],
 '从零至二十米约 180 像素。戏台台基横宽约 106 像素，文献记 11.5 米。看戏殿中三间约 96 像素，文献记 10.56 米。两处读数与标尺相近。',
 '180 ÷ 20 = 9 像素 / 米　·　每格 4.5 像素。','']
 ],
 [
 ['c94','图 94　展诗应律地盘样','资料 3 · 文件第 164 页 · 样 093-19',[[530.4,582.5,628.1,582.5,1],[435,681.6,722,681.6,2],[470,1087.6,693,1087.6,2],[580,681.6,580,1087.6,0],[480,993.7,675,993.7,2],[480,1181.5,675,1181.5,2]],
 '以正殿前后柱线中点和方台前后边中点为准。朱线示相距约 406 像素，青线为明间宽约 97.7 像素。用本园八格明间换算约 33.24 格，再以图 95 的净宽折算约 34.75 格。两图年代不同，取整保留不确定性。','406 × 8 ÷ 97.7 ≈ 33.24 格　·　采用 34 格。',''],
 ['c95','图 95　明间柱心与净口','资料 3 · 文件第 165 页 · 样 088-9-1',[[401,822,573,822,1],[410,892,564,892,0],[401,822,401,1170,2],[573,822,573,1170,2]],
 '明间两柱心距约 172 像素，扣柱径约十八像素，净宽约 154 像素。若把题签宽度当作净口，柱心距可折为 8.36 格。若它指柱轴间距，则殿台距离将缩到约三十一格。','7.488 × 172 ÷ 154 ≈ 8.36 格。',''],
 ['csign','开关罩题签','资料 3 · 文件第 165 页 · 局部',[],
 '三张题签同属一间。右行暂读“面寬一丈一尺七寸”，左行为“高一丈一尺一寸”。一尺取约 0.32 米，作为不同图幅间传尺的线索。','11.7 × 0.32 × 2 = 7.488 格。',''],
 ['c109','总图第 109 处','资料 4 · 文件第 170 页 · 图 2-2B-1',[],
 '原幅上殿心到台心约十四像素，五百米尺约 369 像素。一像素的偏差就相当于 2.71 格。此图只看量级，不能据此断定三十四或三十六格。下列算式按原幅，未按放大的裁片量。','14 × 1000 ÷ 369 ≈ 37.94 格。','cscale.webp']
 ]
];
let showLines=true;
function paintPaper(){
 const file=papers[idx][plate],name=file[0]+'.webp',[w,h]=D.assets[name];
 let box=$('paper').getBoundingClientRect();
 let W=w/scale,H=h/scale;
 dx=Math.max(-.5*(w-W),Math.min(.5*(w-W),dx));
 dy=Math.max(-.5*(h-H),Math.min(.5*(h-H),dy));
 let rect=[(w-W)/2+dx,(h-H)/2+dy,W,H].join(' ');
 let markup='<svg aria-label="'+file[1]+'" xmlns="http://www.w3.org/2000/svg" viewBox="'+rect+'"><image width="'+w+'" height="'+h+'" href="'+P+name+'"/>';
 let u=Math.min(box.width/W,box.height/H);
 if(showLines)for(const [x,y,X,Y,color]of file[3]){
  let p='M'+x+' '+y+'L'+X+' '+Y, tone=['#b5301f','#006457','#a83425'][color];
  if(color===2)markup+='<path d="'+p+'" stroke="'+tone+'" stroke-dasharray="5 4" class="dim" style="stroke-width:1.4"/>';
  else{
    markup+='<path d="'+p+'" class="dim ghost"/><path d="'+p+'" stroke="'+tone+'" class="dim"/>';
    for(let [a,b]of [[x,y],[X,Y]])markup+='<circle class="point" cx="'+a+'" cy="'+b+'" r="'+3.75/u+'" fill="'+tone+'"/>'
  }
 }
 put('paper',markup+'</svg>');
 $('minus').disabled=scale<=1;
 $('plus').disabled=scale>=6;
 set('reset',Math.round(scale*100)+'%');
}
function zoomBy(r){
 scale=Math.max(1,Math.min(6,scale*r));if(scale===1)dx=dy=0;
 paintPaper()
}
function paper(){
 let q=papers[idx][plate],name=q[0]+'.webp';
 put('options','<select id="sheet" aria-label="原件局部">'+papers[idx].map((a,i)=>'<option value="'+i+'"'+(i===plate?' selected':'')+'>'+a[1]+'</option>').join('')+'</select>'+button('量线','lines',showLines)+'<div class="group">'+button('−','minus',undefined,'缩小')+button('100%','reset',undefined,'复位')+button('＋','plus',undefined,'放大')+'</div>'+button('看原图','enlarge'));
 $('sheet').onchange=e=>{plate=+e.target.value;dx=dy=0;scale=1;paper()};
 $('lines').disabled=!q[3].length;
 on('lines',()=>{showLines=!showLines;attr('lines','aria-pressed',showLines);paintPaper()});
 on('minus',()=>zoomBy(1/1.45));on('plus',()=>zoomBy(1.45));on('reset',()=>zoomBy(.1));
 on('enlarge',()=>pop(P+name,q[1]));
 set('caption',q[2]+'。保留原图方向。放大后可拖动查看，点击量线可收起标记。');
 link('more',P+name,'原尺寸 ↗');
 explain(q[1],q[4],q[5],q[6]);paintPaper()
}
$('paper').addEventListener('pointerdown',e=>{
 if(mode!==2||scale===1)return;
 const [w,h]=D.assets[papers[idx][plate][0]+'.webp'];
 const d=$('paper').getBoundingClientRect();
 drag=[e.clientX,e.clientY,dx,dy,Math.max(w/d.width,h/d.height)/scale];
 $('paper').setPointerCapture(e.pointerId)
});
$('paper').onpointermove=e=>{if(!drag)return;dx=drag[2]-(e.clientX-drag[0])*drag[4];dy=drag[3]-(e.clientY-drag[1])*drag[4];paintPaper()};
$('paper').onpointerup=$('paper').onpointercancel=()=>drag=null;
$('paper').ondblclick=()=>zoomBy(scale===1?2:.1);
function render(){
 stop();
 const [f,m]=location.hash.slice(1).split('/');
 const newIdx=Math.max(G.indexOf(f),0);
 if(newIdx!==idx){shot=0;step=0;plate=0;arrows=false;reverse=false;prior=false}
 idx=newIdx;mode=Math.max(0,keys.indexOf(m));a=A[idx];
 scale=1;dx=dy=0;drag=null;
 buttons();sidebar();
 document.title=a.name+' · 戏场复尺';
 ['compare','plot','paper'].forEach((key,i)=>$(key).hidden=i!==mode);
 $('travel').hidden=true;
 $('more').target=mode===2?'_blank':'_self';
 if(mode===0)compare();else if(mode===1)plan();else paper()
}
$('split').oninput=layout;
on('close',()=>$('zoom').close());
$('zoom').onclick=e=>{if(e.target===$('zoom'))$('zoom').close()};
window.addEventListener('resize',()=>{if(mode===2)paintPaper()});
window.addEventListener('hashchange',render);
window.addEventListener('pagehide',stop);
render()
})();
