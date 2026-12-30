"""逐格校验的增量表。已套过的区域重复调用时不写。"""
import hashlib,base64,zlib
import numpy as np
CASES=[('west', '月地云居西河木板桥', 263, 1224)]
DIGEST=['fd7a8bb58393449a1712ab36480780d4654b74a02eadcbf790de6ef8c0bdf154', 'de47c9b27eb8d300dbb5f2c353e632c393262cf06340c4fa7f1b40c4cbd36f90', 'ae06054403b20e30bcba5f6de18c388b9a0bc88dda2f61cdd5abecc913e02f54']
DATA=b'c-s5N;KFc;g@HkUL6{N7`Ue!d3>Ui$7rO!%y8;)x3KzQy7rO=*gRlUUd=V1'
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
