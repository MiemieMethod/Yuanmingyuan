"""R205 夹河西岸。格位只对 studyQ，有冲突时整批拒写。"""
NAME = '四执事院西夹门旁中横房'
SOUTH = '四执事院南排房与东南门'
# 各用两个互不相交的31格记录窗。南侧归原物。
CASES = [('palace', NAME, x, 2334) for x in (792, 823)] + [
    ('palace', SOUTH, x, 2409) for x in (795, 826)]


def blocks():
    # 样016-1 西岸三段横排以南、进退七间以北。压缩进深，原小门与后院巷不动。
    axes = (789, 794, 800, 806, 812, 818, 822, 825)
    doors = {791, 792, 797, 798, 801, 805, 808, 809, 814, 815, 816, 820, 823}
    for x in range(789, 826):
        for z in (2333, 2336):
            if x == 803:
                continue
            if x in axes:
                # 柱础、柱与枋。南面正中三格用敞廊，原巷与旧取景透空。
                for y in range(69, 73):
                    yield x, y, z, 0, 7 if y == 69 else 149
            elif 800 < x < 818 and z == 2336:
                continue
            elif z == 2333 and x in doors:
                if x not in (814, 815):
                    yield x, 72, z, 0, 148
            else:
                yield x, 69, z, 0, 6538
                yield x, 70, z, 0, 16
                if x in (790, 795, 802, 804, 810, 813, 819, 824):
                    yield x, 71, z, 0, 149
                yield x, 72, z, 0, 148
    # 薄隔只下挂到梁下，留足门洞。东西山面接回既有墙。
    for x in axes[1:-1]:
        for z in (2334, 2335):
            yield x, 72, z, 0, 150
    for x in (789, 825):
        for z in (2334, 2335):
            for y in range(69, 73):
                yield x, y, z, 0, 6538 if y == 69 else (150 if y == 72 else 16)
    for x in range(788, 827):
        if not 802 <= x <= 804:
            for z in (2333, 2336):
                yield x, 73, z, 0, 148
            if x in axes:
                for z in (2332, 2334, 2335):
                    yield x, 73, z, 0, 150
            else:
                yield x, 73, 2332, 0, 11028
        # 两端贴界，不改外墙和原夹门瓦口。后坡止于南面两翼原檐前一格。
        for z in (2332, 2333, 2336):
            yield x, 74, z, 0, 23274
        for z in (2333, 2336):
            yield x, 75, z, 0, 23358
        for z in (2334, 2335):
            if x in (788, 826) or x in axes:
                yield x, 74, z, 0, 150
            yield x, 75, z, 0, 23274
        yield x, 76, 2335, 0, 23358

    # 西北折墙已有下檐，原先两座墙只角接。在瓦下补灰墙一柱，不出墙线。
    for y, state in enumerate((6538, 6538, 6538, 9216, 9216), 68):
        yield 786, y, 2337, 9 if y == 68 else 0, state

    # 西南墙趾、山面接头及东南门两脚。不到街面，不改变门槛。
    for z in range(2399, 2417):
        yield 786, 68, z, 9, 6538
    yield 787, 68, 2416, 11, 6538
    yield 786, 73, 2415, 23358, 23274
    for x in (830, 834):
        for z in (2414, 2415):
            yield x, 68, z, 11, 6538
    # 南排中进三间与两翼的檩空，各止于山面或原穿枋。
    for x in range(801, 818):
        yield x, 76, 2415, 0, 148
        if x not in (806, 812):
            yield x, 74, 2410, 0, 11028
    for a in (788, 794, 818, 824):
        for x in range(a + 1, a + 6):
            yield x, 75, 2416, 0, 148


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('zhishi205 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('zhishi205 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)
