"""长春园第67版。只在两个小框内校对原格，保留旧廊、岸坡与月台檐下通口。"""

STONE = 'stone_bricks'
BASE = 'smooth_stone'
GRASS = 'grass_block[snowy=false]'
TREAD = 'smooth_stone_slab[type=bottom,waterlogged=false]'
TIMBER = 'stripped_mangrove_log[axis=y]'
CAP = 'dark_prismarine'
BEAM_X = 'dark_oak_log[axis=x]'
BEAM_Z = 'dark_oak_log[axis=z]'
TILE = 'deepslate_tiles'
EAVE = 'deepslate_tile_slab[type=bottom,waterlogged=false]'
OAK = 'dark_oak_planks'
HALF = 'dark_oak_slab[type=bottom,waterlogged=false]'
LAMP = 'lantern[hanging=true,waterlogged=false]'


def south_court():
    """样070-1及准底的南折格，窄段借旧廊柱，宽段向东。只试作敞廊。"""
    # 新台高一格，沿旧台基收边。门外原石面在 X4708..4712，不改。
    for z in range(1605, 1626):
        east = 4700 if z < 1616 else 4705
        for x in range(4695, east + 1):
            rim = x == east or z == 1625 or (z == 1616 and x > 4700)
            yield x, 68, z, GRASS, STONE
            yield x, 69, z, 'air', BASE if rim else 'polished_andesite'
    # 一处朝院，一处转向北面。用半踏分解新旧两层相差的一格。
    for x, z in [(4701, z) for z in (1609, 1610, 1611)] + [(x, 1615) for x in (4701, 4702, 4703)]:
        yield x, 68, z, GRASS, 'andesite'
        yield x, 69, z, 'air', TREAD
    # 南界及折返短笔也可能叠合岸线，仅以石边表示，不筑高墙，不外扩岸脚。
    for x, z in ([(x, 1625) for x in range(4706, 4716)] +
                 [(4715, 1624), (4716, 1624), (4716, 1623)] +
                 [(4717, z) for z in range(1605, 1624)]):
        yield x, 68, z, GRASS, 'andesite'
        if z == 1625:
            yield x, 69, z, 'air', TREAD

    # X4694 的原柱、梁和 X4695 的旧滴水不动。局部柱网顺旧横梁对缝。
    posts = {4698: (1607, 1613, 1619, 1625),
             4700: (1605, 1607, 1613, 1616),
             4703: (1619, 1625), 4705: (1616, 1619, 1625)}
    for x, rows in posts.items():
        for z in rows:
            for y, block in enumerate((BASE, TIMBER, TIMBER, CAP), 70):
                yield x, y, z, 'air', block
    # 矮坐槛只占两段边跨。转角和两处出阶留空。
    for x, z in ([(x, 1625) for x in range(4699, 4703)] +
                 [(4705, z) for z in range(1620, 1625)]):
        yield x, 70, z, 'air', HALF
    # 梁按面相接，北止旧墙南面。转角横梁将两段屋架拉在一起。
    for z in range(1605, 1626):
        east = 4700 if z < 1616 else 4705
        for x in range(4695, east + 1):
            if z in (1605, 1607, 1613, 1616, 1619, 1625):
                yield x, 74, z, 'air', BEAM_X
            elif x in (4698, east) or (x == 4703 and z > 1619):
                yield x, 74, z, 'air', BEAM_Z
    for x, z in ((4696, 1607), (4701, 1619), (4696, 1625)):
        yield x, 73, z, 'air', LAMP

    # 两个坡面按高点相接，南段横脊从纵脊折向东。每个脊位下满铺，不留斜角虚接。
    for z in range(1605, 1627):
        for x in range(4695, 4707):
            level = 0
            if x <= 4701:
                level = min(1 + min(x-4695, 4701-x), 4, 1627-z)
            if z >= 1615 and x >= 4698:
                pitch = (1, 2, 2, 3, 3, 4, 5, 4, 3, 3, 2, 1)[z-1615]
                level = max(level, min(pitch, 4707-x))
            if not level or x == 4695 or (x == 4706 and z in (1615, 1626)):
                continue
            for k in range((level+1)//2):
                yield x, 75+k, z, 'air', TILE if level >= 2*k+2 else EAVE


def _rail(east=True, west=True):
    return ('dark_oak_fence[east=' + str(east).lower() +
            ',north=false,south=false,waterlogged=false,west=' + str(west).lower() + ']')


def terrace():
    """样076-3，巡杖栏止于原外檐柱前。Z750檐下与两廊口不封。"""
    # 旧 court 的让路清空范围伸到了台肩。原栏端为单向连接，回补后改为两向。
    for sign, nodes in ((-1, (11, 13, 16, 19)), (1, (11, 14, 17, 19))):
        for k in range(12, 20):
            x = 4212 + sign*k
            old = 'air' if k > 16 else (_rail(sign < 0, sign > 0) if k == 16 else _rail())
            new = OAK if k in nodes else _rail()
            if old != new:
                yield x, 74, 752, old, new
        # 正阶端点落在两条石帮的北头。七格踏道、两角和侧边原栏均保留。
        for k in range(4, 11):
            x = 4212 + sign*k
            old_post, new_post = k in (5, 8), k in (4, 6, 9)
            old = OAK if old_post else ('air' if k == 4 else _rail())
            new = OAK if new_post else _rail()
            if old != new:
                yield x, 74, 757, old, new
            if old_post != new_post:
                yield x, 75, 757, HALF if old_post else 'air', HALF if new_post else 'air'


def apply(A, low, part, ox=0, oz=0):
    """只接受该处原态，先完整校验，再写入内存格。"""
    from blockstates import sid
    edits = {}
    for x, y, z, before, after in {'court': south_court, 'rail': terrace}[part]():
        key = z-oz, y-low, x-ox
        if not all(0 <= j < n for j, n in zip(key, A.shape)):
            raise ValueError(('yu192 bounds', x, y, z))
        if key in edits or int(A[key]) != sid(before) or sid(after) == sid(before):
            raise ValueError(('yu192 mismatch', x, y, z, int(A[key]), before, after))
        edits[key] = sid(after)
    for key, val in edits.items():
        A[key] = val
    return len(edits)
