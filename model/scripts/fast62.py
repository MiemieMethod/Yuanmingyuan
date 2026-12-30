"""按图示地段取出四组图像，先显示五孔闸和万花阵。计数和版本共用总图册。"""
from pathlib import Path
import json,hashlib,os,shutil,re,sys
root=Path(__file__).resolve().parents[1];tmp=root/'tmp';prefix='前湖石岸与长春园环路'
d=tmp/'audit72'/prefix
cal=root/'output'/('第六十二轮'+prefix)/'校核资料'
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
html=src.read_text('utf8')
pre='<script id="json" type="application/json">'
a,r=html.split(pre,1)
data,b=r.split('</script>',1)
del r,html
book=json.loads(data);del data
assert len(book['cards'])==344 and '/ 344' in a and ',dpmLinks={};'not in b and 'Y001.1.1916' in b
quick='夹道与闸桥速览'
p=d/(quick+'.html')
chosen=set('q-portal q-wall q-bridge62 q-bridgeE q-gateWall q-culvertW q-culvertE q-pondG q-thirteen0 q-bar1 q-screen2 q-jing0'.split())
cards=[c for c in book['cards']if c['ch']<2 or c['key']in chosen or c['ch']==13 and c['key'].startswith(('red-','ab-'))]
assert len(cards)==60 and cards[0]['key']=='ab-land' and max(c['ch']for c in cards)==13
for c in cards:
 if c['ch']==13:c['ch']=3
book['cards']=cards
book['titles']=book['titles'][:3]+[book['titles'][13]]
refset={k for t in cards for k in t['refs']}
book['refs']={k:v for k,v in book['refs'].items() if k in refset}
book['wet']=[]
a=a.replace('/ 344','/ 60').replace('>'+prefix+'<','>'+quick+'<').replace('>圆明园三园　·　同机位对读<','>圆明园三园　·　六十景<').replace('<a href="夹道与闸桥速览.html">速览 ↗</a>',f'<a id="toBook" href="{prefix}.html">全册 ↗</a>').replace(prefix+' · 圆明园三园',quick+' · 圆明园三园')
b=b.replace("+' · "+prefix+"';","+' · "+quick+"';").replace(" id('crossingTip').hidden="," id('toBook').href='"+prefix+".html#'+t.key;\\n id('crossingTip').hidden=".replace('\\n','\n'))
assert "id('toBook')"in b and 'id="toBook"'in a
install(p,(a+pre+json.dumps(book,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')+'</script>'+b).encode('utf8'))
print('PASS 60 panels',len(refset),p.stat().st_size,sha(p),'full',sha(src))
