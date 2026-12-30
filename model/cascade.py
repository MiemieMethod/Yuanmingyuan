"""大水法七级水帘。以图十五双柱中心距标定正投影，剖面深浅另按可达的池心位置调节。"""
from cascadebase import *
import numpy as np,sys,uuid
from math import pi,sin,cos,sqrt,atan2,hypot
from scipy.spatial.transform import Rotation
from fountain import X,Y,Z,I,T,V,unit,frame,turn,mid,ring,tidy,fingerprint,ship
from hunt import Hunt,rot,curve
from spires import palette as pale
ns='ymy_cascade52'
def ident(i):return uuid.uuid5(uuid.NAMESPACE_URL,'ymy:cascade:52:'+str(i))
palette=pale+[['moss_block','62733f'],['green_terracotta','52592b'],['green_concrete','465a31'],
              ['lime_terracotta','899547'],['ochre_froglight','ead387'],['stripped_spruce_log','64472c'],
              ['polished_blackstone','332e37'],['sandstone','ddca9e']]
groups=['壁座','龛口','下座反卷','壁柱','瓶花','盆树','大卷','上卷与悬饰','贝冠','缠枝','狮首','叠盘','吐水','盘口','水帘','溅花']
labels=['龛壁','西柱','东柱','顶花','狮首','盘座','狮口','翻水','垂水','水沫']
origin=V([OX+.5,69.,OZ+.5])
offsets=[[0,0,0],[-13,0,0],[13,0,0],[0,0,0],[0,0,0],[0,0,6],[0,0,0],[0,0,6],[0,-.5,6],[0,-.5,6]]
anchors=[list(origin+w)for w in offsets]
dimensions=[[38.,33.],[20.,34.],[20.,34.],[23.,40.],[10.,25.],[21.,22.],[10.,23.],[18.,22.],[18.,22.],[18.,22.]]
ranges=[2.7,2.08,2.08,2.37,1.57,2.2,1.9,1.98,1.98,1.33]
scale=1049/30
def u(x):return (x-672.5)/scale
def v(y):return 20.5+(676-y)/scale
def pix(x,y,z,s=1):return V([s*u(x),v(y),z])
def bez(a,b,c,d,n):
    return [(1-t)**3*V(a)+3*t*(1-t)**2*V(b)+3*t*t*(1-t)*V(c)+t**3*V(d)for t in np.linspace(0,1,n+1)]
def join(points):
    a=[points[0]]
    for b,c,d,n in points[1:]:a.extend(bez(a[-1],b,c,d,n)[1:])
    return V(a)
