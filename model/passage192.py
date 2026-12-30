"""万花阵西北隔墙的北段。仅补至原横道北肩，不拐移旧隔或封口。"""


def plan():
    for z in range(117, 129):
        # 117 原为外垣南侧的石脚和挑檐。石脚保留，伸出的半片改作墙身。
        if z > 117:
            yield 3433, 68, z, 9, 6
        for y, state in enumerate((6538, 7 if z % 3 == 0 else 6,
                                   9224, 9224, 9224, 9224, 23274, 23358), 69):
            yield 3433, y, z, 11124 if (z, y) == (117, 74) else 0, state


def apply(A, LOW, *, ox=0, oz=0):
    def read(x, y, z):
        key = z-oz, y-LOW, x-ox
        if any(i < 0 or i >= n for i, n in zip(key, A.shape)):
            raise ValueError(('R192 bounds', x, y, z))
        return int(A[key])

    def expect(z, low, column):
        if tuple(read(3433, y, z) for y in range(low, low+len(column))) != column:
            raise ValueError(('R192 anchor', z))

    expect(116, 74, (6538, 22863, 23769))
    expect(117, 68, (6,))
    expect(139, 68, (6, 6538, 6, 9224, 9224, 9224, 9224, 23274, 23358))
    for z, foot in enumerate((9, 6, 11, 118, 11, 9, 9, 9, 9, 9), 129):
        expect(z, 68, (foot, 0, 0, 0, 0))
    changes = []
    for x, y, z, before, after in plan():
        v = read(x, y, z)
        if v == after:
            continue
        if v != before:
            raise ValueError(('R192 conflict', x, y, z, before, v))
        changes.append((x, y, z, after))
    for x, y, z, v in changes:
        A[z-oz, y-LOW, x-ox] = v
    return len(changes)
