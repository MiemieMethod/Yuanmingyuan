"""R223 • 杏花春馆。木桥占位据末样，跨数、材料细分与接岸高程均为可撤换的表达。"""
CASES = (
    ('lake', '杏花春馆东南木桥', 1072, 1757),
    ('lake', '杏花春馆东南木桥', 1072, 1788),
    ('lake', '杏花春馆东南木桥', 1072, 1819),
    ('lake', '杏花春馆西北木桥', 857, 1596),
    ('lake', '杏花春馆西北木桥', 888, 1596),
    ('lake', '杏花春馆南河桥', 1003, 1754),
    ('lake', '杏花春馆南河桥', 993, 1826),
)


def plan():
    entries = {}

    def put(x, y, z, new, old='air'):
        if old == new or (x, y, z) in entries:
            raise ValueError((x, y, z))
        entries[x, y, z] = old, new

    # 杏2。北低南高，不削岸。先按两边旧坡搭承台，半级登桥。
    stone = 'stone_bricks'
    beam = 'dark_oak_log[axis=x]'
    sill = 'dark_oak_log[axis=z]'
    water = 'water[level=0]'
    for z, tops in ((1743, (68, 68, 67, 67, 67)), (1744, (67,)*5),
                    (1745, (67, 67, 67, 66, 66)), (1818, (68, 68, 68, 67, 67)),
                    (1820, (69,)*5), (1821, (70, 70, 70, 69, 69)), (1822, (71, 70, 70, 70, 70))):
        cap = 68 if z <= 1745 else 69 if z == 1818 else 71
        for x, h in enumerate(tops, 1070):
            for y in range(h+1, cap+1):
                put(x, y, z, stone)
    for x in range(1071, 1074):
        put(x, 67, 1746, stone)
        for z, y in ((1745, 69), (1751, 70), (1759, 71)):
            put(x, y, z, 'spruce_slab[type=bottom,waterlogged=false]')
        for z, y in ((1824, 71), (1827, 70), (1829, 69)):
            put(x, y, z, 'andesite_slab[type=bottom,waterlogged=false]')

    # 每排两桩。中槽不插桩，长跨近桩处添托木。
    beds = {1749:65, 1756:64, 1764:63, 1772:62, 1790:62, 1798:63, 1806:64, 1813:65}
    posts = set(beds) | {1746, 1751, 1752, 1759, 1760, 1778, 1784, 1819}
    for z in range(1746, 1820):
        h = 69 if z < 1752 else 70 if z < 1760 else 71
        if z in beds or z in (1746, 1818):
            for x in range(1070, 1075):
                put(x, h-1, z, beam)
        else:
            for x in (1071, 1073):
                put(x, h-1, z, sill)
        for x in (1071, 1073):
            if z in beds:
                for y in range(beds[z], h-1):
                    put(x, y, z, 'spruce_log[axis=y]', water if y <= 65 else 'air')
            if z in (1773, 1774, 1788, 1789, 1752, 1760):
                put(x, h-2, z, sill)
        for x in range(1070, 1075):
            put(x, h, z, 'spruce_planks')
        for x in (1070, 1074):
            if z in posts:
                put(x, h+1, z, 'stripped_mangrove_log[axis=y]')
                if z in (1751, 1759):
                    put(x, h+2, z, 'stripped_mangrove_log[axis=y]')
            else:
                put(x, h+1, z, 'mangrove_fence[east=false,north=true,south=true,waterlogged=false,west=false]')

    # 杏4。面板下补两列纵梁，避让原排架横枕和边桩。
    for z in (1595, 1597):
        for x in range(852, 888):
            if x not in (856, 864, 872, 880):
                put(x, 68, z, beam)
        for x in (849, 850, 851, 852, 887, 889, 890, 891, 892):
            put(x, 67, z, beam)

    # 杏3。只在桥基外缘收肩，保留原券脚和纵坡。
    for x in (999, 1007):
        for z in (1753, 1754):
            put(x, 65, z, 'polished_granite', water)
            put(x, 66, z, 'polished_granite')
        put(x, 67, 1753, 'polished_granite')
    for x in (989, 997):
        for z in (1826, 1827):
            put(x, 68, z, 'polished_granite')
    return entries


def apply(A, low, ox=0, oz=0, sid=None):
    if sid is None:
        from blockstates import sid
    todo = []
    for (x, y, z), (old, new) in plan().items():
        q = z-oz, y-low, x-ox
        if not all(0 <= i < n for i, n in zip(q, A.shape)):
            raise ValueError(("R223 outside window", x, y, z))
        current, target = int(A[q]), sid(new)
        if current == target:
            continue
        if current != sid(old):
            raise ValueError(("R223 baseline differs", x, y, z, current, old))
        todo.append((q, target))
    for q, target in todo:
        A[q] = target
    return len(todo)
