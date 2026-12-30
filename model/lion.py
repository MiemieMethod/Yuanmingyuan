"""南向铜狮，旧照的狮体轮廓、项铃与两边座毯。用连续坐标，每米两格。
东狮右爪按球，西狮左爪抚幼狮。举爪向中路。东西位置和背面纹样为推拟。
"""
from pathlib import Path
from math import sin,cos,pi,atan2,radians,sqrt
from scipy.spatial.transform import Rotation
import numpy as np,json,uuid,sys,hashlib
from collections import Counter
from lionbase import *
import shipdetail as ship
palette=[
 ['gray_terracotta','463932'],['black_terracotta','2b1c17'],['brown_terracotta','583a2b'],
 ['polished_blackstone','393138'],['netherite_block','494346'],['waxed_exposed_copper','977563'],
 ['polished_basalt','514d50'],['deepslate_tiles','302a2c'],['black_concrete','161419'],
 ['gray_concrete','383941'],['dark_prismarine','294c42'],['waxed_weathered_copper','638878'],
 ['stripped_dark_oak_log','614a30'],['gilded_blackstone','564335'],['waxed_exposed_cut_copper','99745b'],
 ['polished_deepslate','514d50'],['light_gray_terracotta','80685d'],['raw_gold_block','c18c3b'],
 ['mud_bricks','896249'],['soul_soil','4a392d'],['brown_concrete','623d2b'],
 ['polished_blackstone_bricks','322c31'],['reinforced_deepslate','494a47'],['blackstone','322b32']]
groups=['下枭与云水','铜座边梃','绦环与面心','毯角与流苏','腰身与肩','后胯与尾','足趾与肘','胸带与铃','鬃列','耳与颅顶','眉眼','口鼻与牙','绣球','幼狮']
ns='ymy_lion47'
def ident(i):return uuid.uuid5(uuid.NAMESPACE_URL,'ymy:lion:47:'+str(i))
def tidy(a):return [round(float(x),8)for x in a]
W,D,L=3.,3.90,1.25
WT,DT=2.49,3.414
anchors=[[1312.5,71.,2689.5],[1280.5,71.,2689.5]]
X,Y,Z=np.eye(3)
def mat(t=(0,0,0)):
    if np.shape(t)==(3,3):return t
    return Rotation.from_euler('xyz',t,degrees=True).as_matrix()
def unit(a):
    a=np.array(a,dtype='d')
    return a/np.linalg.norm(a)
def frame(axis,normal=Z):
    b=unit(axis)
    if abs(np.dot(b,normal))>.94:normal=X if abs(np.dot(b,X))<.94 else Y
    a=unit(np.cross(b,normal))
    return np.column_stack((a,b,np.cross(a,b)))
def world(g):
    return [np.array(a)for a in g['anchors']]
