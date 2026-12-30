"""两版成品存档同机位图册。原图按文件页取图，只截相关局部。"""
import os,json,pymupdf as fitz,sys,base64,hashlib,csv
from pathlib import Path
from collections import Counter
from PIL import Image
import numpy as np
from functools import lru_cache
from stage import CACHE
root=Path(__file__).resolve().parents[1]
tmp=root/'tmp'
assert CACHE==tmp/'stage70'
q=tmp/'audit70'
sub=q/'园外石路与临水码头'
read=lambda p:json.loads(p.read_bytes())
sha=lambda b:hashlib.sha256(b).hexdigest()
def embed(m,b):return 'data:image/'+m+';base64,'+base64.b64encode(b).decode('ascii')
def guard():assert not (root/'PAUSE').exists() and not Path('./PAUSE').exists()
source=root/'data/relief60'
s=read(source/'river-notes60.json');cams=read(source/'river-cameras60.json')
draft='draft'in sys.argv
water=read(sub/'两版水位校验.json') if not draft else {}
reg=read(q/'register.json');walk=read(q/'walk-all.json')
archive={int(r[0]):r for r in csv.reader((root/'atlas/卷册校验.csv').open(encoding='utf-8-sig'))if r[0].isdigit()}
@lru_cache(None)
def openbook(i):
    r=archive[i]
    path=Path('references').resolve()/r[2]
    with path.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==r[4]
    return fitz.open(path)
def figures():
    index={}
    for key,(src,page,width,rect,what,why)in s['labels'].items():
        guard()
        if src>=589:
            from io import BytesIO
            dpm=read(source/'dpm58.json')['items'][str(src)]
            assert 0<page==dpm['fig']
            path=Path('references').resolve()/dpm['file']
            assert path.resolve()==path and dpm['sha256']==archive[src][4] and path.samefile(Path('references').resolve()/archive[src][2])
            with path.open('rb')as b:assert hashlib.file_digest(b,'sha256').hexdigest()==dpm['sha256']
            with Image.open(path)as photo:
                photo.load()
                x,z,u,v=rect
                assert 0<=x<u<=1 and 0<=z<v<=1
                clip=tuple(round(s*r)for s,r in zip(rect,photo.size*2))
                with photo.crop(clip).convert('RGB')as im:
                    if src==589:im=im.transpose(Image.Transpose.ROTATE_90)
                    im.thumbnail((width,width*2),Image.Resampling.LANCZOS)
                    stream=BytesIO();im.save(stream,'JPEG',quality=95,subsampling=0)
                    img=stream.getvalue()
                    index[key]=dict(src=src,page=page,dpm=dpm['source'],ccw=src==589,title=what,hint=why,rect=rect,sha=sha(img),archive=archive[src][4],file=path.name,W=im.width,H=im.height)
            if draft:(tmp/'field70'/('illustration-'+key+'.jpg')).write_bytes(img)
            index[key]['image']=embed('jpeg',img)
            print(key,src,page,len(img))
            continue
        p=openbook(src)[page-1];f=p.rect
        r=fitz.Rect(*(a*b for a,b in zip(rect,[f.width,f.height]*2)))
        out=p.get_pixmap(clip=r,matrix=fitz.Matrix(min(width/r.width,1740/r.height),min(width/r.width,1740/r.height)),alpha=False)
        img=out.tobytes('jpeg',jpg_quality=95)
        index[key]=dict(src=src,page=page,title=what,hint=why,rect=rect,sha=sha(img),archive=archive[src][4],file=Path(archive[src][2]).name,W=out.width,H=out.height)
        print(key,src,page,out.width,out.height,len(img))
        if 'draft' in sys.argv:
            target_dir=tmp/'field70'
            (target_dir/('illustration-'+key+'.jpg')).write_bytes(img)
        index[key]['image']=embed('jpeg',img)
    return index
seals=[] if draft else [read(sub/f'机位{n}.json')for n in (59,60)]
def convert():
    refs=figures()
    if 'draft' in sys.argv:return
    cards=[];places=[]
    assert len(s['cards'])==len(cams)==208 and {t[0]for t in s['cards']}==set(cams)
    for k,ch,title,note,clue,labels,i,p in s['cards']:
        guard();r=walk[i-1];g=reg[p-1]
        assert r['no']==i and g['id']==p and g.get('place')
        imgs=[];frames=[]
        for j,v in enumerate((69,70)):
            stamp=seals[j][k]
            assert stamp['camera']==cams[k] and stamp['zip']==water['archives'][j]
            path=sub/f'帧/{k}-{v}.webp'
            with Image.open(path)as im:
                assert im.size==(1600,900)
                frames.append(np.asarray(im.convert('RGB'),dtype=np.int16))
            b=path.read_bytes()
            assert stamp['sha256']==sha(b)
            imgs.append(embed('webp',b))
        diff=np.max(np.abs(frames[0]-frames[1]),axis=-1)
        cnt=int((diff>19).sum())
        if cnt<5001:print('同景或远景小处',k,cnt)
        assert all(n in refs for n in labels.split())
        row=dict(key=k,ch=ch,title=title,text=note,basis=clue,refs=labels.split(),line=i,near=p,name=g['name'],stand=g['place'][:3],camera=cams[k],route=r['name'],steps=r['steps'],delta=cnt)
        sx,sy,sz=g['place'][:3]
        dist,step,spot=min((((x-sx)**2+(z-sz)**2)**0.5,j,[x,y,z]) for j,(x,y,z) in enumerate(r['paths'][0]))
        row.update(offset=round(dist,1),closest=step,closestXYZ=spot)
        places.append(row)
        cards.append(dict(**row,images=imgs))
    assert set(refs)=={k for c in cards for k in c['refs']}
    assert all(c['refs'] and c['basis'] and c['text'] for c in cards)
    assert set(t[1] for t in s['cards'])==set(range(len(s['titles'])))
    changed=sum(t['delta']>5000 for t in places)
    assert changed>=100,changed
    print('两版比较，色道差超过十九的点多于五千的机位数',changed)
    report=dict(version=[59,60],source=water['archives'],images=416,lenses=places,proofs={k:{a:b for a,b in q.items() if a!='image'}for k,q in refs.items()})
    (sub/'图证位置.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
    data=dict(titles=s['titles'],cards=cards,refs=refs,wet=water['spans'])
    page=(root/'web/riverfolio60.html').read_text('utf8')
    assert page.count('__BOOK__')==1
    page=page.replace('__BOOK__',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'))
    assert page.count('data:image/webp;base64,')==416 and page.count('data:image/jpeg;base64,')==len(refs)
    target=sub/'园外石路与临水码头.html'
    guard();target.write_text(page,'utf8',newline='\n')
    print('PASS double view',len(cards),len(refs),len({v['line']for v in cards}),target.stat().st_size,sha(target.read_bytes()))
if __name__=='__main__':convert()
