"""长春仙馆绿荫轩。依样016-3与一册图55释文，补东梢间前门、影壁及后金柱缝开关床罩。"""
NAME = '绿荫轩东梢间门罩'
LABEL = '绿荫轩'
CASES = [('palace', LABEL, 1037, 2312)]


def blocks():
    # 东次间东缝的南端。小门在前金柱后，贴屏收扇。
    # 中段保留原游线 607 的穿行净空，未封作方窗。
    for y, old in enumerate((21, 9216, 9216, 9216), 70):
        yield 1035, y, 2316, old, 0 if y < 73 else 150
        yield 1035, y, 2315, old, 149
    for y, leaf in enumerate((6373, 6373, 6117), 70):
        yield 1036, y, 2316, 0, leaf

    # 原图短横由门北肩伸向东山。沿原两格矮座升成挡视的木影壁。
    yield 1036, 71, 2315, 9630, 16
    yield 1036, 72, 2315, 11030, 16
    yield 1037, 72, 2315, 11030, 163
    for x in (1036, 1037):
        yield x, 73, 2315, 0, 148

    # 后金柱间，再利用西端旧倒挂和短枋。两扇沿罩口左右收入，三格中留明口。
    # 保留顺山床原木台、铺垫及南北两端。
    for x in (1036, 1040):
        for y in range(70, 73):
            yield x, y, 2307, 0, 163
    yield 1040, 73, 2307, 0, 7707
    for x in range(1037, 1041):
        yield x, 74, 2307, 0, 148
    yield 1038, 73, 2307, 0, 11028
    for x, dark, light in ((1037, 6405, 6085), (1039, 6389, 6069)):
        for y in (70, 71, 72, 73):
            yield x, y, 2307, 0, dark if y < 72 else light


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('lvyin216 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('lvyin216 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)
