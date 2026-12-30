"""天然图画五福堂两耳院。补廊柱间短墙和房南外墙，保留两旁石阶。"""

CASES = (('lake', '五福堂西耳院廊口与南墙', 1608, 1794),
         ('lake', '五福堂东耳院廊口与南墙', 1672, 1794))


def plan():
    stone = 'stone_bricks'
    plaster = 'white_terracotta'
    head = 'deepslate_tiles'
    ridge = 'deepslate_tile_slab[type=bottom,waterlogged=false]'
    log = 'cherry_log[axis=y]'
    leaf = 'cherry_leaves[distance=7,persistent=true,waterlogged=false]'
    changes = {}

    def put(x, y, z, after, before='air'):
        if (x, y, z) in changes:
            raise AssertionError((x, y, z))
        changes[x, y, z] = before, after

    for s in (-1, 1):
        # 图49两处缺口各对旧踏跺。柱上旧枋兼作过梁，紧靠正身的高台仍通。
        for i in (22, 23, 24, 25, 26, 28, 32, 34, 35):
            x = 1640 + s*i
            put(x, 70, 1794, stone)
            for y in range(71, 74):
                put(x, y, 1794, 'stripped_spruce_log[axis=y]' if i in (28, 32) else plaster)

        # 南折沿耳房明台外沿收至正身角柱。画面东侧见帽，西侧依图49推排。
        for i in range(19, 35):
            x = 1640 + s*i
            for y, mat in enumerate((stone, plaster, plaster, head, ridge), start=71):
                before = 'air'
                if x == 1674 and y >= 74 or x == 1673 and y == 75:
                    before = log
                elif x in (1672, 1673) and y == 74 or x in (1671, 1672) and y == 75:
                    before = leaf
                put(x, y, 1809, mat, before)

    # 既有花木枝穿墙帽、檐梁和瓦面，截至墙外。原干 X1676 Z1808 不动。
    put(1675, 74, 1808, head, log)
    put(1675, 75, 1808, ridge, log)
    put(1673, 77, 1807, 'dark_oak_log[axis=z]', log)
    put(1673, 78, 1807, head, log)
    for z, levels in ((1807, (76, 77)), (1808, (74, 75, 76))):
        for y in levels:
            put(1674, y, z, 'air', log)
    for x, y, z in ((1672, 77, 1805), (1672, 77, 1806), (1672, 77, 1807),
                    (1674, 77, 1806), (1674, 75, 1807), (1674, 77, 1808),
                    (1671, 76, 1809), (1672, 76, 1809), (1672, 77, 1809),
                    (1673, 76, 1809), (1673, 77, 1809), (1674, 76, 1809)):
        put(x, y, z, 'air', leaf)
    return changes


def apply(A, low, ox=0, oz=0, sid=None):
    if sid is None:
        from blockstates import sid
    todo = []
    for (x, y, z), (old, new) in plan().items():
        q = z-oz, y-low, x-ox
        if not all(0 <= i < n for i, n in zip(q, A.shape)):
            raise ValueError(("R220 越界", x, y, z))
        current, target = int(A[q]), sid(new)
        if current == target:
            continue
        if current != sid(old):
            raise ValueError(("R220 原格已改", x, y, z, current, old))
        todo.append((q, target))
    for q, target in todo:
        A[q] = target
    return len(todo)
