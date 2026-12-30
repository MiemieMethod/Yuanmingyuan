"""买卖街北街。样1704西列背巷三格，不把外折的单线作第二排房。"""
AREA = 'west'
NAME = '北街西列背巷配房'
X, ZC = 1826, 1149
FRAMES = (1142, 1147, 1152, 1157)


def cases():
    return [(AREA, NAME, X, ZC)]


def blocks():
    # 正身留巷，原西岗不动。单层三间，东明间用半级收门，南北山封实。
    for z in range(1142, 1158):
        for x in range(1823, 1829):
            outer = x in (1823, 1828)
            end = z in (1142, 1157)
            opening = x == 1828 and 1148 <= z <= 1151
            yield x, 69, z, 0, (11126 if opening else 7 if outer or end else 16)
            if outer and z in FRAMES:
                for y in range(70, 74):
                    yield x, y, z, 0, 163
            elif end or x == 1823:
                for y in range(70, 74):
                    yield x, y, z, 0, (6538 if y == 70 else 9216)
            elif outer and not opening:
                yield x, 70, z, 0, 16
                yield x, 73, z, 0, 150
                if z in (1144, 1155):
                    for y in (71, 72):
                        yield x, y, z, 0, 163
            if z in FRAMES or outer:
                yield x, 74, z, 0, 148 if z in FRAMES else 150
            # 原后院北檐在末榀占三格，两坡相抵，保留原檐。
            if z == 1157 and x >= 1827:
                continue
            yield x, 75, z, 0, 23274
            if x in (1824, 1827):
                yield x, 76, z, 0, 23358
            if x in (1825, 1826):
                yield x, 76, z, 0, 23274
                yield x, 77, z, 0, 23358
        yield 1822, 75, z, 0, 23358
        if z != 1157:
            yield 1829, 75, z, 0, 23358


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
