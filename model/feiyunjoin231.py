"""逐格校验的增量表。已套过的区域重复调用时不写。"""
import hashlib,base64,zlib
import numpy as np
CASES=[('palace', '洞明堂前廊至西书房接廊', 1410, 2402), ('palace', '洞明堂前廊至西书房接廊', 1410, 2433), ('palace', '怀清芬两梢书格', 1472, 2371), ('palace', '怀清芬两梢书格', 1503, 2371)]
DIGEST=['a4087934040c4d23312685a0b843a90b171ce947dd49e69276a3a368378f13e6', 'deb92fa4ab92fa7fa64ac01c1695435680236d7618a69c888798c53bdb6b9567', '64985a26457f4f8ddca9c92dc54df5d34d092f57167dac3d23a5014f10d2f7cc']
DATA=b'c-l?aIg--|6o6qRu9_y8Y;HhCGAAITHw>M_0j4F(mgPlWw0co5OiGb)kv<7$;1pxa?yn|$<tO<5Qausy(z^^kUIf8k!AtL|oBsaerFU(*4EnZx+rI55+fTNq>DOWVx!e9aY(JlWyEfg}UIurbyYt+g=T6(A_aXS_F#UX2nkrNMzv<F+)lF}%>%-soI^CS7qIY|k-hcfbl-(2r--F6jpQj%O_hUEx{!*GMQ*A1G{cd{ywKN@@?=>H%UQn58+x*acfAMD!1o@%)@Y~ztbZxpZ-5#djUw(9b_xkSj-Rry8cbb~>bgb&1r_yvR4V8vUL#3h8P-&<%R2nJ`m4-?~rJ>SLX{a<*8Y&HyMoJ^4k<v(MbSOPeSI6JpzPUb@zD_si>DU+Pi}XeMB7Kp*NMEEc(l^jI&^ORGIA7;&H=W!8cfcKR2iyU7z#VX7Zp@9jvF{`HeZ;<x*!L0pK4RZT?E8p)AF=vaeXKrKAFGem$LeGCL-j-TL-j*%ZO9#Rhuk4|$Q^Qr+#z?w9dSq85qHELaYx({cf=iWN8AxN;U?UKn{X3u!cDjdH{mASgqv{3+%b2|9dpOrF?Y-zbI05<cg!7gQ*O#lxvA?+U1#b#Q`ecg&eV0Lt}}I=srpoXsy<bps!!FY>QnU-^%M0I^%HMx!kus@+zEHWop2}I33tk!a;MxWcgme|r`#!b%AInj+$nd)opEQ}8F$8=acA5acgCG@XWSWg&Yg4T+&Op7opa~hId{&TbLZSSH{)j9jGMX6%ynk2GjpAp>&#qd<~lRinW@jzXX-Qcnfgq9ran`@P`^;WP`~ij7Tg7Q!Ci0{+y!^RU2vD&C3nePa+lmCcgbCHm)s?H$z5_++!c4lU2#|36?es5aaY_Gcg0<C*W5LC&0TZX+%<R2U31smHFwQjb8~La&AGYj%w1>hI&;^VyUyHo=B_h$ow@p4eXc%NpR3Q+=jwCyh5AB$p}z3e3U0wIxCOW17Tkhca7%8<ExD&{bDsKLL8+irP%0=DlnP1(rGipHrJzz!DX0`w3MvJaf=WT9pi)pNs1#HRY6Z1|T0!mI*W8+0b8BwRt+_R~<~H1h+i)8f+ql@q#WpUsaj}hyZCq^QVjK01`bK@DzER((Z`3#HH|jU)H|jUu+J?K~ZnzunhP&ZzxEt=4yX9`VTke*-<!-rK?v}gdZn<0Tj=SUTxI6BSyW{S-JMNCV<L<aS?w-5n?zwyJp1bGnxqI%OyXWq?dv42Zxh=PKovrI^U1#e$Ti4mT&enCduCrC&s&Cb|>Ra`#=2r8A<_FCWnorxK@o@hCh!4S|Kk?W-ckFxYs*cY+dhW?{PZ#}ny>9zt`)vDc`)vEo_I0}Lrjzl_bN_b#!j-1~03Xe?Uj'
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
