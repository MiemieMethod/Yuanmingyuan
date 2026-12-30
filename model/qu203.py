"""R203 曲院西北折廊。保持北房西山、原墙脚和河岸，按旧廊续檐。"""


def cases():
    return [('west', '曲院风荷西北沿溪折廊', 1841, 1442)]


def blocks():
    # 沿原廊横向四格柱距。转角一跨、向东两跨，三跨同举架。非原图间数。
    axes = (1834, 1838, 1842, 1846)
    pier = (11165, 184, 184, 10324)
    for x in range(1834, 1847):
        for z in (1441, 1442, 1443):
            low = (z == 1441 and x <= 1836) or (z == 1442 and x == 1834)
            if low:
                yield x, 67, z, 9, 6
            yield x, 68, z, 0 if low else 9, 6
            if x != 1846:  # 北房旧石沿
                yield x, 69, z, 0, 6538
            if z == 1441 and x in axes:
                for y, code in enumerate(pier, 70):
                    yield x, y, z, 0, code
            elif z == 1441 or x == 1834:
                yield x, 70, z, 0, 148 if z == 1441 else 150
            if x in axes or z == 1441:
                yield x, 74, z, 0, 150 if x in axes else 148
            yield x, 75, z, 0, 23274
        # 不凿穿粉墙。原独立墙帽并入檐下，柱与旧廊对位。
        if x > 1838:
            for z in (1443, 1445):
                yield x, 72, z, 23358, 0
            for y, old in enumerate((9216, 9216, 23274, 23358), 70):
                new = pier[y-70] if x in axes else 9216
                if old != new:
                    yield x, y, 1444, old, new
            yield x, 74, 1444, 0, 150 if x in axes else 148
            yield x, 75, 1444, 23358 if x == 1839 else 0, 23274
            if x > 1839:
                yield x, 75, 1445, 0, 23358
        yield x, 75, 1440, 0, 23358
        yield x, 76, 1441, 0, 23358
        yield x, 76, 1442, 0, 22863
        yield x, 76, 1443, 0, 22863 if x == 1836 else 23358
    for z in (1441, 1442, 1443):
        yield 1833, 75, z, 0, 23358


def apply(A, low, ox=0, oz=0):
    if (ox > 1833 or oz > 1440 or low > 67 or ox+A.shape[2] <= 1846
            or oz+A.shape[0] <= 1445 or low+A.shape[1] <= 76):
        raise ValueError('qu203 bounds')
    pending = {}
    for x, y, z, old, new in blocks():
        key = z-oz, y-low, x-ox
        actual = int(A[key])
        if actual == new:
            continue
        if actual != old or key in pending:
            raise ValueError(('qu203 conflict', x, y, z, actual, old))
        pending[key] = new
    for key, value in pending.items():
        A[key] = value
    return len(pending)
