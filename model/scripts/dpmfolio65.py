"""重建清宫图档对读页。永久 Y 号取用户提供清册，资料不出本机。"""
from pathlib import Path
from PIL import Image,ImageOps
from sources import SRC
import hashlib,base64,io,json,shutil,csv,os
from urllib.parse import urlsplit
Image.MAX_IMAGE_PIXELS=None
root=Path(__file__).resolve().parents[1]
data=root/'data'/'relief60'
cfg=json.loads((data/'dpm-more65.json').read_bytes())
base=SRC/'故宫博物院公开资料·三园'
ver=cfg['version']
work=root/'tmp'
audit=work/f'audit{ver+10}'
guide=work/f'guide{ver+10}'
folder=audit/'六处接岸与湖上行舟'
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,o):
    p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
cat=data/'dpm57-sources.json'
cl=read(cat)
records=cl['record']
assert cl['catalog']==sha(base/'资料目录.csv') or cl['catalog']==sha(base/'SHA256.txt'),cl['catalog']
catalog={int(k):v for k,v in read(data/'dpm58.json')['items'].items()}
assert set(catalog)==set(range(589,898))
lookup={(v['source'],v['fig']):i for i,v in catalog.items()}
assert len(lookup)==309
V=read(audit/'register.json')
back={}
for a in V:
    for no,p,note in a['refs']:
        if no in catalog:
            assert p==0
            back.setdefault(no,[]).append([a['id'],a['name'],note,bool(a.get('place'))])
def ident(k,n,h):
    no=lookup[(k,n)]
    assert catalog[no]['sha256']==h
    return dict(no=no,uses=back.get(no,[]))
routes=read(audit/'walk-all.json')
lens={v[0]:dict(line=v[-2],near=v[-1])for v in read(data/'river-notes65.json')['cards']}
src={}
def guard():
    if (root/'PAUSE').exists()or Path('./PAUSE').exists():raise InterruptedError
def pth(s,h):
    p=base/s
    assert p.resolve()==p and p.is_relative_to(base)and p.is_file()
    if p not in src:
        assert sha(p)==h,p
        src[p]=h
    return p
def uri(p):return p.as_uri()
with (base/'资料目录.csv').open(encoding='utf-8-sig')as stream:
    info={o['编号']:o for o in csv.DictReader(stream)}
assert len(records)==len(info)==104
copies=0;unique=set();db={}
for k,r in records.items():
    guard();meta=info[k]
    ph=pth(r['record'],r['sha'])
    assert meta['题名及文物号']==r['name'] and meta['来源']==r['ref']and meta['相对路径']==r['record']
    assert urlsplit(r['ref']).scheme in ('http','https')
    stat=ph.read_text('utf-8-sig').split('图像来源')[0]
    note=meta['整理说明']
    photos=[]
    for i in r['photos']:
        p=pth(i['file'],i['sha'])
        unique.add(i['sha']);copies+=1
        photos.append(dict(**ident(k,i['no'],i['sha']),n=i['no'],label=i['ref'],href=uri(p),sha=i['sha'],same=i['same'],size=i['size']))
    db[k]=dict(**ident(k,0,r['sha']),name=r['name'],source=r['ref'],text=uri(ph),cat=r['sector'],note=note,tip=meta['文字类型'],photos=photos,hash=r['sha'])
assert copies==cl['photos']==205 and len(unique)==cl['distinct']==203 and sum(not r['photos']for r in db.values())==31
def embed(im,m,q=89):
    b=io.BytesIO()
    if im.mode not in ('L','RGB'):im=im.convert('RGB')
    im.thumbnail((m,m),Image.Resampling.LANCZOS)
    im.save(b,'WEBP',quality=q,method=4)
    return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode('ascii')
