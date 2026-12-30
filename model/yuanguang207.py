"""元光门东岸角门和读书舍东夹院。studyQ 末段，不复写房排、门扇和路。"""
NAME = '读书舍东夹院隔墙小门'
CASES = [('palace', '元光门东岸角门', 1783, 2239),
         ('palace', '读书舍值房与游廊', 1829, 2386),
         ('palace', NAME, 1822, 2403)]


def blocks():
    # 样017-1-14与017-4-2。东岸陆门原有两道悬挑和南门枕。北檐不压三格正踏。
    for x in (1781, 1785):
        yield x, 68, 2237, 9, 6
        yield x, 69, 2237, 0, 7
        yield x, 73, 2238, 0, 11028
    for z in (2237, 2241):
        for x in (1779, 1780, 1782, 1783, 1784, 1786, 1787):
            yield x, 74, z, 0, 148

    # 样017-4-4。东值房北折附屋与纵屋相接，保留两坡高差和折沟出水。
    for z in range(2382, 2386):
        yield 1829, 76, z, 0, 23358
    for x in range(1825, 1829):
        yield x, 68, 2387, 9, 6538

    # 第四间南横隔止于横梁，补到脊檩下。双笔限于原界，不隔出第二条巷。
    for x in (1832, 1833, 1834):
        yield x, 75, 2403, 0, 16
    # 横墙由廊檐收进东值房。两端压顶与枋相接，门心续瓦帽，原来南北面路不断。
    for x in (1818, 1828):
        yield x, 73, 2403, 23358, 23274
        yield x, 74, 2403, 0, 148
    for x in (1821, 1822, 1823):
        yield x, 74, 2403, 0, 23358


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('yuanguang207 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('yuanguang207 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)
