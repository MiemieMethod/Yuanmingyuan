"""水木明瑟。按样007-18立面放样，十字座、铜拐、黄翎双扇和旗枨均取同一板面及轴心。"""
from featherbase import *
from math import sin,cos,pi,sqrt,tau,radians
from collections import Counter
from scipy.spatial.transform import Rotation
from pathlib import Path
import numpy as np,uuid,struct,hashlib,sys
import shipdetail as ship
anchor=[1509.5,70.,964.5]
H=3.18*.32*2
k=H/(1449-649)
R=.088
L=3.02
rodY=.64
tag='ymy_feather45'
turn=24
ticks=3
cycles=4
phaseCount=72
groups=['十字底座','双层铜架','下曲轴','操纵杆','立轴及两轴套','双扇根','染黄翎毛','扇骨与双弧束','旗枨及卷端','双旗','顶珠与垂饰']
materials=[
 ['dark_oak_planks','543629'],['stripped_mangrove_log','743128'],['polished_blackstone','39343c'],
 ['waxed_copper_block','c8794e'],['waxed_exposed_copper','a56c50'],['raw_gold_block','c48932'],
 ['gold_block','f6cc4a'],['yellow_wool','e9ae29'],['bamboo_planks','e1bb62'],['birch_planks','e9d399'],
 ['smooth_sandstone','f4d997'],['ochre_froglight','ffde92'],['warped_planks','2f716c'],['red_wool','a92f21'],
 ['red_terracotta','923828'],['quartz_block','f4e9d7'],['dark_prismarine','27524d'],['waxed_weathered_copper','5a9080']]
lattice=tab/'feather-lattice.tsv'
def ident(i):return uuid.uuid5(ship.origin,'ymy1860/shuimu/feather/%04d'%i)
def arr(a):return np.asarray(a,dtype='d')
def tidy(a):return np.round(a,8).tolist()
def unit(a):return arr(a)/np.linalg.norm(a)
def rot(x=0,y=0,z=0):return Rotation.from_euler('xyz',[x,y,z],degrees=True).as_matrix()
I=np.eye(3)
def quat(M):
    q=Rotation.from_matrix(M).as_quat()
    return tidy(-q if q[3]<0 else q)
def pin(phi):
    return rot(y=phi)@arr([0,rodY,-R])
def tail(phi):
    # 低杆外端在一条水平线上，长度恒定。方位为示意，水下机构留缺。
    x,y,z=pin(phi)
    return arr([x-sqrt(L*L-z*z),y,0])
def drive(phi):
    fixed=(I,np.zeros(3))
    shaft=(rot(y=phi),np.zeros(3))
    b=pin(phi);r=unit(b-tail(phi));u=arr([0,1,0])
    lever=(np.column_stack((r,u,np.cross(r,u))),b)
    return [fixed,shaft,lever]
