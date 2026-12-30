"""兰亭曲水流觞。耳杯形、髹饰、流向及速度皆为游览演示。"""
from lanflow import *
from scipy.spatial.transform import Rotation
from math import sin,cos,pi,atan2
origin=np.array([1724.5,70.,1296.5])
surface=69+8/9
materials=[('black_concrete','#241b1b'),('red_terracotta','#9a3d2b'),('gold_block','#efbe58'),
           ('orange_terracotta','#bd692e'),('red_concrete','#bf3029'),('polished_blackstone','#463239')]
def cup():
    pieces=[]
    def stick(c,x,y,z,w,h,d,rot=0.):
        pieces.append([c,[x,y,z],[w,h,d],rot])
    def ring(c,a,b,n,y,h,w):
        for j in range(n):
            t=2*pi*(j+.5)/n;k=pi/n
            x,z=a*cos(t)*cos(k),b*sin(t)*cos(k)
            u,v=-a*sin(t)*sin(k),b*cos(t)*sin(k)
            stick(c,x,y,z,2*np.hypot(u,v)+w*.51,h,w,atan2(v,u))
    # 漆耳杯的两弧耳、外髹与内朱分层；椭圆底向上放宽。局部 X 为长轴。
    stick(0,0,-.049,0,.264,.028,.167)
    ring(0,.201,.123,12,-.019,.070,.036)
    ring(4,.216,.136,16,.030,.060,.028)
    ring(2,.218,.137,16,.061,.006,.023)
    for a in (-1,1):
        stick(0,0,.031,a*.147,.208,.019,.047)
        stick(0,0,.033,a*.182,.158,.021,.040)
        stick(0,0,.036,a*.205,.098,.020,.023)
        stick(1,0,.047,a*.176,.138,.005,.042)
        stick(2,0,.050,a*.181,.080,.004,.009)
    # 内壁与水面。分带以贴近椭圆腹。
    for i in range(-3,4):
        z=i*.034
        w=2*.206*np.sqrt(1-(abs(z)/.137)**2)
        stick(3,0,.012,z,w,.042,.034)
    stick(2,-.081,.0336,-.046,.065,.002,.009,-.1)
    return pieces
def trajectory(bend,run):
    # 把行程密采为等距点，对偏航作滞后处理。折弯处减速。
    ar=np.linspace(0,run[-1],int(run[-1]*100)+1)
    xy=CubicSpline(run,bend)(ar)
    theta=np.unwrap(np.arctan2(*np.gradient(xy,axis=0)[:,::-1].T))
    tangent=nd.gaussian_filter1d(theta,22,mode='nearest')
    turn=nd.gaussian_filter1d(abs(np.gradient(tangent,ar)),17,mode='nearest')
    angle=np.interp(ar-.105,ar,tangent)
    speed=2.68/(1+.89*turn)
    speed*=np.sqrt(np.clip(np.minimum(ar+.19,ar[-1]-ar+.19)/1.44,.1,1))
    clock=np.r_[0,np.cumsum(2*np.diff(ar)/(speed[1:]+speed[:-1]))]
    total=int(np.ceil(clock[-1]*20))
    # 弯急处缩短每段，降低刚体以分块插值时的弦差。
    start=0
    time=[0]
    while start<total:
        def at(k):return np.interp(k/total*clock[-1],clock,angle)
        step=min(4,total-start)
        while step>1 and abs(at(start+step)-at(start))>.35:step-=1
        time.append(start+step);start+=step
    t=np.array(time)
    s=np.interp(t/total*clock[-1],clock,ar)
    yaw=np.interp(s,ar,angle)
    turn=np.gradient(yaw,t*.05)
    roll=.019*np.sin(s*1.77)+np.clip(turn*.011,-.031,.031)
    pitch=.012*np.sin(t*.234+s*.27+.5)
    p=CubicSpline(run,bend)(s)
    h=surface+.004*np.sin(t*.204+s*.31)
    return np.stack([t,s,p[:,0],h,p[:,1],yaw,roll,pitch],axis=1)
def matrix(rows,pieces):
    # 坐标对应方块显示实体的 T·L·S·R，R 恒为单位。
    n=len(rows);k=len(pieces)
    centres=np.array([v[1]for v in pieces])
    scales=np.array([v[2]for v in pieces])
    local=Rotation.from_euler('y',[-v[3]for v in pieces]).as_matrix()
    body=Rotation.from_euler('YXZ',rows[:,5:]*[-1,1,1]).as_matrix()
    mat=body[:,None]@local[None,:]
    offset=centres-(local@(scales*.5)[:,:,None]).squeeze(2)
    pos=rows[:,None,2:5]-origin+offset[None,:]@body.transpose(0,2,1)
    q=Rotation.from_matrix(mat.reshape(n*k,3,3)).as_quat().reshape(n,k,4)
    flip=np.sum(q[:-1]*q[1:],axis=2)<0
    q[1:]*=np.cumprod(1.-2*flip,axis=0)[:,:,None]
    return pos,scales,q
def scene():
    wet,boards=volume()
    poly,bend,run,dist,n,residual=trace(wet,boards)
    motion=trajectory(bend,run)
    pcs=cup()
    pos,scales,quat=matrix(motion,pcs)
    print('motion',len(motion),motion[-1,0]*.05,'s','parts',len(pcs),'commands',len(motion)*len(pcs),'angle',np.max(abs(np.diff(motion[:,5]))))
    data=dict(wet=wet,boards=boards,n=n,residual=residual,length=float(run[-1]),minCentre=float(dist.min()),
       parts=pcs,origin=origin.tolist(),palette=materials,surface=surface,rows=motion.round(9).tolist())
    return poly,motion,pcs,(pos,scales,quat),data
if __name__=='__main__':
    poly,motion,pcs,matrix0,data=scene()
    save(work/'anim.json',data)
