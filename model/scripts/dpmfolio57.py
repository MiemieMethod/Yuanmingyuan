"""重建清宫图档对读页。永久 Y 号取用户提供清册，资料不出本机。"""
from pathlib import Path
from PIL import Image,ImageOps
from sources import SRC
import hashlib,base64,io,json,shutil,csv,os
from urllib.parse import urlsplit
Image.MAX_IMAGE_PIXELS=None
root=Path(__file__).resolve().parents[1]
data=root/'data'/'relief60'
cfg=json.loads((data/'dpm57.json').read_bytes())
base=SRC/'故宫博物院公开资料·三园'
ver=cfg['version']
work=root/'tmp'
audit=work/f'audit{ver+10}'
guide=work/f'guide{ver+10}'
folder=audit/'含晖马道与曲院西堤'
read=lambda p:json.loads(p.read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,o):
    p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
cat=data/'dpm57-sources.json'
cl=read(cat)
records=cl['record']
assert cl['catalog']==sha(base/'资料目录.csv') or cl['catalog']==sha(base/'SHA256.txt'),cl['catalog']
V=read(audit/'register.json')
routes=read(audit/'walk-all.json')
lens={q['key']:q for q in read(folder/'图证位置.json')['lenses']}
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
        photos.append(dict(n=i['no'],label=i['ref'],href=uri(p),sha=i['sha'],same=i['same'],size=i['size']))
    db[k]=dict(name=r['name'],source=r['ref'],text=uri(ph),cat=r['sector'],note=note,tip=meta['文字类型'],photos=photos,hash=r['sha'])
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
    if s:assert r==lens[s]['line'],(r,s)
    if r:assert routes[r-1]['steps']>0
    thumb=s or str(g)
    if thumb not in cache:cache[thumb]='data:image/webp;base64,'+base64.b64encode(f.read_bytes()).decode('ascii')
    mark=f'{k}.{n}.{g}';assert not any(v['hash']==mark for v in out)
    out.append(dict(key=token,y=k,n=n,g=g,title=title,name=name,see=see,how=how,
      cat='西洋楼' if y==14 else '河道与墙门' if i<15 else '宫院与居所',
      route=r,line=routes[r-1]['name'] if r else '',hash=mark,view=thumb,
      rect=loc,size=im.size,detail=s,place=v['place'],setting=v.get('note',''),
      face=sha(f),source=h['sha'],pic=embed(frame,1720 if y==14 or not crop else 1540,92)))
    frame.close()
    if i%6==0:print('plate',i,k,n,g,flush=True)
im.close()
assert len(out)==46
doc=(root/'web'/'故宫图档对读.html').read_text(encoding='utf8')
args=json.dumps(dict(db=db,sheets=out,model=cache,overview=thumbs),ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
assert doc.count('__VOLUME__')==1
page=folder/'故宫图档对读.html'
page.write_text(doc.replace('__VOLUME__',args),encoding='utf8')
shutil.copyfile(cat,folder/'故宫图档清册.json')
dump(folder/'故宫对读索引.json',dict(version=ver,catalog=sha(cat),html=sha(page),orientation='Y001 逆时针 90° 后量框，其他按原图。裁框从左上角起算，右下界不含。',plates=[{k:j for k,j in a.items()if k!='pic'}for a in out]))
print('PASS DPM',len(db),copies,len(unique),len(out),page.stat().st_size,sha(page))
