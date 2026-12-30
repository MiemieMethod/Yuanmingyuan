"""映清斋。两肩随阶廊承檐，豁如室南直廊末小格。仅填空气。"""
CASES = [
    ('changchun', '晴望楼西阶', 4702, 1790),
    ('changchun', '映清斋南排房', 4738, 1790),
    ('changchun', '豁如室南直廊', 4647, 1765),
]


def edits208():
    along = 'dark_oak_log[axis=x]'
    across = 'dark_oak_log[axis=z]'
    # 两侧檐枋随级搭接，顶口各归本侧楼柱。北栏、南沿与级面都不动。
    for x0, dx in ((4700, 1), (4740, -1)):
        for n in range(5):
            x, y = x0 + dx*n, 75 + n
            for z in range(1789, 1792):
                yield x, y, z, 'air', across
            if n:
                for z in (1788, 1792):
                    yield x, y-1, z, 'air', along
        yield x, 79, 1792, 'air', along
    # 短格南缘，架在西墙与东侧纵枋间。两边收托，保留廊心和原夹门。
    for x in (4646, 4647, 4648):
        yield x, 74, 1765, 'air', along
    for x in (4646, 4649):
        yield x, 73, 1765, 'air', 'dark_prismarine'


def apply(grid, low, ox=0, oz=0):
    from blockstates import sid
    delta = {}
    for x, y, z, old, new in edits208():
        k = z - oz, y - low, x - ox
        if not all(0 <= i < n for i, n in zip(k, grid.shape)):
            raise IndexError(('qing208', x, y, z))
        v = int(grid[k])
        if v == sid(new):
            continue
        if v != sid(old):
            raise ValueError(('qing208', x, y, z, v, old))
        delta[k] = sid(new)
    for k, v in delta.items():
        grid[k] = v
    return len(delta)
