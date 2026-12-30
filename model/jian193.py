"""鉴园东廊和溪尾。studyP 实格末段，不介入地形外扩。
图206及准底确定临水的方格、折角与陆隔。端瓦、沿石和逐格岸坡推拟。
"""
AIR='air'
S='stone'
T='dirt'
G='grass_block[snowy=false]'
A='andesite'
P='polished_andesite'
B='stone_bricks'
R='gravel'
W='water[level=0]'
E='deepslate_tile_slab[type=bottom,waterlogged=false]'
V='deepslate_tiles'
Z='dark_oak_log[axis=z]'


def creek():
    # 以小间和廊角为纵尺，图上溪尾到廊心约十四格，另按门和七间南山复算。
    # 取偏南端 Z1787。东让 X5042 岸和 5043..47 路，西让小间原台、旧石和南阶。
    for z in range(1769,1796):
        if z <=1786:
            lo,hi=5032,5040
        else:
            lo,hi=((5033,5041),(5033,5041),(5034,5040),(5035,5039),(5036,5040),
                   (5037,5039),(5037,5039),(5038,5038),(5039,5039))[z-1787]
        # 随溪向东南，先缓展，末三行回收。东侧原石岸仅退一列，底仍为土。
        left=5033 if z<1772 else 5034 if z<1779 else 5035 if z<1782 else 5036 if z<1785 else 5037 if z<1787 else 5038
        right=5041 if 1770<=z<=1785 else 5040
        if z<=1787 and right>hi:
            for y in range(64,69):
                yield 5041,y,z,(S if y<68 else A if z==1783 else G), W if y<66 else AIR
        for x in range(lo,hi+1):
            if z<=1787 and left<=x<=right:
                continue
            # 退水不封地下空腔。旧槽中线比岸深一格。
            if (x==5035 and 1772<=z<=1784) or (x==5036 and 1769<=z<=1787) or (x==5037 and z<=1788):
                yield x,63,z,W,R
            salt=(x*3+z*5+x*z)%7
            rim=(z<=1787 and (x==left-1 or x==right+1)) or (z==1788 and 5038<=x<=5040)
            near=(z<=1787 and x==left-2) or (z==1788 and 5037<=x<=5041) or (z==1789 and 5038<=x<=5040)
            top=66 if rim else 67 if near else 68
            for y in range(64,top+1):
                if y==top:
                    mat=(A,S,R,A,R,S,A)[salt] if rim else (G,G,R,G,A,G,G)[salt]
                else:
                    mat=(S if rim or (near and y<66 and salt<4) else T)
                yield x,y,z,W if y<66 else AIR,mat


def room():
    # 临水两柱及坐槛脚下，原为断续草面与铺路石。退入原台边内一层，不塞槛上。
    for z in range(1769,1776):
        yield 5030,68,z,G if z<1771 else P,B if z in (1769,1775) else A
    for x in range(5027,5030):
        yield x,68,1769,G,A
    for z in (1775,1776):
        for x in (5027,5029):
            yield x,68,z,G if x==5027 else P,B
    # 东端随原坡面收半瓦，悬出一格仍在旱地上。
    for z in range(1769,1776):
        h=abs(z-1772)
        yield 5031,75,z,AIR,E if h>=2 else V
        if h<=1:
            yield 5031,76,z,AIR,E if h else V


def bend():
    # 两道直廊相交。原后一层檐口以底半瓦覆盖承脊满瓦，复原相交处实接。
    for z,xs in ((1796,(5024,5025)),(1800,(5024,5025)),(1801,(5023,5024,5025)),
                 (1798,(5042,)),(1803,(5042,)),(1804,(5042,))):
        for x in xs:
            yield x,75,z,E,V
    # 角柱头原断一瓦。沿现有北檐、东檐各接一格，留去角。
    yield 5045,75,1797,AIR,V
    yield 5045,75,1796,AIR,E
    yield 5046,75,1797,AIR,E
    # 南转至横屋。缺一格的边梁、瓦和脊下搭接，台侧只补夹在两柱之间的凹口。
    yield 5045,69,1805,AIR,P
    yield 5045,74,1805,AIR,Z
    yield 5045,75,1805,AIR,V
    yield 5045,76,1805,AIR,V


def apply(grid,low,ox=0,oz=0):
    from blockstates import sid
    cells={}
    for group in (creek,room,bend):
        for x,y,z,old,new in group():
            k=z-oz,y-low,x-ox
            if not all(0<=j<n for j,n in zip(k,grid.shape)):
                raise IndexError(('jian193',x,y,z))
            if k in cells or old==new or int(grid[k])!=sid(old):
                raise ValueError(('jian193',x,y,z,int(grid[k]),old,new))
            cells[k]=sid(new)
    for k,v in cells.items():
        grid[k]=v
    return len(cells)
