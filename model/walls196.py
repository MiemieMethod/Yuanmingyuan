"""思永斋南院两厢与弧墙收口。只在第66版实格末段调用。
按样式房准底留四处原口，原折廊与山墙不移轴。瓦作与木构属模型推拟。
"""
AIR = 'air'
BX = 'dark_oak_log[axis=x]'
BZ = 'dark_oak_log[axis=z]'
TILE = 'deepslate_tiles'
CAP = 'deepslate_tile_slab[type=bottom,waterlogged=false]'
WEST = 'deepslate_tile_stairs[facing=west,half=bottom,shape=straight,waterlogged=false]'
NORTH = 'deepslate_tile_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]'


def wing196():
    # 东西折廊贴厢一线。两边旧枋断处长度不同，端部原木不重写。
    for z in range(1716, 1733):
        yield 3733, 75, z, CAP, BZ
    for z in (*range(1713, 1733), 1736):
        yield 3779, 75, z, CAP, BZ


def south196():
    # 宫门东山伸出的两层檐下原留一格半空隙。照实际出挑收头。
    yield 3779, 74, 1744, CAP, TILE
    yield 3779, 75, 1744, AIR, BX
    yield 3780, 74, 1744, CAP, TILE
    yield 3780, 75, 1744, AIR, WEST
    yield 3781, 74, 1744, CAP, WEST


def return196():
    # 前殿东南柱与东侧横墙，低檐下沿既有坡向收头，保留洞门券石。
    yield 3779, 74, 1711, CAP, WEST
    for x in (*range(3793, 3803), 3810):
        yield x, 74, 1711, CAP, NORTH
    # 横墙先落瓦后开洞。墙外退到券肩，廊内只退两柱间压在枋下的瓦，
    # 北侧与南侧错开一格。保留 passage188 的七个柱头。
    for x in range(3804, 3809):
        yield x, 73, 1712, CAP, AIR
        yield x+1, 73, 1710, CAP, AIR


def apply(grid, low, ox=0, oz=0):
    """核查原基层与净口，先校全表再写入，不替换同批变化。"""
    from blockstates import sid

    def need(x, y, z, state):
        k = z-oz, y-low, x-ox
        if not all(0 <= i < n for i, n in zip(k, grid.shape)):
            raise IndexError(('walls196', x, y, z))
        if int(grid[k]) != sid(state):
            raise ValueError(('walls196', x, y, z, int(grid[k]), state))
        return k

    for x in (3804, 3810):
        need(x, 73, 1710, 'dark_prismarine')
    for x in range(3805, 3810):
        need(x, 74, 1710, BX)
        need(x-1, 73, 1711, AIR)
    for x in (3733, 3779):
        for z in (1715, 1721, 1727, 1733):
            need(x, 73, z, 'stripped_mangrove_log[axis=y]')
    need(3779, 76, 1744, TILE)
    need(3780, 76, 1744, CAP)
    changes = {}
    for plan in (wing196, south196, return196):
        for x, y, z, old, new in plan():
            k = need(x, y, z, old)
            if k in changes or old == new:
                raise ValueError(('walls196 duplicate', x, y, z))
            changes[k] = sid(new)
    for k, value in changes.items():
        grid[k] = value
    return len(changes)
