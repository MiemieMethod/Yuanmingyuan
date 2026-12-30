"""将同一尾鱼投到两幅不同距离的照片。按侧影、仰口与圆眼估计相机，其他结构作复核。"""
import sys,json,cv2
import numpy as np
from pathlib import Path
from scipy.optimize import least_squares
from PIL import Image
from math import sin,cos,pi
import stonefish as fish
center=np.array([82.5,43.5,0])
def view(q,points):
    az,tilt,roll,eye,scale,dx,dy=q
    x,y,z=(points-center).T
    d=cos(az)*x-sin(az)*z
    f=scale*eye/(eye+d*cos(tilt)-sin(tilt)*y)
    a=f*(x*sin(az)+z*cos(az))
    b=-f*(y*cos(tilt)+d*sin(tilt))
    return np.c_[a*cos(roll)-b*sin(roll)+dx,a*sin(roll)+b*cos(roll)+dy]
def mesh(m,O,S,A,colors):
    rows=np.column_stack([O/50,S/100,A.transpose((0,2,1)).reshape(-1,9),[list(bytes.fromhex(colors[i][1]))for i in m] * np.array([.712,.706,.724])])
    return np.ascontiguousarray(rows,'d')
def solve(t,P,keys):
    B=t['box'];w,h=B[2]-B[0],B[3]-B[1]
    outline=np.array(t['outline'],float)
    ctrl=['口心','鱼目'] if t['key']=='detail'else ['口心','尾尖','鳍根']
    tests=[k for k in t['features']if k not in ctrl]
    xyz=np.array([keys['鱼目1' if k=='鱼目'else k]for k in ctrl+tests])
    xy=np.array([t['features'][k]for k in ctrl+tests],float)
    al=np.arange(0,2*pi,pi/8);nn=np.array([np.cos(al),np.sin(al)])
    ref=(outline@nn).max(axis=0)
    # 给生硬的方块棱角留少量容差
    box=outline.min(0),outline.max(0)
    p0=(box[0]+box[1])/2
    ex=(box[1][0]-box[0][0])/165
    long=t['key']=='far'
    def residual(q,P):
        U=view(q,P)
        j=(view(q,xyz[:len(ctrl)])-xy[:len(ctrl)]).ravel()
        out=np.array([(U[:,0]*a+U[:,1]*b).max() for a,b in nn.T])
        return np.r_[(out-ref)/ex,(1.04 if long else 1.94)*j/ex,(q[0]-1.57)*2.,(q[1]-.23)*23.,q[2]*(190. if long else 84.),(1/q[3]-1/(1600 if long else 550))*1320]
    q=[pi/2+(.61 if long else .04),.24,0,1600 if long else 600,ex,*p0]
    for _ in range(3):
        projected=view(q,P)
        amp=(projected@nn)
        ix=np.unique(np.argpartition(-amp,180,axis=0)[:180])
        q=least_squares(residual,q,args=(P[ix],),bounds=([1.63 if long else .95,.071 if long else .15,-.11,650 if long else 273,ex*.82,0,0],[2.52,.47,.116,6500 if long else 4000,ex*1.46,w,h]),diff_step=.00001).x
    found=view(q,xyz)
    points=[dict(k=k,control=i<len(ctrl),actual=xy[i].tolist(),found=found[i].tolist(),distance=float(np.linalg.norm(found[i]-xy[i])))for i,k in enumerate(ctrl+tests)]
    lens=list(q[:3])+[q[3]/50,q[3]*q[4],*q[5:],*(center/50)]
    return dict(points=points,camera=q.tolist(),lens=lens)
def render(t,res,M,samples=1,lobes=3):
    from lionlens import shoot
    B=t['box'];w,h=B[2]-B[0],B[3]-B[1]
    im,idx=shoot(M,res['lens'],w,h,samples,lobes)
    A=idx!=-1;R=np.zeros_like(A,dtype=np.uint8)
    cv2.fillPoly(R,[np.int32(t['outline'])],1)
    res.update(silhouetteIoU=float((A&R).sum()/np.logical_or(A,R).sum()),pix=[int(A.sum()),int(R.sum())])
    return im,idx,R
def compare(t,res,M,original,out,samples=1):
    im,idx,R=render(t,res,M,samples)
    a=np.array(original)
    e=im[:,:,:3];e[idx<0]=a[idx<0]*.37
    c=e.copy()
    cv2.polylines(c,[np.int32(t['outline'])],True,(242,72,45),2,cv2.LINE_AA)
    for p in res['points']:
        X,Y=[tuple(np.int32(p[k]))for k in ['found','actual']]
        cv2.line(c,X,Y,(245,205,52),2,cv2.LINE_AA);cv2.circle(c,X,4,(76,158,196),-1,cv2.LINE_AA)
    Image.fromarray(c).save(out/('inspect-'+t['key']+'.png'))
    Image.fromarray(im).save(out/(t['key']+'-model.png'))
    return res
def run():
    g,m,O,S,A,keys=fish.realize()
    M=mesh(m,O,S,A,fish.hues)
    P=fish.vertices(O,S,A).reshape(-1,3)
    out=fish.root/'tmp/fountain49'
    for i,t in enumerate(fish.ref['sets']):
        sol=solve(t,P,keys)
        original=Image.open(out/('head.png'if i==0 else 'far.png'))
        compare(t,sol,M,original,out)
        print(t['key'],'IoU',round(sol['silhouetteIoU'],4),np.round(sol['camera'],3),[(p['k'],np.round(np.subtract(p['found'],p['actual']),1).tolist())for p in sol['points']],flush=True)
if __name__=='__main__':run()
