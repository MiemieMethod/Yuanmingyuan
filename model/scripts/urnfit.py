from urn import *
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
    a=np.array(np.meshgrid(*[[.0001,.5,.9999]]*3)).reshape(3,-1).T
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
                if not(4178<=x<=4231 and 676<=z<=703):prev=None;continue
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
    if not data.exists():data=ROOT/'tmp/audit54/walk-all.json'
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
    count=len(b)
    assert count==9778 and len({ident(i)for i in range(count)})==count
    assert list(sorted(set(g)))==list(range(18)) and np.isfinite(c).all() and np.min(h)>.001
    assert len(d['marks'])==len(d['features'])==86
    n,link,main,_,_=comps(c,h,r,2e-6)
    assert n==2
    fixed=json.loads((reference/'paving.json').read_text('utf8'))
    assert len(fixed)==98 and len(cells())==390
    checks=[];feet=[];ground=[];edges={}
    master=load_region(8,1,CACHE/'lettergrid')
    for x,y,z,part in fixed:assert sid(part)==master[z%512,y-LOW,x%512]
    for k,(w,t) in enumerate(dimensions):
        mask=b==k;loc=V(anchors[k]);o=loc+.1*Y
        assert len(set(link[mask]))==1 and sum(mask)==4889
        checks.append(int(sum(mask)))
        low=L[mask].min(0)-loc;high=U[mask].max(0)-loc
        assert np.all(low>=[-w/2,-.00001,-w/2]) and np.all(high<=[w/2,t,w/2]),(k,low,high)
        assert abs(low[1]-.1)<.00001 and abs(high[1]-11.6)<.00001 and abs(U[mask&(g==5),1].max()-74.195)<.041
        assert sum(mask&(L[:,1]<69.00001))==1
        a=[(x,y,z,NAME[sid(q)])for x,y,z,q in fixed if abs(x-centers[k])<=2 and abs(z-OZ)<=2]
        assert len(a)==25 and {q[3]for q in a}=={'polished_diorite'}
        ground.append(a)
        # 三足分别核验两瓣踏盘。只相邻、悬空和低于盘面的脚都不能通过。
        ids=np.flatnonzero(mask&(g==7)&(L[:,1]<74.209))
        near=np.flatnonzero(mask&(g==5))
        i=np.repeat(ids,len(near));j=np.tile(near,len(ids))
        sep=diffs(i,j,c,h,r)
        joined=np.unique(i[sep<=.000002]);assert len(joined)==6,(k,len(joined),sep.min())
        pts=c[joined]-o;theta=np.arctan2(-pts[:,0],-pts[:,2])
        foot=np.round(theta*3/T).astype(int)%3
        assert np.bincount(foot).tolist()==[2,2,2] and np.all(np.linalg.norm(pts[:,[0,2]],axis=1)<1.72)
        feet.append([tidy(x)for x in c[joined]])
        for q,t0 in [(4,5),(5,6),(5,7),(7,8),(7,10),(9,10),(10,11),(10,12),(10,13),(10,14),(14,16),(15,16),(16,17)]:
            hits=component_link(A,mask&(g==q),mask&(g==t0));edges[f'{k}/{q}-{t0}']=hits
            assert hits>0,(k,q,t0)
    qty,samples,q=inside(*A)
    assert qty==78 and samples==2106 and len(q)==0
    routes=json.loads((work.parent/'walk-all.json').read_text('utf8'))
    close=[p for p in routes if any(4178<=x<=4231 and 676<=z<=703 for x,y,z in p['paths'][0])]
    num,bad=passage(A,close)
    assert num>=746 and not bad,(num,bad[:4])
    import screenfit
    old=matrix(json.loads((tab/'screen.json').read_text('utf8')))
    around={'screen':external(A,old[3:6])}
    native=[]
    for x0 in centers:
        for x in range(x0-4,x0+5):
            for z in range(OZ-4,OZ+5):
                for y in range(68,82):
                    v=int(master[z%512,y-LOW,x%512])
                    if NAME[v] in ['barrier','air','cave_air']:continue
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
    print('PASS urn fit',count,qty,samples,num,checks,around,sha)
if __name__=='__main__':
    if '--inspect'in sys.argv:report(assemble())
    else:verify()
