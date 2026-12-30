"""第23景。互妙楼东廊外，依样044-3的石纹、水口签和短框概括；不接外河。"""
AREA = 'west'
NAME = '互妙楼东廊外水口叠石'
X, ZC = 1235, 1095


def cases():
    return [(AREA, NAME, X, ZC)]


# 北高南低，按半格计。南端西弯，东部留给原图小方框。
SHOULDER = (
    ".......1.",  # X1231..1239, Z1087
    "......452",
    ".....3463",
    "....22443",
    "....3232.",
    "...2442..",
    ".23231...",
    "142......",
    "232......",
    ".1.......",
)


def blocks():
    # 方框外的石脚按原草面分列。石件不下探水位，也不在院墙上凿洞。
    for dz, row in enumerate(SHOULDER):
        for dx, h in enumerate(row):
            if h == '.':
                continue
            x, z = 1231+dx, 1087+dz
            height = int(h)
            yield x, 68, z, 9, (2353 if height <= 2 else 1)
            for i in range(height//2):
                yield x, 69+i, z, 0, (20940 if i == 0 else 6)
            if height%2:
                yield x, 69+height//2, z, 0, 13998
    # 低石缘方口。新砌面内保留一格暗底，方向、供排和启闭未定。
    for x in range(1234, 1237):
        for z in range(1094, 1097):
            old = 11 if z == 1094 and x >= 1235 else 9
            if (x, z) == (X, ZC):
                yield x, 68, z, old, 20940
            else:
                yield x, 68, z, old, 6
                yield x, 69, z, 0, 13998
    # 互妙楼东第一段廊北侧短线，下承整石，中踏对准原柱间。
    for x in range(1228, 1231):
        yield x, 68, 1097, 9, 6
        yield x, 69, 1097, 0, 13998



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
