"""九洲清晏。以样005-27-1识别内檐，门扇开合、枋下棂和帘架形制可撤换。"""
NAME = "九洲清晏两橱、隔扇与平台"
# 记录窗口取正殿后部，横跨两梢和后抱厦。编号与陈设逐组归属见 records。
CASES = [('lake', '九洲清晏', 1304, 2030)]


def east():
    # 东次间东缝的北段。添帘架在西，万福万寿隔扇在东。
    # 北柱接楣，南扇留在原线，北扇东折贴柱，Z2025 保持全净。
    yield 1316, 77, 2024, 0, 184
    for x, z, core, top in [(1317, 2024, 9246, 148), (1316, 2026, 11644, 150)]:
        for y, k in enumerate((21, 16, core, core, top), 71):
            yield x, y, z, 0, k
    for y in range(71, 76):
        yield 1318, y, 2024, 0, 163
    # 西面帘架挑在门枋之下。南角避已有飞罩的收头。
    for z in (2024, 2025, 2026):
        yield 1315, 76, z, 0, 150
        yield 1315, 75, z, 0, (11028 if z == 2025 else 163)


def screens():
    # 两槽碧纱橱，原纱心、门边和净口不重作，在两次间一面补额枋下的透棂。
    for x in (1299, 1309):
        for z in range(2032, 2037):
            yield x, 76, z, 0, 150
            if z in (2032, 2036):
                yield x, 75, z, 0, 163
                yield x, 74, z, 0, 11028
            else:
                yield x, 75, z, 0, (16 if x == 1309 and z == 2034 else 11636)


def rail():
    # 床侧小栏原有，罩头分开做，足下两格不设横槛。
    for x in (1300, 1308):
        for z in (2016, 2017, 2022):
            yield x, 75, z, 0, 11636
        for z in (2019, 2020):
            yield x, 75, z, 0, 11028


def wings():
    # 两侧平台房。新添房油绿、斑竹据旨意档，槅扇贴北窗侧收束为推拟。
    # 原北廊折入的双格净口不减宽。色板和竖扇只概括边框与分带。
    for x, toward, leaf in ((1289, 1, 6069), (1319, -1, 6085)):
        for y, k in enumerate((18526, 16, leaf, 18526, 18526), 71):
            yield x, y, 2017, 0, k
        for i in (1, 2):
            yield x + toward * i, 75, 2017, 0, 18526


def blocks():
    yield from east()
    yield from screens()
    yield from rail()
    yield from wings()


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('qing226 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('qing226 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)

