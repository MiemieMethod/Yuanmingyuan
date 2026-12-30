"""用铜版南座原稿采样建图，输出原版地图色号和核对用灰度相关。"""
import math,json,hashlib,sys
import cv2 as cv,numpy as np
from PIL import Image
from rotundabase import work,tab,check,raw
from mapitems import palette
cv.setNumThreads(4)
def sha(x):return hashlib.sha256(x.tobytes()).hexdigest()
def other(i,j):
    # 两本都以本身原图取样。小尺度全局平移、微倾斜配准到同一装饰，保留抽印间差异。
    def grey(a):return cv.cvtColor(np.asarray(a),cv.COLOR_RGB2GRAY)
    clip=grey(i)[2790:3032,3775:4225].copy()
    box=grey(j)[1800:2950,2550:4250].copy()
    best=(-3.,)
    for w in range(329,410,2):
        test=cv.resize(clip,(w,round(clip.shape[0]*w/clip.shape[1])),interpolation=cv.INTER_AREA)
        p=cv.minMaxLoc(cv.matchTemplate(box,test,cv.TM_CCOEFF_NORMED))
        best=max(best,(p[1],p[3],w))
    r,(x,y),w=best
    size=w/450
    mat=np.array([[size,0,x],[0,size,y]],'f')
    score,mat=cv.findTransformECC(clip,box,mat,cv.MOTION_AFFINE,(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_COUNT,65,.00001),None,7)
    comp=cv.warpAffine(box,mat,clip.shape[::-1],flags=cv.INTER_CUBIC|cv.WARP_INVERSE_MAP)
    assert score>.56
    transform=mat.astype('d');transform[:,2]+=[2550,1800]
    return dict(a=[200,8,3775,2790,450,242],b=[159,0],rough=[round(r,5),x+2550,y+1800,w],
       matrix=np.round(transform,7).tolist(),ecc=round(score,6),pearson=round(float(np.corrcoef(clip.flat,comp.flat)[0,1]),6),first=sha(clip),second=sha(comp))
def stone(i):
    # 5 格宽、3 格高。板外框长宽按原比例，留上下石边。两端微斜，轻微下弧由三处点取二次曲线。
    y,x=np.indices((384,640),dtype=np.float32)
    u=(x-14)/611;v=(y-33)/317
    a=3700+88+426*u-2*v*(1-u)
    b=2750+49+2*u+221*v+(11+2*v)*4*u*(1-u)
    orig=cv.cvtColor(np.asarray(i),cv.COLOR_RGB2GRAY)
    ink=cv.remap(orig,a,b,cv.INTER_CUBIC).astype('f')
    # 版心的印刷深线按局部纸色均衡。保留深凹和浅刻，不以画版浓淡指定原色。
    base=cv.GaussianBlur(ink,(0,0),24)
    field=cv.bilateralFilter(ink,5,19,1.8)
    edge=field-cv.GaussianBlur(field,(0,0),1.35)
    tone=np.clip(188+1.08*(field-base)+.32*(field-179)+.42*edge,55,244)
    # 使用石灰、白灰至岩影的色阶。只查原版方块地图色表，四档 Bayer 宏格近似中间纸色。
    picks=np.array([84,85,86,27,15,24,59,25,90,26,56,14,57,58],'u1')
    inks=palette();luma=inks[picks].astype(float)@[.299,.587,.114];assert np.all(np.diff(luma)>0)
    ordered=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])
    k=np.interp(tone,luma,np.arange(len(picks)))
    rk=ordered[y.astype(int)%4,x.astype(int)%4]
    code=picks[(k+.5+.82*((rk+.5)/16-.5)).astype(int)]
    tiles=np.ascontiguousarray(code.reshape(3,128,5,128).transpose(0,2,1,3).reshape(15,128,128))
    assert np.array_equal(code,np.vstack([np.hstack(tiles[k:k+5])for k in range(0,15,5)]))
    metrics=dict(landmarks=[[3788,2799],[4001,2811],[4214,2801],[3786,3020],[4000,3034],[4214,3022]],
        margin=[14,33],size=[612,318],colors=picks.tolist(),error=round(float(np.abs(inks[code]@[.299,.587,.114]-tone).mean()),5),
        preserved=round(float(np.corrcoef(ink.ravel(),(inks[code]@[.299,.587,.114]).ravel())[0,1]),5),digest=sha(tiles))
    assert metrics['preserved']>.91
    return tiles,code,metrics
def build():
    check()
    work.mkdir(exist_ok=True,parents=True)
    i=raw(200,8)
    tiles,code,metrics=stone(i);print(metrics)
    extra=other(i,raw(159,0));print(extra)
    first=json.loads((work.parent/'moons/water.json').read_text('utf8'))['last']+1
    np.save(tab/'flower.npy',tiles)
    np.save(tab/'flower-rgb.npy',palette()[tiles])
    Image.fromarray(palette()[code]).save(work/'map.png')
    (tab/'flower-proof.tsv').write_text(f"{first} 15 {metrics['digest']}\n",'ascii',newline='\n')
    (work/'carton.json').write_text(json.dumps(dict(first=first,last=first+14,plate=metrics,registration=extra),ensure_ascii=False,indent=2),'utf8')
if __name__=='__main__':build()
