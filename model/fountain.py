"""谐奇趣南北池。朝北为 -Z。盖面比例取自铜版局部，水束为运行状态的示意。"""
from fountainbase import *
import numpy as np,sys,json,uuid
from scipy.spatial.transform import Rotation
from math import pi,sin,cos,sqrt,atan2
import shipdetail as ship,stonefish as stone
ns='ymy_xie49'
def ident(i):return uuid.uuid5(uuid.NAMESPACE_URL,'ymy:xie:49:'+str(i))
def tidy(v):return [round(float(d),8)for d in v]
palette=stone.hues+[
 ['quartz_block','ebe5df'],['smooth_quartz','e9e4dd'],['polished_diorite','c1c2c5'],['diorite','bdbab7'],
 ['waxed_exposed_copper','9c7860'],['waxed_exposed_cut_copper','a4785d'],['brown_terracotta','674331'],['gray_terracotta','44342d'],
 ['waxed_copper_block','bd6748'],['raw_gold_block','dbb652'],['gilded_blackstone','4b3d2f'],['waxed_weathered_copper','678778'],
 ['light_blue_stained_glass','82c5df'],['white_stained_glass','cae1e6'],['ice','95bde5'],['packed_ice','8cb6dd'],
 ['blue_ice','72a7fa'],['black_concrete','191813'],['yellow_terracotta','b9812e'],['sandstone','daceac']]
groups=stone.groups+['南池主喷','南池两侧落水','北池石脚','承盘与卷叶','下盘','仰口铜鱼','铜鱼鳍尾','中盘','四小塔','冠盘顶花','鱼口水','塔顶水','冠顶水','池腰与口沿','池身花纹','十二望柱','八折栏杆与垂花']
anchors=[[3501.5,69.,771.5],[3501.5,68.5,771.5],[3500.5,69.,648.5],[3500.5,69.,648.5]]
dimensions=[[6.,2.1],[27.5,24.95],[18.,8.1],[7.,12.5]]
X,Y,Z=np.eye(3)
I=np.eye(3)
T=2*pi
def V(t):return np.asarray(t,dtype='d')
def unit(v):return v/np.linalg.norm(v)
def turn(a):
    c,s=cos(a),sin(a)
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def frame(y,x=X):
    b=unit(y)
    if abs(np.dot(b,x))>.96:x=Z if abs(b[2])<.94 else X
    c=unit(np.cross(x,b));return np.column_stack((np.cross(b,c),b,c))
