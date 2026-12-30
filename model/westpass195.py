"""西穿堂后廊至西小院夹门。样001-2及样1203定墙、门与路，做法比照原台、檐。"""


def blocks():
    # G32 后踏七列，原砖路止于居中五列。两端仅续到踏下，不拓宽横路。
    for z in range(2429, 2465):
        if not 2446 <= z <= 2450:
            yield 1211, 68, z, 9, 6538 if z in (2445, 2451) else 6
    for x in range(1207, 1211):
        yield x, 68, 2429, 9, 6
    for z in (2444, 2452):
        yield 1211, 69, z, 0, 13998  # 下半安山岩，靠原台，七列踏步不收窄

    # 后廊三处门上原有内枋，外侧中断。沿原窗上枋顺接，门洞下沿不变。
    for center, radius in ((2434, 2), (2448, 3), (2462, 2)):
        for z in range(center-radius, center+radius+1):
            yield 1217, 75, z, 0, 185
        for z in (center-radius, center+radius):
            yield 1217, 74, z, 0, 183

    # G36 西墙内侧，与北房西山、倒座散水同面。门南柱及内肩下接砖。
    for z in range(2429, 2465):
        if not 2446 <= z <= 2450:
            yield 1182, 68, z, 9, 6538 if z == 2451 else 6
    for x in range(1183, 1188):
        yield x, 68, 2429, 9, 6
    # 门外侧止于确有短横墙转角的北段。南边不另铺去值房的纵路。
    for z in range(2430, 2446):
        yield 1180, 68, z, 9, 6
    for x in (1179, 1180, 1181, 1183):
        yield x, 68, 2451, 9, 6538
    for z in range(2448, 2451):
        yield 1180, 73, z, 0, 11028  # 原门内侧已有上半板


def apply(A, low, ox=0, oz=0):
    """校原件后一次落格，可在同位置复验。"""
    def at(x, y, z):
        i = z-oz, y-low, x-ox
        if not all(0 <= k < n for k, n in zip(i, A.shape)):
            raise ValueError(('westpass195 window', x, y, z))
        return i

    def expect(x, y, z, state):
        seen = int(A[at(x, y, z)])
        if seen != state:
            raise ValueError(('westpass195 seam', x, y, z, state, seen))

    for x, y, z, state in (
        (1206, 68, 2429, 6), (1211, 68, 2465, 6538),
        (1188, 68, 2429, 6), (1180, 68, 2429, 6), (1182, 68, 2465, 6538),
        (1181, 69, 2451, 7), (1182, 69, 2451, 6538),
        (1181, 68, 2449, 22), (1181, 73, 2449, 185),
    ):
        expect(x, y, z, state)
    for z in range(2445, 2452):
        expect(1211, 69, z, 7180)
    changes = []
    for x, y, z, old, new in blocks():
        if y == 75:
            expect(x, 76, z, 185)
            expect(x+1, 75, z, 185)
        elif y == 74:
            expect(x+1, 74, z, 185)
        elif y == 73:
            expect(x, 74, z, 23358)
            expect(x+2, 73, z, 11028)
        elif y == 69:
            expect(x+1, 69, z, 11167)
        elif int(A[at(x, 67, z)]) in (0, 80):
            raise ValueError(('westpass195 base', x, z))
        i = at(x, y, z)
        if A[i] != new:
            expect(x, y, z, old)
            changes.append((i, new))
    for i, new in changes:
        A[i] = new
    return len(changes)
