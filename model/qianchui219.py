"""前垂天贶台沿、石踏和顺山房相接处。样017-4-4平面，早绢本参照台脚。"""
NAME = '前垂天贶台帮、阶侧散石与两山廊端'
CASES = [('palace', '前垂天贶', 1800, 2434),
         ('palace', '东西顺山房', 1769, 2437),
         ('palace', '东西顺山房', 1831, 2437)]


def blocks():
    # 明间原七列阶不变。台明两角留整石，角间用杂色石示旧画的分缝。
    for x, stones in ((1786, (6, 20940, 14, 6, 535, 6, 14, 20940, 6, 14, 6)),
                      (1804, (14, 6, 20940, 6, 14, 6, 535, 20940, 6, 14, 6))):
        for i, stone in enumerate(stones):
            yield x+i, 69, 2441, 11165, stone

    # 明间前浅石外缘折回，不占横路，不改中间各踏的方向或高度。
    for x, z, rock in ((1796, 2442, 11114), (1797, 2443, 13998),
                       (1803, 2443, 11114), (1804, 2442, 13998)):
        yield x, 69, z, 0, rock

    for q in (-1, 1):
        # 前殿与顺山房各自落地。墙下原露木板，砖裙下用砖，柱下用整石。
        for z in range(2430, 2439):
            yield 1800+15*q, 69, z, 16, 11165 if z in (2430, 2434, 2438) else 6538
        yield 1800+15*q, 69, 2440, 16, 11165
        for z in range(2435, 2440):
            yield 1800+17*q, 69, z, 16, 6538

        # 两山之间原来有一道悬缝。顺旧枋向南接檐，只动通槛以上。
        for z in range(2438, 2441):
            yield 1800+16*q, 75, z, 0, 135
        yield 1800+16*q, 76, 2438, 0, 135


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('qianchui219 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('qianchui219 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)
