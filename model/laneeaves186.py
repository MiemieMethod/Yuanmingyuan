"""东夹道两侧画样横房，R186。只依已有檐口填接，房名、分署和后门不推定。
图据 588 文件106图1与书00003892。枋、压檐板和材色属工艺推拟。
"""

# (脊线 Z，前后柱至脊距，柱轴 X)。东院画样右端出幅，保留既有错山。
WEST = tuple((z, 4, (1399, 1404, 1409, 1415, 1420, 1425))
             for z in (2576, 2599, 2620, 2641))
EAST = ((2623, 3, (1447, 1452, 1458, 1464)),
        (2637, 3, (1448, 1453, 1458, 1463)),
        (2650, 3, (1447, 1453, 1458, 1462)))


def blocks():
    # 西院前后檐正压柱头处，原 Y75 通枋与 Y77 坡瓦相隔一格。
    # 以连续木板压檐，外接挑出一格的滴水瓦，内接坡下瓦。
    for z, d, axes in WEST:
        for k in (-d, d):
            for x in range(axes[0], axes[-1]+1):
                yield x, 76, z+k, 0, 21   # dark_oak_planks
    # 两院仅朝南一面有逐间短托。梁头与山端挑砖之间顺檐接一枋。
    # 后面不复制前檐的短托、立柱或院门。
    for z, d, axes in WEST + EAST:
        for left, right in zip(axes, axes[1:]):
            for x in range(left+1, right):
                yield x, 75, z+d+1, 0, 148   # dark_oak_log[axis=x]


def apply(A, low, ox=0, oz=0):
    """仅写预期空位，允许二次运行。合稿状态冲突时先退出。"""
    pending = []
    for x, y, z, src, dst in blocks():
        idx = (z-oz, y-low, x-ox)
        if not all(0 <= k < n for k, n in zip(idx, A.shape)):
            raise ValueError(('laneeaves186 window', x, y, z))
        before = int(A[idx])
        if before == dst:
            continue
        if before != src:
            raise ValueError(('laneeaves186 conflict', x, y, z, before))
        pending.append((idx, dst))
    for idx, dst in pending:
        A[idx] = dst
    return len(pending)
