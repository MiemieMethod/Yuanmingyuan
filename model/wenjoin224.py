"""逐格校验的增量表。已套过的区域重复调用时不写。"""
import hashlib,base64,zlib
import numpy as np
CASES=[('north', '问津东溪桥', 914, 573), ('north', '问津东溪桥', 914, 604)]
DIGEST=['0c59ce8ac9cfab68a8621a4867fb90c7dcd6e2fe3f5ba5777f9890576347dde5', '01d448afd928065458cf670b60f5a594d735af0172c8d67f22a81680132681ca', '929bf30a0d4b2da9020c60b43bd83ca2189c338fc0a0a1cfce40d48a9d65da79']
DATA=b'c-ouF?8@NC#K5r5Y$~%GgFBSv&fo=RO#!mPp)5CsXfO)^1`Y~X'
def apply(A,low,ox=0,oz=0):
    buf=zlib.decompress(base64.b85decode(DATA))
    assert hashlib.sha256(buf).hexdigest()==DIGEST[0]
    x,y,z,u,v=np.frombuffer(buf,dtype='<u2').reshape(-1,5).T
    xx,yy,zz=x.astype(np.int32)-ox,y.astype(np.int32)-low,z.astype(np.int32)-oz
    assert 0<=zz.min()<=zz.max()<A.shape[0] and 0<=yy.min()<=yy.max()<A.shape[1] and 0<=xx.min()<=xx.max()<A.shape[2]
    values=A[zz,yy,xx]
    if np.array_equal(values,v):return 0
    if not np.array_equal(values,u):
        i=int(np.argmax(values!=u))
        raise ValueError(('底稿已变，未写入',int(x[i]),int(y[i]),int(z[i]),int(values[i]),int(u[i])))
    assert hashlib.sha256(values.astype('<u2').tobytes()).hexdigest()==DIGEST[1]
    A[zz,yy,xx]=v
    assert hashlib.sha256(A[zz,yy,xx].astype('<u2').tobytes()).hexdigest()==DIGEST[2]
    return len(u)
