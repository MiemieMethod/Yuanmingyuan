from baroque import *
from fountainfit import comps
from rotundafit import diffs
def matrix(d):
    b,g,m,p,s,q=map(np.array,zip(*d['rows']))
    h=s.astype('f4').astype('d')/2
    A=Rotation.from_quat(q.astype('f4').astype('d')).as_matrix()
    c=np.array(d['anchors'])[b]+p.astype('f4').astype('d')+(A@h[...,None]).squeeze(-1)
    r=A.transpose(0,2,1)
    ext=(abs(A)@h[...,None]).squeeze(-1)
    L=c-ext;U=c+ext
    return b,g,m,c,h,r,L,U
def inside(b,g,m,c,h,r,L,U):
    idx=np.flatnonzero(g>=0)
    pts=np.array([q[:3]for q in cells()if q[-1]=='barrier'],dtype=float)
    a=np.array(np.meshgrid(*[np.linspace(.0001,.9999,5)]*3)).reshape(3,-1).T
    b=(pts[:,None,:]+a[None,:,:]).reshape(-1,3)
    from scipy.spatial import cKDTree
    tree=cKDTree(b)
    valid=np.zeros(len(b),'?')
    for j in idx:
        t=tree.query_ball_point(c[j],np.linalg.norm(h[j])+.001)
        if not t: continue
        t=np.array(t)
        t=t[(~valid[t])&np.all((b[t]>=L[j]-.00006)&(b[t]<=U[j]+.00006),axis=1)]
        t=t[np.all(abs((b[t]-c[j])@r[j].T)<=h[j]+.00006,axis=1)]
        valid[t]=True
    q=pts[~valid.reshape(-1,len(a)).all(1)]
    return len(pts),len(b),q
def passage(M,paths,actual=True):
    b,g,m,c,h,r,L,U=M
    # 除逐脚位外，检查水平移动扫过的空间。上半级先抬脚，下半级过边后再落脚。
    boxes=[];points=[]
    def add(x,y,z,dx=0,dz=0):
        points.append([x,y,z]);boxes.append([.3+abs(dx)*.5,.9,.3+abs(dz)*.5])
    for row in paths:
        for path in row['paths']:
            prev=None
            for x,y,z in path:
                if not(4139<=x<=4269 and 655<=z<=731):prev=None;continue
                add(x+.5,y+.9,z+.5)
                if prev:
                    i,j,k=prev
                    add((x+i+1)*.5,max(y,j)+.9,(z+k+1)*.5,x-i,z-k)
                prev=x,y,z
    p=V(points);q=V(boxes);S=len(c)
    C=np.concatenate((c,p));H=np.concatenate((h,q));R=np.concatenate((r,np.broadcast_to(I,(len(p),3,3))))
    cand=[]
    for j,(a,d)in enumerate(zip(p,q)):
        t=np.flatnonzero(np.all((U>a-d+.00001)&(L<a+d-.00001),axis=1))
        cand.extend((int(i),S+j)for i in t)
    bad=[]
    if cand:
        i,j=np.array(cand).T;err=diffs(i,j,C,H,R)
        for k in np.flatnonzero(err<-.00006):bad.append([int(i[k]),np.round(C[j[k]],4).tolist(),float(-err[k])])
    return len(points),bad
def external(A,W):
    b,g,m,c,h,r,L,U=A
    X,Y,Z=map(np.array,W)
    load=len(c)
    lo=X-(abs(Z)*Y[:,:,None]).sum(1)
    hi=2*X-lo
    pairs=[]
    for j in np.flatnonzero(((lo<U.max(0))&(hi>L.min(0))).all(1)):
        pairs.extend((i,load+j)for i in np.flatnonzero(np.all((L<hi[j])&(U>lo[j]),axis=1)))
    if pairs:
        a,d=np.array(pairs).T
        sep=diffs(a,d,np.vstack((c,X)),np.vstack((h,Y)),np.vstack((r,Z)))
        assert np.min(sep)>-.00004,(float(np.min(sep)),pairs[int(np.argmin(sep))])
    return [len(X),len(pairs)]

