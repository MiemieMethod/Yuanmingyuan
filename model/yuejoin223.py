"""逐格校验的增量表。已套过的区域重复调用时不写。"""
import hashlib,base64,zlib
import numpy as np
CASES=[('west', '山门前溪双桥', 325, 1503), ('west', '山门前溪双桥', 325, 1534), ('west', '清净地前山南溪西桥', 325, 1565), ('west', '清净地前山南溪西桥', 325, 1596), ('west', '山门前溪双桥', 387, 1503), ('west', '山门前溪双桥', 387, 1534), ('west', '清净地前山南溪东桥与山口', 387, 1565), ('west', '清净地前山南溪东桥与山口', 387, 1596)]
DIGEST=['f3a87dc080dc7c78f640039ed00386d13c1764b51fde6b536e56b83f44ea5c54', '16cdfa4ee0e61a82a5c9f8f79cb45baa7934c150aac462cecd97d798cc7a17c4', '5226a1fd968b32c68a3854b5d838c7d5025c6c360201930d1bfd1b838c6c6317']
DATA=b'c-l>oO-=$q5Jta_PCGED3l;=6hQtMlB$7b5firYBn0Oj~7J?VzB<xtYHZk!CY^^CjN_H>rRd;n}O80_e2JEM$EAgqc75AkST}9eT{U%lTQF?bXoRn5B;L4xrTF4_x&CF%$YVtydx0Q=Z`{`2L4c$LQC6Bu1R&%R4?~7<~TR@ZBqEbDV=$7INJ6l*S?3R|f7WYQn+KE3}U$~^?u{PQmC7HX^y&rCld!;0`O}8+5MMo*fT-RJrX(w|JR{NxcN7gwh$hHApGKzR&4H()t7_tUDv(7NGzc8Y!Fy@;}OngIVBXbjVzk$$Sr~'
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
