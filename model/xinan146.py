"""西南门两翼和门路收头。成品地形补脚之后、adjust 之前调用 apply(A, LOW)。
样1203及书00005462只据以定两翼和门道。步级、端檐、散水用料均属工艺推拟。
"""
from blockstates import sid


def apply(A, low, ox=0, oz=0):
    """整图坐标，亦支持有原点的局部切片。先验旧值再落块，可重复执行。"""
    if not (ox <= 593 and ox+A.shape[2] > 623 and oz <= 2491 and oz+A.shape[0] > 2555
            and low <= 67 and low+A.shape[1] > 79):
        raise ValueError('西南门切片范围不足')
    edits = {}
    counts = dict.fromkeys(('内道', '门外', '转土路', '阶基', '半踏', '南山收檐'), 0)

    def put(x, y, z, old, new, group):
        pos = z-oz, y-low, x-ox
        cur = int(A[pos])
        val = sid(new)
        if cur == val:
            return
        if cur != sid(old) or pos in edits:
            raise ValueError(('西南门旧构有变', (x, y, z), cur, old))
        edits[pos] = val
        counts[group] += 1

    def pave(x, z, block, group):
        if any(A[z-oz, y-low, x-ox] != sid('air') for y in (69, 70, 71)):
            raise ValueError(('路面净空变化', x, z))
        put(x, 68, z, 'grass_block', block, group)

    # 两侧明间横路的中心在 Z2493，交于中路。既有路心与端石一律保留。
    for x in range(604, 613):
        trim = 'polished_andesite' if abs(x-608) == 4 else 'stone_bricks'
        if abs(x-608) > 2:
            pave(x, 2491, trim, '内道')
            pave(x, 2492, 'andesite', '内道')
        pave(x, 2493, 'smooth_stone', '内道')
        pave(x, 2494, 'smooth_stone' if x == 608 else 'andesite', '内道')
        for z in (2518, 2519):
            pave(x, z, 'smooth_stone' if x == 608 else trim, '门外')
    # 顺已有径折向东南，到土路起点即止。不沿直线延入横渠。
    for x in range(606, 611):
        pave(x, 2554, 'smooth_stone' if abs(x-608) <= 1 else 'andesite', '转土路')
        pave(x, 2555, 'gravel' if abs(x-608) <= 1 else 'packed_mud', '转土路')

    for sign in (-1, 1):
        # 砌实两明间旧踏跺下的草皮。南山与门台保留矮基和侧行净宽。
        for z in range(2491, 2497):
            put(608+8*sign, 68, z, 'grass_block', 'stone_bricks', '阶基')
        put(608+10*sign, 69, 2502, 'air', 'polished_andesite_slab', '半踏')

        # 各伸一格山面端檐。贴门侧最后两格承现有门檐，不侵入旧瓦、题牌、柱身。
        def eave(i, y, mat):
            put(608+(15-i)*sign, y, 2501, 'air', mat, '南山收檐')

        for i in (0, 3, 6):
            eave(i, 74, 'spruce_stairs[half=top,facing=north]')
        for i in range(7):
            eave(i, 75, 'spruce_log[axis=x]')
        eave(0, 76, 'polished_deepslate')
        for i in range(1, 5):
            eave(i, 76, 'stripped_spruce_log[axis=z]')
        eave(1, 77, 'polished_deepslate_slab')
        for i in (2, 4):
            eave(i, 77, 'polished_deepslate')
        eave(3, 77, 'stripped_spruce_log[axis=z]')
        eave(3, 78, 'polished_deepslate')
        eave(3, 79, 'deepslate_bricks')

    for pos, val in edits.items():
        A[pos] = val
    return counts
