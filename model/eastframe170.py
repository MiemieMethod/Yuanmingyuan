"""东夹道外北院东墙内短框，书00005462北上图。
仅据内轮廓推作贴墙单披。保留原实墙，不题名，不从院内穿往东池。
"""


def blocks():
    # 北上 u1549..1553 / v2266..2272，取檐边 X1607，沿墙九格。
    # 贴地收边，不立坎。两列老路 X1607、1609 继续南北穿行。
    for z in range(2598, 2607):
        end = z in (2598, 2606)
        pier = z in (2599, 2605)
        for x in range(1607, 1611):
            footing = pier and x in (1608, 1610)
            stone = 7 if footing else 6 if (x == 1607 or end) else 6538
            yield x, 68, z, 9, stone
        # 西面檐柱与靠墙短垛相对，垛背紧贴砖墙，前沿不添门扇。
        if pier:
            for y, wood, brick in ((69, 11165, 7), (70, 149, 6538), (71, 149, 6538)):
                yield 1608, y, z, 0, wood
                yield 1610, y, z, 0, brick
            yield 1607, 72, z, 0, 7727  # 向东靠柱的倒托
            yield 1609, 72, z, 0, 148   # 跨枋
            yield 1610, 72, z, 0, 148
        # 单坡西落，原墙脊及墙外挑沿保持整线。贴墙一格压在原侧瓦位。
        yield 1608, 72, z, 0, 150       # 顺檐枋
        yield 1607, 73, z, 0, 23346     # 向东升的瓦
        yield 1608, 73, z, 0, 23274
        yield 1609, 73, z, 0, 148
        yield 1610, 73, z, 0, 150
        yield 1609, 74, z, 0, 23358
        yield 1610, 74, z, 23358, 23346


def apply(A, low, ox=0, oz=0):
    """逐格核对原状态后一次写入。可复用局部切片，重复调用不改已成格。"""
    edits = []
    for x, y, z, src, dst in blocks():
        index = (z-oz, y-low, x-ox)
        if not all(0 <= k < n for k, n in zip(index, A.shape)):
            raise ValueError(('eastframe170 window', x, y, z))
        before = int(A[index])
        if before == dst:
            continue
        if before != src:
            raise ValueError(('eastframe170 conflict', x, y, z, src, before))
        edits.append((index, dst))
    for index, dst in edits:
        A[index] = dst
    return len(edits)
