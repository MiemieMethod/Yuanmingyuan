"""含经堂东路北穿堂、东耳与戏楼。studyP 终端补木，状态号限本版。
样021-23 嘉庆十九年改贴及发掘限定各房关系，枋向、颜色和门上收头为推拟。
"""
DARK_BOARD, DARK_Z = 21, 150
RED_X, RED_Y, RED_Z = 183, 184, 185


def edits195():
    # G685 南内檐门边接上纵枋，明间柱与净口不变。
    for x in (4292, 4300):
        yield x, 75, 1453, 0, DARK_BOARD
    # 东耳外山窗上，顺三个原伸头之间收两段。北廊借道仍通。
    for z in (1441, 1442, 1444, 1445):
        yield 4318, 75, z, 0, DARK_Z

    # G687 后场两层的两外柱。横接侧柱，向南接到原横梁，避过横梯净空。
    for x, outer in ((4287, 4286), (4305, 4306)):
        for y in (77, 85):
            yield x, y, 1399, 0, RED_X
            yield outer, y, 1399, 0, RED_X
            yield x, y, 1400, 0, RED_Z
    # 仅在上台四柱轴顶补短木，接原抹角内收处和内侧纵枋。
    for x in (4287, 4292, 4300, 4305):
        yield x, 86, 1399, 0, RED_Y


def apply(A, low, ox=0, oz=0):
    """先验全部锚格，错版即退。局部复验可传窗口原点。"""
    pending = {}
    for x, y, z, old, new in edits195():
        key = z - oz, y - low, x - ox
        if key in pending or not all(0 <= i < n for i, n in zip(key, A.shape)):
            raise ValueError(('R195 window', x, y, z))
        state = int(A[key])
        if state != old:
            raise ValueError(('R195 anchor', x, y, z, state, old))
        pending[key] = new
    for key, new in pending.items():
        A[key] = new
    return len(pending)
