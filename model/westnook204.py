"""基福堂西跨院。样011-3，南排折房与北三间之间的小间、折墙与东口。"""


def apply(A, low, ox=0, oz=0, sid=None):
    """R204。与北三间共用南侧门柱，门两格宽，外侧巷道留在西檐下。"""
    if sid is None:
        from blockstates import sid
    todo = {}

    def add(x, y, z, name, old="air"):
        key = (z - oz, y - low, x - ox)
        if not all(0 <= a < size for a, size in zip(key, A.shape)):
            raise ValueError(("R204 超出窗口", x, y, z))
        if key in todo:
            raise ValueError(("R204 重复格", x, y, z))
        v = int(A[key])
        state = sid(name)
        if v == state:
            return
        if v != sid(old):
            raise ValueError(("R204 旧位有物", x, y, z, v))
        todo[key] = state

    cap = "deepslate_tile_slab[type=bottom,waterlogged=false]"
    post = "stripped_spruce_log[axis=y]"
    plaster = "white_terracotta"
    # 小间坐西向东。以旧铺地作地面，不压南排房台明与北三间旧挑头。
    for z in range(2086, 2091):
        for x in range(1127, 1131):
            side = x in (1127, 1130)
            end = z in (2086, 2090)
            jamb = side and end or x == 1130 and z == 2087
            if jamb or end or x == 1127:
                add(x, 69, z, "smooth_stone" if jamb else "stone_bricks")
                for y in (70, 71):
                    add(x, y, z, post if jamb else plaster)
            if side or end or z == 2089:
                add(x, 72, z, "dark_oak_log[axis=z]" if side else "dark_oak_log[axis=x]")
            add(x, 73, z, "deepslate_tiles")
            if x in (1128, 1129):
                add(x, 74, z, "deepslate_tiles")
                add(x, 75, z, cap)
            else:
                add(x, 74, z, cap)
        add(1126, 73, z, cap)
        add(1131, 73, z, cap)

    # 北肩弧墙随格网折入旧西山。南山与北三间留一格滴水，西沿接墙。
    for z, first in ((2085, 1127), (2084, 1129), (2091, 1127)):
        for x in range(first, 1128 if z == 2091 else 1132):
            add(x, 69, z, "stone_bricks")
            for y in range(70, 73):
                add(x, y, z, plaster)
            add(x, 73, z, cap)
    # 东侧横线在旧北三间东北柱处收口。柱外挑头已在 Y74，勿覆盖。
    add(1142, 69, 2089, "smooth_stone")
    for y in range(70, 73):
        add(1142, y, 2089, post)
    for z in range(2089, 2092):
        add(1142, 73, z, "dark_oak_log[axis=z]")
        if z < 2091:
            add(1142, 74, z, cap)

    # 旧坡岸以上，转西接 X1126 的原有沿墙铺地。只托平四格土路边。
    for z in range(2083, 2091):
        add(1126, 68, z, "polished_andesite", "air" if z < 2087 else "grass_block[snowy=false]")
    add(1127, 68, 2083, "polished_andesite", "moss_block")

    for key, state in todo.items():
        A[key] = state
    return len(todo)
