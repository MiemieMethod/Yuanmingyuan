"""逐格校验的增量表。已套过的区域重复调用时不写。"""
import hashlib,base64,zlib
import numpy as np
CASES=[('qichun', '云漪馆后山横垣与四格廊屋', 2777, 2827), ('qichun', '云漪馆后山横垣与四格廊屋', 2808, 2827), ('qichun', '云漪馆后山横垣与四格廊屋', 2839, 2827), ('qichun', '云漪馆后山横垣与四格廊屋', 2870, 2827), ('qichun', '云漪馆后山横垣与四格廊屋', 2901, 2827), ('qichun', '云漪馆后山横垣与四格廊屋', 2932, 2827)]
DIGEST=['c2b6cab42063e7d272f4d1603ddb9d23096723817a2c3bcac6cd35e1d80b459d', '0f13cb11bd639377115697bf2e7b3baae36c36b5dcc65adb88d11e6b79ad6787', '7a70c24eaf0d8bf409853ff42a5cfd2e84be96a7004fc21df75b28bb1418164f']
DATA=(
b'c-l?bS9=@Px&UB>7TF`s2to@b^cs3Ep(maq5S>8iC2^H)*-}iece&orx#KUK>-`_-y>|!@dJ7%4XEgJ|-TN$SG;7xS%Ccrvu)elOP^)cQy*KSc`xbh2<+j!P8QY&$(*b'
b'lK9aQL*<!cW%wuV*(8w#zc?M?g8zO*0hPpjzwI*<;cgJ}(|3dY=b%zek)cg%gq+;_}<$J}?!eaGB)%zek)cg%fb>l|C>*g99*kM^h4bO0Sl2hqW_hE@ehp&gs{rhRB%+'
b'K=|9)pP(INC(luw1&2iZm6v+X7DL}MxWCT`hvcsujp&~hQ6im=zGc|Y-PC`m9~$L6<SgIls==+X$O5lU(#3fHGM<h(s%Sd{ZMM#>L2MR+DUnwt`tK<Z6A%zJ~sQ<>|?W'
b'!%|15!*z9AokIg<d``GMbvyaWb(vS2L?W8=~tJ%k9pNNP=L?j|25fO=qNJK;;A`%gih=@c)BqAaa5tV)@mCrsg`^4-Mvrj}$B689~J2rhvpV8;EgTA0I=_~r0zM*gFJN'
b'lk}D3wP}DsobhlZu?`iZ#JM*Jh=Dq@QRf<vCNAGj%yr7oBy{Sr?sk(ODM<b#YJ^2X%2!x8ijxUbo_PD_-|(b<bA!Z1u9zWTkde{v0EoW2k%SKDwVCpa<z8dYB%eN9i$o'
b'oSvY3twyZXQ0q!<TYUjtNEgw?bO~Kbm(hCKKw}hBLMdg`rpxJyLU|YO7`u|LqN{1i7594H`{;gpfF7iW=wW(<9;L_Vae9LCNE|66C$<Z*U5M>Mr3>gnx`-~OOXyO%jMm'
b'cz8l#vJN-3i@T~1d}hpwcn=xVyAP`(S-2Gtr|N7vI0w2_v4%e{0T-A@nDgY*zROpnl`^cX!(Pf%VXM%0KAHDW}K7;0UR*ulgOCU!8fgNYqX>|kOC6FZpL!Nd+Gb}+Gni'
b'5*PrU}6UoJDAwP#11BQFtLM)9Zc+CrEBRrx}I*JjkHAfTC4l$etLi&q=)EXdW0UO$LMi-g7WHJ?O<vLhZ<Jzq1KhkD`Bb<rYd2o5~eC)suHFuVX6|QDq*S;rYd2o5~eC'
b')suHFuVX6|QDq*D#T}fBb)pSje+QHNgrgkv3gQ*=%?O>{JRcm!0-A@nDgY*zROpnl`^cX!(Pf*@ht16nwx2*i@1#}@@L>JQ~bSYg%>uCdxQA`P?lu?^5rz@yKSJG8<HC'
b'+=_PkAj}N7vI0w2_v4%l6TBshxC9Q0ZE_j;^O0Xd^wf{Qt~oagV3z8G4qUqvz=b%FjciMK@RzRAYzGp>!A>PDjv@bQB#;$I!8K934+<=>$5FPNI|P6grhoqtodOI+M<#'
b'C3<T496MTM+0*n4JxkBg^Yj9}SZdqqm*{1Bg<hrCC_fX9Iuj0c2pvj?(cyFi9Z5&g(R2(QOUKdiw3bew6X_&6nNFco=`=c>&Y&~tEIK==R^uExm(HW}X&o*3mZz3ac-3'
b'CU_A<7YvAvA#Wo$2Fds*ovdYN9KSLro+z0|hVZ_u0c7QIdH(7W^=y-y#|hlTRr;XX3<F?~YYX(#0;-%%&uD%N7L7K^o5ti@t27HhFsi^W<j)?%?1i?vv+#bPZMYq401#'
b'ab-ZVzCyBwOFjhVl5VHu~>`6S}fKookQo+d2~Llqm4l<>S9rssLF||oT$o)s+_3GiK<-b#Zr0HC8917b&04;L|r24D!oB((p&U4y+iNPd-OhiKp)aa^f7%x+i54|r}a^'
b'%^{V3}I!>bFBsxx_<0LvxqT?hwPNL%^I!>bFBsxx_<0LvxqT?hwPNL%^I!>bFBsxx_<0LvxqT?hwPNlPhMARjsE)jK!s7pj$BI+tF(NoJO>Cxg;@H9O`&(d@BJiS0Kmd'
b'g89s&A$GR;q8M`c|daOXX3Qin>(PrJ^nsb*ZRJMO`ZDQc;(Rx>VGqqAnG6si;duT`KCTr(8pa(4lk~9ZpBkk#rOtO~=r&bQ~Q|Yv}|!kxrtM=@dGZPNUQ53_6p}qO*fk'
b'UrqJZR9{W?)l^@tv@u9UU8+iD<u|`XFVidZD!oRpm&$u%rZ;AKW2QG|dSj+HW_n|$H)eWcrZ-mlh(4xIXglqsvx91;=g_%y9-U9?Xk(D+3;#TCyVM)>CcQ;((>wGoy+`'
b'lU2lOF*L?6>9w4HWR{(r?#_XJlIy71=Bw1viLf+lH-rfG({G)r?dPd!?oMe5Ulw*G5ueJuz^%KvPFVi$Ua^05V4q&^K?v9(bCU(u4W{A3;!8PF}1UolH_G*7+qiu}Hn7'
b'O77I+Ug!ll%LlE=e6P3O+hubiEgG_=vKOoZl^owPP&UW7s{Vw3ysqRP0|!i(+qWe^DNELJoRXS7O77I+G<^vC_irm&Kp5l!z$fKHwD$_Hqp&=3*Ab$(d~2x-AQ-R-R^b'
b'|Z7%iX+AYS$X@VwwZpzp+%~03pW{u6!JoS8T!Pp}8Y2b5PJ;xH|eKpWmgR+8DV>i-Gw25w}Tj*B0jc%tq=uWze?xuTabE*H<wip|y37Yh|DPz+#LtUSnH8w}{)bqIoV~'
b'f<MfzNF<wp41^g#y1LRco4A(@gGXazB&%ncUChekS)bxu41XOzvmaG_$6eHO;JPW=%6|npxA#nr7BCv!<Cf&8%r=O*3nnS<}p#X4W*brkOR(tZDT`OQnXLF3{<!D$rI1'
b's=scco9Pz1m2RWk=?=P+?sAX2=^ol#DqqvKHEmndwl!^A)3!BjThq2RZClf}HEmndwl!^A)3!BjThq2RZClfS*6;FCH_}~nH{C;<OZ{j0DJzZB1WnQuP16i@X_n?_o_e'
b'%Ei`1t9<!7I2&Xu;%I8D$bP0=*XP?u(Dj^?RH3$#dm8qn5%{dIk<QJ!Qf{XM#2S$VA0f?WA8MJs}8Y!}*<cB9>C4_Zm}LirhK#MmeW)S#vrgvKIj(Vn!ID^?ksFEmn~>'
b'l)5=4d=Rsb6unCWtDy#9V_)a{Xu`yU-WmW6}4JWX$9><yV7p7JMBR$sZJv_N&z*fNg+klqCIIZT17L3h9|O0vouHZLA3@wS}2t7$D*-54Jbde4)rtrLch{)rB>8_r$6X'
b'V`iuUiS`gch*nY(JBeoy0{fO;HY(HZA5!;X0e#G`8wjZ(mi0wygKVth4+mG0O#P*}o=0YRINpPrEZJZ`(lBQ^yX3Fnt)w(oGb2LvqTA)Sh)1cIoYx6VpaLzx|FZ3(@M!'
b'(Y^^e6pAf0xRuRHYTP3++m~(eAVdt)x1Q&?p7epeBVBQH%DZy=WB;O8sAPR<2epwQ8wVORZX}Hl=D)sy3x+Q>r!%wPRB)sI-E1p<QV=+MV{Gl~kt@8l`|5)TEFiYSEsw'
b'7p<cF<XhE^Ox?)TjZEFh$}4`SKj=^Ti}Lf|P(RZz^eg3OmEpc^DYZ{=LK$k(U#E=CP}g5)jm=ZfUl)w^Y2dH<8KmJ1(r^Z8ID<5tK^o2=4QG&sGf2Z3q~Q$Ga0Y2OgEX'
b'8$8qOdMXOM<7NW&SV;SADn25FS1zD}Y1*P}{XXq+Z!lBQ^yW~fWEG)ME)qXk-|J`HH=zphxnT-Ar?h)R7L(CqSwqFMIKO7qmCg+jIRT+%H2Wu*a4EqBgl`O8VA8S2t(p'
b'<3Ceo8@_^QjZpBk@_^Cy!SNqo~GW@)O(tGPgCz{7JXrwW~fWEG)ME)qXk-|J`GAexi+t-%_2YY3>|8cy40fq<r&qKQB4`ulu=C?)s#_98P$|gO&QgcQB4`ulu=C?)s#_'
b'98P$|gO&QgcQB4`ulu^~}J7(W8`;OUn%)Vpx9kcJ4eaGxOX5TUUj@ft2zGL<sv+tOF$Lu?1-!c0u3+45o(iR%037VuSnx+}*(k#u<JoRXS7O77I+WN0+*Ds&#hM8Pxk@'
b'_^C?s86tYDB0;gla^nMucUqR$8P!4QO&XYs2z))=JYfL)}8PvRZ_yMW|YYszs<;gsMfTT7;@as9J=oMW|YYszs<;ghl>N(KO9amu6{>=BY;uv`Bp#lzMV){!41O{J&|f'
b'HYilpjZkL~b@ota4|VoXXAgDuP-hQy_E2XJb@ota4|VoX9SYT<P#p@@p->$P)uB)w3e}-d9SYT<P#p@@p->$P)uB)w3e}-d9SYT<P#p@@p-^WJb@ota4|VoXXAgDuP-h'
b'Qy_E2XJb@ota4|VoXXAgDuP-hQy_E2XJb@uA})-V5WHq60FJzAhe>eGN`ma{RE=aD>*<ay*bipaaCNS;UXJd)>;Jdet^0AuC%P0%Dw(KO8zs+GAP$^A&~M{+-s`;pv_<'
b'bEXgBe@^R{YdT)HC`ysw+Wi0DVi?z|7Xom*I#F8j^?RH3$#dm8c_abrJ75nF3pz8e=)2yPd%SoFt$j28u(oPrXebRA)TZy^=Lr(@95PPnJY3^WUk0u(RM}K6>V3vUD0;'
b'M<>gGb&^S%dBu&vY%}|$SX^!TpM+>w_eHu_+6C*V-QWGOJF;WvFH8D~XBQ-Hn6C*V-QWGOJF;WvFH8D~XBQ-Hn6C*V-QWLBDj@4R49L!MuL@n>nTi&0yygzSwf8O%`yy'
b'g9Q%lq?|_vbC|&s*M~x4b`Zd4JyW{=DV=dCU9rmiOl^@6TJ_pI7%CtL<6lYNhGr+O${sl$G+aRpsX@{SV<mku?'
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
