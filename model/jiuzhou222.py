"""九洲清晏两处旧桥的分期补证。只在 studyQ 的 lay62 末段调用。"""
NAME = '九洲西南横桥五孔、西北棕亭桥'
# 地物名是冻结版的检索键。九2 的旧名仍带“三孔”，新判见 G159 注。
CASES = [('lake', '西南三孔高平桥', 1120, 2182),
         ('lake', '西北棕亭桥', 1114, 2052)]
AIR, WATER, PILE, JOIST = 0, 80, 134, 21
RED, BEAM_X, BEAM_Z = 184, 148, 150
PALM, LOW_CAP, HIGH_CAP = 16, 11030, 11028


def southwest():
    # 九2。保留原两架、横枋和纵梁，仅在宽孔内添两道。入泥深度不作复原。
    for x in (1117, 1123):
        for z in (2180, 2184):
            bottom = 65 if (x, z) == (1117, 2184) else 64
            for y in range(bottom, 69):
                yield x, y, z, WATER if y <= 65 else AIR, PILE
        for dz in (-3, -1, 0, 1, 3):
            yield x, 69, 2182 + dz, AIR, JOIST


def northwest():
    # 九3。依乾隆奏销及木刻本，暂沿旧亭至晚期。桩位、栏头和铺板悉留。
    # 横枋两端各出栏一格承柱，柱间不添槛。歇山、宝顶取轮廓。
    for dx, dzs in ((-2, (-4, -1, 0, 1, 3, 4)), (2, (-4, -3, -1, 0, 1, 4))):
        x, c = 1114 + dx, 2052 + dx // 2
        for dz in dzs:
            yield x, 69, c + dz, AIR, JOIST
        for dz in (-4, 4):
            for y in range(70, 77):
                yield x, y, c + dz, AIR, RED
        for dz in range(-4, 5):
            yield x, 77, c + dz, AIR, BEAM_Z
    # 两根纵枋在错步处用整面相咬。
    for side in (-4, 4):
        for dx, shifts in ((-1, (-1,)), (0, (-1, 0, 1)), (1, (1,))):
            for offset in shifts:
                yield 1114 + dx, 77, 2052 + side + offset, AIR, BEAM_X
    for dx in range(-4, 5):
        x, c = 1114 + dx, 2052 + round(dx * 6 / 11)
        for dz in range(-5, 6):
            z = c + dz
            edge = max(abs(dx) + 1, abs(dz)) == 5
            tip = abs(dx) == 4 and abs(dz) == 5
            yield x, 78, z, AIR, HIGH_CAP if edge and not tip else JOIST
            if tip:
                yield x, 79, z, AIR, LOW_CAP
            if abs(dx) > 3 or abs(dz) > 4:
                continue
            top = min(82 - abs(dx), 79 if abs(dz) == 4 else 82)
            for y in range(79, top + 1):
                state = BEAM_Z if y == 82 else PALM
                if abs(dz) == 4 or (abs(dz) == 3 and y > 79):
                    state = JOIST
                yield x, y, z, AIR, state
    for dz in (-3, 3):
        yield 1114, 83, 2052 + dz, AIR, LOW_CAP
    yield 1114, 83, 2052, AIR, RED
    yield 1114, 84, 2052, AIR, LOW_CAP


def blocks():
    yield from southwest()
    yield from northwest()


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('jiuzhou222 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('jiuzhou222 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)
