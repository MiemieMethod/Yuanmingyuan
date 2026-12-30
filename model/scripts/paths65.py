"""水路、山脊和三园台前台后。只取发行档复读的脚位和剖面。"""
from lineplate65 import *
import io,zipfile,re
levels=[tint(n)for n in NAME]
meta=checkSRC(cur);r=read(sub/'岸线图层.json')
for m in r['maps']:assert sha(sub/m['file'])==m['sha']
assert meta['zip']==r['stamp']
V=read(a/'register.json')
D=tmp/'trial75/check'
Q=read(sub/'图证位置.json')
lenses={s['key']:s for s in Q['lenses']};seal=read(sub/'机位65.json')
siblings={s['key']:s for s in read(sub/'旧线位置.json')['lenses']}
sibseal=read(tmp/'field75/旧线/机位65.json')
assert len(siblings)==len(sibseal)==268 and not siblings.keys() & lenses.keys()
lenses.update(siblings);seal.update(sibseal)
all_walk=read(a/'walk-all.json')
lines={k['number']:k for k in read(a/'linepack-land.json')['lines']}
boat=read(D/'wu-game.json')['water']
assert boat==read(root/'data/relief60/paddle64.json')['route']
images={}
theater=read(sub/'看戏机位.json')
assert theater['zip']==meta['zip']
def stage(k):
 snaps=[]
 for loc,q in theater['pictures'].items():
    no,i=map(int,loc.split('/'))
    if k!=no:continue
    path=tmp/'field75/stage'/q['file']
    assert sha(path)==q['sha']and q['feet']==all_walk[k-1]['paths'][0][i]
    with Image.open(path)as im:
        assert im.size==(1280,720)
    snaps.append([i,'data:image/webp;base64,'+base64.b64encode(path.read_bytes()).decode('ascii')])
 return snaps
def encode(im,fmt='WEBP',**kw):
 b=io.BytesIO();im.save(b,fmt,**kw);return 'data:image/'+fmt.lower()+';base64,'+base64.b64encode(b.getvalue()).decode('ascii')
def picture(key):
 path=(tmp/'field75/旧线' if key in siblings else sub/'帧')/f'{key}-75.webp';row=lenses[key];sig=seal[key]
 assert sha(path)==sig['sha256'] and sig['zip']==meta['zip'] and row['camera']==sig['camera']
 with Image.open(path)as im:
    im.thumbnail((1168,657),Image.Resampling.LANCZOS)
    return dict(key=key,book="旧线图证" if key in siblings else "六处接岸与湖上行舟",url=encode(im,quality=92),title=row['title'],near=row['near'],camera=row['camera'],hint=row['basis'])
def emb(tiles):
 return encode(Image.fromarray(tiles),'PNG',compress_level=5)
def local(k,pts):
 x,y,z=zip(*[p[:3]for p in pts])
 pad=19 if k in (1747,0,1748) else 12
 focus=[math.floor(min(x))-pad,math.floor(min(z))-pad,math.ceil(max(x))+pad+1,math.ceil(max(z))+pad+1]
 x,z,X,Z=focus
 w0,h0=X-x,Z-z
 px=math.ceil(max(0,(2.33*h0-w0)/2));pz=math.ceil(max(0,(1.32*w0-h0)/2))
 box=[x-px,z-pz,X+px,Z+pz] if k else [x-336,z-18,X+336,Z+18]
 x,z,X,Z=box
 tile=c.region_box(x,z,X,Z,cur)
 assert tile.shape[::2]==(Z-z,X-x),(tile.shape,box)
 layers={};sheets=[]
 for m in r['maps']:
    with Image.open(sub/m['file'])as im:sheets.append(encode(im.crop(box),lossless=True))
 rgb=np.array([list(bytes.fromhex(s[1:]))for s in swatch],dtype='uint8')
 shade=np.asarray(levels)
 if k:
    for h0 in sorted(set(math.floor(j)for j in y)):
        # 截到脚面所在层往上一格，最深只向下看三格。
        fl=max(0,h0-48)
        row=shade[tile[:,fl-3:fl+2,:]]
        val=np.zeros(row.shape[::2],np.uint8)
        amt=np.zeros(row.shape[::2],float)
        for dy in range(5):
            pick=row[:,dy,:]>0;val[pick]=row[:,dy,:][pick];amt[pick]=(.82,.87,.94,1,1.055)[dy]
        amt[val==0]=1
        img=rgb[val].astype(float)*amt[:,:,None]
        grad=np.clip(np.roll(amt,1,0)-amt,-.14,.14)
        img-=grad[:,:,None]*98
        layers[h0]=emb(np.clip(img,0,255).astype('uint8'))
 py=[];depth=[];stack=[];hi=max(math.ceil(max(y))+11,99 if k in(0,1747)else 88)
 solids=np.asarray([n not in ('air','void_air','cave_air')for n in NAME])
 bed=NAME.index('water')
 for px,py0,pz,cap in pts:
    col=tile[math.floor(pz)-z,:,math.floor(px)-x]
    under=0
    if not k:
        j=65
        while NAME[col[j-48]]=='water':j-=1
        under=65-j
        blocked=np.flatnonzero(solids[col[18:]])
        cap=int(blocked[0])if len(blocked)else None
        assert under>=1 and (cap==None or cap>=4),(px,pz,under,cap)
    py.append([px,py0,pz,cap,under]);stack.append(col[60-48:hi+1-48].tolist())
    depth.append(under)
 bank=sorted({v for col in stack for v in col});mapping={v:i for i,v in enumerate(bank)}
 from blockstates import string
 codes=[[string(int(v)),levels[int(v)]]for v in bank]
 return dict(focus=focus,box=box,maps=sheets,layers=layers,pts=py,stack=[''.join(chr(256+mapping[b])for b in col) for col in stack],bank=codes,low=60,high=hi)
