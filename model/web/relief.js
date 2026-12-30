'use strict'
const $=s=>document.getElementById(s), num=x=>Number(x).toLocaleString('zh-CN'), set=(k,v)=>$(k).textContent=v
const {w:W,h:H,scale:S,sections,links,tours,summary}=DATA
const plan=$('plan'),pr=$('profile'),q=W/S,v=H/S
let land=null,sheets={},view='now',tab=0,idx=[0,0,0,1],visible=[],line=[],pointer=-1,back=false,viewbox={x:2500,z:1700,zoom:1},ready=false
const palette={
  land:[[60,211,224,202],[66,194,218,197],[68,179,206,171],[69,199,212,163],[72,150,184,135],[74,104,156,117],[77,68,127,108],[80,42,100,92],[84,25,75,73],[91,16,62,60]],
  change:[[-18,33,74,115],[-6,58,113,152],[-2,97,151,181],[-1,157,193,205],[0,229,228,208],[1,232,191,148],[2,217,144,91],[6,167,79,42],[14,103,43,28]]
}
function ramp(t,k){
  const a=palette[t];if(k<=a[0][0])return a[0].slice(1)
  for(let i=1;i<a.length;i++)if(k<=a[i][0]){
    let r=(k-a[i-1][0])/(a[i][0]-a[i-1][0])
    return [1,2,3].map(j=>Math.round(a[i-1][j]*(1-r)+a[i][j]*r))
  }
  return a.at(-1).slice(1)
}
const heightLut=Array.from({length:256},(_,x)=>ramp('land',x)),changeLut=Array.from({length:63},(_,x)=>ramp('change',x-31))
function raster(mode){
  const c=document.createElement('canvas');c.width=q;c.height=v
  const ctx=c.getContext('2d',{alpha:false}),out=ctx.createImageData(q,v),d=out.data,after=mode==='now'?0:1
  for(let i=0;i<land.length;i+=4){
    const f=land[i+2],inpark=f&2,water=f&1,h=land[i+after]+1
    let r=0,g=0,b=0,light=1
    if(!inpark){r=235;g=233;b=218}
    else if(water){r=127;g=185;b=195;light=mode==='change'?1.14:1}
    else if(mode==='change'){
      const diff=land[i]-land[i+1];[r,g,b]=changeLut[Math.max(0,Math.min(62,31+diff))]
    }else{
      const j=i+after,k=q*4
      let edges=(land[j+4]-land[j-4])*.046+(land[j+k]-land[j-k])*.072
      light=Math.min(1.25,Math.max(.62,1+(edges||0)))
      if(f&4){r=228;g=209;b=158}
      else [r,g,b]=heightLut[h]
      if(h>70 && h%3===0 && (land[j+4]<h-1||land[j+k]<h-1))light*=.84
    }
    d[i]=r*light;d[i+1]=g*light;d[i+2]=b*light;d[i+3]=255
  }
  ctx.putImageData(out,0,0);sheets[mode]=c
}
function surface(c){
  let w=c.clientWidth,h=c.clientHeight,d=Math.min(2,window.devicePixelRatio||1)
  if(c.width!==Math.round(w*d)||c.height!==Math.round(h*d)){c.width=Math.round(w*d);c.height=Math.round(h*d)}
  const g=c.getContext('2d');g.setTransform(d,0,0,d,0,0);g.clearRect(0,0,w,h)
  return {w,h,g}
}
function proj(){
  const w=plan.clientWidth,h=plan.clientHeight,s=Math.min(w/5270,h/3870)*viewbox.zoom
  return {w,h,s,X:x=>(x-viewbox.x)*s+w/2,Z:z=>(z-viewbox.z)*s+h/2,U:x=>(x-w/2)/s+viewbox.x,V:z=>(z-h/2)/s+viewbox.z}
}
function pinScreen(g,x,y,r,col){g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fillStyle=col;g.fill();g.lineWidth=1.5;g.strokeStyle='#fffef4';g.stroke()}
function label(g,t,x,y,size,ink){
  g.save();g.font='600 '+size+'px "Microsoft YaHei", sans-serif';g.textAlign='center'
  g.lineJoin='round';g.lineWidth=3;g.strokeStyle='rgba(250,249,237,.91)';g.strokeText(t,x,y);g.fillStyle=ink;g.fillText(t,x,y);g.restore()
}
const ink61={water:'#70b5c6',wood:'#af7951',earth:'#c9b898',stone:'#889d96',air:'#f9f8f2'}
const material61={'water':'水','wood':'木料','stone':'石料','earth':'土砂','air':'空气'}
function family(block){
  if(block==='air'||block==='water')return block
  if(/oak|spruce|birch/.test(block))return 'wood'
  if(/^(clay|dirt|coarse_dirt|grass_block|moss_block|gravel|sand|farmland)$/.test(block))return 'earth'
  return 'stone'
}
function bands61(p){
  const bands=[]
  p.col.forEach((key,j)=>{
    let k=family(key),last=bands.at(-1)
    if(last&&last.kind===k){last.to=j+60;last.raw.push(key)}
    else bands.push({kind:k,from:j+60,to:j+60,raw:[key]})
  })
  const parent=$('under')
  parent.replaceChildren()
  for(let {kind,from,to,raw} of bands.reverse()){
    let span=document.createElement('span');span.className='layer'
    span.style.setProperty('--tint',ink61[kind])
    span.title=Array.from(new Set(raw)).join(' · ')
    span.textContent=material61[kind]+' '+from+(to===from?'':'–'+to)
    parent.append(span)
  }
}
function active(){return visible[idx[tab]]}
function draw(){
  if(!ready)return
  const {g}=surface(plan),{w,h,s,X,Z}=proj()
  g.fillStyle='#ebe9da';g.fillRect(0,0,w,h)
  g.imageSmoothingEnabled=s<1;g.imageSmoothingQuality='high'
  const image=m=>g.drawImage(sheets[m],X(0),Z(0),W*s,H*s)
  if(view==='built'&&$('built').naturalWidth)g.drawImage($('built'),X(0),Z(0),W*s,H*s)
  else if(view==='change')image('change')
  else{
    image('now')
    if(view==='swipe'){
      const x=w*Number($('wipe').value)/100
      g.save();g.beginPath();g.rect(0,0,x,h);g.clip();image('old');g.restore()
      g.strokeStyle='#8d412b';g.lineWidth=2;g.beginPath();g.moveTo(x,0);g.lineTo(x,h);g.stroke()
      if(x>58)label(g,'调整前',x-32,23,12,'#913820')
      if(x<w-58)label(g,'调整后',x+32,23,12,'#18493c')
    }
  }
  let multiple=viewbox.zoom>1.5
  if(!multiple||!tab){
    for(const [x,z,t]of [[1315,832,'圆 明 园'],[2776,1320,'福 海'],[4311,1333,'长 春 园'],[3647,2860,'绮 春 园']]){
      if(X(x)<w-38&&X(x)>38)label(g,t,X(x),Z(z),w<520?12:15,'#153d36')
    }
  }
  if(multiple&&!tab&&viewbox.zoom>1.65){
    for(const [x,z,t]of DATA.dots)if(X(x)>23&&X(x)<w-23&&Z(z)>22&&Z(z)<h-23){
      pinScreen(g,X(x),Z(z),3.6,'#184e40');label(g,t,X(x),Z(z)-10,12,'#173e34')
    }
  }
  const row=active()
  if(tab)for(const item of visible)if(item!==row){
    const p=item.path[0];pinScreen(g,X(p[0]),Z(p[2]),3.9,tab===1?'#126353':'#75552e')
  }
  let path=tab?(back?row.path.slice().reverse():row.path):[[row.begin[0],0,row.begin[1]],[row.end[0],0,row.end[1]]]
  function trace(color,width){
    g.strokeStyle=color;g.lineWidth=width;g.lineCap='round';g.lineJoin='round';g.beginPath()
    path.forEach(([x,y,z],i)=>g[i?'lineTo':'moveTo'](X(x),Z(z)));g.stroke()
  }
  trace('#ffffed',tab?6:4.6);trace('#b04625',tab?3.3:2.2)
  if(tab===3){
    g.strokeStyle='#19788b';g.lineWidth=3;g.beginPath()
    line.forEach((p,i)=>{if(!p.water)return
      let a=line[i-1]||p,b=line[i+1]||p
      g.moveTo(X((a.x+p.x)/2),Z((a.z+p.z)/2));g.lineTo(X(p.x),Z(p.z));g.lineTo(X((p.x+b.x)/2),Z((p.z+b.z)/2))
    });g.stroke()
  }
  for(let i=0;i<2;i++){
    const [x,y,z]=path.at(i?-1:0)
    pinScreen(g,X(x),Z(z),5.2,i?'#1b4a3d':'#b04625')
    if(!tab||viewbox.zoom>=4)label(g,i?'终':'起',X(x),Z(z)+(i?19:-10),12,i?'#1b4a3d':'#9a3719')
  }
  if(pointer>=0&&line[pointer]){let p=line[pointer];pinScreen(g,X(p.x),Z(p.z),6,'#da852d')}
  const choices=[1,2,5,10,20,50,100,200,500,1000,2000].filter(n=>n*s<Math.min(w*.22,110))
  let ruler=choices.at(-1)||1;$('rule').style.width=(ruler*s)+'px';set('ruleText',ruler+' 格')
}
function mapAt(x,z){
  let xx=Math.round(x/S),zz=Math.round(z/S);if(xx<0||xx>=q||zz<0||zz>=v)return
  const i=(zz*q+xx)*4,f=land[i+2],a=land[i]+1,b=land[i+1]+1
  let diff=a-b
  set('readout','X '+xx*S+'　Z '+zz*S+'　'+(!(f&2)?'园外':f&1?'水面 Y 66':'地面 Y '+a+'　'+(diff?(diff>0?'升 ':'降 ')+Math.abs(diff)+' 格':'原高')))
}
function toolbar(){
  for(let b of $('modes').children)b.setAttribute('aria-pressed',String(b.dataset.view===view))
  for(let b of $('tabs').children)b.setAttribute('aria-pressed',String(+b.dataset.tab===tab))
  $('slide').hidden=view!=='swipe'
  const key=view==='built'?[['水域','#7fb9c3'],['园地','#c7d4a3'],['屋面','#50564a'],['园路','#dfc18d']]:view==='change'?[['降低','#6096b6'],['保留','#e5e4d0'],['抬高','#d9905b'],['水面','#90d2de']]:[['水面','#7fb9c3'],['低地','#c7d4a3'],['缓坡','#76a579'],['高地','#245c53'],['园路','#e4d19e']]
  $('key').innerHTML=key.map(([t,c])=>'<span class="swatch" style="--k:'+c+'">'+t+'</span>').join('')
}
function whole(){viewbox={x:2570,z:1925,zoom:1};draw()}
function focus(){
  let x=line.map(p=>p.x),z=line.map(p=>p.z)
  let a=Math.min(...x),b=Math.max(...x),c=Math.min(...z),d=Math.max(...z)
  let {w,h,s}=proj(),size=Math.min(w/(b-a+(tab?100:400)),h/(d-c+(tab?100:400)))
  viewbox={x:(a+b)*.5,z:(c+d)*.5,zoom:Math.max(1,Math.min(36,size*viewbox.zoom/s))};draw()
}
function clamp(){
  viewbox.x=Math.min(W-40,Math.max(40,viewbox.x));viewbox.z=Math.min(H-40,Math.max(40,viewbox.z))
  if(viewbox.zoom<=1)whole()
}
function zoom(m,x=plan.clientWidth/2,y=plan.clientHeight/2){
  const before=proj();viewbox.zoom=Math.min(48,Math.max(1,viewbox.zoom*m));const after=proj()
  viewbox.x+=before.U(x)-after.U(x);viewbox.z+=before.V(y)-after.V(y);clamp();draw()
}
function profile(){
  const {w,h,g}=surface(pr),left=35,bottom=h-29,right=w-13,top=15
  if(!line.length)return
  const lo=tab===3?60:Math.floor(Math.min(...line.map(x=>Math.min(x.h,x.b))))-1
  const hi=Math.max(lo+3,Math.ceil(Math.max(...line.map(x=>Math.max(x.h,x.b))))+1)
  const at=i=>left+(right-left)*i/Math.max(1,line.length-1),y=t=>top+(bottom-top)*(hi-t)/(hi-lo)
  g.font='11px "Microsoft YaHei",sans-serif';g.lineWidth=1
  if(tab===3){
    line.forEach(({col,h},i)=>{
      const a=i===0?at(0):at(i-.5),b=i===line.length-1?at(i):at(i+.5)
      for(let j=0;j<col.length;j++){
        const low=60+j,t=y(Math.min(h,low+1))
        if(low>=h)break
        g.fillStyle=ink61[family(col[j])]
        g.fillRect(a,t,Math.max(.75,b-a+.25),Math.max(.1,y(low)-t+.12))
      }
    })
  }
  const interval=Math.ceil((hi-lo)/4)
  for(let j=lo;j<=hi;j+=interval){
    g.strokeStyle=tab===3?'#39554936':'#d8e0d8';g.beginPath();g.moveTo(left,y(j));g.lineTo(right,y(j));g.stroke()
    g.fillStyle='#4f6e63';g.textAlign='right';g.fillText(String(j),left-8,y(j)+3)
  }
  if(!tab)for(let i=0;i<line.length-1;i++)if(line[i].water){
    g.fillStyle='#8ec5d766';g.fillRect(at(i),top,Math.max(1,at(i+1)-at(i)),bottom-top)
  }
  function stroke(k,color,dash){
    g.beginPath();g.strokeStyle=color;g.lineWidth=dash?1.35:2;g.setLineDash(dash?[4,3]:[])
    line.forEach((p,i)=>{if(i&&tab){
      let boundary=at(tab===3?i-.5:i)
      g.lineTo(boundary,y(line[i-1][k]))
      g.lineTo(boundary,y(p[k]))
    }g[i?'lineTo':'moveTo'](at(i),y(p[k]))});g.stroke();g.setLineDash([])
  }
  if(!tab)stroke('b','#b9532a',true)
  stroke('h','#136653',false)
  for(let i=0;i<=2;i++){
    let n=Math.round((line.length-1)*i/2);g.textAlign=['left','center','right'][i]
    g.fillStyle='#426b59';g.fillText(num(n)+(tab?' 步':' 格'),at(n),bottom+19)
  }
  if(pointer>=0&&line[pointer]){
    let x=at(pointer)
    g.lineWidth=1;g.strokeStyle='#9d673e';g.beginPath();g.moveTo(x,top);g.lineTo(x,bottom);g.stroke()
    pinScreen(g,x,y(line[pointer].h),4.8,'#a14a28')
  }
}
function readPoint(i){
  pointer=i
  const p=line[i]
  if(!p)return
  let note=i+(tab?' 步':' 格')+'　X '+p.x+'　Z '+p.z+'　'
  note+=tab?'脚面 Y '+p.h:p.water?'水面 Y 66':'Y '+p.b+' → '+p.h
  set('pnote',note);$('under').hidden=tab!==3
  if(tab===3)bands61(p)
  profile();draw()
}
function select(look){
  const item=active()
  pointer=-1;$('pick').value=idx[tab];$('backward').hidden=!tab
  if(tab===0){
    const {begin:[x,z],end:[X,Z],length:n}=item
    line=item.values.map(([a,b,f],j)=>({x:Math.round(x+(X-x)*j/n),z:Math.round(z+(Z-z)*j/n),water:!!(f&1),h:f&1?66:a,b:f&1?66:b}))
    set('title',item.title);set('body',item.body)
    set('meta','断面 '+String(idx[tab]+1).padStart(2,'0')+'　·　'+num(item.length)+' 格')
    set('spec','资料 '+item.ref+'。图上为模型地面，沿线拖动可读各点。')
    $('legendLine').innerHTML='<span><i></i>调整后</span><span><i class="old"></i>调整前</span><span>浅蓝为水域</span>'
  }else{
    line=item.path.map(([x,h,z],j)=>({x,h,z,b:h,...(tab===3?{col:item.layers[j],water:item.wet.includes(j)}:{})}))
    if(back)line.reverse()
    let a=line[0],b=line.at(-1)
    set('title',item.label)
    set('meta',(tab===1?'桥头':'接路')+' '+String(item.i).padStart(2,'0')+'　·　'+item.steps+' 步')
    set('body',(tab===1?item.side+'。':'按最近地物辨位。')+'从 X '+a.x+'、Z '+a.z+' 到 X '+b.x+'、Z '+b.z+'。可反向对照坡脚和踏面。')
    $('legendLine').innerHTML='<span><i></i>脚面高度</span><span>横轴为步数</span>'
    set('spec','双向复走通过。全段脚面'+(item.heights[0]===item.heights[1]?'均为 Y ' +item.heights[0]:'自 Y '+item.heights[0]+' 至 '+item.heights[1])+'。测线只涵盖所选的接路段。')
    if(tab===3){
      set('meta','过桥 '+String(item.i).padStart(2,'0')+'　·　'+item.steps+' 步　·　脚下有水 '+item.wet.length+' 列')
      set('body',item.note)
      $('legendLine').innerHTML='<span><i></i>脚面</span>'+['water','wood','stone','earth'].map(k=>'<span class="layer" style="--tint:'+ink61[k]+'">'+material61[k]+'</span>').join('')
      set('spec','图上线段遇水标蓝。滑动剖面或按左右键读出本列方块的 Y 值。'+(item.route?'起点指令已含本段路标。':'指令直达所选岸口。'))
    }
    let c=document.createElement('div');c.className='code';c.innerHTML='<code id="spotCmd"></code><button id="copySpot">复制起点</button>'
    $('spec').append(c);set('spotCmd','/tp @s '+(a.x+.5)+' '+a.h+' '+(a.z+.5))
    if(tab===3&&item.route){
      set('spotCmd','/function ywalk:go/'+(2*item.route-(back?0:1)))
      const at=tours.findIndex(row=>row.no===item.route)
      if(at>=0){$('tour').value=at;tour(back)}
    }
    $('copySpot').onclick=()=>copy('spotCmd','copySpot')
  }
  if(look)focus()
  plateCommand61()
  readPoint(0)
}
function fill(t){
  if(tab!==t)view=t?'built':'now'
  tab=t;back=false
  visible=tab===3?DATA.crossings:tab?links.filter(x=>!!x.bridge===(tab===1)):sections
  $('pick').replaceChildren(...visible.map((item,i)=>new Option((i+1)+'　'+(tab?item.label+(tab===1?' · '+item.side:''):item.title),i)))
  toolbar();select(tab!==0)
}
async function copy(key,btn){
  let el=$(btn),text=el.textContent
  try{await navigator.clipboard.writeText($(key).textContent);el.textContent='已复制'}
  catch{
    let r=document.createRange();r.selectNodeContents($(key));getSelection().removeAllRanges();getSelection().addRange(r)
    el.textContent=document.execCommand('copy')?'已复制':'已选中'
  }
  setTimeout(()=>el.textContent=text,1600)
}
function tour(swap=false){
  let t=tours[+$('tour').value]
  set('tourLine',t.ends[swap?1:0]+' → '+t.ends[swap?0:1]+'　·　'+t.steps+' 步')
  set('tourCmd','/function ywalk:go/'+(t.no*2-(swap?0:1)))
}
function events(){
  for(let b of $('tabs').children)b.onclick=()=>{if(+b.dataset.tab===0)whole();fill(+b.dataset.tab)}
  for(let b of $('modes').children)b.onclick=()=>{view=b.dataset.view;toolbar();draw()}
  $('built').addEventListener('load',draw);$('wipe').oninput=draw;$('more').onclick=()=>zoom(1.6);$('less').onclick=()=>zoom(1/1.6)
  $('whole').onclick=whole;$('focus').onclick=focus
  $('backward').onclick=()=>{back=!back;select(false)}
  $('pick').onchange=e=>{idx[tab]=+e.target.value;back=false;select(true)}
  for(let [k,d]of [['prev',-1],['next',1]])$(k).onclick=()=>{idx[tab]=(idx[tab]+d+visible.length)%visible.length;back=false;select(true)}
  let down=null
  plan.addEventListener('wheel',e=>{
    e.preventDefault();zoom(Math.exp(-Math.sign(e.deltaY)*.21),e.offsetX,e.offsetY)
  },{passive:false})
  plan.addEventListener('pointerdown',e=>{if(e.button!==0)return;plan.setPointerCapture(e.pointerId);down={id:e.pointerId,x:e.clientX,y:e.clientY,X:viewbox.x,Z:viewbox.z}})
  plan.addEventListener('pointermove',e=>{
    let m=proj()
    if(down&&e.pointerId===down.id){
      viewbox.x=down.X-(e.clientX-down.x)/m.s;viewbox.z=down.Z-(e.clientY-down.y)/m.s;clamp();draw()
    }
    m=proj();mapAt(m.U(e.offsetX),m.V(e.offsetY))
  })
  plan.addEventListener('pointercancel',()=>down=null)
  plan.addEventListener('pointerup',e=>{
    if(!down||e.pointerId!==down.id)return
    const m=proj()
    if(Math.hypot(e.clientX-down.x,e.clientY-down.y)<6){
      mapAt(m.U(e.offsetX),m.V(e.offsetY))
      if(tab){
        let id=-1,best=17
        for(let i=0;i<visible.length;i++){
          const points=visible[i].path, dist=Math.min(...points.map(([x,y,z])=>Math.hypot(m.X(x)-e.offsetX,m.Z(z)-e.offsetY)))
          if(dist<best){id=i;best=dist}
        }
        if(id>=0){idx[tab]=id;back=false;select(true)}
      }
    }
    down=null
  })
  plan.addEventListener('keydown',e=>{
    if(e.key==='+'||e.key==='=')zoom(1.45)
    else if(e.key==='-')zoom(1/1.45)
    else if(e.key==='Home')whole()
    else if(e.key.startsWith('Arrow')){
      let d=55/proj().s
      viewbox.x+=d*((e.key==='ArrowRight')-(e.key==='ArrowLeft'))
      viewbox.z+=d*((e.key==='ArrowDown')-(e.key==='ArrowUp'));clamp();draw()
    }else return
    e.preventDefault()
  })
  function point(e){if(line.length)readPoint(Math.max(0,Math.min(line.length-1,Math.round((e.offsetX-35)/(pr.clientWidth-48)*(line.length-1)))))}
  pr.addEventListener('pointermove',point);pr.addEventListener('pointerdown',point)
  pr.tabIndex=0;pr.addEventListener('keydown',e=>{if(['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();readPoint(Math.max(0,Math.min(line.length-1,pointer+(e.key==='ArrowLeft'?-1:1))))}})
  window.addEventListener('resize',()=>{draw();profile()})
  new ResizeObserver(()=>{draw();profile()}).observe($('field'))
  $('tour').onchange=()=>tour();$('copyTour').onclick=()=>copy('tourCmd','copyTour')
}
function plateCommand61(){
  const row=DATA.plates[+$('platePick').value]
  if(!row)return
  const [,,,,ref,span,rno]=row
  const reverse=tab===3&&back&&active()?.route===rno
  set('plateCode',rno?'/function ywalk:go/'+(2*rno-(reverse?0:1)):'/function ymy:geo/g'+ref.padStart(4,'0'))
}
function scenes61(){
  const pick=$('platePick'),items=DATA.plates
  pick.replaceChildren(...items.map((v,i)=>new Option((i+1)+'　'+v[1],i)))
  const choose=n=>{
    n=(n+items.length)%items.length
    const [k,title,note,theme,ref,span,rno]=items[n]
    pick.value=n
    $('platePic').alt=title+'，方块模型近景'
    $('platePic').src=DATA.photo['p'+k]
    set('plateTitle',title);set('plateText',note)
    set('plateTheme',theme+'　·　G'+ref.padStart(4,'0'))
    set('plateNum','模型近景　'+String(n+1).padStart(2,'0')+' / '+items.length)
    plateCommand61()
    $('plateLocate').hidden=span<0
    $('plateLocate').onclick=()=>{
      if(span<0)return
      idx[3]=span;fill(3)
      const narrow=window.matchMedia('(max-width:850px)').matches
      const box=narrow?$('tabs'):$('modes')
      box.scrollIntoView({block:'start'})
      $('pick').focus({preventScroll:true})
    }
  }
  pick.onchange=()=>choose(+pick.value)
  $('platePrev').onclick=()=>choose(+pick.value-1)
  $('plateNext').onclick=()=>choose(+pick.value+1)
  $('plateCopy').onclick=()=>copy('plateCode','plateCopy')
  choose(0)
}
function init(){
  $('tour').replaceChildren(...tours.map((t,i)=>new Option(t.no+'　'+t.name,i)));$('tour').value=tours.findIndex(t=>t.no===900);tour()
  set('terrainCounts','调整前后均取本版园界与水域。园内旱地有 '+num(summary.raised)+' 列抬高，'+num(summary.cut)+' 列降低。院基、已标出的通行线和水域在这一步保持原有标高。接路踏步另按脚面校核。')
  const img=new Image()
  img.onload=()=>{
    const cv=document.createElement('canvas');cv.width=q;cv.height=v
    const ctx=cv.getContext('2d');ctx.drawImage(img,0,0);land=ctx.getImageData(0,0,q,v).data
    raster('old');raster('now');raster('change')
    ready=true;fill(0);whole();events();scenes61();$('busy').hidden=true;document.body.dataset.ready='yes'
  }
  img.onerror=()=>set('busy','未能读取地形图。请重新打开完整的导览文件。')
  img.src=DATA.image
}
init()
