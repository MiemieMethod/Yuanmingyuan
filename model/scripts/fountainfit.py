import numpy as np
from rotundafit import diffs
from scipy.sparse.csgraph import connected_components
from scipy.sparse import csr_matrix
def comps(c,h,r,tol=1e-6):
    ext=(abs(r)*h[:,:,None]).sum(1)
    lo=c-ext;hi=c+ext
    pairs=[];n=len(c)
    ix=np.argsort(lo[:,1]);up=lo[ix,1]
    for j,p in enumerate(ix):
        q=ix[j+1:np.searchsorted(up,hi[p,1]+tol,'right')]
        q=q[(hi[p,0]+tol>=lo[q,0])&(hi[q,0]+tol>=lo[p,0])&(hi[p,2]+tol>=lo[q,2])&(hi[q,2]+tol>=lo[p,2])]
        if len(q):pairs.extend((p,i)for i in q)
    i,j=np.array(pairs).T
    sep=diffs(i,j,c,h,r)
    hits=sep<=tol
    a,b=i[hits],j[hits]
    N,lab=connected_components(csr_matrix((np.ones(len(a)),(a,b)),shape=(n,n)),directed=False)
    main=int(np.argmax(np.bincount(lab)))
    return N,lab,main,lo,hi
def inspect(d):
    from fountain import anchors,palette,groups,dimensions,ship,check,V,ROOT,CACHE,tidy,save,work,cells,load_region,LOW,sid,NAME
    from scipy.spatial.transform import Rotation
    from collections import Counter
    check()
    b,g,m,p,s,q=map(np.array,zip(*d['rows']))
    h=s.astype('f4').astype('d')/2
    A=Rotation.from_quat(q.astype('f4').astype('d')).as_matrix()
    c=np.array(anchors)[b]+p.astype('f4').astype('d')+(A@h[...,None]).squeeze(-1)
    r=A.transpose(0,2,1)
    ext=(abs(A)@h[...,None]).squeeze(-1)
    L=c-ext;U=c+ext
    assert np.isfinite(c).all()and np.min(h)>0
    # 实际提交的显示盒不能裁到任何一个角。
    for j,(w,t)in enumerate(dimensions):
        x,y,z=anchors[j]
        assert np.all(L[b==j].min(0)>=[x-w/2,y-.00001,z-w/2])
        assert np.all(U[b==j].max(0)<=[x+w/2,y+t,z+w/2])
    grid=load_region(6,1,CACHE/'lettergrid')
    def name(x,y,z):return NAME[grid[int(z)%512,int(y)-LOW,int(x)%512]]
    def group(m):
        n,l,k,lo,hi=comps(c[m],h[m],r[m],2e-6)
        return n,l,k,lo,hi
    # 石鱼的外包络三维及鱼嘴宽，从提交到存档的单精度数值重算。
    sizes=(U[b==0].max(0)-L[b==0].min(0))*50
    lip=(U[g==1,0].max()-L[g==1,0].min())*50
    assert np.max(abs(sizes-[90,87,165]))<.001 and abs(lip-42)<.001
    assert group(b==0)[0]==1
    assert group((b==2)&(g<=18))[0]==1
    # 单独检查中心承盘与外圈，不把水柱、相邻石块当作支撑。
    n,l,k,lo,hi=group(g>=22)
    assert n==5,n
    raw={}
    for j in range(n):
        a=np.flatnonzero(g>=22)[l==j]
        if j==k:
            # 必须在四面都与砌体相交
            for t in [0,2]:
                for f in [-1,1]:
                    p=V(anchors[2]);p[1]+=1.25;p[t]+=f*5
                    sep=np.abs(c[a]-p)<(ext[a]+[.48,.24,.48])
                    assert np.any(sep.all(1))
        else:
            feet=a[(L[a,1]<69.0001)]
            pos={(int(c[i,0]),int(c[i,2]))for i in feet}
            assert len(pos)==3 and all(name(x,69,z)=='barrier' and name(x,68,z)!='air' for x,z in pos)
            raw[str(j)]=sorted([list(x)for x in pos])
    assert len(d['features']['pendants'])==8 and len(d['features']['posts'])==12
    assert len(d['features']['towers'])==len(d['features']['fishes'])==4
    # 两池落于薄面上的涟漪允许互不接触，只能在原有水格水面上。
    def water(mask,proj):
        n,l,k,lo,hi=group(mask)
        free=np.where(l!=k)[0]
        assert (np.bincount(l)[np.arange(n)!=k]==1).all()
        for a in free:
            x,y,z=c[mask][a]
            assert lo[a,1]<=proj+.0001<=hi[a,1] and name(x,proj,z)=='water',(x,y,z,proj)
        return len(free)
    s1=water(b<2,68+8/9)
    s2=water(((b>=2)&(g<=21)),70+8/9)
    assert name(3500,70,648)=='polished_diorite'
    assert all(name(x,68,z)=='polished_diorite' for x in range(3500,3503) for z in range(768,772))
    assert np.max(np.abs(L[b==0,1].min()-69))<1e-5
    watercount=sum(name(x,70,z)=='water'for x in range(3496,3505)for z in range(644,653))
    lightcount=sum(name(x,69,z)=='sea_lantern'for x in range(3496,3505)for z in range(644,653))
    assert (watercount,lightcount)==(60,4)
    # 逐个水束查交点，塔水不可穿鱼或下盘，鱼水不可穿上盘。
    hits=[]
    for f in [9,10,19,20,21]:
        pairs=[]
        et=np.flatnonzero((b==2 if f>=19 else b==0)&~np.isin(m,[24,25,26]))
        for i in np.flatnonzero(g==f):
            ix=et[((L[et]<=U[i])&(U[et]>=L[i])).all(1)]
            pairs.extend((i,j)for j in ix)
        if pairs:
            i,j=np.array(pairs).T
            diff=diffs(i,j,c,h,r);a=diff<=0
            hits.append((f,[(int(o),int(cnt))for o,cnt in sorted(Counter(g[j[a]]).items())]))
            print(f,hits[-1][-1],np.round(diff.min(),5))
    assert {a:{k for k,n in entries}for a,entries in hits}=={9:{1},19:{14},20:{17},21:{18}},hits
    tags={tag['key']for tag in d['streams']}
    assert len(tags)==len(d['streams'])==14
    scatter=[]
    for tag in d['streams']:
        a=V(tag['start']);k=V(tag['apex']);e=V(tag['end'])
        t=tag['tPeak']
        assert abs(k[1]-tag['peak'])<.0001
        assert np.max(abs(((a*(1-t)+e*t)-k)[[0,2]]))<1e-4
        if tag['group']!=21:
            assert name(*e)=='water'and name(e[0],e[1]+1,e[2])=='air',(tag,name(*e))
            scatter.append([int(e[0]),int(e[1]),int(e[2])])
    assert len(set(map(tuple,scatter)))==10
    report=dict(parts=len(b),connected=[1,1,1,4],supports=raw,stone_cm=tidy(sizes),mouth_cm=round(lip,6),
        ripples=[s1,s2],fall=scatter,wet=watercount,light=lightcount,contacts=hits,corners=8*len(c),
        groups=[dict(label=lab,parts=int(sum(g==i)))for i,lab in enumerate(groups)])
    save(work/'fit.json',report)
    print('PASS Xieqiqu fit',report['parts'],report['stone_cm'],report['mouth_cm'],report['connected'],report['ripples'])
if __name__=='__main__':
    from fountain import assemble,measure,proofile,json,model
    from fountainreduce import reduce,reference
    assert reduce(assemble(raw=True))==json.loads((reference/'reduce.json').read_text('utf8'))
    d=assemble()
    assert json.loads(model.read_text('utf8'))==d
    assert proofile.read_text('ascii')==measure(d)
    inspect(d)