fmt={0:('穿洞行舟','西水阶至桃花洞北溪','向南放船，向西穿洞，出洞转北。第一个南弯临桥，进洞前先把船头摆正。河床按航标所在列测量。'),
1747:('越岭到东湾','洞顶至山坳小亭','水路向西，山路先向北。两线在洞顶上下分开。东湾沿山嘴抵小亭，靠近石级需看清脚下半阶。'),
1748:('庙门下石阶','花神庙南门与放船处','沿轴线出庙后转向西侧。水阶上有可站的长石，放船前先面南，向下看。'),
1662:('清音阁','七井与扮戏楼','地下正中的圆井和四周的六个方井，须从木盖和承重柱的关系看。闭盖后从西到东绕井，再沿梯回到地上。'),
1737:('慎德堂','前卷里的演戏处','看戏和演戏都在殿内。沿西侧走一遍两道出入口，再进明间登足踏，回看西梢。'),
1740:('万方安和','从戏台看西暖阁','台与看戏处隔着水。走北连宇绕到对窗下，比较台口和观戏炕的高低。'),
1741:('乐奏均天','由石隧登阆苑仙音','从台后下到井底，再沿楼梯到二层。三层路线在平面上重叠，用剖面分开看。'),
1742:('庆乐升平','红帷东侧的场口','从五间扮戏房出发，沿廊换到帷幕后，再登北向的台面。前面留空，回程从原来的场口走。'),
1752:('戏园西南','隔墙东边的长房','这一段在戏园边上。图上可辨成排的屋格，东门和下坡踏步按现场空间安排。')}
anchors={
0:[(0,'西水阶离岸','sail1'),(6,'向东','sail6'),(13,'转南过桥','sail13'),(20,'沿岸西折','sail20'),(26,'收桨对正','sail26'),(28,'临近东口','peach-face'),(29,'青石洞内','peach-in'),(31,'西口转北','peach-out'),(34,'贴岸缓行','sail34'),(38,'北溪水阶','peach-roof')],
1747:[(0,'池西','n1747a'),(62,'洞顶石脊','peach-top'),(112,'东麓','peach-roof'),(224,'湾南土脊','peach-ridge'),(336,'东北转弯','peach-bay'),(425,'近亭','peach-stair'),(448,'亭前南阶','peach-east')],
1748:[(0,'南门','n1748a'),(16,'转西','n1748b'),(31,'水阶','sail1')],
1662:[(0,'梯首','n1662b'),(32,'西壁','n1662b'),(48,'西北角','n1662b'),(72,'井室中段','n1662b'),(103,'东侧井盖','n1662a'),(156,'中梯','n1662a'),(187,'回廊','n1662a'),(195,'东侧','n1662a')],
1737:[(0,'炉坑南边','n1737b'),(18,'西梢','n1737a'),(36,'南廊','n1737c'),(51,'进明间','n1737d'),(67,'足踏','n1737a'),(75,'登床','n1737a')],
1740:[(0,'戏台南廊','n1740a'),(42,'西附台','n1740b'),(60,'台上看对窗','n1740c'),(115,'绕水','n1740d'),(186,'观戏炕','n1740a')],
1741:[(0,'扮戏房','n1741a'),(36,'地井','n1741c'),(69,'回梯','n1741d'),(92,'下台','n1741b'),(138,'上楼','n1741d'),(167,'绕至北面','n1741b'),(187,'北栏','n1741b')],
1742:[(0,'西次间','n1742c'),(15,'后台','n1742d'),(30,'红帷东侧','n1742b'),(42,'北口','n1742a')],
1752:[(0,'长房东门','at1596'),(8,'坡脚','n1752a'),(13,'低地','n1752b')]}
def series(k):
 c.check()
 tag,title,deck=fmt[k];items=list(anchors[k])
 if k:
    old=all_walk[k-1];line=lines[k]
    assert line['number']==old['no']and [q[:3]for q in line['pts']]==old['paths'][0]
    pts=[[p[0]+.5,p[1],p[2]+.5,p[3]]for p in line['pts']]
    tips=old['tips'];note=old['note'];length=old['steps'];gs=line['ids'];ends=line['ends']
    cmds=['/function ywalk:go/'+str(k*2-1+q)for q in range(2)]
    assert all(q[3]==None or q[3]>=1.8 for q in pts)and len(pts)==length+1
    if k==1747:assert pts[62][1]==87
 else:
    controls=boat['controls'];pts=[];nodes=[];metres=[0.]
    for u,v in zip(controls,controls[1:]):
        n=math.ceil(math.dist(u,v)/1.7);nodes.append(len(pts))
        for i in range(n):pts.append([round(x+(y-x)*i/n,4) for x,y in zip(u,v)]+[None])
    nodes.append(len(pts));pts.append(controls[-1]+[None])
    for u,v in zip(pts,pts[1:]):metres.append(metres[-1]+math.dist(u[:3],v[:3]))
    length=boat['length'];assert len(nodes)==39 and len(pts)==439 and abs(metres[-1]-length)<.001
    items=[(nodes[i],text,key)for i,text,key in items];gs=[353,274]
    tips=['从庙前水阶面朝南，保持视角放船。沿光点先向东再折向南。洞内向西，出洞后右转。','从北溪水阶面朝东放船，先向右转南。进洞左转向东，出洞后沿岸北行。']
    note='洞身平面和水道走向见样图。净宽三米、高三米半、进深八米见近人记述。船行折线、航标和局部砌石做法为游览推拟。'
    ends=['花神庙西水阶','桃花洞北溪'];cmds=['/function ymy:peach/'+key for key in ['south','north']]
 assert items[0][0]==0 and items[-1][0]==len(pts)-1
 for i,name,key in items:
    if key not in images:images[key]=picture(key)
 core=local(k,pts)
 if not k:core['metres']=[round(z,3)for z in metres]
 stops=[]
 for g in sorted(set(gs+[lenses[key]['near']for _,_,key in items])):
    obj=V[g-1];stops.append([g,obj['name'],obj['note'],obj['place'][:3],obj['basis']])
 print(k,len(pts),core['box'],len(core['bank']),len(core['layers']),flush=True)
 return dict(**core,snaps=stage(k),k=k,tag=tag,title=title,deck=deck,tips=tips,note=note,cmds=cmds,ends=ends,marks=items,length=length,sites=stops)
docs=[]
for title,mode,group in [('桃花洞水陆两程','water',[0,1748,1747]),('三园戏台看台前后台','stage',[1662,1737,1740,1741,1742,1752])]:
 images={};data=[series(k)for k in group]
 matter=dict(title=title,mode=mode,routes=data,pics=images,palette=swatch,sha=meta['zip'])
 if 'test' in sys.argv:continue
 web=(root/'web/paths65.html').read_text('utf-8')
 assert web.count('__WALK__')==1
 web=web.replace('__HEADING__',title).replace('__WALK__',json.dumps(matter,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'))
 dest=sub/(title+'.html');c.check()
 dest.write_text(web,encoding='utf-8',newline='\n')
 docs.append(dict(file=dest.name,sha=sha(dest),keys=sorted(images),lines={k:dict(n=len(v['pts']),height=[min(z[1]for z in v['pts']),max(z[1]for z in v['pts'])],marks=v['marks'],cmds=v['cmds'])for k,v in zip(group,data)}))
 print('PASS',title,dest.stat().st_size,sha(dest))
if 'test'not in sys.argv:write(sub/'水陆和戏台图页.json',dict(source=meta['zip'],pages=docs))
