'''G1602 西横沟南折院。仅在 court178 之后收门檐和东臂墙趾。
图定折向和西口，东口从旧。檐板、砖托、压脚取既有门墙作法，均为推拟。
'''


def blocks():
    # 西口两坡的瓦头下各有一跨空当。既有倒托不动，枋端压实到门肩。
    for z in (2589, 2593):
        for x in range(909, 912):
            yield x, 73, z, 0, 148
        for x in (906, 914):
            yield x, 73, z, 0, 150
        for x in (905, 915):
            yield x, 73, z, 0, 11028
    # 山尖下旧半瓦只到 73.5，改实砖承瓦，两侧各一格短木向外承挑。
    for x in (905, 915):
        yield x, 73, 2591, 23358, 6538
        for z in (2590, 2592):
            yield x, 73, z, 0, 150
    # 东口檐深较浅，仅南檐两端少了与山砖及横枋搭接的倒托。
    for x in (1008, 1014):
        yield x, 73, 2592, 0, 7110

    # 靠沟的两个外转和东南外转，沿原曲尺单墙各折回一格，齐地不抬路。
    for x, z, dx, dz in ((974, 2555, -1, -1), (1036, 2555, 1, -1),
                          (1036, 2591, 1, 1)):
        yield x+dx, 68, z+dz, 9, 11165
        for offset in (0, 1):
            yield x-offset*dx, 68, z+dz, 9, 6
            yield x+dx, 68, z-offset*dz, 9, 6
        yield x-dx, 70, z, 9216, 6538
        yield x, 70, z-dz, 9216, 6538


def apply(A, low, ox=0, oz=0):
    """逐格核对原状态后一次写入。可复用局部切片，重复调用不改已成格。"""
    edits = []
    for x, y, z, src, dst in blocks():
        index = (z-oz, y-low, x-ox)
        if not all(0 <= k < n for k, n in zip(index, A.shape)):
            raise ValueError(('eave190 window', x, y, z))
        before = int(A[index])
        if before == dst:
            continue
        if before != src:
            raise ValueError(('eave190 conflict', x, y, z, src, before))
        edits.append((index, dst))
    for index, dst in edits:
        A[index] = dst
    return len(edits)
