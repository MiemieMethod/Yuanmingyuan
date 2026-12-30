"""R201 只改桥西折楼之南、司房之北两间的东立面。楼、山墙、后巷照旧。"""


def cases():
    return [('west', '南街桥西折楼南二间铺面', 1848, 1278)]


def blocks():
    # 样021-1-2：北格有双线和檐前短出，南格为单线带短画。
    # 在原台上对调踏步与铺板。不改变中柱、原屋数和背面出口。
    for dz in (-1, 0, 1):
        north, south = 1278+dz, 1282+dz
        yield 1853, 69, north, 0, 7160
        yield 1853, 69, south, 7160, 0
        yield 1848, 70, north, 21, 0
        yield 1848, 70, south, 0, 21
        if dz:
            prop = 8567 if dz < 0 else 12567
            yield 1848, 71, north, prop, 0
            yield 1848, 71, south, 0, prop

        # 两间各有一根过枋，入中柱与山壁之间，原有通檐不加长。
        yield 1848, 74, north, 0, 150
        yield 1848, 74, south, 0, 150
        # 南间支起窗板，向东挑一格。枋下支窗和端木是工艺推拟。
        yield 1848, 73, south, 0, 11058
        yield 1849, 73, south, 0, 11058
        if dz:
            yield 1849, 74, south, 0, 148


def apply(A, low, ox=0, oz=0):
    if ox > 1848 or oz > 1277 or low > 69 or ox+A.shape[2] <= 1853 or oz+A.shape[0] <= 1283 or low+A.shape[1] <= 74:
        raise ValueError('jie201 bounds')
    pending = {}
    for x, y, z, old, new in blocks():
        key = z-oz, y-low, x-ox
        actual = int(A[key])
        if actual == new:
            continue
        if actual != old or key in pending:
            raise ValueError(('jie201 conflict', x, y, z, actual, old))
        pending[key] = new
    for key, value in pending.items():
        A[key] = value
    return len(pending)
