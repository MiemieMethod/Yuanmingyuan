"""只读取原图。将资料571第129页的签面和印迹投到游戏中的书衣和纸叶。投影保留缺损，不作文字识补。"""
from wenbase import *
import numpy as np,cv2 as cv,pymupdf as fitz,hashlib
from PIL import Image
def sha(b):return hashlib.sha256(b).hexdigest()
def rects(a):
    # 相邻同色的连续像素并作一个薄长方体；逐像素回放同原栅格比较。
    last={};res=[]
    for y,row in enumerate(a):
        j=0;batch={}
        while j<len(row):
            k=j+1
            while k<len(row)and row[k]==row[j]:k+=1
            c=int(row[j])
            if c:
                key=(j,k,c)
                if key in last:
                    idx=last[key];res[idx][3]+=1
                else:
                    idx=len(res);res.append([j,y,k,y+1,c])
                batch[key]=idx
            j=k
        last=batch
    b=a*0
    for x,y,X,Y,m in res:b[y:Y,x:X]=m
    assert np.array_equal(a,b)
    return dict(tiles=res,shape=list(a.shape),pixels=int(np.count_nonzero(a)),sha=sha(a.tobytes()))
def sample():
    check()
    p=Path('references/谁收藏了圆明园_13360777.pdf')
    with fitz.open(str(p))as pdf:
        page=pdf[128]
        scale=1800/page.rect.width
        pix=page.get_pixmap(matrix=fitz.Matrix(scale,scale),alpha=False)
        data=np.frombuffer(pix.samples,'u1').reshape(pix.height,pix.width,3)
        out=reference
        out.mkdir(exist_ok=True,parents=True)
        def clip(name,bb):
            l,t,r,b=bb
            a=data[t:b,l:r]
            pic=out/(name+'.png')
            Image.fromarray(a).save(pic,optimize=True)
            return dict(key=name,ref=571,page=129,rect=bb,sha=sha(pic.read_bytes()))
        crops=[clip('cover',[336,1172,941,2019]),clip('stamp',[1020,1654,1386,2000])]
        # 坐标为同一页宽1800时的四角。只用于求游戏书面坐标与扫描页之间的关系。
        corners=[[362,1249],[837,1201],[913,1944],[439,1996]]
        A=cv.getPerspectiveTransform(np.float32(corners),np.float32([[0,0],[479,0],[479,749],[0,749]]))
        flat=cv.warpPerspective(data,A,(480,750))
        # 窄签和字迹作为一个整体取样，不把残签上缺失的部位重描为文字。
        cliplabel=flat[6:576,3:121]
        tone=cv.resize(cliplabel,(29,137),interpolation=cv.INTER_AREA)
        letters=(tone[:,:,0]<56).astype('u1')
        # 别将照片上坏损的黄色边角一并抄到焚毁前的物件上。
        raw=data[1700:1964,1064:1331]
        pigment=cv.resize(raw,(64,64),interpolation=cv.INTER_AREA)
        g=pigment[:,:,1].astype(float)
        red=((g<cv.GaussianBlur(g,(15,15),3.5)+9)&(g<209)).astype('u1')
        ink=(pigment[:,:,0]<120)&(pigment[:,:,1]<97)
        red[ink]=2
        result=dict(width=1800,source=p.name,original=sha(p.read_bytes()),refs=crops,corners=corners,
            caption=rects(letters),seal=rects(red),section=[3,6,121,576],imprint=[1064,1700,1331,1964])
        save(out/'marks.json',result)
        for k in ('caption','seal'):print(k,result[k]['shape'],len(result[k]['tiles']),result[k]['pixels'])
        print('PASS Wen page 571 129',result['original'])
if __name__=='__main__':sample()
