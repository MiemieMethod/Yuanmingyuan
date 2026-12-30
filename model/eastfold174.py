"""洞天深处 · 福园东排末山与门内东横屋之间，R174。
书00005462、样1203仅取两线的收接方向，不加旧东纵房或有额的门。
"""


def blocks():
    # 北侧旧短墙对面，沿西山线向南分隔，至横屋背面延长线折西。
    # 东西横路和既有回身路全留。止于台沿，南北通巷四格不挂门。
    for x,z in ([(2059,k) for k in range(2505,2510)]
                + [(2058,2509),(2053,2509),(2052,2509)]):
        end = (x,z) in ((2059,2505),(2058,2509),(2053,2509))
        face = (6538,6538,6538,6538,22947) if end else (6538,6,9216,9216,23358)
        yield x,68,z,9,6538
        for y,mat in enumerate(face,69):
            # 东山台明的旧边石保留，墙在其上起脚。
            if (x,y)!=(2052,69):
                yield x,y,z,0,mat

    # 东西两片旧铺地相向，中缺两步，按原脚高接齐三格路肩。
    for x in (2058,2059):
        for z in (2502,2503,2504):
            yield x,68,z,9,6


def apply(A, low, ox=0, oz=0):
    """逐格核对原状态后一次写入。可复用局部切片，重复调用不改已成格。"""
    edits = []
    for x, y, z, src, dst in blocks():
        index = (z-oz, y-low, x-ox)
        if not all(0 <= k < n for k, n in zip(index, A.shape)):
            raise ValueError(('eastfold174 window', x, y, z))
        before = int(A[index])
        if before == dst:
            continue
        if before != src:
            raise ValueError(('eastfold174 conflict', x, y, z, src, before))
        edits.append((index, dst))
    for index, dst in edits:
        A[index] = dst
    return len(edits)
