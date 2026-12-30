"""宫前西横沟南曲尺院。接在 court167 后，沿用既有围墙和开口。
样1203与书00005462只定单折与西口。收脚、檐托、坡肩落脚石均为推拟。
"""


def blocks():
    # 西墙外侧一皮齐地收砖，两头回压；不加第二道墙。
    for z in range(2572, 2593):
        yield 854, 68, z, 9, 11165 if z in (2572, 2592) else 6
    for z in (2572, 2592):
        for x in (855, 856):
            yield x, 68, z, 9, 6

    # 西口外檐。短挑头贴横枋，倒砖托落在原砖垛外，南面不添通高副垛。
    for side in (-1, 1):
        a, b = 910 + side * 3, 910 + side * 4
        yield a, 68, 2593, 9, 6
        yield b, 68, 2592, 9, 6
        yield a, 73, 2593, 0, 150
        yield b, 72, 2592, 0, 7110
    # 东口保留原七格檐宽。上接外檐底，东西两头与既有倒托平接。
    for x in range(1010, 1013):
        yield x, 73, 2592, 0, 148

    # 1400 线转角向北，浅洼两侧各落半级，中央一列不动。
    for z in (2555, 2557):
        for x in (850, 851, 852):
            yield x, 67, z, 9, 10
            yield x, 68, z, 0, 13968 if (x, z) in ((850, 2557), (852, 2555)) else 13998


def apply(A, low, ox=0, oz=0):
    """逐格核对原状态后一次写入。可复用局部切片，重复调用不改已成格。"""
    edits = []
    for x, y, z, src, dst in blocks():
        index = (z-oz, y-low, x-ox)
        if not all(0 <= k < n for k, n in zip(index, A.shape)):
            raise ValueError(('court178 window', x, y, z))
        before = int(A[index])
        if before == dst:
            continue
        if before != src:
            raise ValueError(('court178 conflict', x, y, z, src, before))
        edits.append((index, dst))
    for index, dst in edits:
        A[index] = dst
    return len(edits)
