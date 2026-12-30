"""东夹道外北院东墙短框收边，R177。接在 eastframe170.apply 之后。
书00005462只取短框内收及两端。单披、出挑和垫脚属推拟，不改墙口。
"""


def blocks():
    for z in range(2598, 2607):
        # 贴墙垛的石脚在前批已做。墙身下原为草方块，与台边同标高。
        yield 1611, 68, z, 9, 7 if z in (2599, 2605) else 6538
        # 原挑头在两柱轴，之间及两翼用上半檐板贴住瓦底，保持通长净空。
        if z not in (2599, 2605):
            yield 1607, 72, z, 0, 11028
    for z in (2598, 2606):
        # 端枋西靠既有顺檐木，东坐短垛挑砖，半砖同时咬入墙、垛两面。
        yield 1609, 72, z, 0, 148
        yield 1610, 72, z, 0, 148
        yield 1610, 71, z, 0, 11124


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