def ring(n,offset=0):return np.arange(n)*T/n+offset
def at(a,r,y):return V([sin(a)*r,y,cos(a)*r])
def mid(a,b):return .5*(a+b)
class Fountain:
    def __init__(self):
        self.anchors=V(anchors)
        self.rows=[];self.keys={};self.streams=[];self.side=2
    def box(self,g,m,o,s,r=I):
        assert min(s)>.0003
        self.rows.append((self.side,g,m,V(o),V(s),r))
    def link(self,g,m,a,b,d,e=None,x=X,extra=.009):
        a,b=V(a),V(b);v=b-a
        self.box(g,m,mid(a,b),[d,np.linalg.norm(v)+extra,e or d],frame(v,x))
    def line(self,g,m,pts,d,e=None,x=X,extra=.009):
        for j,(a,b)in enumerate(zip(pts,pts[1:])):
            self.link(g,m if np.isscalar(m)else m[j%len(m)],a,b,d if np.isscalar(d)else d[j],e,x,extra)
    def stone(self):
        self.side=0
        g,m,O,S,A,k=stone.realize()
        R=turn(pi/2);t=V([0,0,k['口心'][0]/50])
        for i,j,p,u,r in zip(g,m,O,S,A):
            self.box(int(i),int(j),R@p/50+t,u/50,R@r)
        self.keys['stone']={j:tidy(R@p/50+t+V(anchors[0]))for j,p in k.items()}
    def spout(self,g,k,a,b,h,d,n,rev=0,kind=0):
        # 同一重力场的一组无阻力抛物线。y 以两端和最高点定，等时分片。
        a,b=V(a),V(b)
        u=sqrt(max(0,h-a[1]));v=sqrt(max(0,h-b[1]))
        def p(t):
            x,y,z=a*(1.-t)+b*t
            return V([x,h-(u-(u+v)*t)**2,z])
        assert np.linalg.norm(p(0)-a)<1.e-6 and np.linalg.norm(p(1)-b)<1.e-6
        # 每段的尺度与流速相关。主喷靠近顶端稍散开，侧落略收。
        points=[p(t)for t in np.linspace(0,1,n+1)]
        wave=[24,26,24,24,25,24,24,26,24,24,24,24]
        for j,(e,f)in enumerate(zip(points,points[1:])):
            r=d*(1.045-.22*j/n+(.11 if kind and j<2 else 0))
            self.link(g,wave[(j+rev)%len(wave)],e,f,r,r*.89,extra=d*.16)
            if j%3==0:
                self.link(g,25,e+X*(r*.31),f+X*(r*.31),r*.26,r*1.026,extra=.001)
        center=self.anchors[self.side]
        tag=dict(key=k,group=g,start=tidy(a+center),end=tidy(b+center),apex=tidy(p(u/(u+v))+center),tPeak=u/(u+v),peak=h+center[1])
        self.streams.append(tag)
        # 接水的白沫只画在下落处，底线与原水相交。
        for j,t in enumerate(ring(7,rev)):
            r=d*(.77+.18*sin(4.*t))
            self.link(g,[25,24,26][j%3],b+at(t,d*.2,-.013),b+at(t,r*1.32,d*(.61+.51*cos(3*t))),d*.32,d*.39)
            if g!=21:
                self.box(g,25,b+at(t,r*1.75,.003),[d*.84,.011,d*.17],turn(t))
            else:
                self.link(g,25,b+at(t,.024,-.041),b+at(t,r*.981,.012),.026,.046)
    def south(self):
        self.side=1
        a=V(self.keys['stone']['口心'])-self.anchors[1]
        top=24.
        self.keys['column']=tidy(self.anchors[1]+Y*top)
        # 三段水芯向上收，外侧窄股交错以显示分流方向。
        lo=a[1]-.155
        for j,(h,w) in enumerate([(1.27,.211),(5.73,.186),(10.44,.170),(16.665,.153),(20.04,.145),(21.0,.169),(21.7,.215),(22.,.277)]):
            hi=top-22.+h
            self.box(9,[26,24,24,26,24,26,24,25][j],Y*mid(lo,hi),[w,hi-lo+.009,w],turn(.161*j))
            lo=hi
        for j,t in enumerate(ring(5)):
            q=[at(t+.23*sin(5*u+t),.09+.029*cos(t+u*9)+u**14*.145,a[1]+u*(top-a[1]))for u in np.linspace(0,1,15)]
            self.line(9,[24,24,25,24,24],q,.043,.073,turn(t)@X)
        for i,k in enumerate([-13.,11.]):
            self.spout(10,['s-west','s-east'][i],[0,top,0],[k,7/18,4],top,.192,41,i*6,1)
        self.side=2
    def lathe(self,g,m,y,l,h,u,n=14,at0=0.,plug=True,t=.1):
        # 带收分的壁层。短边沿切线布置，微错接缝，防止同面闪烁。
        assert y<h
        mx=max(l,u);mi=min(l,u)
        if plug:
            r=mi*.99
            for a in ring(max(2,n//6))[:max(1,n//12+1)]:
                self.box(g,m,[0,mid(h,y),0],[r*1.18,h-y-.0011,r*1.415],turn(a))
        for j,a in enumerate(ring(n,at0)):
            z=turn(a)@Z
            d=t+.00015*(j%2)
            p=Y*y+z*(l-d/2);q=Y*h+z*(u-d/2)
            self.link(g,m,p,q,2*mx*np.tan(pi/n)+.002,d,turn(a)@X,extra=.001+.0007*(j%2))
    def pedestal(self):
        # 中心石座。四个外露角之间凹弧，四组沿叶上卷。
        self.lathe(11,14,1.995,.898,2.366,.898,12,t=.265)
        self.lathe(11,31,2.363,.915,2.475,.934,12,t=.24)
        for a in ring(4,pi/4):
            R=turn(a)
            self.box(11,14,R@[0,2.197,.873],[.593,.394,.639],R)
            self.box(11,13,R@[0,2.421,.907],[.641,.103,.6],R)
            for s in [-1,1]:
                self.line(11,[5,14,13],[R@[s*x,y,z]for x,y,z in [(0.,2.465,1.094),(.16,2.542,1.),(.235,2.698,.924),(.254,2.736,.733)]],.104,.103)
            self.line(12,[14,31,13,14,5,14,31],[R@[0,y,r]for y,r in [(2.466,1.102),(2.554,1.021),(2.7,.91),(2.84,.857),(2.893,.729),(2.791,.703),(2.727,.779),(2.77,.822)]],.162,.071,R@X)
        self.lathe(12,14,2.432,.695,2.999,.596,12,t=.205)
        for i,a in enumerate(ring(12)):
            R=turn(a);u=R@X
            self.line(12,[5,13,31],[R@[0,y,z]for y,z in [(2.48,.715),(2.76,.681),(2.924,.707),(3.01,.642)]],.13,.068,u)
            for s in [-1,1]:
                self.link(12,13,R@[0,2.731,.691],R@[s*.079,2.903,.736],.042,.067,u)
        for j,a in enumerate(ring(4)):
            R=turn(a)
            for s in [-1,1]:
                self.line(12,[14,31,13,31,14,31],[R@[s*x,y,r]for x,y,r in [(.46,2.469,.878),(.258,2.538,.918),(.21,2.681,.925),(.094,2.752,.872),(.04,2.647,.87),(.126,2.622,.884),(.137,2.689,.9)]],.057,.091,R@Z)
            self.box(12,5,R@[0,2.529,.914],[.122,.147,.097],R)
    def plates(self):
        def stack(g,seq,n):
            for m,y,r,h,u in seq:self.lathe(g,m,y,r,h,u,n,t=min(.126,min(r,u)*.47))
        stack(13,[(31,2.965,.676,3.027,.729),(18,3.025,.754,3.11,.81),(16,3.09,.794,3.256,.903),
           (17,3.244,.894,3.688,1.248),(18,3.66,1.23,3.737,1.284),(16,3.73,1.29,3.965,1.357),
           (18,3.949,1.362,4.016,1.415),(17,4.004,1.407,4.124,1.292),(16,4.112,1.296,4.167,1.306)],20)
        self.lathe(13,18,4.158,1.311,4.204,1.319,20,plug=False,t=.054)
        self.lathe(13,24,4.164,1.228,4.187,1.233,20,t=.36)
        for i,a in enumerate(ring(20)):
            R=turn(a);u=R@X
            self.link(13,17,R@[0,3.054,.762],R@[0,3.218,.896],.147,.086,u)
            for s in [-1,1]:
                self.link(13,16,R@[0,3.395,1.017],R@[s*.137,3.66,1.242],.073,.036,u)
                self.link(13,20,R@[0,3.773,1.308],R@[s*.161,3.945,1.36],.035,.041,u)
            self.link(13,18,R@[0,3.571,1.18],R@[0,3.692,1.265],.063,.057,u)
        # 下盘以上。压低卷叶间隙中的心柱，沿方位夹角排四只回钩形托脚。
        stack(16,[(18,4.155,.412,4.264,.365),(17,4.255,.353,4.56,.231),(18,4.552,.252,4.626,.217),
            (16,4.618,.211,5.09,.207),(19,5.081,.247,5.149,.343),(17,5.143,.328,5.279,.317),
            (18,5.27,.352,5.321,.346),(16,5.319,.344,5.739,.771),(17,5.721,.755,5.801,.815)],14)
        self.lathe(16,18,5.786,.81,5.832,.821,16,plug=False,t=.051)
        self.lathe(16,24,5.801,.728,5.815,.734,14,t=.183)
        for a in ring(4,pi/4):
            R=turn(a);u=R@X
            p=[(4.185,.971),(4.228,.773),(4.409,.576),(4.762,.443),(4.985,.428),(5.109,.47),(5.155,.603),(5.045,.665),(4.998,.581),(5.053,.548)]
            self.line(16,17,[R@[0,y,z]for y,z in p],[.146,.137,.128,.11,.096,.093,.082,.073,.058],.086,u)
            for s in [-1,1]:
                self.line(16,[20,18],[R@[s*.061,y,z-.013]for y,z in p[:7]],.026,.105,u)
                self.link(16,16,R@[0,4.232,.77],R@[s*.133,4.191,.899],.083,.069,u)
        for j,a in enumerate(ring(14)):
            R=turn(a);u=R@X
            self.box(16,17,R@[0,5.383,.407],[.117,.111,.077],R)
            self.link(16,18,R@[0,5.64,.68],R@[0,5.767,.787],.029,.032,u)
        stack(18,[(17,5.793,.212,5.882,.191),(18,5.878,.183,6.359,.149),(16,6.34,.179,6.573,.139),
            (18,6.56,.171,6.624,.178),(17,6.612,.172,6.839,.485),(16,6.819,.462,6.897,.641),
            (18,6.884,.654,6.931,.628),(17,6.927,.632,7.086,.269),(16,7.076,.274,7.121,.144),
            (17,7.115,.109,7.32,.103),(18,7.309,.131,7.354,.133)],12)
        for a in ring(8):
            R=turn(a);u=R@X
            self.line(18,[17,16,16,17,18],[R@[0,y,r]for y,r in [(5.976,.18),(6.123,.222),(6.268,.22),(6.356,.185),(6.408,.146),(6.372,.139)]],.04,.055,u)
            self.link(18,16,R@[0,7.098,.259],R@[0,6.949,.56],.031,.043,u)
        for j,a in enumerate(ring(7)):
            R=turn(a);u=R@X
            self.line(18,[16,17,20],[R@[0,7.28,.094],R@[0,7.381,.151],R@[0,7.449,.18],R@[0,7.493+.027*(j%2),.176]],[.063,.094,.042],.048,u)
    def fishes(self):
        self.keys['fishes']=[]
        for i,a in enumerate(ring(4)):
            R=turn(a);u=R@X;v=R@Z
            def p(x,y,r):return R@[x,y,r]
            # 卷曲的躯干由鳍根向头部放大，双唇向外仰起，尾尖沿下盘卷回。
            spine=[(4.64,.644,.078),(4.732,.741,.086),(4.771,.885,.105),(4.683,.965,.149),
                (4.552,.922,.178),(4.423,.967,.203),(4.399,1.063,.224),(4.468,1.137,.235),
                (4.569,1.176,.205),(4.725,1.202,.164),(4.803,1.218,.121)]
            for j,(y,r,w)in enumerate(spine):
                c=p(0,y,r)
                D=spine[min(j+1,10)];B=spine[max(j-1,0)]
                t=unit(p(0,D[0]-B[0],D[1]-B[1]))
                n=frame(t,u)
                self.box(14,18 if j<5 else 16,c,[w*1.87,.153,w*1.168],n)
                self.box(14,17 if j!=8 else 16,c+t*.001,[w*1.235,.154,w*1.779],n)
                if j>=4:
                    self.box(14,16 if j>7 else 17,c+t*.0007,[w*1.618,.158,w*1.575],n@turn(pi/4))
                if 0<j<=8:
                    # 鱼脊、侧鳞及叶蔓纹。亮色只在弧线上稀疏出现。
                    for k,az in enumerate([.23,1.236,2.246,3.142,4.037,5.047,6.054]):
                        h=n@turn(az+.26*(j%2))
                        self.link(15,[17,16,18,16][(j+k)%4],c+h@[0,-.066,w*.923],c+h@[0,.026,w*.879],
                            w*.509,.037,h@X)
            self.box(14,18,p(0,4.236,1.064),[.152,.128,.193],R)
            # 鳃盖贴近双眼，上缘与胸鳍根部相接，表面用两道细卷线。
            for s in [-1,1]:
                self.line(15,[16,17,16],[p(s*l,y,r) for l,y,r in [(.129,4.734,1.104),(.172,4.695,1.071),(.196,4.631,1.087),(.214,4.588,1.164),(.194,4.6,1.26),(.172,4.656,1.308)]],.025,.028,u)
                self.line(15,[17,20,16],[p(s*l,y,r)for l,y,r in [(.174,4.695,1.128),(.184,4.656,1.117),(.199,4.615,1.17),(.198,4.619,1.222)]],.018,.028,u)
                for j in range(3):
                    self.line(15,[16,18],[p(s*l,4.48+.036*j,r-.018*j)for l,r in [(.176,1.059),(.265,1.086),(.263,1.18),(.218,1.238)]],.019,.022,u)
                self.line(15,[17,16],[p(s*l,y,r)for l,y,r in [(.153,4.724,1.169),(.188,4.747,1.198),(.19,4.751,1.254),(.165,4.725,1.298)]],.021,.018,u)
            for s in [-1,1]:
                # 侧翻的胸鳍与刻线，鼓眼。
                for j in range(4):
                    self.link(15,17 if j%2==0 else 18,p(s*.166,4.494+j*.015,1.231),
                       p(s*(.269-.013*j),4.314+.042*j,1.055-.036*j),.036,.046,u)
                self.link(14,18,p(s*.151,4.651,1.234),p(s*.222,4.565,1.177),.033,.058)
                self.box(14,16,p(s*.157,4.704,1.225),[.071,.079,.082],R)
                self.box(14,29,p(s*.195,4.715,1.236),[.021,.039,.042],R)
                self.box(14,21,p(s*.203,4.728,1.24),[.014,.014,.014],R)
                self.line(15,[16,17,18],[p(s*.025,4.689,.698),p(s*.114,4.654,.631),p(s*.126,4.503,.637),p(s*.104,4.443,.712)],.056,.065,u)
                self.link(15,17,p(0,4.717,.674),p(s*.105,4.814,.579),.066,.069,u)
            axis=unit(Y+.397*v)
            c=p(0,4.935,1.257)
            B=frame(axis,u)
            for j,t in enumerate(ring(10)):
                D=B@turn(t)
                self.link(14,16,c+D@[0,-.154,.084],c+D@[0,-.008,.092],.061,.041,D@X)
                self.box(14,17 if j%2 else 16,c+D@[0,.012,.097],[.071,.058,.041],D)
            self.box(14,29,c-axis*.069,[.142,.084,.149],B)
            self.keys['fishes'].append(tidy(c+self.anchors[2]))
            self.side=3
            self.spout(19,'n-fish-'+str(i+1),c-axis*.022,at(a,2.257,17/9),6.658,.077,21,i)
            self.side=2
    def towers(self):
        self.keys['towers']=[]
        for i,a in enumerate(ring(4,pi/4)):
            R=turn(a);q=R@Z*.63
            # 铜版所示为层叠小塔，肩宽约为中盘直径的四分之一。
            for j,(m,y,w,b)in enumerate([(18,5.821,.18,.036),(16,5.873,.171,.082),
                (17,5.934,.138,.068),(18,5.982,.152,.032),(16,6.026,.1,.067),
                (17,6.087,.073,.084),(16,6.134,.129,.023),(18,6.164,.073,.038),
                (16,6.228,.044,.104),(17,6.29,.071,.026),(16,6.321,.052,.04)]):
                U=R@turn(pi/8)
                self.box(17,m,q+Y*y,[w*1.714,b,w*1.71],U)
                self.box(17,m,q+Y*y,[w*1.72,b-.0014,w*1.72],U@turn(pi/4))
            for j,t in enumerate(ring(6)):
                D=R@turn(t)
                self.link(17,17,q+D@[0,6.303,.027],q+D@[0,6.396,.074],.027,.024,D@X)
                self.link(17,16,q+D@[0,5.842,.166],q+D@[0,5.943,.112],.036,.031,D@X)
                self.link(17,17,q+D@[0,6.145,.124],q+D@[0,6.187,.061],.035,.029,D@X)
            c=q+Y*6.365
            self.keys['towers'].append(tidy(c+self.anchors[2]))
            self.side=3
            self.spout(20,'n-tower-'+str(i+1),c-.054*Y,at(a,1.734,17/9),7.689,.059,23,i*2)
            self.side=2
        self.side=3
        # 花口之上拱出四缕，下半束收回上层盘。中央束高取版顶，原喷口压力未知。
        self.keys['crown']=tidy(self.anchors[3]+Y*7.361)
        for i,a in enumerate(ring(4)):
            self.spout(21,'n-crown-'+str(i+1),at(a,.047,7.288),at(a,.468,6.999),10.984-(i%2)*.109,.117,28,i*3)
        self.side=2
    def rim(self):
        # 原方块石池最大宽十一格。四瓣在厚砌体外加薄石线脚，保留内壁和水面。
        for a in ring(4):
            R=turn(a);normal=R@Z
            # 正面的瓣分段收弧。瓣心宽 5.5，四转角不作圆形。
            def f(s):
                return R@[2.771*sin(s),0,4.504+1.227*cos(s)]
            for j in range(16):
                q,t=mid(j,j+1),pi/16
                l,h=f((j-8)*t),f((j-7)*t)
                o=mid(h,l)
                u=unit(h-l);v=np.cross(u,Y)
                L=np.linalg.norm(h-l)
                A=np.column_stack((u,Y,v))
                def tile(m,y,w,b,d):
                    self.box(22,m,o+v*b+Y*y,[L+.044,w,d+.0005*(j%2)],A)
                tile(14,.367,.731,-.118,.382)
                tile(31,1.356,1.327,-.134,.391)
                tile(12,2.179,.645,-.106,.32)
                tile(14,.246,.489,-.004,.286)
                tile(31,.506,.086,.033,.248)
                tile(13,.59,.122,.028,.201)
                tile(14,.692,.119,.008,.163)
                tile(13,.803,.118,.061,.161)
                tile(5,.91,.083,.071,.127)
                tile(3,1.015,.029,.066,.044)
                tile(31,1.352,.682,.038,.101)
                tile(13,1.761,.101,.065,.149)
                tile(14,1.85,.074,.061,.204)
                tile(31,1.945,.12,.051,.179)
                tile(14,2.104,.026,.075,.093)
                tile(13,2.246,.197,.066,.126)
                tile(14,2.342,.035,.071,.21)
                tile(12,2.435,.18,.104,.217)
                # 以数块窄石补外瓣与旧沿间隙，底至口均封闭，背面仍是整格内壁。
                x=np.dot(o,R@X);z=np.dot(o,normal)
                if 1.412<abs(x)<2.755:
                    b=4.402
                    self.box(22,14,R@[x,1.248,mid(b,z)],[abs(np.dot(h-l,R@X))+.144,2.48,z-b+.02],R)
                    self.box(22,13,R@[x,2.456,mid(b,z)],[abs(np.dot(h-l,R@X))+.145,.096+.0004*(j%2),z-b+.02],R)
                if abs(x)<=1.513:
                    self.box(22,13,R@[x,2.456,mid(5.386,z)],[abs(np.dot(h-l,R@X))+.156,.096+.0004*(j%2),z-5.356],R)
                # 每段依弧面的切线伸出叶尖。
                if 1<j<14:
                    s=1 if j>=8 else -1
                    def p(x,y,z):return o+A@[s*x,y,z]
                    self.line(23,[13,31,13,5],[p(x,y,z)for x,y,z in [(-.21,1.308,.095),(-.065,1.271,.127),(.067,1.369,.117),(.055,1.499,.129),(-.046,1.446,.111)]],.046,.047,v)
                    self.link(23,13,p(-.036,1.277,.121),p(.102,1.173,.108),.069,.108,v)
                    # 极细叶蔓沿瓣面回转，在瓣中以展开的叶尖收口。
                    self.line(23,[13,31,13],[p(x,y,z)for x,y,z in [(.061,1.362,.131),(.106,1.468,.13),(.203,1.526,.122),(.231,1.426,.107)]],.036,.053,v)
                    self.line(23,[31,13,5],[p(x,y,z)for x,y,z in [(.059,1.173,.102),(.098,1.113,.101),(.169,1.154,.112),(.145,1.226,.108)]],.037,.043,v)
                    self.link(23,31,p(.014,1.286,.089),p(.204,1.326,.097),.043,.083,v)
            for s in [-1,1]:
                def p(x,y,z):return R@[s*x,y,z]
                u=R@X
                # 方肩回折、长方开光与中部卷草。
                for m,y,d,n,b in [(14,.201,.366,.091,1.818),(13,.405,.078,.125,1.828),
                  (14,.497,.105,.081,1.819),(13,.692,.127,.12,1.833),(14,1.71,.09,.123,1.847),
                  (31,1.896,.301,.067,1.879),(14,2.046,.095,.095,1.906),(12,2.419,.179,.143,1.942)]:
                    self.box(22,m,p(3.647,y,4.493),[b,d,n*2],R)
                for x in [2.856,4.344]:
                    self.box(22,13,p(x,1.168,4.556),[.126,1.017,.099],R)
                for y in [.738,1.652]:
                    self.box(22,13,p(3.6,y,4.554),[1.477,.127,.106],R)
                self.box(23,31,p(3.6,1.217,4.514),[1.429,.942,.052],R)
                for k in [-1,1]:
                    self.line(23,[14,31,13,31,13,5],[p(3.6+k*x,y,4.573)for x,y in [(0,1.147),(.216,1.248),(.321,1.35),(.471,1.302),(.43,1.14),(.313,1.169),(.349,1.26)]],.056,.061,normal)
                    self.link(23,13,p(3.6+k*.094,1.167,4.548),p(3.6+k*.259,1.012,4.57),.072,.068,normal)
                    self.link(23,13,p(3.6,1.148,4.581),p(3.6+k*.075,1.329,4.584),.089,.076,normal)
                self.box(23,14,p(3.6,1.192,4.617),[.059,.134,.054],R)
    def posts(self):
        self.keys['posts']=[];self.keys['pendants']=[]
        for a in ring(4):
            R=turn(a)
            step=[R@[x,0,z]for x,z in [(4.,7.),(6.,6.),(7.,4.)]]
            for i,p in enumerate(step):
                d=atan2(p[0],p[2])
                self.keys['posts'].append(tidy(p+self.anchors[2]))
                A=turn(d+pi/8)
                for j,(m,y,b,w) in enumerate([(14,.084,.168,.258),(13,.187,.077,.221),(31,.966,1.502,.176),(14,1.738,.063,.21),(13,1.815,.096,.206),(18,1.878,.051,.19),(17,1.93,.081,.121),(16,2.038,.162,.065)]):
                    self.box(24,m,p+Y*y,[w*1.75,b,w*1.75],A)
                    self.box(24,m,p+Y*y,[w*1.75,b-.001,w*1.75],A@turn(pi/4))
                for t in ring(4):
                    B=turn(t+d)
                    self.box(24,13,p+B@[0,.981,.174],[.088,1.415,.036],B)
                    self.line(24,[18,17,16,18,17],[p+B@[0,y,z]for y,z in [(1.9,.082),(1.995,.149),(2.085,.118),(2.147,.025),(2.097,.012),(2.064,.06)]],.049,.054,B@X)
                self.box(24,17,p+Y*2.156,[.083,.102,.085],A)
            for left,right in zip(step,step[1:]):
                u=unit(right-left);v=np.cross(u,Y)
                center=mid(left,right)
                gap=np.linalg.norm(right-left)
                def b(x,y,t=0.):return center+u*x+Y*y+v*t
                # 栏杆明显下垂，八段独立开口。以悬链线过端点与垂饰焊点。
                r=gap*.5-.142
                x=np.linspace(-r,r,10)
                h=1.304+2.51*(np.cosh(x/2.51)-1)
                self.line(25,18,[b(i,j)for i,j in zip(x,h)],.066,.084,v)
                self.line(25,16,[b(i,j+.033,.024)for i,j in zip(x,h)],.031,.037,v)
                for s in [-1,1]:
                    self.link(25,17,b((r+.033)*s,h[0]),b((r-.052)*s,h[0]),.132,.144,v)
                    self.line(25,[16,17,18],[b(s*i,j)for i,j in [(0,1.487),(.119,1.552),(.23,1.471),(.201,1.412),(.133,1.47),(.164,1.379),(.402,1.325),(.49,1.407),(.412,1.474),(.367,1.397)]],.027,.035,v)
                    self.line(25,[17,18,16],[b(s*i,j)for i,j in [(.43,1.34),(.294,1.232),(.197,1.143),(.127,1.18),(.193,1.246),(.09,1.23),(0,1.125),(.094,.988),(.178,.89),(.072,.645),(.081,.541),(.011,.524)]],.03,.042,v)
                    self.line(25,[16,18],[b(s*i,j) for i,j in [(0,1.029),(.08,.911),(.052,.824),(.043,.635)]],.02,.028,v)
                self.link(25,17,b(0,1.551),b(0,.286),.034,.039)
                for j in [1.142,1.038,.572,.501,.428]:
                    self.link(25,16,b(-.064,j),b(.064,j),.05,.066)
                self.keys['pendants'].append(tidy(b(0,1.31)+self.anchors[2]))
    def serialize(self):
        b,g,m,c,s,R=[np.array(r)for r in zip(*self.rows)]
        assert np.max(abs(np.linalg.det(R)-1))<1e-6 and np.max(abs(R@R.transpose(0,2,1)-I))<1e-6
        p=c-np.einsum('ijk,ik->ij',R,s)*.5
        q=Rotation.from_matrix(R).as_quat()
        q=np.where(q[:,3:]<0,-q,q)
        rows=[[int(t),int(j),int(k),tidy(r),tidy(w),tidy(x)]for t,j,k,r,w,x in zip(b,g,m,p,s,q)]
        out=dict(rows=rows,anchors=anchors,colors=palette,groups=groups,features=self.keys,streams=self.streams,
                 dimensions=dimensions,bounds=[3484,65,635,3518,96,779])
        return json.loads(json.dumps(out,ensure_ascii=False))
def fingerprint(rows):return hashlib.sha256(json.dumps(rows,separators=(',',':')).encode()).hexdigest()
def assemble(raw=False):
    check()
    f=Fountain();f.stone();f.south();f.pedestal();f.plates();f.fishes();f.towers();f.rim();f.posts()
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
    print('PASS Xieqiqu',len(g['rows']),Counter(r[0]for r in g['rows']),Counter(r[1]for r in g['rows']))
if __name__=='__main__':main()
