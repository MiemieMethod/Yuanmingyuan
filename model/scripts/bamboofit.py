"""以局部方块和原版碰撞外形复核每片竹件是否落在实体上，按门洞投影排除穿过行者。"""
from bamboogold import *
from volume import Volume
from walkshape import catalog
from rotundafit import diffs
from collections import defaultdict
from scipy.spatial import cKDTree
def fit(debug=False):
    check()
    g=repeat()
    assert json.loads(model.read_text('utf8'))==g
    c,h,r=[],[],[]
    for k,a,m,p,s,q in g['rows']:
        mat=ship.matrix(q)
        c.append(np.array(origins[k])+p+mat@(np.array(s)/2))
        h.append(np.array(s)/2)
        r.append(mat.T)
    n=len(c)
    bounds=(3693,68,672,3788,88,695)
    v=Volume(*bounds)
    shape=catalog()
    for z,y,x in np.argwhere(v.grid!=0):
        p=np.asarray([x+3693,y+68,z+672])
        if v.block(*p)in ('air','water','bubble_column','lava','ladder','light','barrier','cave_air','magma_block','cobweb','fire','soul_fire'):continue
        for bb in shape[int(v.grid[z,y,x])]:
            mn,mx=np.array(bb).reshape(2,3)
            c.append(p+(mn+mx)*.5)
            h.append((mx-mn)*.5)
            r.append(np.eye(3))
    c,h,r=map(np.array,[c,h,r])
    ext=(np.abs(r)*h[:,:,None]).sum(1)
    low=c-ext;high=c+ext
    tree=cKDTree(c)
    L=tree.query_ball_point(c[:n],np.max(ext[:n],axis=1)+np.max(ext)+.0001,p=np.inf)
    a=np.repeat(np.arange(n),[len(s)for s in L])
    b=np.hstack(L)
    keep=(a<b)&np.all((high[a]+.00002>=low[b])&(high[b]+.00002>=low[a]),axis=1)
    a,b=a[keep],b[keep]
    gap=diffs(a,b,c,h,r)
    link=defaultdict(set)
    for i,j in zip(a[gap<=.00002],b[gap<=.00002]):
        j=min(j,n);link[i].add(j);link[j].add(i)
    seen=set()
    def connected(start):
        todo=[start];res=[]
        while todo:
            t=todo.pop()
            if t not in seen:
                seen.add(t);todo.extend(link[t]);res.append(t)
        return sorted(res)
    attached=connected(n)
    lost=[]
    for i in range(n):
        if i in seen:continue
        s=connected(i)
        lost.append([len(s),i,g['rows'][i][:3],c[i].round(3).tolist(),[round(float(-p),3)for p in (low[i][2],high[i][2])]])
    print('Network',len(attached)-1,'of',n,'solids',len(c)-n,'bearing',len(link[n]),'groups lost',len(lost))
    if lost:
        print(Counter((a,k,l,m)for a,i,(k,l,m),p,q in lost))
        print(*[w for w in lost if w[2][0]in (1,3,7)][:32],sep='\n')
    clean=[]
    for x,z,s,t in wings:
        front=float(z-s)
        for j in range(-1,2):
            a=[x+j+.2,69.5,front-1]
            b=[x+j+.8,71.33,front+.55]
            assert not np.any(np.all(np.minimum(high[:n],b)>np.maximum(low[:n],a),axis=1)),(x,j)
            clean.append([x+j,front])
    if not debug:
        assert not lost
        (work/'fit.json').write_text(json.dumps(dict(parts=n,supported=len(attached)-1,bearings=len(link[n]),contacts=sum(len(x)for x in link.values())//2,doors=clean,volume=v.report()),indent=1),'utf8')
    return lost
if __name__=='__main__':fit(len(sys.argv)>1)