def design():
    p=[];links=[]
    def box(g,m,c,s,B=I,part=0):
        assert min(s)>.0005 and np.max(np.abs(B@B.T-I))<1e-7 and np.linalg.det(B)>.999
        p.append([g,m,tidy(arr(c)-B@(arr(s)/2)),tidy(s),quat(B)])
        links.append(part)
    def line(g,m,a,b,d,dz=None,part=0,extra=.003):
        v=arr(b)-a;l=np.linalg.norm(v);w=v/l
        u=arr([1,0,0]) if abs(w[0])<.99 else arr([0,1,0])
        f=unit(np.cross(u,w));t=np.cross(w,f)
        box(g,m,(arr(a)+b)/2,[d,dz or d,l+extra],np.column_stack((f,t,w)),part)
    def ring(g,m,center,r,d,axis='y',part=0):
        # 同轴复叠矩形截面，外接轮廓约为八边。
        for i,a in enumerate((0,90)):
            if axis=='y':box(g,m,center,[r*1.92,d-.0008*i,r*1.35],rot(y=a),part)
            else:box(g,m,center,[d-.0008*i,r*1.92,r*1.35],rot(x=a),part)
    # 下部十字足。图中端底留肩，不将四足连成一块方台。
    for i in (0,1):
        B=rot(y=i*90)
        for y,d,w,h,m in [(.124,1.316,.154,.126,0),(.192,1.343,.16,.043,1),(.218,1.307,.15,.014,5),(.24,1.286,.144,.033,1)]:
            box(0,m,[0,y+.0006*i,0],[w,h,d],B)
        for s in (-1,1):
            for y,d,w,h,m in [(.054,.153,.162,.108,1),(.022,.166,.174,.021,4),(.1,.163,.17,.019,5)]:
                box(0,m,B@arr([0,y,s*.59]),[w,h,d],B)
    ring(0,4,[0,.264,0],.096,.033)
    ring(0,6,[0,.282,0],.06,.017)
    # 两段门形架，侧面叠回纹从墨线取近似。
    for j,(z0,y0,y1,d) in enumerate([(.45,.252,.968,.078),(.226,1.0,1.71,.05)]):
        for s in (-1,1):
            z=z0*s
            box(1,4,[0,(y0+y1)/2,z],[d*1.09,y1-y0,d])
            box(1,3,[-.51*d,(y0+y1)/2,z],[.01,y1-y0,d*.58])
            box(1,6,[0,y0+.033,z],[d*1.33,.044,d*1.4])
            box(1,5,[0,y1-.04,z],[d*1.14,.071,d*1.11])
        box(1,4,[0,y1,0],[d*1.12,d,2*z0+d*.42])
        box(1,3,[-.54*d,y1,0],[.009,d*.65,2*z0+d*.28])
    for s in (-1,1):
        for j in range(5):
            y=1.093+j*.113;z=s*(.258+(.028 if j in(1,3) else .049 if j==2 else 0))
            box(1,5,[0,y,z],[.035,.12,.021])
            box(1,3,[0,y+.052,(z+s*.233)/2],[.039,.023,abs(z-s*.233)+.018])
            box(1,6,[0,y-.05,(z+s*.233)/2],[.04,.018,abs(z-s*.233)+.018])
        box(1,16,[0,1.32,s*.327],[.05,.058,.047],rot(x=45))
    ring(1,5,[0,1.759,0],.072,.046)
    ring(1,6,[0,1.788,0],.05,.02)
    # “匚”形铜拐。中段与杆端孔同轴，左右臂同相。
    for a,b in [([0,.28,0],[0,.55,0]),([0,.55,0],[0,.55,-R]),([0,.55,-R],[0,.73,-R]),([0,.73,-R],[0,.73,0]),([0,.73,0],[0,.873,0])]:
        line(2,3,a,b,.025,part=1,extra=.02)
    for y in (.55,.73):ring(2,5,[0,y,-R],.021,.026,part=1)
    # 轴销两垫片，杆端坐在下承片上，垫片半宽超出端孔。形制与余隙推定。
    ring(2,4,[0,rodY-.0375,-R],.039,.018,part=1)
    ring(2,4,[0,rodY+.04,-R],.039,.018,part=1)
    # 杆件坐标原点是轴孔，四面包络而留真孔。
    box(3,4,[-(L+.042)/2,0,0],[L-.042,.054,.066],I,2)
    box(3,3,[-(L+.042)/2,.024,0],[L-.044,.009,.048],I,2)
    for s in (-1,1):
        box(3,5,[0,0,.035*s],[.094,.057,.022],I,2)
        box(3,5,[.035*s,0,0],[.022,.057,.052],I,2)
    box(3,6,[-.067,0,0],[.015,.062,.076],I,2)
    box(3,3,[-L+.029,0,0],[.072,.064,.074],I,2)
    # 上轴和两个旗枨轴套
    box(4,3,[0,1.283,0],[.078,.87,.078],I,1)
    box(4,4,[0,2.524,0],[.048,1.698,.048],I,1)
    for j,(y,w,h) in enumerate([(H,.37,.143),(2.827,.19,.098)]):
        box(4,5,[0,y,0],[.122,h,w-.026],I,1)
        box(4,3,[0,y,0],[.11,h-.035,w],I,1)
        box(4,6,[-.055,y,0],[.025,.045,.046],rot(x=45),1)
        for s in(-1,1):ring(4,6,[0,y+s*(h*.5+.008),0],.047,.016,part=1)
    box(5,6,[0,H,0],[.042,.03,.68],I,1)
    # 每翼依立面分出六段，非计数史实。羽面长度1.07，最外两端宽约2.81。
    for s in (-1,1):
        c=[0,H,s*.334]
        ring(5,4,c,.116,.08,'x',1)
        ring(5,6,c,.094,.093,'x',1)
        ring(5,16,c,.035,.119,'x',1)
        box(5,6,c,[.134,.025,.025],rot(x=45),1)
        def at(r,a,x=0):
            u=radians(a)
            return arr([x,H+r*sin(u),s*(.334+r*cos(u))])
        for i in range(6):
            deg=(i-2.5)*10.9
            # 羽片沿轴渐宽，背面与正面同色。分段边界由有色羽梗压住。
            for step,(u,v) in enumerate(zip([.06,.23,.477,.708,.907],[.23,.477,.708,.907,1.066])):
                w=2*v*sin(radians(5.45))+.001
                m=([8,9,8,7,10] if i%2 else [9,8,7,8,9])[step]
                box(6,m,at((u+v)/2,deg,.002*(i%2)),[.036+.001*step,w,v-u+.004],rot(x=-s*deg),1)
            # 扇面中缝用细黄梗。轻微改宽避免同面闪烁。
            line(6,6,at(.17,deg,-.018),at(1.039,deg,-.018),.007,.008,part=1)
        for j in range(7):
            d=(j-3)*10.9
            line(7,5,at(.082,d),at(1.079,d),.016,.055,part=1)
            if j==6:continue
            for r,t in ((.515,.013),(.552,.012),(1.068,.018)):
                line(7,4 if r<1 else 5,at(r,d),at(r,d+10.9),t,.048,part=1,extra=.004)
    # 两旗与卷端。题记不辨色，配朱、青、赤金。随立轴转为演示假设。
    h=2.827
    for s in (-1,1):
        def point(z,y):return [0,h+y,s*z]
        line(8,5,point(0,0),point(.406,0),.022,.03,part=1)
        line(8,3,point(.406,0),point(.46,.04),.021,part=1)
        ring(8,6,point(.45,.045),.033,.047,'x',1)
        for deg in (22,66,-42):
            line(8,5,point(.45,.045),point(.45+.069*cos(radians(deg)),.045+.069*sin(radians(deg))),.014,part=1)
        line(9,5,point(.342,0),point(.342,.283),.019,part=1)
        ring(9,6,point(.342,.283),.025,.034,part=1)
        box(9,6,point(.342,.309),[.024,.024,.024],rot(x=45),1)
        for j,(z0,z1,y0,y1)in enumerate([(.34,.40,.242,.222),(.40,.46,.222,.237),(.46,.54,.237,.26),(.54,.60,.26,.254)]):
            line(9,13,point(z0,y0),point(z1,y1),.03,.016,part=1)
        for z0,z1,y0,y1,w in [(.34,.422,.197,.165,.054),(.422,.478,.165,.167,.04),(.478,.532,.167,.189,.023)]:
            line(9,12,point(z0,y0),point(z1,y1),w,.018,part=1)
        line(9,6,point(.34,.148),point(.467,.152),.01,.021,part=1)
    for i,(y,r,h,m)in enumerate([(3.31,.087,.028,5),(3.35,.079,.066,12),(3.393,.078,.028,6),(3.419,.052,.034,4),(3.464,.063,.064,6),(3.51,.045,.041,6),(3.54,.019,.031,5)]):
        ring(10,m,[0,y,0],r,h,part=1)
    for i in range(8):
        a=i*pi/4
        line(10,13,[.069*cos(a),3.31,.069*sin(a)],[.077*cos(a),3.208,.077*sin(a)],.009,part=1)
    return p,links
