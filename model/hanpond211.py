"""逐格校验的增量表。已套过的区域重复调用时不写。"""
import hashlib,base64,zlib
import numpy as np
CASES=[('qichun', '东峰下乐泉与乐池', 2175, 3480), ('qichun', '东峰下乐泉与乐池', 2206, 3480), ('qichun', '乐池西岸栏口', 2175, 3511)]
DIGEST=['94d9f8d0e5f5ffa79624883f6eea5c6d70d5322e380a62123e420d8e8a431a03', '35d5290992a3ebd964af4b256304b64f4a3f4617c91214df97cfae2cfda40d58', '1400bbd662a5a2cb1a7273ec7a55e8dbc6b41cb39aaf11c5da1af47664a12f10']
DATA=(
b'c-lRg$$HyH7Dl0s<1FH(o<i$vE!lYh<xTW`-BCKRBn}`*aF(-7r`w4oVg?EWtqh&1xz0lcb?fr%&Ih1~!uf9v1SZd4dEb8Gc^`R`p8hTLRZrgueGR=)dgk3gw@N489oG'
b'#wJA_7@9n-?+>;$s+{SQ6(ueN<HH0|3S$yYLG6DWYD&<qM`JLlK}T5@*u{4=3nJ{?0Lw1jN`-qF8zw0+0f?|Di~FM3z6g{HkLN9Jq*4LLi4Zu{T+UVd)~jUfN|h4+KpV'
b'*=Ux{viHFN`HOsD_x3bM}g7{Z>IFj3u&?9?1r;j&f4d&v_Bj5_kAz-9Yem-mGsKeb$>TU(dm@yW>83rIV~2nSaIE&>o#1s<+^*Wvku-<fA8fvMoO1be~x@;0tL_%nn58'
b'nhZfKZT0<LX3*AH3<a;ssR_U+L$Is8b2YE_gDLS1fo%H>4blvywcx*<CkQQ^!t~s{h*p^=z_SPJYlw6h%YUoH4D1fHW3<{w+wBQ~~?y*w3l2jkm)seQ)JuTkS!sh!xzV'
b'5maG=_X=0tL_%nn58nhZfKhT0v`Q18t#u=q+S3e_(V!$VmQ1$<8I`-lL}A=vwOFQOCKX=rmBek~(;#4qS_nV{=+8XtCt%iWX~*4SLV6#Zc)=YU5Gu9?6F$PykJ#85BZu'
b'XaOyu6|{yn^lD45?v>n#e`M`(Er!qt8bdxbfdXg>&7csPLknmLt)Mlufws^+^ro+fN2!P#=oWg@*T$n%$qjT1y;VBtpZDC`35}q!QgrGoT}ut^#9zR5Q)otukQQ@VEVy'
b'n7*?Mtjhf0@HFFWdGN4@N*mmT%8qh5B@%Z_^4Q7=2{Wk<d2s2A7gwbHfJ%Z}M%#}4J#=U3Wx2#ugI<U<oEfTqw43ZXf)fR@k-T0<MiR>Y3<carp0=~-Vnj_k_*(u+R%S'
b'Z0PJ1(2<Xh>D1)h)CCIN0(9&kv`jzrd&6JLTC;xpu669L`6helNb7XBWMiy&;$ygDKvvZXbvr)CHGxHHvNd5Y9!X~lrE(XBI+Qb4kGFxq7EYJAfgT;>L8*HBI+Qb4kGF'
b'xq7EYJAR_Zf_5zze-(y-Yy;!pJm98XdOV@qx&wFyKxTENFq~wy0wf9GwKmjeLw3tDm(v_s@XrOc{sm7!llWI(=F{#F+8k1^Fsxhg?q#CpTbNyQ?xh!MJ@=nPm7?WU3f-'
b'wokBp8!mOoA~9#v~Y%U`&EB3C1KClUppgt@_+t|7>oFq~$9`r#7vGnL5!u*YVg`$)%N$R>H0?Vb_<CRzgOJxEd(Aj1n?R$S5JBgp3k0O2{Z7qlAnS-C15}4{RQZth%>K'
b'ZjMbzCLx)GWD=4|NG2hfgk%zuNk}FknS^8#Qb;5P`wuN)^rSLUe5Df^GpX)w99>BYDJi6+kdi{mo-1X~l``w4%z7#AQ{1PxPjR2(KE-{C`xN)7?&gm7u*Op{ey8L-r+7'
b'~BoZ>mfbBgB_&ncc$Jg0b0v73tBd2ctR#xp8A(;a{#x8h_t&2XBr2g%rjWSDek2TIOlhRF<*874DKW|+({nek6ElLW25O#Iy_ok;Cw%qkg9Gn{5P&2XCGG{b3z(+sB>P'
b'BTne`svKRQ^=^(oa)S(BXUgUn9MPm^N%2Bj>s{YQ<FI+b4=!#%rTi`GRI_&$(;Jj#nso)8|X&KInCvN_nne+n&ULbX^ztzr#Vh@oaQ*q)#+zK_8;?0ufSiyide8B7Wga'
b'hSLi#6V~c<m)?dMzSKzO}UxB{@e+B*u{1x~s@K@lfV8$#kRA8vUP=TQWLj{Hk3>6qUws`54vI<!*C3RJ@_LO)j@lx`}p`@-{3+tt1ohk8B;-$n(iI);DC0<Irlz4G;1K'
b'ldQ{aT5k5<?}1N(_}4Dlt@IsKijoXtea}nXRUh(O9v+s#q&3)`|*i71k<7W5rrgu{u|b#tLf{)+(%3SgWvBVXeYi#k^KYGS*+kx=`V&!c~Q<3Re}bDqK~#s&G{?hgDds'
b'WHqp^jI05^lCx%54GeRb!J5IEVTCoU28Ms6hS|)pE*Sh7{2BZi{2BZi{2BZiR#?NjVEC6{7?%c<29pMp29pMp29pMp29pMp29rii+SR~FwOfBRW3|R#jlY`zZ#7j{Ggf'
b'Q-)jEzYl<uH`k~3Ljvc_bM$r_V2CTmRAn5=o1TQjC>=DJ$n9KX^QchCSDLL+Dl`OpLkpeZziLdbfq*}v4f+Mj!k&hn1js?o4&G#GC%-mq#ktQxL`_1xgO(Pul-5E?;a$'
b'cH9S08RPj8D#A??7bVDHaKl?+TgUoX@k=SrwvXUoHjUZFxkkPiBRc8-cdC2j>4L3soj=!rp08-o9z~BE%Ri{>e6DZ#afHC7HcimS{(rwdfzF>tgDvQrDb(#vDRX(#afH'
b'C7HcimTCBBLYq8d1t(CgB)>^4Q>!o8Q>G0CA!gh?%j<>KK4muokIOzBW)G?cN>}Wflt>f7`o~`5AI-afL**c!B(^<vQ3#o&Scb1)e!Mf#`t%!~{m7Uhcg}3KD;a=ypBa'
b'M~pO5(_^YI}K(fs*U}p5E{2{hr?M>HVIsReN#&kN(&P88iP>I`O_xdgfh2Uvk~Qps%2TlHGS6f5lgF-}pZ8cK?GsxxMcbUpJq0)V>yS-vXcb7Wl-sKu05JObef56DZ)U'
b'z3&s>FC7Jt?aPnS7fU}$Uo8DB&td5o&i)VjmFs?keuw_xx<8@+^Lq!3A25Ev_yOYwj2|$5;0yGD{~8C@lmjE#UH3P_#iNn'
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
