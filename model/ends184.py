"""吉祥所短房和邻墙交接。studyO 最终网格，保持既有开口与脊高。
样002-12限定间界、小间西口和两边不同的夹巷。细部为构造推拟。
"""


def blocks():
    # 四个三间短排，各按原两道内梁架承托并格的双脊檩。
    for start in (1615, 1625, 1666, 1678):
        for z in (2461, 2466):
            for x in (start+3, start+4):
                yield x, 75, z, 0, 163   # stripped_spruce_log y

    # 东夹巷外排北山一小间。西向短楣南端入邻山，过门扇处一格不动。
    yield 1681, 70, 2456, 6538, 11165    # smooth_stone
    yield 1681, 71, 2456, 9216, 163
    yield 1681, 72, 2456, 9216, 150      # dark_oak_log z
    yield 1681, 73, 2456, 9216, 150

    # 西库南小院背侧一口与东侧山路两口，依现址和柱脚单列。
    # 顺两柱顶通楣，已有完整木枋正下的空半层并瓦。外挑的薄瓦照旧。
    for axis, north in ((1594, 2432), (1687, 2416), (1687, 2449)):
        for z in range(north, north+7):
            yield axis, 73, z, 149, 150
            for x in (axis-1, axis+1):
                yield x, 74, z, 23358, 23274    # deepslate_tiles

    # 西侧两道横山压墙瓦、东侧小间南角与两座内排的墙尖。
    for z in (2433, 2444):
        yield 1595, 73, z, 23358, 23274
    for x, z in ((1686, 2456), (1632, 2455), (1666, 2455)):
        yield x, 75, z, 23358, 23274


def apply(A, low, ox=0, oz=0):
    """逐格核对原状态后一次写入。可复用局部切片，重复调用不改已成格。"""
    edits = []
    for x, y, z, src, dst in blocks():
        index = (z-oz, y-low, x-ox)
        if not all(0 <= k < n for k, n in zip(index, A.shape)):
            raise ValueError(('ends184 window', x, y, z))
        before = int(A[index])
        if before == dst:
            continue
        if before != src:
            raise ValueError(('ends184 conflict', x, y, z, src, before))
        edits.append((index, dst))
    for index, dst in edits:
        A[index] = dst
    return len(edits)
