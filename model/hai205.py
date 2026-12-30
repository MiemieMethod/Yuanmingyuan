"""海岳开襟，接石脚、两圈踏口和西桥原有梯栏。只在合成末段执行。"""
AXES = ((1, 0), (-1, 0), (0, 1), (0, -1))
BEDS = (
    (3682, 76, 1220), (3687, 76, 1213), (3701, 78, 1201), (3705, 79, 1201),
    (3761, 76, 1201), (3765, 76, 1198), (3767, 79, 1209), (3769, 77, 1205),
    (3772, 77, 1209), (3772, 77, 1211), (3783, 76, 1224),
    (3680, 77, 1267), (3683, 77, 1268), (3696, 76, 1287),
    (3707, 76, 1293), (3708, 76, 1286),
)
LIPS = ((3521, 70), (3529, 71), (3546, 73), (3558, 74), (3613, 72), (3621, 71))
CAP = 'smooth_quartz_slab[type=bottom,waterlogged=false]'
KEY = 'chiseled_quartz_block'
HALF = 'andesite_slab[type=bottom,waterlogged=false]'
STONE = 'polished_diorite'
CASES = [
    ('changchun', name, x, z)
    for name, centers in (
        ('海岳开襟圆台四隅', ((3694, 1210), (3772, 1211), (3694, 1280))),
        ('海岳开襟双层圆台', tuple((3736 + dx * 74, 1244 + dz * 74) for dx, dz in AXES)),
        ('流香渚至海岳开襟大桥', ((3530, 1244), (3558, 1244), (3620, 1244))),
    ) for x, z in centers
]


def shoulders():
    for dx, dz in AXES:
        for r, y in ((69, 76), (79, 72)):
            for t in (-11, 11):
                yield 3736 + r * dx - t * dz, y, 1244 + r * dz + t * dx


def rail(side=0):
    # +1 东上坡首端断西臂，-1 西上坡首端断东臂。参数为升高方向。
    east, west = ('none' if side < 0 else 'low'), ('none' if side > 0 else 'low')
    up = 'true' if side else 'false'
    return (f'diorite_wall[east={east},north=none,south=none,up={up},'
            f'waterlogged=false,west={west}]')


def edits205():
    # 峰石原脚下已有半石，只补上半格。石眼、叶下与挑口不填。
    for x, y, z in BEDS:
        yield x, y, z, HALF, 'andesite'
    # 每个折角连接原望柱和原横栏。止于原台沿上方，不动圆壁。
    for x, y, z in shoulders():
        yield x, y, z, 'air', KEY
        yield x, y + 1, z, 'air', CAP
    # 西引桥为既有晚期方案。只接高岸收臂且低岸无望柱的六处。
    for z in (1239, 1249):
        for x, y in LIPS:
            d = 1 if x < 3576 else -1
            yield x, y, z, rail(), STONE
            yield x, y + 1, z, 'air', STONE
            yield x + d, y + 1, z, rail(d), rail()


def apply(grid, low, ox=0, oz=0):
    from blockstates import sid
    delta = {}
    for x, y, z, old, new in edits205():
        k = z - oz, y - low, x - ox
        if not all(0 <= i < n for i, n in zip(k, grid.shape)):
            raise IndexError(('hai205', x, y, z))
        v = int(grid[k])
        if v == sid(new):
            continue
        if v != sid(old):
            raise ValueError(('hai205', x, y, z, v, old))
        delta[k] = sid(new)
    for k, v in delta.items():
        grid[k] = v
    return len(delta)
