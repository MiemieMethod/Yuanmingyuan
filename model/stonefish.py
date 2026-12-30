"""翻尾石鱼。局部坐标依次为从口至尾的纵距、石底以上高度、至中剖面的横距。单位厘米。"""
from math import pi,sin,cos,sqrt,atan2
from pathlib import Path
from functools import lru_cache
import numpy as np
import json
from scipy.interpolate import PchipInterpolator,CubicSpline
from scipy.spatial.transform import Rotation
root=Path(__file__).resolve().parent
ref=json.loads((root/'data/fountain49/stone.json').read_text('utf8'))
T=2*pi
groups=['鱼腹','仰口','鳃盖','眼与眉','鳞列','胸鳍','卷尾','尾鳞','腹线']
# 浅黄石，雕纹仅用相近的石、明边和凹线。背向一面取对称，实际残痕不复制。
hues=[['smooth_sandstone','dfcd9c'],['sandstone','ddc99a'],['cut_sandstone','e2d2a9'],['end_stone_bricks','d5c58e'],
      ['stripped_birch_log','c6b17e'],['bone_block','e3d8af'],['calcite','e2ded5'],['stripped_oak_wood','ad9158'],
      ['brown_terracotta','694e31'],['mud_bricks','846543'],['dripstone_block','896f4e'],['birch_planks','ceb884']]
X,Y,Z=np.eye(3)
def norm(p):
    n=np.linalg.norm(p)
    assert n>1e-7
    return p/n
def ar(p):return np.asarray(p,dtype=float)
def frame(x,y):
    x=norm(x);z=norm(np.cross(x,y))
    return np.stack((x,np.cross(z,x),z),axis=-1)
def box(g,m,o,size,r=np.eye(3)):
    assert min(size)>0
    parts.append((g,m,ar(o),ar(size),r))
def seam(g,m,P,w,h=None,ref=None):
    for i,(a,b)in enumerate(zip(P,P[1:])):
        a=ar(a);b=ar(b)
        if np.linalg.norm(b-a)<.01:continue
        n=ref if ref is not None else np.eye(3)[np.argmin(abs(b-a))]
        f=frame(b-a,n)
        d=w if h==None else h
        box(g,m,(a+b)/2,[np.linalg.norm(b-a)+min(w,d)*.52,d,w],f)
def patch(g,m,func,U,V,height,sign=1,seat=.40,extra=.16):
    # 四边形片按两个中轴放置局部正交框。厚度压入内侧，角向包络须接触邻件。
    at=np.array([[func(u,v)for v in V]for u in U])
    a,b,c,d=at[:-1,:-1],at[1:,:-1],at[1:,1:],at[:-1,1:]
    cen=np.array([[func((u+j)*.5,(v+k)*.5)for v,k in zip(V,V[1:])]for u,j in zip(U,U[1:])])
    x=b+c-a-d;y=c+d-a-b
    z=np.cross(x,y)
    x/=np.linalg.norm(x,axis=2,keepdims=True);z/=np.linalg.norm(z,axis=2,keepdims=True)
    y=np.cross(z,x)
    rot=np.stack([x,y,z],axis=-1)
    h=(np.stack([a,b,c,d],axis=2)-cen[:,:,None,:])@rot
    lo=h.min(axis=2);hi=h.max(axis=2)
    s=hi-lo+extra
    loc=(hi+lo)/2
    loc[:,:,2]=-sign*height*seat
    s[:,:,2]=height+np.abs(hi[:,:,2]-lo[:,:,2])*.65
    p=cen+(rot@loc[:,:,:,None])[...,0]
    for i,j in np.ndindex(p.shape[:2]):
        box(g,m(i,j)if callable(m)else m,p[i,j],s[i,j],rot[i,j])

# 承腹留平，尾根渐细。上下宽度在同一纵断面分别取值。
section=ar([
[2,37,56,3],[4,29,67,11.1],[8,21,70,18],[13,15,72,22.8],
[21,10,73,27],[33,6.7,74,31],[45,6,75,33],[51,5,75.6,34],
[58,3.9,71.5,35.5],[67,3,63,36.6],[77,2,59,37],
[88,1,57,36.3],[102,0,52,34.3],[113,2,49,31.5],
[123,6,47,28],[132,9,45,24.7],[140,13,50,21.5],
[148,16.9,49,17.4],[154,25,51,11.5],[158,32,48,6],[160,38,44,2]])
cs=PchipInterpolator(section[:,0],section[:,1:])
@lru_cache(None)
def cut(u):
    lo,hi,w=cs(u)
    return (hi+lo)/2,(hi-lo)/2,w
def skin(u,a):
    v,h,w=cut(u)
    return ar([u,v+h*cos(a),w*sin(a)])