out=[];cache={};thumbs={};prev=None
for i,(y,n,crop,g,s,r,label,see,how) in enumerate(cfg['plates']):
    guard();k='Y%03d'%y
    assert db[k]['photos'][n-1]['n']==n
    h=records[k]['photos'][n-1];pic=pth(h['file'],h['sha'])
    if prev!=(y,n):
        if prev:im.close()
        im=Image.open(pic)
        assert list(im.size)==h['size']
        if y==1:im=im.transpose(Image.Transpose.ROTATE_90)
        prev=(y,n)
    w,t=im.size
    loc=crop or [0,0,w,t]
    x,z,X,Z=loc;assert 0<=x<X<=w and 0<=z<Z<=t,(k,loc)
    token=f'{k}.{n}';title=label or h['ref'].split('·')[-1]
    if crop and token not in thumbs:thumbs[token]=embed(im.copy(),460)
    frame=im.crop(loc)
    v=V[g-1];name=v['name']
    assert v['id']==g and v.get('place'),(i,v)
    f=folder/f'帧/{s}-{ver+10}.webp' if s else guide/f'地物/{g:04}.webp'
    if s:
        assert r==lens[s]['line'] and lens[s]['near']==g,(r,s)
        assert sha(f)==read(folder/'机位65.json')[s]['sha256']
    if r:assert routes[r-1]['steps']>0
    thumb=s or str(g)
    if thumb not in cache:cache[thumb]='data:image/webp;base64,'+base64.b64encode(f.read_bytes()).decode('ascii')
    mark=f'{k}.{n}.{g}';assert not any(v['hash']==mark for v in out)
    out.append(dict(number=lookup[(k,n)],key=token,y=k,n=n,g=g,title=title,name=name,see=see,how=how,
      cat=('西洋楼' if y==14 else '宫院与居所' if g in (1984,1988,1986,1174,130,1152,137) else '山地与叠石' if g in (1420,1990) else '旧景与器款' if y in (19,20,22) else '河道与墙门') if i<32 else ('戏台与后台' if g in (687,970,248,297,1005) else '西洋楼' if g in (1956,1958,1977,1978) else '山地与叠石' if g in (1606,1963,1964,1966,1969) else '宫院与居所' if g in (1965,1968,1971,1973,1976) else '河道与墙门') if i<64 else ('河道与墙门' if g in (1954,1920,1921,1923,1924,1931,1932,1933,1935,1936,1937,1940,156,1916,1877,1881,1902,1909,1904,1912,1876,1886,1887,1889,1894,1895,1899,1905,1907,1914,1602) else '山地与叠石' if g in (1919,1927,1928,1879,1885,1888,1890,1893,1896,1897,1908) else '宫院与居所')if i<141 else '西洋楼' if y==14 or g in (1874,1859,1828,1829)else '宫院与居所' if g in (1826,1830,1835,1836,1837,1841,1842,1845,1846,1847,1848,1851,1852,1853,1856,1860,1864,1866)else '河道与墙门' if i<208 or y==7 or (y==1 and g!=457) else '书楼与刻帖' if y in (31,32,34,36,57) else '旧景与器款' if y>=22 else '宫院与居所',
      route=r,line=routes[r-1]['name'] if r else '',hash=mark,view=thumb,
      rect=loc,size=im.size,detail=s,place=v['place'],setting=v.get('note',''),
      face=sha(f),source=h['sha'],pic=embed(frame,1720 if y==14 or not crop else 1540,92)))
    frame.close()
    if i%6==0:print('plate',i,k,n,g,flush=True)
im.close()
assert len(out)==315 and sum(len(q['photos'])+1 for q in db.values())==309
doc=(root/'web'/'故宫图档对读65.html').read_text(encoding='utf8')
args=json.dumps(dict(db=db,sheets=out,model=cache,overview=thumbs),ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
assert doc.count('__VOLUME__')==1
page=folder/'故宫图档对读.html'
page.write_text(doc.replace('__VOLUME__',args),encoding='utf8')
shutil.copyfile(cat,folder/'故宫图档清册.json')
dump(folder/'故宫对读索引.json',dict(version=ver,register=len(back),links=sum(len(a)for a in back.values()),recordMap=sha(data/'dpm58.json'),catalog=sha(cat),html=sha(page),orientation='Y001 逆时针 90° 后量框，其他按原图。裁框从左上角起算，右下界不含。',plates=[{k:j for k,j in a.items()if k!='pic'}for a in out]))
print('PASS DPM',len(db),copies,len(unique),len(out),page.stat().st_size,sha(page))
