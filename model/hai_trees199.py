"""G794 海晏堂北庭。故宫故00009171图10近景九株。落在北横路外的既有平草地。"""
TITLE = '北面八角池与圆井'
CENTRES = tuple(range(4051, 3946, -13))    # 北望南，图左为东
ROW = 591
INNER = (3996, 4006, 4018, 4028)
SOUTH = '南面八角池与圆井'


def cases(ox=0, oz=0):
    # lay62 各取 31 格。三组均取三株，树冠不交叠。
    return [('europe', TITLE, x-ox, 586-oz) for x in CENTRES[1::3]] + [
        ('europe', TITLE, 3956-ox, 610-oz)] + [
        ('europe', title, x-ox, z-oz)
        for title, z in ((TITLE, 629), (SOUTH, 667)) for x in (4001, 4023)]


def apply(A, low, ox=0, oz=0):
    def at(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    # 同院旧树调色。枝叶仅示修剪外形，不据黑白铜版定树种。
    trunk = at(4012, 69, 705)
    leaf = at(4012, 79, 705)
    if (trunk, leaf) != (134, 290):
        raise ValueError('海晏堂树木色板已变')
    pending = {}
    for cx in CENTRES:
        if at(cx, 68, ROW) != 9:
            raise ValueError(('北庭地表有变', cx, ROW))
        for y in range(69, 78):
            pending[cx, y, ROW] = trunk
        # 冠宽五格，三道外伸层。层间缩至三格，梢头一格。
        for y, radius2 in enumerate((5, 1, 5, 1, 5, 1, 1, 0), 72):
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    if dx*dx + dz*dz <= radius2 and (dx or dz or y > 77):
                        pending[cx+dx, y, ROW+dz] = leaf
    # 第十一、十三幅中门两旁各二，靠台阶的一排较小。中门直路、外一道树均保留。
    for z in (629, 667):
        for cx in INNER:
            if at(cx, 68, z) != 9:
                raise ValueError(('门前地表有变', cx, z))
            for y in range(69, 75):
                pending[cx, y, z] = trunk
            for y in (70, 72, 74):
                for dx, dz in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    pending[cx+dx, y, z+dz] = leaf
            pending[cx, 75, z] = leaf
    for x, y, z in pending:
        if at(x, y, z):
            raise ValueError(('北庭树位有物', x, y, z))
    # 画右垂枝下四只方盆。旧树仅两盘加一点，补第三盘和顶球。
    # 穿干只在原中心。枝尖同高相交处仅置换八片原树叶，不动垂枝的木骨。
    for cx in (3950, 3962):
        for z in (603, 613):
            if tuple(at(cx, y, z) for y in range(72, 78)) != (trunk, leaf)*3:
                raise ValueError(('北庭方盆树有变', cx, z))
            for y in (73, 75, 77):
                pending[cx, y, z] = trunk
            for x, y, b, new in ((cx-1, 77, z, leaf), (cx+1, 77, z, leaf),
                                 (cx, 77, z-1, leaf), (cx, 77, z+1, leaf),
                                 (cx, 78, z, trunk), (cx, 79, z, leaf)):
                if at(x, y, b) not in (0, 262):
                    raise ValueError(('北庭盆树枝端有变', x, y, b))
                pending[x, y, b] = new
    for (x, y, z), value in pending.items():
        A[z-oz, y-low, x-ox] = value
    return len(pending)
