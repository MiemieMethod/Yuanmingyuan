"""第六景。富春楼后阶按样002-12石笔收边。东小院按复原平面接两面明间，石形、排缝推拟。"""
NAME = '富春楼北阶与竹林清响院路'
LABEL = '富春楼'
CASES = [('palace', LABEL, 1551, 2283), ('palace', '竹林清响', 1615, 2274)]


def blocks():
    # 石脚局限在北阶的外肩，保留原七格踏步与五格引路。
    half = 13998
    for x, z, stone in (
        (1546, 2273, 6), (1547, 2273, 1),
        (1546, 2272, 6), (1547, 2272, half), (1546, 2271, half),
        (1555, 2273, 6), (1556, 2273, half),
        (1555, 2272, 1), (1556, 2272, half), (1555, 2271, half)
    ):
        yield x, 69, z, 0, stone
    yield 1546, 70, 2273, 0, half

    # 西口原砖面接丁字引路。南端留原有一格草沿及站位，阶身不延长。
    for x in range(1604, 1617):
        for z in range(2284 if x >= 1614 else 2287, 2290):
            mid = x == 1615 or (x < 1615 and z == 2288)
            yield x, 68, z, 9, 7 if mid else 6538


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('fuchun214 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('fuchun214 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)
