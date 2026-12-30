"""坐石临流。旧水位、八柱、刻面和踏板原位，仅处理岩基、阶侧和屏座断面。"""
AREA = 'west'
NAME = '坐石临流'


def cases():
    return [(AREA, NAME, 1724, 1300)]


def blocks():
    # 571/42、43 须弥座两侧束腰。顶层留给原石屏和背纹，中心仍由通石承托。
    yield 1723, 70, 1293, 6541, 7180
    yield 1725, 70, 1293, 6541, 7160
    # 5/270、271 天然岩基，旧亭改柱后仍临石溪。只接东西柱下的断面。
    # 以现地岗脚和既有岩边为限，柱下两格入土为推拟，不掏岩槽。
    for x in (1716, 1732):
        for z in (1297, 1303):
            yield x, 66, z, 10, 6
            yield x, 67, z, 10, 6
        for z in range(1296, 1300 if x == 1716 else 1302):
            yield x, 68, z, 9, 6
    # 旧西阶三列全留。两角降半格，石肩各收两块，不上抬走线。
    for z in range(1296, 1299):
        yield 1715, 68, z, 9, 6
    for z in (1296, 1304):
        yield 1715, 69, z, 11165, 13692
    for z in (1297, 1298, 1302, 1303):
        yield 1715, 70, z, 0, 13998 if z in (1297, 1303) else 14010


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        key = z-z0, y-LOW, x-x0
        found = int(A[key])
        if found == new:
            continue
        if found != old:
            raise ValueError((NAME, x, y, z, old, found, new))
        pending.append((key, new))
    for key, new in pending:
        A[key] = new
    return len(pending)

