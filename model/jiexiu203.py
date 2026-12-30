"""接秀山房两楼。贴原梯梁补斜托木，南楼板槛上组扇，旧开启扇留空。"""

CASES = [('fuhai', '接秀山房北段两楼及游廊', 3216, 1418),
         ('fuhai', '接秀山房北段两楼及游廊', 3221, 1496)]


def edits203():
    # 两列旧梯向北升。每个新托木顶接梯边，下坡面贴前一级的侧梁。
    # 临东墙端续扶手，西侧原有半级可由楼板踏上，保留该柱帽和相邻构件。
    for x0, z0, upper, n in ((3215, 1416, 79, 3), (3222, 1497, 77, 2)):
        for x in (x0, x0 + 3):
            for j in range(n):
                yield x, upper - 3 - j, z0 + 1 + j, 0, 9925
        yield x0 + 3, upper, z0 + 1, 11060, 11588
        yield x0 + 3, upper, z0 + 2, 11596, 11588

    # 南楼朝山一侧和向湖一侧。以原五格净跨分两段，中置一梃。
    # 全窗下两格高取透片，上段横棂。向湖的两组原支窗只换两侧边材，不堵扇口。
    for x in (3217, 3226):
        for y in (71, 78):
            for z in (1488, 1500):
                if x == 3226 and z == 1500:
                    continue
                raised = x == 3217 and (z, y) in ((1488, 78), (1500, 71))
                for dz in range(5):
                    old = (11448, 9263, 11456, 9263, 11452)[dz]
                    if x == 3226 and dz % 2 == 0:
                        old += 160
                    for h in range(3):
                        if raised and dz % 2 and h < 2:
                            continue
                        if dz == 2 or (raised and h < 2):
                            new = 163
                        elif h == 2:
                            new = 11604 if x == 3226 else 11444
                        else:
                            new = 9251
                        yield x, y + h, z + dz, old, new

    # 近梯的东南窗。保留梯头高窗、下层高槛、上层腰板及西接梯柱的片。
    yield 3226, 72, 1501, 9254, 9250
    for z, old_lo, old_hi in ((1502, 11455, 11448), (1503, 9263, 9263), (1504, 11452, 11452)):
        yield 3226, 72, z, old_lo, 163 if z == 1502 else 9251
        yield 3226, 73, z, old_hi, 163 if z == 1502 else 11444
    for i, old in enumerate((11448, 9263, 11456, 9263, 11452)):
        yield 3226, 79, 1500 + i, old, 163 if i == 2 else 9251
        yield 3226, 80, 1500 + i, old, 163 if i == 2 else 11444


def apply(A, low, ox=0, oz=0):
    pending = {}
    for x, y, z, old, new in edits203():
        key = z - oz, y - low, x - ox
        if key in pending or not all(0 <= i < n for i, n in zip(key, A.shape)):
            raise ValueError(('R203 window', x, y, z))
        state = int(A[key])
        if state != old:
            raise ValueError(('R203 anchor', x, y, z, state, old))
        pending[key] = new
    for key, new in pending.items():
        A[key] = new
    return len(pending)
