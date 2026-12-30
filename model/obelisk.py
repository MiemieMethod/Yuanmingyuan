"""观水法两翼的汉白玉方塔。局部 X 指西，Z 指北。朝向的转换只发生在最后一步。"""
from obeliskbase import *
from urn import Urn,B,pair,X,Y,Z,T,V,I,unit,at,turn,ring,frame,rot,tidy,ship,Rotation,pi,cos,sin,hypot,atan2,np,uuid,sys
from math import sqrt
ribbon_file=ROOT/'data/ribbon59/ribbon.json'
ns='ymy_obelisk56'
def ident(i):return uuid.uuid5(uuid.NAMESPACE_URL,'ymy:obelisk:56:'+str(i))
def prior_without_obelisk(exist,serial):
    d=json.loads(model.read_text('utf8'))
    live=[serial(e)for arr in exist.values()for e in arr if ns in e.get('Tags',[])]
    assert len(live)==len(d['rows']) and set(live)=={ident(i)for i in range(len(live))}
    out={p:[e for e in a if ns not in e.get('Tags',[])]for p,a in exist.items()}
    return {p:a for p,a in out.items() if a}
labels=['东塔','西塔']
anchors=[[x+.5,68.9,OZ+.5]for x in centers]
dimensions=[[11.4,14.1]]*2
ranges=[1.74]*2
groups=['长台石脚','台沿与挑枋','台前花带','塔座上下枋','束腰卷叶','四隅爪足','方塔收分','四棱和开光','素圈','下段交带','上段垂饰','承珠叶座','顶珠','盆下卷座','花盆与盘口','盆面花结','干与枝','下层横叶','中层剪叶','垂梢','梢顶叶簇']
palette=[
 ['smooth_quartz','e9e6df'],['quartz_block','e9e2da'],['polished_diorite','b5b4ae'],
 ['smooth_sandstone','d6c9ad'],['calcite','dfdfdb'],['bone_block','d6d3be'],
 ['cut_sandstone','cbb488'],['light_gray_terracotta','8f7b71'],
 ['white_terracotta','ceaea1'],['quartz_bricks','ded8ce'],['diorite','bdbbbc'],
 ['stripped_spruce_wood','73553a'],['stripped_dark_oak_wood','4b3926'],['rooted_dirt','886141'],
 ['green_terracotta','50592f'],['green_concrete','465b27'],['moss_block','607c3c'],
 ['green_wool','577226'],['lime_terracotta','748e42'],['dark_prismarine','315347'],
 ['waxed_weathered_cut_copper','5c8071'],['packed_mud','936a4a'],['end_stone_bricks','d5d495']]
