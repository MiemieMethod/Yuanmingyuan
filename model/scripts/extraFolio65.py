"""两版成品存档同机位图册。原图按文件页取图，按相关局部或整幅图选取。"""
import os,json,pymupdf as fitz,sys,base64,hashlib,csv
from pathlib import Path
from collections import Counter
from PIL import Image
import numpy as np
from functools import lru_cache
from stage import CACHE
root=Path(__file__).resolve().parents[1]
tmp=root/'tmp'
assert CACHE==tmp/'stage75'
q=tmp/'audit75'
sub=q/'六处接岸与湖上行舟'
read=lambda p:json.loads(p.read_bytes())
sha=lambda b:hashlib.sha256(b).hexdigest()
def embed(m,b):return 'data:image/'+m+';base64,'+base64.b64encode(b).decode('ascii')
def guard():assert not (root/'PAUSE').exists() and not Path('./PAUSE').exists()
source=root/'data/relief60'
s=read(source/'river-notes63.json');cams=read(source/'river-cameras63.json')
main=read(source/'river-cameras64.json')
cams={k:v for k,v in cams.items()if k not in main};pool=tmp/'field75/回访'
s['cards']=[v for v in s['cards']if v[0] in cams]
used=sorted(set(x[1]for x in s['cards']));s['titles']=[s['titles'][i]for i in used]
seen=set()
registry=read(q/'register.json')
for v in s['cards']:
    v[1]=used.index(v[1]);seen.update(v[5].split())
    g=registry[v[-1]-1];assert g['place']
    if g['note'] and g['note']!=read(tmp/'audit73/register.json')[v[-1]-1]['note']:v[3]=g['note']
s['labels']={k:v for k,v in s['labels'].items()if k in seen}
assert len(cams)==256 and len(seen)==188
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
Image.MAX_IMAGE_PIXELS=450000000
from io import BytesIO
def figures():
    index={}
    for key,(src,page,width,rect,what,why,*aux)in s['labels'].items():
        guard()
        if src<589 and (page==0 or aux):
            if not page:
                path=Path('references').resolve()/archive[src][2]
                assert path.suffix.lower() in ('.jpg','.jpeg')
                with path.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==archive[src][4]
                im=Image.open(path)
                native=list(im.size)
                im.draft('RGB',(max(width,int(width/(rect[2]-rect[0]))),1100))
                xref=None
            else:
                doc=openbook(src)
                pg=doc[page-1];w,h=aux[0]
                refs=[i[0]for i in pg.get_images()if list(i[2:4])==[w,h]]
                if len(refs)==1:
                    xref=refs[0]
                    raw=doc.extract_image(xref)
                    im=Image.open(BytesIO(raw['image']));native=list(im.size)
                else:
                    print('按整页对读',key,src,page,len(refs))
                    xref=None;rect=[0,0,1,1];norm=min(width/pg.rect.width,1740/pg.rect.height)
                    im=Image.open(BytesIO(pg.get_pixmap(matrix=fitz.Matrix(norm,norm),alpha=False).tobytes('png')));native=list(im.size)
            with im as photo:
                clip=tuple(round(s*r)for s,r in zip(rect,photo.size*2))
                assert 0<=clip[0]<clip[2]<=photo.width and 0<=clip[1]<clip[3]<=photo.height
                with photo.crop(clip).convert('RGB')as out:
                    out.thumbnail((width,1740),Image.Resampling.LANCZOS)
                    stream=BytesIO();out.save(stream,'JPEG',quality=95,subsampling=0)
                    img=stream.getvalue()
                    index[key]=dict(src=src,page=page,xref=xref,native=native,title=what,hint=why,rect=rect,sha=sha(img),archive=archive[src][4],file=Path(archive[src][2]).name,W=out.width,H=out.height)
            if draft:(tmp/'field75'/('illustration-'+key+'.jpg')).write_bytes(img)
            index[key]['image']=embed('jpeg',img)
            print(key,src,page,len(img))
            continue
        if src>=589:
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
            if draft:(tmp/'field75'/('illustration-'+key+'.jpg')).write_bytes(img)
            index[key]['image']=embed('jpeg',img)
            print(key,src,page,len(img))
            continue
        assert page>=1
        p=openbook(src)[page-1];f=p.rect
        r=fitz.Rect(*(a*b for a,b in zip(rect,[f.width,f.height]*2)))
        out=p.get_pixmap(clip=r,matrix=fitz.Matrix(min(width/r.width,1740/r.height),min(width/r.width,1740/r.height)),alpha=False)
        img=out.tobytes('jpeg',jpg_quality=95)
        index[key]=dict(src=src,page=page,title=what,hint=why,rect=rect,sha=sha(img),archive=archive[src][4],file=Path(archive[src][2]).name,W=out.width,H=out.height)
        print(key,src,page,out.width,out.height,len(img))
        if 'draft' in sys.argv:
            target_dir=tmp/'field75'
            (target_dir/('illustration-'+key+'.jpg')).write_bytes(img)
        index[key]['image']=embed('jpeg',img)
    return index
seals=[] if draft else [read((tmp/"field74/旧线"if n==64 else pool)/f'机位{n}.json')for n in (64,65)]
def convert():
    refs=figures()
    if 'draft' in sys.argv:return
    cards=[];places=[]
    assert len(s['cards'])==len(cams)==256 and {t[0]for t in s['cards']}==set(cams)
    for k,ch,title,note,clue,labels,i,p in s['cards']:
        guard();r=walk[i-1];g=reg[p-1]
        assert r['no']==i and g['id']==p and g.get('place')
        imgs=[];frames=[]
        for j,v in enumerate((74,75)):
            stamp=seals[j][k]
            assert stamp['camera']==cams[k] and stamp['zip']==water['archives'][j]
            path=(tmp/'field74/旧线'if v==74 else pool)/f'{k}-{v}.webp'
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
    assert all(k[0]in cams for k in s['cards']) and len(places)==256
    print('两版比较，色道差超过十九的点多于五千的机位数',changed)
    report=dict(version=[64,65],source=water['archives'],images=512,lenses=places,proofs={k:{a:b for a,b in q.items() if a!='image'}for k,q in refs.items()})
    (sub/'回访位置.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
    data=dict(titles=s['titles'],cards=cards,refs=refs,wet=water['spans'])
    page=(root/'web/extraFolio65.html').read_text('utf8')
    assert page.count('__BOOK__')==1
    if (sub/'故宫对读索引.json').is_file():
        index=read(sub/'故宫对读索引.json')['plates']
        links={'g'+str(k['g']):k['hash'] for k in index}
        links.update({k['detail']:k['hash'] for k in index if k['detail']})
        page=page.replace(',dpmLinks={};',',dpmLinks='+json.dumps(links)+';')
    page=page.replace('__BOOK__',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'))
    assert page.count('data:image/webp;base64,')==512 and page.count('data:image/jpeg;base64,')==len(refs)
    target=sub/'园路回访.html'
    guard();target.write_text(page,'utf8',newline='\n')
    print('PASS double view',len(cards),len(refs),len({v['line']for v in cards}),target.stat().st_size,sha(target.read_bytes()))
if __name__=='__main__':convert()
