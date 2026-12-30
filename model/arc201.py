"""R201 / palace. 东池弧墙夹院。沿 G1989 南墙东出，不接入更南的街路。"""


def blocks():
    # 书00005462 北上，弧足以东仍有短墨，线末在跨路框之前。
    # X1614 已有弧足。延用旧身、旧瓦断面，最东一格收砖端。
    for x in range(1615, 1636):
        yield x, 68, 2952, 11 if x == 1617 else 9, 6538
        plant = {1618: 2077, 1621: 2006, 1622: 2005}.get(x, 0)
        yield x, 69, 2952, plant, 7 if x == 1635 else 14
        for y in (70, 71, 72):
            yield x, y, 2952, 0, 6538 if x == 1635 else (14 if y == 70 else 9216)
        yield x, 73, 2952, 23358 if x == 1615 else 0, 23274
        if x > 1615:
            for z in (2951, 2953):
                yield x, 73, z, 0, 23358
    yield 1636, 73, 2952, 0, 23358

    # 弧内两个短框沿用三格开口。已设柱础和檐枋之间各补两格竖木。
    for x, mid in ((1572, 2907), (1589, 2936)):
        for z in (mid - 2, mid + 2):
            for y in (70, 71):
                yield x, y, z, 0, 149


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= i < n for i, n in zip(ijk, A.shape)):
            raise ValueError(('arc201 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('arc201 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)
