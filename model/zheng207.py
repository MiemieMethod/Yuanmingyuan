"""R207 玉玲珑馆正谊明道。只在东尽间前廊的外接处修补石级和檐下短接。"""
CASES = [('changchun', '正谊明道东山接廊', 4633, 1589)]
LOWER = '[type=bottom,waterlogged=false]'


def edits207():
    # 横向接到原廊，顺向两端各退一级，留足北端原柱。
    for z, face in ((1587, 'south'), (1591, 'north')):
        yield 4633, 69, z, 'air', f'stone_brick_stairs[facing={face},half=bottom,shape=straight,waterlogged=false]'
    for z in (1588, 1589, 1590):
        yield 4633, 69, z, 'air', 'stone_bricks'
    for z in (1589, 1590):
        yield 4633, 70, z, 'air', 'smooth_quartz_slab' + LOWER
    # 两端的横木在殿柱与廊枋之间承檐。下沿接回廊现有半瓦，不另起高脊。
    for z in (1587, 1590):
        for x in (4632, 4633):
            yield x, 74, z, 'air', 'dark_oak_log[axis=x]'
    for z in range(1587, 1591):
        yield 4632, 75, z, 'air', 'deepslate_tiles'
        yield 4632, 76, z, 'air', 'deepslate_tile_slab' + LOWER


def apply(grid, low, ox=0, oz=0):
    from blockstates import sid
    delta = {}
    for x, y, z, old, new in edits207():
        k = z - oz, y - low, x - ox
        if not all(0 <= i < n for i, n in zip(k, grid.shape)):
            raise IndexError(('zheng207', x, y, z))
        v = int(grid[k])
        if v == sid(new):
            continue
        if v != sid(old):
            raise ValueError(('zheng207', x, y, z, v, old))
        delta[k] = sid(new)
    for k, v in delta.items():
        grid[k] = v
    return len(delta)
