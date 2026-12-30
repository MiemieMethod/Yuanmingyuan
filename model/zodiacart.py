"""海晏堂西池十二坐像。局部 +X 朝画面右，+Z 朝池心一侧，+Y 朝上。
身与器持参读铜版第十幅，首部以七件藏品图录为尺度锚，缺尺项单记推拟。
"""
from zodiacbase import *
import math,uuid,hashlib,struct,sys
from math import sin,cos,pi,sqrt,tau,hypot
from scipy.spatial.transform import Rotation
from collections import Counter
import shipdetail as ship
name='ymy_zodiac43'
model=tab/'zodiac.json'
lattice=tab/'zodiac-lattice.tsv'
origins=[[x+.5,float(y+1),z+.5]for x,y,z in (a['seat']for a in animals)]
layers=['座垫与衣摆','石袍','衣纹和滚边','袖与手','持物','冠颈','面与吻','眼口','耳角鬃须','座下花板','马口弧水']
palette={
 'quartz':['smooth_quartz','e5daca'],'pale':['quartz_block','f0e7dc'],'white':['white_concrete','e8e8df'],
 'pleat':['calcite','d0c6b9'],'fold':['smooth_sandstone','d3bd96'],'rim':['bone_block','e1ceab'],
 'old':['stripped_birch_wood','c5aa80'],'gray':['polished_diorite','bab6a8'],'shale':['light_gray_terracotta','8b7668'],
 'dark':['brown_terracotta','542f22'],'skin':['stripped_dark_oak_wood','4d2f24'],'bronze':['terracotta','8e553b'],
 'metal':['brown_concrete','67412c'],'hair':['black_terracotta','311e18'],'detail':['stripped_spruce_wood','775236'],
 'crest':['weathered_copper','51805c'],'ring':['waxed_exposed_copper','a4704e'],'lip':['stripped_mangrove_wood','713626'],
 'soot':['black_concrete','160f0d'],'brim':['stripped_acacia_wood','af6239'],'eye':['waxed_cut_copper','cb8a52'],
 'ray':['ochre_froglight','edca8e'],'tooth':['end_stone_bricks','dcc28e'],
 'water':['light_blue_stained_glass','69bfdc'],'ripple':['ice','b4e9f8'],'frost':['white_stained_glass','e5fbfb'],
 'stream':['packed_ice','77c6ed'],'foam':['snow_block','fbffff']}
def identity(i):return uuid.uuid5(ship.origin,'ymy1860/haiyan/dial/%05d'%i)
def v(a):return np.array(a,dtype='d')
def tidy(p):return np.round(p,8).tolist()
def unit(a):return v(a)/np.linalg.norm(a)
def rot(x=0,y=0,z=0):return Rotation.from_euler('xyz',[x,y,z],degrees=True).as_matrix()
def into(axis):
    Y=unit(axis)
    seed=v((0,0,1))if abs(Y[2])<.95 else v((0,1,0))
    X=unit(np.cross(Y,seed))
    return np.column_stack([X,Y,np.cross(X,Y)])
I=np.eye(3);ox=v([1,0,0]);oy=v([0,1,0]);oz=v([0,0,1])
def bound(rows):
    c=v([p for g,m,p,s,r in rows])
    h=v([abs(r)@(s*.5)for g,m,p,s,r in rows])
    return (c-h).min(axis=0),(c+h).max(axis=0)
def pack(rows,k):
    a=[]
    for g,m,c,s,r in rows:
        assert min(s)>.0008 and np.isfinite(s).all()
        q=Rotation.from_matrix(r).as_quat()
        if q[-1]<0:q=-q
        a.append([k,g,m,tidy(c-r@(s*.5)),tidy(s),tidy(q)])
    return a
class Art:
    def __init__(self):self.rows=[]
    def box(self,g,m,p,s,r=I):
        self.rows.append((g,m,v(p),v(s),r))
    def rod(self,g,m,a,b,w,d=None,pad=.004,roll=0):
        a=v(a);b=v(b);u=b-a
        r=into(u)
        if roll:r=r@rot(0,roll,0)
        self.box(g,m,(a+b)*.5,[w,np.linalg.norm(u)+pad*2,d if d is not None else w],r)
    def chain(self,g,m,p,w,d=None):
        for j,(a,b)in enumerate(zip(p,p[1:])):
            f=w[j] if isinstance(w,(list,tuple))else w
            self.rod(g,m,a,b,f,d,.16*f)
    def hoop(self,g,m,p,X,Y,a,b,n,w,d=None):
        path=[v(p)+v(X)*cos(t)+v(Y)*sin(t)for t in np.linspace(a,b,n+1)]
        self.chain(g,m,path,w,d)
        return path
    def disc(self,g,m,p,s,r=I,mode=3):
        # 交错矩形兼顾细件、体量与客户端负荷。
        steps={1:((1,1),),2:((1,.6),(.635,1)),3:((1,.47),(.814,.801),(.51,1)),4:((1,.395),(.895,.689),(.69,.891),(.386,1))}[mode]
        for j,(a,b) in enumerate(steps):self.box(g,m,p,v(s)*[a,1-j*.012,b],r)
    def bulge(self,g,m,p,s,r=I,level=2):
        # 水平切线自顶向下依次展开。
        p=v(p);s=v(s)
        if level==0:return self.box(g,m,p,s,r)
        self.disc(g,m,p,s*[1,.586,1],r,min(4,level+1))
        self.disc(g,m,p,s*[.809,.859,.821],r,min(3,level+1))
        self.disc(g,m,p,s*[.514,1,.52],r,1 if level==1 else 2)
        if level>=3:self.disc(g,m,p,s*[.944,.74,.942],r,3)
    def limb(self,g,m,a,b,w,d=None,mode=1):
        p,q=v(a),v(b);r=into(q-p)
        self.bulge(g,m,(p+q)*.5,[w,np.linalg.norm(q-p)+w*.32,d or w],r,mode)
    def fan(self,g,m,p,u,r,a,b,n,w,d=.026):
        for t in np.linspace(a,b,n):
            self.box(g,m,v(p)+u@v([sin(t)*r*.5,cos(t)*r*.5,0]),[w,r,d],u@rot(0,0,-t*180/pi))
    def merge(self,rows,T=I,p=(0,0,0)):
        for g,m,c,s,r in rows:self.box(g,m,T@c+p,s,T@r)
