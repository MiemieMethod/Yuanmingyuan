"""如意馆旧址东库院。道光改样北墙短框按早画合扇，东墙只收边。"""
NAME = LABEL = '如意馆东库院北墙板门与东垣短框'
CASES = [('palace', LABEL, 2035, 2279)]


def blocks():
    # 样017-1-2 北墙中分，内院所见的合扇参照绢本。全截面仍合。
    for x in range(2034, 2038):
        jamb = x in (2034, 2037)
        yield x, 69, 2279, 14, 11165 if jamb else 7
        for y in (70, 71, 72):
            panel = 163 if y == 71 else 16
            yield x, y, 2279, 14 if y == 70 else 9216, 149 if jamb else panel
        yield x, 73, 2279, 9216, 148
        # 早画门顶略高于两侧墙帽，只抬半格，不设门楼。
        yield x, 75, 2279, 0, 23358
        for z in (2278, 2280):
            yield x, 73, z, 0, 11028
        yield x, 68, 2280, 9, 11165 if jamb else 7
    # 院东界朝巷的几笔短横只表为嵌框。中间留原墙芯与勒脚，夹道净宽不减。
    for z in range(2287, 2291):
        if z in (2287, 2290):
            yield 2043, 69, z, 14, 11165
            yield 2043, 70, z, 14, 149
            yield 2043, 71, z, 9216, 149
        yield 2043, 72, z, 9216, 150


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('kumian211 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('kumian211 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)
