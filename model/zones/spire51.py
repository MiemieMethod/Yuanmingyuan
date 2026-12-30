"""大水法两翼。图48取平面、图十五取轮廓。只在总装方块版铺高处分层与玻璃水束。"""
from math import sin,cos,pi
from zones.europe import Q,C,J,S,K,G,T,BR,AU,W,QT,CAP,JET,PAIR
ORIGINS=(4143,4265)
OZ=644
def nozzles():
    sockets=[]
    for n,r in ((48,14),(32,11),(8,12.5)):
        for j in range(n):
            a=2*pi*j/n
            x,z=round(r*cos(a)),round(r*sin(a))
            sockets.append((n,j,x,z))
    assert len({(x,z)for n,j,x,z in sockets})==88
    return sockets
def side(j):
    return (2,2,2,2,2,2,1,1,1,1)[j]
def native_arc(s,j):
    # 逐格连边。水束在曲顶转向和斜落时不得仅靠棱或顶点相接。
    a=pi*j/4
    x,z=cos(a),sin(a)
    x0,z0=round(1.35*x),round(1.35*z)
    x1,z1=round(8.75*x),round(8.75*z)
    prev=None
    for m in range(345):
        t=m/344
        p=[round(x0+(x1-x0)*t),round(97-28*t+52*t*(1-t)),round(z0+(z1-z0)*t)]
        if prev is None:
            s.set(*p,JET)
        else:
            for d in [1,0,2] if prev[1]<p[1] else [0,2,1]:
                if prev[d]==p[d]:continue
                assert abs(prev[d]-p[d])==1
                prev[d]=p[d]
                if s.get(*prev)in (None,'air',JET):s.set(*prev,JET)
        prev=p
    s.set(x1,69,z1,'white_stained_glass')
def native(s,k,frame=False):
    # 方心约为池沿正面宽的五分之一。水下与水线格原位保留，无悬空盘。
    s.box(-3,68,-3,3,68,3,K)
    for n,j,x,z in nozzles():s.set(x,68,z,BR if n==8 else C)
    if frame:return
    for n,j,x,z in nozzles():
        big=n==8
        s.set(x,69,z,J if big else CAP)
        if big:
            s.set(x,70,z,C)
            s.set(x,71,z,Q)
            s.set(x,72,z,'chiseled_sandstone')
        y,h=(73,80)if big else(70,73)
        s.col(x,y,z,h-1,JET)
        s.set(x,h,z,'white_stained_glass')
    for y,b in [(69,G),(70,K),(71,J),(72,Q),(73,K),(74,T)]:s.box(-3,y,-3,3,y,3,b)
    for d in range(4):
        f=s.at(0,0,d)
        for x in range(-3,4):
            f.set(x,69,3,Q)
            f.set(x,70,3,K)
            f.set(x,71,3,G if x%2 else T)
            f.set(x,72,3,T if x%2 else G)
            f.set(x,73,3,Q)
            f.set(x,74,3,CAP if x%2 else QT)
        for h in PAIR:
            f.set(h*3,70,3,J)
            f.set(h*3,71,3,J)
            f.set(h*3,72,3,J)
            f.set(h*3,73,3,C)
            f.set(h*3,74,3,'chiseled_sandstone')
        f.set(0,74,3,C)
        # 板面、鱼与浪。两塔南面鱼向中轴。角兽下泄见铜版，隐面按对称处理。
        if d==0:
            f.set(-k,71,3,'chiseled_sandstone')
            f.set(0,72,3,K)
            f.set(k,72,3,'smooth_sandstone')
            f.set(-k,71,4,'stone_button[face=wall,facing=south]')
        f.set(4,74,3,QT)
        f.set(3,74,4,QT)
        f.set(4,74,4,QT)
        f.col(4,69,4,73,JET)
    # 十道斜格框，方体层间石线和垂口。三层下座的计数法为解释。
    for j in range(10):
        a=side(j);y=75+j*2
        s.box(-a,y,-a,a,y+1,a,S)
        for d in range(4):
            f=s.at(0,0,d)
            for x in range(-a,a+1):
                f.set(x,y,a,J if abs(x)==a else 'chiseled_sandstone' if x%2==0 else G)
                f.set(x,y+1,a,Q if abs(x)!=a else C)
                f.set(x,y+1,a+1,QT if abs(x)!=a else CAP)
            f.set(a+1,y+1,a+1,'smooth_sandstone_slab[type=top]')
            f.set(a+1,y,a+1,'smooth_quartz_slab[type=top]')
    # 第十五图正向重瓣花，中心高于顶层。外弧数非确数。
    s.set(0,95,0,C)
    for x,y in [(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(1,-1),(-1,1),(1,1)]:
        s.set(x,96+y,0,C if x*y else Q)
        if x*y==0:s.set(x*2,96+y*2,0,QT if x else C)
    for l in PAIR:s.set(0,96,l,AU)
    s.set(0,96,0,BR)
    for j in range(8):native_arc(s,j)