def collar(B,y,simple=False):
    for y0,z,d,m in [(y-.095,.094,.604,'pleat'),(y-.038,.102,.58,'pale'),(y+.005,.103,.524,'rim')]:
        B.disc(2,m,[0,y0,z],[d,.1,d*.929],rot(-9),3)
    if not simple:
        for j in range(9):
            t=-1.275+j*.314
            B.box(2,'fold',[.306*sin(t),y-.104-.066*cos(t),.065+.335*cos(t)],[.054,.064,.086],rot(y=t*180/pi,z=45))
def body(i):
    A=Art()
    box,rod,bulge,chain=A.box,A.rod,A.bulge,A.chain
    # 横身两腿和抬膝朝向按观看铜版时的左右区分。
    high=[-1,0,1,1,-1,0,-1,1,-1,1,0,-1][i]
    h=[1.805,1.828,1.831,1.84,1.804,1.804,1.868,1.86,1.795,1.89,1.86,1.835][i]
    feet=[]
    # 石座带收边。石袍接受上保留浅色阴影和薄薄压边。
    A.disc(0,'pleat',[0,.042,-.015],[2.062,.091,1.917],mode=3)
    A.disc(0,'quartz',[0,.093,-.015],[2.013,.044,1.863],mode=3)
    A.disc(0,'quartz',[0,.247,-.07],[1.77,.318,1.506],mode=3)
    A.disc(0,'pleat',[0,.197,.007],[1.844,.095,1.604],mode=3)
    bulge(0,'quartz',[0,.513,-.201],[1.227,.825,1.016])
    # 腰身微后仰，左右领片一上一下。
    A.disc(1,'pleat',[0,.874,-.082],[.964,.776,.782],rot(6),3)
    A.disc(1,'quartz',[0,1.222,-.038],[.969,.795,.806],rot(5),4)
    A.disc(1,'pale',[0,1.476,.011],[1.091,.367,.749],rot(4),3)
    A.disc(1,'quartz',[0,1.659,.024],[.824,.23,.652],rot(6),3)
    A.disc(1,'white',[0,1.75,.04],[.633,.175,.581],rot(3),3)
    for s in (-1,1):
        if high==s:
            kx=.414*s
            ky=1.07 if i in (0,4,8,11)else .965
            A.limb(0,'quartz',[s*.493,.368,-.13],[kx,ky,.581],.637,.633,2)
            bulge(0,'pale',[kx,ky-.071,.597],[.592,.584,.545],rot(-16),2)
            A.limb(0,'quartz',[kx,ky-.053,.626],[s*.567,.224,.838],.558,.486,2)
            foot=[s*.582,.216,.94]
            for j in (-1,0,1):
                dx=.118*j
                chain(2,'pale'if j else'pleat',[[kx+dx,ky+.054,.835],[kx+dx+.053*s,.805,.941],[s*.531+dx,.333,1.025],[s*.616+dx,.189,1.079]],.035,.032)
            bulge(0,'white',foot,[.492,.22,.502],rot(0,13*s,0),1)
        elif i==5:
            # 蛇像两腿屈于身前，袍摆下缘并排后垂。
            A.limb(0,'quartz',[s*.44,.522,-.21],[s*.441,.707,.497],.697,.753,2)
            A.limb(0,'pale',[s*.444,.827,.529],[s*.489,.242,.833],.608,.588,2)
            foot=[s*.511,.215,.966]
            bulge(0,'quartz',foot,[.638,.229,.625],rot(0,8*s),2)
            for t in (-.141,.084):
                chain(2,'pleat',[[s*.408+t,.735,.845],[s*.501+t,.365,1.028],[s*.503+t,.208,1.19]],.036)
        else:
            ky=.449 if i!=1 else .489
            A.limb(0,'quartz',[s*.413,.472,-.296],[s*.789,ky,.331],.63,.677,2)
            A.limb(0,'pale',[s*.829,ky,.379],[-s*.231,.351,.72],.55,.483,2)
            bulge(0,'pleat',[s*.724,.408,.388],[.654,.552,.693],rot(2,15*s,11*s),1)
            foot=[-s*.212,.271,.762]
            bulge(0,'white',foot,[.617,.248,.29],rot(5,-26*s),1)
            for j in range(3):
                dy=j*.094
                chain(2,'quartz'if j else'pleat',[[s*.865,.4+dy,.629],[s*.537,.319+dy,.805],[s*.122,.29+dy,.919]],.034)
        feet.append(foot)
    if i in (0,3,6,8,11):
        for j,p in enumerate([
          [[-.234,1.701,.227],[-.118,1.571,.344],[.014,1.425,.376]],
          [[.248,1.681,.257],[.134,1.558,.355],[.018,1.42,.398],[-.182,1.292,.358],[-.369,1.218,.234],[-.43,1.086,.137]]]):
            chain(2,'pleat',p,.089,.071)
            chain(2,'pale',[v(a)+[.018*(-1 if j else 1),.004,.031] for a in p],.038,.029)
    elif i==10:
        rod(2,'rim',[.015,1.679,.336],[.066,.68,.337],.051,.072)
        for j in range(6):bulge(2,'shale',[.027+.006*j,1.544-.132*j,.398],[.063,.056,.065],level=0)
    elif i==4:
        for j in range(3):
            y=1.73-.106*j
            chain(2,'pleat'if j==0 else'pale',[[-.33,y,.191],[.04,y-.234,.389],[.512,y-.361,.303],[.631,y-.312,.116]],.136,.066)
    for n in range(2):
        y=.842+n*.117
        chain(2,'pale',[[-.427,y,.143],[-.182,y-.072,.313],[.148,y-.091,.33],[.446,y+.046,.167]],.047,.056)
    collar(A,h,i in (0,3,6,8,10,11))
    A.disc(1,'pleat',[0,h-.025,.082],[.48,.116,.468],mode=3)
    return A,h
