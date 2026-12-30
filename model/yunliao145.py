"""运料门内的北短座与门内外铺地收头。供总装在成品地形上调用 apply(A, LOW)。
原有门前石面由 earth 逐列避开建筑两格。只在植被、道路和补脚结束后合缝。
"""
from voxel import B
from blockstates import sid


def _north_frame():
    """展品3绮春园总平面图与故宫书00005462的门北分格。三跨敞作、木架瓦顶和灯具为推拟。"""
    b = B()
    # 南排不动进出旧步线，等分西东三跨。东檐止于草肩，不落柱入水。
    for x in (2068, 2072, 2076, 2080):
        for z in (3046, 3051):
            b.set(x, 69, z, 'polished_andesite')
            b.fill(x, 70, z, x, 73, z, 'stripped_dark_oak_log')
            for dx in (-1, 1):
                if 2068 < x+dx < 2080:
                    facing = 'east' if dx < 0 else 'west'
                    b.set(x+dx, 72, z, 'dark_oak_stairs[half=top,facing='+facing+']')
        b.fill(x, 74, 3046, x, 74, 3051, 'stripped_spruce_log[axis=z]')
    for z, edge, face in ((3046, 3045, 'south'), (3051, 3052, 'north')):
        b.fill(2068, 73, z, 2080, 73, z, 'stripped_dark_oak_log[axis=x]')
        b.fill(2067, 74, edge, 2081, 74, edge, 'deepslate_tile_slab[type=top]')
        b.fill(2067, 74, z, 2081, 74, z, 'stripped_spruce_log[axis=x]')
        step = 1 if face == 'south' else -1
        for j, top in enumerate((75, 76, 76)):
            v = z+j*step
            if j:
                b.fill(2067, 75, v, 2081, 75, v, 'stripped_spruce_log[axis=x]')
            tile = 'deepslate_tile_slab' if j == 1 else 'deepslate_tile_stairs[facing='+face+']'
            b.fill(2067, top, v, 2081, top, v, tile)
            for x in (2067, 2081):
                b.set(x, top, v, 'deepslate_bricks')
    b.fill(2067, 77, 3048, 2081, 77, 3049, 'deepslate_tile_slab')
    for x in (2072, 2076):
        b.set(x, 73, 3049, 'lantern[hanging=true]')
    return b.blocks


def apply(A, low, ox=0, oz=0):
    """只认旧棚与无植被的平地。校验全部旧块后再统一写入，可重复调用。"""
    from enclosure import _hanhui_west122
    old = B()
    _hanhui_west122(old)
    above = _north_frame()
    updates = {}
    def read(x, y, z):
        return int(A[z-oz, y-low, x-ox])
    def put(pt, before, after):
        cur = read(*pt)
        if cur != after:
            if cur != before:
                raise ValueError(('运料门旧构不符', pt, cur, before))
            updates[pt] = after

    if not (ox <= 2043 and oz <= 3038 and ox+A.shape[2] > 2081 and
            oz+A.shape[0] > 3052 and low <= 67 and low+A.shape[1] > 77):
        raise ValueError('运料门切片范围不足')
    air = sid('air')
    for x in range(2067, 2082):
        for z in range(3045, 3053):
            for y in range(69, 78):
                pt = x, y, z
                put(pt, sid(old.blocks.get(pt, 'air')), sid(above.get(pt, 'air')))

    # 保留穿棚中路。两侧柱脚散水与踏土地接齐，不垫高、不动旧线脚下。
    grass, earth, stone = map(sid, ('grass_block', 'packed_mud', 'andesite'))
    for x in range(2068, 2081):
        for z in range(3046, 3052):
            if z in (3046, 3051) and (x-2068) % 4 == 0:
                before = earth if x in (2072, 2076) else grass
                put((x, 68, z), before, sid('stone_bricks'))
            elif x < 2072 or x > 2076:
                put((x, 68, z), grass, stone if z in (3046, 3051) else earth)

    # Z3040 是旧自动铺地中心。只接现存石坪，墙两面各自转向南侧真门。
    paved = set(map(sid, ('gravel', 'coarse_dirt', 'smooth_stone', 'stone', 'polished_andesite',
                          'stone_bricks', 'andesite', 'packed_mud')))
    for left, z0, z1 in ((2043, 3038, 3042), (2051, 3038, 3042), (2070, 3040, 3042)):
        for x in (left, left+1):
            for z in range(z0, z1+1):
                if any(read(x, y, z) != air for y in (69, 70, 71)):
                    raise ValueError(('转角净空有变', x, z))
                if read(x, 68, z) not in paved:
                    put((x, 68, z), grass, stone if left < 2060 else earth)

    for (x, y, z), value in updates.items():
        A[z-oz, y-low, x-ox] = value
    return {'棚架':sum(y > 68 for _,y,_ in updates),
            '棚下':sum(y == 68 and z >= 3046 for _,y,z in updates),
            '接坪':sum(y == 68 and z < 3046 for _,y,z in updates)}
