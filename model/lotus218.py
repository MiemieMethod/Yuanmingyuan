"""R218 曲院风荷。只在旧方亭柱线补次柱、栏下枋与檐下短枋。"""
AREA = 'west'
NAME = '饮练长虹亭'
X, ZC = 2027, 1876


def cases():
    return [(AREA, NAME, X, ZC)]


def bays():
    # 各面由角柱向心依次为一格栏、次柱、栏端。方向用于校验既有栏杆。
    for i in (-1, 1):
        for j in (-1, 1):
            yield X+5*i, ZC+3*j, 0, j, 5836
            yield X+3*i, ZC+5*j, i, 0, 5831


def blocks():
    # 角柱、栏端、台口、题额、灯、明窗及进出轴皆留旧。
    for x, z, dx, dz, fence in bays():
        yield x, 70, z, 11030, 5
        yield x, 71, z, fence, 181
        for y in (72, 73, 74):
            yield x, y, z, 0, 181
        yield x+dx, 70, z+dz, 11030, 16
        for t in (-1, 1):
            yield x+t*dx, 74, z+t*dz, 0, 11028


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
