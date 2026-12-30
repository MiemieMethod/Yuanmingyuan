"""studyP / R200。正觉寺北池东口以狭跨表示断笔。保留底、水、树及中桥。"""

NAME = '正觉寺北双池东口短跨'
CENTER = (3401, 3055)
CASES = [
    ('enclosure', '湛清轩东岛桥墙门', 3212, 3050),
    ('qichun', '正觉寺北双池石桥', 3330, 3027),
    ('qichun', '正觉寺北双池石桥', 3326, 3073),
    ('qichun', NAME, 3401, 3055),
]


def layout():
    # 界墙穿水的两端。墙下与相邻岸石下原为平水露土，只续一皮，不占水列。
    for x, z, to in [(3211, 3042, 1), (3212, 3042, 6),
                     (3212, 3058, 6), (3213, 3058, 1)]:
        yield x, 65, z, 10, to
    # 两侧靠中桥的石脚各借两片半石下至原低滩。
    for x, y, z in [(3329, 68, 3027), (3333, 67, 3027),
                    (3330, 67, 3073), (3321, 68, 3073)]:
        yield x, y, z, 0, 13998

    for x in range(3399, 3404):
        # 仅替换本已干出的岸头，湿线随原来的南北错位留出。
        north = 3048 if x <= 3401 else 3049
        south = 3061 if x <= 3400 else 3062
        for z in (north, south):
            yield x, 65, z, 10, 1 if (x + z) % 3 else 20940
            old = {(3399, 3061): 6, (3402, 3049): 118,
                   (3402, 3062): 20940}.get((x, z), 9)
            yield x, 66, z, old, 7 if x in (3399, 3403) else 6
        # 南北边梁两端都落在干肩。中部为板面，两端按现踏宽收石。
        for z in range(3048, 3063):
            mat = 150 if x in (3399, 3403) else 16
            if z in (3048, 3062) and x in (3400, 3401, 3402):
                mat = 7
            yield x, 67, z, 2005 if (x, z) == (3402, 3048) else 0, mat

    # 端部压石，靠外的七格埋草面换土，免得成稿覆实后再掉草色。
    for x, z in ((3399, 3062), (3402, 3048)):
        yield x, 66, z, 9, 1
    for x, z in ((3400, 3046), (3401, 3046), (3401, 3047), (3402, 3047),
                 (3400, 3063), (3401, 3063), (3402, 3063)):
        yield x, 66, z, 9, 10
    # 湿水外侧压低缘，梁中不立栏或柱。沿山两端都可折西下岸。
    for x in (3399, 3403):
        for z in (3048, 3062):
            yield x, 68, z, 0, 11084
    for x in (3400, 3401, 3402):
        yield x, 67, 3047, 0, 6
        if x != 3402:
            yield x, 67, 3046, 0, 6
        yield x, 67, 3063, 0, 6
    for z in (3046, 3047, 3063):
        yield 3399, 66, z, 9, 1
        yield 3399, 67, z, 0, 13998


def apply(A, low, ox=0, oz=0):
    """先验全段再落块。格号以冻结试装为准。"""
    if not (ox <= 3211 and oz <= 3027 and ox+A.shape[2] > 3403
            and oz+A.shape[0] > 3073 and low <= 64 and low+A.shape[1] > 70):
        raise ValueError('R200 裁框不足')

    def val(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    for x in range(3399, 3404):
        for z in range(3048, 3063):
            wet = (3049 if x <= 3401 else 3050) <= z <= (3060 if x <= 3400 else 3061)
            if (val(x, 65, z) == 80) != wet or (wet and val(x, 66, z) != 0):
                raise ValueError(('R200 东口水线有异', x, z))
    todo = {}
    for x, y, z, old, new in layout():
        found = val(x, y, z)
        if found == new:
            continue
        if found != old:
            raise ValueError(('R200 格位冲突', x, y, z, old, found))
        todo[x, y, z] = new
    for (x, y, z), new in todo.items():
        A[z-oz, y-low, x-ox] = new
    return len(todo)
