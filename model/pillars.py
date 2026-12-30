"""安佑宫四华表。用原址近照控制盘距，移存照片补两侧轮廓。围长和座高按卷571。"""
import math,sys,json,hashlib,struct,uuid
from math import sin,cos,pi,tau
from collections import Counter
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from pillarbase import CACHE,ROOT,check,tab,work,pillars,names,centres,positions
from anvil import WORLD
import shipdetail as ship
folder=CACHE.parent/('edition'+CACHE.name[5:])/WORLD
model=tab/'columns.json'
lattice=tab/'pillar-lattice.tsv'
origins=centres
palette={'w':['smooth_quartz','eae5d8'],'b':['quartz_block','e2ddd0'],'c':['calcite','dbd9d1'],'p':['polished_diorite','c0bdb6'],'s':['smooth_stone','aba8a4'],'d':['polished_andesite','868580'],'k':['gray_concrete','42434a']}
nameset=['八方须弥座','浮雕莲瓣','柱身','盘龙','云纹','爪与龙首','大云板','小云板','承盘','顶兽']
def uid(i):return uuid.uuid5(ship.origin,'ymy1860/anyou/stela/%05d'%i)
def arr(v):return [round(float(t),9)for t in v]
def unit(v):
    v=np.array(v,dtype=float)
    return v/np.linalg.norm(v)
def ring(a,y,r=1.):return np.array([r*sin(a),y,r*cos(a)])
def around(a):return Rot.from_rotvec([0.,a,0.]).as_matrix()
def turn(a):return Rot.from_rotvec([0.,0.,a]).as_matrix()
def modelrow(data,site,layer,m,c,extent,U):
    s=pillars[site][2]
    # 两种斜向均能从图像读到。分置东西是推拟。反射后翻回局部第一轴，使变换行列式为正。
    r=np.diag([s,1,1])
    c=r@np.array(c)
    U=r@U@r
    q=Rot.from_matrix(U).as_quat()
    if q[3]<0:q=-q
    v=ship.matrix(q)
    assert m in palette and min(extent)>.004 and np.isfinite(v).all() and np.linalg.norm(U-v)<1.e-6
    p=c-v@(np.array(extent)*.5)
    data.append([site,layer,m,arr(p),arr(extent),arr(q)])
