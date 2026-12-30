"""卷200文件页12，图九竹亭北面。安装五组彩玻璃竹饰与四片廊壁，尺寸以各幅柱脚定距。
抽取线条的坐标来自 mid、nextE、endW 裁片。记录归一化分段，饰面在原支承外，站位不变。
"""
from math import pi,sin,cos,hypot,atan2,tau
import json,sys,uuid,struct,hashlib
from collections import Counter
import numpy as np
from stage import ROOT,CACHE
from compose import check
from anvil import WORLD
import shipdetail as ship
folder=CACHE.parent/('edition'+CACHE.name[5:])/WORLD
work=ROOT/'tmp'/('audit'+CACHE.name[5:])/'bamboo'
tab=CACHE/'tablets'
model=tab/'bamboo.json'
lattice=tab/'bamboo-lattice.tsv'
wings=[(3740,696,4,76),(3754,689,4,77),(3726,689,4,77),(3778,681,5,79),(3702,681,5,79)]
origins=[[x+.5,69.,float(z-r)]for x,z,r,h in wings]+[[3740.5+k,69.,float(z)]for k,z in [(7,690),(-7,690),(25,683),(-25,683)]]
names=['中亭','东次亭','西次亭','东端亭','西端亭','东内廊','西内廊','东外廊','西外廊']
nameset=['木骨束竹','竹节与柱础','圆镜和贝心','六角镜','竹编卷纹','挂落与扇心','腰窗','子檐檐口','廊窗上层','廊窗下层']
palette={'d':['dark_oak_planks','432a20'],'r':['stripped_mangrove_log','934237'],'t':['stripped_spruce_log','81572e'],'b':['bamboo_planks','cfaf50'],'a':['stripped_bamboo_block','c39543'],'m':['bamboo_mosaic','bf9643'],'h':['stripped_birch_log','ead494'],'w':['smooth_quartz','eee7d9'],'c':['prismarine_bricks','679e89'],'o':['oxidized_copper','57937c'],'s':['dark_prismarine','345745'],'k':['warped_planks','30776f'],'y':['gold_block','f8cb3a'],'p':['crimson_planks','722d47']}
def uid(i):return uuid.uuid5(ship.origin,'ymy1860/zhuting/north/%05d'%i)
def arr(v):return [round(float(t),8) for t in v]
def geometry():
    data=[]
    def box(m,x,y,w,h,d=.078,t=.12,a=0):
        # d 是饰条中面向北的出挑，t 是厚度。返回的是以旋转后左下角为原点的方块变换。
        assert m in palette and min(w,h,t)>.009
        # 同层的同厚度相交饰条略错前后，避免共面闪烁
        d+=.00183*(len(data)%7)
        c,s=cos(a),sin(a)
        data.append([k,g,m,arr([x-(w*c-h*s)/2,y-69-(h*c+w*s)/2,-d-t/2]),arr([w,h,t]),arr([0,0,sin(a/2),cos(a/2)])])
    def rod(m,p,q,w=.064,d=.12,t=.116):
        x,y=p;u,v=q
        box(m,(x+u)*.5,(y+v)*.5,hypot(u-x,v-y)+w*.55,w,d,t,atan2(v-y,u-x))
    def line(m,pp,w=.064,d=.124,t=.116):
        for p,q in zip(pp,pp[1:]):rod(m,p,q,w,d,t)
    def ring(m,x,y,r,h=None,n=10,w=.064,d=.13,t=.112,ang=0):
        line(m,[(x+r*cos(ang+j*tau/n),y+(h or r)*sin(ang+j*tau/n))for j in range(n+1)],w,d,t)
    def gem(m,x,y,w,h,d=.169,a=pi/4,t=.087):
        box(m,x,y,w,h,d,t,a)
    def pearl(x,y,l):
        gem('o',x,y,l*1.62,l*1.62,.099,pi/4,.27)
        gem('w',x,y,l,l,.238,pi/4,.113)
    def sprig(x,y,sign,tx,ty,sx=1,sy=1,m='h',d=.139):
        line(m,[(x+sign*tx*a*sx,y+ty*b*sy)for a,b in [(0,0),(.28,.73),(.76,1),(1,.68),(.82,.39),(.59,.48)]],.06,d)
    for k,(x0,zc,r,h)in enumerate(wings):
        check()
        level=(k+1)//2
        jamb=(2,2,3)[level]
        # 北立面的外柱、门梃、横楣。图中可见每柱约五段竹节，实体底层为枋木。
        for side in [-1,1]:
            g=0
            x=side*r
            for j in [-1,0,1]:
                box('a'if j else'b',x+.164*j,(h+69.56)/2,.19,h-69.51,.132 if j else .19,.316)
            box('m',side*jamb,(h+69.56)/2,.24,h-69.53,.036,.275)
            for j in [-1,1]:
                box('h',side*jamb+j*.147,(h+69.56)/2,.073,h-69.5,.122,.21)
            g=1
            for j in range(6):
                y=69.602+(h-69.8)*j/5
                box('t',x,y,.586,.074,.179,.409)
                box('b',x,y-.056,.591,.038,.173,.412)
                if j%2==0:box('d',side*jamb,y,.356,.06,.134,.238)
            for z,w in [(69.625,.815),(69.792,.623)]:
                box('d' if z<69.7 else 't',x,z,w,.156,.272,.54)
                box('w',x,z+.062,w-.016,.065,.286,.536)
            # 每樘槛窗的竖边、腰条和横向穿竹
            mid=(jamb+r)*.5*side
            g=0
            for j in [-1,1]:box('h',mid+j*.473,(h+68.6)/2,.06,h-70.36,.052,.172)
            for y in ([69.73,70.65,74.97]if k==0 else[69.73,70.54,71.19,h-1.12]):
                box('b',mid,y,1.573,.097,.061,.179)
                box('t',mid,y-.083,1.532,.047,.069,.168)
            if k==0:
                # 990..652 对应 69.55..75.05。三圆心在 (350,881)、(350,781)、(350,686)
                for j,v in enumerate((881,781,686)):
                    cy=69.55+(990-v)*5.50/338
                    g=2
                    ring('h',mid,cy,.406,n=12,w=.068,d=.146,t=.177)
                    for s in [-1,1]:
                        for b in [-1,1]:gem('a',mid+s*.167,cy+b*.168,.151,.243,.091,pi/4 if s*b>0 else -pi/4,.23)
                    pearl(mid,cy,.184)
                    g=4
                    for side1 in [-1,1]:
                        for sy in [-1,1]:
                            sprig(mid+side1*.46,cy,side1,.296,.326,1,sy,'b')
                for cy in (71.87,73.43):
                    g=2
                    for sy in [-1,1]:
                        gem('c',mid,cy+sy*.151,.222,.227,.095,pi/4,.212)
                        for s in [-1,1]:gem('h',mid+s*.195,cy+sy*.15,.23,.111,.181,.167*s*sy)
                    pearl(mid,cy,.127)
                g=4
                for sign in [-1,1]:
                    sprig(mid,70.5,sign,.67,-.433)
                    sprig(mid,70.53,sign,.46,-.708)
                pearl(mid,70.492,.151)
            else:
                # 次亭原画左右下脚不等高。六方在次亭与端亭各自的归一高度。
                g=3
                midY=69.55+(h-70.55)*(.574 if level==1 else .611)
                ring('t',mid,midY,.573,.491,6,.148,.086,.265,pi/2)
                ring('h',mid,midY,.537,.473,6,.075,.258,.123,pi/2)
                for sy in (-1,1):
                    g=4
                    for sx in (-1,1):
                        line('b',[(mid+sx*u,midY+sy*v)for u,v in ((0,.397),(.072,.768),(.148,.907),(0,1.08))],.077,.147)
                        sprig(mid+sx*.097,midY+sy*.414,sx,.46,.49,1,sy,'h')
                    for sx in (-1,1):pearl(mid+sx*.46,midY+sy*1.022,.113)
                    g=3
                    ring('h',mid,midY+sy*1.479,.155,.362,8,.073,.131,.167)
                    for sx in (-1,1):
                        line('b',[(mid+sx*u,midY+sy*(1.479+v))for u,v in ((.18,-.295),(.323,-.24),(.455,0),(.32,.205),(.19,.26))],.083,.145)
                    gem('w',mid,midY+sy*1.452,.135,.237,.117,0,.285)
                for sy in [-1,1]:
                    g=4
                    for sx in [-1,1]:sprig(mid,70.112,sx,.282,.354,1,sy)
                line('h',[(mid+u,70.66+v)for u,v in [(-.39,.0),(-.244,.285),(0,.376),(.244,.285),(.39,.0)]],.068)
                box('b',mid,70.66,.78,.067,.094,.279)
                pearl(mid,70.829,.117)
                for sx in [-1,1]:sprig(mid,h-1.112,sx,.43,-.266,1,1,'h')
        g=0
        for j in range(4):
            box('m' if j%2 else 'a',0,h-.12-j*.192,2*r+.078,.18,.079,.232)
        for j in range(-r,r+1):box('t',j+.14,h-.404,.047,.745,.203,.064)
        # 读图门额，中央曲线三层，侧翼开口两肩下垂。竹股有前后层次。
        g=5
        if level==0:
            def xx(u,v):return ((511-u)*4/231,69.55+(990-v)*5.50/338)
            for i in range(-2,3):box('a',.565*i,74.37,.056,1.366,.094,.194)
            for i in range(4):box('m',0,73.802+i*.354,2.85,.059,.082,.128)
            for s in [-1,1]:
                def trace(pp,m,w,d):
                    p=[xx(511+s*(u-511),v)for u,v in pp]
                    line(m,p,w,d,.206)
                lip=[(511,753),(530,756),(544,762),(551,779),(554,787),(561,789),(567,795),(574,813),(587,822),(598,821)]
                trace([(u,v-12)for u,v in lip],'t',.203,.123)
                trace(lip,'h',.077,.237)
                trace([(u,v-24)for u,v in lip],'a',.093,.201)
                trace([(511,722),(534,723),(549,729),(564,746),(570,765),(576,778),(589,784),(598,803)],'b',.088,.168)
                trace([(511,714),(532,704),(542,706),(544,711),(534,723),(511,714)],'h',.062,.214)
                trace([(511,697),(520,699),(533,690),(541,675),(537,662),(527,660),(521,666),(524,671)],'b',.067,.161)
                trace([(511,747),(521,738),(531,739),(535,747),(531,753),(526,749)],'h',.064,.272)
                for u,v in [(563,792),(532,748),(521,685)]:
                    px,py=xx(511+s*(u-511),v)
                    pearl(px,py,.146)
            pearl(0,73.45,.22)
        else:
            top=h-1.035
            # 图八、九的翼间横披，留出真正的透口，端亭门口展宽。
            t=(jamb-.13)
            down=2.49 if level==1 else 2.96
            for j in range(4):
                box('a',0,top-j*down*.192,2*t,.077,.052,.185)
            for s in [-1,1]:
                def lip(m,pts,w=.082,d=.171):
                    line(m,[(s*t*u,top-down*v)for u,v in pts],w,d,.16)
                lip('t',[(0,.753),(.24,.775),(.446,.854),(.68,.704),(.784,.877),(.928,1.10),(1,1.15)],.143,.137)
                lip('h',[(0,.765),(.24,.79),(.446,.87),(.68,.715),(.784,.896),(.928,1.112),(1,1.162)],.075,.241)
                lip('b',[(.755,.738),(.829,.564),(.948,.542),(.986,.612),(.964,.662),(.893,.642)])
                lip('h',[(.616,.565),(.39,.407),(.247,.416),(.166,.501),(.245,.557),(.306,.515)])
                lip('b',[(.07,.396),(.156,.29),(.12,.211),(.253,.188),(.365,.288),(.289,.36)])
                lip('h',[(.503,.259),(.577,.21),(.652,.266),(.746,.343),(.866,.321),(.857,.245),(.742,.24)])
                lip('b',[(.06,.134),(.45,.134),(.62,.03),(.836,.03),(.93,.114),(.829,.151),(.782,.112)],.082,.055)
                lp=top-down*.674
                gem('h',s*t*.272,lp,.283,.283,.111,pi/4,.273)
                gem('o',s*t*.272,lp,.161,.161,.251)
                ring('h',s*t*.541,lp,.189,n=8,w=.089,d=.107,t=.259)
                for j in (0,1):pearl(s*t*(.155+.518*j),top-down*(.073+.31*j),.111)
            pearl(0,top-down*.657,.168)
            for j in range(4):gem('h',.169*sin(j*pi/2),top-down*.493+.117*cos(j*pi/2),.132,.174,.18,j*pi/2,.13)
            pearl(0,top-down*.493,.116)
        # 腰窗退在重檐之间，饰纹跟随后退一格。
        g=6
        m=r-1
        for sign in [-1,1]:
            box('b',sign*m,h+3,.257,2.06,-.887,.341)
            for j in range(3):box('t',sign*m,h+2.07+j*.95,.324,.085,-.872,.378)
        for j in range(2):
            box('h',0,h+2.073+1.842*j,2*m,.102,-.88,.308)
        if not k:
            for j in range(-6,7):box('b',j*.419,h+3,.061,1.95,-.766,.486)
            for j in range(4):box('a',0,h+2.348+.426*j,5.598,.063,-.72,.481)
            for s in [-1,1]:
                line('h',[(s*u,h+y) for u,y in [(0,2.129),(.688,2.163),(1.001,2.302),(1.063,2.567),(.906,2.731),(.47,2.843),(.343,3.06),(0,3.135)]],.093,-.415,.254)
                line('b',[(s*u,h+y)for u,y in [(.069,3.152),(.03,3.515),(.226,3.683),(.41,3.539),(.274,3.185)]],.088,-.424,.164)
                sprig(.024,2.737+h,s,.437,-.343,m='w',d=-.307)
            box('a',0,h+2.609,.142,.862,-.453,.487)
            pearl(0,73.895,.108)
        else:
            for s in [-1,1]:
                for j in [0,1]:
                    line('h' if not j else 'b',[(s*m*(u+.5*j),h+v)for u,v in [(0,3.41),(.126,3.213),(.204,3.25),(.319,3.459),(.38,3.354),(.412,3.096),(.349,2.686),(.275,2.642),(.227,2.766),(.258,2.941)]],.096,-.69,.677)
                line('a',[(s*m*u,h+v)for u,v in [(0,2.118),(.006,2.736),(.16,2.65),(.203,2.425),(.297,2.246),(.434,2.29),(.48,2.682)]],.09,-.751,.494)
        # 被下檐遮住的腰窗只宜离开亭子后再看。檐端错成两层。
        g=7
        for off,yy,rad in [(2,h,r+2),(1,h+4,r+1)]:
            box('t',0,yy+.62,rad*2+.874,.168,off+.052,.159)
            box('a',0,yy+.768,rad*2+.882,.111,off+.039,.172)
            for j in range(-2*rad,2*rad+1):
                gem('h' if j%2==0 else'b',j*.497,yy+.689,.13,.132,off+.149,pi/4,.101)
        for sign in [-1,1]:
            for j in range(3):
                for i in range(2):gem('b'if (i+j)%2==0 else't',sign*(r-.125+i*.231),h-.131-j*.209,.199,.201,.423,pi/4,.186)
    # 近短远长四道廊的外扇。沿转折处各自的法平面落地，避开 j24、25 通道。
    for k in range(5,9):
        short=k<7
        sign=1 if k%2 else -1
        a,course=((4,(88,88,87,86,84,82,81)) if short else(18,(81,81,81,81,80,80,79,78,77,76,75,74,73,73,73,73)))
        for i in range(1,len(course)-1):
            j=a+i
            if j in (24,25):continue
            x=3740.5+sign*j-origins[k][0]
            z=608+min(course[i:i+2])-3
            off=origins[k][2]-z
            g=8
            # 每扇的内框，长廊用双横格，转角用竖穿带。
            for t in (-1,1):box('a',x+t*.431,71.96,.072,4.75,off+.047,.182)
            for y in [69.65,70.985,71.391,73.361,73.763,74.378]:box('h' if y in (70.985,73.361)else'a',x,y,.908,.072,off+.062,.174)
            if j in (7,21,23,26,28,30):
                box('b',x,71.94,.176,4.723,off+.111,.291)
                for y in [70.62,71.95,73.30]:gem('h',x,y,.299,.299,off+.21,pi/4,.153)
                continue
            ring('h',x,72.381,.416,.531,10,.071,off+.109,.277)
            for s in [-1,1]:
                gem('c',x+s*.15,72.381,.154,.183,off+.125,pi/4,.284)
                gem('b',x,72.381+s*.242,.167,.196,off+.152,pi/4,.192)
            gem('w',x,72.381,.211,.211,off+.205,pi/4,.178)
            for y in (71.145,73.559,74.097):gem('b',x,y,.262,.262,off+.091,pi/4,.243)
            g=9
            for t in [-1,1]:
                ring('a',x+.21*t,70.37,.163,.276,6,.068,off+.112,.293,pi/2)
                gem('w',x+.21*t,70.37,.129,.157,off+.112,pi/4,.255)
    return data
