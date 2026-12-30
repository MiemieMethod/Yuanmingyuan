"""R194 万方安和东北值院，按晚图两角小框收进南垣。
东角低盖取绢、水粉两本的共相。西部以短隔分出两格，留西山下两格净宽。
不扩值房，不把拟添盖签当成竣工，不动原桥、门、院外地势。
"""


def apply(A, low, ox=0, oz=0, sid=None):
    if sid is None:
        from blockstates import sid
    if not (ox <= 836 and ox + A.shape[2] > 856 and oz <= 1521 and
            oz + A.shape[0] > 1528 and low <= 68 and low + A.shape[1] > 74):
        raise ValueError('R194 值院局部窗不足')

    def read(x, y, z):
        return int(A[z - oz, y - low, x - ox])

    edge = 'smooth_stone'
    wood = 'stripped_spruce_log[axis=y]'
    cross = 'dark_oak_log[axis=x]'
    spine = 'dark_oak_log[axis=z]'
    tile = 'deepslate_tiles'
    cap = 'deepslate_tile_slab[type=bottom,waterlogged=false]'
    changes = []

    def put(x, y, z, new, was='air'):
        val, old = sid(new), read(x, y, z)
        if old == val:
            return
        if old != sid(was):
            raise ValueError(('R194 现场有变', x, y, z, old, was))
        changes.append((x, y, z, val))

    def post(x, z):
        put(x, 69, z, edge)
        for y in (70, 71):
            put(x, y, z, wood)

    def panel(x, z):
        put(x, 69, z, 'stone_bricks')
        for y in (70, 71):
            put(x, y, z, 'white_terracotta')

    for x, z in ((836, 1521), (836, 1524), (841, 1528), (856, 1524), (855, 1528)):
        if read(x, 71, z) != sid('white_terracotta'):
            raise ValueError('R194 缺原院界')
    if read(839, 69, 1521) != sid(edge):
        raise ValueError('R194 西山台边有变')

    # 就地接平，保留原石脚与西巷的两处露石。
    for z in range(1521, 1528):
        for x in (range(837, 839) if z < 1524 else (837, 838, 839, 840, 841, 852, 853, 854, 855)):
            if (x, z) not in ((837, 1524), (838, 1526)):
                put(x, 68, z, 'polished_andesite', 'grass_block')

    # 西南小框及西夹道横线。短隔收至台角，两处穿行均留净高三。
    for x, z in ((839, 1524), (841, 1524), (841, 1527)):
        post(x, z)
    for y in (70, 71):
        put(839, y, 1521, wood)
    panel(840, 1524)
    for z, stop in ((1521, 839), (1524, 841)):
        for x in range(837, stop + 1):
            put(x, 72, z, cross)
            if x != 837:
                put(x, 73, z, cap)
    for z in range(1525, 1528):
        put(841, 72, z, spine)
        if z != 1527:
            put(841, 73, z, cap)

    # 东角借原南、东两墙，低盖向西出檐一格，北面隔向值房前台。
    for z in (1524, 1527):
        for x in (852, 855):
            post(x, z)
        for x in range(851, 856):
            put(x, 72, z, cross)
    for x in (853, 854):
        panel(x, 1524)
    for z in (1525, 1526):
        for x in (852, 855):
            put(x, 72, z, spine)
        for x in range(852, 856):
            put(x, 74, z, tile)
    for z in range(1524, 1528):
        if z != 1527:
            put(851, 73, z, cap)
        for x in range(852, 856):
            put(x, 73, z, tile, cap if x == 855 or z == 1527 else 'air')

    for x, y, z, val in changes:
        A[z - oz, y - low, x - ox] = val
    return len(changes)
