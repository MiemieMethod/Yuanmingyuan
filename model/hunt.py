"""大水法鹿犬池。以图73十三座为平面底图，第十五幅铜版取侧貌，石鱼另取实物。"""
from huntbase import *
import numpy as np,sys,json,uuid,itertools
from scipy.spatial.transform import Rotation
from math import pi,sin,cos,tan,sqrt,atan2
from fountain import X,Y,Z,I,T,V,unit,frame,turn,mid,ring,tidy,fingerprint,ship
ns='ymy_hunt50'
def ident(i):return uuid.uuid5(uuid.NAMESPACE_URL,'ymy:hunt:50:'+str(i))
plan=json.loads((reference/'plan.json').read_text('utf8'))
palette=[
 ['waxed_weathered_copper','608978'],['waxed_exposed_copper','a17357'],['waxed_weathered_cut_copper','587d70'],
 ['waxed_exposed_cut_copper','926b51'],['polished_blackstone','2b262c'],['gray_terracotta','47362f'],['brown_terracotta','6b4933'],
 ['dark_prismarine','33594d'],['waxed_copper_block','b45e44'],['raw_gold_block','cf9e3a'],['gold_block','f5d366'],
 ['black_concrete','161419'],['smooth_sandstone','decba2'],['birch_planks','c6b27e'],['bone_block','e8e5d2'],
 ['cut_sandstone','d4c19b'],['smooth_quartz','e9e4dd'],['calcite','dfdbdb'],['polished_diorite','bfbfc4'],['tuff','716c68'],
 ['light_gray_terracotta','846a5c'],['clay','a3a6b0'],['deepslate_tiles','34343b'],['white_terracotta','d6b3a0'],
 ['light_blue_stained_glass','77b5dd'],['white_stained_glass','e6f4f8'],['ice','96bde5'],['packed_ice','a7cff4']]
# 每件独立锚定于原位。水束与雕像分层，便于从原版存档独立抽查。
groups=['铜鹿躯干','鹿蹄和四肢','鹿首与耳','双角八梢','猎犬躯干','猎犬四足','猎犬颈圈','猎犬头耳','猎犬蜷尾',
        '端兽颈背','端兽头爪','端兽卷尾','墙沿石鱼','眼口鳃鳍','脊鳞和尾','鹿角水','犬口水']
D=V([4204.5,69.,626.5])
def center(k,i):
    x,z=plan['target'][i]
    return D+V([k*x,1.,z])
labels=['鹿']+[side+str(i)for side in '西东'for i in range(1,6)]+['西端兽','东端兽','西石鱼','东石鱼','角水','西犬水','东犬水']
anchors=[tidy(D)]+[tidy(center(k,i))for k in (-1,1)for i in range(5)]+[tidy(center(k,5))for k in (-1,1)]
anchors.extend([[4170.,70.,611.58],[4239.,70.,611.58],tidy(D-Y*.1),[4194.,69.,628.],[4215.,69.,628.]])
dimensions=[[12.,15.]]+[[11.8,7.5]for _ in range(10)]+[[13.,8.]for _ in range(2)]+[[4.2,1.85]for _ in range(2)]+[[18.,24.],[30.,12.],[30.,12.]]
assert len(anchors)==len(labels)==len(dimensions)
def rot(deg,x=0):
    return Rotation.from_rotvec(np.eye(3)[x]*(deg*pi/180.)).as_matrix()
def end(t,a):
    return (a[t] if not np.isscalar(a)else a)
def curve(points,n):
    from scipy.interpolate import PchipInterpolator
    p=V(points)
    t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,:3],axis=0),axis=1))]
    return PchipInterpolator(t,p,axis=0)(np.linspace(0,t[-1],n+1))