def repeat():
    rows=geometry()
    return dict(anchors=origins,colors=palette,rows=rows,layers=nameset,names=names,
                source=dict(leaf=[200,12],axis=[[x,z]for x,z,_,_ in wings],columns=[280,742,990,652],medallions=[881,781,686],plan=[3,96]))
def landmarks(g):
    lines=[]
    for i,(k,a,m,p,s,q)in enumerate(g['rows']):
        v=ship.corner(p,s,q)
        lines.append(' '.join([str(uid(i)),'minecraft:'+palette[m][0],*[str(z)for z in origins[k]],'0',*(f'{t:.8f}'for t in v.ravel())]))
    return '\n'.join(lines)+'\n'
def save():
    check();work.mkdir(exist_ok=True,parents=True)
    g=repeat()
    for k0,o in enumerate(origins):
        pts=np.vstack([ship.corner(p,s,q)+o for k,a,m,p,s,q in g['rows']if k==k0])
        print(k0,len(pts)//8,pts.min(0),pts.max(0))
        assert min(pts[:,1])>69.45
    model.write_text(json.dumps(g,ensure_ascii=False,separators=(',',':')),'utf8')
    lattice.write_text(landmarks(g),'ascii',newline='\n')
    print('PASS bamboo',len(g['rows']),Counter(a for k,a,*tail in g['rows']))
if __name__=='__main__':save()
