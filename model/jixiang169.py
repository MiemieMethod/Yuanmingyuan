"""studyM G078、G080。四院东厢后三段单墙与长库东台沿。
只收既有墙根、瓦沿和台角。不把东巷题作第二列库，不添门、额或屋。
"""


def blocks():
    # 东厢背墙 X1676，接在相邻两山之间。草皮下缘换齐砖脚。
    # 贴山的六处端头沿用现有砖，向内外各披一格瓦，侧巷最低仍四格。
    for start in (2339, 2374, 2409):
        for z in range(start, start + 18):
            yield 1676, 68, z, 9, 6538     # stone_bricks
            # 夹院与背巷两侧收在台边，齐地，不占通行高。
            edge = 7 if z in (start, start + 17) else 6
            yield 1675, 68, z, 9, edge
            yield 1677, 68, z, 9, edge
            yield 1675, 73, z, 0, 23346   # deepslate_tile_stairs east
            yield 1677, 73, z, 0, 23326   # deepslate_tile_stairs west

    # 库在四院以西。保留原高台沿和两端横路，各磨一角为半踏。
    yield 1610, 69, 2320, 6, 13652       # andesite_stairs south
    yield 1610, 69, 2424, 6, 13632       # andesite_stairs north


def apply(A, low, ox=0, oz=0):
    """逐格核对原状态后一次写入。可复用局部切片，重复调用不改已成格。"""
    edits = []
    for x, y, z, src, dst in blocks():
        index = (z-oz, y-low, x-ox)
        if not all(0 <= k < n for k, n in zip(index, A.shape)):
            raise ValueError(('jixiang169 window', x, y, z))
        before = int(A[index])
        if before == dst:
            continue
        if before != src:
            raise ValueError(('jixiang169 conflict', x, y, z, src, before))
        edits.append((index, dst))
    for index, dst in edits:
        A[index] = dst
    return len(edits)
