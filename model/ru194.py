"""如园墙外。横屋西出、夹道抵楼、楼南留隙据准底，柱础、挑头与台沿做法推拟。
只在 ruofan186 后按 studyP 实格复核写入，不走建岸，不切宫墙，不续旧复道。
"""
AIR = 'air'
GRASS = 'grass_block[snowy=false]'
A = 'andesite'
P = 'polished_andesite'
BASE = 'smooth_stone'
BRICK = 'stone_bricks'
POST = 'stripped_mangrove_log[axis=y]'
END = 'stripped_dark_oak_log[axis=y]'
BEAM = 'dark_oak_log[axis=z]'
CAP = 'deepslate_tiles'
PLASTER = 'white_terracotta'
SLAB = 'smooth_stone_slab[type=bottom,waterlogged=false]'


def north194():
    # 横屋西山比西墙出四格。只顺西柱接回现有石坪，口内仍净三格。
    yield 4715, 68, 2225, GRASS, A
    yield 4716, 68, 2225, GRASS, P
    for x in (4716, 4723, 4729, 4736):
        yield x, 69, 2224, POST, P
    # 西墙的滴瓦原夹在柱头下。顺原暗柱接石脚，瓦端止于出檐下。
    for y in range(70, 74):
        yield 4720, y, 2224, CAP if y == 73 else PLASTER, END
    # 两个接头分别在跨内、山柱上，贴原南枋各挑一格，不封檐下空隙。
    for x in (4720, 4736):
        yield x, 75, 2225, AIR, BEAM


def south194():
    # 楼南两端已有半砖，沿原条石转角接侧面。中央不添踏级，留街隙。
    for x in (4719, 4737):
        for z in (2316, 2317):
            yield x, 69, z, AIR, SLAB


def apply(grid, low, ox=0, oz=0):
    """全部前置条件通过后再写，返回实差格数。"""
    from blockstates import sid

    def pos(x, y, z):
        k = z-oz, y-low, x-ox
        if not all(0 <= i < n for i, n in zip(k, grid.shape)):
            raise IndexError(('ru194', x, y, z))
        return k

    def need(x, y, z, state):
        k = pos(x, y, z)
        if int(grid[k]) != sid(state):
            raise ValueError(('ru194', x, y, z, int(grid[k]), state))
        return k

    need(4720, 69, 2224, BRICK)
    need(4720, 74, 2224, END)
    for x in (4717, 4718, 4719):
        need(x, 68, 2224, P)
        for y in (69, 70, 71):
            need(x, y, 2224, AIR)
    for x, inner in ((4719, 4720), (4737, 4736)):
        need(x, 69, 2315, SLAB)
        need(inner, 69, 2317, SLAB)
        need(inner, 75, 2224, 'dark_oak_planks')
        for z in (2316, 2317):
            need(x, 68, z, BASE)
            need(x, 70, z, AIR)
    changes = {}
    for plan in (north194, south194):
        for x, y, z, old, new in plan():
            k = need(x, y, z, old)
            if k in changes or old == new:
                raise ValueError(('ru194 duplicate', x, y, z))
            changes[k] = sid(new)
    for k, value in changes.items():
        grid[k] = value
    return len(changes)
