"""按图示地段取出首三章，入口只读首三十二对图像。计数和版本共用总图册。"""
from pathlib import Path
import json,hashlib,os,shutil,re,sys
root=Path(__file__).resolve().parents[1];tmp=root/'tmp';prefix='西洋楼夹道与园外水陆'
d=tmp/'audit71'/prefix
cal=root/'output'/('第六十一轮'+prefix)/'校核资料'
def guard():
 assert not (root/'PAUSE').exists() and not Path('./PAUSE').exists()
guard()
def rd(p):return json.loads(p.read_bytes())
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def install(q,b):
 guard()
 if q.is_file() and q.stat().st_size==len(b) and q.read_bytes()==b:return
 if q.exists():assert q.samefile(q.resolve())and q.is_file() and q.name in ('夹道与闸桥速览.html',prefix+'.html')
 z=q.with_suffix('.quick.tmp')
 with z.open('xb')as f:f.write(b)
 os.replace(z,q)
 assert sha(q)==hashlib.sha256(b).hexdigest()
src=d/(prefix+'.html');folder=root/'web'
pages=(folder/'riverfolio61.html').read_text('utf8')
a,b=pages.split('__BOOK__')
raw=src.read_bytes()
data=raw[raw.index(b'<script id="json" type="application/json">')+len(b'<script id="json" type="application/json">'):].split(b'</script>',1)[0]
book=json.loads(data)
assert len(book['cards'])==388
db=rd(d/'故宫对读索引.json')['plates']
pl={x['g']:x['hash']for x in db}
keys={x['detail']:x['hash']for x in db if x['detail']}
cuts={str(h['near']):pl[h['near']]for h in book['cards']if h['near'] in pl}
new={('g'+x):v for x,v in cuts.items()}
new.update(keys)
# 只对确实列入六段复读的水线开放就近链接。
a=a.replace('"red-lock":4,"ab-pond":4,','');b=b.replace('"red-lock":4,"ab-pond":4,','')
ov=json.dumps(new,ensure_ascii=False)
b=b.replace('function select(n,historyMode=true){','Object.assign(dpmLinks,'+ov+');\nfunction select(n,historyMode=true){')
b=b.replace(" id('quay').hidden=", """ const timing=id('crossingTip');timing.hidden=!['ab-land','red-gate','ab-axis','red-west','ab-bank','red-shore','red-south','red-gap','red-split','ab-turnout','red-stone','red-both','ab-under','ab-reach'].includes(t.key);
 id('quay').hidden=""")
a=a.replace('</style>', """#title{text-wrap:balance}#crossingTip{text-align:left;line-height:1.85}#crossingTip code,#crossingTip a{white-space:nowrap}#crossingTip code{color:#164a3f;font-size:.95em}</style>""")
a=a.replace('<p id="quay"',"""<p id="crossingTip" class="locationTip" hidden>在第 61 版聊天栏输入 <code>/function ymy:westline</code>，选择「北岸接路」。<a href="三园水陆通行图.html#1365-424">查看第 424 步 ↗</a></p><p id="quay" """)
# 大版本本身还保留长册的甲乙图像和全量证据。
b=b.replace("byKey();slide(450);","byKey();slide(index===0?172:450);")
a=a.replace('<a href="../导览/三园寻路图.html">','<a href="夹道与闸桥速览.html">速览 ↗</a><a href="../导览/三园寻路图.html">')
install(src,a.encode('utf8')+data+b.encode('utf8'))
quick='夹道与闸桥速览'
p=d/(quick+'.html')
book['titles']=book['titles'][:3];book['cards']=[c for c in book['cards']if c['ch']<3]
assert len(book['cards'])==32 and book['cards'][0]['key']=='ab-land'
refset={k for t in book['cards']for k in t['refs']};book['refs']={k:v for k,v in book['refs'].items() if k in refset}
book['wet']=[]
a=a.replace('/ 388','/ 32').replace('>西洋楼夹道与园外水陆<','>夹道与闸桥速览<').replace('>圆明园三园　·　同机位对读<','>三园　·　三十二景<').replace('<a href="夹道与闸桥速览.html">速览 ↗</a>',f'<a href="{prefix}.html">全册 ↗</a>').replace('西洋楼夹道与园外水陆 · 圆明园三园','夹道与闸桥速览 · 圆明园三园')
b=b.replace("byKey();slide(450);","byKey();slide(index===0?172:450);")
b=b.replace("+' · 西洋楼夹道与园外水陆';","+' · 夹道与闸桥速览';")
install(p,(a+json.dumps(book,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')+b).encode('utf8'))
print('PASS 32 panels',len(refset),p.stat().st_size,sha(p),'full',sha(src))
if 'place' in sys.argv:
 for f in d.iterdir():
    guard();assert f.resolve()==f
    if f.suffix not in ('.csv','.html','.json','.md','.png'):continue
    dst=cal/(prefix if f.suffix!='.html' or f.name=='河床与水下构件.html'else '')/f.name
    dst.parent.mkdir(exist_ok=True)
    assert dst.resolve()==dst and dst.is_relative_to(cal)
    if not dst.exists():os.link(f,dst)
    elif sha(f)!=sha(dst):
       assert f.name in (quick+'.html',prefix+'.html','故宫图档对读.html','故宫对读索引.json','三园水陆通行图.html','六段过墙水路.html','墙线与山势.html')
       y=dst.with_suffix('.latest.tmp');os.link(f,y);os.replace(y,dst)
    assert dst.is_file()and sha(dst)==sha(f)
 print('PASS placed',p.name)
