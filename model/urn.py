"""观水法阶前兽足盖器。局部横轴正向为西，纵轴正向为北。每侧以原铺方中心为准。"""
from urnbase import *
import numpy as np,uuid,sys
from scipy.spatial.transform import Rotation
from math import pi,cos,sin,sqrt,hypot,atan2
from fountain import X,Y,Z,I,T,V,unit,frame,turn,mid,ring,tidy,ship,at
from hunt import rot,curve
from cascade import bez,join,fan,fingerprint
from screen import Screen
ns='ymy_urn55'
def ident(i):return uuid.uuid5(uuid.NAMESPACE_URL,'ymy:urn:55:'+str(i))
def prior_without_urn(exist,serial):
    d=json.loads(model.read_text('utf8'))
    live={serial(e)for arr in exist.values()for e in arr if ns in e.get('Tags',[])}
    assert len(live)>0 and live=={ident(i)for i in range(len(d['rows']))}
    out={p:[e for e in a if ns not in e.get('Tags',[])]for p,a in exist.items()}
    return {p:a for p,a in out.items() if a}
palette=[
 ['smooth_quartz','e6e0d5'],['quartz_block','e1d8cb'],['polished_diorite','b8b3a7'],
 ['smooth_sandstone','d5c498'],['calcite','e5e4db'],['bone_block','d6cfae'],
 ['cut_sandstone','c9b57e'],['light_gray_terracotta','8f7e74'],
 ['waxed_exposed_copper','9f765b'],['waxed_exposed_cut_copper','987056'],
 ['waxed_copper_block','bc704d'],['waxed_cut_copper','b26846'],
 ['waxed_weathered_copper','678475'],['waxed_weathered_cut_copper','5e7c70'],
 ['waxed_oxidized_copper','47887d'],['brown_terracotta','59392b'],
 ['gray_terracotta','3b302c'],['stripped_dark_oak_log','463322'],
 ['raw_gold_block','d2a44c'],['polished_blackstone','2d292d'],
 ['mud_bricks','805b49'],['yellow_terracotta','b68029'],['terracotta','95583e']]
groups=['石座下枋','曲腹与束腰','花叶开光','侧框垂花','石座上枋','承盘','盘沿垂珠',
        '三屈足','足上卷叶','腹底垂球','鼓腹','兽首','束花','垂璎','肩颈','盖沿面饰','莲瓣盖','球钮']
