"""山高水长北船坞。合成后、导览点复核前调用 apply(A, LOW)，数组序为 z、y、x。"""
from blockstates import sid


def apply(A, low, ox=0, oz=0):
    """只接既有柱梁与干廊。样018-7的中界按分间处理，隔断开口与托木均为推拟。"""
    edits = {}
    parts = dict(divider=0, shed=0, porch=0, return_wall=0, step=0)

    def check(x, y, z, expected, put=None, part=None):
        key = z-oz, y-low, x-ox
        if not all(0 <= i < n for i, n in zip(key, A.shape)):
            raise ValueError(('wu148 bounds', x, y, z))
        old = int(A[key])
        if put is not None and old == sid(put):
            return
        if old != sid(expected) or key in edits:
            raise ValueError(('wu148 mismatch', x, y, z, old, expected))
        if put is not None:
            edits[key] = sid(put)
            parts[part] += 1

    # 西值房四格，二、三格间双笔。以原中柱内侧为界，东向原门不动。
    for x in (566, 572):
        check(x, 73, 1608, 'stripped_spruce_log')
    check(569, 76, 1608, 'spruce_log[axis=z]')
    for x in range(567, 572):
        check(x, 71, 1608, 'spruce_planks')
        check(x, 77, 1608, 'spruce_log[axis=x]')
        if x in (567, 571):
            for y in range(72, 75):
                check(x, y, 1608, 'air', 'stripped_dark_oak_log', 'divider')
        else:
            for y in range(72, 75):
                check(x, y, 1608, 'air')
        check(x, 75, 1608, 'air', 'dark_oak_log[axis=x]', 'divider')
        if x != 569:
            check(x, 76, 1608, 'air', 'spruce_planks', 'divider')

    # 两翼各九间。托木只在原十榀横架之下，沿水及纵向不落隔扇，不越柱入槽。
    for start in (589, 606):
        for z in range(1591, 1655, 7):
            for x, dx, facing in ((start, 1, 'west'), (start+6, -1, 'east')):
                check(x, 74, z, 'stripped_spruce_log')
                check(x, 75, z, 'dark_oak_log[axis=z]')
                for i in (1, 2):
                    check(x+i*dx, 76, z, 'spruce_log[axis=x]')
                check(x+dx, 75, z, 'air', 'dark_oak_log[axis=x]', 'shed')
                check(x+dx, 74, z, 'air', f'dark_oak_stairs[facing={facing},half=top]', 'shed')
                check(x+2*dx, 75, z, 'air', 'dark_oak_slab[type=top]', 'shed')

    # 横屋南檐保留六柱通廊。东梢在旧铺板上抬半级，南北也可上下，北檐不添门。
    for left in range(583, 618, 7):
        for x, dx, facing in ((left, 1, 'west'), (left+7, -1, 'east')):
            check(x, 76, 1582, 'stripped_spruce_log')
            check(x+dx, 77, 1582, 'dark_oak_log[axis=x]')
            check(x+dx, 76, 1582, 'air', f'dark_oak_stairs[facing={facing},half=top]', 'porch')
            check(x+2*dx, 76, 1582, 'air', 'dark_oak_slab[type=top]', 'porch')
    # 原西折垣止于廊柱，柱后至西山之间仅一格，外侧低两格。
    # 样018-7、样1203皆无贯通缺笔。短墙同旧帽高，帽上透空，不封廊里。
    for z in (1580, 1582):
        check(583, 73, z, 'stripped_spruce_log')
    check(583, 74, 1583, 'deepslate_tile_slab')
    check(583, 70, 1581, 'spruce_planks')
    for y, name in enumerate(('stone_bricks', 'white_terracotta', 'white_terracotta',
                              'deepslate_tile_slab'), 71):
        check(583, y, 1581, 'air', name, 'return_wall')
    check(618, 70, 1581, 'spruce_planks')
    check(619, 69, 1581, 'spruce_planks')
    check(620, 69, 1581, 'andesite')
    check(619, 70, 1581, 'air', 'spruce_slab[type=bottom]', 'step')
    for key, value in edits.items():
        A[key] = value
    return parts
