"""文源阁。内额、屏扆联与旧书庋厨有记载，开间中的坐标、尺寸与匣格均为推拟。"""
CASES = [('west', '文源阁汲古观澜内额与屏联', 1478, 738),
         ('west', '文源阁《古今图书集成》书厨', 1498, 748)]


def labels():
    # 沿用本阁外额的南向壁牌格式，原有题额不动。联文说、悦异读，联板留素。
    return [[1478, 76, 739, ['', '汲古觀瀾', '', '']]]


def edits221():
    # 底层案屏上方。额托贴合夹层底板，案后仍可东西横穿。
    for x in range(1475, 1482):
        end = x in (1475, 1481)
        yield x, 77, 738, 0, 148
        yield x, 76, 738, 0, 9220 if end else 19730
        if end:
            yield x, 75, 738, 0, 178
            for y in range(72, 75):
                yield x, y, 738, 0, 19730
    yield 1478, 76, 739, 0, 4813

    # 单独示意一段旧书厨。西面留两格陈书、两格掩板，止于东山内侧。
    # 不计入四部的架数，未改任何抽函、案、展示框和命令。
    for z in range(746, 752):
        yield 1498, 71, z, 0, 150
        yield 1498, 75, z, 0, 11030
        for y in range(72, 75):
            if z in (746, 751):
                state = 178
            elif z in (747, 748):
                state = 164 if y == 72 else (2096 if y == 73 else 11166)
            else:
                state = 21 if y == 72 else 163
            yield 1498, y, z, 0, state


def apply(A, low, ox=0, oz=0):
    def at(x, y, z):
        k = z - oz, y - low, x - ox
        if not all(0 <= p < n for p, n in zip(k, A.shape)):
            raise ValueError(('R221 window', x, y, z))
        return k

    # 先检原屏及承板、地板，防混入另一个分区底本。
    for x, y, z, old in ([(x, 78, 738, 21) for x in range(1475, 1482)]
                         + [(1498, 70, z, 21) for z in range(746, 752)]
                         + [(1476, 73, 738, 178), (1480, 73, 738, 178)]):
        if int(A[at(x, y, z)]) != old:
            raise ValueError(('R221 support', x, y, z))
    delta = {}
    for x, y, z, old, new in edits221():
        k = at(x, y, z)
        if k in delta or int(A[k]) != old:
            raise ValueError(('R221 anchor', x, y, z, int(A[k]), old))
        delta[k] = new
    for k, new in delta.items():
        A[k] = new
    return len(delta)