def prepare():
    p,links=design()
    return dict(origin=anchor,blocks=materials,groups=groups,local=p,links=links,
                mechanics=dict(axis=H,throw=R,rod=L,height=rodY,steps=turn,ticks=ticks,cycles=cycles,states=phaseCount))
def state(g,phi=0):
    drv=drive(phi);rows=[]
    for (j,m,p,s,q),k in zip(g['local'],g['links']):
        A,b=drv[k]
        rows.append([j,m,tidy(A@arr(p)+b),s,quat(A@ship.matrix(q))])
    return rows
def build():
    g=prepare()
    g['geometry']=state(g)
    return g
def measure(g):
    lines=[]
    for i,(layer,m,p,s,q) in enumerate(g['geometry']):
        corners=ship.corner(p,s,q)
        lines.append(' '.join([str(ident(i)),'minecraft:'+materials[m][0],*[str(z)for z in anchor],'0',*(f'{t:.8f}'for t in corners.ravel())]))
    return '\n'.join(lines)+'\n'
def main():
    check()
    g=build()
    save(model,g)
    lattice.write_text(measure(g),'ascii',newline='\n')
    for i in range(phaseCount):
        if not i%8:check()
        v=dict(origin=anchor,blocks=materials,geometry=state(g,i*360/phaseCount))
        save(fanDir/'pose'/('%02d.json'%i),v)
    print('PASS Feather',len(g['geometry']),Counter(g['links']),Counter(row[0]for row in g['geometry']),flush=True)
if __name__=='__main__':main()
