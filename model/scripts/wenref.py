"""核两张异题室内照片的配准；另将图上阁身面宽统一到七十一尺再读进深。"""
from wenbase import *
import cv2,numpy as np,hashlib
def photo(key):
    return cv2.imdecode(np.fromfile(reference/(key+'.webp'),dtype='u1'),0)
def overlap():
    cv2.setNumThreads(1);cv2.setRNGSeed(0)
    a=photo('room')[336:567,57:402]
    b=photo('other')[610:1045,162:760]
    large=cv2.resize(a,(690,462))
    f=cv2.SIFT_create(contrastThreshold=.009)
    u,x=f.detectAndCompute(large,None);v,y=f.detectAndCompute(b,None)
    pairs=[i for i,j in cv2.BFMatcher().knnMatch(x,y,k=2)if i.distance<.76*j.distance]
    p=np.float32([u[i.queryIdx].pt for i in pairs]);q=np.float32([v[i.trainIdx].pt for i in pairs])
    M,accept=cv2.estimateAffinePartial2D(p,q,ransacReprojThreshold=4)
    hits=int(accept.sum());assert hits>200 and hits>len(pairs)*.75
    marker=[]
    for j,ok in enumerate(accept.ravel()):
        if not ok:continue
        xp,yp=p[j];xq,yq=q[j]
        flip=M[:,:2]@p[j]+M[:,2]
        marker.append([round(float(u),3) for u in [xp,yp,xq,yq,np.linalg.norm(flip-q[j])]])
    med=float(np.median([t[-1]for t in marker]))
    assert med<1 and len(marker)==hits
    return dict(one=[57,336,a.shape[1],a.shape[0]],two=[162,610,b.shape[1],b.shape[0]],multiply=2,matrix=M.tolist(),matches=len(pairs),inliers=hits,threshold=4,median=med,points=marker)
def verify():
    check()
    ref=json.loads((reference/'refs.json').read_text('utf8'))
    stats=[]
    for r in ref:
        key=r['key']
        assert hashlib.sha256((reference/(key+'.webp')).read_bytes()).hexdigest()==r['hash']
        h,w=photo(key).shape
        if 'rect'not in r:continue
        x,y,u,v=r['rect']
        assert 0<=x<u<=w and 0<=y<v<=h
        wide,deep=(v-y,u-x)if r.get('right')else(u-x,v-y)
        stats.append(dict(key=key,wide=wide,deep=deep,result=round(71*deep/wide,3)))
    pair=overlap()
    data=dict(pair=pair,plans=stats,dims=dict(columns=[1454,1457,1465,1473,1483,1491,1499],depth=[733,737,741,750,754,758],
              chi=[5,12.5,12.5,16,12.5,12.5],depthChi=38.5,ratio=.64))
    save(wdir/'sources.json',data)
    print('PASS Wen sources',len(ref),pair['matches'],pair['inliers'],pair['median'],stats)
if __name__=='__main__':verify()
