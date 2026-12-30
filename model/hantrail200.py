"""逐格校验的增量表。已套过的区域重复调用时不写。"""
import hashlib,base64,zlib
import numpy as np
CASES=[('qichun', '澄怀园东南冈下路', 2299, 3356), ('qichun', '澄怀园东南冈下路', 2299, 3387), ('qichun', '澄怀园东南冈下路', 2299, 3418), ('qichun', '澄怀园东南冈下路', 2299, 3449), ('qichun', '澄怀园东南冈下路', 2299, 3480), ('qichun', '澄怀园东南冈下路', 2299, 3511), ('qichun', '澄怀园东南冈下路', 2299, 3542), ('qichun', '澄怀园东南冈下路', 2299, 3573), ('qichun', '扇面湖堤路东头越冈', 1741, 3604), ('qichun', '扇面湖堤路东头越冈', 2237, 3604), ('qichun', '扇面湖堤路东头越冈', 2268, 3604), ('qichun', '澄怀园东南冈下路', 2299, 3604)]
DIGEST=['cba6f0a8ac91d9805f3045d82531f7d7611c5d49b6852dd02b45bc751563a6be', '3908864c0bd098e288e1cdac3000d4d965729b01c7b1641e1433f250e4f8edf4', '88aab84b035ad1b0868735087bcd2152128c86b0efe1b3f7ce9646bdca1129ef']
DATA=(
b'c-mFhcU)9Q5Ww*@<$Qu%VxmbDmA6MsqA6mE=}pdVdNIBCUQHsVm}X*n@4c9+=}kpIL_|11L_|cyiUkxYwzRi9`+g+<eLpih`}W<<u*X&}Q>CSJQRCD$r)0IA*bZVlou-'
b'X#4HUDnHq?$xHl1ub*>tk|+g;lJr+!o%fDS|l*>&y6?9!iXf1c5wXAB@afNV$XU~~vN6di^JQag~HGdObwr^?_|gQy)u?I3CoCmSjrXi;ZnV@HrZ5*>vGqodI==vZ_dI'
b'v$;XPDCf6lhG;YR5S!-qBt6ghN0nT1R9A(@#dpaD&3opCOZb5hE7Lkpfk}~=xlTjIv1UX&PQX>1?WO_5xN*%f-Xguq07+~=t^`Ix*A=Bu0_|O>(LGL(2aI3+ngkJlZ_e'
b'OOefw#_Ex8OAoGcv*lkqYj_#oLPHOK$ceCyubT1X-Sa%<~pX>v?ho~jcc-D<4JKkmEfl@tX*JZITi*;GNQ5J7Bf!G8)Q6}~vCw&M#%&8t>=ZVx#WWPtLcnm#G?Gw~K$s'
b'0{#oyfe$B)gx<KE=AHT{crqw)>fNlkJ&J>>1WQ%ev=?Jx}ZfSDUF`B>NKCmx;YX>{TjWBl|kpH;BDS>@6zZCi@QAcZt16?0qUeAp0TNkBEIt>=P<JCHooK&xuXpGo8X`'
b'`USOLvhFKtzb5t#v2UrEN_HCA?}&X*><21-B>NNJbccRMztAPW(j~v4-&ywunoh+G*3CrOteeFI%;GFL)aGzA<#6U)cFCnSm)bnC9h!~u-Olkq;Y7{hX$7pCiwZgEJXA'
b'!*eAX4C64oV9DHUa`D@O}hSAiB%QOUYRsET!qQ8g7ySXYCVvaS{_qoR&=%lS+@RF77mm1q@Ojn<&Gr~$1*>(K_Z5jCPFv<YoS&1eg1L9M6_wWF<Q8`_R`pq=PX^cVUY{'
b'ex6AR423x+7<1Fc1ID^8F|t0x0%R%TV2SC+W(_?pztq$66=y!m&CfHXgCYWtP`17*JwC{U8CXjbdC0PcUcPSQmE~SMWbP_?Sb~>^xdN29n~$`&yy4EMeW|~Ct4hdTTSk'
b'1p4**Wx^q5}$@XBE9_%7A*?q`%XkWA+JNG2ki(PuLODfq^vZ-WyvrBKz7b+eo{CnSrUHU}BUkZKr-ul{Du{S!9QV~^x5@^0R#;F*UpaiP-hN!e)zld6aRy!rD2DAY+va'
b'ZQ0DNvpHpULjG9MwBb9o%HqCD10Ph-!9{w-ike-cqtN&`eZoWp-YM>YSzyZniR?&<t;=i_LV3sBBb&mZDlJvb|wWvz#I-2UVjbsD_FhZ@5#gQ$*#VDzq3?Q<3M5aGLED'
b'QTeD6EkadP<a;BX<~T)E0jfX?Q6&`x-YBQJP7zgz%FzN;K}BKEYod8h5mkhWQ3*<*QdEY@*{>+*PSJcP>EblHIE^k2_X{gbKl}8vQ75(1X`EW+lx%xkw1(_jVhzOBq4i'
b'`ppp9f3ojTj8@a<HXS@45Xb+WVI+w-lmGQas7txU%@S%vc<XWs0TY$rvYu?4k|ZAE5gd}c;=S!ShzQ`I?{XT;ren^6mDwMzG7j(p}w-Xq&d=E!G`BwI^`nIoS$l5CEX%'
b'#qI=Nw$UxGe<siB-uPCnIoS$l58~<W{!O3NV54(GDkjhB-tt|%pCd5k$h?ePBKS6b0pbHD$E@D%#rL|=p=LGGe?rGpu)_N&m2j%$Vui%VkIbnN?BJ%tepMK9Qn+VWQ$P'
b'=N}y6ImIqy|Z8z1U6=<cCOpj<C+K3vdXtGMOf4wsUDR*mVZVk<?q3sD8tV~Zfq9&_wQe@{XPI7-}?hnl@XzmZq{h_%(<Y}hcHQlbcH8ef0xhph1uIX{jU7_i5O^<8t3Q'
b'dn|dR%i?XnI`J<C?od)8m>R*W4AF9@q4^=C086xTeQ7cZH_MH9fAmD>OZ>>2b|np<SPbDn|=Y1+}KzHQlbcHMINHGMfEDm7oMFMP;a*olW0s`d)K?XzmZq{h_%(q{6&M'
b'%&iNRK<0cg&KKi+G0qp`*H?_^#&~Xw=ZgLX`}8nq'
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
