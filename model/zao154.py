"""藻园进水闸。保留旧券、原浅肩及外路，只整理朝南的东水边与中槽。
两肩外张见样043-2、1196和1203。水深、东肩退距及下岸露石为模型推拟。
"""

# 以世界 Z 递增（内至外）列出每排下层水的左右限。两端与既有深水重叠。
# 北端顺原西弯偏西展开，不改两侧原有浅底。
_THROAT = (
    (330, 334), (315, 334), (317, 334), (319, 334), (321, 334),
    (323, 334), (325, 334), (326, 334), (327, 334), (328, 334), (329, 334)
) + ((330, 334),) * 22 + (
    (329, 334), (329, 335), (328, 335), (327, 335), (326, 335)
)


def apply(A, low, ox=0, oz=0, book=None):
    """只在完整局部核对通过后写入。book 可选，用于总装实格回放。"""
    from blockstates import NAME, WATER, sid

    if not (ox <= 315 and ox + A.shape[2] > 357 and oz <= 2478
            and oz + A.shape[0] > 2517 and low <= 63 and low + A.shape[1] > 69):
        raise ValueError('未包含进水闸校核范围')

    plan = {}

    def val(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    def check(x, y, z, *states):
        k = val(x, y, z)
        if NAME[k] not in states:
            raise ValueError(('藻园闸口原位变化', x, y, z, NAME[k]))
        return k

    def patch(x, y, z, old, new):
        target = sid(new)
        if check(x, y, z, old, new) != target:
            plan[x, y, z] = target

    # 不削石槛。若将来有工程构件或新证断面，须重新核实。
    for z in (2478, 2517):
        for x in range(330, 335):
            check(x, 64, z, 'water')
    for z, (west, east) in enumerate(_THROAT, 2479):
        for x in range(west, east+1):
            check(x, 65, z, 'water')
            check(x, 66, z, 'air')
            if val(x, 64, z) == WATER:
                continue
            top = check(x, 64, z, 'gravel', 'stone', 'clay', 'dirt', 'sand')
            if check(x, 63, z, 'dirt') != top:
                plan[x, 63, z] = top
            plan[x, 64, z] = WATER

    # 东侧挡住原砖脚的薄土。边水止于 X341，原石肩和相邻两条步线均不改。
    for z, cap, bed in ((2511, 'andesite', 'stone'), (2512, 'grass_block', 'gravel'),
                        (2513, 'tuff', 'clay')):
        check(340, 65, z, 'water')
        if z < 2513:
            for y in (64, 65, 66):
                check(342, y, z, 'stone_bricks')
        patch(341, 64, z, 'dirt', bed)
        patch(341, 65, z, 'dirt', 'water')
        patch(341, 66, z, 'dirt', 'air')
        patch(341, 67, z, cap, 'air')
    check(342, 67, 2513, 'tuff')
    patch(342, 66, 2513, 'dirt', 'tuff')
    patch(342, 65, 2513, 'dirt', 'andesite')
    patch(342, 64, 2513, 'dirt', 'stone')

    # 借原有两块凝灰岩收脚，转入土岸，保持上方旧行路不变。
    check(343, 67, 2514, 'tuff')
    patch(343, 66, 2514, 'dirt', 'andesite')
    patch(343, 65, 2514, 'dirt', 'tuff')
    patch(343, 64, 2514, 'dirt', 'stone')
    patch(344, 65, 2514, 'dirt', 'stone')

    # 东岸转折处的露石只垫陆侧，不向河心加台。邻接原草坡和低滩。
    check(355, 65, 2515, 'water')
    check(356, 67, 2514, 'grass_block')
    check(357, 67, 2515, 'grass_block')
    check(356, 66, 2516, 'grass_block')
    patch(356, 65, 2515, 'dirt', 'stone')
    patch(356, 66, 2515, 'grass_block', 'andesite')
    patch(356, 67, 2515, 'air', 'andesite_slab')
    for (x, y, z), k in plan.items():
        A[z-oz, y-low, x-ox] = k
        if book is not None:
            book.append([x, y, z, int(k)])
    return len(plan)
