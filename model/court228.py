"""同道堂西次间后部护墙及对台海墁。尺寸与砖材为模型取舍。"""
CASES = (('lake','同道堂',1256,2025), ('lake','同道堂戏台',1264,2055))


def plan():
    entries = {}

    def put(x, y, z, new, old='air'):
        if old == new or (x, y, z) in entries:
            raise ValueError((x, y, z))
        entries[x, y, z] = old, new

    # 图54、续表四及图56。护墙抱西山内面，后内柱至后檐，收在罩脚以北。
    for z in range(2026, 2029):
        put(1253, 71, z, 'dark_oak_planks')
        for y in range(72, 75):
            put(1253, y, z, 'stripped_spruce_log[axis=y]')
        put(1253, 75, z, 'dark_oak_log[axis=z]')

    # 西山方窗里口五尺，原下槛上缘齐平向室内收出薄板，挑深属表现性取舍。
    for z in range(2031, 2034):
        put(1253, 71, z, 'dark_oak_slab[type=top,waterlogged=false]')

    # 书00004883圈定两廊间院心，园方916记海墁。只换齐平的露天地表。
    for z in range(2041, 2051):
        for x in range(1253, 1274):
            if (z <= 2042 and 1260 <= x <= 1268) or (z >= 2049 and 1260 <= x <= 1267):
                continue
            edge = x in (1253, 1273) or z in (2041, 2050)
            put(x, 68, z, 'smooth_stone' if edge else 'stone_bricks', 'grass_block[snowy=false]')
    return entries


def apply(A, low, ox=0, oz=0, sid=None):
    if sid is None:
        from blockstates import sid
    todo = []
    for (x, y, z), (old, new) in plan().items():
        q = z-oz, y-low, x-ox
        if not all(0 <= i < n for i, n in zip(q, A.shape)):
            raise ValueError(("R228 outside window", x, y, z))
        current, target = int(A[q]), sid(new)
        if current == target:
            continue
        if current != sid(old):
            raise ValueError(("R228 baseline differs", x, y, z, current, old))
        todo.append((q, target))
    for q, target in todo:
        A[q] = target
    return len(todo)
