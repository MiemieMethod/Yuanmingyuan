"""观水法角门与夹道。全局朝向，东、西两组以石屏中线成对。"""
from math import sqrt, hypot, floor, ceil, sin, pi
from zones.europe import K,S,C,Q,J,G,T,A,L,QT,CAP,PAIR,wall,Site
OX=4204
DZ=684
GX=41
DECK=74
BX=49
BZ=708
TOP=71
def uv(side,x,z):
    # a 向外侧，v 朝北坡。图四十八西侧斜口在画缝西边，取 3:4 格斜率。
    u=side*(x-OX)-GX
    w=z-DZ
    return (4*u-3*w)*.2,(-3*u-4*w)*.2

def paving(b):
    # 铜版第十六图，中轴直道与弧形两股。石子边转白线，分缝沿路展开。
    path=[]
    for j in range(151):
        u=j/150
        t=1-u
        x=3*t*t*u*14.75+3*t*u*u*29+u**3*33.44
        z=668.86*t**3+3*668.86*t*t*u+3*671.41*u*u*t+673.92*u**3
        path.append((x,z))
    length=[0]
    for (x,z),(a,c) in zip(path,path[1:]):
        length.append(length[-1]+hypot(x-a,z-c))
    for a in range(38):
        for z in range(663,679):
            d,j=min((hypot(a-u,z-v),j)for j,(u,v)in enumerate(path))
            if d>4.31:continue
            edge=abs(d-2.65)<.49
            k=G if d>=3.76 else 'cobblestone' if d>=3.144 else Q if edge or abs((length[j]+2.6)%5.2-2.6)<.45 else K
            for side in PAIR:b.set(OX+a*side,68,z,k)
    for z in range(662,680):
        for x in range(-4,5):
            if 665<=z<=670 and abs(x)>2:continue
            b.set(OX+x,68,z,'andesite' if abs(x)==4 else Q if abs(x)in (1,3)or z%5==3 else K)

def platform(b,x,z,y,mat,half=QT):
    if y<=68:raise ValueError(y)
    n=floor(y)
    if n>69:b.fill(x,68,z,x,n-2,z,'smooth_sandstone')
    b.set(x,n-1,z,mat if y==n else S)
    if y>n:b.set(x,n,z,half)

def slope(b,k):
    # 上平台边缘的两翼作收分土坡。前梯十级，拱背未刻出，依门后净空补一段下坡。
    for i in range(26,59):
        x=OX+k*i
        for z in range(665,702):
            u,v=uv(k,x,z)
            w=abs(u)
            if w<=6.28 and abs(v)<=3.32:
                platform(b,x,z,DECK,G if w>5.87 else Q if abs(v)>2.71 or w>5.01 else K)
                continue
            h=DECK-max(0.,abs(v)-2.86)*.52-max(0.,w-5.67)*.61
            if h>69.58 and i>=31:
                y=min(72,round(h)-1)
                if y>=69:b.fill(x,68,z,x,y-1,z,'dirt')
                b.set(x,y,z,'grass_block')
            if abs(v)>3.32 and abs(v)<=13.52 and w<=4.28:
                n=min(10,1+floor(abs(v)-3.33+1e-7))
                # 保留每一级的整格前缘。两侧斜带只换石色，不设阻腿的栏柱。
                y=DECK-.5*n
                if y<73:b.fill(x,ceil(y),z,x,73,z,A)
                front=w<3.13
                platform(b,x,z,y,K if front else G,CAP if front else 'polished_diorite_slab')
            if v< -13.52 and w<3.71 and 689<z<=698:
                b.set(x,68,z,G if w>3.1 else K)

