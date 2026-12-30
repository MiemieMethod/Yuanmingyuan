"""大水法双塔。以各自池心作局部原点。层界、水口、弧束、低座各自有可回读的索引。"""
from spirebase import *
import numpy as np,sys,uuid,itertools
from math import pi,sin,cos,sqrt,atan2,hypot
from scipy.spatial.transform import Rotation
from fountain import X,Y,Z,I,T,V,unit,frame,turn,mid,ring,tidy,fingerprint,ship
from hunt import Hunt,rot,curve
ns='ymy_spires51'
def ident(i):return uuid.uuid5(uuid.NAMESPACE_URL,'ymy:spires:51:'+str(i))
palette=[
    ['smooth_quartz','e8e2d5'],['quartz_pillar','e7dfca'],['bone_block','d8cead'],
    ['smooth_sandstone','d7c092'],['cut_sandstone','c5aa79'],['polished_diorite','b9b5a9'],
    ['calcite','e4deda'],['white_terracotta','d2aa94'],['polished_andesite','8a8581'],
    ['light_gray_terracotta','816858'],['tuff','686860'],['stone','767570'],
    ['chiseled_quartz_block','cac7b9'],['waxed_exposed_copper','985f40'],['gold_block','e7bf63'],
    ['waxed_weathered_copper','547f71'],['dark_prismarine','38575b'],
    ['light_blue_stained_glass','65accc'],['packed_ice','a0cfe6'],['ice','8bc4dc'],['white_stained_glass','dbf5f6'],
    ['snow_block','f2fafc'],['prismarine_bricks','72b1ab'],['smooth_basalt','4c4b4a']]
groups=['石台与挑沿','内收角框','游鱼与鳞片','礁石和波纹','卷叶与贝壳','角兽吐口','十层方身','斜格嵌板','层缘与垂头','顶花与卷草',
        '小管莲托','大管仰瓣','小管直水','大管直水','塔顶弧水','角兽口水','逐层溢水']
