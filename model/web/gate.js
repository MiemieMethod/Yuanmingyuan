const $=id=>document.getElementById(id),txt=(id,s)=>$(id).textContent=String(s),attr=(id,k,v)=>$(id).setAttribute(k,String(v)),press=(id,x)=>attr(id,'aria-pressed',!!x),event=(k,fn)=>$(k).onclick=fn
const link=(k,p)=>attr(k,'href',p),file=f=>'铁花门/'+f+'.webp',photo=(k,f,alt)=>{attr(k,'src',file(f));attr(k,'alt',alt)}
const state={tab:0,eye:'e',i:0,k:4,alpha:85,blank:false,all:true,rule:false,plate:0,way:0,d:0,step:0}
function options(k,names,sel){$(k).innerHTML=names.map((t,j)=>'<button data-k="'+j+'" aria-pressed="'+(sel===j)+'">'+t+'</button>').join('')}
function group(k,f){event(k,e=>{const q=e.target.closest('button[data-k]');if(q)f(+q.dataset.k)})}
const buttons=Object.keys(data.angles)
const commands=[['东面看铁花','ygate:visit'],['穿堂看笼网','ygate:west'],['合门','ygate:close'],['开门','ygate:open'],['恢复全开','ygate:reset'],['开合菜单','ygate:menu'],['养雀笼图证','ymy:geo/r0772']]
for (const t of data.ways)for(let d=0;d<2;d++)commands.push([t.name+(d?' · 回程':' · 正走'),'ywalk:go/'+(t.no*2-1+d)])
$('cmd').innerHTML=commands.map(([t],j)=>'<option value="'+j+'">'+t+'</option>').join('')
function command(j){$('cmd').value=String(j);txt('code','/function '+commands[j][1]);txt('copy','复制命令')}
$('cmd').onchange=e=>command(+e.target.value)
event('copy',async()=>{let s=$('code').textContent
 try{await navigator.clipboard.writeText(s);txt('copy','已复制')}
 catch(e){let r=document.createRange();r.selectNodeContents($('code'));const m=window.getSelection();m.removeAllRanges();m.addRange(r);txt('copy','请复制选区')}})
