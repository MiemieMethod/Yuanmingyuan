"""Read-only analysis. Hash original materials and compare duplicate scan pages, never change their originals."""
from research import SRC,ROOT,D,OUT,fitz,ProcessPoolExecutor,as_completed,np,Path,csv,sys
import hashlib,cv2,zipfile,os,re,json,collections
from PIL import Image
cv2.setNumThreads(1)
def stop():
    if (ROOT/'PAUSE').exists():raise InterruptedError()
def digest(f):
    h=hashlib.sha256()
    with f.open('rb') as stream:
        while True:
            s=stream.read(1024*1024*4)
            if not s:break
            h.update(s)
    return h.hexdigest()
def fingerprint(a):
    g=cv2.resize(a,(32,32),interpolation=cv2.INTER_AREA)
    stats=(round(float(g.mean()),2),round(float(g.std()),2))
    features=cv2.dct(g.astype('f'))[:12,:12]
    return (*stats,np.packbits((features>np.median(features.reshape(-1)[1:])).ravel()).tobytes().hex(),hashlib.sha256(a.tobytes()).hexdigest())
def sample(i):
    stop()
    it=D[i]
    f=SRC/it['档案']
    assert f.stat().st_size==int(it['字节'])
    h=digest(f)
    pages=[]
    if it['格式']=='pdf':
        with fitz.open(str(f)) as doc:
            for k in range(len(doc)):
                stop()
                try:
                    p=doc[k]
                    s=min(212/p.rect.width,212/p.rect.height)
                    pix=p.get_pixmap(matrix=fitz.Matrix(s,s),alpha=False,colorspace=fitz.csGRAY)
                    arr=np.frombuffer(pix.samples,dtype='u1').reshape(pix.height,pix.width)
                    pages.append((k+1,*fingerprint(arr)))
                except Exception as e:
                    pages.append((k+1,None,None,'',str(e)))
    elif it['格式']=='mp4':
        import av
        with av.open(str(f))as a:
            assert (a.streams.video[0].width,a.streams.video[0].height)==(768,576)
            assert abs(a.duration/1e6-5612.704)<0.1
    elif it['格式']=='txt':
        assert 'https://'in f.read_text('utf-8-sig')
    elif it['格式']!='docx':
        with Image.open(f)as img:
            if img.format=='JPEG':img.draft('L',(1000,1000))
            arr=np.asarray(img.convert('L'))
            pages.append((1,*fingerprint(arr)))
    else:
        with zipfile.ZipFile(f)as z:
            assert z.testzip()==None
    return i,h,pages
def family(i):
    if 898<=i<1441:
        item=D[i]
        return '遗址公园 · '+Path(item['档案']).parts[1]+' · '+{'txt':'正文','docx':'附件','pdf':'报告'}.get(item['格式'],'配图')
    if 589<=i<898:
        area=Path(D[i]['档案']).parts[1].split(' ',1)[1]
        return '故宫 · '+area+(' · 文字' if i>=794 else '')
    return next(name for start,end,name in [
        (0,3,'样式房图档研究'),(4,4,'中国皇家园林'),(5,5,'乾隆御品'),(6,6,'名家眼中'),(7,14,'全貌图各视角'),
        (15,58,'绢本四十景'),(59,149,'四十景水粉画'),(150,150,'大木作定例'),(151,151,'平面图'),
        (152,152,'圆明园的故事'),(153,153,'盛景图'),(154,154,'卫星图'),(155,202,'西洋楼铜版'),
        (203,205,'中路地盘画样'),(206,206,'吉美藏地盘全图'),(207,563,'光绪图咏'),(564,568,'御制诗四卷'),
        (569,569,'数字再现'),(570,570,'昔日夏宫'),(571,571,'谁收藏了圆明园'),(572,572,'逝去的仙境'),(573,573,'大美圆明园'),(574,574,'复原影像'),(575,584,'古建筑选页'),(585,585,'样式雷研究史'),(586,586,'格局详解'),(587,587,'勒鲁日铜版画'),(588,588,'皇家园居文化')] if start<=i<=end)
def load(i):
    return json.loads((ROOT/'tmp'/'catalog'/f'{i}.json').read_text('utf8'))
def table(file,cols):
    with (ROOT/'atlas'/file).open('w',encoding='utf-8-sig',newline='')as s:
        w=csv.writer(s);w.writerows(cols)
def run():
    dst=ROOT/'tmp'/'catalog'
    dst.mkdir(exist_ok=True)
    with ProcessPoolExecutor(9)as p:
        jobs={p.submit(sample,i):i for i in range(len(D)) if not (dst/f'{i}.json').exists()}
        for k,job in enumerate(as_completed(jobs)):
            if (ROOT/'PAUSE').exists():
                for f in jobs:f.cancel()
                return
            i,h,pg=job.result()
            (dst/f'{i}.json').write_text(json.dumps((i,h,pg)),encoding='utf8')
            if k%40==0:print(k,len(jobs),i,flush=True)
    scan()
def scan():
    listing=[['序号','组别','档案','文件字节','SHA-256','PDF页数或图数','有异常的页数']]
    page_summary=[['序号','组别','页码','灰度均值','灰度标准差','页面小图校验','同版同画面的先见位置','异常']]
    seen={};bad=[];matched=collections.Counter()
    combined=[]
    for i in range(len(D)):
        _,h,pages=load(i)
        broken=(i==152 and (SRC/D[i]['档案']).stat().st_size==108521892 and pages[227][1:3]==[255.0,0.0])
        nfail=sum(not r[3] or (broken and r[0]>=227) for r in pages)
        listing.append([i,family(i),D[i]['档案'],D[i]['字节'],h,len(pages),nfail])
        for k,mean,std,dhash,raw in pages:
            error='' if dhash else raw
            if broken and k>=227:
                error='原文件截断，图像不完整' if k==227 else '原文件截断，无页面对象'
                dhash='';raw=''
            if error:bad.append((i,k,error))
            key=family(i),raw
            prior=seen.get(key,'') if dhash else ''
            if prior:matched[family(i)]+=1
            elif dhash:seen[key]=str(i)+'/'+str(k)
            page_summary.append([i,family(i),k,mean,std,raw if dhash else '',prior,error])
            if (60<=i<=149 or 208<=i<=563):
                parent=59 if i<150 else 207
                counterpart=load(parent)[2][i-parent-1]
                if raw==counterpart[4]:result='同图'
                else:
                    diff=(int(dhash,16)^int(counterpart[3],16)).bit_count() if dhash and counterpart[3] else 144
                    result=f'待核 {diff}/144'
                combined.append([i,D[i]['档案'],parent,i-parent,result])
    table('卷册校验.csv',listing)
    table('逐页检查.csv',page_summary)
    table('合订与拆页核对.csv',[['序号','分本','总本序号','总本页码','同分辨率灰度画面'],*combined])
    print('总行数',len(listing)-1,len(page_summary)-1,'重复',matched,'异常',len(bad),bad[:20],flush=True)
    print('拆页核对',collections.Counter(r[-1] for r in combined).most_common(20))
if __name__=='__main__':run()
