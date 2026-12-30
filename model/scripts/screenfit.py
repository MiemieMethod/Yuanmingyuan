from screen import *
from fountainfit import comps
from rotundafit import diffs
def matrix(d):
    b,g,m,p,s,q=map(np.array,zip(*d['rows']))
    h=s.astype('f4').astype('d')/2
    A=Rotation.from_quat(q.astype('f4').astype('d')).as_matrix()
    c=np.array(anchors)[b]+p.astype('f4').astype('d')+(A@h[...,None]).squeeze(-1)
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
def inspect(d):
    M=matrix(d)
    b,g,m,c,h,r,L,U=M
    for k,(w,t)in enumerate(dimensions):
        if not (b==k).any():continue
        pos=V(anchors[k]);low=L[b==k].min(0)-pos;high=U[b==k].max(0)-pos
        if np.any(low<[-w/2,-.00001,-w/2])or np.any(high>[w/2,t,w/2]):print('bound',k,low,high)
    n,lab,main,_,_=comps(c,h,r,2e-6)
    print('size',len(g),'comps',n,'counts',Counter(lab).most_common(6),flush=True)
    for k in range(min(n,20)):
        if k==main:continue
        ii=np.flatnonzero(lab==k);j=ii[0]
        print('piece',len(ii),j,b[j],g[j],np.round((c[j]-origin)@B,3))
    n,samples,gaps=inside(*M)
    from collections import Counter as Freq
    print(n,samples,len(gaps),'gap',Freq((OX-x,z*-1+OZ)for x,y,z in gaps).most_common(9))
    routes=json.loads((work.parent/'walk-all.json').read_text('utf8'))
    num,bad=passage(M,[q for q in routes if q['no']in(102,342,534,598)])
    print('passage',num,len(bad))
    for j,p,e in bad[:6]:print('body',p,'overlap',round(e,4),j,g[j],np.round((c[j]-origin)@B,4))
def component_link(M,one,two,eps=2e-6):
    b,g,m,c,h,r,L,U=M
    src=np.flatnonzero(one);dst=np.flatnonzero(two)
    if not len(src)or not len(dst):return 0
    pairs=[]
    for i in src:
        q=dst[np.all((L[dst]<=U[i]+eps)&(U[dst]>=L[i]-eps),axis=1)]
        pairs.extend((i,j)for j in q)
    if not pairs:return 0
    a,d=np.array(pairs).T
    return int((diffs(a,d,c,h,r)<=eps).sum())
def verify(d):
    check();assert d==assemble()and measure(d)==proofile.read_text('ascii')
    M=matrix(d);b,g,m,c,h,r,L,U=M
    count=len(b)
    assert len(d['rows'])==count==13353 and len({ident(i)for i in range(count)})==count
    assert list(sorted(set(g)))==list(range(19)) and np.isfinite(c).all() and np.min(h)>.001
    for k,(w,t)in enumerate(dimensions):
        pos=V(anchors[k]);low=L[b==k].min(0)-pos;high=U[b==k].max(0)-pos
        assert np.all(low>=[-w/2,-.00001,-w/2]) and np.all(high<=[w/2,t,w/2]),(k,low,high)
    assert np.all(L.min(0)>=[4178,70.98,676])and np.all(U.max(0)<=[4231,97,703]),(L.min(0),U.max(0))
    n,lab,main,_,_=comps(c,h,r,2e-6)
    groups4=[b<5,b==5,b==6,b>=7]
    checks=[int(np.sum(x))for x in groups4]
    assert n==4 and checks==[8033,649,649,4022]
    master=load_region(8,1,CACHE/'lettergrid')
    ground=[]
    for mask in groups4:
        assert len(np.unique(lab[mask]))==1
        a=[]
        for j in np.flatnonzero(mask&(L[:,1]<71.00005)):
            x,y,z=np.floor(c[j]).astype(int)
            mat=NAME[master[z%512,70-LOW,x%512]]
            if mat not in ['air','water','cave_air','barrier']:a.append((int(x),70,int(z),mat))
        assert a;ground.append(sorted(set(a)))
    points,samples,gaps=inside(*M)
    assert points==1142 and samples==30834 and not len(gaps)
    routes=json.loads((work.parent/'walk-all.json').read_text('utf8'))
    walks=[o for o in routes if any(abs(x-OX)<=24 and 681<=z<705 for x,y,z in o['paths'][0])]
    numbers=[o['no']for o in walks]
    assert all(n in numbers for n in (102,342,534,598))
    n,test=passage(M,walks)
    assert n>=708 and not test,test[:5]
    edges={}
    for j in [7,8]:
        edges[labels[j]]=component_link(M,b==j,g==16)
    for i,(a,e)in enumerate([(14,17),(17,16),(16,18),(11,12),(14,13)]):
        edges[groups[a]+'与'+groups[e]]=component_link(M,g==a,g==e)
    assert min(edges.values())>0,edges
    assert len(d['reliefs'])==5 and len(d['veil'])==11
    for j in range(5):assert sum(x['side']==j and x['kind']=='瓶顶'for x in d['arts'])==[3,0,2,0,3][j]
    assert sum(x['kind']=='花栏柱'for x in d['arts'])==6
    assert sum('鼓' in x for x in d['features'])==6
    assert [int((m==mat).sum())for mat in range(35,40)]==[9,6,6,6,6]
    for j,v in enumerate(d['veil']):
        assert v['n']==j+1 and v['sides']==6
        p=V(v['axis'])
        part=(np.linalg.norm(c-p,axis=1)<.001)&(g==18)&(m==35+j%5)
        assert part.sum()==3
        axes=r[part,0,:];gram=np.abs(axes@axes.T)
        assert np.max(np.abs(gram-(np.eye(3)+1)*.5))<.00001
    checks2=Counter()
    for ent in d['arts']:checks2[ent['kind']]+=1
    front=V(d['features']['黄绸前缘']);rear=V(d['features']['黄绸后缘'])
    assert abs(rear[2]-front[2]-.964)<1.e-6
    val=dict(parts=count,physical=points,samples=samples,substitutions=len(cells()),checks=checks,edges=edges,
             ground=ground,walks=numbers,passage=n,reliefs=d['reliefs'],veil=d['veil'],art=dict(checks2),
             shade=[tidy(front),tidy(rear)],groups=dict(zip(groups,np.bincount(g).tolist())),names=dict(zip(labels,np.bincount(b).tolist())),
             maximum=tidy(U.max(0)),minimum=tidy(L.min(0)),rows=hashlib.sha256(proofile.read_bytes()).hexdigest())
    save(work/'fit.json',val)
    print('PASS screen fit',count,points,samples,n,checks,val['rows'])
if __name__=='__main__':
    import sys
    d=json.loads(model.read_text('utf8'))
    if '--inspect'in sys.argv:inspect(d)
    else:verify(d)