let timer=null
function halt(){if(timer!==null)clearInterval(timer);timer=null;txt('play',state.i===16?'播放合门':'播放开门')}
function live(){
 const j=state.i,k=state.eye,[deg,width]=data.stops[j],ang=deg*Math.PI/180
 const label=data.angles[k][0],des=j===0?'合扇':j===16?'全开':j===8?'半开':'转动中'
 photo('hero',k+j,label+'，'+deg+' 度');link('large',file(k+j));txt('tag',label+'　·　'+des)
 txt('position',des);txt('angle',deg+'°');txt('gap',width.toFixed(3)+' 格');txt('count',(j+1)+' / 17')
 txt('explain',j===0?'从东面看，两把执手相对，瓶枝在上，卷叶在下。':j===16?'两扇收在穿堂两侧。中路贯通，桥头和西面的水法隔门相望。':'俯视图上方是西。门扇向穿堂转动，红点标出两侧实际转轴。')
 $('frame').value=j
 txt('viewNote',({e:'桥头向西，透过铁花看穿堂。',w:'从西侧穿堂看东桥，左边是北。',p:'正投影不随视距缩小，用来比对横带与中缝。',n:'向西北斜看，近处是南扇、南翼墙和一侧瓶龛。'})[k]+' 点图可查看大图。')
 options('views',buttons.map(b=>data.angles[b][0]),buttons.indexOf(k))
 let a=176-2.44*42,b=352-a,y=129,r=2.373*42,h=y-r*Math.sin(ang),l=a+r*Math.cos(ang)
 let s='<path d="M0 128H60M292 128H352" stroke="#b7a583" stroke-width="22"/><path d="M'+a+' '+(y-r)+'A'+r+' '+r+' 0 0 1 '+(a+r)+' '+y+' M'+b+' '+(y-r)+'A'+r+' '+r+' 0 0 0 '+(b-r)+' '+y+'" fill="none" stroke="#a17f54" stroke-dasharray="4 3"/>'
 s+='<path d="M176 34V144M51 129H301" stroke="#a3977b" stroke-dasharray="7 6" opacity=".7"/>'
 for(let m of [1,-1]){
   let z=m===1?a:b,end=m===1?l:352-l
   s+='<path d="M'+z+' '+y+'L'+end+' '+h+'" stroke-width="6.5" stroke-linecap="round" stroke="#194b44"/><circle cx="'+z+'" cy="'+y+'" r="5.6" fill="#a54531" stroke="#fff" stroke-width="2"/>'
 }
 s+='<g fill="#374b45" font-size="12.5" text-anchor="middle"><text x="176" y="20">穿堂　西</text><text x="176" y="164">东　桥</text><text x="27" y="102">南</text><text x="325" y="102">北</text></g>'
 $('plan').innerHTML=s
 if(timer===null)txt('play',j===16?'播放合门':'播放开门')
}
group('views',j=>{state.eye=buttons[j];live()})
function seek(j){halt();state.i=j;live()}
$('frame').oninput=e=>seek(+e.target.value)
for(let [id,j] of [['shut',0],['middle',8],['wide',16]])event(id,()=>seek(j))
event('play',()=>{
 if(timer!==null)return halt()
 const dir=state.i===16?-1:1
 for(let j=0;j<=16;j++){let im=new Image();im.src=file(state.eye+j)}
 txt('play','暂停')
 timer=setInterval(()=>{state.i+=dir;live();if(state.i===16||state.i===0)halt()},180)
})
const notes=[
'两扇同时投到原图上，保留同一比例。中央两根梃的距离和原刻有差异。',
'两根外梃、两根中梃是整扇的骨架。横带分成上格、腰带、下格。细栏按构造补足。',
'角部有交叉短杆，额下与底带有成对弯卷。腰间挂饰缩成细线，不能判断的花叶按对称关系推想。',
'两侧窄条内的连环花向上下展开。小铜色结点用来分出节奏，颜色是推想。',
'瓶口外张，腹部饱满，底下收颈再接足。左右两枝弯曲的把手仍然透空。',
'看枝端小点与成对披叶。用细杆沿图分段转折，未用实心板填平瓶心。',
'下格大卷由外向内回收，尖端卷向两侧。内圈较细，保留中心的镂空。',
'中轴尖叶在腰带下起头，末端接小花。原画底部笔线密集，取能看清的转折。',
'两扇各四个转套，靠中梃的执手做成两面可握。铜版不能确定合页方向与背面做法。'
]
const layerSVG=data.layers.map(row=>'<path fill-rule="nonzero" d="'+row.map(a=>'M'+a[1].map(b=>b.join(',')).join('L')+'Z').join('')+'"/>')
function trace(){
 const i=state.k,groups=['全部铁件',...data.groups.slice(0,8)]
 options('parts',groups,i);press('trace',!state.blank);press('clean',state.blank)
 attr('overlay','class','folio'+(state.blank?' blank':''))
 txt('alpha',state.alpha+'%');txt('layerName',groups[i]);txt('partNote',notes[i]);txt('partCount',(i?data.layers[i-1].length:890)+' 件')
 press('ruler',state.rule);press('ghost',state.all);$('ghost').disabled=i===0
 let s=layerSVG.map((v,j)=>'<g fill="'+(!i||j+1===i?(state.blank?'#13423c':'#a02819'):'#244a44')+'" opacity="'+(state.alpha/100*(!i||j+1===i?1:state.all?.26:0))+'">'+v+'</g>').join('')
 if(state.rule)s+='<path d="M22 20V630M378 20V630M200 23V630M10 39H383M10 365H383M10 617H383" fill="none" stroke="#007789" stroke-width="1.8" stroke-dasharray="7 4"/><rect x="37" y="640" width="316" height="58" rx="3" fill="#163f3b"/><g text-anchor="middle" fill="#fff9e4" font-size="16"><text x="195" y="663">画面约宽 356　高 578 像素</text><text x="195" y="687">腰带距下边约 44%</text></g>'
 $('drawing').innerHTML=s
}
group('parts',i=>{state.k=i;trace()})
event('trace',()=>{state.blank=false;trace()});event('clean',()=>{state.blank=true;trace()})
event('ghost',()=>{state.all=!state.all;trace()});event('ruler',()=>{state.rule=!state.rule;trace()})
$('opacity').oninput=e=>{state.alpha=+e.target.value;trace()}
const sheets=data.sheet.sheet
function plate(i){
 state.plate=(i+sheets.length)%sheets.length
 const j=state.plate,[title,p,[x,y,w,h],eye,aim,fov,info]=sheets[j]
 txt('plateTitle',title);txt('plateN',(j+1)+' / '+sheets.length)
 photo('scan','铜'+j,title+'原卷');link('scanLink',file('铜'+j))
 photo('shot','景'+j,title+'模型');link('shotLink',file('景'+j));link('fullShot',file('景'+j))
 txt('sheetCaption','文件页 '+p+'　·　'+(x?'原图左上 ('+x+', '+y+')　'+w+' × '+h:'全幅　'+w+' × '+h))
 link('fullScan',file('铜'+(p===9?0:5)));txt('modelCaption','模型　'+(p===9?'自西向东':'自东向西')+'　·　视野 '+fov+'°')
 txt('readPlate',info)
 options('plates',sheets.map(t=>t[0].replace('第六幅 · 養雀籠','').replace('第七幅 · 養雀籠','').replace('西面','西面全图').replace('東面','东面全图')),j)
}
event('nextPlate',()=>plate(state.plate+1));event('prevPlate',()=>plate(state.plate-1));group('plates',plate)
const coord=([x,y,z])=>[x+.5-3510,z+.5-585]
const lines=pts=>pts.map(k=>coord(k).join(',')).join(' ')
function walk(){
 const {way:w,d,step:j}=state,t=data.ways[w],p=t.paths[0],s=d?t.steps-j:j,q=p[s]
 options('walks',data.ways.map(x=>x.name),w)
 press('go',d===0);press('back',d===1);txt('routeName',t.ends[d]+'至'+t.ends[1-d]);txt('routeN','第 '+t.no+' 线')
 $('step').max=t.steps;$('step').value=j;$('through').disabled=!t.cross.length
 txt('howfar',j+' / '+t.steps+' 步');txt('xyz',q.join('　'));txt('direction',t.tips[d])
 link('walkOpen','三园步行.html#'+t.no)
 let svg=''
 for(let m=0;m<data.ways.length;m++)if(w!==m)svg+='<polyline points="'+lines(data.ways[m].paths[0])+'" stroke="#ffe8aa" stroke-opacity=".73" stroke-width="1.5" fill="none"/>'
 svg+='<g stroke-linejoin="round" stroke-linecap="round" fill="none"><polyline points="'+lines(p)+'" stroke="#143832" stroke-width="3.1"/><polyline points="'+lines(p)+'" stroke="#fff7e3" stroke-width="1.96"/><polyline points="'+lines(d?p.slice(s):p.slice(0,s+1))+'" stroke="#ba4625" stroke-width="1.5"/></g>'
 const [a,b]=coord(q)
 $('routes').innerHTML=svg+'<rect x="79.4" y="60" width="2.2" height="7" rx=".47" stroke="#21382e" stroke-width=".5" fill="#f1bd63"/><circle cx="'+a+'" cy="'+b+'" r="2.35" fill="#b5371d" stroke="#fff8e3" stroke-width=".85"/>'
 command(7+w*2+d)
}
group('walks',k=>{state.way=k;state.step=0;walk()})
for(let [name,d] of [['go',0],['back',1]])event(name,()=>{state.d=d;state.step=0;walk()})
$('step').oninput=e=>{state.step=+e.target.value;walk()}
event('through',()=>{const t=data.ways[state.way];if(!t.cross.length)return;state.step=state.d?t.steps-t.cross[0]:t.cross[0];walk()})
event('routes',e=>{
 const a=$('routes').getBoundingClientRect(),x=(e.clientX-a.left)*180/a.width,y=(e.clientY-a.top)*126/a.height
 const t=data.ways[state.way];let d=Infinity
 t.paths[0].forEach((k,i)=>{const [u,v]=coord(k),r=(u-x)**2+(v-y)**2;if(r<d){d=r;state.step=state.d?t.steps-i:i}})
 walk()
})
function tab(j){
 halt();state.tab=j
 for(let k=0;k<4;k++){press('tab'+k,k===j);$('panel'+k).hidden=k!==j}
 if(j===0){live();command(0)}
 if(j===1){trace();command(2)}
 if(j===2){plate(state.plate);command(6)}
 if(j===3)walk()
}
for(let j=0;j<4;j++)event('tab'+j,()=>tab(j))
link('source',data.sheet.source+'#page=10')
tab(0)
