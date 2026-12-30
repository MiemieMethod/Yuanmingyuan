"""旧照的摄影机试配。只拟合铜座的可见角与冠顶一个控制点，余下各点留作检验。"""
import numpy as np,math,json,sys
from pathlib import Path
from scipy.optimize import least_squares
root=Path.cwd()
def tidy(p):return np.around(np.asarray(p,dtype=float),7).tolist()
def projection(a,xyz):
    az,tilt,roll,eye,f,ox,oy=a[:7]
    s,c=math.sin(az),math.cos(az)
    t,u=math.sin(tilt),math.cos(tilt)
    x,y,z=np.array(xyz,dtype='d').T
    y=y-2.55
    h=c*x-s*z
    d=eye+h*u-t*y
    X=f*(s*x+c*z)/d
    Y=-f*(y*u+t*h)/d
    return np.stack((X*math.cos(roll)-Y*math.sin(roll)+ox,Y*math.cos(roll)+X*math.sin(roll)+oy),axis=-1)
def corners(w,d,h):
    return [[-w/2,h,-d/2],[-w/2,h,d/2],[w/2,h,d/2]]
# 各圈投影均从西北角，经西南角到东南角。北面与东北角不可见。
ref=np.array([[55,965],[690,1032],[917,970],[56,938],[689,997],[917,948],
    [121,883],[669,920],[862,897],[128,744],[673,755],[865,757],[556,67]],float)
def match(w=3.52,d=4.54,body=3.92,height=None):
    def xyz(a):
        pad,edge,table,width,depth,crown=a[7:]
        return np.vstack((corners(w,d,0),corners(w,d,pad),corners(width,depth,edge),corners(width,depth,table),[0,table+body if height is None else height,crown]))
    def fun(a):
        az,tilt,roll,eye,f,ox,oy,pad,edge,table,width,depth,crown=a
        p=projection(a,xyz(a))
        reg=[(az-.5)/.15,(tilt+.013)/.081,roll/.035,(eye-20)/8,(ox-518)/100,(oy-520)/115,(pad-.17)/.046,(edge-.55)/.12,(table-1.32)/.35,(width-w*.85)/.14,(depth-d*.85)/.14,(crown-.36)/.19]
        return np.r_[((p-ref)/np.array([5,5])).ravel(),reg]
    start=[.49,-.02,.01,19,3200,510,542,.17,.56,1.36,w*.86,d*.86,.35]
    s=least_squares(fun,start,bounds=([.18,-.3,-.13,8,1150,305,260,.1,.35,.78,w*.69,d*.69,.1],
                        [.85,.3,.13,46,8400,741,800,.3,.78,1.85,w*.99,d*.99,.82]),max_nfev=9000)
    a=s.x
    coord=xyz(a)
    points=projection(a,coord);errors=np.linalg.norm(points-ref,axis=1)
    return dict(w=w,d=d,body=body if height is None else height-a[9],total=a[9]+body if height is None else height,base=a[9],stats=tidy(a),
        controls=tidy(coord),measured=tidy(ref),predicted=tidy(points),errors=tidy(errors),rms=float(np.sqrt(np.mean(errors**2))),worst=float(errors.max()),crown=float(errors[-1]))
def candidates():
    v=(34378/26485)**(1/3)
    return [match(3.,3.90),match(),match(3.52,4.54,height=4.86),match(3.528,4.584),match(3.528*v,4.584*v),match(3.528*v,4.584*v,height=4.88*v)]
if __name__=='__main__':
    for i,r in enumerate(candidates()):
        print(i,*['%s=%.3f'%(k,r[k])for k in ['w','d','body','total','base','rms','worst','crown']],tidy(r['stats'][7:]))
        if not i:print(r['stats'][:7],r['errors'])
