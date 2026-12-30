"""R230。图7东穿堂背后同轴两道墙门，沿原门垛向墙面收扇。"""
NAME = '东小院两横门及东折廊中门收扇'
CASES = [('palace','东小院正房及倒座',1391,2460),('palace','东小院正房及倒座',1391,2483),
         ('palace','东折廊',1377,2419)]


def folded(z):
    # 原抱框在 X1389、1393。薄板朝北贴墙，四格高。
    for x in (1387,1388,1394,1395):
        for y in range(69,73):
            yield x, y, z, 0, 6357


def inner():
    yield from folded(2459)


def outer():
    yield from folded(2482)


def corridor():
    # 东向踏跺外两侧沿廊柱收扇。不封折角或纵向旧道。
    for x in (1378,1379):
        for z,state in ((2417,6357),(2421,6373)):
            for y in range(70,74):
                yield x,y,z,0,state


def blocks():
    yield from inner()
    yield from outer()
    yield from corridor()


def apply(A, LOW, x0=0, z0=0):
    pending = []
    for x, y, z, old, new in blocks():
        ijk = z - z0, y - LOW, x - x0
        if not all(0 <= j < n for j, n in zip(ijk, A.shape)):
            raise ValueError(('ting230 extent', x, y, z))
        actual = int(A[ijk])
        if actual == new:
            continue
        if actual != old:
            raise ValueError(('ting230 conflict', x, y, z, actual, old))
        pending.append((ijk, new))
    for ijk, state in pending:
        A[ijk] = state
    return len(pending)