class Figure:
    def __init__(self,b,out):
        self.b=b;self.out=out
        self.mirror=np.diag([1-2*b,1.,1.])
        self.y=0.;self.keys={}
    def mark(self,k,p):
        self.keys[k]=tidy(self.mirror@np.array(p)+self.y*Y)
    def block(self,g,c,p,d,r=(0,0,0)):
        assert min(d)>.001
        M=self.mirror;B=M@mat(r)@M
        half=np.array(d)*.5
        center=M@np.asarray(p)+self.y*Y
        # 依据侧投影单独调整铜像各组的向前距离，保留足趾、尾梢和冠高三处边界。
        if g==8:
            if center[2]<0:center[2]+=-.131*center[2]
            if center[1]<4.897:center[2]+=.087*min(1.,max(-.199,(center[1]-3.27)*1.989))
            if center[1]>4.709 and p[2]<.44 and abs(p[0])>.177:center[2]+=.082
            if center[1]>4.891 and p[2]<.25:center[0]*=.794
        if g==9:
            if center[2]<0:center[2]+=-.095*center[2]
            if center[1]>4.388 and center[2]>.69:center[2]-=.067
            if 4.29<center[1]<4.42 and center[2]>.725:center[2]+=.049
            if center[1]<3.78 and center[2]>.34:center[2]-=.057
        if g==10:
            center[2]-=.153
            center[1]+=.007
        if g==11:
            center[2]-=.194 if center[1]<3.74 else .113
            if center[1]<3.619 and center[2]>.396:center[2]-=.026
            center[1]+=.018 if center[1]<3.64 else .022
        if g==4 and center[2]<-.16:center[2]+=.087
        if g==5 and center[2]<-.43 and center[1]>1.67:center[2]+=.148 if center[1]>1.8 else .053
        if g==5 and center[2]<-1.1 and p[0]<-.55:
            center[0]*=.788
            center[2]-=.06703661
        if g==6 and p[0]>0 and center[2]>.6:
            center[0]*=.836
            if center[1]>1.583:center[2]-=.032
        if g==4 and center[2]>.49:center[2]-=.054
        # 髋下、趾尖、球纹收在足底触面，毯结不凌出座面。
        ext=np.abs(B[1])@half
        if g>=4 and center[1]-ext<L:center[1]=L+ext
        if g==3 and center[1]+ext>L:center[1]=L-ext
        pos=center-B@half
        self.out.append([self.b,g,c,tidy(pos),tidy(d),tidy(Rotation.from_matrix(B).as_quat())])
    def rod(self,g,c,p,q,w,h=None,plus=.005,n=Z):
        a,b=np.array(p),np.array(q)
        m=frame(b-a,n);length=np.linalg.norm(b-a)
        self.block(g,c,(a+b)*.5,[w,length+plus,h or w],m)
    def wire(self,g,c,pts,w,h=None,n=Z,plus=.27):
        for i,(a,b)in enumerate(zip(pts,pts[1:])):
            wd=w if np.isscalar(w)else w[i]
            self.rod(g,c if np.isscalar(c)else c[i%len(c)],a,b,wd,h,plus*wd,n)
    def orb(self,g,c,p,d,r,layers):
        # 先取最不等长的轴切片。横断面沿四条直径交叉排材，接近椭圆。
        D=np.asarray(d,dtype='d')
        Q=mat(r)
        j=min(range(3),key=lambda j:abs(np.log(D[(j+2)%3]/D[(j+1)%3])))
        order=[(j-1)%3,j,(j+1)%3];D=D[order];Q=Q[:,order]
        u,h,v=D*.5
        m=max(layers+2,round(7+2*h))
        if m%2==0:m+=1
        for k in range(m):
            y=2*(k+.5)/m-1
            a=np.sqrt(1-.986*y*y)
            H=2*h/m
            C=np.array(p)+Q[:,1]*(y*h)
            for q in range(4):
                ang=q*pi/4
                co,si=cos(ang),sin(ang)
                normal=unit([co/u,0,si/v]);tang=np.array([-normal[2],0,normal[0]])
                m0=1./np.hypot(normal[0]/u,normal[2]/v)
                m1=1./np.hypot(tang[0]/u,tang[2]/v)
                # 取中心弦与端部斜切线。交叉面保留微小高差。
                f=.992 if q%2==0 else .975
                x=a*m0*f;z=a*m1*(.496 if q%2 else .46)
                blockMat=Q@np.column_stack((normal,Y,tang))
                self.block(g,c,C,[2*x,H+.0003+.0003*q,2*z],blockMat)
    def egg(self,g,c,p,d,r=(0,0,0),layers=5,rim=True):
        if (g in (4,5,6,8,9,10,11,12,13)and max(d)>.36 and (layers>=5 or g in (5,6,9,12,13)))and not(g==6 and max(d)<.44):
            return self.orb(g,c if np.isscalar(c)else c[1],p,d,r,layers)
        # 分层水平弧面，每个高度再收前后两棱。层界略相交，避免透光。
        Q=mat(r);p=np.array(p);D=np.array(d)
        for j in range(layers):
            t=(j+.5)/layers-.5
            f=np.sqrt(1.-(1.88*t)**2)
            h=D[1]/layers
            color=c if np.isscalar(c)else c[j%len(c)]
            k=p+Q@np.array([0,D[1]*t,0])
            if rim:
                self.block(g,color,k,[D[0]*f*.954,h+.0008,D[2]*f*.606],Q)
                self.block(g,color,k,[D[0]*f*.707,h+.0003,D[2]*f*.925],Q)
                if layers>=7:self.block(g,color,k,[D[0]*f*.427,h+.0004,D[2]*f*.992],Q)
            else:self.block(g,color,k,[D[0]*f,h+.0005,D[2]*f],Q)
    def disc(self,g,c,p,normal,d,depth,sides=8,phase=0):
        B=frame(normal);p=np.array(p)
        for i in range(sides//2):
            a=phase+i*360/sides
            self.block(g,c,p,[d*cos(pi/sides),depth+i*.00049,d*sin(pi/sides)],B@mat([0,a,0]))
    def ring(self,g,c,p,A,B,r,t,depth=None,N=12,phase=0):
        p=np.array(p);A=unit(A);B=unit(B);n=unit(np.cross(A,B));u,v=r if not np.isscalar(r)else(r,r)
        arc=[p+u*cos(a*2*pi/N+phase)*A+v*sin(a*2*pi/N+phase)*B for a in range(N+1)]
        self.wire(g,c,arc,t,depth,n,plus=.33)
    def footing(self):
        # 旧照可见西、南两面。北面与东面按同一模数补足。
        b=self.block
        b(0,1,(0,.074,0),(W,.148,D))
        b(0,4,(0,.166,0),(W-.024,.052,D-.024))
        b(0,0,(0,.25,0),(2.85,.14,3.76))
        b(0,2,(0,.339,0),(2.69,.059,3.6))
        b(0,1,(0,.417,0),(2.567,.099,3.49))
        b(1,0,(0,.793,0),(2.331,.756,3.244))
        b(1,1,(0,1.176,0),(WT,.148,DT))
        b(1,2,(0,1.223,0),(WT+.018,.029,DT+.017))
        for j in range(4):
            Q=mat((0,90*j,0));side=j%2
            U,V=(DT/2,WT/2)if side else(WT/2,DT/2)
            A=Q[:,0];B=Q[:,2]
            scale=U-.055
            def P(x,y,z=0):return A*x+Y*y+B*(V+z)
            def board(g,c,x,y,z,w,h,a):b(g,c,P(x,y,z),[w,h,a],Q)
            for y,z,w,h,a,c in [(.217,.138,.188,.074,.111,4),(.275,.096,.156,.079,.093,0),(.341,.074,.117,.074,.097,2),(.419,.034,.056,.082,.086,4),
                       (.477,-.004,-.004,.048,.105,2),(1.095,-.004,-.008,.071,.108,2),(1.181,.003,.003,.09,.061,0)]:
                board(0 if y<.46 else 1,c,0,y,z,2*(U+w),h,a)
            # 腰部面心内收。上下框、四角立柱、胡桃形回纹。
            board(2,7,0,.784,-.074,2*U-.46,.523,.069)
            for y in (.531,1.047):
                board(2,12,0,y,-.028,2*U-.35,.062,.056)
            for sideSign in (-1,1):
                u=sideSign*(U-.143)
                board(1,0,u,.78,-.025,.264,.684,.098)
                board(1,1,u,.787,.028,.185,.519,.023)
                for dy in (-.177,0,.177):b(1,2,P(u,.785+dy,.041),[.128,.128,.024],Q@mat((0,0,45)))
                for dx in (-.118,.118):
                    board(1,4,u+dx,.783,.032,.023,.635,.024)
                # 长侧两道卷云；正背面各一段，额边外撇。
                a=U-.30;span=a-.31
                board(2,0,sideSign*(.31+span/2),.76,-.031,span,.28,.051)
                pts=[P(sideSign*(.305+t*span),.785+.067*sin(t*3*pi),.009)for t in np.linspace(0,1,8)]
                self.wire(2,[2,12,2,4],pts,.037,.033,B)
                for t in [.13,.46,.805]:
                    self.disc(2,4,P(sideSign*(.31+t*span),.939,-.014),B,.082,.063,6)
            # 底沿卷云，照相中为明暗相间的窄线。
            count=4 if side else 3
            v=V+.192 if side else V+.186
            for a in range(count):
                x=(a-(count-1)/2)*2*(U+.17)/count
                pts=[A*(x+dx)+Y*y+B*(V+.156+(.016 if side else 0)) for dx,y in [(-.25,.228),(-.174,.305),(-.081,.30),(-.04,.225),(.035,.216),(.138,.308),(.211,.289),(.237,.232),(.147,.222)]]
                self.wire(0,[2,4,2,12],pts,.046,.092,B)
            # 三角垂毯，主体后贴，双沿翻边。背面的纹样为推拟。
            size=.617 if side else .43
            if j==3:size=.64
            for k in range(12):
                t=(k+.5)/12
                w=2*size*(1-t*.967)
                board(3,2 if k<9 else 0,0,1.219-.735*t,.072+.017*t,w,.063,.092)
            for sg in [-1,1]:
                self.rod(3,4,P(sg*size,1.244,.105),P(0,.465,.12),.072,.067,.009,B)
                self.rod(3,12,P(sg*size*.802,1.236,.13),P(0,.623,.145),.042,.041,.007,B)
                self.rod(3,1,P(sg*size*.563,1.242,.127),P(0,.863,.126),.047,.038,.006,B)
                for k in range(3):
                    b(3,12,P(sg*(.187+.107*k),1.128+.031*k,.137),[.081,.072,.043],Q@mat([0,0,31*sg]))
            b(3,4,P(0,1.067,.132),[.182,.184,.031],Q@mat((0,0,45)))
            self.disc(3,5,P(0,1.064,.154),B,.117,.027)
            self.disc(3,1,P(0,1.065,.166),B,.043,.026,6)
            self.mark(['southTip','eastTip','northTip','westTip'][j],P(0,.465,.12))
            for h in (-1,1):
                board(3,0,h*size*.803,1.203,.073,.212,.119,.142)
                board(3,4,h*size*.789,1.227,.142,.216,.06,.046)
    def body(self):
        self.y=L
        b=self.block;eg=self.egg;rod=self.rod
        eg(4,0,(0,1.19,-.41),(1.546,1.76,2.105),[-22,0,0],8)
        eg(4,0,(0,1.478,.323),(1.91,1.58,1.601),[9,0,0],7)
        eg(4,[1,1,0,0,0],(0,.639,-.581),(1.648,1.265,1.46),[8,0,0],5)
        eg(4,0,(0,1.93,.124),(1.4,1.32,1.406),[-13,0,0],6)
        # 肩胛往下收，后膝弯起，跗收回到身下。
        for t in (-1,1):
            eg(4,[1,0,0,2,0,0],(.6626432*t,1.43,.17),(.783,1.173,1.24),[9,0,12*t],6)
            eg(4,[1,0,0,2,0,0],(.31*t,1.465,.721),(.857,.714,.742),[17,0,7*t],5)
            eg(5,[1,0,0,0,2,0],(.587*t,.612,-.831),(.842,1.006,1.098),[32,0,-6*t],11)
            eg(5,0,(.739*t,.75,-.671),(.622,.682,.688),[31,0,-5*t],4)
            eg(5,1,(.604*t,.313,-.93),(.662,.558,.904),[12,0,-10*t],4)
            eg(5,0,(.72*t,.219,-.677),(.471,.353,1.12),[6,0,2*t],4)
            # 腰部垂弧及毛纹。
            for j in range(3):
                a=[(.668*t,1.898-.028*j,-.641+.208*j),(.855*t,1.667-.027*j,-.491+.193*j),
                   ((.868+.047*j)*t,1.34,-.419+.196*j),((.768+.092*j)*t,1.053,-.288+.193*j)]
                self.wire(4,2 if j==2 else 0,a,[.071,.079,.045],.066)
            self.wire(5,2,[(.859*t,.516,-1.318),(1.009*t,.711,-1.069),(1.017*t,.81,-.824),(.952*t,.914,-.668)],[.068,.083,.05],.066)
            self.foot([.72*t,0,-.269],.784,4)
        # 尾从臀后向右下折，再沿石座上方回来。背面未见全形。
        self.wire(5,[1,0],[(.19,.94,-1.179),(.1,.812,-1.431),(-.218,.63,-1.461),(-.54,.596,-1.403),(-.783,.47,-1.282)], [.22,.205,.205,.171],.206)
        eg(5,[1,0,2,0],(-.705,.36,-1.283),(.381,.573,.373),[18,0,21],5)
        for i in range(3):
            self.wire(5,2,[(-.721-.053*i,.524,-1.379),(-.804-.046*i,.347,-1.401+.079*i),(-.795-.034*i,.203,-1.278+.062*i)],.038,.051)
        # 转入尾尖的一段，贴着后胯再下卷。
        self.wire(5,[0,2,0,2],[(-.47,.899,-1.339),(-.652,.799,-1.356),(-.816,.705,-1.382),(-.882,.644,-1.414),(-.841,.537,-1.355),(-.792,.413,-1.327)],[.143,.16,.156,.127,.087],.173)
        self.mark('tail',[-.593,.473,-1.5])
        # 落地左前足、抬起的右前足。手爪使用同一坐标系，再沿中轴镜像。
        eg(6,0,(.594,.801,.75),(.461,1.22,.54),[-18,0,1],6)
        eg(6,0,(.602,.479,.939),(.406,.724,.416),[-12,0,-6],4)
        eg(6,2,(.592,.914,.863),(.283,.668,.182),[-23,0,-2],4)
        self.foot([.532,0,1.22297214],1.,5)
        self.mark('forward',[.445,.125,1.393])
        # 按球一肢的肘后留弧形凹口。
        eg(6,0,(-.764,1.026,.509),(.504,1.063,.557),[-56,-12,-9],6)
        eg(6,0,(-.652,.768,.878),(.52,.675,.437),[-68,-8,0],5)
        self.wire(6,2,[(-.968,1.183,.34),(-.982,1.014,.647),(-.907,.819,.81),(-.846,.762,.965)],[.065,.066,.054],.084)
        self.wire(6,[0,2,0],[(-.976,1.182,.071),(-1.014,.94,.238),(-.95,.815,.411),(-.83,.709,.605),(-.733,.667,.774)],[.154,.152,.126,.059],.102)
        for k in range(3):
            self.disc(6,2,[-1.06+.06*k,1.091-.126*k,.152+.124*k],[-1,0,.12],.096-.014*k,.042)
        self.mark('elbow',[-.84,1.104,.279])
        self.mark('raised',[-.62,.716,1.16])
        eg(6,0,(-.625,.718,1.094),(.674,.322,.615),[-5,-4,0],4)
        for j in range(5):
            x=-.629+.143*(j-2)
            z=1.336-.028*(j-2)**2
            y=.721-.018*abs(j-2)
            eg(6,[1,0,2],(x,y,z),(.183,.237,.227),[-21,0,0],3)
            b(6,4,(x,y-.075,z+.069),(.115,.136,.083),[-28,0,-8+4*j])
            b(6,12,(x,y-.153,z+.103),(.071,.067,.037),[-10,0,-8+4*j])
        # 双层颈带、正中衔环与垂铃。
        self.collar()
        if not self.b:self.ball()
        else:self.cub()
    def foot(self,p,scale,n):
        g=6;x,y,z=p;eg=self.egg;s=scale
        def a(w,h,d):return [x+w*s,y+h*s,z+d*s]
        eg(g,1,a(0,.122,-.054),[s*.736,s*.23,s*.591],layers=3)
        eg(g,0,a(0,.213,-.072),[s*.641,s*.246,s*.563],[6,0,0],4)
        for j in range(n):
            t=j-(n-1)*.5
            z0=.179-.020*t*t;u=.151*t
            eg(g,[1,0,2],a(u,.119,z0),[s*.19,s*.232,s*.264],[7,t*4,0],3)
            self.block(g,4,a(u+.005*t,.096,z0+.121),[s*.1,s*.126,s*.137],[19,t*5,0])
            self.block(g,12,a(u+.008*t,.061,z0+.16),[s*.068,s*.079,s*.095],[-5,t*5,0])
    def collar(self):
        # 从颈后高处落至胸中，带上有交替的金属牌与花。
        def at(t):
            return np.array([.946*sin(t),1.951-.41*cos(t)+.053*sin(t)**2,.256+.792*cos(t)+.035*cos(t)**5])
        N=20
        for i in range(N):
            a,c,d=[2*pi*j/N for j in (i-.5,i,i+.5)]
            A=at(a);B=at(c);C=at(d);n=unit([sin(c),.19,cos(c)])
            h=unit(C-A);u=unit(np.cross(n,h));n=unit(np.cross(h,u));Q=np.column_stack((h,u,n))
            self.block(7,1,(A+C)*.5,[np.linalg.norm(C-A)+.015,.229,.084],Q)
            for sign in (-1,1):
                self.rod(7,12,A+.105*Y*sign+.036*n,C+.105*Y*sign+.036*n,.031,.066,plus=.014,n=n)
            if i%2==0:
                self.disc(7,2,B+n*.058,n,.192,.065)
                self.disc(7,5,B+n*.092,n,.097,.04,6)
            else:self.block(7,2,B+n*.047,[.103,.103,.048],Q@mat((0,0,45)))
        self.ring(7,4,[0,1.441,1.098],X,Y,(.067,.1),.043,.058,10)
        self.disc(7,2,[0,1.362,1.117],Y,.207,.098)
        for i,(y,w,h,c)in enumerate([(1.314,.253,.074,4),(1.241,.309,.114,0),(1.19,.323,.019,12),(1.147,.306,.082,0),(1.09,.27,.053,1),(1.063,.176,.053,1)]):
            self.disc(7,c,[0,y,1.15],Y,w,h,10)
        self.mark('bell',[0,1.188,1.15])
        for j in (-1,1):
            self.disc(7,4,[.918*j,1.694,.426],[j,0,.15],.21,.138,8)
            self.disc(7,12,[.964*j,1.69,.44],[j,0,.15],.136,.094,8)
    def ball(self):
        o=np.array([-.61,.338,1.17]);eg=self.egg
        self.mark('ball',o)
        eg(12,[1,0,0,0,2,0,0],o,(.708,.676,.702),layers=7)
        for i in range(4):
            a=i*pi/4
            self.ring(12,[4,2],o,[cos(a),0,sin(a)],Y,.331,.04,.054,14,.09)
        for t in (-.162,.162):self.ring(12,12,o+t*Y,X,Z,.305,.043,.052,12)
        for i in range(8):
            a=(i+.5)*pi/4;n=np.array([sin(a),0,cos(a)])
            self.disc(12,2,o+n*.334,n,.152,.05,6)
            self.disc(12,4,o+n*.359,n,.088,.034,6)
        self.wire(12,1,[( -.76,.332,1.262),(-.945,.307,1.287),(-1.005,.125,1.391),(-.827,.071,1.461)],[.095,.089,.08],.086)
    def cub(self):
        eg=self.egg
        # 幼狮仰卧，四足向上攀，脸朝母兽爪心。
        self.mark('cub',[-.62,.356,1.292])
        eg(13,0,(-.602,.175,1.003),(.504,.33,.687),[-14,0,-9],4)
        eg(13,2,(-.618,.329,1.273),(.579,.487,.467),[-14,0,-6],5)
        eg(13,0,(-.612,.361,1.437),(.423,.239,.215),[-26,0,-6],3)
        self.block(13,1,(-.621,.4,1.536),(.148,.071,.073),[-21,0,-4])
        self.wire(13,1,[(-.44,.145,.901),(-.327,.309,.84),(-.426,.405,.819)],.086,.098)
        for j in (-1,1):
            eg(13,0,(-.61+j*.223,.44,1.256),(.195,.183,.167),layers=3)
            self.disc(13,4,(-.614+j*.144,.42,1.454),[0,.24,1],.089,.046,8)
            self.disc(13,8,(-.617+j*.148,.422,1.482),[0,.24,1],.042,.02,6)
            self.wire(13,[0,2],[(-.62+j*.135,.154,1.103),(-.62+j*.318,.203,1.149),(-.62+j*.343,.45,1.182),(-.62+j*.322,.567,1.139)],[.125,.104,.136],.148)
            eg(13,2,(-.62+j*.27,.153,1.32),(.152,.204,.256),[11,0,-j*9],3)
            for k in range(3):
                self.block(13,4,(-.62+j*.252+.031*(k-1),.139,1.452),(.026,.068,.048))
        for i in range(9):
            a=pi*i/8
            eg(13,0,(-.62+.233*cos(a),.293+.224*sin(a),1.289),(.143,.139,.195),layers=3,rim=False)
    def head(self):
        self.y=L
        eg=self.egg;b=self.block
        # 头部前伸，上额宽而圆。双眉从鼻根斜提，压在眼眶之上。
        eg(9,0,(0,3.038,.362),(1.526,1.538,1.364),[9,0,0],8)
        eg(9,0,(0,3.182,.719),(1.388,1.106,.838),[-13,0,0],7)
        eg(9,[0,0,2,0,0],(0,2.348,.144),(1.37,1.068,1.016),[-14,0,0],6)
        eg(9,0,(0,3.488,.78),(.944,.387,.514),[18,0,0],5)
        eg(9,0,(0,3.242,.852),(1.174,.568,.583),[17,0,0],5)
        # 鬃卷向后排布，颏角下有两个向天的弯钩。
        for side in (-1,1):
            eg(9,0,(side*.51,2.636,.542),(.47,.986,.608),[18,-6*side,-9*side],6)
            eg(9,0,(side*.557,2.31,.513),(.424,.503,.47),[23,0,0],4)
            # 外耳微挑，内缘凹入。耳位在首排卷之前。
            eg(9,0,(side*.735,3.138,.497),(.296,.511,.361),[27,0,-19*side],5)
            n=unit([.69*side,.184,.8]);u=unit([side*.81,0,-.69])
            p=[side*.776,3.156,.564]
            self.disc(9,1,p,n,.279,.172,8)
            self.ring(9,[4,2,0],np.array(p)+n*.063,u,Y,(.13,.187),.054,.092,9,.128)
            self.wire(9,2,[(.698*side,3.008,.681),(.795*side,3.128,.631),(.851*side,3.212,.604)],[.074,.046],.067)
            self.mark('ear'+str(side),[side*.796,3.169,.574])
            # 深眶、内收的短弧眼睑。
            p=np.array([side*.374,2.82,.985]);n=unit([side*.36,0,1])
            eg(10,1,p,(.533,.358,.367),[4,15*side,7*side],4)
            eg(10,4,p+n*.107,(.356,.217,.251),[5,12*side,10*side],4)
            self.disc(10,8,p+n*.217,n,.127,.049,10)
            self.disc(10,6,p+n*.247-.019*side*X+.024*Y,n,.043,.017,6)
            self.mark('eye'+str(side),p+n*.239-.153*Z+.007*Y)
            self.wire(10,2,[(.124*side,2.839,1.207),(.235*side,2.775,1.232),(.389*side,2.751,1.19),(.541*side,2.817,1.029),(.566*side,2.854,.964)], [.042,.045,.041,.036],.062)
            # 眉际云纹，眉尾绕至额角，收回眼下髭吻。
            eg(10,[1,0,2,0,0],(side*.322,3.074,1.028),(.753,.399,.501),[10,side*11,side*14],6)
            self.wire(10,[0,2,0,0],[(.035*side,3.002,1.198),(.221*side,2.968,1.271),(.442*side,3.044,1.256),(.552*side,3.117,1.102),(.622*side,3.238,.875),(.621*side,3.323,.671)],[.096,.117,.126,.117,.061],.115)
            self.wire(10,2,[(.141*side,3.199,1.156),(.255*side,3.301,1.096),(.462*side,3.303,1.024),(.516*side,3.214,1.076)],[.055,.061,.053])
            self.wire(11,[0,2],[(.374*side,2.588,1.197),(.56*side,2.602,1.061),(.59*side,2.687,.846),(.63*side,2.813,.78),(.579*side,2.929,.785)],[.087,.11,.113,.091],.114)
        self.mouth()
        self.hair()
    def mouth(self):
        eg=self.egg;b=self.block
        eg(11,0,(0,2.769,1.036),(.468,.466,.35),[32,0,0],5)
        # 敞口。在嘴角立短壁，舌面只到下唇后。
        eg(11,8,(0,2.392,.818),(.846,.46,.492),[6,0,0],5)
        eg(11,1,(0,2.171,.806),(.932,.331,.724),[17,0,0],5)
        eg(11,0,(0,2.113,.767),(.735,.312,.695),[-3,0,0],5)
        eg(11,2,(0,2.238,.986),(.563,.091,.431),[2,0,0],5)
        eg(11,1,(0,2.199,1.125),(.756,.117,.269),layers=4)
        eg(11,0,(0,2.648,1.15),(.819,.317,.382),[-4,0,0],5)
        for t in [-1,1]:
            eg(11,0,(t*.298,2.638,1.154),(.465,.343,.434),[15,18*t,t*11],5)
            self.wire(11,[2,0,2],[(.017*t,2.53,1.37),(.179*t,2.543,1.398),(.318*t,2.588,1.352),(.466*t,2.574,1.177),(.54*t,2.585,.916),(.548*t,2.562,.753)],[.065,.064,.066,.082,.096],.073)
            self.wire(11,[0,2,0],[(0,2.184,1.245),(.229*t,2.193,1.225),(.386*t,2.222,1.132),(.473*t,2.296,.94),(.529*t,2.391,.79),(.536*t,2.482,.727)],[.062,.071,.085,.091,.098],.082)
            # 牙面取铸件高光。未见镶白牙的证据。
            for j in range(3):
                b(11,4 if j!=2 else 12,[t*(.313-.006*j),2.575-j*.042,1.21-.017*j],[.105-j*.026,.068,.101-.015*j],[8,0,2*t])
                b(11,4,[t*(.29-.006*j),2.246+j*.037,1.153+.004*j],[.083-j*.021,.055,.08-j*.015],[-4,0,t*2])
            for k in range(2):
                b(11,4,[t*(.047+.095*k),2.515,1.316],[.086,.066,.086])
            eg(11,0,(.146*t,2.659,1.306),(.288,.15,.218),[12,0,14*t],4)
            self.disc(11,8,(.139*t,2.662,1.399),[t*.42,.067,1],.091,.038,8)
            self.wire(11,2,[(.067*t,2.569,1.371),(.157*t,2.583,1.402),(.305*t,2.627,1.345),(.394*t,2.634,1.29)],[.034,.047,.041],.036)
            for j in range(3):
                self.wire(11,0,[(.195*t,2.089,.872-j*.115),(.202*t,1.974,.904-j*.115),(.17*t,1.923,.851-j*.115)],[.096,.058],.107)
        eg(11,1,[0,2.633,1.311],[.297,.156,.243],[10,0,0],4)
        self.mark('nose',[0,2.651,1.282]);self.mark('chin',[0,2.133,.887])
    def spiral(self,p,n,r,phase,small=False):
        n=unit(n);p=np.asarray(p);Q=frame(n)
        u,v=Q[:,0],Q[:,2]
        # 鬃根与外圈逐渐收束为旋心。
        self.disc(8,0,p-r*.28*n,n,2.14*r,r*1.71,6)
        count=7 if small else 9
        q=[]
        for i in range(count+1):
            a=i/count;ang=phase+2.36*pi*a
            q.append(p+r*((1.-.848*a)*(cos(ang)*u+sin(ang)*v)+(.312+.505*a)*n))
        self.wire(8,[0,2,0,0,2,0,4,2,0],q,r*.439,r*.7,n,.345)
    def hair(self):
        eg=self.egg;b=self.block
        # 后脑向外、向下展宽。侧后方各六道鬃列，鬃根彼此衔入。
        eg(8,1,(0,2.842,-.036),(1.56,1.765,1.193),[6,0,0],7)
        eg(8,0,(0,2.335,-.085),(1.67,1.08,1.189),[12,0,0],6)
        for j,(y,rx,rz,cz,r,num) in enumerate([(2.128,.769,.633,.061,.148,10),(2.421,.779,.646,.071,.153,10),
                   (2.712,.792,.66,.075,.158,10),(3.014,.761,.606,.094,.152,9),(3.302,.709,.578,.16,.146,9),(3.558,.556,.547,.246,.136,8)]):
            a=1.998 if j<3 else (1.73 if j==3 else 1.899 if j==4 else 2.524)
            for k,t in enumerate(np.linspace(-a,a,num)):
                x=rx*sin(t);z=cz-rz*cos(t)
                lift=[-.12,-.02,.024,.113,.311,.595][j]
                n=unit([sin(t),lift,-cos(t)])
                h=y+.041*cos(2*t)+.029*cos(t)*(-1 if j==0 else 1)
                self.spiral([x,h,z],n,r,(j%2)*.35+k*.54,j<1 or abs(t)<1.)
        eg(9,0,(0,3.584,.29),(.977,.454,.94),[7,0,0],6)
        for k in range(7):
            t=k*2*pi/7
            self.spiral([.357*cos(t),3.701+.027*cos(t),.307+.313*sin(t)],[.57*cos(t),1.,.61*sin(t)],.137,t+.31)
        self.spiral([0,3.77093469,.279],Y,.127,1.11)
        self.mark('crown',[0,3.92,.28])
def fingerprint(rows):
    return hashlib.sha256(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode()).hexdigest()
def assemble(raw=False):
    out=[];features=[]
    for b in range(2):
        check();sc=Figure(b,out)
        sc.footing();sc.body();sc.head()
        # 尺度统一取旧照中可见的铜狮本体三向包络。足底与狮顶锚定。
        features.append(sc.keys)
    if not raw:
        rec=json.loads((reference/'reduce.json').read_text('utf-8'))
        assert rec['fingerprint']==fingerprint(out) and len(rec['order'])==len(out)
        out=[r for r,j in zip(out,rec['order'])if not j]
    doc=dict(rows=out,anchors=anchors,colors=palette,groups=groups,features=features,bounds=[1271,67,2660,1323,90,2717])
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
    for b in range(2):
        a=np.array([ship.corner(t,h,q)for bb,lay,m,t,h,q in g['rows']if bb==b and lay>=4])
        lo=a.min(axis=(0,1));hi=a.max(axis=(0,1))
        print(b,len(a),'body',tidy(lo),tidy(hi),tidy(hi-lo))
    print('PASS Lions',len(g['rows']),Counter(r[0]for r in g['rows']),Counter(r[1]for r in g['rows']))
if __name__=='__main__':main()
