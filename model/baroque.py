"""十六图。门脸向内偏转，局部正 X 为从正面看向右，正 Z 为观者一侧。"""
from baroquebase import *
from urn import Urn,B,pair,X,Y,Z,T,V,I,unit,at,turn,ring,frame,rot,tidy,ship,Rotation,pi,cos,sin,hypot,atan2,np,uuid,sys
from cascade import bez,join
from math import sqrt
ns='ymy_baroque57'
def ident(i):return uuid.uuid5(uuid.NAMESPACE_URL,'ymy:baroque:57:'+str(i))
def prior_without_baroque(exist,serial):
    d=json.loads(model.read_text('utf8'))
    live=[serial(e)for arr in exist.values()for e in arr if ns in e.get('Tags',[])]
    assert len(live)==len(d['rows']) and set(live)=={ident(i)for i in range(len(live))}
    out={p:[e for e in a if ns not in e.get('Tags',[])]for p,a in exist.items()}
    return {p:a for p,a in out.items() if a}
labels=['东洋门','西洋门','东夹门','西夹门']
anchors=[[OX+.5+i*GX,DECK-.1,DZ+.5]for i in (1,-1)]+[[OX+.5+i*BX,TOP-.1,BZ+.5]for i in (1,-1)]
dimensions=[[15.,16.1]]*2+[[13.,13.1]]*2
ranges=[1.84]*2+[1.55]*2
groups=['柱下石脚','三列壁柱','双重花穗','相扣长框','托卷柱头','拱腹','门券双卷','两肩贝饰','斜锦格','折曲檐枋','檐下垂片','檐边卷叶','冠心翻卷','冠顶贝壳','后山花','背面竖带','夹门墩座','夹门上枋','夹门额饰','开启的双扇','扇上方心']
palette=[
 ['smooth_quartz','e9e6de'],['quartz_block','e9e2d8'],['polished_diorite','b5b4ae'],
 ['smooth_sandstone','d9caaa'],['calcite','dfdfdb'],['bone_block','d6d3be'],
 ['cut_sandstone','cebb8b'],['light_gray_terracotta','89736b'],
 ['white_terracotta','d1b5a5'],['quartz_bricks','dad5ca'],['diorite','bdbbbc'],
 ['stripped_birch_wood','cdb280'],['birch_planks','c8b77d'],['sandstone','dbcc9f'],
 ['end_stone_bricks','d9d69e'],['stripped_oak_wood','b38d54'],['waxed_cut_copper','b46c4c'],
 ['chiseled_sandstone','d4bd82'],['mud_bricks','86634e'],['yellow_terracotta','ba852c']]
def half(pts,s):return [(x*s,y)for x,y in pts]
def rise(x):
    a=abs(x)
    return (11.94+.393*(a/2.08)**2 if a<2.08 else 12.333-.715*(a-2.08)+.047*(a-2.08)**2)
