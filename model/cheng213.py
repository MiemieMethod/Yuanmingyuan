"""澄光阁北窗内檐。修单记上檐两边游廊共四间，北列借位、梯头木架均推拟。"""
CASES = [('changchun', '澄光阁', 4006, 799), ('changchun', '澄光阁', 4030, 799)]


def edits213():
    for side in (-1, 1):
        # 既有上层窗柱至内柱，补齐压在旧倒挂之上的两格短梁。
        for offset in (4, 12):
            x = 4018 + side * offset
            yield x, 84, 798, 0, 150
            yield x, 84, 799, 0, 150
            yield x, 83, 798, 0, 9905
        # 两梢间顺内柱线接至山面。保留南侧栏杆和三列踏步，栏头收作立柱。
        u = 4018 + side * 16
        for k in range(13, 19):
            yield 4018 + side * k, 84, 800, 0, 148
        for dx, fence, shoulder in ((-2, 11611, 9945), (2, 11596, 9965)):
            for y in range(79, 84):
                yield u + dx, y, 800, fence if y == 79 else 0, 149
            yield u + dx // 2, 83, 800, 0, shoulder


def apply(A, low, ox=0, oz=0):
    delta = {}
    for x, y, z, before, after in edits213():
        k = z - oz, y - low, x - ox
        if k in delta or not all(0 <= j < n for j, n in zip(k, A.shape)):
            raise ValueError(('R213 window', x, y, z))
        v = int(A[k])
        if v != before:
            raise ValueError(('R213 anchor', x, y, z, v, before))
        delta[k] = after
    for k, v in delta.items():
        A[k] = v
    return len(delta)
