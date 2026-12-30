'use strict'
const $=id=>document.getElementById(id)
const ge=(id,val)=>$(id).textContent=val
const ih=(id,val)=>$(id).innerHTML=val
const root='三潭印月/',src=f=>root+f
const mapSvg=(f,x,y,w,h,extra='')=>`<image href="${src(f)}" x="${x}" y="${y}" width="${w}" height="${h}" preserveAspectRatio="none" ${extra}/>`
const bands=['一','二','三','四','五','六','七','八','九']
const pages=['sail','profile','plates','compare']
const {tracks,glides,scan,paper,shape}=DATA
let mode=0,trip=0,position=18,mood=0,zoom=0,layer=2,subject=1,edition=0,mark=true,rule=true,paperIndex=0,set=0,pair=0,timer=0
const clamp=(x,lo,hi)=>Math.max(lo,Math.min(hi,x))
const dec=(n,d=1)=>Number(n).toFixed(d)
const children=id=>Array.from($(id).querySelectorAll('button'))
function choose(id,i){children(id).forEach((b,k)=>b.setAttribute('aria-pressed',String(i===k)))}
function bind(id,f){children(id).forEach((b,i)=>b.onclick=()=>f(i))}
function list(id,items,f){ih(id,items.map((s,i)=>`<button>${s}</button>`).join(''));bind(id,f)}
function metrics(id,rows){ih(id,rows.map(([a,b,c])=>`<span><small>${a}</small><span><strong>${b}</strong>${c}</span></span>`).join(''))}
function group(id,bounds,html){
 let s=$(id)
 s.setAttribute('viewBox',bounds.join(' '));s.setAttribute('preserveAspectRatio','xMidYMid meet')
 s.innerHTML=html
}
function status(){return glides[trip][position]}
const heading=x=>['北','东北','东','东南','南','西南','西','西北'][Math.round(x/45)%8]
const fileFor=p=>src((mood?'night/':'day/')+p.file)
function disable(){if(timer)clearTimeout(timer);timer=0;ge('play','▶ 舟行')}
function toggle(){
 if(timer){disable();return}
 if(position+1===glides[trip].length)go(0)
 ge('play','Ⅱ 暂停')
 function run(){
  if(mode!==0||position+1>=glides[trip].length){disable();return}
  if($('eye').complete===false){timer=setTimeout(run,130);return}
  go(position+1)
  let p=status()
  if(p.turn||position===glides[trip].length-1){disable();return}
  timer=setTimeout(run,p.label?1350:460)
 }
 timer=setTimeout(run,360)
}
function chart(){
 const s=tracks[trip],r=glides[trip],p=status()
 const [cx,cz]=s.center,x=cx-64,z=cz-64
 const bounds=zoom?[x,z,128,128]:[[2869,474,130,90],[2865,469,140,97],[2954,470,155,151]][trip]
 const base=zoom?mapSvg('航图'+s.no+'.png',x,z,128,128,'style="image-rendering:pixelated"'):mapSvg('above.webp',2850,468,260,156)
 const xy=a=>a.eye[0]+','+a.eye[2],f=r[0],l=r[r.length-1]
 let track=r.map(xy).join(' '),done=r.slice(0,position+1).map(xy).join(' ')
 let body=base+`<g fill="none" stroke-linejoin="round" stroke-linecap="round"><polyline points="${track}" stroke="#1a2026" stroke-opacity=".9" stroke-width="1.8"/><polyline points="${track}" stroke="#ffd473" stroke-width="1.1"/><polyline points="${done}" stroke="#fff4c2" stroke-width=".55"/></g>`
 for(let t of r)if(t.label){
  const fill=t===f?'#236a49':t===l?'#a6452b':'#f9e3a8'
  body+=`<circle cx="${t.eye[0]}" cy="${t.eye[2]}" r="${t===f||t===l||t.turn?2.05:1.18}" fill="${t.turn?'white':fill}" stroke="${t.turn?'#b23824':'#1e3436'}" stroke-width="${t.turn?1:.45}"/>`
 }
 const [bx,bz,w,h]=bounds
 if(!zoom)body+=`<g stroke="#142c29" stroke-width=".75" paint-order="stroke" fill="white" font-size="4"><text x="${bx+w-8}" y="${bz+8}" text-anchor="middle">北</text><path d="M${bx+w-8} ${bz+10}l2 6-2-1-2 1Z"/><text x="${bx+6}" y="${bz+h-8}">10 格</text><path d="M${bx+6} ${bz+h-5}h10" stroke-width="1.8"/><path d="M${bx+6} ${bz+h-5}h10" stroke="white"/></g>`
 body+=`<g id="cursor" transform="translate(${xy(p)}) rotate(${p.move})"><circle r="4.6" fill="#102426" fill-opacity=".52" stroke="#fff6c8" stroke-width=".35"/><path fill="${p.back?'#f68c60':'#fff'}" d="M0-3.7L2.6 2.8 0 1.5-2.6 2.8Z"/></g>`
 group('tracemap',bounds,body)
 $('plot').classList.toggle('square',!!zoom)
 $('tracemap').style.aspectRatio=w+' / '+h
 $('tracemap').onclick=e=>{
  const b=$('tracemap').getBoundingClientRect(),X=bx+(e.clientX-b.left)*w/b.width,Z=bz+(e.clientY-b.top)*h/b.height
  let i=0,min=1e9
  r.forEach((t,j)=>{let dist=Math.hypot(X-t.eye[0],Z-t.eye[2]);if(dist<min){min=dist;i=j}})
  manual(i)
 }
}
function go(j){
 const r=glides[trip],s=tracks[trip]
 position=clamp(j,0,r.length-1)
 const p=status(),last=r.length-1
 $('eye').src=fileFor(p)
 const before=r.slice(0,position+1).reverse().find(q=>q.label),after=r.slice(position+1).find(q=>q.label)
 const n=p.label||before.label+' → '+after.label
 $('eye').alt=s.name+' · '+n+(mood?' · 暮色':' · 白天')
 ge('where','X '+dec(p.eye[0])+'　Z '+dec(p.eye[2]));ge('now',n)
 ge('num',position+1+' / '+r.length)
 ge('bearing',(p.back?'倒划向':'航向')+heading(p.move))
 $('compass').setAttribute('transform','rotate('+p.move+')')
 $('indicator').classList.toggle('spin',p.back)
 $('seek').value=position;$('seek').setAttribute('aria-valuetext',n+'，'+dec(p.progress)+' 格')
 $('prev').disabled=position===0;$('next').disabled=position===last
 ge('nextPoint',after?'距「'+after.label+'」约 '+dec(after.progress-p.progress)+' 格':'已到泊位　'+s.landing.note)
 let clue=''
 if(p.turn)clue='洞里停船　再点舟行，倒划退出'
 else if(p.back)clue='船头仍向西　倒划 '+dec(p.gap)+' 格'
 else if(position===last)clue='停稳后下船'
 else if(!position)clue='下一步从水面出发'
 else if(p.seg===r.at(-1).seg-1)clue='靠岸，减速'
 else if(trip===2&&p.seg===5)clue='取 Z 503 的水口'
 else clue='已行 '+dec(p.progress)+' 格'
 ge('cue',clue)
 let u=r.filter(k=>k.label)
 choose('stops',u.indexOf(before))
 chart()
 const head=!position?s.launch.note:position===last?s.landing.note:p.turn||p.back?'两洞入口都朝东，西端有石壁。保持船头朝西，按后退键退过洞口，先在明水处转向。':trip===1&&p.seg<=11?'船进洞后，留意两处滴水石尖。见红边白心的折返点就收桨，向后划出。':trip===2&&p.seg<=7?'先向北避开南端石脚。向东穿廊时保持在 Z 503 左右，上有连廊，左右都有石墩。':trip===2&&p.seg>=13?'靠东一段是涌金桥。转东时贴近 Z 595，出桥向南靠岸。':trip===0?'从东边两塔之间入，绕过西塔后再往南。由西塔南面上岸，能接第二程。':trip===2?'离开直廊后，顺东南湾转向南。前方石桥只有一孔，入桥前减速。':'过三塔北面后沿岸东行，临近廊西侧再转南。'
 ge('tip',head)
 if(position<last&&typeof Image==='function'){const im=new Image();im.src=fileFor(r[position+1])}
}
function manual(i){disable();go(i)}
function clip(label,cmd){
 const val='/function '+cmd
 let b=$('copied')
 b.textContent=val
 if(navigator.clipboard?.writeText)navigator.clipboard.writeText(val).then(()=>{if(b.textContent===val)b.textContent='已复制　'+val}).catch(()=>{if(b.textContent===val)b.textContent=val})
}
function selectRoute(i,start=0){
 disable();trip=i;choose('choices',i)
 const s=tracks[trip],r=glides[trip],proof=DATA.routes[trip]
 $('seek').max=r.length-1
 let stops=r.map((p,j)=>p.label?j:-1).filter(k=>k>=0)
 list('stops',stops.map(j=>r[j].label),n=>manual(stops[n]))
 children('stops').forEach((b,k)=>b.classList.toggle('reverse',r[stops[k]].turn))
 ge('pilot','第'+bands[i]+'程')
 ge('story',s.intro)
 metrics('sailStats',[['主航程',dec(proof.length),'格'],['连放船靠岸',dec(r.at(-1).progress),'格'],['最窄通行带',dec(proof.width,2),'格']])
 ge('chartinfo','图号 '+s.id+'　·　最窄通行带按主航线中心向两侧等宽取值。'+(s.turn.length?'红边白心为停船折返点。':'图上点任意位置，跳到最近机位。'))
 const q=s.no,cmds=[['从北亭步行','ywalk:go/397'],['本程放船','ymy:moon/d'+q],['取木船','ymy:boat/take'],['领航图','ymy:moon/m'+q],['显航标','ymy:moon/l'+q],['本程说明','ymy:moon/r'+q],['看登岸地','ymy:moon/p'+q],['舟路总目','ymy:moon']]
 list('cmd',cmds.map(([label,cmd])=>label+' <em>'+cmd+'</em>'),j=>clip(...cmds[j]))
 const cuts=[
  [['landing','第一程　放船时向下看第二格水面'],['between','回首西塔，二仙洞在塔后'],['crown','仰托与顶珠之间露出的两道暗缝']],
  [['mouth','从石鼻外向西看南洞口'],['raise','由南洞水面向上看滴水尖，游戏中另有滴水粒子'],['rock','从北洞内转身，望见廊与塔']],
  [['lantern','入直廊前，对准两根石脚之间'],['pass','穿过涌金桥的券洞'],['end','东边登岸后回身读桥额']]
 ]
 ih('shoreViews',cuts[i].map(([key,title])=>'<figure><a href="'+src(key+'.webp')+'" target="_blank" rel="noopener"><img loading="lazy" alt="'+title+'" src="'+src(key+'.webp')+'"></a><figcaption>'+title+'</figcaption></figure>').join(''))
 ge('copied','')
 go(start)
}

