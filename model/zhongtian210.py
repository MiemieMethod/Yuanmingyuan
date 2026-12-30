"""R210 第七景中天景物山侧小卷。既有内山列收楣、两侧阶脚收边。"""
NAME = '中天景物两山小卷横框与阶脚'
LABEL = '中天景物'
CASES = [('palace', LABEL, x, 2390) for x in (1784, 1816)]


def blocks():
    # 图119两小卷中间开口两旁有短框，内端借山柱。保留地面、门和外柱。
    for inner, passage, upper in ((1785,1784,7707), (1815,1816,7727)):
        for z in (2388,2392):
            yield inner,70,z,6538,11165
            for y in range(71,74):
                yield inner,y,z,9216,163
            yield inner,74,z,9216,133
            yield passage,73,z,upper,148
    # 东卷北侧多一笔，按上楣内收的半格处理。短画不作穿山门。
    yield 1816,73,2389,0,11028

    # 侧阶踏面不抬。内皮承石和外皮两端顺旧中带收口。
    for x,outer in ((1782,1781), (1818,1819)):
        for z in range(2388,2393):
            yield x,68,z,9 if z<2390 else 118,7 if z==2390 else 11165
        yield outer,68,2388,9,11165
        yield outer,68,2392,118,11165


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('zhongtian210 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('zhongtian210 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)
