"""福园两所中进，studyQ 末段。样017-1-2 详画西所小口，井位据各自井号。"""
NAME = '福园中进井院与耳房'
WING = '两所厢房及附屋'
WELLS = '两所东侧院井'
CASES = [('palace', WING, x, 2391) for x in (1894, 1932, 1983, 2020)]
CASES += [('palace', WELLS, x, 2376) for x in (1963, 2052)]


def blocks():
    # 四处小框在西所两厢朝院一侧。对照本院明间，用下裙上格的收扇。
    # 单扇厚 3/16，口中仍留两格中心线。东所省略门窗，不套西扇。
    for x in (1894, 1938):
        for a in (2378, 2403):
            for z, sill, panel in ((a, 6373, 5989), (a+1, 6357, 5973)):
                yield x, 70, z, 0, sill
                for y in (71, 72):
                    yield x, y, z, 0, panel

    # 低耳屋的前檐。北门南柱原顶 Y72，瓦底 Y74，收在原柱线上。
    # 南耳的南墙端已有压顶，止于其北一格。
    for x in (1895, 1937, 1983, 2025):
        yield x, 73, 2376, 0, 149
        for a in (2377, 2401):
            for z in range(a, a+5):
                yield x, 73, z, 0, 150

    # 井侧北耳背檐独取各所东厢。让出井前夹路，不在井边落柱。
    for x in (1947, 2035):
        for z in range(2376, 2382):
            yield x, 73, z, 0, 150

    # 各方井原盘四隅起半石，齐原水釜腰部。薄栏照旧，水位与土层不动。
    for x in (1949, 2038):
        for u in (x-1, x+1):
            for z in (2375, 2377):
                yield u, 69, z, 0, 14010


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('jingyuan208 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('jingyuan208 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)
