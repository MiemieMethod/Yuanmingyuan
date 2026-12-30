"""九洲清晏如意桥。569 文件137表6、139图106、107。仅替换两座下的埋藏格。
图中地丁细密，网格不能逐根表示。每座取九个样点，木材状态只代指柏木。
"""
# 南北桥座在冻结模型中的投影。中间 Z2211..2221 属通水孔，绝不落桩。
SEATS = ((2203, 2210), (2222, 2229))
SAMPLES = ((2204, 2207, 2209), (2223, 2225, 2228))


def apply(A, low, ox=0, oz=0, book=None):
    from blockstates import AIR, NAME, WATER, sid

    if (ox > 1457 or oz > 2202 or low > 58 or ox + A.shape[2] <= 1465
            or oz + A.shape[0] <= 2230 or low + A.shape[1] <= 71):
        raise ValueError('如意桥局部窗口须含两堍、座底与中孔')
    def get(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    brick, plate, peg = map(sid, ('stone_bricks', 'smooth_stone', 'spruce_log[axis=y]'))
    rock, earth = sid('stone'), sid('dirt')
    # 先验桥和覆土，再同时落两座。遇到异物不进行局部覆盖。
    for x in range(1458, 1465):
        for z in range(2211, 2222):
            if (get(x, 65, z) != WATER or get(x, 66, z) != AIR
                    or get(x, 71, z) != sid(('stripped_dark_oak_log' if x in (1458, 1464)
                                              else 'stripped_spruce_log') + '[axis=z]')):
                raise ValueError(('如意桥孔或通板有变', x, z))

    pending = []
    for (start, stop), levels in zip(SEATS, SAMPLES):
        for z in range(start, stop+1):
            for x in range(1458, 1465):
                # 将原桥基最底一层换材示装板石，不向下另叠石层。
                if get(x, 62, z) != brick or get(x, 58, z) != rock:
                    raise ValueError(('桥座或下承有变', x, z))
                for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if get(x+dx, 61, z+dz) not in (earth, rock, brick, plate):
                        raise ValueError(('原地基外露', x, z))
                sample = x in (1459, 1461, 1463) and z in levels
                for y in (61, 60, 59):
                    old = (brick if y == 61 else earth if y == 60 and
                           (z == 2210 or (z == 2209 and x <= 1461)) else rock)
                    target = plate if y == 61 else peg if sample else old
                    now = get(x, y, z)
                    if now == target:
                        continue
                    if now != old:
                        raise ValueError(('原桥座下有异物', x, y, z, NAME[now]))
                    pending.append([x, y, z, target])
    if len(pending) not in (0, 148):
        raise ValueError('如意桥座下存在局部重叠，请核验后再合并')
    for x, y, z, k in pending:
        A[z-oz, y-low, x-ox] = k
    if book is not None:
        book.extend(pending)
    return len(pending)
