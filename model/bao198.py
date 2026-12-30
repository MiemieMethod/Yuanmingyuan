"""抱朴草堂，studyP 末段实格差。局部中心仅供 lay62 捕获，原站位不动。"""


def cases():
    return [('west', '抱朴草堂区域', 1767, 1346),
            ('west', '抱朴草堂院东附屋', 1834, 1356),
            ('west', '抱朴草堂南排房', 1772, 1371)]


def blocks():
    # 样1203及样1704。旧横垣在西山正中，今收向三间南角。
    # 保留西侧短房、原墙转折的共用瓦边及山面脚石。
    brick, white, tile, edge = 6538, 9216, 23274, 23358
    profile = (brick, white, white, tile, edge)
    for x in range(1761, 1774):
        for y, val in enumerate(profile, 69):
            old = 11165 if x == 1773 and y == 69 else 0
            yield x, y, 1344, val, (edge if x == 1761 and y == 72 else old)
            if y == 69 and x in (1761, 1765):
                old = 2005
            if x != 1773 or y != 69:
                yield x, y, 1348, old, val
        if x != 1761:
            for z in (1343, 1345):
                yield x, 72, z, edge, 0
            yield x, 72, 1347, 0, edge
        yield x, 72, 1349, 0, edge

    for z in range(1345, 1349):
        for y, val in enumerate(profile, 69):
            yield 1760, y, z, edge if z == 1345 and y == 72 else 0, val
        yield 1759, 72, z, 0, edge
        if z in (1346, 1347):
            yield 1761, 72, z, 0, edge
    yield 1760, 72, 1349, 0, edge

    # 样1704、故宫书00005462。沿横屋东山单界向南，接既有街后折墙。
    # 起头入旧托木下，沿用原散水、檐枋，不再叠造一层屋面。
    for y in range(70, 73):
        yield 1834, y, 1345, 0, white
    for z in range(1346, 1368):
        for y, val in enumerate((brick, white, white, white, 150, edge), 69):
            yield 1834, y, z, 0, val

    # 样1203、书00005462。南排西端斜收，岸线内只做出露的脚石，不据以起高墙或添门。
    # 西端接小亭石沿，东头没入原路高程。全在陆上，保留 X1775 山前脚位。
    for x, z in ((1769, 1368), (1770, 1368), (1770, 1369), (1770, 1370),
                 (1771, 1370), (1771, 1371), (1772, 1371), (1772, 1372),
                 (1773, 1372), (1774, 1372)):
        if x < 1772:
            yield x, 67, z, 0, 2353 if (x, z) in ((1769, 1368), (1770, 1370)) else 6
        yield x, 68, z, 0, 7 if x < 1774 else 6


def apply(A, low, ox=0, oz=0):
    if ox > 1759 or oz > 1343 or low > 67 or ox + A.shape[2] <= 1834 or oz + A.shape[0] <= 1372 or low + A.shape[1] <= 74:
        raise ValueError('bao198 bounds')
    pending = {}
    for x, y, z, old, new in blocks():
        key = z-oz, y-low, x-ox
        actual = int(A[key])
        if actual == new:
            continue
        if actual != old or key in pending:
            raise ValueError(('bao198 conflict', x, y, z, actual, old))
        pending[key] = new
    for key, value in pending.items():
        A[key] = value
    return len(pending)
