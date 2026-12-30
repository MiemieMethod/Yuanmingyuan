"""狮子林虹桥两面梯栏与清淑斋南台。只在合成末段写入。"""
CASES = [('changchun', '清淑斋南台两端短座与前栏', 4840, 845)]
CAP = 'polished_diorite_slab[type=bottom,waterlogged=false]'
SILL = 'polished_diorite'
SEATS = (4827, 4828, 4829, 4830, 4850, 4851, 4852, 4853)
LIPS = ((4797, 69), (4800, 70), (4804, 71), (4818, 70), (4821, 69))
POSTS = (4826, 4828, 4831, 4833, 4835, 4838, 4840, 4842, 4845, 4847, 4851)


def old_rail(x):
    # 沿用冻结底原先的栏板朝向，不接满原有偏东阶口。
    east = 'none' if x == 4847 else 'low'
    north = 'low' if x == 4826 else 'none'
    west = 'none' if x in (4826, 4851) else 'low'
    up = 'true' if x in (4826, 4847, 4851) else 'false'
    return (f'diorite_wall[east={east},north={north},south=none,'
            f'up={up},waterlogged=false,west={west}]')


def edits204():
    # 对照图7，按原坡折接住桥两面梯栏。只在坎肩收束，不动券和题额。
    for z in (829, 835):
        for x, y in LIPS:
            yield x, y, z, old_rail(4828), SILL
            yield x, y + 1, z, 'air', SILL
            if x == 4804:
                yield x, y + 2, z, 'air', CAP
            # 高一段的栏板原在升阶处收头。东堍最外转折直接抵原望柱。
            if x != 4821:
                right = x < 4809
                yield x + (1 if right else -1), y + 1, z, old_rail(4851 if right else 4847), old_rail(4828)
    # 斋前外廊两个端间下各露一段浅座。只取下层，不摆设上面的深色器。
    for x in SEATS:
        yield x, 71, 841, 'air', CAP
    # 册588图7。画中台栏西段十柱，隔阶向东取树前可见的一柱。
    for x in POSTS:
        yield x, 71, 850, old_rail(x), SILL
        yield x, 72, 850, 'air', CAP


def apply(grid, low, ox=0, oz=0):
    from blockstates import sid

    def at(x, y, z):
        k = (z - oz, y - low, x - ox)
        if not all(0 <= i < n for i, n in zip(k, grid.shape)):
            raise IndexError(('hong204', x, y, z))
        return k

    for x, y in LIPS:
        for z in (829, 835):
            if int(grid[at(x, y - 1, z)]) != sid('smooth_stone'):
                raise ValueError(('hong204 bridge', x, z))
    for x in SEATS:
        if int(grid[at(x, 70, 841)]) != sid('smooth_stone'):
            raise ValueError(('hong204 terrace', x))
    for x in POSTS:
        if int(grid[at(x, 70, 850)]) != sid('smooth_stone'):
            raise ValueError(('hong204 edge', x))
    delta = {}
    for x, y, z, old, new in edits204():
        k = at(x, y, z)
        val = int(grid[k])
        if val == sid(new):
            continue
        if val != sid(old):
            raise ValueError(('hong204', x, y, z, val, old))
        delta[k] = sid(new)
    for k, v in delta.items():
        grid[k] = v
    return len(delta)