def relief(u,v,d=0):
    k,h,w=cut(u)
    return ar([u,v,w*sqrt(max(.004,1-((v-k)/h)**2))+d])
def onbody(g,m,uv,width,depth=0,height=None):
    for b in [1,-1]:
        pts=[relief(u,v,depth)*[1,1,b]for u,v in uv]
        seam(g,m,pts,width,height,Z)
def spline(a,n):
    p=ar(a);t=np.r_[0,np.linalg.norm(np.diff(p,axis=0),axis=1).cumsum()]
    return CubicSpline(t,p,bc_type='natural')(np.linspace(0,t[-1],n+1))
def body():
    patch(0,lambda i,j:1 if (i+2*j)%13==9 else 0,skin,section[:,0],np.linspace(0,T,21),8,-1,.50)
    for u,v,h,w in [(2.6,46,21,10),(159,41,9,8)]:box(0,0,[u,v,0],[1.2,h,w])
    for i,j in zip(section,section[1:]):
        u=(i[0]+j[0])/2;v,h,w=cut(u)
        box(0,1,[u,v,0],[j[0]-i[0]+.12,h*1.32,w*1.33])
    # 颏下三层阴阳线。鳃缘绕向眼后，饰线有起伏，不平行复制。
    jaw=[[(5,52),(7.8,39),(13,31),(18,30),(23,30.5),(27,27),(31,25),(36,26),(42,24),(47,22),(49,24),(55,25),(62,23),(69,30)],
         [(4.8,47),(8,33),(13,25),(19,23),(23,23.5),(26,21),(34,19),(38,20),(47,17),(54,18),(62,18)],
         [(5.7,38),(9,27),(14,21),(20,17),(26,17),(32,15),(38,16),(45,13.2),(53,13.6)]]
    for j,line in enumerate(jaw):
        onbody(8,4,line,1.45,.05,1.55)
        onbody(8,2,[(x,y+1.4) for x,y in line],1.7,.38,2.4)
    # 外眼涡
    for n,line in enumerate([
       [(20,66),(21,57),(21,48),(24,39),(29,35),(36,33),(42,32),(48,34),(54,32),(60,34),(65,34),(65,35),(65,40),(66,47),(70,53),(62,54),(55,60),(49,63),(45,70)],
       [(25,61),(31,66),(40,63),(47,63),(55,58),(64,55)],
       [(33,40),(36,43),(40,42),(44,39),(46,37),(49,40),(53,42),(58,42)],
       [(45,71),(50,68),(56,64),(62,62),(67,61)],
       [(49,55),(56,53),(60,47),(62,40),(62,36)]]):
        onbody(2,4,[(u,v-1)for u,v in line],1.15,.18,1.84)
        onbody(2,2,line,2.15 if not n else 2.85,.54,2.96)
    for side in (-1,1):
        eye=relief(42,56,.03)*[1,1,side]
        n=norm(ar([-.17,.39,side]))
        r=frame(X,np.cross(n,X))
        keys['鱼目'+str(side)]=eye+n*4.7
        for i,(d,m,z,w)in enumerate([(6,4,.25,1.85),(4.9,2,1.6,1.93),(3.45,5,2.84,1.7),(2.5,0,4.,1.65)]):
            for j in range(5 if i<3 else 3):
                a=pi*j/(5 if i<3 else 3)
                f=r@ar([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])
                box(3,m,eye+n*z,[d*1.97,d*(.65 if i<3 else 1.14),w*(1-j*.021)],f)
    onbody(3,5,[(28,57),(34,59),(39,62),(45,62),(51,60),(55,57)],2.5,.46,2.75)
    keys['鳃尖']=relief(65,35,1.5)
    keys['肩首']=skin(51,0)