def fan(a):return V([sin(a),cos(a),0])
class Cascade(Hunt):
    def __init__(self):
        self.rows=[];self.keys={};self.streams=[];self.tiers=[];self.points=[]
        self.side=0;self.base=origin;self.A=I
    def key(self,k,p,ref=None):
        assert k not in self.keys
        self.keys[k]=tidy(self.world(p))
        if ref is not None:self.points.append([k,ref])
    def solid(self,g,m,x0,y0,z0,x1,y1,z1):
        a,b=V([x0,y0,z0]),V([x1,y1,z1])
        self.box(g,m,mid(a,b),abs(a-b))
    def trim(self,g,m,p,z,d,e,extra=.014):
        self.line(g,m,[[x,y,z]for x,y in p],e,d,x=Z,extra=extra)
    def stem(self,g,m,p,w,d=None):
        self.line(g,m,p,w,d,x=Z,extra=.024)
    def pearl(self,g,m,p,w,d=None):
        self.gem(g,m,p,[w,w,d or w])
    def leaf(self,g,m,p,q,w,z=.12,bulge=.07,rib=False):
        a,b=V(p),V(q);h=b-a
        f=a+.43*h+bulge*Z
        self.link(g,m,a,f,w*.75,z,x=X,extra=.055)
        self.link(g,m,f,b,w,z,x=X,extra=.049)
        if rib:self.link(g,0,a+Z*z*.44,f+h*.29+Z*z*.55,.041,z*.63)
    def bloom(self,g,p,r,petals=6,m=6,offset=0,center=3):
        p=V(p)
        for j,a in enumerate(ring(petals,offset)):
            d=fan(a)
            r0=rot(-np.degrees(a),2)
            self.box(g,m if np.isscalar(m)else m[j%len(m)],p+d*r*.606,[r*3.22/petals,r*.785,r*.494],r0@rot(-12))
            self.box(g,2,p+d*r*.43+Z*r*.154,[r*1.92/petals,r*.438,r*.362],r0@rot(-7))
        self.pearl(g,center,p+.273*r*Z,r*.78,r*.89)
    def curl(self,g,p,r,a,sg,d,e,m=0,num=16,turn=1.07,tail=.11):
        pts=[V(p)+fan(a+T*sg*turn*t)*r*(1-(1-tail)*t)for t in np.linspace(0,1,num+1)]
        self.stem(g,m,pts,e,d)
        self.pearl(g,2,pts[-1],d*1.29,e*1.18)
        return pts
    def wall(self):
        self.side=0
        # 背面与旧翼连续。低脚、斜收束腰、垂直墙身、压沿四层。
        for y,h,w,z,m in [(0,.53,37,4.38,5),(.53,.35,37,4.27,6),(.88,.26,37,4.12,3),(1.14,1.6,37,3.87,31),(2.74,.41,37,3.72,5),(3.15,.21,37,3.91,2),(3.36,.26,37,4.07,0),(3.62,3.42,37,3.29,4),(7.04,4.5,37,2.17,31),(11.54,.17,37,3.2,5),(11.71,.32,37,3.52,6),(12.03,.13,37,3.63,0)]:
            self.solid(0,m,-w/2,y,-6.5,w/2,y+h,z)
        # 壁心有深龛。柱间竖缝退后一层，凹铣的肩部按拱线转窄。
        self.solid(0,3,-7.76,12.159,-6.5,7.76,22.03,-1.63)
        for s in [-1,1]:
            self.solid(0,31,s*3.19,12.15,-1.64,s*7.73,21.01,.91)
            for x,w,z,m in [(3.35,.52,1.0,5),(3.75,.34,1.26,0),(4.6,1.39,1.155,2),(5.53,.24,1.24,6),(6.17,1.,.98,3),(6.96,1.1,1.31,1),(7.45,.28,1.14,6)]:
                self.solid(1,m,s*x-w/2,12.135,-.27,s*x+w/2,21.84,z)
            for y,h,w,z,m in [(12.12,.32,2.2,1.6,0),(12.44,.21,2.02,1.45,2),(19.81,.12,1.96,1.46,6),(21.18,.28,2.12,1.48,6),(21.46,.45,2.26,1.69,31),(21.91,.31,2.44,1.84,0)]:
                self.solid(1,m,s*6.89-w/2,y,-6.5,s*6.89+w/2,y+h,z)
            # 拱肩从竖向过渡到额枋。宽、深、弧度分层处理。
            p=join([(3.29,11.95),((3.29,15.6),(3.29,17.1),(3.29,19.52),1),
                  ((1.82,20.34),(1.65,22.12),(1.64,23.12),7),((1.2,23.4),(.64,23.56),(0,23.56),6)])
            p[:,0]*=s
            for i,((a,b),(c,d))in enumerate(zip(p[1:],p[2:])):
                x=.5*(a+c)
                if i<7:
                    self.solid(1,3,x,.5*(b+d)-.05,-1.65,5.77*s,max(b,d)+.28,.78)
            for off,up,z,w,h,m in [(-.17,-.12,-.69,1.92,.25,8),(-.04,0,.2,1.78,.38,2),(.085,.015,1.14,.62,.35,0),(.29,.15,1.24,.52,.087,5),(.49,.45,1.04,.65,.345,3),(.716,.633,1.27,.42,.16,6)]:
                q=p.copy()
                q[:,0]+=s*off*np.minimum(abs(q[:,0])/1.72,1);q[:,1]+=up
                self.trim(1,m,q,z,h,w,extra=.092)
            # 额内石券与流苏花
            self.key('西东'[s>0]+'龛脚',p[0].tolist()+[1.48])
            for x,y,r in [(4.75,18.81,.493),(4.0,19.43,.396),(4.45,20.24,.258),(3.83,20.73,.35)]:
                a=[s*x,y,1.49]
                self.bloom(1,a,r,6,[6,0,6],s*.14)
                for j in range(2):
                    q=[s*(x+.57-.38*j),y+.32+.38*j,1.62]
                    self.leaf(1,2,a,q,.205,.178)
            self.stem(1,0,[[s*x,y,1.368]for x,y in [(4.24,18.67),(4.1,18.06),(4.72,17.54),(4.91,17.88),(4.94,18.48),(4.54,18.94)]],.226,.124)
            self.stem(1,2,[[s*x,y,1.434]for x,y in [(4.76,18.21),(4.81,17.54),(4.39,17.12),(4.53,16.36)]],.164,.141)
            self.pearl(1,3,[s*4.54,16.3,1.46],.46)
            self.leaf(1,0,[s*4.53,16.12,1.43],[s*4.63,15.42,1.57],.37,.32)
        # 顶部墙背以窄竖石随卷边起拱，留出锥形冠下的两处透空。
        for j in range(-17,18):
            x=j*.349
            h=22.026+6.54*sqrt(max(0,1-(x/6.33)**2))
            self.solid(0,31 if j%3 else 3,x-.175,22.01,-6.5,x+.175,h,-.29)
            if abs(x)>1.47:self.solid(1,2,x-.175,21.009,-1.643,x+.175,h-.018,.624)
            else:self.solid(1,3,x-.175,23.378-.16*x*x,-1.6,x+.175,h-.132,.48)
        self.solid(0,3,-2.41,27.28,-3,2.41,31.87,.16)
        # 柱身背面以浅框交代石材收口。背立面没有同尺度图，保留素面。
        for s in [-1,1]:
            for a in (6.74,15):
                for j in (-1,1):
                    x=s*a+j*(1.683 if a>10 else .62)
                    self.solid(0,2,x-.088,12.25,-6.626,x+.088,21.7,-6.284)
        for y0,height,span,d,m in [(.027,.226,36.89,.206,5),(3.426,.169,36.878,.174,6),(11.691,.356,36.949,.272,2),(21.763,.251,15.674,.196,6)]:
            self.solid(0,m,-span*.5,y0,-6.5-d,span*.5,y0+height,-6.344)
        for j in range(1,8):
            y0=12.317+j*1.162
            self.solid(0,2,-6.156,y0,-6.573,6.156,y0+.083,-6.419)
        for x in (-15,15):
            self.solid(0,6,x-2.89,21.729,-6.71,x+2.89,21.975,-6.435)
        self.key('内券顶',[0,23.56,1.5],[672.5,569])
    def plinth(self,s):
        self.side=1 if s<0 else 2
        def stone(a,b,z,m,d):
            p=a.copy();p[:,0]*=s
            self.trim(2,m,p,z,b,d,extra=.081)
        def path(a):
            return V([[u(x),v(y)]for x,y in join(a)])
        # 下座成对反卷抱四瓣蕊。位于壁柱下的窄卷与宽扇纹分开。
        p=path([(872,990),((873,1080),(875,1136),(958,1132),9),((1005,1132),(990,1077),(963,1100),6),
               ((955,1113),(974,1120),(978,1107),5)])
        q=p.copy();q[:,0]=20.01-p[:,0]
        for t in [p,q]:
            stone(t,1.1,2.813,3,1.526)
            stone(t,.981,3.471,2,.696)
            stone(t,.839,3.844,0,.316)
            stone(t,.292,3.996,6,.167)
        for j in range(-5,6):
            a=pi+j*.262
            c=V([s*10.037,7.582,3.101]);h=fan(a);h[0]*=s
            self.box(2,2,c+h*1.744,[.621,1.86,1.31],rot(-s*np.degrees(a),2))
            self.box(2,5,c+h*2.214+Z*.473,[.382,.586,.636],rot(-s*np.degrees(a),2))
            self.box(2,6,c+h*1.486+Z*.655,[.406,1.126,.547],rot(-s*np.degrees(a),2))
        self.bloom(2,[s*10.021,7.87,3.962],1.173,8,[6,2],0,3)
        self.bloom(2,[s*10.021,7.87,4.31],.784,4,0,.13,5)
        for k in [-1,1]:
            c=V([s*(15+k*1.57),7.43,3.451])
            pts=self.curl(2,c,1.388,.38*s*k,s*k,.37,.74,6,18)
            self.stem(2,2,[[s*(15+k*.893),11.56,3.361],[s*(15+k*1.383),9.622,3.416],pts[0]],.682,.381)
            self.curl(2,[s*(15+.463*k),9.51,3.65],.539,2.981*k,-k,.202,.629,0,12)
            self.curl(2,[s*(15+.256*k),7.465,3.811],.573,2.642*k,-k,.186,.524,0,12)
            self.stem(2,0,[[s*(15+.088*k),9.34,3.63],[s*(15+.164*k),8.846,3.684],[s*(15+.584*k),8.192,3.759],[s*(15+.694*k),7.711,3.726]],.598,.221)
        self.solid(2,2,s*13.77,6.686,2.12,s*16.23,11.6,3.487)
        self.stem(2,2,[[s*13.667,6.892,3.672],[s*16.333,6.892,3.672]],.792,.275)
        for u0 in [4.684,10.051]:
            y0=7.132 if u0<7 else 10.253
            self.box(2,2,[s*u0,y0-.092,2.79],[1.396,.511,1.622])
            self.box(2,6,[s*u0,y0-.292,3.607],[1.655,.229,.674])
            for j in range(-2,3):
                a=j*.572; c=V([s*u0,y0,3.726])
                self.leaf(2,6,c,c+fan(a)*1.073,.327,.4)
            self.pearl(2,3,c,.471)
        # 柱脚深托，贴墙卷草钻进前檐之下。
        for j in [-1,1]:
            self.curl(2,[s*(15+j*2.313),11.16,3.264],.96,s*j*1.34,s*j,.251,.735,6,16)
            self.stem(2,31,[[s*(15+j*3.103),11.51,3.1],[s*(15+j*2.52),10.247,3.11],[s*(15+j*2.027),7.82,3.22]],1.42,.583)
    def pillar(self,s):
        self.side=1 if s<0 else 2
        c=15*s
        for y,h,w,z,m in [(11.8,.21,6.9,3.97,2),(12.01,.42,6.71,4.024,0),(12.43,7.36,5.38,2.781,31),(19.79,.25,5.82,3.271,6),(20.04,1.08,5.37,2.901,3),(21.12,.27,5.99,3.33,5),(21.39,.4,6.44,3.579,31),(21.79,.32,6.76,3.75,6),(22.11,.31,6.998,3.831,0)]:
            self.solid(3,m,c-w/2,y,-6.5,c+w/2,y+h,z)
        # 分开石芯、两端附柱、中央凹板、拐角露明侧柱。
        self.solid(3,2,c-1.146,12.405,2.74,c+1.146,19.811,3.314)
        for k in [-1,1]:
            for a,w,z,m in [(1.325,.431,3.378,6),(1.944,.783,3.102,2),(2.498,.458,3.13,1)]:
                self.solid(3,m,c+k*a-w/2,12.37,2.645,c+k*a+w/2,19.841,z)
            self.solid(3,6,c+k*2.33,12.36,-6.467,c+k*2.94,19.813,-5.072)
            self.solid(3,2,c+k*2.33,12.36,-2.431,c+k*2.86,19.813,1.673)
            p=[[c+k*x,y,3.406]for x,y in [(0,12.895),(.495,12.895),(.705,13.174),(.705,18.755),(.475,19.377),(0,19.377)]]
            self.stem(3,5,p,.22,.127)
            self.stem(3,0,V(p)+[k*.108,.042,.036],.236,.096)
            self.curl(3,[c+k*2.542,17.56,1.518],.731,s*k*.541,s*k,.251,.406,6,14)
        for j in range(-1,2):
            p=[[c+j*.448+o,y,3.349]for o,y in [(0,21.218),(-.211,20.827),(.07,20.412),(-.13,20.017)]]
            self.stem(3,[2,0,6],p,.97,.263)
        self.stem(3,5,[[c,19.684,3.337],[c,15.27,3.411]],.171,.087)
        for j in range(3):
            a=V([c,19.332-1.203*j,3.577])
            self.pearl(3,3,a,.412)
            for k in [-1,0,1]:
                self.leaf(3,0,a-.138*Y,a+X*k*.339-Y*.83,.314,.301,.045)
            self.pearl(3,2,a-.996*Y,.279)
        self.leaf(3,6,[c,15.83,3.549],[c,15.204,3.839],.211,.193)
        self.key(('东'if s>0 else'西')+'大柱顶',[c,22.42,3.831],[1197 if s>0 else 148,610])
        # 柱上长颈瓶。收腹、外撇口、悬花与垂叶扭转方向有别。
        bottle=len(self.rows)
        center=V([c,0,.772])
        for y,h,w,m in [(22.412,.485,3.653,2),(22.897,.245,3.251,5),(23.142,.739,2.649,3),(23.881,.313,3.154,6),(24.194,.27,3.329,0)]:
            self.box(4,m,center+Y*(y+h*.5),[w,h,w])
        def pot(profile,m,n=12):
            self.tube(4,m,[center.tolist()[:1]+[y,.772,r]for y,r in profile],n,depth=.524)
        pot([(24.436,1.172),(24.62,1.376),(25.418,1.553),(26.187,1.298),(27.316,.691),(28.408,.432),(28.743,.473)],2)
        pot([(28.712,.611),(28.944,.695),(29.093,.472),(30.256,.543),(30.53,.716),(30.719,.693)],6,10)
        a=center+Y*30.836
        self.pearl(4,3,a,1.28)
        for j,t in enumerate(ring(10)):
            d=turn(t)@Z
            self.leaf(4,6,a-.079*Y,a+.419*Y+d*.945,.406,.407)
            self.leaf(4,0,a+.338*Y,a+.729*Y+d*.708,.434,.33)
        self.pearl(4,6,a+.601*Y,.735)
        for k in [-1,1]:
            for j in range(6):
                h=30.143-j*.614
                w=.563+j*.151
                p=V([c+s*k*w,h,1.021])
                self.leaf(4,[2,6,0][j%3],p,p+[s*k*.336,-.81,.424],.513,.447,.127,True)
            self.stem(4,6,[[c+s*k*a,y,z]for a,y,z in [(0,24.512,2.282),(.773,24.694,1.961),(1.099,25.253,1.891),(.999,26.036,1.886),(.549,27.197,1.405),(.288,28.727,1.171)]],.308,.143)
            self.curl(4,[c+s*k*.291,24.94,2.271],.371,0,s*k,.099,.203,0,12)
        self.bloom(4,[c,25.725,2.183],.709,7,6,.094,3)
        self.bloom(4,[c,31.343,1.472],.724,8,[6,0],.12,2)
        # 从柱端到瓶花蕊在图十五中相隔 345 像素。瓶座下另有一层小托，不能与资本压沿重合。
        lift=v(265)-31.343
        for _,_,_,o,_,_ in self.rows[bottle:]:o[1]+=lift
        self.box(4,2,[c,22.78,.772],[3.624,.824,3.637])
        self.box(4,0,[c,23.214,.772],[3.803,.231,3.856])
        for j in range(-2,3):
            self.box(4,3,[c+j*.386,22.764,2.596],[.354,.692,.422],rot(-7*j,2))
            self.link(4,6,[c+j*.386,23.108,2.625],[c+j*.451,22.519,2.982],.247,.161)
        self.key(('东'if s>0 else'西')+'瓶花',[c,v(265),1.472],[1197 if s>0 else 148,265])
    def garden(self,s):
        self.side=1 if s<0 else 2
        x=9.956*s
        for y,h,w,z,m in [(12.122,.165,2.69,2.55,0),(12.287,.508,2.063,1.958,3),(12.795,.295,1.584,1.541,5),(13.09,.205,1.869,1.679,6)]:
            self.box(5,m,[x,y+h*.5,.918],[w,h,z])
        for profile,m in [([(13.281,.793),(13.568,.468),(13.951,.412),(14.484,.571),(15.229,1.116),(15.923,1.053),(16.208,.698)],31),
                          ([(16.175,.739),(16.472,.589),(16.843,.545),(17.019,.794)],2)]:
            self.tube(5,m,[[x,y,.918,r]for y,r in profile],12,depth=.51)
        for y,r,m in [(13.35,.669,0),(13.887,.515,3),(15.372,1.084,2),(16.954,.808,6)]:
            self.rim(5,m,[x,y,.918],Y,r,r,.151,.139,12)
        for j,t in enumerate(ring(10)):
            for y0,y1,r0,r1 in [(13.918,13.204,.431,.793),(14.026,14.865,.467,.92),(16.38,15.574,.601,1.065)]:
                a=turn(t)
                self.box(5,2,[x,0,.918]+a@V([0,(y0+y1)/2,(r0+r1)/2]),[.179,hypot(y0-y1,r1-r0),.156],a@rot(np.degrees(atan2(r1-r0,y1-y0))))
        self.box(5,29,[x,20.194,.902],[.216,6.896,.208])
        for k,(y,w,h)in enumerate([(17.404,.836,.602),(18.258,.954,1.284),(19.504,.922,1.81),(21.322,.701,1.556),(22.78,.61,1.677)]):
            for j,a in enumerate(ring(9,k*.23)):
                e=turn(a)@Z; p=V([x,y,.897])
                self.box(5,[25,24,26][(k+j)%3],p+e*.54*w+Y*h*.216,[w*.456,h*.71,w*.591],turn(a)@rot(14))
                self.box(5,24 if j%3 else 27,p+e*.42*w+Y*h*.668,[w*.418,h*.87,w*.455],turn(a)@rot(-21))
            self.gem(5,26,[x,y+h*.52,.887],[w*1.109,h*1.29,w*1.029])
        self.key(('东'if s>0 else'西')+'盆树梢',[x,24.6,.9],[1021 if s>0 else 324,532])
    def scroll(self,s):
        self.side=3
        # 大水法第十五图。先取大卷长边和卷首轮廓，再在两条轮廓之间架折石与线脚。
        def path(a):return V([[u(x)*s,v(y)]for x,y in join(a)])
        outer=path([(712,366),((789,376),(903,430),(902,516),17),
                    ((908,614),(809,610),(792,570),14),
                    ((777,531),(799,511),(818,502),7)])
        inner=path([(703,424),((765,431),(832,463),(843,513),17),
                    ((811,513),(828,579),(870,566),14),
                    ((889,551),(870,507),(850,499),7)])
        # 以内圈开口为终边，石带随外卷收尖。背后托心防止斜看露缝。
        midpath=(outer[:18]+inner[:18])*.5
        for j,(a,b)in enumerate(zip(midpath,midpath[1:])):
            w=np.linalg.norm(outer[j]-inner[j])
            self.trim(6,31,[a,b],.988,w*.96,1.276,.217)
        c=V([5.187*s,v(540),1.366])
        self.gem(6,3,c,[2.572,2.519,1.894])
        for d,z,w,m in [(.41,1.653,.641,2),(.164,1.947,.396,0),(.087,2.025,.133,5)]:
            for a in [outer,inner[:18]]:
                self.trim(6,m,a,z,d,w,.103)
        self.trim(6,2,midpath,1.781,.977,.181,.132)
        p=self.curl(6,c+.537*Z,1.355,1.161*s,s,.231,.506,0,30,.959,.453)
        self.bloom(6,[s*u(851),v(547),2.278],.712,6,[6,0],s*.162,3)
        self.key(('东'if s>0 else'西')+'下卷花',[s*u(851),v(547),2.56],[851 if s>0 else 494,547])
        # 上卷内翻，与下卷之间留出连续的背阴槽。
        p=path([(670,291),((704,294),(739,289),(767,269),8),
                ((798,299),(796,362),(764,365),12),
                ((730,366),(742,331),(756,345),8)])
        for d,z,w,m in [(.891,.267,1.611,3),(.813,1.319,1.084,2),(.494,1.86,.204,6),(.182,1.965,.149,0)]:
            self.trim(7,m,p,z,d,w,.166)
        p=path([(679,443),((712,453),(702,416),(724,417),7),((707,364),(730,350),(743,331),8)])
        self.trim(7,6,p,1.571,.376,1.194,.111)
        self.trim(7,0,p,2.124,.131,.205,.051)
        self.curl(7,[s*.602,32.685,1.583],.774,-.547*s,s,.317,1.433,2,20)
        self.curl(7,[s*.602,32.685,2.265],.774,-.547*s,s,.131,.251,0,20)
        # 爬花退到卷背。两列花不是瓶中的植物。
        vine=path([(946,584),((929,483),(860,383),(820,347),14),((822,310),(810,265),(748,243),10)])
        self.trim(9,2,vine,-.684,.759,1.461,.254)
        for j,(x,y,w) in enumerate([(934,539,.843),(901,469,.749),(889,422,.857),(828,372,.792),(826,319,.681),(802,267,.742)]):
            a=pix(x,y,-.021,s)
            self.bloom(9,a,w,6+(j%3),[0,6,2],s*(.27+j*.113),3)
            for i in [-1,0,1,2]:
                b=a+fan(s*(i-.12)*1.192)*w*1.29
                self.leaf(9,2,a-.283*Z,b-.394*Z,w*.546,.426,.16,True)
        # 从内券向上托住小苞与穿孔叶。
        a=V([s*2.044,25.336,1.362])
        for j in range(6):
            self.leaf(9,2,a+[0,.297,.112],a+[s*(j*.277-.477),-1.013-.113*j,.157],.292,.772,.063,True)
        self.bloom(9,a,.418,5,[0,3],s*.214)
        self.link(9,2,a-[0,0,.948],a,.688,.619,x=X)
        self.curl(7,[s*.563,25.96,1.961],.771,-s*1.34,-s,.203,.847,6,17)
    def crest(self):
        self.side=3
        # 中央五层悬饰。分层的疏密和端部尖榫取自图中轮廓。
        for j,(y,r,h,count) in enumerate([(306,1.44,.92,5),(333,1.181,1.261,3),(373,.842,1.061,3),(404,.681,.773,3),(429,.4,.553,1),(493,.961,1.152,3)]):
            for k in range(count):
                t=(k+.5)/count*2-1
                a=V([t*r,v(y)+.23*t*t,1.757-.387*t*t])
                self.link(7,3,a-Z*1.526,a,.319,.43,x=X)
                self.gem(7,[6,2,0][k%3],a,[2.82*r/count,h,1.298],rot(-28*t,2))
                self.leaf(7,2,a+Y*h*.271+Z*.315,a-Y*h*.535+Z*.421,.192,.214)
        a=V([0,v(250),.827])
        self.gem(8,31,a+.34*Y,[3.028,2.354,1.479])
        # 冠上七叶大扇；内层三枚直瓣，两侧横卷交接下方双涡。
        for j in range(-3,4):
            theta=j*.303;d=fan(theta)
            base=V([0,v(247),-.154])
            length=5.038-.495*(abs(j)/3)**1.4
            p=base+d*1.574;q=base+d*length
            self.box(8,31,mid(p,q),[1.114,length-1.413,1.332],rot(-np.degrees(theta),2))
            self.gem(8,2,q-.351*d,[1.349,1.405,1.278],rot(-np.degrees(theta),2))
            for k in [-1,1]:
                rim=[base+fan(theta+k*.142)*b+Z*.622 for b in [1.305,2.797,length-.16]]
                self.stem(8,6,rim,.311,.136)
            rim=[q+fan(theta+t)*.7-d*.406+Z*.642 for t in np.linspace(-1.481,1.481,7)]
            self.stem(8,0,rim,.332,.187)
            for k in range(3):
                e=q-d*(.247+k*.553)+Z*.911
                self.link(8,2,e-.537*Z,e,.157,.181)
                self.pearl(8,3,e,.213)
                for s in [-1,1]:
                    self.leaf(8,6,e,e+fan(theta+s*.583)*(-.446)+Z*.043,.197,.231)
            if j==0:self.key('冠心',[0,float(q[1])+.34,.613],[672.5,59])
        for j in [-1,0,1]:
            d=fan(j*.586);a0=V([0,32.972,1.119]);end=a0+d*(2.562-abs(j)*.149)
            self.leaf(8,3,a0,end,1.341,.91)
            self.pearl(8,2,end-d*.395,1.179,.89)
            self.leaf(8,0,a0+Z*.471,end+Z*.373,.322,.347)
            self.pearl(8,6,end+Z*.498,.286)
            for k in [-1,1]:
                self.stem(8,6,[a0+Z*.429+fan(j*.586+k*.261)*l for l in [.566,1.519,2.477]],.288,.139)
        for s in [-1,1]:
            self.curl(8,[s*1.752,33.947,1.314],.712,2.317*s,s,.284,.663,6,17)
            self.stem(8,0,[[s*x,y,1.601]for x,y in [(0,33.472),(1.372,33.263),(2.004,33.532),(2.169,33.955)]],.321,.133)
        self.pearl(8,3,[0,33.104,1.66],1.442,1.17)
    def head(self):
        self.side=4
        s=10
        b=V([0,20.47,-.235])
        # 狮首伸出龛底，颈后、两颊、耳窝、眼眶、狮髯分别做出进深。
        self.tube(s,[5,3,3,2],[[0,20.42,-1.811,1.11,.93],[0,20.48,-1.136,1.179,1.047],
                               [0,20.533,-.528,1.003,.912],[0,20.581,.108,.792,.637]],12,depth=.674)
        self.gem(s,3,b+[0,.072,.503],[1.383,1.352,1.237],rot(3))
        self.gem(s,2,b+[0,.457,.745],[.913,.614,.877],rot(18))
        # 卷鬣朝面部内旋，根部压入颈石。
        for j in range(-6,7):
            a=j*.334
            root=V([sin(a)*.756,20.492+cos(a)*.648,-.727])
            end=V([sin(a)*1.045,20.438+cos(a)*.873,.197-.169*abs(sin(a))])
            self.link(s,[3,2,5][j%3],root,end,.44,.513,extra=.174)
            self.curl(s,end,.261,a+.827,1 if j<0 else -1,.101,.333,[6,2][j%2],11,.923,.18)
        for t in [-1,1]:
            d=t*X
            a=rot(-39*t,2)
            self.gem(s,3,b+d*.806+Y*.564+Z*.391,[.572,.648,.498],a)
            self.rim(s,2,b+d*.789+Y*.556+Z*.669,Z,.232,.243,.077,.176,10)
            self.gem(s,9,b+d*.784+Y*.563+Z*.648,[.291,.341,.078],a)
            self.gem(s,2,b+d*.543-Y*.162+Z*.862,[.632,.688,.552],rot(16*t,2))
            eye=b+d*.319+Y*.181+Z*1.094
            self.gem(s,8,eye,[.406,.264,.255],rot(23*t,2))
            self.gem(s,6,eye+Z*.076,[.272,.209,.218],rot(19*t,2))
            self.pearl(s,30,eye-d*.027+Z*.158-Y*.014,.134)
            self.pearl(s,0,eye+Z*.214+Y*.009,.043)
            self.stem(s,2,[b+[t*x,y,z]for x,y,z in [(.092,.174,1.258),(.239,.306,1.242),(.46,.426,1.124),(.696,.308,1.026)]],.234,.159)
            self.stem(s,6,[b+[t*x,y,z]for x,y,z in [(.188,.093,1.216),(.336,.026,1.246),(.55,.146,1.157)]],.137,.067)
            self.gem(s,2,b+d*.213-Y*.247+Z*1.237,[.502,.37,.508],rot(-17*t,2))
            self.gem(s,4,b+d*.333-Y*.492+Z*1.084,[.244,.342,.354])
            for i in range(3):
                self.leaf(s,6,b+d*.356-Y*(.181+.098*i)+Z*1.274,b+d*(.845-.098*i)-Y*(.127+.221*i)+Z*(.933+i*.078),.062,.071)
            self.leaf(s,6,b+d*.289-Y*.342+Z*1.403,b+d*.241-Y*.561+Z*1.417,.079,.104)
            self.curl(s,b+d*.632-Y*.433+Z*.681,.325,-.223*t,t,.089,.428,0,14)
        self.gem(s,2,b+Z*1.197+Y*.081,[.284,.583,.425],rot(-21))
        self.gem(s,9,b+Z*1.417-Y*.118,[.419,.225,.222],rot(17))
        for t in [-1,1]:self.pearl(s,23,b+Z*1.509-Y*.126+X*t*.126,.108,.091)
        self.gem(s,3,b-Y*.723+Z*1.01,[.792,.276,.63])
        self.gem(s,23,b-Y*.513+Z*1.079,[.666,.38,.611])
        self.rim(s,13,b-Y*.523+Z*1.351,Z,.216,.157,.043,.196,12)
        self.key('狮首眉心',b+Y*.313+Z*1.272,[672.5,665])
        self.key('狮口',b-Y*.523+Z*1.473,[672.5,696])
    def basins(self):
        # 上起第一盘。正面有多层水束遮住的两档仅凭檐下的转折定位。
        table=[(19.144,1.718,2.77,1.03,11,721),(17.734,1.841,4.066,1.271,11,770),
               (15.893,2.137,5.38,1.458,13,833),(14.292,2.282,6.681,1.654,15,887),
               (12.129,2.771,8.08,1.937,17,969),(8.539,3.334,9.563,2.411,21,1092),
               (4.249,5.692,11.297,2.35,33,1244)]
        # y 为溢水刃顶部。每盘的正面是半椭圆，向里回扣叠进下一级。
        def lip(i,a):
            y,r,f,d,*_=table[i]
            return V([r*sin(a),y,f-d+d*cos(a)])
        self.side=5
        for i,(y,r,f,d,n,py) in enumerate(table):
            nxt=table[i+1][0]if i<6 else 0.
            back=(-1.819 if y>12 else 1.818)
            block=7 if i<2 else 9 if i<5 else 13
            zlim=back
            for j in range(-block,block+1):
                w=r/(block+.5);x=j*w
                roof=f-d+d*sqrt(max(.0,1-(x/r)**2))
                # 承石不外穿盘口，盘上留一小圈蓄水面。
                self.solid(11,3,x-w*.502,nxt-.052 if i<6 else 0,back,x+w*.502,y-.374,roof-.334)
                self.solid(11,2,x-w*.502,y-.684,back,x+w*.502,y-.139,roof-.111)
                self.side=7
                zz=(lip(i-1,np.arcsin(np.clip(x/table[i-1][1],-.995,.995)))[2]-.41)if i else -.886
                if i and abs(x)>=table[i-1][1]:zz=max(back+.306,table[i-1][2]-table[i-1][3]-.272)
                self.solid(13,[18,19,18,19][j%4],x-w*.5,y-.138,zz,x+w*.5,y-.027,roof-.045)
                self.side=5
            A=np.linspace(-pi*.5,pi*.5,n+3)
            ledge=[lip(i,a)for a in A]
            for j,(w0,h,offset,m)in enumerate([(.524,.226,.699,5),(.431,.128,.527,6),(.313,.248,.354,3),(.419,.199,.167,0),(.457,.113,.056,2)]):
                self.line(11,m,V(ledge)-Y*offset-Z*.088,h,w0,x=Y,extra=.097)
            for j,t in enumerate(np.linspace(-1.36,1.36,n+1)):
                a=lip(i,t)
                d1=unit(V([sin(t)/r,0,cos(t)/d]))
                tip=a-Y*.961+d1*.006
                self.link(11,[2,0,2][j%3],a-.39*Y,tip,.137,.204,x=Y,extra=.037)
                self.pearl(11,3,tip,.206)
            for s in [-1,1]:
                a=lip(i,pi*s/2)
                z=2.291 if y<12 else .447
                self.solid(11,2,a[0]-.158,y-.681,z,a[0]+.158,y-.022,a[2]+.111)
                self.solid(11,0,a[0]-.228,y-.193,z,a[0]+.228,y,a[2]+.124)
            self.key('第'+str(i+1)+'级盘心',lip(i,0),[672.5,py])
            self.tiers.append(dict(level=i+1,lip=tidy(self.world(lip(i,0))),width=round(r*2,4),depth=d,
                              fall=round(y-nxt,3),threads=n,top=round(y+69,3),evidence='遮处推分' if i in (1,3) else '可见转折'))
        # 末盘两端压脚。足宽盖住碰撞芯，向内收两级，平面断在池边以内。
        for s in (-1,1):
            self.solid(11,5,s*5.488,.0,3.814,s*6.725,.287,7.011)
            self.solid(11,3,s*5.523,.287,3.819,s*6.604,1.061,6.853)
            self.solid(11,6,s*5.535,1.061,3.826,s*6.643,1.195,6.934)
            self.solid(11,2,s*5.613,1.195,3.741,s*6.256,1.549,6.553)
        # 狮口向下聚成窄股，穿过第一盘的水面。
        self.side=6
        a=V(self.keys['狮口'])-origin
        for k in [-2,-1,0,1,2]:
            p=a+X*k*.056-Z*.114
            q=V([k*.276,table[0][0]-.037,2.144-.026*k*k])
            pts=bez(p,p+Z*.486,q+Y*.427-Z*.242,q,6)
            self.line(12,[18,20,19,18,20],pts,.139,.148,x=X,extra=.017)
            self.streams.append(dict(i=0,j=k+2,points=[tidy(self.world(p))for p in pts]))
        for i,(y,r,f,d,n,py) in enumerate(table):
            for j,t in enumerate(np.linspace(-1.,1.,n)):
                # 投影按等横距布置。水滴跃过唇口后按竖直加速落入下一盘。
                x=t*(r-.117);p=lip(i,np.arcsin(x/r))
                down=table[i+1][0]-.028 if i<6 else -.137
                dx=t*(.183+.038*i)
                q=V([x+dx,down,p[2]+.647+.031*i])
                if i==6:q[2]=max(q[2],10.329)
                if i<6:
                    y2,r2,f2,d2,*_=table[i+1]
                    q[0]=np.clip(q[0],-r2+.22,r2-.22)
                    q[2]=min(q[2],f2-d2+d2*sqrt(1-(q[0]/r2)**2)-.315)
                w=r/n*1.67
                w*=.898+.137*sin(j*1.914+i*.971)**2
                a=p-Z*.106-Y*.065
                h=.113+.069*sin(.4*i+1.139*j)**2
                move=q-a;L=a[1]-q[1]
                peak=sqrt(h)/(sqrt(h)+sqrt(h+L))
                midrise=1.5*peak
                def drop(t):
                    b=a+move*t
                    b[1]=a[1]+h-h*(t/peak-1.)**2
                    return b
                times=[0,.52*peak,peak,midrise,2.17*peak,max(.769,2.17*peak+.024),1.]
                pts=[drop(tt)for tt in times]
                assert all(aa<bb for aa,bb in zip(times,times[1:])) and np.linalg.norm(pts[-1]-q)<.001,(i,times)
                self.side=7
                self.line(13,[19,18,20],pts[:4],w*1.16,.171,x=X,extra=.057)
                self.side=8
                self.line(14,[18,19,17]if j%2 else[20,18,19],pts[3:],[w,.93*w,w*.784],[.141,.109,.129],x=X,extra=.047)
                self.line(14,20,V(pts[3:])+Z*.055+X*w*(.174 if j%2 else -.193),.043,.074,x=X,extra=.028)
                self.side=9
                self.box(15,20,q+.058*Y,[w*1.102,.148,.268],rot(-17*sin(j),2))
                if j%2==0:
                    self.link(15,18,q+Y*.072,q+Y*(.187+.172*cos(j)**2)+Z*.197,.063,.073,x=X)
                rec=dict(i=i+1,j=j,points=[tidy(self.world(p))for p in pts],duration=round(sqrt((L+h)/4.9)+sqrt(h/4.9),6),peak=round(h,7))
                self.streams.append(rec)
        self.key('末盘入池',[0,-.137,12.14])
    def serialize(self):
        b,g,m,c,s,R=[np.array(r)for r in zip(*self.rows)]
        assert np.max(abs(np.linalg.det(R)-1))<1e-6 and np.max(abs(R@R.transpose(0,2,1)-I))<1e-6
        p=c-V(offsets)[b]-np.einsum('ijk,ik->ij',R,s)*.5
        q=Rotation.from_matrix(R).as_quat()
        q=np.where(q[:,3:]<0,-q,q)
        rows=[[int(t),int(j),int(k),tidy(r),tidy(w),tidy(x)]for t,j,k,r,w,x in zip(b,g,m,p,s,q)]
        out=dict(rows=rows,anchors=anchors,colors=palette,groups=groups,names=labels,features=self.keys,streams=self.streams,
                 levels=self.tiers,projection=self.points,ranges=ranges,dimensions=dimensions,bounds=[4184,65,596,4225,111,622])
        return json.loads(json.dumps(out,ensure_ascii=False))
def assemble():
    check();t=Cascade()
    t.wall()
    for k in [-1,1]:
        t.plinth(k);t.pillar(k);t.garden(k);t.scroll(k)
    t.crest();t.head();t.basins()
    out=t.serialize()
    assert len(out['streams'])==126 and len(out['levels'])==7
    return out
def measure(g):
    lines=[]
    for j,(i,layer,m,p,s,q)in enumerate(g['rows']):
        corners=ship.corner(p,s,q)
        lines.append(' '.join([str(ident(j)),'minecraft:'+palette[m][0],*[str(z)for z in g['anchors'][i]],'0',*(f'{t:.8f}'for t in corners.ravel())]))
    return '\n'.join(lines)+'\n'
def main():
    check();g=assemble()
    save(model,g)
    proofile.write_text(measure(g),'ascii',newline='\n')
    print('PASS cascade',len(g['rows']),Counter(r[0]for r in g['rows']),Counter(r[1]for r in g['rows']))
if __name__=='__main__':main()
