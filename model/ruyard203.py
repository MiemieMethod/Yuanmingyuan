"""如园东南夹院及过街楼北台。图示五、三间与楼端，柱头、收阶和搭角为推拟。"""
POST = 'stripped_spruce_log[axis=y]'
BOARD = 'spruce_planks'
HALF = 'smooth_stone_slab[type=bottom,waterlogged=false]'


def edits203():
    # 两组房沿旧柱位收至横梁底，保留柱间的横板。
    for x in (5040, 5045, 5050, 5056, 5061, 5066):
        for z in (2139, 2145):
            yield x, 73, z, BOARD, POST
    for x in (5030, 5036):
        for z in (2156, 2161, 2167, 2172):
            yield x, 73, z, BOARD, POST
    # 三处五格踏道，沿明间边柱线收两肩。止于散水内缘。
    for x in (5050, 5056):
        yield x, 69, 2147, 'air', HALF
    for x in (5028, 5038):
        for z in (2161, 2167):
            yield x, 69, z, 'air', HALF
    # 两侧台沿各补最北一格，不越过两层条石，横街与夹道均不动。
    for x in (4719, 4737):
        yield x, 69, 2276, 'air', HALF


def apply(grid, low, ox=0, oz=0):
    from blockstates import sid

    def pos(x, y, z):
        k = z - oz, y - low, x - ox
        if not all(0 <= i < n for i, n in zip(k, grid.shape)):
            raise IndexError(('ruyard203', x, y, z))
        return k

    def need(x, y, z, state):
        k = pos(x, y, z)
        if int(grid[k]) != sid(state):
            raise ValueError(('ruyard203 support', x, y, z, int(grid[k]), state))

    changes = {}
    for x, y, z, prior, after in edits203():
        k = pos(x, y, z)
        if after == POST:
            need(x, 70, z, 'andesite')
            for level in (71, 72):
                need(x, level, z, POST)
            need(x, 74, z, 'dark_oak_log[axis=z]' if z <= 2145 else 'dark_oak_log[axis=x]')
        else:
            for level in (70, 71, 72):
                need(x, level, z, 'air')
            if z == 2276:
                for level in (67, 68):
                    need(x, level, z, 'smooth_stone')
                need(x, 69, z + 1, HALF)
                need(4720 if x == 4719 else 4736, 69, z, 'polished_andesite')
            else:
                need(x, 68, z, 'stone_bricks')
                dx, dz = (0, -1) if z == 2147 else (1 if x == 5028 else -1, 0)
                need(x + dx, 69, z + dz, 'andesite')
                need(x - dx, 69, z - dz, 'air')
        if int(grid[k]) == sid(after):
            continue
        need(x, y, z, prior)
        changes[k] = sid(after)
    for k, value in changes.items():
        grid[k] = value
    return len(changes)
