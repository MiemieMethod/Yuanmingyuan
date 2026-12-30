"""水帘图证。按原档案号、文件内页序和图像对象回取，记录每个取景框与原字节校验值。"""
from cascadebase import *
from sources import SRC
from PIL import Image
import io,csv,pymupdf
def sha(raw):return hashlib.sha256(raw).hexdigest()
def pull():
    check();table=list(csv.DictReader((ROOT/'atlas/卷册校验.csv').open(encoding='utf-8-sig')))
    papers=json.loads((reference/'papers.json').read_text('utf8'))
    album=work/'plates';album.mkdir(exist_ok=True)
    rows=[]
    for idx,page,xref,digest,size,cuts in papers:
        check()
        a=table[idx];path=SRC/a['档案']
        assert int(a['序号'])==idx and path.stat().st_size==int(a['文件字节'])
        if page==0:
            assert xref==0 and idx==169
            src=path.read_bytes()
        else:
            with pymupdf.open(path)as doc:
                assert any(row[0]==xref for row in doc[page-1].get_images())
                src=doc.extract_image(xref)['image']
        assert sha(src)==digest
        image=Image.open(io.BytesIO(src)).convert('RGB')
        assert list(image.size)==size
        for k,label,box,w,note in cuts:
            x,y,X,Y=box
            assert 0<=x<X<=image.width and 0<=y<Y<=image.height
            p=image.crop(box)
            if w:p=p.resize((w,round(w*p.height/p.width)),Image.Resampling.LANCZOS)
            f=album/(k+'.webp')
            p.save(f,'WEBP',quality=96,method=4)
            if k=='wall':assert sha(f.read_bytes())=='0052187be46334cbec74167fdc3d2c6f777fe529ef0b2681e575ba54deec6849'
            rows.append(dict(key=k,title=label,note=note,book=idx,page=page,filename=a['档案'],filehash=a['SHA-256'],
                        image=xref,sourceSizes=size,rawhash=digest,rect=box,sizes=list(p.size),pixels=sha(p.tobytes()),web=sha(f.read_bytes())))
    assert len(rows)==15 and len(set(t['book']for t in rows))==9
    save(work/'sources.json',rows)
    print('PASS cascade sources',len(rows),[i['key']for i in rows])
if __name__=='__main__':pull()
