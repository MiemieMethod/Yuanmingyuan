"""霞蔚楼后檐东墙。图2-2B-54两端第二础对两翼窗墙，见样021-23。
只收整两层外墙的柱位。四处附柱收作短木，南梯井上方不加横梁。
状态号限第66版 studyP。各格前后均为完整实体，邻接不变。
"""
BRICK, FOOT, PLASTER = 6538, 11165, 9216
FLOOR, BEAM_X, POST = 21, 177, 178


def edits197():
    x = 4317
    for z in (1508, 1556):
        # 北、南翼窗墙线向东到后檐。梁端收在柱头，夹层通板 Y77 不断。
        yield x, 70, z, BRICK, FOOT
        yield x, 78, z, FLOOR, POST
        for base in (70, 78):
            for y in range(base + 1, base + 6):
                yield x, y, z, PLASTER, POST
            yield x, base + 6, z, BEAM_X, POST

    for z in (1501, 1511, 1553, 1563):
        # 保留梁端短木。Z1563 下层接顺枋，梯井上方留空，书背和转台不动。
        yield x, 70, z, FOOT, BRICK
        yield x, 78, z, POST, FLOOR
        for base in (70, 78):
            for y in range(base + 1, base + 5):
                yield x, y, z, POST, PLASTER


def apply(A, low, ox=0, oz=0):
    """先验全部锚格，错版即退。局部复验可传窗口原点。"""
    pending = {}
    for x, y, z, old, new in edits197():
        key = z - oz, y - low, x - ox
        if key in pending or not all(0 <= i < n for i, n in zip(key, A.shape)):
            raise ValueError(('R197 window', x, y, z))
        state = int(A[key])
        if state != old:
            raise ValueError(('R197 anchor', x, y, z, state, old))
        pending[key] = new
    for key, new in pending.items():
        A[key] = new
    return len(pending)
