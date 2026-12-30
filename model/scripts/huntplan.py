"""资料3图73。固定裁框中量十三座。像素在原页(1150,2017)起，每页像素在裁框中取三点。"""
from pathlib import Path
import cv2,numpy as np,hashlib,json
from math import hypot
base=Path(__file__).resolve().parents[1]/'data/hunt50'
data=(base/'plan.webp').read_bytes()
A=cv2.imdecode(np.frombuffer(data,'u1'),0)
assert A.shape==(804,1350)
def centers(l):
    n,b,stats,c=cv2.connectedComponentsWithStats((A<l).astype('u1'))
    rows=sorted([(x,y)for (_,_,w,h,a),(x,y) in zip(stats,c) if 37<w<85 and 32<h<90 and 200<x<1140 and 359<y<650 and a>500])
    assert len(rows)==13
    return np.array(rows)
samples=np.asarray([centers(t)for t in (95,105,120,135,145,160)])
ctr=np.median(samples,axis=0)
d=ctr[6]
# 按地样坐标逐边编组，不按姿态互换。向纸面东的正方向用六组间距矢量共同拟合。
W=ctr[[5,2,3,1,4,0]];E=ctr[[7,10,9,11,8,12]]
U=E-W
ax=np.linalg.eigh(U.T@U)[1][:,-1]
ax*=np.sign(ax[0])
matrix=np.array([ax,[-ax[1],ax[0]]])
# 图像约有半度偏转，鹿落在平均中轴偏西约十个图素。用六对座心的中线和鹿心的纵坐标。
origin=d+ax*((.5*(E+W)-d)@ax).mean()
def inside(radius):
    ink=cv2.dilate((A<154).astype('u1'),np.ones((radius*2+1,)*2,'u1'))
    _,b,stats,_=cv2.connectedComponentsWithStats(1-ink,connectivity=4)
    j=b[555,665]
    v=cv2.dilate((b==j).astype('u1'),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*radius+15,)*2))
    c,_=cv2.findContours(v,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    assert len(c)==1
    cv2.fillPoly(v,c,1)
    return v
outer=inside(2); inner=inside(4)
assert 480000<outer.sum()<590000 and 385000<inner.sum()<465000
def project(img):
    y,x=np.where(img)
    return (np.stack([x,y],axis=1)-origin)@matrix.T
a=project(outer)
r=np.ptp(a[:,0])*.5
assert 613<r<633
scale=42/r
def pos(points):return (points-origin)@matrix.T*scale
obsW=pos(W);obsE=pos(E)
obs=(obsE+obsW*[-1,1])/2
grid=np.rint(obs).astype('i')
print('R',round(r,3),'origin',origin,'angle',np.degrees(np.arctan2(*ax[::-1])),'mask',outer.sum(),inner.sum())
print('centers',obs.round(3).tolist(),'block',grid.tolist(),'drift',np.linalg.norm(samples-ctr,axis=2).max())
def runs(img):
    # 镜像平均两半的同一条横坐标。横向每格内取十一列，消去单笔抖动。
    v=project(img)*scale
    strips=[]
    for x in range(43):
        bands=[]
        for sign in (-1,1):
            w=v[(np.abs(v[:,0]-sign*x)<=.53),1]
            if len(w):bands.append([min(w),max(w)])
        if bands:
            lo,hi=np.mean(bands,axis=0)
            strips.append([round(float(lo),2),round(float(hi),2)])
        else:break
    return strips
rim,water=runs(outer),runs(inner)
print('length',len(rim),len(water))
print('rim',rim[::5],'water',water[::5])
drift=abs(np.linalg.norm(samples-ctr,axis=2)).max()
doc=dict(source=[3,124,1150,2017,1600,2285],sha256=hashlib.sha256(data).hexdigest(),shape=list(A.shape),center=origin.tolist(),matrix=matrix.tolist(),scale=scale,drift=drift,
         deer=d.tolist(),W=W.tolist(),E=E.tolist(),target=obs.tolist(),grid=grid.tolist(),outer=rim,inner=water)
(base/'plan.json').write_text(json.dumps(doc,ensure_ascii=False,indent=1)+'\n','utf8')