def sleeves(i,A,h):
    # 点位依第十幅的各手势。杆件名称无据的只留形，签文和导览另释。
    hands=[
      [(-.38,1.47,.708),(.065,1.11,.678)],
      [(-.013,1.08,.797),(.292,1.352,.64)],
      [(-.514,.704,.716),(.384,1.228,.783)],
      [(.021,.958,.768),(.344,1.156,.73)],
      [(-.457,1.239,.685),(.794,.26,.527)],
      [(-.082,1.304,.866),(.183,1.298,.869)],
      [(-.352,1.107,.81),(.587,.712,.524)],
      [(-.139,1.049,.786),(.201,1.116,.776)],
      [(-.545,1.265,.722),(.331,1.201,.708)],
      [(-.06,1.009,.756),(.478,.826,.591)],
      [(-.529,.707,.327),(.481,1.218,.695)],
      [(-.161,1.156,.761),(.097,1.057,.805)]
    ][i]
    box,rod,bulge,chain=A.box,A.rod,A.bulge,A.chain
    for u,hand in enumerate(hands):
        hand=v(hand);s=-1 if u==0 else 1
        behind=(i==4 and s>0)or (i in(2,10)and s<0)
        start=v([s*.395,1.49,.023]);elbow=v([s*.666,1.046,.226])
        if behind:elbow=v([s*.66,.973,.077])
        if i in (3,7,11):elbow[1]-=.13
        if i==5:elbow[2]+=.131
        if i==10 and s<0:elbow[0]=-.63
        unit0=unit(hand-elbow)
        wrist=hand-.104*unit0
        A.limb(3,'quartz',start,elbow,.48,.453,2)
        bulge(3,'quartz',elbow,[.436,.498,.432],rot(-5,-16*s,9*s),1)
        A.limb(3,'pale',elbow,wrist,.383 if behind else .464,.454,2)
        # 从肩头到袖缘的一条折线和肘后回折。
        chain(2,'pale',[start+[s*.182,.103,.041],elbow+[s*.204,.122,.066],elbow+[s*.133,-.124,.15]],.052)
        for j in (0,1):
            a=elbow+(wrist-elbow)*(.55+.24*j)
            A.disc(3,'pleat' if not j else'rim',a,[.463,.049,.49],into(unit0),3)
        bottom=wrist-.024*unit0
        if i==5:
            A.limb(3,'quartz',bottom,hand+unit0*.15,.498,.446,2)
            A.disc(3,'pleat',hand+unit0*.034,[.517,.036,.458],into(unit0),3)
            continue
        A.disc(3,'quartz',bottom,[.423,.105,.431],into(unit0),3)
        A.disc(3,'fold',bottom+unit0*.055,[.294,.021,.309],into(unit0),2)
        A.limb(3,'white',bottom,hand,.174,.202,1)
        bulge(3,'quartz',hand,[.181,.202,.214],rot(0,-14*s,16*s),1)
        for j in (-1,0,1):
            offset=[.053*j,-.024,.086]
            if behind:offset=[.041*j,-.075,.064]
            box(3,'pale',hand+offset,[.043,.093,.067],rot(11,0,-8*s))
        rod(3,'pale',hand+[-s*.083,.007,.018],hand+[-s*.043,.075,.103],.069)
    a,b=map(v,hands);g=4
    if i==0:
        A.rod(g,'rim',a+[-.242,.205,0],b+[.125,-.101,0],.168,.052)
        A.rod(g,'pale',a+[-.283,.169,.038],b+[.109,-.152,.025],.036,.027)
    elif i==1:
        chain(g,'rim',[a,b,b+[.247,.15,.104],b+[.35,.151,.123],b+[.525,.044,.156],b+[.793,-.277,.252]],.061)
        chain(g,'quartz',[b+[.014,.004,.044],b+[.248,.09,.138],b+[.352,.087,.168],b+[.733,-.297,.266]],.046)
    elif i==2:
        rod(g,'pleat',a+[-.101,0,0],a+[.301,-.012,.019],.048,.065)
    elif i==3:
        # 展扇。细骨间各置一扇面，依图不加题字。
        o=a+[.02,-.035,.08];u=rot(-7,0,-10)
        start,end=-.912,.91
        for j in range(8):
            v0=start+(end-start)*(j+.5)/8
            R=u@rot(0,0,-math.degrees(v0))
            for l,w,r in [(0,.109,.451),(1,.166,.701)]:
                box(g,'pale'if j%2 else'quartz',o+R@v([0,r,0]),[w,.252,.029],R)
        A.fan(g,'fold',o+[0,0,.02],u,.827,start,end,9,.024,.038)
        A.hoop(g,'rim',o,u@ox*.831,u@oy*.831,pi/2-end,pi/2-start,8,.023)
        bulge(g,'old',o,[.088,.084,.069],level=1)
    elif i==4:
        rod(g,'quartz',a,a+[0,.118,0],.068)
        A.bulge(g,'pale',a+[0,.155,0],[.129,.118,.122],level=1)
        rod(g,'quartz',b,b+[.165,-.083,.062],.122,.082)
    elif i==6:
        p=a+[.409,.387,0];q=a+[-.22,-.211,0]
        rod(g,'fold',p,q,.071,.063)
        rod(g,'quartz',p,p+[-.112,-.123,0],.132,.11)
    elif i==7:
        rod(g,'rim',[-.841,1.368,.663],b+[.109,-.06,.066],.074,.064)
        rod(g,'quartz',[-.87,1.38,.657],[-.671,1.328,.692],.12,.088)
    elif i==8:
        p=b+[-.566,-.958,.21];tip=b+[.435,1.057,-.019]
        rod(g,'rim',p,b,.053);rod(g,'rim',b,tip,.045)
        rod(g,'shale',p,p+[.063,.162,-.031],.062)
        c=a+[.008,.112,.018]
        A.hoop(g,'rim',c,ox*.171,oy*.171,0,tau,15,.038)
    elif i==9:
        rod(g,'quartz',a,a+[.038,.193,.025],.081)
        A.bulge(g,'pale',a+[.04,.21,.032],[.137,.112,.139],level=1)
    elif i==10:
        top=b+[.162,.924,.092]
        rod(g,'old',b+[-.162,-1.059,.183],b,.056)
        rod(g,'old',b,top,.057)
        for s in (-1,1):
            chain(g,'rim',[top-[0,.014,0],top+[s*.157,.107,0],top+[s*.183,.321,-.036]],.056)
        rod(g,'rim',top,top+[.015,.37,-.016],.071,.041)
        bulge(g,'quartz',top,[.149,.139,.11],level=1)
    elif i==11:
        stem=a+[.011,0,.082]
        q=stem+[-.418,.797,-.106]
        rod(g,'rim',q,b+[.185,-.731,.11],.054)
        for s in (-1,1):rod(g,'pleat',q,q+[s*.087,-.188,-.034],.049,.034)
        p=a+[.732,.474,-.044];r=a+[-.583,-.408,.087]
        chain(g,'rim',[p,p+[-.173,-.124,.03],a+[.286,.307,.039],a,a+[-.401,-.118,.084],r],.046)
        rod(g,'old',p,r,.014)
    return A
