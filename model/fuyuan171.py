"""G1722 福园门西排院东折。接北墙，不从纵屋穿至门路。"""


def blocks():
    # 样1203右幅 u24..40 及书00005462北上 u1767..1779。
    # 只取两图重合的北边及其折向。东侧小框下口不定，留敞。
    line = [(x, 2516) for x in range(1952, 1958)]
    line += [(1957, z) for z in range(2517, 2525)]
    for x, z in line:
        end = z == 2524
        # 台脚随原北墙。转角、墙端以砖包住白墙，瓦顶在同一层接旧帽。
        pier = (x == 1957 and z == 2516) or end
        for y, tile in enumerate((6538, 6, 6538 if pier else 9216,
                                  6538 if pier else 9216, 23358), 69):
            yield x, y, z, 0, tile

    # 纵屋后已有一格台沿 X1955，保持原台边。补一格护脚与南口散水，
    # 不穿山墙、不增门名。踏步位置和石材比照原西面门阶推配。
    for z in range(2517, 2523):
        yield 1956, 69, z, 0, 7 if z in (2517, 2522) else 6538
    yield 1956, 69, 2523, 0, 7120
    for z in (2526, 2527):
        yield 1956, 69, z, 0, 7160
    for z in range(2525, 2528):
        yield 1957, 68, z, 9, 6 if z in (2525, 2527) else 6538
    for z in (2524, 2525):
        yield 1956, 68, z, 9, 6
    # 后檐与原南墙趾中间凹两行。只在两端各收半级，保留原低面。
    yield 1884, 69, 2529, 0, 7160
    yield 1893, 69, 2529, 0, 7180
    # X1901 以西墙趾外伸一格。仅在退进处接下级，不开南垣。
    yield 1902, 69, 2530, 0, 7160


def apply(A, low, ox=0, oz=0):
    """逐格核对原状态后一次写入。可复用局部切片，重复调用不改已成格。"""
    edits = []
    for x, y, z, src, dst in blocks():
        index = (z-oz, y-low, x-ox)
        if not all(0 <= k < n for k, n in zip(index, A.shape)):
            raise ValueError(('fuyuan171 window', x, y, z))
        before = int(A[index])
        if before == dst:
            continue
        if before != src:
            raise ValueError(('fuyuan171 conflict', x, y, z, src, before))
        edits.append((index, dst))
    for index, dst in edits:
        A[index] = dst
    return len(edits)
