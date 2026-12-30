"""R196 只补云香清胜东山短屋廊下的回墙及夹院半踏。坐标与 ID 依 studyP。"""


def cases():
    return [('west', '云香清胜东山短屋', 1073, 731)]


def blocks():
    # 南披东端回折接原花墙石柱。弧上短记只留通口，不在纵墙开第二门。
    air, turf, brick, grey, stone = 0, 9, 6538, 7, 11165
    rim, tread, lattice = 11090, 13998, 11439

    def stack(x, z, layers):
        yield x, 68, z, turf, 6
        for h, material in enumerate(layers, 69):
            yield x, h, z, air, material

    # 北段贴原柱脚，帽顶降到 71.5，不遮东山原站视线。
    yield 1078, 71, 736, air, rim
    for z in (737, 738):
        yield from stack(1078, z, (brick, grey, rim))
    # 南段从原 X1074 实柱接出。东西透格夹于两实端之间。
    for x in (1075, 1076):
        yield from stack(x, 741, (brick, lattice, lattice, rim))
    yield from stack(1077, 741, (brick, grey, stone, rim))

    # 两格宽短蹬。原廊地 71，外院 69。与西间旧阶隔开，台端无新房。
    for x in (1075, 1076):
        yield from stack(x, 737, (brick, tread))
        yield from stack(x, 738, (grey,))
        yield from stack(x, 739, (tread,))


def apply(A, low, ox=0, oz=0):
    if ox > 1075 or oz > 736 or low > 68 or ox+A.shape[2] <= 1078 or oz+A.shape[0] <= 741 or low+A.shape[1] <= 72:
        raise ValueError('lianxi196 bounds')
    pending = {}
    for x, y, z, old, new in blocks():
        key = z-oz, y-low, x-ox
        actual = int(A[key])
        if actual == new:
            continue
        if actual != old or key in pending:
            raise ValueError(('lianxi196 conflict', x, y, z, actual, old))
        pending[key] = new
    for key, value in pending.items():
        A[key] = value
    return len(pending)

