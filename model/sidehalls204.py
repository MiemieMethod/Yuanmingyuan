"""大宫门东夹道。接原柱头、后檐及东院退间，不改房址、门底或题签。"""


def spans(cols):
    for left, right in zip(cols, cols[1:]):
        yield from range(left+1, right)


def blocks():
    # 西院五间横房，原脊檩与瓦层在 Y79 重合。降到现有脊柱头高度相接。
    cols = (1399, 1404, 1409, 1415, 1420, 1425)
    for z in (2576, 2599, 2620, 2641):
        for x in spans(cols):
            yield x, 78, z, 0, 148
            yield x, 75, z-5, 0, 11028

    # 东院南三排后檐各有收分，止于现有山面。它们在瓦下已有脊木。
    for z, axes in ((2623, (1447, 1452, 1458, 1464)),
                    (2637, (1448, 1453, 1458, 1463)),
                    (2650, (1447, 1453, 1458, 1462))):
        for x in spans(axes):
            yield x, 75, z-4, 0, 11028

    # 丁字屋，后坡贯通。前坡西止咬合处，东起退间，不横过纵翼。
    for x in spans((1444, 1448, 1451, 1455, 1458, 1462, 1469, 1474, 1478, 1482, 1486)):
        yield x, 75, 2573, 0, 11028
        if x < 1461 or x > 1469:
            yield x, 75, 2583, 0, 11028
    for z in spans((2583, 2586, 2591, 2596, 2601, 2606)):
        for x in (1460, 1469):
            yield x, 75, z, 0, 11028

    # 两院对口。向巷只补原挑头之间，东门多一层内进，止于两边原木。
    for x in (1432, 1442):
        yield x, 73, 2598, 0, 11028
    for z in range(2597, 2600):
        yield 1445, 73, z, 0, 11028


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('sidehalls204 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('sidehalls204 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)
