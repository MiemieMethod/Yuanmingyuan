"""R167 · 宫前西横沟南曲尺院。仅在四周土坡和铺地已合成后调用。

样1203与书00005462的西短墨向北收。台脚材料、垛身截面、踏石均为推拟。
不新增墙门，不动东口及墙下过水。模型方块顺序 z, y-low, x。
"""


def blocks():
    # 西口北檐下两处收头。原砖肩止于2590，沿柱外续至北滴水止。
    # 南面只接齐柱石，不再加另一对垛。原通道909..911不收窄。
    for side in (-1, 1):
        x = 910 + 3*side
        yield x, 68, 2589, 9, 11165   # smooth_stone
        yield x, 69, 2589, 0, 7       # polished_andesite
        yield x, 70, 2589, 0, 6538    # stone_bricks
        yield x, 71, 2589, 0, 6538
        yield x, 72, 2589, 0, 6538
        yield x, 73, 2589, 0, 150     # dark_oak_log[axis=z]，接原横枋
        yield x, 68, 2592, 9, 6
        yield 910 + 4*side, 68, 2590, 9, 6

    # 北线向北折，原压脚(973,2572)处在院外。内侧贴两肢齐地转折，不叠墙。
    for x, z in ((973, 2574), (974, 2574), (975, 2574), (975, 2573), (975, 2572)):
        yield x, 68, z, 9, 11165 if (x, z) == (975, 2574) else 6

    # 原踏石在门轴以东，直走仍需跳一级。只沿等高线补到门宽，不延长石路。
    for x in range(909, 912):
        yield x, 68, 2607, 9, 11126   # stone_brick_slab[type=bottom]
        yield x, 68, 2606, 9, 7
    # 新半砖顶低半格，将悬空的蒲公英西移到紧邻原草肩。
    yield 909, 69, 2607, 2075, 0
    yield 908, 69, 2607, 0, 2075


def apply(A, low, ox=0, oz=0):
    """逐格核对原状态后一次写入。可复用局部切片，重复调用不改已成格。"""
    edits = []
    for x, y, z, src, dst in blocks():
        index = (z-oz, y-low, x-ox)
        if not all(0 <= k < n for k, n in zip(index, A.shape)):
            raise ValueError(('court167 window', x, y, z))
        before = int(A[index])
        if before == dst:
            continue
        if before != src:
            raise ValueError(('court167 conflict', x, y, z, src, before))
        edits.append((index, dst))
    for index, dst in edits:
        A[index] = dst
    return len(edits)
