"""双塔原图局部取样。原档只读，文件页序自 1 计。方心、池线取三组明暗剖面。"""
from spirebase import *
import numpy as np
from PIL import Image
from sources import SRC
import io,csv,pymupdf
def sha(blob):return hashlib.sha256(blob).hexdigest()
paper=[[200,18,68,"a2fa9efef0c0dc7f6017a407fd4bf2293a81dda8932497dc16c54a66372526d2",[["whole","第十五图 · 大水法正面",[200,562,7790,4485],2112],["west","西塔全形与两圈直喷",[407,1635,1933,4285],1300],["east","东塔全形与两圈直喷",[5910,1590,7690,4290],1300],["flower","西塔顶花、花心与分流",[1000,1810,1400,2240],800],["lattice","十道斜格中的中段",[935,2600,1510,3290],808],["fishW","西座 · 向东游鱼与角口",[912,3250,1592,3890],1100],["fishE","东座 · 向西游鱼与角口",[6550,3370,7165,3785],1020],["pipes","西池前列直管高低两式",[384,3590,2010,4300],1540]]],[202,15,64,"312479e0381cc794238c411a8ab27e6d7580a13978dfc852fd8828b5098159b3",[["tint","填彩本第十五图 · 同题互校",[0,0,1080,630],1080]]],[3,97,193,"29d30d303390639c4c5e88f4d343d0a659effc75eace6fb8d961f52939ab675c",[["groundW","图四十八 · 西塔池与方心",[2220,2410,2640,2830],1050]]],[3,98,195,"5cb8329347c18f7439ffbbee3da30c3d4be4148999988a0254a16570e3274af8",[["groundE","图四十八 · 东塔池西侧受裁",[0,2410,281,2790],843],["explain","图四十八释文 · 两侧石塔与水池",[324,1116,2377,1578],1480]]],[152,224,675,"a8f83f6c27bd79b51bc25374274bf01cb07cc44d52f8d397ed48870837b632ab",[["text1","书页 286 · 方塔和直管计数",[1010,1992,1974,2247],1112]]],[570,155,473,"f9033c4de92c81ea72d189532639fc9276767caba007147735181861708c691e",[["text2","书页 146 · 同文对读",[151,982,1614,1279],1350]]],[5,265,529,"3e77e51621915b5441d8bda2f10c571502eae607c76d08d4338a7cb4f93288e5",[["chain","书页 254 · 十三层与逐级溢水",[164,152,913,220],1083],["attribution","原书注明转引金勋回忆",[154,1243,925,1303],1030]]]]
def profile(a,key):
    u,v=(206,234) if key=='groundW'else(57,202)
    out={}
    # 局部框从墨迹最强的相邻段提取，扫描纸色有轻微阴影，不以统一阈值找池边。
    for ix,(tag,x,y,X)in enumerate([('ew',u,v,a),('ns',v,u,a.T)]):
        cross=X[y-8:y+8,:].mean(axis=0)
        def line(h,j):
            k=h+int(np.argmin(cross[h:j]))
            assert k>h and k<j-1 and cross[k]<203
            return k
        ll=line(x-20,x-8);rr=line(x+9,x+21)
        l=None if x<85 else line(x-77,x-61)
        r=line(x+62,x+79)
        center=(ll+rr)/2
        step=((r-l)if l!=None else 2*(r-center))
        assert 25<=rr-ll<=33 and 126<=step<=148
        out[tag]=dict(left=l,right=r,dark=[ll,rr],core=rr-ll,center=center,span=step,
                  reflected=l is None,ratio=round((rr-ll)/step,6),units=round(34*(rr-ll)/step,3),
                  samples=[int(round(cross[j]))if j is not None else None for j in [l,ll,rr,r]])
    return out
def pull():
    check()
    photo=work/'plates'
    photo.mkdir(exist_ok=True,parents=True)
    table=list(csv.DictReader((ROOT/'atlas/卷册校验.csv').open(encoding='utf-8-sig')))
    records=[];layout={}
    for idx,page,k,digest,cuts in paper:
        check();a=table[idx];assert int(a['序号'])==idx
        with pymupdf.open(SRC/a['档案']) as d:
            assert any(t[0]==k for t in d[page-1].get_images())
            buf=d.extract_image(k)['image']
            assert sha(buf)==digest
            image=Image.open(io.BytesIO(buf)).convert('RGB')
            for key,title,box,w in cuts:
                x,y,X,Y=box
                assert 0<=x<X<=image.width and 0<=y<Y<=image.height,(key,image.size)
                cut=image.crop(box)
                if key.startswith('ground'):layout[key]=profile(np.array(cut.convert('L')),key)
                if w and w!=cut.width:
                    cut=cut.resize((w,round(w*cut.height/cut.width)),Image.Resampling.BICUBIC if key.startswith('ground') else Image.Resampling.LANCZOS)
                dest=photo/(key+'.webp');cut.save(dest,'WEBP',quality=97,method=4)
                records.append(dict(key=key,title=title,book=idx,page=page,filename=a['档案'],
                    filehash=a['SHA-256'],image=k,sourceSizes=image.size,rawhash=digest,rect=box,sizes=cut.size,
                    pixels=sha(cut.tobytes()),web=sha(dest.read_bytes())))
    assert len(records)==16
    ratios=[row['units']for q in layout.values()for row in q.values()if not row['reflected']]
    assert round(float(np.median(ratios)))==7
    data=dict(figure=48,spots=layout,probes=ratios,core=7,span=34,former=11,ratio=7/34,median=float(np.median(ratios)))
    save(work/'sources.json',records);save(work/'dimensions.json',data)
    print('PASS spire sources',len(paper),len(records),ratios,data['median'])
if __name__=='__main__':pull()
