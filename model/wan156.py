"""万方安和北夹堤和堤西短桥。原位 G1823 北渡与出殿三桥分读。
样053-1-2定相对次序，样1203取舍，旧画参排桩和低栏。石岸、高程、桥身推拟。
"""

# 横截面西至东：X、回水侧、临殿侧、行路中心。随旧桥和岸端局部折入。
_BANK = (
    (716, 1511, 1515, 1513),
    (718, 1509, 1517, 1513),
    (721, 1508, 1518, 1514),
    (725, 1508, 1519, 1515),
    (729, 1506, 1520, 1516),
    (734, 1506, 1521, 1517),
    (739, 1507, 1521, 1517),
    (744, 1505, 1520, 1516),
    (748, 1504, 1519, 1516),
    (753, 1504, 1519, 1515),
    (757, 1505, 1518, 1515),
    (761, 1506, 1519, 1515),
    (765, 1506, 1519, 1515),
    (771, 1507, 1518, 1514),
    (774, 1508, 1518, 1513),
    (777, 1508, 1517, 1512),
    (784, 1509, 1517, 1512),
    (788, 1509, 1518, 1512),
    (793, 1510, 1519, 1512),
    (796, 1510, 1518, 1513),
    (801, 1511, 1518, 1514),
    (806, 1511, 1517, 1514),
    (809, 1511, 1518, 1514),
    (814, 1510, 1519, 1514),
    (818, 1510, 1518, 1513),
    (821, 1509, 1517, 1512),
    (825, 1508, 1516, 1512),
    (830, 1508, 1515, 1511),
    (832, 1507, 1515, 1510),
    (835, 1506, 1516, 1508),
)

# 两片石笔分开。每座山石只占本地几列，不把山岗推到殿脚。
_CRAGS = (
    (724, 1512, 2.8, 3.2, 2.3),
    (728, 1511, 3.8, 3.3, 2.2),
    (732, 1512, 4.4, 3.2, 2.3),
    (734, 1509, 3.4, 3.2, 2.3),
    (736, 1511, 5.5, 3.2, 2.6),
    (738, 1513, 3.9, 2.6, 1.9),
    (741, 1510, 3.6, 2.9, 2.3),
    (744, 1511, 2.7, 2.8, 2.2),
    (750, 1509, 2.5, 2.8, 2.8),
    (754, 1510, 3.8, 3.2, 2.3),
    (757, 1509, 4.5, 2.6, 2.5),
    (761, 1510, 3.0, 3.4, 2.4),
    (764, 1512, 2.1, 2.5, 1.8),
)


def _row(x):
    for (l, *p), (r, *q) in zip(_BANK, _BANK[1:]):
        if l <= x <= r:
            return tuple(a + round((b - a) * (x - l) / (r - l)) for a, b in zip(p, q))
    raise ValueError(x)


