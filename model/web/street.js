'use strict'
const $=id=>document.getElementById(id),set=(id,v)=>{$(id).textContent=String(v)},pressed=(id,on)=>$(id).setAttribute('aria-pressed',String(on))
const timeline=street.shots,holes=street.holes,axes=[[0,0],[1408,384],[1920,640]]
const stops=[[0,'双坊之间','朝东走。先数左边山墙上的折线，再看长墙北段。偏左的楼面只有一部分露在前墙上方。'],[2,'再走两步','三层楼的一些窗心又被挡住了。选中下方楼面的一个暗点，把滑杆退回街口。'],[35,'穿过画墙','右侧横楼先显露，左边两楼却时隐时现。路两旁的墙越来越靠近。'],[52,'沿中道','盯住左楼第一层。近墙边缘正从一排窗前掠过。'],[59,'还差一步','再前进一步，留意三层楼最左一列的三扇窗。'],[60,'三组窗齐现','三组楼面上的窗心第一次全部无遮挡。开关底墙，看窗、门和坡地落在哪一段。'],[78,'仰看长墙','走近墙后，山脊楼朝侧面一折。正面五轴，侧面只有三列窄窗。'],[89,'折向北','脚下向北，目光继续向右看画。画面以外的窗仍能从此处望见。'],[100,'近看折面','镜头跟着人转。此时画面只容得下部分窗，但墙已没有遮住窗心。'],[111,'三层楼下','最后两步向东。墙上的浅色竖线合成门扇，侧面一排暗窗使墙面显得更深。']]
const light=street.images.map(u=>u.title)
const leading=i=>String(i).padStart(3,'0')
const file=(m,i)=>'画街/'+m+'/'+leading(i)+'.webp'
const label=j=>{const [p,s,l,k,d]=holes[j];return light[p]+' · '+(s?'侧':'正')+'面 '+l+' 层 第 '+k+' '+(d?'门':'窗')}
const first=j=>timeline.findIndex(q=>q.unblocked[136+j]==='1')
const ready=(v,j)=>v.unblocked[136+j]==='1'
const onscreen=(v,j)=>{let [x,y]=v.xy[j];return x>=0&&x<1280&&y>=0&&y<720}
const qty=timeline.map(q=>q.windows)
const roll='M0 46 L'+qty.map((value,i)=>i+' '+(46-value)).join(' L')+' L111 46 Z'
let current=0,selected=-1,mode='day',marks=false,timer=0,small=false,inkOn=true,follow=true
function details(v){
 const j=selected
 $('inspect').value=String(j)
 $('reveal').disabled=$('clear').disabled=j<0
 if(j<0){set('answer','从北向南，三组画格中心分别有 '+v.clear[0]+' / 88、'+v.clear[1]+' / 20、'+v.clear[2]+' / 28 个无遮挡。点上图任意门窗，可追踪这条视线。');return}
 let note=''
 if(!ready(v,j)){
   let [x,y,z,b]=v.hits[j]
   const names={chiseled_quartz_block:'錾制石英块',smooth_sandstone:'平滑砂岩',gray_terracotta:'灰色陶瓦',white_terracotta:'白色陶瓦',cut_sandstone:'切制砂岩',quartz_block:'石英块',andesite:'安山岩',smooth_quartz:'平滑石英块'}
   note='被坐标 '+x+'，'+y+'，'+z+' 的'+(names[b]||'方块')+'挡住。'
 }else note=onscreen(v,j)?'无遮挡，落在当前画幅内。':'无遮挡，暂在镜头之外。'
 set('answer',note+'从街口走到第 '+first(j)+' 步，首次能看到这一点。')
}
function symbol(x,y,j,r,open,role){
 const picked=j===selected,fill=picked?'#e34822':open?'#ffcb51':'#153733',stroke=picked?'#fffde9':open?'#3a3222':'#fff1be'
 const s=' data-j="'+j+'" fill="'+fill+'" stroke="'+stroke+'" stroke-width="'+r*.26+'" '
 const path=holes[j][4]?'<rect x="'+(x-r)+'" y="'+(y-r)+'" width="'+2*r+'" height="'+2*r+'"'+s+'/>':'<circle cx="'+x+'" cy="'+y+'" r="'+r+'"'+s+'/>'
 let halo=picked?'<circle cx="'+x+'" cy="'+y+'" r="'+1.73*r+'" stroke="#e74324" stroke-width="'+(.24*r)+'" fill="none" pointer-events="none"/>':''
 if(role==='panel')return '<g><title>'+label(j)+'</title>'+path+halo+'<circle cx="'+x+'" cy="'+y+'" r="'+Math.max(44,r)+'" fill="transparent" data-j="'+j+'"/></g>'
 return path+halo
}
function mark(v){
 let main='',elevation=''
 if(mode==='split'){const x=12.8*Number($('edge').value);main='<line x1="'+x+'" x2="'+x+'" y1="0" y2="720" stroke="white" stroke-width="3"/>'}
 for(let j=0;j<holes.length;j++){
   const [p,s,l,k,d,u,t]=holes[j],off=axes[p],show=ready(v,j)
   elevation+=symbol(off[0]+u,off[1]+t,j,27,show,'panel')
   if((marks&&show||j===selected)&&onscreen(v,j)){
     let [x,y]=v.xy[j]
     main+=symbol(x,y,j,j===selected?7:2.4+current*.019,show,'front')
   }
 }
 $('markers').innerHTML=main
 $('dots').innerHTML=elevation
}
function draw(){
 const q=timeline[current],i=current
 $('picture').src=file(mode==='split'?'day':mode,i)
 $('picture').alt='湖东线法画 · '+({day:'晴昼',dusk:'薄暮',wall:'方块底墙',split:'底墙与加画'})[mode]+' · 第 '+i+' 步'
 $('other').hidden=$('compare').hidden=mode!=='split'
 if(mode==='split'){
   if(follow){
     const xs=q.xy.filter((p,j)=>ready(q,j)&&onscreen(q,j)).map(p=>p[0])
     $('edge').value=String(Math.round((Math.min(...xs)+Math.max(...xs))/25.6))
   }
   pressed('fitEdge',follow)
   $('other').src=file('wall',i)
   $('other').style.clipPath='inset(0 '+(100-Number($('edge').value))+'% 0 0)'
 }
 for(const k of ['day','dusk','wall','split'])pressed(k,mode===k)
 pressed('mark',marks)
 $('walk').value=String(i)
 $('prev').disabled=i===0
 $('next').disabled=i===111
 const [x,y,z]=q.foot
 set('here',i)
 set('total',q.windows)
 set('inframe','落在画内 '+q.inview+' 个')
 const tip=stops.filter(t=>t[0]<=i).at(-1)
 set('stopname',tip[1])
 set('cue',tip[2])
 set('sample',(i<89?'向东':i<109?'向北':'向东')+' · 第 '+i+' 步')
 set('tp','/tp @s '+(x+.5)+' '+y+' '+(z+.5)+' '+q.yaw+' '+q.pitch)
 set('copied','')
 for(let st of stops)pressed('stop'+st[0],i===st[0])
 $('chart').innerHTML='<path d="'+roll+'" fill="#98b4a3"/><path d="M'+i+' 0 V46" stroke="#ab4629" vector-effect="non-scaling-stroke" stroke-width="2"/>'
 details(q);mark(q)
}
function pause(){
 if(timer)clearInterval(timer)
 timer=0;set('play','行走')
}
function go(i){pause();current=Math.max(0,Math.min(111,Math.round(i)));draw()}
function play(){
 if(timer){pause();return}
 if(current===111)go(0)
 set('play','停下')
 timer=setInterval(()=>{if(current<111){current++;draw()}if(current===111)pause()},315)
}
function choose(j){pause();selected=j;draw()}
function renderPlan(){
 const val=Number($('cut').value),m=calibration.find(q=>q.limit===val)
 const [a,b]=m.wall
 const y=u=>m.slope*u+m.bias
 let svg='<g stroke="#b73c29" stroke-width="6"><line x1="'+a+'" x2="'+b+'" y1="'+y(a)+'" y2="'+y(b)+'"/><path d="M'+a+' '+(y(a)-24)+'v48 M'+b+' '+(y(b)-24)+'v48"/></g>'
 svg+='<text class="circletext" x="692" y="146" text-anchor="middle">长墙　八丈</text>'
 let rows='',error=[]
 for(const [i,h] of m.houses.entries()){
   let [l,r]=h.ends,tag=i?'南房':'北房',y1=h.lines[0],y2=h.lines[5]
   svg+='<g stroke="#006c64" stroke-width="4" fill="#519682" fill-opacity=".14"><rect x="'+l+'" y="'+y1+'" width="'+(r-l)+'" height="'+(y2-y1)+'"/>'
   for(let v of h.lines.slice(1,-1))svg+='<path d="M'+l+' '+v+' H'+r+'"/>'
   svg+='</g><text class="circletext" x="'+(.5*(l+r))+'" y="'+(y2+60)+'" text-anchor="middle">'+tag+'</text>'
   rows+='<tr><th>'+tag+'</th><td>'+h.xz[0].toFixed(2)+'</td><td>'+h.xz[1].toFixed(2)+'</td><td>'+h.anchor.join('，')+'</td></tr>'
   error.push(Math.hypot(h.xz[0]-h.anchor[0],h.xz[1]-h.anchor[1]).toFixed(2))
 }
 set('fit',m.samples+' 点拟合长墙西皮')
 set('residual','按当前墨线，模型房心与反算结果相距 '+error.join(' 格、')+' 格。东向每像素折 '+m.dx.toFixed(5)+' 格，南向折 '+m.dz.toFixed(5)+' 格。')
 $('ink').innerHTML=inkOn?svg:''
 pressed('traces',inkOn)
 $('rows').innerHTML=rows
 $('scaleview').setAttribute('viewBox',small?'26 92 1368 598':'0 0 1420 1338')
 set('zoom',small?'看全图':'只看东段')
}
$('stops').innerHTML=stops.map(([i,s])=>'<button id="stop'+i+'">'+i+' · '+s+'</button>').join('')
for(let [i]of stops)$('stop'+i).onclick=()=>go(i)
$('inspect').innerHTML='<option value="-1">点选画中某一扇门窗</option>'+holes.map((q,j)=>'<option value="'+j+'">'+label(j)+'</option>').join('')
$('inspect').onchange=e=>choose(Number(e.target.value))
$('dots').onclick=e=>{if(e.target.hasAttribute('data-j'))choose(Number(e.target.getAttribute('data-j')))}
$('clear').onclick=()=>choose(-1)
$('reveal').onclick=()=>{if(selected>=0)go(first(selected))}
$('walk').oninput=e=>go(Number(e.target.value))
$('prev').onclick=()=>go(current-1)
$('next').onclick=()=>go(current+1)
$('play').onclick=play
for(const k of ['day','wall','split','dusk'])$(k).onclick=()=>{mode=k;draw()}
$('edge').oninput=()=>{follow=false;draw()}
$('fitEdge').onclick=()=>{follow=!follow;draw()}
$('mark').onclick=()=>{marks=!marks;draw()}
$('full').onclick=async()=>{
 pause()
 try{if(document.fullscreenElement)await document.exitFullscreen();else await $('viewer').requestFullscreen()}
 catch(e){window.open($('picture').src,'_blank','noopener')}
}
$('copy').onclick=async()=>{
 pause()
 try{await navigator.clipboard.writeText($('tp').textContent);set('copied','已复制')}
 catch(e){const range=document.createRange();range.selectNodeContents($('tp'));const s=window.getSelection();s.removeAllRanges();s.addRange(range);set('copied','已选中，请手动复制')}
}
$('cut').onchange=renderPlan
$('traces').onclick=()=>{inkOn=!inkOn;renderPlan()}
$('zoom').onclick=()=>{small=!small;renderPlan()}
document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()})
document.addEventListener('keydown',e=>{
 if(e.ctrlKey||e.metaKey||e.altKey||['INPUT','SELECT','TEXTAREA'].includes(e.target.tagName))return
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();go(current+(e.key==='ArrowRight'?1:-1))}
})
draw();renderPlan()
