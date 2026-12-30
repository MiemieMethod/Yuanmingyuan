"""逐格校验的增量表。已套过的区域重复调用时不写。"""
import hashlib,base64,zlib
import numpy as np
CASES=[('qichun', '澄怀园洗砚池畔盘石', 2051, 3449), ('qichun', '澄怀园见山台与药坡', 2082, 3449)]
DIGEST=['38833b0fd2322cc8dfa181b75d18b40fa649277819baa223a2d0ab8ed43afec8', 'b037841cd3dc421d5e2f7724928a7a0d8c3d9a73123b212287ba581e36c6e675', '4f2db2de65c0908c5c2b7dacd3a8841444c074de20fc9b6b8b9548243409166f']
DATA=(
b'c-l?VOLp2o5CzcI1Ukkh2Fyp|fDE=g$vg`PBpx&JHe!>=fbl2(EW=xfH^P|pq&`pYWOh%htLk-2I*8xG&!bP_{Y%3XL<gd4u3g*OA(VuE{9&qv0hEN4%BUgtX}=rm(x9'
b'}<jqMvyDV0Gr>*8x#yA*v~Y3-7=OV%!}BIDYS(%N65MwrC8X<u*0@1`VlsFcd6b7&ab(oeNpoIpiPp}$`<svj>+<EV3gi%RJ{H)-ceI#-p)6!N*QG1Qdju39+d(_@+DY'
b'C*e28!BS{-_uKU(JZB9$>PkESgMk#N}Dm|S^*VNla_X(0pyuWoV?Nq+SgB^VVpv{g=Y4CEyz>d+MCHBO*MluY6>;O8C1k`D35(fdTY~CsAebf+O8z<iXN2Pn_1b{bO<$'
b'Mt}C%DD`r_Si)#dp<(^%6Y|6A16RdDAm5ybu>LRwGeZ31MK@+SkOA2{{HU77msb*Q$%(BMW=BC}E2Q|ZqbYAo1zNRxa_!3<{V`H70(r;s_Qb^NR8bL)omKhs6ulBoRzd'
b'PKxE0F{<QxUsRE_d%5#tF2qPr2`m`?T|x?_<kvV{6ki>DKPP1Lg8fy7u)PO5{(eRB)emzGvrqc6PO8-@WA<K)JnN*C~{Q3A9@jP$5s}SkoB~*6)aFQlFtx{@+S1=;Nx*'
b'eJPbudZ!O|%04uVV`>8B_E)&H-=lTzK-$Gs%C}Le$EST(4EQvqGVW{1j7OU>hA!fiYg+NdiYIpYW1Ta|*PeOGXZ`^%tbO5aymIZ8wQsC_v$cPXna>;'
)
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
