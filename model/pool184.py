"""流香渚内池南口。短接有图，既有木梁下的顺岸托石及半步为推拟。"""


def apply(A, low, ox=0, oz=0, book=None):
    from blockstates import AIR, WATER, sid

    if (ox > 3482 or oz > 1618 or low > 65 or ox + A.shape[2] <= 3494
            or oz + A.shape[0] <= 1644 or low + A.shape[1] <= 71):
        raise ValueError('pool184 window')

    def get(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    def require(flag, x, y, z):
        if not flag:
            raise ValueError(('pool184 与实格不符', x, y, z, get(x, y, z)))

    # 只在两岸陆格收口。锁定三道纵梁、原桥座和最窄的十五列直水。
    for x in (3486, 3488, 3490):
        for z in range(1620, 1643):
            require(get(x, 70, z) == sid('stripped_dark_oak_log[axis=z]'), x, 70, z)
        for z in (1620, 1642):
            require(get(x, 69, z) == sid('stone_bricks'), x, 69, z)
    for x in range(3486, 3491):
        for z in range(1624, 1639):
            require(get(x, 65, z) == WATER, x, 65, z)

    plan = {}

    def put(x, y, z, old, new):
        pos = x, y, z
        require(pos not in plan and get(x, 65, z) != WATER, x, y, z)
        plan[pos] = (sid(old), sid(new))

    # 石座向河心各接一格，正对梁头的承石做整块，下面接原土。
    # 前缘仍照原岸的错位退低，不把坡脚拉直，不在水中设柱。
    for z in (1621, 1641):
        for x in range(3486, 3491):
            put(x, 67, z, 'dirt', 'tuff' if x % 2 else 'stone')
            put(x, 68, z, 'grass_block', 'andesite' if x % 2 else 'stone_bricks')
            put(x, 69, z, 'air', 'stone' if x % 2 else 'smooth_stone')

    # 从平水侧起，依三格或四格干土立面做斜收。前两肩略错开。
    rock = {'a':'andesite', 't':'tuff', 's':'stone', 'm':'mossy_cobblestone',
            'l':'andesite_slab', 'b':'stone_slab', '-':'air'}
    for x, z, head, stack in (
        (3485, 1622, 'grass_block', 'tma'),
        (3486, 1622, 'tuff', 'amst'),
        (3487, 1622, 'grass_block', 'tsal'),
        (3488, 1622, 'grass_block', 'mats'),
        (3489, 1622, 'grass_block', 'astb'),
        (3490, 1622, 'grass_block', 'tasa'),
        (3490, 1623, 'grass_block', 'sat-'),
        (3491, 1623, 'grass_block', 'mts'),
        (3485, 1640, 'grass_block', 'sat'),
        (3486, 1640, 'gravel', 'stma'),
        (3487, 1640, 'grass_block', 'taal'),
        (3488, 1640, 'gravel', 'atss'),
        (3489, 1640, 'grass_block', 'sata'),
        (3490, 1640, 'grass_block', 'asat'),
        (3488, 1639, 'grass_block', 'mta-'),
        (3489, 1639, 'grass_block', 'asml'),
        (3490, 1639, 'grass_block', 'tss-'),
        (3491, 1639, 'grass_block', 'mat'),
    ):
        for i, code in enumerate(stack):
            put(x, 65+i, z, head if i == len(stack)-1 else 'dirt', rock[code])

    # 岸路低处就原整级错落加半步，桥上和山嘴旧阶一律不动。
    for x, y, z, ground in (
        (3482, 67, 1621, 'grass_block'), (3484, 68, 1621, 'grass_block'),
        (3483, 67, 1641, 'tuff'),        (3484, 68, 1642, 'stone'),
        (3492, 68, 1621, 'grass_block'), (3494, 67, 1621, 'grass_block'),
        (3492, 68, 1642, 'mossy_cobblestone'), (3494, 67, 1641, 'tuff'),
    ):
        if ground == 'grass_block':
            put(x, y-1, z, ground, 'andesite')
        else:
            require(get(x, y-1, z) == sid(ground), x, y-1, z)
        put(x, y, z, 'air', 'andesite_slab')

    changes = [(p, old, new) for p, (old, new) in sorted(plan.items()) if old != new]
    if all(get(*p) == new for p, _, new in changes):
        return 0
    for p, old, _ in changes:
        require(get(*p) == old, *p)
    for (x, y, z), _, t in changes:
        A[z-oz, y-low, x-ox] = t
        if book is not None:
            book.append([x, y, z, int(t)])
    return len(changes)