def snout():
    # 横宽 42 的仰面卷唇，口孔径、喉深不详。下三道线自口底依次挑起。
    def ring(a,y,rx,rz,centre=21):
        return ar([centre+rx*cos(a),y,rz*sin(a)])
    def wall(a,i):
        if int(i)!=i:return (wall(a,int(i))+wall(a,int(i)+1))*.5
        # 嘴侧从眼前挑起，下折藏入鳃板。上唇包住石眼，缘下三叠。
        r,w,y,u,out,back=[
          (16.3,15.8,60.6,20.0,2.8,1.1),(18.5,17.6,63.9,20.2,3.4,2.),
          (16.9,17.2,64.3,21.5,3.4,2.25),(19.7,18.5,69.6,21.5,3.85,2.5),
          (18.1,17.8,70.7,22.0,3.4,2.5),(20.8,19.2,75.7,21.6,3.3,2.5),
          (19.8,18.9,76.5,22.4,3.0,2.8),(22.2,19.9,81.8,22.0,2.3,2.6),
          (21.7,19.6,83.4,22.6,1.,2.75),(17.1,15.3,86.7,22.8,.5,1.6),
          (11.5,10.0,85.8,23.5,.27,.8),(8.45,7.8,83.5,24.1,.25,.0)][i]
        return ring(a,y+out*cos(a)+.85*sin(a*5)**2*(1-i/12),r,w,u+back*(1+cos(a))*.5)
    patch(1,lambda i,j:[1,4,2,4,2,4,0,2,5,2,0][j],wall,np.linspace(0,T,25),range(12),4.8,-1,.56)
    patch(1,7,lambda a,v:ring(a,76+v*9,8.65,8.2,24.1),np.linspace(0,T,21),[0,1],3.8,1,.52)
    box(1,8,[24.1,76,0],[19,2.4,19])
    for b in [-1,1]:
        seam(2,2,[[47,79,2*b],[46.5,76,12*b],[41,73,18*b],[34,65,23*b],[29,64,24*b],[21,62,23*b],[17,58,22*b],[17,53,22.5*b]],3.7)
        seam(2,2,[[46,80,1*b],[48,78,6*b],[48,74,10*b],[45,69,14*b]],3.8)
    keys['口心']=ar([24.1,84.5,0]);keys['下唇']=ar([10.5,63.4,12.])

def flanks():
    # 曲面上分行错列，成对的尖瓣向鳃盖一侧收束。背顶保留数道短脊。
    for n,(start,stop,step) in enumerate([(.14,1.55,.33),(.31,1.86,.33),(.14,1.86,.33),(.31,1.88,.33),(.47,1.81,.33),(.61,1.88,.33),(.81,1.81,.33)]):
        for j,a in enumerate(np.arange(start,stop,step)):
            u=62.5+7.8*n+6.5*(a-.82)
            if u<65 and a>1.5:continue
            if u>88 and a<.63:continue
            t=[(u+5.,a-.185),(u+1.65,a-.12),(u-.7,a-.047),(u-2.35,a+.029),(u-3.0,a+.107),(u-2.95,a+.215)]
            for b in [-1,1]:
                def border(x,A):
                    return skin(x,A*b)
                zv=norm(border(u,a)-[u,cut(u)[0],0])
                pts=[border(x,A)+zv*.2 for x,A in t]
                seam(4,4,pts,.83,1.61,zv)
                seam(4,2,[border(x+.92,A)+.45*zv for x,A in t],1.14,1.8,zv)
    for j in range(4):
        P=[skin(u,.04*(j-1.5))+Y*.9 for u in np.linspace(77+j,96-j,4)]
        seam(4,2,P,1.7,1.8,Y)
    for z in range(4):
        a=2.24+z*.158
        for s in [1,-1]:
            p=[]
            for u in [93,102,112,121,129,138,145,151]:
                f=a+.18*cos((u-118)/8)
                v=skin(u,s*f);v[2]+=.82*s;p.append(v)
            seam(8,2,p,1.65,2.6,Z)
            seam(8,4,[v-[0,1.15,0]for v in p],.95,2.,Z)
    # 前鳍以一点放射，鳍根厚，外沿分五小瓣，向外张至下腹宽约 90 厘米。
    o=ar([54.6,24.8,34.3]);keys['鳍根']=o+[0,0,2]
    rim=ar([[51,15,36],[52,3.2,38],[57,1,39],[62,1.5,40],[65,3,41],
             [69,1.3,42],[73,1,43],[77,2.6,44],[81,2.1,43.8],
             [86,3.9,43],[90,6,42],[92,11,41],[95,16,39],[96,23,38],[96,30,36]])
    inner=ar([[49,22,33],[51,21,34],[53,23,35],[60,28,35],[68,30,36],[75,30,36],[80,30,36]])
    for b in [1,-1]:
        def fan(k,t):
            p=rim[k]*t+o*(1-t)
            p[1]-=7*sin(t*pi)*(k/14)**.83
            p[2]+=1.6*sin(t*pi)
            return p*[1,1,b]
        for k in range(len(rim)-1):
            patch(5,1,lambda a,t:fan(k,t)*(1-a)+fan(k+1,t)*a,[0,1],[.03,.38,.68,1],6,-b,.57)
        for k in [0,2,4,7,10,12,14]:
            rr=[fan(k,t)for t in np.linspace(.03,1.,7)]
            seam(5,4,[p+Z*b*.12-Y*1.16 for p in rr],1.59,1.94,Z)
            seam(5,2,[p+Z*b*.23 for p in rr],2.02,2.32,Z)
        seam(5,2,[fan(k,1) for k in range(len(rim))],2.22,2.13,Z)
        # 鳍根与鳞列之间向上弯的边
        seam(5,2,[ar(v)*[1,1,b]for v in [[59,29,35],[68,27,36],[77,28,37],[85,31,37],[92,30,37],[96,30,36]]],2.15,3.15,Z)

