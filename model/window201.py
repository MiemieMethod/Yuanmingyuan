"""小有天园两景。仅做内壁转色、瀑痕下的旱石脚。"""
AIR = 'air'
GRASS = 'grass_block[snowy=false]'
TUFF = 'tuff'
ROCK = 'andesite'
SLAB = 'andesite_slab[type=bottom,waterlogged=false]'
WALL = 'white_terracotta'
MIST = 'light_gray_concrete'
LAKE = 'clay'
HILL = 'cyan_terracotta'


def changes201():
    # 石窗内凹折，北、东面都还有原粉墙。仅衔接内侧墙画，不给院外上色。
    for y, tone in enumerate((LAKE, HILL, MIST), 71):
        yield 3814, y, 1701, WALL, tone
    # 西峰下原先有一孔露草，玻璃只作流痕。保持既有岩檐、洞身、玻璃和水面。
    for x, z, base in ((3808, 1683, TUFF), (3808, 1684, ROCK),
                       (3809, 1682, TUFF), (3809, 1683, ROCK)):
        yield x, 68, z, GRASS, base
    yield 3809, 69, 1683, AIR, TUFF
    for x, z in ((3809, 1682), (3810, 1683), (3808, 1685)):
        yield x, 69, z, AIR, SLAB


def apply(grid, low, ox=0, oz=0):
    from blockstates import sid

    def index(x, y, z):
        pos = (z-oz, y-low, x-ox)
        if not all(0 <= k < size for k, size in zip(pos, grid.shape)):
            raise IndexError(pos)
        return pos

    def expect(x, y, z, block):
        pos = index(x, y, z)
        if int(grid[pos]) != sid(block):
            raise ValueError(('window201', x, y, z, block, int(grid[pos])))
        return pos

    for y in range(71, 74):
        expect(3814, y, 1700, WALL)
        expect(3815, y, 1701, WALL)
    expect(3810, 68, 1683, ROCK)
    expect(3808, 68, 1685, ROCK)
    expect(3808, 69, 1684, TUFF)
    expect(3813, 72, 1700, HILL)
    expect(3813, 73, 1700, MIST)
    edits = {}
    for x, y, z, original, target in changes201():
        if int(grid[index(x, y, z)]) == sid(target):
            continue
        edits[expect(x, y, z, original)] = sid(target)
    for pos, value in edits.items():
        grid[pos] = value
    return len(edits)