def neighborhood(A,master):
    # 相邻原版体素采用 Mojang 脚下碰撞廓，斜向体先包围球再作十五轴分离测试。
    from walkshape import catalog
    from scipy.spatial import cKDTree
    b,g,m,c,h,r,L,U=A
    skip={tuple(q[:3])for q in cells()};shapes=catalog();records=[]
    for k in (1,-1):
        for x in [OX+k*v for v in range(32,58)]:
            for z in range(676,714):
                for y in range(68,91):
                    if (x,y,z)in skip:continue
                    v=int(master[z%512,y-LOW,x%512])
                    if NAME[v]in ('air','cave_air'):continue
                    for e1,e2,e3,e4,e5,e6 in shapes[v]:
                        lo=V([x+e1,y+e2,z+e3]);hi=V([x+e4,y+e5,z+e6])
                        records.append(((lo+hi)/2,(hi-lo)/2,I,(x,y,z,NAME[v])))
    X,H,R,meta=zip(*records)
    X,H,R=map(np.array,(X,H,R));n=len(g);pairs=[]
    for j,t in enumerate(cKDTree(X).query_ball_point(c,np.linalg.norm(h,axis=1)+np.linalg.norm(H,axis=1).max()+.0001)):
        if t:
            u=np.array(t)
            u=u[np.all((X[u]-H[u]<U[j]+.001)&(X[u]+H[u]>L[j]-.001),1)]
            pairs.extend((j,n+i)for i in u)
    a,d=np.array(pairs).T
    sep=diffs(a,d,np.vstack((c,X)),np.vstack((h,H)),np.vstack((r,R)))
    bad=np.flatnonzero(sep<-.00006)
    assert not len(bad),[(int(a[i]),meta[d[i]-n],float(sep[i]))for i in bad[:8]]
    ground=[];contacts=[]
    for k in range(4):
        y=int(round(anchors[k][1]+.1));o=V(anchors[k])
        touch=(b[a]==k)&(abs(sep)<.00006)&(abs(L[a,1]-y)<.00005)
        stones=sorted(set(meta[d[i]-n]for i in np.flatnonzero(touch)if meta[d[i]-n][1]==y-1))
        assert len(stones)>16 and all(any(s*(x-o[0]+.5)>1 for x,y,z,b0 in stones)for s in pair)
        assert {e[3]for e in stones}<={'smooth_quartz','quartz_block','smooth_sandstone','cut_sandstone','polished_diorite','smooth_stone'},set(e[3]for e in stones)
        ground.append(stones);contacts.append(len(stones))
    return [len(X),len(pairs),len(bad)],ground,contacts
def onstone(M,V0):
    # 把实际浮点变换映射到底面，在每个整格上求相交面积，连挑线的尖角也计算。
    from shapely.geometry import MultiPoint,box
    from math import floor,ceil
    b,g,m,c,h,r,L,U=M
    rows=[];counts=Counter();areas=Counter()
    for j in np.flatnonzero(np.abs(L[:,1]-np.where(b<2,DECK,TOP))<.00001):
        y=round(L[j,1])-1
        a=h[j]*np.array(np.meshgrid(*[[-1,1]]*3)).reshape(3,-1).T
        p=MultiPoint(((a@r[j])+c[j])[:,::2]).convex_hull
        x0,z0,x1,z1=p.bounds
        area=0.
        for x in range(floor(x0),ceil(x1)):
            for z in range(floor(z0),ceil(z1)):
                q=p.intersection(box(x,z,x+1,z+1)).area
                if q<.000001:continue
                w=NAME[V0[z%512,y-LOW,x%512]]
                assert w in {'cut_sandstone','smooth_quartz','smooth_sandstone','quartz_block','polished_diorite','smooth_stone'},(j,x,y,z,w,q)
                area+=q;counts[w]+=1;areas[w]+=q
        assert abs(area-p.area)<.00001
        rows.append([int(j),int(b[j]),int(y),round(area,6),round(p.area,6)])
    assert len(rows)==32,len(rows)
    return dict(profiles=rows,contacts=counts,areas={k:round(v,6)for k,v in areas.items()})
