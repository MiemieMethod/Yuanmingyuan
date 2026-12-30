"""狮子林西院。两条横廊内折之间七格，明间阶和虹桥错开，桥西堍以南见石岸。
按 studyP 网格作局部后置。柱距让既有踏口，石形推拟，不经建岸或回填。
"""
AIR = 'air'
GRASS = 'grass_block[snowy=false]'
A = 'andesite'
P = 'polished_andesite'
BASE = 'smooth_stone'
BRICK = 'stone_bricks'
POST = 'stripped_mangrove_log[axis=y]'
BX = 'dark_oak_log[axis=x]'
BZ = 'dark_oak_log[axis=z]'
W = 'dark_oak_stairs[facing=west,half=top,shape=straight,waterlogged=false]'
E = 'dark_oak_stairs[facing=east,half=top,shape=straight,waterlogged=false]'
SLAB = 'andesite_slab[type=bottom,waterlogged=false]'
T = 'tuff'
STONE = 'stone'
STAIR = 'stone_brick_stairs[facing=west,half=bottom,shape=straight,waterlogged=false]'


def turning195():
    # 纵廊内折在南北横廊的院心侧。两根转角柱正接原有直角枋。
    # 让开西阶 Z831..833，保留两侧及明间旧轴 830、834、838。
    for z in (826, 842, 846, 850, 824, 827, 843, 847, 852):
        old = z in (826, 842, 846, 850)
        corner = z in (824, 852)

        def fit(x, y, material, bare=AIR):
            return (x, y, z, material, bare) if old else (x, y, z, bare, material)

        yield fit(4778, 70, BASE)
        for y in (71, 72, 73):
            yield fit(4778, y, POST)
        if corner:
            continue
        yield fit(4778, 74, BX, BZ)
        yield fit(4779, 73, W)
        yield fit(4781, 73, E)
        for x in (4779, 4780, 4781):
            yield fit(x, 74, BX)
        # 靠轩一端原有坐柱或斜托整面接住的，保留原构件。
        if z in (826, 827, 843, 850):
            yield fit(4782, 74, BX, BZ)


def steps195():
    # 横碧轩明间东阶平台，顺首级宽度落地，东边以两格石铺过渡。
    for z in range(836, 841):
        for x, state in ((4796, P), (4797, BASE), (4798, A)):
            yield x, 68, z, GRASS, state


# 虹桥西堍以南，叠在已有干岸上，石组间留望水口。第三段收向旧石。
ROCK = (
    (4802, 836, (A,)), (4802, 837, (T, SLAB)), (4802, 838, (STONE,)),
    (4802, 840, (SLAB,)), (4802, 841, (T,)), (4802, 842, (T, SLAB)),
    (4803, 842, (A,)), (4803, 843, (SLAB,)),
    (4804, 846, (A,)), (4805, 847, (T, STONE)),
    (4805, 848, (A,)), (4805, 849, (SLAB,)),
    (4807, 852, (SLAB,)), (4807, 853, (A,)), (4808, 853, (T, SLAB)),
    (4808, 854, (SLAB,)), (4809, 854, (A,)), (4809, 855, (T,)),
    (4810, 856, (SLAB,)),
)


def shore195():
    for x, z in ((4802, 842), (4807, 853), (4808, 854)):
        yield x, 68, z, GRASS, T
    for x, z, row in ROCK:
        for i, item in enumerate(row):
            yield x, 69+i, z, AIR, item


def apply(grid, low, ox=0, oz=0):
    """核查原基层与净口，先校全表再写入，不替换同批变化。"""
    from blockstates import sid

    def need(x, y, z, state):
        k = z-oz, y-low, x-ox
        if not all(0 <= i < n for i, n in zip(k, grid.shape)):
            raise IndexError(('lion195', x, y, z))
        if int(grid[k]) != sid(state):
            raise ValueError(('lion195', x, y, z, int(grid[k]), state))
        return k

    for z in (824, 827, 830, 834, 838, 843, 847, 852):
        need(4778, 69, z, BRICK)
    for z in (824, 852):
        need(4777, 74, z, BX)
        need(4778, 74, z, BZ)
    for z in range(836, 841):
        need(4796, 69, z, STAIR)
        need(4797, 69, z, AIR)
    changes = {}
    for plan in (turning195, steps195, shore195):
        for x, y, z, old, new in plan():
            k = need(x, y, z, old)
            if k in changes or old == new:
                raise ValueError(('lion195 duplicate', x, y, z))
            changes[k] = sid(new)
    for x, z, row in ROCK:
        if (z-oz, 68-low, x-ox) not in changes:
            need(x, 68, z, T)
    for k, value in changes.items():
        grid[k] = value
    return len(changes)
