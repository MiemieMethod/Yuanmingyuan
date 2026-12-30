"""茹古涵今东夹街。样023-1外侧连续单线、南横界小口与南排东梢浅框。"""
CASES = (
    ("lake", "韶景轩东夹街北段屋后短墙", 1056, 2092),
    ("lake", "韶景轩东夹街南口与外墙", 1056, 2136),
    ("lake", "东跨院南排东梢贴檐", 1046, 2138),
)


def plan():
    changes = {}
    stone, foot = "stone_bricks", "smooth_stone"
    white, column = "white_terracotta", "stripped_warped_stem[axis=y]"
    beam, tie = "dark_oak_log[axis=x]", "dark_oak_log[axis=z]"
    tiles = "deepslate_tiles"
    cap = "deepslate_tile_slab[type=bottom,waterlogged=false]"

    def put(x, y, z, name):
        key = x, y, z
        if key in changes:
            raise ValueError(("R218 重复", key))
        changes[key] = slot, name

    def wall(z, existing=False):
        if not existing:
            put(1056, 69, z, stone)
        for y in (70, 71, 72):
            put(1056, y, z, white)
        put(1056, 73, z, tiles)
        put(1056, 74, z, cap)

    # 只在三段屋的外皮一线上接山。旧石沿照用，两排间向西开敞。
    slot = 0
    for z in range(2091, 2094):
        wall(z, z != 2092)

    slot = 1
    for z in range(2121, 2124):
        wall(z, z != 2122)
    put(1052, 69, 2122, "polished_andesite_slab[type=bottom,waterlogged=false]")
    for z in range(2135, 2140):
        wall(z, z == 2135)

    # 南横界只作墙门，西接原披檐，东转至外排。南侧下一道双笔不作重门。
    put(1050, 69, 2139, stone)
    for y in (70, 71, 72):
        put(1050, y, 2139, white)
    for x in (1051, 1055):
        put(x, 69, 2139, foot)
        for y in (70, 71, 72):
            put(x, y, 2139, column)
    for x in range(1051, 1056):
        put(x, 73, 2139, beam)
        put(x, 74, 2139, tiles)
        put(x, 75, 2139, cap)
        for z in (2138, 2140):
            put(x, 74, z, cap)

    # 南横屋东端向北多一浅格，低披接旧挑檐，借东墙，西侧留两格开间。
    slot = 2
    for x in range(1044, 1049):
        for z in range(2138, 2141):
            put(x, 69, z, foot)
        for y in range(70, 74):
            if x != 1048 or y != 73:  # 旧墙檐
                put(x, y, 2138, column if x in (1044, 1047) else white)
            if x in (1044, 1047):
                put(x, y, 2141, column)
        for z in range(2138, 2142):
            if z in (2138, 2141):
                put(x, 74, z, beam)
            elif x in (1044, 1047):
                put(x, 74, z, tie)
            put(x, 75, z, tiles)
            if z >= 2139:
                put(x, 76, z, tiles if z == 2141 else cap)
        put(x, 75, 2137, cap)
    for z in range(2138, 2142):
        put(1043, 75, z, cap)
    for z in (2139, 2140):
        put(1043, 69, z, "stone_brick_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]")
    return changes


def apply(A, low, ox=0, oz=0, sid=None, phase=None):
    if sid is None:
        from blockstates import sid
    todo = []
    air = sid("air")
    for (x, y, z), (slot, name) in plan().items():
        if phase is not None and slot != phase:
            continue
        q = z-oz, y-low, x-ox
        if not all(0 <= i < n for i, n in zip(q, A.shape)):
            raise ValueError(("R218 越界", x, y, z))
        old, new = int(A[q]), sid(name)
        if old == new:
            continue
        if old != air:
            raise ValueError(("R218 原位有物", x, y, z, old))
        todo.append((q, new))
    for q, state in todo:
        A[q] = state
    return len(todo)
