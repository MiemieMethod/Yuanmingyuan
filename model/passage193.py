"""G1185 东出夹地至 G1829 北堍。只处理原三排路上的低叶和半踏末格。"""


def plan():
    # 数字采用 trial75/studyO 原块状态。仅剪垂入三格净空的两片叶，Y71 保留。
    return (
        (5174, 69, 785, 238, 0),
        (5174, 70, 785, 238, 0),
        # X5182 的三列半踏升到 69，北列同 Z784 一样落在两皮安山岩上。
        (5183, 67, 783, 9, 6),
        (5183, 68, 783, 2005, 6),
    )


def apply(A, LOW, *, ox=0, oz=0):
    def read(x, y, z):
        key = z-oz, y-LOW, x-ox
        if any(i < 0 or i >= n for i, n in zip(key, A.shape)):
            raise ValueError(('R193 bounds', x, y, z))
        return int(A[key])

    def expect(x, y, z, section):
        if tuple(read(x, y+i, z) for i in range(len(section))) != section:
            raise ValueError(('R193 anchor', x, y, z))

    expect(5174, 67, 785, (9, 0))
    expect(5174, 71, 785, (238, 238))
    expect(5183, 66, 783, (10,))
    expect(5183, 69, 783, (0, 0, 0))
    expect(5184, 68, 783, (11, 0, 0, 0))
    for z in (783, 784, 785):
        expect(5182, 67, z, (6, 13998, 0, 0, 0))
        if z > 783:
            expect(5183, 67, z, (6, 6, 0, 0, 0))

    changes = []
    for x, y, z, before, after in plan():
        v = read(x, y, z)
        if v == after:
            continue
        if v != before:
            raise ValueError(('R193 conflict', x, y, z, before, v))
        changes.append((x, y, z, after))
    for x, y, z, v in changes:
        A[z-oz, y-LOW, x-ox] = v
    return len(changes)