def hedges(b,k):
    # 贴门而起的内篱止在塔外，不伸到台后。露出短干，修成卷肩。
    for i in range(11):
        x=OX+k*(36-round(i*.33))
        z=DZ+4+i
        for j in range(-1,2):
            xx=x+j
            b.fill(xx,68,z,xx,72,z,'dirt')
            b.set(xx,73,z,'dirt' if i%2==0 or j==0 else 'grass_block')
            b.fill(xx,75,z,xx,80,z,L)
            if not j:b.set(xx,81,z,L)
            if i%2==0:b.set(xx,74,z,'spruce_log')
            elif j==0:b.set(xx,74,z,'spruce_log')
        # 每道水平顶后排露一列短干，尽头圆收。
        if not i%2:b.fill(x,74,z,x,79,z,'spruce_log')
    for i in range(46,77):
        x=OX+k*i
        z=DZ-4
        for v in range(-8,10):
            y=73-max(0,(abs(v)-1)//2)
            if y>68:b.fill(x,68,z+v,x,y-1,z+v,'dirt')
            # 斜门外脚的后角越过整格分界，两翼的石托各延至相邻一格。
            b.set(x,y,z+v,K if i==46 and v==2 else 'dirt' if i%2==0 and not v else 'grass_block')
        for j in (-1,0,1):
            b.fill(x,75,z+j,x,80,z+j,L)
            if j==0:b.set(x,81,z,L)
        if i%2==0:b.fill(x,74,z,x,78,z,'spruce_log')

def rear(b,k):
    # 图四十八后墙矩形门，16幅透过券口所见对扇和弧阶。门内通泽兰堂北月台。
    for i in range(44):
        x=OX+i*k
        b.fill(x,69,BZ,x,77,BZ,K if i%10==6 else S)
        b.set(x,69,BZ,G)
        b.set(x,70,BZ,K)
        b.set(x,78,BZ,K)
        b.set(x,79,BZ,Q)
        b.set(x,80,BZ,CAP)
    for i in range(55,63):
        z=BZ+int(k>0)
        x=OX+i*k
        y=80-(i-55)//2
        if y>77:b.fill(x,77,z,x,y-1,z,Q)
        b.set(x,y,z,CAP)
    x0=OX+BX*k
    for i in range(-5,6):
        x=x0+k*i
        z1=BZ+int(k>0 and i>=3)
        b.fill(x,69,BZ,x,78,z1,A)
        if i==5 and z1>BZ:
            b.fill(x,69,z1,x,75,z1,S)
            b.set(x,76,z1,Q);b.set(x,77,z1,CAP)
    for z in range(693,716):
        for i in range(-7,8):
            x=x0+k*i
            d=BZ-z
            if abs(i)<=4 and -5<=d<=14:
                b.set(x,68,z,G if abs(i)==4 else Q if abs(i)==3 or z%5==1 else K)
            if d>=0:
                # 弧阶在双扇之前，靠墙两肩作石地。
                f=hypot(i*.91,max(0,d-1))
                j=4 if abs(i)<=5 and d<=1 else min(4,max(0,7-ceil(f)))
            else:
                j=min(4,max(0,6+d)) if abs(i)<=4 else 4 if d==-1 and abs(i)<=5 else 0
            if abs(i) in (4,5) and abs(d)==2:j=4  # 墙肩托住后门柱脚的挑线。
            if j>0:platform(b,x,z,69+j*.5,Q,QT)
    # 原有泽兰堂北台的东西短径在宫墙南面，不把轴线移到观水法。
    xa=4212+25*k
    for x in range(min(xa,x0)-2,max(xa,x0)+3):
        for z in range(712,717):
            if abs(x-x0)<=4 and z<=713 or abs(x-xa)<=1:continue
            b.set(x,68,z,G if z in (712,716) else 'polished_andesite' if z==714 else 'smooth_stone')
    for z in range(709,715):
        for i in (-1,0,1):b.set(xa+i,68,z,'polished_andesite')

def works(b):
    paving(b)
    for k in PAIR:
        slope(b,k)
        hedges(b,k)
        rear(b,k)
    fronts(b)
    backs(b)

def fronts(b):
    """总装方块版。中券敞开，倚柱三面、双卷和冠心以整格取轮廓。"""
    for k in PAIR:
        for i in range(GX-8,GX+9):
            x=OX+k*i
            for z in range(DZ-8,DZ+9):
                a,v=uv(k,x,z)
                width=abs(a)
                if width>6.41 or abs(v)>2.41:continue
                for level in range(15):
                    y=DECK+level
                    depth=abs(v)
                    if level<=5:
                        if width<1.91 or width>4.91:continue
                        flange=abs(width-2.32)<.39 or abs(width-4.49)<.39
                        if depth>1.41+.4*flange+.4*(level==0):continue
                        row=G if level==0 else (C if level in (1,4)else J) if flange else K if width<3 or width>=4 else Q
                    elif level==6:
                        if width<1.91 or width>5.25 or depth>2.01:continue
                        row=Q if depth>1.43 else K
                    elif level<=9:
                        if level==7 and width<1.81 or level==8 and width<1.01:continue
                        if width>(5.14+.35*(level-7))or depth>1.65:continue
                        row=C if abs(width-3.37)<.63 and level==8 or width<.2 and level==9 else Q if width<2.8 else K
                    elif level<13:
                        roof=12-round(max(0,width-2.38)*.56)
                        if level>roof or depth>(2.05 if level==roof else 1.6):continue
                        row=G if level==roof and depth<1.01 else Q if level==roof else C if depth>1.1 and int(width)%2==0 else S
                    else:
                        if width>(2.5 if level==13 else .85) or depth>(1.65 if width<1.1 else 1.0):continue
                        row=C if level==13 else QT
                    b.set(x,y,z,row)

def backs(b):
    """南墙双扇的方块版向内掩，留出正中三格。"""
    for k in PAIR:
        x=OX+BX*k
        for i in PAIR:
            for a in range(2,6):
                u=x+i*a
                b.fill(u,71,BZ-1,u,77,BZ+1,J if a in (3,5) else S)
                b.fill(u,71,BZ-1,u,71,BZ+1,G)
                b.set(u,74,BZ-1,C if a==3 else K)
            for z in range(BZ,BZ+3):
                b.fill(x+2*i,71,z,x+2*i,76,z,'birch_planks')
                b.set(x+2*i,73,z,'stripped_birch_log[axis=z]')
                b.set(x+2*i,76,z,'stripped_birch_log[axis=z]')
        for a in range(-5,6):
            u=x+a
            b.fill(u,77,BZ-1,u,77,BZ+1,C if not a else K)
            b.fill(u,78,BZ-1,u,78,BZ+1,Q)
            # 墙檐在门后延伸，另落低山花。北面挑檐沿墙线。
            b.fill(u,79,BZ-1,u,79,BZ+1,K)
            b.set(u,80,BZ,CAP)
            if abs(a)<=4:
                b.set(u,80,BZ,Q)
                b.set(u,81,BZ,K if abs(a)>2 else S)
                if abs(a)<=2:b.set(u,82,BZ,Q if a else C)
        for i in PAIR:
            b.set(x+i,76,BZ,'smooth_quartz_slab[type=top]')