class Tower(Urn):
    def station(self,i):
        self.side=i;self.origin=V(anchors[i]);self.shift()
    def shift(self,p=V([0,0,0]),theta=0):
        self.base=self.origin+Y*.1+B@V(p)
        self.A=B@turn(theta)
    def spot(self,label,p,g):
        key=labels[self.side]+label
        assert key not in self.keys
        self.key(key,p)
        self.marks.append([key,self.side,g])
    def slab(self,g,m,ya,yb,w,d):
        self.box(g,m,[0,(ya+yb)/2,0],[w*2,yb-ya,d*2])
    def ribbon(self,rear):
        # 资料200第19页，东西两翼分开描。坐标为各自1030×1210框再移(170,807)。
        # 用原有的塔身视角转回石面，深度与线脚厚度推拟。背面按相同纹样翻转。
        d=json.loads(ribbon_file.read_text('utf8'))
        k=self.side
        sign=1-2*k
        self.shift([sign,0,0],theta=pi*rear)
        axis,top,bottom,front,edge,rise=d['frame'][k]
        A=atan2(edge,front)*sign
        H=np.arcsin(rise/front)
        scale=(bottom-top)/(10.5*cos(H)+1.806*sin(H)*cos(A))
        def unproject(v):
            u,y=v[2*k:2*k+2]
            z=1.712
            x=((u+d['offset'][0]-axis)/scale+sin(A)*z)/cos(A)
            h=13.5-((y+d['offset'][1]-top)/scale-sin(H)*(sin(A)*x+cos(A)*z))/cos(H)
            # 对称于台座端面的背纹也要落在斜边以内。向器足的一段依起卷处收短。
            u=x*sign-1
            if u>1.68:u=1.68+(u-1.68)*.739
            if h>1.68:h=1.68+.69*(h-1.68)
            return (u*sign,h)
        for i,(label,t) in enumerate(d['lines']):
            p=list(map(unproject,t))
            w=.054 if i in (1,2,5,6,8,11) else .045
            # 线脚下用一层稍阔的灰白石压住凹地。转折处取小方口。
            self.path(2,2,p,w+.043,.083,1.655,.014)
            self.path(2,0 if i%3 else 1,p,w,.081,1.711+.002*(i%4),.018)
        for i,(label,*q) in enumerate(d['leaves']):
            # 花梗、叶尖、回钩。保留同卷中两侧的大小差，微小叶脉从简。
            a,b=V(unproject(q[:4])),V(unproject(q[4:]))
            u=b-a
            r=unit(V([-u[1],u[0]]))
            sw=.087 if i<2 else .114 if i<6 else .103
            self.acanthus(2,1 if i%2 else 0,a,b,.092,.14,1.666)
            for s in pair:
                p=[a+.04*u,a+.38*u+s*.79*sw*r,a+.74*u+s*.83*sw*r,b+s*1.34*sw*r,b-.21*u+s*.46*sw*r]
                self.path(2,0,p,.038,.073,1.712,.011)
                if i in (2,3,4,5):
                    self.acanthus(2,1,a+.12*u,b+.09*u+s*sw*1.74*r,.05,.069,1.68)
        for i,q in enumerate(d['nodes']):
            x,h=unproject(q)
            if i==3:
                if not rear:self.spot('花带中结',[x,h,1.756],2)
                continue
            w=.145 if i in (0,4) else .093
            self.jewel(2,1,[x,h,1.702],[w,w,.186])
    def table(self):
        sign=1-2*self.side
        # 花带中结与下枋向御座侧偏，塔、剪树、屏风的位置保持不变。
        self.shift([sign,0,0])
        for m,a,b,w,d in [(2,0,.13,2.72,1.79),(5,.13,.42,2.66,1.74),(1,.42,.54,2.61,1.67),
               (2,.54,.61,2.57,1.62),(0,.61,.662,2.676,1.59),(1,.662,.701,2.735,1.623)]:
            self.slab(0,m,a,b,w,d)
        self.spot('台脚',[0,.27,1.74],0)
        for i in range(26):
            a=.70+.05*i
            w=2.765+.054*i
            self.slab(0,5 if 1<=i<24 else 0,a,a+.05,w,1.622)
        for s in pair:
            self.straight(0,1,[2.73*s,.702,0],[4.101*s,1.952,0],.085,3.264,x=Y)
            for z in pair:
                self.straight(0,1,[2.73*s,.702,z*1.621],[4.103*s,1.952,z*1.621],.04,.044,x=Y)
        for y,w in [(.71,2.76),(1.944,4.105)]:
            self.slab(0,1,y-.028,y+.028,w,1.656)
        for rear in (0,1):self.ribbon(rear)
        self.shift()
        # 由偏置的花带座接回通长台沿，正面靠屏的转角留退口。
        for i in range(8):
            u=i/7
            left=-3.06-1.92*u
            right=5.12-.125*u
            self.box(1,[1,0,5,1,0,1,0,5][i],[sign*(left+right)/2,2.037+i*.085,0],[right-left,.0852,3.21])
        self.straight(1,0,[-3.06*sign,2.014,0],[-4.989*sign,2.68,0],.09,3.271,x=Y)
        for z in pair:
            self.straight(1,1,[-3.055*sign,2.02,z*1.611],[-4.98*sign,2.681,z*1.611],.093,.063,x=Y)
        for m,a,b,w,d in [(2,2.659,2.722,5.029,1.698),(0,2.722,2.814,5.124,1.745),
                            (1,2.814,2.951,5.234,1.815),(4,2.951,3.,5.25,1.831)]:
            # 台沿靠屏柱的一角按折边逐层退收，保留中央下枋的通长石面。
            sign=1-2*self.side
            v=1.588+.055*(b-2.659)/.341
            self.box(1,m,[sign*(3.27-w)*.5,(a+b)/2,0],[3.27+w,b-a,d*2])
            self.box(1,m,[sign*(3.27+w)*.5,(a+b)/2,(v-d)*.5],[w-3.27,b-a,v+d])
        self.spot('台沿',[0,2.885,1.815],1)
        for s in pair:self.spot(('东'if s<0 else'西')+'挑端',[s*5.189,2.888,1.623 if s==1-2*self.side else 1.815],1)
    def stand(self):
        self.shift()
        # 束腰内芯连续。前后两面上沿向中反卷，四角各带一只内收的足袖。
        for m,a,b,r,d in [(4,3.,3.24,1.968,1.806),(1,3.24,3.34,1.918,1.786),(5,3.34,3.407,1.812,1.748),
               (2,3.407,3.499,1.726,1.688),(0,3.499,3.577,1.651,1.622),(5,3.577,4.428,1.517,1.517),
               (0,4.428,4.501,1.658,1.604),(2,4.501,4.559,1.754,1.692),(1,4.559,4.69,1.937,1.767),
               (0,4.69,4.76,1.935,1.773),(1,4.76,4.872,1.813,1.693),(4,4.872,5.,1.724,1.628)]:
            self.slab(3,m,a,b,r,d)
        self.spot('座底',[0,3.121,1.806],3)
        self.spot('座顶',[0,4.952,1.628],3)
        for j in range(4):
            self.shift(theta=j*pi/2)
            for s in pair:
                self.path(4,4,[(s*1.459,3.543),(s*1.34,3.714),(s*1.324,4.137),(s*1.442,4.442)],.207,.256,1.523)
                self.path(4,1,[(s*1.43,3.548),(s*1.274,3.773),(s*1.27,4.126),(s*1.427,4.446)],.097,.127,1.603)
                self.path(4,0,[(s*.045,3.598),(s*.29,3.543),(s*.725,3.61),(s*.873,3.748),(s*1.104,3.77),
                               (s*1.013,3.901),(s*.963,4.105),(s*1.096,4.318),(s*.842,4.263),
                               (s*.407,4.346),(s*.211,4.394),(s*.097,4.371),(s*.079,4.309),(s*.141,4.267)],.066,.088,1.561)
                self.path(4,0,[(s*.101,3.686),(s*.189,3.721),(s*.218,3.813),(s*.065,3.974),(s*.082,4.057),
                                  (s*.19,4.104),(s*.23,3.99),(s*.157,3.982)],.046,.087,1.572)
                self.path(4,0,[(s*.103,3.845),(s*.288,3.875),(s*.322,3.781),(s*.267,3.769)],.058,.079,1.555)
                self.acanthus(4,0,[s*.19,4.257],[s*.659,4.185],.08,.071,1.526)
            self.jewel(4,1,[0,3.914,1.583],[.11,.155,.15])
            if j==0:self.spot('腰花',[0,3.914,1.658],4)
    def feet(self):
        self.shift()
        for i,s in enumerate(pair):
            for t in pair:
                p=np.array([s*1.022,5.557,t*1.033])
                self.box(5,1,p,[.351,.381,.38],rot(-s*9,2))
                self.jewel(5,0,[s*1.031,5.329,t*1.044],[.425,.415,.469],turn(s*t*.25))
                self.line(5,4,[[s*1.01,5.542,t*1.016],[s*1.061,5.344,t*1.087],[s*1.218,5.209,t*1.151]],
                          .324,.284,x=Z,extra=.058)
                self.jewel(5,1,[s*1.192,5.164,t*1.149],[.606,.322,.49],turn(-s*t*.48))
                self.box(5,5,[s*1.156,5.072,t*1.139],[.453,.144,.404])
                for k in [-1,0,1]:
                    a=V([s*(1.178-.045*k),5.244,t*(1.147+.137*k)])
                    b=V([s*(1.459-.077*k),5.139,t*(1.336+.094*k)])
                    c=b+V([.047*s,-.077,.05*t])
                    self.straight(5,0,a,b,.168,.181,x=Y)
                    self.jewel(5,4,b,[.189,.222,.159],turn(-s*t*.62))
                    self.straight(5,5,b,c,.102,.138,x=X,ext=.009)
                    self.box(5,1,[c[0],5.038,c[2]],[.094,.076,.102])
                    if not k:self.spot(('东'if s<0 else'西')+('前'if t>0 else'后')+'爪',c,5)
        self.slab(6,5,5.635,5.745,1.488,1.488)
        self.slab(6,1,5.745,5.813,1.552,1.552)
        self.spot('下口',[0,5.774,1.552],6)
    def shaft(self):
        # 斜面按实际收分转动，开光和圈心均贴在斜面，避免分层悬空。
        a=5.803;b=12.082;r=1.473;t=.491
        slope=(t-r)/(b-a)
        rr=lambda y:r+slope*(y-a)
        self.shift()
        for k in range(22):
            y=a+k*(b-a)/22
            yy=a+(k+1)*(b-a)/22
            self.slab(6,1,y,yy,rr(yy)-.003,rr(yy)-.003)
        for j in range(4):
            self.shift(theta=j*pi/2)
            # 斜板沿中线分段，在外侧压一道四棱。
            for k in range(14):
                y=a+(k+.5)*(b-a)/14
                u=rr(y)
                R=rot(np.degrees(atan2(slope,1.)))
                self.box(6,4,[0,y,u-.052],[2*u-.015,(b-a)/14*hypot(1,slope)+.003,.104],R)
            self.straight(7,0,[r-.051,a,r-.051],[t-.051,b,t-.051],.158,.156,x=unit(X-Z))
            def xyz(x,y,h):return V([x,y,rr(y)+h])
            def path(g,m,points,w=.043,d=.059,z=.026):
                self.line(g,m,[xyz(x,y,z)for x,y in points],d,w,x=Z,extra=.01)
            def arc(g,m,cx,cy,w,h,start=0,end=T,z=.026,d=.055,th=.04,n=12):
                path(g,m,[(cx+w*cos(v),cy+h*sin(v))for v in np.linspace(start,end,n+1)],th,d,z)
            for s in pair:
                path(7,5,[(s*(rr(y)-.165),y)for y in [5.96,11.989]],.083,.068)
                path(7,0,[(s*(rr(y)-.246),y)for y in [6.069,11.967]],.041,.077,.042)
                path(7,0,[(s*.968,6.251),(s*.559,8.623)],.083,.091)
                path(7,0,[(s*.532,9.447),(s*.226,11.87)],.046,.065)
                path(7,5,[(s*.778,6.48),(s*.406,8.371)],.041,.071)
                path(7,0,[(s*.224,6.224),(s*.974,6.224)],.06,.058)
                path(7,5,[(s*.265,6.466),(s*.79,6.466)],.052,.061)
            path(7,5,[(-1.284,5.961),(1.284,5.961)],.083,.068)
            path(7,0,[(-1.195,6.07),(1.195,6.07)],.046,.068)
            arc(7,0,0,6.15,.229,.19,.325,pi-.325,th=.062,n=10)
            arc(7,5,0,6.423,.272,.126,.31,pi-.31,th=.053,n=8)
            # 圈内空素，保留石材底，不臆造题字或徽章。
            arc(8,2,0,9.002,.445,.421,z=.019,d=.044,th=.082,n=32)
            arc(8,0,0,9.002,.49,.472,z=.038,d=.063,th=.051,n=32)
            for side in pair:
                arc(7,0,0,9.002,.794,.647,.80,pi-.80,th=.057,n=14) if side>0 else arc(7,0,0,9.002,.802,.637,pi+.77,T-.77,th=.058,n=14)
            arc(7,5,0,9.002,.679,.806,pi+.93,T-.93,th=.042,n=9)
            self.spot(['正圈','西圈','后圈','东圈'][j],xyz(0,9.002,.0),6)
            if j==0:self.spot('圈沿',xyz(0,9.473,.067),8)
            # 正、背两面各有一结交带和心形双卷，向屏柱的一面铜版只见素框与侧圈。
            if j%2==0:
                for s in pair:
                    path(9,0,[(s*.128,6.492),(-s*.405,6.83),(-s*.514,6.946),(-s*.234,7.143),
                              (s*.462,7.499),(s*.505,7.538)],.059,.077,.044)
                    path(9,5,[(s*.466,6.646),(s*.311,6.833),(s*.214,6.992),(s*.344,7.154)],.041,.064)
                    path(9,0,[(s*.074,6.875),(s*.226,7.039),(s*.208,7.171),(s*.1,7.197),(s*.059,7.095),(s*.114,7.048)],.044,.06,.052)
                    path(9,0,[(s*.516,7.366),(s*.321,7.428),(-s*.11,7.687),(-s*.389,7.827)],.059,.077,.043)
                    path(9,1,[(0,7.651),(s*.104,7.823),(s*.267,7.896),(s*.314,7.781),(s*.189,7.744),(s*.16,7.816)],.046,.061)
                    path(10,0,[(0,9.887),(s*.132,9.794),(s*.216,9.851),(s*.225,9.997),
                              (s*.096,10.168),(-s*.096,10.399),(-s*.147,10.574),
                              (-s*.108,10.658),(0,10.596)],.047,.069,.047)
                    path(10,0,[(s*.205,9.83),(s*.141,9.918),(s*.082,9.925),(s*.082,9.857)],.042,.067,.05)
                    path(10,1,[(0,10.222),(s*.112,10.199),(s*.162,10.107),(s*.09,10.081)],.047,.074)
                path(10,5,[(-.172,10.884),(0,10.829),(.172,10.884)])
                if not j:
                    self.spot('交带',xyz(0,7.624,.065),9)
                    self.spot('双心',xyz(0,10.596,.064),10)
            for i in range(2):
                cy=11.862-i*.453
                self.jewel(10,5,xyz(0,cy,.043),[.121,.126,.115])
                path(10,0,[(0,cy),(0,cy-.209)],.059,.081)
                for s in pair:path(10,0,[(0,cy-.105),(s*.09,cy-.251),(s*.169,cy-.297)],.063,.072)
                self.jewel(10,1,xyz(0,cy-.266,.053),[.116,.192,.095])
            path(10,0,[(0,12.062),(0,11.855)],.054,.083)
    def top(self):
        self.shift()
        for m,a,b,r in [(4,12.01,12.121,.525),(1,12.121,12.404,.456),(5,12.404,12.546,.414),
                       (0,12.546,12.59,.431),(2,12.59,12.638,.366)]:
            self.slab(11,m,a,b,r,r)
        for j in range(4):
            self.shift(theta=j*pi/2)
            for s in pair:
                self.path(11,0,[(s*.044,12.468),(s*.175,12.491),(s*.275,12.382),(s*.24,12.215),
                        (s*.132,12.172),(s*.046,12.275),(s*.084,12.339),(s*.146,12.321)],.062,.116,.492)
                self.path(11,0,[(s*.295,12.474),(s*.361,12.246),(s*.426,12.079),
                              (s*.589,11.956),(s*.643,12.02)],.093,.138,.477)
                self.jewel(11,4,[s*.397,12.196,.464],[.134,.203,.133])
                self.jewel(11,1,[s*.267,12.047,.517],[.205,.202,.119])
            self.jewel(11,0,[0,12.047,.521],[.242,.237,.153])
        self.shift()
        self.spot('承珠卷叶',[0,12.049,.596],11)
        # 16 边内接的球钮，顶、底各另收极小平口。
        self.spindle(12,[(13.035+.465*sin(t),.47*cos(t),0)for t in np.linspace(-1.453,1.453,11)],16,.166)
        self.box(12,0,[0,13.492,0],[.103,.016,.103])
        self.spot('珠心',[0,13.035,0],12)
        self.spot('珠顶',[0,13.5,0],12)
    def pot(self,s):
        # 外盆在铜版中可看到全座，另一侧下部被阶前器掩去。前侧露土，四角卷出。
        key='外'if (self.side==0)==(s<0) else'内'
        base=V([s*(4.05 if key=='外' else 3.85),0.,0.])
        self.shift(base)
        self.slab(13,2,3.,3.112,1.067,.811)
        self.slab(13,5,3.112,3.159,1.035,.778)
        self.slab(13,1,3.159,3.605,.887,.628)
        self.slab(13,4,3.605,3.676,.976,.747)
        self.slab(13,2,3.676,3.715,.945,.704)
        for j in range(2):
            self.shift(base,j*pi)
            for k in range(-6,7):
                x=k*.13
                self.path(13,[5,0,4],[(x+.051,3.167),(x-.036,3.335),(x-.061,3.467),(x+.018,3.597)],
                    .102,.116,.664)
            for t in pair:
                self.jewel(13,4,[t*.859,3.386,.653],[.395,.397,.221])
                self.scroll2(13,[t*.836,3.374],.247,.24 if t>0 else pi-.24,t,.052,.096,.786,m=1,n=15)
                self.path(13,4,[(t*.808,3.687),(t*.857,3.585),(t*1.016,3.417),(t*1.109,3.282),(t*1.078,3.173)],
                          .064,.092,.739)
            self.rosette(13,[0,3.339,.738],.16,7,0,6)
            if not j:self.spot(key+'卷座',[-s*.837,3.383,.823],13)
        for j in range(4):
            self.shift(base,pi*j/2)
            for t in pair:
                self.path(14,4,[(t*.512,4.281),(t*.621,4.315),(t*.718,4.466),(t*.712,4.661),(t*.563,4.866)],
                          .09,.094,.226)
            self.rosette(15,[0,3.842,.679],.149,6,1,6)
            self.rosette(15,[0,4.97,.583],.118,5,0,6,-.1)
            for t in pair:
                self.path(15,0,[(0,4.903),(t*.113,4.841),(t*.191,4.743),(t*.111,4.649),(0,4.677)],.038,.082,.662)
                self.path(15,4,[(t*.082,4.976),(t*.262,4.934),(t*.272,4.85),(t*.211,4.831)],.041,.088,.593)
                for i in range(5):
                    h=i*.103
                    self.jewel(15,5,[t*(.386+.098*sin(i*pi/4)),4.87-h,.461],[.139,.119,.146])
            self.jewel(15,1,[0,4.695,.667],[.153,.206,.108])
        self.shift(base)
        self.spindle(14,[(3.694,.702,1),(3.841,.698,1),(4.029,.47,5),(4.104,.422,2),
                     (4.157,.453,4),(4.351,.565,1),(4.625,.676,0),(4.799,.641,4),
                     (4.948,.54,5),(5.041,.5,0),(5.162,.614,1),(5.248,.822,4),
                     (5.311,.938,1),(5.373,.947,0)],12,.163)
        self.ridge(14,2,4.123,.476,.055,.078,12)
        self.ridge(14,2,5.044,.542,.038,.072,12)
        self.ridge(14,1,5.382,.946,.063,.107,12)
        self.ridge(14,5,5.351,.859,.064,.121,12)
        self.box(14,13,[0,5.332,0],[1.165,.104,1.164])
        self.box(14,13,[0,5.336,0],[1.133,.103,1.126],turn(pi/4))
        self.spot(key+'盆花',[0,4.697,.718],15)
        self.spot(key+'盘口',[0,5.385,.941],14)
        self.spot(key+'盆足',[0,4.1,.461],14)
        self.straight(16,12,[0,5.284,0],[0,8.987,0],.157,.171)
        self.straight(16,11,[-.025,5.32,.04],[.036,8.882,.029],.117,.146)
        self.spot(key+'树干',[0,5.568,.11],16)
        # 枝、梢、叶分别从枝心起势。叶片顺叶脉折下，三层各有各的宽窄。
        def leaf(g,mat,A,C,D,w,phi):
            U=V(A);P=V(C);Q=V(D)
            x=turn(phi)@X
            self.straight(g,mat,U,P,w*1.03,w*.68,x,.023)
            self.straight(g,mat,P,Q,w*.738,w*.514,x,.021)
            self.straight(g,mat,P+.53*(Q-P),Q+.11*(Q-P),w*.352,w*.265,x,.011)
        phase=(s+1)*.325+self.side*.197
        for g,h,bands,tag in [
            (17,6.077,[(15,.862,-.193),(16,.956,.044),(13,.776,.306),(9,.494,.479)],'横叶'),
            (18,7.095,[(10,.493,-.09),(12,.612,.095),(9,.436,.315)],'中叶'),
            (20,8.994,[(10,.433,.068),(9,.335,.296),(5,.163,.436)],'顶叶')]:
            self.jewel(g,15,[0,h,0],[.35,.353,.344])
            for i,(n,w,rise)in enumerate(bands):
                for k,a in enumerate(ring(n,phase+i*.692)):
                    e=sin(a*4.56+k*.61+phase)
                    r=w*(1+.07*e)
                    A=at(a,.071,h+i*.025-.049)
                    C=at(a+.057*e,r*.622,h+.455*rise+.093+.063*e)
                    D=at(a-.094*e,r,h+rise+.084*cos(3*a+i))
                    m=[[14,15,16,14],[15,16,17,16],[16,17,18,16],[16,18,17,16]][i][(k+self.side)%4]
                    leaf(g,m,A,C,D,.22 if g==17 else .174 if g==18 else .148,a)
            self.spot(key+tag,[0,h,0],g)
        for i,(n,h,r)in enumerate([(13,8.269,.452),(12,8.51,.454),(11,8.74,.392),(9,8.939,.304)]):
            for j,a in enumerate(ring(n,phase*.5+i*.71)):
                # 干上分枝，短梗从上到下错开。每层单叶有弧脊、宽肩和下收的薄尖。
                e=sin(a*3+phase+.15);sw=.142*sin(3.413*(i+.4)+j*4.27+phase)
                A=at(a,.047,h+.019)
                C=at(a+sw,.56*r,h+.03*e)
                P=at(a+sw,r*.905,h-.161+.057*e)
                Q=at(a-sw*.3,r+.038*e,h-.329+.053*e)
                D=at(a-sw,r*(.914+.072*e),h-.508+.079*e)
                u=turn(a)@X
                m=[14,15,16,17,16,14,17][(2*j+3*i)%7]
                self.straight(19,14,A,C,.097,.094,u)
                self.straight(19,m,C,P,.141,.109,u)
                self.straight(19,m,P,Q,.16,.108,u)
                self.straight(19,m,Q,D,.1,.074,u)
                self.straight(19,m,.32*Q+.68*D,D+.41*(D-Q),.053,.051,u)
                self.straight(19,18 if m==16 else 16,P+.052*turn(a)@Z,Q+.049*turn(a)@Z,.025,.024,u)
        self.spot(key+'垂梢',[0,8.421,.432],19)
    def run(self,i):
        self.station(i);self.table();self.stand();self.feet();self.shaft();self.top()
        for s in pair:self.pot(s)
    def serialize(self):
        b,g,m,c,s,R=[np.array(r)for r in zip(*self.rows)]
        assert np.max(abs(np.linalg.det(R)-1))<1e-6 and np.max(abs(R@R.transpose(0,2,1)-I))<1e-6
        p=c-np.einsum('ijk,ik->ij',R,s)*.5
        q=Rotation.from_matrix(R).as_quat()
        q=np.where(q[:,3:]<0,-q,q)
        rows=[[int(t),int(j),int(k),tidy(r),tidy(w),tidy(x)]for t,j,k,r,w,x in zip(b,g,m,p,s,q)]
        out=dict(rows=rows,anchors=anchors,colors=palette,groups=groups,names=labels,features=self.keys,
                 marks=self.marks,profiles=self.shells,ranges=ranges,dimensions=dimensions,bounds=[4169,65,685,4241,88,703])
        return json.loads(json.dumps(out,ensure_ascii=False))
def assemble():
    check();u=Tower()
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
    print('PASS obelisk',len(g['rows']),Counter(r[0]for r in g['rows']),Counter(r[1]for r in g['rows']),len(g['features']))
if __name__=='__main__':main()