def plan():
    proto=[]
    def block(m,c,sz,R=np.eye(3)):proto.append([g,m,np.array(c),np.array(sz),R])
    def slice_(m,y,Y,r,n=4,o=.0):
        half=pi/(2*n)
        for j in range(n):
            a=pi*(j+o)/n
            epsilon=.00155*((j*3)%n)
            low=y+epsilon
            high=Y-epsilon
            block(m,[0.,(low+high)/2,0.],[2*r*cos(half),high-low,2*r*sin(half)],around(a))
    def link(m,a,b,w,d=None,out=(0.,0.,1.),pad=.021):
        v=np.array(b)-a
        u=unit(v)
        j=unit(np.cross(out,u))
        k=unit(np.cross(u,j))
        block(m,(np.array(a)+b)*.5,[np.linalg.norm(v)+pad,w,d or w],np.array([u,j,k]).T)
    def strand(m,pts,w,d=None,out=(0.,0.,1.),pad=.021):
        for a,b in zip(pts,pts[1:]):link(m,a,b,w,d,out,pad)
    def wrapping(m,pts,w,d,pad=.021):
        pts=[ring(*t)for t in pts]
        for a,b in zip(pts,pts[1:]):
            h=a+b;h[1]=0
            link(m,a,b,w,d,h,pad)
    def bead(m,p,sz,A,B=0):
        block(m,p,sz,around(A)@turn(B))
    # 八方上下枋、折角圭脚、仰覆莲及束腰。平座槽线和镂刻深度按照片推拟。
    g=0
    for y,Y,r,m in [(0,.22,1.96,'p'),(.205,.49,1.92,'c'),(.474,.645,1.87,'w'),
                     (.621,.825,1.76,'b'),(.80,.96,1.63,'p'),(.945,1.10,1.61,'b'),
                     (1.08,1.48,1.53,'c'),(1.459,1.58,1.6,'w'),(1.563,1.665,1.63,'p'),
                     (1.64,1.87,1.77,'b'),(1.85,2.02,1.9,'w'),(2.,2.075,1.92,'s'),
                     (2.059,2.415,1.97,'c'),(2.398,2.48,1.965,'w')]:
        slice_(m,y,Y,r)
    g=1
    for face in range(8):
        a=face*pi/4
        for i in range(-2,3):
            for h,y,inv in [(1.717,1.797,1),(1.636,.735,-1)]:
                p=around(a)@[i*.241,y,h]
                block('w'if not i%2 else'b',p,[.19,.231,.122],around(a)@turn(i*.11*inv))
        # 束腰每面一朵卷花。
        bead('w',ring(a,1.286,1.449),[.225,.225,.16],a,pi/4)
        for i in (-1,1):block('b',around(a)@[i*.319,1.28,1.428],[.356,.097,.13],around(a)@turn(i*.38))
    # 24 边内核的截面周长与六点三二格相等。四角咬叠的石条，圆面平行于主轴。
    g=2
    radius=6.32/(48*sin(pi/24))
    slice_('c',2.451,13.674,radius,12,0)
    # 文件页79图1。未缩版的 [94,227,700,1160] 内手读座上枋 y690、盘底 y272，中心处三段脊线。
    ys=[557,490,437]
    h=[2.48+(690-y)*(13.61-2.48)/418 for y in ys]
    def rise(t):return h[0]+t*(h[-1]-h[0])*.5+.142*sin(t*pi/2)+.063*sin(t*tau*1.18)
    def body(t):
        a=t*tau
        y=rise(t)
        r=1.08+.017*sin(4.8*t)
        return a,y,r
    g=3
    steps=np.linspace(-.647,2.604,76)
    for i,(t,T)in enumerate(zip(steps,steps[1:])):
        a,y,r=body(t);A,Y,R=body(T)
        w=min(.465,.106+.038*i,.136+.036*(74-i))
        mid=(a+A)*.5
        link('b',ring(a,y,r),ring(A,Y,R),w,.24,ring(mid,0),.045)
        link('s',ring(a,y-w*.484,r-.019),ring(A,Y-w*.484,R-.019),.08,.217,ring(mid,0),.026)
        if 4<i<70:
            h1=.046 if i%2 else .075
            bead('w'if i%2 else'c',ring(mid,(y+Y)*.5+h1,1.191),[.172,.164,.044],mid,(-1)**i*.51)
        if i%2==0 and 9<i<68:
            bead('w',ring(mid,(y+Y+w)*.5,1.118),[.145,.123,.123],mid,.714)
    # 尾端下卷，与下部的勾云留出阴线。
    wrapping('w',[body(steps[0]),(-4.30,4.76,1.126),(-4.23,4.45,1.098),(-3.90,4.32,1.09),(-3.64,4.505,1.089),(-3.78,4.64,1.024)],.13,.166)
    # 下层波云、身间露出的钩云，承盘下三层散云。贴柱的弧线随轴转过。
    g=4
    def cloud(a,y,scale,dir):
        curve=[(-.66,-.23),(-.33,-.17),(-.28,.014),(-.11,.12),(.014,.106),(.07,.274),(.33,.329),(.47,.17),(.41,.02),(.255,-.045),(.19,.044)]
        wrapping('b',[(a+dir*u*scale,y+v*scale,1.055)for u,v in curve],.115*scale,.153)
        wrapping('p',[(a+dir*u*scale,y+v*scale,1.024)for u,v in [(-.33,-.245),(-.02,-.172),(.097,-.056)]],.078*scale,.093)
    for j in range(3):
        for i in range(5):
            cloud(i*tau/5+j*.532,2.9+.682*j+.12*sin(i*5+j),.91,1 if (i+j)%2 else -1)
    for i in range(9):
        t=.025+.292*i;a,y,r=body(t)
        cloud(a,y+.773,.92,1 if i%2 else -1)
    for i in range(8):
        cloud((i%4)*pi/2+.456+(i//4)*.92,12.23+.81*(i//4),1.08,-1 if i%2 else 1)
    g=5
    # 龙肢从粗身两侧交替伸出。爪尖、须鬣和两眼为艺术推拟。
    for i,t in enumerate((.099,.677,1.43,2.265)):
        a,y,r=body(t)
        j=1 if i%2 else -1
        k=-1 if i<2 else 1
        wrapping('b',[(a+u*j,y+v*k,1.195)for u,v in [(0,0),(.39,.21),(.31,.48),(.055,.61),(.225,.82)]],.15,.175,.052)
        bead('w',ring(a+.225*j,y+.82*k,1.186),[.25,.17,.148],a+.225*j)
        for d in range(-2,3):
            wrapping('w',[(a+(.225+.038*d)*j,y+.85*k,1.228),
                (a+(.312+.103*d)*j,y+(1.06-.013*d*d)*k,1.216),
                (a+(.294+.136*d)*j,y+(1.145-.024*d*d)*k,1.142)],.041,.062,.012)
    # 胸项从背面盘回，首偏出柱。
    a=2.604*tau
    wrapping('b',[body(2.604), (a+.5,10.57,1.088),(a+1.06,10.59,1.09),(a+1.397,10.424,1.052),(a+1.8,10.39,1.04),(a+2.38,10.201,1.034)],.398,.19,.074)
    block('b',[0,10.28,1.062],[.703,.603,.406])
    block('w',[0,10.03,1.245],[.486,.32,.31])
    block('s',[0,9.847,1.216],[.43,.086,.23])
    block('c',[0,9.776,1.178],[.387,.119,.294])
    for j in (-1,1):
        block('w',[j*.164,10.455,1.289],[.428,.113,.139],turn(.39*j))
        block('w',[j*.19,10.334,1.264],[.174,.144,.103])
        block('d',[j*.192,10.316,1.313],[.086,.094,.043])
        block('p',[.129*j,10.063,1.402],[.089,.076,.045])
        block('w',[.164*j,9.84,1.321],[.048,.122,.056])
        strand('w',[(.27*j,10.538,1.191),(.38*j,10.82,1.157),(.276*j,11.143,1.106),(.502*j,11.356,1.057)],.09,.101)
        strand('b',[(.35*j,10.94,1.087),(.606*j,11.122,1.)],.094,.102)
        for i in range(3):
            wrapping('b',[(j*(.33+.15*k),10.342-.187*i+dy,1.179-.008*k)for k,dy in enumerate((0,.213,.229,.415))],.113,.148)
        wrapping('w',[(j*u,y,r)for u,y,r in [(.154,10.079,1.371),(.418,10.,1.259),(.582,9.758,1.191),(.81,9.913,1.087),(.743,10.052,1.097)]],.045,.07)
    # 云板依图作一高一低。正面留三处真眼，背面亦通，顶面暗藏在大云下。
    g=6
    def plate(m,hull,w,d,mid=0):
        strand(m,[(x,y,mid)for x,y in hull],w,d,pad=.036)
    plate('c',[(.804,10.638),(1.313,10.701),(1.969,10.809),(2.25,11.27),(2.337,11.787),(2.21,12.211),(1.863,12.35),(1.496,12.243),(1.308,11.954),(.89,11.679)],.351,.424)
    plate('b',[(.858,11.8),(1.246,11.599),(1.572,11.729),(1.92,11.552),(2.188,11.659)],.208,.429)
    plate('b',[(1.673,11.669),(1.796,11.941),(1.643,12.211)],.159,.389)
    plate('c',[(1.325,11.694),(1.145,11.24),(.862,11.012)],.271,.43)
    plate('b',[(1.98,11.585),(1.911,11.319),(1.726,11.201),(1.619,11.303)],.119,.426)
    plate('b',[(.84,10.89),(1.374,10.902),(1.486,10.795)],.202,.45)
    for j in (-1,1):
        for pts in [[(1.,10.629),(1.797,10.806),(2.108,11.094),(2.29,11.691),(2.103,12.14),(1.747,12.262),(1.462,12.108)],
                    [(1.,11.599),(1.323,11.65),(1.532,11.752),(1.973,11.575),(2.151,11.723)],
                    [(1.785,11.247),(1.981,11.327),(2.053,11.522)]]:
            plate('w',pts,.083,.089,.214*j)
    g=7
    plate('c',[(-.78,10.858),(-1.294,10.922),(-1.618,11.169),(-1.975,11.269),(-2.193,11.456),(-2.232,11.683),(-2.077,11.857)],.251,.416)
    plate('b',[(-1.,11.259),(-1.282,11.32),(-1.485,11.21),(-1.375,11.017)],.155,.424)
    for j in (-1,1):
        plate('w',[(-.944,10.798),(-1.344,10.881),(-1.663,11.161),(-2.,11.254),(-2.207,11.548),(-2.136,11.805)],.075,.086,.207*j)
        plate('w',[(-1.,11.257),(-1.258,11.304),(-1.439,11.221),(-1.293,11.063)],.068,.078,.212*j)
    g=8
    for y,Y,r,m in [(13.61,13.736,1.201,'p'),(13.704,13.856,1.354,'w'),(13.838,13.922,1.309,'s'),(13.904,14.224,1.251,'b'),(14.21,14.322,1.314,'p'),(14.30,14.467,1.355,'w'),(14.451,14.518,1.215,'c')]:
        slice_(m,y,Y,r,10,.0)
    for i in range(26):
        a=tau*i/26
        bead('w',ring(a,14.062,1.252),[.176,.176,.086],a,pi/4)
    g=9
    # 顶兽通体以资料5的侧面和资料571所见的轮廓合参，头高尾低，耳和足有意留出空隙。
    block('c',[-.108,15.05,0],[1.079,.493,.584],turn(.124))
    block('b',[.217,15.313,0],[.527,.67,.61],turn(-.23))
    for j in (-1,1):
        block('c',[-.52,14.945,.246*j],[.378,.584,.26],turn(.18))
        block('b',[-.69,14.706,.273*j],[.202,.395,.185],turn(-.38))
        block('w',[-.586,14.565,.273*j],[.322,.142,.224])
        block('b',[.334,14.826,j*.232],[.208,.6,.21],turn(.188))
        block('w',[.463,14.565,j*.239],[.32,.14,.232])
        for t in (-1,0,1):block('b',[.594,14.539,j*.235+t*.079],[.127,.07,.056])
        block('b',[.224,15.86,j*.269],[.199,.176,.144],turn(-.34))
        for i in range(4):
            block('w',[.201-i*.089,15.239+i*.178,j*.307],[.188,.185,.105],turn(.48))
            block('c',[.318-i*.073,15.3+i*.144,j*.324],[.137,.157,.113],turn(.79))
        block('s',[.596,15.701,j*.192],[.165,.094,.099])
        block('w',[.611,15.785,j*.161],[.185,.078,.211],turn(-.28))
    block('w',[.397,15.664,0],[.534,.488,.574],turn(.069))
    block('c',[.366,15.911,0],[.395,.178,.459])
    block('b',[.714,15.605,0],[.317,.152,.385],turn(.26))
    block('p',[.853,15.684,0],[.104,.09,.192],turn(.26))
    block('s',[.692,15.491,0],[.194,.085,.283])
    block('b',[.679,15.42,0],[.225,.096,.314],turn(.18))
    strand('w',[(-.589,15.088,0),(-.761,15.32,0),(-.654,15.502,0),(-.398,15.541,0),(-.53,15.398,0)],.144,.189)
    return proto
def repeat():
    proto=plan()
    data=[]
    for site in range(4):
        for part in proto:modelrow(data,site,*part)
    return dict(anchors=origins,colors=palette,rows=data,layers=nameset,names=names,source=dict(page=[571,16],cm=[800,316,124],course=[0,2.48,13.61,14.518,16],photo=[152,79,94,227,700,1160],back=[5,170,135,164,315,680],joint=[690,557,490,437,272],sides=24))
def landmarks(g):
    lines=[]
    for i,(k,a,m,p,s,q)in enumerate(g['rows']):
        v=ship.corner(p,s,q)
        lines.append(' '.join([str(uid(i)),'minecraft:'+palette[m][0],*[str(z)for z in origins[k]],'0',*(f'{t:.8f}'for t in v.ravel())]))
    return '\n'.join(lines)+'\n'
def save():
    check();work.mkdir(exist_ok=True,parents=True)
    g=repeat()
    pts=np.vstack([ship.corner(p,s,q)for k,a,m,p,s,q in g['rows']if k==0])
    assert abs(pts[:,1].max()-16)<.00001 and abs(pts[:,1].min())<.00001 and np.hypot(pts[:,0],pts[:,2]).max()<2.82
    print('Bounds',pts.min(0),pts.max(0))
    model.write_text(json.dumps(g,ensure_ascii=False,separators=(',',':')),'utf8')
    lattice.write_text(landmarks(g),'ascii',newline='\n')
    print('PASS pillars',len(g['rows']),Counter(a for k,a,*tail in g['rows']if k==0))
if __name__=='__main__':save()