class Hunt:
    def __init__(self):
        self.rows=[];self.keys={};self.streams=[];self.muzzles=[];self.tips=[];self.feet=[]
        self.pin(0)
    def pin(self,i,a=0):
        self.side=i;self.base=V(anchors[i]);self.A=turn(a)
    def world(self,x):
        return self.base+self.A@V(x)
    def mark(self,key,x):
        self.keys[labels[self.side]+key]=tidy(self.world(x))
    def box(self,g,m,o,s,r=I):
        assert min(s)>.0004 and np.isfinite(s).all(),(g,o,s)
        self.rows.append((self.side,g,m,self.A@V(o),V(s),self.A@r))
    def link(self,g,m,a,b,d,e=None,x=X,extra=.012):
        a,b=V(a),V(b);v=b-a
        self.box(g,m,mid(a,b),[d,np.linalg.norm(v)+extra,e or d],frame(v,x))
    def line(self,g,m,pts,d,e=None,x=X,extra=.01):
        for j,(p,q)in enumerate(zip(pts,pts[1:])):
            self.link(g,m if np.isscalar(m)else m[j%len(m)],p,q,end(j,d),None if e is None else end(j,e),x,extra)
    def tube(self,g,m,pts,n=8,ref=X,depth=.37,cap=True):
        # 横断为椭圆，五元组为中心、横半轴、竖半轴。最小扭转标架随弯曲中线平移。
        # 每段的八至十二个斜面沿截面边缘接合，中心另有承芯。尺寸均由局部取值。
        a=V(pts);cent=a[:,:3]
        if a.shape[1]==4:a=np.column_stack([a,a[:,-1]])
        assert np.min(a[:,3:])>0
        d=np.diff(cent,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]
        t=np.vstack([d[0],d[:-1]+d[1:],d[-1]])
        b=V(ref);sections=[]
        ph=ring(n,pi/n)
        for p,ax in zip(a,t):
            ax=unit(ax);b=b-ax*np.dot(ax,b)
            if np.linalg.norm(b)<.001:b=frame(ax)[:,0]
            b=unit(b);c=np.cross(ax,b)
            sections.append(p[:3]+(np.cos(ph)*p[3])[:,None]*b+(np.sin(ph)*p[4])[:,None]*c)
        for i,(s,t)in enumerate(zip(sections,sections[1:])):
            s1,t1=np.roll(s,-1,axis=0),np.roll(t,-1,axis=0)
            for j,(v,w,f,h)in enumerate(zip(s,s1,t,t1)):
                p=(v+w+f+h)*.25
                H=unit(f+h-v-w)
                nrm=unit(np.cross(w-v+h-f,H))
                if np.dot(nrm,p-mid(cent[i],cent[i+1]))<0:nrm=-nrm
                W=np.cross(H,nrm);M=np.column_stack((W,H,nrm))
                local=(np.array([v,w,f,h])-p)@M
                u=np.ptp(local,axis=0)
                thick=depth*min(*a[i,3:],*a[i+1,3:])+u[2]+.007
                off=(local.min(axis=0)+local.max(axis=0))*.5
                off[2]=local[:,2].max()-thick*.5
                mat=m if np.isscalar(m)else m[j%len(m)]
                self.box(g,mat,p+M@off,[u[0]+.013,u[1]+.015,thick],M)
        if cap:
            for i,j in ((0,1),(-1,-2)):
                u=unit(cent[j]-cent[i]);v=unit(sections[i][0]+sections[i][-1]-2*cent[i])
                r=frame(u,v);k=min(a[i,3:])
                self.box(g,end(0,m),cent[i]+u*k*.135,[a[i,3]*1.46,k*.294,a[i,4]*1.46],r)
    def rim(self,g,m,c,n,a,b,d,w,num=12,ref=X):
        n=unit(V(n));v=unit(V(ref)-n*np.dot(ref,n));h=np.cross(n,v)
        p=[V(c)+v*cos(z)*a+h*sin(z)*b for z in ring(num,pi/num)]
        self.line(g,m,p+p[:1],w,d,x=n,extra=d*.24)
    def gem(self,g,m,c,d,r=I):
        # 带斜坡的椭圆体，叠置在接头、颊和眉弓等局部。
        c=V(c);d=V(d)
        for i in range(3):
            s=d*.759;s[i]=d[i]
            self.box(g,m,c,s,r)
    def serialize(self):
        b,g,m,c,s,R=[np.array(r)for r in zip(*self.rows)]
        assert np.max(abs(np.linalg.det(R)-1))<1e-6 and np.max(abs(R@R.transpose(0,2,1)-I))<1e-6
        p=c-np.einsum('ijk,ik->ij',R,s)*.5
        q=Rotation.from_matrix(R).as_quat()
        q=np.where(q[:,3:]<0,-q,q)
        rows=[[int(t),int(j),int(k),tidy(r),tidy(w),tidy(x)]for t,j,k,r,w,x in zip(b,g,m,p,s,q)]
        out=dict(rows=rows,anchors=anchors,colors=palette,groups=groups,names=labels,features=self.keys,streams=self.streams,
                 feet=self.feet,dimensions=dimensions,bounds=[4161,65,606,4247,100,650])
        return json.loads(json.dumps(out,ensure_ascii=False))
    def stag(self):
        self.pin(0)
        # 铜版中正面一鹿，依副样把两对蹄的屈伸错开。额、耳、角枝的姿态由正面定。
        self.tube(0,[1,1,1,1,3,3,3,1,1,1,1,1],[
          (0,4.4,-2.79,.46,.59),(0,4.55,-2.35,1.02,1.01),(0,4.5,-1.66,1.18,1.29),
          (0,4.6,-.84,1.09,1.23),(0,4.47,.18,1.32,1.48),(0,4.52,1.03,1.48,1.71),
          (0,4.57,1.68,1.39,1.61),(0,4.54,2.1,1.04,1.32),(0,4.71,2.45,.49,.84)],12)
        self.tube(0,[1,1,1,1,1,3,3,3,1,1],[
          (0,4.44,1.2,1.13,1.32),(0,5.38,1.49,1.08,1.17),(0,6.22,1.68,.91,1.04),
          (0,6.94,1.98,.68,.88),(0,7.68,2.31,.59,.8),(0,8.37,2.56,.72,.74)],10)
        self.tube(0,3,[(0,5.2,-2.39,.29,.31),(.05,5.09,-2.91,.2,.24),
                           (.21,4.83,-3.24,.18,.23),(.25,4.69,-3.48,.06,.045)],6)
        for k in (-1,1):
            # 肩胛下端和后腿股骨。球节、腕和蹄冠用短榫相接。
            front=1.7+.38*k
            rear=-1.9-.29*k
            for l,z in enumerate([front,rear]):
                if l==0:
                    leg=[(k*.91,4.84,1.47,.53,.69),(k*.98,3.64,1.12,.44,.57),
                         (k*.89,2.95,1.17,.275,.33),(k*.78,2.11,1.67+.29*k,.243,.285),
                         (k*.75,1.91,1.72+.3*k,.247,.274),(k*.65,.77,z-.07,.164,.187),
                         (k*.65,.55,z-.13,.204,.247),(k*.66,.29,z+.012,.197,.197)]
                else:
                    leg=[(k*.64,4.68,-1.88,.68,.82),(k*.78,3.78,-1.83,.57,.85),
                         (k*.84,3.15,-1.24,.405,.56),(k*.82,2.72,-1.53,.33,.36),
                         (k*.82,2.14,-2.18-.21*k,.236,.24),(k*.79,1.96,-2.23-.2*k,.24,.225),
                         (k*.69,.72,z-.08,.158,.19),(k*.69,.53,z-.135,.223,.226),
                         (k*.7,.3,z,.199,.211)]
                self.tube(1,[1,1,3,3,1,1],leg,6)
                x=leg[-1][0];tip=z+.15
                self.box(1,5,[x,.3,z],[.39,.26,.39],rot(10))
                for j in (-1,1):
                    self.box(1,4,[x+.119*j,.118,tip],[.215,.236,.57],turn(.065*j))
                    self.box(1,5,[x+.111*j,.204,tip],[.205,.186,.53],turn(.065*j)@rot(15))
                self.feet.append([0,'前蹄'if not l else'后蹄',tidy(self.world([x,0,tip]))])
            # 肩、高颈的鬃线与前胸浅色阴刻。
            for h in range(3):
                self.line(0,[3,1],[(k*(1.02-h*.08),6.03,1.77+h*.073),(k*(.98-h*.091),5.48,2.19+h*.046),
                                 (k*(.73-h*.097),4.77,2.32+h*.041),(k*(.63-h*.108),4.18,2.23)],.068,.047,x=Z)
        # 向前下方收窄的口鼻。口无喷管。眼角与长耳横展。
        self.tube(2,1,[(0,8.47,1.92,.46,.39),(0,8.76,2.34,.8,.81),(0,8.71,2.79,.935,.87),
                       (0,8.53,3.11,.85,.85),(0,8.27,3.38,.651,.69),(0,7.86,3.63,.516,.56),
                       (0,7.48,3.93,.455,.43),(0,7.32,4.18,.435,.321)],10)
        self.gem(2,5,[0,7.385,4.16],[.922,.506,.53],rot(28))
        self.gem(2,1,[0,7.13,3.98],[.82,.274,.61],rot(23))
        self.box(2,6,[0,7.16,4.207],[.676,.031,.24],rot(18))
        self.mark('口鼻',[0,7.4,4.4])
        for k in (-1,1):
            self.box(2,11,[k*.284,7.45,4.412],[.142,.115,.07],rot(k*21,2))
            self.tube(2,1,[(.58*k,8.92,2.44,.158,.153),(k*1.18,9.05,2.3,.26,.31),
                           (k*1.76,9.36,2.29,.193,.276),(k*2.13,9.545,2.36,.063,.071)],7,ref=Z)
            self.line(2,[5,6],[(.91*k,9.02,2.54),(1.34*k,9.16,2.552),(1.94*k,9.46,2.465)],[.21,.124],.068,x=Y)
            self.gem(2,3,[k*.657,8.64,3.404],[.492,.46,.195],turn(k*.79))
            self.gem(2,4,[k*.665,8.607,3.474],[.321,.271,.172],turn(k*.79))
            self.box(2,11,[k*.685,8.599,3.55],[.149,.17,.076],turn(k*.69))
            self.box(2,17,[k*.709,8.658,3.577],[.047,.051,.08],turn(k*.67))
            self.link(2,1,[k*.445,8.791,3.611],[k*.968,8.794,3.069],.146,.154)
            self.mark(('西'if k<0 else'东')+'目',[k*.665,8.607,3.474])
            antler=[(.54,9.188,2.421),(.71,9.57,2.16),(1.16,9.97,1.82),(1.77,10.58,1.4),
                    (2.14,11.33,.97),(2.33,12.3,.66),(2.35,13.18,.65)]
            wrap=lambda p:[(k*x,y,z)for x,y,z in p]
            self.rim(3,3,[k*.68,9.493,2.24],[k*.6,.89,-.61],.253,.251,.074,.146,10)
            # 四梢独立，首段沿各枝干方向接出。蚀色只作观感示意。
            tips=[antler,[(1.77,10.58,1.4),(2.57,11.09,1.66),(3.12,11.78,1.78),(3.36,12.52,1.855)],
                  [(1.16,9.97,1.82),(1.41,10.96,2.18),(1.58,11.95,2.49),(1.58,12.87,2.51)],
                  [(.71,9.57,2.16),(.8,10.24,2.66),(.8,11.02,3.),(.725,11.57,3.08)]]
            for i,l in enumerate(tips):
                sh=wrap(l);rad=[.391,.35,.318,.26,.205,.154] if i==0 else [.241,.181,.142]
                for j,(p,q) in enumerate(zip(sh,sh[1:])):
                    self.link(3,3 if j%2 else 6,p,q,rad[j],rad[j]*1.07,extra=.079)
                    if i==0 or j!=0:self.gem(3,6,p,[rad[j]*1.14]*3)
                a=V(sh[-1])
                self.tips.append((k,i,self.world(a)))
                self.mark(('西'if k<0 else'东')+'角'+str(i+1),a)
    def hound(self,k,i):
        id=1+i+(5 if k==1 else 0)
        # 地样中石座微斜。头部单独转向鹿身，不能把犬口平行向前拉直。
        inc=[.35,.165,.084,-.087,-.093][i]+k*[.012,-.017,.018,.027,-.025][i]
        self.pin(id,-k*(pi/2+inc))
        hip,shoulder,head,pitch=[(1.23,1.44,2.53,23),(1.87,2.52,3.89,29),(1.68,1.65,2.49,15),
                                 (1.38,2.09,3.08,14),(2.35,2.27,3.04,18)][i]
        head+=k*[.062,-.031,.086,-.037,.07][i]
        bend=[.12,.075,.08,.11,.42][i]
        waist=(hip+shoulder)*.5+bend
        self.tube(4,[1,1,1,1,3,3,1,1],[
            (0,hip-.08,-2.17,.293,.341),(0,hip,-1.91,.549,.571),(0,hip+.04,-1.5,.642,.681),
            (0,waist-.07,-.78,.525,.559),(0,waist+.07,-.22,.532,.659),
            (0,shoulder,.42,.714,.832),(0,shoulder+.016,.95,.741,.875),
            (0,shoulder+.086,1.32,.559,.706),(0,shoulder+.123,1.57,.307,.512)],8)
        self.line(4,3,[(0,hip+.647,-1.53),(0,waist+.55,-.68),(0,waist+.71,-.2),(0,shoulder+.84,.71)],[.113,.13,.15],.072)
        # 两侧腿略错开。前腿屈出肩，后腿经膝、跗和掌，到趾尖。高一足不与岩面强接。
        high=[(.06,.31),(1.13,.85),(.0,.12),(.41,.04),(.02,.42)][i]
        for side in (-1,1):
            s=side; lead=s*k
            offset=lead*(.1+.03*i)
            a=high[int(lead>0)]
            if a<.1:a=0.
            ztoe=[2.32,2.66,2.12,2.34,2.18][i]+offset
            x=s*(.493+.068*(i==2));palm=a+.188
            if i==1:midfoot=(x,1.39+.144*lead,1.71+.28*lead)
            elif i==4:midfoot=(x,1.1+.12*lead,1.36)
            else:midfoot=(x,.484+a,1.21+.22*lead)
            elbow=max(.36+a,shoulder-.92)
            self.tube(5,1,[(s*.5,shoulder+.252,.81,.321,.417),
                         (s*.61,shoulder-.166,.94,.311,.349),(s*.544,elbow,.72+.134*lead,.221,.25),
                         (*midfoot,.156,.173),(x,palm+.121,ztoe-.287,.142,.152),
                         (x,palm,ztoe-.075,.161,.176)],6)
            self.paw(x,ztoe,a,5)
            # 后足，伏犬卧在屈膝上。跃犬后蹬，一足可收起。
            highleg=.62 if i==4 and lead>0 else 0.
            hind=[-1.51,-2.4,-1.88,-1.34,-2.48][i]+lead*.142
            hock=max(.408,hip*.404)+highleg*.5
            self.tube(5,[1,1,1,3,3,1],[(s*.407,hip+.171,-1.616,.354,.439),
                        (s*.516,hip-.266,-1.459,.391,.467),
                        (s*.527,max(hip-.695,.426),-1.186+.103*lead,.256,.292),
                        (s*.529,hock+.12,hind-.096,.186,.211),
                        (s*.5,hock-.053,hind-.151,.154,.181),
                        (s*.5,highleg+.218,hind-.041,.134,.162)],6)
            self.paw(s*.5,hind,highleg,5)
        # 版画所见回钩尾，尾尖留空。各尾高、翻卷方向及开口略异。
        tail=np.array([[0,hip+.13,-1.96],[.074,hip+.05,-2.34],[.174,hip+.045,-2.69],[.198,hip+.255,-3.],
            [.171,hip+.62,-3.143],[.173,hip+.94,-3.104],[.158,hip+1.221,-2.914],[.099,hip+1.33,-2.616],
            [.079,hip+1.29,-2.345],[.055,hip+1.139,-2.196],[.03,hip+1.024,-2.236]])
        tail[:,0]*=k*(1 if i!=2 else -1)
        tail[:,1]=hip+(tail[:,1]-hip)*[.8,1.,.712,1.198,1.083][i]
        tail[:,2]=-1.96+(tail[:,2]+1.96)*[1.,1.052,1.162,.95,1.18][i]
        if i in (2,4):tail=tail[:-2]
        for j,(a,b)in enumerate(zip(tail,tail[1:])):
            r=.277-.018*j
            self.link(8,1 if j<8 else 3,a,b,r,r*1.2,x=X,extra=.091-.006*j)
            if j%2==1:self.gem(8,1,b,[r,r*1.18,r*1.18])
        # 薄金属颈圈上、下沿各出细条，留扣眼。铜版没有逐一记载材质，取深浅铜色。
        n0=V([0,shoulder+.24,1.095])
        skull=V([0,head,1.89+.045*(i==0)])
        target=D+V([.45*k,[4.52,4.02,4.76,4.06,4.9][i]+k*.056,[1.77,1.28,.61,-.69,-1.37][i]])
        di=self.A.T@(target-self.world(skull));ang=atan2(di[0],di[2])
        sy=turn(ang)@rot(-pitch)
        def p(x,y,z):return skull+sy@V([x,y,z])
        n1=p(0,-.14,-.061);n=.46*n0+.54*n1
        self.tube(4,1,[(*n0,.565,.607),(*(.82*n0+.18*n1),.507,.55),(*n,.464,.505),
                       (*(.19*n0+.81*n1),.439,.451),(*n1,.438,.423)],8)
        d=unit(n1-n0)
        self.rim(6,6,n,d,.504,.545,.091,.178,12)
        for a in (-.107,.107):self.rim(6,3,n+d*a,d,.52,.557,.059,.048,12)
        for s in (-1,1):
            self.box(6,9,n+V([s*.51,0,0]),[.086,.139,.14],frame(d))
        # 侧耳向后垂，开吻分上下颌。口与鹿相对，水线从颌间明缝出。
        self.tube(7,1,[(*p(0,.026,-.493),.292,.284),(*p(0,.049,-.244),.486,.505),
                      (*p(0,.023,.08),.541,.571),(*p(0,.016,.33),.478,.444),
                      (*p(0,.013,.569),.322,.291)],8,ref=sy[:,0])
        self.tube(7,1,[(*p(0,.037,.38),.36,.204),(*p(0,.036,.65),.306,.173),
                      (*p(0,.039,.961),.232,.152),(*p(0,.037,1.195),.178,.101)],7,ref=sy[:,0])
        self.gem(7,5,p(0,.081,1.135),[.397,.276,.252],sy)
        self.line(7,[3,1],[p(0,-.3,.246),p(0,-.372,.595),p(0,-.414,.934),p(0,-.417,1.103)],[.645,.484,.392],[.222,.145,.124],x=sy[:,0])
        self.box(7,5,p(0,-.23,.493),[.405,.232,.207],sy)
        self.box(7,6,p(0,-.317,.848),[.262,.061,.413],sy)
        for s in (-1,1):
            # 鼻孔、目、眉弓与耳褶。狭长耳垂靠在颈侧。
            self.box(7,11,p(s*.098,.102,1.258),[.071,.044,.036],sy)
            self.gem(7,5,p(s*.348,.138,.408),[.249,.224,.196],sy@turn(s*.79))
            self.gem(7,11,p(s*.395,.15,.45),[.135,.15,.132],sy)
            self.box(7,17,p(s*.436,.177,.486),[.038,.043,.064],sy)
            self.link(7,1,p(s*.271,.289,.41),p(s*.485,.228,.116),.106,.115,x=sy[:,1])
            self.tube(7,3,[(*p(s*.41,.33,-.14),.141,.12),(*p(s*.596,.189,-.263),.123,.251),
                          (*p(s*.618,-.105,-.356),.112,.218),(*p(s*.557,-.362,-.456),.064,.128)],5,ref=sy[:,0])
            self.line(7,6,[p(s*.54,.29,-.065),p(s*.652,.14,-.123),p(s*.696,-.12,-.213)],.062,.079)
        # 喉内深铜短口接住横束，外侧仍见上下颌之间的开口。
        self.link(7,5,p(0,-.22,.505),p(0,-.22,.932),.15,.12,x=sy[:,0])
        self.rim(7,6,p(0,-.22,.93),sy[:,2],.079,.069,.03,.05,7,ref=sy[:,0])
        mouth=p(0,-.22,.93)
        self.mark('口',mouth);self.mark('嘴尖',p(0,.11,1.276));self.mark('颈圈',n)
        self.muzzles.append((k,i,self.world(mouth),target,pitch))
    def paw(self,x,z,h,g):
        self.box(g,3,(x,h+.146,z-.085),[.392,.276,.45],rot(2))
        self.box(g,1,(x,h+.169,z-.165),[.352,.224,.469],rot(15))
        for j in (-1,0,1):
            self.box(g,1,(x+.137*j,h+.086,z+.12-.025*abs(j)),[.123,.172,.271],turn(.105*j))
            self.box(g,6,(x+.142*j,h+.058,z+.243-.025*abs(j)),[.062,.094,.076],turn(.105*j))
        if h==0:self.feet.append([self.side,'趾',tidy(self.world((x,0,z+.06)))])
    def beast(self,k):
        # 资料3图73，端兽前肢压座，尾内盘一孔。鳍、鬃未能逐线分辨，保留叶形外轮廓。
        j=11+int(k>0)
        self.pin(j,-k*(pi/2+.134))
        self.tube(9,1,[(0,1.23,-2.24,.4,.44),(0,1.15,-1.68,.731,.67),(0,1.2,-.85,.991,.896),
                       (0,1.16,.03,1.072,1.084),(0,1.24,.62,1.066,1.151),
                       (0,1.39,1.14,1.01,1.087),(0,1.52,1.57,.777,.852)],10)
        self.tube(9,[1,1,1,1,3,3,3,1,1,1],[(0,1.22,.64,.842,.862),(0,1.87,1.,.905,.871),
                         (0,2.26,1.213,.871,.821),(0,2.79,1.497,.735,.655),
                         (0,3.52,1.611,.594,.626),(0,3.982,1.823,.53,.61),(0,4.29,2.182,.595,.725)],10)
        # 头骨略前仰，上唇隆起，口下收一道明缝。
        ang=rot(-27.5)
        def face(x,y,z):return V([0,4.26,2.227])+ang@V([x,y,z])
        self.tube(10,1,[(*face(0,.02,-.61),.542,.59),(*face(0,0,-.24),.718,.827),
                       (*face(0,.042,.27),.782,.801),(*face(0,.065,.66),.665,.588),
                       (*face(0,.073,1.02),.444,.36),(*face(0,.121,1.42),.393,.294),
                       (*face(0,.142,1.85),.45,.29)],10)
        self.tube(10,3,[(*face(0,-.32,.561),.451,.276),(*face(0,-.48,1.02),.367,.197),
                      (*face(0,-.49,1.49),.299,.17),(*face(0,-.42,1.86),.318,.117)],8)
        self.gem(10,5,face(0,.19,1.842),[.91,.398,.38],ang)
        self.box(10,6,face(0,-.311,1.28),[.513,.088,.664],ang)
        for s in (-1,1):
            self.box(10,11,face(.223*s,.315,1.995),[.13,.117,.164],ang)
            self.gem(10,3,face(.637*s,.211,.575),[.373,.412,.513],ang)
            self.gem(10,4,face(.778*s,.223,.627),[.2,.24,.265],ang)
            self.box(10,16,face(.869*s,.27,.68),[.056,.072,.071],ang)
            # 颈侧三片飘带，轮廓向下收。
            for i in range(3):
                pts=[(s*.471,4.303-i*.12,1.865-i*.178),(s*(.74+.066*i),4.148-i*.09,1.29-i*.187),
                       (s*(.838+i*.035),3.763-.099*i,.983-i*.247),(s*(.758+i*.047),3.291-.111*i,.88-i*.32)]
                self.line(9,[3,1,3],pts,[.246,.204,.16],[.35,.243,.145],Z,.056)
            # 前足横伸，掌心在最低点，另作两侧叶。
            self.tube(10,1,[(s*.714,1.35,.9,.382,.472),(s*.922,.984,1.392,.329,.398),
                        (s*.849,.817,1.924,.255,.276),(s*.686,.69,2.365,.214,.19),
                        (s*.574,.3,2.862,.216,.173),(s*.58,.23,3.214,.272,.156)],7)
            self.paw(s*.58,3.205,0,10)
            for v in range(3):
                self.line(9,3,[(s*.959,1.434-.13*v,.293),(s*1.22,1.434-.136*v,-.416),
                                 (s*1.094,1.212-.151*v,-.934)],.112,[.267,.16],X)
        # 卷尾中间须透光，近身的起段略偏后，外端分出三片窄叶。
        loop=[(.15*k,1.14,-1.36,.45),(-.04*k,.793,-1.769,.327),(.055*k,.391,-2.357,.31),(.038*k,.316,-3.117,.307),
              (-.055*k,.473,-3.741,.306),(-.092*k,.91,-4.108,.269),(-.1*k,1.521,-4.249,.276),
              (-.064*k,2.148,-4.05,.263),(.021*k,2.613,-3.609,.266),(.073*k,2.786,-3.047,.244),
              (.103*k,2.624,-2.383,.286),(.15*k,2.165,-1.98,.309),(.229*k,1.53,-1.914,.252),(.142*k,1.123,-2.349,.147)]
        self.tube(11,[3,1,1,1,1,3],loop,6)
        for j in (-1,0,1):
            x=k*.225*j
            self.tube(11,1,[(.09*k,2.632,-3.225,.183,.233),
                 (x,3.149,-3.352+.233*j,.188,.334),(x*1.41,3.772-.109*abs(j),-3.633+.395*j,.191,.321),
                 (x*1.8,4.229-.175*abs(j),-3.854+.543*j,.105,.189),(x*2.3,4.646-.35*abs(j),-3.694+.582*j,.035,.041)],6)
        self.mark('尾孔',[0,1.413,-3.02]);self.mark('口',face(0,-.29,1.968))
    def fish(self,k):
        # 资料571第76页长126、宽93、高50厘米。头向南；两件的对置、偏角和安装标高待考。
        self.pin(13+int(k>0))
        start=len(self.rows)
        side=-.27*k
        # 鱼腹收至尾根。头部前方另接环形明孔，口内缩作暗面。
        self.tube(12,12,[(side-.06*k,.47,-.781,.211,.257),(side-.061*k,.491,-.58,.368,.357),
                 (side-.031*k,.481,-.273,.458,.444),(side,.484,.019,.502,.467),
                 (side,.472,.31,.519,.449),(side,.45,.564,.469,.398),
                 (side,.405,.794,.362,.323),(side,.369,.935,.245,.247),(side,.371,1.03,.183,.184)],12)
        self.rim(13,14,[side,.376,1.034],Z,.191,.193,.064,.156,14)
        self.rim(13,15,[side,.376,1.129],Z,.178,.184,.053,.074,14)
        self.rim(13,12,[side,.376,1.148],Z,.203,.196,.044,.058,14)
        self.box(13,19,[side,.377,1.046],[.279,.297,.02])
        self.box(13,5,[side,.377,1.061],[.213,.219,.016])
        for a in (-1,1):
            t=V([side+a*.46,.54,.545]);n=unit(V([a,.146,.339]))
            self.rim(13,15,t-n*.01,n,.146,.157,.027,.043,12,Y)
            self.rim(13,14,t+n*.012,n,.121,.133,.029,.047,12,Y)
            self.gem(13,12,t+n*.021,[.139,.204,.206],turn(-a*.331))
            # 眼后弧鳃线，两颊沿鳃盖收成螺形。
            for r in range(2):
                pts=[]
                for ph in np.linspace(-1.5,1.33,10):
                    z=.46-(.395+r*.104)*cos(ph)
                    y=.471+.333*sin(ph)
                    x=side+a*(.513*sqrt(max(.03,1-((y-.475)/.488)**2)))
                    pts.append((x,y,z))
                self.line(13,[15,14],pts,.022,.024,X,.009)
            # 胸鳍斜探，靠下缘三道筋线。
            self.tube(13,12,[(side+a*.314,.298,.637,.092,.094),(side+a*.502,.208,.59,.085,.139),
                         (side+a*.642,.134,.506,.056,.144),(side+a*.708,.104,.412,.031,.092)],7,Y)
            for u in (-1,0,1):
                self.link(13,15,[side+a*.39,.319,.632+.04*u],[side+a*.675,.159,.471+.081*u],.024,.026,x=Y)
        # 刻鳞分行错半鳞，限腹身可辨范围。以鱼身横断插值贴面。
        for i,(z,x,y,r,h) in enumerate([(-.517,-.052,.49,.391,.379),(-.396,-.044,.489,.427,.409),
                                           (-.275,-.032,.481,.464,.445),(-.154,-.021,.481,.485,.458),(-.033,-.009,.483,.5,.466)]):
            for j in range(-5,6):
                a=(j+.5*(i%2))*pi/8.
                def q(a,s):
                    return [side+x*k+(r-.010)*sin(a),y+(h-.010)*cos(a),z+s]
                self.line(14,15,[q(a-.171,.043),q(a-.115,-.007),q(a,-.029),q(a+.115,-.007),q(a+.171,.043)],.018,.014,x=Z,extra=.004)
        # 尾部先在水平面回旋，然后翘起，向前翻成扇叶。两件尾梢各收在外侧。
        curl=[(-.311,.48,-.439,.324,.298),(-.135,.444,-.719,.271,.284),(.173,.441,-.924,.251,.243),
                (.542,.415,-.928,.221,.238),(.821,.335,-.796,.211,.198),(.926,.251,-.522,.18,.201),
                (.869,.214,-.237,.171,.188),(.694,.237,-.065,.167,.168),(.509,.347,-.013,.14,.146),
                (.412,.526,-.14,.144,.161),(.436,.667,-.292,.15,.169)]
        self.tube(12,12,[(x*k,y,z,a,b)for x,y,z,a,b in curl],9,ref=Y)
        for j in range(-4,5):
            d=j/4.
            a=(.465*k,.531,-.179)
            b=((.522+.166*d)*k,.773-.016*d*d,-.236+.113*d)
            c=((.583+.296*d)*k,.946-.14*d*d,-.244+.235*d)
            self.line(14,12,[a,b,c],[.124,.137],[.114,.078],x=V([k,0,.83]),extra=.038)
            self.link(14,15,[b[0]-.023*k,b[1],b[2]+.054],[c[0]-.029*k,c[1],c[2]+.044],.021,.027,x=X)
        # 同一尺度尺在三个方向上控制所有转角后的外包尺寸。按局部轴投影微调盒宽，仍为正交盒。
        from scipy.optimize import least_squares
        a,b,g,o,s,R=[np.array(u)for u in zip(*self.rows[start:])]
        target=V([1.86,1.,2.52])
        def geom(t):
            ns=s*np.sqrt((R.transpose(0,2,1)**2)@(t**2))
            h=(abs(R)@ns[:,:,None])[:,:,0]*.5
            v=o*t
            return v,ns,(v-h).min(axis=0),(v+h).max(axis=0)
        def res(t):
            _,_,lo,hi=geom(t)
            return hi-lo-target
        scale=least_squares(res,V([1.,1.,1.]),bounds=(.7,1.25),gtol=1e-13,xtol=1e-13).x
        assert np.max(abs(res(scale)))<1e-8
        v,ns,lo,hi=geom(scale)
        off=-(lo+hi)/2+Y*.5
        self.rows[start:]=[(int(i),int(j),int(l),u+off,w,m)for i,j,l,u,w,m in zip(a,b,g,v,ns,R)]
        self.mark('口',V([side,.376,1.148])*scale+off)
        self.mark('尾',V([k*.583,.946,-.244])*scale+off)
    def jets(self):
        # 以端点和口向确定抛物线。犬口至鹿身先求接触面，末段到表面即止，避免射到背面。
        from scipy.optimize import brentq
        rows=[r for r in self.rows if r[0]==0]
        c,h,R=map(np.array,zip(*(r[3:] for r in rows)))
        h=h*.5
        for k,i,pt in self.tips:
            self.pin(15)
            xe,ze,peak=[(2,-6,89.1),(5,-2,87.6),(5,3,88.4),(2,6,86.2)][i]
            a,b=pt,D+V([xe*k,-.01,ze])
            u=sqrt(peak-a[1]);v=sqrt(peak-b[1])
            self.spray('horn',15,k,i,a,b,(u+v)**2,.103,41)
        for k,i,a,b,theta in self.muzzles:
            self.pin(16+int(k>0))
            ax=b-a
            power=float(np.linalg.norm(ax[[0,2]])*tan(theta*pi/180.)-ax[1])
            assert power>0
            def p(t):return a+ax*t+Y*(t*(1-t)*power)
            def d(t):
                local=np.einsum('ji,jik->jk',p(t)-D-c,R)
                return float(np.min(np.max(abs(local)-h,axis=1)))
            t0=1
            for t in np.arange(.38,1.001,.005):
                if d(t)<0:
                    t0=brentq(d,t-.005,t);break
            assert t0<1,(k,i,d(1))
            a1=p(t0)
            self.spray('dog',16,k,i,a,a1,power*t0**2,.107,18+i%3)
    def spray(self,label,g,k,i,a,b,power,d,n):
        v=(b-a)
        def pos(t):return a+v*t+Y*(power*t*(1.-t))
        peak=min(1.,max(0.,.5*(1.+v[1]/power)))
        pts=np.array([pos(t)for t in np.linspace(0.,1.,n+1)])-self.base
        h=V([0.,1.,0.])
        for j,(x,y) in enumerate(zip(pts,pts[1:])):
            mat=[24,24,26,24,24,25,24,24,26,24,24][(j+3*i)%11]
            dy=d*(1.07-.262*j/n)
            self.link(g,mat,x,y,dy,dy*.872,extra=.019)
            if j%3==1:
                u=frame(y-x)[:,0]
                self.link(g,25,x+u*dy*.469,y+u*dy*.469,dy*.167,dy*.486,extra=-.001)
        # 角水入池作一圈白沫。犬水在肩腹渐散，朝来处少量折回。
        t=pts[-1]
        if label=='horn':
            for j,r in enumerate(ring(9,float(i))):
                u=V([sin(r),0,cos(r)])
                self.link(g,[25,26,24][j%3],t+u*.013,t+u*(.132+.035*sin(3*r))+Y*(.081+.078*cos(2*r)),.035,.052)
                self.box(g,25,t+u*(.116+sin(r*4)*.018)+Y*.011,[.062,.023,.204+sin(r*4)*.036],turn(r))
        else:
            for j,r in enumerate(ring(7,float(i))):
                u=V([k*.74,.86*sin(r),cos(r)])
                self.link(g,25 if j%3==0 else 24,t,t+u*(.117+.043*cos(3*r)),.023,.021)
        self.streams.append(dict(key=label+('W'if k<0 else'E')+str(i+1),group=g,side=self.side,seq=i,
            start=tidy(a),end=tidy(b),power=round(float(power),9),tPeak=peak,apex=tidy(pos(peak)),peak=float(pos(peak)[1]),n=n))
