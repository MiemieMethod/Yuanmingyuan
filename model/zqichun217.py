"""逐格校验的增量表。已套过的区域重复调用时不写。"""
import hashlib,base64,zlib
import numpy as np
CASES=[('qichun', '迎晖殿', 3828, 3115), ('qichun', '迎晖殿', 3828, 3177), ('qichun', '迎晖殿', 3859, 3177)]
DIGEST=['ea2fad4e3b955e360c743545307e1ac1537ac386931f3f304592c56f18f9aa58', '834a709ba2534ebe3ee1397fd4f7bd288b2acc1d20a08d6c862dcd99b6f04400', '290a342d11f72c5c4542b7f4d19f31cba4d19855c37d62a6b12aa4890733cc90']
DATA=b'c-lS8OA>-G5QO0gK44)@R^Gr}b`(_}0Wlmy@j~8{BwWA*<llYO-7`T4=`JFAizuO>PufkcNn}Ait>@O$_HxhaTto@Yc~{iB1<g9H`bt0%CA1)8M|rLPDs(_cbV6rTBV!-(&bmtVSJ~~VX^kDoc9q+S-9+{w+w=oQ*f%c'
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
