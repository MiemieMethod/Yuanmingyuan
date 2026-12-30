"""对实际水格求曲线。石岸为边界，取流函数中线示意。速度和方向是假设。"""
from lanplate import *
import scipy.ndimage as nd
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import spsolve
from scipy.interpolate import CubicSpline
import contourpy
import shapely as sh
from compose import load_region
from anvil import LOW
from blockstates import WATER,AIR,NAME,PROP

def volume():
    A=load_region(3,2,CACHE/'lettergrid')
    t=A[1274-1024:1314-1024,69-LOW,1715-1536:1739-1536]
    code,n=nd.label(t==WATER)
    k=code[1292-1274,1729-1715]
    assert k>0
    z,x=np.where(code==k)
    above=A[1274+z-1024,70-LOW,1715+x-1536]
    assert len(z)==155
    wet=[(int(u)+1715,int(v)+1274)for u,v in zip(x,z)]
    boards=[]
    for i,t in enumerate(above):
        if t==AIR:continue
        assert NAME[t]=='spruce_trapdoor' and PROP[t]['open']=='false' and PROP[t]['half']=='bottom'
        boards.append(wet[i])
    assert set(boards)=={(1717,1300),(1718,1300),(1725,1304),(1724,1307),(1725,1307)}
    return wet,boards

def arc(x):
    return np.r_[0,np.cumsum(np.linalg.norm(np.diff(x,axis=0),axis=1))]
def trace(wet,board,step=24,margin=.30,smoothing=.165):
    check()
    poly=sh.unary_union([sh.box(x,z,x+1,z+1) for x,z in wet])
    assert poly.geom_type=='Polygon' and not poly.interiors
    a=np.arange(1716*step,1738*step)/step+.5/step
    c=np.arange(1275*step,1313*step)/step+.5/step
    ok=sh.contains_xy(sh.buffer(poly,-margin),a[None,:],c[:,None])
    edge,=cv2.findContours(ok.astype('uint8'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0]
    edge=edge.reshape(-1,2)
    border=np.stack([a[edge[:,0]],c[edge[:,1]]],axis=1)
    p=np.argmin(np.linalg.norm(border-[1737.,1279.46],axis=1))
    q=np.argmin(np.linalg.norm(border-[1734.,1311.54],axis=1))
    p,q=sorted([int(p),int(q)])
    b=np.zeros_like(ok,float)
    x,y=edge[p:q].T
    b[y,x]=1
    free=ok.copy()
    free[edge[:,1],edge[:,0]]=False
    y,x=np.nonzero(free)
    n=len(x)
    index=np.full(ok.shape,-1,'i4')
    index[y,x]=np.arange(n)
    rows=[];cols=[];rhs=np.zeros(n)
    for dx,dy in [(0,1),(1,0),(-1,0),(0,-1)]:
        v=index[y+dy,x+dx]
        assert ok[y+dy,x+dx].all()
        rows.extend(np.where(v>=0)[0])
        cols.extend(v[v>=0])
        rhs+=b[y+dy,x+dx]
    m=csr_matrix((-np.ones(len(rows)),(rows,cols)),shape=(n,n))
    m.setdiag(4.)
    u=spsolve(m,rhs)
    residual=float(abs(m@u-rhs).max())
    assert residual<1e-9 and u.min()>=-.0000001 and u.max()<=1.0000001
    b[y,x]=u
    field=np.ma.masked_array(b,~ok)
    lines=contourpy.contour_generator(x=a,y=c,z=field).lines(.5)
    line,=lines
    if line[0,1]>line[-1,1]:line=line[::-1]
    assert line[0,1]<1280 and line[-1,1]>1311
    t=arc(line)
    t,unique=np.unique(t,return_index=True)
    l=np.arange(.13,t[-1]-.13,.015625)
    path=np.stack([np.interp(l,t,line[unique,k])for k in (0,1)],axis=1)
    # 模拟杯身对急折的迟滞，随后逐段复核转折处水平净距。
    bend=nd.gaussian_filter1d(path,smoothing*64,axis=0,mode='nearest')
    run=arc(bend)
    dist=sh.distance(sh.points(bend),poly.boundary)
    print('domain',len(wet),n,len(edge),residual,'length',run[-1],'width',dist.min(),bend[np.argmin(dist)])
    assert dist.min()>.275
    cuts=[(1729.,1292.),(1725.,1304.5),(1717.85,1300.5),(1724.7,1307.5)]
    for x,z in cuts:
        k=np.argmin(np.linalg.norm(bend-[x,z],axis=1))
        print('transit',k,round(float(run[k]),3),bend[k])
    if pilot:
        img=np.full((*ok.shape,3),[238,233,218],'u1')
        img[sh.contains_xy(poly,a[None,:],c[:,None])]=[164,193,199]
        img[ok]=(np.array([50,113,124])+b[ok,None]*[25,56,32]).astype('u1')
        grid=lambda x,z:(int((x-1716)*step),int((z-1275)*step))
        for x,z in board:cv2.rectangle(img,grid(x,z),grid(x+1,z+1),(128,86,51),-1)
        cv2.polylines(img,[np.array([grid(*q) for q in bend],'i4')],False,(250,225,158),max(step//6,1),cv2.LINE_AA)
        Image.fromarray(img).save(work/'water.png')
    return poly,bend,run,dist,n,residual
if __name__=='__main__':trace(*volume())