def head(i):
    # 七件近照见资料152文件220页。测量数据单列，局部先按可辨轮廓制模，再统一对齐高度。
    A=Art();g=6;u=8;l=7
    box,bulge,rod,chain=A.box,A.bulge,A.rod,A.chain
    m='metal';d='dark';c='detail';e='bronze';ink='soot'
    def soft(p,s,r=I,col=m,lv=2):bulge(g,col,p,s,r,lv)
    def cord(mat,P,w):chain(u,mat,P,w)
    def eye(s,x,y,z,r=.057,angle=48,slant=0,angry=0):
        loc=v([s*x,y,z])
        R=rot(slant,angle*s,angry*s)
        # 眼窝、外眦、瞳面和极小的反光。
        def patch(g,col,o,size,T=I):
            box(g,col,loc+R@v(o)*r,v(size)*r,R@T)
        patch(l,d,[0,0,-.58],[2.27,1.51,1.57])
        patch(l,'ring',[0,.041,.187],[1.756,1.313,.244])
        patch(l,'bronze',[0,.031,.262],[1.322,1.58,.173])
        patch(l,ink,[-.174*s,.011,.372],[.976,1.282,.142])
        patch(l,ink,[-.174*s,.08,.39],[1.306,.704,.131])
        patch(l,'ray',[-.371*s,.314,.494],[.332,.336,.174])
        for j in (-1,1):
            patch(l,c if j>0 else m,[s*1.028,j*.359,-.031],[1.18,.408,.435],rot(z=-j*s*19))
            patch(l,'detail',[-s*.713,j*.706,-.09],[1.05,.316,.499],rot(z=j*s*22))
        patch(l,'dark',[0,.968,-.263],[1.68,.326,.591],rot(z=s*5))
    def slit(y,z,w,h=.063,bottom=.047,teeth=False):
        # 中央出水处留暗隙，唇缝和两侧弯起。
        box(l,ink,[0,y,z-.047],[w,h,.108])
        for s in (-1,1):
            rod(l,'hair',[s*w*.405,y,z],[s*w*.54,y+h*.46,z-.118],h*.79,.061)
            rod(l,'lip',[s*w*.477,y-h*.626,z-.014],[s*w*.472,y-.013,z-.127],.026,.052)
            if teeth:
                for j in (1,2,3):box(l,'tooth',[s*w*j*.119,y-h*.333,z+.009],[w*.093,h*.218,.017])
            rod(l,'bronze',[0,y-h*.517,z],[s*w*.437,y-h*.489,z-.02],.022,.041)
        box(l,'dark',[0,y-h*.543-bottom*.5,z-.076],[w*.877,bottom,.142])
        return v([0,y,z+.011])
    def nostril(s,x,y,z,width=.054,yaw=24,tilt=13):
        p=v([x*s,y,z]);R=rot(-tilt,yaw*s,24*s)
        box(l,'detail',p,[width*1.61,width*1.31,width*.83],R)
        box(l,'hair',p+R@oz*width*.445,[width,width*.653,width*.531],R)
        box(l,ink,p+R@oz*width*.61,[width*.571,width*.467,width*.348],R)
    def petal(s,p,k,width,thick=.1,turn=0,mat=c,fill=d):
        a,b=v(p),v(k)
        R=into(b-a)@rot(y=turn);q=R@ox;f=R@oz;mid=(a+b)/2
        A.limb(u,mat,a,b,width,thick,2)
        rod(u,fill,a*.71+b*.29+f*thick*.46,a*.23+b*.77+f*thick*.42,width*.517,thick*.298)
        for j in (-1,1):
            cord('bronze',[a+q*j*width*.248,mid+q*j*width*.414+f*thick*.31,b+q*j*width*.284],[.021,.017])
    def neck(t,b,a=.0,top=.0):
        for y,w,z in [(.076,.883,.014),(.191,.944,.018),(.305,1,.03)]:
            A.disc(5,d if y<.1 else m,[0,y,z+a],[b*w,.18,b*w*.938],rot(7),4)
        A.limb(5,m,[0,.18,a],[0,t,top],b*.926,b*.837,2)
    if i==0:
        neck(.49,.5,0,.013)
        soft([0,.546,.054],[.601,.619,.67],rot(22),m,3)
        A.limb(g,m,[0,.566,.104],[0,.29,.709],.373,.394,3)
        soft([0,.344,.424],[.397,.358,.438],rot(19),m)
        soft([0,.286,.649],[.289,.19,.279],rot(11),c)
        soft([0,.195,.582],[.268,.104,.281],rot(9),d,1)
        soft([0,.267,.774],[.152,.097,.082],rot(11),d,1)
        mouth=slit(.212,.746,.163,.027,.021)
        for s in (-1,1):
            eye(s,.221,.563,.381,.06,52,3,11)
            petal(s,[s*.196,.674,.005],[s*.379,1.019,-.166],.29,.147,-14*s,m,'hair')
            A.hoop(u,d,[s*.299,.843,-.021],ox*.074,oy*.094,.4,5.7,8,.021)
            nostril(s,.044,.275,.811,.032,25)
            cord(d,[[s*.061,.316,.771],[s*.126,.318,.681],[s*.171,.347,.545]],.018)
            for j in range(3):
                cord('detail',[[s*.131,.312-.032*j,.678],[s*(.208+j*.054),.304-.024*j,.766-.067*j]],.009)
    elif i==1:
        neck(.52,.539)
        soft([0,.607,.05],[.721,.685,.673],rot(15),m,3)
        soft([0,.546,.276],[.574,.54,.531],rot(25),m)
        soft([0,.408,.505],[.494,.381,.549],rot(12),m)
        soft([0,.381,.671],[.464,.228,.289],rot(8),c)
        soft([0,.237,.541],[.398,.173,.398],rot(8),d,1)
        mouth=slit(.264,.764,.354,.064,.047)
        for s in (-1,1):
            eye(s,.286,.635,.348,.061,53,4,-8)
            nostril(s,.161,.4,.782,.073,12)
            petal(s,[s*.272,.671,.013],[s*.669,.644,-.01],.168,.146,-2*s,m,'hair')
            cord('dark',[[s*.195,.85,.034],[s*.312,.995,-.067],[s*.468,1.072,-.118],[s*.642,.941,-.052],[s*.696,.879,.054],[s*.759,.942,.122]],[.166,.128,.095,.062,.033])
            cord(c,[[s*.254,.908,.019],[s*.337,1.043,-.042],[s*.494,1.104,-.094]],.024)
            for j in range(4):
                rod(u,c,[s*.083,.899,.187+j*.029],[s*(.115+.042*j),.881-j*.012,.192+j*.027],.023,.031)
        soft([0,.816,.245],[.294,.19,.29],rot(23),c,1)
    elif i==2:
        neck(.556,.76)
        soft([0,.596,.014],[.906,.83,.856],rot(11),m,3)
        soft([0,.511,.22],[.831,.595,.644],rot(12),m)
        A.limb(g,c,[0,.78,.373],[0,.616,.74],.262,.289,2)
        soft([0,.55,.674],[.333,.171,.221],rot(17),d)
        soft([0,.303,.447],[.542,.194,.598],rot(-6),m,1)
        mouth=slit(.401,.765,.503,.146,.068,True)
        for s in (-1,1):
            eye(s,.273,.722,.467,.077,42,5,15)
            petal(s,[s*.316,.826,-.073],[s*.49,1.037,-.235],.301,.118,-21*s,m,'hair')
            soft([s*.181,.492,.626],[.318,.196,.31],rot(0,12*s),c,1)
            nostril(s,.094,.573,.778,.067)
            rod(l,'tooth',[s*.188,.484,.748],[s*.174,.358,.771],.042)
            for j in range(3):
                t=.847-j*.103
                cord('hair',[[s*.411,t,.103],[s*(.424+.027*j),t-.065,.197],[s*.388,t-.072,.348]],.037 if j<2 else .024)
            for j in range(8):
                t=pi*(.06+j*.106)*s
                rod(u,c,[.39*sin(t),.356,.033+.386*cos(t)],[.419*sin(t),.152,.077+.43*cos(t)],.051,.069)
            cord('hair',[[0,.984,.237],[s*.19,.951,.254],[s*.261,.9,.274]],.044)
            cord('dark',[[0,.895,.362],[s*.108,.9,.354],[s*.204,.889,.346]],.047)
        rod(u,'hair',[0,.991,.239],[0,.836,.41],.051)
    elif i==3:
        neck(.447,.435)
        soft([0,.484,.052],[.56,.543,.62],rot(17),m,3)
        soft([0,.436,.249],[.491,.46,.476],rot(17),m,3)
        soft([0,.354,.397],[.382,.294,.323],rot(11),m,2)
        A.limb(g,m,[0,.556,.296],[0,.337,.563],.217,.22,2)
        soft([0,.311,.553],[.145,.075,.132],rot(12),d,1)
        mouth=slit(.268,.559,.196,.033,.029)
        for s in (-1,1):
            eye(s,.204,.49,.409,.055,52,-2,5)
            soft([s*.084,.31,.49],[.153,.106,.182],rot(6),c,1)
            petal(s,[s*.117,.655,-.038],[s*.213,1.167,-.373],.199,.147,-14*s,m,'hair')
            cord('metal',[[s*.178,.75,-.039],[s*.194,.916,-.143],[s*.225,1.112,-.278]],.031)
            nostril(s,.046,.313,.611,.026)
        rod(l,'hair',[0,.317,.611],[0,.266,.607],.019)
    elif i==4:
        neck(.508,.473)
        soft([0,.681,.011],[.735,.717,.723],rot(14),m,3)
        soft([0,.625,.45],[.44,.386,.605],rot(-6),c,2)
        soft([0,.781,.684],[.453,.286,.312],rot(-15),m,1)
        soft([0,.393,.488],[.428,.154,.57],rot(1),d,1)
        mouth=slit(.514,.789,.415,.098,.054,True)
        for s in (-1,1):
            eye(s,.27,.804,.337,.068,48,7,20)
            nostril(s,.131,.869,.804,.069,24)
            rod(u,'bronze',[s*.117,.861,.337],[s*.37,.991,.213],.091,.084)
            petal(s,[s*.257,.777,-.043],[s*.601,.941,-.294],.156,.085,-13*s)
            # 多叉角、额须和颊侧须依版画轮廓。
            cord('detail',[[s*.168,.918,-.035],[s*.236,1.137,-.097],[s*.337,1.304,-.223],[s*.461,1.382,-.306]],[.105,.084,.052])
            cord('bronze',[[s*.313,1.248,-.177],[s*.255,1.371,-.094],[s*.301,1.465,-.034]],[.056,.031])
            rod(u,c,[s*.231,1.128,-.101],[s*.381,1.203,-.002],.041)
            for j in range(3):
                cord(c,[[s*.238,.64-j*.079,.229],[s*(.462-.033*j),.601-.071*j,.117],[s*(.526-.059*j),.687-j*.153,-.095]],[.071,.037])
            cord(e,[[s*.174,.656,.741],[s*.432,.645,.81],[s*.596,.782,.678],[s*.704,.705,.594],[s*.717,.616,.567]],[.041,.037,.029,.021])
            cord(d,[[s*.096,.366,.621],[s*.131,.254,.641],[s*.062,.127,.594]],[.061,.038])
    elif i==5:
        for j in range(7):
            t=j/6
            a=.42-.123*t;z=.04+t*t*.169
            A.disc(5,m,[0,.107+j*.127,z],[a,.177,a*.953],rot(8),4)
            A.disc(5,c,[0,.106+j*.127,z],[a+.022,.03,a*.994],rot(7),4)
            if j in (1,2,3,4,5):
                for s in (-1,1):
                    cord('detail',[[s*a*.474,.152+j*.127,z],[s*a*.33,.116+j*.127,z+.335*a],[0,.112+j*.127,z+.481*a]],.017)
        soft([0,.987,.266],[.451,.427,.518],rot(15),m,3)
        A.limb(g,m,[0,1.012,.389],[0,.889,.723],.219,.308,2)
        soft([0,.889,.617],[.317,.153,.312],rot(8),m)
        mouth=slit(.862,.765,.176,.024,.026)
        for s in (-1,1):
            eye(s,.196,1.016,.443,.049,65)
            nostril(s,.067,.913,.75,.027,13)
            cord(d,[[s*.086,.864,.714],[s*.147,.849,.629],[s*.164,.864,.45],[s*.205,.911,.319]],.013)
    elif i==6:
        neck(.597,.539,-.066)
        soft([0,.677,-.019],[.689,.745,.752],rot(17),m,3)
        A.limb(g,m,[0,.751,.193],[0,.571,.848],.465,.425,3)
        A.limb(g,c,[0,.88,.153],[0,.617,.828],.252,.315,2)
        soft([0,.535,.868],[.384,.304,.388],rot(16),m,2)
        A.limb(g,d,[0,.414,.302],[0,.278,.896],.192,.306,2)
        soft([0,.304,.838],[.322,.191,.319],rot(11),m,1)
        mouth=slit(.406,.98,.292,.101,.046,True)
        for s in (-1,1):
            eye(s,.307,.763,.309,.063,57,0,13)
            petal(s,[s*.213,.928,-.055],[s*.463,1.117,-.333],.168,.12,-19*s,m,'hair')
            nostril(s,.14,.533,1.007,.082,23)
            soft([s*.207,.517,.171],[.243,.316,.322],rot(-20),d,1)
            for j in range(6):
                x=s*(.065+j*.046)
                cord('hair' if j%3 else 'skin',[[x*.8,.984,.093-j*.069],[x,1.045,-.151-j*.025],[x,1.019,-.337],[x+s*.037,.82,-.446],[x+s*.05,.516,-.46],[x+s*.029,.271,-.486],[x+s*.082,.113,-.592]],[.049,.073,.107,.117,.121,.083])
            for j in range(4):
                x=s*(.29+.023*j)
                cord('skin' if j%2 else 'dark',[[x*.773,.964,.113-j*.08],[x,.907,.042-j*.061],[x,.781,.131-j*.074],[x*.95,.694,.071-j*.07]],[.055,.04,.017])
    elif i==7:
        neck(.58,.463)
        soft([0,.673,.043],[.592,.643,.611],rot(23),m,3)
        A.limb(g,m,[0,.744,.186],[0,.393,.656],.374,.355,2)
        soft([0,.416,.55],[.347,.297,.419],rot(27),m)
        soft([0,.344,.676],[.238,.16,.234],rot(15),c,1)
        mouth=slit(.284,.71,.213,.039,.033)
        for s in (-1,1):
            eye(s,.233,.688,.354,.049,48,4,8)
            nostril(s,.081,.377,.769,.037)
            petal(s,[s*.194,.763,.029],[s*.531,.69,-.081],.153,.097,-19*s)
            cord(d,[[s*.167,.864,.022],[s*.231,1.059,-.109],[s*.278,1.172,-.322],[s*.306,1.177,-.537],[s*.296,1.151,-.623]],[.138,.102,.073,.038])
            for j in range(3):
                cord('skin',[[s*.064,.29,.516],[s*(.054+j*.024),.158,.542-j*.036],[s*.091,.033,.469-j*.047]],[.045,.023])
            for j in range(3):
                A.disc(5,c,[0,.127+j*.091,.019],[.45,.037,.421],rot(-4+j*2),3)
    elif i==8:
        neck(.477,.446,0,.041)
        soft([0,.643,.044],[.671,.702,.57],rot(2),d,3)
        soft([0,.688,.24],[.626,.498,.375],rot(2),c,3)
        soft([0,.538,.283],[.459,.293,.422],rot(12),m,2)
        soft([0,.451,.309],[.377,.206,.314],rot(4),c)
        mouth=slit(.485,.505,.337,.05,.044)
        for s in (-1,1):
            eye(s,.137,.719,.441,.055,23,7,-3)
            petal(s,[s*.298,.72,.023],[s*.451,.828,.035],.16,.118,-14*s,m,'hair')
            cord('ring',[[0,.817,.416],[s*.077,.857,.406],[s*.188,.849,.393],[s*.265,.799,.365]],.036)
            cord(d,[[s*.302,.767,.284],[s*.279,.61,.296],[s*.194,.452,.349]],.064)
            nostril(s,.051,.585,.504,.03,20)
        A.limb(l,'detail',[0,.758,.409],[0,.611,.507],.094,.075,1)
    elif i==9:
        neck(.537,.421)
        soft([0,.723,.024],[.504,.558,.534],rot(-11),m,3)
        A.limb(g,m,[0,.287,-.031],[0,.764,.122],.413,.487,2)
        for j in range(4):
            x=-.204+.131*j
            soft([0,.978-(j-2)**2*.019,x],[.109,.263,.146],rot(19),e,1)
        for s in (-1,1):
            eye(s,.209,.78,.208,.056,57,5,9)
            for j in range(4):
                p=v([s*.153,.337+j*.069,.143])
                rod(5,d,p,p+[s*.059,-.113,-.094],.033)
            soft([s*.061,.427,.233],[.112,.263,.097],rot(9),e,1)
        for k in range(3):
            box(6,c,[0,.684+k*.008,.317+k*.096],[.293-k*.074,.134-.03*k,.133],rot(-4+9*k))
            box(6,'bronze',[0,.545-k*.019,.292+k*.081],[.215-.036*k,.076-.008*k,.096],rot(12))
        mouth=slit(.582,.463,.137,.049,.018)
    elif i==10:
        neck(.475,.496)
        soft([0,.629,.079],[.645,.642,.646],rot(11),m,3)
        soft([0,.535,.32],[.527,.456,.51],rot(19),m,2)
        soft([0,.503,.556],[.341,.235,.361],rot(2),c,2)
        soft([0,.335,.453],[.318,.144,.419],rot(6),m,1)
        soft([0,.567,.704],[.205,.112,.141],rot(4),d,1)
        mouth=slit(.396,.685,.266,.055,.029)
        for s in (-1,1):
            eye(s,.223,.685,.418,.062,38,5,1)
            cord(c,[[s*.241,.78,-.065],[s*.401,.871,.029],[s*.502,.78,.056],[s*.476,.57,.152]],[.136,.148,.091])
            petal(s,[s*.453,.778,.055],[s*.404,.52,.187],.196,.08,-12*s,d,'hair')
            nostril(s,.063,.579,.768,.037)
            rod(l,'tooth',[s*.089,.423,.695],[s*.089,.381,.695],.023)
    elif i==11:
        neck(.446,.637)
        soft([0,.62,-.008],[.752,.727,.734],rot(13),m,3)
        soft([0,.614,.316],[.583,.435,.647],rot(-15),c)
        A.limb(g,m,[0,.639,.431],[0,.728,.738],.229,.344,3)
        soft([0,.752,.765],[.383,.201,.235],rot(-14),c)
        soft([0,.454,.422],[.477,.191,.612],rot(-1),m,2)
        mouth=slit(.586,.737,.41,.104,.036,True)
        for s in (-1,1):
            eye(s,.296,.725,.296,.064,61,0,8)
            nostril(s,.096,.771,.865,.075,6)
            petal(s,[s*.246,.862,.084],[s*.479,.307,-.182],.303,.127,-7*s,m,'skin')
            cord('bronze',[[s*.242,.913,.112],[s*.359,.882,.184],[s*.431,.761,.19],[s*.435,.522,.061],[s*.448,.297,-.107]],[.076,.068,.051,.039])
        for j in range(3):
            x=.127-j*.009
            A.hoop(6,'bronze',[0,.72,.724-j*.049],ox*(x+.049),oy*x,.1,pi-.1,8,.023)
    return A,mouth