labels=['东器','西器']
anchors=[[x+.5,68.9,OZ+.5]for x in centers]
dimensions=[[6.,12.1],[6.,12.1]]
ranges=[1.62,1.62]
B=turn(pi);pair=(-1,1)
def smooth(points,n):return curve([[x,y,0]for x,y in points],n)[:,:2]
class Urn(Screen):
    def __init__(self):
        self.keys={};self.rows=[];self.parts=[];self.shells=[];self.marks=[]
    def station(self,i):
        self.side=i;self.origin=V(anchors[i]);self.spin(0)
    def spin(self,theta):
        self.base=self.origin+Y*.1
        self.A=B@turn(theta)
    def box(self,g,m,o,s,r=I):
        assert min(s)>.003 and np.isfinite(s).all() and np.isfinite(o).all(),(g,m,o,s)
        self.rows.append((self.side,g,m,self.world(o)-self.origin,V(s),self.A@r))
    def spot(self,key,p,group):
        a=labels[self.side]+key
        self.key(a,p)
        self.marks.append([a,self.side,group])
    def straight(self,g,m,u,v,w,h=None,x=X,ext=.015):
        self.link(g,m,u,v,w,h,x=x,extra=ext)
    def molding(self,g,m,y0,y1,r):
        self.box(g,m,[0,(y0+y1)*.5,0],[2*r,y1-y0,2*r])
    def square(self,g,sections):
        # 各段有连续的斜面、方实心和角部的小收分。
        for (a,r,_),(b,t,m) in zip(sections,sections[1:]):
            u=min(r,t)
            self.molding(g,m,a,b,u-.004 if abs(t-r)>.001 else u)
            if abs(r-t)<.001:continue
            dy=b-a;dr=t-r;L=hypot(dr,dy)
            d=min(.16,.68*abs(dr)+.04)
            for j in range(4):
                A=turn(j*pi/2);f=A@Z
                c=.5*(a+b)*Y+.5*(r+t)*f
                n=(f*dy-Y*dr)/L
                self.box(g,m,c-n*d*.5,[r+t+.012,L+(.0 if a<.4 else .013),d],A@rot(np.degrees(atan2(dr,dy))))
                # 对角脊随使用中的收分倾斜，遮合端头。
                v=A@(X+Z)
                self.straight(g,m,Y*a+v*(r-.121),Y*b+v*(t-.121),.152,.154,unit(A@(X-Z)),.006)
    def spindle(self,g,rows,n=20,d=.094):
        # 一道径向剖面扫成有厚度的封闭折面。内芯只占最小半径，折面保留束腰和外挑。
        a0=len(self.rows)
        for (a,r,_),(b,t,m) in zip(rows,rows[1:]):
            h=b-a;dr=t-r;L=hypot(dr,h)
            assert h>0 and min(r,t)>0
            R=min(r,t);co=cos(pi/n)
            dd=min(d,.56*R)
            self.box(g,m,[0,(a+b)*.5,0],[1.36*R,h+.002,1.36*R])
            if abs(dr)<.01 and d>.26:
                self.box(g,m,[0,(a+b)*.5,0],[1.37*R,h,1.37*R],turn(pi/4))
            for A in ring(n):
                axis=turn(A);v=axis@Z
                normal=(v*h-Y*dr)/L
                ctr=Y*((a+b)*.5)+v*((r+t)*.5)
                self.box(g,m,ctr-normal*(dd*.5),[2*max(r,t)*np.tan(pi/n)+.008,L+.012,dd],
                         axis@rot(np.degrees(atan2(dr,h))))
        self.shells.append([self.side,g,n,len(self.rows)-a0,rows])
    def ridge(self,g,m,y,r,h,d=.06,n=20):
        for A in ring(n):
            self.box(g,m,at(A,r-d/2,y),[2*r*np.tan(pi/n)+.007,h,d],turn(A))
    def ball3(self,g,m,p,r,ang=I):
        # 12 角内接表面保留平面，亚格高光与游戏方块材质一致。
        p=V(p);r=V(r)
        if g in (11,15):
            # 额面椭球沿高度逐圈收分，颊宽与前后深度分别取值，避免对角顶点盖住双眼。
            levels=[-.965,-.72,-.25,.25,.72,.965]
            self.tube(g,m,[[p[0],p[1]+r[1]*y,p[2],r[0]*sqrt(1-y*y),r[2]*sqrt(1-y*y)]for y in levels],10,depth=.62)
            self.box(g,m,p,r*[1.27,1.48,1.21])
            return
        for a in [0,pi/3,-pi/3]:
            self.box(g,m,p,r*[1.94,1.42,1.24],ang@turn(a))
        self.box(g,m,p,r*[1.34,1.98,1.34],ang)
        self.box(g,m,p,r*[1.34,1.96,1.34],ang@turn(pi/4))
    def tip(self,g,m,p,w,h,d,ang=I):
        self.box(g,m,p,[w,h,d],ang)
        self.box(g,m,p,[w*.66,h*1.26,d*1.08],ang)
    def plinth(self):
        # 自铺地方心上量。方座五格。下脚正面、曲腹和挑檐分三组。
        self.square(0,[(0,2.50,0),(.30,2.50,2),(.38,2.46,4),(.45,2.46,1),(.78,1.95,1),(.86,1.98,0),
                       (.93,1.91,2),(1.10,1.91,1),(1.18,1.99,4),(1.36,1.80,1),(1.42,1.82,0)])
        prof=[(1.40,1.81,0),(1.56,1.82,0),(1.79,1.91,1),(2.26,2.22,1),(2.56,2.37,1),
              (2.82,2.40,1),(3.07,2.37,1),(3.30,2.27,1),(3.46,2.10,1),(3.53,2.10,2)]
        self.square(1,prof)
        self.square(4,[(3.51,2.11,1),(3.61,2.20,4),(3.83,2.38,1),(3.91,2.40,0),
                       (4.15,2.40,1),(4.21,2.33,2),(4.42,2.48,0),(4.52,2.5,0),(4.58,2.5,1)])
        def span(y):return np.interp(y,*np.array(prof).T[:2])
        for k in range(4):
            self.spin(k*pi/2)
            for layer,a,b,r,t,N,g,mat in [(0,.46,.77,2.438,1.99,21,0,4),(1,1.18,1.353,2.,1.82,21,0,0),
                         (2,3.60,3.824,2.23,2.407,25,4,4),(3,4.225,4.421,2.364,2.508,27,4,4)]:
                for j in range(N):
                    x=(2*j+1)/N-1
                    self.straight(g,mat,[x*r,a,r],[x*t,b,t],.64*(r+t)/N,.052,X,.006)
            def relief(p,w,m=4,h=.11,dr=.047):
                pts=[[x,y,span(y)+dr]for x,y in p]
                self.line(2+k%2,m,pts,h,w,Z,.025)
            # 两侧框上宽下窄，随座腹上承下收。正背取双叶环结，左右取花绶。
            for s in pair:
                relief([(s*x,y)for x,y in [(0,1.68),(1.31,1.68),(1.37,1.77),(1.49,1.83),(1.62,2.01),
                     (1.86,2.60),(1.91,2.84),(1.78,2.91),(1.71,3.045),(0,3.045)]],.060,2,.098,.031)
                if k%2==0:
                    def mirror(p):return [(s*x,y)for x,y in p]
                    for j,(a,b,h) in enumerate([((.35,2.54),(1.46,2.94),.09),((.38,2.39),(1.52,2.20),.11),
                                                    ((.37,2.24),(.99,1.79),.092),((.21,2.77),(.89,3.024),.061)]):
                        A=V(a);D=V(b)-A;norm=unit(V([-D[1],D[0]]))
                        for sign in pair:
                            pts=[A,A+.37*D+(sign-.34)*norm*h,A+.73*D+(sign-.25)*norm*h*.74,A+D]
                            relief(mirror(pts),.090,4 if sign==1 else 0,.14,.069)
                    relief(mirror([(0,2.98),(.26,2.99),(.53,2.85),(.72,2.71),(.90,2.73),(.96,2.77)]),.068,0,.13,.124)
                    relief(mirror([(0,2.16),(.23,2.25),(.36,2.46),(.46,2.51),(.50,2.42),(.43,2.39)]),.073,0,.16,.13)
                    relief(mirror([(.22,2.29),(.37,2.12),(.34,1.95),(.22,1.78),(0,1.75)]),.060,2,.121,.085)
                    relief(mirror([(.04,2.15),(.25,1.94),(.12,1.89),(.03,2.03)]),.101,4,.122,.096)
                else:
                    relief([(s*x,y)for x,y in [(.12,2.42),(.21,2.32),(.32,2.13),(.35,1.86)]],.103,4,.16,.08)
                    relief([(s*x,y)for x,y in [(.07,2.41),(.11,2.09),(.06,1.79)]],.098,2,.16,.075)
            if k%2==0:
                self.tip(2,4,[0,2.63,2.5],.21,.34,.28,rot(45,2))
                self.tip(2,0,[0,2.81,2.61],.17,.17,.17)
                self.tip(2,2,[0,2.02,2.07],.21,.15,.23)
            else:
                self.rosette(3,[0,2.65,2.44],.34,8,m=4,ct=2)
            if k==0:
                self.spot('下脚正中',[0,.17,2.5],0)
                self.spot('正面叶结',[0,2.63,2.63],2)
                self.spot('上枋边',[0,4.48,2.5],4)
            elif k==1:self.spot('西面垂花',[0,2.65,2.53],3)
            elif k==3:self.spot('东面垂花',[0,2.65,2.53],3)
        self.spin(0)
    def platter(self):
        self.spindle(5,[(4.555,1.70,8),(4.65,1.77,9),(4.73,1.705,10),(4.96,1.67,15),
                         (5.035,1.765,9),(5.14,1.775,10),(5.195,1.73,8)],24,.14)
        self.bowl(5,8,[0,5.158,0],3.41,.075,n=12)
        self.ridge(5,12,4.742,1.723,.047)
        self.ridge(5,18,5.02,1.738,.029)
        # 下垂幅度按盘沿内的净高，珠数依直径均分。每段端点向枢纽升起。
        for k in range(6):
            A=k*T/6.
            self.spin(A)
            self.tip(6,12,[0,4.899,1.737],.205,.206,.10,rot(45,2))
            self.tip(6,18,[0,4.904,1.8],.11,.127,.102)
            if k==0:self.spot('盘缘正珠',[0,4.904,1.85],6)
            last=at(0,1.69,4.94)
            for j in range(1,12):
                q=j/12.;a=q*T/6
                pos=at(a,1.718,4.955-.153*sin(pi*q))
                self.straight(6,8,last,pos,.039,.049,Y)
                self.tip(6,5 if j%2 else 3,pos,.111,.091,.125,turn(a)@rot(38,2))
                last=pos
            self.straight(6,8,last,at(T/6,1.703,4.94),.039,.049,Y)
        self.spin(0)
        self.spot('承盘上沿',[0,5.146,1.764],5)
    def legs(self):
        # 铜版正面可数三处触盘点。两器按同向三等分布足，实际后侧不可见。
        for k in range(3):
            self.spin(T*k/3)
            # 蹄叉在脚尖渐开，胫内折再向腹下后收。
            for s in pair:
                self.straight(7,17,[s*.062,5.226,1.575],[s*.046,5.313,1.36],.115,.128,X,.013)
                self.straight(7,8,[s*.053,5.296,1.514],[s*.033,5.391,1.305],.105,.110)
            self.tube(7,[8,8,9,12,8,9],[
                [0,5.331,1.42,.108,.102],[0,5.412,1.308,.109,.095],[0,5.522,1.205,.087,.092],
                [0,5.87,.901,.081,.088],[0,5.985,.846,.116,.116],
                [0,6.175,.969,.14,.14],[0,6.40,1.144,.186,.162],[0,6.683,1.183,.204,.201],
                [0,6.994,1.109,.15,.161]],6)
            self.ball3(7,9,[0,5.436,1.287],[.115,.082,.124])
            self.tip(7,13,[0,5.967,.833],.164,.125,.189)
            self.spot('蹄尖'+str(k+1),[0,5.269,1.58],7)
            self.spot('屈膝'+str(k+1),[0,5.989,.846],7)
            # 翻卷的肩叶从膝上包向器底，两条小筋逐级收窄。
            for s in pair:
                self.path(8,8,[(0,6.39),(s*.18,6.44),(s*.276,6.62),(s*.334,6.875),
                       (s*.246,7.016),(s*.053,6.989),(s*.018,6.859)],.107,.186,1.243)
                self.path(8,10,[(0,6.407),(s*.129,6.555),(s*.193,6.771),
                       (s*.179,6.893),(s*.068,6.92)],.079,.139,1.346)
                self.path(8,12,[(0,6.416),(s*.029,6.69),(s*.131,6.768)],.057,.112,1.405)
            self.scroll2(8,[0,6.91],.196,-1.01,-1,.079,.135,1.415,9,9)
            self.spot('卷叶'+str(k+1),[0,6.841,1.465],8)
        self.spin(0)
        self.spindle(9,[(5.796,.071,8),(5.90,.19,8),(6.026,.22,9),(6.089,.142,10),
                         (6.224,.119,15),(6.325,.371,12),(6.431,.57,9),(6.52,.621,8)],10,.11)
        self.spot('腹底垂球',[0,5.949,.213],9)
    def belly(self):
        self.spindle(10,[(6.45,.537,8),(6.55,.85,8),(6.718,1.033,9),(6.777,1.075,10),(6.863,1.05,12),
                      (7.037,1.30,9),(7.30,1.53,8),(7.67,1.72,8),(8.01,1.777,8),
                      (8.398,1.739,8),(8.677,1.618,8),(8.94,1.396,8),(9.078,1.12,9)],24,.279)
        for y,r,m,d in [(6.57,.924,12,.064),(6.86,1.127,10,.066),(7.017,1.334,9,.107),(8.995,1.28,12,.057)]:
            self.ridge(10,m,y,r,d,.119)
        for j in range(32):
            self.spin(T*(j+.5)/32)
            self.straight(10,12 if j%4 else 10,[0,6.601,.886],[0,6.761,1.078],.105,.064)
        self.spin(0)
    def face(self,k):
        # 腹上长吻，眉上卷角与盖沿短面的五官分开。
        self.spin(k*T/5)
        self.base+=Y*.0625
        self.ball3(11,9,[0,7.994,1.746],[.366,.469,.25])
        for s in pair:
            self.tip(11,8,[s*.257,8.023,1.889],.267,.363,.201,rot(-s*25,2))
            self.tip(11,15,[s*.175,8.15,1.983],.188,.109,.091,rot(s*14,2))
            self.tip(11,5,[s*.18,8.135,2.03],.103,.079,.048)
            self.box(11,19,[s*.164,8.138,2.053],[.056,.057,.037])
            self.path(11,12,[(s*.025,8.202),(s*.15,8.265),(s*.237,8.255),(s*.338,8.296)],.058,.079,2.011)
            self.path(11,9,[(s*.109,8.297),(s*.29,8.44),(s*.48,8.412),(s*.343,8.286)],.102,.131,1.832)
            self.path(11,8,[(s*.07,8.33),(s*.168,8.488),(s*.295,8.537),(s*.425,8.487),
                       (s*.469,8.398),(s*.409,8.351),(s*.355,8.412)],.089,.128,1.965)
            for j in range(4):
                a=s*(.393+.047*sin(j*.95))
                y=8.056-.159*j
                self.path(11,[9,12],[(s*.246,y+.096),(a,y+.037),(a*1.242,y-.04),
                         (a*.883,y-.069),(s*.19,y-.019)],.090,.145,1.783-.047*j)
            self.straight(11,15,[s*.299,8.047,1.884],[s*.16,7.663,2.061],.044,.061)
            self.tip(11,18,[s*.264,7.868,1.951],.045,.045,.063)
        self.box(11,8,[0,7.984,1.978],[.25,.427,.176],rot(-18))
        self.box(11,10,[0,7.956,2.064],[.074,.421,.066],rot(-16))
        self.tip(11,20,[0,7.756,2.021],.409,.195,.213)
        self.tip(11,9,[0,7.634,2.025],.331,.128,.159)
        for s in pair:
            self.tip(11,16,[s*.111,7.797,2.133],.063,.052,.023,rot(s*15,2))
        self.box(11,17,[0,7.686,2.119],[.274,.033,.03])
        self.spot('长吻'+str((1,2,4,5,3)[k]),[0,7.781,2.142],11)
        self.spot('卷角'+str((1,2,4,5,3)[k]),[.279,8.566,1.979],11)
    def tie(self,k):
        self.spin((k+.5)*T/5)
        self.base+=Y*.125
        # 束花在两兽面之间，起点随花结上移，三股绳错谷，中央挂到卷叶上方。
        for j in range(7):
            a=j*T/7
            d=fan(a)
            p=V([0,8.63,1.666])
            v=V([cos(a),-sin(a),0])
            pts=[p+.078*d,p+.306*d-.146*v,p+.423*d-.129*v,
                 p+.45*d+.019*v,p+.377*d+.115*v,p+.109*d+.031*v]
            self.line(12,8 if j%2 else 9,pts,.169,.126,x=Z,extra=.028)
            self.line(12,10,[x+.102*Z for x in pts[:4]],.058,.037,x=Z,extra=.014)
        self.ball3(12,13,[0,8.635,1.745],[.155,.161,.148])
        self.spot('束花'+str((1,4,2,5,3)[k]),[0,8.63,1.881],12)
        self.spin((k+1)*T/5)
        for j,(drop,r,m,count) in enumerate([(1.02,1.829,12,17),(1.133,1.799,15,17),(1.232,1.768,9,17)]):
            last=None
            for l in range(count):
                t=l/(count-1);a=(t-.5)*T/5
                sag=(sin(pi*t)**.705)
                p=at(a,r-.184*sag+.175*sin(pi*sag)+.041*sin(pi*t*16+j*2),8.37-drop*sag+.125*(1-sag))
                if l%2==0:self.tip(13,m if l%4 else 8,p,.145,.136,.144,turn(a)@rot(45,2))
                if last is not None:self.straight(13,m,last,p,.085,.069,Y,.028)
                last=p
            if j==0:self.spot('垂花底'+str((1,4,2,5,3)[k]),[0,8.37-drop,r-.184],13)
    def head(self,k):
        # 盖下短面无长吻，鼻翼接弧唇，侧看颊下各有三瓣下垂物。
        self.spin(np.deg2rad((39.,141.,219.,321.)[k]))
        self.base+=Y*.0625
        self.ball3(15,8,[0,9.919,1.012],[.361,.321,.226])
        self.tip(15,8,[0,9.834,1.181],.415,.345,.166)
        self.tip(15,9,[0,9.723,1.199],.313,.219,.172)
        self.path(15,10,[(-.21,10.063),(-.054,10.151),(.103,10.148),(.231,10.105)],.065,.091,1.211)
        for s in pair:
            self.tip(15,8,[s*.227,9.856,1.191],.166,.196,.142,rot(-s*22,2))
            self.tip(15,15,[s*.134,9.939,1.270],.156,.065,.048,rot(s*9,2))
            self.box(15,5,[s*.134,9.933,1.299],[.094,.044,.024],rot(s*8,2))
            self.box(15,19,[s*.118,9.932,1.316],[.051,.047,.021])
            self.path(15,9,[(s*.027,9.978),(s*.123,10.034),(s*.191,10.033),(s*.241,10.012)],.053,.077,1.262)
            self.path(15,10,[(s*.061,9.88),(s*.131,9.84),(s*.207,9.855),(s*.259,9.925)],.059,.069,1.255)
            self.path(15,12,[(s*.048,10.115),(s*.207,10.213),(s*.352,10.13),(s*.445,9.992),
                            (s*.366,9.845),(s*.303,9.916)],.072,.143,1.072)
            self.path(15,9,[(s*.308,9.973),(s*.297,9.836),(s*.188,9.716),(s*.093,9.642)],.065,.087,1.15)
            self.tip(15,15,[s*.054,9.815,1.337],.047,.026,.034)
            self.straight(15,12,[s*.116,9.677,1.211],[s*.179,9.458,1.18],.113,.113)
            self.straight(15,9,[s*.179,9.458,1.18],[s*.269,9.228,1.25],.076,.086)
            self.straight(15,10,[s*.133,9.656,1.267],[s*.176,9.453,1.23],.033,.044)
        self.tip(15,8,[0,9.883,1.296],.077,.116,.083)
        self.tip(15,10,[0,9.846,1.319],.142,.064,.048)
        self.path(15,16,[(-.118,9.744),(0,9.767),(.116,9.744)],.028,.037,1.293)
        self.tip(15,10,[0,9.704,1.275],.142,.05,.064)
        self.tip(15,9,[0,9.482,1.205],.125,.305,.136)
        self.spot('盖面'+str((1,2,4,3)[k]),[0,9.861,1.353],15)
    def cover(self):
        self.spin(0)
        self.spindle(14,[(8.975,1.26,9),(9.137,1.122,8),(9.32,.908,8),(9.602,.813,9),
                       (9.65,.903,12),(9.706,.953,8),(9.767,.988,15)],18,.232)
        self.ridge(14,10,9.112,1.192,.052,.119)
        self.ridge(14,10,9.64,.933,.052,.118)
        for i in range(4):
            self.spin(i*T/4)
            self.rosette(14,[0,9.30,.949],.179,6,m=12,ct=8,shift=pi/6)
            for s in pair:
                self.path(14,12,[(s*.34,9.128),(s*.581,9.162),(s*.725,9.292),
                                (s*.695,9.385),(s*.576,9.366),(s*.555,9.291)],.055,.139,.96)
                self.path(14,8,[(s*.654,9.224),(s*.747,9.021),(s*.865,8.914),
                               (s*.986,8.92),(s*1.095,8.991)],.110,.131,1.03)
                for j in range(3):
                    self.path(14,[9,12],[(s*.67,9.177-j*.055),(s*.612,9.09-j*.085),
                         (s*.438,9.011-j*.101),(s*.334,9.001-j*.102)],.062,.103,1.067+j*.08)
        self.spin(0)
        self.spindle(16,[(9.753,.979,8),(9.828,1.071,9),(9.899,1.088,10),(10.005,1.,8),
                        (10.192,.799,8),(10.405,.535,9),(10.56,.312,8),(10.623,.24,12)],18,.221)
        for j in range(18):
            self.spin(j*T/18)
            self.straight(16,12,[0,10.52,.372],[0,10.159,.864],.049,.086)
            self.straight(16,12,[0,10.159,.864],[0,9.992,1.03],.054,.086)
            for s in pair:
                self.straight(16,10,[0,10.019,.99],[s*.118,9.989,1.048],.067,.066)
                self.straight(16,10,[s*.118,9.989,1.048],[s*.183,9.87,1.084],.067,.07)
            self.tip(16,8,[0,9.931,1.065],.137,.083,.104,rot(32,2))
            if j%3==0:self.tip(16,12,[0,10.213,.834],.147,.110,.118,rot(-43))
        self.spin(0)
        self.spindle(17,[(10.534,.277,15),(10.623,.314,9),(10.696,.186,12),(10.784,.164,10),
                       (10.856,.292,9),(10.911,.295,12)],12,.111)
        for j in range(6):
            self.spin(j*T/6)
            self.scroll2(17,[0,10.752],.127,4.2,1,.047,.102,.233,8,8)
        self.spin(0)
        self.spindle(17,[(10.851,.168,8),(10.97,.324,8),(11.10,.375,8),(11.244,.361,8),
                         (11.363,.297,8),(11.461,.187,8),(11.496,.094,8)],16,.122)
        self.bowl(17,8,[0,11.465,0],.214,.07,n=8)
        self.spot('球钮中',[0,11.166,.371],17)
        self.spot('球钮顶',[0,11.5,0],17)
        for i in range(4):self.head(i)
    def run(self,i):
        self.station(i);self.plinth();self.platter();self.legs();self.belly()
        for k in range(5):self.face(k);self.tie(k)
        self.cover()
    def serialize(self):
        b,g,m,c,s,R=[np.array(r)for r in zip(*self.rows)]
        assert np.max(abs(np.linalg.det(R)-1))<1e-6 and np.max(abs(R@R.transpose(0,2,1)-I))<1e-6
        p=c-np.einsum('ijk,ik->ij',R,s)*.5
        q=Rotation.from_matrix(R).as_quat()
        q=np.where(q[:,3:]<0,-q,q)
        rows=[[int(t),int(j),int(k),tidy(r),tidy(w),tidy(x)]for t,j,k,r,w,x in zip(b,g,m,p,s,q)]
        out=dict(rows=rows,anchors=anchors,colors=palette,groups=groups,names=labels,features=self.keys,
                 marks=self.marks,profiles=self.shells,ranges=ranges,dimensions=dimensions,bounds=[4181,65,677,4228,86,690])
        return json.loads(json.dumps(out,ensure_ascii=False))
def assemble():
    check();u=Urn()
    for i in range(2):u.run(i)
    return u.serialize()
def measure(g):
    lines=[]
    for j,(i,layer,m,p,s,q)in enumerate(g['rows']):
        corners=ship.corner(p,s,q)
        lines.append(' '.join([str(ident(j)),'minecraft:'+palette[m][0],*[str(z)for z in g['anchors'][i]],'0',*(f'{t:.8f}'for t in corners.ravel())]))
    return '\n'.join(lines)+'\n'
def main():
    check();tab.mkdir(exist_ok=True,parents=True);work.mkdir(exist_ok=True,parents=True);g=assemble()
    save(model,g)
    proofile.write_text(measure(g),'ascii',newline='\n')
    print('PASS urn',len(g['rows']),Counter(r[0]for r in g['rows']),Counter(r[1]for r in g['rows']),len(g['features']))
if __name__=='__main__':main()
