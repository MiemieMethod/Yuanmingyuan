"""元光门两侧券脚、东角门和斜木桥北岸坡脚。studyL 最终实格，Y65 为水面层。
样017-1-2、017-4-2、017-1-14及书00003892校位置。砌石、枋与踏步均推拟。
在生成道路和岸形后、adjust 前调用。不得在本模块重算岸线或铺水底。
"""
AIR, AND, FACE, GRASS, SOIL, COARSE = 0, 6, 7, 9, 10, 11
ROCK, STONE, COBBLE, SLAB, HALF = 1, 11165, 14, 13998, 11084
WOOD_Z, BRICK, NORTH, COB_N = 150, 6538, 13632, 4693


def stones():
    # 两面原券带在最下一级落至 Y70，却只在 Y67 见座。续齐外侧，不向净水内挑。
    for x, side in ((1756,-1),(1770,1)):
        for z in (2237,2241):
            for y in range(68,71):
                yield x,y,z,AIR,FACE
            yield x+side,68,z,AIR,AND
            yield x+side,69,z,AIR,FACE
            yield x+side*2,68,z,AIR,SLAB
        # 券腹两边只换水面以上第一皮及压面。水下不动。
        for z in range(2238,2241):
            yield x,66,z,BRICK,AND
            yield x,67,z,BRICK,FACE

    # 样017-1-2两条直岸过横墙。沿已有露岸收头，不取横笔作另一座桥。
    for x,z,base,top in ((1751,2235,SOIL,20940),(1751,2236,SOIL,GRASS),
                         (1751,2237,SOIL,GRASS),(1751,2238,SOIL,COARSE),
                         (1773,2235,SOIL,22388),(1773,2236,SOIL,COARSE)):
        yield x,66,z,base,AND
        yield x,67,z,top,FACE
    for x,z,skin in ((1751,2240,GRASS),(1751,2241,GRASS),
                     (1775,2237,GRASS),(1775,2238,118),(1775,2240,GRASS)):
        yield x,67,z,SOIL,AND
        yield x,68,z,skin,FACE
    # 门罩只沿两边枋接既有檐，南扇下续门枕。中间原三格净空全留。
    for x in (1781,1785):
        yield x,68,2241,GRASS,AND
        yield x,69,2241,AIR,FACE
        for z in (2237,2238,2240,2241):
            yield x,74,z,AIR,WOOD_Z

    # 两道坡之间原低阶的南半高67.5，下一脚却是69。将反坡草唇三格收到原低坪。
    for x in range(1782,1785):
        for z in (2235,2245,2246):
            yield x,68,z,GRASS,STONE if x==1783 else AND
        yield x,66,2248,GRASS,SOIL
        yield x,67,2248,COB_N,COBBLE
        yield x,68,2249,GRASS,AIR
        yield x,67,2249,SOIL,AND
        yield x,67,2250,GRASS,ROCK if x==1783 else AND
        yield x,68,2251,GRASS,SLAB

    # 向桥走山肩。只在断级处取散踏，不以红签开山，草脊和已有路保持。
    for x,y,z,old,new in ((1783,69,2254,AND,SLAB),(1784,69,2254,22388,HALF),
                          (1799,70,2256,GRASS,SLAB),(1799,70,2257,GRASS,HALF),
                          (1816,70,2268,GRASS,SLAB),(1817,70,2268,GRASS,HALF),
                          (1828,68,2278,GRASS,SLAB)):
        yield x,y,z,old,new
    for x in (1828,1829):
        yield x,69,2273,GRASS,NORTH
        yield x,68,2274,GRASS,NORTH
    # 桥北脚位两端各补半踏。不移站位、不动桥桩。
    yield 1833,67,2300,AIR,SLAB
    yield 1831,68,2298,AIR,HALF


def apply(A,low,ox=0,oz=0):
    """所有坐标均为绝对 X,Y,Z。先审完整窗，遇异物不落半段。"""
    work=[]
    for x,y,z,before,after in stones():
        i,j,k=z-oz,y-low,x-ox
        if not (0<=i<A.shape[0] and 0<=j<A.shape[1] and 0<=k<A.shape[2]):
            raise ValueError(('元光门截窗不足',x,y,z))
        state=int(A[i,j,k])
        if state==after:
            continue
        if state!=before or int(A[i,65-low,k])==80:
            raise ValueError(('元光门岸阶底稿差异',x,y,z,before,state))
        work.append((i,j,k,after))
    for i,j,k,after in work:
        A[i,j,k]=after
    return len(work)
