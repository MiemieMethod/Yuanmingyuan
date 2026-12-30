"""R194 东夹道东院。按样001-2收隔墙上沿，沿现有院门及台脚补做法，不重分署。"""


def blocks():
    # 横屋双线隔墙及南伸头一厚隔，原瓦下与梁头间用顺木填实。
    # 其余单线间格、梢间上亮不封。梁在75，瓦底在77。
    for x in (1451, 1462, 1469, 1474):
        for z in (2577, 2579):
            yield x, 76, z, 0, 150
    yield 1464, 76, 2586, 0, 148

    # 仅随现有台阶和门墩底接砖，保留前院台差与沿巷素土。
    for x in (1474, 1482, 1483, 1484, 1485, 1486):
        yield x, 68, 2583, 9, 6538
    # 贴纵屋后檐南折，至原侧阶止。一格散水和用砖均属推配。
    for z in range(2583, 2607):
        yield 1469, 68, z, 9, 6538
    for x in range(1463, 1470):
        yield x, 68, 2607, 9, 6538

    # 银库签下小口。南柱沿内侧接脚，院内补两道出头和一段横枋。
    yield 1475, 68, 2666, 9, 6538
    yield 1479, 68, 2666, 11, 6538
    for x in range(1475, 1480):
        yield x, 73, 2662, 0, 150 if x in (1475, 1479) else 148


def apply(A, low, ox=0, oz=0):
    """先验整组上下口，容许同稿重放，其他变化交由合稿方核对。"""
    def at(x, y, z):
        i = z-oz, y-low, x-ox
        if not all(0 <= k < n for k, n in zip(i, A.shape)):
            raise ValueError(('teacourt194 window', x, y, z))
        return i

    def expect(x, y, z, state):
        value = int(A[at(x, y, z)])
        if value != state:
            raise ValueError(('teacourt194 interface', x, y, z, state, value))

    edits = []
    for x, y, z, old, new in blocks():
        if y == 76:
            expect(x, 75, z, new)
            expect(x, 77, z, 23274)
        elif y == 73:
            expect(x, 74, z, 23358)
            expect(x, 73, z+1, new)
            expect(x, 72, z, 0)
        elif z == 2666:
            expect(x, 69, z, 7)
            expect(x, 68, z-1, 6538)
        elif x >= 1474:
            expect(x, 69, z, 13962 if x == 1482 else 7)
        else:
            expect(x, 69, z, 0)
            expect(x, 70, z, 0)
            if z != 2607:
                expect(x, 76, z, 23358)
                expect(x-1, 69, z, 6538)
        i = at(x, y, z)
        if A[i] != new:
            expect(x, y, z, old)
            edits.append((i, new))
    for i, new in edits:
        A[i] = new
    return len(edits)
