"""碧桐书院前宇两侧的短屋和小覆口。按样1203相对位置，留通池东小堂的弯道。"""


def apply(A, low, ox=0, oz=0, sid=None):
    """R205。仅在最终格网上补两山。柱位与低脊推拟，保留原门、东巷、前宇台明。"""
    if sid is None:
        from blockstates import sid
    todo = {}

    def add(x, y, z, name):
        key = (z - oz, y - low, x - ox)
        if not all(0 <= a < size for a, size in zip(key, A.shape)):
            raise ValueError(("R205 超出窗口", x, y, z))
        if key in todo:
            raise ValueError(("R205 重复格", x, y, z))
        v = int(A[key])
        state = sid(name)
        if v == state:
            return
        if v != sid("air"):
            raise ValueError(("R205 旧位有物", x, y, z, v))
        todo[key] = state

    cap = "deepslate_tile_slab[type=bottom,waterlogged=false]"
    post = "stripped_spruce_log[axis=y]"
    plaster = "white_terracotta"

    stone, foot = "stone_bricks", "smooth_stone"
    bx, bz = "dark_oak_log[axis=x]", "dark_oak_log[axis=z]"
    timber = "stripped_warped_stem[axis=y]"
    tile = "deepslate_tiles"

    # 三楹前宇西山外。南侧向墙只分素面，缺明文处不凿窗。
    # 东端利用原西出台明，西边留一格顺墙入夹地。
    for x in range(1570, 1582):
        for z in range(1574, 1580):
            end = z in (1574, 1579)
            side = x in (1570, 1581)
            if x != 1581:
                add(x, 69, z, foot if end or side else "spruce_planks")
            if end and x in (1570, 1575, 1581):
                add(x, 70, z, foot)
                for y in (71, 72, 73):
                    add(x, y, z, timber)
            elif z == 1574 and x in (1577, 1578):
                add(x, 69, 1573, "stone_brick_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]")
            elif z == 1574 and x in (1576, 1579, 1580):
                for y in (70, 71, 72, 73):
                    add(x, y, z, post if x != 1580 else plaster)
            elif z == 1574:
                add(x, 70, z, stone)
                add(x, 71, z, bx)
                add(x, 73, z, bx)
            elif side or z == 1579:
                add(x, 70, z, stone)
                for y in (71, 72, 73):
                    add(x, y, z, plaster)
            if x in (1570, 1575, 1581) or end:
                add(x, 74, z, bz if x in (1570, 1575, 1581) else bx)
            add(x, 75, z, tile)
            if z in (1575, 1578):
                add(x, 76, z, cap)
            if z in (1576, 1577):
                add(x, 76, z, tile)
                if x != 1581:
                    add(x, 77, z, cap)
        for z in (1573, 1580):
            add(x, 75, z, cap)
    for z in range(1574, 1580):
        add(1569, 75, z, cap)
    for x in range(1569, 1582):
        if x != 1581:
            add(x, 69, 1583, stone)
        for y in (70, 71, 72):
            add(x, y, 1583, plaster)
        if x != 1569:
            add(x, 73, 1583, cap)

    # 东山贴身小框。取低卷棚式覆口，北头略折，借原东山，朝南敞开。
    # X1604 是1195的原折行列，枋底上提至73。既有东门留在X1612。
    for z in range(1574, 1579):
        for x in range(1603, 1610):
            if x in (1603, 1609) and z in (1574, 1578):
                if x == 1609:
                    add(x, 69, z, foot)
                for y in (70, 71, 72):
                    add(x, y, z, timber)
            elif x == 1609:
                add(x, 69, z, stone)
                for y in (70, 71, 72):
                    add(x, y, z, plaster)
            if x in (1603, 1609) or z in (1574, 1576, 1578):
                add(x, 73, z, bz if x in (1603, 1609) else bx)
            add(x, 74, z, tile)
            if z in (1575, 1577):
                add(x, 75, z, cap)
            if z == 1576:
                add(x, 75, z, tile)
                add(x, 76, z, cap)
        add(1610, 74, z, cap)
    for x in range(1603, 1610):
        for z in (1573, 1579):
            add(x, 74, z, cap)
    for x in (1607, 1608, 1609):
        add(x, 69, 1573, stone)
        for y in range(70, 73):
            add(x, y, 1573, plaster)
        add(x, 73, 1573, tile)
    for key, state in todo.items():
        A[key] = state
    return len(todo)