def apply(A, low, ox=0, oz=0, sid=None, book=None):
    """用于 studyK 末段。绝对坐标，先比对全部落格，旧态不合则整批退出。"""
    from blockstates import NAME

    if sid is None:
        from blockstates import sid
    if not (
        ox <= 686
        and oz <= 1503
        and ox + A.shape[2] > 840
        and oz + A.shape[0] > 1521
        and low <= 60
        and low + A.shape[1] > 74
    ):
        raise ValueError('万方北堤校核范围不足')

    def get(x, y, z):
        return int(A[z - oz, y - low, x - ox])

    def check(x, y, z, *names):
        v = NAME[get(x, y, z)]
        if v not in names:
            raise ValueError(('万方北堤旧格有异', x, y, z, v))

    check(836, 70, 1510, 'white_terracotta')
    check(840, 68, 1503, 'andesite')
    check(785, 68, 1515, 'dark_oak_log')
    check(748, 65, 1521, 'water')
    check(759, 65, 1516, 'dirt')
    earth = {
        'dirt',
        'coarse_dirt',
        'grass_block',
        'stone',
        'clay',
        'gravel',
        'sand',
        'tuff',
        'andesite',
        'moss_block',
        'cobblestone',
        'mossy_cobblestone',
    }
    cover = {'air', 'lily_pad', 'grass', 'fern', 'dandelion', 'sugar_cane', 'water'}
    todo = {}

    def put(x, y, z, name):
        target = sid(name)
        old = get(x, y, z)
        if old == target:
            todo.pop((x, y, z), None)
            return
        if NAME[old] not in earth | cover:
            raise ValueError(('北堤有构件', x, y, z, NAME[old]))
        todo[x, y, z] = int(target)

    def pick(x, y, z, seq):
        return seq[(x * 23 + y * 67 + z * 47 + (x * z + 7 * y) % 37) % len(seq)]

    rocks = ('tuff', 'stone', 'andesite', 'cobblestone', 'stone', 'tuff', 'mossy_cobblestone')
    gravel = ('gravel', 'clay', 'sand', 'stone', 'clay', 'gravel', 'andesite')
    turf = ('grass_block', 'grass_block', 'moss_block', 'grass_block', 'coarse_dirt', 'grass_block')
    paving = ('andesite', 'stone', 'gravel', 'andesite', 'tuff', 'coarse_dirt', 'andesite', 'gravel')

    # 柱脚以外只触旧干地和确在堤身的水。旧水下泥砾原样封在堤内。
    def bank(x, z, h, top, edge=False, rocky=False):
        for y in range(62, h + 1):
            if y == h:
                kind = top
            elif y <= 65 and NAME[get(x, y, z)] in earth:
                continue
            elif (edge and y >= 64) or (rocky and y >= 68):
                kind = pick(x, y, z, rocks)
            else:
                kind = 'dirt'
            put(x, y, z, kind)
        for y in range(h + 1, 70):
            if NAME[get(x, y, z)] in earth | cover:
                put(x, y, z, 'air')

    def bay(x, z, two):
        bottom = 63 if two else 64
        put(x, bottom, z, pick(x, bottom, z, gravel))
        for y in range(bottom + 1, 66):
            put(x, y, z, 'water')
        for y in range(66, 70):
            put(x, y, z, 'air')

    # 北面低舌原封住回水。只开至北汊，不削桥北坡脚，不掘树根。
    for x in range(793, 819):
        n, _, _ = _row(x)
        outer = 1505 if x < 798 else 1504 if x < 803 else 1503 if x < 807 else 1504
        for z in range(outer, n):
            if NAME[get(x, 65, z)] != 'water':
                bay(x, z, outer < z < n - 1)
    # 退去矩形残段南缘。保留殿台外整个水带，不接西北旧出殿桥。
    for x in range(716, 836):
        n, s, r = _row(x)
        if 736 <= x <= 796 or 808 <= x <= 824:
            for z in range(s + 1, 1521):
                if NAME[get(x, 65, z)] != 'water':
                    bay(x, z, False)
        for z in range(n, s + 1):
            if (x, z) == (785, 1515) or (x == 835 and z == 1507):
                continue
            d = min(z - n, s - z)
            j = abs(z - r)
            foot = j <= 1 or (x > 716 and z == _row(x - 1)[2])
            peak = 0
            if 720 <= x <= 768 and z < r - 1:
                peak = max(
                    0,
                    *(
                        h * (1 - (((x - i) / u) ** 2 + ((z - k) / v) ** 2) ** 0.5)
                        for i, k, h, u, v in _CRAGS
                    )
                )
            if foot:
                rise = 1 if 729 <= x <= 746 else 0
                bank(
                    x,
                    z,
                    68 + rise,
                    pick(x, 68, z, paving) if j == 0 or (x + 2 * z) % 7 < 4 else pick(x, 68, z, turf),
                    d <= 2 or (rise and j == 1),
                )
                if x in (728, 747):
                    put(x, 69, z, 'andesite_slab')
            elif d == 0:
                h = 66 + int(((x * 7 + z * 11) // 23 + x // 13) % 6 in (1, 2) or x in (716, 717))
                bank(x, z, h, pick(x, h, z, rocks), True)
            elif d == 1:
                bank(x, z, 67, pick(x, 67, z, rocks if (x + z) % 5 != 1 else turf), True)
            elif peak > 0.55:
                h = 68 + round(peak * 0.90)
                bank(x, z, h, pick(x, h, z, rocks), False, True)
            else:
                high = 68 + int(730 <= x <= 745 and j == 2 and z < r)
                finish = pick(x, 68, z, turf)
                bank(x, z, high, finish, d <= 2)
                if (
                    finish in ('grass_block', 'moss_block')
                    and j >= 3
                    and (x * 11 + z * 3) % 9 in (1, 4)
                    and NAME[get(x, high + 1, z)] in ('air', 'grass', 'fern')
                ):
                    put(x, high + 1, z, 'fern' if x % 3 else 'grass')
    # 两端就地接岸，西侧半岛只收桥脚；东端沿值房西墙外转北。
    for x in range(687, 700):
        half = 1 if x < 691 else 2 if x < 693 else 3 if x <= 698 else 2
        for z in range(1513 - half, 1514 + half):
            j = abs(z - 1513)
            if j < 2:
                bank(x, z, 68, pick(x, 68, z, paving), x >= 697)
            elif j == 2 and x >= 696:
                bank(x, z, 68, pick(x, 68, z, rocks), True)
            elif j >= 2 and x >= 693:
                bank(x, z, 67, pick(x, 67, z, rocks), True)
    for x, z in ((834, 1508), (834, 1509), (835, 1507), (835, 1508), (835, 1509)):
        bank(x, z, 68, pick(x, 68, z, paving))
    # 西头横木桥。跨下只两排木脚，中央留水。栏中段降低，衔接石嘴。
    for x in range(700, 716):
        for z in range(1511, 1516):
            edge = z in (1511, 1515)
            pier = x in (705, 710)
            if NAME[get(x, 66, z)] == 'lily_pad':
                put(x, 66, z, 'air')
            if pier and z in (1512, 1514):
                for y in range(62, 67):
                    put(x, y, z, 'dark_oak_log[axis=y]')
            if pier:
                put(x, 67, z, 'stripped_spruce_log[axis=z]')
            elif edge:
                put(x, 67, z, 'spruce_slab[type=top]')
            put(x, 68, z, 'stripped_dark_oak_log[axis=x]' if edge else 'spruce_planks')
            if edge:
                if x in (707, 708):
                    put(x, 69, z, 'mangrove_slab')
                else:
                    left = x not in (700, 709)
                    right = x not in (706, 715)
                    put(
                        x,
                        69,
                        z,
                        'mangrove_fence[east='
                        + str(right).lower()
                        + ',west='
                        + str(left).lower()
                        + ']',
                    )
    for (x, y, z), k in todo.items():
        A[z - oz, y - low, x - ox] = k
        if book is not None:
            book.append([x, y, z, k])
    return len(todo)