const lore=[
 ['鼓座有多少在水下','绢本只画出水线以上的弧肩。旧址照有分节座石，水下高度无法用这幅画直接量出。','半浸入水的底部向上安八道收分，水下保留三格见方的脚。'],
 ['从座上收细','座顶的两道横楞和细腰把鼓座与下轮盘分开。浅灰色只取画里的明暗。','腰部压低，向上托住下盘。横楞以斜长石条交叠成环。'],
 ['下盘宽于上盘','绢本三塔都有两道明显外挑的盘。按三个塔影归一后，下盘外幅约为上盘的 1.41 倍。','下盘分九道收放。早稿在侧面留了四处亮孔，本版撤去，塔基照片不能证明这种孔位。'],
 ['塔颈微微上收','图中最显眼的竖直轮廓，夹在两盘之间。下宽上窄的程度按画意取值。','颈下留承口，顶端微挑。模型最宽处含承口，所以略宽于画中段身的手量值。'],
 ['上盘出沿','上盘较薄，边缘划出一道亮线。水粉画只够辨别三座塔的浅色轮廓。','白色薄边下压一层灰石。轮盘上下各收一层，避免远看和塔颈连成一根。'],
 ['珠下仰托','上端两侧向上弯起，中心以小柱承珠。画上弧口与珠有一段重叠。','外圈分三道提起，中央小柱与顶珠底部相交。保持两旁凹口，七段高度不应直接相加。'],
 ['顶端一点圆光','珠上收窄，下嵌入顶托。原物石质与否、顶心是否另有用途，现有图证都不足以判断。','分八层做球形收分。最下层嵌入托心，和外围的弧瓣之间留暗缝。']
]
function profile(){
 choose('subjects',subject);choose('versions',edition);choose('layers',layer)
 const m=shape.layers[layer],rec=scan.points[subject][layer],H=scan.heights[subject],B=scan.points[subject][0][2]
 const axis=scan.points[subject][2],C=(axis[0]+axis[1])/2,cornerX=C-H*.5,cornerY=B-H*1.125
 let lines=mapSvg('paper/silk.png',0,0,830,505)
 if(rule){
  lines+=`<path d="M${C} ${B-H*1.07}v${H*1.14} M${C-H*.42} ${B}h${H*.84}" fill="none" stroke="#126461" stroke-dasharray="2 2" stroke-width=".85"/>`
  scan.points[subject].forEach(([a,b,bot,t],k)=>{
   if(k!==layer)lines+=`<path d="M${a} ${bot}H${b}" fill="none" stroke="#275950" stroke-width=".45"/>`
  })
  let [a,b,bot,t]=rec
  lines+=`<rect x="${a}" y="${t}" width="${b-a}" height="${bot-t}" fill="#ab3825" fill-opacity=".11" stroke="#a32a14" stroke-width=".9"/><path d="M${b} ${(t+bot)/2} H${C+.44*H}" stroke="#a32a14"/>`
 }
 group('source',[cornerX,cornerY,H,H*1.25],lines)
 const Y=y=>936-y*832/4.8,X=x=>416+x*832/4.8
 let right=mapSvg(edition?'site/elevation.webp':'elevation.webp',0,0,832,1040)
 if(rule&&!edition){
  for(let side of [1,-1]){
   let ds=shape.outline.map(([lo,hi,w],k)=>(k?'L':'M')+X(w*side)+' '+Y(lo)+'V'+Y(hi)).join('')
   right+=`<path d="${ds}" stroke="#9cebd2" stroke-width="3" stroke-linejoin="round" fill="none"/>`
  }
  right+=`<path d="M42 936H790 M416 48V974" stroke="#fff4e0" stroke-dasharray="8 6" stroke-width="2"/><rect x="${X(-m.span/2)}" y="${Y(m.high)}" width="${m.span*832/4.8}" height="${(m.high-m.low)*832/4.8}" fill="#b43618" fill-opacity=".2" stroke="#ff9978" stroke-width="5"/>`
 }
 if(rule&&edition)right+=`<path d="M42 936H790 M416 48V974" fill="none" stroke="#fff4e0" stroke-dasharray="9 7" stroke-width="3"/>`
 group('projection',[0,0,832,1040],right)
 ge('ruler',rule?'隐藏量线':'显示量线')
 ge('origin','可见塔高 '+H+' 像素')
 ge('modelNote',edition?'总装分五层':'细件高 4.8 格')
 ge('index','第'+bands[layer]+'段　／　'+m.label)
 ge('part',lore[layer][0])
 metrics('measure',[['画中外宽',rec[1]-rec[0],'像素'],['等高后中位',dec(m.nominal,2),'格'],['Java 正面',dec(m.span,2),'格']])
 ge('partNote',lore[layer][1]);ge('partTip',lore[layer][2]+' 每座塔这段有 '+m.parts+' 件。')
}
const entries=[
 ['plan','样 1203'],['offset','样 1704'],['stream','样 1196'],['silk','三塔绢本'],['scroll','池岸绢本'],['paint','水粉画'],['base','塔基与双洞'],['text','塔高旧记']
]
const catalog={
 silk:['方壶胜境里的三点白影','三座塔可见高度依次约 138、153、163 像素。颈部两端各有一盘，上盘比下盘窄。顶珠两旁能看见上弯的小托。','三塔处在不同的透视深度，先把可见高度归一。七段按比例重建，石色和细纹酌补。'],
 scroll:['从塔影看到廊榭','方壶胜境绢本中，直廊在池水之上，红栏与偏青的立柱相间。两端有折接，中间还画有外扩的屋身。','这张画留有较早的敞榭。晚期平面只见窄廊，故本版只取廊色、塔身等立面线索。这里展示池边局部，原幅可另开查看。'],
 paint:['朱栏与窄石脚','水粉合本第十四幅。画中三座浅色小塔排在屋后。跨水处能分出檐下青色、朱红的栏杆和浅色石脚。','不能从这张画数定晚期柱数。直廊两侧各八根石脚，跨数和间距依既有游戏岸线处理。'],
 base:['水线下还剩什么','资料 152 图 1。旧址照显示归位的三处塔基、北面低岸与左侧洞口。近处座石有环缝与朝上的凹口。','归位照片不是焚毁前的完整立面。近处基座显著大于远处，不能直接把照片间距当平面尺寸。'],
 text:['二点四米与两座水帘洞','资料 152 文件第 126 页记三座塔高 2.4 米，塔西青石叠洞，上有活水滴落。同页还记道光时撤去跨河敞榭。','书中并见砖塔、石塔等不同叫法。这里使用浅色石材拟形。洞内四处滴水位置为游戏表达，未见原管路的准确走向。']
}
const d2=v=>dec(v,2)
function papers(){
 choose('papers',paperIndex)
 let [key,title]=entries[paperIndex],c=paper.crops[key],entry=paper.sources[c.book],fit=paper.fits.find(q=>q.key===key)
 const [w,h]=c.dims
 let img=mapSvg('paper/'+key+'.png',0,0,w,h)
 if(mark&&fit){
  const [a,b,d]=fit.stations,x=fit.rail,y=fit.yRail
  const path=`M${a} L${b} L${d}Z M${a} H${x} M${x} ${y[0]}V${y[1]}`
  img+=`<path fill="none" stroke="#fff1bd" stroke-width="7" opacity=".95" d="${path}"/><path fill="none" stroke="#922f18" stroke-width="3.5" d="${path}"/>`
  fit.stations.forEach(pt=>{img+=`<circle cx="${pt[0]}" cy="${pt[1]}" r="12" fill="none" stroke="#944226" stroke-width="3"/>`})
 }
 group('paper',[0,0,w,h],img)
 $('paper').setAttribute('aria-label',title)
 $('guideLine').hidden=!fit;ge('guideLine',mark?'隐藏标记':'显示标记')
 ge('detail',entry.title+'　·　'+(c.page?'文件页 '+c.page:'第二十九景')+'　·　裁片 '+w+' × '+h)
 $('original').href=entry.href+(c.page?'#page='+c.page:'')
 $('enlarge').href=src('paper/'+key+'.png')
 ge('ref','资料 '+c.book+'　／　'+title)
 ge('plateTitle',fit?fit.title:catalog[key][0])
 ge('reading',fit?fit.note:catalog[key][1])
 if(fit){
  const tr=[...paper.fits,paper.current].map((s,j)=>`<tr class="${s.key===key?'live':s===paper.current?'built':''}"><td>${entries[j]&&j<3?entries[j][1]:'现模型'}</td><td>${d2(s.ratio)}</td><td>${d2(s.spanRatio)}</td></tr>`).join('')
  ih('measurements',`<table><thead><tr><th>东两塔纵距为 1</th><th>西塔偏距</th><th>西塔至廊</th></tr></thead><tbody>${tr}</tbody></table>
  <p class="small">西塔偏距取西塔至东侧两点平均横坐标的距离。石塔与廊轴都以墨痕中部手量，这一幅的东塔纵距约 ${fit.heights} 像素，西塔到廊横距约 ${fit.base} 像素。</p>
  <details><summary>读数略移会怎样</summary><p>各点坐标按正负 ${fit.r} 像素试移，西塔偏距比约 ${d2(fit.bounds[0])} 至 ${d2(fit.bounds[1])}，西塔至廊约 ${d2(fit.spanBounds[0])} 至 ${d2(fit.spanBounds[1])}。这里只检验手量敏感度，纸张变形、图样时期和缩放的影响另计。</p></details>`)
 }else ih('measurements','')
 ge('caution',fit?'样 1203 可见一西两东。模型的东西偏距接近图上比例，但西塔到廊为 88 格，是东塔纵距的 5.5 倍。三图读数有别，暂按既有岸脚保留这一偏差。':catalog[key][2])
}

