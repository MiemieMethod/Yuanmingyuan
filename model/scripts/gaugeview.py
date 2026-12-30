"""在两个交付 ZIP 的同一空间窗口剖看，不移动或删改世界方块。"""
from gauge44 import *
def both(src,tag):
    here.mkdir(exist_ok=True,parents=True)
    base=ROOT/'output/第三十三轮海晏堂水钟/圆明三园·Java 1.20.1.zip'
    old=readj(srcdir/'before.json')
    assert hashlib.sha256(base.read_bytes()).hexdigest()==old['sha256']
    records=readj(here/'world.json')['areas']
    for instance,s in enumerate(records):
        a,b,c,d,e,f=s['bounds'] if instance!=2 else [3396,67,2425,3445,89,2508]
        u=(a+d)/2; v=(c+f)/2
        # 正投影，西南向东北。两个版本共用相机、切面和日照。
        for j,(k,t) in enumerate([(base,'Yuanmingyuan_1860_v33'),(src,tag)]):
            vol=Volume(*s['bounds'],k,t,compare=bool(j))
            assert vol.sha==(s['read']['source']['sha256']if j else s['oldHash'])
            cut=[76,77,78][instance]
            width=[108,112,101][instance]
            for full in (0,1):
                eye=(u-72,132 if full else 150,v+20)
                target=(u,76.5 if full else 71.0,v)
                limits=(a,68,c+(5 if instance==0 else 0),4320 if instance==1 else d,e if full else cut,f)
                dst=here/(s['key']+'-'+str(j)+'-'+str(full)+'.webp')
                vol.image(dst,eye,target,1536,1096,limits,ss=2,ortho=width,sun=(-.52,.97,.43))
                print(dst.name,vol.sha[:16],limits,flush=True)
    print('PASS Gauge cuts 3 2 2')
if __name__=='__main__':both(*sys.argv[1:])
