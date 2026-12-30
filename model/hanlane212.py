"""逐格校验的增量表。已套过的区域重复调用时不写。"""
import hashlib,base64,zlib
import numpy as np
CASES=[('qichun', '澄怀园北部横巷', 2082, 3232), ('qichun', '澄怀园北部横巷', 2051, 3263), ('qichun', '澄怀园北部横巷', 2082, 3263), ('qichun', '澄怀园北部横巷', 2113, 3263), ('qichun', '澄怀园北部横巷', 2144, 3263), ('qichun', '澄怀园北部横巷', 2144, 3294), ('qichun', '澄怀园北部横巷', 2051, 3325), ('qichun', '澄怀园北部横巷', 2082, 3325), ('qichun', '澄怀园北部横巷', 2113, 3325), ('qichun', '澄怀园北部横巷', 2144, 3325), ('qichun', '澄怀园北部横巷', 2175, 3325), ('qichun', '澄怀园北部横巷', 2206, 3325), ('qichun', '澄怀园北部横巷', 2237, 3325), ('qichun', '澄怀园两湖间步径', 2020, 3356), ('qichun', '澄怀园两湖间步径', 2051, 3356), ('qichun', '澄怀园北部横巷', 2175, 3356), ('qichun', '澄怀园北部横巷', 2237, 3356), ('qichun', '澄怀园北部横巷', 2268, 3356), ('qichun', '澄怀园两湖间步径', 2020, 3387), ('qichun', '澄怀园北部横巷', 2144, 3387), ('qichun', '澄怀园北部横巷', 2175, 3387), ('qichun', '澄怀园北部横巷', 2268, 3387), ('qichun', '澄怀园两湖间步径', 2020, 3418), ('qichun', '澄怀园北部横巷', 2206, 3418), ('qichun', '澄怀园北部横巷', 2237, 3418), ('qichun', '澄怀园北部横巷', 2268, 3418), ('qichun', '澄怀园两湖间步径', 2020, 3449), ('qichun', '澄怀园两湖间步径', 2082, 3449), ('qichun', '澄怀园两湖间步径', 2113, 3449), ('qichun', '澄怀园两湖间步径', 2144, 3449), ('qichun', '澄怀园两湖间步径', 2175, 3449), ('qichun', '澄怀园北部横巷', 2206, 3449), ('qichun', '澄怀园两湖间步径', 2020, 3480), ('qichun', '澄怀园两湖间步径', 2051, 3480), ('qichun', '澄怀园两湖间步径', 2082, 3480), ('qichun', '澄怀园临南湖门外石沿', 2175, 3480), ('qichun', '澄怀园两湖间步径', 2020, 3511), ('qichun', '澄怀园临南湖门外石沿', 2082, 3511), ('qichun', '澄怀园临南湖门外石沿', 2144, 3511), ('qichun', '澄怀园临南湖门外石沿', 2175, 3511), ('qichun', '澄怀园临南湖门外石沿', 2020, 3542), ('qichun', '澄怀园临南湖门外石沿', 2082, 3542), ('qichun', '澄怀园临南湖门外石沿', 2020, 3573), ('qichun', '澄怀园临南湖门外石沿', 2051, 3573), ('qichun', '澄怀园临南湖门外石沿', 2020, 3604), ('qichun', '澄怀园临南湖门外石沿', 2051, 3604)]
DIGEST=['591bb5e55416ef1886050b94c4c825734c35d32beae499c7a3d6c890a0b2772a', 'aac0703c1a066d2d78318e1dd6de1bde7d3cc6b08824919f92422a32a4826844', '94b869197cf4008e8f2884b6b32bb49e2fbdc8b1b9536010cd90455c5ba18248']
DATA=(
b'c-mE(Wq4Fq7e;T8WRhWmh6F2xLh%GmaCa>_K#MyBOTrK|fk1J$04;4(!5OTSdYifzt)@nS0>xeP&EDtC`kww<&wBUX=bSsq*qt)2md?%sjuYaP3D7QRH?#-x2gvUg+8d'
b'xyb^A#7;||~s;$BymFF=O^<aY8~@;RZnFvw-e?+vFe0&-JV0O!F);tDdQ5NTo3B2ZDN7!(B+hoYGh!{idAB}q%+O5@7l9)rp<<#FoDLFK7?0#^a5Nbi%>Re~y0R|QuUR'
b'}EL4DMD}H4nuEhhtONNx0Px@u}~aT6RHK(w&Zr|Sn_-8lGY=Q$0gwE;~GE>nbL^5#!wTeDbx&VPHzk5wS-zx*BaLb*A~}~DeXx+kaqkJy`!nnySVpo@8dqeeTd73K2qv'
b'r$?bH;b+P34b|vjbD)ce#6X;Xz5c-U|&!I20?kT7{)C21IANo>zdqKUSK9JOX1$_;D1APm92YnA6VYQ>Wd!b{b$4O7%PEz*+?nme+=x6GFfqsQ@px@~D9r^?Mle)ifr`'
b'XlsxYN{~Aw5g_4|EPX4_$!%g)Tyun0J{qu4pQMFIUxdvE+8TLftI+^f5Qo9qK_{Pe|rn!(G$odvVv<%XM8%+zs3feKinw6L*u|Tew@e+qm1zyMw!<^W;DIF8|4Qbyux$'
b't)VuS{NA=uJE%R>0qRI^C#W-P^t5DlaF1Qx<N4)2?!KN#+yfq&2e^mSJ!IY^)_9~HA6N=;K7_JK<ykaWr^G`EP<=~&Zv&_y)QGyqP!p&rb<J?iExC24x$HhyPm~SGt{h'
b'J=6*7A^Bx#5zcr`*ujgvHwCwL9=sLQrwdh?Rzr8lo9_^OuA6MVJGr**NoI9yF!EnIC}9ZTlb%B1y3ds;H<8j^MMlM0!uVMx+Y_8dxTNZ!AMX<E>d&nW~Iw&eE~fr>)Kp'
b'eU#~z0pt%Ym~s1gi1kGpsG+cdaL7lS~BMd^PC9td*vK1PU+ILm!%MWT`<&#)Qjtj>xb(PJxw~mlHWTJ8UzidZU{7#DZ`-Qq$6-6aiegfp)sUmS#2C?A~cD*$+#panKT7'
b'A1?R&}g;GhULDSj63}_}ai@MoR8uQYjIiz!O8Mt}4`OveZ3s`L-=^|(`v;<m8$1<iYCtU%pBwdADja!3T3#}tv4{czzOlTvtiMq|ubIf}l+CrL*lfUtB{Tt7)WS*PCNh'
b'3%jNFzwy>N22g=w4V$r-0IZOFriT?ji0GluPQk47r^UD32>xmlw)MnjZ>v1*e2j=YqmXBXDk90j79JBcTlHvMq%=a!L<Z$V2KOjilF5wxtkF3z8NjEy(pNL|RDK$hH*X'
b'Tn?m#HN65|g|0!@p&QUm=$0k7bK8>Ndx!Kc={=n6r7$}+9kQ1qq(w-Ju+yTXMM;b56_T_VX)#V&jLA`4-6(pam|UE{zv5i`;+kFvq|w^@uO**z(URYL33nNiDbeg8nkg'
b'~tAci!Cv;;dSL0W>eB$G>$mLx4jT8gxk&N~-KORGC?$)_Eq*-L3UO6!%Bjxx+E!<5HxhQyV{mDMTY9>*Cv6L94;J!{G5{DV7(la6w9l*g6FJ;4=vLVI(R!UOc1CBIkdD'
b'sZ+6+MA;kOe-?EB5B1yYSws?^hsSUM=6+ABCSMPNq6v9Ag!$FDd=zLG;{`%DV3R0S=W#$RXAl8(kiS`m9tePtx9h-(rTQonx0(J>ZH|4t24O<X$`J!4JOC3t5|wtN#i('
b'C9BCYBP12gAHA!o+ZY|cWrFD|lrnfe|wMpyHTZgM*oTPQ>t;^)PS|@2edh3zaV{$yb@ucxgPS8}|@g(q$CqdIhS1=t9O@Jmslc34;CNVFWG=+2u&WD?dOQm-j>2%T=&`'
b'f9+G#g5T(wQ=c$#Y3FNON#<UF!1~)#q9@;E`!ST|->Mz&m8)8sQr87&T^IW9Bu%HNiE-HN`b!f6Z{sscRls*SHqcwP4+r)U{;Kt*C2-YfW8i)@XxkLtR_W)|R?<%xgzo'
b'dt7_=(gD|j-j2AA^mby6PPoqOr8BMzt_!X!^Sa`?QP&Okl-3<_1?i|IpK}a%9CrdbY02;X0s0a83HllOh2CGG9M+J%bZ1vRa6Q!>b_MB8OK#^a+}qGQmi*p#se6y~eNv'
b'g+i^;uMw>Pdgu8($z>x1*+ytux&zPNtO>&J=u<NC9gr`7Fs1!<opx3eF20Cy1gI_?ne4d^f=YdoWMvc@y4JAicu;097RkUbBgZV+xTb%W_0LfsJDP~1@VGECF0E<<i-n'
b'=9zHTk<(Oa656kpxvZ<nBs@_QYWhoS0}3t$Bn>^z>UO>#Ers@;^d>*{b<}6?GQJHlaEy=pT-Prf;L-n>!-1?+VMQ;7TgQC7onHv&BDD5y#l=oy#{TCWPjsyitKNku9js'
b'fMAJlepU7&7`hHT<@$`--9Z&BBdMA)h;JQqtcOvOTdM9bGe6pUT=@MwECG*MJ)Ga4nLAsK36||bVHMq6VI(pYb8|cWyZG^HQ+4E%fY$(f;IZ+a65@`}?vQCj#=VV@;4b'
b'6ozpn0xf$9zjZ{kFo;0_qmx7U34-vMia$GKC$akfw09DWp?Kr;z%1Z{Z{LkxnI@%3ocolDw-*<y}>(c1*D3)^}B@ysJv(U6r9EC>ctjcM9`-q*F;#ano?qaWil;akHS='
b'P#TmD$=Rmyj?qvGB<XZcKAk;J=UUC6cZRwYOJ?#+dS^0uCX;9Jo#ia;tzpUBzcelmR}-q`3ij5<)q(0l^`Lkt0jdu*U|vI9Bd9TZX@YBtYesK#(iTul>RLgqp*B!kI@&'
b'?)ncRW8j-;J%opD{DuJm@pJq2}#dO$s)UQlnS5A(dZzED5*(jWIU?iqRqkPd_fQ8ySG0u6<R(J>qv!Q_$DjUpY58-p7QjiWaamjcOO=WI{#?)q$<l3>Yv7j7uU6|9qvG'
b'&<7gNTVZ7pShA;!MbE91(GT0+$TwAN;*^0`Nle(jyZY``Ne{va!`3o<`)abRe&m5GQU_bb(NsX)K$S%#Z|*qXG(%4v(q`8cMdz9%TDLgVW_VqbGEs3WYCep|8E9sWYCd'
b'8$2>X=C0H^Y^VpS1lc5w#=6P+tC-^In`8-DRNuTuuf16?`%92}uoARvIMU%#mmcW(7mBN*V$}r_I>dHcoLn+kBt`@MX1?+hN=|b(0bRo~w3%P2G=v~C*MWl=AUCguh5;'
b'~UfYPEz{=cRNkC0$CojNWB@f3S>nIq7oJ<)kY}SLivWS~BlTR&v*ECF`yvT}8TzbQS4p($!2}&AMw?cMZL3=v_;?mfp4Wt|MK?iPq7(o@=$9$?NIeK<@_94Lquu+Iz~9'
b'`K~WhQ~91hle?Cg+_lW)u4N{7Ei<`mnaMTC<Q$pY9ofiEH*$`Rq?<@Lk!~X0OuCtLGxyL8O|ulLb<eSv=Q-OJuErMJ3rsd7?nUZe)G6X#!o5Uq7Hect_cHTdrtTHoE4W'
b'v2uhRP(?ltzZl{L2Fwy~FOyc%rtM1+_-kA|i|K3f;6SItnWr4XIBoq5}tw>{8n(jB_)X-lTgxG1PN6b;2#GQX<Z!Q>q}S?2BJS#+oFRNOAUJKTlaP4Di2^LxeZp?8mVi'
b'1YL9w4t+*)cLhe++N&Xy&B^7F>fDkKXv={T8TTrJC6feH`tPS=W#&mhC;)r8xD<tMna>Y(e#di#<IpZ>JmxE<0jxHLX$`*GbIU1rcTaw5O<L4_d0hy4sqAx5cf_FacAW'
b'X++psCyoq~@y0=N+(eylY;Xm}Q)(O3bdmr}!?n5YB*AV)MJ6->$kF`$d6X;XuGw5^Z3+PKeSA3~gQruVk`s6EJSKQZ17cKdmOO{OC*W7FSMoHW^xNmXa;=W_u?{r;p-{'
b'Zd5$4%T3);NMYO5IWB9m5@??l|inr|yK#lTTDaVcKCR4yxg5;hfYdu}~Z&Q%>?r9ict(u}~Z&bw9A~kGihVPtecMFVL@04)hySe&^c%LHZ}@U!<p?zo|QoI|H4i_aEpS'
b'9p`ZupnvJT2wkG%GVTg=mELRAT_?RkdXw}PbQ`(@-G%N!_nGp5$qz{%k>+wIIG20sxtd;u<o5@;{Qe-9-yh^M*@+A~L*harWi@d^X0<%j<-z5}<&6yPFQ2C3@==!`mp`'
b'(y%eYY12xZ+c>cViY$Z+d~%o^d5;dWg^;v#SnIJb6)bL$jw1vI@3U4gDza_cV<jJpoquw?dP>i!3dF*!W'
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
