"""前后湖十一景。坐标依据、断代取舍及局部复原尺度见 notes/lake.md。

大面布局用底图原始像素，木构和陈设用格。室内助手传入的是脚面标高。
"""
from math import cos, pi, sin
from random import Random

from voxel import B, P
from timber import gallery, gate, hall, pavilion, wall


STONE = "stone_bricks"
EDGE = "smooth_stone"
PATH = "polished_andesite"
POST = "stripped_mangrove_log"
BEAM = "dark_oak_planks"
WOOD = "spruce_planks"
TILE = "deepslate_tiles"
TEAL = "dark_prismarine"
RAIL = "mangrove_fence"
PAPER = "white_stained_glass_pane"
GOLD = "yellow_terracotta"


def _land(b, a, c):
    b.land(*P(*a), *P(*c))


def _plot(b, a, c, mat=PATH, y=68):
    x, z = P(*a)
    X, Z = P(*c)
    b.fill(x, y, z, X, y, Z, mat)


def _walk(b, *points, r=1, mat=PATH):
    for a, c in zip(points, points[1:]):
        x, z = P(*a)
        X, Z = P(*c)
        for i in range(-r, r+1):
            for j in range(-r, r+1):
                b.line(x+i, 68, z+j, X+i, 68, Z+j, mat)


def _range(b, *points, fence=False, width=5):
    for a, c in zip(points, points[1:]):
        x, z = P(*a)
        if fence:
            wall(b, x, 69, z, *P(*c))
        else:
            gallery(b, x, 69, z, *P(*c), width=width)


def _view(b, name, u, v, feet=69):
    x, z = P(u, v)
    if feet == 69 and not b.get(x, 68, z):
        b.set(x, 68, z, PATH)
    b.mark(name, x, feet, z)


def _table(b, x, f, z, kind="tea"):
    for i in (-1, 1):
        b.set(x+i, f, z, "dark_oak_fence")
        b.set(x, f, z+i*2, "spruce_stairs[facing="+("south" if i>0 else "north")+"]")
    b.fill(x-1, f+1, z, x+1, f+1, z, "dark_oak_slab[type=top]")
    b.set(x, f+2, z, {"tea":"flower_pot", "ink":"black_carpet",
                      "bloom":"potted_azalea_bush", "light":"lantern"}[kind])
    if kind == "ink":
        b.set(x-1, f+2, z, "white_carpet")
        b.set(x+1, f+2, z, "candle[lit=true]")


def _bed(b, x, f, z, color="red"):
    """朝南的罩床。两张并铺，柱架、顶和后帐，留侧边上床。"""
    for dx in (-1, 2):
        for dz in (-1, 2):
            b.fill(x+dx, f, z+dz, x+dx, f+3, z+dz, BEAM)
    b.fill(x-1, f+4, z-1, x+2, f+4, z+2, "dark_oak_slab")
    b.fill(x, f, z-1, x+1, f+2, z-1, color+"_wool")
    b.fill(x, f+3, z-1, x+1, f+3, z+2, GOLD)
    for i in range(2):
        for j, end in enumerate(("head", "foot")):
            b.set(x+i, f, z+j, f"{color}_bed[facing=north,part={end}]")


def _throne(b, x, f, z, south=True):
    s = 1 if south else -1
    b.fill(x-3, f, z-s, x+3, f, z+s, WOOD)
    for j in range(-3, 4):
        b.fill(x+j, f+1, z-s, x+j, f+4-(abs(j)//2), z-s,
               "red_terracotta" if j%2==0 else GOLD)
    b.set(x, f+3, z-s, "gold_block")
    for a in (-1, 1):
        b.set(x+a, f+1, z, "dark_oak_fence")
        b.set(x+a*3, f+1, z, "lantern")
    b.set(x, f+1, z, "dark_oak_stairs[facing="+("north" if south else "south")+"]")
    b.fill(x-1, f, z+2*s, x+1, f, z+3*s, "red_carpet")


def _partition(b, x, f, z, r, h=6, along_x=False, moon=False):
    """碧纱橱或圆光罩。"""
    for j in range(-r, r+1):
        u, v = (x+j, z) if along_x else (x, z+j)
        for k in range(h):
            if (moon and j*j+(k-2)**2 <= 7) or (not moon and abs(j)<=1 and k<4):
                continue
            mat = BEAM if k in (0, h-1) or abs(j) in (2, r) else PAPER
            if moon and j*j+(k-2)**2 <= 12:
                mat = POST
            b.set(u, f+k, v, mat)


def _tablet(b,x,y,z,label,facing="south"):
    """坐标是承托题额的实心匾心，四边收框，墙牌本身向外一格。"""
    dx,dz={"south":(0,1),"north":(0,-1),"east":(1,0),"west":(-1,0)}[facing]
    for i in range(-2,3):
        u,v=x+i*dz,z+i*dx
        b.set(u,y,v,GOLD if abs(i)==2 else "blue_terracotta")
        b.set(u,y+1,v,BEAM)
    b.plaque(x+dx,y,z+dz,label,facing=facing)


def _screen(b,x,f,z,along_x=False,shape="round",r=3):
    """内檐罩。上部为三段横披，中心圆光或八方开口，留出地面通道。"""
    for i in range(-r,r+1):
        u,v=(x+i,z) if along_x else (x,z+i)
        for j in range(7):
            a,c=abs(i),abs(j-2)
            if shape=="round":
                hole = a*a+c*c<=7
            elif shape=="octagon":
                hole = a<=2 and c<=2 and a+c<=3
            else:
                hole = a<=1 and j<=3
            if hole:
                mat="air"
            elif a==r or j in (0,6):
                mat=BEAM
            elif j==5:
                mat="birch_trapdoor[half=top]" if i%2 else GOLD
            elif a+c<=4 or a==2 and shape=="square":
                mat="stripped_spruce_wood"
            else:
                mat="dark_oak_fence"
            b.set(u,f+j,v,mat)


def _mirror(b,x,f,z,along_x=True,r=1):
    for i in range(-r,r+1):
        u,v=(x+i,z) if along_x else (x,z+i)
        b.set(u,f,v,BEAM)
        b.fill(u,f+1,v,u,f+3,v,"light_blue_stained_glass" if abs(i)<r else "stripped_dark_oak_wood")
        b.set(u,f+4,v,BEAM)


def _couch(b,x,f,z,r=2,tint="blue"):
    # 依室内样的榻、床罩和足踏，矮榻不使用玩家床。
    b.fill(x-r,f,z-1,x+r,f,z,BEAM)
    b.fill(x-r+1,f+1,z-1,x+r-1,f+1,z,tint+"_carpet")
    for a in (-r,r):
        b.fill(x+a,f+1,z-1,x+a,f+1,z,"spruce_slab")
    b.fill(x-r+1,f,z+1,x+r-1,f,z+1,"spruce_slab")


def _showcase(b,x,f,z):
    b.fill(x-1,f,z,x+1,f+3,z,BEAM)
    b.set(x,f+1,z,"barrel[facing=south]")
    b.set(x,f+2,z,"chiseled_bookshelf[facing=south]")
    b.set(x,f+3,z,"yellow_terracotta")


def _lamp(b, x, f, z, high=5):
    # 临柱悬灯以短吊杆接梁底，避免悬空横木。
    for yy in range(f+high+2,f+high+18):
        if b.get(x,yy,z) not in (None,"air"):
            if yy>f+high+2:
                b.fill(x,f+high+2,z,x,yy-1,z,"chain")
            break
    b.set(x, f+high+1, z, BEAM)
    b.set(x, f+high, z, "lantern[hanging=true]")


def _study(b, x, f, z, spread=3):
    b.fill(x-spread, f, z-2, x-spread, f+3, z+2, "bookshelf")
    b.set(x-spread+1, f, z+2, "lectern[facing=south]")
    _table(b, x+1, f, z, "ink")


def _hall(b, u, v, w, d, bays=3, style="garden", roof="juan",
          *, tile="gray", facing="s", levels=1, base=1, h=None, inside=True, o=2):
    x, z = P(u, v)
    hall(b, x, 69, z, w, d, bays=bays, levels=levels, roof=roof, tile=tile,
         facing=facing, style=style, base=base, h=h, overhang=o, interior=inside)
    if w >= 13 and d>=9:
        for a in (-1, 1):
            i = a*(w//2-2)
            xx,zz=x+(i if facing in "ns" else 0),z+(i if facing in "ew" else 0)
            # 单层屋内可就梁悬灯，重楼的梯井处不再另落吊杆。
            if levels>1 and any("_stairs[" in (b.get(xx,k,zz) or "")
                                for k in range(69+base,69+base+(h or 10))):
                continue
            _lamp(b,xx,69+base,zz,3)
    return x, z


def _measured_front(b,x,f,z,axes,h,line=None,doors=(0,)):
    """按已知柱距重排檐柱、槛墙和额枋。位置用柱心，line 为内檐的 Z 坐标。"""
    end=f+h-3
    for zz in (z,) if line in (None,z) else (z,line):
        b.fill(x+axes[0],f,zz,x+axes[-1],end-1,zz,"air")
        b.fill(x+axes[0],end,zz,x+axes[-1],end,zz,TEAL)
        b.fill(x+axes[0],end+1,zz,x+axes[-1],end+1,zz,BEAM)
        for col in axes:
            b.set(x+col,f,zz,EDGE)
            b.fill(x+col,f+1,zz,x+col,end-1,zz,POST)
            if line is not None:
                b.fill(x+col,end+1,z,x+col,end+1,line,"dark_oak_log[axis=z]")
    if line is None:
        return
    for a,c in zip(axes,axes[1:]):
        centre=(a+c)//2
        opening=centre in doors
        for i in range(a+1,c):
            if opening and abs(i-centre)<=min(2,(c-a-2)//2):
                continue
            u=x+i
            b.fill(u,f,line,u,f+1,line,BEAM)
            b.fill(u,f+2,line,u,end-1,line,PAPER if i!=centre else "mangrove_planks")
            if opening or i in (a+1,c-1):
                b.fill(u,f+2,line,u,end-1,line,"mangrove_fence")
            b.set(u,end-1,line,"mangrove_planks")


def _pav(b, u, v, size=9, sides=4, tile="gray"):
    x, z = P(u, v)
    pavilion(b, x, 69, z, size, sides=sides, tile=tile)
    return x, z


def _gallery_pavilion(b,u,v):
    """方亭与转角廊套接。北面用通枋连两角柱，留空亭中进深。"""
    x,z = _pav(b,u,v,9)
    b.fill(x,70,z-2,x,73,z-2,"air")
    b.fill(x-3,74,z-2,x+3,74,z-2,"dark_oak_log[axis=x]")
    for k in (-4,4):
        b.fill(x+k,74,z-3,x+k,74,z-2,"dark_oak_log[axis=z]")


def _ruyi_bridge(b,x,z,Z):
    """前湖东南。两石座各八格，中铺十一格通长桥板。桥外余段作引道。"""
    mid=(z+Z)//2
    # 569 表六、图106至109。近孔角柱与柱上横梁分开，浅色卷纹自桥心下卷。
    # y70..66，首列靠角柱。以石色轮廓代七八厘米浮雕，不另向河中出挑。
    scroll=("##.....","..##...",".#..###",".##.#..","..##...")
    for v in range(z,Z+1):
        q=abs(v-mid)
        if q>13:
            # 两岸引道另作，栏扇与桥板不铺到岸上。
            b.fill(x-3,61,v,x+3,67,v,STONE)
            b.fill(x-3,68,v,x+3,68,v,EDGE)
            for s in (-3,3):
                b.set(x+s,65,v,"polished_andesite")
                b.set(x+s,68,v,"polished_andesite")
                if q<=16:
                    b.set(x+s,69,v,"polished_andesite_slab")
            continue
        if q<=5:
            b.water(x-4,v,x+4,v)
            # 通板顺跨，保留板下整孔。原件厚度与提环不在格网中加厚放大。
            for i in range(-3,4):
                timber="dark_oak" if abs(i)==3 else "spruce"
                b.set(x+i,71,v,"stripped_"+timber+"_log[axis=z]")
            h=71
        else:
            # 410 x 345 厘米的座，层砌内芯外包条石。两翼不出雁翅。
            h=71-max(0,(q-7)//2)
            b.fill(x-3,61,v,x+3,65,v,STONE)
            b.fill(x-3,66,v,x+3,h-1,v,"bricks")
            b.fill(x-3,66,v,x+3,66,v,"polished_andesite")
            if q==6:
                b.fill(x-3,67,v,x+3,69,v,"polished_andesite")
                b.fill(x-3,70,v,x+3,70,v,"polished_diorite")
            elif q==13:
                b.fill(x-3,67,v,x+3,67,v,"polished_andesite")
            for s in (-1,1):
                a=x+3*s
                b.set(a,65,v,"polished_andesite")
                if q==6:
                    b.fill(a,66,v,a,69,v,EDGE)
                else:
                    for y in range(66,h):
                        mark=scroll[70-y][q-7]
                        b.set(a,y,v,"calcite" if mark=="#" else "tuff")
            # 样011-3。石踏跺居中，外有地伏。压缩为六个半格高差。
            face="south" if v<mid else "north"
            tread="polished_diorite_stairs[facing="+face+"]" if q in (8,10,12) else "polished_diorite"
            b.fill(x-2,h,v,x+2,h,v,tread)
            for s in (-3,3):
                b.set(x+s,h,v,EDGE)
        # 两面共十八扇，桥心三扇，向两头各三扇。短端栏略高，木色取蓬壶图。
        for s in (-3,3):
            a=x+s
            if q in (2,6,9,11,13):
                b.set(a,h+1,v,"stripped_dark_oak_log")
                b.set(a,h+2,v,"dark_oak_slab" if q!=13 else BEAM)
            else:
                b.set(a,h+1,v,"dark_oak_fence")
                b.set(a,h+2,v,"dark_oak_slab" if q==12 else "dark_oak_trapdoor[half=bottom]")


def _island_crossing(b,x,z,X,Z,form):
    """九洲五桥。二处单孔石座桥、三处双排桩三孔木桥。"""
    if form=="ruyi":
        return _ruyi_bridge(b,x,z,Z)
    n=max(abs(X-x),abs(Z-z))
    wood=form in ("three","three_zong")
    r=3 if wood else 4
    dx,dz=(1,0) if abs(Z-z)>=abs(X-x) else (0,1)
    # 样011-3两处三孔桥。按水流横过桥轴，在原桩排两侧放出过水口。
    # 转岸取样图走向，端点仍接既有引桥。桥面与桩位不随岸边移动。
    banks={}
    if form=="three" and (x,z,X,Z)==(1096,2184,1144,2180):
        banks={2176:(1113,1136),2178:(1110,1136),2181:(1107,1136),
               2182:(1107,1136),2185:(1110,1142),2186:(1112,1142),
               2188:(1118,1142),2190:(1121,1142)}
    elif form=="three" and (x,z,X,Z)==(1484,2040,1544,2020):
        # 样010-3、011-3桥西有沿岸余地。端栏从第三列起，让出两格串接东山夹路。
        b.fill(1484,68,2036,1485,68,2036,PATH)
        # 对岸斜路止于 Z2031，转角八格补至廊西阶前。铺法沿用原路。
        b.fill(1555,68,2032,1556,68,2035,PATH)
        banks={2017:(1485,1531),2021:(1487,1530),2027:(1488,1530),
               2030:(1491,1530),2033:(1489,1528),2035:(1495,1527),
               2038:(1497,1526),2041:(1499,1527),2043:(1508,1528)}
    elif form=="three_zong" and (x,z,X,Z)==(1092,2040,1136,2064):
        # 样011-3西北口。斜桥横过河弯，岛岸在转角楼外收向南，西岸相对凸出。
        # 保留两端原石座与两排柏桩的位置。过水按河道横断面，不能顺斜板挖成长槽。
        banks={2039:(1115,1131),2042:(1111,1131),2045:(1106,1131),
               2048:(1103,1130),2053:(1103,1129),2056:(1105,1128),
               2059:(1108,1126),2062:(1107,1126),2065:(1104,1125)}
    edges={}
    rows=sorted(banks)
    for t,T in zip(rows,rows[1:]):
        l,h=banks[t]
        L,H=banks[T]
        for a in range(t,T+1):
            edges[a]=(l+round((L-l)*(a-t)/(T-t)),h+round((H-h)*(a-t)/(T-t)))
    for a,(left,right) in edges.items():
        b.water(left,a,right,a)
    for i in range(n+1):
        u=x+round(i*(X-x)/n)
        v=z+round(i*(Z-z)/n)
        m=min(i,n-i)
        if wood:
            h=68+min(2,m//4)
            end=m<=2
            # 两岸台足，桩仅在三分点，留三孔。
            if not end and edges:
                # 原先全桥等宽压出水槽，两岸路头下改成缓收的土坡。
                for a in range(v-r,v+r+1):
                    left,right=edges[a]
                    if not left<=u<=right:
                        b.land(u,a,u,a,65+min(3,max(left-u,u-right)))
            elif not end:
                b.water(u-r*dx,v-r*dz,u+r*dx,v+r*dz)
            if end:
                b.fill(u-r*dx,61,v-r*dz,u+r*dx,h-1,v+r*dz,STONE)
            elif i in (round(n/3),n-round(n/3)):
                for j in (-r+1,0,r-1):
                    b.fill(u+j*dx,61,v+j*dz,u+j*dx,h-2,v+j*dz,"spruce_log")
                b.fill(u-r*dx,h-1,v-r*dz,u+r*dx,h-1,v+r*dz,BEAM)
            for j in (-r+1,r-1):
                b.set(u+j*dx,h-1,v+j*dz,BEAM)
        else:
            # 南大桥两段石阶夹一孔，踏步疏于如意桥。孔宽继续随水道。
            h=68+min(3,m//3)
            if abs(i-n//2)<=6:
                b.water(u-r,v,u+r,v)
                b.fill(u-r,h-1,v,u+r,h-1,v,STONE)
            else:
                b.fill(u-r,61,v,u+r,h-1,v,STONE)
                for sign in (-1,1):
                    a=u+r*sign
                    b.fill(a,65,v,a,h-1,v,"polished_andesite")
        b.fill(u-r*dx,h,v-r*dz,u+r*dx,h,v+r*dz,WOOD if wood else EDGE)
        # 引坡上下不必整格跳。西北斜桥的落岸另按基福堂西墙下旧路处理。
        if form=="three" and m in (4,8):
            facing="east" if i<n//2 else "west"
            b.fill(u,h,v-r+1,u,h,v+r-1,"spruce_stairs[facing="+facing+"]")
        elif not wood and m in (3,6,9):
            facing="south" if i<n//2 else "north"
            b.fill(u-r+1,h,v,u+r-1,h,v,"polished_andesite_stairs[facing="+facing+"]")
        b.fill(u,h+1,v,u,h+3,v,"air")
        if edges and x==1484 and i<2:
            continue
        for s in (-r,r):
            a,c=u+s*dx,v+s*dz
            if m%5==0 or (edges and x==1484 and i==2):
                b.fill(a,h+1,c,a,h+2,c,POST if wood else "polished_diorite")
                b.set(a,h+3,c,"spruce_slab" if wood else "polished_diorite_slab")
            else:
                b.set(a,h+1,c,RAIL if wood else "diorite_wall")


def _bend_rails(b,x,z,X,Z,n,dx,dz,y,rise,r,stone):
    """后湖北面两座斜桥。外转角不挤占踏面，低栏用短立柱与高栏相接。"""
    rail="diorite_wall" if stone else RAIL
    if stone:
        # 北口外侧三列原水，防桥脚向外自动生土。
        b.water(1007,1753,1009,1753)
    post="polished_diorite" if stone else POST
    cap="polished_diorite_slab" if stone else "mangrove_slab"
    for side in (-1,1):
        line=[]
        for i in range(n+1):
            a=x+round(i*(X-x)/n)+side*r*dx
            c=z+round(i*(Z-z)/n)+side*r*dz
            h=y+round(rise*(1-(2*i/n-1)**2))
            if line:
                u,v,w=line[-1]
                if u!=a and v!=c:
                    e,f,j=(u,v,w)if (a-u)*dx*side+(c-v)*dz*side>0 else(a,c,h)
                    e+=side*dx
                    f+=side*dz
                    # 逐个对照原岸线，仅在原有水面的列内守住水位。
                    if (stone and 1758<=f<=1808)or(not stone and 1121<=e<=1139):
                        b.water(e,f,e,f)
                    b.set(e,j-1,f,STONE if stone else BEAM)
                    b.set(e,j,f,EDGE if stone else WOOD)
                    b.set(e,j+1,f,rail)
                    line.append((e,f,j))
            line.append((a,c,h))
        for A,C in zip(line,line[1:]):
            assert abs(A[0]-C[0])+abs(A[1]-C[1])==1
            if A[2]!=C[2]:
                assert abs(A[2]-C[2])==1
                a,c,j=A if A[2]<C[2]else C
                b.fill(a,j+1,c,a,j+2,c,post)
                b.set(a,j+3,c,cap)


def _bridge(b, a, c, *, stone=False, rise=2, r=3, rails=True, y=68,island=None,treads=False,bends=False):
    """拱顶按格离散，桥台下及木桥排桩间均透水。"""
    x, z = P(*a)
    X, Z = P(*c)
    if island:
        return _island_crossing(b,x,z,X,Z,island)
    n = max(abs(X-x), abs(Z-z))
    dx, dz = (1, 0) if abs(Z-z)>=abs(X-x) else (0, 1)
    for i in range(n+1):
        px, pz = x+round(i*(X-x)/n), z+round(i*(Z-z)/n)
        h = y + round(rise * (1-(2*i/n-1)**2))
        m = min(i, n-i)
        if 4<=m and y==68 and X!=x and Z!=z:
            b.water(px-dx*r, pz-dz*r, px+dx*r, pz+dz*r)
        if stone:
            low = 61 if m<4 else h-1-round(4*(1-2*m/n)**3)
            b.fill(px-r*dx, low, pz-r*dz, px+r*dx, h-1, pz+r*dz, STONE)
        elif m in (1, 2) or i%8==4:
            for j in (1-r, r-1):
                b.fill(px+dx*j, 61, pz+dz*j, px+dx*j, h-1, pz+dz*j, "spruce_log")
            b.fill(px-dx*r, h-1, pz-dz*r, px+dx*r, h-1, pz+dz*r, BEAM)
        b.fill(px-dx*r, h, pz-dz*r, px+dx*r, h, pz+dz*r, EDGE if stone else WOOD)
        if rails:
            for j in (-r, r):
                xx, zz = px+dx*j, pz+dz*j
                b.set(xx, h+1, zz, "diorite_wall" if stone else RAIL)
                if i%6 == 0 or m==0:
                    b.fill(xx, h+1, zz, xx, h+2, zz, "polished_diorite" if stone else POST)
                    b.set(xx, h+3, zz, "polished_diorite_slab" if stone else "mangrove_slab")
    if bends:
        assert rails and treads and rise==3 and r==3
        _bend_rails(b,x,z,X,Z,n,dx,dz,y,rise,r,stone)
    if treads:
        # 两头按现有桥冠离散坡度逐排接阶。斜桥以长向为主轴，踏步沿扇面折移。
        # 仅改两栏之内的实板或石面，梁下净空、桥身和原排桩不变。
        assert rails and y==68 and n>12
        h0=y
        forward,back=(("south","north")if Z>z else("north","south"))if dx else (("east","west")if X>x else("west","east"))
        for i in range(1,n+1):
            h1=y+round(rise*(1-(2*i/n-1)**2))
            if h1!=h0:
                assert abs(h1-h0)==1
                k=i if h1>h0 else i-1
                a0,c0=x+round(k*(X-x)/n),z+round(k*(Z-z)/n)
                for j in range(1-r,r):
                    b.set(a0+j*dx,max(h1,h0),c0+j*dz,("stone_brick"if stone else"spruce")+"_stairs[facing="+(forward if h1>h0 else back)+"]")
            h0=h1
    if n>=8 and y==68 and (X==x or Z==z):
        if X==x:
            b.water(x-r,min(z,Z)+4,x+r,max(z,Z)-4)
        else:
            b.water(min(x,X)+4,z-r,max(x,X)-4,z+r)
    if rails:
        for i in range(n+1):
            px, pz = x+round(i*(X-x)/n), z+round(i*(Z-z)/n)
            b.fill(px, y+1+round(rise*(1-(2*i/n-1)**2)), pz,
                   px, y+3+round(rise*(1-(2*i/n-1)**2)), pz, "air")


def _tree(b, u, v, n, kind="cherry", h=9):
    """梢头不规则的花木、桐、松。"""
    x, z = P(u, v)
    rnd = Random(n)
    crown = kind+"_leaves[persistent=true]"
    trunk = kind+"_log"
    b.set(x, 68, z, "grass_block")
    b.fill(x, 69, z, x, 68+h, z, trunk)
    for i in range(5):
        theta = i*2*pi/5 + rnd.uniform(-.4, .4)
        dx, dz = round(cos(theta)*3), round(sin(theta)*3)
        y = 68+h+rnd.randint(-1, 2)
        b.branch(x, 66+h, z, x+dx, y, z+dz, trunk)
        # 从枝梢向外长叶，外缘随机取舍，只让有相邻枝叶的候选格落叶。
        leaves = []
        for p in range(-2, 3):
            for q in range(-2, 3):
                for j in (-1, 0, 1, 2):
                    if p*p+q*q+j*j*1.7 <= rnd.uniform(3.5, 9):
                        pt = (x+dx+p, y+j, z+dz+q)
                        if b.get(*pt) is None:
                            leaves.append((abs(p)+abs(q)+abs(j),pt))
        for _, (a,f,c) in sorted(leaves):
            if any(b.get(a+s,f+t,c+r) in (trunk,crown)
                   for s,t,r in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))):
                b.set(a,f,c,crown)


def _court_stones(b,x,z,ridges):
    """低根石、大小凸峰与半格石脚。避开殿柱、踏步和主路。"""
    rnd=Random(x*61+z)
    profile={}
    for u,v,height,r in ridges:
        for i in range(-r,r+1):
            for j in range(-r,r+1):
                if i*i+j*j>r*r+1:continue
                a,c=x+u+i,z+v+j
                h=max(1,round(height*(1-(i*i+j*j)/(r+.75)**2)*rnd.uniform(.78,1.1)))
                profile[a,c]=max(h,profile.get((a,c),0))
    for (a,c),h in profile.items():
        if b.get(a,68,c) in (PATH,EDGE):continue
        if any(b.get(a,y,c) is not None for y in range(69,70+h)):continue
        b.set(a,68,c,"tuff")
        stone=rnd.choice(("stone","andesite","tuff","mossy_cobblestone"))
        b.fill(a,69,c,a,68+h,c,stone)
        if h>2:
            b.set(a,69,c,"andesite")
            if rnd.random()<.65:b.set(a,69+h,c,"cobblestone_slab")
        elif rnd.random()<.5:
            b.set(a,68+h,c,"andesite_slab")


def _rock(b, u, v, height, seed=0):
    x, z = P(u, v)
    rnd = Random(seed+z)
    for i in range(-3, 4):
        for j in range(-3, 4):
            k = round(height * (1-(i*i+j*j)/13) * rnd.uniform(.48, 1))
            if k>0:
                b.fill(x+i, 68, z+j, x+i, 68+k, z+j,
                       rnd.choice(("andesite", "stone", "cobblestone", "mossy_cobblestone")))


def _dock(b, u, v, r=4, y=68, s=1):
    x, z = P(u, v)
    for i in range(y-65):
        b.fill(x-r, 61, z+i*2*s, x+r, y-i, z+(2*i+1)*s, STONE)
        b.fill(x-r, y-i, z+i*2*s, x+r, y-i, z+(2*i+1)*s, EDGE)
        for j in (-r, r):
            b.fill(x+j, y-i+1, z+2*i*s, x+j, y-i+1, z+(2*i+1)*s, "polished_diorite")
    b.water(x-r, z+2*s, x+r, z+s*(2*(y-65)+2))


def _wan_revetment(b, px, pz, i, j, across, corner, on_post):
    # 样053-1-2 的八个短折，宽口连框约七格，内收一格余五格。
    # 周廊外沿为第八格，石框进到第七格柱足下即止，不动水层。
    # 外口上棱退半格，内喉净空仍一格。未据平面臆造券形或夹墙暗道。
    jamb = across in (15,21)
    mouth = 16<=across<=20
    if mouth:
        facing = ("east" if i<0 else "west") if abs(i)==8 else ("south" if j<0 else "north")
        b.set(px,67,pz,f"polished_diorite_stairs[facing={facing},half=top]")
    elif corner or jamb:
        b.fill(px,66,pz,px,68,pz,"polished_diorite")
    else:
        b.set(px,66,pz,PATH)
        b.set(px,67,pz,EDGE)
    # 绢本第十三景与图98同见下部条石、角部立石和压顶下碎拼一层。
    # 色泽及拼缝概括。明间踏垛两侧收白边，栏端抵垂带。
    cheek = j==44 and i in (14,22)
    if mouth or cheek:
        b.set(px,68,pz,EDGE)
    elif not (corner or jamb):
        b.set(px,68,pz,"sandstone_wall")
    # 东北桥口，留原有三格桥面和两根桥桩，补齐桥端两侧一格。
    if not (j==44 and 15<=i<=21 or i==44 and -38<=j<=-34):
        pale = corner or cheek or (on_post and not (j==44 and 13<=i<=23))
        b.set(px,70,pz,"birch_fence" if pale else "mangrove_fence")


def _wan_shell(b, x, z):
    # 053-4 的九组空间。四个五开间和四个三开间以九格柱距收在同一方网内。
    # 各屋面取连续脊线的距离包络，解决内外八个转角和正中四向交接。
    axes = [(-36, -36, 0, -36), (36, -36, 36, 0),
            (0, 36, 36, 36), (-36, 0, -36, 36),
            (0, -36, 0, 36), (-36, 0, 36, 0)]
    def bay(i):
        # 廊柱随内柱线。转接处从 ±36 轴向内退四格，不能用 ±31 代替 ±32。
        return abs(i) in (4,13,22,32,40)
    def dist(i, j):
        return min(max(a-i, i-c, d-j, j-e, 0) for a,d,c,e in axes)
    b.water(x-55, z-49, x+45, z+54)
    for i in range(-46, 47):
        for j in range(-46, 47):
            d = dist(i, j)
            if d>10:
                continue
            px, pz = x+i, z+j
            if d<=8:
                # 样053-1-2 四对涵口，水横穿各连宇当中一间，不沿纵脊或开到四梢。
                # 图上口宽约六成柱距，未见券高和水深，留一格出水净空。此处已在 b.water 内。
                along,across = sorted((abs(i),abs(j)))
                if 16<=across<=20:
                    # 卷1页229–230记四对涵口，未见砖面铺底定例。Y61 留原基础，Y62 以河床材料覆盖。
                    b.set(px,61,pz,STONE)
                    silt = ("clay","gravel","clay","stone","gravel","dirt","sand","clay","gravel","clay","gravel")
                    b.set(px,62,pz,Random(px*98317+pz*137+1860).choice(silt))
                    b.fill(px,63,pz,px,65,pz,"water")
                    b.fill(px,67,pz,px,68,pz,EDGE if along>=7 else STONE)
                else:
                    b.fill(px,61,pz,px,68,pz,STONE)
                    if along>=7 and across in (15,21):
                        b.fill(px,65,pz,px,67,pz,"polished_andesite")
                # 踏步与桥头留口，栏与廊柱分列两线。砖石与室内木地板按格网概括。
                floor = EDGE if d==8 else PATH
                if d<4:
                    floor = BEAM if d==3 else WOOD
                    if d<3 and (bay(i) or bay(j)):
                        floor = "stripped_spruce_wood"
                b.set(px,69,pz,floor)
                if d==8:
                    turn = ((dist(i-1,j)==8 or dist(i+1,j)==8)
                            and (dist(i,j-1)==8 or dist(i,j+1)==8))
                    on_post = bay(i) and j%36 in (8,28) or bay(j) and i%36 in (8,28)
                    _wan_revetment(b,px,pz,i,j,across,turn,on_post)
            if d==4:
                # 053-4 不宜等距处处开门。中宇两侧砌实，台后从外廊分入两厢。
                doors = ((18,40),(-36,-40),(-18,-40),(-9,-40),(0,-40),
                         (-4,18),(4,18),(4,-27),(4,-18),
                         (40,-9),(-32,18))
                opening = any((i==a and abs(j-c)<=1 if a in (-4,4,40,-32)
                               else j==c and abs(i-a)<=1) for a,c in doors)
                solid = abs(j)==4 and 4<abs(i)<13
                if not opening:
                    b.set(px,70,pz,BEAM)
                    pane = PAPER if (i+j)%3 else "dark_oak_fence"
                    if solid:
                        b.fill(px,71,pz,px,75,pz,"white_terracotta")
                    else:
                        b.fill(px,71,pz,px,73,pz,pane)
                        b.set(px,74,pz,BEAM)
                        b.set(px,75,pz,"dark_oak_fence")
                else:
                    b.set(px,74,pz,BEAM)
                    b.set(px,75,pz,"mangrove_fence")
                b.set(px,76,pz,TEAL)
                b.set(px,77,pz,BEAM)
                if bay(i) and bay(j):
                    b.fill(px,70,pz,px,76,pz,POST)
            if d==7:
                b.set(px,77,pz,BEAM)
                # 外转角有角柱，长面只按开间设柱。旧模取余会在平直段多一根贴柱。
                turn = ((dist(i-1,j)==7 or dist(i+1,j)==7)
                        and (dist(i,j-1)==7 or dist(i,j+1)==7))
                if turn or bay(i) and j%36 in (7,29) or bay(j) and i%36 in (7,29):
                    b.fill(px,71,pz,px,75,pz,POST)
                    b.set(px,70,pz,"polished_diorite")
                    b.set(px,76,pz,TEAL)
            if d<=7 and (bay(i) or bay(j)):
                b.set(px,77,pz,BEAM)
                if 4<d<7:
                    b.set(px,76,pz,TEAL if d==6 else BEAM)
            # 抬角、筒瓦、垂脊。中心和转折点皆为同一层屋盖。
            corner = abs(i-round(i/36)*36)==abs(j-round(j/36)*36)==d
            k = round(.72*(10-d)+.065*(10-d)**2) + (max(0,d-7) if corner else 0)
            y = 78+k//2
            b.set(px,y-1,pz,TILE if d>5 else BEAM)
            b.set(px,y,pz,TILE if k%2 else "deepslate_tile_slab")
            if d==0 or corner:
                b.set(px,y,pz,"polished_deepslate")
                b.set(px,y+1,pz,"polished_deepslate_slab")
            if d==0 and (i+j)%9==0 and (i,j)!=(0,-27):
                _lamp(b,px,70,pz,6)
    # 脊端收头及正门额。外廊净宽两格。
    for i,j in ((-36,-36),(0,-36),(36,-36),(36,0),(36,36),(0,36),(-36,36),(-36,0)):
        b.set(x+i,86,z+j,"polished_blackstone_wall")


def _wan_seat(b, x, z, dx, dz):
    # 朝向用坐者面向表示。阶梯背倚屏心，两翼折向前，正中地平出一级踏脚。
    def put(a,y,c,m):
        b.set(x+a*dz+c*dx,y,z-a*dx+c*dz,m)
    back={(0,1):"north",(0,-1):"south",(-1,0):"east",(1,0):"west"}[dx,dz]
    for a in range(-2,3):
        for c in (-1,0,1):
            put(a,70,c,BEAM if abs(a)==2 else "mangrove_planks")
        for y in range(71,76):
            mat=POST if abs(a)==2 else "red_terracotta"
            if y in (71,75):
                mat=BEAM
            if not a and y in (72,74):
                mat=GOLD
            if y==73 and not a:
                mat="gold_block"
            put(a,y,-1,mat)
        if abs(a)<=1:
            put(a,71,1,"red_carpet")
    for t in (-1,1):
        put(t,71,0,RAIL)
        put(3*t,70,0,BEAM)
        put(3*t,70,1,BEAM)
        put(3*t,71,1,"lantern")
        for y in range(71,75):
            put(3*t,y,0,GOLD if y==73 else BEAM)
            put(2*t,y,0,"mangrove_fence")
    put(0,71,0,"dark_oak_stairs[facing="+back+"]")
    put(0,70,2,"spruce_slab")
    for a in (-1,0,1):
        put(a,70,3,"red_carpet")


def _wan_silk(b, x, z, across=False, gap=1):
    # 碧纱橱，中心为折开的隔扇。纱心、绦环板、上槛分层。
    for a in range(-3,4):
        u,v=(x+a,z) if across else (x,z+a)
        if abs(a)>gap:
            b.set(u,70,v,BEAM)
            b.fill(u,71,v,u,73,v,POST if abs(a)==gap+1 else "cyan_stained_glass_pane")
        b.set(u,74,v,BEAM)
        b.set(u,75,v,"mangrove_fence")
        b.set(u,76,v,BEAM)


def _wan_small(b, x, z, offset=0):
    # 板墙门套，一扇净口，用壁板的深浅和门楣示出边框。
    for i in range(-3,4):
        a=abs(i-offset)
        if a:
            b.fill(x+i,70,z,x+i,73,z,POST if a==1 else WOOD)
        b.set(x+i,74,z,GOLD if a==1 else BEAM)
        b.set(x+i,75,z,"stripped_spruce_wood")
        b.set(x+i,76,z,BEAM)


def _wan_south(b, x, z):
    # 样053-4 正宇中三间贯通。西梢小门正对北向座，东梢座向西。
    _wan_seat(b,x+18,z+34,0,1)
    _wan_seat(b,x,z+38,0,-1)
    _wan_seat(b,x+37,z+36,-1,0)
    _tablet(b,x+18,75,z+43,"萬方安和")
    # 样053-3、053-4正门六格。两心扇开，余扇分立两侧，净口与两旁镜橱不动。
    # 九格柱距偏半格，西边余一格归边梃。裙板、扇心和梃色参绢本概括。
    door=x+18
    b.fill(door-4,70,z+40,door-4,75,z+40,BEAM)
    for side in (-1,1):
        jamb,leaf=door+2*side,door+3*side
        for u in (jamb,leaf):
            b.set(u,70,z+40,BEAM)
            b.set(u,71,z+40,"mangrove_planks" if u==leaf else "stripped_mangrove_wood")
            b.fill(u,72,z+40,u,73,z+40,RAIL)
            b.set(u,75,z+40,RAIL if u==leaf else POST)
    for i,u,title,side in ((7,4,"佳氣迎人","east"),(29,32,"對溪山","west")):
        _wan_silk(b,x+u,z+36)
        _tablet(b,x+u,75,z+36,title,side)
        # 样053-4 图126。镜座平面南北跨度约三成柱距，两端有横足，中心距橱约三格。
        # 橱上额仍归原门。镜框顶收至 Y73.5，保留明间向两次间仰视的空隙。
        v=x+i
        step=1 if i==7 else -1
        for j in (35,36,37):
            k=z+j
            b.set(v,70,k,BEAM)
            b.set(v,73,k,"dark_oak_slab")
            b.fill(v,71,k,v,72,k,"light_blue_stained_glass")
            b.fill(v-step,71,k,v-step,72,k,"light_gray_concrete")
            if j!=36:
                b.fill(v-1,70,k,v+1,70,k,BEAM)
                b.set(v-step,73,k,"spruce_slab")
                b.set(v+step,71,k,"dark_oak_fence")
            else:
                b.set(v-step,70,k,"mangrove_planks")
        # 门旁两侧槅扇以木裙板承纱心，上槛下加透空横格。
        for t in (-1,1):
            b.set(x+u,71,z+36+t*3,"mangrove_planks")
            b.set(x+u,73,z+36+t*3,"dark_oak_fence")
            b.set(x+u,74,z+36+t*2,POST)
    _wan_small(b,x,z+32)
    _bed(b,x-2,70,z+27,"yellow")
    for s in (-1,1):
        # 栏杆罩收在两侧隔扇内，正当门口不横封。
        b.fill(x+3*s,70,z+16,x+3*s,70,z+17,RAIL)
        b.fill(x+3*s,70,z+20,x+3*s,70,z+21,RAIL)
        for j in (16,21):
            b.fill(x+s*3,70,z+j,x+s*3,74,z+j,BEAM)
            b.fill(x-3,75,z+j,x+3,75,z+j,BEAM)
    # 两口同套，西侧可行，东扇闭合。线法只示出收束的屋宇和近水色。
    for a in (-2,2):
        for i in (-1,1):
            b.fill(x+a+i,70,z+15,x+a+i,74,z+15,POST)
            b.set(x+a+i,74,z+15,GOLD)
        b.set(x+a,74,z+15,BEAM)
    b.fill(x-3,75,z+15,x+3,76,z+15,WOOD)
    b.fill(x+2,70,z+15,x+2,73,z+15,BEAM)
    b.fill(x+2,71,z+15,x+2,72,z+15,"stripped_dark_oak_wood")
    b.fill(x-1,70,z+15,x+1,74,z+15,BEAM)
    for i in (-1,0,1):
        b.set(x+i,71,z+15,"cyan_terracotta")
        b.set(x+i,72,z+15,"cut_sandstone" if not i else "green_terracotta")
        b.set(x+i,73,z+15,"gray_terracotta" if not i else "light_blue_terracotta")
    b.fill(x-1,74,z+15,x+1,74,z+15,POST)


def _wan_core(b, x, z):
    # 南面落地罩，北面依次落地罩、圆光罩、板壁小门。
    _screen(b,x,70,z+5,True,"square")
    _screen(b,x,70,z-4,True,"square")
    _screen(b,x,70,z-9,True)
    _wan_small(b,x,z-13,1)
    _lamp(b,x+2,70,z-11,4)
    _lamp(b,x-2,70,z+11,4)
    _tablet(b,x,75,z-4,"四方寧靜")
    for s in (-1,1):
        for t in (-1,1):
            b.fill(x+s*3,70,z+t*3,x+s*3,76,z+t*3,POST)
            b.fill(x+s*3,75,z+t*3,x+s*3,75,z+t,BEAM)
            b.fill(x+s*3,75,z+t*3,x+s,75,z+t*3,BEAM)
            b.set(x+s*2,74,z+t*3,RAIL)
    _wan_book_doors(b,x,z)
    for i in range(-2,3):
        for j in range(-2,3):
            rim=max(abs(i),abs(j))==2
            b.set(x+i,70,z+j,("brown" if rim else "yellow" if i==j==0
                               else "red")+"_carpet")


def _wan_stage(b, x, z):
    # 取样053-4修改层。台口落窗，演员由北外廊入两侧后台，在侧面登台。
    c=x-27
    for j in (-32,-4):
        # 两处中扇支起见水，保留两侧窗与上格。开扇幅度为通视推排。
        b.fill(c-3,71,z+j,c+3,74,z+j,"light_gray_stained_glass_pane")
        b.fill(c-1,71,z+j,c+1,73,z+j,"air")
        b.set(c,74,z+j,BEAM)
        b.fill(c-1,74,z+j+(1 if j==-32 else -1),c+1,74,z+j+(1 if j==-32 else -1),
               "spruce_trapdoor[half=top]")
        b.fill(c-3,75,z+j,c+3,75,z+j,BEAM)
        for i in (-3,-1,1,3):
            b.set(c+i,74,z+j,RAIL)
        # 两窗外框归柱线，中间七格仍按原启扇留空。
        for s in (-1,1):
            b.fill(c+s*4,70,z+j,c+s*4,75,z+j,BEAM)
            b.fill(c+s*4,71,z+j,c+s*4,73,z+j,PAPER)
    b.fill(c-4,70,z-39,c+4,70,z-33,"mangrove_planks")
    # 样053-4 台侧登场，053-3 台北旧隔在改图中仅余淡迹。背板收回北檐线，
    # 木下裙、透空上槛作示意。不占台面另起屏，不把演出用地毯、幔子留作常装。
    for i in range(-4,5):
        b.fill(c+i,71,z-40,c+i,73,z-40,POST if i in (-4,4) else
               "stripped_dark_oak_log" if abs(i)==2 else "stripped_spruce_wood")
        b.set(c+i,74,z-40,"dark_oak_log[axis=x]")
        b.set(c+i,75,z-40,BEAM if abs(i) in (2,4) else "dark_oak_fence")
    for s in (-1,1):
        # 上下场门在两侧近北端，门下半步登台，门楣抵梁。
        a=c+5*s
        b.fill(a,70,z-39,a,76,z-33,BEAM)
        b.fill(a,71,z-38,a,74,z-37,"air")
        for j in (-39,-36):
            b.fill(a,71,z+j,a,75,z+j,POST)
        b.fill(a,75,z-38,a,75,z-37,"dark_oak_log[axis=z]")
        b.fill(a,71,z-35,a,74,z-34,"stripped_spruce_wood")
        b.fill(a,72,z-35,a,73,z-35,"dark_oak_fence")
        b.fill(a+s,70,z-38,a+s,70,z-37,"spruce_stairs[facing="+("west" if s==1 else "east")+"]")
        # 样053-4。内侧为附台，外侧另有窄间，不能把整次间作附台。
        # 隔线北段短框同台侧上、下场门相对，按经窄间转入后场处理。
        edge=c+10*s
        b.fill(edge,70,z-40,edge,76,z-33,BEAM)
        b.fill(edge,71,z-39,edge,74,z-33,"stripped_spruce_wood")
        # 北外廊入窄间，侧穿入后场。附台北窗留槛，前后分界居室深之半。
        b.fill(edge+s,70,z-40,edge+2*s,73,z-40,"air")
        b.fill(edge+s,74,z-40,edge+2*s,75,z-40,BEAM)
        b.fill(edge,70,z-38,edge,73,z-37,"air")
        b.fill(edge,74,z-38,edge,74,z-37,BEAM)
        b.fill(c+7*s,70,z-40,c+9*s,70,z-40,BEAM)
        b.fill(c+7*s,71,z-40,c+9*s,73,z-40,PAPER)
        b.set(c+8*s,73,z-40,"dark_oak_fence")
        # 两侧窄间南端也有双格短框，未能断为常开门。下裙上格，贴外隔立梃。
        b.fill(edge,70,z-32,edge,74,z-32,POST)
        b.fill(edge+s,70,z-32,edge+2*s,71,z-32,WOOD)
        b.fill(edge+s,72,z-32,edge+2*s,73,z-32,PAPER)
        # 附台各一道横隔，中部收成两格口。图中椭圆只取中间通口，收角推拟。
        b.fill(c+6*s,70,z-36,c+9*s,76,z-36,BEAM)
        for u in (6,9):
            b.fill(c+u*s,70,z-36,c+u*s,74,z-36,"stripped_dark_oak_log")
        for u,d in ((7,"west"),(8,"east")):
            if s<0:
                d="east" if d=="west" else "west"
            b.fill(c+u*s,70,z-36,c+u*s,72,z-36,"air")
            b.set(c+u*s,73,z-36,"spruce_stairs[half=top,facing="+d+"]")
        b.fill(c+7*s,74,z-36,c+8*s,74,z-36,"stripped_spruce_wood")
        b.fill(c+6*s,75,z-36,c+9*s,75,z-36,"dark_oak_fence")
        b.fill(c+6*s,70,z-33,c+9*s,70,z-33,RAIL)
        # 东附台前一角有贴壁方框，仅在板面示界，不断为具体器具。
        if s>0:
            b.fill(edge-2,69,z-35,edge-1,69,z-33,"stripped_dark_oak_wood")
        # 借檐下的灯色辨转折，悬灯为游戏内夜行照明。
        b.set(edge+s,76,z-38,BEAM)
        b.set(edge+s,75,z-38,"lantern[hanging=true]")
        _lamp(b,c+3*s,70,z-35,4)
    b.fill(x-14,70,z-39,x-14,76,z-33,WOOD)
    # 东窄间的外隔紧邻第三间，木隔尽头收进檐枋，不在板端留朝墙的窗。
    for j in (-40,-32):
        b.fill(x-14,70,z+j,x-14,74,z+j,"stripped_dark_oak_log")
    # 北一路东侧不挤占附台，转角贴壁设柜，案侧接北外廊。
    _table(b,x-8,70,z-36,"ink")
    _showcase(b,x-12,70,z-39)
    # 西暖阁两间共炕，后隔碧纱橱，橱外净一格直达西尽头。
    for i in (-32,-14):
        b.fill(x+i,70,z-3,x+i,74,z,WOOD)
        b.fill(x+i,70,z+1,x+i,74,z+2,POST)
        b.fill(x+i,75,z-3,x+i,76,z+3,BEAM)
    for i in (-27,-18):
        _wan_silk(b,x+i,z+2,True,0)
        _couch(b,x+i,70,z-2,3,"yellow")
        for a in (-4,4):
            b.fill(x+i+a,70,z+2,x+i+a,76,z+2,POST)
            b.fill(x+i+a,70,z-3,x+i+a,70,z-2,BEAM)
            b.set(x+i+a,71,z-2,"mangrove_slab")
    _tablet(b,x-27,75,z+2,"洞天深處","north")


def _wan_loft(b, x, z):
    # 北连宇北次间。053-4的贴样合053-3读，梯靠北缝，行进方向按格网推排。
    b.fill(x-3,70,z-31,x+3,76,z-31,WOOD)
    b.fill(x-3,70,z-23,x+3,76,z-23,WOOD)
    b.fill(x-3,73,z-29,x+3,73,z-24,WOOD)
    b.fill(x+2,73,z-30,x+3,73,z-30,WOOD)
    for i in range(4):
        u=x-2+i
        if i:
            b.fill(u,70,z-30,u,69+i,z-30,BEAM)
        b.set(u,70+i,z-30,"spruce_stairs[facing=east]")
    # 楼下东隔扇对两柱飞罩，穿碧纱橱到西间，再转北踏上楼梯。
    for j in (-29,-25):
        b.fill(x+4,70,z+j,x+4,74,z+j,POST)
        b.fill(x+1,70,z+j,x+1,72,z+j,POST)
    b.fill(x+1,72,z-28,x+1,72,z-26,BEAM)
    b.set(x+1,72,z-27,GOLD)
    b.fill(x-1,70,z-29,x-1,72,z-24,BEAM)
    b.fill(x-1,71,z-29,x-1,71,z-24,"cyan_stained_glass_pane")
    b.fill(x-1,70,z-28,x-1,71,z-27,"air")
    b.set(x+2,72,z-24,"lantern[hanging=true]")
    _tablet(b,x+4,75,z-27,"神洲三島","east")
    # 上层床贴南缝。床东矮栏，东走廊外缘对着挂檐，下可望隔扇口。
    b.fill(x-3,74,z-29,x,74,z-29,"dark_oak_fence")
    b.fill(x-3,74,z-25,x-1,74,z-24,BEAM)
    b.fill(x-3,75,z-25,x-1,75,z-24,"yellow_carpet")
    b.fill(x-3,75,z-24,x-1,75,z-24,"spruce_slab")
    b.fill(x,74,z-27,x,74,z-24,RAIL)
    b.fill(x+2,74,z-28,x+2,74,z-24,RAIL)
    b.fill(x+3,73,z-28,x+3,73,z-25,"air")
    b.set(x+3,74,z-29,BEAM)
    b.set(x-3,74,z-29,BEAM)
    b.set(x-3,75,z-29,"lantern")
    b.set(x+3,75,z-29,"lantern")
    # 北次间是单层大屋内的夹层。西面下为梯旁窗，上为床边矮窗，腰枋齐楼板。
    # 东面贴外廊的三格下层隔扇口直达飞罩，楼上东栏临下层门，留槽望下。
    for j in range(-30,-23):
        u,v=x-4,z+j
        b.fill(u,71,v,u,72,v,POST if j in (-29,-25) else PAPER)
        b.set(u,73,v,BEAM)
        b.set(u,74,v,"mangrove_planks")
        b.set(u,75,v,POST if j in (-29,-25) else PAPER)
        if -28<=j<=-26:
            b.set(x+4,73,v,TEAL)
            b.set(x+4,74,v,"mangrove_fence")
    b.set(x+3,74,z-24,RAIL)
    b.set(x+1,73,z-27,TEAL)
    # 北连宇明间的小门后留转身地，西侧靠壁短榻，东向可出廊再进仙楼。
    b.fill(x-3,70,z-21,x-2,70,z-16,BEAM)
    b.fill(x-3,71,z-20,x-2,71,z-17,"green_carpet")
    for j in (-21,-16):
        b.fill(x-3,71,z+j,x-2,71,z+j,"spruce_slab")
    b.fill(x-1,70,z-21,x-1,74,z-21,POST)
    b.fill(x-1,70,z-16,x-1,74,z-16,POST)
    b.fill(x-1,75,z-21,x-1,75,z-16,BEAM)


def _wan_beds(b, x, z):
    # 样053-4 东连宇中间横向纱橱，东间南侧卧具，留出北过道。
    _wan_silk(b,x+18,z-1,True)
    _tablet(b,x+18,75,z-1,"山水清音")
    for i in (14,22):
        b.fill(x+i,70,z-1,x+i,76,z-1,POST)
    # 样053-4 东连宇尽间，向南窗的三段约二、五、二。撤掉朝北通道竖挡的后帐。
    u=x+27
    b.fill(u-4,70,z+1,u+4,70,z+3,BEAM)
    for s in (-1,1):
        a=u+4*s
        b.fill(a,70,z+1,a,75,z+1,POST)
        b.fill(a,71,z+2,a,74,z+3,"mangrove_fence")
        b.fill(u+3*s,71,z+1,u+3*s,71,z+3,"spruce_slab")
        b.fill(u+2*s,71,z+1,u+2*s,71,z+3,"orange_carpet")
        b.fill(a,75,z+1,a,75,z+3,BEAM)
    b.fill(u-4,75,z+1,u+4,75,z+1,BEAM)
    b.fill(u-3,74,z+1,u+3,74,z+1,"mangrove_fence")
    b.fill(u-1,71,z+1,u+1,71,z+3,"yellow_carpet")
    b.fill(u-1,71,z+3,u+1,71,z+3,"spruce_slab")
    # 尽间北侧过道接东一路。南梢间的折隔见两稿，北约三分之一处横一道，西偏再折南。
    _wan_silk(b,x+36,z-4,True)
    b.fill(x+32,70,z-1,x+34,73,z-1,WOOD)
    b.fill(x+34,70,z-1,x+34,73,z+3,BEAM)
    b.fill(x+34,71,z,x+34,73,z+2,PAPER)
    b.fill(x+33,70,z+2,x+33,70,z+3,BEAM)
    b.fill(x+33,71,z+2,x+33,71,z+3,"green_carpet")
    b.fill(x+32,74,z-1,x+39,74,z-1,BEAM)
    b.fill(x+34,74,z,x+34,74,z+3,BEAM)
    b.fill(x+32,75,z-1,x+39,76,z-1,WOOD)
    b.fill(x+34,75,z,x+34,76,z+3,WOOD)
    for i in (35,39):
        b.fill(x+i,70,z-1,x+i,73,z-1,POST)
    # 东一路南数第二间向东，转过圆光罩绕横屏，由门套入北梢。
    _wan_seat(b,x+34,z-9,1,0)
    _tablet(b,x+40,75,z-9,"碧溪一帶","east")
    _screen(b,x+36,70,z-13,True)
    b.fill(x+34,70,z-16,x+38,73,z-16,BEAM)
    b.fill(x+35,71,z-16,x+37,72,z-16,"light_gray_terracotta")
    _wan_small(b,x+36,z-31)
    # 改图北梢的双段方框，边长约六格，撤去旧图的梯意，不把两段读成两层。
    # 低坐卧台与床架为陈设推排，东侧留窗下净路。
    u,v=x+36,z-36
    b.fill(u-3,70,v-3,u+2,70,v+2,BEAM)
    b.fill(u-2,71,v-3,u+1,71,v-3,"spruce_slab")
    b.fill(u-2,71,v-2,u+1,71,v-1,"orange_carpet")
    for i in (-3,2):
        for j in (-3,2):
            b.fill(u+i,70,v+j,u+i,75,v+j,POST)
        b.fill(u+i,75,v-3,u+i,75,v+2,BEAM)
        b.fill(u+i,74,v-2,u+i,74,v+1,RAIL)
        b.fill(u+i,71,v-2,u+i,71,v-1,RAIL)
        b.fill(u+i,71,v,u+i,71,v+1,"spruce_slab")
    for j in (-3,2):
        b.fill(u-2,75,v+j,u+1,75,v+j,BEAM)
        b.fill(u-2,74,v+j,u+1,74,v+j,RAIL)
    b.fill(u-2,72,v-3,u+1,73,v-3,"cyan_stained_glass_pane")
    b.fill(u-2,71,v,u+1,71,v,"dark_oak_slab")
    b.fill(u-2,71,v+1,u+1,71,v+2,"red_carpet")
    # 西一路从暖阁窄道入，通道靠东。第二间隔线在东侧约三分之一处，端头为小方格。
    u=x-36
    b.fill(u+1,70,z+5,u+1,76,z+12,BEAM)
    b.fill(u+1,71,z+5,u+1,73,z+9,"mangrove_fence")
    b.fill(u+1,71,z+6,u+1,73,z+8,PAPER)
    b.fill(u-1,70,z+10,u,70,z+12,WOOD)
    b.fill(u-1,71,z+10,u,71,z+12,"spruce_slab")
    _wan_small(b,u,z+13,2)
    _wan_small(b,u,z+22)
    _wan_small(b,u,z+31)
    # 两图相同的西、东、西贴窗长格。取横宽约三格，靠门侧留出一格墙边。
    # 只有平面可辨，床屉、落地罩和软饰按坐卧用途拟配，不在西北角推起另一座仙楼。
    for j,s,dye in ((18,-1,"brown"),(27,1,"green"),(36,-1,"purple")):
        a,v=u+3*s,z+j
        b.fill(a,70,v-3,a-s,70,v+3,BEAM)
        b.fill(a,71,v-2,a-s,71,v+2,dye+"_carpet")
        for t in (-3,3):
            b.fill(a,71,v+t,a-s,71,v+t,"spruce_slab")
            b.fill(a-s,72,v+t,a-s,74,v+t,RAIL)
            b.fill(a,75,v+t,a-2*s,75,v+t,BEAM)
            b.fill(a-2*s,70,v+t,a-2*s,74,v+t,POST)
        b.fill(a-2*s,75,v-3,a-2*s,75,v+3,BEAM)
        b.fill(a-2*s,74,v-2,a-2*s,74,v+2,"dark_oak_fence")
        for t in (-2,2):
            b.set(a-2*s,73,v+t,RAIL)
            b.set(a-2*s,70,v+t,"dark_oak_slab")
    # 将既有三处可用寝具嵌入新榻面。每处并排两组是游戏尺寸，不能据此数人、定枕向。
    for u,v,dye in ((x+26,z+1,"orange"),(x+35,z-38,"red"),(x-39,z+35,"purple")):
        for a in (u,u+1):
            for i,part in enumerate(("head","foot")):
                b.set(a,71,v+i,dye+"_bed[facing=north,part="+part+"]")


def _wan_book_doors(b,x,z):
    # 样053-3、053-4：两道书格各离明间中心约1.18柱距，并非紧贴明间金柱。
    # 北三格沿墙排布，南第四格取折入中宇的一扇。按常开示意，不设机关。
    for s in (-1,1):
        u=x+11*s
        b.fill(u,76,z-3,u,76,z+3,BEAM)
        b.fill(u,75,z-3,u,75,z+3,"mangrove_fence")
        b.fill(u,74,z-3,u,74,z+3,"mangrove_planks")
        for j in range(-3,2):
            b.set(u,70,z+j,BEAM)
            b.fill(u,71,z+j,u,73,z+j,"bookshelf")
            b.set(u,74,z+j,TEAL if j in (-3,-1,1) else WOOD)
        # 三段固定格之间以贴边木梃断开书面，活格转折后另见一面。
        face="west" if s==1 else "east"
        for j in (-2,0):
            b.fill(u-s,70,z+j,u-s,73,z+j,"dark_oak_trapdoor[open=true,facing="+face+"]")
        # 北端接砌实的墙。短叶绕北侧折收，门内外均留南路。
        for i in (1,2):
            a=u-i*s
            b.set(a,70,z+1,BEAM)
            b.fill(a,71,z+1,a,73,z+1,"bookshelf")
            b.set(a,74,z+1,"mangrove_slab")
        b.set(u,74,z+2,GOLD)
        b.set(u,74,z+3,BEAM)


def _wan_side_bays(b,x,z):
    # 东、西两路各开向所在房东廊的一堂槅扇。沿用原净口与额，
    # 靠中扇的两梃落地，外扇留纱心。扇数和配色推拟。
    for a,v in ((x+40,z-9),(x-32,z+18)):
        for side in (-1,1):
            b.fill(a,70,v+2*side,a,73,v+2*side,POST)
            b.set(a,70,v+3*side,BEAM)
            b.fill(a,71,v+3*side,a,73,v+3*side,PAPER)
            b.set(a,74,v+2*side,BEAM)
            b.set(a,75,v+2*side,POST)
            b.set(a,75,v+3*side,RAIL)

    # 东一路：两稿圆罩以北、西窗下都有两小格。只在窗内做薄框，
    # 不能据此开山门。两侧绕屏净宽各一格。屏上部折角接到两翼。
    for j in (-15,-14):
        b.set(x+32,70,z+j,WOOD)
        b.set(x+32,71,z+j,"mangrove_planks")
        b.fill(x+32,72,z+j,x+32,73,z+j,PAPER)
        b.set(x+33,70,z+j,"spruce_trapdoor[open=true,facing=east]")
        b.set(x+33,71,z+j,"dark_oak_trapdoor[open=true,facing=east]")
    for s in (-1,1):
        k=z-9+2*s
        b.fill(x+34,72,k,x+34,73,k,"red_terracotta")
        b.set(x+34,74,k,BEAM)
        b.set(x+34,75,k,"dark_oak_slab")
        b.set(x+34,75,k+s,"dark_oak_slab")
    # 南梢折隔的东端小格、东连宇尽间卧处的侧封，均收在过道之南。
    b.fill(x+38,70,z,x+39,70,z,BEAM)
    b.fill(x+38,71,z,x+39,71,z,"spruce_slab")
    b.fill(x+32,70,z+1,x+32,74,z+3,WOOD)
    b.fill(x+32,72,z+1,x+32,73,z+2,PAPER)
    b.fill(x+32,75,z+1,x+32,76,z+3,BEAM)

    # 西一路：北数第二间东偏隔断向北收头，保留东侧两格夹道。
    # 第三至第五间按两稿长格各宽约三分之一间，将榻沿收到原罩柱下。
    u=x-36
    b.fill(u+1,70,z+4,u+1,76,z+4,POST)
    b.fill(u+1,74,z+5,u+1,74,z+9,"mangrove_planks")
    b.fill(u+1,75,z+5,u+1,75,z+9,"dark_oak_fence")
    # 罩柱内两端保留既有半级脚踏，供玩家就榻。
    for j,s,dye in ((18,-1,"brown"),(27,1,"green"),(36,-1,"purple")):
        a,v=u+s,z+j
        b.fill(a,70,v-1,a,70,v+1,"mangrove_planks")
        b.fill(a,71,v-1,a,71,v+1,dye+"_carpet")


def _wan_rooms(b, x, z):
    _wan_south(b,x,z)
    _wan_core(b,x,z)
    _wan_stage(b,x,z)
    _wan_loft(b,x,z)
    _wan_beds(b,x,z)
    _wan_side_bays(b,x,z)


def _wan_falls(b):
    # 样053-1-2 西来暗渠石口在中宇稍北，样1203西岸突石相合。南段只留低岸，不落第二处响水。
    # 保持原岸石脚平面，以免改动外水。石面细节为拟意。
    for j in range(-15,16):
        a=abs(j)
        r=1 if a==15 else (2 if a in (6,10,14) else 3)
        lo,hi=-r,r
        if a<=4:
            lo=(1,-1,-2,-3,-3)[a]
            hi=(8,8,8,7,3)[a]+int(j==1)-int(j==3)
        for i in range(lo,hi+1):
            b.set(680+i,68,1620+j,"andesite" if (i+j)%3 else "stone")
            if i==lo and a%4==0:
                b.set(680+i,69,1620+j,"andesite_slab")
    b.set(686,68,1616,"stone")
    # 西来暗渠止于石隙。不另挖上游，不将「高山流水」移到西岸。
    x,z=664,1558
    for i,h in enumerate((3,5,4,7,8,4)):
        _rock(b,229 if i<3 else 228.75,675+i,h,i+25)
    for j,h in ((-5,71),(-4,73),(-3,77),(-2,75),(2,74),(3,72),(4,71)):
        for i in range(-3,2):
            y=h-max(0,i+1)-int(i==-3)
            b.fill(x+i,68,z+j,x+i,y,z+j,"andesite" if (i-j)%3 else "stone")
            if (i+j)%2:
                b.set(x+i,y,z+j,"mossy_cobblestone")
    # 石隙一宽一窄，分股下坠。落差、折数与水色为示意，池岸迎水面留在原线内。
    for j in (-1,0,1):
        v=z+j
        b.fill(x-3,68,v,x-2,74,v,"polished_deepslate")
        b.fill(x-1,68,v,x,71,v,"stone")
        b.fill(x-1,73,v,x,73,v,"air")
        b.fill(x-1,74,v,x,74,v,"andesite")
        b.set(x-1,75,v,"stone")
        b.fill(x-1,72,v,x,72,v,"cyan_stained_glass")
        split=69 if j>0 else 70
        b.fill(x+1,68,v,x+1,split-1,v,"andesite")
        b.fill(x+1,split,v,x+1,72,v,"light_blue_stained_glass")
        b.fill(x+2,68,v,x+2,split-1,v,"cyan_stained_glass")
        b.set(x+2,split,v,"light_blue_stained_glass")
        # 石脚支到水线以下，边缘止于陆地。水色不断过坎，避免合成草皮遮住下跌。
        lip=x+5-int(j<0)
        for u in range(x+3,lip+1):
            b.fill(u,64,v,u,65 if u==lip else 67,v,"andesite")
            b.fill(u,66 if u==lip else 68,v,u,68,v,"light_blue_stained_glass" if not j else "cyan_stained_glass")
        b.set(x+3,69,v,"white_stained_glass" if j>0 else "light_blue_stained_glass")
        b.set(lip,66,v,"white_stained_glass" if j else "light_blue_stained_glass")
    # 图122及绢本近水处两股之间露石，下一层水色相接。石隙只在原跌水内做出。
    b.set(x+2,68,z,"andesite")
    b.set(x+3,68,z,"andesite")
    b.set(x+3,69,z,"mossy_cobblestone")
    for s in (-1,1):
        b.fill(x+2,68,z+2*s,x+2,70+int(s<0),z+2*s,"stone")
        b.fill(x+3,64,z+2*s,x+3,69 if s<0 else 68,z+2*s,"andesite")
        b.fill(x+4,64,z+2*s,x+4,68,z+2*s,"mossy_cobblestone")
    # 石山南脚随缓坡安半高卧石，照顾游览进退。水线不改，不砌整列岸阶。
    for j,i in ((12,2),(13,6),(14,3)):
        for k in range(-1,i+1):
            u=x+k
            b.fill(u,64,z+j,u,67,z+j,"stone")
            b.set(u,68,z+j,"andesite_slab" if k==6 else
                  "andesite" if (k+j)%3 else "stone")
    # 与河床相邻的散石在 dryfeet65 中待坡脚凝定后再安放。


def _wan_falls_mouth179(b):
    """西岸石隙。样053-1-2定西来暗供，样1203只取岸突；不凿通西河。"""
    # 只收石腹内的末段，后封仍在 X661。让原来三格宽的平黑背板退成窄口，近水再分流。
    for j in (1557,1558,1559):
        for y in range(71,75):
            b.set(661,y,j,'andesite' if (y+j)%3 else 'stone')
        b.set(662,74,j,'mossy_cobblestone' if j==1557 else 'andesite')
        if j!=1558:
            b.set(662,73,j,'stone')
            b.set(663,73,j,'andesite')
            b.set(663,72,j,'stone')
    b.set(662,72,1558,'cyan_stained_glass')
    b.set(662,73,1558,'air')
    # 上游和石下仍用原静水色。旧三股末格在池面上一格，只与水共棱。
    # 保持原足印，含水下半石的上部与池水同高，三道水色各接一面。
    for x,z in ((668,1557),(669,1558),(669,1559)):
        b.set(x,65,z,'andesite_slab[type=bottom,waterlogged=true]')
    # 绢本下缘的散石贴水。北肩夹土、南肩回角各断续收脚，不变岸线和旧山径。
    for x,z,top,face in ((666,1555,68,'andesite'),(668,1555,67,'tuff'),
                         (669,1560,67,'mossy_cobblestone'),(669,1561,67,'andesite'),
                         (668,1561,68,'tuff'),(667,1561,68,'mossy_cobblestone')):
        bottom=65 if x>=668 else 67
        b.fill(x,bottom,z,x,top-1,z,'stone' if (x+z)%2 else 'andesite')
        b.set(x,top,z,face)
    # 南股外两石一低一高，避免视线被齐头石挡住，也不把水色变成可走路面。
    b.set(667,68,1560,'cave_air')  # Y68 显式退至原石面，免覆土回填
    b.set(668,69,1560,'mossy_cobblestone')
    # 南肩卧石错半级，压在干岸原土内，不在池边排砌踏道。
    b.set(669,68,1561,'andesite_slab')
    b.set(666,67,1563,'stone')
    b.set(666,68,1563,'cobblestone_slab')


def _wan_west_bridge(b):
    """样 053-1-2，十字亭西小桥。南弯渠从两岸石台之间北通大池。"""
    x,z = P(245.5,744.25)
    # 样1203亭西桥口外，岸线先南折再转东南。接回原岸上的两处卧石，
    # 不加码头。低石基底须低于通用覆土，转角留出原观桥脚位。
    b.land(x-6,z+13,x-5,z+14,66)
    b.land(x-4,z+14,x-4,z+14,66)
    b.land(x-6,z+12,x-6,z+12,67)
    b.land(x-6,z+15,x-5,z+15,67)
    b.land(x-7,z+13,x-7,z+14,67)
    # 向西分两段登岸，中间留一步。只垫实石下的干土面，不落水下柱。
    # 级差、石色和踏步位置均随模型推拟。
    b.fill(x-6,66,z+13,x-6,66,z+14,"tuff")
    b.fill(x-8,67,z+13,x-8,67,z+14,"andesite")
    b.fill(x-6,67,z+13,x-6,67,z+14,"andesite_stairs[facing=west]")
    b.fill(x-8,68,z+13,x-8,68,z+14,"andesite_stairs[facing=west]")
    b.set(x-5,67,z+15,"mossy_cobblestone_slab")
    b.set(x-7,68,z+15,"mossy_cobblestone_slab")
    b.set(x-11,68,z+11,"andesite")
    b.set(x-10,68,z+13,"andesite")
    b.fill(x-13,68,z+9,x-12,68,z+9,"andesite")
    b.set(x-11,68,z+9,"tuff")
    # 西岸随水口收窄，东岸接亭前平台。桥面与甬路等高，桥下不落横梁。
    b.land(*P(231,743),x-11,z+7)
    b.land(x-10,z-4,x-7,z+4)
    _land(b,(247,745.25),(249,746))
    _walk(b,(229,745),(244,744.25),(246.75,744.25),(249,744))
    for a in (x-6,x+4):
        b.land(a,z-3,a+1,z+3)
        b.fill(a,61,z-3,a+1,67,z+3,STONE)
        b.fill(a,68,z-3,a+1,68,z+3,EDGE)
    b.water(x-4,z-7,x+3,z+10)
    b.fill(x-6,68,z-2,x+5,68,z+2,EDGE)
    b.fill(x-6,68,z-1,x+5,68,z+1,PATH)
    for edge in (z-2,z+2):
        b.fill(x-5,69,edge,x+4,69,edge,"smooth_stone_slab")


def _willow_landing(b,x,z):
    # 绢本第十三景。亭东近岸的柳树横枝临池，石脚之间留出换乘余地。
    # 以深色曲干和悬垂的持久叶近似，不挂会自行蔓生的藤。
    trunk="dark_oak_log"
    leaves="oak_leaves[persistent=true]"
    rng=Random(5312)
    b.set(x,68,z,"grass_block")
    b.branch(x,69,z,x-1,73,z-1,trunk)
    b.branch(x-1,73,z-1,x+1,77,z-2,trunk)
    b.branch(x+1,77,z-2,x+2,81,z-2,trunk)
    for dx,dz,y,r in ((-5,-3,81,3),(-3,1,83,3),(1,-6,85,4),(4,-4,85,3),
                      (7,-2,83,3),(7,1,80,4),(3,2,82,3),(-1,3,81,2)):
        a,c=x+dx,z+dz
        b.branch(x+1,77,z-2,a,y,c,trunk)
        for i in range(-r,r+1):
            for j in range(-r,r+1):
                d=i*i+j*j
                if d>r*r or (d==r*r and rng.random()<.6):continue
                # 向阳侧悬枝长短不一。最低叶梢离地至少三格。
                length=rng.randint(3,10) if d>=(r-1)**2 and rng.random()<.52 else 1
                for h in range(max(72,y-length),y+2+(d<r)+(d<3 and y>=84)):
                    if b.get(a+i,h,c+j) is None:b.set(a+i,h,c+j,leaves)
    _court_stones(b,x,z,[(-2,-1,3,1),(-4,0,2,1),(1,-1,4,1),(3,1,2,1),(6,2,1,1)])


def _wan_cross(b,x,z):
    """样053-1-2中方室与四抱厦共用一堂。高窗及外檐参考绢本第十三景。"""
    from timber import _Frame, _roof, _polygon, _TILES
    # 房身外缘二十四，方心十四，抱厦宽八。台明沿十字退进，四面各出一口。
    for i in range(-13,14):
        for j in range(-13,14):
            m,r=sorted((abs(i),abs(j)))
            a,c=x+i,z+j
            if r>8 and m>5:
                continue
            b.fill(a,68,c,a,69,c,STONE)
            rim=r>7 and m>4 or r==13
            b.set(a,70,c,EDGE if rim else PATH if i*j and m!=4 else "smooth_stone")
            if not rim:
                b.fill(a,71,c,a,76,c,"air")
                b.set(a,76,c,BEAM if m in (4,7) else WOOD)
    for face,dir1 in (("s","north"),("w","east"),("n","south"),("e","west")):
        t=_Frame(b,x,z,face)
        # 两肩槛墙、侧扇与正面通长扇分开。中门留启，卷帘只取卷起轮廓。
        def panel(u,v,full=False):
            t.s(u,71,v,WOOD if full else TILE)
            t.s(u,72,v,"stripped_spruce_wood" if full else BEAM)
            t.s(u,73,v,"spruce_fence" if (u+v)%2==0 else PAPER)
            t.s(u,74,v,"spruce_fence" if (u+v)%2==0 else PAPER)
            t.s(u,75,v,BEAM)
        for s in (-1,1):
            for j in (5,6):panel(s*j,7)
            for j in range(8,12):panel(s*4,j)
            for j in (2,3):panel(s*j,12,True)
            for i,j in ((7,7),(4,7),(4,12)):
                t.f(s*i,71,j,s*i,76,j,POST)
                t.s(s*i,71,j,"polished_andesite")
                t.s(s*i,75,j,"stripped_dark_oak_log")
            # 两旁垂带落到脚下，南端止于水线以内。
            t.s(2*s,69,14,EDGE)
            t.s(2*s,70,14,"smooth_stone_slab")
            t.s(2*s,71,13,"smooth_stone_slab")
            if face=="s":
                t.f(s*2,69,14,s*2,70,14,"air")
                t.f(s*2,70,13,s*2,71,13,"air")
                t.s(s*2,69,13,"smooth_stone_slab")
                t.f(s*2,68,14,s*6,68,14,"andesite")
        for i in range(-2,3):
            t.s(i,68,14,"andesite")
        for i in range(-1,2):
            # 南岸贴水，把最上一级收进扇内，阶下保留一排落脚石接两侧。
            for j in (13,14):
                if face=="s":
                    t.s(i,83-j,j,"air")
                    t.s(i,83-j,j-1,"polished_andesite_stairs[facing=north]")
                else:
                    t.s(i,83-j,j,"polished_andesite_stairs[facing="+dir1+"]")
        t.f(-1,75,12,1,75,12,TEAL)
        t.f(-2,75,13,2,75,13,"dark_oak_slab[type=top]")
        t.f(-4,76,13,4,76,13,"cyan_terracotta")
        t.f(-4,76,7,4,76,7,"stripped_dark_oak_log")
        for s in (-1,1):
            t.f(s*5,76,8,s*5,76,12,"cyan_terracotta")
            t.f(s*6,76,8,s*7,76,8,"cyan_terracotta")
            t.s(s*8,76,8,BEAM)
            for j in range(5,10):
                t.s(s*j,77,9,"deepslate_tile_slab")
                t.s(s*j,77,8,TILE)
                t.s(s*j,77,7,TILE)
                t.s(s*j,78,7,"deepslate_tile_slab")
            t.s(s*9,77,9,"polished_deepslate")
            t.s(s*8,78,8,"polished_deepslate_slab")
        a,c=t.pt(0,10)
        _roof(_Frame(b,a,c,face),77,9,7,1,"juan_xie","gray","garden",(-4,4))
        # 卷棚抱厦的两头在绢本上有短山花。补出轮廓，收住圆脊，不起正吻。
        for i in range(-3,4):
            verge=abs(i)==3
            for j in (9,11):
                t.s(i,78,j,"polished_deepslate" if verge else TILE)
                t.s(i,79,j,"polished_deepslate_slab" if verge else "deepslate_tile_slab")
            t.s(i,78,10,"stripped_spruce_wood" if verge else TILE)
            t.s(i,79,10,"polished_deepslate" if verge else TILE)
            t.s(i,80,10,"deepslate_tile_slab")
    # 下腰檐以上三扇横窗。方尖顶通明，不把高窗层当楼层。
    for face in "swne":
        t=_Frame(b,x,z,face)
        for i in range(-6,7):
            t.s(i,78,6,BEAM)
            for h in (79,80):
                t.s(i,h,6,POST if abs(i) in (2,6) else PAPER if h==79 else "spruce_fence")
            t.s(i,81,6,BEAM)
            t.s(i,81,7,TEAL if i%4!=2 else BEAM)
        for j in range(1,6):
            for i in range(-j,j+1):
                t.s(i,77,j,"air")
                t.s(i,78,j,"air")
                t.s(i,76,j,"air" if j<4 else BEAM)
    b.fill(x,76,z,x,78,z,"air")
    for i in (-4,4):
        for j in (-4,4):
            b.set(x+i,75,z+j,"lantern[hanging=true]")
    tile,slab,ridge=_TILES["gray"]
    for i,j,k,seam in _polygon(4,6)[2]:
        h=82+k//2
        b.set(x+i,h,z+j,(ridge if seam else tile) if k%2 else slab+"_slab")
        if k>=2:b.set(x+i,h-1,z+j,tile)
        if seam and k>=4:b.set(x+i,h-2,z+j,BEAM)
        if i==j==0:top=h
    b.set(x,top,z,ridge)
    b.set(x,top+1,z,"polished_deepslate")
    # 绢本与水粉皆见顶端鸟影。只示剪影，不定物种、材质及转动方式。
    b.set(x,top+2,z,"gold_block")
    b.set(x-1,top+2,z,"sandstone_stairs[facing=east,half=top]")
    b.set(x+1,top+2,z,"smooth_sandstone_stairs[facing=east,half=top]")
    b.set(x+1,top+3,z,"smooth_sandstone_slab")
    # 北面石岸自然收脚。两级石踏在乱石之间，不越出迎船的最后一排平石。
    for i in (-1,0,1):
        for j,h in ((15,68),(17,67)):
            b.set(x+i,h,z-j,"andesite_stairs[facing=south]")
    b.set(x-6,68,z-17,"cobblestone_stairs[facing=north]")


def _wan_ne_court(b):
    """样053-4与样1203。东北桥出东一路，院门偏在值房明间以西。"""
    # 西北角接西山，东南角收回东檐。院门在石拱桥以北；
    # 不把添盖值房的红签解作已建房。两头墙身及高低按三间廊柱折算。
    wall(b,839,70,1510,836,1510,height=4)
    for x in (837,838):
        b.set(x,69,1510,STONE)
    wall(b,836,69,1510,836,1528)
    wall(b,836,69,1528,844,1528)
    wall(b,848,69,1528,856,1528)
    wall(b,856,69,1528,856,1524)
    b.fill(856,70,1523,856,73,1523,"white_terracotta")
    b.set(856,74,1523,"deepslate_tile_slab")
    # 看画中横墙留口。不据绢本单独增屋或把画里的花窗当作咸丰原件。
    for u in (844,848):
        b.fill(u,70,1528,u,72,1528,BEAM)
        b.set(u,69,1528,"polished_diorite")
    b.fill(845,73,1528,847,73,1528,BEAM)
    b.fill(845,74,1528,847,74,1528,"deepslate_tile_slab")
    for k in (1527,1529):
        b.fill(845,73,k,847,73,k,"deepslate_tile_slab")
    # 门外走向堤路与木桥。明间前踏偏东两格，顺台前收回。
    b.fill(845,68,1525,847,68,1535,PATH)
    b.fill(847,68,1525,849,68,1526,PATH)
    b.fill(847,69,1525,849,69,1525,"smooth_stone_slab")
    b.fill(841,68,1533,845,68,1535,PATH)
    for z in (1532,1536):
        b.set(831,70,z,RAIL)
        b.set(839,70,z,RAIL)


def _wan_ne_channel(b):
    """东北桥与东南旧桥轴之间，仅清出贴殿水缝，不续旧桥。"""
    # 只靠近 v=671.5 的三格水面声明会在排桩间生出土岛；
    # 原东外廊保护带又在石沿外第二格生成两段狭长土脊。
    b.water(832,1526,835,1617)
    b.water(836,1530,836,1538)
    b.water(837,1531,837,1537)
    b.water(838,1532,838,1536)


def _wan_dyke_arch(b):
    """值房南到东长堤。样1203、1704皆有这道南北向短桥，非万字台基的出桥。"""
    x,z=844,1576
    # 两岸相对，石脚外渐开，与东西水面接合。堤面原轴不动，未另挖暗渠。
    for i in range(-8,9):
        half=4 if abs(i)<3 else 8+max(0,abs(i)-4)
        b.water(x+i,z-half,x+i,z+half)
        if abs(i)>=5:
            for s in (-1,1):
                a=z+s*(half+1)
                b.land(x+i,a,x+i,a,66)
                b.land(x+i,a+s,x+i,a+s,67)
    # 绢本与水粉本都见单券和两坡石级。桥宽按晚图取七格，栏内五格。
    # 拱腹、楔石、栏板材色与半格踏高均为推排。腹下留一孔，不补底板。
    face="polished_diorite"
    for j in range(-10,11):
        k=abs(j)
        v=z+j
        h=68+min(4,(10-k)//2)
        # 券口正面和临水侧脚入床，后段中腹留堤土，不把整块桥台垫至水下。
        for i in range(-3,4):
            u=x+i
            side=abs(i)==3
            foot=k==5 or (side and 6<=k<=8)
            low=(71,71,70,69,67)[k] if k<5 else (61 if foot else 68)
            if h>low:
                b.fill(u,low,v,u,h-1,v,EDGE if side else STONE)
            if 0<k<5:
                b.set(u,low,v,"polished_diorite_stairs[facing="+("north" if j<0 else "south")+",half=top]")
            elif k==0:
                b.set(u,low,v,face)
            elif k==5 and side:
                b.fill(u,65,v,u,68,v,face)
            b.set(u,h,v,face if side else EDGE)
            if not side and 1<k<10 and k%2:
                b.set(u,h+1,v,"smooth_stone_slab")
        for u in (x-3,x+3):
            if k in (0,4,8,10):
                b.set(u,h+1,v,face)
                b.set(u,h+2,v,"polished_diorite_slab")
            else:
                b.set(u,h+1,v,"diorite_wall")
    # 岸角垫石作三两短折，不把条基伸到水口。
    for s in (-1,1):
        for i in (-4,4):
            b.fill(x+i,65,z+9*s,x+i,67,z+9*s,"andesite")
            b.set(x+i,68,z+9*s,PATH)
        b.fill(x-2,68,z+11*s,x+2,68,z+11*s,PATH)


def _wan(b):
    x, z = P(260.5,680.5)
    _wan_shell(b,x,z)
    _wan_rooms(b,x,z)
    # 样053-3、053-4南阶出长约0.45个明间，含末端横石。台边至水面外出四格。
    # 与 bed157 中 G251 的浸水侧石同止于 Z1618。末端外沿用原水底。
    dx,dz=P(265,691.5)
    for k,h in enumerate((69,69,68,67,66)):
        b.fill(dx-3,61,dz+k,dx+3,h,dz+k,STONE)
        if k==4:
            b.fill(dx-3,h,dz+k,dx+3,h,dz+k,"polished_diorite")
            continue
        b.fill(dx-2,h,dz+k,dx+2,h,dz+k,"polished_andesite_stairs[facing=north]" if k else EDGE)
        for s in (-3,3):
            b.set(dx+s,66,dz+k,PATH)
            if h>67:
                b.fill(dx+s,67,dz+k,dx+s,h-1,dz+k,EDGE)
            b.set(dx+s,h,dz+k,"polished_diorite")
            b.set(dx+s,h+1,dz+k,"polished_diorite_slab")
    b.water(dx-3,dz+2,dx+3,dz+10)
    # 咸丰末台基只出东北桥。长堤上的过水桥另计。西岸响水保留石岸。
    _land(b,(273,664),(279,674))
    _land(b,(273,674),(277,713))
    _land(b,(271,713),(275,741))
    _land(b,(267,739),(274,744))
    _land(b,(247,742),(268,745))
    _walk(b,(275,671.5),(275,679))
    _walk(b,(275,685),(275,690),(274,714),(272,740),(268,741),(266,744))
    _bridge(b,(271.5,671.5),(274,671.5),r=2,rise=1)
    # 东北桥西头接高一格的台明，三格净面接平。东头半踏接岸，保留桥下水面及旧桩。
    b.fill(x+44,69,z-37,x+45,69,z-35,WOOD)
    b.fill(x+53,69,z-37,x+53,69,z-35,"spruce_slab")
    # 样 053-1-2 注拟添的值房不落建。原有三间出前后廊，南门接东北桥。
    vx,vz=_hall(b,276,667,17,13,3,"garden","juan",inside=False,h=7,o=1)
    for s in (-1,1):
        _measured_front(b,vx,70,vz+s*6,(-8,-3,3,8),7,vz+s*3)
    _couch(b,vx+5,70,vz-1,1,"green")
    _table(b,vx-5,70,vz,"tea")
    _wan_ne_court(b)
    _wan_ne_channel(b)
    _wan_dyke_arch(b)
    _bridge(b,(275,687),(288,687),rise=1,r=2)
    # 东堤岔路从西栏柱旁绕入横桥。原桥两端各有整格跳坎，仅改低侧半踏。
    b.fill(841,68,1593,843,68,1599,PATH)
    b.fill(842,68,1591,842,68,1601,PATH)
    for u in (851,889):
        b.fill(u,69,1595,u,69,1597,"spruce_slab")
    # 横桥贴堤一侧的水缝因桥面两侧回填各断两格。止于旧水，不扩至东岸。
    b.water(853,1591,853,1601)
    _land(b,(288,686.5),(289.75,687.5))
    _walk(b,(288,687),(290,687),(294,689))
    _wan_falls(b)
    # 十字亭西桥跨的是南弯渠，不在万字殿的三座旧桥之数。
    _wan_west_bridge(b)
    x1,z1 = P(256.5,744)
    _land(b,(253,740.5),(260,747))
    _walk(b,(249,744),(266,744))
    # 样 053-1-2 释文区分殿前的条石台阶和十字亭一带的自然石岸。
    # 中央留可落脚的平石，两侧山石有进退，最外一排下到水面。
    shore = Random(53012)
    for i in range(-6,7):
        length = 6 if abs(i)<2 else shore.randint(3,7)
        for j in range(length):
            top = 68-j//2 if abs(i)<2 else 68-j//3+shore.choice((0,0,1))
            mat = "andesite" if abs(i)<2 else shore.choice(("cobblestone","stone","mossy_cobblestone"))
            b.fill(x1+i,61,z1-13-j,x1+i,top,z1-13-j,mat)
    # 样053-1-2十字亭北岸向西弯回。整块补水会从背面切出一格宽的土舌。
    # 西北角逐行收回补水，底图原水保留。只在新旧岸石之间顺势落脚。
    b.water(x1,z1-22,x1+6,z1-22)
    b.water(x1-1,z1-21,x1+6,z1-21)
    # 西侧两石之间的水缝须向东通湖，不能只在斜角接触。
    b.water(x1-4,z1-20,x1+6,z1-20)
    b.water(x1-5,z1-19,x1+6,z1-19)
    b.water(x1-6,z1-18,x1+6,z1-14)
    a=x1-6
    # 衔接原脚高67的水边。只让开补水收回后会高出的土层，西石向南起坡。
    b.fill(a,67,z1-22,a+1,68,z1-20,"air")
    b.set(a+2,67,z1-22,"air")
    b.set(a-1,68,z1-20,"air")
    b.set(a,67,z1-20,"mossy_cobblestone_stairs[facing=south]")
    b.set(a,67,z1-19,"stone")
    b.set(a,68,z1-19,"andesite_slab")
    b.set(a+1,67,z1-19,"mossy_cobblestone_slab")
    _wan_cross(b,x1,z1)
    _willow_landing(b,x1+15,z1-8)
    _view(b,"万方安和",265,690.75,70)
    _view(b,"万方安和·隔水戏台",253.75,680.5,70)


def _fish_banmu(b):
    """知鱼亭南廊尽头半亩园。样024-4按全园图定向，样024-6取亭台、地平与仙楼。"""
    x,z=1024,1953
    hall(b,x,69,z-1,27,15,bays=5,roof="juan",facing="n",style="study",
         h=11,base=1,overhang=2,interior=False)
    # 024-6两侧檐廊不同。池侧支摘窗推至檐柱，原柱缝改隔断，明间留圆光。
    # 背池一面改门为窗，收在后金柱，不占南檐下的走廊。
    axes=(-13,-8,-3,3,8,13)
    for i in axes:
        b.set(x+i,70,z+4,EDGE)
        b.fill(x+i,71,z+4,x+i,77,z+4,"stripped_warped_stem")
    b.fill(x-13,78,z+4,x+13,78,z+4,TEAL)
    for lo,hi in zip(axes,axes[1:]):
        for i in range(lo+1,hi):
            u=x+i
            b.fill(u,70,z+6,u,77,z+6,"air")
            b.set(u,78,z+6,TEAL)
            for v in (z-8,z+4):
                if v==z-8 and abs(i)<=1:continue
                b.set(u,70,v,STONE if lo!=-3 else BEAM)
                b.set(u,71,v,WOOD)
                b.fill(u,72,v,u,76,v,BEAM if i==lo+2 and lo!=-3 else PAPER)
                b.set(u,77,v,"warped_fence")
            if lo!=-3:
                b.set(u,70,z-5,WOOD)
                b.fill(u,71,z-5,u,76,z-5,"bamboo_fence")
                b.set(u,77,z-5,BEAM)
    for s in (-1,1):
        u=x+s*13
        b.fill(u,70,z-7,u,71,z-6,STONE)
        b.fill(u,72,z-7,u,78,z-6,"white_terracotta")
        b.fill(x+s*2,70,z-8,x+s*2,75,z-8,BEAM)
    b.fill(x-1,75,z-8,x+1,75,z-8,BEAM)
    # 东山小门从廊道入戏台背后的过道。
    b.fill(x-3,70,z-5,x+3,76,z-5,"air")
    _screen(b,x,70,z-5,True,"round",3)
    b.fill(x-3,77,z-5,x+3,78,z-5,BEAM)
    b.fill(x+13,70,z-2,x+13,73,z,"air")
    b.fill(x+13,74,z-2,x+13,74,z,TEAL)
    _tablet(b,x,76,z-8,"半畝園","north")
    # 按024-4定方位，戏台向西，两门夹窗。024-6依贴样挪地平，不随旧图还原御座平顶亭。
    b.fill(x+5,70,z-3,x+10,70,z+3,WOOD)
    b.fill(x+6,71,z-2,x+9,71,z+2,"red_carpet")
    b.fill(x+4,70,z-1,x+4,70,z+1,"spruce_stairs[facing=east]")
    b.fill(x+10,71,z-3,x+10,76,z+3,"white_terracotta")
    for s in (-1,1):
        b.fill(x+10,71,z+2*s,x+10,74,z+2*s,"air")
        b.set(x+11,70,z+2*s,"spruce_stairs[facing=west]")
        for a in (5,10):
            b.fill(x+a,71,z+3*s,x+a,76,z+3*s,BEAM)
            b.set(x+a,76,z+3*s,GOLD)
        b.fill(x+6,71,z+3*s,x+9,71,z+3*s,"dark_oak_fence")
        b.set(x+5,71,z+2*s,"dark_oak_fence")
        # 竹篱内折。南侧与后金柱窗错开一格，两门仍可出入。
        v=z-4 if s<0 else z+3
        i0,i1=(4,10) if s<0 else (6,9)
        b.fill(x+i0,74,v,x+i1,76,v,"bamboo_trapdoor[open=true,facing="+("north" if s>0 else "south")+"]")
        b.fill(x+i0,77,v,x+i1,77,v,BEAM)
        b.fill(x+4,74,v,x+4,76,v,"bamboo_trapdoor[open=true,facing=west]")
        b.fill(x+4,74,v-s,x+4,76,v-s,"bamboo_trapdoor[open=true,facing=west]")
    b.fill(x+10,73,z,x+10,74,z,PAPER)
    b.fill(x+4,77,z-3,x+11,77,z+3,"cut_sandstone_slab")
    b.fill(x+5,77,z-3,x+10,77,z+3,"cut_sandstone")
    b.fill(x+6,78,z-2,x+9,78,z+2,"cut_sandstone_slab")
    b.fill(x+7,78,z-1,x+8,78,z+1,"cut_sandstone")
    b.fill(x+7,79,z,x+8,79,z,GOLD)
    b.set(x+7,76,z,"lantern[hanging=true]")
    _tablet(b,x+5,76,z,"延趣","west")
    # 贴样“挪安地平”。按五间总宽配准在西次间。半阶低台，两长边中开，东口一步平进。
    b.fill(x-5,70,z-3,x-3,70,z+2,"spruce_slab")
    b.fill(x-3,70,z-1,x-3,70,z,"air")
    for u in (x-5,x-3):
        for j in (-3,-2,1,2):
            b.set(u,70,z+j,BEAM)
            b.set(u,71,z+j,"dark_oak_fence" if j in (-3,2) else "dark_oak_slab")
    # 仙楼小梯靠西山，五级向北上。梯门在南，楼口北出，和下层座后圆窗隔板分开。
    b.fill(x-12,74,z-4,x-8,74,z+3,WOOD)
    b.fill(x-12,74,z-2,x-12,74,z+2,"air")
    for i in range(5):
        b.fill(x-12,69,z+2-i,x-12,69+i,z+2-i,WOOD)
        b.set(x-12,70+i,z+2-i,"spruce_stairs[facing=north]")
    # 下层座床三面板壁各一圆光窗，正面留落地罩。仙楼座后另有一窗。
    b.fill(x-11,70,z-2,x-11,78,z+2,BEAM)
    for j in (-2,2):
        b.fill(x-10,70,z+j,x-8,73,z+j,BEAM)
        b.fill(x-8,70,z+j,x-8,78,z+j,POST)
        b.fill(x-11,75,z+j,x-11,78,z+j,POST)
        b.fill(x-10,78,z+j,x-9,78,z+j,BEAM)
    for i in range(-1,2):
        for h in range(-1,2):
            if abs(i)+abs(h)<=1:
                # 整格窗心，四周收角。纸色只作透光示意。
                b.set(x-11,72+h,z+i,PAPER)
                b.set(x-11,76+h,z+i,PAPER)
    # 两侧仅余两格，用互对的半阶收圆，转角仍留整木，三面窗不在角上串通。
    for j in (-2,2):
        for u,side in ((x-10,"west"),(x-9,"east")):
            b.set(u,71,z+j,"dark_oak_stairs[facing="+side+"]")
            b.set(u,72,z+j,PAPER)
            b.set(u,73,z+j,"dark_oak_stairs[half=top,facing="+side+"]")
    b.fill(x-8,73,z-1,x-8,73,z+1,BEAM)
    for j in (-1,1):
        b.set(x-8,72,z+j,"dark_oak_slab[type=top]")
    b.fill(x-10,70,z-1,x-10,70,z+1,BEAM)
    b.fill(x-10,71,z-1,x-10,71,z+1,"red_carpet")
    b.fill(x-9,70,z-1,x-9,70,z+1,"spruce_slab")
    # 楼前依补安旧栏杆、旧挂檐两签。原先跨至平顶小亭的桥不与改样并置。
    for lo,hi in ((-4,-3),(-1,1),(3,3)):
        b.fill(x-8,75,z+lo,x-8,75,z+hi,"dark_oak_fence")
        b.fill(x-8,78,z+lo,x-8,78,z+hi,BEAM)
    for j in (-3,3):
        b.set(x-8,77,z+j,"dark_oak_slab[type=top]")
    b.fill(x-10,75,z-1,x-10,75,z+1,"dark_oak_stairs[facing=west]")
    # 据装修释文，仙楼北窗封板，内留方窗形。不据此在北檐开第二个出入口。
    b.fill(x-12,75,z-5,x-9,78,z-5,WOOD)
    b.fill(x-11,76,z-5,x-10,77,z-5,"stripped_dark_oak_wood")
    # 补托住新后金柱缝的横梁，灯杆从梁下出，不穿入瓦面。
    b.fill(x-13,79,z+4,x+13,79,z+4,"spruce_log[axis=x]")
    b.fill(x-8,79,z+3,x-3,79,z+3,"spruce_log[axis=x]")
    for j in (-3,3):
        _lamp(b,x-5,70,z+j,5)
    _tablet(b,x-8,77,z,"凝香樓","east")


def _fish_approach(b):
    """西桥对井院，样1203只定桥位。跨中与两脚依原有坡折过半步。"""
    _bridge(b,(274,764),(291,764),r=2)
    for x,y,side in ((844,69,"east"),(856,70,"east"),(892,70,"west"),(904,69,"west")):
        b.fill(x,y,1903,x,y,1905,"spruce_stairs[facing="+side+"]")


def _fish_well_court(b):
    """样024-2、024-4。双佳斋井院北、西各三间，南沿另有南开三小间。"""
    # 北排离开旧桥栏，西排让出桥头。不截短桥面，不以总图线宽定墙厚。
    for x,z,X,Z in ((899,1892,917,1901),(894,1907,911,1930),(893,1931,911,1942),(909,1902,911,1906)):
        b.land(x,z,X,Z)
    # 两排房归井院，南沿小间背向井。仅译门窗及分间，不给南排附会库名。
    for x,z,w,east,small in ((908,1896,17,False,False),(898,1916,17,True,False),
                             (903,1935,15,False,True)):
        hall(b,x,69,z,w,7,bays=3,roof="juan",style="service",base=1,h=6,
             overhang=1,interior=False,facing="e" if east else "s")
        def band(u,v,y,U,V,Y,m):
            if east:
                b.fill(x+v,y,z+u,x+V,Y,z+U,m)
            else:
                b.fill(x+u,y,z+v,x+U,Y,z+V,m)
        a=w//2
        # 后檐一线封砌，撤通用后阶。次间内隔不穿外墙，面院两排留通口。
        band(-2,-5,69,2,-5,69,"air")
        band(-a+1,-3,70,a-1,-3,70,STONE)
        band(-a+1,-3,71,a-1,-3,74,"white_terracotta")
        for i in (-3,3):
            band(i,-3,70,i,3,74,"white_terracotta")
            band(i,-3,70,i,3,70,STONE)
            if not small:
                band(i,-1,70,i,1,73,"air")
                band(i,-1,74,i,1,74,"spruce_planks")
                for j in (-2,2):
                    band(i,j,70,i,j,74,"stripped_spruce_log")
        # 北排中门、两侧槛窗，西排同向井院开。窗格及槛高为近景转译。
        band(-a,3,70,a,3,74,"spruce_planks")
        for i in (-a,-3,3,a):
            band(i,3,70,i,3,70,EDGE)
            band(i,3,71,i,3,74,"stripped_spruce_log")
        for i in (-1,1):
            band(2*i,3,70,2*i,3,73,"dark_oak_planks")
            band(2*i,3,72,2*i,3,73,"spruce_fence")
            if not small:
                band(4*i,3,70,7*i,3,70,STONE)
                band(4*i,3,72,7*i,3,73,PAPER)
                band(5*i,3,72,5*i,3,73,"stripped_spruce_log")
        band(-1,3,70,1,3,73,"air")
        step="stone_brick_stairs[facing="+("west" if east else "north")+"]"
        band(-2,5,69,2,5,69,"air")
        band(-1,5,69,1,5,69,step)
        if small:
            for i in (-5,5):
                band(i,3,70,i,3,73,"air")
                band(i,5,69,i,5,69,step)
                for j in (i-1,i+1):
                    band(j,3,72,j,3,73,"spruce_fence")
    # 南缘折向斋后。短墙东端为小门，留出斋后井边一线，不加门楼。
    wall(b,893,69,1932,895,1932)
    b.fill(913,69,1929,913,72,1931,"white_terracotta")
    for i in (910,913):
        b.set(i,69,1931,EDGE)
        b.fill(i,70,1931,i,72,1931,"stripped_spruce_log")
    b.fill(910,73,1931,913,73,1931,"dark_oak_log[axis=x]")
    b.fill(910,74,1930,913,74,1932,"deepslate_tile_slab")
    b.fill(910,74,1931,913,74,1931,TILE)
    b.fill(911,68,1930,912,68,1941,PATH)
    # 两山台明各收一格，东侧房的西阶在夹道里落地。
    b.fill(911,69,1931,912,69,1941,"air")
    b.fill(912,69,1937,912,69,1939,"stone_brick_stairs[facing=east]")
    b.fill(904,68,1915,909,68,1917,PATH)
    b.fill(907,68,1907,909,68,1921,PATH)
    b.fill(909,68,1902,911,68,1907,PATH)
    b.fill(896,68,1941,911,68,1942,PATH)
    b.fill(909,68,1918,911,68,1920,PATH)


def _fish_south_yard(b):
    """样024-2、024-4的井院以南值房群。西列北首带转折，东列短一档。"""
    from timber import _Frame, _roof

    def row(x,z,side,y,cols,r,doors):
        t=_Frame(b,x,z,side)
        a,c=cols[0],cols[-1]
        e=y+5
        t.f(a,68,-r,c,y-1,r,STONE)
        t.f(a+1,y-1,1-r,c-1,y-1,r-1,WOOD)
        for u in (a,c):
            t.f(u,y,-r,u,e-1,r,STONE)
            t.f(u,y+1,1-r,u,e-2,r-1,"white_terracotta")
        t.f(a+1,y,-r,c-1,y,-r,STONE)
        t.f(a+1,y+1,-r,c-1,e-1,-r,"white_terracotta")
        for s in (-r,r):
            t.f(a,e,s,c,e,s,t.beam("dark_oak_log"))
            for u in cols:
                t.s(u,y,s,EDGE)
                t.f(u,y+1,s,u,e-1,s,"stripped_spruce_log")
        for u in cols:
            t.f(u,e,1-r,u,e,r-1,t.beam("spruce_log",1))
        for j,(l,h) in enumerate(zip(cols,cols[1:])):
            m=(l+h)//2
            t.f(l+1,e-1,r,h-1,e-1,r,BEAM)
            if j in doors:
                t.f(l+1,y-1,r,h-1,y-1,r,EDGE)
                t.f(l+1,68,r+1,h-1,y-2,r+1,STONE)
                t.f(l+1,y-1,r+1,h-1,y-1,r+1,t.stairs("stone_brick",2))
                t.f(l+1,e,0,h-1,e,0,t.beam("dark_oak_log"))
                t.s(m,e-1,0,"lantern[hanging=true]")
            else:
                t.f(l+1,y,r,h-1,y,r,STONE)
                t.f(l+1,y+1,r,h-1,e-2,r,PAPER)
                t.f(m,y+1,r,m,e-2,r,"stripped_spruce_log")
        _roof(t,e+1,c-a+1,2*r+1,1,"gable","gray","service",cols)

    # 西高东低。两列的开间按四格压缩，井南横房、澹怀堂角门与木板桥上的路不动。
    row(908,1953,"e",71,(-10,-6,-2,2,6,10),3,(2,))
    row(922,1953,"w",70,(-8,-4,0,4,8),3,(1,2))
    row(917,1966,"n",70,(-7,-2,2,7),2,(1,))
    # 两排西北错出的短格和转角见两样，房内合通、短披檐与夹墙依地势推拟。
    for x,z,X,Z in ((897,1943,905,1947),(911,1943,915,1947),
                    (900,1947,905,1951),(897,1950,901,1954)):
        b.fill(x,68,z,X,70,Z,STONE)
        b.fill(x,71,z,X,74,Z,"white_terracotta")
        b.fill(x+1,70,z+1,X-1,70,Z-1,WOOD)
        b.fill(x+1,71,z+1,X-1,74,Z-1,"air")
        for u in (x,X):
            for v in (z,Z):
                b.fill(u,71,v,u,74,v,"stripped_spruce_log")
        b.fill(x,75,z,X,75,Z,BEAM)
        b.fill(x-1,76,z-1,X+1,76,Z+1,"deepslate_tile_slab")
        b.fill(x,76,z,X,76,Z,TILE)
        b.fill(x,77,z+1,X,77,Z-1,"deepslate_tile_slab")
        b.fill(x,77,z+2,X,77,z+2,TILE)
    for x,X in ((898,900),(902,904),(912,914)):
        b.fill(x,72,1943,X,73,1943,PAPER)
        b.fill(x+1,72,1943,x+1,73,1943,"stripped_spruce_log")
    for u in (905,911):
        b.fill(u,71,1944,u,73,1946,"air")
        b.fill(u,74,1944,u,74,1946,"dark_oak_log[axis=z]")
    b.fill(901,71,1947,903,73,1947,"air")
    b.fill(900,71,1950,901,73,1951,"air")
    b.fill(900,70,1950,901,70,1951,WOOD)
    b.fill(897,72,1951,897,73,1953,PAPER)
    b.fill(897,72,1952,897,73,1952,"stripped_spruce_log")
    # 转角上首收披檐，低处不另开向坡后。两院相间，保留井院原有南门。
    b.fill(897,69,1939,897,72,1942,"white_terracotta")
    b.fill(897,69,1939,897,69,1942,STONE)
    b.fill(897,73,1939,897,73,1942,TILE)
    b.fill(897,74,1939,897,74,1942,"deepslate_tile_slab")
    b.fill(925,69,1959,928,72,1959,"white_terracotta")
    b.fill(925,69,1959,928,69,1959,STONE)
    b.fill(925,73,1959,928,73,1959,TILE)
    b.fill(925,74,1959,928,74,1959,"deepslate_tile_slab")
    # 西门外两步收一格高差，东列取院内两处开口，不凿出后门。
    b.fill(913,69,1952,913,69,1954,"stone_brick_stairs[facing=west]")
    b.fill(914,68,1952,917,68,1954,PATH)
    b.fill(916,68,1934,918,68,1962,PATH)
    b.fill(911,68,1940,929,68,1941,PATH)
    b.fill(924,68,1942,930,68,1942,PATH)
    b.fill(922,68,1941,924,68,1941,PATH)
    b.fill(912,68,1962,918,68,1962,PATH)

    # 北肩东头临空，按偏门收口。其东留平地与短列山墙分开。斋南短间用已有的两扇口。
    b.fill(915,71,1944,915,73,1946,"air")
    b.fill(915,74,1944,915,74,1946,"dark_oak_log[axis=z]")
    b.fill(916,69,1944,916,69,1946,STONE)
    b.fill(916,70,1944,916,70,1946,"stone_brick_stairs[facing=west]")
    b.fill(917,69,1944,917,69,1946,"stone_brick_stairs[facing=west]")
    b.fill(917,69,1934,918,69,1934,"stone_brick_stairs[facing=north]")

    # 寸图中池西石带在土坡脚上，斋北折向井院。只按024-2、024-4的断续与疏密堆石，
    # 不动池岸、桥脚或既有山脊。各行由北而南，数字为露石顶相对68的高度。
    ledges=(
        (917,1831,("1.2..","12321",".12.1")),
        (916,1837,(".21.",".321","1221",".142",".331","1.1.")),
        (908,1843,("..21.",".332.","24421","13312","232..","12...")),
        (915,1849,(".11.","1342","2243",".13.",".1..")),
        (912,1856,("...112","..1242","12.233",".2132.",".2441.","1231..","11....")),
        (917,1865,("12..","232.","1221","..32",".23.","121.","11..")),
        (908,1871,(".22..","23421","24213","12222","..211")),
        (920,1876,("..12.","..231",".1221",".1342",".242.",".11..","221..","32...","121..")),
        (910,1882,("..21","1232","131.",".21.")),
        (917,1886,(".21..","1232.","..232","..14.",".134.","1221.","122..","12...")),
        (918,1895,("..1.23.",".223341","12312.1","132122.",".21123.","..12321")))
    for x,z,rows in ledges:
        for j,row in enumerate(rows):
            for i,c in enumerate(row):
                if c==".":
                    continue
                u,v,h=x+i,z+j,68+int(c)
                b.fill(u,68,v,u,h,v,("stone","andesite","tuff")[(u+v//2)%3])
                if (u+v)%4==0:
                    b.set(u,69,v,"mossy_cobblestone")
                if (u*3+v)%5==1:
                    b.set(u,h,v,"andesite_slab")


def _fish_west(b):
    """样024-2西南池角双佳斋、平台库房、井与值房。024-4分间，三开间东向。"""
    # 样024-2添砌墙、添开角门的红线止于澹怀堂西北角。
    _range(b,(295,770),(295,771.5),(299.25,771.5),(299.25,775.5),(300.75,775.5),fence=True)
    _hall(b,297,772.25,13,5,style="service",h=6,o=1,inside=False)
    b.fill(943,69,1950,945,72,1950,"air")
    b.fill(942,73,1950,946,73,1950,BEAM)
    for a in (942,946):
        b.fill(a,69,1950,a,72,1950,POST)
    # 样024-4澹怀堂西贴改至024-2红线。拆廊后的南侧小院，一门向西，一门向北。
    wall(b,934,69,1950,940,1950)
    wall(b,934,69,1950,934,1959)
    wall(b,928,69,1959,946,1959)
    wall(b,940,69,1955,940,1959)
    wall(b,940,69,1955,946,1955)
    # 小院内角留侧口，廊改墙后的短隔不把人锁在夹墙内。
    b.fill(940,69,1956,940,72,1958,"air")
    b.fill(940,73,1955,940,73,1959,BEAM)
    b.fill(934,69,1952,934,72,1954,"air")
    b.fill(934,73,1951,934,73,1955,BEAM)
    for j in (1951,1955):
        b.fill(934,69,j,934,72,j,POST)
    b.fill(930,69,1959,932,72,1959,"air")
    b.fill(929,73,1959,933,73,1959,BEAM)
    for a in (929,933):
        b.fill(a,69,1959,a,72,1959,POST)
    b.fill(929,68,1952,945,68,1954,PATH)
    b.fill(930,68,1952,932,68,1964,PATH)
    b.fill(943,68,1941,945,68,1954,PATH)
    _fish_south_yard(b)
    # 西岸以北只有山石带，撤下旧稿多出的一排。
    _fish_well_court(b)
    x,z=919,1919
    b.fill(x-7,68,z-10,x+8,68,z+10,PATH)
    b.fill(x+8,68,z-1,931,68,z+1,EDGE)
    b.fill(x-7,69,z-10,x+7,69,z+10,STONE)
    b.fill(x-6,69,z-9,x+6,69,z+9,WOOD)
    b.fill(x+6,69,z-9,x+7,69,z+9,EDGE)
    b.fill(x+8,69,z-2,x+8,69,z+2,"stone_brick_stairs[facing=west]")
    # 顶平台、低女墙、檐下横枋。库房不另造殿座。
    b.fill(x-6,76,z-9,x+6,76,z+9,BEAM)
    b.fill(x-7,77,z-10,x+7,77,z+10,"polished_granite")
    b.fill(x-5,77,z-8,x+5,77,z+8,"bricks")
    for s in (-1,1):
        b.fill(x+6*s,78,z-9,x+6*s,78,z+9,"polished_granite_slab")
        b.fill(x-6,78,z+9*s,x+6,78,z+9*s,"polished_granite_slab")
        b.fill(x-6,70,z+9*s,x+4,75,z+9*s,"calcite")
        b.fill(x-6,70,z+9*s,x+4,70,z+9*s,STONE)
        # 样024-4。次间分隔到内檐之前收住，隔扇旁的口仍可到两旁。
        t=z+3*s
        b.fill(x-6,70,t,x+3,75,t,"calcite")
        # 024-4长隔至全深约三分之二处，收在东前柱内两格，后夹道仍由明间进。
        b.fill(x+2,70,t,x+3,73,t,"air")
        b.fill(x+2,74,t,x+3,74,t,TEAL)
        b.fill(x+1,70,t,x+1,74,t,POST)
        b.fill(x-3,70,t,x,70,t,STONE)
    b.fill(x-6,70,z-8,x-6,75,z+8,"calcite")
    b.fill(x-6,70,z-8,x-6,70,z+8,STONE)
    # 024-2、024-4东外柱至圆窗约占总深两成，收回窗墙，柱里顺檐可走。
    u=x+4
    b.fill(u,70,z-8,u,75,z+8,"calcite")
    b.fill(u,70,z-8,u,70,z+8,STONE)
    b.fill(u+1,69,z-9,x+6,69,z+9,EDGE)
    b.fill(x+6,75,z-9,x+6,75,z+9,TEAL)
    for j in (-9,-3,3,9):
        b.set(x+6,70,z+j,EDGE)
        b.fill(x+6,71,z+j,x+6,74,z+j,POST)
        b.fill(u,75,z+j,u+1,75,z+j,"dark_oak_log[axis=x]")
        b.fill(u,70,z+j,u,74,z+j,TEAL)
    # 两旁圆光窗、明间槅扇。格心与折收处仅作意，西后间从中间出井院。
    for s in (-1,1):
        for j in range(-2,3):
            for k in range(-2,3):
                r=j*j+k*k
                if r<=6:
                    m=TEAL if r>=4 else ("warped_fence" if not j or not k else PAPER)
                    b.set(u,73+k,z+s*6+j,m)
        # 西侧窄带在次间与明间两侧收口，保留通井院的中口。
        b.fill(x-4,70,z+4*s,x-4,75,z+8*s,BEAM)
        b.fill(x-4,70,z+3*s,x-4,74,z+3*s,"stripped_dark_oak_log")
        b.fill(x-4,72,z+5*s,x-4,74,z+8*s,PAPER)
        b.fill(x-4,75,z+s,x-4,75,z+8*s,BEAM)
        b.fill(x-4,70,z+2*s,x-4,74,z+2*s,POST)
        # 024-2 西面明间分格短条与南北两旁白墙有别，绿装只参照释文。
        b.fill(x-6,70,z+3*s,x-6,74,z+3*s,POST)
        b.fill(x-6,70,z+2*s,x-6,74,z+2*s,TEAL)
        b.fill(x-6,72,z+2*s,x-6,73,z+2*s,"warped_fence")
        # 西隔线与后墙间留一格净道，端部收枋。口宽为取整，图不记开合。
        b.fill(x-5,70,z+3*s,x-5,73,z+3*s,"air")
        b.fill(x-5,74,z+2*s,x-5,74,z+3*s,BEAM)
        # 门扇折收沿前框，给紧邻的次间通口让出净宽。折收朝向为推定。
        b.fill(u,70,z+2*s,u,74,z+2*s,TEAL)
        b.fill(u,72,z+2*s,u,73,z+2*s,"warped_fence")
        b.fill(u-1,70,z+2*s,u-1,73,z+2*s,"warped_trapdoor[open=true,facing=west]")
        b.set(u-1,74,z+2*s,BEAM)
    b.fill(x-4,74,z-1,x-4,74,z+1,BEAM)
    for a in (x-6,u):
        b.fill(a,70,z-1,a,73,z+1,"air")
        b.fill(a,74,z-1,a,74,z+1,TEAL)
    b.fill(x-7,69,z-1,x-7,69,z+1,"stone_brick_stairs[facing=east]")
    # 西侧井位置依图，井身只露井圈，不改原地形水位。
    b.fill(904,68,1923,907,68,1927,EDGE)
    b.fill(905,69,1924,907,69,1926,"stone_brick_slab")
    b.set(906,69,1925,"water_cauldron[level=3]")
    # 一端矮榻，另一端茶几。无原件陈设档可据，点到即止。
    _couch(b,x-1,70,z-7,tint="cyan")
    _table(b,x-1,70,z+6)
    for j in (0,6,-6):
        _lamp(b,x+1,70,z+j,4)
    _tablet(b,x+6,75,z,"雙佳齋","east")
    # 西南池角“树”签、斋北山石，东廊转角外花木。树种与花色仅借绢本。
    _tree(b,296,770.5,2416,kind="oak",h=13)
    _tree(b,328.75,773.25,2417,h=9)
    _court_stones(b,925,1906,[(-2,-1,3,1),(0,0,4,1),(2,0,2,1)])
    _fish_gables(b)


def _fish_gables(b):
    """样024-2、024-4同见斋山两端短格。北贴山，南从西后隔线接出，均不另定用途。"""
    # 按现有北值房东山线，向南接北短间。线旁有短矩形，口宽和门头从简推拟。
    b.fill(909,68,1902,931,68,1903,PATH)
    b.fill(930,68,1902,931,68,1927,PATH)
    b.fill(928,68,1918,931,68,1920,EDGE)
    b.fill(909,68,1904,910,68,1919,PATH)
    b.fill(908,68,1907,908,68,1919,PATH)
    b.fill(916,69,1900,916,72,1901,"calcite")
    b.set(916,69,1900,STONE)
    b.set(916,69,1901,EDGE)
    b.fill(916,70,1901,916,72,1901,"stripped_spruce_log")
    b.fill(916,73,1901,916,73,1905,"dark_oak_log[axis=z]")
    b.fill(915,74,1901,917,74,1905,"deepslate_tile_slab")
    b.fill(916,74,1901,916,74,1905,TILE)
    # 北格两端为双线，两侧开合未详，按院地平过以保留原来的东西通路，南格南面分扇接旧房。用低坡与斋平台区别，不与斋内榻几相穿。
    for a,A,c,C in ((913,918,1905,1909),(915,921,1929,1933)):
        b.fill(a,68,c,A,68,C,PATH)
        b.fill(a,69,c,A,69,C,STONE)
        b.fill(a+1,69,c+1,A-1,69,C-1,WOOD)
        for i in (a,A):
            b.fill(i,70,c,i,74,C,"calcite")
            b.fill(i,70,c,i,70,C,STONE)
        far=c if a==913 else C
        b.fill(a,70,far,A,74,far,"calcite")
        b.fill(a,70,far,A,70,far,STONE)
        b.fill(a,74,c,A,74,C,BEAM)
        b.fill(a-1,75,c,A+1,75,C,"deepslate_tile_slab")
        b.fill(a,75,c,A,75,C,TILE)
        b.fill(a+1,76,c,A-1,76,C,"deepslate_tile_slab")
    b.fill(913,69,1907,918,73,1908,"air")
    b.fill(914,69,1906,917,69,1906,"air")
    b.fill(911,68,1907,919,68,1908,PATH)
    b.fill(920,68,1908,929,68,1908,PATH)
    b.fill(913,68,1907,918,68,1908,EDGE)
    b.fill(917,70,1933,918,73,1933,"air")
    for i,c in ((913,1905),(913,1909),(918,1906),(918,1909)):
        b.fill(i,70,c,i,73,c,"stripped_spruce_log")
    b.fill(913,69,1906,913,73,1906,"air")
    for a in (916,919):
        b.fill(a,70,1933,a,73,1933,"stripped_spruce_log")
    b.fill(917,74,1933,918,74,1933,TEAL)
    # 井院东北短墙与贴山小格交接，门枋落在北墙上。
    b.fill(916,70,1905,916,72,1905,"stripped_spruce_log")


def _fish_east_spurs(b):
    """样024-2池外东山。北头分脚，南头尖收。中隙朝池东桥，东侧仍可沿岸走。"""
    # (南坐标, 西缘, 东缘)。沿池线和敞厅北山局部插值。北段南口内凹，
    # 末二行只落两脚。图上山纹仅示大势，夹土、露石、峰高均推拟。
    north=((1832,1056,1057),(1834,1055,1062),(1837,1057,1065),
           (1840,1055,1068),(1843,1056,1069),(1846,1057,1072),
           (1849,1056,1071),(1852,1055,1074),(1855,1056,1076),
           (1857,1058,1077),(1858,1059,1076))
    south=((1863,1063,1073),(1864,1061,1077),(1866,1059,1078),
           (1869,1056,1076),(1872,1055,1075),(1875,1057,1076),
           (1878,1056,1074),(1881,1057,1076),(1884,1058,1077),
           (1886,1057,1075),(1889,1060,1076),(1891,1059,1073),
           (1894,1061,1072),(1896,1063,1070),(1899,1062,1069),
           (1902,1064,1068),(1904,1065,1066))
    # 石脊依图中成丛短笔错开，在西坡与南端留土洼。数值为峰心、两半径、相对峰值。
    ribs=((1057,1836,2,3,3),(1062,1839,2,4,5),(1067,1844,2,3,5),
          (1058,1847,2,4,4),(1063,1849,2,4,6),(1069,1851,3,3,4),
          (1061,1854,2,3,5),(1058,1856,2,2,3),(1074,1855,2,3,3),
          (1066,1866,2,4,4),(1072,1868,2,4,5),(1076,1866,2,2,3),
          (1059,1871,2,4,4),(1063,1874,2,3,5),(1074,1879,2,5,5),
          (1069,1880,3,5,7),(1059,1883,2,4,3),(1065,1886,2,5,6),
          (1072,1888,3,4,5),(1062,1892,2,4,4),(1068,1897,2,4,4),
          (1065,1901,2,3,3))
    for edge in (north,south):
        rows={}
        for (a,l,r),(c,p,q) in zip(edge,edge[1:]):
            for z in range(a,c+1):
                t=(z-a)/(c-a)
                rows[z]=(round(l+t*(p-l)),round(r+t*(q-r)))
        for z,(l,r) in rows.items():
            for x in range(l,r+1):
                if 1856<=z<=1858 and 1064-(z-1856)<=x<=1070+(z-1856):
                    continue
                depth=min(x-l,r-x,z-edge[0][0],edge[-1][0]-z)
                if 1853<=z<=1858 and 1063<=x<=1071:
                    depth=min(depth,1856-z)
                # 样式房图档研究二册页191仅指西部有低土山。东部只拟低石带，
                # 两边收脚，不把图上的竖笔按一整道高土山起坡。
                h=1+min(2,max(0,depth)//3)
                rock=0
                for a,c,rx,rz,top in ribs:
                    if abs(x-a)>rx or abs(z-c)>rz:
                        continue
                    rr=((x-a)/rx)**2+((z-c)/rz)**2
                    if rr<=1.04:
                        rock=max(rock,min(5,top)-round(2.1*rr))
                pattern=(x*3+z*7+(x//2)*(z//3))%13
                H=68+max(h,rock)
                b.fill(x,69,z,x,H,z,"tuff")
                if rock>=h:
                    mat="andesite" if pattern<6 else "stone" if pattern<11 else "tuff"
                    b.fill(x,69+max(0,h-2),z,x,H,z,mat)
                    if rock>h and pattern in (5,9):
                        # 侧腰换色，顶端小收，避免从敞厅望去像一道齐砌石墙。
                        b.set(x,H-1,z,"mossy_cobblestone" if pattern==5 else "tuff")
                        b.set(x,H,z,"stone_stairs[facing="+("west" if x>1066 else "east")+"]")
                    if pattern in (0,3,10):
                        b.set(x,H,z,"andesite_slab" if pattern else "mossy_cobblestone_slab")
                else:
                    b.set(x,H,z,"moss_block" if pattern<3 else "grass_block")
                    if not depth and pattern in (5,7,12):
                        b.set(x,H,z,"andesite_slab")


def _fish_east(b):
    """样024-4知鱼亭外廊取西、北两边接廊。024-2及其释文所引024-05，方柱红柱绿装。"""
    x,z=1048,1936
    # 南廊外墙朝东，北廊外墙朝南。依绢本区分菱花、海棠、扇叶等孔，不逐扇认定原样。
    for a,c,u,v in ((1037,1952,1043,1952),(1043,1942,1043,1952),
                    (1054,1931,1064,1931),(1064,1925,1064,1931)):
        gallery(b,a,69,c,u,v)
    # 两条廊均折一直角。直段止于轴交点，向外补足转角台明、枋和瓦。
    for a,c in ((1043,1952),(1064,1931)):
        b.fill(a+1,69,c+1,a+2,69,c+2,STONE)
        b.fill(a+1,75,c+1,a+3,75,c+3,"deepslate_tile_slab")
        b.fill(a+1,75,c+1,a+2,75,c+2,TILE)
        b.set(a+1,76,c+1,"deepslate_tile_slab")
        b.set(a+1,74,c+1,BEAM)
    # 借绢本南面叶形、菱形、束腰和东墙的方、圆形取孔。道咸图不详每扇纹样。
    # 图案从上往下读，半格勾边，花心留空或加细棂，避免一排实心十字。
    panes={"leaf":("..+","+o+","b.."), "bow":("+.+","+o+","+.+"),
           "round":("t+t","+o+","b+b"),"diamond":(".+.","+o+",".+."),
           "square":(".+.","+o+","+++")}
    def leak(a,c,dx,dz,n,shape):
        col={".":"calcite","+":"dark_oak_fence","o":"air",
             "t":"smooth_stone_slab[type=top]","b":"smooth_stone_slab"}
        # 顺墙门柱与下碱，廊内与花木侧均可辨窗形。
        for i in range(n):
            u,v=a+i*dx,c+i*dz
            b.set(u,70,v,STONE)
            b.fill(u,71,v,u,73,v,"dark_oak_log" if i in (0,n-1) else "calcite")
            b.set(u,74,v,"calcite")
        for mid,mode in shape:
            for j,row in enumerate(panes[mode]):
                for k,ch in enumerate(row):
                    i=mid+k-1
                    b.set(a+i*dx,73-j,c+i*dz,col[ch])
    leak(1045,1942,0,1,13,((2,"round"),(6,"square"),(10,"diamond")))
    leak(1054,1933,1,0,13,((2,"leaf"),(6,"diamond"),(10,"bow")))
    leak(1066,1927,0,1,6,((2,"square"),))
    b.set(1066,74,1933,BEAM)
    b.fill(1044,74,1954,1045,74,1954,"dark_oak_log[axis=x]")
    # 四周矮栏，东南内槅依绢本的浅色裙板、透格和横披。转角通廊，西、北可下台。
    pavilion(b,x,69,z,13,h=8)
    b.fill(x-5,69,z-5,x+5,69,z+5,WOOD)
    for s in (-1,1):
        for i in range(-5,6):
            for ex,ez in ((i,s*6),(s*6,i)):
                opening=s<0 and abs(i)<2 or s>0 and i<=-4
                b.set(x+ex,70,z+ez,"air" if opening else "warped_fence")
                if abs(ex)==6:b.set(x+ex-s,70,z+ez,"air")
            if abs(i)>3:continue
            # 西北两向通池，东南槅扇下设裙板，外绕回廊。
            for ex,ez in ((i,s*3),(s*3,i)):
                for j in range(7):
                    if abs(i)==3:m=EDGE if j==0 else POST
                    elif j==6:m=BEAM
                    elif j==5:m=TEAL
                    elif s==-1 and abs(i)<2:m="air"
                    elif j<=1:m=("stripped_oak_wood" if j else "stripped_warped_stem") if s>0 else TEAL
                    elif j==4 and s>0:m="warped_fence"
                    elif s>0 and i%2:m="mangrove_fence"
                    else:m=PAPER
                    b.set(x+ex,70+j,z+ez,m)
    for dx,dz,face in ((1,0,"south"),(0,1,"east")):
        # 栏与窗之间留一圈步道。低处裙板外压薄边，窗心用竖格分扇。
        for i in range(-2,3):
            u,v=x+dx*i+dz*4,z+dz*i+dx*4
            trim="mangrove" if i%2 else "oak"
            b.set(u,71,v,trim+"_trapdoor[open=true,facing="+face+"]")
        for i in range(-3,6):
            u,v=x+dx*i+dz*6,z+dz*i+dx*6
            b.set(u,70,v,"stripped_warped_stem" if i in (-3,0,3) else "dark_oak_fence")
            # i=-3 是漏墙端柱，低栏压板止于柱侧。
            b.set(u,71,v,"dark_oak_log" if i==-3 else "warped_trapdoor[half=bottom,facing="+face+"]")
    b.fill(x-7,69,z-1,x-7,69,z+1,"stone_brick_stairs[facing=east]")
    _tablet(b,x,75,z-6,"知魚亭","north")
    b.fill(x-2,70,z+2,x+2,70,z+2,"spruce_stairs[facing=south]")
    b.set(x+2,70,z+1,"spruce_slab")
    b.set(x+2,70,z-1,"spruce_slab")
    # 敞厅，样024-2跨页题签。三间卷棚，西向临池敞开，南山西端接廊。
    _fish_east_spurs(b)
    a,c=1066,1917
    hall(b,a,69,c,19,9,bays=3,roof="juan",facing="w",style="garden",
         base=1,h=8,overhang=2,interior=False)
    b.fill(a-5,69,c-8,a+3,69,c+8,WOOD)
    b.fill(a-5,70,c-8,a+3,75,c+8,"air")
    for i in (-4,4):
        b.fill(a+i,75,c-9,a+i,75,c+9,TEAL)
        for j in (-9,-3,3,9):
            b.set(a+i,70,c+j,EDGE)
            b.fill(a+i,71,c+j,a+i,75,c+j,POST)
        for j in (-6,0,6):
            if i==4 or j:
                b.fill(a+i,70,c+j-2,a+i,70,c+j+2,"warped_fence")
    b.fill(a+4,71,c-8,a+4,74,c+8,"air")
    for j in (-3,3):
        b.fill(a+4,71,c+j,a+4,74,c+j,POST)
    # 两山另有两柱。北山按约四分点，南山西柱向里收一格，旧廊轴仍可直穿。
    # 绢本南山可辨矮格栏、上口横披及架空的外柱，北面照柱间推作同一收口。
    for s in (-1,1):
        line=c+9*s
        west=-2 if s<0 else -1
        side="north" if s<0 else "south"
        b.fill(a-3,70,line,a+3,74,line,"air")
        b.fill(a-3,75,line,a+3,75,line,TEAL)
        for j in range(-3,4):
            if j in (west,2):
                b.set(a+j,70,line,EDGE)
                b.fill(a+j,71,line,a+j,75,line,POST)
            else:
                b.set(a+j,74,line,"warped_slab[type=top]")
                if s<0 or j>west:
                    b.set(a+j,70,line,"warped_fence")
                    b.set(a+j,71,line,"warped_trapdoor[half=bottom,facing="+side+"]")
        b.fill(a+3,70,c+s*4,a+3,70,c+s*8,"spruce_stairs[facing=east]")
        _lamp(b,a,70,c+6*s,4)
    b.fill(a-6,69,c-2,a-6,69,c+2,"stone_brick_stairs[facing=east]")
    b.fill(1052,68,c-1,a-7,68,c+1,PATH)


def _fish_screens(b,z,axes,doors,frame,post):
    """朝池各殿的内檐门窗。开间内两旁留折扇，槛窗保留上下横档。"""
    for a,c in zip(axes,axes[1:]):
        m=round((a+c)/2)
        b.fill(a+1,70,z,c-1,75,z,PAPER)
        b.fill(a+1,70,z,c-1,70,z,BEAM)
        b.fill(a+1,71,z,c-1,71,z,frame)
        b.fill(a+1,75,z,c-1,75,z,frame)
        if m in doors:
            b.fill(m-1,70,z,m+1,74,z,"air")
            for j in (m-2,m+2):
                b.fill(j,70,z,j,71,z,frame)
                b.fill(j,72,z,j,74,z,"mangrove_fence" if frame==POST else "warped_fence")
        else:
            b.fill(m,72,z,m,74,z,frame)
    for u in axes:
        b.fill(u,70,z,u,75,z,post)
    b.fill(axes[0],76,z,axes[-1],76,z,BEAM)


def _fish_water_hall(b):
    """样024-2与024-4五间周廊，池台上光风霁月。绢本借卷棚、槛栏和油饰。"""
    from timber import _Frame,_roof
    t=_Frame(b,992,1868,"s")
    cols=(-19,-16,-10,-3,3,10,16,19)
    green="stripped_warped_stem"
    t.f(-20,69,-9,20,69,9,EDGE)
    t.f(-19,69,-8,19,69,8,PATH)
    t.f(-15,69,-4,15,69,4,WOOD)
    for s in (-1,1):
        # 显出三间开门的后期状态。背水一面亦按图中三组分扇。
        _fish_screens(b,1868+s*5,[992+u for u in cols[1:-1]],(986,992,998),POST,green)
        u=s*16
        t.f(u,70,-4,u,70,4,BEAM)
        t.f(u,71,-4,u,71,4,POST)
        t.f(u,72,-4,u,74,4,PAPER)
        for v in (-2,2):
            t.f(u,72,v,u,74,v,POST)
        t.f(u,75,-4,u,75,4,POST)
        t.f(u,76,-5,u,76,5,BEAM)
        # 四面外廊在转角贯通，两山不封。栏杆留明间与两山上台的缺口。
        for j in (-1,1):
            t.f(3*j,70,8*s,19*j,70,8*s,"warped_fence")
            t.f(19*s,70,2*j,19*s,70,8*j,"warped_fence")
        for v in (-5,5):
            t.s(19*s,70,v,EDGE)
            t.f(19*s,71,v,19*s,75,v,green)
        t.f(19*s,76,-8,19*s,76,8,TEAL)
        t.f(19*s,77,-9,19*s,77,9,BEAM)
        t.f(-19,76,8*s,19,76,8*s,TEAL)
        for i in cols:
            t.s(i,70,8*s,EDGE)
            t.f(i,71,8*s,i,75,8*s,green)
            t.s(i,76,8*s,GOLD)
            t.f(i,77,-9,i,77,9,BEAM)
        t.f(-20,77,8*s,20,77,8*s,BEAM)
        t.f(-2,69,10*s,2,69,10*s,t.stairs("stone_brick",2 if s>0 else 0))
        t.f(21*s,69,-1,21*s,69,1,t.stairs("stone_brick",1 if s>0 else 3))
    # 样024-2红签“改糊高麗紙”。梢间和两山的棂贴槛窗，不再占用廊心一格。
    # 两山分格取图102两横点，内隔尺寸已含柱脚。朱棂、白纸与上层横格分开。
    for s in (-1,1):
        for i in (-13,13):
            for j in range(i-2,i+3):
                if j!=i:
                    t.f(j,72,5*s,j,74,5*s,"white_wool")
                t.s(j,73,6*s,"mangrove_trapdoor[open=true,facing="+("north" if s<0 else "south")+"]")
        for v in range(-4,5):
            if abs(v)!=2:t.f(16*s,72,v,16*s,74,v,"white_wool")
            t.s(17*s,73,v,"mangrove_trapdoor[open=true,facing="+("west" if s<0 else "east")+"]")
        # 图102南北各三组，中间每槽细分四扇。以两侧各一扇朝前、一扇内收示开门。
        for i in (-6,0,6):
            for j in (i-2,i+2):
                for d in (5,4):
                    t.s(j,70,d*s,POST)
                    t.s(j,71,d*s,"red_terracotta")
                    t.s(j,72,d*s,RAIL)
                    t.s(j,73,d*s,"dark_oak_fence")
                    t.s(j,74,d*s,RAIL)
        # 绢本廊柱间有青色低格栏，上缘一道横枋。后檐参前檐，两山保留既有上台口。
        for i in range(-18,19):
            if abs(i)>3 and i not in cols:
                t.s(i,71,8*s,"warped_trapdoor[half=bottom,facing="+("north" if s<0 else "south")+"]")
        for j in range(-7,8):
            if abs(j)>=2 and abs(j)!=5:
                t.s(19*s,71,j,"warped_trapdoor[half=bottom,facing="+("west" if s<0 else "east")+"]")
    _roof(t,78,39,17,2,"juan_xie","gray","study",cols)
    # 两翼保留阅书与小憩的推拟陈设，门内不再立两道截断次间的罩。
    _study(b,980,70,1868,3)
    _table(b,1005,70,1868,"tea")
    for u in (-10,10):
        _lamp(b,992+u,70,1868)
        # 檐柱穿至额枋。悬灯仅作照明，移进一格，避免把两根南柱截在半空。
        _lamp(b,992+u,70,1875,4)
    _tablet(b,992,75,1876,"光風霽月")


def _fish_front(b):
    """样024-2南排。中五间与北出三间同堂，西接澹怀堂，东连半亩园。"""
    from timber import _Frame,_roof
    _plot(b,(299,771),(325,776),STONE)
    b.fill(989,68,1961,995,68,1966,PATH)
    # 原观景点北侧外坡落差一格，以三格踏石衔接，不作另一级殿阶。
    b.fill(989,68,1973,991,68,1973,"stone_brick_stairs[facing=north]")
    b.fill(975,68,1944,1009,68,1961,EDGE)
    b.fill(974,69,1944,1010,69,1961,EDGE)
    b.fill(976,69,1947,1008,69,1957,WOOD)
    b.fill(978,69,1934,1006,69,1945,EDGE)
    b.fill(983,69,1939,1001,69,1947,WOOD)
    cols=(975,982,988,996,1002,1009)
    rear=(979,982,988,996,1002,1005)
    # 样024-2门扇标记只在南檐明间。抱厦北出三间，两山留廊。
    _fish_screens(b,1958,cols,(992,),TEAL,POST)
    _fish_screens(b,1938,rear[1:-1],(992,),TEAL,POST)
    for s in (-1,1):
        a=992+17*s
        c=992+10*s
        _fish_screens(b,1946,sorted((a,c)),(),TEAL,POST)
        b.fill(a,70,1944,a,77,1960,"calcite")
        b.fill(a,70,1944,a,70,1960,STONE)
        b.fill(a,77,1944,a,77,1960,BEAM)
        b.fill(c,70,1939,c,71,1945,BEAM)
        b.fill(c,72,1939,c,74,1945,PAPER)
        b.fill(c,75,1938,c,76,1946,TEAL)
        for z in (1941,1944):
            b.fill(c,72,z,c,74,z,POST)
        b.fill(c+3*s,76,1935,c+3*s,76,1944,TEAL)
        b.fill(c+3*s,77,1935,c+3*s,77,1944,BEAM)
        for z in (1938,1944):
            b.fill(c+3*s,70,z,c+3*s,75,z,POST)
        # 槛内西次、东次只由半扇屏分隔。样024-4两侧有别，按图留出中部通道。
        for z,Z in ((1947,1948),(1955,1957)):
            b.fill(c,70,z,c,75,Z,BEAM)
            b.fill(c,72,z,c,74,Z,PAPER)
        b.fill(c,76,1946,c,76,1958,TEAL)
    for axes,z,Z in ((cols,1944,1960),(rear,1935,1944)):
        for u in axes:
            b.fill(u,77,z,u,77,Z,BEAM)
            for j in (z,Z):
                if j==1944 and 982<=u<=1002:
                    continue
                b.set(u,70,j,EDGE)
                b.fill(u,71,j,u,75,j,POST)
        for j in (z,Z):
            b.fill(axes[0],76,j,axes[-1],76,j,TEAL)
            b.fill(axes[0],77,j,axes[-1],77,j,BEAM)
    b.fill(989,69,1933,995,69,1933,"stone_brick_stairs[facing=south]")
    b.fill(989,69,1962,995,69,1962,"stone_brick_stairs[facing=north]")
    _roof(_Frame(b,992,1940,"s"),78,27,11,1,"juan_xie","gray","garden",[u-992 for u in rear])
    _roof(_Frame(b,992,1952,"s"),78,35,17,1,"juan","gray","garden",[u-992 for u in cols])
    # 样024-4轴上方框内有曲靠与小方，中堂用低地平与靠座示意，不题宝座名。
    b.fill(989,70,1947,995,70,1952,BEAM)
    b.fill(990,71,1948,994,71,1951,"red_carpet")
    b.fill(990,71,1947,994,72,1947,"spruce_planks")
    b.fill(991,72,1947,993,72,1947,TEAL)
    b.fill(991,71,1948,993,71,1948,"spruce_slab")
    b.fill(990,70,1953,994,70,1953,"dark_oak_stairs[facing=north]")
    for x in (989,995):
        b.fill(x,71,1947,x,71,1949,"dark_oak_fence")
    # 抱厦北窗下横抹与小长方仅取屏案轮廓，屏两端绕行。西山窗边断续低座。
    for x in (985,989,995,999):
        b.fill(x,70,1940,x,74,1940,BEAM)
    b.fill(985,74,1940,999,74,1940,BEAM)
    for u in (986,996):
        b.fill(u,70,1940,u+2,70,1940,TEAL)
        b.fill(u,71,1940,u+2,73,1940,PAPER)
    for x in (990,994):
        b.set(x,70,1941,"dark_oak_fence")
    b.fill(990,71,1941,994,71,1941,"dark_oak_slab[type=top]")
    b.fill(980,70,1950,981,70,1954,"spruce_slab")
    b.fill(1003,70,1956,1007,70,1957,"spruce_slab")
    for x in (988,996):
        for z in (1943,1955):
            _lamp(b,x,70,z)
    # 西翼有单独题签。山墙、前后廊、向池门与朝南整排槛窗。
    w=(946,951,957,963,969,974)
    b.fill(946,68,1943,974,68,1960,PATH)
    b.fill(946,69,1944,974,69,1960,EDGE)
    b.fill(947,69,1948,973,69,1956,WOOD)
    _fish_screens(b,1947,w,(960,),TEAL,POST)
    _fish_screens(b,1957,w,(),TEAL,POST)
    for x in w:
        for z in (1945,1959):
            b.fill(x,70,z,x,75,z,POST)
        b.fill(x,77,1945,x,77,1959,BEAM)
    for z in (1945,1959):
        b.fill(946,76,z,974,76,z,TEAL)
        b.fill(946,77,z,974,77,z,BEAM)
    for x in (946,974):
        b.fill(x,70,1945,x,76,1959,"calcite")
        b.fill(x,70,1945,x,70,1959,STONE)
    b.fill(958,69,1943,962,69,1943,"stone_brick_stairs[facing=south]")
    _roof(_Frame(b,960,1952,"s"),78,29,15,1,"juan","gray","garden",[u-960 for u in w])
    for x in (951,963,969):
        _lamp(b,x,70,1952)
    # 西一间与东梢内的短隔，依踏勘图取大致位置，不指认床炕。
    for x in (951,969):
        for z,Z in ((1948,1949),(1954,1956)):
            b.fill(x,70,z,x,75,Z,BEAM)
            b.fill(x,72,z,x,74,Z,PAPER)
        b.fill(x,76,1947,x,76,1957,TEAL)
    b.fill(970,70,1949,972,70,1952,"dark_oak_slab")
    for x in (988,996):
        # 图102与水粉本南檐明间两柱直达额枋。灯随横梁收进廊下，不截断红柱。
        _lamp(b,x,70,1959,4)
    # 南面只明间开门。水粉本与图102一致，早绢本的左右次间槅扇不再照搬。
    # 次、梢间窗下灰砖，绿色棂心压在上槛之内。中央四扇开向两侧，北抱厦同留方口。
    for a,c in zip(cols,cols[1:]):
        if a==988:continue
        b.fill(a+1,70,1958,c-1,71,1958,"stone_bricks")
        for i in range(a+1,c):
            if i!=round((a+c)/2):
                b.set(i,73,1959,"warped_trapdoor[open=true,facing=south]")
    for j in (1938,1958):
        for i in (989,990,994,995):
            b.set(i,70,j,TEAL)
            b.set(i,71,j,"warped_planks")
            b.fill(i,72,j,i,74,j,"warped_fence" if i in (990,994) else PAPER)
    _fish_banmu(b)


def _fish_stone_water(b):
    """样024-2与024-4对读。西台角留水心，东池颈取撤台后的两簇。"""
    # 以台角和池边复量石群外廓。点为普通水，波纹为较深处，数字为石顶高出水面格数。
    # 文字记太湖石围深窝，确切深度、石高和进出口是按图意补的。
    west=(".....11121...",
          "...1321.11...",
          "..21.......10",
          ".02.~~~~~..21",
          "....~~~~~.11.",
          "112.......0..",
          ".11..1210....")
    south=("......011210...",
           ".....1211.11...",
           "...............",
           ".12210....11210",
           "110.11...01021.",
           "....01.......0.")
    east=("......01120.",
          "....110.01..",
          "...11.......",
          "011.210.....",
          "....01..011.")
    # 图102东池颈旁，北簇横展开，南簇短而偏东。以墨线外廓定相对位置，
    # 低处让水，水下石脚与露出高度推拟。旧折台及桩列不入晚景。
    neck=("..........",
          ".1...11...",
          "..211210..",
          "..11.10...",
          "..........",
          ".00011120.",
          "......011.",
          ".......10.")
    for x,z,rows in ((948,1881,west),(980,1896,south),(1034,1880,east),(1009,1847,neck)):
        for j,row in enumerate(rows):
            for i,ch in enumerate(row):
                a=x+i-len(row)//2
                c=z+j-len(rows)//2
                if ch==".":
                    continue
                if ch=="~":
                    b.set(a,60,c,EDGE)
                    b.fill(a,61,c,a,65,c,"water")
                    continue
                top=65+int(ch)
                b.fill(a,63,c,a,top,c,"andesite" if (a+2*c)%3 else "stone")
                if (2*a+c)%5==0:b.set(a,65,c,"mossy_cobblestone")
                if ch!="0" and (a+3*c)%4==0:
                    b.set(a,top,c,"polished_andesite_slab")


def _fish_pool(b,x,z):
    """样024-4、024-2。中台北接宽颈，左右窄堤，西北折桥从台角另出。"""
    b.fill(x-58,62,z-47,x+7,62,z+45,EDGE)
    b.fill(x+8,61,z-47,x+58,61,z+45,"sandstone")
    b.fill(x+8,62,z-47,x+58,62,z+45,"sand")
    b.fill(x-58,63,z-47,x+58,64,z+45,"water")

    def cope(a,c,A,C,h=62):
        b.fill(a,h,c,A,67,C,STONE)
        b.fill(a,68,c,A,68,C,EDGE)

    def rail(a,c,A,C):
        bays=max(1,round(max(abs(A-a),abs(C-c))/6))
        b.fill(a,69,c,A,69,C,RAIL)
        for j in range(bays+1):
            b.set(a+round((A-a)*j/bays),69,c+round((C-c)*j/bays),"quartz_pillar")

    cope(961,1857,1023,1881)
    cope(986,1833,998,1856)
    b.fill(989,68,1833,995,68,1857,PATH)
    rail(961,1881,1023,1881)
    for s in (-1,1):
        for a in range(6,60,6):
            b.set(x+s*a,69,z-48,"quartz_pillar")
            b.set(x+s*a,69,z+46,"quartz_pillar")
        for c in (*range(1832,1859,6),1866,*range(1869,1926,6),1926):
            b.set(x+s*59,69,c,"quartz_pillar")
        # 西洞在绢本、水粉图俱清楚。东洞沿用对侧推定。孔顶以整石压住两边。
        for j in range(32,59):
            a=x+j*s
            if 42<=j<=46:
                b.fill(a,68,1859,a,68,1863,EDGE)
            else:
                cope(a,1859,a,1863)
        # 两侧桥头各留一小块回身地，池台中段收回原图宽度。
        cope(x+32*s,1864,x+33*s,1867)
        rail(x+59*s,1859,x+31*s,1859)
        rail(x+59*s,1863,x+33*s,1863)
        rail(x+33*s,1863,x+33*s,1867)
        rail(x+33*s,1867,x+31*s,1867)
        rail(x+31*s,1867,x+31*s,1881)
        rail(x+31*s,1859,x+31*s,1857)
        rail(x+6*s,1833,x+6*s,1857)
    rail(998,1857,1023,1857)
    rail(986,1857,968,1857)
    rail(961,1857,964,1857)
    # 折桥在西角内侧入台，北行再折西。转角墩和亭基着底，短跨下仍通水。
    cope(943,1843,953,1853)
    cope(954,1846,963,1850,67)
    cope(964,1846,968,1850)
    cope(964,1851,968,1856,67)
    rail(964,1857,964,1850)
    rail(964,1850,953,1850)
    rail(968,1857,968,1846)
    rail(968,1846,953,1846)
    rail(943,1843,943,1853)
    for c,C in ((1843,1846),(1853,1850)):
        rail(943,c,953,c)
        rail(953,c,953,C)
    _pav(b,301,750,7)
    # 图102、103都只从东边接桥。四十景绢本西、南两面有外栏，东口上亭。
    # 通用方亭模板在南北两侧各留三个踏步，恰压池沿。恢复转角相接的栏线。
    for side in (1843,1853):
        b.fill(947,69,side,949,69,side,RAIL)
        b.set(948,69,side,"quartz_pillar")
    # 折桥转角望柱比朱色横杆略高。内角与外角落在同一墩的两角。
    for a,c in ((964,1850),(968,1846),(953,1850),(953,1846),(964,1857),(968,1857)):
        b.set(a,70,c,"quartz_slab")
    # 四方亭改绿柱红装，凭栏坐看桥洞。
    tx,tz=P(301,750)
    b.fill(tx+2,70,tz-1,tx+3,71,tz+1,"air")
    b.fill(tx+4,69,tz-1,tx+4,69,tz+1,"stone_brick_stairs[facing=west]")
    for i in (-3,3):
        for j in (-3,3):
            b.fill(tx+i,71,tz+j,tx+i,74,tz+j,"stripped_warped_stem")
            b.set(tx+i,75,tz+j,"red_terracotta")
        # 绢本四方亭。柱间檐下另有横格，靠背下隐见格栏。取廊内三面作座。
        b.fill(tx-2,74,tz+i,tx+2,74,tz+i,"warped_fence")
        b.fill(tx+i,74,tz-2,tx+i,74,tz+2,"warped_fence")
        side="north" if i<0 else "south"
        b.fill(tx-2,70,tz+i,tx+2,70,tz+i,"dark_oak_fence")
        b.fill(tx-2,71,tz+i,tx+2,71,tz+i,"mangrove_trapdoor[half=bottom,facing="+side+"]")
        b.fill(tx-2,70,tz+i*2//3,tx+2,70,tz+i*2//3,"mangrove_slab")
    b.fill(tx-3,70,tz-2,tx-3,70,tz+2,"dark_oak_fence")
    b.fill(tx-3,71,tz-2,tx-3,71,tz+2,"mangrove_trapdoor[half=bottom,facing=west]")
    b.fill(tx-2,70,tz-1,tx-2,70,tz+1,"mangrove_slab")
    # 绢本及水粉本皆见方亭靠背挑向柱外。座下透空格、座沿与上口分三层。
    # 只取西、南、北三边，北面照南面推。座外的竖撑和薄压栏用活板折线表现。
    for dx,dz,face in ((0,1,"south"),(-1,0,"west"),(0,-1,"north")):
        for k in range(-2,3):
            a,c=tx+dx*4+dz*k,tz+dz*4+dx*k
            if not k%2:
                b.set(a,71,c,"mangrove_trapdoor[open=true,facing="+face+"]")
            b.set(a,72,c,"mangrove_trapdoor[half=bottom,facing="+face+"]")
    # 四角柱仍按晚期涂饰。早画见檐下横格、彩枋、平头方形宝顶。
    for d in (-3,3):
        for k in (-2,-1,1,2):
            tone="red_terracotta" if abs(k)==2 else TEAL
            b.set(tx+k,75,tz+d,tone)
            b.set(tx+d,75,tz+k,tone)
    b.set(tx,80,tz,"deepslate_tile_wall")
    b.set(tx,81,tz,"polished_deepslate_slab")
    b.set(tx,82,tz,"air")
    _fish_water_hall(b)
    # 样024-4、024-2重合的山石图记。四簇在北颈两旁，余在两台角与南面。
    # 两处北颈东石与三处台侧石另按图排，仍按旧序取随机数以免扰动其余石组。
    groups=((976,1845,1),(980,1851,0),(1008,1847,1),(1005,1853,0),
            (948,1881,2),(1034,1880,1),(946,1902,1),(980,1896,2),
            (1013,1902,1),(1034,1898,1),(1039,1904,0),(1030,1909,0),
            (1016,1912,1),(1002,1911,1),(983,1909,2),(966,1909,1))
    stones=Random(2416)
    for a,c,k in groups:
        s=stones.choice((-1,1))
        for i,j,r,h in ((0,-1,k+1,66+k),(-s*(k+1),1,1,66),(s*(k+2),0,k,66)):
            for dx in range(-r,r+1):
                for dz in range(-r,r+1):
                    d=dx*dx+2*dz*dz
                    if d>r*r+1:continue
                    u,v=a+i+dx,c+j+dz
                    top=max(65,h-d//2+stones.choice((-1,0,0,0,1)))
                    mat=stones.choice(("stone","mossy_cobblestone","andesite"))
                    if (a,c) in ((1008,1847),(1005,1853),(948,1881),(980,1896),(1034,1880)):continue
                    for y in range(62,top+1):
                        if y<=63 or b.get(u,y,v) in (None,"water"):
                            b.set(u,y,v,mat)
    _fish_stone_water(b)
    # 两池东沙西石。鱼群由 Java 活体表示，水中不放羊毛、彩陶或半砖鱼背。
    # 资料1图100、101。沙砾少量漫过石边，水中实体另置。
    for v in range(z-46,z+45):
        n=(v//4+v//7)%4
        for u in range(x+8-n,x+10):
            if b.get(u,62,v) not in (EDGE,"sand") or b.get(u,63,v)!="water":continue
            if u==x+8-n and (u*3+v)%5<2:
                b.set(u,62,v,"gravel")
            elif u<x+8:
                b.set(u,62,v,"sand")


def _fish_pool_edge(b):
    """池外浅色栏与桥上朱栏分开。东西横桥及北颈开口不收窄。"""
    # 绢本、水粉本和发掘简述。沿原望柱间距补两横，样024-2不记具体榫接。
    # 旧步线贴岸的三跨将栏线收在池侧，端托挑半层。仅此处出挑为行走折衷。
    def bank(x,z,dx,dz,a,c):
        for u in range(a+1,c):
            p,q=x+u*dx,z+u*dz
            if b.get(p,69,q) in (None,"air"):
                b.set(p,69,q,"birch_fence")

    for x in (933,1051):
        bank(x,0,0,1,1832,1859)
        bank(x,0,0,1,1863,1926)
    bank(0,1832,1,0,933,986)
    bank(0,1832,1,0,998,1051)
    b.set(992,69,1926,"quartz_pillar")
    bank(0,1926,1,0,933,1051)
    for x,z,dx,dz in ((933,1917,1,0),(1051,1911,-1,0),(938,1926,0,-1)):
        for a in range(7):
            u,v=x+a*abs(dz),z+a*abs(dx)
            if a in (0,6):
                b.set(u+dx,68,v+dz,"quartz_slab[type=top]")
            else:
                b.set(u,69,v,"air")
            b.set(u+dx,69,v+dz,"birch_fence")
    # 西桥上岸在山石之东转向双佳斋，窄路止于现有斋北铺地。
    b.fill(928,68,1860,931,68,1862,EDGE)
    b.fill(929,68,1863,930,68,1901,PATH)
    b.fill(931,68,1863,931,68,1864,EDGE)
    b.fill(928,68,1900,928,68,1901,PATH)


def _fish_corner_return(b):
    """样024-2、024-4。双佳斋东南三间尽头，短格靠墙，南脸内收。"""
    # 小格与东侧粉墙共壁。以三间东山为西壁，南向收一檩，单披与开扇推排。
    b.fill(939,69,1935,940,69,1938,EDGE)
    b.set(939,69,1939,EDGE)
    b.set(939,69,1940,"stone_brick_stairs[facing=north]")
    b.fill(940,71,1938,940,72,1938,"stripped_spruce_log")
    b.set(940,70,1938,STONE)
    b.fill(938,73,1938,940,73,1938,"dark_oak_log[axis=x]")
    b.fill(939,73,1935,940,73,1937,"spruce_planks")
    b.fill(939,74,1935,940,74,1937,TILE)
    b.fill(939,74,1938,940,74,1939,"deepslate_tile_slab")
    b.set(940,74,1934,TILE)
    b.fill(940,75,1934,940,75,1935,"deepslate_tile_slab")
    b.fill(940,70,1937,940,72,1937,"spruce_trapdoor[open=true,facing=west]")
    # 三间房南阶循小院西门、北角门绕过红线。不在红墙中段另穿口。
    b.fill(930,68,1942,939,68,1943,PATH)
    b.fill(938,68,1940,939,68,1941,PATH)
    b.fill(930,68,1944,932,68,1951,PATH)
    b.fill(930,68,1930,932,68,1932,PATH)
    b.fill(930,68,1928,931,68,1929,PATH)
    b.fill(932,68,1930,943,68,1931,PATH)
    b.fill(943,68,1930,945,68,1940,PATH)
    for x in (942,946):
        b.set(x,69,1950,STONE)
        b.set(x,72,1950,"stripped_spruce_log")
    b.fill(943,68,1950,945,68,1950,EDGE)
    b.fill(942,73,1950,946,73,1950,"dark_oak_log[axis=x]")
    b.fill(942,74,1950,945,74,1950,TILE)
    b.fill(942,75,1950,945,75,1950,"deepslate_tile_slab")
    for c in (1949,1951):
        b.fill(942,74,c,945,74,c,"deepslate_tile_slab")
        for x in (942,945):
            b.set(x,73,c,"dark_oak_log[axis=z]")


def _fish(b):
    # 坦坦荡荡。样式雷 024-4 的大池，北半工字形池台、廊桥，西北方亭。
    _land(b,(293,746),(334,779.5))
    x,z = P(312,758)
    b.water(x-58,z-47,x+58,z+45)
    for i in (-1,1):
        b.fill(x+59*i,61,z-48,x+60*i,68,z+46,STONE)
        b.fill(x-60,61,z+(-48 if i<0 else 46),x+60,68,z+(-48 if i<0 else 46),EDGE)
    b.fill(x-57,61,z-46,x+57,61,z+44,"smooth_stone")
    b.fill(x+8,61,z-46,x+57,61,z+44,"sandstone")
    _fish_pool(b,x,z)
    _fish_front(b)
    _fish_east(b)
    _fish_west(b)
    _fish_pool_edge(b)
    _fish_corner_return(b)
    _walk(b,(300,779),(296.75,779),(296.75,776.25),(300,776.25),(300,773.25),
          (304,773.25),(304,770),(312,770),(312,772))
    _view(b,"坦坦荡荡",312,770.5)


def _shaoge(b,x,z):
    """样 023-3。重檐大亭内一周跑马廊，中虚，两层共用方形内井。"""
    b.fill(x-21,69,z-21,x+21,70,z+21,EDGE)
    b.fill(x-20,70,z-20,x+20,70,z+20,WOOD)
    for s in (-1,1):
        b.fill(x-4,69,z+s*22,x+4,69,z+s*23,EDGE)
        b.fill(x+s*22,69,z-3,x+s*22,69,z+3,STONE)
    # 下檐五间，前后明间两侧各留两片折扇。上层窗线缩进半间。
    for side in (-1,1):
        for along in (True,False):
            def pt(j,r):
                return (x+j,z+side*r) if along else (x+side*r,z+j)
            for i in range(-20,21):
                a,c=pt(i,20)
                b.fill(a,77,c,a,78,c,TEAL)
                if i%8==4:
                    # 样023-1 表九，韶景轩特记绿柱。只改下檐外柱，内柱与上层不随推。
                    b.fill(a,71,c,a,76,c,"stripped_warped_stem")
                    b.set(a,71,c,EDGE)
                elif along and abs(i)<4:
                    if abs(i)>=2:
                        b.fill(a,71,c,a,72,c,BEAM)
                        b.fill(a,73,c,a,76,c,RAIL if abs(i)==3 else PAPER)
                else:
                    # 样023-3：明间门外十八间双间框支摘窗，窗下灰砖槛墙参照绢本。
                    # 两道间框约在三分处。支起与否无定，取合扇时。
                    b.set(a,71,c,"stone_bricks")
                    b.set(a,72,c,BEAM)
                    if i%8 in (1,7):
                        b.fill(a,73,c,a,76,c,POST)
                    else:
                        b.fill(a,73,c,a,75,c,PAPER)
                        b.set(a,76,c,"dark_oak_fence")
            for i in range(-16,17):
                a,c=pt(i,16)
                b.fill(a,79,c,a,81,c,BEAM)
                b.fill(a,82,c,a,84,c,POST if i%4==0 else PAPER)
                b.set(a,85,c,TEAL)
                # 间隔设圆光窗，上下两角收在紫檀色窗框中。
                if abs(i) in (7,8,9):
                    for k in range(-1,2):
                        b.set(a,83+k,c,"light_blue_stained_glass_pane"
                              if abs(abs(i)-8)+abs(k)<2 else BEAM)
                for d in range(9,17):
                    u,v=pt(i,d)
                    b.set(u,78,v,WOOD)
                u,v=pt(i,9)
                if abs(i)<=9:
                    b.set(u,79,v,RAIL)
                # 廊后半间，两侧飞罩悬楣，四明间作床。西北次间留给楼梯。
                u,v=pt(i,12)
                if abs(i)<13:
                    b.set(u,84,v,BEAM)
                    if i in (-12,-4,4,12):
                        b.fill(u,79,v,u,85,v,POST)
                    elif abs(i) in (3,5,11):
                        b.fill(u,82,v,u,83,v,"dark_oak_fence")
                    elif abs(i) in (2,6,10):
                        b.set(u,83,v,GOLD)
                if abs(i)<=3:
                    for d in (14,15):
                        u,v=pt(i,d)
                        b.set(u,79,v,BEAM)
                        b.set(u,80,v,"spruce_slab" if abs(i)==3 else
                              ("cyan_carpet" if along else "red_carpet"))
            for i in (-12,-4,4,12):
                u,v=pt(i,12)
                b.fill(u,71,v,u,77,v,POST)
                b.set(u,71,v,EDGE)
                a,c=pt(i,20)
                b.fill(a,77,c,u,77,v,BEAM)
            # 井边承上檐，转角金柱通到上枋。
            for q in (-9,9):
                a,c=pt(q,9)
                b.fill(a,71,c,a,85,c,POST)
    # 腰檐与攒尖屋面分开作，内井不设楼板。斜脊下用足砖托住半砖。
    for i in range(-23,24):
        for j in range(-23,24):
            r=max(abs(i),abs(j))
            corner=min(abs(i),abs(j))
            a,c=x+i,z+j
            if r>=17:
                y=78+(23-r)//2+int(corner>=21)
                b.fill(a,y-1,c,a,y,c,TILE)
                if r==corner:
                    b.set(a,y+1,c,"polished_deepslate_slab")
            if r<=18:
                k=18-r
                h=round(.54*k+.049*k*k)+int(corner>=16)
                y=86+h//2
                b.fill(a,y-1,c,a,y,c,TILE)
                if h%2 or r==corner:
                    b.set(a,y+1,c,"polished_deepslate_slab" if r==corner else "deepslate_tile_slab")
                if r in (9,12,16):
                    b.fill(a,85,c,a,y-1,c,BEAM)
    b.fill(x,99,z,x,100,z,"polished_deepslate")
    b.set(x,101,z,"gold_block")
    # 西面北次间，两跑回转共升八格。两股之间不另塞扶手。
    for i in range(8):
        a=x-15+(i>=4)
        c=z-5-(i if i<4 else 7-i)
        b.fill(a,72+i,c,a,74+i,c,"air")
        b.set(a,71+i,c,"spruce_stairs[facing="+("north" if i<4 else "south")+"]")
        if i:
            b.set(a,70+i,c,"dark_oak_stairs[half=top,facing="+("south" if i<4 else "north")+"]")
    b.fill(x-15,74,z-9,x-14,74,z-9,WOOD)
    b.fill(x-15,75,z-9,x-14,78,z-9,"air")
    b.fill(x-13,79,z-9,x-13,79,z-5,RAIL)
    b.fill(x-15,79,z-10,x-13,79,z-10,RAIL)
    # 其余三面由内柱托廊心，二层四边开敞。
    for i in (-1,1):
        _study(b,x+i*6,71,z,3)
        for j in (-1,1):
            _lamp(b,x+i*11,71,z+j*9,5)
    # 023-1 表九廊深四尺，023-3支摘窗外尚有一圈。在窗线外两格补檐柱，窗线与匾位仍旧。
    for side in (-1,1):
        for along in (True,False):
            def pt(j,r):
                return (x+j,z+side*r) if along else (x+side*r,z+j)
            for i in range(-22,23):
                a,c=pt(i,22)
                b.fill(a,69,c,a,70,c,EDGE)
                # 南面明间额枋贴梁底抬高一格，避免从阶前遮住题字。
                h=77 if side==1 and along and abs(i)<4 else 76
                b.set(a,h,c,TEAL)
                if abs(i) in (4,12,20):
                    b.set(a,71,c,EDGE)
                    b.fill(a,72,c,a,75,c,"stripped_warped_stem")
                    u,v=pt(i,20)
                    b.fill(a,76,c,u,76,v,BEAM)
    for a,s in ((x-23,"east"),(x+23,"west")):
        b.fill(a,70,z+16,a,70,z+17,"stone_brick_stairs[facing="+s+"]")
    b.fill(x+23,70,z-15,x+23,70,z-14,"stone_brick_stairs[facing=west]")
    for i in (-8,8):
        b.set(x+i,75,z+22,"lantern[hanging=true]")
    _tablet(b,x,76,z+20,"韶景軒")


def _autumn_court(b,x,z):
    """张若霭《画高宗御笔秋花诗》轴以花为主，取其石缘、花丛的高低与收放。"""
    rng=Random(1746)
    # 北部两团红白相间，南面低花浅色；右下再起一丛。画幅比例夸张，不能据此量畦。
    low=("azure_bluet","oxeye_daisy","white_tulip","pink_tulip","dandelion")
    warm=("poppy","red_tulip","orange_tulip","allium")
    beds=((-1,25,41,4,18,1),(1,25,41,4,18,4),(1,47,54,6,18,3))
    for side,j0,j1,inner,outer,phase in beds:
        outline=set()
        for j in range(j0,j1+1):
            t=(j-j0)/(j1-j0)
            lip=round(2*sin(t*7+phase)+3*abs(2*t-1)**3)
            if j0>41:lip+=round((1-t)*5)
            a=max(4,inner+lip)
            c=min(19,outer-round(1.6*cos(t*8+phase)+2*abs(2*t-1)**2))
            for i in range(a,c+1):outline.add((i,j))
        for i,j in sorted(outline):
            a,c=x+i*side,z+j
            if (side<0 and (i-15)**2+(j-30)**2<5) or (side>0 and (i-16)**2+(j-34)**2<5):continue
            edge=any((i+di,j+dj) not in outline for di,dj in ((0,-1),(0,1),(1,0),(-1,0)))
            if edge:
                b.set(a,68,c,rng.choice(("tuff","andesite","cobblestone")))
                if rng.random()<.78:
                    b.set(a,69,c,rng.choice(("andesite_slab","cobblestone_slab","stone_slab","andesite")))
                continue
            b.set(a,68,c,"grass_block")
            if rng.random()<.12:continue
            group=min((i-k)**2+(j-h)**2 for k,h in ((8,30),(14,28),(13,34),(14,52)))
            if group<10 and rng.random()<.56:
                plant="rose_bush" if (i<11)==(side<0) else "peony"
                b.set(a,69,c,plant+"[half=lower]")
                b.set(a,70,c,plant+"[half=upper]")
            else:
                b.set(a,69,c,rng.choice(low if (j>=36 and group>9) or (i+j)//4%2 else warm))
    # 秋花诗轴两段北畦在横路前有低石脚，石块叠向花根，正对南来的路不封口。
    # 取石脚收放，不按画中夸大的株高、畦宽放样。南边低花从东侧转回，不围闭西南角。
    for i,j,s in ((-13,41,5),(-10,40,3),(6,40,3),(9,41,5),(14,41,2),(15,47,3),(12,48,2)):
        for k in range(s):
            u,v=x+i+k,z+j
            if b.get(u,69,v) not in (None,"air","stone_slab","andesite_slab",
                                      "cobblestone_slab","andesite"):
                continue
            b.set(u,68,v,"tuff" if k%2 else "andesite")
            b.set(u,69,v,"andesite" if k==1 else "andesite_slab")
            lip=v+(1 if j<45 else -1)
            if k in (0,1) and not b.get(u,69,lip):
                b.set(u,68,lip,"cobblestone")
                b.set(u,69,lip,"cobblestone_slab")
    b.fill(x-21,68,z+43,x+21,68,z+45,PATH)
    for k in (-3,3):
        b.fill(x+k,68,z+25,x+k,68,z+42,EDGE)
        b.fill(x+k,68,z+46,x+k,68,z+53,EDGE)


def _red_felt_bench(b,x,z,sign,r=2):
    """样023-6所述南北对床，红白毡。z 是靠窗的第一排，sign 指向室内。"""
    b.fill(x-r,70,z,x+r,70,z+sign,WOOD)
    b.fill(x-r,71,z,x+r,71,z+sign,"white_carpet")
    b.fill(x-r+1,71,z+sign,x+r-1,71,z+sign,"red_carpet")
    b.fill(x-r+1,70,z+sign*2,x+r-1,70,z+sign*2,"spruce_slab")


def _jingtong(b):
    """样023-1静通斋朱线，023-2贴改，023-6对床。廊取北侧，门帘卷起供游览。"""
    _rugu_row(b,948,2040,(-10,-3,3,10),5,(0,),(0,),red=True,rear=2)
    # 北面保留出桥折入的明间。对床随室心南移，南次窗直落南檐，廊内不设床。
    for s in (-1,1):
        u=948+s*3
        b.fill(u,70,2038,u,75,2044,BEAM)
        b.fill(u,70,2040,u,73,2042,"air")
        for v in (2038,2044):
            b.fill(u,72,v,u,73,v,PAPER)
            b.set(u,74,v,"spruce_fence")
        for v in (2039,2043):
            b.fill(u,71,v,u,73,v,"yellow_terracotta")
        b.fill(u,73,2040,u,73,2042,"birch_trapdoor[half=top]")
        _red_felt_bench(b,948+s*6,2038,1)
        _red_felt_bench(b,948+s*6,2044,-1)
    # 西间北床连暖阁。靠山一板，床前两根细框，透光的横披下不堵住床沿。
    b.fill(939,70,2038,939,74,2040,BEAM)
    b.fill(939,75,2038,944,75,2040,WOOD)
    b.fill(939,74,2040,944,74,2040,BEAM)
    for u in (940,944):
        b.fill(u,70,2040,u,73,2040,"stripped_spruce_log")
        b.fill(u,74,2038,u,74,2039,BEAM)
    b.fill(941,73,2040,943,73,2040,"spruce_fence")
    b.fill(946,73,2045,950,73,2045,"bamboo_trapdoor[open=true,facing=north]")
    _tablet(b,948,75,2045,"靜通齋")
    # 西厢三间，实背通炕。青毛毡不挪用到竹香斋的另一座西厢。
    hall(b,928,69,2050,17,7,bays=3,style="service",base=1,h=6,
         facing="e",roof="juan",overhang=1,interior=False)
    b.fill(925,70,2043,925,70,2057,STONE)
    b.fill(925,71,2043,925,74,2057,"white_terracotta")
    b.fill(923,69,2048,923,69,2052,"air")
    b.fill(926,70,2043,927,70,2057,"polished_andesite")
    b.fill(926,71,2043,927,71,2057,"cyan_carpet")
    for v in (2043,2047,2053,2057):
        b.set(927,70,v,STONE)
    # 扇芯借早期刻图表现，非照录厢内纹样。门扇收在两侧，炕沿到门内留三格。
    for v in (2048,2052):
        b.fill(931,70,v,931,71,v,BEAM)
        b.set(931,72,v,"spruce_fence")
    for v in (2043,2054):
        b.fill(931,71,v,931,72,v+3,PAPER)
        b.fill(931,70,v,931,70,v+3,"stripped_spruce_wood")
        for j in (v,v+3):
            b.fill(931,71,j,931,72,j,"stripped_spruce_log")
            b.set(931,73,j,BEAM)
    b.fill(928,69,2043,930,69,2057,WOOD)
    for v in (2047,2053):
        b.fill(925,74,v,931,74,v,"dark_oak_log[axis=x]")
    b.fill(928,74,2042,928,74,2058,"dark_oak_log[axis=z]")
    _lamp(b,928,70,2050,4)


def _rugu_chuihua(b):
    """表九门一间，柱中约六格、四格，柱高九尺。保留南侧露天甬道。"""
    from timber import _Frame,_hall
    # 图111门框多在墙北，门心向北偏一格，外挑仍朝转角房。
    _hall(_Frame(b,948,2129,"s"),69,7,5,1,1,"xie","gray","garden",1,8,2,False,True)
    # 南出挑梁，垂莲柱悬在门前。门扇、雀替与木色按构造补意，垂饰不压门心。
    b.fill(945,76,2132,951,76,2132,"dark_oak_log[axis=x]")
    b.fill(946,75,2132,950,75,2132,TEAL)
    for i in (-1,1):
        u=948+3*i
        face="east" if i<0 else "west"
        b.fill(u,76,2130,u,76,2133,"dark_oak_log[axis=z]")
        b.fill(u,74,2132,u,75,2132,POST)
        b.set(u,73,2132,GOLD)
        b.set(u,72,2132,"cut_sandstone_slab[type=top]")
        b.set(u-i,74,2132,"warped_stairs[half=top,facing="+face+"]")
        b.fill(u-i,70,2128,u-i,74,2129,"mangrove_planks")
        for h in (70,74):
            b.fill(u-i,h,2128,u-i,h,2129,BEAM)
        # 图109、111，门线靠南，紧贴院墙北皮。开扇从此处向内折。
        # 抱框上承横枋，门背两道实带与门框咬接。门钉、扇数不据小格添设。
        b.fill(u-i,70,2130,u-i,74,2130,"stripped_dark_oak_log")
        b.set(u-i,75,2132,GOLD)
        _lamp(b,u-i,70,2131,4)
    b.fill(947,69,2126,949,69,2132,PATH)
    # 柱中六乘四，柱脚至梁底六格。枋下五格，门下石与甬路齐平。
    b.fill(946,76,2130,950,76,2130,"dark_oak_log[axis=x]")
    b.fill(946,75,2130,950,75,2130,"stripped_spruce_log[axis=x]")
    b.fill(947,69,2130,949,69,2130,EDGE)


def _rugu_west(b):
    """卷1 第206至211页，静通斋、竹香斋及其前殿，取样023-2贴改层。"""
    # 南北桥从 X952 收在 Z2028，留出桥后折向院门的实地。
    x,z=948,2040
    # 木桥止于 Z2028。南岸接足栏内五格，随后收三格折西。
    b.fill(950,68,2029,954,68,2031,PATH)
    b.fill(947,68,2031,953,68,2033,PATH)
    b.fill(947,68,2034,949,68,2036,PATH)
    _jingtong(b)
    _walk(b,(296.75,800.5),(301,800.5),(301,804))
    _walk(b,(301,799.5),(301,800.5))
    # 竹香斋，正身十六尺，前后各四尺廊。两次间和西里间均留南北窗下对床。
    z=2072
    axes=(-17,-10,-4,4,10,17)
    for cz,d in ((z,8),(2112,7)):
        hall(b,x,69,cz,35,2*d+1,bays=5,style="study",roof="juan",
             base=1,h=7,overhang=1,interior=False)
        for s in (-1,1):
            # 前廊三格、后廊两格，以半格误差调和总进深。
            line=cz+s*(d-3 if s==1 else d-2)
            _measured_front(b,x,70,cz+s*d,axes,7,line)
            for k in (4,10):
                q=x+s*k
                b.fill(q,70,cz-d+3,q,74,cz+d-4,BEAM)
                if q==x-10:
                    # 样023-6两西里间的方窗一拆一添。底图后排居中有方框，前排门弧靠北。
                    if cz==z:
                        b.fill(q,70,cz-1,q,73,cz+1,"air")
                        # 北床东头只留洞口，不拟烫样造型。
                        b.fill(q,72,cz-5,q,73,cz-4,"air")
                    else:
                        b.fill(q,70,cz+2,q,73,cz+3,"air")
                        b.fill(q,72,cz-1,q,73,cz,PAPER)
                else:
                    b.fill(q,70,cz-1,q,73,cz+1,"air")
                    for j in (-3,3):
                        b.fill(q,72,cz+j,q,73,cz+j,PAPER)
    for d in (-13,-7,7):
        _red_felt_bench(b,x+d,z-5,1)
        _red_felt_bench(b,x+d,z+4,-1)
    # 竹香斋西里间南床比北床窄三寸。取木帮厚3/16格近似0.192格，床前踏脚随移。
    b.fill(x-15,70,z-3,x-11,70,z-3,"spruce_trapdoor[open=true,facing=south]")
    b.fill(x-14,70,z-2,x-12,70,z-2,"spruce_slab")
    # 前殿后门移至明间，西里间方窗随内隔断，不另改北檐。糙木床深二尺七八寸约两格。
    zf=2112
    _red_felt_bench(b,x-7,zf-4,1)
    _red_felt_bench(b,x-13,zf-4,1)
    b.fill(x+11,70,zf-4,x+16,70,zf-3,"stripped_oak_wood")
    b.fill(x+15,70,zf-3,x+16,70,zf+1,"stripped_oak_wood")
    _tablet(b,x,75,z+8,"竹香齋")
    # 补丁字甬路、西厢及南院垂花门。样中门前平台房已拆。
    _walk(b,(301,808),(301,821),r=1)
    _walk(b,(296,811),(305,811),r=1)
    hall(b,928,69,2092,17,7,bays=3,style="service",facing="e",
         roof="juan",h=6,overhang=1,base=1,interior=False)
    _rugu_chuihua(b)


def _rugu_library(b):
    """绢本第十一景的千签万轴。藏书用途明确，书架和展卷案按五间正殿的余地补配。"""
    x,z=_hall(b,312,816,37,15,5,"study","juan",base=2,inside=False)
    _measured_front(b,x,71,z+7,(-18,-11,-4,4,11,18),8,z+4)
    for s in (-1,1):
        # 靠山的架藏与低矮函匣，两头设木框，窗前留光。
        q=x+s*15
        for j in (-4,0,3):
            b.fill(q,71,z+j,q,75,z+j,BEAM)
        b.fill(q,75,z-4,q,75,z+3,BEAM)
        for j in (-3,-2,-1,1,2):
            b.fill(q,71,z+j,q,74,z+j,"bookshelf" if j<0 else "spruce_planks")
            if j>0:
                for h in (72,74):
                    b.set(q,h,z+j,"barrel[facing="+("west" if s>0 else "east")+"]")
            b.set(q,73,z+j,BEAM)
        _partition(b,x+10*s,71,z-1,3,h=6)
    # 东次间一张长案。一卷横置，白纸、轴头、砚台为方块近似。
    b.fill(x+4,71,z-2,x+8,71,z,"dark_oak_slab[type=top]")
    b.fill(x+5,72,z-1,x+7,72,z,"white_carpet")
    for i in (4,8):
        b.fill(x+i,71,z-2,x+i,71,z,"dark_oak_stairs[half=top,facing="+("west" if i==4 else "east")+"]")
        b.fill(x+i,72,z-1,x+i,72,z,"spruce_trapdoor[half=bottom]")
    b.set(x+7,72,z-2,"black_carpet")
    b.set(x-6,71,z,"lectern[facing=south]")


def _rugu_row(b,x,z,axes,d,doors,back=(),face="s",por=0,red=False,rear=0):
    """样023-1按柱线取整的横屋和侧屋。平面不能定内檐的房列只立槛墙与门窗。"""
    from timber import _Frame,_roof
    t=_Frame(b,x,z,face)
    a=axes[-1]
    post=POST if red else "stripped_warped_stem"
    edge="stripped_spruce_wood"
    t.f(-a-1,69,-d-1,a+1,69,d+1,EDGE)
    t.f(-a,69,-d,a,69,d,WOOD)
    if por:t.f(-a,69,d-por+1,a,69,d,PATH)
    if rear:t.f(-a,69,-d,a,69,-d+rear-1,PATH)
    for end in (-a,a):
        t.f(end,70,-d+rear,end,70,d-por,STONE)
        t.f(end,71,-d+rear,end,75,d-por,"white_terracotta")
    for v,opened,s in ((-d+rear,back,-1),(d-por,doors,1)):
        t.f(-a,75,v,a,75,v,BEAM)
        t.f(-a,76,v,a,76,v,TEAL)
        for l,r in zip(axes,axes[1:]):
            m=(l+r)//2
            if m in opened:
                # 纸心门退在两边，实裙板带青边。
                for edge_u in range(l+1,r):
                    if abs(edge_u-m)<2:continue
                    t.s(edge_u,70,v,"warped_planks")
                    t.s(edge_u,71,v,edge)
                    t.f(edge_u,72,v,edge_u,73,v,"dark_oak_fence")
                t.f(l+1,74,v,r-1,74,v,"spruce_fence")
                t.f(m-1,69,s*(d+2),m+1,69,s*(d+2),t.stairs("stone_brick",2 if s>0 else 0))
            else:
                t.f(l+1,70,v,r-1,70,v,STONE)
                t.f(l+1,71,v,r-1,71,v,edge)
                t.f(l+1,72,v,r-1,73,v,PAPER)
                t.f(l+1,74,v,r-1,74,v,"spruce_fence")
                t.f(m,72,v,m,73,v,"dark_oak_fence")
    for v in (-d,d):
        t.f(-a,75,v,a,75,v,TEAL)
        t.f(-a,76,v,a,76,v,t.beam("dark_oak_log"))
    for u in axes:
        for v in (-d,-d+rear,d-por,d):
            t.s(u,70,v,EDGE)
            t.f(u,71,v,u,75,v,post)
        t.f(u,76,-d,u,76,d,t.beam("spruce_log",1))
        if abs(u)<a:t.s(u,75,d+1,t.stairs("warped",2,True))
    _roof(t,77,2*a+1,2*d+1,1,"juan","gray","study",axes)
    # 灯位只为夜游，避开折扇与中间穿行处。
    for u in (0,) if a<9 else (-a+3,a-3):
        a0,z0=t.pt(u,1 if rear and not por else 0)
        _lamp(b,a0,70,z0,4)


def _rugu_lane(b):
    """样023-1、023-2底图。竹香斋西厢背后另有一列，与静通斋新厢隔院。"""
    from timber import _Frame,_roof
    # 外列比内列起头晚约一间。正面向东，两道横隔留内口。厚墙、门扇和卷棚为推配。
    b.fill(915,69,2088,920,69,2103,EDGE)
    b.fill(916,69,2089,919,69,2102,WOOD)
    b.fill(915,70,2088,915,70,2103,STONE)
    b.fill(915,71,2088,915,73,2103,"white_terracotta")
    for v in (2088,2093,2098,2103):
        end=v in (2088,2103)
        stop=919 if end else 917
        b.fill(916,70,v,stop,70,v,STONE if end else WOOD)
        b.fill(916,71,v,stop,73,v,"white_terracotta" if end else "birch_planks")
        b.set(920,70,v,EDGE)
        b.fill(920,71,v,920,73,v,"stripped_spruce_log")
        b.fill(915,74,v,920,74,v,"dark_oak_log[axis=x]")
        if not end:
            b.fill(918,73,v,919,73,v,BEAM)
            b.fill(917,70,v,917,73,v,"stripped_spruce_log")
    for u in (915,920):
        b.fill(u,74,2088,u,74,2103,"dark_oak_log[axis=z]")
    for v in (2089,2099):
        b.fill(920,70,v,920,70,v+3,STONE)
        b.fill(920,71,v,920,71,v+3,"stripped_spruce_wood")
        b.fill(920,72,v,920,73,v+3,PAPER)
        b.fill(920,72,v+1,920,73,v+1,"spruce_fence")
    for v in (2094,2097):
        b.fill(920,70,v,920,72,v,"stripped_spruce_log")
        b.fill(919,70,v,919,72,v,"spruce_trapdoor[open=true,facing=east]")
    b.fill(920,73,2094,920,73,2097,BEAM)
    b.fill(921,69,2095,921,69,2096,"stone_brick_stairs[facing=west]")
    _roof(_Frame(b,917,2096,"e"),75,16,6,1,"juan","gray","service",(-7,-2,3,8))
    b.fill(917,74,2089,917,74,2102,"spruce_log[axis=z]")
    for v in (2091,2100):
        b.set(917,73,v,"lantern[hanging=true]")
    # 北小格只围出三边，东壁短框留口。用途、上盖均待考。
    for x,z,X,Z in ((920,2074,920,2084),(916,2084,919,2084),(916,2085,916,2087),
                    (919,2087,919,2087),(930,2074,930,2083)):
        b.fill(x,69,z,X,69,Z,STONE)
        b.fill(x,70,z,X,72,Z,"white_terracotta")
        b.fill(x,73,z,X,73,Z,TILE)
        b.fill(x,74,z,X,74,Z,"deepslate_tile_slab")
    b.fill(919,73,2085,919,73,2086,BEAM)
    b.fill(919,74,2085,919,74,2086,"deepslate_tile_slab")
    # 南端墙线有短口，留出通往西桥的巷口。不开竹香斋厢房已砌严的背门。
    b.fill(924,69,2101,924,69,2103,STONE)
    b.fill(924,70,2101,924,72,2103,"white_terracotta")
    b.fill(924,73,2101,924,73,2103,TILE)
    b.fill(924,74,2101,924,74,2103,"deepslate_tile_slab")
    b.set(925,69,2101,STONE)
    b.fill(925,70,2101,925,72,2101,"white_terracotta")
    b.set(925,73,2101,TILE)
    b.set(925,74,2101,"deepslate_tile_slab")


def _rugu_outer_pair(b):
    """样023-1及023-2贴、底两层。西外排南端另有两格，隔巷正对内排背面。"""
    from timber import _Frame,_roof
    # 两间比北面三间窄，西山脚收进至现有干地边。外沿不伸到桥栏，不做门前标拆的平台。
    b.fill(915,69,2112,919,69,2120,STONE)
    b.fill(916,69,2113,918,69,2119,WOOD)
    b.fill(915,70,2112,915,73,2120,"white_terracotta")
    b.fill(915,70,2112,915,70,2120,STONE)
    for z in (2112,2116,2120):
        if z!=2116:
            b.fill(916,70,z,918,70,z,STONE)
            b.fill(916,71,z,918,73,z,"white_terracotta")
        else:
            b.fill(916,70,z,916,73,z,"stripped_spruce_log")
            b.fill(917,73,z,918,73,z,BEAM)
        b.set(919,70,z,EDGE)
        b.fill(919,71,z,919,73,z,"stripped_spruce_log")
        b.fill(915,74,z,919,74,z,"dark_oak_log[axis=x]")
        b.set(920,73,z,"dark_oak_stairs[facing=west,half=top]")
    # 灰瓦小卷棚、开扇及间内通口推拟，不题房名。各间朝巷，外侧小窗收在角柱边。
    for z in (2113,2119):
        b.set(919,70,z,STONE)
        b.set(919,71,z,"stripped_spruce_wood")
        b.fill(919,72,z,919,73,z,PAPER)
        b.set(917,73,z,"lantern[hanging=true]")
    for z in (2114,2117):
        b.fill(919,73,z,919,73,z+1,BEAM)
        b.fill(919,70,z,919,72,z,"spruce_trapdoor[open=true,facing=north]")
    for x in (915,917,919):
        b.fill(x,74,2112,x,74,2120,"spruce_log[axis=z]" if x==917 else "dark_oak_log[axis=z]")
    _roof(_Frame(b,917,2116,"e"),75,9,5,1,"juan","gray","service",(-4,0,4))
    # 旧桥端柱在920,2110。阔两格的台沿错一格登阶，通南面岸路。内列东侧亦在原台明落一级。
    b.fill(920,69,2111,920,69,2121,EDGE)
    b.fill(920,69,2113,920,69,2119,PATH)
    for x in (921,929):
        b.set(x,69,2110,"stone_brick_stairs[facing=south]")
    b.set(920,69,2122,"stone_brick_stairs[facing=north]")
    b.fill(924,68,2107,929,68,2109,PATH)
    b.fill(919,68,2123,920,68,2127,PATH)
    # 外排南山至卡墙的横线中有短口。沿用旧角柱与墙端，横枋下净留三格，不压北巷旧路。
    b.fill(921,73,2103,923,73,2103,"dark_oak_log[axis=x]")
    b.fill(921,74,2103,923,74,2103,TILE)
    b.fill(921,75,2103,923,75,2103,"deepslate_tile_slab")
    for z in (2102,2104):
        b.fill(921,74,z,923,74,z,"deepslate_tile_slab")
        for x in (921,923):
            b.set(x,73,z,"dark_oak_stairs[facing="+("north" if z==2104 else "south")+",half=top]")
    for x,face in ((921,"east"),(923,"west")):
        b.fill(x,69,2103,x,72,2103,"spruce_trapdoor[open=true,facing="+face+"]")


def _rugu_links(b):
    """西院样023-6改样。三间厢房之前的旧游廊、通向大亭的旧曲廊均不并存。"""
    # 卡墙南口向西，东墙向北折回静通斋东山。
    wall(b,928,69,2035,928,2041)
    wall(b,928,69,2035,937,2035)
    wall(b,928,69,2059,928,2064)
    wall(b,928,69,2064,930,2064)
    _tong_gate(b,928,2061,True)
    # 南卡墙的小门瓦沿到厢山为止，山面承檩的横梁必须贯通。
    for v in (2042,2058):
        b.fill(925,74,v,931,74,v,"dark_oak_log[axis=x]")
    b.fill(925,74,2043,925,74,2057,"dark_oak_log[axis=z]")
    wall(b,959,69,2040,966,2040)
    wall(b,966,69,2040,966,2063)
    # 另一个三间西厢在竹香斋院。卷1第210页记后廊砌严，此处只收后门，保留侧窗。
    b.fill(925,70,2090,925,70,2094,STONE)
    b.fill(925,71,2090,925,73,2094,"white_terracotta")
    b.fill(923,69,2090,923,69,2094,"air")
    # 图109、111，竹香斋西山外短列与前殿西侧纵列，外侧临山各间未定。
    _rugu_row(b,925,2070,(-5,0,5),3,(-3,),(-3,))
    _rugu_row(b,925,2118,(-7,-2,2,7),3,(0,),face="e")
    wall(b,922,69,2126,922,2129)
    b.fill(929,69,2117,930,69,2119,EDGE)
    b.fill(930,69,2121,931,69,2121,"stone_brick_stairs[facing=north]")
    b.fill(929,68,2121,931,68,2124,PATH)
    b.fill(930,68,2123,947,68,2125,PATH)
    # 样023-6明间东隔断换两开木板门，取实板。门扇朝东贴靠，板带位置推拟。
    for v in (2110,2113):
        b.fill(952,70,v,953,73,v,BEAM)
        b.fill(952,71,v,953,72,v,"spruce_planks")
    b.fill(952,74,2110,952,74,2113,BEAM)
    for u,v in ((942,2072),(954,2072),(942,2112),(954,2112)):
        _lamp(b,u,70,v,4)
    # 丁字甬路与西向小门分开。门外纵径折向西桥，甬路东端上廊。
    b.fill(920,68,2060,947,68,2062,PATH)
    b.fill(921,68,2063,923,68,2065,PATH)
    b.fill(921,68,2075,923,68,2106,PATH)
    _rugu_lane(b)
    b.fill(931,68,2091,966,68,2093,PATH)
    b.fill(947,68,2123,967,68,2125,PATH)
    b.fill(947,68,2120,949,68,2156,PATH)
    b.fill(922,68,2104,925,68,2105,PATH)
    b.fill(925,68,2102,926,68,2105,PATH)
    b.fill(927,68,2102,948,68,2103,PATH)
    # 西转角房正段五间，外接西端一间，余东西两头各向北一折。
    _rugu_row(b,944,2144,(-21,-14,-6,1,8,15,21),4,(4,),(4,))
    # 图109、111转角房东折比西折短。正房东山旁的小口通露天夹道，末端未见外门。
    _rugu_row(b,927,2136,(-4,4),3,(0,),face="e")
    _rugu_row(b,962,2137,(-3,3),3,(0,),face="w")
    # 由南阶外的空院转东入门，路沿绕过门台东南角，不在标拆处复起平台。
    b.fill(950,68,2134,955,68,2135,PATH)
    b.fill(951,68,2133,957,68,2133,PATH)
    b.fill(953,68,2131,967,68,2133,PATH)
    b.fill(956,68,2134,957,68,2136,PATH)
    b.fill(967,68,2132,967,68,2148,PATH)
    b.fill(965,68,2149,967,68,2149,STONE)
    wall(b,965,69,2149,968,2149)
    for v in (2130,2134):
        b.fill(965,70,v,965,73,v,POST)
        b.set(965,69,v,EDGE)
    b.fill(965,73,2130,965,73,2134,"dark_oak_log[axis=z]")
    b.fill(965,74,2130,965,74,2134,TILE)
    b.fill(965,75,2130,965,75,2134,"deepslate_tile_slab")
    b.fill(964,69,2131,966,69,2133,"air")
    b.fill(958,69,2133,963,69,2133,EDGE)
    # 以南院门分隔前殿和转角房。门前标拆的平台房不复架。
    for a,c in ((922,944),(952,967)):
        wall(b,a,69,2130,c,2130)
    wall(b,922,69,2130,922,2144)


def _rugu_east(b):
    """样023-1的东路。茂育斋三间取两面通行，不从倒题单断匾面朝向。"""
    tri=(-10,-3,3,10)
    five=(-16,-10,-3,3,10,16)
    # 上院接大亭转廊，东首三、二、三连成一翼。中院西侧另有三小间。
    gallery(b,1016,69,2032,1046,2032,width=3)
    gallery(b,1016,69,2068,1041,2068,width=3)
    _rugu_row(b,1045,2046,tri,5,(0,),face="w",por=2)
    _rugu_row(b,1046,2062,(-5,0,5),3,(-3,),face="w")
    _rugu_row(b,1045,2079,tri,4,(0,),face="w")
    _rugu_row(b,1021,2080,(-8,-3,3,8),3,(0,),face="e")
    # 样023-1及023-2，院南三间横屋两道内线。以北廊三、正身九、南廊二落柱。
    _rugu_row(b,1032,2097,tri,7,(0,),(0,),por=2,red=True,rear=3)
    # 两面扇向里收，窗下木槛。保留南北向穿行，不拿倒题作匾。
    for v,d in ((2093,1),(2102,-1)):
        for u in (1030,1034):
            b.fill(u,70,v+d,u,71,v+d,"mangrove_planks")
            b.fill(u,72,v+d,u,74,v+d,"mangrove_fence")
            b.set(u,75,v+d,BEAM)
        for u in (1025,1038):
            b.fill(u,72,v,u,73,v,"stripped_spruce_log")
            b.fill(u-2,71,v,u+2,71,v,"dark_oak_log[axis=x]")
    for u in (1028,1036):
        _lamp(b,u,70,2091,4)
        _lamp(b,u,70,2103,4)
    # 图109北界横廊朝院面中央另有一口。两侧做粉墙，接院西三间和东翼。
    b.fill(1018,70,2069,1040,70,2069,STONE)
    b.fill(1018,71,2069,1040,73,2069,"white_terracotta")
    for u in (1021,1027,1039):
        b.fill(u,70,2069,u,73,2069,"stripped_warped_stem")
    b.fill(1031,70,2069,1033,73,2069,"air")
    for u in (1030,1034):
        b.fill(u,70,2069,u,73,2069,BEAM)
    b.fill(1030,74,2069,1034,74,2069,TEAL)
    # 三间院东边的小折屋和南界。东夹道另列三段，按图断开，不拿九间通屋代替。
    # 东横房与后折交给 _rugu_cross190，跨院退进与外列同位，院墙连续。
    _rugu_row(b,1046,2107,(-4,0,4),3,(-2,2),face="w",por=1)
    for z,axes in ((2077,(-13,-8,-3,3,8,13)),(2107,(-13,-8,-3,3,8,13)),
                   (2129,(-5,0,5))):
        _rugu_row(b,1054,z,axes,2,(0,) if len(axes)>3 else (2,),face="w")
    wall(b,1017,69,2111,1043,2111)
    _tong_gate(b,1032,2111)
    _rugu_row(b,1032,2124,five,6,(0,),(0,),por=2,red=True)
    _rugu_row(b,1033,2145,(-17,-11,-6,0,6,11,17),3,(-3,),(-3,))
    # 甬路在六间横房之前错一柱。两条横路收在院墙内，东夹道另向南下阶。
    b.fill(1031,68,2033,1033,68,2136,PATH)
    b.fill(1029,68,2135,1031,68,2151,PATH)
    b.fill(1029,68,2135,1033,68,2137,PATH)
    b.fill(1018,68,2091,1020,68,2110,PATH)
    b.fill(1017,68,2091,1023,68,2093,PATH)
    b.fill(1016,68,2135,1052,68,2137,PATH)
    for v in (2046,2080,2107):
        b.fill(1025 if v==2080 else 1031,68,v-1,1040,68,v+1,PATH)
    # 两侧台基在东夹道合成一条石沿。横房与夹街之间以单墙为界，西端不切进三间殿山墙。
    b.fill(1050,69,2063,1051,69,2135,EDGE)
    b.set(1051,69,2137,"stone_brick_stairs[facing=north]")
    b.fill(1050,69,2136,1051,69,2136,EDGE)
    b.set(1050,69,2137,"stone_brick_stairs[facing=north]")
    b.fill(1033,68,2113,1049,68,2115,PATH)
    # 北院和横廊各通一侧，台阶在两对廊柱之间。
    for v in (2032,2068):
        for k,s in ((-1,"south"),(1,"north")):
            b.fill(1031,69,v+2*k,1033,69,v+2*k,"stone_brick_stairs[facing="+s+"]")
    _rugu_cross190(b)


def _rugu_cross190(b):
    """样023-1东夹街。短房两格横排，南后折界和北端单墙依线，门位与收檐推拟。"""
    from timber import _Frame, _roof
    post="stripped_warped_stem"
    tile="deepslate_tile_slab"
    # 茂育斋东山外小横房。西山贴原山，不借茂育斋的前廊开房门。
    b.fill(1043,69,2090,1049,69,2102,EDGE)
    b.fill(1043,69,2091,1049,69,2092,PATH)
    b.fill(1043,69,2094,1049,69,2098,WOOD)
    for x in (1043,1049):
        b.fill(x,70,2094,x,70,2098,STONE)
        b.fill(x,71,2094,x,74,2098,"white_terracotta")
    b.fill(1043,70,2098,1049,70,2098,STONE)
    b.fill(1043,71,2098,1049,74,2098,"white_terracotta")
    for z in (2094,2098):
        for x in (1043,1046,1049):
            b.set(x,70,z,EDGE)
            b.fill(x,71,z,x,74,z,post)
        b.fill(1043,74,z,1049,74,z,"dark_oak_log[axis=x]")
    for x in (1043,1046,1049):
        b.fill(x,75,2094,x,75,2098,"spruce_log[axis=z]")
    for z in (2094,2098):
        b.fill(1043,75,z,1049,75,z,TEAL)
    # 北面东间开，西间留槛窗。中间一进不隔死，面内可回身。
    b.fill(1044,70,2094,1045,70,2094,STONE)
    b.fill(1044,71,2094,1045,71,2094,"stripped_spruce_wood")
    b.fill(1044,72,2094,1045,73,2094,PAPER)
    b.fill(1047,73,2094,1048,73,2094,"spruce_fence")
    b.fill(1043,74,2096,1049,74,2096,"dark_oak_log[axis=x]")
    b.set(1045,73,2096,"lantern[hanging=true]")
    _roof(_Frame(b,1046,2096,"s"),76,7,5,1,"juan","gray","service",(-3,0,3))
    # 后部短折接南房北山。保留内侧退角，不从短竖笔另起跨屋。
    def segment(x,z,X,Z):
        b.fill(x,70,z,X,70,Z,STONE)
        b.fill(x,71,z,X,72,Z,"white_terracotta")
        b.fill(x,73,z,X,73,Z,TILE)
        b.fill(x,74,z,X,74,Z,tile)
    # 内院东沿细线越过短房前的空地，隔开两处齐头的退让，街上不能直穿。
    segment(1049,2090,1049,2093)
    # 后折细界带一个内口，东边小框只压成窄格。南段见两格，西边退一带廊。
    segment(1047,2099,1049,2099)
    segment(1049,2100,1049,2102)
    segment(1043,2101,1046,2101)
    segment(1048,2100,1048,2102)
    b.fill(1046,70,2101,1046,72,2101,post)
    b.fill(1048,70,2101,1048,72,2101,post)
    b.set(1047,73,2101,BEAM)
    b.set(1047,74,2101,tile)
    # 南段北首只悬一格出檐，退柱到槛线。接茂育斋南廊，不穿北山。
    b.fill(1043,70,2103,1043,74,2103,"air")
    b.fill(1043,75,2103,1044,75,2103,"spruce_log[axis=x]")
    b.fill(1043,69,2102,1047,69,2102,PATH)
    # 原台明东南角仍为整石，五格阶只落在台下，不能切低旧廊脚。
    b.set(1041,69,2104,PATH)
    b.set(1041,69,2105,EDGE)
    b.fill(1041,69,2106,1041,69,2108,"stone_brick_stairs[facing=east,half=bottom]")
    # 内外两侧各自收阶，内至廊台，外至东岸。
    b.fill(1037,69,2088,1038,69,2088,"stone_brick_stairs[facing=south]")
    b.set(1052,69,2092,"polished_andesite_slab")

    # 再北两间和三间的山线紧贴。堵的是两重山墙中间的误穿格，留东侧纵路。
    b.fill(1043,70,2068,1049,70,2068,STONE)
    b.fill(1043,71,2068,1049,75,2068,"white_terracotta")
    b.fill(1043,76,2068,1049,76,2068,"spruce_log[axis=x]")
    # 夹街北头小框比照东院横廊口，仅收两梆与横枋，不题门名。
    for x in (1049,1052):
        b.set(x,70,2063,EDGE)
        b.fill(x,71,2063,x,73,2063,post)
    b.fill(1049,74,2063,1052,74,2063,"dark_oak_log[axis=x]")
    b.fill(1050,75,2063,1052,75,2063,TILE)
    b.fill(1050,75,2062,1052,75,2062,tile)
    b.set(1051,69,2062,"polished_andesite_slab")
    # 北廊尽头到三间北山只见折线。无隔格处留天井，不增一间房。
    b.fill(1047,69,2031,1050,69,2031,STONE)
    b.fill(1050,69,2032,1050,69,2034,STONE)
    segment(1047,2031,1050,2031)
    segment(1050,2032,1050,2035)
    b.fill(1041,69,2034,1042,69,2034,"polished_andesite_slab")
    # 静通斋东墙南尽处原与竹香斋后柱斜接。补一格转头，保留原斗栱及廊路。
    b.fill(965,70,2063,965,72,2063,"white_terracotta")
    b.set(965,73,2063,TILE)


def _rugu_gate184(b):
    """样023-1、023-2。宫门两端出过庭墙，西路垂花门东夹院有一小框。"""
    cap = "deepslate_tile_slab"
    # 与上段旧门、横房接成折角。西侧沿原横墙，东侧沿五间南台边。
    for a, end, z in ((968,974,2130),(1016,1012,2131)):
        for x in range(min(a,end),max(a,end)+1):
            if b.get(x,69,z)!=EDGE:
                b.set(x,69,z,STONE)
            b.fill(x,70,z,x,72,z,"white_terracotta")
            b.set(x,73,z,TILE)
            b.set(x,74,z,cap)
            for v in (z-1,z+1):
                if b.get(x,73,v) in (None,"air"):
                    b.set(x,73,v,cap)
        # 最末一格落在宫门原台明。后窗随墙端收为小实垛，山墙不凿侧门。
        wall(b,end,69,z+1,end,2148)
        b.set(end,69,2148,EDGE)
        b.fill(end,71,2149,end,73,2149,"white_terracotta")
        b.set(end,74,2149,BEAM)
    # 东横路仍用原三格门口，门叶靠外，给院内通路留净宽。
    _tong_gate(b,1012,2136,True)
    for v in (2134,2138):
        b.fill(1011,69,v,1011,72,v,"air")
        b.fill(1013,69,v,1013,72,v,"mangrove_planks")
        b.set(1013,71,v,BEAM)
    # 横房接宫门处保留短回头。东西夹道都收在后檐前。
    b.fill(1016,70,2149,1016,72,2149,"white_terracotta")
    b.set(1016,73,2149,TILE)
    b.set(1016,74,2149,cap)

    # 原纵墙与门架所在的窄带，确保旧墙脚退为可走的土面，不清侧房与台明。
    for x,first in ((968,2131),(1016,2132)):
        for z in range(first,2151):
            for u in range(x-1,x+2):
                low,high = (69,74) if u==x else (73,73)
                if x==1016 and 2133<=z<=2139:
                    if 2135<=z<=2137 or (u==1015 and z in (2134,2138)):
                        low = 69
                    high = 75 if u==1016 else 74
                for y in range(low,high+1):
                    if b.get(u,y,z) is None:
                        b.set(u,y,z,"air")
    # 东小院南端小框。与说帖的灰棚位置相合，未定额。低屋向西借原夹路，
    # 北南各一山，东背贴内墙。两侧小缝留空，不在宫门或转角房山面开路。
    b.fill(969,69,2142,973,69,2146,STONE)
    b.fill(970,69,2143,972,69,2145,EDGE)
    for z in (2142,2146):
        b.fill(969,70,z,973,72,z,"white_terracotta")
        b.fill(969,73,z,973,73,z,"spruce_log[axis=x]")
        for x in (969,973):
            b.set(x,70,z,EDGE)
            b.fill(x,71,z,x,72,z,"stripped_spruce_log")
        b.set(971,72,z,"dark_oak_fence")
        b.set(971,71,z,BEAM)
    b.fill(973,70,2143,973,72,2145,"spruce_planks")
    b.set(969,70,2145,STONE)
    b.fill(969,71,2145,969,72,2145,"stripped_spruce_log")
    b.fill(969,69,2143,969,69,2144,"stone_brick_stairs[facing=east]")
    for x in (969,971,973):
        b.fill(x,73,2142,x,73,2146,"spruce_log[axis=z]")
    b.fill(969,74,2141,973,74,2147,TILE)
    b.fill(968,74,2141,968,74,2147,"deepslate_tile_stairs[facing=east]")
    for x,f in ((970,"east"),(972,"west")):
        b.fill(x,75,2141,x,75,2147,"deepslate_tile_stairs[facing="+f+"]")
    b.fill(971,75,2141,971,75,2147,TILE)
    b.fill(971,76,2141,971,76,2147,cap)
    # 门前浅台、暗色石踏和门上青色短横带参绢本。三处开扇沿用原轴。
    for x in (979,992,1005):
        b.fill(x-1,74,2157,x+1,74,2157,BEAM)
        b.fill(x-1,74,2158,x+1,74,2158,"dark_prismarine_slab[type=top]")
        for side in (-1,1):
            b.set(x+side*2,69,2161,"andesite_slab")
        b.fill(x-1,69,2161,x+1,69,2161,"andesite_stairs[facing=north]")


def _rugu_court_returns(b):
    """样023-1、023-2与样1203对位。墙只收至屋身，门与廊保留原来净口。"""
    # 两侧横房外山接宫门后角。纵墙在其内另收。
    for x in (969,1015):
        b.fill(x,70,2149,x,72,2149,"white_terracotta")
        b.set(x,73,2149,TILE)
        b.set(x,74,2149,"deepslate_tile_slab")
    # 东路南院与外列之间，内墙由折屋南角沿五间东山下行，末端收在六间横房角柱。
    # 夹道南口的横向小框在墙外，不在此纵墙凿门。末端错一格为避窗的折收。
    for x,a,c in ((1049,2112,2140),(1050,2140,2141)):
        for z in range(a,c+1):
            if b.get(x,69,z)!=EDGE:
                b.set(x,69,z,STONE)
            b.fill(x,70,z,x,72,z,"white_terracotta")
            b.set(x,73,z,TILE)
            b.set(x,74,z,"deepslate_tile_slab")
            # 顺五间山墙处不覆墙柱，夹道侧出檐。
            for u in (x-1,x+1):
                if b.get(u,73,z) in (None,"air"):
                    b.set(u,73,z,"deepslate_tile_slab")


def _rugu_side(b,x,west):
    """秋花庭两边窄廊。图109、111两层同见西十二格、东十三格。"""
    # 只计轩南廊至正殿北廊之间。两端折回处另计。柱缝按图分摊，横径处挪柱留三格净口。
    d=-1 if west else 1
    head=(2070,2073,2077,2081) if west else (2070,2072,2075,2078,2081)
    spans=(2068,)+head+(2084,2086,2088,2090,2094,2097,2100,2103,2105,2110,2115,2120)
    for a,c in zip(spans,spans[1:]):
        gallery(b,x,69,a,x,c,width=3)
        if (a,c)==(2090,2094):continue
        q=x+d
        b.fill(q,70,a+1,q,70,c-1,STONE)
        b.fill(q,71,a+1,q,73,c-1,"white_terracotta")
        if west:
            b.fill(q,71,a+1,q,71,c-1,BEAM)
            b.fill(q,72,a+1,q,73,c-1,PAPER)
            if c-a>=4:
                b.fill(q,72,(a+c)//2,q,73,(a+c)//2,"spruce_fence")
    for v in spans:
        for u in (-1,1):
            b.fill(x+u,71,v,x+u,73,v,"stripped_warped_stem")
    for sign,s in ((-1,"east"),(1,"west")):
        b.fill(x+sign*2,69,2091,x+sign*2,69,2093,"stone_brick_stairs[facing="+s+"]")
    for v in (2076,2086,2097,2107):
        _lamp(b,x,70,v,3)
    wall(b,x,69,2121,x,2130 if west else 2131)
    v=2124 if west else 2136
    if west:
        _tong_gate(b,x,v,True)
    b.fill(min(x,992),68,v-1,max(x,992),68,v+1,PATH)


def _rugu_bridge(b,a,c,r):
    """茹古涵今西、北二桥见图109、样1203。只在栏间加木踏步，桥孔与水口不变。"""
    _bridge(b,a,c,r=r)
    x,z=P(*a)
    X,Z=P(*c)
    # 两桥分别向东、向南。桥背每变高一格，将高侧首排换成半级，步型为无跳跃通行处理。
    n=max(X-x,Z-z)
    sx,sz=(X-x)//n,(Z-z)//n
    dx,dz=sz*(r-1),sx*(r-1)
    h=68
    for i in range(1,n+1):
        top=68+round(2*(1-(2*i/n-1)**2))
        if top!=h:
            k=i if top>h else i-1
            px,pz=x+sx*k,z+sz*k
            facing=("east" if sx else "south") if top>h else ("west" if sx else "north")
            b.fill(px-dx,max(top,h),pz-dz,px+dx,max(top,h),pz+dz,"spruce_stairs[facing="+facing+"]")
        h=top


def _rugu(b):
    _land(b,(293,794),(327,828))
    b.land(1053,2032,1057,2140)
    _walk(b,(312,830),(312,796),(312,792),r=2)
    _rugu_side(b,968,True)
    _rugu_side(b,1016,False)
    gallery(b,1016,69,2032,1016,2068,width=3)
    gallery(b,968,69,2063,968,2068,width=3)
    _rugu_west(b)
    _rugu_links(b)
    _rugu_outer_pair(b)
    _rugu_east(b)
    # 宫门照绢本青柱，正殿卷棚。转角、两翼开扇的位置只取通行所需。
    _rugu_row(b,992,2154,(-22,-16,-10,-4,4,10,16,22),5,(-13,0,13),(0,),por=2)
    _rugu_court_returns(b)
    _rugu_gate184(b)
    _rugu_library(b)
    _shaoge(b,992,2048)
    for d,facing in ((1,"north"),(-1,"south")):
        for r,y in ((24,69),(22,70)):
            b.fill(989,y,2048+d*r,995,y,2048+d*r,"stone_brick_stairs[facing="+facing+"]")
    _autumn_court(b,992,2048)
    # 绢本两翼有树，树位让出中间看轩的视线，不在秋花庭置盛开的春树。
    for u,v,n in ((308.25,807.5,309),(316,808.5,315)):
        _tree(b,u,v,n,"oak",11)
    _tree(b,303,801.5,303,"oak",10)
    _tree(b,320,800.5,323,"oak",10)
    _view(b,"茹古涵今",312,810)


def _deshu(b):
    # 样 028-1 与《数字再现》页 203。亭在洞府东侧的山顶，西面石径过山。
    x,z=P(315,721)
    rng=Random(203)
    for i in range(-11,12):
        for j in range(-9,12):
            r=(i*i+j*j)**.5
            if r>11.5:
                continue
            top=75 if r<6.7 else 75-round((r-6)*1.2)+rng.randint(-1,1)
            top=max(68,top)
            if i<-7 and j<-2:
                continue
            b.fill(x+i,68,z+j,x+i,top,z+j,
                   rng.choice(("stone","andesite","cobblestone","mossy_cobblestone")))
            if top<73 and rng.randrange(3):
                b.set(x+i,top,z+j,"grass_block")
    # 自南麓沿石阶登亭，侧边与洞下旧路连通。
    _walk(b,(312,723),(312,724.5),(315,724.5))
    for j in range(8):
        q=z+13-j
        b.fill(x-1,68,q,x+1,68+j,q,"andesite")
        b.fill(x-1,69+j,q,x+1,69+j,q,"stone_brick_stairs[facing=north]")
        b.fill(x-1,70+j,q,x+1,72+j,q,"air")
    pavilion(b,x,76,z,9,sides=6,h=7,base=1)
    # 研究复原用大榆，树种难定。置在亭东，枝条伸向北檐。
    a,c=x+8,z-2
    b.fill(a,69,c,a,87,c,"oak_log")
    for u,v,h in [(-4,-3,88),(-3,2,89),(0,0,91),(3,-2,87),(2,3,87)]:
        b.branch(a,82,c,a+u,h,c+v,"oak_log")
        for dx in range(-3,4):
            for dz in range(-3,4):
                r=dx*dx+dz*dz
                if r>10:
                    continue
                for dy in range(-1,3):
                    if r+dy*dy>11 or b.get(a+u+dx,h+dy,c+v+dz):
                        continue
                    b.set(a+u+dx,h+dy,c+v+dz,"oak_leaves[persistent=true]")


def _pingyan(b):
    """杏花春馆东北坡小城关。基址 6.5×4.9 米，南北过洞，西侧登台。"""
    x,z=1032,1548
    b.land(x-18,z-9,x+12,z+11)
    # 仅在城关西侧按图接假山蹬道，东北滨河地面不外拓。
    _walk(b,(321,692),(321,689),(318,687),(318,681),(322,678),(322,673))
    rng=Random(1203)
    for u in range(-17,14):
        for v in range(-9,10):
            if abs(u)<=6 or (u/17)**2+(v/10)**2>1:
                continue
            h=max(68,77-(abs(u)-7)//2-abs(v)//2+rng.randrange(-1,2))
            b.fill(x+u,68,z+v,x+u,h,z+v,rng.choice(("stone","cobblestone","tuff","andesite")))
            if h<74 and rng.randrange(2):
                b.set(x+u,h,z+v,"grass_block")
    for u in range(-6,7):
        for v in range(-4,6):
            b.set(x+u,68,z+v,PATH)
            for y in range(69,78):
                if -1<=u<=2 and y<74:
                    continue
                mat=rng.choice(("tuff","andesite","cobblestone","mossy_cobblestone"))
                if v in (-4,5) and ((y==74 and -2<=u<=3) or (u in (-2,3) and y<74)):
                    mat="polished_andesite"
                b.set(x+u,y,z+v,mat)
    b.fill(x-6,77,z-4,x+6,77,z+5,EDGE)
    for s in (-1,1):
        b.fill(x-6,78,z+(-4 if s<0 else 5),x+6,78,z+(-4 if s<0 else 5),"stone_brick_wall")
        b.fill(x+6*s,78,z-4,x+6*s,78,z+5,"stone_brick_wall")
    # 北侧题渊镜，南侧屏岩。按图留平过梁，石匾材质与共用题匾有别。
    _tablet(b,x,75,z+5,"屏巖")
    _tablet(b,x,75,z-4,"淵鏡","north")
    # 城台实物的洞角柱石高约九十厘米。门内两边收进一格，以容收拢的门叶。
    for v in (-4,5):
        for u in (-2,3):
            b.fill(x+u,69,z+v,x+u,70,z+v,EDGE)
            b.set(x+u,71,z+v,"andesite")
            b.fill(x+u,74,z+v,x+u,74,z+v,EDGE)
        for u in (-5,-2,1,4):
            b.set(x+u,78,z+v,"stone_bricks")
            b.set(x+u,79,z+v,"stone_brick_slab")
    for u in (-2,3):
        b.fill(x+u,69,z-3,x+u,73,z+4,"air")
        b.fill(x+u,69,z+2,x+u,73,z+3,"spruce_planks")
        for h in (69,72):
            b.fill(x+u,h,z+2,x+u,h,z+3,BEAM)
    # 样028-1 的西缺口只通台顶。图158上排的八尺见方单间，南北各四扇，
    # 中扇向内收拢。城上从两面绕入，山面不再凿西门。
    from timber import _Frame,_roof
    b.fill(x-6,78,z-1,x-6,78,z+1,"air")
    for u in (-2,3):
        b.fill(x+u,78,z-1,x+u,81,z+2,"calcite")
        b.fill(x+u,78,z-1,x+u,78,z+2,BEAM)
        b.fill(x+u,82,z-2,x+u,82,z+3,"dark_oak_log[axis=z]")
    for v in (-2,3):
        b.fill(x-2,82,z+v,x+3,82,z+v,"dark_oak_log[axis=x]")
        for u in (-2,3):
            b.fill(x+u,78,z+v,x+u,81,z+v,POST)
        for u in (-1,2):
            for dz in (v,v+(1 if v<0 else -1)):
                b.set(x+u,78,z+dz,"mangrove_planks")
                b.fill(x+u,79,z+dz,x+u,80,z+dz,"mangrove_fence")
                b.set(x+u,81,z+dz,"mangrove_planks")
        b.fill(x,81,z+v,x+1,81,z+v,BEAM)
    _roof(_Frame(b,x,z,"s"),83,6,6,1,"xie","gray","garden",(-2,3))
    b.fill(x-1,77,z-1,x+2,77,z+2,WOOD)
    # 西侧山道折上城台，脚下九级，外接台面。洞下直行与登城两路分开。
    for k in range(9):
        a=x-15+k
        b.fill(a,68,z-1,a,68+k,z+1,STONE)
        b.fill(a,69+k,z-1,a,69+k,z+1,"stone_brick_stairs[facing=east]")
        b.fill(a,70+k,z-1,a,82,z+1,"air")
    b.fill(x-18,68,z-1,x-16,68,z+10,PATH)
    b.fill(x-18,69,z-1,x-16,75,z+10,"air")
    b.fill(x-17,68,z+10,x+1,68,z+11,PATH)
    _walk(b,(322,673),(323,671.5),(326,670.5))


def _east_foot(b):
    """杏花春馆东山临河厅。样1203 定水岸，028-3-4 定厅、廊、亭转折。"""
    from timber import _Frame,_roof
    # 北山口石径向东绕下。保留两列阶石间的平台，先登山肩，再降至临水基。
    for a,c,u,v in ((1041,1532,1049,1532),(1049,1532,1049,1558),
                    (1049,1558,1062,1558),(1062,1558,1062,1579),(1062,1579,1067,1579)):
        b.fill(a-1,68,c-1,u+1,68,v+1,PATH)
    rnd=Random(2834)
    # 再现图所述削坡。以原山脊为骨架，处理台基背后的低丘，避免铺路后自动削平。
    levels={}
    for x in range(1064,1093):
        for z in range(1564,1598):
            h=min(5,(x-1062)//3,(1096-x)//2,(z-1560)//3,(1601-z)//3)
            if h<=0 or (x>=1084 and z>=1589):
                continue
            if z<1575 or z>1583:
                h+=rnd.choice((-1,0,0,0,0,1))
            if h<1:continue
            top=68+h
            levels[x,z]=top
            b.fill(x,68,z,x,top-1,z,"stone")
            b.set(x,top,z,rnd.choice(("andesite","grass_block","grass_block","grass_block","moss_block")))
    rise=(1068,1071,1074,1077,1080)
    fall=(1087,1089,1091)
    for x in range(1064,1093):
        y=68+sum(i<x for i in rise)-sum(i<=x for i in fall)
        for z in range(1578,1581):
            b.fill(x,68,z,x,y,z,"andesite")
            b.set(x,y,z,PATH if z==1579 else "tuff")
            b.fill(x,y+1,z,x,76,z,"air")
            if x in rise or x in fall:
                d="east" if x in rise else "west"
                b.set(x,y+1,z,"stone_brick_stairs[facing="+d+"]")
    # 028-3-4 区分留树和挪树。厅西仅示一组原松，冠幅树形推拟；不在厅内栽树。
    for x,z,h in ((1083,1573,10),(1081,1576,9),(1085,1584,10)):
        y=levels[x,z]
        b.fill(x,y+1,z,x,y+h,z,"spruce_log")
        for j,r in ((-4,2),(-3,2),(-2,1),(-1,2),(0,1),(1,0)):
            for dx in range(-r,r+1):
                for dz in range(-r,r+1):
                    if (not (dx or dz) and j<=0) or dx*dx+dz*dz>r*r+1:
                        continue
                    b.set(x+dx,y+h+j,z+dz,"spruce_leaves[persistent=true]")
    # 河边以条石收岸，不拓水、不占河。平台、曲尺廊、方亭同一脚面。
    for a,c,u,v in ((1093,1571,1101,1588),(1095,1589,1100,1596),
                    (1092,1591,1094,1596),(1085,1590,1092,1597)):
        for x in range(a,u+1):
            b.fill(x,64 if x>=1100 else 68,c,x,69,v,STONE)
        b.fill(a,70,c,u,70,v,EDGE)
    # 西端方亭坐入坡脚，土石靠台。留亭西、厅后两个入口。
    for z in range(1589,1598):
        for x in range(1081,1086):
            top=70 if x>=1084 else 69
            b.fill(x,68,z,x,top,z,"andesite")
            b.fill(x,top+1,z,x,74,z,"air")
            b.set(x,top,z,"moss_block" if (x+z)%3 else "tuff")
    b.fill(1082,69,1592,1084,69,1595,PATH)
    b.fill(1084,70,1592,1084,70,1595,"stone_brick_stairs[facing=east]")
    b.fill(1092,68,1576,1092,70,1583,"andesite")
    b.fill(1092,70,1578,1093,70,1580,PATH)
    # 末案八尺三间、进深一丈、柱高八尺五寸。面河敞开，取栏与枋，不补墙扇。
    col="stripped_dark_oak_log"
    rail="dark_oak_fence"
    b.fill(1094,70,1572,1100,70,1587,PATH)
    b.fill(1096,70,1587,1099,70,1595,PATH)
    b.fill(1086,70,1591,1091,70,1596,PATH)
    b.fill(1091,70,1592,1096,70,1595,PATH)
    for x in (1094,1100):
        b.fill(x,71,1572,x,71,1587,rail)
        b.fill(x,75,1572,x,75,1587,"dark_oak_log[axis=z]")
        for z in (1572,1577,1582,1587):
            b.fill(x,71,z,x,75,z,col)
            b.set(x,70,z,EDGE)
            for dz in (-1,1):
                if 1572<z+dz<1587:
                    b.set(x,74,z+dz,"dark_oak_stairs[half=top,facing="+("south" if dz<0 else "north")+"]")
    b.fill(1094,71,1578,1094,71,1581,"air")
    for z in (1572,1577,1582,1587):
        b.fill(1094,75,z,1100,75,z,"dark_oak_log[axis=x]")
        if z in (1572,1587):
            b.fill(1095,71,z,1099,71,z,rail)
        else:
            b.set(1097,74,z,"lantern[hanging=true]")
    _roof(_Frame(b,1097,1580,"e"),76,16,7,2,"xie","gray","study",(-7,-2,3,8))
    for x in (1094,1100):
        for z in (1573,1578,1583):
            b.fill(x,75,z,x,75,z+3,TEAL)
            b.set(x,74,z-1,"stripped_warped_stem")
        b.set(x,74,1587,"stripped_warped_stem")
    # 曲尺廊从南山面偏东引出，折西接方亭。两段廊脊相交，檐口收在厅下。
    for x in (1096,1099):
        b.fill(x,71,1588,x,71,1595,rail)
        b.fill(x,74,1587,x,74,1595,"dark_oak_log[axis=z]")
        for z in (1587,1592,1595):
            b.fill(x,71,z,x,73,z,col)
    for z in (1592,1595):
        b.fill(1091,71,z,1095,71,z,rail)
        b.fill(1091,74,z,1099,74,z,"dark_oak_log[axis=x]")
        b.fill(1091,71,z,1091,73,z,col)
    b.fill(1097,71,1587,1098,71,1587,"air")
    b.fill(1096,71,1593,1096,71,1594,"air")
    for x in range(1090,1101):
        for z in range(1588,1597):
            if x<1095 and z<1591:continue
            ridge=(x in (1097,1098) and z<=1594) or (z in (1593,1594) and x<=1098)
            edge=x==1100 or z==1596 or (x<=1095 and z<=1591)
            b.set(x,75,z,"deepslate_tile_slab" if edge else TILE)
            if ridge:b.set(x,76,z,"polished_deepslate_slab")
    for z in (1592,1595):
        b.fill(1092,74,z,1095,74,z,TEAL)
    # 方亭柱距依图内相较约等于厅的一间。西边贴坡，可由山路直接入亭。
    for z in (1591,1596):
        b.fill(1086,71,z,1091,71,z,rail)
        b.fill(1086,75,z,1091,75,z,"dark_oak_log[axis=x]")
    for x in (1086,1091):
        b.fill(x,75,1591,x,75,1596,"dark_oak_log[axis=z]")
        for z in (1591,1596):
            b.fill(x,71,z,x,74,z,col)
            b.set(x,70,z,EDGE)
    b.fill(1086,75,1593,1091,75,1593,"dark_oak_log[axis=x]")
    b.set(1088,74,1593,"lantern[hanging=true]")
    for i in range(5):
        a,c,h=1084+i,1589+i,76+i
        for x in range(a,1094-i):
            for z in (c,1598-i):
                b.set(x,h,z,"polished_deepslate" if x in (a,1093-i) else TILE)
                if i:b.set(x,h-1,z,TILE)
        for z in range(c+1,1598-i):
            for x in (a,1093-i):
                b.set(x,h,z,TILE)
                if i:b.set(x,h-1,z,TILE)
    b.fill(1088,81,1593,1089,81,1594,"polished_deepslate_slab")


def _apricot_water(b):
    """样028-1、1704、1196及1203。涧壑余清南面曲池由东廊外绕山脚通后湖。"""
    # 南门和石桥两侧的岸脚不侵入门砌。东端折向东北，低桥两端留完整山嘴。
    coast=((958,1695),(960,1691),(964,1689),(972,1688),(978,1687),
           (991,1687),(1001,1686),(1009,1682),(1014,1676),(1016,1666),
           (1019,1659),(1023,1654),(1027,1652),(1035,1651),(1040,1653),
           (1044,1658),(1045,1665),(1048,1669),(1055,1672),(1064,1674),
           (1070,1677),(1078,1678),(1085,1676),(1096,1673),(1104,1672),
           (1113,1672),(1124,1670),(1124,1688),(1114,1686),(1100,1686),
           (1094,1689),(1090,1695),(1086,1703),(1081,1708),(1076,1710),
           (1064,1713),(1050,1712),(1037,1713),(1018,1712),(1005,1713),
           (993,1714),(979,1714),(969,1712),(963,1710),(959,1707),(957,1703))
    for z in range(1651,1714):
        cuts=[]
        for (x,v),(X,V)in zip(coast,coast[1:]+coast[:1]):
            if min(v,V)<=z+.5<max(v,V):
                cuts.append(x+(X-x)*(z+.5-v)/(V-v))
        cuts.sort()
        assert len(cuts)%2==0
        for i in range(0,len(cuts),2):
            a,c=round(cuts[i]),round(cuts[i+1])
            # 前沿石台及西廊岸脚内侧为实地。只截去投影落进这两处的水条。
            if 1685<=z<=1690 and a<=1003 and c>=973:
                if a<973:
                    v=max(966,a)if z<=1689 else a
                    if v<=972:b.water(v,z,972,z)
                if c>1003:b.water(1004,z,c,z)
            else:b.water(a,z,c,z)
    # 样028-1曲水东口三段。与东北侧的上下天光木板桥分开。
    # 小字模糊，桥面用窄幅木板，梁柱及护木为推拟。桥底不填岸带。
    x=1107
    for z in range(1668,1690):
        if z<=1671 or z>=1686:
            b.land(x-4,z,x+4,z)
            if 1670<=z<=1687:
                b.fill(x-3,65,z,x+3,68,z,STONE)
            else:
                b.fill(x-3,68,z,x+3,68,z,"andesite")
        if 1670<=z<=1687:
            for u in (x-2,x,x+2):b.set(u,68,z,"stripped_spruce_log[axis=z]")
            b.fill(x-3,69,z,x+3,69,z,"oak_planks")
            for side in (-3,3):
                u=x+side
                b.set(u,69,z,"stripped_dark_oak_log[axis=z]")
                if z in (1670,1676,1681,1687):
                    b.set(u,70,z,"stripped_spruce_log")
                    b.set(u,71,z,"spruce_slab")
                else:b.set(u,70,z,"spruce_fence")
            if z in (1676,1681):
                b.fill(x-3,67,z,x+3,67,z,"stripped_dark_oak_log[axis=x]")
                for u in (x-2,x+2):b.fill(u,62,z,u,66,z,"dark_oak_log")
        if z in (1669,1688):
            b.fill(x-2,69,z,x+2,69,z,"andesite_stairs[facing="+("south"if z==1669 else "north")+"]")
            for u in (x-3,x+3):b.set(u,69,z,EDGE)


def _apricot_shrine(b):
    """西南山口土地祠。咸丰八年踏勘与发掘为5.6米进深、3.2米面阔，取11乘7格。
    东向，前后檐廊各二格。台明一尺以半级表示。神位及供器以木雕概括。
    """
    b.land(910,1728,941,1749)
    for x in range(912,928):
        for z in range(1731,1742):
            b.set(x,68,z,"gravel"if(x*3+z*7)%8<5 else "andesite")
    b.fill(915,68,1733,925,68,1739,STONE)
    b.fill(915,69,1733,925,69,1739,"smooth_stone_slab")
    for z in range(1735,1738):b.set(926,68,z,EDGE)
    for z in (1733,1739):
        b.fill(917,69,z,923,74,z,"light_gray_terracotta")
        for x in (915,917,923,925):
            b.set(x,69,z,"polished_andesite")
            b.fill(x,70,z,x,74,z,POST)
        b.fill(915,74,z,925,74,z,"stripped_mangrove_log[axis=x]")
    b.fill(917,69,1734,917,73,1738,"light_gray_terracotta")
    for x in (915,917,923,925):
        b.fill(x,74,1733,x,74,1739,"stripped_dark_oak_log[axis=z]")
    b.fill(917,74,1734,923,74,1738,"spruce_planks")
    # 东明间仅两梢作窗，留出三格门道与外侧拜位。
    for z in (1734,1738):
        b.fill(923,69,z,923,70,z,"mangrove_planks")
        b.fill(923,71,z,923,72,z,"dark_oak_fence")
        b.set(923,73,z,BEAM)
    b.fill(923,73,1735,923,73,1737,"stripped_mangrove_log[axis=z]")
    b.fill(918,70,1734,918,73,1738,"dark_oak_planks")
    # 西壁二位，前侧站童二位。中央供案与北侧磬几不压门和东廊。
    for d in (-1,1):
        z=1736+d
        b.set(919,69,z,BEAM)
        b.set(919,70,z,"smooth_sandstone_stairs[facing=west]")
        b.set(919,71,z,"stripped_mangrove_log")
        b.set(919,72,z,"stripped_birch_log")
        b.set(919,73,z,"dark_oak_slab")
        b.set(920,69,z+d,"spruce_planks")
        b.set(920,70,z+d,"stripped_spruce_log")
        b.set(920,71,z+d,"stripped_birch_log")
        b.set(920,72,z+d,"spruce_slab")
        b.set(921,69,z,"mangrove_planks")
        b.set(921,70,z,"mangrove_stairs[facing="+("south"if d<0 else "north")+",half=top]")
    b.set(921,70,1736,"mangrove_slab[type=top]")
    b.set(921,71,1736,"flower_pot")
    b.set(922,69,1734,BEAM)
    b.set(922,70,1734,"dark_oak_slab[type=top]")
    b.set(922,71,1734,"light_gray_candle")
    # 小庙用灰瓦悬山，通脊两头以吻块收住，不把绢本画法当成晚期测图。
    for d in (-1,1):
        for i,h in enumerate((79,78,77,76,76,75,75)):
            x=920+d*i
            face="east"if d<0 else "west"
            for z in range(1732,1741):
                if i:
                    b.set(x,h,z,"deepslate_tile_stairs[facing="+face+"]" if i in (1,2,3,5)else TILE)
                    if h>75:b.fill(x,75,z,x,h-1,z,WOOD if 1733<=z<=1739 else BEAM)
            if i in (1,2,3,5,6):
                for z in (1732,1740):
                    b.set(x,h+1,z,"polished_deepslate_slab")
        z=1736+4*d
        b.set(920,80,z,"polished_deepslate")
        b.set(920,81,z,"polished_deepslate_slab")
        b.set(925,73,1736+2*d,"lantern[hanging=true]")
    b.fill(920,75,1732,920,78,1740,BEAM)
    b.fill(920,79,1732,920,79,1740,"polished_deepslate")
    b.fill(920,80,1733,920,80,1739,"polished_deepslate_slab")
    # 东南旗杆，东北隅立碑。无可靠碑文与旗面，留素面。
    b.fill(928,68,1743,932,68,1747,EDGE)
    b.fill(929,69,1744,931,69,1746,"polished_andesite_slab")
    b.fill(930,69,1745,930,71,1745,"chiseled_stone_bricks")
    b.fill(930,72,1745,930,87,1745,POST)
    b.set(930,88,1745,"polished_blackstone_slab")
    b.fill(927,84,1745,933,84,1745,"stripped_mangrove_log[axis=x]")
    b.fill(931,72,1745,931,83,1745,"chain")
    b.fill(931,69,1745,931,71,1745,"dark_oak_fence")
    b.fill(931,68,1729,935,68,1731,"gravel")
    b.fill(932,69,1730,934,69,1730,EDGE)
    b.fill(933,70,1730,933,73,1730,"polished_andesite")
    b.set(933,74,1730,"smooth_stone_slab")


def _spring_banks(b):
    """样028-1的点路及图148后的甬路说明。按山根布置，不跨河面，不把湖岸截成直线。"""
    walked=set()
    def cobbles(*nodes,grade=68):
        for (x,z),(X,Z) in zip(nodes,nodes[1:]):
            n=max(abs(X-x),abs(Z-z))
            for i in range(n+1):
                u,v=x+round(i*(X-x)/n),z+round(i*(Z-z)/n)
                for dx,dz in ((0,0),(1,0),(-1,0),(0,1),(0,-1)):
                    a,c=u+dx,v+dz
                    if (a,c) in walked or b.get(a,grade,c)or b.get(a,grade+1,c):continue
                    if any(x1<=a<=x2 and z1<=c<=z2 for x1,z1,x2,z2 in b.waters):
                        raise ValueError(('杏花春馆铺面出岸',a,c))
                    b.land(a,c,a,c,grade)
                    k=(a*13+c*7+(a*c)%23)%17
                    mat="gravel" if k<7 else "andesite"if k<11 else "stone" if k<14 else "polished_andesite" if k<16 else "cobblestone"
                    b.set(a,grade,c,mat)
                    walked.add((a,c))
    # 洞前南路与土地祠东阶。过碑和旗杆之间走，至南山洞外继续向东。
    cobbles((926,1736),(939,1736),(948,1734),(956,1734),(967,1736),(976,1739),
            (987,1740),(993,1743),(1000,1746),(1004,1747),(1013,1747),(1027,1744),
            (1043,1744),(1058,1742),(1072,1738),(1083,1733),(1089,1727),(1089,1716))
    cobbles((936,1749),(936,1744),(939,1736))
    cobbles((988,1730),(988,1736),(987,1740))
    # 石桥南口沿山前至东南方亭。避开洞侧砌石，沿水向东稍偏北。
    cobbles((992,1717),(1006,1716),(1019,1717),(1036,1717),(1053,1718),(1070,1718),
            (1081,1716),(1089,1716),(1095,1709),(1101,1702),(1106,1695),(1107,1690))
    cobbles((1089,1716),(1096,1715),(1096,1717))
    # 两桥同一块山嘴。岸路从北桥西堍绕南侧落在三段小桥的北头。
    cobbles((1085,1660),(1085,1665),(1089,1667),(1104,1667),(1107,1667))
    # 城关东行下山的旧路保留。自敞厅背山一侧南下，绕山脚再接木板桥。
    cobbles((1062,1580),(1062,1589),(1065,1597),(1073,1602),(1085,1604),
            (1098,1606),(1106,1610),(1110,1617),(1114,1630),(1113,1640),(1107,1648),
            (1097,1652),(1087,1654),(1085,1657),(1085,1660))
    # 方亭南口只接到亭前踏石。南岭东折，给岸上卵石路留出水边。
    cobbles((1088,1728),(1092,1729),(1096,1729))
    # 对岸甬路口靠原桥台。按道咸时期图125取西岸短弯，收去曾沿湖边指向水面的宽路。
    cobbles((1162,1652),(1163,1654),(1165,1657),(1169,1660),(1177,1660),
            (1186,1659),(1194,1658))


def _spring_ridge(b):
    """028-1与图148的南岭。东西两头下山，洞门两侧合抱，东端近方亭又低下。
    图上给出南岭平面与山石轮廓，岭高、石脉、土坡和种植都是按周围坡脚推拟。
    """
    # 两片突出的矩形平场改为一个略曲的南岸。只处理寺、亭、洞石间原可用地。
    shore=((946,1741),(954,1745),(969,1750),(980,1753),(991,1752),
           (1004,1751),(1024,1750),(1042,1749),(1058,1747),(1074,1740),
           (1084,1737),(1094,1736),(1101,1733))
    for (x,z),(X,Z) in zip(shore,shore[1:]):
        for a in range(x,X):
            limit=round(z+(a-x)*(Z-z)/(X-x))
            b.land(a,1736,a,max(limit,1736))
    b.land(973,1714,1016,1735)
    # 在已铺甬路以外，用连绵高程过渡叠石山和土山。实心地层仍由整园地形器统一填筑。
    used={(x,z)for (x,y,z),state in b.blocks.items()if 945<=x<=1094 and 1712<=z<=1754 and 65<=y<=76 and state!='air'}
    water=set()
    for x,z,X,Z in b.waters:
        if z>1754 or Z<1712 or x>1094 or X<945:continue
        water.update((a,c)for a in range(max(x,945),min(X,1094)+1)for c in range(max(z,1712),min(Z,1754)+1))
    ht={}
    for x in range(946,1091):
        for z in range(1719,1743):
            if (x,z) in used or (x,z) in water:continue
            if 981<=x<=994 and z<1736:continue
            # 西侧绕土地祠东北碑，向东越洞顶，与亭东山肩相接，亭前留窄口。
            if x<993:
                axis=1729+2.2*sin((x-959)*.10)
                depth=6.4+1.3*sin((x-957)*.19)
                crest=min(6.5,(x-946)*.26,(986-x)*.68)
            else:
                axis=1730+1.8*sin((x-1013)*.109)+1.2*cos((x-1019)*.24)-max(0,x-1054)*.2
                depth=10.5+.8*cos((x-1010)*.22)-max(0,x-1059)*.18
                crest=min(8.2,(x-1011)*.93,(1090-x)*.33)
            d=abs(z-axis)
            if depth<=d or crest<=0:continue
            crest*=.92+.13*cos(.18*x)+.07*sin(.39*x+.13*z)
            wave=(.42*sin(.65*x+.23*z)+.31*cos(1.16*z-.21*x)+.36*sin(.23*x-.7*z))
            rise=round((crest+wave)*(1-(d/depth)**1.75)**1.25)
            if rise<=0:continue
            protected=any((x+u,z+v)in used for u,v in ((0,1),(0,-1),(1,0),(-1,0)))
            if protected and not (x<=1017 and z<=1736):rise=min(1,rise)
            top=68+rise
            b.land(x,z,x,z,top)
            ht[x,z]=top
            # 洞侧、临池侧断续露石，岭上空处留草。
            key=(x*133+z*71+x*z*21)%43
            if (z<axis and rise>2 and key<19)or(rise>4 and key<7):
                b.set(x,top,z,("andesite","tuff","mossy_cobblestone","stone","cobblestone")[key%5])
    # 只在岭上补乔木，保留洞前通行、亭望湖、石桥回望门厅的视线。
    for n,(x,z,h,kind)in enumerate(((959,1728,8,"cherry"),(976,1730,9,"oak"),
                                     (1023,1732,8,"cherry"),(1034,1728,10,"oak"),
                                     (1048,1730,8,"cherry"),(1062,1729,10,"spruce"),
                                     (1073,1725,7,"cherry"))):
        if (x,z)not in ht:continue
        tree=B()
        _tree(tree,64+x/4,288+z/4,613+n,kind,h)
        delta=ht[x,z]-68
        for (a,y,c),state in tree.blocks.items():
            if y==68 or not b.get(a,y+delta,c):b.set(a,y+delta,c,state)


def _spring_court(b):
    """样028-1两侧廊阶。遗址十字甬路与咸丰轩前玉兰，四隅布置参考《数字再现》图166。"""
    # 甬路落在两对云步之间。北端留原云步不齐的外缘，南端止于门阶。
    # 过廊的一间取中间三格，东南一角依岸缩一格，不把岸脚填进内池。
    for x in range(960,1017):
        for z in range(1662,1665 if x==1016 else 1666):
            b.set(x,68,z,"andesite" if z in (1662,1665) else PATH)
    for z in range(1658,1677):
        for x in range(986,991):
            if z==1658 and b.get(x,68,z):continue
            b.set(x,68,z,"andesite" if x in (986,990) and not 1663<=z<=1664 else PATH)
    # 廊高一格。西踏有土，东踏临空两格，檐下短枋与原廊地栿相接，廊下不立新柱。
    for z in range(1662,1665):
        b.set(959,68,z,STONE)
        b.set(959,69,z,"andesite_stairs[facing=west]")
        b.set(1017,68,z,"dark_oak_log[axis=x]")
        b.set(1017,69,z,"andesite_stairs[facing=east]")

    # “春雨轩前玉一丛”不定株数。沿用图166北两丛南两树之意，枝条和花色取意。
    # 玉兰小枝向斜上方挑出。用带浅色花的树叶和薄白片点花，留足额前通视。
    for x,s in ((975,-1),(1001,1)):
        z=1659
        b.set(x,68,z,"grass_block")
        b.fill(x,69,z,x,74,z,"oak_log")
        tips=[(-3*s,75,-1),(-2*s,76,2),(3*s,76,0),(s,75,3),(0,78,0),(s,77,-2)]
        for i,(dx,y,dz) in enumerate(tips):
            b.branch(x,72+i%2,z,x+dx,y,z+dz,"oak_log")
        for i,(dx,y,dz) in enumerate(tips):
            for a,h,c in ((0,1,0),(1,0,0),(-1,0,0),(0,0,1),(0,0,-1),
                          (s,1,0),(-s,1,0),(0,1,1),(0,2,0),(s,0,-1),(-s,0,1)):
                u,v,w=x+dx+a,y+h,z+dz+c
                if b.get(u,v,w) or (i+a+h)%4==1 and h>1:continue
                b.set(u,v,w,"cherry_leaves[persistent=true]")
            for a,c in ((s,0),(0,1),(0,0)):
                u,w=x+dx+a,z+dz+c
                v=y+(3 if (not a and not c) else 2)
                if not b.get(u,v,w) and b.get(u,v-1,w)=="cherry_leaves[persistent=true]":
                    b.set(u,v,w,"white_carpet")
    # 原横路上两株花木移入南侧草地。以杏树示意，保留其余树的种子和高度。
    for x,n in ((976,21),(1000,22)):
        _tree(b,311+(x-988)/4,705.75,n,h=7+(n-21))


def _apricot_well_court173(b):
    """样028-1、028-2及样1203。杏花村西院，院墙挂到北排及南库两山。
    留亭，不把早期菜圃辘轳移入。井深、门高、屋面及南坡两步为适配实格的推拟。
    """
    # 东留坐板，西侧让出回身位，南北栏沿压低可俯看。透明平盖下两层见暗水色，Y66 封底。
    for x in range(939,942):
        for z in range(1691,1694):
            b.set(x,66,z,"polished_deepslate")
            if (x,z)==(940,1692):
                b.set(x,67,z,"blue_stained_glass")
                b.fill(x,68,z,x,69,z,"glass")
                b.set(x,70,z,"air")
            else:
                b.fill(x,67,z,x,69,z,STONE)
                b.set(x,70,z,"smooth_stone_slab" if x==940 else EDGE if z==1692 else PATH)

    b.set(938,70,1692,"air")

    # 028-2 北缘一排二、一、三格。南端门线、两道隔墙可读，不据复原编号命名。
    # 贴原值院南界，留北侧过道。南库西端短框取一跨，中间一道横枋。
    def row(xs,z,Z,split,front,back):
        l,r=xs[0],xs[-1]
        b.fill(l,68,z,r,69,Z,STONE)
        b.fill(l+1,69,z+1,r-1,69,Z-1,WOOD)
        for x in (l,r,*split):
            b.fill(x,70,z,x,73,Z,"light_gray_terracotta")
            b.fill(x,74,z,x,74,Z,STONE)
        for k,doors,f in ((z,front,1),(Z,back,-1)):
            b.fill(l,70,k,r,72,k,"spruce_planks")
            b.fill(l,73,k,r,73,k,"dark_oak_log[axis=x]")
            for x in xs:
                b.fill(x,70,k,x,73,k,POST)
                b.set(x,73,k-f,"dark_oak_stairs[facing="+("south" if f==1 else "north")+",half=top]")
            for u,v in zip(xs,xs[1:]):
                b.fill(u+1,71,k,v-1,72,k,"spruce_fence")
            for u,v in doors:
                b.fill(u,70,k,v,72,k,"air")
                b.fill(u,69,k,v,69,k,PATH)
                b.fill(u,69,k-f,v,69,k-f,"stone_brick_stairs[facing="+("south" if f==1 else "north")+"]")
        mid=(z+Z)//2
        for k in range(z-1,Z+2):
            s=min(k-z+1,Z-k+1)
            h=75+s//2
            if h>75:
                for x in (l,r):b.fill(x,75,k,x,h-1,k,STONE)
            b.fill(l,74,k,r,74,k,"dark_oak_planks" if z<=k<=Z else "spruce_slab[type=top]")
            b.fill(l,h,k,r,h,k,TILE if s%2 else "deepslate_tile_slab")
            if k==mid:
                b.fill(l,h,k,r,h,k,"polished_deepslate")
                b.fill(l,h+1,k,r,h+1,k,"polished_deepslate_slab")
        for x in xs:
            b.fill(x,74,z-1,x,74,Z+1,"dark_oak_log[axis=z]")
        for u,v in zip((l,*split),(*split,r)):
            b.set((u+v)//2,73,mid,"lantern[hanging=true]")

    # 拆原直墙顶的两边出瓦，只在本排范围内收成屋山。
    b.fill(928,73,1679,951,73,1681,"air")
    row((928,932,936,939,943,947,951),1676,1680,(936,939),
        ((944,946),),((933,935),(937,938),(944,946)))
    row((918,923),1715,1723,(),((920,921),),())
    b.fill(918,73,1719,923,73,1719,"dark_oak_log[axis=x]")
    b.set(920,73,1718,"lantern[hanging=true]")
    # 南库原北阶抵实槛。第三间向井开，旧南面三口与柱网全留。
    b.fill(933,70,1714,935,73,1714,"air")
    b.fill(933,69,1714,935,69,1714,PATH)
    b.fill(933,69,1712,935,69,1712,"stone_brick_stairs[facing=south]")

    # 单墙按图收楔。南墙贴坡，东面留望亭高度。东门与北隅小门分别取墨框和改样。
    def curb(x,z,low=False):
        b.set(x,68,z,STONE)
        b.set(x,69,z,STONE)
        if not low:b.set(x,70,z,"white_terracotta")
        b.set(x,70 if low else 71,z,"deepslate_tiles" if low else "deepslate_tile_slab")
    for z in range(1680,1716):curb(915,z)
    for x in range(915,924):curb(x,1680)
    for x in range(915,918):curb(x,1715)
    for z in (1724,1725):curb(918,z,True)
    for l,r,z in ((918,924,1725),(924,933,1726),(933,941,1727),(941,948,1728)):
        for x in range(l,r+1):curb(x,z,True)
    for z in range(1723,1729):curb(948,z)
    for x in (946,947):curb(x,1728)
    for z in range(1681,1714):
        if not 1695<=z<=1699:curb(948,z)
    for z in range(1681,1688):curb(924,z)
    # 门槛留平。北口接值院西山，东门两砖墩出瓦，未据门签添额。
    b.fill(925,69,1680,927,72,1680,"air")
    b.fill(925,72,1680,927,72,1680,"dark_oak_log[axis=x]")
    b.fill(925,68,1679,927,68,1681,PATH)
    for z in (1695,1699):
        b.fill(948,68,z,948,69,z,STONE)
        b.fill(948,70,z,948,72,z,POST)
        b.fill(947,73,z,949,73,z,"dark_oak_log[axis=x]")
    b.fill(948,72,1695,948,72,1699,"dark_oak_log[axis=z]")
    b.fill(948,73,1695,948,73,1699,TILE)
    b.fill(948,74,1695,948,74,1699,"deepslate_tile_slab")
    for x in (947,949):b.fill(x,73,1696,x,73,1698,"deepslate_tile_slab[type=top]")
    # 原石路在亭北横穿拟合墙线，内外两边折往门心，不留断头。
    b.fill(946,68,1687,950,68,1689,"grass_block")
    for x in (945,951):
        b.fill(x,68,1688,x,68,1697,PATH)
        b.fill(x+1 if x==945 else x-1,68,1689,x+1 if x==945 else x-1,68,1696,"andesite")
    b.fill(945,68,1696,951,68,1698,PATH)
    b.fill(940,68,1698,945,68,1698,"andesite")
    # 借西南甬路，绕楔形院墙东角越原山肩。不削土，不开南墙。
    for x in (950,951):
        b.set(x,69,1730,"andesite_stairs[facing=north]")
    b.set(951,69,1725,"andesite_stairs[facing=south]")
    # 东界抵南库时，保留通往东山散水的侧步。
    b.set(949,69,1712,"stone_brick_stairs[facing=south]")


def _spring(b):
    _pingyan(b)
    # 028-1 南部的水面和石桥。南岸进山的园路在洞门下穿过。
    _land(b,(305,702),(319,709))
    _land(b,(291,702),(302,719))
    _apricot_water(b)
    # 山脚与南岸由 _spring_ridge 依地盘曲线安排。
    _walk(b,(312,720),(312,723),(315,723),(315,726))
    _walk(b,(295,710),(305,710),(305,704),(315,704))
    _range(b,(303,700),(303,709),(319,709),(319,700))
    # 春馆东南角临水，檐柱下用点桩与横枋托廊，不填池岸。
    tx,tz=P(319,709)
    for j in (-12,-6,0):
        b.fill(tx-2,68,tz+j,tx+2,68,tz+j,"dark_oak_log[axis=x]")
        for i in (-2,2):
            b.fill(tx+i,61,tz+j,tx+i,67,tz+j,"spruce_log")
    b.fill(tx,68,tz-2,tx,68,tz+2,"dark_oak_log[axis=z]")
    b.fill(tx,61,tz+2,tx,67,tz+2,"spruce_log")
    # 春雨轩。实测后金柱到抱厦后檐为 5.44 米。以金柱相交的方案示意。
    x,z = P(311,699)
    b.fill(x-21,69,z-10,x+21,70,z+10,STONE)
    b.fill(x+22,68,z-8,x+30,68,z+8,"gravel")
    _hall(b,311,699,39,19,5,"garden","xie",inside=False,base=2,h=9)
    _hall(b,311,695.75,25,9,3,roof="xie",h=8,base=2,inside=False,o=2)
    _measured_front(b,x,71,z+9,(-19,-11,-4,4,11,19),9,z+6,(-8,0,7))
    b.fill(x-11,70,z-10,x+11,70,z-6,WOOD)
    b.fill(x-11,71,z-10,x+11,77,z-6,"air")
    for a in (-1,1):
        # 明间后檐减柱，后金柱仍在。东西山墙在前檐廊两端开门洞。
        b.fill(x+a*4,71,z-6,x+a*4,78,z-6,POST)
        b.fill(x+a*12,71,z-9,x+a*12,78,z-6,POST)
        b.fill(x+a*19,71,z+7,x+a*19,74,z+8,"air")
        b.fill(x+a*19,75,z+6,x+a*19,75,z+9,BEAM)
    # 发掘记录的西南、东北有砖散水，东接赏趣廊用卵石，台侧青石陡板。
    for a in (-1,1):
        b.fill(x+a*21,69,z-10,x+a*21,69,z+10,PATH)
        b.fill(x+a*21,70,z-10,x+a*21,70,z+10,EDGE)
    b.fill(x-21,69,z+10,x+21,69,z+10,PATH)
    b.fill(x-21,70,z+10,x+21,70,z+10,EDGE)
    b.fill(x-22,68,z-11,x-22,68,z+11,STONE)
    b.fill(x-21,68,z+11,x+21,68,z+11,STONE)
    b.fill(x+14,68,z-11,x+21,68,z-11,STONE)
    b.fill(x+22,68,z-11,x+22,68,z+11,STONE)
    for j in range(-9,6):
        b.set(x+22,68,z+j,"gravel" if j%3 else "cobblestone")
    # 图97 南北云步堆石，前宽后窄。不把发掘记下的十一二块湖石当作级数。
    for a,j in ((1,10),(-1,-18)):
        face="north" if a==1 else "south"
        r=4 if a==1 else 3
        for i in range(-r,r+1):
            u=x+i
            b.set(u,69,z+j+a,"andesite")
            for k in (1,2,3,4):
                if k<=3 or (i-a)%3:b.set(u,68,z+j+a*k,"tuff" if i%3 else "stone")
            if abs(i)<r:
                for k in (1,2):
                    mat=("andesite","stone","cobblestone")[(i//2+k)%3]
                    b.set(u,71-k,z+j+a*k,mat+"_stairs[facing="+face+"]")
            else:
                b.set(u,69,z+j+2*a,"mossy_cobblestone")
                b.set(u,70,z+j+a,"andesite_slab" if i%2 else "andesite")
                if i*a<0:b.set(u,69,z+j+3*a,"cobblestone_slab")
    _hall(b,311,709,29,11,5,"garden","juan",inside=False)
    x,z = P(311,699)
    _table(b,x-9,71,z,"bloom")
    _study(b,x+8,71,z)
    _tablet(b,x,76,z+9,"春雨軒")
    # 样028-1、图93。南门落在临水石台；池面截止台脚，廊下保持流水。
    # 水迹原从门下穿过，与前檐石砌冲突。仅在现门厅外沿以内落基，不向石桥腹延伸。
    b.land(973,1685,1003,1690)
    b.fill(973,65,1685,1003,68,1690,STONE)
    for u in range(973,1004):
        b.set(u,65,1690,("tuff","andesite","stone","stone_bricks")[(u*7+u//5)%4])
        b.set(u,66,1690,"polished_andesite"if u%5 else "andesite")
        b.set(u,68,1690,"polished_andesite")
    for u in (973,1003):
        b.fill(u,68,1685,u,68,1690,"polished_andesite")
    # 东廊各排柱脚下落点桩，纵横枋扣在台沿。全廊下不铺连续土带。
    for u in (1008,1014):
        b.fill(u,68,1682,u,68,1686,"dark_oak_log[axis=z]")
        for v in (1682,1686):
            b.fill(u,62,v,u,67,v,"spruce_log")
    for v in (1682,1686):
        b.fill(1004,68,v,1020,68,v,"dark_oak_log[axis=x]")
    for v in (1660,1666):
        b.fill(1018,68,v,1022,68,v,"dark_oak_log[axis=x]")
        for u in (1018,1022):
            b.fill(u,62,v,u,67,v,"spruce_log")
    for u in (1018,1022):
        b.fill(u,68,1656,u,68,1684,"dark_oak_log[axis=z]")
    # 样028-1 和样1203 都用错落石笔横过水面。保留桥腹及水口，
    # 不以通用白石栏板解读。踏石外缘随段出入，中间五格平走，南北各收一级。
    _bridge(b,(311,710.75),(311,717.5),stone=True,rise=1,rails=False)
    weather=("stone","andesite","tuff","mossy_cobblestone","cobblestone")
    for j in range(28):
        v=1691+j
        high=69 if 4<=j<=23 else 68
        for i in range(-3,4):
            b.set(988+i,high,v,weather[(j+(j*2+i+7)//6)%3])
        for side in (-1,1):
            u=988+3*side
            k=(j+side)//3
            b.set(u,high-1,v,weather[(k+2)%5])
            b.set(u,high+1,v,weather[k%5]+("_slab" if k%3 and k%5!=2 else ""))
            if 1<j<26 and (k+side)%4:
                b.set(u+side,high,v,weather[(k+3)%5])
                if (j-side)%5<2:
                    b.set(u+side,high+1,v,"cobblestone_slab")
    for v,d in ((1691,"north"),(1694,"south"),(1715,"north")):
        b.fill(986,69,v,990,69,v,"stone_brick_stairs[facing="+d+"]")
    _walk(b,(311,717.5),(311,721),(312,721))
    for i in (-1,1):
        _rock(b,311+i*1.5,719,8,i)
    _plot(b,(309,718.5),(313,720),"andesite",75)
    _plot(b,(309,718.5),(313,720),"mossy_cobblestone",76)
    # 云步山抱住石桥尽头。上下两层错缝收口，正中宽五格不落石。
    gx,gz=P(311,719)
    crag=Random(281)
    for i in range(-8,9):
        for j in range(-4,6):
            if i*i+2*j*j>76:
                continue
            top=77+round(2.5*(1-(i*i+2*j*j)/76))+crag.randrange(2)
            low=68 if abs(i)>=5 else 73 if abs(i)>=3 else 75
            mat=crag.choice(("stone","cobblestone","andesite","mossy_cobblestone"))
            b.fill(gx+i,low,gz+j,gx+i,top,gz+j,mat)
            if i*i+2*j*j<33 and crag.randrange(4)==0:
                b.set(gx+i,top+1,gz+j,"mossy_cobblestone_slab")
    # 南山洞顶叠涩两肩。石脚和明暗比照样028-1概括，中间五格净道。
    for j in range(9):
        v=1720+j
        for d in (-1,1):
            x=988+3*d
            if (j+d)%3:
                b.set(x,72,v,weather[(j+d)%5])
            if (j-d)%4:
                b.set(x-d,74,v,"andesite_slab[type=top]")
            if not b.get(x,69,v) and (j+d)%3:
                b.set(x,69,v,"mossy_cobblestone_slab")
    _deshu(b)
    # 样028-1东南山隘，单座方亭。亭西接池南路，南面登亭，树木随山口疏植。
    b.land(1089,1714,1103,1731)
    _pav(b,338,718.75,11)
    _apricot_shrine(b)
    _range(b,(295,702),(295,708),(302,708),(302,700),(295,700),fence=True)
    for u,v in [(297,700),(299,705)]:
        _hall(b,u,v,17,7,style="service",o=1)
    # 井西合为一座，南库六开间。单独做偶数间的柱列，门不落在柱轴。
    _hall(b,295,712,17,9,3,"service",facing="e",o=1)
    sx,sz=_hall(b,298,717.5,25,9,5,"service",o=1,inside=False,h=6)
    for j in (-4,4):
        b.fill(sx-12,70,sz+j,sx+12,74,sz+j,"spruce_planks")
        for i in range(-12,13,4):
            b.fill(sx+i,70,sz+j,sx+i,74,sz+j,POST)
            if i> -12:
                b.fill(sx+i-3,72,sz+j,sx+i-1,73,sz+j,"dark_oak_fence")
                if j==4 and i in (-4,4,12):
                    b.fill(sx+i-3,70,sz+j,sx+i-1,73,sz+j,"air")
                    b.fill(sx+i-3,69,sz+j+1,sx+i-1,69,sz+j+1,EDGE)
    for i in range(-12,13,4):
        b.fill(sx+i,70,sz,sx+i,74,sz,POST)
        b.fill(sx+i,74,sz-4,sx+i,74,sz+4,BEAM)
    _pav(b,299,711,7)
    x,z = P(299,711)
    b.fill(x-1,70,z-1,x+1,70,z+1,STONE)
    b.set(x,70,z,"blue_stained_glass")
    _range(b,(316.5,697),(316.5,693),(325,693),(325,698))
    _hall(b,321,692,19,9,style="study")
    _east_foot(b)
    _hall(b,297,688,15,9,style="study")
    _range(b,(297,690),(301,690),(301,687))
    _pav(b,302,681,9,6)
    _walk(b,(299,696),(296,693),(296,690),(302,690),(302,681))
    for i,(u,v) in enumerate([(307,692),(319,697),(326,704),
                              (293,724.25),(307,724),
                              (292,696),(301,694),(304,687),(319,688),(333,715.75)],start=2):
        _tree(b,u,v,i+21,h=7+i%4)
    _spring_court(b)
    _spring_banks(b)
    _spring_ridge(b)
    _apricot_well_court173(b)
    _view(b,"杏花春馆",311,706.5)


def _shende_shell(b, u, v):
    """多卷勾连搭，先立各卷外檐，再将内部相接处开敞，留下金柱、额枋。"""
    x,z = P(u,v)
    # 017-12。23.5 尺各卷取 15 格柱距，中卷 14，边两卷各 16。
    for dz,d in ((-15,17),(0,15),(15,17)):
        hall(b,x,69,z+dz,41,d,bays=5,style="palace",base=2,h=9,
             interior=False,roof="juan",overhang=2)
    # 003-5、017-12、008-18 前卷深二丈三尺五寸，后内柱至南金柱十五格。
    # 先抹掉通用殿身的门窗与柱脚，再按晚图南金柱列安槛窗，金柱到廊檐四格。
    b.fill(x-20,71,z+20,x+20,76,z+23,"air")
    b.fill(x-19,77,z+20,x+19,78,z+20,"air")
    _measured_front(b,x,71,z+26,(-20,-12,-4,4,12,20),9,z+22)
    for dx in (-3,3):
        u=x+dx
        b.fill(u,71,z+22,u,72,z+22,"stripped_dark_oak_log")
        b.fill(u,73,z+22,u,75,z+22,"birch_trapdoor[open=true,facing=north]")
        b.set(u,76,z+22,"dark_oak_planks")
        # 南明间槅扇按开启表现。门梃收在两侧，通行仍走中间。
        side=1 if dx>0 else -1
        for j in (21,22):
            leaf="west" if side>0 else "east"
            b.fill(x+2*side,71,z+j,x+2*side,72,z+j,
                   "spruce_trapdoor[open=true,facing="+leaf+"]")
            b.fill(x+2*side,73,z+j,x+2*side,75,z+j,
                   "birch_trapdoor[open=true,facing="+leaf+"]")
    b.fill(x-2,76,z+22,x+2,76,z+22,"stripped_dark_oak_log[axis=x]")
    _measured_front(b,x,71,z-23,(-20,-12,-4,4,12,20),9,z-21)
    r = 20
    b.fill(x-24,69,z-26,x+24,69,z+26,STONE)
    b.fill(x-24,70,z-26,x+24,70,z+26,WOOD)
    for zz in (z-7,z+7):
        # 相接的两卷间拆除通用封檐，正中留柱与额枋。
        b.fill(x-r+1,71,zz-3,x+r-1,77,zz+2,"air")
        for a in range(1,5):
            xx = x-r+a*8
            b.fill(xx,71,zz,xx,77,zz,POST)
            b.set(xx,77,zz,TEAL)
            _lamp(b,xx-1,71,zz,5)
    for a in (-1,1):
        b.fill(x+a*r,71,z-1,x+a*r,74,z+1,"air")
        # 沿殿四周另出廊檐，两山中门接廊，南北明间下阶。
        b.fill(x-3,69,z+a*27,x+3,69,z+a*28,EDGE)
        b.fill(x+a*25,69,z-2,x+a*25,69,z+2,EDGE)
        for q in (-24,-20,-12,-4,4,12,20,24):
            b.fill(x+q,71,z+a*26,x+q,77,z+a*26,POST)
            b.fill(x+q,78,z+a*23,x+q,78,z+a*26,BEAM)
        for q in (-23,-15,-7,7,15,22):
            b.fill(x+a*24,71,z+q,x+a*24,77,z+q,POST)
            b.fill(x+a*24,78,z+q,x+a*20,78,z+q,BEAM)
        b.fill(x-24,77,z+a*26,x+24,77,z+a*26,TEAL)
        b.fill(x+a*24,77,z-26,x+a*24,77,z+26,TEAL)
        for i in range(6):
            e=78+i//2
            mat=TILE if i%2 else "deepslate_tile_slab"
            b.fill(x-25+i,e,z+a*(27-i),x+25-i,e,z+a*(27-i),mat)
            b.fill(x+a*(25-i),e,z-27+i,x+a*(25-i),e,z+27-i,mat)
    # 南明间朝院下阶。接通中路原七格石台，外层北升踏步、内层半阶。
    for q in range(-3,4):
        b.set(x+q,69,z+28,"stone_brick_stairs[facing=north]")
        b.set(x+q,70,z+27,"stone_brick_slab")
    return x,z


def _luxin_portal(b,x,z):
    """卷1页143图68题签为履信书屋。图注样031-2-1，与页140正文所引编号不同。"""
    # 实空宽 10.75 尺，图注地皮至中枋下皮 9.5 尺，折合约七格、六格。圆口净径 6.5 尺。
    for i in range(-3,4):
        q=x+i
        b.fill(q,71,z,q,76,z,"air")
        for h in range(4):
            # 原径折 4.16 格。居中保三格通行，左右以半阶补圆角，地槛不做整格拦路。
            if abs(i)==3:
                # 两旁下两小屉、上一长屉。根脚和横枨取实木，短线与漏格概括斜棂。
                mat=(BEAM,"birch_trapdoor[open=true,facing=north]",
                     "dark_oak_fence","spruce_trapdoor[open=true,facing=north]")[h]
                b.set(q,71+h,z,mat)
            if abs(i)==2:
                if h in (0,3):
                    b.set(q,71+h,z,"spruce_stairs[facing="+("west" if i<0 else "east")+
                          (",half=bottom]" if h==0 else ",half=top]"))
                else:
                    b.set(q,71+h,z,"spruce_trapdoor[open=true,facing="+("east" if i<0 else "west")+"]")
        # 图68横披下另列三小格。两旁取立屉，中央一屉向上收薄以留圆口，漏格概括冰裂纹。
        if abs(i)==1:
            b.set(q,75,z,"mangrove_trapdoor[open=true,facing=north]")
        elif not i:
            b.set(q,75,z,"mangrove_trapdoor[half=top]")
        else:
            b.set(q,75,z,"stripped_spruce_wood" if abs(i)==2 else BEAM)
        # 横披以三道透亮的屉心与下方罩腿分开，上承原额。
        b.set(q,76,z,"white_stained_glass" if i%2==0 else "stripped_dark_oak_log")
        b.set(q,77,z,BEAM)
    # 图68下注添换下枕高五寸二分。保留原半格脚面，顶心净高4.3125格。
    b.fill(x-1,71,z,x+1,71,z,"spruce_slab")
    # 挂额在横披以上。保留东梢间的通行，不让层架抵住隔扇。
    _tablet(b,x,77,z,"履信書屋")


def _shende_flying(b,x,z):
    """前进后内柱缝。明间天然罩，次间借 013-8-2 的三横披与牙子，未定为竣工原式。"""
    # 两竖空宽一丈八寸，约七格。罩两边高三尺，次高二尺，中高二尺六寸。
    # 中枋下皮应离地约 7.7 格。相接两卷在 Y79 入瓦，横披收为一格，下皮收至约六格。
    for off in (-8,0,8):
        a=x+off
        b.fill(a-3,75,z,a+3,77,z,"air")
        b.fill(a-4,78,z,a+4,78,z,"stripped_dark_oak_log[axis=x]")
        for side in (-1,1):
            b.set(a+side*4,77,z,TEAL)
        if off:
            # 楠木松竹梅式只能保留凹凸和透空。两头下垂较长，升起后正中再下探。
            for u in (-2,0,2):
                b.set(a+u,78,z,"birch_trapdoor[open=true,facing=north]")
            b.fill(a-3,77,z,a+3,77,z,"stripped_spruce_log[axis=x]")
            for s in (-1,1):
                q=a+s*3
                d="west" if s<0 else "east"
                b.set(q,76,z,"dark_oak_stairs[half=top,facing="+d+"]")
                b.set(q,77,z+1,"dark_oak_stairs[half=top,facing=north]")
                b.set(a+s*2,77,z,"spruce_fence")
                b.set(a+s,77,z,"mangrove_stairs[half=top,facing="+
                      ("east" if s<0 else "west")+"]")
            b.set(a,76,z,"mangrove_slab[type=top]")
        else:
            # 明间只据表六的天然罩作透空，与两侧飞罩有别。由南向北能见澄心養素。
            b.fill(a-3,77,z,a+3,77,z,"dark_oak_slab[type=top]")
            for s in (-1,1):
                d="west" if s<0 else "east"
                b.set(a+s*3,77,z,"stripped_spruce_wood")
                b.set(a+s*3,76,z,"spruce_stairs[half=top,facing="+d+"]")
                b.set(a+s*2,77,z,"dark_oak_stairs[half=top,facing="+d+"]")
                b.set(a+s,77,z,"spruce_fence")


def _shende_theatre(b,x,z):
    """008-11、003-5、008-18 前卷四间共一地面，西窗上下场，东次间贴壁观戏。"""
    # 008-18 两口各画一扇，西启，北口北轴，南口南轴。按前卷四分点取位。
    # 以原版单扇门保留独立开闭，门净宽折一格。两侧木踏和中槛用半格递升。
    u=x-20
    b.fill(u,71,z+8,u,77,z+21,BEAM)
    for j in (8,9,13,14,16,20,21):
        v=z+j
        b.set(u,71,v,"polished_andesite")
        b.set(u,72,v,"stripped_spruce_log[axis=z]")
        b.fill(u,73,v,u,75,v,PAPER)
        b.set(u,76,v,"mangrove_fence")
        b.set(u+1,72,v,"spruce_trapdoor[half=top,facing=west]")
    b.fill(u,71,z+15,u,77,z+15,POST)
    for v,hinge in ((z+11,"right"),(z+18,"left")):
        for j in (v-1,v+1):
            b.fill(u,71,j,u,76,j,"stripped_spruce_log")
            b.set(u+1,75,j,"dark_oak_stairs[half=top,facing=west]")
        b.set(u,71,v,"stripped_dark_oak_log[axis=z]")
        for k,half in enumerate(("lower","upper")):
            b.set(u,72+k,v,f"dark_oak_door[facing=west,half={half},hinge={hinge},open=true]")
        for a in (-1,1):
            b.set(u+a,71,v,"spruce_slab")
        # 门上留亮，廊下挑出的支扇与门扇分开。高度与木色取意。
        b.set(u,74,v,"stripped_dark_oak_log[axis=z]")
        b.set(u,75,v,PAPER)
        b.set(u,76,v,"birch_trapdoor[open=true,facing=east]")
        b.set(u-1,75,v,"spruce_trapdoor[half=top,facing=west]")
        b.set(u+1,75,v,"dark_oak_slab[type=top]")
    # 七年表六镜面向北。上下场一侧只看得见背板，后面坐床才见玻璃。
    b.fill(x-19,71,z+7,x-13,77,z+7,BEAM)
    b.fill(x-18,72,z+7,x-14,75,z+7,"stripped_spruce_wood")
    for a in (x-19,x-13):
        b.fill(a,71,z+7,a,76,z+7,"stripped_dark_oak_log")
        b.set(a,76,z+8,"dark_oak_stairs[half=top,facing=north]")
    # 003-5 只画楼下。镜面止于楼板，保留楼下两排玻璃和两端木边。
    b.fill(x-18,73,z+6,x-14,74,z+6,"light_blue_stained_glass")
    for i in (-19,-13):
        b.fill(x+i,72,z+6,x+i,74,z+6,"stripped_spruce_wood")
    # 008-18 上贴南界在内柱缝，两端框间正中一梃。沿镜顶薄板收边，厚度取意。
    b.fill(x-19,75,z+6,x-13,75,z+6,"spruce_trapdoor[half=bottom,facing=north]")
    for i in range(-19,-12):
        b.fill(x+i,75,z+7,x+i,76,z+7,
               "stripped_dark_oak_log" if i in (-19,-16,-13) else "stripped_spruce_wood")
    _shende_flying(b,x,z+7)
    # 017-12 手书与表七相合的两额。南金柱明间一额末字与表有异，暂阙。
    _tablet(b,x,77,z+7,"研書樂性")
    _tablet(b,x+16,77,z+22,"公正平和","north")
    # 东次观戏床进深五尺八寸五分。床后以长隔断与书屋分开，按七月图两间不直接穿通。
    a=x+12
    b.fill(a,71,z+7,a,77,z+21,BEAM)
    # 003-5 在此缝图画板墙，注记却有挪安栏杆罩。晚样长直线仍在，坐床后从板墙解。
    # 贴壁竖挺和裙板取意，上端不另开窗，不由书屋直接踏进坐床。
    for j in range(8,22):
        v=z+j
        if j in (8,12,17,21):
            b.fill(a,71,v,a,76,v,"stripped_dark_oak_log")
        else:
            b.fill(a,73,v,a,75,v,"stripped_spruce_wood")
            b.set(a,72,v,"stripped_spruce_log[axis=z]")
            b.set(a,76,v,"stripped_spruce_log[axis=z]")
    # 足踏宽一尺一寸，位于床西。扶手栏杆在床首，低靠与引枕的纹色为用途推拟。
    b.fill(x+8,71,z+8,x+11,71,z+21,WOOD)
    b.fill(x+8,71,z+8,x+8,71,z+21,"stripped_dark_oak_log[axis=z]")
    b.fill(x+8,72,z+9,x+10,72,z+20,"yellow_carpet")
    b.fill(x+11,72,z+8,x+11,72,z+21,"stripped_spruce_log[axis=z]")
    b.fill(x+11,73,z+9,x+11,73,z+20,"mangrove_slab")
    b.fill(x+7,71,z+8,x+7,71,z+21,"spruce_slab")
    for j in (8,21):
        v=z+j
        b.fill(x+9,72,v,x+10,72,v,RAIL)
        b.set(x+8,72,v,"stripped_dark_oak_log")
        b.set(x+8,73,v,"dark_oak_slab")
        b.set(x+11,73,v,"stripped_dark_oak_log")
        b.set(x+10,72,z+(9 if j==8 else 20),"birch_slab")
    # 东次间转往书屋的侧口避开坐床。东梢中柱单门内有影壁，转折后才见八方罩。
    b.fill(x+12,71,z+1,x+12,77,z+6,BEAM)
    b.fill(x+12,71,z+3,x+12,74,z+5,"air")
    b.fill(x+12,75,z+3,x+12,75,z+5,PAPER)
    b.fill(x+13,71,z,x+19,77,z,BEAM)
    b.fill(x+14,73,z,x+16,75,z,PAPER)
    b.fill(x+17,71,z,x+18,74,z,"air")
    b.fill(x+18,71,z-3,x+19,75,z-3,BEAM)
    b.fill(x+18,73,z-3,x+19,74,z-3,"green_stained_glass_pane")

    _shende175(b,x,z)


def _shende175(b,x,z):
    """前卷窗间门两旁保留支摘窗；南檐三间依样003-5、008-18的双短梃重分。"""
    # 西山窗扇以门额为横腰，分可支上扇和可摘下扇。只作分段，不为西廊加台口。
    for j in (8,9,13,14,16,20,21):
        b.set(x-20,74,z+j,"stripped_dark_oak_log[axis=z]")
    # 南金柱缝除明间外，西梢、西次、东次各见两内梃。两端仍落原柱，不挪门与窗下裙板。
    for c in (x-16,x-8,x+8):
        for i in range(-3,4):
            b.fill(c+i,73,z+22,c+i,75,z+22,"stripped_spruce_wood" if abs(i)==1 else PAPER)
    # 东次床北端题添安扶手栏。以薄木搭接原端柱与背靠，南端及足踏照旧。
    b.fill(x+9,73,z+8,x+10,73,z+8,"dark_oak_slab")


def _shende_inner(b,x,z):
    """后卷以咸丰九年七月样 008-18 为准。保留东次佛堂一间及东梢北端小隔间。"""
    # 七年003-5与九年七月008-18明间后内柱缝都是双扇向南。佛堂另经东次碧纱橱。
    for s in (-1,1):
        b.fill(x+4*s,71,z-13,x+4*s,77,z-7,BEAM)
    b.fill(x-3,71,z-7,x+3,77,z-7,BEAM)
    b.fill(x-1,71,z-7,x+1,74,z-7,"air")
    b.fill(x-2,75,z-7,x+2,75,z-7,"stripped_dark_oak_log[axis=x]")
    b.fill(x-1,76,z-7,x+1,76,z-7,PAPER)
    for s in (-1,1):
        a=x+2*s
        b.fill(a,71,z-7,a,76,z-7,"stripped_dark_oak_log")
        # 两扇分列门外，薄板代替高扇。图中扇向可读，收扇的角度随方格。
        for j in (-6,-5):
            side="west" if s<0 else "east"
            for h in range(71,75):
                m="spruce" if h in (72,73) else "dark_oak"
                b.set(a,h,z+j,m+"_trapdoor[open=true,facing="+side+"]")
    _shende_shrine(b,x,z)
    _shende_west_screens(b,x,z)
    _shende_north_bed(b,x,z)
    _shende_east_room(b,x,z)
    _shende_north_frames186(b,x,z)


def _shende_shrine(b,x,z):
    """样008-11收回一间。样003-5槛窗后安背板；样017-12题额对照样008-18晚期门窗。"""
    # 北为后进中柱缝，西为隔墙。西缝中间偏北见柱，不开通明间的侧门。
    b.fill(x+4,71,z-14,x+12,77,z-14,BEAM)
    b.fill(x+5,72,z-14,x+11,75,z-14,"red_terracotta")
    b.fill(x+4,71,z-11,x+4,77,z-11,"stripped_dark_oak_log")
    b.fill(x+4,72,z-10,x+4,75,z-8,WOOD)
    # 003-5 东次东缝“槛窗后安背板”。008-18 此窗两框在首尾，
    # 窗心分六段，勿把南邻隔扇的两根内梃搬到这里。密板在佛堂一侧，
    # 用贴窗薄板代替另起的厚墙。板色、窗材与上下分高推拟。
    a=x+12
    for j in range(-13,-7):
        v=z+j
        b.set(a,71,v,BEAM)
        b.set(a,72,v,"stripped_dark_oak_log[axis=z]")
        # 008-18 两端短回头。仅首尾加深贴背板，保留六格和中段薄窗，不凿新口。
        pane=PAPER if j%2 else "light_gray_stained_glass_pane"
        if j in (-13,-8):
            pane="white_stained_glass" if j==-13 else "light_gray_stained_glass"
        b.fill(a,73,v,a,75,v,pane)
        b.set(a,76,v,"stripped_spruce_log[axis=z]")
        b.set(a,77,v,BEAM)
        for h in range(71,77):
            wood="dark_oak" if h in (71,76) else "spruce"
            b.set(a-1,h,v,wood+"_trapdoor[open=true,facing=west]")
    # 藏于北缝的退龛。只示台座与龛口，未定供奉对象。保留旧额和整幅背板。
    b.fill(x+6,71,z-13,x+10,72,z-13,BEAM)
    b.fill(x+7,73,z-13,x+9,73,z-13,"smooth_quartz_slab")
    b.fill(x+7,75,z-13,x+9,75,z-13,"dark_oak_slab[type=top]")
    for i in (6,10):
        b.fill(x+i,73,z-13,x+i,75,z-13,POST)
        b.set(x+i,75,z-12,"waxed_cut_copper_stairs[half=top,facing=north]")
        b.set(x+i,72,z-12,"dark_oak_stairs[half=top,facing=north]")
        b.set(x+i,73,z-12,"mangrove_fence")
        b.set(x+i,74,z-12,"stripped_dark_oak_log")
    b.fill(x+6,76,z-13,x+10,76,z-12,"dark_oak_slab[type=top]")
    b.fill(x+7,72,z-12,x+9,72,z-12,"smooth_quartz_slab[type=top]")
    _tablet(b,x+8,76,z-12,"瑞應優曇")
    # 案在龛座前，足间留空，铜色牙头衬暗木。两灯和拜垫仅示用途，案中不拟供器。
    b.fill(x+6,72,z-11,x+10,72,z-11,"dark_oak_slab[type=top]")
    for i,d in ((6,"west"),(10,"east")):
        b.set(x+i,71,z-11,"dark_oak_fence")
        b.set(x+i,72,z-11,"waxed_cut_copper_stairs[half=top,facing="+d+"]")
        b.set(x+i,73,z-11,"lantern")
    b.fill(x+7,71,z-9,x+9,71,z-9,"brown_carpet")
    _shende_screens(b,x,z)


def _shende_silk(b,u,v,title=None,*,south=False):
    """003-5 表六两次间各有两橱。每侧两幅，中央两扇。东次按晚样短笔试作南收，西次沿旧。"""
    b.fill(u-3,76,v,u+3,76,v,"stripped_spruce_log[axis=x]")
    b.fill(u-3,75,v,u+3,75,v,"stripped_dark_oak_log[axis=x]")
    b.fill(u-3,77,v,u+3,77,v,BEAM)
    b.fill(u-1,71,v,u+1,74,v,"air")
    for s in (-1,1):
        a=u+3*s
        h=a-s
        b.set(a,76,v,PAPER)
        b.set(a,71,v,BEAM)
        b.set(a,72,v,"mangrove_planks")
        b.fill(a,73,v,a,74,v,"green_stained_glass_pane")
        # 两旁固定扇。槛板、绿纱和横披颜色推拟。
        b.set(h,71,v,BEAM)
        b.set(h,72,v,"stripped_spruce_log[axis=x]")
        b.fill(h,73,v,h,74,v,"green_stained_glass_pane")
        b.set(h,75,v,"stripped_dark_oak_log")
        d="east" if s<0 else "west"
        if south:
            # 东次两橱。017-12、008-18 中口两短笔朝南，净宽无尺寸签。
            # 薄梃贴内侧纱扇，收叶连到梃上。帽木下贴叶头，正中与两侧旧脚线俱留。
            k=u+s
            b.fill(h,73,v,h,74,v,"green_stained_glass")
            b.fill(k,71,v,k,74,v,"dark_oak_trapdoor[open=true,facing="+d+"]")
            for y,wood in enumerate(("dark_oak","spruce","birch","birch"),71):
                b.set(k,y,v+1,wood+"_trapdoor[open=true,facing="+d+"]")
            b.set(k,75,v+1,"dark_oak_slab[type=bottom]")
            continue
        b.set(h,71,v-1,"dark_oak_trapdoor[open=true,facing="+d+"]")
        b.set(h,72,v-1,"spruce_trapdoor[open=true,facing="+d+"]")
        b.fill(h,73,v-1,h,74,v-1,"birch_trapdoor[open=true,facing="+d+"]")
        b.set(h,75,v-1,"dark_oak_slab[type=top]")
    if title:
        _tablet(b,u,76,v,title)
    else:
        for i in (-2,0,2):
            b.set(u+i,76,v,PAPER)


def _shende_west_screens(b,x,z):
    """西次间经北偏门入明间。样003-5的题注和008-18门轴、方窗相合。"""
    # 017-12“虛朗”在中柱南面。七月仍有此隔，不移用正月西梢楼上的旧额。
    _shende_silk(b,x-8,z,"虛朗")
    _shende_silk(b,x-8,z-7)
    # 自北向南是真门、方窗、假门。单扇东开，与明间南开的双扇分属两缝。
    a=x-4
    b.fill(a,71,z-6,a,77,z-1,BEAM)
    b.fill(a,71,z-6,a,74,z-6,"air")
    for h in range(71,75):
        leaf="spruce" if h in (72,73) else "dark_oak"
        b.set(a+1,h,z-6,leaf+"_trapdoor[open=true,facing=south]")
    b.fill(a,75,z-6,a,75,z-1,"stripped_dark_oak_log[axis=z]")
    for j in (-5,-2):
        b.fill(a,71,z+j,a,76,z+j,"stripped_dark_oak_log")
    for j in (-4,-3):
        b.set(a,72,z+j,"stripped_spruce_log[axis=z]")
        b.fill(a,73,z+j,a,74,z+j,PAPER)
        b.set(a,76,z+j,PAPER)
    # 南端假扇只施贴面，扇后为实板。波浪门纹、屉心和板色不详。
    for h in range(71,75):
        b.set(a,h,z-1,"stripped_spruce_wood")
        b.set(a-1,h,z-1,"spruce_trapdoor[open=true,facing=west]")
    b.set(a,76,z-6,PAPER)


def _shende_screens(b,x,z):
    """自前卷入佛堂。003-5 表六、017-12 图63、008-18 图69。"""
    _shende_silk(b,x+8,z,"含清",south=True)
    _shende_silk(b,x+8,z-7,"仁恩申慕",south=True)
    # 东侧一线仍用隔扇，未将正月拟换的大玻璃误当完工。看戏处的北侧口可绕进书屋。
    a=x+12
    for j in range(-6,0):
        v=z+j
        b.set(a,71,v,BEAM)
        b.set(a,72,v,"mangrove_planks")
        b.fill(a,73,v,a,74,v,"green_stained_glass_pane")
        b.set(a,75,v,"stripped_dark_oak_log[axis=z]")
        b.set(a,76,v,PAPER)
        b.set(a,77,v,BEAM)
        if j in (-5,-2):
            b.fill(a,71,v,a,76,v,"stripped_dark_oak_log")
    # 明间东缝栏杆罩。后内柱至中柱间两段短腿，中有口，通向两道橱之间。
    a=x+4
    b.fill(a,75,z-6,a,75,z-1,"stripped_spruce_log[axis=z]")
    b.fill(a,76,z-6,a,76,z-1,"spruce_fence")
    b.fill(a,77,z-6,a,77,z-1,BEAM)
    for j,d in ((-6,"north"),(-1,"south")):
        b.set(a,71,z+j,RAIL)
        b.set(a,72,z+j,"dark_oak_slab")
        b.set(a,74,z+j,"spruce_stairs[facing="+d+",half=top]")
        v=z+j+(1 if j==-6 else -1)
        b.fill(a,71,v,a,72,v,"stripped_dark_oak_log")
        b.set(a,73,v,"dark_oak_slab")
        b.set(a,74,v,"dark_oak_slab[type=top]")


def _shende_north_bed(b,x,z):
    """样008-18后金柱下明间连东次间，南缘齐平。样003-5独立床罩不平移至此。"""
    # 两间北窗。旧外檐有第二层檐柱，窗不另向外推进，室内能透过窗看到后廊。
    for q in range(-3,12):
        a=x+q
        b.fill(a,71,z-21,a,77,z-21,BEAM)
        if q==4:
            b.fill(a,71,z-21,a,77,z-21,POST)
        elif q in (-2,0,2,6,8,10):
            b.fill(a,73,z-21,a,75,z-21,"white_stained_glass")
            b.set(a,76,z-21,"spruce_trapdoor[open=true,facing=south]")
        else:
            # 008-18 两开间各见两道短枨，三段透光。木色和屉心用材取意。
            b.fill(a,73,z-21,a,75,z-21,"stripped_spruce_wood" if q in (-1,1,7,9) else PAPER)
            b.set(a,76,z-21,RAIL)
        b.fill(a,71,z-20,a,71,z-18,WOOD)
        # 北窗床前沿同线，在两端及中柱对面留足。牙板和足的做法为拟。
        if q in (-3,4,11):
            b.set(a,71,z-18,"stripped_dark_oak_log")
        elif q in (-2,3,5,10):
            side="west" if q in (-2,5) else "east"
            b.set(a,71,z-18,"dark_oak_stairs[half=top,facing="+side+"]")
        else:
            b.set(a,71,z-18,"dark_oak_slab[type=top]")
        if q not in (-3,4,11):
            b.fill(a,72,z-20,a,72,z-19,"green_carpet")
        if q in (-3,11):
            b.fill(a,72,z-20,a,72,z-18,"dark_oak_slab")
            b.set(a,72,z-20,BEAM)
        if q in (-2,10):
            b.set(a,72,z-20,"birch_slab")
    _tablet(b,x,76,z-21,"天光雲影")


def _shende_north_frames186(b,x,z):
    """008-18 后卷两段窗下座床。取柱线、床沿和侧框落点，细格与床围高度推拟。"""
    # 后金柱间各两根窗梃，分三档。低处保持通透，屉头小格贴在原内皮，不碰明间匾。
    for u in (x,x+8):
        b.fill(u-3,72,z-21,u+3,72,z-21,"stripped_dark_oak_log[axis=x]")
        for i in (-2,0,2):
            b.set(u+i,75,z-20,"oak_trapdoor[open=true,facing=south]")
    # 明间东金柱下按七月准底的短双线收边，两床共前沿，分缝只做低木，不接高罩。
    b.fill(x+4,71,z-20,x+4,71,z-19,"stripped_dark_oak_log[axis=z]")
    b.fill(x+4,72,z-20,x+4,72,z-19,"dark_oak_slab")
    # 东次间床沿与东梢北夹门的门楣相交。北侧短框止于此，长段梃南移到自身中部。
    a=x+12
    b.fill(a,71,z-18,a,76,z-18,"stripped_dark_oak_log")
    b.fill(a,73,z-17,a,75,z-17,PAPER)
    b.fill(a,73,z-16,a,75,z-16,"stripped_spruce_wood")


def _shende_east_room(b,x,z):
    """东梢以后进中柱为界。七月准底的八方罩、夹道、床北双扇，床围参七年样。"""
    # 008-18 北过道向东出山门。西端紧挨座床，图上是有边框的短隔断，
    # 未见如东山门一般的开扇。这里取合扇，屉心依邻窗拟。不套七年旧门口。
    b.fill(x+12,71,z-20,x+12,77,z-14,BEAM)
    b.fill(x+12,72,z-20,x+12,72,z-19,"stripped_dark_oak_log[axis=z]")
    b.fill(x+12,73,z-20,x+12,75,z-19,PAPER)
    b.fill(x+12,76,z-20,x+12,76,z-19,"stripped_spruce_log[axis=z]")
    for j in (-18,-17,-16,-15):
        b.fill(x+12,73,z+j,x+12,75,z+j,PAPER if j!=-17 else "stripped_spruce_wood")
    b.fill(x+13,71,z-20,x+19,76,z-14,"air")
    b.fill(x+14,71,z-18,x+14,77,z-14,BEAM)
    b.fill(x+14,71,z-14,x+19,77,z-14,BEAM)
    b.fill(x+14,71,z-18,x+19,77,z-18,BEAM)
    # 008-18 床北双扇向北启。贴西壁的窄夹道另设两道小门，可独立关闭。
    # 以原生两格门配上槛与横披。夹道南门门轴在图上近床柱，北门就东侧框。
    for i,j,side in ((13,-18,"right"),(13,-14,"right"),
                     (16,-18,"left"),(17,-18,"right")):
        for k,part in enumerate(("lower","upper")):
            b.set(x+i,71+k,z+j,f"spruce_door[facing=north,half={part},hinge={side},open=true]")
        # 双门内紧接半阶足踏。门上槛收至上半格，进退净高均至少两格。
        b.set(x+i,73,z+j,"dark_oak_slab[type=top]" if i!=13 else "stripped_dark_oak_log[axis=x]")
        b.set(x+i,74,z+j,"birch_trapdoor[open=true,facing=north]")
        if i==13:
            b.fill(x+i,75,z+j,x+i,77,z+j,BEAM)
    for i in (15,18):
        b.fill(x+i,71,z-18,x+i,74,z-18,"stripped_dark_oak_log")
    for i in range(14,20):
        b.set(x+i,75,z-18,"stripped_spruce_log[axis=x]")
        if i!=14:b.set(x+i,76,z-18,PAPER if i in (16,17) else "mangrove_fence")
    # 003-5 大床八尺三寸、五尺八寸。五格内并铺，北沿留脚踏。榻头的帷褥属推拟。
    b.fill(x+15,71,z-17,x+19,71,z-17,"spruce_slab")
    b.fill(x+15,75,z-17,x+19,75,z-15,"stripped_birch_wood")
    for i in (15,19):
        a=x+i
        b.fill(a,71,z-16,a,74,z-16,"stripped_spruce_wood")
        b.fill(a,71,z-15,a,73,z-15,"red_wool")
        b.fill(a,74,z-15,a,74,z-15,BEAM)
        b.set(a,74,z-17,"dark_oak_stairs[half=top,facing=south]")
        b.fill(a,75,z-17,a,75,z-15,"stripped_dark_oak_log[axis=z]")
    for i in (16,17,18):
        a=x+i
        b.set(a,74,z-17,"mangrove_trapdoor[half=top,facing=south]")
        b.set(a,74,z-15,"mangrove_slab[type=top]")
        b.set(a,72,z-14,"stripped_spruce_log[axis=x]")
        b.set(a,73,z-14,"red_terracotta")
        if i!=18:
            for j,part in ((-15,"head"),(-16,"foot")):
                b.set(a,71,z+j,"red_bed[facing=south,part="+part+"]")
        else:
            b.fill(a,71,z-16,a,71,z-15,WOOD)
            b.set(a,72,z-16,"red_carpet")
            b.set(a,72,z-15,"birch_slab")
    _lamp(b,x+16,71,z-20,5)
    # 迎门床七年样作曲尺，九年正月传旨挪安，七月样未画出坐床边线。
    # 保留东窗下的短折和窄扶手，不占西口。褥、引枕及床沿颜色随用途拟定。
    b.fill(x+14,71,z-13,x+19,71,z-12,"stripped_spruce_log[axis=x]")
    b.fill(x+18,71,z-11,x+19,71,z-8,"stripped_spruce_log[axis=z]")
    b.fill(x+15,72,z-13,x+18,72,z-12,"red_carpet")
    b.fill(x+18,72,z-11,x+19,72,z-9,"red_carpet")
    b.fill(x+19,72,z-13,x+19,72,z-12,"birch_slab")
    b.fill(x+14,72,z-13,x+14,72,z-12,RAIL)
    b.fill(x+18,72,z-8,x+19,72,z-8,RAIL)
    b.fill(x+19,72,z-11,x+19,72,z-9,"dark_oak_trapdoor[open=true,facing=west]")
    for i,j in ((14,-12),(18,-8)):
        b.set(x+i,73,z+j,"spruce_trapdoor[half=bottom,facing=south]")
    b.fill(x+16,73,z-14,x+18,74,z-14,"red_terracotta")
    for i in (15,19):b.fill(x+i,73,z-14,x+i,74,z-14,"stripped_mangrove_log")
    b.fill(x+14,75,z-14,x+19,75,z-14,"stripped_spruce_log[axis=x]")
    _tablet(b,x+16,76,z-14,"福壽仁恩")
    _shende_octagon(b,x+16,z-7)


def _shende_octagon(b,x,z):
    """八方罩设于后内柱缝，过罩转入西侧夹道。低顶取正月旨意，降幅未详。"""
    # 008-18 平面两侧向内折，中口稍向北退。罩腿的薄边及上下斜收以半阶拟合。
    for s in (-1,1):
        q=x+s*3
        b.fill(q,71,z,q,77,z,"stripped_dark_oak_log")
        b.fill(q,72,z,q,74,z,"mangrove_fence")
        a=x+s*2
        d="east" if s>0 else "west"
        b.fill(a,71,z,a,75,z,BEAM)
        b.fill(a,72,z,a,74,z,"spruce_trapdoor[open=true,facing="+
               ("west" if s>0 else "east")+"]")
        b.set(a,71,z,"spruce_stairs[facing="+d+"]")
        b.set(a,75,z,"spruce_stairs[half=top,facing="+d+"]")
    # 横披分三段，细棂在室内侧。西面仍用原隔扇，不装正月拟换的大玻璃。
    b.fill(x-1,71,z,x+1,75,z,"air")
    b.fill(x-1,75,z-1,x+1,75,z-1,"dark_oak_slab[type=top]")
    b.fill(x-2,76,z-1,x+2,76,z-1,"stripped_spruce_log[axis=x]")
    b.fill(x-3,77,z,x+3,77,z,BEAM)
    for i in range(-2,3):
        b.set(x+i,76,z,"birch_trapdoor[open=true,facing=north]" if i%2==0 else BEAM)
    # 屋顶之内另收两小间的顶阁。两间各作一周木边和浅色板心，不另设仙楼。
    for j in (-6,1):
        b.fill(x-3,77,z+j,x+3,77,z+j+5,"stripped_birch_wood")
        for a in (-3,3):
            b.fill(x+a,77,z+j,x+a,77,z+j+5,"stripped_spruce_log[axis=z]")
        for h in (j,j+5):
            b.fill(x-2,77,z+h,x+2,77,z+h,"stripped_spruce_log[axis=x]")
    # 西缝旧隔断在与中柱相接处应封口，东面绕过影壁转向南门。
    b.fill(x-4,71,z+6,x-4,77,z+6,BEAM)
    b.fill(x-4,73,z+6,x-4,75,z+6,PAPER)
    b.set(x+3,76,z-4,"lantern[hanging=true]")
    b.set(x-2,76,z+3,"lantern[hanging=true]")


def _shende_side_windows(b,x,z):
    """按九年七月地盘收束东西山窗。西梢上下场照旧，东山门只在寝室以北。"""
    # 旧三卷交界留有横向缺口，西梢临窗床和东梢影壁也不能直接作山门。
    for side in (-1,1):
        a=x+20*side
        for j in range(-20,22):
            if side<0 and 8<=j:continue
            if j in (-14,-7,0,7,15):
                b.fill(a,71,z+j,a,77,z+j,POST)
                continue
            if side<0 and -7<j<7:
                # 样008-18底图和上贴，西山梯旁与床旁各一间，两间各见两道短梃。
                # 梯井和床上沿同一排柱开窗，层板处单独封边，不能让通层山窗盖掉仙楼上窗。
                light="stripped_spruce_wood" if abs(j) in (2,5) else PAPER
                b.set(a,71,z+j,"polished_andesite")
                b.set(a,72,z+j,"stripped_spruce_log[axis=z]")
                b.set(a,73,z+j,light)
                b.set(a,74,z+j,"stripped_dark_oak_log[axis=z]")
                b.fill(a,75,z+j,a,76,z+j,light)
                b.set(a,77,z+j,BEAM)
                continue
            b.fill(a,71,z+j,a,72,z+j,"polished_andesite")
            b.fill(a,73,z+j,a,75,z+j,PAPER)
            b.set(a,76,z+j,"mangrove_planks")
            b.set(a,77,z+j,BEAM)
            if abs(j)%7 in (2,5):
                b.fill(a,73,z+j,a,75,z+j,"stripped_spruce_wood")
            if side<0 and j<-4:
                b.fill(a,74,z+j,a,74,z+j,BEAM)
                b.fill(a,75,z+j,a,76,z+j,PAPER if j%2 else "stripped_spruce_wood")
    # 东山北端板门，门外一转便入北廊。寝床一段的支摘窗内设背板。
    a=x+20
    b.fill(a,71,z-20,a,74,z-19,"air")
    b.fill(a,71,z-18,a,76,z-18,BEAM)
    b.fill(a,75,z-20,a,75,z-19,BEAM)
    b.fill(a+1,71,z-18,a+1,74,z-18,"spruce_trapdoor[open=true,facing=south]")
    b.fill(a,71,z-17,a,75,z-15,"stripped_spruce_wood")
    b.fill(a+1,73,z-17,a+1,75,z-15,PAPER)
    for j in (-17,-15):
        b.fill(a+1,73,z+j,a+1,75,z+j,"spruce_trapdoor[open=true,facing=east]")
    b.set(a+1,72,z-16,"dark_oak_slab[type=top]")


def _shende_east_joinery(b,x,z):
    """东寝东山单扇、门内影壁及前两间山窗。以样008-18的柱间为准。"""
    a=x+20
    # 六年红线影壁、七年墨线、九年七月短折仍在。自东山向西，
    # 尽头回南。木心遮视，回头薄板只贴本面，保留西边绕行口。
    u,v=x+18,z-3
    b.fill(u,71,v,u,75,v,"stripped_dark_oak_log")
    b.fill(u+1,72,v,u+1,74,v,"stripped_spruce_wood")
    b.fill(u,75,v,u+1,75,v,"stripped_dark_oak_log[axis=x]")
    for h in range(71,76):
        wood="spruce" if 72<=h<=74 else "dark_oak"
        b.set(u,h,v+1,wood+"_trapdoor[open=true,facing=south]")
    # 003-5改开门，017-12的双向斜线不与七月样叠加。东山门以北为枢，
    # 向东外启。收掉旧贴在床后隔墙外的南侧高扇。门轴让原通行格，
    # 单扇按床北小门规格，门上留亮，门高、屉心均为方格折算。
    b.fill(a+1,71,z-18,a+1,74,z-18,"air")
    b.fill(a,71,z-19,a,74,z-19,"stripped_dark_oak_log")
    for h,part in enumerate(("lower","upper"),71):
        b.set(a,h,z-20,f"spruce_door[facing=east,half={part},hinge=left,open=true]")
    b.set(a,73,z-20,"dark_oak_slab[type=top]")
    b.set(a,74,z-20,"birch_trapdoor[open=true,facing=east]")
    b.fill(a,75,z-20,a,75,z-19,"stripped_spruce_log[axis=z]")
    # 前卷柱距在格网上为八、七格。各自从上一根柱起算两梃，
    # 不跨过曲尺床北端的柱子沿用全殿的七格余数。
    for lo,hi in ((7,15),(15,22)):
        stems={lo+round((hi-lo)*i/3) for i in (1,2)}
        for j in range(lo+1,hi):
            b.fill(a,73,z+j,a,75,z+j,"stripped_spruce_wood" if j in stems else PAPER)


def _shende_east_finish169(b,x,z):
    """样008-18东梢。顺旧门轴做平槛与床围，影壁头接山窗梃。"""
    cross = "stripped_dark_oak_log[axis=x]"
    fore = "stripped_dark_oak_log[axis=z]"
    post = "stripped_dark_oak_log"
    # 床西两小门、床北双扇、东山北端一扇。只改脚下木槛，不写门扇和床前半级。
    for i,j in ((13,-18),(13,-14),(16,-18),(17,-18)):
        b.set(x+i,70,z+j,cross)
    b.set(x+20,70,z-20,fore)
    # 大床的西隔与南隔连续，西夹道在床围以外。顺门头补接低顶，板心、木边属拟。
    b.fill(x+13,77,z-17,x+13,77,z-15,"stripped_spruce_log[axis=z]")
    for j in (-18,-14):
        b.fill(x+14,71,z+j,x+14,74,z+j,post)
    for y in (72,75):
        b.fill(x+14,y,z-17,x+14,y,z-15,fore)
    b.fill(x+14,73,z-17,x+14,74,z-15,"stripped_spruce_wood")
    b.fill(x+15,72,z-14,x+19,72,z-14,cross)
    b.fill(x+16,73,z-14,x+18,74,z-14,"mangrove_planks")
    b.fill(x+14,75,z-14,x+19,75,z-14,cross)
    # 七年曲尺床横肢题进深二尺。仅将直段前沿退半格，两端扶手和东窗下转角不换位。
    for i in (15,16,17):
        b.set(x+i,72,z-12,"air")
        b.set(x+i,71,z-12,"spruce_stairs[facing=north]")
    # 罩中段北退。两斜肩接回横披，罩下不加地上槛。
    b.fill(x+13,70,z-7,x+19,70,z-7,cross)
    for i in (14,18):
        b.set(x+i,75,z-8,"spruce_slab[type=top]")
    # 东山两梃之一与影壁齐。原窗心穿入板头，南梃北移一格，旧短折、门洞均不动。
    b.fill(x+20,73,z-2,x+20,75,z-2,PAPER)
    b.fill(x+20,73,z-3,x+20,75,z-3,post)
    b.fill(x+18,71,z-3,x+19,71,z-3,cross)
    # 中柱缝门旁方窗，保留两格门和西侧绕行。
    b.fill(x+13,72,z,x+16,72,z,cross)
    b.fill(x+16,73,z,x+16,75,z,post)
    b.fill(x+19,71,z,x+19,75,z,post)
    b.fill(x+16,75,z,x+19,75,z,cross)
    b.fill(x+17,70,z,x+18,70,z,cross)


def _shende_pit_lids(b,x,z):
    """005-4 黄签爐坑。003-5 和 008-18 见两大一小，沿廊铺平，不作上下场踏跺。"""
    # 咸丰七年图随附比例尺折约三格、两格。下衬、压边与顺着图中排线的板盖为推拟。
    # 用上半活板与廊地齐平，留整格外沿。不向台基以下虚接火道。
    for i,j,n in ((-23,2,3),(21,-12,3),(21,19,2)):
        a,c=x+i,z+j
        for k in range(n):
            u=a+k
            b.fill(u,69,c,u,69,c+n-1,"polished_blackstone_bricks")
            if k==1:
                b.fill(u,70,c,u,70,c+n-1,"dark_oak_trapdoor[half=top,facing=west]")
                if n==3:b.set(u,70,c+1,"spruce_trapdoor[half=top,facing=west]")
            else:
                b.fill(u,70,c,u,70,c+n-1,"stripped_dark_oak_log[axis=z]")


def _shende_court_edge(b,x):
    """样011-3三室北缘。西山线前出，东山线后收，再向两墙折北。"""
    # 低脚贴着石阶两旁，不将无踏步符号的图解读成台阶实数。
    # 中室北缘最突出，留三格正路。两厢外侧不作完全对称。
    for off,dz,top in (
        (-5,-5,2),(-4,-6,2),(-3,-6,1),(-2,-6,1),
        (2,-5,1),(3,-6,1),(4,-6,2),(5,-5,2),
        (-16,-4,1),(-15,-4,2),(-14,-4,2),(-21,-5,2),(-20,-5,1),
        (14,-2,2),(15,-2,1),(16,-2,1),(20,-2,1),(21,-2,2),
        (-7,0,1),(-8,1,1),(-9,1,2),(-10,1,1),(-11,1,1),
        (7,1,1),(8,1,2),(9,1,1),(10,1,1),(11,1,1),(12,1,2),(13,1,1),(14,1,1)):
        a=x+off
        c=2128+dz
        if any(b.get(a,h,c) not in (None,"air") for h in range(69,71)):continue
        if b.get(a,68,c)==PATH:continue
        b.set(a,68,c,"tuff")
        if top==2:
            b.set(a,69,c,"andesite")
            b.set(a,70,c,"cobblestone_slab")
        else:
            b.set(a,69,c,"andesite_slab")


def _dexin_room(b,x):
    """样010-2、010-3、011-3。南廊居中的得心虚妙分三档，北面另见横线。"""
    # 正段用三间屋的梁架替过此处廊顶。柱间三、四、三格，南两侧横穿廊道。
    b.fill(x-5,70,2131,x+5,77,2136,"air")
    hall(b,x,69,2130,11,10,bays=3,style="study",roof="xie",base=1,h=7,overhang=2,interior=False)
    for s in (-1,1):
        u=x+5*s
        b.fill(u,70,2133,u,73,2134,"air")
        b.fill(u,74,2133,u,74,2134,"stripped_dark_oak_log[axis=z]")
        b.fill(u,69,2133,u,69,2134,WOOD)
        # 临石一面取窄廊，门窗退至第二条横线，明间通院，碧窗和灯位均拟。
        for i in (2,5):
            a=x+s*i
            b.set(a,70,2128,EDGE)
            b.fill(a,71,2128,a,74,2128,"stripped_dark_oak_log")
            b.fill(a,75,2126,a,75,2128,"dark_oak_log[axis=z]")
        for i in (3,4):
            a=x+s*i
            b.fill(a,70,2126,a,73,2126,"air")
            b.set(a,70,2128,BEAM)
            b.set(a,71,2128,"stripped_spruce_log[axis=x]")
            b.fill(a,72,2128,a,73,2128,PAPER)
            b.set(a,74,2128,"spruce_trapdoor[open=true,facing=south]")
        b.set(u,71,2127,"white_stained_glass_pane")
        b.fill(u,72,2127,u,73,2127,PAPER)
        b.set(x+s*3,74,2130,"lantern[hanging=true]")
        b.fill(x+s*2,75,2124,x+s*2,75,2126,"dark_oak_log[axis=z]")
    b.fill(x-1,74,2128,x+1,74,2128,"stripped_spruce_log[axis=x]")
    b.fill(x-4,75,2128,x+4,75,2128,"dark_oak_log[axis=x]")
    b.fill(x-4,75,2130,x+4,75,2130,"dark_oak_log[axis=x]")
    _tablet(b,x,74,2124,"得心虛妙","north")


def _shende_south_links(b):
    """样011-3、010-3。峭碧与得心虚妙、得心虚妙与昭吟镜之间各分三档。"""
    # 保留现有室宽，以山面为两端。不在离山墙一格的地方另起柱架。
    # 两面檐柱相对，牵梁接到原沿檐枋；中间两行仍可横穿三室。
    for old,axes in (((1212,1218),(1211,1214,1216,1219)),
                     ((1230,1236),(1229,1232,1236,1239))):
        for a in old:
            if a in axes:continue
            for c in (2132,2136):b.fill(a,70,c,a,73,c,"air")
            b.fill(a,73,2133,a,74,2135,"air")
        for a in (axes[0],axes[-1]):
            # 柱随门口立在两侧。南角用屋身原柱，不越入穿堂。
            b.set(a,70,2132,EDGE)
            b.fill(a,71,2132,a,72,2132,"stripped_warped_stem")
            b.set(a,73,2132,TEAL)
            b.set(a,74,2132,"dark_oak_log[axis=x]")
        for a in axes[1:-1]:
            for c in (2132,2136):
                b.set(a,70,c,EDGE)
                b.fill(a,71,c,a,72,c,POST)
                b.set(a,73,c,TEAL)
            b.fill(a,74,2133,a,74,2135,"dark_oak_log[axis=z]")
            b.set(a,73,2133,"dark_oak_stairs[half=top,facing=north]")
            b.set(a,73,2135,"dark_oak_stairs[half=top,facing=south]")
            # 沿用原灯数，移到新梁下。
            b.set(a,73,2134,"lantern[hanging=true]")


def _shende_side_frames(b):
    """样010-2、010-3、011-3。廊止于两室山面，西室三档，东室单档。"""
    # 叠画通廊后，西次间和两室中线还留着廊的穿梁、柱头。
    # 按两室原柱线收梁。横枋在南端接住原灯，贴山过口仍走原来两格。
    for x,axes in ((1206,(1201,1204,1208,1211)),(1242,(1239,1245))):
        for a,c in zip(axes,axes[1:]):
            b.fill(a+1,74,2132,c-1,74,2132,"air")
            b.fill(a+1,74,2134,c-1,74,2134,"stripped_spruce_log[axis=x]")
        b.fill(x,73,2132,x,73,2133,"air")
        b.set(x,74,2133,"air")
        b.set(x,73,2136,"air")
        # 穿口两侧依现有柱色、门楣与廊下托木概括，不落隔扇或罩腿。
        for a in (axes[0],axes[-1]):
            b.set(a,70,2132,EDGE)
            b.fill(a,71,2132,a,72,2132,"stripped_warped_stem")
            b.set(a,73,2132,TEAL)
            for z,face in ((2133,"north"),(2134,"south")):
                b.set(a,73,z,f"dark_oak_stairs[half=top,facing={face}]")
    # 西廊东檐旧线伸入峭碧西窗内，退到北檐。两缝短托随原梁，不分隔通行面。
    b.fill(1202,74,2129,1202,74,2131,"air")
    b.set(1202,74,2133,"air")
    for a in (1204,1208):
        b.set(a,73,2129,"dark_oak_stairs[half=top,facing=north]")
        b.set(a,73,2134,"dark_oak_stairs[half=top,facing=south]")


def _shende_side_rooms(b):
    """样010-2、010-3与011-3。南廊北出两小室，峭碧画三格，昭吟镜较窄。"""
    # 以慎德堂五间的柱距对比。两小室仍接南廊，廊行线从室南端横过。
    # 西室进深七格，三档三、四、三。东室进深五格，一档六格。
    for x,w,z,d,n in ((1206,5,2131,8,3),(1242,3,2132,6,1)):
        hall(b,x,69,z,2*w+1,d,bays=n,style="study",roof="juan",
             base=1,h=6,overhang=1,interior=False)
        # 南廊两个穿口只在廊宽内落梁。墙脚覆木，与房内地板齐平。
        for a in (x-w,x+w):
            b.fill(a,70,2133,a,73,2134,"air")
            b.fill(a,74,2133,a,74,2134,"stripped_spruce_log[axis=z]")
            b.fill(a,69,2133,a,69,2134,WOOD)
        # 北面两旁作槛窗，中留洞口。石脚随山石高低，窗式、台阶及通院开口为拟。
        c=2136-d
        b.fill(x-1,68,c-2,x+1,68,c-2,EDGE)
        for s in (-1,1):
            for i in ((3,4) if n==3 else (2,)):
                a=x+i*s
                b.set(a,70,c,STONE)
                b.set(a,71,c,"stripped_dark_oak_log[axis=x]")
                # 西室成对纸窗，东室一格窄窗以整扇代半悬窗片，均收在槛与横楣间。
                # 窗式为推拟，不在内侧人头高度横挑窗板。
                b.set(a,72,c,PAPER if n==3 else "birch_trapdoor[open=true,facing=south]")
                b.set(a,73,c,"stripped_spruce_log[axis=x]")
            if n==3:
                # 山石贴在窗下，照对景收低，不封正中的缝。
                b.fill(x+s*4,68,c-1,x+s*w,68,c-1,"tuff")
                b.set(x+s*3,70,c-1,"andesite_slab")
                b.set(x+s*4,70,c-1,"tuff")
        b.fill(x-1,70,c,x+1,72,c,"air")
        b.fill(x-1,73,c,x+1,73,c,"stripped_spruce_log[axis=x]")


def _shende_turn(b,x,z):
    """样008-18，仙楼上层铺至南隔，梯在中进后半。圆梯以四向木阶近似。"""
    # 梯南到镜背之前为楼上前半间。楼下西窗床及东面方窗上只设薄楼板。
    b.fill(x-19,74,z-20,x-13,74,z-1,WOOD)
    b.fill(x-19,74,z,x-13,74,z+5,"spruce_slab[type=top]")
    b.fill(x-19,75,z-20,x-13,77,z+5,"air")
    # 楼板与梁在梯井四边截齐。轴在东、西柱缝正中，距后内柱三格。
    u,v=x-16,z-4
    b.fill(u-2,71,v-2,u+2,74,v+2,"air")
    for i in range(-2,3):
        for j in (-3,3):
            b.set(u+i,74,v+j,"stripped_dark_oak_log[axis=x]")
            b.set(u+i,75,v+j,"dark_oak_fence")
        b.set(u-3,75,v+i,"dark_oak_fence")
        if i>0:b.set(u+3,75,v+i,"spruce_trapdoor[open=true,facing=east]")
    # 样008-11、017-12明确座前题名。七月008-18仍有横隔和中点座形，
    # 座朝南，阶井北缘内收一格。两旁槛屉和手靠为拟，不续挂正月旧额。
    # 井口以北留一格回身地，沿东侧踏上即可到座前。两旁用短栏护井。
    b.fill(u-1,74,v-2,u+2,74,v-1,"spruce_slab[type=top]")
    b.set(u+2,75,v-2,"dark_oak_fence")
    b.set(u-1,75,v-1,"dark_oak_fence")
    b.fill(u-1,75,v-2,u+1,75,v-2,"stripped_dark_oak_log[axis=x]")
    b.fill(u-1,75,v-3,u+1,75,v-3,"stripped_spruce_log[axis=x]")
    for s in (-1,1):
        b.fill(u+s,76,v-3,u+s,77,v-3,"stripped_dark_oak_log")
        b.set(u+2*s,76,v-3,PAPER)
        b.set(u+2*s,77,v-3,"dark_oak_slab[type=top]")
        b.set(u+s,76,v-2,"mangrove_slab")
    b.set(u,76,v-3,"red_terracotta")
    b.set(u,77,v-3,"stripped_spruce_log[axis=x]")
    b.set(u,76,v-2,"yellow_carpet")
    # 梯下从东北入，依次向西、南、东、北升。东北转角的东边留楼下通床的线。
    # 四级之间的转脚靠井心递升，外侧的高踏留出底层穿行净高。
    for i,j,h,d in ((1,-2,71,"west"),(-2,-1,72,"south"),
                    (-1,2,73,"east"),(2,1,74,"north")):
        b.set(u+i,h,v+j,"spruce_stairs[facing="+d+"]")
    b.fill(u-2,71,v-2,u,71,v-2,WOOD)
    b.fill(u-2,71,v,u-2,72,v+2,WOOD)
    b.fill(u,73,v+2,u+2,73,v+2,"spruce_slab[type=top]")
    b.set(u+2,74,v,WOOD)
    # 井心和矮栏随踏步收转。方踏数、转向、扶手与轴饰未见立样，均为可游转译。
    for i,j,h in ((1,-1,71),(0,-1,71),(-1,-1,71),(-1,0,72),
                  (-1,1,72),(0,1,73),(1,1,73),(1,0,74)):
        b.fill(u+i,71,v+j,u+i,h,v+j,"stripped_spruce_wood")
        b.set(u+i,h+1,v+j,"dark_oak_fence")
    b.fill(u,71,v,u,75,v,"stripped_dark_oak_log")
    b.set(u,76,v,"spruce_slab")


def _shende_lower(b,u,z):
    """卷1第144页图69翻揭后露出的底图，东为两樘半圆窗夹隔扇。"""
    # 北床横至两山内侧，罩线在后窗至后进中柱约三分之一处。保留南面回身地。
    _couch(b,u,71,z-19,3,"red")
    for sign in (-1,1):
        a=u+sign*3
        b.fill(a,71,z-18,a,73,z-18,"stripped_dark_oak_log")
        b.fill(a-sign,71,z-18,a-sign,73,z-18,"mangrove_fence")
        b.set(a-sign,72,z-18,"spruce_trapdoor[open=true,facing=south]")
        # 另道栏杆罩在中柱缝。上下两层各有一罩，下层不与楼上瓶形口混用。
        b.set(a,71,z-14,"dark_oak_fence")
        b.set(a,72,z-14,"dark_oak_slab")
        b.set(a-sign,71,z-14,"stripped_dark_oak_log")
        b.set(a-sign,72,z-14,"spruce_slab")
        b.set(a,73,z-14,"dark_oak_stairs[half=top,facing="+("east" if sign<0 else "west")+"]")
        b.set(a-sign,73,z-14,"spruce_slab[type=top]")
    b.fill(u-1,73,z-18,u+1,73,z-18,"dark_oak_slab[type=top]")
    b.fill(u-1,73,z-14,u+1,73,z-14,"spruce_slab[type=top]")
    # 图69底图梯东另有一排细格，端框在柱内，两处短枨。
    # 仅按闭合隔断解。南邻西窗床对面的玻璃方窗另做，不开梯侧门。
    a=u+4
    for j in range(-6,0):
        b.set(a,71,z+j,"stripped_dark_oak_log[axis=z]")
        b.fill(a,72,z+j,a,73,z+j,"stripped_spruce_wood" if j in (-5,-2) else PAPER)
        b.set(a,74,z+j,"stripped_spruce_log[axis=z]")
    # 两半圆窗夹隔扇。薄扇各贴门口一边，窗顶收半格。开启状态推拟。
    b.fill(a,71,z-20,a,73,z-8,BEAM)
    for mid in (z-19,z-11):
        b.fill(a,72,mid-1,a,72,mid+1,"white_stained_glass")
        b.set(a,73,mid,"white_stained_glass")
        for side,d in ((-1,"north"),(1,"south")):
            b.set(a,73,mid+side,"spruce_stairs[half=top,facing="+d+"]")
            b.set(a,71,mid+side,"stripped_spruce_log[axis=z]")
        b.set(a,71,mid,"dark_oak_slab[type=top]")
    b.fill(a,71,z-16,a,73,z-13,"air")
    for j,d in ((-16,"south"),(-13,"north")):
        b.set(a,71,z+j,"dark_oak_trapdoor[open=true,facing="+d+"]")
        b.set(a,72,z+j,"birch_trapdoor[open=true,facing="+d+"]")
        b.set(a,73,z+j,"dark_oak_trapdoor[open=true,facing="+d+"]")
    b.fill(a,73,z-15,a,73,z-14,"spruce_slab[type=top]")


def _shende_upper(b,x,z):
    """样008-18 西梢仙楼揭帖。后进瓶形罩内为栏杆罩，东隔墙临西次间。"""
    # 揭帖北窗间有两道短枨。层板接到北窗下，坐床与落地床罩只在楼下。
    for q in range(-19,-12):
        b.set(x+q,75,z-21,"stripped_spruce_log[axis=x]")
        b.set(x+q,76,z-21,"stripped_spruce_wood" if q in (-17,-15) else PAPER)
    # 两小窗夹长方窗置于东缝同一层，取消窗后遮光的重墙。
    # 后进、中进后半和前半分段。中进南段下安栏杆，内侧仍有梯井护栏。
    a=x-12
    b.fill(a,75,z-20,a,77,z+5,BEAM)
    # 样008-18上贴，北至后内柱间三窗心约在二、五、八格，南窗止于瓶形罩北。
    for center,r in ((-19,0),(-16,1),(-13,0),(-4,1),(3,2)):
        for d in range(-r,r+1):
            v=z+center+d
            if center==3:
                b.set(a,75,v,"dark_oak_fence")
            else:
                b.set(a,75,v,"stripped_spruce_log[axis=z]")
            # 中进前半的方窗居栏杆上。图69上贴窗边两短横之间约占半间，窗心不插栏柱。
            jamb=center==3 and abs(d)==2
            b.set(a,76,v,"stripped_spruce_wood" if jamb else "light_blue_stained_glass")
            # 毗卢帽只标中昂、两端低收，线脚和色彩取意。
            if d:
                side="south" if d<0 else "north"
                b.set(a,77,v,"spruce_stairs[facing="+side+"]")
            else:
                b.set(a,77,v,"stripped_spruce_wood")
    # 008-18 图69，第146页第5项。瓶口以北另有栏杆罩，中柱间两端短栏，
    # 并非三格高的实壁。低栏上留视线，东西接枋，罩下可穿。栏高和收头为拟。
    b.fill(x-19,77,z-14,x-13,77,z-14,"spruce_slab[type=top]")
    for s in (-1,1):
        u=x-16
        b.set(u+2*s,75,z-14,"stripped_dark_oak_log")
        b.set(u+3*s,75,z-14,"dark_oak_fence")
        b.set(u+2*s,76,z-14,"spruce_slab")
        side="west" if s<0 else "east"
        b.set(u+3*s,77,z-14,"dark_oak_stairs[half=top,facing="+side+"]")
    # 样011-26仙楼立面仅借栏板和成组屉心，不把旧楼下真假门照搬到七月样。
    for i in (-18,-14):
        b.set(x+i,75,z,BEAM)
        b.fill(x+i,76,z,x+i,77,z,"stripped_dark_oak_log")
    # 进深方向取前内柱至中柱之间的折点。瓶口一格，肩下两侧内收。
    # 梯上向北穿罩，过原栏杆罩再到北窗。罩身细纹、枨高为拟。
    v=z-11
    for side in (-1,1):
        u=x-16
        face="west" if side<0 else "east"
        for i in (2,3):
            b.fill(u+i*side,75,v,u+i*side,76,v,"dark_oak_fence")
            b.set(u+i*side,77,v,"stripped_spruce_log[axis=x]")
        a=u+side
        b.set(a,75,v,"dark_oak_stairs[facing="+face+"]")
        edge="east" if side<0 else "west"
        b.set(a,76,v,"spruce_trapdoor[open=true,facing="+edge+"]")
        b.set(a,77,v,"dark_oak_stairs[half=top,facing="+face+"]")
    b.set(x-16,77,v,"dark_oak_slab[type=top]")


def _shende_south_row(b):
    """慎德堂南廊背面。样011-3西五、中二、东五，前两段带廊，东段明间出台。"""
    # 依现有基福堂南排和奉三夹墙取限，两道收山与中段接缝不作新门。
    # 小室背后的横廊保留原檐，南排北檐搭接处让出既有梁头。
    keep={(x,y,z):v for z in (2136,2137) for x in range(1195,1253)
          for y in range(74,80) if (v:=b.get(x,y,z)) not in (None,"air")}
    _jifu_low_row(b,(1195,1199,1204,1209,1213,1217),2137,2145,south=(1,),porch=2)
    _jifu_low_row(b,(1218,1222,1227),2137,2145,north=(1,),south=(1,),porch=2)
    _jifu_low_row(b,(1228,1232,1237,1242,1247,1251),2137,2145,south=(2,))
    for p,v in keep.items():
        b.set(*p,v)
    # 东墙瓦帽在后序落于 X1252 Y73。东屋收山内退一格，檐下塞砌，保留原瓦口。
    b.fill(1252,69,2137,1252,69,2145,STONE)
    b.fill(1252,70,2137,1252,72,2145,"white_terracotta")
    b.fill(1252,74,2137,1252,74,2145,BEAM)
    # 两梢各三小档。利用原纵廊转角柱，补齐末部台、梁与檐，侧廊转弯仍走原柱内。
    for lo,hi in ((1195,1201),(1245,1251)):
        for x in range(lo,hi+1):
            for z in range(2132,2137):
                if b.get(x,69,z) is None:b.set(x,69,z,EDGE)
                if b.get(x,75,z) is None:b.set(x,75,z,TILE)
                if z in (2132,2136) and b.get(x,74,z) is None:
                    b.set(x,74,z,"dark_oak_log[axis=x]")
            if b.get(x,75,2131) is None:b.set(x,75,2131,"deepslate_tile_slab")
        for x in range(lo,hi+1,2):
            if x in (1201,1245):continue
            b.set(x,70,2132,EDGE)
            b.fill(x,71,2132,x,72,2132,POST)
            b.set(x,73,2132,TEAL)
            b.fill(x,74,2132,x,74,2136,"dark_oak_log[axis=z]")
    # 样011-3两端横廊接边廊。纵廊末柱收至南缘，给两山穿口让出连续两格。
    # 图不详柱头，仍循原纵枋线接后檐横枋，短托及柱脚位置为构造推算。
    for x in (1198,1250):
        b.fill(x,70,2134,x,73,2134,"air")
        b.set(x,74,2135,"dark_oak_log[axis=z]")
        b.set(x,73,2135,"dark_oak_stairs[half=top,facing=south]")
        b.set(x,70,2136,EDGE)
        b.fill(x,71,2136,x,72,2136,POST)
        b.set(x,73,2136,TEAL)
    # 中二档的东档沿用原有中线通行，横廊与门槛同高。
    b.fill(1223,69,2136,1225,69,2137,WOOD)
    # 东排西尽间可辨曲尺短隔。板、槛高及启扇按相邻用房概括。
    for x,z in ((1232,2144),(1232,2143),(1232,2142),(1233,2142),(1234,2142)):
        b.set(x,70,z,WOOD)
        b.fill(x,71,z,x,73,z,"spruce_fence")
        b.set(x,74,z,BEAM)
    b.fill(1232,70,2142,1232,74,2142,"stripped_spruce_log")
    # 夹院朝南的台沿、南北分界和旧东墙门。墙根抵南房北檐，勿越过门前小径。
    b.fill(1237,69,2146,1242,69,2147,EDGE)
    b.fill(1238,69,2148,1240,69,2148,"stone_brick_stairs[facing=north]")
    wall(b,1227,69,2146,1227,2160)
    # 路材、宽度和两侧转折依既有脚位推拟，西接南排转巷，东接夹墙原门。
    for a,c,u,v in ((1195,2153,1225,2155),(1200,2146,1202,2152),
                    (1223,2146,1225,2152),(1238,2148,1240,2155),
                    (1241,2153,1250,2155),(1235,2153,1237,2159)):
        b.fill(a,68,c,u,68,v,PATH)


def _shende_rock_returns(b):
    """南廊三室北沿。样010-2、010-3、011-3同见绕室石线，内折至横廊，外折向北。"""
    # 只续空处。沿用三室的北阶与既有峰体，不把房签作石刻。末项按半格给出拟高。
    courses = (
        # 峭碧东山外至得心虚妙西山。南侧留出廊檐下两行空地。
        (1213,2127,(3,1)), (1213,2128,(2,)),
        (1218,2124,(3,)), (1217,2125,(4,)), (1216,2126,(1,5)),
        (1217,2127,(3,)),
        # 中室东沿下收，昭吟镜退后两格，东段山脚也随之退入。
        (1230,2124,(2,)), (1231,2125,(3,)), (1231,2126,(5,1)),
        (1231,2127,(4,1)), (1231,2128,(2,1)),
        (1236,2128,(1,2,3)),
        # 两端沿旧廊内缘折北。东尽角接至东室外阶边，不占踏面。
        (1203,2116,(1,)), (1204,2118,(1,)), (1204,2120,(2,)),
        (1204,2121,(1,)), (1245,2116,(2,)), (1244,2117,(1,)),
        (1244,2121,(2,)), (1244,2122,(1,)), (1244,2127,(1,3)), (1245,2128,(1,)),
    )
    for start,z,heights in courses:
        for x,h in enumerate(heights,start):
            if any(b.get(x,y,z) is not None for y in range(68,69+(h+1)//2)):
                continue
            b.set(x,68,z,"tuff")
            for j in range(h//2):
                stone=("andesite","tuff","stone","mossy_cobblestone")[(x+2*z+j)%4]
                b.set(x,69+j,z,stone)
            if h%2:
                b.set(x,69+h//2,z,"andesite_slab" if (x+z)%3 else "cobblestone_slab")


def _shende_sill_rocks(b):
    """样010-2、010-3、011-3。三室朝院一面石纹包至檐前，收合窗脚与回折处。"""
    # 石线可据，石种、起伏、窗前低收与三处可通的中缝均为展示取舍。
    # 西室东柱前，顺现有侧石接到阶旁。中室两翼，石脚抵台沿，退窗前不占廊。
    # 东室原有五格通用阶，两端直抵槛窗，改随山脚收边，中三格仍与通口对齐。
    # 东室较西室后退两格。接上原石路末端和阶下同高的台明，保留旧路线脚高。
    b.fill(1241,68,2127,1243,68,2127,EDGE)
    foot = (
        (1208,2125,"andesite_slab"), (1208,2126,"tuff"),
        (1220,2123,"tuff"), (1221,2123,"mossy_cobblestone"),
        (1219,2124,"andesite"), (1220,2124,"stone"), (1221,2124,"tuff"),
        (1227,2123,"andesite"), (1228,2123,"stone"),
        (1227,2124,"tuff"), (1228,2124,"mossy_cobblestone"), (1229,2124,"andesite"),
        (1240,2127,"mossy_cobblestone"), (1239,2128,"tuff"),
        (1240,2128,"andesite"), (1244,2128,"tuff"),
    )
    for x,z,stone in foot:
        if b.get(x,68,z) is None:
            b.set(x,68,z,"tuff")
        b.set(x,69,z,stone)
    # 局部压到台边一格，最高止于 Y71，保留窗面与柱间视线。
    for x,z,stone in (
        (1208,2127,"cobblestone_slab"),
        (1220,2123,"andesite_slab"), (1220,2124,"tuff"), (1221,2124,"cobblestone_slab"),
        (1219,2125,"andesite_slab"), (1220,2125,"andesite"),
        (1228,2123,"cobblestone_slab"), (1227,2124,"andesite_slab"), (1229,2124,"stone"),
        (1228,2125,"andesite_slab"), (1229,2125,"tuff"),
        (1239,2128,"cobblestone_slab"), (1240,2128,"andesite_slab"),
        (1240,2129,"tuff"), (1244,2129,"andesite_slab"),
    ):
        b.set(x,70,z,stone)


def _shende(b):
    # 慎德堂，三卷五开间。晚期的西梢仙楼已能登临，东侧按七月样 008-18 保留八方罩。
    x,z = _shende_shell(b,370,804)
    # 《数字再现》咸丰九年瓷砖墁地。内檐内换冷灰整砖，周廊仍沿用旧地面。
    b.fill(x-19,70,z-20,x+19,70,z+21,"smooth_stone")
    for s in (-1,1):
        _partition(b,x+12*s,71,z-14,6)
        _partition(b,x+12*s,71,z,6)
        _partition(b,x+8*s,71,z-7,4,along_x=True)
        _partition(b,x+8*s,71,z,4,along_x=True)
    _partition(b,x,71,z-7,4,along_x=True)
    # 前进中三间敞通，地平后方为正板，西梢间南面开口。
    _throne(b,x,71,z+2)
    b.fill(x-3,73,z+1,x+3,75,z+1,"red_terracotta")
    _tablet(b,x,76,z+1,"澄心養素")
    _tablet(b,x,77,z+26,"慎德堂")
    # 东梢前进履信书屋，圆光罩、曲尺坐床。七月底样仍有隔扇与八方罩。
    _luxin_portal(b,x+16,z+7)
    # 003-5 曲尺床进深四尺五寸五分。008-18 南边抵窗，东肢收窄，端设扶手。
    # 东肢据图宽取二格。木边、褥色取意，床内留转身处，不加挡窗书柜。
    for u in range(13,20):
        start=15 if u>=18 else 19
        b.fill(x+u,71,z+start,x+u,71,z+21,WOOD)
        b.fill(x+u,72,z+start,x+u,72,z+21,"green_carpet")
        b.set(x+u,71,z+start,"stripped_dark_oak_log[axis=x]")
    b.fill(x+18,71,z+16,x+18,71,z+18,"stripped_dark_oak_log[axis=z]")
    b.fill(x+18,72,z+15,x+19,72,z+15,RAIL)
    # 七年表六扶手在中柱，九年七月床西头抵隔墙，去掉西端第二道扶手。
    b.set(x+13,72,z+21,"dark_oak_slab")
    b.set(x+18,72,z+16,"birch_slab")
    _table(b,x-7,71,z-14,"light")
    _shende_inner(b,x,z)
    _shende_turn(b,x,z)
    # 西窗下卧榻与对面方窗，后进临北窗置座床。楼上东缝小窗夹长窗。
    # 七月样取消高低床。床与东缝玻璃窗均在楼梯以南、北向玻璃镜以北。
    # 梯南一间顺西山，贴图翻起见床身止于中柱及镜背。两端收一对木边。
    b.fill(x-19,71,z,x-18,71,z+6,WOOD)
    b.fill(x-18,71,z,x-18,71,z+6,"stripped_dark_oak_log[axis=z]")
    b.fill(x-19,72,z+1,x-18,72,z+5,"red_carpet")
    for j in (0,6):
        b.fill(x-19,72,z+j,x-18,72,z+j,"dark_oak_slab")
    b.fill(x-12,71,z-1,x-12,75,z+6,BEAM)
    b.fill(x-12,72,z+2,x-12,74,z+4,"light_blue_stained_glass")
    for i in (1,5):
        b.fill(x-12,72,z+i,x-12,74,z+i,"stripped_spruce_wood")
    _shende_lower(b,x-16,z)
    _shende_upper(b,x,z)
    _shende_theatre(b,x,z)
    _shende_side_windows(b,x,z)
    _shende_pit_lids(b,x,z)
    _shende_east_joinery(b,x,z)
    _shende_east_finish169(b,x,z)
    # 003-5 后檐东西角门，008-18 同组柱间有横线。沿旧北外柱排补门，
    # 后廊仍沿原檐通行。门扇贴边开启，折向、门簪及木色取意。
    for side in (-1,1):
        a=x+22*side
        k=z-23
        # 门框内山贴到北窗角柱，避免在门框背后穿过半截墙缝。
        b.fill(x+20*side,71,k+1,x+20*side,77,k+1,BEAM)
        b.fill(a-2,77,k,a+2,77,k,TEAL)
        b.fill(a-2,78,k,a+2,78,k,BEAM)
        b.fill(a-1,75,k,a+1,75,k,"stripped_dark_oak_log[axis=x]")
        b.fill(a-1,76,k,a+1,76,k,"stripped_spruce_wood")
        for sign,d in ((-1,"east"),(1,"west")):
            u=a+sign
            b.fill(u,71,k-1,u,74,k,"spruce_trapdoor[open=true,facing="+d+"]")
            b.set(u,75,k+1,"dark_oak_stairs[half=top,facing=north]")
            b.set(u,74,k,"dark_oak_stairs[half=top,facing="+("west" if sign<0 else "east")+"]")
        b.set(a,70,k,"stripped_dark_oak_log[axis=x]")
    # 贴近三卷正面的檐廊，前庭十字甬道、山石围合的三座小室。
    _range(b,(364,810.75),(364,821.5),(376,821.5),(376,810.75))
    _walk(b,(370,809.5),(370,822),r=2)
    _walk(b,(364,815),(376,815),r=2)
    # 游廊比正殿低一格。以半阶补两头衔接，供西廊分道上下场，非实测阶数。
    for side in (-1,1):
        for i in (23,24,25):
            b.set(x+side*i,70,z+27,"spruce_slab")
        # 庭中横甬路接廊侧，依现有甬路与柱位补半阶，不扩宽石路。
        for i in (21,27):
            b.fill(x+side*i,69,z+43,x+side*i,69,z+45,"stone_brick_slab")
    for i in (-1,1):
        for j in (-1,1):
            _tree(b,370+i*3.5,815+j*2.5,180+i+j,"oak",8)
    _shende_side_rooms(b)
    _dexin_room(b,x)
    _shende_south_links(b)
    _shende_side_frames(b)
    _shende_south_row(b)
    # 010-3 与 011-3 的轮廓都沿南缘绕三座小室起伏，东、西端抱向廊墙。
    for side in (-1,1):
        _court_stones(b,1224,2128,[(side*dx,dz,h,r) for dx,dz,h,r in (
            (7,-6,2,1),(9,-5,4,2),(11,-4,5,2),(13,-3,2,1),
            (14,-2,2,1),(21,-3,2,1),(22,-5,3,1),(22,-8,4,1),(22,-10,2,1))])
        for i in range(16,20):
            for z0 in range(2121,2127):
                if b.get(1224+side*i,69,z0) is None:b.set(1224+side*i,68,z0,EDGE)
    _shende_court_edge(b,x)
    _shende_rock_returns(b)
    _shende_sill_rocks(b)
    _view(b,"慎德堂",370,815)


def _jifu_corner_roof(b,y,*runs):
    """跨院两处折角。用各卷的较高瓦面合缝，角内不另立一道山墙。"""
    profile={}
    for x,z,X,Z,along_z in runs:
        for i in range(x,X+1):
            for k in range(z,Z+1):
                t=min(i-x,X-i) if along_z else min(k-z,Z-k)
                verge=(k in (z,Z)) if along_z else (i in (x,X))
                profile[i,k]=max(profile.get((i,k),(-1,False)),(t,verge))
    for (x,z),(t,verge) in profile.items():
        h=y+t//2
        if h>y:
            b.fill(x,y,z,x,h-1,z,TILE)
        if t%2:
            mat="polished_deepslate" if verge else TILE
        else:
            mat="polished_deepslate_slab" if verge else "deepslate_tile_slab"
        b.set(x,h,z,mat)


def _jifu_panel(b,x,f,z,X,Z,window=False):
    """低房素装修。槛下板、纸窗、柱脚按格网示意，不据此指定住用。"""
    axis="x" if x!=X else "z"
    b.fill(x,f,z,X,f,Z,WOOD if window else STONE)
    b.fill(x,f+1,z,X,f+3,Z,PAPER if window else "white_terracotta")
    if window and X-x+Z-z>3:
        u,v=(x+X)//2,(z+Z)//2
        b.fill(u,f+1,v,u,f+3,v,"stripped_spruce_log")
    b.fill(x,f+4,z,X,f+4,Z,"dark_oak_log[axis="+axis+"]")


def _jifu_post(b,x,f,z):
    b.set(x,f,z,EDGE if f==70 else BEAM)
    b.fill(x,f+1,z,x,f+3,z,"stripped_spruce_log")
    b.set(x,f+4,z,BEAM)


def _west_tower(b):
    """样010-3红添转角楼、样011-3墨线。三间西端向南再折一间。"""
    b.land(1134,2042,1135,2046)
    axes=(1134,1140,1147,1152)
    # 西界避桥头，东山墙落在院墙线上。两层同柱，折间两向可行。
    for f in (70,76):
        for y,mat in ((f-1,WOOD if f==76 else PATH),(f+4,WOOD)):
            b.fill(1134,y,2040,1152,y,2047,mat)
            b.fill(1134,y,2048,1140,y,2053,mat)
        for l,r in zip(axes,axes[1:]):
            _jifu_panel(b,l,f,2040,r,2040,f==76)
            if l!=1134:
                _jifu_panel(b,l,f,2047,r,2047,True)
        _jifu_panel(b,1134,f,2040,1134,2053)
        _jifu_panel(b,1152,f,2040,1152,2047)
        _jifu_panel(b,1134,f,2053,1140,2053)
        _jifu_panel(b,1140,f,2047,1140,2053,True)
        for x in axes:
            b.fill(x,f+4,2040,x,f+4,2053 if x<=1140 else 2047,"dark_oak_log[axis=z]")
            for z in (2040,2047):
                _jifu_post(b,x,f,z)
            if x<=1140:
                _jifu_post(b,x,f,2053)
        b.fill(1134,f+4,2047,1140,f+4,2047,"dark_oak_log[axis=x]")
        # 折口不落整堵山墙，靠柱立短扇。梯口南留通路，过东尽间。
        for x in (1135,1139):
            b.fill(x,f,2047,x,f+3,2047,BEAM)
            b.fill(x,f+1,2047,x,f+2,2047,"spruce_fence")
        b.fill(1147,f,2041,1147,f+3,2042,WOOD)
        b.fill(1147,f+1,2041,1147,f+2,2042,"spruce_fence")
        b.fill(1147,f,2046,1147,f+3,2046,WOOD)
        b.fill(1147,f+1,2046,1147,f+2,2046,"spruce_fence")
        b.fill(1147,f+3,2043,1147,f+3,2045,"dark_oak_log[axis=z]")
        # 东尽间朝南起扇。楼下通门，楼上留槛。折间窗向东，不钻西外墙。
        b.fill(1148,f+int(f==76),2047,1150,f+2,2047,"air")
        b.fill(1148,f+3,2047,1150,f+3,2047,"spruce_fence")
        for x,side in ((1148,"east"),(1151,"west")):
            b.fill(x,f+int(f==76),2046,x,f+2,2046,
                   "spruce_trapdoor[open=true,facing="+side+"]")
        b.fill(1151,f,2047,1151,f+3,2047,WOOD)
        b.fill(1151,f+1,2047,1151,f+2,2047,"dark_oak_fence")
        if f==76:
            b.fill(1140,f+1,2049,1140,f+2,2051,"air")
            b.fill(1140,f+3,2049,1140,f+3,2051,"spruce_fence")
            b.fill(1148,f,2041,1150,f,2041,"spruce_stairs[facing=north]")
            b.set(1150,f,2043,"dark_oak_slab")
        b.fill(1135,f,2049,1135,f,2051,"spruce_stairs[facing=west]")
        b.set(1137,f,2051,"dark_oak_slab")
        b.fill(1142,f,2046,1144,f,2046,"spruce_slab")
        for x,z in ((1137,2050),(1143,2045),(1149,2045)):
            b.set(x,f+3,z,"lantern[hanging=true]")
    # 梯口无可辨题字。北半进深借两列向西升，南边设护栏，梯下收实。
    b.fill(1139,74,2041,1144,75,2042,"air")
    for j in range(6):
        x=1144-j
        b.fill(x,70+j,2041,x,70+j,2042,"spruce_stairs[facing=west]")
        if j:
            b.fill(x,70,2041,x,69+j,2042,WOOD)
            b.fill(x,70,2043,x,69+j,2043,BEAM)
            b.set(x,70+j,2043,"dark_oak_fence")
    b.fill(1139,76,2043,1145,76,2043,"dark_oak_fence")
    b.fill(1145,76,2041,1145,76,2042,"dark_oak_fence")
    _jifu_corner_roof(b,81,(1133,2039,1152,2048,False),(1133,2044,1141,2054,True))
    b.fill(1133,75,2039,1152,75,2039,"deepslate_tile_slab")
    b.fill(1133,75,2040,1133,75,2053,"deepslate_tile_slab")
    b.fill(1141,75,2048,1151,75,2048,TILE)
    b.fill(1141,75,2049,1141,75,2052,"deepslate_tile_slab")
    for x in axes:
        b.set(x,74,2039,"dark_oak_stairs[facing=south,half=top]")


def _west_rooms(b):
    """基福堂西房及夹道南的小折房。样010-3原墨线、011-3和样1203。"""
    # 贴着楼的西房三间。东檐明间开门，西背以砖裙、粉墙收实。
    b.fill(1136,69,2053,1145,69,2070,STONE)
    b.fill(1136,74,2053,1145,74,2070,WOOD)
    _jifu_panel(b,1141,70,2053,1145,2053)
    _jifu_panel(b,1136,70,2070,1145,2070)
    _jifu_panel(b,1136,70,2054,1136,2070)
    for l,r in ((2053,2059),(2059,2065),(2065,2070)):
        _jifu_panel(b,1145,70,l,1145,r,True)
    for z in (2053,2059,2065,2070):
        b.fill(1136,74,z,1145,74,z,"dark_oak_log[axis=x]")
        for x in (1136,1145):
            _jifu_post(b,x,70,z)
    b.fill(1145,70,2061,1145,73,2063,"air")
    for z in (2060,2064):
        b.set(1145,73,z,WOOD)
        b.set(1145,70,z,BEAM)
    # 次间与明间之间只隔半扇。两端小间留窗前坐席和靠墙木架。
    for side in (-1,1):
        z=2062+side*3
        b.fill(1137,70,z,1139,73,z,BEAM)
        b.fill(1137,71,z,1139,72,z,"spruce_fence")
        b.fill(1144,70,z,1144,73,z,"stripped_spruce_log")
        k=2062+side*5
        b.fill(1141,70,k,1144,70,k,"spruce_slab")
        b.fill(1137,70,k-side,1137,72,k+side,"spruce_planks")
        b.set(1137,71,k,"spruce_slab")
        for end in (-1,1):
            b.set(1137,71,k+end,"spruce_fence")
        b.set(1141,73,k,"lantern[hanging=true]")
    b.set(1141,73,2062,"lantern[hanging=true]")
    b.fill(1137,70,2061,1137,70,2063,"spruce_stairs[facing=west]")
    b.fill(1140,70,2061,1140,70,2063,"dark_oak_slab")
    b.fill(1146,69,2054,1146,69,2070,EDGE)
    b.fill(1147,69,2061,1147,69,2063,"stone_brick_stairs[facing=west]")
    # 低屋北山贴楼，瓦面止于楼上南墙外，不削上层楼板。
    b.fill(1141,75,2053,1146,75,2053,TILE)
    _jifu_corner_roof(b,75,(1135,2054,1146,2071,True))

    # 南折房。北肢二间，南肢四间，角内同一柱线。南檐自西数第三间见细划，北口对开推拟。
    cols=(1132,1137,1142,1147,1151)
    for X,z,Z in ((1142,2076,2081),(1151,2082,2088)):
        b.fill(1132,69,z,X,69,Z,STONE)
        b.fill(1132,74,z,X,74,Z,WOOD)
    _jifu_panel(b,1132,70,2076,1132,2088)
    _jifu_panel(b,1132,70,2076,1142,2076)
    _jifu_panel(b,1142,70,2076,1142,2082,True)
    _jifu_panel(b,1151,70,2082,1151,2088)
    for x,X in zip(cols,cols[1:]):
        _jifu_panel(b,x,70,2088,X,2088,True)
        if x>=1142:
            _jifu_panel(b,x,70,2082,X,2082,True)
    for z in (2076,2082,2088):
        for x in cols[:3] if z==2076 else cols:
            _jifu_post(b,x,70,z)
            if z!=2088:
                b.fill(x,74,z,x,74,z+6,"dark_oak_log[axis=z]")
    for z,zz,d in ((2082,2081,"south"),(2088,2089,"north")):
        b.fill(1143,70,z,1145,72,z,"air")
        b.fill(1143,73,z,1145,73,z,"spruce_fence")
        b.fill(1143,69,zz,1145,69,zz,"stone_brick_stairs[facing="+d+"]")
        b.fill(1146,70,z,1146,73,z,WOOD)
        b.fill(1146,71,z,1146,72,z,"spruce_fence")
    # 北肢尽端与正身之间收短扇，保留柱间通路。
    for x in (1133,1134,1141):
        b.fill(x,70,2082,x,73,2082,WOOD)
        b.fill(x,71,2082,x,72,2082,"spruce_fence")
    b.fill(1134,70,2077,1139,70,2077,"spruce_stairs[facing=north]")
    b.fill(1133,70,2085,1133,70,2087,"spruce_slab")
    b.fill(1149,70,2084,1149,70,2086,"dark_oak_slab")
    for x,z in ((1137,2079),(1137,2085),(1147,2085)):
        b.set(x,73,z,"lantern[hanging=true]")
    _jifu_corner_roof(b,75,(1131,2081,1151,2089,False),(1131,2075,1143,2085,True))


def _west_yard(b):
    """从正殿西廊穿角门，北上转角楼，向西由两排房间的夹道通桥头。"""
    _west_tower(b)
    _west_rooms(b)
    # 旧址西北棕亭桥桥头落阶。铺地避开原桥面和两侧水岸。
    # 西房后墙已收实。桥栏收至石座上，勿让原廊下的两根端柱截断岸路。
    for z in (2060,2066):
        b.fill(1134,69,z,1134,70,z,POST)
        b.set(1134,71,z,"spruce_slab")
        b.set(1135,69,z,"air")
    b.fill(1133,69,2061,1133,69,2063,"stone_brick_stairs[facing=west]")
    # 原廊踏脚降为贴地散水，保留合成岸线的实地范围，不动桥板。
    b.fill(1134,68,2039,1151,68,2039,PATH)
    b.fill(1141,68,2038,1145,68,2038,PATH)
    # 旧线落在转角楼西山墙脚之下。行路从桥头沿西房转向外岸，再折回北墙外。
    b.fill(1133,68,2039,1133,68,2054,PATH)
    b.fill(1134,68,2040,1134,68,2049,PATH)
    b.fill(1134,68,2054,1135,68,2059,PATH)
    b.fill(1135,68,2060,1135,68,2066,PATH)
    b.fill(1134,68,2067,1135,68,2074,PATH)
    b.fill(1130,68,2072,1135,68,2074,PATH)
    b.fill(1130,68,2075,1131,68,2090,PATH)
    b.fill(1136,68,2071,1136,68,2075,PATH)
    b.fill(1137,68,2071,1145,68,2071,PATH)
    b.fill(1137,68,2072,1148,68,2074,PATH)
    b.fill(1137,68,2075,1138,68,2075,PATH)
    b.fill(1142,68,2052,1149,68,2052,PATH)
    _walk(b,(348,801.5),(352,801.5))
    b.fill(1147,68,2056,1148,68,2081,PATH)
    b.fill(1143,68,2075,1146,68,2081,PATH)
    b.fill(1130,68,2089,1149,68,2094,PATH)
    # 西隙作可穿行的门罩。门框位置依两端墙脚和桥头余宽推拟。
    for z in (2071,2075):
        b.set(1138,69,z,EDGE)
        b.fill(1138,70,z,1138,72,z,"stripped_spruce_log")
    b.fill(1137,73,2071,1138,73,2075,"dark_oak_log[axis=z]")
    b.fill(1137,74,2071,1138,74,2075,TILE)
    for x in (1136,1139):
        b.fill(x,74,2071,x,74,2075,"deepslate_tile_slab")
    # 样011-3后殿前院西墙门。咸丰八年添廊后按门位通行，不穿两殿山墙。
    b.fill(1155,68,2051,1169,68,2053,PATH)
    b.fill(1155,69,2051,1155,69,2053,"stone_brick_stairs[facing=west]")
    b.set(1149,69,2052,EDGE)
    b.set(1149,69,2053,"stone_brick_stairs[facing=east]")
    b.fill(1150,70,2048,1150,73,2049,"white_terracotta")
    for z in (2050,2054):
        _jifu_post(b,1150,70,z)
    b.fill(1150,74,2050,1150,74,2054,"dark_oak_log[axis=z]")
    b.fill(1150,73,2051,1150,73,2053,BEAM)
    # 楼南窄台与正殿西廊同高。西折一间的窗下留出行人宽度。
    b.fill(1141,69,2048,1149,69,2051,EDGE)
    b.fill(1146,69,2052,1148,69,2052,"stone_brick_stairs[facing=north]")
    b.fill(1143,69,2052,1144,69,2052,"stone_brick_stairs[facing=north]")
    # 上层南窗下只出窄腰檐，角门到东尽间的台面留出天光。
    b.fill(1141,74,2048,1149,74,2049,WOOD)
    b.fill(1141,75,2049,1149,75,2049,"deepslate_tile_slab")
    b.fill(1141,74,2049,1150,74,2049,"dark_oak_log[axis=x]")
    for x in (1142,1146):
        _jifu_post(b,x,70,2049)
    b.set(1147,73,2048,"lantern[hanging=true]")
    _west_eave180(b)
    _jifu_lattice191(b)


def _west_eave180(b):
    """故宫书00003904西十锦窗。朱图核窗段，按现有柱网收分，窗格、门扇与挑檐推拟。"""
    # 楼压北端，两小眼合用原角墙；南段三间近折角、收腰及直边。
    # 不堵正对两侧突线的原角门，也不延入南折房。
    b.fill(1150,71,2048,1150,72,2049,"spruce_fence")
    for c in (2057,2063,2069):
        b.fill(1150,70,c-2,1150,70,c+2,STONE)
        b.fill(1150,71,c-2,1150,73,c+2,"white_terracotta")
        b.fill(1150,71,c-1,1150,72,c+1,"air")
        b.fill(1150,71,c-1,1150,71,c+1,"smooth_stone_slab")
        if c==2057:
            b.set(1150,73,c,"stone_brick_slab[type=top]")
            for side,direction in ((-1,"north"),(1,"south")):
                b.set(1150,71,c+side,"stone_brick_stairs[facing="+direction+"]")
                b.set(1150,73,c+side,"stone_brick_stairs[facing="+direction+",half=top]")
        elif c==2063:
            b.set(1150,73,c,"spruce_fence")
            for side in (-1,1):
                b.set(1150,71,c+side,"white_terracotta")
                b.set(1150,72,c+side,"spruce_fence")
        else:
            b.fill(1150,72,c-1,1150,72,c+1,"spruce_fence")
    # 两侧柱间开合参样011-3。折间下层留槛，不穿成门；西房上槛下净三格。
    b.fill(1140,71,2049,1140,72,2051,"air")
    b.fill(1140,73,2049,1140,73,2051,"spruce_fence")
    for z,face in ((2048,"south"),(2052,"north")):
        b.fill(1139,71,z,1139,72,z,"spruce_trapdoor[open=true,facing="+face+"]")
    b.fill(1145,73,2061,1145,73,2063,"spruce_fence")
    for z,face in ((2060,"south"),(2064,"north")):
        b.fill(1144,70,z,1144,72,z,"spruce_trapdoor[open=true,facing="+face+"]")
    # 腰檐在楼西南转回接西房北山。挑头正抵梁端，楼西过路净空不降到四格以内。
    b.fill(1133,75,2054,1134,75,2054,"deepslate_tile_slab")
    b.set(1134,74,2054,"dark_oak_stairs[facing=north,half=top]")
    for z in (2040,2047,2053):
        b.set(1133,74,z,"dark_oak_stairs[facing=east,half=top]")
    b.set(1141,74,2052,"dark_oak_stairs[facing=west,half=top]")
    for z in (2053,2059,2065,2070):
        b.set(1146,74,z,"dark_oak_stairs[facing=west,half=top]")
        if z!=2053:
            b.set(1135,74,z,"dark_oak_stairs[facing=east,half=top]")


def _jifu_lattice191(b):
    """书00003904 西十锦窗。沿旧墙分北二、南三，朱线只据分段，立面木作推拟。"""
    x = 1150
    # 转角楼压北端，仅在两格墙内以深浅棂并置，共用槛、枋，不挤楼口。
    for z in (2048, 2049):
        b.set(x,70,z,"polished_andesite")
        b.set(x,73,z,"stripped_spruce_log[axis=z]")
    b.fill(x,71,2048,x,72,2048,"dark_oak_fence")

    # 门南第一眼保留折角石边，补两侧内框。第二眼以四角收分，中梃系横棂，菱式仅示意。
    b.set(x,71,2057,"stone_brick_slab")
    for z,side in ((2056,"south"),(2058,"north")):
        b.set(x,72,z,"dark_oak_trapdoor[open=true,facing="+side+"]")
    for z,side in ((2062,"north"),(2064,"south")):
        b.set(x,71,z,"spruce_stairs[facing="+side+"]")
        b.set(x,73,z,"spruce_stairs[facing="+side+",half=top]")
    b.fill(x,71,2063,x,72,2063,"spruce_fence")
    # 第三眼直棂落在原裙上，上沿接短枋，不向南续墙。
    b.fill(x,71,2068,x,71,2070,"spruce_fence")
    b.fill(x,73,2068,x,73,2070,"stripped_spruce_log[axis=z]")

    # 角门北柱与廊横枋。门南已有横枋和灯，向西只接至本跨出檐下。
    b.fill(1151,74,2050,1153,74,2050,"dark_oak_log[axis=x]")
    b.set(1151,73,2050,"dark_oak_stairs[facing=west,half=top]")
    for z in (2050,2054,2060,2066,2072):
        b.set(1149,74,z,"dark_oak_stairs[facing=east,half=top]")


def _jifu_colours(b,x,n,s,axes,title):
    """咸丰八年七月初一的外檐油饰旨意。只定三座的色系，五彩分段与框色为拟。"""
    green=title=="性存齋"
    post=("stripped_warped_stem" if green else POST) if title else "stripped_oak_log"
    rail=("warped_planks" if green else "mangrove_planks") if title else "oak_planks"
    # 外檐的柱、枋、挑头和檩要同色。旧穿堂只有柱身是木色，上下仍留朱框。
    top=78 if title else 77
    for z,k in ((n,-1),(s,1)):
        line=z+2 if k<0 else z-3
        for v in (z,line):
            b.fill(x+axes[0],top-1,v,x+axes[-1],top-1,v,post+"[axis=x]")
            b.fill(x+axes[0],top-2,v,x+axes[-1],top-2,v,TEAL if title else rail)
            for a in axes:
                b.fill(x+a,71,v,x+a,top-3,v,post)
                b.set(x+a,top-2,v,rail)
            if title:
                # 檐下分段表达彩画，避开额面。不移用其他殿指定的龙纹。
                for l,r in zip(axes,axes[1:]):
                    for a in (l+1,r-1):
                        b.set(x+a,top-2,v,"cyan_terracotta")
                    b.set(x+(l+r)//2,top-2,v,GOLD)
        for a in axes:
            b.fill(x+a,top-1,z,x+a,top-1,line,post+"[axis=z]")
        # 同层山面伸出的围檩及挂落。楠木色穿堂不照搬绿枋与石金色雀替。
        for u in range(x+axes[0]-1,x+axes[-1]+2):
            for h in range(top-2,top+1):
                state=b.get(u,h,z+k) or ""
                if state.startswith("stripped_mangrove_log"):
                    b.set(u,h,z+k,state.replace("stripped_mangrove_log",post))
                elif not title:
                    if state in ("chiseled_sandstone","cyan_terracotta"):
                        b.set(u,h,z+k,"stripped_oak_log")
                    if state.startswith("dark_prismarine_stairs"):
                        b.set(u,h,z+k,state.replace("dark_prismarine","oak"))
    if green or not title:
        # 山面挑枋与卷棚内露出的檩木随本殿色。处置仅及檐柱线以内。
        for u in range(x+axes[0],x+axes[-1]+1):
            for v in range(n,s+1):
                for y in range(top-1,top+5):
                    state=b.get(u,y,v) or ""
                    if state.startswith("stripped_mangrove_log"):
                        b.set(u,y,v,state.replace("stripped_mangrove_log",post))
    if title:
        # 原墙牌居上枋，不上移一格侵入灰瓦。
        for a in range(-2,3):
            b.set(x+a,77,s,GOLD if abs(a)==2 else "blue_terracotta")
        b.plaque(x,77,s+1,title,facing="south")


def _jifu_leaf(b,x,line,k,offset,wood):
    """平面只读出槅扇和敞口，开启角及扇数取示意，薄扇倚两侧向室内收。"""
    for s in (-1,1):
        u=x+s*offset
        face="east" if s<0 else "west"
        for v in (line-k,line-2*k):
            for h in range(70,75):
                mat=wood if h in (70,71,74) else "spruce"
                b.set(u,h,v,mat+"_trapdoor[open=true,facing="+face+"]")


def _jifu_passage(b,x,z):
    """010-2、010-3、011-3均见北面五段密划，南面仅明间同画。"""
    # 西山后廊两柱间接西侧游廊。东山由前廊出，前后踏跺都对准明间。
    b.fill(x-16,70,z-6,x-16,73,z-6,"air")
    b.fill(x-16,74,z-6,x-16,75,z-6,"stripped_oak_log[axis=z]")
    for k,v in ((-1,z-5),(1,z+4)):
        for s in (-1,1):
            for l,r in ((3,10),(10,16)):
                for a in range(l+1,r):
                    u=x+s*a
                    # 北面隔扇直落，南面以窗槛接短窗。侧扇按闭合表现。
                    b.fill(u,70,v,u,71,v,"oak_planks" if k<0 else "smooth_sandstone")
                    b.fill(u,72,v,u,74,v,PAPER)
                    if k<0:
                        b.set(u,70,v,"stripped_oak_log[axis=x]")
                        if a==(l+r)//2:
                            b.fill(u,71,v,u,74,v,"stripped_oak_log")
                    else:
                        b.set(u,73,v,"stripped_oak_log[axis=x]")
                        if a==(l+r)//2:
                            b.fill(u,72,v,u,74,v,"oak_planks")
            b.fill(x+2*s,70,v,x+2*s,74,v,"oak_planks")
            b.fill(x+2*s,72,v,x+2*s,73,v,"oak_fence")
        _jifu_leaf(b,x,v,k,2,"oak")
    # 样010-3穿堂东次间前后各有短横界，东梢东北角另有短隔。
    # 仅借位置布置低木面，不把小圆记号解释成可点火的地炉。
    for v in (z-4,z+2):
        b.fill(x+4,70,v,x+9,70,v+1,"spruce_planks")
        b.fill(x+4,71,v,x+9,71,v,"spruce_slab" if v<z else "brown_carpet")
    b.fill(x+10,70,z-4,x+10,74,z-2,BEAM)
    b.fill(x+10,72,z-4,x+10,73,z-3,PAPER)
    b.fill(x+10,70,z+1,x+10,74,z+3,BEAM)
    b.fill(x+10,72,z+2,x+10,73,z+3,PAPER)
    b.fill(x+10,74,z-1,x+10,74,z,BEAM)
    b.fill(x+12,70,z-4,x+15,70,z-3,WOOD)
    b.fill(x+11,70,z-4,x+11,73,z-3,BEAM)


def _jifu_front_screen(b,x,z):
    """样010-3前殿内檐。北部横界在通进深偏北，两次间并不对称。"""
    north=z-5
    cross=z-3
    def panel(u,v):
        b.fill(u,70,v,u,75,v,BEAM)
        b.set(u,71,v,"mangrove_planks")
        b.fill(u,72,v,u,74,v,PAPER)
    # 由后檐进内先遇横隔，西侧开口通到西次间。后隔与南面横罩间有过人距离。
    b.fill(x-4,70,north,x+4,76,north,BEAM)
    for a in range(-3,4):
        b.fill(x+a,72,north,x+a,74,north,PAPER if a%2 else "dark_oak_fence")
        b.set(x+a,71,north,"mangrove_planks")
    b.fill(x+4,70,z-8,x+4,76,north,BEAM)
    panel(x+4,z-7)
    b.fill(x-4,74,z-8,x-4,76,north,BEAM)
    # 十七年准底上，横线西次间不断。明、东次、东梢有缺口，西梢内缩。
    b.fill(x-17,75,cross,x+17,76,cross,"dark_oak_log[axis=x]")
    for a in range(-17,18):
        if min(abs(a-centre) for centre in (-14,0,7,14))<=1:
            b.set(x+a,74,cross,"mangrove_planks")
        elif a in (-17,-16,-12,-11,-4,-2,2,4,5,9,11,12,16,17):
            b.fill(x+a,70,cross,x+a,74,cross,BEAM)
        else:
            panel(x+a,cross)
    # 西次、梢分缝留偏南一口。东间只见两端短折，不补成整道墙。
    for a in (-11,11):
        b.fill(x+a,75,z-8,x+a,76,z+7,"dark_oak_log[axis=z]")
        b.fill(x+a,70,z-8,x+a,74,north,BEAM)
        b.fill(x+a,70,z+5,x+a,74,z+7,BEAM)
        for v in (z-7,z-6,z+6):
            panel(x+a,v)
    for v in range(z-2,z+2):
        panel(x-11,v)
    b.fill(x-11,74,z+2,x-11,74,z+4,BEAM)
    for a in (-4,4):
        b.fill(x+a,75,cross,x+a,76,z+7,"dark_oak_log[axis=z]")
        for v in (z-2,z-1,z+3,z+4,z+5,z+6,z+7):
            panel(x+a,v)
        for v in (z-2,z-1,z+3,z+7):
            b.fill(x+a,70,v,x+a,74,v,BEAM)
        b.fill(x+a,74,z,x+a,74,z+2,"mangrove_planks")
        b.set(x+a,73,z,"dark_oak_stairs[half=top,facing=north]")
        b.set(x+a,73,z+2,"dark_oak_stairs[half=top,facing=south]")
    # 西梢两面和东次两面的框线尺度有别。高度、木色、灯位推拟。
    for left,right in ((-17,-12),(5,10)):
        for a,c in ((z-8,north if left<0 else z-7),(z+6,z+7)):
            b.fill(x+left,70,a,x+right,70,c,WOOD)
            b.fill(x+left+1,71,a,x+right-1,71,c,"brown_carpet")
    for a in (-3,3):
        b.set(x+a,74,cross-1,"lantern[hanging=true]")
        b.set(x+a,75,cross-1,"dark_oak_log[axis=z]")
    _table(b,x+14,70,z+4,"bloom")


def _jifu_inner(b,x,z,n,s,title):
    """前、后殿。010-3 的后殿内檐四个侧口同轴，晚期轮廓沿用，分隔细节系参复。"""
    green=title=="性存齋"
    sash="warped_planks" if green else "mangrove_planks"
    for side in (-1,1):
        for v,k in ((n+2,-1),(s-3,1)):
            for a in (5,6,7,8,9,10,12,13,14,15,16,17):
                u=x+side*a
                b.fill(u,72,v,u,74,v,PAPER)
                b.set(u,73,v,sash)
                b.set(u,75,v,BEAM)
                if a in (7,14):
                    b.fill(u,72,v,u,74,v,sash)
            b.fill(x+side*3,70,v,x+side*3,75,v,sash)
            b.fill(x+side*3,72,v,x+side*3,74,v,"dark_oak_fence")
            b.fill(x-2,75,v,x+2,75,v,BEAM)
        # 性存斋明间两侧的门画在两次间一侧，梢、次相接处另有窄口。
        if not green:
            continue
        for off in (4,11):
            q=x+side*off
            for v in range(n+3,s-3):
                if abs(v-z)<=1:
                    b.fill(q,74,v,q,75,v,BEAM)
                    if v!=z:
                        face="south" if v<z else "north"
                        for h in range(70,74):
                            mat="dark_oak" if h in (70,73) else "spruce"
                            b.set(q,h,v,mat+"_trapdoor[open=true,facing="+face+"]")
                    continue
                b.fill(q,70,v,q,75,v,BEAM)
                if abs(v-z)>2 and v not in (n+3,s-4):
                    b.fill(q,72,v,q,74,v,PAPER if (v-z)%3 else "dark_oak_fence")
                    b.set(q,71,v,sash)
            b.fill(q,76,n+3,q,77,s-4,"dark_oak_log[axis=z]")
    for v,k in ((n+2,-1),(s-3,1)):
        _jifu_leaf(b,x,v,k,3,"warped" if green else "mangrove")
    if not green:
        _jifu_front_screen(b,x,z)
        return
    # 后殿南面四处沿窗横界，北面仅两梢间有短折。沿窗低座、案几
    # 是依据范围的功能推拟，不定位器物或寝具。西北旧罩床移离梢门。
    for side in (-1,1):
        for a in (5,12):
            u,v=sorted((x+a*side,x+(a+5)*side))
            b.fill(u,70,s-6,v,70,s-4,WOOD)
            b.fill(u,70,s-6,v,70,s-6,"stripped_spruce_log[axis=x]")
            b.fill(u+1,71,s-5,v-1,71,s-4,"green_carpet")
    _bed(b,x-16,70,n+4,"purple")
    b.fill(x+12,70,n+3,x+15,70,n+5,WOOD)
    b.fill(x+16,70,n+3,x+16,73,n+5,BEAM)
    b.fill(x+16,72,n+3,x+16,72,n+4,PAPER)
    b.fill(x+12,71,n+5,x+15,71,n+5,"spruce_slab")
    # 旧书架退出东侧穿门轴，留北首一席。
    b.fill(x+5,70,n+3,x+8,71,n+3,"bookshelf")
    for i in (6,8):
        b.set(x+i,70,n+5,"dark_oak_fence")
    b.fill(x+6,71,n+5,x+8,71,n+5,"dark_oak_slab[type=top]")
    b.set(x+7,72,n+5,"black_carpet")
    b.set(x+7,70,n+6,"spruce_stairs[facing=north]")


def _jifu_low_row(b,cols,n,s,north=(),south=(),porch=0):
    """穿堂西、南各排。按柱心分间，短檐互让，门扇开闭与檐高参照邻近值房。"""
    l,r=cols[0],cols[-1]
    front=s-porch
    b.fill(l,69,n,r,69,s,EDGE)
    b.fill(l+1,69,n+1,r-1,69,front-1,PATH)
    for x in (l,r):
        b.fill(x,70,n,x,70,front,STONE)
        b.fill(x,71,n,x,74,front,"white_terracotta")
    for z in sorted({n,front,s}):
        b.fill(l,75,z,r,75,z,"dark_oak_log[axis=x]")
        b.fill(l+1,74,z,r-1,74,z,BEAM)
        for x in cols:
            b.set(x,70,z,EDGE)
            b.fill(x,71,z,x,74,z,"stripped_spruce_log")
    for x in cols:
        b.fill(x,75,n-1,x,75,s+1,"stripped_spruce_log[axis=z]")
        for z,d in ((n-1,"south"),(s+1,"north")):
            b.set(x,74,z,"spruce_stairs[half=top,facing="+d+"]")
    for d,z,doors in ((-1,n,north),(1,front,south)):
        _six_service_face(b,cols,z,d,doors,not doors)
        for j in doors:
            x=(cols[j]+cols[j+1])//2
            v=n-1 if d<0 else s+1
            b.fill(x-1,69,v,x+1,69,v,"stone_brick_stairs[facing="+("south" if d<0 else "north")+"]")
    _jifu_corner_roof(b,76,(l,n-1,r,s+1,False))
    for x in (cols[1],cols[-2]):
        b.set(x,74,(n+front)//2,"lantern[hanging=true]")


def _jifu_south_yards(b):
    """样010-3与011-3。西夹道两口、相向两排、穿堂西接四间和南侧三间、四间。"""
    # 北折楼与九间贴样已定位。纵向收放在院地、巷内，不加深房身。
    for x,z,X,Z in ((1126,2091,1126,2117),(1127,2100,1148,2106),(1144,2090,1148,2115),
                    (1127,2114,1144,2115),(1130,2116,1132,2127),(1133,2125,1155,2127),(1145,2128,1147,2156),
                    (1147,2131,1174,2133),(1152,2138,1193,2140),(1151,2151,1194,2154),
                    (1145,2155,1194,2157),(1192,2158,1194,2161)):
        b.fill(x,68,z,X,68,Z,PATH)
    # 西小院北排用火后图三间。东墙留门，东南折线只表现墙脚。
    cols=(1127,1132,1137,1142)
    _jifu_low_row(b,cols,2092,2099,south=(1,))
    _jifu_low_row(b,cols,2107,2113,north=(1,),south=(1,))
    b.fill(1137,69,2105,1137,69,2106,STONE)
    b.fill(1138,69,2105,1141,69,2105,STONE)
    for x,n,s,door in ((1127,2100,2106,None),(1142,2100,2106,2102),
                       (1151,2125,2140,2132),(1194,2126,2140,None)):
        b.fill(x,69,n,x,69,s,STONE)
        b.fill(x,70,n,x,72,s,"white_terracotta")
        b.fill(x,73,n,x,73,s,"deepslate_tile_slab")
        if door is not None:
            b.fill(x,69,door-1,x,72,door+1,"air")
            for z in (door-2,door+2):
                b.fill(x,69,z,x,72,z,POST)
            b.fill(x,73,door-2,x,73,door+2,"dark_oak_log[axis=z]")
            b.fill(x,74,door-2,x,74,door+2,"deepslate_tile_slab")
    for z in (2092,2113):
        for x in (1143,1149):
            b.set(x,69,z,STONE)
            b.fill(x,70,z,x,72,z,"white_terracotta")
        for u in (1144,1148):
            b.fill(u,69,z,u,72,z,POST)
        b.fill(1143,73,z,1149,73,z,"dark_oak_log[axis=x]")
        b.fill(1143,74,z,1149,74,z,"deepslate_tile_slab")
    # 穿堂西山四跨，第二间北口取矩形短记，南面第二、三间启扇，东头密划暂取闭扇。
    _jifu_low_row(b,(1134,1139,1144,1149,1155),2116,2124,north=(1,),south=(1,2))
    b.fill(1150,70,2124,1154,71,2124,WOOD)
    for x in (1151,1153):
        b.fill(x,71,2124,x,73,2124,"stripped_spruce_log")
    # 穿堂南两列山墙相并，门均朝南。末间仅用短隔示意，不截断廊道。
    _jifu_low_row(b,(1151,1156,1162,1168),2141,2150,south=(1,),porch=2)
    _jifu_low_row(b,(1169,1175,1182,1188,1194),2141,2150,south=(1,3),porch=2)
    b.fill(1188,74,2142,1188,74,2147,"dark_oak_log[axis=z]")
    b.set(1188,73,2144,"lantern[hanging=true]")
    for z in (2142,2147):
        b.set(1188,70,z,WOOD)
        b.fill(1188,71,z,1188,73,z,"spruce_fence")


def _jifu_nine(b):
    """咸丰五年样011-3西南角贴样。以穿堂五间比尺，一跨九间，两山随柱收。"""
    cols=(1159,1165,1172,1179,1185,1191,1197,1203,1210,1217)
    # 西首间界见双线，北檐偏东第七间短划推读一口。南门开闭与值房内用具推拟。
    _six_service_row(b,cols,2164,2171,0,(6,),(0,2,4,7),
                     ((1200,-1,1),(1162,1,1),(1175,1,1),(1188,1,1),(1206,1,1)))
    b.fill(1165,71,2165,1165,74,2170,"white_terracotta")
    b.fill(1165,70,2165,1165,70,2170,STONE)
    b.set(1162,74,2167,"lantern[hanging=true]")
    b.fill(1162,75,2167,1164,75,2167,"dark_oak_log[axis=x]")
    for x in cols[2:-1]:
        for z in (2165,2170):
            b.fill(x,70,z,x,74,z,WOOD)
            b.fill(x,71,z,x,73,z,"spruce_fence")
        b.fill(x,74,2166,x,74,2169,"dark_oak_log[axis=z]")
        if x in (1172,1185,1197,1210):
            b.set(x,73,2167,"lantern[hanging=true]")
    # 把坐具收在窗前，保留各通间。无炕道或灶座实据。
    b.fill(1161,70,2165,1163,70,2165,"spruce_stairs[facing=north]")
    for x in (1168,1182,1194,1213):
        b.fill(x-1,70,2170,x+1,70,2170,"spruce_slab")
        for dx in (-2,2):
            b.set(x+dx,70,2165,"dark_oak_fence")
        b.fill(x-2,71,2165,x+2,71,2165,"spruce_slab[type=top]")
    # 贴样的头二间前有短折线，第五、六间交界向南出墙。墙高、通口均属示意。
    for x in (1159,1172,1191):
        b.fill(x,69,2172,x,70,2176,STONE)
        b.fill(x,71,2172,x,71,2176,"stone_brick_slab")
    for x,X in ((1159,1165),(1169,1172)):
        b.fill(x,69,2176,X,70,2176,STONE)
        b.fill(x,71,2176,X,71,2176,"stone_brick_slab")
    b.fill(1160,68,2172,1171,68,2175,PATH)
    b.fill(1166,68,2176,1168,68,2177,PATH)
    b.fill(1173,68,2172,1190,68,2173,PATH)
    b.fill(1192,68,2172,1217,68,2173,PATH)
    b.fill(1148,68,2162,1217,68,2163,PATH)

    # 西山墙外浅格，三开口向北，通面宽十一格。西端随边线内收一格。
    # 道光旧样与咸丰贴样均在九间范围以外。不借其位置题名或安置器物。
    b.fill(1148,68,2164,1158,68,2166,PATH)
    b.fill(1149,68,2167,1158,68,2168,PATH)
    for x,stop in ((1148,2166),(1152,2168),(1155,2168)):
        b.fill(x,69,2164,x,69,stop,STONE)
        b.fill(x,70,2164,x,72,stop,"white_terracotta")
        b.fill(x,69,2164,x,72,2164,"stripped_spruce_log")
    b.fill(1149,70,2167,1149,72,2167,"white_terracotta")
    b.fill(1149,69,2166,1149,69,2168,STONE)
    b.fill(1149,70,2166,1149,72,2166,"white_terracotta")
    b.fill(1149,69,2168,1158,69,2168,STONE)
    b.fill(1149,70,2168,1158,72,2168,"white_terracotta")
    for x in (1151,1156):
        b.fill(x,69,2164,x,71,2164,WOOD)
        b.fill(x,70,2164,x,71,2164,"spruce_fence")
    for z in range(2163,2170):
        x=1148 if z<2167 else 1149
        d=min(z-2163,2169-z)
        b.fill(x,72,z,1158,72,z,"dark_oak_log[axis=x]" if d<2 else WOOD)
        if d>1:
            b.fill(x,73,z,1158,73,z,TILE)
        b.fill(x,73+d//2,z,1158,73+d//2,z,TILE if d%2 else "deepslate_tile_slab")


def _jifu_lane171(b):
    """样010-2、010-3与011-3。穿堂南排的双山线、巷西界和浅格外折脚。"""
    # 三、四间各有南廊。中缝双山和两端山线止于原檐柱，不堵东组第三缝的旧廊路。
    for x in (1151,1168,1169,1194):
        b.set(x,70,2149,STONE)
        b.fill(x,71,2149,x,74,2149,"white_terracotta")

    # 西三间西柱到浅格西边。两屋旧格相差三格，贴边收折，不改柱网。
    # 旧线732从西侧横过，冲突处只示墙基。未见确切的门头或开扇，不作门楼。
    arris=((1151,2151),(1151,2152),(1151,2153),(1150,2153),
           *((1150,z) for z in range(2154,2159)),
           (1149,2158),(1149,2159),(1149,2160),(1149,2161),
           (1148,2161),(1148,2162),(1148,2163))
    for x,z in arris:
        b.set(x,68,z,STONE)
        if 2155<=z<=2157:
            continue
        if z in (2154,2158):
            b.set(x,69,z,"stone_brick_slab")
            continue
        b.set(x,69,z,STONE)
        if z in (2153,2159):
            b.set(x,70,z,"stone_brick_slab")
            continue
        h=72 if z==2151 else 71
        b.fill(x,70,z,x,h,z,"white_terracotta")
        if z!=2163:  # 最南端上承原浅屋檐枋，保留原枋与瓦。
            b.set(x,h+1,z,"deepslate_tile_slab")

    # 三个小格之外，弧线起于西尽端，抵西首间前的原矮墙。
    # 外沿仅起石脚，弧腹向西山的一道短曲线只嵌平石，曲率与石种推拟。
    foot=((1149,2169),(1150,2169),(1150,2170),(1151,2170),
          (1151,2171),(1152,2171),(1152,2172),(1153,2172),
          (1153,2173),(1154,2173),(1154,2174),(1155,2174),
          (1156,2174),(1157,2174),(1158,2174),(1158,2175))
    for x,z in foot:
        b.set(x,68,z,STONE)
        b.set(x,69,z,"stone_brick_slab" if 1151<=x<=1156 else "andesite")
    for x,z in ((1154,2172),(1155,2172),(1155,2171),(1156,2171),
                (1157,2171),(1157,2170),(1158,2170)):
        b.set(x,68,z,"andesite")


def _jifu_east_boundary(b):
    """样010-3、011-3及咸丰添廊。西路东廊背墙，两院间横廊与前院角门。"""
    # 性存斋后院东墙向东抵慎德堂西北柱。两殿北皮在现网相差八格，横墙随柱。
    for x in range(1193,1200):
        b.set(x,69,2038,STONE)
        b.fill(x,70,2038,x,72,2038,"white_terracotta")
        b.set(x,73,2038,TILE)
        b.fill(x,74,2037,x,74,2039,"deepslate_tile_slab")
    # 旧墙在东廊尽头偏西两格，折接外柱，南尽处接穿堂东墙。沿用全部檐柱。
    b.set(1193,70,2048,EDGE)
    b.fill(1193,71,2048,1193,73,2048,"white_terracotta")
    for z in range(2049,2125):
        if b.get(1194,70,z) not in (None,"air"):
            continue
        if 2080<=z<=2082 or 2104<=z<=2106:
            b.set(1194,73,z,"dark_oak_log[axis=z]")
        elif z in (2079,2083,2103):
            b.fill(1194,70,z,1194,73,z,POST)
        else:
            b.set(1194,70,z,EDGE)
            b.fill(1194,71,z,1194,73,z,"white_terracotta")
    # 小院东墙门只通东廊。隔墙仍完整，不在此处直穿至慎德堂。
    for z in (2049,2055,2056):
        b.set(1190,70,z,EDGE)
        b.fill(1190,71,z,1190,73,z,"white_terracotta")
    for z in (2050,2054):
        b.fill(1190,70,z,1190,73,z,"stripped_spruce_log")
    b.fill(1190,73,2051,1190,73,2053,"dark_oak_log[axis=z]")
    b.fill(1175,68,2051,1189,68,2053,PATH)
    b.fill(1189,69,2051,1189,69,2053,"stone_brick_stairs[facing=east]")
    # 正殿前廊向东接慎德堂。两端格网已压缩，中段表现为短廊，北出夹院。
    b.fill(1195,69,2079,1199,69,2083,STONE)
    b.fill(1195,69,2080,1199,69,2082,PATH)
    b.fill(1199,70,2080,1199,70,2082,"spruce_stairs[facing=east]")
    b.fill(1196,69,2078,1198,69,2078,"stone_brick_stairs[facing=south]")
    for z in (2079,2083):
        for x in (1195,1199):
            b.set(x,70,z,EDGE)
            b.fill(x,71,z,x,73,z,POST)
        b.fill(1195,73,z,1199,73,z,"dark_oak_log[axis=x]")
        b.fill(1195,74,z,1199,74,z,"dark_prismarine")
    b.fill(1195,75,2079,1199,75,2083,TILE)
    for z in (2078,2084):
        b.fill(1196,75,z,1199,75,z,"deepslate_tile_slab")
    b.fill(1195,76,2080,1199,76,2082,"deepslate_tile_slab")
    b.fill(1195,76,2081,1199,76,2081,TILE)
    b.set(1197,74,2081,"lantern[hanging=true]")
    # 前院角门在穿堂北侧。两廊之间仍是下地的巷路，不连成一片高台。
    b.fill(1195,68,2084,1197,68,2126,PATH)
    b.fill(1195,69,2084,1197,69,2084,"stone_brick_stairs[facing=north]")
    for x in (1195,1197):
        b.fill(x,69,2104,x,69,2106,"stone_brick_slab")
    b.fill(1175,68,2104,1189,68,2106,PATH)
    b.fill(1189,69,2104,1189,69,2106,"stone_brick_stairs[facing=east]")
    # 路随廊端收向慎德堂西檐，北横墙前留地，不做正对实墙的门道。
    b.fill(1195,68,2047,1197,68,2078,PATH)
    b.fill(1198,68,2047,1199,68,2049,PATH)


def _jifu_back_walk(b):
    """卷569图80。北门外沿岸折回，石面只换现有岸顶，不抬水底。"""
    # 保留后院横路，两端在墙内止步。墙外走北门台前，岸肩窄处收一格。
    for x,X in ((1151,1166),(1178,1194)):
        b.fill(x,68,2017,X,68,2017,PATH)
        b.fill(max(1152,x),68,2016,min(1193,X),68,2016,PATH)
    for x,facing in ((1166,"east"),(1178,"west")):
        b.set(x,68,2015,PATH)
        b.fill(x,69,2015,x,69,2016,"stone_brick_stairs[facing="+facing+"]")
    b.fill(1151,68,2018,1151,68,2027,PATH)
    b.fill(1150,68,2019,1150,68,2027,PATH)
    b.fill(1193,68,2018,1194,68,2027,PATH)


def _shende_north_shore(b):
    # 样011-3，性存斋北门外散石。门下旧台阶到岸尖的落差用一皮石接住，
    # 两旁留草岸。台口和东西走线照旧，不向水里出埠。
    for x,z,n in ((1154,2014,4),(1159,2014,3),(1165,2014,1),(1166,2013,3),
                  (1176,2013,5),(1184,2013,2),(1189,2012,3)):
        for u in range(x,x+n):
            b.set(u,66,z,"andesite" if u%2 else "tuff")
            if (u+z)%3:b.set(u,67,z,"mossy_cobblestone" if u%2 else "andesite")
    for x in range(1169,1176):
        b.set(x,67,2012,"andesite")
        b.set(x,68,2013,"andesite_stairs[facing=south]" if 1170<=x<=1174 else "tuff")

    # 样010-3、样011-3同见慎德堂北檐轴外的岸石。按后图作低矶，
    # 不添石码头，不把旧图角阶和同治烫样的签注并入咸丰末。
    for z,x,heights in ((2007,1223,(66,66,66)),
                        (2008,1221,(66,66,67,67,66,66)),
                        (2009,1220,(66,67,67,68,67,67,67,66)),
                        (2010,1219,(66,67,67,68,68,69,68,67,66)),
                        (2011,1220,(67,68,68,69,69,68,68,67,66)),
                        (2012,1221,(67,68,68,68,67,67,67)),
                        (2013,1222,(67,67,67,67,67))):
        for u,h in enumerate(heights,x):
            b.fill(u,64 if z==2007 else 65,z,u,h-1,z,"tuff")
            m=(u+3*z)%5
            b.set(u,h,z,("andesite","cobblestone","tuff","andesite","mossy_cobblestone")[m])
    for x,z,h in ((1222,2008,67),(1226,2009,68),(1220,2010,68),
                  (1225,2011,69),(1227,2012,68),(1221,2013,67),
                  (1224,2012,69),(1224,2013,68),(1223,2013,68),
                  (1224,2017,68),(1225,2017,68)):
        b.set(x,h,z,"andesite_slab")


def _west_palace(b):
    # 011-3 西路。005 等图的间数以二册表一和《数字再现》表八核名。
    _land(b,(349,799),(378,829))
    _walk(b,(357,792),(357,826),r=2)
    _walk(b,(352,815),(363,815))
    # 两侧游廊分接穿堂，西止后檐、东绕至前檐。南面明间踏跺前不架横廊。
    gallery(b,1152,69,2048,1152,2113)
    gallery(b,1152,69,2113,1155,2113,width=3)
    gallery(b,1192,69,2048,1192,2125)
    gallery(b,1192,69,2125,1189,2125,width=3)
    _range(b,(352,800),(352,792.5),(362,792.5),(362,800),fence=True)
    # 北门见 011-3。花瓦、颜色由后世设计参拟。
    gx,gz=P(357,792.5)
    b.fill(gx-5,69,gz-1,gx+5,74,gz+1,"air")
    gate(b,gx,69,gz,w=9,d=5,facing="n",style="garden")
    for s in (-1,1):
        b.fill(gx+s*5,69,gz,gx+s*5,73,gz,"white_terracotta")
        b.fill(gx+s*4,73,gz-2,gx+s*4,73,gz+2,TEAL)
    # 以檐柱心计，前庭五十尺、小院十五尺，留 33、10 格。
    # 后殿进深一丈八尺，前后廊各四尺。台明一尺四寸、穿堂一尺二寸，均取一格。
    for cz,r,d,h,title in ((2038,18,18,9,"性存齋"),(2068,18,23,9,"基福堂"),(2119,16,15,8,"")):
        x,z=_hall(b,357,288+cz/4,2*r+1,d,5,"palace","juan",base=1,h=h,inside=False)
        n,s=z-(d-1)//2,z+d//2
        axes=(-r,-11,-4,4,11,r) if title else (-r,-10,-3,3,10,r)
        _measured_front(b,x,70,n,axes,h,n+2)
        _measured_front(b,x,70,s,axes,h,s-3)
        if title:
            _jifu_inner(b,x,z,n,s,title)
        else:
            _jifu_passage(b,x,z)
        _jifu_colours(b,x,n,s,axes,title)
    _west_yard(b)
    # 斜桥东头，甬路和板下纵梁同标高。沿用原桥生成的梁，不将梁脚改作铺路石。
    bridge_feet=[(x,68,z) for x,z in ((1130,2063),(1131,2059),(1131,2063),(1132,2060),(1132,2064))
                 if b.get(x,68,z)==BEAM and b.get(x,69,z)==WOOD]
    _walk(b,(347,803),(346,811),(346,821),(350,824))
    for p in bridge_feet:
        b.set(*p,BEAM)
    _jifu_south_yards(b)
    for u,v,w in [(373,829,33),(377,834,21)]:
        _hall(b,u,v,w,7,5,"service",o=1)
    _jifu_nine(b)
    _jifu_lane171(b)
    _shende(b)
    _walk(b,(348,798),(351,795),(357,795),(370,795),(377,795))
    _walk(b,(349.75,797.25),(349.75,796.25),(351,795))
    # 三孔高平桥东引坡。只铺陆上甬路，避免路石压过纵梁或伸到明水上方。
    # 旧线经 X1141..1144 的平接段，踏面照留。
    approach=B()
    _walk(approach,(348,833),(353,832),(357,834),(357,839))
    for (x,y,z),mat in approach.blocks.items():
        if 1135<=x<=1140 and 2178<=z<=2181:
            if b.get(x,y,z)==BEAM:
                continue
            if x<=1136 and b.get(x,70,z) and not b.get(x,y,z):
                continue
        b.set(x,y,z,mat)
    _jifu_east_boundary(b)
    _jifu_back_walk(b)
    _shende_north_shore(b)
    _view(b,"基福堂",357,815)


def _tongdao_backstage(b,x,z):
    """倒座两卷。样005-35的平面、样010-23-2的柱高，柱位以半格轴折整。"""
    left,right=x-10,x+9
    north,tie,south=z+10,z+18,z+32
    cols=(left,x-4,x+3,right)
    # 图96样005-35。收进旧横廊中段，后卷通至南檐，地板同台面等高。
    # 西夹道撤去旧廊尽头的孤柱。东面接邻廊仍留旧柱、旧铺地。
    b.fill(left-2,69,south-7,right,77,south-1,"air")
    b.fill(left-1,69,north-1,right+1,69,south+1,STONE)
    b.fill(left-1,70,north-1,right,70,south+1,EDGE)
    b.fill(right+1,70,north-1,right+1,70,south-3,EDGE)
    b.set(right,70,south+1,"smooth_stone_slab")
    b.fill(left,70,north,right,70,south,WOOD)
    for u in (left,right):
        b.fill(u,71,north,u,71,south,STONE)
        b.fill(u,72,north,u,76,south,"white_terracotta")
    # 两卷交接处留窄带。后卷北缘东钻山门前可横行，只在梁下挂短木。
    for r in (north,tie,south-2,south):
        for u in cols:
            b.set(u,71,r,EDGE)
            b.fill(u,72,r,u,76,r,POST)
        b.fill(left,77,r,right,77,r,"dark_oak_log[axis=x]")
    for u in cols:
        b.fill(u,77,north,u,77,south,"dark_oak_log[axis=z]")
    for r in (tie+2,south-2):
        b.fill(left,76,r,right,76,r,"dark_oak_log[axis=x]")
    for u in (x-4,x+3):
        b.set(u,75,tie+2,"dark_oak_slab[type=top]")
    # 后卷按悬山处理，仅出一格。两山山尖随屋面升高。
    for r in range(north-1,south+2):
        d=min(abs(r-j) for j in (north,tie,tie+2,south))
        h=78+d//2
        for u in (left,right):
            if north<r<south and h>78:b.fill(u,78,r,u,h-1,r,"white_terracotta")
        b.fill(left-1,h,r,right+1,h,r,TILE if d%2 else "deepslate_tile_slab")
        if d%2==0:b.fill(left-1,h-1,r,right+1,h-1,r,TILE)
        if d in (1,3):b.fill(left, h-1,r,right,h-1,r,"stripped_spruce_log[axis=x]")
        for u in (left-1,right+1):
            b.set(u,h-1,r,"dark_oak_log[axis=z]")
            b.set(u,h,r,"polished_deepslate" if d%2 else "polished_deepslate_slab")
    # 横廊撤入后卷，原有照明保留两侧，移挂到梁下。
    for u in (x-7,x+6):
        b.set(u,75,south-2,"lantern[hanging=true]")
    # 台后收口两侧的槛窗照旧。朝南一列另按图96的分格，不能把
    # 样011-3靠内一排的开口与此图靠外一排的开口并做两层门窗。
    for a,c in ((left,x-4),(x+3,right)):
        b.fill(a+1,71,north,c-1,72,north,BEAM)
        b.fill(a+1,73,north,c-1,75,north,PAPER)
        b.fill(a+1,76,north,c-1,76,north,BEAM)
        for t in (a+2,c-2):
            b.fill(t,73,north,t,75,north,"mangrove_planks")
        b.fill(a+1,71,south,c-1,71,south,"white_terracotta")
        b.fill(a+1,72,south,c-1,72,south,BEAM)
        b.fill(a+1,73,south,c-1,75,south,PAPER)
        b.fill(a+1,76,south,c-1,76,south,BEAM)
        b.fill(a+3,73,south,a+3,75,south,"mangrove_planks")
        b.fill(a+1,72,south+1,c-1,72,south+1,"dark_oak_slab[type=top]")
    # 南面明间按四分，靠两柱各收两扇。开合、槛高与棂样仅示意。
    b.fill(x-3,75,south,x+2,75,south,"dark_oak_log[axis=x]")
    b.fill(x-3,76,south,x+2,76,south,RAIL)
    for u in (x-3,x+2):
        b.fill(u,71,south-1,u,72,south,"mangrove_planks")
        b.fill(u,73,south-1,u,74,south,RAIL)
        b.set(u,75,south-1,"dark_oak_slab[type=top]")
    b.fill(x-2,70,south,x+1,70,south,"dark_oak_log[axis=x]")
    # 图80明间外踏道。台阶宽度依门口折整，两侧收边。
    b.fill(x-3,69,south+1,x+2,69,south+2,STONE)
    b.fill(x-2,70,south+1,x+1,70,south+1,"stone_brick_stairs[facing=north]")
    b.fill(x-2,69,south+2,x+1,69,south+2,"stone_brick_stairs[facing=north]")
    for u in (x-3,x+2):
        b.set(u,70,south+1,EDGE)
        b.set(u,70,south+2,"stone_brick_slab")
    # 后台东一间游廊及钻山门二座有记载。两口暂在东西向两卷的东山各开一处。
    # 西山两卷交界的缺口接西夹道，方位见图96。门宽、门扇、踏级为推排。
    for u,r in ((right,tie-4),(right,tie+2),(left,tie-1)):
        b.fill(u,71,r,u,74,r+1,"air")
        b.fill(u,75,r-1,u,75,r+2,"dark_oak_log[axis=z]")
        for j in (r-1,r+2):
            b.fill(u,71,j,u,74,j,"stripped_dark_oak_log")
    b.fill(right+1,70,tie-6,right+1,70,tie+5,WOOD)
    b.fill(right+1,75,tie-6,right+1,75,tie+5,"dark_oak_log[axis=z]")
    b.fill(right+1,76,tie-6,right+1,76,tie+5,"deepslate_tile_slab")
    for j in (tie-6,tie+5):
        b.set(right+1,76,j,EDGE)
        b.set(right+1,74,j,"dark_oak_slab[type=top]")
    for k in (tie-1,tie):
        b.set(left-1,70,k,"stone_brick_stairs[facing=east]")
        b.set(left-2,69,k,"stone_brick_stairs[facing=east]")
    # 保留原梳妆镜的意象，移到各次间靠墙处，门内与前后卷之间不设茶具。
    for q in (x-7,x+6):
        _mirror(b,q,71,tie+5,True,1)
        b.fill(q-1,71,tie+4,q+1,71,tie+4,"dark_oak_slab[type=top]")
        _lamp(b,q,71,tie+1,4)
        _lamp(b,q,71,tie-5,4)

    # 由台后较宽的明间收至扮戏房窄明间。外两翼封，正中屏背与两道出入口相间。
    b.fill(x-5,70,z+8,x+4,70,north,WOOD)
    b.fill(x-5,76,z+8,x+4,76,north,"dark_oak_log[axis=x]")
    for u in (x-5,x+4):
        b.fill(u,71,z+9,u,75,z+9,BEAM)
    b.fill(x-2,71,z+8,x+1,76,z+8,BEAM)
    b.fill(x-1,72,z+8,x,75,z+8,"mangrove_planks")
    for j in (x-2,x+1):
        b.fill(j,73,z+7,j,75,z+7,"birch_trapdoor[open=true,facing=south]")
    # 两处场口对着收窄后的明间，后台内侧可横向互通。
    for u in (x-4,x+2):
        b.fill(u,71,z+8,u+1,75,z+9,"air")


def _court_stage(b,x,z):
    """同道堂倒座。咸丰九年重檐，前北后台南，台上无天井、无二层登楼设施。"""
    _tongdao_backstage(b,x,z)
    # 二十四尺方，明十四、次各五，取 3+9+3 格。半格轴略向西，让出后台东廊。
    left,right=x-8,x+7
    front,back=z-7,z+8
    b.fill(left-2,69,front-2,right+2,70,back,EDGE)
    b.fill(left-1,70,front-1,right+1,70,back,WOOD)
    # 台口踏道参卷569图80、99居中收边，外宽约为台基的四成。
    # 以台口半格轴分六格踏面和两道同坡边石。图96未标阶数，仍取旧两级。
    b.fill(x-4,69,z-10,x+3,69,z-10,STONE)
    for j in (0,1):
        b.fill(x-3,70-j,z-10-j,x+2,70-j,z-10-j,"stone_brick_stairs[facing=south]")
        for u in (x-4,x+3):
            b.set(u,70-j,z-10-j,"polished_andesite_stairs[facing=south]")
    # 旧台面与后台、同道堂齐高，侧沿露明处做半格散水踏边。
    for u in (left-3,right+3):
        b.fill(u,69,front-2,u,69,back-2,"stone_brick_slab")
    # 样005-35、010-23-2三面各七槛，台阶当中留口，两侧七段通长。
    for u in (left-2,right+2):
        for i in range(17):
            b.set(u,71,front-1+i,POST if i in (0,2,4,6,10,12,14,16) else RAIL)
    for i in range(1,19):
        if i not in (9,10):
            b.set(left-2+i,71,front-1,POST if i in (3,5,8,11,14,16) else RAIL)
    # 后沿两肩接围栏，只在屏背两边留进出场门。
    for u in (left-1,left+1,left+2,right-2,right-1,right+1):
        b.set(u,71,back,RAIL)
    # 四角抹角梁从正面柱头接至侧面柱头。下檐柱顶距台面八格。
    for u in (left,right):
        for v in (front,back):
            i=3 if u==left else -3
            k=3 if v==front else -3
            for a,c in ((u,v),(u+i,v),(u,v+k)):
                b.set(a,71,c,EDGE)
                b.fill(a,72,c,a,78,c,POST)
            b.branch(u+i,78,v,u,78,v+k,BEAM)
            b.set(u+i,77,v+k,"dark_oak_slab[type=top]")
        b.fill(u,79,front,u,79,back,"dark_oak_log[axis=z]")
        b.fill(u,78,front+1,u,78,back-1,"mangrove_planks")
    for v in (front,back):
        b.fill(left,79,v,right,79,v,"dark_oak_log[axis=x]")
        b.fill(left+1,78,v,right-1,78,v,"mangrove_planks")
    # 抹角中段承托上檐。天花止于梁圈内，五分格仅表现在檐间，无假楼面。
    for i in range(-11,11):
        for j in range(-10,12):
            a,c=abs(i+.5)-.5,abs(j-.5)-.5
            r=max(a,c)
            u,v=x+i,z+j
            if r<=6:
                b.set(u,80,v,"stripped_spruce_log" if r==6 else WOOD)
                if r==6:b.set(u,79,v,BEAM)
            if r in (4,5) and min(a,c)==4:
                b.set(u,79,v,BEAM)
            if r>=6:
                h=79+(10-int(r))//2+int(min(a,c)>=9)
                b.set(u,h,v,TILE if r in (7,9) else "deepslate_tile_slab")
                if r>=8 or h>80:
                    b.set(u,h-1,v,BEAM if r==10 else TILE)
            if r==5:
                b.set(u,81,v,POST)
                b.set(u,82,v,POST if min(a,c) in (1,3,5) else PAPER)
                b.set(u,83,v,BEAM)
            if r<=7:
                # 上檐参图99、100取歇山，后檐不架空桥。
                h=84+(7-int(max(c,a-3)))//2
                if a==5 and h>85:b.fill(u,84,v,u,h-2,v,"red_terracotta")
                b.fill(u,h-1,v,u,h,v,TILE)
                if c==0 and a<=4:b.set(u,h+1,v,"polished_deepslate_slab")
    for u in (left+3,right-3):
        for v in (front+3,back-3):
            b.set(u,78,v,BEAM)
        _lamp(b,u,71,back-3,5)


def _tongdao_brick_trim(b,x,z):
    """样1203注三引九年四月十二日旨。同道堂北面平台、游廊改安砖挂落。"""
    # 只沿北房檐下和西廊外侧加灰砖，上出一皮，间中浅收。花样、齿数从简。
    for r in (z-21,z-13):
        for u in range(x-12,x+13):
            k=(u-x+12)%8
            b.set(u,76,r,STONE)
            b.set(u,75,r,"stone_brick_slab[type=top]" if k in (3,5) else STONE)
            if k in (0,1,7):
                b.set(u,74,r,"stone_brick_slab[type=top]")
    bays=(z-20,z-14,z-9,z-3,z+2)
    for v,w in zip(bays,bays[1:]):
        for j in range(v,w+1):
            b.set(x-17,76,j,STONE)
            b.set(x-17,75,j,STONE if j in (v,w) else "stone_brick_slab[type=top]")
            if j in (v,w):b.set(x-17,74,j,"stone_brick_slab[type=top]")


def _platform_room(b,x,z,r,d):
    """贴后檐的小平台房，北窗、实顶、三面压边。"""
    b.fill(x-r,69,z-d,x+r,69,z+d,STONE)
    b.fill(x-r,70,z-d,x+r,70,z+d,WOOD)
    for s in (-1,1):
        b.fill(x+s*r,71,z-d,x+s*r,75,z+d,"white_terracotta")
        b.fill(x-r,71,z+s*d,x+r,75,z+s*d,BEAM)
        b.fill(x-r+1,73,z+s*d,x+r-1,74,z+s*d,PAPER)
        b.fill(x+s*r,77,z-d,x+s*r,77,z+d,"smooth_stone_slab")
        b.fill(x-r,77,z+s*d,x+r,77,z+s*d,"smooth_stone_slab")
    b.fill(x-r,76,z-d,x+r,76,z+d,STONE)
    b.fill(x-1,71,z+d,x+1,74,z+d,"air")
    _couch(b,x,71,z-d+2,1,"green")


def _bedchamber_wings(b,x,z):
    _qingyan_platforms(b,x)
    # 同道堂北添平台房。与三间前的夹道等高，三个门口不再隔着整格落差。
    for dx in (-8,0,8):
        q=x-40+dx
        _platform_room(b,q,z-17,4,3)
        # 咸丰九年三月新盖平台用绿油，斑竹仅以槛板横带取意。旧堂柱色不随改。
        for row in (z-20,z-14):
            b.fill(q-4,75,row,q+4,75,row,"stripped_warped_stem[axis=x]")
            for i in (-4,4):
                b.fill(q+i,71,row,q+i,75,row,"stripped_warped_stem")
            for i in range(-3,4):
                if row==z-14 and abs(i)<=1:continue
                b.set(q+i,71,row,"warped_planks")
                b.set(q+i,72,row,"bamboo_block[axis=x]" if abs(i)!=2 else "warped_planks")
                if abs(i)==2:b.fill(q+i,73,row,q+i,74,row,"stripped_warped_stem")
    # 共用的隔墙待三间全落完再留门，以免后一间的山墙堵住前一间的口。
    for jamb in (x-44,x-36):
        b.fill(jamb,71,z-17,jamb,74,z-16,"air")
        b.fill(jamb,75,z-17,jamb,75,z-16,"dark_oak_log[axis=z]")
    u,v=x-52,z-4
    b.fill(u,69,v-9,u+23,69,v-8,STONE)
    b.fill(u,70,v-9,u+23,70,v-8,EDGE)
    _tongdao_walk(b,u,v)
    _tongdao_brick_trim(b,x-40,z)
    _qinghui(b,x,z)


def _east_roll(b,cols,north,south,e,green=False):
    """东翼短卷。按各自的内外柱线放檩，山墙齐收，两坡合在平缓卷顶。"""
    left,right=cols[0],cols[-1]
    timber="stripped_warped_stem" if green else "stripped_spruce_log"
    # 清晖堂北出廊而南边收在外檐，两院前房相反。进深分别为十七、十五格。
    if green:
        levels=(0,1,1,2,3,4,5,7,8,10,11)
    else:
        levels=(0,1,1,2,3,4,5,6,8,9)
    for z in range(north-2,south+3):
        i=min(z-north+2,south+2-z)
        y=e+1+levels[i]//2
        b.fill(left,y-1,z,right,y-1,z,TILE if i else timber+"[axis=x]")
        b.fill(left,y,z,right,y,z,TILE if levels[i]%2 else "deepslate_tile_slab")
        for u in (left,right):
            if y>=e+3:
                b.fill(u,e+1,z,u,y-2,z,"white_terracotta")
            b.set(u,y-1,z,timber+"[axis=z]")
            b.set(u,y,z,"polished_deepslate" if levels[i]%2 else "polished_deepslate_slab")
        if i in (2,5,8,len(levels)-1) and y-2>e:
            b.fill(left+1,y-2,z,right-1,y-2,z,"dark_oak_log[axis=x]")
        for u in cols[1:-1]:
            if y-2>e:
                b.fill(u,e+1,z,u,y-2,z,"dark_oak_log[axis=z]")
    for u in cols:
        b.fill(u,e,north-1,u,e,south+1,timber+"[axis=z]")
        for z,d in ((north-1,"south"),(south+1,"north")):
            b.set(u,e-1,z,("warped" if green else "spruce")+"_stairs[half=top,facing="+d+"]")


def _qinghui_screen(b):
    """卷0第77、78页样007-17著录清辉堂玻璃屏风。置东次间，屏座和开光属推拟。"""
    x=1348
    # 两脚跨在东次间柱缝内侧。透光屏心不接屋梁，也不横截朝湖视线。
    for z in (2023,2027):
        b.fill(x,71,z,x,75,z,"stripped_dark_oak_log")
        for s in (-1,1):
            b.set(x+s,71,z,"dark_oak_stairs[facing="+("west" if s==1 else "east")+"]")
        b.set(x,76,z,"dark_oak_slab")
    b.fill(x,72,2024,x,72,2026,BEAM)
    b.set(x,72,2025,"stripped_spruce_log[axis=z]")
    b.fill(x,73,2024,x,75,2026,"light_blue_stained_glass")
    b.fill(x,76,2024,x,76,2026,"spruce_slab")
    for z in (2024,2026):
        b.set(x,71,z,"dark_oak_slab[type=top]")


def _qinghui_room(b,q):
    # 明间北向，西次间外接套殿。没有清晖堂各间家具清单，案、架、窗榻只取室内用途。
    _qinghui_screen(b)
    _table(b,1336,71,2024,"ink")
    # 西山低书格止在套殿门北，门外可以一直走进明间。
    for z in range(2021,2027):
        b.set(1333,71,z,BEAM)
        b.set(1333,74,z,"dark_oak_slab")
        if z in (2021,2024,2026):
            b.fill(1333,72,z,1333,73,z,"stripped_dark_oak_log")
        else:
            b.set(1333,72,z,"bookshelf")
            b.set(1333,73,z,"spruce_slab" if z==2022 else "bookshelf")
    b.set(1333,74,2024,BEAM)
    b.set(1333,75,2024,"lantern")
    # 东间坐处避开屏脚，窗下长榻朝北。案几留在东山，沿南窗仍能走到窗前。
    _couch(b,1351,71,2032,2,"red")
    for z in (2023,2025):
        b.set(1353,71,z,"dark_oak_fence")
    b.fill(1353,72,2023,1353,72,2025,"spruce_slab[type=top]")
    b.set(1353,73,2024,"flower_pot")
    b.set(1351,71,2024,"dark_oak_stairs[facing=west]")
    b.fill(1354,71,2027,1354,72,2029,BEAM)
    b.fill(1354,73,2027,1354,73,2029,"dark_oak_slab")
    b.set(1354,72,2028,"stripped_spruce_log[axis=z]")
    b.set(1354,73,2029,"lantern")
    for u in (1339,1347):
        for j in (2021,2030):
            b.set(u,77,j,BEAM)
            b.set(u,76,j,"lantern[hanging=true]")
        for j,d in ((2022,"north"),(2029,"south")):
            b.set(u,77,j,"dark_oak_stairs[facing="+d+",half=top]")
    # 两条压边引到北门，东、西与套殿同为木地。
    for u in (q-3,q+3):
        b.fill(u,70,2021,u,70,2033,"stripped_spruce_log[axis=z]")


def _qinghui_windows(b,cols):
    """后湖一面明间开门，次间窗在内柱。另一面不出阶，窗下留一整道室内廊步。"""
    post="stripped_warped_stem"
    for z in (2020,2034):
        for j,(u,v) in enumerate(zip(cols,cols[1:])):
            mid=(u+v)//2
            if j==1 and z==2020:
                # 北向槅扇束在两旁，净口五格。横披同窗棂相接。
                for k in (u+1,v-1):
                    b.fill(k,71,z,k,76,z,"warped_planks")
                    b.fill(k,73,z,k,75,z,"warped_fence")
                    # 九年添盖殿宇槅扇画斑竹。以一道竹节横带代绘，收扇依两侧返向，保留净口。
                    b.set(k,72,z,"bamboo_block[axis=x]")
                    side="east" if k==u+1 else "west"
                    b.fill(k,71,z-1,k,76,z-1,f"warped_trapdoor[open=true,facing={side}]")
                b.fill(u+2,76,z,v-2,76,z,"warped_fence")
                continue
            b.fill(u+1,71,z,v-1,71,z,STONE)
            b.fill(u+1,72,z,v-1,72,z,post+"[axis=x]")
            for a in range(u+1,v):
                # 北窗内侧一扇向廊下支开，南檐仍是整排槛窗。分框、支起姿态按房深取舍。
                mullion=(a==mid if v-u==7 else abs(a-mid)==1)
                b.fill(a,73,z,a,76,z,post if mullion else PAPER)
                if not mullion:
                    b.set(a,75,z,"warped_planks" if z==2020 else "warped_fence")
                if z==2020 and not mullion and (a>mid if j==0 else a<mid):
                    b.fill(a,73,z,a,74,z,"air")
                    b.set(a,75,z-1,"warped_trapdoor[half=top]")
        b.fill(cols[0]+1,77,z,cols[-1]-1,77,z,"warped_planks")


def _suite_panels(b,c,z,door=False,west=False):
    """咸丰九年新增平台绿油，绦环、裙板取斑竹分带。两侧北屋门扇开向推拟。"""
    post="stripped_warped_stem"
    rail=post+"[axis=x]"
    for k in range(-3,4):
        q=c+k
        if door and abs(k)<2:
            b.fill(q,71,z,q,74,z,"air")
            b.set(q,75,z,"warped_fence")
        else:
            b.set(q,71,z,rail)
            b.set(q,72,z,"cyan_terracotta")
            b.fill(q,73,z,q,75,z,PAPER)
            if door:
                b.set(q,75,z,rail)
                if abs(k)==2:
                    b.fill(q,71,z,q,72,z,post)
                    b.fill(q,73,z,q,74,z,"warped_fence")
            elif west:
                b.set(q,75,z,rail)
                if not k:b.fill(q,71,z,q,75,z,post)
            elif abs(k)==2:
                b.fill(q,71,z,q,75,z,post)
            else:
                b.set(q,74,z,"warped_fence")
    if door:
        for k in (-2,2):
            q=c+k
            b.fill(q,71,z-1,q,72,z-1,"warped_planks")
            b.fill(q,73,z-1,q,74,z-1,"warped_fence")
            b.set(q,75,z-1,post+"[axis=z]")


def _suite_east(b,a):
    """咸丰九年东套殿。北端平台与正殿梢间以北的平房齐，南段通东西两山。"""
    post="stripped_warped_stem"
    trim="warped_planks"
    b.fill(a-4,69,2016,a+3,69,2034,STONE)
    b.fill(a-3,70,2016,a+3,70,2034,WOOD)
    b.fill(a-4,70,2016,a-4,70,2034,EDGE)
    b.fill(a-4,71,2016,a-4,75,2022,"white_terracotta")
    b.fill(a-4,76,2016,a+3,76,2024,STONE)
    b.fill(a-4,77,2016,a+3,77,2016,"smooth_stone_slab")
    b.fill(a-4,77,2016,a-4,77,2020,"smooth_stone_slab")
    # 南屋北门入平台，北屋只取一连间。平台南边的窗门沿九年复原图的分界。
    _suite_panels(b,a,2016)
    _suite_panels(b,a,2025,True)
    b.fill(a-3,76,2025,a+3,76,2025,post+"[axis=x]")
    b.fill(a-3,71,2034,a+3,72,2034,trim)
    b.fill(a-3,73,2034,a+3,75,2034,PAPER)
    b.fill(a-3,74,2034,a+3,74,2034,post+"[axis=x]")
    for k in (-2,2):
        b.fill(a+k,71,2034,a+k,75,2034,post)
    b.fill(a-3,76,2034,a+3,76,2034,post+"[axis=x]")
    b.fill(a-4,71,2016,a-4,75,2016,post)
    for r in (-3,3):
        b.fill(a+r,76,2017,a+r,76,2024,"dark_oak_log[axis=z]")
    # 穿过两山的门上留透棂。东南门边借清晖堂西山的内柱，保留柱础。
    for u in (a-4,a+4):
        for v in (2027,2031):
            b.fill(u,72 if u>a and v==2031 else 71,v,u,76,v,post if u>a else POST)
        b.fill(u,71,2028,u,74,2030,"air")
        b.fill(u,75,2028,u,75,2030,"warped_fence")
        b.fill(u,76,2028,u,76,2030,"dark_oak_log[axis=z]")
    b.fill(a-5,71,2028,a-5,74,2030,"air")
    # 低脊不侵入正殿大檐，西端贴原山面。檐下南窗短榻面向北。
    for v in range(2024,2036):
        rise=min(v-2024,2035-v)
        top=77+rise//2
        b.fill(a-3,top-1,v,a+3,top-1,v,TILE if rise>1 else trim)
        b.fill(a-3,top,v,a+3,top,v,TILE if rise%2 else "deepslate_tile_slab")
        if top>=79:
            b.fill(a-3,77,v,a+3,77,v,"dark_oak_log[axis=x]")
    for z in (2027,2031):
        b.fill(a-3,76,z,a+3,76,z,"dark_oak_log[axis=x]")
    b.fill(a-2,71,2032,a+2,71,2033,BEAM)
    b.fill(a-1,72,2032,a+1,72,2033,"green_carpet")
    b.fill(a-1,71,2031,a+1,71,2031,"spruce_slab")
    for k in (-2,2):
        b.fill(a+k,72,2032,a+k,72,2033,"spruce_slab")
    # 咸丰九年三、四月《旨意档》。东套殿和北平台的绿框内分出绦环一带。
    # 竹节横纹代绘饰，非以整竹砌墙。正殿原柱、东邻清晖堂不随之改色。
    for u in (-3,-1,0,1,3):
        for v in (2016,2034):
            b.set(a+u,72,v,"bamboo_block[axis=x]")
    for d in (-1,1):
        b.set(a+3*d,72,2025,"bamboo_block[axis=x]")
        b.set(a+2*d,72,2024,"bamboo_block[axis=z]")
        b.set(a+2*d,71,2024,post+"[axis=z]")
    _couch(b,a,71,2018,2,"green")
    b.fill(a+3,71,2020,a+3,71,2022,BEAM)
    b.set(a+3,72,2021,"lantern")
    b.set(a-2,75,2021,"lantern[hanging=true]")
    b.set(a,75,2027,"lantern[hanging=true]")


def _qinghui_shore_turn(b):
    """卷569图80，清晖堂北阶绕东山到院北门。依实岸收窄，不挪墙、踏跺及湖线。"""
    # 北阶端铺到第二折，三格边石均有原岸承托。正面横段贴阶石，东山外让出坡脚。
    b.fill(1342,68,2014,1348,68,2014,PATH)
    b.set(1349,68,2014,"andesite_slab")
    b.fill(1348,68,2015,1354,68,2015,EDGE)
    b.fill(1348,68,2016,1356,68,2016,PATH)
    b.fill(1356,68,2017,1356,68,2025,PATH)
    b.fill(1357,68,2024,1357,68,2025,PATH)
    # 图88-2参照临水岸石。仅替露土，不扩岸，不把图中石群看成整道垂直石堤。
    for x,z in ((1348,2014),(1350,2015),(1351,2015),(1352,2015),(1353,2015),
                (1354,2015),(1355,2015),(1356,2016)):
        b.set(x,66,z,"tuff" if x in (1351,1352,1355) else "andesite")
        if x!=1348:
            b.set(x,67,z,"andesite" if x in (1351,1352,1356) else "cobblestone")
    b.set(1355,68,2015,"tuff")
    # 切过原有低地，到墙门前再起半步。北支到临水石前止，石形与各步分界推拟。
    b.fill(1358,68,2024,1358,68,2025,"smooth_stone_slab")
    b.fill(1359,67,2024,1369,67,2025,PATH)
    b.fill(1367,68,2025,1369,68,2025,"smooth_stone_slab")
    b.fill(1367,68,2026,1369,68,2026,PATH)
    b.fill(1367,67,2023,1368,67,2023,"smooth_stone_slab")
    b.fill(1367,66,2022,1368,66,2022,EDGE)
    for x,z,mat in ((1366,2022,"andesite"),(1367,2021,"tuff"),(1368,2021,"andesite"),
                    (1369,2022,"cobblestone"),(1369,2023,"andesite")):
        b.set(x,67,z,mat)
    b.set(1368,68,2021,"cobblestone_slab")
    b.set(1369,68,2022,"andesite_slab")


def _suite_east_returns(b,a):
    """保留两山贯通的净宽。门扇随门柱内折属推拟，绦环用横纹代画斑竹。"""
    for u in (a-3,a+3):
        for v in (2027,2031):
            if v==2027:
                b.set(u,71,v,"warped_planks")
                b.set(u,72,v,"bamboo_block[axis=x]")
                b.fill(u,73,v,u,74,v,"warped_trapdoor[open=true,facing=north]")
            else:
                # 南柱内紧挨榻侧一格过道，贴山收薄扇，不占去床头。
                face="east" if u<a else "west"
                b.fill(u,71,v,u,74,v,f"warped_trapdoor[open=true,facing={face}]")
            b.set(u,75,v,"warped_planks")


def _six_west_gable_end(b):
    """样011-3与015-2。西山方窗以南的墙线收在前檐柱，夹院口仍向南开。"""
    b.fill(1336,70,2087,1336,70,2088,STONE)
    b.fill(1336,71,2087,1336,75,2088,"white_terracotta")


def _qinghui(b,x,z):
    """清晖堂。不沿用西侧旧阁的北墙和全园图。卷569图80、88-2，卷0页215注2。"""
    # 复原图三间合约24格、进深约17格。东北角保留原岸界，柱心取23格。
    q=x+39
    cols=(q-11,q-4,q+4,q+12)
    left,right=cols[0],cols[-1]
    b.land(q+9,2017,q+12,2025)
    b.fill(left,69,2017,right,69,2035,STONE)
    b.fill(left,70,2017,right,70,2035,EDGE)
    b.fill(left+1,70,2018,right-1,70,2019,PATH)
    b.fill(left+1,70,2020,right-1,70,2033,WOOD)
    # 北面留旧阶和台沿。横铺石径转至云步旧路尽端，南面横巷不另立阶。
    b.fill(q-4,69,2015,q+4,69,2016,EDGE)
    b.fill(q-3,69,2015,q+3,69,2015,"stone_brick_stairs[facing=south]")
    b.fill(q-3,70,2016,q+3,70,2016,"stone_brick_stairs[facing=south]")
    for u in (q-4,q+4):
        b.set(u,69,2015,"smooth_stone_slab")
        b.set(u,70,2016,"smooth_stone_slab")
    b.fill(x+23,68,2014,q-2,68,2014,PATH)
    b.fill(x+23,68,2015,q-5,68,2015,EDGE)
    # 东、西齐山。西端接套殿和低平台。北廊宽三格，南面窗在外檐。
    for u in (left,right):
        b.fill(u,71,2017,u,71,2034,STONE)
        b.fill(u,72,2017,u,77,2034,"white_terracotta")
    b.fill(left,69,2016,left,70,2016,EDGE)
    b.fill(left,71,2016,left,75,2016,"stripped_warped_stem")
    b.set(left,76,2016,STONE)
    for v in (2017,2020,2031,2034):
        b.fill(left,78,v,right,78,v,"stripped_warped_stem[axis=x]")
        for u in cols:
            b.set(u,71,v,EDGE)
            b.fill(u,72,v,u,77,v,"stripped_warped_stem")
        if v in (2017,2034):
            b.fill(left+1,77,v,right-1,77,v,"warped_planks")
    for u in cols:
        b.fill(u,78,2017,u,78,2034,"dark_oak_log[axis=z]")
    for leftcol,rightcol in zip(cols,cols[1:]):
        for u in (leftcol+1,rightcol-1):
            b.set(u,76,2017,"warped_stairs[facing="+("west" if u==leftcol+1 else "east")+",half=top]")
    _east_roll(b,cols,2017,2034,78,True)
    _qinghui_windows(b,cols)
    _qinghui_room(b,q)
    _suite_east(b,x+24)
    _suite_east_returns(b,x+24)
    _qinghui_shore_turn(b)


def _suite_north(b,x,south):
    """套殿北平台。图上只可量总宽，按一连间表现，不强分三窄间。"""
    north=2016
    b.fill(x-4,69,north,x+4,69,south-1,STONE)
    b.fill(x-4,70,north,x+4,70,south-1,WOOD)
    b.fill(x-3,71,north+1,x+3,75,south-1,"air")
    for dx in (-4,4):
        b.fill(x+dx,71,north,x+dx,75,south-1,"white_terracotta")
        b.fill(x+dx,77,north,x+dx,77,south-1,"smooth_stone_slab")
    for dx in (-4,4):
        b.fill(x+dx,71,north,x+dx,75,north,"stripped_warped_stem")
    _suite_panels(b,x,north,west=True)
    _suite_panels(b,x,south,True)
    b.fill(x-4,76,north,x+4,76,south-1,STONE)
    b.fill(x-4,77,north,x+4,77,north,"smooth_stone_slab")
    _couch(b,x,71,north+3,2,"green")
    _lamp(b,x+2,71,north+5,3)


def _shende_east_gallery(b):
    """慎德堂东夹院东沿。咸丰八年添廊，与同道堂西山四间平台廊分开。"""
    # 故宫书00003904东朱列、书00004883戏院西列。十档取相对节奏，
    # 廊深四尺折三格，向西敞，东为灰墙。台高九寸从低取齐原阶下地坪。
    b.fill(1250,68,2043,1250,68,2090,EDGE)
    b.fill(1251,68,2043,1251,68,2094,PATH)
    b.fill(1252,68,2043,1252,68,2093,STONE)
    # 北阶下首格通院。中段不依图上短划穿门，西面五格台石前不落柱。
    for a,c in ((2044,2076),(2079,2091)):
        b.fill(1252,69,a,1252,69,c,STONE)
        b.fill(1252,70,a,1252,73,c,"white_terracotta")
    # 七尺柱身连柱脚折五格。两边檩下以短牙收住横梁。西留一格露天。
    b.fill(1250,74,2043,1250,74,2090,"dark_oak_log[axis=z]")
    b.fill(1252,74,2043,1252,74,2091,"dark_oak_log[axis=z]")
    b.fill(1250,75,2043,1250,75,2090,"deepslate_tile_stairs[facing=east]")
    b.fill(1251,75,2043,1251,75,2090,TILE)
    b.fill(1251,76,2043,1251,76,2090,"deepslate_tile_slab")
    b.fill(1252,75,2043,1252,75,2091,"deepslate_tile_stairs[facing=west]")
    for z in (2048,2053,2057,2061,2067,2072,2076,2081,2086):
        b.set(1250,69,z,EDGE)
        b.fill(1250,70,z,1250,72,z,POST)
        b.set(1250,73,z,TEAL)
        b.set(1251,74,z,"dark_oak_log[axis=x]")
        for dz,side in ((-1,"south"),(1,"north")):
            b.set(1250,73,z+dz,"dark_oak_stairs[facing="+side+",half=top]")
    # 北端书00004885折向同道堂。梁跨旧阶口，高一格与平台压顶相接。
    b.fill(1250,75,2041,1252,75,2042,"dark_oak_log[axis=z]")
    b.fill(1250,76,2041,1252,76,2042,STONE)
    b.fill(1250,74,2043,1252,74,2043,"dark_oak_log[axis=x]")
    b.fill(1252,70,2044,1252,73,2044,POST)
    b.set(1252,73,2043,"dark_oak_stairs[facing=south,half=top]")
    # 书00003904朱列北止于横廊，书00004885在此折向平台。用两枋接高低檩，
    # 牙子从原后柱一侧取式，阶前不增落地柱，保留两列上行。
    for side in (1250,1252):
        b.set(side,74,2042,"dark_oak_stairs[half=top,facing=south]")
    b.set(1250,73,2043,"dark_oak_stairs[half=top,facing=south]")
    # 后台西山口穿过既有两蹬。只在阶顶接短披，不造上层连廊。
    for z in (2076,2079):
        b.fill(1252,70,z,1252,73,z,"stripped_dark_oak_log")
        b.set(1253,75,z,"dark_oak_log[axis=x]")
    b.fill(1252,74,2076,1252,74,2079,"dark_oak_log[axis=z]")
    b.fill(1252,75,2076,1252,75,2079,TILE)
    b.fill(1253,75,2077,1253,75,2078,"dark_oak_log[axis=z]")
    b.fill(1253,76,2076,1253,76,2079,TILE)
    # 北梃上头的旧山檐比门心高一层，顺横木接至旧檩下。
    b.set(1253,77,2076,"dark_oak_log[axis=x]")
    # 南端借旧横廊端柱。贴檐下穿向原侧阶，避开南廊既有半瓦。
    b.set(1250,73,2090,"dark_oak_stairs[facing=south,half=top]")
    b.fill(1252,70,2091,1252,73,2091,POST)
    b.fill(1251,74,2091,1252,74,2091,"dark_oak_log[axis=x]")
    b.set(1252,74,2092,TILE)
    # 南端转向西登原横廊。朝西的旧阶从北侧横入会差一整格，接半级。
    b.fill(1251,69,2093,1251,69,2094,"stone_brick_slab")


def _tongdao_walk(b,u,v):
    """咸丰九年西山外添平台游廊四间。按卷569图80推北至平台房，南接慎德堂横廊。"""
    # u 是堂西山，v 是西窗。廊宽取四格，最南柱沿用横廊转角柱。
    line=u-4
    bays=(v-16,v-10,v-5,v+1,v+6)
    b.fill(line,69,bays[0],u-1,69,v+8,STONE)
    b.fill(line,70,bays[0],u-1,70,v+8,WOOD)
    for zz in bays:
        if zz!=bays[-1]:
            b.set(line,71,zz,EDGE)
            b.fill(line,72,zz,line,74,zz,"stripped_warped_stem")
        b.fill(line,75,zz,u-1,75,zz,"dark_oak_log[axis=x]")
    b.fill(line,75,bays[0],line,75,bays[-1],"stripped_warped_stem[axis=z]")
    b.fill(u-1,75,bays[0],u-1,75,v+8,"dark_oak_log[axis=z]")
    b.fill(line,76,bays[0],u-1,76,v+8,STONE)
    b.fill(line,77,bays[0],line,77,bays[-1],"smooth_stone_slab")
    b.fill(line,77,bays[0],u-1,77,bays[0],"smooth_stone_slab")
    # 北头留出岸路，台明按现地两蹬。南口原横廊向东通前廊。
    b.fill(u-2,70,v-15,u-1,70,v-15,"stone_brick_stairs[facing=south]")
    b.fill(u-2,70,v-16,u-1,70,v-16,"air")
    b.fill(u-2,69,v-16,u-1,69,v-16,"stone_brick_stairs[facing=south]")
    b.fill(u-2,69,v+9,u-1,69,v+9,STONE)
    b.fill(u-2,70,v+9,u-1,70,v+9,"stone_brick_stairs[facing=north]")
    b.fill(u-2,69,v+10,u-1,69,v+10,"stone_brick_stairs[facing=north]")
    # 样005-13、004-2-1、005-27-1西山方窗，里口五尺。四间廊在窗外转入前檐。
    b.fill(u,71,v-1,u,71,v+1,"dark_oak_log[axis=z]")
    b.fill(u,72,v-1,u,74,v+1,"light_gray_stained_glass_pane")
    b.fill(u,75,v-1,u,75,v+1,"dark_oak_log[axis=z]")
    for i in (-2,2):
        b.fill(u,72,v+i,u,74,v+i,"mangrove_planks")
    b.fill(u-1,71,v-1,u-1,71,v+1,"dark_oak_trapdoor[open=true,facing=west]")


def _tongdao_bays(b,x,z):
    """卷1页84、116，十二尺五寸、十三尺、十二尺五寸。檐柱、内柱、梁头同线。"""
    for s in (-1,1):
        a,c=x+5*s,x+4*s
        # 三间均取八格，移正穿梁和脊下短柱。只换梁架，瓦面仍用原卷棚。
        for v in range(z-7,z+8):
            for h in range(77,81):
                src=b.get(a,h,v)
                if src in (POST+"[axis=z]","red_terracotta"):
                    b.set(a,h,v,b.get(c,h,v) or "air")
                    b.set(c,h,v,src)
        b.fill(a,71,z+7,a,75,z+7,"air")
        for row in (z-7,z+4,z+7):
            b.set(c,71,row,"smooth_quartz")
            b.fill(c,72,row,c,75,row,POST)
        for sign in (-1,1):
            v=z+8*sign
            b.fill(a,75,v,a,76,v,"air")
            b.set(a+s,77,v,"air")
            b.set(a,77,v+sign,"air")
            b.set(c,77,v+sign,"dark_oak_stairs[half=top,facing="+("north" if sign>0 else "south")+"]")
            b.set(c,77,v,"cyan_terracotta")
            b.set(c,76,v,"chiseled_sandstone")
            b.set(c,75,v,"lantern[hanging=true]")
            for k in (-1,1):
                b.set(c+k,77,v,"dark_prismarine_stairs[half=top,facing="+("east" if k<0 else "west")+"]")
        # 双间框支摘窗，前两间、后三间。上下扇分带，细棂与槛板色取近。
        for row in (z-7,z+4):
            for i in range(-3,4):
                u=x+8*s+i
                b.fill(u,71,row,u,72,row,"mangrove_planks")
                b.fill(u,73,row,u,74,row,POST if abs(i)==1 else PAPER)
                b.set(u,75,row,POST if abs(i)==1 else "mangrove_fence")
        # 明间门扇向两侧收，薄叶附柱，不截断通行。
        for k in range(71,76):
            m="mangrove" if k<=72 or k==75 else "dark_oak"
            b.set(c-s,k,z+4,m+"_trapdoor[open=true,facing="+("east" if s<0 else "west")+"]")
        b.fill(c,76,z-7,c,76,z+4,BEAM)


def _tongdao_interior(b,x,z):
    """样005-27-1左半图，西栏杆罩、东碧纱橱，后内柱缝镜面向北。"""
    _tongdao_bays(b,x,z)
    # 后檐的床贴着窗。矮床与镜槛前后相连，镜光只在北面，南面保留格心。
    b.fill(x-3,71,z-7,x+3,72,z-7,BEAM)
    b.fill(x-3,73,z-7,x+3,75,z-7,PAPER)
    for i in (-1,1):
        b.fill(x+i,73,z-7,x+i,75,z-7,POST)
    # 卷二续表四。靠北高床九寸五分，接矮床五寸。后内柱缝镜槛下给矮床中段留口。
    b.fill(x-3,71,z-6,x+3,71,z-5,"spruce_slab")
    b.fill(x-3,71,z-4,x+3,71,z-4,"dark_oak_trapdoor[half=bottom,facing=north]")
    # 罩口在高床南沿，床面上留四格。两侧直脚落在地面，镜面朝向北床。
    b.fill(x-3,76,z-5,x+3,76,z-5,"dark_oak_log[axis=x]")
    b.fill(x-2,75,z-5,x+2,75,z-5,"dark_oak_slab[type=top]")
    for i in (-3,3):
        b.fill(x+i,71,z-5,x+i,75,z-5,"dark_oak_fence")
    b.fill(x-3,71,z-3,x+3,76,z-3,BEAM)
    for i in (-3,-1,1,3):
        b.fill(x+i,73,z-3,x+i,75,z-3,"light_blue_stained_glass")
        b.fill(x+i,73,z-2,x+i,75,z-2,"birch_trapdoor[open=true,facing=south]")
        b.set(x+i,72,z-2,"dark_oak_trapdoor[open=true,facing=south]")
        b.set(x+i,76,z-2,"dark_oak_stairs[half=top,facing=north]")
    # 床进深两段各约二格。后内柱线不移，镜槛两端落实地，中间缩脚到床后。
    b.fill(x-2,71,z-3,x+2,71,z-3,"dark_oak_trapdoor[half=bottom,facing=north]")
    b.fill(x-2,71,z-2,x+2,71,z-2,"dark_oak_trapdoor[open=true,facing=south]")
    b.fill(x-2,72,z-3,x+2,72,z-3,"dark_oak_stairs[half=top,facing=south]")
    # 西次间后内柱缝八方罩。明间相邻的西缝是装栏杆的敞罩，低栏不封中央。
    _screen(b,x-8,71,z-3,True,"octagon")
    for side in (-1,1):
        q=x+side*4
        for v in range(-6,5):
            if v in (-6,-3,4):
                b.fill(q,71,z+v,q,76,z+v,POST)
                continue
            if v in (-5,-4):
                if side>0:b.fill(q,71,z+v,q,76,z+v,BEAM)
                continue
            b.fill(q,76,z+v,q,76,z+v,BEAM)
            if v in (-1,0,1):
                b.set(q,75,z+v,"dark_oak_slab[type=top]")
                continue
            if side<0:
                b.fill(q,71,z+v,q,72,z+v,RAIL)
                b.set(q,75,z+v,"spruce_fence")
            else:
                b.fill(q,71,z+v,q,72,z+v,BEAM)
                b.fill(q,73,z+v,q,75,z+v,"green_stained_glass_pane")
    # 东次间的顺山小床在后，过圆光罩向南，镜在东山，前内柱落地罩内横置长床。
    _screen(b,x+8,71,z-2,True,"round")
    b.fill(x+10,71,z-6,x+11,71,z-5,BEAM)
    b.fill(x+10,72,z-6,x+11,72,z-5,"red_carpet")
    # 样005-27-1第22项。后金柱缝落地罩已改天然飞罩，和南侧圆光罩分列。
    b.fill(x+5,76,z-4,x+11,76,z-4,"dark_oak_log[axis=x]")
    for side in (-1,1):
        u=x+8+3*side
        b.fill(u,74,z-4,u,75,z-4,"mangrove_fence")
        b.set(u-side,75,z-4,"dark_oak_stairs[half=top,facing="+("west" if side<0 else "east")+"]")
        b.set(u-2*side,75,z-4,"dark_oak_trapdoor[half=top,facing=north]")
    b.fill(x+12,72,z-1,x+12,75,z+1,BEAM)
    b.fill(x+11,73,z-1,x+11,75,z,"light_blue_stained_glass")
    b.fill(x+11,73,z+1,x+11,75,z+1,BEAM)
    b.fill(x+11,72,z-1,x+11,72,z+1,"dark_oak_slab[type=top]")
    b.fill(x+11,76,z-1,x+11,76,z+1,BEAM)
    b.fill(x+5,71,z+2,x+11,71,z+3,WOOD)
    b.fill(x+6,72,z+2,x+10,72,z+3,"green_carpet")
    b.fill(x+5,76,z+2,x+11,76,z+2,"dark_oak_log[axis=x]")
    for i in (5,11):
        b.fill(x+i,72,z+2,x+i,75,z+2,BEAM)
        b.set(x+i,72,z+3,"dark_oak_slab")
        b.set(x+(6 if i==5 else 10),75,z+2,"dark_oak_fence")
    # 西次间前窗床长六尺宽三尺，上有飞罩，两旁不落柱。
    b.fill(x-9,71,z+2,x-6,71,z+3,BEAM)
    b.fill(x-9,72,z+2,x-6,72,z+3,"red_carpet")
    b.fill(x-11,76,z+2,x-5,76,z+2,"dark_oak_log[axis=x]")
    for i in (-11,-5):
        b.fill(x+i,74,z+2,x+i,75,z+2,"dark_oak_fence")
    b.set(x-10,75,z+2,"dark_oak_stairs[half=top,facing=west]")
    b.set(x-6,75,z+2,"dark_oak_stairs[half=top,facing=east]")
    _tablet(b,x,76,z+7,"同道堂")


def _west_suite(b,x,z):
    """样005-27-1西套殿。北墙随正殿西梢北壁，东门入床罩旁，西门让同道堂顺山床。"""
    b.fill(x-4,69,z-4,x+4,69,z+5,STONE)
    # 卷569页101记同道堂套殿瓷砖墁地，依两殿间位置试比附，砖色未详。
    b.fill(x-4,70,z-4,x+4,70,z+5,PATH)
    b.fill(x-3,70,z-3,x+3,70,z+4,"quartz_bricks")
    b.fill(x-3,71,z-3,x+3,76,z+4,"air")
    # 卷1页115注，旧套殿地皮至顶格八尺五寸六分，折五格半。
    b.fill(x-3,76,z-3,x+3,76,z+4,"spruce_slab[type=top]")
    b.fill(x-3,76,z-2,x+3,76,z-2,"dark_oak_log[axis=x]")
    b.set(x,75,z-2,"lantern[hanging=true]")
    for k in (-4,5):
        b.fill(x-4,71,z+k,x+4,76,z+k,BEAM)
        b.fill(x-3,73,z+k,x+3,75,z+k,PAPER)
        for i in (-1,1):
            b.fill(x+i,73,z+k,x+i,75,z+k,POST)
    for dx,dz in ((-4,1),(4,-2)):
        b.fill(x+dx,71,z-3,x+dx,76,z+4,BEAM)
        b.fill(x+dx,71,z+dz,x+dx,75,z+dz+1,"air")
        for v in (-4,0,5):
            b.fill(x+dx,71,z+v,x+dx,76,z+v,POST)
        # 两山设筒子板，图面见对扇开线。按量准宽二尺五寸，在两壁收扇，净宽一又八分之五格。
        # 重盖后的门心不详，错开旧口通行，不重挖同道堂的床脚与西梢的后金柱。
        for j,face in ((dz,"south"),(dz+1,"north")):
            for h in range(71,76):
                m="spruce" if 73<=h<=74 else "dark_oak"
                b.set(x+dx,h,z+j,m+"_trapdoor[open=true,facing="+face+"]")
    # 样005-13、005-27-1均作南床上飞罩，后半间另有带栏的罩。
    # 东口仍接西梢床侧。西口避同道堂顺山床与圆光罩脚，拆盖后两门错位为折中。
    b.fill(x-3,71,z+3,x+3,71,z+4,WOOD)
    b.fill(x-2,72,z+3,x+2,72,z+4,"green_carpet")
    b.fill(x-3,75,z+2,x+3,75,z+2,"dark_oak_log[axis=x]")
    b.fill(x-3,75,z,x+3,75,z,"dark_oak_log[axis=x]")
    for side in (-1,1):
        u=x+3*side
        b.fill(u,71,z,u-side,71,z,"dark_oak_fence")
        b.fill(u,72,z,u-side,72,z,"dark_oak_trapdoor[half=bottom,facing=north]")
        b.fill(u,73,z,u,74,z,"dark_oak_fence")
        # 两山门边只垂半边罩牙，床前通道的外缘保留三格净高。
        b.set(u,74,z+2,"dark_oak_fence")
        for v in (z,z+2):
            b.set(u-side,74,v,"dark_oak_stairs[half=top,facing="+("west" if side<0 else "east")+"]")
    for k in range(-5,7):
        h=77+min(k+5,6-k)//2
        b.fill(x-4,h-1,z+k,x+4,h,z+k,TILE)


def _qingyan_roof(b,x):
    """样005-28-6及卷569图83。后金柱交接，保留两梢后檐，山面以博风板收口。"""
    # 坡面以半格计，檐柱在 2046、2023、2011，金柱在 2042、2027、2015。
    # 图83剖面两侧檐檩至金檩皆升三尺，前卷再升三尺五寸、四尺，后卷二尺五寸余、二尺九寸余。
    main=(2,2,3,4,5,6,7,8,9,10,12,13,15,16,18)
    back=(2,2,3,4,5,6,7,8,9,10,11,13,15,16)
    xbeam="dark_oak_log[axis=x]"
    tie="dark_oak_log[axis=z]"
    # 正殿卷棚歇山，抱厦悬山。正殿后坡只在梢间下行至原后檐。
    for i in range(-23,24):
        a=abs(i)
        q=x+i
        for z in range(2008 if a<=12 else 2020,2050):
            rear=z<2027 and a<=12
            if rear:
                d=min(z-2008,2034-z)
                k=back[d]
                edge=a==12
            else:
                end=23-a
                d=min(z-2020,2049-z)
                k=main[min(end,d) if end<5 else d]
                if end+d<8:
                    k+=round(4*(1-(end+d)/8)**2)
                edge=(end==5 and d>=5 or d==end<=5)
            if edge:
                k+=1
            h=79+k//2
            mat="polished_deepslate" if edge else TILE
            b.set(q,h,z,mat if k%2 else "deepslate_tile_slab")
            b.set(q,h-1,z,mat if k%2==0 else "deepslate_tile_slab[type=top]")
            # 前檐朱红五彩、后檐绿油取色。只收檐口一层，不让素木板遮住檐枋。
            if z in (2049,2008) and k%2==0:
                trim=("mangrove_planks" if i%4 else TEAL) if z==2049 else "warped_planks"
                b.set(q,h-1,z,trim)
            if h>=81:
                b.set(q,h-2,z,tie if a in (4,12,20) else WOOD)
            # 两端山花及后抱厦博风。高处顺坡封板，檐下保留门窗净口。
            if not rear and a==18 and d>5 and h>=82:
                b.fill(q,80,z,q,h-2,z,"white_terracotta")
                b.set(q,h-2,z,tie)
            if rear and a==12 and h>=81:
                b.fill(q,79,z,q,h-2,z,WOOD)
                b.set(q,h-2,z,tie)
    # 两架按图83可辨的檩心取整，后金共用。原后檐檩保留两梢，卷顶各并列两道。
    for z,y,r in ((2046,79,20),(2042,81,18),(2038,83,18),(2035,86,18),
                  (2034,86,18),(2031,83,18),(2027,81,18),
                  (2024,83,12),(2022,85,12),(2020,85,12),
                  (2018,83,12),(2015,81,12),(2011,79,12)):
        b.fill(x-r,y,z,x+r,y,z,xbeam)
        if y==81:
            b.fill(x-r,80,z,x+r,80,z,BEAM)
    for s in (-1,1):
        b.fill(x+12*s,79,2023,x+20*s,79,2023,xbeam)
        # 山端收在抱厦博风，梢间后檐不伸入罩内。
        b.fill(x+12*s,79,2020,x+12*s,80,2026,tie)
        b.fill(x+20*s,78,2023,x+20*s,78,2046,tie)
        for i in (4,12):
            q=x+i*s
            b.fill(q,80,2015,q,80,2042,tie)
            b.fill(q,82,2031,q,82,2038,tie)
            b.fill(q,85,2034,q,85,2035,tie)
            b.fill(q,82,2018,q,82,2024,tie)
            b.fill(q,84,2020,q,84,2022,tie)
            for z in (2031,2038,2018,2024):
                b.set(q,81,z,"stripped_spruce_log")
            for z in (2034,2035):
                b.fill(q,83,z,q,84,z,"stripped_spruce_log")
            for z in (2020,2022):
                b.set(q,83,z,"stripped_spruce_log")


def _houhu_cloud_rocks_142(b):
    """样010-3、011-3。中轴云步下还有一道横路，过路才是出岸叠石。"""
    # 样011-3的石趾偏东，约四个路宽。只落在原岸前四排单层浅水。
    # 每列从原实底叠起，东高西低，向两边收尖。这里不出直埠或下水阶。
    for z,x,top in (
        (1996,1303,(65,66,66,65)),
        (1997,1302,(65,67,67,67,67,66,65)),
        (1998,1301,(65,66,67,67,67,67,67,66,65)),
        (1999,1299,(65,66,66,67,66,66,66,67,67,66,66)),
    ):
        for u,h in enumerate(top,x):
            # 水际不触发高台加土。明露石面下沿现浅床咬住一层根石。
            b.fill(u,64,z,u,h-1,z,'tuff' if (u+z)%3 else 'andesite')
            b.set(u,h,z,('andesite','cobblestone','mossy_cobblestone','tuff','andesite')[(u+z*2)%5])
    for x,z,y in ((1304,1996,67),(1302,1997,66),(1306,1997,68),
                  (1302,1998,67),(1307,1998,68),(1308,1998,67),
                  (1300,1999,67),(1303,1999,67),(1304,1999,67),(1305,1999,67),
                  (1307,1999,68),(1309,1999,67)):
        b.set(x,y,z,'andesite_slab' if (x+z)%3 else 'cobblestone_slab')
    # 退进两肩接回原有三格路尽头，给人留向北望湖的路。
    for x in (1300,1301,1302,1306,1307):
        b.set(x,65,2000,'tuff')
        b.set(x,66,2000,'andesite' if x%2 else 'mossy_cobblestone')
    b.set(1301,67,2000,'cobblestone_slab')
    b.set(1307,67,2000,'tuff')


def _houhu_west_walk_142(b):
    """图80的西半段沿岸折路，路面转折随实岸取位，非逐阶实测。"""
    # 性存斋北门外，原低一级的石面上又生了整层草土。落半级，再接干矶。
    b.land(1169,2011,1175,2011,67)
    for x in range(1169,1176):
        # 让末级落在原干岸内的实心石脚上，不把北侧浅水卷入自动垫土。
        b.fill(x,64,2012,x,66,2012,'tuff' if x%2 else 'andesite')
        b.set(x,65,2011,'andesite')
        b.set(x,66,2011,'tuff')
        b.set(x,67,2011,'andesite' if x in (1171,1172,1173) else 'mossy_cobblestone')
        b.set(x,68,2012,'andesite_slab' if 1170<=x<=1174 else 'andesite')
    # 同道堂西山接慎德堂横廊处，故宫书00004885在折角两边点出卧石。
    # 只取现存交角，北端添平台后的边角不照早样外移。
    for x,z,h in ((1244,2037,1),(1245,2037,2),(1246,2037,1),(1246,2036,1),
                  (1247,2036,2),(1247,2035,2),(1247,2034,1)):
        b.set(x,69,z,'andesite' if h==1 else 'tuff')
        if h==2:
            b.set(x,70,z,'mossy_cobblestone' if z==2036 else 'andesite_slab')
    b.set(1246,70,2037,'cobblestone_slab')
    b.set(1244,69,2036,'andesite_slab')
    # 门外原石路止于东墙头。穿慎德堂北矶南侧，两次借坡，再向北折接同道堂。
    # 只锁已核过的低岸顶，防止铺面参与地形生成后回埋低档。
    def strip(z,a,c,y,stone):
        if y==67:
            b.land(a,z,c,z,67)
        b.fill(a,y,z,c,y,z,stone)
    for z,x in ((2016,1222),(2015,1221)):
        if z==2016:
            strip(z,1194,1194,68,PATH)
            b.set(1195,68,z,'andesite_stairs[facing=west]')
        strip(z,1196 if z==2016 else 1216,x-1,67,PATH if z==2016 else EDGE)
        b.set(x,68,z,'andesite_stairs[facing=east]')
        strip(z,x+1,x+5,68,PATH if z==2016 else EDGE)
        b.set(x+6,68,z,'andesite_stairs[facing=west]')
        strip(z,x+7,1234,67,EDGE if z==2016 else PATH)
    b.set(1195,68,2017,'andesite_stairs[facing=west]')
    strip(2017,1196,1217,67,EDGE)
    # 两列石面北收，保留西廊口原台阶和墙根。各段顺地面折进，不横跨水槽。
    for z,a,c in ((2014,1233,1245),(2013,1233,1250),(2012,1249,1261),
                  (2011,1249,1264),(2010,1262,1270),(2009,1263,1276),
                  (2008,1271,1281),(2007,1275,1283),(2006,1282,1284),
                  (2005,1283,1284)):
        strip(z,a,c,67,PATH if z%2 else EDGE)
    for x in (1249,1250):
        b.set(x,68,2014,'andesite_stairs[facing=south]')
    # 两处小转角让出原坡，落石承台阶。西接新折路，东并入原云步前横路。
    for z in (2005,2006):
        b.set(1285,68,z,'smooth_stone_slab')


def _qingyan_base(b,x):
    """前檐、院中套框和匾位沿用原坐标；后廊外的云步依样011-3中轴布置。"""
    for r,z,Z in ((21,2022,2047),(13,2010,2022)):
        b.fill(x-r,69,z,x+r,69,Z,STONE)
        b.fill(x-r,70,z,x+r,70,Z,"smooth_quartz")
        b.fill(x-r+1,70,z+1,x+r-1,70,Z-1,PATH)
    b.fill(x-11,70,2016,x+11,70,2029,WOOD)
    b.fill(x-21,69,2047,x+21,69,2047,"smooth_quartz")
    # 地盘及晚期复原总图前院只辨一处正阶。保留中央七格踏面和垂带。
    b.fill(x-3,69,2048,x+3,69,2048,STONE)
    b.fill(x-3,70,2048,x+3,70,2048,"stone_brick_stairs[facing=north]")
    b.fill(x-3,69,2049,x+3,69,2049,"stone_brick_stairs[facing=north]")
    for s in (-1,1):
        b.fill(x+s*4,69,2048,x+s*4,70,2048,EDGE)
        b.set(x+s*4,69,2049,EDGE)
    # 云步两翼落石错进，保留中路平顺踏面；最低蹬接北岸原坡。
    for z,y,r in ((2009,70,3),(2008,69,3),(2007,68,2)):
        if y==70:
            b.fill(x-r,69,z,x+r,69,z,STONE)
        b.fill(x-r,y,z,x+r,y,z,"stone_brick_stairs[facing=south]")
    for s in (-1,1):
        q=x+s*4
        b.fill(q,69,2009,q,70,2009,"andesite")
        b.set(q,69,2008,"tuff")
        b.set(q,70,2008,"stone_slab")
        b.set(q+s,69,2009,"cobblestone")
        b.set(q+s,70,2009,"stone_slab")
        b.fill(q,68,2007,q,69,2007,"andesite")
        b.set(q-s,68,2007,"stone")

    # 样011-3北岸石路横过云步前，再向两侧回折。沿现有陆地取三级踏步。
    # 低处定标高，免铺石影响地势后将云步最下一蹬埋入地中。
    # 保留旧驳岸以上的低岸肩。只取原有陆地，最靠水一线低一格。
    for lo,hi,z in ((-16,3,2000),(-22,10,2001),(-22,14,2002),(-20,17,2003)):
        b.land(x+lo,z,x+hi,z,66 if z<=2001 else 67)
    b.land(x-18,2004,x+17,2006,67)
    for z in (2004,2005,2006):
        b.fill(x-18,67,z,x+17,67,z,PATH if z==2005 else EDGE)
    # 样011-3正轴石路在回折路外继续北行，尽处叠石。依现有干岸缩短，不造水埠。
    for i in (-1,0,1):
        u=x+i
        b.fill(u,66,2000,u,66,2001,PATH if i==0 else EDGE)
        b.set(u,67,2002,"stone_brick_stairs[facing=south]")
        b.set(u,67,2003,PATH if i==0 else EDGE)
    for s in (-1,1):
        b.set(x+s*2,67,2000,"andesite_slab")
        b.set(x+s*2,67,2001,"cobblestone" if s<0 else "stone_slab")
        b.set(x+s*3,67,2001,"stone_slab" if s<0 else "andesite")
    for s,i,step in ((-1,17,2008),(1,16,2010)):
        q=x+s*i
        b.land(q-1,2007,q+1,step-1,67)
        for j in (-1,0,1):
            u=q+j
            mat=PATH if j==0 else EDGE
            b.fill(u,67,2007,u,67,step-1,mat)
            b.set(u,68,step,"stone_brick_stairs[facing=south]")
            b.fill(u,68,step+1,u,68,2014,mat)
        for k in (2012,2013,2014):
            b.fill(q+2*s,68,k,q+6*s,68,k,PATH if k==2013 else EDGE)


def _qingyan_frame(b,x):
    """正殿五间，前廊四格，室内十五格；抱厦三间，含原后廊十二格，另后廊四格。"""
    red=POST
    green="stripped_warped_stem"
    axis=(-20,-12,-4,4,12,20)
    # 两道檐柱通廊，装修都归金柱线。后金柱缝跨两屋，后檐原线留罩及两梢板壁。
    for row in (2046,2042,2027,2023,2015,2011):
        r=20 if row>=2023 else 12
        h=78 if row in (2046,2011) else 79
        finish=red if row>=2027 else green
        for dx in axis:
            if abs(dx)>r:continue
            q=x+dx
            b.set(q,71,row,EDGE)
            b.fill(q,72,row,q,h-1,row,finish)
            if row in (2046,2011):
                b.fill(q,h+1,row,q,h+1,row+(4 if row==2011 else -4),"dark_oak_log[axis=z]")
        b.fill(x-r,h,row,x+r,h,row,TEAL if row!=2027 else BEAM)
        if h==79:
            b.fill(x-r,78,row,x+r,78,row,"dark_oak_log[axis=x]")
    for s in (-1,1):
        q=x+s*20
        b.fill(q,71,2024,q,71,2041,STONE)
        b.fill(q,72,2024,q,77,2041,"white_terracotta")
        for z in (2027,2032,2037):
            b.fill(q,72,z,q,77,z,POST)
        # 咸丰五年山面支摘窗；八、九年新增平台房在其外侧，保留窗下槛。
        q=x+s*12
        b.fill(q,71,2016,q,72,2022,"warped_planks")
        b.fill(q,73,2016,q,77,2022,PAPER)
        for z in (2017,2020):
            b.fill(q,73,z,q,77,z,green)
        b.fill(q,75,2016,q,75,2022,"warped_planks")
        b.fill(q,78,2011,q,78,2023,TEAL)
        b.fill(q,78,2024,q,78,2042,"dark_oak_log[axis=z]")
    _qingyan_roof(b,x)


def _qingyan_windows(b,x):
    """卷569页120–122。四扇隔扇门、前檐玻璃、后抱厦双间框与两梢假窗。"""
    # 咸丰八年七月十七区分朱红大木与斑竹外檐装修。四扇门各收两扇，
    # 留原五格通路，横披三扇。画竹以绿油边和节状横带意译。
    green="stripped_warped_stem"
    bar=green+"[axis=x]"
    pane="light_gray_stained_glass_pane"
    for s in (-1,1):
        q=x+s*3
        b.fill(q,71,2041,q,76,2042,green+"[axis=z]")
        b.fill(q,72,2041,q,72,2042,"warped_planks")
        b.fill(q,73,2041,q,75,2042,"warped_fence")
    for c in range(x-16,x+17,8):
        for k in range(-3,4):
            u=c+k
            # 横披与普通三扇上窗的分界落在共同的两道间框。
            light=abs(k) not in (1,3)
            b.set(u,77,2042,PAPER if light else green)
            if c!=x+8:
                b.set(u,76,2043,"warped_trapdoor[half=top,facing=south]")
            if c==x:continue
            b.set(u,71,2042,STONE)
            b.set(u,72,2042,bar)
            if c==x+8:
                # 东次间内一整片见方六尺四寸。四格高，外口约五格。
                # 两道活见竖在玻璃外侧，不能把内片分成三块。
                b.fill(u,73,2042,u,76,2042,green if abs(k)==3 else pane)
                # 槛外薄横条兜住竖棂下端，廊下仍可过人。
                if abs(k)<=2:
                    b.set(u,73,2043,"warped_trapdoor[half=top,facing=south]")
                    b.set(u,77,2043,"warped_trapdoor[half=bottom,facing=south]")
                if abs(k)==1:
                    b.fill(u,74,2043,u,76,2043,"warped_fence")
            elif c==x-16:
                # 西梢下窗玻璃屉外口宽八尺四分，高四尺七寸六分。分中嵌两片。
                b.fill(u,73,2042,u,75,2042,pane if abs(k) in (1,2) else green)
                b.set(u,76,2042,PAPER if light else green)
            else:
                # 西次、东梢下窗三扇，每扇各嵌一块。
                b.fill(u,73,2042,u,74,2042,pane if light else green)
                b.set(u,75,2042,bar)
                b.set(u,76,2042,PAPER if light else green)
    b.fill(x-3,78,2042,x+3,78,2042,bar)
    # 卷569图85及页121。旧后檐三间窗随抱厦北挪。上三扇不另加横披。
    # 西下两玻璃，东下内两片玻璃、外两道活见竖，明间下三扇。
    for i in (-8,0,8):
        c=x+i
        b.fill(c-3,71,2015,c+3,72,2015,"warped_planks")
        for k in range(-3,4):
            q=c+k
            glass=green if not k or (i>0 and abs(k)==3) else "light_gray_stained_glass_pane"
            lattice=green if abs(k)==1 else PAPER
            b.fill(q,73,2015,q,75,2015,glass if i else lattice)
            b.fill(q,76,2015,q,77,2015,lattice)
            if i>0 and abs(k)==1:
                b.fill(q,73,2014,q,75,2014,"warped_fence")
        b.fill(c-3,76,2014,c+3,76,2014,"warped_trapdoor[half=bottom,facing=north]")
        if i>0:
            b.fill(c-3,72,2014,c+3,72,2014,"warped_trapdoor[half=top,facing=north]")
    # 窗槛、门扇与抱厦北檐柱之间是整条后廊，不让通用门面再截一道。
    # 原有檐下彩画与两侧灯，随柱位收正。后廊不照搬前檐的五彩。
    for z,r,d in ((2046,20,1),(2011,12,-1)):
        b.fill(x-r,78,z,x+r,78,z,TEAL)
        for s in (-1,1):
            for dx in range(4,r+1,8):
                q=x+s*dx
                b.set(q,78,z+d,"chiseled_sandstone" if d==1 else "warped_planks")
                b.set(q,78,z+d*2,"dark_oak_stairs[facing="+("north" if d==1 else "south")+",half=top]")
                for j in (-1,1):
                    if abs(q+j-x)>r:continue
                    b.set(q+j,78,z+d,"dark_prismarine_stairs[facing="+("east" if j<0 else "west")+",half=top]")
                if dx==12:
                    b.set(q,77,z+d,"lantern[hanging=true]")


def _qingyan_platforms(b,x):
    """咸丰八年末至九年添的平台房。保留南面实墙，斑竹假窗朝北，门位推拟。"""
    for side in (-1,1):
        q=x+16*side
        b.fill(q-3,69,2016,q+3,69,2022,STONE)
        b.fill(q-3,70,2016,q+3,70,2022,WOOD)
        b.fill(q-3,71,2016,q+3,75,2016,BEAM)
        b.fill(q-2,73,2016,q+2,74,2016,PAPER)
        b.fill(q,73,2016,q,74,2016,"stripped_warped_stem")
        b.fill(q-3,76,2016,q+3,76,2022,STONE)
        b.fill(q-3,77,2016,q+3,77,2016,"smooth_stone_slab")
        # 沿后廊两头回折进门，山墙窗及两梢后墙都不断开。
        u=x+side*14
        b.fill(u,69,2013,u,69,2015,STONE)
        b.fill(u,70,2013,u,70,2015,"smooth_quartz")
        b.fill(u,71,2016,u-side,74,2016,"air")
        b.fill(q-3,71,2023,q+3,77,2023,"white_terracotta")
        b.fill(q-3,71,2022,q+3,75,2022,"warped_planks")
        for i in range(-3,4):
            a=q+i
            if side<0:
                # 咸丰九年西梢后檐原墙不拆。假支摘窗从北面镶，窗心贴墙，分上支下摘。
                m="stripped_warped_stem" if i%2 else "birch_trapdoor[open=true,facing=north]"
                b.fill(a,72,2022,a,74,2022,m)
                if i%2==0:b.set(a,73,2022,"warped_slab[type=top]")
            else:
                b.fill(a,72,2022,a,74,2022,"stripped_warped_stem" if abs(i)==2 else "cyan_terracotta")
                b.set(a,73,2022,"warped_planks")
        _couch(b,q+side,71,2018,1,"green")
        b.set(q,75,2020,"lantern[hanging=true]")


def _qingyan_inner(b,x):
    """样005-27-1，正殿前后金柱 Z2042、2027。西套殿的床不并入西梢。"""
    # 次间近明间为碧纱橱，西梢隔扇有真假门，东山床北另通套殿。
    for s in (-1,1):
        for dx in (4,12):
            q=x+s*dx
            if dx==12 and s>0:
                # 东次间东缝飞罩，两脚收在前后柱边，不另砌一道通长隔断。
                b.fill(q,77,2028,q,77,2041,BEAM)
                for v,t in ((2028,1),(2041,-1)):
                    b.fill(q,71,v,q,76,v,POST)
                    b.fill(q,75,v+t,q,76,v+t,RAIL)
                    b.set(q,76,v+2*t,RAIL)
                b.fill(q,71,2024,q,76,2024,POST)
                b.fill(q,76,2025,q,77,2026,BEAM)
            else:
                _partition(b,q,71,2034,6,h=7)
                b.fill(q,71,2041,q,77,2041,BEAM)
            b.fill(q,78,2028,q,78,2041,"dark_oak_log[axis=z]")
        # 后金缝喜报平安飞罩。东西两道都要保留穿行净口。
        for k in range(-3,4):
            q=x+s*8+k
            b.set(q,77,2027,GOLD if k==0 else BEAM)
            if abs(k)>=2:
                b.fill(q,78-abs(k),2027,q,76,2027,"dark_oak_fence")
        # 抱厦中间与两次间之间留口，床边及罩脚各一小段栏杆。
        q=x+s*4
        for k in (2018,2021):
            b.fill(q,71,k,q,76,k,"stripped_spruce_log")
            b.fill(q,71,k,q,72,2016 if k==2018 else 2022,RAIL)
        b.fill(q,76,2016,q,77,2022,BEAM)
        # 明间后金至旧后檐两侧作万代长春飞罩，柱间能横向联络。
        b.fill(q,77,2024,q,77,2026,BEAM)
        for v in (2024,2026):
            b.fill(q,75,v,q,76,v,"dark_oak_fence")
        b.fill(q,78,2016,q,78,2026,"dark_oak_log[axis=z]")
        # 小灯用短吊杆接梁，灯式和东侧几案属于生活场景推拟。
        b.fill(x+s*8,78,2034,x+s*8,85,2034,"chain")
        b.set(x+s*8,77,2034,"lantern[hanging=true]")
        b.set(x+s*8,77,2019,"lantern[hanging=true]")
        b.fill(x+s*8,78,2019,x+s*8,83,2019,"chain")
        b.set(x+s*8,84,2019,"dark_oak_planks")
        b.fill(x+s*16,78,2031,x+s*16,82,2031,"chain")
        b.set(x+s*16,77,2031,"lantern[hanging=true]")
    # 西次西缝，方窗北、门口南。样005-13图面门宽折二格、门高约五格，表四门宽与图量有差。
    q=x-12
    b.fill(q,71,2024,q,77,2026,WOOD)
    b.fill(q,71,2028,q,76,2041,WOOD)
    b.fill(q,73,2033,q,74,2034,"light_blue_stained_glass")
    b.fill(q,71,2036,q,75,2037,"air")
    # 方窗外框和门楣分开收口。并扇仍贴西梢一侧，东望西可直见山面大镜。
    for v in (2032,2035,2038):
        b.fill(q,71,v,q,75,v,BEAM)
    b.fill(q,72,2033,q,72,2034,"dark_oak_log[axis=z]")
    b.fill(q,75,2033,q,75,2034,"dark_oak_log[axis=z]")
    b.fill(q,76,2035,q,76,2038,"dark_oak_log[axis=z]")
    b.fill(q+1,72,2033,q+1,72,2034,"dark_oak_slab[type=top]")
    b.fill(q+1,75,2033,q+1,75,2034,"dark_oak_slab")
    b.fill(q-1,71,2035,q-1,75,2035,BEAM)
    b.fill(q-1,73,2035,q-1,74,2035,PAPER)
    # 卷569图66补足卷1页120、121跨缝。西次间槛窗中段向北双开，槛底按通行推拟。
    q=x-8
    b.fill(q-3,77,2030,q+3,77,2030,BEAM)
    b.fill(q-1,76,2030,q+1,76,2030,PAPER)
    for s in (-1,1):
        u=q+2*s
        b.fill(u,71,2030,u+s,72,2030,BEAM)
        b.fill(u,73,2030,u+s,76,2030,PAPER)
        b.fill(u,75,2030,u+s,75,2030,"mangrove_planks")
        # 图66中扇北折。分出下板、棂心、上抹，中间不落立柱。
        b.fill(u,71,2029,u,72,2029,BEAM)
        b.fill(u,73,2029,u,74,2029,"mangrove_fence")
        b.set(u,75,2029,"dark_oak_log[axis=z]")
        b.fill(u+s,73,2030,u+s,76,2030,POST)
        b.set(u,76,2030,"mangrove_fence")
    # 西次间前窗床在前金以内约五尺，床前上悬飞罩。正对床的地面留空。
    b.fill(q-3,71,2039,q+3,71,2041,WOOD)
    b.fill(q-2,72,2039,q+2,72,2041,"green_carpet")
    b.fill(q-3,77,2039,q+3,77,2039,"dark_oak_log[axis=x]")
    for s in (-1,1):
        b.fill(q+s*3,75,2039,q+s*3,76,2039,"dark_oak_fence")
        b.set(q+s*2,76,2039,"dark_oak_stairs[half=top,facing="+("west" if s<0 else "east")+"]")
    # 明间后金万代长春槛窗，原后檐明间喜报平安罩。中轴不再作穿堂门。
    b.fill(x-3,71,2027,x+3,72,2027,BEAM)
    b.fill(x-3,73,2027,x+3,76,2027,PAPER)
    b.fill(x-3,77,2027,x+3,77,2027,BEAM)
    b.fill(x,73,2027,x,76,2027,POST)
    b.fill(x-3,75,2027,x+3,75,2027,"mangrove_planks")
    b.fill(x-3,77,2023,x+3,77,2023,BEAM)
    for s in (-1,1):
        for k in (2,3):
            b.fill(x+s*k,78-k,2023,x+s*k,76,2023,"dark_oak_fence")
    # 原后檐柱缝西为圆光罩，东为石榴罩。以冠口、两肩起伏区别于圆光。
    _screen(b,x-8,71,2023,True,"round")
    for k in range(-3,4):
        q=x+8+k
        h=74 if abs(k)>=2 else 75 if k else 76
        b.fill(q,h+1,2023,q,77,2023,"stripped_spruce_wood")
        if abs(k)==3:
            b.fill(q,71,2023,q,74,2023,"dark_oak_fence")
    b.set(x+8,77,2023,"mangrove_planks")
    # 抱厦金柱缝三间沿北窗。明间床两侧接栏，西间窗下两床夹一张矮床。
    b.fill(x-3,71,2016,x+3,71,2017,WOOD)
    for i in range(-3,4):
        if i in (-1,0):
            for k,part in enumerate(("head","foot")):
                b.set(x+i,72,2016+k,"yellow_bed[facing=north,part="+part+"]")
        else:
            b.fill(x+i,72,2016,x+i,72,2017,"yellow_carpet")
    b.fill(x-1,71,2018,x+1,71,2018,"spruce_slab")
    b.fill(x-9,71,2016,x-7,71,2017,"spruce_slab")
    for s in (-1,1):
        u=x-8+s*2
        b.fill(u,71,2016,u+s,71,2017,WOOD)
        b.fill(u,72,2016,u+s,72,2017,"red_carpet")
        b.set(u+s,72,2016,RAIL)
    _table(b,x+8,71,2018,"bloom")
    _couch(b,x,71,2029,3,"green")
    _table(b,x+8,71,2037,"ink")
    # 样005-27-1。后床靠墙，开关床罩在后金柱缝，西侧留通套殿的窄道。
    b.fill(x-17,71,2024,x-13,71,2026,WOOD)
    b.fill(x-17,72,2024,x-13,72,2026,"red_carpet")
    for i in (-16,-15):
        b.set(x+i,72,2024,"red_bed[facing=north,part=head]")
        b.set(x+i,72,2025,"red_bed[facing=north,part=foot]")
    b.fill(x-17,77,2024,x-17,77,2027,"dark_oak_log[axis=z]")
    b.fill(x-17,77,2027,x-13,77,2027,"dark_oak_log[axis=x]")
    b.fill(x-17,76,2027,x-13,76,2027,"mangrove_fence")
    for i in (-17,-13):
        b.fill(x+i,71,2027,x+i,76,2027,BEAM)
        b.fill(x+i,72,2024,x+i,75,2024,BEAM)
    # 图66斜扇向西北。贴床座西边收一格，北端不续到后墙，给套殿留出路。
    for h in range(72,76):
        m="mangrove" if h in (73,74) else "dark_oak"
        b.set(x-17,h,2026,m+"_trapdoor[open=true,facing=east]")
    b.fill(x-14,71,2027,x-14,72,2027,BEAM)
    b.fill(x-14,73,2027,x-14,75,2027,"mangrove_fence")
    b.fill(x-14,71,2028,x-13,71,2033,BEAM)
    b.fill(x-14,72,2029,x-13,72,2032,"red_carpet")
    for row in (2028,2033):
        b.fill(x-14,72,row,x-13,72,row,"dark_oak_slab")
    # 西次间与梢间的前床同进深，飞罩下床沿对齐，南窗净空不封。
    b.fill(x-19,71,2039,x-13,71,2041,WOOD)
    b.fill(x-18,72,2039,x-14,72,2041,"red_carpet")
    b.fill(x-19,77,2039,x-13,77,2039,"dark_oak_log[axis=x]")
    for i in (-19,-13):
        b.fill(x+i,75,2039,x+i,76,2039,"dark_oak_fence")
        b.set(x+i,72,2041,"dark_oak_slab")
    b.set(x-18,76,2039,"dark_oak_stairs[half=top,facing=west]")
    b.set(x-14,76,2039,"dark_oak_stairs[half=top,facing=east]")
    # 西山大镜，量准图表四。以墙内浅色玻璃及灰背示意，镜框为推拟。
    b.fill(x-20,72,2033,x-20,76,2036,BEAM)
    b.fill(x-20,73,2033,x-20,75,2036,"light_gray_concrete")
    b.fill(x-19,73,2033,x-19,75,2036,"light_blue_stained_glass")
    b.fill(x-19,72,2033,x-19,72,2036,"dark_oak_slab[type=top]")
    b.fill(x-19,76,2033,x-19,76,2036,"dark_oak_slab")
    for v in (2032,2037):
        b.fill(x-19,73,v,x-19,75,v,BEAM)
    # 东梢北口原为榴开百子槛窗，顺山东长床向南延至前窗，北端让东套殿门。
    b.fill(x+13,71,2027,x+19,72,2027,BEAM)
    b.fill(x+13,73,2027,x+19,76,2027,PAPER)
    b.fill(x+13,77,2027,x+19,77,2027,BEAM)
    for i in (14,16,18):
        b.fill(x+i,73,2027,x+i,76,2027,BEAM)
    b.fill(x+13,75,2027,x+19,75,2027,"mangrove_planks")
    # 样005-13注宽四尺九寸五分，床高一尺四寸六分。九年添东套殿后
    # 北让三格给穿山门，仅在余下的十一格里作一张顺山床，不另起帐架。
    b.fill(x+17,71,2031,x+19,71,2041,WOOD)
    b.fill(x+17,71,2031,x+17,71,2041,"dark_oak_log[axis=z]")
    b.fill(x+17,72,2031,x+19,72,2041,"yellow_carpet")
    for row in (2031,2041):
        b.fill(x+17,72,row,x+19,72,row,"dark_oak_slab")
    b.fill(x+16,71,2035,x+16,71,2037,"spruce_slab")


def _rear_bedchamber(b):
    # 卷1页122样005-28-1黄签按南至北六、二十四、十八、六尺，后金缝相接。
    # 卷569页117表和页119剖面同。页118正文作二丈八尺，与图签及柱距相悖。
    x,z=1304,2036
    _qingyan_base(b,x)
    _qingyan_frame(b,x)
    _qingyan_windows(b,x)
    _qingyan_inner(b,x)
    _tablet(b,x,77,2046,"九洲清晏")
    # 同道堂。两殿之间的夹道在西侧廊下折入，窗下作坐榻。
    tx,tz=P(380,796)
    hall(b,tx,69,tz,25,15,bays=3,roof="juan",style="palace",base=2,h=8,overhang=2,interior=False)
    _tongdao_interior(b,tx,tz)
    # 两盏补光灯高悬次间中线，避开西山方窗与东山镜面。
    for i in (-8,8):
        _lamp(b,tx+i,71,tz,4)
    # 样 010-23-2（咸丰九年）与《数字再现》132–135 页。沿用北向台口，
    # 将原先单檐的台改作见方二丈四尺重檐，不叠加两种方案。
    _court_stage(b,tx,2060)
    _bedchamber_wings(b,x,z)
    _west_suite(b,tx+16,2027)
    _suite_north(b,tx+16,2023)
    # 套殿两侧平顶接到正殿梢间，石压边让出共用的旧后檐角柱。
    for dx in (-20,20):
        for v in (2032,2037):
            b.fill(x+dx,72,v,x+dx,77,v,POST)
        b.set(x+dx,71,2023,EDGE)
        b.fill(x+dx,72,2023,x+dx,77,2023,"stripped_warped_stem")


def _audience_windows(b,x,z,axes):
    # 咸丰五年样006-5，表二。按木构试样将支摘窗上下分带，槛窗不用木栅带。
    for line in (z+8,z-9):
        front=line>z
        for j,(u,v) in enumerate(zip(axes,axes[1:])):
            if front and j==3 or not front and j in (0,6):
                continue
            hinged=front or j not in (2,4)
            post=x+round((u+v)/2)
            for a in range(x+u+1,x+v):
                b.fill(a,72,line,a,73,line,BEAM)
                b.fill(a,74,line,a,77,line,"mangrove_planks" if a==post else PAPER)
                b.set(a,78,line,"mangrove_planks")
                if a!=post and hinged:
                    b.set(a,75,line,"mangrove_fence")


def _feng_teeth(b,x,z,axes):
    # 咸丰八年七月初一日旨。前廊各间两花牙，后廊只在两梢及两端窄间作横楣。
    # 用阶形表示牙板下垂，木格表示透雕，未拟夔龙原纹。
    for k,(l,r) in enumerate(zip(axes,axes[1:])):
        for j in (12,-12):
            if j<0:
                if k not in (0,1,5,6):
                    continue
                b.fill(x+l+1,78,z+j,x+r-1,78,z+j,"mangrove_planks")
            for u,s in ((l+1,1),(r-1,-1)):
                b.set(x+u,78,z+j,POST)
                b.set(x+u,77,z+j,RAIL)
                if r-l>=6:
                    b.set(x+u+s,78,z+j,"mangrove_stairs[half=top,facing="+("west" if s>0 else "east")+"]")
                    b.set(x+u+s,77,z+j,RAIL)
                    b.set(x+u,76,z+j,GOLD)


def _feng_bed(b,x,z,n,north=False):
    # 东西梢前金床，东梢后金床带开关罩。z 是前沿，内侧由正中两扇进。
    s=-1 if north else 1
    b.fill(x,72,z,x+n-1,72,z+2*s,BEAM)
    b.fill(x+1,73,z,x+n-2,73,z+2*s,"yellow_carpet" if north else "red_carpet")
    for u in (x,x+n-1):
        b.fill(u,73,z,u,76,z,POST)
        b.fill(u,73,z+s,u,73,z+s*2,"spruce_slab")
        if north:
            b.fill(u,74,z,u,75,z+s,RAIL)
        else:
            b.set(u,76,z,"dark_oak_fence")
    b.fill(x,77,z,x+n-1,77,z,BEAM)
    for i in range(n):
        b.set(x+i,78,z,POST if i in (0,n-1) else "birch_trapdoor[half=top]")
    if north:
        for a in (x+1,x+n-2):
            b.fill(a,74,z,a,76,z,"cyan_stained_glass_pane")
    else:
        b.fill(x+1,76,z,x+n-2,76,z,"dark_oak_fence")


def _feng_partition(b,x,z,s):
    # 样006-5。十二扇南北排开，中四扇作开启，七攒横披。死扇后白板墙。
    a=x+s*12
    for j in range(-8,8):
        side=not -2<=j<=1
        if side:
            mull=j in (-8,-6,-3,2,5,7)
            b.fill(a,72,z+j,a,73,z+j,BEAM)
            b.fill(a,74,z+j,a,76,z+j,POST if mull else "cyan_stained_glass_pane")
            if not mull:
                b.set(a,73,z+j,"mangrove_planks")
            b.fill(a+s,72,z+j,a+s,76,z+j,"white_terracotta")
        b.set(a,77,z+j,BEAM)
        b.set(a,78,z+j,"dark_oak_fence" if j%2 and -7<=j<=5 else POST)
        b.set(a,79,z+j,BEAM)
    for j in (-3,2):
        b.fill(a-s,72,z+j,a-s,76,z+j,BEAM)
        b.fill(a-s,74,z+j,a-s,75,z+j,PAPER)
        b.set(a-s,77,z+j,RAIL)


def _feng_room(b,x,z):
    # 样006-5 的八字围屏及须弥座地平。前阶留三格宽，地平两侧以半砖收腰。
    for j in range(-8,-1):
        b.fill(x-3,72,z+j,x+3,72,z+j,BEAM)
        for s in (-1,1):
            b.set(x+s*4,72,z+j,"dark_oak_slab")
    for i in range(-2,3):
        b.fill(x+i,73,z-8,x+i,77,z-8,POST if abs(i)==2 else "red_terracotta")
        b.set(x+i,73,z-8,"mangrove_planks")
        b.set(x+i,77,z-8,GOLD if abs(i)==2 else BEAM)
        b.set(x+i,75,z-8,"gold_block" if not i else GOLD if abs(i)==2 else "red_terracotta")
    for s in (-1,1):
        b.fill(x+s*3,73,z-7,x+s*3,76,z-7,BEAM)
        b.fill(x+s*2,73,z-7,x+s*2,76,z-7,RAIL)
        b.set(x+s*3,75,z-7,GOLD)
        b.set(x+s,73,z-6,"dark_oak_fence")
        b.set(x+3*s,73,z-4,"lantern")
    b.set(x,73,z-6,"dark_oak_stairs[facing=north]")
    b.fill(x-1,73,z-5,x+1,73,z-3,"red_carpet")
    b.fill(x-1,72,z-1,x+1,72,z-1,"dark_oak_stairs[facing=north]")
    for s in (-1,1):
        _feng_partition(b,x,z,s)
        # 次间后金置整镜，前金近分隔处留窄身柜，柜宽顺南北。
        u=x+8*s
        _mirror(b,u,72,z-7,r=2)
        b.fill(u-2,72,z-8,u+2,76,z-8,BEAM)
        for i in (-2,2):
            b.set(u+i,76,z-7,GOLD)
        # 卷左柜样尺注宽3.48、深0.95、高7.04，按2×1×4½格。门扇、柜格按立面分带。
        a=x+s*11
        for j in (4,5):
            b.fill(a,72,z+j,a,73,z+j,"stripped_dark_oak_wood")
            b.fill(a,74,z+j,a,75,z+j,"dark_oak_trapdoor[half=bottom]")
            b.set(a,76,z+j,"dark_oak_slab")
        for j,d in ((3,"north"),(6,"south")):
            b.fill(a,72,z+j,a,75,z+j,"dark_oak_trapdoor[facing="+d+",open=true]")
        # 东梢插屏镜门照侧样作低槛，净宽二格。镜扇向南侧收，避开隔墙与柜格。
        u=x+s*19
        b.fill(u,72,z-8,u,78,z+7,"white_terracotta")
        b.fill(u,72,z-8,u,72,z+7,BEAM)
        b.fill(u,77,z-8,u,78,z+7,BEAM)
        b.fill(u,72,z-2,u,76,z+1,BEAM)
        b.fill(u,72,z-1,u,75,z,"air")
        if s>0:
            b.fill(u,72,z-1,u,72,z,"dark_oak_slab")
            b.fill(u+1,72,z+1,u+2,76,z+1,BEAM)
            b.fill(u+1,73,z+1,u+2,75,z+1,"light_blue_stained_glass")
            # 镜边三寸约0.19格，薄边贴镜外侧，给南窗床边留出一条路。
            b.fill(u+3,72,z+1,u+3,76,z+1,"dark_oak_trapdoor[facing=east,open=true]")
            b.set(u,76,z,GOLD)
        # 006-5 尽间前后分隔，西隔在东隔之北。后间从后檐双扇门入，不穿床柜。
        j=-4 if s>0 else -6
        b.fill(u+s,72,z+j,u+3*s,78,z+j,"white_terracotta")
        b.fill(u+s,72,z+j,u+3*s,72,z+j,BEAM)
        b.fill(u+s,77,z+j,u+3*s,77,z+j,BEAM)
        a=u+2*s
        b.fill(a-1,72,z-9,a+1,76,z-9,"air")
        for k in (-1,1):
            b.fill(a+k,72,z-9,a+k,76,z-8,BEAM)
            b.fill(a+k,74,z-9,a+k,75,z-8,PAPER)
        b.fill(a-1,77,z-9,a+1,77,z-9,POST)
        # 西床挨后隔墙，东床临南窗。小床本身宽长及褥色推排。
        k=5 if s>0 else -5
        b.fill(a-s,72,z+k,a+s,72,z+k+2,BEAM)
        b.fill(a-s,73,z+k,a+s,73,z+k+2,"blue_carpet")
        if s>0:
            b.fill(a-s,72,z-3,a+s,75,z-3,BEAM)
            b.fill(a-s,73,z-4,a+s,74,z-4,"stripped_spruce_wood")
            b.fill(a,73,z-3,a,74,z-3,"dark_oak_trapdoor[half=bottom]")
            for k,d in ((-1,"west"),(1,"east")):
                b.fill(a+k,73,z-3,a+k,74,z-3,"dark_oak_trapdoor[facing="+d+",open=true]")
    _feng_bed(b,x-18,z+5,6)
    _feng_bed(b,x+13,z+5,6)
    _feng_bed(b,x+14,z-6,5,True)


def _feng_ceiling(b,x,z):
    # 五年内檐样，五间室高15.5尺，两尽间10.53尺，室内净空以地板至天花底计。
    # 井格、素地与灯位均推排。歇山从《样式房图档研究》据高差所作判断。
    b.fill(x-18,80,z-8,x+18,81,z+7,"air")
    for i in range(-19,20):
        for j in range(-8,8):
            rib=abs(i) in (4,12,19)
            line=i%4==0 or j in (-5,-1,3)
            b.set(x+i,82,z+j,BEAM if rib else TEAL if line else "birch_planks")
        if abs(i) in (4,12,19):
            b.fill(x+i,80,z-8,x+i,81,z+7,"dark_oak_log[axis=z]")
        if abs(i)==12:
            # 横披上裱面接梁。
            b.fill(x+i,80,z-8,x+i,80,z+7,"white_terracotta")
    for s in (-1,1):
        a=x+21*s
        b.fill(a-1,79,z-8,a+1,79,z+7,"birch_planks")
        for j in (-6 if s<0 else -4,0,4):
            b.fill(a-1,79,z+j,a+1,79,z+j,BEAM)
        b.fill(a,75,z,a,78,z,"air")
        _lamp(b,a,72,z+2,5)
        _lamp(b,x+s*6,72,z+2,6)


def _feng_steps(b,x,z):
    # 样011-3，北三路带相接，南一路。图面足辨阶宽与出挑，级数顺现有台高调和。
    for d in (-1,1):
        w=12 if d<0 else 5
        # 撤回旧踏跺后沿台阶两侧接院内散水，勿在旧阶洞留下露土。
        b.fill(x-12,68,z+14*d,x+12,68,z+(17 if d<0 else 16)*d,PATH)
        b.fill(x-12,69,z+14*d,x+12,71,z+16*d,"air")
        for i in range(-w,w+1):
            side=abs(i)==w or (d<0 and abs(i)==4)
            for j in (14,15,16):
                y=85-j
                if y>69:
                    b.fill(x+i,69,z+d*j,x+i,y-1,z+d*j,STONE)
                b.set(x+i,y,z+d*j,EDGE if side else "stone_brick_stairs[facing="+("north" if d>0 else "south")+"]")
            if d<0:
                b.set(x+i,69,z-17,EDGE if side else "smooth_stone_slab")
                if not side:
                    b.set(x+i,69,z-16,PATH)


def _audience(b):
    # 样 006-5。五开间的两端各出一较窄的尽间，三间打通，后窗照座。
    x,z=_hall(b,390,808,47,25,5,"palace","xie",base=3,h=10,
              inside=False,o=2)
    axes=(-23,-19,-12,-4,4,12,19,23)
    # 样006-5，内深二丈六尺，前后各六尺。固定台明柱线内优先取内深十七。
    for j in (-10,9):
        b.fill(x-22,72,z+j,x+22,79,z+j,"air")
    for sign,dz in ((1,8),(-1,-9)):
        _measured_front(b,x,72,z+12*sign,axes,10,z+dz)
    _audience_windows(b,x,z,axes)
    _feng_room(b,x,z)
    _feng_ceiling(b,x,z)
    _feng_steps(b,x,z)
    _feng_teeth(b,x,z,axes)
    _tablet(b,x,78,z+12,"奉三無私")
    # 咸丰五年三月十七日踏勘，样007-9-1。重建后的梢间封入北廊，后金三间退回柱线。
    x,z=_hall(b,390,831,41,23,5,"palace","gable",base=3,h=10,inside=False,o=2)
    axes=(-20,-12,-4,4,12,20)
    # 后檐通廊在明间及次间。把木构底样的通窗线撤至后金，梢间靠北仍为实墙。
    b.fill(x-19,72,z-9,x+19,78,z-9,"air")
    _measured_front(b,x,72,z-11,axes,10,z-7,doors=(-8,8))
    _measured_front(b,x,72,z+11,axes,10,z+7,doors=(-8,0,8))
    b.fill(x-19,72,z+8,x+19,78,z+8,"air")
    # 明间后设闭扇。座后围屏独立折出，匾挂在后金上而不钉在座背。
    for a in range(-3,4):
        u=x+a
        b.fill(u,72,z-7,u,73,z-7,"mangrove_planks")
        b.fill(u,74,z-7,u,76,z-7,PAPER if a%2 else "dark_oak_fence")
        b.fill(u,77,z-7,u,78,z-7,BEAM)
    for s in (-1,1):
        a=x+12*s
        b.fill(a,72,z-11,x+20*s,78,z-11,"white_terracotta")
        b.fill(a,72,z-11,a,78,z+7,"white_terracotta")
        b.fill(a,79,z-11,a,79,z+7,BEAM)
        # 梢间后廊封入后，山墙外廊止于室外。收去廊檐在原廊步上的交叠。
        b.fill(x+13*s,72,z-10,x+19*s,78,z-5,"air")
        b.fill(x+20*s,72,z-10,x+20*s,78,z-8,"white_terracotta")
        b.fill(x+13*s,79,z-7,x+19*s,79,z-7,BEAM)
        for j in (-11,-7,7):
            for m in (12,20):
                b.fill(x+m*s,72,z+j,x+m*s,78,z+j,POST)
        # 南面双间框支摘窗上下分扇。次间前后各有槅扇，保留中五格通行。
        for k in range(13,20):
            v=x+s*k
            b.fill(v,72,z+7,v,73,z+7,BEAM)
            b.fill(v,74,z+7,v,77,z+7,PAPER if k!=16 else POST)
            if k!=16:b.set(v,75,z+7,"mangrove_fence")
            b.set(v,78,z+7,BEAM)
        for j in (-7,7):
            for k in (5,11):
                v=x+k*s
                b.fill(v,72,z+j,v,73,z+j,"mangrove_planks")
                b.fill(v,74,z+j,v,77,z+j,"mangrove_fence")
                b.set(v,78,z+j,BEAM)
        # 通梢间棋盘门约 6.55×4.48×1.23 尺。门筒厚一格，门扇向梢间收。
        b.fill(a,72,z-1,a,75,z+1,"air")
        b.fill(a,76,z-2,a,76,z+2,BEAM)
        for j in (-2,2):
            b.fill(a,72,z+j,a,75,z+j,"stripped_dark_oak_log")
            b.fill(a+s,72,z+j,a+s,75,z+j,BEAM)
            b.fill(a+s,73,z+j,a+s,74,z+j,"mangrove_planks")
        # 图50两梢后金附近各有一槽飞罩。悬牙在两端垂下，足下留空。
        for k in range(13,20):
            v,j=x+k*s,abs(16-k)
            b.fill(v,78,z-5,v,79,z-5,BEAM)
            b.set(v,77,z-5,"mangrove_fence")
            if j>=2:b.set(v,76,z-5,"dark_oak_fence")
            if j==3:
                b.fill(v,75,z-5,v,77,z-5,"stripped_dark_oak_log")
        b.fill(x+13*s,79,z-5,x+19*s,79,z-7,BEAM)
        _lamp(b,x+s*4,72,z,6)
        # 梢间原有正冲山墙额的通用吊灯，改悬于南窗案上，随原灯撤去吊杆。
        lamp=x+s*18
        if b.get(lamp,75,z)=="lantern[hanging=true]":
            b.fill(lamp,75,z,lamp,76,z,"air")
            for h in range(77,92):
                if b.get(lamp,h,z)!="chain":break
                b.set(lamp,h,z,"air")
        _lamp(b,x+s*16,72,z+3,5)
        _table(b,x+s*16,72,z+4,"tea" if s<0 else "bloom")

    _yuan_seat(b,x,z-7)
    _yuan_neige173(b,x,z)
    _tablet(b,x,78,z+11,"圓明園")
    _tablet(b,x,78,z-7,"恭儉惟德")
    _tablet(b,x+12,77,z,"覺海","west")
    _tablet(b,x-12,77,z,"仁佑","east")
    # 东缝匾用贴墙衬板。西面、东面门筒加背楣，避免匾心反露到梢间及山墙外。
    for s in (-1,1):
        b.fill(x+13*s,77,z-2,x+13*s,78,z+2,BEAM)
    _tablet(b,x+19,77,z,"典則垂裕","west")
    b.fill(x+5,76,z-7,x+11,76,z-7,BEAM)
    b.fill(x+6,77,z-8,x+10,78,z-8,BEAM)
    _tablet(b,x+8,77,z-7,"宣慈綏佑")


def _yuan_neige173(b,x,z):
    """圆明园殿，样007-9-1。梁下格心、飞罩吊枋及支摘窗，不动六额与御座。"""
    # 卷1页103，地皮至顶格一丈四尺三寸，折9.15格。格底Y81，心板退半格。
    # 原隔墙、退门、吊灯下段均留。旧屋架的四处脊下短柱穿入格内。
    for i in range(-19,20):
        for j in range(-6,7):
            a,c=x+i,z+j
            if b.get(a,81,c) not in (None,"air","chain"):
                continue
            if abs(i) in (4,12):
                part="dark_oak_log[axis=z]"
            elif j in (-3,0,3) or i%4==0:
                part=TEAL
            else:
                part="birch_slab[type=top]"
            b.set(a,81,c,part)
    for s in (-1,1):
        for j in range(-6,7):
            if j:
                b.set(x+s*4,80,z+j,"dark_oak_log[axis=z]")
        # 两梢间封入后廊。后金线外只在原檐枋间补低平板，飞罩上缘承短枋。
        for k in range(13,20):
            a=x+s*k
            for j in (-10,-8):
                b.set(a,80,z+j,"birch_slab[type=top]")
            b.set(a,80,z-5,"dark_oak_log[axis=x]")
        # 图50两梢前窗的两处小方框，柱心间八格取第3、5格。
        # 保留上下分带，窗棂的疏密和色泽为推配。仅入原窗洞。
        for k in range(13,20):
            a=x+s*k
            if k in (15,17):
                b.fill(a,74,z+7,a,77,z+7,POST)
            else:
                b.fill(a,74,z+7,a,77,z+7,PAPER)
                b.set(a,75,z+7,"mangrove_fence")


def _yuan_seat(b,x,z):
    """样007-9-1。地平和屏心在明间后金柱之间，屏翼向前折，紫檀和楠木以色泽区分。"""
    # 图50地平面阔约明间八成，进深约半个明间。玻璃屏面不以金色木座背代替。
    for a in range(-3,4):
        b.fill(x+a,72,z+1,x+a,72,z+4,WOOD if abs(a)<3 else BEAM)
        if abs(a)<=2:
            b.set(x+a,73,z+1,BEAM)
            b.fill(x+a,74,z+1,x+a,75,z+1,"light_blue_stained_glass" if abs(a)<2 else BEAM)
            b.set(x+a,76,z+1,"dark_oak_slab")
    for s in (-1,1):
        u=x+s*3
        b.fill(u,73,z+2,u,75,z+2,BEAM)
        b.fill(x+s*2,73,z+2,x+s*2,75,z+2,"dark_oak_fence")
        b.set(u,74,z+2,"light_blue_stained_glass")
        b.set(u,73,z+4,"lantern")
        b.set(x+s,73,z+2,"mangrove_fence")
        b.set(x+s,74,z+2,"dark_oak_slab")
    b.set(x,73,z+2,"dark_oak_stairs[facing=north]")
    b.fill(x-1,73,z+3,x+1,73,z+4,"red_carpet")
    b.fill(x-1,72,z+5,x+1,72,z+5,"spruce_slab")


def _audience_west_return(b):
    # 图80，中路西廊至寝殿西南隅有一折。四格沿墙接前廊，北通西套外过道。
    # 东折廊归东六所，西折避原有末柱，保留廊南北通行。
    # 既有西套南窗下四格小道收边，石色与踏级属推排。
    b.fill(1279,68,2033,1282,68,2047,EDGE)
    b.fill(1280,68,2034,1281,68,2046,PATH)
    b.fill(1279,69,2042,1282,69,2046,STONE)
    b.fill(1279,69,2043,1281,69,2045,PATH)
    b.fill(1282,70,2043,1282,70,2045,"stone_brick_stairs[facing=east]")
    for z,v,d in ((2042,2041,"south"),(2046,2047,"north")):
        b.set(1282,70,z,EDGE)
        b.fill(1282,71,z,1282,73,z,POST)
        b.fill(1279,74,z,1282,74,z,"dark_oak_log[axis=x]")
        b.fill(1279,75,v,1282,75,v,"deepslate_tile_slab")
        b.fill(1280,69,v,1281,69,v,"stone_brick_stairs[facing="+d+"]")
    b.fill(1282,74,2043,1282,74,2045,"dark_oak_log[axis=z]")
    b.fill(1279,75,2042,1283,75,2046,TILE)
    b.fill(1279,76,2043,1282,76,2045,"deepslate_tile_slab")
    b.fill(1278,76,2044,1282,76,2044,TILE)


def _audience_wings(b):
    # 七八年改两侧院墙为游廊。咸丰九年总图每侧外缘为实线，内缘立柱。
    # 只收原廊外列，不侵东西房列，横巷照现有门道留出。
    x,z=P(390,808)
    for s in (-1,1):
        g=x+28*s
        for j in range(2045,2162):
            if 2067<=j<=2093 or any(abs(j-v)<=2 for v in (2053,2100,2115,2130,2154)):
                continue
            q=g+s*2
            if b.get(q,74,j) is None:
                continue
            if b.get(q,71,j) in (None,"air"):
                b.fill(q,70,j,q,72,j,"white_terracotta")
                b.set(q,73,j,BEAM)
            b.fill(g-1,69,j,g+1,69,j,PATH)
        # 图80南院横甬道及北庭铺地。柱间开口避东廊原柱，各廊脚只设一落。
        for j in (2054,2098,2130):
            first=j if j==2054 else j-1
            b.fill(x+25*s,69,first,x+25*s,69,first+2,
                   "stone_brick_stairs[facing="+("west" if s<0 else "east")+"]")
        # 两廊借前后檐下折入正殿。平台房在两山，不在院中另起旁门。
        # 踏步只化解现模型檐廊和台明高差，非图注踏跺数。
        inward="stone_brick_stairs[facing="+("east" if s<0 else "west")+"]"
        for d in (-1,1):
            for k in range(10,13):
                j=z+d*k
                b.set(x+s*25,69,j,STONE)
                b.set(x+s*25,70,j,inward if k==11 else EDGE)
                if k==11:
                    b.set(x+s*24,71,j,inward)
                else:
                    b.set(x+s*24,71,j,EDGE)
            # 廊帽与尽间檐下相接，收平台房端头缝。
            b.fill(x+24*s,74,z+d*10,x+25*s,74,z+d*10,BEAM)
            b.fill(x+24*s,75,z+d*10,x+25*s,75,z+d*12,TILE)
            b.fill(x+24*s,76,z+d*11,x+25*s,76,z+d*11,"deepslate_tile_slab")
        # 南北各接一廊，净宽三格，经斜踏步上一格入平台房。
        a=x+24*s
        c=x+29*s
        b.fill(a,69,z-9,c,69,z+9,STONE)
        b.fill(a,70,z-9,c,70,z+9,WOOD)
        b.fill(a,71,z-9,c,75,z+9,"air")
        b.fill(a,76,z-9,c,76,z+9,EDGE)
        for u in (a,c):
            b.fill(u,71,z-9,u,75,z+9,BEAM)
            b.fill(u,77,z-9,u,77,z+9,"smooth_stone_slab")
            for j in (-6,0,6):
                b.fill(u,72,z+j-2,u,74,z+j+2,"white_terracotta")
                if u==c:
                    # 西面贴邻倒座，窗后即实墙的柱间收实。东面向窄天井保留槛窗。
                    for k in range(j-2,j+3):
                        if s<0 and b.get(u+s,73,z+k) not in (None,"air"):
                            continue
                        b.fill(u,73,z+k,u,74,z+k,POST if j==k else PAPER)
                    b.fill(u,72,z+j-2,u,72,z+j+2,"mangrove_planks")
        for j in (-9,-3,3,9):
            for u in (a,a+s,c):
                b.fill(u,71,z+j,u,75,z+j,POST)
            b.fill(a,75,z+j,c,75,z+j,BEAM)
            b.fill(a+2*s,74,z+j,a+4*s,74,z+j,RAIL)
            b.fill(a+s,70,z+j,c-s,70,z+j,BEAM)
            if abs(j)==9:
                b.fill(a+2*s,70,z+j,a+4*s,70,z+j,
                       "spruce_stairs[facing="+("north" if j>0 else "south")+"]")
                b.fill(a,77,z+j,c,77,z+j,"smooth_stone_slab")
        # 借间内退让处做窄木坐凳和短搁架。不指定官署、寝居或个人归属。
        for j in (-6,6):
            b.fill(a+s,71,z+j-2,a+s,71,z+j+2,"spruce_slab")
            for k in (-2,2):
                b.set(a+s,71,z+j+k,BEAM)
                b.set(a+s,72,z+j+k,"dark_oak_slab")
        b.fill(a+s,71,z-1,a+s,71,z+1,BEAM)
        b.fill(a+s,72,z-1,a+s,72,z+1,"dark_oak_slab")
        _lamp(b,a+s,71,z,3)
    _audience_west_return(b)


def _jiuzhou_yards(b):
    # 样010-3、011-3，两院都在北阶前有一双套框。依图形作平石边，不指定器用。
    x=1304
    for start,end,zbar,half,stone in ((2048,2066,2053,4,2053),(2094,2159,2130,3,2104)):
        for z in range(start,end+1):
            # 北面阶前铺开，南面退到三路踏跺前分出两肩。
            reach=4
            if abs(z-zbar)<=half:reach=25
            elif z<=start+(1 if start==2048 else 5):reach=24
            elif z>=end-2:reach=14
            elif z>=end-4:reach=12
            for dx in range(-reach,reach+1):
                if b.get(x+dx,69,z) is not None:continue
                border=abs(dx)==reach or abs(z-zbar)==half and abs(dx)>4
                b.set(x+dx,68,z,EDGE if border else PATH)
        for s in (-1,1):
            a=x+11*s
            for i in range(-1,2):
                for j in range(-2,3):
                    b.set(a+i,68,stone+j,STONE if i or abs(j)==2 else "polished_diorite")
            for z in range(start,end+1):
                for i in (24,25):
                    if b.get(x+s*i,69,z) is None:b.set(x+s*i,68,z,EDGE)


def _middle_galleries(b):
    """卷569图80咸丰九年复原图。南院约十五段，北院约九段，平台房另计。"""
    # 南院横道在第九间，檐柱立在横道两侧。北庭今格网偏短，在两殿
    # 接廊处消化差额。东西廊南北轴不动，保留跨院和原三处台阶。
    south=(2090,2095,2100,2105,2109,2114,2119,2124,2128,2134,2139,2144,2148,2153,2158,2164)
    for x,start,turn in ((1276,2039,1288),(1332,2036,1320)):
        north=(start,2042,2046,2049,2053,2057,2060,2063,2066,2070)
        for row in (north,south):
            for a,c in zip(row,row[1:]):
                gallery(b,x,69,a,x,c)
            # 灯只为近观补明，避开横接两廊的口，不按柱数增灯。
            for z in row[2:-1:2]:
                if b.get(x,73,z) in (None,"air") and b.get(x,74,z)=="dark_oak_log[axis=x]":
                    b.set(x,73,z,"lantern[hanging=true]")
        gallery(b,x,69,2164,turn,2164)


def _forelake_rock_landing(b):
    # 样010-3、011-3。三段齐阶在殿前，靠水处为连续石岸，唯中段叠石突出。
    # 按庭宽49格折出约13格石嘴。各层露高、错缝和材质为推拟，沿用既有水界。
    x,z=P(390,839)
    b.water(x-19,z+2,x+19,z+8)
    def ledge(i,j,h,mat):
        u,v=x+i,z+j
        # 水面在65，石脚至床即止。干岸下仍是本土。
        if j==1:
            b.fill(u,66,v,u,67,v,"andesite" if i%4 else "tuff")
        else:
            b.fill(u,65,v,u,h-1,v,"tuff" if i%3 else "andesite")
        b.set(u,h,v,mat)
    # 两边石脚时隐时露，顶面微错。保留前庭正中甬路的上阶脚位。
    for i in range(-19,20):
        if -6<=i<=6:
            continue
        ledge(i,1,68,"andesite_slab" if i in (-17,-16,-12,-7,8,9,14,15,19)
              else "andesite" if i%3 else "stone")
        if i not in (-18,-13,-9,10,16,17):
            ledge(i,2,67 if i in (-19,-17,-16,-15,-8,7,8,13,14,18,19) else 66,
                  "andesite" if i%4 else "mossy_cobblestone")
        if i in (-19,-16,-15,-8,-7,8,12,13,19):
            ledge(i,3,66,"tuff" if i%2 else "stone")
    # 石嘴不越至对岸。中间五格仍以两步收落，边缘用错层卧石消去齐边。
    for j,lo,hi,h in ((1,-6,6,68),(2,-6,5,67),(3,-5,5,67),(4,-6,6,66),
                      (5,-4,6,66),(6,-3,3,66)):
        for i in range(lo,hi+1):
            if j in (1,3) and abs(i)<=2:
                mat="andesite_stairs[facing=north]"
            elif (j in (1,3,6) and (i in (lo,hi) or abs(i)<=3)):
                mat="andesite_slab" if i!=lo else "cobblestone_slab"
            elif abs(i)<=2:
                mat="stone"
            else:
                mat=("stone","andesite","tuff","andesite","mossy_cobblestone")[(i//2+j)%5]
            ledge(i,j,h,mat)
    # 两翼接现有低岸。只在原干地过渡，不作穿水路、侧桥或扶栏。
    for side in (-1,1):
        u=x+20*side
        b.land(u,z+2,u,z+4,67)
        b.set(u,68,z+1,"andesite_slab")
        b.set(u,67,z+2,"andesite")
    # 咸丰五年中路地盘，石嘴下接前湖。两肩保持干地，南面没有横堤。
    # 以原有两桥与值房、石嘴的相对位置取岸形。宽水沿原湖床自然收深。
    for left,right,start,finish in (
        (1194,1212,2219,2213),(1212,1232,2213,2209),(1232,1250,2209,2207),
        (1250,1262,2207,2207),(1262,1283,2207,2206),(1283,1284,2206,2209),
        (1284,1324,2209,2209),(1324,1325,2209,2206),(1325,1349,2206,2206),
        (1349,1368,2206,2205),(1368,1388,2205,2203),(1388,1408,2203,2202),
    ):
        for u in range(left,right):
            north=round(start+(finish-start)*(u-left)/(right-left))
            b.water(u,north,u,2240)



def _feng_west_divider(b):
    # 样011-3西路夹房界。西墙北抵扮戏房横廊，南端向东收入南值房。
    wall(b,1253,69,2094,1253,2159)
    # 南端夹在既有两排檐间，在檐下收头。
    b.fill(1253,70,2160,1253,72,2161,"white_terracotta")
    b.fill(1254,70,2161,1254,72,2161,"white_terracotta")
    for z in (2096,2154):
        _tong_gate(b,1253,z,True)
        b.fill(1251,68,z-1,1262,68,z+1,PATH)
    b.fill(1251,69,2095,1251,69,2097,"stone_brick_stairs[facing=west]")
    # 只在已有廊墙的口内落阶，不移廊柱。四院的横路接前后门。
    for z,Z in ((2098,2098),(2115,2117),(2130,2131),(2154,2155)):
        b.fill(1273,69,z,1273,69,Z,"stone_brick_stairs[facing=east]")
        b.fill(1265,68,z,1273,68,Z,PATH)
    for z,Z in ((2095,2099),(2109,2119),(2129,2139),(2149,2159)):
        b.fill(1264 if z==2095 else 1263,68,z,1265,68,Z,PATH)


def _central(b):
    _land(b,(378,795),(401,835))
    _walk(b,(390,792),(390,838.5),r=3)
    _middle_galleries(b)
    # 两梢已各有后檐墙及平台房。此处不再砌院墙，避免墙瓦穿进梢间床罩。
    for i in (-1,1):
        for v in (816,823,803):
            _tree(b,390+i*4,v,12*i+v,"spruce" if v!=803 else "cherry",12)
    # 西三进及南值房。东侧对应房列在东六所内，不再与之重叠。
    for j in (814,819,824,829):
        _hall(b,380,j,19,7,3,"service",o=1)
    _range(b,(383,810),(377,810))
    _rear_bedchamber(b)
    _audience(b)
    _audience_wings(b)
    _jiuzhou_yards(b)
    _feng_west_divider(b)
    _plot(b,(384,834),(396,839),EDGE)
    _forelake_rock_landing(b)
    _houhu_cloud_rocks_142(b)
    _houhu_west_walk_142(b)
    _shende_east_gallery(b)
    _view(b,"九洲清晏",390,803)
    _view(b,"奉三无私",390,818)


def _six_west_bed(b,x,cloth):
    """后卷西小间。贴山收卧位，从夹扇转入。卧具与矮几的款式均为推拟。"""
    for j in (2046,2049):
        b.fill(x-8,70,j,x-8,73,j,"stripped_dark_oak_log")
        b.fill(x-5,70,j,x-5,73,j,"stripped_spruce_log")
        b.fill(x-7,73,j,x-6,73,j,"dark_oak_slab[type=top]")
    for j in (2047,2048):
        b.fill(x-8,70,j,x-8,72,j,cloth+"_wool")
        b.set(x-8,73,j,"stripped_spruce_log[axis=z]")
        for a,part in ((-7,"head"),(-6,"foot")):
            b.set(x+a,70,j,cloth+"_bed[facing=west,part="+part+"]")
        b.set(x-5,70,j,"spruce_slab")
        b.set(x-5,73,j,"mangrove_trapdoor[half=top,facing=west]")
    b.fill(x-8,74,2046,x-5,74,2049,"dark_oak_slab")
    b.fill(x-7,74,2047,x-6,74,2048,"stripped_birch_wood")
    b.fill(x-8,70,2050,x-6,70,2050,"stripped_spruce_log[axis=x]")
    b.fill(x-8,71,2050,x-6,71,2050,"dark_oak_slab")


def _six_north_shelf(b,c,z,d):
    """样015-2。带小圈窄框只取低台，不由圈点定炉口。d 指明间所在方向。"""
    b.fill(c-2,70,z,c+2,70,z,WOOD)
    b.fill(c-2,70,z+1,c+2,70,z+1,"stripped_spruce_log[axis=x]")
    for s in (-2,2):
        b.set(c+s,70,z+1,BEAM)
    # 中院后房北带靠门一端可见短分缝。木面、席色和台高均推拟。
    b.fill(c-2*d,71,z,c+d,71,z+1,"light_gray_carpet")
    b.fill(c+d,71,z,c+d,71,z+1,"spruce_slab")
    b.fill(c+2*d,71,z,c+2*d,71,z+1,"dark_oak_slab")


def _six_rear_house(b,x,cloth):
    """图65、80。后接一卷，北廊与两院之间的横廊同高。东院以悬山收头。"""
    # 旧屋三间各一丈。按改后柱列取北廊4、后室7、卷间2、前室8、南廊3。
    axes=(-9,-3,4,10)
    cols=tuple(x+i for i in axes)
    left,right=cols[0],cols[-1]
    b.fill(left,69,2040,right,69,2064,EDGE)
    b.fill(left+1,69,2045,right-1,69,2060,WOOD)
    for u in (left,right):
        b.fill(u,70,2044,u,70,2061,STONE)
        b.fill(u,71,2044,u,75,2061,"white_terracotta")
    for z in (2040,2044,2051,2053,2061,2064):
        b.fill(left,76,z,right,76,z,"dark_oak_log[axis=x]")
        b.fill(left,75,z,right,75,z,"stripped_spruce_log[axis=x]")
        for u in cols:
            b.set(u,70,z,EDGE)
            b.fill(u,71,z,u,74,z,POST)
    for u in cols:
        b.fill(u,75,2044,u,75,2061,"dark_oak_log[axis=z]")
    for n,s in ((2040,2051),(2053,2064)):
        _east_roll(b,cols,n,s,76)
    if x==1368:
        # 东院正房明载悬山。出梢一格，封檐板按逐层举折收尾，中院不据对称补出。
        for u,t in ((left,left-1),(right,right+1)):
            for z in range(2038,2067):
                for y in range(77,82):
                    cap=b.get(u,y,z)
                    if cap in ("polished_deepslate","polished_deepslate_slab"):
                        b.set(t,y-1,z,"stripped_spruce_log[axis=z]")
                        b.set(t,y,z,cap)
    for j,line in ((2040,2044),(2064,2061)):
        _measured_front(b,x,70,j,axes,7,line)
        for c in (x-6,x+7):
            b.fill(c-2,71,line,c+2,71,line,"stripped_spruce_log[axis=x]")
            for t in (-2,-1,0,1,2):
                u=c+t
                b.fill(u,72,line,u,73,line,PAPER if abs(t)!=1 else "stripped_spruce_log")
                b.set(u,74,line,WOOD if abs(t)==1 else "birch_trapdoor[open=true,facing=north]")
        for u in (x-2,x+2,x+3):
            b.fill(u,70,line,u,74,line,"stripped_dark_oak_log")
            b.set(u,73,line,"spruce_fence")
    # 两院后房前檐明间在样011-3及样015-2均有短分格。
    # 留原三格口，柱间的两侧边扇收内一格，横披、扇数和具体花格推定。
    for d in (-1,1):
        u=x+d*2
        b.set(u,70,2061,WOOD)
        b.fill(u,71,2061,u,72,2061,PAPER)
        b.set(u,73,2061,"dark_oak_fence")
        side="east" if d<0 else "west"
        for y,t in ((70,"dark_oak"),(71,"jungle"),(72,"jungle"),(73,"spruce")):
            b.set(u,y,2060,t+"_trapdoor[open=true,facing="+side+"]")
    b.fill(x-1,74,2061,x+1,74,2061,"dark_oak_fence")
    b.fill(x-2,75,2061,x+2,75,2061,"stripped_spruce_log[axis=x]")
    # 北廊和南阶沿用原有灯位意向，灯脚收在柱侧短梁下，不占过院的两道口。
    for z in (2041,2063):
        for u in (x-3,x+4):
            b.set(u,74,z,"lantern[hanging=true]")
    # 图65墨线前阶、朱线北阶均对明间。北阶随新柱列外移，脚下接后墙内的横路。
    for z,d in ((2039,"south"),(2065,"north")):
        b.fill(x-2,69,z,x+2,69,z,"stone_brick_stairs[facing="+d+"]")
        for u in (x-3,x+3):b.set(u,69,z,"smooth_stone_slab")
    # 样015-2。中院两门及东院西门皆有往次间内掩的线，轴偏南。
    # 东院东次残损仍用原简式，不据中院镜补北带。
    for a,c,d in ((x-3,x-6,-1),(x+4,x+7,1)):
        _tiandi_fold(b,a,2057,-3,3,(-1,0),70)
        b.fill(c-2,70,2052,c+2,74,2052,BEAM)
        for u in (c-1,c+1):b.fill(u,72,2052,u,73,2052,PAPER)
        b.fill(a,70,2052,a,74,2052,POST)
        _tiandi_seat(b,c,70,2060,cloth,-1)
        if x==1345 or d<0:
            _six_north_shelf(b,c,2053,-d)
            # 样010-3、015-2均从北端起斜笔，收在北台南沿。西次间向西、东次间向东。
            # 板心与上段透格分色。用薄扇表示倚壁开足的状态，南台前仍留踏脚。
            b.fill(a,70,2055,a,73,2055,"stripped_dark_oak_log")
            for k in (1,2):
                u=a+k*d
                b.set(u,70,2055,"dark_oak_trapdoor[open=true,facing=north]")
                b.fill(u,71,2055,u,72,2055,"jungle_trapdoor[open=true,facing=north]")
                b.set(u,73,2055,"spruce_trapdoor[open=true,facing=north]")
                b.set(u,74,2055,"dark_oak_slab[type=top]")
        else:
            b.fill(a+d,70,2058,a+d,73,2058,"spruce_trapdoor[open=true,facing=north]")
            b.set(a+d,74,2058,"dark_oak_slab[type=top]")
        _lamp(b,c,70,2056,4)
    b.fill(x-2,74,2052,x+3,74,2052,"stripped_spruce_log[axis=x]")
    for d in (-2,2,3):
        b.fill(x+d,70,2052,x+d,73,2052,BEAM)
        b.fill(x+d,71,2052,x+d,72,2052,"spruce_fence")
    # 后卷住用见文字，卧架、低几、槅扇样式照原方案推拟，勿据题签硬定房主。
    _tiandi_fold(b,x-3,2048,-3,2,(-1,0),70)
    _six_west_bed(b,x,cloth)
    _tiandi_seat(b,x+7,70,2045,"green")
    _tiandi_desk(b,x+7,70,2050,apron=True)
    b.fill(x+4,70,2045,x+4,74,2045,BEAM)
    b.fill(x+4,70,2046,x+4,73,2046,RAIL)
    b.fill(x+4,74,2046,x+4,74,2050,"stripped_spruce_log[axis=z]")
    _lamp(b,x-2,70,2048,4)
    _lamp(b,x+4,70,2048,4)


def _six_rear_links(b):
    """后檐廊横跨分院墙，沿北檐柱线接到西边的游廊。"""
    for a,c in ((1334,1335),(1356,1358)):
        b.fill(a,69,2040,c,69,2044,STONE)
        b.fill(a,70,2042,c,73,2043,"air")
        for j in (2040,2044):
            b.fill(a,74,j,c,74,j,"dark_oak_log[axis=x]")
            b.fill(a,75,j,c,75,j,TILE)
        b.fill(a,75,2041,c,75,2043,TILE)
        b.fill(a,76,2041,c,76,2043,"deepslate_tile_slab")
        b.fill(a,76,2042,c,76,2042,TILE)
        for j in (2039,2045):
            b.fill(a,75,j,c,75,j,"deepslate_tile_slab")
    for j in (2040,2044):
        b.set(1357,70,j,EDGE)
        b.fill(1357,71,j,1357,73,j,POST)
    b.fill(1357,74,2040,1357,74,2044,"dark_oak_log[axis=z]")


def _six_west_turn(b):
    """图65、80。中院后廊西折处接正殿前檐。沿原廊和台明的高差补短阶与转角檐。"""
    # 两段既有廊面相差一级。窄廊东西通两格，南北留出廊口接原有横巷。
    b.fill(1326,69,2042,1329,69,2046,STONE)
    b.fill(1327,69,2043,1329,69,2045,PATH)
    b.fill(1326,70,2043,1326,70,2045,"stone_brick_stairs[facing=west]")
    for z,d,j in ((2042,"south",2041),(2046,"north",2047)):
        b.set(1326,70,z,EDGE)
        b.fill(1326,71,z,1326,73,z,POST)
        b.fill(1326,74,z,1329,74,z,"dark_oak_log[axis=x]")
        b.fill(1326,75,z,1329,75,z,TILE)
        b.fill(1326,75,j,1329,75,j,"deepslate_tile_slab")
        b.fill(1327,69,j,1328,69,j,"stone_brick_stairs[facing="+d+"]")
    b.fill(1326,74,2043,1326,74,2045,"dark_oak_log[axis=z]")
    b.fill(1325,75,2043,1329,75,2045,TILE)
    b.fill(1326,76,2043,1329,76,2045,"deepslate_tile_slab")
    b.fill(1326,76,2044,1329,76,2044,TILE)


def _six_front_frame(b,cols,x):
    """东六所前房。三开间，室深十四尺，前后廊各约四尺。北侧收窗在外柱，南面留廊。"""
    left,right=cols[0],cols[-1]
    span="stripped_spruce_log"
    b.fill(left,69,2073,right,69,2090,EDGE)
    b.fill(left+1,69,2075,right-1,69,2085,WOOD)
    b.fill(left+1,69,2087,right-1,69,2088,PATH)
    for u in (left,right):
        b.fill(u,70,2074,u,70,2086,STONE)
        b.fill(u,71,2074,u,75,2086,"white_terracotta")
    for z in (2074,2077,2086,2089):
        for u in cols:
            b.set(u,70,z,EDGE)
            b.fill(u,71,z,u,75,z,span)
        b.fill(left,76,z,right,76,z,"dark_oak_log[axis=x]")
    # 明间贯通，北门直接向内院，南门先出廊。次间后墙各开一窗。
    for z,d in ((2074,1),(2086,-1)):
        b.fill(left+1,75,z,right-1,75,z,BEAM)
        b.fill(cols[1]+1,70,z,cols[2]-1,74,z,WOOD)
        b.fill(x-1,70,z,x+1,73,z,"air")
        b.fill(x-1,74,z,x+1,74,z,"spruce_fence")
        for s in (-1,1):
            u=x+2*s
            b.fill(u,71,z,u,73,z,"dark_oak_fence")
            b.fill(u,70,z+d,u,73,z+d,
                   "spruce_trapdoor[open=true,facing="+("east" if s<0 else "west")+"]")
        for a,c in ((left,cols[1]),(cols[2],right)):
            m=(a+c)//2
            b.fill(a+1,70,z,c-1,71,z,WOOD)
            b.fill(a+1,72,z,c-1,74,z,PAPER)
            if z==2074:
                # 对照图上次间北墙的小框，窗比南侧短，山边留出板墙。
                for j in (m-2,m+2):
                    b.fill(j,71,z,j,74,z,"white_terracotta")
                b.fill(m,72,z,m,74,z,span)
                b.fill(m-1,74,z,m+1,74,z,BEAM)
            else:
                b.fill(m-2,73,z,m+2,73,z,"spruce_fence")
                for j in (m-1,m+1):
                    b.fill(j,72,z,j,74,z,span)
                b.fill(a+1,71,z,c-1,71,z,span+"[axis=x]")
    # 踏跺位置按样011-3。取北窄南宽，级数随台明。
    b.fill(x-1,69,2072,x+1,69,2072,"stone_brick_stairs[facing=south]")
    b.fill(x-2,69,2091,x+2,69,2091,"stone_brick_stairs[facing=north]")
    for z in (2073,2090):
        b.fill(x-1,69,z,x+1,69,z,"smooth_stone")
    for u in cols[1:-1]:
        b.fill(u,75,2075,u,75,2085,BEAM)
        b.set(u,75,2088,"lantern[hanging=true]")
    for a in (left+2,right-2):
        b.set(a,75,2077,"lantern[hanging=true]")
    _east_roll(b,cols,2074,2089,76)


def _six_front_inner(b,x,middle):
    """中院前房取咸丰改图东缝向东开门，东院留道光图的东间斜启线。床具用色、灯架推拟。"""
    k=x+4
    # 北侧纳入房内的廊步。东西沿北墙分置低台或短案，明间至后门保持畅通。
    for u in (k-7,k):
        b.fill(u,70,2075,u,74,2076,WOOD)
        b.fill(u,72,2075,u,73,2076,PAPER)
    for c in (k-10,k+3):
        if middle or c<x:
            # 前房北侧，样015-2中院两次间用朱线，东院西次间墨框完整。
            # 东院东次间后图残缺，仍留旧案。小圈不据以推断炉炕。
            _six_north_shelf(b,c,2075,1 if c<x else -1)
            if c<x:b.set(c-2,71,2075,"lantern")
        else:
            b.fill(c-1,70,2075,c+1,70,2075,WOOD)
            b.fill(c-1,71,2075,c+1,71,2075,"dark_oak_slab")
            b.set(c-2,70,2075,BEAM)
            b.set(c-2,71,2075,"lantern")
    # 东次间夹扇。扇向东收，避免把明间做窄，保留图上向南窗退的一道短边。
    _tiandi_fold(b,k,2081,-3,4,(-1,0),70)
    b.fill(k+1,70,2079,k+1,73,2079,"spruce_trapdoor[open=true,facing=north]")
    b.fill(k+1,74,2079,k+1,74,2080,"dark_oak_slab[type=top]")
    b.fill(k-7,74,2078,k-7,74,2085,BEAM)
    for z,d in ((2078,"north"),(2085,"south")):
        b.set(k-7,73,z,"dark_oak_stairs[facing="+d+",half=top]")
    # 图示次间南部有横线，与后房窗下同类，取整段矮坐榻，不确定原为炕或床。
    _tiandi_seat(b,k+3,70,2085,"brown" if middle else "green",-1)
    if middle:
        # 西间题签仅能指明当年使用。床脚向南，西山方窗内侧留一格退让。
        _six_west_light(b)
        _bed(b,k-10,70,2079,"purple")
        _tiandi_desk(b,k-10,70,2085)
        b.set(k-10,70,2083,"spruce_stairs[facing=north]")
        b.fill(k+2,70,2078,k+5,70,2078,BEAM)
        b.fill(k+2,71,2078,k+5,71,2078,"spruce_slab")
        b.set(k+5,71,2078,"lantern")
    else:
        # 东院北窗后侧夹道接东边十字路，卧处放到东端，西侧留通明间的坐处。
        _bed(b,k+3,70,2079,"red")
        # 西次间图上仅能核到北侧窄框，撤去紧贴低台的推拟木案和座椅，留开进深。
        _couch(b,k-10,70,2084,2,"brown")
        b.fill(k-12,70,2081,k-12,71,2082,BEAM)
        b.fill(k-12,72,2081,k-12,72,2082,"spruce_slab")
    for u in (k-6,k-1):
        b.set(u,75,2077,"lantern[hanging=true]")


def _six_west_light(b):
    """卷569图65及正文。两端横墙围西山小院，西山添开方窗。九年图所余窄隙南端有口。"""
    # 奉三无私东添平台后，采光小院夹在平台外墙与中院西山之间。不给平台房再开门。
    b.fill(1334,69,2074,1335,69,2074,STONE)
    b.fill(1334,70,2074,1335,72,2074,"white_terracotta")
    b.fill(1334,73,2074,1335,73,2074,TILE)
    b.fill(1334,74,2074,1335,74,2074,"deepslate_tile_slab")
    b.fill(1334,69,2089,1334,72,2089,BEAM)
    b.fill(1334,73,2089,1335,73,2089,"dark_oak_log[axis=x]")
    b.fill(1334,74,2089,1335,74,2089,TILE)
    for v in (2088,2090):
        b.set(1335,74,v,"deepslate_tile_slab")
    b.fill(1335,68,2075,1335,68,2093,PATH)
    b.fill(1334,68,2084,1334,68,2088,EDGE)
    b.fill(1335,69,2089,1335,72,2089,"spruce_trapdoor[open=true,facing=east]")
    # 西侧既有廊高一格，在原廊柱以南内收一阶。从南面也可沿阶东侧平入。
    b.set(1335,69,2092,"stone_brick_stairs[facing=west]")
    # 样011-3山面短框和样015-2朱框，纵向约四格，中心较前次南移一格半。
    # 外框挑一格，向两侧收边。下槛收回墙面，让开窄院。
    b.fill(1336,71,2080,1336,71,2083,"stripped_spruce_log[axis=z]")
    b.fill(1336,72,2080,1336,75,2083,PAPER)
    b.fill(1336,74,2080,1336,74,2083,"spruce_fence")
    for j,d in ((2079,"north"),(2084,"south")):
        b.fill(1335,72,j,1335,75,j,"spruce_trapdoor[open=true,facing="+d+"]")
    b.fill(1335,76,2079,1335,76,2084,"spruce_slab")


def _six_court_gate(b):
    """图65与图80。分院墙上单扇朝西。两侧还有各自的纵路，进房不穿分院墙。"""
    x,z=1357,2066
    b.fill(1346,68,z-1,1357,68,z+1,PATH)
    for j in (z-1,z+1):
        b.fill(1347,68,j,1356,68,j,EDGE)
    # 北檐游廊已另有门口。院中的门扇沿西侧院墙口折开，保留净宽三格。
    b.fill(x-1,68,z-1,x+1,68,z+1,"smooth_stone")
    b.fill(x-3,69,z+2,x-1,72,z+2,"spruce_planks")
    for y in (69,71,72):
        b.fill(x-3,y,z+2,x-1,y,z+2,"stripped_spruce_log[axis=x]")
    b.fill(x-3,69,z+2,x-3,72,z+2,BEAM)
    for side in (-1,1):
        u=x+side
        b.fill(u,73,z-2,u,73,z+2,"dark_oak_log[axis=z]")
        for j in (z-2,z+2):
            if not (side<0 and j==z+2):b.set(u,72,j,"dark_oak_stairs[half=top,facing="+("east" if side<0 else "west")+"]")
            b.set(u,74,j,"polished_deepslate")
        b.fill(u,74,z-1,u,74,z+1,"deepslate_tile_slab")
    b.fill(x,75,z-2,x,75,z+2,"deepslate_tile_slab")
    # 图65两院前房南阶之间的路折至横门，西边另接西廊，南北并不通线。
    # 保留既有阶口及东侧外巷。上段宽三格，往西接廊的一支比它靠南。
    for j in (2098,2100):
        for a,c in ((1347,1355),(1359,1366)):
            b.fill(a,68,j,c,68,j,EDGE)
    b.fill(1347,68,2101,1355,68,2101,"grass_block")
    b.fill(1358,68,2101,1358,68,2101,"grass_block")
    b.fill(1335,68,2099,1343,68,2100,"grass_block")
    b.fill(1335,68,2101,1343,68,2102,PATH)


def _six_service_face(b,cols,z,d,doors,rear):
    """值房的槛窗和门。小间只留一扇宽，实墙及槛墙分开，启扇状态推拟。"""
    span="stripped_spruce_log"
    for j,(a,c) in enumerate(zip(cols,cols[1:])):
        x=(a+c)//2
        if j in doors:
            gap=0 if c-a<5 else 1
            b.fill(a+1,70,z,c-1,73,z,WOOD)
            b.fill(a+1,72,z,c-1,73,z,"spruce_fence")
            b.fill(x-gap,70,z,x+gap,73,z,"air")
            b.fill(x-gap,74,z,x+gap,74,z,"spruce_fence")
            b.fill(x-gap,69,z,x+gap,69,z,span+"[axis=x]")
            # 门扇向里折到门边。窄门保留一边，明间门分两边。
            for side in ((-1,1) if gap else (1,)):
                u=x+side*(1+gap)
                b.fill(u,70,z-d,u,73,z-d,
                       "spruce_trapdoor[open=true,facing="+("east" if side<0 else "west")+"]")
            continue
        b.fill(a+1,70,z,c-1,70,z,STONE)
        b.fill(a+1,71,z,c-1,74,z,"white_terracotta" if rear else WOOD)
        if rear:
            # 北墙只留短窗。小间与收山处从实，不以门代窗。
            if c-a<5:continue
            left,right=x-1,x+1
        else:
            left,right=a+1,c-1
        b.fill(left,71,z,right,71,z,span+"[axis=x]")
        b.fill(left,72,z,right,73,z,PAPER)
        b.fill(left,74,z,right,74,z,"spruce_fence")
        if right-left>=2:b.fill(x,72,z,x,74,z,span)
        if not rear and right-left>=4:
            b.set(left,73,z,"spruce_fence")
            b.set(right,73,z,"spruce_fence")


def _six_service_row(b,cols,n,s,porch,north,south,steps):
    """取样010-3檐柱八尺、台明一尺二三寸。porch 负数出北廊，正数出南廊。"""
    left,right=cols[0],cols[-1]
    span="stripped_spruce_log"
    back=n-min(0,porch)
    front=s-max(0,porch)
    b.fill(left,69,n,right,69,s,EDGE)
    b.fill(left+1,69,back+1,right-1,69,front-1,PATH)
    for x in (left,right):
        b.fill(x,70,back,x,70,front,STONE)
        b.fill(x,71,back,x,74,front,"white_terracotta")
    for z in sorted({n,back,front,s}):
        b.fill(left,75,z,right,75,z,"dark_oak_log[axis=x]")
        b.fill(left+1,74,z,right-1,74,z,BEAM)
        for x in cols:
            b.set(x,70,z,EDGE)
            b.fill(x,71,z,x,74,z,span)
    for x in cols:
        b.fill(x,75,n,x,75,s,span+"[axis=z]")
    _six_service_face(b,cols,back,-1,north,not north)
    _six_service_face(b,cols,front,1,south,not south)
    for x,d,r in steps:
        z=n-1 if d<0 else s+1
        b.fill(x-r,69,z,x+r,69,z,"stone_brick_stairs[facing="+("south" if d<0 else "north")+"]")
        for u in (x-r-1,x+r+1):b.set(u,69,z,"smooth_stone_slab")
    _east_roll(b,cols,n,s,75)
    # 灯只借檩下及柱头位置。廊上留出横向通道。
    for x in (cols[1],cols[-2]):
        mid=(front+back)//2
        b.set(x,74,mid,"lantern[hanging=true]")


def _six_service_desk(b,x,z,d):
    """值房的小案和活动箱凳。图中不足以定火炕、烟道和灶位。"""
    for u in (x-2,x+2):
        b.set(u,70,z,"spruce_fence")
    b.fill(x-2,71,z,x+2,71,z,"spruce_slab[type=top]")
    b.set(x-2,72,z,"lantern")
    b.set(x,70,z+d*2,"dark_oak_stairs[facing="+("south" if d>0 else "north")+"]")
    b.fill(x+9,70,z,x+12,70,z,WOOD)
    b.fill(x+9,71,z,x+12,71,z,"dark_oak_slab")


def _six_north_entry(b):
    """样011-3、图65。西列头排北出短框，两颊接横墙，门正对明间。"""
    wall(b,1335,69,2104,1341,2104)
    wall(b,1350,69,2104,1356,2104)
    for u in (1343,1347,1348):
        b.fill(u,70,2104,u,73,2104,"stripped_spruce_log")
    for u in (1343,1347):
        b.fill(u,70,2105,u,73,2106,WOOD)
        b.fill(u,72,2105,u,72,2106,"spruce_trapdoor[open=true,facing=south]")
    b.fill(1342,69,2104,1349,69,2106,EDGE)
    b.fill(1344,69,2103,1346,69,2103,"stone_brick_stairs[facing=south]")
    b.fill(1342,74,2104,1349,74,2104,"dark_oak_log[axis=x]")
    for u in (1342,1349):
        b.fill(u,70,2104,u,74,2104,"stripped_spruce_log")
        b.fill(u,70,2105,u,71,2106,WOOD)
        b.fill(u,72,2105,u,73,2106,"spruce_fence")
        b.fill(u,74,2104,u,74,2106,"dark_oak_log[axis=z]")
    b.fill(1342,75,2103,1349,75,2105,TILE)
    b.fill(1342,76,2103,1349,76,2103,"deepslate_tile_slab")
    b.fill(1342,76,2104,1349,76,2105,TILE)
    for u in (1343,1348):
        b.set(u,74,2103,"dark_oak_log[axis=z]")
        b.set(u,73,2103,"lantern[hanging=true]")


def _six_passage(b):
    """原东穿堂。东西边房宽度不同，中间的穿行口南北都有阶。"""
    cols=(1335,1340,1344,1350,1355,1361)
    _six_service_row(b,cols,2161,2169,0,(2,),(2,),((1347,-1,2),(1347,1,2)))
    b.fill(1346,68,2157,1348,68,2159,PATH)
    b.fill(1346,69,2162,1348,69,2168,EDGE)
    for x,d in ((1344,-1),(1350,1)):
        b.fill(x,70,2162,x,74,2168,WOOD)
        b.fill(x,72,2162,x,73,2168,PAPER)
        b.fill(x,70,2164,x,73,2166,"air")
        for z in (2163,2167):
            b.fill(x,70,z,x,74,z,"stripped_spruce_log")
            b.fill(x+d,70,z,x+d,73,z,
                   "spruce_trapdoor[open=true,facing="+("south" if z<2165 else "north")+"]")
        u=x+4*d
        b.fill(u-1,70,2163,u+1,70,2163,BEAM)
        b.fill(u-1,71,2163,u+1,71,2163,"spruce_slab")
        b.set(u,71,2163,"lantern")
        b.set(u,70,2165,"spruce_stairs[facing=south]")
        u=x+7*d
        b.fill(u,70,2165,u,71,2167,WOOD)
        b.fill(u,72,2165,u,72,2167,"dark_oak_slab")


def _six_tea(b):
    """道光十七年原东佛堂东侧第一座改茶房。样011-3的南阶与门心错位。"""
    cols=(1362,1368,1375,1381,1387,1391)
    _six_service_row(b,cols,2159,2169,2,(),(1,4),((1378,1,2),(1389,1,0)))
    # 外正阶在明间，进廊左转入西次间。东梢窄阶对应的小口为推拟。
    b.fill(1377,68,2171,1391,68,2172,PATH)
    for x in (1368,1387):
        b.set(x,75,2168,"dark_oak_log[axis=z]")
        b.set(x,74,2168,"lantern[hanging=true]")
    # 房内无确定的灶炕符号。北壁设木架和水具，檐下长案不截西次间与梢门。
    for u in (1364,1367,1370):
        b.fill(u,70,2160,u,73,2160,"stripped_dark_oak_log")
    for l in (1365,1368):
        for y in (70,72):
            b.fill(l,y,2160,l+1,y,2160,"spruce_slab[type=top]")
            b.set(l+(y//2)%2,y+1,2160,"flower_pot")
            b.set(l+1-(y//2)%2,y+1,2160,"dark_oak_slab")
    b.fill(1364,74,2160,1370,74,2160,"dark_oak_slab")
    for u in (1377,1380,1383):b.set(u,70,2165,"dark_oak_fence")
    b.fill(1377,71,2165,1383,71,2165,"spruce_slab[type=top]")
    for u,m in ((1377,"lantern"),(1379,"flower_pot"),(1381,"spruce_slab"),(1382,"flower_pot")):
        b.set(u,72,2165,m)
    # 水盆为可移动物件的示意，不另开水道，也不给茶炉造一条穿屋的烟囱。
    b.set(1388,70,2161,"cauldron")
    b.fill(1384,70,2161,1386,70,2161,WOOD)
    b.fill(1384,71,2161,1386,71,2161,"dark_oak_slab")
    b.set(1384,71,2161,"lantern")
    b.fill(1363,70,2164,1363,70,2166,BEAM)
    b.fill(1363,71,2164,1363,71,2166,"spruce_slab")
    b.set(1375,74,2162,"lantern[hanging=true]")


def _six_service_threshold(b):
    """图65红线和样011-3。前房南阶以下，东西横路经分院墙门再到外侧值院。"""
    x=1357
    wall(b,x,69,2102,x,2104)
    for z in (2097,2101):
        b.fill(x,69,z,x,73,z,"stripped_spruce_log")
        b.fill(x-1,73,z,x+1,73,z,"dark_oak_log[axis=x]")
    b.fill(x-1,68,2098,x+1,68,2100,EDGE)
    b.fill(x,73,2097,x,73,2101,"dark_oak_log[axis=z]")
    b.fill(x-1,74,2096,x+1,74,2102,TILE)
    b.fill(x,75,2096,x,75,2102,"deepslate_tile_slab")
    # 图中小弧向东。扇轴究竟在南还是北难辨，贴在北边，留出横路。
    b.fill(x+1,69,2097,x+3,72,2097,WOOD)
    for y in (69,72):b.fill(x+1,y,2097,x+3,y,2097,"stripped_spruce_log[axis=x]")
    b.fill(x+3,69,2097,x+3,72,2097,BEAM)
    b.set(x-1,72,2101,"lantern[hanging=true]")
    # 图65在东列头排以北画有添阶，西一间与明间之间的短线只收到门边。
    for z in (2102,2107):
        b.fill(1365,70,z,1365,74,z+1,WOOD)
        b.fill(1365,72,z,1365,73,z+1,PAPER)
    b.fill(1365,74,2104,1365,74,2106,"dark_oak_log[axis=z]")


def _six_service(b):
    """东路寝居南侧两列四进。样010-3取开间，样011-3取门阶与廊向。"""
    west=(1336,1342,1349,1355)
    east=(1359,1365,1372,1378)
    _six_service_row(b,west,2107,2115,0,(1,),(),())
    _six_north_entry(b)
    _six_service_row(b,west,2123,2131,0,(),(1,),((1345,1,2),))
    _six_service_row(b,west,2140,2148,0,(),(1,),())
    # 第三排南面未见和第二排一样的宽阶。取薄石一层化解台明高差。
    b.fill(1344,69,2149,1346,69,2149,"smooth_stone_slab")
    _six_service_row(b,east,2101,2111,2,(1,),(1,),((1368,-1,1),(1368,1,2)))
    _six_service_row(b,east,2119,2129,-2,(1,),(1,),((1368,-1,2),(1368,1,1)))
    # 样011-3两列第三排北檐约齐。向南收两格，仍用表一十三尺进深、四尺前廊。
    _six_service_row(b,east,2140,2151,3,(),(1,),((1368,1,2),))
    # 样015-2。西间靠山纵线、东间北墙下一短横，两处小圈。仅示狭台，不定炕灶。
    b.fill(1337,70,2108,1338,70,2114,BEAM)
    b.fill(1337,71,2108,1338,71,2108,"dark_oak_slab")
    b.fill(1337,71,2109,1338,71,2113,"light_gray_carpet")
    b.fill(1337,71,2114,1338,71,2114,"spruce_slab")
    b.fill(1350,70,2108,1354,70,2109,BEAM)
    b.fill(1350,71,2108,1353,71,2108,"light_gray_carpet")
    b.fill(1354,71,2108,1354,71,2109,"spruce_slab")
    # 保留旧稿可移动案柜。各屋职掌、坐具和灯位不以模糊签条坐实。
    b.fill(1354,70,2112,1354,71,2114,WOOD)
    b.fill(1354,72,2112,1354,72,2114,"dark_oak_slab")
    b.fill(1343,70,2114,1348,70,2114,BEAM)
    b.fill(1344,71,2114,1347,71,2114,"spruce_slab")
    b.set(1343,71,2114,"lantern")
    _six_service_desk(b,1339,2125,1)
    _six_service_desk(b,1339,2142,1)
    # 东列头排的西间另有板隔。次排留出前后门间的通道，坐凳收在东间。
    # 东列头排西间也见沿山通长一框，小圈偏中。撤去压在框上的旧案。
    b.fill(1360,70,2102,1360,70,2108,WOOD)
    b.fill(1361,70,2102,1361,70,2108,"stripped_spruce_log[axis=z]")
    for j in (2102,2108):
        b.set(1361,70,j,BEAM)
        b.fill(1360,71,j,1361,71,j,"spruce_slab")
    b.fill(1360,71,2103,1361,71,2107,"light_gray_carpet")
    b.set(1360,71,2102,"lantern")
    b.fill(1372,70,2103,1375,70,2103,WOOD)
    b.fill(1372,71,2103,1375,71,2103,"dark_oak_slab")
    # 西列头排两道墨线。小凸框一北一南，下部残缺，依次留偏北、偏南的通口。
    # 两列二排只取可辨的西缝，梁下仍敞三格。材质、窗格及开口推定。
    for u,v in ((1342,2111),(1349,2111),(1342,2127),(1365,2125)):
        if v==2111:
            j=v+(1 if u==1342 else -1)
            b.fill(u,70,j,u,73,j,"stripped_spruce_log")
        for d in (-1,1):
            b.fill(u,70,v+d*2,u,73,v+d*3,WOOD)
            b.fill(u,72,v+d*2,u,73,v+d*3,PAPER)
            b.fill(u,70,v+d*2,u,73,v+d*2,"stripped_spruce_log")
            b.fill(u,74,v+d,u,74,v+d*3,"dark_oak_log[axis=z]")
    for x in (1360,1377):
        b.fill(x,70,2123,x,70,2127,BEAM)
        b.fill(x,71,2123,x,71,2127,"spruce_slab")
    b.fill(1374,70,2127,1376,70,2127,WOOD)
    b.set(1376,71,2127,"lantern")
    _six_service_desk(b,1362,2142,1)
    # 两列背后夹院以短墙分出。墙高、瓦顶作法随同院旧墙。
    wall(b,1345,69,2116,1345,2122)
    # 样011-3头排东次间背后另见短折线。保留山外一格巷通往横门。
    wall(b,1349,69,2116,1349,2118)
    wall(b,1349,69,2118,1355,2118)
    wall(b,1372,69,2130,1372,2139)
    # 分院门前的横道通到两侧山墙外，保留原来通往寝院的两条纵路。
    b.fill(1335,68,2135,1379,68,2137,PATH)
    b.fill(1356,68,2100,1356,68,2158,PATH)
    b.fill(1379,68,2100,1379,68,2156,PATH)
    b.fill(1345,68,2157,1356,68,2158,PATH)
    _six_service_threshold(b)
    # 样011-3、015-2在西列第二排东山至分院墙间都有一小门。借山、墙立框。
    # 巷净宽只余一格，启扇沿西山收，门楣贴墙檐下，不增门楼。
    for u in (1355,1357):
        b.fill(u,69,2129,u,72,2129,"stripped_dark_oak_log")
    b.fill(1355,73,2129,1357,73,2129,"dark_oak_log[axis=x]")
    b.set(1356,72,2129,"spruce_fence")
    b.set(1356,71,2129,"dark_oak_slab[type=top]")
    b.set(1356,68,2129,EDGE)
    for k,h in enumerate(("lower","upper")):
        b.set(1356,69+k,2129,f"spruce_door[facing=north,half={h},hinge=left,open=true]")
    _six_passage(b)
    _six_tea(b)


def _six_rear_gap(b):
    """样011-3两后房分山，样015-2贴红线横收。中间留一整条夹地，非纵墙两侧各一巷。"""
    # 后檐廊原有大柱两侧分下半步。山脚沿边散水、南头的砖木作和高度推定。
    for x in (1356,1358):
        b.fill(x,68,2045,x,68,2060,EDGE)
        b.set(x,69,2045,"smooth_stone_slab")
    # 前卷外墙齐线处横接两山，短框有据，面层及板心分格未详。
    b.fill(1356,69,2061,1358,69,2061,STONE)
    b.fill(1356,70,2061,1358,72,2061,"white_terracotta")
    b.fill(1356,73,2061,1358,73,2061,"dark_oak_log[axis=x]")
    b.fill(1356,74,2061,1358,74,2061,TILE)
    b.fill(1356,74,2060,1358,74,2060,"deepslate_tile_slab")
    # 两檐柱所夹的第二短线随邻廊平铺，南面止在横门北柱。横门仍向西开。
    b.fill(1356,69,2062,1358,69,2063,PATH)
    b.fill(1356,73,2062,1358,73,2062,"dark_oak_log[axis=x]")
    b.fill(1356,74,2062,1358,74,2062,TILE)
    for x in (1356,1358):
        b.set(x,69,2064,STONE)
        b.set(x,70,2064,"spruce_planks")
        b.set(x,71,2064,"spruce_fence")
        b.fill(x,70,2061,x,72,2061,"stripped_spruce_log")


def _six_service_gates(b):
    """样010-3、011-3、015-2。西列两排之间接游廊，茶房以北两侧各有小口。"""
    # 011-3、015-2在二排南阶以西画跨墙门，夹巷南端另有小门，二者并非同一个口。
    # 西廊面高一格，门借廊枋，石阶落在廊外。中缝与原横路相对。
    for z in (2134,2138):
        b.fill(1334,70,z,1334,73,z,"stripped_spruce_log")
        b.set(1334,69,z,EDGE)
        b.set(1335,69,z,STONE)
    b.fill(1334,70,2135,1334,73,2137,"air")
    b.fill(1334,69,2135,1334,69,2137,EDGE)
    b.fill(1335,69,2135,1335,69,2137,"stone_brick_stairs[facing=west]")
    b.fill(1334,74,2134,1334,74,2138,"dark_oak_log[axis=z]")
    b.fill(1334,73,2135,1334,73,2137,"dark_oak_slab[type=top]")
    # 西列三排房的山墙与廊间，有南北两短线，南线中央有缺。此处只容一人。
    b.set(1335,69,2141,STONE)
    b.fill(1335,70,2141,1335,72,2141,"white_terracotta")
    b.set(1335,73,2141,TILE)
    b.set(1335,74,2141,"deepslate_tile_slab")
    b.fill(1335,68,2142,1335,68,2149,PATH)
    b.set(1335,68,2148,EDGE)
    b.set(1335,73,2148,TILE)
    b.set(1335,72,2148,"dark_oak_log[axis=x]")
    b.set(1335,71,2148,"dark_oak_slab[type=top]")
    for k,h in enumerate(("lower","upper")):
        b.set(1335,69+k,2148,f"spruce_door[facing=south,half={h},hinge=left,open=true]")
    # 廊南旧口原有一格直坎。仍走既有口，接短踏步，可由穿堂北院平顺回廊。
    b.fill(1335,69,2153,1335,69,2156,"stone_brick_stairs[facing=west]")
    b.fill(1336,68,2154,1347,68,2155,PATH)
    # 东穿堂、茶房两屋后院的分界。道光底图见转轴，咸丰图见嵌入墙内的窄口。
    # 只在墙下置小门，不再照抄偏北的三格大门。保留东西沿墙一格纵巷。
    for z in (2153,2156):
        b.fill(1357,69,z,1357,72,z,"stripped_spruce_log")
    b.fill(1357,69,2154,1357,71,2155,"air")
    b.fill(1357,72,2153,1357,72,2156,"dark_oak_log[axis=z]")
    b.fill(1357,71,2154,1357,71,2155,"dark_oak_slab[type=top]")
    b.fill(1357,68,2154,1357,68,2155,EDGE)
    b.fill(1358,68,2154,1368,68,2155,PATH)
    # 茶房东北角两小格。窄格通院侧，宽格借既有东口，北端保留原通巷。
    # 南边贴旧山墙，不改茶房后檐、东邻门座。未见两格相通凭据。
    for x in (1378,1382):
        wall(b,x,69,2152,x,2158)
    wall(b,1378,69,2152,1389,2152)
    for x in (1378,1382):
        b.set(x,73,2152,TILE)
    for z in (2154,2157):
        b.fill(1378,69,z,1378,72,z,"stripped_spruce_log")
    b.fill(1378,69,2155,1378,71,2156,"air")
    b.fill(1378,72,2154,1378,72,2157,"dark_oak_log[axis=z]")
    b.fill(1378,68,2155,1378,68,2156,EDGE)
    b.fill(1379,69,2152,1380,71,2152,"air")
    b.fill(1379,72,2152,1381,72,2152,"dark_oak_log[axis=x]")
    b.fill(1381,69,2152,1381,71,2152,"stripped_spruce_log")
    b.fill(1379,68,2152,1380,68,2152,EDGE)
    b.fill(1379,68,2155,1381,68,2156,PATH)
    b.fill(1383,68,2155,1388,68,2156,PATH)
    b.fill(1389,69,2155,1389,69,2156,"stone_brick_stairs[facing=east]")


def _six_north_lane(b):
    """样015-2北阶外另有横甬路。晚图清晖堂东山接北墙，墙门正当东院后阶。"""
    # 两阶之间的平路比廊面低一格。东头顺墙回折，西头止于西阶，不穿清晖堂南窗。
    b.fill(1344,68,2036,1383,68,2037,PATH)
    b.fill(1382,68,2038,1383,68,2045,PATH)
    for x in (1345,1368):
        b.fill(x-2,68,2038,x+2,68,2038,EDGE)
        b.fill(x-1,68,2038,x+1,68,2038,PATH)
    # 出门北行再往东。顺湖边已有实土铺路，墙内侧与旧西廊错开，墙外填平路肩的一格凹地。
    b.fill(1367,68,2027,1369,68,2033,PATH)
    b.fill(1370,68,2027,1385,68,2028,PATH)
    b.fill(1370,68,2029,1382,68,2029,"grass_block")
    b.fill(1384,68,2040,1386,68,2042,"grass_block")
    wall(b,1356,69,2034,1365,2034)
    wall(b,1371,69,2034,1385,2034)
    b.fill(1385,69,2035,1385,69,2053,STONE)
    b.fill(1385,70,2035,1385,72,2053,"white_terracotta")
    b.fill(1385,73,2035,1385,73,2053,TILE)
    for x,end in ((1384,2052),(1386,2046)):
        b.fill(x,73,2035,x,73,end,"deepslate_tile_slab")
    b.fill(1385,74,2035,1385,74,2053,"deepslate_tile_slab")
    # 图80两期的短墙都在前卷北柱线处接东山。东北角石路收在墙前，不穿入东邻。
    wall(b,1379,69,2053,1384,2053)
    # 仅取地样墙线中断与短框。门额、灰瓦小披檐及贴柱敞开的门扇为推拟。
    b.fill(1367,68,2034,1369,68,2034,EDGE)
    for x,side in ((1366,"east"),(1370,"west")):
        b.set(x,69,2034,EDGE)
        b.fill(x,70,2034,x,72,2034,"stripped_dark_oak_log")
        b.fill(x,69,2035,x,72,2035,f"spruce_trapdoor[open=true,facing={side}]")
        b.set(x,73,2033,"dark_oak_stairs[half=top,facing=south]")
        b.set(x,73,2035,"dark_oak_stairs[half=top,facing=north]")
    b.fill(1366,73,2034,1370,73,2034,"dark_oak_log[axis=x]")
    b.fill(1365,74,2034,1371,74,2034,TILE)
    b.fill(1365,75,2034,1371,75,2034,"deepslate_tile_slab")
    for z,d in ((2033,"south"),(2035,"north")):
        b.fill(1365,74,z,1371,74,z,f"deepslate_tile_stairs[facing={d}]")


def _six_front_gap(b):
    """样011-3、015-2。两前房山间的夹地两头横收，入口在东院前廊的西端。"""
    # 继承南北院门中心。夹地内无纵墙，北墙在两房后檐间，南墙接两廊端柱。
    for z,d in ((2074,1),(2089,-1)):
        b.fill(1356,69,z,1358,69,z,STONE)
        b.fill(1356,70,z,1358,72,z,"white_terracotta")
        b.fill(1356,73,z,1358,73,z,TILE)
        b.fill(1356,74,z,1358,74,z,"deepslate_tile_slab")
        b.fill(1356,73,z+d,1358,73,z+d,"deepslate_tile_slab")
    # 中院东山延至前檐。东院廊西有一道朝西的启线，门扇随南墙折收。
    b.fill(1355,70,2087,1355,70,2088,STONE)
    b.fill(1355,71,2087,1355,75,2088,"white_terracotta")
    b.fill(1359,74,2086,1359,74,2089,"dark_oak_log[axis=z]")
    b.fill(1359,75,2087,1359,75,2088,"spruce_planks")
    b.fill(1359,73,2087,1359,73,2088,"dark_oak_slab[type=top]")
    b.fill(1359,69,2087,1359,69,2088,"smooth_stone")
    b.fill(1357,70,2088,1358,72,2088,"spruce_trapdoor[open=true,facing=north]")
    # 夹地低于台明一格。散水、阶高及门楣做法推定，不从院中穿入。
    for x in (1356,1358):
        b.fill(x,68,2075,x,68,2088,EDGE)
    b.fill(1357,68,2075,1357,68,2088,"coarse_dirt")
    b.fill(1356,68,2086,1358,68,2088,PATH)
    b.fill(1358,69,2087,1358,69,2088,"stone_brick_stairs[facing=east]")


def _east_six(b):
    """样010-3分列两院。咸丰五年两院后殿均增接后卷，南边数排房仍按011-3。"""
    for z in (2041,2100,2171):
        b.fill(1334,68,z-1,1383 if z==2041 else 1386,68,z+1,PATH)
    for i,x in enumerate((1345,1368)):
        b.fill(x-1,68,2034,x+1,68,2176,PATH)
        _six_rear_house(b,x,"red" if i else "purple")
        cols=(1336,1342,1349,1355) if i==0 else (1359,1365,1372,1378)
        _six_front_frame(b,cols,x)
        _six_front_inner(b,x,i==0)
    # 院中横巷照旧，北端另有通往九洲清晏殿的后廊。
    for start,end in ((2069,2073),(2090,2096),(2104,2133),(2139,2159)):
        wall(b,1357,69,start,1357,end)
    # 南端两列各五间，值房略宽于北部三间院，分院墙在穿堂前折向东山。
    wall(b,1357,69,2159,1361,2159)
    wall(b,1361,69,2159,1361,2161)
    _six_service(b)
    _six_rear_links(b)
    _six_north_lane(b)
    # 咸丰九年复原总图东院的十字路，与分院门同线。路宽和镶边按现有甬路收束。
    b.fill(1358,68,2065,1377,68,2067,PATH)
    for j in (2065,2067):
        for i,k in ((1358,1366),(1370,1377)):
            b.fill(i,68,j,k,68,j,EDGE)
    for z in (2066,2136):
        for c in (z-2,z+2):
            b.fill(1357,69,c,1357,73,c,POST)
        b.fill(1357,73,z-3,1357,73,z+3,BEAM)
        b.fill(1356,74,z-3,1358,74,z+3,TILE)
    _six_court_gate(b)
    _six_west_turn(b)
    _six_rear_gap(b)
    _six_front_gap(b)
    _six_west_gable_end(b)
    _six_service_gates(b)


def _tiandi_panel(b,x,z,left,right,kind,f=71,axis="z"):
    """东西板隔、窗罩或开扇。left/right 是 X 或 Z 的相对量，端点留实框。"""
    depth=6 if f==71 else 4
    for j in range(left,right+1):
        a,c=(x,z+j) if axis=="z" else (x+j,z)
        d=j-(left+right)//2
        edge=j in (left,right)
        b.fill(a,f,c,a,f+depth,c,BEAM)
        if edge:
            b.fill(a,f,c,a,f+depth-1,c,"stripped_dark_oak_log")
        elif kind!="board":
            if kind in ("screen","door") and abs(d)<=1:
                b.fill(a,f,c,a,f+depth-2,c,"air")
                if depth>4:b.set(a,f+depth-2,c,"dark_oak_slab[type=top]")
            elif kind!="door":
                b.fill(a,f+1,c,a,f+depth-2,c,PAPER if j%3 else "dark_oak_fence")
                b.set(a,f,c,"mangrove_planks")
                if depth>4:
                    b.set(a,f+3,c,WOOD)
                    b.set(a,f+depth-1,c,"dark_oak_fence")


def _tiandi_pad(b,x,z,w,cloth,f=71,side=1):
    """寝用矮床随房向铺设。脚踏、褥色与枕面属用途推拟。"""
    b.fill(x-w,f,z,x+w,f,z+2*side,WOOD)
    b.fill(x-w,f+1,z,x+w,f+1,z+2*side,cloth+"_carpet")
    b.fill(x-w,f+1,z,x-w,f+1,z+side,"birch_slab")
    for u in (x-w,x+w):
        b.set(u,f+1,z+2*side,"dark_oak_slab")
    b.fill(x-w+1,f,z+3*side,x+w-1,f,z+3*side,"spruce_slab")


def _tiandi_fold(b,x,z,lo,hi,gap,f=71,along=False):
    """贴近柱列的槅扇。通口可偏移，边扇置裙板，门上连横披。"""
    for j in range(lo,hi+1):
        u,v=(x+j,z) if along else (x,z+j)
        h=6 if f==71 else 4
        b.fill(u,f,v,u,f+h,v,BEAM)
        if j in (lo,hi):
            b.fill(u,f,v,u,f+h-1,v,"stripped_dark_oak_log")
        elif gap[0]<=j<=gap[1]:
            b.fill(u,f,v,u,f+h-2,v,"air")
            b.set(u,f+h-1,v,"dark_oak_fence")
            if h==6:b.set(u,f+4,v,"dark_oak_slab[type=top]")
        else:
            b.set(u,f,v,"mangrove_planks")
            b.fill(u,f+1,v,u,f+h-2,v,PAPER if j%2 else "dark_oak_fence")
            if h==6:
                b.set(u,f+3,v,WOOD)
                b.set(u,f+5,v,"dark_oak_fence")


def _tiandi_berth(b,x,z,color):
    """北靠窗铺卧。沿用卧具推拟，帐架横楣、枕被、足踏均在柱间，不占入室口。"""
    _tiandi_pad(b,x,z,2,color)
    for a in (x-2,x+2):
        b.fill(a,71,z+3,a,75,z+3,"stripped_dark_oak_log")
        b.fill(a,75,z,a,75,z+2,BEAM)
        b.fill(a,72,z,a,74,z,BEAM)
        b.fill(a,73,z+2,a,74,z+2,color+"_wool")
        b.set(a,72,z+2,"mangrove_planks")
    b.fill(x-1,75,z+3,x+1,75,z+3,BEAM)
    b.fill(x-1,75,z,x+1,75,z+2,"birch_slab[type=top]")
    for a in (x-1,x+1):b.set(a,74,z+3,"dark_oak_fence")
    b.fill(x-1,72,z,x+1,72,z,"dark_oak_planks")
    for u in (x-1,x):
        b.set(u,72,z+1,color+"_bed[facing=north,part=head]")
        b.set(u,72,z+2,color+"_bed[facing=north,part=foot]")
    b.fill(x+1,72,z+1,x+1,72,z+2,color+"_wool")
    b.set(x-2,72,z+1,"dark_oak_slab")
    # 床后留窗上段进光。低屏隔开对面廊下的视线，配色及格心从简。
    b.fill(x-1,73,z,x+1,73,z,"birch_planks")
    b.fill(x-1,74,z,x+1,74,z,"mangrove_fence")
    b.set(x,73,z,"stripped_birch_log")
    b.set(x,74,z,"dark_oak_fence")
    b.fill(x-1,75,z+2,x+1,75,z+2,"dark_oak_slab[type=top]")
    b.set(x-2,75,z+4,BEAM)
    b.set(x-2,74,z+4,"lantern[hanging=true]")


def _tiandi_seat(b,x,f,z,color,front=1):
    """窗下两坐共用一张矮几。短踩板靠坐席各一块。"""
    b.fill(x-2,f,z,x+2,f,z+front,BEAM)
    for s in (-1,1):
        u=x+s*2
        b.fill(u,f+1,z,u,f+1,z+front,"spruce_slab")
        b.fill(x+s,f+1,z,x+s,f+1,z+front,color+"_carpet")
        b.set(x+s,f,z+front*2,"dark_oak_slab")
    b.fill(x,f+1,z,x,f+1,z+front,"dark_oak_slab")


def _tiandi_desk(b,x,f,z,*,apron=False):
    # 临窗小案两端落腿。用罐和合上的匣子表示随手取用的小件。
    for a in (x-1,x+1):
        b.set(a,f,z,"dark_oak_fence")
    b.fill(x-1,f+1,z,x+1,f+1,z,"spruce_slab[type=top]")
    if apron:
        for side in (-1,1):
            b.set(x+side,f+1,z,"spruce_stairs[half=top,facing="+("west" if side>0 else "east")+"]")
    b.set(x-1,f+2,z,"flower_pot")
    b.set(x+1,f+2,z,"dark_oak_slab")


def _tiandi_front_rooms(b,x,z):
    """咸丰五年天地一家春地盘。前殿留正中穿行，明间两旁槅扇，四间后廊封入。"""
    for s in (-1,1):
        # 四间后廊撤旧内槛，柱留原位。新窗退到北檐柱线，两山墙补足至收口。
        b.fill(x+s*16,71,z-7,x+s*16,76,z-6,"white_terracotta")
        for start in (4,10):
            a,c=sorted((s*start,s*(start+6)))
            b.fill(x+a+1,71,z-6,x+c-1,76,z-6,"air")
            _tiandi_panel(b,x,z-8,a,c,"glass",axis="x")
        for i in (4,10,16):
            b.fill(x+i*s,71,z-8,x+i*s,76,z-8,POST)
        # 居室铺木面，门槛以下收深色边，明间石地通后院。
        a,c=sorted((s*5,s*15))
        b.fill(x+a,70,z-7,x+c,70,z+4,WOOD)
        for i in (4,10,16):
            b.fill(x+i*s,70,z-7,x+i*s,70,z+4,BEAM)
        _lamp(b,x+s*7,71,z+1,5)
        _lamp(b,x+s*13,71,z+1,5)

    # 样015-2。卧具随居住用途推定，住签只据以区分院房。西次间留出正对床前的落脚处。
    _tiandi_fold(b,x-4,z,-7,4,(-2,0))
    _tiandi_panel(b,x-10,z,-7,4,"door")
    _tiandi_berth(b,x-7,z-7,"red")
    _tiandi_desk(b,x-7,71,z+4)
    b.set(x-7,73,z+4,"candle[lit=true]")
    # 西尽间西端朱线分出窄隔，朝次间的门与隔口前后相错。
    _tiandi_panel(b,x-14,z,-7,4,"board")
    b.fill(x-14,71,z-1,x-14,74,z+1,"air")
    _tiandi_desk(b,x-12,71,z-7)
    _couch(b,x-12,71,z+3,1,"green")
    b.set(x-15,71,z-7,"barrel[facing=south]")
    b.set(x-15,72,z-7,"spruce_slab")
    # 东次间槅扇外凸的小格，按一组浅格转译，留南口。南窗下不拦横向穿行。
    _tiandi_fold(b,x+4,z,-7,4,(-1,1))
    _tiandi_fold(b,x+10,z,-7,4,(0,1))
    _tiandi_seat(b,x+7,71,z-7,"cyan")
    _tiandi_desk(b,x+7,71,z+4)
    b.set(x+7,73,z+4,"white_carpet")
    u=x+5
    b.fill(u,71,z-4,u,71,z-2,BEAM)
    b.fill(u,75,z-4,u,75,z-2,BEAM)
    for j in (-4,-2):b.fill(u,72,z+j,u,74,z+j,"stripped_dark_oak_log")
    b.set(u,73,z-3,WOOD)
    b.set(u,74,z-3,"flower_pot")
    b.set(u,72,z-3,"spruce_slab")
    # 样015-2东尽间北廊封入。短横隔距北柱约五格，西梃向南，扇端再往东收。
    _tiandi_fold(b,x,z-3,10,16,(11,12),along=True)
    b.fill(x+10,71,z-1,x+10,76,z-1,"stripped_dark_oak_log")
    b.fill(x+11,71,z-1,x+11,74,z-1,"dark_oak_trapdoor[open=true,facing=south]")
    b.set(x+11,75,z-1,"dark_oak_stairs[half=top,facing=west]")
    b.fill(x+10,77,z-1,x+16,77,z-1,"dark_oak_log[axis=x]")
    b.fill(x+14,71,z-7,x+15,72,z-7,BEAM)
    b.set(x+14,73,z-7,"flower_pot")
    b.set(x+15,73,z-7,"dark_oak_slab")
    _lamp(b,x+13,71,z-6,4)
    # 临南窗留妆案，镜面与帘架为居室推拟。
    _mirror(b,x+13,71,z+4)
    b.fill(x+12,71,z+3,x+14,71,z+3,BEAM)
    b.set(x+12,72,z+3,"candle[lit=true]")
    b.set(x+14,72,z+3,"spruce_slab")
    b.set(x+13,71,z+1,"dark_oak_slab")
    for s in (-1,1):
        b.fill(x+s*3,71,z+2,x+s*3,71,z+4,"dark_oak_slab[type=top]")
        b.set(x+s*3,72,z+3,"potted_azalea_bush")
    _lamp(b,x-2,71,z-3,5)


def _tiandi_cross_rear(b,x,z):
    """图65穿堂殿后檐。两端各两间在外柱线见短框，东端另有一条偏内的折线。"""
    for s in (-1,1):
        for j in (10,16):
            # 两侧加短返，内外窗之间留一格，不从住处穿向明间后的廊。
            u=x+s*j
            b.set(u,71,z-6,STONE)
            b.fill(u,72,z-6,u,76,z-6,"white_terracotta")
        for j in (13,19):
            u=x+s*j
            # 外檐短框下为实槛。内侧仍依原图保留横向边线，罩面上透光。
            b.fill(u-2,71,z-7,u+2,71,z-7,STONE)
            b.fill(u-2,72,z-7,u+2,76,z-7,"white_terracotta")
            b.fill(u-2,72,z-7,u+2,72,z-7,"dark_oak_log[axis=x]")
            b.fill(u-2,73,z-7,u+2,75,z-7,PAPER)
            for i in (-2,0,2):
                b.fill(u+i,73,z-7,u+i,75,z-7,"stripped_dark_oak_log")
            b.fill(u-2,76,z-7,u+2,76,z-7,"dark_oak_log[axis=x]")
            b.fill(u-2,70,z-6,u+2,70,z-6,WOOD)
            b.fill(u-2,72,z-5,u+2,72,z-5,"dark_oak_log[axis=x]")
            b.fill(u-2,73,z-5,u+2,75,z-5,"air")
            for i in (-2,2):
                b.fill(u+i,73,z-5,u+i,75,z-5,"mangrove_fence")
            b.fill(u-2,76,z-5,u+2,76,z-5,BEAM)
            b.fill(u-1,71,z-6,u+1,72,z-6,WOOD)
            b.fill(u-1,73,z-6,u+1,73,z-6,"spruce_slab")
    # 东尽间外轮廓的折角在靠西一侧。只收半面，不推定用途。
    b.fill(x+18,71,z-6,x+18,76,z-6,"stripped_spruce_log")


def _tiandi_cross_hall(b,x,z):
    """后殿明间直贯，两组从南面各自进屋。两边卧处用错开的槅扇遮挡。"""
    for s in (-1,1):
        a,c=sorted((s*4,s*21))
        b.fill(x+a,70,z-4,x+c,70,z+3,WOOD)
        _tiandi_panel(b,x+s*3,z,-5,4,"board")
        for j in (-3,3):b.fill(x+s*3,71,z+j,x+s*3,76,z+j,POST)
        for i in (3,10,16):b.fill(x+s*i,70,z-4,x+s*i,70,z+3,BEAM)
        _tiandi_fold(b,x+s*10,z,-4,3,(0,2) if s<0 else (-1,1))
        _tiandi_fold(b,x+s*16,z,-4,3,(-2,0) if s<0 else (-1,1))
        _tiandi_seat(b,x+s*13,71,z-4,"cyan" if s<0 else "green")
        _lamp(b,x+s*7,71,z+1,4)
        _lamp(b,x+s*13,71,z,5)
        _lamp(b,x+s*19,71,z+1,5)
    # 北边的短隔在西尽间、东次间。图中可见横线和端点，通口与窗前物件推拟。
    _tiandi_fold(b,x,z-3,-22,-16,(-18,-17),along=True)
    _tiandi_fold(b,x,z-3,3,10,(5,6),along=True)
    for a in (-21,9):
        b.set(x+a,71,z-4,"barrel[facing=up]")
    _tiandi_berth(b,x-7,z-4,"blue")
    _tiandi_berth(b,x+19,z-4,"green")
    _tiandi_desk(b,x-19,71,z+3,apron=True)
    _tiandi_desk(b,x+7,71,z+3,apron=True)
    _lamp(b,x,71,z,5)


def _tiandi174(b,x):
    """样015-2。六处宽口收扇留中路，圆记长框只示窗下低座，木色、帘架和铺面推拟。"""
    # 七间殿南三北一，十五间仅补前后明间。槛面与原坪齐平，不在脚位另加下槛。
    for i,f,z,d in ((-13,71,2074,-1),(0,71,2074,-1),(13,71,2074,-1),
                    (0,71,2065,1),(0,70,2037,-1),(0,70,2030,1)):
        c=x+i
        top=76 if f==71 else 73
        b.fill(c-2,f-1,z,c+2,f-1,z,"stripped_spruce_log[axis=x]")
        for side,face in ((-2,"east"),(2,"west")):
            u=c+side
            b.fill(u,f,z,u,f+1,z,"mangrove_planks")
            b.fill(u,f+2,z,u,top,z,"mangrove_fence")
            b.fill(u,f,z+d,u,top-1,z+d,"dark_oak_trapdoor[open=true,facing="+face+"]")
        b.fill(c-1,top,z,c+1,top,z,"dark_oak_fence")
        if f==71:
            b.fill(c-2,top-1,z,c+2,top-1,z,"dark_oak_log[axis=x]")
    # 南窗四格，原有西尽间、东次间案面不动。后十五间北窗补一格，东组补相对的一格。
    # 东组东沿收在现槅扇之内，纸损处不作对称外推。
    for a,h,desk,f,z,rug in ((-21,-17,True,71,2073,"blue"),(-9,-4,False,71,2073,"blue"),
                           (4,9,True,71,2073,"green"),(17,21,False,71,2073,"green"),
                           (-9,-4,False,70,2031,"blue"),(17,20,False,70,2036,"green")):
        front=z+(1 if z==2031 else -1)
        b.fill(x+a,f,z,x+h,f,z,WOOD)
        b.fill(x+a,f,front,x+h,f,front,"dark_oak_log[axis=x]")
        b.fill(x+a+1,f+1,front,x+h-1,f+1,front,rug+"_carpet")
        if not desk:
            b.fill(x+a+1,f+1,z,x+h-1,f+1,z,rug+"_carpet")


def _quanshi_rooms(b,x,z):
    """十五间有三处住名。暂分三组，外侧两组南面各开两门，不据残签指定逐间铺位。"""
    for s in (-1,1):
        _tiandi_panel(b,x+16*s,z,-3,2,"board",70)
        for offset in (3,10,28,34):
            _tiandi_fold(b,x+offset*s,z,-3,2,(-1,1) if offset in (3,28) else (-2,0),70)
        _tiandi_pad(b,x+13*s,z-3,2,"blue" if s<0 else "green",70)
        _tiandi_desk(b,x+7*s,70,z+2,apron=True)
        _tiandi_seat(b,x+19*s,70,z-3,"green")
        _tiandi_desk(b,x+25*s,70,z-3,apron=True)
        _tiandi_pad(b,x+43*s,z-3,2,"red" if s<0 else "cyan",70)
        _tiandi_desk(b,x+31*s,70,z+2,apron=True)
        for i in (7,24,37):
            _lamp(b,x+i*s,70,z,3)
        # 侧房两端各收一扇分隔，卧处不直接通到外廊。
        for j in (21,40):
            _tiandi_fold(b,x+j*s,z,-3,2,(-1,1),70)


def _tiandi_apricot(b):
    """杏树院与倒座。样010-3两次间的短横线、晚图住签及侍房内隔分开读。"""
    cols=(1390,1397,1403,1409)
    _tiandi_side_hall(b,cols,1400)
    # 西间前窗下为低坐，东间后墙留铺。两侧短横线不定为炕，不起烟道。
    for x in cols[1:-1]:
        b.set(x,74,2073,"dark_oak_fence")
        b.set(x,75,2073,"dark_oak_log[axis=z]")
        b.set(x,74,2074,"dark_oak_fence")
        b.set(x,75,2074,"dark_oak_log[axis=z]")
    _tiandi_desk(b,1393,70,2070,apron=True)
    _tiandi_seat(b,1393,70,2077,"blue",-1)
    _tiandi_pad(b,1406,2070,2,"red",70)
    # 两间各收一线低格。靠东山与西山留半扇，明间门扇向内收。
    for x in (1391,1396,1404,1408):
        b.fill(x,70,2075,x,71,2075,WOOD)
        b.set(x,72,2075,"dark_oak_fence")
        b.set(x,73,2075,"spruce_slab")
    b.fill(1404,70,2077,1408,70,2077,BEAM)
    b.fill(1404,71,2077,1408,71,2077,"spruce_slab")
    _tiandi_seat(b,1400,70,2070,"blue")
    b.fill(1390,75,2074,1409,75,2074,"dark_oak_log[axis=x]")
    for x in (1393,1400,1406):
        b.set(x,74,2074,"lantern[hanging=true]")
    # 南倒座签在东间。北入，西间有分扇，明间南缘一道浅隔，东间南边另有短格。
    _six_service_row(b,cols,2104,2112,0,(1,),(),((1400,-1,2),))
    for x in cols[1:-1]:
        _tiandi_fold(b,x,2108,-3,3,(-1,1) if x==1397 else (-2,0),70)
    _tiandi_pad(b,1393,2111,2,"light_gray",70,-1)
    b.fill(1398,70,2111,1402,70,2111,BEAM)
    b.fill(1398,71,2111,1402,71,2111,"spruce_slab")
    for x in (1404,1408):
        b.fill(x,70,2110,x,72,2110,"stripped_spruce_log")
    b.fill(1405,70,2110,1407,70,2110,WOOD)
    b.fill(1405,71,2110,1407,71,2110,"spruce_slab")
    b.fill(1404,73,2110,1408,73,2110,"dark_oak_log[axis=x]")
    b.fill(1408,70,2105,1408,71,2106,WOOD)
    # 正房后面北向三间与正房隔墙，不从侍房穿进寝处。
    _six_service_row(b,(1390,1396,1402,1407),2060,2067,0,(1,),(),((1399,-1,1),))
    for x in (1396,1402):
        _tiandi_fold(b,x,2063,-2,3,(-1,1),70)
    b.fill(1391,70,2066,1395,70,2066,WOOD)
    b.fill(1391,71,2066,1395,71,2066,"spruce_slab")
    # 两排小房的灯挂在槅扇上方的横枋下，避开通口。灯位为夜行补配。
    for z,left,right,posts in ((2063,1390,1407,(1395,1403)),(2108,1390,1409,(1396,1404))):
        b.fill(left,75,z,right,75,z,"dark_oak_log[axis=x]")
        for x in posts:
            b.set(x,74,z,"lantern[hanging=true]")
    # 侧墙与台面收住两檐。背靠背的窄天沟合于共墙顶，廊柱外保留东西向通口。
    b.fill(1390,70,2067,1407,74,2067,"white_terracotta")
    for x in (1390,1396,1397,1402,1403,1407):
        b.fill(x,70,2067,x,74,2067,"stripped_spruce_log")
    b.fill(1390,75,2067,1407,75,2067,"dark_oak_log[axis=x]")
    b.fill(1390,76,2067,1407,76,2067,TILE)
    # 样010-3、011-3的西向夹道约在两檐中点。样015-2向东添红线，过中路向北折。
    b.fill(1399,68,2083,1401,68,2102,PATH)
    b.fill(1388,68,2092,1404,68,2094,PATH)
    b.fill(1402,68,2086,1404,68,2093,PATH)
    b.fill(1404,68,2086,1410,68,2088,PATH)
    for a,stop,lo,hi in ((1388,1390,2092,2094),(1411,1409,2086,2088)):
        for z in (2081,2104):
            b.fill(a,69,z,stop,69,z,EDGE)
            b.fill(a,70,z,stop,73,z,"white_terracotta")
            b.fill(a,74,z,stop,74,z,BEAM)
            b.fill(stop,70,z,stop,74,z,POST)
        for j in range(2081,2105):
            if lo<=j<=hi:continue
            if b.get(a,71,j)==POST:continue
            b.fill(a,69,j,a,69,j,EDGE)
            b.fill(a,70,j,a,73,j,"white_terracotta")
            b.set(a,74,j,BEAM)
            if j in (lo-1,hi+1):
                b.fill(a,69,j,a,73,j,POST)
            if a==1411 and j in (2082,2092,2096):
                b.fill(a,71,j,a,72,j,RAIL)
        b.fill(a,74,lo-1,a,74,hi+1,BEAM)
        b.fill(a,73,lo,a,73,hi,"dark_oak_fence")
    # 两侧夹廊台明与院地各差一格，甬路两头及后排横廊各设两级。
    for x,z,t in ((1385,2092,2094),(1389,2092,2094),(1410,2086,2088),(1414,2086,2088)):
        b.fill(x,69,z,x,69,t,"smooth_stone_slab")
    for z in (2053,2057):
        b.fill(1397,69,z,1399,69,z,"smooth_stone_slab")
        b.fill(1401,69,z,1402,69,z,"smooth_stone_slab")
    b.fill(1397,68,2049,1398,68,2052,PATH)
    b.fill(1386,69,2047,1387,69,2047,"smooth_stone_slab")


def _quanshi_north(b):
    """样010-3、011-3及咸丰五年分住图。北墙外二间更房，东间朝南开门。"""
    # 010-2北墙到岸二十五尺。晚图岸线北鼓，西首小房前有折路，墙门正对叠石。
    # 每列收一段实土。边缘两级降至水面，东北旧桥的引路和桥下水槽均不动。
    for x in range(1378,1485):
        if x<1390:
            z=2008+(1390-x)*4//3
        elif x<1406:z=2008
        elif x<1418:z=2008-(x-1406)//6
        elif x<1431:z=2006
        elif x<1454:z=2005
        elif x<1466:z=2005+(x-1454)//6
        else:z=2007+(x-1466)*3//4
        b.land(x,z,x,2025)
        b.land(x,z,x,z,66)
        b.land(x,z+1,x,z+1,67)
        # 驳岸图线起伏处，土肩以低石收住。石种与出头高度只取大意，不切进水槽。
        if 1391<=x<=1473 and not 1431<=x<=1440:
            j=(x*7+x//4)%13
            b.set(x,66,z,("cobblestone","andesite","stone","mossy_cobblestone")[j%4])
            if j in (0,1,3,4,7,9,12):
                b.set(x,67,z,"cobblestone_slab" if j%2 else "andesite_slab")
            if j in (2,5,6,10):b.set(x,67,z+1,"andesite")
    # 中间叠石与东北转折各有一步较低的滩脚，覆盖铺地在合成时向外伸出的两格。
    b.land(1432,2004,1440,2004,66)
    b.land(1485,2020,1485,2020,66)
    b.land(1485,2021,1485,2025,67)
    b.land(1486,2021,1486,2027,66)
    # 北墙高六尺八寸。明间外墙门比院内台阶略窄，门枋和出檐推拟。
    for a,c in ((1389,1433),(1439,1483)):
        b.fill(a,69,2025,c,69,2025,STONE)
        b.fill(a,70,2025,c,72,2025,"white_terracotta")
        b.fill(a,73,2025,c,73,2025,"deepslate_tile_slab")
    for x in (1389,1483):
        b.fill(x,69,2025,x,69,2028,STONE)
        b.fill(x,70,2025,x,72,2028,"white_terracotta")
        b.fill(x,73,2025,x,73,2028,"deepslate_tile_slab")
    for x in (1433,1439):
        b.fill(x,69,2025,x,72,2025,POST)
        b.set(x,72,2024,"dark_oak_stairs[facing=south,half=top]")
    b.fill(1433,73,2025,1439,73,2025,"dark_oak_log[axis=x]")
    b.fill(1434,72,2025,1438,72,2025,BEAM)
    b.fill(1432,74,2024,1440,74,2026,"deepslate_tile_slab")
    b.fill(1432,74,2025,1440,74,2025,TILE)
    b.fill(1433,75,2025,1439,75,2025,"polished_deepslate_slab")
    b.fill(1435,68,2008,1437,68,2025,PATH)
    b.fill(1434,68,2024,1438,68,2025,EDGE)
    b.fill(1435,68,2024,1437,68,2025,PATH)
    for x in (1434,1438):
        b.set(x,73,2024,BEAM)
        b.set(x,72,2024,"lantern[hanging=true]")
    # 图65的沿岸路在门北折西，墙外更房靠北。东段据复原总图接东山夹路。
    b.fill(1386,68,2019,1472,68,2020,PATH)
    b.fill(1385,68,2019,1386,68,2026,PATH)
    b.fill(1472,68,2019,1473,68,2022,PATH)
    b.fill(1473,68,2021,1482,68,2022,PATH)
    b.fill(1482,68,2022,1484,68,2023,PATH)
    b.fill(1484,68,2024,1484,68,2035,PATH)
    b.fill(1484,69,2033,1484,69,2035,"smooth_stone_slab")
    b.set(1483,69,2042,"stone_brick_stairs[facing=north]")
    # 轴线北端为山石，未见泊船设施。中间两级石踏随现水面收低。
    for x in (1435,1436,1437):
        b.set(x,67,2006,"stone_brick_stairs[facing=south]")
        b.set(x,68,2007,"stone_brick_stairs[facing=south]")
        b.set(x,66,2005,"andesite")
    for x,z,h in ((1433,2007,68),(1433,2006,67),(1434,2006,68),
                  (1438,2006,67),(1439,2006,68),(1438,2007,69),(1440,2007,68)):
        b.fill(x,66,z,x,h,z,"andesite" if x%2 else "cobblestone")
        b.set(x,h+1,z,"andesite_slab" if x%2 else "stone_slab")
    # 表一的更房面阔八尺两间，深十尺。柱高七尺，台明一尺。
    _tiandi_gate_house(b,1390,2011,"s",(0,5,10),room=6,porch=0,doors=(1,))
    _tiandi_fold(b,1395,2014,-2,2,(-1,0),70)
    b.fill(1396,68,2019,1398,68,2020,EDGE)
    b.fill(1396,69,2019,1398,69,2019,"stone_brick_stairs[facing=north]")


def _quanshi_lights(b):
    """十五间北檐明间以外四处短矩形临坐卧处。取上窗、下实槛，不以之作后门。"""
    for x in (1393,1423,1449,1479):
        b.fill(x-2,70,2030,x+2,71,2030,"mangrove_planks")
        b.fill(x-2,72,2030,x+2,73,2030,PAPER)
        for u in (x-2,x,x+2):
            b.fill(u,72,2030,u,73,2030,"dark_oak_fence")
        b.fill(x-2,72,2029,x+2,72,2029,"spruce_slab")
        b.fill(x-2,74,2029,x+2,74,2029,"dark_oak_log[axis=x]")
        for u in (x-2,x+2):
            b.set(u,73,2029,"spruce_fence")
    # 分门进入的左右两组，门与窗下小案错开。明确开口三格，两边各一扇。
    for x in (1399,1411,1460,1473):
        for s in (-1,1):
            b.fill(x+2*s,70,2037,x+2*s,71,2037,"mangrove_planks")
            b.fill(x+2*s,72,2037,x+2*s,73,2037,"mangrove_fence")
            b.fill(x+2*s,70,2036,x+2*s,73,2036,
                   "dark_oak_trapdoor[open=true,facing="+("east" if s<0 else "west")+"]")
        b.fill(x-1,73,2037,x+1,73,2037,"dark_oak_fence")
        b.fill(x-1,69,2042,x+1,69,2042,"stone_brick_stairs[facing=north]")


def _tiandi_gate_house(b,x,z,facing,cols,*,room=8,porch=3,wing=False,doors=(1,),duty=None,high_post=False):
    """宫门前后配屋。原点取背檐端柱，u 沿面阔，v 由后墙走向前廊。"""
    from timber import _Frame
    t=_Frame(b,x,z,facing)
    w=cols[-1]
    d=room+porch
    # 表一西门房及其西三间檐柱八尺五寸，台面至檐枋下取五格。
    e=75 if wing or high_post else 74
    wood=POST if wing else "stripped_spruce_log"
    trim=TEAL if wing else "stripped_dark_oak_log"
    purlin=t.beam("dark_oak_log")
    tie=t.beam("stripped_spruce_log",1)
    t.f(0,69,0,w,69,d+1,EDGE)
    t.f(1,69,1,w-1,69,room-1,WOOD if wing else STONE)
    if porch:t.f(1,69,room,w-1,69,d-1,PATH)
    # 只开朝向本院的门。贴背处各砌一墙，不把两进连成贯穿的穿堂。
    t.f(0,70,0,w,70,0,STONE)
    t.f(0,71,0,w,e-1,0,"white_terracotta")
    for i in (0,w):
        t.f(i,70,0,i,70,room,STONE)
        t.f(i,71,0,i,e-1,room,"white_terracotta")
    for v in sorted({0,room,d}):
        t.f(0,e,v,w,e,v,purlin)
        for u in cols:
            t.s(u,70,v,EDGE)
            t.f(u,71,v,u,e-1,v,wood)
    for u in cols:
        t.f(u,e,0,u,e,d,tie)
    if porch:
        for a,c in zip(cols,cols[1:]):
            t.f(a+1,e-1,d,c-1,e-1,d,trim)
            for i in (a+1,c-1):
                t.s(i,e-1,d,t.stairs("spruce",0,True))
        # 廊步独立留空。梁头外伸，短榫托住檩下，每边只在明间柱旁悬灯。
        for i in cols:
            t.s(i,e-1,d+1,t.stairs("dark_oak",2,True))
        for i in cols[1:-1]:
            t.s(i,e-1,room+1,"lantern[hanging=true]")
    # 明间门边留实框，上为横披。次间槛下整板、窗心分两扇。
    for j,(a,c) in enumerate(zip(cols,cols[1:])):
        m=(a+c)//2
        if j in doors:
            # 值院小格逐间临院开。相邻门间留完整木框，原有三格通口仍用原宽。
            narrow=duty=="inner" and j in (0,2,4)
            lo,hi=(m,m+1) if narrow else (m-1,m+1)
            t.f(lo,69,d+2,hi,69,d+2,"smooth_stone_slab")
            if duty in ("south_row","return","inner","east","gate","outer"):
                t.f(lo,69,room,hi,69,room,t.beam("stripped_spruce_log"))
            for u in range(a+1,c):
                if lo<=u<=hi:
                    t.s(u,e-1,room,"dark_oak_fence")
                else:
                    t.f(u,70,room,u,e-1,room,BEAM)
                    t.f(u,71,room,u,e-2,room,"mangrove_planks" if wing else WOOD)
                    if duty=="south_row" and u==c-1 and u>hi+1:
                        # 短门框旁以一扇槛窗采光。扇宽及采光面为推拟。
                        t.f(u,71,room,u,e-2,room,PAPER)
                    if (porch or duty=="south_row" or narrow) and u in (lo-1,hi+1):
                        # 门扇贴框向内收。廊柱下留通口。
                        way=t.dirs[1 if u<lo else 3]
                        panel=("dark_oak" if wing else "spruce")+"_trapdoor[facing="+way+",open=true]"
                        t.f(u,70,room-1,u,72,room-1,panel)
        else:
            t.f(a+1,70,room,c-1,70,room,BEAM)
            t.f(a+1,71,room,c-1,e-2,room,PAPER)
            if wing:
                t.f(a+1,e-2,room,c-1,e-2,room,"dark_oak_fence")
            t.f(m,71,room,m,e-2,room,wood)
            t.f(a+1,e-1,room,c-1,e-1,room,trim)
    # 顺山排屋山墙齐收。保留各自檐沟，不用正殿大出檐盖过相邻窄屋。
    for v in range(-1,d+2):
        k=min(v+1,d+1-v)
        rise=(0,1,2,3,5,6,7)[k]
        top=e+1+rise//2
        t.f(0,top,v,w,top,v,TILE if rise%2 else "deepslate_tile_slab")
        t.f(0,top-1,v,w,top-1,v,purlin if not k else TILE)
        if top>=e+2:
            for u in cols:
                if u in (0,w):
                    t.f(u,e+1,v,u,top-1,v,"white_terracotta")
                    t.s(u,top-1,v,tie)
                    t.s(u,top,v,"polished_deepslate" if rise%2 else "polished_deepslate_slab")
                else:
                    t.s(u,top-2,v,tie)
    if porch:
        for i in cols:t.s(i,e,d+1,tie)
    for v in range(d//2,(d+1)//2+1):
        t.f(0,e+1,v,w,e+1,v,purlin)
    if duty:
        _tiandi_on_duty(t,cols,room,duty,doors,e)
        return
    # 灯具和几榻的形色、位置是用途推拟。小间仅设长凳，通道留在窗前。
    if len(cols)==7:
        # 样011-3临岸浅房西一、中二、东三。进深窄，背墙只设置物搁板。
        for u in (cols[3],cols[5]):
            t.f(u,70,1,u,e-1,room-1,"white_terracotta")
        for a,c in ((0,cols[3]),(cols[3],cols[5]),(cols[5],w)):
            t.f(a+1,70,1,a+2,70,1,WOOD)
            t.f(a+1,71,1,a+2,71,1,"dark_oak_slab")
            t.s(c-1,70,1,WOOD)
            t.s(c-1,71,1,"lantern")
        return
    if len(cols)==3:
        t.f(1,70,1,cols[1]-1,70,1,t.stairs("spruce",2))
        t.s(w-2,70,1,WOOD)
        t.s(w-2,71,1,"lantern")
        if len(doors)>1:
            t.f(cols[1],70,1,cols[1],e-1,room-1,WOOD)
        return
    for u in cols[1:-1]:
        t.s(u,e-1,room//2,"lantern[hanging=true]")
    if not wing:
        if room<8:
            t.f(1,70,1,cols[1]-1,70,1,t.stairs("spruce",2))
            t.f(cols[2]+1,70,1,w-1,70,2,WOOD)
            t.f(cols[2]+1,71,1,w-1,71,1,"dark_oak_slab")
            return
        t.f(1,70,1,cols[1]-1,70,2,WOOD)
        t.f(2,71,1,cols[1]-2,71,2,"gray_carpet" if porch else "brown_carpet")
        t.f(1,71,1,1,71,2,"spruce_slab")
        t.f(2,70,3,cols[1]-2,70,3,"dark_oak_slab")
        u=(cols[-2]+w)//2
        for i in (-1,1):
            t.s(u+i,70,room-2,"dark_oak_fence")
            t.s(u+i,71,room-2,t.stairs("spruce",1 if i>0 else 3,True))
        t.s(u,71,room-2,"spruce_slab[type=top]")
        t.s(u-1,72,room-2,"dark_oak_slab")
        t.s(u,70,room-4,t.stairs("spruce",2))
        return
    # 两配殿各在次间留坐卧处。板隔沿柱缝，只围内半间，仍可顺着前窗行走。
    u=cols[1]
    t.f(u,70,1,u,e-1,3,BEAM)
    t.f(u,71,1,u,e-2,2,PAPER)
    t.f(1,70,1,u-1,70,3,WOOD)
    t.f(2,71,1,u-2,71,3,"green_carpet" if facing=="e" else "brown_carpet")
    t.f(1,71,1,1,71,3,"birch_slab")
    t.f(2,70,4,u-2,70,4,"spruce_slab")
    mid=(cols[-2]+w)//2
    for i in (-1,1):
        t.s(mid+i,70,room-2,"dark_oak_fence")
        t.s(mid+i,71,room-2,t.stairs("dark_oak",1 if i>0 else 3,True))
    t.s(mid,71,room-2,"dark_oak_slab[type=top]")
    t.s(mid,72,room-2,"flower_pot")
    t.s(mid+1,70,room-4,t.stairs("spruce",2))
    t.f(mid-1,70,1,mid+1,71,1,WOOD)
    t.s(mid,71,1,"stripped_dark_oak_log")
    t.f(mid-1,72,1,mid+1,72,1,"dark_oak_slab")


def _tiandi_gate_screen(b,x):
    """样015-2朱线。三面板墙挡中路，门后可转入两侧游廊或折回院内。"""
    for s in (-1,1):
        # 院内十字甬路。两支南折，在照壁前各回到宫门一端。
        b.fill(x+10*s,68,2137,x+14*s,68,2141,PATH)
        b.fill(x+11*s,68,2128,x+14*s,68,2139,PATH)
        b.fill(x+s,68,2134,x+12*s,68,2136,PATH)
        b.fill(x+9*s,69,2138,x+9*s,69,2140,EDGE)
        b.fill(x+9*s,70,2138,x+9*s,73,2140,WOOD)
        b.fill(x+9*s,74,2138,x+9*s,74,2140,"dark_oak_slab")
        b.fill(x+9*s,70,2140,x+9*s,73,2140,BEAM)
    b.fill(x-9,69,2138,x+9,69,2138,EDGE)
    for i in range(-9,10):
        b.fill(x+i,70,2138,x+i,73,2138,
               "stripped_dark_oak_log" if i%3==0 else WOOD)
    b.fill(x-9,74,2138,x+9,74,2138,"dark_oak_slab")
    b.fill(x-9,68,2138,x+9,68,2140,PATH)


def _tiandi_front_gate(b,x):
    """三间门。柱心间距七、六、七格，门身九格，前后廊各三格。"""
    from timber import _Frame,_roof
    axes=(-10,-3,3,10)
    b.fill(x-10,69,2141,x+10,69,2158,EDGE)
    b.fill(x-9,69,2142,x+9,69,2157,PATH)
    b.fill(x-2,69,2141,x+2,69,2158,"smooth_stone")
    for z in (2140,2159):
        b.fill(x-2,69,z,x+2,69,z,"smooth_stone_slab")
    for s in (-1,1):
        u=x+10*s
        b.fill(u,70,2145,u,70,2154,STONE)
        b.fill(u,71,2145,u,74,2154,"white_terracotta")
    for z in (2142,2145,2154,2157):
        b.fill(x-10,75,z,x+10,75,z,"dark_oak_log[axis=x]")
        b.fill(x-10,74,z,x+10,74,z,TEAL)
        for a in axes:
            b.set(x+a,70,z,EDGE)
            b.fill(x+a,71,z,x+a,74,z,POST)
            b.fill(x+a,75,2142,x+a,75,2157,"stripped_mangrove_log[axis=z]")
        # 中间过门。两次间不向门外另开穿行口，由明间侧入。
        for s in (-1,1):
            if z in (2145,2154):
                b.fill(x+4*s,70,z,x+9*s,71,z,BEAM)
                b.fill(x+4*s,72,z,x+9*s,73,z,PAPER)
                for j in (4,7,9):
                    b.fill(x+j*s,72,z,x+j*s,73,z,"mangrove_planks")
            else:
                for j in (2,4,9):
                    b.set(x+j*s,74,z,"dark_oak_stairs[facing="+("east" if j*s in (-2,4,-9) else "west")+",half=top]")
    for s in (-1,1):
        # 两叶板门折向北面，门轴和门扇不占正中三格。
        u=x+3*s
        b.fill(u,74,2145,u,74,2154,BEAM)
        b.fill(u-s,70,2152,u-s,73,2154,"mangrove_planks")
        b.fill(u-s,71,2152,u-s,71,2154,"stripped_mangrove_log[axis=z]")
        b.fill(u-s,73,2152,u-s,73,2154,"stripped_mangrove_log[axis=z]")
        for z in (2147,2151):
            b.fill(x+4*s,75,z,x+9*s,75,z,"dark_oak_log[axis=x]")
            b.set(x+6*s,74,z,"lantern[hanging=true]")
        b.fill(x+8*s,70,2147,x+8*s,70,2152,"spruce_stairs[facing="+("east" if s>0 else "west")+"]")
    # 朱柱头伸出一格，前、后廊的额枋各自托檐。灯不压门洞。
    for z,turn in ((2141,"south"),(2158,"north")):
        for a in axes:
            b.fill(x+a-1,75,z,x+a+1,75,z,"stripped_spruce_log[axis=x]")
            b.set(x+a,74,z,"dark_oak_stairs[facing="+turn+",half=top]")
        for a in (-4,4):
            b.set(x+a,74,z,"lantern[hanging=true]")
    _roof(_Frame(b,x,2149,"s"),76,21,16,2,"xie","gray","palace",axes)
    _tiandi_gate_screen(b,x)


def _tiandi_gate_turns(b,x):
    """配殿前廊折向宫门的两段短廊，外沿有檐柱，里口两列踏步。"""
    for s in (-1,1):
        for i,j in ((10,24),(21,24)):
            z=2142 if i==10 else 2139
            a,c=x+i*s,x+j*s
            b.fill(a,69,z,c,69,2145,PATH)
            b.fill(a,74,z,c,74,2145,BEAM)
            b.fill(a,75,z,c,75,2145,TILE)
        b.fill(x+10*s,75,2141,x+24*s,75,2141,"deepslate_tile_slab")
        b.fill(x+11*s,76,2143,x+22*s,76,2144,"deepslate_tile_slab")
        b.fill(x+22*s,76,2139,x+23*s,76,2144,"deepslate_tile_slab")
        b.fill(x+11*s,69,2141,x+14*s,69,2141,"smooth_stone_slab")
        b.fill(x+21*s,69,2141,x+24*s,69,2141,PATH)
        for i in (15,21,24):
            a=x+i*s
            for z in (2142,2145):
                b.set(a,70,z,EDGE)
                b.fill(a,71,z,a,73,z,POST)
        b.fill(x+11*s,74,2142,x+20*s,74,2142,"dark_oak_log[axis=x]")
        b.set(x+18*s,73,2142,"lantern[hanging=true]")


def _tiandi_north_turns(b,x):
    """配殿前廊北端通正殿，旁支续到倒座山侧。正殿台明高一格。"""
    for s in (-1,1):
        a,c=x+21*s,x+24*s
        # 原东西横廊止于 2109，配殿头一架自 2119 起。此间两列通行。
        b.fill(a,69,2110,c,69,2118,PATH)
        b.fill(x+18*s,69,2113,a,69,2116,PATH)
        b.fill(x+18*s,70,2114,x+18*s,70,2115,"smooth_stone_slab")
        b.fill(x+25*s,69,2114,x+25*s,69,2116,"smooth_stone_slab")
        b.fill(x+20*s,69,2117,x+20*s,69,2118,"smooth_stone_slab")
        for u in (a,c):
            for z in (2113,2116):
                b.set(u,70,z,EDGE)
                b.fill(u,71,z,u,73,z,POST)
            b.fill(u,74,2110,u,74,2118,"dark_oak_log[axis=z]")
        b.fill(a,75,2110,c,75,2118,TILE)
        b.fill(x+22*s,76,2110,x+23*s,76,2118,"deepslate_tile_slab")
        b.fill(x+17*s,75,2113,a,75,2116,TILE)
        b.fill(x+17*s,76,2114,a,76,2115,"deepslate_tile_slab")
        for z in (2113,2116):
            b.fill(x+17*s,74,z,c,74,z,"dark_oak_log[axis=x]")
            b.fill(x+17*s,75,z,x+17*s,78,z,BEAM)
        b.set(x+23*s,73,2113,"lantern[hanging=true]")


def _tiandi_on_duty(t,cols,depth,role,doors,e):
    """小房以案凳、搁板示意值守。样011-3看不定烟道和器具，不在值院砌炕。"""
    w=cols[-1]
    def bench(i,k):
        t.f(i,70,1,k,70,1,t.stairs("spruce",2))
    def shelf(i,k):
        t.f(i,70,1,k,70,1,WOOD)
        t.f(i,71,1,k,71,1,"dark_oak_slab")
    def desk(u):
        for j in (-1,1):
            t.s(u+j,70,depth-2,"dark_oak_fence")
            t.s(u+j,71,depth-2,t.stairs("spruce",1 if j>0 else 3,True))
        t.s(u,71,depth-2,"spruce_slab[type=top]")
        t.s(u-1,72,depth-2,"lantern")
        t.s(u,70,depth-4,t.stairs("spruce",2))
    if role=="gate":
        # 有门房、值房之名，无逐件陈设单。用可移的案、凳与木匣，槛下留出候值处。
        bench(1,cols[1]-1)
        shelf(cols[-2]+1,w-1)
        desk((w+cols[-2])//2)
        for i in cols[1:-1]:
            t.s(i,e-1,4,"lantern[hanging=true]")
        return
    if role=="south_row":
        # 样010-3及015-2北面三个短框，门内不立贯通隔墙，案凳离开三条入内线。
        bench(1,cols[1]-1)
        shelf(cols[-2]+1,w-1)
        for i in cols[1:-1]:
            t.s(i,e-1,depth//2,"lantern[hanging=true]")
        return
    if role=="outer":
        # 宫门东侧第二座三间。西端一短横线只取低隔，后檐的小方框不另开外门。
        t.f(1,70,3,cols[1]-1,70,3,BEAM)
        t.f(1,71,3,cols[1]-1,71,3,"spruce_slab")
        t.f(cols[1],70,1,cols[1],73,3,"stripped_spruce_log")
        t.f(cols[1],71,1,cols[1],72,2,PAPER)
        shelf(1,cols[1]-1)
        desk((w+cols[-2])//2)
        t.s(cols[1],73,5,"lantern[hanging=true]")
        return
    if role in ("inner","east"):
        # 西向两列檐门内收扇，槛窗下实上明，夹道不另占地。
        for j in doors:
            if role=="inner" and j in (0,2,4):continue
            m=(cols[j]+cols[j+1])//2
            for side in (-1,1):
                wood="spruce_trapdoor[facing="+t.dirs[1 if side<0 else 3]+",open=true]"
                t.f(m+side*2,70,depth-1,m+side*2,72,depth-1,wood)
        for j,(a,c) in enumerate(zip(cols,cols[1:])):
            if j in doors:continue
            for i in (a+1,c-1):
                t.s(i,72,depth,"spruce_fence")
    if role=="inner":
        # 五间东侧另有点列，连背墙分出一窄条。保留纵向柱线，不将背后小格认作炕口。
        t.f(0,74,3,w,74,3,t.beam("dark_oak_log"))
        for u in cols[1:-1]:
            t.s(u,70,3,EDGE)
            t.f(u,71,3,u,73,3,"stripped_spruce_log")
            t.f(u,74,0,u,74,depth,t.beam("stripped_spruce_log",1))
        for i in (0,2,4):
            a,c=cols[i:i+2]
            t.f(a+1,70,3,c-1,70,3,WOOD)
            t.f(a+1,71,3,c-1,72,3,PAPER if i==2 else "spruce_fence")
            t.f(a+1,73,3,c-1,73,3,BEAM)
        shelf(1,cols[1]-1)
        bench(cols[-2]+1,w-1)
        for u in (cols[1],cols[-2]):
            t.s(u,73,depth-4,"lantern[hanging=true]")
        # 当中开向夹巷，案位无考，留空避开进深线。
        return
    if role=="east":
        # 六间以两处向西的出入为重，南北两段各用一案。中间的横线到屋外尚相接，
        # 不足以证明两所完全隔断。留后部短隔、前部相通。
        u=cols[3]
        t.f(u,70,1,u,73,depth-4,WOOD)
        t.f(u,71,2,u,72,depth-4,PAPER)
        t.f(u,70,depth-3,u,73,depth-3,"stripped_spruce_log")
        for i in (0,5):
            desk((cols[i]+cols[i+1])//2)
        bench(cols[1]+1,cols[2]-1)
        shelf(cols[3]+1,cols[4]-1)
        for u in (cols[2],cols[4]):
            t.s(u,73,depth//2,"lantern[hanging=true]")
        return
    if role=="room" and depth>=7:
        desk((cols[-2]+w)//2)
        bench(1,cols[1]-1)
    else:
        if role in ("seat","return"):bench(1,cols[1]-1)
        else:shelf(1,cols[1]-1)
        if len(cols)==2:
            t.f(w//2,74,0,w//2,74,depth,t.beam("stripped_spruce_log",1))
        t.s(cols[-2] or w//2,73,depth//2,"lantern[hanging=true]")
    if len(cols)>3:
        t.s(cols[1],73,depth//2,"lantern[hanging=true]")


def _tiandi_side_cell(b,x,z,face,width,depth,*,floor=69,shared=False):
    """样011-3东配殿山旁及值院厢端的短格。只表围护，不认作井、厕、灶。"""
    from timber import _Frame
    t=_Frame(b,x,z,face)
    # 短屋收在两山之间，檐口低一层。无独立大屋脊，墙顶借通檩找坡。
    t.f(0,floor,0,width,floor,depth,EDGE)
    t.f(1,floor,1,width-1,floor,depth-1,STONE)
    if not shared:
        t.f(0,floor+1,0,width,floor+3,0,"white_terracotta")
        t.f(0,floor+1,0,width,floor+1,0,STONE)
    for i in (0,width):
        t.f(i,floor+1,1,i,floor+3,depth-1,"white_terracotta")
        t.f(i,floor+1,1,i,floor+1,depth-1,STONE)
        t.f(i,floor+1,depth,i,floor+3,depth,"stripped_spruce_log")
    for v in range(int(shared),depth+1):
        t.f(0,floor+4,v,width,floor+4,v,t.beam("dark_oak_log") if v in (0,depth) else "spruce_planks")
        t.f(0,floor+5,v,width,floor+5,v,TILE if v*2<depth else "deepslate_tile_slab")
    # 最窄者只留门。稍宽者门侧设一扇高槛小窗，开扇及灯具为陈设推拟。
    if width>3:
        t.f(3,floor+1,depth,3,floor+3,depth,BEAM)
        t.f(4,floor+1,depth,width-1,floor+1,depth,WOOD)
        t.f(4,floor+2,depth,width-1,floor+2,depth,PAPER)
        t.f(4,floor+3,depth,width-1,floor+3,depth,"spruce_fence")
    t.f(1,floor,depth,2,floor,depth,t.beam("stripped_spruce_log"))
    t.s(1,floor+3,depth-1,"lantern[hanging=true]")
    if depth>=3:
        leaf="spruce_trapdoor[open=true,facing="+t.dirs[1]+"]"
        t.f(1,floor+1,depth-1,1,floor+2,depth-1,leaf)


def _tiandi_east_ends(b):
    """东配殿山面。北格朝廊，南格缩在背檐一边，短墙另分夹院。"""
    # 北房的前段接配殿北廊。倒座椽头压此小屋北沿，二者不穿堂。
    _tiandi_side_cell(b,1470,2113,"w",5,6)
    b.fill(1461,69,2113,1463,69,2118,PATH)
    for z in (2113,2118):
        b.fill(1461,70,z,1463,70,z,STONE)
        b.fill(1461,71,z,1463,73,z,"white_terracotta")
    b.fill(1461,73,2113,1461,73,2118,"dark_oak_log[axis=z]")
    b.fill(1461,74,2113,1463,74,2118,"deepslate_tile_slab")
    # 南小格面向折廊。沿宫门东侧排房背后留横向通路。
    _tiandi_side_cell(b,1468,2139,"w",3,5)
    b.fill(1461,69,2139,1462,69,2142,EDGE)
    b.fill(1461,69,2143,1463,69,2143,"smooth_stone_slab")
    b.fill(1461,68,2144,1474,68,2144,PATH)
    # 夹院南端一小间向外巷。夹院东排北段与南段相接处见向西短墙。
    _tiandi_side_cell(b,1478,2145,"e",3,5)
    b.fill(1484,69,2143,1484,69,2144,"smooth_stone_slab")
    b.fill(1472,69,2129,1477,69,2129,STONE)
    b.fill(1472,70,2129,1477,72,2129,"white_terracotta")
    b.fill(1472,73,2129,1477,73,2129,TILE)
    b.fill(1472,74,2129,1477,74,2129,"deepslate_tile_slab")
    b.fill(1470,68,2126,1475,68,2127,PATH)
    b.fill(1470,68,2128,1471,68,2131,PATH)
    b.fill(1470,68,2131,1475,68,2132,PATH)


def _tiandi_duty_courts(b):
    """样010-3、011-3东南群房，北三座错落，内院四合，最东两列都向西。"""
    b.land(1488,2098,1552,2154)
    b.land(1488,2155,1536,2168)
    # 保持南侧原临水房的门前巷，东边顺地收住。北列之南另留东西向夹道。
    for a,z,c,k in ((1488,2098,1489,2166),(1488,2162,1524,2164),
                    (1489,2112,1545,2113),(1500,2125,1534,2126),
                    (1501,2125,1503,2142),(1497,2138,1510,2140),
                    (1522,2125,1524,2163),(1539,2113,1541,2151),
                    (1523,2122,1540,2124),(1538,2124,1542,2128),
                    (1538,2141,1542,2146)):
        b.fill(a,68,z,c,68,k,PATH)

    def row(x,z,d,cols,depth,doors=(1,),role="room"):
        _tiandi_gate_house(b,x,z,d,cols,room=depth,porch=0,doors=doors,duty=role)
    # 由西向东。北半错台，南半西列正对倒座，中列与单间在各自的柱网收山。
    row(1490,2105,"s",(0,5,10,15),5,role="seat")
    row(1509,2100,"s",(0,6,12,18),8)
    row(1528,2102,"s",(0,6,12,18),8)
    row(1551,2111,"w",(0,8),5,(0,),"seat")
    row(1490,2114,"s",(0,7,14,21),8)
    row(1512,2114,"s",(0,5,11,16),7)
    row(1529,2114,"s",(0,6),7,(0,),"store")
    # 小院两厢相向。西侧隔巷有墙，东侧绕过短厢的北头入夹道。
    row(1490,2136,"e",(0,6,12),6,(0,),"seat")
    # 东厢北端短格。样011-3西侧两段短划与内点列，作两间各向西出、檐下留步。
    _tiandi_gate_house(b,1519,2130,"w",(0,6,12),room=6,porch=2,doors=(0,1),duty="store")
    _tiandi_side_cell(b,1516,2130,"n",5,3,floor=68,shared=True)
    b.fill(1512,70,2130,1512,72,2130,"white_terracotta")
    # 放在柱旁，避开间中通口。
    b.fill(1517,74,2130,1517,74,2136,"dark_oak_log[axis=z]")
    b.set(1517,73,2133,"lantern[hanging=true]")
    # 沿中缝分间，正中留内口。临院的两扇门可由柱外和檐内分别进出。
    b.fill(1514,70,2136,1518,73,2136,BEAM)
    b.fill(1515,70,2136,1517,72,2136,"air")
    b.fill(1514,71,2136,1514,72,2136,PAPER)
    b.fill(1518,71,2136,1518,72,2136,PAPER)
    b.fill(1507,68,2132,1508,68,2140,PATH)
    b.fill(1508,68,2126,1508,68,2131,PATH)
    # 样010-3、005-34及015-2。西三间北向，东两小间南向，外柱线齐南墙。
    # 东端分扇线约在屋深的四分之三处，留出二格檐步，后墙封实。
    row(1511,2152,"n",(0,7,14,21),9,(0,1,2),"south_row")
    _tiandi_gate_house(b,1512,2143,"s",(0,5,9),room=7,porch=2,doors=(1,),duty="return")
    row(1498,2153,"s",(0,5),5,(0,),"seat")
    row(1504,2153,"s",(0,7),5,(0,),"store")
    # 东端两排分立，内五间有后柱，外六间贴东界。夹巷不设横断的实墙。
    # 内排西边逐间有短框，外排只用可辨的两处。不在外山墙或后檐添门。
    row(1537,2126,"w",(0,5,10,16,21,26),11,(0,1,2,3,4),"inner")
    row(1551,2120,"w",(0,5,10,16,21,27,32),8,(1,4),"east")
    # 巷口与墙头按图中曲折分隔。北面通道从西进，两长排之间从北进。
    def close(x,z,X,Z):
        b.fill(x,69,z,X,69,Z,STONE)
        b.fill(x,70,z,X,72,Z,"white_terracotta")
        b.fill(x,73,z,X,73,Z,TILE)
        b.fill(x,74,z,X,74,Z,"deepslate_tile_slab")
    close(1506,2105,1508,2105)
    close(1547,2102,1549,2102)
    close(1550,2102,1550,2103)
    close(1551,2103,1551,2110)
    close(1490,2123,1490,2123)
    close(1490,2137,1490,2142)
    close(1490,2155,1490,2158)
    close(1491,2158,1497,2158)
    # 夹巷南端的小屋见 _spring_shore_129。

    # 样010-2、010-3、011-3和015-2在五间南山下均有西小方中一点。
    # 参同治样1299的井签辨物。小院用011-3的短界，东小框仍不作第二井。
    close(1525,2152,1525,2155)
    close(1525,2158,1525,2160)
    close(1526,2160,1531,2160)
    close(1531,2153,1531,2159)
    # 南排背后的夹院。东界顺井边直抵浅房东山，不截井口和五间房西巷。
    # 两图在西一间的东隔上各有两道横划。以旧路三格为过口，框高、压顶推定。
    close(1525,2161,1525,2175)
    close(1494,2159,1494,2160)
    close(1494,2166,1494,2175)
    for z in (2161,2165):
        b.set(1494,69,z,EDGE)
        b.fill(1494,70,z,1494,72,z,"stripped_spruce_log")
    b.fill(1494,72,2161,1494,72,2165,"dark_oak_log[axis=z]")
    b.fill(1494,73,2161,1494,73,2165,TILE)
    b.fill(1494,74,2161,1494,74,2165,"deepslate_tile_slab")
    # 西端临水三间东山外的短回墙。北头不封宫门前往东巷的路。
    close(1485,2170,1485,2175)
    # 抵前檐仅续墙身，保留台明、檩头、西角撑头及滴水。
    for x in (1485,1494,1525):
        b.fill(x,70,2176,x,72 if x==1485 else 73,2176,"white_terracotta")
    # 浅房前原横路分在两院，收在墙脚。贴西首散水回到径口。
    b.fill(1488,68,2167,1489,68,2174,PATH)
    b.fill(1484,68,2168,1487,68,2169,PATH)
    b.fill(1484,68,2170,1484,68,2174,PATH)
    b.fill(1496,68,2165,1497,68,2173,PATH)
    b.fill(1518,68,2174,1523,68,2174,PATH)
    b.fill(1522,68,2165,1523,68,2173,PATH)
    b.fill(1526,68,2153,1530,68,2159,PATH)
    b.fill(1525,68,2156,1525,68,2157,EDGE)
    for z in (2155,2158):
        b.fill(1525,69,z,1525,72,z,"stripped_spruce_log")
    b.fill(1525,72,2155,1525,72,2158,"dark_oak_log[axis=z]")
    b.fill(1525,73,2156,1525,73,2157,TILE)
    b.fill(1525,74,2156,1525,74,2157,"deepslate_tile_slab")
    # 圈石取三格见方，半格出地。井心以暗色实底齐平地坪，不设落坑。
    b.fill(1527,68,2154,1529,68,2156,EDGE)
    for x in (1527,1529):
        b.fill(x,69,2154,x,69,2156,"smooth_stone_slab")
    for z in (2154,2156):
        b.set(1528,69,z,"smooth_stone_slab")
    b.set(1528,68,2155,"polished_blackstone")
    # 西巷所见两道弧口顺南北叠置，南端系宫门外排房东山，非向东直通内院的门。
    # 两排房之间先随现巷宽收窄，借两山夹出三格通口。巷南折向小附屋的缺口从简。
    b.fill(1487,68,2136,1489,68,2147,PATH)
    for z in (2137,2141,2145):
        b.fill(1487,74,z,1489,74,z,"dark_oak_log[axis=x]")
        for x in (1487,1489):
            b.fill(x,69,z,x,72,z,"stripped_spruce_log")
            b.set(x,73,z,BEAM)
        b.set(1488,73,z,"spruce_fence")
    for z in range(2136,2147):
        k=min(z-2136,2146-z)
        y=75+k//2
        b.fill(1487,y-1,z,1489,y-1,z,TILE)
        b.fill(1487,y,z,1489,y,z,TILE if k%2 else "deepslate_tile_slab")
        if k>=4:
            b.fill(1487,75,z,1489,75,z,"stripped_spruce_log[axis=x]")
    for x in (1487,1489):
        b.fill(x,74,2137,x,74,2145,"dark_oak_log[axis=z]")
    b.set(1488,74,2143,"dark_oak_log[axis=x]")
    b.set(1488,73,2143,"lantern[hanging=true]")
    b.fill(1490,68,2153,1496,68,2154,PATH)
    b.fill(1490,73,2153,1497,73,2157,"stripped_spruce_log[axis=z]")
    b.fill(1490,69,2155,1490,72,2155,"stripped_spruce_log")
    b.fill(1497,69,2153,1497,72,2157,"white_terracotta")
    for z in range(2153,2159):
        y=74+min(z-2153,2158-z)//2
        b.fill(1490,y,z,1497,y,z,TILE if z in (2154,2157) else "deepslate_tile_slab")
        if y==75:b.fill(1490,74,z,1497,74,z,TILE)


def _tiandi_side_hall(b,cols,centre):
    """东西顺山殿共用柱深，槛窗退到前后内檐，内部分间各依本院。"""
    left,right=cols[0],cols[-1]
    # 十尺一间，殿身十四尺，出廊合计二十二尺。以两檐为界，廊柱不贴窗。
    b.fill(left,69,2067,right,69,2081,EDGE)
    b.fill(left+1,69,2068,right-1,69,2080,PATH)
    b.fill(left+1,69,2070,right-1,69,2077,WOOD)
    for z in (2067,2069,2078,2081):
        b.fill(left,76,z,right,76,z,"dark_oak_log[axis=x]")
        b.fill(left+1,75,z,right-1,75,z,BEAM)
        for u in cols:
            b.set(u,70,z,EDGE)
            b.fill(u,71,z,u,75,z,POST)
    for x in cols:
        b.fill(x,76,2067,x,76,2081,"stripped_spruce_log[axis=z]")
        if x in (left,right):
            b.fill(x,70,2070,x,70,2077,STONE)
            b.fill(x,71,2070,x,75,2077,"white_terracotta")
        else:
            _tiandi_panel(b,x,2074,-4,3,"screen",70)
            b.set(x,74,2080,"chain")
            b.set(x,73,2080,"lantern[hanging=true]")
            b.set(x,75,2080,BEAM)
    _east_roll(b,cols,2067,2081,76)
    _six_service_face(b,cols,2069,-1,(),True)
    _six_service_face(b,cols,2078,1,(1,),False)
    b.fill(centre-2,69,2082,centre+2,69,2082,"stone_brick_stairs[facing=north]")


def _tiandi_east_strip(b):
    """东顺山前院东沿。样010-2、005-34及011-3横划位置相近，夹道两侧不全敞。"""
    # 东墙连续，西墙贴院，北口外的横向廊步仍接顺山殿。沿用本段檐柱。
    for x,last in ((1483,2105),(1487,2112)):
        b.fill(x,69,2089,x,70,last,STONE)
        b.fill(x,71,2089,x,73,last,"white_terracotta")
        b.fill(x,74,2089,x,74,last,"dark_oak_log[axis=z]")
    # 两道短横线据图作收口。门扇是否常开未详，中间只留一人通行。
    for z,d in ((2089,1),(2106,-1)):
        b.set(1485,73,z,"spruce_fence")
        b.set(1485,69,z,"stripped_dark_oak_log[axis=x]")
        for x in (1484,1486):
            face="east" if x==1484 else "west"
            b.fill(x,70,z+d,x,72,z+d,"spruce_trapdoor[open=true,facing="+face+"]")
    for z in (2095,2100):
        b.set(1485,73,z,"lantern[hanging=true]")
    for x in (1483,1487):b.fill(x,69,2114,x,69,2116,"smooth_stone_slab")
    b.fill(1473,68,2114,1483,68,2116,PATH)
    b.fill(1487,68,2113,1488,68,2116,PATH)


def _tiandi_east_yard(b):
    """顺山殿前后各廊四尺，南倒座三间按同图西院折估。东院不套用杏树院人名。"""
    cols=(1463,1469,1476,1482)
    _tiandi_side_hall(b,cols,1472)
    # 西间案，东间矮榻。院内两屋隔院对开，进门不穿堂。
    _tiandi_pad(b,1479,2070,2,"green",70)
    _tiandi_desk(b,1466,70,2075,apron=True)
    b.fill(1470,70,2070,1474,70,2070,WOOD)
    b.fill(1470,71,2070,1474,71,2070,"dark_oak_slab")
    b.fill(1471,68,2083,1473,68,2102,PATH)
    # 顺甬道在柱间落踏步。过东院出廊仍循既有夹道，不掏廊柱。
    for a in (1458,1462,1483,1487):
        b.fill(a,69,2086,a,69,2088,"smooth_stone_slab")
    # 样010-2北檐踏跺偏西，010-3及011-3西间有分扇短线。倒座不由明间入。
    b.fill(1465,68,2099,1471,68,2101,PATH)
    b.fill(1465,68,2101,1467,68,2102,PATH)
    _six_service_row(b,cols,2104,2112,0,(0,),(),((1466,-1,2),))
    # 背后西间贴东配殿北小屋，连墙处不套用敞院的后窗。
    b.fill(1464,71,2112,1468,74,2112,"white_terracotta")
    _tiandi_pad(b,1466,2111,2,"gray",70,-1)
    b.fill(1477,70,2111,1481,70,2111,WOOD)
    b.fill(1477,71,2111,1481,71,2111,"spruce_slab")
    _tiandi_desk(b,1479,70,2106,apron=True)
    _tiandi_panel(b,1469,2108,-3,3,"screen",70)
    _tiandi_panel(b,1476,2108,-3,3,"screen",70)
    # 两道隔扇压住了排房原设的悬灯。改挂到梁侧，保持隔扇中口净高。
    b.fill(1463,75,2108,1482,75,2108,"dark_oak_log[axis=x]")
    for a in (1467,1478):
        b.set(a,74,2108,"lantern[hanging=true]")
    _tiandi_east_strip(b)


def _tiandi_entry(b,x):
    """样010-3、011-3。保留顺山房、院内厢房各自的廊，西端背后另有北向一排。"""
    spans=(0,6,13,19)
    # 宫门两侧顺山房。西端转角旧房改值房，按表一三间各八尺，东端不强作对称。
    for a in (1406,1447):
        _tiandi_gate_house(b,a,2146,"s",spans,duty="gate",high_post=a==1406)
    _tiandi_gate_house(b,1390,2146,"s",(0,5,10,15),duty="gate",high_post=True)
    _tiandi_gate_house(b,1467,2146,"s",(0,5,12,18),duty="outer")
    # 西小院南面的倒座与外排背靠背，另有窄屋贴西配殿背墙。
    _tiandi_gate_house(b,1403,2145,"n",(0,6,12,18),porch=0)
    _tiandi_gate_house(b,1403,2119,"w",(0,5,11,16),room=6,porch=0)
    b.fill(1387,68,2119,1389,68,2133,PATH)
    b.fill(1388,68,2126,1395,68,2128,PATH)
    b.fill(1387,68,2133,1397,68,2135,PATH)
    # 东侧窄条地上两排南北相接，两间一组。北段从东巷入，南段回向小院。
    _tiandi_gate_house(b,1478,2129,"e",(0,5,10),room=8,porch=0,doors=(0,1))
    _tiandi_gate_house(b,1486,2130,"w",(0,6,11),room=8,porch=0)
    b.fill(1473,68,2116,1475,68,2140,PATH)
    b.fill(1475,68,2137,1477,68,2139,PATH)
    # 两配殿朝院中相向。台明在明间设踏跺，次间背后不通两旁杂院。
    _tiandi_gate_house(b,1404,2138,"e",spans,wing=True)
    _tiandi_gate_house(b,1468,2119,"w",spans,wing=True)
    b.fill(1417,68,2127,1455,68,2129,PATH)
    _tiandi_gate_turns(b,x)
    _tiandi_front_gate(b,x)
    _tiandi_north_turns(b,x)
    _tiandi_east_ends(b)


def _tiandi_gable_rooms(b):
    """样010-2、010-3及011-3。两山小间朝南，前留短檐步，与顺山殿后排各自出入。"""
    for l,r in ((1408,1414),(1458,1465)):
        mid=(l+r)//2
        # 取两侧小房的实线山墙及南面短槛，北向没有穿院口。
        b.fill(l,69,2058,r,69,2067,EDGE)
        b.fill(l+1,69,2059,r-1,69,2063,PATH)
        for x in (l,r):
            b.fill(x,70,2058,x,70,2063,STONE)
            b.fill(x,71,2058,x,74,2063,"white_terracotta")
            b.fill(x,75,2058,x,75,2067,"stripped_spruce_log[axis=z]")
        b.fill(l,70,2058,r,70,2058,STONE)
        b.fill(l,71,2058,r,74,2058,"white_terracotta")
        for j in (2058,2064,2067):
            b.fill(l,75,j,r,75,j,"dark_oak_log[axis=x]")
            for x in (l,r):
                b.set(x,70,j,EDGE)
                b.fill(x,71,j,x,74,j,"stripped_spruce_log")
        _six_service_face(b,(l,r),2064,1,(0,),False)
        b.fill(l,75,2061,r,75,2061,"dark_oak_log[axis=x]")
        b.set(mid,74,2061,"lantern[hanging=true]")
        _east_roll(b,(l,r),2058,2064,75)
        # 低檐接到夹道。穿堂殿本体随后落柱，靠殿的屋角让给原台明。
        b.fill(l,76,2066,r,76,2068,TILE)
        b.fill(l,75,2068,r,75,2068,"stripped_spruce_log[axis=x]")
        a=1410 if mid<1436 else 1459
        b.fill(a,69,2068,a+3,69,2069,PATH)
        b.fill(a,75,2069,a+3,75,2069,"dark_oak_log[axis=x]")
        b.fill(a,76,2069,a+3,76,2069,"deepslate_tile_slab")


def _tiandi_east_turn(b):
    """泉石自娱前殿东转角房。010-2五间尺寸参照，010-3与011-3取折向及门位。"""
    # 东院外边旧纵廊保留两端。北段西下入院，东转角房北墙没有直穿的门。
    b.fill(1483,70,2056,1487,76,2067,"air")
    b.fill(1459,68,2055,1480,68,2057,PATH)
    b.fill(1472,68,2058,1474,68,2060,PATH)
    b.fill(1479,68,2050,1483,68,2052,PATH)
    b.fill(1479,68,2053,1480,68,2054,PATH)
    b.fill(1478,68,2057,1480,68,2059,PATH)
    b.fill(1483,69,2050,1483,69,2052,"stone_brick_stairs[facing=east]")
    # 以顺山三间的柱距套量咸丰样。横排北向，贴南墙不通寝处，东端接外夹道。
    cols=(1465,1470,1476,1481,1488)
    _six_service_row(b,cols,2061,2067,0,(1,),(),((1473,-1,1),))
    b.fill(1465,70,2067,1488,74,2067,"white_terracotta")
    for x in (*cols,1469,1482):
        b.set(x,70,2067,EDGE)
        b.fill(x,71,2067,x,74,2067,"stripped_spruce_log")
    b.fill(1465,75,2067,1488,75,2067,"dark_oak_log[axis=x]")
    b.fill(1465,76,2067,1488,76,2067,TILE)
    for x in cols[1:-1]:
        _tiandi_fold(b,x,2064,-2,2,(-1,1),70)
    b.fill(1465,75,2064,1488,75,2064,"dark_oak_log[axis=x]")
    for x in (1467,1473,1484):
        b.set(x,74,2064,"lantern[hanging=true]")
    _six_service_face(b,(1482,1488),2067,1,(0,),False)
    # 东端向北折一间，门朝西。北墙、东山实砌。分间通口宽度依行走净空取整。
    b.fill(1481,69,2056,1488,69,2060,EDGE)
    b.fill(1482,69,2057,1487,69,2060,PATH)
    b.fill(1481,70,2056,1488,70,2056,STONE)
    b.fill(1481,71,2056,1488,74,2056,"white_terracotta")
    b.fill(1481,75,2056,1488,75,2056,"dark_oak_log[axis=x]")
    b.fill(1488,70,2057,1488,70,2060,STONE)
    b.fill(1488,71,2057,1488,74,2060,"white_terracotta")
    for x in (1481,1488):
        b.set(x,70,2056,EDGE)
        b.fill(x,71,2056,x,74,2056,"stripped_spruce_log")
        b.fill(x,75,2056,x,75,2060,"stripped_spruce_log[axis=z]")
    _tiandi_fold(b,1481,2058,-2,3,(-1,1),70)
    b.fill(1480,69,2057,1480,69,2059,"stone_brick_stairs[facing=east]")
    b.fill(1481,69,2057,1481,69,2059,"stripped_spruce_log[axis=z]")
    b.fill(1482,70,2060,1482,72,2060,"spruce_trapdoor[open=true,facing=north]")
    _tiandi_fold(b,1484,2061,-3,4,(-1,1),70,along=True)
    b.fill(1481,75,2058,1488,75,2058,"dark_oak_log[axis=x]")
    b.set(1484,74,2058,"lantern[hanging=true]")
    # 折部脊向南北。交角两坡取高处，撤掉折入室内的檐头与滴水。
    b.fill(1482,74,2059,1487,77,2060,"air")
    for x in range(1480,1490):
        i=min(x-1480,1489-x)
        k=(0,1,2,3,4)[i]
        y=76+k//2
        end=2064 if x==1489 else (2058,2061,2062,2063,2064)[i]
        if i>=2:
            b.fill(x,75,2056,x,75,2061,"stripped_spruce_log[axis=z]")
        b.fill(x,y-1,2056,x,y-1,end,TILE if i else "stripped_spruce_log[axis=z]")
        b.fill(x,y,2056,x,y,end,TILE if k%2 else "deepslate_tile_slab")
        b.set(x,y-1,2056,"dark_oak_log[axis=x]")
        b.set(x,y,2056,"polished_deepslate" if k%2 else "polished_deepslate_slab")
        if y==78:b.set(x,76,2056,"white_terracotta")


def _tiandi_flank_cells_160(b,x,z):
    """五间两山与纵廊之间。样010-2、010-3及015-2均有横分，后案的淨房签不作火前用途。"""
    for side in (-1,1):
        # 从山墙向外量。17 为台边，22 仍在纵廊内侧。原横廊 z 及前廊踏步贯通。
        a,c=x+17*side,x+22*side
        i,j=x+18*side,x+21*side
        beam="dark_oak_log[axis=x]"
        tie="dark_oak_log[axis=z]"
        cap="deepslate_tile_slab"
        # 北格借用原南口两柱及檐枋，外沿收在廊柱内，不借穿主殿山墙开门。
        b.fill(i,69,z-5,c,69,z-2,STONE)
        b.fill(i,69,z-4,j,69,z-2,WOOD)
        b.fill(i,70,z-5,j,70,z-5,STONE)
        b.fill(i,71,z-5,j,73,z-5,"white_terracotta")
        b.fill(c,70,z-4,c,70,z-2,STONE)
        b.fill(c,71,z-4,c,73,z-2,"white_terracotta")
        b.fill(a,71,z-4,a,73,z-2,"white_terracotta")
        for u in (a,c):
            if u==c:
                b.set(u,70,z-5,EDGE)
            b.fill(u,71,z-5,u,73,z-5,POST)
            b.fill(u,74,z-5,u,74,z-2,tie)
        b.fill(a,74,z-5,c,74,z-5,beam)
        b.fill(i,74,z-3,j,74,z-3,beam)
        # 北格南边一短口。两边槛上透光，正中两列平入。中缝留作原东西横廊。
        # 廊柱分格由西起算，东侧末柱在 j，比西侧末柱内收一格。保留原柱与斗头。
        if side>0:
            b.set(c,70,z-1,STONE)
            b.fill(c,71,z-1,c,73,z-1,"white_terracotta")
        for u in ((i,j) if side<0 else (i,)):
            b.set(u,70,z-1,BEAM)
            b.fill(u,71,z-1,u,72,z-1,"white_stained_glass")
        end=j if side<0 else j-side
        b.fill(i,73,z-1,end,73,z-1,beam)
        # 南格较浅，外侧退一格让开纵廊，向前檐留两列。只做框隔，不断为第二间淨房。
        b.fill(i,69,z+2,x+20*side,69,z+4,STONE)
        b.fill(i,70,z+1,i,73,z+1,BEAM)
        if side<0:
            b.fill(j,70,z+1,j,73,z+1,BEAM)
        b.fill(i,73,z+1,end,73,z+1,beam)
        for u in (a,j):
            b.fill(u,71,z+2,u,73,z+3,"white_terracotta")
            b.fill(u,74,z+2,u,74,z+4,tie)
        b.fill(j,70,z+2,j,70,z+3,STONE)
        b.fill(i,70,z+4,i,73,z+4,BEAM)
        b.fill(j,70,z+4,j,73,z+4,BEAM)
        b.fill(a,71,z+4,a,73,z+4,POST)
        b.fill(a,74,z+4,j-side,74,z+4,beam)
        b.fill(i,73,z+4,j,73,z+4,beam)
        # 两坡从原廊脊收向北檐及南侧转角，坡度与瓦色随本处已建廊。
        b.fill(a,75,z-6,c,75,z-6,cap)
        b.fill(a,75,z-5,c,75,z-2,TILE)
        b.fill(a,76,z-3,c,76,z-1,cap)
        b.fill(a,75,z+2,j,75,z+4,TILE)
        b.fill(a,76,z+1,j,76,z+2,cap)


def _tiandi(b):
    """天地一家春。图 011-3 接续 010-3，开间与院落边界取二册表一和 75 页题图。"""
    x=1436
    # 宫门、正殿、七间穿堂殿、十五间后罩同轴，门内需绕过板墙。
    b.land(1385,2026,1481,2158)
    b.fill(x-2,68,2028,x+2,68,2175,PATH)
    for z in (2047,2089):
        b.fill(x-(25 if z==2089 else 49),68,z-1,x+49,68,z+1,PATH)
    for s in (-1,1):
        a=x+49*s
        gallery(b,a,69,2048,a,2118,width=3)
        if s<0:
            gallery(b,x+23*s,69,2055,a,2055,width=3)
        # 两院倒座均收两山，横廊在山外截止，避免柱列和廊顶插进屋内。
        gallery(b,x+17*s,69,2108,x+26*s,2108,width=3)
        gallery(b,x+(47 if s>0 else -46),69,2108,a,2108,width=3)
        gallery(b,x+24*s,69,2070,x+24*s,2108,width=3)
        if s>0:
            _tiandi_east_yard(b)
        else:
            _tiandi_apricot(b)
    _tiandi_east_turn(b)
    _tiandi_gable_rooms(b)
    _tiandi_entry(b,x)
    # 五间正殿后廊局部封入。七间后殿正中留畅，东西房组另自南檐入室。
    for z,r,d,axes in ((2108,16,8,(-16,-10,-4,4,10,16)),
                       (2070,22,7,(-22,-16,-10,-3,3,10,16,22))):
        hall(b,x,69,z,2*r+1,2*d+1,bays=len(axes)-1,style="palace",roof="juan",
             base=2,h=9,overhang=2,interior=False)
        for s in (-1,1):
            # 内槛正反两面按同一轴线，去掉旧堂通用的后槛，防止重墙。
            if d==7:
                b.fill(x-r+1,71,z+d-2,x+r-1,76,z+d-1,"air")
            doors=(-13,0,13) if d==7 and s>0 else (0,)
            _measured_front(b,x,71,z+d*s,axes,9,z+(d-(3 if s>0 else 2))*s,doors)
        if z==2108:
            _tiandi_front_rooms(b,x,z)
            _tiandi_flank_cells_160(b,x,z)
            _tablet(b,x,77,z+d,"天地一家春")
        else:
            _tiandi_cross_hall(b,x,z)
            _tiandi_cross_rear(b,x,z)
    # 泉石自娱十五间。样010-3与011-3两图分扇在南面五处。北向收为窗，正中门通后墙。
    axes=(-46,-40,-34,-28,-21,-16,-10,-3,3,10,16,21,28,34,40,46)
    hall(b,x,69,2034,93,13,bays=15,style="study",roof="juan",base=1,h=7,
         overhang=1,interior=False)
    for s in (-1,1):
        _measured_front(b,x,70,2034+6*s,axes,7,2034+(3 if s>0 else -4),doors=(-37,-25,0,24,37) if s>0 else (0,))
    _quanshi_rooms(b,x,2034)
    _quanshi_lights(b)
    _quanshi_north(b)
    _tiandi174(b,x)
    _tablet(b,x,75,2040,"泉石自娛")
    # 旧示意树在新辨西门甬道中，移到道南。
    _tree(b,412.75,812.5,640,"cherry",7)
    _rock(b,416,811.5,3,640)
    _tree(b,431,811,641,"oak",8)
    # 东北桥头原有通路不动，北院沿后罩房东端折入。
    b.fill(1483,68,2040,1486,68,2048,PATH)


def _six_yard_side(b):
    """样010-3、011-3东列头排东接的两间，北侧另有小格朝甬路。保留杏树院西廊中线。"""
    # 借值房山墙，廊西柱兼作东山边线。夹廊已有一格宽的正行，山墙不外移。
    wood="stripped_spruce_log"
    b.fill(1379,69,2104,1386,69,2111,EDGE)
    b.fill(1379,69,2105,1385,69,2110,PATH)
    b.fill(1386,70,2104,1386,73,2111,"white_terracotta")
    b.set(1378,70,2110,STONE)
    b.fill(1378,71,2110,1378,74,2110,"white_terracotta")
    for z in (2104,2111):
        b.fill(1379,70,z,1385,73,z,"white_terracotta")
        b.fill(1379,74,z,1386,74,z,"dark_oak_log[axis=x]")
    for x in (1382,1386):
        for z in (2104,2111):
            b.set(x,70,z,EDGE)
            b.fill(x,71,z,x,73,z,wood)
    # 北侧小格的启口朝北，与两间的南面口分开。只拟门框，不定差使。
    for x in (1379,1383):
        b.fill(x,69,2099,x,73,2103,"white_terracotta")
        b.fill(x,69,2099,x,69,2103,STONE)
        b.fill(x,69,2099,x,73,2099,wood)
    b.fill(1379,73,2099,1383,73,2103,BEAM)
    b.fill(1379,74,2099,1383,74,2103,"deepslate_tile_slab")
    b.fill(1379,74,2101,1383,74,2102,TILE)
    b.fill(1380,72,2099,1382,72,2099,"spruce_fence")
    b.fill(1380,68,2098,1382,68,2103,PATH)
    b.fill(1380,68,2099,1382,68,2099,EDGE)
    b.set(1381,72,2101,"lantern[hanging=true]")
    # 北屋前的甬道绕到夹廊外。西侧照旧通到两院门，东侧借廊从两间屋旁绕行。
    b.fill(1377,68,2096,1385,68,2098,PATH)
    b.fill(1376,68,2097,1378,68,2100,PATH)
    for z in (2097,2115):
        b.fill(1385,69,z-1,1385,69,z+1,"smooth_stone_slab")
    # 东间门、西间窗。两小屋与原屋檐高不同，短卷的西山止于原山面。
    b.fill(1379,70,2111,1381,70,2111,STONE)
    b.fill(1379,71,2111,1381,71,2111,wood+"[axis=x]")
    b.fill(1379,72,2111,1381,73,2111,PAPER)
    b.fill(1380,72,2111,1380,73,2111,"spruce_fence")
    for x in (1383,1385):
        b.fill(x,70,2111,x,73,2111,wood)
    b.fill(1384,70,2111,1384,72,2111,"air")
    b.set(1384,73,2111,"spruce_fence")
    b.set(1384,69,2111,wood+"[axis=x]")
    b.set(1384,69,2112,"stone_brick_stairs[facing=north]")
    b.fill(1382,74,2105,1382,74,2110,wood+"[axis=z]")
    b.set(1382,73,2108,"lantern[hanging=true]")
    # 单层瓦檐止在西廊滴水前。留出两面已有枋头及东西通行的廊心。
    for z in range(2103,2113):
        level=min(z-2103,2112-z)
        y=75+level//2
        b.fill(1379,y-1,z,1385,y-1,z,TILE if level>=2 else wood+"[axis=x]")
        b.fill(1379,y,z,1385,y,z,TILE if level%2 else "deepslate_tile_slab")
        b.set(1386,74,z,wood+"[axis=z]")
        if level>=2:
            b.fill(1385,75,z,1385,y-1,z,wood+"[axis=z]")
    b.fill(1383,68,2112,1385,68,2116,PATH)
    b.fill(1378,68,2114,1385,68,2116,PATH)


def _six_tea_south(b):
    """样010-3与011-3。茶房对面北向一、三、三间。门阶据后图，南侧浅房入两处小院。"""
    # 两处并山，西一间南墙提一格。东组三间的西口窄，另见明间正阶。
    _six_service_row(b,(1351,1358),2177,2185,0,(0,),(),((1354,-1,1),))
    _six_service_row(b,(1359,1365,1372,1378),2177,2186,0,(1,),(1,),
                     ((1368,-1,2),(1368,1,1)))
    _six_service_row(b,(1379,1385,1392,1398),2177,2186,0,(0,1),(),
                     ((1381,-1,1),(1388,-1,2)))
    # 北檐西偏的小阶只对一扇。明间与小门之间仍留实柱、槛墙及一小段窗。
    wood="stripped_spruce_log"
    b.fill(1380,70,2177,1384,74,2178,"air")
    for x in (1380,1382):
        b.fill(x,70,2177,x,74,2177,wood)
    b.fill(1380,74,2177,1384,74,2177,"dark_oak_log[axis=x]")
    b.set(1381,69,2177,wood+"[axis=x]")
    b.set(1382,69,2177,EDGE)
    b.set(1383,69,2177,EDGE)
    b.fill(1380,70,2178,1380,73,2178,"spruce_trapdoor[open=true,facing=east]")
    b.fill(1383,70,2177,1384,70,2177,STONE)
    b.fill(1383,71,2177,1384,71,2177,wood+"[axis=x]")
    b.fill(1383,72,2177,1384,73,2177,PAPER)
    # 一间房无内柱，灯由两山移至枋下。靠后墙不凭邻屋添设家具。
    for x in (1351,1358):
        b.set(x,74,2181,"white_terracotta")
    b.fill(1351,75,2181,1358,75,2181,"dark_oak_log[axis=x]")
    b.set(1355,74,2181,"lantern[hanging=true]")
    # 中组三间后沿明间小框作通口，另两间从实留短窗。后排三间的西、东两端各临一院。
    for x in (1362,1375):
        b.fill(x-2,70,2186,x+2,70,2186,STONE)
        b.fill(x-2,71,2186,x+2,74,2186,"white_terracotta")
        b.fill(x-1,72,2186,x+1,73,2186,PAPER)
        b.fill(x,72,2186,x,73,2186,wood)
    _six_service_row(b,(1351,1358,1364,1370),2191,2197,0,(0,2),(),())
    for x in (1354,1367):
        b.fill(x-1,69,2190,x+1,69,2190,"smooth_stone_slab")
    for z in range(2192,2197):
        b.fill(1358,70,z,1358,74,z,"white_terracotta")
    # 南面墙线在浅房东端折出，至东端另转北。两格短房只取开口所在的北面。
    for x,z,X,Z in ((1351,2186,1351,2190),(1358,2186,1358,2190),
                    (1371,2192,1371,2193),(1372,2193,1372,2194),(1373,2194,1398,2194),
                    (1379,2187,1379,2193),(1398,2187,1398,2193)):
        wall(b,x,69,z,X,Z)
    for x in (1351,1379):
        # 西外墙有短断线。东面从隔墙留过口，净宽和门扇推定。
        b.fill(x,69,2188,x,71,2189,"air")
        b.fill(x,72,2187,x,72,2190,"dark_oak_log[axis=z]")
        b.fill(x,68,2188,x,68,2189,EDGE)
        for z in (2187,2190):
            b.fill(x,69,z,x,71,z,wood)
    b.fill(1380,68,2191,1388,68,2193,PATH)
    for x in (1379,1384,1389):
        b.fill(x,69,2191,x,72,2193,"white_terracotta")
        b.fill(x,69,2191,x,72,2191,wood)
    b.fill(1379,72,2191,1389,72,2193,"dark_oak_log[axis=x]")
    b.fill(1379,73,2190,1389,73,2193,"deepslate_tile_slab")
    b.fill(1379,73,2192,1389,73,2193,TILE)
    # 夹巷通行铺面，门前留空。不动茶房原挑檐、各院北端或南岸地形。
    b.fill(1351,68,2175,1398,68,2175,EDGE)
    b.fill(1353,68,2173,1389,68,2174,PATH)
    for x in (1354,1368,1381,1388):
        b.fill(x-1,68,2171,x+1,68,2176,PATH)
    b.fill(1352,68,2187,1357,68,2190,PATH)
    b.fill(1359,68,2187,1378,68,2190,PATH)
    b.fill(1380,68,2188,1397,68,2189,PATH)
    b.fill(1381,68,2190,1387,68,2190,PATH)


def _spring_shore_129(b):
    """样011-3、015-2。井东两小格朝夹巷收头，门南云步与临岸叠石不相连。"""
    # 两排南山之间。北口及小屋单坡顶推拟，南面无通往水边的门。
    b.fill(1538,68,2152,1542,68,2155,EDGE)
    for x in (1537,1540,1543):
        b.fill(x,69,2153,x,69,2156,STONE)
        b.fill(x,70,2153,x,72,2156,"white_terracotta")
        b.fill(x,73,2153,x,73,2156,"dark_oak_log[axis=z]")
    b.fill(1538,69,2156,1542,69,2156,STONE)
    b.fill(1538,70,2156,1542,72,2156,"white_terracotta")
    for x in (1538,1540,1542):
        b.set(x,69,2152,EDGE)
        b.fill(x,70,2152,x,72,2152,"stripped_spruce_log")
    for x in (1539,1541):
        b.fill(x,69,2152,x,71,2152,"air")
        b.set(x,72,2152,"spruce_trapdoor[facing=north,open=true,half=top]")
    b.fill(1538,73,2152,1542,73,2152,"dark_oak_log[axis=x]")
    b.fill(1538,73,2153,1542,73,2156,"spruce_planks")
    b.fill(1537,73,2157,1543,73,2157,"dark_oak_log[axis=x]")
    for z in range(2152,2158):
        b.fill(1538 if z==2152 else 1537,74,z,1542 if z==2152 else 1543,74,z,
               TILE if z<=2155 else "deepslate_tile_slab")
    b.fill(1539,75,2152,1541,75,2152,TILE)
    b.fill(1537,75,2153,1543,75,2153,TILE)
    b.fill(1537,75,2154,1543,75,2154,"deepslate_tile_slab")
    b.fill(1537,74,2156,1543,74,2156,"deepslate_tile_stairs[facing=north]")

    # 图39、样010-3见两翼南北起伏，样011-3东侧收为一圈。地势沿旧土胎，
    # 数字仅为石峰剪影高度，半石和少量覆石以错开崖面，不作实测高度。
    rock=("stone","andesite","tuff","stone","andesite","mossy_cobblestone","stone")
    def crag(x,z,rows):
        for j,row in enumerate(rows):
            for i,c in enumerate(row):
                if c==".":continue
                u,v=x+i,z+j
                t=68+int(c)
                for h in range(69,t+1):
                    b.set(u,h,v,rock[(u//2+2*v+h//2)%len(rock)])
                if (u+3*v)%5 in (1,3) and t>=70:
                    b.set(u,t+1,v,"andesite_slab" if u%3 else "stone_slab")
    crag(1419,2166,("..11...","112321.","1234531",".12432.","..112.."))
    crag(1419,2174,("...12..","..1331.",".122441","132.351","232.232","243..22",
                    "3543.32","3543242",".223431",".11231.","...11.."))
    crag(1445,2166,("..121..",".13222.","1245331","123532.",".1212..","..11..."))
    crag(1446,2173,("..112....",".123221..","12243321.","234532331","24552.442",
                    "1342..232","1222...32","1322..342","223213452",".23435532",
                    "..122221.","....11..."))
    # 正中沿原有五格石路，补云步两边的散石与南端缺的一道铺面。留出横穿甬路。
    b.fill(1435,68,2198,1437,68,2198,"andesite_slab")
    b.fill(1435,68,2199,1437,68,2200,"smooth_stone_slab")
    for side,spurs in (
        (-1,((2166,"211"),(2174,"12111"),(2180,"2321"),(2190,"11"),(2194,"23211"))),
        (1,((2167,"1121"),(2175,"32"),(2179,"122312"),(2189,"21"),(2193,"11231"))),
    ):
        u=1436+side*3
        for z in range(2165,2199):
            if z not in (2171,2172,2173,2186,2187,2188):
                b.set(u,68,z,rock[(z+side)%7])
        for start,profile in spurs:
            for k,c in enumerate(profile):
                z=start+k
                if c=="1":
                    b.set(u,69,z,"andesite_slab")
                else:
                    b.set(u,69,z,rock[(z+side)%7])
                    b.set(u+side,68,z,"andesite")
                    b.set(u+side,69,z,"stone_slab")
                    if c=="3":
                        b.set(u,70,z,"stone_slab")
                        b.set(u-side,69,z,"andesite_slab")
    # 临岸三间外，由西山向南回折，浅房后与东南坡脚留出断续，不合成院墙。
    crag(1465,2176,("12","21","32","12",".1","12","23","12","21",".1","12","23","21","12","22"))
    crag(1465,2191,("1232121121..121.12211",))
    crag(1489,2187,("..121.221...1121...221","1212...12221..221.12..",".....12.....12........"))
    crag(1511,2187,("....12....","1122..112.","..1......."))
    crag(1529,2174,("...12321","11231...","231....."))
    crag(1535,2169,("....1122","...21...","..132...",".12.....","21......"))
    crag(1537,2162,(".....12321","....12....","..123..12.",".121..12..",".....11..."))

    # 沿两桥内侧干岸。样011-3校道路所绕的土山、房排和叠石，故宫书00003518
    # 甬路签仅参走向。依现地67与68层折铺，四处换层，不推土山。
    # 低路只锁定本来的干地踏面，防止保护区在重算时把土面抬回68。
    b.fill(1487,68,2046,1488,68,2054,PATH)
    b.fill(1489,68,2053,1493,68,2054,PATH)
    b.fill(1439,68,2186,1462,68,2187,PATH)
    for x,z,X,Z in (
        (1497,2053,1507,2054),(1540,2097,1541,2100),(1542,2100,1550,2100),
        (1540,2101,1552,2101),(1552,2102,1553,2153),(1552,2154,1552,2154),
    ):
        b.fill(x,68,z,X,68,Z,PATH)
    for x,z,X,Z in (
        (1509,2053,1510,2056),(1511,2055,1517,2056),(1518,2056,1518,2063),(1517,2057,1517,2062),
        (1519,2062,1522,2063),(1522,2064,1523,2070),(1524,2070,1527,2071),(1523,2071,1523,2071),
        (1527,2072,1528,2078),(1529,2078,1532,2079),(1528,2079,1528,2079),(1533,2079,1533,2085),
        (1532,2080,1532,2085),(1534,2084,1536,2085),(1537,2085,1537,2091),(1536,2086,1536,2091),
        (1538,2090,1541,2091),(1542,2091,1542,2095),(1541,2092,1541,2095),(1540,2095,1540,2095),
        (1553,2155,1554,2157),(1552,2156,1552,2158),(1550,2157,1551,2165),(1553,2158,1553,2158),
        (1547,2165,1549,2166),(1550,2166,1550,2166),(1547,2167,1548,2170),(1543,2170,1546,2171),
        (1547,2171,1547,2171),(1543,2172,1544,2174),(1540,2174,1542,2175),(1543,2175,1543,2175),
        (1540,2176,1541,2179),(1535,2179,1539,2180),(1540,2180,1540,2180),(1535,2181,1536,2183),
        (1527,2183,1534,2184),(1535,2184,1535,2184),(1527,2185,1528,2186),(1521,2186,1526,2187),
        (1527,2187,1527,2187),(1521,2188,1522,2190),(1516,2190,1520,2191),(1521,2191,1521,2191),
        (1516,2192,1517,2193),(1466,2193,1485,2194),(1508,2193,1515,2194),(1516,2194,1516,2194),
        (1484,2195,1485,2197),(1502,2195,1509,2195),(1502,2196,1508,2196),(1486,2197,1503,2197),
        (1485,2198,1502,2198),
    ):
        b.land(x,z,X,Z,67)
        b.fill(x,67,z,X,67,Z,PATH)
        for i in range(x,X+1):
            for j in range(z,Z+1):
                if (i-2*j)%11 in (0,3):
                    b.set(i,67,j,"andesite")
    for x,z,face in ((1508,2053,"west"),(1508,2054,"west"),
                     (1540,2096,"south"),(1541,2096,"south"),
                     (1553,2154,"north"),(1552,2155,"north"),
                     (1465,2193,"west"),(1465,2194,"west")):
        b.set(x,68,z,"polished_andesite_stairs[facing="+face+"]")


def _six_east_return(b):
    """样010-3、011-3。东院前房借东山分内外，横甬路出北口折南，南口偏北于分院门。"""
    x=1378
    # 东山以东三格宽，路心离山四格。往南接小格门外的旧铺面，东边高廊另行。
    b.fill(1378,68,2065,1383,68,2067,PATH)
    b.fill(1381,68,2068,1383,68,2095,PATH)
    for z in (2065,2067):
        b.fill(1379,68,z,1380,68,z,EDGE)
    for a in (1381,1383):
        b.fill(a,68,2068 if a==1381 else 2065,a,68,2095,EDGE)
    b.fill(1381,68,2065,1382,68,2065,EDGE)
    # 南折向西，先接前房南阶，再向西南错开往值房北阶。两处旧踏跺不改。
    b.fill(1370,68,2096,1376,68,2098,PATH)
    b.fill(1370,68,2096,1377,68,2096,EDGE)
    b.fill(1371,68,2098,1377,68,2098,EDGE)
    b.fill(1371,68,2099,1377,68,2100,"grass_block")
    # 前后房廊端收至山柱。图80仅参照分界及两处口位，侧封、墙身及檐口推拟。
    for z in (2062,2087):
        b.fill(x,70,z,x,70,z+1,STONE)
        b.fill(x,71,z,x,74,z+1,"white_terracotta")
    for a,c in ((2069,2073),(2090,2094),(2100,2100)):
        for z in range(a,c+1):
            if z not in (2073,2090):
                b.set(x,69,z,STONE)
            b.fill(x,70,z,x,72,z,"white_terracotta")
            b.set(x,73,z,TILE)
            if z!=2100:
                b.set(x,74,z,"deepslate_tile_slab")
    # 两口均借墙开，北口借后房南檐角柱，南口挨值院小格。不加门楼或题额。
    for z in (2066,2097):
        for j in (z-2,z+2):
            if j!=2064:
                b.set(x,69,j,EDGE)
                b.fill(x,70,j,x,72,j,"stripped_spruce_log")
        b.fill(x,68,z-1,x,68,z+1,EDGE)
        a=z-1 if z==2066 else z-2
        b.fill(x,73,a,x,73,z+2,"dark_oak_log[axis=z]")
        b.fill(x,74,a,x,74,z+2,TILE)
        for i in (x-1,x+1):
            b.fill(i,74,z-1,i,74,z+1,"deepslate_tile_slab")
            for j in (z-1,z+1):
                b.set(i,73,j,"dark_oak_log[axis=x]")
    # 南邻头排东接两间，屋前向南的既有巷道与夹廊端头差一格。借旧铺地分半级。
    b.set(1387,69,2119,"smooth_stone_slab")


def _east_palace(b):
    _land(b,(403,796),(432,828))
    _east_six(b)
    _tiandi(b)
    _six_yard_side(b)
    _six_tea_south(b)
    _six_east_return(b)
    # 如意桥东北的临岸小房，样011-3三间、北向踏跺，南墙临岸。
    _tiandi_gate_house(b,1485,2188,"n",(0,7,13,18))
    b.fill(1467,69,2189,1485,69,2190,EDGE)
    b.fill(1486,69,2183,1487,69,2190,EDGE)
    b.fill(1488,69,2186,1488,69,2188,"smooth_stone_slab")
    # 同图东接一、二、三间浅屋。顶沿连续，朝北开门，与北面值房之间留巷。
    # 样011-3、015-2。西一间的东隔与值院南附屋相对，东三间的山墙对齐井西墙。
    _tiandi_gate_house(b,1525,2182,"n",(0,6,13,19,25,31,39),room=5,porch=0,doors=(1,4,5))
    b.fill(1464,68,2167,1477,68,2169,PATH)
    b.fill(1474,68,2169,1476,68,2174,PATH)
    b.fill(1474,68,2174,1518,68,2174,PATH)
    _walk(b,(438,800),(437,812),(436,813),(436,820),(433,821))
    _tiandi_duty_courts(b)
    _walk(b,(430,830),(424,831),(423,831),(423,837))
    # 据三图宫门南侧一带粗线作石路，止于水际，不伸到偏东的桥面。
    x,z=P(423,831)
    for k in range(2,29):
        for s in (-1,1):
            if (k+2*s)%7 in (0,1,3,5):
                b.set(x+2*s,68,z+k,"andesite")
        if k%3==0:
            b.fill(x-1,68,z+k,x+1,68,z+k,EDGE)
    # 图39石线触水。低处沿本岸护石，保留水口，不按码头另加踏跺。
    rock=("stone","andesite","tuff","stone","mossy_cobblestone")
    for i in range(-8,13):
        for h in (66,67):
            b.set(x+i,h,z+28,rock[(i//2+h)%5])
        if abs(i)<=2:
            b.set(x+i,68,z+28,EDGE if abs(i)<2 else "andesite")
        elif i%5 in (0,1,3):
            b.set(x+i,68,z+28,rock[i%5])
    _spring_shore_129(b)
    _view(b,"九洲清晏·东路寝居",423,822)


def _water_wings(b):
    """仅乾隆中期。图123按同版图125的楼宽套尺，桥口内折，亭外北折接岸。"""
    x,z=P(370,699)
    for side in (-1,1):
        def xy(i,j):
            return x+side*i,z+j
        def pile(i,j):
            u,v=xy(i,j)
            b.fill(u,61,v,u,65,v,"spruce_log")
            b.fill(u,66,v,u,68,v,"stripped_birch_log")
        # 中段南折较浅。西端靠岸稍向东收，东端直抵石岸。
        track=[(16,24),(24,24),(32,28),(40,28),(46,31),(52,28),
               (57,25),(57,18)]
        track+=([(57,14),(55,9)] if side<0 else [(57,4)])
        deck=set()
        for (a,c),(e,f) in zip(track,track[1:]):
            n=max(abs(e-a),abs(f-c))
            for k in range(n+1):
                i=a+round(k*(e-a)/n)
                j=c+round(k*(f-c)/n)
                for t in range(-2,3):
                    deck.add((i,j+t) if abs(e-a)>=abs(f-c) else (i+t,j))
        # 早期岸线只在桥下退让。按地盘自月台两侧向外收，留足桩下水面。
        for i in range(16,65):
            if side<0:
                shore=round(16-max(0,i-36)*.27)
            else:
                shore=round(16-max(0,i-29)*.40)
            a,c=xy(i,max(21 if i<=25 else 0,shore+1))
            b.water(a,c,a,z+35)
        # 亭共六柱，两口分别向北和斜对内侧折桥。仅借用攒尖顶和柱网，
        # 不取模板直踏、坐板。绢本可认四面彩栏，未认出独立座椅。
        u,v=xy(57,25)
        pavilion(b,u,69,v,9,sides=6,tile="gray",base=1)
        pier=set()
        for i in range(50,65):
            for j in range(18,33):
                a,c=xy(i,j)
                t=b.get(a,69,c)
                if t in (STONE,EDGE):
                    pier.add((i,j))
                elif t and "_stairs" in t:
                    b.set(a,69,c,"air")
                if b.get(a,70,c) in ("dark_oak_fence","spruce_slab"):
                    b.set(a,70,c,"air")
        deck.update(pier)
        deck.add((51,26))
        # 夹栏顺板边收，转角一体。桥口接半踏，岸口留三格。
        for i,j in sorted(deck):
            a,c=xy(i,j)
            rim=any((i+di,j+dj) not in deck for di,dj in
                    ((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)))
            opening=(i==16 and abs(j-24)<2) or (j==track[-1][1] and abs(i-track[-1][0])<2)
            b.set(a,69,c,"stripped_birch_wood" if rim else WOOD)
            if rim:
                b.set(a,68,c,"stripped_birch_wood")
            at_pavilion=51<=i<=63 and 20<=j<=30
            if at_pavilion:
                rim=(i==51 and j in (26,27,30)) or (i==52 and j==30)
            if rim and not opening:
                b.set(a,70,c,RAIL)
            else:
                b.set(a,70,c,"air")
            b.fill(a,71,c,a,73,c,"air")
        # 北岸落脚，止于岸口不伸入别院。
        for h in (-1,1):
            b.branch(u+h*2,70,v-4,u+h*5,70,v,"warped_fence")
            b.set(u+h*2,70,v-5,RAIL)
        b.branch(u+side*2,70,v+4,u+side*5,70,v,"warped_fence")
        b.fill(u-2,70,v+4,u+2,70,v+4,"warped_fence")
        b.fill(u-side*5,70,v+4,u-side*3,70,v+4,RAIL)
        b.set(u-side*5,70,v+1,RAIL)
        e,f=track[-1]
        for i in range(e-2,e+3):
            a,c=xy(i,f)
            b.fill(a,61,c,a,68,c,STONE)
            b.fill(a,68,c-1,a,68,c-1,PATH)
            b.set(a,69,c-1,"smooth_stone_slab")
            b.fill(a,70,c-1,a,72,c-1,"air")
        # 仅中期对读。图123中两座回岸桥接北侧沿岸步道，西口微偏向楼侧。
        # 由末级向北落四格，向楼侧转折，止于沿岸路口，不将岸上路做成水台。
        landing=x+e*side
        bank=z+f-1
        ox=1 if side<0 else 0
        b.land(landing-2,bank-5,landing+2+ox,bank)
        b.fill(landing-1,68,bank-4,landing+1,68,bank-1,PATH)
        b.fill(landing-2+ox,68,bank-5,landing+2+ox,68,bank-3,PATH)
        # 排桩位置推排。白灰出水段与围边，转角下设横枋。
        for i,j in track[:-1]:
            if 52<i and 19<=j<=30:continue
            di,dj=(0,1) if i<54 else (1,0)
            a,c=xy(i-di*2,j-dj*2)
            d,f=xy(i+di*2,j+dj*2)
            b.fill(a,68,c,d,68,f,"spruce_log[axis="+("z" if dj else "x")+"]")
            for h in (-1,1):
                pile(i+di*h,j+dj*h)
        for i in (-2,2):
            b.fill(u+i,68,v-4,u+i,68,v+4,"spruce_log[axis=z]")
        b.fill(u-5,68,v,u+5,68,v,"spruce_log[axis=x]")
        for di,dj in ((-5,0),(5,0),(-2,-4),(2,-4),(-2,4),(2,4)):
            a,c=xy(57+di,25+dj)
            pile(57+di,25+dj)
            b.fill(a,70,c,a,73,c,POST)
            b.set(a,74,c,TEAL)


def _moon_gate(b,u,v):
    """白粉墙月洞，青砖套口，门上双坡压顶。"""
    x,z=P(u,v)
    for i in range(-5,6):
        k=abs(i)
        e=77-max(0,k-3)
        b.fill(x+i,69,z,x+i,e-1,z,"white_terracotta")
        b.fill(x+i,68,z-1,x+i,68,z+1,PATH)
        for j in range(8):
            d=i*i+(j-3)**2
            if d<=11:
                b.set(x+i,69+j,z,"air")
            elif d<=17:
                b.set(x+i,69+j,z,PATH)
        b.fill(x+i,e,z-1,x+i,e,z+1,TILE)
        b.set(x+i,e+1,z,"polished_deepslate_slab")


def _heaven_screen(b,x,z):
    """样028-5-3图83、84。门窗在金柱间，外檐柱网与内部分间分开。"""
    def leaf(u,v,f,face):
        # 每扇以裙板两格、透棂三格表示。薄片竖立，压向本槽边梃。
        for dy in range(5):
            wood="dark_oak" if dy<2 else "mangrove"
            b.set(u,f+dy,v,wood+"_trapdoor[open=true,facing="+face+"]")

    def light(u,v,f,along=False,small=False,gauze=False):
        # 整纱或上纱下玻璃。框间的亮子收窄，用嵌色木棂区分。
        xx,zz=(x+v,z+u) if along else (x+u,z+v)
        # 样033-3。下槛墙约二尺七寸，楼上二尺二寸。下窗八尺五、上窗五尺八，另有亮子。
        # 下层在额枋下多取一格，上层抬高亮子。两扇的纱、玻璃分界用薄中档代。
        post="mangrove_planks"
        b.set(xx,f,zz,post)
        if f==71:b.set(xx,72,zz,BEAM)
        bottom=73 if f==71 else 81
        pane=PAPER if gauze else "light_gray_stained_glass_pane"
        b.fill(xx,bottom,zz,xx,bottom+1,zz,"dark_oak_fence" if small else pane)
        b.set(xx,bottom+2,zz,post if small else "mangrove_slab[type=bottom]")
        b.fill(xx,bottom+3,zz,xx,bottom+4,zz,"dark_oak_fence" if small else PAPER)
    for f in (71,80):
        a=26 if f==71 else 23
        for v,w in ((-8,-10),(7,10)):
            _measured_front(b,x,f,z+w,(-26,-9,9,26),9)
            # 明间左右、次间五尺半间及楼上两山都随收进后的柱心。
            b.fill(x-26,f,z+v,x+26,f+5,z+v,"air")
            b.fill(x-a,f+6,z+v,x+a,f+6,z+v,TEAL)
            b.fill(x-a,f+7,z+v,x+a,f+7,z+v,"dark_oak_log[axis=x]")
            for i in (-26,-9,9,26):
                b.fill(x+i,f+7,z+w,x+i,f+7,z+v,"dark_oak_log[axis=z]")
            for s in (-1,1):
                for i in (4,9,15,20 if f==80 else 21,a):
                    main=i in (9,a)
                    b.set(x+i*s,f,z+v,EDGE if main else BEAM)
                    b.fill(x+i*s,f+1,z+v,x+i*s,f+5,z+v,POST if main else "stripped_dark_oak_log")
                # 图83、84 中四扇。每边一扇压梃，一扇回折向南，门心保留五格。
                # 开向为通行推拟，折回的一扇贴面，不另占整格进深。
                outside="west" if s>0 else "east"
                inside="east" if s>0 else "west"
                leaf(x+s*3,z+v,f,outside)
                leaf(x+s*3,z+v+1,f,"south")
                if f==71:
                    # 楼下旁槽各两扇槅扇门，原两格净口仍可走。再往外才是次间明窗。
                    leaf(x+s*5,z+v,f,inside)
                    leaf(x+s*8,z+v,f,outside)
                    face="north" if v<0 else "south"
                    for i in range(10,15):
                        u=x+s*i
                        # 下槛、玻璃、横档、纱扇。细直棂以外侧贴片示意，保持内侧连续。
                        b.set(u,71,z+v,"mangrove_planks")
                        b.set(u,72,z+v,BEAM)
                        b.fill(u,73,z+v,u,74,z+v,"brown_stained_glass_pane" if i==12 else "glass_pane")
                        # 横档外半格上承纱扇，内半格见薄边。
                        b.set(u,75,z+v,"mangrove_stairs[half=bottom,facing="+face+"]")
                        b.fill(u,76,z+v,u,77,z+v,"brown_stained_glass_pane" if i==12 else PAPER)
                    skin=z+v+(-1 if v<0 else 1)
                    b.fill(x+s*12,73,skin,x+s*12,77,skin,
                           "mangrove_trapdoor[open=true,facing="+face+"]")
                # 楼上门旁两窗随明间亮子一起做。其余次间仍按原来的小间分隔。
                for i in range(16 if f==71 else 10,a):
                    if i in (15,20 if f==80 else 21):continue
                    small=(f==80 and i==21) or i in (12,18)
                    light(i*s,v,f,small=small,gauze=i>20)
                if f==80:
                    b.fill(x+s*26,f,z+v,x+s*26,f+5,z+v,POST)
                    b.set(x+s*26,f,z+v,EDGE)
            b.fill(x-3,f+5,z+v,x+3,f+5,z+v,BEAM)
            if f==71:
                for i in (-8,-7,-6,-5,5,6,7,8):b.set(x+i,f+5,z+v,BEAM)
    for s in (-1,1):
        # 下层封山，顺山床北窗另在板隔。楼上山面三窗，外廊绕两山相通。
        # 样033-3 两侧廊心黑油，约四尺三寸五分的槛墙取三格。
        b.fill(x+s*26,71,z-7,x+s*26,73,z+6,STONE)
        b.fill(x+s*26,74,z-7,x+s*26,76,z+6,"black_terracotta")
        b.fill(x+s*26,80,z-7,x+s*26,85,z+6,"air")
        b.fill(x+s*23,86,z-7,x+s*23,86,z+6,TEAL)
        b.fill(x+s*23,87,z-7,x+s*23,87,z+6,"dark_oak_log[axis=z]")
        for j in range(-7,7):
            if j in (-3,2):
                b.fill(x+s*23,80,z+j,x+s*23,85,z+j,"stripped_dark_oak_log")
            else:
                light(j,s*23,80,True,small=j in (-6,-1,4))
        for j in (-3,2):
            b.fill(x+s*26,80,z+j,x+s*26,85,z+j,POST)
    # 图 83 两山各三槽支摘窗。支起中槽上扇，分出侧廊和室内两层看面。
    for s in (-1,1):
        wall_x=x+s*23
        for j in (-2,-1,0,1):
            b.fill(wall_x,81,z+j,wall_x,82,z+j,"light_gray_stained_glass_pane")
            b.set(wall_x,83,z+j,WOOD)
            b.set(wall_x,84,z+j,"air")
            b.set(wall_x,85,z+j,"spruce_slab[type=top]")
            b.set(wall_x+s,85,z+j,"spruce_slab[type=top]")
            b.set(wall_x+2*s,85,z+j,"birch_trapdoor[half=top]")
        for j in (-2,1):
            b.set(wall_x,84,z+j,"spruce_fence")
            b.set(wall_x+s,84,z+j,"spruce_stairs[half=top,facing="+
                  ("west" if s>0 else "east")+"]")
        b.fill(wall_x,81,z-1,wall_x,82,z-1,"dark_oak_fence")
        for j in (-7,-5,-4,3,5,6):
            b.set(wall_x,83,z+j,BEAM)


def _heaven_veranda(b,x,z):
    """样028-5-3 圆柱之间另有方柱。楼下坐凳栏与楼上宝瓶栏分设。"""
    for dz in (-10,10):
        v=z+dz
        # 图84次间三小间，图83楼上另收进四尺侧廊。金柱线与檐柱线的方柱相对。
        for s in (-1,1):
            for f,axes in ((71,(4,15,21)),(80,(4,15,20,23))):
                for i in axes:
                    u=x+s*i
                    if i==23:
                        b.set(u,f,v,EDGE)
                        b.fill(u,f+1,v,u,f+5,v,POST)
                    else:
                        b.set(u,f,v,BEAM)
                        b.fill(u,f+1,v,u,f+4,v,"dark_oak_fence")
                        b.set(u,f+5,v,BEAM)
            # 廊下坐凳高一尺七寸五分，取一格。短撑在座面下，花格朝外，后廊仍贯通。
            for a,c in ((9,15),(15,21),(21,26)):
                for i in range(a+1,c):
                    u=x+s*i
                    b.set(u,71,v,"mangrove_planks" if i in (a+1,c-1) else "mangrove_slab[type=top]")
                    back="north" if dz>0 else "south"
                    b.set(u,72,v,"mangrove_trapdoor[open=true,facing="+back+"]")
                    if i in (a+1,c-1):
                        b.set(u,76,v,"dark_oak_stairs[half=top,facing="+
                              ("west" if (i==a+1)==(s>0) else "east")+"]")
        # 028-5-3 贴样。两侧各一槽双间框，下玻璃用同类薄片相接。
        # 样033-3 亮子单列。各木棂横向咬合，不用与木栅不相连的玻璃片隔断。
        g=z+(7 if dz>0 else -8)
        for s in (-1,1):
            for i in (5,6,7,8):
                u=x+i*s
                centre=i in (6,7)
                b.set(u,80,g,"mangrove_planks")
                b.fill(u,81,g,u,82,g,"glass_pane" if centre else "brown_stained_glass_pane")
                rail="mangrove_slab[type=bottom]" if dz>0 else "mangrove_stairs[half=bottom,facing=north]"
                b.set(u,83,g,rail if centre else BEAM)
                if centre and dz>0:
                    # 南面支起中大扇，北面示落扇。支法、纱色推拟。
                    b.set(u,84,g,"mangrove_trapdoor[half=top,facing=south]")
                    b.set(u,84,g+1,"mangrove_trapdoor[half=top,facing=south]")
                elif dz>0:
                    b.set(u,84,g,"brown_stained_glass")
                    # 有支扇的两侧用整格侧边封口，短撑收住支起的窗边。
                    facing="east" if (i==8)==(s>0) else "west"
                    b.set(u,84,g+1,"mangrove_stairs[half=top,facing="+facing+"]")
                else:
                    b.set(u,84,g,PAPER if centre else "brown_stained_glass_pane")
                b.set(u,85,g,RAIL if centre else "dark_oak_fence")
            for i in (10,11,13,14,16,17,19,22):
                b.set(x+i*s,85,g,RAIL)
        for i in range(-3,4):
            b.set(x+i,85,g,RAIL if abs(i)!=2 else "dark_oak_fence")
    # 外廊三尺望柱。取有柱头的分档木栏，瓶身曲率低于一格，保留通透栏芯。
    def railing(u,v,post):
        if post:
            b.set(u,80,v,"stripped_mangrove_log")
            b.set(u,81,v,"mangrove_slab")
        else:
            b.set(u,80,v,RAIL)
    for s in (-1,1):
        for i in range(-27,28):
            railing(x+i,z+s*11,abs(i) in (4,9,15,20,23,27))
        for j in range(-10,11):
            railing(x+s*27,z+j,j in (-8,-3,2,7))
        # 山面侧廊收口的上下两端仍供转身，方柱上以短木连至檐枋。
        for j in (-3,2):
            b.fill(x+s*26,80,z+j,x+s*26,85,z+j,"stripped_dark_oak_log")
    # 上层二尺出头的挂檐在楼板外缘，木护板贴边。南檐下仍留原额与观额口。
    for s in (-1,1):
        b.fill(x-27,79,z+s*11,x+27,79,z+s*11,"stripped_mangrove_log[axis=x]")
        b.fill(x+s*27,79,z-10,x+s*27,79,z+10,"stripped_mangrove_log[axis=z]")


def _heaven_stairs(b,x,z):
    """图84东起西返。最低一级面南，返段在上层东山窗以内，过半层平台转向。"""
    # 仅替换此楼原直梯、梯井和阶下封板。外廊的整段楼板还原。
    b.fill(x+21,71,z-7,x+25,78,z+6,"air")
    b.fill(x+21,79,z-7,x+25,79,z+6,WOOD)
    b.fill(x+21,79,z-1,x+22,79,z+1,"air")
    for i in range(4):
        b.fill(x+24,71,z-1+i,x+25,71+i,z-1+i,BEAM)
        b.fill(x+24,71+i,z-1+i,x+25,71+i,z-1+i,"spruce_stairs[facing=south,half=bottom]")
    b.fill(x+21,71,z+3,x+25,74,z+4,WOOD)
    b.fill(x+21,71,z+5,x+25,74,z+6,WOOD)
    b.fill(x+21,75,z+5,x+25,75,z+5,RAIL)
    b.fill(x+23,71,z-1,x+23,76,z+2,BEAM)
    for i in range(5):
        b.fill(x+21,71,z+2-i,x+22,74+i,z+2-i,BEAM)
        b.fill(x+21,75+i,z+2-i,x+22,75+i,z+2-i,"spruce_stairs[facing=north,half=bottom]")
    # 楼下梯口外有落地罩，楼上几腿罩、梯边五格栏杆。
    b.fill(x+20,71,z-1,x+20,77,z+6,BEAM)
    b.fill(x+20,73,z+1,x+20,75,z+4,"mangrove_planks")
    # 图84 梯前先过8号落地罩。7号东为起步，西贴回跑梯背作假门，二者不对穿。
    b.fill(x+21,76,z-3,x+25,76,z-3,BEAM)
    for i in (21,25):
        b.fill(x+i,71,z-3,x+i,75,z-3,POST)
        b.set(x+i,71,z-3,"stripped_dark_oak_log")
        b.set(x+(22 if i==21 else 24),75,z-3,"mangrove_stairs[half=top,facing="+
              ("west" if i==21 else "east")+"]")
    b.fill(x+21,71,z-2,x+22,74,z-2,"mangrove_planks")
    b.fill(x+21,73,z-2,x+22,73,z-2,WOOD)
    # 7号西口背后是楼梯，横穿木示闭扇。东口保留两格起步。
    b.fill(x+21,74,z-2,x+22,74,z-2,"dark_oak_log[axis=x]")
    b.fill(x+21,71,z-2,x+22,71,z-2,"dark_oak_log[axis=x]")
    b.fill(x+23,71,z-2,x+23,75,z-2,"stripped_dark_oak_log")
    b.fill(x+22,75,z-2,x+25,75,z-2,BEAM)
    # 028-5-3 图 83。梯井向南留至半层转台上方，五扇栏沿井西侧，南端返栏。
    b.fill(x+21,79,z+2,x+22,79,z+4,"air")
    b.fill(x+20,80,z-1,x+20,80,z+3,RAIL)
    b.set(x+20,80,z+4,"stripped_mangrove_log")
    b.fill(x+21,80,z+5,x+22,80,z+5,RAIL)
    for j in (-2,5):
        b.fill(x+20,80,z+j,x+20,84,z+j,POST)
    # 板隔在栏外另占一格。北方口通中一间，南尽端不另作入口。
    b.fill(x+19,80,z-2,x+19,85,z+6,WOOD)
    b.fill(x+20,80,z+6,x+20,85,z+6,BEAM)
    b.fill(x+20,80,z-7,x+20,85,z-6,BEAM)
    b.fill(x+20,85,z-5,x+20,85,z+5,BEAM)
    b.fill(x+21,85,z-3,x+22,85,z-3,BEAM)
    # 6号几腿罩横跨回跑梯口，两头各一弯腿。四格净空，不侵入北方口。
    for i,side in ((21,"west"),(22,"east")):
        b.set(x+i,84,z-3,"dark_oak_stairs[half=top,facing="+side+"]")
    b.fill(x+20,81,z-1,x+20,81,z+3,"mangrove_trapdoor[half=bottom,facing=north]")
    b.set(x+20,81,z+4,"mangrove_slab")
    for j in (-5,-4):
        b.set(x+20,84,z+j,"dark_oak_stairs[half=top,facing="+
              ("north" if j==-5 else "south")+"]")


def _heaven_lodging(b,x,z):
    """道光实测内檐。保留可辨的改后布置，朱笔拟挪出的隔断从简。"""
    _heaven_stairs(b,x,z)
    _heaven_screen(b,x,z)
    _heaven_veranda(b,x,z)
    def panel(i,j,k,t,kind="wall",f=71):
        # 板壁、方窗、方口、飞罩、栏杆罩与八方罩。
        assert i==k or j==t
        a,bz,c,d=x+i,z+j,x+k,z+t
        b.fill(a,f+5,bz,c,f+6,d,BEAM)
        if kind=="wall":
            b.fill(a,f,bz,c,f+4,d,BEAM)
        elif kind=="glass":
            b.fill(a,f,bz,c,f+1,d,"mangrove_planks")
            b.fill(a,f+2,bz,c,f+4,d,PAPER)
        else:
            for u,v in ((a,bz),(c,d)):
                if kind in ("fly","rail"):
                    b.fill(u,f+4,v,u,f+4,v,"dark_oak_fence")
                else:
                    b.fill(u,f,v,u,f+4,v,"stripped_dark_oak_log")
                if kind in ("oct","rail","natural"):
                    dx=(1 if u==a else -1) if a!=c else 0
                    dz=(1 if v==bz else -1) if bz!=d else 0
                    b.set(u+dx,f+4,v+dz,RAIL)
                    if kind!="natural":b.set(u+dx,f,v+dz,"mangrove_slab")
    def couch(i,j,k,t,wool,f=71):
        b.fill(x+i,f,z+j,x+k,f,z+t,WOOD)
        b.fill(x+i,f+1,z+j,x+k,f+1,z+t,wool+"_carpet")
        b.fill(x+i,f+1,z+j,x+k,f+1,z+j,"birch_slab")
    # 9 号裙墙槛窗与两槽 14 号飞罩。六扇成两组，中留一竖梃。
    panel(-4,-5,4,-5,"glass")
    for i in (-3,-2,-1,1,2,3):
        b.set(x+i,74,z-5,"spruce_slab[type=top]")
        b.set(x+i,72,z-5,WOOD)
    b.fill(x,73,z-5,x,75,z-5,"stripped_dark_oak_log")
    for s in (-1,1):
        panel(s*4,-5,s*9,-5,"fly")
        b.fill(x+s*4,71,z-5,x+s*4,76,z-5,POST)
        for i in (5,8):
            b.set(x+i*s,75,z-5,"dark_oak_stairs[half=top,facing="+
                  ("west" if (i==5)==(s>0) else "east")+"]")
        # 15 号在屏后，飞罩下保留两格进深的过道。
        b.fill(x+5*s,76,z-7,x+8*s,76,z-7,BEAM)
        for i in (5,8):
            b.set(x+i*s,75,z-7,"dark_oak_fence")
        _lamp(b,x+s*6,71,z,5)
        _lamp(b,x+s*6,80,z,5)
    b.fill(x-3,71,z-4,x+3,71,z+1,BEAM)
    b.fill(x-1,71,z+2,x+1,71,z+2,"dark_oak_slab")
    b.fill(x-3,72,z-4,x+3,72,z-2,WOOD)
    b.fill(x-2,73,z-3,x+2,73,z-2,"yellow_carpet")
    b.fill(x-2,73,z-4,x+2,74,z-4,"red_terracotta")
    for s in (-1,1):
        b.fill(x+3*s,73,z-4,x+3*s,73,z-2,"dark_oak_slab")
        b.set(x+s,74,z-4,GOLD)
    b.fill(x-3,72,z-1,x+3,72,z+1,"red_carpet")
    # 西次间。西部两间连通，顺山床、栏杆罩，东部临窗床。17、18号拟挪。
    panel(-9,-7,-9,-5)
    panel(-9,-5,-9,0,"square")
    panel(-9,0,-9,2,"glass")
    panel(-9,2,-9,6,"square")
    # 西次间东部与西两间隔板，19 号四嵌扇无落地穿口。西行须折向北过方门。
    panel(-15,-7,-15,-5,"square")
    b.fill(x-15,71,z-7,x-15,75,z-6,"air")
    panel(-15,-5,-15,6)
    for j in (-2,-1,1,2):
        b.fill(x-15,73,z+j,x-15,75,z+j,PAPER)
        b.set(x-15,74,z+j,"spruce_slab[type=top]")
        b.set(x-15,72,z+j,"mangrove_planks")
    # 16 号假仙楼式隔扇，两门洞间以纱窗和小栏分层。17、18 号改移未定。
    b.fill(x-9,72,z,x-9,72,z+2,WOOD)
    b.fill(x-9,74,z,x-9,74,z+2,"dark_oak_slab[type=top]")
    b.fill(x-9,75,z,x-9,75,z+2,RAIL)
    panel(-14,4,-10,4,"glass")
    couch(-14,5,-10,6,"green")
    panel(-25,-5,-21,-5)
    panel(-21,-5,-15,-5,"square")
    # 20 号落地罩，21 号栏杆罩，北端留出转身空地，顺山床靠西墙。
    panel(-20,-5,-20,6,"rail")
    for j in (-3,3):
        b.fill(x-20,71,z+j,x-20,75,z+j,"stripped_dark_oak_log")
        b.fill(x-20,71,z+j+(1 if j>0 else -1),x-20,71,z+(5 if j>0 else -4),RAIL)
        b.fill(x-20,72,z+j,x-20,72,z+j,WOOD)
        b.set(x-20,75,z+(2 if j>0 else -2),"dark_oak_fence")
    b.fill(x-20,76,z-4,x-20,76,z+5,WOOD)
    # 样028-5-3图84。22号大方窗横在顺山床北板墙，向后夹道，不穿西山。
    # 窗和20号罩口各约占小间六成。留三格见方，框与披肩纹样从简。
    for i in (-25,-21):
        b.fill(x+i,71,z-5,x+i,75,z-5,"stripped_dark_oak_log")
    for i in (-24,-23,-22):
        b.set(x+i,72,z-5,WOOD)
        b.fill(x+i,73,z-5,x+i,75,z-5,"light_gray_stained_glass_pane")
        b.set(x+i,76,z-5,WOOD)
    for i in (-20,-16):
        b.fill(x+i,71,z-5,x+i,75,z-5,"stripped_dark_oak_log")
    for i,facing in ((-19,"west"),(-17,"east")):
        b.set(x+i,75,z-5,"dark_oak_stairs[half=top,facing="+facing+"]")
    # 低窄的顺山床向内留足踏。
    couch(-25,-4,-23,5,"cyan")
    b.fill(x-22,71,z-1,x-22,71,z+2,"spruce_slab")
    _lamp(b,x-18,71,z,5)
    # 东次间。后排八方罩与槛窗分两室，东小室高低床朝向梯北过道。
    panel(9,-7,9,-4,"square")
    panel(9,-4,9,0)
    panel(9,0,9,6,"natural")
    panel(9,-2,15,-2,"oct")
    panel(15,-7,15,-2)
    panel(16,-2,18,-2,"glass")
    panel(19,-2,21,-2,"fly")
    panel(16,-7,19,-7,"fly")
    panel(10,-6,14,-6,"fly")
    couch(16,-6,17,-3,"red")
    b.fill(x+18,71,z-6,x+18,71,z-3,"spruce_slab")
    _lamp(b,x+17,71,z+2,5)
    _lamp(b,x+23,71,z-5,5)
    # 图83西缝十扇约占两金柱间的六成。两端短壁，中间留八扇，另两扇折入西次间。
    panel(-9,-7,-9,6,"wall",80)
    for j in (-7,-6,5,6):
        b.fill(x-9,81,z+j,x-9,84,z+j,"spruce_planks")
    for j in (-5,-4,-3,-2,1,2,3,4):
        b.set(x-9,80,z+j,BEAM)
        b.set(x-9,81,z+j,"mangrove_planks" if j%2 else WOOD)
        b.fill(x-9,82,z+j,x-9,84,z+j,"lime_stained_glass_pane")
        b.set(x-9,83,z+j,"spruce_trapdoor[half=bottom,facing=east]")
        if j in (-4,3):
            b.fill(x-9,82,z+j,x-9,84,z+j,"dark_oak_fence")
    b.fill(x-9,80,z-1,x-9,84,z,"air")
    for j in (-2,1):
        b.fill(x-10,80,z+j,x-10,81,z+j,"mangrove_planks")
        b.fill(x-10,82,z+j,x-10,84,z+j,"lime_stained_glass_pane")
        b.set(x-10,83,z+j,"spruce_trapdoor[half=bottom,facing=west]")
        b.set(x-10,85,z+j,BEAM)
    # 3号两罩之间为大方窗。用木槛和纱心隔开中室床侧，南北两处天然罩仍通行。
    panel(9,-7,9,-2,"natural",80)
    panel(9,-2,9,2,"glass",80)
    panel(9,2,9,6,"natural",80)
    for j in (-2,2):b.fill(x+9,80,z+j,x+9,84,z+j,POST)
    # 楼上东次中间两槽天然罩。其西一间按前、中、后三室分隔，中后各安床一铺。
    for j in (-3,2):panel(15,j,19,j,"natural",80)
    # 图83中室的方门在南板墙。后室从西面的天然罩进入，不从床尾凿第二个门。
    panel(10,-3,14,-3,"wall",80)
    for i in (10,14):
        b.fill(x+i,80,z-3,x+i,84,z-3,"stripped_dark_oak_log")
    b.fill(x+11,81,z-3,x+13,84,z-3,"spruce_planks")
    b.fill(x+11,80,z-3,x+13,80,z-3,"dark_oak_log[axis=x]")
    panel(10,2,14,2,"wall",80)
    b.fill(x+12,80,z+2,x+13,84,z+2,"air")
    for i in (11,14):
        b.fill(x+i,80,z+2,x+i,84,z+2,"stripped_dark_oak_log")
    b.fill(x+12,84,z+2,x+13,84,z+2,"spruce_slab[type=top]")
    # 中间一间西缝，前敞、中嵌四扇、北方窗。4号窗与嵌扇不再共用同一片纱。
    panel(15,-7,15,-3,"glass",80)
    panel(15,-2,15,1,"glass",80)
    b.fill(x+15,80,z-3,x+15,85,z-3,"stripped_dark_oak_log")
    for j in (-7,-4):
        b.fill(x+15,82,z+j,x+15,84,z+j,BEAM)
    for j in range(-2,2):
        b.set(x+15,81,z+j,WOOD if j in (-1,0) else BEAM)
        b.set(x+15,82,z+j,"light_gray_stained_glass_pane")
        b.set(x+15,83,z+j,"spruce_slab[type=top]")
        b.set(x+15,84,z+j,PAPER)
    # 后室床沿在东，中室床沿在西。各顺进深，面前留路，织物只区分两铺。
    couch(13,-7,14,-4,"blue",80)
    couch(10,-2,11,1,"green",80)
    b.fill(x+12,80,z-7,x+12,80,z-4,"spruce_slab")
    b.fill(x+9,83,z-1,x+9,83,z+1,"spruce_trapdoor[half=bottom,facing=east]")
    _lamp(b,x+17,80,z,5)
    # 楼上西次栏杆罩两端带窗。万字炕依图83中部留空，取沿前、西、后三面折转的炕面。
    panel(-15,-7,-15,-3,"glass",80)
    panel(-15,2,-15,6,"glass",80)
    # 图 83 西次 1 号，栏杆罩不作横披，罩两端的窗转到折炕边。
    for j in (-3,2):
        b.fill(x-15,80,z+j,x-15,85,z+j,POST)
        b.set(x-15,84,z+j+(1 if j==-3 else -1),"dark_oak_fence")
    b.fill(x-15,85,z-2,x-15,85,z+1,"air")
    for j in (-2,1):
        b.set(x-15,85,z+j,"mangrove_stairs[half=top,facing="+
              ("north" if j<0 else "south")+"]")
        b.set(x-15,80,z+j,RAIL)
    # 栏杆罩两端的方窗与炕宽相对。图83朱柱内约九格、进深十五格，
    # 三道炕沿同为约三格厚。柱轴以下的炕面在两侧墙处各收半格。
    for j in (-5,4):
        b.fill(x-15,80,z+j,x-15,84,z+j,BEAM)
    for j in (-7,-6,5,6):
        b.fill(x-15,82,z+j,x-15,84,z+j,PAPER)
        b.set(x-15,83,z+j,"spruce_trapdoor[half=bottom,facing=east]")
    for j in (-4,3):
        b.set(x-15,80,z+j,RAIL)
        b.fill(x-15,81,z+j,x-15,84,z+j,"air")
    for j in (-7,4):
        b.fill(x-22,80,z+j,x-16,80,z+j+2,WOOD)
        b.fill(x-22,81,z+j,x-16,81,z+j+2,"blue_carpet")
        b.fill(x-17,81,z+j,x-16,81,z+j+2,"light_gray_carpet")
    b.fill(x-22,80,z-4,x-20,80,z+3,WOOD)
    b.fill(x-22,81,z-4,x-20,81,z+3,"blue_carpet")
    b.fill(x-19,80,z-2,x-19,80,z+1,"spruce_slab")
    _lamp(b,x-18,80,z,5)
    _tablet(b,x,77,z+10,"上下天光")


def _heaven_bank_feet(b,x,z):
    """图75、表八与遗址表10。月台外左右各一对础，北脚在楼座以南。"""
    for s in (-1,1):
        u=x+20*s
        v=x+28*s
        # 北岸原高不动，两山斜撑沿用前样八格。前排只在旧墩界内叠岸石。
        for a in (u,v):
            b.set(a,68,z+13,"andesite")
        b.fill(v,64,z+23,v,66,z+23,"dirt")
        b.set(v,67,z+23,"stone")
        b.set(v,68,z+23,"andesite")
        # 粒石础下的土、砾和块石纹理据岸形推排。保留承重实心，不改水线。
        for d in (-1,0,1):
            a=u+d*s
            b.fill(a,61,z+22,a,63,z+24,"dirt")
            b.fill(a,64,z+22,a,67,z+22,"dirt")
            b.set(a,68,z+22,"grass_block" if d else "coarse_dirt")
            b.fill(a,64,z+23,a,65,z+23,"dirt" if d>=0 else "tuff")
            b.fill(a,66,z+23,a,67,z+23,"stone" if d<=0 else "dirt")
            b.set(a,68,z+23,"andesite" if not d else "tuff" if d<0 else "grass_block")
            b.set(a,64,z+24,"gravel")
            b.fill(a,65,z+24,a,67,z+24,"stone" if d==s else "tuff")
            b.set(a,68,z+24,"andesite_stairs[facing=north]" if not d else "stone_slab")


def _heaven_awning(b,x,z):
    """表八样033-2-1。晚期加深的棚，三架夹布帐沿南侧分挂。"""
    # 参咸丰十年同类天棚油楠木色之例，仅取木色，不作本棚油色实录。
    pole="stripped_spruce_log"
    _heaven_bank_feet(b,x,z)
    # 028-5-1示两排外础均在低岸。让开台明和南栏，柱中取十格，靠楼挑两格。
    for i in (-20,-9,9,20):
        outer=abs(i)==20
        foot=69 if outer else 71
        for j in (13,23):
            b.fill(x+i,foot+1,z+j,x+i,90,z+j,pole)
            b.set(x+i,foot,z+j,"smooth_sandstone" if outer else "polished_andesite")
            b.fill(x+i,88,z+j,x+i,89,z+j,"spruce_planks")
            b.fill(x+i-1,90,z+j,x+i+1,90,z+j,pole)
            for s in (-1,1):
                # 抱柱短撑与两道穿枋，净高留在中枋以下。
                b.set(x+i+s,89,z+j,"spruce_stairs[facing="+("west" if s>0 else "east")+",half=top]")
        b.fill(x+i,90,z+11,x+i,90,z+25,"dark_oak_log[axis=z]")
        b.fill(x+i,82,z+13,x+i,82,z+23,"dark_oak_log[axis=z]")
    for j in (13,23):
        for h in (82,87,91):
            b.fill(x-20,h,z+j,x+20,h,z+j,"dark_oak_log[axis=x]")
    # 图 79、80 侧样。间枋在两山闭合，短柱分三段，上架和中枋下各见小斜撑。
    for i in (-20,-9,9,20):
        u=x+i
        b.fill(u,87,z+13,u,87,z+23,"dark_oak_log[axis=z]")
        for j in (16,19):
            b.fill(u,88,z+j,u,89,z+j,pole)
        for j in (14,22):
            brace="spruce_stairs[half=top,facing="+("north" if j==14 else "south")+"]"
            for y in (81,86,89):
                b.set(u,y,z+j,brace)
        for j in (15,17,18,20):
            b.set(u,89,z+j,"spruce_stairs[half=top,facing="+
                  ("north" if j in (17,20) else "south")+"]")
    # 夹布帐在南。北面及南帐后沿枋另起短柱，分档随本版三间实跨。
    for j in (13,23):
        for i in (-17,-14,-12,-6,-3,0,3,6,12,14,17):
            b.fill(x+i,88,z+j,x+i,90,z+j,pole)
        for i in (-19,-10,-8,8,10,19):
            b.set(x+i,81,z+j,"spruce_stairs[half=top,facing="+
                  ("west" if i in (-19,-8,10) else "east")+"]")
    # 棚顶挑出。南面布帐保留半卷，分三架，竹席、卷起高度和颜色推定。
    b.fill(x-23,92,z+11,x+23,92,z+25,"bamboo_slab")
    for i in range(-22,23,2):
        b.fill(x+i,91,z+11,x+i,91,z+25,"stripped_spruce_log[axis=z]")
    for a,c in ((-19,-10),(-8,8),(10,19)):
        b.fill(x+a,89,z+24,x+c,90,z+24,"white_wool")
        b.fill(x+a,88,z+24,x+c,88,z+24,"birch_log[axis=x]")
        for i in (a,c):
            b.fill(x+i,88,z+24,x+i,91,z+24,"stripped_birch_log")
        for i in range(a+2,c,3):b.set(x+i,89,z+24,"smooth_sandstone")
    for i in (-23,23):
        b.fill(x+i,91,z+11,x+i,91,z+25,"dark_oak_log[axis=z]")
    b.fill(x-22,91,z+25,x+22,91,z+25,"spruce_log[axis=x]")
    # 样028-9-1斜撑距柱一丈二尺五寸，约八格。两山前后各一道。
    # 样033-2-1未重注撑距，借前样，撑头贴中枋上侧，前后脚均落低岸。
    for side in (-1,1):
        foot=69
        for j in (13,23):
            u,v=x+28*side,z+j
            b.set(u,foot,v,"polished_andesite")
            # 斜木用互扣的上、下半阶收薄。相邻两阶在竖向整面相接。
            for k in range(8):
                a=u-side*k
                h=foot+1+round((82-foot)*k/7)
                if k:
                    b.set(a,prev,v,"spruce_stairs[half=top,facing="+
                          ("west" if side<0 else "east")+"]")
                    if h>prev+1:b.fill(a,prev+1,v,a,h-1,v,pole)
                b.set(a,h,v,"spruce_stairs[half=bottom,facing="+
                      ("east" if side<0 else "west")+"]" if k<7 else pole)
                prev=h
            b.set(x+20*side,83,v,"spruce_planks")


def _heaven_shore(b,x,z):
    # 表八与图81、82。望柱南面各五档，东西各北三南二，素石栏板，不套同治荷叶净瓶。
    # 表八月台押面石二尺，环边收一格。石阶、南码头与两头望柱仍依原位。
    for i in range(-14,15):
        for j in range(13,24):
            b.set(x+i,70,z+j,PATH if j%2 or (i+j//2)%3 else "andesite")
    for i in (-14,14):
        b.fill(x+i,70,z+15,x+i,70,z+19,EDGE)
    for s in (-1,1):
        u=x+15*s
        b.fill(u,71,z+15,u,71,z+19,"air")
        # 表八侧阶北三档含沿台明的一档。中间一处借木柱分档，北端不再加柱堵住廊口。
        for j in (9,11,12,13,14,20,21,22,23):
            panel=j in (9,11,13,21,23)
            # 图82扣去基线下的八厘米，望柱约一格，栏板就近取半格。
            b.set(u,71,z+j,"quartz_slab" if panel else "chiseled_quartz_block")
            if not panel:b.set(u,72,z+j,"air")
        # 五踏脚末级平接岸上甬路。转后檐部分据地形衔接，无原铺砖尺寸。
        for j in range(5):
            xx=x+s*(16+j)
            top=70-j//2
            if j<4:
                b.fill(xx,61,z+15,xx,top-1,z+19,STONE)
            b.fill(xx,top,z+15,xx,top,z+19,
                   EDGE if j==4 else "smooth_stone_slab" if j%2==0 else "air")
        b.fill(x+21*s,68,z+15,x+30*s,68,z+17,PATH)
        b.fill(x+29*s,68,z-19,x+31*s,68,z+17,PATH)
    # 图82、表八。横面五档、侧面阶南两档。以刻石示柱头，栏板取平顶，
    # 不叠柱帽。保留前码头垂带和明间下水口。
    for s in (-1,1):
        for i in range(5,16):
            a=x+i*s
            b.set(a,71,z+24,"quartz_slab" if i%2==0 else "chiseled_quartz_block")
            if i%2:b.set(a,72,z+24,"air")
    b.fill(x+1,68,z-20,x+30,68,z-18,PATH)
    # 楼后石径在山石外折向东。《数字再现圆明园》图125取走向，逐块材料与收边推排。
    for i,off in enumerate((17,17,17,18,18,18,19,19,19,19,19,19,19,19)):
        b.fill(x+i-1,68,z-off-1,x+i,68,z-off,"stone_bricks")
        b.set(x+i,68,z-off,"andesite" if i%3 else EDGE)
    # 石隙下口接最后两格。旧直阶所在的东侧退成自然石根。
    b.fill(x+12,68,z-19,x+13,68,z-19,EDGE)
    b.fill(x+12,68,z-22,x+17,68,z-21,"tuff")


def _heaven_shrine(b,x,z):
    """样028-5-1与1203。主楼东北，小庙一楹坐北向南，前院入口偏东。"""
    u,v=x+14,z-30
    _walk(b,(373.75,694),(374,693))
    b.fill(u-5,68,v-5,u+5,70,v+4,STONE)
    b.fill(u-5,71,v-5,u+5,71,v+4,PATH)
    for i in (-5,5):
        wall(b,u+i,72,v-5,u+i,v+4,height=3)
    wall(b,u-5,72,v-5,u+5,v-5,height=3)
    wall(b,u-5,72,v+4,u,v+4,height=3)
    wall(b,u+4,72,v+4,u+5,v+4,height=3)
    # 石肩压脚落在原阶基之内，沿旧石缝收边。
    b.fill(u+1,68,v+5,u+3,69,v+7,"tuff")
    # 房址F10所报4.8×3.4米约十格乘七格。只在院内示出台边，不把台宽当成八尺柱距。
    b.fill(u-5,70,v-5,u+4,70,v+1,"andesite")
    b.fill(u-5,71,v-5,u+4,71,v+1,EDGE)
    b.fill(u-4,71,v+2,u+4,71,v+3,STONE)
    # 小院与殿前两道口都在东偏处，外口沿山石上来，东边压半扇。抱框、过梁和踏面拟排。
    for i in (0,3):
        b.fill(u+i,72,v+4,u+i,74,v+4,BEAM)
    b.fill(u,75,v+4,u+3,75,v+4,"dark_oak_log[axis=x]")
    b.fill(u-1,76,v+4,u+4,76,v+4,"deepslate_tile_slab")
    for j in range(2,5):
        b.fill(u+1,71,v+j,u+2,71,v+j,PATH)
    # 两口偏东且相对。院墙中距十格，屋身五格取整时将余格留到西肩。
    # 屋后与院北边共线，北墙内挑的压顶只留在两肩。
    b.fill(u-1,74,v-4,u+2,74,v-4,"air")
    _heaven_one_bay(b,u+1,v-1)
    _court_stones(b,u,v,[
        (-29,-6,4,3),(-25,-5,3,2),(-21,-4,5,3),(-18,-4,3,2),
        (-10,-4,4,2),(-8,-1,6,2),(-8,3,5,2),(-5,6,3,2),(-1,6,2,1),
        (-6,-7,4,2),(-2,-8,6,3),(3,-7,5,2),(7,-4,7,2),(8,1,5,3),
        (6,6,3,2),(10,7,3,1),(13,8,2,1)])
    _heaven_rock_turn(b,u,v)


def _heaven_one_bay(b,u,v):
    # 柱心东西、南北皆五格，柱高五格。以小灰瓦两坡屋及素案示意，不指认神祇。
    b.fill(u-3,72,v-4,u+2,75,v-4,"white_terracotta")
    b.fill(u-3,71,v-4,u+2,71,v,WOOD)
    for i in (-3,2):
        b.fill(u+i,72,v-3,u+i,75,v,"white_terracotta")
    for i in (-2,-1):
        b.set(u+i,72,v+1,BEAM)
        b.fill(u+i,73,v+1,u+i,74,v+1,PAPER if i==-2 else RAIL)
    b.fill(u-2,75,v+1,u+1,75,v+1,BEAM)
    b.fill(u-1,72,v,u-1,74,v,"dark_oak_trapdoor[open=true,facing=west]")
    b.fill(u,71,v+1,u+1,71,v+1,WOOD)
    for j in range(-5,3):
        h=min(j+5,2-j)
        b.fill(u-3,76,v+j,u+2,76+h,v+j,BEAM)
        b.fill(u-4,77+h,v+j,u+3,77+h,v+j,TILE)
        b.fill(u-4,77,v+j,u-4,77+h,v+j,TILE)
        b.fill(u+3,77,v+j,u+3,77+h,v+j,TILE)
    # 柱高七尺五寸约五格，最后补柱头，避免梁下层盖去一格。
    for i in (-3,2):
        for j in (-4,1):
            b.fill(u+i,72,v+j,u+i,76,v+j,POST)
    b.fill(u-4,81,v-2,u+3,81,v-1,"polished_deepslate_slab")
    b.fill(u-2,72,v-3,u+1,72,v-3,"dark_oak_slab[type=top]")
    b.set(u,75,v-1,"lantern[hanging=true]")


def _heaven_rock_turn(b,u,v):
    """样028-5-1门南两簇山石中留偏西豁口。转折、石色和六个半高差依现地推排。"""
    # 南麓随楼后路入石隙，向东错开，再折北对院门。两格宽的下口不正冲门柱。
    for j,left,right,level in ((10,-2,-1,1),(9,-2,-1,2),(8,-2,0,3),
                               (7,-2,2,4),(6,-2,2,5),(5,1,2,6)):
        y=68+(level+1)//2
        for i in range(left,right+1):
            for h in range(69,y):
                b.set(u+i,h,v+j,"tuff" if h==69 else "stone")
            mat="andesite_slab" if level%2 else "andesite"
            b.set(u+i,y,v+j,mat if i<right else (PATH+"_slab" if level%2 else PATH))
    # 封住折身两侧陡直的砖截面，保留大石，前端落在甬路北边，不伸入横向通道。
    for j,profile in ((5,((-3,4),(-2,5),(-1,6),(0,5),(3,6),(4,5))),
                      (6,((-3,5),(3,7),(4,6))),
                      (7,((-3,4),(3,6),(4,5))),
                      (8,((-3,2),(1,5),(2,6),(3,5),(4,3))),
                      (9,((0,2),(1,3),(2,4),(3,2))),
                      (10,((1,1),(2,2)))):
        for i,rise in profile:
            for n in range(rise//2):
                mat=("tuff","andesite","stone","mossy_cobblestone")[(i+2*j+n)%4]
                b.set(u+i,69+n,v+j,mat)
            if rise%2:
                b.set(u+i,69+rise//2,v+j,"andesite_slab" if i%2 else "cobblestone_slab")


def _shore_groups_122(b):
    """样1203、样028-5-1与图125。三排房沿旧址收院，东路顺既有山脚转北。"""
    # 图125南排北侧比北排多一道窄台，约三格。按原三间设廊，不沿院墙另造西厢。
    b.fill(1248,69,1594,1266,69,1596,"stone_bricks")
    b.fill(1249,69,1595,1265,69,1596,"andesite")
    b.fill(1255,69,1593,1259,69,1593,"stone_brick_stairs[facing=south]")
    for u in (1254,1260):
        b.set(u,69,1593,"andesite_slab")
    for u in (1248,1266):
        b.fill(u,70,1595,u,70,1596,"stone_bricks")
        b.fill(u,71,1595,u,73,1596,"white_terracotta")
    for u in (1248,1254,1260,1266):
        b.set(u,70,1594,"andesite")
        b.fill(u,71,1594,u,72,1594,"stripped_spruce_log")
        b.fill(u,73,1594,u,73,1596,"dark_oak_log[axis=z]")
        b.set(u,73,1593,"dark_oak_stairs[facing=south,half=top]")
    b.fill(1248,73,1594,1266,73,1594,"dark_oak_log[axis=x]")
    b.fill(1248,74,1595,1266,74,1596,"spruce_planks")
    for z,h,mat in ((1593,74,"deepslate_tile_slab"),(1594,74,TILE),
                    (1595,75,"deepslate_tile_slab"),(1596,75,TILE)):
        b.fill(1247,h,z,1267,h,z,mat)
        for u in (1247,1267):
            b.set(u,h,z,"polished_deepslate_slab" if "slab" in mat else "polished_deepslate")
    # 西墙屋间收瓦，去掉两格越过院地的坡土。东院北隅的缓起伏保留。
    b.fill(1252,68,1591,1252,68,1592,"grass_block")
    b.fill(1252,69,1591,1252,69,1592,"air")
    b.set(1247,73,1586,TILE)
    b.set(1247,73,1597,TILE)
    # 楼东沿湖甬路，折向慈云西桥。保留东石脚、两树夹弯和原桥头断面。
    # 横向各段按两边实有干地缩放，北段收窄，借旧岸石走过。
    for x,X,z,Z in (
        (1256,1262,1659,1661),(1262,1264,1660,1662),(1264,1266,1662,1664),
        (1266,1268,1664,1666),(1268,1270,1665,1667),(1270,1286,1666,1668),
        (1286,1288,1665,1667),(1288,1290,1664,1666),(1290,1295,1663,1665),
        (1295,1297,1662,1664),(1297,1299,1660,1662),(1298,1300,1658,1660),
        (1300,1302,1654,1658),(1302,1305,1652,1654),(1305,1311,1651,1653),
        (1311,1316,1651,1652),(1316,1316,1648,1650),(1315,1315,1636,1647),
        (1315,1316,1635,1636),(1316,1316,1625,1634),(1314,1316,1623,1624),
        (1313,1314,1620,1623),(1313,1315,1618,1619)):
        for u in range(x,X+1):
            for v in range(z,Z+1):
                if (u,v) in ((1288,1664),(1295,1665),(1315,1635)):
                    continue
                b.set(u,68,v,PATH if v<1651 or (u+v)%4==0 else "andesite" if (u+2*v)%5 else "gravel")
                b.set(u,69,v,"air")
    # 山嘴处留土坡，断续露石。高度及石形按现有坡脚转折推排，不改水线。
    def crag(x,y,z,rows):
        for j,row in enumerate(rows):
            for i,c in enumerate(row):
                if c==".":
                    continue
                u,v=x+i,z+j
                for k in range(int(c)):
                    b.set(u,y+k,v,("tuff","andesite","stone","tuff","mossy_cobblestone")[(i+2*j+3*k)%5])
    crag(1259,69,1636,("..12.",".123.",".22..","..1.."))
    crag(1259,69,1645,(".122..","1223..",".132..",".21...","..1..."))
    crag(1185,69,1645,("..11.",".2321",".232.","..11."))
    crag(1186,69,1651,("121.",".321",".22.","..1."))
    # 图125月台以东乱石随岸分断，较高两层落在干地。旧码头栏和临水桩不动。
    crag(1254,67,1669,("12321..",".121221","....111"))
    crag(1261,67,1671,(".12...","1232..","..121."))
    # 样028-1东南山口。已有方亭两面踏步，山石沿亭东向南钩转，不截南点路。
    crag(1106,69,1717,("..2222",".12343","..2342","..1232","...122"))
    crag(1106,69,1724,("..12..",".1232.","123321",".1232.","..12.."))
    crag(1104,69,1730,("....22","...232","..1321","..21.."))
    crag(1100,68,1733,("..12.2","...121","....1."))
    # 绢本鸟影，与588图1及说明同看。收细瓶颈，起尾翎，不添可转机件。
    b.set(770,88,1824,"polished_andesite")
    b.set(770,89,1824,"andesite_wall")
    # 依早画作一瞬的朝向。铜色仅借作羽色，收短头部，尾端向上挑。
    b.set(769,90,1824,"waxed_cut_copper_stairs[facing=east,half=top]")
    b.set(769,91,1824,"waxed_cut_copper_slab")
    b.set(771,90,1824,"waxed_cut_copper_stairs[facing=west,half=top]")
    b.set(771,91,1824,"air")
    b.set(772,90,1824,"waxed_cut_copper_slab[type=top]")
    b.set(772,91,1824,"waxed_cut_copper_stairs[facing=east]")


def _pingan_north_return(b):
    """样028-5-1看廊、折屏与门口。按图125西侧南北两屋各自的进深收边。"""
    # 北屋前只有窄檐口，取原阶两翼补一格台唇，不向南越过1588铺路。
    for a,c in ((1248,1254),(1260,1266)):
        b.fill(a,69,1588,c,69,1588,STONE)
        b.fill(a+1,69,1587,c-1,69,1587,PATH)
    for x in (1248,1254,1260,1266):
        b.set(x,70,1588,"andesite")
        b.fill(x,71,1588,x,72,1588,"stripped_spruce_log")
        b.fill(x,73,1587,x,73,1588,"dark_oak_log[axis=z]")
        b.set(x,73,1589,"dark_oak_stairs[facing=north,half=top]")
    b.fill(1248,73,1588,1266,73,1588,"dark_oak_log[axis=x]")
    b.fill(1247,74,1588,1267,74,1588,TILE)
    b.fill(1247,74,1589,1267,74,1589,"deepslate_tile_slab")
    for x in (1247,1267):
        b.set(x,74,1588,"polished_deepslate")
        b.set(x,74,1589,"polished_deepslate_slab")
    # 角屏前的南墙口有分扇记号。明口沿用祖本，门扇作内收，不截断绕屏的东西路。
    for x in (1272,1276):
        b.set(x,69,1604,"andesite")
        b.fill(x,70,1604,x,73,1604,"stripped_spruce_log")
        b.fill(x,69,1603,x,73,1603,"spruce_planks")
        for y in (70,73):
            b.set(x,y,1603,"dark_oak_log[axis=z]")
        b.set(x,73,1605,"dark_oak_stairs[facing=north,half=top]")
    b.fill(1273,73,1604,1275,73,1604,"stripped_spruce_log[axis=x]")
    b.fill(1273,68,1604,1275,68,1604,EDGE)


def _heaven_court(b):
    """晚期总图山后值房院。西排相对各三间，东排顺南北，入口内转角屏。"""
    # 保留北侧原有过路和两桥接点。东道从墙外绕行，西边穿山小路接主楼后阶。
    _walk(b,(370,702),(370,685),(376.5,681),(376.5,673),(380,673))
    _walk(b,(364,674),(385,674),(385,680),(388,682),(388,690),(385,692),(393.5,692))  # 路沿止于 X1319，下一格便是慈云西桥木面。
    _walk(b,(382.5,688.5),(382.5,691),(385,692))
    _walk(b,(377.5,694),(381,694),(382.5,691))
    # 图125南门外路沿南排背墙外转西，绕山接楼西甬路。院址依样1203偏东，
    # 西折段从小庙后现有两石之间收回楼后路，弯折处为避石推排。
    for a,c,e,h in ((1245,1605,1275,1607),(1244,1603,1246,1606),
                    (1243,1602,1245,1604),(1242,1601,1244,1603),
                    (1226,1600,1243,1602),(1225,1601,1227,1603)):
        b.fill(a,68,c,e,68,h,PATH)
    for k in (1605,1607):
        b.fill(1247,68,k,1272,68,k,"andesite")
    for u,v in ((1274,1606),(1246,1606),(1243,1602),(1226,1602)):
        b.set(u,68,v,EDGE)
    # 山后值院。按图125南口内西折、再北折接相向两排。东房支路按原出入保留。
    b.fill(1256,68,1587,1258,68,1596,PATH)
    b.fill(1257,68,1589,1270,68,1591,PATH)
    b.fill(1268,68,1590,1270,68,1595,PATH)
    b.fill(1269,68,1593,1279,68,1595,PATH)
    b.fill(1278,68,1591,1282,68,1593,PATH)
    for a,c in ((1257,1590),(1269,1590),(1269,1594),(1279,1594)):
        b.set(a,68,c,EDGE)
    b.fill(1273,68,1601,1275,68,1605,PATH)
    wall(b,1247,69,1587,1247,1596)
    wall(b,1267,69,1579,1283,1579)
    wall(b,1267,69,1604,1271,1604)
    wall(b,1277,69,1604,1283,1604)
    # 门内一折，右侧通行。沿用样028-5-1转角屏门的做法，未从晚图强读门型。
    wall(b,1271,69,1603,1271,1599,height=4)
    wall(b,1271,69,1599,1276,1599,height=4)
    b.fill(1278,68,1592,1280,68,1601,PATH)
    b.fill(1275,68,1601,1280,68,1602,PATH)
    for i in (1271,1277):
        b.fill(i,69,1604,i,73,1604,POST)
    b.fill(1271,74,1604,1277,74,1604,BEAM)
    b.fill(1270,75,1603,1278,75,1605,TILE)
    b.fill(1270,76,1604,1278,76,1604,"polished_deepslate_slab")
    for j,d in ((1583,"s"),(1600,"n")):
        hall(b,1257,69,j,19,7,bays=3,style="service",base=1,roof="gable",facing=d,overhang=1)
        # 院外不开贯穿门，后三间槛墙同线。次间卧铺为值宿用途推拟。
        s=-1 if d=="s" else 1
        b.fill(1255,69,j+5*s,1259,69,j+5*s,"air")
        b.fill(1255,70,j+3*s,1259,70,j+3*s,WOOD)
        b.fill(1255,71,j+3*s,1259,72,j+3*s,PAPER)
        b.fill(1257,71,j+3*s,1257,72,j+3*s,BEAM)
        b.fill(1261,70,j-2,1265,70,j-1,WOOD)
        b.fill(1261,71,j-2,1264,71,j-1,"light_gray_carpet")
        b.fill(1265,71,j-2,1265,71,j-1,"spruce_slab")
        b.fill(1247,70,j-3*s,1247,72,j-3*s,"white_terracotta")
        b.fill(1267,70,j+3*s,1267,72,j+3*s,"white_terracotta")
    hall(b,1287,69,1592,25,7,bays=5,style="service",base=1,roof="gable",facing="w",overhang=1)
    b.fill(1283,70,1580,1283,72,1580,"white_terracotta")
    # 样1203与图125。五间近匀，端柱间24格，明间两侧各内收一格，
    # 前后柱、短隔与横梁同线，门和踏跺净三格。东背不贯穿。
    b.fill(1292,69,1590,1292,69,1594,"air")
    b.fill(1290,70,1591,1290,70,1593,WOOD)
    b.fill(1290,71,1591,1290,72,1593,PAPER)
    b.fill(1290,71,1592,1290,72,1592,BEAM)
    for old,j in ((1589,1590),(1595,1594)):
        b.set(1282,69,j,"air")
        b.set(1287,73,old,"air")  # 旧梁下的模板吊灯随旧梁撤掉
        b.fill(1285,74,old,1289,74,old,"air")
        b.fill(1284,74,j,1290,74,j,"dark_oak_log[axis=x]")
        # 檐下托木、两边挑头随柱移，次间窗过梁接到新柱边。
        for u,face in ((1283,"east"),(1291,"west")):
            b.set(u,73,old,"air")
            b.set(u,74,2*old-j,"air")
            b.set(u,73,j,f"dark_oak_stairs[facing={face},half=top]")
            b.set(u,74,j,WOOD)
            b.set(u,74,j-1,"dark_oak_stairs[facing=south,half=top]")
            b.set(u,74,j+1,"dark_oak_stairs[facing=north,half=top]")
        for u in (1284,1290):
            b.set(u,70,old,"stone_bricks")
            b.set(u,71,old,PAPER)
            b.set(u,72,old,WOOD)
            b.set(u,74,old,"dark_oak_log[axis=z]")
            b.set(u,70,j,"andesite")
            b.fill(u,71,j,u,72,j,"stripped_spruce_log")
        b.fill(1288,70,j,1289,73,j,WOOD)
        b.fill(1285,70,j,1285,73,j,BEAM)
        b.fill(1286,73,j,1287,73,j,BEAM)
    _pingan_north_return(b)
    _heaven_shrine(b,*P(370,699))


def _heaven_water_steps(b,x,z):
    """样028-5-1、表八及图76。月台前沿接码头，留原水边、九踏和西侧登船脚位。"""
    face=z+24
    # 出水的横面按残基照片分压面、错缝石身、趾石。水下不加一级，不延入后湖。
    def course(a,c,i,top):
        for h in range(64,top+1):
            if b.get(a,h,c)!=STONE:continue
            if h==64:
                mat="tuff" if i%5<2 else "stone"
            elif h==65:
                mat="stone" if (i+1)%7<4 else "andesite"
            else:
                # 近水长石用整块石面代砖纹，分缝取二至四格，深浅与接缝位置属推排。
                # 干湿交界较暗，浅色只断续出现在上部两皮，避免两翼成排斜纹。
                da=(i+(0,3,1,5)[h-66]+(2 if a<x else 0))%11
                mat="polished_andesite"
                if h<=67 and da in (0,1,2,6,7):
                    mat="stone"
                elif h>=68 and da<3:
                    mat="smooth_stone"
            b.set(a,h,c,mat)
    for s in (-1,1):
        # 中踏及西垂带下段保留行走层，端部小抵头随垂带收坡。
        u=x+5*s
        for i in range(6,16):
            course(x+i*s,face,i,69)
        for j in range(1,5):
            course(x+15*s,face-j,15+j,69)
        for j in (1,2,3,4,8,9):
            course(u,face+j,j,69)
        # 两档沿踏步退下。借原上望柱，露出的栏板压低半格，收头保留低垂带。
        b.set(u,71,face+1,"quartz_slab")
        b.set(u,70,face+2,"quartz_block")
        b.set(u,69,face+3,"chiseled_quartz_block")
        b.set(u,70,face+3,"quartz_slab")
        b.set(u,69,face+4,"quartz_stairs[facing=north]")
        b.set(u,68,face+8,"quartz_slab")
        # 两侧均以整面末石压住趾脚，末半格承面可放船，九踏宽度和水界不伸张。
        b.set(u,67,face+9,"polished_diorite")
    # 图76前端横向压面。九踏净宽及旧线所在的中列均不改。
    for i in (-4,-3,-2,-1,1,2,3,4):
        course(x+i,face+9,i,65)
        if abs(i)>=2:b.set(x+i,66,face+9,"polished_andesite_slab")
    # 图75侧岸在月台外贴柱础折回。落脚只取原岸干地，东侧留水凹，背侧不占甬路。
    for dx,dz,h,cap in (
        (-28,24,67,"stone_slab"),(-27,24,67,"andesite_stairs[facing=north]"),
        (-25,24,67,"stone_slab"),(-24,24,67,"andesite_stairs[facing=north]"),
        (-23,24,68,"tuff"),(-22,24,68,"stone_slab"),
        (-18,23,68,"andesite_stairs[facing=north]"),(-17,23,68,"stone_slab"),
        (-16,23,68,"tuff"),(16,21,68,"stone_slab"),(17,21,68,"andesite_stairs[facing=north]"),
        (18,22,68,"tuff"),(22,23,68,"stone_slab"),(23,24,68,"andesite_stairs[facing=north]"),
        (24,24,67,"stone_slab"),(26,25,67,"tuff"),(27,25,67,"andesite_stairs[facing=north]"),
        (28,26,67,"stone_slab")):
        a,c=x+dx,z+dz
        b.set(a,65,c,"tuff" if dx%3 else "stone")
        b.fill(a,66,c,a,h-1,c,"stone" if dx%4<2 else "andesite")
        b.set(a,h,c,cap)


def _heaven(b, early=False):
    _land(b,(362,694),(378,703))
    _land(b,(369,663),(386,678))
    if early:
        _walk(b,(370,702),(370,685),(376.5,681),(376.5,673),(380,673))
        _walk(b,(364,674),(385,674),(385,692),(393.5,692))  # 路沿止于 X1319，下一格便是慈云西桥木面。
        _range(b,(368,678),(368,664),(387,664),(387,678),(380,678),fence=True)
        _range(b,(368,678),(373,678),fence=True)
        _range(b,(373,678),(380,678),fence=True)
        _moon_gate(b,376.5,678)
        _hall(b,379,668,21,9,style="study")
        _hall(b,372,676,17,9)
        _hall(b,385,671,21,7,style="service",facing="w")
        _hall(b,372,668,17,7,style="service")
        _pav(b,375,685,7)
        _tree(b,379,674,44,"oak",8)
        for i in range(5):
            _rock(b,366+i*2,690+(i%2),5+i,i+30)
    else:
        _heaven_court(b)
    # 涵月楼，三大间重楼，东梢间留登楼梯，前月台三面栏板。
    if early:
        _hall(b,370,699,37,17,3,levels=2,base=2,h=8,inside=False,roof="xie")
        _water_wings(b)
    else:
        x,z = _hall(b,370,699,53,21,3,"garden","xie",levels=2,
                    base=2,h=9,inside=False,o=3)
        _heaven_lodging(b,x,z)
        _heaven_awning(b,x,z)
    x,z = P(370,699)
    if early:
        b.fill(x-25,61,z+12,x+25,69,z+20,STONE)
        b.fill(x-25,70,z+12,x+25,70,z+20,EDGE)
        start,end=21,27
    else:
        # 台明与月台分开量。月台出 18 尺，宽 47 尺，左右各五扇栏板。
        b.fill(x-28,61,z-12,x+28,69,z+12,STONE)
        for i in (-1,1):
            b.fill(x-28,70,z+12*i,x+28,70,z+12*i,EDGE)
            b.fill(x+28*i,70,z-12,x+28*i,70,z+12,EDGE)
            b.fill(x+16*i,69,z+13,x+18*i,69,z+14,EDGE)
        # 样028-5-1 后台明中段四踏，约九格带边，内宽七格。半级接后山甬路。
        for j in range(4):
            v=z-16+j
            h=69+j//2
            if h>69:b.fill(x-4,69,v,x+4,h-1,v,STONE)
            b.fill(x-3,h,v,x+3,h,v,EDGE if j%2 else "smooth_stone_slab")
            for i in (-4,4):
                b.set(x+i,h,v,"polished_andesite")
                if j%2:b.set(x+i,h+1,v,"polished_andesite_slab")
        start,end=12,24
    b.fill(x-15,61,z+start,x+15,69,z+end,STONE)
    b.fill(x-15,70,z+start,x+15,70,z+end,EDGE)
    b.fill(x-3,70,z+11,x+3,70,z+14,EDGE)
    for i in (-1,1):
        b.fill(x+15*i,71,z+start,x+15*i,71,z+end,"diorite_wall")
        b.fill(x+15*i,71,z+end,x+5*i,71,z+end,"diorite_wall")
        for j in range(5,16,2):
            b.set(x+i*j,71,z+end,"polished_diorite")
            b.set(x+i*j,72,z+end,"polished_diorite_slab")
    if early:
        # 乾隆中期水台通曲桥。按图123给两边曲桥留口，台缘与桥面高差半踏过渡。
        for side in (-1,1):
            b.fill(x+side*15,71,z+23,x+side*15,71,z+25,"air")
            b.fill(x+side*16,70,z+23,x+side*16,70,z+25,"spruce_slab")
    _dock(b,370,699+end/4,5,70)
    if not early:
        # 样 028-5-1 码头画九级，033-4 有十二踩。取九级，以半砖还原逐级落差。
        for j in range(1,10,2):
            b.fill(x-4,70-j//2,z+end+j,x+4,70-j//2,z+end+j,"smooth_stone_slab")
        # 样028-5-1 两侧垂带分段，表八录两档栏杆。下段与中踏相接。
        # 保留九级中踏和原登船位，垂带降半级处属可行走转译，非实测侧高。
        for side in (-1,1):
            u=x+side*5
            b.set(u,69,z+end+5,"air")
            b.set(u,68,z+end+5,"polished_diorite")
            b.set(u,68,z+end+8,"polished_diorite_slab")
        _heaven_shore(b,x,z)
        _heaven_water_steps(b,x,z)
    _view(b,"上下天光",370,705,71)


def _lanfen_returns162(b):
    """镂月开云北院，绢本第四景的抱厦、东西两翼南山与东段粉墙。"""
    jade = "stripped_warped_stem"
    # 抱厦明间是门，两边有横分的朱格窗。只分前脸，不横穿廊口。
    for lo, hi in ((1616, 1622), (1634, 1640)):
        for x in range(lo, hi + 1):
            if b.get(x, 73, 2052) == PAPER:
                b.set(x, 73, 2052, "mangrove_planks")
    for x in (1615, 1623, 1633, 1641):
        b.set(x, 70, 2055, "smooth_sandstone")
    for x in (1626, 1630):
        b.set(x, 70, 2052, "smooth_sandstone")

    # 西厢南墙止于山窗。原东面窗尾多出一格，伸到前卷南廊，退回山面。
    b.fill(1591, 70, 2081, 1591, 74, 2081, "air")
    for x in (1586, 1591):
        b.set(x, 69, 2082, EDGE)
        b.fill(x, 70, 2082, x, 74, 2082, jade)
        b.set(x, 75, 2082, "dark_oak_log")
    # 东楼上层南廊中宽边窄，绿柱在朱栏内侧。下层柱位随上层推拟。
    for x in (1668, 1676):
        for f in (70, 77):
            b.set(x, f - 1, 2083, EDGE)
            b.fill(x, f, 2083, x, f + 4, 2083, jade)
            b.set(x, f + 5, 2083, "dark_oak_log")
    # 东短墙止于楼柱南皮，原墙帽压占柱脚，保留相接处的灰瓦和柱下台石。
    b.set(1678, 69, 2083, EDGE)
    b.fill(1678, 70, 2083, 1678, 74, 2083, jade)
    # 绢本、水粉本、天津石印本均画东楼西南粉墙上的窄框，直落石脚。
    # 以东楼南檐作比尺。门位约在楼心以西十六格，门扇向内开启属推拟。
    for x in range(1641, 1678):
        b.set(x, 69, 2087, "cut_sandstone" if x % 5 in (0, 3) else "sandstone")
    b.fill(1656, 69, 2087, 1657, 71, 2087, "air")
    b.fill(1656, 68, 2087, 1657, 68, 2087, EDGE)
    b.fill(1655, 72, 2087, 1658, 72, 2087, "stripped_mangrove_log[axis=x]")
    for x, side in ((1655, "west"), (1658, "east")):
        b.fill(x, 69, 2087, x, 71, 2087, POST)
        b.fill(x, 69, 2086, x, 71, 2086, "mangrove_trapdoor[open=true,facing=" + side + "]")


def _lanfen_court(b):
    """后院依样 1704、1203 分两翼。北厅、两厢与南殿分属不同屋架。"""
    from timber import _Frame, _roof

    jade = "stripped_warped_stem"
    lime = "white_terracotta"
    # 房脚止在陆地。南口让开纪恩堂北面松石，山亭避开北路。
    b.land(1572,2053,1579,2087)
    b.land(1677,2054,1681,2087)
    b.land(1622,2004,1634,2014)
    # 后山亭的轮廓见两本画。只抬北路以内的坡肩，不另题亭额。
    for i in range(-8,9):
        for j in range(-6,9):
            d=abs(i)+abs(j)
            if d>11:
                continue
            h=2 if d<=8 and max(abs(i),abs(j))<=6 else 1
            x,z=1628+i,2009+j
            b.fill(x,68,z,x,68+h,z,"andesite")
            b.set(x,68+h,z,"grass_block" if d%4 else "stone")
    pavilion(b,1628,71,2009,9,sides=6,tile="gray")
    b.fill(1627,69,2014,1629,71,2017,"air")
    for step in range(3):
        z=2016-step
        b.fill(1627,68,z,1629,68+step,z,STONE)
        b.fill(1627,69+step,z,1629,69+step,z,"stone_brick_stairs[facing=north]")
    # 两侧折廊，西翼向东收，东翼从耳房折到楼的西北角。
    turns = (((1586,2040),(1586,2055),(1591,2055),(1591,2060)),
             ((1663,2040),(1663,2055),(1668,2055),(1668,2061)))
    for path in turns:
        for (x,z),(X,Z) in zip(path,path[1:]):
            gallery(b,x,69,z,X,Z,width=5)
            for u in range(x,X+1):
                for v in range(z,Z+1):
                    for i in (-2,2):
                        p,q = (u+i,v) if z!=Z else (u,v+i)
                        if b.get(p,70,q) and b.get(p,71,q):
                            b.fill(p,70,q,p,73,q,jade)
        for (x,z),(X,Z) in zip(path,path[1:]):
            b.fill(x-1,70,z-1,X+1,73,Z+1,"air")

    def base(x,z,X,Z):
        b.fill(x-1,69,z-1,X+1,69,Z+1,EDGE)
        b.fill(x,69,z,X,69,Z,PATH)
    def cap(x,z,X,Z,E,axes,side=False,hip=False,green=False):
        # 卷棚两坡。西厢两卷并列，楼用歇山回水。
        ox,oz=(x+X)//2,(z+Z)//2
        t=_Frame(b,ox,oz,"w" if side else "s")
        r,d=(Z-z,X-x) if side else (X-x,Z-z)
        _roof(t,E,r+1,d+1,2 if hip else 1,"juan_xie" if hip else "juan",
              "gray","study" if green else "garden",[i-(oz if side else ox) for i in axes])
    def rack(x,z,X,Z,f,E,cols,green=False):
        # 檐枋与梁，柱位按地样读格，不从透视图匀分。
        wood=jade if green else POST
        for y,mat in ((E-2,TEAL),(E-1,BEAM)):
            for a in (x,X):
                b.fill(a,y,z,a,y,Z,mat)
            for v in (z,Z):
                b.fill(x,y,v,X,y,v,mat)
        for a,v in cols:
            b.fill(a,f,v,a,E-2,v,wood)
            b.set(a,E-1,v,"dark_oak_log")
            b.set(a,f-1,v,EDGE)
    def joinery(a,c,q,f,E,side=False,door=None,solid=False):
        # 朱棂浅窗心，砖裙墙。过门示开启，中缝留三格，扇收在门侧。
        def bar(i,y,Y,mat):
            u,v=(q,i) if side else (i,q)
            b.fill(u,y,v,u,Y,v,mat)
        for i in range(a,c+1):
            if i in (a,c) or (door is not None and abs(i-door)==2):
                bar(i,f,E-2,POST)
            elif door is not None and abs(i-door)<2:
                bar(i,f,E-3,"air")
                bar(i,E-2,E-2,"stripped_mangrove_log[axis="+("z" if side else "x")+"]")
            elif solid:
                bar(i,f,f,STONE)
                bar(i,f+1,E-2,lime)
            else:
                bar(i,f,f,STONE)
                bar(i,f+1,f+1,"mangrove_planks")
                bar(i,f+2,E-3,POST if min(i-a,c-i)==3 and c-a>=8 and door is None else PAPER)
                bar(i,E-2,E-2,RAIL)
        b.fill(q if side else a,E-1,a if side else q,q if side else c,E-1,c if side else q,BEAM)
    def lamp(x,y,z):
        b.set(x,y,z,BEAM)
        b.set(x,y-1,z,"lantern[hanging=true]")

    # 西界的南北两列依样 1704 取五、三格，交接处北列内退。
    # 样 1203 同处仍见折线，极北横短段内格不清，止于北山前。
    for x,rows in ((1559,(2031,2036,2041,2046,2051,2056)),(1563,(2019,2023,2027,2031))):
        z,Z=rows[0],rows[-1]
        X=x+6
        base(x,z,X,Z)
        joinery(z,Z,x,70,76,True,2034 if x==1559 else None,True)
        for v in (z,Z):
            joinery(x,X,v,70,76,solid=True)
        rack(x,z,X,Z,70,76,[(a,v) for a in (x,X) for v in rows],True)
        cap(x,z,X,Z,76,rows,True,False,True)
    b.fill(1565,70,2031,1565,74,2031,jade)
    b.fill(1564,70,2031,1564,73,2031,"air")
    b.fill(1566,70,2031,1567,73,2031,"air")
    b.fill(1557,69,2033,1557,69,2035,"stone_brick_stairs[facing=east]")
    b.fill(1567,69,2047,1567,69,2049,"stone_brick_stairs[facing=west]")
    b.fill(1571,69,2024,1571,69,2026,"stone_brick_stairs[facing=west]")
    b.fill(1563,75,2031,1569,75,2031,BEAM)
    lamp(1564,75,2031)

    # 左右耳房取西三格、东两格，两侧共用正宇山墙。后檐齐平。
    for axes,gate_x in (((1582,1590,1597,1606),1586),((1650,1658,1668),1663)):
        x,X=axes[0],axes[-1]
        base(x,2029,X,2041)
        for a,c in zip(axes,axes[1:]):
            joinery(a,c,2029,70,76)
            joinery(a,c,2040,70,76,door=gate_x if a<gate_x<c else None)
        for u in (x,X):
            joinery(2029,2041,u,70,76,True,solid=True)
        rack(x,2029,X,2041,70,76,[(u,v) for u in axes for v in (2029,2041)])
        cap(x,2029,X,2041,76,axes)
        b.fill(x,75,2035,X,75,2035,BEAM)
        lamp(gate_x,75,2035)

    axes=(1606,1615,1623,1633,1641,1650)
    base(1606,2029,1650,2043)
    base(1615,2043,1641,2055)
    for a,c in zip(axes,axes[1:]):
        joinery(a,c,2029,70,79,door=1628 if a==1623 else None)
        if a in (1606,1641):
            joinery(a,c,2043,70,79)
        else:
            joinery(a,c,2052,70,77,door=1628 if a==1623 else None)
            b.fill(a,76,2043,c,76,2043,TEAL)
    for u in (1606,1650):
        joinery(2029,2043,u,70,79,True,2035,True)
        b.fill(u,70,2041,u,77,2041,POST)
    for u in (1615,1641):
        joinery(2043,2052,u,70,77,True)
        b.fill(u,70,2052,u,75,2052,POST)
    for u in (1626,1630):
        b.fill(u,70,2053,u,74,2053,
               "mangrove_trapdoor[open=true,facing="+("west" if u==1626 else "east")+"]")
    for u in axes:
        b.fill(u,78,2029,u,78,2043,BEAM)
    for u in axes[1:-1]:
        b.fill(u,76,2043,u,76,2055,BEAM)
    rack(1606,2029,1650,2043,70,79,[(u,v) for u in axes for v in (2029,2043)])
    rack(1615,2043,1641,2055,70,77,[(u,v) for u in axes[1:-1] for v in (2043,2055)])
    cap(1615,2043,1641,2055,77,axes[1:-1],hip=True)
    cap(1606,2029,1650,2043,79,axes)
    for u in (1615,1641):
        lamp(u,78,2035)
    b.fill(1623,76,2046,1633,76,2046,BEAM)
    for u in (1625,1631):
        lamp(u,76,2046)
    for u in (1623,1633):
        lamp(u,76,2054)
    b.fill(1624,69,2057,1632,69,2057,"stone_brick_stairs[facing=north]")
    b.fill(1625,69,2027,1631,69,2027,"stone_brick_stairs[facing=south]")
    # 画上的格屏只取镂空界面，保留两厢出入，不推作实体房。
    for x,X in ((1596,1614),(1642,1662)):
        for u in range(x,X+1):
            end=u in (x,X) or (u-x)%5==0
            b.set(u,69,2055,STONE)
            b.fill(u,70,2055,u,72,2055,jade if end else "warped_fence")
            b.set(u,73,2055,"warped_slab")

    # 养素书屋一组。两卷一深一浅，前卷向东开门，南山一扇独窗。
    base(1574,2060,1594,2082)
    rows=(2060,2067,2075,2082)
    for a,c in zip(rows,rows[1:]):
        joinery(a,c,1574,70,77,True,solid=True)
        joinery(a,c,1591,70,76,True,2071 if a==2067 else None)
    for x,X,E in ((1574,1584,77),(1584,1594,76)):
        joinery(x,X,2060,70,E,door=1590 if x==1584 else None,solid=True)
        joinery(x,X,2080,70,E,solid=True)
        b.fill(x,75,2071,X,75,2071,BEAM)
        rack(x,2060,X,2082,70,E,[(a,v) for a in (x,X) for v in rows],True)
        cap(x,2060,X,2082,E,rows,True,x==1584,True)
    b.fill(1585,70,2080,1591,74,2080,lime)
    joinery(1586,1590,2080,70,76)
    b.fill(1591,70,2080,1591,74,2080,POST)
    b.fill(1592,70,2080,1593,74,2080,"air")
    b.fill(1592,70,2060,1593,73,2060,"air")
    lamp(1581,75,2071)
    b.fill(1596,69,2069,1596,69,2073,"stone_brick_stairs[facing=west]")

    # 栖云楼安在东耳房以南。两层通檐，楼板外挑，南山开窗而非封墙。
    rows=(2061,2068,2076,2083)
    base(1666,2061,1678,2083)
    b.fill(1665,75,2060,1679,75,2084,"mangrove_slab[type=top]")
    b.fill(1665,76,2060,1679,76,2084,EDGE)
    b.fill(1667,76,2062,1677,76,2082,WOOD)
    for v in (2060,2084):
        b.fill(1665,77,v,1679,77,v,RAIL)
    for a in (1665,1679):
        b.fill(a,77,2060,a,77,2084,RAIL)
    for f,E in ((70,76),(77,83)):
        for a,c in zip(rows,rows[1:]):
            j,k=max(2063,a),min(2080,c)
            joinery(j,k,1669,f,E,True,2072 if a==2068 else None)
            joinery(j,k,1676,f,E,True)
        joinery(1669,1676,2063,f,E,solid=True)
        joinery(1669,1676,2080,f,E,solid=True)
        joinery(1670,1675,2080,f,E)
        for a in (1666,1678):
            for v in rows:
                b.fill(a,f,v,a,E-1,v,jade)
                b.set(a,f-1,v,EDGE)
        rack(1666,2061,1678,2083,f,E,[(a,v) for a in (1666,1678) for v in rows],True)
        b.fill(1666,E-1,2072,1678,E-1,2072,BEAM)
        lamp(1672,E-1,2072)
    cap(1666,2061,1678,2083,83,rows,True,True,True)
    # 内梯在东北。南山及东西两边仍有连续的外廊，不以游线推定旧梯向。
    b.fill(1671,70,2063,1674,73,2063,"air")
    b.fill(1667,70,2060,1669,73,2062,"air")
    b.fill(1673,75,2065,1674,76,2070,"air")
    for i in range(7):
        if i:
            b.fill(1673,69+i,2064+i,1674,69+i,2064+i,WOOD)
        b.fill(1673,70+i,2064+i,1674,70+i,2064+i,"spruce_stairs[facing=south]")
    # 梯梁两侧收边，净宽仍为两格。
    for i in range(6):
        for a in (1672,1675):
            b.set(a,70+i,2064+i,BEAM)
            b.set(a,71+i,2064+i,RAIL)
    for a in (1672,1675):
        b.fill(a,77,2064,a,77,2070,RAIL)
    b.fill(1673,77,2064,1674,77,2064,RAIL)
    b.fill(1664,69,2070,1664,69,2074,"stone_brick_stairs[facing=east]")
    # 两翼前端向松院收口，给正中和两侧折入留道。
    for x,X in ((1574,1616),(1640,1678)):
        wall(b,x,69,2087,X,2087,height=4)
    for x in (1574,1678):
        wall(b,x,69,2083,x,2087,height=4)


def _peonies(b):
    # 镂月开云。楠木柱色、二色檐瓦、松与牡丹圃。
    _land(b,(459,793),(483,811))
    _land(b,(463,813),(479,830))
    _walk(b,(471,833),(471,792),r=2)
    _plot(b,(463,805.75),(480,806.25))
    _lanfen_court(b)
    _lanfen_returns162(b)
    for i in (-1,1):
        _tree(b,471+5*i,804,14+i,"cherry",9)
        _tree(b,471+6*i,811,18+i,"spruce",14)
        _tree(b,471+3*i,813,20+i,"spruce",11)
    x,z = _hall(b,471,820,31,17,3,"study","xie",tile="blue",inside=False,base=3,h=9,o=3)
    # 南北檐口的蓝边保留，瓦心用灰瓦。浅色楠木由去皮丛林木表达。
    for i in range(-18,19):
        for j in range(-11,12):
            for y in range(72,92):
                st=b.get(x+i,y,z+j)
                if st in ("stripped_dark_oak_log","stripped_warped_stem"):
                    b.set(x+i,y,z+j,"stripped_jungle_log")
                elif abs(i)<=16 and abs(j)<=9 and y>=80 and st:
                    b.set(x+i,y,z+j,st.replace("warped_planks",TILE).replace("warped_slab","deepslate_tile_slab"))
    # 靠两山续檐廊，端部让开南北檐口。
    for i in (-1,1):
        b.fill(x+i*16,70,z-8,x+i*18,70,z+8,STONE)
        b.fill(x+i*16,71,z-8,x+i*18,71,z+8,WOOD)
        for j in (-8,0,8):
            b.fill(x+i*17,72,z+j,x+i*17,79,z+j,"stripped_jungle_log")
        b.fill(x+i*17,79,z-8,x+i*17,79,z+8,BEAM)
    # 卷570第28页，乾隆所题在殿内。
    _tablet(b,x,78,z-6,"紀恩堂")
    _table(b,x-10,72,z,"bloom")
    _table(b,x+10,72,z,"tea")
    for i in (-1,1):
        _partition(b,x+i*6,72,z,7,moon=True)
    for a in (-1,1):
        for row in range(4):
            for col in range(9):
                xx,zz=x+a*(5+col*3),z+15+row*4
                if col==8 and row>1:
                    continue
                b.fill(xx-1,68,zz-1,xx+1,68,zz+1,"grass_block")
                for k in (-1,1):
                    b.set(xx+k,69,zz,"peony[half=lower]")
                    b.set(xx+k,70,zz,"peony[half=upper]")
                b.set(xx,69,zz+1,"pink_petals[flower_amount=4]")
        _rock(b,471+8*a,825,6)
    _view(b,"镂月开云",471,827.5)


def _wufu_pierced_walls(b):
    """绢本第五景。阁到西耳院可辨七窗，东墙五窗外树后又见一框。"""
    # 两墙仍止于原来的折角。收分到三格高，浅赭窗框、朱棂和石脚取画意。
    # 每窗由上至下三行，左右斜肩用相背半阶。窗数仅据早画，晚期未详。
    pane = {
        '.': 'white_terracotta',
        'o': RAIL,
        't': 'polished_granite_slab[type=top]',
        'b': 'polished_granite_slab[type=bottom]',
        'L': 'polished_granite_stairs[half=top,facing=west]',
        'R': 'polished_granite_stairs[half=top,facing=east]',
        'l': 'polished_granite_stairs[half=bottom,facing=west]',
        'r': 'polished_granite_stairs[half=bottom,facing=east]',
    }
    # 自西向东，绢本左墙的十字、联菱、花瓣、扇、八角、斜方与云头。
    west = (('.o.','ooo','.o.'), ('t.t','ooo','b.b'), ('LoR','ooo','.o.'), ('ttt','ooo','lbr'),
            ('LtR','ooo','lbr'), ('.tR','ooo','lb.'), ('.t.','ooo','bbb'))
    # 东段较短。树干后仅露一部分，取窄格，东端方窗不过转角。
    east = (('.t.','ooo','bbb'), ('LR','oo','lr'), ('.o.','ooo','bbb'), ('..R','ooo','lbr'),
            ('LoR','ooo','.o.'), ('tt','oo','bb'))
    for a,c,x,windows in ((1575,1602,1576,west),(1677,1697,1677,east)):
        # 旧矮墙瓦心已被花窗覆盖，内外两条半瓦仍横穿窗头。
        # 只收本段旧帽的挑出部分，留住接耳院的低墙檐和转角。
        for z in (1795,1797):
            for u in range(a,c+1):
                if b.get(u,73,z) == 'deepslate_tile_slab':
                    b.set(u,73,z,'air')
        for j in range(a,c+1):
            b.set(j,69,1796,'sandstone' if (j-a)%5 in (0,3) else 'cut_sandstone')
        b.fill(a,70,1796,c,74,1796,'white_terracotta')
        b.fill(a,75,1795,c,75,1797,'deepslate_tile_slab')
        b.fill(a,75,1796,c,75,1796,TILE)
        for motif in windows:
            for y,row in zip((73,72,71),motif):
                for dx,key in enumerate(row):
                    b.set(x+dx,y,1796,pane[key])
            x += len(motif[0])+1


def _terrace_steps(b):
    # 乾隆绢本南面阶身约占台宽四成，净石级略过三成。高差沿用两层楼板。
    x,z=1564,1811
    b.fill(x-3,79,z,x+3,82,z,"air")
    for j in range(10):
        b.fill(x-3,68,z+j,x+3,77-j,z+j,STONE)
        b.fill(x-3,78-j,z+j,x+3,78-j,z+j,"polished_diorite_stairs[facing=north]")
        for s in (-1,1):
            a=x+s*4
            b.fill(a,68,z+j,a,78-j,z+j,STONE)
            b.set(a,69,z+j,EDGE)
            b.set(a,78-j,z+j,EDGE)
            if j:b.set(a,79-j,z+j,"smooth_quartz_slab")
    # 绢本东侧见浅色券缘，刻本此处无券。西出口和全通的券腹从旧稿，均推定。
    b.fill(x-4,69,z+1,x+4,72,z+3,"air")
    b.fill(x-4,73,z+2,x+4,73,z+2,"air")
    b.fill(x-4,74,z+2,x+4,74,z+2,EDGE)
    for k,face in ((1,"north"),(3,"south")):
        b.fill(x-4,73,z+k,x+4,73,z+k,
               "quartz_stairs[half=top,facing="+face+"]")
    for a in (x-4,x+4):
        for k in (0,4):
            b.fill(a,69,z+k,a,73,z+k,EDGE)
    b.fill(x-6,68,z+1,x+6,68,z+3,PATH)
    # 绢本阶顶收在栏端，两道垂带顺坡压平。侧墙底浅色台明过角接阶脚。
    # 台明出沿用半板示意，东面画至门前，西面照推。券腹和南端干地不动。
    for s in (-1,1):
        a=x+4*s
        b.fill(x+8*s,69,1800,x+8*s,69,1810,EDGE)
        b.fill(x+5*s,69,1810,x+8*s,69,1810,EDGE)
        b.fill(x+9*s,69,1800,x+9*s,69,1811,"smooth_stone_slab")
        b.fill(x+5*s,69,1811,x+8*s,69,1811,"smooth_stone_slab")
        for r in (4,9):b.set(x+r*s,79,z,"dark_oak_fence")
        b.fill(a,68,z+10,a+s,68,z+10,EDGE)
        b.set(a,69,z+10,"smooth_stone_slab")
    b.fill(x-4,68,z+10,x+4,68,z+10,EDGE)


def _terrace_return182(b):
    """绢本第五景东门前外柱、楼沿短折和阶下浅色石脚。西面仅作台明收边。"""
    # 旧花窗墙帽伸进东门北肩，门前的矮挑瓦收回墙心，墙北及花窗原位不动。
    b.fill(1573,73,1797,1574,73,1797,"air")
    # 东门两列踏步不动。北柱沿用 (1574,1796)，南柱落在向外的台角。
    b.fill(1573,69,1800,1574,69,1800,STONE)
    b.fill(1573,70,1800,1574,70,1800,EDGE)
    b.set(1574,71,1800,EDGE)
    b.fill(1574,72,1800,1574,75,1800,"stripped_warped_stem")
    b.fill(1573,76,1800,1574,76,1800,"dark_prismarine")
    b.fill(1574,76,1797,1574,76,1799,"dark_prismarine_slab[type=top]")
    b.fill(1574,77,1797,1574,77,1800,"dark_oak_log[axis=z]")
    for z in (1797,1800):
        b.set(1573,77,z,"dark_oak_log[axis=x]")
    # 门口上层原直栏折出一格。上层梯井北栏退到洞沿，隔开井口，给栏折让出两格入口。
    b.fill(1574,78,1798,1574,78,1800,EDGE)
    b.fill(1573,79,1797,1573,79,1799,"air")
    b.fill(1574,79,1797,1574,79,1800,"warped_fence")
    b.fill(1570,79,1798,1571,79,1798,"air")
    b.set(1570,79,1799,"warped_fence")
    b.fill(1571,79,1799,1571,79,1802,"warped_fence")
    # 阶侧浅石脚到券南颊即停。上沿下半道依两侧墙承托，不压券腹。
    for s in (-1,1):
        a=1564+5*s
        b.fill(a,69,1815,a,69,1820,"smooth_stone_slab")
        x=1564+9*s
        b.fill(x,77,1801,x,77,1810,"smooth_stone_slab[type=top]")
        b.fill(a,77,1811,x,77,1811,"smooth_stone_slab[type=top]")
        for z in (1803,1809):
            b.set(x,77,z,"dark_oak_log[axis=x]")
        b.set(x,77,1810,EDGE)
    # 西侧过门上旧挑板下按柱线收头，不照搬东侧的外柱和栏折。
    b.fill(1555,77,1797,1555,77,1800,"dark_oak_log[axis=z]")
    b.set(1554,77,1797,"dark_oak_log[axis=x]")


def _terrace_side(b,x,s):
    # 绢本东面自南而北为砖墙、分上下心的格窗、退后的门。西面相应设门属推拟。
    a=x+s*8
    b.fill(a,71,1800,a,76,1810,STONE)
    b.fill(a,77,1797,a,77,1810,BEAM)
    b.fill(a,71,1798,a,75,1799,"air")
    b.fill(a,76,1798,a,76,1799,TEAL)
    for k in (1797,1800):
        b.fill(a,71,k,a,76,k,"stripped_warped_stem")
    for k in range(1801,1806):
        b.set(a,72,k,TEAL)
        b.fill(a,73,k,a,76,k,POST if k==1803 else PAPER)
        b.set(a,75,k,"mangrove_planks")
    # 门扇沿内侧收拢，留门口两格可进折梯下。外踏跺在下檐阴影中。
    b.set(a-s,71,1798,"mangrove_trapdoor[facing=south,open=true]")
    b.set(a-s,72,1798,"mangrove_trapdoor[facing=south,open=true]")
    b.set(a-s,73,1798,"spruce_trapdoor[facing=south,open=true]")
    for j in (9,10):
        if j==9:b.fill(x+j*s,69,1798,x+j*s,69,1799,STONE)
        b.fill(x+j*s,79-j,1798,x+j*s,79-j,1799,
               "stone_brick_stairs[facing="+("west" if s>0 else "east")+"]")


def _picture_face(b,x,z,f,axes,*,side=False,opening=False,bar=False,court=False):
    # 西楼群内檐。下檐砖槛、二层木裙，按绢本及图 52 的横格与四扇组转译。
    def put(a,t,h,k,m):
        if side:b.fill(x,h,z+a,x,k,z+t,m)
        else:b.fill(x+a,h,z,x+t,k,z,m)
    for a,t in zip(axes,axes[1:]):
        door=opening and a<0<t
        n=(a+t)//2
        put(a+1,t-1,f,f+1,STONE if f==71 and not door else "stripped_spruce_wood"
            if not door else "mangrove_planks")
        put(a+1,t-1,f+2,f+4,PAPER)
        # 图52院侧梢间三扇、次间四扇，窗上各有横披。背面无同样立面可据。
        # 朗吟阁窄次间只容一道立棂，旧式三棂会把窗、眉窗一同塞实。
        narrow=t-a==4
        if court and not door:
            outer=a==axes[0] or t==axes[-1]
            bars=(n-1,n+1) if outer else (n-2,n,n+2)
            put(a+1,t-1,f+5,f+5,"birch_trapdoor[open=true,facing=south]")
        else:
            bars=(n,) if narrow else (n,(a+n)//2,t-(n-a)//2)
            if t-a>=6:
                put(a+1,t-1,f+3,f+3,"spruce_slab[type=top]")
            put(a+1,t-1,f+5,f+5,"dark_oak_fence")
        for k in bars:
            if a<k<t:
                put(k,k,f+2,f+4,BEAM)
                put(k,k,f+5,f+5,TEAL)
        if door:
            for k in (-2,2):
                put(k,k,f,f+4,"mangrove_planks")
                put(k,k,f+2,f+3,PAPER)
            put(-1,1,f,f+4,"air")
        if bar:
            put(a+1,t-1,f+7,f+8,"dark_oak_log[axis="+("z" if side else "x")+"]")
            put(a+1,t-1,f+9,f+9,TEAL)
            put(a+1,t-1,f+10,f+11,PAPER)
            if narrow:
                put(n,n,f+10,f+11,BEAM)
            else:
                for k in (n,a+1,t-1):
                    put(k,k,f+10,f+11,"spruce_fence")
            put(a+1,t-1,f+12,f+12,TEAL)
    put(axes[0],axes[-1],f+6,f+6,BEAM)
    for k in axes:
        put(k,k,f,f+(12 if bar else 6),"stripped_warped_stem")
        put(k,k,f+5,f+5,TEAL)
        if bar:put(k,k,f+9,f+9,BEAM)


def _picture_porch(b,x,z,w,d,xs,zs):
    # 外周柱与二层腰栏，外侧加挑板。内外柱心差已含在总进深内。
    b.fill(x-w-1,69,z-d-1,x+w+1,69,z+d+1,STONE)
    b.fill(x-w-1,70,z-d-1,x+w+1,70,z+d+1,EDGE)
    b.fill(x-w,70,z-d,x+w,70,z+d,PATH)
    b.fill(x-w-1,78,z-d-1,x+w+1,78,z+d+1,EDGE)
    b.fill(x-w,78,z-d,x+w,78,z+d,WOOD)
    for s in (-1,1):
        for y in (71,79):
            b.fill(x-w,y+6,z+s*d,x+w,y+6,z+s*d,BEAM)
            b.fill(x+s*w,y+6,z-d,x+s*w,y+6,z+d,BEAM)
        b.fill(x-w,79,z+s*d,x+w,79,z+s*d,"warped_fence")
        b.fill(x+s*w,79,z-d,x+s*w,79,z+d,"warped_fence")
        for u,v in [(x+i,z+s*d)for i in xs]+[(x+s*w,z+j)for j in zs]:
            for y in (71,79):
                b.fill(u,y,v,u,y+5,v,"stripped_warped_stem")
                b.set(u,y+5,v,TEAL)
                if y==71:b.set(u,y,v,EDGE)
                if abs(u-x)<w:
                    b.fill(u-1,y+5,v,u+1,y+5,v,TEAL)
                    b.set(u,y+6,v+s,"dark_prismarine_stairs[half=top,facing="+("north" if s>0 else "south")+"]")
                if abs(v-z)<d:
                    b.fill(u,y+5,v-1,u,y+5,v+1,TEAL)
        for h in (76,84):
            for a,c in zip(xs,xs[1:]):
                if c-a<6 or a<0<c:continue
                b.fill(x+a+2,h,z+s*d,x+c-2,h,z+s*d,"dark_prismarine_slab[type=top]")
                b.set(x+(a+c)//2,h,z+s*d,"yellow_terracotta")
    for u in xs[1:-1]:
        b.fill(x+u,77,z-d,x+u,77,z+d,BEAM)
        b.fill(x+u,85,z-d,x+u,85,z+d,BEAM)


def _picture_eaves(b,x,z,w,d,axes,e):
    # 歇山卷棚上盖、明窗层与下层围檐。上下檐之间透光，不添第三层楼板。
    from timber import _Frame,_roof
    for i in range(-w-6,w+7):
        for j in range(-d-6,d+7):
            u,v=abs(i)-w,abs(j)-d
            r=max(u,v)
            if r<=0:continue
            h=(0,4,3,2,1,1,0)[r]
            if min(u,v)>=4:h+=min(u,v)-3
            y=86+h//2
            b.set(x+i,y,z+j,"deepslate_tile_slab" if h%2==0 else TILE)
            if h>0 or min(u,v)==r:
                b.set(x+i,y-1,z+j,"polished_deepslate" if u==v else TILE)
    for s in (-1,1):
        b.fill(x-w,e-1,z+s*d,x+w,e-1,z+s*d,BEAM)
        b.fill(x+s*w,e-1,z-d,x+s*w,e-1,z+d,BEAM)
    for i in axes:
        b.fill(x+i,e-1,z-d,x+i,e-1,z+d,BEAM)
    # 据图 53 明窗与举架的关系，在两侧金柱位置以上露出短柱、递收的梁。
    for i in axes[1:-1]:
        for s in (-1,1):
            u=x+i
            b.fill(u,86,z+s*d,u,e-1,z+s*d,"stripped_warped_stem")
            b.fill(u,e,z+s*(d-3),u,e+1,z+s*(d-3),BEAM)
            b.fill(u,e+2,z,u,e+2,z+s*(d-3),"spruce_log[axis=z]")
            b.fill(u,e+3,z+s*2,u,e+4,z+s*2,BEAM)
            b.fill(u,e+4,z,u,e+4,z+s*2,"spruce_log[axis=z]")
    _roof(_Frame(b,x,z,"s"),e,2*w+1,2*d+1,3,"juan_xie","gray","study",axes)


def _painting_north(b):
    # 样1704、043-3、1196、1203和绢本合看。楼在阁北，五间沿西界纵列。
    # 图54无指北，以下先按正视图立架，面向庭院转入。图左梯口随之落南端。
    from timber import _Frame
    t=_Frame(b,1564,1740,"e")
    h=B()
    xs=(-21,-13,-5,5,13,21)
    zs=(-11,-4,3,10)
    _picture_porch(h,0,0,24,14,(-24,*xs,24),(-14,*zs,14))
    # 内外柱距分别42×21与48×28。下层通铺长砖，楼面留木板。
    h.fill(-20,70,-10,20,70,9,STONE)
    for y in (71,79):
        _picture_face(h,0,-11,y,xs,bar=y==79)
        _picture_face(h,0,10,y,xs,opening=True,bar=y==79,court=True)
        for s in (-1,1):
            _picture_face(h,s*21,0,y,zs,side=True,bar=y==79)
            # 图53剖面所见尽端每层十四扇，上下格心分列。依原柱位归五、四、五，
            # 另一山同式属推拟。只改尽端，不据剖面在通间内再排一道。
            leaf="birch_trapdoor[facing="+("east" if s>0 else "west")+",open=true]"
            for left,skip in zip(zs,((3,),(2,5),(4,))):
                for offset in range(1,7):
                    v=left+offset
                    h.fill(s*21,y,v,s*21,y+5,v,BEAM)
                    if offset in skip:continue
                    h.set(s*21,y+1,v,"stripped_spruce_wood")
                    h.set(s*21,y+2,v,leaf)
                    h.set(s*21,y+3,v,"spruce_trapdoor[facing="+("east" if s>0 else "west")+",open=true]")
                    h.set(s*21,y+4,v,leaf)
            # 明间收扇，深色抹头下各留一段裙板。中缝净宽三格。
            for u,v in ((2,10),(2,9),(3,9),(4,10)):
                h.fill(u*s,y,v,u*s,y+4,v,"mangrove_planks")
                if v==10 or u==3:h.set(u*s,y+1,v,"stripped_spruce_wood")
                pane=u==3 or v==10 and u==2
                h.fill(u*s,y+2,v,u*s,y+4,v,PAPER if pane else "mangrove_trapdoor[open=true,facing=south]")
                if pane:h.set(u*s,y+3,v,"mangrove_slab[type=top]")
            h.fill(2*s,y+5,10,4*s,y+5,10,BEAM)
        # 南山外周廊开口通阁，保持内檐尽端槅扇及东面的腰栏。
        h.fill(-25,y,-1,-24,y+4,1,"air")
        h.fill(-25,y-1,-1,-24,y-1,1,PATH if y==71 else WOOD)
    # 图54左半下层平面。室内外均铺砖，外柱方础落在砖间，南廊收边不升阶。
    h.fill(-24,70,-14,24,70,-12,STONE)
    h.fill(-24,70,11,24,70,14,STONE)
    for s in (-1,1):
        h.fill(s*24,70,-11,s*22,70,10,STONE)
        for u in (-24,*xs,24):h.set(u,70,s*14,EDGE)
        for v in zs:h.set(s*24,70,v,EDGE)
    h.fill(-24,70,-1,-24,70,1,PATH)
    # 图52楼板下密排的垂饰，图53廊下短托。用隔格木构概括，保留柱上青枋。
    for u in range(-22,23,2):
        h.fill(u,77,11,u,77,13,"spruce_log[axis=z]")
        if abs(u) in (4,6):continue  # 明间两柱上方的横枋各让一格
        h.set(u,77,15,"spruce_stairs[half=top,facing=north]")
    # 仅院内明间前见阶。台阶两旁垂带与图52、54同宽收头。
    for i in (0,1):
        h.fill(-4,70-i,15+i,4,70-i,15+i,"stone_brick_stairs[facing=north]")
        for s in (-1,1):
            h.fill(s*5,69,15+i,s*5,70-i,15+i,EDGE)
            h.set(s*5,71-i,15+i,"smooth_stone_slab")
    # 图52、53上下两檐间一周横窗。奇数进深的屋面合去正中一列，檐口贴柱。
    roof=B()
    _picture_eaves(roof,0,0,21,11,xs,94)
    for i in (-21,21):h.fill(i,92,-11,i,92,10,BEAM)
    for j in (-11,10):h.fill(-21,92,j,21,92,j,BEAM)
    # 立、剖面比尺所示高约35至36格。上檐口不动，在举折与脊下各起一格。
    for (u,y,v),mat in roof.blocks.items():
        if v==-1:continue
        k=v-(v>=0)
        top=y+(y>=97)+(y>=99)
        if y in (97,99) and roof.get(u,y-1,v):
            h.set(u,top-1,k,TILE if "deepslate" in mat else mat)
        h.set(u,top,k,mat)
    # 明窗下的横梁和两层回廊随纵列转向。梯首、梯宽照图54，上半段续直为拟。
    for i in range(8):
        v=6-i
        h.fill(-20,71+i,v,-18,71+i,v,"spruce_stairs[facing=north]")
        if i:h.fill(-20,70+i,v,-18,70+i,v,"dark_oak_stairs[half=top,facing=south]")
        h.fill(-20,72+i,v,-18,min(81,74+i),v,"air")
        # 图54梯边连续。木边梁随踏步升起，到上口接楼板，截面为推拟。
        if i:h.set(-17,70+i,v,"dark_oak_stairs[half=top,facing=south]")
        h.set(-17,71+i,v,BEAM)
        h.set(-17,72+i,v,"warped_fence")
    h.set(-17,78,0,BEAM)
    h.fill(-17,79,0,-17,79,3,"warped_fence")
    h.fill(-20,79,3,-17,79,3,"warped_fence")
    # 借西窗山色，留出明间望线。案榻、灯具只示观景与起坐，不作供奉。
    for y in (71,79):
        for u,v in ((-13,1),(13,1),(-5,-6),(5,6),(-13,12),(13,12)):_lamp(h,u,y,v,5)
        _couch(h,12,y,-8,3,"green")
        _table(h,12,y,-4,"tea")
    _table(h,-11,79,-6,"ink")
    _study(h,-8,71,-6)
    turns={"north":"west","west":"south","south":"east","east":"north"}
    rotated={}
    for (u,y,v),mat in h.blocks.items():
        if mat not in rotated:
            m=mat
            if "axis=x" in m:m=m.replace("axis=x","axis=z")
            elif "axis=z" in m:m=m.replace("axis=z","axis=x")
            for a,c in turns.items():
                if "facing="+a in m:
                    m=m.replace("facing="+a,"facing="+c)
                    break
            rotated[mat]=m
        t.s(u,y,v,rotated[mat])
    # 自北口循院西侧下行至明间。路面与宽度为游线推拟。
    b.fill(1583,68,1700,1585,68,1741,PATH)
    b.fill(1581,68,1739,1585,68,1741,PATH)


def _painting_link(b):
    # 绢本、样1203。阁后收窄，双层短廊接长楼南山周廊。
    # 两端楼地面等高，廊身不加第三处梯井。
    from timber import _Frame,_roof
    x,z=1564,1770
    _picture_porch(b,x,z,6,6,(-6,-4,4,6),(-6,0,6))
    for y in (71,79):
        for s in (-1,1):
            _picture_face(b,x+s*4,z,y,(-6,0,6),side=True)
            b.fill(x-2,y,z+s*6,x+2,y+4,z+s*6,"air")
            b.fill(x-2,y-1,z+s*6,x+2,y-1,z+s*6,PATH if y==71 else WOOD)
        b.fill(x-4,y+6,z,x+4,y+6,z,BEAM)
        _lamp(b,x,y,z,4)
    _roof(_Frame(b,x,z,"w"),86,13,13,2,"juan_xie","gray","study",(-6,0,6))


def _painting_return(b):
    # 样1704、样1203北厅西段。图中近厅一排较深，西端收窄。
    # 借南廊接后厅，不穿其西山墙。内圈隔扇见 _bamboo_wings_131。
    from timber import _Frame,_roof
    for xs,v,dep in (((1581,1587,1593,1599),1723,4),((1599,1606,1613,1620),1725,6)):
        mid=(xs[0]+xs[-1])//2
        back,front=v-dep,v+dep
        b.fill(xs[0],69,back,xs[-1],69,front,EDGE)
        b.fill(xs[0]+1,69,back+1,xs[-1]-1,69,front-1,PATH)
        for z in (back,front):
            b.fill(xs[0],75,z,xs[-1],75,z,"dark_oak_log[axis=x]")
            for x in xs:
                b.fill(x,70,z,x,74,z,"stripped_warped_stem")
                b.set(x,70,z,EDGE)
                b.set(x,74,z,TEAL)
            for a,c in zip(xs,xs[1:]):
                b.fill(a+1,74,z,c-1,74,z,"dark_prismarine_slab[type=top]")
                b.set((a+c)//2,74,z,BEAM)
                # 西梢间南北穿过。其余北侧依廊意设槛，南面向竹庭。
                if z==back and a!=1581:
                    b.fill(a+1,70,z,c-1,70,z,STONE)
                    b.fill(a+1,71,z,c-1,71,z,"warped_fence")
        for x in xs:b.fill(x,75,back,x,75,front,"dark_oak_log[axis=z]")
        if dep==6:
            for x in xs:
                b.fill(x,70,1727,x,74,1727,"stripped_warped_stem")
                b.set(x,70,1727,EDGE)
                b.set(x,74,1727,TEAL)
            b.fill(xs[0],75,1727,xs[-1],75,1727,"dark_oak_log[axis=x]")
        _roof(_Frame(b,mid,v,"s"),76,xs[-1]-xs[0]+1,2*dep+1,1,"juan","gray","study",
              tuple(x-mid for x in xs))
        for x in xs[1:3]:_lamp(b,x,70,v-1,4)
    # 从桥南经短坡入院西边道。东端前廊高一级，沿两根角柱间穿行。
    for x in (1584,1590):
        b.fill(x-1,69,1728,x+1,69,1728,"stone_brick_stairs[facing=north]")
    b.fill(1583,69,1718,1585,69,1718,"stone_brick_stairs[facing=south]")
    b.fill(1621,69,1728,1621,69,1730,STONE)
    b.fill(1621,70,1728,1621,70,1730,"stone_brick_stairs[facing=east]")
    b.fill(1580,70,1722,1580,70,1724,"stone_brick_stairs[facing=west]")
    b.fill(1580,69,1722,1580,69,1724,STONE)


def _langyin_hall(b):
    # 卷五 66、69 页。朗吟阁向南，接敞厦及五福堂西廊，按晚图与景册收分。
    x,z=1564,1786
    xs=(-7,-3,3,7)
    _picture_porch(b,x,z,10,10,(-10,*xs,10),(-10,-7,0,7,10))
    for y in (71,79):
        for s in (-1,1):
            _picture_face(b,x,z+s*7,y,xs,opening=True,bar=y==79)
            _picture_face(b,x+s*7,z,y,xs,side=True,opening=True,bar=y==79)
            b.fill(x-2,y,z+s*10,x+2,y+4,z+s*10,"air")
        # 里槛隔扇穿行，东西窗下分置起坐与读写处。无原陈设清册。
        _table(b,x-4,y,z-3,"ink")
        _couch(b,x+4,y,z-4,1,"blue")
        for i in (-3,3):
            _lamp(b,x+i,y,z+3,5)
        b.fill(x-2,y-1,z-7,x+2,y-1,z+7,WOOD)
    _picture_eaves(b,x,z,7,7,xs,93)
    _tablet(b,x,84,z+7,"朗吟閣")


def _painting_terrace(b):
    # 景册里的歇山抱厦。上层南面敞开，东侧保留原折梯，另由露天石阶直下。
    from timber import _Frame,_rise,_roof
    x,z=1564,1804
    b.fill(x-8,69,1797,x+8,70,1810,STONE)
    b.fill(x-7,70,1797,x+7,70,1809,PATH)
    b.fill(x-9,78,1797,x+9,78,1811,EDGE)
    b.fill(x-8,78,1797,x+8,78,1809,PATH)
    for s in (-1,1):
        _terrace_side(b,x,s)
        b.fill(x+s*9,79,1797,x+s*9,79,1811,"warped_fence")
        b.fill(x+s*4,79,1811,x+s*9,79,1811,"warped_fence")
        b.fill(x+s*8,85,1796,x+s*8,85,1809,BEAM)
        for j in (1797,1803,1809):
            b.fill(x+s*8,79,j,x+s*8,84,j,"stripped_warped_stem")
            b.fill(x+s*8,84,j-1,x+s*8,84,j+1,TEAL)
    for i in (-8,-3,3,8):
        b.fill(x+i,79,1809,x+i,84,1809,"stripped_warped_stem")
        b.fill(x+i,85,1797,x+i,85,1809,BEAM)
        b.fill(x+i-1,84,1809,x+i+1,84,1809,TEAL)
    for h in (1797,1803,1809):
        b.fill(x-8,85,h,x+8,85,h,BEAM)
    # 绢本敞厦的青绿额枋、花心和白石柱础。小花只取浅色一点。
    b.fill(x-8,85,1809,x+8,85,1809,TEAL)
    for i in (-8,-3,3,8):
        b.set(x+i,79,1809,EDGE)
    for i in (-6,0,6):
        b.set(x+i,85,1809,"chiseled_sandstone")
    for s in (-1,1):
        for k in (1797,1803):b.set(x+s*8,79,k,EDGE)
    _picture_face(b,x,1797,71,(-8,-3,3,8),opening=True)
    b.fill(x-8,71,1810,x+8,77,1810,STONE)
    b.fill(x-8,77,1806,x+8,77,1806,BEAM)
    b.fill(x-8,77,1801,x+8,77,1801,BEAM)
    _table(b,x-4,71,1802,"tea")
    _lamp(b,x-3,79,z,5)
    _lamp(b,x-4,71,1806,4)
    _roof(_Frame(b,x,1803,"s"),86,17,13,2,"juan_xie","gray","study",(-8,-3,3,8))
    _rise(_Frame(b,x,z,"s"),-8,8,-6,3,71,8)
    b.fill(x+5,79,1798,x+5,79,1803,"warped_fence")
    b.fill(x+5,79,1798,x+7,79,1798,"warped_fence")
    b.fill(x+7,79,1803,x+7,79,1804,"warped_fence")
    _south_eaves188(b)


def _south_eaves188(b):
    """天然图画南敞厦。绢本第五景辨柱下落点、花枋下横件和东窗，未据潜邸像开洞。"""
    # 三间花枋下连一线，东端沿敞廊回至阁前。保留原柱头、花心和额前视线。
    for lo,hi in ((1558,1559),(1563,1565),(1569,1570)):
        b.fill(lo,84,1809,hi,84,1809,"warped_slab[type=top]")
    for z in (1799,1805):
        b.fill(1572,84,z,1572,84,z+2,"warped_slab[type=top]")
    # 退门南的东窗在楼板承梁下分上下四心，原门边柱作北框。下承实槛。横档用半板，上心接边框和楣。
    a=1572
    b.fill(a,71,1801,a,71,1805,"stripped_warped_stem[axis=z]")
    b.fill(a,71,1806,a,76,1806,"stripped_warped_stem")
    for k in (1801,1802,1804,1805):
        b.set(a,72,k,PAPER)
        b.set(a,74,k,"mangrove_slab[type=bottom]")
        b.set(a,75,k,PAPER)
    b.fill(a,72,1803,a,76,1803,POST)
    # 阁东南廊内两窗心下一道压槛。只改横木朝向与颜色，原下裙及门口不变。
    b.fill(1571,80,1790,1571,80,1792,"stripped_warped_stem[axis=z]")


def _tung_grove(b,x,z):
    # 绢本第五景的双桐与修篁。分小丛，疏处接通檐廊和东门，密处在两桐背后。
    for s in (-1,1):
        _tree(b,474+6*s,728,s+71,"oak",12)
        rng=Random(1640+s)
        clusters=((29,-23,8),(34,-16,13),(28,-9,6),(35,3,9),(29,10,8),
                  (34,16,10),(23,19,5),(43,-5,7),(43,13,6))
        for i,j,n in clusters:
            for p in rng.sample(range(49),n):
                a=x+(i+p%7-3)*s
                c=z+j+p//7-3
                if abs(c-z)<3 or 1758<=c<=1762 or (s<0 and abs(c-1764-(x-a)*.19)<1):continue
                h=rng.randint(8,16)
                if any(b.get(a,y,c) is not None for y in range(68,70+h)):continue
                b.set(a,68,c,"grass_block")
                b.fill(a,69,c,a,65+h,c,"bamboo[age=1]")
                b.set(a,66+h,c,"bamboo[age=1,leaves=small]")
                b.set(a,67+h,c,"bamboo[age=1,leaves=large]")
                b.set(a,68+h,c,"bamboo[age=1,leaves=large,stage=1]")
    # 轴路保持三格净宽，两侧疏篁外另留一条通往耳房廊端的带状空地。


def _wufu_screen(b,a,z,d):
    """单扇收转，四扇成对合用。d 给出室内方向。"""
    for j in (0,d):
        b.fill(a,71,z+j,a,72,z+j,"mangrove_planks")
        b.fill(a,73,z+j,a,75,z+j,PAPER if j else WOOD)
        b.set(a,76,z+j,BEAM)


def _wufu_ear(b,x,s):
    # 资料5图49。各两间，门开在近院墙一间。北廊外有一短院，两侧的门各偏向外端。
    from timber import _roof,_Frame
    def u(i):return x+s*i
    b.fill(u(20),69,1801,u(34),69,1809,STONE)
    b.fill(u(20),70,1801,u(34),70,1809,EDGE)
    b.fill(u(21),70,1802,u(33),70,1804,PATH)
    b.fill(u(22),70,1805,u(32),70,1807,WOOD)
    # 小院北接东西游廊，南接耳房踏跺。铺法、内檐材色和坐榻取意。
    b.fill(u(28),68,1795,u(32),68,1798,PATH)
    b.fill(u(29),69,1795,u(31),69,1795,"stone_brick_stairs[facing=north]")
    b.fill(u(29),69,1799,u(31),69,1799,"stone_brick_stairs[facing=south]")
    b.fill(u(29),69,1800,u(31),69,1800,STONE)
    b.fill(u(29),70,1800,u(31),70,1800,"stone_brick_stairs[facing=south]")
    for i in (28,32):
        b.set(u(i),69,1799,EDGE)
        b.fill(u(i),69,1800,u(i),70,1800,EDGE)
    for i in (21,33):
        b.fill(u(i),71,1804,u(i),76,1808,"white_terracotta")
        b.fill(u(i),71,1804,u(i),72,1808,STONE)
    b.fill(u(21),71,1808,u(33),76,1808,"white_terracotta")
    b.fill(u(21),71,1808,u(33),72,1808,STONE)
    for i in (21,27,33):
        b.fill(u(i),77,1802,u(i),77,1808,"dark_oak_log[axis=z]")
        for k in (1802,1804,1808):
            b.set(u(i),71,k,EDGE)
            b.fill(u(i),72,k,u(i),76,k,POST)
    for k in (1802,1804,1808):
        b.fill(u(21),77,k,u(33),77,k,BEAM)
    b.fill(u(22),71,1804,u(26),71,1804,STONE)
    b.fill(u(22),72,1804,u(26),72,1804,WOOD)
    b.fill(u(22),73,1804,u(26),75,1804,PAPER)
    b.fill(u(24),73,1804,u(24),75,1804,BEAM)
    b.fill(u(22),74,1804,u(26),74,1804,"spruce_slab[type=top]")
    b.fill(u(22),76,1804,u(32),76,1804,BEAM)
    for i in (28,32):_wufu_screen(b,u(i),1804,1)
    b.fill(u(29),71,1804,u(31),75,1804,"air")
    b.fill(u(23),71,1807,u(26),71,1807,BEAM)
    b.fill(u(23),72,1807,u(26),72,1807,"green_carpet")
    b.fill(u(23),71,1806,u(26),71,1806,"spruce_slab")
    _roof(_Frame(b,u(27),1805,"s"),78,13,7,1,"juan","gray","garden",(-6,0,6))
    _lamp(b,u(27),71,1806,4)
    # 图49细实线收院，东、西各一段。廊下自然出入，不补无从核实的门匾。
    b.fill(u(35),69,1795,u(35),69,1809,STONE)
    b.fill(u(35),70,1795,u(35),73,1809,"white_terracotta")
    b.fill(u(35),74,1795,u(35),74,1809,TILE)
    b.fill(u(35),75,1795,u(35),75,1809,"deepslate_tile_slab")


def _wufu_back(b,x,s):
    # 图49柱心与图51剖面对读，后廊内线进三格。北门折向室内，两边以槛窗接山墙。
    def u(i):return x+s*i
    # 北廊两端承接低一格的游廊，踏步朝正身。
    b.fill(u(21),70,1791,u(21),70,1793,
           "stone_brick_stairs[facing="+("west" if s>0 else "east")+"]")
    b.fill(u(5),71,1792,u(5),77,1792,"air")
    b.fill(u(1),71,1794,u(18),77,1794,"air")
    b.fill(u(4),78,1792,u(5),78,1795,BEAM)
    b.set(u(4),71,1792,EDGE)
    b.fill(u(4),72,1792,u(4),77,1792,POST)
    b.fill(u(1),77,1795,u(18),77,1795,BEAM)
    for i in (4,12):
        b.set(u(i),71,1795,EDGE)
        b.fill(u(i),72,1795,u(i),77,1795,POST)
    for i in (*range(5,12),*range(13,19)):
        b.set(u(i),71,1795,STONE)
        b.set(u(i),72,1795,WOOD)
        b.fill(u(i),73,1795,u(i),75,1795,PAPER if i%2 else BEAM)
        b.set(u(i),76,1795,"dark_oak_fence")
    _wufu_screen(b,u(2),1795,1)
    b.fill(u(3),71,1795,u(3),72,1795,"mangrove_planks")
    b.fill(u(3),73,1795,u(3),75,1795,PAPER)
    b.fill(u(1),76,1795,u(3),76,1795,BEAM)
    # 山面临耳院无图示穿门。留砖槛，不借耳房开南向穿堂。
    b.fill(u(19),71,1800,u(19),76,1802,"white_terracotta")
    b.fill(u(19),71,1800,u(19),72,1802,STONE)


def _picture_wufu(b):
    """五福五代堂的前抱厦、内柱、庭碑。卷五图 49 至 51 和玉兰诗自注。"""
    x=1640
    # 抱厦前后檐柱之间三步廊，两侧窗线收进两格，外柱仍承檐枋。
    for s in (-1,1):
        def u(k):
            return x+s*k
        b.fill(u(14),71,1809,u(14),76,1819,"air")
        for z in (1808,1817,1820):
            for i in ((4,12,14) if z==1820 else (4,12)):
                b.set(u(i),71,z,EDGE)
                b.fill(u(i),72,z,u(i),76,z,POST)
        # 原三开间等分的明间柱内收一格，前门与两排内柱对位。
        b.fill(u(5),71,1820,u(5),76,1820,"air")
        # 图51抱厦内二柱距前檐9、12格，图49纵向柱心距约三格。
        b.set(u(4),71,1811,EDGE)
        b.fill(u(4),72,1811,u(4),76,1811,POST)
        b.fill(u(4),77,1805,u(4),77,1817,BEAM)
        b.fill(u(12),77,1808,u(12),77,1817,BEAM)
        b.fill(u(13),71,1817,u(14),76,1817,"air")

        def light(a,z,j):
            # 图50窗下砖槛约一米，花心上下分格。细木作缩作一带短棂。
            b.fill(a,71,z,a,72,z,STONE)
            solid=(j in (14,17)) if z==1808 else j%2==0
            if solid:
                b.fill(a,73,z,a,76,z,BEAM)
            else:
                side=("east" if s>0 else "west") if 1808<z<1817 else "south"
                b.fill(a,73,z,a,75,z,PAPER)
                b.set(a,74,z,"birch_trapdoor[open=true,facing="+side+"]")
                b.set(a,76,z,"dark_oak_fence")
        # 后卷两梢间按图49抵前抱厦起柱一线。退去原三格深的假廊，山面封合。
        b.fill(u(13),71,1805,u(18),76,1805,"air")
        b.fill(u(19),71,1806,u(19),76,1807,"white_terracotta")
        b.fill(u(19),71,1806,u(19),72,1807,STONE)
        b.fill(u(20),71,1804,u(20),76,1808,STONE)
        b.fill(u(13),77,1808,u(19),77,1808,BEAM)
        for i in range(13,19):light(u(i),1808,i)
        b.set(u(14),71,1811,EDGE)
        b.fill(u(14),72,1811,u(14),76,1811,POST)
        for i in range(5,12):
            light(u(i),1817,i)
        for j in range(1,9):
            light(u(12),1808+j,j)
        # 四扇门，两扇折向室内，腰下凸心。中间净宽三格。
        for a,z in [(u(3),1817),(u(2),1817),(u(2),1816),(u(2),1815)]:
            b.fill(a,71,z,a,72,z,"mangrove_planks")
            b.fill(a,73,z,a,75,z,PAPER if (a+z)%2 else "spruce_planks")
            b.set(a,76,z,BEAM)
        # 图50腰下凸心，绢本作青绿心，细纹不摹。着色只作早期图意。
        for i in (2,3):
            b.set(u(i),72,1818,"warped_trapdoor[facing=south,open=true]")
        b.set(u(2),74,1817,"spruce_slab[type=top]")
        b.fill(u(12),70,1818,u(14),70,1820,PATH)

        b.fill(u(13),70,1809,u(14),70,1817,PATH)
        b.fill(u(4),69,1822,u(4),69,1823,PATH)
        b.set(u(4),70,1822,EDGE)
        b.fill(u(4),70,1821,u(15),70,1821,EDGE)
    b.fill(x-3,76,1817,x+3,76,1817,BEAM)
    b.fill(x-11,70,1806,x+11,70,1816,STONE)
    b.fill(x-12,70,1818,x+12,70,1820,PATH)
    # 图 49 地面中央的错缝铺地图示，作为砖面通铺，不把图中省笔的边界砌成台座。
    for a in range(x-18,x+19):
        for z in range(1795,1805):
            b.set(a,70,z,PATH if (a+z//2)%3 or z%2 else "andesite")
    # 《五福堂对玉兰花二十韵》自注。卧碑低置于庭，位置、基石和石色推拟，不刻臆造文字。
    b.fill(1654,69,1826,1660,69,1827,PATH)
    b.fill(1655,70,1826,1659,71,1826,EDGE)
    b.fill(1656,70,1826,1658,71,1826,"polished_andesite")
    b.fill(1656,72,1826,1658,72,1826,"smooth_stone_slab")
    for i in (1655,1659):
        b.set(i,70,1827,"stone_brick_stairs[facing=north]")

    for i,z,h in ((1665,1825,3),(1664,1825,1),(1665,1824,2),(1664,1826,1)):
        b.fill(i,69,z,i,68+h,z,"tuff")
        if h>1:b.set(i,69+h,z,"andesite_slab")


def _picture_east(b):
    # 样1704、样1203。后殿东接三档较深的翼廊，南檐较后殿退一段。
    # 北阑随明间留口，房内隔扇见 _bamboo_wings_131，陈设不详。
    from timber import _Frame,_roof
    xs=(1659,1667,1673,1681)
    back,front=1715,1727
    b.fill(xs[0],69,back,xs[-1],69,front,EDGE)
    b.fill(xs[0]+1,69,back+1,xs[-1]-1,69,front-1,PATH)
    for z in (back,front):
        for l,r in zip(xs,xs[1:]):
            if z==back:
                b.fill(l+1,70,z,r-1,70,z,STONE)
                b.fill(l+1,71,z,r-1,71,z,"warped_fence")
            b.fill(l+1,74,z,r-1,74,z,"dark_prismarine_slab[type=top]")
            b.set((l+r)//2,74,z,BEAM)
        for x in xs:
            b.set(x,70,z,EDGE)
            b.fill(x,71,z,x,73,z,"stripped_warped_stem")
            b.set(x,74,z,TEAL)
        b.fill(xs[0],75,z,xs[-1],75,z,"dark_oak_log[axis=x]")
    for x in xs:
        b.fill(x,75,back,x,75,front,"dark_oak_log[axis=z]")
    b.fill(1681,70,1716,1681,70,1726,STONE)
    b.fill(1681,71,1716,1681,71,1726,"warped_fence")
    b.fill(1681,70,1721,1681,74,1721,"stripped_warped_stem")
    b.set(1681,70,1721,EDGE)
    _roof(_Frame(b,1670,1721,"s"),76,23,13,1,"juan","gray","study",(-11,-3,3,11))
    # 廊端压入梢间，柱让出折点。南面悬枋下仍可从东门折入。
    b.fill(1673,69,1727,1678,69,1732,PATH)
    b.fill(1674,70,1728,1677,73,1733,"air")
    for x in (1673,1678):
        b.fill(x,74,1727,x,74,1732,"dark_oak_log[axis=z]")
    for z in (1728,1729,1730,1731):
        b.fill(1673,75,z,1678,75,z,TILE)
        b.fill(1675,76,z,1676,76,z,"deepslate_tile_slab")
    for x in (1673,1678):
        b.fill(x,70,1730,x,73,1730,"stripped_warped_stem")
        b.set(x,70,1730,EDGE)
    for x in (1667,1673):
        _lamp(b,x,70,1720,4)


def _sudi_covered_crossing(b):
    """天然图画东门外。样1196两端各三格，中间窄廊。仅跨西侧水道。"""
    from timber import _Frame, _roof
    # 图7·43两端短框在同一轴，西端仍用原水榭地盘。冻结水口较宽，
    # 东屋随长岛坡脚落位，柱距和木构为适配岸距的推拟，原额未复制。
    # 桥屋的落地构件止于成对木桩。桥面与廊檐不当作岸，分段沿原河口留水。
    # 西口石级、东岸长岛的退岸各自按岸脚收分，北侧不挖透长冈。
    b.water(1724,1753,1747,1755)
    b.water(1728,1756,1747,1756)
    b.water(1730,1757,1747,1767)
    b.water(1729,1768,1747,1768)
    b.water(1728,1769,1747,1770)
    b.water(1729,1771,1747,1772)
    b.water(1730,1773,1747,1775)
    b.water(1748,1756,1793,1766)
    b.water(1748,1767,1792,1775)
    b.water(1770,1753,1793,1755)
    for x,z in ((1730,1764),(1742,1764),(1733,1759),(1733,1769),(1739,1759),(1739,1769)):
        b.fill(x,61,z,x,68,z,"spruce_log")
    for z in (1759,1769):
        b.fill(1733,68,z,1739,68,z,"spruce_log[axis=x]")
    # 水中用成对桩，不以整排砖台截流。短斜托承边枋，廊板齐来廊。
    long="dark_oak_log[axis=x]"
    cross="dark_oak_log[axis=z]"
    z0=1764
    for i,j in ((1762,"north"),(1766,"south")):
        b.fill(1742,68,i,1786,68,i,long)
        b.fill(1743,70,i,1785,70,i,RAIL)
        b.fill(1743,74,i,1785,74,i,long)
        b.fill(1743,75,i,1785,75,i,TILE)
        b.fill(1743,75,i+(-1 if i<z0 else 1),1785,75,i+(-1 if i<z0 else 1),
               "deepslate_tile_stairs[facing="+("south" if j=="north" else "north")+"]")
    b.fill(1742,69,1762,1786,69,1766,WOOD)
    b.fill(1742,75,1763,1786,75,1765,BEAM)
    b.fill(1742,76,1763,1786,76,1765,TILE)
    b.fill(1742,77,z0,1786,77,z0,"polished_deepslate_slab")
    for x in (1749,1756,1764,1772,1779):
        b.fill(x,68,1761,x,68,1767,cross)
        b.fill(x,74,1762,x,74,1766,cross)
        for z in (1762,1766):
            b.fill(x,63,z,x,67,z,"spruce_log")
            b.fill(x,70,z,x,73,z,POST)
            b.set(x,73,z,TEAL)
            for dx,face in ((-1,"east"),(1,"west")):
                b.set(x+dx,67,z,"spruce_stairs[facing="+face+",half=top]")
                b.set(x+dx,73,z,"dark_prismarine_stairs[facing="+face+",half=top]")
        if x in (1756,1772):
            b.set(x,73,z0,"lantern[hanging=true]")
    # 迎水两屋较廊宽，柱列通中明间。两次间设低槛，临水坐看。
    # 样1704西头较窄，取较晚的样1196，不再叠一小亭。
    for cx,d in ((1736,6),(1791,5)):
        lo,hi=cx-d,cx+d
        if cx>1780:
            b.fill(lo,70,1755,hi,78,1773,"air")
        b.fill(lo,69,1755,hi,69,1773,WOOD)
        for x in (lo,cx,hi):
            b.fill(x,68,1755,x,68,1773,cross)
            b.fill(x,76,1755,x,76,1773,cross)
            for z in (1755,1761,1767,1773):
                if x<1794:
                    b.fill(x,63,z,x,67,z,"spruce_log")
                else:
                    b.fill(x,66,z,x,67,z,STONE)
                if x!=cx or z in (1755,1773):
                    b.set(x,70,z,EDGE)
                    b.fill(x,71,z,x,74,z,"stripped_warped_stem")
                    b.set(x,75,z,TEAL)
        for z in (1755,1761,1767,1773):
            b.fill(lo,68,z,hi,68,z,long)
            b.fill(lo,76,z,hi,76,z,long)
        for z in (1755,1773):
            b.fill(lo+1,70,z,hi-1,70,z,RAIL)
            b.set(cx,70,z,EDGE)
            b.fill(lo+2,70,z+(1 if z<z0 else -1),hi-2,70,z+(1 if z<z0 else -1),"spruce_slab")
        for x in (lo,hi):
            for z in (1758,1770):
                b.fill(x,70,z-2,x,70,z+2,RAIL)
                b.fill(x,75,z-2,x,75,z+2,"dark_prismarine_slab[type=top]")
            b.fill(x,75,1762,x,75,1766,TEAL)
        for z in (1758,1770):
            b.set(cx,75,z,BEAM)
            b.set(cx,74,z,"lantern[hanging=true]")
        _roof(_Frame(b,cx,z0,"e"),77,19,2*d+1,2,"juan_xie","gray","study",(-9,-3,3,9))
    # 两座桥屋接廊，中缝穿行。东岸仅以石级就原土坡，不移河道。
    for x in (1742,1786):
        for z in (1762,1766):
            b.set(x,70,z,RAIL)
    b.fill(1724,69,1762,1726,69,1762,"stone_brick_stairs[facing=south]")
    b.fill(1727,69,1763,1729,69,1765,WOOD)
    b.fill(1729,68,1762,1729,68,1766,cross)
    b.fill(1797,68,1763,1799,68,1765,STONE)
    b.fill(1797,69,1763,1799,69,1765,EDGE)
    # 长岛桥岸依总装实地找平。石踏与疏铺用灰土托底，两侧放坡，让林带接回土脊。
    for x,h in enumerate((70,71,71,71,71,71,71,70,69),1800):
        for z in range(1760,1769):
            d=max(0,abs(z-1764)-1)
            top=min(h-1 if x in (1800,1801,1806,1807,1808) else h,71-d)
            if d:
                top=min(top,68+min(3-d,x-1799,1809-x))
            if top>68:
                b.fill(x,68,z,x,top-1,z,"dirt")
                b.set(x,top,z,"grass_block" if d or top==71 else "dirt")
        if x>=1806:
            b.fill(x,h,1763,x,h,1765,"stone_brick_stairs[facing=west]")
    for x,h in ((1800,70),(1801,71)):
        b.fill(x,68,1763,x,h-1,1765,STONE)
        b.fill(x,h,1763,x,h,1765,"stone_brick_stairs[facing=east]")
    b.fill(1802,71,1763,1803,71,1765,PATH)
    b.fill(1797,70,1763,1799,74,1765,"air")
    # 顺长岛走脊，避开树干。踏石和几步疏铺是接现有地面的处理。
    b.fill(1800,72,1763,1805,75,1765,"air")
    for a,z in ((1804,1764),(1805,1763),(1805,1765)):
        b.set(a,71,z,"andesite")


def _picture_gate(b):
    # 样1704、样1203可辨三开间、三道柱线，朝东较浅一带。绢本重叠的灰瓦弧面
    # 据作低一卷的前檐。正中穿行、侧间槛墙、门扇开度及山门内装为推拟。
    from timber import _Frame,_roof
    zs=(1748,1756,1764,1772)
    b.fill(1713,67,1747,1715,67,1750,STONE)
    b.fill(1693,68,1747,1715,68,1773,STONE)
    b.fill(1693,69,1747,1715,69,1773,EDGE)
    b.fill(1694,69,1748,1714,69,1772,PATH)
    for z in (1748,1772):
        b.fill(1694,70,z,1708,77,z,"white_terracotta")
        b.fill(1694,70,z,1708,71,z,STONE)
        b.fill(1694,72,z,1708,72,z,EDGE)
    for x,h in ((1694,77),(1708,77),(1714,75)):
        for z in zs:
            b.set(x,70,z,EDGE)
            b.fill(x,71,z,x,h-2,z,"stripped_warped_stem")
            b.set(x,h-1,z,TEAL)
        b.fill(x,h,1748,x,h,1772,"dark_oak_log[axis=z]")
        for z in (1752,1760,1768):
            b.fill(x,h-1,z-3,x,h-1,z+3,"dark_prismarine_slab[type=top]")
            b.set(x,h-1,z,TEAL)
    for z in zs:
        b.fill(1694,77,z,1708,77,z,"dark_oak_log[axis=x]")
        b.fill(1708,75,z,1714,75,z,"dark_oak_log[axis=x]")
    for x in (1694,1708):
        for z in (1752,1768):
            b.fill(x,70,z-3,x,71,z+3,STONE)
            b.fill(x,72,z-3,x,72,z+3,BEAM)
            b.fill(x,73,z-3,x,75,z+3,PAPER)
            for dz in (-3,0,3):
                b.fill(x,73,z+dz,x,75,z+dz,"stripped_warped_stem")
            for dz in (-2,-1,1,2):
                b.set(x,75,z+dz,"warped_fence")
        b.fill(x,75,1757,x,75,1763,BEAM)
    for z in (1757,1763):
        b.fill(1706,70,z,1708,74,z,"dark_oak_planks")
        b.fill(1706,72,z,1707,73,z,"spruce_planks")
        b.fill(1706,70,z,1706,74,z,"stripped_dark_oak_log")
    for z in (1748,1772):
        # 绢本东门前卷南山下枋与上枋心分两重，北山对做。双肩下不添槛墙。
        b.fill(1709,74,z,1713,74,z,TEAL)
        b.set(1711,74,z,"chiseled_sandstone")
        b.fill(1709,75,z,1713,75,z,"dark_oak_log[axis=x]")
        for a in (1710,1712):b.set(a,75,z,TEAL)
        for a,face in ((1709,"west"),(1713,"east")):
            b.set(a,73,z,"dark_prismarine_stairs[half=top,facing="+face+"]")
    for z in (1752,1768):
        b.fill(1708,75,z,1714,75,z,"dark_oak_log[axis=x]")
        _lamp(b,1711,70,z,4)
    _roof(_Frame(b,1701,1760,"e"),78,25,15,1,"juan","gray","study",(-12,-4,4,12))
    _roof(_Frame(b,1711,1760,"e"),76,25,7,1,"juan","gray","study",(-12,-4,4,12))
    for z in (1747,1773):
        b.set(1711,76,z,"chiseled_sandstone")
    for z in (1752,1768):
        _lamp(b,1700,70,z,5)
    b.fill(1692,69,1759,1692,69,1761,"stone_brick_stairs[facing=east]")
    b.fill(1716,69,1759,1716,69,1761,"stone_brick_stairs[facing=west]")


def _picture_link(b):
    # 卷五 69，东门殿南北山接曲廊。山墙留肩，推开夹门通侧间，檐口下压半层收山。
    for s in (-1,1):
        z=1760+s*12
        b.fill(1702,69,z,1706,69,z+s*3,PATH)
        b.fill(1703,70,z,1705,73,z,"air")
        b.fill(1702,74,z,1706,74,z,BEAM)
        for i in (-2,2):
            b.fill(1704+i,70,z,1704+i,74,z,POST)
            b.fill(1704+i,74,z+s,1704+i,74,z+s*3,"dark_oak_log[axis=z]")
        for i in range(-3,4):
            a=abs(i)
            b.fill(1704+i,75,z+s,1704+i,75,z+s*3,
                   TILE if a in (0,2) else "deepslate_tile_slab")
            if a<=1:
                b.fill(1704+i,76,z+s*2,1704+i,76,z+s*3,
                       "deepslate_tile_slab" if a else "polished_deepslate")
        b.fill(1702,74,z+s*2,1706,74,z+s*2,"dark_oak_log[axis=x]")
        # 门山至廊第一跨两侧接枋，照画意作青绿短托，不收窄三格通口。
        for a in (1702,1706):
            for j in (1,3):
                face="north" if s*(j-2)<0 else "south"
                b.set(a,73,z+s*j,"dark_prismarine_stairs[half=top,facing="+face+"]")

    # 两段院墙到穿廊处收头，外肩照旧。开口各三格，罩以横枋。
    for z in (1732,1792):
        b.fill(1700,70,z-1,1700,73,z+1,"air")
        b.fill(1700,74,z-2,1700,74,z+2,"dark_oak_log[axis=z]")
        for a in (z-2,z+2):
            b.fill(1700,70,a,1700,72,a,POST)
            b.set(1700,73,a,TEAL)
        b.fill(1699,69,z-1,1701,69,z+1,PATH)
    # 后殿东山原被槛墙截断。由折廊升一阶，循东次间到南向前廊。
    b.fill(1659,70,1723,1659,70,1725,"stone_brick_stairs[facing=west]")
    b.fill(1657,71,1723,1657,74,1725,"air")
    b.fill(1657,75,1722,1657,75,1726,BEAM)
    for z in (1722,1726):
        b.fill(1657,71,z,1657,74,z,"dark_oak_log")
        b.fill(1658,75,z,1659,75,z,BEAM)
        b.fill(1658,76,z,1659,76,z,TILE)
    # 五楹南窗，沿原柱线划分槛窗与明间隔扇。窗面向竹庭，不添东南堂号。
    for l,r in ((1623,1629),(1629,1636),(1644,1651),(1651,1657)):
        b.fill(l+1,71,1728,r-1,71,1728,STONE)
        b.fill(l+1,72,1728,r-1,72,1728,WOOD)
        b.fill(l+1,73,1728,r-1,75,1728,PAPER)
        for a in range(l+1,r):
            b.set(a,76,1728,"spruce_fence")
            if a==(l+r)//2:
                b.fill(a,73,1728,a,76,1728,BEAM)
            else:
                b.set(a,74,1728,"spruce_slab[type=top]")

    for a in (1637,1643):
        b.fill(a,71,1728,a,72,1728,"mangrove_planks")
        b.fill(a,73,1728,a,74,1728,PAPER)
        b.fill(a,75,1728,a,76,1728,BEAM)
    # 东次间临窗小憩，槛下低榻属推拟，门内保留直通的三格。
    b.fill(1646,71,1726,1650,71,1727,BEAM)
    b.fill(1647,72,1726,1649,72,1727,"green_carpet")
    for x in (1646,1650):
        b.fill(x,72,1726,x,72,1727,"spruce_slab")
    b.fill(1647,71,1725,1649,71,1725,"spruce_slab")
    b.fill(1643,71,1726,1644,71,1727,BEAM)
    b.set(1644,72,1726,"flower_pot")


def _picture_service_return(b):
    """样1203、故宫书00005462。两段窄房靠东，西面留院，南墙止于夹道。"""
    # 墙心至房身约两倍进深。接东花墙第四、五窗间的实垛，不挡窗洞。
    # 北口沿旧小径标高平移，净宽和枋瓦依旧案。仅在碰到院石的三格保留原石脚。
    x=1691
    for z in range(1797,1874):
        if 1798<=z<=1801:
            b.set(x,73,z,"dark_oak_log[axis=z]")
        else:
            if not 1807<=z<=1809:
                b.set(x,69,z,STONE)
            b.fill(x,70,z,x,72,z,"white_terracotta")
            b.set(x,73,z,TILE)
        b.set(x,74,z,"deepslate_tile_slab")
    for z in (1797,1802):
        b.fill(x,70,z,x,72,z,"stripped_spruce_log")
    b.set(x,74,1797,TILE)
    # 南端折向房南，留东边旧路。不得把堤脚或故池驳石拉作墙基。
    b.fill(x,69,1873,1710,69,1873,STONE)
    b.fill(x,70,1873,1710,72,1873,"white_terracotta")
    b.fill(x,73,1873,1710,73,1873,TILE)
    b.fill(x,74,1873,1710,74,1873,"deepslate_tile_slab")
    for a in (x,1710):
        b.set(a,70,1873,STONE)
    b.fill(1711,68,1871,1713,68,1875,PATH)

    # 小径推拟。廊阶南下后分东西，西行出庭，东行仍走屋前旧道。
    # 房西取两格窄铺，向东分走山墙间隙和南侧空地，不穿房或另添院门。
    b.fill(1701,69,1795,1703,69,1795,"stone_brick_stairs[facing=north]")
    b.fill(1701,68,1796,1703,68,1801,PATH)
    b.fill(1685,68,1799,1700,68,1800,PATH)
    b.fill(1698,68,1801,1699,68,1870,PATH)
    b.fill(x,68,1798,x,68,1801,EDGE)
    b.fill(1700,68,1845,1710,68,1846,PATH)
    b.fill(1700,68,1869,1710,68,1870,PATH)


def _picture_watch(b):
    # 样 043-3 已改池，尚无东南房。样 1196 轮廓南伸，样 1203 见沿东缘的两段窄房。
    # 依图 26 的值房说明，沿旧图长短节奏推排。取东向就夹道，不拟职名及匾。
    x=1706
    for z,n in ((1828,5),(1857,3)):
        r=n*3
        hall(b,x,69,z,r*2+1,7,bays=n,facing="e",base=1,h=6,overhang=1,
             roof="gable",style="service",interior=False)
        # 后墙留窗而不出门。正面明间向夹道开，分间以木板收边。两头随窗作坐处。
        b.fill(x-5,69,z-2,x-5,69,z+2,"air")
        b.fill(x-3,70,z-r+1,x-3,73,z+r-1,"white_terracotta")
        b.fill(x-3,70,z-r+1,x-3,70,z+r-1,STONE)
        for j in range(-r+3,r,6):
            b.fill(x-3,71,z+j-1,x-3,72,z+j+1,PAPER)
            b.fill(x-3,71,z+j,x-3,72,z+j,"stripped_spruce_log")
            if j:
                b.fill(x+3,71,z+j-2,x+3,72,z+j+2,PAPER)
                b.fill(x+3,71,z+j,x+3,72,z+j,BEAM)
                b.fill(x+3,73,z+j-2,x+3,73,z+j+2,"spruce_planks")
        for j in range(-r+6,r,6):
            b.fill(x-3,71,z+j,x-3,73,z+j,"stripped_spruce_log")

        for a in (-1,1):
            t=z+a*(r-6)
            b.fill(x-2,70,t,x+2,73,t,WOOD)
            b.fill(x-1,70,t,x+1,72,t,"air")
            b.fill(x-2,74,t,x+2,74,t,"dark_oak_log[axis=x]")
            j=z+a*(r-3)
            b.fill(x+2,70,j-1,x+2,70,j+1,"spruce_slab")
            b.fill(x-2,70,j-1,x-2,70,j+1,"dark_oak_planks")
            b.set(x-2,71,j,"lantern" if a<0 else "flower_pot")
            b.set(x-2,71,j+a,"spruce_slab")
        # 折门向内，石阶下仍接原有南北小路。
        for j in (-2,2):
            b.fill(x+2,70,z+j,x+3,72,z+j,WOOD)
            b.set(x+2,72,z+j,PAPER)
        b.fill(x-1,74,z,x+1,74,z,BEAM)
        b.set(x,73,z,"lantern[hanging=true]")

    # 北房原配七格通阶，在六格柱距的明间两边各擦去一柱，后窗外还剩两处孤踏。
    # 前阶按南房收至五格，后墙不出门，窗下仍留通长台明。
    for z in (1825,1831):
        b.set(1709,70,z,"andesite")
        b.fill(1709,71,z,1709,72,z,"stripped_spruce_log")
        b.set(1701,69,z,"air")
        b.set(1711,69,z,"air")


def _painting_back_range(b):
    # 样1704、样1203，竹庭北厅之后又一横排，非厅本身。仅卷首着色图难辨其间数。
    from timber import _Frame, _roof

    def rooms(x,z,direction,cols,r,tall=False):
        # 台明约束在旱岸。承檐、纸窗、开启的中间及硬山用普通小房做法。
        t=_Frame(b,x,z,direction)
        a,c=cols[0],cols[-1]
        e=76 if tall else 75
        t.f(a,68,-r,c,69,r,STONE)
        t.f(a,70,-r,c,e+3,r,"air")
        t.f(a+1,69,1-r,c-1,69,r-1,WOOD)
        for u in (a,c):
            t.f(u,70,-r,u,e-1,r,STONE)
            t.f(u,71,1-r,u,e-2,r-1,"white_terracotta")
        t.f(a+1,70,-r,c-1,70,-r,STONE)
        t.f(a+1,71,-r,c-1,e-1,-r,"white_terracotta")
        for side in (-r,r):
            t.f(a,e,side,c,e,side,t.beam("dark_oak_log"))
            for i in cols:
                t.f(i,70,side,i,e-1,side,"stripped_spruce_log")
                t.s(i,70,side,EDGE)
        for i in cols:
            t.f(i,e,-r+1,i,e,r-1,t.beam("spruce_log",1))
        for l,h in zip(cols,cols[1:]):
            t.f(l+1,e-1,r,h-1,e-1,r,BEAM)
            mid=(l+h)//2
            if l<0<h:
                t.f(-1,69,r+1,1,69,r+1,t.stairs("stone_brick",2))
                t.f(-1,69,r,1,69,r,EDGE)
                for sign in (-1,1):
                    for u in range(2,h):
                        t.f(sign*u,70,r,sign*u,e-2,r,WOOD if u==2 else BEAM)
                        t.f(sign*u,71,r,sign*u,e-3,r,PAPER)
                t.f(l+1,e,0,h-1,e,0,t.beam("dark_oak_log"))
                t.s(0,e-1,0,"lantern[hanging=true]")
            else:
                t.f(l+1,70,r,h-1,70,r,STONE)
                t.f(l+1,71,r,h-1,e-2,r,PAPER)
                if h-l>4:
                    t.f(mid,71,r,mid,e-2,r,"stripped_spruce_log")
                t.s(mid,e-1,r,TEAL)
        _roof(t,e+1,c-a+1,2*r+1,1,"gable","gray","service",cols)

    def opening(x,z,turn=False):
        # 原图为界线，门口随现有甬路留通，不据此另题门名。
        t=_Frame(b,x,z,"w" if turn else "s")
        t.f(-2,69,-1,2,74,1,"air")
        for i in (-3,3):
            t.s(i,69,0,EDGE)
            t.f(i,70,0,i,73,0,BEAM)
        t.f(-3,73,0,3,73,0,t.beam("dark_oak_log"))
        for k in (-1,1):
            t.f(-3,74,k,3,74,k,t.stairs("deepslate_tile",2 if k==1 else 0))
        t.f(-3,74,0,3,74,0,TILE)
        t.f(-3,75,0,3,75,0,"deepslate_brick_slab")

    # 用三段不同进深的后排取代祖本横穿其下的直墙。两端短房向院。
    b.fill(1611,69,1703,1700,74,1705,"air")
    rooms(1612,1702,"s",(-10,-4,4,10),3)
    rooms(1668,1702,"s",(-10,-4,4,10),3)
    rooms(1640,1701,"s",(-17,-11,-4,4,11,17),4,True)
    # 西梢保留北楼大檐与桥南旧路，短房收窄；东肩外偏院按书00004844墨线，三间向南。
    rooms(1557,1708,"e",(-5,-2,2,5),3)
    b.fill(1694,68,1713,1699,68,1718,"grass_block")
    b.fill(1694,69,1713,1699,72,1718,"air")
    b.fill(1700,68,1713,1700,68,1718,STONE)
    rooms(1692,1708,"s",(-8,-3,3,8),4)
    wall(b,1561,69,1703,1601,1703,height=4)
    wall(b,1601,69,1704,1601,1718,height=4)
    wall(b,1679,69,1704,1683,1704,height=4)
    wall(b,1681,69,1705,1681,1714,height=4)
    opening(1584,1703)
    opening(1601,1708,True)
    opening(1681,1709,True)
    b.fill(1642,68,1708,1683,68,1709,PATH)
    b.fill(1682,68,1710,1683,68,1715,PATH)
    b.fill(1684,68,1714,1693,68,1715,PATH)
    b.fill(1691,68,1713,1693,68,1713,PATH)
    b.fill(1609,68,1706,1615,68,1706,EDGE)
    b.fill(1665,68,1706,1671,68,1707,EDGE)
    # 厅南细线圈出窄庭；两端接南廊柱脚。竹只在压到墙帽处避让。
    for u in (1604,1605,1606,1608,1609,1672,1673,1674):
        b.fill(u,69,1746,u,84,1748,"air")
    wall(b,1599,69,1732,1599,1747,height=4)
    wall(b,1682,69,1735,1682,1747,height=4)
    wall(b,1599,69,1747,1682,1747,height=4)
    opening(1640,1747)
    for x in (1608,1624,1656,1672):
        b.fill(x-1,70,1747,x+1,71,1747,"warped_fence")
        b.fill(x-1,69,1747,x+1,69,1747,EDGE)


def _bamboo_wings_131(b):
    # 故宫书00004844墨线。五间两旁各三间，退一柱深。未取临水朱改房，
    # 也不将“静知春事佳”移入东院。循原柱网还原前后檐廊、明间及两次间。
    # 内圈进深按约六成收，格扇开合、山面穿行和踏步随原来的曲廊与竹庭。
    def wing(xs,back,n,s,side,side_end):
        a,l,h,c=xs
        mid=(l+h)//2
        for z in (n,s):
            b.fill(a,74,z,c,74,z,"dark_oak_log[axis=x]")
            for x in xs:
                b.fill(x,70,z,x,73,z,"stripped_warped_stem")
                b.set(x,70,z,EDGE)
            for i,j in ((a,l),(h,c)):
                b.fill(i+1,70,z,j-1,70,z,STONE)
                b.fill(i+1,71,z,j-1,71,z,WOOD)
                b.fill(i+1,72,z,j-1,73,z,PAPER)
                b.fill((i+j)//2,72,z,(i+j)//2,73,z,"stripped_spruce_log")
            for x in (mid-2,mid+2):
                b.fill(x,70,z,x,73,z,BEAM)
                b.fill(x,71,z,x,72,z,PAPER)
            if h-mid>3:b.fill(h-1,70,z,h-1,73,z,"stripped_spruce_log")
            b.fill(mid-1,69,z,mid+1,69,z,EDGE)
        for x in (a,c,l,h):
            outer=x in (a,c)
            b.fill(x,74,n+1,x,74,s-1,"dark_oak_log[axis=z]")
            b.fill(x,70,n+1,x,70,s-1,STONE if outer else WOOD)
            b.fill(x,71,n+1,x,73,s-1,"white_terracotta" if outer else PAPER)
            if not outer or x==a:
                # 两翼开口顺原横路错位，东翼西头交接主厅的梢间。
                cut=side_end if x==a else side
                b.fill(x,70,cut-1,x,73,cut+1,"air")
                for z in (cut-2,cut+2):
                    if n<z<s:b.fill(x,70,z,x,73,z,BEAM)
        b.fill(mid-1,70,back,mid+1,71,back,"air")
        b.fill(mid-1,69,back-1,mid+1,69,back-1,"stone_brick_stairs[facing=south]")
        b.fill(mid-1,69,back+13,mid+1,69,back+13,"stone_brick_stairs[facing=north]")

    wing((1599,1606,1613,1620),1719,1721,1727,1723,1723)
    wing((1659,1667,1673,1681),1715,1717,1725,1720,1723)
    b.fill(1617,70,1727,1619,73,1727,"air")
    b.fill(1675,70,1725,1677,73,1725,"air")
    # 主厅东槛原有三格宽的西向踏道，交柱向内收，不叠在步级上。
    b.fill(1659,70,1723,1659,70,1725,"stone_brick_stairs[facing=west]")
    b.fill(1659,71,1723,1659,73,1725,"air")
    b.fill(1681,71,1721,1681,73,1721,"stripped_warped_stem")
    for x,z in ((1606,1724),(1613,1724),(1667,1720),(1673,1720)):
        b.set(x,73,z,"lantern[hanging=true]")
    b.fill(1621,69,1719,1621,69,1727,STONE)

    # 竹庭西墙、东偏院南墙见两处短线夹口。小门仅压瓦，不拔成门楼。
    # 东院横界就来廊前缩，两院各留地面一侧上廊，东界下接门殿北山。
    def wicket(x,z,turn=False):
        from timber import _Frame
        t=_Frame(b,x,z,"w" if turn else "s")
        t.f(-1,69,-1,1,73,1,"air")
        for i in (-2,2):
            t.s(i,69,0,EDGE)
            t.f(i,70,0,i,72,0,BEAM)
        t.f(-2,72,0,2,72,0,t.beam("dark_oak_log"))
        for k in (-1,1):
            t.f(-2,73,k,2,73,k,t.stairs("deepslate_tile",2 if k==1 else 0))
        t.f(-2,73,0,2,73,0,TILE)
        t.f(-2,74,0,2,74,0,"deepslate_brick_slab")
    wicket(1599,1740,True)
    # 西门两端瓦下原为下半砖，离上层檐瓦半格。木抱框与短挑枋压在原柱础上，
    # 只接墙头，原中三格仍净高三格；门口据准底图短格推定，不升为门楼。
    for end in (1738,1742):
        b.fill(1599,70,end,1599,71,end,"dark_oak_log")
        for x in (1598,1600):
            b.set(x,72,end,"dark_oak_log[axis=x]")
    b.fill(1586,68,1739,1609,68,1741,PATH)
    b.fill(1608,68,1733,1609,68,1738,PATH)
    b.fill(1601,70,1719,1601,73,1719,"stripped_warped_stem")
    b.fill(1681,70,1726,1681,73,1726,"stripped_warped_stem")
    wall(b,1682,69,1727,1682,1729,height=4)
    # 两处收头各留一个侧阶，翼廊梢间外的小地面与门殿北台边都能原路回转。
    b.fill(1679,69,1728,1680,69,1728,"stone_brick_stairs[facing=north]")
    b.fill(1696,69,1746,1697,69,1746,"stone_brick_stairs[facing=south]")
    wall(b,1682,69,1726,1699,1726,height=4)
    wicket(1685,1726)
    # 图中横界东头靠里有一小方框，取南北双边、向西开敞。
    # 依附墙短披处理，保留框内空地，未据朱笔续接东面房排。
    wall(b,1695,69,1721,1699,1721,height=4)
    b.fill(1695,68,1722,1699,68,1725,PATH)
    b.fill(1695,69,1721,1695,72,1721,BEAM)
    b.fill(1695,69,1726,1695,72,1726,BEAM)
    b.fill(1695,73,1721,1695,73,1726,"dark_oak_log[axis=z]")
    b.fill(1695,74,1721,1699,74,1726,TILE)
    b.fill(1696,75,1721,1699,75,1726,"deepslate_tile_slab")
    b.fill(1694,73,1721,1694,73,1726,"deepslate_tile_stairs[facing=east]")
    wall(b,1683,69,1747,1692,1747,height=4)
    b.fill(1693,70,1747,1694,72,1747,"white_terracotta")
    b.fill(1693,73,1747,1694,73,1747,TILE)
    b.fill(1693,74,1747,1694,74,1747,"deepslate_tile_slab")
    wicket(1689,1747)
    # 东偏院南段。墨线东缘四档，自北数二、四间朝西两口。以北来廊原柱为里柱，
    # 填实贴墙单格夹槽，西檐增一跨，分档随可用净长收分，不占东水。
    b.fill(1700,69,1735,1701,69,1746,EDGE)
    b.fill(1700,70,1735,1700,74,1746,"air")
    b.fill(1699,73,1735,1701,73,1746,"air")
    b.fill(1700,74,1735,1701,74,1747,"spruce_log[axis=z]")
    b.fill(1700,75,1735,1701,75,1747,TILE)
    b.fill(1699,74,1735,1699,74,1747,"deepslate_tile_stairs[facing=east]")
    for z in (1734,1738,1741,1744,1747):
        b.fill(1700,70,z,1700,73,z,"stripped_warped_stem")
        b.set(1700,70,z,EDGE)
    for z,Z in ((1735,1737),(1742,1743)):
        b.fill(1700,70,z,1700,70,Z,STONE)
        b.fill(1700,71,z,1700,72,Z,PAPER)
    for z,Z in ((1739,1740),(1745,1746)):
        b.fill(1699,69,z,1699,69,Z,"stone_brick_stairs[facing=east]")
        b.fill(1691,68,z,1699,68,Z,PATH)
    b.fill(1700,73,1735,1700,73,1747,BEAM)
    for z,Z in ((1733,1737),(1739,1743),(1745,1747)):
        b.fill(1706,70,z,1706,70,Z,STONE)
        b.fill(1706,71,z,1706,72,Z,PAPER)
        b.fill(1706,73,z,1706,73,Z,BEAM)
        b.fill(1706,71,(z+Z)//2,1706,72,(z+Z)//2,"stripped_spruce_log")
    b.fill(1684,68,1716,1686,68,1729,PATH)
    b.fill(1688,68,1735,1690,68,1758,PATH)
    b.fill(1684,69,1729,1686,69,1729,"stone_brick_stairs[facing=south]")
    b.fill(1689,69,1735,1691,69,1735,"stone_brick_stairs[facing=north]")


def _painting(b):
    _land(b,(452,714),(490,739))
    _walk(b,(474,742),(474,715),(455,715))
    _walk(b,(456,736),(488,736))
    _range(b,(466.75,714),(489,714),(489,723),fence=True)
    _range(b,(489,733),(489,737),(483,737),fence=True)
    _range(b,(465,737),(456,737),fence=True)
    _land(b,(454,714),(466,722))
    _painting_north(b)
    _painting_link(b)
    _painting_return(b)
    _langyin_hall(b)
    _painting_terrace(b)
    _terrace_steps(b)
    _terrace_return182(b)
    # 样1203后殿及其东翼北檐相齐。南额、槛窗与西廊交接处均不移。
    _hall(b,474,718.75,35,17,5,"study","xie",base=2)
    _tablet(b,1640,76,1731,"竹深荷靜")
    # 图49。两耳房各二间，外柱心12×6格。正殿后檐至抱厦前檐28格。
    _land(b,(470,739),(478,744))
    for side in (-1,1):
        _wufu_ear(b,1640,side)
        _range(b,(474+5.25*side,736),(474+13*side,736))
    # 绢本与图50、51合看，前低后高，两卷都见圆转的棚顶，山面下有披檐。
    x,z=_hall(b,474,738,39,17,5,"garden","juan_xie",base=2,inside=False,h=9)
    _hall(b,474,741.5,29,13,3,"garden","juan_xie",base=2,inside=False,h=8)
    for side in (-1,1):
        # 北廊两级登台，顺廊南入耳院，廊端不穿过折楼的梯井。
        b.fill(x+20*side,69,z-9,x+22*side,69,z-7,EDGE)
        b.fill(x+20*side,70,z-9,x+22*side,73,z-7,"air")
        b.fill(x+20*side,70,z-9,x+20*side,70,z-7,EDGE)
        b.fill(x+18*side,71,z-9,x+20*side,74,z-7,"air")
        _wufu_back(b,x,side)
    b.fill(x-1,76,1795,x+1,77,1795,BEAM)
    # 卷五第 69 页引御诗注“阁在堂之右，有廊通之”。西廊接阁东侧外廊。
    gallery(b,1576,69,1792,1588,1792)
    b.fill(1575,70,1791,1575,70,1793,"stone_brick_stairs[facing=west]")
    # 五福堂东廊向北折入朝东的门殿。北折曲廊由门殿北山墙通后厅。
    _range(b,(487,736),(490,736),(490,732))
    _range(b,(490,724),(490,721),(483,721))
    _picture_east(b)
    _picture_gate(b)
    b.fill(1697,68,1759,1711,68,1761,PATH)
    _walk(b,(482,728),(497,728))
    # 东门殿外临岸低处与石路相差一格。只在有土的路肩留半级便步，非原图定阶。
    b.fill(1726,68,1758,1727,68,1758,"polished_andesite_slab")
    # 原地保留来廊、托桩和水界，以两端屋和横廊取代旧六角亭。
    _range(b,(493,729),(496,729))
    _sudi_covered_crossing(b)
    x,z=P(474,738)
    _table(b,x-13,71,z,"ink")
    _table(b,x+13,71,z,"bloom")
    # 《谁收藏了圆明园》页398 所载五世元孙诗挂屏，黑漆嵌玉成对。
    # 107厘米计整屏。依照片约宽高比0.68，双边各用3/16格的竖框贴住屏心。
    # 北窗立棂挂位推拟。内圈鎏金以黑底点金代，上缘薄饰不摹玉字、蝠纹。
    for a in (-1,1):
        q=x+a*6
        b.fill(q,73,z-4,q,74,z-4,"gilded_blackstone")
        b.fill(q-1,73,z-4,q-1,74,z-4,"dark_oak_trapdoor[open=true,facing=west]")
        b.fill(q+1,73,z-4,q+1,74,z-4,"dark_oak_trapdoor[open=true,facing=east]")
        b.set(q,75,z-4,"yellow_carpet")
    _wufu_pierced_walls(b)
    _rock(b,464,740,5,205)
    _rock(b,486,740,6,206)
    _tree(b,461,740,54,"cherry",9)
    _tree(b,483,740,55,"cherry",8)
    # 前殿与抱厦的接缝在画中为一通间。
    b.fill(x-12,70,z+6,x+12,70,z+10,WOOD)
    b.fill(x-12,71,z+4,x+12,76,z+10,"air")
    _picture_wufu(b)
    _picture_link(b)
    _picture_watch(b)
    _picture_service_return(b)
    _tablet(b,x,77,z+20,"五福五代堂")
    # 资料152页37载苏州漆做，黑漆地阳纹木金字。令制额程序取墨地，宽边纹样未摹。
    b.fill(x-1,77,z+20,x+1,77,z+20,"polished_blackstone")
    # 檐下木兰见御诗。花叶用浅色树冠近似，不计株数。
    _tree(b,479.5,744,653,"cherry",8)
    _tung_grove(b,1640,1764)
    _view(b,"天然图画",474,729)
    _late_south_ground(b)
    _painting_back_range(b)
    _bamboo_wings_131(b)
    _bamboo_rear_courts(b)
    _bamboo_east_strip(b)
    _bamboo_inner_leaves_153(b)
    _bamboo_lane_returns_159(b)
    _picture_inner_bays_171(b)
    _bamboo_east_returns_183(b)


def _bamboo_east_returns_183(b):
    """故宫书00004844。偏院北房两道分间线，院内两横门和东夹道侧口。"""
    # 只循墨线落在既有柱架，内隔端部示木裙、槛上透格。中段三格敞开，不定用途、扇数。
    for x in (1689, 1695):
        b.fill(x,74,1705,x,74,1711,"dark_oak_log[axis=z]")
        for z, end in ((1705,1706),(1711,1710)):
            b.set(x,70,z,WOOD)
            b.fill(x,71,z,x,73,z,PAPER)
            b.fill(x,70,end,x,73,end,"stripped_spruce_log")
    # 北房南面明间的墨线有分扇，外侧窄带已做台明。各边一束薄扇贴收，开向为推拟。
    for x,face in ((1690,"west"),(1694,"east")):
        b.fill(x,70,1711,x,73,1711,"spruce_trapdoor[open=true,facing="+face+"]")
    # 两处横门原瓦阶和下半瓦间虚悬半格，顺原石础竖框，挑头压在门枋两侧。
    for a,z in ((1685,1726),(1689,1747)):
        for x in (a-2,a+2):
            b.fill(x,70,z,x,71,z,"dark_oak_log")
            for k in (z-1,z+1):
                b.set(x,72,k,"dark_oak_log[axis=z]")
    # 东夹巷门两抱框原在，枋头承双面滴水。门内外仍平过，墙外不添朱改房。
    for z in (1715,1718):
        for x in (1699,1701):
            b.set(x,72,z,"dark_oak_log[axis=x]")
    # 横廊北沿三处墙头依旧柱收进梁下。夹道双列原踏步保留，墙身和岸线不外移。
    for x in (1682,1704):
        b.set(x,73,1729,"dark_prismarine")
    for x in (1682,1700,1704):
        b.set(x,74,1729,"dark_oak_log[axis=z]")


def _picture_inner_bays_171(b):
    """书00004844北上。后殿东翼两次间的内横线，西次间北段有折返，明间无此分格。"""
    # 横枋只接本间两侧旧梁。西北分格下部北让一格，中口敞开，留旧横路。
    for a, z in ((1660, 1719), (1674, 1718), (1660, 1723), (1674, 1723)):
        b.fill(a, 74, z, a+6, 74, z, "dark_oak_log[axis=x]")
        for x in (a, a+6):
            b.set(x, 73, z, "spruce_slab[type=top]")
    for x in (1660, 1661, 1665, 1666):
        b.set(x, 70, 1718, WOOD)
        b.fill(x, 71, 1718, x, 73, 1718, "stripped_spruce_log" if x in (1661, 1665) else PAPER)
        b.set(x, 74, 1718, "dark_oak_log[axis=x]")
    b.fill(1662, 74, 1718, 1664, 74, 1718, "dark_oak_log[axis=x]")
    b.set(1665, 74, 1719, "dark_oak_log[axis=z]")
    b.set(1665, 73, 1719, BEAM)
    # 窗下窄带用低木面表示，不以圈记定炕或炉。南侧连到踏步及曲廊的旧口留空。
    b.fill(1674, 70, 1718, 1680, 70, 1718, WOOD)
    for lo, hi in ((1663, 1666), (1674, 1674), (1678, 1680)):
        b.fill(lo, 70, 1724, hi, 70, 1724, WOOD)
        b.fill(lo, 70, 1723, hi, 70, 1723, "spruce_slab")
    # 东偏院横墙东头的小框。压住两侧墙头，撤去重入披内的墙帽滴水。
    # 沿原西口收平石槛，间内两道短梁坐回墙上。门扇与用途无据。
    b.fill(1695, 68, 1722, 1695, 68, 1725, EDGE)
    for wall_z, inner_z in ((1721, 1722), (1726, 1725)):
        b.set(1695, 69, wall_z, EDGE)
        b.fill(1696, 72, wall_z, 1699, 72, wall_z, "white_terracotta")
        b.fill(1696, 73, wall_z, 1699, 73, wall_z, "dark_oak_log[axis=x]")
        b.fill(1695, 72, inner_z, 1699, 72, inner_z, "air")
        b.set(1695, 72, inner_z, "spruce_slab[type=top]")
        b.fill(1696, 73, inner_z, 1699, 73, inner_z, "dark_oak_log[axis=x]")
    # 展59引《石渠宝笈续编》五福堂御笔题句册。借东案空端示册，非缂丝封面或两诗手卷。
    # 原案面高两格，目视案脚离板底半格。倒置阶收两侧，案面比凳座高半格，沿用案址和原物。
    for x, items in ((1627, ("white_carpet", "black_carpet", "candle[lit=true]")),
                     (1653, ("white_carpet", "potted_azalea_bush", "air"))):
        if x == 1627:
            b.fill(x-1, 73, 1800, x+1, 73, 1800, "air")
        else:
            b.set(x, 73, 1800, "air")
        b.set(x-1, 71, 1800, "dark_oak_stairs[facing=west,half=top]")
        b.set(x, 71, 1800, "dark_oak_slab[type=top]")
        b.set(x+1, 71, 1800, "dark_oak_stairs[facing=east,half=top]")
        for dx, item in enumerate(items, -1):
            b.set(x+dx, 72, 1800, item)


def _bamboo_lane_returns_159(b):
    """书00004844北上。东肩墙上、西山南端各一短格，按先东、转南、再东的两道侧口处理。"""
    # 后排与东翼之间，短格约占墙段六分之一。门下仍走原来两列正铺。
    # 沿墙压瓦，不将夹道口做成五格大门。两侧落回石脚，不碰北边另一横口。
    for z in (1706,1707,1710,1711,1712):
        b.set(1681,68,z,STONE)
        b.set(1681,69,z,EDGE if z in (1707,1710) else STONE)
        b.fill(1681,70,z,1681,71,z,
               "stripped_spruce_log" if z in (1707,1710) else "white_terracotta")
    b.fill(1681,72,1706,1681,72,1712,TILE)
    b.fill(1681,73,1706,1681,73,1712,"deepslate_tile_slab")
    b.fill(1681,72,1707,1681,72,1710,"dark_oak_log[axis=z]")
    b.fill(1681,73,1707,1681,73,1710,TILE)
    for x in (1680,1682):
        b.fill(x,74,1706,x,74,1712,"air")
    b.fill(1681,74,1706,1681,75,1712,"air")
    b.fill(1681,74,1707,1681,74,1710,"deepslate_brick_slab")
    # 三间北屋的西山柱外，墨线南垂后西折。只收至翼柱，不接朱笔南伸的框。
    # 就檐前台明立北框。南框退入巷内一格，挑枋承转角，留原两路各自的转身位。
    b.fill(1682,68,1717,1683,69,1717,STONE)
    b.fill(1682,70,1717,1683,71,1717,"white_terracotta")
    b.fill(1682,72,1717,1683,72,1717,TILE)
    b.fill(1682,73,1717,1683,73,1717,"deepslate_tile_slab")
    b.set(1682,68,1716,PATH)
    b.set(1683,68,1716,STONE)
    b.set(1683,69,1716,EDGE)
    for x,z in ((1684,1713),(1683,1716)):
        b.fill(x,70,z,x,71,z,"stripped_spruce_log")
    b.fill(1684,72,1713,1684,72,1715,"dark_oak_log[axis=z]")
    b.fill(1683,72,1716,1684,72,1716,"dark_oak_log[axis=x]")
    b.fill(1684,73,1713,1684,73,1716,TILE)
    b.set(1683,73,1716,TILE)
    b.fill(1684,74,1713,1684,74,1716,"deepslate_brick_slab")
    b.set(1683,74,1716,"deepslate_brick_slab")


def _bamboo_inner_leaves_153(b):
    """书00004844后殿。明间两侧的分格较长，东次间外较短。扇芯、收扇和上槛高度推拟。"""
    for x, jamb in ((1636, 1721), (1644, 1721), (1651, 1722)):
        # 内槽顺梁。北段用下裙上格，留中扇口，旧灯下不另压横枋。
        b.fill(x, 71, 1718, x, 71, jamb-1, WOOD)
        b.fill(x, 72, 1718, x, 74, jamb-1, PAPER)
        b.fill(x, 71, jamb, x, 74, jamb, "stripped_spruce_log")
        b.fill(x, 75, 1718, x, 75, 1722, "dark_oak_log[axis=z]")
        b.fill(x, 75, 1724, x, 75, 1727, "dark_oak_log[axis=z]")
        # 南侧扇收至格南沿，避东山旧通路及明间向东的视线。
        b.fill(x, 71, 1725, x, 74, 1725, "spruce_trapdoor[open=true,facing=north]")
        if x == 1644:
            # 窗前旧案和花盆仍在原位，案上仅出短罩。
            b.fill(x, 74, 1726, x, 74, 1727, "spruce_fence")
        else:
            b.fill(x, 71, 1726, x, 74, 1726, "stripped_spruce_log")
            b.set(x, 71, 1727, WOOD)
            b.fill(x, 72, 1727, x, 74, 1727, PAPER)


def _bamboo_east_strip(b):
    """书00004844墨线。偏院门前两带及东夹道依檐位收分，不取向水中的朱改。"""
    # 三间南面、四档西面。扇线至外缘间的窄带只作檐下台明，未证另有一排外柱。
    b.fill(1684,68,1713,1699,68,1713,STONE)
    b.fill(1684,69,1713,1699,69,1713,EDGE)
    b.fill(1691,69,1714,1693,69,1714,"stone_brick_stairs[facing=north]")
    b.fill(1699,68,1735,1699,68,1746,STONE)
    b.fill(1699,69,1735,1699,69,1746,EDGE)
    for z in (1739,1740,1745,1746):
        b.set(1698,69,z,"stone_brick_stairs[facing=east]")

    # 横廊南阶东缘至第二档前石路还差三格，顺现有铺地收口。
    b.fill(1691,68,1736,1691,68,1738,PATH)

    # 横房东山以南的墨线夹道。小格与西侧短口同读，门式、灰砖与曲廊侧踏推拟。
    b.fill(1692,68,1716,1700,68,1717,PATH)
    b.fill(1700,69,1716,1700,71,1717,"air")
    for z in (1715,1718):
        b.set(1700,69,z,EDGE)
        b.fill(1700,70,z,1700,71,z,"stripped_spruce_log")
    b.fill(1700,72,1715,1700,72,1718,"dark_oak_log[axis=z]")
    b.fill(1701,68,1713,1702,68,1729,PATH)
    b.fill(1701,69,1729,1702,69,1729,"stone_brick_stairs[facing=south]")
    # 只在原岸干地收墙。北端接山柱，南端折一格接横廊，墙帽低于院内瓦顶。
    for x,z,X,Z in ((1701,1712,1702,1712),(1703,1712,1703,1729),(1704,1729,1704,1729)):
        b.fill(x,68,z,X,69,Z,STONE)
        b.fill(x,70,z,X,71,Z,"white_terracotta")
        b.fill(x,72,z,X,72,Z,TILE)
        b.fill(x,73,z,X,73,Z,"deepslate_tile_slab")
    # 纵排北端外侧墨线见小回折。只在廊台原有凹角放半级脚石，不另向水中搭台。
    b.set(1705,69,1731,"andesite_slab")
    # 旧水面留空。否则地基扩边会填去外侧这一线浅水。
    b.water(1705,1711,1705,1717)


def _bamboo_rear_courts(b):
    # 故宫书00004844转北。后排墨线西次宽、东次窄；明间朱框与前伸朱改同留在图证中。
    # 保持五间原台明与柱网。次间门扇收向内侧，剩余窗心、石踏和安扇方法均为推拟。
    b.fill(1639,69,1706,1641,69,1706,"air")
    b.fill(1637,69,1705,1643,70,1705,STONE)
    b.fill(1637,71,1705,1643,74,1705,PAPER)
    b.fill(1640,71,1705,1640,74,1705,"stripped_spruce_log")
    for l,h in ((1631,1634),(1647,1648)):
        b.fill(l,69,1706,h,69,1706,"stone_brick_stairs[facing=north]")
        b.fill(l,69,1705,h,69,1705,EDGE)
        b.fill(l,70,1705,h,73,1705,"air")
        b.fill(l,74,1705,h,74,1705,"dark_oak_log[axis=x]")
        for x,face in ((l-1,"east"),(h+1,"west")):
            b.fill(x,70,1705,x,74,1705,"stripped_spruce_log")
            b.fill(x,70,1704,x,73,1704,"spruce_trapdoor[facing="+face+",open=true]")

    b.fill(1647,68,1707,1648,68,1707,EDGE)

    # 北厅背后两道单线，按柱位收三院。横甬路口沿用旧铺面，不另加楼门。
    for x,a in ((1623,1707),(1657,1708)):
        b.fill(x,69,1706,x,69,1713,STONE)
        b.fill(x,70,1706,x,72,1713,"white_terracotta")
        b.fill(x,71,1714,x,72,1714,"white_terracotta")
        b.fill(x,73,1706,x,73,1714,TILE)
        b.fill(x,74,1706,x,74,1713,"deepslate_tile_slab")
        b.set(x,74,1714,TILE)
        b.fill(x,69,a,x,72,a+2,"air")
        for z in (a-1,a+3):
            b.set(x,69,z,EDGE)
            b.fill(x,70,z,x,72,z,"stripped_spruce_log")
        b.fill(x,72,a-1,x,72,a+3,"dark_oak_log[axis=z]")

    b.set(1657,68,1710,EDGE)

    # 东肩外，贴东山的小框与短门分开，后墙绕过东偏院三间。小框按倚山短披，
    # 沿岸收进，不垫水面，不取越出岸线的朱改。后巷留一格净宽。
    b.fill(1679,68,1699,1682,68,1702,STONE)
    b.fill(1680,67,1699,1682,67,1699,STONE)
    b.fill(1679,69,1699,1682,69,1699,STONE)
    b.fill(1679,70,1699,1682,72,1699,"white_terracotta")
    b.fill(1682,69,1700,1682,69,1702,STONE)
    b.fill(1682,70,1700,1682,72,1702,"white_terracotta")
    b.fill(1679,72,1702,1682,72,1702,"dark_oak_log[axis=x]")
    b.fill(1679,73,1699,1682,73,1701,TILE)
    b.fill(1679,74,1699,1682,74,1700,"deepslate_tile_slab")
    b.fill(1679,73,1702,1682,73,1702,"deepslate_tile_stairs[facing=north]")
    # 横墙短口紧靠西山，原台明不凿。
    b.fill(1679,69,1704,1680,71,1704,"air")
    b.fill(1679,72,1704,1681,72,1704,"dark_oak_log[axis=x]")
    b.fill(1679,68,1703,1680,68,1707,PATH)
    for x in range(1683,1701):
        b.fill(x,68,1702,x,69,1702,STONE)
        b.fill(x,70,1702,x,71,1702,"white_terracotta")
        b.set(x,72,1702,TILE)
        b.set(x,73,1702,"deepslate_tile_slab")
    # 贴水转角露出的六格草皮改为毛石脚，保留旧岸及其苔石。
    for x in (1692,1693,1694,1697,1698,1699):
        b.set(x,67,1702,"andesite")
    b.fill(1700,68,1703,1700,69,1703,STONE)
    b.fill(1700,70,1703,1700,71,1703,"white_terracotta")
    b.set(1700,72,1703,TILE)
    b.set(1700,73,1703,"deepslate_tile_slab")
    # 只锁住 studyI 既有浅水。否则墙脚外扩两格会把北岸折处的 23 格水填干。
    b.water(1691,1700,1700,1700)
    b.water(1692,1701,1702,1701)
    b.water(1701,1702,1702,1702)


def _late_south_ground(b):
    """样 1203 的天然图画前已成陆。淡设低石和疏木，不再把早期洲池与晚期前殿叠在一起。"""
    x,z=P(472,758)
    for dz in range(-39,40):
        r=round(65*(1-(dz/40)**2)**.5)
        l=x-r+round(4*sin(dz/5))
        u=x+r+round(3*cos(dz/7))
        b.land(l,z+dz,u,z+dz)
        # 卷五图55记录发掘驳石。埋入土下一至三格，仅示零星旧石，非考古测点。
        for c,d in ((l,1),(u,-1)):
            if 3<abs(dz)<32 and (c+dz)%13<8:
                b.fill(c,65,z+dz,c+d,66,z+dz,"andesite" if dz%3 else "tuff")
    _walk(b,(456,773),(465,771),(479,771),(488,768))
    _tree(b,483,770,772,"oak",10)
    _rock(b,480,770,5)
    _court_stones(b,x,z,[(-32,2,3,3),(-28,4,5,4),(-22,6,2,4),(-14,5,3,3),
                         (24,14,3,4),(30,11,5,3),(34,9,4,4),(41,10,3,3)])
    _tree(b,463,757,773,"spruce",14)
    _tree(b,481,762,774,"oak",10)
    _tree(b,460,764,775,"oak",11)


# 乾隆画中水池的早期形态。只留研究函数，不进入咸丰晚期版本。


def _lotus(b):
    # 南池连同小洲按《天然图画》前景和基准图复原，逐行留出自然岸。
    x,z=P(472,758)
    rnd=Random(7713)
    for dz in range(-39,40):
        r=round(65*(1-(dz/40)**2)**.5)
        left=x-r+round(4*sin(dz/5))
        right=x+r+round(3*cos(dz/7))
        shift=dz-24
        spaces=[(left,right)]
        if abs(shift)<13:
            span=round(18*(1-(shift/13)**2)**.5)
            spaces=[(left,x-11-span-1),(x-11+span+1,right)]
            b.land(x-11-span,z+dz,x-11+span,z+dz)
        for l,r in spaces:
            if l>=r:
                continue
            b.water(l,z+dz,r,z+dz)
            if dz<-26 or dz>19 or dz%3==0:
                for _ in range((r-l)//12):
                    b.set(rnd.randint(l,r),66,z+dz,"lily_pad")
    # 绢本前景，小洲上有偏冠的高松、向水面斜出的矮松和出地立石。
    # 南池的存废仍有疑，不把画上的水口强行移到咸丰地形上。
    _pine_islet(b,x-11,z+24)
    _islet_foot(b,x-11,z+24)
    _walk(b,(456,773),(465,771),(479,771),(488,768))
    _tree(b,483,770,772,"oak",10)
    _rock(b,480,770,5)
    _dock(b,474,747.5,3)


def _islet_foot(b,x,z):
    # 只收原有陆地内沿。图中近水有低平散石，松根仍在高处。岛外水和睡莲不动。
    isle={(i,j) for j in range(-12,13)
          for i in range(-18,19) if abs(i)<=round(18*(1-(j/13)**2)**.5)}
    land=isle.copy()
    rnd=Random(1731)
    for level in (66,67):
        edge={(i,j) for i,j in land if any((i+a,j+c) not in land
                 for a,c in ((1,0),(-1,0),(0,1),(0,-1)))}
        for i,j in sorted(edge):
            a,c=x+i,z+j
            if b.get(a,68,c) is not None or b.get(a,69,c) is not None:continue
            b.land(a,c,a,c,level)
            b.set(a,level-1,c,"andesite" if level==66 else "tuff")
            b.set(a,level,c,rnd.choice(("stone","andesite","mossy_cobblestone","tuff")
                         if level==66 else ("grass_block","grass_block","moss_block","andesite")))
        land-=edge


def _pine_islet(b,x,z):
    for i,h,s in ((-5,14,-1),(7,9,1)):
        a=x+i
        b.set(a,68,z,"grass_block")
        b.branch(a,69,z,a+s,66+h,z-1,"spruce_log")
        for dx,dz,dy,width in ((0,1,1,3),(5,-2,0,4),(-3,2,-2,3),(6,2,-4,3)):
            u=a+dx*s
            v=z+dz
            y=68+h+dy
            b.branch(a+s,64+h,z-1,u,y,v,"spruce_log")
            for j in range(2):
                for di in range(-width,width+1):
                    for dj in range(-2,3):
                        if di*di+(dj*1.35)**2>(width-j)**2:continue
                        if b.get(u+di,y+j,v+dj) is None:
                            b.set(u+di,y+j,v+dj,"spruce_leaves[persistent=true]")
    _court_stones(b,x,z,[(-12,-2,2,2),(-8,-1,5,1),(-2,0,4,2),(0,-3,7,1),
                         (3,-2,4,1),(8,-3,2,2),(12,-1,2,2),(14,0,1,1)])


def _tong_room(b,x,z,a=9,d=4,face="s",*,five=False,red=False,
               doors=(0,),back=(),sides=(),wide=False):
    """绢本第六景的小悬山，灰槛墙、支摘窗、柱前廊。坐标为柱中。"""
    from timber import _Frame,_roof
    t=_Frame(b,x,z,face)
    post=POST if red else "stripped_warped_stem"
    axes=(-15,-9,-3,3,9,15) if five else (-a,-3,3,a)
    t.f(-a-1,69,-d-1,a+1,69,d+1,EDGE)
    t.f(-a,69,-d,a,69,d,WOOD)
    # 进深较浅的小榭只退一格。厅面退二格，角柱与山墙分开。
    front=d-(1 if d<=3 else 2)
    t.f(-a,69,front+1,a,69,d,PATH)
    for end in (-a,a):
        t.f(end,70,-d,end,70,front,STONE)
        t.f(end,71,-d,end,75,front,"white_terracotta")
        t.f(end,76,-d,end,76,d,BEAM)
        if end in sides:
            t.f(end,70,-1,end,74,1,"air")
            t.f(end,75,-2,end,75,2,BEAM)
            for k in (-2,2):
                t.f(end,70,k,end,74,k,"stripped_spruce_wood")
    for v,openings,s in ((-d,back,-1),(front,doors,1)):
        t.f(-a,75,v,a,75,v,BEAM)
        t.f(-a,76,v,a,76,v,TEAL)
        for l,r in zip(axes,axes[1:]):
            m=(l+r)//2
            if m in openings:
                # 折扇退在门边，亮子留木格。门道净三格。
                for sign in (-1,1):
                    i=m+sign*2
                    if l<i<r:
                        t.f(i,70,v,i,71,v,"mangrove_planks")
                        t.f(i,72,v,i,74,v,"dark_oak_fence")
                t.f(m-1,74,v,m+1,74,v,"spruce_fence")
                t.f(m-1,69,s*(d+2),m+1,69,s*(d+2),t.stairs("stone_brick",2 if s>0 else 0))
            else:
                t.f(l+1,70,v,r-1,70,v,STONE)
                t.f(l+1,71,v,r-1,71,v,"stripped_spruce_wood")
                t.f(l+1,72,v,r-1,74,v,PAPER)
                t.f(l+1,74,v,r-1,74,v,"spruce_fence")
                if wide and (s>0 or red) and abs(m)<=7:
                    t.f(l+1,72,v,r-1,74,v,"air")
                    t.f(l+1,74,v,r-1,74,v,"spruce_trapdoor[half=top]")
                else:
                    t.f(m,72,v,m,74,v,"spruce_fence")
    for v in (-d,d):
        t.f(-a,75,v,a,75,v,TEAL)
        t.f(-a,76,v,a,76,v,t.beam("dark_oak_log"))
    for u in axes:
        for v in (-d,front,d):
            t.s(u,70,v,EDGE)
            t.f(u,71,v,u,75,v,post)
        t.f(u,76,-d,u,76,d,t.beam("spruce_log",1))
        if abs(u)<a:
            t.s(u,75,d+1,t.stairs("warped",2,True))
    _roof(t,77,2*a+1,2*d+1,1,"juan","gray","study",axes)
    for i in (-1,1):
        u,v=t.pt((a-2)*i,0)
        _lamp(b,u,70,v,4)
    if wide:
        for k in (-4,4):
            t.s(k,74,d,"lantern[hanging=true]")


def _tong_gate(b,x,z,side=False):
    """只在墙头开口，灰瓦压顶，门扇靠边收。"""
    from timber import _Frame
    t=_Frame(b,x,z,"e" if side else "s")
    t.f(-1,69,-1,1,72,1,"air")
    t.f(-2,73,-1,2,73,1,BEAM)
    t.f(-3,74,-1,3,74,1,TILE)
    t.f(-3,75,0,3,75,0,"deepslate_tile_slab")
    for i in (-2,2):
        t.s(i,69,0,EDGE)
        t.f(i,70,0,i,72,0,POST)
        t.f(i,69,-1,i,72,-1,"mangrove_planks")
        t.s(i,71,-1,"dark_oak_planks")
        t.s(i,73,1,TEAL)


def _tong_west(b):
    # 样1704、1203西路房列。主院西墙以西又折出一组，西侧长屋山面朝南。
    # 进出方向与各院大小有别，四院角门的开启取通行方案。
    for chain in (
            ((1540,1604),(1540,1496),(1560,1496),(1560,1512),(1561,1512)),
            # 榭后三间自身收住院界，不在窗后再砌一道实墙。西南短窗间贴墙转折。
            ((1561,1528),(1560,1528),(1560,1530),(1540,1530)),
            ((1540,1568),(1568,1568)),((1568,1538),(1568,1604),(1540,1604)),
            ((1540,1496),(1540,1476),(1503,1476),(1503,1514),(1510,1514),
             (1510,1526),(1526,1526),(1526,1514),(1540,1514))):
        for a,c in zip(chain,chain[1:]):
            wall(b,a[0],69,a[1],*c)
    # 各进串行，西北转折小院从东侧两门进出，空地不作另一排房。
    for X,Z,L,K in ((1551,1499,1553,1576),(1515,1498,1555,1500),
                    (1529,1493,1531,1510),(1510,1494,1536,1496),
                    (1534,1495,1536,1499),(1514,1496,1516,1499),(1517,1509,1552,1511),(1520,1510,1522,1518),(1518,1516,1521,1518),
                    (1552,1519,1562,1521),(1548,1554,1553,1556),
                    (1540,1571,1557,1573),(1556,1572,1558,1595),
                    (1546,1593,1574,1595),(1547,1587,1550,1595)):
        b.fill(X,68,Z,L,68,K,PATH)
    for x,z in ((1540,1499),(1540,1510),(1540,1572),(1568,1560),(1568,1594)):
        _tong_gate(b,x,z,True)
    for z in (1530,1568):
        _tong_gate(b,1552,z)
    # 北端伸出部分。厅下天井，折墙收窄处另有一座纵屋。
    _tong_room(b,1524,1482)
    _tong_room(b,1508,1495,8,3,"e")
    _tong_room(b,1516,1517,7,3,"e")
    _study(b,1520,70,1481,2)
    _couch(b,1529,70,1480,2,"green")
    for z in (1495,1517):
        u=1508 if z==1495 else 1516
        b.fill(u-2,70,z-5,u-2,72,z-2,"bookshelf")
        b.set(u-1,70,z-3,"lectern[facing=east]")
        b.fill(u-2,70,z+3,u,70,z+5,WOOD)
        b.fill(u-1,71,z+3,u,71,z+5,"green_carpet")
    # 余三院沿西墙串联。南院和中院各有横、纵三间，北院直通榭后。
    _tong_room(b,1545,1510,8,3,"e",back=(0,))
    _tong_room(b,1552,1540,8,4,back=(0,))
    _tong_room(b,1545,1555,7,3,"e")
    _tong_room(b,1557,1579,9,5,back=(0,))
    _tong_room(b,1544,1588,8,3,"e")
    # 第六景纵屋朝南的山面，上抹灰，下部约三分之一露砖。
    # 山尖两层枋头只借青绿和素木分色，檐下不补未识的额文。
    for z in (1518,1562):
        b.fill(1543,71,z,1546,71,z,STONE)
        for dx in range(-3,4):
            b.set(1545+dx,76,z,TEAL if not dx or abs(dx)==3 else "stripped_spruce_log[axis=x]")
        b.set(1545,77,z,TEAL)
        b.set(1545,77,z+1,"warped_slab")
        for x in (1542,1545,1548):
            b.set(x,76,z+1,"warped_stairs[facing=north,half=top]")
    for u,v in ((1545,1510),(1545,1555),(1544,1588)):
        b.fill(u-2,70,v+2,u-2,72,v+5,"bookshelf")
        # 通往西北院的一间，案连两端矮凳都退过明间三格门幅。
        at=v-(4 if v==1510 else 3)
        _table(b,u,70,at,"tea")
        if v==1510:
            for i,side in ((-1,"west"),(1,"east")):
                b.set(u+i,71,at,f"dark_oak_stairs[facing={side},half=top]")
    for x,z in ((1552,1540),(1557,1579)):
        _couch(b,x+5,70,z-2,2,"green")
        _table(b,x-5,70,z-1,"ink")
        b.fill(x+7,70,z,x+7,73,z+1,"bookshelf")
    _tree(b,445,664,885,"oak",13)
    _tree(b,454,676,886,"oak",12)
    # 西北天井点石，矮墙留白，门道外不立题额。
    for x,z,h in ((1522,1503,2),(1523,1503,3),(1523,1504,1),(1524,1503,2),
                  (1557,1506,1),(1557,1507,3),(1558,1507,2),(1547,1525,1),
                  (1548,1525,2),(1562,1555,2),(1563,1555,3),(1562,1556,1)):
        b.fill(x,69,z,x,68+h,z,"andesite" if h==2 else "tuff")
        if h==1:
            b.set(x,70,z,"azalea_leaves[persistent=true]")


    # 第六景绢本左下小院。向南三楹的青柱、朱色门裙和两边槛窗。
    # 中扇靠边折收，依画面做窄扇分格，不将无法辨字的横额另命名。
    for m in (1551,1563):
        for k in (-2,0,2):
            b.set(m+k,72,1582,"birch_fence")
        b.fill(m-2,73,1582,m+2,73,1582,"birch_fence")
        b.fill(m-2,74,1582,m+2,74,1582,"spruce_fence")
        b.fill(m-2,71,1582,m+2,71,1582,"stripped_dark_oak_log[axis=x]")
    for s in (-1,1):
        t=1557+2*s
        b.set(t,70,1582,"stripped_mangrove_log")
        b.set(t,71,1582,"mangrove_planks")
        b.fill(t,72,1582,t,73,1582,"birch_fence")
        b.set(t,74,1582,"dark_oak_planks")
    b.fill(1556,74,1582,1558,74,1582,"birch_fence")


def _tong_sluice(b,x,z,s):
    # 《圆明园的故事》页40说池有青石驳岸、两边有闸口。
    # 以短岸为两端，水退入石槽，下闸封口。所在端与木石做法均推拟。
    # 不延伸猜测的暗沟，不接后湖地表水域。
    a=x+s*14
    b.fill(a,64,z-2,a+s*2,68,z+2,"andesite")
    for k in (-3,3):
        b.fill(a,65,z+k,a,67,z+k,"tuff")
    for k in (-1,1):
        b.fill(a,65,z+k,a,68,z+k,"polished_andesite")
        b.set(a,69,z+k,"stone_brick_slab")
        b.fill(a+s,66,z+k,a+s,69,z+k,"stripped_spruce_log")
        b.set(a+s,70,z+k,"dark_oak_slab")
    b.set(a,65,z,"water")
    b.fill(a,66,z,a,67,z,"air")
    b.set(a,68,z,EDGE)
    b.fill(a+s,65,z,a+s,68,z,"spruce_planks")
    b.set(a+s,69,z,"dark_oak_log[axis=z]")
    b.fill(a+s*2,68,z-2,a+s*2,68,z+2,PATH)
    # 池口对面仍是石岸。桥下保持原来的过水高度。
    for k in (-1,1):
        for i in range(4,14):
            t=x+i*s
            b.fill(t,65,z+k*4,t,66,z+k*4,"andesite" if i%5 else "tuff")
            if i%4:
                b.set(t,67,z+k*4,"stone")


def _tong_chambers(b,x):
    # 页40确指正殿安床、炕。分居东西与尺寸、床罩、炕案均为补配。
    b.fill(x-13,70,1528,x-6,70,1529,"polished_andesite")
    b.fill(x-13,70,1530,x-6,70,1530,"stripped_spruce_log[axis=x]")
    b.fill(x-12,71,1528,x-7,71,1529,"blue_carpet")
    for k in (-13,-6):
        b.fill(x+k,71,1528,x+k,71,1529,"spruce_slab")
    b.fill(x-10,71,1529,x-9,71,1529,"dark_oak_slab[type=top]")
    b.set(x-10,72,1529,"white_carpet")
    b.set(x-9,72,1529,"flower_pot")
    b.fill(x-11,70,1531,x-8,70,1531,"spruce_slab")
    # 罩床并铺，前柱收细，床足让出横过明间的走道。
    for a in (x+10,x+13):
        b.fill(a,70,1528,a,73,1528,BEAM)
        b.set(a,70,1531,BEAM)
        b.fill(a,71,1531,a,72,1531,"dark_oak_fence")
        b.set(a,73,1531,BEAM)
    b.fill(x+10,74,1528,x+13,74,1531,"dark_oak_slab")
    b.fill(x+11,70,1528,x+12,72,1528,"light_gray_wool")
    b.fill(x+11,73,1528,x+12,73,1531,"warped_planks")
    for a in (x+11,x+12):
        b.set(a,70,1529,"cyan_bed[facing=north,part=head]")
        b.set(a,70,1530,"cyan_bed[facing=north,part=foot]")
    b.fill(x+14,70,1531,x+14,73,1534,"bookshelf")
    b.set(x+13,70,1534,"lectern[facing=west]")
    b.fill(x+7,70,1534,x+9,70,1534,"spruce_planks")
    b.set(x+8,71,1534,"flower_pot")
    # 绢本正殿明间有暗色横额，题文取页40所记。保留走廊下的视线。
    _tablet(b,x,75,1537,"碧桐書院")
    # 页41图1甬路的浅色横石和纵向镶边。仅借铺法，照片未注明具体一段。
    for v in range(1540,1559):
        b.fill(x-1,68,v,x+1,68,v,EDGE)
        for side in (-2,2):
            b.set(x+side,68,v,"stone_bricks")


def _tong_returns(b,u):
    """池西折廊。绢本见近段西端窄窗与后段向南的窗扇，按两厅与榭之间的余地收口。"""
    stem="stripped_warped_stem"
    # 近段向西多出一个短间，接住纵屋山面与院界之间的空隙。
    a=u-5
    b.fill(a,69,1530,u-3,69,1534,STONE)
    b.fill(a,70,1530,u-3,70,1530,STONE)
    b.fill(a,71,1530,u-3,73,1530,"white_terracotta")
    b.fill(a,70,1531,a,70,1533,STONE)
    b.fill(a,71,1531,a,73,1533,"white_terracotta")
    b.fill(a,74,1530,a,74,1534,"dark_oak_log[axis=z]")
    b.fill(a+1,74,1530,u-3,74,1530,"dark_oak_log[axis=x]")
    b.fill(a+1,74,1534,u-3,74,1534,"dark_oak_log[axis=x]")
    b.fill(a-1,75,1530,u-3,75,1534,TILE)
    for d in (-1,1):
        b.fill(a-1,75,1532+3*d,u-3,75,1532+3*d,"deepslate_tile_slab")
        b.fill(a-1,76,1532+d,u-3,76,1532+d,"deepslate_tile_slab")
    b.fill(a-1,76,1532,u-3,76,1532,"polished_deepslate")
    # 砖脚与小厅后柱相接，止于下槛。墙帽在两端山柱处收住。
    b.set(u-4,69,1535,EDGE)
    b.set(u-4,70,1535,STONE)
    b.set(u-4,71,1535,"deepslate_tile_slab")
    for v in (1513,1527,1531):
        b.set(u-4,73,v,"air")
    # 南片自西至东两扇、四扇、四扇，后段只合山面以东的一跨。
    # 前者望庭，后者朝池。入榭的两处直角与南廊池侧保持敞通。
    for z,posts in ((1534,(a,u-2,u+3,u+8)),(1508,(u+3,u+8))):
        for m in posts:
            b.set(m,70,z,EDGE)
            b.fill(m,71,z,m,73,z,stem)
        for l,r in zip(posts,posts[1:]):
            b.fill(l+1,70,z,r-1,70,z,STONE)
            b.fill(l+1,71,z,r-1,71,z,"stripped_spruce_log[axis=x]")
            b.fill(l+1,72,z,r-1,73,z,"oak_fence")
    # 榭后门并去重檐低枋，两侧旧窗向小院透光。下槛按青色横木接柱。
    for j in (-7,4):
        b.fill(u-3,71,1520+j,u-3,71,1523+j,"stripped_warped_stem[axis=z]")


def _tong_pool(b):
    # 样1203的长池中央留一条过道。以正殿30格柱跨折算，全长约26格、宽7格。
    x,z=P(461,668)
    b.water(x-13,z-3,x+13,z+3)
    # 池底沿用原地层，青石砌护止于岸脚。
    for s in (-1,1):
        # 图57的层石和浅色压顶。桥口留五格，石栏只在两岸临水的中段续接。
        b.fill(x-14,64,z+4*s,x+14,66,z+4*s,"andesite")
        b.fill(x-14,67,z+4*s,x+14,68,z+4*s,EDGE)
        b.fill(x+14*s,64,z-3,x+14*s,66,z+3,"tuff")
        b.fill(x+14*s,67,z-3,x+14*s,68,z+3,EDGE)
        for j in range(-12,13,4):
            b.set(x+j,67,z+4*s,PATH)
        for side in (-1,1):
            for i in range(4,13):
                u,v=x+i*side,z+4*s
                b.set(u,69,v,"polished_diorite_slab")
                if i in (4,12):
                    b.set(u,69,v,"polished_diorite")
                    b.set(u,70,v,"polished_diorite_slab")
        _tong_sluice(b,x,z,s)
    _bridge(b,(461,666.5),(461,669.5),r=3,rise=0,stone=True,rails=False)
    # 图57层石与书院青石岸记述互参。台口露面分层错缝，翼墙接顺长岸。
    # 泛用桥的埋脚和五格水口不动。砌层高、石缝及挑出的板沿系推拟。
    stone=("andesite","stone","tuff","andesite")
    for s in (-1,1):
        for i in range(-3,4):
            for j in (3,4):
                for y in range(64,68):
                    b.set(x+i,y,z+s*j,stone[((i+3+(y%2)*2)//3+j+y)%4])
        # 两侧石板下口退半格，梁端搭在台身上方，板面和栏柱落脚不变。
        b.fill(x+3*s,67,z-2,x+3*s,67,z+2,"polished_andesite_slab[type=top]")
    # 桥面两旁的石栏止于驳岸，南北都让出横过桥头的岸路。孔及台身不动。
    for s in (-1,1):
        p=x+3*s
        b.fill(p,69,z-4,p,69,z+4,"diorite_wall")
        for v in (z-4,z+4):
            b.set(p,69,v,"polished_diorite")
            b.set(p,70,v,"polished_diorite_slab")
            b.set(p+s,69,v,"polished_diorite_slab")
            b.set(p+s,70,v,"air")
    # 两廊均从榭山面绕入厅的西山，不另设台阶。转角留通行宽度。
    u=x-24
    for side,end in ((-1,1506),(1,1532)):
        gallery(b,u,69,z+8*side,u,end,width=5)
        gallery(b,u-2,69,end,x-16,end,width=5)
        b.fill(u-1,70,end-1,u+1,73,end+1,"air")
    _tong_room(b,u,z,8,3,"e",sides=(-8,8),back=(0,),wide=True)
    # 南次间贴西墙作坐榻，北次间靠窗置茶几，榭心净留三格。
    b.fill(u-2,70,z+3,u-1,70,z+6,BEAM)
    b.fill(u-2,71,z+4,u-1,71,z+5,"green_carpet")
    for k in (3,6):
        b.fill(u-2,71,z+k,u-1,71,z+k,"spruce_slab")
    for k in (-6,-4):
        b.set(u+1,70,z+k,"dark_oak_fence")
    # 案面两端做牙头，下承细足。保留南榻、北案的原有推设。
    b.set(u+1,71,z-5,"dark_oak_slab[type=top]")
    for k,side in ((-6,"north"),(-4,"south")):
        b.set(u+1,71,z+k,f"dark_oak_stairs[facing={side},half=top]")
    b.set(u+1,72,z-5,"flower_pot")
    b.set(u-2,70,z-5,"spruce_stairs[facing=west]")
    # 院内三楹前宇与最南横排分开。南北两厅隔水相望，均为五楹。
    # 样1203局部，两厅同宽，北厅较深。校柱面进深12、10，缩小桥头退距。
    # 内罩自北壁起，南端并入明间柱。先做罩，再由柱身收住两端。
    for i,shape in ((-3,"round"),(3,"square")):
        _screen(b,x+i,70,1532,shape=shape)
        b.fill(x+i,70,1528,x+i,76,1528,BEAM)
    for v,d in ((1506,6),(1532,5)):
        _tong_room(b,x,v,15,d,five=True,red=(v==1532),
                   back=(0,) if v==1532 else (),sides=(-15,),wide=True)
        b.fill(x-16,70,v-1,x-15,73,v+1,"air")
        b.fill(x-16,74,v-1,x-16,74,v+1,BEAM)
    b.fill(x-1,69,1525,x+1,69,1525,"air")
    b.fill(x-1,69,1526,x+1,69,1526,"stone_brick_stairs[facing=south]")
    _tong_returns(b,u)
    _tong_chambers(b,x)
    # 后照殿北檐下长案，北侧不放座，避免椅背穿入槛墙。
    for t in (x-8,x-4):
        b.set(t,70,1502,"dark_oak_fence")
    b.fill(x-8,71,1502,x-4,71,1502,"dark_oak_slab[type=top]")
    b.fill(x-7,72,1502,x-6,72,1502,"white_carpet")
    b.set(x-5,72,1502,"black_carpet")
    b.set(x-4,72,1502,"candle[lit=true]")
    b.set(x-6,70,1504,"spruce_stairs[facing=south]")
    _couch(b,x+9,70,1502,3,"green")
    b.fill(x-3,70,1501,x+3,71,1501,"bookshelf")
    b.set(x+1,72,1501,"potted_azalea_bush")
    b.set(x-2,72,1501,"lantern")
    _table(b,x+6,70,1507,"ink")


def _tong_paling_toe(b):
    """西栅前景。据第六景绢、刻本取栅脚断续的低石与树身，保留原门净空。"""
    # 山嘴到篱下留旧横径。石只作局部起伏，不按墨点逐个砌筑。
    for x,z,rock in (
        (1520,1554,"tuff"),(1521,1554,"cobblestone_slab"),
        (1520,1555,"andesite_slab"),(1522,1555,"andesite_slab"),
        (1526,1557,"andesite_slab"),(1527,1557,"mossy_cobblestone"),
        (1528,1557,"andesite_slab"),(1535,1557,"cobblestone_slab"),
        (1536,1557,"andesite_slab"),
        (1517,1559,"cobblestone_slab"),(1518,1559,"andesite_slab"),
        (1520,1559,"tuff"),(1521,1559,"andesite_slab"),
        (1524,1561,"andesite_slab"),(1525,1561,"mossy_cobblestone"),
        (1526,1561,"cobblestone_slab")):
        b.set(x,68,z,"stone")
        b.set(x,69,z,rock)

    # 画上树干压住东段竖栅，右侧露浅隙。只取向西分枝的花树轮廓，
    # 花色取绢本，不定树种、株龄或晚期存年。枝下让开外沿旧路。
    b.set(1528,68,1561,"dirt")
    b.fill(1528,69,1561,1528,72,1561,"oak_log")
    b.fill(1526,72,1561,1527,72,1561,"oak_log[axis=x]")
    b.fill(1526,73,1561,1526,76,1561,"oak_log")
    b.fill(1524,74,1561,1525,74,1561,"oak_log[axis=x]")
    b.fill(1528,73,1561,1528,74,1561,"oak_log")
    b.fill(1528,74,1559,1528,74,1560,"oak_log[axis=z]")
    b.fill(1526,75,1562,1526,75,1563,"oak_log[axis=z]")
    for x,y,z in ((1524,75,1561),(1526,77,1561),(1526,76,1563),
                  (1528,75,1559),(1528,74,1562)):
        for u,h,v in ((0,0,0),(1,0,0),(-1,0,0),(0,0,1),(0,0,-1),
                      (-1,0,-1),(0,1,0),(-1,1,0),(0,-1,0)):
            if not b.get(x+u,y+h,z+v):
                b.set(x+u,y+h,z+v,("cherry_leaves" if (x+u+2*v+h)%3 else
                                   "flowering_azalea_leaves")+"[persistent=true]")


def _tong_hill_entry(b):
    """书院西山口至池西折廊。只理本段铺面，不挪地势、台阶和原门。"""
    # 绢本第六景与刻本见山口竖栅，东段两立边间留白。沿用至晚期、
    # 材质及开口均推拟。栅线内地面同高，升坡在西端之外。东头止于纵屋背墙出檐下。
    for x in range(1504,1540):
        if 1531 <= x <= 1533:
            b.set(x,72,1558,"stripped_oak_log[axis=x]")
            continue
        upright = x in (1504,1508,1512,1518,1524,1530,1534,1539)
        b.fill(x,69,1558,x,72,1558,
               "stripped_oak_log" if upright else "birch_fence")
        if x < 1539:
            b.set(x,73,1558,"birch_slab")
    # 西来旧甬道曾直抵无门的纵屋，墙根至屋内的埋段还原基石。
    # 沿原山口小径收至栅隙，再随墙南折，入既有的西门。
    b.fill(1540,68,1559,1549,68,1561,"stone")
    b.fill(1534,68,1559,1539,68,1561,"grass_block")
    b.fill(1534,68,1562,1535,68,1562,"grass_block")
    for x,z in ((1522,1568),(1523,1567),(1524,1567),(1525,1566)):
        b.fill(x,68,z,x,68,1568 if x == 1522 else 1569,"grass_block")
    for x in range(1531,1534):
        b.fill(x,68,1557,x,68,1559,"gravel")
        b.set(x,68,1558,EDGE)
    b.set(1531,68,1560,PATH)
    for z in range(1563,1572):
        u = 1532 if z <= 1566 else 1533 if z <= 1568 else 1534
        b.fill(u-1,68,z,u+1,68,z,PATH)
    b.fill(1531,68,1566,1533,68,1566,EDGE)
    b.fill(1533,68,1569,1535,68,1569,EDGE)

    # 西路中厅阶沿借书院遗址甬路的浅色横石和窄边。原三格中路照留。
    b.fill(1547,68,1546,1550,68,1546,EDGE)
    b.fill(1554,68,1546,1557,68,1546,EDGE)
    b.fill(1554,68,1547,1557,68,1547,PATH)
    b.fill(1554,68,1548,1557,68,1548,STONE)
    b.fill(1550,68,1547,1550,68,1553,STONE)
    b.fill(1550,68,1557,1550,68,1558,STONE)
    # 样1203池西南的单线接横廊。避开窄槛窗，错一格接廊柱。
    wall(b,1568,69,1536,1568,1537)
    wall(b,1567,69,1535,1567,1536)


def _tong_west_spur(b):
    """西北小院外的山嘴。样1704、1203与书00005462均有向南转的山脚。
    由西栅内旧整地面接向北坡肩。坡缝、石级、花木取意第六景，未据以定泉渠。
    """
    # 从 (1508,1534) 向南逐行，数字为比院坪高出的整格，a 至 d 各添半格。
    # 北侧留低鞍接旧坡肩，东脚让出原有土径，南面收在栅内，不截栅西的绕口。
    profile = (
        ".....11a",
        ".....11a",
        ".....a1a",
        "...aa11",
        "..111111a",
        ".112b2b11",
        ".1b222211",
        "112322c31a",
        "12233333211",
        "a233334d211",
        "1b2334443211",
        "1223344d22111",
        "12b333333c221",
        ".1233333222211a",
        ".1123c222222111a",
        "..1b2222212b1111a",
        "...1111222111111",
        "......11111111",
        "........111a1",
        ".........a1.a",
        "..........1",
    )
    ledge = ("andesite","tuff","stone","tuff","mossy_cobblestone")
    for z,row in enumerate(profile,1534):
        for x,c in enumerate(row,1508):
            if c == ".":
                continue
            half = c in "abcd"
            n = "abcd".index(c) if half else int(c)
            pick = (x*3 + z*7 + x*z) % len(ledge)
            b.set(x,68,z,"dirt" if n else "stone")
            for h in range(1,n+1):
                top = "grass_block" if pick not in (1,4) else "moss_block"
                if (x,z) in ((1514,1535),(1514,1537),(1514,1540),(1515,1542),
                             (1515,1544),(1515,1546),(1516,1546),(1518,1546),
                             (1519,1547),(1519,1548),(1519,1550),(1519,1551)):
                    top = "coarse_dirt"
                # 夹脚处露低石，背面覆土，不照绢本的峰高砌垂直峭壁。
                exposed = half or (z >= 1546 and h > 1 and x <= 1516) or (x < 1512 and h >= 2)
                b.set(x,68+h,z,ledge[(pick+h)%len(ledge)] if exposed else
                      top if h == n else "dirt")
            if half:
                b.set(x,69+n,z,"cobblestone_slab" if pick in (0,3) else "andesite_slab")

    # 坡上花树在绢本与后出画本中疏密不同，只取一株斜出的小树。树种不定。
    b.fill(1511,72,1544,1511,75,1544,"oak_log")
    b.fill(1509,75,1544,1510,75,1544,"oak_log[axis=x]")
    b.fill(1511,76,1544,1511,77,1544,"oak_log")
    b.fill(1511,76,1545,1511,76,1546,"oak_log[axis=z]")
    b.fill(1511,77,1542,1511,77,1543,"oak_log[axis=z]")
    for a,y,k,r in ((1509,76,1544,1),(1511,78,1542,2),(1511,77,1546,1),
                    (1512,78,1545,1),(1511,78,1544,1)):
        for x in range(a-r,a+r+1):
            for z in range(k-r,k+r+1):
                if (x-a)**2+(z-k)**2 > r*r+1:
                    continue
                j = (3*x+z+y)%5
                if not b.get(x,y,z):
                    b.set(x,y,z,("flowering_azalea_leaves" if j in (1,2) else
                                 "azalea_leaves")+"[persistent=true]")
                if (x==a and z==k) or (r>1 and j==0 and x in (1510,1511)):
                    b.set(x,y+1,z,"flowering_azalea_leaves[persistent=true]")


def _tong_west_footpath(b):
    """山口内的素土支径及西麓小院外露墙脚。"""
    # 绢本树后留浅色曲带，借坡肩到栅隙，属通行推拟。保留原有一级高差，
    # 用原坡顶草土兜住踏脚旁的地势，避免铺径时自动压低这段山嘴。
    for z in range(1531,1534):
        b.fill(1512,69,z,1518 if z == 1533 else 1517,69,z,"grass_block")
    for x in (1516,1517):
        b.set(x,69,1533,"coarse_dirt")
        b.set(x,69,1534,"andesite_slab" if x == 1516 else "cobblestone_slab")
    # 按从北到南的行序留出脚宽，错开东侧花草。止于原篱门内沿。
    widths = ((1516,1518),(1517,1520),(1519,1521),(1520,1522),(1522,1523),
              (1522,1524),(1523,1525),(1524,1526),(1525,1527),(1526,1527),
              (1527,1527),(1527,1529),(1528,1530),(1529,1530),(1530,1531),
              (1530,1531),(1530,1532),(1532,1533),(1532,1533),(1531,1532),
              (1531,1532),(1531,1533))
    for z,(lo,hi) in enumerate(widths,1535):
        for x in range(lo,hi+1):
            b.set(x,68,z,"gravel" if (x+2*z)%5 == 0 else "coarse_dirt")
    # 第六景白墙下不规则石脚，两段转角相咬。房座、槛石和柱脚照旧。
    skirt = ("dripstone_block","dripstone_block","tuff","andesite",
             "andesite","dripstone_block","tuff","tuff","dripstone_block")
    for z in (1575,1576,1577,1578,*range(1598,1605)):
        b.set(1540,69,z,skirt[(z-1598)%len(skirt)])
    for x in range(1541,1568):
        b.set(x,69,1604,skirt[(6+x-1540+(x-1540)//11)%len(skirt)])


def _tong_rock(b):
    # 样1704两桥间石上近六角图形。样1203仅辨石丘，晚期存否未定。
    a,c=1516,1604
    for i in range(-10,11):
        for j in range(-9,10):
            k=i*i+2*j*j
            if k>117+(i+3*j)%8:
                continue
            h=73 if max(abs(i),abs(j))<=4 else 69+max(0,(110-k)//31)+(i+3*j)%3
            b.fill(a+i,68,c+j,a+i,h,c+j,("tuff","stone","andesite")[(i+j)%3])
    pavilion(b,a,74,c,9,sides=6,h=6)
    for s,face in ((1,"north"),(-1,"south")):
        for k in range(6):
            v=c+(10-k)*s
            b.fill(a-1,68,v,a+1,68+k,v,STONE)
            b.fill(a-1,69+k,v,a+1,69+k,v,"stone_brick_stairs[facing="+face+"]")
            b.fill(a-1,70+k,v,a+1,73+k,v,"air")
    b.fill(a-1,68,1561,a+1,68,1593,PATH)
    b.fill(a-1,68,1615,1536,68,1617,PATH)
    b.fill(1534,68,1571,1536,68,1615,PATH)
    b.fill(1534,68,1571,1540,68,1573,PATH)


def _tong_south_rail(b):
    """绢本第六景平桥。顺桥板缝，两侧朱栏青帽。沿用地盘两端和原排桩。"""
    for k in range(64):
        x,z=1588-round(4*k/63),1636+k
        h=68+round(3*(1-(2*k/63-1)**2))
        # 只换同高度的面板与边木。两端、六道踏板和桥下净空不动。
        for d in (-3,-1,1,3):
            b.set(x+d,h,z,"stripped_spruce_log[axis=z]" if abs(d)==1 else "spruce_log[axis=z]")
        for sign in (-1,1):
            a=x+3*sign
            # 绢本两坡之间一段只画两对柱，御制诗刻本同。水粉本连画朱栏。
            # 在现有高段择一个柱距表现开敞，两端仍照旧收栏，不推作活动桥。
            if 30<k<36:
                b.set(a,h+1,z,"air")
            elif k%6==0 or k==63:
                b.set(a,h+3,z,"waxed_oxidized_cut_copper_slab")
            else:
                b.set(a,h+2,z,RAIL)
        # 桥轴西偏四格。换列处在原桥面内收角，各占一道边板，留四格以上直路。
        if k and x!=1588-round(4*(k-1)/63):
            for a,c in ((x-2,z),(x+3,z-1)):
                b.set(a,h,c,"spruce_log[axis=x]")
                b.fill(a,h+1,c,a,h+2,c,RAIL)


def _tong_outer_rows(b):
    """样1704、1203。池东三列，东南折出长院，北墙外另有对屋。"""
    # 阶、开扇与院内甬路取通行方案。南口不设跨水构件。
    for x,z,X,Z in (
            (1609,1516,1628,1518),(1615,1516,1617,1559),
            (1626,1511,1628,1521),(1626,1533,1628,1542),
            (1615,1537,1628,1539),(1626,1554,1628,1559),
            (1615,1558,1628,1560),(1622,1559,1624,1603),
            (1607,1579,1623,1581),(1623,1581,1639,1583),
            (1637,1564,1639,1606),(1638,1564,1642,1566),
            (1638,1580,1642,1582),(1638,1596,1640,1598),
            (1637,1605,1644,1606),(1642,1607,1644,1607)):
        b.fill(x,68,z,X,68,Z,PATH)
    b.fill(1644,70,1574,1650,70,1588,"air")
    b.fill(1635,70,1608,1652,70,1615,"air")
    # 东院不再套一圈回廊。分界只用单墙，长院东面以屋身收边。
    for chain in (
            ((1612,1501),(1639,1501),(1639,1556)),
            ((1612,1599),(1634,1599)),
            ((1634,1609),(1634,1556),(1650,1556),(1650,1558)),
            ((1650,1572),(1650,1574)),((1650,1588),(1650,1590),
             (1648,1590),(1648,1591)),((1648,1603),(1648,1605),(1652,1605),(1652,1609))):
        for (x,z),(X,Z) in zip(chain,chain[1:]):
            wall(b,x,69,z,X,Z,height=4)
    for x,z in ((1612,1517),(1612,1580),(1634,1582)):
        _tong_gate(b,x,z,True)
    _tong_gate(b,1623,1599)
    _tong_room(b,1627,1506,9,3)
    _tong_room(b,1627,1527,9,4,back=(0,))
    _tong_room(b,1627,1548,9,4,back=(0,))
    # 原两处书案随屋移入西次间。陈设仍为示意，离开中门。
    for z in (1527,1548):
        _study(b,1622,70,z-1)
    # 东南三段纵屋。第三段向院内退，南端横屋与长墙相接。
    for x,z,a in ((1647,1565,7),(1647,1581,7),(1645,1597,6)):
        _tong_room(b,x,z,a,3,"w")
    _tong_room(b,1643,1612,9,3,"n")
    # 北侧短院收在原坡脚，靠山一排台明随地势提一级。
    wall(b,1540,69,1475,1540,1495,height=4)
    wall(b,1540,69,1475,1543,1475,height=4)
    wall(b,1573,69,1475,1573,1482,height=4)
    b.fill(1541,69,1474,1572,69,1482,STONE)
    wall(b,1603,69,1493,1603,1495,height=4)
    b.fill(1566,68,1488,1568,68,1498,PATH)
    b.fill(1566,69,1488,1568,69,1488,"stone_brick_stairs[facing=north]")
    b.fill(1566,69,1489,1568,69,1494,"air")
    upper=B()
    _tong_room(upper,1557,1478,15,3,five=True)
    for (x,y,z),state in upper.blocks.items():
        b.set(x,y+1,z,state)
    _tong_room(b,1552,1490,9,3,"n")
    # 样1203北墙外东段有六条端、分线，和下方后照殿同宽。
    _tong_room(b,1588,1490,15,3,"n",five=True)
    # 两排南屋前沿与原坡齐平。两侧平走，山前一步上北屋。
    b.fill(1551,69,1483,1568,69,1485,PATH)
    b.fill(1566,69,1486,1568,69,1487,PATH)
    b.fill(1569,69,1484,1590,69,1485,PATH)
    b.fill(1551,70,1484,1590,71,1485,"air")
    _tong_gate(b,1567,1496)


def _tong_court_links170(b):
    """样1203、1704的两段细界。顺旧路留口，门宽及木作拟。"""
    # 北排东山有一线向南收至对面房西梢。承原墙脚，跨已有双列横路接檐柱。
    b.set(1573,69,1483,STONE)
    for z in (1483,1486):
        b.set(1573,70,z,EDGE)
        b.fill(1573,71,z,1573,72,z,"stripped_spruce_log")
    b.fill(1573,73,1483,1573,73,1486,"dark_oak_log[axis=z]")
    b.fill(1573,74,1483,1573,74,1486,TILE)
    b.fill(1573,75,1483,1573,75,1486,"deepslate_tile_slab")
    for x in (1572,1574):
        b.fill(x,74,1483,x,74,1486,"deepslate_tile_slab")
    # 上墙原先只有四格高，转角用一段低瓦过渡，保留原墙帽下部。
    b.set(1573,73,1482,TILE)
    b.set(1573,74,1482,"deepslate_tile_slab")
    # 正殿东檐柱与池东院界间，按图取单线，不接第二条游廊。
    # X1608是既有绕行线。两侧各让一格，开口不另安扇。
    for x in (1604,1605,1606,1610,1611):
        if x!=1604:
            b.set(x,69,1537,STONE)
        b.fill(x,70,1537,x,72,1537,"white_terracotta")
    for x in (1606,1610):
        b.set(x,69,1537,EDGE)
        b.fill(x,70,1537,x,72,1537,"stripped_spruce_log")
    b.fill(1604,73,1537,1611,73,1537,TILE)
    b.fill(1606,73,1537,1610,73,1537,"dark_oak_log[axis=x]")
    for z in (1536,1538):
        b.fill(1604,73,z,1611,73,z,"deepslate_tile_slab")
    b.fill(1604,74,1537,1611,74,1537,"deepslate_tile_slab")
    b.fill(1606,74,1537,1610,74,1537,TILE)
    b.fill(1606,75,1537,1610,75,1537,"deepslate_tile_slab")


def _academy(b):
    _land(b,(449,662),(474,690))
    b.land(1508,1537,1524,1554)
    b.land(1501,1474,1539,1515)
    b.land(1509,1516,1527,1527)
    b.land(1503,1586,1537,1618)
    # 书院南桥北口。铺地边止于 Z1635，给两边栏柱下的木板留全宽。
    _walk(b,(461,696.25),(461,691.25),r=2)
    # 第六景西岸散石贴近桥头。循原岸脚自南向北踏石，不切岸、不占水面。
    # Z1639 草岸脚高 68，Z1637 栏外 69。中间只收半级，石形与高度是推拟。
    b.set(1584,68,1638,"andesite_slab")
    _walk(b,(461,679.75),(461,665.75),r=2)
    _walk(b,(450,678),(475,678))
    _walk(b,(443,679),(445,680))
    wall(b,1560,69,1496,1612,1496)
    wall(b,1612,69,1496,1612,1604)
    wall(b,1568,69,1604,1572,1604)
    wall(b,1604,69,1604,1612,1604)
    b.fill(1604,70,1604,1611,73,1604,"mangrove_planks")
    _tong_west(b)
    _tong_pool(b)
    # 图中最南一排青柱五间，西次、东梢开门，前宇在它后面略偏东。
    _tong_room(b,1588,1604,15,5,five=True,doors=(-6,12),back=(-6,12))
    _tong_room(b,1592,1580,10,5,back=(0,))
    b.fill(1585,70,1601,1596,71,1601,"bookshelf")
    b.fill(1587,72,1601,1587,73,1601,"bookshelf")
    _table(b,1577,70,1603,"tea")
    _table(b,1594,70,1604,"ink")
    _couch(b,1598,70,1577,2,"green")
    _table(b,1586,70,1579,"ink")
    for a,c,j,k in ((1581,1596,1601,1598),(1581,1596,1583,1614),
                    (1581,1612,1589,1614),(1599,1596,1601,1613),
                    (1591,1566,1593,1597),(1588,1566,1593,1568)):
        b.fill(a,68,c,j,68,k,PATH)
    for i in (-1,1):
        _tree(b,461+i*4,678,62+i,"oak",14)
        for j in (-1,1):
            _rock(b,461+i*4.75,678+j*1.25,3,200+i+j)
        _walk(b,(461+i*3.25,680),(461+i*3.25,676))
    _tree(b,443,661,887,"oak",11)
    _tree(b,456.75,669.75,63,"oak",14)
    _tree(b,465.25,669.75,65,"oak",14)
    _tong_outer_rows(b)
    _tong_court_links170(b)
    _tong_rock(b)
    _tong_hill_entry(b)
    _tong_west_footpath(b)
    _tong_west_spur(b)
    _tong_paling_toe(b)
    # 南桥由 _crossings 先建。只在已有桥面六道高差前铺踏板，
    # 不动桥下净空与长坡轮廓，级数是方块化通行需要。
    for i,h in ((2,69),(9,70),(18,71)):
        for k,face in ((i,"south"),(63-i,"north")):
            x,z=1588-round(4*k/63),1636+k
            b.fill(x-2,h,z,x+2,h,z,"spruce_stairs[facing="+face+"]")
    _tong_south_rail(b)
    _view(b,"碧桐书院",461,678)


def _mercy_flights(b,x,f,z):
    """两跑各五升。第一跑北上，折向南出，上层洞口避开下层起步。"""
    for a in (0,1):
        b.fill(x+a,f+3,z-3,x+a,f+4,z-3,BEAM)
        b.fill(x+a,f+5,z-3,x+a,f+8,z-3,"air")
    for i in range(10):
        u,v,d=(x,z+2-i,"north") if i<5 else (x+1,z+i-7,"south")
        b.set(u,f+i,v,"spruce_stairs[facing="+d+"]")
        if i:
            b.set(u,f+i-1,v,"dark_oak_stairs[facing="+("south" if i<5 else "north")+",half=top]")
        b.fill(u,f+i+1,v,u,f+i+3,v,"air")
    for i in range(-2,3):
        b.set(x,f+10,z+i,"dark_oak_fence")
    b.set(x+1,f+10,z-3,"dark_oak_fence")


def _mercy_stairwell(b,x,z):
    """未见内檐图。仍取旧东侧折梯，依两跑高差分置梯梁、平台边柱和上层洞口护栏。"""
    for f in (70,80):
        _mercy_flights(b,x+2,f,z)
        # 北端转台，西侧立柱接住平台梁。两跑的外边沿踏步逐级收升。
        b.fill(x+1,f,z-3,x+1,f+6,z-3,"stripped_dark_oak_log")
        b.fill(x+4,f,z-3,x+4,f+9,z-3,"stripped_dark_oak_log")
        b.fill(x+2,f+5,z-4,x+3,f+5,z-4,"dark_oak_fence")
        b.fill(x+2,f+4,z-4,x+3,f+4,z-4,BEAM)
        for i in range(5):
            for u,h,v in ((1,f+i,z+2-i),(4,f+5+i,z-2+i)):
                b.set(x+u,h,v,BEAM)
                if b.get(x+u,h+1,v) in ("air",None):b.set(x+u,h+1,v,"dark_oak_fence")
                if i:b.set(x+u,h-1,v,"dark_oak_slab[type=top]")
        # 两层共用的梯口东侧，最上层与楼壁相接处不抹掉裙板。
        for v in range(-3,3):
            if b.get(x+4,f+10,z+v) in ("air",None):
                b.set(x+4,f+10,z+v,"dark_oak_fence")
        b.set(x+1,f,z+2,"stripped_dark_oak_log")
    # 钟盘内侧用浅框标出盘背，不虚构轮系、重锤和水壶。
    for s in (-1,1):
        b.fill(x+3*s,80,z+5,x+3*s,86,z+5,"stripped_dark_oak_log")
    for h in (81,86):
        b.fill(x-2,h,z+5,x+2,h,z+5,"dark_oak_log[axis=x]")
    b.fill(x-2,82,z+5,x+2,85,z+5,WOOD)


def _mercy_clock_doors(b,x,z):
    """绢本四扇下有圆饰，刻本可辨分扇与腰枋。中两扇向内折，保留三格净口。"""
    for s in (-1,1):
        side="west" if s>0 else "east"
        for k in (0,1):
            for u,v in ((s*(2+k),0),(s*2,-1-k)):
                # 绢本下门黄地四颗朱团花。中扇收起，朱心随门折入，沿腰留青横带。
                b.set(x+u,70,z+v,"stripped_mangrove_log[axis="+("z" if v else "x")+"]")
                b.set(x+u,71,z+v,"yellow_terracotta")
                b.set(x+u,72,z+v,"stripped_warped_stem[axis="+("z" if v else "x")+"]")
                b.fill(x+u,73,z+v,x+u,74,z+v,"white_stained_glass")
                b.set(x+u,75,z+v,BEAM)
                if not v:
                    a,c,d=x+u,z+1,"south"
                else:
                    a,c,d=x+s,z+v,side
                if k==1:b.set(a,71,c,"mangrove_button[face=wall,facing="+d+"]")
                b.set(a,72,c,"mangrove_trapdoor[open=true,facing="+d+"]")
                b.set(a,74,c,"birch_trapdoor[open=true,facing="+d+"]")
    # 绢本有短横深色板，未辨题字。
    b.fill(x-1,75,z+1,x+1,75,z+1,"dark_oak_trapdoor[open=true,facing=south]")


def _mercy_clock_trim(b,x,z):
    """绢本第七景与御制诗刻本。石台镶心、侧窗腰缝和风鸟下的透空圆座。"""
    # 六角台明的转角发白，角间见不规则石缝。只处理外沿，明间南阶保留浅面。
    for v in range(-8,9):
        n=9-round(abs(v)/2)
        for s in (-1,1):
            if 0<abs(v)<8:
                b.set(x+s*n,69,z+v,"sandstone" if (v+s)%3 else "cut_sandstone")
        if abs(v)==8:
            for u in range(1-n,n):
                if v<0 or abs(u)>2:
                    b.set(x+u,69,z+v,"smooth_sandstone" if abs(u)%2 else "sandstone")
    # 南面上下两檐蓝卷端头见浅束。中层有钟图，保留全宽盘面和上缘气隙。
    for y,v,n in ((76,8,3),(96,6,2)):
        for s in (-1,1):
            b.set(x+s*n,y,z+v,"birch_button[face=wall,facing=south]")
    # 上下两道蓝枋夹浅色枋心。
    for j,r in enumerate((8,7,6)):
        f=70+10*j
        edge=r-1
        for side in (-1,1):
            w=r-r//2
            # 顶层南窗青中梃。三层蓝卷下贴柱的两道浅结用短木点出，盘面内外不加机件。
            if j==2 and side==1:
                b.fill(x,f+2,z+edge,x,f+5,z+edge,"stripped_warped_stem")
            if side==1:
                for sign in (-1,1):
                    b.set(x+sign*w,f+2,z+r,"birch_button[face=wall,facing=south]")
            for u in range(1-w,w):
                if not (side==1 and j==1):
                    b.set(x+u,f+6,z+side*edge,"blue_terracotta")
                b.set(x+u,f+7,z+side*r,
                      "light_gray_terracotta" if not u else "cyan_terracotta" if abs(u)==1 else "blue_terracotta")
            for v in range(1,edge):
                n=r-round(v*(r//2)/edge)
                for t in (-1,1):
                    a,c=x+t*n,z+side*v
                    if b.get(a,f+3,c)=="white_stained_glass":
                        b.set(a,f+2,c,"stripped_spruce_log[axis=z]")
                    # 绢本斜面双扇中梃偏青，保留腰枋与两扇的透光面。
                    if v==r//2 and b.get(a,f+3,c)=="stripped_spruce_log":
                        b.fill(a,f+2,c,a,f+5,c,"stripped_warped_stem")
                    if j and b.get(a,f+1,c)=="mangrove_planks":
                        b.set(a,f+1,c,"stripped_mangrove_log[axis=z]")


def _mercy_clock_bird_base(b,x,z):
    # 鸟下有短轴和上下两圈之间的亮隙。以中轴和四角细柱概括，不造转动装置。
    b.set(x,105,z,"dark_oak_fence")
    for u in (-1,1):
        for v in (-1,1):b.set(x+u,105,z+v,"dark_oak_fence")
    b.fill(x-1,106,z-1,x+1,106,z+1,"waxed_cut_copper_slab")
    b.set(x,106,z,"waxed_cut_copper")


def _mercy_clock(b,x,z):
    """样1704六边轮廓与绢本。三层封闭楼身，中层南面一盘，顶安铜风鸟。"""
    def radius(r,v):
        return r-round(abs(v)*(r//2)/(r-1))
    def deck(r,h,mat):
        for v in range(1-r,r):
            n=radius(r,v)
            b.fill(x-n,h,z+v,x+n,h,z+v,mat)
    def outline(r,h,mat):
        for v in range(1-r,r):
            n=radius(r,v)
            off=0 if abs(v)==r-1 else radius(r,abs(v)+1)
            for s in (-1,1):
                b.fill(x+s*off,h,z+v,x+s*n,h,z+v,mat)
    deck(9,69,EDGE)
    for i in range(-2,3):
        b.set(x+i,69,z+9,"stone_brick_stairs[facing=north]")
    for j,r in enumerate((8,7,6)):
        f=70+10*j
        edge=r-1
        deck(r,f-1,WOOD)
        for v in range(-edge,edge+1):
            n=radius(r,v)
            off=0 if abs(v)==edge else radius(r,abs(v)+1)
            for s in (-1,1):
                for u in range(off,n+1):
                    a,c=x+u*s,z+v
                    if j==0 and v==edge and u<=1:
                        b.set(a,f+5,c,BEAM)
                        b.set(a,f+6,c,TEAL)
                        continue
                    post=(v==0 or abs(v)==edge and u==n)
                    if post:
                        b.fill(a,f,c,a,f+6,c,POST)
                    else:
                        # 下层横缝灰砖脚。中、上层朱裙，窗心对开，钟盘处留原垫板。
                        front=abs(v)==edge
                        b.fill(a,f,c,a,f+1,c,"mangrove_planks" if j or v==edge else STONE)
                        bar=(u==0 if front else abs(v)==(edge+1)//2)
                        b.fill(a,f+2,c,a,f+5,c,"stripped_spruce_log" if bar else "white_stained_glass")
                        b.set(a,f+6,c,TEAL)
                        if front and not (v>0 and j<2) and not bar:
                            side="south" if v>0 else "north"
                            for h in (2,5):
                                b.set(a,f+h,c+(1 if v>0 else -1),"birch_trapdoor[open=true,facing="+side+"]")
        # 下檐彩枋与出跳，六边转角起翘。两层腰檐在朱色围板下露出浅色压边。
        deck(r+1,f+7,TEAL)
        deck(r+2,f+8,TILE)
        outline(r+2,f+8,"deepslate_tile_slab")
        for t in (-1,1):
            for u in range(-radius(r+1,r),radius(r+1,r)+1):
                b.set(x+u,f+7,z+t*r,GOLD if abs(u)==2 else "blue_terracotta" if abs(u)<2 else TEAL)
            for v in range(1,r):
                k=radius(r+1,v)
                for s in (-1,1):
                    b.set(x+s*k,f+7,z+t*v,GOLD if v==r//2 else TEAL)
        for u,v in ((r,0),(-r,0),*((s*radius(r,edge),t*edge) for s in (-1,1)for t in (-1,1))):
            b.set(x+u,f+7,z+v,GOLD)
            a,c=(x+u+(2 if u>0 else -2),z) if not v else (x+u+(1 if u>0 else -1),z+v+(2 if v>0 else -2))
            b.set(a,f+8,c,"polished_deepslate")
            b.set(a,f+9,c,"deepslate_tile_slab")
        if j<2:
            outline(r+1,f+9,"smooth_stone_slab")
            deck(r,f+9,EDGE)
            outline(r,f+9,"mangrove_planks")
        # 将旧板底收进檐枋，按南北两面对柱推拟承楼木梁。梯口由后续折梯开出。
        for u in (-radius(r,edge),radius(r,edge)):
            b.fill(x+u,f+6,z-edge+1,x+u,f+6,z+edge-1,"dark_oak_log[axis=z]")
        for v in (-3,3):
            a=radius(r,3)-1
            b.fill(x-a,f+6,z+v,x+a,f+6,z+v,"stripped_spruce_log[axis=x]")
    _mercy_clock_trim(b,x,z)
    _mercy_clock_doors(b,x,z+7)
    # 绢本第七景。中层南面两柱之间盘径约占七成，白地下面保留约两格红裙板。
    # Archivox 用方块作盘和指针。Java 另悬锁定地图，刻圈与罗马字根据画意整理。
    b.fill(x-3,80,z+6,x+3,81,z+6,'mangrove_planks')
    b.fill(x-3,82,z+6,x+3,86,z+6,'smooth_sandstone')
    for u in range(-2,3):
        for v in range(-2,3):
            m=u*u+v*v
            if m>5:continue
            mat="calcite" if m<=2 else "gray_terracotta"
            if u==v and -1<=u<=0:mat="black_concrete"
            b.set(x+u,84+v,z+6,mat)
    _mercy_stairwell(b,x,z)
    # 三层采光。盘背不臆造齿轮，沿窗留通路。
    for j in range(3):
        _lamp(b,x-1,70+j*10,z-1,6)
    # 攒尖顶六脊，顶上架小铜座。风鸟头向西、尾羽向东，取绢本静态轮廓。
    for i,r in enumerate((7,6,5,4,3)):
        deck(r,99+i,TILE)
        for s in (-1,1):
            b.set(x+s*r,99+i,z,"polished_deepslate")
            for t in (-1,1):b.set(x+s*radius(r,r-1),99+i,z+t*(r-1),"polished_deepslate")
    deck(2,104,"gold_block")
    _mercy_clock_bird_base(b,x,z)
    b.set(x,107,z,"gold_block")
    b.fill(x-2,108,z,x+1,108,z,"waxed_cut_copper")
    b.set(x-2,109,z,"gold_block")
    b.set(x-3,109,z,"waxed_cut_copper_slab")
    b.fill(x+1,109,z,x+3,109,z,"waxed_cut_copper_slab")
    b.set(x+2,108,z,"waxed_cut_copper_slab[type=top]")
    b.set(x,109,z,"waxed_cut_copper_stairs[facing=east]")


def _mercy_rolls(b,x,z,y,w,rolls):
    """双卷灰瓦悬山。每卷给前后檐的相对 Z，山面收至白灰墙。"""
    for lo,hi in rolls:
        for j in range(lo,hi+1):
            d=min(j-lo,hi-j)
            up=(max(0,d-1)+1)//2
            for i in range(-w-1,w+2):
                a,c=x+i,z+j
                if abs(i)<=w:
                    b.fill(a,y-1,c,a,y+up-1,c,"white_terracotta" if abs(i)==w and up else BEAM)
                else:
                    b.fill(a,y-1,c,a,y+up-1,c,"mangrove_planks")
                b.set(a,y+up,c,TILE)
                if d%2==1 or abs(i)>w:
                    b.set(a,y+up+1,c,"deepslate_tile_slab")


def _mercy_front_base(b,x,f,z):
    """前殿沿用既有龛座与供案的推拟。"""
    b.fill(x-3,f,z,x+3,f,z+1,BEAM)
    b.fill(x-3,f+1,z,x+3,f+4,z,"red_terracotta")
    for i in (-3,3):
        b.fill(x+i,f+1,z+1,x+i,f+4,z+1,POST)
        b.fill(x+i,f+4,z+1,x+i*2//3,f+4,z+1,GOLD)
    b.fill(x-3,f+5,z,x+3,f+5,z+1,BEAM)
    b.fill(x-2,f+1,z+1,x+2,f+1,z+1,"waxed_cut_copper_slab")
    b.fill(x-2,f,z+3,x+2,f,z+3,BEAM)
    b.set(x,f+1,z+3,"flower_pot")
    for i in (-2,2):b.set(x+i,f+1,z+3,"lantern")
    b.fill(x-1,f,z+5,x+1,f,z+5,"brown_carpet")


def _mercy_upper_and_lower(b,x,f,z):
    """绢本北楼。门扇下设裙板，次间槛墙高于裙板。上奉观音，下祀关圣，只示台基。"""
    for u in range(-10,11):
        k=abs(u)
        a=x+u
        v=z+4
        if k in (4,10):
            b.fill(a,f,v,a,f+6,v,POST)
            continue
        if k>=5:
            b.fill(a,f,v,a,f+1,v,STONE if f==70 else "mangrove_planks")
            if f==80:b.set(a,f,v,"stripped_mangrove_log[axis=x]")
            b.set(a,f+2,v,"stripped_mangrove_log[axis=x]")
            if k==7:
                b.fill(a,f+3,v,a,f+4,v,"warped_fence")
            else:
                # 次间密格在下，亮处在上。上楼槛下朱板异于底层砖墙。
                b.fill(a,f+3,v,a,f+4,v,"white_stained_glass")
                b.set(a,f+3,v+1,"oak_trapdoor[open=true,facing=south]")
            b.set(a,f+5,v,"stripped_warped_stem[axis=x]")
            b.set(a,f+6,v,RAIL if k%2 else PAPER)
        else:
            b.set(a,f+6,v,"stripped_mangrove_log[axis=x]")
    # 绢本明间四扇各一朱心，格心大于两次间。两层均画合扇。
    # 中两扇借门框处内收，门轴和折深推拟。折回一格即止，避让西梯脚横路。
    for sign in (-1,1):
        inside="east" if sign<0 else "west"
        for n,d in ((3,4),(2,4),(2,3)):
            a,c=x+sign*n,z+d
            axis="x" if d==4 else "z"
            b.set(a,f,c,"stripped_mangrove_log[axis="+axis+"]")
            b.set(a,f+1,c,GOLD)
            b.set(a,f+2,c,"stripped_warped_stem[axis="+axis+"]")
            b.fill(a,f+3,c,a,f+5,c,"warped_fence" if (n,d)==(2,4) else "white_stained_glass")
        b.set(x+2*sign,f+6,z+3,"dark_oak_slab[type=top]")
        for a,c,side in ((x+3*sign,z+5,"south"),(x+sign,z+3,inside)):
            b.set(a,f+1,c,"mangrove_button[face=wall,facing="+side+"]")
            b.set(a,f+4,c,"oak_trapdoor[open=true,facing="+side+"]")
    # 木楼只示收分的木作座面。上层浅色，底层深色，层级与材质为推拟。
    cap="birch" if f==80 else "spruce"
    b.fill(x-3,f,z-5,x+3,f,z-3,BEAM)
    b.fill(x-2,f+1,z-5,x+2,f+1,z-4,cap+"_planks")
    b.fill(x-2,f,z-2,x+2,f,z-2,"dark_oak_slab")
    for s,side in ((-1,"east"),(1,"west")):
        b.fill(x+s*3,f,z-5,x+s*3,f,z-3,"dark_oak_stairs[facing="+side+",half=top]")
        b.fill(x+s*2,f+1,z-5,x+s*2,f+1,z-4,cap+"_stairs[facing="+side+"]")


def _mercy_sashes(b,x,z,f):
    """三间格扇，明间留开启的中扇，两旁低槛窗。"""
    for i in range(-10,11):
        a=x+i
        if abs(i) in (4,10):
            b.fill(a,f,z,a,f+6,z,POST)
            continue
        if abs(i)<=1:
            b.set(a,f+5,z,"dark_oak_slab[type=top]")
            b.set(a,f+6,z,BEAM)
            continue
        b.fill(a,f,z,a,f+1,z,"mangrove_planks" if abs(i)<4 else STONE)
        b.fill(a,f+2,z,a,f+5,z,PAPER if abs(i)%3 else RAIL)
        b.set(a,f+6,z,BEAM)
        if abs(i)<4:b.set(a,f+1,z,GOLD if abs(i)==2 else POST)


def _mercy_north(b):
    """北楼三楹。上下外廊临池，东稍接两层折廊，内梯靠西山。"""
    x,z=1368,1502
    for f in (70,80):
        b.fill(x-11,f-1,z-7,x+11,f-1,z+9,EDGE)
        b.fill(x-10,f-1,z-6,x+10,f-1,z+7,WOOD)
        # 外廊与主卷之间为第二道内檐。保留一层北门通向钟楼山脚。
        _mercy_upper_and_lower(b,x,f,z)
        for a in (x-10,x+10):
            b.fill(a,f,z-6,a,f+7,z+3,"white_terracotta")
            b.fill(a,f,z-6,a,f+1,z+3,STONE)
            b.fill(a,f+2,z-1,a,f+4,z+1,PAPER)
        for i in range(-10,11):
            a=x+i
            b.fill(a,f,z-6,a,f+6,z-6,"white_terracotta")
            if i in (-10,-4,4,10):
                b.fill(a,f,z-6,a,f+6,z-6,POST)
                b.fill(a,f,z+8,a,f+6,z+8,POST)
                b.fill(a,f+7,z-6,a,f+7,z+8,"dark_oak_log[axis=z]")
            elif 5<=i<=9:
                b.fill(a,f+2,z-6,a,f+4,z-6,PAPER)
            elif f==70 and -6<=i<=-5:
                b.fill(a,f,z-6,a,f+4,z-6,"air")
        # 南栏连续，西山封栏。入楼由东廊转入或自北门入。
        b.fill(x-10,f,z+9,x+10,f,z+9,"dark_oak_fence")
        b.fill(x-10,f,z+5,x-10,f,z+7,"dark_oak_fence")
        for v in (-6,4,8):
            b.fill(x-10,f+7,z+v,x+10,f+7,z+v,TEAL)
        if f==70:b.fill(x-10,78,z-6,x+10,78,z+8,BEAM)
        # 东接廊占地与出挑分开，水中另立排桩。东端上层收栏，未接通下方单层廊顶。
        b.fill(1379,f-1,1506,1394,f-1,1511,EDGE)
        b.fill(1379,f-1,1507,1393,f-1,1510,WOOD)
        for v in (1506,1511):
            b.fill(1379,f,v,1394 if (v==1506 or f==80) else 1389,f,v,RAIL)
            b.fill(1379,f+7,v,1394,f+7,v,TEAL)
            # 绢本池上接廊可见上下青柱、朱栏，与北楼朱柱、深栏分色。
            for u in (1379,1384,1389,1394):
                b.fill(u,f,v,u,f+7,v,"stripped_warped_stem")
        b.fill(1379,f+8,1506,1394,f+8,1511,BEAM)
        if f==80:b.fill(1394,f,1507,1394,f,1510,RAIL)
    for a in (1358,1364,1372,1378,1384,1389):
        for c in (1507,1510):
            b.fill(a,61,c,a,68,c,"spruce_log")
    for v in (1507,1510):b.fill(1357,68,v,1394,68,v,BEAM)
    b.fill(1361,69,1494,1364,69,1494,"stone_brick_stairs[facing=south]")
    _mercy_flights(b,x-8,70,z)
    _mercy_rolls(b,x,z,89,10,((-8,4),(5,10)))
    _mercy_rolls(b,1386,1508,89,8,((-3,4),))
    _tablet(b,x,86,z+8,"慈雲普護")


def _mercy_arbour(b,x):
    """前殿外藤架。绢本见四正柱和两片斜格，石印图可辨上平格、下挑格。"""
    # 图122的四个柱脚与三间相对。间距随殿柱，落点避开东西向旧路。
    up="stripped_warped_stem"
    bar=up+"[axis=x]"
    tie=up+"[axis=z]"
    for i in (-10,-4,4,10):
        b.fill(x+i,69,1612,x+i,79,1612,up)
    for s in (-1,1):
        # 山端外撇撑。另有两片向前院斜出的攀藤格，横档不横断明间。
        for i,d in ((12,69),(11,72),(10,75)):
            b.fill(x+s*i,d,1612,x+s*i,d+3,1612,up)
        b.fill(x+5*s,74,1612,x+9*s,74,1612,bar)
        for d,c in ((69,1617),(71,1616),(73,1615),(75,1614)):
            for i in (5,8):
                b.fill(x+s*i,d,c,x+s*i,d+2,c,up)
            for i in (6,7):
                b.set(x+s*i,d+1,c,"warped_slab")
        for i in (5,8):
            b.fill(x+s*i,77,1612,x+s*i,77,1614,tie)
    # 两层格芯透天。上层每侧挑二，下层加宽再挑二，两道横木之间留空并立短撑。
    for y,n,z0,z1 in ((80,12,1608,1614),(78,14,1614,1618)):
        for c in range(z0,z1+1,2):
            b.fill(x-n,y,c,x+n,y,c,bar if c in (z0,z1) else "warped_slab")
        for i in range(-n,n+1,2):
            for c in range(z0+1,z1,2):
                b.set(x+i,y,c,tie if abs(i) in (4,10,n) else "warped_slab")
    for i in range(-12,13,2):
        b.set(x+i,79,1614,"warped_fence" if i%4 else up)
    # 疏叶与垂花仅依木格，落花位置和具体株数未详。留出中路和南檐。
    for s in (-1,1):
        for i,c,y,n in ((11,1608,80,2),(4,1608,80,1),(10,1610,80,2),
                        (7,1614,80,1),(1,1614,80,1),(12,1616,78,3),
                        (9,1618,78,2),(6,1618,78,3),(2,1618,78,1)):
            a=x+s*i
            b.set(a,y,c,bar)
            b.set(a,y+1,c,"flowering_azalea_leaves[persistent=true]")
            b.set(a+s,y+1,c,"azalea_leaves[persistent=true]")
            depth=n-(1 if s<0 and n>1 else 0)
            if depth>1:
                b.set(a,y-1,c,"flowering_azalea_leaves[persistent=true]")
            b.set(a,y-depth,c,"purple_stained_glass_pane")
            if depth>2:
                b.set(a,y-2,c,"purple_stained_glass_pane")
        # 侧边两片横档间见藤蔓，沿格攀到下挑枋底。
        for y in (70,72,74,76):
            c=1617-(y-70)//2
            b.set(x+6*s,y,c,bar)
            b.set(x+6*s,y+1,c,"azalea_leaves[persistent=true]")
        for i,c in ((8,1619),(4,1619),(12,1619),(13,1615),(8,1613)):
            a=x+s*i
            b.set(a,78,c,"flowering_azalea_leaves[persistent=true]")
            b.set(a,77,c,"purple_stained_glass_pane")


def _mercy_front(b):
    """样1203南院三间在藤架之后。双卷悬山，东廊墙上四眼什锦窗。"""
    x,z=1364,1596
    b.fill(x-11,69,z-7,x+11,69,z+8,EDGE)
    b.fill(x-10,69,z-6,x+10,69,z+7,WOOD)
    for a in (-10,10):
        b.fill(x+a,70,z-6,x+a,77,z+7,"white_terracotta")
        b.fill(x+a,70,z-6,x+a,71,z+7,STONE)
    b.fill(x-10,70,z-6,x+10,77,z-6,"white_terracotta")
    _mercy_sashes(b,x,z+4,70)
    for i in (-10,-4,4,10):
        b.fill(x+i,70,z+7,x+i,76,z+7,POST)
        b.fill(x+i,70,z-6,x+i,76,z-6,POST)
        b.fill(x+i,77,z-6,x+i,77,z+7,"dark_oak_log[axis=z]")
    for v in (z+4,z+7):
        b.fill(x-10,77,v,x+10,77,v,TEAL)
    _mercy_rolls(b,x,z,79,10,((-8,0),(1,9)))
    _mercy_front_base(b,x,70,z-5)
    # 南檐朱柱浅墩，槛下灰砖、朱腰线。明间两旁黄地朱心，不封中扇。
    for s in (-1,1):
        for u in (4,10):
            b.set(x+s*u,70,z+7,EDGE)
        for u in range(5,10):
            b.set(x+s*u,72,z+4,"stripped_mangrove_log[axis=x]")
        for u in (2,3):
            b.set(x+s*u,70,z+4,"yellow_terracotta")
            b.set(x+s*u,71,z+4,"red_terracotta")
            b.set(x+s*u,72,z+4,"stripped_warped_stem[axis=x]")
    b.fill(x-2,69,z+9,x+2,69,z+9,"stone_brick_stairs[facing=north]")
    # 东山通至廊下。横廊南侧扇、十字、团花、圆窗取画意，留出墙东侧门。
    b.fill(x+10,70,z-1,x+10,74,z+1,"air")
    for s in (-1,1):
        _lamp(b,x+6*s,70,z+1,6)
        b.fill(x+10,70,z+2*s,x+10,75,z+2*s,POST)
    b.fill(x+10,75,z-2,x+10,75,z+2,BEAM)
    gallery(b,x+11,69,z,1392,z,width=7)
    for j in range(4):
        a=1377+j*5
        c=z+4
        b.fill(a-2,69,c,a+2,69,c,STONE)
        b.fill(a-2,70,c,a+2,74,c,"white_terracotta")
        b.fill(a-2,70,c,a+2,70,c,STONE)
        for i in range(-2,3):
            b.set(a+i,69,c,("sandstone","smooth_sandstone","cut_sandstone")[(a+i)%3])
            b.set(a+i,74,c,"light_gray_terracotta" if not i else "cyan_terracotta" if abs(i)==1 else TEAL)
        b.fill(a-2,75,c,a+2,75,c,TILE)
        for i in range(-1,2):
            for k in range(-1,2):
                if (j==0 and k==-1 and i) or (j in (1,2) and i and k):continue
                b.set(a+i,72+k,c,RAIL if j!=2 or not i and not k else PAPER)
        if j==0:
            for i in (-2,2):b.set(a+i,73,c,RAIL)
        elif j==2:
            for i in (-1,1):
                for k in (-1,1):b.set(a+i,72+k,c,"mangrove_planks")
        elif j==3:
            # 最东为团窗。半格掩四角，向外收圆，留内侧透空。
            for i in (-1,1):
                b.set(a+i,73,c,"mangrove_slab")
                b.set(a+i,71,c,"mangrove_slab[type=top]")
    _mercy_south_gate(b)
    # 绢本四窗下为凸出的浅色石沿，门侧换镶石，檐下细带只随廊头走。
    b.fill(1376,69,1601,1394,69,1601,"smooth_sandstone")
    b.fill(1376,70,1601,1394,70,1601,"stone_brick_slab")
    b.fill(1376,75,1601,1393,75,1601,"deepslate_tile_slab[type=top]")
    b.fill(1396,68,1600,1398,68,1600,"stripped_mangrove_log[axis=x]")
    b.fill(1395,68,1601,1399,68,1601,EDGE)
    # 藤架内，前殿浅台沿下见黄石脚。明间既有五格台阶不变。
    for a,h in ((1353,1361),(1367,1375)):
        b.fill(a,69,1605,h,69,1605,"sandstone_slab")
    _mercy_arbour(b,x)
    for u,v,n in ((401.5,695.5,3),(409.5,695,4),(413.75,698,3),(417.5,693,3)):
        _rock(b,u,v,n,41+n)
    # 绢本架南，两丛花石大小不一。西丛见瘦立石，东丛低石横出，石间露路。
    # 原画为斜视，按两片斜格根脚放样，花株、石数及高度仅表疏密和起伏。
    for a,c,mat in ((1353,1623,"andesite_slab"),(1356,1624,"mossy_cobblestone"),
                    (1357,1623,"andesite"),(1358,1623,"stone_slab"),(1360,1622,"stone"),
                    (1361,1622,"andesite_slab"),(1368,1622,"stone"),(1369,1623,"andesite"),
                    (1369,1622,"mossy_cobblestone_slab"),(1370,1623,"andesite_slab"),
                    (1370,1625,"stone_slab"),(1371,1625,"andesite"),(1372,1625,"andesite_slab"),
                    (1373,1625,"stone_slab"),(1374,1625,"mossy_cobblestone"),
                    (1375,1624,"stone"),(1375,1625,"stone_slab"),(1376,1625,"andesite_slab")):
        b.set(a,69,c,mat)
    b.set(1357,70,1623,"stone")
    b.set(1357,71,1623,"andesite_slab")
    b.set(1368,70,1622,"andesite")
    b.set(1369,70,1623,"stone_slab")
    for a,c in ((1358,1622),(1361,1625),(1378,1624),(1380,1621),(1373,1623),
                (1353,1621),(1355,1621),(1355,1623),(1359,1621),
                (1371,1622),(1373,1620),(1375,1622),(1376,1620),(1377,1623),(1379,1623)):
        b.set(a,68,c,"grass_block")
        b.set(a,69,c,"peony[half=lower]")
        b.set(a,70,c,"peony[half=upper]")
    _tree(b,401.5,693,801,"oak",10)
    _tree(b,415,694.5,802,"cherry",8)


def _mercy_water_house(b):
    """绢本第七景临水小构。前面三圆光，夹檐间四横格，不另起一层。"""
    _bridge(b,(415,698.25),(415,702),r=2,rise=0)
    x,z=P(415,703)
    # 栈道为游览接入。水面越过台边，免得地形自动补岸将亭下围成死池。
    b.water(x-5,z-5,x+5,z+5)
    b.water(x-7,z-7,x+7,z-6)
    b.water(x-9,z-5,x+9,z+9)
    b.fill(x-7,69,z-7,x+7,69,z+7,EDGE)
    b.fill(x-6,69,z-6,x+6,69,z+6,WOOD)
    for s in (-1,1):
        for t in (-1,1):
            b.fill(x+4*s,61,z+4*t,x+4*s,68,z+4*t,"spruce_log")
        b.fill(x+s*4,68,z-6,x+s*4,68,z+6,"spruce_log[axis=z]")
        b.fill(x-6,68,z+s*4,x+6,68,z+s*4,"spruce_log[axis=x]")
        b.fill(x+2*s,70,z-7,x+2*s,71,z-4,"air")
    b.fill(x-1,69,z-7,x+1,69,z-7,"stone_brick_stairs[facing=south]")
    # 图上正面间广约一、二、一。两山只取可见的彩带，背面中开。
    for u in range(-6,7):
        k=abs(u)
        for s in (-1,1):
            for front,a,c in ((True,x+u,z+s*6),(False,x+s*6,z+u)):
                if k in (3,6):
                    b.fill(a,70,c,a,76,c,POST)
                    continue
                b.fill(a,70,c,a,74,c,"mangrove_planks")
                b.set(a,70,c,"yellow_terracotta" if k in (1,4) else TEAL)
                b.set(a,74,c,TEAL if k in (2,4) else "blue_terracotta")
                if front and s==-1 and k<2:
                    b.fill(a,70,c,a,73,c,"air")
                elif front and k<=2:
                    if k==2:
                        b.set(a,71,c,TEAL)
                        b.set(a,72,c,"yellow_terracotta")
                        b.set(a,73,c,"blue_terracotta")
                    else:
                        b.fill(a,71,c,a,73,c,"yellow_stained_glass")
                        if k:
                            inward="east" if u==1 else "west"
                            b.set(a,71,c,"mangrove_stairs[facing="+inward+"]")
                            b.set(a,73,c,"mangrove_stairs[facing="+inward+",half=top]")
                elif front:
                    inward="west" if u in (-5,4) else "east"
                    b.set(a,71,c,"mangrove_stairs[facing="+inward+"]")
                    b.set(a,72,c,"yellow_stained_glass")
                    b.set(a,73,c,"mangrove_stairs[facing="+inward+",half=top]")
                else:
                    b.set(a,71,c,"blue_terracotta" if k in (0,2,5) else "yellow_terracotta")
                    b.set(a,72,c,TEAL if k in (0,1,4) else "yellow_terracotta")
                    b.set(a,73,c,"yellow_terracotta" if k in (0,2,4) else "blue_terracotta")
                b.set(a,76,c,"blue_terracotta" if not k else "white_stained_glass")
    # 黄面青边。夹檐里圈留空，使四道横格透光。侧、背色样及攒尖收顶推拟。
    for y,r in ((75,8),(77,7),(78,5),(79,4),(80,3),(81,1)):
        for u in range(-r,r+1):
            for v in range(-r,r+1):
                k=max(abs(u),abs(v))
                if y==75 and k<6:continue
                if k<r:
                    part="waxed_cut_copper_slab" if y==75 and k==7 else "yellow_terracotta"
                elif abs(u)==abs(v) and y in (75,77):
                    part="waxed_oxidized_cut_copper_slab[type=top]"
                elif k==r and min(abs(u),abs(v))==r-1 and y in (75,77):
                    part="waxed_oxidized_cut_copper"
                else:
                    part="waxed_oxidized_cut_copper_slab" if y in (75,77) or u==v or u==-v else "yellow_terracotta"
                b.set(x+u,y,z+v,part)
    # 正面上檐内的圆心与蓝边用黄地、深色边三列概括。
    for h,r in ((78,5),(79,4),(80,3)):
        for u in range(-2,3):
            inner=abs(u)+(h!=79)
            if inner<=2:b.set(x+u,h,z+r,"yellow_terracotta" if inner<=1 else "blue_terracotta")
    b.set(x,82,z,"gold_block")
    b.set(x,83,z,"red_terracotta")


def _mercy_bridges(b):
    """东桥头取绢本瓶形栏，西桥为两斜坡一平梁。水线、桥脚沿用既有水路。"""
    _bridge(b,(417,687),(432,687),stone=True,rise=3,rails=False)
    for i in range(61):
        a=1412+i
        h=68+round(3*(1-(i/30-1)**2))
        # 错开相邻石面半级。不改石拱券底，不把画边以外通身做成瓶栏。
        if i in (3,9,18,42,51,57):
            d="east" if i<30 else "west"
            b.fill(a,h,1594,a,h,1598,"stone_brick_stairs[facing="+d+"]")
        for c in (1593,1599):
            if i<=14:
                if i%2==0:
                    b.set(a,h+1,c,"diorite_wall")
                    b.set(a,h+2,c,"polished_diorite")
                    b.set(a,h+3,c,"polished_diorite_slab")
                else:
                    b.set(a,h+2,c,"polished_diorite_slab")
                    if i in (3,9):b.set(a,h+1,c,"diorite_wall")
                # 绢本见黄石外侧的浅色竖边，刻本见压沿。借原桥台水上立面表现，
                # 只换现有两侧露面，保留券腹、脚石和桥上的踏步。
                if i<9:
                    for y in range(66,h):
                        if b.get(a,y,c)==STONE:
                            b.set(a,y,c,EDGE if i==8 else
                                  ("sandstone","smooth_sandstone","cut_sandstone")[(a+y//2)%3])
            else:
                b.set(a,h+1,c,"diorite_wall")
                if i in (18,24,30,36,42,51,60):
                    b.set(a,h+1,c,"polished_diorite")
                    b.set(a,h+2,c,"polished_diorite_slab")
    _bridge(b,(394,692),(402,689),rise=2,rails=False)
    # 两坡底一级落土，木桩上原横枋保持连续。两侧只收现有陆岸的旧路梢。
    b.fill(1323,68,1615,1323,68,1617,"dirt")
    b.fill(1349,68,1604,1349,68,1608,"dirt")
    b.fill(1327,68,1617,1329,68,1617,"grass_block")
    b.fill(1347,68,1610,1348,68,1610,"grass_block")
    b.fill(1349,68,1609,1352,68,1611,"grass_block")
    # 绢本平梁约占四成，水粉本约占三成半。取折点距十二格，两端以阶折成坡。
    for i in range(33):
        a=1320+i
        c=1616-round(i*12/32)
        end=min(i,32-i)
        h=68+int(end>=3)+int(end>=10)
        if end in (8,9):
            b.fill(a,70,c-3,a,70,c+3,"air")
            b.fill(a,69,c-3,a,69,c+3,WOOD)
        if end in (3,10):
            d="east" if i<16 else "west"
            b.fill(a,h,c-2,a,h,c+2,"spruce_stairs[facing="+d+"]")
        # 暗青栏心与红色望柱。斜向错格处在内侧添短栏，让扶手随折点相接。
        for s in (-1,1):
            v=c+3*s
            # 两坡下的浅色边梁随坡至端柱下，折角内侧让出原踏步和接岸路。
            b.set(a,h,v,"stripped_birch_log[axis=x]")
            if i in (0,5,10,16,22,27,32):
                b.fill(a,h+1,v,a,h+2,v,POST)
                b.set(a,h+3,v,"polished_deepslate_slab")
            else:
                b.set(a,h+1,v,"warped_fence")
                b.set(a,h+2,v,"warped_slab")
            if 0<=i+s<=32 and c!=1616-round((i+s)*12/32):
                if end in (3,10):b.set(a,h,v-s,WOOD)
                b.set(a,h+1,v-s,"warped_fence")
                b.set(a,h+2,v-s,"warped_slab")


def _mercy_row(b,x,z,kind):
    """东院三间。u 沿面阔，v 自外檐向内。东偏殿前廊兼作临池长廊。"""
    north=kind=="north"
    shrine=kind=="shrine"
    def line(u,v,y,U,V,Y,mat):
        if north:b.fill(x+u,y,z-v,x+U,Y,z-V,mat)
        else:b.fill(x+v,y,z+u,x+V,Y,z+U,mat)
    def pt(u,v,y,mat):line(u,v,y,u,v,y,mat)
    w=9 if shrine else 8
    a,r,d=(4,11,13) if shrine else (3,10,10)
    top=78 if shrine else 77
    cols=(-w,-3,3,w)
    # 山墙止于前、后内檐。图122殿背另有窄列，临院一侧暂作通廊。
    # 檐廊和室内的基面随缓坡整平，同时清出草本高度。
    line(-w,0,69,w,d,69,EDGE)
    line(-w,0,70,w,d,72,"air")
    line(1-w,a+1,69,w-1,r-1,69,WOOD)
    for u in (-w,w):
        line(u,a,70,u,r,top,"white_terracotta")
        line(u,a,70,u,r,71,STONE)
    for v in sorted({0,a,r,d}):
        line(-w,v,top,w,v,top,TEAL if v in (0,d) else BEAM)
        for u in cols:
            pt(u,v,70,EDGE)
            line(u,v,71,u,v,top-1,POST if shrine or north else "stripped_spruce_log")
            for s in (-1,1):
                if abs(u+s)<w:pt(u+s,v,top-1,"dark_oak_slab[type=top]")
    for u in cols:
        line(u,0,top+1,u,d,top+1,"dark_oak_log[axis="+("z" if north else "x")+"]")
    # 绢本北房明间中开、次间槛窗。其余各房开口及窗格推定，北房后门保留旧通道。
    for u in range(1-w,w):
        k=abs(u)
        if k==3:continue
        if k<=1:
            pt(u,a,top-2,"dark_oak_slab[type=top]")
        else:
            line(u,a,70,u,a,71,STONE if k>3 else "mangrove_planks")
            if k>3:pt(u,a,72,BEAM)
            line(u,a,72+int(k>3),u,a,top-3,RAIL if k==6 else PAPER)
            pt(u,a,top-2,BEAM)
        pt(u,a,top-1,RAIL if k%2 else PAPER)
        if north and k<=1:
            line(u,r,top-2,u,r,top-1,BEAM)
        else:
            line(u,r,70,u,r,71,STONE)
            line(u,r,72,u,r,top-1,"white_terracotta")
            if not shrine and 4<=k<w:
                line(u,r,73,u,r,top-3,RAIL if k==6 else PAPER)
    if shrine:
        # 东偏祀昭福龙王。西开面池，只留浅台，不置无据造像、龛饰或供器。
        line(-3,8,70,3,10,70,STONE)
        line(-2,9,71,2,10,71,EDGE)
        line(-2,7,70,2,7,70,"polished_andesite_slab")
        line(-2,d+1,69,2,d+1,69,"stone_brick_stairs[facing=west]")
    else:
        line(-2,-1,69,2,-1,69,"stone_brick_stairs[facing="+("north" if north else "east")+"]")
        if north:line(-2,d+1,69,2,d+1,69,"stone_brick_stairs[facing=south]")
    # 绢本可见灰瓦单卷与山面，屋脊高度按格距推拟。柱头的梁跨至山墙。
    for v in range(-1,d+2):
        t=min(v+1,d+1-v)
        h=top+1+t//2
        if t>=2:line(-w,v,h-1,w,v,h-1,BEAM)
        line(-w-1,v,h,w+1,v,h,TILE)
        if t%2:line(-w-1,v,h+1,w+1,v,h+1,"deepslate_tile_slab")
        for s in (-1,1):
            if h>top+1:line(s*w,v,top+1,s*w,v,h-1,"white_terracotta" if a<=v<=r else BEAM)
            pt(s*(w+1),v,h+1,"deepslate_tile_slab")
            if h>=top+2:pt(s*(w+1),v,h-1,"mangrove_planks")


    if shrine:
        # 水粉本所见灰山面与朱色博风。山尖随灰瓦收进，山柱间留出浅色灰带。
        for s in (-1,1):
            for v in range(-1,d+2):
                t=min(v+1,d+1-v)
                h=top+1+t//2
                if a<v<r:
                    line(s*w,v,top+1,s*w,v,h-1,"light_gray_terracotta" if h>top+2 else EDGE)
                    # 绢本树隙可辨南山下层青绿短枋，北山与细分色照南山推补。
                    pt(s*w,v,top+1,TEAL if v in (5,10) else "blue_terracotta")
                    if v in (7,8):pt(s*w,v,top+1,"cyan_terracotta")
                    # 南山树间还露出一道较短的枋，北面受遮，不比照增补。
                    if s>0 and 6<=v<=8:
                        pt(w,v,top+2,"light_gray_terracotta" if v==7 else TEAL)
                pt(s*(w+1),v,h-1,"mangrove_planks")
                if t%2==0:pt(s*(w+1),v,h-2,"mangrove_slab[type=top]")
                if t%2:pt(s*(w+1),v,h+1,"polished_deepslate_slab")
            # 次间檐下的穿插木枋，明间朝西照台。高度与分色比照本景其他构件。
            for u in (3,9):
                line(s*u,1,top,s*u,a-1,top,"dark_oak_log[axis=x]")
                pt(s*u,0,top,GOLD)
            line(s*4,0,top-1,s*8,0,top-1,"dark_prismarine_slab[type=top]")


def _mercy_terrace(b):
    """图122与水粉本的殿西台。深约一殿，南北按两山收齐，入水部分用桩托推拟。"""
    # 保留原池岸线，不让台面自动填平浅水。台心浅石，四周压边，檐前横留三格白石通道。
    b.water(1376,1533,1382,1555)
    b.fill(1378,69,1535,1389,69,1553,EDGE)
    b.fill(1379,69,1536,1386,69,1552,PATH)
    # 靠岸段石基，水面段露出纵梁、短枕与桩列。未见此台水下做法，参考本景北廊。
    b.fill(1383,66,1535,1389,68,1553,STONE)
    # 台北紧靠旧观额低岸。短阶顺原坡降两格，留原脚面，不让新增台基的整地盖住岸脚。
    b.fill(1383,66,1533,1384,66,1534,EDGE)
    b.land(1383,1533,1384,1534,66)
    for u in (0,1):
        x=1385+2*u
        b.fill(x,66,1533,x+1,66+u,1534,STONE)
        b.fill(x,67+u,1533,x,67+u,1534,"stone_brick_stairs[facing=east]")
        b.fill(x+1,67+u,1533,x+1,67+u,1534,EDGE)
    b.land(1385,1533,1386,1534,67)
    for z in (1535,1539,1544,1549,1553):
        b.fill(1378,68,z,1382,68,z,"dark_oak_log[axis=x]")
        for x in (1379,1382):
            b.fill(x,63,z,x,67,z,"spruce_log")
    for x in (1379,1382):
        b.fill(x,68,1536,x,68,1552,"dark_oak_log[axis=z]")
    for z in (1535,1553):
        b.fill(1378,70,z,1389,70,z,RAIL)
    b.fill(1378,70,1536,1378,70,1552,RAIL)
    # 水粉本三边朱栏，角柱与间柱高出细横枋。
    for x,z in ([(1378,z) for z in (1535,1539,1544,1549,1553)]+
                [(x,z) for x in (1384,1389) for z in (1535,1553)]):
        b.set(x,70,z,POST)
        b.set(x,71,z,"mangrove_slab")


def _mercy_pool_front(b):
    """绢本第七景北楼临池三间。浅色下柱脚与水上承桩同轴，楼上朱柱到地。"""
    cols=(1358,1364,1372,1378)
    for a in cols:
        b.fill(a,66,1510,a,67,1510,"stripped_birch_log")
        b.set(a,70,1510,EDGE)
    for f in (70,80):
        # 淡色压边之下是灰带。只替换旧边梁，柱心内退一格，临空不加裙墙。
        b.fill(1357 if f==70 else 1358,f-2,1510,1378,f-2,1510,"polished_andesite")
        b.fill(1357,f-1,1511,1378,f-1,1511,"smooth_quartz")
        # 每间下栏三格，上道透空。随六、八、六格柱距约取三分点。
        for left,right in zip(cols,cols[1:]):
            for i in (1,2):
                a=left+round((right-left)*i/3)
                b.set(a,f,1511,"stripped_dark_oak_log")
            # 上廊向南俯看水面。以薄棕面代扶手，给站立视线留空。
            b.fill(left+1,f+1,1511,right-1,f+1,1511,
                   "dark_oak_fence" if f==70 else "brown_carpet")
        for a in cols:
            b.set(a,f+1,1511,"dark_oak_slab")


def _mercy_east_trim(b):
    """绢本两段栏色不同。板障口对北房，殿北廊外墙和前殿东墙有镶石。"""
    _mercy_pool_front(b)
    for f in (70,80):
        for u in (1379,1384,1389,1394):
            b.set(u,f,1506,EDGE)
            if f==80 or u<1390:b.set(u,f,1511,EDGE)
        for u in (1381,1386,1391):
            for v in (1506,1511):
                if f==70 and u>1390 and v==1511:continue
                b.fill(u-1,f+6,v,u+2,f+6,v,"stripped_warped_stem[axis=x]")
    # 北廊墙东面。门南石心近满框，白灰上沿连续。门北、门南保留原廊柱。
    for z in range(1527,1535):
        for y in range(70,73):
            if b.get(1394,y,z) in (STONE,"white_terracotta"):
                b.set(1394,y,z,("sandstone","smooth_sandstone","cut_sandstone")[(z+y//2)%3])
    # 北房窗棂在纸前，上有青绿横带。双扇中缝用两列细木表示，保留廊柱间通行。
    for s in (-1,1):
        for n in (4,5,6,7):
            a=1410+s*n
            b.set(a,75,1529,"stripped_warped_stem[axis=x]")
            b.set(a,72,1529,"stripped_mangrove_log[axis=x]")
            if n==5:
                b.fill(a,73,1529,a,74,1529,RAIL)
    # 北房蓝地平梁，三间各一段浅枋心。山面从东列南端所见两道短枋收束。
    for a,c in ((1402,1407),(1407,1413),(1413,1418)):
        m=(a+c)//2
        b.fill(a+1,76,1532,c-1,76,1532,"blue_terracotta")
        for v in (m-1,m+1):b.set(v,77,1532,"cyan_terracotta")
        b.set(m,77,1532,"light_gray_terracotta")
    for y,a,d in ((78,1420,1426),(79,1422,1424)):
        b.fill(a,y,1552,d,y,1552,"blue_terracotta")
        for u in (1422,1424):b.set(u,y,1552,TEAL)
        b.set(1423,y,1552,"light_gray_terracotta" if y==78 else "cyan_terracotta")
    # 绢本北楼上层、转廊及东院北房，彩枋下蓝卷两端有浅束。下层不见此物。
    # 明间原额与两端金饰均留。束带与卷体只转译画出的外轮廓，不增动件。
    for c,y,cols in ((1510,86,(1358,1364,1372,1378)),(1511,86,(1379,1384,1389,1394)),
                     (1532,75,(1402,1407,1413,1418))):
        for left,right in zip(cols,cols[1:]):
            for a in range(left+1,right):
                if c==1510 and abs(a-1368)<=2:continue
                b.set(a,y,c,"blue_terracotta")
                if a in (left+1,right-1):
                    b.set(a,y,c+1,"birch_button[face=wall,facing=south]")
            if y==86:
                for a in range(left+1,right):
                    d=abs(2*a-left-right)
                    b.set(a,y+1,c,"light_gray_terracotta" if d<=1 else "cyan_terracotta" if d<=3 else TEAL)
    # 北房门上见一横深色短板，未辨文字。留空板，保留明间通道。
    b.fill(1409,75,1530,1411,75,1530,"dark_oak_trapdoor[open=true,facing=south]")
    # 板障下缘与横压条取深朱。绢本开口，刻本及水粉本闭扇。只在侧面表示收起的两扇。
    for a in (1408,1412):
        b.fill(a,69,1536,a,73,1536,"mangrove_trapdoor[open=true,facing="+("east" if a<1410 else "west")+"]")
    for a in range(1404,1418):
        if a not in (1408,1412,1417) and abs(a-1410)>1:
            b.set(a,73,1535,"mangrove_planks")
        b.set(a,74,1535,"stripped_mangrove_log[axis=x]")


def _mercy_south_gate(b):
    """南墙红框口。墙帽在门上起一小段平折，不作另出屋檐的门楼。"""
    # 窗下为条砖，过花窗以后换镶石。按绢本与水粉本门头两侧各外伸一小截。
    for a in range(1395,1411):
        if abs(a-1397)>2:
            for y in (69,70):
                b.set(a,y,1600,("sandstone","smooth_sandstone","cut_sandstone")[(a+y//2)%3])
            b.fill(a,71,1600,a,74,1600,"white_terracotta")
        b.set(a,75,1600,TILE)
        if abs(a-1397)<=2:
            if abs(a-1397)==2:b.fill(a,69,1600,a,74,1600,POST)
            else:b.set(a,74,1600,"air")
            b.set(a,75,1600,"stripped_mangrove_log[axis=x]")
    for a in range(1394,1401):
        if a in (1394,1400):b.set(a,75,1600,"white_terracotta")
        b.set(a,76,1600,"deepslate_tile_slab")
    # 旧站从此处走入廊下。画里见黄褐色门心，模型取内开，保留三格净口。
    for a in (1395,1399):
        b.fill(a,69,1598,a,74,1599,"stripped_oak_log")
        for y in (69,74):b.fill(a,y,1598,a,y,1599,"stripped_mangrove_log[axis=z]")
        b.fill(a,69,1598,a,74,1598,POST)


def _mercy_court(b):
    """样1203东半院。板障中门与北房相望，独立南房沿坡往西收。"""
    # 龙王殿占廊中三间，临池廊在两山收头，不把下层廊顶穿进大殿。
    gallery(b,1392,69,1512,1392,1535,width=5)
    gallery(b,1392,69,1553,1392,1596,width=5)
    _mercy_row(b,1390,1544,"shrine")
    _mercy_row(b,1410,1532,"north")
    _mercy_row(b,1417,1544,"east")
    _mercy_row(b,1412,1576,"south")
    # 画中临池廊东侧白墙、下部石面，在北半段留通口。南段通向东院。
    # 绢本南段白墙下只见低矮砖脚。两处红框均依院路借作通口，画中未必是开扇。
    for lo,hi,mid in ((1513,1534,1524),(1554,1592,1567)):
        foot=71 if mid==1524 else 70
        for z in range(lo,hi+1):
            if abs(z-mid)<=1:
                b.fill(1394,70,z,1394,73,z,"air")
                if b.get(1393,73,z) and "stairs" in b.get(1393,73,z):
                    b.set(1393,73,z,"air")
            elif abs(z-mid)==2:
                b.fill(1394,70,z,1394,73,z,POST)
            elif b.get(1394,70,z)!=EDGE:
                b.fill(1394,70,z,1394,foot,z,STONE)
                b.fill(1394,foot+1,z,1394,73,z,"white_terracotta")
        b.fill(1394,74,mid-2,1394,74,mid+2,BEAM)
    b.fill(1395,69,1523,1395,69,1525,"stone_brick_stairs[facing=west]")
    # 廊台外沿借位踏步。北房后山的短坡保留草坪高差，避免从旧观景处落下一整格。
    b.fill(1390,69,1531,1390,69,1533,"stone_brick_stairs[facing=east]")
    for lo,hi in ((1566,1568),(1594,1595)):
        b.fill(1394,69,lo,1394,69,hi,"stone_brick_stairs[facing=west]")
    b.fill(1412,69,1508,1413,69,1510,"grass_block")
    b.fill(1411,69,1508,1411,69,1510,"stone_brick_stairs[facing=east]")
    # 北房以南红板障，按绢本取中门开启。水粉绘闭扇。
    # 西端借用殿后檐最北的柱，板障从柱东起，不盖掉原柱础。
    for x in range(1404,1418):
        if abs(x-1410)>1:
            b.fill(x,69,1535,x,73,1535,"stripped_acacia_log")
            b.set(x,69,1535,"mangrove_planks")
            if x in (1408,1412,1417):b.fill(x,69,1535,x,73,1535,POST)
        b.set(x,74,1535,BEAM)
        b.set(x,75,1535,"dark_oak_slab")
    b.fill(1409,68,1533,1411,68,1594,PATH)
    b.fill(1394,68,1566,1411,68,1568,PATH)
    b.fill(1404,68,1543,1416,68,1545,PATH)
    b.fill(1395,68,1523,1400,68,1525,PATH)
    b.fill(1399,68,1524,1401,68,1534,PATH)
    b.fill(1399,68,1534,1412,68,1534,PATH)
    _mercy_terrace(b)
    _mercy_east_trim(b)


def _mercy_clock_rocks(b):
    """绢本钟楼西侧三石，取下层檐作相对标尺，侧峰与平石错开。"""
    # 高峰略后，东西两肩前出，东峰不碰钟楼腰檐。顶部薄石错缝。
    rows=("000000111110","000001368421","001124bcd642","012667acb695",
          "12367759a882","112565353671","001123122320","000001000100")
    for j,row in enumerate(rows):
        for i,k in enumerate(row):
            h=int(k,16)
            if not h:continue
            x,z=1313+i,1473+j
            a=("tuff","andesite","stone","andesite")[(i+j//2)%4]
            b.fill(x,68,z,x,68+h,z,a)
            if (i*5+j)%4==0:b.set(x,69,z,"mossy_cobblestone")
            if (i+2*j)%5==1 and (i,j) not in ((6,2),(3,3),(11,3),(8,4)):b.set(x,68+h,z,"andesite_slab")
    # 石背平脚随树根错半级，不把树西边的一小块低地围死。
    for x,z in ((1320,1473),(1318,1474)):b.set(x,69,z,"andesite_slab")
    # 挑出的峰头、低卧西脚与临池散石。停在岸土上，避开东折入楼的小径。
    for x,y,z in ((1319,80,1475),(1321,79,1477),(1316,74,1476),(1324,74,1476)):
        b.set(x,y,z,"stone")
    for x,z,h in ((1318,1484,1),(1319,1484,2),(1320,1485,1),(1324,1488,1),
                  (1325,1488,2),(1326,1488,1),(1329,1491,1),(1337,1494,1),
                  (1338,1494,2),(1339,1494,1),(1342,1496,1),(1346,1501,1),
                  (1347,1502,2),(1348,1502,1),(1351,1504,1),(1352,1504,2),(1353,1504,1)):
        if h==2:b.set(x,69,z,"tuff")
        b.set(x,68+h,z,"andesite_slab" if (x+z)%3 else "cobblestone_slab")


def _mercy_clock_frames_185(b,x,z):
    """慈云普护钟楼。只按绢本和刻图收既有三层，不推演盘后机件。"""
    tx="dark_oak_log[axis=x]"
    tz="dark_oak_log[axis=z]"
    # 底层六角柱脚取台明浅色。木槛在浅色裙墙之上，原斜折内侧玻璃低了一格。
    for s in (-1,1):
        for i in (7,8):
            b.set(x+s*i,69,z,EDGE)
        for t in (-1,1):
            b.set(x+s*4,69,z+t*7,EDGE)
            for k in range(1,7):
                for i in range(8-round((k+1)*4/7),9-round(k*4/7)):
                    a,c=x+s*i,z+t*k
                    b.fill(a,70,c,a,71,c,EDGE)
                    if b.get(a,72,c)!="stripped_warped_stem":
                        b.set(a,72,c,"stripped_mangrove_log[axis=z]")

    for j,r in enumerate((8,7,6)):
        f=70+10*j
        # 南枋彩心及浅点。绢本与图124同图，色带取意，保持原横板、卷端和指针。
        b.set(x,f+7,z+r,"green_terracotta")
        for i in (-1,0,1):
            b.set(x+i,f+7,z+r+1,("birch" if i else "cherry")+"_button[face=wall,facing=south]")
        if j==2:continue
        # 上层稍收分。保留外檐瓦，在层板内沿六条柱轴以短承木跨接退位的柱脚。
        # 东、西两柱内退一格，四角各先沿面进一格，顶层再横收一格。
        u=r-r//2
        q=r-1-(r-1)//2
        for s in (-1,1):
            b.fill(x+s*r,f+8,z,x+s*(r-1),f+8,z,tx)
            for t in (-1,1):
                b.fill(x+s*u,f+8,z+t*(r-2),x+s*u,f+8,z+t*(r-1),tz)
                if q!=u:b.set(x+s*q,f+8,z+t*(r-2),tx)
        # 折梯过层处，原净口四周所见的瓦心和板下青色通铺改作木包边。
        # 两跑、转台、洞形及横梁原位不动，内部边梁形式推拟。
        for h,old in ((f+7,TEAL),(f+8,TILE)):
            for i in range(1,5):
                for k in range(-4,2):
                    a,c=x+i,z+k
                    if b.get(a,h,c)!=old:continue
                    if k==-4:
                        b.set(a,h,c,tx)
                    elif i in (1,4) or (i==2 and k>=-2):
                        b.set(a,h,c,tz)
        # 梯上四处净高原仅两格，板底局部收半，楼面和踏面均保持原高。
        b.set(x+2,f+7,z-1,"dark_oak_slab[type=top]")
        b.set(x+3,f+9,z-2,"spruce_slab[type=top]")


def _mercy_clock_finish(b,x,z):
    """第七景绢本。下门四叶的上下朱饰、两重压边和卧石，尺数依原楼推拟。"""
    # 台面转角浅色，面心偏黄。五格踏口只改两肩和心石材质，保持原进出宽度。
    for s in (-1,1):
        b.set(x+s*4,69,z+8,"smooth_sandstone")
        b.set(x+s*5,69,z+8,"smooth_sandstone")
        b.set(x+s*2,69,z+9,"andesite_slab" if s<0 else "cobblestone_slab")
        b.set(x+s,69,z+9,"andesite_stairs[facing=north]")
        # 中扇随原门向内折。原四枚朱心上各有一小横饰，另一列留青边。
        for u,v,i,j,d in ((s*3,7,s*3,8,"south"),(s*2,5,s,5,"east" if s<0 else "west")):
            b.set(x+u,72,z+v,"yellow_terracotta")
            b.set(x+i,72,z+j,"mangrove_button[face=wall,facing="+d+"]")
            b.set(x+i,74,z+j,"oak_trapdoor[open=true,facing="+d+"]")
        for i,j,d in ((s*2,8,"south"),(s,6,"east" if s<0 else "west")):
            b.set(x+i,72,z+j,"warped_trapdoor[open=true,facing="+d+"]")
            b.set(x+i,74,z+j,"oak_trapdoor[open=true,facing="+d+"]")
    b.set(x,69,z+9,"cobblestone_stairs[facing=north]")
    # 绢本与水粉本均见朱带上压浅边，外缘不作透空栏。循既有压边逐格接实瓦背。
    for y,r in ((79,9),(89,8)):
        for u in range(-r,r+1):
            for v in range(1-r,r):
                a,c=x+u,z+v
                if b.get(a,y,c)!="smooth_stone_slab":continue
                if b.get(a,y-1,c)=="deepslate_tile_slab":
                    b.set(a,y-1,c,TILE)
                b.set(a,y,c,"mangrove_planks")
                b.set(a,y+1,c,"smooth_stone_slab")
    # 峰西低卧、前缘另有短脚。顺原干岸留凹处，不把坡口压成一道墙。
    for zz,start,row in ((1476,1311,"11"),(1477,1310,"122"),(1478,1309,"1122"),
                         (1479,1312,"11"),(1480,1314,"1221"),(1481,1315,"1111")):
        for j,k in enumerate(row):
            a=start+j
            b.set(a,69,zz,("tuff" if (a+zz)%3==0 else "andesite") if k=="2"
                  else ("cobblestone_slab" if (a+zz)%4==0 else "andesite_slab"))
    for a,zz in ((1312,1477),(1313,1477),(1316,1480)):
        b.set(a,70,zz,"andesite_slab")


def _mercy_shore(b):
    """样1203、故宫三园图与绢本东院。土山在廊外、南房以西，夹道仍通板门。"""
    # 北房前的板障抵东厢北山，留原来的中门和后侧通道。
    for x in (1418,1419,1420):
        b.fill(x,69,1535,x,73,1535,POST if x==1420 else "stripped_acacia_log")
        if x!=1420:
            for y in (69,73):b.set(x,y,1535,"mangrove_planks")
        b.set(x,74,1535,"stripped_mangrove_log[axis=x]")
        b.set(x,75,1535,"dark_oak_slab")
    # 南廊收至花墙，原踏步及东桥通道不变。
    b.fill(1394,70,1593,1394,73,1593,POST)
    b.fill(1393,69,1597,1393,69,1599,STONE)
    for z in range(1597,1600):
        b.fill(1394,69,z,1394,70,z,STONE)
        b.fill(1394,71,z,1394,74,z,"white_terracotta")
        b.set(1394,75,z,"deepslate_tile_slab")
    # 东院南房前的低冈分南北两肩。旧路在低鞍穿过，门外只收一重坡脚。
    for lo,heights in ((1557,"112233221"),(1569,"1122334445555444333332211"),(1601,"12211")):
        for j,char in enumerate(heights):
            z=lo+j
            cx=1403+round(1.2*cos((z-1557)*.33)) if lo<1600 else 1408
            h=int(char)
            for x in range(max(1398,cx-h-1),min(1408 if lo<1600 else 1410,cx+h+1)+1):
                extra=1 if (j+x*3)%7==2 and abs(cx-x)>1 else 0
                n=h-max(0,abs(cx-x)-1)-extra
                if n<1:continue
                b.fill(x,68,z,x,67+n,z,"dirt")
                b.set(x,68+n,z,"grass_block")
                if (x*7+z*3)%11==0:b.set(x,69+n,z,"fern")
                elif (x*9+z*2)%17==2:b.set(x,69+n,z,"grass")
                elif (x*2+z*5)%23==9:b.set(x,69+n,z,"moss_carpet")
                if (x,z) in ((1402,1559),(1403,1560),(1406,1574),(1406,1575),
                              (1405,1575),(1401,1584),(1402,1584),(1403,1583),
                              (1407,1602),(1408,1602)):
                    b.set(x,69+n,z,"oak_leaves[persistent=true]")
    # 绢本南廊外有斜松和花树。两处借廊柱间加一踏，仅接驳原有干岸。
    for z in (1563,1587):
        b.fill(1389,69,z-1,1389,69,z+1,"stone_brick_stairs[facing=east]")
    for x,z,kind,branches in (
        (1387,1574,"cherry",((-4,76,-1),(-1,78,1),(0,76,-3),(-3,77,3))),
        (1385,1588,"spruce",((-6,76,-1),(-4,79,1),(-2,78,-2),(0,76,0)))):
        log="oak_log" if kind=="cherry" else "spruce_log"
        if x==1387:b.set(x,68,z,log)
        b.fill(x,69,z,x,71,z,log)
        b.branch(x,71,z,x-2,74,z,log)
        for u,y,v in branches:b.branch(x-2,74,z,x+u,y,z+v,log)
        leaf=kind+"_leaves[persistent=true]"
        for u,y,v in branches:
            for r in (1,2,3,4):
                for i in range(-2,3):
                    for j in range(-2,3):
                        k=r-abs(i)-abs(j)
                        if k not in (0,1) or i*i+j*j+2*k>5 or x+u+i>=1389:continue
                        a,c=x+u+i,z+v+j
                        if b.get(a,y+k,c) is None:b.set(a,y+k,c,leaf)


def _mercy(b):
    # 样1704、1203。西北钟楼，北面楼，东偏三间及围院，南端藤架与三间前殿。
    # 先把长廊接到北楼东侧，临池层按图桩托。北楼外不再留方形大草坪。
    b.land(1324,1465,1346,1487)
    b.land(1347,1489,1395,1506)
    b.land(1390,1507,1408,1599)
    b.land(1348,1589,1411,1645)
    for z in range(1507,1533):
        b.water(1348,z,min(1387,1359+5*(z-1507)),z)
    # 由北门沿岸后折入钟楼，另留一条绕楼通道。石旁枝影依绢本，位置推定。
    _walk(b,(397.5,659),(397.5,660.5),(404.5,660.5),(404.5,662))
    _walk(b,(404.5,660.5),(410,660.5),(411,665),(413,665))
    _tree(b,393.75,656,803,"cherry",15)
    _mercy_clock_rocks(b)
    _mercy_clock(b,*P(397.5,656.5))
    _mercy_clock_finish(b,*P(397.5,656.5))
    _mercy_clock_frames_185(b,*P(397.5,656.5))
    _mercy_north(b)
    _mercy_court(b)
    # 正殿从东西桥头之间的南路入，东西桥之间另有过廊，不把图号 14 当作一座殿。
    b.fill(1391,68,1595,1412,68,1597,PATH)
    b.fill(1396,68,1596,1398,68,1611,PATH)
    # 西桥东头落在前殿西南角。沿端柱外侧接台沿，不把园路铺在南栏下或横枋上。
    b.fill(1353,68,1609,1398,68,1611,PATH)
    b.fill(1353,68,1606,1355,68,1608,PATH)
    b.fill(1363,68,1605,1365,68,1610,PATH)
    # 沿用游览接线，取绢本所见两丛山石之间的空地绕行，不把路面压在石下。
    b.fill(1383,68,1610,1385,68,1622,PATH)
    b.fill(1384,68,1620,1387,68,1622,PATH)
    b.fill(1386,68,1620,1388,68,1636,PATH)
    b.fill(1386,68,1634,1405,68,1636,PATH)
    b.fill(1403,68,1635,1405,68,1642,PATH)
    _mercy_front(b)
    _mercy_water_house(b)
    _mercy_shore(b)
    _view(b,"慈云普护",411.25,692.5)


def _shangao_shell(b,x,z,cols):
    """样018-4-1九间及外梯间。西侧可观射，东侧依绢本灰砖墙脚、上层槛窗。"""
    from timber import _Frame,_roof
    post="stripped_oak_log"
    plate="spruce_log[axis=z]"
    b.fill(x-9,69,z-33,x+9,69,z+33,STONE)
    b.fill(x-9,70,z-33,x+9,70,z+33,EDGE)
    b.fill(x-8,70,z-31,x+8,70,z+31,PATH)
    b.fill(x-3,70,z-28,x+5,70,z+28,WOOD)
    b.fill(x-8,77,z-31,x+8,77,z+31,WOOD)
    # 三路踏跺按月台正中的三个开间，分踏石落在开间柱线上。
    for j in range(-10,11):
        end=j in (-10,-3,3,10)
        b.set(x-10,69,z+j,EDGE if end else STONE)
        for i in (0,1):
            b.set(x-11+i,69+i,z+j,EDGE if end else "stone_brick_stairs[facing=east]")
    # 后明间下庭。两端山面落到台明，坡道不在端梯间横穿外山墙。
    for j in range(-3,4):
        end=abs(j)==3
        b.set(x+10,69,z+j,EDGE if end else STONE)
        for i in (0,1):
            b.set(x+11-i,69+i,z+j,EDGE if end else "stone_brick_stairs[facing=west]")
    for s in (-1,1):
        v=z+s*32
        b.fill(x-8,71,v,x+8,82,v,STONE)
        b.fill(x-8,82,v,x+8,82,v,EDGE)
        for i in (-8,8):
            b.fill(x+i,71,v,x+i,81,v,PATH)
    # 以营造尺0.32米折格，8尺3寸与6尺8寸分别取柱下净高5、4。
    # 两层脚面差7格，内含一格枋和一格楼板。保持台前旧站与楼下脚面标高。
    for f,front,e in ((71,-3,76),(78,-5,82)):
        for a in (-8,front,5,8):
            b.fill(x+a,e,z-31,x+a,e,z+31,plate)
        for j in cols[1:-1]:
            b.fill(x-8,e,z+j,x+8,e,z+j,"spruce_log[axis=x]")
            for a in (-8,front,5,8):
                b.fill(x+a,f,z+j,x+a,e-1,z+j,post)
                if f==71:b.set(x+a,f,z+j,EDGE)
            for a in (-8,8):
                b.set(x+a,e,z+j,TEAL)
                for k in (-1,1):
                    b.set(x+a,e-1,z+j+k,"spruce_stairs[half=top,facing="+
                          ("south" if k<0 else "north")+"]")
        for j in range(-31,32):
            if j in cols:continue
            v=z+j
            # 下层东壁仅在明间通庭。上层槛下为木裙，框心成排。山边不再横穿明廊。
            if f==71:
                if abs(j)>1:
                    b.fill(x+8,f,v,x+8,f+1,v,STONE)
                    b.fill(x+8,f+2,v,x+8,e-1,v,"white_terracotta")
                if abs(j)==2:
                    b.fill(x+8,f,v,x+8,e-1,v,WOOD)
                    b.fill(x+8,f+2,v,x+8,e-2,v,PAPER)
                if abs(j)<2:b.set(x+8,e-1,v,"dark_oak_log[axis=z]")
            else:
                b.set(x+8,f,v,"stripped_oak_wood")
                b.fill(x+8,f+1,v,x+8,e-1,v,PAPER if j%3 else "spruce_fence")
                # 西上廊用低栏，隔间敞看校场。
                b.set(x-8,f,v,"spruce_fence")
            # 楼下西窗可开，中心门留三格。楼上板墙与后罩另依内檐贴样。
            if abs(j)>29:continue
            for a in (front,5):
                q=x+a
                if abs(j)<3 or a==5 and abs(j) in (6,7,25,26):
                    if abs(j)==2:
                        b.fill(q,f,v,q,e-1,v,WOOD)
                        b.fill(q,f+1,v,q,e-2,v,PAPER)
                    else:
                        b.set(q,e-1,v,BEAM)
                    continue
                b.set(q,f,v,BEAM)
                b.set(q,e-1,v,"spruce_fence")
                if a>0:
                    b.fill(q,f+1,v,q,e-2,v,PAPER if j%2 else "dark_oak_fence")
                elif j-1 in cols or j+1 in cols:
                    b.fill(q,f+1,v,q,e-2,v,WOOD)
                    b.set(q-1,e-2,v,"spruce_trapdoor[open=true,facing=west]")
                else:
                    b.set(q-1,e-1,v,"spruce_trapdoor[half=top,facing=west]")
    # 绢本的一道卷棚歇山罩住上下层，山墙下不另叠檐。二层楼板外露浅色带板。
    for s in (-1,1):
        b.fill(x+8*s,77,z-31,x+8*s,77,z+31,"stripped_oak_log[axis=z]")
        for j in cols[1:-1]:
            b.set(x+8*s,77,z+j,"chiseled_sandstone")
    b.fill(x-8,82,z-31,x-8,82,z+31,"blue_terracotta")
    b.fill(x+8,82,z-31,x+8,82,z+31,"blue_terracotta")
    _roof(_Frame(b,x,z,"w"),83,65,17,3,"juan_xie","gray","study",cols)


def _shangao_stairs(b,x,z):
    # 两端梯间各三格，两格踏步直上，后梯在北第三次间。七步走完七格层差。
    # 梯向据图中所占条带推定。上层以栏隔开梯洞，防止误入。
    def run(u,v,rear=False):
        for i in range(7):
            a=u if rear else u+i
            c=v-i if rear else v
            b.fill(a,72+i,c,a,74+i,c,"air")
            b.set(a,71+i,c,"spruce_stairs[facing="+("north" if rear else "east")+"]")
            if i:b.set(a,70+i,c,"dark_oak_stairs[half=top,facing="+
                       ("south" if rear else "west")+"]")
    for s in (-1,1):
        v=z+29*s
        b.fill(x-2,71,v,x+4,75,v,WOOD)
        b.fill(x-1,73,v,x+3,74,v,"dark_oak_fence")
        b.fill(x-3,76,v,x+5,76,v,"dark_oak_log[axis=x]")
        b.fill(x-3,78,v,x+4,78,v,"spruce_fence")
        b.fill(x+6,78,v,x+7,81,v,"air")
        b.fill(x+6,81,v,x+7,81,v,BEAM)
        for j in (30,31):
            run(x-2,z+s*j)
            b.fill(x-3,78,z+s*j,x-3,78,z+s*j,"spruce_fence")
        for k in (-3,4):b.fill(x+k,78,v,x+k,81,v,"stripped_oak_log")
    # 后梯与内室之间隔板。后廊是独立通道，两头落脚面不穿板缝。
    b.fill(x+5,71,z-22,x+5,75,z-17,BEAM)
    b.fill(x+5,73,z-21,x+5,74,z-17,"spruce_fence")
    b.fill(x+5,78,z-22,x+5,78,z-17,"spruce_fence")
    for a in (6,7):
        run(x+a,z-16,True)
        b.set(x+a,78,z-16,"spruce_fence")
    # 仅在有实梁的转折和门心两侧照明。
    for a,j,y in ((-5,-29,75),(-5,29,75),(7,-10,75),(0,-3,75),(0,3,75),
                  (-6,-10,75),(-6,10,75),(2,-23,81),(2,23,81),(2,-3,81),(2,3,81)):
        b.set(x+a,y,z+j,"lantern[hanging=true]")


def _shangao_seat(b,x,z):
    # 明间后金柱移至X625，宝座床落在其后两柱之间。床罩面西，外檐槛窗仍在。
    b.fill(x+5,78,z-2,x+7,78,z+2,BEAM)
    b.fill(x+4,78,z-1,x+4,78,z+1,"dark_oak_slab")
    b.fill(x+5,79,z-1,x+6,79,z+1,"yellow_carpet")
    b.fill(x+7,79,z-2,x+7,80,z+2,"red_terracotta")
    b.set(x+7,80,z,GOLD)
    for k in (-2,2):
        b.fill(x+5,79,z+k,x+5,81,z+k,"stripped_dark_oak_log")
        b.set(x+6,79,z+k,"dark_oak_stairs[facing=east]")
        b.set(x+6,80,z+k,"spruce_slab")
        b.set(x+5,81,z+k,TEAL)
    b.fill(x+5,81,z-1,x+5,81,z+1,"spruce_fence")
    for k in (-1,1):
        b.set(x+5,80,z+k,"spruce_stairs[half=top,facing="+("north" if k<0 else "south")+"]")
    b.fill(x+5,82,z-2,x+7,82,z+2,"dark_oak_log[axis=z]")


def _shangao_duty(b,x,z,five=False,slope=False):
    """样018-7贴校场三排值房的西廊。据018-1与样1203复核错位。"""
    from timber import _Frame,_roof
    cols=(-15,-9,-3,3,9,15) if five else (-10,-3,3,10)
    r=cols[-1]
    # 檐下留出南北行走的位置。门阶退在廊内，贴坡那排不穿后门。
    b.fill(x-5,68,z-r,x-3,68,z+r,PATH)
    b.fill(x-2,69,z-r,x+5,69,z+r,STONE)
    b.fill(x-1,69,z-r+1,x+4,69,z+r-1,PATH)
    for s in (-1,1):
        u=z+r*s
        b.fill(x-2,70,u,x+5,73,u,STONE)
        b.fill(x-1,71,u,x+4,73,u,"white_terracotta")
    for a in (-5,-2,5):
        b.fill(x+a,74,z-r,x+a,74,z+r,"spruce_log[axis=z]")
        for j in cols:
            b.set(x+a,69,z+j,EDGE)
            b.fill(x+a,70,z+j,x+a,73,z+j,"stripped_spruce_log")
    for j in cols:b.fill(x-5,74,z+j,x+5,74,z+j,"spruce_log[axis=x]")
    for j in range(-r+1,r):
        if j in cols:continue
        v=z+j
        for a in (-2,5):
            q=x+a
            if a==5 and slope:
                b.fill(q,70,v,q,73,v,STONE)
                b.fill(q,71,v,q,73,v,"white_terracotta")
            elif abs(j)<=1:
                b.set(q,73,v,BEAM)
                b.set(q+(-1 if a<0 else 1),69,v,
                      "stone_brick_stairs[facing="+("east" if a<0 else "west")+"]")
            else:
                b.set(q,70,v,STONE)
                b.fill(q,71,v,q,72,v,WOOD if abs(j)==2 or j in (-6,6,-12,12) else PAPER)
                b.set(q,73,v,BEAM)
    for j in cols:
        b.set(x-5,73,z+j,"spruce_stairs[facing=east,half=top]")
    for s in (-1,1):
        b.set(x-4,73,z+s*3,"lantern[hanging=true]")
    _roof(_Frame(b,x,z,"w"),75,2*r+1,11,1,"juan","gray","service",cols)


def _shangao_courts(b,x,z):
    # 样018-1楼后相向各三间，晚图样1203仍有分院和两列屋。
    # 择其重合关系，不沿旧版四边绕廊。墙门位置按缩尺图就近取整。
    def door(u,v,across=False):
        for i in range(-2,3):
            a,c=(u+i,v) if across else (u,v+i)
            b.fill(a,69,c,a,72,c,"stripped_oak_log" if abs(i)==2 else "air")
            b.set(a,73,c,"dark_oak_log[axis="+("x" if across else "z")+"]")
            b.set(a,68,c,EDGE)
    wall(b,x+35,69,z-43,x+35,z+43)
    door(x+35,z)
    b.fill(x+11,68,z-1,x+38,68,z+1,PATH)
    for s in (-1,1):
        # 中院、南北配院与外门。院内横墙门偏东，后门可通。两条沿边路留净。
        h=z+s*18
        r=z+s*43
        v=z+s*36
        # 样018-1，两道横墙的门记都正对三间配殿中跨。
        # 从中院出门后可沿东山折墙的小口入边巷，向西通平顶夹道。
        b.fill(x+20,68,z+2*s,x+22,68,z+s*29,PATH)
        b.fill(x+10,68,z+s*23,x+33,68,z+s*25,PATH)
        b.fill(x+10,68,z+s*26,x+10,68,z+s*39,PATH)
        b.fill(x+6,68,z+s*37,x+11,68,z+s*39,PATH)
        b.fill(x+31,68,z+s*23,x+33,68,z+s*42,PATH)
        wall(b,x+9,69,h,x+35,h)
        door(x+21,h,True)
        wall(b,x+5,69,r,x+35,r)
        door(x+32,r,True)
        b.fill(x+31,68,z+s*39,x+33,68,z+s*46,PATH)
        b.fill(x+2,68,z+s*44,x+32,68,z+s*46,PATH)
        # 绢本配殿卷棚、三间廊柱、砖槛墙和中心门。门内保持空进深。
        hall(b,x+21,69,v,19,11,3,style="garden",roof="juan",facing="s" if s<0 else "n",
             base=1,h=6,overhang=1,interior=False)
        for i in (-9,-3,3,9):
            b.fill(x+21+i,71,v-5*s,x+21+i,73,v-5*s,"stripped_oak_log")
        for i in (-8,-7,-6,-5,-4,4,5,6,7,8):
            u=x+21+i
            b.set(u,70,v-3*s,STONE)
            b.fill(u,71,v-3*s,u,72,v-3*s,"dark_oak_log" if abs(i)==6 else PAPER)
            b.set(u,73,v-3*s,TEAL)
        # 卷棚前檐还原明间和左右次间的三跨空廊。外檐去掉通用的一格实壁。
        # 里口在正中三格留通门。两边门扇下裙上棂仅据绢本近似处理。
        for j in range(-8,9):
            u=x+21+j
            if j%6!=3:
                b.set(u,73,v-5*s,"spruce_slab[type=top]")
            if abs(j)==2:
                b.set(u,70,v-3*s,"stripped_oak_log")
                b.set(u,71,v-3*s,"oak_fence")
                b.set(u,72,v-3*s,PAPER)
        # 后墙接院界，收掉通用穿堂的后门和背阶。
        for i in range(-3,4):
            u=x+21+i
            b.fill(u,70,v+5*s,u,73,v+5*s,STONE)
            b.fill(u,71,v+5*s,u,73,v+5*s,"white_terracotta")
        b.fill(x+18,69,r,x+24,69,r,STONE)
        # 配殿台明沿山面止，不把通用出沿顶到巷口。两路在石脚外齐地穿过。
        for u in (x+11,x+31):
            b.fill(u,69,v-6,u,69,v+6,"air")
            b.fill(u,68,z+s*26,u,68,z+s*(42 if u==x+31 else 39),EDGE)
        # 图三两翼东山各有短墙收至横墙，门在二墙相交前。
        # 墙头收至廊柱下，最后一格用梁下白粉墙，不叠一个瓦顶进斗拱。
        wall(b,x+30,69,h+s,x+30,z+29*s)
        door(x+30,z+s*24)
        b.fill(x+30,70,z+30*s,x+30,72,z+30*s,"white_terracotta")
        # 两山外短夹道。平顶依绢本南端和样1203近楼小格，背侧开向配院。
        a=z+s*34
        t=z+s*42
        wall(b,x-5,69,a,x-5,z+s*(58 if s<0 else 66))
        wall(b,x+5,69,a,x+5,r)
        door(x+5,z+38*s)
        b.fill(x-4,68,a,x+4,68,t,STONE)
        for j in (34,38,42):
            b.fill(x-5,74,z+s*j,x+5,74,z+s*j,"spruce_log[axis=x]")
        b.fill(x-5,75,a,x+5,75,t,EDGE)
        # 绢本所见南侧平顶抵山。两山台明比砖山多出一格，顶与墙也接到砖山。
        joint=z+33*s
        b.fill(x-5,75,joint,x+5,75,joint,EDGE)
        b.fill(x-5,74,joint,x+5,74,joint,"spruce_log[axis=x]")
        for i in (-5,5):
            b.fill(x+i,71,joint,x+i,73,joint,"white_terracotta")
            b.set(x+i,76,joint,"stone_brick_slab")
        for n in (-5,5):
            b.fill(x+n,76,a,x+n,76,t,"stone_brick_slab")
        b.fill(x-4,69,t,x+4,73,t,"white_terracotta")
        door(x,t,True)
        b.fill(x-4,74,t,x+4,74,t,STONE)
        b.fill(x-1,68,t,x+1,68,z+53*s,PATH)
        b.fill(x-7,68,z+51*s,x+1,68,z+53*s,PATH)
        # 短墙向外侧值房收头，两门之间仍是露天夹道。接口补足砖脚。
        q=z+(58*s if s<0 else 67*s)
        u=x-6 if s<0 else x-5
        b.fill(u,69,q,u,72,q,STONE)
        b.fill(u,70,q,u,72,q,"white_terracotta")
        b.set(u,73,q,EDGE)
        # 绢本及石印南端粉墙下有石脚，收在既有通行口两侧。
        if s>0:
            for k in (-4,-3,3,4):
                b.set(x+k,69,t,STONE)
                b.set(x+k,70,t,PATH)
            for j in (34,35,41,42):
                b.set(x+5,70,z+j,PATH)
            b.fill(x-5,70,a,x-5,70,t,PATH)
        door(x-5,z+52*s)
        b.set(x,74,z+38*s,"lantern[hanging=true]")
        # 样018-7、018-1与总图，楼北最近一排五间、楼南最近一排三间。
        # 不以同一端房镜像，远列未能合准者不顺推。
        u=x-1 if s<0 else x
        c=z-74 if s<0 else z+78
        _shangao_duty(b,u,c,five=s<0)
        b.fill(x+8,68,z+44*s,x+10,68,c,STONE)
        b.fill(u+6,68,c-1,x+9,68,c+1,PATH)
        _tree(b,229,748+s*4,90+s,"oak",9)
    # 两图均见楼南第二排三间东错。晚图的西檐投在现有南北石路旁，
    # 保留檐下贯通，贴东坡收实墙。不开无据的东山坡出口。
    _shangao_duty(b,x+9,z+101,slope=True)


def _shangao_north(b,x,z):
    """样018-7、018-1和晚图样1203。五间以北折西两间，两进另带浅廊。"""
    from timber import _Frame,_roof
    # 五间以西错十格，留五格夹地。接墙不添屋顶。短房把一级踏步收在外檐柱间。
    b.fill(x-8,68,z-7,x+7,68,z+7,STONE)
    b.fill(x-7,68,z-7,x-7,68,z+11,PATH)
    b.fill(x-7,68,z+11,x+1,68,z+11,PATH)
    b.fill(x+1,68,z+11,x+1,68,z+15,PATH)
    b.fill(x+2,69,z+8,x+2,72,z+12,STONE)
    b.fill(x+2,70,z+8,x+2,72,z+12,"white_terracotta")
    b.fill(x+2,73,z+8,x+2,73,z+12,"stone_brick_slab")
    b.fill(x-7,69,z-7,x+7,69,z+7,STONE)
    b.fill(x-7,69,z-7,x-7,69,z+7,PATH)
    b.set(x-7,69,z+8,"stone_brick_stairs[facing=north]")
    b.fill(x-5,69,z-6,x+6,69,z+6,PATH)
    for j in (-7,7):
        b.fill(x-6,70,z+j,x+7,73,z+j,STONE)
        b.fill(x-5,71,z+j,x+6,73,z+j,"white_terracotta")
    for j in (-7,0,7):
        b.fill(x-8,74,z+j,x+7,74,z+j,"spruce_log[axis=x]")
    for i in (-8,-6,1,7):
        u=x+i
        for j in (-7,0,7):
            b.set(u,69,z+j,EDGE)
            b.fill(u,70,z+j,u,73,z+j,"stripped_spruce_log")
        b.fill(u,74,z-7,u,74,z+7,"spruce_log[axis=z]")
    # 图未指用途，内不添铺盖。西檐开两口，后墙留窄窗，装修从简。
    for s in (-1,1):
        for j in range(1,7):
            v=z+s*j
            if j in (3,4):
                b.set(x-6,73,v,BEAM)
                b.set(x-8,69,v,"stone_brick_stairs[facing=east]")
            else:
                b.set(x-6,70,v,STONE)
                b.fill(x-6,71,v,x-6,72,v,PAPER if j in (1,6) else "stripped_spruce_log")
                b.set(x-6,73,v,BEAM)
            b.set(x+7,70,v,STONE)
            b.fill(x+7,71,v,x+7,73,v,"white_terracotta")
            if j in (3,4):
                b.fill(x+7,71,v,x+7,72,v,PAPER)
                b.set(x+7,73,v,WOOD)
    _roof(_Frame(b,x,z,"w"),75,15,16,1,"juan","gray","service",(-7,0,7))

    # 样018-7的北端两个门记与五间南侧同形。样1203仍见北接西折，未标门。
    # 从短房西檐北柱量24格，转西17格。坡地只在门内和小间抬一级。
    u,v=x-8,z-31
    def edge(i,j,raised=False):
        a,c=u+i,v+j
        h=70 if raised else 69
        b.set(a,h-1,c,STONE)
        b.set(a,h,c,STONE)
        b.fill(a,h+1,c,a,h+3,c,"white_terracotta")
        b.set(a,h+4,c,"stone_brick_slab")
    for j in range(24):
        edge(0,j,j<2)
    for i in range(-9,0):
        edge(i,0,True)
    for i in range(-17,-10):
        edge(i,10,True)
    edge(-17,9,True)
    for i in range(-6,0):
        edge(i,10)
    # 两处均取两格净口。门框、墙帽与踏石用本区小院做法，入口不安额。
    for j in (4,20):
        for k in range(j-1,j+3):
            c=v+k
            jamb=k in (j-1,j+2)
            if jamb:b.set(u,68,c,EDGE)
            b.fill(u,69,c,u,71,c,"stripped_spruce_log" if jamb else "air")
            b.set(u,72,c,"dark_oak_log[axis=z]")
            if not jamb:
                b.fill(u-2,68,c,u+2,68,c,PATH)
        for i,face in ((-1,"east"),(1,"west")):
            b.fill(u+i,73,v+j-1,u+i,73,v+j+2,
                   "stone_brick_stairs[facing="+face+"]")
        b.fill(u,73,v+j-1,u,73,v+j+2,STONE)
        b.fill(u,74,v+j-1,u,74,v+j+2,"stone_brick_slab")
    # 西端一小格，两道重线作山面。朝内开间，小灰顶及装修推拟，不定用途。
    a,c=u-17,v
    b.fill(a,69,c,a+7,69,c+8,STONE)
    b.fill(a+1,69,c+1,a+6,69,c+7,PATH)
    b.fill(a+1,70,c+1,a+6,73,c+7,"air")
    for dz in (0,8):
        b.fill(a,70,c+dz,a+7,73,c+dz,STONE)
        b.fill(a+1,71,c+dz,a+6,73,c+dz,"white_terracotta")
        b.fill(a,74,c+dz,a+7,74,c+dz,"spruce_log[axis=x]")
    for i in (0,7):
        for dz in (0,8):
            b.set(a+i,69,c+dz,EDGE)
            b.fill(a+i,70,c+dz,a+i,73,c+dz,"stripped_spruce_log")
        b.fill(a+i,74,c,a+i,74,c+8,"spruce_log[axis=z]")
    b.fill(a,70,c+1,a,70,c+7,STONE)
    b.fill(a,71,c+1,a,73,c+7,"white_terracotta")
    for j in range(1,8):
        i=a+7
        b.set(i,73,c+j,BEAM)
        if j in (2,6):
            b.fill(i,70,c+j,i,72,c+j,"stripped_spruce_log")
        elif j in (1,7):
            b.set(i,70,c+j,STONE)
            b.fill(i,71,c+j,i,72,c+j,PAPER)
        else:
            b.fill(i,70,c+j,i,72,c+j,"air")
    _roof(_Frame(b,a+3,c+4,"e"),75,9,8,1,"juan","gray","service",(-4,4))
    # 原有北坡高一格。横墙两段之间通行，石阶只在高低交接处，外径顺场地。
    for j in (4,5):
        b.fill(u-9,69,v+j,u-4,69,v+j,PATH)
        b.fill(u-9,70,v+j,u-4,70,v+j,"air")
        b.set(u-3,69,v+j,"stone_brick_stairs[facing=west]")
    b.fill(u-9,69,v+6,u-8,69,v+15,"coarse_dirt")
    b.fill(u-9,70,v+6,u-8,70,v+15,"air")
    for j in (14,15):
        b.set(u-7,69,v+j,PATH)
        b.set(u-6,69,v+j,"stone_brick_stairs[facing=west]")
    b.fill(u-5,68,v+14,u-4,68,v+21,"coarse_dirt")
    b.fill(u-5,68,v+20,u-3,68,v+21,"coarse_dirt")
    b.fill(u-5,68,v+22,u-5,68,v+28,"coarse_dirt")
    b.fill(u-5,68,v+27,u-1,68,v+28,"coarse_dirt")

    # 船坞东口。样1704、1196、1203与底图151均有南北夹道。
    # 桥架无立样。两岸内收承台，木梁跨水，下留净空。沿线不改水边和船坞。
    mid=662
    b.fill(660,68,1650,664,68,1652,PATH)
    b.fill(665,68,1650,670,68,1651,PATH)
    b.fill(671,68,1650,671,68,1651,"stone_brick_stairs[facing=west]")
    # 接既有低岸斜路。两列都落到 Y67 脚面，重整坡土后也留出下一级上空。
    b.fill(672,67,1650,672,67,1651,"stone_brick_stairs[facing=west]")
    b.fill(672,68,1650,672,68,1651,"air")
    b.fill(660,68,1684,664,68,1687,PATH)
    b.fill(655,68,1685,659,68,1687,PATH)
    # 旧岸露石不铲。只在两列陆上踏石与南侧路肩下补足一层，最低 Y67。
    for a in (1656,1657,1679,1680):
        b.fill(660,67,a,664,67,a,STONE)
    b.fill(664,67,1681,664,67,1684,STONE)
    for s,face in ((-1,"south"),(1,"north")):
        for d in range(11,16):
            a=1668+s*d
            y=69+(15-d)//2
            for i in range(-2,3):
                u=mid+i
                b.fill(u,68,a,u,y-1,a,STONE)
                if abs(i)==2:
                    b.set(u,y,a,EDGE)
                    if d%2:
                        b.set(u,y+1,a,"stripped_dark_oak_log")
                        b.set(u,y+2,a,"dark_oak_slab")
                    else:
                        b.set(u,y+1,a,"dark_oak_fence")
                else:
                    b.set(u,y,a,"stone_brick_stairs[facing="+face+"]" if d%2 else PATH)
    for a in range(1658,1679):
        d=abs(a-1668)
        if d in (2,7,10):
            b.fill(mid-2,70,a,mid+2,70,a,"dark_oak_log[axis=x]")
        else:
            for i in (-2,0,2):
                b.set(mid+i,70,a,"dark_oak_log[axis=z]")
        b.fill(mid-1,71,a,mid+1,71,a,WOOD)
        for i in (-2,2):
            b.set(mid+i,71,a,"stripped_spruce_log[axis=z]")
            if d in (2,7):
                b.set(mid+i,72,a,"stripped_dark_oak_log")
                b.set(mid+i,73,a,"dark_oak_slab")
            else:
                b.set(mid+i,72,a,"dark_oak_fence")

def _shangao_lightbase(b,x,z):
    # 样018-4-1六角座的角尖朝南北。承杆口为推演，空座不立节庆灯杆。
    b.fill(x-1,68,z-1,x+1,68,z+1,PATH)
    b.fill(x-1,69,z-1,x+1,69,z+1,EDGE)
    b.set(x,69,z,"polished_blackstone")
    b.set(x,70,z,"polished_blackstone_slab")
    for s in (-1,1):
        b.set(x+s,70,z,"chiseled_stone_bricks")
        b.set(x,70,z+s,"chiseled_stone_bricks")
        b.set(x+s,71,z,"smooth_stone_slab")
        for k in (-1,1):
            facing="south" if k<0 else "north"
            b.set(x+s,70,z+k,"stone_brick_stairs[facing="+facing+"]")


def _shangao_windows(b,x,z,cols):
    # 样018-4-1。西窗外是楼下观赏炕，内是北梢等处的床。两者不穿槛相通。
    # 抬槛一格，边扇掩，中段支起。楼上西窗随柱线向外移两格，前廊不加炕。
    for lo,hi in zip(cols[1:-2],cols[2:-1]):
        if lo<0<hi:
            continue
        a,c=z+lo+1,z+hi-1
        for q,f,e in ((x-3,71,76),(x-5,78,82)):
            b.fill(q,f+1,a,q,f+1,c,"stripped_spruce_log[axis=z]")
            if f==71:
                b.fill(q,f+2,a,q,f+2,c,PAPER)
            for v in (a,c):
                b.fill(q,f+2,v,q,e-2,v,PAPER)
                b.set(q,e-1,v,WOOD)
            # 宽窗加一道中直棂，其余留上部开口。两侧沿用原支窗的折板。
            if c-a==5:
                b.fill(q,f+2,a+2,q,e-2,a+2,"stripped_oak_log")
        # 绢本东背楼上连窗有分框和木裙。按间收边，保留山面与两端梯间。
        for v in range(a,c+1):
            rail=v==(a+c)//2 and c-a>=4
            b.fill(x+8,79,v,x+8,80,v,"stripped_oak_log" if rail else PAPER)
            b.set(x+8,81,v,"stripped_spruce_log[axis=z]")
    # 明间两侧补扇下裙板与抱框收头。保留原门楣，前后各三格通道。
    for q in (x-3,x+5,x+8):
        for s in (-1,1):
            b.set(q,72,z+s*2,WOOD)
            b.set(q,75,z+s*2,"stripped_dark_oak_log")
    # 楼上南第二次间南缝，板墙中门及后廊门。按贴样门宽与开间之比各收两格。
    # 中门的西抱框沿板墙内收一格。后门以金柱、檐柱为边，不占门内脚面。
    b.fill(x-2,78,z+16,x-2,81,z+16,"stripped_spruce_log")
    b.fill(x-1,78,z+16,x-1,81,z+16,"stripped_dark_oak_log")
    for a in (6,7):
        b.set(x+a,81,z+16,"dark_oak_log[axis=x]")
        b.set(x+a,80,z+16,"spruce_slab[type=top]")


def _shangao_kan(b,x,z,cols):
    # 楼下前廊比后廊多三尺五寸。炕占两格，外留两格。随柱缝收首尾，
    # 炕身、护沿和铺垫为转译，档中不载炕段数、面料与炉口。
    for lo,hi in zip(cols[1:-2],cols[2:-1]):
        if lo<0<hi:
            continue
        a,c=z+lo+1,z+hi-1
        b.fill(x-4,71,a,x-4,71,c,STONE)
        b.fill(x-5,71,a,x-5,71,c,"stripped_spruce_log[axis=z]")
        # 外角各收半级踏脚，留一格光木沿再铺垫，脚面不跨过厚毯跳级。
        # 踏脚为游览转译，收在原两格炕深以内，柱缝与整条外廊仍可行。
        b.fill(x-4,72,a+1,x-4,72,c-1,"light_gray_carpet")
        b.fill(x-5,72,a+2,x-5,72,c-2,"light_gray_carpet")
        for v in (a,c):
            b.set(x-5,71,v,"dark_oak_slab")
            b.set(x-4,71,v,WOOD)
            b.set(x-4,72,v,"dark_oak_slab")


def _shangao_apron(b):
    """马道东侧至值房前，沿原草地两条等高线接路，不改斜马道和土山。"""
    # 样018-7与样1203均在长排和马道之间留出场地。南面山嘴止在场边。
    # 此处加踏石会触发整地，反把原草肩拉低。按 studyB 逐段保留顶高69的两片草肩。
    # 每段为起讫Z、起讫X；围线不对应图上的构筑物。
    for z,Z,x,X in (
        (1930,1930,599,599),(1931,1931,598,599),(1932,1933,595,599),
        (1934,1934,595,598),(1935,1935,595,597),(1936,1936,595,596),
        (1937,1939,596,596),(1940,1940,597,598),(1941,1943,597,599),
        (1944,1944,598,602),(1945,1946,599,603),(1947,1947,599,602),
        (1948,1948,600,601),
        (1950,1950,592,596),(1951,1951,590,598),(1952,1952,589,598),
        (1953,1954,587,599),(1955,1957,586,599),(1958,1959,585,599),
        (1960,1960,586,599),(1961,1964,586,598),(1965,1967,587,598),
        (1968,1970,588,598),(1971,1971,589,598),(1972,1973,590,598),
        (1974,1975,591,598),(1976,1977,592,598),(1978,1979,593,598),
        (1980,1982,594,598),(1983,1985,595,598),(1986,1986,596,598),
        (1987,1990,596,599),(1991,1993,597,599),(1994,1999,598,599),
        (2000,2003,599,599),
    ):
        b.land(x,z,X,Z,69)
    # 固定土面后树种筛选会跳过此两株。用原生成器原变体在同格留下原树。
    from grove import tree
    from blockstates import string
    for x,y,z,kind,form in ((598,69,1942,3,5),(600,68,1969,7,6)):
        for dx,dy,dz,state in zip(*tree(kind,form)):
            b.set(x+dx,y+dy,z+dz,string(state))
    # 北折处各接一段，长房两道门前各一段。卧石仅作游戏半级，不立台明、铺甬路。
    for x,z in ((600,1949),(595,1949),(599,1978),(600,1995)):
        b.set(x,69,z,"andesite_slab")
    for x,z in ((601,1949),(594,1949),(599,1979),(600,1996)):
        b.set(x,69,z,"mossy_cobblestone_slab")


def _shangao_west_crest_161(skirt):
    """样018-7土山两处西凸，过腰转向东南。仅收顶层，不改原坡脚和临水余地。"""
    # 图上无脊高。北端仍用头靶背后的原脊，中段等量移土，向南随山脚缩颈。
    crest={(x,z) for x,z in skirt if ((x-544)/5)**2+((z-1913)/17)**2<1}
    nodes=((1935,547,548),(1938,545,550),(1943,542,552),
           (1947,543,553),(1951,547,554),(1957,550,555),
           (1963,547,556),(1968,545,555),(1973,547,557),
           (1978,549,559),(1981,552,560),(1984,556,561),
           (1989,562,565),(1994,565,566),(1996,566,566))
    for (z,l,r),(Z,L,R) in zip(nodes,nodes[1:]):
        for v in range(z,Z+1):
            t=(v-z)/(Z-z)
            a,b=round(l+(L-l)*t),round(r+(R-r)*t)
            crest.update((x,v) for x in range(a,b+1) if (x,v) in skirt)
    return crest


def _shangao_outposts(b):
    # 楼南近两列三间之外。样018-7、018-1辨廊线与值房签，样1203定外列长短。
    # 南端小排只取两格外形，不把早图的五间或朱线拟建屋另叠一层。
    from timber import _Frame,_roof

    def row(x,z,cols,depth,doors,veranda=False):
        r=cols[-1]
        front=x-depth//2
        back=front+depth
        a=front+2 if veranda else front
        b.land(front-3,z-r-1,back,z+r+1)
        b.fill(a,69,z-r,back,69,z+r,STONE)
        b.fill(a+1,69,z-r+1,back-1,69,z+r-1,PATH)
        if veranda:
            b.fill(front,68,z-r,front+1,68,z+r,PATH)
        for j in (-r,r):
            b.fill(a,70,z+j,back,73,z+j,STONE)
            b.fill(a+1,71,z+j,back-1,73,z+j,"white_terracotta")
        for i in (front,a,back) if veranda else (a,back):
            b.fill(i,74,z-r,i,74,z+r,"spruce_log[axis=z]")
            for j in cols:
                b.set(i,69,z+j,EDGE)
                b.fill(i,70,z+j,i,73,z+j,"stripped_spruce_log")
        for j in cols:
            b.fill(front,74,z+j,back,74,z+j,"spruce_log[axis=x]")
            if veranda:
                b.set(front,73,z+j,"spruce_stairs[facing=east,half=top]")
        # 山脚一侧收实。向场的槛窗、门与阶只是可游的小房做法，不代作内檐实测。
        for bay,(l,h) in enumerate(zip(cols,cols[1:])):
            m=(l+h)//2
            for j in range(l+1,h):
                v=z+j
                b.set(back,70,v,STONE)
                b.fill(back,71,v,back,73,v,"white_terracotta")
                b.set(a,73,v,BEAM)
                if bay in doors and m<=j<=m+1:
                    b.set(a if veranda else a-1,69,v,"stone_brick_stairs[facing=east]")
                else:
                    b.set(a,70,v,STONE)
                    jamb=(j in (m-1,m+2) if bay in doors else j==m)
                    b.fill(a,71,v,a,72,v,WOOD if jamb else PAPER)
            if bay in doors:
                b.set(a+1,73,z+m,"lantern[hanging=true]")
                b.set(a+1,74,z+m,"spruce_log[axis=x]")
        _roof(_Frame(b,x,z,"w"),75,2*r+1,depth+1,1,"juan","gray","service",cols)

    _shangao_apron(b)
    # 第三列向西返出，南口转到山嘴以南。末两间再向东收进。
    row(619,1987,(-17,-11,-6,0,6,11,17),10,(1,4),True)
    row(612,2044,(-9,-3,3,9),8,(1,))
    row(615,2061,(-5,0,5),6,(0,))

    # 样018-7及018-1在近楼两列之间均见顺第二排西檐的短线。
    # 做低矮接墙，止于南廊北柱，转角从西面绕入。高度推拟。
    b.fill(624,69,1929,624,69,1930,STONE)
    b.fill(624,70,1929,624,71,1930,"white_terracotta")
    b.fill(624,72,1929,624,72,1930,"stone_brick_slab")

    # 样018-7、1203共见两道山脚。西坡沿斜线收尖，东坡从两列值房之间探向南口。
    # 图上未注坡高。头靶与分叉定位西坡，近河收进，东坡止于石路。
    def shoulder(sections):
        skirt=set()
        for (z,l,h),(Z,L,H) in zip(sections,sections[1:]):
            for v in range(z,Z+1):
                t=(v-z)/(Z-z)
                skirt.update((i,v) for i in range(round(l+(L-l)*t),round(h+(H-h)*t)+1))
        for floor in (69,70,71,72):
            if floor==72:
                # 东边小山嘴不到脊线，不另加顶。
                skirt=_shangao_west_crest_161(skirt)
            for i,v in sorted(skirt):
                if floor>69:
                    b.set(i,floor-1,v,"dirt")
                b.set(i,floor,v,"grass_block")
            # 每层至少后收两格，不在山口突然竖起整道土壁。
            for _ in range(2):
                skirt={(i,v) for i,v in skirt
                       if all((i+dx,v+dz) in skirt for dx,dz in ((1,0),(-1,0),(0,-1),(0,1)))}
    # 样018-7头靶西侧有“土山”签。北段在靶后，腰部向西展开，近南口转细。
    shoulder(((1883,530,542),(1885,527,544),(1891,529,550),(1897,535,550),
              (1907,535,553),(1912,537,553),(1918,537,554),(1924,539,558),
              (1932,538,558),(1942,530,562),(1947,531,562),(1956,537,567),
              (1964,531,567),(1970,532,568),(1974,530,571),(1984,533,571),
              (1987,548,572),(1990,554,574),(1998,558,574),(2007,564,576),
              (2015,566,578),(2021,568,576),(2028,570,578),(2033,571,579),
              (2039,574,578),(2045,578,582),(2051,580,581)))
    shoulder(((2008,618,621),(2012,612,623),(2014,603,623),(2018,598,622),
              (2021,599,622),(2024,605,623),(2027,609,622),(2030,618,620)))


def _south_lodgings_143(b):
    """长院西梢与下一院南房。按样1704短格取两面柱网，开扇、阶宽为推拟。"""
    # 独立布置偶数间，不让通用厅房的正中门切掉中柱。前檐各在内院一面。
    for z,direction,cols,door in ((2290,1,(665,670,675),672),
                                  (2390,-1,(684,689,695,701,706),692)):
        low=direction==1
        beam=73 if low else 74
        # 仅撤掉原来的居中三格踏步，保留深间侧面的台明边条。
        middle=(cols[0]+cols[-1])//2
        b.fill(middle-1,69,z+2*direction,middle+1,69,z+2*direction,"air")
        for x in range(cols[0],cols[-1]+1):
            if x in cols:
                b.set(x,70,z,STONE)
                b.fill(x,71,z,x,72,z,"stripped_spruce_log")
                b.set(x,beam,z+direction,WOOD)
            elif abs(x-door)<=1:
                b.fill(x,70,z,x,72,z,"air")
                b.set(x,69,z+2*direction,
                      "stone_brick_stairs[facing="+("north" if low else "south")+"]")
            elif any(x==p+1 or x==p-1 for p in cols):
                b.fill(x,70,z,x,72,z,WOOD)
            else:
                b.set(x,70,z,STONE)
                b.fill(x,71,z,x,72,z,"white_stained_glass_pane")
            if not low:
                b.set(x,73,z,"stripped_spruce_log" if x in cols else WOOD)
            b.set(x,beam,z,"dark_oak_log[axis=x]")
    # 西梢尽头以砖山与深间相接，檐下收口。
    b.fill(675,69,2286,675,69,2290,STONE)
    b.fill(675,70,2286,675,72,2289,"white_terracotta")
    b.fill(675,73,2286,675,73,2290,"dark_oak_log[axis=z]")


def _shangao_service_return(b, row, edge):
    """样1203与故宫书00005462。由北数第六框内的短折和小方格，非档案所号。"""
    # 西侧房前的短线自北排下折。沿用原北檐柱 X678 收头，不封邻窗。
    # 方格只取单间，屋顶、朝向、踏步及院内过口按相邻值房推拟。
    row(680,2257,5,5,"e")
    edge(678,2248,678,2254)
    b.fill(678,70,2247,678,71,2247,"white_terracotta")
    b.set(678,72,2247,"deepslate_tile_slab")
    # 低门落在西房南柱与小屋后角间。门楣贴墙帽，不以门楼压两头的檐。
    for x in (671,672,676,677):
        b.set(x,69,2259,STONE)
        b.fill(x,70,2259,x,71,2259,
               "stripped_spruce_log" if x in (672,676) else "white_terracotta")
    b.fill(671,72,2259,677,72,2259,"dark_oak_log[axis=x]")
    b.fill(672,73,2259,676,73,2259,"deepslate_tile_slab")
    b.fill(673,68,2259,675,68,2259,EDGE)
    for z in (2258,2260):
        b.fill(673,68,z,675,68,z,PATH)
    # 第二框中排的五档线贯穿进深。后檐砌墙处依前柱与梁头显出内柱。
    # 不按每道线加隔墙，室内保留东西通行。
    for x in (677,681,685,689):
        b.set(x,70,2099,"andesite")
        b.fill(x,71,2099,x,73,2099,"stripped_spruce_log")


def _shangao_sixth_179(b):
    """南列长院北邻。样1203南排西端分浅深，故宫三园图西折以南仍有细界。"""
    post = "stripped_spruce_log"
    beam, tie = "dark_oak_log[axis=x]", "dark_oak_log[axis=z]"
    cap = "deepslate_tile_slab"
    # 从折角小屋西南柱下接。原路1488在两厢之间东西往返，墙口依夹路推定。
    b.fill(678,70,2260,678,71,2260,post)
    b.fill(678,69,2264,678,69,2275,STONE)
    b.fill(678,70,2264,678,71,2275,"white_terracotta")
    b.fill(678,70,2264,678,71,2264,post)
    b.fill(678,72,2260,678,72,2264,tie)
    b.fill(678,73,2260,678,73,2264,cap)
    b.fill(678,72,2265,678,72,2275,cap)
    b.fill(678,68,2261,678,68,2263,EDGE)
    # 西短间前檐较东三档后退一格，共山靠旧西端 X689。门向院内，平接原南墙。
    b.fill(685,69,2270,688,69,2275,"andesite")
    b.fill(686,69,2271,688,69,2274,STONE)
    b.fill(686,69,2272,688,69,2274,WOOD)
    b.fill(686,69,2269,688,69,2269,"stone_brick_stairs[facing=south]")
    for x in (685,689):
        if x==685:
            b.fill(x,70,2272,x,70,2274,STONE)
            b.fill(x,71,2272,x,72,2274,"white_terracotta")
            b.set(x,71,2272,PAPER)
            b.set(x,71,2273,post)
        for z in (2271,2275):
            if x==689 and z==2271:
                continue
            b.set(x,70,z,STONE)
            b.fill(x,71,z,x,72,z,post)
        b.fill(x,73,2271,x,73,2275,tie)
    b.fill(686,70,2275,688,70,2275,STONE)
    b.fill(686,71,2275,688,72,2275,"white_terracotta")
    for z in (2271,2275):
        b.fill(685,73,z,689,73,z,beam)
    # 山面与原山墙错一格，新脊止于山，不擦掉东三格的檐头。
    for z in range(2270,2277):
        j = abs(z-2273)
        if j==3:
            b.fill(685,74,z,688,74,z,cap)
        elif j==2:
            b.fill(685,74,z,688,74,z,TILE)
        else:
            b.fill(685,74,z,688,74,z,WOOD if j==1 else beam)
            b.fill(685,75,z,688,75,z,TILE if j==1 else "polished_deepslate")
            if not j:
                b.fill(685,76,z,688,76,z,"polished_deepslate_slab")
    # 外院低门保留三格平口，按西浅段作门内浅披，西壁接内隔，东边靠小间。
    for x in (678,681,685):
        if x!=685:
            b.set(x,69,2273,STONE)
            b.fill(x,70,2273,x,71,2273,post)
        b.fill(x,72,2273,x,72,2276,tie)
    for z in (2273,2276):
        b.fill(678,72,z,685,72,z,beam)
    b.fill(679,68,2273,681,68,2275,PATH)
    b.set(678,72,2272,tie)
    for z in range(2272,2278):
        eave = z in (2272,2277)
        b.fill(678,73,z,684,73,z,cap if eave else TILE)
        if z in (2274,2275):
            b.fill(678,74,z,684,74,z,cap)
    # 相接处把残留的门檐收至新屋西山，勿用旧檐压住短间后柱。
    b.fill(685,73,2277,686,73,2277,"air")
    b.fill(685,73,2276,688,73,2276,beam)
    b.fill(686,72,2276,688,72,2276,STONE)


def _shangao_join_backs_188(b):
    """长院北邻。样1203与书00005462校贴边四段，留北檐台明和两道内门。"""
    # 既有房架与院垣间只有一格台明，沿后檐并墙，不当夹巷。
    # 横梁对位立后柱，柱间抹面退到檐下，留砖槛。厚度与收檐为折格推拟。
    for x, z, dx, dz, length, nx, nz in (
        (665, 2249, 0, 1, 11,  1,  0),
        (665, 2264, 0, 1, 11,  1,  0),
        (703, 2252, 0, 1, 13, -1,  0),
        (689, 2275, 1, 0, 13,  0, -1),
    ):
        for k in range(length):
            if dx and k == 0:  # 南排西头与短间共山，原柱已收至院墙。
                continue
            i, j = x + k*dx, z + k*dz
            b.set(i, 70, j, STONE)
            b.fill(i, 71, j, i, 72, j, "white_terracotta")
            # 保留后檐梁头、挑木和两头的山柱，只补正中空档的压木。
            top = b.get(i, 73, j)
            if top in (None, "air"):
                b.set(i, 73, j, WOOD)
            if 0 < k < length-1:
                a, c = i+nx, j+nz
                if top == WOOD:
                    b.set(a, 70, c, "andesite")
                    b.set(a, 71, c, "stripped_spruce_log")
                    b.set(a, 72, c, WOOD)
                else:
                    b.fill(a, 71, c, a, 72, c, "air")
    # 西厢南山与折角间后侧的台明端头。退半级可从夹路上台，仍为墙脚而非穿堂。
    for x, z in ((671, 2260), (677, 2260), (677, 2254)):
        b.set(x, 69, z, "andesite_slab")
    # 北房两山旁台口原差整格。只在原坪补踏，不抬北墙外巷和西厢之间的豁口。
    b.set(667, 69, 2246, "stone_brick_stairs[facing=east]")
    b.set(702, 69, 2248, "stone_brick_stairs[facing=north]")


def _shangao_south(b):
    # 样1203南排，按样1704复核短房与长院。图上院框不等于档案所号。
    # 西侧留通道，北端沿用旧院。九框分开整地，不在长院外再围一重通墙。
    _range(b,(230,781),(230,793),fence=True)
    _range(b,(240,793),(242,793),fence=True)
    _walk(b,(246,794),(229,794))
    b.land(659,2023,706,2026)
    b.land(659,2025,662,2445)
    b.fill(660,68,2025,662,68,2445,PATH)

    def edge(x,z,X,Z):
        b.fill(x,69,z,X,69,Z,STONE)
        b.fill(x,70,z,X,71,Z,"white_terracotta")
        b.fill(x,72,z,X,72,Z,"deepslate_tile_slab")

    def entry(x,z):
        # 南墙的低门、铺面为连通处理。仅取各图空档，不给门加题名。
        b.fill(x-1,69,z,x+1,71,z,"air")
        for i in (-2,2):
            b.fill(x+i,70,z,x+i,72,z,"stripped_spruce_log")
        b.fill(x-2,72,z,x+2,72,z,"dark_oak_log[axis=x]")
        b.fill(x-3,73,z-1,x+3,73,z+1,"deepslate_tile_slab")
        b.fill(x-3,73,z,x+3,73,z,TILE)
        b.fill(x-1,68,z-3,x+1,68,z+4,PATH)
        b.fill(x-1,68,z,x+1,68,z,EDGE)

    def row(x,z,w,d,face):
        # 从院里上台明。靠墙排房背面收实，不借公用模板的贯通门打穿院界。
        side=face in "ew"
        dx,dz={"e":(1,0),"w":(-1,0),"n":(0,-1),"s":(0,1)}[face]
        n=5 if (x,z)==(683,2102) else 7 if w>=31 else 5 if w>=23 else 3 if w>=11 else 1
        house=B()
        hall(house,x,69,z,w,d,bays=n,roof="gable",style="service",
             facing=face,base=1,h=6 if d>=7 else 5,overhang=1,interior=False)
        r=d//2
        for (i,y,k),mat in house.blocks.items():
            across=(k-z) if side else (i-x)
            along=(i-x)*dx+(k-z)*dz
            if along < -r-1 or (along==r+2 and abs(across)>1):
                continue
            if along==-r and 70<=y<=72 and abs(across)<w//2:
                mat=STONE if y==70 else "white_terracotta"
            elif along==r and 70<=y<=72 and abs(across)>1 and mat=="air":
                mat="stripped_spruce_log" if abs(across)==2 else WOOD
            b.set(i,y,k,mat)
        # 使后檐板墙与梁枋相接，门口内保留平地，室内不推置物料。
        if d>=7:
            # 保留沿用的梁下照明，只为夜游辨阶。短屋不另点灯。
            for u in (2-w//2,w//2-2):
                _lamp(b,x+dz*u,70,z-dx*u,3)
            for t in range(1-w//2,w//2):
                b.set(x-dx*r+dz*t,73,z-dz*r+dx*t,WOOD)

    # 北界、南界、门心及各排的相对横距、相对南距、宽深和朝向。末两框东错三格。
    courts=(
        (2040,2074,20,(
            (20,15,17,7,"s"),(7,4,9,5,"s"),(36,7,9,5,"w"),
            (4,26,11,5,"e"),(33,30,11,5,"n"))),
        (2083,2114,22,(
            (10,4,13,5,"s"),(26,4,13,5,"s"),(4,13,9,5,"e"),
            (36,19,19,5,"w"),(19,19,21,7,"s"))),
        (2124,2150,20,(
            (21,5,17,7,"s"),(4,17,15,5,"e"),(36,18,11,5,"w"))),
        # 样1203对读样1704。横巷北侧两隅贴边，南侧前横房紧靠北排。
        (2159,2189,20,(
            (14,5,23,7,"s"),(3,22,15,5,"e"),(30,16,19,5,"s"),
            (35,27,9,5,"n"))),
        (2194,2232,20,(
            (16,4,29,7,"s"),(20,13,17,7,"s"),(4,24,27,7,"e"),
            (36,29,17,7,"w"))),
        (2238,2276,19,(
            (21,5,33,7,"s"),(4,16,11,5,"e"),(4,31,11,5,"e"),
            (36,20,13,5,"w"),(31,34,13,5,"n"))),
        # 从北数长院及其南邻。样1704西梢浅、次院南房西伸，样1203及宫图核排位。
        # 西梢附在北排，分檐不分院。院墙收至山面或屋背，保留中排、横巷及西道。
        (2285,2348,21,(
            (6,3,11,5,"s"),(23,4,23,7,"s"),(4,17,13,7,"e"),(37,17,13,5,"w"),
            (22,30,23,7,"s"),(9,60,17,5,"n"),(37,55,15,5,"w"))),
        (2358,2397,13,(
            (3,8,11,5,"e"),(4,27,19,7,"e"),(30,4,19,7,"s"),
            (28,35,23,7,"n"))),
        (2404,2441,12,(
            (8,4,13,5,"s"),(28,5,19,7,"s"),(4,16,11,5,"e"),
            (6,33,7,5,"n"),(30,32,17,7,"n"))),
    )
    for i,(north,south,gate_x,plan) in enumerate(courts):
        west=664 if i<7 else 667
        east=west+40
        b.land(west,north,east,south)
        for z in (north,south):
            edge(west,z,east,z)
        for x in (west,east):
            edge(x,north,x,south)
        # 第八框门取南房西山外的空段，门位推拟。外横巷仍接旧铺面。
        end=17 if i==7 else gate_x
        if i==8:
            edge(west+16,north,west+16,south)
            end=19
            entry(west+end,south)
        entry(west+gate_x,south)
        b.land(659,south+1,west+end+1,south+4)
        b.fill(661,68,south+2,west+end+1,68,south+4,PATH)
        for u,v,w,d,face in plan:
            row(west+u,north+v,w,d,face)
        if i==6:
            # 长院入门至中排的行走面。将未确知铺作的空地作土路，留出两翼。
            b.fill(684,68,2324,686,68,2344,"coarse_dirt")
            b.fill(685,68,2321,687,68,2324,"coarse_dirt")
        if i in (3,4,6,7):
            # 檐下贴边处以院墙收住台明，不让一格宽的台明边料替掉墙脚。
            # 墙接山、靠后檐两种收法同用砖脚抹面，高度与材料为拟。
            for u,v,w,d,face in plan:
                a,c=west+u,north+v
                p,q=(w//2,d//2) if face in "ns" else (d//2,w//2)
                top=74 if d==7 else 73
                for xx in (west,east):
                    if abs(xx-a)==p+1:
                        b.fill(xx,69,c-q-1,xx,69,c+q+1,STONE)
                        b.fill(xx,70,c-q,xx,top,c+q,"white_terracotta")
                        if i in (6,7) and face in "ns":
                            for t in range(c-q,c+q+1):
                                if b.get(xx,top+1,t) in (None,"air"):
                                    b.set(xx,top+1,t,"deepslate_tile_slab")
                for zz in (north,south):
                    if abs(zz-c)==q+1:
                        b.fill(a-p-1,69,zz,a+p+1,69,zz,STONE)
                        b.fill(a-p,70,zz,a+p,top,zz,"white_terracotta")
                        if i in (6,7) and face in "ew":
                            for t in range(a-p,a+p+1):
                                if b.get(t,top+1,zz) in (None,"air"):
                                    b.set(t,top+1,zz,"deepslate_tile_slab")
        if i==3:
            # 东西两端是院间留白，保留四格净口，东段只接土路至坡脚。
            b.fill(686,68,2191,705,68,2192,"coarse_dirt")
        if i==4:
            # 北排与前排的两道台明直接相接。取侧入绕行，不在后墙虚开穿门。
            b.fill(676,69,2203,692,69,2203,EDGE)
            for xx,face in ((675,"east"),(693,"west")):
                b.set(xx,69,2203,"stone_brick_stairs[facing="+face+"]")
            b.fill(683,68,2213,685,68,2231,PATH)

    _south_lodgings_143(b)
    _shangao_service_return(b,row,edge)
    _shangao_sixth_179(b)
    _shangao_join_backs_188(b)
    # 山脚东边另见一长框。样1704、1203均画三排横房，南排向东让出西头。
    # 以原东小屋中心作锚点。中排东侧留路，西门与铺面为通行推定。
    # G1434。样1203和故宫书00005462均见山脚先贴北房东山，再随折墙东退。
    # 北排留一格墙外余地，越南檐后收整地边。两端沿用原高，坡度仍由局部山势决定。
    # 此为院坪止界，不是铺路或新墙。中排东夹道及南排外狭口不扩不削。
    for lo,hi,east in ((1949,1950,826),(1951,1955,821),(1956,1958,822),
                       (1959,1961,823),(1962,1963,825),(1964,1999,826)):
        b.land(796,lo,east,hi)
    b.land(795,1963,797,2025)
    # 样1203北端东界贴北排山面，至中排以北才向东折出。
    # 取原西墙和南排作锚，北段收六格，东南通道及西门不移。
    edge(798,1949,820,1949)
    edge(820,1949,820,1966)
    edge(820,1966,826,1966)
    edge(826,1966,826,1999)
    edge(798,1999,826,1999)
    edge(798,1949,798,1999)
    b.fill(798,69,1962,798,71,1964,"air")
    for z in (1961,1965):
        b.fill(798,70,z,798,72,z,"stripped_spruce_log")
    b.fill(798,72,1961,798,72,1965,"dark_oak_log[axis=z]")
    b.fill(797,73,1960,799,73,1966,"deepslate_tile_slab")
    b.fill(798,73,1960,798,73,1966,TILE)
    b.fill(795,68,1963,797,68,2025,PATH)
    b.fill(795,68,1962,801,68,1964,PATH)
    b.fill(798,68,1962,798,68,1964,EDGE)
    b.fill(808,68,1960,810,68,1966,"coarse_dirt")
    b.fill(820,68,1972,825,68,1972,EDGE)
    row(809,1954,19,7,"s")
    row(809,1972,19,7,"n")
    row(802,1983,9,5,"e")
    row(816,1994,17,7,"n")


def _xianguan_ravine(b):
    """样016-1、1196、1203与卷首两图。十三所以东山坳及仙馆环河外岸。"""
    first_land=len(b.lands)
    post = "stripped_spruce_log"
    gray = "white_terracotta"
    slate = "deepslate_tile_slab"
    gravel = "gravel"
    # 场地按小院、屋脚、岸脚各自收坡。高处只托住院坪，不把整条山垅压至河边标高。
    def bench(x,z,X,Z,y,material="coarse_dirt"):
        b.land(x,z,X,Z,y)
        bottom=64 if x>980 else 66 if (x>824 and z>=2236) else 68
        if bottom<68:
            b.fill(x,bottom,z,X,67,Z,"tuff" if x>980 else "dirt")
        b.fill(x,68,z,X,y,Z,"dirt")
        b.fill(x,y,z,X,y,Z,material)
        b.fill(x,y+1,z,X,y+19,Z,"air")

    def walk(x,z,X,Z,h,mat=gravel):
        # h 为脚面高，半格在上行台面下一级。
        y=int(h)-1
        bench(x,z,X,Z,y,mat)
        if h%1:
            b.fill(x,y+1,z,X,y+1,Z,"andesite_slab")

    def line(x,z,X,Z,y):
        b.fill(x,y+1,z,X,y+1,Z,STONE)
        b.fill(x,y+2,z,X,y+3,Z,gray)
        b.fill(x,y+4,z,X,y+4,Z,slate)

    def wicket(x,z,y,side=False):
        dx,dz=(0,1) if side else (1,0)
        b.fill(x-dx,y+1,z-dz,x+dx,y+3,z+dz,"air")
        b.fill(x-dx,y,z-dz,x+dx,y,z+dz,EDGE)
        for j in (-2,2):
            b.fill(x+j*dx,y+1,z+j*dz,x+j*dx,y+3,z+j*dz,post)
        b.fill(x-2*dx,y+4,z-2*dz,x+2*dx,y+4,z+2*dz,"dark_oak_log[axis="+("z" if side else "x")+"]")
        q=2 if x==803 else 3
        b.fill(x-q*dx-dz,y+5,z-q*dz-dx,x+q*dx+dz,y+5,z+q*dz+dx,slate)
        b.fill(x-q*dx,y+5,z-q*dz,x+q*dx,y+5,z+q*dz,TILE)

    def wing(x,z,y,widths,depth,front,door,part=()):
        # 从西北角量柱距。薄台与院路齐平，实山背墙。小隔依图中另线，未定用途。
        cross=front in ("e","w")
        span=sum(widths)
        axis,along=("z","x") if cross else ("x","z")
        def pos(u,v):
            if front in ("n","w"):
                v=depth-v
            return (x+v,z+u) if cross else (x+u,z+v)
        def fill(u,h,v,U,H,V,t):
            a,c=pos(u,v)
            A,C=pos(U,V)
            b.fill(a,y+h,c,A,y+H,C,t)
        cols=[0]
        for n in widths:
            cols.append(cols[-1]+n)
        beam="dark_oak_log[axis="+axis+"]"
        tie="spruce_log[axis="+along+"]"
        fill(0,0,0,span,0,depth,STONE)
        fill(1,0,1,span-1,0,depth-1,WOOD)
        fill(1,1,1,span-1,5,depth-1,"air")
        for u in (0,span):
            fill(u,1,0,u,1,depth,STONE)
            fill(u,2,0,u,5,depth,gray)
        fill(1,1,0,span-1,1,0,STONE)
        fill(1,2,0,span-1,4,0,gray)
        for u in cols:
            for v in (0,depth):
                fill(u,1,v,u,4,v,post)
            fill(u,5,-1,u,5,depth+1,tie)
        for j,(a,c) in enumerate(zip(cols,cols[1:])):
            fill(a+1,1,depth,c-1,1,depth,BEAM)
            fill(a+1,2,depth,c-1,3,depth,PAPER)
            fill(a+1,4,depth,c-1,4,depth,post)
            if j==door:
                mid=(a+c)//2
                r=1 if c-a>=6 else 0
                for u in (mid-r-1,mid+r+1):
                    fill(u,1,depth,u,3,depth,post)
                fill(mid-r,0,depth,mid+r,0,depth,beam)
                fill(mid-r,1,depth,mid+r,3,depth,"air")
                fill(mid,4,depth//2,mid,4,depth//2,"lantern[hanging=true]")
                # 把挂灯枋两端接到这一间的两榀横梁，不留悬空枋头。
                fill(a+1,5,depth//2,c-1,5,depth//2,beam)
            elif c-a>=5:
                fill((a+c)//2,2,depth,(a+c)//2,3,depth,post)
        for u,v,U,V in part:
            fill(u,1,v,U,1,V,WOOD)
            fill(u,2,v,U,3,V,"spruce_fence")
            fill(u,4,v,U,4,V,beam if v==V else tie)
        for v in (0,depth):
            fill(0,5,v,span,5,v,beam)
        # 两坡硬山。灰瓦出檐、墀头和灯只是表现处理。
        for v in range(-1,depth+2):
            d=min(v,depth-v)
            t=6+(d+1)//2
            for u in (0,span):
                if d>=1:
                    fill(u,6,v,u,t-1,v,gray)
            if d>=1:
                fill(1,t-1,v,span-1,t-1,v,beam)
            fill(0,t,v,span,t,v,slate if d%2 else TILE)
        fill(0,7+depth//4,depth//2,span,7+depth//4,depth//2,"polished_deepslate_slab" if depth%4==0 else TILE)

    # 图块549，北横三间与东北短屋另列。正房、东西厢、南值房围院，南口偏东。
    bench(839,2136,861,2152,72)
    bench(859,2144,871,2154,72)
    bench(839,2153,861,2162,73)
    bench(831,2162,867,2183,73)
    bench(839,2182,865,2190,73)
    walk(848,2145,852,2151,73)
    walk(848,2152,852,2152,73.5)
    walk(849,2162,851,2184,74)
    walk(842,2171,859,2173,74)
    walk(851,2179,863,2181,74)
    walk(861,2182,863,2190,74)
    wing(841,2138,72,(6,6,6),6,"s",1)
    wing(860,2146,72,(4,5),6,"s",1,((2,1,2,4),))
    wing(841,2154,73,(6,6,6),8,"s",1,((6,1,6,5),(7,3,17,3),(12,1,12,3),(1,6,4,6)))
    wing(834,2164,73,(5,6,5),6,"e",1,((1,3,5,3),(5,1,5,4),(11,1,11,4)))
    wing(859,2166,73,(5,6),6,"w",1,((1,3,5,3),(5,1,5,4)))
    wing(841,2182,73,(6,6,6),6,"n",1)
    line(840,2162,840,2163,73)
    line(840,2181,840,2182,73)
    line(859,2163,859,2165,73)
    line(864,2178,864,2181,73)
    line(860,2182,864,2182,73)
    wicket(862,2182,73)
    # 山坳后排沿东西山面绕至南门，不把中心三间和南值房做成穿堂。
    walk(841,2148,847,2150,73)
    walk(839,2148,840,2150,73.5)
    walk(830,2148,838,2150,74)
    walk(830,2151,832,2161,74)
    walk(830,2162,832,2186,74)
    walk(833,2184,840,2186,74)
    walk(836,2187,838,2192,74)
    walk(839,2190,870,2192,74)
    # 样016-1中跨院北外三段横排。止于原四执事院北界，不重作已接入的南段与河房。
    bench(807,2295,826,2314,70)
    bench(806,2315,829,2321,69)
    bench(786,2321,828,2331,69)
    bench(786,2332,829,2336,68)
    walk(816,2313,818,2314,71)
    walk(816,2315,818,2315,70.5)
    walk(816,2316,818,2321,70)
    walk(825,2319,828,2321,70)
    walk(789,2332,824,2332,69.5)
    walk(789,2333,825,2335,69)
    # 北二间、正三间，短墙在西头相连。后列二间的朝向为推定。
    wing(809,2297,70,(5,5),4,"s",1)
    line(809,2302,809,2306,70)
    wing(809,2307,70,(5,5,5),6,"s",1,((10,1,10,3),(11,3,14,3)))
    line(807,2313,808,2313,70)
    line(807,2314,807,2322,69)
    bench(827,2313,827,2313,70)
    bench(829,2322,829,2323,69)
    line(825,2313,827,2313,70)
    b.fill(827,68,2314,827,69,2314,STONE)
    line(827,2314,827,2316,69)
    line(828,2316,828,2318,69)
    line(829,2318,829,2323,69)
    line(827,2323,828,2323,69)
    for a,cols,k in ((788,(5,5,5),1),(804,(5,5),1),(816,(5,5),0)):
        wing(a,2323,69,cols,6,"s",k,((1,2,4,2),) if a!=804 else ())
    # 东段两房之间一细隙。沿原两山夹出一人巷，只在北端架一根过梁。
    walk(815,2322,815,2331,70,PATH)
    b.set(815,73,2323,"dark_oak_log[axis=x]")
    b.set(815,74,2323,slate)
    line(788,2330,788,2336,68)
    line(785,2336,788,2336,68)
    line(785,2337,785,2337,68)
    line(826,2330,826,2336,68)
    line(827,2336,831,2336,68)
    line(831,2337,831,2340,68)
    # 后二间向东绕正房山面。西侧图线不断开。
    walk(816,2303,827,2304,71)
    walk(828,2303,828,2304,70.5)
    walk(829,2303,832,2304,70)
    # 西端横房前的短隔，接至南侧房山以北，低门按墨线口推拟。
    line(803,2330,803,2336,68)
    wicket(803,2334,68,True)
    b.set(803,69,2332,STONE)

    # 北岸长堤三院。首院北五东二，中院三间的东山延墙向南。第三院西侧入。
    bench(1030,2230,1059,2243,70)
    bench(1064,2241,1091,2256,71)
    for a,c,u,v,h in ((1031,2230,1058,2243,70),(1065,2241,1090,2256,71)):
        line(a,c,u,c,h)
        line(a,c,a,v,h)
        line(a,v,u,v,h)
        line(u,c,u,v,h)
        walk((a+u)//2-1,v-4,(a+u)//2+1,v-1,h+1)
    # 西院，样016-1墨线。南垣小口与北房明间相对，不把道光朱改的隔扇定作晚存。
    b.fill(1043,70,2239,1045,70,2242,"coarse_dirt")
    b.fill(1040,70,2237,1042,70,2242,gravel)
    b.fill(1041,71,2243,1042,73,2243,"air")
    b.fill(1041,70,2243,1042,70,2243,EDGE)
    for x in (1040,1043):
        b.fill(x,71,2243,x,73,2243,post)
    b.fill(1040,74,2243,1043,74,2243,"dark_oak_log[axis=x]")
    b.fill(1039,75,2242,1044,75,2244,slate)
    b.fill(1039,75,2243,1044,75,2243,TILE)
    wing(1031,2232,70,(4,4,4,4,4),4,"s",2)
    b.fill(1040,70,2236,1042,70,2236,"dark_oak_log[axis=x]")
    b.fill(1040,71,2236,1042,73,2236,"air")
    # 样1203和故宫三园河道图，两间短房南山收至南墙，背墙贴东界。门随旧样取西面南间。
    wing(1054,2235,70,(4,4),4,"w",1)
    # 只在西北转角按旧样坡石的走向收台脚，不越南侧旧径。
    for x,z,h in ((1030,2230,71),(1030,2231,72),(1030,2232,71),
                  (1029,2230,69),(1029,2231,71),(1029,2232,70),(1029,2233,69),
                  (1028,2231,69),(1028,2232,70),(1027,2232,69),(1027,2233,70),
                  (1026,2233,69),(1025,2233,69)):
        b.fill(x,71 if x==1030 else 69,z,x,h,z,"andesite" if (x+z)%3 else "tuff")
    wing(1069,2243,71,(5,5,4),4,"s",1,((2,1,2,2),(11,2,13,2)))
    line(1083,2248,1083,2255,71)
    wicket(1083,2252,71,True)
    wing(1086,2244,71,(5,5),4,"w",1)
    # 缝外另院向东南退。背山而建的转角翼房分成上下两段，不把山线画成重墙。
    bench(1099,2248,1137,2265,72)
    bench(1116,2266,1137,2276,72)
    line(1100,2249,1136,2249,72)
    line(1100,2250,1100,2264,72)
    line(1100,2264,1116,2264,72)
    line(1116,2265,1116,2268,72)
    line(1117,2268,1120,2268,72)
    line(1120,2269,1120,2271,72)
    line(1121,2271,1124,2271,72)
    line(1124,2272,1124,2275,72)
    line(1125,2275,1136,2275,72)
    line(1136,2250,1136,2274,72)
    wing(1100,2251,72,(5,5,5,5,5),6,"s",2,((1,2,4,2),(21,2,24,2)))
    wing(1129,2251,72,(4,4,4),6,"w",0,((4,2,4,4),(8,2,8,4)))
    wing(1129,2265,72,(4,4),6,"w",1)
    walk(1101,2260,1128,2262,73)
    walk(1126,2263,1128,2271,73)
    walk(1095,2259,1098,2262,73)
    walk(1094,2259,1094,2262,72.5)
    walk(1078,2259,1093,2262,72)
    walk(1092,2244,1093,2258,72)
    for z in range(2236,2244):
        walk(1092,z,1093,z,69+min(6,z-2236)*.5)

    # 河汊口在试装中退到了岛尖以东。按样1196、1203及卷首图恢复堤头，北、南两河分流。
    # 不横截任一水路。框内插值只定沿岛长堤的西端，边缘逐级落入泥岸。
    def track(keys):
        for (x,z),(u,v) in zip(keys,keys[1:]):
            for a in range(x,u):
                yield a,round(z+(v-z)*(a-x)/(u-x))
        yield keys[-1]

    def toe(x,z,h,skin):
        b.land(x,z,x,z,h)
        b.fill(x,61,z,x,64,z,"clay" if (x-2*z)%5 else "tuff")
        b.fill(x,65,z,x,h,z,"dirt")
        b.set(x,h,z,skin)

    bank=list(track([(931,2180),(940,2182),(953,2194),(965,2201),(977,2209),(990,2216),(1002,2224)]))
    for x,c in bank:
        r=min(x-926,6+(x-931)//21)
        if x>=985:
            r=max(2,r-(x-982)//2)
        for j in range(-r,r+1):
            edge=min(x-930,r-abs(j)+1)
            h=65+min(edge,3)
            if edge>=5 and 946<=x<=974 and j<=-2:
                h+=1
            skin=("gravel","tuff","andesite","clay")[(x+j)%4] if edge<=2 else "grass_block"
            toe(x,c+j,h,skin)
        if 939<=x<=980:
            b.water(x,c+r+1,x,c+r+3)
            b.water(x,c-r-3,x,c-r-1)
    # 自北岸东端沿原坡降到河口，外缘留出连续绕行带。
    # 北堤西端入山径时由低埂接上土台，半级收头只铺在干岸上。
    b.fill(1096,68,2235,1096,68,2236,'andesite_slab')
    walk(1080,2236,1094,2236,69)
    walk(1079,2236,1079,2237,69.5)
    walk(1072,2236,1078,2238,70)
    walk(1071,2236,1071,2238,70.5)
    walk(1060,2236,1070,2238,71)
    walk(1060,2239,1062,2258,71)
    walk(1063,2257,1064,2259,71.5)
    walk(1065,2257,1079,2259,72)
    walk(1099,2260,1099,2262,73)
    walk(1043,2244,1059,2246,71)
    # 堤南临水小径循小院西墙上折。不上房顶，不借后墙开口。
    walk(1027,2234,1029,2241,71)
    walk(1027,2242,1029,2244,71)
    walk(1030,2244,1031,2244,71)
    walk(1032,2244,1042,2246,71)
    # 堤南边缘补斜脚和水边碎石，南厢外绕一侧留三格步道。
    for a,u,c in ((1032,1042,2246),(1060,1062,2258),(1063,1079,2259)):
        for i in range(a,u+1):
            r=(i*17+3)%5
            last=1 if (i>=1070 or 1040<=i<=1042) else 2
            for j in range(1,last+1):
                h=(71 if i>1064 else 70)-j*2+(1 if r<=1 else 0)
                toe(i,c+j,h,("tuff","cobblestone","andesite","mossy_cobblestone","gravel")[r])
                b.fill(i,h+1,c+j,i,76,c+j,"air")
            if i<1038 or 1060<=i<=1067:
                b.water(i,c+last+1,i,c+last+3)
    walk(1016,2234,1026,2236,71)
    walk(1014,2234,1015,2236,70.5)
    walk(1010,2227,1013,2236,70)
    walk(1004,2227,1009,2229,70)
    walk(1003,2227,1003,2229,69.5)
    for x,c in track([(935,2180),(941,2183),(953,2194),(965,2201),(977,2209),(990,2216),(1002,2227)]):
        walk(x,c-1,x,c+1,69,gravel if x%7 else "andesite")

    # 图118桥头东南沿堤的墨笔碎石，不将朱笔拟改符号解释成既有楼门。
    for x,z,h in ((941,2186,2),(942,2187,1),(944,2189,2),(945,2190,2),(946,2191,1),
                  (949,2194,1),(951,2196,1),(952,2197,2),(954,2198,1)):
        b.fill(x,66,z,x,67+h,z,"tuff" if x%3 else "cobblestone")
        b.set(x,68+h,z,"andesite_slab")

    # 东西向桥的两端外撇。石脚带几段木梁，盘样的横线不可直接读成拱券。
    def crossing(a,c,length,skew):
        start={848:2285,908:2179,909:2179,910:2177}
        for j in range(length+1):
            x=a+j
            z=c+round(skew*j/length)
            if j in (0,length):
                b.fill(x,61,z-3,x,68,z+3,STONE)
                b.fill(x,68,z-3,x,68,z+3,PATH)
            else:
                # 仅指定原水面，靠岸角保留原有坡脚。
                b.water(x,start.get(x,z-4),x,z+4)
                b.fill(x,68,z-3,x,68,z+3,WOOD)
                for d in (-2,0,2):
                    b.set(x,67,z+d,"dark_oak_log[axis=x]")
            if j in (length//3,length-length//3):
                for d in (-2,2):
                    b.fill(x,61,z+d,x,66,z+d,"dark_oak_log")
                b.fill(x,67,z-3,x,67,z+3,"spruce_log[axis=z]")
            for d in (-1,1):
                if j and z!=last:
                    b.fill(x,68,last+3*d,x,68,z+3*d,BEAM)
                    b.fill(x,69,last+3*d,x,69,z+3*d,"dark_oak_fence")
                b.set(x,69,z+3*d,"dark_oak_fence")
                if j in (0,length//3,length-length//3,length):
                    b.set(x,69,z+d*3,post)
                    b.set(x,70,z+d*3,"dark_oak_slab")
            last=z
        for x,z,d in ((a,c,-1),(a+length,c+skew,1)):
            for j in range(1,8 if not skew else 5):
                r=3 if skew else 3+j//3
                i=x+j*d
                for n in range(-r,r+1):
                    toe(i,z+n,68,PATH if abs(n)<r else EDGE)
                    b.fill(i,69,z+n,i,88,z+n,"air")
                if not skew:
                    for sign in (-1,1):
                        b.set(i,69,z+r*sign,"stone_brick_slab")
    crossing(907,2180,24,0)
    crossing(847,2287,25,4)
    # 桥西沿地形接山下小径。北桥西有坡，岛西桥东贴低岸，石面形状酌定。
    for a,c,h in ((867,870,74),(871,871,73.5),(872,878,73),(879,879,72.5),
                  (880,890,72),(891,891,71.5),(892,894,71),(895,895,70.5),
                  (896,897,70),(898,898,69.5),(899,899,69)):
        walk(a,2179,c,2181,h)
    walk(867,2182,869,2189,74)
    # 保留旧561终点与693脚石。岛内短径在凭流西面接上旧路，山嘴作断续露石。
    walk(877,2289,879,2292,69)
    for x,z,y,h in ((881,2285,68,1),(882,2284,68,2),(883,2283,68,1),
                    (886,2282,68,2),(886,2281,68,1),(894,2277,68,2),(895,2276,68,1)):
        b.fill(x,y,z,x,y+h,z,"tuff")
        b.set(x,y+h+1,z,"andesite_slab")
    # 南门经坳口。向东南收坡，沿坡脚下至西岸桥台。两处山脊不贯穿开沟。
    for a,c,h in ((2193,2204,74),(2205,2205,73.5),(2206,2217,73),
                  (2218,2218,72.5),(2219,2236,72),(2237,2237,71.5),(2238,2240,71)):
        walk(852,a,854,c,h)
    walk(846,2238,851,2240,71)
    for a,c,h in ((2241,2257,71),(2258,2258,70.5),(2259,2262,70)):
        walk(845,a,847,c,h)
    walk(841,2260,844,2262,70)
    walk(840,2263,842,2285,70)
    walk(840,2286,840,2288,70)
    walk(841,2286,841,2288,69.5)
    walk(842,2286,842,2288,69)
    walk(833,2286,839,2288,70)
    walk(833,2289,835,2321,70)
    walk(833,2322,835,2322,69.5)
    walk(833,2323,835,2338,69)
    walk(830,2319,832,2321,70)
    # 样1196、卷首图中的山脚留白沿河而行，接已成的茹古涵今西桥。
    # 不改桥面与旧石路，卵石只落在缓段，折向和半踏按试装坡度。
    walk(853,2110,855,2115,69,"coarse_dirt")
    walk(856,2114,874,2115,69,"coarse_dirt")
    walk(873,2116,876,2116,69.5)
    walk(873,2117,876,2119,70,"coarse_dirt")
    for j,i in track([(2120,875),(2135,882),(2150,889),(2162,899),(2171,899),(2176,897),(2178,897)]):
        h=70+sum(0.5 for s in (2142,2143,2150,2151,2164,2165) if j>=s)
        h-=sum(0.5 for s in (2173,2174,2175,2176,2177,2178) if j>=s)
        walk(i-1,j,i+1,j,h,"coarse_dirt" if j%5 else gravel)
    wicket(829,2320,69,True)
    wicket(1077,2256,71)
    wicket(1100,2261,72,True)

    # 重算地形时新建筑旁会自动回落到68。只给山坳、坡路和东端院外留一至四格土肩。
    # 边界外不延伸到水面、既有路或其他分区。局部压脚随相邻台面逐级降低。
    levels={(i,j):h for x,z,X,Z,h in b.lands[first_land:]
            for i in range(x,X+1) for j in range(z,Z+1)}
    flank={}
    for (x,z),h in levels.items():
        if h<=69 or not (x<898 and 2118<=z<=2327 or x>=1080 and z>=2245):
            continue
        for i in range(69-h,h-68):
            for j in range(69-h,h-68):
                p=x+i,z+j
                y=h-round((i*i+j*j)**.5)
                if y>68 and p not in levels and p!=(827,2314):
                    flank[p]=max(y,flank.get(p,68))
    for (x,z),h in flank.items():
        b.land(x,z,x,z,h)
        b.fill(x,68,z,x,h-1,z,"dirt")
        b.set(x,h,z,"grass_block")
        b.fill(x,h+1,z,x,h+12,z,"air")


def _tall(b):
    # 山高水长，重楼西向，平川留空。两端短接，东侧分院。
    _land(b,(215,717),(230,767))
    # 外侧石径在两端横路收住，院内另按门位铺路，不穿入配殿台基。
    _walk(b,(226,721),(226,736.5))
    _walk(b,(226,759.5),(226,764),(232,772),(232,794))
    _walk(b,(204,748),(224,748))
    x,z = P(219,748)
    # 样018-4-1，卷2第29页。图面折算月台宽43.52格，深28.8格。
    # 仍用外沿45×30，沿石居中线计宽44、深29。两侧万寿灯只存座，不设节令灯杆。
    _land(b,(209.25,742.5),(217,753.5))
    b.fill(x-38,68,z-22,x-9,68,z+22,EDGE)
    b.fill(x-37,68,z-21,x-9,68,z+21,PATH)
    # 两边石沿在楼前收口，明、次三路仍落在原台上。
    for s in (-1,1):
        b.fill(x-10,68,z+s*11,x-10,68,z+s*21,EDGE)
        _shangao_lightbase(b,x-23,z+26*s)
    cols=(-32,-29,-23,-16,-10,-3,3,10,16,23,29,32)
    _shangao_shell(b,x,z,cols)
    _shangao_kan(b,x,z,cols)
    # 楼下北第三次间西窗前床、北梢间宽床、南梢间顺山床。
    # 楼上北第一次间及南侧各间临西窗放床。尺寸、床足和坐垫推定。
    def bed(f,a,j,w=2):
        b.fill(x+a,f,z+j-2,x+a+w-1,f,z+j+2,WOOD)
        b.fill(x+a,f+1,z+j-1,x+a+w-1,f+1,z+j+1,
               "yellow_carpet" if f==78 else "green_carpet")
        for k in (-2,2):
            b.set(x+a,f+1,z+j+k,"dark_oak_slab")
            b.set(x+a+w-1,f,z+j+k,BEAM)
        b.fill(x+a+w,f,z+j-1,x+a+w,f,z+j+1,"spruce_slab")
    bed(71,-2,-20)
    bed(71,-2,-26,3)
    b.fill(x-1,71,z+27,x+4,71,z+28,WOOD)
    b.fill(x,72,z+27,x+3,72,z+28,"green_carpet")
    for a in (-1,4):
        b.set(x+a,72,z+28,"dark_oak_slab")
    for j in (-6,6,13,20,26):
        bed(78,-4,j)
    # 楼下两侧第二次间的槅扇、南第三次间南缝落地罩、北第三次间北缝门口方窗。
    # 北接后梯的门口与后廊进出错开一格。明间北缝楼上另设落地罩。
    def divide(f,j,kind):
        a=-2 if f==71 else -4
        top=76 if f==71 else 82
        c=1 if f==71 else 0
        for i in range(a,5):
            u=x+i
            if abs(i-c)<2:
                b.set(u,top,z+j,"dark_oak_log[axis=x]")
                b.set(u,top-1,z+j,"mangrove_fence" if kind=="罩" else BEAM)
                if kind=="罩" and i!=c:
                    side="west" if i<c else "east"
                    b.set(u,top-2,z+j,"spruce_stairs[facing="+side+",half=top]")
            elif abs(i-c)==2:
                b.fill(u,f,z+j,u,top,z+j,"stripped_dark_oak_log")
            elif kind=="板":
                b.fill(u,f,z+j,u,top,z+j,
                       "stripped_spruce_log" if i%3 else BEAM)
            else:
                b.fill(u,f,z+j,u,f+1,z+j,BEAM)
                light=PAPER if kind=="窗" or i%2 else "dark_oak_fence"
                b.fill(u,f+2,z+j,u,top-2,z+j,light)
                b.set(u,top-1,z+j,"mangrove_fence" if kind=="罩" else BEAM)
                b.set(u,top,z+j,"dark_oak_log[axis=x]")
    for j in (-16,-10,10,16):
        divide(71,j,"槅")
    divide(71,23,"罩")
    divide(71,-23,"窗")
    divide(78,-3,"罩")
    divide(78,16,"板")
    b.fill(x+6,81,z+16,x+7,81,z+16,BEAM)
    _shangao_seat(b,x,z)
    _shangao_stairs(b,x,z)
    _shangao_windows(b,x,z,cols)
    _shangao_courts(b,x,z)
    _shangao_north(b,x-8,z-102)
    # 018-7，斜向马道西侧为三靶。靶间距依 013-13 折合约 116 格。
    # 013-13 的旧线。南口至头靶折144.32格，第三靶北面依实测河岸止步。
    # 两端设散土路肩，禁入北侧旧河，纵坡不到一格的部分并入既有地面。
    for k in range(-178,256):
        xx,zz=x-80+round(k*24/114),z-46+k
        if abs(k)>140:
            b.land(xx-2,zz,xx+2,zz)
        if k>241:continue
        b.fill(xx-2,68,zz,xx+2,68,zz,"dirt_path")
        if k<-140 or k>140:
            # 外侧与草地咬合，不在穿过开阔校场的中段加路缘。
            for i in (-3,3):
                if (k*7+23*i)%13<7:b.set(xx+i,68,zz,"coarse_dirt")
    # 月台西路与斜马道间，三行各余七、六、六格草土。用同高土面接至路肩，
    # 不向跑道铺石，不改马道与靶区的高度。土面衔接为游览推拟。
    for j in (-1,0,1):
        u=x-80+round((46+j)*24/114)
        b.fill(u+3,68,z+j,x-62,68,z+j,"coarse_dirt")
    # 样018-7南口两股边线外撇，收口斜交马道。按图形折取两边长短，
    # 以原道路南端为口沿中点，保留南口至头靶总长。只动土面，不铺石缘。
    for i in range(1,18):
        lo=x-31-round(4*i/17)
        hi=x-27+round(9*i/11) if i<=11 else x-18-round(17*(i-11)/6)
        b.fill(lo,68,z+195+i,hi,68,z+195+i,"dirt_path")
        if i>=13:
            b.set(hi+1,68,z+195+i,"coarse_dirt")
    for i in (-1,0,1):
        xx,zz=x-87+24*i,z-46+114*i
        b.fill(xx,67,zz-1,xx,70,zz+1,BEAM)
        b.fill(xx,71,zz-1,xx,73,zz+1,"white_wool")
        b.set(xx,72,zz,"target")
        b.fill(xx+1,68,zz-1,xx+1,68,zz+1,PATH)
    # 总图山高水长以南的院排，按图留出各院不同的进深。
    _land(b,(241,772),(263,793))
    _range(b,(242,772),(242,793),(262,793),(262,772),(242,772),fence=True)
    _range(b,(251,772),(251,794))
    for u,v,w in [(247,773,29),(247,782,27),(247,792,27),(257,777,25),(257,792,27)]:
        _hall(b,u,v,w,9,5,"service",o=1)
    _shangao_south(b)
    _xianguan_ravine(b)
    _shangao_outposts(b)
    _view(b,"山高水长",212,748)


def _three_span_west_bend(b):
    # 样011-3桥口西岸北折，借干岸两处半高石衔接低滩与桥外坡肩。
    # 石面高低随模型，并非图中标有台阶。既有水口、桩排、木栏和引坡不动。
    b.land(1110,2166,1111,2168,66)
    b.land(1110,2169,1112,2170,66)
    b.land(1111,2171,1113,2172,66)
    b.land(1109,2166,1109,2170,67)
    b.land(1110,2171,1110,2172,67)
    b.land(1111,2173,1113,2173,67)
    b.land(1110,2174,1112,2175,67)
    b.land(1110,2176,1111,2176,67)
    b.set(1111,67,2172,"mossy_cobblestone_slab")
    b.set(1110,67,2172,"stone")
    b.set(1109,68,2172,"andesite_slab")
    b.set(1108,68,2172,"andesite")
    # 岸路止于端柱前，木桥面不嵌入甬路的收尾六格。
    b.fill(1096,68,2183,1097,68,2185,WOOD)


def _south_bridge(b):
    """前湖西南口南大桥。保留一孔青石座和两端石阶，只改桥心平段。"""
    north,south=(357,840),(358,849)
    _bridge(b,north,south,island="south")
    # 样010-3、011-3两簇横线之间约占全长三分之一。资料588第118页注5记石基木板。
    # 沿原水口斜轴落板，外缘用深木表示地伏。木料、厚度及两端搭接一格均推拟。
    x,z=P(*north)
    X,Z=P(*south)
    mid=(z+Z)//2
    for v in range(mid-6,mid+7):
        u=x+round((v-z)*(X-x)/(Z-z))
        # 青石承口止于板端，不在整孔下连砌石层。板身与承木合为一层。
        b.fill(u-4,70,v,u+4,70,v,PATH if abs(v-mid)==6 else "air")
        b.fill(u-3,71,v,u+3,71,v,WOOD)
        for a in (u-4,u+4):
            b.set(a,71,v,"stripped_dark_oak_log[axis=z]")


def _crossings(b):
    # 前湖南大桥与如意桥。桥址由样 011-3 和实测研究互校。
    _land(b,(354,837),(359,841))
    _land(b,(418,835),(426,838))
    _land(b,(355,847),(361,850))
    _land(b,(419,846),(425,848))
    _south_bridge(b)
    # 图39、样010-3、011-3。宫门在西，桥对临水三间的西首以西，非轴上正出。
    # 回通旧桥占用的两岸之间，仍取原水路中线 Z2216，桥洞上游下游连续。
    b.water(1428,2201,1436,2231)
    # 西看桥的干岸已有一层天然高差。两块低石衔接步道，非另据桥址或水阶。
    b.land(1416,2202,1420,2203,67)
    b.fill(1420,67,2202,1421,67,2202,"andesite")
    b.fill(1420,68,2202,1421,68,2202,"andesite_slab")
    _bridge(b,(429.25,837),(429.25,847),island="ruyi")
    # 北岸登桥前接回宫门前的平地。此段只顺岸接坡，不延长石桥座。
    b.fill(1458,66,2188,1464,67,2195,STONE)
    b.fill(1458,68,2188,1464,68,2195,EDGE)
    for u in (1458,1464):
        b.fill(u,68,2188,u,68,2195,"polished_andesite")
    _bridge(b,(338,834),(350,833),island="three")
    _walk(b,(335,833),(338,834))
    _three_span_west_bend(b)
    _bridge(b,(337,798),(348,804),island="three_zong")
    # 西北斜桥的木面有两级高差，东岸下一级沿用原石阶。只换三处高端的铺板。
    for x,z,h,d in ((1096,2042,69,"east"),(1100,2044,70,"east"),(1128,2060,70,"west")):
        b.fill(x,h,z-1,x,h,z+1,"spruce_stairs[facing="+d+"]")
    _walk(b,(329,800),(337,798))
    _walk(b,(348,804),(350,803))
    _bridge(b,(435,798),(450,793),island="three")
    _walk(b,(432,798),(435,798))
    _walk(b,(450,793),(455,797))
    _bridge(b,(475,838),(475,850),treads=True)
    _land(b,(474.25,850),(475.75,851.5))
    _walk(b,(475,850),(475,851.5))
    _walk(b,(475,838),(472,835),(471,833))
    # 后湖环线。东北跨带水、东岸与南岸之间有小洲。
    _walk(b,(457,795),(456,790))
    _bridge(b,(456,790),(456,773),treads=True)
    _walk(b,(456,773),(451,770),(451,753),(455,748),(455,744))
    _walk(b,(488,768),(492,760),(492,741),(488,737))
    _bridge(b,(461,697),(460,712.75),rise=3)
    _mercy_bridges(b)
    _walk(b,(432,687),(438,682),(448,678),(450,678))
    _bridge(b,(337,703),(354,701),rise=3,treads=True,bends=True)
    _walk(b,(354,701),(360,698),(363,694),(370,694))
    _walk(b,(335,703),(337,703))
    _bridge(b,(315,725),(312,746),stone=True,rise=3,treads=True,bends=True)
    _rugu_bridge(b,(302,779),(302,795),3)
    b.fill(931,68,1963,948,68,1965,PATH)
    b.fill(946,68,1961,954,68,1963,PATH)
    _fish_approach(b)
    _rugu_bridge(b,(278,815),(294,815),2)
    _walk(b,(247,793),(264,797),(277,815))
    # 道光西桥以山路接岸，路只铺到两端。桥身以下保留原木桩、横枋和水隙。
    b.fill(854,68,2107,855,68,2109,PATH)
    b.fill(921,68,2107,923,68,2109,PATH)
    # 西来的石路对准井院桥中线，旧斜头压过桥脚木板。坡外随土岸收草，不向水里垫台。
    _walk(b,(273.5,764),(265,764),(258,769),(250,772))
    for a,c,A in ((809,1906,839),(820,1907,849),(831,1908,849),(842,1909,849)):
        b.fill(a,68,c,A,68,c,"grass_block")
    _walk(b,(258,769),(248,763),(231,763),(227,756))


def build(b: B, *, early_bridges=False):
    """默认以焚毁前形制为准。early_bridges 仅用于上下天光的分期对读。"""
    _crossings(b)
    _peonies(b)
    _west_palace(b)
    _central(b)
    _east_palace(b)
    _painting(b)
    _academy(b)
    _mercy(b)
    _heaven(b,early_bridges)
    _fish(b)
    _rugu(b)
    _tall(b)
    _spring(b)
    _wan(b)
    if not early_bridges:
        _shore_groups_122(b)
