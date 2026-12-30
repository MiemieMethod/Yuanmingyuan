from obelisk import *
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
    from walkshape import catalog
    from scipy.spatial import cKDTree
    # 从实际碰撞箱取样。倒阶的上半面和内侧竖面分开核，每箱125点。
    pts=[];boxofs=[]
    rules=catalog()
    for x,y,z,old,after in cells():
        if after=='air':continue
        bounds=rules[sid(after)]
        assert len(bounds)==(1 if after=='barrier' else 2),(after,bounds)
        boxofs.extend([((x,y,z),q)for q in bounds])
        pts.append((x,y,z))
    a=np.array(np.meshgrid(*[[.0001,.25,.5,.75,.9999]]*3)).reshape(3,-1).T
    bottom=np.array([V(u)+V(q[:3])for u,q in boxofs])
    extent=np.array([V(q[3:])-V(q[:3])for u,q in boxofs])
    dots=(bottom[:,None,:]+a[None,:,:]*extent[:,None,:]).reshape(-1,3)
    tree=cKDTree(dots)
    good=np.zeros(len(dots),'?')
    for j in np.flatnonzero(g>=0):
        t=tree.query_ball_point(c[j],np.linalg.norm(h[j])+.001)
        if not t:continue
        t=np.array(t)
        t=t[(~good[t])&np.all((dots[t]>=L[j]-.00006)&(dots[t]<=U[j]+.00006),axis=1)]
        t=t[np.all(abs((dots[t]-c[j])@r[j].T)<=h[j]+.00006,axis=1)]
        good[t]=True
    q=dots[~good]
    if len(q):print('outside',q[:4])
    return len(pts),len(dots),q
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
                if not(4172<=x<=4237 and 676<=z<=705):prev=None;continue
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
def report(d):
    a=matrix(d);b,g,m,c,h,r,L,U=a
    n,labels_,main,_,_=comps(c,h,r,2e-6)
    print('groups',len(c),n,Counter(labels_).most_common(8),'bounds',L.min(0),U.max(0))
    for k in range(min(n,28)):
        ix=np.flatnonzero(labels_==k);j=ix[0]
        if b[j]!=0 or len(ix)>500:continue
        print(len(ix),j,groups[g[j]],tidy((c[j]-V(anchors[0])-.1*Y)@B))
    pts,samp,q=inside(*a)
    print('inside',pts,samp,len(q),q[:5].tolist())
    data=work.parent/'walk-all.json'
    if not data.exists():data=ROOT/'tmp/audit56/walk-all.json'
    routes=json.loads(data.read_text('utf8'))
    num,bad=passage(a,routes)
    print('passage',num,len(bad),bad[:3])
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
def verify():
    from screenfit import component_link
    from walkshape import catalog
    check();d=json.loads(model.read_text('utf8'));assert d==assemble() and measure(d)==proofile.read_text('ascii')
    A=matrix(d);b,g,m,c,h,r,L,U=A
    for label,j,group in d['marks']:
        pt=V(d['features'][label]);idx=(b==j) & (g==group)
        assert np.all(pt>=L[idx].min(0)-.012) and np.all(pt<=U[idx].max(0)+.012),(label,pt)
    count=len(b)
    assert count==9422 and len({ident(i)for i in range(count)})==count
    assert list(sorted(set(g)))==list(range(21)) and np.isfinite(c).all() and np.min(h)>.001
    assert len(d['marks'])==len(d['features'])==82
    n,link,main,_,_=comps(c,h,r,2e-6)
    assert n==2
    fixed=json.loads((reference/'paving49.json').read_text('utf8'))
    assert len(fixed)==30 and len(cells())==510
    checks=[];feet=[];ground=[];edges={}
    master=load_region(8,1,CACHE/'lettergrid')
    for x,y,z,part in fixed:assert sid(part)==master[z%512,y-LOW,x%512]
    for k,(w,t) in enumerate(dimensions):
        mask=b==k;loc=V(anchors[k]);o=loc+.1*Y
        assert len(set(link[mask]))==1 and sum(mask)==4711
        checks.append(int(sum(mask)))
        low=L[mask].min(0)-loc;high=U[mask].max(0)-loc
        assert np.all(low>=[-w/2,-.00001,-w/2]) and np.all(high<=[w/2,t,w/2]),(k,low,high)
        assert abs(low[1]-.1)<.00001 and abs(high[1]-13.6)<.00001
        assert sum(mask&(L[:,1]<69.00001))==1
        a=[(x,y,z,NAME[sid(q)])for x,y,z,q in fixed if abs(x-centers[k]+1-2*k)<=2]
        assert len(a)==15 and {q[3]for q in a}=={'grass_block'}
        ground.append(a)
        ids=np.flatnonzero(mask&(g==5)&(L[:,1]<74.00005))
        near=np.flatnonzero(mask&(g==3))
        i=np.repeat(ids,len(near));j=np.tile(near,len(ids))
        sep=diffs(i,j,c,h,r)
        joined=np.unique(i[sep<=.000002])
        pts=c[joined]-o;corners=np.sign(pts[:,0])*2+np.sign(pts[:,2])
        assert len(joined)>=12 and len(set(corners))==4 and min(Counter(corners).values())>=3
        assert np.min(L[mask&(g==5),1])>=73.99999 and np.min(U[mask&(g==6),1])>74.61
        assert np.min(L[mask&(g==13),1])>=71.99999 and np.max(U[mask&(g>=17),1])<78.68
        assert len(set((c[mask&(g==16),0]>o[0]).tolist()))==2
        feet.append([tidy(x)for x in c[joined]])
        for q,t0 in [(0,1),(1,3),(1,13),(0,2),(3,4),(3,5),(5,6),(6,7),(6,8),(6,9),(6,10),(6,11),(11,12),
                    (13,14),(14,15),(14,16),(16,17),(16,18),(16,19),(16,20)]:
            hits=component_link(A,mask&(g==q),mask&(g==t0));edges[f'{k}/{q}-{t0}']=hits
            assert hits>0,(k,q,t0)
    qty,samples,q=inside(*A)
    assert qty==160 and samples==21500 and len(q)==0
    routes=json.loads((work.parent/'walk-all.json').read_text('utf8'))
    close=[p for p in routes if any(4172<=x<=4237 and 676<=z<=705 for x,y,z in p['paths'][0])]
    num,bad=passage(A,close)
    assert num>=874 and not bad,(num,bad[:4])
    around={k:external(A,matrix(json.loads((tab/(k+'.json')).read_text('utf8')))[3:6])for k in ['screen','urn']}
    assert around['screen'][1]>0
    native=[];skip={tuple(q[:3])for q in cells()}
    for x0 in centers:
        for x in range(x0-6,x0+7):
            for z in range(OZ-5,OZ+6):
                for y in range(68,84):
                    v=int(master[z%512,y-LOW,x%512])
                    if NAME[v] in ['air','cave_air'] or (x,y,z)in skip:continue
                    for e1,e2,e3,e4,e5,e6 in catalog()[v]:
                        lo=V([x+e1,y+e2,z+e3]);hi=V([x+e4,y+e5,z+e6])
                        native.append(((lo+hi)/2,(hi-lo)/2,I))
    around['grid']=external(A,list(zip(*native)))
    sha=hashlib.sha256(proofile.read_bytes()).hexdigest()
    val=dict(parts=count,physical=qty,samples=samples,substitutions=len(cells()),checks=checks,edges=edges,paving=len(fixed),
            walks=[q['no']for q in close],passage=num,ground=ground,feet=feet,around=around,features=len(d['marks']),
            groups=dict(zip(groups,np.bincount(g).tolist())),names=dict(zip(labels,np.bincount(b).tolist())),
            maximum=tidy(U.max(0)),minimum=tidy(L.min(0)),rows=sha)
    save(work/'fit.json',val)
    print('PASS obelisk fit',count,qty,samples,num,checks,around,sha)
if __name__=='__main__':
    if '--inspect'in sys.argv:report(assemble())
    else:verify()
