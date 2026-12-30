"""思永斋东南小院。按准底存量屋廊落位，未以院名定层数或水法。
三处廊折用原枋与旧台面作控制。檐柱、石级、阶肩做法按现地推拟。
"""
AIR = 'air'
GRASS = 'grass_block[snowy=false]'
BASE = 'smooth_stone'
BRICK = 'stone_bricks'
POST = 'stripped_mangrove_log[axis=y]'
HEAD = 'dark_prismarine'
BX = 'dark_oak_log[axis=x]'
BZ = 'dark_oak_log[axis=z]'
A = 'andesite'
TILE = 'deepslate_tiles'
SLAB = 'smooth_stone_slab[type=bottom,waterlogged=false]'
N = 'stone_brick_stairs[facing=north,half=bottom,shape=straight,waterlogged=false]'
S = 'stone_brick_stairs[facing=south,half=bottom,shape=straight,waterlogged=false]'
E = 'stone_brick_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]'

# 每一角都在原纵、横枋正下，东南与西南两端退让旧廊中三列走道。
ELBOWS = ((3791, 1674, BZ), (3795, 1706, BX), (3825, 1706, BZ))


def elbow197():
    for x, z, _ in ELBOWS:
        for y, state in enumerate((BASE, POST, POST, HEAD), 70):
            yield x, y, z, AIR, state


def landings197():
    # 北三间东南短墙内的三列石路止在东屋台明，相差一格。
    for x in range(3821, 3824):
        yield x, 69, 1682, AIR, S
    # 南廊折向东屋处有两列石路。只向东上既有廊地，不开山门。
    for z in (1704, 1705):
        yield 3824, 69, z, AIR, E


def rear197():
    # 水庭东短屋的梢口保留旧两列踏跺，石肩各半格。东北墙角的横路与草带保留。
    for x in range(3808, 3812):
        yield x, 68, 1641, GRASS, BASE
    for x in (3808, 3811):
        yield x, 69, 1641, AIR, SLAB


def apply(grid, low, ox=0, oz=0):
    """核查原基层与净口，先校全表再写入，不替换同批变化。"""
    from blockstates import sid

    def need(x, y, z, state):
        k = z-oz, y-low, x-ox
        if not all(0 <= i < n for i, n in zip(k, grid.shape)):
            raise IndexError(('court197', x, y, z))
        if int(grid[k]) != sid(state):
            raise ValueError(('court197', x, y, z, int(grid[k]), state))
        return k

    for x, z, beam in ELBOWS:
        need(x, 69, z, BRICK)
        need(x, 74, z, beam)
        need(x, 75, z, TILE)
    for x in range(3821, 3824):
        need(x, 68, 1682, A)
        need(x, 69, 1683, BASE)
    for z in (1704, 1705):
        need(3824, 68, z, A)
        need(3825, 69, z, BRICK)
    for x in (3809, 3810):
        need(x, 69, 1641, N)
    changes = {}
    for plan in (elbow197, landings197, rear197):
        for x, y, z, old, new in plan():
            k = need(x, y, z, old)
            if k in changes or old == new:
                raise ValueError(('court197 duplicate', x, y, z))
            changes[k] = sid(new)
    for k, value in changes.items():
        grid[k] = value
    return len(changes)