class Facade(Urn):
    def place(self,i):
        self.side=i;self.origin=V(anchors[i]);self.base=self.origin+Y*.1
        self.A=B@(turn((1-2*i)*atan2(3,4))if i<2 else I)
    def spot(self,key,p,g):
        a=labels[self.side]+key
        assert a not in self.keys
        self.key(a,p);self.marks.append([a,self.side,g])
    def course(self,g,s,m,a,b,l,r,d):
        self.solid(g,m,s*l,a,-d,s*r,b,d)
    def leaf_chain(self,s,x):
        # 铜版的两束卷草相背，中心刻成 S 形，叶瓣从中梗分出。
        for i in (0,1):
            y=1.972+i*1.842
            def pos(a,b):return (s*(x+a),y+b)
            for q in pair:
                for j in range(5):
                    u=.23-j*.091
                    self.acanthus(2,0,pos(.028*q,u),pos(.237*q,u+.15-abs(u)*.23),.059,.078,1.61)
                self.path(2,4,[pos(.075*q,.394),pos(.21*q,.606),pos(.08*q,.578),pos(0,.49)],.045,.081,1.615)
                self.acanthus(2,1,pos(0,-.242),pos(.119*q,-.442),.084,.106,1.605)
            a=join([(.01,.409),[(.199,.148),(-.186,.195),(-.036,-.009),5],[(.167,-.229),(-.184,-.297),(-.04,-.036),5]])
            self.path(2,4,[pos(p,q)for p,q in a],.059,.116,1.645)
            self.jewel(2,3,[s*x,y-.074,1.655],[.11,.131,.093])
        for h in [1.18,2.93,4.644]:
            self.box(2,6,[s*x,h,1.57],[.036,.878,.082])
            self.jewel(2,0,[s*x,h,1.639],[.138,.238,.093],rot(45,2))
            for q in pair:self.acanthus(2,4,[s*x,h+.04],[s*(x+.132*q),h+.29],.078,.099,1.622)
    def link_panel(self,s):
        for y in [2.024,4.077]:
            for t in pair:
                pts=[(3.293+t*a,y+b)for a,b in [(.015,.821),(.274,.633),(.274,-.633),(.015,-.821)]]
                self.path(3,0,half(pts,s),.062,.099,1.512)
                self.path(3,5,half([(3.293+t*a,y+b)for a,b in [(0,.644),(.19,.522),(.19,-.522),(0,-.644)]],s),.034,.097,1.493)
            for q in pair:
                h=y+.768*q
                for t in pair:
                    e=join([(0,-.093),[(.189,.027),(.217,.263),(.061,.191),6],[(.03,.18),(.036,.126),(.074,.114),3]])
                    self.path(3,1,[(s*(3.293+t*a),h+q*b)for a,b in e],.061,.102,1.585)
                self.jewel(3,6,[s*3.293,h-.03*q,1.542],[.135,.143,.109])
        self.box(3,6,[s*3.293,3.05,1.488],[.037,4.61,.082])
    def piers(self):
        for s in pair:
            for m,a,b,w,r in [(2,0,.247,.226,1.821),(3,.247,.428,.181,1.778),(5,.428,.527,.117,1.682),
                               (6,.527,.633,.045,1.597),(0,.633,.731,.143,1.72)]:
                self.course(0,s,m,a,b,2.01-w,4.596+w,r)
            self.course(1,s,3,.717,5.721,1.992,4.60,1.392)
            # 长柱两侧窄带略向前凸，正中退一层。
            for i,x in enumerate([2.42,3.293,4.166]):
                d=1.563 if i!=1 else 1.451
                for f in pair:
                    self.solid(1,0,s*(x-.415),.718,1.353*f,s*(x+.415),5.534,d*f)
                    self.solid(1,5,s*(x-.334),.828,(d-.054)*f,s*(x+.334),5.413,(d+.013)*f)
                    for t in pair:self.box(1,1,[s*(x+t*.385),3.147,(d+.018)*f],[.061,4.79,.102])
                    for h in [.818,5.439]:self.box(1,4,[s*x,h,(d+.019)*f],[.789,.066,.097])
                if i==1:self.link_panel(s)
                else:self.leaf_chain(s,x)
                # 背面只推拟一圈收角框，未照搬正面花链数目。
                for t in pair:
                    self.path(15,1,[(s*(x+t*a),y)for a,y in [(0,5.23),(.235,4.87),(.235,1.35),(0,1.04)]],.065,.125,-d-.03)
                self.jewel(15,5,[s*x,3.153,-d-.079],[.297,.397,.124],rot(45,2))
                for f in pair:
                    self.box(4,4,[s*x,5.552,f*1.529],[.875,.176,.468])
                    for t in pair:
                        self.scroll2(4,[s*(x+.309*t),5.568],.137,.52,s*t,.07,.17,f*1.794,m=1,n=7)
            for m,a,b,u,r in [(5,5.578,5.735,.018,1.631),(1,5.735,5.825,.106,1.693),
                              (3,5.825,5.976,.131,1.764),(5,5.976,6.106,.178,1.823),(0,6.106,6.229,.261,1.927)]:
                self.course(4,s,m,a,b,2.01-u,4.596+u,r)
            # 柱侧石面有进退，正面所见角线转入两侧；无据的柱侧不添花束。
            for a in pair:
                self.solid(1,0,s*4.567,.689,1.18*a,s*4.696,5.61,1.348*a)
                self.solid(1,5,s*4.567,.819,.987*a,s*4.638,5.487,1.078*a)
                self.solid(1,0,s*4.589,1.045,.795*a,s*4.648,5.235,.881*a)
            for y in [1.044,5.235]:
                self.box(1,0,[s*4.613,y,0],[.073,.093,1.752])
            for y in [.811,5.457]:
                self.box(1,5,[s*4.634,y,0],[.134,.124,2.304])
            self.solid(1,5,s*1.879,.734,-.941,s*1.992,5.457,.941)
            self.solid(1,0,s*1.816,2.989,-.941,s*1.948,3.22,.941)
            for y in [1.,2.796,3.406,5.241]:
                self.box(1,1,[s*1.859,y,0],[.086,.092,1.867])
            for t in pair:
                self.box(1,0,[s*1.993,3.131,t*1.112],[.131,4.793,.249])
            self.box(1,5,[s*1.983,3.132,0],[.05,4.791,1.953])
            self.box(4,3,[s*1.871,5.539,0],[.277,.327,3.113])
        self.spot('柱脚',[3.3,.115,1.821],0)
        self.spot('叶穗',[2.42,3.768,1.68],2)
        self.spot('扣环',[3.293,2.791,1.621],3)
        self.spot('柱头',[3.293,6.17,1.927],4)

    def shell(self,g,x,y,z,r,f=1):
        # 扇贝张口向上，壳缘的七个圆瓣以窄肋相隔。
        for j in range(-3,4):
            a=.268*j
            h=r*(1.017-.028*abs(j))
            p=V([x,y,z])
            d=V([sin(a),f*cos(a),0])
            R=rot(-np.degrees(a)*f,2)
            self.box(g,0 if abs(j)%2 else 5,p+.47*h*d,[.222*r,.822*h,.215*r],R)
            self.jewel(g,1,p+.851*h*d,[.258*r,.265*r,.256*r],R)
            self.box(g,4,p+.478*h*d+Z*.103*r,[.039*r,.723*h,.094*r],R)
        self.jewel(g,3,[x,y,z+.071*r],[.404*r,.312*r,.29*r])
    def shoulders(self,s):
        x=s*3.456
        # 下窄上宽，拱头的凹框。上下扇贝相向。
        rim=join([(0,8.877),[(.31,8.877),(.55,8.583),(.55,8.307),6]])
        for a in pair:
            v=a*s
            self.path(7,1,[(x+v*b,h)for b,h in [*rim,(.828,8.307),(.599,6.296),(0,6.267)]],.082,.153,1.36)
            self.path(7,6,[(x+v*b,h)for b,h in [(0,7.299),(.307,7.26),(.457,6.778),(.766,6.399),(.354,6.33),(0,6.363)]],.118,.153,1.491)
            self.path(7,0,[(x+v*b,h)for b,h in [(0,7.33),(.305,7.286),(.48,6.796),(.799,6.391),(.37,6.361),(0,6.389)]],.072,.127,1.574)
            self.scroll2(7,[x+v*.116,7.14],.101,2.19,v,.061,.15,1.554,m=4,n=6)
        self.solid(7,6,x-.599,6.33,1.228,x+.599,8.31,1.334)
        self.jewel(7,6,[x,8.305,1.278],[1.032,1.00,.13])
        self.shell(7,x,7.417,1.414,.832)
        self.shell(7,x,7.098,1.413,.598,-1)
        self.jewel(7,4,[x,7.321,1.515],[.298,.279,.261])
    def lattice(self,s):
        # 四列、三行的交叉斜纹，在铜版的四边凹框内由上向下收分。
        def p(u,v):
            a=(1.677+.61*u)*v+(1.048+1.552*u)*(1-v)
            b=(9.179-.277*u)*v+(9.942-.382*u)*(1-v)
            return s*a,b
        for m,w,z,d in [(6,.156,1.32,.17),(0,.063,1.418,.146)]:
            self.path(8,m,[p(0,0),p(1,0),p(1,1),p(0,1),p(0,0)],w,d,z)
        for i in range(5):
            self.fillet(8,4,p(i/4,0),p(i/4,1),.036,.119,1.304)
            if i<4:
                for j in range(3):
                    for a in (0,1):self.fillet(8,1,p(i/4,(j+a)/3),p((i+1)/4,(j+1-a)/3),.029,.132,1.337)
        for j in range(4):self.fillet(8,4,p(0,j/3),p(1,j/3),.041,.144,1.353)
    def vault(self):
        for s in pair:
            for i in range(60):
                lo=.099*i;hi=lo+.099;x=(lo+hi)/2
                if x<2.:y=6.202+2.105*sqrt(1.-(x/2.)**2)
                elif x<4.612:y=6.206
                elif x<4.72:y=6.208+10.84*(x-4.61)
                elif x<4.96:y=7.403+.68*(x-4.72)
                else:y=min(9.395,7.573+.891*(x-4.96)+2.687*(x-4.96)**2)
                self.course(5,s,3,y,rise(x)-.492,lo,hi,1.276)
            # 连续内券和缩进的拱腹。正面双卷在中央分开，露出夹门上缘。
            edge=[(1.974*cos(a),6.215+2.046*sin(a))for a in np.linspace(0,pi/2,20)]
            self.path(5,1,half(edge,s),.131,2.625,0)
            for f in pair:
                self.path(5,5,half(edge,s),.185,.245,f*1.333)
                self.path(5,0,half(edge,s),.062,.229,f*1.414)
            line=join([(2.274,6.224),[(2.193,7.657),(1.229,8.756),(.369,8.244),14],
                       [(-.081,8.01),(.01,7.437),(.415,7.453),7],
                       [(.637,7.458),(.548,7.729),(.408,7.648),5]])
            self.path(6,5,half(line,s),.282,.402,1.432)
            self.path(6,1,half(line,s),.115,.219,1.675)
            self.path(6,4,half([(x,y-.064)for x,y in line],s),.055,.136,1.757)
            self.path(6,0,half([(x,y+.053)for x,y in line],s),.041,.097,1.785)
            self.jewel(6,3,[s*.408,7.639,1.789],[.108,.128,.115])
            for j,a in enumerate(np.linspace(.07,.91,8)):
                x=2.37*cos(a);h=6.225+2.337*sin(a)
                self.acanthus(6,1,[s*x,h],[s*(x+.182),h+.234],.163,.206,1.388)
                self.acanthus(6,0,[s*(x+.02),h],[s*(x-.023),h+.301],.103,.232,1.428)
            edge2=join([(2.017,7.996),[(1.401,7.93),(1.026,8.47),(.919,9.027),7]])
            self.path(6,5,half([*edge2,(.6,9.026)],s),.172,.261,1.363)
            self.path(6,1,half([*edge2,(.6,9.026)],s),.084,.166,1.528)
            line=join([(.75,9.012),[(.552,9.445),(.121,9.442),(.086,9.171),6],[(.05,9.005),(.303,9.004),(.234,9.158),4]])
            self.path(6,0,half(line,s),.13,.221,1.505)
            self.scroll2(6,[s*1.669,8.392],.21,1.56,-s,.102,.247,1.451,m=1,n=10)
            # 外缘反折到束边的短卷。
            path=join([(5.593,9.277),[(5.471,8.649),(5.375,8.051),(4.965,7.584),7]])
            self.path(5,5,half([*path,(4.722,7.419),(4.658,6.468),(4.502,6.316)],s),.205,2.81,0)
            self.path(5,0,half([*path,(4.722,7.419),(4.658,6.468),(4.502,6.316)],s),.079,.208,1.442)
            self.scroll2(5,[s*4.68,6.467],.183,-1.55,s,.088,.246,1.552,m=1,n=8)
            self.shoulders(s);self.lattice(s)
        self.shell(6,0,8.269,1.414,.723)
        self.jewel(6,3,[0,9.411,1.33],[.409,.272,.26])
        self.spot('券起',[1.945,6.214,1.511],5)
        self.spot('双卷',[.409,7.612,1.817],6)
        self.spot('券贝',[0,8.932,1.52],6)
        self.spot('侧龛',[3.456,7.32,1.585],7)
        self.spot('斜格',[1.931,9.24,1.418],8)

    def tab(self,x,s,j,end=False):
        # 十六图正面十八片。可见端面四片，背向画面的端面按对称推拟。下口取图上穗脚。
        z=6.194 if end else 1.644
        def top(a):return rise(6.196) if end else rise(a)
        def neck(a):return top(a)-(1.365 if end else 1.308+.011*abs(a))
        def p(a,b):return (s*(x+a),neck(x+a)+b)
        h=neck(x)
        poly=[(-.335,.347),(-.296,-.357),(0,-.445),(.296,-.357),(.335,.347)]
        self.path(10,0,[p(a,b)for a,b in poly],.071,.134,z)
        self.path(10,6,[p(a,.465-.49*abs(a))for a in [-.331,0,.331]],.071,.136,z+.031)
        for i in range(4):
            a=-.255+.17*i
            bottom=neck(x+a)-.363
            ceiling=top(x+a)-.632
            self.box(10,5,[s*(x+a),(bottom+ceiling)/2,z-.242],[.173,ceiling-bottom,.389])
        # 上端的悬缝接在压条下，垂片轮廓延续到檐板背面。
        for q in pair:
            u=x+q*.33
            self.box(10,0,[s*u,(neck(u)+.325+top(u)-.649)/2,z-.004],[.072,top(u)-.954-neck(u),.135])
        self.jewel(10,0,[s*x,h+.418,z+.101],[.153,.152,.186])
        self.jewel(10,4,[s*x,h+.257,z+.097],[.115,.153,.194])
        for q in pair:
            self.path(10,1,[(s*(x+a*q),h+b)for a,b in [(.018,.223),(.134,.072),(.122,-.132),(.014,-.235)]],.059,.176,z+.037)
        self.acanthus(10,4,[s*x,h+.214],[s*x,h-.205],.078,.181,z+.095)
        if not end and s==1 and j in (0,2,5,8):self.spot('垂片'+str(j+1),[s*x,h-.383,z+.033],10)
    def end_cornice(self,s):
        # 转九十度，用局部横轴排四片。两套刻线在角部相交，端面平直，不复制正面曲线。
        A=self.A
        self.A=A@turn(s*pi/2)
        t=rise(6.196)
        for y,h,z,w,m in [(-.598,.183,6.137,1.736,0),(-.345,.388,6.193,1.875,3),
                           (-.113,.11,6.262,1.976,5),(-.034,.094,6.363,2.173,1),(.044,.098,6.415,2.211,4)]:
            self.box(9,m,[0,t+y,z-.108],[2*w,h,.229])
        for i in range(34):
            self.box(9,5,[(i-16.5)*.103,t-.354,6.209],[.045,.338,.081])
        for q in pair:
            for j in range(2):
                self.tab(.346+.689*j,q,j,True)
        self.A=A
    def cornice(self):
        # 各层石线一内一外沿同一条折曲线偏移，背部收浅一级。
        for s in pair:
            xa=[*np.linspace(0,2.08,10),*np.linspace(2.08,6.196,14)[1:]]
            for y,w,d,m in [(-.598,.183,1.734,0),(-.345,.388,1.876,3),(-.113,.11,1.974,5),
                            (-.034,.094,2.171,1),(.044,.098,2.213,4)]:
                self.path(9,m,[(s*x,rise(x)+y)for x in xa],w,d*2,0,extra=.071)
            self.end_cornice(s)
            for j in range(9):self.tab(.346+.689*j,s,j)
            for k in range(59):
                x=(k+.5)*.102
                self.box(9,5,[s*x,rise(x)-.354,1.89],[.045,.338,.081])
            for f in pair:
                pts=[(s*a,rise(a)+.132)for a in [*np.linspace(1.896,5.929,18),6.16,6.27]]
                self.path(11,1,pts,.104,.211,f*1.591)
                for j in range(7):
                    a=2.479+.556*j;h=rise(a)+.278
                    t=self.scroll2(11,[s*a,h],.204,-1.696,-s,.083,.264,f*1.59,0,9)
                    self.acanthus(11,4,t,[s*(a-.224),h+.365],.124,.199,f*1.536)
                    self.acanthus(11,1,t,[s*(a-.31),h+.223],.139,.249,f*1.58)
                v=self.scroll2(11,[s*6.081,rise(6.081)+.346],.241,-1.913,s,.121,.266,f*1.589,m=0,n=10)
            self.spot('东折角'if s<0 else'西折角',[s*2.08,12.379,2.199],9)
        self.spot('檐心',[0,11.904,2.181],9)
    def crown(self):
        # 桂叶绕住正中扇贝，左右卷尾在冠尖相向。拱后较远的山花另归长墙。
        for s in pair:
            for j in range(12):
                x=.095*(j+.5)
                y=14.415-1.791*max(x-.21,0)**1.41
                self.box(12,6,[s*x,(11.876+y)/2,.625],[.095,y-11.876,1.592])
            self.path(12,5,[(s*a,14.409-1.791*max(a-.21,0)**1.41)for a in np.linspace(0,1.172,11)],.121,1.605,.625)
            for f in pair:
                z=1.5 if f>0 else -.259
                rail=join([(2.221,12.536),[(1.699,12.946),(1.223,12.147),(.45,12.139),9],
                        [(-.129,12.092),(-.001,12.641),(.241,12.497),5],[(.388,12.367),(.252,12.284),(.21,12.384),4]])
                self.path(12,5,half(rail,s),.214,.343,z)
                self.path(12,0,half(rail,s),.12,.181,z+.147*f)
                self.scroll2(12,[s*1.951,12.481],.236,.712,-s,.095,.202,z+.141*f,m=4,n=10)
                pts=join([(.185,12.631),[(.625,12.348),(1.377,12.955),(.998,13.204),9],
                          [(.855,13.267),(.784,13.054),(.913,13.079),3]])
                self.path(12,1,half(pts,s),.129,.268,z+.091*f)
                for j in range(6):
                    a=.345+.151*j;h=12.399+.262*(j/5)**1.45
                    self.acanthus(12,0,[s*a,h],[s*(a+.159),h+.231],.137,.256,z+.019*f)
                u=join([(.291,14.428),[(.414,14.602),(.675,14.411),(.341,14.166),5],
                        [(1.2,13.885),(.693,12.696),(.164,12.819),12],[(.039,12.855),(.123,13.065),(.239,12.978),4]])
                self.path(13,5,half(u,s),.22,.357,z)
                self.path(13,0,half(u,s),.136,.23,z+.157*f)
                self.jewel(13,4,[s*.287,14.017,z+.089*f],[.315,.312,.287])
        self.shell(13,0,13.005,1.599,.776)
        self.jewel(13,3,[0,13.009,1.729],[.287,.309,.209])
        self.jewel(13,0,[0,14.135,1.48],[.448,.273,.387])
        self.spot('叶卷',[4.703,rise(4.703)+.278,1.69],11)
        self.spot('冠心',[0,13.092,1.861],13)
        self.spot('顶卷',[.463,14.467,1.729],13)

    def door(self,s):
        # 图中闭合。游戏按向内开扇陈列；转轴在门洞后口，留足中路。
        self.box(19,15,[s*1.53,3.018,-1.468],[.144,5.924,.19])
        for y in (.548,2.773,5.428):
            self.box(19,16,[s*1.534,y,-1.501],[.216,.332,.244])
        p,A=self.base,self.A
        self.base=self.world([s*1.61,0,-2.172])
        self.A=A@turn(-s*1.464)
        self.solid(19,11,-.716,.062,-.095,.716,5.932,.095)
        for i in pair:
            self.box(19,15,[.642*i,2.973,0],[.154,5.84,.237])
            self.box(19,12,[.623*i,2.979,0],[.116,5.846,.262])
        for y in [.208,3.012,5.781]:
            self.box(19,15,[0,y,0],[1.421,.258,.249])
            self.box(19,12,[0,y,0],[1.39,.175,.297])
        for f in pair:
            for y in (1.61,4.372):
                self.box(20,15,[0,y,.103*f],[1.087,2.406,.049])
                self.box(20,11,[0,y,.125*f],[.829,2.032,.059])
                for a in pair:
                    c=[(0,-1.128),(.188,-1.059),(.239,-.871),(.435,-.871),(.435,.943),(.186,.943),(.156,1.06),(0,1.116)]
                    self.path(20,0,[(a*x,y+b)for x,b in c],.081,.102,f*.178)
                    self.path(20,12,[(a*x,y+b)for x,b in [(0,-.891),(.275,-.719),(.275,.704),(0,.868)]],.06,.099,f*.186)
                    self.jewel(20,6,[a*.392,y-1.022,.218*f],[.118,.134,.143])
                self.jewel(20,4,[0,y-.777,.204*f],[.278,.233,.089])
            self.jewel(19,16,[-s*.49,2.722,.146*f],[.16,.228,.185])
        self.spot('内开扇'if s>0 else'外开扇',[0,1.627,.198],20)
        self.A=A;self.base=p
    def pediment(self):
        for s in pair:
            for j in range(26):
                x=.19*(j+.5)
                h=9.538+2.356*max(0,1-(x/4.91)**1.277)
                self.box(14,3,[x*s,(h+9.419)/2,0],[.19,h-9.419,1.587])
            rail=join([(0,11.934),[(1.782,11.978),(3.686,9.878),(5.227,9.593),13]])
            for y,w,d,m in [(0,.16,2.286,0),(-.166,.199,2.131,3),(-.299,.081,1.942,1)]:
                self.path(14,m,[(s*u,h+y)for u,h in rail],w,d,0,extra=.034)
            for f in pair:
                z=f*.911
                p=join([(.087,11.456),[(.823,11.672),(1.49,11.302),(1.454,10.686),7],
                        [(1.424,9.96),(2.593,9.601),(3.175,9.983),8]])
                self.path(14,5,half(p,s),.225,.274,z)
                self.path(14,1,half(p,s),.095,.193,z+.103*f)
                p=join([(1.747,10.998),[(2.661,10.739),(2.177,10.102),(1.891,10.433),8],
                        [(1.778,10.602),(2.061,10.679),(2.008,10.534),5]])
                self.path(14,0,half(p,s),.103,.254,z)
                self.path(14,6,half([(x,h-.062)for x,h in p],s),.061,.172,z-.014*f)
                self.path(14,1,half([(3.11,9.942),(3.418,9.792),(3.438,9.52)],s),.089,.283,z)
        self.shell(14,0,9.904,.863,1.314)
        self.spot('后山花',[0,11.991,1.072],14)
        self.spot('后山卷',[2.042,10.548,1.029],14)
    def rear(self):
        for s in pair:
            self.course(16,s,9,0,6.017,1.5,5.5,1.5)
            for f in pair:
                for x,d in [(1.802,.474),(3.671,1.504),(5.083,.551)]:
                    for h,y,w,m in [(.396,.198,.279,2),(.185,.477,.199,0),(4.838,2.978,.163,3),
                                    (.267,5.53,.239,5),(.439,5.78,.328,1)]:
                        self.box(16,m,[s*x,y,(1.461+w/2)*f],[d,h,w])
                    for t in pair:
                        self.box(16,0,[s*(x+.401*d*t),2.991,1.658*f],[.076,4.933,.19])
                    for y in (.77,5.176):self.box(16,0,[s*x,y,1.658*f],[.827*d,.098,.179])
                for x in (2.422,4.621):
                    self.box(16,5,[s*x,2.991,f*1.532],[.161,5.942,.131])
            self.door(s)
        for a,b,d,m in [(6.,6.276,1.869,1),(6.276,6.488,1.702,5),(6.488,8.818,1.5,3),
                        (8.818,9.014,1.612,5),(9.014,9.16,1.749,0),(9.16,9.396,1.822,3),(9.396,9.551,1.941,1)]:
            self.course(17,1,m,a,b,-5.5,5.5,d)
        for f in pair:
            self.box(18,6,[0,7.618,1.549*f],[5.037,1.884,.181])
            self.box(18,3,[0,7.618,1.612*f],[4.743,1.617,.204])
            for s in pair:
                self.path(18,0,half([(0,6.956),(1.684,6.956),(2.152,7.314),(2.152,7.946),(1.683,8.299),(0,8.299)],s),.106,.172,f*1.744)
                for j in range(2):
                    x=3.321+j*1.335
                    self.box(18,5,[s*x,7.633,1.543*f],[1.017,1.856,.136])
                    self.jewel(18,6,[s*x,7.633,1.625*f],[.643,.751,.168],rot(45,2))
        self.spot('夹门脚',[1.872,.193,1.724],16)
        self.spot('夹门枋',[0,6.108,1.867],17)
        self.spot('夹门额',[0,7.627,1.694],18)
        self.pediment()
    def run(self,i):
        self.place(i)
        if i<2:
            self.piers();self.vault();self.cornice();self.crown()
        else:self.rear()

    def serialize(self):
        b,g,m,c,s,R=[np.array(r)for r in zip(*self.rows)]
        assert np.max(abs(np.linalg.det(R)-1))<1e-6 and np.max(abs(R@R.transpose(0,2,1)-I))<1e-6
        p=c-np.einsum('ijk,ik->ij',R,s)*.5
        q=Rotation.from_matrix(R).as_quat()
        q=np.where(q[:,3:]<0,-q,q)
        # 石屏与西洋门各锚点的石构线脚改用白石。保留夹门本体、金饰、帷帐和铜鹤。
        for before,after in [(3, 0), (6, 1)]:
            m[(b<4) & (g<16) & (m==before)]=after
        rows=[[int(t),int(j),int(k),tidy(r),tidy(w),tidy(x)]for t,j,k,r,w,x in zip(b,g,m,p,s,q)]
        out=dict(rows=rows,anchors=anchors,colors=palette,groups=groups,names=labels,features=self.keys,
                 marks=self.marks,profiles=self.shells,ranges=ranges,dimensions=dimensions,bounds=[4139,64,665,4270,96,719])
        return json.loads(json.dumps(out,ensure_ascii=False))
def assemble():
    check();u=Facade()
    for i in range(4):u.run(i)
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
    print('PASS baroque',len(g['rows']),Counter(r[0]for r in g['rows']),Counter(r[1]for r in g['rows']),len(g['features']))
if __name__=='__main__':main()
