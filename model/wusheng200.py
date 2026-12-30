"""R200 武圣祠东跨院。样1203及书00005462只据外框和院界。
承檐木与收墙手法参照本景北房两座及既存柱列，不引入新开口或题额。
"""
PANES = [
    ('enclosure', '武圣祠东院房列', 2850, 157),
    ('enclosure', '武圣祠东院房列', 2881, 174),
    ('enclosure', '武圣祠东跨院南短房', 2850, 188),
]


def plan():
    cells = {}
    half = 'deepslate_tile_slab[type=bottom,waterlogged=false]'
    beam_x = 'dark_oak_log[axis=x]'
    beam_z = 'dark_oak_log[axis=z]'
    def put(x, y, z, old, new):
        assert old != new and (x, y, z) not in cells
        cells[x, y, z] = old, new

    # 分院墙在 Z162 接五间屋的西南角。墙帽不伸入西次间，也不穿出山面。
    for x, last in ((2841,160), (2839,161)):
        for z in range(157, last+1):
            put(x, 73, z, half, 'air')

    # 与两座浅北屋相同，承檐木和房身上枋面接。转角各收在本座，不越过屋间空地。
    for x in range(2840, 2865):
        for z in (152, 162):
            put(x, 75, z, 'air', beam_x)
    for x in (2866, 2874):
        for z in range(168, 181):
            put(x, 75, z, 'air', beam_z)

    # 南短房面北，墙帽半砖补成实砖只限屋身面宽。东边门屋仍单列。
    for x in range(2841, 2852):
        put(x, 74, 189, half, 'deepslate_tiles')
        for z in (179, 189):
            put(x, 75, z, 'air', beam_x)
    return cells


def apply(A, low, book=None, ox=0, oz=0, *, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    changes = []
    for (x, y, z), (before, after) in plan().items():
        old = int(A[z-oz, y-low, x-ox])
        new = int(resolve(after))
        if old == new:
            continue
        if old != resolve(before):
            raise ValueError(('武圣祠东跨院原态不符', x, y, z, old, before))
        changes.append([x, y, z, old, new])
    for x, y, z, _, new in changes:
        A[z-oz, y-low, x-ox] = new
    if book is not None:
        book.extend(changes)
    return len(changes)
