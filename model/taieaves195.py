"""平湖秋月桥东。只收台脚与接墙横屋的山面、卷檐，保留偏门和四格横路。"""

PANES = [('north', '桥东登临台', 2661, 730),
         ('north', '登临台东两间屋', 2692, 740)]


def plan():
    cells = {}
    step = 'andesite_slab[type=bottom,waterlogged=false]'
    cap = 'deepslate_tile_slab[type=bottom,waterlogged=false]'
    beam = 'dark_oak_log[axis=z]'

    def put(x, y, z, after, before='air'):
        assert (x, y, z) not in cells and before != after
        cells[x, y, z] = before, after

    # 台东向南转折处以错台石趾归到原通长石带。Z731–734原有横路全宽留出。
    for x in (2671, 2672, 2673, 2674):
        put(x, 68, 730, 'andesite' if x % 2 else 'tuff', 'grass_block[snowy=false]')
    for x, lo, stones in (
        (2673, 71, ('tuff', step)),
        (2674, 71, ('andesite',)),
        (2675, 69, ('tuff', 'andesite', step)),
        (2676, 69, ('andesite', step)),
    ):
        for i, stone in enumerate(stones):
            put(x, lo + i, 730, stone)

    # 两间横屋，沿原有柱础之间补齐条基。保留九柱及南面西门、东窗的朝向。
    for x in (2680, 2690):
        for z in (738, 739, 740, 742):
            put(x, 68, z, 'stone_bricks', 'grass_block[snowy=false]')

    # 绢本可见东山上白下灰、东窗前檐端有收头。贴面止于既有压沿，
    # 不侵东侧树前小径。西面只收折墙末端，不把墙伸到偏门里。
    for z in range(737, 744):
        for y, mat in enumerate(('polished_andesite', 'andesite',
                                 'white_terracotta', 'white_terracotta', 'white_terracotta'), 70):
            put(2691, y, z, mat)
    put(2679, 74, 741, 'white_terracotta', cap)

    # 端部卷边下原有一格气隙，接山枋和灰瓦，檐梢用暗边。
    # 两侧端枋正贴原两山梁，不另起屋面。中段按两跨加顺檩，止于梁侧。
    for x in (2679, 2691):
        for z in range(736, 745):
            put(x, 75, z, 'polished_deepslate' if z in (736, 744) else beam)
        put(x, 76, 740, 'deepslate_tiles')
    for x in (2681, 2682, 2683, 2684, 2686, 2687, 2688, 2689):
        put(x, 75, 739, 'dark_oak_log[axis=x]')
    return cells


def apply(A, low, book=None, ox=0, oz=0, *, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    changes = []
    for (x, y, z), (expected, material) in plan().items():
        old = int(A[z-oz, y-low, x-ox])
        new = int(resolve(material))
        if old == new:
            continue
        if old != resolve(expected):
            raise ValueError(('桥东台脚或两间屋原格不合', x, y, z, old, expected))
        changes.append([x, y, z, old, new])
    for x, y, z, _, new in changes:
        A[z-oz, y-low, x-ox] = new
    if book is not None:
        book.extend(changes)
    return len(changes)
