"""AA 批。勤政殿南横巷两端收门，保和太和明间东真门及四箴。"""
NAME = '勤政前院小门与保和太和殿内门、四箴'
CASES = [
    ('palace', '勤政殿前垂花门与回廊', 1406, 2492),
    ('palace', '勤政殿前垂花门与回廊', 1454, 2492),
    ('palace', '保和太和殿', 1551, 2339),
]


def gates():
    # 样002-12 与书00003892。两小框各向内，门叶收在旧抱框与短替下。
    for end, inner in ((1405, 1406), (1455, 1454)):
        for x in (end, inner):
            for z, leaf in ((2491, 6373), (2493, 6357)):
                for y in range(69, 72):
                    yield x, y, z, 0, leaf


def partition():
    # 样002-17。朝明间贴板收，避开东间南侧小室。格心参照原西口。
    for z in (2341, 2342, 2346, 2347):
        for y in range(71, 75):
            yield 1561, y, z, 0, (6389 if y == 71 else 6005)


def maxims():
    # 6/72 仅记悬四箴。两壁分列及四幅均推拟，独立可撤。
    for x in (1541, 1561):
        for z in (2334, 2335, 2338, 2339):
            for y, state in enumerate((11028, 17, 17, 17, 11030), 73):
                yield x, y, z, 0, state


def blocks():
    yield from gates()
    yield from partition()
    yield from maxims()


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('shou229 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('shou229 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)

