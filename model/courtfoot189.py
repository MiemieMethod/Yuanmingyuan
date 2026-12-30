"""东夹道外北院。继东披和四角旧石脚，沿原单垣补基，南门收肩。
样1203只定南口及内折，砖石组合与托砖高度按既有门垛推拟。
"""


def blocks():
    # 草块已在墙身下，四角、南口及东披的既有承石均跳过。无外扩。
    grass, stone, brick = 9, 11165, 6538
    for x in range(1518, 1609):
        yield x, 68, 2586, grass, brick
        if not 1565 <= x <= 1573:
            yield x, 68, 2655, grass, stone if x in (1564, 1574) else brick
    for z in range(2589, 2653):
        yield 1515, 68, z, grass, brick
        if not 2598 <= z <= 2606:
            yield 1611, 68, z, grass, brick

    # 原两端 Y72、73 已出砖肩，下三层仍是白墙和毛石。
    # 上半托砖贴紧旧挑砖，向背两面落脚石均平齐，原路、门心不抬高。
    for x in (1564, 1574):
        yield x, 69, 2655, 14, 7
        yield x, 70, 2655, 14, brick
        yield x, 71, 2655, 9216, brick
        for z in (2654, 2656):
            yield x, 68, z, grass, 6
            yield x, 72, z, 0, 11124


def apply(A, low, ox=0, oz=0):
    """逐格核对原状态后一次写入。可复用局部切片，重复调用不改已成格。"""
    edits = []
    for x, y, z, src, dst in blocks():
        index = (z-oz, y-low, x-ox)
        if not all(0 <= k < n for k, n in zip(index, A.shape)):
            raise ValueError(('courtend177 window', x, y, z))
        before = int(A[index])
        if before == dst:
            continue
        if before != src:
            raise ValueError(('courtend177 conflict', x, y, z, src, before))
        edits.append((index, dst))
    for index, dst in edits:
        A[index] = dst
    return len(edits)
