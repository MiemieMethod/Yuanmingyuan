"""R163。样043-2、1196与样1203，故宫书00005462。
只接进水闸四角干肩、西南门外横屋和横渠北岸散踏。不挂门名，不入水。
在 studyL 的 zao154 之后使用。状态号与该版实格对应。
"""
AIR, STONE, AND, FACE, GRASS, DIRT = 0, 1, 6, 7, 9, 10
BRICK, SMOOTH, SLAB, SMOOTH_HALF, GRIT = 6538, 11165, 13998, 11090, 20940


def blocks():
    # X325..339 全宽放水。墙座原在 Z2498..2502，先接干岸侧四处回角。
    for x in (323,341):
        for z in (2497,2503):
            yield x,68,z,GRASS,AND
            yield x,69,z,AIR,FACE
            yield x,70,z,AIR,SMOOTH
            yield x,71,z,AIR,SMOOTH_HALF
    # 续接已有券脸下的两皮石。仅换水面以上的内帮砖面，不沿河床补砌。
    for x in (324,340):
        for z in range(2498,2503):
            yield x,66,z,BRICK,SMOOTH
            yield x,67,z,BRICK,FACE

    # 夹巷两头沿南列山墙的旧矮脚收一格，仍留四格通道。
    # 样1203南列离横沟北岸很近，取檐下散水一条，四柱脚顺原坡出头。
    # 端墙高度、散水与材料均为推拟，不加巷门。
    for x in (566,590):
        yield x,69,2550,AIR,BRICK
        yield x,70,2550,AIR,SMOOTH_HALF
    for x in range(566,591):
        post=x in (566,573,580,590)
        yield x,68,2561,GRASS,FACE if post else BRICK
        if post:
            yield x,68,2562,GRASS,AND

    # 不铺长路。仅于原岸草坡一格高差处补成对半踏，保留两树间的折返。
    for x,y,z,old in ((544,68,2559,GRASS),(543,68,2559,GRASS),
                      (487,67,2562,GRASS),(445,67,2559,GRASS),
                      (444,67,2559,GRASS),(406,68,2553,GRASS),
                      (405,68,2553,GRASS),(399,68,2553,GRASS),
                      (398,68,2553,GRASS),(372,67,2555,GRIT),
                      (372,67,2554,GRASS)):
        yield x,y,z,old,SLAB
    yield 487,66,2563,GRASS,STONE
    yield 487,67,2563,AIR,SLAB


def apply(A, low, ox=0, oz=0):
    """A[z-oz, y-low, x-ox]。核完整个差分再写，已合入时返回零。"""
    pending=[]
    for x,y,z,old,new in blocks():
        k,j,i=z-oz,y-low,x-ox
        if not (0<=k<A.shape[0] and 0<=65-low<j<A.shape[1] and 0<=i<A.shape[2]):
            raise ValueError(('进水闸至横渠截窗不足',x,y,z))
        b=int(A[k,j,i])
        if int(A[k,65-low,i])==80 or b not in (old,new):
            raise ValueError(('进水闸至横渠干岸有异',x,y,z,b,old))
        if b!=new:
            pending.append((k,j,i,new))
    for k,j,i,new in pending:
        A[k,j,i]=new
    return len(pending)
