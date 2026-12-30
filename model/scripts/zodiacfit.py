"""西池十二座像与原版地基的接触分析，并从装写的角点独立反量。"""
from zodiacart import *
from volume import Volume
from walkshape import catalog
from rotundafit import diffs
from collections import defaultdict
from scipy.spatial import cKDTree
from scipy.optimize import lsq_linear

def boxed(rows):
    c,h,r=[],[],[]
    for k,a,m,p,s,q in rows:
        mat=ship.matrix(q)
        c.append(np.array(origins[k])+p+mat@(np.array(s)/2))
        h.append(np.array(s)/2)
        r.append(mat.T)
    return c,h,r
def solids(c,h,r,v):
    shape=catalog()
    for z,y,x in np.argwhere(v.grid!=0):
        p=np.asarray([x+v.bounds[0],y+v.bounds[1],z+v.bounds[2]])
        if v.block(*p)in ('air','water','bubble_column','lava','ladder','light','barrier','cave_air','magma_block','cobweb','fire','soul_fire'):continue
        for bb in shape[int(v.grid[z,y,x])]:
            mn,mx=np.array(bb).reshape(2,3)
            c.append(p+(mn+mx)*.5)
            h.append((mx-mn)*.5)
            r.append(np.eye(3))
def pts(i,j,c,h,r):
    hi=np.r_[h[i],h[j]]
    M=np.c_[r[i].T,-r[j].T]
    sol=lsq_linear(M,c[j]-c[i],bounds=(-hi,hi),method='bvls',tol=1.e-12)
    d=sol.x
    return c[i]+r[i].T@d[:3],c[j]+r[j].T@d[3:]
def analysis(rows,c,h,r):
    n=len(rows)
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
        j=min(j,n)
        link[int(i)].add(int(j));link[int(j)].add(int(i))
    seen=set()
    def connected(start):
        todo=[start];res=[]
        while todo:
            t=todo.pop()
            if t not in seen:
                seen.add(t);todo.extend(link[t]);res.append(t)
        return sorted(res)
    attached=connected(n)[:-1];lost=[]
    ptr=set(attached)
    for i in range(n):
        if i in seen:continue
        part=connected(i)
        lost.append(part)
    return attached,lost,len(link[n]),low,high
def bridge(rows,c,h,r,info):
    attached,lost,count,low,high=info
    if not lost:return []
    c,h,r=map(np.array,[c,h,r])
    attached=set(attached);n=len(rows)
    comp={j:k for k,s in enumerate(lost) for j in s}
    A=[];B=[]
    for u,j in comp.items():
        k=rows[u][0]
        retain=np.array([i for i,x in enumerate(rows) if x[0]==k and x[1]<9 and comp.get(i,-1)!=j])
        d=np.linalg.norm(np.maximum(0,np.maximum(low[retain]-high[u],low[u]-high[retain])),axis=1)
        keep=retain[d<=d.min()+.15]
        A.extend([u]*len(keep));B.extend(keep)
    A=np.array(A);B=np.array(B)
    D=diffs(A,B,c,h,r)
    # 从已经落地的最大连通部分出发，每次只补最短一段。
    allsol=[]
    done=set()
    while len(done)<len(lost):
        ix=[i for i,(u,j)in enumerate(zip(A,B)) if u not in attached and j in attached]
        if not ix:raise ValueError([p for p in lost if p[0] not in attached])
        sel=min(ix,key=lambda i:D[i])
        u,j=int(A[sel]),int(B[sel])
        x,y=pts(u,j,c,h,r)
        size=np.linalg.norm(x-y)
        k=rows[u][0];origin=v(origins[k]);num=len(lost[comp[u]])
        allsol.append([round(float(size),6),num,k,u,rows[u][1:3],j,rows[j][1:3],tidy(x-origin),tidy(y-origin)])
        attached.update(lost[comp[u]])
        done.add(comp[u])
    return sorted(allsol,reverse=True)
def measure(g):
    out=[]
    for k,spec in enumerate(g['figures']):
        xyz=np.vstack([ship.corner(p,s,q) for j,a,m,p,s,q in g['rows'] if k==j and 5<=a<=8])
        R=rot(y=spec['azimuth'])
        dim=np.ptp(xyz@R.T,axis=0)*50
        for label,col in [('length',2),('height',1)]:
            cm=animals[k]['measuredCm'][label]
            if cm:
                assert abs(cm-dim[col])<.0001,(k,label,cm,dim)
                out.append([k,label,cm,round(float(dim[col]),6)])
    assert len(out)==10
    return out
def trajectory(g,rows,c,h,r):
    c,h,r=map(np.asarray,(c,h,r))
    ext=(np.abs(r)*h[:,:,None]).sum(1)
    low=c-ext;high=c+ext
    tree=cKDTree(c)
    results=[]
    for k,arc in enumerate(g['arcs']):
        p,q=v(arc['start']),v(arc['end'])
        path=np.array([jet_point(p,q,t,arc['apex'])for t in np.linspace(0,1,751)])
        L=tree.query_ball_point(path,np.max(ext)+.12,p=np.inf)
        a=np.repeat(np.arange(len(path)),[len(s)for s in L]);b=np.hstack(L).astype(int)
        keep0=np.all((low[b]-.12<=path[a])&(high[b]+.12>=path[a]),axis=1)
        a,b=a[keep0],b[keep0]
        d=np.abs(np.einsum('ijk,ik->ij',r[b],path[a]-c[b]))-h[b]
        dist=np.linalg.norm(np.maximum(0,d),axis=1)
        hits=sorted(set((rows[i][0],rows[i][1],rows[i][2])if i<len(rows)else(-1,-1,'solid')for i in b[dist<=.0001]))
        hitsfar=sorted(set((rows[i][0],rows[i][1],rows[i][2])if i<len(rows)else(-1,-1,'solid')for i in b[(dist<.029)&(a>=6)&(a<748)]))
        maxa=max(a[dist<.001],default=-1)
        minp=min(dist[a==0],default=10)
        if hitsfar or hits or minp>.014:print('Jet',k,round(minp,4),'last inside',maxa,hits,'near',hitsfar)
        results.append(dict(seat=k,originGap=round(float(minp),6),lastInside=int(maxa),collisions=hitsfar,points=len(path)))
    assert all(a['originGap']<.004 and a['lastInside']<=1 and not a['collisions'] for a in results)
    return results
def inspect(g):
    check()
    rows=[t for t in g['rows'] if t[1]!=10]
    c,h,r=boxed(rows)
    vol=Volume(3861,68,621,3895,79,676)
    solids(c,h,r,vol)
    arcs=trajectory(g,rows,c,h,r)
    info=analysis(rows,c,h,r)
    print('Network',len(info[0]),len(rows),'contact',info[2],'lost',len(info[1]),flush=True)
    segments=bridge(rows,c,h,r,info)
    if segments:
        keep(directory/'loose.json',segments)
        for d,n,k,u,l,j,b,x,y in segments[:30]:
            print(d,n,animals[k]['name'],u,*l,'->',j,*b,np.round(rot(y=[112,67,118,68,128,60,119,63,124,57,123,61][k])@x,3))
    sizes=measure(g)
    print('checked lengths',len(sizes))
    return segments,dict(bounds=vol.report(),arcs=arcs,dimensions=sizes,rows=len(rows),anchored=len(info[0]),contacts=info[2])
if __name__=='__main__':
    g=json.loads(model.read_text('utf8'))
    assert g==json.loads(json.dumps(setout()))
    segments,report=inspect(g)
    if not segments:keep(directory/'fit.json',report)
    if '--inspect'not in sys.argv:assert not segments
