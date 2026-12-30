"""复核盆距。每一次只平移一盆和它的全部枝叶，上台面中心标高不变。"""
import sys,csv
sys.path[:0]=['.','scripts']
from obeliskfit import *
from walkshape import catalog
def native():
    mask={tuple(q[:3]) for q in cells()}
    master=load_region(8,1,CACHE/'lettergrid')
    native=[]
    for x0 in centers:
        for x in range(x0-8,x0+9):
            for z in range(OZ-5,OZ+6):
                for y in range(71,80):
                    v=int(master[z%512,y-LOW,x%512])
                    if NAME[v] in ['air','cave_air'] or (x,y,z)in mask:continue
                    for e1,e2,e3,e4,e5,e6 in catalog()[v]:
                        lo=V([x+e1,y+e2,z+e3]);hi=V([x+e4,y+e5,z+e6])
                        native.append(((lo+hi)/2,(hi-lo)/2,I))
    return tuple(map(np.array,zip(*native)))
def severity(M,N):
    b,g,m,c,h,r,L,U=M
    X,Y,Z=N
    n=len(c)
    lo=X-(abs(Z)*Y[:,:,None]).sum(1)
    hi=2*X-lo
    target=np.flatnonzero(((lo<U.max(0))&(hi>L.min(0))).all(1))
    if not len(target):return [0,0]
    a,j=np.nonzero(((L[:,None,:]<hi[target])&(U[:,None,:]>lo[target])).all(2))
    if not len(a):return [0,0]
    sep=diffs(a,target[j]+n,np.vstack((c,X)),np.vstack((h,Y)),np.vstack((r,Z)))
    return [int(np.sum(sep<-.00004)),round(max(0.,-float(np.min(sep))),6)]
def trial():
    check()
    master=json.loads(model.read_text('utf8'))
    M=matrix(master);S=matrix(json.loads((tab/'screen.json').read_text('utf8')));G=native()
    rows=[]
    for k in [0,1]:
        for sign in [1-2*k,2*k-1]:
            X0=anchors[k][0]
            p=(M[0]==k)&(M[1]>=13)&((M[3][:,0]-X0)*sign>0)
            b,g,m,c,h,r,L,U=[q[p]for q in M]
            assert len(g)==1242
            out=sign==1-2*k
            offset=4.05 if out else 3.85
            for a in sorted(set([3.194]+[3.2+i*.025 for i in range(43)])):
                v=(a-offset)*X*sign
                P=[b,g,m,c+v,h,r,L+v,U+v]
                l0=(g==13)&(L[:,1]<72.001)
                spread=np.max(abs(np.r_[L[l0,0],U[l0,0]]-X0+v[0]))
                sep=round(5.25-float(spread),5)
                rows.append([labels[k],'外'if out else'内',round(a,4),sep,*severity(P,G),*severity(P,S[3:6])])
    with (work/'盆距试排.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow(['方塔','花盆','距塔轴格数','卷座至长台端剩余格数','方块穿插对数','方块最大穿插格数','石屏穿插对数','石屏最大穿插格数'])
        w.writerows(rows)
    for n in labels:
        for kind in ['外','内']:
            a=[r for r in rows if r[0]==n and r[1]==kind]
            print(n,kind,'without penalty',max(r[2]for r in a if r[3]>=0 and r[4]==r[6]==0),'wall',next((r for r in a if r[4]or r[6]),'clear'),a[-1])
if __name__=='__main__':trial()
