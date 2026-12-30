"""大水法地样、铜版和石鱼照片。保留册序、页序和图内裁框。"""
from huntbase import ROOT,work,reference,save,check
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
        [3,124,247,"2e28e5c87c0f0bead8c9e48eea0bf7c44196ad1d4581919b0e88e2625d1fc425",[["context","图七十三 · 远瀛观与水法全样",[270,771,2465,2638],1560],["paper","池岸、座心与下方侧形",[655,1934,2070,2570],1780],["plan","十三座墨心测量区域",[1150,2017,1600,2285],1350]]],
        [200,18,68,"a2fa9efef0c0dc7f6017a407fd4bf2293a81dda8932497dc16c54a66372526d2",[["plate","大水法正面十五",[178,518,7820,4510],2140],["bronzes","鹿犬、卷尾兽与承足石",[2920,3050,5110,3750],0],["wall","龛冠、狮口与层瀑",[3270,1815,4730,3380],1310],["pier","西塔与池中直喷",[407,1635,1933,4210],950]]],
        [571,75,228,"c7034624ad82def2466f6bcd4ec469acd9eab4940a5a3e33345324dbdd19bfb9",[["old","一九二七年旧影 · 东沿石鱼",[0,1182,2530,2662],1780]]],
        [571,76,231,"119df4a3c3598e55d17e443aad1f8a31ac86e17a1a368dadd1e4945ab33f160f",[["sill","旧照近看承台",[1144,1575,2395,2640],0],["pair","回归前的两尾石鱼",[1144,520,2396,1390],0]]],
        [571,77,234,"7a2ff6d4c32a1fa7ac2ef9f2b44d93c32bfb6369404ef184eaca030b4c9a6c88",[["tail","盘尾侧面与两鱼背部",[533,540,2100,1410],0],["lip","两鱼圆口与背后卷纹",[533,1588,2102,2660],0]]],
        [3,98,195,"5cb8329347c18f7439ffbbee3da30c3d4be4148999988a0254a16570e3274af8",[["three","图四十八 · 另一地样的三座画法",[1014,2305,1420,2836],890]]],
        [3,128,255,"e5c506a64ec2f79cbc46f7a50cd2f39f81fc699f52cc3aed8e608e6ce29cbec7",[["broken","大水法与后方柱列遗存",[310,158,2433,1625],1350]]],
        [3,130,259,"4aa6be5bd2f778fb5e17b27bbb6e9988f64e12a99db6ea4cfdd1469363c49a2a",[["front","从南侧看泉壁与后方残柱",[0,923,2640,2468],1516]]]]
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
                if w:cut=cut.resize((w,round(w*cut.height/cut.width)),Image.Resampling.BICUBIC if key=='plan'else Image.Resampling.LANCZOS)
                dest=photo/(key+'.webp')
                cut.save(dest,'WEBP',quality=96 if key=='plan'else 98 if key=='bronzes'else 96,method=4)
                if key in ('plan','bronzes'):
                    origin=reference/('plan.webp'if key=='plan'else'z200.webp')
                    assert dest.read_bytes()==origin.read_bytes(),(key,sha(dest.read_bytes()))
                records.append(dict(key=key,title=title,book=idx,page=page,
                    filename=a['档案'],filehash=a['SHA-256'],image=k,sourceSizes=image.size,rawhash=digest,rect=box,sizes=cut.size,pixels=sha(cut.tobytes()),web=sha(dest.read_bytes())))
    assert len(records)==15
    assert next(t['web']for t in records if t['key']=='plan')==json.loads((reference/'plan.json').read_text('utf8'))['sha256']
    save(work/'sources.json',records)
    print('PASS Dashuifa sources',len(papers),len(records),[(t['key'],t['sizes']) for t in records])
if __name__=='__main__':pull()
