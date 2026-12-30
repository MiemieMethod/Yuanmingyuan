"""洞天深处，两岛横溪。补木面下的边承，不改桥面、桩、水及原净道。"""
NAME = '后天不老两桥板下承木'
MID = '后天不老横溪中桥'
EAST = '后天不老东木板桥'
CASES = [('palace', MID, 1800, 2360), ('palace', EAST, 1821, 2360)]


def middle():
    # 旧肩横木在 Z2350、2360、2371。半厚边承压在中桩内肩，中央三格全高留水。
    for x in (1798, 1802):
        for z in range(2351, 2371):
            yield x, 68, z, 0, (150 if z == 2360 else 11028)


def east():
    # 两道原横木不动，梁头分别抵北南折坡承木。
    for x in (1820, 1822):
        for z in range(2354, 2368):
            if z not in (2356, 2365):
                yield x, 69, z, 0, 150


def blocks():
    yield from middle()
    yield from east()


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('dong225 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('dong225 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)