def openings(A,index):
    # 对人身高内有体积的全部装饰，测最小横向间距（包括开扇五金）。
    b,g,m,c,h,r,L,U=A
    f=Facade();f.place(index);M=f.A
    sel=(b==index)&(L[:,1] < f.base[1]+1.9)
    mid=(c[sel]-f.base)@M
    rad=(abs((r[sel]@M).transpose(0,2,1))@h[sel,...,None]).squeeze(-1)
    low=mid-rad;high=mid+rad
    assert np.all((low[:,0]>1.)|(high[:,0]<-1.))
    out=[-float(high[high[:,0]<0,0].max()),float(low[low[:,0]>0,0].min())]
    assert min(out)>(1.73 if index<2 else 1.2),out
    return dict(left=round(out[0],5),right=round(out[1],5),clear=round(sum(out),5))
def verify():
    check()
    d=json.loads(model.read_text('utf8'))
    assert d==assemble() and measure(d)==proofile.read_text('ascii')
    A=matrix(d);b,g,m,c,h,r,L,U=A
    parts=len(b)
    assert parts==9862 and len({ident(j)for j in range(parts)})==parts and len(d['marks'])==52
    assert sorted(set(g))==list(range(21))and np.isfinite(c).all()and min(h.ravel())>.001
    for key,t,group in d['marks']:
        ix=(b==t)&(g==group);pos=V(d['features'][key])
        assert np.all(pos>L[ix].min(0)-.031) and np.all(pos<U[ix].max(0)+.031),(key,pos,L[ix].min(0),U[ix].max(0))
    count,link,*_=comps(c,h,r,2e-6)
    assert count==4
    checks=[];clear=[]
    for j,(w,y)in enumerate(dimensions):
        sel=b==j;pt=V(anchors[j])
        assert len(set(link[sel]))==1
        low=L[sel].min(0)-pt;top=U[sel].max(0)-pt
        assert np.all(low>=[-w/2,-.00001,-w/2])and np.all(top<=[w/2,y,w/2]),(j,low,top)
        assert abs(low[1]-.1)<.00001
        assert sum(sel)==(4104 if j<2 else 827)
        checks.append(int(sum(sel)));clear.append(openings(A,j))
    fixed=json.loads((reference/'paving.json').read_text('utf8'))
    master=load_region(8,1,CACHE/'lettergrid')
    assert len(cells())==1344 and len(fixed)==96
    for x,y,z,w in fixed:assert sid(w)==master[z%512,y-LOW,x%512]
    for x,y,z,w,e in cells():assert sid(e)==master[z%512,y-LOW,x%512]
    phys,total,bad=inside(*A)
    assert phys==576 and total==72000 and not len(bad)
    routes=json.loads((work.parent/'walk-all.json').read_text('utf8'))
    close=[p for p in routes if any(4139<=x<=4269 and 655<=z<=731 for x,y,z in p['paths'][0])]
    assert {724,725}<={e['no']for e in close}
    num,bad=passage(A,close)
    assert num>=1124 and not bad,(num,bad[:8])
    around={k:external(A,matrix(json.loads((tab/(k+'.json')).read_text('utf8')))[3:6])for k in ['screen','urn','obelisk','spires','hunt','cascade']}
    around['grid'],ground,contacts=neighborhood(A,master)
    sha=hashlib.sha256(proofile.read_bytes()).hexdigest()
    val=dict(parts=parts,physical=phys,samples=total,substitutions=len(cells()),checks=checks,components=count,paving=len(fixed),openings=clear,stone=onstone(A,master),
        walks=[p['no']for p in close],passage=num,ground=ground,contacts=contacts,around=around,features=len(d['marks']),
        groups=dict(zip(groups,np.bincount(g).tolist())),names=dict(zip(labels,np.bincount(b).tolist())),maximum=tidy(U.max(0)),minimum=tidy(L.min(0)),rows=sha)
    save(work/'fit.json',val)
    print('PASS baroque fit',parts,phys,total,num,checks,around,sha,contacts,clear)
if __name__=='__main__':verify()