layers=['身','纹','管','直','顶','溢']
labels=[s+k for s in '西东' for k in layers]
anchors=[[float(x)+.5,69.,644.5]for x in ORIGINS for _ in layers]
dimensions=[[10.,32.],[12.,32.],[32.,6.],[32.,13.],[22.,34.],[16.,29.]]*2
ranges=[2.0,1.0,1.42,1.51,1.94,1.04]*2
def half(y):return 2.64-(y-6)*.087
def radial(a,l,y):return V([sin(a)*l,y,cos(a)*l])
class Tower(Hunt):
    def __init__(self):
        self.rows=[];self.keys={};self.streams=[];self.sockets=[];self.floors=[];self.south=[];self.petals=[]
        self.building=0;self.select(0)
    def select(self,layer,face=0):
        self.side=6*self.building+layer
        self.base=V(anchors[self.side]);self.A=turn(face*pi/2)
    def datum(self,name,p):
        self.keys['西东'[self.building]+name]=tidy(self.world(p))
    def slab(self,g,m,y,w,h,d=None):
        self.box(g,m,[0,y,0],[w,h,d or w])
    def band(self,g,m,x,y,z,w,h,d,angle=0):
        self.box(g,m,[x,y,z],[w,h,d],rot(angle,2))
    def path(self,g,m,points,z,d=.08,thick=.121):
        self.line(g,m,[[x,y,z]for x,y in points],d,thick,x=Z,extra=.02)
    def plinth(self):
        self.select(0)
        # 台脚、束腰、画石和重唇。台脚外皮不出七格方心。
        for y,w,h,m in [(.18,7,.36,5),(.424,6.94,.175,0),(.58,6.73,.19,2),(1.04,6.50,.81,3),
                           (1.50,6.65,.136,5),(1.64,6.86,.18,0),(1.82,7.12,.20,1),
                           (1.992,6.92,.17,8),(3.686,6.52,3.30,2),(5.354,6.69,.17,0),
                           (5.51,6.94,.185,5),(5.688,7.18,.198,0),(5.844,7.36,.16,2),(5.982,7.52,.15,0)]:
            self.slab(0,m,y,w,h)
        for f in range(4):
            self.select(0,f)
            for k in [-1,1]:
                self.band(0,1,3.022*k,3.665,3.20,.43,3.28,.224)
                self.band(0,5,2.795*k,3.69,3.271,.06,3.235,.105)
                self.band(0,6,2.926*k,3.68,3.307,.087,3.114,.075)
            self.band(0,5,0,3.69,3.26,5.24,2.87,.09)
            self.select(1,f)
            # 内角各收两折，窄色线和外白线分开。
            for x in (-1,1):
                for y in (-1,1):
                    for z,w,t,m in [(3.298,2.635,1.425,8),(3.365,2.705,1.482,0)]:
                        self.path(1,m,[(x*u,3.705+y*v)for u,v in [(0,t),(w-.39,t),(w-.25,t-.24),(w,t-.39),(w,0)]],z,.128 if m==8 else .16,.095 if m==8 else .115)
            self.waves(f);self.scroll(f)
        for f in range(4):self.mask(f)
    def waves(self,f):
        hand=1 if not self.building else -1
        if f:hand=1 if f%2 else -1
        def run(m,p,y=0,z=3.36,t=.125):self.path(3,m,[(hand*a,b+y)for a,b in p],z,.142,t)
        for j in range(3):
            run([6,2,0], [(-2.48,2.99),(-1.92,3.16),(-1.46,3.18),(-.7,2.92),(.17,2.7),(.82,2.8),(1.52,3.22),(1.99,3.25),(2.48,3.10)],j*.43-.125,3.358+j*.002,.109)
        for k in (-1,1):
            x=1.91*k
            run(6,[(x-.39*k,2.65),(x,2.78),(x+.17*k,3.12),(x+.08*k,3.25),(x-.13*k,3.19)],0,3.426,.123)
        for i,(x,y,d) in enumerate([(1.21,4.27,.74),(1.55,4.45,.52),(.82,4.35,.41),(-.14,2.91,.52),(.40,2.79,.74)]):
            self.band(3,8,x*hand,y,3.328,d*.54,d,.172,hand*(18 if i%2 else -23))
            self.band(3,2,(x+.079)*hand,y+.034,3.401,d*.4,d*.9,.123,hand*18)
        if f!=0:
            run(3,[(-2.4,4.2),(-1.74,4.43),(-1.34,4.24),(-.94,3.97),(-.52,4.04),(-.38,4.4),(-.66,4.5),(-.8,4.34)],0,3.365,.143)
            return
        # 版左鱼向右下，版右鱼向左下。均向园中轴。侧背只留礁石与浪纹。
        start=len(self.rows)
        for x,y,w,h,a,m,d in [(-1.52,4.33,.74,.20,30,0,.21),(-1.45,4.50,.59,.18,64,6,.20),(-1.2,4.36,.71,.24,-34,2,.23),
                               (-.89,4.16,.90,.45,-13,2,.315),(-.37,3.986,1.14,.68,-22,8,.31),
                               (-.25,3.98,1.06,.52,-23,2,.36),(.29,3.7,.66,.51,-26,0,.35),(.62,3.54,.42,.167,-4,2,.27),
                               (.18,3.397,.66,.18,19,6,.245),(-.68,4.496,.77,.136,16,0,.19)]:
            self.band(2,m,x*hand,y,3.495,w,h,d,hand*a)
        for j in range(3):
            for i in range(4-j%2):
                x=-1.046+.244*i+.113*(j%2);y=4.248-.318*(x+1)-j*.166
                self.band(2,5,x*hand,y,3.681,.15,.14,.11,hand*31)
        self.band(2,6,.34*hand,3.77,3.678,.224,.19,.1,hand*30)
        self.band(2,16,.372*hand,3.756,3.743,.114,.105,.091,hand*20)
        self.band(2,0,.4*hand,3.79,3.793,.04,.04,.048)
        eye=tidy(self.world([.372*hand,3.756,3.743]))
        self.south.append(dict(side=self.building,hand=hand,eye=eye,tail=tidy(self.world([-1.53*hand,4.49,3.54])),start=start,n=len(self.rows)-start))
        self.datum('鱼目',[.37*hand,3.767,3.765])
    def scroll(self,f):
        for k in (-1,1):
            self.path(4,2,[(x*k,6.06+y)for x,y in [(.2,.15),(.41,.51),(.7,.72),(1.04,.72),(1.49,.54),(1.98,.31),(2.33,.33),(2.46,.54),(2.33,.72),(2.12,.7)]],3.379,.26,.17)
            self.path(4,6,[(x*k,6.06+y)for x,y in [(.19,.06),(.55,.1),(.98,.43),(1.27,.4),(1.35,.23),(1.17,.17)]],3.468,.19,.156)
            self.band(4,1,k*2.597,6.38,3.366,.231,.611,.171,28*k)
        for j in range(-3,4):
            a=.267*j
            self.link(4,0 if j%2 else 3,[0,6.099,3.369],[.911*sin(a),6.19+.969*cos(a),3.283],.216,.241,x=Z)
        self.band(4,3,0,6.185,3.48,.33,.333,.265,45)
        self.band(4,0,0,6.207,3.601,.178,.178,.157)
    def mask(self,f):
        self.select(1,f+.5)
        self.band(5,5,0,6.177,4.69,.823,.593,.445)
        for k in (-1,1):
            self.band(5,2,.365*k,6.29,4.818,.236,.30,.219,18*k)
            self.band(5,6,.177*k,6.22,4.996,.436,.402,.324,20*k)
            self.band(5,8,.165*k,6.226,5.18,.137,.083,.087,25*k)
            self.band(5,2,.204*k,6.39,5.124,.358,.104,.179,22*k)
        self.band(5,2,0,6.065,5.12,.387,.261,.338)
        self.band(5,8,0,6.107,5.277,.155,.127,.154)
        self.band(5,10,0,5.963,5.206,.198,.09,.154)
        self.datum('角口%d'%f,[0,5.97,5.29])
        self.water(15,'兽',f,[[0,5.97,5.244],[0,5.874,5.55],[0,5.48,5.76],[0,4.81,5.924],[0,.025,6.13]],.111,5)
    def panel(self,j,y):
        # 在倾斜的框面求两组等距斜交线与收角六边形的交点。
        # y 为段底。斜率即每格侧收量，斜向石棂的外端不越过抹角。
        cy=y+.805;rad=half(cy);w=rad*.62-.07
        h=.586;q=min(.211,w*.34)
        def location(u,v,t):return [u,cy+v,half(cy+v)+t]
        B=rot(-np.degrees(np.arctan(.087)),0)
        self.box(7,5,location(0,0,.043),[w*2,.005+2*h,.11],B)
        self.box(7,3,location(0,-.04,.113),[2*w-.052,2*h-.128,.06],B)
        clip=[(1,0,w),(-1,0,w),(0,1,h),(0,-1,h),(1,1,w+h-q),(-1,1,w+h-q)]
        step=.396 if j<8 else .317
        bars=[]
        for slope in (-1,1):
            for z in range(-9,10):
                a,b=-100.,100.;v=z*step
                for u0,v0,k in clip:
                    t=u0+slope*v0
                    if t>0:b=min(b,(k-v*v0)/t)
                    elif t<0:a=max(a,(k-v*v0)/t)
                    elif v*v0>k:a,b=1.,0.
                if b-a<.084:continue
                r=.154+slope*.008
                self.link(7,0 if slope==1 else 2,location(a,slope*a+v,r),location(b,slope*b+v,r),.064,.055,x=Z)
                bars.append((slope,z))
        pts=[(-w,-h),(-w,h-q),(-w+q,h),(w-q,h),(w,h-q),(w,-h)]
        self.line(7,0,[location(a,b,.187)for a,b in pts],.099,.096,x=Z)
        # 侧边留出素地。格心暗点位置借斜线间距，不作可考的钉数。
        for j0 in range(-3,4):
            if abs(j0*step)+.102>=w:continue
            dx=j0*step
            self.box(7,9,location(dx,.5*step,.154),[.067,.068,.071],rot(45,2))
        return len(bars)
    def shaft(self):
        # 十道斜格，低处宽，顶段收至不到两格。内芯与四片素面相接，围住全部屏障。
        tilt=rot(-np.degrees(np.arctan(.087)),0)
        for j in range(10):
            y=6+j*2;upper=y+2;h=half(upper);m=half(y+1)
            self.select(0)
            self.slab(6,2,y+1,2*h,2.015)
            self.slab(8,5,upper-.223,2*h+.485,.225)
            self.slab(8,0,upper-.055,2*h+.581,.104)
            self.slab(8,1,upper+.028,2*h+.331,.074)
            self.datum('层线%d'%(j+1),[0,upper,h+.291])
            rec=dict(side=self.building,tier=j+4,y=y+69,r0=half(y),r1=h,bars=[],face=[])
            for d in range(4):
                self.select(0,d)
                self.box(6,2,[0,y+1,m-.148],[m*2,2.017,.325],tilt)
                self.link(6,0,[half(y)-.088,y,half(y)-.088],[h-.088,upper,h-.088],.253,.269,x=X)
                self.select(1,d)
                rec['face'].append(tidy(self.world([0,y+.805,half(y+.805)+.185])))
                rec['bars'].append(self.panel(j,y))
                # 每层压口下一排小垂纹，转角垂头在四面共用。
                count=[8,8,7,7,6,6,5,5,4,3][j]
                u=(2*h-.182)/count
                for t in range(count):
                    x=u*(t-(count-1)/2)
                    self.band(8,6 if t%2 else 3,x,upper-.274,h+.199,u*.738,.183,.134,0)
                    self.band(8,0,x,upper-.336,h+.213,u*.413,.178,.148,0)
                self.select(1,d+.5)
                p=h*sqrt(2)
                self.line(8,[2,0,1],[[0,upper-.25,p],[0,upper+.09,p+.171],[0,upper+.02,p+.337],[0,upper-.36,p+.527],[0,upper-.445,p+.802],[0,upper-.32,p+.887]],.208,.204,x=X)
                self.band(8,3,0,upper-.13,p+.356,.286,.159,.218)
                u0=p+.89
                leaf=V([0,upper-.305,u0])
                r1=(half(upper-2))*sqrt(2)+.74
                tail=V([0,upper-2.364,r1])if j else V([0,6.26,4.89])
                pnts=[leaf,[0,upper-.52,u0+.155],[0,upper-1.03,u0+.19],[0,upper-1.53,u0+.154],tail]
                self.water(16,'沿',4*j+d,pnts,.06,5)
            self.floors.append(rec)
        self.flower()
    def flower(self):
        # 立起的正面花头。外瓣展开，内瓣迭压花心。后片及弧水分向是补配。
        self.select(0)
        self.slab(9,2,26.497,.81,1.14)
        self.slab(9,13,26.38,1.28,.191)
        self.slab(9,13,27.242,.936,.392)
        self.slab(9,1,27.386,1.073,.152)
        for d in range(4):
            self.select(1,d+.5)
            self.line(9,[0,2,6],[[0,26,1.15],[0,26.15,1.31],[0,26.31,1.42],[0,26.09,1.65],[0,25.24,1.78],[0,24.90,1.99],[0,24.998,2.15]],.169,.19)
        self.select(0)
        # 同一正面花序，花心正朝南。花瓣三段渐收。
        for rad,n,z,off in [(1.495,12,.35,0),(.968,8,.567,pi/8)]:
            for j,a in enumerate(ring(n,off)):
                def p(q):return V([q*rad*sin(a),27.32+q*rad*cos(a),z+.163*q*q])
                u=.114 if n==8 else .143
                self.line(9,[2,0,6]if n==12 else[4,2,0],[p(.076),p(.499),p(.786),p(1)],.207,[3.67*u,2.85*u,1.41*u],x=Z,extra=.055)
                self.petals.append([self.building,n,j,tidy(self.world(p(1)))])
        for r,w,m in [(.367,.382,3),(.301,.565,0),(.229,.785,14)]:
            for a in (0,45):self.band(9,m,0,27.32,w,r*1.73,r*1.73,.23,a)
        self.datum('花心',[0,27.32,.91])
        for j,a in enumerate(ring(8)):
            # 分配在花头背后，最高点与水平射程不混用。分段加密顶段，按抛物线落回本池。
            ang=a+pi/8
            y=27.394
            P=V([.373*sin(ang),y,.373*cos(ang)])
            dest=radial(ang,8.92,.027)
            h=12.9+.842*cos(a*2)
            pts=[P*(1-t)+dest*t+Y*(4*h*t*(1-t))for t in [.0,.038,.08,.125,.168,.21,.25,.29,.335,.389,.46,.54,.63,.74,.86,1.]]
            self.water(14,'花',j,pts,.118,4)
    def water(self,g,kind,idx,points,width,layer):
        start=len(self.rows);previous=self.side;self.side=6*self.building+layer
        world=[tidy(self.world(p))for p in points]
        for j,(p,q)in enumerate(zip(points,points[1:])):
            w=width*(1-(j/max(1,len(points)-2))*.14)
            self.link(g,[18,19,18,17][j%4] if g in (14,15,16)else 18 if g==13 else 19,p,q,w,w*.852,extra=.024)
        self.streams.append(dict(side=self.building,key=kind,number=idx,group=g,start=start,n=len(points)-1,points=world))
        self.side=previous
    def works(self):
        self.select(2)
        for n,j,xi,zi in nozzles():
            # 喷管心与水下石脚同轴。小管八十处按两圈排布。近大管的小管避开全宽束腰。
            big=n==8
            index=j+(48 if n==32 else 0)
            t=11 if big else 10
            start=len(self.rows)
            p=V([xi,0,zi])
            def tile(m,y,w,h,r=0):self.box(t,m,p+Y*y,[w,h,w],turn(r))
            if big:
                for m,y,w,h in [(5,.125,.97,.25),(0,.335,.934,.19),(4,.712,.816,.57),(1,1.034,.936,.14),(3,1.233,.778,.29),(8,1.545,.619,.389),(2,1.85,.831,.24),(5,2.034,.935,.17),(0,2.18,1.065,.14),(3,2.36,.864,.235),(2,2.562,.638,.18),(13,2.926,.338,.60)]:
                    tile(m,y,w,h)
                for a in ring(8,pi/8):
                    self.link(11,2,p+radial(a,.378,1.992),p+radial(a,.361,1.38),.102,.128)
                    self.link(11,0,p+radial(a,.134,2.536),p+radial(a,.41,3.33),.225,.185)
                h=3.119;top=11.21
            else:
                for m,y,w,h in [(5,.11,.681,.22),(2,.354,.563,.34),(0,.577,.669,.134),(3,.755,.312,.263)]:
                    tile(m,y,w,h)
                for a in ring(4,pi/4):
                    self.link(10,2,p+radial(a,.075,.817),p+radial(a,.248,1.227),.156,.137)
                tile(13,.957,.203,.248)
                h=1.065;top=4.98
            tip=tidy(self.world(p+Y*h));foot=tidy(self.world(p))
            self.sockets.append(dict(side=self.building,ring=n,number=index,foot=foot,mouth=tip,start=start,n=len(self.rows)-start))
            # 向上的水束与卷回的细头分开。按约六尺折细管水高，非塔高实测。
            self.water(13 if big else 12,'大' if big else '小',index,[p+Y*h,p+Y*(top-.08)],.198 if big else .113,3)
            self.select(3)
            for a in [atan2(zi,-xi),atan2(zi,-xi)+pi]:
                q,w=(.208,.103) if big else(.119,.075)
                self.link(13 if big else 12,20,p+Y*(top-.112),p+radial(a,q*.626,top),w,w)
                if big:self.link(13,19,p+radial(a,q*.626,top),p+radial(a,q,top-.251),w*.793,w*.793)
            self.select(2)
    def serialize(self):
        b,g,m,c,s,R=[np.array(r)for r in zip(*self.rows)]
        assert np.max(abs(np.linalg.det(R)-1))<1e-6 and np.max(abs(R@R.transpose(0,2,1)-I))<1e-6
        p=c-np.einsum('ijk,ik->ij',R,s)*.5
        q=Rotation.from_matrix(R).as_quat()
        q=np.where(q[:,3:]<0,-q,q)
        rows=[[int(t),int(j),int(k),tidy(r),tidy(w),tidy(x)]for t,j,k,r,w,x in zip(b,g,m,p,s,q)]
        out=dict(rows=rows,anchors=anchors,colors=palette,groups=groups,names=labels,features=self.keys,streams=self.streams,
                 sockets=self.sockets,levels=self.floors,south=self.south,petals=self.petals,ranges=ranges,
                 dimensions=dimensions,bounds=[4123,65,624,4287,106,665])
        return json.loads(json.dumps(out,ensure_ascii=False))
def assemble():
    check()
    t=Tower()
    for k in range(2):
        t.building=k;t.plinth();t.shaft();t.works()
    out=t.serialize()
    assert len(out['streams'])==280 and len(out['levels'])==20 and len(out['sockets'])==176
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
    print('PASS spires',len(g['rows']),Counter(r[0]for r in g['rows']),Counter(r[1]for r in g['rows']))
if __name__=='__main__':main()
