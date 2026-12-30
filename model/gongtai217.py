"""圆明园大宫门。前后连三路踏跺，后阶四道收脚，前檐台帮折还至看墙。"""
NAME = '大宫门垂带与台帮'
LABEL = '圆明园大宫门'
# 两个 31 格记录范围在 X1296 与 1297 间接缝，归同一张卡。
CASES = [('palace', LABEL, x, 2670) for x in (1281, 1312)]


def blocks():
    # 样001-2 前后三路四道窄带。踏口七格不动，低端先于首踏半级起。
    # 色取现有阶石。四道分带的收头长度、后出一格及级差为推配。
    for x in (1284, 1292, 1300, 1308):
        yield x, 69, 2657, 0, 13092
        yield x, 69, 2658, 5, 11167
        yield x, 70, 2658, 0, 13962
        yield x, 70, 2659, 5, 11167
        yield x, 69, 2683, 13962, 13072
        yield x, 70, 2682, 0, 13962

    # 八旬万寿图，台帮上下石沿之间有较暗的身段，尽端有白石立边。
    # 留整块角石。按半格翻沿，所有顶面与原台面同高，不动殿门和柱顶石。
    for x, lower, upper in ((1276, 13852, 13122), (1316, 13832, 13102)):
        for z in range(2667, 2680):
            yield x, 69, z, 5, lower
            yield x, 70, z, 5, upper
    for start in (1277, 1309):
        for x in range(start, start + 7):
            yield x, 69, 2680, 5, 13792
            yield x, 70, 2680, 5, 13062


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('gongtai217 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('gongtai217 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)