tail0=ar([[131,26,17.45,20],[141,30,17.85,21],[148,39,16,21],[150,48,15.1,23],
          [149,53.8,14.9,25],[144,59.3,14.1,26],[135,62,12.9,26.5],[123,61,11.9,27.0],
          [113,59.5,10.6,27.],[106,58,8.38,26.8],[101,57.4,4.9,24.],[98.4,57.5,1.8,15.]])
tau=np.r_[0,np.linalg.norm(np.diff(tail0[:,:2],axis=0),axis=1).cumsum()]
curve=CubicSpline(tau,tail0,bc_type='natural')
@lru_cache(None)
def turn(t):
    u,v,r,d=curve(t)
    x,y,_,__=curve(t,1)
    z=norm(ar([y,-x,0]))
    return ar([u,v,0]),z,r,d
def lobe(t,a,w=.0):
    o,z,r,d=turn(t)
    return o+z*(r+w)*cos(a)+Z*(d+w)*sin(a)
def back():
    # 翻上的尾部，内弧暗处与腰间之间留缝。
    U=np.linspace(0,tau[-1],19)
    patch(6,1,lobe,U,np.linspace(0,T,19),4.5,1,.52)
    for t,b in zip(U,U[1:]):
        k=(t+b)/2;o,z,r,d=turn(k);a=np.cross(Z,z)
        box(6,1,o,[b-t+1,r*1.36,d*1.35],frame(a,z))
    o,z,r,d=turn(tau[-1])
    box(6,0,o,[2.5,r*2,2*d],frame(np.cross(Z,z),z))
    for t in np.arange(17,tau[-1]-3,4.95):
        for b in [-1,1]:
            a0=.0 if (t//4.95)%2 else .22
            for a in np.arange(a0,2.33,.43):
                if t<25 and a>1.65:continue
                line=[(t+1.95,a-.218),(t-.55,a-.111),(t-1.85,a+.025),(t-2.4,a+.226)]
                pts=[lobe(u,b*A,.38)for u,A in line]
                n=norm(pts[1]-turn(line[1][0])[0])
                seam(7,4,pts,.86,1.32,n)
                seam(7,2,[lobe(u+1.0,b*A,.47)for u,A in line],1.05,1.5,n)
    keys['卷尾']=lobe(tau[6],0)
    keys['尾尖']=ar([98.4,57.5,21])
def raw():
    global parts,keys
    parts=[];keys={}
    body();snout();flanks();back()
    return parts,keys
corners=np.indices((2,2,2)).reshape(3,-1).T-.5
def vertices(O,S,A):
    return O[:,None,:]+(S[:,None,:]*corners)@A.transpose(0,2,1)
def realize():
    rec,keys=raw()
    g,m,O,S,A=[np.array(p)for p in zip(*rec)]
    K=dict(keys)
    scales=np.ones(3)
    # 将外包络精确归到实物四项公布值。无斜切，采用各件的正交旋转分解。
    adj=np.ones((len(g),3)); mouth=g==1
    for n in range(9):
        P=vertices(O,S,A)
        lo,hi=P.min((0,1)),P.max((0,1))
        dims=hi-lo
        f=ar([165,87,90])/dims
        B=P[mouth].reshape(-1,3)
        fl=42/np.ptp(B[:,2])
        if max(abs(f-1))<1e-8 and abs(fl-1)<1e-8:break
        adj[:]=f
        adj[mouth,2]=fl
        O=O*adj
        M=adj[:,:,None]*A
        u,d,v=np.linalg.svd(M)
        R=u@v
        S*=np.einsum('ijk,ijk->ik',R,M)
        A=R
        for k,p in K.items():K[k]=p*[f[0],f[1],fl if k in ('口心','下唇') else f[2]]
        scales*=f
    off=ar([lo[0],lo[1],(lo[2]+hi[2])*.5])
    if __name__=='__main__':print('shape',len(g),np.bincount(g),dims,np.ptp(B[:,2]),scales,off)
    assert abs(dims-[165,87,90]).max()<.0001 and abs(42-np.ptp(B[:,2]))<.0001
    assert abs(np.linalg.det(A)-1).max()<1e-6 and S.min()>.2
    return g,m,O-off,S,A,{k:p-off for k,p in K.items()}
if __name__=='__main__':
    g,m,O,S,A,keys=realize()
    print({k:np.round(x,2).tolist()for k,x in keys.items()})
