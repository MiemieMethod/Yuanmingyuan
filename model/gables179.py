"""东西夹道四门座 · 样001-2。门位、收山和进深沿原样，铺石与柱脚工法推拟。
只处理门屋原有出檐内的落脚、两山靠墙窄地及西南折垣。门扇、路高和各横口不动。
"""


def blocks():
    # 北口。西座深，两山离墙各两格，顺原有外砾内石收口。
    # 东座浅，两道窄缝各只一格，留出立足面，墙北不出头。
    for side in (-1, 1):
        for j, stone in ((3, 6538), (4, 6), (5, 118)):
            yield 1155 + side * j, 68, 2573, 9, stone
        for z in range(2566, 2572):
            yield 1437 + side * 5, 68, z, 9, 6 if z < 2571 else 11165
        yield 1437 + side * 4, 68, 2571, 9, 6538
        yield 1437 + side * 3, 68, 2571, 9, 6
        # 东座南檐内柱原为通长木落地。与同轴中柱、同排山柱一样坐石。
        yield 1437 + side * 3, 69, 2570, 149, 7

    # 西南门西耳外短折只在西边。折首、折跟压住原浅脚，不续高墙。
    for x in (1146, 1147, 1148):
        yield x, 68, 2660, 9, 6538
    yield 1146, 68, 2661, 9, 6538
    yield 1148, 68, 2661, 9, 6
    for x in (1146, 1147):
        yield x, 68, 2665, 9, 6538

    # 西南门山墙顺夹墙，东南门出夹墙各一格。南街一侧散水随各自檐角止。
    for x, last in ((1148, 2669), (1162, 2669), (1429, 2668), (1445, 2668)):
        yield x, 68, 2665, 9, 6538
        for z in range(2666, last + 1):
            old = {(1162, 2669): 22388, (1429, 2666): 11}.get((x, z), 9)
            yield x, 68, z, old, 11165 if z == last else 6


def apply(A, low, ox=0, oz=0):
    """逐格核对原状态后一次写入。可复用局部切片，重复调用不改已成格。"""
    edits = []
    for x, y, z, src, dst in blocks():
        index = (z-oz, y-low, x-ox)
        if not all(0 <= k < n for k, n in zip(index, A.shape)):
            raise ValueError(('gables179 window', x, y, z))
        before = int(A[index])
        if before == dst:
            continue
        if before != src:
            raise ValueError(('gables179 conflict', x, y, z, src, before))
        edits.append((index, dst))
    for index, dst in edits:
        A[index] = dst
    return len(edits)