head_h=[.6,.862,.638,.9,1.084,1.196,.786,.937,.914,.785,.749,.66]
def fit(i):
    A,mouth=head(i)
    pts=animals[i]['measuredCm']
    ht=head_h[i]
    if pts['height']:assert abs(pts['height']/50-ht)<1e-8
    before=bound(A.rows);dim=before[1]-before[0]
    # 约束藏品高度及可查的首长。各件始终为正交箱，保留旋转角，无剪切。
    x=np.ones(3)*(ht/dim[1])
    if pts['length']:x[2]=pts['length']/50/dim[2]
    def scaled():
        return [(g,m,p*x,s*np.linalg.norm(r*x[:,None],axis=0),r)for g,m,p,s,r in A.rows]
    for j in range(14):
        lo,hi=bound(scaled());d=hi-lo
        x[1]*=ht/d[1]
        if pts['length']:x[2]*=pts['length']/50/d[2]
    final=scaled()
    lo,hi=bound(final);d=hi-lo
    assert abs(d[1]-ht)<1e-6 and (not pts['length']or abs(d[2]-pts['length']/50)<1e-6)
    return final,mouth*x,lo,hi
def plaque(i):
    # 斜列石座下的连续花板。取第十幅北排可辨的切角、回纹与四向卷草。
    A=Art();g=9
    a=3/sqrt(2)
    for m,y,p,w,h,d in [('pleat',-1.607,2.78,a*2,2.032,.388),('quartz',-1.591,2.992,a*2-.136,1.952,.093),('pleat',-.532,2.719,a*2,.211,.817),('pale',-.391,2.855,a*2,.103,.706),
      ('rim',-.617,2.965,a*2,.069,.511),('gray',-2.656,2.951,a*2,.167,.46),('white',-2.531,3.032,a*2,.098,.309)]:
        A.box(g,m,[0,y,p],[w,h,d])
    A.box(g,'pale',[-a+.023,-1.579,3.017],[.186,1.913,.206])
    if (i<2 and i%2)or i in (10,):
        A.box(g,'pale',[a-.012,-1.593,3.028],[.158,1.913,.186])
    # 八段框，内缘一点收腰。
    def frame(m,w,h,t,z,stroke):
        pts=[[-w+t,h],[w-t,h],[w,h-t],[w,-h+t],[w-t,-h],[-w+t,-h],[-w,-h+t],[-w,h-t],[-w+t,h]]
        A.chain(g,m,[[x,y-1.59,z]for x,y in pts],stroke,.142)
    frame('pleat',1.47,.744,.258,3.067,.098)
    frame('pale',1.379,.658,.232,3.097,.062)
    for s in (-1,1):
        for t in (-1,1):
            motif=[[.013,.424],[.472,.511],[.812,.532],[.971,.421],[.862,.293],[.731,.364]]
            A.chain(g,'rim' if i%2 else'pleat',[[s*x,-1.59+t*y,3.085] for x,y in motif],.083,.115)
            A.chain(g,'white',[[s*.852,-1.59+t*.318,3.101],[s*1.114,-1.59+t*.219,3.092],[s*1.127,-1.59,3.085]],.088,.107)
        A.box(g,'rim',[0,-1.59+.45*s,3.091],[.163,.161,.147],rot(z=45))
        A.box(g,'pale',[1.101*s,-1.59,3.112],[.231,.191,.147],rot(z=45))
    return A
