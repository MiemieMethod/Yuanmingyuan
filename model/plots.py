"""Choose permanent, editable plot boundaries in the user's Site.
Prefer seams in open ground or in the water, away from the axes of surviving buildings.
World coordinates are unchanged. The base grid is the 16x16 Java chunk.
"""
from compose import W,L,check,ROOT,CACHE,arrays,ZONES,region_box,load_region,LOW,NY,jsonout
from siteio import unit_name,unit,BASE
from foundation import coverage,diff,add_ops
from blockstates import *
import os,sys,cv2,math,itertools,time
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
from functools import lru_cache
from pathlib import Path
SX,SZ=W//16,L//16
first=ROOT/'tmp'/'pilot'/'site.json'
MAX=475000
def counts(cache):
    q=np.zeros((SZ,SX),'i8')
    yp=np.zeros((SZ,SX),'u2')
    def work(args):
        x,z=args
        check()
        A=load_region(x,z,cache)
        a=diff(A,512*x,512*z,BASE)
        c=np.count_nonzero(a.reshape(32,16,NY,32,16),axis=(1,2,4))
        any_y=(a!=0).reshape(32,16,NY,32,16).any(axis=(1,4))
        y=LOW+NY-1-np.argmax(any_y[:,::-1,:],axis=1)
        y[c==0]=0
        q[z*32:z*32+32,x*32:x*32+32]=c
        yp[z*32:z*32+32,x*32:x*32+32]=y
    with ThreadPoolExecutor(6)as ex:list(ex.map(work,itertools.product(range(W//512),range(L//512))))
    return q,yp
def importance(marks):
    heat=np.zeros((L,W),'f')
    for n in ZONES:
        check()
        x,y,z,i=arrays(n)
        q=(i!=0)&(y>=69)&~LEAVES[i]&~PLANT[i]
        p=0.5+np.clip(y[q].astype('f')-68,0,18)/9
        np.add.at(heat,(z[q],x[q]),p)
    for _,x,y,z,*_ in marks:
        cv2.circle(heat,(x,z),19,20.,-1)
        cv2.circle(heat,(x,z),7,100.,-1)
    return heat
def seams(heat):
    cost=np.minimum(heat,24)
    # The cross-section through the exact cutting face is most expensive.
    def axis(a):
        mid=(a[:,15:-1:16]+a[:,16::16])
        right=np.minimum(a[:,15:-1:16],a[:,16::16])
        # guard bands at eaves, tree cover has already been removed above.
        g=cv2.boxFilter(a,-1,(13,1))
        s=(mid+right*2+g[:,16::16]*.43)
        return np.pad(s.reshape(len(a)//16,16,-1).sum(axis=1),((0,0),(1,1)))
    return axis(cost),axis(cost.T)
def plan(folder,cache,limit=MAX):
    marks=json.loads((cache/'visits.json').read_text('utf8'))
    pilots=json.loads(first.read_text('utf8'))['units']
    assert len(pilots)==1
    pilot=pilots[0]
    q,yp=counts(cache)
    print('cells',q.sum(),'max high',yp.max(),flush=True)
    heat=importance(marks)
    xx,zz=seams(heat)
    n0=np.pad(q.cumsum(axis=0).cumsum(axis=1),((1,0),(1,0)))
    def weight(x,z,X,Z):
        return int(n0[Z,X]+n0[z,x]-n0[Z,x]-n0[z,X])
    pieces=[]
    def split(x,z,X,Z,depth=0):
        check()
        n=weight(x,z,X,Z)
        if not n:return
        dx,dz=X-x,Z-z
        # Shallow branches are kept compact for viewport and palette budgets.
        if n<=limit and max(dx,dz)<=40 and dx*dz<=1180:
            pieces.append((x,z,X,Z,n));return
        opts=[]
        for col,length,lo,hi,b1,b2,cost in [(True,dx,x,X,z,Z,xx),(False,dz,z,Z,x,X,zz)]:
            if length<5:continue
            gap=min(5,max(2,length//5))
            for k in range(lo+gap,hi-gap+1):
                left=(x,z,k,Z)if col else(x,z,X,k)
                right=(k,z,X,Z)if col else(x,k,X,Z)
                lc=weight(*left);rc=n-lc
                other=b2-b1
                cut=float(cost[b1:b2,k].sum())/(other**.4)
                imbalance=abs(k-(lo+hi)*.5)/length
                block_imbalance=abs(.5-lc/max(n,1))
                r=max(other/min(k-lo,hi-k),max(k-lo,hi-k)/other)
                extra=max(0,math.ceil(lc/limit)+math.ceil(rc/limit)-math.ceil(n/limit))
                score=math.log(1+cut)*.68+12*imbalance**2+12*block_imbalance**2+max(0,r-1.58)*1.02+extra*1.75
                if n<=limit:score+=min(lc,rc)/1e5 if min(lc,rc)<5000 else 0
                if length<other*.72:score+=5
                opts.append((score,cut,k,left,right))
        if not opts:raise ValueError((x,z,X,Z,n))
        *_,a,b=min(opts)
        split(*a,depth+1)
        split(*b,depth+1)
    # Keep the accepted forecourt pilot, allowing adjacent long axes to extend across x=1280.
    u,j,v=[n//16 for n in pilot['origin']]
    U,J,V=[(n+1)//16 for n in pilot['territory'][0]['max']]
    split(0,0,SX,v)
    split(0,v,u,SZ)
    split(u,V,U,SZ)
    split(U,v,SX,SZ)
    assert sum(p[4]for p in pieces)+weight(u,v,U,V)==q.sum()
    result=[]
    palette={}
    info=[]
    for j,(x,z,X,Z,n)in enumerate(sorted(pieces,key=lambda b:(b[1],b[0]))):
        high=int(yp[z:Z,x:X].max())
        ttop=max(127,(high//16+2)*16-1)
        if ttop>191:raise ValueError(ttop)
        name=unit_name(x*16,z*16,(X-x)*16,(Z-z)*16,marks)
        id=f'm{j+1:03}'
        tag=f'{j+1:03}  '+name
        has=any(x*16<=row[1]<X*16 and z*16<=row[3]<Z*16 for row in marks)
        u0=[x*16,LOW,z*16];u1=[X*16-1,ttop,Z*16-1]
        result.append(dict(id=id,name=tag,projectId='yuanmingyuan-'+id,
            origin=u0,territory=[dict(min=u0,max=u1)],kind='building' if has else 'landscape',air='keep'))
        palette[id]=int(n)
        info.append((int(n),id,tag))
    result.append(pilot);palette[pilot['id']]=weight(u,v,U,V)
    ret=add_ops(json.loads(first.read_text('utf8')))
    ret['units']=result
    folder.mkdir(parents=True,exist_ok=True)
    jsonout(folder/'site.json',ret)
    print('units',len(result),'planBytes',(folder/'site.json').stat().st_size,'largest',sorted(info,reverse=True)[:4],flush=True)
    assert (folder/'site.json').stat().st_size<97000
    jsonout(folder/'counts.json',palette)
    # Diagnostic: red = buildings on a cut. Exact exported block addresses remain untouched.
    canvas=np.clip(250-np.sqrt(heat)*42,0,255).astype('u1')
    canvas=cv2.cvtColor(canvas,cv2.COLOR_GRAY2BGR)
    crossed=0
    for b in result:
        (X1,Y1,Z1),(X2,Y2,Z2)=b['origin'],b['territory'][0]['max']
        crossed+=np.count_nonzero(heat[Z1:Z2+1,X1])+np.count_nonzero(heat[Z1,X1:X2+1])
        cv2.rectangle(canvas,(X1,Z1),(X2,Z2),(108,150,132),2)
        cv2.putText(canvas,b['id'],(X1+4,Z1+20),cv2.FONT_HERSHEY_SIMPLEX,.7,(60,43,156),2)
    (folder/'seams.png').write_bytes(cv2.imencode('.png',canvas)[1].tobytes())
    print('intersecting occupied columns',crossed,flush=True)
    return ret
if __name__=='__main__':
    plan(Path(sys.argv[1]),CACHE/'grid',int(sys.argv[2])if len(sys.argv)>2 else MAX)
