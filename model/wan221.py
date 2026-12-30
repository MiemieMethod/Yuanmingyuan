"""万方安和。万四、万五补梁下支承，万六接长堤南折与东岸。"""
CASES = (('lake', '山高水长北船坞东口过水桥', 662, 1668),
         ('lake', '十字亭西小桥', 726, 1825),
         ('lake', '十字亭东三孔板桥', 855, 1811))


def plan():
    air = 'air'
    water = 'water[level=0]'
    wood = 'spruce_planks'
    beam = 'dark_oak_log[axis=x]'
    cap = 'dark_oak_log[axis=z]'
    pile = 'spruce_log[axis=y]'
    stone = 'stone_bricks'
    grass = 'grass_block[snowy=false]'
    step = 'spruce_slab[type=bottom,waterlogged=false]'
    post = 'stripped_mangrove_log[axis=y]'
    rail = 'mangrove_fence[east=true,north=false,south=false,waterlogged=false,west=true]'
    changes = {}

    def put(x, y, z, new, old=air):
        if (x, y, z) in changes or old == new:
            raise ValueError((x, y, z))
        changes[x, y, z] = old, new

    def upright(x, z, top):
        for y in range(64, top+1):
            put(x, y, z, pile, water if y <= 65 else air)

    # 万四。八根遗桩是数量依据，二排各四及横枕标高依现梁推拟。
    for z in (1665, 1671):
        for x in (660, 661, 663, 664):
            upright(x, z, 68)
        for x in range(660, 665):
            put(x, 69, z, beam)

    # 万五。保留现铺面、台石和两边低槛。只补两排木托，留中孔。
    for x in (723, 728):
        for z in (1824, 1826):
            upright(x, z, 66)
        for z in range(1823, 1828):
            put(x, 67, z, cap)

    # 万六。沿十字亭东伸地至对岸，向东跨过南北水道，非向南跨主河。
    # 西头现有高岸；东头两级低滩。全部按原床落脚，水中只加两对木柱。
    for x in (851, 859):
        for z in (1810, 1812):
            upright(x, z, 68)
        for z in range(1809, 1814):
            put(x, 69, z, cap)

    for x in (843, 844):
        for z in range(1809, 1814):
            if z == 1813:  # 枕木外挑一格承靠水侧栏
                put(x, 68, z, cap)
            else:
                old = {(843, 1812): 'moss_block', (844, 1809): 'tuff',
                       (844, 1812): 'gravel'}.get((x, z), grass)
                put(x, 68, z, stone, old)
    for x in (866, 867, 868):
        for z in range(1809, 1814):
            if x != 868 or z <= 1810:
                put(x, 67, z, stone)
            put(x, 68, z, cap if x == 866 else stone)
    for z in (1810, 1811, 1812):
        put(869, 68, z, stone)
    for z in (1811, 1812):
        put(870, 68, z, 'stone_brick_stairs[facing=west,half=bottom,shape=straight,waterlogged=false]',
            grass if z == 1811 else air)

    # 两边坡板由半级起伏。中央跨收为三格木板，不穿栏。下枋接横枕。
    def level(x):
        return min(72, 69 + min(x-844, 866-x)*0.5)

    for x in range(845, 866):
        high = level(x)
        y = int(high)-1
        narrow = 852 <= x <= 858
        for z in range(1810, 1813):
            if z != 1811:
                put(x, y-1, z, cap if x in (851, 859) else beam)
                if x in (846, 848, 850, 860, 862, 864):
                    put(x, y-2, z, beam)
            put(x, y, z, wood if z == 1811 or high % 1 else beam)
            if high % 1:
                put(x, y+1, z, step)
        if narrow:
            continue
        if x in (851, 859):
            put(x, y-1, 1811, cap)
        for z in (1809, 1813):
            put(x, y, z, beam)
            if x in (851, 859):
                put(x, y-1, z, cap)
            if high % 1:
                put(x, y+1, z, post)

    for x in (*range(843, 852), *range(859, 868)):
        h = int(level(x) + 0.5) if 845 <= x <= 865 else 69
        for z in (1809, 1813):
            if x % 2:
                put(x, h, z, post)
                if x in (843, 851, 859, 867):
                    put(x, h+1, z, step)
            else:
                put(x, h, z, rail)
    return changes


def apply(A, low, ox=0, oz=0, sid=None):
    if sid is None:
        from blockstates import sid
    todo = []
    for (x, y, z), (old, new) in plan().items():
        q = z-oz, y-low, x-ox
        if not all(0 <= i < n for i, n in zip(q, A.shape)):
            raise ValueError(('R221 outside grid', x, y, z))
        current, target = int(A[q]), sid(new)
        if current == target:
            continue
        if current != sid(old):
            raise ValueError(('R221 baseline differs', x, y, z, current, old))
        todo.append((q, target))
    for q, target in todo:
        A[q] = target
    return len(todo)
