"""逐格校验的增量表。已套过的区域重复调用时不写。"""
import hashlib,base64,zlib
import numpy as np
CASES=[('north', '安佑宫西小桥至西垣双岸栏', 232, 635), ('north', '安佑宫西小桥至西垣双岸栏', 263, 635), ('north', '安佑宫东小桥至东垣双岸栏', 418, 635), ('north', '安佑宫东小桥至东垣双岸栏', 449, 635)]
DIGEST=['5ff720fdbafc408123a40b01da892d4fe8e96209d149877c2406c1b56f8f374d', '2d5565fb483d8ea4525a7a9229677d1038ad34b6e22c8d5152e1d7f7b9817597', '96918228b5a190da30c32946cf31b1a014cbf83dea86f4af47f3f5551f27c380']
DATA=b'c-l?QUsuZk9LMqBY80a(&%mX#hf$BEyDqz_d&jk5X_!`)mR5!^Mnkd35W@6tX^4jD&*^Nh<L-6d-_ON&Dd-6X+k)WYxpz(V$KKNiTDJSBeWK4)vHPN}&?>Fjt!o=pb=}my(iYY1zG>g-2W{K^)PB(p)$M+3f9NkY?EY!Hv`0axwF`w>t&Q3#Y<EOEN*%79+A%s#5xW!GN$R4g-6`!fouO{KI9+zVLRTqaH>_Qw5lY%!*KW{FO4;4gMk(z&rj65W%Ggb4cW9Ebc2nA2nx>rHj5bU6C~tRPdq59q&hC-+n4VC<?y2^SimuPK7c@^LyO-K4dQA&<i`pA{OJ%#Ip!ZN0&M#Ai)~HG~+NL@+C<wI_rVffwl)5QS2})9m(v+br<tR^cRG=c2Xo1TA{nrx=9jGsMwyFNuC5ksS5Zec~awYc'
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
