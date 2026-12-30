"""分离轴定理验算。检测到各个细件沿相交件链能到达真实块。"""
from rotunda import *
from rotundabase import load_region,NAME,LOW
import view
from collections import defaultdict
import itertools
def _axes(A,B):
    allaxes=np.concatenate((A,B,np.cross(A[:,:,None,:],B[:,None,:,:]).reshape((-1,9,3))),axis=1)
    # 平行边的叉积为零，无方向。以已有的第一根单位轴代替该候选，
    # 否则判定相交时零投影会把负的穿入量抬到零。
    norms=np.linalg.norm(allaxes,axis=2,keepdims=True)
    return np.where(norms>1.e-9,allaxes/np.maximum(1.e-12,norms),A[:,0:1,:])
def diffs(a,b,c,h,r):
    axes=_axes(r[a],r[b])
    def project(m):
        return (np.abs(axes@r[m].transpose(0,2,1))*h[m,None,:]).sum(2)
    delta=(c[b]-c[a])[:,None,:]
    return (np.abs((axes*delta).sum(2))-project(a)-project(b)).max(1)
def fit(debug=False):
    check()
    g=template()
    rows=g['geometry']
    c,h,r=[],[],[]
    for layer,m,p,s,q in rows:
        a=ship.matrix(q)
        c.append(np.array(origin)+p+a@(np.array(s)/2))
        h.append(np.array(s)/2)
        r.append(a.T)
    n=len(rows)
    grid=load_region(6,0,CACHE/'lettergrid')
    solids=defaultdict(list)
    sub=grid[475:490,69-LOW:97-LOW,3495%512:3506%512]
    for i,*dim in view.geometry(np.unique(sub))[1]:
        solids[int(i)].append(dim)
    for z,y,x in np.argwhere(sub!=0):
        sid=int(sub[z,y,x])
        if NAME[sid]in {'barrier','air','cave_air','light','structure_void','void_air','water'}:continue
        p=np.asarray([x+3495,y+69,z+475])
        for line in solids.get(sid,[[0.,0.,0.,1.,1.,1.]]):
            mn,mx=np.asarray(line).reshape((2,3))
            c.append(p+(mn+mx)*.5)
            h.append((mx-mn)*.5)
            r.append(np.eye(3))
    c=np.asarray(c);h=np.asarray(h);r=np.asarray(r)
    extents=(np.abs(r)*h[:,:,None]).sum(1)
    low=c-extents;high=c+extents
    a,b=np.where(np.all(np.minimum(high[:n,None],high[None])-np.maximum(low[:n,None],low[None])>=-2.e-5,axis=2))
    a,b=a[a<b],b[a<b]
    gap=diffs(a,b,c,h,r)
    direct=defaultdict(set)
    for i,j in zip(a[gap<=2.e-5],b[gap<=2.e-5]):
        direct[i].add(min(j,n))
        direct[min(j,n)].add(i)
    def flood(start,visited):
        todo=[start];gather=set()
        while todo:
            t=todo.pop()
            if t not in visited:
                visited.add(t);gather.add(t)
                todo.extend(direct[t])
        return gather
    visited=set();linked=flood(n,visited)
    missed=[]
    for i in range(n):
        if i not in visited:
            grp=sorted(flood(i,visited))
            missed.append([len(grp),i,rows[i][:2],np.round(c[i]-origin,4).tolist()])
    print('Contact',n,len(linked)-1,len(direct[n]),'missed',len(missed),[m for m in missed[:20]])
    if debug or not missed:
        # 路径中心为格心。屏障脚位同样考虑 0.6 格宽的玩家，保留前方地图 1/16 格。
        bounds=[]
        for idx in range(len(layers)):
            which=np.array([i for i,row in enumerate(rows)if row[0]==idx])
            box=[low[which].min(0),high[which].max(0)]
            bounds.append(np.round(box,6).tolist())
        ab=min(486.5-.3-high[i,2]for i in range(n)if low[i,1]<73)
        print('front',ab)
        assert ab>.02
        stats=dict(parts=n,checked=len(gap),contact=int((gap<=2.e-5).sum()),attached=len(direct[n]),reached=len(linked)-1,
            frontClearance=round(float(ab),6),bounds=bounds,groups=layers,numbers=[sum(1 for row in rows if row[0]==i)for i in range(len(layers))])
        if not missed:
            (work/'fit.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),'utf8')
    if not debug:assert not missed
if __name__=='__main__':
    import sys
    fit(len(sys.argv)>1)
