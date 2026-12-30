"""原册局部。文物照、碑拓、早期写景与后期地盘相互独立，保留每一裁框。"""
from lanplate import ROOT,assets,work,check,sha,rects,save
from sources import SRC
from PIL import Image
import csv,io,json,pymupdf as f
def main():
    check()
    table=list(csv.DictReader((ROOT/'atlas/卷册校验.csv').open(encoding='utf-8-sig')))
    records=[]
    def stamp(key,kind,image,index,p,box,w):
        dest=work/(key+'.webp')
        image.save(dest,'WEBP',quality=96,method=5)
        a=table[index]
        records.append(dict(key=key,kind=kind,source=index,page=p,box=list(box),pageWidth=w,pixels=image.size,rgb=sha(image.tobytes()),webp=sha(dest.read_bytes())))
    with f.open(SRC/table[571]['档案']) as d:
        k=d[42].get_images()[0][0]
        buf=d.extract_image(k)['image']
        assert k==132 and sha(buf)=='e7db4683962b469e9da6ad795906331f9ccc2b563a59f2d3f1f8275e3303097a'
        scan=Image.open(io.BytesIO(buf)).convert('RGB')
        assert scan.size==(2749,2969)
        for side,box in rects.items():
            cut=scan.crop(box)
            raw=Image.open(assets/('stela-'+side+'.png')).convert('RGB')
            assert raw.size==cut.size and raw.tobytes()==cut.tobytes()
            stamp(side+'-rubbing','拓片',cut,571,43,box,2749)
        for side,box in [('south',(213,1708,1312,2609)),('north',(213,558,1312,1402))]:
            stamp(side+'-photo','存碑照片',scan.crop(box),571,43,box,2749)
    for key,typ,i,p,w,box in [
        ('old','绢本局部',58,115,3180,(1635,790,2380,1465)),
        ('later','贴样说明',0,193,2050,(176,401,1504,955)),
        ('split','图39 分汊与合流',2,76,4500,(3605,3957,4392,5320)),
        ('detail','图39 亭口与石舌',2,76,16750,(14020,17120,14970,18340))]:
        check()
        with f.open(SRC/table[i]['档案']) as d:
            page=d[p-1];s=w/page.rect.width
            cut=f.Rect([j/s for j in box])
            img=page.get_pixmap(matrix=f.Matrix(s,s),clip=cut,alpha=False)
            assert img.x==box[0] and img.y==box[1] and img.width==box[2]-box[0] and img.height==box[3]-box[1],(key,img.irect,box)
            raw=Image.frombytes('RGB',(img.width,img.height),img.samples)
            if key=='detail':
                data=json.loads((assets/'stream.json').read_text('utf8'))
                assert (w,list(box),[i,p])==(data['width'],data['clip'],data['sheet'])
            stamp(key,typ,raw,i,p,box,w)
    save(work/'plates.json',records)
    print('PASS original plate crops',len(records),[(t['key'],t['pixels'])for t in records])
if __name__=='__main__':main()
