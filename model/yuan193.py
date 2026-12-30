"""元光门西南横屋，studyP 合成末段。道光河道图定房界，石面和踏步推配。"""


def blocks():
    # 横屋陡台下沿。只包露出两皮，南踏道背后保留原土芯。
    for z in range(2236, 2247):
        for x in range(1714, 1735):
            if z == 2246 and 1722 <= x <= 1726:
                continue
            if z in (2236, 2246) or x in (1714, 1734):
                yield x, 69, z, 10, 14  # dirt -> cobblestone
                yield x, 70, z, 10, 6   # dirt -> andesite
    # 后巷北壁就原墙接石脚，东端沿折点接回低墙；巷地不垫高。
    yield 1704, 69, 2234, 10, 14
    for x in range(1704, 1735):
        yield x, 69, 2233, 10, 14
    yield 1734, 70, 2233, 10, 14
    for x in range(1734, 1741):
        for y in (69, 70):
            yield x, y, 2234, 10, 14
    for x, z in ((1740, 2235), (1741, 2235), (1742, 2235), (1742, 2236)):
        for y in (69, 70):
            yield x, y, z, 10, 14
    for x in range(1743, 1746):
        yield x, 69, 2236, 10, 14
    for x in range(1745, 1748):
        yield x, 69, 2237, 10, 14
    # 从西坡旧线到横屋正阶，三个整级抽换为散踏，避开低滩和已有站脚。
    for x, y, z in ((1705, 67, 2255), (1710, 67, 2255), (1713, 68, 2253)):
        yield x, y, z, 0, 13998  # andesite_slab, bottom, dry


def apply(A, low, ox=0, oz=0):
    """仅换西岸的既有立面和三个干岸踏点。读完所有接口后再落格。"""
    def at(x, y, z):
        i = z-oz, y-low, x-ox
        if not all(0 <= k < n for k, n in zip(i, A.shape)):
            raise ValueError(('yuan193 window', x, y, z))
        return i

    def check(x, y, z, old):
        b = int(A[at(x, y, z)])
        if b != old:
            raise ValueError(('yuan193 interface', x, y, z, old, b))

    for x, y, z, state in ((1705, 66, 2255, 1), (1710, 66, 2255, 6),
                           (1713, 67, 2253, 20940), (1724, 72, 2247, 7120),
                           (1734, 69, 2235, 0), (1734, 71, 2234, 14)):
        check(x, y, z, state)
    edits = []
    for x, y, z, old, new in blocks():
        if int(A[at(x, 65, z)]) == 80:
            raise ValueError(('yuan193 water', x, z))
        if old == 0:
            check(x, y+1, z, 0)
            check(x, y+2, z, 0)
        elif z >= 2236 and x <= 1734:
            check(x, 71, z, 6538)
        else:
            check(x, 71, z, 14)
        i = at(x, y, z)
        if A[i] != new:
            check(x, y, z, old)
            edits.append((i, new))
    for i, new in edits:
        A[i] = new
    return len(edits)
