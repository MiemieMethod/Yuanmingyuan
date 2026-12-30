"""实走脚位与流觞视线。按落脚点视高 1.62，石屏和羽觞分开测。"""
from lanmotion import *
from walkshape import Walkable,catalog
from math import atan2,hypot,degrees
X,Y,Z=1704,61,1264
bounds=[X,Y,Z,1758,94,1337]
def grid():
    return load_region(3,2,CACHE/'lettergrid')[Z-1024:bounds[5]-1024,Y-LOW:bounds[4]-LOW,X-1536:bounds[3]-1536].copy()
def testgrid(img):
    return Walkable(img,X,Z,Y)
def visible(img,eye,goals):
    # 逐个小格对相交盒作连续射线截取。透明水面不阻挡。格边擦线保守计入遮挡。
    a=np.asarray(eye,float);tg=np.array(goals,float)
    u=tg-a
    blocks=[]
    for i in [0,1,2]:
        lo=max(int(min(a[i],tg[:,i].min()))-1,bounds[i])
        hi=min(int(max(a[i],tg[:,i].max()))+2,bounds[i+3])
        blocks.append((lo,hi))
    (x,l),(y,m),(z,n)=blocks
    cut=img[z-Z:n-Z,y-Y:m-Y,x-X:l-X]
    mask=(cut!=AIR)&(cut!=WATER)
    s=[]
    for dz,dy,dx in zip(*np.nonzero(mask)):
        b=cut[dz,dy,dx]
        for v in catalog()[b]:
            s.append((v[0]+x+dx,v[1]+y+dy,v[2]+z+dz,v[3]+x+dx,v[4]+y+dy,v[5]+z+dz))
    if not s:return np.ones(len(tg),dtype=bool)
    s=np.array(s)
    front=np.zeros((len(tg),len(s)))
    back=np.ones_like(front)
    for i in range(3):
        v=np.where(abs(u[:,i])<1e-10,1e-10,u[:,i])[:,None]
        lo=(s[None,:,i]-a[i])/v
        hi=(s[None,:,i+3]-a[i])/v
        front=np.maximum(front,np.minimum(lo,hi))
        back=np.minimum(back,np.maximum(lo,hi))
    return ~(front<back-1.e-8).any(axis=1)
def look(row,img,pos):
    key,name,foot,aim,note=row
    x,y,z=foot;eye=[x+.5,y+1.62,z+.5]
    w=testgrid(img);air=next((b-y for a,b in w.at(x,z)if abs(a-y)<.00001),None)
    assert air is not None and air>1.8 and abs(foot[1]-70)<=1.,(key,foot,air)
    delta=np.array(aim)-eye;dx,dy,dz=delta
    assert visible(img,eye,[aim])[0],(key,eye,aim)
    near=np.linalg.norm(pos[:,2:5]-eye,axis=1)<7.5
    show=np.zeros(len(pos),bool)
    show[near]=visible(img,eye,pos[near,2:5]+[0,.035,0])
    facing=np.sum((pos[:,2:5]-eye)*delta,axis=1)/(np.linalg.norm(delta)*np.linalg.norm(pos[:,2:5]-eye,axis=1))
    show &=facing>.87
    runs=[]
    for inds in np.split(np.where(show)[0],np.where(np.diff(np.where(show)[0])>1)[0]+1):
        if len(inds)>1:runs.append([int(inds[0]),int(inds[-1])])
    return dict(key=key,name=name,foot=foot,eye=eye,aim=aim,note=note,runs=runs,
            yaw=round(-degrees(atan2(dx,dz)),2),pitch=round(-degrees(atan2(dy,hypot(dx,dz))),2))
def readanim():
    return np.array(json.loads((work/'anim.json').read_text('utf8'))['rows'])
def stations(img,a):
    pairs=json.loads((assets/'spots.json').read_text('utf8'))
    out=[];window=[]
    for k,n,f,i,s in pairs:
        key=i if type(i)==int else (167 if k=='seat'else None)
        target=(a[i,2:5]+[0,.035,0]).round(5).tolist()if type(i)==int else i
        t=look([k,n,f,target,s],img,a)
        if key is not None:
            span=next(r for r in t['runs']if r[0]<=key<=r[1])
            assert span[1]-span[0]>=3
            t.update(frame=key,start=span[0],end=span[1])
            window.append(k)
        out.append(t)
    assert len(out)==14 and len(window)==12
    for j,k in enumerate(['south','north']):
        # 每一格地图中心与四角内缩 1/32 处，从选定脚位都应能看见。
        z=1294.01 if j==0 else 1292.99
        sets=[(x+u,y+v,z)for x in range(1723,1726)for y in range(71,75)for u,v in [(.5,.5),(.032,.032),(.032,.968),(.968,.032),(.968,.968)]]
        t=visible(img,out[j]['eye'],sets)
        assert t.all(),(k,t.sum(),np.array(sets)[~t][:3])
        out[j]['rays']=int(t.sum())
    return out
if __name__=='__main__':
    p=stations(grid(),readanim())
    save(work/'stations.json',p)
    print('PASS sight lines',len(p),[len(t['runs'])for t in p])