def assemble(raw=False):
    check()
    f=Hunt();f.stag()
    if hasattr(f,'hound'):
        for k in (-1,1):
            for i in range(5):f.hound(k,i)
    if hasattr(f,'beast'):
        for k in (-1,1):f.beast(k)
    if hasattr(f,'fish'):
        for k in (-1,1):f.fish(k)
    if hasattr(f,'jets'):f.jets()
    doc=f.serialize()
    if not raw:
        red=json.loads((reference/'reduce.json').read_text('utf8'))
        assert fingerprint(doc['rows'])==red['source'] and len(doc['rows'])==len(red['order'])
        doc['rows']=[r for r,j in zip(doc['rows'],red['order'])if not j]
    return doc
def measure(g):
    lines=[]
    for j,(i,layer,m,p,s,q) in enumerate(g['rows']):
        corners=ship.corner(p,s,q)
        lines.append(' '.join([str(ident(j)),'minecraft:'+palette[m][0],*[str(z)for z in g['anchors'][i]],'0',*(f'{t:.8f}'for t in corners.ravel())]))
    return '\n'.join(lines)+'\n'
def main():
    check();g=assemble()
    save(model,g)
    proofile.write_text(measure(g),'ascii',newline='\n')
    print('PASS hunt',len(g['rows']),Counter(r[0]for r in g['rows']),Counter(r[1]for r in g['rows']))
if __name__=='__main__':main()
