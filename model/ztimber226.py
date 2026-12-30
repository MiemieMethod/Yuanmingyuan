"""逐格校验的增量表。已套过的区域重复调用时不写。"""
import hashlib,base64,zlib
import numpy as np
CASES=[('qichun', '四宜书屋', 2960, 2619), ('qichun', '四宜书屋', 2991, 2619), ('qichun', '中和堂', 3828, 3146), ('qichun', '中和堂', 3828, 3177), ('qichun', '二宫门', 3828, 3239), ('qichun', '中和堂', 3859, 3146), ('qichun', '中和堂', 3859, 3177), ('qichun', '二宫门', 3859, 3239)]
DIGEST=['7210c8814bfeae925eb1e3c48a04aed85a61bd0fb2788648223efe376f1b482e', '3eefc4790b52024832ea4c03c6e7a781f3ef9416866a959b2777fce101ad9d61', '136273c221b82673b602a5514eede113859060ed4b58adceaf6288e8dfa05203']
DATA=b'c-lRby>8nu5P-QAr~}KWEh~F61n4`&q+IdGj<-zdBEM77O)t=Taq?D~Vmk_&tvZqXwhyN}es@RO-NdT<uSz|uBh*bCF-Oc3^TYzNKx{M8?;)0{n`}oahghcPM8DJv)D0c12AYk%M3P=ssWy}JB6M?mgrt`o3&b`f#a>qQvZ9xKo>dyJ#;fsayc(~@tMO{Q8n4Ey@oKz=-5b1y-5b1y-5b1y-5b0Hufc2ZX0ocrQFC(5c{O)gb6(APLXUUHMCF*bCT~sNn!HRK^&{nNM|!-I+J@SO+J@RD<ymFfmF1mU=CHg|%S4uUYMIS4o5gGKT6Sf*Bgflt+>zsLIPS>tHXL{4cpHv8a(EqHhu7itcs*W^*W>kgJzkI3<MntwUXRz~4eU9v=fIu=dk*Y5u;;*@1A7j51Kxl)@P82aKZtai4!_VVp)+)WdT3r`DxoD*L8s}%NUu*lG%qq$ka+c#blOAWh*Uvu!zn`dKTnBXpU%()>Y)!Rz7?6~MgCesOQ?dbsW?w}i7ttxc1P`wuC}UWj+QxE=4hFtWsa6PTIPuK4)xFnwK7r5MDgnaDxoD*LD$sEMA^1Wu|<)oEb>>GZO@B{^bYlq%o}L|l~4uA<a=h@^EUQ$8tLD(QGW*dqCTOb$TWi_@9#j}_fJUjBF!MlJ8<5C^A4OB=|7smYNh'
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
