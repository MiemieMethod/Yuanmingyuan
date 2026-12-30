from lion import *
from rotundafit import diffs
from scipy.sparse.csgraph import connected_components
from scipy.sparse import csr_matrix
from collections import Counter
import itertools,sys
tol=3e-5
def geom(rows):
    M=Rotation.from_quat([q[5]for q in rows]).as_matrix()
    H=np.array([q[4]for q in rows])*.5
    C=np.array([q[3]for q in rows])+np.einsum('ijk,ik->ij',M,H)
    ext=(np.abs(M)*H[:,None,:]).sum(2)
    return C,H,M.transpose(0,2,1),C-ext,C+ext
def test(g,b,verbose=False):
    rows=[q for q in g['rows']if q[0]==b]
    n=len(rows)
    c,h,r,lo,hi=geom(rows)
    pairs=[]
    # 主轴扫描后逐对测十五根分离轴。
    ix=np.argsort(lo[:,1]);up=lo[ix,1]
    for i,p in enumerate(ix):
        q=ix[i+1:np.searchsorted(up,hi[p,1]+tol,'right')]
        q=q[(hi[p,0]+tol>=lo[q,0])&(hi[q,0]+tol>=lo[p,0])&(hi[p,2]+tol>=lo[q,2])&(hi[q,2]+tol>=lo[p,2])]
        if len(q):pairs.extend((p,j)for j in q)
    i,j=np.array(pairs).T
    sep=diffs(i,j,c,h,r)
    hits=sep<=tol
    a,d=i[hits],j[hits]
    N,lab=connected_components(csr_matrix((np.ones(len(a)),(a,d)),shape=(n,n)),directed=False)
    levels=np.array([q[1]for q in rows])
    body=levels>=4
    intrusion=(lo[:,1]<L-tol)&body
    main=int(np.argmax(np.bincount(lab)))
    if verbose:
        print(b,n,'connections',len(a),'components',N,'floats',sum(lab!=main),'intrusions',np.where(intrusion)[0][:28],flush=True)
        print('base extent',tidy(lo[~body].min(0)),tidy(hi[~body].max(0)))
        for j in sorted(set(lab)-{main})[:13]:
            active=np.where(lab==j)[0];k=active[0]
            print('floating',int(j),len(active),k,rows[k][1:3],np.around(c[k],3).tolist())
        for group in sorted(set(levels)):
            use=levels==group
            print(group,groups[group],int(np.sum(use)),np.around(lo[use].min(0),3).tolist(),np.around(hi[use].max(0),3).tolist())
    return N,lo,hi
def verify(g):
    check()
    assert len(g['rows'])==7355
    assert g==assemble() and proofile.read_text('ascii')==measure(g)
    assert len(set(ident(i) for i in range(len(g['rows']))))==7355
    nn=[];reports=[]
    for b in range(2):
        rows=[r for r in g['rows'] if r[0]==b]
        n,lo,hi=test(g,b,'full' in sys.argv)
        levels=np.array([r[1] for r in rows])
        nn.append(int(n));assert n==1
        box=[]
        for mask in [levels<4,levels>=4]:
            a=lo[mask].min(axis=0);z=hi[mask].max(axis=0)
            box.append(dict(low=tidy(a),high=tidy(z),dimensions=tidy(z-a)))
        assert np.allclose(box[0]['low'],[-W/2,0,-D/2],atol=tol)
        assert np.allclose(box[0]['dimensions'],[W,L,D],atol=tol)
        assert np.allclose(box[1]['dimensions'],[2.22,3.92,3.18],atol=tol)
        assert abs(box[1]['low'][1]-L)<tol
        assert np.max(np.abs(lo[levels>=4,0]))<WT/2 and hi[levels>=4,2].max()<DT/2
        assert np.all(lo[:,1]>=-tol) and np.all(hi[:,1]<=5.17+tol)
        assert int(np.sum(levels==12))==[167,0][b] and int(np.sum(levels==13))==[0,172][b]
        foot,raised=g['features'][b]['forward'],g['features'][b]['raised']
        assert raised[1]>foot[1]and (raised[0]<0)==(b==0)
        assert abs(g['anchors'][b][0]+raised[0]-1296.5)<16 and abs(g['anchors'][b][0]+foot[0]-1296.5)>16
        reports.append(dict(parts=len(rows),groups=[int(np.sum(levels==i))for i in range(14)],boxes=box))
    out=dict(parts=len(g['rows']),connected=nn,anchors=g['anchors'],groups=g['groups'],bodies=reports,epsilon=tol)
    save(work/'fit.json',out)
    print('PASS separated axes, two connected components, no penetration of the seat',out['parts'],nn,flush=True)
    return out
if __name__=='__main__':verify(json.loads(model.read_text('utf8')))
