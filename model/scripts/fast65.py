"""按图示地段取出五组图像，先显示西垣过水和五孔闸。计数和版本共用总图册。"""
from pathlib import Path
import json,hashlib,os,shutil,re,sys
root=Path(__file__).resolve().parents[1];tmp=root/'tmp';prefix='六处接岸与湖上行舟'
d=tmp/'audit75'/prefix
cal=root/'output'/('第六十五轮'+prefix)/'校核资料'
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
pre='<script id="json" type="application/json">'
import mmap
# 取出首尾模板，按所需机位读取图像，避免在内存中同时解开全册
with src.open('rb')as fh:
    with mmap.mmap(fh.fileno(),0,access=mmap.ACCESS_READ)as v:
        lo=v.find(pre.encode());hi=v.find(b'</script>',lo)
        assert 0<lo<hi
        a=v[:lo].decode();b=v[hi+9:].decode()
        assert '/ 480'in a and ',dpmLinks={};'not in b and 'Y001.1.1954'in b
        start=v.find(b'"cards":[',lo)+9
        stop=v.find(b'],"refs":{',start)
        idx=[m.start() for m in re.compile(b'\\{"key":"[^"]+","ch":[0-9]+,"title"').finditer(v,start,stop)]
        assert len(idx)==480 and idx[0]==start
        volume=rd(root/'data/relief60/river-notes65.json')
        chapterIds=[0,15,13,2,21]
        chosen=set('red-han1 red-han2 red-fang red-house red-song red-room s78a s78b add-wind add-wind-door s67a s67b s47a s05a link-down link-temple q-portal q-wall q-bridge62 q-bridgeE q-gateWall q-culvertW q-culvertE q-pondG q-thirteen0 q-bar1 q-screen2 q-jing0'.split())
        cards=[]
        for ii,x in enumerate(idx):
            key,ch,*rest=volume['cards'][ii]
            if ch not in (0,15,21) and key not in chosen:continue
            li=idx[ii+1]-1 if ii<479 else stop
            t=json.loads(v[x:li])
            assert t['key']==key and t['ch']==ch
            group=ch if ch in (0,15,21) else 2 if key.startswith('q-')else 13
            t['ch']=chapterIds.index(group);cards.append(t)
        cards.sort(key=lambda item:item['ch'])
        assert set(t['key']for t in cards)>=chosen and len(cards)==110 and cards[0]['key']=='span-two'
        refset={k for t in cards for k in t['refs']}
        rs=stop+len(b'],"refs":{');re1=v.find(b'},"wet":',rs)
        assert rs<re1<hi
        m=json.loads(b'{'+v[rs:re1]+b'}')
        assert len(m)==len(volume['labels']) and refset<=set(m)
for item in m.values():
 if 'sameAs'in item:
    dup=m[item.pop('sameAs')];assert dup['sha']==item['sha'];item['image']=dup['image']
book=dict(titles=['明春门与两垣过水','横河南岸的他他房','松风萝月与穿墙水路','园外路口和长春园环路','夹道、闸口与复墙'],cards=cards,refs={k:d for k,d in m.items()if k in refset},wet=[])
quick='夹道与闸桥速览'
p=d/(quick+'.html')
a=a.replace('<a href="夹道与闸桥速览.html">看两侧过河 ↗</a>','<a href="夹道三路连走.html">看三条路怎样贯通 ↗</a>')
b=b.replace("cards.findIndex(t=>t.key==='berth-aisle')","0").replace('t.ch===15','t.ch===1')
a=a.replace('/ 480','/ 110').replace('>'+prefix+'<','>'+quick+'<').replace('>圆明园三园　·　同机位对读<','>圆明园三园　·　一百一十景<').replace('<a href="夹道与闸桥速览.html">速览 ↗</a>',f'<a id="toBook" href="{prefix}.html">全册 ↗</a>').replace(prefix+' · 圆明园三园',quick+' · 圆明园三园')
b=b.replace("+' · "+prefix+"';","+' · "+quick+"';").replace(" id('crossingTip').hidden="," id('toBook').href='"+prefix+".html#'+t.key;\\n id('crossingTip').hidden=".replace('\\n','\n'))
assert "id('toBook')"in b and 'id="toBook"'in a
install(p,(a+pre+json.dumps(book,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')+'</script>'+b).encode('utf8'))
print('PASS 110 panels',len(refset),p.stat().st_size,sha(p),'full',sha(src))
