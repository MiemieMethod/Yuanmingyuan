"""逐格校验的增量表。已套过的区域重复调用时不写。"""
import hashlib,base64,zlib
import numpy as np
CASES=[('changchun', '梵香楼六品挂供与佛格', 4138, 1503), ('changchun', '梵香楼明间塔座', 4138, 1534), ('changchun', '梵香楼明间塔座', 4138, 1565)]
DIGEST=['e06b4de12af8f0ae3d0d014c867cc9b57844f77af12bf54a3c396307795c45b8', '39950201741695723bf100fddb6b34253ab9f6bc911f444a019d94eb2a7cb7be', 'ed20718021be5a04ed71554ff6ca0a38d6c9c77fde90b5aad1fa07167a93e12a']
DATA=b'c-lRbPmY@~97Zio<5+TtBLY4_uaIznF48uOnZiMOnNbhY8+8&Egdh>ZCYl*hF!tO1<Uil%yoa*e9K^qc5P!sO^W9DQ>u&SIO=6sWvUc?6vdy#K%{DJ?QseZ?O^Y!l_viM0dL3`f)04}4Bk#@k=ByQdEn}K)ocvpkZklhLTwdlU;qIP%?>xP_loKgude5Ys={?gMb`PS2O9__}E+u)T?|mMpbllyKT*}4oZ+}JRra-8KPzj+DLZv5k5EZ=@y%oI`y%jzxd{nemv{kfKv{m@HkavO01uhr3Tp(HFqvl49j~X8}K5Bf_q+IE}l5(Z@O79gP4O|+yG;nFiYw*$Fqrpc5p$0+?gc=An_-N^E>22w4>22}R;-jUlrLCo{rLD!sjl3INZg9E5<p#+PA00P3e02Ee@X_I;Bjrx-os>JhcY5#m=;6}CrH4yTUXPC+A3Z*L2=x%^A=E>t_k>==!>#R^GN#>_@^HO-KRvnRhkr}XZq9DbZb5QEazSz~-Z}RUp%3VOu=dHhPrvpe2HrgI=7Bd4ym{cw18*L9^T3-2ItJc6@aB+w5MN|)G)=RkX__5{wWB{beY^AS^uB4D%}mp5W<Iy~(`;s%=5KdF-a-Z%VXg3M8Pjw_%JA(<Zb%t^W!NqJ?%q%Huau-L>0Oetq<2Yg*gXgZ7X=pu7e$_u;oDU*e7j19Z&yJ`K}bPJK}gB)U!v*N^lExFy&4}HADT8zo2E_Ertz^NZv~eXTvl*dK{CQe#El3a5k4Y(MEHnES<|~FWlisz-Zef9Tnt<cTnu>z9|j)=9|l4OLIy$xLIxi(y)nHpy)nHpK4N^tw8gZ=w8gZ=_}G%Sh07K$Texf?ncySgMuLw79|=AZd?ci#^robw^rrNt_^@!XaItW)<XL=Jd{}%~2w4bO2w4bO_ly1mu!)*Q'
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
