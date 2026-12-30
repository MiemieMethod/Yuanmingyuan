"""原册中的两幅石鱼实物照、南北铜版、样 986 和旧照。保留册序、页序和图内裁框。"""
from fountainbase import ROOT,work,reference,save,check
from PIL import Image
from sources import SRC
import io,csv,hashlib,pymupdf,json
def sha(blob):return hashlib.sha256(blob).hexdigest()
photo=work/'plates'
def pull():
    check()
    photo.mkdir(exist_ok=True)
    table=list(csv.DictReader((ROOT/'atlas/卷册校验.csv').open(encoding='utf-8-sig')))
    papers=[
    (571,24,75,'1974bc6735bdd5ebad586c19cc943f94fd06e31c4899b9106f544f9df74933b4',[
        ('detail','翻尾石鱼近影',(1405,2008,2465,2641),0),('far','未名湖中远影',(303,2134,1025,2644),0),
        ('site','南池旧址照片',(1392,674,2482,1372),0)]),
    (200,4,12,'386c024c90907cd76c98e8069df9f3ccd3273a16a4a9eeadd235880a3de23139',[
        ('south','谐奇趣南面一',(500,1480,7550,4290),2115),
        ('fishes','南池与喷子',(2490,2750,5510,4032),1728)]),
    (200,5,16,'35530fb76a382a8bca923ed7d2291b248fc56585344d19073d7f1b9a4ddfdb77',[
        ('north','谐奇趣北面二',(1220,1354,6820,4604),2128),
        ('bowl','北池近景',(2800,2790,5130,4590),1736),('spires','小塔与仰口鱼',(3651,3019,4319,3568),0),
        ('spout','顶花与水柱',(3651,2560,4300,3830),0)]),
    (3,120,239,'c50d97bb4221cfa1f424a48ef436d6926944d875aef1b61d7ee77ecac0cd3ddb',[
        ('pipes','图 69 · 样 986',(1010,988,2366,2574),0)]),
    (3,114,227,'4e9c8f26119a299cec1ca860d04b5391e2e58950ed2094c1149f0b3a0ebcccb5',[
        ('bank','图 64 · 二层与南池',(552,1754,2573,3041),1464)]),
    (6,161,496,'462ee047e6d15e1b4458e970aa2569109196142951b2005478b4ce36900d9660',[
        ('arch','约 1879 年的谐奇趣北面',(433,1285,1644,2187),0)]),
    (0,220,439,'ed6aa89b82388087760046f5a06c86c6fc4d4b322be1a94523947072b7d426b8',[
        ('late','图 91 · 晚期西洋楼西段',(220,527,829,1358),0)])]
    records=[]
    for idx,page,k,digest,cuts in papers:
        check()
        a=table[idx];assert int(a['序号'])==idx
        with pymupdf.open(SRC/a['档案']) as d:
            assert any(t[0]==k for t in d[page-1].get_images())
            buf=d.extract_image(k)['image']
            assert sha(buf)==digest
            image=Image.open(io.BytesIO(buf)).convert('RGB')
            for key,title,box,w in cuts:
                x,y,X,Y=box
                assert 0<=x<X<=image.width and 0<=y<Y<=image.height
                cut=image.crop(box)
                if w:cut=cut.resize((w,round(w*cut.height/cut.width)),Image.Resampling.LANCZOS)
                dest=photo/(key+'.webp')
                cut.save(dest,'WEBP',lossless=key in ('detail','far'),quality=97,method=4)
                records.append(dict(key=key,title=title,book=idx,page=page,
                    filename=a['档案'],filehash=a['SHA-256'],image=k,sourceSizes=image.size,rawhash=digest,rect=box,sizes=cut.size,pixels=sha(cut.tobytes()),web=sha(dest.read_bytes())))
    assert len(records)==13
    for doc in json.loads((reference/'stone.json').read_text('utf8'))['sets']:
        rec=next(t for t in records if t['key']==doc['key'])
        assert list(rec['rect'])==doc['box'] and rec['pixels']==sha(Image.open(photo/(doc['key']+'.webp')).convert('RGB').tobytes())
    save(work/'sources.json',records)
    print('PASS Xieqiqu sources',len(papers),len(records),[(t['key'],t['sizes']) for t in records])
if __name__=='__main__':pull()