def jet_target(i):
    # 口沿、花盘和中央独喷均不改动。实物水压未见记录。
    return v([3864.52,74.37,648.5+(-1 if i%2 else 1)*(1.08+.281*(i//2))])
def jet_point(p,q,t,apex):
    return p*(1-t)+q*t+4*apex*t*(1-t)*oy
def arc_data(i,p):
    q=jet_target(i)
    length=np.linalg.norm((q-p)*[1,0,1])
    # 矢高取水平距和铜版线形的近似量，刻意不据斜视图反推管路压力。
    apex=1.32 if i==6 else .768+.03*length
    T=sqrt(8*apex/19.62)
    return dict(start=tidy(p),end=tidy(q),apex=round(apex,7),duration=round(T,7))
def arc_build(i,arc):
    B=Art()
    p,q=v(arc['start']),v(arc['end'])
    path=[jet_point(p,q,t,arc['apex'])for t in np.linspace(0,1,43)]
    origin=v(origins[i])
    for j,(a,b) in enumerate(zip(path,path[1:])):
        width=.042+.00093*j
        B.rod(10,'water' if j%4 else'ripple',a-origin,b-origin,width,width,.008)
        if j%3==1 and j>=4:
            B.rod(10,'frost',a-origin+oy*width*.508,b-origin+oy*width*.494,.019,.016)
        if j>23 and j%2==0:
            B.box(10,'ripple',a-origin+v([.046*cos(j),-.016*(j-23),.086*sin(j)]),[.033,.037,.032])
    for j in range(9):
        a=j*tau/9
        B.box(10,'frost',q-origin+v([.151*cos(a),.047*sin(3*a),.151*sin(a)]),[.063,.137,.064],rot(34*sin(a),0,34*cos(a)))
    return B
def setout():
    out=[];spec=[];streams=[]
    for i,r in enumerate(animals):
        check()
        A,h=body(i)
        sleeves(i,A,h)
        first,mouth,lo,hi=fit(i)
        M=Art()
        # 身向池前，首再微转，水口近似向着花池。角度是按座心至花心校正的模型值。
        p=v(origins[i]);q=jet_target(i)
        az=math.degrees(math.atan2(p[0]-q[0],q[2]-p[2]))
        B=rot(y=-([112,67,118,68,128,60,119,63,124,57,123,61][i]))
        H=rot(y=-az)
        M.merge(A.rows,B)
        shift=B@v([0,h-.045-lo[1],.092])
        M.merge(first,H,shift)
        spout=H@mouth+shift+p
        M.merge(plaque(i).rows,rot(0,-45 if i%2 else -135))
        arc=arc_data(i,spout)
        streams.append(arc)
        if i==6:M.merge(arc_build(i,arc).rows)
        s=list(bound([t for t in M.rows if t[0]<=8]))
        info=dict(name=r['name'],branch=r['branch'],azimuth=round(az,5),mouth=tidy(spout),height=round(float(hi[1]-lo[1]),7),
            depth=round(float(hi[2]-lo[2]),7),breadth=round(float(hi[0]-lo[0]),7),measuredCm=r['measuredCm'],base=tidy(shift+p),bounds=[tidy(t+p) for t in s],
            count=len(M.rows),headCount=len(first),layers=dict(Counter(q[0]for q in M.rows)))
        spec.append(info)
        out.extend(pack(M.rows,i))
    return dict(anchors=origins,rows=out,colors=palette,layers=layers,figures=spec,arcs=streams)
def test_vectors(g):
    lines=[]
    for i,(k,a,m,p,s,q)in enumerate(g['rows']):
        corners=ship.corner(p,s,q)
        lines.append(' '.join([str(identity(i)),'minecraft:'+palette[m][0],*[str(z)for z in origins[k]],'0',*(f'{t:.8f}'for t in corners.ravel())]))
    return '\n'.join(lines)+'\n'
def save():
    check();directory.mkdir(exist_ok=True,parents=True)
    g=setout()
    keep(model,g)
    keep(directory/'features.json',{k:g[k]for k in ('anchors','figures','arcs','colors','layers')})
    lattice.write_bytes(test_vectors(g).encode('ascii'))
    for q in g['figures']:
        print(q['name'],q['count'],q['headCount'],round(q['height'],4),round(q['depth'],4),np.round(q['mouth'],4))
    print('PASS zodiac figures',len(g['figures']),len(g['rows']),sum(q['headCount'] for q in g['figures']))
if __name__=='__main__':save()
