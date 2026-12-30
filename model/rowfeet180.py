"""正大光明西罩门外，样001-2、样1203两列值房。保留七五间柱位及既有门阶。
朝院台边、门框落石与檐下接木为格上推拟。西巷、偏门不缩口，山后不添房。
"""


def blocks():
    # 西墙北折与两排西山的台根，沿原本落地处收在台内。
    for x in range(1140, 1146):
        yield x, 68, 2480, 9, 6538
    for start, stop, left in ((2481, 2488, 1144), (2494, 2501, 1154)):
        for z in range(start, stop):
            for x in (left, left+1):
                if (x, z) != (1155, 2494):
                    yield x, 68, z, 9, 6538

    # 东偏门南抱框和南排台明相接。沿门外原有铺石止，门内退角留两步。
    for x in (1180, 1181):
        yield x, 68, 2492, 9, 6538
    for x in (1179, 1180):
        yield x, 68, 2493, 9, 6
    yield 1179, 68, 2492, 9, 6
    yield 1181, 68, 2493, 9, 6538
    for x in range(1169, 1182):
        yield x, 68, 2494, 9, 6538

    # 门墙外侧，接既有单间的三步宽原阶。与五间倒座分开。
    for z in (2492, 2493):
        yield 1182, 68, z, 9, 6
    yield 1182, 68, 2494, 9, 6538
    for x in range(1183, 1186):
        yield x, 68, 2493, 9, 6538

    # 用原台沿的端石做半级，不往夹道上另铺凸出的阶。
    for x, z in ((1144, 2487), (1154, 2494), (1180, 2494)):
        yield x, 69, z, 6, 14010

    # 四处门框与同排柱脚同高。门内三格宽、三格高不变。
    for x, front, out in ((1150, 2486, 1), (1160, 2486, 1),
                          (1170, 2486, 1), (1165, 2495, -1)):
        for dx in (0, 4):
            yield x+dx, 70, front, 163, 6
        for u in range(x+1, min(x+5, 1174)):
            yield u, 73, front+out, 0, 11028

    # 前檐各补至原有挑头之间。北七南五，东五间六缝同位，倒数第二间较窄。
    axes = (1145, 1150, 1155, 1160, 1165, 1170, 1174, 1179)
    for z, cols in ((2487, axes), (2494, axes[2:])):
        for a, b in zip(cols, cols[1:]):
            for x in range(a+2, b-1):
                yield x, 74, z, 0, 133


def apply(A, low, ox=0, oz=0):
    """逐格核对原状态后一次写入。可复用局部切片，重复调用不改已成格。"""
    edits = []
    for x, y, z, src, dst in blocks():
        index = (z-oz, y-low, x-ox)
        if not all(0 <= k < n for k, n in zip(index, A.shape)):
            raise ValueError(('rowfeet180 window', x, y, z))
        before = int(A[index])
        if before == dst:
            continue
        if before != src:
            raise ValueError(('rowfeet180 conflict', x, y, z, src, before))
        edits.append((index, dst))
    for index, dst in edits:
        A[index] = dst
    return len(edits)
