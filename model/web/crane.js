'use strict'
const $=id=>document.getElementById(id),asset="双鹤斋/",T=(id,x)=>{$(id).textContent=x},H=(id,x)=>{$(id).innerHTML=x},on=(id,f)=>{$(id).onclick=f},press=(id,b)=>$(id).setAttribute('aria-pressed',String(b))
const ids=[315,310,309,314,313,312,311],one=id=>data.plates.find(x=>x.no===id),pt=(x,z)=>[x-2005.5,z-446.5],num=x=>Number(x).toFixed(2)
const state={tab:0,id:315,dark:false,route:110,reverse:false,stop:0,retake:0,model:'all1',point:'455',zoom:false,contrast:true}
const label=(k,v,b)=>'<button data-k="'+k+'" aria-pressed="'+b+'">'+v+'</button>'
const select=(k,v)=>'<option value="'+k+'">'+v+'</option>'
function route(){return data.routes.find(r=>r.no===state.route)}
function stations(){const a=data.stops.filter(q=>q.route===state.route);return state.reverse?a.reverse():a}
function setImage(id,name,alt,link){
 const f=asset+name
 $(id).src=f;$(id).alt=alt
 if(link)$(link).href=f
}
function place(x,y,z,a,b){return '/tp @s '+[x+.5,y,z+.5,a,b].join(' ')}
function text(svg,x,y,s,more=''){
 return '<text x="'+x+'" y="'+y+'" '+more+'>'+s+'</text>'
}
function circles(x,y,r,fill,stroke='#fff3d2',sw=1){
 return '<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+fill+'" stroke="'+stroke+'" stroke-width="'+sw+'"/>'
}
function road(coords,color,w){
 return '<polyline fill="none" points="'+coords.map(p=>p.join(',')).join(' ')+'" stroke="'+color+'" stroke-width="'+w+'" stroke-linejoin="round" stroke-linecap="round"/>'
}
function scene(k){
 state.tab=k
 for(let i=0;i<4;i++){press('tab'+i,i===k);$('panel'+i).hidden=i!==k}
 $('visit').hidden=k>1
 if(k===0)plate(state.id)
 if(k===1)stopAt(state.stop)
 if(k===2){compare(state.retake);fit()}
}
function delegate(id,go){
 on(id,e=>{const a=e.target.closest('[data-k]');if(a)go(a.dataset.k)})
}
function map(s){
 const walk=state.tab===1
 let svg='',html=''
 if(walk){
  const t=route(),back=state.reverse,points=t.paths[0].map(p=>pt(p[0],p[2])),xy=pt(s.feet[0],s.feet[2])
  const active=points.slice(back?s.step:0,back?points.length:s.step+1)
  svg+=road(points,'#182e29',4.9)+road(points,'#fff0ba',2.8)+road(active,'#d65224',2)
  if(t.no===110)for(const cave of data.caves)svg+=road(cave.map(d=>points[d.step]),'#ffd353',3.7)
  for(const [i,p]of stations().entries()){
   const [x,z]=points[p.step]
   svg+='<g data-k="'+i+'" style="cursor:pointer">'+circles(x,z,6,'transparent','none')+circles(x,z,2.55,'#71391f')+'</g>'
  }
  svg+='<g pointer-events="none" transform="translate('+xy.join(' ')+') rotate('+s.yaw+')"><path d="M0 0L-10 24L10 24Z" fill="#ffea9f" fill-opacity=".72"/>'+circles(0,0,6,'#9a301b','#ffe099',1.5)+circles(0,0,2,'#fff2c8','none')+'</g>'
  T('planLead','棕点可切换视角，扇形指示朝向')
 }else{
  for(const k of ids){
   const d=one(k),[x,y]=pt(...data.now[data.register[k]])
   html+='<button data-k="'+k+'" aria-pressed="'+(k===state.id)+'" style="left:'+x/3.04+'%;top:'+y/4.16+'%">'+d.simple+'</button>'
  }
  const d=one(state.id),[x,y,z]=d.view.place,[u,v,w]=d.p,eye=pt(x,z)
  svg+=road([eye,pt(u,w)],'#fff4b7',1.2)+circles(...eye,2.8,'#c04725')
  T('planLead','点选地名，按池岸与北山找匾')
 }
 H('plan',svg);H('planPins',html)
}
function plate(id){
 const d=one(id);if(!d)return
 state.id=id
 for(const k of ['selection','sourceButtons'])H(k,ids.map(i=>label(i,one(i).simple,i===id)).join(''))
 setImage('facade',id+(state.dark?'暮':'日')+'.webp',d.simple+'檐下读额','faceLink')
 setImage('actual',id+'额.png','拼自压缩包的'+d.simple+'地图原像素')
 T('faceTag','廓然大公　／　'+d.simple+' · '+d.sideName+'向')
 T('tablet',d.text);T('number','G'+data.register[id]+'　·　匾 '+id)
 T('desc',d.note.replace('资料2页159注4','资料 2 第 159 页注 4').replace('油作第411款','油作第 411 款'))
 T('tiles','地图 '+d.first+' 至 '+(d.first+4)+'　·　640 × 128 像素，右起')
 T('dest',d.cmd)
 T('position','额心 '+d.p.join(' / ')+'　·　最近游览点为'+d.station)
 $('entry').href='匾额图录.html#'+id
 press('light',!state.dark);press('dark',state.dark)
 map()
}
function profile(t,s){
 const total=t.steps, h=t.paths[0].map(p=>p[1]);if(state.reverse)h.reverse()
 const a=Math.min(...h),b=Math.max(...h),cw=i=>16+628*i/total,cy=v=>72-(v-a)*51/Math.max(3,b-a)
 const idx=state.reverse?total-s.step:s.step
 let g='<rect width="660" height="100" fill="#ebe7d8" rx="4"/>'
 if(t.no===110)for(const cave of data.caves){
  const ix=cave.map(p=>state.reverse?total-p.step:p.step)
  g+='<rect x="'+(cw(Math.min(...ix))-1)+'" y="5" width="'+(cw(Math.max(...ix))-cw(Math.min(...ix))+2)+'" height="74" fill="#dfa055" opacity=".8"/>'
 }
 const xy=h.map((v,i)=>[cw(i),cy(v)])
 g+=road(xy,'#255847',2.2)+road([[cw(idx),5],[cw(idx),79]],'#a64221',1.5)+circles(...xy[idx],4.5,'#a64221')
 g+='<g fill="#32493e" font-family="system-ui" font-size="12">'+text('soil',12,94,'0')+text('soil',646,94,total+' 步','text-anchor="end"')+text('soil',330,94,'脚面 Y　'+a+' — '+b,'text-anchor="middle"')+'</g>'
 H('soil',g)
 const caveWords=t.no!==110?'':(state.reverse?[1,0]:[0,1]).map(i=>{const v=data.caves[i].map(q=>state.reverse?total-q.step:q.step);return (i?'西':'东')+'洞 '+Math.min(...v)+'–'+Math.max(...v)+' 步'}).join('，')
 T('profile',t.no===110?'橙色区间为两洞。'+caveWords+'。':'剖线沿已验证的逐步脚面绘制。未计玩家眼高。')
}
function stopAt(i){
 const list=stations(),t=route()
 i=Math.max(0,Math.min(i,list.length-1));state.stop=i
 const s=list[i],d=state.reverse?1:0,k=d?t.steps-s.step:s.step
 $('route').value=String(t.no)
 $('scrub').max=String(list.length-1);$('scrub').value=String(i)
 $('prev').disabled=i===0;$('next').disabled=i===list.length-1
 press('backway',!!d);T('backway',d?'切回正程':'反向游览')
 setImage('stepImg',s.name+'.webp',s.name,'stepLink')
 T('stepTag',(d?'回程':'正程')+'　·　第 '+k+' 步 / '+t.steps)
 H('stops',list.map((p,j)=>label(j,p.name,i===j)).join(''))
 T('stepName',s.name);T('foot','脚面　'+s.feet.join(' / '))
 T('stepNote',s.note+(d?'　原取景面向保持不变。':''))
 T('exact',place(...s.feet,s.yaw,s.pitch))
 T('direction',t.ends[d]+'　→　'+t.ends[1-d]);T('tip',t.tips[d])
 T('start','/function ywalk:go/'+(t.no*2-1+d))
 $('stepMap').href='三园步行.html#'+t.no+(d?'-back':'')
 profile(t,s);map(s)
}
function compare(k){
 state.retake=k
 const name=k?'池岸':'北山'
 setImage('before',name+'前.webp',name+'前稿')
 setImage('after',name+'今.webp',name+'本稿')
 $('cmp').style.aspectRatio=k?'1856/1024':'2224/1024'
 press('bank',!!k);press('air',!k);edge(+$('split').value)
}
function edge(n){
 $('split').value=String(n);$('seam').style.left=n+'%'
 $('before').style.clipPath='inset(0 '+(100-n)+'% 0 0)'
 $('seam').style.display=n===0||n===100?'none':'block'
 $('cmp').className='compare '+(n===0?'nowOnly':n===100?'wasOnly':'')
}
const fits={all:'十处控制点',north:'北半园五处',axis:'中轴周边七处'}
const modeName=k=>fits[k.slice(0,-1)]+(k.slice(-1)==='1'?' · 等比':' · 分轴')
function fit(){
 const m=data.models[state.model],i=state.point,h=m.fit[i],a=data.now[i]
 const err=k=>num(Math.hypot(m.fit[k][0]-data.now[k][0],m.fit[k][1]-data.now[k][1]))
 const role=k=>m.anchors.includes(+k)?'控制点':k==='455'||k==='456'?'验亭':+k>=1262?'墙外复核':'旁核'
 $('model').value=state.model;$('point').value=i
 T('fitnote','控制点均方根偏差 '+num(m.rms)+' 格。图上每一单位折合 X 向 '+m.scale[0].toFixed(4)+' 格、Z 向 '+m.scale[1].toFixed(4)+' 格。两轴平移，北向固定。')
 T('residual',data.names[i]+'　／　'+role(i)+'　　图上推算 ('+h.map(num).join(', ')+')　　游戏 ('+a.join(', ')+')　　相距 '+err(i)+' 格'+(data.old[i]?'　　前稿 ('+data.old[i].join(', ')+')':''))
 H('points',Object.keys(data.points).map(k=>'<tr><td>'+data.names[k]+'</td><td>'+role(k)+'</td><td>'+data.points[k].join(', ')+'</td><td>'+m.fit[k].map(num).join(', ')+'</td><td>'+data.now[k].join(', ')+'</td><td>'+err(k)+'</td></tr>').join(''))
 const p=data.points[i],desired=state.zoom?292:816,ht=desired*.62
 for(const orig of [true,false]){
  const node=orig?'paper':'ground'
  const [cx,cy]=orig?p:pt(...a)
  const dw=orig?desired:desired*.30464,dh=orig?ht:ht*.30464
  const maxX=orig?781:304,maxY=orig?1266:416
  const clamp=(x,w,hi)=>Math.max(0,Math.min(hi-w,x-w/2))
  const left=dw>=maxX?(maxX-dw)/2:clamp(cx,dw,maxX),top=clamp(cy,dh,maxY)
  const size=dw/600
  $(node).setAttribute('viewBox',[left,top,dw,dh].join(' '))
  $(node).setAttribute('preserveAspectRatio','xMidYMid meet')
  let body='<image href="'+asset+(orig?'样1702':'全园')+'.webp" width="'+maxX+'" height="'+maxY+'"/>'
  const keys=[...Object.keys(data.points).filter(k=>k!==i),i]
  for(const k of keys){
   const [x,y]=orig?data.points[k]:pt(...data.now[k]),active=k===i
   const [u,v]=orig?data.points[k]:pt(...m.fit[k])
   const c=active?'#a43518':m.anchors.includes(+k)?'#154e48':'#9b671a'
   if(!orig){
    const r=5.5*size
    body+=road([[x,y],[u,v]],'#fff1b7',2.5*size)+road([[x,y],[u,v]],c,1.1*size)
    for(const xy of [[[u-r,v],[u+r,v]],[[u,v-r],[u,v+r]]])body+=road(xy,'#fffcd8',4*size)+road(xy,'#912310',1.9*size)
   }
   body+='<g data-k="'+k+'" role="button" aria-label="'+data.names[k]+'" tabindex="0"><title>'+data.names[k]+'</title>'+circles(x,y,11*size,'transparent','none')+circles(x,y,(active?6:3.6)*size,c,'#fff4c1',1.5*size)+'</g>'
  }
  H(node,body)
 }
 T('zoom',state.zoom?'恢复全段':'放大所选位置')
}
async function copy(key,btn){
 const s=$(key).textContent
 try{await navigator.clipboard.writeText(s);T('status','已复制 '+s);T(btn,'已复制')}
 catch{const b=document.createRange();b.selectNodeContents($(key));const v=window.getSelection();v.removeAllRanges();v.addRange(b);T(btn,'请按 Ctrl+C')}
 setTimeout(()=>T(btn,{copy0:'复制读额指令',copy1:'复制此处坐标',copy2:'复制路线指令'}[btn]),1450)
}
for(let k=0;k<4;k++)on('tab'+k,()=>scene(k))
for(const id of ['selection','planPins'])delegate(id,k=>plate(+k))
delegate('sourceButtons',k=>{state.id=+k;scene(0);window.scrollTo(0,0)})
delegate('stops',k=>stopAt(+k));delegate('plan',k=>stopAt(+k))
on('light',()=>{state.dark=false;plate(state.id)})
on('dark',()=>{state.dark=true;plate(state.id)})
on('earlier',()=>plate(ids[(ids.indexOf(state.id)+6)%7]))
on('later',()=>plate(ids[(ids.indexOf(state.id)+1)%7]))
on('prev',()=>stopAt(state.stop-1));on('next',()=>stopAt(state.stop+1))
$('scrub').oninput=e=>stopAt(+e.target.value)
H('route',data.routes.map(t=>select(t.no,t.no+'　'+t.name)).join(''))
$('route').onchange=e=>{state.route=+e.target.value;state.reverse=false;stopAt(0)}
on('backway',()=>{state.reverse=!state.reverse;stopAt(stations().length-1-state.stop)})
on('air',()=>compare(0));on('bank',()=>compare(1))
$('split').oninput=e=>edge(+e.target.value);on('old',()=>edge(100));on('new',()=>edge(0))
for(const [id,k]of [['span','spacing'],['rms','rms']])T(id,num(data.before[k])+' → '+num(data.after[k]))
H('model',Object.keys(data.models).map(k=>select(k,modeName(k))).join(''))
H('point',Object.keys(data.points).map(k=>select(k,'G'+k+'　'+data.names[k])).join(''))
for(const id of ['point','model'])$(id).onchange=e=>{state[id]=e.target.value;fit()}
function choose(k){state.point=k;state.zoom=true;fit()}
for(const id of ['paper','ground']){
 delegate(id,choose)
 $(id).onkeydown=e=>{if(e.key==='Enter'||e.key===' '){const q=e.target.closest('[data-k]');if(q){e.preventDefault();choose(q.dataset.k)}}}
}
on('zoom',()=>{state.zoom=!state.zoom;fit()})
on('contrast',()=>{state.contrast=!state.contrast;$('note').className=state.contrast?'':'raw';T('contrast',state.contrast?'看原灰度':'增强灰字')})
H('sources',[[159,'第 159 页 · 油作'],[161,'第 161 页 · 烫样'],[164,'第 164 页 · 南幅'],[165,'第 165 页 · 北幅']].map(([p,s])=>'<a class="open" href="'+data.refs.source+'#page='+p+'" target="_blank">'+s+' ↗</a>').join(''))
for(const [i,key]of ['dest','exact','start'].entries())on('copy'+i,()=>copy(key,'copy'+i))
scene(0)