const pairs=[
 ['triple','三塔与双洞','塔体原按方材叠成，四面留亮孔。新稿根据本园绢本，把伸出宽度不同的两盘、收分的塔颈与顶端珠托分开。'],
 ['stone','石鼻分两洞','两洞向东开，洞心相隔十格。中间的石鼻向水边挑出，两侧的岸石和承肩按照片的层次推排。'],
 ['side','十六处上下对柱','直廊七跨，东西各八根石脚。本轮校正后四道柱位偏移，原来仅七处上柱正对石脚，现为十六处。'],
 ['lodge','天色将晚','青柱、朱栏取早画的色意。晚期细长廊局部的灯、栏杆和托木属补配。'],
 ['starlight','夜色里的塔身','先前用发光方块处理亮孔。新版把光留给廊下，塔身只显浅灰。'],
 ['axis','从亭望向西池','北折移至亭心一线，南端转入三间屋。两边阶道可由北岸一直走到放船处。'],
 ['mouth','南洞挑石','两处水洞都止于西壁。洞顶用滴水石尖与封闭水源表达水帘，静态图不显示游戏粒子。'],
 ['lantern','廊脚上看灯','七跨桥廊下保留石脚。过水线从柱间穿过，灯偏向侧面，不占船上方的净空。'],
 ['above','从湾口到涌金桥','西边是双洞，南侧浅湾向东再向南出水。图样中较早的跨水敞榭留在图证里。'],
 ['whole','一座塔','在相同机位下，比较整格方块和逐层分出的弧肩、束腰、出沿与顶珠。'],
 ['shore','西塔南岸','第一程上岸后向南走三步，回望东北方的三塔。两种模型保留一致的三个中心。'],
 ['elevation','西塔正投影','总装保留水上五层方块，游戏存档采用七段细件，总高 4.8 格。']
]
const groupPairs=[[0,1,2,3,4,5,6,7,8],[0,9,4,10,11]]
function wipe(f){
 let j=clamp(Math.round(f),0,100)
 $('wipe').value=j;$('before').style.clipPath='inset(0 '+(100-j)+'% 0 0)'
 $('divider').style.left=j+'%'
 $('leftCap').hidden=j<13;$('rightCap').hidden=j>87
}
function viewPair(i){
 pair=i;choose('compareSet',i)
 const [k,t,n]=pairs[groupPairs[set][i]],base=set?'site/':'old/'
 ge('pairNo',String(i+1).padStart(2,'0')+'　／　'+groupPairs[set].length+' 组同机位')
 ge('leftCap',set?'总装':'第二十七轮');ge('rightCap',set?'Java 细件':'本版')
 ge('wherePair',t);ge('pairNote',n)
 $('before').src=src(base+k+'.webp');$('after').src=src(k+'.webp')
 $('before').alt=t+' · '+(set?'总装方块':'旧稿');$('after').alt=t+' · 本版'
 $('picture').style.maxWidth=k==='elevation'?'420px':''
 $('picture').style.margin='0 auto'
 wipe(+$('wipe').value)
}
function compare(s,i=0){
 set=s;choose('compareType',s)
 list('compareSet',groupPairs[s].map(n=>`<img alt="" src="${src(pairs[n][0]+'.webp')}">${pairs[n][1]}`),viewPair)
 viewPair(i)
}
function drag(e){
 const box=$('picture').getBoundingClientRect()
 wipe(100*(e.clientX-box.left)/box.width)
}
function refresh(n,rewrite=true){
 disable()
 mode=n
 choose('sections',n)
 pages.forEach((id,i)=>$(id).hidden=n!==i)
 if(n===0)selectRoute(trip,position)
 if(n===1)profile()
 if(n===2)papers()
 if(n===3)compare(set,pair)
 if(rewrite)try{history.replaceState(null,'','#'+pages[n])}catch(e){}
}
function openPaper(i){paperIndex=i;refresh(2)}
function fromHash(){
 const m=/^#(sail|profile|plates|compare)(?:-(\d+)(?:-(\d+))?)?$/.exec(location.hash)
 const n=m?pages.indexOf(m[1]):0
 if(m&&m[2]){
  if(n===0){trip=clamp(+m[2]-1,0,2);position=clamp(+(m[3]||0),0,glides[trip].length-1)}
  if(n===1)layer=clamp(+m[2]-1,0,6)
  if(n===2)paperIndex=clamp(+m[2]-1,0,7)
  if(n===3){set=clamp(+m[2]-1,0,1);pair=clamp(+(m[3]||1)-1,0,groupPairs[set].length-1)}
 }
 refresh(n,false)
}
bind('sections',i=>refresh(i))
list('choices',tracks.map((s,j)=>`<span>0${j+1}</span>${s.name}`),selectRoute)
bind('lighting',j=>{mood=j;choose('lighting',mood);go(position)})
bind('maptype',j=>{zoom=j;choose('maptype',zoom);chart()})
choose('lighting',0);choose('maptype',0)
$('seek').oninput=e=>manual(+e.target.value)
$('prev').onclick=()=>manual(position-1)
$('next').onclick=()=>manual(position+1)
$('play').onclick=toggle
bind('subjects',i=>{subject=i;profile()})
bind('versions',i=>{edition=i;profile()})
list('layers',shape.layers.map(t=>t.label),i=>{layer=i;profile()})
$('ruler').onclick=()=>{rule=!rule;profile()}
$('seeSilk').onclick=()=>openPaper(4)
$('seeBase').onclick=()=>openPaper(6)
list('papers',entries.map(t=>t[1]),i=>{paperIndex=i;papers()})
$('guideLine').onclick=()=>{mark=!mark;papers()}
bind('compareType',i=>compare(i))
$('wipe').oninput=e=>wipe(+e.target.value)
$('picture').onpointerdown=e=>{e.preventDefault();$('picture').setPointerCapture(e.pointerId);drag(e)}
$('picture').onpointermove=e=>{if($('picture').hasPointerCapture(e.pointerId))drag(e)}
document.addEventListener('visibilitychange',()=>{if(document.hidden)disable()})
window.addEventListener('hashchange',fromHash)
window.addEventListener('keydown',e=>{
 if(e.ctrlKey||e.altKey||e.metaKey||e.target.tagName==='INPUT'||e.target.tagName==='TEXTAREA')return
 if(e.key==='Escape'){disable();return}
 if(e.code==='Space'&&!mode&&!['BUTTON','A','SUMMARY'].includes(e.target.tagName)){e.preventDefault();toggle();return}
 const shift=e.key==='ArrowLeft'?-1:e.key==='ArrowRight'?1:0
 if(!shift)return
 e.preventDefault()
 if(mode===0)manual(position+shift)
 if(mode===1){layer=(layer+7+shift)%7;profile()}
 if(mode===2){paperIndex=(paperIndex+8+shift)%8;papers()}
 if(mode===3){let l=groupPairs[set].length;viewPair((pair+l+shift)%l)}
})
fromHash()
