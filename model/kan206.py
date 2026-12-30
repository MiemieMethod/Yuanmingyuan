"""含经堂东路。只接两处廊脚、东北檐角，保留两殿、六点和排级。"""
CASES = [
    ('changchun', '看戏殿北墙与东廊折墙', 4317, 1303),
    ('changchun', '戏台东廊前两道短基', 4312, 1386),
]


def edits206():
    # 两段廊地相交处有一格低草，东西枋与南北枋在其上错开一格。
    for y, new in ((69, 'stone_bricks'), (74, 'dark_oak_log[axis=z]'),
                   (75, 'dark_prismarine'), (76, 'dark_prismarine_slab[type=bottom,waterlogged=false]')):
        yield 4317, y, 1303, 'air', new
    # 发掘图在台东画两短肋，止于廊。齐地显脚，保留柱间出入，不猜上构。
    for z in (1384, 1388):
        for x in range(4311, 4314):
            yield x, 68, z, 'stone', 'stone_bricks'


def apply(grid, low, ox=0, oz=0):
    from blockstates import sid
    delta = {}
    for x, y, z, old, new in edits206():
        k = z - oz, y - low, x - ox
        if not all(0 <= i < n for i, n in zip(k, grid.shape)):
            raise IndexError(('kan206', x, y, z))
        v = int(grid[k])
        if v == sid(new):
            continue
        if v != sid(old):
            raise ValueError(('kan206', x, y, z, v, old))
        delta[k] = sid(new)
    for k, v in delta.items():
        grid[k] = v
    return len(delta)
